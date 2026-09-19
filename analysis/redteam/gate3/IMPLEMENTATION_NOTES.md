# Gate 3: implementation notes, fixed before any R1–R7 statistic was computed

This file is committed with `PLAN.md`'s Step 0 amendments ("redteam: Gate 3 Step 0 amendments"). That is
before any R1–R7 statistic is computed and before any classifier is trained. It records:

- the adviser's rulings, and how each is applied;
- every operational choice the plan, the amendments and the rulings leave open.

**What had been done when this was written.**
- **Step 0 (commit `fc3c129`):** metadata, the re-run gates, the R5b class map and the R5c TF list.
- **The R1-T marker list** (`r1t_class_markers.json`, `prep1_r1t_markers.py`), extracted from the authors'
  notebooks. No expression value was read to build it.
- **Values already seen:** only those the Step 0 report and the Gate 2 results already carry.
  - pair-level obs/null values and floors;
  - HMBA's per-type Procrustes residuals from the deposit (disclosed in `FEASIBILITY.md`).

  No per-type rate, acceleration, displacement cosine or R-statistic has been computed.

## Environment

- Unchanged from Gate 1 (`../gate1/env.txt`), plus scikit-learn 1.8.0 and statsmodels 0.14.6. Both are
  already in that environment.
- Scripts run from the repo root, seed 42 unless stated.
- **Outputs.** Each test has one script and one JSON in this folder, with per-type vectors kept.
  Cell-level data and large intermediates go under `data/redteam_gate3/` (gitignored).

## The adviser's rulings, as applied

### Step 0 decisions (`PROMPT_gate3_step0_decisions.md`)

1. **(c) Lower the bar: no.** The Step 0 bar is unchanged: ≥ 4 distinct times, and ≥ 20 shared types at
   ≥ 100 cells per stratified half in every retained species.
2. **(d) Label transfer: yes, as R1-T.** The procedure is fixed below; every threshold in it is a rule.
3. **(b) Request the full annotations: yes, in parallel.**
   - The request is drafted for the user to send (see "The author request"). Emailing the authors is
     the user's action.
   - If the annotations arrive before R1 runs, they replace the transferred labels and Step 0 is
     recounted on them. The R1-T validation is still reported.
4. **(a) Run without R1 for everything R1 doesn't touch,** starting now:
   - R2, R3, R4 on Jorstad, and R5a/b/c on Jorstad and HMBA;
   - then R6 and R7 on Jorstad, which the addendum places "immediately after R4/R5, before R1-T".
5. **Approvals.**
   - R2, R3, R4 and R5 are approved as proposed in `FEASIBILITY.md`, "Decisions needed" 2–7. They are
     written out below.
   - TimeTree times are the median (`precomputed_age`).
6. **Note for R5c.** Predictor (v) is a cross-species quantity on a gene set disjoint from the outcome:
   TF conservation predicting non-TF divergence. It is reported under that description; (i)–(iv) are
   the within-species predictors.
7. **Note for R5b.** With one tissue pair and seven classes, the permutation p is reported beside ρ. The
   rule stands.
8. **Downloads approved.**
   - GEO GSE237215's subseries for the 12 Ensembl mammals. Ten are Hahn subseries (human, marmoset,
     tree shrew, deer mouse, squirrel, ferret, pig, sheep, cow, opossum): 1.71 GB.
   - The mouse and cynomolgus originals, identified in R1-T step 1.
   - No portal accounts.
9. **Amacrine orthotypes.** The ruling reads: "If the user supplies SCP3480 metadata (amacrine
   orthotypes), use it; otherwise BC + RGC orthotypes from the Source Data."
   - SCP3480's per-cell AC labels are already on disk. They were read in Step 0 from the portal's
     public plotting API, without an account.
   - Whether that counts as "supplied" is the user's call, and has been put to them.
   - Until they answer, R1-T uses the BC and RGC orthotypes from the Source Data only. The class gate's
     AC check applies only if AC labels are used.

### R6/R7 rulings (`PROMPT_gate3_R6R7_rulings.md`)

Every ruling is applied as written. The operational detail is under R6 and R7 below.

## Shared definitions (Jorstad: R4–R7)

- **Types.** The 39 G4 types: `prep3_typesets.json`, Jorstad → G4 → min50 → types.
- **Pairs and orientation.**
  - The 10 pairs of (human, chimp, gorilla, rhesus, marmoset).
  - Species A is the one earlier in that order, and d_i = c̃^B_i − c̃^A_i.
  - Every ape–monkey pair therefore has an ape as A.
