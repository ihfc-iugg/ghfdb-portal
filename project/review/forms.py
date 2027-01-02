"""The assessment description form (FS-010 US-2).

Publication, assessors, dates and an optional title, collected before any
file is chosen (FS-010 US-2).
"""

import json

from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from fairdm.contrib.contributors.models import Person
from fairdm.forms import ModelForm
from literature.choices import IdentifierType
from literature.converters import from_csl_json
from literature.models import Item
from literature.validators import normalize_doi
from mvp_forms.widgets import TomSelect, TomSelectMultiple
from partial_dates import PartialDate

from .models import Review


class ReviewDescriptionForm(ModelForm):
    """Create or update an assessment's description before any file is uploaded."""

    literature = forms.ModelChoiceField(
        queryset=Item.objects.all(),
        required=False,
        label=_("Publication"),
        help_text=_(
            "The publication the assessed data comes from, found in the "
            "catalogue. Leave blank and supply a bibliography file below "
            "when it is not there yet."
        ),
        widget=TomSelect,
    )

    bibliography_file = forms.FileField(
        required=False,
        label=_("Bibliography file"),
        help_text=_(
            "A CSL-JSON bibliography record for the publication, used "
            "instead of the field above to add it to the catalogue without "
            "leaving this form."
        ),
    )

    reviewers = forms.ModelMultipleChoiceField(
        queryset=Person.objects.real(),
        required=True,
        label=_("Assessors"),
        help_text=_(
            "The people who carried out the assessment. Any contributor "
            "profile may be named, whether or not it holds a portal account."
        ),
        widget=TomSelectMultiple,
    )

    title = forms.CharField(
        required=False,
        label=_("Title"),
        help_text=_(
            "The dataset's title. Leave blank to use the publication's own title."
        ),
    )

    class Meta:
        model = Review
        fields = [
            "literature",
            "reviewers",
            "start_date",
            "end_date",
            "title",
            "bibliography_file",
        ]

    @staticmethod
    def ends_before_it_starts(start_date, end_date):
        """Say whether the end date falls before the start date.

        A date that cannot be read compares as false, because the model field refuses it
        on the form once this check has run.

        Args:
            start_date: The start date as typed.
            end_date: The end date as typed.

        Returns:
            ``True`` when both dates can be read and the end falls before the start.
        """
        try:
            return PartialDate.fromisoformat(end_date) < PartialDate.fromisoformat(
                start_date
            )
        except ValueError:
            return False

    @staticmethod
    def catalogued_publication(record):
        """Find the catalogue's copy of the publication a record describes.

        A publication is the same one when it carries the same DOI or the same
        citation key, and the DOI is looked at first because a citation key
        need not be unique.

        Args:
            record: The parsed CSL-JSON bibliography record.

        Returns:
            The matching catalogue item, or ``None`` when the catalogue has none.
        """
        doi = normalize_doi(str(record.get("DOI") or ""))
        if doi:
            match = Item.objects.filter(
                item_identifiers__type=IdentifierType.DOI,
                item_identifiers__value__iexact=doi,
            ).first()
            if match:
                return match
        citation_key = str(record.get("citation-key") or record.get("id") or "")
        if citation_key:
            return Item.objects.filter(citation_key=citation_key).first()
        return None

    def clean_bibliography_file(self):
        """Parse the uploaded file as a CSL-JSON bibliography record."""
        bibliography_file = self.cleaned_data.get("bibliography_file")
        if not bibliography_file:
            return bibliography_file
        try:
            data = json.loads(bibliography_file.read().decode("utf-8"))
        except (ValueError, UnicodeDecodeError) as exc:
            raise ValidationError(
                _("This is not a valid bibliography record."), code="invalid"
            ) from exc
        if not isinstance(data, dict):
            raise ValidationError(
                _("This is not a valid bibliography record."), code="invalid"
            )
        return data

    def clean(self):
        """Require a publication, reject a taken one, and check the date order."""
        cleaned_data = super().clean()

        literature = cleaned_data.get("literature")
        bibliography_data = cleaned_data.get("bibliography_file")
        if (
            not literature
            and not bibliography_data
            and not self.has_error("bibliography_file")
        ):
            self.add_error(
                "literature",
                _(
                    "Choose a publication from the catalogue, or add one "
                    "from a bibliography file."
                ),
            )

        if bibliography_data and not literature:
            catalogued = self.catalogued_publication(bibliography_data)
            if catalogued:
                self.add_error(
                    "bibliography_file",
                    _(
                        "%(literature)s is already in the catalogue. Choose it "
                        "in the publication field instead."
                    )
                    % {"literature": catalogued},
                )

        if literature:
            existing = Review.objects.filter(literature=literature)
            if self.instance.pk:
                existing = existing.exclude(pk=self.instance.pk)
            existing = existing.first()
            if existing:
                self.add_error(
                    "literature",
                    _("%(literature)s already has an assessment: %(title)s.")
                    % {"literature": literature, "title": existing.dataset.name},
                )

        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")
        if start_date and end_date and self.ends_before_it_starts(start_date, end_date):
            self.add_error(
                "end_date",
                _("The end date (%(end)s) cannot be before the start date (%(start)s).")
                % {"end": end_date, "start": start_date},
            )

        # The publication is written last, and only once every other check
        # above has had its say. Django runs each field's own cleaning and then
        # calls this method regardless of what that found, so creating it any
        # earlier leaves a publication behind for every rejected submission —
        # a date entered the wrong way round would quietly add one that nobody
        # asked for and nobody afterwards knows to remove.
        if not literature and bibliography_data and not self.errors:
            try:
                cleaned_data["literature"] = from_csl_json(bibliography_data)
            except ValidationError as error:
                self.add_error("bibliography_file", error)

        return cleaned_data
