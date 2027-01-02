# FS-010 decisions

Built from:

- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/005-assessment-upload-workflow/decisions.md (the opening paragraph and D1 to D37, less D24; D12, the checking mode, and D25, failure reasons, are also in FS-009's decisions; D24 records only how the tasks for the work were written, nothing about the portal, and is not carried)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/005-assessment-upload-workflow/spec.md (Clarifications, every question of both sessions; the clarification of 2026-09-15 on counting created and updated records separately is also in FS-009's decisions; and the section "Dependencies and risks")
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/005-assessment-upload-workflow/data-model.md (every section: the opening line, `review.Review`, `review.SubmittedFile`, `review.states`, "Dataset visibility" and "Groups")

Each section below keeps its own numbers. D-, FR-, SC-, US- and T-numbers belong to the old specification 005 (the assessment upload workflow, now FS-010, whose report builder and checking mode are described for a developer in FS-009). T-numbers name tasks in 005's `tasks.md`, which was not carried over; the repository's history at the commit linked above holds it. An R-number names a roadmap item in `docs/ROADMAP.md`. A path into an old specification's folder (for example `specs/004-import-upload-template/decisions.md`) names that file at the commit linked above; that decision record is now in FS-009's decisions. Where a section says "this feature", "this story" or "the specification", it means 005 and the work that built it. File paths and line numbers point into the code as it stood when each section was written; the closing section, "Where the code differs", says what the code does now.

## One workflow, and the two roles that carry trust

From 005 (its decisions.md, its data-model.md and its spec.md).

Decisions taken while specifying and planning, with the reasoning behind each. Answers short enough
to live in the specification are inlined there instead. ADR verdicts are recorded against each
decision when the work is finished, once the code that would carry them exists.

### D1 — The workflow is one feature, not two


The roadmap splits this work across two items. R6 asks for the page the team uploads through and the
validation result they read there, and says in as many words that the trust and review distinctions
separating team members from outside contributors are out of its scope. R7 asks for the role, the
private-until-reviewed rule, the approval step and the recorded decision.

Building only R6's half would mean shipping a workflow where an upload becomes public the instant it
is confirmed, then rebuilding the confirmation path a second time to put a gate in front of it. The
gate is not a decoration on the workflow, it is its last step.

This feature therefore takes R6's remaining half together with R7's first three deliverables, and R7
narrows to what it is actually about: contribution from people outside the assessment team.

**ADR:** none — a scope decision about which roadmap items this feature covers. The roadmap itself now records the outcome, and nothing downstream inherits the reasoning.

### D2 — The role is the trust level


R7's fifth deliverable reads "datasets from team members published without waiting". Taken at face
value that exempts every member of the assessment team from the gate, which is the opposite of why
the gate was asked for: the team includes student helpers and people passing through for a semester,
and their work is exactly what needs a second pair of eyes.

The alternative is a per-person trust setting, which brings an administrative surface for granting
and revoking it, a decision about who may grant it, and a second workflow for the trusted path. Two
roles already carry the distinction. A Data Curator's upload does not wait, a Data Assessor's does,
and nothing else about the two paths differs.

This supersedes R7's fifth deliverable, and R7's text is corrected on this branch rather than left
contradicting the specification.

**ADR:** docs/adr/0017-a-role-carries-the-trust-that-decides-publication.md

### D3 — The vocabulary changes rather than the code working around it


`CONTEXT.md` defines **Reviewer** as a member of the assessment team who carries out data
assessment, and **publication approval** as a separate decision made by a **data administrator**.
Those are the two roles this feature needs, under names that are no longer the agreed ones.

The glossary's own rule is that definitions describe the code as it stands. Keeping the old names
there while the code, the pages and the group names say Data Assessor and Data Curator would break
that rule on the first commit. The glossary is updated on this branch, and the existing `Reviewers`
group and `heat_flow_reviews` relation are carried into the new naming rather than left as a second
vocabulary.

**ADR:** none — a vocabulary change, carried by CONTEXT.md, which is the file that owns the project's terms.

### D9 — `Person.is_data_admin` is left alone


The framework fixes `is_data_admin` to a group named "Data Administrators" and gates its own import
and publication views on it. Renaming that group to match the portal's vocabulary would silently
switch those gates off, because the framework would then find nobody in the group it looks for.

This feature creates its own two groups alongside it and checks its own predicates in its own pages.
Whether the framework should take the group name from a setting is a question for the framework, and
it is raised there rather than worked around here.

**ADR:** none — a deliberate non-action on a framework concern, raised where it belongs rather than decided here.

### D11 — Groups come from a data migration, not a fixture


`project/review/fixtures/ghfdb_review_group.json` creates a group by loading `auth.permission` rows
pinned by primary key, which breaks whenever a migration reorders permissions, and its `loaddata`
hook is commented out of the settings so it has never run.

A data migration creates both groups in every environment with no load step and nothing pinned by
id. The fixture is deleted rather than left as a second, wrong answer to the same question.

While reading it: the group it creates is named `reviewers`, and `ReviewCreateView` requires
`Reviewers`. Django group lookups are case-sensitive, so that check could never have passed. This
feature replaces the group entirely, so the defect resolves rather than needing its own fix, and the
predicates in `review.permissions` are what stop it recurring.

**ADR:** none — how one migration is written; nothing downstream inherits it.

### D30 — "On the assessment team" is one question, asked once

The cleanup pass found `is_data_assessor(user) or is_data_curator(user)` written out in three places:
the assessment list, the description form's view, and the navigation entry. Each hit the database
twice to answer one question.

Three call sites clear the bar for naming a thing. `is_assessment_team_member` is not an abstraction
over the two role predicates — those stay, and the pages that genuinely care which role a person
holds still call them. It is the name of a question the workflow asks in its own right: the list, the
description form and the navigation entry are open to both roles and care about nothing finer.

Naming it also makes it one query instead of two, which is a consequence rather than the reason.

**ADR:** none — a local naming decision inside one application's permission module.

### D34 — Data Curator is the framework's role, not ours to create

The framework update ships four portal roles, and one of them is **Data Curator**, carrying real
model permissions. It installs the role itself and refuses to delete it, and it is the renamed
successor of the `Data Administrators` group that `Person.is_data_admin` used to check —
`is_data_admin` no longer exists.

Our migration created a group of the same name with no permissions. Whichever ran first decided what
the role meant, which is not a thing to leave to ordering.

