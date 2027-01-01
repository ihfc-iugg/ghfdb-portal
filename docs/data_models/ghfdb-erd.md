# GHFDB and Heat Flow Data Models

## Overview

This page holds the entity relationship diagram for the tables behind the Global Heat Flow Database, together with a description of each model and the rules it enforces. It covers the same ground as the [conceptual model](ghfdb-conceptual-model.md), at the level of tables, keys and cardinalities rather than entities.

The structure consists of:

- **Sites** (`HeatFlowSite`): geographic locations where measurements were taken
- **Depth intervals** (`HeatFlowInterval`): the depth range within a site over which a determination applies
- **Parent heat flow** (`ParentHeatFlow`): the aggregated surface heat flow value for a site
- **Child heat flow** (`HeatFlow`): individual determinations with their quality metrics
- **Supporting measurements**: thermal gradient, thermal conductivity, probe metadata and corrections
- **Editorial records**: review progress and published release files

For the mapping between the columns of the published spreadsheet and these models, see
[GHFDB Fields](../ghfdb_fields.md).

## Key Concepts

### Data Hierarchy

The GHFDB implements a two-level structure:

1. **Parent level** (`ParentHeatFlow`): the site-specific heat-flow density at Earth's surface, after aggregating and correcting the child measurements. One parent per site.

2. **Child level** (`HeatFlow`): individual determinations calculated from thermal gradient and conductivity measurements. Several children can contribute to one parent, and each child records whether it was used in that calculation.

A child does not point at its site directly. It hangs off a depth interval, and the interval belongs to the site, so a child reaches its site as `sample.heatflowinterval.site`.

### Quality Scoring

The database implements a quality assurance scheme with two grades and seven flags:

- **U-score** (numerical uncertainty), from the coefficient of variation: U1 excellent, U2 good, U3 ok, U4 poor, Ux not determined
- **M-score** (methodological quality), from the measurement methodology: M1 excellent, M2 good, M3 ok, M4 poor, Mx not determined. An `x` after the grade (M1x to M4x) marks a score reached with missing information
- **Perturbation flags**, seven characters for the corrections S, E, TOPO, PAL, SUR, CONV and HR, written in the order `S E T P V C R`. They are the last seven characters of the quality code, `U.M.FLAGS`

The M-score is built from a T-score on the thermal gradient and a TC-score on the thermal conductivity. The portal stores each measurement's own score on it, and the child's corrected T-score and TC-score on the child. [Quality scores](../guides/quality-scores.md) explains how they are calculated.

## Entity Relationship Diagram

Entities drawn from FairDM — `Sample`, `Measurement`, `Dataset` — are shown only where a
relationship crosses into them, and only with the fields that relationship uses. Vocabulary
relationships are left off: nearly every model has several, and each is a join table onto a shared
concept table, so drawing them would triple the size of the diagram without saying anything about
the heat flow schema. The `Database Table` column of
[GHFDB Fields](../ghfdb_fields.md) names the join table for each of them.

`GHFDBChild` and `GHFDBParent` are also absent. They are proxy models over `HeatFlow` and
`ParentHeatFlow` used by the flat import and export views, and a proxy has no table of its own.

