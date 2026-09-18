# Gate 1 red-team: results

**Pre-registration.** Commit `a00f887`, "redteam: pre-specified Gate 1 plan", made 2026-09-18
13:30:42 −0400 before any test ran. It holds:
- `analysis/redteam/PLAN.md`: sections 1a–1f, verbatim;
- the two adviser scripts, verbatim;
- `IMPLEMENTATION_NOTES.md`: facts about the inputs and every operational choice, fixed before
  running;
- `prep1d_primary_cells.py`: its obs-only stage had run, selecting cells without reading any
  expression values.

This file and the outputs are in the second commit. Both are on branch `redteam-gate1`, cut from
`main` at `adc9e09`.

**Environment.** `.venv`, Python 3.12.13, `pip install -e ".[lock,dev]"`: numpy 2.4.3,
scipy 1.17.1, scikit-learn 1.8.0, pandas 2.3.3, statsmodels 0.14.6, anndata 0.12.10, scanpy 1.12,
cellxgene-census 1.17.0, tiledbsoma 2.3.0. The full freeze is in `env.txt`.

**pytest.**
- Before starting: `195 passed in 15.93s`
- After finishing: `195 passed in 1.80s`

## Deviations from the plan, recorded as they arose

1. **1b input paths.** The pre-registered script reads `output/phase2/centroids_{human,mouse}.csv`.
   These are the 6-type centroids (6 × 16,959), not 35 types. They are tracked in git, and both
   have ENSG columns. Run verbatim, the script fails input checks 2 and 3 (6 labels; matched
   n = 6/6/6). That output is kept as `gate1_genespace_concordance_results_verbatim6type.json` and
   is not interpreted. Only the two paths in `load_primary()` were then changed, to
   `output/phase2/scaled_35types/centroids_{human,mouse}_35.csv`; all three checks pass on those
   files. The diff between the two commits shows the change.
2. **1b fourth pair not added.** No pan-Census gene-space centroids exist on this machine.
   `analysis/census_replication/02_run_replication.py` builds them in memory from a gitignored
   `h5ad_cache/`, which is absent, and writes only residual tables. They were not regenerated.
3. **1c.** Of the deposited cross-atlas Procrustes concordances, only CellHint Level 0 is a
   matched-n rerun. The others use the 35-type fit's residuals restricted to the matched types
   ("projected"). See the 1c table.
4. **1e replicates.** The plan says 20 replicates "(the deposited grid used fewer)". The deposited
   grid used 100 (`N_REPS = 100`; Fig 4C legend, "median of 100 replicates"). The deposited 100
   seeds were run; reps 0–19 are the pre-specified 20-replicate design. The rule is applied to
   both. Every replicate value is in the JSON.
5. **1f optimizer.** statsmodels' default optimizer (L-BFGS) stops short of the REML maximum when
   var(type) sits at the boundary. The first fit, with default settings, reported
   `converged=False` at ICC 0.033. That fit was seen before this change.
   - The script now fits L-BFGS, Powell and Nelder-Mead, and keeps the converged fit with the
     highest REML log-likelihood.
   - At the full data that fit is var(type) = 0 (REML log-likelihood −104.98). L-BFGS converges to
     −105.69.
   - L-BFGS alone is kept as a labelled sensitivity. It changes the reading, as reported under 1f.
6. **1d data.** The primary's cell-level data are not on this machine. `prep1d_primary_cells.py`
   rebuilt them from CELLxGENE Census 2025-11-08 using the repo's own selection code, and they
   were gated against the deposited centroids; see 1d. The worker count and TileDB buffer sizes
   used for the fetch change speed only, not the data read.
7. **Housekeeping.**
   - The two verbatim scripts write their JSON into the working directory (the repo root). Each
     file was moved next to its script unchanged.
   - `test1c_procrustes_baseline.py` first used a 1e-6 threshold to tell projected from rerun
     residuals. That misclassified four files, which carry the 35-type vector from a numerically
     distinct run (max |Δ| 7.1e-6, identical ranks). It was set to 1e-3 before any 1c number was
     recorded.
   - Work is on a branch rather than `main`.
