# FS-003 decisions

Built from:

- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/011-heat-flow-overview-pages/decisions.md (all of it: the opening, why this is a feature, the agreed reading, D1 to D23, FairDM, dependencies and the build decisions line)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/011-heat-flow-overview-pages/spec.md (Clarifications, all five questions of the session of 2026-10-20)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/007-quality-scores/decisions.md (the opening, D21, D37 and D40 on the measurement page, and D38 and D39; the opening, D38 and D39 are also FS-002's, and the rest is FS-002's)

Each section below keeps its own D-numbers, and the R-, FR-, SC- and US-numbers it cites belong to the old specification named in the "From" line above it: 011, the heat flow content on the site and measurement overview pages, or 007, the quality scores. Both old specifications have a D21, so a number is read against the "From" line it sits under. A D-number of 011 refers to this file; an R-number of 011 to [research.md](research.md). A D-number of 007 other than D21, D37, D38, D39 and D40 refers to [FS-002's decisions](../002-quality-scores/decisions.md), and an R-number of 007 other than R6 to [FS-002's research](../002-quality-scores/research.md). A T-number names a task in the old specification's task list, which was not carried over: 011's [`tasks.md`](https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/011-heat-flow-overview-pages/tasks.md) and 007's [`tasks.md`](https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/007-quality-scores/tasks.md); `plan.md` is 011's [`plan.md`](https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/011-heat-flow-overview-pages/plan.md), also not carried over. "The sketch" is the page sketch 011 was built from, [`sketch.md`](https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/011-heat-flow-overview-pages/sketch.md). FS-002 is this repository's specification of the quality scores, FS-007 of the published structure through the API and FS-011 of the demo data; "007's spec" and "011" with no prefix name the old files themselves. Issue numbers are this repository's. 007's D21, D37 and D40 were written for a measurement page that FairDM's overview pages have since replaced (#263), and 011 was written against an older FairDM. Those sections are kept as they were; "Where the code differs", at the end, says what the code does now.

## How these decisions were taken

From 007.

These are the decisions taken during this feature, and why. Rationale too detailed for
[spec.md](spec.md) lives here. The trail of approvals lives on the feature's issue.

From 011.

Rationale too long to inline in the spec, and the ambiguities resolved without asking. Nobody was
interviewed for this specification, so every reading below was made from the request, the
repository and FairDM, and is recorded here so it can be overruled.

### Build decisions (2026-10-20)

Made while planning and building, after the sketch was passed.

## What the pages cover

From 011.

### Clarifications (011, session 2026-10-20)

- Q: Is the depth interval's page in scope, when the request names the site, child, gradient,
  conductivity and parent pages? → A: Yes, at the lowest priority. The request opens with "every
  site and measurement", an interval is a sample with a page of its own, and without this feature
  that page and every measurement page on an interval would say no location is recorded, because
  the site holds the location (ADR 0023).

### Why this is a feature

After this work, a visitor can read on a heat flow record's own page what makes it a heat flow
record: a site's parent value, quality and intervals, a child's gradient, conductivity, corrections
and quality, and the same for the gradient, conductivity, parent and interval. Today that needs the
API or a download. That is several new ways for a user to work with the site, and no existing spec
describes the record pages, so it is a feature.

### The agreed reading