The migration now creates only **Data Assessor**, which has no framework counterpart. The predicate
`is_data_curator` is unchanged: it asks about the same group name, which the framework now supplies.

This settles D9. The question it raised — whether the framework should stop hardcoding a group name —
was answered upstream by replacing the mechanism, and the name this feature chose turned out to be
the one the framework chose too.

**ADR:** none — D9's verdict already covers the reasoning, and the resolution is the framework's.

### Groups

`Data Assessor` and `Data Curator`, created by a data migration. The migration is idempotent and
grants no Django model permissions: access in this feature is decided by the two predicates in
`review.permissions`, and object-level permissions on a dataset continue to come from the
framework's own grant when the assessment is created.

The existing `ghfdb_review_group.json` fixture is deleted. It pins `auth.permission` rows by primary
key, which breaks whenever a migration reorders them, and the group it creates is named in a case
no code in the repository actually looks for.

### Dependencies and risks, as specified (005 spec.md)

- `Person.is_data_admin` in the framework is fixed to a group named "Data Administrators", and the
  framework's own import and publication views gate on it. Naming the portal's group differently
  without addressing that would silently disable those gates.

## The assessments list and the navigation

From 005 (its spec.md, then its decisions.md).

### Clarifications, session 2026-09-15 (005)

- **Q**: Who may see an assessment that is not theirs? **A**: anyone may see that it exists, what
  state it is in and what has been submitted against it, and only Data Curators may act on one they
  did not upload. US-1 scenario 5, US-7 scenario 6.

### Clarifications, session 2026-09-17 (005)

- **Q**: Does the waiting list need a page of its own? **A**: no. It is the assessment list narrowed
  to one state, so it is a filter rather than a page, and the filters US-1 now carries cover it along
  with every other question a reader asks of the list. The curator's count in the navigation leads to
  the narrowed list. FR-022, FR-025.

### D8 — No notification framework is added


FR-022 asks for Data Curators to be notified in the portal. Neither the framework nor its installed
addons provide any notification mechanism: there is no notifications application in
`fairdm/contrib/`, `fairdm_discussions` carries none, and the framework's own views use Django's
per-request messages, which do not survive to another user's session.

Three options were weighed. Adding a notification framework to the portal is a dependency, a data
model, a rendering surface and a settings story for one use. Email is explicitly out of the
specification's scope and is the wrong first move for a team of ten who are already in the portal
daily. Putting the count where curators already look costs nothing and is the thing they would check
anyway.

A navigation entry of their own therefore carries the count of assessments waiting on a decision and
leads to the assessment list narrowed to them. If the team finds that too quiet, email is a small
change once there is a count to send.

**ADR:** docs/adr/0020-a-count-in-the-navigation-is-the-notification.md

### D14 — The assessment list carries no filterset (US-1)


`FairDMListView` auto-generates a `django-filter` `FilterSet` from every model field when
`filterset_class` is left unset, and `Review.start_date`/`end_date` are `PartialDateField`, a type
django-filter has no mapping for — the auto-generated set raises `AssertionError` the first time
anyone requests the page.

Filtering the list is not named anywhere in spec.md or plan.md's access table for US-1, so building
a real `FilterSet` would be scope the story never asked for. `ReviewListView.filterset_fields = []`
disables the auto-generation without adding a filtering feature; a later story that does want
filtering replaces it with an explicit `filterset_class`, the pattern `fairdm.core.dataset.views.
DatasetListView` already uses.

**ADR:** none — a local accommodation of a framework limitation in one view.

### D15 — The list's route lands with the list view, and the navigation entry follows the route


Two implementation-order departures from tasks.md's listed order (T011, T012, T013, T014), both
forced by a dependency the task breakdown does not surface:

- **T014 inside T011.** This repo's own view-test convention (`tests/test_ghfdb/test_views.py`) is
  `client.get(reverse(...))`, which resolves through `ROOT_URLCONF` — there is no way to exercise
  "a direct URL is refused" (US-1's own acceptance wording) without the route already existing. T011's
  commit therefore carries the `path("assessments/", ...)` registration that is nominally T014's, and
  T014's own commit adds the confirming resolution test only.
- **T013 after T014.** `AssessmentMenuItem.check()` resolves its `view_name` through
  `flex_menu`'s `resolve_url` → `reverse()`; without `review-list` registered, the item cannot
  resolve, marks itself invisible regardless of role, and T013's own acceptance test would pass for
  the wrong reason (invisible-because-broken, not invisible-because-refused). `[P]` on T013 reads as
  "no ordering dependency on its listed neighbours" for cases where that is true; here it was not.

Every task still lands as its own commit with its own tests, in the task IDs tasks.md assigns them —
only the wall-clock order changed.

**ADR:** none — the order two tasks landed in.

### D16 — The served-list tests stop at an unrendered response


Discovered mid-story, not one of the failures already known at the starting commit: any authenticated
request that reaches this project's shared page chrome (the sidebar via `mvp`'s
`cotton/app/sidebar/index.html`, which calls `{% render_menu %}` for `AppMenu`) raises
`KeyError: 'request'`. It reproduces identically, with no `review/` code in the call stack at all, on
the pre-existing `/datasets/` page (`fairdm.core.dataset.views.DatasetListView`) for any logged-in
user — anonymous requests to the same page render fine. Instrumenting `flex_menu`'s `process_menu`
showed the first `render_menu` call for a page carries a real `RequestContext`; every subsequent call
for the same page (the sidebar and the mobile dock both call it, for `AppMenu` and
`MobileFooterMenu`) carries a plain `Context` with no request bound, consistent with `django_cotton`
re-rendering a component through `render_to_string()` without forwarding the request on a second
pass. This is upstream of `project/review/`, sitewide (every authenticated visitor to any portal page
built on this chrome hits it), and not a defect this story's files can fix, and it was raised upstream.

`ReviewListView`'s and `AssessmentMenuItem`'s own tests for the roles that should be *granted* entry
therefore stop short of forcing that render: the view's tests use `RequestFactory` and assert on the
unrendered `TemplateResponse`'s status code, and the menu item's tests call `check()` directly. Both
assert exactly what US-1 asks these two units to be responsible for — access and visibility — without
depending on chrome that is broken for reasons neither owns. The *refusal* paths (`PermissionDenied`,
the anonymous redirect) are unaffected: both short-circuit in `dispatch()`, before any template
renders, so the ordinary test client is used for them. T012's list-item-template test renders that
one template directly (`render_to_string`) for the same reason, rather than through the full list
page.

