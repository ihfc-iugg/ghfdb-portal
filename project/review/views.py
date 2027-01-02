"""Assessment upload workflow views (FS-010).

Five pages and two actions. The list is the way in and is public, an
assessment's own page is public too and is where everything about one of
them is reached, and the three that change something — starting an
assessment, correcting one, supplying a file — are refused to anyone who
may not. Confirming an upload and deciding on one are POST-only actions
rather than pages.
"""

from django.contrib import messages
from django.contrib.auth.mixins import UserPassesTestMixin
from django.core.files.base import ContentFile
from django.shortcuts import redirect
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.views.generic import DetailView, View
from django.views.generic.detail import SingleObjectMixin
from fairdm.contrib.contributors.services.crediting import Crediting
from fairdm.core.dataset.models import Dataset
from fairdm.views import (
    FairDMCreateView,
    FairDMDetailView,
    FairDMListView,
    FairDMUpdateView,
)

from project.ghfdb.forms import GHFDBImportForm
from project.ghfdb.importers import import_ghfdb_template
from project.ghfdb.report import build_report

from .filters import ReviewFilter
from .forms import ReviewDescriptionForm
from .models import Review, SubmittedFile
from .permissions import (
    can_manage_upload,
    is_assessment_team_member,
    is_data_curator,
)
from .roles import DATA_COLLECTOR, DATA_MANAGER
from .states import States, approve, confirm_upload, send_back


class ReviewListView(FairDMListView):
    """The assessment list.

    Served to anyone: what it shows is which publications the team has
    assessed and how far each has got, which is what the portal exists to
    make visible. The datasets themselves stay private until a curator
    approves them, which is where the confidentiality actually lives.

    The route to start a new assessment is the restricted half. It is
    ``ReviewCreateView`` that refuses anyone outside the two roles;
    ``show_create_action`` only decides whether the link to it is drawn,
    because an entry point nobody may use is noise rather than a
    safeguard.
    """

    model = Review
    list_item_template = "review/review_list_item.html"
    page_title = _("Assessments")
    filterset_class = ReviewFilter
    directory = ["create"]

    def show_create_action(self, user):
        """Show the create link only to assessment team members."""
        return is_assessment_team_member(user)

    def get_queryset(self):
        """Prefetch the columns and roster the list template reads."""
        return (
            super()
            .get_queryset()
            .select_related("literature", "uploaded_by")
            .prefetch_related("reviewers")
        )


class ReviewDetailView(FairDMDetailView):
    """One assessment's own page.

    Served to anyone, like the list: it describes an assessment, and the
    dataset it produced enforces its own visibility separately.

    What the page *offers* is another matter. Each route is drawn only for a
    reader who may follow it, and each page it leads to refuses everyone
    else in its own right — hiding a control is presentation, not access
    control, and the two are decided in different places on purpose.
    """

    model = Review
    template_name = "review/review_detail.html"
    context_object_name = "review"

    def get_queryset(self):
        """Prefetch the relations the detail template reads."""
        return (
            super()
            .get_queryset()
            .select_related("literature", "dataset", "uploaded_by", "decided_by")
            .prefetch_related("reviewers", "submissions__submitted_by")
        )

    def get_context_data(self, **kwargs):
        """Add the viewer's manage/decide permissions for this assessment."""
        context = super().get_context_data(**kwargs)
        user = self.request.user
        review = self.object
        context["may_manage"] = can_manage_upload(user, review)
        context["may_decide"] = (
            is_data_curator(user) and review.state == States.AWAITING_DECISION
        )
        return context


class ReviewUpdateView(UserPassesTestMixin, FairDMUpdateView):
    """Correct an assessment's description after it was created (FS-010 US-3).

    The same people who may upload against an assessment may correct what it
    says: its own uploader, or any Data Curator. The form is the one the
    assessment was created with, so a correction cannot introduce a shape
    the create step would have refused.
    """

    model = Review
    form_class = ReviewDescriptionForm
    page_title = _("Correct an assessment")

    def test_func(self):
        """Allow the assessment's own uploader or any Data Curator."""
        return can_manage_upload(self.request.user, self.get_object())

    def get_success_url(self):
        """Return to the assessment's own page after saving."""
        return self.object.get_absolute_url()