Every heat flow site, depth interval and heat flow measurement page shows the heat flow content
that belongs to its record, on top of what FairDM's shared overview page already shows. A site
shows its parent value and quality and the intervals and children beneath it. A child shows the
gradient and conductivity it was calculated from, its corrections and how its quality code was
reached. A gradient, a conductivity and a parent show their own records, the children they relate
to, and their own quality. An interval shows its depth range, its rock and its probe metadata. Every
page links to the records it names and shows only the ones the visitor may open. Forms (#286), API
representations (#287) and the published-structure API (FS-007) stay outside it.

### D1. The interval's page is in scope, at P3

The request lists the site, child, gradient, conductivity and parent pages, and opens with "every
site and measurement in the portal has an overview page". An interval is a sample with a page of its
own. Leaving it out would leave one page in the record without heat flow content, and would leave
the location problem in D2 unsolved for the interval itself. It is the lowest priority because a
reader usually reaches it from a page that already names its depth range.

**ADR:** none — scope of this feature, recorded in the spec.

### D7. Who the stories are about

"Visitor" is anyone reading the portal, signed in or not, limited by FairDM's visibility rules. It
is the request's "most people outside the assessment team", and G7's "anyone, no account required".
It is a word for this spec, not a role, so CONTEXT.md gains no entry.

**ADR:** none — vocabulary of this spec only.

### D8. Success criteria come from the request's last sentence

"It should answer their questions without a trip to the API or a download" is the measure. SC-001
makes it checkable: every value in a release row is readable on one of the pages involved, with the
publication's own columns on the dataset page FairDM already provides.

**ADR:** none — how the success criteria were derived.

### Dependencies

None open. FS-002 (quality scores) is delivered. The sibling requests #286 and #287 touch other
surfaces and neither waits on this one.

## How a child's and a parent's quality are shown

From 011.

### Clarifications (011, session 2026-10-20)

- Q: What does "how it was reached" mean for a child's quality code? → A: What FS-002's quality card
  showed: the gradient's and conductivity's own scores beside the corrected scores the child's
  corrections produced, the U-score and M-score built from them, the flags and the scheme revision.
  Showing the criteria and penalties behind each score is not part of this feature. The quality
  scores guide explains them.

- Q: What does "how it was reached" mean for a parent? → A: Which children its quality rests on, by
  the inheritance rule. A parent's value is designated by curators and is not explained by the page
  beyond its comment and its children.

### D3. "How it was reached" means what FS-002's quality card showed

For a child, the request asks for "its quality code with how it was reached". FS-002 built a card
for exactly this: the own scores beside the corrected scores, the U-score, the M-score, the flags
and the revision (007's US-5, FR-018). It is the reading the portal already settled on. Showing
each criterion and penalty would be a second feature, and the quality scores guide already explains
them.

For a parent, its quality is inherited from its children, so the explanation is which children it
rests on. Its value is designated by curators, and the page does not try to explain a designation
beyond the curator's comment and the children listed.

**ADR:** none — a reading of the request, recorded in the spec.

### D4. This feature takes over 007's page story

007's US-5 and FR-018 describe a child's page, and a gradient's and conductivity's page, showing
their scores. That page was removed when FairDM replaced its measurement page with the overview, and
the card has been on no page since (#263). 011's US-1 and US-3 now carry that behaviour. The build
edits 007's spec so US-5 and FR-018 point at 011 and read as current, in this feature's pull
request, without strike-through. The tests FS-002 wrote for the card, skipped since #263, are either
brought back against the new pages or replaced by this feature's own.

**ADR:** none — a hand-over between two specs.

### D11. The parent's inheritance rule moves onto the model

Which children a parent's quality rests on was worked out inside `refresh_quality`. The page has
to name them (FR-019), and a second copy of the rule could disagree with the score, so it becomes
`ParentHeatFlow.quality_basis()`, called by both.

**ADR:** none — the rule is FS-002's (ADR 0004 covers the portal computing the scores); this
moves it, it does not change it.

From 007.

### D21 — Measurement pages show quality through a template override

The framework's measurement page is a placeholder. It shows a name, a UUID and two links, and has
no extension point. The portal overrides that one template (`templates/measurement/detail.html`, as it already
overrides the dataset page). It keeps the placeholder's content and adds a quality section for a
child, a gradient and a conductivity, which reads only stored values.

The framework serves this page for a measurement in any dataset, published or not, with no
visibility check (`fairdm/core/measurement/views.py`, a plain `DetailView` over `Measurement`).
Before this feature the page showed only a name, a UUID and two links. Now it also shows scores
derived from the record. The gap is the framework's, and FS-002 widens what it exposes. It is
recorded here and raised with FairDM, not patched per page in the portal. The UUID is not
enumerable, which limits the exposure to someone already holding the link.

**ADR:** none. Local to how this feature shows its scores.

### D37 — The measurement page picks its card from the content type, and tests read `data-quality` hooks

**Decision:** `templates/measurement/detail.html` selects the card with
`measurement.polymorphic_ctype.model` (`heatflow`, `thermalgradient`, `intervalconductivity`) and
an explicit `{% if %}` chain, with no view change and no model property. Each value a test needs is
a `data-quality` element carrying `data-value` (the stored value, locale-free), `data-state`
(`determined` or `not-determined`) and, for a score, `data-missing`; the missing-information mark is
a nested `data-quality-mark` element with visible text. A score of `None` is written as "not
determined" and never as a number.

**Why:** the task rules out view and model changes, and `_meta` is not reachable from a template. The hooks keep the
tests on values and states, never on wording or classes. The content type costs one query per page
whatever the number of corrections.

**Revisit if:** FairDM gives measurement pages a per-model template or extension point.

**ADR:** none - local to one template.

### D40 — The measurement page is built from the component library's cards

**Decision:** The quality cards are Cotton components under `templates/cotton/card/quality/`,
built on the library's card, badge and data field components. The page's own "Measurement
Details" card uses the same components. Every class the page uses is one the stylesheets it loads
define. This replaces the include partials and the Bootstrap class names D21 started from.

**Why:** the page loads the component library's stylesheet and no other framework, so the
Bootstrap names matched no rule: the definition lists had no layout, the mark had no colour and
the captions meant for screen readers were visible. The repository's Django standard also makes a
reused piece of template a component and never an include. Two label and value pairs are written
out with the data field's markup, because a badge is a `div` and would end the paragraph the data
field wraps its value in.

**Revisit if:** the badge component can be placed inside a data field.

**ADR:** none - it follows the repository's template standard.

## Where a record's location comes from

From 011.

### Clarifications (011, session 2026-10-20)

- Q: Which location do the interval and measurement pages show? → A: The site's, said to be the
  site's. FairDM falls back to the sample's location, and an interval has none.

### D2. Interval and measurement pages show the site's location

A site holds the location, and an interval and its measurements hold none (ADR 0023). FairDM's
measurement page falls back to the sample's location, and the sample of a child, gradient or
conductivity is an interval, which has none, so every one of those pages would say no location is
recorded. The pages show the site's location and say it is the site's, as FairDM does when it falls
back to a sample.

**ADR:** none — what the pages show; ADR 0023 already decides the site holds the location.

## What a visitor may see

From 011.

### Clarifications (011, session 2026-10-20)

- Q: Does a visitor see records from datasets they may not open? → A: No. Each listed record is
  shown only when its own page would open for the visitor, the same rule FairDM applies to the
  records it already lists, and hidden records are counted, never named.

### D5. A list of related records shows only what the visitor may open

FairDM already applies this rule to the records its shared pages list: a record in a dataset the
viewer may not see is counted and never named. The heat flow lists follow the same rule, decided
for each listed record by whether its own page would open. A site and its records normally sit in
one dataset, so this rarely shows, but nothing enforces that.

**ADR:** none — FairDM's existing visibility rule, applied.

From 007.

### D39 — Three review findings are recorded and not changed here

**Decision:** The code review raised three points this feature leaves as they are.

- A parent's quality code is inherited from every child attached to it, including one written by
  an upload no curator has approved yet. Issue #262 carries the question of which children a
  public parent rests on.
- The measurement page shows the new scores for a record in an unpublished dataset to anyone who
  holds its address. That is the gap D21 records, and issue #261 carries it.
- Saving a parent writes back the quality the instance held when it was loaded. D19 stands:
  saving a parent does not recalculate it.

**Why:** the first is a decision about visibility that the specification never took, and it
depends on what issue #243 settles about uploads that write into another dataset. The second is
the framework's view, which this feature does not own. For the third, no path in the portal saves
a parent it loaded before one of its children changed, except the import's parent pass, and the
child pass that follows it in the same transaction recalculates every parent it touched.

**Revisit if:** code is added that holds a parent across a change to its children and then saves
it. Then a parent's own save must end with its inherited values.

**ADR:** none - it records where three review findings went.

## Long lists

From 011.

### D6. Long lists are cut and counted, not paged in place

A site can carry hundreds of intervals. The spec asks that a page show part of a long list, say how
many more there are and offer a way to see them, and leaves the cut-off and the route to planning.
FairDM's own lists do the same (ten measurements on a sample, eight siblings on a measurement).

**ADR:** none — superseded in detail by D10, a page detail.

### D10. Long lists show twenty and a "Show all" link

Intervals on a site and children on a gradient, conductivity or parent are cut at twenty, say
how many more there are, and link to the same page with `?show=all`, which lifts the cut. The cut
of twenty was ruled by eye at the sketch. The link replaces FairDM's disabled placeholder, which
would not meet FR-007. A site's children are listed under their interval and are not cut.

**ADR:** none — a page detail, set by the sketch, that nothing else inherits.

## How the content reaches FairDM's page

From 011.

### FairDM

The spec is written against the pinned FairDM, f69c9cb. FairDM's default branch is at 2bebf29b, two
commits ahead (Django 6.0, and development accounts moved to example.com). Neither touches the
overview pages, their plugins or their guide, so this feature needs nothing from a newer FairDM.

What the build extends, at f69c9cb:

- `<app_label>/<model_name>_overview.html` gives a type its own page, extending
  `sample/sample_overview.html` or `measurement/measurement_overview.html` and filling
  `overview.properties`, `overview.result`, `overview.badges`, `overview.location` and the rest.
- `fairdm.core.sample.plugins.Overview` and `fairdm.core.measurement.plugins.Overview`, both
  `TypedOverviewPlugin` subclasses, hold what a page computes, as methods a portal can override.
- `docs/portal-development/overview-pages.md` in FairDM describes both.

The quality card components FS-002 built are still in `templates/cotton/card/quality/`, and
`tests/test_templates/test_measurement_detail.py` holds their skipped tests.

### D9. Each type's content reaches FairDM's page through a template tag

FairDM's overview has one plugin per base model and no hook for a type's own context, and its
plugin registry cannot replace a registration (research R1). A type template is the one route
that reaches the page, so the visitor-dependent lists are gathered by a template tag that hands
the record and the visitor to `HeatFlowPage`, cached once per render.

**ADR:** docs/adr/0024-a-heat-flow-pages-content-comes-through-a-template-tag.md

### D16. US1 ports the other pages onto `HeatFlowPage` unchanged

The sketch's module functions are deleted with the module, but the other five pages still need
their content until their own stories rebuild them test-first. `HeatFlowPage` therefore carries
`for_site`, `for_interval`, `for_gradient_or_conductivity` and `for_parent` with the sketch's
logic, now reading the shared `opens`, `split` and `listing`. One test asserts that `context()`
reaches a method for every type. The tag still reads `?intervals=all` so the site template's
link keeps working; the site story moves it to `?show=all` with its template. The four methods
are documented in `docs/guides/record-pages.md` so the docs check is clean, and each story that
rebuilds one updates that row.

**ADR:** none — a stage in building the feature.

## The release columns on the pages

From 011.

### D15. SC-001 reads "on the child's page or a record it links to"

SC-001 names the child's, parent's, site's and dataset's pages, while the spec's own stories put
the gradient's, conductivity's and interval's release columns on those records' pages. The plan
takes the reading the stories imply: every release column is shown on the child's page or on a
record it links to, and a test reads the columns from the export resource and finds each one on
its page. The spec's wording is the maintainer's to settle before the specification is approved.

**ADR:** none — reading of a success criterion.

### D22. The release columns the page test reads are the ones the export resource writes

**Decision:** the SC-001 test takes the names in `GHFDBExportResource.Meta.export_order` that
the resource also carries a field for, compared ignoring case. That is 63 columns. It does not
take the resource's own field list, which includes every model field (`uuid`, `measurement_ptr`
and so on), and it does not take the order's names alone, which list nine columns the resource
has no field for (`ID_parent`, `quality_parent`, `quality_child`, `Quality_Code_Child`,
`Quality_Score_Parent`, `Reviewer_name`, `Reviewer_comment`, `Review_date`, and `ID` as a
published column). The model's `id` field matches `ID` by name, so `id` is mapped to the
child's `ghfdb_id`, the child's own identifier.

**Why:** the task asks for the columns the resource writes, read from the resource. Neither list
on its own is that, and a hand list is not allowed.

**Revisit if:** the half-landed column work behind the xfailed tests in
`tests/test_ghfdb/test_resources/test_export.py` is finished, and the resource declares the nine
columns it lacks. The test then fails on each until the table names a page for it.

**ADR:** none — test method.

### D23. The release columns with no page of ours got a field on the page that could hold them

**Decision:** `ref_igsn` is shown on the interval page (`for_interval` returns `igsn`).
`data_reference` and `publication_reference` are shown on the child's determination card from the
dataset's data reference and related literature. The child's corrections and its relevance carry
`data-field`, as does the parent's value.

**Why:** the table must name a page for every column. FairDM's shared page shows the identifiers
and the citation but marks nothing a test can find. The two reference columns are always empty in
the export, so the child's fields read the dataset's own references, the nearest stored source.

**Revisit if:** the export fills those two columns from a stored value, or the maintainer prefers
them named under the dataset page.

**ADR:** none — placement of fields.

## Development data for the page states

From 011.

### D12. The walkthrough states come from the demo data command

The sketch's states were seeded by hand. The development seeding path makes them, on the first
dataset of a run, so anyone with a development database can reach every state the pages answer
for.

**ADR:** none — development data only.

### D19. The page states are made on the first complete dataset, from records moved, not added

**Decision:** with `--page-states` (D20), `seed_demo_data` calls `DemoGraph.vary_page_states` on the first dataset of the run
whose assessment is complete (public and published), and passes the run's first dataset, which is
private and unpublished, as the place hidden records go. The step moves existing records into
that dataset and adds only empty intervals, so a run still makes the same number of datasets,
sites and children.

**Why:** the first dataset of a run is only described, so it is private. A visitor cannot open
its sites, and a state such as "an interval in a dataset the visitor may not open" needs a site
the visitor can open. Moving records leaves the counts that the command's size tests assert
(four datasets, eighty sites, two hundred children) as they were.

**Revisit if:** the order of assessment states in `STATE_PLAN` changes, or the command is asked
to make more children to show a cut list with children in every interval.

**ADR:** none — development data only.

### D20. The page states are made only when `seed_demo_data --page-states` asks for them

FS-011's command tests promise that a default run scores every record under the current scheme
revision, matches a fresh recalculation and gives every site its own coordinates. The page
states need the opposite: a stale score, an unscored child and a site with no location. Those
promises stay true for a default run, and the states are made only when `--page-states` is
passed. A test asserts a default run varies nothing. This change was made directly
to finish T007: one option, one guard and the tests' fixture.

**ADR:** none — development data only.

## Tests, and where open points went

From 011.

### D14. Design review: approved, findings carried into the plan

The design review approved the plan with no critical or high finding. Each medium and low
finding was a small edit and was made in `plan.md`, `tasks.md` and `research.md` rather than
carried as a watch item:

- The child's quality card reads its gradient's and conductivity's scores from the records the
  visitor may open, so a hidden one shows no score (FR-006).
- `<c-heat_flow.field>` carries `data-field` and a `not-recorded` state, and every page test
  asserts its story's fields by it.
- Interval lithology and child methods are prefetched on every list.
- The stale notice, the interval and site links, and FairDM's shared page are tested on every
  page that carries them.
- Cut-list tests set the cut small instead of pinning twenty, and the parent's
  relevant-first order is not asserted.
- A record's site is read from the existing `site` properties, with no helper.
- `for_source` is named `for_gradient_or_conductivity`, since `IntervalConductivity` already has
  a `source` field.
- T007 stays (D12) and the review app's command is named in the plan.

The stories build in order on the feature branch, one at a time, because all five extend one
class and one guide page.

**ADR:** none — plan corrections local to this feature.

### D13. FS-002's card tests move to the pages that now carry the card

`tests/test_templates/test_measurement_detail.py` has been skipped since #263. Its child-card
tests move to the child page's module and its measurement-card tests to the gradient and
conductivity modules, unskipped, with fixtures pointed at the overview pages and assertions
unchanged. The old module is deleted.

**ADR:** none — test placement.

### D17. Repairs to the pages and fixtures the sketch and FS-002 left behind

- `heatflowinterval_overview.html` named the icons `arrow-up` and `arrow-down`; the registry has
  `arrow_up` and `arrow_down`, and the page raised `IconNotFoundError` when rendered. Fixed in
  passing, since the page could not otherwise be rendered by the smoke test of the tag library.
- FS-002's card fixtures could not run against the page: they built records in datasets that
  are not published, and the `conductivity` fixture passed `location=[]`, a field since renamed
  `conductivity_location`. The `page` and `query_count` fixtures now read the page signed in as a
  superuser, who may open every record; the field name is corrected. No test body changed.
- The `field` component's `data-field` and `not-recorded` state moved from T002 to T003, because
  the page test that drives them is a child-page test.

**ADR:** none — repairs to test support and a sketch template.

### D18. US1's changes to existing tests are formatting and fixture repairs

Seven existing test modules were flagged as changed after US1. Four (`test_demo`,
`test_refresh_quality`, `test_child`, `test_quality`) parse to the same syntax tree before and
after: formatter output only. `test_signals` carries the linter's automatic fixes (nested `with`
blocks joined, one unused import removed) with no assertion changed. `tests/test_templates/
conftest.py` and `test_measurement_detail.py` are the fixture repairs and test moves of D13 and
D17. Accepted.

**ADR:** none — test housekeeping.

### D21. Two of FS-002's measurement card tests could not move unchanged

**Decision:** `TestMeasurementCard` moved into the gradient and conductivity page modules,
unskipped. Two things changed to let it run:

- The `child`, `gradient`, `conductivity` and `probe_interval` fixtures in
  `tests/test_templates/conftest.py` now build their records in the published dataset. The
  child page showed FairDM's "only people with access can see this" notice for a record in an
  unpublished dataset, and `test_the_placeholder_alert_is_gone` counts every alert. No test
  body changed for this one.
- `test_a_measurement_of_another_type_shows_no_card` asserted `card.cards == []` for a parent.
  The parent's page now carries its own quality card (`data-quality-card="parent"`), so the test
  is renamed and asserts `["parent"]`: another type shows its own card and not the gradient's
  or the conductivity's. This is a changed assertion in a test written for FS-002, made because
  the premise (no other type has a card) stopped being true when the parent card was added.

**Why:** the first is a fixture repair of the kind D17 made. The second cannot be satisfied
without removing the parent's card, which US4 and plan.md › Templates and components require.

**Revisit if:** the maintainer prefers the test dropped, or a measurement type with no card is
added.

**ADR:** none — test placement.

From 007.

### D38 — The correction-status change leaves this feature and is decided on its own issue

**Decision:** T005 is not built here. Issue #258 carries the question, with the evidence from
research R5 and the two possible fixes. US2 is accepted without it: scenarios 3 and 5 are
demonstrated through `QualityScheme` and the rule classes, and their model-level cases follow that
issue. Three other open points are tracked the same way: the borehole reading of scenario 6 (D13)
on #259, the untimed first scoring run (D20) on #260, and measurement page visibility (D21) on
#261.

**Why:** the change alters an assertion FS-001 pins, and no 007 requirement names that
validation (D24). It needs someone who knows the data to choose between widening the accepted
values and replacing them. That choice was not available while the feature was being built, and
holding five finished stories on it helps nobody. The scoring code already handles both cases, so
nothing here has to change when the issue is settled.

**Revisit if:** issue #258 is settled. Then add the two model-level cases to
`tests/test_heat_flow/test_models/test_child.py`.

**ADR:** none - it records where an open question went.

## Where the code differs

Checked against the code at the commit the consolidation started from. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### How a child's and a parent's quality are shown

- **There is no measurement page of the portal's own, and no `templates/measurement/detail.html`** (007's D21: "The portal overrides that one template (`templates/measurement/detail.html`…)"; 007's R6 in [research.md](research.md): "`/measurement/<uuid>/` is served by the framework's `MeasurementDetailView` with the template `measurement/detail.html`"). FairDM's `Overview` plugin in `fairdm.core.measurement.plugins`, a `TypedOverviewPlugin`, serves a measurement's page and looks for a template named after the record's type. The portal provides one per heat flow type under `project/heat_flow/templates/heat_flow/`, each extending FairDM's `measurement/measurement_overview.html` or `sample/sample_overview.html`. Why: "Update FairDM to its current version" (#263) removed the placeholder page, and 011 built the type templates (011's D9, ADR 0024).
- **Each page places its own quality card; nothing picks a card from the content type** (007's D37: "`templates/measurement/detail.html` selects the card with `measurement.polymorphic_ctype.model` … and an explicit `{% if %}` chain"). `heatflow_overview.html` places `<c-card.quality>` (`templates/cotton/card/quality/index.html`), `thermalgradient_overview.html` and `intervalconductivity_overview.html` place `<c-card.quality.own>` (`own.html`), and `parentheatflow_overview.html` places `<c-card.quality.parent>` (`parent.html`), which 007 did not have. The `data-quality`, `data-value`, `data-state`, `data-missing` and `data-quality-mark` hooks D37 describes are still the ones the cards write (`score.html`, `grades.html`) and the tests read.
- **There is no "Measurement Details" card of the portal's own** (007's D40: "The page's own 'Measurement Details' card uses the same components"). The header, fact sheet, people, identifiers and citation are FairDM's shared page. The quality cards are built on django-mvp's `<c-mvp.data_field>`, the name `<c-data_field>` had before django-mvp prefixed its components (011's R3, #263).

### What a visitor may see

- **FairDM no longer serves a sample's or a measurement's page to a viewer who may not open it** (007's D21: "The framework serves this page for a measurement in any dataset, published or not, with no visibility check"; 007's D39, second finding: "The measurement page shows the new scores for a record in an unpublished dataset to anyone who holds its address"). In FairDM 0.9.0, which the portal requires (`pyproject.toml`, `fairdm>=0.9.0,<0.10.0`), `TypedOverviewPlugin` in `fairdm/core/plugins.py` checks every sample and measurement page through the base model's `visible_to` and answers anyone who may not open the record with a 404 (`_visible_through`, `TypedOverviewPlugin.handle_no_permission`). Every heat flow page is a `TypedOverviewPlugin` page, so the gap D21 and D39 record appears closed upstream. #261, which carries it, is still open, and no test in this repository asks for a heat flow page in an unpublished dataset as a stranger.

### How the content reaches FairDM's page

- **The portal is written against FairDM 0.9.0, not f69c9cb** (011's FairDM section: "The spec is written against the pinned FairDM, f69c9cb"). The routes 011 names are still the ones used: `fairdm.core.sample.plugins.Overview` and `fairdm.core.measurement.plugins.Overview` are `TypedOverviewPlugin` subclasses, and the type templates fill FairDM's `overview.*` blocks. FairDM's overview pages guide is now `docs/framework/guides/overview-pages.md` in FairDM, not `docs/portal-development/overview-pages.md`. FairDM still offers no per-type context hook, so ADR 0024 stands.
- **The skipped card tests and their module are gone** (011's FairDM section: "`tests/test_templates/test_measurement_detail.py` holds their skipped tests"). As 011's D13 and D21 planned, the module was deleted. The child's card tests are `TestChildCard` in `tests/test_templates/test_heatflow_overview.py`, and the gradient's and the conductivity's are `TestMeasurementCard` in `tests/test_templates/test_thermalgradient_overview.py` and `tests/test_templates/test_intervalconductivity_overview.py`, all running.
- **The tag reads only `?show=all`** (011's D16: "The tag still reads `?intervals=all` so the site template's link keeps working"). `heat_flow_page` in `project/heat_flow/templatetags/heat_flow_overview.py` passes `show_all` when `request.GET["show"]` is `all`, and the site's link in `heatflowsite_overview.html` is `?show=all#intervals`, as D16 said the site story would make it.
- **A term's label is read through one concept model** (011's research, the sketch's requirement 8 and *What already exists*: a `ConceptField` yields `research_vocabs.core.Concept` and a `ConceptManyToManyField` yields `research_vocabs.models.Concept`, and "nothing installed reads both"). The portal's vocabularies come from django-controlled-vocabularies, and the `labels` filter in `project/heat_flow/templatetags/heat_flow_overview.py` writes each concept's `display_label()` (`controlled_vocabularies.models.Concept`), one concept or a many-to-many manager of them.

### Development data for the page states

- **The page states are made only on request** (011's D12: "The development seeding path makes them, on the first dataset of a run"). As D20 decided, `seed_demo_data` calls `DemoGraph.vary_page_states` (`project/heat_flow/demo.py`) only with `--page-states` (`project/review/management/commands/seed_demo_data.py`), and a default run varies nothing (FS-011).
