# FS-013: Setting up and running the portal

**Serves**: G7 (The published GHFDB freely reachable by anyone, no account required), G6 (Quality scores computed by the portal and authoritative over anything supplied)

The portal is one FairDM portal, set up by one `fairdm.setup()` call, and run at [portal.heatflow.world](https://portal.heatflow.world) on infrastructure operated by GFZ. On top of FairDM's setup it installs its three apps and two FairDM add-ons, calls itself Heatflow.world in the sidebar, carries the IHFC's icon, declares where the vocabularies FairDM's fields and its correction statuses use are loaded from, trusts its own address for form posts, keeps its files on GFZ's S3 service, adds the project's links to the Resources menu, and takes the Discussion page off every record while the discussions add-on stays installed. Its production image is built on FairDM's base images; a release builds it, publishes it and, through Watchtower, replaces the running container without anyone logging in. Each start migrates, collects static files, refreshes the controlled vocabularies, scores any record the current quality scheme has not scored, and then serves. One-off commands prepare a database carried across from an older release. How a portal is set up, extended, deployed and operated in general is FairDM's (FairDM [FS-001](https://github.com/FAIR-DM/fairdm/tree/main/specs/001-portal-setup), [FS-022](https://github.com/FAIR-DM/fairdm/tree/main/specs/022-extending-a-portal), [FS-023](https://github.com/FAIR-DM/fairdm/tree/main/specs/023-deploying-and-operating)); this specification covers what this portal sets and runs on top of it.

## User stories

### US-1 — A visitor sees the portal as Heatflow.world, with the IHFC's icon — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** any page, **When** the sidebar is shown, **Then** its title reads "Heatflow.world".
2. **Given** the icon set, **When** a template asks for the `ihfc` icon, **Then** the IHFC's emblem is drawn.

### US-2 — A visitor finds the project's links in the Resources menu — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** any page, **When** the visitor opens FairDM's Resources group, **Then** after its own entries it lists "GitHub Repository", "Portal Documentation", "WHFDB Project Website" and "IHFC Website", in that order, each with its icon.
2. **Given** each of those entries, **When** the visitor follows it, **Then** they reach the repository on GitHub, the portal's documentation folder on GitHub, the World Heat Flow Database Project's website and the IHFC's website.

### US-3 — A visitor finds no Discussion page on any record — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a project, dataset, sample or measurement type, **When** its registered record plugins are read, **Then** none of them is the Discussion page.
2. **Given** a dataset's, a site's or a measurement's page, opened by a superuser, **When** it is shown, **Then** it has no link to a discussion, and no discussion address can be made for the record.

### US-4 — A developer's portal loads every vocabulary it declares — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** the settings, **When** `sync_vocabularies` runs, **Then** FairDM's `contributor-roles`, `date-types`, `description-types`, `identifier-types` and `sample-status` are loaded from `https://w3id.org/fairdm/vocabularies/`, and the IHFC's `heat-flow-correction` from `https://w3id.org/ihfc-iugg/vocabularies/`, each from its address with `.ttl` added.
2. **Given** the correction statuses loaded, **When** a correction's status is chosen, **Then** the choices are the statuses the vocabulary's collections hold.

### US-5 — A visitor's form posted on the public site is accepted from its own address — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** the production settings with the site's host names allowed, **When** a signed-in visitor posts a form from `https://` one of those hosts, **Then** the origin is trusted and the post is not refused for its origin.

### US-6 — A developer keeps the production portal's files on GFZ's S3 service — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** `DJANGO_ENV=production`, **When** the portal stores a file, **Then** it is written to the portal's bucket on GFZ's S3 endpoint, with checksums calculated and validated only when required.

### US-7 — A developer builds the production image on FairDM's base images — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** the base image version the pinned FairDM declares, **When** the root `Dockerfile` is built with it as `FAIRDM_IMAGE_VERSION`, **Then** the locked dependencies are installed on FairDM's development image and copied with the code onto its runtime image, which has GDAL, GEOS and PROJ.
2. **Given** the built image, **When** it starts, **Then** it runs with `DJANGO_ENV=production` and `DJANGO_SETTINGS_MODULE=config.settings`, so `config/development.py` never loads, and serves with four Gunicorn workers.
3. **Given** a pull request, **When** its checks run, **Then** the image is built, started, and must answer before the check passes.

### US-8 — A developer's container scores every record the current scheme has not scored before it serves — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** the image, **When** the container starts, **Then** after migrating and collecting static files it runs `refresh_quality` (FS-002) from the start step `10-refresh-quality`, and only then serves.
2. **Given** `refresh_quality` fails, **When** the container starts, **Then** it stops before serving and restarts, and the next start carries on with the records still unscored.

### US-9 — A developer's container refreshes the vocabularies on every start, and starts anyway when a vocabulary server does not answer — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** the image, **When** the container starts, **Then** after collecting static files it runs `sync_vocabularies` from the start step `05-sync-vocabularies`, before the quality step, so a new release of a vocabulary reaches the portal with no portal release.
2. **Given** a vocabulary server that does not answer, **When** the step runs, **Then** it reports the failure and the portal starts with the terms the database already holds.

### US-10 — A maintainer releases a new version — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** changes on `main`, **When** a maintainer runs the Prepare Release workflow, **Then** a release pull request is opened with the computed calendar version (`<year>.<month>.<release>`, which can be overridden) and the changelog fragments collected into `CHANGELOG.md`.
2. **Given** the release pull request merged, **When** `pyproject.toml` changes on `main` with a version that has no tag, **Then** the Tag Release workflow cuts the tag and the GitHub release.
3. **Given** a published release, **When** the Image workflow runs, **Then** the image is pushed to `ghcr.io/ihfc-iugg/ghfdb-portal` tagged with the version and with `latest`.

### US-11 — A new release reaches the public site without anyone logging in — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** the production stack, **When** a new `latest` image is published, **Then** Watchtower pulls it and replaces the Django container, which runs its start steps and serves.
2. **Given** a release that must be taken back, **When** the Django service is pinned to an earlier version tag, **Then** that version runs.

### US-12 — A developer runs the production database on PostgreSQL 17 with PostGIS 3.5

Issue: https://github.com/ihfc-iugg/ghfdb-portal/issues/277

**Acceptance scenarios**

1. **Given** `deploy/docker-compose.yml`, **When** the production stack starts, **Then** its database service runs `postgis/postgis:17-3.5`, the version FairDM declares and the tests run on.
2. **Given** the production database, **When** the portal migrates, **Then** the PostGIS extension is present and FairDM's check for a PostGIS database passes.

### US-13 — A developer repairs stored literature identifiers before the literature upgrade — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a database holding the old `literature_literatureitem` table, **When** `python manage.py repair_references` runs, **Then** an ISSN that lost its leading zeros is restored when its check digit confirms it, an ISBN filed as an ISSN or an ISSN filed as an ISBN moves to its own field, a DOI written as an address is stored as the DOI, and an ISBN filed as a DOI moves to the ISBN.
2. **Given** several ISSNs or ISBNs in one field, **When** it runs, **Then** the first of each is kept and the others are written into the reference's note, as is any text that is no identifier and any number too long to store.
3. **Given** a reference that needs nothing, **When** it runs, **Then** it is left as it was; **Given** the repaired references, **Then** every one can be converted by the literature upgrade.
4. **Given** `--dry-run`, **When** it runs, **Then** every change is printed and nothing is written; **Given** a database without the old table, **Then** it leaves it alone.

## Behaviour

### What the portal sets on FairDM's setup

- `config/settings.py` calls `fairdm.setup()` with the apps `ghfdb`, `heat_flow` and `review` and the add-ons `fairdm_discussions` and `fairdm_geo` (FairDM FS-001), then sets `MVP_CONFIG["layout"]["sidebar"]["title"]` to "Heatflow.world", registers `EASY_ICONS["svg"]["icons"]["ihfc"]` as `ihfc.svg` (`project/ghfdb/templates/icons/ihfc.svg`), declares `CONTROLLED_VOCABULARIES` for FairDM's five vocabularies and the IHFC `heat-flow-correction` vocabulary (the correction flags name no concept field of their own, so nothing else would declare it), and sets `CSRF_TRUSTED_ORIGINS` to `https://` each host in `ALLOWED_HOSTS`. The vocabularies the heat flow fields use are declared by the fields themselves (FS-001). `config/urls.py` mounts the GHFDB routes under `ghfdb/`, then the assessment routes and FairDM's.
- `config/production.py` applies only under `DJANGO_ENV=production` and points file storage at the portal's bucket on GFZ's S3 endpoint (`AWS_STORAGE_BUCKET_NAME`, `AWS_S3_ENDPOINT_URL`, `AWS_S3_CLIENT_CONFIG`). Every other production setting, and the refusal to start with an unsafe one, is FairDM's. The development module is FS-012's.
- The site's own configuration, the host it is served on and every credential are read from `stack.env` on the server, which is not in the repository. FairDM refuses to start in production without a public key to encrypt backups to (FairDM FS-023).

### Menus and plugins

- `project/ghfdb/menus.py` extends FairDM's `Resources` group in `AppMenu` with four `MenuItem`s: "GitHub Repository" (`https://github.com/ihfc-iugg/ghfdb-portal`), "Portal Documentation" (`https://github.com/ihfc-iugg/ghfdb-portal/tree/main/docs`, the `docs/` folder on GitHub, until the documentation is published as a site), "WHFDB Project Website" (`https://heatflow.world/`) and "IHFC Website" (`https://ihfc-iugg.com/`, with the `ihfc` icon). The same module adds the GHFDB group (FS-008).
- `project/ghfdb/plugins.py` runs at start-up, before the add-ons' plugin modules, and removes `fairdm_discussions.plugins.Discussion` from the registered plugins of `Project`, `Dataset`, `Sample` and `Measurement`, because fairdm-discussions does not work with django-comments-xtd 3. FairDM has no way to unregister a plugin (FairDM FS-022). The add-on stays installed, so stored comments keep their tables; deleting the module restores the page.

### The production image

- The root `Dockerfile` builds from `ghcr.io/fair-dm/fairdm:<FAIRDM_IMAGE_VERSION>-dev` (`uv sync --locked --no-dev`) and runs on `ghcr.io/fair-dm/fairdm:<FAIRDM_IMAGE_VERSION>`, with `DJANGO_ENV=production`, `DJANGO_SETTINGS_MODULE=config.settings` and `GUNICORN_CMD_ARGS="--workers 4"`, and copies `deploy/start/` into `/docker-entrypoint.d/`. `FAIRDM_IMAGE_VERSION` is the `image` version under `[tool.fairdm.platform]` in the pinned FairDM's `pyproject.toml`; it has no default, and the Image workflow reads it and passes it in (FairDM FS-023).
- The base image's entrypoint migrates, collects static files, runs the start steps in order and serves with Gunicorn, each step only if the one before succeeded. `deploy/start/05-sync-vocabularies` runs `sync_vocabularies` and, if it fails, reports it and lets the start continue. `deploy/start/10-refresh-quality` runs `refresh_quality` with `set -eu`, so its failure stops the start. On a first start after scoring was introduced, `refresh_quality` scores every record, which has not been timed against a full release (https://github.com/ihfc-iugg/ghfdb-portal/issues/260).

### The production stack

- `deploy/docker-compose.yml` (`ghfdb_production`) runs `django` from `ghcr.io/ihfc-iugg/ghfdb-portal:latest` with `pull_policy: always` and `restart: always`, the Traefik labels that route `portal.heatflow.world` over HTTPS to it and the Watchtower label; `postgres`; and `redis`. Its default network is the external `traefik` network that GFZ's own stack defines. Its database service still names `postgres:16-alpine`, which has no PostGIS, while the portal needs PostGIS and FairDM declares PostgreSQL 17 with PostGIS 3.5 (US-12, https://github.com/ihfc-iugg/ghfdb-portal/issues/277, https://github.com/ihfc-iugg/ghfdb-portal/issues/267). The Celery worker, scheduler, Flower, MinIO and map services are commented out.
- `deploy/README.md` describes the path a release takes to the server, what the container runs on start, the configuration the server holds, and the steps that carry a 2025.21 database across: a dump into a new PostgreSQL 17 database with PostGIS, the old heat flow records removed, migration by the last release on FairDM 0.2.1, then `repair_references`, `upgrade_literature`, `upgrade_vocabularies`, `sync_vocabularies` and `upgrade_vocabularies` again in one-off containers of the current image, its start, and `remove_stale_contenttypes`. Releasing that upgrade is https://github.com/ihfc-iugg/ghfdb-portal/issues/271.
- There is no deployment workflow; the image the Image workflow publishes is picked up by Watchtower.

### Releases and the image workflow

- `prepare-release.yml` (dispatched, with an optional version override) and `tag-release.yml` (on a push to `main` that changes `pyproject.toml`) call `FAIR-DM/shared`'s release workflows. `image.yml` calls its `image.yml` on every pull request, where it builds the image, starts it and waits for it to answer, and on a published release, where it also pushes the version and `latest` tags. `pyproject.toml`'s `version` is what the tag is cut from.

### Repairing stored references

- `repair_references` (`project/review/management/commands/repair_references.py`, `Command`, `repair`, `as_issn`, `as_isbn`, `is_valid`) reads every row of the old `LEGACY_TABLE` inside one transaction, reads each value as an ISSN, an ISBN or a DOI with django-literature's validators wherever it was filed, strips PubMed's qualifiers (`ISSN_QUALIFIER`) and a resolver prefix (`DOI_PREFIX`), keeps the first ISSN and ISBN, writes the rest into the note, and prints each change. It is run once, before `upgrade_literature`.

## Decisions

There is no research.md or decisions.md for this specification: no earlier specification described these parts of the portal, and they are described here from the code.

- **Discussions are taken off every record, not uninstalled**, so stored comments keep their tables and deleting one module brings the page back.
- **The image is built on FairDM's base images**, at the version the pinned FairDM declares, so moving the FairDM pin moves the image.
- **Start steps refresh vocabularies and scores before serving**; a vocabulary server that does not answer never stops the portal, a failing score refresh does.
- **A release reaches the server through Watchtower**, from the `latest` tag, and a rollback is a pin to a version tag.
- **The heat flow correction vocabulary is declared in the settings**, because no concept field names it.

## Out of scope

- The development stack, development settings, CI on pull requests and changelog fragments: FS-012. Demo data: FS-011.
- The `refresh_quality` command and the scores it recalculates: FS-002. The vocabularies the heat flow fields declare and how a term is read: FS-001. The GHFDB group in the same menu module: FS-008. The record pages a Discussion page would sit on: FS-003.
- `fairdm.setup()`, its environment layers and its production checks: FairDM [FS-001](https://github.com/FAIR-DM/fairdm/tree/main/specs/001-portal-setup). Record plugins, and taking one back out: FairDM [FS-022](https://github.com/FAIR-DM/fairdm/tree/main/specs/022-extending-a-portal). The base images, their entrypoint and start sequence, backups, S3 storage and the production stack a portal template generates: FairDM [FS-023](https://github.com/FAIR-DM/fairdm/tree/main/specs/023-deploying-and-operating). The sidebar and its menus: FairDM [FS-002](https://github.com/FAIR-DM/fairdm/tree/main/specs/002-portal-interface).
- Traefik and the `traefik` network, which GFZ's IT team maintains in a separate stack.

## Code

- `config/settings.py` (`fairdm.setup`, `MVP_CONFIG`, `EASY_ICONS`, `CONTROLLED_VOCABULARIES`, `CSRF_TRUSTED_ORIGINS`), `config/production.py` (`AWS_STORAGE_BUCKET_NAME`, `AWS_S3_ENDPOINT_URL`, `AWS_S3_CLIENT_CONFIG`), `config/urls.py`, `config/wsgi.py`
- `project/ghfdb/menus.py` (the Resources `MenuItem`s), `project/ghfdb/templates/icons/ihfc.svg`
- `project/ghfdb/plugins.py`
- `Dockerfile` (`FAIRDM_IMAGE`, `FAIRDM_IMAGE_VERSION`), `.dockerignore`
- `deploy/docker-compose.yml` (services `django`, `postgres`, `redis`), `deploy/start/05-sync-vocabularies`, `deploy/start/10-refresh-quality`
- `.github/workflows/image.yml`, `prepare-release.yml`, `tag-release.yml`; `pyproject.toml` (`version`)
- `project/review/management/commands/repair_references.py` (`Command`, `repair`, `as_issn`, `as_isbn`, `is_valid`, `text_of`, `LEGACY_TABLE`, `ISSN_QUALIFIER`, `DOI_PREFIX`)
- Tests: `tests/test_templates/test_discussions.py` (`TestDiscussions`), `tests/test_config/test_settings.py` (`TestSettingsEnvironmentSeparation::test_the_dockerfile_still_loads_the_shared_module_in_production`), `tests/test_heat_flow/test_management/test_commands/test_refresh_quality.py` (`TestTheDeployedContainer`), `tests/test_heat_flow/test_models/test_child.py` (`test_the_status_choices_are_the_statuses_the_collections_hold`), `tests/test_review/test_management/test_commands/test_repair_references.py` (`TestRepairReferences`)
- Docs: `deploy/README.md`, `docs/index.md` (Hosting and infrastructure), `AGENTS.md` (CI checks)
