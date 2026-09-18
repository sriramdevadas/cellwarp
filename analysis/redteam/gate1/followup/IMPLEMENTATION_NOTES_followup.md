# Gate 1 follow-up: implementation notes, fixed before any check was run

Committed with sections V1–V8 appended verbatim to `../../PLAN.md`, before any V-check ran. Two
data-preparation steps ran before this commit; neither is a check:
- the obs-only stage of `prepV2_tms_cells.py`, which selected TMS cells without reading expression
  values;
- the start of that script's expression fetch, which is still running.

Same environment as Gate 1 (`.venv`, unchanged), so there is no new `env.txt`. Seed 42 unless
stated. Scripts run from the repo root. Outputs go to this folder.

## Facts about the inputs that depart from the prompt's wording

1. **1d's unplanted obs/null.** The prompt gives 0.372 at 100 cells and, in V6, 0.380 at all
   cells. The 1d JSON gives medians of 0.393 at 100 cells and 0.391 at all cells (means 0.392 and
   0.391; ranges 0.369–0.427 and 0.365–0.416). V6's rule uses "≈ 0.39", which the JSON supports;
   the JSON values are the ones used.
2. **V1(c) cannot be computed.** Neither MALAT1 nor NEAT1 is among the 16,959 one-to-one
   orthologs, so no centroid in either arm contains them. The fraction is absent in both arms, and
   V1's rule is evaluated on (a) and (b).
3. **V2(3) needs TMS cells with donor IDs; they are not on this machine.** `prepV2_tms_cells.py`
   rebuilds them as `../prep1d_primary_cells.py` did for human cells. Its obs stage selected
   59,745 cells from 43 donors, 67.0% 10x 3′ v2 and 33.0% Smart-seq2. The manuscript's Methods give
   59,745 cells and 33.0% Smart-seq2. Gate: the 35 recomputed centroids must match
   `centroids_mouse_35.csv` to max |Δ| ≤ 1e-5. If the gate fails, V2(3) is run on the rebuilt set
   and reported as not the exact set.
4. **pan-Census can be rerun for V8.** A matched-n rerun re-fits only the primary side: the
   deposited TS and TMS centroids restricted to the 22 matched types. The pan-Census side is the
   deposited `replication_residuals.csv`. The missing `h5ad_cache/` would be needed only to rebuild
   that side, which V8 does not do. pan-Census is therefore included, labelled as beyond the letter
   of V8.
5. **V5.** Every statistic V5 asks for is already in `../test1f_atlas_variance.json`:
   - Kendall's W on the 12-type complete block;
   - the top-set overlap;
   - the ICC under both optimizers;
   - the ICC with rank/n as input.

   V5 re-reports them from that file. It adds one thing 1f did not compute: W over all 17 1f
   analysis types, an incomplete block.
6. **V4(1).** 1d calibrated once per replicate and plant model, at the full level. The obs/null at
   other cell counts comes from holding that scale fixed; it is not a separate calibration. V4
   reports both.

## Operational choices

**Run order.** V1, V5, V2, V8, V3, V6, V7, V4, as specified. V2 needs the TMS fetch. If the fetch
has not finished when V5 completes, V8 and V3 (which need no cells) run before V2, and the change is
recorded.

**V1.**
- The pair is the PanSci replication pair (TS human × PanSci mouse, 16 matched types, all 16,959
  genes, as in 1b). pearson_dist comes from 1b's `divergences(Hs, Rs)` for that pair.
