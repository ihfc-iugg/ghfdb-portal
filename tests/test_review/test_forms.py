# Tests for review.forms.ReviewDescriptionForm (FS-010 US-2).
# Publication, assessors, dates and an optional title, collected before any file is
# chosen (FS-010 US-2).

import json

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from fairdm.factories import LiteratureItemFactory, PersonFactory
from literature.models import Item
from review.forms import ReviewDescriptionForm

from tests.factories import ReviewFactory


@pytest.mark.django_db
@pytest.mark.review
class TestReviewDescriptionFormValidation:
    def test_valid_with_catalogued_publication_assessors_and_dates(self):
        literature = LiteratureItemFactory()
        assessor = PersonFactory(is_claimed=True, password="test-pass-123")

        form = ReviewDescriptionForm(
            data={
                "literature": literature.pk,
                "reviewers": [assessor.pk],
                "start_date": "2026-01-01",
                "end_date": "2026-02-01",
            }
        )

        assert form.is_valid(), form.errors

    def test_end_date_before_start_date_is_refused_naming_the_dates(self):
        literature = LiteratureItemFactory()
        assessor = PersonFactory(is_claimed=True, password="test-pass-123")

        form = ReviewDescriptionForm(
            data={
                "literature": literature.pk,
                "reviewers": [assessor.pk],
                "start_date": "2026-02-01",
                "end_date": "2026-01-01",
            }
        )

        assert not form.is_valid()
        errors = " ".join(form.errors.get("end_date", []))
        assert "2026-02-01" in errors
        assert "2026-01-01" in errors

    def test_a_date_with_an_unpadded_month_is_refused_on_its_field(self):
        literature = LiteratureItemFactory()
        assessor = PersonFactory(is_claimed=True, password="test-pass-123")

        form = ReviewDescriptionForm(
            data={
                "literature": literature.pk,
                "reviewers": [assessor.pk],
                "start_date": "2026-2",
                "end_date": "2026-03-01",
            }
        )

        assert not form.is_valid()
        assert "start_date" in form.errors

    def test_a_ghost_profile_is_accepted_as_an_assessor(self):
        literature = LiteratureItemFactory()
        ghost = PersonFactory(email=None, is_claimed=False)

        form = ReviewDescriptionForm(
            data={
                "literature": literature.pk,
                "reviewers": [ghost.pk],
                "start_date": "2026-01-01",
                "end_date": "2026-02-01",
            }
        )

        assert form.is_valid(), form.errors


@pytest.mark.django_db
@pytest.mark.review
class TestReviewDescriptionFormBibliographyFile:
    # A publication absent from the catalogue is added from a bibliography file supplied
    # through the same form (FS-010 US-2 scenario 4).

    def test_a_bibliography_file_adds_the_publication_and_links_it(self):
        assessor = PersonFactory(is_claimed=True, password="test-pass-123")
        bibliography_file = SimpleUploadedFile(
            "publication.json",
            json.dumps(
                {"id": "new-paper", "title": "A New Paper", "type": "article-journal"}
            ).encode(),
            content_type="application/json",
        )

        form = ReviewDescriptionForm(
            data={
                "reviewers": [assessor.pk],
                "start_date": "2026-01-01",
                "end_date": "2026-02-01",
            },
            files={"bibliography_file": bibliography_file},
        )

        assert form.is_valid(), form.errors
        literature = form.cleaned_data["literature"]
        assert literature.title == "A New Paper"
        assert Item.objects.filter(pk=literature.pk).exists()

    def test_a_rejected_form_leaves_no_publication_behind(self):
        # A publication is written only once the rest of the form is sound.
        assessor = PersonFactory(is_claimed=True, password="test-pass-123")
        bibliography_file = SimpleUploadedFile(
            "publication.json",
            json.dumps(
                {
                    "id": "never-asked-for",
                    "title": "Never Asked For",
                    "type": "article-journal",
                }
            ).encode(),
            content_type="application/json",
        )
        before = Item.objects.count()

        form = ReviewDescriptionForm(
            data={
                "reviewers": [assessor.pk],
                "start_date": "2026-02-01",
                "end_date": "2026-01-01",  # the wrong way round
            },
            files={"bibliography_file": bibliography_file},
        )

        assert not form.is_valid()
        assert Item.objects.count() == before
        assert not Item.objects.filter(title="Never Asked For").exists()

    def test_neither_a_publication_nor_a_file_is_refused(self):
        assessor = PersonFactory(is_claimed=True, password="test-pass-123")

        form = ReviewDescriptionForm(
            data={
                "reviewers": [assessor.pk],
                "start_date": "2026-01-01",
                "end_date": "2026-02-01",
            }
        )

        assert not form.is_valid()
        assert "literature" in form.errors

    def test_an_invalid_bibliography_file_is_refused(self):
        assessor = PersonFactory(is_claimed=True, password="test-pass-123")
        bibliography_file = SimpleUploadedFile(
            "publication.json", b"not json", content_type="application/json"
        )

        form = ReviewDescriptionForm(
            data={
                "reviewers": [assessor.pk],
                "start_date": "2026-01-01",
                "end_date": "2026-02-01",
            },
            files={"bibliography_file": bibliography_file},
        )

        assert not form.is_valid()
        assert "bibliography_file" in form.errors


