# Gate 2, part 1 (A4, G1, G6, G2): results

**Pre-registration.** Everything was fixed before any test ran, in two commits:

| commit | subject | holds |
|---|---|---|
| `475e827` | "redteam: pre-specified Gate 2 plan" | `PLAN.md` (G1–G5, verbatim) and `FEASIBILITY.md` |
| `e55a3dc` | "redteam: Gate 2 Step 0 amendments" | the Step 0 amendments appended to `PLAN.md` (A1–A7, G6, the run order); `IMPLEMENTATION_NOTES.md`; `prep3_typesets.json` |

`IMPLEMENTATION_NOTES.md` records every ruling and operational choice. `prep3_typesets.json` fixes
every type set and donor partition. This file, the test scripts and one JSON per test are in the next
commit, on branch `redteam-gate2`.

**Environment.** Unchanged from Gate 1 (`../gate1/env.txt`). R 4.5.3 was used only to read the NeMO
`.RDS` files.

**pytest.**
- Before, at the amendments commit: `195 passed in 1.79s`.
- After: `195 passed in 1.80s`.

**Data.**
- **HMBA.** The basal-ganglia deposit's `aligned_log2_20250630.h5ad` (md5 verified, as in Step 0),
  converted to log1p CP10K (A4).
- **Jorstad.** The NeMO release, the only source (ruling 1).
  - The five matrices (7.69 GB) and their metadata: md5s, sizes and `Last-Modified` headers are in
    `prep2_jorstad_nemo.json`.
  - 10x nuclei only: human 141,782 (5 donors), chimpanzee 109,096 (7), gorilla 135,568 (4),
    rhesus 89,136 (3), marmoset 75,861 (3).
  - Human, rhesus and marmoset metadata counts equal CELLxGENE's (difference 0).
  - Each NeMO matrix also carries 339–1,223 columns absent from its metadata. These are cells the
    authors removed; they are not used.
  - All 11,292 genes of the common space are present in all five matrices, and every matrix holds
    integer counts.

## Deviations and operational notes, recorded as they arose

1. **G1's HMBA target is 0.172, not A1's 0.360.**
   - A1 quotes 0.360, which is the deposit's value on 55 types in log2(CPM + 1) space.
   - The plan and A1 define the target as "the dataset's own cross-species obs/null on the same
     types". Recomputed on G1's 50 types in the converted space it is 0.172; on the 55 types in the
     converted space it is 0.232 (A4 (iii)).
   - `IMPLEMENTATION_NOTES.md` fixed the recomputation before any test ran.
   - The A1 fallback did not trigger. The floor was 0.109 against a trigger of target − 0.05 = 0.122.
2. **G1 script, changed between the HMBA and Jorstad runs.** `g1_benchmark_transfer.py` now reads
   its JSON after a run rather than before, so two overlapping runs cannot overwrite each other. No
   number is affected. HMBA ran with the earlier version, when the JSON did not yet exist. Both
   datasets are in the JSON.
3. **Run order.**
   - G2 ran before G1 on Jorstad. Nothing in either depends on the other.
   - G6's decomposition ran once, before G1 on Jorstad. Its criterion-2 stage ran after both G1
     datasets; that stage adds a block and does not recompute the decomposition.
4. **A2's sensitivity floors** follow the rule (≥ 4 donors) rather than the parenthetical list
   (`IMPLEMENTATION_NOTES.md`). They belong to G4 and G5, so nothing in part 1 uses them.

## A4: HMBA faithfulness gate

`prep1_hmba.py` → `prep1_hmba.json`. One streaming pass (206 s) summed each (donor, group) in both
spaces.

| check | result |
|---|---|
| (i) native sums vs the deposit's `pseudobulk_recon.npz` (stored float32) | counts identical; max \|Δ\| 0.016, max relative \|Δ\| 6.0e-8 |
| (ii) human–macaque statistic (`gate1_layer1.run_T1`) from the native sums vs the deposit | obs/null **0.35982847** vs 0.35982847 (\|Δ\| 7.7e-11); k 37 vs 37; distance \|Δ\| 6.3e-8; null median \|Δ\| 3.7e-8; p identical |
| (ii) matched types and per-type counts vs vendored `layer2_results_Human_Macaque.json` | 55 types, identical; max \|Δ\| 0 |
| (ii) per-type residual magnitudes vs the deposit's `gate1_recon_ranking.csv` | max \|Δ\| 2.2e-7 |
| (iii) the same statistic in the converted space (reported, not gated) | 55 types, k 43, obs/null **0.232** |

