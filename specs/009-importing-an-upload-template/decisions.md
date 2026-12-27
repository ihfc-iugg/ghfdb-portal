# FS-009 decisions

Built from:

- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/004-import-upload-template/decisions.md (every section: the opening and D1 to D7, D9 to D27)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/004-import-upload-template/spec.md (Clarifications, every question)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/003-ghfdb-import-export/spec.md (the dated header lines on import: "Refined: 2026-04-15", the bugfix lines for BUG-002 to BUG-009, "Refined: 2026-04-20", and the "Bugfix: 2026-04-23 [BUG-010]" line, whose fourth item is FS-009's and whose first three are FS-006's; the overview's opening and its first two items, and its paragraph on vocabulary normalisation, which FS-006 also carries; user story 2's text, its reason for priority and its independent test. The "Refined: 2026-04-23" line, the export item, the out-of-scope line and user story 3 are FS-006's)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/003-ghfdb-import-export/data-model.md (the overview, the entity relationship summary, `GHFDBImportFormat`, the `widgets.py`, `parent.py` and `child.py` modules; the column order constants and the `export.py` module are FS-006's)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/003-ghfdb-import-export/bugs/BUG-002.md, [BUG-003](https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/003-ghfdb-import-export/bugs/BUG-003.md), [BUG-004](https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/003-ghfdb-import-export/bugs/BUG-004.md), [BUG-005](https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/003-ghfdb-import-export/bugs/BUG-005.md), [BUG-006](https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/003-ghfdb-import-export/bugs/BUG-006.md), [BUG-007](https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/003-ghfdb-import-export/bugs/BUG-007.md), [BUG-008](https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/003-ghfdb-import-export/bugs/BUG-008.md) and [BUG-009](https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/003-ghfdb-import-export/bugs/BUG-009.md) (each one's description, root cause and the code changes and regression tests its recommended fix or follow-up steps name; their traceability sections, which list `spec.md`, `plan.md` and `tasks.md` items, and their steps for updating those files were not carried)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/005-assessment-upload-workflow/decisions.md (D12, the checking mode, and D25, failure reasons; every other section is FS-010's)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/005-assessment-upload-workflow/spec.md (the clarification of 2026-09-15 on counting created and updated records separately; every other clarification is FS-010's)

Each section below keeps its own numbers. D-, FR-, SC-, US-, T- and BUG-numbers belong to the old specification named in the section's "From" line: 004 (importing a completed upload template, now FS-009), 003 (the import and export pipeline, now FS-009 for import and FS-006 for export) and 005 (the assessment upload workflow, now FS-010, whose report builder and checking mode are in FS-009). 004's decisions run from D1 to D27 with no D8. DR-001 to DR-003 are the design review findings listed in 004's D6, and TC01 is the follow-on task 004's D13 describes. In the sections from 003, FR-, SC- and scenario numbers refer to April 2026 versions of 003's specification, some of whose requirements are no longer in its file, and the proxy over `HeatFlow` is still called `GHFDB`, its name then. T-numbers name tasks in the old specification's `tasks.md`, which was not carried over; the repository's history at the commit linked above holds it. An R-number refers to a roadmap item, numbered as `docs/ROADMAP.md` stood when the section was written. A path into an old specification's folder (for example `specs/004-import-upload-template/decisions.md`) names that file at the commit linked above. Where a section says "this feature", "this story", or "this specification", it means the old specification it came from and the work that built it.

## The upload template and its header

From 004 (its decisions.md and spec.md), then from 003 (its spec.md, data-model.md and BUG-004).

Rationale too long to sit inside `spec.md`, plus every ambiguity resolved without asking.

### D3 — The official template is the fixture


**Ambiguous because** three spreadsheet fixtures already exist in the test suite and could have been
extended.

**Chosen**: the work is built and tested against an unmodified copy of the published template. The
existing fixtures are hand-built hybrids, and the column constants in the code disagree with the
template on ten names, so the current tests establish nothing about a real upload.

**Defensible because** the feature's whole claim is that the file the assessment team fills in can be
read. A fixture nobody uses cannot support that claim.

**ADR:** none — a fixture choice, carried by the tests that use it rather than by a record about the codebase.

### D4 — No revision marker, so the header is the detection


**Ambiguous because** nothing inside the template says which revision of it a file is, so a revised
template that renames, adds or drops a column would be discovered only when a header stopped
matching.

**Chosen**: accepted as-is. The header check is the detection.

**Defensible because** a revision handling scheme has no requirement behind it yet, and the failure
it would guard against is loud rather than silent: the file is refused, naming the header.

**ADR:** docs/adr/0012-what-refuses-an-uploaded-file.md — graduated, folded into the same record,
which carries the header check as the revision detection and why no revision scheme was built.

### D7 — The ten disagreements the template-column test reports: verdicts


T002's test reads the official template's header (row 6, columns B onward) and checks that every
name resolves against `PARENT_COLUMNS + CHILD_COLUMNS + META_FIELDS`. It disagrees on ten names.
None of the ten is a straightforward rename; each is a genuine decision, exactly the possibility the
plan's Risks section named. Judged one at a time:

**`Ref_ISGN` and `tc_pT_fuction` — exception, ADR 0003.** Both are misspellings ADR 0003 already
names as ones the portal corrects: the code keeps `Ref_IGSN` and `tc_pT_function`, and a file
carrying either misspelled form is refused rather than silently mapped (T006). No change to
`constants.py` for these two — the disagreement is permanent and intentional, not something T004
resolves.

**`Country`, `Region`, `Continent`, `Domain` — exception, D8 of `specs/002-ghfdb-proxy/decisions.md`.**
That decision, from the feature that built the admin proxy, already ruled: "they are not published
columns" — geography enrichment fields stored on `HeatFlowSite` (FR-008) and rendered in
`GHFDBParentAdmin`'s changelist after the published block, never through
`PARENT_COLUMNS`. `admin.py`'s own docstring says so directly ("Four geography columns follow it —
portal additions, not part of the published structure (D8)"), and
`GHFDBParentImportResource` already declares pass-through fields for all four
(`project/ghfdb/resources/parent.py`), so the import side already treats them as ordinary spreadsheet
columns — they are simply never one of the *published* ones. Adding them to `PARENT_COLUMNS` would
put them through `ColumnDisplay.list_display_for(PARENT_COLUMNS)` in `GHFDBParentAdmin`, which would
break `test_admin.py::TestGHFDBParentAdmin::test_the_geography_follows_the_published_block` (T100) —
a pre-existing, passing test outside this story's file scope. Left untouched.

**`ID`, `Reviewer_name`, `Reviewer_comment`, `Review_date` — rename (add), verdict: accepted and not
stored.** FR-009 names these as accepted without being stored. Added to `META_FIELDS` in T004 (not
`PARENT_COLUMNS`/`CHILD_COLUMNS`, which would additionally require entries in `columns.py`'s
`PublishedColumns.ENTRIES` per `test_columns.py::test_every_published_column_has_an_entry` — `ID`,
unlike the three reviewer columns, already resolves through
`GHFDBChildImportResource.ghfdb_id` (`column_name="ID"`), so double-declaring it as
"accepted-and-not-stored" would misstate what the code does; T005's named collection carries it
anyway, per the task description, since the OR in T005's assertion makes the redundancy harmless). `META_FIELDS`
is not consumed by `admin.py`'s `list_display_for`, so this addition carries no admin regression risk
matching Country/Region/Continent/Domain's.

**Consequence**: T002's test is deliberately one-directional (`resolved == set(header)`, not
`set(header) == set(PARENT_COLUMNS + CHILD_COLUMNS + META_FIELDS)`). The reverse direction would also
require `PARENT_COLUMNS`/`CHILD_COLUMNS`/`META_FIELDS` to drop `ID_parent`, `quality_parent`,
`quality_child`, `Quality_Code_Child` and `Quality_Score_Parent` — names the constants carry that the
template does not. `ID_parent` is required to stay by
`test_admin.py::test_site_values_are_not_restated_on_every_row`, which asserts
`headings & set(PARENT_COLUMNS) == {"ID_parent", "name", "lat_NS", "long_EW"}`; removing
`quality_parent` would flip `test_schema_coverage.py::test_parent_resource_declares_all_parent_columns`
from a `strict=True` xfail (documented against issue #122) to an unexpected pass, which is itself a
failure. Both are pre-existing tests outside this story's scope (constants.py and columns.py only),
so both names — and, for consistency and minimal diff, their siblings `quality_child`,
`Quality_Code_Child` and `Quality_Score_Parent` — are left exactly as they are. This story's claim is
narrower than literal set equality: every column the template carries is recognised (FR-004); it does
not claim every name the constants carry is one the template recognises.

**Revisit if**: issue #122 is resolved and the half-landed BUG-010 work is finished — at that point
`ID_parent`/`quality_parent`/`quality_child`/`Quality_Code_Child`/`Quality_Score_Parent`'s place in
these constants should be reconsidered as part of that work, not this one.

**ADR:** none — every verdict here rests on a record that already exists: ADR 0003 for the two misspellings, and D8 of `specs/002-ghfdb-proxy/decisions.md` for the four geography columns.

### D9 — US-1's first acceptance scenario is amended to match ADR 0003


**Decision**: acceptance scenario 1 of US-1 said every one of the template's seventy columns
resolves to "either a stored field or an explicitly accepted-and-ignored column". Two of them
resolve to neither, by design: `tc_pT_fuction` and `Ref_ISGN`, which ADR 0003 refuses rather than
maps. The scenario is amended to name all four outcomes a column can have, and scenario 2 now
states the consequence plainly — the template distributed today carries both misspellings, so a
file produced from it is refused on those two names until IHFC corrects the template.

**Why**: the contradiction was in the specification, not in ADR 0003 or in the implementation. The
ADR is explicit that both misspellings are "present in the currently distributed upload template",
that rejecting loudly is deliberately stricter than translating quietly, and that the revisit
condition is the template being corrected upstream. The specification sentence was written before
the ten disagreements had been enumerated against the real file, and it described an outcome the
recorded decision forbids. Amending the sentence I wrote is the correct repair; reopening a
decision the maintainer declined to reopen when the specification was approved is not.

**Consequence**: until the published template is corrected, the portal imports no file produced
from it. That is the intended pressure, and it is a fact worth carrying to the merge rather
than discovering at first real use.

**Revisit if**: IHFC corrects the published template. ADR 0003's own revisit clause then applies —
the refusal narrows to a migration aid for files produced against older templates.

**ADR:** none — ADR 0003 already holds, and this repairs a specification sentence that contradicted it. The consequence it names is ADR 0003's own, not a new one.

### D10 — the reconciliation test lives with the module it is about


**Decision**: the reconciliation and refusal tests were written to
`tests/test_ghfdb/test_resources/test_template_columns.py`, the path `plan.md` named. They test
`project/ghfdb/constants.py`, so they were moved to `tests/test_ghfdb/test_constants.py` and the
workbook fixture moved with them, from `tests/test_ghfdb/test_resources/conftest.py` up to
`tests/test_ghfdb/conftest.py`.

**Why**: constitution Article I requires the test tree to mirror the source tree, and the mechanical
structure check reads it that way — a test file under `test_resources/` is taken to be about a module
under `resources/`, and no `resources/template_columns.py` exists or should. The plan named a path
that no module backs. Moving the tests also returned `test_resources/conftest.py` to its committed
state, which is why the diff no longer modifies a pre-existing test file.

**Revisit if**: the header-validation surface moves out of `constants.py`.

**Guardrail triage**: the diff modifies one pre-existing test file,
`tests/test_ghfdb/conftest.py`, and the structural check flags it. Reviewed and approved: the change
is eighteen added lines declaring one new fixture, `official_upload_template_workbook`. No existing
fixture, assertion or test is altered, removed or weakened, and the suite it supports grew from 639
to 646 passing tests across the story.

**ADR:** none — the constitution already requires the test tree to mirror the source tree. This is that rule being applied.

### D19 — The header check refuses a file at the entry point, and seven columns are optional

**Ambiguous because** FR-003 asks for a reader that "MUST recognise the official template's header
row and refuse any file whose header is not it", and T006 delivered `validate_official_header()`
against a set assembled from `PARENT_COLUMNS + CHILD_COLUMNS + META_FIELDS +
PORTAL_ADDITION_COLUMNS` — the published *database structure*, which is not the same list as the
*submission template*. Nothing called it, so the mismatch never showed up against a real file, and a note written during US-1 flagged the wiring as unrouted.

**Confirmed in the code**: the assembled set demanded five columns the template does not carry at
all (`ID_parent`, `quality_parent`, `quality_child`, `Quality_Code_Child`, `Quality_Score_Parent`)
and omitted `igsn`, which the template does carry and the child resource reads
(`child.py:132`). `GHFDBImportFormat.create_dataset()` takes row 6 whole, so the header list also
carries the template's own row-label cell in column A. Wired as it stood, the check would have
refused a corrected copy of the official template itself, and the portal's own sample file with it.

**Chosen**: `UPLOAD_TEMPLATE_HEADER_ROW` is now the template's header row in the template's own
order, with the two ADR 0003 misspellings written corrected, pinned by a test to an unmodified copy
of the template (FR-017). A file is refused when it drops a column the template asks for, or carries
one the template does not have — including either misspelling. Seven columns may be absent without
making it a different template: `ID` and `ID_parent`, which a first submission has no values for and
both resources inject when missing; `Ref_IGSN` and `igsn`, which nothing in the data model holds;
and the three reviewer columns, which are filled in during assessment, after a submission is read.
Column order is not checked, and the row-label cell is ignored. `import_ghfdb_template()` runs the
check before it opens the transaction, so a refused file is refused with nothing written (FR-010).

**Defensible because** every membership decision is traceable to the template or to an FR: required
is "the template asks for it", optional is "FR-009 says it is accepted and not stored" or "the
resources supply it themselves". The two ADR 0003 misspellings are refused by the same rule that
refuses any other column the template does not carry, rather than by a second mechanism.

**Consequence accepted**: a revised template that adds or renames a column is refused until this
list is updated, which is the detection mechanism ADR 0012 chose deliberately. A file that drops one
of the seven optional columns and also drops a required one is refused on the required one only.

**Revisit if** the published template is corrected upstream, at which point the corrected-spelling
substitution here collapses into reading the template's own names.

**ADR:** docs/adr/0012-what-refuses-an-uploaded-file.md — extended in place with what "the header is
not the official one" means precisely.

### D25 — The fixture deviates from the published template in exactly two cells

**Ambiguous because** `tests/fixtures/official_upload_template.xlsx` previously carried the same two
misspellings the published template carries (ADR 0003), and `TestOfficialUploadTemplateFixture`
asserted the two files were byte-identical.

**Chosen**: the fixture is now the published 2026.03 template
(`GHFDB_SubmissionTemplate_2026.03.xlsx`, DOI 10.5880/fidgeo.2025.042) with exactly the two ADR 0003
misspellings corrected in its shared strings — `tc_pT_fuction` to `tc_pT_function`, `Ref_ISGN` to
`Ref_IGSN` — and nothing else changed. `TestOfficialUploadTemplateFixture` now opens both workbooks
and asserts their header rows differ in exactly those two cells.

**Defensible because** every other test in this module that reads the fixture needs the corrected
spellings to exercise the reader past the header check ADR 0003 exists to enforce, and a fixture
that is otherwise byte-for-byte the published file is the strongest guarantee available that no
other divergence has crept in unnoticed.

**Consequence accepted**: a test written against "the fixture is untouched" no longer holds, and any
future correction to the fixture beyond these two cells needs its own decision recorded here.

**Revisit if** the published template corrects the two misspellings upstream, at which point the
fixture and the published file become byte-identical again and the two-cell comparison test
degenerates to an equality check.

**ADR:** none — recorded here.

### Two dated lines from 003's specification header

**Bugfix**: 2026-04-15 — [BUG-004] Documented correct GHFDB template row structure: row 7 = unit labels, row 8 = "Allowed range of values" (both skipped); data rows begin at row 9.

**Refined**: 2026-04-20 — Added second XLSX importer format (5 metadata rows, header row 6, data from row 7) and admin format-selection requirement; added Acceptance Scenarios 11 and 12.

### The reader as planned in April 2026 (data-model.md)

#### `GHFDBImportFormat`

Custom XLSX reader for the GHFDB spreadsheet template:

| Row | Content | Treatment |
|-----|---------|-----------|
| 1–5 | Metadata (ID, Obligation, Domain, Quality Relevance, Name) | Skipped |
| 6 | Short Name (technical column headers) | Read as headers |
| 7 | Unit labels | Skipped |
| 8 | Allowed range of values | Skipped |
| 9+ | Data rows | Read as data (`min_row=9`) |

Sheet name: `"data list"`

### From 003, BUG-004. GHFDBImportFormat Reads Metadata Row 8 as First Data Row

**Type**: Spec gap / Implementation drift
**Severity**: High
**Feature**: 003-ghfdb-import-export
**Reported**: 2026-04-15
**Status**: Patched
**Patched**: 2026-04-15

#### Description

The `GHFDBImportFormat.create_dataset()` method in `project/ghfdb/resources/formats.py` starts reading data from row 8 of the GHFDB spreadsheet, but row 8 is a metadata row ("Allowed range of values"), not a data row. The actual first data row is row 9.

The actual GHFDB upload template row structure is:

| Row | Content |
| --- | --- |
| 1 | ID |
| 2 | Obligation |
| 3 | Domain |
| 4 | Quality Relevance |
| 5 | Name |
| 6 | **Short Name** ← column headers (correct) |
| 7 | Unit |
| 8 | Allowed range of values |
| 9+ | **Data rows** ← must start here |

The current code uses `ws.iter_rows(min_row=8, values_only=True)`, which reads row 8 ("Allowed range of values") as the first data record.  This causes every real GHFDB upload to produce garbage on the first imported row — or validation errors if the "Allowed range of values" metadata strings are fed into field validators.

The previous implementation in `project/ghfdb/resources.py` (the legacy monolithic file) correctly used `islice(sheet.rows, 8, None)` (i.e., `skip_rows = 8`), which skips row indexes 0–7 (rows 1–8 in 1-based numbering) and starts reading from row 9. The rewrite to `min_row=8` introduced an off-by-one regression.

#### Root Cause Analysis

The `formats.py` `GHFDBImportFormat` class was written with the doc comment "Row 7: Human-readable column descriptions (skipped); Row 8+: Data rows." This reflects an incomplete survey of the GHFDB template — only seven metadata rows were counted when there are actually eight (the "Allowed range of values" row was missed). The implementation faithfully followed the incorrect plan docstring, setting `min_row=8` instead of `min_row=9`. The legacy `resources.py` happened to get this right via `skip_rows = 8` with `islice`, but that correct count was not carried over when T024 rewrote the format class from scratch.

#### Recommended Fix

1. **Change `min_row=8` → `min_row=9`** in `project/ghfdb/resources/formats.py`:`GHFDBImportFormat.create_dataset()`
2. **Correct the class and method docstrings** to document the true 8-row metadata preamble:
   - Row 7: Unit
   - Row 8: Allowed range of values
   - Row 9+: Data rows

## The dataset an import writes to

From 004 (its spec.md, then its decisions.md).

### Clarification 3 (004)

3. **What happens when the caller names no dataset?**
   The import fails rather than guessing. (FR-002.)

### D11 — Removing the dataset-guessing fallback breaks 37 pre-existing tests, left unfixed


**Ambiguous because** T008 requires removing
`kwargs.get("fairdm_dataset") or FairDataset.all_objects.first()` from both resources'
`before_import`, and every pre-existing test in `test_parent_import.py` and `test_child_import.py`
that calls `import_data()` without passing `fairdm_dataset=` was — unknowingly — relying on exactly
that fallback: a `dataset` fixture exists in the database, `all_objects.first()` silently finds it,
and the test passes without ever naming its target. Removing the fallback (FR-002, T007, T008) turns
every one of those calls into the located `ValueError` T008 adds. Confirmed by running
`tests/test_ghfdb/test_resources/test_parent_import.py tests/test_ghfdb/test_resources/test_child_import.py`
after the change: 37 pre-existing tests fail, all with the same cause.

**Chosen**: the fallback is removed, per T008, and the 37 tests are left exactly as they are —
neither their assertions nor their call sites are touched. The project's test-first rule is explicit:
never modify or delete a test this story did not author, and a pre-existing test that must change is
reported, not silently repaired. Reported alongside the change, with the full test list and the
one-line fix (`fairdm_dataset=dataset`, the pattern `test_roundtrip.py` already uses at four call
sites), to be applied as its own change.

**Defensible because** the alternative — editing 37 tests I did not author, across two files, to
keep the run's own suite green — is precisely the shortcut the prohibition exists to prevent. The
fix is mechanical and the resulting call sites would be indistinguishable from ones written with
intent, which is exactly why whoever implements the story must not be the one who makes that judgement silently.
This mirrors D9's approach: a real, foreseen consequence of a correct change, accepted and recorded
rather than patched around.

**Consequence accepted**: `poetry run pytest tests/test_ghfdb/` (and the full repo verify) reports
these 37 as newly failing until the call sites are updated. Every other test in the two files —
including the ones this story added for T007, T009, T011 and T012 — passes on its own narrow scope.

**Revisit if**: never — this is a one-time migration. Once the 37 call sites carry `fairdm_dataset=`,
the fallback's removal has no further pre-existing-test cost.

**ADR:** none — superseded by D13, which carried out the repair. The durable half is ADR 0013.

### D12 — `importers.py` takes either a raw file or an already-parsed dataset; the admin path is not made functional

**Ambiguous because** T013 asks for one callable "taking a file and a dataset," and for "the admin
import path" to call it rather than duplicate its sequence. `spec.md`'s Assumptions are explicit that
this feature has "nothing... a person clicking anything" — the upload page belongs to a later
roadmap item (R6/R7) — yet `GHFDBParentAdmin` and `GHFDBChildAdmin` already expose a working Django
admin import wizard today, built on `django-import-export`'s `ImportExportMixin`. That wizard commits
through `process_dataset(dataset, form, request, **kwargs)`, which by the time it runs already holds
a parsed `tablib.Dataset` — never the raw uploaded bytes — and neither admin class has ever had a way
to name a target `Dataset`; both silently relied on the same `.first()` fallback T008 removes.

**Chosen**: `import_ghfdb_template(file, dataset)` accepts either raw file bytes/a file-like object
or an already-parsed `tablib.Dataset`, so both a code caller (FR-001, holding a real file) and
`GHFDBParentAdmin.process_dataset` (holding an already-parsed one) reach the same function without
either re-serialising a dataset back to bytes or re-reading a spent upload stream.
`GHFDBParentAdmin.process_dataset` is overridden to call it — the one admin path this story
touches, since it is the site-and-parent import US-2 owns; `GHFDBChildAdmin`'s separate wizard is
untouched. Neither override adds a way to name the target dataset: with none available, the call
always raises T008's located error, so the admin import routes remain unable to complete a real
import until a dataset-selection surface exists.

**Defensible because** building that surface is explicitly out of this feature's scope (spec.md
Assumptions: "the upload page... belong[s] to R6's other half and to R7"), and it was never
functional in the sense of writing to a caller-chosen dataset — it always wrote to whichever dataset
happened to be first. Failing loudly now is strictly better than the silent wrong-dataset write it
replaces, and FR-002 requires exactly that refusal regardless of caller.

**Consequence accepted**: the Django admin's GHFDB import actions raise on every use until a
dataset-selection mechanism is added; there is no regression in what a curator could reliably do
through them, since neither route ever safely chose the right dataset before.

**Revisit if**: R6/R7 adds a dataset-selection surface to either admin path — at that point it
supplies `dataset=` to `import_ghfdb_template` and the route becomes usable again.

**ADR:** docs/adr/0013-an-import-is-told-which-dataset-it-writes-to.md — graduated, including the
admin wizards' refusal until a dataset-selection surface exists.

### D13 — TC01: the 37 call sites D11 left unfixed now carry `fairdm_dataset=dataset`


**Ambiguous because** D11 recorded 37 pre-existing tests across `test_parent_import.py` and
`test_child_import.py` failing because they called `import_data()` without naming a dataset, and
explicitly declined to fix them in that story — a pre-existing test that must change is reported,
not silently repaired by the story that broke it. This follow-on task is that sanctioned repair,
scoped to exactly the fix D11 already named: add `fairdm_dataset=dataset` to each call site, and
nothing else.

**Chosen**: every `import_data()` call in both modules that omitted `fairdm_dataset=` now passes
`fairdm_dataset=dataset` — the `dataset` fixture every one of the 37 tests already receives,
matching the pattern `test_roundtrip.py` already used at four call sites. In
`test_child_import.py`, most call sites are covered by fixing the module's own `import_parents()`
helper once, since it already takes `dataset` as a parameter and every caller passes it through.
No assertion, fixture, row, expected value, class or name in either module changed — confirmed by
diff review before each commit, and by running the narrowest scope after each edit.

**Defensible because** this is exactly the one-line, evidence-backed fix D11 already named as the
correct resolution, done as its own sanctioned change rather than folded into the story that
removed the fallback — the separation D11 argued for.

**Consequence accepted**: `poetry run pytest tests/test_ghfdb/test_resources/test_parent_import.py
tests/test_ghfdb/test_resources/test_child_import.py` reports 54 passed, 5 xfailed (the same 5
pre-existing, unrelated xfails from BUG-006/#122) — the 37 tests D11 left failing are green, and
nothing else in either module moved.

**Revisit if**: never — this was the one-time migration D11 already scoped.

**ADR:** none — the one-time migration D11 scoped.

## Sites, parent values and children

From 003 (its spec.md, data-model.md, BUG-008 and BUG-009), then from 004.

This feature implements the GHFDB round-trip import/export pipeline within the `project/ghfdb` app. A `resources/` package provides:

1. **Parent import resource** (`GHFDBParentImportResource`) — ingests parent-level site records from an official GHFDB XLSX spreadsheet into `HeatFlowSite`, `ParentHeatFlow`, and supporting models.
2. **Child import resource** (`GHFDBChildImportResource`) — ingests child heat-flow measurements and all sub-records (`HeatFlow`, `HeatFlowInterval`, `ThermalGradient`, `IntervalConductivity`, `HeatFlowCorrection`, `ProbeMetadata`).

### User story 2, as written in April 2026 — Import GHFDB Spreadsheet into Heat Flow Data Model

A data manager has a GHFDB-format XLSX file exported from the official IHFC spreadsheet template. They want to ingest it into the application's normalised heat_flow data model without manually mapping every column.

**Why this priority**: Ingesting official GHFDB releases is the primary data-loading workflow. The existing `resources.py` contains partial import logic; this story formalises and completes it as a first-class utility.

**Independent Test**: Can be tested by providing a sample GHFDB spreadsheet and confirming that the resulting database records match the spreadsheet rows exactly, including controlled-vocabulary mappings and multi-value semicolon-separated fields.

### Two dated lines from 003's specification header

**Bugfix**: 2026-04-16 — [BUG-008] Scoped BUG-007 type-guard to **text-type sentinel columns only**: `RelatedModelWidget.clean()` sentinel check MUST treat a numeric (`int`/`float`) sentinel value as **present** and proceed rather than raising `ValueError`; the error-on-numeric guard applies only to widgets whose sentinel column holds vocabulary text (e.g. `name` on `ParentWidget`). Updated Acceptance Scenario 8 accordingly and added Scenario 9 for valid numeric quantity import.
**Bugfix**: 2026-04-16 — [BUG-009] Clarified `geo_stratigraphy` target field: `IntervalWidget.m2m_map` MUST map `geo_stratigraphy` to `HeatFlowInterval.age` (a `ConceptManyToManyField(vocabulary=GeologicalTimescale)`) — NOT `HeatFlowInterval.stratigraphy`, which is a separate `ManyToManyField(to="stratigraphy.StratigraphicUnit")` and cannot accept `Concept` objects. Added Acceptance Scenario 10.

### The resources as planned in April 2026 (data-model.md)

#### Overview

This document defines the class hierarchy, field mappings, and data flow for the GHFDB import/export `resources/` package. The proxy model and queryset design lives in `002-ghfdb-proxy/data-model.md`. This document covers only the import/export layer.

#### Entity Relationship Summary

```
GHFDB Spreadsheet (flat, ~62 columns per row)
    │
    ├── Parent Import Resource ──► ParentHeatFlow ──► HeatFlowSite (location)
    │                                                    │
    │                                                    ├── explo_purpose (M2M)
    │                                                    └── geographic fields
    │
    └── Child Import Resource  ──► HeatFlow ──► HeatFlowInterval
                                     │              │
                                     ├── parent (FK to ParentHeatFlow)
                                     ├── thermal_gradient (FK) ──► ThermalGradient
                                     │                                  ├── method_top (M2M)
                                     │                                  ├── method_bottom (M2M)
                                     │                                  ├── correction_top (M2M)
                                     │                                  └── correction_bottom (M2M)
                                     ├── thermal_conductivity (FK) ──► IntervalConductivity
                                     │                                      ├── source (M2M)
                                     │                                      ├── location (M2M)
                                     │                                      ├── method (M2M)
                                     │                                      ├── saturation (M2M)
                                     │                                      ├── pT_conditions (M2M)
                                     │                                      ├── pT_function (M2M)
                                     │                                      └── strategy (M2M)
                                     ├── method (M2M)
                                     └── corrections ──► HeatFlowCorrection (9 types)
                                                              └── ProbeMetadata (1:1 on interval)
```

#### `RelatedModelWidget` and Subclasses

| Widget | Sentinel Column | Target Models | M2M Fields |
|--------|----------------|---------------|-----------|
| `ParentWidget` | `"name"` | `HeatFlowSite` | `explo_purpose` |
| `IntervalWidget` | None (always creates) | `HeatFlowInterval` | `geo_lithology` → `lithology`; `geo_stratigraphy` → `age` (⚠️ NOT `stratigraphy` — see BUG-009) |
| `GradientWidget` | `"T_grad_mean"` | `ThermalGradient` | `method_top`, `method_bottom`, `correction_top`, `correction_bottom` |
| `ConductivityWidget` | `"tc_mean"` | `IntervalConductivity` | `source`, `conductivity_location`, `method`, `saturation`, `pT_conditions`, `pT_function`, `strategy` |

#### Module: `parent.py` — `GHFDBParentImportResource`

**Target model**: `ParentHeatFlow`

| Field Declaration | Spreadsheet Column | Widget | Notes |
|---|---|---|---|
| `local_id` | `ID_parent` | `CharWidget` | Stored but not in `import_id_fields`; used via `before_import_row` |
| `value` | `q` | `QuantityWidget("mW/m²")` | Parent heat flow density |
| `uncertainty` | `q_uncertainty` | `QuantityWidget("mW/m²")` | |
| `comment` | `p_comment` | `CharWidget` | |
| `corr_HP_flag` | `corr_HP_flag` | `YesNoWidget` | |
| `sample` | `name` (sentinel) | `ParentWidget` | Creates/updates `HeatFlowSite` |

**Upsert strategy**: Template-aware. `import_id_fields` uses natural keys (`lat_NS` + `long_EW`) present in all templates. When `ID_parent` is present, it is stored in `local_id` for round-trip traceability.

**`before_import()` deduplication**: Preprocesses the dataset to keep only the first row per unique `ID_parent` (or per unique lat/lon when ID is absent).

#### Module: `child.py` — `GHFDBChildImportResource`

**Target model**: `HeatFlow`

Direct field mappings (14 fields):

| Field | Spreadsheet Column | Widget |
|---|---|---|
| `local_id` | `ID` | `CharWidget` |
| `value` | `qc` | `QuantityWidget("mW/m²")` |
| `uncertainty` | `qc_uncertainty` | `QuantityWidget("mW/m²")` |
| `method` (M2M) | `q_method` | `MultiConceptWidget(HeatFlowMethod)` |
| `date_acquired` | `q_date` | `CharWidget` |
| `expedition` | `expedition` | `CharWidget` |
| `water_temperature` | `water_temperature` | `QuantityWidget("°C")` |
| `is_relevant` | `relevant_child` | `YesNoWidget` |
| `c_comment` | `c_comment` | `CharWidget` |
| `parent` | `ID_parent` | `ForeignKeyWidget(ParentHeatFlow, "local_id")` |
| `sample` (FK to interval) | `q_top` (sentinel) | `IntervalWidget` |
| `thermal_gradient` | `T_grad_mean` (sentinel) | `GradientWidget` |
| `thermal_conductivity` | `tc_mean` (sentinel) | `ConductivityWidget` |

**`after_save_instance()` creates**:

- 9 `HeatFlowCorrection.objects.update_or_create()` calls via `CORRECTION_COL_MAP`
- `ProbeMetadata.objects.update_or_create()` when any probe column is non-empty
- `widget.set_m2m_relations()` for each `RelatedModelWidget` field

**Upsert strategy**: Template-aware. `import_id_fields` uses `lat_NS` + `long_EW` + `q_top` + `q_bottom` + `publication_reference` (always-present natural key). `ID` is stored in `local_id` when present.

### From 003, BUG-008. GradientWidget Rejects Valid Numeric T_grad_mean Values

**Type**: Implementation drift
**Severity**: High
**Feature**: 003-ghfdb-import-export
**Reported**: 2026-04-16
**Status**: Patched
**Patched**: 2026-04-16

#### Description

When importing child records via `GHFDBChildImportResource`, any row where the XLSX loader
delivers `T_grad_mean` as a native Python `int` or `float` (which is the normal output of
openpyxl/tablib for numeric cells) is rejected with:

> `Line number: 1 - Column 'T_grad_mean' contains a non-text value 800; expected a text string.`

This error is wrong: `T_grad_mean` maps to the `value` field on `ThermalGradient`, which is
a Pint quantity field. Numeric inputs are not only valid — they are the **expected** type for
this column. The import pipeline should create a `ThermalGradient` with `value = 800 K/km`,
not reject the row.

**Observed behaviour**: Any row with a numeric `T_grad_mean` cell is rejected with the
descriptive `ValueError` introduced by BUG-007.

**Expected behaviour**: A numeric `T_grad_mean` value (e.g. `800`) is treated as "present",
the sentinel check passes, and `GradientWidget.clean()` proceeds to create a `ThermalGradient`
whose `value` is `Quantity(800, "K/km")`.

#### Root Cause Analysis

The BUG-007 fix (T080) added a `try/except AttributeError` guard around the sentinel column
check in `RelatedModelWidget.clean()` (`widgets.py`):

```python
if self.sentinel_column is not None:
    raw_sentinel = (row or {}).get(self.sentinel_column)
    try:
        sentinel_val = (raw_sentinel or "").strip()
    except AttributeError:
        raise ValueError(
            _("Column '%(col)s' contains a non-text value %(val)r; expected a text string.")
            % {"col": self.sentinel_column, "val": raw_sentinel}
        ) from None
    if not sentinel_val:
        return None
```

The guard was designed for **text** sentinel columns (e.g. `name` on `ParentWidget`) where
receiving a number genuinely is an error. However, `GradientWidget` uses `sentinel_column="T_grad_mean"` and `ConductivityWidget` uses `sentinel_column="tc_mean"` — both of which are
**quantity fields** handled downstream by `QuantityWidget`. For these widgets, a numeric
sentinel value is not an error; it is the happy path.

The BUG-007 spec explicitly limited its scope to "a widget that **expects a text string**"
(US2 Acceptance Scenario 8), but the implementation applied the same guard uniformly to all
`RelatedModelWidget` subclasses, including those whose sentinel columns hold numeric data.

The T079 regression tests reinforced this mistake by asserting that
`GradientWidget.clean(row={"T_grad_mean": 1, ...})` raises `ValueError` — when the correct
behaviour is to proceed and produce a `ThermalGradient`.

#### Recommended Fix

Update `RelatedModelWidget.clean()` sentinel check to handle numeric types as "present"
rather than erroring:

```python
if self.sentinel_column is not None:
    raw_sentinel = (row or {}).get(self.sentinel_column)
    # Numeric values are valid for quantity-type sentinel columns — treat as present.
    if isinstance(raw_sentinel, (int, float)):
        pass  # proceed: non-None number means the sub-record should be created
    elif raw_sentinel is None or not str(raw_sentinel).strip():
        return None
    # (The text-sentinel guard in ParentWidget.clean() is unaffected — it still
    #  correctly raises ValueError when 'name' holds a number, because a numeric
    #  site name is always a data error.)
```

`ParentWidget.clean()` (which overrides `clean()` and has its own explicit guard for `name`)
is **unaffected** and should continue raising `ValueError` for numeric names, as that remains
an error.

Update T079 regression tests so that:

- `test_related_model_widget_numeric_sentinel_raises_valueerror` is replaced by a test
  asserting `GradientWidget.clean(row={"T_grad_mean": 800, ...})` succeeds and returns a
  `ThermalGradient` instance with a Pint quantity value
- `test_conductivity_widget_numeric_sentinel_raises_valueerror` is similarly replaced by a
  success assertion for `ConductivityWidget` with a numeric `tc_mean`

### From 003, BUG-009. geo_stratigraphy Import Fails with "Field 'id' expected a number but got <gts2020: Holocene>"

**Type**: Spec gap (data model mismatch between import contract and actual model field definition)
**Severity**: High
**Feature**: `003-ghfdb-import-export`
**Reported**: 2026-04-16
**Status**: Patched
**Patched**: 2026-04-16

#### Description

When importing a GHFDB spreadsheet row where `geo_stratigraphy` contains the value `"Holocene"`, the import pipeline raises the following error:

```
Line number: 1 - Field 'id' expected a number but got <gts2020: Holocene>.
```

The error `<gts2020: Holocene>` is the `repr()` of a `research_vocabs.Concept` instance whose vocabulary name is `gts2020` (ICS Geological Time Scale 2020) and whose concept name is `"Holocene"`. Django's `IntegerField.to_python()` raises this error when a `Concept` object is passed where an integer ID is expected.

#### Root Cause Analysis

The bug is a **model mismatch** between what the import contract specifies and what the actual `HeatFlowInterval` model field definition contains.

##### The mismatch

The import contract (`contracts/import-contract.md`, row 14) specifies:

```
geo_stratigraphy → HeatFlowInterval.stratigraphy via MultiConceptWidget(GeologicalTimescale)
```

`IntervalWidget.m2m_map` in `widgets.py` implements this as:

```python
"stratigraphy": (
    "geo_stratigraphy",
    MultiConceptWidget(GeologicalTimescale),
),
```

`MultiConceptWidget(GeologicalTimescale).clean("Holocene")` returns a **`research_vocabs.Concept` queryset** filtered by the `GeologicalTimescale` vocabulary.

However, the actual `HeatFlowInterval` model field (confirmed in `project/heat_flow/migrations/0001_initial.py`, line ~191) is:

```python
"stratigraphy",
models.ManyToManyField(
    blank=True,
    help_text="The stratigraphy of the interval.",
    to="stratigraphy.stratigraphicunit",      # ← points to StratigraphicUnit, NOT Concept
    verbose_name="stratigraphy",
),
```

This is **not** a `ConceptManyToManyField` and does **not** point to `research_vocabs.Concept`. It is a standard Django M2M to a separate `stratigraphy.StratigraphicUnit` model.

Compare with the adjacent `age` and `lithology` fields which are correctly defined as `ConceptManyToManyField`:

```python
"age",
research_vocabs.fields.ConceptManyToManyField(
    blank=True,
    to="research_vocabs.concept",
    vocabulary=fairdm_geo.vocabularies.stratigraphy.GeologicalTimescale,  # ← SAME vocab
),
"lithology",
research_vocabs.fields.ConceptManyToManyField(
    blank=True,
    to="research_vocabs.concept",
    vocabulary=fairdm_geo.vocabularies.cgi.geosciml.SimpleLithology,
),
```

##### Failure mechanism

When `set_m2m_relations()` in `IntervalWidget` calls:

```python
interval.stratigraphy.set(concept_qs)  # concept_qs → research_vocabs.Concept objects
```

Django's M2M `set()` attempts to process `research_vocabs.Concept` objects for a relation that expects `stratigraphy.StratigraphicUnit` instances. The resulting error — "Field 'id' expected a number but got `<gts2020: Holocene>`" — occurs because Django's M2M machinery attempts to pass a `Concept` object (`repr: <gts2020: Holocene>`) to `StratigraphicUnit.id` (an `IntegerField`).

Note: `set_m2m_relations()` catches `(ValueError, ValidationError)` but **not** the `TypeError`/`IntegerField` error triggered by a cross-model M2M type mismatch, so the error propagates unhandled to the import pipeline.

##### Why only "Holocene" (non-empty values)

The `set_m2m_relations()` guard `if raw:` means the bug is only triggered when `geo_stratigraphy` is **non-empty**. All existing tests use `"geo_stratigraphy": ""` (empty string), so the error was never exercised in the test suite.

---

#### Recommended Fix

The fastest, lowest-risk fix:

**Change `IntervalWidget.m2m_map` to target `"age"` instead of `"stratigraphy"`**

In `project/ghfdb/resources/widgets.py`:

```python
# BEFORE (incorrect — HeatFlowInterval.stratigraphy → StratigraphicUnit, not Concept)
"stratigraphy": (
    "geo_stratigraphy",
    MultiConceptWidget(GeologicalTimescale),
),

# AFTER (correct — HeatFlowInterval.age → ConceptManyToManyField(GeologicalTimescale))
"age": (
    "geo_stratigraphy",
    MultiConceptWidget(GeologicalTimescale),
),
```

This works because `HeatFlowInterval.age` is already defined as:

```python
research_vocabs.fields.ConceptManyToManyField(
    to="research_vocabs.concept",
    vocabulary=GeologicalTimescale,
)
```

Which is exactly what `MultiConceptWidget(GeologicalTimescale)` produces. No migration is needed. The `stratigraphy` M2M (pointing to `StratigraphicUnit`) is separate and should remain unset until a dedicated `StratigraphicUnit` widget is built — or the field is assessed for removal.

#### Follow-up steps

3. Reopen T034 and add a regression test: `IntervalWidget.set_m2m_relations(interval)` with `geo_stratigraphy = "Holocene"` must set `interval.age` correctly without error.

### D14 — US-3 needed no production change, so each of its tests was probed before being accepted


**Ambiguous because** every acceptance criterion in US-3 — one interval per determination, gradient
and conductivity and correction and probe values kept per determination, `relevant_child` mapped to
exactly the contributing children, every created object attached to the caller's dataset — already
held in `GHFDBChildImportResource` at the moment the story started. A test that passes the first
time it is run proves nothing on its own: it may be asserting something the code cannot fail.

**Chosen**: the story lands as tests only, with no edit to `project/ghfdb/resources/child.py`, and
each test earns its place by a probe rather than by passing. For each one the specific mechanism it
claims to cover was temporarily broken — the interval reused across rows, the gradient reused,
`is_relevant` hard-coded, the conductivity's dataset assignment dropped — the test was watched
failing for that reason, the file was restored, and the restore was confirmed byte-clean against a
pre-edit copy before the commit. The probe transcripts were recorded during implementation under T015, T017, T019
and T020.

**Defensible because** the alternative — rewriting working code so the story has a diff — would
trade a correct implementation for a risk, and the alternative to probing is a suite that grows
four tests nobody has evidence are load-bearing.

**Consequence accepted**: the guardrail that watches for changes to pre-existing tests flags this
story, because `test_child_import.py` existed before it. The change is append-only: 211 added lines,
zero removed, four new classes at the end of the module, no assertion or fixture above them touched.
Triaged and approved on that evidence.

**Revisit if**: a later story changes `child.py` in a way these four tests do not catch — that would
mean the probes chose the wrong mechanism to break.

**ADR:** none — a method decision about how this story's four tests earned their place, recorded with the probe transcripts kept during implementation.

### D20 — Both resources name every record they save, because the database cannot back `name` up

**Ambiguous because** D15 excluded `sample`, `dataset` and `name` from row validation on the
strength of "the DB's own NOT NULL constraint is the backstop if either resource ever fails to set
them", and recorded the consequence as a *future* bug surfacing as an `IntegrityError`-shaped row
error.

**Confirmed in the code**: the backstop does not exist for `name`. It is a required `CharField` on
`BaseModel` with no default, and an attribute never set saves as `""`, which satisfies NOT NULL — no
error, located or otherwise. It was not a future bug either: the child resource named only its
no-ID rows, so every row carrying an `ID` saved with a blank name, and the parent resource named
nothing at all, so every parent value in every file did.

**Chosen**: both resources set `name` on every row. A record is named by its own identifier where
the row carries one (`ID` for a determination, `ID_parent` for a parent value), and by its stable
fallback where it does not — the natural key for a determination (D18), the site for a parent value,
which is itself resolved from the coordinates and so holds steady across a repeat import.

**Defensible because** the alternative — validating `name` like any other field — refuses every row
of every file, which is the problem D15 exists to solve. Naming the record from data the row already
carries needs no new column and no new lookup.

**Consequence accepted**: a determination's name duplicates its `ghfdb_id`, and a parent value's name
duplicates its site's. Both are labels for display, not identity: matching on re-import still goes
through `import_id_fields` and the coordinate fallback.

**Revisit if** a story gives either record a display name of its own, at which point this fallback
becomes the default rather than the only source.

**ADR:** none — carried at the code, in the comment above each resource's `instance.name` assignment and in `ExcludeFieldsSetAfterValidation`'s docstring, which records why the database cannot stand in for it.

### D22 — The renamed temperature field stays on the child model and covers both marine and continental readings

**Ambiguous because** the field's existing name (`water_temperature`) and its `verbose_name` and
`help_text` described only a marine reading, but the published change log for the column's rename
gives no reason to treat marine and continental measurements differently, and `ProbeMetadata` — the
model built specifically for marine probe calculations — was an available alternative home for it.

**Chosen**: the field stays on `HeatFlow`, renamed to `surface_temperature`, with its `verbose_name`
and `help_text` broadened to name both cases: seafloor or bottom-water temperature for a marine
measurement, ground-surface or mudline temperature for a continental one.

**Defensible because** the value is read at C24 for every determination the template carries,
marine or continental, and `ProbeMetadata` only exists for rows with a marine probe attached — moving
the field there would refuse to store it for every continental reading the template also offers.

**Consequence accepted**: the field's name no longer echoes the "water" language the site's marine
origins carried, so a reader coming from the pre-2026.03 model has to learn the new name.

**Revisit if** the published structure ever splits this reading into two separate columns, one per
environment.

**ADR:** none — recorded here.

### D23 — The four new temperature columns land on ThermalGradient

**Ambiguous because** the template places the four new columns (C50-C53) between `q_date` and
`tc_mean`, adjacent to both the gradient's own columns and the thermal-conductivity ones, so
placement is not obvious from position alone.

**Confirmed in the published change log**: "The four new metadata fields contain data on the
absolute temperatures used for the temperature gradient calculation of the heat flow determination
interval" — stated as the reason for the addition, not inferred from position.

**Chosen**: `temperature_top`, `temperature_top_uncertainty`, `temperature_bottom` and
`temperature_bottom_uncertainty` are added to `ThermalGradient`, alongside its existing
`method_top`/`method_bottom`, `shutin_top`/`shutin_bottom` and `correction_top`/`correction_bottom`
pairs, and read through the same `GradientWidget` and the same `T_grad_mean` sentinel every other
gradient column already uses. All four are required template columns, not optional: unlike the
identifier and assessment columns `OPTIONAL_TEMPLATE_COLUMNS` names, these are ordinary data columns
every current submission is expected to carry, and the header check identifies the template by its
whole shape.

**Defensible because** the change log names the gradient calculation as the reason these values
exist; placing them anywhere else would separate a value from the calculation it was added to
support.

**Consequence accepted**: a row carrying the four new columns but no `T_grad_mean` value stores none
of them, the same sentinel behaviour every other gradient column already has — acceptable because
`T_grad_mean` is itself a mandatory template column, so no real submission produces that row shape.

**Revisit if** a future revision reports these temperatures independently of a gradient value.

**ADR:** none — recorded here.

### D24 — The submission template and the published release are separate contracts

**Ambiguous because** renaming `HeatFlow.water_temperature` to `surface_temperature` touches the one
model field both the submission-template reader and the published-release export read from, raising
the question of whether the released column should be renamed to match.

**Chosen**: no. `CHILD_COLUMNS`, `GHFDB_COLUMN_ORDER` and `PublishedColumns` in `columns.py` keep the
released name `water_temperature` (Fuchs et al. 2021/2023, the 2024 release file). Only how that
column's value is reached changed: `columns.py` gives it the explicit accessor
`surface_temperature`, `export.py`'s field and `dehydrate_water_temperature` read the renamed
attribute, and `GHFDBChildQuerySet.as_ghfdb_flat()` annotates `water_temperature` from
`surface_temperature` so a plain `getattr(record, "water_temperature")` on a flattened row still
resolves.

**Defensible because** the submission template (what the assessment team fills in, revised
periodically) and the published release format (what downstream consumers of the database already
depend on) are two different documents with two different change processes. Renaming the release
column would break every existing consumer of the 2021/2023/2024 structure for a rename that exists
only in the submission template's own header.

**Consequence accepted**: the model field name and the released column name now differ
(`surface_temperature` vs. `water_temperature`), which the accessor and the annotation exist
specifically to bridge, and which a future reader of `columns.py`/`export.py`/`managers.py` needs to
know to look for.

**Revisit if** a future release of the published structure itself renames the column.

**ADR:** none — recorded here.

### D26 — Ref_IGSN stores through the sample identifier relationship the data model already specified

**Ambiguous because** `data-model.md` (line 470) and `docs/ghfdb_fields.md` already documented
`Ref_IGSN` as living on `HeatFlowInterval.identifiers` through the framework's generic sample
identifier relationship, but nothing wired the column to it: the reader declared it a pass-through
field with no attribute, and `managers.py` annotated it as a constant empty string on the way out.
What was left open was how the reader tells "no value" from a real one, and how the writer avoids
the identifier's own uniqueness constraint on a repeat import.

**Chosen**: a child row's `Ref_IGSN` (or the 2024-release spelling `igsn`, read the same way, `Ref_IGSN`
taking precedence when both are present) becomes a `fairdm.core.sample.models.SampleIdentifier` with
`type="IGSN"`, attached to that row's `HeatFlowInterval`, created in `after_save_instance` once the
interval has a primary key. `-`, empty and whitespace-only cells store nothing — a census of all 215
completed assessment-team submissions found 430 of 102,983 child rows carry anything at all in this
column, and every one of those 430 carries the single value `-`. A new `is_blank_cell()` helper in
`resources/widgets.py` recognises that marker alongside an empty or whitespace-only cell, reachable
by any future column that needs the same rule. The identifier is validated with the model's own
`full_clean()` before it is saved, so the framework's format check and normalisation apply, and a
malformed value is raised as `ValueError` — the same way every other invalid cell in this resource is
reported — rather than left to escape as an unhandled `ValidationError`.

The identifier is looked up by `(value, type)` rather than by `(related, type)`, though the model's
own constraint is `UniqueConstraint(fields=["related", "type"])`. `before_save_instance` rebuilds a
new, unsaved `HeatFlowInterval` on every call (T035/D18), so a re-imported row's interval is never
the same database row twice — confirmed by importing one row twice and reading `HeatFlow.sample_id`
after each call. Keying the identifier lookup on the interval would therefore create a second
identifier for the same value on every repeat import, and fail immediately on the value's own
uniqueness constraint (`AbstractIdentifier.value` is `unique=True`, and `AbstractIdentifier.clean()`
checks it again across every identifier subclass). An IGSN identifies one physical sample regardless
of which interval row currently represents it, so re-attaching the existing identifier to the row's
current interval is what makes a second import of an unchanged file a no-op instead of an integrity
error.

On export, `managers.py`'s `Value("", output_field=CharField())` annotation is replaced with a
correlated subquery reading `SampleIdentifier.value` where `related_id` equals the row's own
`sample_id` — `HeatFlow.sample_id` already is the interval's primary key, multi-table inheritance
shares it with the concrete `HeatFlowInterval` row, so no `heatflowinterval` traversal is needed —
wrapped in `Coalesce(..., Value(""))` so an interval with no identifier still reads as an empty
string. One subquery, evaluated by the database as part of the single query, the same way the nine
correction-flag subqueries already on this queryset are: no query per row.

`resources/export.py` declares its field for this column as `igsn`, not `Ref_IGSN` — a pre-existing
mismatch against `GHFDB_COLUMN_ORDER` tracked separately (issue #122, `TestGHFDBExportResourceDeclaration`
and its siblings in `test_export.py`, both `xfail(strict=True)`) that leaves the column absent from
every export regardless of what it resolves to. Renaming that one field to `Ref_IGSN` — the minimum
needed for this column specifically to appear in an export at all — does not touch any of the other
mismatched columns those tests still fail on, so they remain correctly `xfail`.

**Defensible because** every piece was already decided elsewhere: the storage location by
`data-model.md`, the corpus's own meaning of `-` by the census, and one identifier per interval by
the framework's own constraint. The `(value, type)` keying is the one choice this story made that the
task's own wording did not anticipate, made from directly reproducing the interval-recreation
behaviour rather than assuming the model's constraint shape was also the right upsert key.

**Consequence accepted**: an interval whose row is later resubmitted with a *different* IGSN value
leaves its previous identifier attached to the orphaned old interval row rather than deleting it —
the same orphaning `_build_interval` already produces for the interval itself on every repeat import,
not a new gap this story introduces.

**Revisit if** `_build_interval` starts reusing the existing interval row on an update instead of
building a new one, at which point keying the identifier on the interval directly, as first
suggested, becomes both correct and simpler.

**ADR:** none — recorded here.

### D27 — Two intervals in one file cannot claim the same IGSN

**Ambiguous because** D26 re-attaches an existing identifier to the row's current interval, which is
what makes a repeat import a no-op. Applied without qualification, that same re-attachment also
resolves a contributor's mistake: two rows in one file naming the same IGSN for two different depth
intervals import cleanly, the later row takes the identifier, and the earlier interval is left with
none. The import reports success and nothing records that a value was dropped.

**Chosen**: the resource records each IGSN value claimed during a run, keyed to the interval that
claimed it, and refuses a second interval claiming the same value with an error naming it. The record
is cleared in `before_import`, so the rule applies within one file and never across runs. A repeat
import of an unchanged file still re-attaches as D26 describes.

**Defensible because** an IGSN names one physical sample, so two depth intervals sharing one is a
statement that cannot be true, and the reader's job on a value it cannot accept is to say so. The
distinction the run-scoped record draws is exactly the one that matters: across runs the earlier
interval has already been replaced and re-attachment loses nothing, while within a run both intervals
are live and re-attachment loses one of them silently.

**Consequence accepted**: the file is refused whole rather than partially, because the resource runs
under `use_transactions`, so a contributor fixing a duplicated IGSN resubmits the file rather than a
correction to one row. That is the same all-or-nothing refusal every other invalid cell already gets.

**Revisit if** a future revision of the template allows one IGSN to name a set of intervals, which
would make the duplicate a legitimate statement rather than a mistake.

**ADR:** none — recorded here.

## What refuses a file

From 004 (its spec.md, then its decisions.md), then from 003 (its spec.md and BUG-007).

### Clarifications 2 and 4 (004)

2. **Is a violated obligation or allowed-range row a fault?**
   No. Only failures the portal genuinely cannot absorb refuse a file. Those two rows become checks
   at a later point. (FR-015.)
4. **Are all faults reported, or does the import stop at the first?**
   All of them, each located by row and column, so one pass over the file tells the team everything
   to fix. (FR-012.)

### D2 — Only failures the portal cannot absorb refuse a file


**Ambiguous because** the template carries three separate contracts of its own: the obligation row
(M/R/O), the allowed-range row, and the vocabulary sheet. Enforcing all three at import would have
been a defensible reading of "validate the file".

**Chosen**: the obligation row and the allowed-range row are not enforced. What refuses a file is a
header that is not the official one, a value the model cannot store, a vocabulary value with no
matching concept, or an empty mandatory model field.

**Defensible because** those two rows are data reporting contracts rather than storage constraints,
and the aim is for a good file to import smoothly with errors raised only where the database or the
application genuinely cannot accept what it is given. They become checks at a later point.

Note the asymmetry with D1: the vocabulary sheet is not a deferred check. It is simply not the
authority, while vocabulary validation against the portal's own concepts is in scope from the start.

**ADR:** docs/adr/0012-what-refuses-an-uploaded-file.md — graduated. It records all four refusals and
why the template's obligation and range rows are not among them.

### D6 — Three design-review findings, all verified and folded into the plan


The design review ran before any code was written, across compliance, security and architecture. It
returned three blocking findings, each checked against the code before being accepted.

**DR-001, critical.** The plan claimed `ConceptWidget.clean` and `MultiConceptWidget.clean` were the
only places a vocabulary value is interpreted. They are not. Every many-valued vocabulary column
reaches `MultiConceptWidget.clean` through `RelatedModelWidget.set_m2m_relations`, which wraps it in
`except (ValueError, ValidationError): pass` (`resources/widgets.py:294-295`). Thirteen of the
template's controlled-vocabulary columns take that path, so an unrecognised concept in any of them is
discarded and the relation left unset rather than refusing the file. Confirmed in the code. The
swallow is now T028a, and T028b requires the rule's test to use one of those thirteen columns, since
a test written against a single-valued column would have passed over the top of the defect.

**DR-002, high.** `rollback_on_validation_errors` only adds rollback on *validation* errors, and
those come from `Model.full_clean()` only when `Meta.clean_model_instances` is true, which defaults
to false and is set nowhere here. Row errors already roll back without the flag
(`import_export/resources.py:851-855`). So FR-011's fourth fault type, an empty mandatory model
field, had no path to a located fault: it would either write or raise a bare `IntegrityError` naming
no column. Confirmed against the installed library. `clean_model_instances = True` joins T022, and
T026a covers the case.

**DR-003, high.** The child natural key is built from `lat_NS`, `long_EW`, `q_top`, `q_bottom` and
`publication_reference` (`child.py:361-370`), so a resubmitted file correcting a depth interval no
longer matches its own earlier row and writes a second determination. Confirmed in the code. T034 now
names `q_top`/`q_bottom` as the field the test changes, rather than leaving "one changed value" to
chance.

All three remove uncertainty rather than adding architecture, which is the only kind of finding this
stage is meant to produce.

**ADR:** none — these are corrections to a plan before it was built, and the durable decisions they
touch are already covered by D1 and by the stories themselves.

### D15 — `clean_model_instances = True` needs `validate_instance()` to exclude three fields, or it refuses every row


**Ambiguous because** T022 asks for `clean_model_instances = True` on both resources' `Meta`, on the
strength of DR-002's claim that this is what makes `result.has_validation_errors()` populate at all.
Turning it on exactly as described broke every previously-passing test in
`tests/test_ghfdb/test_importers.py` and both `test_resources` import modules — not on anything the
row data got wrong, but on `sample`, `dataset` and `name`, all required by the `Measurement` base
class (`fairdm.core.measurement.models`) and all still unset at the point `full_clean()` runs.

**Confirmed in the code**: `import_row()` calls `validate_instance()` — which is where
`full_clean()` runs when `clean_model_instances` is true — before `save_instance()`, and
`save_instance()` is what calls `before_save_instance()`. Both resources' `before_save_instance()`
is where `instance.sample` (the site, or the depth interval) and `instance.dataset` are set; neither
resource ever sets `instance.name` on the measurement itself (the *site's* name is a separate field,
already stored on `HeatFlowSite`). `full_clean()` therefore always saw `sample`, `dataset` and `name`
as blank, on every row of every file, refusing files that had nothing wrong with them at all.

**Chosen**: both resources override `validate_instance()` to call `full_clean(exclude={...,
"sample", "dataset", "name"})` — the base implementation's own logic, with those three fields added
to the exclusion set alongside the fields `import_instance()` already flagged. `before_save_instance`
still sets all three, moments later, before the row is saved; the DB's own NOT NULL constraint is
the backstop if either resource ever fails to. `has_errors()` already rolls back on a row-level
exception regardless of `rollback_on_validation_errors` (`import_export/resources.py:851-855`), so
that backstop still refuses the file — it would simply report a database-level message instead of a
located, translated one.

**Defensible because** `sample`, `dataset` and `name` are resource-internal linkage, not columns the
uploaded file supplies — FR-011's fourth fault type is about a *spreadsheet cell* left empty that
maps to a required model field (`q`, `qc`, and siblings via `QuantityWidget`), not about the plumbing
that attaches a row to its site and dataset. Restructuring both resources so every hook that
populates a relation runs before `import_instance()`/`validate_instance()` would fix the same problem
at a structural level, but it is a far larger, riskier diff than this story's scope (`Meta` and the
entry point, per `plan.md`), for the same practical result on every case this story's tests cover.

