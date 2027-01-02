# FS-002: Quality scores

**Serves**: G6 (Quality scores computed by the portal and authoritative over anything supplied)

The heat flow community grades every heat flow determination with a quality scheme in three parts: a U-score for numerical uncertainty, an M-score for methodological reliability, and seven perturbation flags recording which disturbing effects were recognised and whether they were corrected. The M-score is made from a T-score for how the temperature gradient was determined and a TC-score for how the thermal conductivity was determined. The portal calculates every one of these itself, following version 0.2 of the community's Heat Flow Quality Analysis Toolbox (Dergunova et al. 2026), the version that scored the 2024 GHFDB release, with Fuchs et al. (2023) as the scheme's conceptual reference. A thermal gradient carries its own T-score and an interval conductivity its own TC-score, read only from the measurement, its interval and its site, so a measurement used by several children carries one score. Each child applies three rules that read its own corrections to reach its corrected T-score and TC-score, and from them its M-score, and it carries its U-score, its perturbation flags and the quality code they make together. A parent inherits the poorest grades among the children it rests on, and its value never changes by it. Every score is stored, records the scheme revision that produced it, and is recalculated whenever an input it reads is written, through a form, an import, the administration interface or code. A developer repairs anything written around those writes, or before scoring existed, with `refresh_quality`. A quality code supplied in a file is never stored.

## User stories

### US-1 — A member of the data assessment team reads a thermal gradient's and an interval conductivity's own score — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

When a thermal gradient or an interval conductivity is saved or changed, the portal scores it by the probe-sensing or the borehole and mine rules, chosen by its site's exploration method, and records whether any information the score needed was missing.

**Acceptance scenarios**

1. **Given** a gradient at a site explored by probing, **When** it is scored, **Then** its T-score is the probe-sensing T-score for its probe penetration, number of temperature recordings, water depth and probe tilt, with no correction applied.
2. **Given** a gradient at a site explored by drilling, mining, tunnelling or an indirect method, **When** it is scored, **Then** its T-score is the borehole T-score for its temperature methods at top and bottom and its number of temperature recordings.
3. **Given** a conductivity at a probe or a borehole site, **When** it is scored, **Then** its TC-score is the matching rules' TC-score for its location, source, method, saturation, number of measurements and pT conditions, with no correction applied.
4. **Given** a borehole conductivity whose interval reports neither a top nor a bottom depth, **When** it is scored, **Then** its TC-score is the fixed minimum of 0.1 and is marked as reached with missing information.
5. **Given** a measurement where an input the scheme reads is empty, **When** it is scored, **Then** that criterion takes its largest penalty and the score is marked as reached with missing information.
6. **Given** a measurement where an input is explicitly recorded as unspecified, **When** it is scored, **Then** that criterion takes its largest penalty and the score is not marked.
7. **Given** a measurement at a site whose exploration method is empty, unspecified, other or anything but probing, drilling, mining, tunnelling or an indirect method, **When** it is scored, **Then** its score is stored as not determined, empty and unmarked.
8. **Given** one gradient used by two children with different corrections, **When** both children are read, **Then** the gradient's own T-score is the same for both.
9. **Given** a vocabulary value added to, removed from or cleared out of a field the score reads, **When** the change is saved, **Then** the score is recalculated. **Given** a change to a field the score does not read, **Then** the score is left alone.

### US-2 — A researcher reads a child heat flow's quality code — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

Each child carries a U-score from its value and uncertainty, a corrected T-score and TC-score, an M-score, its seven perturbation flags and the quality code they make together.

**Acceptance scenarios**