```mermaid
erDiagram
    %% ============================================================
    %% FAIRDM BASE MODELS (context only)
    %% ============================================================

    Sample {
        int id PK "Primary key"
        point location "WGS 84 point, set on a site only"
        string name "Sample or site name"
    }

    SampleIdentifier {
        int id PK "Primary key"
        int sample_id FK "The sample being identified"
        string value "Identifier value, such as an IGSN"
    }

    Measurement {
        int id PK "Primary key"
        int sample_id FK "The sample measured"
        int dataset_id FK "The dataset the measurement belongs to"
    }

    Dataset {
        int id PK "Primary key"
        string reference "Data reference"
    }

    %% ============================================================
    %% SITE AND INTERVAL
    %% ============================================================

    HeatFlowSite {
        int sample_ptr_id PK "Primary key, inherited from Sample"
        decimal elevation "Surface elevation"
        string type "Type of sampling location"
        quantity length "Total measured depth (MD)"
        quantity vertical_depth "True vertical depth (TVD)"
        quantity top "Top of the site interval"
        quantity bottom "Bottom of the site interval"
        quantity azimuth "Borehole azimuth"
        quantity inclination "Borehole inclination"
        string environment "Basic geographical environment"
        string explo_method "Exploration method"
        string country "Country"
        string region "Region"
        string continent "Continent"
        string domain "Geological domain"
    }

    HeatFlowInterval {
        int sample_ptr_id PK "Primary key, inherited from Sample"
        int site_id FK "The site this interval belongs to"
        quantity top "Top depth of the interval"
        quantity bottom "Bottom depth of the interval"
        quantity vertical_depth "True vertical depth"
        string vertical_datum "Vertical datum"
    }

    %% ============================================================
    %% PARENT LEVEL - Surface Heat Flow
    %% ============================================================

    ParentHeatFlow {
        int measurement_ptr_id PK "Primary key, inherited from Measurement"
        quantity value "Surface heat-flow density (mW/m2)"
        quantity uncertainty "Uncertainty, one standard deviation (mW/m2)"
        boolean corr_HP_flag "Heat production correction considered"
        text comment "General comments on the parent level"
        int ghfdb_id "Published parent identifier, the upsert key"
        char U_score "Poorest child U-score (U1-U4, Ux)"
        char M_score "Poorest child M-score (M1-M4, M1x-M4x, Mx)"
        string quality "Inherited quality code, for example U2.M3x.-e-PX--"
        char quality_scheme "Scheme revision of the stored scores"
    }

    %% ============================================================
    %% CHILD LEVEL - Individual Heat Flow Determinations
    %% ============================================================

    HeatFlow {
        int measurement_ptr_id PK "Primary key, inherited from Measurement"
        int parent_id FK "The parent this child contributes to"
        int thermal_gradient_id FK "Temperature gradient used"
        int thermal_conductivity_id FK "Thermal conductivity used"
        quantity value "Heat-flow density (mW/m2)"
        quantity uncertainty "Uncertainty, one standard deviation (mW/m2)"
        string expedition "Expedition, cruise or vessel name"
        quantity surface_temperature "Temperature at the upper boundary of the interval"
        date date_acquired "Date of acquisition"
        boolean is_relevant "Used in the parent calculation"
        char U_score "Numerical uncertainty (U1-U4, Ux)"
        float T_score "Corrected T-score (empty: not determined)"
        boolean T_score_missing "Corrected T-score reached with missing information"
        float TC_score "Corrected TC-score (empty: not determined)"
        boolean TC_score_missing "Corrected TC-score reached with missing information"
        char M_score "Methodological quality (M1-M4, M1x-M4x, Mx)"
        string quality "Quality code, for example U2.M3x.-e-PX--"
        char quality_scheme "Scheme revision of the stored scores"
        text c_comment "General comments on the child level"
        int ghfdb_id "Published child identifier, the upsert key"
    }

    ProbeMetadata {
        int id PK "Primary key"
        int interval_id FK "The interval the probe sampled"
        quantity penetration "Probe penetration depth"
        quantity length "Probe length"
        quantity tilt "Probe tilt angle"
    }

    HeatFlowCorrection {
        int id PK "Primary key"
        int heat_flow_id FK "The measurement corrected"
        string correction_type "IS, T, S, E, TOPO, PAL, SUR, CONV or HR"
        string status "Whether the disturbance was present and corrected"
        text comment "Comment on the applied correction"
    }

    ThermalGradient {
        int measurement_ptr_id PK "Primary key, inherited from Measurement"
        quantity value "Temperature gradient (K/km)"
        quantity uncertainty "Gradient uncertainty (K/km)"
        quantity corrected_value "Corrected gradient (K/km)"
        quantity corrected_uncertainty "Corrected uncertainty (K/km)"
        quantity shutin_top "Shut-in time at the top of the interval"
        quantity shutin_bottom "Shut-in time at the bottom of the interval"
        quantity temperature_top "Absolute temperature at the top of the interval"
        quantity temperature_top_uncertainty "Uncertainty of the top temperature"
        quantity temperature_bottom "Absolute temperature at the bottom of the interval"
        quantity temperature_bottom_uncertainty "Uncertainty of the bottom temperature"
        int number "Number of temperature recordings"
        float score "T-score, the gradient's own score (empty: not determined)"
        boolean score_missing "T-score reached with missing information"
        char quality_scheme "Scheme revision of the stored score"
    }

    IntervalConductivity {
        int measurement_ptr_id PK "Primary key, inherited from Measurement"
        quantity value "Mean thermal conductivity (W/mK)"
        quantity uncertainty "Conductivity uncertainty (W/mK)"
        int number "Number of measurements"
        float score "TC-score, the conductivity's own score (empty: not determined)"
        boolean score_missing "TC-score reached with missing information"
        char quality_scheme "Scheme revision of the stored score"
    }

    %% ============================================================
    %% EDITORIAL RECORDS
    %% ============================================================

    Review {
        int id PK "Primary key"
        int dataset_id FK "The dataset reviewed"
        int literature_id FK "The literature item reviewed"
        int uploaded_by_id FK "Who created this assessment"
        date start_date "Date the review started"
        date end_date "Date the review completed"
        int state "Described, awaiting decision, changes requested or complete"
        int decided_by_id FK "The curator who approved or sent back"
        datetime decided_at "When the decision was made"
        text decision_comment "What the curator said when sending it back"
        text comment "General comment on the review"
    }

    SubmittedFile {
        int id PK "Primary key"
        int review_id FK "The assessment this file was submitted against"
        string file "The completed upload template as supplied"
        int submitted_by_id FK "Who submitted this file"
        datetime submitted_at "When this file was submitted"
        datetime imported_at "When this file's contents were written, if confirmed"
    }

    GHFDBRelease {
        int id PK "Primary key"
        string version "Release version"
        date release_date "Date of release"
        text description "Description of the release"
        string file "The published release file"
    }

    %% ============================================================
    %% RELATIONSHIPS
    %% ============================================================

    %% Inheritance from the FairDM base models
    Sample ||--|| HeatFlowSite : "specialises into"
    Sample ||--|| HeatFlowInterval : "specialises into"
    Measurement ||--|| ParentHeatFlow : "specialises into"
    Measurement ||--|| HeatFlow : "specialises into"
    Measurement ||--|| ThermalGradient : "specialises into"
    Measurement ||--|| IntervalConductivity : "specialises into"

    %% Sample context
    Sample ||--o{ SampleIdentifier : "is identified by"
    Sample ||--o{ Measurement : "is measured by"
    Dataset ||--o{ Measurement : "collects"

    %% Site to intervals and parent
    HeatFlowSite ||--o{ HeatFlowInterval : "contains"
    HeatFlowSite ||--o| ParentHeatFlow : "has one aggregate for"

    %% Interval to the measurements taken over it
    HeatFlowInterval ||--o{ HeatFlow : "is determined over"
    HeatFlowInterval ||--o{ ThermalGradient : "is measured over"
    HeatFlowInterval ||--o{ IntervalConductivity : "is measured over"
    HeatFlowInterval ||--o| ProbeMetadata : "was sampled by"

    %% Parent to children
    ParentHeatFlow ||--o{ HeatFlow : "aggregates"

    %% Child to the values it was calculated from
    ThermalGradient ||--o{ HeatFlow : "is used by"
    IntervalConductivity ||--o{ HeatFlow : "is used by"
    HeatFlow ||--o{ HeatFlowCorrection : "records"

    %% Editorial
    Dataset ||--o| Review : "is reviewed by"
    Review ||--o{ SubmittedFile : "has"
```