**Consequence accepted**: a genuine future bug that left `sample`, `dataset` or `name` unset on save
would still surface as an unlocated `IntegrityError`-shaped row error rather than a located,
translated `full_clean()` message. It would still refuse the file — `has_errors()` does not depend on
the flag — just with a worse message than the fields this story's fault type actually targets get.

**Revisit if**: a later story moves relation-population into `after_init_instance()` (or another hook
that runs before `validate_instance()`) for both resources — at that point the exclusion is no longer
needed and should be removed along with it.

**ADR:** none — carried at the code, in `project/ghfdb/resources/validation.py`, which states which three fields are excluded and why.

### D16 — The all-or-nothing pass does not literally pass `dry_run=True`; it uses an explicit outer `set_rollback`


**Ambiguous because** T025 describes "run the whole pass in dry-run, gather every row error, and
commit only when there are none." The literal reading is: call both resources' `import_data()` with
`dry_run=True` first to discover faults, then call them again with `dry_run=False` to commit.

**Chosen**: neither pass is ever called with `dry_run=True`. Both still run once, for real, inside
the existing outer `transaction.atomic()`; afterward, if `GHFDBImportOutcome.has_errors()` is true,
`transaction.set_rollback(True)` is called before the `with` block exits, discarding everything both
passes wrote.

