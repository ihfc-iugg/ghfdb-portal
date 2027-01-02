# GHFDB Field Mapping

This page documents how each field of the community-defined **Global Heat Flow Database structure** relates to tables in the underlying **relational database** and their corresponding **Django models**.

The GHFDB spreadsheet is designed for human readability and ease of data entry, using a single table to represent a variety of concepts—ranging from site-level metadata to specific measurement records. This leads to an incorrect conclusion that all data belongs to a single logical structure within the database. In reality, however, these fields originate from different database tables and models, linked through foreign keys and object relationships defined in Django.

Below is a mapping table that clarifies how each field in the GHFDB spreadsheet corresponds to the actual database tables and Django models used in the FairDM framework. Use this table if you wish to understand how to access specific data using the Django ORM or if you simply wish to understand the underlying structure of the GHFDB data as it is stored in the database.

## Column Descriptions

| Column Name | Description |
| --- | --- |
| **GHFDB Name** | The original field name as it appears in the GHFDB spreadsheet (e.g., `q`, `lat_NS`, `elevation`). |
| **Database Table** | The table the value is actually read from. It is often not the table of the model in "Accessed From": a field inherited from a concrete parent lives in the parent's table, and a many-to-many field lives in its own join table. An em dash means the value is computed rather than stored. |
| **Accessed From** | The Django model used to access the value (e.g., `ParentHeatFlow`, `HeatFlowSite`). This is typically the model from which a queryset would be created. |
| **Accessor** | The Django field name or property used to retrieve the value from the model listed in "Accessed From" (e.g., `value`, `location`, `name`). This can be a direct model field or a related field through a foreign key. |
| **Declared By** | A model that declares the field itself, rather than inheriting it. This matters when "Accessed From" reaches the field through a related object or a base class (e.g., `fairdm.core.Sample`, `fairdm_geo.GenericHole`). |

Every row below is checked against the models by `tests/test_docs/test_field_map.py`: each of
the published columns must appear, and each row must name a model that exists, an accessor that
resolves on it, a model that really declares that accessor, and the table the value is stored in.
Add a column to the published definitions without adding it here and the suite fails, naming it.

## Mapping Table

