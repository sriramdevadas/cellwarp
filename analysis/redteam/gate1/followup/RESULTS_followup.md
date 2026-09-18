# Gate 1 follow-up (V1–V8): results

**Pre-registration.** Commit `79084d3`, "redteam: pre-specified Gate 1 follow-up", made
2026-09-18 15:39:03 −0400 before any V-check ran. It holds:
- sections V1–V8 appended verbatim to `analysis/redteam/PLAN.md`;
- `IMPLEMENTATION_NOTES_followup.md`, with the input facts and operational choices;
- `prepV2_tms_cells.py`, whose obs-only stage had run, selecting cells without reading any
  expression values.

This file, the scripts and one JSON per check are in the next commit, on branch `redteam-gate1`.
The environment is unchanged from Gate 1 (`../env.txt`), so there is no new `env.txt`.

**pytest.**
- Before: the follow-up started from commit `2b16c5d`. The last run on that state (15:15) gave
  `195 passed in 1.80s`; no separate run was made at the start of the follow-up.
- After: `195 passed in 1.81s`.

## Deviations and operational notes

1. **The prompt's "facts".** It gives 1d's unplanted obs/null as 0.372 at 100 cells and, in V6,
   0.380 at all cells. The 1d JSON gives medians of 0.393 and 0.391 (ranges 0.369–0.427 and
   0.365–0.416), and V6 reproduces 0.391 to 3e-8. The JSON values are used. V6's rule says
   "≈ 0.39", which they match.
2. **V1(c) cannot be computed.** Neither MALAT1 nor NEAT1 is among the 16,959 one-to-one
   orthologs, so no centroid in either arm contains them. The rule is read on (a) and (b).
3. **V2's sham needed TMS cells, which were not on this machine.** `prepV2_tms_cells.py` rebuilt
   the primary's exact mouse set from Census 2025-11-08: 59,745 cells, 43 donors, 67.0% 10x 3′ v2
   and 33.0% Smart-seq2. Its centroids match `centroids_mouse_35.csv` to max |Δ| = 2.4e-7, against
   a tolerance of 1e-5. **Passed.**
4. **V2's CellHint sham.** The CellHint pair replaces the human arm, so its sham splits TS donors,
   using 1d's first 10 partitions. The plan names TMS; this is the human counterpart.
5. **V8 includes pan-Census.** The prompt says it cannot be rerun. A matched-n rerun re-fits only
   the primary side (the deposited TS and TMS centroids), and the pan-Census side is the deposited
   `replication_residuals.csv`. It is included and labelled.
6. **V5.** Everything is read from `../test1f_atlas_variance.json` except W over all 17 types,
   which 1f did not compute.
7. **Run order.** The checks ran V1, V5, V8, V3, V2, V6, V7, V4. V8 and V3 need no cells, so they
   ran before V2 while the TMS cells were fetched. This contingency was pre-registered.

## V1: the raw-correlation sign flip

> **Rule:** |ρ| > 0.6 with any fraction → the raw-correlation ranking for that
> pair is a protocol-composition artifact, and raw expression correlation is
> recorded as protocol-fragile; the gene-standardized variant is the only
> alignment-free metric carried forward. Otherwise record "unexplained" and carry
> both forward.

`v1_rawcorr_signflip.json`. The 1b table is reproduced below. Each cell gives ρ, then the
Fisher-z 95% CI in brackets, then the bootstrap 95% CI in braces.