1. **Given** a child with a value and a nonzero uncertainty, **When** it is scored, **Then** its U-score is the class the scheme assigns to its uncertainty as a percentage of its value's magnitude, so a negative value is graded like a positive one.
2. **Given** a child whose value is empty or zero, or whose uncertainty is empty or zero, **When** it is scored, **Then** its U-score is `Ux`, not determined.
3. **Given** a probe child that records its temperature correction as tilt corrected, **When** it is scored, **Then** its corrected T-score carries no tilt penalty and no mark from tilt, while its gradient's own T-score still does.
4. **Given** a probe child that records its surface and bottom-water correction as present and corrected, **When** it is scored, **Then** its corrected T-score carries no water depth penalty, while its gradient's own T-score still does.
5. **Given** a borehole child whose in-situ correction does not agree with its conductivity's pT conditions, **When** it is scored, **Then** its corrected TC-score takes the pT criterion's largest penalty, so it can be lower than the conductivity's own score.
6. **Given** a borehole child that records no in-situ correction at all, **When** it is scored, **Then** its corrected TC-score takes the pT criterion's largest penalty and the missing-information mark. **Given** one whose in-situ correction is recorded with no status, **Then** it agrees with ambient or unspecified pT conditions and carries no mark.
7. **Given** a probe child with no tilt or bottom-water correction, **When** it is scored, **Then** its corrected T-score and TC-score equal its measurements' own scores.
8. **Given** a child's corrected T-score and TC-score, **When** it is scored, **Then** its M-score is the class their product, rounded to three places, falls in, marked with an `x` if either corrected score was marked.
9. **Given** a child whose corrected scores' product is exactly on a class boundary, **When** it is scored, **Then** it takes the better class.
10. **Given** a child whose gradient or conductivity is absent, or whose site gives it no rules, **When** it is scored, **Then** its corrected score is empty and its M-score is `Mx`, not determined.
11. **Given** a child's corrections, **When** it is scored, **Then** each of its seven perturbation flags records whether that effect was recognised, whether it was corrected, or that no information is held.
12. **Given** a scored child, **When** its record is read, **Then** it carries a quality code joining its U-score, its M-score and its seven perturbation flags with full stops.
13. **Given** children whose corrected T-scores differ from their gradients' own scores, **When** children are queried by corrected T-score or corrected TC-score, **Then** exactly the children whose own corrected score matches are returned.
14. **Given** an upload template that carries a quality code column, **When** it is imported, **Then** the file is refused and no code is stored (FS-009).

### US-3 — A researcher reads the quality a parent inherits from its children — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

A parent carries the poorest U-score and the poorest M-score among the children it rests on, and the perturbation flags of its poorest child.

**Acceptance scenarios**

1. **Given** a parent with exactly one child, **When** its quality is derived, **Then** it carries that child's U-score, M-score and flags, whether or not the child is marked relevant.
2. **Given** a parent with several children marked relevant, **When** its quality is derived, **Then** its U-score is the poorest U-score among them and its M-score the poorest M-score among them, which may come from different children.
3. **Given** a parent with several children of which only some are marked relevant, **When** its quality is derived, **Then** the children not marked relevant play no part.
4. **Given** a parent with several children and none marked relevant, or with no children, **When** its quality is derived, **Then** it is `Ux.Mx.-------`, not determined.
5. **Given** a parent's relevant children, **When** its perturbation flags are derived, **Then** they are the flags of the child with the poorest U-score, the poorest M-score deciding a tie and the first child deciding a full tie.
6. **Given** relevant children with M-scores that are and are not marked as reached with missing information, **When** the poorest is chosen, **Then** any marked M-score counts as poorer than any unmarked one, and `Mx` counts as poorest of all.
7. **Given** a parent whose quality is derived, **When** its value is read, **Then** it is unchanged.

### US-4 — A researcher reads scores that are current after any change — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

Every score is recalculated whenever one of its inputs is written, wherever that change is made, and records the revision of the scheme that produced it.

**Acceptance scenarios**

