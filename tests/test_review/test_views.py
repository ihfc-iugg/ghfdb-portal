# The assessment list is served to anyone (FS-010 US-1 scenario 2).

import re
from unittest import mock

import pytest
from django.core.files.base import ContentFile
from django.core.files.uploadedfile import SimpleUploadedFile
from django.template.loader import render_to_string
from django.urls import reverse
from fairdm.core.vocabularies import CREATOR
from fairdm.factories import LiteratureItemFactory, PersonFactory
from review.models import Review, SubmittedFile
from review.roles import DATA_MANAGER
from review.states import STATE_VARIANTS, States
from review.views import (
    ReviewConfirmView,
    ReviewCreateView,
    ReviewDecideView,
    ReviewUploadView,
)

from tests.factories import ReviewFactory
from tests.test_ghfdb.test_importers import ROW, _build_official_xlsx, make_dataset

_XLSX_CONTENT_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def _xlsx_upload(name: str, content: bytes) -> SimpleUploadedFile:
    return SimpleUploadedFile(name, content, content_type=_XLSX_CONTENT_TYPE)


@pytest.mark.django_db
@pytest.mark.review
class TestReviewListViewAccess:
    def test_a_data_assessor_is_granted_entry(self, client, assessor):
        client.force_login(assessor)

        response = client.get(reverse("review-list"))

        assert response.status_code == 200

    def test_a_data_curator_is_granted_entry(self, client, curator):
        client.force_login(curator)

        response = client.get(reverse("review-list"))

        assert response.status_code == 200

    def test_a_signed_in_user_in_neither_role_is_served(self, client, outsider):
        client.force_login(outsider)

        response = client.get(reverse("review-list"))

        assert response.status_code == 200

    def test_an_anonymous_visitor_is_served(self, client):
        response = client.get(reverse("review-list"))

        assert response.status_code == 200

    def test_an_anonymous_visitor_sees_the_assessments_themselves(self, client):
        review = ReviewFactory(state=States.COMPLETE)

        response = client.get(reverse("review-list"))

        assert str(review.literature) in response.content.decode()


@pytest.mark.django_db
@pytest.mark.review
class TestReviewListViewCreateRoute:
    # The list carries a visible route to start a new assessment, for the two roles and
    # nobody else (FS-010 US-2 scenarios 1 and 2).

    def _create_links(self, response):
        html = response.content.decode()
        return [line for line in html.splitlines() if reverse("review-create") in line]

    def test_a_data_assessor_is_offered_the_route(self, client, assessor):
        client.force_login(assessor)

        response = client.get(reverse("review-list"))

        assert self._create_links(response)

    def test_a_data_curator_is_offered_the_route(self, client, curator):
        client.force_login(curator)

        response = client.get(reverse("review-list"))

        assert self._create_links(response)

    def test_a_signed_in_user_in_neither_role_is_not(self, client, outsider):
        client.force_login(outsider)

        response = client.get(reverse("review-list"))

        assert not self._create_links(response)

    def test_an_anonymous_visitor_is_not(self, client):
        response = client.get(reverse("review-list"))

        assert not self._create_links(response)


@pytest.mark.django_db
@pytest.mark.review
class TestReviewCreateViewAccess:
    # The description route is served to either role and refused to anyone else
    # (FS-010 Behaviour, "The two roles").

    def test_a_data_assessor_is_granted_entry(self, rf, assessor):
        request = rf.get(reverse("review-create"))
        request.user = assessor

        response = ReviewCreateView.as_view()(request)

        assert response.status_code == 200

    def test_a_data_curator_is_granted_entry(self, rf, curator):
        request = rf.get(reverse("review-create"))
        request.user = curator

        response = ReviewCreateView.as_view()(request)

        assert response.status_code == 200

    def test_a_signed_in_user_in_neither_role_is_refused(self, client, outsider):
        client.force_login(outsider)

        response = client.get(reverse("review-create"))

        assert response.status_code == 403

    def test_an_anonymous_visitor_is_redirected_to_log_in_rather_than_served(
        self, client
    ):
        response = client.get(reverse("review-create"))

        assert response.status_code == 302
        assert response.url != reverse("review-create")


@pytest.mark.django_db
@pytest.mark.review
class TestReviewCreateView:
    # Submitting the description form writes the assessment (FS-010
    # US-2).

    def _post(self, rf, user, **overrides):
        literature = overrides.pop("literature", None) or LiteratureItemFactory()
        assessor = overrides.pop("assessor", None) or PersonFactory(
            is_claimed=True, password="test-pass-123"
        )
        data = {
            "literature": literature.pk,
            "reviewers": [assessor.pk],
            "start_date": "2026-01-01",
            "end_date": "2026-02-01",
            "title": "",
        }
        data.update(overrides)
        request = rf.post("/assessments/new/", data=data)
        request.user = user
        return ReviewCreateView.as_view()(request), literature, assessor

    def test_submitting_creates_an_assessment_in_described_state(self, rf, assessor):
        response, literature, _ = self._post(rf, assessor)

        assert response.status_code == 302
        review = Review.objects.get(literature=literature)
        assert review.state == States.DESCRIBED

    def test_the_new_dataset_holds_no_data_and_is_not_public(self, rf, assessor):
        self._post(rf, assessor)

        review = Review.objects.get()
        assert not review.dataset.has_data
        assert review.dataset.visibility == review.dataset.VISIBILITY_CHOICES.PRIVATE
        assert review.dataset.published is False

    def test_uploaded_by_is_the_submitting_user(self, rf, assessor):
        self._post(rf, assessor)

        review = Review.objects.get()
        assert review.uploaded_by_id == assessor.pk

    def test_the_uploader_can_view_change_and_delete_the_dataset(self, rf, assessor):
        self._post(rf, assessor)

        review = Review.objects.get()
        assert assessor.has_perm("dataset.view_dataset", review.dataset)
        assert assessor.has_perm("dataset.change_dataset", review.dataset)
        assert assessor.has_perm("dataset.delete_dataset", review.dataset)

    def test_the_uploader_is_credited_as_data_manager_and_not_as_creator(
        self, rf, assessor
    ):
        self._post(rf, assessor)

        review = Review.objects.get()
        credit = review.dataset.contributors.get(contributor=assessor)
        roles = set(credit.roles.values_list("uri", flat=True))
        assert DATA_MANAGER in roles
        assert CREATOR not in roles

    def test_each_named_assessor_is_credited_as_a_contributor(self, rf, assessor):
        _, _, named_assessor = self._post(rf, assessor)

        review = Review.objects.get()
        assert review.dataset.is_contributor(named_assessor)

    def test_a_blank_title_takes_the_publications_own_title(self, rf, assessor):
        literature = LiteratureItemFactory()
        self._post(rf, assessor, literature=literature, title="")

        review = Review.objects.get()
        assert review.dataset.name == literature.title

    def test_a_given_title_is_used_over_the_publications_own(self, rf, assessor):
        self._post(rf, assessor, title="A custom dataset title")

        review = Review.objects.get()
        assert review.dataset.name == "A custom dataset title"


