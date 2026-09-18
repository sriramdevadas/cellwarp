# Gate 2: implementation notes, fixed before any test was run

This file is committed together with `PLAN.md`'s Step 0 amendments ("redteam: Gate 2 Step 0
amendments"), before any of G1–G6 ran. It records:

- the adviser's Step 0 rulings, and how each is applied;
- the twelve Step 0 decisions, with those rulings applied;
- facts about the inputs, found by reading files, headers and metadata;
- every operational choice the plan and amendments leave open.

Nothing here was chosen after seeing a result. Four data-preparation steps ran before this commit.
None computes a test statistic.

| script | what it does | output |
|---|---|---|
| `prep0_regate_cells.py` | re-gates the Gate 1 cells | Step 0 |
| `prep2_fetch_nemo.sh` + `prep2_jorstad_nemo.py` | fetch and convert the NeMO release | `prep2_jorstad_nemo.json` |
| `prep3_typesets.py` | fixes every test's type set and donor partitions from cell metadata alone | `prep3_typesets.json` |

## Environment

- `.venv` is unchanged from Gate 1: `pip freeze` equals `../gate1/env.txt`.
- R 4.5.3 (Homebrew), with the Matrix package, is used only to read the NeMO `.RDS` files.
- Scripts run from the repo root. Seed 42 unless stated.
- Outputs go to this folder, one script and one JSON per test, with per-type vectors kept in every
  JSON. Cell-level data stay under `data/` (gitignored).

## The adviser's rulings, as applied

1. **NeMO download: approved; NeMO is the only source for all five Jorstad species.**
   - **Download.** 7.69 GB of matrices, fetched by `prep2_fetch_nemo.sh`.
   - **Release.** `https://data.nemoarchive.org/publication_release/Great_Ape_MTG_Analysis/` (raw
     reads: NeMO `dat-net1412`). The matrix and metadata files are dated 2023-08-02 (HTTP
     `Last-Modified`).
   - **md5s.** All 19 files are listed in `prep2_jorstad_nemo.json`. For example, `human_mat.RDS`
     is `4d12495c…3f058` and `rhesus_mat.RDS` is `6bba7882…04be`.
   - **Cells per species**, metadata rows vs matrix columns:

     | species | metadata rows | matrix columns |
     |---|---|---|
     | human | 156,285 | 157,508 |
     | chimpanzee | 112,929 | 113,268 |
     | gorilla | 139,945 | 140,373 |
     | rhesus | 89,136 | 89,695 |
     | marmoset | 75,861 | 76,873 |

     The extra columns (1,223, 339, 428, 559 and 1,012) are cells absent from the metadata, which
     the authors removed; they are not used.
   - **Against CELLxGENE.** Human, rhesus and marmoset metadata counts equal the CELLxGENE counts
     exactly (difference 0). Chimpanzee and gorilla are not on CELLxGENE. The CELLxGENE files are
     not used as data.
2. **G3 downloads: approved** (Sun2023, 1.6 GB; the CellHint pull from Census). Order:
   - G3's cross-species half (TS × TMS, local) runs with G4 and G5.
   - G3's same-species half runs last, after G1, G2, G6, G4 and G5.
3. **Jorstad gene space: 11,292 genes, one common space for every Jorstad analysis** (G1's
   calibration target, G1, G2, G4 and G6).
   - **Candidates.** The rows of the authors' table (`orthologous_genes.RDS`, 14,260 rows) whose
     human symbol is the symbol of a human gene in the Ensembl 115 five-primate one-to-one set.
     Any row with a duplicated or missing symbol in any species column is dropped; there are none.
   - **Result.** 11,292 candidates. All 11,292 are rows of all five species' matrices, so the common
     space is 11,292, in the authors' table order.
4. **10x only for Jorstad: approved.**
   - A nucleus is kept if its NeMO `tech` is 10Xv3, 10xv3 or NextGEM.
   - 10x nuclei kept: human 141,782 (5 donors), chimpanzee 109,096 (7), gorilla 135,568 (4),
     rhesus 89,136 (3), marmoset 75,861 (3).
5. **Minimum nuclei.** Every test's JSON reports its type count at 50 and at 100.
   - **G1.** 100 per type per donor half.
   - **G2, and G6 (whose centroids are the same kind).** The ruling reads "100 per donor half for G1
     and G2's per-type centroids". G2 has no donor halves, so for G2 it is read as 100 nuclei per
     type per species. G6 follows G2.
   - **G4 and G5.** 50 per half, on the halves of whichever floor is being computed (A2).
   - **G4 sensitivity series.** Any G4 series that keeps ≥ 15 types at 100 per primary-floor half
     also runs as a sensitivity: Jorstad 31 types, HMBA 45.
   - **G3.** No threshold is given. By analogy with G2 (per-type centroids in a cross-species pair),
     100 per type per species after G3's tissue restriction.
6. **Type-dropping rule.** A type enters a test only if it meets that test's threshold in every
   species the test uses. For HMBA's G1, 5 types are dropped to keep 25 usable partitions over 50
   types:
   - AMY-SLEA-BNST D1 GABA
   - SN-VTR CALB1 Dopa
   - SN-VTR GAD2 Dopa
   - STR Cholinergic GABA
   - SN SOX6 Dopa
7. **G1 replicates on Jorstad human.**
   - 20 replicates cycle the 8 valid 2 vs 3 partitions. The partitions are in 1d's draw order;
     replicate r uses partition r mod 8, with its own plant draws from `default_rng([42, r])`.
   - The JSON reports per-partition medians separately from the overall median.
