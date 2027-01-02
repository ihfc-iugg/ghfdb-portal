"""Models for the assessment upload workflow: ``Review`` and its submitted files."""

from pathlib import PurePosixPath

from django.conf import settings
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from fairdm.db import models

from .states import STATE_VARIANTS, States


class Review(models.Model):
    """A dataset's assessment: who uploaded it, its state, and its curator decision."""

    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name=_("uploaded by"),
        help_text=_(
            "The person who created this assessment. Object permissions follow "
            "this person rather than the assessor list, because an assessor may "
            "be an unclaimed profile with no account."
        ),
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="uploaded_reviews",
    )

    state = models.IntegerField(
        choices=States.choices,
        default=States.DESCRIBED,
        verbose_name=_("state"),
        help_text=_("Where this assessment has got to."),
    )

    decided_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name=_("decided by"),
        help_text=_("The Data Curator who approved or sent back this assessment."),
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="decided_reviews",
    )

    decided_at = models.DateTimeField(
        verbose_name=_("decided at"),
        help_text=_("When the decision on this assessment was made."),
        null=True,
        blank=True,
    )

    decision_comment = models.TextField(
        verbose_name=_("decision comment"),
        help_text=_("What the curator said when sending this assessment back."),
        blank=True,
    )

    reviewers = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        verbose_name=_("reviewers"),
        help_text=_("Users who have reviewed the data."),
        related_name="heat_flow_reviews",
    )

    dataset = models.OneToOneField(
        "dataset.Dataset",
        verbose_name=_("dataset"),
        help_text=_("The dataset that was reviewed."),
        on_delete=models.CASCADE,
        related_name="review",
    )

    literature = models.OneToOneField(
        "literature.Item",
        verbose_name=_("literature"),
        help_text=_("The literature item that was reviewed."),
        on_delete=models.CASCADE,
        related_name="review",
    )

    start_date = models.PartialDateField(
        verbose_name=_("start date"),
        help_text=_("Date the review was started."),
        null=True,
        blank=True,
    )

    end_date = models.PartialDateField(
        verbose_name=_("completion date"),
        help_text=_("Date the review was completed."),
        null=True,
        blank=True,
    )

    comment = models.TextField(
        verbose_name=_("comment"),
        help_text=_("General comment on the review."),
        null=True,
        blank=True,
    )

    class Meta:
        # "Assessment" is what the portal calls this everywhere a reader can
        # see it, and the framework builds its own page furniture — the
        # "showing n of m" line, the empty state — from these two names. The
        # class keeps the name the database and the code already use (#216).
        verbose_name = _("Assessment")
        verbose_name_plural = _("Assessments")
        ordering = ["-end_date"]

    def save(self, *args, **kwargs):
        """Reject a start date that falls after the end date."""
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValueError(_("Start date cannot be after end date."))
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        """The assessment's own page (FS-010 US-10)."""
        return reverse("review-detail", kwargs={"pk": self.pk})

    @property
    def state_variant(self):
        """The badge colour this assessment's state is drawn in."""
        return STATE_VARIANTS[States(self.state)]

    @property
    def sent_back(self):
        """Whether a curator asked for changes and is waiting on them.

        Asked here rather than compared against the state vocabulary in each
        template that wants it — a template comparing to a bare number is
        the version of this that breaks silently when a state is added.
        """
        return self.state == States.CHANGES_REQUESTED

    @property
    def wants_a_file(self):
        """Whether the assessment is waiting for a file from its uploader.

        Only while it is Described or Changes requested: once it waits on a
        curator, or is complete, a newly supplied file could not be confirmed.
        """
        return self.state in (States.DESCRIBED, States.CHANGES_REQUESTED)

    @property
    def current(self):
        """The most recent submitted file, or ``None`` if none has been submitted yet (FS-010 US-6 scenario 6)."""
        return self.submissions.order_by("-submitted_at", "-pk").first()


def submission_upload_path(instance, filename):
    """Scope a submitted file's storage path to its assessment."""
    return f"review/submissions/{instance.review_id}/{filename}"


class SubmittedFile(models.Model):
    """One completed upload template as supplied, kept against its assessment (FS-010 US-6 scenario 6).

    A row per submission rather than a field on ``Review``: a curator can
    send an assessment back, and the replacement must not erase what was
    rejected (FS-010 US-6 scenario 6).
    """

    review = models.ForeignKey(
        Review,
        verbose_name=_("assessment"),
        help_text=_("The assessment this file was submitted against."),
        on_delete=models.CASCADE,
        related_name="submissions",
    )

    file = models.FileField(
        upload_to=submission_upload_path,
        verbose_name=_("file"),
        help_text=_("The completed upload template as supplied."),
    )

    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name=_("submitted by"),
        help_text=_("Who submitted this file."),
        on_delete=models.PROTECT,
        related_name="submitted_files",
    )

    submitted_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("submitted at"),
        help_text=_("When this file was submitted."),
    )

    imported_at = models.DateTimeField(
        verbose_name=_("imported at"),
        help_text=_(
            "When this file's contents were written. Null means checked but "
            "never confirmed."
        ),
        null=True,
        blank=True,
    )

    class Meta:
        verbose_name = _("Submitted file")
        verbose_name_plural = _("Submitted files")
        ordering = ["-submitted_at"]

    @property
    def filename(self):
        """The file's own name, without the path it is stored under.

        Storage may have added a suffix to keep two submissions of the same
        name apart, and that suffix stays: it is what distinguishes them on
        a page listing both.
        """
        return PurePosixPath(self.file.name).name