8. **Erratum to IMPLEMENTATION_NOTES.md, fact 5.** It gives the assay split as "93.0% / 7.0%".
   The counts it quotes, 58,280 10x and 4,428 Smart-seq2/3 of 62,708, are 92.9% / 7.1%. The
   pre-registered file is left as committed.

## Test 1a: type-set dependence of Procrustes residual rankings

> **Reading rule (fixed):** median Procrustes subset ρ ≥ 0.9 at k = 15–20 →
> type-set dependence cannot account for cross-atlas ρ ≈ 0; ≤ 0.6 → a large
> share of the instability may be internal to the method; in between →
> inconclusive on its own, 1b decides. (The adviser's run landed in between.)

**Reproduction gate.** Every number matches the adviser's run to three decimals
(`gate1_typeset_dependence_results.json`, seed 42, 500 subsets).

| quantity | expected | observed |
|---|---|---|
| faithfulness distance / ρ vs deposited ranking | 61.153 / 1.000 | 61.153 / 1.000 (max \|Δ\| 1.8e-14) |
| within-atlas ρ, Procrustes ~ translation-only / ~ corr-dist | 0.233 / 0.403 | 0.233 / 0.403 |
| subset-refit median ρ, Procrustes, k = 15 / 20 / 25 / 30 | 0.787 / 0.856 / 0.912 / 0.960 | 0.787 / 0.856 / 0.912 / 0.960 |
| subset-refit median ρ, corr-dist, k = 15 / 20 | 0.961 / 0.974 | 0.961 / 0.974 |
| exact replication sets (Sun / PanSci / CellHint), Procrustes | 0.879 / 0.882 / 0.814 | 0.879 / 0.882 / 0.814 |

**Subset refit.** Median [5th, 95th percentile] Spearman ρ between the full-set ranking restricted
to the subset and the ranking refitted on the subset:

| k | Procrustes | translation-only | corr-dist |
|---|---|---|---|
| 15 | 0.787 [0.568, 0.914] | 0.954 [0.825, 0.989] | 0.961 [0.886, 0.989] |
| 20 | 0.856 [0.690, 0.940] | 0.971 [0.905, 0.993] | 0.974 [0.931, 0.991] |
| 25 | 0.912 [0.828, 0.958] | 0.983 [0.951, 0.995] | 0.984 [0.964, 0.995] |
| 30 | 0.960 [0.909, 0.983] | 0.992 [0.972, 0.998] | 0.990 [0.980, 0.996] |

**Exact replication sets.** Procrustes / translation-only / corr-dist:
- Sun2023 (n = 15): 0.879 / 0.729 / 0.979
- PanSci (n = 16): 0.882 / 0.876 / 0.971
- CellHint (n = 15): 0.814 / 0.789 / 0.968

**Leave-one-out.** Procrustes median ρ 0.992; minimum 0.950, when hematopoietic stem cell is
dropped.

**Verdict:** the median Procrustes subset ρ is 0.787 at k = 15 and 0.856 at k = 20. That is in
between, so the test is **inconclusive on its own; 1b decides.**

## Test 1b: is the instability Procrustes-specific? (gene space)

> **Reading rule (fixed):**
> - If the alignment-free gene-space metrics (`pearson_dist` and
>   `pearson_dist_genestd` are primary; the others are sensitivity) give
>   cross-atlas ρ whose 95% CI excludes zero on two or more of the three
>   one-arm pairs, while the Procrustes values (deposited projected: +0.15,
>   +0.19, −0.39; matched-n values from 1c) do not, the cross-atlas instability
>   is substantially Procrustes-specific and the manuscript's negative claim
>   must be narrowed to the Procrustes residual.
> - If the alignment-free metrics are also near zero with CIs spanning zero, the
>   instability is metric-general; the claim stands and is strengthened.
> - Separately: report the within-atlas agreement between the field-standard
>   expression-correlation ranking and the Procrustes ranking on the 35 primary
>   types. If ρ < 0.5, "the divergence ranking" is metric-defined and the
>   manuscript should say so explicitly.

**Input checks** (`test1b_input_checks.json`):

| check | pre-registered files (6-type) | corrected files (35-type) |
|---|---|---|
| 1. mouse columns ENSMUSG or ENSG; shared genes | ENSG (the mapping never runs); 16,959 | ENSG (the mapping never runs); 16,959 |
| 2. row labels match `residuals_ranked.csv` (35) | no (6 rows) | yes (35) |
| 3. matched types Sun / PanSci / CellHint (expected 15 / 16 / 15) | 6 / 6 / 6 | 15 / 16 / 15 |

**Cross-atlas concordance.** Corrected run (`gate1_genespace_concordance_results.json`): Spearman ρ
between the primary pair and the replication pair on the same types and 16,959 genes. Each cell
gives ρ, then the Fisher-z 95% CI in brackets, then the type-bootstrap 95% CI in braces.

| pair (arm replaced) | n | Procrustes, projected (deposited) | Procrustes, matched-n (1c) | `pearson_dist` | `pearson_dist_genestd` |
|---|---|---|---|---|---|
| Sun2023 (mouse) | 15 | +0.146 [−0.424, 0.633] | not deposited | **+0.925** [0.771, 0.977] {0.718, 0.996} | **+0.657** [0.186, 0.883] {0.090, 0.989} |
| PanSci (mouse) | 16 | +0.194 [−0.362, 0.649] | not deposited | **−0.859** [−0.953, −0.612] {−0.973, −0.559} | **+0.753** [0.383, 0.915] {0.418, 0.886} |
| CellHint (human) | 15 | −0.386 [−0.764, 0.191]¹ | −0.139 [−0.629, 0.430] | +0.118 [−0.447, 0.616] {−0.550, 0.709} | **+0.932** [0.791, 0.979] {0.711, 0.989} |

Bold marks a CI that excludes zero. The Fisher and bootstrap intervals agree on exclusion in all six
cells of the primary metrics. ¹No CI is deposited for the projected CellHint value; this one is
computed from the deposited ρ and n with the deposit's own formula (Fisher z, SE 1.06/√(n−3)). The
deposited p is 0.156.

**Sensitivity metrics**, same format:

| pair | `spearman_dist` | `euclidean` | `pearson_dist_specificity` |
|---|---|---|---|
| Sun2023 | +0.775 [0.408, 0.926] {0.390, 0.974} | +0.868 [0.620, 0.958] {0.619, 0.966} | +0.496 [−0.055, 0.816] {−0.090, 0.917} |
| PanSci | −0.065 [−0.566, 0.471] {−0.613, 0.497} | −0.550 [−0.832, −0.042] {−0.890, 0.056} | +0.497 [−0.031, 0.808] {−0.065, 0.810} |
| CellHint | +0.346 [−0.234, 0.745] {−0.268, 0.758} | −0.011 [−0.544, 0.529] {−0.724, 0.596} | +0.386 [−0.191, 0.764] {−0.206, 0.826} |

**Within-atlas agreement** with the deposited Procrustes ranking, over the 35 primary types:

| metric | `pearson_dist` | `spearman_dist` | `euclidean` | `pearson_dist_genestd` | `pearson_dist_specificity` |
|---|---|---|---|---|---|
| ρ vs Procrustes | **0.160** | 0.524 | −0.011 | 0.155 | 0.434 |

Among the alignment-free metrics themselves, `pearson_dist` agrees with `spearman_dist` at 0.740,
with `pearson_dist_genestd` at 0.078, and with `pearson_dist_specificity` at 0.369.

**Verdict (cross-atlas), per primary metric.** Only a CI entirely above zero counts, as fixed in
IMPLEMENTATION_NOTES.md. Every Procrustes value's CI includes zero.
- **`pearson_dist_genestd`**: the CI excludes zero on 3 of 3 one-arm pairs. The first branch
  holds: **the cross-atlas instability is substantially Procrustes-specific, and the manuscript's
  negative claim must be narrowed to the Procrustes residual.**
- **`pearson_dist`**: read literally, the CI excludes zero on 2 of 3 pairs, but with opposite
  signs (+0.925 Sun2023, −0.859 PanSci), and CellHint spans zero. Under the pre-specified reading,
  1 of 3 counts. Neither branch holds: it is not ≥ 2 of 3 above zero, and not near zero with CIs
  spanning zero.

The two primary metrics therefore disagree. The rule is met on one and not on the other.

**Verdict (within-atlas):** ρ(`pearson_dist`, Procrustes) = 0.160 < 0.5, so **"the divergence
ranking" is metric-defined, and the manuscript should say so explicitly.**

Caveat, quoted from the script: "each replication replaces one arm only, exactly as in the paper;
the comparison is like-for-like with the deposited Procrustes numbers."

## Test 1c: Procrustes baseline at matched n (deposited files only)

`test1c_procrustes_baseline.json`. Values are read, not recomputed. "Kind" is read off the data:
- projected: the file's primary column equals the 35-type fit on the matched types (max |Δ|
  ≤ 7.1e-6, ρ = 1 with `residuals_ranked.csv`);