**Gate: passed at the deposit's own tolerance** (|obs/null − 0.360| < 0.01, k = 37), with the matched
types and counts identical.

**Why (iii) differs.** log1p(CPM/100) and log2(CPM + 1) are different monotone transforms, and a
centroid averages after the transform, so centroid geometry depends on the space. The matched types
and cell counts do not depend on it. As A4 specifies, G1 and G6 run in the converted space.

## G1: benchmark transfer

`g1_benchmark_transfer.py` → `g1_benchmark_transfer.json` keeps every replicate's per-type values.

**Design.** V4's plant-and-recover, reusing its functions and 1d's unmodified, at three levels:
100, 250 and all cells per type per half.

| | HMBA human | Jorstad human (10x) |
|---|---|---|
| types | 50 (5 dropped, ruling 6) | 39 |
| donors | 10, split 5/5 | 5, split 2 vs 3 |
| partitions | 20 distinct, drawn from 25 valid | 8 valid, cycled over 20 replicates |
| run time | 271 s | 136 s |

The 5 HMBA types dropped are AMY-SLEA-BNST D1 GABA, SN-VTR CALB1 Dopa, SN-VTR GAD2 Dopa, STR
Cholinergic GABA and SN SOX6 Dopa.

### Calibration (A1)

| | HMBA | Jorstad |
|---|---|---|
| own target: human vs macaque (HMBA, 8 donors) or rhesus (Jorstad), 10,000 permutations | 0.172 (k 39) | 0.156 (k 38) |
| floor: median unplanted donor-half obs/null, 20 replicates | 0.109 | 0.059 (per partition 0.049–0.079) |
| label | own target | own target |
| scale, random direction: median [range] | 3.32 [1.60, 4.40] | 3.82 [1.72, 5.46] |
| scale, identity axis | 0.145 [0.048, 0.200] | 0.140 [0.075, 0.210] |
| scale, direction change | 0.981 [0.962, 1.173] | 0.976 [0.957, 0.989] |
| calibration status | "ok" in all 60 calibrations | "ok" in all 60 |

The scale is held fixed below all cells. The planted obs/null at 100 cells then rises to 0.183–0.193
(HMBA) and 0.164–0.167 (Jorstad), against targets of 0.172 and 0.156.

**Effective cells per type per half.**
- **At 100:** exactly 100.
- **At 250:** median 250; the smallest is 100 in HMBA and 114 in Jorstad.
- **At all cells, HMBA:** median 2,070, range 100–92,074.
- **At all cells, Jorstad:** median 834 (A) and 1,090 (B), range 114–13,977.

### Recovery at all cells

Each cell gives the median over 20 replicates. Scoring follows G1's text: against m for random
direction and identity axis, against ‖δ_i‖ for direction change. For random direction the two
scorings are identical by construction. Every level and both scorings are in the JSON.

| model, dataset | Procrustes | `pearson_dist` | `spearman_dist` | `euclidean` | `pearson_dist_genestd` | `pearson_dist_specificity` |
|---|---|---|---|---|---|---|
| random direction, TS (V4) | +0.237 | +0.605 | +0.906 | +0.633 | +0.826 | +0.626 |
| random direction, HMBA | +0.123 | +0.536 | +0.819 | +0.558 | +0.715 | +0.507 |
| random direction, Jorstad | +0.255 | +0.667 | +0.929 | +0.733 | +0.806 | +0.754 |
| identity axis, TS (V4) | −0.393 | +0.675 | +0.781 | +0.834 | −0.654 | −0.547 |
| identity axis, HMBA | −0.128 | +0.307 | +0.558 | +0.407 | −0.176 | −0.224 |
| identity axis, Jorstad | −0.138 | +0.411 | +0.688 | +0.543 | −0.242 | −0.350 |
| direction change (‖δ‖), TS (V4) | +0.290 | +0.380 | +0.592 | +0.373 | +0.380 | +0.375 |
| direction change (‖δ‖), HMBA | +0.101 | +0.080 | +0.197 | +0.052 | +0.071 | +0.089 |
| direction change (‖δ‖), Jorstad | +0.196 | +0.137 | +0.181 | +0.143 | +0.114 | +0.148 |

