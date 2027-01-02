# FS-002 decisions

Built from:

- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/007-quality-scores/decisions.md (the opening, the sources, D1 to D20, D22 to D36, D38, D39 and D41 to D43; D21, D37 and D40, on the measurement page, are FS-003's; the opening, D38 and D39 are also FS-003's)
- https://github.com/ihfc-iugg/ghfdb-portal/blob/14997d8ab8993eee263b12a758d5c8587723d946/specs/007-quality-scores/spec.md (Clarifications, all five questions of the session of 2026-09-29)

Each section below keeps its own D-numbers, and the R-, FR-, SC- and US-numbers it cites belong to the old quality scores specification, 007, named in its section's "From 007." line. An R-number refers to that specification's research, now in [research.md](research.md). A T-number names a task in 007's task list, its `tasks.md`, which was not carried over; a heading names the task by what it did instead. FS-001 is this repository's specification of the heat flow records. 007's decisions on the page a measurement is shown on (D21, D37 and D40) are in [FS-003's decisions](../003-heat-flow-record-pages/decisions.md), the specification of the heat flow record pages; a reference to them below is to that file. Issue numbers are this repository's. Much of this was written before each correction type took its statuses from the published IHFC vocabulary (#336), before an unspecified correction was stored with no status (ADR 0027), and before the migrations were started again (#326). Those sections are kept as they were; "Where the code differs", at the end, says what the code does now.

## How these decisions were taken

From 007.

These are the decisions taken during this feature, and why. Rationale too detailed for
[spec.md](spec.md) lives here. The trail of approvals lives on the feature's issue.

## Which scheme the portal follows

From 007.

### Sources

The scheme is described in four places, and they do not agree everywhere:

| Short name | Source |
|---|---|
| **Paper** | Fuchs et al. (2023), "Quality-assurance of heat-flow data: The new structure and evaluation scheme of the IHFC Global Heat Flow Database", Tectonophysics 863:229976. Tables 1–5, Figs. 3–5. |
| **Toolbox** | Heat Flow Quality Analysis Toolbox (hfqa_tool) V0.2, Dergunova et al. (2026), doi:10.5880/fidgeo.2026.032. The release matches commit `e1688bf` of github.com/viktoriadergunova/hfqa_tool. |
| **Release paper** | Neumann et al. (2026), "The 2024 release of the GHFDB", ESSD 18:4639–4668, section 4.1. It names the toolbox as the version the release was scored with. |
| **Website** | heatflow.world, data quality scheme page, and the walkthrough video "Quality standards for the IHFC Global Heat Flow Database" (2024). |

The toolbox's earlier version (v0.1, Chishti et al. 2025, the `ihfc-iugg/hfqa_tool` repository) is
superseded by V0.2 and is not followed.

### Clarifications (007, session 2026-09-29)

- **Q: Which version of the scheme does the portal follow: the 2023 paper or the toolbox that scored
  the 2024 release?**
  A: Toolbox version 0.2 (Dergunova et al., 2026). It is the version the 2024 GHFDB release was
  scored with, and the ESSD paper describing that release names it. The 2023 paper remains the
  scheme's conceptual reference. Where the two differ, the toolbox decides. The differences are
  listed in [decisions.md](decisions.md).

- **Q: Where must the portal's scores agree with the toolbox's, given the uncorrected and corrected
  split?**
  A: On everything a data user compares: the U-score, the M-score, the perturbation flags and the
  quality code. The toolbox reports one T and one TC per row, and those equal the child's corrected
  scores, not its measurements' uncorrected ones. The documentation says so (FR-020).

### D1 — The toolbox, not the paper, is the definition

Where the paper and the toolbox differ, the toolbox decides. The toolbox scored the published
release, so following it keeps the portal's scores comparable with the scores data users already
have. The paper remains the conceptual reference and the place the scheme's intent is explained.

The rule changes this brings in, relative to the paper:

- A U-score with an uncertainty of zero is not determined, where a literal reading of the paper
  gives U1.
- A measurement is routed to the probe-sensing or the borehole and mine rules by its site's
  exploration method. An exploration method that is empty, unspecified, "other" or neither routes
  to nothing, and the M-score is not determined.
- A borehole gradient counts as a continuous log only when it has more than three temperature
  recordings and every temperature method at top and bottom is a logging or distributed-sensing
  method. Otherwise it is scored as multiple single points, with no condition on the count.
- A borehole temperature method recorded as unspecified or other is scored as an estimate.
- A borehole conductivity with neither interval top nor bottom depth gets a fixed TC-score of 0.1
  and the missing-information mark.
- A borehole conductivity's number of measurements is not scored when its location is literature
  or unspecified.
- A borehole conductivity's pT conditions earn their score only when the child's in-situ correction
  agrees with them (see D3).
- The probe estimation methods include the two well-log methods in the −0.1 group, and chlorine
  content, unspecified and other in the −0.2 group.
- The probe bin edges are the toolbox's own: penetration above 10 m is +0.1, above 3 m is 0, above
  1 m is −0.1, otherwise −0.2. Temperature recordings above 5 are +0.1, 3 or more are 0, exactly 2
  is −0.1, otherwise −0.2.