@pytest.mark.django_db
@pytest.mark.review
class TestReviewListItemTemplate:
    # Each row names the publication it covers, its uploader and its state (FS-010
    # US-1 scenario 2), asserted against the rendered HTML rather than
    # the template context.

    def test_row_names_the_publication_uploader_and_state(self, assessor):
        review = ReviewFactory(
            uploaded_by=assessor,
            state=States.AWAITING_DECISION,
        )

        html = render_to_string(
            "review/review_list_item.html", {"review": review, "object": review}
        )

        assert str(review.literature) in html
        assert str(assessor) in html
        assert review.get_state_display() in html


@pytest.mark.django_db
@pytest.mark.review
class TestReviewListItemState:
    # The state is carried as a badge in the colour the vocabulary assigns it, rather
    # than as a line of text. The colours themselves are not asserted by name — which
    # colour reads as "waiting" is a theme's decision, not this row's.

    @pytest.mark.parametrize("state", list(States))
    def test_the_badge_carries_the_states_own_colour(self, state):
        review = ReviewFactory(state=state)

        assert review.state_variant == STATE_VARIANTS[state]

    def test_no_two_states_are_drawn_in_the_same_colour(self):
        assert len(set(STATE_VARIANTS.values())) == len(States)


@pytest.mark.django_db
@pytest.mark.review
class TestReviewListItemAssessors:
    # The people who carried the assessment out are named on the row and linked to their
    # profiles.

    def test_every_assessor_is_named_and_linked(self, assessor):
        review = ReviewFactory(uploaded_by=assessor)
        first, second = (
            PersonFactory(is_claimed=True, password="test-pass-123"),
            PersonFactory(is_claimed=True, password="test-pass-123"),
        )
        review.reviewers.set([first, second])

        html = render_to_string("review/review_list_item.html", {"review": review})

        for person in (first, second):
            assert str(person) in html
            assert person.get_absolute_url() in html

    def test_a_row_with_no_assessors_names_none(self, assessor):
        review = ReviewFactory(uploaded_by=assessor)
        stranger = PersonFactory(is_claimed=True, password="test-pass-123")

        html = render_to_string("review/review_list_item.html", {"review": review})

        assert stranger.get_absolute_url() not in html


@pytest.mark.django_db
@pytest.mark.review
class TestTheListNarrowsToWhatIsWaiting:
    # FS-010 US-7 scenario 2: what used to be a decision queue of its
    # own is the assessment list with one filter chosen.

    def test_only_awaiting_decision_assessments_remain(self, client, curator):
        waiting = ReviewFactory(state=States.AWAITING_DECISION)
        ReviewFactory(state=States.DESCRIBED)
        client.force_login(curator)

        response = client.get(
            reverse("review-list"), {"state": States.AWAITING_DECISION.value}
        )

        assert list(response.context["object_list"]) == [waiting]

    def test_the_rows_still_name_the_publication_and_uploader(
        self, client, curator, assessor
    ):
        review = ReviewFactory(uploaded_by=assessor, state=States.AWAITING_DECISION)
        client.force_login(curator)

        response = client.get(
            reverse("review-list"), {"state": States.AWAITING_DECISION.value}
        )

        html = response.content.decode()
        assert str(review.literature) in html
        assert str(assessor) in html


@pytest.mark.django_db
@pytest.mark.review
class TestReviewDetailViewAccess:
    # FS-010 US-10: an assessment's page is served to anyone, like the list it is
    # reached from.

    def test_an_anonymous_visitor_is_served(self, client):
        review = ReviewFactory()

        response = client.get(review.get_absolute_url())

        assert response.status_code == 200

    def test_a_signed_in_user_in_neither_role_is_served(self, client, outsider):
        review = ReviewFactory()
        client.force_login(outsider)

        response = client.get(review.get_absolute_url())

        assert response.status_code == 200


@pytest.mark.django_db
@pytest.mark.review
class TestReviewDetailViewContent:
    # FS-010 US-9 and US-10: what the page says about the
    # assessment, to anyone who opens it.

    def test_it_names_the_publication_uploader_assessors_and_state(
        self, client, assessor
    ):
        review = ReviewFactory(uploaded_by=assessor, state=States.AWAITING_DECISION)
        named = PersonFactory(is_claimed=True, password="test-pass-123")
        review.reviewers.set([named])

        html = client.get(review.get_absolute_url()).content.decode()

        assert str(review.literature) in html
        assert str(assessor) in html
        assert str(named) in html
        assert review.get_state_display() in html

    def test_it_links_to_the_publication_and_the_dataset(self, client, assessor):
        review = ReviewFactory(uploaded_by=assessor)

        html = client.get(review.get_absolute_url()).content.decode()

        assert review.dataset.get_absolute_url() in html
        assert review.literature.get_absolute_url() in html

    def test_it_lists_the_submitted_files_newest_first(self, client, assessor):
        review = ReviewFactory(uploaded_by=assessor)
        first, second = (
            SubmittedFile.objects.create(
                review=review,
                file=ContentFile(b"x", name=name),
                submitted_by=assessor,
            )
            for name in ("first.xlsx", "second.xlsx")
        )

        html = client.get(review.get_absolute_url()).content.decode()

        assert html.index(second.filename) < html.index(first.filename)

    def test_a_submission_says_whether_its_contents_were_written(
        self, client, assessor
    ):
        review = ReviewFactory(uploaded_by=assessor)
        SubmittedFile.objects.create(
            review=review,
            file=ContentFile(b"x", name="checked.xlsx"),
            submitted_by=assessor,
        )

        response = client.get(review.get_absolute_url())

        assert response.status_code == 200
        submission = response.context["review"].submissions.get()
        assert submission.imported_at is None

    def test_a_sent_back_assessment_shows_the_curators_note(self, client, assessor):
        review = ReviewFactory(
            uploaded_by=assessor,
            state=States.CHANGES_REQUESTED,
            decision_comment="The depths are in feet.",
        )

        html = client.get(review.get_absolute_url()).content.decode()

        assert "The depths are in feet." in html

    def test_a_note_from_an_earlier_round_is_not_shown_once_it_is_settled(
        self, client, assessor
    ):
        review = ReviewFactory(
            uploaded_by=assessor,
            state=States.COMPLETE,
            decision_comment="The depths are in feet.",
        )

        html = client.get(review.get_absolute_url()).content.decode()

        assert "The depths are in feet." not in html