1. **Given** a gradient or a conductivity used by several children, **When** it is changed, **Then** its own score, every child using it and every parent above those children are recalculated.
2. **Given** a change to an interval's depths, to its probe metadata, or to a site's elevation or exploration method, **When** it is saved, or the probe metadata deleted, **Then** every score reading it is recalculated, and onward to the children and parents.
3. **Given** a change to a child's value, uncertainty, relevance, gradient or conductivity, or a correction saved on or deleted from it, **When** it is saved, **Then** that child and its parent are recalculated.
4. **Given** a child moved to another parent, or detached from its parent, **When** it is saved, **Then** both the parent it joined and the parent it left are recalculated.
5. **Given** a child deleted, **When** the deletion commits, **Then** its parent is recalculated from the children that remain, and a parent left with no children is not determined.
6. **Given** a dataset imported from a file, **When** the import completes, **Then** every record it wrote carries its scores.
7. **Given** any stored score, **When** it is read, **Then** the revision of the scheme it was calculated under can be read with it.

### US-5 — A developer rescores records with `refresh_quality` — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

Records written before scoring existed, records scored under an earlier revision, and records written in a way that sends no signal are scored by a command.

**Acceptance scenarios**

1. **Given** records with no scheme revision or another revision, **When** `refresh_quality` runs, **Then** every one of them is scored under the current revision without anyone re-entering data, gradients and conductivities first, then children, then parents, so each level reads fresh scores from the level below. The portal runs it on every start (FS-013).
2. **Given** a portal whose records are all scored under the current revision, **When** `refresh_quality` runs again, **Then** nothing changes and it reports no record refreshed at any level.
3. **Given** a record whose inputs were changed by a queryset `update` or `bulk_create` while its revision is current, **When** `refresh_quality` runs without `--all`, **Then** it is left alone. **When** it runs with `--all`, **Then** it is recalculated.
4. **Given** records whose inputs have not changed, **When** `refresh_quality --all` recalculates them, **Then** the scores it stores are identical to the ones already stored.
5. **Given** any run, **When** it ends, **Then** it reports how many gradients, conductivities, children and parents it refreshed.

### US-6 — A developer writes many heat flow records and each score is recalculated once — **delivered**

Delivered before this spec was written; described from the code in https://github.com/ihfc-iugg/ghfdb-portal/pull/367

A form, an import or a script that writes a record through several saves, or deletes many records at once, recalculates each affected score once.

**Acceptance scenarios**

1. **Given** writes made inside `Recalculation.deferred()`, **When** the block ends, **Then** nothing was recalculated inside it and each affected record is recalculated once after it.
2. **Given** a deferred block that fails, **When** it exits, **Then** nothing it collected is recalculated and recalculation is switched back on. **Given** a block opened inside another, **Then** it joins the outer one.
3. **Given** a child import, **When** it runs, **Then** each record it writes is recalculated once, at the end and inside the import's own transaction, so a check or a dry run stores no scores and a failed import leaves recalculation switched on.
4. **Given** a delete, including one that cascades through a whole dataset, **When** the transaction commits, **Then** what it touched is recalculated once, only for records that still exist, and no parent is left stale.
5. **Given** a transaction rolled back after a delete, **When** the next one deletes, **Then** its recalculation is still scheduled.
6. **Given** two threads, **When** one commits, **Then** it recalculates only what it collected.
7. **Given** a score recalculated, **When** it is written, **Then** no save signal is sent, so no receiver runs again. **Given** a fixture load, **Then** nothing is scored and the records are left for `refresh_quality`.
8. **Given** many records recalculated together, **When** they are read, **Then** the database is read as often as for one.

## Behaviour

### Which scheme

The portal follows the Heat Flow Quality Analysis Toolbox (hfqa_tool) V0.2, Dergunova et al. (2026), doi:10.5880/fidgeo.2026.032, the version Neumann et al. (2026, ESSD 18:4639–4668, section 4.1) name as the one that scored the 2024 GHFDB release. Fuchs et al. (2023), Tectonophysics 863:229976, stays the conceptual reference. Where the two differ, the toolbox's code decides, and it is the reference the portal is checked against: the expected values of the conformance cases are the toolbox's own output, case by case. The revision every stored score records is `hfqa_tool 0.2` (`SCHEME_REVISION`). `docs/guides/quality-scores.md` documents the scheme for a data user, including the choices the portal takes where the sources disagree, and how the portal's uncorrected and corrected sub-scores relate to the toolbox's own. The portal holds one implementation of the scheme, in `project/heat_flow/quality.py`.

