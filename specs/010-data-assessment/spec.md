# FS-010: Data assessment

**Serves**: G4 (The data assessment team can add datasets to the portal one at a time), G5 (Community members outside the team can upload and publish their own datasets, with nothing becoming public until the team has reviewed it), G3 (The complete GHFDB held in the portal as a collection of individual datasets, each mapped one-to-one to its reviewed literature item)

Data assessment is the one workflow by which a publication becomes a dataset in the portal. It is done by the data assessment team, whose members hold one of two roles: a Data Assessor, whose confirmed uploads wait for a decision, and a Data Curator, who may do everything an assessor may and also decides on waiting assessments, and whose own uploads are public at once. Anyone may read the list of assessments and narrow it by state and by the people involved. A member of the team starts an assessment by describing it before choosing a file: the publication, the assessors, the dates and an optional title. That creates an empty, private dataset. They then supply the completed upload template. The portal checks the file and reports what importing it would do, or what is wrong with it in the template's own rows and columns, and writes nothing until they confirm. Every submitted file is kept against the assessment. A Data Curator learns that something is waiting from a count in the navigation, and approves or sends back each waiting assessment from its own page, which anyone may read. The importer and the report as a developer calls them are FS-009's. A route into the same workflow for a researcher outside the team (roadmap R7) is declared here and not built.

## User stories

### US-1 — A visitor reads the assessments and narrows the list — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** any visitor, signed in or not, **When** any portal page renders, **Then** the navigation's Community group carries a Data Assessment entry, directly after Team, leading to the list of assessments.
2. **Given** that list, **When** it renders for any visitor, **Then** each assessment is a card that shows its state as a coloured badge, names its publication with a link to the assessment's own page, names and links each assessor with their avatar, and says who uploaded it.
3. **Given** assessments in several states by several people, **When** the visitor narrows the list by state, by assessor, by uploader or by the curator who decided, **Then** only the assessments matching every chosen filter remain, and the narrowing is carried in the address so the list can be shared and returned to.
4. **Given** the list, **When** the visitor searches it by a publication's title, **Then** only assessments of matching publications remain.
5. **Given** a person filter, **When** its choices are read, **Then** it offers only the people who hold that part on some assessment.
6. **Given** two states, **When** their badges are drawn, **Then** they are in different colours.

### US-2 — A member of the data assessment team describes an assessment before choosing a file — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a signed-in Data Assessor or Data Curator, **When** the assessment list renders, **Then** it carries a route to start a new assessment.
2. **Given** a visitor in neither role, signed in or not, **When** the list renders, **Then** the route is absent, and requesting the start page directly is refused, or sends an anonymous visitor to sign in.
3. **Given** a publication in the portal's literature catalogue, assessors and dates, **When** the form is submitted, **Then** an assessment is recorded in the Described state with that publication, its assessors, its dates and its uploader, linked to a new dataset that holds no data and is not public.
4. **Given** a publication absent from the catalogue, **When** its CSL-JSON bibliography record is supplied as a file on the same form, **Then** the publication is added to the catalogue and the assessment is linked to it.
5. **Given** neither a publication nor a bibliography file, or a file that is not a CSL-JSON record, **When** the form is submitted, **Then** it is refused, and a form refused for any reason adds no publication.
6. **Given** the title left blank, **When** the form is submitted, **Then** the dataset takes the publication's own title, and a title given is used instead.
7. **Given** a publication that already has an assessment, **When** the form names it, **Then** it is refused, naming the existing assessment's dataset.
8. **Given** a contributor profile that has never signed in, **When** it is named as an assessor, **Then** it is accepted.
9. **Given** an end date earlier than the start date, **When** the form is submitted, **Then** it is refused, naming both dates. A date that cannot be read is refused on its own field.
10. **Given** a new assessment, **When** its dataset's contributors are read, **Then** its uploader is the dataset's Data Manager, with the right to view, change and delete it and no Creator role, and each named assessor is credited as a Data Collector.
11. **Given** a bibliography file whose DOI or citation key matches a publication already in the catalogue, **When** the form is submitted, **Then** it is refused, naming that publication, and no publication is added, whether or not the catalogued one has an assessment.
12. **Given** an assessment just created, **When** the form is accepted, **Then** the reader lands on the assessment's own page.