**Confirmed in the code, empirically, before writing this**: `import_data()`'s own
`atomic_if_using_transaction(...)` wraps the *entire* `import_data_inner()` call in one savepoint per
resource, and `dry_run=True` marks that savepoint to roll back unconditionally at the end of that
same `import_data()` call — before the next one starts. The child pass resolves its parent via
`ID_parent`/coordinates, both of which require the parent pass's rows to still be visible when the
child pass runs. Verified directly: a `dry_run=True` parent import's rows are invisible to a query
run immediately afterward, *inside the same outer transaction* (row count 0, where the real pass
gives 1). Calling both passes with `dry_run=True` independently would make every child row that
resolves its parent by `ID_parent` fail to find one — refusing every file, including a clean one,
for a reason that has nothing to do with the file.

**Defensible because** the property T025 actually needs — nothing commits unless both passes are
clean — holds under `set_rollback` exactly as it would under a literal dry run, and does not disturb
the cross-pass visibility the child pass has always depended on. Verified directly: a parent-only
fault on one row, with the child pass entirely clean, still leaves zero rows of either kind after the
call returns (`test_two_widely_separated_faults_are_both_reported_and_nothing_lands`, T024).

**Consequence accepted**: this costs one extra query round-trip's worth of nothing over the naive
"trust each pass's own rollback" version it replaces — no extra `import_data()` calls are made, so
the runtime cost of this story's fix is the same as before it.

