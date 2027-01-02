# FS-006: The published GHFDB structure

**Serves**: G2 (Faithful two-way translation between that model and the GHFDB structure, so internal queries stay predictable and exports match the published format exactly), G5 (Community members outside the team can upload and publish their own datasets, with nothing becoming public until the team has reviewed it)

The portal stores heat flow as related records (FS-001). The database the International Heat Flow Commission publishes is a flat file, one row per child, with the site's and its parent's values restated on every row that mentions them. This feature is the translation from the first to the second, in one place. The published column names are held once, in the published casing and order, with two misspellings corrected. Two proxy models, `GHFDBChild` over the child and `GHFDBParent` over the parent, read the stored records as published rows without adding a table, in a number of queries that does not grow with the number of rows, and reach only records that carry a published identifier. One function decides which parents a person is served: those they may see whose site they may see too, so a child is served only through a parent that is served ([ADR 0021](../../docs/adr/0021-a-determination-is-served-only-through-a-served-parent.md)). On top of that sit the field map, which tells a reader which field holds each published column and is checked by a test; the data assessment team's two read-only changelists in the administration interface, in the published names and order; and the export of children from the administration interface in the published format. The read API over the published structure (FS-007) and the parent table (FS-008) are served through the same rows and the same rule.

## User stories

### US-1 — A developer reads children as published rows — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** complete records (site, interval, gradient, conductivity, child, corrections and the site's parent), **When** `GHFDBChild.objects.for_export()` is evaluated, **Then** every published child column resolves on every row, the many-valued ones included, and each annotation carries its published name.
2. **Given** the same request, **When** the number of stored children is increased, **Then** the number of database queries is unchanged, for `as_ghfdb_flat()` and for `for_export()`, and reading the many-valued columns off the evaluated rows issues no further query.
3. **Given** a child whose gradient, conductivity or probe metadata is absent, **When** the rows are flattened, **Then** the row is returned with those columns empty rather than being dropped or raising.
4. **Given** a child with no correction of one type, **When** the rows are flattened, **Then** only that type's column is empty; **Given** a correction stored with no status, **Then** its column reads `-`.
5. **Given** the proxy, **When** filtering, ordering, counting, slicing or chaining are used, **Then** they behave as they do on `HeatFlow` restricted to published records.
6. **Given** a child whose `ghfdb_id` is not set, **When** any query is made through the proxy, **Then** it is not among the results.
7. **Given** an interval carrying an IGSN identifier, **When** its child's row is read, **Then** `Ref_IGSN` carries it, and is empty for an interval without one.

### US-2 — A developer reads sites as published parent rows, with their child counts — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** published parents, **When** `GHFDBParent.objects.as_ghfdb_flat()` and `with_children()` are evaluated, **Then** every published parent column resolves on every row, exploration purpose included, and the site name, whose published name collides with a field FairDM declares, is annotated as `site_name`.
2. **Given** sites whose children all, some or none contributed to the parent's value, **When** `with_child_counts()` is evaluated, **Then** each row carries `total_children` and `relevant_children` correctly, and a site with no children counts zero rather than empty.
3. **Given** a request for the flattening, the counts or the attached children, **When** the number of stored sites is increased, **Then** the number of database queries is unchanged, and reading each site's children adds no query per site.
4. **Given** a parent whose `ghfdb_id` is not set, **When** any query is made through the proxy, **Then** it is not among the results, however the queryset is filtered, ordered, counted, sliced or chained.
5. **Given** a relevant child in a dataset a visitor may not see, **When** `with_visible_child_counts()` counts for that visitor, **Then** the child is in neither count, and a contributor on that dataset has it counted in both.

### US-3 — A developer asks which parents a request is served — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a published parent in a public dataset whose site is public, **When** `served_parents` is called for an anonymous request, **Then** the parent is served.
2. **Given** a published parent in a private dataset, **When** `served_parents` is called for an anonymous request, **Then** it is not served.
3. **Given** a public parent whose site sits in a private dataset, **When** `served_parents` is called for an anonymous request, **Then** it is not served.
4. **Given** a parent in a private dataset, **When** `served_parents` is called for a contributor on that dataset, **Then** it is served to them.