## Model Descriptions

### HeatFlowSite

A geographical location where heat flow data has been collected. It extends FairDM's borehole and earth sample models, which themselves extend `Sample`.

**Key Features**

- Holds its coordinates in `location`, a WGS 84 point it inherits from `Sample`. A site is a named location, so its intervals and their measurements hold none of their own and are placed at the site
- `HeatFlowSite.point_at(latitude, longitude)` builds the point a site at a coordinate pair is stored as, from numbers or text. Look a site up with `HeatFlowSite.objects.filter(location__equals=HeatFlowSite.point_at(lat, lon))`: `equals` compares the coordinates exactly, where a plain `location=` compares single-precision bounding boxes and treats points a fraction of a metre apart as one
- The data collection tables show latitude and longitude from the site: `HeatFlowSiteTable` for the site itself, and `HeatFlowIntervalTable` and `IntervalConductivityTable` through the interval's `site`. All three build on `SiteCoordinatesTable`, which shows a site's coordinates only to a viewer who may see that site and otherwise leaves the cells empty
- Tracks both measured depth (`length`) and true vertical depth (`vertical_depth`)
- Categorises the setting through the geographic environment vocabulary
- Carries country, region, continent and domain, each indexed for filtering

**Business Rules**

- A site refuses a coordinate pair already held by another site, checked on both `clean()` and `save()`
- A site may have many depth intervals
- A site may have at most one `ParentHeatFlow`, enforced in that model's `save()`