- Fraction per type and arm = Σ over the gene set of centroid values / Σ over all 16,959 genes, on
  the centroids as deposited (mean log1p CP10K in both arms; PanSci's library size is over all its
  genes, the primary's over the orthologs).
- Gene sets:
  - (a) mitochondrially encoded: human symbol starts with `MT-`, 13 genes;
  - (b) ribosomal protein: the repo's own definition, from
    `analysis/sensitivity_analyses/layer1_exclusion.py` (`^(RPL|RPS|Rpl|Rps)\d` on the human or
    mouse symbol).
- Arm difference = PanSci fraction − TS fraction, signed. Correlation is Spearman over the 16
  types.

**V2.**
- (1) The per-type gene-standardized Pearson r is 1 − `pearson_dist_genestd` from 1b's
  `divergences(original, replacement)` on the pair's matched types, standardized across the stacked
  matched centroids. The original arm is the deposited TMS centroid (Sun, PanSci) or TS centroid
  (CellHint).
- (2) The pipeline is `pca_reduce_centroids(original, replacement)` (original as reference),
  `procrustes_align`, then `permutation_test(10,000, seed 42)`. obs/null = distance / null median.
- (3) Sham, for Sun and PanSci:
  - TMS donors are split at random into 21 and 22. A split is kept only if every type in the
    pair's matched set has ≥ 100 cells in each half; 10 distinct splits come from one RNG seeded 42.
  - Sham original arm = centroids of TMS half A; sham replacement = half B (log1p CP10K means over
    the 16,959 genes). Using disjoint halves avoids shared cells.
  - The human arm is the deposited TS centroids.
- (3) Sham, for CellHint, which replaces the human arm: the analogous split is of TS donors. The
  plan names TMS; this is the human counterpart. It uses 1d's first 10 donor partitions (12/12,
  ≥ 100 cells per type per half), with the deposited TMS centroids as the mouse arm.
- (3) "Exactly as 1b": genestd concordance = Spearman over the matched types between
  `divergences(·, half A)` and `divergences(·, half B)`. Procrustes concordance = Spearman between
  the residual vectors of the matched-n pipeline run on each half. Report the median and range over
  the 10 splits.
- **Rule**, per pair:
  - "within 0.10" means |real genestd concordance (1b: 0.657, 0.753, 0.932) − sham median| ≤ 0.10;
  - "differ substantially" means obs/null(2) > 0.3;
  - "near-identical" means obs/null(2) < 0.15 or median per-type r > 0.98;
  - otherwise the rule is silent.
  - The Procrustes numbers are context. Real values are the deposited projected ones plus V8's
    matched-n ones.

**V3.**
- Cells per type: primary selection counts (≤ 2,000), human from the TS selection and mouse from
  the TMS selection, and their minimum.
- Specificity norm: per species, z = (c − mean over the 35 types) / SD (ddof 0) per gene, with genes
  of SD 0 excluded; the norm is ‖z‖₂.
- NN distance: the minimum Euclidean distance to another type's centroid over the 16,959 genes, per
  species.
- Detection rate: the fraction of genes with centroid > 0, per arm.
- Metrics on the primary pair (35 types): 1b's `divergences(H, M)` gives pearson_dist,
  pearson_dist_genestd, pearson_dist_specificity and euclidean. The deposited Procrustes residual
  is added.
- Partial correlation for metric M: Pearson r between the residuals of rank(M) and
  rank(genestd), each after OLS (with intercept) on the ranks of the specificity norm (h),
  specificity norm (m) and min cells.
- Adjusted concordance, per pair on its matched types:
  - both the primary-pair and the replication-pair genestd (computed as in 1b) are rank-residualized
    on the same three covariates, taken from the primary arms and restricted to the matched types;
  - the adjusted concordance is the Spearman of the two residual vectors;
  - the Fisher CI uses SE 1.06/√(n − 6), i.e. n − 3 minus 3 for the three covariates.
- **Rule.**
  - Condition A: max |ρ(genestd, X)| > 0.6 over X ∈ {spec norm h, spec norm m, cells h, cells m,
    cells min}.
  - The adjusted concordance is summarized by the median over the three pairs; per-pair values are
    reported.
  - "Reproducible but confounded" if A holds and the median is < 0.4.
  - "Reproducible and not explained by distinctiveness or cell count" if the median is > 0.5.
  - Otherwise the rule is silent.

**V4.**
- It reuses 1d's module (`pipeline`, `draw_splits`, `calibrate`), seeds and draws, so the
  random-direction and identity-axis runs at all 5 levels reproduce 1d. Gate: the per-replicate ρ
  for 1d's three metrics must equal the 1d JSON to 1e-12.
- Metrics: Procrustes plus all five 1b metrics.
- Retained per type and replicate:
  - m_i and ‖δ_i‖;
  - PCA retention, ‖W δ_i‖ / ‖δ_i‖, where W holds the components retained by the joint PCA fitted
    on (A, planted B) at the full level;
  - the residual and every metric's divergence.
- No-plant control, per replicate, all cells: the unplanted A vs B. Its recovery is Spearman(each
  metric, the replicate's unapplied m). Also reported per replicate: ρ(unplanted Procrustes
  residuals, planted random-direction Procrustes residuals at the full level).
