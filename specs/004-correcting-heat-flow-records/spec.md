# FS-004: Correcting heat flow records

**Serves**: G5 (Community members outside the team can upload and publish their own datasets, with nothing becoming public until the team has reviewed it), G4 (The data assessment team can add datasets to the portal one at a time)

A researcher with heat flow data of their own keeps the records in their dataset correct in the portal itself, on each record's own edit page, rather than through the administration interface, which is closed to them, or a corrected spreadsheet. Each of the six records, a heat flow site, a depth interval, a child heat flow, a thermal gradient, an interval conductivity and a parent heat flow, has a form built for it. The form covers every field the upload template has a column for, grouped and ordered the way the template presents them, so someone who filled the template in finds the same things in the same order. A term is typed as text, the way the published file writes it, and read the way FS-001 reads a term. A value and its uncertainty are entered with one unit for both. A child's nine corrections, an interval's probe metadata and the children a parent value rests on are set on the record's own form. Values the portal works out for itself, the quality scores and the GHFDB ids, are left off, and saving keeps every stored score current. The assessment team uses the same forms, with nothing different on them. Who may open an edit page and who may change a record are FairDM's rules (FairDM [FS-009](https://github.com/FAIR-DM/fairdm/tree/main/specs/009-record-pages), [FS-008](https://github.com/FAIR-DM/fairdm/tree/main/specs/008-credit-and-access)), and a correction becomes public when its dataset does, which for a researcher outside the team is when a Data Curator approves it (FS-010). A developer gets each form from FairDM's registry, and every page that edits or adds one of these records uses it.

## User stories

### US-1 — A researcher corrects a heat flow site in their dataset — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a site in a dataset the researcher may change, **When** they open its edit page, **Then** the form offers every site field the field map gives a published column, and no score, quality code, scheme revision, GHFDB id, dataset or sample.
2. **Given** the site's form, **When** the researcher reads the location input, **Then** it takes a latitude and a longitude and nothing else.
3. **Given** the site's form, **When** the researcher enters an elevation and saves, **Then** the site's own elevation holds it, and FairDM's location elevation stays empty.
4. **Given** a site that already has a bottom depth, **When** the researcher changes its true vertical depth and saves, **Then** the true vertical depth they entered is the one stored.
5. **Given** the site's form, **When** the researcher sets the coordinates to a pair another site holds, in any dataset, **Then** the save is refused with an error against the location and nothing is written. **When** they keep the site's own coordinates, **Then** it saves.
6. **Given** the geographic environment, exploration method or exploration purpose, **When** the researcher types a term outside that field's vocabulary, **Then** the save is refused with an error against that field. The exploration purpose takes several terms, and an environment typed as "Unspecified" is saved as the vocabulary's own unspecified term.
7. **Given** a researcher in no team role who owns the dataset, **When** they correct a site's elevation and true vertical depth on its edit page and save, **Then** the stored site holds the corrected values.
8. **Given** a dataset waiting for a Data Curator's decision, **When** the researcher corrects a site in it, **Then** the site is no more visible to an anonymous visitor or to another user than it was before the save.

### US-2 — A researcher corrects a child heat flow, its corrections and what it was calculated from — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a child in a dataset the researcher may change, **When** they open its edit page, **Then** the form offers every child field the field map gives a published column, and one choice for each of the nine corrections, but not whether the child is relevant, which the parent's form carries, and no score, quality code, scheme revision, GHFDB id, dataset or sample.
2. **Given** the child's form, **When** the researcher opens a correction's choice, **Then** it offers an empty entry, "Unspecified", and only the statuses valid for that correction type.
3. **Given** a child with stored corrections, **When** its form is opened, **Then** each correction's choice starts at its stored status.
4. **Given** a child with no corrections recorded, **When** the researcher sets one correction and saves, **Then** the child holds a row for each of the nine correction types: the one set holds the chosen status and the other eight an empty status.
5. **Given** a correction with a status and a stored comment, **When** the researcher clears its choice and saves, **Then** the correction holds an empty status and keeps its comment.
6. **Given** a child on an interval with a thermal gradient and an interval conductivity, **When** the researcher chooses them and saves, **Then** the child is linked to both. **Given** a gradient or conductivity on another interval, or in a dataset the researcher may not change, **When** it is chosen, **Then** the save is refused with an error against that field and nothing is written.
7. **Given** a child on an interval with no thermal gradient or no interval conductivity, **When** the researcher saves its form with that choice left empty, **Then** the child is saved without that link.
8. **Given** the child's form, **When** the researcher types the method, **Then** several heat flow method terms are accepted, and a term outside that vocabulary is refused.
9. **Given** a researcher who owns the dataset, **When** they choose a gradient on the child's interval and set the topographic correction to present and corrected on its edit page and save, **Then** the child, its link and its correction are stored, and the child's stored perturbation flags change from `-------` to `--T----`.
10. **Given** a child corrected through its form, **When** it is exported, **Then** its correction cells, the changed one and the untouched ones, are those an import of a template carrying the same values gives.