**Identity axis scored against ‖δ_i‖** (reported alongside):
- **HMBA:** −0.075, +0.389, +0.713, +0.510, −0.371, −0.347.
- **Jorstad:** −0.068, +0.497, +0.787, +0.589, −0.353, −0.438.

**From 100 cells to all cells,** spearman_dist:
- **HMBA:** random 0.538 → 0.819, identity 0.177 → 0.558.
- **Jorstad:** random 0.806 → 0.929, identity 0.459 → 0.688.

Procrustes over the same range:
- **HMBA:** random 0.184 → 0.123.
- **Jorstad:** random 0.244 → 0.255.

**Jorstad per partition** (ruling 7): medians at all cells, rule scoring, reported separately from
the overall medians. Each partition covers 2–3 replicates.

| partition (half A) | random: Procrustes / spearman / genestd | identity: Procrustes / spearman / genestd | direction change (‖δ‖): Procrustes / spearman / genestd |
|---|---|---|---|
| 0 (H19.30.001, H200.1023) | 0.26 / 0.94 / 0.76 | −0.23 / 0.69 / −0.40 | 0.15 / 0.11 / −0.07 |
| 1 (H18.30.001, H19.30.002) | 0.12 / 0.91 / 0.81 | −0.11 / 0.69 / −0.23 | 0.02 / 0.31 / 0.10 |
| 2 (H18.30.001, H18.30.002) | 0.26 / 0.92 / 0.80 | −0.04 / 0.70 / −0.34 | 0.26 / 0.21 / 0.12 |
| 3 (H19.30.001, H19.30.002) | 0.30 / 0.94 / 0.83 | −0.16 / 0.74 / −0.23 | 0.19 / 0.35 / 0.11 |
| 4 (H18.30.002, H19.30.001) | 0.35 / 0.94 / 0.91 | −0.20 / 0.69 / −0.33 | 0.38 / 0.22 / 0.13 |
| 5 (H18.30.002, H19.30.002) | 0.14 / 0.85 / 0.61 | −0.28 / 0.44 / −0.18 | 0.24 / 0.08 / 0.09 |
| 6 (H18.30.001, H19.30.001) | 0.22 / 0.89 / 0.76 | −0.18 / 0.69 / −0.16 | 0.23 / 0.23 / 0.22 |
| 7 (H19.30.002, H200.1023) | 0.34 / 0.94 / 0.78 | −0.08 / 0.73 / −0.18 | 0.30 / 0.38 / 0.22 |

### No-plant control and null bands

Recovery with m left unapplied, at all cells, 2.5th–97.5th percentiles. There are two versions:
- over the 20 no-plant replicates;
- over 1,000 draws of m (50 per replicate).

TS's band comes from V4's replicates; TS was not rerun.

| metric | TS, 35 types (20 replicates) | HMBA, 50 types (20 / 1,000) | Jorstad, 39 types (20 / 1,000) |
|---|---|---|---|
| Procrustes | [−0.237, +0.328] | [−0.294, +0.206] / [−0.285, +0.280] | [−0.162, +0.321] / [−0.327, +0.305] |
| `pearson_dist` | [−0.173, +0.373] | [−0.216, +0.194] / [−0.276, +0.277] | [−0.274, +0.329] / [−0.340, +0.320] |
| `spearman_dist` | [−0.180, +0.373] | [−0.148, +0.186] / [−0.297, +0.280] | [−0.165, +0.355] / [−0.316, +0.320] |
| `euclidean` | [−0.180, +0.417] | [−0.237, +0.154] / [−0.285, +0.273] | [−0.265, +0.299] / [−0.316, +0.315] |
| `pearson_dist_genestd` | [−0.182, +0.342] | [−0.326, +0.221] / [−0.280, +0.278] | [−0.201, +0.194] / [−0.316, +0.307] |
| `pearson_dist_specificity` | [−0.187, +0.427] | [−0.274, +0.237] / [−0.279, +0.281] | [−0.218, +0.294] / [−0.314, +0.295] |

**Direction change sits inside the band.** In both new datasets, every metric's direction-change
median lies inside its 1,000-draw band (≤ 0.20, against upper edges of 0.27–0.32).

