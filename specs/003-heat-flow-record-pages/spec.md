# FS-003: Heat flow record pages

**Serves**: G7 (The published GHFDB freely reachable by anyone, no account required), G1 (Heat flow data held as a normalised relational model, designed for the science rather than for the spreadsheet)

Every heat flow site, depth interval, child heat flow value, thermal gradient, interval conductivity and parent heat flow value has an overview page, and most people who open one are not on the data assessment team: they are researchers deciding whether a value is comparable with theirs. FairDM draws the shared page every sample and measurement gets (FairDM [FS-009](https://github.com/FAIR-DM/fairdm/tree/main/specs/009-record-pages)), and the portal adds what makes the record a heat flow record, so the page answers the reader without the API or a download. A site's page shows its parent value and quality and its intervals from shallowest to deepest with the children determined over each. A child's page shows what it was calculated from, its corrections, the quality card that shows how its quality code was reached, and the parent it belongs to. A gradient's and a conductivity's pages show their own record, their own score and the children that use them. A parent's page shows its designation, the quality it inherits and the children that quality rests on. An interval's page shows its depth range, its rock and its probe. Because only a site holds a location (ADR 0023), every other page shows the site's. Every page links to the records it names, so a reader can walk the whole record from any point in it, and names only the records the visitor may open. Every column the release export writes can be read on the child's page or a record it links to. Scores are shown as stored; the portal calculates them in FS-002. A developer adds content to a page through one template tag (ADR 0024).

A **visitor** in these stories is anyone reading the portal, signed in or not. They may open a record's page once its dataset is public and published, or when they hold a level on the record, its dataset or its project (FairDM [FS-008](https://github.com/FAIR-DM/fairdm/tree/main/specs/008-credit-and-access)).

## User stories

### US-1 — A visitor reads a child heat flow value and what it was calculated from — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a child, **When** a visitor opens its page, **Then** its value is shown with its uncertainty and unit, and its method as vocabulary terms. **Given** a child with no method, **Then** the page says the method is not recorded.
2. **Given** a child with a thermal gradient and an interval conductivity, **When** a visitor opens its page, **Then** each one's value is shown with its unit and links to its page.
3. **Given** a child with no gradient, or no conductivity, **When** a visitor opens its page, **Then** the page says which one is not recorded and still shows everything else.
4. **Given** a child with corrections recorded, **When** a visitor opens its page, **Then** every correction is shown with its correction type and its status, and a correction with no status shows a dash in its status cell.
5. **Given** a child with no corrections recorded, **When** a visitor opens its page, **Then** the page says none are recorded. **Given** a correction recorded as not recognised, **Then** it is shown as recorded.
6. **Given** a child that belongs to a parent, **When** a visitor opens its page, **Then** the page links to the parent, shows its value and quality code, and says whether the child is marked relevant to it. **Given** a child with no parent, **Then** the page says it belongs to no parent.
7. **Given** a child, **When** a visitor opens its page, **Then** the page names its depth interval with its depth range and its site, and links to both.
8. **Given** a child with an empty field, such as its surface temperature, date acquired, expedition, GHFDB child ID or comment, **When** a visitor opens its page, **Then** the field says it is not recorded and is never shown as zero.

### US-2 — A visitor reads how a child's quality code was reached — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a child whose corrections changed its T-score, **When** a visitor opens its page, **Then** the gradient's own T-score and the child's corrected T-score are both shown, side by side. **Given** a conductivity, **Then** its own TC-score and the child's corrected TC-score are shown the same way.
2. **Given** any scored child, **When** a visitor opens its page, **Then** its quality code, U-score, M-score, seven perturbation flags, each with what its character says, and scheme revision are shown as stored.
3. **Given** a score reached with missing information, **When** a visitor opens the page, **Then** the score carries a "Missing information" mark in text, and so does an M-score that carries the mark. **Given** a score reached without it, **Then** it carries no mark.
4. **Given** a child with no gradient or conductivity, or whose score was not determined, **When** a visitor opens its page, **Then** the score says it is not determined and is never shown as zero. **Given** a child that has not been scored, **Then** its grades say not determined and its scheme revision says not yet calculated.
5. **Given** a child scored under a scheme revision that is not the current one, **When** a visitor opens its page, **Then** the page says its scores are stale and still shows them as stored. **Given** the current revision, **Then** no such notice is shown.
6. **Given** a child whose gradient or conductivity the visitor may not open, **When** a visitor opens its page, **Then** the quality card shows no own score for it.

### US-3 — A visitor reads a site's heat flow — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a site with a parent, **When** a visitor opens its page, **Then** the page shows the parent's value with its uncertainty and unit and its quality code, and links to the parent's page.
2. **Given** a site with no parent, **When** a visitor opens its page, **Then** the page says no parent value has been designated.
3. **Given** a site with several intervals, **When** a visitor opens its page, **Then** the intervals are listed from shallowest to deepest, by top, then bottom, each with its depth range and lithology and linked to its page.
4. **Given** an interval carrying several children, **When** a visitor opens the site's page, **Then** each child is listed under that interval with its value and quality code, and links to its page. **Given** an interval with no children, **Then** it says so. **Given** a site with no intervals, **Then** the page says none are recorded.
5. **Given** a site, **When** a visitor opens its page, **Then** its geographic environment, exploration method, exploration purpose and site type are shown as vocabulary terms, with its access geometry (top, bottom, length, vertical depth, inclination, azimuth and elevation) and where it lies (country, region, continent and domain). A field with nothing recorded says so.

### US-4 — A visitor reads a thermal gradient's or an interval conductivity's own record and score — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a gradient, **When** a visitor opens its page, **Then** its measured and corrected values are shown with their uncertainties and units. **Given** a gradient with no corrected value, **Then** it says so.
2. **Given** a gradient, **When** a visitor opens its page, **Then** the temperatures, the methods they were read by and the corrections at the top and bottom of the interval, the shut-in times and the number of temperature recordings are shown. A field with nothing recorded says so.
3. **Given** a conductivity, **When** a visitor opens its page, **Then** its value with its uncertainty and unit and the number of measurements are shown, and its source, location of samples, method, averaging strategy, saturation, pT conditions and pT function as vocabulary terms. A field with nothing recorded says so.
4. **Given** a gradient or a conductivity with a stored score, **When** a visitor opens its page, **Then** its own score, its missing-information mark where set, and its scheme revision are shown, and the page says the score is the measurement's own, before any child applies its corrections.
5. **Given** a gradient or a conductivity whose score is not determined, **When** a visitor opens its page, **Then** the page says the score is not determined and never shows it as zero.
6. **Given** a gradient or a conductivity scored under a scheme revision that is not the current one, **When** a visitor opens its page, **Then** the page says its score is stale. **Given** the current revision, **Then** no such notice is shown.
7. **Given** a gradient or a conductivity, **When** a visitor opens its page, **Then** the depth interval and site it was measured over are named and linked.
8. **Given** a gradient or a conductivity used by two children, **When** a visitor opens its page, **Then** both children are listed, each with its value and quality code and linked. **Given** one no child uses, **Then** the page says so.

### US-5 — A visitor reads a parent heat flow value and what its quality rests on — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a parent with several children, **When** a visitor opens its page, **Then** every child is listed with its value, its quality code, its method and whether it is marked relevant, the relevant ones first, and links to its page. **Given** a parent with no children, **Then** the page says so.
2. **Given** a parent with several children and some marked relevant, **When** a visitor opens its page, **Then** the relevant children are marked as the ones its quality rests on.
3. **Given** a parent with exactly one child, **When** a visitor opens its page, **Then** that child is marked as the one its quality rests on, whether or not it is marked relevant.
4. **Given** a parent with several children and none marked relevant, or with no children, **When** a visitor opens its page, **Then** the page says why its quality could not be determined.
5. **Given** a parent, **When** a visitor opens its page, **Then** its quality code, U-score, M-score, seven perturbation flags and scheme revision are shown as stored. **Given** a parent not yet scored, **Then** they say not determined, never zero. **Given** a revision that is not the current one, **Then** the page says the score is stale.
6. **Given** a parent, **When** a visitor opens its page, **Then** its value with its uncertainty and unit, its GHFDB parent ID, the curator's comment and whether a heat production correction was applied are shown. A correction recorded as not applied is shown as not applied, and one not decided as not recorded.
7. **Given** a parent, **When** a visitor opens its page, **Then** the page links to the site it represents.

### US-6 — A visitor reads a depth interval and where it lies — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** an interval, **When** a visitor opens its page, **Then** its depth range, vertical depth and depth datum, lithology, stratigraphy, age and IGSN are shown, and its site is named and linked. A field with nothing recorded says so.
2. **Given** an interval with probe metadata, **When** a visitor opens its page, **Then** the probe type, length, penetration and tilt are shown with their units. **Given** an interval with none, **Then** no probe card is shown.
3. **Given** an interval at a site with a location, **When** a visitor opens the interval's page, the page of a child, gradient or conductivity made on it, or the page of the site's parent, **Then** the page shows the site's location on a map, with the elevation and uncertainty where the site records them, in a card titled as the site's.
4. **Given** an interval whose site has no location, **When** a visitor opens one of those pages, **Then** the page says no location is recorded for the site.
5. **Given** a site the visitor may not open, **When** they open one of those pages, **Then** no location is shown and the card says why.

### US-7 — A visitor reads only the related records they may open — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a page that would list a record in a dataset the visitor may not open, **When** a visitor opens it, **Then** that record is neither named nor linked, and the list says how many records it leaves out.
2. **Given** an interval, a gradient, a conductivity or a parent whose children are all hidden from the visitor, **When** a visitor opens the page that lists those children (the site's page for an interval's), **Then** it is not said to have none.
3. **Given** a site, child, interval, gradient, conductivity or parent whose parent, site, interval, gradient or conductivity the visitor may not open, **When** a visitor opens its page, **Then** the page says that record belongs to a dataset that has not been published, and shows no value, score or link for it.
4. **Given** a visitor who holds a level on a hidden record's dataset, **When** they open the page, **Then** the record is shown and linked.
5. **Given** a parent with a child the visitor may not open, **When** a visitor opens the parent's page, **Then** that child still counts towards what the quality rests on.

### US-8 — A visitor opens every record of a long list — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a site with more intervals than its page lists at once, **When** a visitor opens its page, **Then** the page lists the first twenty, says how many more there are, and offers a **Show all** link to the same page with `?show=all`.
2. **Given** a gradient, a conductivity or a parent with more children than its page lists at once, **When** a visitor opens its page, **Then** the page lists the first twenty children in the same way.
3. **Given** a page opened with `?show=all`, **When** it renders, **Then** it lists every interval or child the visitor may open and shows no **Show all** link.
4. **Given** a list within the cut, **When** a visitor opens the page, **Then** no remainder and no link are shown.

### US-9 — A visitor reads every column of a published row without a download — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** any column the release export writes, **When** a visitor opens the page of the child or of a record it links to, as the column table in `docs/guides/record-pages.md` names, **Then** the field holding that column is on that page.
2. **Given** the column table, **When** it is read against the export, **Then** it names no column the export does not write.

### US-10 — A developer adds heat flow content to a record's page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a heat flow type's template filling one of FairDM's `overview.*` blocks, **When** it calls `{% heat_flow_page record as hf %}`, **Then** it receives what `HeatFlowPage` gathers for that record's type and the visitor reading the page.
2. **Given** two blocks of one render asking for the same record, **When** the page renders, **Then** the content is gathered once and the second block makes no query. **Given** a second record, **Then** it is gathered on its own.
3. **Given** every heat flow type, **When** its page renders with the tag library, **Then** it renders, and `HeatFlowPage.context()` reaches a method for the type.
4. **Given** records to check against the visitor, **When** `HeatFlowPage.split()` reads them, **Then** it makes one query however many there are, keeps their order and returns how many are hidden.
5. **Given** a site's, a gradient's, a conductivity's or a parent's page with one related record and with three, **When** each renders, **Then** it makes the same number of queries.
6. **Given** a parent, **When** its page says what its quality rests on, **Then** it reads `ParentHeatFlow.quality_basis()`, the method its stored quality is calculated from, so the page and the score cannot disagree.
7. **Given** a vocabulary concept or a many-to-many manager of concepts, **When** a template applies `labels`, **Then** it writes their labels joined by commas, in the active language where the vocabulary has one. **Given** a quantity and its uncertainty, **When** a template applies `plus_minus`, **Then** it writes `value ± uncertainty unit`, the value alone with no uncertainty, and nothing with no value.

## Behaviour

### Every page

- Each of the six pages is FairDM's sample or measurement overview page extended by a template of its own type, so FairDM's header and Edit button, people, identifiers, citation, timeline and who may open the page stay as FairDM draws them (FairDM FS-009, FS-008).
- A quantity is written with its unit, and a value with its uncertainty as `value ± uncertainty unit`. A vocabulary field is written as its terms, never as stored identifiers. An empty field reads "Not recorded" and is never shown as zero; an empty score reads "Not determined".
- Scores and quality codes are shown as stored and a page never calculates one. A stored score whose `quality_scheme` is set and differs from `SCHEME_REVISION` is stale: the page says so in a notice above the header and still shows the stored values. A record not yet scored is not stale.
- Every record a page names is linked to its page.

### A child's page

The child's value and method fill FairDM's result card, and its quality code sits in the header's badges. The page adds a "Calculated from" card with the gradient (its value, and its corrected value where recorded) and the conductivity (its value and method), a "Corrections" card with every correction's type, status and comment, the quality card, a "Parent heat flow" card with the parent's value and code and whether the child is marked relevant, and a "Determination" card with the surface temperature, date acquired, expedition or platform, GHFDB child ID, the data reference and related publications of the child's dataset, and the comment. A "Measured over" card names the interval with its depth range and the site, each linked.

### The quality cards

- A child's card (`<c-card.quality>`) shows a table of the T-score and TC-score, each with the measurement's own score beside the score corrected for this child, then the U-score, the M-score with its missing-information mark, the quality code and the scheme revision, the seven perturbation flags in the order `S E T P V C R` with what each character says, and a note on what "Missing information" and "Not determined" mean. The own scores are read from the gradient and conductivity the visitor may open, never through the child, so a hidden one shows none.
- A gradient's or a conductivity's card (`<c-card.quality.own>`) shows its own score with its mark and its scheme revision, and says the child's page shows the corrected score.
- A parent's card (`<c-card.quality.parent>`) says which children its quality rests on, by the basis `ParentHeatFlow.quality_basis()` returns (`single`, `relevant`, `none` or `empty`), then the same grades and flags as a child's. Showing every criterion and penalty behind a score is left to the quality scores guide (FS-002).

### A site's page

The header's figures are the parent's value (linked, with its code) or "None designated", the number of intervals and the number of heat flow values the visitor may open. A "Parent heat flow" card shows the parent's value and code. A "Site" card shows the environment, exploration method and purpose and site type, the access geometry and where the site lies. A "Depth intervals" card lists the intervals by top, then bottom, then primary key, each with its depth range and lithology and the children determined over it, each with its value, method and code. A site's children are listed under their interval and are not cut.

### A gradient's and a conductivity's pages

A gradient's result card shows its measured and corrected values, and a "Temperatures" table its temperature, method, correction and shut-in time at the top and bottom of the interval, with the number of recordings below. A conductivity's result card shows its value and the number of measurements, and a "How it was determined" card its source, location of samples, method, averaging strategy, saturation, pT conditions, pT function and number. Both pages carry their quality card, a "Measured over" card and a list of the children that use the measurement, each with its value, method and code.

### A parent's page

The result card shows the parent's value and says it was designated by the database's curators. A "Designation" card shows the heat production correction (applied, not applied, or not recorded when undecided), the GHFDB parent ID and the curator's comment. The quality card follows, then the children, the relevant ones first and then by primary key (`ParentHeatFlow.children_relevant_first()`), each saying whether it is marked relevant and marked where the quality rests on it. A "Site" card links the site the parent represents. What the quality rests on is read from all the parent's children, those the visitor may not open included.

### A depth interval's page

The header's figures are the top, the bottom and the number of measurements FairDM counts. A "Depth interval" card shows the site, depth range, vertical depth, depth datum, lithology, stratigraphy, age and the IGSN recorded for the interval, with a link to the site. A "Marine probe" card shows the probe type, length, penetration and tilt where the interval has probe metadata. FairDM lists the measurements made on the interval.

### The site's location

Only a site holds coordinates (ADR 0023). The pages of an interval, a child, a gradient, a conductivity and a parent show the site's location in a card titled "Site location": a map with the point, the latitude and longitude, and the elevation and uncertainty where the site records them. A site with no location says so, and a site the visitor may not open is not named, located or linked. FairDM loads its map library only when the record or its sample holds a location. A parent's sample is the site, so FairDM loads it there; the interval's, child's, gradient's and conductivity's pages load it themselves when they show the site's location (`includes/map_library.html`).

### Records the visitor may not open

Every related record a page lists or names passes FairDM's `visible_to` for the visitor, decided for each record by whether its own page would open. A record that fails is counted and never named or linked: a list says how many more belong to datasets that have not been published, and a single related record (a site, interval, gradient, conductivity or parent) is replaced by a sentence saying its dataset has not been published yet. Each check is one query however many records it covers.

### Long lists

A site's page lists twenty intervals (`HeatFlowPage.intervals_shown`), and a gradient's, a conductivity's and a parent's pages twenty children (`HeatFlowPage.children_shown`). Beyond that the list says how many more there are and offers **Show all**, a link to the same page with `?show=all#intervals` or `?show=all#children`, which lifts the cut.

### The release columns

Every column `GHFDBExportResource` writes, taken from its `Meta.export_order` where the resource carries a field, is shown on the child's page or a page it links to, in a field marked with `data-field`. The column table in `docs/guides/record-pages.md` names the page and field for each, and its test reads the columns from the export resource itself. The data reference and related publications, which the export leaves empty, are shown from the child's dataset.

### For a developer

- A type's page is `heat_flow/<model_name>_overview.html`, extending `sample/sample_overview.html` or `measurement/measurement_overview.html` and filling FairDM's `overview.*` blocks (FairDM FS-009). FairDM offers no per-type context hook, so what a page lists is gathered by the `heat_flow_page` template tag, which hands the record, the visitor and `?show=all` to `HeatFlowPage` and keeps the result in the render context, keyed by the record (ADR 0024).
- `HeatFlowPage(record, user, show_all=False).context()` dispatches on the record's type to `for_site`, `for_interval`, `for_child`, `for_gradient_or_conductivity` or `for_parent`, each returning a dictionary the template reads. Shared members: `opens`, `split`, `listing`, `site_location` and `is_stale`. A template reads a related record from that dictionary, never from the model's own relation, so a record the visitor may not open stays off the page.
- Reused markup is Cotton components: `<c-heat_flow.field>`, `<c-heat_flow.code>`, `<c-heat_flow.stale>`, `<c-heat_flow.child_row>`, `<c-heat_flow.children>`, `<c-heat_flow.measured_on>` and `<c-heat_flow.site_location>`, and the quality cards under `templates/cotton/card/quality/`.
- Tests find a page's content by `data-` attributes (`data-heat-flow`, `data-field`, `data-state`, `data-more`, `data-hidden`, `data-quality`, `data-quality-card` and the others `docs/guides/record-pages.md` lists) and by the records' URLs, never by wording.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **The interval's page is in scope**, because without it the interval and every measurement on it would say no location is recorded: only the site holds one.
- **Interval, measurement and parent pages show the site's location and say it is the site's**, as FairDM does when it falls back to a sample.
- **"How a child's quality was reached" is the quality card**: own scores beside corrected scores, the grades, flags and revision. A breakdown of every criterion's penalty is not part of the page. For a parent it is which children its quality rests on; its value is a curators' designation and is not explained beyond its comment and its children.
- **The page names which children a parent rests on from `ParentHeatFlow.quality_basis()`**, the same method that stores its quality, so a second copy of the rule cannot disagree with the score.
- **A related record is shown only when its own page would open for the visitor**, and the records left out are counted, never named: FairDM's own rule, applied to every list.
- **Long lists show twenty and a Show all link**, rather than paging in place; the cut was set by eye from the page sketch.
- **Content reaches FairDM's page through a template tag** (ADR 0024), because FairDM has no per-type context hook and its plugin registry cannot replace a registration.
- **The release columns are read from the export resource**, not from a list kept by hand, so a column added to the export fails the test until a page shows it.
- **This page carries the old quality scores specification's page story**, since the page it was first built on was removed when FairDM's overview pages replaced it.

## Out of scope

- The scores themselves, how each is calculated and kept current, and the quality scores guide that explains every criterion: FS-002.
- The heat flow records and their fields, and the heat flow lists, tables and filters: FS-001.
- Editing a record through its Edit details pages: FS-004. The records through the API: FS-005, and a link between a parent's page and its API address (https://github.com/ihfc-iugg/ghfdb-portal/issues/332). The published structure and the export: FS-006, and through the API: FS-007.
- The GHFDB parent table and the window that lists a parent's children over it: FS-008.
- `seed_demo_data --page-states`, which gives a development database every state these pages answer for: FS-011.
- Discussions turned off on every record's page: FS-013.
- The shared overview page, its header, Edit button, people, identifiers, citation, timeline and FairDM's "Other measurements on this sample" list: FairDM FS-009. Who may open a record, and the 404 a page gives anyone who may not: FairDM FS-008. The location card and map: FairDM [FS-017](https://github.com/FAIR-DM/fairdm/tree/main/specs/017-locations-and-maps). What every sample and measurement carries: FairDM [FS-013](https://github.com/FAIR-DM/fairdm/tree/main/specs/013-samples), [FS-014](https://github.com/FAIR-DM/fairdm/tree/main/specs/014-measurements). How a portal extends FairDM's pages: FairDM [FS-022](https://github.com/FAIR-DM/fairdm/tree/main/specs/022-extending-a-portal).
- Search, filters and the map viewer: a page is reached from FairDM's lists (FairDM [FS-010](https://github.com/FAIR-DM/fairdm/tree/main/specs/010-finding-records)), the parent table and the map viewer page (FS-008).

## Code

- `project/heat_flow/overview.py` (`HeatFlowPage` with `intervals_shown`, `children_shown`, `context`, `opens`, `split`, `listing`, `site_location`, `is_stale`, `for_site`, `for_interval`, `for_child`, `for_gradient_or_conductivity`, `for_parent`)
- `project/heat_flow/templatetags/heat_flow_overview.py` (`heat_flow_page`, `plus_minus`, `labels`)
- `project/heat_flow/templates/heat_flow/`: `heatflowsite_overview.html`, `heatflowinterval_overview.html`, `heatflow_overview.html`, `thermalgradient_overview.html`, `intervalconductivity_overview.html`, `parentheatflow_overview.html`, `includes/map_library.html`
- `templates/cotton/heat_flow/` (`field.html`, `code.html`, `stale.html`, `child_row.html`, `children.html`, `measured_on.html`, `site_location.html`) and `templates/cotton/card/quality/` (`index.html`, `own.html`, `parent.html`, `grades.html`, `flags.html`, `flag.html`, `score.html`, `legend.html`)
- `project/heat_flow/models/parent.py` (`ParentHeatFlow.quality_basis`, `ParentHeatFlow.children_relevant_first`), `project/heat_flow/quality.py` (`SCHEME_REVISION`)
- `project/ghfdb/resources/export.py` (`GHFDBExportResource.Meta.export_order`, read by the release column test)
- Docs: `docs/guides/record-pages.md`, `docs/guides/quality-scores.md` (*Where you see the scores*), `docs/adr/0023-a-site-holds-the-location-and-its-own-elevation.md`, `docs/adr/0024-a-heat-flow-pages-content-comes-through-a-template-tag.md`
