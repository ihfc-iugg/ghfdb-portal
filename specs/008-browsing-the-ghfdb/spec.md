# FS-008: Browsing the GHFDB

**Serves**: G7 (The published GHFDB freely reachable by anyone, no account required), G2 (Faithful two-way translation between that model and the GHFDB structure, so internal queries stay predictable and exports match the published format exactly)

A visitor, signed in or not, has two ways to browse the GHFDB in the portal, both in one GHFDB group in the sidebar. The map viewer page embeds the map viewer, the separate application built at TU Dresden that reads the portal's API, and fills the page with it. The parent table lists every parent the visitor is served, one row each, in the published column names a reader of a GHFDB release already knows. Every column sorts, the rows are paged, and a search on the site's name and filters on the numbers, the vocabulary terms, the heat production correction, the quality grades, and dataset and project narrow them, all held in the page's address. A count on each row says how many children the parent has and how many of them are relevant; selecting it opens a window over the table that lists those children, relevant ones first. The table and its window show exactly the parents the API's parent route serves (FS-007), by the same served-parent rule (FS-006). A static download of the 2024 release also sits under the GHFDB routes, and fails on every request.

## User stories

### US-1 — A visitor opens the map viewer — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a visitor who is not signed in, **When** they open `/ghfdb/explore/`, **Then** the page loads with the map viewer embedded in it.
2. **Given** a desktop window (1440 by 900) or a phone window (390 by 844), **When** the page loads, **Then** the map's height is never zero and fills more than seven tenths of the window, and the window does not scroll.

### US-2 — A visitor is told when the map cannot be shown

Issue: https://github.com/ihfc-iugg/ghfdb-portal/issues/256

**Acceptance scenarios**

1. **Given** the map viewer's host does not answer, **When** a visitor opens the map viewer page, **Then** they read that the interactive map is temporarily unavailable, rather than an empty box.

### US-3 — A visitor browses the parents in a table — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** parents in a public, published dataset, **When** a visitor who is not signed in opens `/ghfdb/parents/`, **Then** each of them is listed, one row each, and the number of matching parents shown is the number listed across the pages.
2. **Given** a parent the visitor is not served (FS-006 US-3), **When** they open the table, **Then** it is not listed; **Given** a contributor on a private dataset, **Then** its parents are listed for them too.
3. **Given** a parent, **When** its row is shown, **Then** it shows `ID_parent`, `q`, `q_uncertainty`, `children`, `name`, `lat_NS`, `long_EW`, `elevation`, `environment`, `explo_method`, `explo_purpose`, `total_depth_MD`, `total_depth_TVD`, `corr_HP_flag`, `quality_parent` and `p_comment`, each under its published name, with each value in its column.
4. **Given** a vocabulary column, **When** it is shown, **Then** it shows the term's label, never its stored identifier, and several exploration purposes are joined in one cell.
5. **Given** a field with no value, **When** the row is shown, **Then** the cell reads as not recorded; **Given** a value of zero, **Then** it reads as zero; **Given** a heat production correction flag that is false, **Then** it reads as "No".
6. **Given** a row, **When** the visitor follows its identifier, **Then** they reach the parent's page; **When** they follow its name, **Then** they reach its site's page.
7. **Given** the table, **When** the visitor sorts by any column, **Then** the rows are ordered by it, and sorting again reverses the order: numbers by value, `children` by how many, `name` by the site's name, `explo_purpose` by its alphabetically first term, `p_comment` by the comment.
8. **Given** a sort on a column where many rows tie, **When** the visitor pages through, **Then** each parent appears once, because every order ends in the published identifier and then the record's key; **Given** no sort, **Then** the rows are in order of published identifier.
9. **Given** one more parent than a page of 100 holds, **When** the visitor moves to the next page, **Then** it holds the one remaining parent.
10. **Given** three parents or thirty, **When** the table is opened, **Then** the same number of database queries is issued.