### HeatFlowInterval

A depth interval within a site's borehole, over which a child determination applies. Like the site it extends `Sample`, so it can carry its own identifiers and be measured directly.

**Key Features**

- Belongs to a site through the `site` foreign key, and the relation is nullable
- Tracks top and bottom depth, vertical depth and vertical datum
- Carries the geological vocabularies: lithology, age and stratigraphic unit
- Is the sample that thermal gradient, thermal conductivity and child heat flow measurements point at

**Business Rules**

- Bottom depth must be at or below top depth, in a downward-positive direction

### ParentHeatFlow

The aggregated surface heat flow for a site: the parent level of the published schema. It was named `SurfaceHeatFlow` in older versions of this codebase.

**Key Features**

- Reaches its site through `Measurement.sample`, and exposes it as the `site` property
- Stores the representative value after all corrections
- `corr_HP_flag` records whether the heat production of the overburden was considered
- `ghfdb_id` is the published parent identifier and the key imports upsert on

**Business Rules**

- Its sample must be a `HeatFlowSite`, and only one parent may exist per site. Both are raised on `save()`
- Quality is inherited from the children, not edited: one child passes its own quality up whether or not it is marked relevant, and several pass the poorest of the relevant ones. `refresh_quality()` calculates it, and saving a parent never does. See [Quality scores](../guides/quality-scores.md)

### HeatFlow

An individual heat flow determination over a depth interval: the child level of the published schema.

**Key Features**

- Calculated from a thermal gradient and a thermal conductivity, each an optional foreign key
- Points at its parent through the nullable `parent` foreign key, and `is_relevant` records whether it was used in the parent's value
- Carries the U-score, the corrected T-score and TC-score, and the M-score, all indexed, and the quality code. Each is calculated by the portal, from the value, the uncertainty, the two measurements and the child's corrections, and cannot be edited. `quality_scheme` records which scheme revision calculated them. See [Quality scores](../guides/quality-scores.md)
- `ghfdb_id` is the published child identifier and the key imports upsert on
- A determination is treated as a marine probe measurement when its interval carries probe metadata

**Business Rules**

- Its sample must be a `HeatFlowInterval`, raised on `save()`
- Each child belongs to at most one parent, through a plain foreign key rather than a junction table

### ProbeMetadata

Instrument parameters for a marine heat flow probe.

**Key Features**

- One record per interval, through a one-to-one foreign key to `HeatFlowInterval`
- Records penetration depth, probe type, length and tilt
- Every field but the interval is optional, so partial records are accepted

**Business Rules**

- Deleted with its interval

### HeatFlowCorrection

One disturbance considered for one child measurement. Corrections are records rather than boolean flags on the measurement, because a boolean cannot express whether a disturbance was recognised, considered or corrected.

**Correction Types**

- **IS**: in-situ pressure and temperature conditions
- **T**: temperature corrections
- **S**: sedimentation and subsidence effects
- **E**: erosion effects
- **TOPO**: topographic effects
- **PAL**: paleoclimatic effects
- **SUR**: surface and climatic effects, such as glaciation or warming
- **CONV**: convection effects
- **HR**: heat refraction effects

