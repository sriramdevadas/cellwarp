## Test 1a — type-set dependence of Procrustes residual rankings (deposited data)

Run `python analysis/redteam/gate1/gate1_typeset_dependence.py` from the repo
root (it uses `sys.path.insert(0, "src")`, so the cwd must be the root). It uses
only deposited files, so it must reproduce the adviser's run exactly (seed 42):

| quantity | expected |
|---|---|
| faithfulness distance / ρ vs deposited ranking | 61.153 / 1.000 |
| within-atlas ρ, Procrustes ~ translation-only / ~ corr-dist | 0.233 / 0.403 |
| subset-refit median ρ, Procrustes, k = 15 / 20 / 25 / 30 | 0.787 / 0.856 / 0.912 / 0.960 |
| subset-refit median ρ, corr-dist, k = 15 / 20 | 0.961 / 0.974 |
| exact replication sets (Sun / PanSci / CellHint), Procrustes | 0.879 / 0.882 / 0.814 |

If any number differs beyond the third decimal, stop and report the diff
before proceeding; it means an environment difference that will contaminate
everything downstream.

**Reading rule (fixed):** median Procrustes subset ρ ≥ 0.9 at k = 15–20 →
type-set dependence cannot account for cross-atlas ρ ≈ 0; ≤ 0.6 → a large
share of the instability may be internal to the method; in between →
inconclusive on its own, 1b decides. (The adviser's run landed in between.)

## Test 1b — is the instability Procrustes-specific? (gene space, local centroids)

Run `python analysis/redteam/gate1/gate1_genespace_concordance.py` from the
repo root. Before trusting output, verify and record in RESULTS.md:

1. Whether `centroids_mouse.csv` columns are ENSMUSG or ENSG. The script maps
   ENSMUSG → ENSG through `data/phase1/orthologs_human_mouse.csv` (1:1 only).
   Report the resulting shared gene count; it should be close to 16,959.
2. That the 35 row labels match `output/phase2/scaled_35types/residuals_ranked.csv`.
3. That the matched type counts are 15 (Sun 2023), 16 (PanSci), 15 (CellHint).

Then extend the script with a fourth pair if the pan-Census gene-space
centroids exist locally (look under `analysis/census_replication/` and the
scripts that produced it): that is the only comparison in the paper that
replaces **both** arms, so it is the most informative one. If they do not
exist, say so and do not regenerate them in this gate.

**Reading rule (fixed):**
- If the alignment-free gene-space metrics (`pearson_dist` and
  `pearson_dist_genestd` are primary; the others are sensitivity) give
  cross-atlas ρ whose 95% CI excludes zero on two or more of the three
  one-arm pairs, while the Procrustes values (deposited projected: +0.15,
  +0.19, −0.39; matched-n values from 1c) do not, the cross-atlas instability
  is substantially Procrustes-specific and the manuscript's negative claim
  must be narrowed to the Procrustes residual.
- If the alignment-free metrics are also near zero with CIs spanning zero, the
  instability is metric-general; the claim stands and is strengthened.
- Separately: report the within-atlas agreement between the field-standard
  expression-correlation ranking and the Procrustes ranking on the 35 primary
  types. If ρ < 0.5, "the divergence ranking" is metric-defined and the
  manuscript should say so explicitly.

## Test 1c — Procrustes baseline at matched n (deposited files only)

So that 1b is compared like-for-like, tabulate the paper's **matched-n
rerun** Procrustes concordances rather than the projected ones. These are in
the deposited `ranking_comparison.csv` files under
`output/validation/{sun2023_replication_expanded, pansci_replication,
cellhint_replication, t1a_replication}/`, `analysis/census_replication/`, and
`analysis/harmonized_replication/` (Level 0). For each: matched n, ρ, and the
CI if present. Do not recompute; read and tabulate. Put the table in RESULTS.md
directly under the 1b table.

## Test 1d — semi-parametric plant-and-recover on real cells

This is the red-team of the simulation. The toy model plants log-normal
per-type shifts in a 500-gene Gaussian world; here the noise is real.

**Data.** The Phase-1 QC'd Tabula Sapiens cells (the ≤ 2,000-cells-per-type
subsample used for the primary; 10x-only if that subset is what the primary
used, otherwise the primary's exact cell set), with donor IDs, for the 35
primary types.

**Design.**
1. Split donors into two halves A and B, stratified so every type keeps
   ≥ 100 cells in each half; drop and report any type that cannot.
2. Half A is the reference "species". Half B is the target: plant a known
   per-type divergence. Two plant models, run both:
   - **Random direction:** for type i, add δ_i = m_i · u_i to every cell of
     type i in B, where u_i is a random unit vector over genes (after log1p
     CP10K, applied at the cell level so centroiding sees it as real signal).
   - **Identity axis:** scale type i's own specificity vector
     (centroid_i − grand centroid, computed on A) by m_i and add it to B's
     cells of type i. Real divergence is structured; this model respects that.
3. m_i drawn log-normal with the same spread parameter the manuscript's
   simulation uses; scale the overall magnitude by bisection so that the
   pipeline's obs/null on the A-vs-B pair lands at 0.52 ± 0.02 (the observed
   primary value). Report the scale found.