8. **Readings confirmed.**
   - "Six metrics" means V4's five alignment-free metrics plus the Procrustes residual.
   - "Matched depth" means matched phylogenetic depth.
9. **The remaining Step 0 defaults are adopted.** The condition was to stop if a default would
   change a pre-registered reading rule or threshold. Each default was checked against the rules
   (see the next section) and none does, so nothing was stopped.

## The twelve Step 0 decisions, with the rulings applied

1. **Jorstad matrices.** Downloaded from NeMO (ruling 1).
2. **G3's same-species arms.** Download approved; they run last (ruling 2).
3. **Gene space.**
   - HMBA uses the consortium's 16,630 aligned genes (the default).
   - Jorstad uses the 11,292 genes (ruling 3).
   - TS × TMS keeps the primary's 16,959 genes.
4. **Normalization.** The primary's everywhere: CP10K over the analysis genes, then log1p (the
   default).
   - HMBA is converted exactly from its log2(CPM + 1) values, as A4 specifies:
     y = ln(1 + (2^x − 1)/100), value by value. Zeros stay zero.
   - This equals log1p of CP10K over the 16,630 aligned genes, because each row's un-logged values
     are CPM over those genes (Step 0 checked this on 10 rows).
5. **Assays.** 10x only for Jorstad (ruling 4).
6. **Type sets and donor halves.** Rulings 5, 6 and 7, plus A2 and A5. The sets are written to
   `prep3_typesets.json` and listed under each test below.
7. **Permutations** (the default).
   - 10,000, the standard null, for every cross-species obs/null: G1's targets, G3, G4's pairs and
     G5's subsets.
   - 1,000 (1d's and V6's convention) for G1's calibration and evaluation calls, and for every floor.
   - The plan fixes no null size for floors, so this changes no rule.
8. **G3's tissues** (the default). An exact `tissue_general` label match (15 tissues).
   - "bladder organ" (TS) and "urinary bladder" (TMS) are not merged.
   - Per type, only tissues holding cells of that type in both species are used.
9. **G2's metrics.** V4's six (ruling 8).
10. **G1's no-plant null band** (the default). Two bands are reported and neither enters a rule:
    - over V4's 20 no-plant replicates;
    - over 1,000 draws of m, 50 per replicate from `default_rng([42, r, 7])`, scored against that
      replicate's unplanted divergences.
11. **G1's calibration fallback.** Replaced by A1.
12. **HMBA macaque arm.** The genus-level pool (the default), with A5 applied to donor halves.

**The check behind ruling 9.** None of these defaults changes a reading rule or a threshold in
`PLAN.md`:

- G4's "standard null" is 10,000.
- The G2 rule's metric names are unchanged.
- The null band and the per-partition medians are reporting only.

## Facts about the inputs

**Tabula Sapiens and Tabula Muris Senis.** The Gate 1 cells, re-gated in Step 0 at max |Δ| 2.384e-7
(human) and 2.374e-7 (mouse).

**HMBA.**
- **File.** `aligned_log2_20250630.h5ad`: md5 `f59d4120…8d36`, equal to the deposit's record;
  1,896,133 nuclei × 16,630 genes.
- **Labels.** `cell_labels.parquet` (`group` = taxonomy level 3). Its row alignment to the h5ad is
  asserted in `prep3_typesets.py`, as the deposit's `build_pseudobulk.py` does: `cell_barcode` +
  "-" + `barcoded_cell_sample_label` equals `cell_label` on every row.
- **Dissection.** Each nucleus's dissection is its library's `region_of_interest_label`, from the ABC
  library table (release 20250630; 417 libraries, all matched). There are 17 region labels in
  human, 16 in macaque and 1 in marmoset.
- **Species.** Set by donor prefix: H is human; Q is macaque, pooling 6 *M. mulatta* with 2
  *M. nemestrina*, Q21.26.002 and Q21.26.010; CJ is marmoset.

**Jorstad (NeMO).**
- **Matrices.** Each `<species>_mat.RDS` is a `dgCMatrix` of genes × cells holding integer UMI
  counts; every count is an integer, checked. Its row names are species gene symbols. Matrix sizes:
  - human 50,281 × 157,508;
  - chimpanzee 56,954 × 113,268;
  - gorilla 55,218 × 140,373;
  - rhesus 40,280 × 89,695;
  - marmoset 27,126 × 76,873.
- **Cell link.** `<species>_meta.RDS` column `sample_id` is the cell ID, i.e. the matrix column
  name. It is unique, and every metadata ID is found in its matrix.
- **Dissection.** Taken from NeMO `dataset`: human AIBS_L5, AIBS_nonL5 and Sten; single-valued in
  the other four species (AIBS, or Fenna for marmoset).
- **Output.** `data/redteam_gate2/jorstad/<species>.h5ad`: log1p CP10K over the 11,292 genes,
  float32. No nucleus has zero counts in that space.

## Amendments: how the text is applied where it leaves a choice

**A1 (G1 calibration target).**
- **Target.** The dataset's own human–macaque obs/null, recomputed on G1's own type set in the
  analysis space. The primary pipeline uses all nuclei of all donors and the 10,000-permutation
  null.
  - Jorstad uses human vs rhesus on G1's 39 types and 11,292 genes.
  - HMBA uses human vs macaque on G1's 50 types in log1p CP10K. The 0.360 in A1 is the deposit's
    value on 55 types in log2 space; it is reported alongside, and G1 does not use it. The plan's
    own words, "on the same types", govern.