**ADR:** none — a workaround for a defect raised upstream as django-mvp/django-mvp#367; it disappears when that is fixed, and an ADR would outlive it.

### D17 — The navigation entry is wired through `apps.py.ready()`, imported via `fairdm.menus`


`review/menus.py` had no caller anywhere in the tree — `project/ghfdb/menus.py` carries the same gap
today, its one entry never actually reaching `AppMenu`, because nothing autodiscovers a `menus`
module the way Django admin autodiscovers `admin.py` (`fairdm.apps.FairDMConfig.ready()` calls
`autodiscover_modules("config")` and `autodiscover_modules("plugins")`, not `"menus"`). Without an
explicit import, `assessment_entry`'s tests would pass — importing the module for the test is enough
to register it — while the running site never showed the entry at all, exactly the gap between "the
tests are green" and "the feature works" that the tests exist to close.

`review/apps.py`'s `GHFDBReviewConfig.ready()` now imports `. import menus` explicitly. Confirmed
against the app registry directly (`root.get("AppMenu")` lists `"assessments"` among its children
after a bare `django.setup()`, with no test importing `review.menus` itself) rather than only through
the module import that would have masked the gap.

`ghfdb/menus.py`'s equivalent gap is out of `project/review/`'s scope and is left for the repo to
triage on its own — noted when the story was finished rather than fixed here.

Separately, `menus.py` imports `AppMenu` from `fairdm.menus` rather than `mvp.menus`: both name the
identical object (`fairdm/menus/__init__.py` re-exports `mvp.menus.AppMenu` unchanged, and
`project/ghfdb/menus.py` already imports it this same way), but `mvp` is only a transitive dependency
of this project's `pyproject.toml` — `poetry run deptry` flags a direct import of it as `DEP003`.
Importing through `fairdm`, which is a direct dependency, resolves the lint finding and matches the
one precedent already in the tree.

**ADR:** none — how one navigation entry is wired.

### D36 — The list is public; only adding to it is restricted

The specification as signed off refused the assessment list to anyone outside the two roles. Reviewing
the running pages, the maintainer asked for it to be public, with the create page restricted instead.

That is the right shape and the original was over-cautious. What the list shows is which publications
the team has assessed and how far each has got, which is exactly the kind of thing the portal exists
to make visible — the datasets themselves stay private until a curator approves them, and that is
where the confidentiality actually lives. Hiding the index as well protected nothing and left outside
readers unable to see that a publication was already being worked on.

US-1 is rewritten accordingly, and FR-001 with it.

The navigation entry follows the page: everyone sees it, because a public page reachable only by
typing its URL is not public in any useful sense. Hiding it was the same over-caution in a second
place, argued from the wrong end — an entry is noise when it leads somewhere the reader may not go,
and this one does not. The route to start a new assessment does lead somewhere most readers may not
go, so that stays with the two roles.

The count a Data Curator sees on the entry stays a curator's alone. It is not access control — the
same number is derivable by filtering the public list — but it answers "is there anything waiting on
me", which is a question only a curator has.

**ADR:** none — the access rule for one page, stated in the specification it belongs to.

## Describing an assessment

From 005 (its spec.md, then its decisions.md).

### Clarifications, session 2026-09-15 (005)

- **Q**: Can an assessment be started for a publication with no bibliography record at all, neither
  in the catalogue nor in a file? **A**: no. The publication link is what makes the dataset findable
  and is the one thing the template cannot supply, so it is required. US-2 scenario 2 gives the
  route for a publication that is merely absent.

### D18 — The bibliography-file path accepts CSL-JSON, not BibTeX/RIS/EndNote