4. Run the **exact** primary pipeline on A vs planted-B: centroids
   (log1p CP10K means, same cap), joint PCA with the same k rule, the repo's
   Procrustes, per-type residuals. Recovery = Spearman between the residual
   ranking and the planted m_i ranking.
5. Also compute recovery for the gene-space alignment-free metrics from 1b
   (`pearson_dist`, `pearson_dist_genestd`) on the same A/B centroids.
6. Replicates: 20 (donor split × plant draw). Report median and IQR.
7. Cells per type: repeat the whole thing at 100, 250, 500, 1,000, 2,000
   cells per type (subsample after the split). Same 20 replicates per level.
   Keep every replicate value in the JSON; the manuscript's Fig 4C could not
   be judged because replicates were not retained, and that must not recur.

**Reading rule (fixed):**
- Median recovery at 2,000 cells ≥ 0.80 → the toy ceiling of ≈ 0.45 is a
  property of the toy model, and the manuscript's "resolution limit" loses its
  simulation support; the annotation/composition explanation carries the
  weight instead.
- ≤ 0.55 → the ceiling replicates on real data.
- In between → report as partial; no verdict.
- If median recovery rises by > 0.10 from 100 to 2,000 cells, the "more cells
  do not help" claim needs revision regardless of the level reached.
- If the alignment-free metrics recover the planted ranking materially better
  than the Procrustes residual (difference in median > 0.15), that is a
  method-specific ceiling and must be reported as such.

Caveat to record, not to argue with: a planted shift is one model of
divergence; two plant models are run precisely so the conclusion does not
rest on one.

## Test 1e — rerun the deposited simulation properly

Using the manuscript's own simulation code (find it under `analysis/` and
`scripts/`; do not rewrite it), rerun the signal × cells grid with:
- every replicate value retained in the JSON (not only the mean),
- the calibrated signal 3.68 added as a grid row,
- 20 replicates per cell (the deposited grid used fewer; state how many).

Report, for signal 3.68 and for the deposited 3.0 and 5.0 rows: median
recovery and IQR at each cell count, and whether the largest decline across
cell counts exceeds the replicate IQR. This is the number the manuscript's
Fig 4C legend admits it could not provide.

**Reading rule (fixed):** if the decline with cells is smaller than the
replicate IQR at every signal level, the "plateau" is a flat line within noise
and should be described as such. If recovery at 3.68 differs from the
manuscript's stated 0.45 by more than the IQR, report the discrepancy.

## Test 1f — is there any type effect left once the atlas is accounted for? (deposited data)

Input: `analysis/cross_reference/master_ranking_table.csv` (deposited) and the
per-replication residual tables it was built from
(`output/validation/*/ranking_comparison.csv`, `analysis/census_replication/`,
`analysis/harmonized_replication/`). Use the matched-n rerun residual
magnitudes where they exist; fall back to ranks otherwise and say which.