**Business Rules**

- At most one record of each type per measurement, enforced by a unique constraint on the pair
- A status that is not meaningful for its type is refused on `save()`. The valid combinations are listed in [GHFDB Fields](../ghfdb_fields.md)
- Indexed by type and by status
- Deleted with its measurement

### ThermalGradient

A temperature gradient measured over a depth interval.

**Key Features**

- Reaches its interval through `Measurement.sample`
- Stores both the measured and the corrected gradient, each with an uncertainty
- Records the temperature method, shut-in time and correction method at the top and bottom of the interval
- `score` is the gradient's own T-score under the toolbox V0.2 scheme, indexed alongside `number`. It is empty when the site's exploration method selects no rules, and `score_missing` and `quality_scheme` record whether an input was empty and which scheme revision calculated it. See [Quality scores](../guides/quality-scores.md)

**Business Rules**

- Its sample must be a `HeatFlowInterval`, raised on `save()`
- The number of temperature recordings must be positive where it is given, enforced by a check constraint

### IntervalConductivity

The mean thermal conductivity over a depth interval.

**Key Features**

- Reaches its interval through `Measurement.sample`
- Records the sample source, where the conductivity data was measured (`conductivity_location`), the determination method, the saturation state and the pressure-temperature conditions
- `score` is the conductivity's own TC-score, calculated from those properties under the toolbox V0.2 scheme. It lies between 0.1 and 1.2, and is empty when the site's exploration method selects no rules. `score_missing` and `quality_scheme` record whether an input was empty and which scheme revision calculated it. See [Quality scores](../guides/quality-scores.md)

**Business Rules**

- Its sample must be a `HeatFlowInterval`, raised on `save()`
- Uncertainty may not exceed the value itself
- Values outside 0.1 to 50 W/mK are refused as unrealistic

### Review

The record of a publication being turned into a dataset through the assessment upload workflow — described, then either awaiting a decision, sent back for changes, or complete.

**Key Features**

- One review per dataset and per literature item, both one-to-one
- Names the people who carried it out through the `reviewers` relation, so a review may have several
- Tracks start and completion dates as partial dates, and its state through `review.states.States`
- Records who created it (`uploaded_by`) and, once decided, who decided it and when (`decided_by`, `decided_at`, `decision_comment`)
- Access to the record and its pages is decided by `review.permissions.is_data_assessor` and
  `review.permissions.is_data_curator`, the only place group membership is tested
- Where a page is open to both roles and cares about nothing finer — the list, the description form
  and the navigation entry — it asks `review.permissions.is_assessment_team_member` instead, which
  answers the same question in one query and reads as the question it is
- The portal's navigation carries a `review.menus.AssessmentMenuItem` (the `assessment_entry`
  instance), visible to either role, which recomputes its badge count of assessments awaiting a
  decision on every request rather than caching it

**Business Rules**

- A start date later than the completion date is refused on `save()`
- Every legal state transition, and who may make it, is enforced by `review.states` rather than by each caller testing field combinations
- The three transitions — `review.states.confirm_upload`, `review.states.approve`,
  `review.states.send_back` — each raise `review.states.IllegalTransition` when the record's current
  state or the acting person is not one the transition allows

**Describing an assessment**

`review.forms.ReviewDescriptionForm` is how a record is created. It collects the publication, the
people who carried out the assessment, the dates, and an optional title that falls back to the
publication's own when left blank. Two things about it are worth knowing before reading the code.

The publication may be chosen from the catalogue or supplied as a CSL-JSON bibliography file, in
which case the form creates the reference (a django-literature `Item`) while validating and links the new record to it. An
assessment can therefore be started for a publication the portal has never seen, without leaving the
page. A file whose DOI or citation key the catalogue already holds is refused instead, so one
publication is never catalogued twice.

The assessor field draws on `Person.objects.real()`, which includes profiles that have never been
claimed. Someone credited with assessing a publication need not hold a portal account, and filtering
this field to account holders would make those people unnameable. Assessors are credited as
contributors on the resulting dataset. They are not granted access to it, which follows
`uploaded_by` alone.