@pytest.mark.django_db
@pytest.mark.review
class TestReviewDetailViewOffersOnlyWhatTheReaderMayDo:
    # FS-010 US-11. A route is drawn only for a reader who may
    # follow it — and the page behind each one refuses everyone else in its own right,
    # which the access tests for those pages prove separately.

    def _routes(self, response, review):
        html = response.content.decode()
        return {
            "update": reverse("review-update", kwargs={"pk": review.pk}) in html,
            "upload": reverse("review-upload", kwargs={"pk": review.pk}) in html,
            "decide": reverse("review-decide", kwargs={"pk": review.pk}) in html,
        }

    def test_the_uploader_is_offered_correcting_and_uploading(self, client, assessor):
        review = ReviewFactory(uploaded_by=assessor)
        client.force_login(assessor)

        routes = self._routes(client.get(review.get_absolute_url()), review)

        assert routes == {"update": True, "upload": True, "decide": False}

    def test_a_curator_is_offered_deciding_on_a_waiting_assessment(
        self, client, curator, assessor
    ):
        review = ReviewFactory(uploaded_by=assessor, state=States.AWAITING_DECISION)
        client.force_login(curator)

        routes = self._routes(client.get(review.get_absolute_url()), review)

        assert routes["decide"] is True

    def test_a_curator_is_not_offered_deciding_on_an_assessment_not_waiting(
        self, client, curator, assessor
    ):
        review = ReviewFactory(uploaded_by=assessor, state=States.DESCRIBED)
        client.force_login(curator)

        routes = self._routes(client.get(review.get_absolute_url()), review)

        assert routes["decide"] is False

    def test_a_different_assessor_is_offered_nothing(
        self, client, assessor, data_assessor_group
    ):
        review = ReviewFactory(uploaded_by=assessor, state=States.AWAITING_DECISION)
        stranger = PersonFactory(is_claimed=True, password="test-pass-123")
        stranger.groups.add(data_assessor_group)
        client.force_login(stranger)

        routes = self._routes(client.get(review.get_absolute_url()), review)

        assert not any(routes.values())

    def test_an_anonymous_visitor_is_offered_nothing(self, client, assessor):
        review = ReviewFactory(uploaded_by=assessor, state=States.AWAITING_DECISION)

        routes = self._routes(client.get(review.get_absolute_url()), review)

        assert not any(routes.values())


@pytest.mark.django_db
@pytest.mark.review
class TestReviewUpdateView:
    # FS-010 US-3: whoever may upload against an assessment may
    # correct what it says.

    def _post(self, client, review, **overrides):
        data = {
            "literature": review.literature.pk,
            "reviewers": [p.pk for p in review.reviewers.all()],
            "start_date": "2026-03-01",
            "end_date": "2026-04-01",
            "title": "",
        }
        data.update(overrides)
        return client.post(reverse("review-update", kwargs={"pk": review.pk}), data)

    def test_the_uploader_may_correct_it(self, client, assessor):
        review = ReviewFactory(uploaded_by=assessor)
        review.reviewers.set([PersonFactory(is_claimed=True, password="test-pass-123")])
        client.force_login(assessor)

        response = self._post(client, review)

        assert response.status_code == 302
        review.refresh_from_db()
        assert str(review.start_date) == "2026-03-01"

    def test_it_returns_to_the_assessments_own_page(self, client, assessor):
        review = ReviewFactory(uploaded_by=assessor)
        review.reviewers.set([PersonFactory(is_claimed=True, password="test-pass-123")])
        client.force_login(assessor)

        response = self._post(client, review)

        assert response.url == review.get_absolute_url()

    def test_any_curator_may_correct_one_they_did_not_upload(
        self, client, curator, assessor
    ):
        review = ReviewFactory(uploaded_by=assessor)
        review.reviewers.set([PersonFactory(is_claimed=True, password="test-pass-123")])
        client.force_login(curator)

        response = client.get(reverse("review-update", kwargs={"pk": review.pk}))

        assert response.status_code == 200

    def test_a_different_assessor_is_refused(
        self, client, assessor, data_assessor_group
    ):
        review = ReviewFactory(uploaded_by=assessor)
        stranger = PersonFactory(is_claimed=True, password="test-pass-123")
        stranger.groups.add(data_assessor_group)
        client.force_login(stranger)

        response = client.get(reverse("review-update", kwargs={"pk": review.pk}))

        assert response.status_code == 403

    def test_an_anonymous_visitor_is_redirected_to_log_in_rather_than_served(
        self, client
    ):
        review = ReviewFactory()
        url = reverse("review-update", kwargs={"pk": review.pk})

        response = client.get(url)

        assert response.status_code == 302
        assert response.url != url


@pytest.mark.django_db
@pytest.mark.review
class TestTheListNarrows:
    # FS-010 US-1 scenarios 3 and 4: one list, narrowed by the question the
    # reader is asking.

    def _listed(self, client, **params):
        response = client.get(reverse("review-list"), params)
        return list(response.context["object_list"])

    def test_by_state(self, client):
        waiting = ReviewFactory(state=States.AWAITING_DECISION)
        ReviewFactory(state=States.COMPLETE)

        assert self._listed(client, state=States.AWAITING_DECISION.value) == [waiting]

    def test_by_assessor(self, client):
        named = PersonFactory(is_claimed=True, password="test-pass-123")
        theirs = ReviewFactory()
        theirs.reviewers.set([named])
        ReviewFactory().reviewers.set(
            [PersonFactory(is_claimed=True, password="test-pass-123")]
        )

        assert self._listed(client, reviewers=named.pk) == [theirs]

    def test_by_uploader(self, client, assessor):
        theirs = ReviewFactory(uploaded_by=assessor)
        ReviewFactory(
            uploaded_by=PersonFactory(is_claimed=True, password="test-pass-123")
        )

        assert self._listed(client, uploaded_by=assessor.pk) == [theirs]

    def test_by_who_decided(self, client, curator):
        decided = ReviewFactory(state=States.COMPLETE, decided_by=curator)
        ReviewFactory(state=States.DESCRIBED)

        assert self._listed(client, decided_by=curator.pk) == [decided]

    def test_two_filters_together_narrow_further(self, client, assessor):
        ReviewFactory(uploaded_by=assessor, state=States.COMPLETE)
        wanted = ReviewFactory(uploaded_by=assessor, state=States.AWAITING_DECISION)
        ReviewFactory(state=States.AWAITING_DECISION)

        listed = self._listed(
            client,
            uploaded_by=assessor.pk,
            state=States.AWAITING_DECISION.value,
        )

        assert listed == [wanted]

    def test_no_filter_shows_everything(self, client):
        ReviewFactory(state=States.COMPLETE)
        ReviewFactory(state=States.DESCRIBED)

        assert len(self._listed(client)) == 2

    def test_searching_by_the_publications_title(self, client):
        wanted = ReviewFactory(
            literature=LiteratureItemFactory(title="Heat flow of the Rhine Graben")
        )
        ReviewFactory(literature=LiteratureItemFactory(title="Something else entirely"))

        assert self._listed(client, q="Rhine") == [wanted]

    def test_a_person_filter_offers_only_people_who_hold_that_role(self, client):
        uploader = PersonFactory(is_claimed=True, password="test-pass-123")
        ReviewFactory(uploaded_by=uploader)
        bystander = PersonFactory(is_claimed=True, password="test-pass-123")

        response = client.get(reverse("review-list"))
        offered = response.context["filter"].form.fields["uploaded_by"].queryset

        assert uploader in offered
        assert bystander not in offered


