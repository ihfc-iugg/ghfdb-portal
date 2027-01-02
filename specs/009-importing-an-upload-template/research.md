# FS-009 research

Built from:

- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/003-ghfdb-import-export/research.md (R01 to R05 and R07; R06, the export resource, is FS-006's; its header fields were not carried)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/005-assessment-upload-workflow/research.md ("The reader is already built", which is the importer's checking mode; every other section is FS-010's)

Each section below keeps its own numbers. R-, FR- and D-numbers belong to the old specification named in the section's "From" line: 003 (the import and export pipeline, now FS-009 for import and FS-006 for export) and 005 (the assessment upload workflow, now FS-010, whose report builder and checking mode are in FS-009). An R-number in a heading is that research section of 003; R06, on the export resource, is in FS-006's research. FR-016 is the vocabulary normalisation requirement of an April 2026 version of 003's specification, no longer in its file. In the section from 005, FR-009 and FR-012 are 005's requirements, and a D-number names the decision of that number in the file given beside it. Where a section says "this feature", it means the old specification it came from. File paths with line numbers point into the code as it stood when the research was done; [decisions.md](decisions.md) closes with where the code now differs.

## Two resources, and widgets that build related records

From 003.

### R01: Separate vs. Combined Import Resources

#### Decision: **Separate resources** (parent-level + child-level)

The GHFDB spreadsheet is flat: one row per child heat-flow measurement with parent data denormalised across rows. Multiple child rows share the same `ID_parent`. This creates a fundamental tension: the spreadsheet structure doesn't match the relational model hierarchy.

**Two-resource architecture:**

1. **`GHFDBParentImportResource`** — Imports parent-level data: `HeatFlowSite`, `ParentHeatFlow`, and the `Point` (location). Deduplicates automatically — the spreadsheet may have 50 rows with the same `ID_parent` but only one parent record needs to be created/updated.

2. **`GHFDBChildImportResource`** — Imports child-level data: `HeatFlowInterval`, `HeatFlow`, `ThermalGradient`, `IntervalConductivity`, `ProbeMetadata`, and `HeatFlowCorrection`.

#### Advantages over a single combined resource

| Criterion | Combined (monolithic) | Separate (chosen) |
|---|---|---|
| **Testability** | One massive test suite; hard to isolate failures | Each resource has focused, independent tests |
| **Admin workflow** | One import action — simpler UI but no granularity | Two admin import actions; admin can update parent records without touching child measurements |
| **Error isolation** | A parent-level error blocks all child imports | Parent errors are caught and fixed before child import |
| **Performance** | Processes all columns every row even when only updating parent records | Parent import skips child columns entirely |
| **Deduplication** | Must manually deduplicate `ID_parent` in `before_import` | Parent resource naturally deduplicates in `before_import()` |

#### Alternatives considered

- **Single combined resource**: This is the approach in the legacy `resources.py`. Creates a 1,400+ line file with deeply nested logic, fragile and hard to test. Rejected.
- **Three resources (site, interval, child)**: Over-splits. Intervals are tightly coupled to child measurements. Rejected.

### R02: Custom Widget for Creating/Updating Related Models

#### Decision: **`RelatedModelWidget`** — a custom widget that creates/updates related model instances from multiple spreadsheet columns

`ForeignKeyWidget` looks up a related model by a single field. The GHFDB spreadsheet encodes related model data across multiple columns. `RelatedModelWidget` handles this by:

1. Receiving the full row in `clean(value, row=None, **kwargs)`
2. Extracting all mapped columns and validating via `model.full_clean()`
3. Using a `sentinel_column` to skip creation when optional sub-records are absent (e.g., skip `ThermalGradient` when `T_grad_mean` is empty)
4. Storing pending M2M assignments and exposing `set_m2m_relations(instance)` for post-save M2M setting
5. Re-raising `ValidationError` as `ValueError` prefixed with the related model name for django-import-export's error pipeline

## The spreadsheet's layout

From 003.

### R04: GHFDB Spreadsheet Format Handling

#### Decision: **Custom `GHFDBImportFormat`** extending `XLSX` with header row 6 and data starting at row 9

The official GHFDB XLSX template (BUG-004 confirmed):

| Row | Content |
|-----|---------|
| 1 | ID |
| 2 | Obligation |
| 3 | Domain |
| 4 | Quality Relevance |
| 5 | Name (human-readable column name) |
| 6 | **Short Name** ← column headers used by import |
| 7 | Unit labels (skipped) |
| 8 | Allowed range of values (skipped) |
| 9+ | **Data rows** |

Implementation uses `ws.iter_rows(min_row=9)` — any value below 9 reads metadata rows as data.

## Reporting a fault

From 003.

### R03: Error Reporting

#### Decision: **Prefixed `ValueError` in widget `clean()` method**

Error format: `"{RelatedModel}.{field}: {message}"` — e.g., `"ThermalGradient.value: Ensure this value is between -999999 and 999999"`. This surfaces field-level errors from all related models through django-import-export's standard per-row error pipeline without a custom `RowResult` subclass.

## Reading a vocabulary cell

From 003.

### R07: Vocabulary Widget Design

#### Decision: **`ConceptWidget`** and **`MultiConceptWidget`** with FR-016 normalisation

Spreadsheet values use human-readable concept labels (e.g., `"Borehole"`, `"BSR;BHT"`) in potentially bracketed, mixed-case form (e.g., `"[Onshore (continental)]"`). These must be normalised before vocabulary lookup:

```python
def normalize_vocab_token(raw: str) -> str:
    return raw.strip("[]").lower()
```

Normalisation is applied before cache lookup. Error messages preserve the **original** pre-normalisation token text so the user can locate the source of invalid values in the file. Labels in the database are stored in the vocabulary's canonical case.

## Finding the record a row already stored

From 003.

### R05: Upsert Strategy

#### Decision: **Template-aware upsert** — ID-based for official releases, natural-key-based for standard uploads

The standard individual-dataset upload template omits `ID` and `ID_parent` (these are database-level IDs assigned by IHFC maintainers, not provided by individual contributors).

- **When `ID_parent` / `ID` are present**: map to `ParentHeatFlow.local_id` / `HeatFlow.local_id` and use as upsert key
- **When absent (standard template)**: parent upsert uses `lat_NS` + `long_EW`; child upsert uses `lat_NS` + `long_EW` + `q_top` + `q_bottom` + `publication_reference`

`import_id_fields` must reference **always-present** columns (natural keys) — never the optional `ID`/`ID_parent` headers — to avoid django-import-export header-validation failures on standard uploads.

## Checking a file without writing it

From 005.

### The reader is already built

`project/ghfdb/importers.py::import_ghfdb_template(file, dataset)` takes one file and one dataset,
validates the header before opening a transaction, runs the parent pass then the child pass, and
rolls both back if either faults. It returns `GHFDBImportOutcome`, holding the two
`import_export.results.Result` objects.

**The gap**: there is no checking mode. Adding one is a rollback at the end of the existing
transaction, not a second code path. `Result` already carries per-row outcomes and error rows, so
the counts FR-009 asks for and the row-level failures FR-012 asks for are both read off the existing
return value.

**`dry_run=True` is not the route, and this is settled rather than open.**
`specs/004-import-upload-template/decisions.md` D16 records the empirical test:
`import_data()` wraps each resource in its own savepoint and `dry_run=True` rolls that savepoint
back at the end of the same call, before the next pass runs. The child pass resolves its parent
through `ID_parent` and coordinates (`project/ghfdb/resources/child.py:68`,
`child.py:469 _resolve_parent_by_location`), which needs the parent pass's rows visible
mid-transaction. A parent import run with `dry_run=True` leaves zero rows visible to a query issued
immediately afterwards inside the same outer transaction, so a literal dry run would refuse every
file, clean ones included. `transaction.set_rollback(True)` on the way out of the existing
`atomic()` block is the mechanism that works, and `importers.py` already uses it for the error case.
