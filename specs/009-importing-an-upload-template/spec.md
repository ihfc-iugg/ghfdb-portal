# FS-009: Importing an upload template

**Serves**: G4 (The data assessment team can add datasets to the portal one at a time), G2 (Faithful two-way translation between that model and the GHFDB structure, so internal queries stay predictable and exports match the published format exactly), G6 (Quality scores computed by the portal and authoritative over anything supplied)

The data assessment team, and the community behind it, fill in the official GHFDB upload template: one spreadsheet per dataset, one row per child heat flow, with the site's and its parent's values repeated on every row at that site. This feature reads a completed copy of that template into one dataset the caller names. The file is recognised by its header, which must be the published template's, with its two misspelled column names corrected. Its rows are grouped into sites by their coordinates, each with the parent value its P-columns give, and the children beneath them with their depth intervals, gradients, conductivities, corrections, probe metadata and IGSN identifiers. A file the portal cannot store is refused whole, before anything is kept, with every fault named by its row and column. The portal's own vocabularies decide what a vocabulary cell may hold (FS-001), never the vocabulary sheet inside the template. Importing a corrected copy of the same file updates what is there. A developer calls the import from code, can run it as a check that writes nothing, and turns its outcome into a report in the template's own column names, which is what the data assessment pages show (FS-010). The two read-only GHFDB changelists in the administration interface also carry an import action, in two layouts, which today refuses every file because it has no way to name a dataset.

## User stories

### US-1 — A developer imports one upload template file into a dataset they name — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** the bytes or an open binary file of a completed upload template and a dataset, **When** `import_ghfdb_template(file, dataset)` is called, **Then** the parent pass writes the sites and their parent values, the child pass then writes the children beneath them, everything belongs to that dataset, and a `GHFDBImportOutcome` holding the two results is returned.
2. **Given** an already-parsed `tablib.Dataset`, **When** it is passed as the file, **Then** it is imported the same way without being read again.
3. **Given** no dataset, **When** the import is called, **Then** nothing is written and the outcome reports an error, even when a dataset exists in the database.
4. **Given** either import resource called directly without `fairdm_dataset`, **When** the import starts, **Then** it refuses with an error saying a dataset must be named.
5. **Given** a private dataset, **When** it is named, **Then** the records are attached to it.
6. **Given** a second dataset in the database, **When** the import names the first, **Then** every site, interval, child, gradient and conductivity it writes belongs to the first.

### US-2 — A member of the data assessment team has their completed template recognised by its header — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a copy of the published template, revision 2026.03, with its two misspelled column names corrected, **When** it is imported, **Then** its header is recognised and every column it carries is either stored, stored on the site as supplied, or accepted without being stored.
2. **Given** a file made from the template as it is distributed today, which carries `tc_pT_fuction` and `Ref_ISGN`, **When** it is imported, **Then** it is refused on its header before any row is read, naming the two columns, and nothing is written.
3. **Given** a file missing a column the template asks for, **When** it is imported, **Then** it is refused, naming the missing column.
4. **Given** a file carrying a column the template does not have, a quality code column such as `quality_child` among them, **When** it is imported, **Then** it is refused, naming the column, and no supplied quality code is stored.
5. **Given** a file that leaves out `ID`, `ID_parent`, `Ref_IGSN`, `igsn`, `Reviewer_name`, `Reviewer_comment` or `Review_date`, **When** it is imported, **Then** it is still recognised.
6. **Given** a file using the revision's `Surface_temperature` column and its four new temperature columns, **When** it is imported, **Then** its header is recognised, and leaving out any of the four temperature columns refuses it.

### US-3 — A developer changing the template's columns is told by the test suite — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** `UPLOAD_TEMPLATE_HEADER_ROW`, **When** the test suite runs, **Then** it is compared with the header row of the template fixture, and any difference fails the suite.
2. **Given** a column of the template that no field reads and that is not accepted without being stored, **When** the test suite runs, **Then** it fails, naming the column.
3. **Given** the template fixture, **When** the test suite runs, **Then** it differs from the published template in exactly the two corrected header cells.