### US-3 — A researcher corrects a thermal gradient or an interval conductivity — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a thermal gradient or an interval conductivity in a dataset the researcher may change, **When** they open its edit page, **Then** the form offers every field of that record the field map gives a published column, and no score, missing-information mark, scheme revision, dataset or sample.
2. **Given** either form, **When** the researcher types a term that is not in a field's vocabulary, **Then** the save is refused with an error against that field, and the record and its scores stay as they were.
3. **Given** the gradient's form, **When** the researcher types the temperature method at the bottom as the surface, **Then** it is refused; at the top it is accepted. Both methods take several terms, as do the conductivity's term fields.
4. **Given** the gradient's form, **When** the measured gradient and the corrected gradient are entered in different units, **Then** each is converted with its own unit.
5. **Given** a researcher who owns the dataset, **When** they change a gradient's scored inputs, or a conductivity's location and number of measurements, on its edit page and save, **Then** the record's stored score and the score of every child calculated from it change to what the portal calculates from the new data.

### US-4 — A researcher corrects a depth interval and the marine probe it was measured with — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** an interval in a dataset the researcher may change, **When** they open its edit page, **Then** the form offers every interval and probe metadata field the field map gives a published column, but not the IGSN, which is edited on FairDM's identifiers page, and nothing the portal calculates or assigns.
2. **Given** an interval with no probe metadata, **When** the researcher saves its form with no probe value entered, **Then** the interval still has no probe metadata.
3. **Given** an interval with no probe metadata, **When** the researcher enters a probe type and a tilt, or only a tilt of 0, and saves, **Then** the interval has probe metadata holding what they entered.
4. **Given** an interval with probe metadata, **When** its form is opened, **Then** the stored probe values are shown, and an edit updates that same probe metadata.
5. **Given** the interval's form, **When** the researcher enters a probe value outside its limits, such as a tilt of 95° or a negative penetration, **Then** the save is refused with an error against that field and no probe metadata is written.
6. **Given** the interval's form, **When** the researcher enters a bottom depth that is not below the top, **Then** the save is refused and nothing is written.
7. **Given** a researcher who owns the dataset, **When** they enter a probe type and a tilt on an interval's edit page and save, **Then** the interval's probe metadata holds them.

### US-5 — A researcher states a site's parent value and the children it rests on — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a parent in a dataset the researcher may change, **When** they open its edit page, **Then** the form offers its value, uncertainty, heat production correction and comment and a choice of the children it rests on, and no score, quality code, GHFDB id, dataset or sample.
2. **Given** a parent with children, **When** its form is opened, **Then** the choice starts with the children already marked relevant.
3. **Given** a parent with three children, **When** the researcher marks two of them and saves, **Then** exactly those two are relevant.
4. **Given** the parent's form, **When** the researcher chooses a child that is not this parent's, at another site or at the same site and not linked to it, **Then** the save is refused with an error against the children and nothing is written.
5. **Given** a child of the parent in a dataset the researcher may not change, **When** it is chosen, **Then** the save is refused. **When** it is left out, **Then** it keeps its relevance and the save goes ahead.
6. **Given** a parent whose value the researcher does not touch, **When** they change only which children are relevant and save, **Then** the parent's value is unchanged. A parent's value is never calculated.
7. **Given** a researcher who owns the dataset, **When** they mark two of a parent's three children relevant on its edit page and save, **Then** the parent's stored quality changes to the one it inherits from those two.

### US-6 — A researcher types terms and values on a form the way the published file writes them — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

How the text of a term is matched to a concept is FS-001's (FS-001 US-9). This story is how a form shows, keeps and reads it.