**Revisit if**: a future story reduces the two passes to one, or removes the child pass's dependency
on the parent pass's rows being visible mid-transaction — at that point revisit whether a literal
dry-run preview is worth adding back for a cheaper failure path on a very large file.

**ADR:** none — carried at the code, in the comment above `transaction.set_rollback(True)` in `project/ghfdb/importers.py`.

### D17 — `set_m2m_relations`'s fault reaches `import_row`'s own exception handling unaided


**Ambiguous because** T028a's task description flags that `set_m2m_relations` "runs after the row is saved,
inside the transaction, so a raise from here may not reach the resource's error collection the way a
clean-time fault does" — raising the question of whether narrowing the swallowed `except` is enough
on its own, or whether the fault additionally needs to be threaded through some other channel (an
explicit `import_validation_errors` dict, a deferred re-raise from `after_import_row`, or similar) to
be recorded at all.

**Confirmed in the installed library, empirically, before writing this**: every caller of
`set_m2m_relations` (`GHFDBParentImportResource.after_save_instance`,
`GHFDBChildImportResource.after_save_instance`) invokes it directly, with nothing between it and the
resource's own `after_save_instance` hook. `import_export.resources.Resource.save_instance()`
(`resources.py:281-309`) calls `before_save_instance()`, does the actual `instance.save()`, then calls
`after_save_instance()` — all three in the same call frame — and `save_instance()` itself is called
from inside `import_row()`'s single outer `try` block (`resources.py:754`), which already wraps
`before_save_instance()`. An exception raised from `after_save_instance()` therefore unwinds through
exactly the same `try`/`except ValidationError`/`except Exception` in `import_row()`
(`resources.py:768-779`) that a `before_save_instance()` exception does — there is no separate path
and nothing to wire up. Verified directly: with the swallow narrowed, an unrecognised concept in
`tc_method` produces `outcome.has_errors() is True`, `outcome.child.row_errors()` naming row 1, and
`tc_method` in the recorded message (T028b) — and reverting the narrowing to the original bare
`except (ValueError, ValidationError): pass` makes the same assertion fail with `has_errors() is
False`, the concept silently dropped and every other row's data committed (probe transcript recorded
during implementation under T028b).

