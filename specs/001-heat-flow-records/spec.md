# FS-001: Heat flow records

**Serves**: G1 (Heat flow data held as a normalised relational model, designed for the science rather than for the spreadsheet), G4 (The data assessment team can add datasets to the portal one at a time)

The International Heat Flow Commission publishes the Global Heat Flow Database as a flat spreadsheet. The portal stores the science instead, as eight related records. A site is a named location, fixed by its coordinate pair, and it is the only record that holds coordinates and elevation. Depth intervals sit within a site. Over each interval sit a thermal gradient and an interval conductivity, and from them a child heat flow is calculated, with the corrections applied to it and, for a marine measurement, the probe that took it. A site has at most one parent heat flow, the representative value a curator designates, and records which of its children that value rests on. Every term a record holds is a concept of an IHFC controlled vocabulary or one FairDM's geoscience add-on provides, and the same code reads a term from the text a person types or a file carries, by label or identifier, deciding it against the concepts the portal holds. The six sample and measurement types are registered with FairDM's registry, so a visitor browses and filters them in tables, and the documentation draws the whole model as an entity relationship diagram. What FairDM gives every sample and measurement (FairDM [FS-013](https://github.com/FAIR-DM/fairdm/tree/main/specs/013-samples), [FS-014](https://github.com/FAIR-DM/fairdm/tree/main/specs/014-measurements)) stays FairDM's, with one exception: in FairDM every sample and measurement holds its own location (FairDM [FS-017](https://github.com/FAIR-DM/fairdm/tree/main/specs/017-locations-and-maps)), and here only the site does.

## User stories

### US-1 — A developer stores a complete heat flow record and reads every part of it back — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** an empty database, **When** a site is created with its name, coordinates, elevation, country, region, continent, domain, environment, exploration method and purpose, azimuth, inclination and borehole length, **Then** every field reads back with its value, and every quantity carries its unit.
2. **Given** a stored site, **When** an interval is created with the site as its `site`, **Then** the interval resolves to the site, the site lists it among its `intervals`, and its depths read back as quantities in metres.
3. **Given** a stored interval, **When** a thermal gradient and an interval conductivity are created with the interval as their sample, **Then** both resolve to the interval, and their values, vocabulary terms, counts and temperatures read back.
4. **Given** a stored gradient and conductivity, **When** a child is created on the interval naming both and linked to the site's parent, **Then** every forward and reverse relationship resolves, and two children may name the same gradient or the same conductivity.
5. **Given** a stored child, **When** corrections are attached to it, **Then** each is reachable from the child; a status outside its type's collection is refused, a second correction of the same type is refused, and a correction given no status is stored with an empty status.
6. **Given** a child with neither a gradient nor a conductivity, **When** it is saved, **Then** it is accepted, because an incomplete record is not blocked at entry.
7. **Given** a child, a gradient or a conductivity whose sample is a site, or a parent whose sample is an interval, **When** it is saved, **Then** it is refused.
8. **Given** an interval whose bottom is not below its top, **When** it is validated, **Then** it is refused.
9. **Given** a gradient or a conductivity a child was calculated from, **When** it is deleted, **Then** the deletion is refused. **Given** a site, **When** it is deleted, **Then** its intervals go with it.

### US-2 — A developer cannot store a second site at a coordinate pair another site holds — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

Coordinates are the one identifier every contributor supplies, so one location's measurements are never split across two sites ([ADR 0006](../../docs/adr/0006-a-site-is-its-coordinates.md)).

**Acceptance scenarios**

1. **Given** a site at a coordinate pair, **When** a second site is saved at the same pair, **Then** it is refused with an error naming the pair, and validating the second site gives the same error against its location.
2. **Given** a site at a coordinate pair, **When** that same site is saved again, **Then** it is accepted.
3. **Given** two sites with no coordinates, **When** both are saved, **Then** both are accepted.
4. **Given** two coordinate pairs a few metres apart, or differing only in the fifth decimal place, **When** both are saved, **Then** both are accepted, because coordinates are kept exactly as supplied, with no rounding, tolerance or merging.
5. **Given** a site at a coordinate pair, **When** a file is imported whose row carries that pair and a different site identifier, **Then** the row resolves to the existing site and no second site is created (FS-009).

### US-3 — A developer links a site's children to its one parent and records which of them the parent rests on — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a site's parent, **When** several children are linked to it, **Then** its `children` returns all of them, and filtering on `is_relevant` returns only those marked relevant.
2. **Given** a site that already has a parent, **When** a second parent is saved for it, through the model or through an import, **Then** it is refused.
3. **Given** a parent with children, **When** it is deleted, **Then** every child survives with its link cleared.
4. **Given** a parent with no children, **When** it is read, **Then** it is a valid record.
5. **Given** a parent, **When** it is created or saved, **Then** its value is never written by the portal; only the quality it inherits is (FS-002).

### US-4 — A developer records the probe that took a marine measurement — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** an interval, **When** probe metadata is created for it, **Then** it resolves from the interval as `probe_metadata`, it takes several probe types, and its length, penetration and tilt read back as quantities.
2. **Given** an interval with no probe metadata, **When** `probe_metadata` is read, **Then** the does-not-exist error is raised, marking the interval as not marine.
3. **Given** an interval with probe metadata, **When** the interval is deleted, **Then** its probe metadata is deleted with it.
4. **Given** a child over an interval with probe metadata, **When** it is asked `is_probe`, **Then** it answers yes, and no for a child over an interval without.

### US-5 — A developer registers every heat flow type with FairDM's registry by configuration — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** the portal is loaded, **When** the registry is asked for each of the six sample and measurement types, **Then** each returns a configuration with a field list, and probe metadata and corrections, which are neither samples nor measurements, are not registered.
2. **Given** any of the six configurations, **When** its metadata is read, **Then** it carries the International Heat Flow Commission as its authority, the citation of Fuchs et al. (2021) and the portal's repository link.
3. **Given** any configuration, **When** its filter set, table and form are resolved, **Then** each is a usable class, supplied or generated.
4. **Given** every configuration in the portal, **When** the attributes it declares are compared with those the registry reads, **Then** none is declared that the registry ignores.
5. **Given** all six registrations, **When** Django's system checks run, **Then** they report no errors and no warnings.

### US-6 — A visitor browses and filters the heat flow records in tables — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a dataset's Samples and Measurements tabs, **When** a visitor opens the tab of any of the six types, **Then** its records are listed in that type's table.
2. **Given** the site table, **When** a visitor reads it, **Then** each site shows its latitude and longitude as columns, and the raw location is not a column.
3. **Given** the interval table or the conductivity table, **When** a visitor reads it, **Then** each row shows the latitude and longitude of its site, and the interval table costs no more queries for more intervals.
4. **Given** a row whose site the visitor may not see, **When** the table is drawn, **Then** its latitude and longitude are empty.
5. **Given** the site list's filters, **When** a visitor narrows by name, environment, exploration method or purpose, country, continent, region, domain, lithology, age or stratigraphy, **Then** only matching sites are listed.
6. **Given** the child list's filters, **When** a visitor opens them, **Then** no filter is offered on a location, a location elevation or uncertainty, the acquisition date or a bookkeeping field.

### US-7 — A developer builds every heat flow table from an empty database — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** an empty PostGIS database, **When** the migrations are applied, **Then** they run without error and build the tables of all eight heat flow models.
2. **Given** the models, **When** the migration state is compared with them, **Then** no model change is unrecorded.

### US-8 — A developer upgrading to a vocabulary release that renamed concepts keeps every stored term — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

The IHFC vocabularies renamed every concept identifier to one style and then made every vocabulary name singular, which moved the address of each concept a record stores.

**Acceptance scenarios**

1. **Given** a record storing a term, or several, under an address the vocabulary has renamed, **When** the migrations run, **Then** the record stores the term under its new address, and an address that was not renamed is left as it is.
2. **Given** a correction storing a status the vocabulary renamed, **When** the migrations run, **Then** it stores the new identifier.
3. **Given** the old concept or vocabulary held by the portal, **When** the migrations run, **Then** it becomes the new one where the new release is not loaded yet, and is dropped where it is.
4. **Given** the renaming migrations applied, **When** they are reversed, **Then** every record holds the address the release before held.

### US-9 — A developer reads a term from the text a person or a file wrote for it — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

The rule is shared by the importer (FS-009) and the forms (FS-004). The concepts the portal holds decide what a term may be ([ADR 0011](../../docs/adr/0011-the-portal-concepts-decide-a-vocabulary-value.md)); the vocabulary sheet inside an upload template is never consulted.

**Acceptance scenarios**

1. **Given** a vocabulary, **When** text naming one of its concepts by label or identifier is read, in any case and with or without square brackets and surrounding spaces, **Then** the concept is returned.
2. **Given** a value the assessment team's completed templates carry, or a spelling the vocabulary has since changed, **When** it is read, **Then** it resolves to the concept that keeps it as a hidden or alternative label.
3. **Given** blank text or `unspecified`, **When** one term is read, **Then** no term is returned.
4. **Given** semicolon-separated text, **When** several terms are read, **Then** each token gives its concept, and a collection, where one is named, limits the terms the text can name.
5. **Given** text naming no concept the portal holds for that vocabulary, even one an upload template's vocabulary sheet lists, **When** it is read, **Then** it is refused with an error naming each unknown token and the vocabulary.

### US-10 — A researcher reads the diagram of the heat flow model in the documentation — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** the documentation is built, **When** the data model page is opened, **Then** the entity relationship diagram renders as a diagram rather than as source text.
2. **Given** the diagram, **When** it is compared with the models, **Then** every model of the portal's own apps is an entity on it, and every relationship it draws, with its cardinality, joins entities it defines.

## Behaviour

### The records

- **Heat flow site** (`HeatFlowSite`, a FairDM sample through fairdm-geo's `GenericHole`, `GeoDepthInterval` and `GenericEarthSample`): name; `location`, the WGS 84 point FairDM declares on every sample; `elevation`, a quantity in metres above mean sea level (metres or feet accepted), the site's only elevation; country, region, continent and domain as free text; the site type (fairdm-geo's site type vocabulary, default unknown); environment (default unspecified); exploration method; exploration purpose, which takes several; azimuth, inclination and `length` (the total measured depth, also `total_depth_MD`); `top`, `bottom` and `vertical_depth` (the total true vertical depth, also `total_depth_TVD`) and `vertical_datum`; lithology, age and stratigraphy. Saving a site sets an unset top to 0 and its bottom to its top plus its vertical depth, so a changed vertical depth is kept.
- **Depth interval** (`HeatFlowInterval`, a FairDM sample through fairdm-geo's `Interval` and `GeoDepthInterval`): `site`, the explicit link to its site, reachable as the site's `intervals` and deleted with it; top, bottom and vertical depth in metres, with the vertical depth worked out from the other two; vertical datum; lithology, age and stratigraphy. Neither "parent" nor "child" names the link, those words being reserved for the relationship between heat flow measurements ([ADR 0001](../../docs/adr/0001-heat-flow-owns-the-model-ghfdb-extracts-it.md)). Validation refuses a bottom that is not below the top.
- **Parent heat flow** (`ParentHeatFlow`, a FairDM measurement on a site): the value in mW/m² (−10⁶ to 10⁶) and its one-sigma uncertainty (0 to 10⁶); the heat production correction flag; a comment; `ghfdb_id`, the record's identifier in the published database, which is set by the portal and never edited; and the quality it inherits from its children (FS-002). Membership of the published database is `ghfdb_id` being set; there is no separate flag. `site` names the site. `children_relevant_first` lists its children, those marked relevant first, the one order they are shown in.
- **Child heat flow** (`HeatFlow`, a FairDM measurement on an interval): the value in mW/m² and its uncertainty, with the parent's limits; the calculation method, which takes several; expedition, platform or ship; `surface_temperature` (°C or K, −10 to 1000), the seafloor or bottom-water temperature of a marine measurement and the ground-surface or mudline temperature of a continental one; the date of acquisition, which may be partial; a comment; `thermal_gradient` and `thermal_conductivity`, the measurements it was calculated from; `parent` and `is_relevant`; `ghfdb_id`; and its scores (FS-002). `is_probe` is true when its interval carries probe metadata.
- **Thermal gradient** (`ThermalGradient`, a FairDM measurement on an interval): the measured gradient in K/km (−10⁵ to 10⁵) and its uncertainty; the corrected gradient and its uncertainty; the temperature method at the top and at the bottom, each taking several, the top from the vocabulary's top collection and the bottom from its bottom collection; shut-in times at the top and bottom in hours (up to 10 000); the correction method at the top and bottom; the number of temperature recordings, greater than 0 where given (a database constraint); the mean temperatures at the top and bottom and their uncertainties (°C or K); and its own score (FS-002).
- **Interval conductivity** (`IntervalConductivity`, a FairDM measurement on an interval): the mean conductivity in W/mK (0 to 100) and its uncertainty; the source, the conductivity location, the method, the saturation state, the pT conditions, the pT function and the averaging strategy, each taking several; the number of determinations behind the mean (up to 10 000); and its own score (FS-002). Validation refuses an uncertainty greater than the value, and a value outside 0.1 to 50 W/mK as unrealistic.
- **Probe metadata** (`ProbeMetadata`, a plain model, one per interval): probe type, which takes several; probe length and penetration in metres (0 to 100); tilt in degrees (0 to 90). It goes with its interval.
- **Correction** (`HeatFlowCorrection`, a plain model on a child): one of nine disturbance types (`IS`, `T`, `S`, `E`, `TOPO`, `PAL`, `SUR`, `CONV`, `HR`), the status of that disturbance and its correction, and a comment. A child holds at most one correction of each type. A type takes the statuses of its own collection in the IHFC `heat-flow-correction` vocabulary (`STATUS_COLLECTIONS`, `valid_statuses`), and saving refuses any other. A correction whose status is unknown is stored with an empty status, valid for every type; "unspecified" is not a status ([ADR 0027](../../docs/adr/0027-an-unspecified-correction-is-stored-with-no-status.md)). The valid combinations are documented in the field map (FS-006).
- Every measurement's `save()` refuses a sample of the wrong type: a parent's sample must be a site, and the sample of a child, gradient or conductivity an interval. The child's links to its gradient and conductivity are foreign keys, so several children may share one, and deleting a gradient or conductivity a child names is refused. Deleting a parent clears its children's link. A child's corrections go with it. A site or interval that measurements are made on is not deleted on its own while they exist, because FairDM restricts that deletion (FairDM FS-013).

### A site is its coordinates

- One site per coordinate pair. Saving or validating a site whose `location` another site holds is refused, with an error naming the pair; validation reports it against the location. The check binds only where a location is set and never against the site itself. It runs in `save()` as well as `clean()`, because neither FairDM base class validates on save, so it holds on every write path the portal has, the import included.
- Coordinates are kept exactly as supplied. The check compares them exactly (`location__equals`), never by proximity, and sites a few metres apart, or differing in the fifth decimal place, are two sites. `HeatFlowSite.point_at` builds the point a site at given coordinates is stored as, for every lookup by coordinates.
- A site is the one record that holds a location. An interval and its measurements are placed at their site and hold none, and a table, export or API response reads their coordinates through the interval's site. FairDM's `location_elevation` and `location_uncertainty` stay empty on every record ([ADR 0023](../../docs/adr/0023-a-site-holds-the-location-and-its-own-elevation.md)).

### One parent per site

- A site has at most one parent, enforced in `ParentHeatFlow.save()` for every write path, the import included. The parent's value is designated by a curator and never calculated or updated by the portal; its quality is inherited from its children and kept current by the portal (FS-002).
- `is_relevant` on a child records whether the child was used in deriving its parent's value: a curatorial statement about how a measurement was used, not a property of it. Several children over one interval are ordinary, each a separate calculation.
- The database holds current state only: one parent per site, with no release or version dimension ([ADR 0007](../../docs/adr/0007-the-portal-database-holds-current-state.md)).

### Vocabularies and reading a term

- A field holding a term stores the concept's address. The IHFC vocabularies are published under `https://w3id.org/ihfc-iugg/vocabularies/` and declared in `project/heat_flow/vocabularies/__init__.py`, fourteen for the fields and `heat-flow-correction` for the correction statuses: `heat-flow-method` (child method), `heat-flow-probe` (probe type), `geographic-environment`, `exploration-method` and `exploration-purpose` (site), `temperature-method` and `temperature-correction` (gradient), and `conductivity-source`, `conductivity-location`, `conductivity-method`, `conductivity-saturation`, `conductivity-condition`, `conductivity-pt-function` and `conductivity-strategy` (conductivity). The site type, lithology and age come from fairdm-geo's vocabularies, and stratigraphy from its stratigraphic units. `sync_vocabularies` loads each from its address with `.ttl` added (FS-013).
- Reading a term (`resolve_term` for one, `resolve_terms` for several, separated by semicolons): the text is trimmed, its square brackets removed and its case ignored (`normalize_vocab_token`), then matched against the concepts the portal holds for the field's vocabulary (`lookup`), by identifier, label, hidden label (the upload template's spellings) or alternative label (a spelling the vocabulary has since changed), in that order of precedence. A field may be limited to one collection of its vocabulary. Blank text and `unspecified` name no term, except that among several terms `unspecified` names the vocabulary's own concept where it has one. Text naming nothing the portal holds raises an error naming each unknown token, the vocabulary and, for one term, the valid options.
- The concepts the portal holds are the authority. A value an upload template's vocabulary sheet permits and the portal does not hold is refused; a value the portal holds and the sheet omits is accepted (ADR 0011). The importer's widgets (FS-009) and the forms' `ConceptTextField` (FS-004) call the same functions, so a term reads the same however it arrives.
- When the IHFC vocabularies renamed concepts and vocabularies, migrations `0009_rename_ihfc_concept_identifiers` and `0010_singular_vocabulary_names` moved every stored address, correction statuses included, and can be reversed.

### Registration, tables and filters

- The six sample and measurement types are registered with FairDM's registry (FairDM [FS-015](https://github.com/FAIR-DM/fairdm/tree/main/specs/015-registering-types)) through `IHFCConfig`, whose `metadata` carries the commission's authority, the citation of Fuchs et al. (2021) with its DOI, and the repository link, inherited by every configuration. Each configuration declares its own description, a field list, its form (FS-004) and serializer (FS-005), and a table or filter set only where the generated one does not serve; it declares nothing the registry does not read. `admin_list_display` sets the administration list's columns, leaving out fields that take several terms. Probe metadata and corrections are edited with their interval and child and are not registered.
- The tables: `HeatFlowSiteTable` lists sites with their latitude and longitude as columns, elevation, geography, length, environment, exploration method and purpose, lithology and age. `HeatFlowIntervalTable` lists intervals with their site's latitude and longitude, top, bottom, vertical depth, lithology and age, and no name column. `IntervalConductivityTable` lists conductivities with their site's coordinates and terms. `HeatFlowTable` and `ThermalGradientTable` list their measurements with the interval's top and bottom. A row's coordinates come from its site (`SiteCoordinatesTable`) and are shown only where the viewer may see that site (`HeatFlowSite.objects.visible_to`, FairDM [FS-008](https://github.com/FAIR-DM/fairdm/tree/main/specs/008-credit-and-access)). The child table also names twelve columns for probe data and corrections that are always empty (https://github.com/ihfc-iugg/ghfdb-portal/issues/248). The parent's table is generated.
- The filters: `HeatFlowSiteFilter` narrows sites by name, environment, exploration method and purpose, country, continent, region, domain, lithology, age and stratigraphy, on top of FairDM's sample filter. `HeatFlowFilter` narrows children by their fields, leaving out bookkeeping fields, the acquisition date and the location fields a measurement here never fills. The other types get generated filter sets. How lists search, sort and filter is FairDM's (FairDM [FS-010](https://github.com/FAIR-DM/fairdm/tree/main/specs/010-finding-records)).

### The diagram

- `docs/data_models/ghfdb-erd.md` carries one Mermaid entity relationship diagram covering every model of the `heat_flow`, `ghfdb` and `review` apps, with FairDM's `Sample`, `SampleIdentifier`, `Measurement` and `Dataset` drawn only where a relationship crosses into them, and no vocabulary join tables or proxies. The documentation build renders it through `sphinxcontrib.mermaid`, and it is the only maintained diagram source. The publication figure beside it (`ghfdb-erd-manuscript.svg`, `.pdf` and its caption) is a separate artefact (https://github.com/ihfc-iugg/ghfdb-portal/issues/147).

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **`heat_flow` holds the whole model, the parent and the relevance flag included, and imports nothing from `ghfdb`** (ADR 0001). The interval's link to its site is an explicit `site` field, never called the parent.
- **A site is its coordinates**, compared exactly, with no rounding, tolerance or merging (ADR 0006). Enforced by the portal in `save()` and `clean()`, because the location lives on FairDM's polymorphic sample table, where a model-level constraint cannot be declared.
- **One parent per site is an application guarantee, not a database constraint**, for the same reason; a partial index would hard-code a content type and work only on PostgreSQL.
- **A site holds the location and its own elevation**; intervals and measurements read theirs through the site (ADR 0023).
- **Several children may share a gradient or a conductivity, and a measurement a child was calculated from cannot be deleted.**
- **The quality fields are the portal's own calculation**, never a supplied code (ADR 0004, FS-002).
- **An unspecified correction is stored with no status** (ADR 0027).
- **Registration is configured where the registry reads**: the commission's credit as `metadata` on a shared base, a component class only where the generated one will not serve, and nothing declared that the registry ignores.
- **The portal's concepts decide what a term may be**; the template's vocabulary sheet is guidance for whoever fills it in (ADR 0011). One reading of a term, in `heat_flow`, serves the importer and the forms.
- **The diagram is Mermaid, rendered in the built documentation**, and replaced the Graphviz sources and frozen images.

## Out of scope

- Calculating the scores, the quality code and the scheme revision, keeping them current, and `refresh_quality`: FS-002.
- The heat flow record pages: FS-003. Editing the records, including the site's location input and choosing a parent's children: FS-004. The records through the API: FS-005.
- The published structure, its column names, the field map and its test, and `GHFDBRelease`: FS-006 and FS-007. Importing an upload template, and the import's own handling of sites, parents and vocabulary columns: FS-009.
- Demo data: FS-011. The factories, concept preloading in the tests and the test layout: FS-012. The portal's settings, the vocabulary sources it declares and the start step that runs `sync_vocabularies`: FS-013.
- What every sample and measurement carries, their pages, lists and editing, credit and access, and their locations and maps: FairDM [FS-007](https://github.com/FAIR-DM/fairdm/tree/main/specs/007-records), FS-008, [FS-009](https://github.com/FAIR-DM/fairdm/tree/main/specs/009-record-pages), FS-010, FS-013, FS-014 and FS-017. The registry itself: FairDM FS-015.
- Matching sites by proximity, which is a judgement about the source literature for data assessment (FS-010), and any release or version dimension on the stored data (ADR 0007).

## Code

- `project/heat_flow/models/parent.py` (`HeatFlowSite`, `point_at`, `_check_location_uniqueness`, `ParentHeatFlow`, `children_relevant_first`), `project/heat_flow/models/child.py` (`HeatFlowInterval`, `HeatFlow`, `is_probe`, `ProbeMetadata`, `HeatFlowCorrection`, `STATUS_COLLECTIONS`, `valid_statuses`, `ScoredMeasurement`, `ThermalGradient`, `IntervalConductivity`), `project/heat_flow/models/__init__.py`
- `project/heat_flow/vocabularies/__init__.py` (`ihfc_vocabulary`, the vocabulary constants, `UNSPECIFIED`, `TEMPERATURE_METHOD_TOP`, `TEMPERATURE_METHOD_BOTTOM`, `term`, `identifier`, `member_uris`, `concepts`, `choices`, `normalize_vocab_token`, `lookup`, `slug`, `resolve_term`, `resolve_terms`)
- `project/heat_flow/config.py` (`IHFCConfig`, `HeatFlowSiteConfig`, `HeatFlowIntervalConfig`, `HeatFlowConfig`, `ThermalGradientConfig`, `IntervalConductivityConfig`, `ParentHeatFlowConfig`), `project/heat_flow/tables.py` (`SiteCoordinatesTable`, `HeatFlowSiteTable`, `HeatFlowIntervalTable`, `IntervalMixin`, `HeatFlowTable`, `ThermalGradientTable`, `IntervalConductivityTable`, `optimise_rows`), `project/heat_flow/filters.py` (`HeatFlowSiteFilter`, `HeatFlowFilter`), `project/heat_flow/apps.py` (`HeatFlowSchemaConfig`)
- `project/heat_flow/migrations/`, among them `0005_parent_child_data_model.py`, `0006_fairdm_0_3.py`, `0009_rename_ihfc_concept_identifiers.py` and `0010_singular_vocabulary_names.py`
- Tests: `tests/test_heat_flow/test_models/`, `tests/test_heat_flow/test_config.py`, `tests/test_heat_flow/test_tables.py`, `tests/test_heat_flow/test_vocabularies.py`, `tests/test_migrations.py`, `tests/test_docs/test_data_model_diagram.py`
- Docs: `CONTEXT.md` (heat flow site, depth interval, parent and child), `docs/data_models/ghfdb-erd.md`, `docs/data_models/ghfdb-conceptual-model.md`, `docs/conf.py` (`sphinxcontrib.mermaid`), and `docs/adr/0001-heat-flow-owns-the-model-ghfdb-extracts-it.md`, `0004-quality-scores-are-computed-by-the-portal.md`, `0006-a-site-is-its-coordinates.md`, `0007-the-portal-database-holds-current-state.md`, `0011-the-portal-concepts-decide-a-vocabulary-value.md`, `0023-a-site-holds-the-location-and-its-own-elevation.md`, `0027-an-unspecified-correction-is-stored-with-no-status.md`
