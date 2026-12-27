# FS-012: Developing the portal

**Serves**: G1 (Heat flow data held as a normalised relational model, designed for the science rather than for the spreadsheet), G2 (Faithful two-way translation between that model and the GHFDB structure, so internal queries stay predictable and exports match the published format exactly)

A developer works on the portal on their own machine before any change reaches the public site. The repository gives them what that takes. One `docker compose up` starts PostgreSQL with PostGIS, Redis, the development server and a Celery worker; or the databases alone can be started and Django run on the host, with development settings that never reach production. The test suite runs against PostGIS in parallel, finds the controlled vocabularies already loaded, and builds any heat flow record it needs from a factory whose terms are filled from the field's own vocabulary. The documentation builds with its diagrams drawn as diagrams. Every pull request is checked by the tests, the browser tests, the code quality and security checks and an image build, a failing `main` is reported as an issue, dependency updates arrive grouped, and each change is recorded as a changelog fragment that the release collects. What FairDM gives every portal for development, its development image, development accounts and factory bases, is FairDM's (FairDM [FS-024](https://github.com/FAIR-DM/fairdm/tree/main/specs/024-developing-and-testing)); filling a database with demo data is FS-011.

## User stories

### US-1 — A developer starts the whole local stack with one command — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** Docker with Compose, **When** the developer runs `docker compose up` in the repository, **Then** PostGIS at the version the pinned FairDM declares, Redis, a Celery worker and the development server start, and the development server applies the migrations to an empty database before it serves.
2. **Given** the stack is running, **When** the developer edits the source, **Then** the development server reloads it, because the source is mounted into the container.
3. **Given** the stack, **When** the test suite runs many workers against its database, **Then** none fails for lack of locks, because the database allows 256 locks per transaction.

### US-2 — A developer runs Django on their own machine against the local databases — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** the databases started alone with `docker compose up postgres redis`, **When** the developer runs `uv run python manage.py migrate` and `runserver` on the host, **Then** Django connects to them through the `POSTGRES_*` values in `stack.development.env`; **Given** a `POSTGRES_*` variable already set in the environment, **Then** it wins over the file.
2. **Given** the development environment, **When** the development server is opened from another device by its host name over plain HTTP, **Then** the host is allowed and a form posts without a CSRF refusal, because the host and secure-cookie settings are relaxed.
3. **Given** no `REDIS_URL`, **When** the development server or a test starts, **Then** the caches are in process memory, so the login rate limiter is not blocked by an unreachable Redis, and the downloaded vocabularies are kept on disk in `.vocabularies-cache`, so they are downloaded once.
4. **Given** the shared settings module and the production one, **When** they are read, **Then** neither assigns `ALLOWED_HOSTS`, `SESSION_COOKIE_SECURE` or `CSRF_COOKIE_SECURE`; those are assigned in `config/development.py` only, and the production image loads the shared module with `DJANGO_ENV=production`.

### US-3 — A developer runs the test suite — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** the local database running, **When** the developer runs `uv run pytest`, **Then** the suite runs one worker per core, keeping each test class on one worker, against PostGIS, building the test database once and reusing it, without applying migrations.
2. **Given** any database test in any app, **When** it runs, **Then** the vocabulary concepts are already there, written once for the session, and no test writes them itself.
3. **Given** a test that empties the database when it ends (one asking for a real transaction or a live server), **When** the next test on that worker runs, **Then** it finds the concepts again.
4. **Given** the migrations, **When** the suite runs, **Then** no model change is left unrecorded, and the real migrations are applied to an empty database created on the same server and dropped afterwards.
5. **Given** no Playwright browser installed on the developer's machine, **When** the suite runs, **Then** the browser tests are skipped; **Given** a CI run with no browser, **Then** they fail rather than skip.
6. **Given** many API tests on one worker within a minute, **When** they run, **Then** none is refused by the API's rate limit, because each test counts from zero.

### US-4 — A developer builds any record a test needs from a factory — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a test database, **When** any factory in `tests/factories.py` is called with no arguments, **Then** it returns a saved instance and creates whatever related records it needs: an interval for a child, gradient or conductivity, a site for an interval or parent, an interval for probe metadata, a child for a correction.
2. **Given** a factory for a model with fields holding terms, **When** it is called, **Then** those fields hold concepts of each field's own vocabulary.
3. **Given** a test, **When** it builds a site, an interval, a gradient, a conductivity, a parent and a child from factory calls alone, **Then** the whole record resolves: the child names its gradient, conductivity and parent, and the parent its site.
4. **Given** two sites built by the factory, **When** their coordinates are compared, **Then** they differ, because a site is its coordinates (FS-001).

### US-5 — A developer builds the documentation, with its diagrams drawn — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** the documentation dependency group installed, **When** the developer builds the documentation with Sphinx, **Then** it builds from `docs/conf.py` on FairDM's shared documentation configuration.
2. **Given** a page with a Mermaid diagram, **When** the documentation is built, **Then** the page carries the diagram, not a highlighted code block of its source.

### US-6 — A developer learns on their pull request that the documentation no longer builds

Issue: https://github.com/ihfc-iugg/ghfdb-portal/issues/124

**Acceptance scenarios**

1. **Given** a pull request that breaks the documentation build, **When** its checks run, **Then** a check builds the documentation and fails.
2. **Given** a change merged to `main`, **When** the documentation workflow runs, **Then** the built site is published.

### US-7 — A developer's pull request is checked before it is merged — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a pull request ready for review, **When** it is opened or updated, **Then** the checks `call-tests / Tests`, `call-browser-tests / Browser tests`, `call-build / Code Quality`, `call-build / Security Scan` and `call-image / Build image` run, each on the platform the pinned FairDM declares.
2. **Given** a draft pull request, **When** it is opened or updated, **Then** the checks are skipped until it is marked ready for review.
3. **Given** a pull request that changes only documentation or a release, **When** its checks run, **Then** the test suite is skipped.

### US-8 — A developer is told when the tests fail on `main` — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a push to `main`, **When** the tests fail, **Then** an issue titled "Tests failing on main" is opened, or rewritten with the latest failing run, and it closes itself when the tests pass on `main` again.

### US-9 — A developer receives dependency updates grouped, and merged once their checks pass — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** the update cycle, weekly for Python and monthly for GitHub Actions, **When** Dependabot finds updates for an ecosystem, **Then** they arrive as one pull request for that ecosystem, not one per package; `mvp-shared` is left out, because its tag moves together with the workflows that call the same repository.
2. **Given** a Dependabot pull request, **When** its required checks pass, **Then** it is merged automatically.

### US-10 — A developer records a change as a changelog fragment — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a change a user or a developer would notice, **When** the developer runs `uvx scriv create`, **Then** a Markdown file is created in `changelog.d/` with one of the categories Added, Changed, Deprecated, Removed, Fixed and Security, and `CHANGELOG.md` is not edited by hand.
2. **Given** fragments in `changelog.d/`, **When** a release is prepared, **Then** they are collected into `CHANGELOG.md` under the release's version and date (FS-013).

### US-11 — A developer runs the common chores through invoke — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** the development dependencies, **When** the developer runs `uv run invoke install`, **Then** the environment is synced and the pre-commit hooks are installed.
2. **Given** the environment, **When** they run `invoke check`, **Then** the lock file is checked against `pyproject.toml`, pre-commit runs on every file, and mypy and deptry run.
3. **Given** the local database, **When** they run `invoke test`, **Then** the suite runs with coverage written as HTML; **When** they run `invoke docs`, **Then** the documentation builds, or with `--live` is served and rebuilt as it changes.

## Behaviour

### The local stack

- `docker-compose.yml` (project name `ghfdb-portal`) defines `postgres` (`postgis/postgis:17-3.5`, the version FairDM declares under `[tool.fairdm.platform]`, with `max_locks_per_transaction=256` and a health check), `redis` (`redis:7`), `django` and `celeryworker`. `django` is built from `compose/django/Dockerfile`, runs with `DJANGO_ENV=development`, mounts the repository at `/app`, waits for a healthy database, migrates and runs `runserver`. `celeryworker` is the same service running `celery --app fairdm.conf.celery worker`. The production stack is a different file (FS-013).
- `compose/django/Dockerfile` is the development image: `python:3.13-slim` with `gdal-bin` and `git` (FairDM's add-ons and documentation theme are git dependencies), uv, and the locked dependencies installed into `/opt/venv` outside the mounted source. It is not FairDM's development image, which CI and the production image use.

### Development settings

- `config/development.py` is resolved by FairDM when `DJANGO_ENV=development` and applied after its own layers (FairDM [FS-001](https://github.com/FAIR-DM/fairdm/tree/main/specs/001-portal-setup)). It sets `ALLOWED_HOSTS = ["*"]` and turns off `SESSION_COOKIE_SECURE` and `CSRF_COOKIE_SECURE`, so a development server is usable from another device on the local network. Without `REDIS_URL`, every cache is a `LocMemCache` and the `vocabularies` cache is a `FileBasedCache` in `.vocabularies-cache` (`VOCABULARY_DEFAULT_CACHE`). With `ORBIT_ENABLED=false`, Orbit is switched off before its app is ready.
- `stack.development.env` holds the development environment, including the `POSTGRES_*` connection to the compose database published on the host. `tests/test_config/test_settings.py::TestSettingsEnvironmentSeparation` keeps the relaxations out of `config/settings.py` and `config/production.py`, and checks that the production `Dockerfile` still sets `DJANGO_SETTINGS_MODULE=config.settings` and `DJANGO_ENV=production`.
- The project is built with uv; `uv sync` installs the `dev` group, and `uv sync --group docs` adds the documentation group. FairDM comes from PyPI; the FairDM packages not published there are pinned to commits in `[tool.uv.sources]` and moved deliberately. Python is pinned to 3.13 in practice, because some dependencies publish no 3.14 wheels.

### The test suite

- `[tool.pytest.ini_options]` sets `config.settings`, `pythonpath = ["project"]`, `--reuse-db`, `--nomigrations` and `-n auto --dist loadscope`, the markers `heat_flow`, `ghfdb`, `review`, `integration`, `slow` and `e2e`, and the environment `DJANGO_ENV=development`, `ORBIT_ENABLED=false` and `DJANGO_ALLOW_ASYNC_UNSAFE=1` (for Playwright).
- `tests/conftest.py`: `django_db_setup` runs `sync_vocabularies` once per session outside any test's transaction and turns autovacuum off on the test tables; `pytest_runtest_teardown` writes the concepts again after a test `flushes_the_database` says emptied it, counted in `concept_preload_record`; `pytest_configure` swaps in a fast password hasher; `fresh_api_rate_limits` gives each test its own throttle cache; `requires_browser` skips browser tests where no browser is installed except in CI (`_should_skip_browser_tests`); `empty_database` creates and drops a database for `tests/test_migrations.py`. Shared fixtures: `published_dataset`, `unpublished_dataset`, `member`, `page_records` and `hide`.
- Tests mirror the source tree: a module's tests sit at its path under `project/` with `test_` prefixed at each level, grouped in `Test<Subject>` classes named for what they exercise, with test names that state the outcome. `tests/test_docs/` and `tests/test_templates/` test the documentation and the templates and mirror no module. Fixtures sit in the narrowest `conftest.py` that serves them. The records under test are built with direct ORM calls; factories build the supporting records. Shared spreadsheets and JSON are in `tests/fixtures/`.

### Factories

- `tests/factories.py` holds one factory per heat flow model, `HeatFlowSiteFactory` and `HeatFlowIntervalFactory` on FairDM's `SampleFactory`, `HeatFlowFactory`, `ThermalGradientFactory`, `IntervalConductivityFactory` and `ParentHeatFlowFactory` on `MeasurementFactory`, `ProbeMetadataFactory` and `HeatFlowCorrectionFactory` as plain model factories, and `ReviewFactory` for an assessment. Each supplies the related records its model requires through a sub-factory.
- A field holding one term gets a concept's address drawn by `random_concept(vocabulary)` from `heat_flow.vocabularies.concepts`; a field holding several is set after the row exists by `attach_random_concept` in a `post_generation` hook. Both need the concepts the session loaded. `HeatFlowSiteFactory` gives each site a coordinate pair of its own from a sequence on a grid no test's own coordinates fall on.

### The documentation

- `docs/conf.py` sets the development environment, enables FairDM's Django integration and imports `fairdm_docs.conf`, then removes `autodoc2`, adds `sphinx_design`, `sphinx_exec_code` and `sphinxcontrib.mermaid`, and hands Mermaid fences to the Mermaid directive (`myst_fence_as_directive`), so a diagram is drawn rather than shown as source. FairDM's model documentation extension is deliberately not enabled. `tests/test_docs/conftest.py::built_diagram_page` builds the entity relationship page with Sphinx for `TestDiagramRenders`, and skips without the documentation group.
- `.github/workflows/docs.yml` would publish the built site to GitHub Pages through `django-mvp/shared`, but it runs only when dispatched by hand, and no workflow builds the documentation on a pull request (US-6, https://github.com/ihfc-iugg/ghfdb-portal/issues/124). The field map's check is FS-006's and the diagram's coverage of the models is FS-001's.

### Checks on a pull request

- `tests.yml` calls `FAIR-DM/shared`'s `tests.yml` (the suite without browser tests) and `browser-tests.yml` (`-m e2e`), each against a PostGIS service on the platform the pinned FairDM declares, on pull requests that are opened, updated, reopened or marked ready, on pushes to `main`, and on demand. On a push to `main` it also runs `main-status.yml`, which keeps the "Tests failing on main" issue (https://github.com/ihfc-iugg/ghfdb-portal/issues/347 is the current one), and `fix-lockfile-conflicts.yml`.
- `build.yml` calls `build-checks.yml` (Code Quality, which runs `pre-commit run --all-files` with ruff, mypy, deptry and djlint from the project environment, and the Security Scan). `image.yml` builds the production image and checks it serves (FS-013). The shared workflows skip draft pull requests, and skip the test suite when only documentation or a release changed. Each also reports a `Platform` check that fails when the pinned FairDM declares no platform.
- Coverage goes to Codecov (`codecov.yml`) with a 90% project floor and 85% on changed lines; neither is a required check.
- `.github/dependabot.yml` groups every update of an ecosystem under one `*` pattern, Python weekly and GitHub Actions monthly, and ignores `mvp-shared`; `auto-merge-dependabot.yml` merges a Dependabot pull request through `django-mvp/shared` once its required checks pass.

### Changelog fragments and chores

- `[tool.scriv]` keeps fragments in `changelog.d/` as Markdown with the six categories; `CONTRIBUTING.md` asks for one per noticeable change, made with `uvx scriv create`.
- `tasks.py` holds invoke tasks. `install`, `check`, `test` and `docs` work. `release`, `dumpdata`, `loaddata`, `create_fixtures`, `savedemo`, `update_deps`, `build_image` and `screenshots` refer to things the project no longer has or does, or release outside the release workflow (https://github.com/ihfc-iugg/ghfdb-portal/issues/255).

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **Concepts are loaded once per session**, outside the per-test transaction, and written again only after a test that empties the database; a fixture that loaded them per test paid hundreds of writes each time.
- **Factories fill terms from the field's own vocabulary**, a many-valued field after the row exists.
- **The records under test are built with direct ORM calls**, so a test still sees which fields are required; factories build what is not the subject.
- **Development relaxations live only in `config/development.py`**, which the production image never loads.
- **The tests reuse their database and skip migrations**, and one test applies the real migrations to an empty database instead.
- **CI calls the shared workflows**, pinned to a tag, on the platform FairDM declares, so moving the FairDM pin moves the test database and the images together.
- **Changes are recorded as fragments**, collected at release, never as lines in `CHANGELOG.md`.

## Out of scope

- Demo data in a development database: FS-011. The entity relationship diagram and what it must cover: FS-001. The field map and its test: FS-006.
- The production image, the production stack, the release and image workflows and the start steps: FS-013.
- FairDM's development image, development accounts, factory bases and fake-record commands: FairDM [FS-024](https://github.com/FAIR-DM/fairdm/tree/main/specs/024-developing-and-testing). How a portal's settings are layered by environment: FairDM [FS-001](https://github.com/FAIR-DM/fairdm/tree/main/specs/001-portal-setup).

## Code

- `docker-compose.yml` (services `postgres`, `redis`, `django`, `celeryworker`), `compose/django/Dockerfile`, `stack.development.env`
- `config/development.py` (`ALLOWED_HOSTS`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, `CACHES`, `VOCABULARY_DEFAULT_CACHE`, `ORBIT_CONFIG`)
- `pyproject.toml` (`[dependency-groups]`, `[tool.uv.sources]`, `[tool.pytest.ini_options]`, `[tool.coverage.*]`, `[tool.deptry]`, `[tool.scriv]`), `.pre-commit-config.yaml`, `ruff-base.toml`, `codecov.yml`
- `tests/conftest.py` (`pytest_configure`, `ConceptPreloadRecord`, `concept_preload_record`, `flushes_the_database`, `pytest_runtest_teardown`, `django_db_setup`, `keep_autovacuum_off_the_test_tables`, `fresh_api_rate_limits`, `empty_database`, `requires_browser`, `_should_skip_browser_tests`, `published_dataset`, `unpublished_dataset`, `member`, `page_records`, `hide`)
- `tests/factories.py` (`random_concept`, `attach_random_concept`, `HeatFlowSiteFactory`, `HeatFlowIntervalFactory`, `HeatFlowFactory`, `ThermalGradientFactory`, `IntervalConductivityFactory`, `ParentHeatFlowFactory`, `ProbeMetadataFactory`, `HeatFlowCorrectionFactory`, `ReviewFactory`)
- `docs/conf.py`, `tests/test_docs/conftest.py` (`built_diagram_page`)
- `.github/workflows/tests.yml`, `build.yml`, `docs.yml`, `auto-merge-dependabot.yml`; `.github/dependabot.yml`; `.github/pull_request_template.md`
- `changelog.d/`, `CONTRIBUTING.md`, `tasks.py` (`install`, `check`, `test`, `docs`)
- Tests: `tests/test_factories.py` (`TestReviewFactories`, `TestHeatFlowFactories`, `TestFactoriesCreateRequiredRelations`, `TestFactoryVocabularyPopulation`, `TestCompleteFactoryGraph`), `tests/test_heat_flow/test_vocabularies.py` (`TestConceptPreload`, `TestWhichTestsEmptyTheDatabase`), `tests/test_migrations.py` (`TestMigrationState`, `TestMigrationsApplyToAnEmptyDatabase`), `tests/test_config/test_settings.py` (`TestSettingsEnvironmentSeparation`), `tests/test_docs/test_data_model_diagram.py` (`TestDiagramRenders`)
- Docs: `docs/development/getting-started.md`, `tests/README.md`, `tests/fixtures/README.md`, `docs/contributing/standards/testing.md`, `docs/contributing/standards/django.md`, `docs/contributing/standards/code-documentation.md`, `docs/development/documentation-conventions.md`, `docs/development/feature-documentation-checklist.md`, `docs/development/spec-driven-development.md`, `AGENTS.md`, `CONSTITUTION.md`