### US-4 — A visitor narrows the table with filters — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** parents with different values, **When** the visitor sets a lower and an upper bound on `q`, `q_uncertainty`, `elevation`, `total_depth_MD` or `total_depth_TVD`, **Then** only the parents between them are listed; **Given** one bound only, **Then** the other side is open; **Given** a negative bound, **Then** it narrows like any other.
2. **Given** parents at several places, **When** the visitor sets bounds on `lat_NS` and `long_EW`, **Then** only the parents whose site lies inside that box are listed; **Given** a latitude of 91 or a longitude of 181, **Then** it is refused on that filter.
3. **Given** parents in different geographic environments, **When** the visitor chooses two, **Then** parents in either are listed; **Given** the exploration method filter, **Then** it narrows the same way, and each of these filters offers its vocabulary's terms.
4. **Given** a parent whose site has several exploration purposes, **When** the visitor chooses two of them, **Then** it is listed once and its row's counts are unchanged.
5. **Given** the heat production correction filter, **When** the visitor chooses "Not recorded", **Then** only parents with no recorded flag are listed; "Yes" and "No" list the parents with that flag.
6. **Given** the U-score and M-score filters, **When** the visitor chooses a grade in either, **Then** only parents whose quality code has it are listed.
7. **Given** parents in several datasets and projects, **When** the visitor restricts the table to one dataset, **Then** only its parents are listed; **When** they restrict it to one project, **Then** only the parents of its datasets are listed; **Given** a private dataset, **Then** a visitor cannot choose it and a member of it can.
8. **Given** a fragment of a site's name in any case, **When** the visitor searches for it, **Then** the parents whose site's name contains it are listed.
9. **Given** several filters set at once, **When** the table is shown, **Then** only the parents matching all of them are listed, with the number that match.
10. **Given** a filtered and sorted table, **When** its address is opened in another browser, **Then** the same rows are listed in the same order.
11. **Given** filters that match no parent, **When** the table is shown, **Then** no rows are listed, the number that match is zero, and a link clears the filters.
12. **Given** a bound that is not a number, or an upper bound below the lower, **When** the table is shown, **Then** the error is reported on that filter and the table is not narrowed by it.
13. **Given** the table, **When** it is shown, **Then** the site name search and the heat production correction, U-score and M-score filters are above it, and every other filter is in a panel opened by its toggle, with project before dataset.

### US-5 — A visitor sees a parent's children from its row — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** a parent with three children of which two are relevant, **When** the visitor opens the table, **Then** its row shows "3 (2)"; **Given** none relevant, **Then** the bracket reads "(0)".
2. **Given** a relevant child in a dataset that has not been published, **When** a visitor outside it opens the table, **Then** the child is in neither number; **Given** a contributor on that dataset, **Then** it is counted in both.
3. **Given** a row, **When** the visitor selects its count, **Then** a window opens over the table listing that parent's children, loaded from the parent's own children address only then.
4. **Given** the window, **When** it is shown, **Then** every relevant child comes before every child that is not, and only the relevant ones carry the "Relevant" badge.
5. **Given** the window, **When** it is shown, **Then** each child shows its value, linked to its page, and its quality code.
6. **Given** a child in a dataset that has not been published, **When** a visitor outside it opens the window, **Then** the child is not named and the window says how many more children belong to datasets not yet published; **Given** a contributor on that dataset, **Then** it is listed.
7. **Given** a row, **When** its count and its window are compared, **Then** the first number is the number of children listed and the bracket the number badged.
8. **Given** a parent the visitor is not served, or an identifier no parent has, **When** its children address is requested, **Then** it answers not found.
9. **Given** an open window, **When** the visitor closes it, **Then** the table is as it was, at the same address.
10. **Given** the table, **When** it is opened, **Then** no child is loaded; **Given** a window for two children or for ten, **Then** the same number of database queries is issued.

### US-6 — A visitor finds both ways of browsing in one GHFDB group in the sidebar — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

**Acceptance scenarios**

1. **Given** any page, **When** the visitor opens the sidebar, **Then** a collapsible "GHFDB" group sits in the place the map viewer entry once held, holding "Map Viewer" and then "Parent Table", each leading to its page, and the map viewer appears nowhere else.
2. **Given** the visitor is on the map viewer page or the parent table, **When** the sidebar is shown, **Then** the group is open and only the current page's entry is marked as current; **Given** any other page, **Then** the group is closed.

## Behaviour

### The GHFDB group

