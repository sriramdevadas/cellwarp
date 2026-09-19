# Gate 3 — research gate: two clocks, a biological ranking, and the replication

Branch `redteam-gate3` from `redteam-gate2`. Same ground rules; pre-register
R1–R5 in `analysis/redteam/gate3/PLAN.md` and commit before running. Goals
for this gate, in the adviser's words: find out whether there is a
significant paper here (a result about biology, not about our method), and
whether a tool would be the thing that produces it. Every test has a fixed
rule; R4 and R5 are the two that decide.

## Step 0 — feasibility (STOP POINT)

Report, without downloading expression matrices:

- **Hahn et al. 2023 retina** (17 vertebrates). Which species have public
  per-cell counts with the paper's cross-species class/type labels and donor
  or sample IDs; which are mammals with ≥ 3 donors or samples; one-to-one
  ortholog counts for each mammalian pair (Ensembl 115); the set of types
  present at ≥ 100 cells per half in every mammal retained; and TimeTree
  divergence times for every retained pair. The series is worth running only
  if it gives ≥ 4 distinct divergence times and ≥ 20 shared types.
- **Fallbacks**, reported the same way: Bakken et al. 2021 M1 (human,
  marmoset, mouse); Krienen et al. 2020 striatal interneurons (human,
  macaque, marmoset, ferret, pig, mouse).
- Download sizes for whichever series qualifies. Then stop.

## R1 — G4 replication (pre-registered rule identical to G4 + A3)

On the qualifying dataset, one fixed type set present in every retained
species, log1p CP10K (primary) and log2(CPM+1) (sensitivity), primary floors
as A2 (stratified cell-level halves; donor halves where ≥ 4 donors), 10,000
permutations per pair.

**Rule (fixed).** Spearman ρ(floored excess, divergence time) ≥ 0.8 **and**
every pair at each depth level lies below every pair at the next deeper
level with ≥ 2 pairs → "replicated". ρ ≥ 0.8 with overlap → "partial".
< 0.5 → "not replicated". Report the raw obs/null series and the log2 series
alongside, and whether their orderings agree with the primary.

The paper's third claim is written as follows, depending on the verdict:
replicated → "configuration divergence scales with divergence time in two
independent multi-species designs"; partial → "…in cortex, with partial
support in [tissue]"; not replicated → the claim is reported as a
single-dataset observation in the Results and not in the Abstract.

## R2 — the HMBA human-arm offset (descriptive; no rule)

In HMBA, every pair containing human sits ~0.08 above macaque–marmoset.
Report: per-species primary floors; the human-vs-NHP and NHP-vs-NHP
obs/null in both transforms; per-type distinctiveness (specificity norm)
and detection rate by species; and the fraction of each type's human–macaque
displacement that is shared with human–marmoset (cosine between the two
displacement vectors, per type). A human-specific technical offset predicts
high cosines and a uniform shift; a biological human acceleration predicts
type-specific structure. Report which pattern the data show, in one
paragraph, for the paper's Discussion.

## R3 — transform policy (recorded, not tested)

Adopt log1p CP10K as the primary space for every statistic in the paper.
Every number quoted from the basal-ganglia deposit is recomputed in that
space; the deposit's log2 values are given as sensitivity with the transform
named. Add a one-line note in Methods that the configuration statistic is
transform-dependent (0.36 vs 0.23 on the same 55 types) and that
comparisons are made within one transform only.

## R4 — two clocks, or one? (decides whether the configuration result is a headline)

On Jorstad (39 types, 10 pairs, log1p CP10K, 11,292 genes) and on the R1
dataset if it qualifies. Per pair, compute three clocks:

- **Per-type clock (A):** median across types of `spearman_dist` between the
  two species' centroids (report `pearson_dist` and Euclidean alongside).
- **Configuration clock (B):** the floored excess from G4/R1.
- **Component clocks:** from the G6 decomposition applied to every pair,
  the median in-span ‖d_i‖² (components a + b) and the median out-of-span
  ‖d_i‖² (component c).

Report each against divergence time (Spearman across pairs), ρ(A, B) across
pairs, the ratio B/A per pair with its trend against time and its range
within the 28.8 and 42.9 Ma levels, and the in-span/out-of-span ratio
against time.