- matched-n rerun: the primary was re-fit on the matched types.

A read-back check confirms, for every row, that Spearman ρ of the file's two residual columns
equals the stored ρ.

| comparison | arms replaced | matched n | ρ (deposited) | primary residual kind | 95% CI (deposited) |
|---|---|---|---|---|---|
| Sun2023 | mouse | 15 | +0.146 | projected | [−0.424, 0.633] |
| PanSci | mouse | 16 | +0.194 | projected | [−0.362, 0.649] |
| CellHint | human | 15 | −0.386 | projected | not deposited |
| CellHint Level 0 | human | 15 | −0.139 | **matched-n rerun** | [−0.629, 0.430] |
| pan-Census | both | 22 | −0.053 | projected | [−0.485, 0.400] |
| MCA × HCA | both | 17 | +0.120 | projected | not deposited |

For reference only, since the plan asks for Level 0: CellHint fully harmonized (Level 2/3) gives
n = 12, ρ = −0.042.

The manuscript's four cross-atlas values (+0.15, +0.19, −0.05, −0.14; Results §4, S1 Text) are
three projected values and one matched-n rerun (CellHint Level 0). Deposited CIs are Fisher z,
SE 1.06/√(n−3) (`analysis/ranking_replication/cross_atlas_ci_results.json`).