class ReviewCreateView(UserPassesTestMixin, FairDMCreateView):
    """Start an assessment (FS-010 US-2).

    Access to the new dataset follows ``uploaded_by`` — the submitting user —
    never the assessor list: an assessor may be a contributor profile with no
    account, for whom access would be meaningless. The uploader is listed on
    the dataset as its Data Manager, at the manage level, and holds no Creator
    role. Assessors are credited as
    dataset contributors at the view level the framework starts a person at.

    The dataset is left private: neither ``visibility`` nor ``published`` is
    set, so the framework's own defaults (both private) are what take
    effect.
    """

    model = Review
    form_class = ReviewDescriptionForm
    page_title = _("Start an assessment")

    def test_func(self):
        """Allow either assessment role."""
        user = self.request.user
        return is_assessment_team_member(user)

    def form_valid(self, form):
        """Create the assessment's dataset and credit the assessors as contributors."""
        self.object = form.save(commit=False)
        self.object.uploaded_by = self.request.user

        title = form.cleaned_data.get("title") or form.cleaned_data["literature"].title
        dataset = Dataset.objects.create(name=title)
        self.object.dataset = dataset
        self.object.save()
        form.save_m2m()

        Crediting(dataset).make_creator(self.request.user, roles=[DATA_MANAGER])

        for assessor in self.object.reviewers.all():
            dataset.add_contributor(assessor, with_roles=[DATA_COLLECTOR])

        return redirect(self.object)


