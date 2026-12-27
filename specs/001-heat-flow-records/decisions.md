# FS-001 decisions

Built from:

- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/001-heat-flow-data-model/decisions.md (every section: the opening, "How the audit ran", D1 to D9 and "Found and routed elsewhere"; D7 is also FS-006's, for the field map)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/001-heat-flow-data-model/spec.md (Clarifications, session 2026-08-20, every question)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/001-heat-flow-data-model/reconciliation.md (every section; its US-6 row is also FS-012's and its US-7 row also FS-006's)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/001-heat-flow-data-model/data-model.md (the parent heat flow's constraints, the note on gradient and conductivity deletion, and "Changes from Current Codebase"; the rest of that file is folded into the spec's Behaviour, and its field coverage matrix is FS-006's)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/004-import-upload-template/decisions.md (D1; also FS-009's)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/004-import-upload-template/spec.md (Clarifications, question 1; also FS-009's)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/009-heat-flow-forms/decisions.md ("A vocabulary term is typed as text, as the published file writes it", also FS-004's, for how a form shows and keeps a term; and "The term reading lives with the vocabularies")

Each section below keeps its own numbers. D-, FR-, SC-, US-, R- and T-numbers belong to the old specification named in the section's "From" line: 001 (the heat flow data model, now FS-001, with its field map in FS-006 and its factories in FS-012), 004 (importing an upload template, now FS-009) and 009 (the heat flow forms, now FS-004). An R-number refers to the research section of the same topic in [research.md](research.md), except in the sections taken from data-model.md, whose R-numbers refer to the research done in April 2026, which the August rewrite replaced. T-numbers name tasks in 001's `tasks.md`, which was not carried over; the repository's history at the commit linked above holds it. Where a section says "this feature", "this specification" or "the specification in this directory", it means the old specification it came from.

## The audit of the data model

From 001 (its decisions.md, then its reconciliation.md).

The specification in this directory was written in April 2026 and rewritten in place on 2026-08-20
after an audit against the code. What follows records what the audit found and how each disagreement
was settled, so that the rewrite can be read against the original rather than replacing it silently.

Git history holds the original text. Nothing here is a substitute for reading it.

### How the audit ran

Every requirement in the original specification was checked against the implementation and sorted
into four groups: still true, drifted, absent, and behaviour the code has that the specification
never mentioned. The task list was then rewritten as though no code existed, and reconciled against
the codebase afterwards, so that what the feature is missing is measured against what it should
have been rather than against what was built.

The original `tasks.md` recorded 67 of 67 tasks complete. That is a claim made by the work that
wrote it and was not treated as evidence of anything.

### Reconciliation

`tasks.md` was written from `spec.md` as though the repository were empty. What follows records what
walking that list against the code proved was already there.

**45 of 87 tasks are satisfied. 42 are open.**

A task counts as satisfied only where both a code citation and a passing test that covers it exist.
Code with no test does not close a task — the task stays open and the remaining work is the test.
The evidence for each satisfied task was recorded while planning, and the implementation
work was planned from it.

The original `tasks.md` recorded 67 of 67 complete. Those ticks were not consulted.

| Story | Satisfied | Open |
|---|---|---|
| US-1 — a complete record stores and reads back | 27 | 11 |
| US-2 — a site is its coordinates | 0 | 8 |
| US-3 — one parent per site | 7 | 3 |
| US-4 — marine instrument metadata | 6 | 1 |
| US-5 — every model served by the framework | 3 | 7 |
| US-6 — test data for every model | 2 | 4 |
| US-7 — a published column reaches its field | 0 | 8 |

### What that says about the feature

The models are genuinely built and genuinely tested. Twenty-seven of US-1's thirty-eight tasks are
satisfied, and the tests behind them are real: they assert on persisted values, reject wrong sample
types, and cover the deletion behaviours. This is not a feature that was claimed and not written.

The gaps are of three kinds, and they cluster rather than scatter.

**Whole stories nothing was ever written for.** US-2 and US-7 are at zero. Site identity was decided
in ADR-0006 after this feature was built and no specification ever carried it, so nothing enforces
it. The documentation was out of scope for the original specification, so the field map drifted
untested and the diagram never rendered.

**Behaviour built and never exercised.** Thirteen tasks describe something the code does, with no
test that would notice if it stopped. The pattern is that the primary path is tested and its
neighbours are not: several determinations sharing one gradient is tested, sharing one conductivity
is not. The child's link to its parent clearing on deletion is tested, the interval's
deletion cascading from its site is not. The correction type and status combinations are validated
and tested, the one-correction-per-type constraint beside them is not.

**Configuration that reads as deliberate and does nothing.** Two tasks are open because what exists
is wrong rather than missing, and this is the finding the audit turned up that nobody was looking
for. The registry configurations declare the commission's authority, its citation, keywords, a
repository link and a description for every model. None of it is read. Every model registers with
`authority=None` and `citation=None`, verified at runtime, because those attributes belong on a
metadata object the registry reads and are declared as bare class attributes instead. The tests
pass because they only ever asked whether a configuration exists and whether its field list is
non-empty — neither question can fail on a configuration that is silently ignored.

### Open tasks by reason

**Never built (25)** — T036, T038–T041, T043–T046, T051, T070, T074, T075, T078, T079, T081,
T082–T089, T090.

**Built, untested (13)** — T001, T005, T017, T018, T022, T023, T026, T029, T037, T054, T059, T069,
T072.

T037 deserves its own note: the migrations exist, and nothing anywhere applies them. The suite runs
with `--nomigrations`, and the one migration test checks only that no model change is unrecorded.
"Migrations apply cleanly to an empty database" has never been true or false in this repository,
because it has never been asked.

**Partially built (2)** — T056, the one-parent-per-site guarantee, holds through the model
and is unproven through the import path. T080, factories, exist for seven of the eight models;
corrections have none.

**Built differently, and ruled wrong (2)** — T068 and T073, the registry metadata described above.

### Two tasks the design review reopened

The reconciliation closed both and was wrong about both, which is what the review exists to catch.

**T001** was closed citing `pyproject.toml:200` and, as its test, a directory rather than a test
node — the only such citation in the recorded evidence. That configuration is the one setting `--nomigrations`,
so the evidence offered for "a test database that applies every migration" is the line that stops it
happening. Reopened, and its remaining work merged into T037.

**T005** was closed on a test asserting five of the fourteen fields FR-001 lists. "Every field is
persisted and reads back" was recorded as proven while eight fields would regress unnoticed.
Reopened, naming them.

Both are the same error: reading the evidence as confirming the task rather than asking what the
task claims and whether the evidence reaches it.

### Things this reconciliation deliberately did not open

The scoring interface on the models is not a task. It is unreachable and superseded by
`heat_flow/quality.py`, and both are a deferred interface belonging to the roadmap's quality items
rather than dead code. See `decisions.md`, D1.

## The scores a record stores

From 001.

### Clarifications (001, session 2026-08-20)

- Q: Does this feature own `heat_flow/quality.py` and the score calculation it contains? → A: No.
  This feature owns the stored score fields. Calculation is deferred and belongs to the roadmap's
  quality items, which are specified separately. The scoring methods on the models are a deferred
  interface, not dead code, and are left as they stand.
- Q: The original specification presented the `quality` field alongside `ghfdb_id` as
  spreadsheet-derived. ADR-0004 makes the portal's computed code authoritative and rejects imported
  codes. Which holds? → A: ADR-0004. The field remains as storage, and its provenance is the
  portal's own computation.

### D1 — Score calculation is not part of this feature

**Original**: the specification deferred the scoring algorithms and kept the stored score fields in
scope.

**Code**: `heat_flow/quality.py` implements the full 2023 scheme — numerical uncertainty and
methodological quality calculators for probe and borehole measurements, perturbation flags, and
assembly of the composite code. Nothing outside that module calls its entry points.
`HeatFlow.get_quality()` returns nothing, and the parent's own accessor delegates to it,
so the composite code is never computed for any record. No test exercises the module.

**Ruled**: the original reading stands. This feature owns the stored fields. Calculation belongs to
the roadmap's quality items and is specified separately.

The scoring methods on the models — the two score accessors on the child, the two
`calculate_score()` methods on the gradient and conductivity, and the accessor on the published
value — are a deferred interface awaiting that work, not dead code. They are left exactly as they
stand and the rewritten specification says nothing about them.

### D4 — The quality field holds a computed code, not an imported one

**Original**: FR-007 and FR-010 introduced `quality` beside `ghfdb_id`, framing both as carried over
from the published spreadsheet.

**Since**: ADR-0004 decided that the portal computes the code from the data it holds, that the
computed value is authoritative, and that a code arriving in a file is rejected rather than stored.

**Ruled**: ADR-0004 governs. The field stays as storage and its provenance is corrected. What fills
it remains out of scope under D1.

### Found and routed elsewhere

- **The composite quality code is never computed for any record.** Covered by D1 and belongs to the
  roadmap's quality items. Recorded here because the roadmap marks that work delivered and awaiting
  verification, and this is what verification will find.

## A site is its coordinates

From 001.

### Clarifications (001, session 2026-08-20)

- Q: ADR-0006 identifies a site by its coordinate pair, and nothing in the model expresses it.
  Document the rule, or enforce it? → A: Enforce it. One site per coordinate pair is a hard
  requirement for the research team and must hold within the application, not only in the import
  path.

### D5 — One site per coordinate pair is enforced, not merely documented

**Original**: the specification says nothing about site identity.

**Since**: ADR-0006 decided that a site is its coordinate pair, one site per pair, with no rounding
or proximity matching.

**Code**: nothing expresses the rule. The import path looks a site up by coordinates before creating
one, but only when the row carries no site identifier — a row that carries one is matched by
identifier alone and can create a second site at an occupied pair.

**Ruled**: enforce it. One site per coordinate pair is a hard requirement for the research team and
has to hold within the application rather than only along one import path.

**How**: the point model already constrains its coordinate pair to be unique, so a pair resolves to
exactly one point record and the rule reduces to the location being unique among sites. Because the
framework declares `location` on the polymorphic sample base, the column lives on the base table and
a model-level database constraint is no more declarable than it was in D2. Enforcement is therefore
application-level, and binds only where a location is set.

### D9 — One task the design review asked to delete is kept

The review found T042, "a coordinate pair resolves to one point record", to be a test of the
framework rather than of this feature: it restates a `unique_together` belonging to another package,
and no requirement here asks for it. That reasoning is right as far as it goes, and it misses why
the task is there.

FR-004 says one site per coordinate pair. The enforcement does not compare coordinates — it requires
`location` to be unique among sites, which is a different statement. The two are equivalent only
because the framework holds exactly one point record per pair. If that ever stops being true, the
rule keeps passing its own tests while quietly ceasing to mean what the requirement says.

So the task is kept, with that as its stated purpose: it is a guard on the assumption the mechanism
rests on, not a test of someone else's schema. Reinstated rather than argued, because the cost is
one short test and the failure it catches is silent.

## One parent per site

From 001 (its decisions.md and spec.md, then its data-model.md).

### Clarifications (001, session 2026-08-20)

- Q: FR-009 of the original specification required a database `UniqueConstraint` for one published
  value per site, which cannot be declared: `Measurement` is polymorphic, so the `sample` column
  lives on the base measurement table rather than on the model. Database guarantee or application
  guarantee? → A: Application guarantee. The requirement is rewritten to demand enforcement in
  `save()` across every write path, tested through the import path, and the constraint is dropped.
  A partial index on the base table would have to hard-code a content type id in an immutable
  predicate and would work only on PostgreSQL, and there is no bulk write path in the project for
  it to catch.

### D2 — One parent per site is guaranteed by the application, not the database

**Original**: FR-009 required a `UniqueConstraint` in the model's `Meta` on the sample column.

**Code**: no such constraint exists. Uniqueness is enforced in `save()`. A test written to prove the
database-level guarantee is skipped, with a note recording why.

**Why it cannot be built as written**: `Measurement` is polymorphic, so the `sample` column lives on
the base measurement table rather than on this model's own table. A constraint declared in the
model's `Meta` therefore references a column that table does not have.

**Considered and rejected**: a partial unique index on the base table, restricted to this model's
records. Its predicate would have to hard-code a content type identifier, which is not stable
across databases and cannot be resolved by subquery inside an index predicate. It would work only
on PostgreSQL, leaving development unprotected. And it would catch nothing today: the project
contains no bulk creation, no bulk-mode importing and no queryset-level updates, so `save()` is on
every write path that exists.

**Ruled**: the requirement is rewritten to demand the application-level guarantee, on every write
path including the import path. The skipped test is replaced by one that proves the guard fires.

### The parent heat flow as planned in April 2026 (data-model.md)

**Constraints**:

- `Meta.constraints`: `UniqueConstraint(fields=["sample"], name="unique_parent_per_site")` — one `ParentHeatFlow` per `HeatFlowSite` globally. The `sample` FK is declared in the fairdm package and cannot be modified with `unique=True` directly; `UniqueConstraint` in `Meta` achieves the same DB-level enforcement.

**save() behaviour**:

- Validates `sample` is instance of `HeatFlowSite` (FR-008a)
- Existing save()-level uniqueness check is retained as an additional application-layer guard alongside the `Meta.constraints` DB constraint

## Intervals and the measurements over them

From 001 (its decisions.md and spec.md, then its data-model.md).

### Clarifications (001, session 2026-08-20)

- Q: The original specification linked an interval to its site through the inherited `sample`
  foreign key, and the code uses an explicit `site` foreign key. Which was intended? → A: The code.
  ADR-0001 records the reasoning, and a test pins the field's name and forbids "parent" and "child"
  in its naming, those words being reserved for the relationship between measurements.

### D3 — An interval links to its site by an explicit foreign key

**Original**: FR-005 linked an interval to its site through the inherited `sample` foreign key.

**Code**: an explicit `site` foreign key, reachable in reverse as the site's intervals.

**Ruled**: the code is right and the specification was stale. ADR-0001 records the reasoning. A test
pins the field's name and forbids "parent" and "child" appearing in its labels, those words being
reserved for the relationship between measurements. The requirement now describes the foreign key
that exists.

### D6 — Deletion behaviour on the gradient and conductivity links is deliberate

**Original**: FR-013 required nullable foreign keys rather than one-to-one relationships, so that
several determinations could share one gradient or conductivity, and said nothing about deletion.

**Code**: both links refuse deletion while a determination references them.

**Ruled**: recorded rather than changed. Refusing the deletion is the correct behaviour for a
measurement another record was computed from, and the specification now states it.

### The model as planned in April 2026 (data-model.md)

#### Cascade/SET_NULL Rules

| When Deleted | Effect on Related |
|-------------|-------------------|
| HeatFlowSite | CASCADE → ParentHeatFlow, HeatFlowInterval |
| HeatFlowInterval | CASCADE → HeatFlow, ThermalGradient, IntervalConductivity, ProbeMetadata |
| ParentHeatFlow | SET_NULL → HeatFlow.parent becomes NULL |
| HeatFlow | CASCADE → HeatFlowCorrection |
| ThermalGradient | CASCADE → HeatFlow.thermal_gradient becomes NULL? |

**Note on ThermalGradient/IntervalConductivity deletion**: With the change from OneToOne to FK, the `on_delete` semantics need clarification. The existing code uses `CASCADE` for the OneToOne field. With FK, `CASCADE` on HeatFlow's gradient/conductivity FK would mean deleting a ThermalGradient cascades to delete all HeatFlow children that reference it — which is likely NOT desired for scientific data. Recommend changing to `SET_NULL` for these FKs. However, the spec says `on_delete=models.CASCADE` on the existing fields; this should be reviewed and updated to `SET_NULL` for safety during implementation.

### Changes from Current Codebase

#### Must Change

1. **HeatFlow.thermal_gradient**: `OneToOneField` → `ForeignKey` (nullable), `on_delete=CASCADE` → consider `SET_NULL`
2. **HeatFlow.thermal_conductivity**: `OneToOneField` → `ForeignKey` (nullable), `on_delete=CASCADE` → consider `SET_NULL`
3. **HeatFlow: Remove old correction flag fields**: `corr_S_flag`, `corr_E_flag`, `corr_TOPO_flag`, `corr_PAL_flag`, `corr_SUR_flag`, `corr_CONV_flag`, `corr_HR_flag`
4. **HeatFlow: Remove duplicate probe fields**: `probe_penetration`, `probe_length`, `probe_tilt` (these belong on ProbeMetadata)
5. **ParentHeatFlow uniqueness**: Add `UniqueConstraint(fields=["sample"], name="unique_parent_per_site")` in `Meta.constraints` (the `sample` FK is declared in the fairdm package and cannot be altered with `unique=True`)
6. **All four Measurement save()**: Add/verify `ValidationError` for incorrect sample type
7. **config.py**: Add `ParentHeatFlowConfig` and `IntervalConductivityConfig` registrations
8. **config.py**: Retain `ThermalGradientConfig` registration (ALL Measurement subclasses must be registered; previous proposal to remove is reversed)
9. **factories.py**: Add `ParentHeatFlowFactory`, `ProbeMetadataFactory`; update `HeatFlowFactory` to remove deleted fields; keep factories minimal (see R10)
10. **HeatFlow**: Remove `IGSN` field; C49 is served by FairDM Sample identifier relationship on `HeatFlowSite` and `HeatFlowInterval`
11. **HeatFlowCorrection.save()**: Add `ValidationError` for invalid status/correction_type combinations (see R4 valid-combinations table)

#### Already Correct (No Change Needed)

1. HeatFlowSite model structure and fields
2. HeatFlowInterval model structure
3. ThermalGradient model fields
4. IntervalConductivity model fields
5. ProbeMetadata model structure
6. HeatFlowCorrection model structure
7. All vocabulary definitions
8. IHFCConfig base class

## Registration

From 001. Raised after the specification had been approved, under its heading "Amended after the specification was approved".

### D8 — Registration is configured where the registry reads, not by supplying classes

Raised by research during planning, after the specification had been agreed. Recorded here rather
than settled quietly, because it changes what US-5 asks for.

**As approved**, the specification required every registered configuration to declare a filter set
class and a table class. That is the wrong requirement, in both directions.

**It asks for too much.** The registry generates a filter set and a table for any configuration
that supplies none, from the configuration's own field list and falling back to the model's default
fields (`fairdm/registry/config.py:435`, `fairdm/registry/factories.py`). Requiring a hand-written
class for every model would replace working generated components with code to maintain, against
constitution principle IX, which asks for configuration over new code.

**It asks for the wrong thing.** `ModelConfiguration` recognises a fixed set of attributes: a field
list, a per-component field list, a per-component class, and a `metadata` dataclass holding the
description, authority, keywords, repository link and citation (`fairdm/registry/config.py:78`,
`:203`, `:111`). Anything else set on a configuration is simply set, never read, and looks
deliberate to the next reader.

Three attributes in this app's configurations are in that position: `filterset_options`, `fieldsets`
and `primary_data_fields`. A fourth, `admin_list_display`, looks just as unfamiliar and is read — it
is the admin component's field list, and removing it would quietly change four changelists, which is
the same class of defect in the other direction. The consequence that matters is the shared base: it exists to give every model the commission's
authority and citation, and it declares both as bare class attributes rather than as the metadata
the registry reads. So every model in the app is registered without the credit the base was written
to supply. The per-model `description` is unaffected — that name the registry does read.
Registration proceeds, and the tests pass because they only ever asserted that a configuration exists and that
its field list is non-empty.

**Ruled**: the requirement becomes that the metadata reaches the registry, that a configuration
declares nothing the registry ignores, and that a component class is supplied only where the
generated one will not serve. The acceptance scenario that would have caught this — comparing
declared attributes against those the registry reads — is now part of the story.

**One correction, made after review.** The first implementation gathered the authority and citation
into the metadata in an `__init__` override, keeping them as separate class attributes alongside it.
That was unnecessary machinery: `metadata` is an ordinary declarative attribute on
`ModelConfiguration`, so declaring a `ModelMetadata` on the base directly does the same job and is
inherited by every subclass. The maintainer caught it as the shape of a framework workaround, and it was worse
than that — it was a workaround for something the framework already supports. Removing it took out
24 lines and, because those four names are no longer declared anywhere, let the test that compares
declared attributes against the recognised set drop its one exemption. Nothing is now exempt.

## The documentation

From 001.

### Clarifications (001, session 2026-08-20)

- Q: Does the documentation requirement include a maintained diagram? → A: Yes. A diagram in
  Mermaid, rendering in the built documentation, superseding the Graphviz sources and generated
  images alongside it.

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

### Found and routed elsewhere

- **A publication figure describes a schema the code does not have.** The manuscript diagram and its
  caption in the data model documentation depict a junction table between parents and their
  children, carrying the contribution flag. ADR-0001 records that design as begun and abandoned. The
  figure is a manuscript artefact rather than a stale copy of the documentation diagram, so it is
  left untouched by this feature and raised separately.

## The import's dataset

From 001. Found while auditing the data model and routed to the import, which FS-009 now specifies.

- **The import attaches every record to an arbitrary dataset.** Both import resources fall back to
  the first `Dataset` row when no dataset is passed, bypassing the default manager deliberately, and
  no caller anywhere passes one — so the fallback is always taken, and it can write into a dataset a
  contributor has kept private. Constitution principle I requires every record to trace to a
  contributor and a submission. Found by the design review's security lens. It belongs to
  FS-009 (importing an upload template), whose resources own dataset resolution, and this specification scopes
  the import path out except as proof of two rules.

## Reading a term from text

From 004, then from 009. 004 settled which list decides whether a term is acceptable; 009 settled how the text is read, for the forms and the importer alike.

### Clarifications (004)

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

From 009.

### A vocabulary term is typed as text, as the published file writes it

Every field backed by a controlled vocabulary is a plain text input until django-controlled-
vocabularies provides the autocomplete these forms will hook into. Nothing here picks, searches or
suggests terms, so nothing has to be undone when that arrives.

How the text maps onto what is stored:

- **Shown:** a stored term is shown by its label, exactly as the export writes it. Several terms
  are their labels joined by `; `, the export's separator.
- **Read:** the text is resolved as the importer resolves a cell, by the same code: each
  semicolon-separated token, brackets and case ignored, matched against the vocabulary's labels and
  then its keys. A token that matches nothing refuses the save with an error against the field,
  naming the token. An empty field stores no term.
- **Round trip:** text the researcher has not changed keeps the stored value as it is, without being
  resolved again. A term the vocabulary no longer offers survives a save that does not touch it
  (FR-007). A changed field is resolved in full.

So a record exported, corrected on its form and exported again gives the same cell for a field
nobody touched, and the cell the importer would have read for a field someone did.

**ADR:** none — an interim input, replaced when the vocabulary autocomplete arrives.

### The term reading lives with the vocabularies

The importer's label-or-key reading of a vocabulary term moves from the `ghfdb` widgets to
`project/heat_flow/vocabularies.py`, and both the importer and the forms call it. `heat_flow` owns
the models and `ghfdb` extracts them (ADR-0001), so the forms cannot import from `ghfdb`.

**ADR:** none — a move inside the existing rule of ADR-0001.

## Where the code differs

Checked against the code at the commit linked above. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### The scores a record stores

- **The portal calculates every score, and the deferred scoring interface is gone** (D1: "Nothing outside that module calls its entry points", "`HeatFlow.get_quality()` returns nothing", the scoring methods "are left exactly as they stand"; the 001 clarification "Calculation is deferred"; "Found and routed elsewhere": "The composite quality code is never computed for any record"). `HeatFlow.refresh_quality`, `ParentHeatFlow.refresh_quality` and `ScoredMeasurement.refresh_score` (`project/heat_flow/models/child.py`, `parent.py`) calculate and store the scores through `project/heat_flow/quality.py`, and the receivers in `project/heat_flow/signals.py`, connected in `HeatFlowSchemaConfig.ready`, call them whenever an input is written. The two score accessors on the child, the two `calculate_score()` methods and the parent's accessor no longer exist, and `test_the_2023_scoring_methods_are_gone` and `test_the_2023_accessor_is_gone` hold them gone. Why: the quality score work that followed (FS-002), and [ADR 0022](../../docs/adr/0022-stored-quality-scores-are-recalculated-when-their-inputs-are-written.md).
- **The quality code is up to fourteen characters, and the stored scores are more than U and M** (D4; the old FR-010 and FR-014: "a `quality` code of up to thirteen characters"). `quality` is a `CharField(max_length=14)` on both `HeatFlow` and `ParentHeatFlow`, not editable, so a trailing `x` on the M-score fits. The child also stores `T_score`, `TC_score` and their missing-information marks, every scored record stores `quality_scheme`, the parent stores the `U_score` and `M_score` it inherits, and `ThermalGradient.score` and `IntervalConductivity.score` are the uncorrected T-score and TC-score, empty when not determined, with `score_missing` beside them. What each means is FS-002's.

### A site is its coordinates

- **The rule is enforced, on the model and on the import** (D5: "Code: nothing expresses the rule", and "a row that carries one is matched by identifier alone and can create a second site at an occupied pair"). `HeatFlowSite._check_location_uniqueness` runs from both `save()` and `clean()` (`project/heat_flow/models/parent.py`), and `GHFDBParentImportResource._get_or_create_site` (`project/ghfdb/resources/parent.py`) looks the row's coordinates up first, whether or not the row carries `ID_parent`. `CONTEXT.md` still says nothing enforces the rule (a documentation change is drafted).
- **A site's location is a point value, not a link to a point record, so the rule compares coordinates** (D5's "How": "the point model already constrains its coordinate pair to be unique, so a pair resolves to exactly one point record"; D9 in full; R1's findings on `Point`, `unique_together` and `on_delete=PROTECT`). FairDM now declares `location` as a `PointField` on `Sample` (`fairdm/core/sample/models.py`), with `location_elevation` and `location_uncertainty` beside it. The check filters on `location__equals`, which compares the coordinates exactly; the plain `location=` lookup compares bounding boxes held in single precision and cannot tell the fifth decimal place apart at a longitude of 150. `HeatFlowSite.point_at` builds the point a site at given coordinates is stored as. D9's guard test has no subject left and does not exist; `test_coordinates_differing_in_the_fifth_decimal_find_no_site` and `test_coordinates_read_twice_from_text_find_the_same_site` guard the exact comparison instead. Why: the FairDM upgrade (`project/heat_flow/migrations/0006_fairdm_0_3.py`).

### One parent per site

- **No database constraint, as D2 ruled** (data-model.md: "`Meta.constraints`: `UniqueConstraint(fields=["sample"], name="unique_parent_per_site")`"). `ParentHeatFlow` declares no constraint; `ParentHeatFlow.save()` refuses a second parent for a site and a sample that is not a `HeatFlowSite`. `test_unique_parent_per_site_app_level` and `test_second_parent_at_the_same_site_is_refused_on_import` prove it on the model and on the import.

### Intervals and the measurements over them

- **The interval's `site` may be empty** (D3: "an explicit `site` foreign key"). `HeatFlowInterval.site` is declared `null=True, blank=True` with `on_delete=CASCADE`, so an interval can be saved with no site and then has no location to show. The importer, the forms and the factories always set it.
- **The depth rule is checked when an interval is validated, not on every save** (the old FR-009 and edge case: "validation rejects it"). `HeatFlowInterval.clean` refuses a bottom that is not below the top. The check constraint fairdm-geo's `VerticalDepthInterval` declares is not inherited, because `HeatFlowInterval.Meta` does not subclass the parent's `Meta`, and no migration declares one, so a bare `save()` or `objects.create()` stores an inverted interval. Forms, the administration interface and the import call `full_clean()` first.
- **A site or an interval with measurements on it is not deleted on its own** (data-model.md's cascade table: "HeatFlowSite | CASCADE → ParentHeatFlow", "HeatFlowInterval | CASCADE → HeatFlow, ThermalGradient, IntervalConductivity"). FairDM's `Measurement.sample` is `on_delete=RESTRICT` (`fairdm/core/measurement/models.py`), so deleting a site that holds a parent, or an interval that holds a child, gradient or conductivity, is refused unless the measurements are deleted in the same operation, as when their dataset is deleted (FairDM FS-013). An interval still goes with its site, and probe metadata with its interval.
- **Deletion of a gradient or conductivity is refused, not cleared** (data-model.md: "Recommend changing to `SET_NULL` for these FKs"; "Must Change" items 1 and 2: "consider `SET_NULL`"). Both foreign keys on `HeatFlow` are `on_delete=PROTECT`, as D6 records.
- **Field changes since April 2026** (data-model.md, "Changes from Current Codebase" and the old FR-001, FR-014, FR-021). The site's `elevation_datum` is gone: fairdm-geo dropped its vocabulary, a site's elevation is in metres above mean sea level, and `0006_fairdm_0_3.py` removes the column. The child's bottom water temperature is `surface_temperature`, covering marine and continental readings (004 D22, FS-009). `ThermalGradient` gained `temperature_top`, `temperature_bottom` and their uncertainties (004 D23, FS-009). The conductivity's `location` is `conductivity_location` (`0004_rename_conductivity_location.py`). Every item on the "Must Change" list is done: the old flag and probe fields and `IGSN` are gone from `HeatFlow`, both links are foreign keys, the four measurement `save()` methods refuse the wrong sample type, every type is registered, and a correction refuses a status outside its type's collection.
- **The vocabulary fields come from django-controlled-vocabularies** (data-model.md's `ConceptField` and `ConceptManyToManyField`; R1 and R4's `research_vocabs`). Fields are `controlled_vocabularies.fields.ConceptField` and `MultiConceptField`, which store a concept by its address and read the concepts the portal holds as `controlled_vocabularies.models.Record`. The fifteen IHFC vocabularies are declared in `project/heat_flow/vocabularies/__init__.py`, and `0009_rename_ihfc_concept_identifiers.py` and `0010_singular_vocabulary_names.py` moved stored addresses when the IHFC renamed concepts and vocabularies.
- **The parent's table name follows its application** (data-model.md: "`db_table`: "ghfdb_parentheatflow""). The override was dropped in August 2026 and the table is `heat_flow_parentheatflow` ([ADR 0001](../../docs/adr/0001-heat-flow-owns-the-model-ghfdb-extracts-it.md); `test_table_name_follows_the_owning_application`).

### Registration

- **D8 is built as ruled.** `IHFCConfig.metadata` (`project/heat_flow/config.py`) is a `ModelMetadata` carrying the commission's `Authority`, `Citation` and repository link, inherited by every configuration; `filterset_options`, `fieldsets` and `primary_data_fields` are declared nowhere; `admin_list_display` stays on the four configurations R4 named. `test_metadata_carries_authority_and_citation` and `test_no_configuration_declares_an_unread_attribute` hold both rules.
- **Configurations now supply a form and a serializer, and the conductivity has a table** (R4: "`ThermalConductivityTable` is defined at `project/heat_flow/tables.py:143` and referenced by nothing"). Every configuration names a `form_class` (FS-004) and a `serializer_class` (FS-005); `IntervalConductivityTable` replaced the unreferenced class and is the conductivity configuration's `table_class`, adding the site's coordinates. `ParentHeatFlowConfig` supplies no table or filter set and gets generated ones.

### The documentation

- **The diagram renders and the Graphviz sources are gone** (D7: "Mermaid was not previously rendering either"; R5). `docs/conf.py` adds `sphinxcontrib.mermaid` and sets `myst_fence_as_directive = ["mermaid"]`, `pyproject.toml` depends on `sphinxcontrib-mermaid`, and no `.dot` source or generated diagram image is left. `tests/test_docs/test_data_model_diagram.py` covers every model of the `heat_flow`, `ghfdb` and `review` apps, not only this specification's, and checks that relationships name entities the diagram defines; it does not compare each relationship's cardinality with the models.
- **The manuscript figure is still there** ("Found and routed elsewhere": "left untouched by this feature and raised separately"). `docs/data_models/ghfdb-erd-manuscript.svg` and `.pdf`, generated by Graphviz, and `ghfdb-erd-caption.md`, which still names `ParentChildRelation`, remain. https://github.com/ihfc-iugg/ghfdb-portal/issues/147 is open. The conceptual model and `ghfdb-erd.md` no longer name the junction table.
- **The documentation build in CI** (R5: "What remains of #124 is the workflow condition"). https://github.com/ihfc-iugg/ghfdb-portal/issues/124 is still open.

### The import's dataset

- **The import no longer picks a dataset** ("Found and routed elsewhere": "Both import resources fall back to the first `Dataset` row"). `GHFDBParentImportResource.import_data` raises unless the caller passes `fairdm_dataset` ([ADR 0013](../../docs/adr/0013-an-import-is-told-which-dataset-it-writes-to.md), FS-009). https://github.com/ihfc-iugg/ghfdb-portal/issues/174 is still open.

### Reading a term from text

- **The reading lives in a package, and accepts more names than a label or a key** (009: "moves from the `ghfdb` widgets to `project/heat_flow/vocabularies.py`"; "matched against the vocabulary's labels and then its keys"). It is `project/heat_flow/vocabularies/__init__.py`: `normalize_vocab_token`, `lookup`, `resolve_term` and `resolve_terms`. `lookup` also accepts a concept's alternative labels (a spelling the vocabulary has since changed, such as "Boot-strapping method") and hidden labels (the upload template's own spellings). An identifier outranks a label that spells the same, a label outranks a hidden label, and a hidden label outranks an alternative label. Blank text and `unspecified` give no term; in a field taking several terms, `unspecified` names the vocabulary's own concept where it has one. A field may be limited to one collection of its vocabulary (`TEMPERATURE_METHOD_TOP`, `TEMPERATURE_METHOD_BOTTOM`). The `ghfdb` widgets and `ConceptTextField` both call these functions.
- **004 D1 holds.** The importer never opens the template's `controlled vocabulary` sheet (`test_the_import_never_opens_the_controlled_vocabulary_sheet`, FS-009).