**Verdict:** there is no rule for 1c. As tabulated, a matched-n rerun Procrustes concordance is
deposited only for CellHint (−0.139). Every deposited Procrustes CI includes zero.

## Test 1f: is there any type effect left once the atlas is accounted for?

> **Reading rule (fixed):**
> - ICC(type) CI includes 0 and the leave-one-out consensus does no better than
>   the median single atlas → no type-level divergence signal survives the
>   atlas in current data; the manuscript's negative claim should be stated in
>   these terms (variance-component form), and a hierarchical "fix" has nothing
>   to pool.
> - ICC(type) CI excludes 0 (any magnitude) or consensus beats the best single
>   atlas → there is poolable signal; report its size, and a consensus ranking
>   with intervals (not a point order) becomes a legitimate Gate 3 deliverable.
> - Top-set overlap above null with p < 0.05 while ICC ≈ 0 → the order is
>   unstable but membership of the most-divergent set is not; report sets, not
>   ranks.

`test1f_atlas_variance.json`.

**Inputs.** Five human–mouse comparisons:
- primary, 35 types;
- Sun2023, 15;
- PanSci, 16;
- CellHint Level 0, 15;
- pan-Census, 22.

Each contributes residual magnitudes from its own run, so no rank fallback was needed. The ranks
implied by those magnitudes equal the deposited `master_ranking_table.csv` ranks in all five.
Divergence is z-scored within each comparison. Seventeen types are present in ≥ 3 comparisons
(78 observations):
- B cell, CD4 T, CD8 T, T cell, endothelial, epithelial, fibroblast, granulocyte, hepatocyte;
- macrophage, monocyte, myeloid dendritic, myeloid leukocyte, NK, neutrophil, plasma cell,
  smooth muscle.

| quantity | value |
|---|---|
| ICC(type), REML, z scale | **0.000** (var(type) = 0, var(atlas) = 0, var(resid) = 0.846) |
| 95% bootstrap CI over types (2,000 resamples, 0 failed) | **[0.000, 0.112]** |
| ANOVA ICC(1), cross-check | −0.037 |
| ICC(type), rank/n scale (sensitivity) | 0.000 [0.000, 0.079] |
| Sensitivity: statsmodels' default L-BFGS alone, z scale | point 0.076; CI [0.0010, 0.114]; below the REML maximum in 1,911 of 2,000 resamples |
| Kendall's W, complete block (12 types × 5 comparisons) | W = 0.124; χ² p = 0.81; permutation p = 0.85 |
| Top-set overlap (top quartile = 4 per comparison) | observed 2 (hepatocyte, myeloid leukocyte); null mean 1.55 (SD 0.90); permutation p = 0.51 |

