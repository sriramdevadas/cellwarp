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
