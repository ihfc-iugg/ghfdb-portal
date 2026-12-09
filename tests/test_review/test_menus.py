# Tests for review.menus (FS-005, plan.md "Notification").

import pytest
from django.contrib.auth.models import AnonymousUser
from django.urls import reverse
from easy_icons import icon
from fairdm.menus import AppMenu
from review.menus import (
    assessment_entry,
    awaiting_decision_entry,
)
from review.states import States

from tests.factories import ReviewFactory


@pytest.mark.review
class TestAssessmentEntryPlacement:
    # The entries close the framework's Community section rather than taking a
    # heading of their own: People, Organizations, Team, then Data Assessment.

    def test_both_entries_sit_under_community(self):
        community = AppMenu.get("Community", maxlevel=1)

        assert assessment_entry.parent is community
        assert awaiting_decision_entry.parent is community

    def test_data_assessment_comes_directly_after_team(self):
        community = AppMenu.get("Community", maxlevel=1)
        names = [child.name for child in community.children]

        assert names.index(assessment_entry.name) == names.index("Team") + 1
        assert names.index(awaiting_decision_entry.name) == names.index("Team") + 2
        assert names[-2:] == [assessment_entry.name, awaiting_decision_entry.name]

    def test_there_is_no_data_assessment_heading(self):
        assert AppMenu.get("Data Assessment", maxlevel=1) is None

    def test_the_entry_reads_data_assessment_in_the_singular(self):
        assert assessment_entry.extra_context["label"] == "Data Assessment"

    def test_the_entry_carries_an_icon_that_draws(self):
        assert icon(assessment_entry.extra_context["icon"])


@pytest.mark.django_db
@pytest.mark.review
class TestAssessmentEntryVisibility:
    # The entry leads to a public page, so everyone sees it. Hiding it would leave that
    # page reachable only by typing its URL.

    def test_visible_to_a_data_assessor(self, rf, assessor):
        request = rf.get("/")
        request.user = assessor

        assert assessment_entry.check(request) is True

    def test_visible_to_a_data_curator(self, rf, curator):
        request = rf.get("/")
        request.user = curator

        assert assessment_entry.check(request) is True

    def test_visible_to_a_user_in_neither_role(self, rf, outsider):
        request = rf.get("/")
        request.user = outsider

        assert assessment_entry.check(request) is True

    def test_visible_to_an_anonymous_visitor(self, rf):
        request = rf.get("/")
        request.user = AnonymousUser()

        assert assessment_entry.check(request) is True

    def test_visible_on_a_request_that_carries_no_user(self, rf):
        # A request from outside the auth middleware, such as an error page rendered
        # before it ran.
        assert assessment_entry.check(rf.get("/")) is True


@pytest.mark.django_db
@pytest.mark.review
class TestAwaitingDecisionEntry:
    def test_visible_to_a_data_curator(self, rf, curator):
        request = rf.get("/")
        request.user = curator

        assert awaiting_decision_entry.check(request) is True

    def test_hidden_from_a_data_assessor(self, rf, assessor):
        request = rf.get("/")
        request.user = assessor

        assert awaiting_decision_entry.check(request) is False

    def test_hidden_from_an_anonymous_visitor(self, rf):
        request = rf.get("/")
        request.user = AnonymousUser()

        assert awaiting_decision_entry.check(request) is False

    def test_carries_the_count_awaiting_decision(self, rf, curator):
        ReviewFactory(state=States.AWAITING_DECISION)
        ReviewFactory(state=States.AWAITING_DECISION)
        ReviewFactory(state=States.DESCRIBED)
        request = rf.get("/")
        request.user = curator

        awaiting_decision_entry.check(request)

        assert awaiting_decision_entry.extra_context["badge"] == 2

    def test_the_count_follows_the_data_rather_than_being_written_once(
        self, rf, curator
    ):
        # The item is a module-level singleton reused across every request, so a count
        # computed once at import would be permanently stale.
        request = rf.get("/")
        request.user = curator
        awaiting_decision_entry.check(request)
        assert awaiting_decision_entry.extra_context["badge"] == 0

        ReviewFactory(state=States.AWAITING_DECISION)

        awaiting_decision_entry.check(request)

        assert awaiting_decision_entry.extra_context["badge"] == 1

    def test_it_leads_to_the_list_narrowed_to_what_is_waiting(self, rf, curator):
        request = rf.get("/")
        request.user = curator
        awaiting_decision_entry.check(request)

        url = awaiting_decision_entry.resolve_url()

        assert url == f"{reverse('review-list')}?state={States.AWAITING_DECISION.value}"

    def test_the_plain_entry_carries_no_count(self, rf, curator):
        ReviewFactory(state=States.AWAITING_DECISION)
        request = rf.get("/")
        request.user = curator

        assessment_entry.check(request)

        assert "badge" not in assessment_entry.extra_context