**Checking and confirming an upload**

`review.views.ReviewUploadView` and `review.views.ReviewConfirmView` are the two routes a file
passes through, and neither writes to the assessment's dataset alone. Uploading stores the file as a
`SubmittedFile`, runs `project.ghfdb.importers.import_ghfdb_template` with `check_only=True`, and
renders `project.ghfdb.report.build_report`'s counts and failures in the same response — nothing
reaches the dataset from this route. Confirming re-runs the same reader against the stored file with
`check_only=False`, writing in the transaction it opens, then stamps `SubmittedFile.imported_at` and
runs the matching `review.states` transition. Both routes are open to the assessment's own uploader
or to any Data Curator, decided by `review.permissions.can_manage_upload`.

The assessment's own state is what makes confirming safe to submit twice: a confirmation for an
assessment no longer in `DESCRIBED` or `CHANGES_REQUESTED` is a no-op redirect rather than a second
write, which is also what keeps a stale report from being trusted — confirming always re-checks
rather than replaying the numbers the uploader saw.

A Data Curator's own confirmation makes the dataset public immediately, because `review.states.confirm_upload`
puts the assessment straight into `COMPLETE` for a curator rather than `AWAITING_DECISION`.
`review.views._publish_if_complete` is what writes it: whenever an assessment's state reaches
`COMPLETE`, the dataset's `visibility` is set to `Visibility.PUBLIC` and nothing else is touched.
It is the one path both a curator's confirmation and a curator's approval use.

**Deciding on an assessor's upload**

`review.views.ReviewQueueView`, at `/assessments/queue/`, lists every assessment in
`AWAITING_DECISION` — a Data Curator only, refused to anyone else including the Data Assessor who
uploaded one of the waiting assessments. Each row is rendered by `review/review_queue_item.html`,
naming the publication and the uploader, and carries the approve and send-back forms that post to
`review-decide`.

`review.views.ReviewDecideView`, at `/assessments/<pk>/decide/`, POST only, is how a curator acts on
one. Approving runs `review.states.approve`, then `review.views._publish_if_complete` — the same
mechanism a curator's own confirmation uses — and records `decided_by`/`decided_at`. Sending back
runs `review.states.send_back` instead, leaving the dataset untouched (private), and records the
curator's comment on `decision_comment` alongside the same `decided_by`/`decided_at`. Curators only;
refused to anyone else the same way `ReviewQueueView` is, before `approve`/`send_back` ever get a
chance to raise their own `IllegalTransition` for the same reason. Unlike the upload and confirm
routes, being an assessment's own uploader grants nothing here: an assessor who uploaded the
assessment they are trying to decide on is refused exactly like any other Data Assessor, because
this route is decided by `is_data_curator` alone, never `can_manage_upload`.

A sent-back assessment's comment reaches its uploader on `review.views.ReviewUploadView`, the same
page they return to for a replacement file: `decision_comment` is added to that view's context, and
only while the assessment is still `CHANGES_REQUESTED`, so a stale comment cannot outlive the state
it was about. Nothing already imported is deleted when an assessment is sent back — a replacement
file is a new `SubmittedFile` row, per FS-010 decisions.md, 005's D7.

### SubmittedFile

One completed upload template as supplied, kept against its assessment.

**Key Features**

- A row per submission rather than a field on `Review`, so a file a curator sends back is never overwritten by its replacement
- `Review.current` reads the most recent submission
- Stored at a path scoped to its assessment by `review.models.submission_upload_path`

### GHFDBRelease

A published release of the database: its version, date, description and the file distributed for it. Versions are unique.

## Data Flow

### Creating a Heat Flow Measurement

```mermaid
flowchart TD
    A[Create HeatFlowSite] --> B[Define HeatFlowInterval]
    B --> C[Measure ThermalGradient]
    B --> D[Measure IntervalConductivity]
    C --> E[Create child HeatFlow]
    D --> E
    E --> F[Calculate U-score and M-score]
    F --> G[Create or update ParentHeatFlow for the site]
    G --> H[Inherit quality from the relevant children]
    H --> I[Include in a GHFDBRelease]
```