**Acceptance scenarios**

1. **Given** a record with a stored term, **When** its form is opened, **Then** the term is shown by its label, and several terms by their labels joined by `; `.
2. **Given** a form refused on save, **When** it is shown again, **Then** each term field shows the text the researcher typed.
3. **Given** a term field, **When** the researcher types a term's label or identifier, in any case, or several separated by semicolons, **Then** each is accepted.
4. **Given** a term field, **When** the researcher types a term the vocabulary does not hold, alone or among others, **Then** the save is refused with an error against the field naming the term.
5. **Given** a stored term, even one the vocabulary no longer offers, **When** the form is saved without that field being touched, **Then** the stored term is kept as it was.
6. **Given** an optional term field, **When** it is left empty, **Then** no term is stored.
7. **Given** a value and its uncertainty, **When** the form is opened, **Then** they are shown as two numbers in the field's base units with one unit for both.
8. **Given** a value entered in a unit the field allows other than its base unit, **When** the form is saved, **Then** the value and its uncertainty are stored converted to the base units and rounded to the places the field keeps. **Given** a value entered in the base unit, **Then** it is stored as entered, and refused against its field if it has more places than the field keeps.

### US-7 — A developer gets the portal's form for each heat flow type from FairDM's registry — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** the portal is loaded, **When** the registry is asked for the form of each of the six types, **Then** it returns that type's form from `project/heat_flow/forms.py`.
2. **Given** any of the six forms, **When** it is built, **Then** it is built without touching the database, and only the site's form takes a location.
3. **Given** the child's or the parent's form with no record yet, as a page that adds one would build it, **When** it is built and validated, **Then** it raises nothing, the parent's form offers no children, and the child's form refuses no measurement until the child has an interval.

### US-8 — A developer builds a heat flow form on the shared form base — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a form built on `SectionedForm`, **When** its layout is built, **Then** every field the form carries is placed exactly once, and a field named in no section is still placed.
2. **Given** a measured pair, **When** the form is built, **Then** it carries two plain numbers and one unit choice named `<value>_unit`, and their labels, built from the model's verbose names, stay translatable.
3. **Given** a model field, **When** `heat_flow_formfield` draws it, **Then** a vocabulary field becomes a `ConceptTextField` and a plain field is drawn as the model draws it.
4. **Given** the child's, the interval's or the parent's form, **When** it is saved with `commit=False` and `save_m2m()` is called afterwards, **Then** the corrections, the probe metadata or the relevant children are written then.

## Behaviour

### The edit page

