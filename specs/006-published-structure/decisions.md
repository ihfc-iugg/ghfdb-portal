# FS-006 decisions

Built from:

- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/002-ghfdb-proxy/decisions.md (every section: the opening, "How the audit ran" and D1 to D16, both sections numbered D10)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/002-ghfdb-proxy/spec.md (Clarifications, session 2026-08-23, every question)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/002-ghfdb-proxy/reconciliation.md (every section)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/002-ghfdb-proxy/bugs/BUG-001.md, [BUG-002](https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/002-ghfdb-proxy/bugs/BUG-002.md), [BUG-003](https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/002-ghfdb-proxy/bugs/BUG-003.md) and [BUG-004](https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/002-ghfdb-proxy/bugs/BUG-004.md) (each one's description and root cause, and BUG-004's recommended fix; their traceability sections, which list `plan.md` and `tasks.md` items, and their closing steps were not carried)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/001-heat-flow-data-model/decisions.md (D7, for the field map; the diagram half is also FS-001's)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/001-heat-flow-data-model/reconciliation.md (the US-7 row of the table by story and the paragraph on whole stories nothing was written for; every section is FS-001's)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/001-heat-flow-data-model/data-model.md (the valid status per correction type and the GHFDB field coverage matrix)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/003-ghfdb-import-export/spec.md (the header lines "Refined: 2026-04-23" and "Bugfix: 2026-04-23 [BUG-010]", whose fourth item is FS-009's; the overview's third item and its paragraph on staff-only actions and vocabulary normalisation, which FS-009 also carries; the out-of-scope line; user story 3's text, its reason for priority and its independent test)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/003-ghfdb-import-export/data-model.md (the column order constants and the `export.py` module; the rest of that file is FS-009's)

Each section below keeps its own numbers. D-, FR-, SC-, US-, T- and BUG-numbers belong to the old specification named in the section's "From" line: 002 (the published structure read from the model, now FS-006), 001 (the heat flow data model, now FS-001, whose field map is in FS-006) and 003 (the import and export pipeline, now FS-009 for import and FS-006 for export). In the sections taken from 002's bug notes, FR-, SC- and scenario numbers refer to the April 2026 version of 002's specification, which the August rewrite replaced, and the proxy over `HeatFlow` is still called `GHFDB`, its name then. T-numbers name tasks in the old specification's `tasks.md`, which was not carried over; the repository's history at the commit linked above holds it. An R-number refers to the research section of the same topic in [research.md](research.md), except where it names a roadmap item, numbered as `docs/ROADMAP.md` stood when the section was written. Where a section says "this feature", "this specification" or "the specification in this directory", it means the old specification it came from.

## The audit of the published structure

From 002 (its decisions.md, then its reconciliation.md).

The specification in this directory was written in April 2026 and rewritten in place on 2026-08-23
after an audit against the code. What follows records what the audit found and how each disagreement
was settled, so that the rewrite can be read against the original rather than replacing it
silently.

Git history holds the original text. Nothing here is a substitute for reading it.

### How the audit ran

Every requirement in the original specification was checked against the implementation and sorted
into four groups:

- still true
- drifted
- absent
- behaviour the code has that the specification never mentioned

The task list was then rewritten as though no code existed, and reconciled against the codebase
afterwards, so that what the feature is missing is measured against what it should have been
rather than against what was built.

The original `tasks.md` recorded 74 of 74 tasks complete. That is a claim the file makes about
itself, and it was not treated as evidence of anything.

The original specification was amended in place four times for defects and twice for design
changes, each time by striking the superseded text through and appending the replacement to the
same sentence. Several requirements had accumulated three readings in one paragraph. The rewrite
carries the final reading only.

### Reconciliation

`tasks.md` was written as though the repository held no implementation of this feature. What follows
walks that list against the code and records, per task, whether the code already satisfies it.

**A task is closed only where a `file.py:line` citation and a passing test both exist, and the test
genuinely exercises what the task describes.** Code with no test does not close a task — the task
stays open and its remaining work is the test. Neither does a test that asserts something weaker
than the task states. The original `tasks.md` recorded 74 of 74 complete. Not one of those ticks was
consulted.

Baseline the reconciliation was measured against: `poetry run pytest tests/test_ghfdb -q` →
**154 passed, 14 xfailed**, on `002-ghfdb-proxy` @ fd2fe52.

#### The split

Revised after the design review, which challenged every closure. Three of the six survived.

| | Tasks |
|---|---|
| Closed — code cited and a passing test that covers it | **3** |
| Open — built, but the test does not reach the task's claim | **37** |
| Open — never built | **76** |
| **Total** | **116** |

The total moved from 121 because the review collapsed seven tasks that split a single dictionary
literal into one task per block, and added two the audit had missed.

The shape of that split is the finding. Most of this feature's production code exists and works.
What is missing is a test suite that would notice if it stopped working, and one structural change —
the published-column mapping — that nothing in the repository has any form of.

Five open tasks are defects rather than absences. Two were found by writing the list greenfield
rather than by reading the code, and three more by the design review that challenged it:

- **The site changelist exposes an export it was specified not to have.** FR-021 gives the export
  resource to the determination changelist and to nothing else. `GHFDBParentAdmin` inherits
  `ImportExportMixin` (`project/ghfdb/admin.py:512`) and overrides only
  `get_import_resource_classes`, so the framework's default export path is live on it with a
  generated resource. The test that was meant to prove the requirement asserts the import classes
  and stops (`tests/test_ghfdb/test_admin.py:399`), so it passes over the half that is wrong. T109,
  T110 and T119.
- **The site flattening method returns one row per exploration purpose.** `explo_purpose` is a
  many-to-many field on the site, and the parent queryset annotates it with `F()`
  (`project/ghfdb/managers.py:263`), contradicting its own docstring five lines above. Measured: a
  site carrying two exploration purposes comes back as two rows, and chaining the counts onto it does
  not collapse them. Nothing catches it today because the method has no caller, and T115 gives it
  one. T059 now excludes the column and T062 prefetches it instead, which is what R3 already says
  many-valued columns get.
- **Four changelist headings are already wrong, for a reason the plan would have reproduced.** Django
  resolves a `list_display` entry against the model's fields before the admin's attributes, and reads
  `short_description` only when no field matches. So a column named after a model field takes the
  field's `verbose_name`: `expedition` renders as "expedition/platform/ship", `c_comment` as
  "comment", `water_temperature` as "bottom water temperature", and the leading identifier as "ID
  Child". All four measured. The mapping would have inherited the fault, because it binds callables
  under published names. T077 now requires the entries to be named differently from the columns they
  render, and T070, T079 and T099 assert rendered headings rather than entry names.
- **The import route writes without consulting any read-only guarantee.** Both registrations declare
  no add, no change and no delete, and both inherit an import action that `django-import-export`
  grants to any staff user whenever `IMPORT_EXPORT_IMPORT_PERMISSION_CODE` is unset — verified unset
  in this project. T085 and T105 prove read-only by asserting three hooks the import path never
  reaches. T123 covers it.
- **The search test cannot fail.** `test_ghfdb_admin_search_by_name_and_id_parent`
  (`tests/test_ghfdb/test_admin.py:127`) issues two search requests and asserts `status_code == 200`
  on each. A search matching nothing returns 200. Neither assertion can distinguish working search
  from broken search. T082 and T102.

#### Closed

| Task | Code | Test |
|---|---|---|
| T013 — the determination manager hides unpublished rows | `project/ghfdb/managers.py:178` | `tests/test_ghfdb/test_managers.py:215` |
| T044 — the site manager hides unpublished rows | `project/ghfdb/managers.py:278` | `tests/test_ghfdb/test_managers.py:240` |
| T089 — it carries the determination import resource and the export resource | `project/ghfdb/admin.py:231` | `tests/test_ghfdb/test_admin.py:110` |

Both scoping closures are genuine: each builds an unpublished record, proves it exists through the
underlying model's own manager, and asserts it is absent from the proxy's. T089's test covers the
import attachment and the export attachment, which is the whole of what the task claims.

##### Three closures the design review reversed

Reconciliation is the stage most likely to be wrong, and it fails quietly, which is why the review
went looking here at all. It found three, and all three stand.

- **T049 was closed on the wrong model.** It is a parent-flattening task, and both citations were
  child-side: `managers.py:102` is the determination queryset's elevation annotation, and the cited
  test asserts a key on `GHFDBChild.objects.none()`. The same test class is disqualified as
  insufficient for T016 a few rows below, for exactly the reason that should have disqualified it
  here — it checks that a key exists, never that a value resolves on a row.
- **T078 and T098 were closed on a superuser**, while T009 is held open on the grounds that a
  superuser is not the staff user the tasks name. The same evidence cannot be sufficient in one row
  and insufficient in another. A superuser bypasses view-permission checks entirely, so neither test
  can detect a registration unreachable for the audience the specification names. The remaining work
  on each is one line once T009's fixture exists.

#### Open — built, but the test does not reach the task's claim

The production code is cited. The work is the test, and in a few cases a small correction the test
will force.

##### Phase 1 — fixtures

| Task | Built at | What remains |
|---|---|---|
| T002 vocabulary preload | `tests/test_ghfdb/conftest.py:17` | nothing asserts the fixture's contract, and every other test depends on it silently |
| T003 dataset fixture | `tests/test_ghfdb/conftest.py:30` | the same |
| T004 one complete chain | `tests/test_ghfdb/conftest.py:36` | the fixture builds the full graph with both published identifiers set. No test asserts it is complete, so a silently truncated fixture would weaken every test that takes it |
| T009 staff client | pytest-django's `admin_client`, used throughout | a superuser is not the staff user with view permission the task names, so no test proves the changelists are reachable on view permission alone |

##### Phase 2 — determinations