@pytest.mark.django_db
@pytest.mark.review
class TestReviewDecideViewAccess:
    # FS-010 US-8: the decide route is curators only, POST only.

    def _approve(self, rf, user, review):
        request = rf.post(
            f"/assessments/{review.pk}/decide/", data={"action": "approve"}
        )
        request.user = user
        return ReviewDecideView.as_view()(request, pk=review.pk)

    def test_a_data_curator_is_granted_entry(self, rf, curator):
        review = ReviewFactory(state=States.AWAITING_DECISION)

        response = self._approve(rf, curator, review)

        assert response.status_code == 302

    def test_a_data_assessor_is_refused(self, client, assessor):
        review = ReviewFactory(state=States.AWAITING_DECISION)
        client.force_login(assessor)

        response = client.post(
            reverse("review-decide", kwargs={"pk": review.pk}),
            data={"action": "approve"},
        )

        assert response.status_code == 403

    def test_the_uploader_who_is_an_assessor_is_refused_to_approve_their_own(
        self, client, assessor
    ):
        # FS-010 US-8 scenario 4: being the assessment's own uploader is
        # what grants access to upload and confirm (``can_manage_upload``) — it grants
        # nothing here.
        review = ReviewFactory(uploaded_by=assessor, state=States.AWAITING_DECISION)
        client.force_login(assessor)

        response = client.post(
            reverse("review-decide", kwargs={"pk": review.pk}),
            data={"action": "approve"},
        )

        assert response.status_code == 403
        review.refresh_from_db()
        assert review.state == States.AWAITING_DECISION
        assert review.dataset.visibility == review.dataset.VISIBILITY_CHOICES.PRIVATE
        assert review.dataset.published is False


@pytest.mark.django_db
@pytest.mark.review
class TestReviewDecideViewApprove:
    # FS-010 US-8 scenario 2: approving a waiting assessment makes its
    # dataset public through the same mechanism the curator's confirmation uses,
    # completes the assessment, and records who decided it and when.

    def _approve(self, rf, user, review):
        request = rf.post(
            f"/assessments/{review.pk}/decide/", data={"action": "approve"}
        )
        request.user = user
        return ReviewDecideView.as_view()(request, pk=review.pk)

    def test_approving_makes_the_dataset_public_and_completes_the_assessment(
        self, rf, curator
    ):
        review = ReviewFactory(state=States.AWAITING_DECISION)

        self._approve(rf, curator, review)

        review.refresh_from_db()
        assert review.state == States.COMPLETE
        assert review.dataset.visibility == review.dataset.VISIBILITY_CHOICES.PUBLIC
        assert review.dataset.published is True

    def test_approving_records_who_decided_and_when(self, rf, curator):
        review = ReviewFactory(state=States.AWAITING_DECISION)

        self._approve(rf, curator, review)

        review.refresh_from_db()
        assert review.decided_by_id == curator.pk
        assert review.decided_at is not None


@pytest.mark.django_db
@pytest.mark.review
class TestReviewDecideViewSendBack:
    # FS-010 US-8 scenario 3: sending a waiting assessment back
    # keeps its dataset private, records the comment and who made the decision, and
    # moves it to ``CHANGES_REQUESTED``.

    def _send_back(self, rf, user, review, comment="Please fix the coordinates."):
        request = rf.post(
            f"/assessments/{review.pk}/decide/",
            data={"action": "send_back", "comment": comment},
        )
        request.user = user
        return ReviewDecideView.as_view()(request, pk=review.pk)

    def test_sending_back_keeps_the_dataset_private_and_requests_changes(
        self, rf, curator
    ):
        review = ReviewFactory(state=States.AWAITING_DECISION)

        self._send_back(rf, curator, review)

        review.refresh_from_db()
        assert review.state == States.CHANGES_REQUESTED
        assert review.dataset.visibility == review.dataset.VISIBILITY_CHOICES.PRIVATE
        assert review.dataset.published is False

    def test_sending_back_records_the_comment_and_who_decided(self, rf, curator):
        review = ReviewFactory(state=States.AWAITING_DECISION)

        self._send_back(rf, curator, review, comment="Please fix the coordinates.")

        review.refresh_from_db()
        assert review.decision_comment == "Please fix the coordinates."
        assert review.decided_by_id == curator.pk
        assert review.decided_at is not None


@pytest.mark.django_db
@pytest.mark.review
class TestReviewSendBackRoundTrip:
    # FS-010 US-9 scenario 2: a sent-back assessment's uploader can
    # supply a replacement file.

    def _send_back(self, rf, user, review, comment="Please fix the coordinates."):
        request = rf.post(
            f"/assessments/{review.pk}/decide/",
            data={"action": "send_back", "comment": comment},
        )
        request.user = user
        return ReviewDecideView.as_view()(request, pk=review.pk)

    def _post_upload(self, rf, user, review, file):
        request = rf.post(f"/assessments/{review.pk}/upload/", data={"file": file})
        request.user = user
        return ReviewUploadView.as_view()(request, pk=review.pk)

    def _confirm(self, rf, user, review):
        request = rf.post(f"/assessments/{review.pk}/confirm/")
        request.user = user
        return ReviewConfirmView.as_view()(request, pk=review.pk)

    def test_a_replacement_file_is_confirmed_and_returns_to_awaiting_decision(
        self, rf, assessor, curator, valid_upload_bytes
    ):
        review = ReviewFactory(uploaded_by=assessor)
        first_submission = _submitted_file(review, assessor, valid_upload_bytes)
        self._confirm(rf, assessor, review)
        self._send_back(rf, curator, review, comment="Please fix the coordinates.")

        review.refresh_from_db()
        assert review.state == States.CHANGES_REQUESTED

        replacement = _xlsx_upload("assessment-2.xlsx", valid_upload_bytes)
        self._post_upload(rf, assessor, review, replacement)
        self._confirm(rf, assessor, review)

        review.refresh_from_db()
        assert review.state == States.AWAITING_DECISION
        submissions = list(review.submissions.all())
        assert len(submissions) == 2
        assert first_submission in submissions


@pytest.mark.django_db
@pytest.mark.review
class TestReviewUploadViewShowsSendBackComment:
    # FS-010 US-9 scenario 1: the curator's comment reaches the
    # uploader on the page they use to supply a replacement.

    def test_the_comment_is_in_context_when_changes_are_requested(self, rf, assessor):
        review = ReviewFactory(
            uploaded_by=assessor,
            state=States.CHANGES_REQUESTED,
            decision_comment="Please fix the coordinates.",
        )
        request = rf.get(f"/assessments/{review.pk}/upload/")
        request.user = assessor

        response = ReviewUploadView.as_view()(request, pk=review.pk)

        assert response.context_data.get("decision_comment") == (
            "Please fix the coordinates."
        )

    def test_no_comment_is_shown_outside_changes_requested(self, rf, assessor):
        review = ReviewFactory(uploaded_by=assessor, state=States.DESCRIBED)
        request = rf.get(f"/assessments/{review.pk}/upload/")
        request.user = assessor

        response = ReviewUploadView.as_view()(request, pk=review.pk)

        assert not response.context_data.get("decision_comment")