Use only the human–mouse comparisons (primary, Sun 2023, PanSci, CellHint
Level-0 harmonized, pan-Census). Exclude macaque and mouse lemur: different
species pairs, different truth.

Within each atlas comparison, convert per-type divergence to a within-atlas
z-score (or rank / n) so atlases are on a common scale. Then, on the types
present in ≥ 3 comparisons (report the count; expect roughly 12–18):

1. **Between-atlas ICC of type.** Fit a crossed random-effects model
   `z ~ 1 + (1 | type) + (1 | atlas)` (statsmodels MixedLM or a simple
   ANOVA-based ICC(1); with one observation per type × atlas cell the
   interaction is absorbed into the residual, which is the intended
   quantity). Report ICC(type) = var(type) / (var(type) + var(resid)) with a
   95% bootstrap CI over types (2,000 resamples). Also report Kendall's W
   across atlases on the same types as a distribution-free cross-check.
2. **Leave-one-atlas-out consensus.** For each atlas j: consensus = mean z of
   the other atlases per type; report ρ(consensus, atlas j) alongside the
   best and median single-atlas ρ(atlas i, atlas j). A pooled consensus that
   predicts a held-out atlas better than any single atlas is evidence of
   poolable signal.
3. **Top-set overlap.** For k = top quartile within each atlas, count how many
   types are in the top set in ≥ 3 of the comparisons they appear in, and
   compare with the expectation under independent random top sets
   (permute within atlas, 10,000 draws). Report observed vs null mean and a
   permutation p.

**Reading rule (fixed):**
- ICC(type) CI includes 0 and the leave-one-out consensus does no better than
  the median single atlas → no type-level divergence signal survives the
  atlas in current data; the manuscript's negative claim should be stated in
  these terms (variance-component form), and a hierarchical "fix" has nothing
  to pool.
- ICC(type) CI excludes 0 (any magnitude) or consensus beats the best single
  atlas → there is poolable signal; report its size, and a consensus ranking
  with intervals (not a point order) becomes a legitimate Gate 3 deliverable.
- Top-set overlap above null with p < 0.05 while ICC ≈ 0 → the order is
  unstable but membership of the most-divergent set is not; report sets, not
  ranks.

Caveats to record: the comparisons share arms with the primary (not
independent), the design is unbalanced, and n is small; the CIs will be wide.
That is the point: the numbers should be reported with their width, not
argued past it.

Script: `analysis/redteam/gate1/test1f_atlas_variance.py`, its JSON, and a
table in RESULTS.md under the 1c table.

## V1 — the raw-correlation sign flip

From `gate1_genespace_concordance_results.json`, tabulate per pair (Sun 2023,
PanSci, CellHint): matched n, and ρ with both CIs for every metric. The −0.86 pair is PanSci.

For the PanSci pair only, test the protocol-composition explanation: compute
per type, in each arm, the fraction of the centroid's total expression mass in
(a) mitochondrially encoded genes, (b) ribosomal protein genes, (c) MALAT1 +
NEAT1 (nuclear-retained). Correlate the per-type `pearson_dist` divergence of
that pair with the arm difference in each fraction.

**Rule:** |ρ| > 0.6 with any fraction → the raw-correlation ranking for that
pair is a protocol-composition artifact, and raw expression correlation is
recorded as protocol-fragile; the gene-standardized variant is the only
alignment-free metric carried forward. Otherwise record "unexplained" and carry
both forward.

## V2 — is the arm replacement a real perturbation?

For each one-arm pair, quantify how different the replacement arm is from the
arm it replaced, so the 1b concordances can be read against it:

1. Per type: gene-standardized Pearson correlation between the original arm
   centroid and the replacement arm centroid (TMS-mouse_i vs Sun-mouse_i;
   TMS-mouse_i vs PanSci-mouse_i; TS-human_i vs CellHint-human_i). Report
   median and range.