The complete block for W is B, CD4 T, CD8 T, T cell, endothelial, epithelial, fibroblast,
hepatocyte, macrophage, monocyte, plasma cell and smooth muscle.

**Leave-one-atlas-out.** "consensus" is ρ(consensus of the others, held-out); "best" and "median"
are over the single-atlas ρ(i, held-out).

| held-out | n | consensus | best single | median single | beats best | ≤ median |
|---|---|---|---|---|---|---|
| primary | 17 | −0.012 | +0.238 (pan-Census) | +0.168 | no | yes |
| Sun2023 | 15 | −0.089 | +0.146 (primary) | −0.026 | no | yes |
| PanSci | 15 | −0.225 | +0.189 (primary) | −0.186 | no | yes |
| CellHint L0 | 15 | −0.136 | +0.042 (Sun2023) | −0.131 | no | yes |
| pan-Census | 16 | +0.215 | +0.238 (primary) | −0.066 | no | no |

The consensus beats the best single atlas in 0 of 5 held-out comparisons, and is at or below the
median single atlas in 4 of 5.

**Verdict:** the ICC(type) CI includes 0 ([0.000, 0.112]), and the consensus does no better than
the median single atlas (4 of 5). So **no type-level divergence signal survives the atlas in
current data.** The manuscript's negative claim should be stated in variance-component form, and a
hierarchical "fix" has nothing to pool. The top-set branch does not apply (p = 0.51).

The reading depends on computing the REML estimate correctly. With statsmodels' default optimizer
alone, the CI's lower bound is 0.0010, which would read as "excludes 0 (any magnitude)". That
optimizer falls short of the REML maximum in 96% of resamples.

Caveats (PLAN.md): the comparisons share arms with the primary (not independent), the design is
unbalanced, and n is small.

## Test 1e: rerun the deposited simulation properly

> **Reading rule (fixed):** if the decline with cells is smaller than the
> replicate IQR at every signal level, the "plateau" is a flat line within noise
> and should be described as such. If recovery at 3.68 differs from the
> manuscript's stated 0.45 by more than the IQR, report the discrepancy.

`test1e_simulation_rerun.json`. The deposited `simulation_study.py` is exec'd unmodified; its
`run_single` runs with the deposited seeds. The grid is the 7 deposited signals plus 3.683416
(the calibrated value), × 50 / 200 / 500 / 2,000 cells, × 100 replicates.

**Faithfulness.** The rerun reproduces all 28 deposited per-condition means
(`simulation_results.json`) and the deposited 3.68 medians (`sweep_spread_results.json`, σ = 1.0)
with max |Δ| = 0.000.

Each cell below is median recovery ρ, with the replicate IQR in brackets.

**Pre-specified design: 20 replicates (reps 0–19).**

| signal | 50 | 200 | 500 | 2,000 | largest decline | smallest IQR | decline < IQR at every n |
|---|---|---|---|---|---|---|---|
| 3.0 | 0.396 [0.314] | 0.448 [0.189] | 0.347 [0.274] | 0.434 [0.202] | 0.101 (200→500) | 0.189 | yes |
| 3.68 | 0.424 [0.276] | 0.477 [0.197] | 0.404 [0.227] | 0.439 [0.255] | 0.074 (200→500) | 0.197 | yes |
| 5.0 | 0.440 [0.193] | 0.500 [0.196] | 0.399 [0.228] | 0.408 [0.210] | 0.100 (200→500) | 0.193 | yes |

**All 100 deposited replicates.**

