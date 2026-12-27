# Tests for review.admin.ReviewAdmin. Fixtures use direct ORM calls, deliberately
# (tests/README.md).

import pytest
from django.contrib.admin.sites import AdminSite
from fairdm.factories import DatasetFactory, LiteratureItemFactory, PersonFactory
from review.admin import ReviewAdmin
from review.models import Review


@pytest.mark.django_db
@pytest.mark.review
class TestReviewersColumn:
    def admin(self):
        return ReviewAdmin(Review, AdminSite())

    def review(self, *people):
        review = Review.objects.create(
            literature=LiteratureItemFactory(), dataset=DatasetFactory()
        )
        review.reviewers.add(*people)
        return review

    def test_reviewer_name_with_markup_is_escaped(self):
        person = PersonFactory(name="<script>alert(1)</script><b>x</b>")
        html = str(self.admin()._reviewers(self.review(person)))
        assert "<script>" not in html
        assert "<b>" not in html
        assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html

    def test_reviewers_are_comma_separated_links(self):
        first, second = PersonFactory(), PersonFactory()
        html = str(self.admin()._reviewers(self.review(first, second)))
        assert html.count("<a href=") == 2
        assert html.count("</a>, <a href=") == 1

    def test_no_reviewers_renders_empty(self):
        assert str(self.admin()._reviewers(self.review())) == ""
