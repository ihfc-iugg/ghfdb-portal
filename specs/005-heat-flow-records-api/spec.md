# FS-005: Heat flow records through the API

**Serves**: G8 (The GHFDB structure reachable through the API, alongside the relational model's own endpoints), G10 (The map viewer integrated as part of the portal, reading its API and hosted releases and holding no data of its own)

The portal's API serves two things. One is the published GHFDB structure, the flat parent and child shape a reader of the released file expects (FS-007). The other is the portal's own relational model, and that is this feature. Each of the six heat flow record types, a heat flow site, a depth interval, a child heat flow, a thermal gradient, an interval conductivity and a parent heat flow, is served through FairDM's API in a shape designed for heat flow data. The records a reader needs to understand a record come with it: a site brings its parent value and its intervals with the children made over them, and a child brings the gradient and conductivity it was calculated from and its corrections. Every vocabulary term carries its label and the identifier that defines it, every value with a unit names that unit, and every record the portal scores carries its stored scores and the scheme revision they were calculated under. A list gives a short summary of each record and a record's own address gives it whole ([ADR 0025](../../docs/adr/0025-a-heat-flow-type-serves-a-summary-in-a-list-and-the-whole-record-on-its-own.md)). The generated OpenAPI schema describes all of it. Two readers are in view: the map viewer, which reads this API and holds no data of its own, and a researcher scripting against the portal. Addresses, paging, ordering, filtering, writing and who may see a record are FairDM's (FairDM [FS-020](https://github.com/FAIR-DM/fairdm/tree/main/specs/020-the-rest-api), [FS-008](https://github.com/FAIR-DM/fairdm/tree/main/specs/008-credit-and-access)), and a related record served inside another follows the same rule as on its own address. A developer gives each type its shape by naming a declared serializer in its registration.

## User stories

### US-1 — A researcher reads a heat flow site with its parent, its intervals and their children — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a public site with a parent, intervals and children, **When** its own record is requested, **Then** the response carries the whole parent, every interval at the site, shallowest first, and under each interval every child made over it, each whole as the child list gives it.
2. **Given** an interval with two children, **When** the site is read, **Then** both children are listed under that interval, and neither is picked from among them.
3. **Given** a public site with a parent, **When** the site list is requested, **Then** each site carries its position and its parent's `uuid`, `url`, value, uncertainty, quality code and units, and no intervals.
4. **Given** a site with no parent, **When** it is read in the list or on its own, **Then** its parent is `null`, its own record lists no intervals when it has none, and the site is not dropped.
5. **Given** a site whose parent is in a dataset the requester may not see, **When** the site is read in the list or on its own, **Then** its parent is `null`.
6. **Given** an interval or a child at the site in a dataset the requester may not see, **When** the site is read, **Then** that record is absent from the response.
7. **Given** a request with no credentials, **When** a public site is requested, **Then** it is served rather than refused.
8. **Given** a site, **When** it is read, **Then** it carries its type and its own elevation.

### US-2 — A researcher reads a parent heat flow with the children it rests on — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a parent, **When** its own record is requested, **Then** it carries its value, its uncertainty, its U-score, M-score, quality code and scheme revision, its GHFDB id, a reference to the site it describes, and a reference to each of its children with whether that child is marked relevant.
2. **Given** a parent with a child that is not marked relevant, **When** the parent is read, **Then** that child is listed with `is_relevant` false.
3. **Given** a child of the parent in a dataset the requester may not see, **When** the parent is read, **Then** that child is absent from its children.
4. **Given** the parent list, **When** it is requested, **Then** each parent carries its site and its scores, and no children.

### US-3 — A researcher reads a child heat flow with how it was reached — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a child with a thermal gradient and an interval conductivity, **When** its own record is requested, **Then** the gradient and the conductivity are carried whole, each with its own units.
2. **Given** a child with corrections, **When** its own record is requested, **Then** every correction recorded against it is listed with its type and its status, each as a name and a label, and its comment.
3. **Given** a correction recorded as not corrected and a correction type with no record at all, **When** the child is read, **Then** the first is listed with its status and the second is absent, so the two can be told apart. **Given** a correction stored with no status, **When** the child is read, **Then** it is listed with a `null` status.
4. **Given** a scored child, **When** it is read, **Then** it carries its U-score, M-score, T-score and TC-score with their missing-information marks, its quality code and its scheme revision, each equal to the stored value. **Given** a T-score or TC-score not determined, **Then** it is `null`, never zero.
5. **Given** a child, **When** it is read, **Then** it carries its GHFDB id, whether it is marked relevant, its surface temperature and its date of acquisition, each `null` when it has none.
6. **Given** a child, **When** it is read in the list or on its own, **Then** it carries the coordinates of the site it was made at, and a reference to its interval, its parent, its site, its gradient and its conductivity.
7. **Given** a child with no gradient, no conductivity, no parent or no corrections, **When** it is read, **Then** each of those is `null` or an empty list, and the child is not dropped.
8. **Given** a child whose gradient or conductivity is in a dataset the requester may not see, **When** it is read in the list or on its own, **Then** that gradient or conductivity is `null`. **Given** a child whose site the requester may not see, **Then** its coordinates and its site are `null`, and the reference to its interval stays.
9. **Given** a negative heat flow value, **When** the child is read, **Then** it is served as stored.

### US-4 — A researcher reads a thermal gradient, an interval conductivity or a depth interval on its own — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a scored gradient or conductivity, **When** it is read, **Then** it carries its uncorrected score, its missing-information mark and its scheme revision, each equal to the stored value, and a score not determined is `null`.
2. **Given** a gradient, **When** it is read, **Then** it carries the temperatures at its top and its bottom and their uncertainties, each with its unit. **Given** a conductivity, **When** it is read, **Then** it carries its conductivity location terms and its number of determinations.
3. **Given** a gradient or a conductivity used by several children, **When** its own record is requested, **Then** it carries a reference to each child calculated from it the requester may see, and the list carries no children.
4. **Given** an interval with probe metadata, **When** its own record is requested, **Then** it carries the probe metadata with its terms and its units, and a reference to each child, gradient and conductivity made over it the requester may see. An interval with no probe metadata carries `null`, and the interval list carries neither the probe metadata nor the related records.
5. **Given** an interval, a gradient, a conductivity or a parent, **When** it is read in the list or on its own, **Then** it carries the coordinates of the site it is placed at and a reference to that site. **Given** a site the requester may not see, **Then** both are `null`.

### US-5 — A researcher reads terms and units without looking anything up — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a field holding one vocabulary term, **When** the record is read, **Then** the term is an object with its name, its label, its identifier (`uri`) and its vocabulary, never a bare internal number, and an empty field is `null`.
2. **Given** a field holding several terms, **When** the record is read, **Then** each term is its own entry, each with a name, a label, an identifier and a vocabulary, and a field with none is an empty list.
3. **Given** a value with a unit, **When** the record is read, **Then** it is a plain JSON number in the unit the portal stores it in, whatever unit it was entered in, a decimal value included, and a whole-number value is a JSON integer.
4. **Given** any record, **When** it is read, **Then** its `units` names the unit of every quantity it carries, exactly the units its model declares. **Given** an empty value with a unit, **Then** the value is `null` and its unit is still named.
5. **Given** a record nested in another, such as a site's parent, a child's gradient or an interval's probe metadata, **When** it is read, **Then** it carries its own `units`.

### US-6 — A researcher writes a record through the API, and the portal keeps what it works out — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a researcher who may add records to a dataset, **When** they create a site giving a single-term field as the term's name, **Then** that term is stored and the response gives it as a term object. A term may also be given by its identifier, and a name the field's vocabulary does not hold is refused.
2. **Given** a quantity written as a plain number, **When** the record is created, **Then** it is stored in the field's unit and read back as the same number.
3. **Given** a create or an update of a child that supplies scores, a quality code, a scheme revision, a GHFDB id or its relevance, **When** it is accepted, **Then** none of the supplied values is stored, and the child holds what the portal calculates. **Given** the same for a gradient or a conductivity and its score, **Then** it holds the portal's own score.
4. **Given** a write that supplies a value served for reading only, a site's elevation or type, a gradient's temperatures, a conductivity's number of determinations, **When** it is accepted, **Then** the stored value is unchanged.
5. **Given** a write that supplies a site's stratigraphy or the terms of a many-valued field, **When** it is accepted, **Then** they are left unchanged, and the request is not refused for them.
6. **Given** an update of a gradient, a conductivity or a parent, **When** it is sent, **Then** it is saved.

### US-7 — A developer building on the API reads each record's shape in the OpenAPI schema — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** the generated schema, **When** a single-term field is read in it, **Then** it is an object with `name`, `label`, `uri` and `vocabulary`, the vocabulary limited to the field's own, and nullable where the field may be empty.
2. **Given** a many-valued term field, **When** it is read in the schema, **Then** each entry is such an object, and two fields name their own vocabularies.
3. **Given** a record's `units`, **When** it is read in the schema, **Then** it has one property for each quantity of that record, limited to its unit.
4. **Given** a list operation, **When** its item is read in the schema, **Then** it is the type's summary: a site list item has a parent and no intervals, a parent list item no children, a child list item a site and no corrections. A single record's operation is the whole record.
5. **Given** a correction, **When** it is read in the schema, **Then** its type and its status are objects limited to their choices, and the status may be `null` while the type may not. Probe metadata is an object with its units, or `null`.
6. **Given** the schema is generated, **When** it is built, **Then** it emits no component warnings.

### US-8 — A developer gives a heat flow type its API shape with a declared serializer — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** each of the six registrations, **When** the API is built, **Then** its routes are FairDM's generated ones at the type's address, served by the serializer the registration names from `project/heat_flow/serializers.py`.
2. **Given** a full serializer naming a `summary_serializer`, **When** a list is served, **Then** each record in it is given in the summary's shape, and a single record in the full one.
3. **Given** the system checks, **When** they run, **Then** none reports a required field the API cannot accept.

### US-9 — A developer finds that a page costs the same however many records are stored — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** any of the six lists, **When** a page of one record and a page of several are requested, **Then** each costs the same number of database queries.
2. **Given** a single site with more intervals and children, a parent with more children, a child with more corrections, or an interval, gradient or conductivity with more related records, **When** it is requested, **Then** the number of queries does not grow with them.

## Behaviour

### The six routes

- Each type is served at the address FairDM's router gives it under `/api/v1/` (FairDM FS-020): `samples/heat-flow-sites/`, `samples/depth-intervals/`, `measurements/heat-flow/`, `measurements/thermal-gradients/`, `measurements/thermal-conductivities/` and `measurements/parent-heat-flow/`, and a single record at the list address followed by its portal ID. Addresses and identifiers are FairDM's and unchanged by this feature.
- Lists are paged, ordered and filtered as FairDM pages, orders and filters every list, with the records under `results` beside `count`, `next` and `previous`, as on the published-structure routes (FS-007). Filtering stays as FairDM provides it.
- Anyone may read without signing in. A record is served as FairDM decides who may see it (FairDM FS-008): a public, published dataset's records to anyone, and to a signed-in person also the records they are listed on.
- Every record carries what FairDM gives every sample or measurement (its address, its portal page, its portal ID, its name, its dataset and, for a measurement, its sample as a reference, its descriptions, dates, identifiers, keywords and contributors), then the fields below.

### A summary in a list, the whole record on its own

- A list gives each record its summary, and a single record gives the summary and what is related to it. This is where the portal departs from FairDM's default, in which a list item carries the same fields as the record's own address (FairDM FS-020), so that a list page stays small and a single record needs no further request (ADR 0025).

| Type | In a list | Added on its own address |
|---|---|---|
| Heat flow site | its region, borehole, exploration and rock fields, its type and elevation, and its parent's headline: `uuid`, `url`, value, uncertainty, quality code and units | the whole parent; `intervals`, every interval with its `children`, each child as the child list gives it |
| Depth interval | its depths, datum and rock terms, its site and its coordinates | `probe_metadata`; references to its `children`, `thermal_gradients` and `thermal_conductivities` |
| Child heat flow | its value, uncertainty, surface temperature, date of acquisition, method, expedition, comment, scores, GHFDB id and relevance; references to its parent, gradient, conductivity and site; its coordinates | the gradient and the conductivity whole; its `corrections` |
| Thermal gradient | its measured and corrected gradients, temperature methods, shut-in times, temperature corrections, number of recordings, temperatures, score; its site and coordinates | references to its `children` |
| Interval conductivity | its value, terms, conductivity location, number of determinations, score; its site and coordinates | references to its `children` |
| Parent heat flow | its value, uncertainty, heat production correction flag, comment, scores and GHFDB id; its site and coordinates | references to its `children`, each with `is_relevant` |

- A reference is an object with the record's `uuid` and the `url` of its address. A site's intervals are ordered shallowest first; children, corrections and other related lists in the order they were recorded.
- Corrections and probe metadata are served inside the child and the interval they belong to, never as types of their own.

### Related records and who may see them

- A related record is served inside another only where the requester may see it on its own address, by FairDM's visibility rule for API lists (`FairDMVisibilityFilter`), not the rule the record pages use. A record they may not see is left out of a list of related records, never shown as a placeholder, so the list's length gives nothing away, and is `null` where it would be a single value.
- A site and its intervals, or a parent and its children, may sit in different datasets, so each is checked on its own.

### Records placed at a site

- A site is the one record holding coordinates and elevation (FS-001, [ADR 0023](../../docs/adr/0023-a-site-holds-the-location-and-its-own-elevation.md)). An interval, child, gradient, conductivity or parent carries, as `location`, the coordinates of the site it is placed at, read from the site and never stored again, and `site`, a reference to it. Both are `null` when the requester may not see the site, or the interval has no site.
- A child's, gradient's or conductivity's site is the site of the interval it was made over; a parent's is the site it describes. The API serves the stored coordinate and claims nothing more about its precision.

### Terms

- A field holding one vocabulary term gives it as `{name, label, uri, vocabulary}`: the term's identifier within its vocabulary, its label, the address of its concept in the published vocabulary, and the vocabulary's short name, such as `geographic-environment`. A field holding several terms gives a list of them. An empty single term is `null`; an empty many-valued field is `[]`.
- A correction's type and status are Django choices, not vocabulary terms, and are given as `{name, label}`. An empty status, which is how an unspecified correction is stored ([ADR 0027](../../docs/adr/0027-an-unspecified-correction-is-stored-with-no-status.md)), is `null`.
- A site's stratigraphy, a plain relation to stratigraphic units, is given as text.

### Quantities and units

- A quantity is a plain JSON number in the unit its model field is stored in, never a string and never an object, and units are not converted on request ([ADR 0026](../../docs/adr/0026-a-quantity-is-a-number-in-its-stored-unit-and-the-record-names-the-unit.md)). Every record carries `units`, naming the unit of each of its quantities in pint's compact form, whether or not it holds a value: a site's `azimuth` and `inclination` in `deg` and `length` and `elevation` in `m`; an interval's depths in `m`; a child's value and uncertainty in `mW/m²` and surface temperature in `°C`; a gradient's gradients in `K/km`, shut-in times in `h` and temperatures in `°C`; a conductivity's value and uncertainty in `W/mK`; a parent's value and uncertainty in `mW/m²`; probe metadata's penetration and length in `m` and tilt in `deg`. A nested record carries its own `units`.
- The unit text is written from the model's declaration, so it follows the declaration when it changes. The conductivity's `W/mK` is read by a unit library as watts per millikelvin; the stored numbers are right (#306).

### Scores

- Every score is served as stored and read-only: on a child its U-score, M-score, T-score, TC-score, their missing-information marks, its quality code and scheme revision; on a parent its U-score, M-score, quality code and scheme revision; on a gradient or conductivity its score, missing-information mark and scheme revision. A numeric score not determined is `null`. A U-score or M-score not determined is the scheme's own grade, `Ux` or `Mx`. A score calculated under an earlier scheme revision is served with that revision, so a reader can tell. How the scores are calculated is FS-002's.

### Writing

- Writing works as FairDM provides it (FairDM FS-020): who may create or change a record is FairDM's rule. A single-term field takes the term's name or its identifier as a plain string. Every field this feature adds for reading is read-only: the related records, `units`, the scores, quality codes, scheme revisions and GHFDB ids (which the models do not let anyone edit), a child's relevance, surface temperature and date of acquisition, a site's elevation and type, a gradient's temperatures and a conductivity's number of determinations. Many-valued term fields and a site's stratigraphy are read-only too, so a write that supplies them is accepted and leaves them unchanged. A child's relevance is set on its parent's form (FS-004).
- A write's response is built from the record the request filled, so a number or a term name just written reads back the same.
- A child, gradient, conductivity or parent checks the real type of the sample it is placed on, so an update loaded through the API is saved.

### The schema

- The OpenAPI schema describes each term field as a term object limited to its vocabulary, each `units` as an object with one property per quantity limited to its unit, a correction's type and status as objects limited to their choices, and probe metadata as an object or `null`. A list operation is described with the type's summary and a single record with the whole record.

### Documentation

- `docs/guides/heat-flow-records-api.md`, in the documentation's guides beside the published-structure guide, documents each type's shape for a reader outside the portal, with an example request and response, and how the serializers are built.

### For a developer

- Each registration in `project/heat_flow/config.py` names its serializer with `serializer_class` (FairDM [FS-015](https://github.com/FAIR-DM/fairdm/tree/main/specs/015-registering-types)), declared in `project/heat_flow/serializers.py` and built on FairDM's `BaseSampleSerializer` or `BaseMeasurementSerializer`. The routes stay FairDM's generated viewsets; the project registers none of its own.
- All six build on `HeatFlowRecordSerializer`. It maps quantity fields to `QuantityFloatField`, `QuantityDecimalField` and `QuantityIntegerField` (on `QuantityNumber`), single vocabulary fields to `TermField`, many-valued ones to the read-only `TermRelatedField`, and any other relation to read-only text, and adds `UnitsField`. Its `many_init` builds a list as a `HeatFlowListSerializer` of the class's `summary_serializer`, which calls each summary's `prime_context` with the page before serializing it.
- `RequesterVisibility` holds the visibility checks: `narrow` limits a queryset by `FairDMVisibilityFilter`, `mark_visible` asks once for a page, and `can_see` reads the answer from the request's shared context.
- `SitePlacedSerializer` gives the interval, child, gradient, conductivity and parent summaries their `location` (`SiteLocationField`) and `site`, through `site_of`, and prefetches each summary's `site_path`. `HeatFlowSiteSummarySerializer.prime_context` reads the parents of a page of sites in one query. `reference()` writes a record's `uuid` and `url`.
- The full serializers are `HeatFlowSiteSerializer` (with `SiteIntervalSerializer` and `ChildSummaries`), `ParentHeatFlowSerializer`, `HeatFlowSerializer` (with `HeatFlowCorrectionSerializer` and `ChoiceLabelField`), `HeatFlowIntervalSerializer` (with `ProbeMetadataSerializer`), `ThermalGradientSerializer` and `IntervalConductivitySerializer`. A site's list entry gives its parent through `SiteParentSerializer`.
- `project/heat_flow/schema.py` holds the drf-spectacular extensions: `HeatFlowRecordSchema` gives a list operation the summary's component, and `TermFieldSchema`, `TermRelatedFieldSchema`, `UnitsFieldSchema` and `ChoiceLabelFieldSchema` describe the terms, units and choices. `HeatFlowSchemaConfig.ready` imports the module, as drf-spectacular finds extensions by import.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **A list serves a summary and a single record the whole record** (ADR 0025); a single record nests its direct relations whole and refers to anything further away, except that a site carries its children whole.
- **A related record follows the visibility of its own address**, so nesting is never a side door around it.
- **A quantity is a number in its stored unit and the record names the unit** in `units` (ADR 0026); no conversion.
- **A term carries its label and its identifier**, so it is both readable and resolvable.
- **Records placed at a site carry the site's coordinates**, read from the site and not stored again.
- **Writing is not changed by this feature**: what it adds is read-only, and values the portal calculates are never taken from a request.
- **Each type keeps FairDM's route and identifier**, and corrections and probe metadata are not types of their own.
- **Each registration names a declared serializer**, and the routes stay FairDM's generated viewsets.

## Out of scope

- The heat flow records, their vocabularies and how a term is read from text: FS-001. Calculating the scores: FS-002.
- The heat flow record pages: FS-003. Correcting the records on their forms, a child's relevance included: FS-004.
- The published GHFDB structure and which parents are served: FS-006. The published structure through the API, the `ghfdb/parents`, `ghfdb/children` and `ghfdb/flat` routes and the column metadata route: FS-007. The map viewer page: FS-008.
- Importing an upload template: FS-009. When a dataset's records become public: FS-010.
- FairDM's REST API, its router, paging, ordering, filtering, tokens and the rules for writing: FairDM FS-020. Who may see a record: FairDM FS-008. Registering a type and its `serializer_class`: FairDM FS-015. A record's location: FairDM [FS-017](https://github.com/FAIR-DM/fairdm/tree/main/specs/017-locations-and-maps).
- Converting units on request, a unit string a unit library can parse, new filters, and making the many-valued terms writable.

## Code

- `project/heat_flow/serializers.py` (`term`, `TermField`, `TermRelatedField`, `QuantityNumber`, `QuantityFloatField`, `QuantityDecimalField`, `QuantityIntegerField`, `UnitsField`, `ChoiceLabelField`, `SiteLocationField`, `reference`, `RequesterVisibility` with `records`, `shared`, `narrow`, `mark_visible`, `can_see`; `HeatFlowListSerializer`; `HeatFlowRecordSerializer` with `summary_serializer`, `many_init`, `load_related`, `loaded`, `prime_context`, `site_of`, `prime_sites`, `get_site`, `references`, `build_standard_field`, `build_relational_field`; `SitePlacedSerializer` with `site_path`; `SiteParentSerializer`; `HeatFlowSiteSummarySerializer`, `HeatFlowIntervalSummarySerializer`, `HeatFlowSummarySerializer`, `ThermalGradientSummarySerializer`, `IntervalConductivitySummarySerializer`, `ParentHeatFlowSummarySerializer`; `ChildSummaries`, `SiteIntervalSerializer`; `HeatFlowSiteSerializer`, `HeatFlowCorrectionSerializer`, `HeatFlowSerializer` with `nest`, `ProbeMetadataSerializer`, `HeatFlowIntervalSerializer`, `ThermalGradientSerializer`, `IntervalConductivitySerializer`, `ParentHeatFlowSerializer`)
- `project/heat_flow/schema.py` (`HeatFlowRecordSchema`, `TermFieldSchema`, `TermRelatedFieldSchema`, `UnitsFieldSchema`, `ChoiceLabelFieldSchema`)
- `project/heat_flow/config.py` (`serializer_class` on `HeatFlowSiteConfig`, `HeatFlowIntervalConfig`, `HeatFlowConfig`, `ThermalGradientConfig`, `IntervalConductivityConfig`, `ParentHeatFlowConfig`), `project/heat_flow/apps.py` (`HeatFlowSchemaConfig.ready`), `project/heat_flow/models/child.py` and `project/heat_flow/models/parent.py` (the `save` of `HeatFlow`, `ThermalGradient`, `IntervalConductivity` and `ParentHeatFlow`), `project/heat_flow/vocabularies/__init__.py` (`identifier`, `slug`)
- Tests: `tests/test_heat_flow/test_serializers.py`, `tests/test_heat_flow/test_schema.py`, `tests/test_heat_flow/conftest.py` (`full_records`, `site_graph`, `api_schema`, `api_document`, `editor`)
- Docs: `docs/guides/heat-flow-records-api.md`, `docs/index.md`, and `docs/adr/0023-a-site-holds-the-location-and-its-own-elevation.md`, `0025-a-heat-flow-type-serves-a-summary-in-a-list-and-the-whole-record-on-its-own.md`, `0026-a-quantity-is-a-number-in-its-stored-unit-and-the-record-names-the-unit.md`, `0027-an-unspecified-correction-is-stored-with-no-status.md`