### Which rules apply

A measurement is scored by the rules its own site's exploration method selects. Probing onshore, probing offshore and probing clustering select the probe-sensing rules. Drilling, drilling clustering, mining, tunnelling and indirect select the borehole and mine rules. Other, unspecified and an empty method select none, and the score is not determined. Each of a child's two measurements is scored by the rules of its own site. Whether a child has probe metadata plays no part.

### Evaluating a criterion

Every T-score and TC-score starts at 1.0 and adds a penalty per criterion, rounded to three places, so it lies between 0.1 and 1.2.

- An empty input takes the criterion's largest penalty and the missing-information mark.
- An input explicitly recorded as unspecified is a value: it takes the largest penalty and no mark.
- A value that fits none of a criterion's classes takes the largest penalty without the mark, except in two cases the scheme names: a borehole conductivity's location, and a borehole gradient whose temperature methods fit none of its case's groups. Both carry the mark.
- A vocabulary field holding several values scores every one and takes the poorest.
- A criterion made of cases (saturation, source, pT conditions) first checks every field any of its cases names, and any empty one takes the largest penalty with the mark.

### Probe-sensing rules

- **T-score.** Penetration: above 10 m +0.1, above 3 m 0, above 1 m −0.1, otherwise −0.2. Temperature recordings: above 5 +0.1, 3 or more 0, exactly 2 −0.1, fewer −0.2. Water depth, the negative of the site's elevation: deeper than 2500 m 0, deeper than 1500 m −0.1, otherwise −0.2; an elevation at or above sea level counts as empty. Tilt: above 30° −0.2, above 10° −0.1, otherwise 0. Penetration and tilt are read from the interval's probe metadata; with none, they are empty.
- **TC-score.** Location: actual 0, other −0.1, literature −0.2, unmatched −0.2 without the mark. Saturation, read with the method, the source and the location: a pulse probe with an in-situ probe source and saturated in-situ +0.1; recovered or saturated measured with a pulse probe and in-situ probe source, or with a laboratory method, 0; a laboratory method and saturated calculated −0.1; a laboratory method and dry, unspecified or other −0.2; lithology or a well-log method with a literature location −0.1; water content, mineral composition, chlorine content or an unspecified method −0.2; anything else −0.2. Number of measurements, not scored for a literature location: more than 3 0, 2 or 3 −0.1, fewer −0.2. pT conditions: actual in-situ with a pulse probe +0.1; replicated or corrected pT 0; replicated or corrected p or T −0.1; ambient or unspecified −0.2; anything else −0.2. A probe conductivity reads nothing from any child.

### Borehole and mine rules

- **T-score.** One case applies. When the top methods include surface temperature, the bottom methods alone decide: corrected BHT, equilibrium or corrected RTD, either ODTT method, corrected HT-FT, EGRT or GRT −0.3; BHT, perturbed HT-FT or perturbed RTD −0.5; CPD, xenolith, GTM, BSR, unspecified or other −0.6. When there are more than three recordings and every method at top and bottom is an equilibrium or corrected log or DTS, or a perturbed log, it is a continuous log: a perturbed log −0.1, otherwise +0.1. Otherwise it is multiple single points: equilibrium or corrected log, corrected BHT, equilibrium or corrected HT-FT, equilibrium or corrected RTD, either ODTT method, EGRT, GRT or corrected DTS −0.1; perturbed log or DTS, BHT, perturbed HT-FT, perturbed RTD or thermal blanket −0.3; CPD, xenolith, GTM, BSR, unspecified or other −0.5. Within a case the poorest matching group wins, and methods that fit none of its groups, empty methods included, take its largest penalty with the mark. The toolbox's misspelled HT-FT tokens are read as the vocabulary's HT-FT methods.
- **TC-score.** When the conductivity's interval reports neither a top nor a bottom depth, the TC-score is 0.1 with the mark and nothing else is scored. Otherwise: location as on the probe route, but an unmatched location carries the mark; source: in-situ probe or core-log integration +0.1, core samples 0, cutting samples, outcrop samples or well-log interpretation −0.1, mineral computation, assumed from literature, unspecified or other −0.2; number of measurements, not scored for a literature location: more than 15 0, otherwise −0.1; saturation: saturated measured or saturated in-situ 0, saturated calculated or recovered −0.1, dry measured, unspecified or other −0.2; pT conditions on their own terms: actual in-situ, replicated or corrected pT 0, replicated or corrected p or T −0.1, ambient or unspecified −0.2.

