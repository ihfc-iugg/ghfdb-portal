# FS-007: The published structure through the API

**Serves**: G8 (The GHFDB structure reachable through the API, alongside the relational model's own endpoints), G7 (The published GHFDB freely reachable by anyone, no account required)

FairDM's API already serves the portal's own records, and FS-005 shapes the heat flow records it serves. What a consumer outside the portal usually expects is the database in the shape the published product has: a researcher pulling heat flow data into their own analysis, or the map viewer, which reads the portal's API and carries no data of its own. This feature adds that shape as three read-only routes on FairDM's API router, over the two proxies that read the stored records as published rows (FS-006). **parents** has one record per parent, in the published parent columns, with how many children its site holds and how many of them are relevant. **children** has one record per child, in the published child columns, with its site's coordinates and a link to its parent. **flat** has the released row exactly: every published parent column, then every published child column, then the child's own identifier. Parents and children are the published structure's two levels, and a consumer can move from one to the other; flat is the release file as a stream of rows. Every column name, its casing and its order come from the published column lists (FS-006), and every route serves a child only through a parent the same person is served, by FS-006's served-parent rule. A fourth, older route serves a fixed file describing the published columns.

## User stories

### US-1 — A researcher reads the published parents through the API — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** parents an anonymous visitor is served (FS-006 US-3), **When** `GET /api/v1/ghfdb/parents/` is requested, **Then** each record carries `url`, `total_children` and `relevant_children`, followed by every column of `PARENT_COLUMNS`, under its published name, in published order.
2. **Given** the same request, **When** the number of stored parents is increased, **Then** the number of database queries behind one page is unchanged, between a page of one record and a full page of 100.
3. **Given** a parent whose site holds children of which only some are relevant, **When** its record is read, **Then** `total_children` is the number of children and `relevant_children` the number marked relevant; **Given** a parent whose site holds no children, **Then** both are zero.
4. **Given** a parent's record in a list, **When** its `url` is followed, **Then** the same parent is returned, with `children` ahead of the published columns: the children the `children` route would serve the same person for that parent, in that route's list shape.
5. **Given** a published child in a private dataset under a public parent, **When** an anonymous visitor reads the parent's own route, **Then** that child is not in `children`, and the number of queries behind the route does not grow with the number of children attached.
6. **Given** a parent without a published identifier, a parent in a private dataset, or a public parent whose site is in a private dataset, **When** an anonymous visitor requests either parent route, **Then** it is absent from the list and its own route answers not found.
7. **Given** a parent's `environment`, `explo_method`, `lat_NS` and `long_EW`, **When** its record is read, **Then** the two vocabulary columns carry the term's identifier (for example `onshore-continental`) and the coordinates are numbers.

### US-2 — A researcher reads the published children through the API, and reaches each one's parent — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** children an anonymous visitor is served, **When** `GET /api/v1/ghfdb/children/` is requested, **Then** each record carries `url`, `parent`, `lat_NS` and `long_EW`, then every column of `CHILD_COLUMNS` under its published name in published order, then `ID`, the child's own published identifier.
2. **Given** the same records, **When** they are read, **Then** the site's latitude and longitude are numbers, and no other parent column is present.
3. **Given** a child in a list, **When** its `parent` link is followed, **Then** the parent that child belongs to is returned.
4. **Given** a single child requested by its own route, **When** it is read, **Then** `parent` is that parent's complete record, in the parent list shape, rather than a link.
5. **Given** the same request, **When** the number of stored children is increased, **Then** the number of database queries behind one page is unchanged.
6. **Given** a child whose gradient, conductivity, probe metadata or one correction is absent, **When** it is read, **Then** those columns are present and `null`, and the child is returned.
7. **Given** a child whose site has no coordinates, **When** it is read, **Then** it is returned with `lat_NS` and `long_EW` present and `null`.
8. **Given** a child whose method, lithology or conductivity terms hold several values, **When** it is read, **Then** each such column is a list of the terms' labels; **Given** none, **Then** the column is an empty list.
9. **Given** a child without a published identifier, a child in a private dataset, a public child whose parent is in a private dataset, or a child whose parent has no published identifier, **When** an anonymous visitor requests either route, **Then** it is absent from the list and its own route answers not found.

### US-3 — A researcher reads the released row through the API, as it is published — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** children an anonymous visitor is served, **When** `GET /api/v1/ghfdb/flat/` is requested, **Then** each row carries every column of `PARENT_COLUMNS`, then every column of `CHILD_COLUMNS`, then `ID`, under the published names, in published order.
2. **Given** the same rows, **When** they are read, **Then** they carry no key that is not a published column: no link, no count, no identifier of the portal's own.
3. **Given** two children of one parent, **When** their rows are read, **Then** each repeats that parent's values, its quality code among them.
4. **Given** the same request, **When** the number of stored children is increased, **Then** the number of database queries behind one page is unchanged.
5. **Given** a row in the list, **When** `GET /api/v1/ghfdb/flat/<ID>/` is requested with its `ID`, **Then** the same row is returned.
6. **Given** a child without a published identifier, a child in a private dataset, or a child whose parent is not served, **When** an anonymous visitor requests the route, **Then** no row for it appears.
7. **Given** the vocabulary and coordinate columns, **When** a row is read, **Then** they carry the term's identifier and numbers, as on the other two routes.

### US-4 — A researcher reads the three routes as any reader may, and cannot change anything through them — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** no credentials, **When** any of the three routes is requested, **Then** records are returned rather than refused; **Given** a signed-in user, **Then** the request succeeds too.
2. **Given** a signed-in Data Curator, or a person credited on a private parent or on the dataset that holds it, **When** they request that parent's or its child's routes, **Then** they are served; **Given** a signed-in user with no level on it, **Then** each single-record route answers not found.
3. **Given** a request that would create, change or delete a record, **When** it is sent to any of the three routes, **Then** it is refused and nothing in the database changes.
4. **Given** a list request with no `page_size`, **When** it is answered, **Then** it carries 100 records; **Given** a `page_size` of 5,000, **Then** it carries 1,000; **Given** a page past the last, **Then** it answers not found.
5. **Given** a single-record route with an identifier that is not a number, **When** it is requested, **Then** it answers not found.
6. **Given** any response from the children or flat route, **When** it is searched, **Then** neither published misspelling (`tc_pT_fuction`, `Ref_ISGN`) appears in it.
7. **Given** the API index, **When** it is read, **Then** it lists `ghfdb/parents`, `ghfdb/children` and `ghfdb/flat`; **Given** the generated schema, **Then** it describes both parent routes, both shapes of a child (the list record and the single record) and both flat routes.

### US-5 — A program reads a description of the published columns from the column metadata route — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** no credentials, **When** `GET /ghfdb/api/ghfdb/meta/` is requested, **Then** the response is the content of `project/ghfdb/data/ghfdb_colmeta.json`: one entry per column it describes, each giving its descriptive name, unit, smallest and largest value, obligation, the quality score it bears on and its domain.

## Behaviour

### Three routes on FairDM's router

- `project/ghfdb/urls.py` registers `GHFDBParentViewSet`, `GHFDBChildViewSet` and `GHFDBFlatViewSet` on FairDM's `fairdm_api_router` as `ghfdb/parents`, `ghfdb/children` and `ghfdb/flat` (basenames `ghfdb-parents`, `ghfdb-children`, `ghfdb-flat`), so they are served at `/api/v1/ghfdb/…/`, listed in the API index, and described in the generated schema with its Swagger and ReDoc pages under the `ghfdb` tag. The registration runs when `config/urls.py` includes `project.ghfdb.urls`, which it does before FairDM's own URLs read the router.
- All three share `GHFDBBaseViewSet`, a read-only viewset: `lookup_field = "ghfdb_id"`, a digits-only lookup, `FairDMVisibilityFilter` as the only filter backend and `FairDMObjectPermissions` as the permission class. DRF's own `get_object()` is kept, so the visibility filter and the object permission check run on the single-record route as well.
- Records are addressed by their published identifier: a parent by `ID_parent`, a child and its flat row by `ID`. The portal's own identifiers appear in no response.

### What a record carries

- A parent (`GHFDBParentSerializer`) is `url`, `total_children`, `relevant_children`, then `PARENT_COLUMNS`. On its own route (`GHFDBParentDetailSerializer`) `children` comes before the published columns: the child route's queryset narrowed to this parent, rendered in the child list shape.
- A child in a list (`GHFDBChildListSerializer`) is `url`, `parent` (a link to the parent's route), `lat_NS`, `long_EW`, then `CHILD_COLUMNS`, then `ID`. On its own route (`GHFDBChildDetailSerializer`) `parent` is the parent's record without its attached children, loaded through the parent route's queryset in one further query, so the nesting stops at one level.
- A flat row (`GHFDBFlatSerializer`) is `PARENT_COLUMNS`, then `CHILD_COLUMNS`, then `ID`: `GHFDB_COLUMN_ORDER` without the columns the portal does not hold (`Quality_Code_Child`, `Quality_Score_Parent`, `Reviewer_name`, `Reviewer_comment`, `Review_date`). Its `explo_purpose` is read through the child's own interval and site, and its `quality_parent` from the parent's stored code, which `GHFDBChildQuerySet.as_ghfdb_flat()` annotates for it.
- No record shape writes out a column list. `published_fields()` builds each published column's field from `PublishedColumns.ENTRIES` in the order of the list it is given, so a column added to the published lists reaches every route that serves its half of the row. The non-published keys are declared first, so the published sequence is never interrupted.

### Values

- A scalar column is a `PublishedValueField`: a quantity renders as its magnitude in the stored unit, a `Decimal` as a number, a vocabulary concept as its identifier, and both `None` and an empty string as `null`. A column the portal holds no value for (`publication_reference`, `data_reference`) is `null` on every record, never absent.
- A many-valued column is a `ConceptLabelsField`: a list of its terms' labels, read from the prefetched relation, and an empty list where there are none or the path to it is missing.
- The published structure's names are the corrected ones (`tc_pT_function`, `Ref_IGSN`); the misspellings never appear ([ADR 0003](../../docs/adr/0003-misspelled-published-columns-are-corrected-and-rejected.md)).

### What is served

- Each route calls `served_parents(request)`, FS-006's served-parent rule ([ADR 0021](../../docs/adr/0021-a-determination-is-served-only-through-a-served-parent.md)). The parent route serves those parents. The child and flat routes serve a child only when its parent is among them, as a subquery, so a child with no parent, or with a parent that has no published identifier or is not served, is not served. A parent's attached `children` are what the child route would serve the same person, so the three routes never disagree.
- Who may see a dataset and the records in it, signed in or not, is FairDM's rule (FairDM [FS-008](https://github.com/FAIR-DM/fairdm/tree/main/specs/008-credit-and-access)), applied by `FairDMVisibilityFilter` and `FairDMObjectPermissions`. A level given on a dataset reaches the records in it on every route.
- The parent route's `total_children` and `relevant_children` come from `with_child_counts()` and count every child at the site, including one the person asking is not served (an upload not yet approved, or a child without a published identifier), so a parent's counts can exceed the children its own route lists. `docs/guides/published-structure-api.md` says so.

### Paging, limits and query cost

- Paging, throttling and their parameters are FairDM's (FairDM [FS-020](https://github.com/FAIR-DM/fairdm/tree/main/specs/020-the-rest-api)): `?page=` and `?page_size=`, 100 records by default and 1,000 at most, a larger size served at 1,000, a page past the last answered as not found, and FairDM's request limits for anonymous and signed-in clients.
- Pages are ordered by published identifier, then primary key, so a page is stable. Filtering, searching and ordering by column are not offered: the field filter and ordering backends are left off because ordering through a many-valued column repeats a record once per value.
- The parent route reads `as_ghfdb_flat().with_child_counts()` with the exploration purpose prefetched; the child and flat routes read `GHFDBChild.objects.for_export()`. Each is a fixed number of queries whatever the page holds, and each route is tested at a page of one and a page of 100.

### The column metadata route

- `GHFDBMetaDataAPIView`, at `ghfdb/api/ghfdb/meta/` (URL name `ghfdb-api-meta`), is outside FairDM's router. It is public (`AllowAny`) and returns `project/ghfdb/data/ghfdb_colmeta.json` as it is on disk, or an error if the file is missing or not valid JSON.
- The file is a map of 62 entries keyed by column name, each with `name`, `unit`, `min_value`, `max_value`, `obligation`, `quality_relevance` and `domain`. Most keys are in lower case rather than the published casing (`lat_ns`, `corr_hp_flag`, `t_grad_mean`), the IGSN column is keyed `igsn`, and `ID_parent`, the two quality columns and `ID` have no entry. Which columns it should describe, and under which names, is part of https://github.com/ihfc-iugg/ghfdb-portal/issues/122, and `tests/test_ghfdb/test_constants.py::TestSchemaColumnOrder::test_core_62_columns_in_colmeta_json` is a strict expected failure until then.
- The route's schema entry has a summary, a description and a response declared as a map from column name to an object with those seven keys (`COLUMN_METADATA_SCHEMA` in `project/ghfdb/serializers.py`), and `docs/guides/published-structure-api.md` describes the route. `project/ghfdb/data/parent.json` and `child.json` sit beside the file and nothing reads them (https://github.com/ihfc-iugg/ghfdb-portal/issues/254).

### What the routes do not carry

- No record links to the record's own page in the portal, and no portal page links to the API record (https://github.com/ihfc-iugg/ghfdb-portal/issues/332).
- The generated schema gives a scalar column as nullable with no type, title, description, unit or range, and a many-valued column as a list of strings (https://github.com/ihfc-iugg/ghfdb-portal/issues/331).
- The columns a release file adds to the portal's data (the review status, the year and a supplied quality code) are not carried: the portal computes its own quality code and holds no field for the other two.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **Three routes, not one**: a child's own record describes the child; the released row is its own route.
- **A child carries its site's coordinates and no other parent column**; its parent is a link in a list and a whole record on its own route.
- **The flat route mirrors the release format**, not the upload template, and is named for its shape rather than "release".
- **Records are addressed by their published identifier**, through DRF's own lookup, and a child's own `ID` is carried after the child columns.
- **Many-valued columns are lists; an absent value is present and `null`**, so every record has the same keys.
- **A child is served only through a served parent, and a parent only where its site is visible too** (ADR 0021), decided by FS-006's `served_parents`.
- **The parent route's counts are the proxy's** and count every child at the site; the parent table counts only the visible ones (FS-008).
- **No filtering or ordering beyond FairDM's visibility filter**; pages are ordered by published identifier.
- **Pages of 100 by default and 1,000 at most**, so the whole database is about 90 requests.
- **The column metadata route is described from the code**: no earlier specification covered it.

## Out of scope

- The published column names, the two proxies, what they read and the served-parent rule: FS-006. Calculating the quality codes the columns carry: FS-002.
- The heat flow records in the portal's own shape through FairDM's API: FS-005.
- The parent table and the map viewer page, which browse the same parents, and the static release download at `ghfdb/api/ghfdb/`: FS-008.
- Writing through the API: the routes into the portal are the import paths (FS-009) and data assessment (FS-010).
- A comma-separated download of the whole database, and generated releases (roadmap R11).
- FairDM's router, paging, throttling, permission class and schema pages: FairDM FS-020. Dataset visibility and levels: FairDM FS-008.

## Code

- `project/ghfdb/urls.py` (router registration; URL names `api:ghfdb-parents-list`, `api:ghfdb-parents-detail`, `api:ghfdb-children-list`, `api:ghfdb-children-detail`, `api:ghfdb-flat-list`, `api:ghfdb-flat-detail`, `ghfdb-api-meta`), `config/urls.py`
- `project/ghfdb/viewsets.py` (`GHFDBBaseViewSet`, `GHFDBParentViewSet`, `GHFDBChildViewSet`, `GHFDBFlatViewSet`)
- `project/ghfdb/serializers.py` (`PublishedValueField`, `ConceptLabelsField`, `published_fields`, `GHFDBParentSerializer`, `GHFDBParentDetailSerializer`, `GHFDBChildListSerializer`, `GHFDBChildDetailSerializer`, `GHFDBFlatSerializer`, `COLUMN_METADATA_SCHEMA`)
- `project/ghfdb/views.py` (`GHFDBMetaDataAPIView`), `project/ghfdb/data/ghfdb_colmeta.json`
- Read from FS-006: `project/ghfdb/visibility.py` (`served_parents`), `project/ghfdb/managers.py` (`GHFDBParentQuerySet.as_ghfdb_flat`, `with_child_counts`, `GHFDBChildQuerySet.as_ghfdb_flat`, `for_export`), `project/ghfdb/columns.py` (`PublishedColumns`), `project/ghfdb/constants.py` (`PARENT_COLUMNS`, `CHILD_COLUMNS`, `GHFDB_COLUMN_ORDER`)
- Tests: `tests/test_ghfdb/test_viewsets.py`, `tests/test_ghfdb/test_serializers.py`, `tests/test_ghfdb/test_urls.py`, `tests/test_ghfdb/test_managers.py` (`test_quality_parent_reads_the_parents_own_quality`), `tests/test_ghfdb/test_constants.py` (`test_core_62_columns_in_colmeta_json`), `tests/test_ghfdb/conftest.py` (`public_dataset`)
- Docs: `docs/guides/published-structure-api.md`, `CONTEXT.md` (the map viewer, the GHFDB parent table), and `docs/adr/0002-published-column-names-are-preserved-exactly.md`, `0003-misspelled-published-columns-are-corrected-and-rejected.md`, `0021-a-determination-is-served-only-through-a-served-parent.md`