@pytest.mark.django_db
@pytest.mark.review
class TestReviewUploadViewAccess:
    # FS-010 US-4 scenario 1: the upload route is open to the assessment's own
    # uploader or to any Data Curator, and refused to everyone else.

    def test_the_uploader_is_granted_entry(self, rf, assessor):
        review = ReviewFactory(uploaded_by=assessor)
        request = rf.get(f"/assessments/{review.pk}/upload/")
        request.user = assessor

        response = ReviewUploadView.as_view()(request, pk=review.pk)

        assert response.status_code == 200

    def test_any_curator_is_granted_entry_even_when_not_the_uploader(
        self, rf, assessor, curator
    ):
        review = ReviewFactory(uploaded_by=assessor)
        request = rf.get(f"/assessments/{review.pk}/upload/")
        request.user = curator

        response = ReviewUploadView.as_view()(request, pk=review.pk)

        assert response.status_code == 200

    def test_a_different_assessor_is_refused(
        self, client, assessor, data_assessor_group
    ):
        review = ReviewFactory(uploaded_by=assessor)
        other = PersonFactory(is_claimed=True, password="test-pass-123")
        other.groups.add(data_assessor_group)
        client.force_login(other)

        response = client.get(reverse("review-upload", kwargs={"pk": review.pk}))

        assert response.status_code == 403

    def test_an_anonymous_visitor_is_redirected_to_log_in_rather_than_served(
        self, client, assessor
    ):
        review = ReviewFactory(uploaded_by=assessor)

        response = client.get(reverse("review-upload", kwargs={"pk": review.pk}))

        assert response.status_code == 302
        assert response.url != reverse("review-upload", kwargs={"pk": review.pk})


@pytest.mark.django_db
@pytest.mark.review
class TestReviewUploadViewChecking:
    # FS-010 US-4 scenario 2: a valid file is checked
    # and reported without writing to the dataset, and a non-spreadsheet file is refused
    # by the form before the reader ever sees it.

    def _post(self, rf, user, review, file):
        request = rf.post(f"/assessments/{review.pk}/upload/", data={"file": file})
        request.user = user
        return ReviewUploadView.as_view()(request, pk=review.pk)

    def test_a_valid_file_is_checked_without_writing_to_the_dataset(
        self, rf, assessor, valid_upload_file
    ):
        review = ReviewFactory(uploaded_by=assessor)

        response = self._post(rf, assessor, review, valid_upload_file)

        assert response.status_code == 200
        review.refresh_from_db()
        assert not review.dataset.has_data

    def test_a_valid_file_creates_a_submitted_file_row(
        self, rf, assessor, valid_upload_file
    ):
        review = ReviewFactory(uploaded_by=assessor)

        self._post(rf, assessor, review, valid_upload_file)

        submission = SubmittedFile.objects.get(review=review)
        assert submission.submitted_by_id == assessor.pk
        assert submission.imported_at is None

    def test_a_non_spreadsheet_file_is_refused_before_the_reader_runs(
        self, rf, assessor
    ):
        review = ReviewFactory(uploaded_by=assessor)
        not_a_spreadsheet = SimpleUploadedFile(
            "notes.txt", b"this is not a spreadsheet", content_type="text/plain"
        )

        with mock.patch("review.views.import_ghfdb_template") as reader:
            response = self._post(rf, assessor, review, not_a_spreadsheet)

        assert response.status_code == 200
        reader.assert_not_called()
        assert not SubmittedFile.objects.filter(review=review).exists()


@pytest.mark.django_db
@pytest.mark.review
class TestReviewUploadViewHeaderRefusal:
    # FS-010 US-5 scenario 4, ADR 0003: a file whose header carries the two
    # misspellings the currently distributed template ships with is refused on the
    # header alone.

    def _post(self, rf, user, review, file):
        request = rf.post(f"/assessments/{review.pk}/upload/", data={"file": file})
        request.user = user
        return ReviewUploadView.as_view()(request, pk=review.pk)

    def _outdated_template_bytes(self) -> bytes:
        outdated = {key: value for key, value in ROW.items() if key != "tc_pT_function"}
        outdated["tc_pT_fuction"] = ""
        outdated["Ref_ISGN"] = outdated.pop("Ref_IGSN", "")
        return _build_official_xlsx(list(outdated.keys()), [list(outdated.values())])

    def test_an_outdated_header_is_refused_without_reporting_row_failures(
        self, rf, assessor
    ):
        review = ReviewFactory(uploaded_by=assessor)
        outdated_file = _xlsx_upload("assessment.xlsx", self._outdated_template_bytes())

        response = self._post(rf, assessor, review, outdated_file)

        assert response.status_code == 200
        assert response.context_data.get("header_refused") is True
        assert "report" not in response.context_data

    def test_the_refused_file_is_still_kept_as_a_submission(self, rf, assessor):
        review = ReviewFactory(uploaded_by=assessor)
        outdated_file = _xlsx_upload("assessment.xlsx", self._outdated_template_bytes())

        self._post(rf, assessor, review, outdated_file)

        assert SubmittedFile.objects.filter(review=review).exists()


@pytest.mark.django_db
@pytest.mark.review
class TestReviewUploadReportTemplateHeaderRefusal:
    # The header-refusal message says the template is out of date rather than quoting a
    # column name the reader cannot act on, asserted against the rendered HTML.

    def test_no_column_name_is_quoted_and_no_row_failures_appear(self):
        review = ReviewFactory()

        html = render_to_string(
            "review/upload_report.html",
            {"review": review, "header_refused": True},
        )

        assert "tc_pT_fuction" not in html
        assert "Ref_ISGN" not in html


@pytest.mark.django_db
@pytest.mark.review
class TestReviewUploadReportTemplate:
    # FS-010 US-5 scenario 1: a clean file's report names how
    # many sites and determinations would be created, and how many existing records
    # would be updated — asserted against the rendered HTML.

    def test_a_clean_reports_counts_are_named_in_the_rendered_html(self):
        from project.ghfdb.report import GHFDBImportReport

        review = ReviewFactory()
        report = GHFDBImportReport(
            sites_created=4,
            sites_updated=9,
            determinations_created=6,
            determinations_updated=11,
            failures=(),
        )

        html = render_to_string(
            "review/upload_report.html", {"review": review, "report": report}
        )

        assert "4" in html
        assert "9" in html
        assert "6" in html
        assert "11" in html


@pytest.mark.django_db
@pytest.mark.review
class TestReviewUploadReportTemplateFailures:
    # FS-010 US-5 scenarios 2 and 3: every failure is listed
    # with its row, the template's own column heading and the reason.

    def test_every_failure_is_listed_with_its_row_column_and_reason(self):
        from project.ghfdb.report import GHFDBImportReport, RowFailure

        review = ReviewFactory()
        report = GHFDBImportReport(
            sites_created=0,
            sites_updated=0,
            determinations_created=0,
            determinations_updated=0,
            failures=(
                RowFailure(
                    row_number=3, column="q", reason="This field cannot be blank."
                ),
                RowFailure(
                    row_number=7,
                    column="environment",
                    reason=(
                        "Invalid value 'swamp' for GeographicEnvironment "
                        "vocabulary. Valid options are: [...]"
                    ),
                ),
            ),
        )

        html = render_to_string(
            "review/upload_report.html", {"review": review, "report": report}
        )

        assert "3" in html
        assert "This field cannot be blank." in html
        assert "7" in html
        assert "environment" in html
        assert "swamp" in html
        assert "GeographicEnvironment" in html

    def test_all_failures_are_reported_together_not_only_the_first(self):
        from project.ghfdb.report import GHFDBImportReport, RowFailure

        review = ReviewFactory()
        report = GHFDBImportReport(
            sites_created=0,
            sites_updated=0,
            determinations_created=0,
            determinations_updated=0,
            failures=(
                RowFailure(row_number=1, column="q", reason="first failure text"),
                RowFailure(row_number=2, column="qc", reason="second failure text"),
                RowFailure(row_number=3, column="tc_mean", reason="third failure text"),
            ),
        )

        html = render_to_string(
            "review/upload_report.html", {"review": review, "report": report}
        )

        assert "first failure text" in html
        assert "second failure text" in html
        assert "third failure text" in html