- **Floor.** The median over G1's 20 replicates of the unplanted all-cells donor-half obs/null
  (V4's no-plant `run`, 1,000 permutations). It is computed for all replicates before any
  bisection.
- **Fallback.** If floor ≥ target − 0.05, the target becomes floor + 0.13 for every replicate of that
  dataset, and the run is labelled "floor-anchored". Otherwise the label is "own target".
- **Reported for every dataset:** floor, target, label, and each replicate's scale.

**A2 (floors for G4 and G5).**
- **Primary floor.** For each of 20 seeds, a stratified cell-level split, as in V6(2):
  - Within each (type, donor, dissection) stratum, a permutation from `default_rng([42, s, 6])`
    puts floor(n/2) cells in half A and the rest in B. A coin from the same generator places the odd
    cell.
  - The floor is the median over the 20 seeds of the A-vs-B obs/null, on the test's types, with
    1,000 permutations.
  - Types enter only if the guaranteed smaller half, the sum over strata of floor(n_s/2), is ≥ 50
    in every species (rulings 5 and 6).
- **Sensitivity floor.**
  - It is the median donor-half obs/null over every distinct floor(n/2) : ceil(n/2) partition in
    which all of the test's types have ≥ 50 nuclei per half.
  - It is computed wherever a species has ≥ 4 donors: Jorstad human (5), chimpanzee (7) and gorilla
    (4); HMBA human (10), macaque (8) and marmoset (4).
  - A2's parenthetical lists only Jorstad human and HMBA human and macaque. But its rule is
    "≥ 4 donors", and with the parenthetical alone no Jorstad pair would have two sensitivity
    floors, so no floored excess could be formed. The rule is therefore followed. The floor is
    sensitivity-only and no verdict uses it.
  - Where no partition is valid for a test's types, the sensitivity floor is reported as "not
    computable".
  - Consequence: on HMBA's G4 set of 50 types, no partition is valid in any of the three species.
    HMBA's sensitivity floors therefore exist only on the 100-per-half series (45 types): 80 human,
    18 macaque and 2 marmoset partitions.
- **Floored excess.** (obs/null − f)/(1 − f), with f the mean of the pair's two species floors,
  under the primary floor and, where both species have one, the sensitivity floor.

**A3 (G4's second condition).** Applied on the primary floored excess:

| reading | condition |
|---|---|
| met | ρ ≥ 0.8, and the largest floored excess at 28.82 Ma is below the smallest at 42.90 Ma |
| partial | ρ ≥ 0.8 with overlap |
| partial | 0.5 ≤ ρ < 0.8. The pairs that break the order are the discordant ones: a pair at an earlier time with a higher excess than a pair at a later time |
| fails | ρ < 0.5 |

- Reported alongside: the within-level ranges at 28.82 and 42.90 Ma, the between-level medians, and
  the raw obs/null series treated the same way.
- **HMBA series.** "Consistent" if human–macaque is below both marmoset pairs.

**A4 (HMBA faithfulness gate), by `prep1_hmba.py`, before G1.** It makes one streaming pass over the
h5ad, summing each (donor, group) in the native log2 space and in the converted space.

- **(i) Data.** The native sums are compared with the deposit's `pseudobulk_recon.npz`, which stores
  them as float32. Max |Δ| and max relative |Δ| are reported.
- **(ii) Deposit statistic.** From the native sums, the deposit's `gate1_layer1.run_T1` is recomputed
  for human–macaque:
  - the matched groups (≥ 100 in both species) and their counts, against the vendored
    `layer2_results_Human_Macaque.json` (`n_types` and each type's `n_ref` and `n_tgt`, max |Δ|);
  - k, against the vendored `W0_unscaled.k` = 37;
  - obs/null, distance and null median, against the deposit's `gate1_recon_results.json` (0.3598,
    357.885, 994.598). The vendored folder holds no obs/null.
  - the per-type residual magnitudes, against the deposit's `gate1_recon_ranking.csv` (max |Δ|
    only; no ranking statement is made).
- **Passes if** obs/null is within the deposit's own tolerance (|Δ| < 0.01, k = 37, as
  `gate1_layer1.py` checks) and the matched types and counts are identical.
- **(iii) Converted space.** The same statistics are reported. They are not expected to equal the
  deposit's. log1p(CPM/100) and log2(CPM + 1) are different monotone transforms, and centroids
  average after the transform. The matched type set and counts do not depend on it.
- G1 on HMBA runs in the converted space once (ii) passes.

**A5 (HMBA macaque).**
- Pair statistics pool both *Macaca* species.
- Macaque donor halves use only partitions with one *M. nemestrina* donor in each half, where any
  such partition is valid; otherwise all valid partitions are used, and this is recorded.
- Stratified cell-level halves contain every donor by construction.
- Donors per half are recorded.

**A6.** Human–mouse and human–mouse-lemur are omitted from G4. The series spans 6–43 Ma only.

**A7 and G6 (criterion 2).**
- **Mapping.** G6's components map to plant models: (a), amplitude along v_i, is the identity axis;
  (b), direction change within the span, is direction change; (c), out of the span, is random
  direction.
- **Primary and secondary.** Per dataset, the primary model is the component with the largest
  median fraction, and the secondary is the second-largest. This follows A7. G6's two threshold
  clauses ((a)+(b) ≥ 0.7, (c) ≥ 0.5) are reported as values but designate nothing.