`django-literature`'s own "add a publication without leaving the page" mechanism
(`ImportView`/`ImportForm`) relies on a bundled client-side JS library to parse BibTeX, RIS and
EndNote XML into CSL-JSON in the browser before posting; the server-side half only ever validates
and saves an already-parsed CSL-JSON dict (`literature.utils.csl.process_single_entry`). No
server-side parser for those three formats is installed — `pybtex` and `citeproc-py` are present
only as transitive dependencies of `django-literature` itself, unused by any of its own import code,
and `poetry run deptry` (DEP003) would refuse a direct import of either from `project/review/`
regardless. Adding a parsing dependency is out of scope (the task description's own prohibition), and wiring
`ImportView`'s browser-side flow into this form would mean adding popup-response support
(`django_addanother.views.CreatePopupMixin`) to an installed package this repository does not own.

`ReviewDescriptionForm.clean_bibliography_file` instead reads the uploaded file as a CSL-JSON
object directly (`json.loads`, stdlib only) and passes it straight to `LiteratureItem.objects.create(item=...)`
— the same dict shape `LiteratureItem.save()` already derives `type`/`title`/`issued`/`citation_key`
from. This satisfies FR-004 and US-2 scenario 2 exactly as specified (a bibliography file adds the
publication and links it without leaving the form) without a new dependency or cross-app changes.
A future story that wants BibTeX/RIS/EndNote specifically would extend `django-literature` itself,
not this form.

**ADR:** none — a format choice bounded by what parsers are available; it changes the moment a server-side parser is.

### D19 — Assessors are credited as `DataCollector`, not `DataCurator`


The retired create view (`git show 78c12d1`) credited every reviewer as a dataset contributor under
the FairDM role `DataCurator` (`fairdm.core.vocabularies.FairDMRoles`). That role name is now the
name of one of this feature's two portal groups (`review.permissions.DATA_CURATOR_GROUP`) — carrying
it forward as a contributor-role label would read as "this person is a Data Curator" on every
dataset an assessor merely helped assess, which is neither true nor what FR-016 asks for (attribution
for carrying out the assessment, not a claim about portal role). `DataCollector` — "the person(s) who
collected the data" — is the closest existing `FairDMRoles` concept to what an assessor actually did,
and is credited instead.

**ADR:** none — which credit role one relation uses.

### D20 — The uploader's object permissions reuse `assign_all_model_perms`, redirected to `uploaded_by`


`fairdm.core.dataset.views.DatasetCreateView.form_valid` — the newer, direct-dataset-creation
precedent — grants its creator five named permissions via `guardian.shortcuts.assign_perm`.
`guardian` is only a transitive dependency here (`django-guardian` is not in this project's
`pyproject.toml`), and `poetry run deptry` (DEP003) refuses a direct import of it from
`project/review/`. `fairdm.utils.permissions.assign_all_model_perms` — the helper the retired
create view already called once per reviewer — wraps the same `guardian.shortcuts.assign_perm`
call through `fairdm`, a direct dependency, and grants every permission for the `Dataset` content
type rather than a named five. `ReviewCreateView.form_valid` calls it once, for `self.request.user`
alone, which is the task description's actual correction: not the breadth of what the old code granted, but
who it granted it to.

**ADR:** none — corrects a defect in code this feature replaced, and the correct rule is stated in 0017's permission model.

### D21 — The create view's own tests call the view directly, not through `reverse("review-create")`


T014's route registration had to land inside T011's commit (D15) because the list view's own
access-control tests need a resolvable URL to exercise through the test client. T017 (the create
view) and T019 (its route) face the same dependency in principle, but T017's tests exercise
`form_valid` — POST behaviour verified against the database, not against a rendered response — so
`RequestFactory().post(...)` followed by calling `ReviewCreateView.as_view()(request)` directly
proves everything T017's acceptance asks without a route to reverse. T019 registers
`review-create` and adds its own access-control and route-resolution tests afterwards, independent
of T017's landing order, rather than repeating the forced reordering D15 recorded.

**ADR:** none — how one story's tests avoid depending on another's landing order.

### D32 — The publication is written after every other check, not during them

A publication supplied as a bibliography file was created part-way through the form's `clean()`,
before that method's own checks on the publication's uniqueness and on the date order had run. Django
calls `clean()` regardless of what field-level validation found, so a submission rejected for any
reason still left a publication behind — invisible to the person who submitted it, and unknown to
anyone who might later remove it.

Guarding the create on `not self.errors` alone is not enough, because the errors that matter most are
added by `clean()` itself, further down. The create moves to the end of the method, after everything
else has had its say.

**ADR:** none — the ordering of one form's own validation.

## Checking a file and reporting what is wrong

From 005 (its spec.md, then its decisions.md). The first clarification, D12 and D25 also bear on FS-009, which carries them for the importer.

### Clarifications, session 2026-09-15 (005)

- **Q**: Does the check report distinguish records that would be created from records that would be
  updated? **A**: yes. Re-importing a corrected file over a private dataset is the expected path
  after a send-back, and a report that counts only totals would tell the uploader nothing about
  whether their correction landed. FR-009.
- **Q**: Is the check's report tied to the file that produced it? **A**: yes, and the confirmation
  re-runs the check rather than trusting the stored report, which is what makes FR-024 and the
  stale-report edge case safe.

### D4 — The template's reviewer columns stay ignored


The upload template carries columns naming who reviewed what, and FS-009 already accepts and ignores
them. This feature does not start reading them: the same information is collected on the form that
precedes the upload, where it can be checked against real contributor profiles instead of arriving
as free text in a spreadsheet cell.

That makes the form the authority and the columns vestigial, which is the intended direction. The
columns stay accepted-and-ignored rather than becoming an error, because the template is not ours to
change and a file that fills them in is not wrong.

**ADR:** none — the behaviour and its reasoning were settled by FS-009 and are unchanged here.

### D5 — The check cannot be turned off


The obvious shape for this is a checkbox offering a trial run. It was rejected.

A checkbox has to be defaulted, and whichever way it is defaulted the other setting is one click
away from writing unexamined data into a shared database with no undo. The people most likely to
click past it are the ones the gate exists for. The check costs one extra page in the flow and
removes a class of accident entirely, so it is unconditional, and a test enumerates the write paths
to keep it that way.

**ADR:** docs/adr/0018-an-upload-is-checked-before-it-is-written.md

### D12 — The checking mode uses an outer rollback, never `dry_run=True`


The plan first proposed running both import passes with `dry_run=True`. The design review caught it,
and the record it cited settles the question rather than opening one.

`specs/004-import-upload-template/decisions.md` D16 tested this directly while building the reader.
`import_data()` wraps each resource in its own savepoint, and `dry_run=True` rolls that savepoint
back at the end of the same call, before the next pass runs. The child pass resolves its parent
through `ID_parent` and coordinates, so it needs the parent pass's rows visible mid-transaction. A
parent import run with `dry_run=True` leaves zero rows visible to a query issued immediately
afterwards inside the same outer transaction. Calling both passes that way would refuse every file,
clean ones included, for a reason that has nothing to do with the file.

The checking mode therefore runs both passes for real and rolls the outer transaction back
unconditionally: `if check_only or outcome.has_errors(): transaction.set_rollback(True)`. That is
the mechanism `importers.py` already uses for the error case, already verified in this repository,
and it adds no new code path.

The lesson worth keeping is not about savepoints. A decision this project had already made
empirically, one feature earlier, in the same file, was re-derived from first principles and got a
different answer. The prior feature's `decisions.md` is part of the codebase for the next feature
that touches the same code.

**ADR:** none — FS-009's own decision record already carries this at the code, in the comment above the rollback it explains. A second record would be a second place to keep in step.

### D25 — Failure reasons are sanitized in `report.py`, not at their source


T028's deny-list test (FR-013: no internal field name, model name or traceback reaches a failure
report) failed on its first run against real data, not a contrived one: `RelatedModelWidget.clean()`
and `set_m2m_relations()` (`project/ghfdb/resources/widgets.py`) both prefix a wrapped sub-field's
error with `self.model.__name__` — e.g. `"HeatFlowSite: Column 'environment': Invalid value ..."` —
to help a developer reading raw `import_export` output place the fault. And a child row whose parent
failed to import reaches `import_export`'s own `ForeignKeyWidget`, which raises Django's default
`Model.DoesNotExist` — `"ParentHeatFlow matching query does not exist."` — naming the model class
directly. Neither is this story's own code, and neither is something a caller can pass a flag to
suppress.

