# FS-001 research

Built from:

- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/001-heat-flow-data-model/research.md (the opening, R1, R4 and R5; R2 and R3 are FS-012's, and R6 is FS-006's)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/009-heat-flow-forms/research.md ("The term reading moves into `heat_flow`"; the rest of that file is FS-004's)

Each section below keeps its own numbers. R-, D-, FR-, US- and T-numbers belong to the old specification named in the section's "From" line: 001 (the heat flow data model, now FS-001) and 009 (the heat flow forms, now FS-004). A D-number in a section from 001 refers to 001's decision of that number in [decisions.md](decisions.md). File paths with line numbers point into the code as it stood when the research was done; [decisions.md](decisions.md) closes with where the code now differs.

## A site is its coordinates

From 001.

What had to be established before the open tasks could be planned. Every claim below was checked
against the installed framework source or verified at runtime, and cites where.

Framework paths are relative to the installed `fairdm`, `research_vocabs` and `fairdm_geo` packages.

### R1 — How to enforce one site per coordinate pair

**Question**: the specification requires the rule to hold on every write path. Where does it go?

**Findings**

`Point` already constrains its coordinates: `unique_together = ("x", "y")`
(`fairdm/contrib/location/models.py:40`). A coordinate pair therefore resolves to exactly one point
record, and the framework's own `PointFactory` uses `django_get_or_create = ("x", "y")`
(`fairdm/factories/core.py:730`). The import already calls `get_or_create` on the pair
(`project/ghfdb/resources/parent.py:212`).

So the rule reduces to `location` being unique among sites, and does **not** require reasoning about
coordinate values.

`location` is declared once, on `Sample`, nullable, `on_delete=PROTECT`
(`fairdm/core/sample/models.py:111`). Because it lives on the polymorphic base table, a
`UniqueConstraint` in `HeatFlowSite.Meta` is not declarable — the same obstacle as the published
value's one-per-site rule, recorded as D2 in `decisions.md`.

`HeatFlowSite.objects.filter(...)` is correctly scoped to `HeatFlowSite` rows. `Sample` declares
`objects = PolymorphicManager.from_queryset(SampleQuerySet)()`
(`fairdm/core/sample/models.py:134`), and a polymorphic manager on a child model queries that
child's own table. So the uniqueness lookup does not need a type filter.

**The decisive finding**: neither base class calls `full_clean()` from `save()`, and Django never
does automatically. A rule implemented only in `clean()` is bypassed by `Model.objects.create()`,
by a bare `save()`, and by every factory. The framework treats this as a known hazard and works
around it in two places — `VocabularyGuardedSave` overrides `save()`
(`fairdm/core/measurement/models.py:189`), and `Sample` carries a `pre_save` signal
(`fairdm/core/sample/models.py:305`) — precisely because a manager's `create()` reaches the database
without calling `clean()`.

**Decision**: enforce in `save()`, and also in `clean()`.

`save()` is the guarantee. It is the pattern already used one file away for the parent's
one-per-site rule (`project/heat_flow/models/parent.py:217`), so the two rules read alike, and it
covers `objects.create()` and the factories.

`clean()` is what makes the failure legible. Forms and the admin call `full_clean()` before saving,
so without it a curator entering a duplicate site through the admin gets a server error rather than
a field error.

Neither fires on `bulk_create` or a queryset `update()`. Neither does a `pre_save` signal, so that
alternative buys nothing here, and the project contains no bulk write path — checked, and recorded
as D2.

**Also to resolve**: the import has two notions of site identity. `_get_or_create_site`
(`project/ghfdb/resources/parent.py:171`) looks a site up by borrowed identifier when the row
carries one and by coordinates when it does not, so the two paths can disagree and the first
contradicts the rule. Issue #143 raised this alongside the constraint, and the story carries it.

## Registration

From 001.

### R4 — What the registry actually reads

**Question**: several configuration attributes in this app are not in the framework's vocabulary.
Which, exactly, and what is the real contract?

**Findings**

`ModelConfiguration` recognises a fixed set: `model`, `metadata`, `fields`, `exclude`, a
per-component field list and a per-component class for each of six components, `display_name` and
`description` (`fairdm/registry/config.py:195`–`:245`). The component table is at `:111`.

Anything else set on a configuration is set and never read. `ModelConfiguration` has no metaclass
and no `__init_subclass__`, and `_OVERRIDABLE` guards only keyword arguments to `__init__`.

The description, authority, keywords, repository link and citation belong on `ModelMetadata`
(`fairdm/registry/config.py:78`), assigned to `metadata` (`:203`).

Components are generated when none is supplied — `_component_class`
(`fairdm/registry/config.py:435`) falls back to a factory, resolving fields from the component's own
list, then `fields`, then the model's defaults (`:418`). Supplying both a class and a field list for
one component is refused (`:291`).

**Verified at runtime**, not only read: every one of the six registered models returns
`ModelMetadata(description='', authority=None, keywords=[], repository_url='', citation=None,
maintainer='', maintainer_email='')`.

**Consequences for the plan**

- The shared base's authority, citation and repository link reach nothing. `description` is a
  recognised attribute and is read as the configuration's own; only `ModelMetadata.description` is
  empty. Do not delete the class-level descriptions.
- Exactly three attributes are inert: `filterset_options` (on three configurations), `fieldsets`
  (on one) and `primary_data_fields` (on four). Those models get a generated filter set from
  `fields` instead. The supported spellings are `filterset_fields` or `filterset_class`.
- `admin_list_display` looks equally unfamiliar and is **not** inert — it is the admin component's
  field list (`fairdm/registry/config.py:120`). Deleting it would silently change four changelists.
- Requiring a hand-written filter set and table per model, as the approved specification did, would
  replace working generated components with code to maintain. Recorded as D8 and the specification
  amended.
- `ThermalConductivityTable` is defined at `project/heat_flow/tables.py:143` and referenced by
  nothing.

## The documentation

From 001.

### R5 — Rendering the diagram

**Question**: what does it take for the diagram to reach a reader as a diagram?

**Findings**

No Mermaid extension is configured. The project's `docs/conf.py:39` adds `sphinx_design` and
`sphinx_exec_code` to the framework's default list (`fairdm_docs/conf.py:378`), which carries
`myst_parser` and no Mermaid renderer. MyST alone emits a highlighted code block.

**Verified by building the documentation**: the existing 458-line diagram renders as
`<div class="highlight-mermaid">` — syntax-highlighted source, not a diagram.

**The build itself is not broken.** Issue #124 reports `ModuleNotFoundError: No module named 'docs'`;
that no longer reproduces, having been fixed in `dc78c63`. A full build succeeds with 71 warnings.
What remains of #124 is the workflow condition that has never let the build run in CI, which is a
workflow file and outside this feature.

Graphviz is not installed, so the `.dot` sources beside the diagram cannot be rebuilt and the
committed images generated from them are frozen against a schema that has since changed.

**Decision**: add `sphinxcontrib-mermaid` to the documentation dependencies and the extension list.
The rendering test asserts against built output rather than source, since the failure being guarded
against is precisely a source file that is valid and never rendered.

## Reading a term from text

From 009.

### The term reading moves into `heat_flow`

`ConceptTextField` reads text the way the importer reads a cell, by the same code. That code is in
`project/ghfdb/resources/widgets.py` (`normalize_vocab_token`, and the label-or-key matching inside
`ConceptWidget.clean` and `MultiConceptWidget.clean`). `heat_flow` owns the models and `ghfdb`
extracts them (ADR-0001), so `heat_flow` must not import from `ghfdb`; the sketch dodged a circular import by importing inside the method.

The matching moves to `project/heat_flow/vocabularies.py`, next to the vocabularies it reads: one
function that resolves a token to a single concept key, one that resolves semicolon-separated
tokens to concepts, both raising `ValueError` naming the unknown tokens. The `ghfdb` widgets call
them and keep their own message prefixes (the column name). The importer's behaviour does not
change, and the existing widget tests are the check.