### US-3 — A member of the data assessment team corrects an assessment's description — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** an assessment, **When** its uploader opens its Correct page and saves a change, **Then** the description is updated with the same form and checks it was created with, and they return to the assessment's own page.
2. **Given** an assessment uploaded by someone else, **When** a Data Curator opens its Correct page, **Then** they may correct it.
3. **Given** an assessment uploaded by someone else, **When** a Data Assessor opens its Correct page, **Then** it is refused, and an anonymous visitor is sent to sign in.

### US-4 — A member of the data assessment team has a file checked before anything is written — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** an assessment, **When** its uploader or any Data Curator opens its upload page, **Then** they may choose a file; a different Data Assessor is refused and an anonymous visitor is sent to sign in.
2. **Given** a valid completed template, **When** it is uploaded, **Then** the file is kept against the assessment, it is checked by running the import and rolling it back, and the assessment's dataset still holds no data.
3. **Given** a file whose name does not end in `.xlsx`, **When** it is uploaded, **Then** it is refused on the form before it is read.
4. **Given** a checked file, **When** the uploader leaves the page instead of confirming, **Then** the dataset still holds no data and the assessment can be given another file.
5. **Given** every route the portal serves, **When** their views are read, **Then** none calls the import resources directly, and the confirmation route is the only one that imports without `check_only`.

### US-5 — A member of the data assessment team reads what is wrong with a file in the spreadsheet's own terms — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a clean file, **When** its report renders, **Then** it names the sites created and updated and the determinations created and updated, and offers Confirm and import.
2. **Given** a file with faults, **When** its report renders, **Then** it says how many problems there are and lists every one together as `Row n, column "heading": reason`, the heading spelled as the template spells it, and offers no confirmation.
3. **Given** a value outside a controlled vocabulary, **When** the report renders, **Then** its line names the row, the template's column, the value and the vocabulary (FS-009 US-10).
4. **Given** a file whose header is not the official template's, **When** it is checked, **Then** the report says the header does not match and the template appears to be out of date, quotes no column name, lists no row, and the file is still kept.
5. **Given** a failing file, **When** a corrected file is uploaded against the same assessment, **Then** it is checked afresh, the earlier problems are gone, and the failing file stays retrievable.
6. **Given** a real failing file or a refused header, **When** the report renders, **Then** no internal field name, model name or traceback appears in it.

### US-6 — A member of the data assessment team confirms a checked file, and their role decides who sees the dataset — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a checked file and its uploader or a Data Curator, **When** they confirm, **Then** the import runs again on the stored file and writes it, the submission is marked written, and they land on the dataset's page.
2. **Given** a confirmation by a Data Assessor, **When** it is written, **Then** the assessment is Awaiting decision and the dataset's visibility and publication are left as they were, so an anonymous visitor cannot reach it.
3. **Given** a confirmation by a Data Curator, from Described or Changes requested, **When** it is written, **Then** the assessment is Complete and the dataset is public and published.
4. **Given** a check that reported counts, **When** the same file is confirmed, **Then** the counts written match the counts reported.
5. **Given** a confirmation already accepted, **When** it is submitted again, **Then** nothing is written a second time and the visitor still lands on the dataset's page.
6. **Given** an assessment with an earlier submission and a newer one, **When** the record is read, **Then** both are retrievable and the newer one is the current one.
7. **Given** a template whose reviewer columns are filled in, **When** it is confirmed, **Then** nothing from them is stored and the assessment's assessors are unchanged.
8. **Given** a check report for a file and a newer file supplied since, **When** the report's confirmation is submitted, **Then** neither file is written, and the reader returns to the upload page.
9. **Given** a confirmation naming a file whose header the importer refuses, **When** it is submitted, **Then** nothing is written and the reader returns to the upload page rather than meeting a server error.