### US-4 — A developer reads every published column name, in its published casing and order, from one module — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

[ADR 0002](../../docs/adr/0002-published-column-names-are-preserved-exactly.md), [ADR 0003](../../docs/adr/0003-misspelled-published-columns-are-corrected-and-rejected.md).

**Acceptance scenarios**

1. **Given** `project/ghfdb/constants.py`, **When** `GHFDB_COLUMN_ORDER` is read, **Then** it is a list equal to `PARENT_COLUMNS + CHILD_COLUMNS + META_FIELDS`, with no name twice.
2. **Given** the column lists, **When** the names are read, **Then** they carry the published casing (`lat_NS`, `corr_HP_flag`, `total_depth_MD`, `T_grad_mean`), and no lowercased form of them is present.
3. **Given** the column lists, **When** the two misspelled published names are looked for, **Then** only the corrected spellings `tc_pT_function` and `Ref_IGSN` are present.

### US-5 — A developer adding a published column is told every place that does not cover it — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a column added to the published column lists but not to the field map, **When** the test suite runs, **Then** it fails and names the missing column.
2. **Given** a column added to the published column lists but not to the changelists' column mapping, **When** the changelists are built, **Then** the application refuses to start and names the column.

### US-6 — A researcher follows a published column to the field that holds it — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** the field map in the documentation, **When** a researcher looks up any published column, **Then** it is there once, naming the model it is read from, the field or accessor that holds it, the model that declares that field and the database table the value is stored in, and each of these exists.

### US-7 — A member of the data assessment team reads the published database in the administration interface, in the names they know — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** stored children, **When** a staff user with view permission opens the child changelist, **Then** it renders, and the published child columns appear in the published order under the published headings, with real values.
2. **Given** the child changelist, **When** its leading columns are read, **Then** they are the child's published identifier, the parent's published identifier, the site name and the site's coordinates, and nothing else, so the site's other values are not restated on every row.
3. **Given** stored parents, **When** a staff user with view permission opens the parent changelist, **Then** it renders, and the published parent columns appear in the published order under the published headings, followed by country, region, continent and domain, and then the two child counts.
4. **Given** either changelist, **When** the user searches by site name or by the parent's published identifier, **Then** matching rows are returned.
5. **Given** either changelist, **When** the user opens the environment, exploration method or exploration purpose filter, **Then** the choices are the terms of that vocabulary and no others, shown by their labels.
6. **Given** either changelist, **When** the user filters by the heat production correction flag, country, region, continent or domain, **Then** matching rows are returned.
7. **Given** either changelist, **When** the user looks for a way to add, change or delete a record, **Then** there is none, and no row links into a form.
8. **Given** a record whose `ghfdb_id` is not set, **When** either changelist is opened, **Then** it is not among the rows.
9. **Given** either changelist, **When** the number of stored records is increased, **Then** the number of queries the page issues is unchanged.

### US-8 — A member of the data assessment team exports children from the administration interface — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** published children, **When** a staff user runs the export action on the child changelist, **Then** an XLSX file is produced with one row per child, and XLSX is the only format offered.
2. **Given** a narrowed set of children, **When** they are exported, **Then** only those appear in the file.
3. **Given** many-valued columns such as `explo_purpose` or `tc_method`, **When** exported, **Then** each holds its terms' labels separated by semicolons, and is empty where there are none.
4. **Given** quantities such as a heat flow in mW/m², **When** exported, **Then** each is written as a plain number in its stored unit, without a unit symbol.
5. **Given** corrections, **When** exported, **Then** a chosen status is written as stored, an empty status as `-`, and a missing correction as an empty cell.
6. **Given** an anonymous visitor, **When** the export address is opened, **Then** they are sent to sign in.
7. **Given** the parent changelist, **When** a staff user looks for an export action, **Then** there is none.
8. **Given** a staff user without view permission on the children, **When** they open the export address, **Then** they are refused, and a user holding it reaches the export.
9. **Given** a child whose interval holds lithology terms and geological timescale terms, **When** it is exported, **Then** `geo_lithology` and `geo_stratigraphy` hold those terms' labels separated by semicolons, and are empty where the interval has none.