2. Configuration level: the repo's Procrustes obs/null for original-arm vs
   replacement-arm (same species, two atlases) on the matched types, with the
   standard permutation null (10,000 permutations is enough here).
3. Sham replacement (ceiling): split TMS donors in half, treat one half as a
   "replacement" mouse arm, and compute cross-"atlas" concordance for
   `pearson_dist_genestd` and for the Procrustes residual exactly as 1b does.
   10 random splits, report median. This is the concordance each metric
   achieves when the arm difference is sampling noise only.

**Rule:** if the real-arm genestd concordance is within 0.10 of its sham
ceiling *and* the configuration-level obs/null in (2) shows the arms differ
substantially (obs/null > 0.3, i.e. the arms are no closer than a
cross-species pair in the manuscript's terms), the genestd reproducibility is
non-trivial. If the arms are near-identical (obs/null < 0.15 or median
per-type correlation > 0.98), 1b said little about atlas heterogeneity and is
recorded as such. Report the Procrustes numbers alongside without a rule; they
are context.

## V3 — does a reproducible ranking measure divergence or distinctiveness?

On the primary pair (35 types), compute for each type:
- cells per type in the human arm, in the mouse arm, and the minimum;
- specificity norm: ‖z-profile‖ of the type after per-gene standardization
  across the 35 same-species centroids (human and mouse separately);
- within-species nearest-neighbour distance (Euclidean, gene space; human and
  mouse separately);
- detection rate (fraction of genes with non-zero centroid) per arm.

Correlate each of these with each per-type divergence metric from 1b
(`pearson_dist`, `pearson_dist_genestd`, `pearson_dist_specificity`,
`euclidean`) and with the deposited Procrustes residual. Report the full
Spearman matrix, then partial correlations of each metric with genestd after
removing specificity norm and min cell count.

Then repeat the cross-atlas concordance of 1b for `pearson_dist_genestd`
after residualising it on specificity norm and cell count (rank-based linear
residual within each pair), so the concordance of the *adjusted* ranking is
known.

**Rule:** if `pearson_dist_genestd` has |ρ| > 0.6 with specificity norm or cell
count in the primary, and its cross-atlas concordance drops below 0.4 after
adjustment, its reproducibility reflects a stable type property and the
ranking cannot be read as evolutionary divergence without adjustment; record
"reproducible but confounded". If the adjusted concordance stays above 0.5,
record "reproducible and not explained by distinctiveness or cell count". Note
where the Procrustes residual sits in the same matrix.

## V4 — mechanics of the plant-and-recover

Using the retained 1d outputs, report:

1. The calibrated scale and the achieved obs/null per plant model per cell
   count. State whether calibration converged to 0.52 ± 0.02 in every case.
2. PCA retention: for the random-direction model, the fraction of each type's
   planted displacement norm retained after projection into the joint PCA
   space (median across types and replicates). For the identity-axis model,
   the same quantity.
3. The full recovery table: metric × plant model × cells per type, median and
   IQR, all 20 replicates in the JSON.
4. A no-plant control (m_i = 0 for all types), 20 replicates at 2,000 cells:
   recovery against a random ranking should be centred on zero; report the
   spread. Also report ρ between the unplanted A-vs-B residual ranking and the
   planted A-vs-B residual ranking (random-direction model, 2,000 cells): how
   much of the recovered ranking pre-existed the plant.
5. A third plant model, **direction change**: for type i, replace its
   specificity vector v_i (computed on A) with
   v_i' = ‖v_i‖ · normalise((1 − a_i)·v_i + a_i·r_i), where r_i is a random
   unit vector in the span of the 35 specificity vectors and a_i is monotone
   in m_i (a_i = m_i / max m, rescaled by bisection to the 0.52 target as in
   1d). Apply at the cell level as in 1d. 20 replicates, 2,000 cells only.
   Recovery for every metric.

**Rule (fixed):** no verdict on the manuscript from V4. It is recorded as a
table of which metrics recover which kind of planted divergence, with the PCA
retention and the no-plant control as the interpretive context. If the
random-direction PCA retention is below 0.10, the 1d random-direction result
is attributed primarily to the PCA step, not to Procrustes, and RESULTS.md's
1d verdict is annotated to say so.

## V5 — the missing 1f statistics

Report Kendall's W across atlases on the types used in 1f, and the top-set
overlap (observed count, null mean, permutation p). Report ICC with both
optimizers and with ranks in place of z-scores as input. State the verdict as
"ICC ≈ 0, upper bound X" rather than by whether a bound touches zero.

**Rule (fixed):** top-set overlap p < 0.05 with ICC ≈ 0 → order unstable,
membership of the most-divergent set not; record it. Otherwise nothing is
added to the 1f verdict.

## V6 — what is the within-atlas floor made of?

1d's unplanted A-vs-B obs/null is 0.39 and does not fall with cells
(0.372 at 100, 0.380 at all cells). Test whether it is tissue composition.

1. Keep the 1d donor partitions (20 splits, 12/12). For each, record per type
   the tissue composition (fraction of cells per tissue) in half A and half B,
   and the L1 distance between the two compositions. Report the median across
   types and splits.
2. **Tissue-stratified split.** For each of 20 seeds, split cells within each
   (type, tissue) stratum 50/50 at the cell level, ignoring donor, so each
   half has the same tissue mixture per type. Recompute the unplanted obs/null
   with the primary pipeline at the full level. Report median and range.
3. **Donor-stratified-by-tissue split**, the harder version: assign donors to
   halves so as to minimise the summed per-type composition L1 (greedy over
   200 random assignments, keep the best), keeping 12/12. Recompute obs/null.

**Rule (fixed):** if the tissue-stratified cell-level split (2) gives
obs/null ≤ 0.20 while the donor split stays ≈ 0.39, the floor is composition,
and the manuscript's obs/null must be reported against a composition-matched
floor rather than as an absolute. If (2) stays ≥ 0.30, the floor is not
composition and is recorded as unexplained (donor biology, protocol mix, or
high-dimensional PCA noise), with the PCA-k used in each run noted.
Also report, for context and without a rule, the excess statistic
(0.52 − floor) / (1 − floor) for each floor.

## V7 — "precise within an atlas", per metric, under a donor-half split

The manuscript's within-atlas precision (test–retest 0.994; donor-bootstrap
median CI three ranks) resamples donors with replacement. A half split is the
harsher test and the one that matches the cross-atlas comparisons in
structure.