- Each of the six records is corrected on FairDM's shared "Edit details" page (`EditDetails`, FairDM FS-009), reached through the **Edit** button in the record's header. The page takes the form the type's registration names and leaves off `dataset` and `sample`, so no form moves a record to another dataset, sample or site; an interval's site is left off in the same way. Who may open it is FairDM's rule for changing a record (FairDM FS-008), and nothing on a form differs by role.
- No page adds a sample or a measurement through the portal yet (FairDM [FS-013](https://github.com/FAIR-DM/fairdm/tree/main/specs/013-samples), [FS-014](https://github.com/FAIR-DM/fairdm/tree/main/specs/014-measurements)). The forms are the ones the registry hands to any page, so a page that adds one of these records will use them, and they build with no record.
- A save runs inside the request's transaction, so a refused or failed save writes nothing. A save changes nothing about who can see a record or its dataset: a record in a dataset waiting for a Data Curator's decision stays as private as the dataset ([ADR 0017](../../docs/adr/0017-a-role-carries-the-trust-that-decides-publication.md), FS-010).
- A form refuses whatever the record's own validation refuses, with the error against the field it concerns where there is one: a site at coordinates another site holds (`duplicate_location`, FS-001), an interval whose bottom is not below its top, a probe value outside the limits of probe metadata.
- Every label, help text, group title and error message the forms add is translatable.

### What each form covers

- Each form offers every field of its record that the field map (`docs/ghfdb_fields.md`, FS-006) maps a column of the upload template to, and no value the portal calculates or assigns: the U-score, M-score, T-score, TC-score, their missing-information marks, the scores of a gradient and a conductivity, the quality code, the scheme revision and the GHFDB ids. A field with no published column is on a form only where it describes the fields around it.
- Fields are grouped under headings in the order the upload template presents its columns for that record, the first group with no heading and a pair of related fields side by side on a wide screen:
  - **Site** (`HeatFlowSiteForm`): the name; Location (the coordinates, labelled "Coordinates", the elevation and the geographic environment); Borehole (measured length and true vertical depth, azimuth and inclination); Exploration (method and purpose); Rock (lithology, age, stratigraphy); Region (country and region, continent and domain, stored as typed).
  - **Depth interval** (`HeatFlowIntervalForm`): top and bottom, vertical depth and vertical datum; Marine probe (penetration and probe type, probe length and tilt); Rock (lithology, age, stratigraphy).
  - **Child heat flow** (`HeatFlowForm`): the value and uncertainty, the method and the comment; Corrections (nine choices, two to a row); Acquisition (expedition, surface temperature, date of acquisition); Calculated from (the thermal gradient and the interval conductivity).
  - **Thermal gradient** (`ThermalGradientForm`): the measured gradient and the corrected gradient, each with its uncertainty; Temperature measurements (the temperature methods, shut-in times and corrections at the top and the bottom, and the number of temperature recordings).
  - **Interval conductivity** (`IntervalConductivityForm`): the value and uncertainty; Samples (source and conductivity location); Measurement (method and saturation, pT conditions and pT function); Averaging (number of determinations and strategy).
  - **Parent heat flow** (`ParentHeatFlowForm`): the value and uncertainty, the comment, the heat production correction flag, and "Children this value rests on".
- The site's coordinates are FairDM's `LocationField(full=False)`, a latitude and a longitude in decimal degrees and nothing more (FairDM [FS-017](https://github.com/FAIR-DM/fairdm/tree/main/specs/017-locations-and-maps)). The site's elevation is its own field, in metres above mean sea level or in feet, and FairDM's location elevation and uncertainty stay empty ([ADR 0023](../../docs/adr/0023-a-site-holds-the-location-and-its-own-elevation.md)). The site keeps the true vertical depth entered for it, because its save sets its bottom from its top and its vertical depth (FS-001).
- The interval's form shows its vertical depth. Saving an interval with a top and a bottom works the vertical depth out from them (FS-001), so a vertical depth typed on the form is not kept.

### Terms and values

- Every field backed by a controlled vocabulary is a `ConceptTextField`: a plain text input showing a stored term by its label, several joined by `; `, the separator the export writes. The text is read with the same functions the importer uses (`resolve_term`, `resolve_terms`, FS-001 US-9), and a field takes only terms of its own vocabulary, limited to one collection where `FIELD_COLLECTIONS` names one (the gradient's temperature method at the top and at the bottom). A term the field does not hold refuses the save with an error against the field, code `unknown_term`, naming it. A single-term field also accepts the vocabulary's own "unspecified" term where the vocabulary has one.
- Text equal to the stored value as shown keeps the stored value without being read again, so a term the vocabulary no longer offers survives a save that does not touch it, and a record exported, corrected and exported again gives the same cell for a field nobody touched. No picker, search or suggestion is offered for a term.
- Every other field holding several choices is a counted multiple choice control (`TomSelectMultiple(counted=True)`), with its choices in the page.
- A value and its uncertainty (the child's and the parent's heat flow, the gradient measured and corrected, the conductivity) are one group under the value's label: the value, "±", the uncertainty and one unit choice for both, with the help text of each beneath. The two are entered as plain numbers. A number in another allowed unit is converted to the field's base units and rounded to the places it keeps; a number in the base unit is stored as entered and refused when it has more places than the field keeps. A stored value is shown in base units, so a form saved unchanged stores the same numbers. Today no paired field allows a unit other than its base unit. Every other quantity is a number and a unit in one joined control, and is stored in its base units.

### Corrections

- The child's form carries one choice for each of the nine correction types (`correction_<type>`), labelled by the type, offering an empty entry, "Unspecified", and the statuses valid for that type (`HeatFlowCorrection.valid_statuses`, FS-001). An empty choice is no status: an unspecified correction is stored with an empty status, shown as unspecified in the portal, `-` in the published file and `null` in the API ([ADR 0027](../../docs/adr/0027-an-unspecified-correction-is-stored-with-no-status.md)).
- After a save the child holds a row for each of the nine types, as after an import: a stored row takes the chosen status, a missing row is created with it, and a type left untouched holds an empty status. The form carries no comment for each correction, and a comment a correction already holds is kept.

### The measurements a child was calculated from

- The thermal gradient and the interval conductivity are FairDM record search fields (`MeasurementChoiceField`, `scope="edit"`, FairDM [FS-002](https://github.com/FAIR-DM/fairdm/tree/main/specs/002-portal-interface)), which search on the server and offer the gradients, or the conductivities, the researcher may change. The search cannot be narrowed to the child's interval, so the form refuses on save a measurement on another interval, with an error against the field, code `other_interval`; a record in a dataset the researcher may not change is refused by the search field itself. A child with no interval yet refuses nothing. Either may be left empty.

### Probe metadata

- The interval's form carries the four probe metadata fields (`probe_penetration`, `probe_type`, `probe_length`, `probe_tilt`), all optional and showing the stored values. Entered values are checked as probe metadata checks them, against their own fields. An interval with no probe metadata gains none while every probe value is empty and no probe type is chosen; any value, a zero included, creates its probe metadata, and a stored one is updated in place.

### A parent and the children it rests on

- The parent's form carries its value, uncertainty, comment and heat production correction flag, and "Children this value rests on", a FairDM record search field over child heat flows (`MeasurementMultipleChoiceField`, `scope="edit"`) drawn as a counted control. The child's form does not repeat the choice.
- The form manages only the parent's own children (`HeatFlow.parent`) that the researcher may change. It starts with those already relevant, and after a save exactly the chosen ones are relevant and the rest of them are not. A child that is not the parent's own is refused with an error against the field, code `other_site`. A child of the parent in a dataset the researcher may not change keeps its relevance, does not block a save, and is refused if chosen. A parent not yet saved has no children to offer.
- The parent's value is written only from its own fields: it is never calculated from the children (FS-001). A site with no parent has no parent's form, and these forms do not create one.

### Keeping scores current

- A save leaves every stored score equal to what the portal calculates from the data after it, for the record saved and every record whose score reads from it: a child's when its corrections, gradient or conductivity change, a gradient's or conductivity's and their children's when their scored inputs change, and a parent's when its children's relevance changes. The form writes its record and its related rows inside one deferred recalculation (`Recalculation.deferred()`), so each affected score is refreshed once. How the scores are calculated is FS-002's.

### For a developer

- The six forms are in `project/heat_flow/forms.py` and are each model's `form_class` in `project/heat_flow/config.py` (FairDM [FS-015](https://github.com/FAIR-DM/fairdm/tree/main/specs/015-registering-types)). Each is built on `SectionedForm`, listed first among its bases, then FairDM's `SampleFormMixin` or `MeasurementFormMixin`, then `ModelForm`, and uses `heat_flow_formfield` as its `formfield_callback`.
- `SectionedForm` reads `sections`, `(heading, rows)` pairs in page order, where a row is a field name, a tuple drawn side by side or a measured pair, and builds a crispy layout of django-mvp-forms `Fieldset` panels; a field in no section is drawn after them. `measured_pairs` names `(value, uncertainty)` pairs drawn as one `Join`. The helper has `form_tag = False`, because FairDM's page draws the form tag and buttons.
- `heat_flow_formfield` turns a vocabulary field into a `ConceptTextField` and gives any other many-to-many field a counted `TomSelectMultiple`; every other field is drawn as the model draws it.
- A form that stands for related rows writes them in `save_related(record)`, after the record: at once with `commit=True`, and through `save_m2m()` with `commit=False`, as Django writes many-to-many data.
- The record search fields take the request from the form. FairDM's page passes it; a form built elsewhere needs `request=`, or its search fields accept no record.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **The forms are written for a researcher in no team role correcting their own dataset**; the assessment team uses the same forms, and nothing on them differs by role.
- **A researcher states the parent value and the children it rests on**, as the upload template already asks a contributor to; a Data Curator's approval of the dataset is the check on it. Relevance is set on the parent's form only, so two saves cannot disagree.
- **The field map fixes each form's coverage**, and the upload template's order fixes its arrangement.
- **A term is a plain text input until django-controlled-vocabularies offers an autocomplete**, read by the importer's own code, and untouched text keeps the stored value.
- **Choices that are not records are sent with the form as a counted control**; the browser's standard multiple select is never used.
- **Fields that choose a record use FairDM's record search fields**; because they cannot be narrowed to an interval or a site, the form refuses a record from elsewhere on save.
- **An unspecified correction is no status** (ADR 0027), and every correction type holds a row after a save, as after an import. No comment for each correction is on the form.
- **A value and its uncertainty are one group with one unit**, entered as two numbers and stored in base units.
- **Related rows are fields on the record's own form**, saved after the record, not an inline formset: the rows are fixed and a formset would rebuild the approved screens.
- **The site's save keeps the true vertical depth entered for it.**

## Out of scope

- The records themselves, their validation, the statuses each correction type accepts, the one parent per site, and how a term is read from text: FS-001. Calculating the scores and keeping them current: FS-002.
- The heat flow record pages: FS-003. The records through the API: FS-005. The field map and the published structure: FS-006, and through the API: FS-007.
- Importing an upload template, which stores a record the same way a form does: FS-009. The data assessment workflow, the Data Curator's approval and an outside contributor's route into it: FS-010.
- Taking the Discussion page off every record: FS-013.
- The six shared editing pages, the descriptions, keywords, dates and identifiers pages (the interval's IGSN included), and who may open them: FairDM FS-009 and FS-008. The record search fields: FairDM FS-002. Registering a type and its `form_class`: FairDM FS-015. The location input: FairDM FS-017. Pages that add a sample or a measurement: FairDM FS-013 and FS-014. Publishing a dataset: FairDM [FS-016](https://github.com/FAIR-DM/fairdm/tree/main/specs/016-publishing-a-dataset).
- Narrowing a record search to one interval or one site, which FairDM's search fields do not offer.
- A vocabulary autocomplete, which django-controlled-vocabularies does not yet provide.

## Code

- `project/heat_flow/forms.py` (`ConceptTextField`, `ConceptTextField.as_text`, `FIELD_COLLECTIONS`, `heat_flow_formfield`, `SectionedForm` with `sections`, `measured_pairs`, `save`, `save_related`, `measure`, `unit_of`, `in_base_units`, `get_layout`, `get_section`, `get_measured_group`; `HeatFlowSiteForm`; `HeatFlowIntervalForm` with `PROBE_FIELDS`, `probe_values`, `clean`, `save_related`; `HeatFlowForm` with `CORRECTION_CODES`, `status_choices`, `clean_thermal_gradient`, `clean_thermal_conductivity`, `on_own_interval`, `save_related`; `ThermalGradientForm`; `IntervalConductivityForm`; `ParentHeatFlowForm` with `children`, `managed_children`, `clean_relevant_children`, `save_related`)
- `project/heat_flow/config.py` (`form_class` on `HeatFlowSiteConfig`, `HeatFlowIntervalConfig`, `HeatFlowConfig`, `ThermalGradientConfig`, `IntervalConductivityConfig`, `ParentHeatFlowConfig`)
- `project/heat_flow/models/parent.py` (`HeatFlowSite.save`, `HeatFlowSite.clean`), `project/heat_flow/models/child.py` (`HeatFlowCorrection.CorrectionTypeChoices`, `StatusChoices`, `valid_statuses`, `ProbeMetadata`), `project/heat_flow/vocabularies/__init__.py` (`resolve_term`, `resolve_terms`, `lookup`, `normalize_vocab_token`, `UNSPECIFIED`, `TEMPERATURE_METHOD_TOP`, `TEMPERATURE_METHOD_BOTTOM`), `project/heat_flow/signals.py` (`Recalculation.deferred`)
- Tests: `tests/test_heat_flow/test_forms.py`, `tests/test_heat_flow/test_config.py` (`TestHeatFlowFormRegistry`, `TestLocationInput`, `TestHeatFlowRegistryConfig::test_form_classes_are_usable`)
- Docs: `docs/guides/editing-records.md`, `docs/ghfdb_fields.md`, and `docs/adr/0006-a-site-is-its-coordinates.md`, `0017-a-role-carries-the-trust-that-decides-publication.md`, `0022-stored-quality-scores-are-recalculated-when-their-inputs-are-written.md`, `0023-a-site-holds-the-location-and-its-own-elevation.md`, `0027-an-unspecified-correction-is-stored-with-no-status.md`
