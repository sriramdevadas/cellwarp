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