| metric | Sun2023 (mouse arm, n = 15) | PanSci (mouse arm, n = 16) | CellHint (human arm, n = 15) |
|---|---|---|---|
| `pearson_dist` | +0.925 [0.771, 0.977] {0.718, 0.996} | **−0.859** [−0.953, −0.612] {−0.973, −0.559} | +0.118 [−0.447, 0.616] {−0.550, 0.709} |
| `spearman_dist` | +0.775 [0.408, 0.926] {0.390, 0.974} | −0.065 [−0.566, 0.471] {−0.613, 0.497} | +0.346 [−0.234, 0.745] {−0.268, 0.758} |
| `euclidean` | +0.868 [0.620, 0.958] {0.619, 0.966} | −0.550 [−0.832, −0.042] {−0.890, 0.056} | −0.011 [−0.544, 0.529] {−0.724, 0.596} |
| `pearson_dist_genestd` | +0.657 [0.186, 0.883] {0.090, 0.989} | +0.753 [0.383, 0.915] {0.418, 0.886} | +0.932 [0.791, 0.979] {0.711, 0.989} |
| `pearson_dist_specificity` | +0.496 [−0.055, 0.816] {−0.090, 0.917} | +0.497 [−0.031, 0.808] {−0.065, 0.810} | +0.386 [−0.191, 0.764] {−0.206, 0.826} |

**PanSci pair (TS human × PanSci mouse, 16 types).** Recomputed, `pearson_dist` concordance
reproduces −0.859. The table correlates the pair's per-type `pearson_dist` with the arm difference
in expression-mass fraction (PanSci − TS):