- A probe site with an elevation of zero or above has no water depth, and that criterion is
  treated as missing.
- The missing-information mark is set by an empty input only. An input recorded as unspecified
  takes the largest penalty without the mark. The paper sets the mark for both. The toolbox's own
  test documentation states the narrower rule explicitly.

**ADR:** none. Choosing which published scheme to follow is the feature's own subject, and ADR-0004
already records that the portal computes quality itself.

### D10 — The paper's worked examples are not the conformance oracle

The paper's Table 5 contradicts its own inputs or its own rules in five places:

- example F's temperature penalty
- example J's U-score, whose uncertainty ratio gives U2 while the table says U3
- the U-score labelled on location 2
- location 1's inherited code, which ignores the relevance flags
- example I's M4x at exactly 0.25 (see D7)

The toolbox's own tests and test documentation are the reference the implementation is checked
against. The paper's examples are used only where they agree with the toolbox.

**ADR:** none. It settles how this feature reads the scheme, and the spec records it.

### D12 — The toolbox's code is the oracle where its own tests disagree with it

Running the toolbox's scoring tests against its V0.2 code shows two failures. A borehole test
expects no missing-information mark on a row that records "unspecified" everywhere, but the row
leaves the in-situ correction empty, and the code marks that. A probe test reads a `source_type`
block the probe schema does not have. Its worked-example spreadsheet (`m_score_tests.xlsx`) also
gives `M1`, `M2`, `M3` and `M4` where the code gives `M1x`, `M2x`, `M3x` and `M4x`, for the same
reason: none of its rows carries an in-situ correction. The classes agree. Only the mark differs.

The code is what scored the 2024 release, so the portal's conformance cases are the code's output
for each input, recorded in [research.md](research.md) R3. Where the spreadsheet's expected column
differs, it differs by that mark and nothing else.

**ADR:** none. It settles how this feature reads the scheme, and the spec records it.

## Scoring a gradient and a conductivity

From 007.

### D8 — Multi-valued fields take the poorest matching class

Several inputs are vocabulary fields that can hold more than one concept. The paper does not say
how to score them. The toolbox scores every concept that matches and takes the largest penalty,
and the portal does the same.

**ADR:** none. It settles how this feature reads the scheme, and the spec records it.

### D15 — Four misspelled method tokens in the toolbox are read as the methods they name

The toolbox's borehole temperature lists spell three methods in ways that match no value of the
published vocabulary: `[HFT-FTeq]` (for HT-FTeq), and `[HF-FTpert]` and `[HFT-FTpert]` (for
HT-FTpert). One entry also carries a leading space (`" [cHT-FT]"`, listed correctly beside it).
Read literally, a gradient measured with either method matches nothing and is scored as
unresolvable. The lists place them in the equilibrium and perturbed groups by name, and that is
what the portal does.

Other gaps in the lists are kept as the toolbox has them. DTS-equilibrium appears only in the continuous-log
case, and the surface-plus-single-point case has no HT-FTeq. The toolbox decides (D1), and nothing
in its documentation says otherwise.

**ADR:** none. It settles how this feature reads the scheme, and the spec records it.

### D16 — A borehole temperature method that fits no case is marked

When none of a borehole gradient's temperature methods fits its case's groups, the toolbox takes
the case's largest penalty and sets the missing-information mark. Its schema names this as
"apply max penalty for unresolvable case and flag x". FR-009 allows the mark "where the scheme
names a specific case", so the portal marks it too. It is the second such case, beside a borehole
conductivity's location.

**ADR:** none. It settles how this feature reads the scheme, and the spec records it.

### D17 — Measurements are routed by the site's exploration method

The portal's exploration-method vocabulary maps onto the toolbox's routing words as follows.
Probe-sensing: probing onshore, probing offshore, probing clustering. Borehole and mine: drilling,
drilling clustering, mining, tunnelling, indirect. Not determined: other, unspecified, empty. The
`is_probe` property on the child, which tested for probe metadata, is not how the scheme routes and
is no longer used for scoring.

**ADR:** none. It settles how this feature reads the scheme, and the spec records it.

### D26 — A not-determined measurement score is stored as null and unmarked

When the site's exploration method routes to neither rule set, there is no score to reach and no
input was missing, so `SubScore(None, False)` is what `refresh_score()` stores: `score` null and
`score_missing` false. The mark means "an input the scheme needed was empty". Nothing was scored,
so nothing needed one.

**Revisit if:** the assessment team wants a not-determined score to be filterable apart from a
scored one. A null `score` already is.

**ADR:** none. It settles how this feature stores a score, and the spec records it.

### D34 — `route()` reads the exploration method's name when the site was read back from the database

**Decision:** `quality.route` takes `getattr(method, "name", method)` before looking up `ROUTES`.
This is a two-line change in `project/heat_flow/quality.py`, which the US4 tasks do not list.

**Why:** a `HeatFlowSite` read back from the database holds `explo_method` as a `Concept`, which
is not a key of `ROUTES`, so every measurement scored from a stored record came out `None` (and
every child `Mx`). US1 to US3 only scored instances built in memory, where the field still holds
the string. The cascade and the refresh command always read records back, so without this they
would overwrite every correct score with "not determined". Two tests in
`tests/test_heat_flow/test_signals.py` (`TestRecordsLoadedFromTheDatabase`) failed before the change.