For each of the 20 donor partitions: compute the human–mouse per-type
divergence with human half A vs the full deposited mouse 35-type centroids
(`output/phase2/scaled_35types/centroids_mouse_35.csv`), and again with human
half B, for: the Procrustes residual (primary pipeline, joint PCA re-fit each
time), `pearson_dist`, `pearson_dist_genestd`. Concordance = Spearman ρ
between the A-based and B-based rankings over the 35 types. Report median and
IQR per metric. Repeat once with the tissue-stratified split from V6(2).

**Rule (fixed):** Procrustes half-split concordance ≥ 0.90 → "precise within
an atlas" holds under donor-composition perturbation; < 0.75 → it holds only
under cell resampling and the manuscript's precision claim must be qualified
to say so. Report the alignment-free metrics alongside; if their half-split
concordance exceeds the Procrustes value by > 0.15, record that the precision
gap is method-specific too.

## V8 — matched-n reruns the manuscript should have reported

For Sun 2023 and PanSci (mouse arm replaced), re-fit the primary on the
matched types exactly as the deposited CellHint Level-0 rerun does: joint PCA
on the matched types only, same k rule, Procrustes, residuals; then Spearman
ρ against the replication's residuals, with the deposit's own Fisher CI
formula. Use the deposited replication residual tables as the other side; do
not touch them. pan-Census cannot be rerun here (no cache); say so.

**Rule (fixed):** no verdict; these replace the projected +0.15 and +0.19 in
the manuscript's correction. Report both the projected and the matched-n
value side by side with the shift, as S4 Table did for CellHint
(−0.386 → −0.139).