- Direction change, all cells only:
  - v_i = c^A_i − ḡ^A, as in 1d.
  - Q is an orthonormal basis of span{v_i}, from an SVD keeping singular values > 1e-10 × max.
  - r_i = Q z / ‖z‖, with z ~ N(0, I) drawn from `default_rng([42, r, 3])`, a separate stream so
    1d's draws are unchanged.
  - a_i(s) = min(1, s·m_i / max m), with the same m as 1d's replicate r.
  - v_i′ = ‖v_i‖ · normalize((1 − a_i) v_i + a_i r_i), and δ_i = v_i′ − v_i is added to every B cell
    of type i.
  - s is found by bisection on [0, max m / min m] to obs/null 0.52 ± 0.002. It is flagged if the
    bracket does not straddle 0.52.
  - Recovery is Spearman(metric, m). Recovery against a_i and ‖δ_i‖ is recorded without a rule.
- **Rule**: no verdict on the manuscript. If the median random-direction PCA retention is < 0.10,
  a line headed "Follow-up annotation (V4)" is added under RESULTS.md's 1d verdict.

**V5.**
- Read from `../test1f_atlas_variance.json`.
- Added: W over the 17 analysis types as (1 + (m − 1)·r̄) / m, where r̄ is the mean pairwise
  Spearman over atlas pairs on their shared types. Its p comes from 10,000 within-atlas
  permutations, seed 42.
- The verdict is stated as "ICC ≈ 0, upper bound X" for each estimator and input.

**V6.**
- Tissue is Census `tissue`: 74 levels in the TS primary set, the finer field. `tissue_general`
  L1 is also reported in (1).
- (1) For 1d's 20 partitions, per type: the tissue fraction vectors of halves A and B, and
  L1 = Σ|pA − pB|, which runs 0–2. Report the median over types and splits.
- (2) Tissue-stratified split, seeds 0–19, `default_rng([42, s, 6])`: within each (type, tissue)
  stratum, a random permutation puts ⌊n/2⌋ cells in A and the rest in B; a coin decides which half
  gets an odd cell. Then 1d's `pipeline` computes the unplanted obs/null on all cells (1,000
  permutations, as in 1d). Report the median, range and PCA k.
- (3) Draw 200 random 12/12 donor assignments, seed 42. An assignment is eligible only if every
  type has ≥ 100 cells per half, as in 1d. Keep the one with the minimum summed per-type `tissue`
  L1 and compute its obs/null as in (2).
- **Rule.**
  - (2) median ≤ 0.20 while the donor split is ≈ 0.39 (1d: 0.391): the floor is composition.
  - (2) median ≥ 0.30: the floor is not composition; recorded as unexplained.
  - In between, the rule is silent.
  - The excess (0.52 − floor) / (1 − floor) is reported for the 1d donor floor, (2) and (3).

**V7.**
- For 1d's 20 partitions: human centroids from all cells of half A, then of half B; the mouse arm is
  the deposited `centroids_mouse_35.csv`.
- Procrustes: 1d's `pipeline(H_half, M)`, which re-fits the joint PCA. Also 1b's
  `divergences(H_half, M)` for pearson_dist and pearson_dist_genestd.
- Concordance = Spearman(A-based, B-based) over the 35 types. Report the median and IQR.
- The repeat uses V6(2)'s 20 tissue-stratified splits.
- The rule is read on the donor partitions:
  - Procrustes median ≥ 0.90: "precise within an atlas" holds;
  - < 0.75: the claim must be qualified;
  - otherwise the rule is silent;
  - "method-specific too" if an alignment-free median exceeds the Procrustes median by > 0.15.
- Per-type vectors are retained for every split and half.

**V8.**
- Gate first: reproduce CellHint Level 0 from the deposited centroids with
  `harmonized_replication.run_procrustes_pipeline`'s steps (`pca_reduce_centroids` at 0.95, then
  `procrustes_align`, then residual norms). The primary residuals must equal
  `harmonized_residuals_primary_level0.csv` to 1e-9, and ρ against the CellHint Level-0 residuals
  must be −0.139.
- Then run Sun 2023 (15 types), PanSci (16) and pan-Census (22; see fact 4). The other side is the
  deposited `sun2023_residual`, `pansci_residual` or `replication_residuals.csv`.
- Report the Fisher CI with SE 1.06/√(n − 3), next to the projected value and the shift.