### US-7 — A Data Curator sees in the navigation how many assessments are waiting — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a signed-in Data Curator, **When** any portal page renders, **Then** the Community group carries a second entry, Awaiting a decision, with the number of assessments Awaiting decision.
2. **Given** that entry, **When** it is followed, **Then** it leads to the assessment list narrowed to Awaiting decision.
3. **Given** assessments that start or stop waiting, **When** the next page renders, **Then** the count follows them.
4. **Given** a Data Assessor or an anonymous visitor, **When** a page renders, **Then** the entry is absent, and the Data Assessment entry carries no count for anyone.

### US-8 — A Data Curator approves or sends back a waiting assessment — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** an assessment Awaiting decision and a signed-in Data Curator, **When** its page renders, **Then** it offers Approve, and Send back with a box for what needs to change.
2. **Given** that assessment, **When** the curator approves it, **Then** the assessment is Complete, the dataset is public and published, the curator and the time are recorded, and they return to the assessment's page.
3. **Given** that assessment, **When** the curator sends it back with a note, **Then** the assessment is Changes requested, the dataset stays private, the note, the curator and the time are recorded, and the data already written stays in the dataset.
4. **Given** a Data Assessor, including the assessment's own uploader, **When** they post a decision, **Then** it is refused.
5. **Given** an assessment that is not Awaiting decision, **When** a decision is posted, **Then** nothing changes and the curator returns to its page.

### US-9 — A Data Assessor replaces a file that was sent back — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** an assessment sent back, **When** its uploader opens its page or its upload page, **Then** the curator's note is shown.
2. **Given** that assessment, **When** the uploader supplies a corrected file and confirms it, **Then** it is checked and written as before, over the data already in the dataset, and the assessment returns to Awaiting decision.
3. **Given** an assessment no longer Changes requested, **When** its pages render, **Then** the note from the earlier round is not shown.

### US-10 — A visitor reads an assessment's own page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** any assessment, **When** anyone opens its page, signed in or not, **Then** it shows the state, names the publication, the assessors, the uploader and the dates, and links to the publication and to the dataset.
2. **Given** an assessment with submitted files, **When** its page renders, **Then** they are listed newest first, each with its file name, who submitted it and when, and whether it was written or only checked.
3. **Given** a decided assessment, **When** its page renders, **Then** it names the curator who decided and the date.

### US-11 — A member of the data assessment team finds on an assessment's page what their role allows — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** an assessment's uploader, or any Data Curator, **When** they open its page, **Then** it offers Correct, and Supply a file while the assessment is Described or Changes requested.
2. **Given** a Data Curator and an assessment that is not Awaiting decision, **When** its page renders, **Then** no decision is offered.
3. **Given** a Data Assessor who did not upload the assessment, or an anonymous visitor, **When** they open its page, **Then** no action is offered.
4. **Given** an assessment that is Awaiting decision or Complete, **When** its uploader opens its page or its upload page, **Then** no file is offered, and the upload page returns to the assessment's page without storing a file.

### US-12 — A Portal Administrator finds assessments in the administration interface — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** the assessments changelist, **When** it renders, **Then** each row shows the assessment's id, its dataset linked by UUID, its publication's title cut to 30 characters and linked, its assessors linked, its dates and its state.
2. **Given** the changelist, **When** it is searched by a dataset's name or a publication's title, or filtered by state or by a person who assesses at least one assessment, **Then** only matching assessments remain.

### US-13 — A researcher outside the assessment team uploads into a dataset of their own, held private until a Data Curator decides

Issue: https://github.com/ihfc-iugg/ghfdb-portal/issues/356