**Other context (no rule).**
- **Unplanted donor-half obs/null** at 100 / 250 / all cells: HMBA 0.127 / 0.115 / 0.109; Jorstad
  0.073 / 0.062 / 0.059.
- **PCA retention** at all cells (random / identity / direction change): HMBA 0.064 / 0.966 / 0.725;
  Jorstad 0.072 / 0.972 / 0.815. TS (V4): 0.138 / 0.967 / 0.838.
- **Planted vs unplanted residual ranking,** ρ(unplanted, planted random-direction residuals): HMBA
  median 0.688, Jorstad 0.390.

### Rule

> **Rule (fixed).** For each plant model, compute Spearman ρ between the six metrics' median
> recoveries in the new dataset and in Tabula Sapiens, and record whether the sign pattern (which
> metrics invert under the identity axis) is identical.
> - ρ ≥ 0.7 in every model and identical sign pattern in both new datasets → **profiles transfer**;
>   criterion 1 met.
> - ρ ≥ 0.7 in every model in one dataset only → **partial transfer**; criterion 1 not met, report
>   which dataset and which model breaks.
> - Otherwise → **profiles are dataset-specific**; criterion 1 fails.

| | random direction ρ | identity axis ρ | direction change ρ | identity-axis inverting metrics | same as TS |
|---|---|---|---|---|---|
| HMBA | 0.943 | 0.886 | **0.257** | Procrustes, genestd, specificity | yes |
| Jorstad | 0.943 | 0.886 | **−0.314** | Procrustes, genestd, specificity | yes |

TS's inverting metrics are Procrustes, genestd and specificity.

**Verdict.** Neither dataset has ρ ≥ 0.7 in every model: the direction-change model breaks in both
(0.257 and −0.314). The rule's third branch applies: **profiles are dataset-specific; criterion 1
fails.**
- The random-direction and identity-axis profiles transfer to both datasets (ρ 0.94 and 0.89, the
  same in each), with the identical sign pattern.
- The break is confined to the direction-change model. There, every metric's recovery lies inside
  the no-plant band in both new datasets.

**No rule: Procrustes stays below 0.4 in every model on every dataset.** The largest value is 0.255
(Jorstad, random direction).

## G6: what real divergence looks like

`g6_real_divergence.py` → `g6_real_divergence.json` keeps per-type fractions, magnitudes and metric
values.

| dataset (pairs; types) | (a) amplitude | (b) direction change | (c) out of span | median (a)+(b) |
|---|---|---|---|---|
| Jorstad (human–rhesus 46 + human–marmoset 47) | 0.229 | 0.065 | **0.705** | 0.295 |
| — human–rhesus | 0.225 [0.193, 0.256] | 0.057 [0.047, 0.075] | 0.706 [0.666, 0.751] | |
| — human–marmoset | 0.229 [0.197, 0.259] | 0.070 [0.062, 0.084] | 0.705 [0.659, 0.732] | |
| HMBA (human–macaque 55) | 0.079 [0.054, 0.133] | 0.110 [0.060, 0.154] | **0.814** [0.733, 0.871] | 0.186 |
| TS × TMS (human–mouse 35) | 0.299 [0.226, 0.367] | 0.103 [0.074, 0.138] | **0.594** [0.516, 0.647] | 0.406 |

Each cell is the median fraction of ‖d_i‖², with its IQR where shown. Span ranks are n − 1 in every
pair.

**Designation (A7).** The primary model is the component with the largest median fraction, and the
secondary is the second-largest:

| dataset | primary model | secondary model |
|---|---|---|
| Jorstad | random direction (c) | identity axis (a) |
| HMBA | random direction (c) | direction change (b) |
| TS | random direction (c) | identity axis (a) |

Both Jorstad pairs give the same designation as the pool.

**G6's own clauses, reported only (A7 supersedes them).** Median (a)+(b) is below 0.7 everywhere.
Median (c) is ≥ 0.5 everywhere, so G6's second clause would have made random direction primary in
all three as well.

**Component magnitude vs metric divergence,** Spearman ρ per pair, in the order Procrustes, pearson,
spearman, euclidean, genestd, specificity:

