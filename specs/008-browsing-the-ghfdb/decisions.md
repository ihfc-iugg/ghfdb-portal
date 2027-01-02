# FS-008 decisions

Built from:

- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/012-ghfdb-parent-table/decisions.md (every section: the opening, "Why this is a feature", and D1 to D11)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/012-ghfdb-parent-table/spec.md (Clarifications, session 2026-10-23, every question)

Each section below keeps its own numbers. D-, FR-, SC- and US-numbers belong to old specification 012 (the GHFDB parent table, now FS-008), named in each section's "From" line. "The sketch" is the page sketched before the build, whose `sketch.md` was not carried over; the repository's history at the commit linked above holds it. Where a section says "this feature" or "the spec", it means old specification 012. Class names and file paths describe the code when the decision was taken; the closing section, [Where the code differs](#where-the-code-differs), says what the code does now.

## Why this is a feature

From 012.

Ambiguities resolved while specifying, recorded so they can be overruled.

After this work, a visitor can browse, filter and sort the parent heat flow values as a table and
open the list of any parent's children from its row. Today that needs the API or the map viewer. No
existing spec describes a table of parents, so it is a feature.

## Which parents and children are shown, and how they are counted

From 012 (its decisions.md and the clarifications in its spec.md).

### Clarifications (012, session 2026-10-23)

- Q: Can a parent have no visible children? → A: No. A parent always has at least one child the
  visitor may see, so the table never presents an empty list of children.
- Q: What does the count show? → A: The number of children, then the number marked relevant in
  brackets: "n (m)".
- Q: Which children does the list show, and in what order? → A: All of the parent's children.
  Relevant children come first and carry a badge marking them relevant.
- Q: Which parents does the table list? → A: Those whose dataset and site the visitor may both see,
  the rule FS-007 applies to the API's parent endpoint, so the table and the API never disagree.

- Q: Are the columns the published GHFDB names or the data model's names? → A: The published names.
  The table is a GHFDB view of the parents, built on the GHFDB parent proxy.

### D1. The table follows the API's visibility rule

A parent is listed when the visitor may see both its dataset and its site. This is the rule the
published-structure API's parent endpoint already applies (FS-007), because a parent's own
visibility does not close the case of a parent whose site is not public. Using the same rule keeps
the table and the API from disagreeing about which parents exist.

**ADR:** none — it applies docs/adr/0021-a-determination-is-served-only-through-a-served-parent.md to one more page; the rule is the ADR's, only its single home is new

### D5. The counts on a row are of the children the visitor may see

A parent can have a child in a dataset the visitor may not see. Counting it on the row would make
the row's "n (m)" disagree with its window, which names only the children the visitor may open
(SC-004). The row therefore counts the visible children, and the window still says how many more
belong to datasets that have not been published.

**ADR:** none — how one page counts its rows; it follows from the existing visibility rule and binds no other code

## Filters

From 012 (its decisions.md and the clarifications in its spec.md).

### Clarifications (012, session 2026-10-23)

- Q: Which FairDM records can the table be filtered by? → A: Dataset and project, the two a parent
  belongs to. Filtering by contributor is not part of this feature.

### D2. Dataset and project are the FairDM filters

A parent belongs to a dataset, and a dataset to a project, so those are the two FairDM records a
reader can narrow by. Contributor was left out: a filter over people is a different question,
"what has this person contributed", and is better served on the person's own page.

**ADR:** none — a scope choice for this feature's filters, nothing downstream inherits it

### D3. Latitude and longitude are a box

Two independent range filters on latitude and longitude describe a box, which is what a reader
means by "sites in this region" without a map. Drawing an area on a map belongs to the map viewer.

**ADR:** none — local to this feature's filters

### D8. The site name search matches any word

The toolbar's search is django-mvp's `SearchFilter`, which lists a site whose name contains any
word of what was typed, as every other list in the portal does. A typed fragment of one word,
which is what US-2 scenario 7 describes, matches as the spec says.

**ADR:** none — the toolbar search's existing behaviour, recorded for this feature

### D9. Invalid values are reported on the filters a person types into

FR-016 is met for the range filters, which take typed input and report an error against the
filter. The toolbar's checkbox filters only send their own values from the page. A value edited
into the address by hand is dropped without a message.

**ADR:** none — local to this feature's filters

## Sorting

From 012.

### D6. Exploration purpose sorts by its first term

`explo_purpose` holds several terms. FR-007 asks that every column sort, so it sorts by the
alphabetically first of its terms, read by a subquery so the table's counts are not multiplied.
`p_comment` sorts like any other column.

**ADR:** none — local to this table's sorting

### D7. Every sort ends in the parent's ID

A sort on a column with many equal values (environment, quality) gives the database no order among
them, so a page could repeat a parent or skip one. Every sort, the default included, ends in
`ghfdb_id` and then the primary key, since `ghfdb_id` is not unique in the schema. The API orders
the same way.

**ADR:** none — local to this table's sorting

## Columns and links

From 012 (its decisions.md and the clarifications in its spec.md).

### Clarifications (012, session 2026-10-23)

- Q: Is a row linked anywhere? → A: Yes, to the parent's page and to its site's page, which FS-003
  fills with heat flow content.

### D10. A vocabulary column reads the concept's own label

**Decision**: `TermColumn` takes no vocabulary and renders `value.label()`. The annotated environment and
exploration method arrive as vocabulary concepts that already know their label, so the column holds no
vocabulary instance at all, per cell or per column.

**Why**: the sketch called `vocabulary().choices` for every cell, and a concept's `label` is a method, so the
fallback it returned was the bound method itself. Reading the label off the concept needs no lookup.

**Revisit if**: a published column ever carries a plain stored key instead of a concept.

**ADR:** none — local to this table's columns

### D11. The empty-cell mark is a span, built when the table is

**Decision**: the not-recorded mark is a `<span data-state="not-recorded">` inside the cell, built by
`not_recorded()` each time a table is constructed.

**Why**: the table is built per request, so the screen-reader text is translated for that request and the
module holds only a lazy string. django-tables2 renders a table-level default as given, so a function that
runs per table is the way to get both.

**Revisit if**: the hook should sit on the `td` itself, which needs a custom `BoundRow`.

**ADR:** none — local to this table's columns

## The sidebar group

From 012.

### D4. The group is labelled GHFDB

The group holds the two ways of browsing the GHFDB, so it is named for it. The two entries read
"Map Viewer" and "Parent Table", as settled at the sketch.

**ADR:** none — a label, settled by eye

## Where the code differs

Checked against the code on this branch. Each item names the material above, or in [research.md](research.md), that no longer matches, and what the code does instead.

- **A vocabulary column holds its vocabulary and reads labels once per table** (D10: "`TermColumn` takes no vocabulary and renders `value.label()`"; research R2: "The column looks the label up in the vocabulary's choices"). `TermColumn` in `project/ghfdb/tables.py` takes the vocabulary as its first argument. `GHFDBParentQuerySet.as_ghfdb_flat()` annotates `environment` and `explo_method` as the concept's identifier (`published_concept()`, FS-006), so the column builds a map from identifier to `display_label()` for the vocabulary's concepts once per table and renders the label from it. Test: `tests/test_ghfdb/test_tables.py::TestGHFDBParentTable::test_a_vocabulary_column_renders_the_terms_label_not_its_stored_key`.
- **The quality code is filtered as its two grades** (the old specification's user story 2 and FR-011: "one or more values of ... the quality code"). `GHFDBParentFilter` in `project/ghfdb/filters.py` offers `U_score` and `M_score` as two checkbox filters in the toolbar, choices `UScoreOptions` and `MScoreOptions`, and no filter on the full code. This was ruled by eye when the page was sketched: the code starts with those two grades. Test: `tests/test_ghfdb/test_filters.py::TestChoiceFilters::test_the_quality_scores_each_narrow`.
- **The row's counts come from the visible-children annotation** (research R2: "`with_child_counts()` adds `total_children` and `relevant_children`"). `GHFDBParentTableView.get_queryset` in `project/ghfdb/views.py` calls `with_visible_child_counts(self.request.user)` (FS-006), which counts only the children the visitor may open, as D5 decided. The API's parent route still uses `with_child_counts()` and counts every child (FS-007).
- **A parent with no child the visitor may see is drawn, not ruled out** (clarification: "A parent always has at least one child the visitor may see, so the table never presents an empty list of children"). The row shows a count of zero (`tests/test_ghfdb/test_tables.py::TestGHFDBParentTable::test_a_parent_without_children_renders_a_count_of_zero`), and the window then lists no child and says how many belong to datasets not yet published (`project/ghfdb/templates/ghfdb/parent_children.html`).
- **FairDM is a released dependency, and the packages have moved on** (N4's answer: "`main` pins FairDM at `865964f`, which is the `v0.2.1` tag ... django-mvp 0.31.0 and django-mvp-forms 0.8.0"). `pyproject.toml` requires `fairdm>=0.9.0,<0.10.0`, and `uv.lock` holds FairDM 0.9.0, django-mvp 0.45.5 and django-mvp-forms 0.11.3.