**Revisit if:** the maintainers prefer to land it as a US1 fix. It is separate from the cascade and reverts
by deleting the two lines.

**ADR:** none - a defect fix.

## Uncorrected and corrected scores

From 007.

### Clarifications (007, session 2026-09-29)

- **Q: What makes a stored score "uncorrected", and how can a corrected score be lower than it?**
  A: The uncorrected score reads nothing that belongs to a child. Two of the three child-dependent
  rules can only waive a penalty, so a corrected T-score is never below the uncorrected one. The
  third, the borehole pT agreement, can only impose one. The uncorrected TC-score scores the
  conductivity's pT conditions on their own terms, and the child's corrected TC-score applies the
  toolbox's requirement that its in-situ correction agrees. "Corrected" means "with the child's
  corrections taken into account", not "improved".

- **Q: Does a missing-information mark on an uncorrected score survive into the corrected one?**
  A: Only if the information is still missing once the child's corrections are applied. A probe
  gradient with no recorded tilt is marked missing information. A child recording a tilt
  correction waives the tilt criterion entirely, as the toolbox does, so that child's corrected
  T-score carries no mark from tilt.

### D2 — Uncorrected scores on the measurement, corrected scores on the child

The scheme reads three things from the child when scoring a gradient or a conductivity:

- the tilt correction (the child's temperature correction recorded as tilt corrected)
- the bottom-water temperature correction (its surface and climatic correction recorded as present
  and corrected)
- the in-situ correction, which must agree with a borehole conductivity's pT conditions

A gradient or conductivity can be used by several children, and it must carry the same score
whichever child uses it. So the score stored on the measurement reads nothing from any child. Each
child applies those three rules to reach its own corrected T-score and TC-score, and its M-score is
calculated from those.

The alternative was to move the three corrections onto the gradient and the conductivity, on the
grounds that a correction to the temperature data physically belongs to the gradient. It was
rejected for three reasons:

- It changes a data model already settled.
- The published structure keeps all three as child columns.
- The bottom-water correction is also one of the child's perturbation flags, so it would have to be
  read from two places.

Decided by the maintainer while the feature was being specified, 2026-09-29.

**ADR:** none. The spec records it, and it is local to how this feature stores scores.

### D3 — The uncorrected TC-score scores pT conditions alone

The toolbox scores a borehole conductivity's pT conditions only when the in-situ correction on the
same row agrees: in-situ pT with "considered – pT", p- or T-only with "considered – p" or
"considered – T", ambient with "not considered" or unspecified. Anything else takes −0.2.

The uncorrected TC-score cannot read the child, so it scores the pT conditions as the paper's
Table 3 does, on their own terms. The child's corrected TC-score applies the agreement
requirement. A corrected TC-score can therefore be lower than the uncorrected one, which is why the
spec defines "corrected" as "with the child's corrections taken into account" rather than
"improved".

**ADR:** none. It settles how this feature reads the scheme, and the spec records it.

### D4 — The corrected scores are stored, not calculated when read

A calculated property would avoid a second stored copy, but a query filtering children by T-score
or TC-score could then only reach the measurement's uncorrected score through the relation. Where
a correction applied, it would return the wrong children without any sign of it. The corrected
scores have exactly the same inputs as the stored M-score, so they are recalculated at the same
moment and add no risk of going stale beyond what the M-score already carries.

Decided by the maintainer while the feature was being specified, 2026-09-29.

**ADR:** none. It settles how this feature reads the scheme, and the spec records it.

### D11 — The probe tilt correction is read from the temperature correction

The paper conditions the tilt rule on the in-situ correction column. The toolbox reads the
temperature correction column, whose vocabulary is the one that holds "tilt corrected". The
portal's own vocabulary agrees with the toolbox, so the portal reads the child's temperature
correction.

**ADR:** none. It settles how this feature reads the scheme, and the spec records it.

### D13 — A borehole child with no in-situ correction takes the agreement penalty

The toolbox's pT rule for a borehole conductivity needs the child's in-situ correction. When the
child records none, the code applies the criterion's largest penalty (−0.2) and the
missing-information mark. The portal does the same, because the corrected TC-score applies the
toolbox's agreement requirement (D3, and the spec's second clarification). An empty input the
score needed carries the mark (FR-009).

This narrows US2 scenario 6 for borehole children. A child "with none of those three
corrections" keeps its conductivity's own TC-score only if it is a probe child, or if its in-situ
correction is recorded and agrees. The alternative reading, where no in-situ correction means no
agreement rule, contradicts the toolbox and its worked example "CONTINUOUS_PERT + TC_OK": that
example reaches its expected M2 only with the −0.2. Put to the maintainer with the plan.

The file import writes all nine correction rows and turns an empty cell into `-` (D14). So an
imported child is never missing its in-situ correction, and the marked case only arises for a child
created outside the import.

**ADR:** none. It settles how this feature reads the scheme, and the spec records it.