| Task | Built at | What remains |
|---|---|---|
| T011 the proxy adds no table | `project/ghfdb/models.py:57` | `tests/test_ghfdb/test_models.py:11` asserts `Meta.proxy`, and does not assert the table is `HeatFlow`'s or that no local field is declared |
| T012 translated verbose names | `project/ghfdb/models.py:59` | the names are asserted as strings. The lazy wrapper is not |
| T014 scoping survives chaining | `project/ghfdb/managers.py:178` | proven on the manager only. R6 records why that proves less than it looks |
| T015 ordinary operations match the model | `project/ghfdb/managers.py:49` | `test_managers.py:118` covers count, filter and order_by. Slicing is absent, and nothing compares the result against `HeatFlow` restricted to published rows |
| T016 every scalar column resolves | `project/ghfdb/managers.py:89` | the test that asserts the annotation set is `xfail(strict=True)` (`test_managers.py:28`). `test_resources/test_managers.py:22` covers ten annotation keys and passes, against `.none()` — so it checks the keys exist and never that a value resolves on a row |
| T017 the site block reaches each row | `project/ghfdb/managers.py:112` | no test reads the restated parent block off a determination row |
| T018 query count equal at two row counts | `project/ghfdb/managers.py:78` | `test_managers.py:17` bounds the count at one chain. R2 records why a bound at one row cannot fail for the reason it exists |
| T019–T021 absent gradient, conductivity, probe metadata | `project/ghfdb/managers.py:89` | no partial-chain fixture exists, so no test covers a missing relationship at all |
| T022 a missing correction empties only its own column | `project/ghfdb/managers.py:25` | `test_managers.py:82` asserts `hasattr` for all nine flags on a chain that has all nine corrections. It never removes one, and never reads a value |
| T023 annotations carry published names | `project/ghfdb/managers.py:89` | ten of thirty-four keys are pinned. Nothing checks that each name on the collision list is a field the base class actually declares, so the list is an escape hatch rather than a rule |
| T024 every column resolves on the complete row | `project/ghfdb/managers.py:143` | nothing reads the fifteen many-valued columns off an export row |
| T025 export query count equal at two row counts | `project/ghfdb/managers.py:152` | `test_managers.py:106` bounds at sixteen queries on one chain |
| T026 many-valued columns read without further queries | `project/ghfdb/managers.py:152` | the sixteen-query bound covers evaluation, not the zero-query read after it |
| T031, T032 the spine and the scalar annotation set | `project/ghfdb/managers.py:78`, `:89` | both exist. They close when T016, T017 and T018 do. The review collapsed the seven per-block tasks into T032, because they split one dictionary literal into seven pieces of work that would have collided on it |
| T040 the export queryset | `project/ghfdb/managers.py:143` | closes when T024, T025 and T026 do |

T027, T039 and T041 are not in this group. See "never built".

##### Phase 3 — sites

| Task | Built at | What remains |
|---|---|---|
| T049 a non-colliding parent column keeps its published name | `project/ghfdb/managers.py:260` | nothing reads the value off a row. The only parent-side key assertion is also `.none()`-based and sits behind a dead conditional skip (`tests/test_ghfdb/test_resources/test_managers.py:189`) |
| T042 the proxy adds no table | `project/ghfdb/models.py:84` | as T011 |
| T043 translated verbose names | `project/ghfdb/models.py:86` | as T012 |
| T045 scoping survives chaining | `project/ghfdb/managers.py:278` | as T014 |
| T046 every scalar parent column resolves | `project/ghfdb/managers.py:248` | `test_resources/test_managers.py:188` covers six of fourteen keys, against `.none()` |
| T047 query count equal at two row counts | `project/ghfdb/managers.py:243` | no query-count test covers the parent flattening at all |
| T048 the colliding site name is annotated distinctly | `project/ghfdb/managers.py:257` | the annotation is pinned. The restoration of the published name at the surface is not, because that surface does not read the annotation |
| T050 counts are correct across contribution shapes | `project/ghfdb/managers.py:216` | `test_managers.py:160` covers one site with one contributing determination. All-contributing, some, and none are not covered |
| T052 count query equal at two row counts | `project/ghfdb/managers.py:216` | `test_managers.py:145` bounds at three queries on one chain |
| T053 attachment costs no query per site | `project/ghfdb/managers.py:231` | `test_managers.py:177` bounds evaluation and iteration together at three queries on one site. A per-site query would not breach that bound at one site |
| T054 attachment query equal at two row counts | `project/ghfdb/managers.py:231` | as T053 |
| T055 every parent column on the complete row | `project/ghfdb/managers.py:233` | the one many-valued parent column is never read off a row |
| T059, T061, T062 the parent annotation set and its two methods | `project/ghfdb/managers.py:248`, `:216`, `:231` | each exists. They close when the tests above do. T060 folded into T059, and T059 now excludes `explo_purpose` — see the defects above |

##### Phase 4 — the changelists

| Task | Built at | What remains |
|---|---|---|
| T078 the determination changelist renders for a staff user | `project/ghfdb/admin.py:129` | the test takes a superuser, so nothing proves the page is reachable on view permission alone |
| T098 the site changelist renders for a staff user | `project/ghfdb/admin.py:511` | as T078. Its test additionally asserts the heading `quality`, which D2 rules must read `quality_parent`, so the test it was closed on has to change |
| T079 published columns in canonical order | `project/ghfdb/admin.py:147` | `test_admin.py:17` asserts against a literal copy of the list, which is the third copy. The current order also disagrees with `constants.py` on three names and on the order of the last two (D2) |
| T080 four orientation columns and no fifth | `project/ghfdb/admin.py:147` | the leading columns are right. Nothing asserts there is no fifth |
| T081 site values not restated per row | `project/ghfdb/admin.py:147` | true of the code, asserted nowhere |
| T083 the eight filters are offered | `project/ghfdb/admin.py:209` | the tuple is asserted. No filter is applied and no rows are checked |
| T084 each vocabulary filter offers its own terms | `project/ghfdb/admin.py:30,56,80` | environment and exploration method are covered properly (`test_admin.py:220,247`). Exploration purpose asserts the concept set and never that the choice text is the label |
| T085 no route to add, change or delete | `project/ghfdb/admin.py:434` | the three hooks return false and `list_display_links` is `None`. No test asserts any of it |
| T090 the registration | `project/ghfdb/admin.py:129` | closes when T079, T080 and T081 do |
| T092 the changelist queryset | `project/ghfdb/admin.py:413` | `test_admin.py:158` proves it evaluates. Nothing proves an unpublished row is absent from it, or that its query count is constant |
| T093 search fields | `project/ghfdb/admin.py:204` | the search test cannot fail — see the split above |
| T094 the plain filters | `project/ghfdb/admin.py:209` | closes with T083 |
| T096 the three vocabulary filters wired on | `project/ghfdb/admin.py:209` | closes with T084 |
| T097 the resources attached | `project/ghfdb/admin.py:231` | closed as T089 for the positive half. The exclusivity half is T110, which is open and failing |
| T099 parent columns in canonical order | `project/ghfdb/admin.py:521` | `test_admin.py:324` asserts a literal copy, including the heading `quality`, which D2 rules should read `quality_parent` |
| T100 the geography follows the published block | `project/ghfdb/admin.py:536` | the order is right. Nothing asserts it is *after* rather than among |
| T101 the two counts come last | `project/ghfdb/admin.py:541` | position asserted. The rendered values are not |
| T102 parent search | `project/ghfdb/admin.py:544` | no search test exists for this changelist at all |
| T103 the eight filters | `project/ghfdb/admin.py:548` | the tuple is not asserted for this changelist, and no filter is applied |
| T104 each vocabulary filter on this changelist | `project/ghfdb/admin.py:467,489` | environment and exploration method are covered (`test_admin.py:278,299`). Exploration purpose on this changelist is covered by nothing, though the filter class exists (`admin.py:444`) |
| T105 no route to add, change or delete | `project/ghfdb/admin.py:696` | as T085 |
| T111–T113 the registration and its columns | `project/ghfdb/admin.py:511` | close when T099, T100 and T101 do |
| T115 the changelist queryset | `project/ghfdb/admin.py:685` | it does not read the flattening method. R5 records that fifteen display methods walk relationships per column instead |
| T116–T118 search, plain filters, vocabulary filters | `project/ghfdb/admin.py:544–557` | close with T102, T103 and T104 |

#### Open — never built

Seventy-four tasks. Grouped by what is absent rather than listed one by one. The identifiers are
exhaustive.

**The published-column mapping and everything on it — T063 to T077, and the parts of T090, T111 and
T113 that consume it.** There is no `columns.py`, no mapping from published column name to
accessor, and no builder. Both changelists hand-write their column tuples
(`project/ghfdb/admin.py:147,521`) and the determination list is hand-written a second time in its
test (`tests/test_ghfdb/test_admin.py:17`). This is the structural change the rest of the work turns
on: fifteen mapping tasks, and it is what makes T079, T099 and SC-007 provable rather than restated.

**Test fixtures — T001, T005, T006, T007, T008, T010.** The counted fixture every constancy test
needs, the unpublished chain, the four partial chains, the four contribution shapes, and the
constant-query-count helper. The helper is itself a gate and T010 requires it proven against a
deliberately linear callable, not only against a passing one.

**The three columns nothing resolves — T027, T041, T069, T075.** `Ref_IGSN` returns an empty string
from a stub (`project/ghfdb/admin.py:409`), and `publication_reference` and `data_reference` reach
for attributes that do not exist on `HeatFlow` and fall through a `getattr` guard
(`project/ghfdb/admin.py:295,302`). R4 dumps the model's field set: there is no reference
relationship on it. Nothing tests any of the three. The guards are replaced by the explicit
treatment `Ref_IGSN` gets, so a reader cannot mistake a guard for a working accessor, and the two
reference columns are filed against the roadmap item that attaches literature to records.

**Absent-relationship behaviour — T039.** Nothing proves a row survives a missing relationship,
because no fixture produces one.

**The parameterised vocabulary filter — T095.** Six near-identical `SimpleListFilter` subclasses
exist (`project/ghfdb/admin.py:30,56,80,444,467,489`), differing only in the vocabulary and the
lookup path. One class taking both is the task, and six callers is what earns it.

**Read-only proof — T085, T105, and the rendered halves of T091 and T114.** The hooks are written.
No test opens either changelist and looks for an add link or a row that links into a form.

**Scoping proved at the changelist — T086, T106.** R6 records these as the assertions that would
catch an override that stopped going through the scoped manager.

**Query constancy at the changelist — T087, T107.** Neither changelist has ever been measured.