### US-4 — A member of the data assessment team gets the sites and parent values of their file in the dataset — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** an empty dataset and rows covering two coordinate pairs, **When** the file is imported, **Then** two sites exist in that dataset, each with the parent value, uncertainty, comment and heat production correction flag its row gives.
2. **Given** several rows at one coordinate pair, **When** the file is imported, **Then** one site and one parent value are written, from the first of those rows.
3. **Given** a row at a coordinate pair an existing site already holds, **When** the file is imported, **Then** the row joins that site rather than creating a second one, and a parent identifier the row carries is recorded on the site if it has none.
4. **Given** `Country`, `Region`, `Continent` and `Domain`, **When** the file is imported, **Then** they are stored on the site exactly as supplied.
5. **Given** the exploration purpose, **When** the file is imported, **Then** the site carries those terms.
6. **Given** `ID` and the reviewer columns, **When** the file is imported, **Then** they are accepted, not stored, and not an error.
7. **Given** a row that names a site and leaves its latitude, its longitude or both empty, **When** the file is imported, **Then** it is refused, naming the row and the empty columns.
8. **Given** a latitude outside -90 to 90 or a longitude outside -180 to 180, **When** the file is imported, **Then** it is refused, naming the row, the column and the value; a coordinate on the limit is accepted.
9. **Given** a site name the spreadsheet holds as a number, **When** the file is imported, **Then** it is read as text.
10. **Given** a site that already has a parent value, **When** a file gives it a second, **Then** the file is refused.
11. **Given** a row with a parent identifier, **When** the file is imported, **Then** the parent value is named by it; without one, by its site's name.
12. **Given** a row with a location or a parent value and no site name, **When** the file is imported, **Then** it is refused, naming the row and the `name` column.