**Rule (fixed).**
- ρ(A, B) ≥ 0.9 across pairs and no trend in B/A with time (|ρ| < 0.5) →
  **"one clock"**: the configuration statistic is redundant with per-type
  divergence, and the clock result is confirmatory. It is reported in the
  Results and does not lead the paper.
- ρ(A, B) < 0.8, or a trend in B/A with |ρ| ≥ 0.8, or an in-span/out-of-span
  ratio that trends with time at |ρ| ≥ 0.8, **replicated in direction on the
  R1 dataset** → **"two clocks"**: the relational geometry of the cell-type
  map evolves on a schedule distinguishable from per-type displacement. This
  is a headline candidate.
- Anything else, or no second dataset → **"indeterminate"**; the clock result
  stays confirmatory.

## R5 — is the per-type divergence-rate ordering biological? (decides the paper)

The programme validated an instrument. R5 uses it. Per-type divergence rate
= the within-pair percentile rank of the distinctiveness-adjusted metric
(V3's adjustment), averaged over the pairs in a dataset. **Primary metric
`pearson_dist`** (the most reproducible beyond distinctiveness, 0.75 with no
shared arm); **secondary `spearman_dist`** (the most valid). A type counts as
fast- or slow-diverging only where the two metrics agree (both in the top or
both in the bottom third); report the metrics separately too.

**R5a — within tissue, across lineages.** Jorstad (all 10 pairs), HMBA (3
pairs), R1 dataset (its pairs). Report the concordance of the per-type rate
across pairs sharing no arm (already partly in C3), and the fast/slow sets.

**R5b — across tissues, at the class level.** Build a class mapping shared
by MTG, basal ganglia and the R1 tissue (expect 6–12 classes: astrocyte,
oligodendrocyte, OPC, microglia, endothelial/vascular, plus the broadest
neuronal classes that exist in all). Commit the mapping before computing
anything. Aggregate types to classes (mean rate). Report Spearman ρ of the
class-level rate ordering between each pair of tissues, and, as the one
pre-specified contrast, non-neuronal vs neuronal rate (the claim Jorstad et
al. make for human-specific change) in each tissue.

**R5c — what predicts the rate?** Predictors, computed **within one species
(human)** so they are not divergence measures themselves, except (v):
(i) class (neuronal / non-neuronal); (ii) specificity norm; (iii) expression
breadth (genes detected in the centroid at ≥ 1 CP10K); (iv) abundance
(fraction of nuclei); (v) identity-TF conservation, split-gene: the
cross-species correlation of the type's specificity vector restricted to
transcription factors (Lambert et al. 2018 list; commit the list), with the
outcome rate recomputed on non-TF genes only so the two share no gene.
Report Spearman ρ of each predictor with the rate in every dataset, and a
rank-based regression of rate on all five with class as a covariate.

**Rule (fixed).**
- R5a: `pearson_dist` no-shared-arm concordance ≥ 0.7 in Jorstad and in the
  R1 dataset → "the per-type rate ordering is reproducible across lineages";
  < 0.5 → "not reproducible"; between → "partial".
- R5b: class-level ordering ρ ≥ 0.7 between every tissue pair → "the rate
  ordering is conserved across tissues"; the non-neuronal-vs-neuronal
  contrast in the same direction in every tissue (permutation p < 0.05 in
  each) → "the glia-faster pattern is general".
- R5c: a predictor with |ρ| ≥ 0.5, the same sign in every dataset, and
  surviving class as a covariate → "predictor identified"; otherwise "no
  predictor".
- **Paper decision (fixed now):** R5a reproducible **and** (R5b conserved
  **or** R5c predictor identified) → the second paper is written, led by the
  biology, with R4's verdict deciding whether the clock is a second headline
  or a supporting result. Otherwise the material stays as the reproducibility
  record and the first paper's revision.
- **Tool decision reopens only** if the paper is written: the pipeline that
  produces the rate estimate (adjusted `pearson_dist` with the benchmark's
  validity checks and the concordance report) becomes the candidate, and the
  earlier release bar applies to it.

## Deliverables and stop points

1. After Step 0: FEASIBILITY.md and PLAN.md committed (`redteam:
   pre-specified Gate 3 plan`); **stop and report**, with the R5b class
   mapping and the TF list committed in the same commit.
2. After R1–R5: `RESULTS_gate3.md` with each test against its rule, R2's
   paragraph, R3's recomputed table, the paper decision in the rule's own
   words, and the "What this means" section for both the first paper's
   revision and the second paper's claims. Per-type vectors retained.

## Do not

- Do not name a type as fast- or slow-diverging outside the two-metric
  agreement rule.
- Do not choose the class mapping or the TF list after seeing any rate.
- Do not scaffold a package.

---

## Step 0 amendments

Appended after the Step 0 report (commit `fc3c129`), before any R1–R7 statistic was computed and before
any classifier was trained. Everything above this heading is the plan as pre-registered, unedited. The
four blocks below are verbatim:

1. The adviser's Step 0 decisions (`PROMPT_gate3_step0_decisions.md`, sha256 `b38466d6…84a34`). They
   define R1-T and carry the two notes for R5c and R5b.
2. The R1-T marker-list amendment, as quoted in the R6/R7 rulings.
3. The R6/R7 addendum (`PROMPT_gate3_addendum_R6_R7.md`, sha256 `fd815e00…713a0`).
4. The adviser's rulings on it (`PROMPT_gate3_R6R7_rulings.md`, sha256 `ffa70f5d…deb33`), which amend
   the addendum.

How each ruling is applied, and every operational choice, is in `IMPLEMENTATION_NOTES.md`.

### Block 1: Step 0 decisions (verbatim)

# Gate 3 — Step 0 decisions (adviser)

Record in `IMPLEMENTATION_NOTES.md`; append the R1-T procedure and the two
notes below to `PLAN.md` under "Step 0 amendments"; commit
(`redteam: Gate 3 Step 0 amendments`) before any classifier is trained or any
test runs. The Step 0 bar for R1 (≥ 4 distinct divergence times, ≥ 20 shared
types at ≥ 100 cells per stratified half in every retained species) is
**unchanged**.

## Rulings on the four options

- **(c) Lower the bar: no.**
- **(d) Label transfer: yes**, as procedure R1-T below. The shortage is
  labels, not cells; within-species propagation of the authors' own
  orthotype labels is a validatable task and does not touch the
  cross-species correspondence, which stays the paper's.
- **(b) Request the full annotations: yes, in parallel.** If they arrive
  before R1 runs, they replace the transferred labels and Step 0 is
  recounted on them; the R1-T validation is still reported for the record.
- **(a) Run without R1: yes for everything R1 doesn't touch**, starting now:
  R2, R3, R4 on Jorstad, R5a/b/c on Jorstad and HMBA.

## Approvals

- R4, R5 (rate, R5a, R5b, R5c), R2, R3 definitions: **approved as proposed**.
- TimeTree: **median (`precomputed_age`)**, as in Gate 2.
- Note for R5c: predictor (v) is a cross-species quantity on a gene set
  disjoint from the outcome (TF conservation predicting non-TF divergence).
  Report it under that description; (i)–(iv) are the within-species
  predictors.
- Note for R5b: with one tissue pair and seven classes, report the
  permutation p beside ρ; the rule stands.
- Downloads approved: GEO GSE237215 subseries for the 12 Ensembl mammals
  (≈ 1.8 GB), plus the mouse and macaque originals. **No portal accounts.**
  If the user supplies SCP3480 metadata (amacrine orthotypes), use it;
  otherwise BC + RGC orthotypes from the Source Data.

## R1-T — within-species label transfer for the retina series (pre-registered)

Fixed before any classifier is trained. Every threshold below is a rule,
not a default.

1. **Species and gene space.** The 12 Ensembl 115 mammals (all but
   *Rhabdomys*). Gene space: the 7,219 human genes one-to-one in every other
   species with pairwise agreement. For species aligned to superseded or
   non-Ensembl assemblies, bridge by gene symbol → Ensembl 115 gene → human
   one-to-one; a species is retained only if ≥ 85% of the 7,219 space is
   recovered. Report the recovery per species.
2. **Training labels.** The paper's Source Data BC (14) and RGC (21)
   orthotypes joined to GEO by cell name; SCP3480 AC (42) orthotypes only if
   the user provides the metadata. Report per species the labelled cells
   found in GEO, per orthotype.
3. **Class gate.** Commit a marker list before use (photoreceptor, bipolar,
   amacrine, horizontal, RGC, Müller glia, other). Assign every GEO cell of
   a species to a class by marker score. **Gate check:** ≥ 0.95 of that
   species' labelled BC cells must gate as bipolar, and ≥ 0.95 of labelled
   RGC cells as RGC (and AC likewise if present); a species failing the check
   is dropped from R1-T and reported.
4. **Within-class classifier.** Per species and class: log1p CP10K on the
   7,219 genes (plus that species' own HVGs is allowed, but record it), PCA
   to 50, multinomial logistic regression, 5-fold CV on the labelled cells.
   **Admission:** an orthotype is admitted in a species only if its held-out
   F1 ≥ 0.90 and it has ≥ 30 training cells. Predict all gated cells of the
   species; keep predictions with probability ≥ 0.80 and report the fraction
   kept per orthotype.
5. **Recount Step 0** on the transferred labels with the unchanged bar.
   **Species-set selection rule:** among subsets with ≥ 4 distinct times and
   ≥ 20 shared types, take the one with the most species, tie broken by more
   distinct times; **it must contain at least two primates**, or R1 is
   "not run: no qualifying series with primates" and the pre-registered
   consequences stand. Report the full count table regardless.
6. **Validation report (no rule change).** For each admitted orthotype and
   species: Pearson r between the centroid of labelled-only cells and of all
   transferred cells (expect ≥ 0.98; report any below 0.95). R1's ρ is also
   reported at a 0.95 probability threshold as sensitivity.
7. **Then R1 runs as pre-registered** (G4 procedure, A2 floors, A3 second
   condition, both transforms), and R4/R5a use the same set.

Caveat to carry into any paper: orthotype correspondence is the authors';
label propagation within species is ours, validated as above.

## Run order

Commit amendments → R2, R3, R4 (Jorstad), R5 (Jorstad, HMBA) → send the
author request → R1-T steps 1–6 → **stop and report the recount** → R1, then
R4/R5a on the retina set → `RESULTS_gate3.md` with the paper decision in
the rule's own words.

### Block 2: R1-T marker-list amendment (verbatim, from the R6/R7 rulings)

"R1-T step 3 marker list: the class markers used in `shekharlab/RetinaEvolution/Species_Scripts/
*_Seurat.Rmd`, extracted verbatim and committed with the notebook paths"

### Block 3: R6/R7 addendum (verbatim)

# Gate 3 addendum — R6 and R7 (pre-register with the Step 0 amendments)

Both run on Jorstad centroids already on the machine (39 types, 10x nuclei,
log1p CP10K, 11,292 genes), and on the retina set if R1-T qualifies one.
Append to `PLAN.md` under "Step 0 amendments" and commit before running.
Metric conventions follow R5: primary `pearson_dist`, secondary
`spearman_dist`, each distinctiveness-adjusted within pair (C3's
`rank_resid`); a type is named only where the two metrics agree.

## R6 — lineage-specific acceleration per type, replicated across outgroups

The claim under test is the kind Jorstad et al. make: that specific cell
types have diverged more on the human lineage. The five-primate design
allows a per-type lineage estimate with an internal replication.

**Definition.** For outgroup O ∈ {rhesus, marmoset} and ape X ∈ {human,
chimp, gorilla}: acc_X,i(O) = D_i(X, O) − mean over the other two apes Y of
D_i(Y, O), where D is the adjusted per-type divergence. Human, chimp and
gorilla are near-equidistant from both outgroups (28.8 / 42.9 Ma), so
acc_X,i is a lineage-specific excess with no depth confound. Report also
the *centred* version, acc_X,i minus the mean of acc_X over types, which
removes any lineage-wide (technical or biological) offset.

**Statistics.**
1. Reproducibility across outgroups: Spearman ρ(acc_X(rhesus),
   acc_X(marmoset)) across the 39 types, per lineage, Fisher and
   type-bootstrap 95% CIs; the same for the centred version.
2. Lineage-wide offset: mean acc_X per lineage and outgroup, with a
   type-bootstrap CI, and the per-type detection-rate difference (R2's
   quantity) as a covariate; report ρ(acc_human, Δdetection).
3. Heterogeneity: variance of acc_X across types per lineage; is the human
   lineage more heterogeneous than chimp and gorilla (F-ratio, bootstrap CI)?
4. Named types: the top and bottom sixth by centred acc_human, averaged over
   the two outgroups, under two-metric agreement; alongside, the same for
   gorilla and chimp, so any human list is read against its controls.
   Compare qualitatively with Jorstad et al.'s reported human-specific
   types (no rule).

**Rule (fixed).**
- Centred acc_human reproduces across outgroups at ρ ≥ 0.6 with CI
  excluding 0, and is not explained by Δdetection (|ρ| < 0.4) →
  **"type-specific human acceleration is reproducible"**. If gorilla and
  chimp reproduce equally well with similar heterogeneity → the finding is
  **"lineage-specific accelerations are general across apes, not
  human-specific"**, which is reported as the headline instead.
- ρ between 0.4 and 0.6 → "partial; replication needed on a second tissue"
  (the retina set, if it qualifies, or HMBA's human–macaque vs
  human–marmoset as a weaker check).
- ρ < 0.4 → "lineage-specific acceleration per type is not resolvable at
  this n"; recorded, no biological claim.

## R7 — is the direction of a type's divergence reproducible across lineages?

Magnitude (R5, R6) is one thing; direction is another. If each type
diverges along a type-specific axis regardless of lineage or outgroup, cell
types evolve along preferred directions, which is a claim about
evolvability.

**Definition.** For each pair, the per-type displacement d_i after
per-species centring (G6) **and after subtracting the pair's mean
displacement across types**, so a species-wide offset cannot dominate.
Cosine similarity between d_i of one pair and d_i of another, in the full
gene space, and separately in-span and out-of-span (G6's decomposition).

**Comparisons.**
- Shared-arm (expected high; context): human–rhesus vs chimp–rhesus, etc.
- **No shared arm (the test):** human–rhesus vs chimp–marmoset;
  human–rhesus vs gorilla–marmoset; chimp–rhesus vs human–marmoset;
  chimp–rhesus vs gorilla–marmoset; gorilla–rhesus vs human–marmoset;
  gorilla–rhesus vs chimp–marmoset.
- **Null:** type-mismatched cosines (d_i of one pair vs d_j, j ≠ i, of the
  other), 1,000 draws per type, and a class-matched null (j drawn from i's
  class in the R5b mapping), which is the harder one.

**Rule (fixed).**
- In the no-shared-arm comparisons, the type-matched cosine exceeds the
  class-matched null's 95th percentile in ≥ 80% of types, in at least 4 of
  the 6 comparisons → **"divergence directions are type-specific and
  lineage-independent"**. Report whether this holds in-span, out-of-span,
  or both.
- Exceeds the type-mismatched null but not the class-matched null in most
  types → "directions are class-specific, not type-specific".
- Otherwise → "directions are not reproducible across lineages".
- Replication: the same on the retina set if it qualifies; on HMBA, only
  shared-arm comparisons exist and are reported as context.

## How R6 and R7 enter the paper decision

The R5 paper rule stands. In addition, if R6 returns "reproducible" (either
headline) or R7 returns "type-specific and lineage-independent", with the
result replicated in direction on a second dataset (retina, or HMBA where a
comparable comparison exists), the second paper is written with that
finding as the lead and the metric-validity work as its methods. Without a
second dataset, either result is "single-dataset" and the paper is not
written on it alone.

## Cost

Hours on existing centroids. Run immediately after R4/R5, before R1-T.

### Block 4: rulings on the R6/R7 questions (verbatim)

# Gate 3 — rulings on QUESTIONS_R6_R7.md (pre-register with the Step 0 amendments)

These amend the R6/R7 addendum. Append to `PLAN.md` under "Step 0
amendments" together with the Step 0 decisions (`PROMPT_gate3_step0_decisions.md`,
which defines R1-T) and the R1-T marker-list amendment ("R1-T step 3 marker
list: the class markers used in `shekharlab/RetinaEvolution/Species_Scripts/
*_Seurat.Rmd`, extracted verbatim and committed with the notebook paths").
One commit, before any R4–R7 statistic is computed.

## R6

**Q1 — accepted.** Adjusted D for statistics 1, 3, 4 and the rule.
Statistic 2 (lineage-wide offset) on unadjusted `pearson_dist` and
`spearman_dist` only, since the adjusted mean is identically zero.
ρ(acc, Δdetection) computed on **adjusted** acc (the rule's input) and
reported on unadjusted acc alongside.

**Q2 — accepted, strengthened.** The rule's input is the split-data
version: each ape's nuclei split by A2's stratified cell-level split;
acc_X(rhesus) from half 1 and acc_X(marmoset) from half 2, for all three apes
in every term of acc. Use **20 splits**; the rule reads the median ρ over
splits and requires the 5th percentile over splits to exceed 0 in place of
"CI excluding 0". Report the type-bootstrap CI for the median split, the
full-data ρ alongside (expected higher; the gap is the shared-noise
inflation), and donor halves as sensitivity where valid.

**Q2, heterogeneity (statistic 3) — amended.** Raw variances of acc over
types include noise that differs by ape (nuclei per type). The primary
heterogeneity statistic is the **cross-outgroup, cross-half covariance**
across types, cov(acc_X(rhesus, half 1), acc_X(marmoset, half 2)), which
estimates the true between-type variance of acc_X without the noise term.
F = cov_human / cov_chimp and cov_human / cov_gorilla, 2,000-resample type
bootstrap, seed 42; if a lineage's covariance is ≤ 0, its heterogeneity is
"not detectable" and no F is formed. Raw variances reported alongside. The
"general across apes" branch reads on the covariance-based F.

**Q3 — accepted.** Add the branch: ρ ≥ 0.6 (per Q2) with |ρ(acc_human,
Δdetection)| ≥ 0.4 → "reproducible but tracks detection; no biological
claim". As sensitivity only, report ρ after residualising acc on
Δdetection; it does not change the verdict in this gate.

**Q4 — accepted as proposed**, with the Q2 substitutions above.

## R7

**Q5 — option (a), with a reliability guard.** The test uses the five
branch-disjoint comparisons (human–chimp vs gorilla–rhesus; human–chimp vs
gorilla–marmoset; human–chimp, human–gorilla and chimp–gorilla vs
rhesus–marmoset), unsigned |cosine| against |cosine| nulls, "at least 4 of
the 5". The six shared-stem comparisons are reported as context with the
Brownian expectation printed next to each.

Guard, because the ape–ape displacements are short and noise-heavy: for
every displacement vector, compute its split-half reliability r = cosine
between the vector built from half 1 and from half 2 of the same nuclei
(A2 stratified split, 20 splits, median). Report, per comparison, the
median observed |cosine| and the disattenuated value |cosine| /
sqrt(r_1 · r_2). The rule reads the **observed** values; add a fourth
branch, read before the others: if the median reliability of either
displacement in a comparison is < 0.5, that comparison is "not
distinguishable from null at current reliability" and does not count
toward the 4 of 5. If fewer than 4 comparisons remain, R7's verdict is
"underpowered at current reliability", not "directions are not
reproducible". Report the reliability table in full.

**Q6 — accepted.** Astro_1, Micro-PVM_1, OPC_2 and Oligo_1 are scored
against the type-mismatched null only and reported separately; the 80% is
computed over the 35 types with a class-matched null.

**Q7 — accepted as proposed**, including the assertion that the extra mean
subtraction is the identity.

## Unchanged

The R5 paper rule and the R6/R7 clause in "How R6 and R7 enter the paper
decision" stand as written, with R6's rule now read on the split-data
median and R7's on the five branch-disjoint comparisons.