**Chosen**: `set_m2m_relations` re-raises exactly like `RelatedModelWidget.clean`'s existing scalar
loop already does — catch `(ValueError, ValidationError)`, wrap as `ValueError("%(model)s:
%(err)s")`, re-raise with `from exc` — now also passing `column=row_col` through to
`MultiConceptWidget.clean` so the many-valued path names its column the same way T028 made the scalar
path do. No new recording channel; the one `import_row()` already uses for `before_save_instance` is
sufficient, because `after_save_instance` runs inside the same protected call.

**Defensible because** the resource never needed a new fault channel — DR-001's five-word phrase "so
the swallow is now T028a" undersold how small the actual fix is once the call graph is traced, and
building a separate recording path for something the existing mechanism already covers would be
exactly the unjustified complexity the project's simplicity rules rule out.

**Consequence accepted**: an unrecognised concept in any of the thirteen many-valued columns now
refuses the whole file (FR-011, FR-013), the same as a single-valued column fault did after T028 —
where before T028a it was silently discarded and the relation left unset while everything else in the
file committed.

**Revisit if**: a future resource calls `set_m2m_relations` from a hook that does *not* run inside
`import_row()`'s own `try` (a bulk path, an async task, a call made outside the import machinery
entirely) — at that point this decision's premise no longer holds and the fault needs an explicit
channel of its own.