- **Per dataset.** "Per dataset" pools each dataset's pairs: for Jorstad, the per-type fractions of
  human–rhesus and human–marmoset together. Per-pair medians are reported too, and any disagreement
  with the pooled designation is stated.
- **Criterion 2.**
  - It is read on spearman_dist, the primary candidate: median recovery at all cells ≥ 0.7 on the
    primary model and ≥ 0.5 on the secondary, in both HMBA and Jorstad, each against its own G6
    primary.
  - Scoring: against m for the identity axis; against ‖δ_i‖ for direction change and random
    direction. For random direction, ‖δ_i‖ = s·m_i, so the two scorings rank identically.
  - The other scoring is reported. All six metrics are tabulated.
  - TS is graded the same way and does not enter the verdict. If TS fails where both new datasets
    pass, the recommendation is recorded as scoped to harmonized single-tissue designs.
  - A non-candidate that passes when spearman_dist does not is recorded as "criterion 2 not met as
    pre-specified; post-hoc candidate X".

## Shared definitions

These follow 1d and V4 exactly, reusing their functions.

- **Centroid.** The mean of log1p CP10K over the cells in use.
- **Primary pipeline.** `pca_reduce_centroids(A, B)` (95%), then `procrustes_align` with A as the
  reference. residual_i = ‖aligned_target_i − centered_reference_i‖.
- **obs/null.** distance / median of `permutation_test(A_pca, B_pca, n, seed=42)`.
- **Alignment-free metrics.** The five from 1b's `divergences(A, B)`.
- **Concordance.** Spearman ρ with a Fisher-z CI (SE 1.06/√(n − 3)) and a 2,000-resample type
  bootstrap CI, seed 42 (1b's `rho_ci`).

## G1: benchmark transfer

- **Machinery.** V4's `run`, `recov`, `direction_change_delta` and `calibrate_dc`, and 1d's
  `calibrate`, `pipeline`, `draw_splits` and `divergences`. They are imported unmodified from the
  Gate 1 scripts.
  - The calibration target is passed by setting each module's `TARGET` before the calls, since both
    functions read it from their module.
  - `t1d.N_HALF_DONORS` is set to 5 for HMBA.
- **Per replicate, in V4's order.**
  - `rng = default_rng([42, r])`: z (types), m = exp(z)/mean.
  - u: types × genes, rows scaled to unit length.
  - For each type in sorted order, and each half (A, then B): a permutation of that half's cells of
    the type, in file order.
  - Level n takes the first min(n, available) cells.
  - The direction-change basis uses `default_rng([42, r, 3])`, as in V4.
- **Levels.** 100, 250 and all cells per type per half.
- **Plant models.**
  - Random direction and identity axis at all three levels.
  - Direction change and the no-plant control at all cells only, as in V4.
  - Scale is calibrated at all cells and held fixed across levels.
- **Recovery.** Spearman ρ of each of the six metrics against m and against ‖δ_i‖, for every model
  and level. For direction change it is also scored against a_i, as in V4. PCA retention is reported
  at all cells.
- **HMBA human.**
  - **Types and donors.** 50 types; 10 donors split 5/5, with ≥ 100 nuclei per type per half.
  - **Partitions.** 1d's `draw_splits` drew 20 distinct valid partitions in 238 attempts (25 valid
    of 126). They are listed in `prep3_typesets.json`.
  - **Data.** Nuclei are in the converted space. The all-cells centroids come from `prep1_hmba.py`'s
    per-(donor, group) sums. The 100- and 250-cell subsample sums come from G1's own streaming pass
    over the h5ad, since the human nuclei do not fit in memory.
  - **Target.** Human vs macaque (8 donors) on the 50 types.
- **Jorstad human.**
  - **Types.** The 39 consensus types with ≥ 100 10x nuclei in all five species.
  - **Donors.** 5 donors split 2 vs 3, with half A the 2-donor side. 8 of the 10 partitions are
    valid, found in 25 draws of 1d's RNG loop.
  - **Replicates.** Replicate r uses partition r mod 8.
  - **Data.** Nuclei are held in memory. The target is human vs rhesus on the 39 types.