### The child's scores

A child's corrected T-score and TC-score are its measurements' own scores with three rules applied that read the child's corrections:

- **Tilt.** A temperature correction recorded as tilt corrected waives a probe gradient's tilt criterion: no penalty and no mark, even when the tilt is empty.
- **Bottom water.** A surface and bottom-water correction recorded as present and corrected waives a probe gradient's water depth criterion in the same way.
- **In-situ agreement.** A borehole conductivity's pT conditions score only when the child's in-situ correction agrees with them: in-situ, replicated or corrected pT with "considered – pT" 0; replicated or corrected p or T with "considered – p" or "considered – T" −0.1; ambient or unspecified with "not considered" or a correction recorded with no status −0.2; anything else −0.2. A child with no in-situ correction recorded takes −0.2 with the mark. An import writes all nine corrections, so an imported child always has one.

"Corrected" means with the child's corrections taken into account, not improved: the first two rules can only raise a score, the third can only lower it. A mark on an uncorrected score survives only if the information is still missing once the child's corrections are applied.

The U-score grades the coefficient of variation, |uncertainty| / |value| × 100 rounded to six places: below 5 is U1, up to and including 15 U2, up to and including 25 U3, above U4, and `Ux` when the value or the uncertainty is empty or zero. The M-score classes the product of the corrected T-score and TC-score, rounded to three places: M1 from 0.75, M2 from 0.50, M3 from 0.25, M4 below, a product on a boundary taking the better class, an `x` suffix when either corrected score is marked, and `Mx` when either cannot be calculated. The seven perturbation flags, in the order `S E T P V C R`, come from the child's sedimentation, erosion, topographic, paleoclimatic, surface and climatic, convection and heat refraction corrections: the upper-case letter for present and corrected, lower case for present and not corrected, `X` for present and not significant, `x` for not recognised, and `-` for anything else, a correction never recorded or recorded with no status included. The in-situ and temperature corrections write no flag. The quality code joins the three with full stops, for example `U2.M3x.-e-PX--`: at most fourteen characters.

### What a parent inherits

A parent rests on its only child, whether or not the child is marked relevant; with several children, on those marked relevant; with several and none marked relevant, or none at all, on nothing (`ParentHeatFlow.quality_basis()`). It inherits from the stored scores of those children and never recalculates one: U ranks U1 to U4 then `Ux` as poorest, M ranks M1 to M4, then M1x to M4x, then `Mx`, in the order of the choice lists, and the flags are the last seven characters of the poorest child's code, the poorest U-score first, the poorest M-score deciding a tie and the first child by primary key a full tie. A child with no code yet contributes `-------`. A parent's value and the choice of which children are relevant stay manual; saving a parent does not recalculate it.

### What is stored

