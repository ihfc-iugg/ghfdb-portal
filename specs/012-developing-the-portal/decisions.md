# FS-012 decisions

Built from:

- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/001-heat-flow-data-model/reconciliation.md (the factory lines only: the opening paragraphs, the table header with its US-6 row, and the "Partially built" paragraph under "Open tasks by reason"; the whole file is in FS-001's decisions.md)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/001-heat-flow-data-model/data-model.md ("Changes from Current Codebase" › "Must Change", item 9 only; the whole section is in FS-001's decisions.md)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/001-heat-flow-data-model/spec.md (Assumptions, the factory one only)

Each section below keeps its own numbers. US-, FR- and SC-numbers belong to old specification 001 (the heat flow data model, now FS-001), named in each section's "From" line; its US-6, test data for every model, is this specification's US-4. T-numbers are tasks of that specification's task list, and "R10" in the data model's item is a section of its research that no longer exists in it; neither was carried over (the repository's history at the commit linked above holds both). File paths describe the code when the text was written; the closing section, [Where the code differs](#where-the-code-differs), says what the code does now.

## Factories when the data model was audited

From 001 (its reconciliation.md, August 2026).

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
| US-6 — test data for every model | 2 | 4 |

**Partially built (2)** — T056, the one-parent-per-site guarantee, holds through the model
and is unproven through the import path. T080, factories, exist for seven of the eight models;
corrections have none.

## Factories as the data model planned them

From 001 (its data-model.md and the assumptions in its spec.md).

9. **factories.py**: Add `ParentHeatFlowFactory`, `ProbeMetadataFactory`; update `HeatFlowFactory` to remove deleted fields; keep factories minimal (see R10)

- Factories use `factory_boy`, one level deep, with multi-model graphs assembled by fixtures rather
  than by chained sub-factories.

## Where the code differs

Checked against the code on 2026-12-27.

- **The vocabulary package** (research R2). `research_vocabs` is no longer used. The portal's vocabulary fields come from django-controlled-vocabularies: the many-valued ones are `MultiConceptField` (`project/heat_flow/models/child.py`), and the site's `environment` and `explo_method` are single-valued `ConceptField`s set through `environment_id` and `explo_method_id` with a concept's address (`project/heat_flow/models/parent.py`). There is no `<field>_vocab` attribute or `Concept.preload()` any more.
- **Where the factories are, and how they fill a term** (research R2). The factories are in `tests/factories.py`, not `project/heat_flow/factories.py`. `random_concept(vocabulary)` draws one concept from `heat_flow.vocabularies.concepts(vocabulary)`; a single-valued field takes its address through `LazyFunction`, and a many-valued field is set after the row exists by `attach_random_concept` in a `post_generation` hook, as R2 decided.
- **Where the concepts come from in a test** (research R2). Concepts are not loaded by an autouse fixture in `tests/test_ghfdb/conftest.py`. The session's `django_db_setup` in `tests/conftest.py` runs `sync_vocabularies` once, outside any test's transaction, so every test in every app finds them; `pytest_runtest_teardown` writes them again after a test that empties the database. `tests/test_heat_flow/test_vocabularies.py::TestConceptPreload` guards against a test loading them itself.
- **FairDM's factory bases** (research R3). `SampleFactory` and `MeasurementFactory` are imported from `fairdm.factories`; the line numbers cited are of an older FairDM. `HeatFlowSiteFactory` does not leave `location` null: it gives every site a coordinate pair of its own from a sequence on a grid, because a site is its coordinates (FS-001).
- **Factories for every model** (reconciliation, T080; data model item 9). Every heat flow model now has a factory, corrections included (`HeatFlowCorrectionFactory`), as do `ParentHeatFlowFactory` and `ProbeMetadataFactory`; `HeatFlowFactory` sets none of the removed fields. `ReviewFactory` builds an assessment. `tests/test_factories.py::TestHeatFlowFactories::test_all_factories_produce_saved_instances` calls all eight heat flow factories.
- **One level deep** (assumption). The factories chain: `HeatFlowCorrectionFactory` makes a child through `HeatFlowFactory`, which makes an interval through `HeatFlowIntervalFactory`, which makes a site through `HeatFlowSiteFactory`. A graph a test needs is still usually assembled from separate factory calls (`TestCompleteFactoryGraph`) or, for the records under test, from direct ORM calls (`tests/README.md`, Conventions).