| signal | 50 | 200 | 500 | 2,000 | largest decline | smallest IQR | decline < IQR at every n |
|---|---|---|---|---|---|---|---|
| 3.0 | 0.446 [0.240] | 0.422 [0.212] | 0.414 [0.239] | 0.421 [0.249] | 0.032 (50→500) | 0.212 | yes |
| 3.68 | 0.460 [0.209] | 0.449 [0.193] | 0.438 [0.211] | 0.435 [0.247] | 0.025 (50→2,000) | 0.193 | yes |
| 5.0 | 0.445 [0.194] | 0.429 [0.183] | 0.418 [0.223] | 0.400 [0.219] | 0.045 (50→2,000) | 0.183 | yes |

**3.68 against the stated 0.45**, as |median − 0.45| against the IQR at 50 / 200 / 500 / 2,000
cells:
- 20 replicates: 0.026 / 0.027 / 0.046 / 0.011, against IQRs 0.276 / 0.197 / 0.227 / 0.255;
- 100 replicates: 0.010 / 0.001 / 0.012 / 0.015, against IQRs 0.209 / 0.193 / 0.211 / 0.247.

None exceeds its IQR. The other five signal rows, at 100 replicates, are in the JSON: 0.5 and 1.0
are negative, 1.5 is about zero, 2.0 is 0.23–0.26, and 10.0 is 0.23–0.28.

**Verdict:** the decline is smaller than the replicate IQR at every signal level, under both the
20-replicate and the 100-replicate design. So **the "plateau" is a flat line within noise and
should be described as such.** Recovery at 3.68 does not differ from 0.45 by more than the IQR at
any cell count, so there is no discrepancy to report.

## Test 1d: semi-parametric plant-and-recover on real cells

> **Reading rule (fixed):**
> - Median recovery at 2,000 cells ≥ 0.80 → the toy ceiling of ≈ 0.45 is a
>   property of the toy model, and the manuscript's "resolution limit" loses its
>   simulation support; the annotation/composition explanation carries the
>   weight instead.
> - ≤ 0.55 → the ceiling replicates on real data.
> - In between → report as partial; no verdict.
> - If median recovery rises by > 0.10 from 100 to 2,000 cells, the "more cells
>   do not help" claim needs revision regardless of the level reached.
> - If the alignment-free metrics recover the planted ranking materially better
>   than the Procrustes residual (difference in median > 0.15), that is a
>   method-specific ceiling and must be reported as such.
>
> Caveat to record, not to argue with: a planted shift is one model of
> divergence; two plant models are run precisely so the conclusion does not
> rest on one.

`test1d_plant_recover.json` keeps every replicate value. `prep1d_primary_cells.json` records the
cell set and the gate.

**Cells.** The primary's exact Tabula Sapiens cell set, rebuilt from Census 2025-11-08 by
`prep1d_primary_cells.py`:
- 62,708 cells, 35 types, 24 donors;
- 58,280 10x (92.9%) and 4,428 Smart-seq2/3 (7.1%); the manuscript's Methods give 93.0% / 7.0%;
- all from dataset `53d208b0` (Tabula Sapiens, All Cells).

**Gate.** The 35 × 16,959 centroids recomputed from these cells match the deposited
`centroids_human_35.csv` to max |Δ| = 2.4e-7, against a tolerance of 1e-5. **Passed.**

**Fetch.** Raw counts were fetched per type, by up to 8 parallel processes. Several processes
failed on TileDB memory-budget caps the fetch script had set (since removed), and four were killed
when a supervising monitor expired. Each failed type was fetched again from scratch; a type is written only after
its single read completes.

**Split and calibration.**
- No type was dropped. The 20 distinct 12/12 donor partitions came from 508 draws.
- Planting at the centroid equals planting every cell to max |Δ| 4.0e-6.
- Without any plant, the A-vs-B obs/null (donor halves of one atlas) has median 0.391 at the full
  level (range 0.365–0.416), and 0.393 at 100 cells.
- All 20 replicates of both plant models calibrated to obs/null 0.518–0.522. That is 20 of 20
  inside 0.52 ± 0.02, every one with status "ok".
- Scale found for the random-direction plant: s median 9.04 (IQR 7.26–9.28, range 3.84–11.68).
  The planted ‖δ_i‖ = s·m_i, in log1p-CP10K units.
- Scale found for the identity-axis plant: s median 0.83 (IQR 0.41–1.13, range 0.21–4.48).
  Here δ_i = s·m_i·(c^A_i − ḡ^A).