### US-9 — A member of the data assessment team gets every published column in an export, under its published name and in the published order

Issue: https://github.com/ihfc-iugg/ghfdb-portal/issues/122

**Acceptance scenarios**

1. **Given** published children, **When** they are exported, **Then** the header row is `GHFDB_COLUMN_ORDER` exactly, casing included, and every column holds the value the published rows carry, `ID_parent`, `quality_parent`, `quality_child`, `geo_lithology` and `geo_stratigraphy` among them.
2. **Given** no children, **When** an export is made, **Then** the file holds the header row alone.

## Behaviour

### The published column names

- `project/ghfdb/constants.py` holds the published structure's column names, in published casing and order: `PARENT_COLUMNS` (15, from `ID_parent` to `quality_parent`), `CHILD_COLUMNS` (50, from `qc` to `quality_child`) and `META_FIELDS` (`Quality_Code_Child`, `Quality_Score_Parent`, and `ID`, `Reviewer_name`, `Reviewer_comment` and `Review_date`, which the portal accepts without storing). `GHFDB_COLUMN_ORDER` is their concatenation. `CORRECTION_COL_MAP` maps each `corr_*_flag` column to its correction type (FS-001).
- The portal uses `tc_pT_function` and `Ref_IGSN`. `REJECTED_MISSPELLED_COLUMNS` lists the published misspellings `tc_pT_fuction` and `Ref_ISGN`, and a file carrying either is refused as an outdated template (FS-009).
- Country, region, continent and domain are portal additions (`PORTAL_ADDITION_COLUMNS`), shown after the published block on the parent changelist and never part of `PARENT_COLUMNS`.
- `heat_flow` names its fields for the science and `ghfdb` names everything as the published structure does. The translation happens in `ghfdb`, and nowhere else ([ADR 0001](../../docs/adr/0001-heat-flow-owns-the-model-ghfdb-extracts-it.md), ADR 0002). The upload template's own header and the columns an import reads belong to FS-009.

### The two proxies

- `GHFDBChild` stands in for `HeatFlow` and `GHFDBParent` for `ParentHeatFlow`. Both are proxies: no table, no column, and migration `0003_child_and_parent_proxies` records them. Neither is registered with FairDM's registry.
- Membership of the published database is `ghfdb_id` being set and nothing else (FS-001). `GHFDBChildManager` and `GHFDBParentManager` restrict every queryset they produce to `ghfdb_id__isnull=False`, and the restriction survives filtering, ordering, counting, slicing and chaining. Unpublished records are reached through the underlying models.

### Children as published rows