**ADR:** none — carried in `set_m2m_relations`'s own docstring, which records why the existing handling reaches it unaided.

### D21 — Two pre-existing tests changed at review, and why neither is a weakened assertion

**Ambiguous because** the review fixes touch two tests that existed before this pass, which the
guardrail flags for triage rather than waving through.

**Confirmed in the code**: both changes are inputs, not assertions. `test_importers.ROW` — the row
dict every test in the module builds its dataset from — gained `geo_lithology` and
`geo_stratigraphy`, two columns the official template carries and the fixture row simply did not
list, with empty values. `test_the_import_never_opens_the_controlled_vocabulary_sheet` now imports a
copy of the template with the two ADR 0003 misspellings corrected, because the distributed template
is refused on its header and a refusal never reaches the sheet the test is about.

**Chosen**: both kept. No assertion, expected value or count changed in either test, and the second
test's claim — the reader never opens the vocabulary sheet — is now proven against a file the reader
actually reads through, which is strictly stronger than proving it against a file refused first.

**Defensible because** the alternative for the second test is to assert the absence of a sheet access
that could not have happened anyway, which is the vacuous shape this feature's own D14 probe rule
exists to catch.

**Consequence accepted**: the module's row fixture now has to carry every required template column,
so a future template column added to the contract has to be added here too. That is the same
coupling the header check itself introduces, and the failure is loud.

**Revisit if** the fixture row grows far enough from a real submission that building it from the
template file itself becomes simpler than maintaining the dict.

**ADR:** none — a guardrail triage for this pass's two test-input changes, recorded here with the reason each is not a weakened assertion.

### A dated line from 003's specification header

**Bugfix**: 2026-04-16 — [BUG-007] Added widget type-guard requirement: all widget `clean()` methods that call `.strip()` (directly or via `CharWidget`) MUST wrap that call in `try/except AttributeError` and re-raise as a descriptive `ValueError` naming the column and the unexpected value, so that numeric cell values from the XLSX loader produce actionable errors rather than a bare `AttributeError`.

### From 003, BUG-007. Widget `AttributeError` on Non-Text Cell Values Gives Unhelpful Error

**Type**: Untested flow
**Severity**: Medium
**Feature**: 003-ghfdb-import-export
**Reported**: 2026-04-16
**Status**: Patched
**Patched**: 2026-04-16

#### Description

When importing child records, users encounter the error:

> `Line number: 1 - 'int' object has no attribute 'strip'`

This occurs when a spreadsheet cell that the importer expects to contain text (e.g. a controlled-vocabulary label or a site name) is loaded as a numeric type by openpyxl/tablib. This is possible when a user has entered a value that the XLSX loader interprets as a number — for example, entering `1` into a vocabulary column, or leaving a formula that evaluates to a number in a text field.

The raw `AttributeError` from Python is surfaced directly to the user with no indication of which column caused the problem or how to fix it. This makes the error effectively unactionable.

**Observed behaviour**: `'int' object has no attribute 'strip'` at line 1 (or any data row), with no column or field name.

**Expected behaviour**: A descriptive `ValueError` identifying the column name and the unexpected type, e.g.:
> `Column 'q_method' received a non-text value (42); expected a vocabulary label for HeatFlowMethod. Check that the cell contains text, not a number.`

**Root cause (code locations)**: Several widget `clean()` methods call `.strip()` — or call `super().clean()` which delegates to `CharWidget.clean()` which calls `.strip()` — without guarding against non-string types:

1. **`ConceptWidget.clean()`** (`widgets.py`): calls `super().clean(value, row, **kwargs)` which invokes `CharWidget.clean()`. The `import_export` `CharWidget.clean()` implementation calls `value.strip()` unconditionally, so any `int` or `float` cell value raises `AttributeError` here with no column context.

2. **`RelatedModelWidget.clean()` — sentinel column check** (`widgets.py`, line 225): `sentinel_val = ((row or {}).get(self.sentinel_column) or "").strip()`. If the sentinel column holds an integer (e.g. openpyxl read a numeric cell), `(int_value or "")` evaluates to `int_value` (for any non-zero int), and `.strip()` fails with `AttributeError`.

3. **`ParentWidget.clean()` — name sentinel check** (`widgets.py`, line 303): `if not ((row or {}).get("name") or "").strip():` — same pattern, same failure mode if the `name` column holds a number.

#### Recommended Fix

Wrap each affected spot in a `try/except AttributeError` block and re-raise a `ValueError` with the column name and actual value. This is more targeted than a blanket `str()` cast and gives users actionable diagnostic information.

**`ConceptWidget.clean()`** — wrap the `super().clean()` call:

```python
def clean(self, value, row=None, **kwargs):
    try:
        val = super().clean(value, row, **kwargs)
    except AttributeError:
        raise ValueError(
            _("Column value %(val)r is not a text string; expected a vocabulary label "
              "for %(vocab)s. Check that the cell contains text and not a number.")
            % {"val": value, "vocab": self.vocabulary.__name__}
        )
    ...
```

**`RelatedModelWidget.clean()` — sentinel check** — wrap with column name context:

```python
if self.sentinel_column is not None:
    raw_sentinel = (row or {}).get(self.sentinel_column)
    try:
        sentinel_val = (raw_sentinel or "").strip()
    except AttributeError:
        raise ValueError(
            _("Column '%(col)s' contains a non-text value %(val)r; expected a text string.")
            % {"col": self.sentinel_column, "val": raw_sentinel}
        )
    if not sentinel_val:
        return None
```

**`ParentWidget.clean()` — name sentinel** — same pattern:

```python
raw_name = (row or {}).get("name")
try:
    if not (raw_name or "").strip():
        return None
except AttributeError:
    raise ValueError(
        _("Column 'name' contains a non-text value %(val)r; expected a site name string.")
        % {"val": raw_name}
    )
```

**Follow-up steps**:

3. Implement the `try/except` guards in `project/ghfdb/resources/widgets.py`
4. Add a regression test in `tests/test_ghfdb/test_resources/testwidgets.py`: assert that passing an `int` to `ConceptWidget.clean()` and to a `RelatedModelWidget` with a numeric sentinel raises a `ValueError` whose message contains the column name

## The portal's vocabularies decide

From 004 (its spec.md, then its decisions.md; both also in FS-001), then from 003 (its spec.md and data-model.md).

### Clarification 1 (004)

1. **Which vocabulary decides whether a value is acceptable, the portal's or the template's?**
   The portal's. The template's vocabulary sheet is guidance for whoever fills the spreadsheet in. A
   file that agrees with the sheet but names a concept the portal does not hold is still refused.
   Disagreements between the two are settled as real datasets are imported, not by code written
   here. (FR-013, FR-014, US-5.)

### D1 — The portal's vocabularies are the authority, the template's sheet is not


**Ambiguous because** the upload template ships a `controlled vocabulary` sheet listing permitted
values, and the portal separately holds its own concepts for the same columns. Either could have
been treated as the thing an import validates against, and the sheet is the more convenient of the
two because it travels with the file.

**Chosen**: the portal's concepts decide. The sheet is guidance for whoever fills the spreadsheet in
and is never read by the import. A value the sheet permits but the portal holds no concept for still
refuses the file.

**Defensible because** it is the standing ruling for this portal, given while the specification was written, on
2026-09-10: the vocabularies in the portal app are canon and are what matters. It also has the better
failure mode. Validating against the file lets a stale or edited copy of the sheet decide what enters
the database, which puts the authority inside the artefact being checked.

**Consequence accepted**: the two will disagree, and a file that a data provider believes is correct
will be refused. That is worked out as real datasets are imported, not by reconciliation code
written now.

**ADR:** docs/adr/0011-the-portal-concepts-decide-a-vocabulary-value.md — graduated. The portal's own
concepts decide what a controlled-vocabulary value may be.

### A dated line from 003's specification header

**Refined**: 2026-04-15 — Added controlled-vocabulary import normalization for bracket-wrapped and mixed-case template values.

### The overview's paragraph on vocabulary normalisation (003's specification)

All import/export actions are staff-only via the Django admin. Vocabulary tokens from spreadsheet cells are normalised (square brackets stripped, then lowercased) before matching database concepts (FR-016), ensuring standard GHFDB upload-template values such as `[Onshore (continental)]` are accepted.

### The vocabulary widgets as planned in April 2026 (data-model.md)

#### Leaf Widgets

| Widget | Purpose | Notes |
|--------|---------|-------|
| `ConceptWidget` | Maps spreadsheet label → `Concept` instance | Case-insensitive; FR-016 normalisation applied |
| `MultiConceptWidget` | Semicolon-split + batched `ConceptWidget` | Returns list of `Concept` instances |
| `QuantityWidget` | Converts numeric string → `Pint Quantity`; renders as plain magnitude | Unit specified at init |
| `YesNoWidget` | `"Yes"` → `True`, `"No"` → `False`, empty → `None` | |

#### FR-016 Normalisation

All concept token inputs are processed by `normalize_vocab_token(raw)` before cache lookup:

```python
def normalize_vocab_token(raw: str) -> str:
    """Strip square brackets and lowercase for vocabulary matching."""
    return raw.strip("[]").lower()
```

Error messages include the **original** pre-normalisation token text for user traceability.

## Importing the same file again

From 004 (its spec.md, then its decisions.md), then from 003 (its spec.md and BUG-003).

### Clarification 5 (004)

5. **Does a repeat import add a second copy?**
   No, it updates in place. (FR-016.)

### D18 — The child's no-ID natural key drops q_top/q_bottom for the row's file position


**Ambiguous because** T034 confirmed DR-003 directly: `_child_natural_key` (child.py) built the
no-ID lookup key from `lat_NS`, `long_EW`, `q_top`, `q_bottom` and `publication_reference`, so
correcting a depth interval — the single most plausible real correction — changed the key and wrote
a second determination instead of updating the first. T035's task description named three shapes a fix could
take: a narrower key, a different match strategy, or something else, and required whatever is chosen
to keep two rows that are genuinely different determinations at one site distinct — narrowing until
real siblings collide trades a duplicate for silent data loss, the worse failure.

**Chosen**: `q_top`/`q_bottom` are dropped from the key entirely, replaced with the row's position in
the file. `GHFDBChildImportResource.before_import_row` now records `kwargs["row_number"]` (the
index `import_row()` already receives, restarting at 1 on every `import_data()` call) on `self`
before `get_or_init_instance` runs; `_child_natural_key` reads it back. The key is now
`f"{lat}:{lon}:{pub_ref}:{row_number}"`.

**Alternatives considered and rejected**:

- **Narrow the key to just `lat`/`lon`/`publication_reference`, dropping the depth interval with
  nothing to replace it.** Rejected outright — this is exactly the collision the task's prohibition
  names: two genuinely different determinations at one site sharing a publication reference (a paper
  reporting two depths from the same borehole) would resolve to the same key and the second import
  would overwrite the first's data rather than adding beside it. T035's own regression test
  (`test_two_distinct_determinations_at_one_site_stay_distinct_across_reimport`) constructs exactly
  this case.
