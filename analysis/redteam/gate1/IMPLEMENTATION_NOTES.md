# Gate 1: implementation notes, fixed before any test was run

This file is committed with `../PLAN.md` (sections 1a–1f, verbatim) and the two adviser scripts
(verbatim), before any Gate 1 test was executed. It records (i) facts about the inputs, found by
reading file shapes, headers and cell counts, that force a departure from the plan's wording, and
(ii) the operational choices the plan leaves open. Nothing here was chosen after seeing a result.
Two things were run before this commit, and neither is a test: `pytest` (the plan's before-start
check, 195 passed), and the obs-only stage of `prep1d_primary_cells.py` (cell selection and a
donor-by-type count table for 1d; no expression values read).

## Environment

- `.venv` (Python 3.12.13, Homebrew) with `pip install -e ".[lock,dev]"`, which gives the
  manuscript's pins (numpy 2.4.3, scipy 1.17.1, scikit-learn 1.8.0, pandas 2.3.3,
  statsmodels 0.14.6, anndata 0.12.10, scanpy 1.12, cellxgene-census 1.17.0, tiledbsoma 2.3.0).
  The manuscript records Python 3.12.12; the interpreter here is one patch release later.
- Every script runs from the repo root with `.venv/bin/python`. Seed 42 unless stated.
- The two verbatim adviser scripts write their JSON to the working directory (the repo root).
  Each JSON is moved next to its script after the run and is not otherwise changed.
- Work is on branch `redteam-gate1`, branched from `main` at `adc9e09`.

## Facts about the inputs that depart from the plan's wording

1. **Test 1b's primary centroids are the 6-type files.** `output/phase2/centroids_human.csv` and
   `centroids_mouse.csv` are 6 × 16,959 (B cell, CD4 T, CD8 T, endothelial, hepatocyte,
   macrophage), not 35 types. Both have ENSG columns, so the script's ENSMUSG mapping never runs.
   Both are tracked in git, not gitignored. The 35-type gene-space centroids are
   `output/phase2/scaled_35types/centroids_{human,mouse}_35.csv`: 35 × 16,959, ENSG columns in
   both, also tracked. Procedure: run the pre-registered script verbatim first and record it
   against the plan's three input checks (it cannot pass check 2 or 3). Then change only the two
   paths in `load_primary()` to the 35-type files and run again. The verbatim run's JSON is kept as
   `gate1_genespace_concordance_results_verbatim6type.json` and is not interpreted.
2. **No pan-Census gene-space centroids exist locally.** `analysis/census_replication/02_run_replication.py`
   computes them in memory from `analysis/census_replication/h5ad_cache/`. That directory is
   gitignored and absent from both local clones, and the script writes only residual tables. The
   fourth 1b pair is therefore not added, and the centroids are not regenerated.