**The framework's admin checks — T088, T108.** Nothing runs them against either registration, which
is the mechanical way FR-020 is discharged for the display, filter and search declarations at once.

**Resource exclusivity — T110, and the corrected T109 and T119.** The site changelist's export path
is live and specified not to be, as recorded in the split above.

**Two tasks the audit missed, added by the review — T122, T123.** D7 rules that
`GHFDBParent.as_dict()` is removed and no task did it. And the import route named above.

**Migrations — T029, T057.** Both proxies are recorded
(`project/ghfdb/migrations/0002_ghfdb.py`, `0003_ghfdbchild_ghfdbparent.py`), and `tests/
test_migrations.py` exists, but nothing asserts that either migration's operations are a proxy
`CreateModel` alone. The task's own defence — that an `AddField` in a proxy migration is the defect
— is unarmed.

**Suite health — T120.** Fourteen tests under `tests/test_ghfdb/` are `xfail(strict=True)` and one
carries a conditional `skip` that can no longer fire
(`tests/test_ghfdb/test_resources/test_managers.py:193`). Thirteen of the fourteen belong to
FS-009, and to FS-006 for the export, and stay, by D5. The fourteenth
(`tests/test_ghfdb/test_managers.py:28`) is this feature's and is resolved by D6. So T120 asserts
the condition for this feature's own modules and names the exclusion, rather than asserting it
across the package.

**Documentation — T121.** No page describes the query surface. `docs/ghfdb_fields.md` is the field
map and does not cover the proxies, their scoping rule or the five queryset methods.

#### What this feature does not build, restated

Confirmed absent and deliberately so: any reference relationship on the determination model, any
field holding sample numbers, any change to `ghfdb_colmeta.json` or the routes serving it, and the
map viewer page. The first is filed, the rest are settled in `decisions.md`.

### D9 — What the design review reversed

The reconciliation was reviewed by an independent reviewer whose instructions were to assume every closure
was wrong. Three of six were.

**T049** was closed on the determination queryset's elevation annotation and its test, for a task
about the site queryset. The test asserts a key on an empty queryset, and the same test class is
rejected as insufficient for a neighbouring task a few rows below in the same file.

**T078 and T098** were closed on tests taking a superuser client, while a third task was held open
on the grounds that a superuser is not the staff user the tasks name.

**Ruled**: all three reopened. The pattern in both is the same and worth naming, because it is the
kind of error a review pass exists to catch: evidence was accepted in one row on grounds that had
already been rejected in another. Consistency within the reconciliation is the check, and it is one
a reader can apply without re-deriving the verdicts.

The review also found three defects the reconciliation had not:

- a many-valued column annotated with `F()` that duplicates rows
- four changelist headings Django never reads, because the entries are named after model fields
- an import route that writes without consulting any of the three read-only hooks the tests assert

Each is recorded in `reconciliation.md` with its measurement, and each has a task.

## The published column names

From 003 (header lines of its spec.md, then its data-model.md), then 002.

**Refined**: 2026-04-23 — `project/ghfdb/constants.py` was updated to add `PARENT_COLUMNS`, `CHILD_COLUMNS`, and `META_FIELDS` as canonical ordered lists representing the GHFDB spreadsheet columns in template order (case-sensitive, matching row 6 of the official IHFC XLSX). `GHFDB_COLUMN_ORDER` is now derived as `PARENT_COLUMNS + CHILD_COLUMNS + META_FIELDS`. These four lists are the single source of truth for the GHFDB flat spreadsheet column structure; all import/export resources and queryset annotations MUST align to them. The stale hardcoded lowercase 62-column tuple (`GHFDB_COLUMN_ORDER: tuple[str, ...]`) that previously existed alongside these lists MUST be removed. See BUG-010 for the remaining implementation requirements.
**Bugfix**: 2026-04-23 — [BUG-010] Four implementation changes MUST be made to align code with the updated canonical constants. (1) Remove the old hardcoded lowercase `GHFDB_COLUMN_ORDER` tuple from `constants.py` — the derived list takes precedence but the tuple creates confusion and must be deleted. (2) Rename all scalar annotation keys in `GHFDBChildQuerySet.as_ghfdb_flat()` to match the canonical names from `PARENT_COLUMNS` and `CHILD_COLUMNS` exactly (including case), e.g. `"name"`, `"lat_NS"`, `"long_EW"`, `"elevation"`, `"environment"`, `"p_comment"`, `"corr_HP_flag"`, `"total_depth_MD"`, `"total_depth_TVD"`, `"explo_method"`, `"ID_parent"`, `"q"`, `"q_uncertainty"` instead of the old prefixed/lowercase variants. (3) Add `as_ghfdb_flat()` to `GHFDBParentQuerySet` (and its matching manager delegate) that annotates all scalar `PARENT_COLUMNS` fields against the `ParentHeatFlow` / `HeatFlowSite` model paths, with annotation keys matching `PARENT_COLUMNS` names exactly. (4) Update `GHFDBChildImportResource.get_user_visible_fields()` column-order lookup so that both the lookup-dict keys AND the field `column_name` values are lowercased before matching — since `GHFDB_COLUMN_ORDER` now contains mixed-case names (e.g. `T_grad_mean`, `lat_NS`, `corr_HP_flag`), the previous one-sided `.lower()` on `column_name` is insufficient. Updated Acceptance Scenario 13.

### The column order constants as planned in April 2026 (data-model.md)

All four lists live in `project/ghfdb/constants.py` and are **canonical**: they define the GHFDB flat spreadsheet column structure IN ORDER, exactly matching the official IHFC XLSX template. All import/export resources and queryset annotations MUST align to these names.

- **`PARENT_COLUMNS`**: Ordered list of parent-level spreadsheet column names (site + aggregated heat flow).
- **`CHILD_COLUMNS`**: Ordered list of child-level (interval) spreadsheet column names.
- **`META_FIELDS`**: Trailing metadata/quality columns appended after child columns.
- **`GHFDB_COLUMN_ORDER`**: Full canonical column sequence = `PARENT_COLUMNS + CHILD_COLUMNS + META_FIELDS`. Column names use the exact case from the official IHFC template (e.g. `lat_NS`, `long_EW`, `corr_HP_flag`, `T_grad_mean`). The old hardcoded 62-column tuple has been replaced by this derived list.
- **`CORRECTION_COL_MAP`**: `{"corr_IS_flag": "IS", "corr_T_flag": "T", ...}` — 9-entry dict mapping correction-flag column names to `HeatFlowCorrection.correction_type` values

### Clarifications (002, session 2026-08-23)

- Q: The changelists carry `tc_pT_fuction`, `Ref_ISGN` and `quality`, while the canonical
  definitions carry `tc_pT_function`, `Ref_IGSN`, `quality_child` and `quality_parent`. Which
  wins? → A: The canonical definitions. ADR-0003 already rules that the portal uses the corrected
  spellings internally and rejects the misspelled forms on input, and the assessment team reading
  these changelists are the people who can get the published template corrected. The tail of the
  child block reorders to match, and the quality columns take their canonical names.

### D2 — The changelists follow the canonical definitions, not the published file's spelling

**Original**: the determination changelist ends `tc_strategy`, `quality`, `Ref_ISGN`.

**Code**: as specified.

**Canonical**: `constants.py` ends the child block `tc_strategy`, `Ref_IGSN`, `quality_child`, and
names the site quality column `quality_parent`.

**Ruled**: the canonical definitions win, on all three columns and on the ordering of the last two.

ADR-0003 already rules that the portal uses `tc_pT_function` and `Ref_IGSN` internally and rejects
files carrying the misspelled headers, on the grounds that rejecting loudly puts the correction in
front of the only people who can make it. Those people are the assessment team, and this changelist
is where they read the database. Showing them the misspelling would be the same silent acceptance
the ADR exists to refuse. And a name that differs between the code and the screen is the drift
ADR-0002 rules out.

## Flattening and query cost

From 002.

### D6 — The flattening contract is tested, and the query-count claim is proven properly

**Original**: SC-001 and SC-002 require a constant query count "regardless of the number of records
returned".

**Code**: the annotation set has no passing test. The one test that asserts it is expected to
fail, because the queryset annotates site elevation under the published name while the test expects
a prefixed one. The query-count tests bound the count against a fixture holding a single record
chain, which cannot distinguish a constant count from a linear one.

**Ruled**: both are defects and both are this feature's work.

On the annotation name: the published name is correct and the test is wrong. ADR-0002 requires
annotations to carry published names, and the neighbouring site annotations are prefixed only
because those names collide with fields the framework's base class declares. Elevation does not
collide, so it takes its published name. FR-011 states the rule so the next reader does not have to
infer it from which names happen to be prefixed.

On the query counts: every constancy claim is measured at two different row counts. A bound
measured once is a bound on one number.

### D7 — Unreachable parent methods

**Original**: silent. The specification requires two parent queryset methods.

**Code**: three exist. The flattening method has no caller and no test. A dictionary accessor on
the proxy model has no caller and no test, and raises on any field that exists only as an
annotation.

**Ruled**: the flattening method is specified and tested. It is the natural counterpart of the
determination one and it is what the site changelist should be reading, rather than walking
relationships per column as it does now.

The dictionary accessor is removed. It is unreferenced, and it does not work.

### D10 — The zero-further-queries task is blocked: the export queryset's missing lithology/stratigraphy prefetches conflict with a pre-existing query-count test

**Original**: T040 (FR-007) names lithology and stratigraphy among the many-valued columns
`for_export()` must chain into its prefetches, alongside method, exploration purpose, the
gradient's methods and corrections, the conductivity's descriptive vocabularies and probe type.
T026 requires every many-valued column readable at zero further queries once the row is evaluated.

**Code**: `for_export()` prefetches 14 M2M paths, matching its own docstring, but two published
`CHILD_COLUMNS` — `geo_lithology` and `geo_stratigraphy`, reached via
`sample__heatflowinterval__lithology` and `...stratigraphy` — are not among them. Both resolve on a
row (T024 passes), but each costs one query per row to read, since neither is prefetched.
`project/ghfdb/admin.py`'s own `get_queryset()` independently prefetches both paths, which is
independent evidence the manager is missing them rather than the columns being intentionally
excluded.