**Acceptance scenarios**

1. **Given** a signed-in researcher in neither role, **When** they look for a way to contribute a completed upload template, **Then** they can create a dataset and upload into it through the same check, report and confirmation.
2. **Given** their confirmed upload, **When** it is written, **Then** the dataset stays private and waits for a Data Curator's decision, as a Data Assessor's does.
3. **Given** a Data Curator's approval, **When** it is recorded, **Then** the dataset becomes public; until then nothing of it is public.

### US-14 — A developer finds the Data Assessor role installed and asks the role questions in one place — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** an empty database, **When** `migrate` runs, **Then** a `Data Assessor` group exists, once, with no model permissions, and FairDM's Data Curator role is left untouched; reversing the migration removes the group.
2. **Given** a user, **When** `is_data_assessor`, `is_data_curator` or `is_assessment_team_member` is asked, **Then** it answers from group membership, a user in both groups being both, and `is_assessment_team_member` asks the database once.
3. **Given** an assessment, **When** `can_manage_upload(user, review)` is asked, **Then** it is true for its uploader and for any Data Curator, and false for a different Data Assessor and for an anonymous user.

### US-15 — A developer moves an assessment only through the transitions its states allow — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** an assessment Described or Changes requested, **When** `confirm_upload(assessment, actor)` runs, **Then** it reaches Complete for a Data Curator and Awaiting decision for anyone else; from Awaiting decision or Complete it raises `IllegalTransition`.
2. **Given** an assessment Awaiting decision, **When** `approve` or `send_back` runs for a Data Curator, **Then** it reaches Complete or Changes requested; for anyone else, or from any other state, it raises `IllegalTransition`.
3. **Given** assessments recorded before the workflow, **When** the migration to states runs, **Then** each old status maps to its new state.

## Behaviour

### The two roles

