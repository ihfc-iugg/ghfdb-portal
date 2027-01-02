# FS-011: Demo data

**Serves**: G8 (The GHFDB structure reachable through the API, alongside the relational model's own endpoints), G10 (The map viewer integrated as part of the portal, reading its API and hosted releases and holding no data of its own)

A fresh development database is empty: nothing appears on the map, the parent table or the dataset lists, and every API route answers with an empty list. Anyone working on the portal, or building something that reads its API, needs records to work against. `python manage.py seed_demo_data` adds demo data: generated datasets shaped like real heat flow data, each with its literature item, contributors, an assessment and a full heat flow record beneath it, scored by the portal itself. The developer sets one number, the count of datasets, and every other count follows from it, up to about 10,000 children in one run; running it again adds more beside what is there. A run holds public and private datasets, assessments in every state, datasets in projects and in none, and the development accounts of every role, so a developer can sign in as each person who uses the portal and see what they see. Everything it makes is marked as demo data, it only ever adds records, and it refuses to run outside development. It is generated, not sampled from a published release, so it carries no release's licence or attribution. What FairDM gives every portal for development, its development accounts and its own fake-record commands, stays FairDM's (FairDM [FS-024](https://github.com/FAIR-DM/fairdm/tree/main/specs/024-developing-and-testing)).

## User stories

### US-1 — A developer fills an empty database with demo data — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a migrated database with no data, **When** the developer runs `seed_demo_data` with no options, **Then** it completes, reports the datasets, projects, sites and children it created, and every heat flow model holds records: sites, depth intervals, parents, children, thermal gradients, interval conductivities, corrections and probe metadata.
2. **Given** demo data was loaded, **When** each dataset is inspected, **Then** it has its own literature item, one or more credited contributors and an assessment of that literature item.
3. **Given** demo data was loaded, **When** every site, interval, parent, child, gradient and conductivity is validated, **Then** each passes the model's full validation, and every correction has a status its correction type allows.
4. **Given** demo data was loaded, **When** each site is inspected, **Then** it has a coordinate pair no other site holds and exactly one parent, and every child belongs to the parent of its own site.
5. **Given** demo data was loaded, **When** the scores of every gradient, conductivity, child and parent are read, **Then** each equals what the portal calculates from that record's own data, under the current scheme revision; no score is generated.
6. **Given** demo data was loaded, **When** each field holding a term is read, **Then** it holds a concept of that field's own vocabulary.
7. **Given** the controlled vocabularies are not loaded, or one concept is missing from them, **When** the command runs, **Then** it loads them first and then proceeds.
8. **Given** the generated values, **When** they are compared with the ranges the GHFDB documents, **Then** each lies within its range, and each child's value is its gradient times its conductivity.
9. **Given** a database already holding records that are not demo data, **When** the command runs, **Then** none of them is changed and nothing is added to them.
10. **Given** the environment is production, **When** the command runs, **Then** it refuses with an error and writes nothing.

### US-2 — A developer chooses how much demo data they get — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** an empty database, **When** the developer runs the command with `--size 4`, **Then** it creates four datasets of twenty sites and fifty children each.
2. **Given** two runs at two sizes, **When** their counts are compared, **Then** doubling the size doubles the count of every model.
3. **Given** the largest size, 200, **When** the command runs, **Then** it creates at least 10,000 children.
4. **Given** a size below 4 or above 200, **When** the command runs, **Then** it refuses with a message naming the accepted range and writes nothing.
5. **Given** demo data is already loaded, **When** the developer runs the command again, **Then** the new datasets and projects are added beside the old, every site still has a coordinate pair of its own, and no published identifier is used twice.

### US-3 — A developer sees the portal in every state, as each person who uses it — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** the smallest run, **When** the assessments are counted by state, **Then** there is one described, one awaiting a decision, one with changes requested and one complete.
2. **Given** demo data is loaded, **When** the datasets are read, **Then** the datasets with a complete assessment are public and published, and the rest are private.
3. **Given** a dataset that is not published, **When** its parents and children are read, **Then** none carries a published identifier; **Given** a published dataset, **Then** they all do.
4. **Given** demo data is loaded, **When** the assessments are read, **Then** each was uploaded by the demo Data Assessor, who is also its reviewer and is credited on its dataset, and the ones complete or with changes requested were decided by the demo Data Curator.
5. **Given** demo data is loaded, **When** the developer signs in as the demo Data Curator, **Then** at least one assessment is waiting for their decision.
6. **Given** demo data is loaded, **When** the developer signs in as the demo Data Assessor, the demo Data Curator, or a regular, staff or super user at `example.com`, **Then** they can sign in, each address is confirmed, the Data Assessor and Data Curator hold their groups, and the staff and super accounts have their flags.
7. **Given** demo data is loaded, **When** an anonymous visitor lists datasets on the site or through the API, **Then** only the public demo datasets appear; **Given** the demo Data Assessor, **Then** they can open its private demo datasets and a visitor cannot.
8. **Given** demo data is loaded, **When** the projects are read, **Then** there are public demo projects, each owned by an organization and credited, each holding demo datasets, and there are demo datasets in no project; an anonymous visitor sees the projects listed.
9. **Given** the command runs again, **When** the accounts are counted, **Then** no account was created twice.

### US-4 — A developer opens every state a heat flow record's page answers for — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a run with `--page-states`, **When** it finishes, **Then** exactly one published dataset was varied so that its first six sites hold: a parent with no children and a child with no gradient, conductivity, corrections or parent; a site with no parent; a parent whose children are all not relevant; a site with more intervals than its page lists, with an interval and children in the unpublished dataset; scores under another scheme revision and a site with no location; and a child not yet scored, with a gradient and the parent in the unpublished dataset.
2. **Given** a record moved to the unpublished dataset, **When** it is read, **Then** it carries no published identifier, and the records left in the published dataset keep theirs.
3. **Given** a run without `--page-states`, **When** it finishes, **Then** nothing is varied: every site has a location and every record is scored under the current revision.
4. **Given** `--page-states` on a database that already holds varied demo data, **When** the command runs again, **Then** it varies another dataset and fails on nothing.

### US-5 — A developer builds a realistic heat flow record in a test — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a dataset and loaded vocabularies, **When** a test calls `DemoGraph(dataset, rng).build(sites=n)` inside `Recalculation.deferred()`, **Then** the dataset holds `n` sites with their parents, children and everything beneath them, children following the cycle one, two, three, four per site, and the last child of a parent with three or more is not relevant.
2. **Given** a counter of published identifiers, **When** the graph is built with it, **Then** every parent and child carries one; **Given** none, **Then** none does.
3. **Given** a graph already built in the same dataset, **When** another is built, **Then** no coordinate pair collides; **Given** a site that finds no free point in ten attempts, **Then** the build raises.
4. **Given** a built dataset of at least six sites, **When** a test calls `vary_page_states(unpublished)`, **Then** the six states of US-4 exist; **Given** fewer than six sites, **Then** it raises `ValueError`; **Given** it runs twice, **Then** it fails on nothing.

## Behaviour

### The command

- `seed_demo_data` (`project/review/management/commands/seed_demo_data.py`, `Command`) first refuses any resolved environment outside FairDM's `NON_PRODUCTION_ENVIRONMENTS` (`Command._refuse_production`), then a `--size` outside `MIN_SIZE` to `MAX_SIZE` (4 to 200, default `DEFAULT_SIZE` 20), each with a `CommandError` before anything is written. It then runs `sync_vocabularies` and `seed_licenses`, FairDM's `create_dev_accounts`, and creates the portal's own accounts.
- Each dataset is written inside its own transaction and inside `Recalculation.deferred()`, so its scores are calculated once, by the portal, when its writes end (FS-002). The run prints one totals line; `--verbosity 2` adds one line per dataset.
- The command only adds. Published identifiers are numbered on from the highest any parent or child already holds (`Command._next_ghfdb_id`), so a second run, or a database that already holds published records, never repeats one.

### What a run creates

- Datasets come in groups of four (`DATASETS_PER_PROJECT`): the first three of each group belong to a new public demo project, owned by one of three demo organizations and credited to the demo Data Assessor as project leader, and the fourth belongs to none (`Command._create_project`).
- Each dataset (`Command._create_dataset`) has a generated literature item with a DataCite test DOI under `10.5072` and a citation key starting `demo-`, related to the dataset as `IsCitedBy`; one to three contributors with addresses at `demo.example`, who cannot sign in, credited as creator, contact person or data collector; the demo Data Assessor credited as data manager and data collector; an assessment (`Review`) of the same literature item; and a heat flow graph of twenty sites.
- The first four datasets of a run take the four assessment states in order: described, awaiting a decision, changes requested, complete. Later ones are complete four times in five and take the other states in turn otherwise (`Command._state_for`). A complete dataset is public and published and its parents and children carry published identifiers; every other dataset is private and unpublished and its records carry none. The demo Data Assessor uploads every assessment and is its reviewer; the demo Data Curator decides the complete and changes-requested ones. No assessment carries a submitted file.

### The heat flow graph

- `DemoGraph` (`project/heat_flow/demo.py`) builds one dataset's records. Each site is placed in one of 21 regional boxes (`REGIONS`), 13 on land, measured by drilling, and 8 at sea, measured by marine probing, at a point drawn to five decimal places; a point another site holds is drawn again, up to `MAX_PLACEMENT_ATTEMPTS`. A site gets the site type, geographic environment and exploration method of its box, an elevation above sea level on land or below it at sea, and an exploration purpose.
- Each site has one parent and one to four children (`CHILDREN_CYCLE`), each on its own interval with its own gradient and conductivity. A child's conductivity is drawn lognormally around 2.5 W/m·K, its heat flow around 65 mW/m² on land and 95 at sea, and its gradient is the heat flow divided by the conductivity, so each child's value is its gradient times its conductivity. From three children up, the last is not relevant, and the parent's value is the mean of its relevant children. Uncertainties are 5 to 25 percent of the value. A borehole interval starts within 1,500 m and is 50 to 1,500 m thick; a probe interval runs from the surface to 2 to 10 m.
- Every field holding a term gets one concept of its own vocabulary. A probed child always has a temperature correction, and other corrections take a status their type allows. A marine interval has probe metadata. Temperatures are left empty, and shut-in time is set on borehole gradients only.
- Sites, intervals, parents, children, gradients and conductivities are saved one at a time, because Django cannot bulk-insert a multi-table model; corrections, probe metadata and the term rows are written in bulk when the build ends. Every record is named `DEMO-<dataset key>-<n>`, and a site's local identifier is its name.

### Page states

- With `--page-states`, the first published dataset of the run is varied by `DemoGraph.vary_page_states`, with the run's first dataset, which is only described and private, receiving the records that must be hidden beside published ones. Which states a record's page answers for, and why this is the way they are made, belong to the record pages (FS-003).

### Marks and safety

- Every demo dataset and project holds `options["demo_data"] = True`, and every record below a demo dataset belongs to it, so that one mark finds all of it. Demo literature uses the `10.5072` test prefix, which no real publication can have.
- The demo accounts (`DEMO_ACCOUNTS`) are FairDM's `EXAMPLE_ACCOUNTS` (`regular.user`, `staff.user`, `super.user` at `example.com`), `data-assessor.user@example.com` in the `Data Assessor` group and `data-curator.user@example.com` in the `Data Curator` group, all with FairDM's shared development password. An existing account with the same address is reused and only gains its group. FairDM's deploy check watches FairDM's own development and example accounts, which include the demo Data Curator's address but not the demo Data Assessor's; the command refuses to run outside development, so either account would reach production only through a copied development database.
- `docs/development/demo-data.md` is the developer's guide to the command.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **Generated, not sampled** from a published release: any size, no licence or attribution to carry, and the release import was retired (ADR 0010).
- **The size counts datasets**, the unit a person browses and an assessment acts on; 4 is the least that holds every state, and 200 gives 10,000 children.
- **The command lives in `review`, the graph in `heat_flow`**, so the core model app never imports the workflow app.
- **Multi-table records are saved one at a time**, the way the import saves them; only the plain models are written in bulk.
- **Scores are calculated by the portal** inside the deferred recalculation, never generated.
- **One mark identifies demo data**: the dataset's `options`, with test DOIs and a reserved mail domain besides.
- **Accounts follow the `example.com` shape** FairDM uses, so nobody has to look them up.
- **Assessments carry no submitted file**: no page needs one.
- **The tests show validity by validating each record**, not by exporting and re-importing, because the published export is not the upload template.

## Out of scope

- What a record page shows in each state that `--page-states` makes: FS-003. The scores and the deferred recalculation: FS-002. The heat flow records themselves and their vocabularies: FS-001.
- The assessment workflow and its roles: FS-010. The published identifier and which parents are served: FS-006.
- The factories a test uses for a single record, and how the suite loads the vocabularies: FS-012.
- FairDM's development accounts, its fake-record commands and its factories: FairDM [FS-024](https://github.com/FAIR-DM/fairdm/tree/main/specs/024-developing-and-testing). The portal roles: FairDM [FS-003](https://github.com/FAIR-DM/fairdm/tree/main/specs/003-portal-roles). Datasets, projects and their visibility: FairDM [FS-012](https://github.com/FAIR-DM/fairdm/tree/main/specs/012-datasets), [FS-011](https://github.com/FAIR-DM/fairdm/tree/main/specs/011-projects) and [FS-008](https://github.com/FAIR-DM/fairdm/tree/main/specs/008-credit-and-access).

## Code

- `project/review/management/commands/seed_demo_data.py` (`Command`, `Command.handle`, `Command._refuse_production`, `Command._next_ghfdb_id`, `Command._state_for`, `Command._ensure_accounts`, `Command._demo_person`, `Command._create_project`, `Command._create_dataset`; `DEFAULT_SIZE`, `MIN_SIZE`, `MAX_SIZE`, `STATE_PLAN`, `DATA_ASSESSOR_ACCOUNT`, `DATA_CURATOR_ACCOUNT`, `DEMO_ACCOUNTS`, `DEMO_EMAIL_DOMAIN`, `DATASETS_PER_PROJECT`, `ORGANIZATIONS`; options `--size`, `--page-states`)
- `project/heat_flow/demo.py` (`DemoGraph`, `DemoGraph.build`, `DemoGraph.vary_page_states`, `Region`, `REGIONS`, `SITES_PER_DATASET`, `CHILDREN_CYCLE`, `MAX_PLACEMENT_ATTEMPTS`, `CORRECTION_TYPES`)
- Used from other specs: `project/heat_flow/signals.py` (`Recalculation.deferred`, FS-002), `project/review/states.py` (`States`, FS-010), `project/review/permissions.py` (`DATA_ASSESSOR_GROUP`, `DATA_CURATOR_GROUP`, FS-010)
- Tests: `tests/test_review/test_management/test_commands/test_seed_demo_data.py` (`TestSeedDemoData`, `TestSeedDemoDataExistingRecords`, `TestSeedDemoDataEnvironment`, `TestSeedDemoDataSize`, `TestSeedDemoDataSecondRun`, `TestSeedDemoDataStates`, `TestSeedDemoDataAccounts`, `TestSeedDemoDataVisibility`, `TestSeedDemoDataProjects`, `TestSeedDemoDataPageStates`), `tests/test_heat_flow/test_demo.py` (`TestRegions`, `TestDemoGraph`, `TestDemoGraphRanges`, `TestVaryPageStates`)
- Docs: `docs/development/demo-data.md`, `docs/development/getting-started.md` (step 2a), `CONTEXT.md` (Demo data), `docs/adr/0010-the-release-import-direction-ends.md`