**Tried**: added both prefetches to `for_export()`. `test_many_valued_columns_read_without_further_queries`
(T026) then passed. Running the wider class turned up a break:
`tests/test_ghfdb/test_managers.py::TestGHFDBChildQuerySet::test_for_export_max_queries` — a
pre-existing test, not authored in this story, asserting `django_assert_max_num_queries(16)` —
failed with 17 queries measured. Reverted the two prefetches.

**Ruled**: blocked, not fixed. This story's instructions prohibit modifying a pre-existing test it did
not author. The two tests' requirements are in direct, provable conflict: 16 as a ceiling against
18 as the correct count once FR-007 is satisfied. Resolving that takes a decision about
`test_for_export_max_queries` that only the maintainer or a later pass over the branch can make —
either retire it in favour of the T025 constant-query-count test, which already supersedes its
methodology (a bound proven at two row counts, not asserted once against a literal), or raise its
ceiling to 18. T026 and the lithology/stratigraphy chunk of T040 stay open. The rest of both is
done.

**Revisit if**: `test_for_export_max_queries` is retired or its bound is raised. At that point the
two prefetches (`sample__heatflowinterval__lithology`, `sample__heatflowinterval__stratigraphy`)
are a two-line addition to `for_export()`'s existing `prefetch_related()` call, and
`test_many_valued_columns_read_without_further_queries` (already written, not committed) can be restored.

### D10 — The single-bound export query test is retired, not raised

**Found**: US-1 could not satisfy T026 and the last part of T040. FR-007 requires the export
queryset to prefetch lithology and stratigraphy, and adding them takes its query count from sixteen
to seventeen, which breaks `test_for_export_max_queries` — a test asserting
`django_assert_max_num_queries(16)` against a fixture holding one record chain.

**Ruled**: the old test is removed rather than its bound raised.

Raising it to eighteen would reinstate the same assertion one number further along, and that
assertion is the exact defect R2 names: a bound satisfied at one row is satisfied by a linear query
plan as well as by a constant one, so it cannot fail for the reason it exists. Its replacement,
`TestChildExportQuerySet::test_query_count_is_equal_at_two_row_counts`, asserts strictly more — it
measures at two row counts and compares the counts to each other rather than to a literal, which
also survives a framework change that adds or removes a fixed query.

The two prefetches were the point of the task. Without them the two geological columns cost a query
per row, and the changelist compensated independently by prefetching them itself — one more place
the same knowledge was written twice.

**Revisit if** a caller needs the export queryset's absolute query count bounded rather than its
growth. Nothing does today.

### D11 — The single-bound attachment test is retired too, for D10's reason

**Found**: T062 requires `with_children()` to prefetch the site's exploration purposes, the one
many-valued published parent column. Adding it costs four further queries through the polymorphic
inheritance chain, and breaks `test_parent_with_children_no_extra_queries` — a test bounding the
count at three against a fixture holding one site.

**Ruled**: removed, not raised, exactly as D10 rules for its counterpart on the determination side.

The four extra queries are a fixed cost, not a per-site one, which is precisely the distinction the
old test cannot make and its replacement can. `TestParentChildAttachment::test_query_count_is_equal_at_two_row_counts`
measures at two site counts and compares them to each other, so it fails if the cost is per-site and
passes if it is fixed, whatever the fixed number happens to be.

Both blocks were raised rather than worked around, and that was the right call. Editing the test
instead would have left the same weak assertion in place, one number further along.

**Revisit if** a caller needs the attachment's absolute query count bounded rather than its growth.
Nothing does today.

### D12 — The query-constancy measurement excludes the framework's audit watcher, and the watcher is raised upstream

**Found**: measuring the changelist's query count across a full request does not measure the
changelist. The framework installs a global audit-log watcher (`orbit`) whose cost is **per rendered
row**, so the count grows for a reason this feature does not own and cannot prefetch away.

Measured on this changelist, one warm-up request first:

| Rows | Watcher on | Watcher off |
|---|---|---|
| 2 | 112 | 31 |
| 6 | 124 | 31 |

**Ruled**: the assertion disables the watcher for the duration of the comparison, and says so in the
test. With it off the count does not move between the two row counts, so FR-019 is satisfied by this
feature's own work — the changelist issues a fixed number of queries however many rows it shows.

This is a measurement decision, not a fix. Nothing here changes the behaviour a real user gets, and
scoping an upstream cost out of a test is not the same as working around it. Raised upstream as
FAIR-DM/fairdm#281, with the numbers above: at the default page size that is roughly three hundred
extra queries per page view, on every changelist in every project built on the framework. It matters
here because the assessment team reads the published database through this admin, and the database
is about to grow from a sample to the full release.

**Revisit if** the upstream issue lands. The exclusion comes out of the test the day the cost stops
being per-row.

## Sample numbers and the columns nothing resolves

From 002.

### Clarifications (002, session 2026-08-23)

- Q: `Ref_IGSN` renders empty on every row because the field that held sample numbers was deleted.
  Does the column stay? → A: Yes, empty. The published structure defines it, and a missing column
  confuses a curator comparing against the file more than a blank one does. Whether the portal
  should hold sample numbers at all is settled separately and negatively — see `decisions.md`.

### D3 — The portal holds no sample numbers, and the column stays empty

**Original**: `Ref_ISGN` is required as a changelist column. Nothing says what fills it.

**Code**: it renders an empty string unconditionally, in the changelist and in the export.
`constants.py` carries the note "Recommend removing field." An `IGSN` field existed on the
determination model and was deleted on 2026-04-09, the day before this specification was written.

**Ruled**: no field is restored, and the column stays, empty.

The way this was originally proposed did not hold up. A sample number does not describe a heat flow
determination. A case could be made for one on the site, but that case has not been made or agreed.
And the framework's sample model already stores any number of identifiers, of which a sample number
is one, so a dedicated field in the heat flow application buys nothing. The later revision, a
comma-separated list of the samples used to determine the value, has no meaning in the published
database as a product.

If sample numbers are ever held, it happens at the site level or in the roadmap item that brings in
thermal property data, where actual physical samples are collected and stored. Neither is this
feature.

The column itself is not the same question. The published structure defines it, the export must
carry the published column set exactly, and a curator comparing a changelist against the file is
more confused by a column that is missing than by one that is blank.

## The assessment team's changelists

From 002 (its decisions.md, then its bug notes, BUG-001 to BUG-004).

### Clarifications (002, session 2026-08-23)

- Q: Is the exact left-to-right column order of the changelists a requirement, or was it a
  stand-in for "the flat structure is correct" that the export resource now owns? → A: A
  requirement. The changelists are how data administrators view the database, and they know it as
  the published spreadsheet. A different column order would draw complaints and questions from
  users who know only that file.
- Q: The published file leads each row with the full parent block. The determination changelist
  instead shows four site columns for orientation and then the child block. Which is intended? →
  A: The four-column prefix. Site values that do not vary across a site's determinations are noise
  when repeated per row. The familiarity being protected is the child block's.

### D1 — The changelist column order is a requirement, and it is derived rather than restated

**Original**: the specification named all 54 determination columns and all 21 site columns in
order, twice each — once in an acceptance scenario and once in a functional requirement.

**Code**: `admin.py` restates both lists as `list_display` tuples, and `test_admin.py` restates the
determination list a third time as a literal to assert against.

**Ruled**: the order is a genuine requirement and stays. These changelists are how the assessment
team reads the database, and that team knows it as the published spreadsheet. A different order
would draw complaints from users who know only that file.

But four copies of one list is what let them drift — see D2. The requirement is now expressed as
"the order the canonical column definitions give", and both the changelist and its test read that
module rather than a copy of it. The specification names no column list at all.

### D8 — Site geography columns are portal additions and stay

**Original**: the superseded site column list included country, region, continent and geological
domain. The final reading dropped them, while FR-014 continued to require filters on all four.

**Code**: the site changelist shows all four, after the quality column.

**Ruled**: they stay, after the published block. They are not published columns, and the
specification now says so: the published parent columns come first in published order, then the
geography, then the two counts. A filter the user cannot see the value of is worth less than one
they can.

### D13 — GHFDBChildAdmin.search_fields keeps its own ghfdb_id, not narrowed to the search task's two names

**Found**: T093 asks for `search_fields` on the site name and the site's published identifier, by
paths that exist from the determination — two names. The pre-existing `search_fields` already
carries both, plus a third: the determination's own `ghfdb_id`. A pre-existing test
(`TestGHFDBAdminChangelist::test_ghfdb_admin_changelist_refined_configuration`) asserts
`model_admin.search_fields == EXPECTED_SEARCH_FIELDS`, a three-entry tuple including that third
field, and this story's instructions authorise touching only one assertion in that test — the one
`EXPECTED_LIST_DISPLAY` fed (T079) — not this one.

**Ruled**: `search_fields` is left exactly as it was. T093's requirement is a minimum, not an
exclusive list — the two names it asks for are present and proven by
`TestGHFDBChildAdmin::test_search_matches_site_name_and_published_site_identifier` (T082) — and
removing the third field would have bought nothing this story needs while breaking a test outside
what this story was authorised to edit.

**Revisit if** a future story is explicitly asked to narrow the determination changelist's search to
only the site name and the site's published identifier — that would be the point to also correct
`EXPECTED_SEARCH_FIELDS`.

### D14 — The site changelist's queryset never called `as_ghfdb_flat()`, so every published column rendered blank

**Found**: while implementing T115, before changing `get_queryset()`, a direct check on the
pre-existing queryset (`GHFDBParent.objects.with_child_counts().select_related(...)`) showed
`row.ID_parent`, `row.q` and `row.site_name` all absent. None of T098-T101 caught this: T099-T101
assert rendered *headings*, which come from each callable's `short_description` and are independent
of the queryset, and `ColumnDisplay.scalar()` (the former `.annotation()`/`.field()` were collapsed
into this one builder, since both read with the identical `getattr(obj, accessor, None)`) renders a
missing annotation as an empty cell rather than raising. The changelist returned 200 and showed the
right column order and headings while every published-column cell was blank.