### D14 — A correction recorded as `-` is unspecified, a missing one is empty

The scheme tells an empty input (largest penalty, marked) from one recorded as unspecified
(largest penalty, not marked). A child's corrections are stored one row per disturbance type, and
the file import writes an empty cell as a row with status `-`, whose label is "unspecified". So the
portal cannot tell those two apart for a correction. It reads `-` as recorded unspecified and a
missing row as empty. Only the in-situ correction's pT agreement is affected. The perturbation
flags write `-` for both, as the toolbox does.

**ADR:** none. It settles how this feature reads the scheme, and the spec records it.

## The quality code

From 007.

### D5 — The quality code is written with two full stops

The paper, the website's flowchart and the toolbox's README write `U1M2.SxxxCxR`. The toolbox's code
writes `U1.M2.SxxxCxR`, and its own unit test asserts that form. The portal already writes the
dotted form (`Ux.Mx.-------` is the current default), and the toolbox is the definition (D1), so
the dotted form stays.

**ADR:** none. It settles how this feature reads the scheme, and the spec records it.

### D6 — Heat refraction is R, and the flags follow the paper's figure order

The paper's text, its Fig. 4, the website, the release paper and the toolbox's code all write heat
refraction as R and put surface-temperature variation fifth and convection sixth. The paper's
Table 5 writes heat refraction as h/H and swaps the fifth and sixth positions, and the toolbox's
README copies one of its examples. Table 5 is the outlier, so the portal follows everything else.

**ADR:** none. It settles how this feature reads the scheme, and the spec records it.

### D7 — A product on a class boundary takes the better class

The paper's Fig. 3 legend gives the classes as ranges that share their end points. Its worked
example I, and some grid cells, place an exact 0.25 or 0.50 in the poorer class. That is consistent
with floating-point sums such as 1 − 0.1 − 0.2 − 0.2 = 0.4999…, not with an intended strict
inequality. The toolbox rounds the product to three decimal places and compares with "at least",
and the portal does the same.

**ADR:** none. It settles how this feature reads the scheme, and the spec records it.

## What a parent inherits

From 007.

### Clarifications (007, session 2026-09-29)

- **Q: What does a parent inherit when it has one child that is not marked relevant?**
  A: That child's quality. The 2023 paper says a single child's score "is simply passed to the
  parent level", and a parent with one child rests on it whatever the flag says. With several
  children and none marked relevant there is nothing the parent rests on, so its quality is not
  determined.

### D9 — Parent inheritance follows the toolbox, with one addition

The paper says a parent inherits the poorest U-score and M-score among its relevant children, and
that a single child's score passes straight up. It does not say how the parent's perturbation
flags are chosen, or how an M-score marked as missing information ranks against one that is not.
The toolbox's inheritance, added after V0.2 in the same repository, answers both:

- U ranks U1, U2, U3, U4, then Ux as poorest.
- M ranks M1 to M4, then M1x to M4x, then Mx as poorest. Any marked M-score is poorer than any
  unmarked one.
- The perturbation flags are taken whole from the child with the poorest U-score, with the poorest
  M-score deciding a tie.

The portal adds one rule. A parent with exactly one child inherits it whether or not that child is
marked relevant, because the paper's single-child case does not depend on the flag. A parent with
several children and none marked relevant is not determined.

**ADR:** none. It settles how this feature reads the scheme, and the spec records it.

### D30 — A parent inherits from its children's stored scores, ranked by the choice lists' order

**Decision:** `QualityScheme.inherit` reads each child's stored `U_score`, `M_score` and `quality`,
and never recalculates a child. Ranking is the declared order of `UScoreOptions` and
`MScoreOptions` (`QualityScheme.U_RANK`, `QualityScheme.M_RANK`), which is already best to poorest
with the marked grades after the unmarked and `Mx` last. The flags are the last seven characters of
the poorest child's code, and a child with no code yet contributes `-------`. `ParentHeatFlow`
selects the children: its only child whatever the flag, else those marked relevant.

**Why:** the cascade refreshes each child before its parent, so the stored values are current, and
one place holds the ranking. A second ranking table would be a second thing to keep in step with the
choice lists.

**Revisit if:** a choice list is reordered or gains a grade. The ranking test would fail first.

**ADR:** none - follows D9.

## What is stored

From 007.

### D18 — What is stored, and which fields are indexed

- **Thermal gradient, interval conductivity:** the existing `score` becomes nullable, and null
  means not determined. It loses its 0–1 bounds, because the scheme's scores run from 0.1 to 1.2.
  New `score_missing` (boolean) and `quality_scheme` (the revision). `score` is indexed on both,
  since the assessment team filters measurements by it. The conductivity has no index on it today.
  `score_missing` and `quality_scheme` are not indexed: no page or query filters on them, and the
  refresh command's stale check (D20) is a single scan at deploy time.
- **Child:** new `T_score` and `TC_score` (the corrected scores, nullable floats, indexed, per
  FR-005 and D4), `T_score_missing`, `TC_score_missing` and `quality_scheme`. `M_score` widens to
  three characters for `M1x`–`M4x`. `quality` widens to fourteen for the longest code,
  `Ux.M4x.SETPVCR`. `U_score` and `M_score` keep their indexes.