Fields are grouped by the database model they belong to, following the normalised relational structure.
The GHFDB spreadsheet column name (e.g. `q`, `tc_mean`) is the key for cross-referencing with the
[GHFDB specification](https://doi.org/10.5194/essd-14-2553-2022).

### Site-level Fields (P01–P13) — HeatFlowSite & ParentHeatFlow

`ParentHeatFlow` is the aggregated, quality-controlled heat flow value for a site.
It was previously named `SurfaceHeatFlow` in older versions of this codebase.

| GHFDB Name | GHFDB Ref | Database Table | Accessed From | Accessor | Declared By |
| --- | --- | --- | --- | --- | --- |
| ID\_parent | — | heat\_flow\_parentheatflow | ParentHeatFlow | ghfdb\_id | ParentHeatFlow |
| q | P01 | heat\_flow\_parentheatflow | ParentHeatFlow | value | ParentHeatFlow |
| q\_uncertainty | P02 | heat\_flow\_parentheatflow | ParentHeatFlow | uncertainty | ParentHeatFlow |
| name | P03 | sample\_sample | HeatFlowSite | name | fairdm.core.Sample |
| lat\_NS | P04 | sample\_sample | HeatFlowSite | location (its latitude, `y`) | fairdm.core.Sample |
| long\_EW | P05 | sample\_sample | HeatFlowSite | location (its longitude, `x`) | fairdm.core.Sample |
| elevation | P06 | heat\_flow\_heatflowsite | HeatFlowSite | elevation | HeatFlowSite |
| environment | P07 | heat\_flow\_heatflowsite | HeatFlowSite | environment | HeatFlowSite |
| p\_comment | P08 | heat\_flow\_parentheatflow | ParentHeatFlow | comment | ParentHeatFlow |
| corr\_HP\_flag | P09 | heat\_flow\_parentheatflow | ParentHeatFlow | corr\_HP\_flag | ParentHeatFlow |
| total\_depth\_MD | P10 | heat\_flow\_heatflowsite | HeatFlowSite | length | fairdm\_geo.GenericHole |
| total\_depth\_TVD | P11 | heat\_flow\_heatflowsite | HeatFlowSite | vertical\_depth | fairdm\_geo.GeoDepthInterval |
| explo\_method | P12 | heat\_flow\_heatflowsite | HeatFlowSite | explo\_method | HeatFlowSite |
| explo\_purpose | P13 | heat\_flow\_heatflowsite\_explo\_purpose | HeatFlowSite | explo\_purpose | HeatFlowSite |
| quality\_parent | — | heat\_flow\_parentheatflow | ParentHeatFlow | quality | ParentHeatFlow |
| Country | — | heat\_flow\_heatflowsite | HeatFlowSite | country | HeatFlowSite |
| Region | — | heat\_flow\_heatflowsite | HeatFlowSite | region | HeatFlowSite |
| Continent | — | heat\_flow\_heatflowsite | HeatFlowSite | continent | HeatFlowSite |
| Domain | — | heat\_flow\_heatflowsite | HeatFlowSite | domain | HeatFlowSite |

### Child-level Fields (C01–C49)

#### HeatFlow (child interval heat flow determination)

| GHFDB Name | GHFDB Ref | Database Table | Accessed From | Accessor | Declared By |
| --- | --- | --- | --- | --- | --- |
| ID | — | heat\_flow\_heatflow | HeatFlow | ghfdb\_id | HeatFlow |
| qc | C01 | heat\_flow\_heatflow | HeatFlow | value | HeatFlow |
| qc\_uncertainty | C02 | heat\_flow\_heatflow | HeatFlow | uncertainty | HeatFlow |
| q\_method | C03 | heat\_flow\_heatflow\_method | HeatFlow | method | HeatFlow |
| relevant\_child | C09 | heat\_flow\_heatflow | HeatFlow | is\_relevant | HeatFlow |
| c\_comment | C10 | heat\_flow\_heatflow | HeatFlow | c\_comment | HeatFlow |
| expedition | C20 | heat\_flow\_heatflow | HeatFlow | expedition | HeatFlow |
| water\_temperature | C24 | heat\_flow\_heatflow | HeatFlow | surface\_temperature | HeatFlow |
| q\_date | C38 | heat\_flow\_heatflow | HeatFlow | date\_acquired | HeatFlow |
| quality\_child | — | heat\_flow\_heatflow | HeatFlow | quality | HeatFlow |

#### HeatFlowInterval (depth interval within the borehole)

An interval belongs to a site through `HeatFlowInterval.site`, a foreign key to `HeatFlowSite`.
The site's own fields are reached from a child heat flow as
`sample__heatflowinterval__site__<field>`.

| GHFDB Name | GHFDB Ref | Database Table | Accessed From | Accessor | Declared By |
| --- | --- | --- | --- | --- | --- |
| q\_top | C04 | heat\_flow\_heatflowinterval | HeatFlowInterval | top | fairdm\_geo.GeoDepthInterval |
| q\_bottom | C05 | heat\_flow\_heatflowinterval | HeatFlowInterval | bottom | fairdm\_geo.GeoDepthInterval |
| geo\_lithology | C25 | heat\_flow\_heatflowinterval\_lithology | HeatFlowInterval | lithology | fairdm\_geo.GeoDepthInterval |
| geo\_stratigraphy | C26 | heat\_flow\_heatflowinterval\_age | HeatFlowInterval | age | fairdm\_geo.GeoDepthInterval |
| Ref\_IGSN | C49 | sample\_sampleidentifier | HeatFlowInterval | identifiers | fairdm.core.Sample |

`geo_stratigraphy` carries terms from the geological timescale, which is what `age` holds.
`HeatFlowInterval` also has a `stratigraphy` field, but that one relates to named stratigraphic
units and is not where this column lands. The importer writes the column to `age`.
The export writes `geo_lithology` from `lithology` and `geo_stratigraphy` from `age`, each as the
terms' labels separated by semicolons.

`Ref_IGSN` is a sample identifier rather than a property of the measurement, so it is held on the
interval through the generic identifier relationship FairDM gives every sample. The site carries
the same relationship and can hold an identifier of its own.

#### HeatFlowCorrection (per-disturbance correction flags — C11–C19)

Correction flags are no longer stored as direct Boolean fields on `HeatFlow`.
Each flag is a separate `HeatFlowCorrection` record accessed via `heat_flow.corrections.filter(correction_type=<TYPE>)`.

| GHFDB Name | GHFDB Ref | Database Table | Accessed From | Accessor | Declared By |
| --- | --- | --- | --- | --- | --- |
| corr\_IS\_flag | C11 | heat\_flow\_heatflowcorrection | HeatFlowCorrection | status (type=IS) | HeatFlowCorrection |
| corr\_T\_flag | C12 | heat\_flow\_heatflowcorrection | HeatFlowCorrection | status (type=T) | HeatFlowCorrection |
| corr\_S\_flag | C13 | heat\_flow\_heatflowcorrection | HeatFlowCorrection | status (type=S) | HeatFlowCorrection |
| corr\_E\_flag | C14 | heat\_flow\_heatflowcorrection | HeatFlowCorrection | status (type=E) | HeatFlowCorrection |
| corr\_TOPO\_flag | C15 | heat\_flow\_heatflowcorrection | HeatFlowCorrection | status (type=TOPO) | HeatFlowCorrection |
| corr\_PAL\_flag | C16 | heat\_flow\_heatflowcorrection | HeatFlowCorrection | status (type=PAL) | HeatFlowCorrection |
| corr\_SUR\_flag | C17 | heat\_flow\_heatflowcorrection | HeatFlowCorrection | status (type=SUR) | HeatFlowCorrection |
| corr\_CONV\_flag | C18 | heat\_flow\_heatflowcorrection | HeatFlowCorrection | status (type=CONV) | HeatFlowCorrection |
| corr\_HR\_flag | C19 | heat\_flow\_heatflowcorrection | HeatFlowCorrection | status (type=HR) | HeatFlowCorrection |

##### Valid status per disturbance type (FS-001 US-1)

Each flag takes the statuses of its own collection in the IHFC `heat-flow-correction`
vocabulary, and a status outside that collection is rejected when the correction is saved.
`HeatFlowCorrection.valid_statuses` reads the collection, so the table follows the vocabulary:

| Disturbance type | Valid statuses |
| --- | --- |
| IS (In-situ conditions) | considered-p, considered-T, considered-pT, not-considered |
| T (Temperature) | corrected, drift-corrected, tilt-corrected, uncorrected |
| S (Sedimentation/Subsidence), E (Erosion), TOPO (Topographic), PAL (Paleoclimatic), SUR (Surface/Climatic), CONV (Convection), HR (Heat Refraction) | present-corrected, present-uncorrected, present-insignificant, unrecognized |

The collections are `in-situ`, `instrumental`, `sedimentation`, `erosion`, `topography`,
`paleoclimate`, `transient-surface-temperature`, `convection` and `heat-refraction`. The
collections of the seven effects hold the same four statuses.

A correction with no status is stored with an empty status, which is valid for every
disturbance type and stands for the vocabulary's `unspecified`. The published file writes it as
`-`, and reads `-`, `[unspecified]` or an empty cell as no status.

#### ProbeMetadata (marine probe instrument parameters — C06, C21–C23)

Probe instrument fields were previously stored directly on `HeatFlow`. They are now on a
separate `ProbeMetadata` model linked via a `OneToOneField` to `HeatFlowInterval`.
Access pattern: `heat_flow.sample.probe_metadata.<field>`.

| GHFDB Name | GHFDB Ref | Database Table | Accessed From | Accessor | Declared By |
| --- | --- | --- | --- | --- | --- |
| probe\_penetration | C06 | heat\_flow\_probemetadata | ProbeMetadata | penetration | ProbeMetadata |
| probe\_type | C21 | heat\_flow\_probemetadata\_probe\_type | ProbeMetadata | probe\_type | ProbeMetadata |
| probe\_length | C22 | heat\_flow\_probemetadata | ProbeMetadata | length | ProbeMetadata |
| probe\_tilt | C23 | heat\_flow\_probemetadata | ProbeMetadata | tilt | ProbeMetadata |

#### ThermalGradient (C27–C37)

| GHFDB Name | GHFDB Ref | Database Table | Accessed From | Accessor | Declared By |
| --- | --- | --- | --- | --- | --- |
| T\_grad\_mean | C27 | heat\_flow\_thermalgradient | ThermalGradient | value | ThermalGradient |
| T\_grad\_uncertainty | C28 | heat\_flow\_thermalgradient | ThermalGradient | uncertainty | ThermalGradient |
| T\_grad\_mean\_cor | C29 | heat\_flow\_thermalgradient | ThermalGradient | corrected\_value | ThermalGradient |
| T\_grad\_uncertainty\_cor | C30 | heat\_flow\_thermalgradient | ThermalGradient | corrected\_uncertainty | ThermalGradient |
| T\_method\_top | C31 | heat\_flow\_thermalgradient\_method\_top | ThermalGradient | method\_top | ThermalGradient |
| T\_method\_bottom | C32 | heat\_flow\_thermalgradient\_method\_bottom | ThermalGradient | method\_bottom | ThermalGradient |
| T\_shutin\_top | C33 | heat\_flow\_thermalgradient | ThermalGradient | shutin\_top | ThermalGradient |
| T\_shutin\_bottom | C34 | heat\_flow\_thermalgradient | ThermalGradient | shutin\_bottom | ThermalGradient |
| T\_corr\_top | C35 | heat\_flow\_thermalgradient\_correction\_top | ThermalGradient | correction\_top | ThermalGradient |
| T\_corr\_bottom | C36 | heat\_flow\_thermalgradient\_correction\_bottom | ThermalGradient | correction\_bottom | ThermalGradient |
| T\_number | C37 | heat\_flow\_thermalgradient | ThermalGradient | number | ThermalGradient |

#### IntervalConductivity (C39–C48)

| GHFDB Name | GHFDB Ref | Database Table | Accessed From | Accessor | Declared By |
| --- | --- | --- | --- | --- | --- |
| tc\_mean | C39 | heat\_flow\_intervalconductivity | IntervalConductivity | value | IntervalConductivity |
| tc\_uncertainty | C40 | heat\_flow\_intervalconductivity | IntervalConductivity | uncertainty | IntervalConductivity |
| tc\_source | C41 | heat\_flow\_intervalconductivity\_source | IntervalConductivity | source | IntervalConductivity |
| tc\_location | C42 | heat\_flow\_intervalconductivity\_conductivity\_location | IntervalConductivity | conductivity\_location | IntervalConductivity |
| tc\_method | C43 | heat\_flow\_intervalconductivity\_method | IntervalConductivity | method | IntervalConductivity |
| tc\_saturation | C44 | heat\_flow\_intervalconductivity\_saturation | IntervalConductivity | saturation | IntervalConductivity |
| tc\_pT\_conditions | C45 | heat\_flow\_intervalconductivity\_pT\_conditions | IntervalConductivity | pT\_conditions | IntervalConductivity |
| tc\_pT\_function | C46 | heat\_flow\_intervalconductivity\_pT\_function | IntervalConductivity | pT\_function | IntervalConductivity |
| tc\_number | C47 | heat\_flow\_intervalconductivity | IntervalConductivity | number | IntervalConductivity |
| tc\_strategy | C48 | heat\_flow\_intervalconductivity\_strategy | IntervalConductivity | strategy | IntervalConductivity |

#### References & Review

| GHFDB Name | GHFDB Ref | Database Table | Accessed From | Accessor | Declared By |
| --- | --- | --- | --- | --- | --- |
| publication\_reference | C07 | dataset\_datasetliteraturerelation | Dataset | related\_literature | fairdm.core.Dataset |
| data\_reference | C08 | dataset\_dataset | Dataset | reference | fairdm.core.Dataset |
| Reviewer\_name | — | review\_review\_reviewers | Review | reviewers | Review |
| Reviewer\_comment | — | review\_review | Review | comment | Review |
| Review\_date | — | review\_review | Review | end\_date | Review |

A review records the people who carried it out rather than a single name, so `reviewers` is a
relation to `Person` and a review may name several. `Review` lives in the `review` app; earlier
versions of this page placed it in `heat_flow`.

`Review` also carries a `state` field, tracked through `review.states.States` — not to be confused
with the unrelated `status` field on `HeatFlowCorrection`, below.

### Quality columns

The published database carries the child and parent quality assessments twice, under two pairs of
names. Both pairs read the same stored value.

| GHFDB Name | GHFDB Ref | Database Table | Accessed From | Accessor | Declared By |
| --- | --- | --- | --- | --- | --- |
| Quality\_Code\_Child | — | heat\_flow\_heatflow | HeatFlow | quality | HeatFlow |
| Quality\_Score\_Parent | — | heat\_flow\_parentheatflow | ParentHeatFlow | quality | ParentHeatFlow |

Which of the two pairs the portal should treat as canonical on import and export is still open.
It is tracked in [issue #122](https://github.com/ihfc-iugg/ghfdb-portal/issues/122) along with the
rest of the published column vocabulary.

The portal also stores the scores it calculates on the two measurements a child is made from. These
are not published columns, so they have no GHFDB name and are not in the mapping tables above. See
[Quality scores](guides/quality-scores.md) for how they are reached.

| Field | Model | Database Table | Meaning |
| --- | --- | --- | --- |
| `score` | ThermalGradient | heat\_flow\_thermalgradient | The T-score: the gradient's own score, from 0.1 to 1.2. Null means not determined. Indexed. |
| `score_missing` | ThermalGradient | heat\_flow\_thermalgradient | True when an input the T-score needed was empty. |
| `quality_scheme` | ThermalGradient | heat\_flow\_thermalgradient | The scheme revision the score was calculated under, currently `hfqa_tool 0.2`. |
| `score` | IntervalConductivity | heat\_flow\_intervalconductivity | The TC-score: the conductivity's own score, from 0.1 to 1.2. Null means not determined. Indexed. |
| `score_missing` | IntervalConductivity | heat\_flow\_intervalconductivity | True when an input the TC-score needed was empty. |
| `quality_scheme` | IntervalConductivity | heat\_flow\_intervalconductivity | The scheme revision the score was calculated under, currently `hfqa_tool 0.2`. |

A child stores the scores it calculates from its own value and corrections. None of them can be
edited.

| Field | Model | Database Table | Meaning |
| --- | --- | --- | --- |
| `U_score` | HeatFlow | heat\_flow\_heatflow | The U-score, from the coefficient of variation. Indexed. |
| `T_score` | HeatFlow | heat\_flow\_heatflow | The child's corrected T-score, equal to the toolbox's per-row T for a row that records neither a tilt-corrected temperature correction nor a considered in-situ correction. Null means not determined. Indexed. |
| `T_score_missing` | HeatFlow | heat\_flow\_heatflow | True when an input the corrected T-score needed was empty. |
| `TC_score` | HeatFlow | heat\_flow\_heatflow | The child's corrected TC-score, equal to the toolbox's per-row TC for a row that records neither a tilt-corrected temperature correction nor a considered in-situ correction. Null means not determined. Indexed. |
| `TC_score_missing` | HeatFlow | heat\_flow\_heatflow | True when an input the corrected TC-score needed was empty. |
| `M_score` | HeatFlow | heat\_flow\_heatflow | The M-score, from the product of the corrected T-score and TC-score. Indexed. |
| `quality` | HeatFlow | heat\_flow\_heatflow | The quality code, for example `U2.M3x.-e-PX--`: the U-score, the M-score and the seven perturbation flags. At most 14 characters. |
| `quality_scheme` | HeatFlow | heat\_flow\_heatflow | The scheme revision the scores were calculated under, currently `hfqa_tool 0.2`. |

A parent inherits its scores from its children (see [Quality scores](guides/quality-scores.md),
*What a parent inherits*). None of them can be edited, and inheritance never changes the parent's
`value`.

| Field | Model | Database Table | Meaning |
| --- | --- | --- | --- |
| `U_score` | ParentHeatFlow | heat\_flow\_parentheatflow | The poorest U-score among the children the parent rests on. Indexed. |
| `M_score` | ParentHeatFlow | heat\_flow\_parentheatflow | The poorest M-score among them. Indexed. |
| `quality` | ParentHeatFlow | heat\_flow\_parentheatflow | The inherited quality code, for example `U3.M1x.-E-----`. At most 14 characters. |
| `quality_scheme` | ParentHeatFlow | heat\_flow\_parentheatflow | The scheme revision the inherited scores were calculated under, currently `hfqa_tool 0.2`. |

`M_score` is three characters wide on both, to hold the four grades reached with missing
information (`M1x` to `M4x`). The perturbation flags are the last seven characters of `quality` and
are not stored apart.

#### Removed Fields

The following fields existed in older versions of the data model but have been removed or relocated.

| GHFDB Name | GHFDB Ref | Old Location | Reason Removed | Current Mapping |
| --- | --- | --- | --- | --- |
| Ref\_IGSN | C49 | HeatFlow.IGSN | An IGSN identifies the physical *sample* rather than the heat flow *measurement*, so it belongs on the sample subclass | `HeatFlowInterval.identifiers`, and `HeatFlowSite.identifiers` for a site-level identifier (see above) |
| probe\_penetration | C06 | HeatFlow.probe\_penetration | Probe instrument parameters belong on the interval, not the heat flow measurement | `ProbeMetadata.penetration` (see above) |
| probe\_length | C22 | HeatFlow.probe\_length | Same rationale as probe\_penetration | `ProbeMetadata.length` (see above) |
| probe\_tilt | C23 | HeatFlow.probe\_tilt | Same rationale as probe\_penetration | `ProbeMetadata.tilt` (see above) |
| probe\_type | C21 | HeatFlow.probe\_type | Same rationale as probe\_penetration | `ProbeMetadata.probe_type` (see above) |
| relevant\_child | C09 | HeatFlow.relevant\_child | Renamed for clarity | `HeatFlow.is_relevant` |
| corr\_IS\_flag through corr\_HR\_flag | C11–C19 | HeatFlow.corr\_\*\_flag (Boolean) | Booleans cannot encode correction severity/status; normalised to `HeatFlowCorrection` records | `HeatFlowCorrection(correction_type=<TYPE>).status` |

## HeatFlow ghfdb_id

`HeatFlow.ghfdb_id` is the stable upsert key for GHFDB child imports.

- Type: `PositiveIntegerField`
- Constraints: `null=True`, `blank=True`, `db_index=True`
- Source column: GHFDB spreadsheet `ID`
- Import usage: `GHFDBChildImportResource.Meta.import_id_fields = ("ghfdb_id",)`

> **Note:** The GHFDB spreadsheet uses string-format IDs (e.g. `R24-001588`). Parsing these
> strings into the stored integer is handled by the import resource layer (see FS-009).

For parent imports, the corresponding stable key is `ParentHeatFlow.ghfdb_id`, mapped from
spreadsheet `ID_parent` (e.g. `R24-P000004`).

## Proxy Model Access Patterns

The product layer now uses two proxy models:

- `GHFDBChild` (proxy over `HeatFlow`) for child-row flat/export workflows
- `GHFDBParent` (proxy over `ParentHeatFlow`) for parent-level summary workflows

### GHFDBChild

`GHFDBChild` exposes flattened spreadsheet-like child columns through annotated queryset helpers.

- Flat annotated queryset: `GHFDBChild.objects.as_ghfdb_flat()`
- Export-ready queryset with prefetches: `GHFDBChild.objects.for_export()`

The annotation names are the published column names wherever that is possible, so a flat row can
be read with the spreadsheet in hand. `site_name` is the one that cannot be: `name` is already a
field on the measurement, so the annotation would shadow it. The four geographic annotations carry the
same prefix for consistency with it. They are not published columns: the export resource declares
no geography column, and country, region, continent and domain are portal additions
(`PORTAL_ADDITION_COLUMNS` in `project/ghfdb/constants.py`):

- Child values: `qc`, `qc_uncertainty`, `relevant_child`, `q_date`, `ID_parent`
- Site and location: `site_name`, `lat_NS`, `long_EW`, `elevation`, `environment`,
  `explo_method`, `site_country`, `site_region`, `site_continent`, `site_domain`,
  `total_depth_MD`, `total_depth_TVD`
- Parent values: `q`, `q_uncertainty`, `corr_HP_flag`, `p_comment`
- Interval: `q_top`, `q_bottom`
- Thermal gradient: `T_grad_mean`, `T_grad_uncertainty`, `T_grad_mean_cor`,
  `T_grad_uncertainty_cor`, `T_shutin_top`, `T_shutin_bottom`, `T_number`
- Conductivity: `tc_mean`, `tc_uncertainty`, `tc_number`
- Probe: `probe_penetration`, `probe_length`, `probe_tilt`
- Corrections: `corr_IS_flag`, `corr_T_flag`, `corr_S_flag`, `corr_E_flag`, `corr_TOPO_flag`, `corr_PAL_flag`, `corr_SUR_flag`, `corr_CONV_flag`, `corr_HR_flag`

### GHFDBParent

`GHFDBParent` provides parent-level helpers for child aggregation and parent-scoped admin workflows.

- Parent queryset with computed child counts: `GHFDBParent.objects.with_child_counts()`
  - Adds `total_children`: all linked `HeatFlow` children
  - Adds `relevant_children`: linked children where `is_relevant=True`
- Parent queryset with prefetched children: `GHFDBParent.objects.with_children()`

Admin registration split:

- `GHFDBChildAdmin` (model: `GHFDBChild`) has `GHFDBChildImportResource` and `GHFDBExportResource`
- `GHFDBParentAdmin` (model: `GHFDBParent`) has `GHFDBParentImportResource` only

## Large Export Limits

No export size has been measured. The synchronous XLSX export path holds the whole result in one request.

- `GHFDBExportResource.get_queryset()` should remain memory-conscious and avoid materializing full result sets eagerly.
- For a large export, move the job to a background task (deferred to a future specification).