- `GHFDBChildQuerySet.as_ghfdb_flat()` annotates every scalar published child column onto each row, from the site (through the interval's `site`), the interval, the gradient, the conductivity, the probe metadata, the parent and the corrections, in one query (and a content-type lookup), whatever the number of rows. Each annotation carries its published name. The site's name is annotated as `site_name`, because `name` is a field FairDM's measurement declares, and the restated site geography as `site_country`, `site_region`, `site_continent` and `site_domain`.
- The surface temperature is published as `water_temperature`, the name the released structure keeps, read from `HeatFlow.surface_temperature`. Both quality columns read the stored code: `quality_child` the child's, `quality_parent` its parent's (FS-002).
- `lat_NS` and `long_EW` are read from the site's point by `published_coordinate()` (`ST_Y` and `ST_X`), as a five-decimal `Decimal`. `environment` and `explo_method` are read by `published_concept()` as the last part of the stored concept address, the concept's identifier.
- The nine correction columns are correlated subqueries, one per type: the stored status, `-` for a correction stored with no status ([ADR 0027](../../docs/adr/0027-an-unspecified-correction-is-stored-with-no-status.md)), and empty where the child has no correction of that type.
- `Ref_IGSN` reads the IGSN identifier FairDM's sample identifier relationship holds for the child's interval, and is empty where there is none. `publication_reference` and `data_reference` are present and always empty: no record holds a reference relationship yet.
- `for_export()` adds the sixteen many-valued columns as prefetches: calculation method, the site's exploration purpose, the gradient's temperature methods and corrections at the top and bottom, the conductivity's seven descriptive terms, the probe type, and the interval's lithology and stratigraphy. Its query count is fixed. A complete published child row exists only after `for_export()`.
- An absent gradient, conductivity, probe metadata or correction leaves its columns empty and the row in place.

### Parents as published rows

- `GHFDBParentQuerySet.as_ghfdb_flat()` annotates every scalar published parent column under its published name (`site_name` for `name`) from the parent and its site. `explo_purpose` is the one many-valued parent column and is not annotated, because an annotation across a many-to-many returns one row per site and purpose. `with_children()` prefetches it with the parent's children, at a fixed cost.
- `with_child_counts()` annotates `total_children` and `relevant_children` (children with `is_relevant`), zero for a site with none. These count every child at the site, unapproved uploads among them (ADR 0021). `with_visible_child_counts(user)` counts only the children FairDM's `visible_to` lets that user open (FairDM [FS-008](https://github.com/FAIR-DM/fairdm/tree/main/specs/008-credit-and-access)), and is what the parent table uses (FS-008).
- No method here issues a number of queries that grows with the rows returned. Each is measured at two row counts and the two counts compared.

### What is served: a child only through a served parent

- `served_parents(request)` returns the published parents that FairDM's visibility filter lets the request see and whose `HeatFlowSite` it lets the request see too. A parent and its site can sit in different datasets, because the site import finds an existing site by its coordinates in any dataset.
- A child is served only when its parent is served to the same person, and a child with no parent, or with a parent that has no published identifier, is not part of the published structure and is not served. A parent lists only the children that would be served on their own. The API's three routes (FS-007) and the parent table and its window (FS-008) all call `served_parents`, so they never disagree. The administration interface is not a serving surface: staff read every published record there.

### The field map

- `docs/ghfdb_fields.md` has one row per published column, grouped by the model that holds it, naming the column's published reference (P01–P13, C01–C49) where it has one, the database table, the model it is read from, the accessor and the model that declares it. It also lists the valid statuses for each correction type, the scores the portal stores beside the published columns (FS-002), and fields since removed.
- `tests/test_docs/test_field_map.py` parses the map's tables and checks that every column of `PARENT_COLUMNS + CHILD_COLUMNS + META_FIELDS` appears once, and that each row names a model that exists, an accessor that resolves on it, a model that declares it and the table the value is stored in.
- `docs/data_models/published-structure.md` describes the proxies, the query surface and the changelists for a developer.

### The assessment team's changelists

- Both proxies are registered in the administration interface as read-only changelists: `has_add_permission`, `has_change_permission` and `has_delete_permission` return false and `list_display_links` is `None`. Who may open the administration interface is FairDM's (FairDM [FS-003](https://github.com/FAIR-DM/fairdm/tree/main/specs/003-portal-roles)); each changelist needs view permission on its proxy.
- Neither changelist writes out a column list. `ColumnDisplay.list_display_for()` turns `CHILD_COLUMNS` or `PARENT_COLUMNS` into display callables in that list's order, each with the published name as its heading, from `PublishedColumns.ENTRIES`, which holds every published column's group (one value, or many joined by "; ") and accessor. A column missing from that mapping is refused by name when the admin module is loaded. Scalar columns sort; many-valued and correction columns do not.
- `GHFDBChildAdmin` leads with `ghfdb_id` (headed "ID Child"), `ID_parent`, `name`, `lat_NS` and `long_EW`, then the child block, ordered by parent then child identifier. Its queryset is `GHFDBChild.objects.for_export()`. It searches the site name, the parent's `ghfdb_id` and the child's own `ghfdb_id`.
- `GHFDBParentAdmin` shows the parent block, then country, region, continent and domain, then `total_children` and `relevant_children`, ordered by `ghfdb_id`. Its queryset is `as_ghfdb_flat().with_child_counts().with_children()`. It searches the site name and `ghfdb_id`.
- Both filter on environment, the heat production correction flag, exploration method, exploration purpose, country, region, continent and domain. The three vocabulary filters are `VocabularyListFilter` subclasses offering the vocabulary's concepts by label and filtering on the concept address. Filtering a child by the heat production correction flag lists only children with a parent.
- The child changelist carries the child import resource and the export resource; the parent changelist carries the site import resource and no export. No resource is on both. The import action, offered only to staff holding the proxy's add permission (`has_import_permission`), is FS-009's.

### Export in the published format

- The child changelist's export action writes `GHFDBExportResource` as XLSX, the only format offered (`get_export_formats`). The resource reads `GHFDBChild.objects.for_export()`, or the narrowed queryset it is given, so it exports published children only, one row per child. There is no export on the parent changelist.
- Quantities are written as plain numbers in their stored unit (`_mag`), many-valued columns as their terms' labels joined by "; " (`_labels`), corrections as their annotated status, and `Ref_IGSN` from its annotation.
- `export_order` is `GHFDB_COLUMN_ORDER`, but the resource's own field names are lowercase where the published names are not (`lat_ns`, `corr_hp_flag`, `t_grad_mean`) and it declares no field for `ID_parent`, `quality_parent`, `quality_child` or `META_FIELDS`, so the header row does not yet match the published structure (US-9, https://github.com/ihfc-iugg/ghfdb-portal/issues/122). `geo_lithology` and `geo_stratigraphy` are always written empty.
- Any staff user can run the export: `IMPORT_EXPORT_EXPORT_PERMISSION_CODE` is unset and `GHFDBChildAdmin` does not override `has_export_permission`. An anonymous visitor is sent to sign in.
- The export is synchronous. Its docstring and the field map say it was checked to about 50,000 rows and that beyond that it belongs in a background task. Exports always use the published format and there is one export shape ([ADR 0005](../../docs/adr/0005-import-and-export-formats.md), its export half).

### Releases

- `GHFDBRelease` records a published release: `version` (unique), `release_date`, `description` and `file` (stored under `ghfdb/releases/`), newest first, with a staff changelist (`GHFDBReleaseAdmin`). Nothing else reads or writes it, and no test covers it. Releases are produced outside the portal, the portal's data has no release dimension ([ADR 0007](../../docs/adr/0007-the-portal-database-holds-current-state.md)), and generating releases is roadmap item R11. Whether to keep the model is an open question.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **Published column names are held once, exactly as published**, casing included, with `tc_pT_function` and `Ref_IGSN` corrected (ADR 0002, ADR 0003). Every column list in `ghfdb` derives from `constants.py`.
- **The published structure is read from the model, never stored beside it**: two proxies, no table, and membership is `ghfdb_id` being set.
- **Query cost is proven at two row counts**, compared with each other, never against a single bound.
- **A many-valued column is prefetched, never annotated**, because an annotation across a many-to-many duplicates rows.
- **A child is served only through a parent that is served, and a parent only when its site is visible too** (ADR 0021), decided in one function.
- **The changelist column order is a requirement**, derived from the canonical lists, with headings bound so a model field's own name cannot replace the published one.
- **The child changelist leads with four orientation columns** and does not restate the site's values on every row; the parent changelist adds the geography after the published block.
- **`Ref_IGSN` stays as a column**, read from the interval's IGSN identifier; the reference columns stay, empty, until records hold literature.
- **Exports use the published format, one shape, from the child changelist only** (ADR 0005); reading a release in is not a direction the project takes (ADR 0010).
- **The field map is checked by a test** against the canonical lists and the models.

## Out of scope

- The records, their fields and `ghfdb_id`: FS-001. Calculating the scores and quality codes the published columns carry: FS-002.
- The read API over the published structure (`ghfdb/parents`, `ghfdb/children`, `ghfdb/flat`) and the column metadata route: FS-007. The parent table, the map viewer page and the static release download: FS-008.
- Importing the upload template, its header, the import action on both changelists and its two layouts: FS-009. Data assessment, through which uploads become visible: FS-010.
- Generating and serving releases (R11); reading a published release into the portal (ADR 0010).
- A field holding sample numbers on the child or site; a reference relationship on a child.
- FairDM's own spreadsheet import and export for every registered type: FairDM [FS-018](https://github.com/FAIR-DM/fairdm/tree/main/specs/018-spreadsheet-import-and-export). Who may open the administration interface: FairDM FS-003. Dataset visibility: FairDM FS-008 and [FS-012](https://github.com/FAIR-DM/fairdm/tree/main/specs/012-datasets).

## Code

- `project/ghfdb/constants.py` (`PARENT_COLUMNS`, `CHILD_COLUMNS`, `META_FIELDS`, `GHFDB_COLUMN_ORDER`, `CORRECTION_COL_MAP`, `REJECTED_MISSPELLED_COLUMNS`, `PORTAL_ADDITION_COLUMNS`)
- `project/ghfdb/models.py` (`GHFDBChild`, `GHFDBParent`, `GHFDBRelease`), `project/ghfdb/migrations/0003_child_and_parent_proxies.py`
- `project/ghfdb/managers.py` (`published_coordinate`, `published_concept`, `_correction_subqueries`, `_ref_igsn_annotation`, `GHFDBChildQuerySet.as_ghfdb_flat`, `GHFDBChildQuerySet.for_export`, `GHFDBChildManager`, `GHFDBParentQuerySet.with_child_counts`, `with_visible_child_counts`, `with_children`, `GHFDBParentQuerySet.as_ghfdb_flat`, `GHFDBParentManager`)
- `project/ghfdb/visibility.py` (`served_parents`)
- `project/ghfdb/columns.py` (`PublishedColumns`, `ColumnEntry`, `ColumnDisplay`, `list_display_for`)
- `project/ghfdb/admin.py` (`VocabularyListFilter`, `EnvironmentListFilter`, `ChildExplorationMethodListFilter`, `ExplorePurposeListFilter`, `ParentEnvironmentListFilter`, `ParentExplorationMethodListFilter`, `ParentExplorePurposeListFilter`, `GHFDBChildAdmin`, `GHFDBParentAdmin`, `geography_display`, `GHFDBReleaseAdmin`; URL names `admin:ghfdb_ghfdbchild_changelist`, `admin:ghfdb_ghfdbparent_changelist`, `admin:ghfdb_ghfdbchild_export`)
- `project/ghfdb/resources/export.py` (`GHFDBExportResource`, `_mag`, `_labels`)
- Tests: `tests/test_ghfdb/test_managers.py`, `tests/test_ghfdb/test_models.py`, `tests/test_ghfdb/test_visibility.py`, `tests/test_ghfdb/test_columns.py`, `tests/test_ghfdb/test_admin.py`, `tests/test_ghfdb/test_constants.py` (`TestSchemaColumnOrder`, `TestBUG010CanonicalConstants`), `tests/test_ghfdb/test_resources/test_export.py`, `tests/test_docs/test_field_map.py`, `tests/test_ghfdb/conftest.py`
- Docs: `docs/ghfdb_fields.md`, `docs/data_models/published-structure.md`, `CONTEXT.md` (the `ghfdb` application, published column names, the release format), and `docs/adr/0001-heat-flow-owns-the-model-ghfdb-extracts-it.md`, `0002-published-column-names-are-preserved-exactly.md`, `0003-misspelled-published-columns-are-corrected-and-rejected.md`, `0005-import-and-export-formats.md`, `0007-the-portal-database-holds-current-state.md`, `0010-the-release-import-direction-ends.md`, `0021-a-determination-is-served-only-through-a-served-parent.md`