@pytest.mark.django_db
@pytest.mark.review
class TestReviewUploadViewReupload:
    # FS-010 US-5 scenario 5.

    def _post(self, rf, user, review, file):
        request = rf.post(f"/assessments/{review.pk}/upload/", data={"file": file})
        request.user = user
        return ReviewUploadView.as_view()(request, pk=review.pk)

    def test_a_corrected_reupload_is_checked_afresh_and_the_failed_submission_stays_retrievable(
        self, rf, assessor, valid_upload_bytes
    ):
        review = ReviewFactory(uploaded_by=assessor)
        bad_row = dict(ROW)
        bad_row["environment"] = "not_a_real_value"
        failing_bytes = _build_official_xlsx(
            list(bad_row.keys()), [list(bad_row.values())]
        )
        failing_file = _xlsx_upload("assessment.xlsx", failing_bytes)

        first = self._post(rf, assessor, review, failing_file)
        first_report = first.context_data["report"]
        assert first_report.has_failures
        first_reason = first_report.failures[0].reason

        corrected_file = _xlsx_upload("assessment-corrected.xlsx", valid_upload_bytes)
        second = self._post(rf, assessor, review, corrected_file)

        assert second.status_code == 200
        second_report = second.context_data["report"]
        assert not second_report.has_failures
        assert first_reason not in str(second.context_data)

        submissions = list(SubmittedFile.objects.filter(review=review).order_by("id"))
        assert len(submissions) == 2
        assert submissions[0].file.read() == failing_bytes


#: FS-010 US-5 scenario 6: none of these may appear
#: in a rendered failure report — internal field/model names, resource and
#: widget class names, exception type names, or a traceback marker.
_DENY_LIST = (
    "Traceback",
    "ValueError",
    "ValidationError",
    "KeyError",
    "TypeError",
    "AttributeError",
    "IntegrityError",
    "HeatFlowSite",
    "HeatFlow",
    "ParentHeatFlow",
    "GHFDBChild",
    "GHFDBParent",
    "GHFDBParentImportResource",
    "GHFDBChildImportResource",
    "ConceptWidget",
    "MultiConceptWidget",
    "RelatedModelWidget",
    "surface_temperature",
    'File "',
)


@pytest.mark.django_db
@pytest.mark.review
class TestReviewUploadReportDenyList:
    # FS-010 US-5 scenario 6: no internal field name, model name
    # or traceback marker reaches a rendered failure report — asserted against a deny
    # list rather than by inspection.

    def test_a_real_failing_files_report_carries_none_of_the_deny_list(self):
        from project.ghfdb.importers import import_ghfdb_template
        from project.ghfdb.report import build_report

        review = ReviewFactory()

        row1 = dict(ROW)
        row1["environment"] = "not_a_real_value"

        row2 = dict(ROW)
        row2["ID_parent"] = "2"
        row2["ID"] = "2"
        row2["name"] = "Test Site Beta"
        row2["lat_NS"] = "50.0"
        row2["long_EW"] = "8.0"
        row2["q"] = ""

        row3 = dict(ROW)
        row3["ID_parent"] = "3"
        row3["ID"] = "3"
        row3["name"] = "Test Site Gamma"
        row3["lat_NS"] = "52.0"
        row3["long_EW"] = "9.0"
        row3["tc_mean"] = "2.5"
        row3["tc_method"] = "not_a_real_method"

        outcome = import_ghfdb_template(
            make_dataset(row1, row2, row3), review.dataset, check_only=True
        )
        report = build_report(outcome)
        assert report.has_failures

        html = render_to_string(
            "review/upload_report.html", {"review": review, "report": report}
        )

        for term in _DENY_LIST:
            assert term not in html, f"{term!r} leaked into the failure report"

    def test_the_header_refusal_message_carries_none_of_the_deny_list_or_the_files_own_column_names(
        self,
    ):
        review = ReviewFactory()

        html = render_to_string(
            "review/upload_report.html",
            {"review": review, "header_refused": True},
        )

        for term in (*_DENY_LIST, "tc_pT_fuction", "Ref_ISGN"):
            assert term not in html, f"{term!r} leaked into the header refusal message"


def _submitted_file(review, user, content, name="assessment.xlsx"):
    return SubmittedFile.objects.create(
        review=review,
        file=ContentFile(content, name=name),
        submitted_by=user,
    )


@pytest.mark.django_db
@pytest.mark.review
class TestReviewConfirmViewAccess:
    # FS-010 US-6: the confirm route is open to the assessment's own
    # uploader or to any Data Curator, and refused to everyone else, the same as the
    # upload route.

    def _confirm(self, rf, user, review):
        request = rf.post(f"/assessments/{review.pk}/confirm/")
        request.user = user
        return ReviewConfirmView.as_view()(request, pk=review.pk)

    def test_the_uploader_is_granted_entry(self, rf, assessor, valid_upload_bytes):
        review = ReviewFactory(uploaded_by=assessor)
        _submitted_file(review, assessor, valid_upload_bytes)

        response = self._confirm(rf, assessor, review)

        assert response.status_code == 302

    def test_a_different_assessor_is_refused(
        self, client, assessor, data_assessor_group, valid_upload_bytes
    ):
        review = ReviewFactory(uploaded_by=assessor)
        _submitted_file(review, assessor, valid_upload_bytes)
        other = PersonFactory(is_claimed=True, password="test-pass-123")
        other.groups.add(data_assessor_group)
        client.force_login(other)

        response = client.post(reverse("review-confirm", kwargs={"pk": review.pk}))

        assert response.status_code == 403

    def test_an_anonymous_visitor_is_redirected_to_log_in_rather_than_served(
        self, client, assessor, valid_upload_bytes
    ):
        review = ReviewFactory(uploaded_by=assessor)
        _submitted_file(review, assessor, valid_upload_bytes)

        response = client.post(reverse("review-confirm", kwargs={"pk": review.pk}))

        assert response.status_code == 302
        assert response.url != reverse("review-confirm", kwargs={"pk": review.pk})