3. **Most `ranking_comparison.csv` files carry projected primary residuals, not matched-n reruns.**
   Their primary column equals the 35-type residuals in `residuals_ranked.csv`. Only
   `analysis/harmonized_replication/` Level 0 (`harmonized_residuals_primary_level0.csv`: primary
   re-fit on CellHint's 15 matched types) is a matched-n rerun. 1c tabulates what is deposited and
   says which kind each value is. It does not recompute the missing matched-n values.
4. **The deposited simulation grid used 100 replicates per condition.** That is more than 20, not
   fewer: `N_REPS = 100` in `analysis/simulation_study/simulation_study.py`, and the Fig 4C legend
   says "median of 100 replicates". Test 1e therefore runs the deposited seeds for 100 replicates
   (`seed = rep + 30_000 + n_cells * 100`, rep 0–99). The pre-specified 20-replicate design is reps
   0–19 of those. The rule is applied to the 20-replicate subset as specified, and separately,
   labelled, to all 100.
5. **The Phase-1 cells are not on this machine.** The primary's cell-level checkpoint
   (`data/phase2_scaled/human_scaled.h5ad`, from `scripts/08_scaled_procrustes.py`) is gitignored
   and absent. `scripts/08`'s all-cells pull peaks near 64 GiB, and this machine has 24 GiB.
   `prep1d_primary_cells.py` rebuilds the same cells another way. It reads obs only from Census
   2025-11-08, using the same filter and the same read call as `get_anndata`, so the row order is
   the same. It then applies the repo's own `subsample_per_cell_type(2000, seed 42)`, fetches raw
   counts for the selected cells over the 16,959 orthologs, and normalises as `scripts/08` does
   (CP10K over those genes, then log1p). The obs stage selected 62,708 cells across 24 donors:
   58,280 10x and 4,428 Smart-seq2/3, i.e. 93.0% / 7.0%. The manuscript's Methods give 62,708
   cells and 93.0% / 7.0%. The primary used all assays, so 1d uses this full set, not a 10x-only
   subset. No per-cell QC filter runs in `scripts/08` beyond Census's own, so "Phase-1 QC'd" adds
   nothing to this set. **Gate:** the 35 centroids recomputed from these cells must match
   `output/phase2/scaled_35types/centroids_human_35.csv` to max |Δ| ≤ 1e-5. If they do not, 1d is
   run on the rebuilt set and reported as not the exact primary set.

## Operational choices where the plan leaves latitude

**1a.** Run verbatim. "Differs beyond the third decimal" means the script's value, rounded to
three decimals, differs from the plan's table entry. On any difference: stop and report.

**1b.**
- "95% CI excludes zero" uses the Fisher-z interval the script computes. That interval has the
  same form (SE 1.06/√(n−3)) as the deposited Procrustes CIs in
  `analysis/ranking_replication/cross_atlas_ci_results.json`, so the comparison is like for like.
  The bootstrap interval is reported beside it, and any disagreement between the two is stated.
- The rule is evaluated separately for each primary metric (`pearson_dist`, `pearson_dist_genestd`).
  Only a CI lying entirely above zero counts toward the ≥ 2-of-3 condition, because the question
  is reproducibility. A CI entirely below zero is reported separately.
- The within-atlas rule (ρ < 0.5) is applied to `pearson_dist`, the field-standard expression
  correlation. `pearson_dist_genestd` is reported alongside.

**1c.** Values are read from the deposited JSON/CSV files. A read-back check confirms that the
Spearman ρ of each CSV's two columns equals the stored ρ. CIs are copied from
`cross_atlas_ci_results.json` where deposited, and marked "not deposited" otherwise.

**1f.**
- Comparisons, each with residual magnitudes from its own run (so no rank fallback is needed):
  - primary: `residuals_ranked.csv`, 35 types
  - Sun2023: `sun2023_residual`, 15 types
  - PanSci: `pansci_residual`, 16 types
  - CellHint Level 0: `harmonized_residuals_cellhint_level0.csv`, 15 types
  - pan-Census: `replication_residuals.csv`, 22 types
- z-score within each comparison over all of its own types (SD with ddof = 1). rank/n is reported
  as a sensitivity. The analysis set is the types present in ≥ 3 comparisons.
- ICC comes from statsmodels MixedLM, `z ~ 1`, one constant group, variance components
  `C(type)` and `C(atlas)`, REML. ICC = var(type) / (var(type) + var(resid)). The 95% CI is the
  percentile interval over 2,000 bootstrap resamples of types (seed 42). A type drawn twice
  enters as two types. Failed fits are counted and excluded. An ANOVA ICC(1), with type as the
  factor, is reported as a cross-check.
- Kendall's W uses the complete block: types present in all five comparisons. p comes from 10,000
  within-atlas permutations (seed 42), with the χ² approximation also shown.
- Leave-one-atlas-out: for held-out atlas j, the consensus is the mean z over the other
  comparisons in which each type appears, on the analysis types present in j. Single-atlas ρ(i, j)
  is computed on types shared by i and j. "Consensus beats the best single atlas" means
  ρ(consensus, j) > max_i ρ(i, j) for ≥ 3 of the 5 held-out atlases. "Consensus does no better
  than the median single atlas" means ρ(consensus, j) ≤ median_i ρ(i, j) for ≥ 3 of the 5.
- Top-set overlap: within each comparison, the top set is the round(n_j/4) types with the highest
  z among the analysis types present in it. The statistic is the number of types in the top set in
  ≥ 3 of the comparisons they appear in. The null draws random top sets of the same sizes within
  each comparison, 10,000 times (seed 42), with p = (#null ≥ obs + 1)/10,001. "ICC ≈ 0" in the
  third rule means the ICC's 95% CI includes 0.

**1e.** The deposited `simulation_study.py` is exec'd unmodified in a namespace, as its own
`sweep_spread.py` and `paired_signal.py` do, and its `run_single` is called. The grid is the
deposited `RECOVERY_SIGNALS` [0.5, 1, 1.5, 2, 3, 5, 10] plus the calibrated signal
3.683416443528231 (the value `calibrate()` returns, deposited as 3.683), across the deposited
`RECOVERY_N_CELLS` [50, 200, 500, 2000], with n_types 35. For each signal and cell count the
script reports the median and IQR (numpy linear percentiles). The largest decline is the maximum
of median(a) − median(b) over cell counts a < b, floored at 0. It "exceeds the replicate IQR" if
it exceeds the smallest of the four IQRs in that row. Both rules are evaluated on the three rows
the plan names (3.0, 3.68, 5.0); all rows are reported. A faithfulness check compares the rerun's
mean ρ for the seven deposited signals with `simulation_results.json`.

**1d.**
- The split puts 12 of the 24 donors in each half, drawn uniformly at random and rejection-sampled
  until every type has ≥ 100 cells in each half. Draws come from one RNG seeded 42, skipping
  repeats, until there are 20 distinct partitions (replicates 0–19). The donor table shows every
  type splittable on its own, and about 4% of balanced partitions satisfy all 35 types at once, so
  no type is expected to be dropped. Any drop is reported.
- The plant draw is made once per replicate:
  - Weights: z ~ N(0, 1) per type, m = exp(1.0·z), then m divided by its mean. This is the
    deposited `RIGIDITY_SPREAD = 1.0` and mean normalisation of `generate_centroids`.
  - Random direction: u_i ~ N(0, I) over the 16,959 genes, scaled to unit length, and
    δ_i = s·m_i·u_i.
  - Identity axis: δ_i = s·m_i·(c^A_i − ḡ^A). Here c^A_i is type i's centroid over all of half A's
    cells, and ḡ^A is the unweighted mean of the 35 A centroids.
  - Both plant models use the same split, m and cell subsamples within a replicate.
- δ_i is added after log1p CP10K to every B cell of type i, with no clipping. The centroid is a
  cell mean, so the planted B centroid equals the unplanted one plus δ_i. The code plants at the
  centroid and asserts this identity once against explicit cell-level addition.
- The pipeline is the repo's own code:
  - centroids are means of log1p CP10K over the cells in use;
  - joint PCA is `pca_reduce_centroids(A, B_planted)` (95% rule);
  - `procrustes_align(A_pca, B_pca)` runs with A as reference and planted B as target;
  - residual_i = ‖aligned_target_i − centered_reference_i‖;
  - obs/null = observed distance / median of `permutation_test(A_pca, B_pca, 1000, seed=42)`,
    the paper's definition ("observed distance / median permuted distance").
- Calibration is per replicate and per plant model, at the full-cell level. That is all cells in
  each half, which the primary's ≤ 2,000 cap bounds: the nominal "2,000" level. The scale s starts
  at 0.01 and doubles until obs/null ≥ 0.52, then bisection runs until |obs/null − 0.52| ≤ 0.002
  (at most 40 steps). A replicate that cannot land in 0.52 ± 0.02 is flagged and reported, and is
  run at the scale closest to 0.52. That happens if the unplanted pair already exceeds 0.54, or if
  obs/null never reaches 0.50 by s = 1e4. The replicate's s is then held fixed across cell levels,
  as the deposited simulation holds its signal fixed across cell counts. The obs/null of the
  unplanted A-vs-B pair (s = 0) is reported.
- Cell levels are n ∈ {100, 250, 500, 1000, 2000} per type per half. Subsamples are nested: one
  random permutation per type and half per replicate, and level n takes the first min(n,
  available) cells. The primary's cap is applied before the split, so a half holds fewer than
  2,000 cells of most types, and effective counts are reported per level.
- Recovery is Spearman(Procrustes residual, m). The same is computed for `pearson_dist` and
  `pearson_dist_genestd` from the 1b module's `divergences()`, on the same A and planted-B
  centroids. Also recorded, with no rule attached: obs/null at every level, and Spearman against
  ‖δ_i‖.
- Reporting gives the median and IQR over the 20 replicates, with every replicate value in the
  JSON. The rules are applied per plant model:
  - The ceiling rule uses median Procrustes recovery at the nominal 2,000 level.
  - The more-cells rule uses median(2000) − median(100) > 0.10.
  - The method rule asks whether median(alignment-free) − median(Procrustes) > 0.15 at the nominal
    2,000 level, for each alignment-free metric. Differences at every level are reported.