### US-5 — A member of the data assessment team gets the children of their file beneath their sites — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** rows describing more than one child at one coordinate pair, **When** the file is imported, **Then** each child exists beneath that site with a depth interval of its own.
2. **Given** children carrying gradient, conductivity, correction and probe columns, **When** the file is imported, **Then** each value is stored against its own child.
3. **Given** a site whose parent value rests on some of its children, **When** the file is imported, **Then** `relevant_child` marks exactly those children.
4. **Given** a child row, **When** it is imported, **Then** its parent is found by `ID_parent` when the row carries one, and otherwise by the row's coordinates.
5. **Given** a row with a mean temperature gradient, whether the spreadsheet holds it as text or a number, **When** it is imported, **Then** a gradient is stored with the row's gradient columns and its four absolute temperature columns; without a mean gradient no gradient is stored, and the four temperatures are not stored either.
6. **Given** a row with a mean conductivity, **When** it is imported, **Then** a conductivity is stored with the row's conductivity columns; without one, none is.
7. **Given** a value in `Surface_temperature`, **When** the file is imported, **Then** it is stored on the child, for a marine reading and a continental one alike.
8. **Given** `geo_stratigraphy` and `geo_lithology`, **When** the file is imported, **Then** they are stored as the interval's geological age and lithology.
9. **Given** a child row, **When** it is imported, **Then** the child carries a correction of each of the nine types, each with the status its cell names by key, label or the shorthand `Yes`, and with no status for a `-`, an `[unspecified]` or an empty cell.
10. **Given** a probe type, penetration, length or tilt, **When** the file is imported, **Then** probe metadata is stored for the child's interval, with the probe type as the terms of the probe type vocabulary the cell names; with none of the four, none is. A probe type that is not a term of the vocabulary, or a penetration, length or tilt that is not a number, is a fault on its row, naming the column.
11. **Given** a `Ref_IGSN` value (or the 2024 release's `igsn`), **When** the file is imported, **Then** it is stored as the IGSN identifier of the child's interval; a `-` or an empty cell stores none, a malformed value is a fault on its row, and two intervals in one file claiming the same IGSN refuse the file.
12. **Given** a file that has been imported, **When** the import ends, **Then** every gradient, conductivity, child and parent it wrote carries its quality scores (FS-002), each calculated once.

### US-6 — A member of the data assessment team has a file the portal cannot store refused whole, with every fault named — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a file with faults on two widely separated rows, **When** it is imported, **Then** both are reported, each with its row and column, and nothing from the file is written.
2. **Given** a file whose later row carries a value the model cannot store, **When** it is imported, **Then** the earlier rows are not written either.
3. **Given** a file with no fault, **When** it is imported, **Then** nothing is reported and every row is written.
4. **Given** a row leaving a mandatory value such as `qc` empty, **When** it is imported, **Then** the file is refused, naming the row and the column.
5. **Given** a date of acquisition written as a month without its leading zero, **When** the file is imported, **Then** it is refused on that row.

### US-7 — A member of the data assessment team has their vocabulary cells checked against the portal's own vocabularies — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

[ADR 0011](../../docs/adr/0011-the-portal-concepts-decide-a-vocabulary-value.md). How a term is read from text is FS-001's.

**Acceptance scenarios**

1. **Given** a value the portal holds no term for, **When** the file is imported, **Then** it is refused, naming the row, the column and the value.
2. **Given** such a value in a column that takes several terms, `q_method` and `tc_method` among them, **When** the file is imported, **Then** it is refused in the same way.
3. **Given** a value the template's vocabulary sheet lists but the portal does not hold, **When** the file is imported, **Then** it is refused.
4. **Given** a value the portal holds but the template's sheet does not list, **When** the file is imported, **Then** it is accepted.
5. **Given** any file, **When** it is imported, **Then** its vocabulary sheet is never opened.
6. **Given** a term written in brackets, in another case, or by its identifier rather than its label, **When** the file is imported, **Then** it is matched, and a refusal quotes the cell as written.
7. **Given** `[unspecified]` in a column that takes several terms, **When** the file is imported, **Then** the vocabulary's own `unspecified` term is stored where it has one; an empty cell stores no term; in a single-term column and in the date of acquisition, `[unspecified]` reads as no value.
8. **Given** `surface` as the bottom temperature method, **When** the file is imported, **Then** it is refused, naming the row and the column.
9. **Given** a number in a vocabulary column, **When** the file is imported, **Then** it is refused as a value the vocabulary does not hold.

### US-8 — A member of the data assessment team imports a corrected copy of the same file and the records are updated — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a dataset already holding a file's contents, **When** the same file is imported again, **Then** the number of sites, parent values and children is unchanged.
2. **Given** that dataset, **When** the file is imported again without `ID` and `ID_parent`, **Then** the existing site and parent value are found and updated rather than new ones inserted.
3. **Given** that dataset, **When** a copy with one child's depth interval corrected is imported, **Then** that child is updated in place and nothing is duplicated.
4. **Given** two children at one site with the same publication reference, **When** the file is imported twice, **Then** they stay two children.
5. **Given** two rows at one site with different publication references, **When** the file is imported twice, **Then** they stay two children.
6. **Given** rows carrying `ID` and `ID_parent`, **When** the file is imported again with a value changed, **Then** the records with those identifiers are updated.
7. **Given** a file without `ID` and `ID_parent`, **When** it is imported, **Then** no made-up identifier is stored in a child's or parent value's identifier or shown in place of one.

### US-9 — A developer checks a file without writing it — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a clean file covering several sites, **When** `import_ghfdb_template(file, dataset, check_only=True)` is called, **Then** no fault is reported and nothing is written.
2. **Given** the same call, **When** its outcome is read, **Then** it says what the file would have created.
3. **Given** a file with a fault, **When** it is checked, **Then** the fault is reported and nothing is written.
4. **Given** a check, **When** it runs, **Then** neither import resource is called with `dry_run=True`.
5. **Given** a call that does not pass `check_only`, **When** it runs, **Then** the file is written.
6. **Given** a check followed by an import, **When** both have run, **Then** the check stored no score and the import's records carry theirs.

### US-10 — A developer turns an import's outcome into a report in the template's own terms — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** the outcome of an import or a check, **When** `build_report(outcome)` is called, **Then** the report counts sites created and updated and children created and updated separately.
2. **Given** a refused vocabulary value, **When** the report is built, **Then** its failure carries the row and the template's column name.
3. **Given** an empty mandatory value, **When** the report is built, **Then** the failure names the template's column, never the model field behind it.
4. **Given** a refused value in a single-term or a several-term vocabulary column, **When** the report is built, **Then** the failure names the value and the vocabulary.
5. **Given** a fault inside a related record, or a child whose parent failed to import, **When** the report is built, **Then** no model name appears in the failure.
6. **Given** several faults, **When** the report is built, **Then** all of them are listed, in row order.

### US-11 — A member of the data assessment team opens the import page of a GHFDB changelist in the administration interface — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a staff user holding the add permission on the child or parent proxy, **When** they open that changelist's import page, **Then** it renders.
2. **Given** a staff user with view permission only, **When** they open either import page, **Then** they are refused.
3. **Given** an anonymous visitor, **When** they open an import page, **Then** they are sent to sign in.
4. **Given** either import page, **When** the format choice is read, **Then** it offers "GHFDB Official Template", reading data from row 9, and "GHFDB Simple Template", reading data from row 7, both with the header on row 6.
5. **Given** the child changelist's import page, **When** its resource is read, **Then** it is the child import resource; the parent changelist's is the site import resource.
6. **Given** a file submitted on either import page, **When** it is read, **Then** it is refused because the page names no dataset, and nothing is written.

### US-12 — A member of the data assessment team reads an import preview in the template's column order — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** the child import resource, **When** its preview columns are listed, **Then** they follow the published column order, mixed-case names such as `T_grad_mean` and `lat_NS` included.
2. **Given** the site import resource, **When** its preview columns are listed, **Then** they follow the published parent column order.
3. **Given** a file without `ID` and `ID_parent`, **When** it is previewed, **Then** those columns show no made-up identifier.

## Behaviour

### Calling the import

- `import_ghfdb_template(file, dataset, check_only=False)` in `project/ghfdb/importers.py` is the one entry point. It reads raw bytes or a binary file with `GHFDBImportFormat`, or takes a `tablib.Dataset` as given, and checks the header before it opens a transaction. It then runs `GHFDBParentImportResource` and `GHFDBChildImportResource` inside one transaction, each on its own copy of the rows, because the parent pass deletes repeated rows from its copy and the child pass needs every row. Both get the dataset as `fairdm_dataset`, which every resource hook reads.
- When either pass reports a fault, or when `check_only` is set, the transaction is rolled back on the way out with `transaction.set_rollback(True)`. Neither pass is run with `dry_run=True`: a resource's own dry run rolls its rows back before the next pass starts, and the child pass finds its parents among the rows the parent pass has just written.
- `GHFDBImportOutcome` holds the parent result and the child result. Its `has_errors()` is true when either holds a row error or a validation error.
- Both resources refuse to start without `fairdm_dataset` ([ADR 0013](../../docs/adr/0013-an-import-is-told-which-dataset-it-writes-to.md)). Nothing looks a dataset up, so a private dataset is written to like a public one. Who may import into which dataset is decided by the caller: the data assessment pages (FS-010).
- The import is synchronous and runs inside the request that calls it.

### The template and its header

- `GHFDBImportFormat` reads the sheet named "data list": the header from row 6, data from row 9, skipping the identifier, obligation, domain, quality relevance and name rows above the header and the unit and allowed-range rows below it. `GHFDBSimpleImportFormat` reads the header from row 6 and data from row 7. Every row after the header rows is read, so the template's numbered empty rows are read as rows too (https://github.com/ihfc-iugg/ghfdb-portal/issues/245), and a workbook without a "data list" sheet or one that cannot be opened raises an error the caller has to handle (https://github.com/ihfc-iugg/ghfdb-portal/issues/247).
- `UPLOAD_TEMPLATE_HEADER_ROW` in `project/ghfdb/constants.py` is the header row of the published template, revision 2026.03 (DOI 10.5880/fidgeo.2025.042), in the template's order: 74 columns, with `tc_pT_function` and `Ref_IGSN` written correctly. `validate_official_header` refuses a header that lacks a column of `REQUIRED_TEMPLATE_COLUMNS` or carries one outside `RECOGNISED_TEMPLATE_COLUMNS`, naming both lists and quoting the header read. `OPTIONAL_TEMPLATE_COLUMNS` are `ID`, `ID_parent`, `Ref_IGSN`, `igsn` and the three reviewer columns. The cell "Short Name" at the start of row 6 is ignored, and column order is not checked.
- The two published misspellings, `tc_pT_fuction` and `Ref_ISGN` (`REJECTED_MISSPELLED_COLUMNS`, FS-006), are refused by the same rule as any column the template does not carry ([ADR 0003](../../docs/adr/0003-misspelled-published-columns-are-corrected-and-rejected.md)). The template distributed today still carries both, so a file made from it is refused until the template is corrected upstream. So is any column the release format adds, the quality codes among them (FS-002).
- What refuses a file is a header that is not the template's, a value the model cannot store, a vocabulary value the portal holds no term for, or an empty mandatory value. The template's obligation row and allowed-range row are never read ([ADR 0012](../../docs/adr/0012-what-refuses-an-uploaded-file.md)), and no revision marker is looked for: a revised template is detected by a header that no longer matches.
- The submission template and the published release are separate column lists. `TEMPLATE_ONLY_COLUMNS` names the template's `Surface_temperature` and its four absolute temperature columns, which the published structure does not carry; `ACCEPTED_UNSTORED_COLUMNS` names `ID` and the three reviewer columns. The published column names themselves are FS-006's.
- `tests/fixtures/official_upload_template.xlsx` is the published 2026.03 template with the two misspelled header cells corrected and nothing else changed. `tests/test_ghfdb/test_constants.py` checks it against the published copy at `docs/constitution/references/data_upload_template.xlsx`, checks `UPLOAD_TEMPLATE_HEADER_ROW` against it, and checks that every template column is read or accepted.

### Sites and parent values

- `GHFDBParentImportResource` writes a `ParentHeatFlow` from `q`, `q_uncertainty` (mW/m²), `p_comment` and `corr_HP_flag`, and its `HeatFlowSite` through `ParentWidget`: `name`, `environment`, `explo_method`, `elevation`, `total_depth_MD` and `total_depth_TVD` (as the site's length and vertical depth), the four geography columns as supplied, `explo_purpose`, and the location from `lat_NS` and `long_EW`. `ID_parent` becomes the parent's `ghfdb_id`. Every other column is declared and not read.
- Rows are reduced to the first row for each `ID_parent`, or for each coordinate pair as written in the cell where there is none. A later row at the same site is passed over without being compared with the first (https://github.com/ihfc-iugg/ghfdb-portal/issues/244). The passed-over rows stay in the dataset, so a fault the parent pass finds is reported against the row's place in the file.
- A site is found by its exact location first, then by `ID_parent` as its `local_id`, and created only when neither finds one ([ADR 0006](../../docs/adr/0006-a-site-is-its-coordinates.md)). The lookup reaches sites in every dataset, so a row can update a site and parent value another dataset holds (https://github.com/ihfc-iugg/ghfdb-portal/issues/243). A found site takes the row's values; a site found by its location records the row's `ID_parent` as its `local_id` when it has none.
- A row with a value in `lat_NS`, `long_EW` or `q` and no site name is a fault naming the `name` column, since the site would have no name to be shown or found by. A row with none of the three carries no site.
- A row naming a site needs both coordinates, within -90 to 90 and -180 to 180. A site name held as a number is read as text.
- A parent value is named by its `ID_parent`, or by its site's name. A site's single parent is FS-001's rule, enforced on every write.

### Children

- `GHFDBChildImportResource` writes a `HeatFlow` from `qc`, `qc_uncertainty`, `relevant_child` (`is_relevant`), `c_comment`, `expedition`, `Surface_temperature` (`surface_temperature`, °C), `q_date` (`date_acquired`, read by `AcquisitionDateWidget`) and `q_method`, with `ID` as its `ghfdb_id`. It finds its parent by `ID_parent` (`ForeignKeyWidget` on `ghfdb_id`) or, where the row has none, by the site at the row's exact location (`_resolve_parent_by_location`).
- For each row it builds and saves a new `HeatFlowInterval` at the parent's site from `q_top` and `q_bottom`, with `geo_lithology` as its lithology and `geo_stratigraphy` as its geological age (`IntervalWidget`); a `ThermalGradient` from the `T_grad_*`, `T_method_*`, `T_shutin_*`, `T_corr_*`, `T_number` and the four absolute temperature columns when `T_grad_mean` holds a value (`GradientWidget`); and an `IntervalConductivity` from the `tc_*` columns when `tc_mean` holds one (`ConductivityWidget`). A number in either of those two cells counts as a value. An import of the same rows builds new intervals, gradients and conductivities each time, leaving the earlier ones behind (https://github.com/ihfc-iugg/ghfdb-portal/issues/246).
- `_create_corrections` writes the nine `HeatFlowCorrection` rows of `CORRECTION_COL_MAP`, updating any that exist. A cell is read by its status key, its published label (read as a vocabulary cell is) or `Yes`, `1` or `true` for present and corrected. A `-`, an `[unspecified]` or an empty cell stores no status ([ADR 0027](../../docs/adr/0027-an-unspecified-correction-is-stored-with-no-status.md)). A status outside the correction type's own collection, and a cell that matches nothing, also store no status today rather than refusing the file; whether they should refuse it, as other vocabulary cells do, is an open question.
- `_create_probe_metadata` writes `ProbeMetadata` for the interval when `probe_type`, `probe_penetration`, `probe_length` or `probe_tilt` holds a value. The three measurements are read by `QuantityWidget`, and `probe_type` by `MultiConceptWidget` on the probe type vocabulary, so a value that is not a number, or a term the vocabulary does not hold, is a fault naming the column.
- `_create_igsn_identifier` stores `Ref_IGSN`, or `igsn` where `Ref_IGSN` is blank, as the interval's `SampleIdentifier` of type IGSN, validated by FairDM's own check. `is_blank_cell` treats `-`, empty and whitespace as no value. An existing identifier with that value is moved to the row's interval, so importing the same file again keeps one identifier; a second interval in the same file claiming the value is a fault naming it.
- `publication_reference` is not stored; it is part of how a child without an identifier is found again. `data_reference`, `total_depth_MD`, `total_depth_TVD`, `lat_NS`, `long_EW` and `corr_HP_flag` are declared on the child resource and read only by the parent pass.
- Quality scores are not recalculated row by row: the child resource collects every record it writes inside `Recalculation.deferred()` and recalculates each once when the import ends, inside the transaction, so a refused file or a check leaves no score behind (FS-002).
- Every record is attached to the named dataset.

### Faults

- Each pass collects every fault in the file rather than stopping at the first: a widget or hook raises `ValueError` for a cell it cannot store, which becomes a row error, and `Meta.clean_model_instances` makes each row's record validated with `full_clean()`, so an empty mandatory value is reported against its field. `ExcludeFieldsSetAfterValidation` leaves `sample`, `dataset` and `name` out of that validation, because the resources set them after it runs; both resources set `name` on every row.
- A fault raised while a many-to-many relation is set after the row is saved is raised through the same row handling, so a refused term in a several-term column refuses the file like any other.
- A widget names the column in its message where it can (`Column 'q_method': …`); `RelatedModelWidget` prefixes the model it was building, which the report removes.

### Vocabularies

- `ConceptWidget` and `MultiConceptWidget` read a cell with FS-001's `resolve_term` and `resolve_terms`: by label, identifier, hidden or alternative label, ignoring case, brackets and surrounding spaces, against the concepts the portal holds. The template's vocabulary sheet is never opened.
- In a several-term column, `[unspecified]` stores the vocabulary's own `unspecified` concept where it has one and is dropped where it has none; an empty cell stores no term. In a single-term column `[unspecified]` reads as no value, and so does it in `q_date`.
- `T_method_bottom` accepts only the bottom collection of the temperature method vocabulary, so `surface` is refused there.

### Finding a record again

- With `ID` or `ID_parent`, a child or parent value is matched by its `ghfdb_id`. The resources add the two columns, empty, when a file leaves them out, so the library's check on its identifying columns passes.
- Without `ID_parent`, a parent value is the one at the site at the row's exact location. Without `ID`, a child is the one whose name is its natural key: latitude, longitude, publication reference in lower case and the row's position in the file, as `lat:lon:reference:row`, and a new child is named by that key ([ADR 0014](../../docs/adr/0014-a-determination-without-an-identifier-is-its-row.md)). Correcting a depth interval therefore updates the child; inserting, removing or reordering rows ahead of it does not find it. Coordinates are compared as written, so `48.12345` and `48.12346` are two sites. The child lookup reaches every dataset (https://github.com/ihfc-iugg/ghfdb-portal/issues/243).
- No made-up key is stored in an identifier field.

### Checking and reporting

- `check_only=True` runs both passes for real and always rolls the transaction back. It is what the data assessment pages use to show a file's report before it is confirmed ([ADR 0018](../../docs/adr/0018-an-upload-is-checked-before-it-is-written.md), FS-010).
- `build_report(outcome)` in `project/ghfdb/report.py` returns a `GHFDBImportReport`: `sites_created`, `sites_updated`, `determinations_created`, `determinations_updated` and `failures`, a tuple of `RowFailure` (`row_number`, `column`, `reason`) sorted by row, with `has_failures`. Row numbers are the library's, counting data rows from 1.
- A failure from a row error takes its column from the message (`Column '…'`, or a leading `column: `); one from model validation maps the field to the template column through the resource's own field declarations. `_sanitize_reason` cuts a message down to its `Column '…'` part, dropping the model name a related widget adds, and replaces Django's "matching query does not exist" with a sentence pointing to the row's other problem. A failure whose column cannot be found has an empty column.

### The import in the administration interface

- `GHFDBChildAdmin` and `GHFDBParentAdmin` (FS-006) carry django-import-export's import action. The child changelist imports with `GHFDBChildImportResource`, the parent changelist with `GHFDBParentImportResource`, both offering `GHFDBImportFormat` and `GHFDBSimpleImportFormat`. `has_import_permission` grants the page only to staff holding the proxy's add permission.
- Neither page has a way to name a dataset. The library's first step imports the file as a dry run without `fairdm_dataset`, so the resource refuses at once and the page shows that error; the preview and the confirmation step are never reached. `GHFDBParentAdmin.process_dataset` would hand the file to `import_ghfdb_template` with no dataset. Whether these actions stay now that release files are no longer read in is an open question.
- The preview the library would show lists the resources' fields in template order: `GHFDBChildImportResource.get_user_visible_fields` sorts them by `GHFDB_COLUMN_ORDER`, comparing names in lower case, with columns outside it, such as the template's `Surface_temperature` and absolute temperatures, last; the site resource declares its fields in `PARENT_COLUMNS` order.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **The official upload template is the only file read, and its header identifies it**: no revision marker, seven optional columns, order not checked, and the fixture is the published file with two cells corrected (ADR 0012).
- **Misspelled published column names are refused, not mapped** (ADR 0003), so the template distributed today is refused until it is corrected.
- **The caller names the dataset; the import never chooses one** (ADR 0013).
- **Only what the portal cannot store refuses a file**; the template's obligation and allowed-range rows are not enforced (ADR 0012).
- **The portal's vocabularies decide** what a vocabulary cell may hold, and the template's vocabulary sheet is never read (ADR 0011).
- **A file is written whole or not at all**, both passes in one transaction rolled back on any fault; a check is the same run rolled back, never a library dry run.
- **A child without an identifier is its site, its publication and its row** (ADR 0014), so a corrected depth interval updates it.
- **Two resources, parent then child**, each building its related records through widgets that read several columns.
- **The template's renamed surface temperature stays on the child**, covering marine and continental readings, and its four absolute temperatures belong to the gradient; the release keeps `water_temperature`.
- **`Ref_IGSN` is stored as the interval's IGSN identifier**, found by its value, and one IGSN cannot name two intervals in one file.
- **The report speaks the template's language**: rows, template column names, no model names, sanitised at the report rather than in the widgets.

## Out of scope

- The records, their fields, one site per coordinate pair, one parent per site, and how a term is read from text: FS-001. Calculating the scores a written record carries, and refusing supplied quality codes: FS-002.
- The published column names, the two changelists and their export: FS-006.
- The data assessment pages that upload a file, show its report, confirm it, keep the submitted file and decide who sees the dataset: FS-010.
- Correcting a stored record through its form: FS-004.
- Reading a published release into the portal ([ADR 0010](../../docs/adr/0010-the-release-import-direction-ends.md)); generating releases (R11).
- FairDM's own spreadsheet import and export for every registered type: FairDM [FS-018](https://github.com/FAIR-DM/fairdm/tree/main/specs/018-spreadsheet-import-and-export). Datasets and their visibility: FairDM [FS-012](https://github.com/FAIR-DM/fairdm/tree/main/specs/012-datasets). Who may open the administration interface: FairDM [FS-003](https://github.com/FAIR-DM/fairdm/tree/main/specs/003-portal-roles).

## Code

- `project/ghfdb/importers.py` (`import_ghfdb_template`, `GHFDBImportOutcome`)
- `project/ghfdb/report.py` (`build_report`, `GHFDBImportReport`, `RowFailure`, `_sanitize_reason`)
- `project/ghfdb/constants.py` (`UPLOAD_TEMPLATE_HEADER_ROW`, `OFFICIAL_TEMPLATE_HEADER`, `TEMPLATE_ROW_LABEL_CELL`, `OPTIONAL_TEMPLATE_COLUMNS`, `REQUIRED_TEMPLATE_COLUMNS`, `RECOGNISED_TEMPLATE_COLUMNS`, `validate_official_header`, `TEMPLATE_ONLY_COLUMNS`, `ACCEPTED_UNSTORED_COLUMNS`, `REJECTED_MISSPELLED_COLUMNS`, `CORRECTION_COL_MAP`)
- `project/ghfdb/resources/formats.py` (`GHFDBImportFormat`, `GHFDBSimpleImportFormat`)
- `project/ghfdb/resources/parent.py` (`GHFDBParentImportResource`)
- `project/ghfdb/resources/child.py` (`GHFDBChildImportResource`, `_child_natural_key`, `_resolve_parent_by_location`, `_create_corrections`, `_create_probe_metadata`, `_create_igsn_identifier`, `get_user_visible_fields`)
- `project/ghfdb/resources/widgets.py` (`ConceptWidget`, `MultiConceptWidget`, `AcquisitionDateWidget`, `YesNoWidget`, `QuantityWidget`, `RelatedModelWidget`, `ParentWidget`, `IntervalWidget`, `GradientWidget`, `ConductivityWidget`, `is_blank_cell`, `BLANK_CELL_MARKERS`)
- `project/ghfdb/resources/validation.py` (`ExcludeFieldsSetAfterValidation`, `FIELDS_SET_AFTER_VALIDATION`)
- `project/ghfdb/admin.py` (`GHFDBChildAdmin.get_import_resource_classes`, `get_import_formats`, `has_import_permission`; `GHFDBParentAdmin.get_import_resource_classes`, `get_import_formats`, `process_dataset`, `has_import_permission`; URL names `admin:ghfdb_ghfdbchild_import`, `admin:ghfdb_ghfdbparent_import`)
- Tests: `tests/test_ghfdb/test_importers.py`, `tests/test_ghfdb/test_report.py`, `tests/test_ghfdb/test_constants.py` (`TestOfficialUploadTemplateFixture`, `TestTemplateColumnsMatchTheCanonicalConstants`, `TestEveryTemplateColumnIsMappedOrAccepted`, `TestTheHeaderConstantIsTheTemplatesOwnHeader`, `TestOfficialHeaderRefusal`), `tests/test_ghfdb/test_resources/test_parent.py`, `tests/test_ghfdb/test_resources/test_child.py`, `tests/test_ghfdb/test_resources/test_widgets.py`, `tests/test_ghfdb/test_admin.py` (`TestImportPermission`, `test_process_dataset_delegates_to_the_shared_entry_point`), `tests/test_ghfdb/conftest.py` (`official_upload_template_workbook`), `tests/fixtures/official_upload_template.xlsx`
- Docs: `docs/guides/importing-data.md`, `docs/constitution/references/data_upload_template.xlsx`, `CONTEXT.md` (Spreadsheets, Published column names), and `docs/adr/0003-misspelled-published-columns-are-corrected-and-rejected.md`, `0006-a-site-is-its-coordinates.md`, `0010-the-release-import-direction-ends.md`, `0011-the-portal-concepts-decide-a-vocabulary-value.md`, `0012-what-refuses-an-uploaded-file.md`, `0013-an-import-is-told-which-dataset-it-writes-to.md`, `0014-a-determination-without-an-identifier-is-its-row.md`, `0018-an-upload-is-checked-before-it-is-written.md`, `0027-an-unspecified-correction-is-stored-with-no-status.md`