### Quality Score Inheritance

The parent heat flow quality is inherited from its children:

1. **One child**: the parent takes that child's quality directly, whether or not the child is marked relevant
2. **Several children, some relevant**: the parent takes the poorest U-score and the poorest M-score of the relevant ones, and the flags of the child with the poorest U-score
3. **Several children, none relevant, or no children**: the parent is not determined, `Ux.Mx.-------`

Children marked as not relevant are left out of the calculation when there are several, which is how an outlier or a poor determination is kept in the record without dragging the site's value down. [Quality scores](../guides/quality-scores.md) gives the ranking.

## Database Indices

The following fields are indexed:

- **HeatFlowSite**: `country`, `continent`, `environment`
- **ParentHeatFlow**: `ghfdb_id`, `corr_HP_flag`, `U_score`, `M_score`
- **HeatFlow**: `U_score`, `M_score`, `T_score`, `TC_score`, and `ghfdb_id` through the field's own index
- **HeatFlowCorrection**: `correction_type`, `status`
- **ThermalGradient**: `score`, `number`
- **IntervalConductivity**: `score`, `number`

## Key Constraints

1. **One parent per site**, and its sample must be a site
2. **One correction of each type per child measurement**
3. **One site per coordinate pair**
4. **Positive temperature recordings** on a thermal gradient, where the count is given
5. **Realistic conductivity**, between 0.1 and 50 W/mK, with an uncertainty no larger than the value

## Vocabulary Fields

Many fields draw on controlled vocabularies through django-controlled-vocabularies' `ConceptField` and `MultiConceptField`, which store each term as the address of its concept. Each many-valued vocabulary field has its own join table, named for the model and the field, and those names are listed in [GHFDB Fields](../ghfdb_fields.md). The IHFC vocabularies are published under `https://w3id.org/ihfc-iugg/vocabularies/`, and `manage.py sync_vocabularies` reads each from its address.

`heat_flow.vocabularies` names each one with `ihfc_vocabulary()`, which takes a vocabulary's slug and returns the address it is published under, read in Turtle with `.ttl` added. Code that reads the text a person or an upload template wrote for a term uses `lookup()`, which maps every label and identifier of a vocabulary, in lower case, to its concept, or `resolve_term()` and `resolve_terms()`, which build on it. Each of the three takes an optional `collection`, the address of one of the vocabulary's collections, and then reads only its members, which is how the temperature method at the top and at the bottom of an interval is limited. `member_uris()` returns the addresses of a collection's members, and the correction flags read their statuses from it.

The vocabularies in use include the geographic environment, exploration method and purpose, heat flow determination method, probe type, temperature methods and corrections at the top and bottom of an interval, the conductivity source, location, method, saturation and pressure-temperature conditions, and the lithology and geological timescale terms carried by a site and an interval.

## References

- Fuchs, S., Norden, B., & International Heat Flow Commission. (2021). A new database structure for the IHFC Global Heat Flow Database. *International Journal of Terrestrial Heat Flow and Applications*, 4(1), 1-14.

- Fuchs, S., Beardsmore, G., Chiozzi, P., Espinoza-Ojeda, O. M., Gola, G., Gosnold, W., Harris, R., Jennings, S., Liu, S., Negrete-Aranda, R., Neumann, F., Norden, B., Poort, J., Rajver, D., Ray, L., Richards, M., Smith, J., Tanaka, A., & Verdoya, M. (2023). The Global Heat Flow Database: Update 2023. *GFZ Data Services*. https://doi.org/10.5880/fidgeo.2023.017

- Fuchs, S., Balling, N., & Förster, A. (2023). Quality-assurance of heat-flow data: The new structure and evaluation scheme of the IHFC Global Heat Flow Database. *Geothermics*, 107, 102593.

## See Also

- [The conceptual model](ghfdb-conceptual-model.md) — the entities and the reasoning behind the parent-child split
- [GHFDB Fields](../ghfdb_fields.md) — every published column and the field that holds it
- [Specifications](../development/specifications.md) — the detailed field specifications