- **Parent:** new `U_score` and `M_score` (indexed, like the child's) and `quality_scheme`.
  `quality` widens to fourteen.
- **Perturbation flags are not stored separately.** They are the last seven characters of the
  quality code. A second copy would be a second thing to keep current.

The choice lists keep their names (`UScoreOptions`, `MScoreOptions`), and `MScoreOptions` gains the
four marked classes.

**ADR:** none. Field-level storage for this feature, recorded in `docs/ghfdb_fields.md`.

### D25 — The first task widens `HeatFlow.M_score` and carries a placeholder migration

`MScoreOptions` gains `M1x`–`M4x` in T001, as the task says. Three characters no longer fit the
two-character field, and Django's system check refuses a field whose `max_length` is shorter than
its longest choice. So T001 also widens `M_score` to three characters and records it in
`0014_quality_scores.py`, which keeps `manage.py check` and the migration-state test green at the
T001 commit. T002 regenerates that file to add the gradient and conductivity fields, so the
feature still ends with one migration.

**Revisit if:** T002 cannot regenerate the file, in which case it stacks a second migration and
the two are squashed before the feature is finished.

**ADR:** none. A sequencing note for one migration, superseded when T002 regenerated it.

### D27 — The stored score fields are not editable, and the receivers ignore the concept side

`score`, `score_missing` and `quality_scheme` on the gradient and the conductivity are calculated,
so they are `editable=False`: no form offers a value the next save would overwrite. The factory and
the ORM can still assign them. The concept receivers act on a change made from the measurement's
own field. Adding a measurement from a concept's reverse accessor (`reverse=True`) names no
instance to refresh and is ignored. Nothing in the portal writes that way, and the refresh command
(US4) repairs any record written some other way.

D25's placeholder migration is regenerated by T002 into the feature's single `0014_quality_scores`.

**Revisit if:** something starts attaching concepts through the reverse accessor.

**ADR:** none. Local to how this feature stores and refreshes scores.

### D29 — The child's calculated fields are not editable, including the existing three

**Decision:** `U_score`, `M_score` and `quality` gain `editable=False` along with the new child
fields, as D27 did for the measurements. `HeatFlow.refresh_quality` is the only writer, and the
ORM and the factories can still assign them.

**Why:** a value a form offered would be overwritten by the next save. No form, import column or
registry `fields` list names them.

**Revisit if:** a maintainer needs to hand-set a quality code.

**ADR:** none - follows D27.

### D32 — `quality` leaves `ParentHeatFlowConfig.fields`

**Decision:** making `ParentHeatFlow.quality` non-editable made the registry's model form raise
`FieldError` on it, so `"quality"` is removed from `ParentHeatFlowConfig.fields` (D18 allowed this).
The form already raised the same error on `ghfdb_id`, which has been `editable=False` since before
this feature, so the registry form was not usable before and is still not. `ghfdb_id` is left alone.

**Why:** the field is calculated; a form that offered it would be overwritten by the next child save.

**Revisit if:** the maintainer wants the parent's quality shown on its detail page, which needs a
read-only field list rather than the form's.

**ADR:** none - follows D29.

## Keeping scores current

From 007.

### D19 — Scores are recalculated when their inputs are written

Signal receivers recalculate a score when one of its inputs is saved, deleted or has a vocabulary
value added or removed. They recalculate the measurement's own score, then every child using the
measurement, then each of those children's parents. Each refresh writes with a queryset `update`,
so it does not fire the receivers again. Saving a parent does not recalculate it: its inputs are
its children, and the choice of which are relevant stays manual.

A file import writes one child with a dozen saves and vocabulary additions. Recalculating after
each would score every record many times over. So the child import holds recalculation back while
it runs and scores everything it wrote once, at the end and inside the import's own transaction,
so a dry run leaves nothing behind.

A queryset `update` or `bulk_create` bypasses the receivers, as it does every Django signal. The
refresh command (D20) is the repair for that, and the documentation says so.

**ADR:** docs/adr/0022-stored-quality-scores-are-recalculated-when-their-inputs-are-written.md

### D20 — Records are scored at deployment by a refresh that runs on start

FR-015 asks for every existing record to be scored as part of the deployment. A data migration
would have to call the scoring code through historical models, which do not carry it, or through
the live ones, which breaks the moment a later migration changes a field. Instead a management
command, `refresh_quality`, recalculates every record whose stored scheme revision is not the
current one. The container runs it after `migrate` on every start. Once everything is current it is
a count and nothing else. The same command adopts a later scheme revision (the spec's last
assumption), and `--all` recalculates regardless.

**ADR:** docs/adr/0022-stored-quality-scores-are-recalculated-when-their-inputs-are-written.md

### D28 — Deleted corrections are collected per process and flushed by one on-commit callback

**Decision:** `Recalculation.child_after_correction_deleted` adds the child's pk to a class-level
set and registers `Recalculation.refresh_collected` with `transaction.on_commit` unless one is
already registered on the connection. The callback refreshes the children that still exist. A
child's own save and a correction's save refresh the child inline.

**Why:** a dataset delete cascades through every correction of every child, and a child delete
through its own. One callback per delete would rescore each child up to nine times, or rescore a
child that is gone. The set can hold a pk whose transaction rolled back. The next flush then
refreshes that child once more, which is idempotent.

**Revisit if:** US4 folds this into the import deferral, or the project runs on several databases.

**ADR:** none - local to the receivers.

### D31 — A child's refresh now ends with its parent's, and the delete collector carries parents

**Decision:** `Recalculation.child` refreshes the child, then the parent it rests under, so a
child's save and its corrections' saves and deletes all reach the parent. A `pre_save` receiver
(`remember_parent_before_save`) reads the parent a saved child is leaving, and `refresh_child_on_save`
refreshes that parent too when `parent` changed. A deleted child adds its parent to the same
on-commit collector D28 built (`_deleted_child_parents`), and `refresh_collected` refreshes the
parents that still exist after the children.

**Why:** a dataset delete cascades through every child, so an inline refresh would rescore a
parent once per child, or a parent that is about to go (D19, D24).

**Revisit if:** US4 folds the collector into the import deferral.

**ADR:** none - local to the receivers.

### D33 — One collector, and a weakly held flag instead of reading Django's commit list

**Decision:** `Recalculation` keeps one collector (`gradients`, `conductivities`, `children`,
`parents`) and one `request()` entry point. A request refreshes at once, or is collected when it
comes from a delete (`when_committed`) or while `deferred()` is active. The refresh expands in
cascade order: the named measurements, then the children that use them plus the named children,
then those children's parents plus the named parents. The on-commit callback is an `OnCommit`
instance held by a `weakref`, so "already scheduled" means the weak reference is alive. It no longer
reads `connection.run_on_commit`.

**Why:** a plain boolean set on registration and cleared on run (the task's wording) is never
cleared when the transaction rolls back, because the callback is dropped unrun. The next
transaction would then never schedule, and every later delete would leave its parent stale. The
same wedge hit seven existing tests when tried, through `django_capture_on_commit_callbacks`
(`execute=False`). A dropped callback is garbage collected, so a weak reference reads as cleared
with no internal attribute read. `test_a_rolled_back_transaction_does_not_stop_the_next_one_scheduling`
pins it.

**Revisit if:** Django gains a public way to ask whether a callback is still registered.

**ADR:** none - local to the receivers.

### D35 — The child resource holds its deferral in an `ExitStack` it owns for one `import_data` call

**Decision:** `GHFDBChildImportResource.before_import` enters `Recalculation.deferred()` on an
`ExitStack` created in `import_data`; `after_import` closes the stack, which flushes. `import_data`
runs `super().import_data` inside `with self._recalculation`, so an exception that skips
`after_import` exits the deferral with the exception, which discards what was collected and switches
recalculation on again.

**Why:** the deferral has to start and end in two different hooks, inside the import's transaction
(a dry run or check rolls the scores back with the rows), and still end on failure. Left to garbage
collection it would only reset when the resource is collected. The test keeps the resource alive so
that it fails without the `with`.

**Revisit if:** FairDM or django-import-export gives resources a single hook around the whole
import.

**ADR:** none - local to the resource.

### D36 — The command reads pks first and refreshes in chunks; a child reads its corrections through `.all()`

**Decision:** `refresh_quality` lists the pks of each level (stale-only, or every record with
`--all`), then fetches `CHUNK_SIZE` (500) records at a time with the concept fields prefetched
(for a child, through `thermal_gradient__…` and `thermal_conductivity__…` too) and its
corrections, and refreshes each. `HeatFlow.refresh_quality` reads `self.corrections.all()` in place
of `self.corrections.values_list(...)`, so the prefetch is used. A refresh with nothing prefetched
makes the same one query as before.

**Why:** walking a queryset that the refresh is shrinking (stale-only) risks skipping rows, and a
`values_list` bypasses a prefetch (a design review finding). About 18 queries per determination
remain in the tests (its gradient, conductivity, child and parent), most of them the polymorphic
reads of the interval and site, which cannot be prefetched here.

**Revisit if:** the first run at release size is too slow on the server.

**ADR:** none - local to the command.

### D41 — Each thread keeps its own collector

**Decision:** The pks collected for a refresh, and the flag that says a refresh is scheduled, are
held per thread. D33's single entry point, cascade order and weakly held callback are unchanged.

**Why:** D33 kept them on the class, shared by every thread in a process. A commit in one thread
then flushed what an import in another thread had collected, on a connection that could not see
the import's uncommitted rows, and those records stayed unscored. The deployment runs one request
per process, so it was not reachable there. It was reachable on any threaded server, Django's
development server included. `test_a_thread_flushes_only_what_it_collected` pins it.

**Revisit if:** the portal moves to an asynchronous server, where one thread serves several
requests.

**ADR:** none - local to the receivers.

### D42 — Recalculation stays in signal receivers, against the Django standard's default

**Decision:** The receivers D19 describes stay. The repository's Django standard, added after this
feature was planned, says a step an operation is wrong without is called by name and never from a
signal, and that a signal is for code that must not know about the sender. This feature keeps
receivers inside one app as a recorded exception.

**Why:** two of the writes a score depends on call no method on the record. A vocabulary value
added to or removed from a many-to-many field sends `m2m_changed` and nothing else. A record
removed by a cascade is deleted without its `delete()` running. The standard itself says `save()`
and `delete()` cannot carry anything that must hold on every write. Only a receiver sees those
two, and calling the refresh from `save()` while they stay in receivers would leave two
mechanisms for one rule.

**Revisit if:** Django gives many-to-many changes and cascade deletes a model-level hook.

**ADR:** docs/adr/0022-stored-quality-scores-are-recalculated-when-their-inputs-are-written.md

## Reading an imported file

From 007.

### D22 — The import reads a correction cell by its label

`_parse_correction_status` accepted only the portal's internal status keys and "yes". A published
file carries labels such as `[Present and corrected]`, so every imported correction was stored as
`-`. The child rules and the perturbation flags would then read nothing from imported data
(FR-004, FR-011). The parser now also resolves a label, normalised the way the vocabulary columns
are. A status its type does not accept falls back to `-`, as an unrecognised cell always has, so a
file that imports today still imports. Records imported before this change keep their `-` until
they are re-imported.

Raised at design review.

**ADR:** none. Local to the import's reading of one column group.

### D23 — The import stores `[unspecified]` as the vocabulary's own concept

The vocabulary columns treated an `[unspecified]` cell as blank. The scheme scores the two
differently (FR-009): unspecified takes the largest penalty without the mark, empty takes it with
the mark. Under the old reading every imported "unspecified" would carry the mark. Where a
vocabulary defines an `unspecified` concept, the import now stores it. A blank cell stays empty, and
an export writes the concept back. The single-valued columns and the acquisition date keep reading
it as blank, because nothing in the scheme tells the two apart there. No recorded decision
explained the old reading for concept columns, and no existing test pins it. It was put to the
maintainer while the feature was being planned, with no reply, so it is reported with the plan, where it can be
vetoed.

Raised at design review.

**ADR:** none. Local to the import's reading of vocabulary columns.

## Tests, and where open points went

From 007.

### D24 — Existing assertions this feature changes, and why

Two existing tests pin behaviour the approved specification changes. Each is adjusted in the task
named, and nothing else in either test moves:

- `test_conductivity_vocabulary_fields_count_and_score_persist` asserts that a conductivity
  keeps a `score` supplied by hand. FR-002 and ADR-0004 require the score to be calculated, so the
  assertion reads the calculated value instead (T002).
- `test_two_determinations_under_one_parent_repeat_its_values` sets a parent's quality before
  building its children. FR-012 makes the children's scores overwrite it, so the setup sets it after
  them. The assertion is unchanged (T008).

The correction-status assertion behind T005 is different in kind. No 007 requirement names that
validation, so it waits on the maintainer.

Also from design review: delete receivers collect and refresh on commit. A dataset
delete cascades through every correction, and refreshing per row would issue tens of thousands of
queries for records that are being deleted anyway.

**ADR:** none. It records this feature's test adjustments.

### D43 — The review fixes strengthen three assertions in tests this feature wrote

**Decision:** Three tests written earlier on this branch are edited by the review fixes. In
`test_signals.py`, a concept change now asserts the score it produces, where it asserted only that
a score existed. In `test_quality.py`, an empty saturation input now asserts the value as well as
the mark, and the example code in the formatting test is one the scheme can write. Nothing is
removed and no assertion is loosened.

**Why:** the first two could not fail. Each was run against the change it guards (the concept
receiver switched off, the saturation rule no longer reading the location) and went red.

**Revisit if:** never. It records why existing tests changed.

**ADR:** none - it records a change to tests.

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

## Where the code differs

Checked against the code at the source commit. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### Which scheme the portal follows

- **The data user's documentation still says two of the child rules cannot be stored** (the fifth clarification, and FR-020: "how the portal's uncorrected and corrected sub-scores relate to the toolbox's own"). `docs/guides/quality-scores.md`, *How these match the toolbox*, says the model cannot yet record a tilt-corrected temperature correction or the "considered" in-situ statuses, so a stored child can differ from the toolbox. The glossary's **Corrected score** entry in `CONTEXT.md` limits the match with the toolbox to rows recording neither. Since #336 the model records both (see the next topic), so the code now matches the toolbox on those rows too and the two documents are out of date.

### Scoring a gradient and a conductivity

- **A measurement's route is read from the exploration method's address** (D34: "`quality.route` takes `getattr(method, "name", method)` before looking up `ROUTES`"). `route()` in `project/heat_flow/quality.py` reads the site's `explo_method_id`, the concept's address, and looks up the identifier after its last `/` in `ROUTES`. It never reads the concept itself, so a site read back from the database and one built in memory route the same way, which `TestRecordsLoadedFromTheDatabase` in `tests/test_heat_flow/test_signals.py` still pins. Why: the move to FairDM 0.5.0 and django-literature 0.4 (#328).
- **A measurement's site is read through its interval directly** (R4: "reached as `measurement.sample.heatflowinterval.site`"). `Reading.site()` reads `measurement.sample.site`, and `Reading.probe_metadata()` reads `measurement.sample.probe_metadata`.
- **`HeatFlow.is_probe` is still on the model** (D17: "is no longer used for scoring"). Nothing in `project/` reads it. Its only reader is `test_heat_flow_is_probe_property` in `tests/test_heat_flow/test_models/test_child.py`.

### Uncorrected and corrected scores

- **A child can now record every status the child rules read** (R5: "no child can currently record the tilt correction the probe waiver reads (D11), nor the 'considered' values the borehole pT agreement reads"; D24 and D38 on the task that would have changed it). `HeatFlowCorrection.valid_statuses()` in `project/heat_flow/models/child.py` reads each correction type's collection of the published heat-flow-correction vocabulary (`HeatFlowCorrection.STATUS_COLLECTIONS`), and `HeatFlowCorrection.save()` refuses only a status outside it. The in-situ type accepts "considered – p", "considered – T", "considered – pT" and "not considered", and the temperature type accepts "tilt corrected". `test_a_status_in_the_flags_own_collection_is_accepted` pins both. Why: "Move to the published IHFC vocabulary identifiers and collections" (#336), which closed #258. The test of a stored child's scores against the toolbox still leaves out the five cases that needed those statuses (`UNSTORABLE_CASES` in `tests/test_heat_flow/test_models/test_child.py`, whose comment still cites R5), and the two model-level cases D38 asked for were not added.
- **An unspecified correction is stored with an empty status, not `-`** (D14: "the file import writes an empty cell as a row with status `-`"; D22: "falls back to `-`"). `HeatFlowCorrection.status` is blank for a correction whose status is unknown, and "unspecified" is not one of the statuses a correction can hold. `GHFDBChildImportResource._parse_correction_status()` in `project/ghfdb/resources/child.py` returns an empty status for a blank cell, `-`, `[unspecified]`, a status the type's collection does not hold and a cell that matches nothing. The scores are unchanged: `BoreholeRules.PT_CORRECTED` reads an empty in-situ status as D14 read `-`, and a child with no in-situ row still passes `None`, which takes the mark. Why: `docs/adr/0027-an-unspecified-correction-is-stored-with-no-status.md` (#291).
- **Whether a borehole child with no in-situ correction should take the penalty is still open** (D13). The code applies it, as D13 decided; #259 asks the question.

### What a parent inherits

- **The children a parent rests on are chosen by `ParentHeatFlow.quality_basis()`** (D30: "`ParentHeatFlow` selects the children"). `quality_basis()` in `project/heat_flow/models/parent.py` returns the basis (`single`, `relevant`, `none` or `empty`) with the children, `ParentHeatFlow.refresh_quality()` passes those children to `QualityScheme.inherit()`, and the parent's page reads the same method to say what its quality rests on (FS-003).
- **A parent still inherits from children of uploads no curator has approved** (D39's first finding). #262 and #243 are open.

### What is stored

- **The scores are not in a migration of their own** (D25 and D27: "the feature's single `0014_quality_scores`"). The heat flow migrations were started again from 2025.21 (#326), and the fields of D18 are created in `project/heat_flow/migrations/0005_parent_child_data_model.py`. There is no `0014_quality_scores.py`.
- **The parent's registry configuration names its own form** (D32: "the registry form was not usable before and is still not"). `ParentHeatFlowConfig` in `project/heat_flow/config.py` sets `form_class = ParentHeatFlowForm` (#291, FS-004). Its `fields` still leave `quality` out and name `ghfdb_id`.

### Keeping scores current

- **The delete collector is `Recalculation.request()` with `when_committed=True`, held per thread** (D28: "`Recalculation.child_after_correction_deleted` adds the child's pk to a class-level set and registers `Recalculation.refresh_collected`"; D31: "`Recalculation.child` refreshes the child, then the parent", "`_deleted_child_parents`"). None of those names is in the code. D33's single entry point replaced them: `refresh_child_on_correction_delete` and `refresh_parent_on_child_delete` in `project/heat_flow/signals.py` call `Recalculation.request(..., when_committed=True)`, which collects into the thread's `Pending` (D41) and schedules one `OnCommit` callback.
- **Recalculation is also held back by the editing forms and the demo data** (D19 names the child import only). `SectionedForm.save()` in `project/heat_flow/forms.py` writes a record and its related rows inside `Recalculation.deferred()` (FS-004), and `seed_demo_data` builds each demo dataset inside it too (`project/review/management/commands/seed_demo_data.py`, FS-011).
- **The start step is a file the FairDM base image runs, not a command line in a Dockerfile** (R7: "`deploy/Dockerfile` starts the container with `python manage.py migrate --noinput && … && exec gunicorn …`"; D20: "The container runs it after `migrate` on every start"). There is no `deploy/Dockerfile`. The `Dockerfile` at the repository root builds on the FairDM base images and copies `deploy/start/` into `/docker-entrypoint.d/`; the base image's entrypoint migrates, collects static files, runs those start steps and then serves. `deploy/start/10-refresh-quality` runs `refresh_quality`, so the order D20 asked for holds (FS-013). `test_it_refreshes_quality_as_a_start_step` pins it. Timing the first run on a full release is still #260.