@pytest.mark.django_db
@pytest.mark.review
class TestReviewConfirmViewWriting:
    # FS-010 US-6 scenario 1: confirming re-runs the
    # check against the stored file and writes in the same transaction.

    def _confirm(self, rf, user, review):
        request = rf.post(f"/assessments/{review.pk}/confirm/")
        request.user = user
        return ReviewConfirmView.as_view()(request, pk=review.pk)

    def test_confirming_writes_the_checked_file_and_stamps_imported_at(
        self, rf, assessor, valid_upload_bytes
    ):
        from heat_flow.models import HeatFlowSite

        review = ReviewFactory(uploaded_by=assessor)
        submission = _submitted_file(review, assessor, valid_upload_bytes)

        response = self._confirm(rf, assessor, review)

        assert response.status_code == 302
        submission.refresh_from_db()
        assert submission.imported_at is not None
        assert HeatFlowSite.objects.filter(dataset=review.dataset).exists()

    def test_confirming_by_an_assessor_moves_the_assessment_to_awaiting_decision(
        self, rf, assessor, valid_upload_bytes
    ):
        review = ReviewFactory(uploaded_by=assessor)
        _submitted_file(review, assessor, valid_upload_bytes)

        self._confirm(rf, assessor, review)

        review.refresh_from_db()
        assert review.state == States.AWAITING_DECISION

    def test_confirming_by_a_curator_completes_the_assessment_immediately(
        self, rf, curator, valid_upload_bytes
    ):
        review = ReviewFactory(uploaded_by=curator)
        _submitted_file(review, curator, valid_upload_bytes)

        self._confirm(rf, curator, review)

        review.refresh_from_db()
        assert review.state == States.COMPLETE

    def test_confirming_redirects_to_the_dataset(
        self, rf, assessor, valid_upload_bytes
    ):
        review = ReviewFactory(uploaded_by=assessor)
        _submitted_file(review, assessor, valid_upload_bytes)

        response = self._confirm(rf, assessor, review)

        assert response.url == review.dataset.get_absolute_url()

    def test_the_written_counts_match_a_checks_reported_counts(
        self, rf, assessor, valid_upload_bytes
    ):
        from heat_flow.models import HeatFlow, HeatFlowSite

        from project.ghfdb.importers import import_ghfdb_template
        from project.ghfdb.report import build_report

        review = ReviewFactory(uploaded_by=assessor)
        _submitted_file(review, assessor, valid_upload_bytes)
        checked_outcome = import_ghfdb_template(
            valid_upload_bytes, review.dataset, check_only=True
        )
        report = build_report(checked_outcome)

        self._confirm(rf, assessor, review)

        assert (
            HeatFlowSite.objects.filter(dataset=review.dataset).count()
            == report.sites_created
        )
        assert (
            HeatFlow.objects.filter(dataset=review.dataset).count()
            == report.determinations_created
        )


@pytest.mark.django_db
@pytest.mark.review
class TestReviewConfirmViewIdempotency:
    # FS-010 US-6 scenario 5: a second confirmation for an
    # assessment already written is a no-op redirect — the assessment's own state is the
    # idempotency key, so nothing is written twice.

    def _confirm(self, rf, user, review):
        request = rf.post(f"/assessments/{review.pk}/confirm/")
        request.user = user
        return ReviewConfirmView.as_view()(request, pk=review.pk)

    def test_a_second_confirmation_does_not_write_twice(
        self, rf, assessor, valid_upload_bytes
    ):
        from heat_flow.models import HeatFlowSite

        review = ReviewFactory(uploaded_by=assessor)
        _submitted_file(review, assessor, valid_upload_bytes)
        self._confirm(rf, assessor, review)
        count_after_first = HeatFlowSite.objects.filter(dataset=review.dataset).count()

        second = self._confirm(rf, assessor, review)

        assert second.status_code == 302
        assert (
            HeatFlowSite.objects.filter(dataset=review.dataset).count()
            == count_after_first
        )

    def test_a_second_confirmation_still_redirects_to_the_result(
        self, rf, assessor, valid_upload_bytes
    ):
        review = ReviewFactory(uploaded_by=assessor)
        _submitted_file(review, assessor, valid_upload_bytes)
        self._confirm(rf, assessor, review)

        second = self._confirm(rf, assessor, review)

        assert second.url == review.dataset.get_absolute_url()


@pytest.mark.django_db
@pytest.mark.review
class TestAssessorDatasetVisibility:
    # FS-010 US-6 scenario 2: an assessor's confirmation
    # writes nothing to ``Dataset.visibility`` — the framework's own default (PRIVATE).

    def _confirm(self, rf, user, review):
        request = rf.post(f"/assessments/{review.pk}/confirm/")
        request.user = user
        return ReviewConfirmView.as_view()(request, pk=review.pk)

    def test_an_anonymous_visitor_cannot_reach_an_assessors_confirmed_dataset(
        self, client, rf, assessor, valid_upload_bytes
    ):
        review = ReviewFactory(uploaded_by=assessor)
        _submitted_file(review, assessor, valid_upload_bytes)
        self._confirm(rf, assessor, review)

        response = client.get(review.dataset.get_absolute_url())

        assert response.status_code == 404

    def test_an_assessors_confirmation_writes_nothing_to_visibility(
        self, rf, assessor, valid_upload_bytes
    ):
        review = ReviewFactory(uploaded_by=assessor)
        _submitted_file(review, assessor, valid_upload_bytes)

        self._confirm(rf, assessor, review)

        review.refresh_from_db()
        assert review.dataset.visibility == review.dataset.VISIBILITY_CHOICES.PRIVATE
        assert review.dataset.published is False


@pytest.mark.django_db
@pytest.mark.review
class TestCuratorConfirmationVisibility:
    # FS-010 US-6 scenario 3: a Data Curator's own confirmation makes the
    # dataset public on both of the framework's fields (FS-010 US-6
    # scenario 3) — asserted directly against each, so removing either write fails this

    def _confirm(self, rf, user, review):
        request = rf.post(f"/assessments/{review.pk}/confirm/")
        request.user = user
        return ReviewConfirmView.as_view()(request, pk=review.pk)

    def test_a_curators_own_confirmation_makes_the_dataset_public(
        self, rf, curator, valid_upload_bytes
    ):
        review = ReviewFactory(uploaded_by=curator)
        _submitted_file(review, curator, valid_upload_bytes)

        self._confirm(rf, curator, review)

        review.refresh_from_db()
        assert review.dataset.visibility == review.dataset.VISIBILITY_CHOICES.PUBLIC
        assert review.dataset.published is True
        assert review.dataset.published is True


@pytest.mark.django_db
@pytest.mark.review
class TestReviewSubmissionsRetrievability:
    # FS-010 US-6 scenario 6: every file submitted against an
    # assessment stays retrievable, including one superseded by a later submission, and
    # each stays distinguishable from the current one (``Review.current``).

    def _confirm(self, rf, user, review):
        request = rf.post(f"/assessments/{review.pk}/confirm/")
        request.user = user
        return ReviewConfirmView.as_view()(request, pk=review.pk)

    def _post_upload(self, rf, user, review, file):
        request = rf.post(f"/assessments/{review.pk}/upload/", data={"file": file})
        request.user = user
        return ReviewUploadView.as_view()(request, pk=review.pk)

    def test_a_superseded_submission_stays_retrievable_and_distinguishable_from_the_current_one(
        self, rf, assessor, valid_upload_bytes
    ):
        review = ReviewFactory(uploaded_by=assessor)
        first = _submitted_file(review, assessor, valid_upload_bytes)
        self._confirm(rf, assessor, review)
        first.refresh_from_db()

        review.state = States.CHANGES_REQUESTED
        review.save(update_fields=["state"])
        second_bytes = _build_official_xlsx(
            list(ROW.keys()), [[ROW[header] for header in ROW]]
        )
        second_upload = _xlsx_upload("assessment-2.xlsx", second_bytes)
        self._post_upload(rf, assessor, review, second_upload)

        submissions = list(review.submissions.all())
        assert len(submissions) == 2
        assert first in submissions

        current = review.current
        assert current.pk != first.pk
        assert first.imported_at is not None
        assert current.imported_at is None