- A thermal gradient and an interval conductivity store `score` (empty for not determined), `score_missing` and `quality_scheme`. `score` is indexed on both.
- A child stores `U_score`, `T_score` and `TC_score` (its corrected scores), `T_score_missing`, `TC_score_missing`, `M_score`, `quality` and `quality_scheme`. `U_score`, `M_score`, `T_score` and `TC_score` are indexed.
- A parent stores `U_score`, `M_score`, `quality` and `quality_scheme`. `U_score` and `M_score` are indexed.
- The perturbation flags are not stored apart: they are the last seven characters of `quality`.
- None of these fields can be edited. No form, import column or registry field list offers them, and only the refresh methods write them, each with a queryset `update` that sends no save signal. A record not scored yet has an empty `quality_scheme`.

### Keeping scores current

Signal receivers, connected in `HeatFlowSchemaConfig.ready()`, recalculate the scores that read an input when it is written:

| What is written | What is recalculated |
|---|---|
| A gradient or a conductivity saved, or a vocabulary value it scores added, removed or cleared | its own score, the children that use it, and their parents |
| An interval saved | the gradients and conductivities on it, and onward |
| Probe metadata saved or deleted | the gradients on its interval, and onward |
| A site saved | every gradient and conductivity on its intervals, and onward |
| A child saved | the child, its parent, and the parent it left if it moved |
| A correction saved or deleted | its child and that child's parent |
| A child deleted | the parent it belonged to |

A refresh runs from the bottom up: measurements, then the children that use them, then those children's parents. A change made from a vocabulary concept's own side names no measurement and is ignored. A delete is collected and recalculated once when its transaction commits, for the records that still exist. Requests made inside `Recalculation.deferred()` are collected and recalculated once when the block ends; the child import (FS-009), the editing forms (FS-004) and `seed_demo_data` (FS-011) write inside it. What is collected is held per thread. A queryset `update`, a `bulk_create`, a fixture load or a change made in the database directly sends no signal and leaves the scores as they were: `refresh_quality --all` is the repair. Receivers are used, rather than calls from `save()`, because a vocabulary value added to a many-to-many field and a record removed by a cascade call no method on the record.

### `refresh_quality`

`python manage.py refresh_quality` lists the records of each level whose `quality_scheme` is not the current revision, or every record with `--all`, and recalculates them in chunks of 500 (`Command.CHUNK_SIZE`), with what a refresh reads fetched alongside, gradients and conductivities first, then children, then parents. It prints how many of each it refreshed. When everything is current it is a count and nothing else. The same command adopts a later scheme revision: change `SCHEME_REVISION`, deploy, and every record is recalculated. It cannot recover an input that was never stored: importing the file again is the repair for that. The portal's start steps run it after migrating (FS-013).

### Supplied quality codes

