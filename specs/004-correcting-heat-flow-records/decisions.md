# FS-004 decisions

Built from:

- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/009-heat-flow-forms/decisions.md (every section but one: the opening, "It is a feature", "The person the forms are for" and its three sections, the four "Other readings", the seven sections of "The maintainer's sketch review, 2026-10-21", and every later section; "A vocabulary term is typed as text, as the published file writes it" is also FS-001's, and "The term reading lives with the vocabularies" is FS-001's alone)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/009-heat-flow-forms/spec.md (Clarifications, sessions 2026-10-20, 2026-10-21 and 2026-10-22, every question)

Each section below keeps its own numbers. The FR-, SC- and US-numbers it cites belong to the old heat flow forms specification, 009, named in each section's "From 009." line; 009 numbered neither its decisions nor its research. Where a section says "the spec", "the specification", "this specification" or "this feature", it means 009. FS-001 is this repository's specification of the heat flow records, and it holds how a term is read from text, for the forms and the importer alike: the section on where that reading lives is in [FS-001's decisions](../001-heat-flow-records/decisions.md), under "Reading a term from text". FS-003 specifies the heat flow record pages, FS-005 the heat flow records through the API, FS-007 the published structure through the API, FS-010 the data assessment workflow that decides when a dataset becomes public, and FS-013 setting up and running the portal, including the record pages it takes out. "The sketch" in several sections is the first working version of the forms, drawn on a running portal for the maintainer to judge before the build. Its notes ([`sketch.md`](https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/009-heat-flow-forms/sketch.md)), 009's `plan.md` and its `tasks.md` were not carried over, and the repository's history at the commit linked above holds them. Issue numbers are this repository's. Much of this was written before the portal moved to FairDM 0.9, before the heat flow migrations were started again (#326), before a site lost its elevation datum, and while every record still had a discussion page. Those sections are kept as they were; "Where the code differs", at the end, says what the code does now.

## Who the forms are for

From 009.

Rationale too long to inline in the spec, and the ambiguities resolved without asking. Every
reading below was chosen without putting a question to the maintainer, and is recorded here for the
specification review to overrule.

### Clarifications (009, session 2026-10-20)

- Q: Who is the person filling these forms in? → A: first, a researcher with their own heat flow
  data and no team role, correcting the records in their own dataset. The assessment team uses the
  same forms for the datasets they assess, with nothing different on them.
- Q: Does this feature add pages for creating a site or measurement? → A: no. FairDM decides which
  pages exist, and at the version the portal uses, a sample or measurement has an edit page but no
  page that creates one. These forms are the ones the registry hands to any page, so a create page
  uses them once FairDM provides one.

### It is a feature

After this work a researcher with their own heat flow data can correct, in the portal, parts of the
records in their dataset that today only the admin or a re-uploaded spreadsheet can reach: a site's
elevation and true vertical depth, a child's corrections and the gradient and conductivity it was
calculated from, an interval's probe metadata, and which children a parent value rests on. That is
several new ways for a user of the site to work with it, and no existing spec describes the forms.

### The person the forms are for

The forms are written for a researcher in no team role, correcting the records in a dataset of their
own. The maintainer ruled on 2026-10-20 that the portal's users are regular researchers, not only
the assessment team, and that this specification is written from a researcher's point of view. An
earlier draft named a Data Assessor or Data Curator in every story, which made the forms read as a
team tool. The goal that carries the work is therefore G5, people outside the team adding their own
datasets, with G4 served because the team uses the same forms.

Nothing on a form differs by role. A Data Assessor correcting a dataset they are assessing sees the
same form as the researcher who owns the data, so no story is needed for them.

#### Choosing which children a parent rests on is the researcher's

This was the one capability that might have belonged to the team. The evidence on each side:

- CONTEXT.md says a parent is designated by curators rather than computed, that selecting it is
  knowledge-intensive and deliberately manual, and that new children arriving at an existing site
  trigger a manual review.
- The upload template is "what a contributor fills in", and it carries the parent's value
  (`q`, `q_uncertainty`, `corr_HP_flag`, `p_comment`) and which children are relevant
  (`relevant_child`). A contributor already states both when they upload.
- ADR-0017 and R7 put a Data Curator's decision between a contribution and publication. That
  decision covers every value in the dataset, the parent included.

The ruling: a researcher states the parent value and its relevant children for their own data, on
the parent's form, as the template already asks them to. A Data Curator's approval of the dataset is
the team's check on it, and the manual review of a site that gains new children stays the team's
work outside these forms. Restricting the relevance choice to a curator on the form would take away
from a researcher something the upload template gives them, and would add a role check to a page
whose access FairDM decides.

#### Corrections follow the private-until-approved rule

A researcher's dataset is private until a Data Curator approves it (ADR-0017, R7). A correction made
through these forms is part of the dataset like any other value, so it follows the same rule. The
forms change nothing about who can see a record (FR-015). What happens when a researcher corrects a
record in a dataset that is already public is whatever the workflow does today, and this feature does
not decide it.

#### How a researcher's records reach their dataset

A researcher in no team role cannot upload yet: the upload route that holds their data for a
curator's decision is R7, which has no issue of its own yet, and FairDM at the pinned version has no
page that creates a sample or measurement. The forms do not wait for either. They serve every record
a researcher may change, however it arrived, and they are what a create page uses once one exists.

### Goals

The issue footer claims G4, G5 and G13. G5 is the goal the researcher's stories serve, and G4 is
served by the same forms. Both are Essential and justify the work alone. G13 is Aspirational and is
cited only as a direction the work also serves. No requirement exists for G13's sake.

## What each form covers, and in what order

From 009 ("What \"everything the template asks for\" means" was among its other readings; "The arrangement follows the template" came from "The maintainer's sketch review, 2026-10-21").

### Clarifications (009, session 2026-10-20)

- Q: Which fields does each form cover? → A: every field that holds a column of the upload template
  for that record, as the field mapping table maps it, and nothing the portal calculates or assigns.
  A model field with no published column (a site's FairDM type, for example) stays off the form
  unless it is already there.

### What "everything the template asks for" means

The field mapping table (`docs/ghfdb_fields.md`) is the authority on which model field holds which
template column, so it fixes each form's coverage. That gives a test an outside reader can check,
and keeps fields with no published column, such as FairDM's site type, off the forms. Fields already
on today's forms with no published column stay where they are, because the issue does not ask for
anything to be taken off.

### The arrangement follows the template

A researcher who has filled in the upload template knows its order. Following it on the forms means
they find the same fields in the same places. These are user-facing forms, so the build drafts them
and looks at them on a running portal before writing the tests, and FR-004 is the requirement most
likely to change when it does.

### A site keeps the true vertical depth entered for it

A heat flow site inherits fairdm-geo's vertical interval, whose save overwrites the vertical depth
with the distance between top and bottom whenever both are set. A site's bottom only mirrors its
true vertical depth, so once a site had been saved, a corrected TVD was put back on every later
save, through the form and through a re-upload alike. The site's own save now sets its bottom from
its top and its vertical depth first, so the depth a researcher enters is the one kept.

**ADR:** none — the site model's own rule about a field it already holds.

### An interval's vertical depth stays calculated

An interval's vertical depth is calculated from its top and bottom by the same base class, and is
not a column of the upload template. The specification's US4 lists it among what a researcher
corrects. The build leaves it on the form as the sketch drew it and changes nothing about how it is
stored. Whether it should be correctable on its own is a question for the maintainer.

**ADR:** none — a question about the specification, not a design decision.

## Terms typed as text

From 009, "The maintainer's sketch review, 2026-10-21". How the text is read, and where that reading lives, is FS-001's.

### Clarifications (009, session 2026-10-21)

- Q: How is a field that takes a term entered? → A: as a plain text input for now. A vocabulary
  autocomplete will come from the controlled-vocabularies package later and these forms will use it
  then. The forms build no picker of their own.

### A vocabulary term is typed as text, as the published file writes it

Every field backed by a controlled vocabulary is a plain text input until django-controlled-
vocabularies provides the autocomplete these forms will hook into. Nothing here picks, searches or
suggests terms, so nothing has to be undone when that arrives.

How the text maps onto what is stored:

- **Shown:** a stored term is shown by its label, exactly as the export writes it. Several terms
  are their labels joined by `; `, the export's separator.
- **Read:** the text is resolved as the importer resolves a cell, by the same code: each
  semicolon-separated token, brackets and case ignored, matched against the vocabulary's labels and
  then its keys. A token that matches nothing refuses the save with an error against the field,
  naming the token. An empty field stores no term.
- **Round trip:** text the researcher has not changed keeps the stored value as it is, without being
  resolved again. A term the vocabulary no longer offers survives a save that does not touch it
  (FR-007). A changed field is resolved in full.

So a record exported, corrected on its form and exported again gives the same cell for a field
nobody touched, and the cell the importer would have read for a field someone did.

**ADR:** none — an interim input, replaced when the vocabulary autocomplete arrives.

## Choices, and choosing another record

From 009 ("Choices that are not records are sent with the form, as a counted control" came from "The maintainer's sketch review, 2026-10-21"; "Gradient and conductivity choices are limited to the child's interval" was among its other readings).

### Clarifications (009, session 2026-10-20)

- Q: Does the child's form offer every gradient and conductivity in the dataset? → A: no. It offers
  only the ones on the child's own depth interval, because a child is calculated from measurements
  over its own depth range.

### Clarifications (009, session 2026-10-21)

- Q: How is a field with several choices drawn? → A: a field with several choices is a counted
  multiple choice control, never the browser's standard multiple select. Its choices are sent with
  the form, except where the field chooses a record, below.

### Clarifications (009, session 2026-10-22)

- Q: How does a form choose another record, such as a child's gradient or a parent's children? →
  A: with FairDM's record search fields, which search on the server and offer only the records the
  person may reach. Vocabulary fields stay plain text, and other choices stay in the page.
- Q: The search cannot be narrowed to one interval or one site. Is that enough? → A: the search
  offers the records of that kind the researcher may change, and the form refuses a record outside
  the interval or site on save.

### Choices that are not records are sent with the form, as a counted control

Every choice that is not a record is in the page when it is drawn. A field holding several such
choices (an interval's or a site's stratigraphic units) is drawn with django-mvp-forms'
`TomSelectMultiple(counted=True)`: one control that shows how many are chosen and lists every
option, each ticked when chosen, with a search box in the list. The browser's standard multiple
select is never used. FairDM's base page loads Tom Select and its stylesheets on every page, so
the forms add no media of their own.

**ADR:** none — a widget choice inside these forms.

### Gradient and conductivity choices are limited to the child's interval

A child is calculated over one depth range from measurements made over that range. Offering every
gradient in the dataset would make a mistaken link easy and gives a researcher nothing they need.

### Fields that choose a record search with FairDM's record fields

From FairDM v0.2.0 a form chooses a project, dataset, sample, measurement, person or
organization with FairDM's record fields (`fairdm.contrib.autocomplete.fields`), which search on
the server and offer only the records the person may reach. The maintainer ruled on 2026-10-22 that
these forms use them for every field that chooses a record. Three fields do:

- the child's temperature gradient: `MeasurementChoiceField(type=ThermalGradient, scope="edit")`
- the child's thermal conductivity: `MeasurementChoiceField(type=IntervalConductivity,
  scope="edit")`
- the parent's children: `MeasurementMultipleChoiceField(type=HeatFlow, scope="edit")`, which
  FairDM draws as a counted control

No form chooses a site, an interval, a dataset or a person: FairDM's edit page leaves the fields
that move a record off it, and an interval's site is treated the same way.

`scope="edit"` because a link from a record in the researcher's dataset should name a record they
may change, and `type` keeps the search to the one kind the field holds.

#### The search cannot be narrowed to one interval or one site

The specification limits a child's gradient and conductivity to the child's own depth interval and
a parent's children to its own site. FairDM's record fields narrow a search only by the value of
another field on the same form, and a measurement search accepts only the dataset and the type as
filters. The edit page has no dataset field, and neither filter is the interval or the site.

So the search offers every gradient, conductivity or child heat flow the researcher may change, and
the form refuses on save anything outside the child's interval or the parent's site, with an error
against the field. Checked as a researcher with one dataset: each search returned only that
dataset's measurements of the field's kind, a gradient from another interval and a child at
another site were refused with the form's error, and a gradient in someone else's dataset was
refused by FairDM's own field.

Narrowing the search itself needs FairDM to accept the interval (a measurement's sample) as a
filter. The portal does not work round that. It is FairDM's to add, and the maintainer decides
whether to ask for it.

**ADR:** none — the forms follow FairDM's record fields as they are.

### A record from another interval or site is refused on save

FairDM's record search fields offer every gradient, conductivity or child the researcher may
change, and cannot be narrowed to one interval or one site (a ruling while planning, 2026-10-23). The
child's form refuses a gradient or conductivity on another interval, and the parent's form a child
at another site, with an error against the field, and a test pins each refusal.

**ADR:** none — validation inside these forms.

## Corrections

From 009 ("Corrections are edited on the child's form, all nine at once" was among its other readings; "Unspecified is no status" and "No comment for each correction" came from "The maintainer's sketch review, 2026-10-21").

### Clarifications (009, session 2026-10-20)

- Q: Does a correction left untouched on the child's form get stored? → A: a correction the
  researcher never sets reads back as unspecified, which is what an import or an export already
  gives an empty correction column. Whether a row is stored for it is a planning question.

### Clarifications (009, session 2026-10-22)

- Q: Is "unspecified" a correction status? → A: no. It is the absence of a status. The status
  choice offers no "unspecified" entry, and leaving it empty means unspecified.
- Q: Does each correction take a comment on the form? → A: no. A comment about a correction goes on
  the record's discussion, the comments the portal already keeps for every record.

### Corrections are edited on the child's form, all nine at once

The template carries all nine correction columns on every child row, and a researcher reads them off
their own paper together. A correction never set reads as unspecified, which matches what import and
export already do with an empty column.

**ADR:** none — local to this feature's forms.

### Unspecified is no status

The correction choice offers no "unspecified" entry. It may be left empty, and its empty entry
reads "Unspecified". An empty choice means the correction is unspecified.

The stored model follows: `HeatFlowCorrection.status` becomes optional, with no default, and a
migration turns every stored `-` into an empty status. The development database holds 644 such rows
of 4,823. The importer writes `-` for an empty or unreadable column today. The status choices lose
the `-` entry.

The published file does not change. The importer stores an empty status where it stored `-`, and the
export writes `-` for an empty status, as it wrote the stored `-` before, so an exported file is
byte for byte what it was. The quality code reads an empty status as no flag, as it read `-`. The
existing import and export tests are the check that the published side has not moved.

Until that migration is built, the sketch stores `-` when a choice is emptied.

**ADR:** docs/adr/0027-an-unspecified-correction-is-stored-with-no-status.md

### No comment for each correction

The child's form carries no comment for each correction. A comment about a correction goes on the
record's discussion, the comments every record already has, and `HeatFlow` gains no new field.

`HeatFlowCorrection.comment` stays in the model with whatever it holds. The form neither shows nor
writes it, so a comment stored by an earlier import or by the admin is kept as it was. No published
column carries it, so the export is unaffected. The development database holds no correction
comment today.

**ADR:** none — local to this feature's forms.

### An unspecified correction is stored with no status

`HeatFlowCorrection.status` is optional with an empty default, and every stored `-` becomes empty.
The published file is unchanged: the importer stores an empty status where it stored `-`, and the
export writes `-` for one. The quality code scores an empty in-situ status as it scored `-`. The
API gives such a correction's status as `null` and still lists the correction, so a correction
recorded with no status stays distinct from one never recorded. The child's overview page shows an
em dash, the portal's mark for missing information.

**ADR:** docs/adr/0027-an-unspecified-correction-is-stored-with-no-status.md

### Every correction type holds a row after a form save

An import writes all nine correction rows for every child, and the published export tells a row
with no status (`-`) from no row at all (an empty cell). The child's form leaves a child in the
same shape as an import: after a save, each of the nine types has a row, holding the chosen status
or an empty one.

**ADR:** none — local to the child's form.

## Probe metadata

From 009, "The maintainer's sketch review, 2026-10-21".

### Probe metadata is edited on the interval's form

It is attached to the interval (`ProbeMetadata.interval`), not to the child, per the mapping table's
own note. An interval saved without any gains none, so non-marine intervals are unaffected.

## The parent and the children it rests on

From 009 ("Relevance is marked on the parent, not the child" was among its other readings). Who chooses the children is under "Who the forms are for", above.

### Clarifications (009, session 2026-10-20)

- Q: Who marks which children a parent value rests on? → A: the researcher, on the parent's form,
  for their own data. The upload template a contributor fills in already asks for the parent value
  and for which children are relevant, so stating it is part of contributing. A Data Curator's
  approval of the dataset is the check on it, as it is for every other value. The child's form does
  not repeat the choice.

### Relevance is marked on the parent, not the child

`is_relevant` is stored on the child, but CONTEXT.md describes it as a statement about how the parent
was derived. It is decided with all the site's children in view, and offering it in two places would
let two saves disagree. The parent's form carries it.

### The parent's form manages only the children the researcher may change

A site's children can sit in more than one dataset. The parent's form offers, marks and unmarks
only the children at the site the researcher may change. A child in a dataset they may not change
keeps its relevance and does not block the save.

**ADR:** none — local to the parent's form, following FairDM's edit scope.

## A value and its uncertainty

From 009.

### A value and its uncertainty are one group, with one unit

The maintainer ruled on 2026-10-22 that every measurement with a value and an uncertainty is drawn
as one group under one label: the value, "±", the uncertainty and one unit, in a row, with the help
text of both under it, laid out with django-mvp-forms' layout objects. The pairs on the forms are
the child's heat flow, the parent's heat flow, the thermal gradient measured and corrected, and the
interval conductivity. The gradient's temperatures at the top and bottom also have uncertainties,
but no column of the upload template maps to them, so they are on no form.

How it is built:

- **The group** is django-mvp-forms' `Join`, labelled with the value's label. Each member keeps its
  own help text and errors, which the join draws under the row.
- **Two numbers and one unit.** A `Join` member must be a single input or select, and a quantity
  is a number and a unit drawn as one multi-widget, which a `Join` refuses. So the value and the
  uncertainty are each entered as a plain number in their field's base units, and one unit choice,
  `<value>_unit`, stands for both. The form's `clean` gives both numbers the chosen unit and stores
  them in base units. A stored value is shown in base units, so a form saved unchanged stores the
  same numbers. A number entered in another allowed unit is converted, both numbers alike. Today no
  paired field allows a second unit, so the unit choice holds the base unit alone.
- **The "±".** From django-mvp-forms 0.8.0 a `Join` holds text between its members, so the "±"
  is crispy's `HTML("±")` between the value and the uncertainty. The uncertainty is named by its
  own label.

**ADR:** none — a layout inside these forms.

## How a form saves its related rows

From 009.

### Related rows are fields on the record's own form

FairDM's edit page takes one form. A child's nine corrections, an interval's probe metadata and a
parent's children are fields on that record's form, and the form writes the rows they stand for
after the record: at once on `save()`, or through `save_m2m()` when saved with `commit=False`, as
Django writes a model form's many-to-many data. An inline formset was weighed and not taken: the
rows are fixed (nine correction types, at most one probe row, a choice of existing children), and
a formset would need the approved screens rebuilt to look the same. Detail in `research.md`.

**ADR:** none — local to these forms, and ordinary Django.

## FairDM and the packages the forms rest on

From 009.

### What FairDM provides, and what it does not

FairDM is pinned at `f69c9cb`. Its main branch has moved two commits since, to `2bebf29b`: the move to
Django 6.0 and the development accounts moving to example.com. Neither touches forms, so the
specification needs nothing from a newer FairDM.

Two gaps exist at both commits, and planning has to answer them:

- **The edit details page takes one form.** `EditDetails` in `fairdm/core/editing.py` uses the
  registry's form class and has no inline rows, unlike the key dates and identifiers pages, which do.
  Corrections (FR-009) and probe metadata (FR-010) are separate rows from the record being edited, so
  they need either an inline-capable edit page in FairDM or a portal form that saves them itself.
  Under the constitution (Article XIII) the first is preferred if FairDM will take it. Any request
  for it is filed in this repository for the maintainer to take upstream.
- **No page adds a sample or measurement.** FairDM's own roadmap item for create pages is marked
  delivered, but at the pin only projects and datasets have one. This feature does not depend on it.

### Sibling specifications

FS-005 (#287) owns the API representations of these records and FS-003 (#288) their overview pages.
Neither depends on this feature, and this feature depends on neither.

### The FairDM pin moves to dd55cb5

FairDM's quantity fields drew an empty number box on every edit page, so none of these forms
could be saved (#307). FairDM fixed it at `dd55cb5`, where a quantity is edited as a number and a
unit and the stored value shows in base units. The pin moves there from `f69c9cb`, which brings in
three other FairDM changes:

- **Django 6.0.** FairDM now requires it. Django 6.0 drops a column without `CASCADE`, so
  migration `heat_flow.0005` failed on an empty database: it dropped the old surface heat flow's
  key while a child's parent foreign key still pointed at it. The drop now comes after that
  foreign key is repointed, just before the old model is deleted. The final schema is unchanged,
  and a database that has already applied the migration is unaffected.
- **The development accounts moved to example.com.** FairDM's accounts now include
  `regular.user@example.com`, which the demo data also creates, so the demo-data test counts
  distinct addresses rather than a fixed ten.
- **`fairdm.utils` is no longer an app and `fairdm.menus` is one module.** The portal imports
  neither path that moved.

The site's elevation already accepts metres and feet. No other field the specification covers
asks for a unit choice.

**ADR:** none — a dependency move, recorded in the changelog with the feature.

### django-mvp-forms moves to 0.7.0

From 0.7.0 the form pack draws a multi-widget's parts as one joined control when every part is an
input or a select, so each quantity's number and unit sit in one row with nothing added to
django-pint's fields. The portal gets django-mvp-forms through FairDM and django-mvp, both of which
accept 0.7.0, so the lockfile moves and no requirement is declared here, as for the rest of the
stack FairDM supplies. The forms now import `mvp_forms` directly, for Tom Select, so it joins the
list of modules the dependency check accepts through FairDM.

**ADR:** none — a dependency move.

### The FairDM pin moves to v0.2.0

FairDM v0.2.0 (`bea306dc`) brings the record fields above, and
django-mvp 0.30, which adds a side panel to overview pages and a filter panel to list pages.
django-tomselect comes in with it, and django-addanother and django-autocomplete-light go. The
portal imported neither of those two. The site and measurement overview pages and the project and
dataset lists render with no script errors at this pin.

**ADR:** none — a dependency move.

## Tests the forms changed

From 009.

### Existing tests changed by the stored empty status

Removing the stored `-` changed what some existing tests assert. Each was edited in the stored value
only, `-` or the removed unspecified choice becoming an empty status: the importer's correction
tests, the model's correction validity tests, three quality-score cases, the test factory's default
and two fixtures. Two of this feature's own earlier form tests were replaced, because the follow-up
work reversed what they described: a stored term is now drawn from the form's initial value, and a
decimal with too many places in its own unit is refused rather than rounded. The export tests'
expected cells did not change, which is the check that the published file has not moved.

One more existing test changed earlier, with the move to a newer FairDM: the demo data's account
count. FairDM's development accounts moved to `example.com`, so the portal and FairDM now share
`regular.user@example.com`, and the test counts the distinct addresses instead of a fixed ten.

**ADR:** none — test maintenance that follows the decision above.

## Where the code differs

Checked against the code at the commit linked above. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### Who the forms are for

- **A record's edit page is reached from its header, and the record has no discussion page** ("How a researcher's records reach their dataset"; the session 2026-10-20 question on create pages). The edit page is FairDM's `EditDetails` (`fairdm/core/editing.py` at FairDM 0.9.0), reached through the **Edit** button in a record's header, which replaced FairDM's Manage menu, at `/samples/<uuid>/edit/` or `/measurements/<uuid>/edit/`. FairDM still has no page that adds a sample or a measurement (FairDM [FS-013](https://github.com/FAIR-DM/fairdm/tree/main/specs/013-samples), [FS-014](https://github.com/FAIR-DM/fairdm/tree/main/specs/014-measurements)).

### What each form covers, and in what order

- **A site has no elevation datum** (the sketch line "Site coordinates are latitude and longitude only, elevation and datum side by side", in research.md). fairdm-geo dropped the elevation datum vocabulary, `project/heat_flow/migrations/0006_fairdm_0_3.py` removed the column, and a site's elevation is in metres above mean sea level. `HeatFlowSiteForm` groups the coordinates, the elevation and the environment under Location, with no datum.
- **An interval's vertical depth is on its form and is still replaced on save** ("An interval's vertical depth stays calculated"). `HeatFlowIntervalForm.Meta.fields` includes `vertical_depth`, and `HeatFlowInterval` inherits fairdm-geo's `VerticalInterval.save` (`fairdm_geo/core/models/base.py`, at the pinned commit `93735d1`), which sets it to the distance between the top and the bottom whenever both are set, so a vertical depth typed on the form is not kept. The question is still open.

### Terms typed as text

- **A single-term field accepts the vocabulary's own "unspecified" concept** ("Read:": "An empty field stores no term"). `ConceptTextField.clean` gives the vocabulary's `unspecified` concept for text naming it, where the vocabulary holds one; for any other single-term text it calls `resolve_term`, which gives no term for blank text or `unspecified`. How a term is matched, by identifier, label, hidden label or alternative label, is FS-001's. The reading is in `project/heat_flow/vocabularies/__init__.py`, a package, not `project/heat_flow/vocabularies.py`.

### Corrections

- **No migration 0018** ("Unspecified is no status", "An unspecified correction is stored with no status", and research.md's "Unspecified is no status" and "Smaller findings": "one schema-and-data migration for the correction status, numbered after 0017"). The heat flow migrations were started again (#326) and end at `0010_singular_vocabulary_names.py`. `HeatFlowCorrection.status` (`project/heat_flow/models/child.py`) is declared `blank=True, default=""` in them, and no migration turns a stored `-` into an empty status.
- **The valid statuses come from the IHFC vocabulary** (research.md, "Unspecified is no status": "`-` removed" from "The valid statuses of each correction type"). `HeatFlowCorrection.valid_statuses` reads each correction type's collection in the IHFC `heat-flow-correction` vocabulary (`STATUS_COLLECTIONS`, FS-001), and `HeatFlowForm.status_choices` offers the empty "Unspecified" entry and those statuses.
- **A comment about a correction has nowhere to go for now** ("No comment for each correction" and the session 2026-10-22 question: "A comment about a correction goes on the record's discussion"). `project/ghfdb/plugins.py` takes FairDM's Discussion page out of every record type until fairdm-discussions works with django-comments-xtd 3 (FS-013). The child's form still carries no comment for each correction, and `HeatFlowCorrection.comment` is still kept untouched by a save.

### The parent and the children it rests on

- **The parent's form offers and marks the parent's own children, not every child at its site** ("A record from another interval or site is refused on save": "the parent's form a child at another site"; "The parent's form manages only the children the researcher may change": "the children at the site"). `ParentHeatFlowForm.children` returns the child heat flows whose `parent` is this record, the ones its quality reads, and `clean_relevant_children` refuses any other child with the code `other_site`, a child at the same site linked to no parent or to another included (`test_a_child_at_the_site_that_is_not_the_parents_is_refused_and_nothing_is_written`). Why: a fix made in review of the build, so the form marks exactly the children whose relevance the parent's quality reads.

### A value and its uncertainty

- **Every quantity is stored in base units** ("A value and its uncertainty are one group, with one unit"). That holds beyond the paired fields: a site's elevation entered in feet is stored in metres, because django-pint's `QuantityField.get_prep_value` stores every quantity in its field's base units.

### FairDM and the packages the forms rest on

- **FairDM is 0.9** ("The FairDM pin moves to dd55cb5", "The FairDM pin moves to v0.2.0"). `pyproject.toml` asks for `fairdm>=0.9.0,<0.10.0` and the lock holds 0.9.0, with django-mvp 0.45.5 and django-mvp-forms 0.11.3, and fairdm-geo is pinned to `93735d1`. The pieces the forms use are where the sections name them: `EditDetails`, which still takes one form and passes the request to a form that accepts it; `fairdm.contrib.autocomplete.fields`; `fairdm.utils.location.forms.LocationField`; `SampleFormMixin` and `MeasurementFormMixin`. django-crispy-forms is declared directly in `pyproject.toml`.
- **The vocabulary fields come from django-controlled-vocabularies** (research.md, "What already exists": "research_vocabs' own form fields are choice fields"). The models' fields are `controlled_vocabularies.fields.ConceptField` and `MultiConceptField`, which `heat_flow_formfield` turns into `ConceptTextField`s; research_vocabs is no longer a dependency.

### Tests the forms changed

- **The migration tests for the correction status are gone with the migration** ("Existing tests changed by the stored empty status"). `tests/test_migrations.py` holds no test of a `-` row read as empty after migrating. The other checks named stand: `tests/test_ghfdb/test_resources/test_export.py::TestGHFDBExportCorrectionStatus::test_an_empty_status_exports_a_dash` and `tests/test_heat_flow/test_serializers.py::TestHeatFlowSerializer::test_a_correction_with_no_status_is_listed_with_a_null_status`.