| gene set | genes in the ortholog space | median fraction, TS arm | median fraction, PanSci arm | Spearman ρ with `pearson_dist` |
|---|---|---|---|---|
| (a) mitochondrially encoded (`MT-`) | 13 | 1.39% | 0.09% | **+0.679** (p = 0.004) |
| (b) ribosomal protein (the repo's `^(RPL\|RPS)\d`) | 68 | 4.03% | 0.27% | −0.344 (p = 0.19) |
| (c) MALAT1 + NEAT1 | 0 | absent | absent | not computable |

The mitochondrial difference is negative for every type, because PanSci's fraction is near zero
(0.02–0.37%). So the positive ρ means types with a larger TS-side mitochondrial fraction have a
lower `pearson_dist`; hepatocyte (TS 1.85%) is the least divergent.

**Verdict:** |ρ| = 0.679 > 0.6 with (a), so **the raw-correlation ranking for the PanSci pair is a
protocol-composition artifact. Raw expression correlation is recorded as protocol-fragile, and the
gene-standardized variant is the only alignment-free metric carried forward.**

## V2: is the arm replacement a real perturbation?

> **Rule:** if the real-arm genestd concordance is within 0.10 of its sham
> ceiling *and* the configuration-level obs/null in (2) shows the arms differ
> substantially (obs/null > 0.3, i.e. the arms are no closer than a
> cross-species pair in the manuscript's terms), the genestd reproducibility is
> non-trivial. If the arms are near-identical (obs/null < 0.15 or median
> per-type correlation > 0.98), 1b said little about atlas heterogeneity and is
> recorded as such. Report the Procrustes numbers alongside without a rule; they
> are context.

`v2_arm_perturbation.json`. Both cell sets pass their gates: human 2.4e-7, mouse 2.4e-7.

| pair | (1) per-type genestd r, original vs replacement: median [min, max] | (2) obs/null, original vs replacement (k) | (3) sham genestd: median [range] | real genestd (1b) | real − sham |
|---|---|---|---|---|---|
| Sun2023 (TMS vs Sun, 15) | 0.225 [−0.088, 0.484] | 0.667 (15) | 0.987 [0.975, 1.000] | 0.657 | −0.330 |
| PanSci (TMS vs PanSci, 16) | −0.118 [−0.282, 0.204] | 0.534 (15) | 0.982 [0.965, 1.000] | 0.753 | −0.229 |
| CellHint (TS vs CellHint, 15) | 0.310 [−0.040, 0.732] | 0.468 (14) | 0.968 [0.943, 0.986] | 0.932 | **−0.036** |

**Shams.** Sun and PanSci use 10 TMS donor splits (21/22), from 10 and 12 draws respectively.
CellHint uses 10 TS partitions from 1d. Every half holds at least 118, 126 and 141 cells per type
respectively.

**Procrustes (context, no rule).**

| pair | sham concordance: median [range] | real, projected (deposited) | real, matched-n (V8) |
|---|---|---|---|
| Sun2023 | 0.843 [0.664, 0.936] | +0.146 | +0.189 |
| PanSci | 0.856 [0.785, 0.918] | +0.194 | +0.141 |
| CellHint | 0.837 [0.596, 0.943] | −0.386 | −0.139 |

**Verdict, per pair.**
- **CellHint:** the real concordance is within 0.10 of the sham ceiling (0.932 vs 0.968), and
  obs/null 0.468 > 0.3. **The genestd reproducibility is non-trivial.**
- **Sun2023** (0.657 vs 0.987) and **PanSci** (0.753 vs 0.982): not within 0.10 of the sham, and the
  arms are not near-identical (obs/null 0.667 and 0.534; per-type r 0.23 and −0.12). **The rule is
  silent.**

None of the three pairs is near-identical.

## V3: does a reproducible ranking measure divergence or distinctiveness?

> **Rule:** if `pearson_dist_genestd` has |ρ| > 0.6 with specificity norm or cell
> count in the primary, and its cross-atlas concordance drops below 0.4 after
> adjustment, its reproducibility reflects a stable type property and the
> ranking cannot be read as evolutionary divergence without adjustment; record
> "reproducible but confounded". If the adjusted concordance stays above 0.5,
> record "reproducible and not explained by distinctiveness or cell count". Note
> where the Procrustes residual sits in the same matrix.

`v3_divergence_vs_distinctiveness.json`. The primary pair, 35 types, Spearman ρ of each per-type
divergence metric with each type property:

| metric | cells h | cells m | cells min | spec norm h | spec norm m | NN dist h | NN dist m | detection h | detection m |
|---|---|---|---|---|---|---|---|---|---|
| `pearson_dist` | −0.200 | −0.017 | −0.206 | +0.359 | +0.217 | +0.176 | +0.212 | −0.329 | −0.088 |
| `pearson_dist_genestd` | −0.035 | −0.066 | +0.049 | **−0.695** | **−0.771** | **−0.678** | **−0.779** | −0.078 | −0.175 |
| `pearson_dist_specificity` | −0.291 | −0.130 | −0.255 | +0.016 | −0.105 | −0.151 | −0.217 | +0.024 | −0.170 |
| `euclidean` | −0.125 | −0.004 | −0.143 | +0.346 | +0.101 | +0.017 | +0.093 | −0.276 | −0.299 |
| Procrustes residual | −0.039 | +0.122 | +0.052 | +0.169 | +0.045 | +0.094 | −0.044 | −0.005 | +0.073 |

Covariate ranges:
- Cells per type: human 571–2,000 and mouse 516–2,000, median 2,000.
- Specificity norm: human 94–193 (over 16,745 genes) and mouse 75–238 (over 16,041 genes).
- Nearest-neighbour distance: human 6.7–39.2, mouse 7.9–37.9.
- Detection rate: human 0.88–0.98, mouse 0.69–0.91.

**Partial correlation with `pearson_dist_genestd`,** removing specificity norm (human and mouse)
and minimum cell count, on ranks:
- `pearson_dist` 0.503;
- `pearson_dist_specificity` 0.747;
- `euclidean` 0.470;
- Procrustes residual 0.396.

**Cross-atlas `pearson_dist_genestd` concordance,** after rank-residualizing both sides on the same
three covariates within each pair. The CI is Fisher z with SE 1.06/√(n − 6).

| pair | n | raw (1b) | adjusted | adjusted 95% CI |
|---|---|---|---|---|
| Sun2023 | 15 | 0.657 | 0.668 | [0.114, 0.905] |
| PanSci | 16 | 0.753 | **0.038** | [−0.550, 0.601] |
| CellHint | 15 | 0.932 | 0.761 | [0.296, 0.934] |
| median | | | **0.668** | |

**Verdict:**
- `pearson_dist_genestd` has |ρ| up to 0.771 with specificity norm, above 0.6.
- The median adjusted concordance is 0.668 > 0.5, so under the pre-specified summary the result
  is **"reproducible and not explained by distinctiveness or cell count"**.
- Per pair, Sun2023 (0.668) and CellHint (0.761) read the same way. For PanSci the adjusted
  concordance falls to 0.038 < 0.4: **reproducible but confounded** for that pair.
- **The Procrustes residual sits at |ρ| ≤ 0.169 with every type property.** It is the only metric
  unrelated to distinctiveness, detection or cell count.

## V4: mechanics of the plant-and-recover

> **Rule (fixed):** no verdict on the manuscript from V4. It is recorded as a
> table of which metrics recover which kind of planted divergence, with the PCA
> retention and the no-plant control as the interpretive context. If the
> random-direction PCA retention is below 0.10, the 1d random-direction result
> is attributed primarily to the PCA step, not to Procrustes, and RESULTS.md's
> 1d verdict is annotated to say so.

`v4_plant_mechanics.json`. It keeps per-type planted and recovered values for every replicate. It
reruns 1d with 1d's own functions and draws: max |Δρ| against the 1d JSON is 0.0.

**1. Calibration.** Scale at obs/null 0.52; obs/null is at the full level, where calibration
happens.

| plant | scale: median [range] | status | obs/null at the full level | obs/null by cells per type (median; scale held fixed) |
|---|---|---|---|---|
| random direction | 9.04 [3.84, 11.68] | 20/20 "ok" | 0.518–0.522 | 100: 0.525 (0.510–0.546); 250–2,000: 0.520 |
| identity axis | 0.83 [0.21, 4.48] | 20/20 "ok" | 0.518–0.522 | 100: 0.528 (0.515–0.535); 250–2,000: 0.520–0.521 |
| direction change | 1.99 [1.10, 13.07] | 20/20 "ok" | 0.518–0.522 | full level only |

Calibration converged to 0.52 ± 0.02 in every case, at the level where it was done. Across all
220 (plant model, replicate, cell count) values, with the scale held fixed below the full level,
219 stay inside 0.52 ± 0.02. The exception is random direction, replicate 1, at 100 cells: 0.546.

**2. PCA retention.** ‖W δ_i‖ / ‖δ_i‖ at the full level, over 35 types × 20 replicates.

| plant | median | IQR | range |
|---|---|---|---|
| random direction | **0.138** | 0.069–0.354 | 0.031–0.994 |
| identity axis | 0.967 | 0.936–0.984 | 0.613–0.999 |
| direction change | 0.838 | 0.788–0.883 | 0.578–0.991 |

**3. Recovery.** Spearman ρ with the planted m, as median [q1, q3] over 20 replicates.

| plant, cells | Procrustes | `pearson_dist` | `spearman_dist` | `euclidean` | `pearson_dist_genestd` | `pearson_dist_specificity` |
|---|---|---|---|---|---|---|
| random, 100 | +0.205 [+0.151, +0.257] | +0.599 [+0.528, +0.677] | +0.882 [+0.833, +0.929] | +0.643 [+0.531, +0.688] | +0.806 [+0.755, +0.834] | +0.630 [+0.521, +0.665] |
| random, 250 | +0.212 [+0.165, +0.291] | +0.594 [+0.524, +0.667] | +0.896 [+0.867, +0.940] | +0.630 [+0.533, +0.678] | +0.816 [+0.776, +0.865] | +0.632 [+0.537, +0.658] |
| random, 500 | +0.232 [+0.191, +0.284] | +0.608 [+0.528, +0.667] | +0.903 [+0.873, +0.943] | +0.633 [+0.525, +0.688] | +0.818 [+0.778, +0.865] | +0.639 [+0.522, +0.671] |
| random, 1,000 | +0.238 [+0.197, +0.285] | +0.605 [+0.519, +0.667] | +0.906 [+0.875, +0.945] | +0.635 [+0.527, +0.678] | +0.820 [+0.781, +0.867] | +0.626 [+0.504, +0.672] |
| random, all | +0.237 [+0.197, +0.283] | +0.605 [+0.515, +0.669] | +0.906 [+0.877, +0.945] | +0.633 [+0.529, +0.677] | +0.826 [+0.779, +0.866] | +0.626 [+0.505, +0.668] |
| identity, 100 | −0.360 [−0.437, −0.300] | +0.668 [+0.488, +0.743] | +0.754 [+0.634, +0.803] | +0.838 [+0.638, +0.900] | −0.424 [−0.509, −0.284] | −0.559 [−0.633, −0.493] |
| identity, 250 | −0.371 [−0.435, −0.308] | +0.681 [+0.491, +0.747] | +0.781 [+0.683, +0.815] | +0.837 [+0.633, +0.893] | −0.542 [−0.629, −0.425] | −0.578 [−0.675, −0.488] |
| identity, 500 | −0.381 [−0.436, −0.324] | +0.677 [+0.487, +0.754] | +0.778 [+0.695, +0.827] | +0.832 [+0.645, +0.902] | −0.616 [−0.713, −0.546] | −0.566 [−0.672, −0.479] |
| identity, 1,000 | −0.389 [−0.432, −0.327] | +0.674 [+0.482, +0.756] | +0.780 [+0.711, +0.833] | +0.837 [+0.637, +0.904] | −0.645 [−0.767, −0.550] | −0.544 [−0.663, −0.460] |
| identity, all | −0.393 [−0.435, −0.324] | +0.675 [+0.479, +0.755] | +0.781 [+0.711, +0.834] | +0.834 [+0.639, +0.905] | −0.654 [−0.783, −0.553] | −0.547 [−0.666, −0.459] |
| direction change, all | +0.288 [+0.228, +0.398] | +0.383 [+0.267, +0.458] | +0.592 [+0.473, +0.693] | +0.369 [+0.270, +0.478] | +0.381 [+0.229, +0.458] | +0.373 [+0.274, +0.425] |

**4. No-plant control** (m_i = 0, all cells, 20 replicates). Unplanted obs/null median 0.391.

Recovery against each replicate's unapplied m, as median [q1, q3] and range:

| metric | median [q1, q3] | range |
|---|---|---|
| Procrustes | +0.086 [−0.022, +0.249] | −0.297 to +0.335 |
| `pearson_dist` | +0.085 [−0.047, +0.190] | −0.220 to +0.422 |
| `spearman_dist` | +0.127 [−0.028, +0.203] | −0.199 to +0.472 |
| `euclidean` | +0.076 [−0.026, +0.174] | −0.230 to +0.486 |
| `pearson_dist_genestd` | +0.061 [−0.039, +0.146] | −0.211 to +0.373 |
| `pearson_dist_specificity` | +0.072 [+0.006, +0.124] | −0.219 to +0.546 |

ρ(unplanted residual ranking, planted random-direction residual ranking, all cells): median
**0.647** (IQR 0.563–0.716, range 0.324–0.894).

**5. Direction-change plant.** The specificity vectors span 34 dimensions. Recovery for every
metric is on the last row of table 3.

**Reading:** no verdict. The random-direction PCA retention is 0.138, above 0.10, so **no annotation
is added to RESULTS.md's 1d verdict.**

## V5: the missing 1f statistics

> **Rule (fixed):** top-set overlap p < 0.05 with ICC ≈ 0 → order unstable,
> membership of the most-divergent set not; record it. Otherwise nothing is
> added to the 1f verdict.

`v5_1f_statistics.json`, from `../test1f_atlas_variance.json` plus W over all 17 types.

| statistic | value |
|---|---|
| Kendall's W, complete block (12 types × 5 comparisons) | 0.124; χ² p = 0.81; permutation p = 0.85 |
| Kendall's W, all 17 1f types (incomplete block; mean pairwise Spearman −0.059 over 10 atlas pairs) | 0.153; permutation p = 0.73 |
| Top-set overlap (top 4 per comparison) | observed 2 (hepatocyte, myeloid leukocyte); null mean 1.55 (SD 0.90); p = 0.51 |

**ICC, point estimate and 95% bootstrap CI over types (2,000 resamples):**

| input | REML maximum (three optimizers) | statsmodels default L-BFGS alone |
|---|---|---|
| within-atlas z-scores | 0.000 [0.000, 0.112] | 0.076 [0.0010, 0.114]; below the REML maximum in 1,911/2,000 resamples |
| within-atlas ranks (rank/n) | 0.000 [0.000, 0.079] | 0.084, not converged [0.0018, 0.117]; below the REML maximum in 1,958/2,000 resamples |

**Verdict:**
- **ICC ≈ 0, upper bound 0.112** (z-scores, REML), 0.114 (z-scores, L-BFGS), 0.079 (ranks, REML)
  and 0.117 (ranks, L-BFGS).
- Top-set overlap p = 0.51, so **nothing is added to the 1f verdict.**

## V6: what is the within-atlas floor made of?

> **Rule (fixed):** if the tissue-stratified cell-level split (2) gives
> obs/null ≤ 0.20 while the donor split stays ≈ 0.39, the floor is composition,
> and the manuscript's obs/null must be reported against a composition-matched
> floor rather than as an absolute. If (2) stays ≥ 0.30, the floor is not
> composition and is recorded as unexplained (donor biology, protocol mix, or
> high-dimensional PCA noise), with the PCA-k used in each run noted.
> Also report, for context and without a rule, the excess statistic
> (0.52 − floor) / (1 − floor) for each floor.

`v6_within_atlas_floor.json`. Tissue is Census `tissue` (74 levels).

| split | unplanted obs/null: median (range) | PCA k | per-type tissue L1 between halves: median | excess (0.52 − floor)/(1 − floor) |
|---|---|---|---|---|
| 1d donor halves (20 partitions, 12/12) | **0.391** (0.365–0.416); reproduces 1d to 3e-8 | 26–27 | 0.947 (IQR 0.521–1.222); `tissue_general` 0.720 | 0.212 |
| (2) tissue-stratified cell-level halves (20 seeds) | **0.030** (0.025–0.038) | 20 | ~0.011 | 0.505 |
| (3) best of 200 donor assignments for tissue balance (13 eligible) | 0.375 | 26 | summed L1 29.8, against a median of 32.1 for the 1d partitions | 0.232 |

**Verdict:** the tissue-stratified split gives obs/null 0.030 ≤ 0.20 while the donor split stays at
0.391. So **the floor is composition, and the manuscript's obs/null must be reported against a
composition-matched floor rather than as an absolute.**

By construction, the cell-level split in (2) also divides each donor's cells between the halves
within every stratum. The donor-level alternative (3) could lower the summed tissue L1 only from
32.1 to 29.8, because donors and tissues are confounded in TS, and its floor stays at 0.375.

## V7: "precise within an atlas", per metric, under a donor-half split

> **Rule (fixed):** Procrustes half-split concordance ≥ 0.90 → "precise within
> an atlas" holds under donor-composition perturbation; < 0.75 → it holds only
> under cell resampling and the manuscript's precision claim must be qualified
> to say so. Report the alignment-free metrics alongside; if their half-split
> concordance exceeds the Procrustes value by > 0.15, record that the precision
> gap is method-specific too.

`v7_within_atlas_precision.json` keeps per-type vectors for every split and half. Half-split
concordance is Spearman(A-based, B-based ranking) over 35 types, against the deposited mouse
centroids.

| split family | Procrustes residual | `pearson_dist` | `pearson_dist_genestd` |
|---|---|---|---|
| 1d donor halves (20): median [q1, q3] (range) | **0.727** [0.704, 0.756] (0.632–0.809) | 0.878 [0.794, 0.908] (0.744–0.931) | 0.939 [0.923, 0.945] (0.908–0.953) |
| V6(2) tissue-stratified halves (20): median [q1, q3] | 0.990 [0.988, 0.993] | 0.996 [0.996, 0.997] | 0.997 [0.996, 0.998] |

**Verdict:**
- The Procrustes half-split concordance is 0.727 < 0.75. So **"precise within an atlas" holds only
  under cell resampling, and the manuscript's precision claim must be qualified to say so.**
- `pearson_dist` exceeds Procrustes by +0.151 and `pearson_dist_genestd` by +0.212, both > 0.15.
  So **the precision gap is method-specific too.**

## V8: matched-n reruns the manuscript should have reported

> **Rule (fixed):** no verdict; these replace the projected +0.15 and +0.19 in
> the manuscript's correction. Report both the projected and the matched-n
> value side by side with the shift, as S4 Table did for CellHint
> (−0.386 → −0.139).

`v8_matched_n_reruns.json`. **Gate:** the CellHint Level-0 rerun is reproduced from the deposited
centroids. Primary residuals match the deposited file to 3.1e-14, with ρ = −0.139 and k = 17.

| comparison | n | projected ρ (deposited) | matched-n ρ | shift | matched-n 95% CI (Fisher, SE 1.06/√(n−3)) | PCA k |
|---|---|---|---|---|---|---|
| Sun2023 | 15 | +0.146 | **+0.189** | +0.043 | [−0.387, 0.659] | 17 |
| PanSci | 16 | +0.194 | **+0.141** | −0.053 | [−0.409, 0.616] | 17 |
| CellHint (Level 0, deposited) | 15 | −0.386 | −0.139 | +0.247 | [−0.629, 0.430] | 17 |
| pan-Census (beyond V8's letter; see deviation 5) | 22 | −0.053 | **−0.292** | −0.239 | [−0.651, 0.174] | 23 |

**Verdict:** no verdict. The matched-n values that replace the projected ones are +0.189 (Sun2023),
+0.141 (PanSci) and −0.292 (pan-Census). Every matched-n CI includes zero.

## What this means for the manuscript (replaces the Gate 1 section)

Locations are sections of `docs/submission/plosone/manuscript_combined.txt`, with its line
numbers; the text file has no pages. No manuscript file was edited.

- **"Per-type divergence rankings ... [are] not demonstrably correlated across atlases"**
  (Abstract, l. 22; Results §4 ¶1, l. 91; Discussion ¶2, l. 120): **contradicted as written;
  narrower form supported.**
  - *As written* (any per-type divergence ranking), it is contradicted by 1b, V2 and V3. The
    gene-standardized expression-correlation ranking correlates across all three one-arm pairs
    (+0.66, +0.75, +0.93; CIs above zero). After adjustment for distinctiveness and cell count,
    its median concordance is 0.67 (V3). For CellHint it sits within 0.04 of its sampling-noise
    ceiling (V2).
  - *Narrower form*, "the Procrustes-residual ranking is not demonstrably correlated across
    atlases", is supported by V8 and 1c. The matched-n values are +0.19, +0.14, −0.14 and −0.29,
    and every CI includes zero.
- **"The per-type divergence ranking" as one quantity** (Abstract, l. 22; Introduction ¶2, l. 35;
  Results §4 ¶1, l. 91): **contradicted as written; narrower form supported.**
  - *As written*: within one atlas, rankings from different metrics are nearly unrelated
    (Procrustes vs gene-standardized correlation 0.155; raw vs gene-standardized 0.078; 1b, V3).
    They also track different type properties: gene-standardized correlation follows
    distinctiveness at |ρ| 0.68–0.78, while Procrustes follows none, at |ρ| ≤ 0.17 (V3).
  - *Narrower form*: "the Procrustes-residual ranking" is a defined quantity. The text should name
    the metric it means.
- **The four cross-atlas ρ (+0.15, +0.19, −0.05, −0.14)** (Results §4 ¶1, l. 91; S1 Text,
  "Cross-atlas ranking non-replication") are **supported, with corrected values, by V8.** At
  matched n they become +0.19 (Sun2023), +0.14 (PanSci), −0.29 (pan-Census) and −0.14 (CellHint),
  a mean of −0.03, and every CI includes zero. The projected values should be replaced.
- **"A divergence ranking reported from a single atlas pair is ... an atlas-specific observation"**
  (Abstract, l. 22; Results §4 ¶4, l. 100): **contradicted as written; narrower form supported.**
  - *As written* (any divergence ranking), it is contradicted by the gene-standardized ranking's
    cross-atlas reproducibility (1b, V2, V3).
  - *Narrower form*, for a Procrustes-residual ranking, is supported by 1f and V5:
    - ICC ≈ 0, upper bound 0.11;
    - Kendall's W 0.12–0.15, p ≥ 0.73;
    - top-set overlap p = 0.51;
    - the consensus is no better than the median single atlas in 4 of 5.

    The rule asks that it be stated in this variance-component form.
- **"Within one atlas the ranking is strikingly reproducible" / "precise within an atlas"**
  (Abstract, l. 22; Results §4 ¶1, l. 91; Fig 4A, l. 94; Results §5, l. 110): **narrowed by V7.**
  Precision holds under cell resampling and under tissue-stratified halves (0.99). It does not hold
  under donor halves, where Procrustes half-split concordance is 0.73 < 0.75. The gap is
  method-specific: under the same donor halves, gene-standardized correlation gives 0.94 and raw
  correlation 0.88.
- **The configuration obs/null of 0.52 read as an absolute** (Abstract, l. 22; Results §1 ¶1,
  l. 49): **narrowed by V6.** Within Tabula Sapiens, donor halves already give 0.39, and that floor
  is tissue composition: it falls to 0.03 when the halves are tissue-matched. The rule requires
  0.52 to be reported against a composition-matched floor; the excess is 0.51 over that floor, and
  0.21 over the donor-half floor.
- **"Unmatched protocol can dominate the within-species arm"** (Results §4 ¶4, l. 100; reported
  there as an indication at six landmarks, not a test) is **supported by V2 at matched n.** Two
  atlases of the same species sit at obs/null 0.667 (TMS vs Sun2023), 0.534 (TMS vs PanSci) and
  0.468 (TS vs CellHint). Each is above the matched-n cross-species primary on the same types:
  0.436, 0.445 and 0.430 (S1 Text).
- **The Fig 4C legend's "whether that decline is noise ... cannot be judged"** (l. 94) and the
  Methods' "the small decline ... is within the spread across replicates" (l. 172) are **supported
  by 1e.** With replicates kept, the largest decline is below the replicate IQR at every signal
  level, so the plateau should be described as a flat line within noise.
- **"In a simulation calibrated to the data, rank recovery peaks at ρ ≈ 0.45"** (Abstract, l. 22;
  Results §4 ¶2, l. 96; Methods, l. 172) is **supported by 1e as a property of the deposited toy
  model**: the median is 0.435–0.460 at 3.68.
- **The recovery ceiling read as a property of real atlases** (Results §4 ¶2, l. 96; Fig 4C,
  l. 94; Discussion ¶2, l. 120) is **narrowed by 1d to the Procrustes residual.** On real cells,
  Procrustes recovers +0.24 (random-direction plant), −0.39 (identity axis) and +0.29 (direction
  change; V4). The alignment-free metrics recover more than Procrustes in every model, except
  gene-standardized and specificity correlation under the identity axis (V4, table 3).
  - V4 records context without a verdict: only 14% of a random-direction plant survives the joint
    PCA, and the planted residual ranking correlates 0.65 with the unplanted one.
- **"[Recovery] does not rise as more cells are sampled" and "more cells do not resolve it"**
  (Abstract, l. 22; Results §4 ¶2, l. 96; Methods, l. 172; Results §5, l. 110) are **supported by
  1e (toy) and 1d (real cells).** Procrustes recovery changes by +0.03 and −0.03 between 100 cells
  and all cells per half (V4 reproduces this exactly).
- **"Sampling depth is not the binding constraint" and "harmonized, composition-controlled
  designs ... not deeper sequencing"** (Results §4 ¶2, l. 96; ¶4, l. 100; Discussion ¶2, l. 120)
  are **supported by 1d and V6.**
  - 1d: over 100 cells up to all cells per half (a median of about 800–1,000), recovery does not
    rise.
  - V6: at the same depth, tissue-matched halves reduce the within-atlas floor from 0.39 to 0.03.