**Effective cells per type per half.**
- At 100, 250 and 500: exactly n, except that granulocyte and myeloid leukocyte fall to 114 in one
  half in some splits.
- At the nominal 1,000: median 776 (A) and 983 (B).
- At the nominal 2,000, which is all cells of each half: median 776 (A) and 983 (B), maximum
  1,838. The primary's 2,000-cell cap is applied before the split.
- So "2,000 cells" here means all cells of each half, a median of roughly 800–1,000. No half
  reaches 2,000 for most types.

**Recovery.** Spearman ρ with the planted m, as median [q1, q3] over 20 replicates. The joint-PCA
k at the full level is 27–34 for the random-direction plant and 13–24 for the identity-axis plant.

*Random direction:*

| cells per type per half | Procrustes | `pearson_dist` | `pearson_dist_genestd` | obs/null |
|---|---|---|---|---|
| 100 | +0.205 [+0.151, +0.257] | +0.599 [+0.528, +0.677] | +0.806 [+0.755, +0.834] | 0.525 |
| 250 | +0.212 [+0.165, +0.291] | +0.594 [+0.524, +0.667] | +0.816 [+0.776, +0.865] | 0.520 |
| 500 | +0.232 [+0.191, +0.284] | +0.608 [+0.528, +0.667] | +0.818 [+0.778, +0.865] | 0.520 |
| 1,000 | +0.238 [+0.197, +0.285] | +0.605 [+0.519, +0.667] | +0.820 [+0.781, +0.867] | 0.520 |
| 2,000 (all) | **+0.237** [+0.197, +0.283] | **+0.605** [+0.515, +0.669] | **+0.826** [+0.779, +0.866] | 0.520 |

*Identity axis:*

| cells per type per half | Procrustes | `pearson_dist` | `pearson_dist_genestd` | obs/null |
|---|---|---|---|---|
| 100 | −0.360 [−0.437, −0.300] | +0.668 [+0.488, +0.743] | −0.424 [−0.509, −0.284] | 0.528 |
| 250 | −0.371 [−0.435, −0.308] | +0.681 [+0.491, +0.747] | −0.542 [−0.629, −0.425] | 0.521 |
| 500 | −0.381 [−0.436, −0.324] | +0.677 [+0.487, +0.754] | −0.616 [−0.713, −0.546] | 0.520 |
| 1,000 | −0.389 [−0.432, −0.327] | +0.674 [+0.482, +0.756] | −0.645 [−0.767, −0.550] | 0.520 |
| 2,000 (all) | **−0.393** [−0.435, −0.324] | **+0.675** [+0.479, +0.755] | **−0.654** [−0.783, −0.553] | 0.520 |

**Replicate ranges at the full level.**
- Random direction: Procrustes ρ is −0.041 to +0.457 (positive in 19 of 20). `pearson_dist` is
  0.148 to 0.804, and `pearson_dist_genestd` is 0.488 to 0.907.
- Identity axis: Procrustes ρ is −0.532 to −0.094 (negative in 20 of 20).

Against the planted displacement norm ‖δ_i‖ (recorded, no rule), Procrustes recovery is
identical to the table for the random-direction plant, since ‖δ_i‖ = s·m_i. For the
identity-axis plant it is −0.300 at 100 cells and −0.330 at the full level.

**Verdicts, per plant model.**
- **Ceiling.** Median Procrustes recovery at the nominal 2,000 cells is **+0.237 (random
  direction)** and **−0.393 (identity axis)**. Both are ≤ 0.55, so **the ceiling replicates on
  real data** under both models. Under the identity-axis model the recovery is negative in every
  replicate; the rule's categories do not distinguish sign.
- **More cells.** The rise from 100 to 2,000 is +0.032 (random) and −0.033 (identity). Neither
  exceeds 0.10, so the "more cells do not help" rule is **not triggered**. The range actually
  tested is 100 to all cells per half, a median of about 800–1,000.
- **Method.** For the random-direction plant, `pearson_dist` exceeds Procrustes by +0.367 and
  `pearson_dist_genestd` by +0.589 at the full level (+0.37 to +0.60 at every level), so **it is a
  method-specific ceiling and must be reported as such.** For the identity-axis plant,
  `pearson_dist` exceeds Procrustes by +1.068, so **it is a method-specific ceiling**;
  `pearson_dist_genestd` falls below Procrustes, by −0.261.