- **Rule inputs.**
  - Per plant model, the six metrics' median recoveries at all cells, scored against m for random
    and identity and against ‖δ_i‖ for direction change (G1's text).
  - These are compared with TS's, read from `../gate1/followup/v4_plant_mechanics.json` at level
    "2000" (TS is not rerun). TS's ‖δ_i‖ scorings come from V4's stored per-type `planted_norm` and
    metric values; its direction-change scoring from `recovery_vs_planted_norm`.
  - Spearman ρ is taken over the six metrics.
  - The sign pattern is the set of metrics with a negative median identity-axis recovery (m
    scoring). It must equal TS's set.
- **Verdict.** Given in the rule's words over the two datasets. Also recorded, with no rule: whether
  Procrustes recovery stays below 0.4 in every model on every dataset.

## G6: what real divergence looks like

- **Pairs and types.**

  | dataset | pairs | matched types | space |
  |---|---|---|---|
  | Jorstad | human–rhesus, human–marmoset | 46 and 47 (≥ 100 10x nuclei in both species) | 11,292 genes |
  | HMBA | human–macaque | 55 (the deposit's matched set) | converted |
  | TS × TMS | human–mouse | 35 | the deposited `centroids_{human,mouse}_35.csv`, 16,959 genes |

  In every pair, human is species A, and centroids use all nuclei of all donors.
- **Decomposition.**
  - Centring: c̃_i = c_i − ḡ, with ḡ the unweighted mean of that species' centroids over the pair's
    types.
  - d_i = c̃^B_i − c̃^A_i, and v_i = c̃^A_i.
  - Q is an orthonormal basis of span{v_j}, from an SVD keeping singular values > 1e-10 × max.
  - a_i = (d_i·v_i/‖v_i‖²) v_i; p_i = Q Qᵀ d_i; b_i = p_i − a_i; c_i = d_i − p_i.
  - The fractions are ‖·‖²/‖d_i‖², and they sum to 1.
- **Reported.**
  - The per-type fractions and magnitudes.
  - Medians and IQRs per dataset (Jorstad pooled over its two pairs) and per pair.
  - Per pair, the Spearman ρ of each component's magnitude against each of the six metrics'
    per-type divergences, with Procrustes by the primary pipeline on that pair.
  - The designation under A7.

## G2: cross-arm concordance

- **Per-type divergence.** All six metrics are computed on each comparison's shared type set. The
  Procrustes fit is re-run on that set (matched n), and the alignment-free metrics are computed on
  it, since the gene-standardized metric depends on the set. In each pair the first-named species is
  the reference.
- **Jorstad.** Pairs are human–rhesus, chimp–rhesus and gorilla–rhesus (the rhesus trio), and
  human–marmoset, chimp–marmoset and gorilla–marmoset (the marmoset trio).
  - Within a trio, all three pairings use the trio's common set: 42 types for rhesus, 43 for
    marmoset.
  - The no-shared-arm check (human–rhesus vs chimp–marmoset) uses its pairwise shared set, 39
    types.
- **HMBA.** Human–macaque, human–marmoset and macaque–marmoset. All three pairings use the 50 types
  the three pairs share.
- **Rule** (read on each design's median over its three pairings, per metric):
  - **"Prediction holds"**: Procrustes < 0.5 and (genestd ≥ 0.7 or spearman_dist ≥ 0.7), in both the
    rhesus trio and HMBA.
  - **"Pooled-atlas phenomenon"**: Procrustes ≥ 0.8 in both of those designs.
  - **"Strongest negative finding"**: genestd and spearman_dist both < 0.5 in the rhesus trio.
    Those two are the alignment-free metrics the prediction names.
  - **Otherwise**: mixed; tabulate, with no verdict.
- **Which trio.** The plan's "the matched-depth Jorstad trio" is read as the rhesus trio, which the
  plan names first as "matched depth". The marmoset trio is classified by the same rule and
  reported alongside; if its reading differs, that is stated.
- Every concordance reports its matched n.

## G4: phylogenetic validity (after the Part 1 stop)

- **Type sets.**
  - **Jorstad.** The consensus types with ≥ 50 nuclei per primary-floor half in all five species:
    39 types.
    - Sensitivity floors, from partitions valid at ≥ 50 per half: human 9 of 10, chimpanzee 12 of
      35, gorilla 2 of 3.
    - The 100-per-half series has 31 types (human 9, chimpanzee 35, gorilla 3 partitions) and runs
      as a sensitivity (ruling 5).
  - **HMBA.** The 50 types shared by the three pairs, all ≥ 50 per primary half in all three
    species.
    - The 100-per-half series has 45 types and runs as a sensitivity.
- **Pairs.** All 10 Jorstad pairs, then the 3 HMBA pairs, each at 10,000 permutations. The
  reference is the species that comes earlier in (human, chimpanzee, gorilla, rhesus, marmoset) or
  (human, macaque, marmoset).
- **Floors and rule.** Floors as in A2, the rule as in A3. Times come from
  `prep0_divergence_times.csv`.

## G5: comparability across type counts (after the Part 1 stop)

- **Set.** All 55 human–macaque types are ≥ 50 per primary half in both species; at 100 per half,
  49.
- **Subsets.** 100 random subsets at n = 15, 25, 35 and 45, drawn without replacement from
  `default_rng(42)`, plus the full set.
- **Per subset.**
  - obs/null at 10,000 permutations;
  - the primary floors for human and macaque (20 stratified seeds each);
  - the floored excess.
- **Sensitivity floors.** Where computable, up to 20 valid human partitions (in 1d's draw order) and
  the valid macaque partitions under A5, per subset.
- **Rule.** The spread across n is max − min of the five per-n medians.

## G3: composition-matched configuration (after the Part 1 stop; same-species half last)

- **Cross-species half (TS × TMS).**
  - **Shared tissues.** The 15 shared `tissue_general` labels: adipose tissue, bone marrow,
    endocrine gland, exocrine gland, heart, kidney, large intestine, liver, lung, musculature,
    pancreas, respiratory system, skin of body, spleen, vasculature.
  - **Per-type tissues.** For type i, T_i is the shared tissues holding cells of i in both species.
  - **Weights.** p_s(t) is species s's share of its type-i cells in T_i, and q = (p_h + p_m)/2. Each
    cell is weighted q(t)/p_s(t), so the weighted centroid is Σ_t q(t) · mean_{s,t}.
  - **Types.** Those with ≥ 100 cells in T_i in each species: 29 of 35. Dropped: bladder urothelial
    cell, epithelial cell, myeloid dendritic cell, myeloid leukocyte, neutrophil, stromal cell.
  - **Unweighted value.** The same types, using cells in the 15 shared tissues without weights.
  - **Reported.** Both values at 10,000 permutations, plus the deposited 0.522.
- **Same-species half (runs last).** TS vs CellHint and TMS vs Sun2023, with the same construction.
  - **Rebuilt arms.** CellHint from Census, with `scripts/33_cellhint_replication.py`'s selection.
    Sun2023 from OMIX002605, through `scripts/16_sun2023_replication.py`'s pipeline.
  - **Gates.** Each rebuilt arm is gated against its deposited centroids
    (`output/validation/cellhint_replication/centroids_cellhint.csv` and
    `data/centroids/sun2023_15type_centroids.csv`), with tolerance 1e-5 or reported.
  - **Tissue mapping.** How CellHint's and Sun2023's tissue labels map to `tissue_general` is fixed
    in an addendum to this file. That addendum is committed after the arms' metadata is read and
    before any expression value is.

## Run order and stop points

1. `prep1_hmba.py`: the A4 gate.
2. G1 and G6 on HMBA, with G6's TS × TMS arm.
3. G1 and G6 on Jorstad human.
4. G2.
5. `RESULTS_gate2_part1.md`: **stop and report.**
6. Then G4, G5 and G3's cross-species half.
7. Then G3's same-species half.
8. `RESULTS_gate2.md`, including "Release criteria" and "What this means for the manuscript".

pytest is run before and after, and every stop point is committed.

## Part 2 addendum, fixed before anything in part 2 ran

Committed with `PLAN.md`'s "Part 2 amendments" ("redteam: pre-specified Gate 2 part 2"). The part-1
verdicts stand as recorded, and every definition above still applies. Run order: C2, C3, C1, G4, G5,
G3's cross-species half, then G3's same-species half.

### C1: direction change calibrated to displacement

- **Datasets and draws.** Part 1's replicates, reused as they were:
  - HMBA human: 50 types, the 20 part-1 partitions.
  - Jorstad human: 39 types, the 8 partitions cycled over 20 replicates.
  - TS human: 35 types, 1d's 20 partitions, from `data/redteam_gate1/ts_primary_cells.h5ad`.
  - In each replicate these are identical to part 1 or V4: m from `default_rng([42, r])`,
    spec = full A − mean(full A), the span basis (SVD, singular values > 1e-10 × max), and
    r_i from `default_rng([42, r, 3])`.
- **Gate.** Part 1's configuration-calibrated direction change is recomputed at its stored scale,
  and its per-type Procrustes residuals must equal the stored ones to max |Δ| ≤ 1e-9: part 1's
  JSON for HMBA and Jorstad, V4's JSON for TS. For TS, each replicate's recomputed m must also equal
  V4's stored m.
- **Target.** The median over types of the same replicate's random-direction realised ‖δ_i‖, i.e.
  the stored `planted_norm`: part 1's JSON, or V4's for TS.
- **Calibration.**
  - a_i(s) = min(1, s·m_i / max m), and δ(s) = V4's `direction_change_delta(spec, R, m, s)`.
  - s is found by bisection on [0, max m / min m] until |median_i ‖δ_i(s)‖ − target| / target
    ≤ 1e-3 (at most 60 steps).
  - If even s = max m / min m (every a_i = 1) falls short, the replicate runs there, flagged
    "target not reached with every a_i = 1".
  - s is never changed after recovery is seen.
- **Evaluation.** At all cells, one V4 `run` of A vs B + δ.
  - Recovery: all six metrics, scored against ‖δ_i‖ (primary), against m, and against a_i.
  - Also reported: the achieved obs/null (1,000 permutations; context, not a target), PCA
    retention, the scale, and the achieved median ‖δ‖.
- **No-plant band.** For HMBA and Jorstad, part 1's two bands. For TS, the same two bands, computed
  from V4's stored unplanted per-type values: over the 20 replicates, and over 1,000 draws of m (50
  per replicate from `default_rng([42, r, 7])`). TS is not rerun.
- **C1a.**
  - G1's transfer table is rebuilt with the direction-change row replaced by C1's values, scored
    against ‖δ_i‖, in both new datasets and in TS's reference profile.
  - The random-direction and identity-axis rows, and the identity-axis sign pattern, are part 1's
    values unchanged.
  - The rule's two outcomes are reported in its own words.
- **C1b.** A7 applies, except that the secondary threshold (≥ 0.5) counts only if the secondary
  component's G6 median fraction is ≥ 0.20. The fractions are read from `g6_real_divergence.json`:
  HMBA (b) 0.110, so it is informational; Jorstad (a) 0.229 and TS (a) 0.299, so they count.
  - Primary-model recoveries are part 1's (random direction, scored against ‖δ_i‖).
  - Secondary recoveries: part 1's where the secondary is the identity axis (scored against m);
    C1's where it is direction change.
  - The verdict is spearman_dist's row, phrased "criterion 2 met / not met under C1b; not met as
    pre-specified in A7". All six metrics are reported.

### C2: is "out of span" divergence or noise?

- **Within-species displacement.**
  - Types and partitions: part 1's G1 types and partitions — HMBA 50 types and 20 partitions;
    Jorstad 39 types and its 8 distinct partitions (the 20 replicates only repeat them); TS's 35
    types and 1d's 20 partitions.
  - Centroids are over all cells of each half.
  - G6's decomposition, with the half standing in for the species: each half centred on its own
    grand centroid (the unweighted mean over types); d_i = c̃^B_i − c̃^A_i; v_i = c̃^A_i; the span
    from half A.
  - Reported: per-type fractions (a), (b) and (c), and ‖d_i‖², for every partition. The dataset
    medians pool all type × partition values; per-partition medians are given with their range.
- **Cross-species comparison.**
  - The primary comparison is on the same types as the within-species one: G6's decomposition
    recomputed on C2's types.
    - HMBA: human–macaque on the 50 types.
    - Jorstad: human–rhesus and human–marmoset on the 39 types, pooled.
    - TS: human–mouse on the 35 types, which equals G6.
    - The span dimension is n − 1, so comparing different type sets would confound (c).
  - G6's own reported medians (0.705, 0.814, 0.594) are shown alongside.
  - The rule is read on the matched-type comparison. Its reading against G6's reported values is
    also stated.
- **Noise bound.**
  - x is the within-species median (c).
  - y = median ‖d‖² within ÷ median ‖d‖² cross (matched types), where "median" is over types, and
    for the within-species displacement over type × partition.
  - The bound is x·y. The ratio cross/within = 1/y is also reported.
- **Rule.** If cross (c) − within (c) ≥ 0.20 in HMBA, Jorstad and TS, the G6 statement stands.
  Otherwise it is narrowed.

### C3: is cross-arm reproducibility distinctiveness?

- **Comparisons and vectors.**
  - All 10 G2 comparisons: the rhesus trio, the marmoset trio, the no-shared-arm check, and HMBA.
  - The per-type divergence vectors are G2's stored ones, on each comparison's type set S.
- **Covariates, per pair, on S.**
  - The specificity norm of each of the pair's two species: V3's `specnorm` over the centroids of
    S (per-gene z across S's types, ddof 0, genes with SD 0 excluded).
  - The minimum over the pair's two species of the type's nucleus count: all nuclei used for the
    centroid, 10x only for Jorstad.
- **Adjustment.**
  - Each vector is residualised within its pair by V3's `rank_resid`: OLS of rank(metric) on the
    ranks of the three covariates, with an intercept.
  - The adjusted concordance is the Spearman ρ of the two pairs' residual vectors.
  - CIs: Fisher-z with SE 1.06/√(n − 6) (V3's convention for three covariates), and a
    2,000-resample type bootstrap of the residual vectors, seed 42 (1b's `rho_ci`).
- **Reported.** Adjusted next to unadjusted (G2), for all six metrics and all comparisons. Design
  summaries are the median over the three pairings.
- **Rule, per metric, per design (rhesus trio, HMBA).**

  | label | condition |
  |---|---|
  | "reproducible beyond distinctiveness" | adjusted median ≥ 0.7 in both designs |
  | "reproducibility is substantially distinctiveness" | unadjusted − adjusted median > 0.3, in each design where it happens (the design is named) |

  The marmoset trio and the no-shared-arm check are reported without the rule.

### G4 (with the second transform)

- **Series.** As fixed in Step 0:
  - Jorstad: 39 types, 10 pairs; sensitivity series of 31 types.
  - HMBA: 50 types, 3 pairs; sensitivity series of 45 types.
  - Pair obs/null at 10,000 permutations. The reference is the species that comes first in
    (human, chimpanzee, gorilla, rhesus, marmoset) or (human, macaque, marmoset).
- **Transforms.**
  - log1p CP10K, the primary space, to which A3 applies.
  - log2(CPM + 1):
    - HMBA: the native h5ad values, with CPM over the 16,630 aligned genes.
    - Jorstad: computed from the NeMO counts exported by `prep2_jorstad_nemo.py`, with CPM over
      the 11,292 genes. This is the same gene-space convention as HMBA's.
  - Floors and obs/null are computed in each transform separately.
- **Primary floor (A2).**
  - 20 seeds of V6's `tissue_stratified_split`, used unmodified. Its stratum key is set to donor ×
    dissection (Jorstad NeMO `dataset`; HMBA library `region_of_interest_label`) in place of
    tissue.
  - Species by species, with each species' cells in file order. `default_rng([42, s, 6])`, as V6.
  - The A-vs-B obs/null uses 1d's `pipeline` (1,000 permutations) on the series' types.
  - HMBA's half sums come from one streaming pass. It covers the union of the G4 and G5 types
    (human and macaque 55, marmoset 50), in both transforms.
- **Sensitivity floor (A2).** The donor partitions in `prep3_typesets.json` (≥ 50 per half; A5 for
  HMBA macaque), at 1,000 permutations. Where none is valid, "not computable".
- **Rule.**
  - A3 is applied to the log1p CP10K series of the Jorstad primary set.
  - HMBA's consistency condition is also read on log1p CP10K.
  - The log2 series is reported alongside, for the primary and sensitivity sets, with:
    - its own ρ and A3 condition;
    - the ordering of the four time levels by their median floored excess, in each transform;
    - whether that ordering is the same in both;
    - the Spearman ρ of the 10 pairs' floored excess between the two transforms.

### G5

- **Set and subsets.** HMBA human–macaque, 55 types, log1p CP10K. 100 random subsets each at
  n = 15, 25, 35 and 45, drawn in that order from one `default_rng(42)` (without replacement within
  a subset), plus the full 55.
- **Per subset.**
  - obs/null at 10,000 permutations;
  - the primary floors, human and macaque, 20 stratified seeds each, restricted to the subset's
    types;
  - the floored excess.
- **Sensitivity floors.**
  - Human: up to the first 20 valid partitions in the order of 1d's RNG draw loop (seed 42), at
    ≥ 50 per half on the subset's types.
  - Macaque: every valid A5-constrained partition.
  - Reported with the number of subsets for which they were computable.
- **Execution.** Subsets run in parallel worker processes, with BLAS pinned to one thread each.
  Every subset is seeded as above, so the result does not depend on the scheduling.
- **Rule.** Spread = max − min of the five per-n medians, for the floored excess (primary floor)
  and for raw obs/null.

### G3's cross-species half (both transforms)

- As fixed in Step 0: 29 types over the 15 shared `tissue_general` labels. The weighted version is
  over T_i; the unweighted one over the 15 tissues. Both at 10,000 permutations, next to the
  deposited 0.522.
- **Transforms.** log1p CP10K (primary; the rule applies) and log2(CPM + 1). The log2 values are
  computed exactly from the stored log1p CP10K over the 16,959 genes: log2(100·(e^y − 1) + 1).
- **Excess over the tissue-matched floor.** (obs/null − 0.030)/(1 − 0.030), with 0.030 V6(2)'s
  floor.

### G3's same-species half: rebuilt arms and gates (runs last)

- **CellHint, human.**
  - The selection is that of `scripts/33_cellhint_replication.py`: the 9 TS-independent Census
    dataset IDs listed there, and its cell-type mapping (imported from the script).
  - The obs order comes from each dataset's `obs_value_filter` query.
  - Per dataset, `np.random.RandomState(42)` draws ≤ 5,000 cells per type, over types in order of
    first appearance, as the script does.
  - Expression is fetched only for the kept cells, over the 16,959 orthologs. The rest of the script
    follows: QC (≥ 200 genes, ≤ 20% `MT-`), CP10K over the fetched orthologs, log1p.
  - Tissue is Census `tissue_general`, the same level as TS's.
- **Sun2023, mouse.**
  - The 8 young tissues' Cell Ranger matrices from OMIX002605.
  - Annotated by `scripts/16_sun2023_replication.py`'s own functions (QC, clustering, markers,
    normalization, ortholog restriction), imported from the script.
  - Tissue is the sample's tissue.
- **Gates.** Each arm's recomputed centroids are compared with its deposited centroids
  (`output/validation/cellhint_replication/centroids_cellhint.csv`,
  `data/centroids/sun2023_15type_centroids.csv`). Max |Δ| ≤ 1e-5 passes. Otherwise the arm is run
  and reported as "rebuilt, not the exact deposited arm", with the Δ.
- **Tissue matching.**
  - TS vs CellHint match on Census `tissue_general` labels.
  - TMS vs Sun2023: Sun2023's tissue names are mapped to TMS `tissue_general`. The mapping is
    committed as an addendum here after the arms' metadata is read and before any of their
    expression values is.
- **Construction.** As in the cross-species half: per type, the tissues shared by both atlases;
  q = the mean of the two tissue mixtures; ≥ 100 cells per type per atlas after restriction;
  10,000 permutations; log1p CP10K.
- **Rule's third bullet.** Each same-species value is compared with the composition-matched
  cross-species value (log1p CP10K).

### G3 addendum: tissue mapping and comparison set for the same-species half

Committed before any Sun2023 or CellHint expression value was read. The arms' metadata had been
read: the OMIX002605 file table, the Census obs of the nine CellHint datasets, and the
`tissue`/`tissue_general` values of the TS and TMS cells.

- **Files and cells.**
  - Sun2023: the 8 young-control tissues (OMIX002605-03, 06, 14, 19, 31, 32, 44, 73; 0.44 GB).
    Aorta arrives as "YC-Aorta" and is placed where `scripts/17_sun2023_expanded.py` expects
    "YC-Artery".
  - CellHint: the nine datasets are contiguous in Census soma_joinid. Streaming each whole range
    over the orthologs runs at ~600 cells/s, against ~40 cells/s for point fetches. Each range is
    therefore streamed, and only the cells selected by the script's rule are kept. The data kept
    are identical to a point fetch of the same cells.
- **TS vs CellHint.** Census `tissue_general` on both sides. The 11 shared labels are blood, colon,
  heart, kidney, large intestine, liver, lung, lymph node, pancreas, respiratory system and small
  intestine. CellHint's hippocampus (`brain`) has no TS counterpart.
- **TMS vs Sun2023.** A Sun2023 tissue maps to a TMS `tissue_general` only where the organ is the
  same:

  | Sun2023 tissue | TMS `tissue_general` |
  |---|---|
  | liver | liver |
  | spleen | spleen |
  | bone marrow | bone marrow |
  | lung | lung |
  | kidney | kidney |
  | aorta | vasculature (TMS's `vasculature` is aorta alone) |
  | blood | unmatched: the TMS cells hold no blood |
  | intestine | unmatched: Sun2023 does not name the segment, and TMS holds large intestine only |
- **Types.** Each pair's deposited matched types: CellHint 15 with TS, Sun2023 15 with TMS. A type
  enters if it has ≥ 100 cells in its shared tissues in each atlas.
- **Comparison for the rule's third bullet.**
  - Each same-species value is compared with the composition-matched cross-species (TS × TMS) value
    on the same types. This is the matched-n comparison V2 used (S1 Text's 0.436 / 0.445 / 0.430).
  - The 29-type cross-species value is shown alongside.
  - The reading is given on the matched types. If the 29-type comparison reads differently, that is
    stated.