| pair | (a) | (b) | (c) |
|---|---|---|---|
| Jorstad human–rhesus | 0.31, 0.87, 0.63, 0.58, −0.18, 0.34 | 0.47, 0.53, 0.23, 0.61, 0.04, 0.64 | 0.13, 0.78, 0.64, 0.70, −0.63, 0.10 |
| Jorstad human–marmoset | −0.18, 0.81, 0.75, 0.68, −0.49, 0.20 | 0.22, 0.52, 0.57, 0.58, −0.21, 0.31 | −0.09, 0.83, 0.86, 0.82, −0.69, 0.12 |
| HMBA human–macaque | 0.13, 0.69, 0.44, 0.63, −0.09, 0.09 | 0.59, 0.62, 0.51, 0.53, 0.00, 0.33 | 0.05, 0.78, 0.82, 0.47, −0.81, −0.40 |
| TS human–mouse | 0.25, 0.64, 0.66, 0.74, 0.11, 0.44 | 0.44, 0.24, 0.41, 0.18, −0.20, 0.37 | −0.10, 0.21, 0.28, 0.26, −0.76, −0.15 |

### Criterion 2 (A7)

> A7 (criterion 2 scoring). Candidates pre-named: primary spearman_dist, secondary
> pearson_dist_genestd. […] Criterion 2 is met if the primary candidate recovers the primary model
> at ≥ 0.7 and the secondary model at ≥ 0.5, in both HMBA and Jorstad, each against its own G6
> primary. Recovery = median over replicates at all cells, scored against m for identity-axis and
> against ‖δ_i‖ for direction-change and random-direction […]

| dataset (primary / secondary) | `spearman_dist` | `pearson_dist_genestd` | metrics passing |
|---|---|---|---|
| HMBA (random / direction change) | 0.819 / **0.197** → fails | 0.715 / 0.071 → fails | none |
| Jorstad (random / identity) | 0.929 / 0.688 → **passes** | 0.806 / −0.242 → fails | spearman_dist, euclidean |
| TS, reported only (random / identity) | 0.906 / 0.781 → passes | 0.826 / −0.654 → fails | spearman_dist |

**Verdict: criterion 2 is not met as pre-specified.**
- spearman_dist passes in Jorstad and fails in HMBA. HMBA's secondary model is direction change,
  which no metric recovers above 0.197 there.
- No metric passes in both new datasets, so there is no post-hoc candidate.
- TS passes. The scoping clause (TS fails where the new datasets pass) does not arise.

## G2: cross-arm concordance

`g2_cross_arm_concordance.py` → `g2_cross_arm_concordance.json` keeps each pair's per-type vectors.
Per-type divergence uses all six metrics on each comparison's shared set, with Procrustes re-fitted
there (matched n). Each cell below gives ρ, then the Fisher 95% CI in brackets, then the bootstrap
CI in braces. Matched n is in the first column.

| comparison (shared arm; n) | Procrustes | `spearman_dist` | `pearson_dist_genestd` | `pearson_dist` | `euclidean` | `pearson_dist_specificity` |
|---|---|---|---|---|---|---|
| human–rhesus vs chimp–rhesus (rhesus; 42) | +0.604 [0.351, 0.775] {0.326, 0.793} | +0.716 [0.513, 0.843] {0.498, 0.838} | +0.957 [0.918, 0.978] {0.884, 0.982} | +0.910 | +0.830 | +0.929 |
| human–rhesus vs gorilla–rhesus (rhesus; 42) | +0.700 [0.489, 0.834] {0.466, 0.855} | +0.848 [0.724, 0.919] {0.707, 0.916} | +0.940 [0.886, 0.969] {0.837, 0.979} | +0.911 | +0.860 | +0.928 |
| chimp–rhesus vs gorilla–rhesus (rhesus; 42) | +0.564 [0.296, 0.749] {0.241, 0.796} | +0.850 [0.727, 0.920] {0.703, 0.931} | +0.973 [0.948, 0.986] {0.918, 0.989} | +0.959 | +0.879 | +0.911 |
| human–marmoset vs chimp–marmoset (marmoset; 43) | +0.627 [0.386, 0.787] {0.356, 0.818} | +0.948 [0.902, 0.973] {0.882, 0.973} | +0.976 [0.954, 0.988] {0.933, 0.990} | +0.952 | +0.913 | +0.907 |
| human–marmoset vs gorilla–marmoset (marmoset; 43) | +0.507 [0.227, 0.710] {0.218, 0.725} | +0.905 [0.824, 0.949] {0.815, 0.950} | +0.989 [0.978, 0.994] {0.965, 0.994} | +0.952 | +0.876 | +0.936 |
| chimp–marmoset vs gorilla–marmoset (marmoset; 43) | +0.603 [0.354, 0.773] {0.352, 0.778} | +0.953 [0.911, 0.975] {0.892, 0.975} | +0.974 [0.951, 0.987] {0.928, 0.989} | +0.963 | +0.905 | +0.941 |
| human–rhesus vs chimp–marmoset (none; 39) | −0.063 [−0.388, 0.276] {−0.433, 0.311} | +0.444 [0.130, 0.677] {0.101, 0.723} | +0.908 [0.824, 0.953] {0.778, 0.966} | +0.858 | +0.795 | +0.825 |
| HMBA human–macaque vs human–marmoset (human; 50) | +0.707 [0.522, 0.829] {0.488, 0.844} | +0.867 [0.769, 0.925] {0.739, 0.941} | +0.931 [0.877, 0.962] {0.861, 0.964} | +0.881 | +0.831 | +0.927 |
| HMBA human–macaque vs macaque–marmoset (macaque; 50) | +0.547 [0.302, 0.725] {0.283, 0.732} | +0.831 [0.711, 0.904] {0.669, 0.931} | +0.872 [0.777, 0.928] {0.738, 0.948} | +0.754 | +0.649 | +0.838 |
| HMBA human–marmoset vs macaque–marmoset (marmoset; 50) | +0.557 [0.315, 0.731] {0.299, 0.737} | +0.930 [0.876, 0.961] {0.832, 0.976} | +0.937 [0.887, 0.965] {0.845, 0.977} | +0.886 | +0.796 | +0.886 |

