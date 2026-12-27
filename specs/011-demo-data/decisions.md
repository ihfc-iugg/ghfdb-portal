# FS-011 decisions

Built from:

- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/008-demo-data/decisions.md (every section: the opening line, "The FairDM pins move with this feature", "Generated, not sampled", "Size is counted in datasets", and D1 to D12)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/008-demo-data/spec.md (Clarifications, session 2026-10-19, every question)

Each section below keeps its own numbers. D-, FR-, SC- and US-numbers belong to old specification 008 (demo data, now FS-011), named in each section's "From" line; T-numbers are tasks of that specification's task list, which was not carried over (the repository's history at the commit linked above holds it). Research R-numbers are the sections of [research.md](research.md). Where a section says "this feature", "this pull request" or "the spec", it means old specification 008 and the pull request that built it. Class names and file paths describe the code when the decision was taken; the closing section, [Where the code differs](#where-the-code-differs), says what the code does now.

## About these decisions

From 008.

Rationale too long to inline in the spec, and ambiguities resolved without asking.

## Generated data, and how much of it

From 008 (its decisions.md and the clarifications in its spec.md).

### Clarifications (008, session 2026-10-19)

- Q: Generated data or a sample of the published release? → A: Generated. The portal no longer
  loads releases (ADR-0010), generated data can be produced at any size, and nothing needs to carry
  the release's licence or attribution.
- Q: What does the size count? → A: Datasets, because one publication is one dataset and that is
  the unit a person browses. Every other count follows from it.
- Q: How large must the largest size be? → A: About 10,000 children in one run. A developer who
  needs more runs the command several times, and each run adds to the last. No run time is set.

### Generated, not sampled

A sample of the published release would look more real, but it would bring the release's licence
and attribution with it. Its size would be capped at the release's size, and loading release rows
is the direction ADR-0010 closed. Generated data has none of those costs. FR-005 asks for
distributions that resemble the published database, which keeps it realistic.

### Size is counted in datasets

Sites, intervals and children vary too much per publication to make a good unit. A dataset is what
a person browses and what the assessment workflow acts on, so it is the number a developer can
reason about.

### D2. The smallest size is four datasets

**Decision:** `--size` accepts 4 to 200.

**Why:** FR-013 asks for every assessment state in demo data, and there are four. A smaller run could
not hold them all. 200 datasets of 50 children is the 10,000 the maintainer set as the target for one run.

**ADR:** none — a bound on one command's option, documented with the command.

## Where the code lives, and what stays FairDM's

From 008 (its decisions.md and the clarifications in its spec.md).

### Clarifications (008, session 2026-10-19)

- Q: Do the generic records belong in FairDM? → A: Not in this feature. It builds on FairDM's
  existing development-account commands and keeps its own generation in the portal. Whether
  FairDM should generate generic projects, datasets and contributors for every portal is a
  separate question.

### D1. The command lives in `review`, the graph generator in `heat_flow`

**Decision:** `project/heat_flow/demo.py` builds the heat flow graph for a dataset, and
`project/review/management/commands/seed_demo_data.py` composes datasets, literature, assessments,
accounts and the graph.

**Why:** `heat_flow` owns the models it generates, and an assessment is the `review` app's. Putting
the command in `heat_flow` would make the core model app import the workflow app. The reverse,
`review` importing `heat_flow`, matches what an assessment is for. `ghfdb` stays out of it.

**ADR:** none — where one command lives; the app boundary it follows is already recorded in CONTEXT.md's standing constraints.

## Accounts

From 008.

### D3. Development accounts follow the `example.com` shape the maintainer's projects share

**Decision:** besides FairDM's `create_dev_accounts`, the command creates `regular.user`,
`staff.user`, `super.user`, `data-assessor.user` and `data-curator.user` at `example.com`, all with
FairDM's shared development password (`DEV_ACCOUNT_PASSWORD`).

**Why:** these are the sign-ins every development server of the maintainer's uses, so nobody has to look them up.
FairDM's `fairdm.org` accounts are kept because the spec names them.

**ADR:** none — local to the development accounts, documented on the demo data page.

### D6. Demo accounts are not caught by the deploy check

**Decision:** documented, not built. The development docs say the demo accounts must be removed
before a copy of the database leaves development.

**Why:** FairDM's deploy check watches its own account lists, and `data-assessor.user` is not in
them. The command refuses to run outside development, so the accounts only reach production through
a copied database.

**ADR:** none — local to this feature.

## Writing the records

From 008.

### D5. "In bulk" covers the plain models

**Decision:** FR-015's "records MUST be written in bulk" is met by bulk-writing corrections, probe
metadata and the concept rows. Sites, intervals, parents, children, gradients and conductivities are
saved one at a time.

**Why:** those six are multi-table models, which Django cannot bulk-insert (research R1). To be
raised with the maintainer before merging.

**ADR:** none — follows from Django's limits, recorded in research R1.

### D7. The generator leaves temperatures and shut-in times that need an offset unit empty

**Decision:** `DemoGraph` sets no `surface_temperature`, `temperature_top` or `temperature_bottom`.
Shut-in time is set on borehole gradients only.

**Why:** a stored gradient holding a temperature in °C makes `full_clean()` raise `ValueError`
("Boolean value of PlainQuantity with offset unit is ambiguous") while Django validates the
gradient's check constraint, so US1 scenario 2 could not be shown. The quality scheme reads none of
these fields.

**Revisit if:** the framework's quantity fields handle offset units in constraint validation.

**ADR:** none — a limit of what this generator fills, local to this feature.

### D8. The conductivity check is fixed in this pull request

**Decision:** `IntervalConductivity.clean()` compares magnitudes in W/mK, so a saved conductivity
passes `full_clean()` and the generator's tests validate conductivities like every other record.

**Why:** `clean()` compared a quantity read back from the database with a plain number and raised
`ValueError` (#283). The maintainer asked for it to be fixed here.

**ADR:** none — a defect fix.

## Assessments, and what the tests show

From 008.

### D4. An exported file is not re-imported in the tests

**Decision:** US1 scenario 2 ("every row passes the checks an import applies") is shown by
`full_clean()` on every multi-table record and by the correction-status check, not by exporting and
re-importing.

**Why:** the published-structure export is not the upload template. It lacks nine columns the import
requires and carries five it rejects, so a round trip cannot run. The instance checks are what the
import applies to each record.

**ADR:** none — a testing choice local to this feature.

### D10. Demo assessments skip the file upload

**Decision:** demo assessments in every state carry no submitted file, and a described assessment's
dataset already holds heat flow records.

**Why:** the code review noted that the real workflow cannot reach those combinations. Demo data is
there to give every page and endpoint something to show, and an assessment's page reads its state,
not its files. Generating upload files would add a spreadsheet writer to the seed for no screen that
needs it.

**Revisit if:** a page or endpoint starts depending on an assessment's submitted files.

**ADR:** none — local to this feature.

## Review findings

From 008.

### D11. Review findings left as they are

- An existing account whose names differ from the demo entry is reused unchanged rather than refused.
  The seed only adds groups to it, and a development database is the developer's own.
- The documented `DemoGraph` example labels records by dataset, so building twice into the same
  dataset repeats labels. The example builds once into a fresh dataset, which is the documented use.
- The demo assessor account is outside FairDM's deploy check, as D6 records.

**ADR:** none — local to this feature.

## FairDM pins and how the work was done

From 008.

### The FairDM pins move with this feature

When this feature was specified, `fairdm`, `fairdm-geo` and `fairdm-discussions` were pinned at
the head of their default branches. `fairdm-docs` was behind (`bead56e` against `847fee1`). The
build moves the `fairdm-docs` pin to the latest commit and re-checks every FairDM pin against its
default branch before it starts. It moves any pin that has fallen behind and confirms the
documentation build afterwards.

### D9. The pin move was made directly

**Decision:** T001, moving the `fairdm-docs` pin, was made directly, without a separate implementation step.

**Why:** a one-line change to `pyproject.toml` and a relock, with no design content.

**ADR:** none — a process note.

### D12. FairDM moves to its latest commit in this pull request

**Decision:** the `fairdm` pin moves from `1c2e0819` to `f69c9cb1`, which landed while this feature
was being built. The assessment list's search is declared on its filterset, as django-mvp 0.29
requires.

**Why:** the feature was asked for together with moving FairDM to its latest version. The migration
is two lines, and the existing search test covers it.

**ADR:** none — a dependency update.

## Where the code differs

Checked against the code on 2026-12-27.

- **FairDM's development accounts** (research R6, D3). FairDM's `create_dev_accounts` now creates its five role accounts at `example.com`, not at `fairdm.org`: `portal.administrator`, `data.curator`, `community.manager`, `portal.developer` and `regular.user` (`fairdm.management.commands.create_dev_accounts`). `regular.user@example.com` is therefore both a FairDM role account and one of the `EXAMPLE_ACCOUNTS` the command adds. The demo Data Curator is not a new address: `DATA_CURATOR_ACCOUNT` in `project/review/management/commands/seed_demo_data.py` is the `data-curator.user@example.com` entry of FairDM's `PROFILE_ACCOUNTS`. Only `DATA_ASSESSOR_ACCOUNT` is the portal's own. `Command._ensure_accounts` creates them, confirms their addresses and adds the two group memberships.
- **Loading the vocabularies** (FR-006, research R6 and "What already exists"). The command no longer checks whether the vocabularies are absent, and does not call FairDM's `preload`. `Command.handle` runs `sync_vocabularies` (django-controlled-vocabularies) and `seed_licenses` on every run, after the production refusal and the size check, so a run also loads a concept missing from a vocabulary that is otherwise present (`test_seed_demo_data.py::TestSeedDemoDataExistingRecords::test_a_run_loads_a_concept_missing_from_the_vocabularies`).
- **Projects** (FR-017). Neither the research nor the decisions describe projects. `Command.handle` groups each run's datasets in fours (`DATASETS_PER_PROJECT`): the first three of each four belong to a new public demo project and the fourth belongs to none. `Command._create_project` gives the project one of three demo organizations as owner (`ORGANIZATIONS`), an abstract that says it is demo data, `options["demo_data"] = True`, and credits the demo Data Assessor as its creator with the project leader role.
- **Page states.** The command has a `--page-states` option, which no section above describes: it calls `DemoGraph.vary_page_states` on the first complete dataset of the run, with the run's first dataset as the unpublished one. The decisions behind it were taken with the record pages and are in FS-003's decisions.md.
- **The deploy check** (D6, D11). As D6 decided, `docs/development/demo-data.md` warns that the demo accounts are for development only and must be removed before a copy of the development database leaves the developer's machine. FairDM's deploy check (`check_dev_accounts_absent` in `fairdm/conf/checks.py`) watches its own development and example account lists, and the example list includes `PROFILE_ACCOUNTS`, so `data-curator.user@example.com` is inside it. `data-assessor.user@example.com` is still outside it, as D6 and D11 record.
- **The conductivity check** (D8). `IntervalConductivity.clean()` in `project/heat_flow/models/child.py` reads the value and its uncertainty as magnitudes in W/mK (`Reading.magnitude`) before comparing them, as D8 decided.
- **Value ranges** (research R3). `DemoGraph._plan_child` also clamps the heat flow target to 15–400 mW/m² and the gradient to 5–300 K/km, which the table does not say. `REGIONS` holds 21 boxes, 8 of them at sea.
- **FairDM pins** (research R11, D12, "The FairDM pins move with this feature"). FairDM now comes from PyPI (`fairdm>=0.9.0,<0.10.0`, locked at 0.9.0). The packages still pinned to commits in `[tool.uv.sources]` are `fairdm-geo` (`93735d13`), `fairdm-discussions` (`643d0af8`) and `fairdm-docs` (`c2babc0f`).
- **Line numbers** (research R2, R7, R8). `Recalculation.deferred()` is at `project/heat_flow/signals.py:138`, and the child import enters it in `project/ghfdb/resources/child.py:225`. The other cited line numbers have moved with later changes; the functions they name are unchanged.