The fix landed in `project/ghfdb/report.py`'s `_base_error_failures`, not in the widgets or in
`import_export` itself. That module already exists to turn raw `Result` data into the report FR-012
requires — translating Django field names to template column names is its established job — and it
is the one seam every failure this checking pipeline can produce already passes through before
reaching a template. `_sanitize_reason` handles the two known leaks: where the message carries an
embedded `Column '...'` marker (`RelatedModelWidget`'s own wrapping), everything before that marker
is dropped, reusing the same regex `_column_from_message` already searches with for column
extraction; Django's `"... matching query does not exist."` pattern is replaced with a generic,
still-actionable message pointing the reader at the row's other reported problem rather than at the
model that failed to resolve. The row is still reported in both cases — only the leaking text is
replaced, not the failure itself.

Editing `widgets.py` to stop building model-named messages was considered and rejected: that
message is also read directly by developers debugging raw `Result` output outside this report (the
admin's own django-import-export UI, for one), so removing the model name there would trade a
leak in one reader-facing surface for a real loss of information in another. Sanitizing at the
report boundary fixes the one surface FR-013 actually governs.

**ADR:** none — where one sanitisation step sits within the reporting layer 0018 describes.

### Dependencies and risks, as specified (005 spec.md)

- **The distributed upload template is refused by ADR 0003.** Both misspelled column headings
  (`tc_pT_fuction`, `Ref_ISGN`) are still present in the template the team fills in today, and the
  reader refuses a file carrying either on its header before reading a row. This feature ships the
  refusal intact, with a message naming the template as outdated. Until the template is corrected
  upstream, no real file passes these pages. The correction is outside this feature and has to be
  chased alongside it.

## Confirming, keeping every file, and who sees the dataset

From 005 (its decisions.md, then its data-model.md).

### D6 — Confirmation re-checks rather than trusting its report


The report a user confirms was produced at some earlier moment, against data that may since have
moved. Storing the report and writing from it would mean writing numbers the portal no longer
believes.

Re-running the check at confirmation and writing from that run keeps the report honest and makes a
duplicate submission harmless, at the cost of one more read of a file that is already stored. The
assessment's own state is the idempotency key, so one mechanism covers both the double submission
and the stale report.

**ADR:** docs/adr/0018-an-upload-is-checked-before-it-is-written.md — the mechanism that makes the guarantee in 0018 hold, recorded there rather than as a second ADR.

### D7 — Every submitted file is kept, including the rejected ones


The stated reason for keeping the file at all is traceability from a dataset back to the spreadsheet
it came from. A single file that is overwritten by the next submission satisfies that only for
assessments that succeeded first time, and the interesting case is the one where a curator sent
something back.

Files are therefore rows against the assessment rather than a field on it. The current submission is
the most recent row, read through a property, so there is no second pointer to keep in step.

**ADR:** docs/adr/0019-every-submitted-file-is-kept.md

### D23 — Writing on confirmation and its double-submission guard land as one commit


D6 makes confirmation's re-check-and-write and its double-submission guard the same mechanism: the
assessment's own state is what both a stale report and a second POST have to pass. Building T022's
write path without also gating it on `review.state` would mean shipping a working confirm view that
writes twice on a repeated POST for one commit's worth of work — a state the story's own D5 (the
check cannot be turned off) and D6 exist specifically to rule out. The two tasks' tests (writing and
idempotency) landed in the same commit rather than the guard being added as an afterthought once
T023's test caught its absence.

**ADR:** none — two tasks in one commit.

### D26 — The curator half of making a dataset public is blocked: `Dataset.published` does not exist in the pinned `fairdm`


`data-model.md` ("Dataset visibility") and `research.md` ("Visibility is two fields, not one") both
state "public" means `Dataset.visibility` set to its public value **and** `Dataset.published` set
true, reading directly from `fairdm.core.dataset.models`. Confirmed against the actual installed
package rather than the docs describing it, per the task description's own ritual: `Dataset._meta.get_fields()`
against the pinned commit (`poetry.lock`'s `resolved_reference`, `8c9290f4b01365688117be69a5c1885d18
15a3b1`) lists no `published` field, and `dir(Dataset)` finds no attribute of that name at all — not
a missing migration, the field is not declared on the model class this dependency version installs.
Fetched `fairdm/core/dataset/models.py` from `FAIR-DM/fairdm`'s `main` branch directly (2026-09-16)
and found `published = models.BooleanField(...)` there, plus a `DatasetQuerySet.published` filter
method — the field exists upstream, added to `main` after the commit this repository's `poetry.lock`
resolved to. This is a dependency-version gap, not a mistake in either design doc.

Setting only `visibility = PUBLIC` on the curator path and leaving `published` alone (because it
cannot be set) was considered and rejected: every enforcement point read for this story
(`DatasetManager.get_queryset`, `fairdm.contrib.plugins.mixins.dataset_is_visible`) currently checks
`visibility` alone, so a visibility-only write would make the dataset fully public today — and then
silently regress once the `fairdm` pin is next bumped and `published` starts defaulting `False` on
every dataset already marked public this way, reproducing exactly the half-published state
data-model.md names as the failure mode to avoid, for every curator-confirmed dataset created before
the bump. No code was written for the curator branch of T029 as a result.

Bumping the `fairdm` git pin was considered and rejected as something to do unilaterally inside this
story: `poetry.lock` regeneration against a moving `HEAD` reference can pull in unrelated upstream
changes, is a dependency-version decision outside the authority of whoever implements a story, and the task description's own prohibitions ("do not add any new dependency") place dependency changes out of this story's scope even
though this is technically a version bump rather than a new package. Resolving D26 is a prerequisite
for T029's curator branch, tracked as follow-up work rather than attempted here.

**ADR:** none — superseded by D27, which records the cause and the corrected design.

### D27 — A dependency claim is checked against the resolved package, never a sibling checkout


US-5's T029 was described as making a dataset public by setting two fields, `Dataset.visibility` and
`Dataset.published`. The second does not exist on the framework version this project resolves. Whoever implemented it verified that against the running model class rather than accepting the task description, reported
it as a blocker, and wrote no code for it. That was the right call.

The error is upstream of the task description, in `research.md`. The field was read from the framework's working
checkout on this machine, which tracks its development branch, rather than from the package in this
project's virtualenv. The two share a name and a version number and carry different code. The
development branch has `published`; the resolved release does not.

On the resolved version, public means `visibility = Visibility.PUBLIC` and nothing else. The default
manager excludes private datasets, so the guarantee the specification asks for holds with one field.
When the pin moves to a release carrying `published`, both the confirmation path and the approval
path must set it alongside `visibility`.

T029 moves into US-6 rather than being patched into a finished story. A curator's confirmation and a
curator's approval make a dataset public by the same mechanism, so the behaviour belongs in one place
and was split across two stories by an accident of decomposition.

**ADR:** none — a rule about how this project verifies a dependency claim, not about the portal's architecture.

### D35 — Public means both fields again

`Dataset.published` exists on the updated framework version. D27 recorded that it did not, and that
when the pin moved, both the confirmation path and the approval path would have to set it beside
`visibility`. The pin has moved.

`_publish_if_complete` now writes both, and the tests assert both — including that the private paths
leave both alone. `visibility` governs the metadata and `published` governs the data beneath it, so a
dataset that is one without the other is half-published: its record discoverable while the
measurements it exists to carry are not.

**ADR:** docs/adr/0017-a-role-carries-the-trust-that-decides-publication.md — the ADR describes what
publication means for this workflow, and this is that meaning becoming whole.

### The data model as planned (005 data-model.md)

One model changes, one is added, and nothing existing is removed.

#### `review.Review` — the assessment record

Kept as they are: `literature` (OneToOne, the publication), `dataset` (OneToOne), `reviewers`
(ManyToMany to `contributors.Person`), `start_date`, `end_date`, `comment`.

Added:

| Field | Type | Why |
|---|---|---|
| `uploaded_by` | FK to `contributors.Person`, set when the assessment is created | Who holds the assessment. The manage level on the dataset follows this, not the assessor list, because an assessor may be an unclaimed profile with no account. Set at creation rather than at first upload, because the upload page is gated on it and the person who described the assessment is the person who must be able to reach that page next. |
| `state` | small integer, choices from `review.states` | Where the assessment has got to. Replaces the current three-value `status`. |
| `decided_by` | FK to `contributors.Person`, null | The curator who approved or sent back. |
| `decided_at` | datetime, null | When that decision was made. |
| `decision_comment` | text, blank | What the curator said when sending it back. |

The existing `status` field is migrated into `state` rather than kept alongside it. Two fields both
describing where an assessment has got to is how they drift apart.

`reviewers` keeps its current meaning: the people who carried out the assessment, credited as
contributors on the dataset. It is not an access-control list and never has been.

#### `review.SubmittedFile` — the files, all of them

A file per submission rather than a field on the assessment, because a curator can send an
assessment back and the replacement must not erase what was rejected. FR-015 asks for exactly that,
and a single `FileField` satisfies it only for assessments that succeed first time.

| Field | Type | Why |
|---|---|---|
| `review` | FK to `Review`, related name `submissions` | Its assessment. |
| `file` | FileField, upload path scoped to the assessment | The template as supplied. |
| `submitted_by` | FK to `contributors.Person` | Who submitted this one. |
| `submitted_at` | datetime, set on creation | Ordering, and the audit trail. |
| `imported_at` | datetime, null | Set when this file's contents were written. Null means checked but never confirmed. |

The current submission is the most recent row. The assessment reads it through a property rather
than caching a pointer, so there is one source of truth.

#### `review.states` — the state vocabulary

| State | Meaning | Reached from |
|---|---|---|
| `DESCRIBED` | The publication, assessors and dates are recorded. No file yet. | Creation |
| `AWAITING_DECISION` | A file has been confirmed and written. The dataset is private, waiting on a curator. | `DESCRIBED` or `CHANGES_REQUESTED`, by an assessor confirming |
| `CHANGES_REQUESTED` | A curator sent it back. The dataset stays private and a replacement file is expected. | `AWAITING_DECISION` |
| `COMPLETE` | Either a curator approved it, or a curator uploaded it themselves. The dataset is public. | `AWAITING_DECISION` by approval, or `DESCRIBED` directly when the uploader is a curator |

Four states, five transitions, and every one of them is an action a person takes. Nothing transitions
on a timer or a signal.

Transitions live beside the states as functions taking the assessment and the acting person, so the
rule that only a curator may reach `COMPLETE` from `AWAITING_DECISION` is enforced in one place
rather than in each view.

#### Dataset visibility

"Public" means `Dataset.visibility` set to `Visibility.PUBLIC`. On the framework version this
project resolves, that is the whole of it: `Visibility` offers Private and Public, the field defaults
to Private, and the default manager excludes private datasets, so a private dataset is absent from
every ordinary query rather than merely unlabelled.

`visibility` defaults to private on creation, so an assessor's path sets nothing and a curator's path
sets it. That asymmetry is deliberate: the private outcome is what happens when no code runs, which
is the safe direction for a default to fail in.

A second field, `Dataset.published`, exists on the framework's development branch and is not present
on the version resolved here. When the dependency pin moves to a release carrying it, a curator's
confirmation and a curator's approval both have to set it alongside `visibility` — the two govern
different things, and a dataset that is one without the other is half-published. Nothing in this
feature may reference it before then.

## An assessment's own page and the decision on it

From 005 (its spec.md, then its decisions.md).

### Clarifications, session 2026-09-15 (005)

- **Q**: When a Data Curator sends an assessment back, what happens to the data already imported
  from the rejected file? **A**: it stays, and the replacement file is imported over it in the same
  way a re-import behaves elsewhere. Removing it would mean a deletion path that exists nowhere else
  in the portal, and the dataset is private throughout, so nothing incorrect is visible. Recorded in
  US-6 scenario 4.

### Clarifications, session 2026-09-17 (005)

- **Q**: Where is an assessment decided on? **A**: on its own page, which is also where its
  submissions, its publication and its dataset are reached. US-7, FR-019, FR-027.
- **Q**: Does supplying a file move onto that page too? **A**: no. Uploading is a step with its own
  report and confirmation, and folding it into the page that describes the assessment would put two
  unrelated states on one screen. The page links to it. FR-029.
- **Q**: Do assessors and curators discuss an assessment on its page? **A**: not in this feature.
  Threaded comments are worth having and the portal already carries a commenting system, but how it
  attaches here has details to settle first, so the only text an assessment carries remains the note
  a curator leaves when sending it back. FR-028.

### D28 — A list row cannot carry a form

`FairDMListView`'s stock rendering builds `list_item_template` cards through `mvp`'s
`render_list_item` template tag, which calls `render_to_string(template_name, new)` with a plain
dict — no `request` — because `c-page.list` calls it from inside `list_view.html` without passing
the page's own context through. A `{% csrf_token %}` inside a template rendered that way has no
`csrf_token` in its context and renders nothing usable, so a `<form>` built there fails CSRF
validation on every submission, silently, since nothing surfaces the missing token at render time.

This is why approving and sending back are not controls on a row. They live on the assessment's own
page, which is rendered the ordinary way through its view's `TemplateResponse` and therefore has a
token. The rows stay read-only cards through the stock mechanism.

Revisit if: `FairDMListView`'s card mechanism gains a way to pass `request` through to
`render_list_item`. Even then a decision belongs on the page describing what is being decided, so
this would change nothing here.

**ADR:** none — how one page renders its rows.

### D37 — The waiting list is a filter, and the assessment gets a page

Walking the running pages, the maintainer asked for the decision queue to go, for the assessment list to be
filterable, and for each row to open onto a detail page where the assessment is acted on.

The queue was the assessment list filtered to one state, given a route, a view, a template and a
row template of its own. Everything it showed the list already had, and every question it could not
answer — who assessed this, who uploaded it, who decided on it — the list could not answer either.
Making those questions filters answers all of them with one page, and the waiting list falls out as
one of the answers rather than being built separately.

The detail page is what the record never had. An assessment was reachable only as a row and an
upload form, so there was nowhere to see what had been submitted, what a curator had said, or where
the data went. It is also where deciding belongs: a list row cannot carry a form at all (D28), which
is why approving and sending back were confined to a page of their own in the first place.

Uploading keeps its own page. It carries a check report and a confirmation, which are a sequence
rather than a description, and folding them into the page that describes the assessment would put
two unrelated states on one screen. The detail page links to it, as it links to correcting the
description.

Comments are not part of this. Assessors and curators discussing an assessment on its page is worth
having and the portal already carries `django-comments-xtd` through the framework, but how it
attaches here has details to settle first. The only text an assessment carries remains the note a
curator leaves when sending it back.

The queue's route, view and two templates go. The assessment's own page and the correction form
arrive, and between them absorb what the queue did.

**ADR:** docs/adr/0020-a-count-in-the-navigation-is-the-notification.md is amended rather than
superseded — the count is still the notification, and what it now leads to is the narrowed list. The
rest is page structure, which belongs in the specification.

## Tests, settings and the roadmap

From 005 (its decisions.md and its spec.md).

### D10 — SC-006 is amended to match the constitution


The specification as signed off asked the `review` application to meet "the coverage floor the
constitution sets". The constitution sets none: Article I says in terms that coverage is a guide to
find untested paths, not a condition for merging.

The criterion is amended to what the constitution actually requires, which is that every behaviour
added or changed here is tested, in a tree mirroring `project/review/`. This narrows nothing and
adds nothing, so it does not reopen the gate.

**ADR:** none — a correction to this feature's own specification, with no life beyond it.

### D13 — Superseded views are deleted in the same phase that changes the record


`project/review/` holds views, forms, an admin registration and a card template that read
`Review.status` and a `Reviewers` group, both of which this feature removes. The plan left their
removal implied by a structure diagram rather than stated as work.

They are deleted in the foundational phase, in the same commit range that changes the field, with a
test asserting no reference survives. A tree carrying two answers to the same question is how the
next reader picks the wrong one, and a structure diagram is not a task anybody executes.

**ADR:** none — sequencing within this feature's own phases.

### D22 — `review.views` imports GHFDB symbols as `project.ghfdb.*`, and `deptry` is told so


`ghfdb.apps.GhfdbConfig` registers itself under the dotted name `project.ghfdb` rather than the bare
`ghfdb` its sibling apps (`heat_flow`, `review`) use — an existing inconsistency this story did not
introduce and has no reason to correct (`ghfdb.apps.py` is outside `project/review/`'s scope, and
the fix would ripple through every existing `project.ghfdb.*` import in `tests/test_ghfdb/`).
A first attempt at `from ghfdb.importers import import_ghfdb_template` in `review/views.py` failed
at collection with `RuntimeError: Model class ghfdb.models.GHFDBRelease doesn't declare an explicit
app_label` — the bare path re-executes the whole `ghfdb.models`/`ghfdb.resources` chain under a
module identity Django's app registry never registered, since the registry populated
`project.ghfdb.models` instead. `tests/test_ghfdb/test_importers.py` already imports through
`project.ghfdb.importers` for the same reason. `review/views.py` now does the same, which left
`poetry run deptry` flagging `project` as an undeclared dependency (`DEP001`) — `project` is this
repository's own source root (`pythonpath = ["project"]`), not a package deptry can see any other
way, so it joins `ghfdb`/`heat_flow`/`review` in `[tool.deptry] known_first_party`.

**ADR:** none — an import path and the dependency check that reads it.

### D29 — R6 converts to prose on delivery; R7 keeps only its undelivered deliverable


T039 asked for R6 marked delivered and R7 narrowed. R6's own bullet-list "Deliverables"/"Out of
scope" shape is how every still-open roadmap item is written; every already-delivered item (R1, R2,
R4) drops that shape for a paragraph describing what the portal now does. R6 follows the delivered
convention rather than keeping its bullets with a status tag changed, since the bullets describing
what would be built read as future tense once it exists.

R7's original six deliverables include three this feature actually built as infrastructure — the
role, the private-until-approved rule, and the approval step — but only for the assessment team's
own uploads (D1). Nothing yet lets a person outside both roles create a dataset at all, so that
remains R7's real gap. Its deliverables list is trimmed to that one route plus its test coverage,
and its intro paragraph says plainly that the mechanism already exists and names what is missing,
rather than re-listing finished work as still to do.

The new guide (T040) is linked only from `docs/index.md`'s toctree, not from
`docs/guides/introduction.md`'s prose list of GHFDB-specific guides — that list does not mention
`importing-data.md` either, so it already omits an existing guide and fixing it is outside this
scope.

**ADR:** none — the roadmap records its own state; that is what the roadmap is for.

### D31 — Anything relaxed in the settings module is relaxed in production

The review found that `ALLOWED_HOSTS = ["*"]`, `SESSION_COOKIE_SECURE = False` and
`CSRF_COOKIE_SECURE = False` had been written unguarded into `config/settings.py`, to let a
development server answer on a hostname other than localhost.

`deploy/Dockerfile` sets `DJANGO_SETTINGS_MODULE=config.settings` alongside
`DJANGO_ENV=production`. That is the same module. The comment written above those lines claimed the
opposite — that `config/production.py` supplied production's own values — and that claim was asserted
from the file's name without being checked. `config/production.py` carries object-storage settings
and nothing about hosts or cookies.

Shipped, this would have accepted any Host header on the public site and sent the session and CSRF
cookies unencrypted.

The three lines are now inside `if os.environ.get("DJANGO_ENV", "development") == "development":`,
and a test reads the module's own source to assert none of them is ever assigned unconditionally
again. The test was confirmed to fail with the unguarded version reinstated before being accepted.

The general rule: this project has one settings module for every environment, so a relaxation written
there is a relaxation everywhere, and a comment asserting otherwise is worth less than the one command
that checks.

**ADR:** none — a guard on this project's own settings module, recorded here and enforced by a test
rather than by a document.

### D33 — Environment settings live in their own module, and the framework now supplies them

The framework resolves `config/<DJANGO_ENV>.py` beside the settings module and applies only the one
matching the running environment. The relaxations a development server needs — `ALLOWED_HOSTS`, the
two cookie flags — move into `config/development.py`, which nothing in production loads.

This replaces the environment guard written inside `config/settings.py`. The guard was correct and
the separation is better: a reader of `config/development.py` can see at a glance that everything in
it is development-only, where a guard buried in a shared module relies on each reader noticing the
condition.

The test that enforces this now asserts both halves — that the shared module relaxes nothing, and
that the development module carries each relaxation.

**ADR:** none — how this project arranges its own settings, and the arrangement is the framework's
convention rather than a decision of ours.

### Dependencies and risks, as specified (005 spec.md)

- The `review` application has no tests today, so this feature carries the cost of establishing its
  test structure as well as covering its own work.

## Where the code differs

The sections above are kept as they were written. Where the code no longer matches them, this is what it does now, checked against the code at the commit this file was built from.

- **Groups (D11, data-model.md "Groups").** Only `Data Assessor` is created by the portal, in `project/review/migrations/0002_data_assessor_group.py` (`create_group`). `Data Curator` is FairDM's portal role (D34; FairDM [FS-003](https://github.com/FAIR-DM/fairdm/tree/main/specs/003-portal-roles)). The fixture `project/review/fixtures/ghfdb_review_group.json` is gone.
- **`Person.is_data_admin` (D9, plan, "Dependencies and risks").** It no longer exists in FairDM. The group it read was renamed to FairDM's Data Curator role (D34), and `review.permissions.is_data_curator` asks about that group by name (`DATA_CURATOR_GROUP`).
- **Who holds the dataset (research "The assessment record already exists, partly", D20).** `ReviewCreateView.form_valid` no longer calls `assign_all_model_perms`. It calls `Crediting(dataset).make_creator(self.request.user, roles=[DATA_MANAGER])`, which lists the uploader on the dataset as its Data Manager, at the manage level and with no Creator role. `DATA_MANAGER` is in `project/review/roles.py`.
- **How assessors are credited (D19).** The role is named by its concept's address, `review.roles.DATA_COLLECTOR` (`CONTRIBUTOR_ROLES` + `/data-collector`), passed to `dataset.add_contributor(assessor, with_roles=[DATA_COLLECTOR])`, rather than by a `FairDMRoles` member. The meaning, data collector, is unchanged.
- **The bibliography file (D18).** The parsed CSL-JSON record is turned into a publication by django-literature's `literature.converters.from_csl_json`, called at the end of `ReviewDescriptionForm.clean` (D32), not by `LiteratureItem.objects.create(item=...)`. `from_csl_json` adds a new publication every time, so the form first refuses a file whose DOI or citation key is already in the catalogue, naming the catalogued publication.
- **Public means both fields (research "Visibility is one field…", data-model.md "Dataset visibility", D26, D27).** `Dataset.published` exists on the FairDM version the portal now uses, and `_publish_if_complete` in `project/review/views.py` sets `visibility` to public and `published` to true together (D35).
- **The list's filters (D14).** Superseded by D37. `ReviewListView` sets `filterset_class = ReviewFilter` (`project/review/filters.py`), which searches by the publication's title and narrows by state, assessor, uploader and deciding curator.
- **Tests of the served list (D16).** The list's access tests now request the page through the test client and read the rendered response for every reader, signed in or not (`tests/test_review/test_views.py::TestReviewListViewAccess`). The menu entries are still tested by calling `check()` directly.
- **Menus (D17, research "Views and menus").** `project/review/menus.py` is live and holds two entries at the end of FairDM's Community group: `assessment_entry`, shown to everyone (D36), and `awaiting_decision_entry`, a Data Curator's alone. django-flex-menus now discovers every installed app's `menus` module itself (`flex_menu/apps.py`), which is how `project/ghfdb/menus.py` reaches the menu. `GHFDBReviewConfig.ready()` still imports `review.menus` explicitly, and its comment saying nothing discovers a `menus` module is out of date.
- **Package manager (D17, D18, D20, D22, D26).** The project uses uv and `uv.lock`, not Poetry. `deptry` still reads `[tool.deptry] known_first_party` in `pyproject.toml`, which lists `project` as D22 says.
- **Settings (D31).** Superseded by D33. `config/settings.py` relaxes nothing. `ALLOWED_HOSTS` and the two cookie flags are set in `config/development.py`, and the image sets `DJANGO_ENV=production` and `DJANGO_SETTINGS_MODULE=config.settings` in `Dockerfile` at the repository root, not `deploy/Dockerfile`.
- **Dates (data-model.md `review.Review`, D14).** `start_date` and `end_date` are partial dates (`PartialDateField`, migration `0006_partial_dates.py`). The form compares them with `ReviewDescriptionForm.ends_before_it_starts`, and `Review.save` refuses a start after the end. `uploaded_by` and `decided_by` are kept null when their person is deleted (`SET_NULL`); `state` is an `IntegerField` over `States`.
- **The check report is tied to its file (clarification 2026-09-15, the fifth question; D6).** The confirmation form carries the id of the submission its report described, and `ReviewConfirmView.post` refuses one that is no longer `review.current`, so a file submitted after the report was shown is never written by it. A confirmation naming no submission is read as naming the current one.
- **Where a person lands (data-model.md `review.Review`, `uploaded_by`).** `ReviewCreateView.form_valid` redirects to the assessment's own page, which offers Supply a file, and `ReviewConfirmView.post` to the dataset's page.
- **The research's line numbers.** `project/ghfdb/resources/child.py:68` and `child.py:469` no longer point at the parent lookup; `_resolve_parent_by_location` is still in that file.