- A Data Assessor belongs to the `Data Assessor` group, which the portal creates in a data migration and gives no model permissions. A Data Curator belongs to FairDM's `Data Curator` portal role, which FairDM installs with its own permissions (FairDM [FS-003](https://github.com/FAIR-DM/fairdm/tree/main/specs/003-portal-roles)). People are given either role through FairDM's role mechanism; a person may hold both.
- Every page asks the role questions through `review.permissions`: `is_data_assessor`, `is_data_curator`, `is_assessment_team_member` (either role) and `can_manage_upload` (the assessment's uploader or any Data Curator). Roles are read at the moment of each request, so a Data Assessor made a Data Curator while an assessment of theirs waits may then decide on it.
- What each reader may do: anyone reads the list and every assessment's page; either role starts an assessment; the uploader or any Data Curator corrects it, supplies a file and confirms; only a Data Curator decides. A route is drawn only for a reader who may follow it, and each page it leads to refuses everyone else in its own right ([ADR 0017](../../docs/adr/0017-a-role-carries-the-trust-that-decides-publication.md)).
- The record is the `Review` model of the `review` app, called an assessment wherever a reader sees it. Its `reviewers` field and `heat_flow_reviews` related name hold the assessors under their older names.

### The assessments list

- `ReviewListView` at `assessments/` (`review-list`) serves every visitor. Cards come from `review/review_list_item.html`, newest end date first. The route to start an assessment is drawn by the list's own actions for `is_assessment_team_member` users.
- `ReviewFilter` searches by the publication's title (`q`) and narrows by `state`, `reviewers`, `uploaded_by` and `decided_by`, as query parameters. Each person filter offers only the people named in that part on some assessment.
- The Data Assessment entry is `assessment_entry` in `project/review/menus.py`, appended to FairDM's Community group after Team, with the `verified` icon.

### Describing an assessment

- `ReviewCreateView` at `assessments/new/` (`review-create`) refuses anyone outside both roles. `ReviewDescriptionForm` asks for a publication from the catalogue or a CSL-JSON bibliography file, the assessors (any contributor profile, `Person.objects.real()`), a start and an end date (partial dates) and an optional title.
- The form refuses a publication that already has an assessment, an end date before the start and a missing publication. It adds a publication from the bibliography file only after every other check has passed, through django-literature's `from_csl_json`. Before it does, the form looks the file's publication up in the catalogue by DOI (ignoring case and any `https://doi.org/` prefix) and then by citation key; a match refuses the file, naming the catalogued publication, so `from_csl_json`, which adds a new publication every time, is only called for one the catalogue lacks. `Review.save` also refuses a start date after the end date.
- The new dataset is named after the title or the publication, created private and unpublished by leaving FairDM's defaults alone (FairDM [FS-012](https://github.com/FAIR-DM/fairdm/tree/main/specs/012-datasets)), and credited through FairDM's contributor mechanism (FairDM [FS-008](https://github.com/FAIR-DM/fairdm/tree/main/specs/008-credit-and-access)): the uploader as Data Manager, each assessor as Data Collector (`review.roles`).
- Creating an assessment lands on the assessment's own page, which offers Supply a file.
- `ReviewUpdateView` at `assessments/<pk>/edit/` (`review-update`) uses the same form and returns to the assessment's page.

### Supplying a file and reading its report

- `ReviewUploadView` at `assessments/<pk>/upload/` (`review-upload`) shows `GHFDBImportForm`, which accepts only `.xlsx`. A POST stores a `SubmittedFile` first, then calls `import_ghfdb_template(content, review.dataset, check_only=True)` and renders `build_report(outcome)` in `review/upload_report.html` on the same page ([ADR 0018](../../docs/adr/0018-an-upload-is-checked-before-it-is-written.md)). The import, the check and the report are FS-009's.
- A header the importer refuses with `ValueError` is reported only as an out-of-date template, never with its column names. The template distributed today still carries the two misspelled columns, so it is refused until it is corrected ([ADR 0003](../../docs/adr/0003-misspelled-published-columns-are-corrected-and-rejected.md), FS-009). A workbook without a "data list" sheet, or a file that is not a workbook, ends in a server error (https://github.com/ihfc-iugg/ghfdb-portal/issues/247).
- The upload page and its Supply a file link are offered only while the assessment is Described or Changes requested (`Review.wants_a_file`). In Awaiting decision and Complete the link is not drawn, and the upload page sends the reader back to the assessment's page with a message and stores nothing.
- Checking and confirming run inside the web request, at about a hundred queries per row (https://github.com/ihfc-iugg/ghfdb-portal/issues/253).

### Confirming

- `ReviewConfirmView` at `assessments/<pk>/confirm/` (`review-confirm`) accepts POST only. For an assessment no longer Described or Changes requested it redirects to the dataset's page and writes nothing; the state is the guard against a doubled submission. Two overlapping requests can both pass it (https://github.com/ihfc-iugg/ghfdb-portal/issues/251).
- Otherwise it imports `review.current`, the most recent file submitted, without `check_only`. The report's Confirm and import button names the submission the report described, and a confirmation naming a submission that is no longer the current one, or that belongs to another assessment, writes nothing and returns to the upload page with a message. A confirmation that names none is read as naming the current one. A header the importer refuses at this point is reported on the upload page, as it is when a file is checked. A fault found at this point returns to the upload page with no report (https://github.com/ihfc-iugg/ghfdb-portal/issues/252). On success it stamps `imported_at`, applies `confirm_upload` and calls `_publish_if_complete`, which sets the dataset's `visibility` to public and `published` to true exactly when the state reached Complete.
- Writing a file follows FS-009: re-importing over a sent-back dataset updates the records it finds, and some lookups reach records held by other datasets (https://github.com/ihfc-iugg/ghfdb-portal/issues/243, https://github.com/ihfc-iugg/ghfdb-portal/issues/246). A confirmed, still private upload already counts towards the quality code of a public parent it attaches to (https://github.com/ihfc-iugg/ghfdb-portal/issues/262).

### Deciding

- `ReviewDecideView` at `assessments/<pk>/decide/` (`review-decide`) accepts POST only, from Data Curators only. `action=approve` applies `approve`; `action=send_back` applies `send_back` and stores the posted `comment` as `decision_comment`. Either records `decided_by` and `decided_at` and calls `_publish_if_complete`. Any other action, or an assessment not Awaiting decision, changes nothing. Every path returns to the assessment's page.
- Sending back removes nothing: the data stays in the private dataset and the replacement is imported over it.

### An assessment's own page

- `ReviewDetailView` at `assessments/<pk>/` (`review-detail`) serves every visitor. `review/review_detail.html` shows the state badge, the publication and dataset links, the assessors, the uploader ("Unknown" when the person is gone), Started and Completed dates, who decided and when, the old general comment when one is stored, and the submitted files newest first with a Written or Checked only badge.
- While Changes requested, the curator's note is shown above the card, as it is on the upload page. `may_manage` draws Correct and Supply a file; `may_decide` draws the decision card for a Data Curator while Awaiting decision.
- A list card cannot carry a form, so decisions are made only on this page.

### Telling a curator something is waiting

- `awaiting_decision_entry` (`AwaitingDecisionMenuItem`) is shown to Data Curators only. Its badge is `awaiting_decision_count()`, worked out again for each request, and its address is the list with `?state=` the Awaiting decision value (`narrowed_to_awaiting_decision`). No notification framework and no email ([ADR 0020](../../docs/adr/0020-a-count-in-the-navigation-is-the-notification.md)).

### States and kept files

- `States`: Described, Awaiting decision, Changes requested, Complete, each with its own badge colour (`STATE_VARIANTS`). Transitions are `confirm_upload`, `approve` and `send_back` in `review/states.py`, each taking the assessment and the acting person.
- Every submission is a `SubmittedFile` row (`file`, `submitted_by`, `submitted_at`, `imported_at`), stored under `review/submissions/<assessment id>/`, and none is removed or overwritten ([ADR 0019](../../docs/adr/0019-every-submitted-file-is-kept.md)). `Review.current` is the newest; `SubmittedFile.filename` is the stored name without its path.

### The administration interface

- `ReviewAdmin` lists assessments with their dataset, publication, assessors, dates and state, searches by dataset name and publication title, and filters by state and by person (`RelatedPersonFilter`, offering people who assess at least one assessment). Who may open the administration interface is FairDM's (FairDM FS-003).

### Outside contributors

- R7 is not built. Only the two roles may start an assessment. A researcher in neither role can still register a dataset through FairDM's own pages (FairDM FS-012) and fill it through the record forms (FS-004), and its visibility is theirs to choose there.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **One workflow carries both halves**: the upload pages and the approval step that gates them are one feature, and R7 narrows to outside contributors.
- **The role is the trust level** (ADR 0017): a Data Curator's upload is public at once, a Data Assessor's waits; no per-person setting.
- **Data Curator is FairDM's role**; the portal creates only Data Assessor, by migration, with no model permissions.
- **The check cannot be turned off** (ADR 0018), and it is the real import rolled back, never a library dry run.
- **Confirmation re-checks the stored file** and writes in the same transaction; the assessment's state guards a second confirmation.
- **Every submitted file is kept** as its own row (ADR 0019).
- **A count in the navigation is the notification** (ADR 0020), and the waiting list is a filter on the one list.
- **The list and each assessment's page are public**; only acting is restricted. Decisions live on the assessment's page because a list card cannot carry a form.
- **Public means both of FairDM's fields**, visibility and published, set together on reaching Complete.
- **The template's reviewer columns stay ignored**; the assessors come from the form.
- **Failure reasons are cleaned up in the report**, not where they are raised.
- **Assessors are credited as Data Collectors**, and the uploader, not the assessors, holds access to the dataset.

## Out of scope

- Reading the template, the checking mode and the report as a developer calls them: FS-009. The records an upload writes: FS-001. Their quality scores: FS-002. Correcting records after upload: FS-004. Their pages: FS-003.
- Demo assessments in every state, and the demo Data Assessor and Data Curator: FS-011. The one-off `repair_references` command: FS-013.
- Assessing the science of a submission inside the portal (G13, R15). Comments between assessors and curators on an assessment. Email notifications.
- FairDM's portal roles and who may open the administration interface: FairDM FS-003. Datasets, their visibility and their pages: FairDM FS-012. Publishing a dataset, and FairDM's own declared review process for publication: FairDM [FS-016](https://github.com/FAIR-DM/fairdm/tree/main/specs/016-publishing-a-dataset). Contributors and credit: FairDM FS-008. List and detail pages and the navigation: FairDM [FS-002](https://github.com/FAIR-DM/fairdm/tree/main/specs/002-portal-interface).

## Code

- `project/review/models.py` (`Review`, `Review.current`, `Review.sent_back`, `Review.wants_a_file`, `Review.state_variant`, `Review.save`, `SubmittedFile`, `SubmittedFile.filename`, `submission_upload_path`)
- `project/review/states.py` (`States`, `STATE_VARIANTS`, `IllegalTransition`, `confirm_upload`, `approve`, `send_back`)
- `project/review/permissions.py` (`DATA_ASSESSOR_GROUP`, `DATA_CURATOR_GROUP`, `is_data_assessor`, `is_data_curator`, `is_assessment_team_member`, `can_manage_upload`)
- `project/review/roles.py` (`DATA_MANAGER`, `DATA_COLLECTOR`)
- `project/review/views.py` (`ReviewListView`, `ReviewDetailView`, `ReviewUpdateView`, `ReviewCreateView`, `ReviewUploadView`, `ReviewConfirmView`, `ReviewDecideView`, `_publish_if_complete`)
- `project/review/forms.py` (`ReviewDescriptionForm`, `ends_before_it_starts`, `clean_bibliography_file`)
- `project/review/filters.py` (`ReviewFilter`, `_people_who`)
- `project/review/menus.py` (`assessment_entry`, `awaiting_decision_entry`, `AwaitingDecisionMenuItem`, `awaiting_decision_count`, `narrowed_to_awaiting_decision`)
- `project/review/urls.py` (URL names `review-list`, `review-create`, `review-detail`, `review-update`, `review-upload`, `review-confirm`, `review-decide`)
- `project/review/admin.py` (`ReviewAdmin`, `RelatedPersonFilter`)
- `project/review/apps.py` (`GHFDBReviewConfig.ready`)
- `project/review/migrations/0002_data_assessor_group.py`, `0003_review_workflow_fields.py`, `0004_submitted_file.py`, `0006_partial_dates.py`
- Templates: `project/review/templates/review/review_list_item.html`, `review_detail.html`, `upload.html`, `upload_report.html`
- `project/ghfdb/forms.py` (`GHFDBImportForm`)
- Tests: `tests/test_review/test_views.py`, `test_forms.py`, `test_permissions.py`, `test_states.py`, `test_menus.py`, `test_urls.py` (`TestNoRouteWritesWithoutChecking`), `test_models.py`, `test_migrations.py`, `conftest.py`
- Docs: `docs/guides/assessment-uploads.md`, `CONTEXT.md` (Data assessment, Publication approval, Data Assessor, Data Curator), `docs/ROADMAP.md` (R6, R7), and `docs/adr/0017-a-role-carries-the-trust-that-decides-publication.md`, `0018-an-upload-is-checked-before-it-is-written.md`, `0019-every-submitted-file-is-kept.md`, `0020-a-count-in-the-navigation-is-the-notification.md`