## What this means for the manuscript

Locations are sections of `docs/submission/plosone/manuscript_combined.txt`, with its line
numbers; the text file has no pages. No manuscript file was edited.

- "Per-type divergence rankings ... [are] not demonstrably correlated across atlases" (Abstract,
  l. 22; Results §4 ¶1, l. 91; Discussion ¶2, l. 120) is **narrowed** by 1b to the Procrustes
  residual. The per-gene-standardised expression correlation replicates on all three one-arm pairs
  (+0.66, +0.75, +0.93; every CI above zero). The plain expression correlation is sign-inconsistent
  (+0.93, −0.86, +0.12).
- Treating "the per-type divergence ranking" as a single quantity (Abstract, l. 22; Introduction
  ¶2, l. 35; Results §4 ¶1, l. 91) is **narrowed** by 1b. Over the 35 primary types the
  expression-correlation ranking agrees with the Procrustes ranking at ρ = 0.16, so the ranking is
  metric-defined and the text should say which metric it means.
- The four cross-atlas ρ (+0.15, +0.19, −0.05, −0.14; Results §4 ¶1, l. 91; S1 Text,
  "Cross-atlas ranking non-replication") are **supported** by 1c as deposited values: all four
  reproduce, and every CI includes zero. Only CellHint's −0.14 is a matched-n rerun; the other
  three are projected values, which the text does not say.
- "A divergence ranking reported from a single atlas pair is ... an atlas-specific observation"
  (Abstract, l. 22; Results §4 ¶4, l. 100) is **supported** by 1f for the Procrustes residual.
  ICC(type) = 0.000 [0.000, 0.112], and the leave-one-atlas-out consensus does no better than the
  median single atlas in 4 of 5. The rule asks that the claim be stated in this variance-component
  form.
- The Fig 4C legend's "whether that decline is noise ... cannot be judged from this panel"
  (l. 94), and the Methods simulation's "the small decline across that range is within the spread
  across replicates" (l. 172), are **supported** by 1e. With replicates kept, the largest decline
  is below the replicate IQR at every signal level: 0.025–0.045 against IQRs ≥ 0.18 over 100
  replicates, and 0.07–0.10 against IQRs ≥ 0.19 over the pre-specified 20. The plateau should be
  described as a flat line within noise.
- "In a simulation calibrated to the data, rank recovery peaks at ρ ≈ 0.45" (Abstract, l. 22;
  Results §4 ¶2, l. 96; Methods, l. 172) is **supported** by 1e as a property of the deposited toy
  model. The median is 0.435–0.460 at 3.68 across 50–2,000 cells, within one IQR of 0.45 at every
  cell count.
- The recovery ceiling read as a property of real atlases ("at the signal strength of the real
  atlases", Results §4 ¶2, l. 96; Fig 4C, l. 94; Discussion ¶2, l. 120) is **narrowed** by 1d to
  the Procrustes residual.
  - On real cells, Procrustes recovery is +0.24 (random-direction plant) and −0.39 (identity-axis
    plant), both at or below the rule's 0.55.
  - Alignment-free metrics on the same centroids recover +0.61 and +0.83 (random direction) and
    +0.68 (`pearson_dist`, identity axis). `pearson_dist_genestd` is −0.65 under the identity
    axis.
- "[Recovery] does not rise as more cells are sampled" (Abstract, l. 22; Results §4 ¶2, l. 96;
  Methods, l. 172) and "more cells do not resolve it" (Results §5, l. 110) are **supported** by 1e
  in the toy model. They are also supported by 1d on real cells: Procrustes recovery changes by
  +0.03 and −0.03 between 100 cells and all cells per half, against the rule's 0.10.
- "Sampling depth is not the binding constraint" and "not deeper sequencing" (Results §4 ¶2,
  l. 96; ¶4, l. 100; Discussion ¶2, l. 120) are **supported** by 1d over the range tested: 100
  cells up to all cells per half, a median of about 800–1,000. The primary's 2,000-cell cap comes
  before the split, so 2,000 cells per half was not tested.