- **Keep `q_top`/`q_bottom` in the key but round them, or key on interval midpoint.** Rejected: a
  correction that moves the interval by more than the rounding tolerance is still indistinguishable
  from a genuinely new determination at a nearby depth, so this only narrows the window in which the
  defect reproduces rather than closing it, and invents a tolerance the spec gives no basis for.
- **A separate explicit ordinal counted per `(lat, lon, publication_reference)` group**, injected as
  a synthetic dataset column in `before_import` the way `ID`/`ID_parent` already are. Rejected as
  needless complexity for the same outcome: `row_number` is already unique per row and already
  available through the hook `import_row()` calls immediately before `get_or_init_instance`, so a
  second counting mechanism scoped to a sub-group buys nothing this story needs.

**Defensible because** file position is the one thing this correction scenario ("the same
spreadsheet, one value changed") reliably holds constant, since the story's own acceptance criteria
describe re-sending the same file with an edit, not a reordered or restructured one. It is also
strictly more distinguishing than the key it replaces: `row_number` alone already guarantees two
rows in the same file never collide, before `lat`/`lon`/`publication_reference` are even considered,
so keeping those three fields in the key is redundancy for readability and future debugging, not a
requirement for correctness.

**Verified in the code**: `import_export.resources.Resource.import_row()` calls
`self.before_import_row(row, **kwargs)` then `self.get_or_init_instance(instance_loader, row)` in the
same call, for one row, before advancing to the next
(`import_export/resources.py:714-715` in the installed library) — so the row number captured in
`before_import_row` is still current when `_child_natural_key` is read from both
`get_or_init_instance` (the lookup) and `before_save_instance` (setting `instance.name` to match).
`import_data_inner()`'s row loop (`resources.py:897`) restarts `row_number` at 1 on every
`import_data()` call, confirmed by reading the loop directly — not assumed — so a second call
importing the same rows in the same order reproduces the same keys.

**Consequence accepted**: a re-sent file that reorders, inserts or removes rows ahead of a given
determination's row will compute a different key for it and treat it as a new determination rather
than matching the original — the same limitation the coordinate-only parent-side fallback already
has for anything beyond "the same file, one value changed" (D11 onward never claimed to survive
reordering either). Out of this story's scope: the acceptance criteria describe an edited resend, not
a restructured one.

**Revisit if**: a future story needs re-import to survive row reordering or insertion/deletion ahead
of an existing row — at that point file position stops being a reliable proxy for row identity and a
persisted identifier (assigning and round-tripping a real `ID` on export, for instance) is the actual
fix.

**ADR:** docs/adr/0014-a-determination-without-an-identifier-is-its-row.md — graduated. A determination
with no identifier is recognised by its site, its publication and its place in the file.

### Two dated lines from 003's specification header

**Bugfix**: 2026-04-14 — [BUG-003] Updated import upsert identifiers for standard upload templates that omit `ID`/`ID_parent`.
**Bugfix**: 2026-04-15 — [BUG-003] Clarified header-validation-safe upsert: template fallback MUST work when `ID` / `ID_parent` headers are absent from uploaded files.

### From 003, BUG-003. import_id_fields Uses ID/ID_parent Absent from Standard Upload Template

**Type**: Spec gap
**Severity**: High
**Feature**: 003-ghfdb-import-export
**Reported**: 2026-04-14
**Status**: Patched
**Patched**: 2026-04-15

#### Description

**Follow-up (2026-04-15)**: Standard-template uploads still fail in one path before row-level fallback logic executes, with:

`The following fields are declared in 'import_id_fields' but are not present in the file headers: ID_parent`

The standard GHFDB upload template for individual datasets does **not** include `ID` or `ID_parent` columns. These identifiers are GHFDB database-level IDs assigned by the database maintainers when compiling an official release, not something individual dataset contributors provide.

Both import resources currently specify `import_id_fields` that depend on these missing columns:

- `GHFDBParentImportResource.Meta.import_id_fields = ("ID_parent",)` — the resource field `ID_parent` maps `attribute="local_id"` on `ParentHeatFlow`. When the upload template omits `ID_parent`, every row has `local_id=None`, and django-import-export cannot distinguish existing records from new ones. Re-importing the same file silently creates duplicates instead of upserting.
- `GHFDBChildImportResource.Meta.import_id_fields = ("local_id",)` — `local_id` maps to the `ID` spreadsheet column. Same failure mode: absent `ID` → `local_id=None` on all rows → upsert broken → duplicates on re-import.

The `_get_or_create_site()` helper in `parent.py` also falls through to an unconditional `HeatFlowSite()` creation when `id_parent` is empty, confirming that the parent resource has no fallback upsert path when `ID_parent` is absent.

**Expected behaviour**: A user uploads the standard individual-dataset template (no `ID`/`ID_parent` columns) twice. The second import updates existing records; no duplicates are created.

**Actual behaviour**: Standard-template imports can fail early with header-validation errors because `import_id_fields` declares optional `ID_parent` / `ID` fields that are absent from file headers.

**Suggested fix**: Remove `ID`/`ID_parent` from `import_id_fields` for both resources and use columns that are always present in the standard upload template. Use `lat_NS` + `long_EW` spreadsheet columns as the natural key for the parent resource. For child records, use a location/depth/publication-reference key (e.g., `lat_NS` + `long_EW` + `q_top` + `q_bottom` + `publication_reference`) so different references can submit distinct child heat-flow values over the same depth interval at the same site.

#### Root Cause Analysis

The spec and plan were written with the official GHFDB release workflow in mind (round-trip: export → re-import the same file). In that context `ID` and `ID_parent` are always present. The individual dataset upload workflow — where contributors provide fresh data without pre-assigned GHFDB IDs — was not considered when FR-006 was drafted. As a result, both import resources were designed and implemented with `import_id_fields` that are only valid for the round-trip case, leaving the standard upload template path without a functioning upsert strategy.

The first patch added template-aware fallback matching, but did not fully account for django-import-export header-level `import_id_fields` checks. That left a remaining failure mode when optional ID headers are omitted entirely.

#### Recommended Fix

- Ensure `GHFDBParentImportResource` does not require `ID_parent` in `import_id_fields` for standard uploads where that header is absent, while preserving deterministic parent upsert.

- Ensure `GHFDBChildImportResource` does not require `ID`/`ID_parent` in `import_id_fields` for standard uploads where those headers are absent, while preserving location/depth/publication-reference matching so distinct references do not collapse.
- Update `before_import()` deduplication in the parent resource to key on the new natural-key columns.
- Add test cases covering re-import with `ID`/`ID_parent` headers removed for both resources.

## Checking a file and reporting what is wrong

From 005 (its spec.md, then its decisions.md; both sections also bear on FS-010).

### Clarification, session 2026-09-15 (005)

- **Q**: Does the check report distinguish records that would be created from records that would be
  updated? **A**: yes. Re-importing a corrected file over a private dataset is the expected path
  after a send-back, and a report that counts only totals would tell the uploader nothing about
  whether their correction landed. FR-009.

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

**ADR:** none — FS-009's own decision record (004's D16, above) already carries this at the code, in the comment above the rollback it explains. A second record would be a second place to keep in step.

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

## The import in the administration interface

From 003 (its spec.md, BUG-002, BUG-005 and BUG-006).

### Four dated lines from 003's specification header

**Bugfix**: 2026-04-14 — [BUG-002] Added admin import-route compatibility requirement for django-import-export hook methods.

**Bugfix**: 2026-04-15 — [BUG-005] Added confirm-page display constraint: the internal `AUTO_PARENT:` / `AUTO_CHILD:` synthetic upsert keys must never appear in the user-facing import confirm-page diff view; `ID_parent` must show the actual `ParentHeatFlow.local_id` value (or be empty for standard uploads with no explicit ID).
**Bugfix**: 2026-04-15 — [BUG-006] Added confirm-page column-order constraint: the import confirm-page diff view MUST present columns in the same left-to-right order as the GHFDB spreadsheet template (`PARENT_COLUMNS` for the parent resource; `GHFDB_COLUMN_ORDER` for the child resource).

**Bugfix**: 2026-04-23 — [BUG-010] Four implementation changes MUST be made to align code with the updated canonical constants. (1) Remove the old hardcoded lowercase `GHFDB_COLUMN_ORDER` tuple from `constants.py` — the derived list takes precedence but the tuple creates confusion and must be deleted. (2) Rename all scalar annotation keys in `GHFDBChildQuerySet.as_ghfdb_flat()` to match the canonical names from `PARENT_COLUMNS` and `CHILD_COLUMNS` exactly (including case), e.g. `"name"`, `"lat_NS"`, `"long_EW"`, `"elevation"`, `"environment"`, `"p_comment"`, `"corr_HP_flag"`, `"total_depth_MD"`, `"total_depth_TVD"`, `"explo_method"`, `"ID_parent"`, `"q"`, `"q_uncertainty"` instead of the old prefixed/lowercase variants. (3) Add `as_ghfdb_flat()` to `GHFDBParentQuerySet` (and its matching manager delegate) that annotates all scalar `PARENT_COLUMNS` fields against the `ParentHeatFlow` / `HeatFlowSite` model paths, with annotation keys matching `PARENT_COLUMNS` names exactly. (4) Update `GHFDBChildImportResource.get_user_visible_fields()` column-order lookup so that both the lookup-dict keys AND the field `column_name` values are lowercased before matching — since `GHFDB_COLUMN_ORDER` now contains mixed-case names (e.g. `T_grad_mean`, `lat_NS`, `corr_HP_flag`), the previous one-sided `.lower()` on `column_name` is insufficient. Updated Acceptance Scenario 13.

### From 003, BUG-002. Admin Import View Crashes on GHFDB Resource-Class Hook

**Type**: Implementation drift
**Severity**: High
**Feature**: 003-ghfdb-import-export
**Reported**: 2026-04-14
**Status**: Patched
**Patched**: 2026-04-14

#### Description

Navigating to the GHFDB admin import page at `/admin/ghfdb/ghfdb/import/` fails before the form renders with:

`TypeError at /admin/ghfdb/ghfdb/import/`
`GHFDBChildAdmin.get_import_resource_classes() takes 1 positional argument but 2 were given`

Expected behavior:

- A staff user can open the GHFDB admin import page and select the available import resource classes.

Actual behavior:

- The import page crashes during admin view setup because the `GHFDBChildAdmin` hook method signature does not match what `ImportExportMixin` calls.

#### Root Cause Analysis

This bug is caused by implementation drift at the Django admin integration boundary.

- `GHFDBChildAdmin` inherits from `ImportExportMixin` in `project/ghfdb/admin.py`.
- The admin class defines `get_import_resource_classes(self)` without accepting the request argument expected by the mixin call site.
- When the admin import view calls this hook with the request object, Python raises `TypeError` because the method signature is too narrow.
- Existing tests cover anonymous redirect behavior and resource behavior in isolation, but they do not exercise the authenticated admin import page where the hook is actually invoked.

### From 003, BUG-005. Import Confirm Page Displays AUTO_PARENT Key Instead of local_id

**Type**: Implementation drift
**Severity**: Medium
**Feature**: 003-ghfdb-import-export
**Reported**: 2026-04-15
**Status**: Patched
**Patched**: 2026-04-15

#### Description

On the Django admin import confirm page (the review/dry-run step shown before the user clicks "Confirm Import"), the `ID_parent` column displays the synthetic `AUTO_PARENT:<lat>:<lon>` key rather than the actual `ParentHeatFlow.local_id` value.

**Observed**: `ID_parent` cell shows `AUTO_PARENT:-8.0605:114.24438`
**Expected**: `ID_parent` cell should show the `local_id` value of the parent record (e.g. a GHFDB spreadsheet ID or a meaningful site identifier)

The synthetic key is an internal implementation detail of the template-aware upsert fallback (BUG-003 fix). It is injected into `ID_parent` by `before_import_row()` to satisfy `import_id_fields` header validation and drive the upsert lookup. However, it leaks into the confirm-page diff view that django-import-export renders to the user, replacing what should be a human-readable identifier.

#### Root Cause Analysis

`before_import_row()` unconditionally overwrites `row["ID_parent"]` with `_effective_parent_id()`, which returns either the explicit spreadsheet value (if present) or the synthetic `AUTO_PARENT:<lat>:<lon>` fallback. django-import-export uses the row dict — including this overwritten value — to build the confirm-page diff table. The synthetic key was designed as a private upsert handle, not a display value, but no separation exists between the internal upsert key and the value rendered to the user.

The fix should ensure that:

1. The internal upsert key (used by `import_id_fields`) is the `AUTO_PARENT:` value when no explicit ID is present.
2. The displayed `ID_parent` on the confirm page is either the original spreadsheet value or the `local_id` that will be assigned to the `ParentHeatFlow` record (e.g. derived from the site name or left blank if not available).

One clean approach: store the synthetic key in a separate, non-displayed field (e.g. `_upsert_key`) and keep `ID_parent` as the user-visible identifier mapped to `ParentHeatFlow.local_id`.