- **Full-data centroids.** The mean log1p CP10K over all 10x nuclei of the type, 11,292 genes. They are
  built as G4 builds them: `g4_phylogenetic_validity.jorstad_species`'s float64 per-(type, donor) sums,
  summed over donors in sorted order and divided by the count.
- **Halves.** A2's stratified cell-level split, exactly as G4's primary floor:
  - `v6.tissue_stratified_split`, strata donor × NeMO `dataset`, seeds s = 0…19;
  - generator `default_rng([42, s, 6])`, species by species, cells in file order.
  - Half 1 is the split's half A (G4's stored A sums); half 2 is its complement (total − A).
- **Metrics.** 1b's `divergences` (`gate1_genespace_concordance.py`), unmodified: `pearson_dist`
  (primary), `spearman_dist` (secondary) and `euclidean`.
- **Adjustment (C3's).**
  - D = V3's `rank_resid(metric, [specnorm_A, specnorm_B, min count])`.
  - specnorm is V3's `specnorm` of each species' 39 centroids, in the same data version (full data or
    half) as the metric.
  - The min count is the smaller of the two species' nucleus counts entering those centroids.
  - `rank_resid` has an intercept, so D sums to 0 over the types in every pair (ruling Q1).
- **Detection.** For each nucleus, the number of stored non-zero entries in its row of the log1p h5ad
  (11,292 genes). The script asserts that no stored value is 0. Per (species, type), the median over
  all 10x nuclei of the type.
- **Bootstrap CIs.** 2,000 type resamples, seed 42, 2.5th–97.5th percentiles (1b's `rho_ci` where it
  applies).
- **Fisher CIs.** SE 1.06/√(n − 3).

## R2: the HMBA human-arm offset (descriptive; no rule)

- **Types.** HMBA's 50 G4 types (shared by the three pairs), all nuclei of all donors, from
  `pseudobulk_gate2.npz`. The pairs are human–macaque, human–marmoset and macaque–marmoset.
- **Floors and obs/null.** Read from `../gate2/g4_phylogenetic_validity.json`, series `primary_50` in
  `log1p_cp10k` and `log2_cpm1`:
  - the per-species primary floors;
  - each pair's obs/null and floored excess.
  - Human-vs-NHP means the two human pairs; NHP-vs-NHP means macaque–marmoset.
  - The 55-type human–macaque values from A4 (0.232 log1p, 0.360 log2) are shown alongside.
- **Specificity norm.** V3's `specnorm` per species over its 50 log1p centroids.
- **Detection rate.** Per (species, type), the median over nuclei of genes detected, meaning stored
  non-zero entries among the 16,630 genes.
  - It is read from the h5ad's `indptr`, after checking a chunk for stored zeros.
  - The human-minus-mean-NHP difference per type is reported too.
- **Displacements.** d^hm_i = c^macaque_i − c^human_i and d^hmar_i = c^marmoset_i − c^human_i.
  - Raw (uncentred) and centred (each species centred on its grand centroid over the 50 types).
  - The per-type cosine between d^hm_i and d^hmar_i is reported in log1p CP10K (primary) and log2
    (sensitivity).
- **Common component.** For each pair, m = mean over types of the raw d_i. Reported:
  - f = ‖m‖² / mean_i ‖d_i‖²;
  - cos(m^hm, m^hmar);
  - the same f for macaque–marmoset (A = macaque) as the control.
- **Context printed beside the cosines.**
  - Under Brownian motion, the two human displacements share the human-to-catarrhine-ancestor path. The
    expected centred cosine is 28.82/√(57.64 × 85.8) = 0.41.
  - Shared noise in the human centroid raises it further.
- **Output.** A per-type table, summaries, and the one paragraph for the Discussion.

## R3: transform policy (every quoted basal-ganglia number, recomputed in log1p CP10K)

### The quoted numbers

Listed before any is recomputed. The paper sources are `docs/submission/plosone/manuscript_combined.txt`
(**M**), `S1_Text.txt` (**S1**) and `S2_Text.txt` (**S2**). S2 is added to decision 7's two files
because it also quotes the deposit. "Invariant" means it does not depend on the expression transform:
counts, and taxonomy-label look-ups.

| # | location | quoted | deposit source | transform |
|---|---|---|---|---|
| 1 | M l.22 (Abstract) | the decomposition replicates across three primate pairs (p < 10⁻⁴) | `layer2_results_{3 pairs}.json` | dependent |
| 2 | M l.68, 164 | 52 to 55 matched types; ≥ 100-cell threshold | layer2 results `n_types` | invariant |
| 3 | M l.68 | per-type counts 108 to 145,491; macaque–marmoset 110 to 83,269 | layer2 results per-type n | invariant |
| 4 | M l.68, 164, 66 (Fig 2C legend) | compression at every k (1, 3, 5), both weightings, every pair, all p < 10⁻⁴ | `layer2_results_{3 pairs}.json` | dependent |
| 5 | M l.68, S1 l.29 | *M. mulatta* 6 donors (382,079 nuclei); *M. nemestrina* 2 donors (166,202, 30.3%) | donor table | invariant |
| 6 | M l.68, 164; S1 l.29 | the *mulatta* restriction reproduces the compression at every k, both weightings, every p at its floor; marginally stronger in 11 of 12 comparisons | `results_mulatta/layer2_results_{2 pairs}.json` vs pooled | dependent |
| 7 | M l.164, 66 | unscaled: the rank-1 CPC1 driver is never a canonical marker (fractions 0) | `layer2_cpc1_drivers_*_W0_unscaled.csv` | dependent |
| 8 | M l.164, 66; S1 l.27 | standardized: 18/55, 7/52, 5/52 canonical-marker drivers | `layer2_cpc1_drivers_*_W2_schemeB.csv` | dependent |
| 9 | M l.164; S1 l.29 | *mulatta*: fractions 25/54 and 8/51; retained dimension falls by one in each pair; one type drops below 100 cells (54, 51) | `results_mulatta/*` | fractions and dimension dependent; type counts invariant |
| 10 | M l.164; S1 §13 l.104 | ontology lookup resolves 55/55, 52/52, 52/52; strict 24/20/20 and permissive 50/48/48 corroborated types | `ontology_restriction_results.json` | invariant |
| 11 | M l.164; S1 l.106 | under the strict restriction, above a restricted permutation null in all 36 cells at the floor; margin wider in 34 of 36, the two exceptions −0.003 and −0.004 | `ontology_restriction_results.json` | dependent |
| 12 | S1 l.108 | k = 5 raises S in 11 of 12, k = 1 lowers S in 11 of 12; the stratum contrast 11 of 12 both ways; largest shift at k ≥ 3 is 0.16 of a margin, at k = 1 it is 0.25 | `ontology_restriction_results.json` | dependent |
| 13 | M l.166 | length residualization: post-rotation S shifts ≤ 0.06 (mostly ≤ 0.02) and still clears its null at p < 10⁻⁴; loading–length correlation 0.24–0.33 → 0.05–0.11 (primate pairs) | `l2resid_results_{3 pairs}.json`, `l2resid_master_table.csv` | dependent |
| 14 | M l.168 | 42/55, 37/52, 39/52 types with ≥ 500 cells in both species | layer2 per-type n | invariant |
| 15 | M l.168 | excluding low-n types leaves the compression and significance unchanged (k = 5 post < pre; all p < 10⁻⁴) | `layer2_lowN_robustness.json` | dependent |
| 16 | M l.346 (S14 Table) and S14 Table's 18 rows | retained dimension p, chance k/p, S, null mean, margin and p for 3 pairs × 2 weightings × k ∈ {1, 3, 5} × pre/post; the smallest margin 0.014 (Human–Marmoset, unscaled, post) against a largest of 0.316; k = 1 smallest in all 12 combinations | `layer2_results_{3 pairs}.json` | dependent |
| 17 | S1 l.29 | Layer 1: obs/null 0.360 pooled vs 0.361 restricted; retained dimension 37; the same type most divergent; ranking Spearman 0.883 | `gate1_recon_results.json`, `block1_w1a.py` output | dependent |
| 18 | S2 l.13 | CPC1 loading vs gene length: pooled ρ ≈ 0.34 (canonical transcript) and ≈ 0.44 (genomic span), per-type p < 0.05 in every type; ≈ 0.24 under standardization | `layer2_length_regression_{3 pairs}.json` | dependent |

**Not recomputed.** The human–mouse arm of the length residualization (`l2resid_results_Human_Mouse.json`)
is the primary pair and is already in log1p CP10K. It is not a basal-ganglia number.

### Method

The deposit's own scripts are run, not re-implemented.

- **The mirror.** Byte-identical copies of `analysis/bg/*.py` from the deposit at commit `bf562d2` are
  placed in a mirror tree, `data/redteam_gate3/r3/mirror_log1p/`. Each copy's SHA-256 is checked
  against the deposit's.
  - The scripts resolve every path relative to their own location, so every input and output falls in
    the mirror and nothing is written to the deposit.
- **The mirror's inputs.**
  - `analysis/hmba_data/aligned_log2_20250630.h5ad` is a converted copy. X holds
    y = ln(1 + (2^x − 1)/100), value by value, in the same CSR structure with the same obs and var. The
    deposit's file name is kept so the unmodified scripts find it. Its contents are log1p CP10K.
  - `analysis/hmba_data/pseudobulk_recon.npz` and `pseudobulk.npz` hold the converted per-(donor, group)
    sums (`pseudobulk_gate2.npz`'s `acc_converted`) in the deposit's schema.
  - `analysis/hmba_meta/` is a symlink to the deposit's, which is read only.
  - `analysis/bg/results/gene_lengths.csv` and `analysis/results/primary_human_macaque_ranking.csv` are
    copied from the deposit.
- **Invocation.** As the deposit's README and run logs record:
  - `gate1_layer1.py` and `block1_w1a.py`;
  - `layer2_covariance.py` and `layer2_analyze.py` for Human–Macaque, Human–Marmoset and
    Macaque–Marmoset;
  - `layer2_covariance_donorsubset.py` and `layer2_analyze_donorsubset.py` for Human–Macaque and
    Macaque–Marmoset, with `BG_RESTRICT_SPECIES=Macaque` and
    `BG_RESTRICT_DONORS=Q19.26.010,QM21.26.001,QM21.26.003,QM23.50.001,QM23.50.002,QM23.50.003` (from
    `results_mulatta/l2_restricted.log`);
  - `layer2_lowN_robustness.py`, `layer2_length_regression.py` (3 pairs), `l2resid_stream.py` and
    `l2resid_analyze.py` (3 pairs), `l2resid_assemble.py` (reads the deposit's human–mouse JSON, copied
    in), and `ontology_restriction.py`.
- **Gate, before the log1p runs.** A second mirror, `mirror_log2/`, holds the original h5ad (symlinked)
  and the original log2 pseudobulk sums.
  - It runs `layer2_covariance.py` and `layer2_analyze.py` for Human–Macaque.
  - Its `layer2_results_Human_Macaque.json` must reproduce the deposit's S, null means and p to
    |Δ| ≤ 1e-6, with the CPC1 driver tables identical.
  - If the gate fails, R3 stops and the failure is reported.
- **Output.** `r3_transform_policy.json` and the R3 table in the results: every numbered item with the
  deposit's log2 value (named as such) and the log1p CP10K value.
- **The Methods sentence** (proposed; no manuscript file is edited): the configuration statistic is
  transform-dependent (0.36 in log2(CPM + 1) against 0.23 in log1p CP10K on the same 55 types), and
  comparisons are made within one transform only.

## R4: two clocks, or one? (Jorstad now; the retina set if R1 runs)

As approved (decision 2):
- **Clock A.** The median over the 39 types of `spearman_dist` between the pair's full-data centroids.
  The `pearson_dist` and `euclidean` medians are reported alongside.
- **Clock B.** G4's stored primary floored excess (`primary_39__log1p_cp10k`).
- **Component clocks.** G6's `decompose` is imported unmodified and run on each pair, species A giving
  the span.
  - In span: the median over types of ‖a_i + b_i‖² = ‖a_i‖² + ‖b_i‖².
  - Out of span: the median of ‖c_i‖².
  - The in/out ratio is the ratio of the two medians.
- **Statistics.**
  - Spearman ρ of each clock against TimeTree time over the 10 pairs, ties kept (ceiling 0.953).
  - ρ(A, B).
  - B/A per pair, its Spearman ρ against time, and its min–max within the 28.8 and 42.9 Ma levels.
  - ρ(in/out ratio, time).
- **Reading.** The rule's branches are read on Jorstad. The verdict is recorded as the Jorstad reading,
  pending the retina set. "No second dataset" leaves R4 "indeterminate". "Replicated in direction" means
  the triggering statistic has the same sign on the retina set.

## R5: the per-type divergence rate (Jorstad and HMBA now; the retina set if R1 runs)

As approved (decisions 3–5), with the adviser's notes.

- **Type sets.**
  - Jorstad: the 39 types over its 10 pairs.
  - HMBA: the 50 G4 types over its 3 pairs, species A earlier in (human, macaque, marmoset). Its counts
    are all nuclei, as in C3.
- **Rate.** For metric m ∈ {`pearson_dist` (primary), `spearman_dist` (secondary)} and each pair:
  - r = `rank_resid(m, covariates)`;
  - q = rankdata(r)/n;
  - rate = mean_pairs q.
- **Fast and slow.** Types are sorted by rate. The top and bottom floor(n/3) are the thirds: 13 of 39,
  16 of 50. A type is named fast or slow only if it is in the same third under both metrics.
- **R5a.**
  - For Jorstad: the Spearman ρ between the two pairs' residual vectors r, over every pair-of-pairs
    sharing no species (15), and their median.
  - The rule reads `pearson_dist`; `spearman_dist` is reported. All shared-arm pairings are context.
  - HMBA has no disjoint pairing, so its 3 shared-arm concordances are context.
  - The verdict needs the retina set; until then it is the Jorstad reading.
- **R5b.**
  - Classes come from `r5b_class_map.csv`; excluded types are dropped.
  - Class rate = the mean of its types' rates.
  - The MTG–BG ρ is over the classes both hold: 6, since vascular is absent from Jorstad's 39.
    - The exact permutation p comes from all 6! orderings, two-sided.
  - The contrast in each tissue is the mean non-neuronal type rate minus the mean neuronal type rate.
    Its p is from 10,000 permutations of the class labels over types, seed 42, two-sided.
- **R5c** (human only).
  - **(i)** Class, non-neuronal = 1.
  - **(ii)** V3's `specnorm` of the human centroids over the type set.
  - **(iii)** Breadth: the number of genes whose linear-space human centroid (mean CP10K) is ≥ 1.
    - Jorstad: from the log1p h5ad via expm1.
    - HMBA: (2^x − 1)/100 summed per (donor, group) in one streaming pass, the same pass as R2's
      detection.
  - **(iv)** Abundance: the type's human nuclei over all human nuclei in the dataset. Jorstad uses 10x
    only (141,782); HMBA all groups (1,034,819).
  - **(v)** TF conservation, split-gene. Per pair and type, the Pearson r between the two species'
    specificity vectors (per-gene z across the type set, ddof 0), over the TF genes in
    `r5c_tf_genes_by_dataset.json` with SD > 0 in both species. It is averaged over the dataset's pairs.
  - **Outcome for (v).** The rate recomputed with every per-pair input (metric, specnorm covariates) on
    non-TF genes only. The min count is unchanged.
  - **Marginal.** The Spearman ρ of (i)–(iv) with the all-gene rate, and of (v) with the non-TF rate.
  - **Regression.** OLS (statsmodels) of rank(non-TF rate) on the ranks of (ii)–(v) plus class (0/1),
    with an intercept. The outcome is the non-TF rate so that (v) shares no gene with it. The same
    regression with the all-gene rate is reported as a sensitivity.
  - **"Survives class."** The predictor's coefficient has the sign of its marginal ρ and p < 0.05, in
    every dataset.
  - The rule reads `pearson_dist`.

## R6: lineage-specific acceleration per type (Jorstad)

Rulings Q1–Q4 as written.

- **acc.** acc_X,i(O) = D_i(X,O) − ½ Σ_{Y ≠ X} D_i(Y,O), for X ∈ {human, chimp, gorilla} and O ∈ {rhesus,
  marmoset}. D is adjusted; the rule reads `pearson_dist` and `spearman_dist` is reported.
  - Centring by a constant changes no rank, ρ or variance.
  - With the adjusted D the mean is identically 0, so "centred" and "uncentred" are the same numbers.
- **Split-data version (the rule's input).** For s = 0…19:
  - every D(·, rhesus) term uses half 1 of all three apes;
  - every D(·, marmoset) term uses half 2;
  - the outgroups use all their nuclei;
  - each D's covariates are computed on the centroids and counts it uses.
- **Statistic 1.**
  - ρ_s = Spearman(acc_X(rhesus, s), acc_X(marmoset, s)) over the 39 types.
  - The rule reads median_s ρ_s, and requires its 5th percentile over s (numpy, linear) to be > 0.
  - For the median split (the s whose ρ_s is nearest the median, lower s on ties), a 2,000-resample
    type-bootstrap CI and the Fisher CI.
  - Alongside: the full-data ρ with both CIs, and the donor-half sensitivity (below).
- **Donor-half sensitivity.** Valid partitions from `prep3_typesets.json` (≥ 50 per half on the 39
  types): human 9, chimp 12, gorilla 2. Combination k = 0…11 uses human k mod 9, chimp k mod 12 and
  gorilla k mod 2. Half 1 is each partition's `donors_A`. The median ρ is reported.
- **Statistic 2.**
  - **Offset.** On the unadjusted metric values, full data: the mean over types of acc_raw per lineage
    and outgroup, with its type-bootstrap CI.
  - **Detection.** The OLS acc_raw = a + b·Δdet (a and b reported), with
    Δdet_X,i = det_X,i − ½ Σ_{Y ≠ X} det_Y,i.
  - **ρ(acc_human, Δdet), the rule's input.** Per s, the Spearman ρ of the split-data adjusted
    acc_human (averaged over the two outgroups) with Δdet; the median over s is the value read.
  - The unadjusted and full-data versions are reported alongside.
- **Statistic 3 (heterogeneity).**
  - cov_X = median_s of the sample covariance (ddof 1) over types of acc_X(rhesus, half 1, s) and
    acc_X(marmoset, half 2, s).
  - F = cov_human/cov_chimp and cov_human/cov_gorilla. A covariance ≤ 0 is "not detectable", and no F
    is formed.
  - Bootstrap: 2,000 type resamples, seed 42, the same resample for every split. The CI comes from the
    resamples in which both covariances are > 0, and the fraction excluded is reported.
  - Raw variances of acc (full data, per outgroup and averaged) are reported alongside.
- **Statistic 4 (named types).**
  - Full-data adjusted acc averaged over the two outgroups. The top and bottom sixth are rank ≤ 6 from
    each end; a type is named only if both metrics agree.
  - This is done for human, chimp and gorilla. The split-median ranking is reported for stability.
  - The comparison with Jorstad et al. 2023's human-specific types is qualitative. Their statements are
    quoted from the paper with locations, and there is no rule.
- **Rule reading, in order** (on `pearson_dist`).
  1. **median ρ_human ≥ 0.6 and 5th percentile > 0:**
     - if |ρ(acc_human, Δdet)| ≥ 0.4 → "reproducible but tracks detection; no biological claim". The ρ
       after residualising acc on Δdet is reported as a sensitivity.
     - otherwise → "type-specific human acceleration is reproducible";
     - unless chimp and gorilla each also have median ρ ≥ 0.6 with 5th percentile > 0, and both
       covariance-based F CIs contain 1 → "lineage-specific accelerations are general across apes, not
       human-specific", the headline instead. A covariance ≤ 0 in any lineage means this condition is
       not met.
  2. **0.4 ≤ median ρ < 0.6,** or ≥ 0.6 with the 5th percentile ≤ 0 → "partial; replication needed on a
     second tissue".
  3. **median ρ < 0.4** → "lineage-specific acceleration per type is not resolvable at this n".

## R7: direction of divergence (Jorstad)

Rulings Q5–Q7 as written.

- **d_i.** Per pair, from G6's centring. The additional subtraction of the pair's mean displacement is
  the identity, and the script asserts it to 1e-10.
- **Spaces.** The full 11,292-gene space is the rule's. In-span (Q Qᵀ d_i) and out-of-span come from each
  pair's own G6 decomposition, the span of species A's centred centroids.
- **Test comparisons (5, branch-disjoint).** Unsigned |cos|, in this order (index c = 0…4):
  1. human–chimp vs gorilla–rhesus;
  2. human–chimp vs gorilla–marmoset;
  3. human–chimp vs rhesus–marmoset;
  4. human–gorilla vs rhesus–marmoset;
  5. chimp–gorilla vs rhesus–marmoset.
- **Nulls.**
  - For type i in comparison c, the generator is `default_rng([42, c, i])`. It draws 1,000 j with
    replacement from {j ≠ i} (type-mismatched), then 1,000 from {j ≠ i, same R5b class}
    (class-matched).
  - The null value is |cos(d_i of the first pair, d_j of the second)|.
- **Scores per comparison.**
  - The share of the 35 types with a class-matched null whose |cos_ii| exceeds that null's 95th
    percentile.
  - The same share against the type-mismatched null.
  - Astro_1, Micro-PVM_1, OPC_2 and Oligo_1 are scored against the mismatched null only, and reported
    separately.
- **Reliability.**
  - For each pair and type, r_i is the median over s = 0…19 of cos(d_i from half 1, d_i from half 2).
    Both species are split, each half is centred on its own grand centroid, and the cosine is signed.
  - A pair's reliability is the median over types of r_i.
  - **Disattenuation** is reported per comparison: the median_i |cos_ii| / √(r_1 · r_2), with the
    pairs' median reliabilities. It is also given per type where both r_i > 0.
- **Verdict, in order.**
  1. **Guard.** A comparison is "not distinguishable from null at current reliability", and not counted,
     if either pair's median reliability is < 0.5. If fewer than 4 comparisons remain → "underpowered
     at current reliability".
  2. The class-matched share is ≥ 0.80 in at least 4 of the counted comparisons → "divergence directions
     are type-specific and lineage-independent". Whether this holds in-span, out-of-span or both is
     reported by the same criterion.
  3. Otherwise, the mismatched share is > 0.50 in at least 4 counted comparisons → "directions are
     class-specific, not type-specific".
  4. Otherwise → "directions are not reproducible across lineages".
- **Context** (no rule).
  - The six shared-stem comparisons, signed and |cos|, each with its Brownian expectation printed (0.319
    or 0.288).
  - The 9 shared-arm ape–monkey comparisons.
  - HMBA's shared-arm comparisons.

## R1-T: label transfer within species (retina)

Steps 1–6 as pre-registered, with these operational choices.

1. **Species and gene space.**
   - **Species.** The 12 Ensembl mammals: human, cynomolgus, marmoset, tree shrew, mouse, deer mouse,
     squirrel, ferret, pig, sheep, cow, opossum.
   - **Gene space.** The 7,219 human genes: `prep0_orthologs.py`'s all-pairs-consistent intersection
     for the Hahn series. It is recomputed deterministically from the cached tables and saved as a list.
   - **Mapping GEO rows to human genes.** A GEO row maps to a species Ensembl 115 gene if it equals that
     gene's stable ID. Otherwise it maps by gene name: case-insensitive, and a name shared by two genes
     of the species is dropped. The species gene then maps to its human one-to-one partner.
   - Rows mapping to the same gene are summed.
   - **Recovery** is the share of the 7,219 found. A species is retained if its recovery is ≥ 0.85.
   - **Mouse and cynomolgus.** Their original series are identified from the SCP3480 library names and
     joined by cell name. If they cannot be joined, the species is reported and dropped.
2. **Training labels.**
   - The Source Data orthotypes: BC from `Fig3abc`, RGC from `Fig4ab`, with the "Species;" prefix
     stripped. They are joined to the GEO column names.
   - Reported per species and orthotype: the labelled cells found.
   - AC only if the user answers that SCP3480's metadata counts as supplied.
3. **Class gate.**
   - **Markers.** The first block of each species' notebook in `r1t_class_markers.json`.
   - **Matrix.** The species' GEO counts over all rows, CP10K over all rows, then log1p.
   - **Scores.** Each marker is found by name (case-insensitive) or by ID (opossum's `ENSMODG…`), and
     z-scored across the species' cells (ddof 0). Markers with SD 0 are dropped. A class's score is the
     mean z of its present markers.
   - **Assignment.** The class is the argmax. A class with no present marker takes no part.
   - **Check.** ≥ 0.95 of labelled BC cells must gate as bipolar and ≥ 0.95 of labelled RGC cells as
     RGC (amacrine likewise if used). Otherwise the species is dropped and reported.
4. **Classifier** (per species and class).
   - **Features.** log1p CP10K over the species' recovered part of the 7,219 space. No HVGs are added.
   - **PCA.** 50 components, `random_state` 42, fit on all cells gated to that class.
   - **Model.** Multinomial logistic regression (scikit-learn, lbfgs, C = 1.0, `max_iter` 5,000,
     `random_state` 42) on the PC scores.
   - **Training cells.** Labelled cells of that class whose orthotype has ≥ 5 labelled cells, which
     stratified folds need.
   - **Cross-validation.** 5-fold `StratifiedKFold` (shuffle, seed 42). Per-orthotype F1 comes from the
     pooled out-of-fold predictions.
   - **Admission.** F1 ≥ 0.90 and ≥ 30 training cells.
   - **Prediction.** The final model is fit on all training cells and predicts every unlabelled gated
     cell. A prediction is kept if its orthotype is admitted and its probability is ≥ 0.80.
   - **Labelled cells** keep the authors' label, for admitted orthotypes.
   - The fraction kept is reported per orthotype.
5. **Recount.**
   - **Cells** per species and admitted orthotype: labelled plus kept transferred.
   - **Strata.** The GEO library, the cell-name prefix before ":". The guaranteed half is Σ floor(n/2).
   - **Retention.** A species needs ≥ 3 donors or samples, with donors from SCP3480 where known and
     libraries counted as samples.
   - **Selection.**
     - Among subsets with ≥ 4 distinct times and ≥ 20 shared types: the most species first, then more
       distinct times.
     - Further ties: more shared types, then the alphabetical order of the sorted species list.
     - The chosen subset must contain ≥ 2 primates. Otherwise the result is "not run: no qualifying
       series with primates".
   - The full count table is reported.
6. **Validation.**
   - Per admitted orthotype and species: the Pearson r between the labelled-only centroid and the
     transferred-only centroid (log1p CP10K, recovered 7,219 space). Any r below 0.95 is flagged.
   - R1's ρ at probability 0.95 is reported with R1.

**Stop after step 6, and report the recount.**

## The author request

A draft email to Joshua Hahn and Karthik Shekhar, for the user to send. It asks for the species-level
cell-type labels of all annotated cells in GSE237215 and the mouse and macaque sources, keyed by the GEO
cell names, with library and animal IDs. It cites the use and offers attribution. It is placed in
`~/Downloads/gate3_for_adviser/`; I do not send it.

## Run order

1. Commit these amendments.
2. R2, R3 (the mirror runs in the background), R4 on Jorstad, R5 on Jorstad and HMBA, R6, R7.
3. The author-request draft.
4. R1-T steps 1–6. **Stop and report the recount** (`RESULTS_gate3_part1.md`, holding R2–R7 and the
   recount).
5. Then R1, and R4/R5a/R6/R7 on the retina set, then `RESULTS_gate3.md` with the paper decision in the
   rule's own words.

pytest runs before and after, and every stop point is committed.

## Addendum: the AC labels (the user's ruling), before step 2 used any label

Recorded before any R1-T label was used: before step 2's join, any class gate, any classifier and the recount.
R1-T step 1 (species and gene space) had run; it reads no label.

**The ruling** (the user's answer to whether SCP3480's AC labels count as "supplied"), verbatim:

> Option 1, with three conditions recorded before the recount: Provenance. Record in IMPLEMENTATION_NOTES.md how
> the labels were obtained (the public plotting endpoint, the date, no login, the study ID), and commit the label
> file with its md5. The ruling's condition existed to avoid account creation, not to exclude publicly served data;
> that purpose is met. Primary and sensitivity, fixed now. R1's qualification and the R1/R4/R5a statistics use BC +
> RGC + AC as the primary type set; BC + RGC only is reported as a sensitivity, with the count table shown both
> ways. If the two disagree on whether the series qualifies, the primary decides, and the disagreement is reported.
> Same gates. AC orthotypes go through the class-gate check (≥ 0.95 of labelled AC cells gating as amacrine per
> species) and the per-orthotype F1 ≥ 0.90 admission like the others. In any paper, they are cited to Tommasini et
> al. 2026, not Hahn et al. 2023.

**How it is applied.**

1. **Provenance.**
   - **Source.** Broad Single Cell Portal study SCP3480, "Retinal orthotypes (BC, AC, RGC)", retrieved 2026-09-18
     (Step 0) with no login and no account.
   - **Endpoint.** The portal's public plotting endpoint:
     `https://singlecell.broadinstitute.org/single_cell/api/v1/studies/SCP3480/clusters/<C>_cluster.txt?annotation_name=<A>&annotation_type=group&annotation_scope=study&subsample=all`,
     for C ∈ {BC, AC, RGC} and A ∈ {orthotype, donor_id, biosample_id, species__ontology_label}.
   - **The committed label file.** `r1t_scp3480_labels.csv.gz`, rebuilt from the cached responses by
     `r1t_labels.py`. md5 `12779d252abe0ada1d3a937bc1220983`, SHA-256 in `r1t_labels.json`. It holds 163,991 cells:
     AC 64,685, RGC 60,940 and BC 38,366.
   - **Check.** Its BC and RGC labels equal the paper's Source Data on every shared cell.
2. **Primary and sensitivity.**
   - **Primary.** BC + RGC + AC. It decides R1's qualification, and R1, R4 and R5a on the retina set use it.
   - **Sensitivity.** BC + RGC only, with every count table shown both ways.
   - **Disagreement.** If the two disagree on whether the series qualifies, the primary decides and the
     disagreement is reported.
3. **Same gates.**
   - AC orthotypes pass the class-gate check: ≥ 0.95 of a species' labelled AC cells must gate as amacrine.
   - They are admitted per orthotype on held-out F1 ≥ 0.90 with ≥ 30 training cells, like the others.
   - A species failing the AC check is dropped from the primary. For the BC + RGC sensitivity, its BC and RGC checks
     alone decide.
4. **Citation.** AC orthotypes are cited to Tommasini et al. 2026 (Science Advances), not Hahn et al. 2023.

**R1-T step 1 facts** (`r1t_step1_genespace.json`), recorded here because they fix the species entering step 2:
- **Retained, recovery ≥ 0.85:** nine species. Human 0.942, marmoset 0.926, deer mouse 0.949, squirrel 0.987,
  ferret 0.976, pig 0.960, sheep 0.890, cow 0.985, opossum 0.989.
- **Tree shrew:** recovery 0.741, not retained.
- **Cynomolgus and mouse:** dropped. GEO holds no processed per-cell matrix for either (GSE118480 and GSE137400
  hold raw reads; GSE81905 holds aligned BAMs), and the portal copies need an account.
