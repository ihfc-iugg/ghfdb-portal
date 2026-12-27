# FS-012 research

Built from:

- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/001-heat-flow-data-model/research.md (the opening, R2 "Controlled vocabulary fields in factories" and R3 "What the factory bases provide"; R1 and R4 to R6 are in FS-001's and FS-006's research)

Each section below keeps its own numbers. R-numbers are the old research numbers of specification 001 (the heat flow data model, now FS-001; its factories are this specification's), named in each section's "From" line. Package paths and line numbers describe the installed packages and the code when the research was done; [decisions.md](decisions.md), in its closing section "Where the code differs", says what the code does now.

## How this research was done

From 001.

What had to be established before the open tasks could be planned. Every claim below was checked
against the installed framework source or verified at runtime, and cites where.

Framework paths are relative to the installed `fairdm`, `research_vocabs` and `fairdm_geo` packages.

## Factories

From 001.

### R2 — Controlled vocabulary fields in factories

**Question**: every vocabulary declaration in `factories.py` is commented out. What does it take to
populate them?

**Findings**

Two field types, and they behave differently.

`ConceptField` stores a plain string — it subclasses `CharField`
(`research_vocabs/fields.py:151`). `FuzzyChoice(Model.<field>_vocab.values)` is correct and is
already in use (`project/heat_flow/factories.py:21`).

`ConceptManyToManyField` is a real many-to-many to `research_vocabs.Concept`
(`research_vocabs/fields.py:169`), so it needs database rows. `Concept` has a non-nullable foreign
key to `Vocabulary` and `unique_together = ("vocabulary", "name")`
(`research_vocabs/models.py:126`), so the concepts must exist before a factory can attach them.

`<field>_vocab` is set on the model class by the field's `contribute_to_class`
(`research_vocabs/fields.py:87` for the scalar field, `:200` for the related ones) and is the
instantiated vocabulary, whose `.values` is the list of concept names (`research_vocabs/core.py:182`
with `:259`).

`Concept.preload()` creates the vocabulary and its concepts from the registry
(`research_vocabs/models.py:139`), and `Concept.get_for_vocabulary()` scopes a queryset to one
vocabulary, accepting the vocabulary class (`research_vocabs/models.py:166`).

**The reason the declarations are commented out** is visible in the test layout rather than the
factories. `tests/test_ghfdb/conftest.py:17` carries an autouse fixture calling `Concept.preload()`.
`tests/test_heat_flow/conftest.py` carries no equivalent, so no concept row exists in any
`heat_flow` test, and any factory attaching one would fail. The one test that does exercise a
vocabulary many-to-many builds its vocabulary and concept by hand
(`tests/test_heat_flow/test_models.py:48`).

**Decision**: preload concepts for the `heat_flow` tests the same way the extraction tests already
do, then set many-to-many fields through `post_generation` hooks — a many-to-many cannot be
assigned before the row exists. Note `RelatedConceptMixin` forces `related_name="+"`
(`research_vocabs/fields.py:190`), so there is no reverse accessor from a concept.

No working example of a concept many-to-many factory exists in any of the three packages to copy
from. The nearest idiom is `fairdm/core/abstract.py:83`, which filters concepts by vocabulary name
and calls `.set()`.

### R3 — What the factory bases provide

`SampleFactory` and `MeasurementFactory` are abstract and live in `fairdm/factories/core.py:476`
and `:610`. Both supply `name` and a `dataset` via sub-factory. `SampleFactory` also supplies
`local_id`, `status` and a null `location`. **`MeasurementFactory` supplies no `sample`**, and
`Measurement.sample` is non-nullable (`fairdm/core/measurement/models.py:70`), so every measurement
factory must supply one — which the app's factories already do.

Both carry opt-in `descriptions` and `dates` hooks that do nothing unless passed a count.