- `project/ghfdb/menus.py` inserts a django-mvp `MenuCollapse` named `ghfdb`, labelled "GHFDB" with the database icon, at position 1 of FairDM's `AppMenu`, holding `ghfdb_map_viewer` ("Map Viewer", `ghfdb-explore`) and `ghfdb_parent_table` ("Parent Table", `ghfdb-parent-table`). The group opens on any page it holds. How the sidebar is drawn is FairDM's (FairDM [FS-002](https://github.com/FAIR-DM/fairdm/tree/main/specs/002-portal-interface)). The same module adds the Resources links (FS-013).

### The map viewer page

- `GHFDBExploreView` (a `FairDMTemplateView`, `ghfdb-explore`, at `/ghfdb/explore/`) renders `ghfdb/explore.html`, titled "GHFDB Map Viewer", for anyone. The template embeds `https://ihfc-iugg.github.io/HeatFlowMapping/`, an externally hosted build of the map viewer, in a full-size `<iframe>` titled "Interactive heat flow map", lazily loaded and allowed full screen, inside a page that fills the shell, and empties the footer block so the page does not scroll.
- The map viewer carries no data of its own; what it shows and how it is used is described for users in `docs/guides/map-exploration/`. Bringing the map viewer into the portal is roadmap item R12.
- The template has a hidden message, "The interactive map is temporarily unavailable. Please try again later.", revealed by the frame's `onerror` handler. Browsers fire no `error` event on an `<iframe>` whose page fails to load, so the message never appears and a visitor sees an empty box when the host is down (US-2, https://github.com/ihfc-iugg/ghfdb-portal/issues/256). The only test checks that the markup is present.
- The project website at heatflow.world, which is not part of this repository, has an Explore link in its navigation that does not load (https://github.com/ihfc-iugg/ghfdb-portal/issues/339).

### The parent table

- `GHFDBParentTableView` (a FairDM `FairDMTableView`, `ghfdb-parent-table`, at `/ghfdb/parents/`) titled "GHFDB", draws `GHFDBParentTable` from `served_parents(request).as_ghfdb_flat().with_visible_child_counts(user)`, with the exploration purposes prefetched, 100 rows to a page. The page, its toolbar, filter panel, sorting by heading, count of matches, pager and "nothing matches" state are FairDM's and django-mvp's (FairDM [FS-010](https://github.com/FAIR-DM/fairdm/tree/main/specs/010-finding-records)). Which parents are served is FS-006's rule, so the table lists exactly what the API's parent route serves (FS-007).
- The columns are `ID_parent` (linked to the parent's page), `q` and `q_uncertainty` (one decimal place), `children`, `name` (the site's name, linked to the site's page), `lat_NS` and `long_EW` (five decimal places), `elevation`, `environment` and `explo_method` (`TermColumn`: the term's label, read once per table), `explo_purpose` (the labels joined by "; "), `total_depth_MD`, `total_depth_TVD`, `corr_HP_flag` (Yes or No), `quality_parent` (the portal's quality badge) and `p_comment`. Headings are the published names, a number column's unit is hover text on its heading, and numbers are right-aligned in tabular figures.
- An empty cell is a dash read out as "Not recorded" (`not_recorded()`, `data-state="not-recorded"`).
- Every column sorts. `children` sorts by `total_children`, `name` by `site_name`, and `explo_purpose` by the alphabetically first label of the site's purposes, read by a subquery so the counts are not multiplied. `TieBrokenQuerysetData` ends every order in `ghfdb_id` and then the primary key, because `ghfdb_id` is not unique in the schema.
- The row's counts are `with_visible_child_counts(user)` (FS-006): only the children the visitor may open, so a row's "n (m)" agrees with its window. The API's parent route counts every child (FS-007).

### Filters

- `GHFDBParentFilter` holds: `name`, django-mvp's `SearchFilter` on the site's name, which lists a site whose name contains any word typed, in any case; `BoundsFilter` on `q`, `q_uncertainty`, `elevation`, `total_depth_MD`, `total_depth_TVD`, and on `lat_NS` and `long_EW` with django-mvp-forms' `LatitudeField` and `LongitudeField` cleaning each end; `environment`, `explo_method` and `explo_purpose` as counted multiple choices (`TomSelectMultiple`) of their vocabularies' terms, `explo_purpose` matched through a subquery so a parent is listed once; `corr_HP_flag` as Yes, No or Not recorded; `U_score` and `M_score`, the two grades a quality code starts with; and `project` and `dataset`, FairDM's `RecordMultipleFilter` at view scope, which offers and accepts only the projects and datasets the visitor may view.
- A bound is drawn by `BoundsInput` (template `ghfdb/widgets/bounds.html`) as one join, minimum, dash, maximum, sent as `<name>_min` and `<name>_max`. `BoundsField.compress` refuses an upper bound below the lower with the code `inverted`; text in a bound is refused as `invalid`. A refused filter is reported on itself and dropped from the query. A checkbox filter only sends its own values, and a value edited into the address by hand is dropped without a message.
- The toolbar holds `name`, `corr_HP_flag`, `U_score` and `M_score` (`toolbar_filters`); every other filter is in a panel at the end of the page, a drawer at every width opened by its toggle (`filter_panel_attrs`). The filters, the sort and the page are held in the address.

### The children window

- Each row's count is a button carrying `hx-get` to `ghfdb-parent-children` (`/ghfdb/parents/<ID_parent>/children/`). htmx loads the answer into `#children-window`, inside one `<dialog>` on the table page, which opens when the content has arrived. Closing it, by its button or the backdrop, leaves the table and its address as they were.
- `GHFDBParentChildrenView` finds the parent inside `served_parents(request)` and answers not found for anything else. It lists `ParentHeatFlow.children_relevant_first()` through `HeatFlowPage.listing()`, the listing a parent's page uses (FS-003), which splits off the children the visitor may not open and counts them. `ghfdb/parent_children.html` heads the window with the parent's identifier, its site (linked) and its value, draws each child with the portal's `c-heat_flow.child_row` with `relevance_badge` set, and closes with how many more children belong to datasets not yet published.

### The static release download

- `GHFDBPathDownloadView` (`ghfdb-api`, at `/ghfdb/api/ghfdb/`) is public and serves `ghfdb/IHFC_2024_GHFDB.csv` through the static file finders. `assets/ghfdb/` holds `IHFC_2024_GHFDB.zip` and no CSV, so the finder finds nothing and every request fails with a server error (https://github.com/ihfc-iugg/ghfdb-portal/issues/249). No test, page or link refers to it. Roadmap item R8 asked for the static download to be removed once the portal could serve its own data, which the API (FS-007) now does; whether to keep it is an open question.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md). Planning notes: [planning-notes.md](planning-notes.md).

- **The table and the API serve the same parents**, by one function (`served_parents`, FS-006, ADR 0021).
- **The columns are the published names**; the table is a GHFDB view of the parents, built on the parent proxy.
- **A row counts the children the visitor may see**, so its count matches its window; the window says how many more are unpublished.
- **Children load only when asked for**, with htmx, into one window over the table.
- **Dataset and project are the FairDM filters**, at view scope; contributor is left out.
- **Latitude and longitude are a box**; drawing an area belongs to the map viewer.
- **The quality code is filtered by its two grades**, U-score and M-score, as ruled by eye when the page was sketched.
- **Every sort ends in the parent's identifier and key**, and exploration purpose sorts by its first term.
- **Filter fields use django-mvp-forms and FairDM's own fields**; the minimum–dash–maximum layout is the portal's own template.
- **The group is called GHFDB**, with "Map Viewer" before "Parent Table".
- **The map viewer page and the download are described from the code**: no earlier specification covered them.

## Out of scope

- The served-parent rule, the parent proxy and its counts: FS-006. The same parents through the API: FS-007.
- A parent's, child's and site's own pages, which the table and window link to, and the child row: FS-003. The quality code itself: FS-002.
- Downloading the filtered rows or the current database, and generated releases (roadmap R8, R11).
- A table of children, sites or datasets, and the heat flow lists FairDM gives every registered type: FS-001.
- The map viewer application itself, and bringing it into the portal (roadmap R12). The project website at heatflow.world.
- The Resources links in the same menu module: FS-013. The sidebar, table page, toolbar and filter panel: FairDM FS-002 and FS-010. Who may see a dataset: FairDM [FS-008](https://github.com/FAIR-DM/fairdm/tree/main/specs/008-credit-and-access).

## Code

- `project/ghfdb/urls.py` (URL names `ghfdb-explore`, `ghfdb-parent-table`, `ghfdb-parent-children`, `ghfdb-api`)
- `project/ghfdb/menus.py` (the `ghfdb` `MenuCollapse`, `ghfdb_map_viewer`, `ghfdb_parent_table`)
- `project/ghfdb/views.py` (`GHFDBExploreView`, `GHFDBParentTableView`, `GHFDBParentChildrenView`, `GHFDBPathDownloadView`)
- `project/ghfdb/tables.py` (`not_recorded`, `TieBrokenQuerysetData`, `NumberColumn`, `TermColumn`, `GHFDBParentTable`)
- `project/ghfdb/filters.py` (`counted`, `BoundsInput`, `BoundsField`, `BoundsFilter`, `GHFDBParentFilter`)
- Templates: `project/ghfdb/templates/ghfdb/explore.html`, `parent_table.html`, `parent_children.html`, `widgets/bounds.html`; `templates/cotton/heat_flow/child_row.html` (`relevance_badge`)
- Read from other specs: `project/ghfdb/visibility.py` (`served_parents`, FS-006), `project/ghfdb/managers.py` (`as_ghfdb_flat`, `with_visible_child_counts`, FS-006), `project/heat_flow/overview.py` (`HeatFlowPage.listing`, FS-003), `project/heat_flow/models/parent.py` (`ParentHeatFlow.children_relevant_first`)
- `assets/ghfdb/IHFC_2024_GHFDB.zip`
- Tests: `tests/test_ghfdb/test_views.py` (`TestExplorePage`, `TestExploreMapFillsTheShell`, `TestGHFDBParentTableView`, `TestGHFDBParentTableChildCounts`, `TestGHFDBParentTableFilters`, `TestGHFDBParentChildrenView`, `TestGHFDBParentTableLoadsNoChildren`, `TestGHFDBParentCountsMatchTheirWindow`, `TestGHFDBParentChildrenDialog`), `tests/test_ghfdb/test_tables.py`, `tests/test_ghfdb/test_filters.py`, `tests/test_ghfdb/test_menus.py`
- Docs: `docs/guides/parent-table.md`, `docs/guides/map-exploration/`, `CONTEXT.md` (the map viewer, the GHFDB parent table), `docs/ROADMAP.md` (R8, R12), and `docs/adr/0021-a-determination-is-served-only-through-a-served-parent.md`