**Ruled**: this is exactly the defect T115 exists to fix, and it is a real functional defect, not
just a missing test — `get_queryset()` now chains `as_ghfdb_flat().with_child_counts().with_children()`
so every annotation the mapping's `SCALAR`-group entries expect is present on the row. Verified
directly (not only through the test suite): `row.ID_parent == 1`, `row.q == "70.00 mW/m²"`,
`row.site_name == "Test Site"` after the change, all missing before it.

**Revisit if** a future column is added to `PublishedColumns.ENTRIES` as a `SCALAR` sourced from an
annotation, without a matching key in `as_ghfdb_flat()`'s `scalar_annotations` — the same
silent-blank failure mode applies, and `getattr(obj, accessor, None)`'s permissiveness is why a
value-level test (not just a heading-level one) is worth adding for a future column. A later change adds that
proof for the columns this story touches. A future column would still need its own.

### D15 — Geography columns read `obj.sample.heatflowsite.<field>`, not `obj.sample.<field>`

**Found**: `ParentHeatFlow.sample` is a forward FK to the polymorphic base `Sample`. Accessed on an
instance fetched without `select_related`, that FK descriptor returns the correctly downcast
`HeatFlowSite` subtype (confirmed: `type(fetched.sample) is HeatFlowSite`), because `Sample`'s default
manager auto-downcasts on `.get()`. But `as_ghfdb_flat()`'s `select_related("sample",
"sample__heatflowsite")` builds `row.sample` as the **base** `Sample` instance from the joined SQL
columns and populates the reverse one-to-one accessor `row.sample.heatflowsite` separately — measured:
`row.sample.country` raises `AttributeError: 'Sample' object has no attribute 'country'`, while
`row.sample.heatflowsite.country` resolves at zero extra queries.

**Ruled**: the four geography display methods (`get_country`, `get_region`, `get_continent`,
`get_domain`) read `obj.sample.heatflowsite.<field>`, matching the pre-existing code's own accessor
path (it was not dead code, despite reading that way on first glance). No defensive `getattr` guard is
added around it — the query already assumes this path resolves (the elevation and environment
annotations traverse the identical `sample__heatflowsite__*` path with an `F()` expression), so a
guard here would be exactly the kind of accessor a reader could mistake for a working one when it
never triggers (R4's concern, applied to a relationship walk rather than a missing field).

**Revisit if** a site is ever legitimately published without a `HeatFlowSite` row under its `sample` —
the domain model does not currently allow this (every `HeatFlowSite.objects.create()` writes both
tables), so this is not a defensive posture worth adopting here on speculation.

### D16 — The leading `ghfdb_id` column keeps its field heading, "ID Child"

**Found**: `reconciliation.md`'s design review lists four changelist headings that render the model
field's `verbose_name` instead of the published name, because Django resolves a `list_display` string
entry against the model's fields before the admin's attributes (the trap this module's docstring
names). Three — `expedition`, `c_comment`, `water_temperature` — are published columns and were fixed
by binding them through `ghfdb/columns.py`'s mapping, which carries the published name as
`short_description` (D2, T077). The fourth, the leading `ghfdb_id` entry in `GHFDBChildAdmin.list_display`,
was never addressed, and closing the branch's defect list without a ruling on it would be the same
silent drop the reconciliation exists to catch.

**Ruled**: left as `"ghfdb_id"`, rendering the field's own `verbose_name`, `"ID Child"`.

`ghfdb_id` is not a published column. `PublishedColumns.ENTRIES` holds no entry for it, and none of
`CHILD_COLUMNS`, `PARENT_COLUMNS` or `GHFDB_COLUMN_ORDER` name it — it is the portal's own row
identifier, prepended to the determination changelist for orientation (T080's four-orientation-column
block), the same role `HeatFlow.ghfdb_id`'s own `verbose_name` already names it for. The trap this
module exists to avoid is a *published* name losing to a field's `verbose_name` — `expedition` reading
as "expedition/platform/ship" is wrong because the published file calls that column `expedition`.
`ghfdb_id` has no published name to lose to anything. The field's `verbose_name`, "ID Child", *is*
the name, chosen by whoever wrote `heat_flow/models/child.py`, and it is accurate. This is the child
record's own identifier, as `ghfdb_id`'s sibling on the parent side, `verbose_name="ID Parent"`,
independently confirms for the analogous column on the site changelist.

**Revisit if** `ghfdb_id` is ever given a published-column counterpart, or a curator reports "ID Child"
as confusing against the published file it sits above — at that point routing it through
`ColumnDisplay` the way the other three orientation columns already are is a two-line change.

### From 002, BUG-001. explo_purpose Admin Filter Shows Unscoped Concept Values

**Type**: Spec gap
**Severity**: Medium
**Feature**: 002-ghfdb-proxy
**Reported**: 2026-04-14
**Status**: Patched
**Patched**: 2026-04-14

#### Description

The `GHFDB` admin changelist includes `explo_purpose` in `list_filter`, but the rendered filter choices are sourced from the generic related `Concept` model and include values outside the accepted vocabulary for `HeatFlowSite.explo_purpose`.

At core, `explo_purpose` is an M2M relation to a generic `Concept` table. Using the default related-field admin filter on this relation surfaces broadly available concept values instead of constraining to the vocabulary accepted by the `explo_purpose` field.

Expected behavior:

- `explo_purpose` filter should show only allowed values for the `ExplorationPurpose` vocabulary accepted by the field.

Actual behavior:

- `explo_purpose` filter shows all values from the related generic concept model.

#### Root Cause Analysis

Primary cause is a specification and test gap around generic-concept M2M list-filter semantics.

- `explo_purpose` is backed by a generic `Concept` relation.
- `list_filter` currently uses the raw relation path in `project/ghfdb/admin.py`, which delegates choice generation to default admin behavior.
- Default behavior does not enforce field vocabulary constraints for generic concept tables.
- The spec and tasks required filter presence but did not require constrained filter option scope, so this regression passed implemented checks.

### From 002, BUG-002. GHFDB Child Admin Displays Parent Columns Instead of Child Columns

**Type**: Spec conflict
**Severity**: High
**Feature**: 002-ghfdb-proxy
**Reported**: 2026-04-17
**Status**: Patched
**Patched**: 2026-04-17

#### Description

The admin changelist for GHFDB child entries is currently showing parent-oriented spreadsheet fields rather than child-oriented fields.

Expected behavior:

- The child admin should prioritize child-related columns.
- The changelist should show the child `local_id` first.
- The changelist should also show the parent identifier and site context fields for orientation only: `ID_parent`, `name`, `lat_NS`, `long_EW`.
- After those informational columns, the child admin should show the child-level fields in this order:
  `qc`, `qc_uncertainty`, `q_method`, `q_top`, `q_bottom`, `probe_penetration`, `publication_reference`, `data_reference`, `relevant_child`, `c_comment`, `corr_IS_flag`, `corr_T_flag`, `corr_S_flag`, `corr_E_flag`, `corr_TOPO_flag`, `corr_PAL_flag`, `corr_SUR_flag`, `corr_CONV_flag`, `corr_HR_flag`, `expedition`, `probe_type`, `probe_length`, `probe_tilt`, `water_temperature`, `geo_lithology`, `geo_stratigraphy`, `T_grad_mean`, `T_grad_uncertainty`, `T_grad_mean_cor`, `T_grad_uncertainty_cor`, `T_method_top`, `T_method_bottom`, `T_shutin_top`, `T_shutin_bottom`, `T_corr_top`, `T_corr_bottom`, `T_number`, `q_date`, `tc_mean`, `tc_uncertainty`, `tc_source`, `tc_location`, `tc_method`, `tc_saturation`, `tc_pT_conditions`, `tc_pT_fuction`, `tc_number`, `tc_strategy`, `Ref_ISGN`.

Actual behavior:

- The current child-side admin is specified and implemented around parent-level columns such as parent `q`, parent uncertainty, site environment, and other parent-oriented summary fields.
- This makes the child changelist unsuitable for inspecting child measurements directly.

#### Root Cause Analysis

This bug originates from a specification conflict introduced during the proxy-model split.

- The feature refinement correctly separated parent and child concerns into `GHFDBParent` and `GHFDBChild`.
- However, the child-admin acceptance criteria and task definitions copied the parent-level column order into the child-admin contract.
- The implementation then followed that incorrect contract, so the wrong behavior was reinforced by tests instead of being caught.
- The result is a child admin that does not support the intended operational workflow of reviewing child-level heat-flow records and their associated child metadata.

### From 002, BUG-003. Child Admin Changelist Crashes on Invalid `prefetch_related()` Path

**Type**: Implementation drift
**Severity**: High
**Feature**: 002-ghfdb-proxy
**Reported**: 2026-04-17
**Status**: Patched
**Patched**: 2026-04-17

#### Description

The `GHFDBChild` admin changelist fails at runtime with:

`Cannot find 'publication_references' on HeatFlow object, 'publication_references' is an invalid parameter to prefetch_related().`

This was introduced during the previous BUG-002 child-admin refactor. The changelist queryset added a `prefetch_related("publication_references")` path that does not exist on `HeatFlow`, causing the admin list view to error instead of rendering.

#### Root Cause Analysis

The BUG-002 implementation expanded child-admin queryset prefetches to support additional child columns, but included a relation name that is not present on `HeatFlow` (`publication_references`). This is an implementation-level mismatch between assumed and actual ORM relations.

Because the optimization path was not validated with a test that forces evaluation of all prefetch lookups in the final changelist queryset, the regression reached runtime.

### From 002, BUG-004. GHFDB Child Admin Filters Are Incorrect — Vocabulary-Unscoped ConceptFields and Broader Admin Class Gaps

**Type**: Spec gap / Untested flow
**Severity**: High
**Feature**: 002-ghfdb-proxy
**Reported**: 2026-04-20
**Status**: Patched
**Patched**: 2026-04-20

#### Description

The GHFDB child admin changelist (`GHFDBChildAdmin`, registered on the `GHFDB` proxy model) now renders the correct column set (BUG-002 resolved), but the **list filters are semantically incorrect** and the admin class has a number of additional defects discovered during a holistic review. The primary issue is that the `environment` and `explo_method` filters are using raw Django `AllValuesFieldListFilter` (or `ChoicesFieldListFilter`) on `ConceptField`-backed CharField paths, rather than vocabulary-scoped custom filters. This is the same class of bug as BUG-001 (which fixed only `explo_purpose`), but BUG-001's fix was incomplete — it did not extend to the other concept-backed fields.

A secondary group of defects identified during full admin review includes: a silent wrong-type fallback in the `_interval()` helper, missing regression tests for filter queryset correctness, potential N+1 risks from column display methods that access `.all()` without prefetch confirmation, and a deep multi-MTI ORM traversal path that is valid but carries production performance risk.

---

#### Bug 1 (Primary): `environment` and `explo_method` list filters are not vocabulary-scoped

##### Actual behaviour

The `GHFDBChildAdmin.list_filter` entries for `environment` and `explo_method` use direct ORM path strings:

```python
"sample__heatflowinterval__sample__heatflowsite__environment",
"sample__heatflowinterval__sample__heatflowsite__explo_method",
```

Both `HeatFlowSite.environment` and `HeatFlowSite.explo_method` are `ConceptField` instances — a `CharField` subclass from `research_vocabs` that stores vocabulary keys as strings (confirmed by `max_length=20` / `max_length=16` in the migration). When Django admin renders list filters for a CharField, it uses `AllValuesFieldListFilter`, which queries all **distinct stored string values** from the database column. Because FR-016 normalises imported vocabulary values to lowercase, the stored keys may be lowercase codes (e.g., `"offshore"`, `"onshore_continental"`, `"borehole"`) rather than human-readable labels. The filter sidebar therefore shows these raw stored keys, not the vocabulary display labels.

This is the same root cause that motivated BUG-001 for `explo_purpose`, yet the BUG-001 fix introduced `ExplorePurposeListFilter` only for the M2M concept field and left the two CharField-backed concept fields (`environment`, `explo_method`) unfixed on both the child and parent admins.

The same issue exists on `GHFDBParentAdmin` for its `"sample__heatflowsite__environment"` and `"sample__heatflowsite__explo_method"` filter entries.

##### Expected behaviour

Per FR-015:
> "For concept-backed admin list filters on **both** admins, filter options MUST be constrained to vocabulary-accepted values for the target field."

`environment` should offer choices labelled by the `GeographicEnvironment` vocabulary. `explo_method` should offer choices labelled by the `ExplorationMethod` vocabulary. Both should display human-readable labels, not raw stored keys.

##### Root Cause

BUG-001 resolution used a custom `SimpleListFilter` to scope `explo_purpose` choices, but this pattern was not applied to the other two concept-backed fields on the `HeatFlowSite` model. FR-015 was read narrowly (only `explo_purpose` was explicitly called out in the requirement text), missing the general intent that ALL vocabulary-backed filter fields require scoped choices.

---

#### Bug 2 (Secondary): `_interval()` helper uses a wrong-type silent fallback

##### Actual behaviour

The `GHFDBChildAdmin._interval()` static method is:

```python
@staticmethod
def _interval(obj):
    sample = getattr(obj, "sample", None)
    if sample is None:
        return None
    return getattr(sample, "heatflowinterval", sample)