@pytest.mark.django_db
@pytest.mark.review
class TestReviewConfirmViewIgnoresReviewerColumns:
    # FS-010 US-6 scenario 7: the template's own reviewer columns
    # (Reviewer_name/Reviewer_comment/Review_date) contribute nothing on confirmation.

    def _confirm(self, rf, user, review):
        request = rf.post(f"/assessments/{review.pk}/confirm/")
        request.user = user
        return ReviewConfirmView.as_view()(request, pk=review.pk)

    def test_confirming_a_file_with_reviewer_columns_filled_in_leaves_the_assessors_unchanged(
        self, rf, assessor
    ):
        review = ReviewFactory(uploaded_by=assessor)
        review.reviewers.set([assessor])

        row = dict(ROW)
        row["Reviewer_name"] = "Jane Reviewer"
        row["Reviewer_comment"] = "Looks fine"
        row["Review_date"] = "2026-01-01"
        content = _build_official_xlsx(list(row.keys()), [list(row.values())])
        _submitted_file(review, assessor, content)

        response = self._confirm(rf, assessor, review)

        assert response.status_code == 302
        review.refresh_from_db()
        assert list(review.reviewers.all()) == [assessor]


@pytest.mark.django_db
@pytest.mark.review
class TestReviewCreateViewLanding:
    # A new assessment lands on its own page, which offers the next step (FS-010 US-2).

    def test_a_new_assessment_lands_on_its_own_page(self, rf, assessor):
        literature = LiteratureItemFactory()
        request = rf.post(
            "/assessments/new/",
            data={
                "literature": literature.pk,
                "reviewers": [assessor.pk],
                "start_date": "2026-01-01",
                "end_date": "2026-02-01",
                "title": "",
            },
        )
        request.user = assessor

        response = ReviewCreateView.as_view()(request)

        review = Review.objects.get(literature=literature)
        assert response.url == review.get_absolute_url()


@pytest.mark.django_db
@pytest.mark.review
class TestReviewConfirmViewNamesTheFileItConfirms:
    # The confirmation form names the submission its report described, and only that
    # submission is written (FS-010 US-6).

    def confirm(self, rf, user, review, submission=None):
        data = {"submission": submission.pk} if submission else {}
        request = rf.post(f"/assessments/{review.pk}/confirm/", data=data)
        request.user = user
        return ReviewConfirmView.as_view()(request, pk=review.pk)

    def test_the_report_carries_the_submission_it_describes(
        self, client, assessor, valid_upload_bytes
    ):
        review = ReviewFactory(uploaded_by=assessor)
        client.force_login(assessor)

        response = client.post(
            reverse("review-upload", kwargs={"pk": review.pk}),
            {"file": _xlsx_upload("assessment.xlsx", valid_upload_bytes)},
        )

        submission = review.submissions.get()
        assert response.context["submission"] == submission
        assert re.search(
            rf'name="submission"\s+value="{submission.pk}"', response.content.decode()
        )

    def test_the_named_current_submission_is_written(
        self, rf, assessor, valid_upload_bytes
    ):
        review = ReviewFactory(uploaded_by=assessor)
        submission = _submitted_file(review, assessor, valid_upload_bytes)

        self.confirm(rf, assessor, review, submission)

        submission.refresh_from_db()
        assert submission.imported_at is not None

    def test_an_older_submission_is_not_written_once_a_newer_one_exists(
        self, rf, assessor, valid_upload_bytes
    ):
        review = ReviewFactory(uploaded_by=assessor)
        checked = _submitted_file(review, assessor, valid_upload_bytes)
        newer = _submitted_file(review, assessor, valid_upload_bytes)

        response = self.confirm(rf, assessor, review, checked)

        assert response.url == reverse("review-upload", kwargs={"pk": review.pk})
        for submission in (checked, newer):
            submission.refresh_from_db()
            assert submission.imported_at is None
        review.refresh_from_db()
        assert review.state == States.DESCRIBED

    def test_a_submission_of_another_assessment_is_never_written(
        self, rf, assessor, valid_upload_bytes
    ):
        review = ReviewFactory(uploaded_by=assessor)
        _submitted_file(review, assessor, valid_upload_bytes)
        other = ReviewFactory(uploaded_by=assessor)
        foreign = _submitted_file(other, assessor, valid_upload_bytes)

        response = self.confirm(rf, assessor, review, foreign)

        assert response.url == reverse("review-upload", kwargs={"pk": review.pk})
        foreign.refresh_from_db()
        assert foreign.imported_at is None

    def test_a_refused_header_at_confirmation_returns_to_the_upload_page(
        self, rf, assessor
    ):
        outdated = {key: value for key, value in ROW.items() if key != "tc_pT_function"}
        outdated["tc_pT_fuction"] = ""
        outdated["Ref_ISGN"] = outdated.pop("Ref_IGSN", "")
        content = _build_official_xlsx(list(outdated.keys()), [list(outdated.values())])
        review = ReviewFactory(uploaded_by=assessor)
        submission = _submitted_file(review, assessor, content)

        response = self.confirm(rf, assessor, review, submission)

        assert response.url == reverse("review-upload", kwargs={"pk": review.pk})
        submission.refresh_from_db()
        assert submission.imported_at is None


@pytest.mark.django_db
@pytest.mark.review
class TestReviewUploadOnlyWhileAFileIsWanted:
    # A file is supplied only while the assessment is Described or Changes requested;
    # in the other two states nothing is offered and nothing is stored (FS-010 US-11).

    waiting_states = [States.AWAITING_DECISION, States.COMPLETE]

    @pytest.mark.parametrize("state", [States.DESCRIBED, States.CHANGES_REQUESTED])
    def test_supplying_a_file_is_offered_while_one_is_wanted(
        self, client, assessor, state
    ):
        review = ReviewFactory(uploaded_by=assessor, state=state)
        client.force_login(assessor)

        html = client.get(review.get_absolute_url()).content.decode()

        assert reverse("review-upload", kwargs={"pk": review.pk}) in html

    @pytest.mark.parametrize("state", waiting_states)
    def test_supplying_a_file_is_not_offered_otherwise(self, client, assessor, state):
        review = ReviewFactory(uploaded_by=assessor, state=state)
        client.force_login(assessor)

        html = client.get(review.get_absolute_url()).content.decode()

        assert reverse("review-upload", kwargs={"pk": review.pk}) not in html

    @pytest.mark.parametrize("state", waiting_states)
    def test_the_upload_page_sends_the_reader_back_to_the_assessment(
        self, client, assessor, state
    ):
        review = ReviewFactory(uploaded_by=assessor, state=state)
        client.force_login(assessor)

        response = client.get(reverse("review-upload", kwargs={"pk": review.pk}))

        assert response.status_code == 302
        assert response.url == review.get_absolute_url()

    @pytest.mark.parametrize("state", waiting_states)
    def test_a_file_posted_anyway_is_not_stored(
        self, client, assessor, valid_upload_bytes, state
    ):
        review = ReviewFactory(uploaded_by=assessor, state=state)
        client.force_login(assessor)

        response = client.post(
            reverse("review-upload", kwargs={"pk": review.pk}),
            {"file": _xlsx_upload("assessment.xlsx", valid_upload_bytes)},
        )

        assert response.status_code == 302
        assert not review.submissions.exists()