The last three columns' CIs are in the JSON.

**Design medians over their three pairings:**

| design | Procrustes | `spearman_dist` | `pearson_dist_genestd` |
|---|---|---|---|
| rhesus trio (the plan's matched-depth trio) | 0.604 | 0.848 | 0.957 |
| marmoset trio | 0.603 | 0.948 | 0.976 |
| HMBA | 0.557 | 0.867 | 0.931 |

### Rule

> **Rule (fixed).** The Gate 1 profiles predict: gene-standardized and rank-correlation concordance
> high, Procrustes low.
> - Procrustes < 0.5 and (genestd ≥ 0.7 or spearman_dist ≥ 0.7) in the matched-depth Jorstad trio
>   and in HMBA → **prediction holds**; the Procrustes instability is not a pooled-atlas artefact.
> - Procrustes ≥ 0.8 in harmonized designs → **the Procrustes instability was a pooled-atlas
>   phenomenon** […]
> - Alignment-free concordance < 0.5 in the matched-depth trio → fine-grained divergence rankings
>   do not resolve even in the best available design […]
> - Mixed → tabulate, no verdict.

**Verdict: mixed; tabulated, no verdict.** The branches, one by one:
- The alignment-free half of the prediction holds in both designs: genestd 0.957 and 0.931,
  spearman_dist 0.848 and 0.867.
- The Procrustes half does not. Procrustes concordance is 0.604 in the rhesus trio and 0.557 in
  HMBA: above the 0.5 that "prediction holds" requires, and below the 0.8 of the pooled-atlas branch.
- The negative branch does not apply. The marmoset trio reads the same way.

The no-shared-arm check is reported without a rule:
- Procrustes concordance falls to −0.063.
- genestd stays at 0.908 and spearman_dist is 0.444.

## What part 1 decides, in the rules' own terms

- **Release criterion 1 (G1, first half): fails.** G1 reads "profiles are dataset-specific". The
  random-direction and identity-axis profiles, and the sign pattern, transfer to both new datasets.
  The direction-change profile does not transfer to either.
- **Release criterion 1 (G2, second half): no verdict.** G2 reads "mixed".
- **Release criterion 2 (A7): not met as pre-specified.** spearman_dist recovers each dataset's
  primary model, random direction, at 0.82 in HMBA and 0.93 in Jorstad. It recovers HMBA's secondary
  model, direction change, at 0.20, below 0.5. There is no post-hoc candidate.
- **G6's designation.** Real divergence is mostly out of the specificity span: 59–81% of ‖d_i‖².
  Random direction is the primary plant model in HMBA, Jorstad and TS alike.

Part 1 stops here, per the run order. G4, G5 and G3 have not run.