```

The fallback `getattr(sample, "heatflowinterval", sample)` returns the raw `Sample` base-model object when the `heatflowinterval` MTI child accessor does not resolve (e.g., `RelatedObjectDoesNotExist`, or a `Sample` record that is not a `HeatFlowInterval`). Callers such as `get_geo_lithology`, `get_geo_stratigraphy`, and `get_probe_type` then receive a `Sample` instance, access `.lithology.all()`, `.stratigraphy.all()`, or `.probe_metadata` on it — all of which will either raise `AttributeError` or silently return `""` due to their own `hasattr`/`getattr` guards. The net effect is that these columns silently return empty values for any record where the MTI accessor fails, with no error surfaced.

##### Expected behaviour

The helper should either return `None` (not the `Sample` fallback) when `heatflowinterval` is not accessible, or re-raise `RelatedObjectDoesNotExist` so callers can handle it explicitly. The current fallback masks data integrity problems.

##### Root Cause

The `getattr(sample, "heatflowinterval", sample)` default was written to be defensive, but the default value `sample` is itself a wrong type — callers expect a `HeatFlowInterval` or `None`, not a `Sample`.

---

#### Bug 3 (Secondary): List filter path traverses two MTI boundaries — not tested for correctness under filtering

##### Actual behaviour

The child admin filter paths such as:

```
sample__heatflowinterval__sample__heatflowsite__country
```

traverse the `Sample → HeatFlowInterval` MTI reverse accessor and then the `HeatFlowInterval.sample → HeatFlowSite` MTI reverse accessor (two MTI hops). While Django ORM supports this pattern and the paths are structurally valid (confirmed by `as_ghfdb_flat()` using the same traversal for `F()` annotations), no test verifies that applying one of these filter paths to the actual admin queryset (i.e., `GHFDB.objects.as_ghfdb_flat().filter(sample__heatflowinterval__sample__heatflowsite__country="DE")`) returns correct results without SQL errors, cross-join amplification, or silent exclusion of records with NULL intermediate rows.

In production with thousands of records, the `AllValuesFieldListFilter` for `country` runs a `SELECT DISTINCT country FROM … JOIN heatflowinterval … JOIN sample … JOIN heatflowsite …` query each page load, which is non-trivial across three JOINs.

##### Expected behaviour

Each list filter, when applied as a queryset `.filter()`, should return exactly the expected child records without cross-join amplification or incorrect exclusions, verified by at least one integration test per filter entry.

##### Root Cause

The existing filter-path tests (T013) only assert that the correct ORM path strings appear in `model_admin.list_filter`; they do not call `.filter(…)` with each path and verify the resulting queryset count or content.

---

#### Bug 4 (Secondary): `explo_purpose` filter in `ExplorePurposeListFilter` may return empty choices in a fresh database

##### Actual behaviour

`ExplorePurposeListFilter.lookups()` calls `Concept.get_for_vocabulary(ExplorationPurpose).order_by("label")`. If the `Concept` table has not been populated (no vocabulary fixtures loaded), this returns zero choices and the filter sidebar shows nothing for `explo_purpose`. The test `test_explo_purpose_filter_choices_are_vocabulary_scoped` asserts `assert lookup_pks, "lookups() must return at least one choice"`, which would fail in a fresh environment. This is a known dependency on vocabulary fixtures that is not documented in the spec or quickstart and not enforced by the fixture setup.

##### Expected behaviour

The `quickstart.md` or test `conftest.py` should document that vocabulary fixtures (or a management command) must be loaded before the `explo_purpose` filter produces any choices, and the test fixture should provide at least one `Concept` record from the `ExplorationPurpose` vocabulary.

---

#### Bug 5 (Secondary): `corr_HP_flag` filter on child admin traverses parent FK — behaviour with `parent=None` records undefined

##### Actual behaviour

The child admin filter `"parent__corr_HP_flag"` filters child `GHFDB`/`HeatFlow` records by the `corr_HP_flag` value on their linked `ParentHeatFlow`. Because `HeatFlow.parent` is nullable (`null=True, blank=True`), child records with `parent=None` are **excluded** by Django's default INNER JOIN behaviour when this filter is applied. No test covers this case.

##### Expected behaviour

Filtering by `parent__corr_HP_flag` should either explicitly handle orphan child records (those without a linked parent) or the spec should document that only children with a linked parent participate in this filter.

---

#### Root Cause Analysis

BUG-001 established the principle that M2M concept-backed filters need vocabulary scoping, but its implementation was scoped narrowly to `explo_purpose` (the only field explicitly mentioned in FR-015 by name). The concept-backed CharField fields `environment` and `explo_method` were left using Django's default AllValues filter, which exposes raw stored vocabulary keys. The test suite does not assert what values appear as filter choices — only that the filter entries are registered — so this gap was not caught during validation.

The `_interval()` fallback is a defensive coding pattern that inadvertently introduces a wrong-type return value, which propagates silently through column display methods.

---

#### Recommended Fix

##### Immediate (required to satisfy FR-014, FR-015, SC-003)

1. **Add vocabulary-scoped custom `SimpleListFilter` classes for `environment` and `explo_method`**:

   ```python
   class EnvironmentListFilter(SimpleListFilter):
       title = _("environment")
       parameter_name = "environment"

       def lookups(self, request, model_admin):
           from heat_flow.vocabularies import GeographicEnvironment
           from research_vocabs.models import Concept
           concepts = Concept.get_for_vocabulary(GeographicEnvironment).order_by("label")
           return [(c.notation or c.label, c.label) for c in concepts]

       def queryset(self, request, queryset):
           if self.value():
               return queryset.filter(
                   sample__heatflowinterval__sample__heatflowsite__environment=self.value()
               )
           return queryset

   class ChildExplorationMethodListFilter(SimpleListFilter):
       title = _("exploration method")
       parameter_name = "explo_method"

       def lookups(self, request, model_admin):
           from heat_flow.vocabularies import ExplorationMethod
           from research_vocabs.models import Concept
           concepts = Concept.get_for_vocabulary(ExplorationMethod).order_by("label")
           return [(c.notation or c.label, c.label) for c in concepts]

       def queryset(self, request, queryset):
           if self.value():
               return queryset.filter(
                   sample__heatflowinterval__sample__heatflowsite__explo_method=self.value()
               )
           return queryset
   ```

   Mirror these for `GHFDBParentAdmin` using the shorter `sample__heatflowsite__*` paths.

2. **Replace raw string entries in `list_filter`** on both child and parent admins with the new custom filter classes.

3. **Fix `_interval()` fallback**:
   ```python
   # Before:
   return getattr(sample, "heatflowinterval", sample)
   # After:
   return getattr(sample, "heatflowinterval", None)
   ```

4. **Update tests** (T013 / T065 equivalents) to:
   - Assert that `environment` and `explo_method` filter classes appear in `list_filter` (not raw strings).
   - Assert that `lookups()` on `EnvironmentListFilter` and `ChildExplorationMethodListFilter` returns vocabulary-scoped choices.

##### Follow-up (recommended, not blocking)

5. Add integration tests that apply each list filter path to `GHFDB.objects.as_ghfdb_flat()` and verify the filtered queryset returns the expected subset of records.
6. Document vocabulary fixture dependency for `explo_purpose`, `environment`, and `explo_method` filters in `quickstart.md`.
7. Consider documenting `parent=None` orphan behaviour for the `corr_HP_flag` filter in spec/comments.

## What was left to other work

From 002.

### Clarifications (002, session 2026-08-23)

- Q: Does the map viewer page belong to this feature? → A: No. Remove it.
- Q: Does this feature bring the column metadata file onto the canonical column names? → A: No.
  That file and the routes that serve it are an open question for the API work, and this feature
  leaves both alone.

### D4 — The map viewer page leaves this specification

**Original**: user story 4, FR-009 and FR-010 specify a portal page embedding the commission's
externally hosted map viewer in an iframe, and a menu item pointing at it.

**Code**: built, at `ghfdb/explore/`, with a menu entry and three tests.

**Ruled**: removed from this specification. It shares an application with the flat interface and
nothing else — no model, no queryset, no column, no test. It was swept in because both landed in
the same week.

The roadmap separates them too: the flat interface is R2, and the embedded viewer is superseded by
R12, which brings the viewer inside the portal to read the portal's own API. The page and its tests
stay exactly as they are, and R12 inherits them.

### D5 — The column metadata file and the routes serving it are out of scope

**Original**: the Assumptions name the column metadata file as authoritative for column
definitions.

**Code**: the file holds 62 entries with lowercase keys. It disagrees with the canonical
definitions on 25 columns by case and omits six outright. A route serves it unauthenticated, and a
second route serves a static copy of the 2024 release file. Neither route is specified anywhere,
neither has a test, and the tests that check the file against the canonical definitions are all
expected to fail.

**Ruled**: this feature touches neither the file nor the routes.

Whether the file needs to exist at all is a question for the API work, and answering it here would
be answering it in the wrong place. The Assumptions are corrected: the canonical definitions in the
constants module are the authority, per ADR-0002, and the metadata file is not.

The consequence is accepted: the schema-coverage tests that compare the two stay expected-to-fail
until that question is answered. They belong to FS-009, not here.

## The field map

From 001 (its decisions.md, its reconciliation.md and its data-model.md).

### D7 — The documentation carries a field map and a diagram, both rendering in the built docs

**Original**: the specification treats documentation as out of scope entirely.

**Ruled**: both are in scope, and the field map is checked by a test.

The field map exists and has no tie to the code. Its own text carries a note asking for an automated
mapping test once import and export were implemented, which they since have been, and the canonical
column definitions it would be checked against already exist in the extraction app.

The diagram is written in Mermaid and supersedes the Graphviz sources beside it. Those sources
cannot be rebuilt — Graphviz is not installed — so the images generated from them are frozen
artefacts of a schema that has since changed. Mermaid was not previously rendering either: no
extension is configured for it, so the existing diagram reaches readers as source text.

### From 001's reconciliation

| Story | Satisfied | Open |
|---|---|---|
| US-7 — a published column reaches its field | 0 | 8 |

**Whole stories nothing was ever written for.** US-2 and US-7 are at zero. Site identity was decided
in ADR-0006 after this feature was built and no specification ever carried it, so nothing enforces
it. The documentation was out of scope for the original specification, so the field map drifted
untested and the diagram never rendered.

### Valid status per correction type, as planned in April 2026 (data-model.md)

**Valid status per correction type** (enforced in `save()`): each type takes the statuses of its own
collection in the IHFC `heat-flow-correction` vocabulary.

| CorrectionType | Collection | Valid StatusChoices |
|----------------|------------|--------------------|
| IS (in-situ / probe) | `in-situ` | considered-p, considered-T, considered-pT, not-considered |
| T (temperature) | `instrumental` | corrected, drift-corrected, tilt-corrected, uncorrected |
| S | `sedimentation` | present-corrected, present-uncorrected, present-insignificant, unrecognized |
| E | `erosion` | present-corrected, present-uncorrected, present-insignificant, unrecognized |
| TOPO | `topography` | present-corrected, present-uncorrected, present-insignificant, unrecognized |
| PAL | `paleoclimate` | present-corrected, present-uncorrected, present-insignificant, unrecognized |
| SUR | `transient-surface-temperature` | present-corrected, present-uncorrected, present-insignificant, unrecognized |
| CONV | `convection` | present-corrected, present-uncorrected, present-insignificant, unrecognized |
| HR | `heat-refraction` | present-corrected, present-uncorrected, present-insignificant, unrecognized |

The empty status stands for the vocabulary's `unspecified` and is valid for every type.

**save() behaviour**: Raises `ValidationError` when `status` is not in the valid set for the given `correction_type`. `HeatFlowCorrection.valid_statuses(correction_type)` reads the type's collection.

### The GHFDB field coverage matrix, as planned in April 2026 (data-model.md)

#### Parent Level (P01–P13)

| GHFDB ID | Field Name | Django Model.field | Status |
|----------|------------|-------------------|--------|
| P01 | Heat Flow Value | ParentHeatFlow.value | ✅ Existing |
| P02 | Heat Flow Uncertainty | ParentHeatFlow.uncertainty | ✅ Existing |
| P03 | Site Name | HeatFlowSite.name | ✅ Inherited from Sample |
| P04 | Latitude | HeatFlowSite.location (PointField) | ✅ Inherited from Sample |
| P05 | Longitude | HeatFlowSite.location (PointField) | ✅ Inherited from Sample |
| P06 | Elevation | HeatFlowSite.elevation | ✅ Existing |
| P07 | Geographic Environment | HeatFlowSite.environment | ✅ Existing |
| P08 | General Comments | ParentHeatFlow.comment | ✅ Existing |
| P09 | HP Correction Flag | ParentHeatFlow.corr_HP_flag | ✅ Existing |
| P10 | Total Measured Depth | HeatFlowSite.length (via GenericHole) | ✅ Inherited |
| P11 | Total True Vertical Depth | HeatFlowSite.vertical_depth (via GeoDepthInterval) | ✅ Inherited |
| P12 | Exploration Method | HeatFlowSite.explo_method | ✅ Existing |
| P13 | Exploration Purpose | HeatFlowSite.explo_purpose | ✅ Existing |

#### Child Level (C01–C49)

| GHFDB ID | Field Name | Django Model.field | Status |
|----------|------------|-------------------|--------|
| C01 | Heat Flow Value | HeatFlow.value | ✅ Existing |
| C02 | Heat Flow Uncertainty | HeatFlow.uncertainty | ✅ Existing |
| C03 | Heat Flow Method | HeatFlow.method | ✅ Existing |
| C04 | Interval Top | HeatFlowInterval.top | ✅ Inherited |
| C05 | Interval Bottom | HeatFlowInterval.bottom | ✅ Inherited |
| C06 | Penetration Depth | ProbeMetadata.penetration | ✅ Existing |
| C07 | Primary Publication | *FairDM Dataset.literature* | ✅ Inherited via FairDM |
| C08 | Additional References | *FairDM Dataset.literature* | ✅ Inherited via FairDM |
| C09 | Relevant Child | HeatFlow.is_relevant | ✅ Existing |
| C10 | General Comments | HeatFlow.c_comment | ✅ Existing |
| C11 | Flag In-Situ | HeatFlowCorrection(type=IS) | ✅ Existing |
| C12 | Flag Temperature | HeatFlowCorrection(type=T) | ✅ Existing |
| C13 | Flag Sedimentation | HeatFlowCorrection(type=S) | ✅ Existing |
| C14 | Flag Erosion | HeatFlowCorrection(type=E) | ✅ Existing |
| C15 | Flag Topography | HeatFlowCorrection(type=TOPO) | ✅ Existing |
| C16 | Flag Paleoclimate | HeatFlowCorrection(type=PAL) | ✅ Existing |
| C17 | Flag Bottom Water | HeatFlowCorrection(type=SUR) | ✅ Existing |
| C18 | Flag Convection | HeatFlowCorrection(type=CONV) | ✅ Existing |
| C19 | Flag Heat Refraction | HeatFlowCorrection(type=HR) | ✅ Existing |
| C20 | Expedition | HeatFlow.expedition | ✅ Existing |
| C21 | Probe Type | ProbeMetadata.probe_type | ✅ Existing |
| C22 | Probe Length | ProbeMetadata.length | ✅ Existing |
| C23 | Probe Tilt | ProbeMetadata.tilt | ✅ Existing |
| C24 | Bottom Water Temp | HeatFlow.water_temperature | ✅ Existing |
| C25 | Lithology | HeatFlowInterval.lithology | ✅ Inherited |
| C26 | Stratigraphic Age | HeatFlowInterval.stratigraphy | ✅ Inherited |
| C27 | Thermal Gradient | ThermalGradient.value | ✅ Existing |
| C28 | Gradient Uncertainty | ThermalGradient.uncertainty | ✅ Existing |
| C29 | Corrected Gradient | ThermalGradient.corrected_value | ✅ Existing |
| C30 | Corrected Gradient Unc | ThermalGradient.corrected_uncertainty | ✅ Existing |
| C31 | Temp Method (Top) | ThermalGradient.method_top | ✅ Existing |
| C32 | Temp Method (Bottom) | ThermalGradient.method_bottom | ✅ Existing |
| C33 | Shut-In Time (Top) | ThermalGradient.shutin_top | ✅ Existing |
| C34 | Shut-In Time (Bottom) | ThermalGradient.shutin_bottom | ✅ Existing |
| C35 | Correction Method (Top) | ThermalGradient.correction_top | ✅ Existing |
| C36 | Correction Method (Bot) | ThermalGradient.correction_bottom | ✅ Existing |
| C37 | Num Temperature Records | ThermalGradient.number | ✅ Existing |
| C38 | Date of Acquisition | HeatFlow.date_acquired | ✅ Existing |
| C39 | Mean TC | IntervalConductivity.value | ✅ Existing |
| C40 | TC Uncertainty | IntervalConductivity.uncertainty | ✅ Existing |
| C41 | TC Source | IntervalConductivity.source | ✅ Existing |
| C42 | TC Location | IntervalConductivity.location | ✅ Existing |
| C43 | TC Method | IntervalConductivity.method | ✅ Existing |
| C44 | TC Saturation | IntervalConductivity.saturation | ✅ Existing |
| C45 | TC pT Conditions | IntervalConductivity.pT_conditions | ✅ Existing |
| C46 | TC pT Function | IntervalConductivity.pT_function | ✅ Existing |
| C47 | TC Number | IntervalConductivity.number | ✅ Existing |
| C48 | TC Averaging Strategy | IntervalConductivity.strategy | ✅ Existing |
| C49 | IGSN | HeatFlowSite.identifiers / HeatFlowInterval.identifiers (FairDM Sample) | ✅ Inherited | Note: IGSN identifies the physical sample, not the heat flow measurement; served by FairDM’s generic identifier relationship on both Sample subclasses. `HeatFlow.IGSN` field removed. |

**Coverage**: 62/62 fields mapped (P01–P13 + C01–C49). All fields have corresponding Django model fields, either through direct declaration or inheritance from FairDM/fairdm-geo base classes.

## The export

From 003 (its spec.md, then its data-model.md).

3. **Export resource** (`GHFDBExportResource`) — serialises the normalised database back to the flat GHFDB spreadsheet format using the `GHFDB` proxy model's `for_export()` queryset (from FS-006).

All import/export actions are staff-only via the Django admin. Vocabulary tokens from spreadsheet cells are normalised (square brackets stripped, then lowercased) before matching database concepts (FR-016), ensuring standard GHFDB upload-template values such as `[Onshore (continental)]` are accepted.

**Out of scope**: Scheduled/automated release generation; public/anonymous downloads. These remain deferred to a separate feature.

### User story 3, as written in April 2026 — Export Heat Flow Data to GHFDB Spreadsheet Format

A data manager wants to produce an official GHFDB-compliant spreadsheet (XLSX) from all or a filtered subset of the application's heat-flow data, for submission to the IHFC repository or for sharing with collaborators. The export is triggered from the Django admin site, accessible to staff only.

**Why this priority**: Equal priority to import — the round-trip is only complete when export is working. The existing download view serves a static file; this story replaces it with a dynamically generated GHFDB-structured output.

**Independent Test**: Can be tested by exporting a known dataset from the admin and comparing the resulting spreadsheet columns, headers, and values against the reference GHFDB template.

### The export resource as planned in April 2026 (data-model.md)

**Target model**: `GHFDB` (proxy, via FS-006)
**`get_queryset()`**: Returns `GHFDB.objects.for_export()` (annotations + 14 prefetches)
**`export_order`**: `GHFDB_COLUMN_ORDER` (62 columns, canonical order)

All 62 fields are declared explicitly. Specialised `dehydrate_*` methods:

| Method group | Treatment |
|---|---|
| Pint quantity fields | Return `.magnitude` (plain numeric) or `""` if null |
| M2M fields | Return `"; ".join(c.label for c in obj.<prefetch>.all())` or `""` |
| Correction flag fields | Return annotated status string or `""` |
| Scalar string/numeric fields | Direct attribute access via annotation name |

## Where the code differs

Checked against the code at the commit linked above.

### The audit of the published structure

- Most of what the reconciliation lists as open is now built and tested. The published-column mapping exists (`project/ghfdb/columns.py`, `PublishedColumns` and `ColumnDisplay`), and both changelists read it. The counted fixtures and the two-row-count helper exist (`published_chains`, `constant_query_count` in `tests/test_ghfdb/conftest.py`, the helper itself proven against a linear callable in `tests/test_ghfdb/test_models.py::TestConstantQueryCount`). The six filter classes are one parameterised `VocabularyListFilter` (`project/ghfdb/admin.py`). Read-only, scoping, query constancy and declared paths are asserted on both rendered changelists (`tests/test_ghfdb/test_admin.py::TestGHFDBChildAdmin`, `TestGHFDBParentAdmin`). The site changelist carries no export (`GHFDBParentAdmin.get_export_resource_classes` returns an empty list). The import route is gated on the proxy's add permission (`has_import_permission`, `TestImportPermission`). The suite-health check is `TestSuiteHealth`, and `docs/data_models/published-structure.md` describes the query surface.
- The migrations the reconciliation names (`0002_ghfdb.py`, `0003_ghfdbchild_ghfdbparent.py`) were since squashed: the proxies are recorded in `project/ghfdb/migrations/0003_child_and_parent_proxies.py`, which `tests/test_migrations.py` imports.
- The search test the reconciliation says cannot fail was replaced by tests that search for a name, an identifier and a string that matches nothing (`test_search_matches_site_name_and_published_site_identifier` on both changelists).

### The published column names

- `GHFDB_COLUMN_ORDER` is a list derived from `PARENT_COLUMNS + CHILD_COLUMNS + META_FIELDS` and the lowercase tuple is gone (`tests/test_ghfdb/test_constants.py::TestBUG010CanonicalConstants`). It holds 71 names, not 62: 15 parent columns, 50 child columns and six meta columns, the meta columns now including `ID`, `Reviewer_name`, `Reviewer_comment` and `Review_date`, which the portal accepts without storing.
- The import and export resources do not yet all align with the lists, as the 2026-04-23 line requires: `GHFDBExportResource` declares lowercase field names and no field for several columns (https://github.com/ihfc-iugg/ghfdb-portal/issues/122, the strict expected failures in `tests/test_ghfdb/test_resources/test_export.py` and `tests/test_ghfdb/test_constants.py`).

### Flattening and query cost

- BUG-010's second item is done except where a name collides: `GHFDBChildQuerySet.as_ghfdb_flat()` annotates published names, with `site_name` for `name` and `site_country`, `site_region`, `site_continent` and `site_domain` for the restated geography. Its third item is done: `GHFDBParentQuerySet.as_ghfdb_flat()` and its manager delegate exist.
- D7: the dictionary accessor is gone (`test_no_dictionary_accessor`).
- D10: `for_export()` now prefetches lithology and stratigraphy, sixteen paths in all, and its docstring gives eighteen queries.
- D12: the changelist query-count tests no longer turn off the audit-log watcher themselves. The whole test run switches it off instead: `pyproject.toml` sets `ORBIT_ENABLED=false` in the test environment, and `config/development.py` then disables Orbit before its app is ready. The upstream issue FAIR-DM/fairdm#281 is closed.

### Sample numbers and the columns nothing resolves

- The clarification and D3 no longer describe the code. When the import of the upload template was rebuilt (FS-009), `Ref_IGSN` came to be stored as an IGSN identifier on the child's interval, and `_ref_igsn_annotation()` in `project/ghfdb/managers.py` reads it back: the column is empty only where the interval carries no identifier. The export resource declares the field as `Ref_IGSN`.
- R4's two reference columns are still explicitly empty (`Value("")` in `as_ghfdb_flat()`), although the field map maps `publication_reference` to `Dataset.related_literature` and `data_reference` to `Dataset.reference`.

### The assessment team's changelists

- D13 stands: `GHFDBChildAdmin.search_fields` still holds the child's own `ghfdb_id`. D14 and D15 stand as ruled (`GHFDBParentAdmin.get_queryset`, `geography_display`). D16 stands: `list_display` leads with `"ghfdb_id"`.
- BUG-001 and BUG-004's first bug: the filters now offer the vocabulary's concepts by label and filter on the concept's address (`VocabularyListFilter.lookups` and `queryset`), because a term is stored as its concept's address rather than as a key.
- BUG-002: the child changelist leads with `ghfdb_id`, not `local_id`, and its child block ends `tc_pT_function`, `tc_number`, `tc_strategy`, `Ref_IGSN`, `quality_child`, as D2 ruled.
- BUG-003: no path to `publication_references` remains, and `test_ghfdb_admin_queryset_evaluates_without_invalid_prefetch` evaluates the queryset.
- BUG-004's second bug: `_interval()` no longer exists. Many-valued columns are read by `ColumnDisplay.many_valued`, which renders an empty cell where any step of its path is missing. Its third bug: the filter paths cross one inheritance boundary, then the interval's `site` link (`sample__heatflowinterval__site__country`), and `test_the_eight_filters_are_offered` applies them. Its fourth bug: the test fixtures load the vocabularies (`test_vocabulary_concepts_are_present`). Its fifth bug still holds: filtering the child changelist by `parent__corr_HP_flag` leaves out children with no parent.

### What was left to other work

- D4: the map viewer page is now FS-008's. D5: the column metadata route is FS-007's and the static release download FS-008's (https://github.com/ihfc-iugg/ghfdb-portal/issues/249). The schema-coverage tests are still strict expected failures pointing at https://github.com/ihfc-iugg/ghfdb-portal/issues/122.

### The field map

- `tests/test_docs/test_field_map.py` now checks `docs/ghfdb_fields.md` as D7 required, including the declaring model and the database table.
- The April matrix differs from the code and from the field map: `water_temperature` (C24) reads `HeatFlow.surface_temperature`; `geo_stratigraphy` (C26) is mapped to `HeatFlowInterval.age` in the field map and written there by the import, but the changelists, the API and the export queryset read it from `HeatFlowInterval.stratigraphy` (`PublishedColumns.ENTRIES` and `for_export()`); `Ref_IGSN` (C49) is read from the interval's identifiers, not the site's; `ID_parent`, `quality_parent`, `quality_child` and the meta columns are mapped as well; the lists hold 71 names, not 62.
- The valid statuses per correction type are as the April table gives them, and `docs/ghfdb_fields.md` lists them. An empty status is written `-` in the published rows (`_correction_subqueries()`).

### The export

- The export is not the release format exactly. Its header row does not match `GHFDB_COLUMN_ORDER` and several columns are missing (https://github.com/ihfc-iugg/ghfdb-portal/issues/122), and `geo_lithology` and `geo_stratigraphy` are always written empty (`dehydrate_geo_lithology`, `dehydrate_geo_stratigraphy` in `project/ghfdb/resources/export.py`), though `for_export()` prefetches both.
- The resource reads `GHFDBChild.objects.for_export()`, with sixteen prefetches, not `GHFDB` with fourteen.
- The static download the story was to replace is still there (FS-008).
- Export is open to every staff user, not only those with permission on the proxy: `IMPORT_EXPORT_EXPORT_PERMISSION_CODE` is unset and `GHFDBChildAdmin` does not override `has_export_permission`.
- The edge case on large exports is answered only by a note: the resource's docstring and the field map say about 50,000 rows were tested, and no test in the repository exports that many.