A quality code is derived, not observed, so the portal never stores one it did not calculate, never stores one beside its own, and never falls back to one when its own cannot be calculated. The upload template carries no quality column, and a file carrying one is refused (FS-009). Pages, the API, the published structure and the export read the stored scores and never calculate one.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **The portal calculates every score, and its value is authoritative** (ADR 0004). A supplied code cannot be recomputed or explained from the record it sits on, and goes stale silently.
- **The toolbox V0.2, not the 2023 paper, is the definition**, because it scored the release data users already hold, and its code is the oracle where its own tests or documents disagree with it. The paper's worked examples are used only where they agree.
- **Uncorrected scores on the measurement, corrected scores on the child.** A gradient or conductivity used by several children carries one score; moving the three corrections onto the measurement was rejected because it changes a settled model, the published structure keeps them as child columns, and the bottom-water correction is also a flag.
- **The corrected scores are stored, not calculated on read**, so a query on them returns the right children.
- **The missing-information mark means an empty input**, never an input recorded as unspecified, which takes the same penalty unmarked. A borehole child with no in-situ correction takes the agreement penalty with the mark, as the toolbox does (still asked on #259).
- **The code is written `U1.M2.SxxxCxR`**, heat refraction is `R` and the flags follow the paper's figure order; a product on a class boundary takes the better class; several values in one field take the poorest.
- **A parent with one child inherits it whether or not it is marked relevant**; several children and none relevant is not determined.
- **Scores are recalculated when their inputs are written, by signal receivers** (ADR 0022), not on a schedule and not on read: there is no window in which a stored score is known to be stale. Deletes wait for the commit and imports recalculate once at the end.
- **Existing records are scored by a command keyed on the stored revision, not by a data migration**, which would see historical models without the scoring code. The same command adopts a later revision.

## Out of scope

- The quality card on a child's, a gradient's, a conductivity's and a parent's page, and which children a parent's page says its quality rests on: FS-003.
- The heat flow records themselves, their corrections and the statuses each correction type accepts, a parent's value and the choice of relevant children: FS-001. What every measurement carries, its value and uncertainty included: FairDM FS-014 ([specs/014-measurements](https://github.com/FAIR-DM/fairdm/tree/main/specs/014-measurements)).
- Editing a record through its forms: FS-004. Importing an upload template, and refusing a file that carries a quality code: FS-009.
- The scores through the API: FS-005. The quality columns of the published structure and the export: FS-006, and through the API: FS-007. The quality badge in the GHFDB parent table and its U-score and M-score filters: FS-008. Which filters the heat flow lists offer: FS-001.
- Running `refresh_quality` on every start, and the production image: FS-013. Demo datasets scored by the portal: FS-011.
- A breakdown of every criterion's penalty. Only the effect of a child's corrections is kept apart.
- Which children a public parent rests on while an upload that wrote one is waiting for approval (#262).
- Adopting a later revision of the scheme, which is a feature of its own, and moving recalculation to a background task queue.

## Code

- `project/heat_flow/quality.py` (`SCHEME_REVISION`, `UNCORRECTED`, `LOCATION_PENALTIES`, `LAB_METHODS`, `UScoreOptions`, `MScoreOptions`, `SubScore`, `Reading`, `Criterion`, `ProbeRules`, `BoreholeRules`, `QualityScheme`, `ROUTES`, `route`), `project/heat_flow/utils.py`
- `project/heat_flow/models/child.py` (`HeatFlow.refresh_quality` and the fields `U_score`, `T_score`, `T_score_missing`, `TC_score`, `TC_score_missing`, `M_score`, `quality`, `quality_scheme`; `ScoredMeasurement.refresh_score`; `ThermalGradient` and `IntervalConductivity` `score`, `score_missing`, `quality_scheme`, `score_with`, `SCORED_CONCEPT_FIELDS`), `project/heat_flow/models/parent.py` (`ParentHeatFlow.quality_basis`, `ParentHeatFlow.refresh_quality`, `U_score`, `M_score`, `quality`, `quality_scheme`)
- `project/heat_flow/signals.py` (`Recalculation` with `request`, `measurement`, `measurements_on`, `deferred`, `flush`, `levels`; `Pending`, `OnCommit`; `refresh_measurement_on_save`, `refresh_measurement_on_concepts`, `refresh_measurements_on_interval_save`, `refresh_measurements_on_probe_save`, `refresh_measurements_on_probe_delete`, `refresh_measurements_on_site_save`, `remember_parent_before_save`, `refresh_child_on_save`, `refresh_parent_on_child_delete`, `refresh_child_on_correction_save`, `refresh_child_on_correction_delete`), `project/heat_flow/apps.py` (`HeatFlowSchemaConfig.ready`)
- `project/heat_flow/management/commands/refresh_quality.py` (`Command`, `Command.refresh`, `Command.CHUNK_SIZE`, `--all`)
- `project/ghfdb/resources/child.py` (`GHFDBChildImportResource.import_data`, `before_import`, `after_import`, `_parse_correction_status`)
- Docs: `docs/guides/quality-scores.md`, `docs/ghfdb_fields.md`, `CONTEXT.md` (Quality), and `docs/adr/0004-quality-scores-are-computed-by-the-portal.md`, `0022-stored-quality-scores-are-recalculated-when-their-inputs-are-written.md`, `0027-an-unspecified-correction-is-stored-with-no-status.md`