@pytest.mark.django_db
@pytest.mark.review
class TestReviewDescriptionFormDuplicateLiterature:
    # A publication that already has an assessment is refused, naming the existing
    # assessment (FS-010 US-2 scenario 7).

    def test_a_publication_with_an_existing_assessment_is_refused(self):
        existing = ReviewFactory()
        assessor = PersonFactory(is_claimed=True, password="test-pass-123")

        form = ReviewDescriptionForm(
            data={
                "literature": existing.literature.pk,
                "reviewers": [assessor.pk],
                "start_date": "2026-01-01",
                "end_date": "2026-02-01",
            }
        )

        assert not form.is_valid()
        errors = " ".join(form.errors.get("literature", []))
        assert existing.dataset.name in errors


@pytest.mark.django_db
@pytest.mark.review
class TestReviewDescriptionFormBibliographyFileForCataloguedPublication:
    # A bibliography file for a publication the catalogue already holds is refused,
    # naming the publication, instead of adding it a second time (FS-010 US-2).

    def submit(self, record):
        assessor = PersonFactory(is_claimed=True, password="test-pass-123")
        bibliography_file = SimpleUploadedFile(
            "publication.json",
            json.dumps(record).encode(),
            content_type="application/json",
        )
        return ReviewDescriptionForm(
            data={
                "reviewers": [assessor.pk],
                "start_date": "2026-01-01",
                "end_date": "2026-02-01",
            },
            files={"bibliography_file": bibliography_file},
        )

    def test_a_file_with_the_doi_of_a_catalogued_publication_is_refused(self):
        existing = LiteratureItemFactory(doi="10.1234/already-here")
        before = Item.objects.count()

        form = self.submit(
            {
                "id": "another-key",
                "title": "The Same Paper",
                "type": "article-journal",
                "DOI": "https://doi.org/10.1234/ALREADY-HERE",
            }
        )

        assert not form.is_valid()
        assert existing.title in " ".join(form.errors.get("bibliography_file", []))
        assert Item.objects.count() == before

    def test_a_catalogued_publication_that_has_an_assessment_is_not_added_again(self):
        assessed = ReviewFactory(literature=LiteratureItemFactory(doi="10.1234/taken"))
        before = Item.objects.count()

        form = self.submit(
            {
                "id": "another-key",
                "title": "The Same Paper",
                "type": "article-journal",
                "DOI": "10.1234/taken",
            }
        )

        assert not form.is_valid()
        assert assessed.literature.title in " ".join(
            form.errors.get("bibliography_file", [])
        )
        assert Item.objects.count() == before

    def test_a_file_with_the_citation_key_of_a_catalogued_publication_is_refused(self):
        existing = LiteratureItemFactory(citation_key="smith2020")
        before = Item.objects.count()

        form = self.submit(
            {"id": "smith2020", "title": "Another Paper", "type": "article-journal"}
        )

        assert not form.is_valid()
        assert existing.title in " ".join(form.errors.get("bibliography_file", []))
        assert Item.objects.count() == before

    def test_a_file_with_a_doi_the_catalogue_lacks_is_added(self):
        LiteratureItemFactory(doi="10.1234/someone-elses")

        form = self.submit(
            {
                "id": "a-new-key",
                "title": "A New Paper",
                "type": "article-journal",
                "DOI": "10.1234/not-catalogued",
            }
        )

        assert form.is_valid(), form.errors
        assert form.cleaned_data["literature"].title == "A New Paper"

    def test_a_file_with_neither_a_doi_nor_a_key_is_refused_by_the_catalogue(self):
        form = self.submit({"title": "No Key", "type": "article-journal"})

        assert not form.is_valid()
        assert "bibliography_file" in form.errors