#### Recommended Fix

1. **parent.py**: Remove `_effective_parent_id`, `_normalize_decimal`, and `before_import_row`. Deduplicate in `before_import()` by lat/lon tuple directly. In `_get_or_create_site()`, look up existing sites by `location__x` / `location__y` when `ID_parent` is empty. Leave `local_id` empty for template rows.
2. **child.py**: Remove `_effective_parent_id`, `_effective_child_id`, `_normalize_decimal`, and `before_import_row`. Add `_resolve_parent_by_location()` to look up `ParentHeatFlow` via `HeatFlowSite.location` when `ID_parent` / `ForeignKeyWidget` returns no match.
3. Update tests to assert no `AUTO_PARENT:` / `AUTO_CHILD:` prefixes appear in `local_id` fields after import.

### From 003, BUG-006. Import Preview Columns Not Ordered by Spreadsheet Template

**Type**: Spec gap
**Severity**: Low
**Feature**: 003-ghfdb-import-export
**Reported**: 2026-04-15
**Status**: Patched
**Patched**: 2026-04-15
**Fixed**: 2026-04-15

#### Description

On the Django admin import confirm page (the dry-run review step), columns are displayed in Python field-declaration order rather than in the canonical GHFDB spreadsheet template column order.

**Observed**: The import preview for `GHFDBParentImportResource` shows `p_comment` and `corr_HP_flag` immediately after `q_uncertainty`, because those fields are declared first in the resource class. The passthrough fields `name`, `lat_NS`, `long_EW`, `elevation`, `environment` appear later, even though they come before `p_comment` in the GHFDB template.

**Expected**: Columns in the import preview MUST appear in the same left-to-right order as the uploaded spreadsheet template — for the parent resource this is `PARENT_COLUMNS` order; for the child resource this is `GHFDB_COLUMN_ORDER` order. Staff users rely on the preview to verify correctness row-by-row before confirming; a column order that differs from the source file makes that verification error-prone.

**Root cause**: `django-import-export` determines the confirm-page diff table column order via `get_user_visible_fields()` → `get_fields()`, which returns fields in Python class-declaration order. Neither `GHFDBParentImportResource` nor `GHFDBChildImportResource` overrides `get_user_visible_fields()` (or adds a `Meta.import_order`) to enforce template order.

In `GHFDBParentImportResource` the field declarations diverge from `PARENT_COLUMNS` starting at position 4: the resource declares `p_comment` (template position 9) and `corr_HP_flag` (template position 10) before the passthrough fields `name`, `lat_NS`, `long_EW`, `elevation`, `environment`. In `GHFDBChildImportResource` the child-specific fields are grouped by type at the top of the class, while `GHFDB_COLUMN_ORDER` interleaves parent and child columns in a different sequence.

#### Root Cause Analysis

The spec explicitly requires the export to produce columns in canonical GHFDB template order (US3 scenario 1) but contains no equivalent requirement for the import confirm-page preview. When the resources were implemented, field declarations were grouped by semantic role (mapped vs. pass-through) rather than by spreadsheet column position. Because `django-import-export` uses declaration order for the diff headers, the preview now presents a different column sequence than the source file, making staff review harder. The omission is a spec gap, not an implementation error — the resource correctly reads every column; only the display order is wrong.

#### Recommended Fix

3. In `parent.py`: override `get_user_visible_fields()` to return fields sorted by their `column_name`'s position in `PARENT_COLUMNS` (unknown columns sorted to the end).
4. In `child.py`: override `get_user_visible_fields()` to return fields sorted by their `column_name`'s position in `GHFDB_COLUMN_ORDER` (using the canonical spreadsheet header names, not the lowercase Python attribute names).
5. Add regression assertions in `test_parent_import.py` and `test_child_import.py` that `get_user_visible_fields()` returns fields in the exact template order.

## The release import direction ends

From 004.

### D5 — Roadmap corrections this feature carries


R3 and R5 are struck through, with an ADR recording that the data assessment team ended the release
import direction. R6 gains a note that this feature delivers its programmatic half and the page
follows separately. Recorded here because they are decisions this feature took, and they land on this
branch.

**ADR:** none — roadmap bookkeeping. The decision behind the strike-throughs is ADR 0010, which already exists.

## Where the code differs

Checked against the code at the commit linked above.

### The upload template and its header

- The template the portal reads now has 74 columns, not seventy: revision 2026.03 renamed `water_temperature` to `Surface_temperature` and added `T_top_mean`, `T_top_uncertainty`, `T_bot_mean` and `T_bot_uncertainty` (`UPLOAD_TEMPLATE_HEADER_ROW` in `project/ghfdb/constants.py`). 003's data-model speaks of about 62 columns, the published structure of its time.
- 004's D19 gives `Ref_IGSN` and `igsn` as optional because nothing in the data model holds them. Both are still optional (`OPTIONAL_TEMPLATE_COLUMNS`), but since 004's D26 `Ref_IGSN` is stored as the interval's IGSN identifier (`GHFDBChildImportResource._create_igsn_identifier`).
- 004's D7 describes `META_FIELDS` gaining `ID` and the reviewer columns, and the reconciliation test reading `PARENT_COLUMNS + CHILD_COLUMNS + META_FIELDS`. The header check itself no longer uses those lists: it reads `UPLOAD_TEMPLATE_HEADER_ROW` (004's D19), and `ACCEPTED_UNSTORED_COLUMNS` and `TEMPLATE_ONLY_COLUMNS` name the template's own columns beside the published ones.
- The reader still reads every row after the header rows, the template's 500 numbered empty rows included, and those rows are refused for an empty heat flow value (https://github.com/ihfc-iugg/ghfdb-portal/issues/245). A workbook without a "data list" sheet raises `KeyError`, and a file that is not a workbook raises `zipfile.BadZipFile`, from `GHFDBImportFormat.create_dataset` (https://github.com/ihfc-iugg/ghfdb-portal/issues/247).
- `GHFDBImportFormat`'s docstring calls rows 1 to 5 "title, description, and metadata"; 003's R04 and BUG-004 name them identifier, obligation, domain, quality relevance and name. Both formats skip them.

### The dataset an import writes to

- The fallback `kwargs.get("fairdm_dataset") or FairDataset.all_objects.first()` is gone from both resources: `GHFDBParentImportResource.before_import` (`project/ghfdb/resources/parent.py:97-103`) and `GHFDBChildImportResource.before_import` (`project/ghfdb/resources/child.py:226-232`) raise when no dataset is named, and `import_ghfdb_template` returns an outcome with an error and writes nothing (`tests/test_ghfdb/test_importers.py::TestImportGHFDBTemplate::test_refuses_when_no_dataset_is_named`).
- 004's D12 has `GHFDBParentAdmin.process_dataset` reach `import_ghfdb_template`. It still does (`project/ghfdb/admin.py:307-318`), but neither admin import page gets that far: django-import-export's first step imports the file as a dry run through the resource without `fairdm_dataset`, the resource refuses in `before_import`, and the page shows that error. `process_dataset` would also return a `GHFDBImportOutcome` where the library expects a `Result`, and would run the child pass from the site changelist.

### Sites, parent values and children

- 003's data-model maps `ID_parent` and `ID` to `local_id`. The parent value's and child's identifier is now `ghfdb_id` (`GHFDBParentImportResource.ID_parent`, `GHFDBChildImportResource.ghfdb_id`); the site's `local_id` takes `ID_parent` only when the site is first created by it or found by its location without one (`GHFDBParentImportResource._get_or_create_site`).
- 003's data-model reads `water_temperature` onto `HeatFlow.water_temperature`; the template's column is now `Surface_temperature` and the field `surface_temperature` (004's D22). `date_acquired` is read by `AcquisitionDateWidget`, not `CharWidget`, and `[unspecified]` there reads as no date.
- 003's data-model gives `ParentWidget` a `name` sentinel and the site its `explo_purpose`; the site also takes `total_depth_MD` and `total_depth_TVD` as its `length` and `vertical_depth`, and `ParentWidget` refuses a named row without both coordinates or with one out of range (`project/ghfdb/resources/widgets.py:319-365`). A row whose name is empty makes `ParentWidget.clean` return nothing, and `_get_or_create_site` then saves a new site with no name and no location (`parent.py:184`, `:207-208`).
- 003's BUG-007 and its specification header have `ParentWidget` refuse a site name the spreadsheet holds as a number. Commit 42c33369 reads it as text instead, because refusing numbered sites refused 2,338 rows of the assessment team's own files (`widgets.py:321-328`, `tests/test_ghfdb/test_resources/test_widgets.py::TestNumericCellInputGuards::test_parent_widget_reads_a_numeric_site_name_as_text`).
- 003's BUG-007 has `ConceptWidget` turn an `AttributeError` from `CharWidget.clean` into a message naming the vocabulary. The installed django-import-export's `CharWidget.clean` converts any value to text, so a number reaches `resolve_term` and is refused as a value the vocabulary does not hold, naming the column; the `except AttributeError` branch in `ConceptWidget.clean` (`widgets.py:62-68`) is no longer reached.
- The `probe_type` column is declared on the child resource and read by nothing, so a child's probe type is never stored, and a probe penetration, length or tilt that is not a number is stored as empty rather than refused (`GHFDBChildImportResource._create_probe_metadata`, `child.py:405-431`).
- `_build_interval`, `_build_gradient` and `_build_conductivity` create new records on every import of a row, as 004's D26 records for the interval; the earlier ones are left behind (https://github.com/ihfc-iugg/ghfdb-portal/issues/246).
- 003's data-model and R01 have the parent resource keep the first row per `ID_parent` or coordinate pair. It still does, without comparing the rows it drops, although 004's specification lists two rows disagreeing about one site as a fault (https://github.com/ihfc-iugg/ghfdb-portal/issues/244). The rows are removed before the library numbers them, so a fault the parent pass finds after a repeated row is reported against the wrong row.
- A correction cell that names a status outside its type's collection, or matches nothing at all, is stored with no status rather than refused (`GHFDBChildImportResource._parse_correction_status`, `child.py:376-403`), as `docs/guides/importing-data.md` describes.

### What refuses a file

- 003's R03 gives an error format of `"{RelatedModel}.{field}: {message}"`. `RelatedModelWidget` now prefixes only the model (`"HeatFlowSite: Column 'environment': …"`), and the report removes it (005's D25).
- 004's D15 names `validate_instance()` overrides on each resource; they are one shared class, `ExcludeFieldsSetAfterValidation` in `project/ghfdb/resources/validation.py`.
- Neither the import nor the report has a test for a file that has a recognised header and no data rows, or for a header whose columns are in another order.

### The portal's vocabularies decide

- 003's R07 and data-model put `normalize_vocab_token` and the case-insensitive label lookup in the widgets. Both now live in `heat_flow.vocabularies` (`normalize_vocab_token`, `resolve_term`, `resolve_terms`, FS-001), which also match identifiers, hidden labels and alternative labels and strip the spaces around brackets.

### Importing the same file again

- 003's R05, BUG-003 and specification header key a child without `ID` on `lat_NS`, `long_EW`, `q_top`, `q_bottom` and `publication_reference`. Since 004's D18 the key is `lat:lon:reference:row` (`GHFDBChildImportResource._child_natural_key`, ADR 0014), stored as the child's name and looked up by it.
- 003's BUG-003 removes `ID` and `ID_parent` from `import_id_fields`. They are back (`("ID_parent",)` and `("ghfdb_id",)`), and each resource adds the missing column, empty, in `before_import` so the library's header check passes (`parent.py:108-109`, `child.py:237-239`); rows without a value are matched in `get_or_init_instance` instead.
- 003's BUG-005 recommends removing `before_import_row` from both resources. The parent resource has none; the child resource has one again, recording the row's position for its natural key (004's D18).
- The site, the parent value and the child are each looked up across every dataset, so an import into one dataset can update records another holds (https://github.com/ihfc-iugg/ghfdb-portal/issues/243).

### Checking a file and reporting what is wrong

- `RowFailure.row_number` is the library's row number, counting data rows from 1 after the reader has skipped the header rows. With the official layout, row 1 is the spreadsheet's row 9.

### The import in the administration interface

- 003's BUG-002 names the page `/admin/ghfdb/ghfdb/import/`. The import pages are now on the two proxies, `admin:ghfdb_ghfdbchild_import` and `admin:ghfdb_ghfdbparent_import`, each offering one resource rather than a choice, and each granted only to staff holding the proxy's add permission (`has_import_permission`, `project/ghfdb/admin.py:181-191`, `:328-338`), not to any staff user.
- 003's BUG-006 recommends a `get_user_visible_fields` override on the parent resource. It has none: its fields are declared in `PARENT_COLUMNS` order (`parent.py:243-262`), which `tests/test_ghfdb/test_resources/test_parent.py::TestGHFDBParentColumnOrderRegression` checks. The child override compares names in lower case on both sides, as the BUG-010 line's fourth item asks (`child.py:257-264`).
- The preview and the confirmation page whose column order and identifiers 003's BUG-005 and BUG-006 fix are not reached today, because the first step refuses for want of a dataset (above).