class ReviewUploadView(UserPassesTestMixin, DetailView):
    """Upload a file and see its check report (FS-010 US-4;
    docs/adr/0018-an-upload-is-checked-before-it-is-written.md).

    The upload form and its check report share one route and one response:
    a GET shows the blank form, and a POST stores the submission, runs the
    reader in ``check_only`` mode and renders the report in the same
    response — the dataset is never written to here (confirmation does
    that). The submitted file is kept regardless of whether the check
    passes, per FS-010 US-6 scenario 6.
    """

    model = Review
    template_name = "review/upload.html"
    context_object_name = "review"

    def test_func(self):
        """Allow the assessment's own uploader or any Data Curator."""
        return can_manage_upload(self.request.user, self.get_object())

    def redirect_unless_a_file_is_wanted(self, request, review):
        """Send the reader back to the assessment when it is not waiting for a file.

        Args:
            request: The request being answered.
            review: The assessment the upload page belongs to.

        Returns:
            A redirect to the assessment's page, or ``None`` when a file is wanted.
        """
        if review.wants_a_file:
            return None
        messages.error(
            request,
            _("This assessment is not waiting for a file."),
            fail_silently=True,
        )
        return redirect(review)

    def get(self, request, *args, **kwargs):
        """Show the upload form, or send the reader back if no file is wanted."""
        refusal = self.redirect_unless_a_file_is_wanted(request, self.get_object())
        return refusal or super().get(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        """Add the upload form and, if sent back, the curator's comment."""
        context = super().get_context_data(**kwargs)
        context.setdefault("form", GHFDBImportForm())
        review = self.object
        if review.sent_back:
            context.setdefault("decision_comment", review.decision_comment)
        return context

    def post(self, request, *args, **kwargs):
        """Store the submitted file and run a check-only import against it."""
        self.object = review = self.get_object()
        refusal = self.redirect_unless_a_file_is_wanted(request, review)
        if refusal:
            return refusal
        form = GHFDBImportForm(request.POST, request.FILES)
        if not form.is_valid():
            return self.render_to_response(self.get_context_data(form=form))

        uploaded_file = form.cleaned_data["file"]
        content = uploaded_file.read()
        submission = SubmittedFile.objects.create(
            review=review,
            file=ContentFile(content, name=uploaded_file.name),
            submitted_by=request.user,
        )
        try:
            outcome = import_ghfdb_template(content, review.dataset, check_only=True)
        except ValueError:
            # A deliberate header refusal, not a defect (docs/adr/0003). The raised
            # message names columns the reader cannot act on, so only the fact that
            # the template is out of date reaches the page.
            return self.render_to_response(
                self.get_context_data(form=GHFDBImportForm(), header_refused=True)
            )
        report = build_report(outcome)
        return self.render_to_response(
            self.get_context_data(
                form=GHFDBImportForm(), report=report, submission=submission
            )
        )


def _publish_if_complete(review):
    """Write the dataset public exactly when the assessment's own state reached ``COMPLETE`` (FS-010 US-6 scenario 3, US-8 scenario 2).

    A curator's confirmation and a curator's approval both make a dataset
    public through this one path rather than each writing the fields for
    itself.

    "Public" is both of the framework's fields. ``visibility`` governs the
    metadata and ``published`` governs the data beneath it, so a dataset that
    is one without the other is half-published — its record is discoverable
    while the measurements it exists to carry are not.
    """
    if review.state == States.COMPLETE:
        review.dataset.visibility = Dataset.VISIBILITY_CHOICES.PUBLIC
        review.dataset.published = True
        review.dataset.save(update_fields=["visibility", "published"])


class ReviewConfirmView(UserPassesTestMixin, SingleObjectMixin, View):
    """Confirm a checked upload, POST only (FS-010 US-6 scenario 5;
    docs/adr/0018-an-upload-is-checked-before-it-is-written.md).

    Re-runs the check against the assessment's stored file rather than
    trusting the report the uploader saw, and writes in the same
    transaction. The assessment's own state is the idempotency key: a
    confirmation for an assessment that has already moved past ``DESCRIBED``
    or ``CHANGES_REQUESTED`` is a no-op redirect, which covers both a
    doubled submission and a report that has gone stale.
    """

    model = Review
    http_method_names = ["post"]

    def test_func(self):
        """Allow the assessment's own uploader or any Data Curator."""
        return can_manage_upload(self.request.user, self.get_object())

    def post(self, request, *args, **kwargs):
        """Re-check the stored submission and confirm the assessment if it passes."""
        review = self.get_object()

        if not review.wants_a_file:
            return redirect(review.dataset.get_absolute_url())

        submission = review.current
        if submission is None:
            return redirect("review-upload", pk=review.pk)

        named = request.POST.get("submission")
        if named and named != str(submission.pk):
            messages.error(
                request,
                _(
                    "A newer file has been supplied since this report was made. "
                    "Check it and confirm its own report."
                ),
                fail_silently=True,
            )
            return redirect("review-upload", pk=review.pk)

        try:
            outcome = import_ghfdb_template(
                submission.file, review.dataset, check_only=False
            )
        except ValueError:
            # A deliberate header refusal, as on the upload page (docs/adr/0003).
            messages.error(
                request,
                _(
                    "This file's header does not match the official upload "
                    "template. Download the current version of the template "
                    "and try again."
                ),
                fail_silently=True,
            )
            return redirect("review-upload", pk=review.pk)
        if outcome.has_errors():
            return redirect("review-upload", pk=review.pk)

        submission.imported_at = timezone.now()
        submission.save(update_fields=["imported_at"])
        confirm_upload(review, request.user)
        review.save(update_fields=["state"])
        _publish_if_complete(review)

        return redirect(review.dataset.get_absolute_url())


class ReviewDecideView(UserPassesTestMixin, SingleObjectMixin, View):
    """Approve or send back a waiting assessment, POST only (FS-010 US-8).

    Curators only — ``approve`` raises ``IllegalTransition`` for anyone else
    too (states.py's own rule), but ``test_func`` refuses the request before
    that is ever reached. An assessment no longer ``AWAITING_DECISION`` is a
    no-op redirect, the same idempotency shape ``ReviewConfirmView`` uses.

    Every path returns to the assessment's own page, which is where the
    decision was made and where its outcome now reads.
    """

    model = Review
    http_method_names = ["post"]

    def test_func(self):
        """Allow Data Curators only."""
        return is_data_curator(self.request.user)

    def post(self, request, *args, **kwargs):
        """Approve or send back the waiting assessment, then redirect to it."""
        review = self.get_object()

        if review.state != States.AWAITING_DECISION:
            return redirect(review)

        action = request.POST.get("action")
        if action == "approve":
            approve(review, request.user)
        elif action == "send_back":
            send_back(review, request.user)
            review.decision_comment = request.POST.get("comment", "")
        else:
            return redirect(review)

        review.decided_by = request.user
        review.decided_at = timezone.now()
        review.save(
            update_fields=["state", "decided_by", "decided_at", "decision_comment"]
        )
        _publish_if_complete(review)

        return redirect(review)
