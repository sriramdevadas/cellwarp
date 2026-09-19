# Gate 3, part 1 (R2–R7 and the R1-T recount): results

**Pre-registration.** Every test ran after the commit that fixed it, on branch `redteam-gate3`:

| commit | subject | fixed |
|---|---|---|
| `fc3c129` | redteam: pre-specified Gate 3 plan | `PLAN.md` (the prompt), `FEASIBILITY.md`, the R5b class map, the R5c TF list |
| `b1ef4da` | redteam: Gate 3 Step 0 amendments | `PLAN.md`'s Step 0 amendments (the Step 0 decisions with R1-T, the marker-list amendment, the R6/R7 addendum and its rulings); `IMPLEMENTATION_NOTES.md`; the R1-T marker list |
| `32f0218` | redteam: Gate 3 R1-T AC-label ruling and label file (before step 2) | the user's ruling on the amacrine labels (an addendum to `IMPLEMENTATION_NOTES.md`) and `r1t_scp3480_labels.csv.gz` (md5 `12779d25…20983`) |

This file, the scripts and one JSON per test are in the next commit.

**Environment.** Unchanged from Gate 1. scikit-learn 1.8.0 and statsmodels 0.14.6 were already in it.

**pytest.** 195 passed before and after.

**Data added (gitignored, under `data/redteam_gate3/`).**
- **GEO count matrices:** the ten GSE237215 subseries matrices, 1.71 GB, their sizes equal to GEO's.
- **R3's mirror:** a log1p CP10K copy of the HMBA h5ad, 20 GB.
- No portal account was created. The SCP3480 labels came from its public plotting endpoint.

## Deviations and operational notes, recorded as they arose

1. **R3's first gate attempt stopped at import.** The driver had resolved the venv's interpreter symlink to
   the base Python. It was fixed and rerun; no output was affected.
2. **R3, "compression marginally stronger under restriction in eleven of twelve comparisons" (S1 Text).**
   - It is read as the larger drop S_pre − S_post. That is the definition that reproduces the deposit's
     own 11 of 12.
   - A lower S_post gives the same counts in both transforms. The post/pre ratio gives 10 of 12 in both.
3. **R3 found a manuscript error that has nothing to do with the transform.**
   - The S14 Table caption says "k = 1 carries the smallest margin in all twelve pair, weighting and
     rotation-arm combinations".
   - On the deposit's own log2 values it is 11 of 12. For Macaque–Marmoset, standardized, post-rotation,
     the k = 3 margin (0.097) is below the k = 1 margin (0.102).
4. **R5c on HMBA.**
   - The five HMBA types without a class (Ependymal, GPi Shell and three dopaminergic groups) cannot take
     the class covariate, so the regression uses the 45 mapped types.
   - Marginal ρ on all 50 types is reported alongside. The notes did not say this; it is a clarification.
5. **R1-T step 1.**
   - The cynomolgus and mouse originals have no public processed matrices, so both were dropped. This was
     recorded in `32f0218`, before any label was used.
   - Parsing the ten wide CSVs took 4.3 h, with no effect on any value.
6. **R1-T step 4's PCA** uses ARPACK on the sparse matrix. It gives the same 50 components as a full PCA
   (tested to 1e-12), without densifying the matrix.
7. **R1-T step 3's amacrine check applies "if present"** (the adviser's wording).
   - No SCP3480 amacrine-labelled cell appears in any GEO matrix; they come from other libraries.
   - The first run treated "absent" as "failed". The rerun reads it as "not applicable". The outcome is
     identical.
8. **Jorstad et al. 2023's statements** are quoted from the NIH author manuscript, PMC10659116.

## R2: the HMBA human-arm offset (descriptive; no rule)

`r2_hmba_offset.json`. HMBA's 50 G4 types.

| | human–macaque | human–marmoset | macaque–marmoset |
|---|---|---|---|
| obs/null, log1p CP10K | 0.245 | 0.261 | 0.171 |
| floored excess, log1p CP10K | **0.229** | **0.241** | **0.150** |
| obs/null, log2(CPM + 1) | 0.386 | 0.391 | 0.241 |
| floored excess, log2(CPM + 1) | 0.366 | 0.367 | 0.215 |

- **Floors.** Per-species primary floors (log1p CP10K): human 0.023, macaque 0.019, marmoset 0.029. In log2:
  0.035, 0.027 and 0.040.
- **The 55-type human–macaque value** (A4): 0.232 in log1p CP10K and 0.360 in log2.
- **Detection.** The median genes detected per nucleus, over types: human **5,046**, macaque 3,930, marmoset
  4,091. Human minus the NHP mean has a per-type median of +1,034 genes (5th–95th percentile −436 to
  +1,793).
- **Distinctiveness.** The median specificity norm: human 106.5, macaque 99.7, marmoset 98.7.
- **Per-type cosine between the human→macaque and human→marmoset displacements** (log1p CP10K):
  - centred: median **0.48** (IQR 0.45–0.52; range 0.31–0.91);
  - raw: 0.52 (IQR 0.49–0.55);
  - in log2: centred 0.54, raw 0.60.
- **What the cosine is not related to.** Neither distinctiveness (ρ 0.01) nor the detection difference
  (ρ 0.06).
- **Brownian expectation.** For the centred cosine, from the shared human-to-catarrhine path:
  28.82/√(57.64 × 85.8) = **0.41**.
- **Common component.** The share of raw displacement energy in the pair's mean vector is 0.50
  (human–macaque), 0.49 (human–marmoset) and **0.48 (macaque–marmoset)**. The cosine between the two human
  pairs' mean vectors is 0.53.

**For the Discussion.**
- In HMBA, both pairs that contain human sit about 0.08 above macaque–marmoset (floored excess 0.229 and
  0.241 against 0.150). The species' floors are small and similar, so the excess is not a floor effect.
- The data show the pattern a uniform human-arm shift predicts, not type-specific acceleration:
  - A type's displacement from human to macaque points the same way as its displacement from human to
    marmoset, with a narrow spread across types (centred cosine 0.48, IQR 0.45–0.52).
  - That is only modestly above the 0.41 the shared human lineage alone would give.
  - Where a type falls in that narrow spread is unrelated to its distinctiveness or to its detection
    difference.
- Human nuclei detect about a thousand more genes each than macaque or marmoset nuclei. That is a depth or
  capture difference in the human arm, and the likeliest source of a shift common to every human type.
- Half of each pair's displacement is a vector shared by all its types. That is equally true of
  macaque–marmoset, so a pair-wide offset is not peculiar to human.
- The human-pair excess should therefore be read as a uniform shift of the human arm, most plausibly
  technical. These data cannot tell a technical offset from a uniform biological one. They give no support
  to type-specific human acceleration.

## R3: every quoted basal-ganglia number, recomputed in log1p CP10K

`r3_transform_policy.py` → `r3_transform_policy.json`.
- **Method.** The deposit's own scripts, byte-identical copies, run in a mirror whose data files hold
  log1p CP10K.
- **Gate (log2 mirror, Human–Macaque Layer 2).** The deposit's results are reproduced at max |Δ| **0.0** over
  158 values, with the CPC1 driver tables identical.
- **Deposit side.** The collector reproduces every quoted deposit value except those in notes 2 and 3 above.
- **Invariant items** (2, 3, 5, 10, 14) are identical in the two transforms.

| # | quoted in the paper | deposit, log2(CPM + 1) | recomputed, log1p CP10K |
|---|---|---|---|
| 1, 4 | the decomposition replicates in three primate pairs; compression at every k, both weightings, all p < 10⁻⁴ (Abstract; M l.68, 164; Fig 2C) | holds in all 36 cells | **holds in all 36 cells** |
| 6 | *mulatta*: compression at every k, p at the floor; "marginally stronger in eleven of twelve" | 11 of 12 | **10 of 12**; compression and floors hold |
| 7 | unscaled rank-1 CPC1 driver "never a canonical marker" (Fig 2C: "the corresponding unscaled fractions are 0") | 0/55, 0/52, 0/52 | **1/55, 3/52, 1/52**: "never" does not hold |
| 8 | standardized canonical-marker drivers 18/55, 7/52, 5/52 | 18/55, 7/52, 5/52 | **7/55**, 7/52, 5/52 |
| 9 | *mulatta* fractions 25/54 and 8/51; retained dimension "falls by one in each pair" | 25/54, 8/51; W2 −1 in both pairs | **29/54, 5/51**; W2 falls by one in Macaque–Marmoset only (W0 there too) |
| 11 | strict ontology restriction: above its own null in all 36 cells; margin wider in 34 of 36; exceptions narrowing by 0.003 and 0.004 | 36; 34; −0.004, −0.003 | 36; **28 of 36**; eight exceptions, the largest −0.017 |
| 12 | at k = 5 the restriction raises S in 11 of 12, at k = 1 it lowers S in 11 of 12; the stratum contrast 11 of 12 each way; the largest shift 0.16 (k ≥ 3) and 0.25 (k = 1) of a margin | 11; 11; 11 and 11; 0.16; 0.25 | **7**; 11; 11 and **7**; **0.23**; **0.43** |
| 13 | length residualization: post-rotation S shifts ≤ 0.06 (mostly ≤ 0.02) and still clears its null; the loading–length correlation "collapses from about 0.24–0.33 to about 0.05–0.11, confirming the direction was removed" | ≤ 0.064 (67% ≤ 0.02); clears; 0.24–0.33 → 0.05–0.11 | ≤ 0.023 (93% ≤ 0.02); clears; **0.15–0.20 → 0.13–0.23: not reduced** |
| 15 | excluding low-n types leaves the compression and its significance unchanged | holds | holds |
| 16 | S14 Table: k = 1 smallest margin "in all twelve"; smallest 0.014 (Human–Marmoset, unscaled, post); largest 0.316; retained dimension p | 11 of 12 (note 3); 0.0137; 0.316; W0 37/40/39, W2 48/49/47 | **9 of 12**; 0.0174 (same cell); 0.317; W0 43/45/44, W2 49/51/49 |
| 17 | Layer 1: obs/null 0.360 pooled, 0.361 restricted; retained dimension 37; same most divergent type; ranking Spearman 0.883 | 0.360, 0.361, 37, SN SOX6 Dopa, 0.883 | **0.232, 0.232, 43**, SN SOX6 Dopa, **0.940** |
| 18 | CPC1 loading vs gene length: pooled ρ ≈ 0.34 (transcript), ≈ 0.44 (span), per-type p < 0.05 in every type; ≈ 0.24 standardized (S2 l.13) | H–Mac 0.341, 0.445; every type; 0.243 | 0.333, 0.436; every type; **0.169** |

**The Methods sentence (proposed; no manuscript file was edited).** "The configuration statistic depends on
the expression transform: on the same 55 human–macaque basal-ganglia types it is 0.36 in log2(CPM + 1) and
0.23 in log1p CP10K. Every statistic in this paper is computed in log1p CP10K, and comparisons are made
within one transform only."

**What R3 changes for the manuscript.**
- **Unchanged in log1p CP10K:** every significance statement (all p at the floor, compression in every
  cell, the *mulatta* and low-n robustness).
- **Transform-dependent:**
  - the unscaled "never a canonical marker";
  - the Human–Macaque marker fraction (18/55 → 7/55);
  - the ontology-restriction counts;
  - the Layer 1 obs/null and retained dimension;
  - the length-residualization check. In log1p CP10K the residualization leaves S essentially unchanged but
    does **not** lower the loading–length correlation, so "confirming the direction was removed" holds only
    in log2.

## R4: two clocks, or one? (Jorstad)

`r4_two_clocks.json`. 39 types; clock A is the median over types of `spearman_dist`.

| pair | Ma | A (`spearman_dist`) | `pearson_dist` | B (floored excess) | in-span ‖·‖² | out-of-span ‖·‖² | in/out | B/A |
|---|---|---|---|---|---|---|---|---|
| human–chimp | 6.40 | 0.079 | 0.048 | 0.122 | 14.7 | 71.0 | 0.208 | 1.540 |
| human–gorilla | 8.60 | 0.077 | 0.050 | 0.109 | 17.7 | 76.0 | 0.233 | 1.417 |
| chimp–gorilla | 8.60 | 0.053 | 0.044 | 0.129 | 11.1 | 69.0 | 0.161 | 2.418 |
| human–rhesus | 28.82 | 0.170 | 0.089 | 0.143 | 45.3 | 123.7 | 0.366 | 0.844 |
| chimp–rhesus | 28.82 | 0.189 | 0.095 | 0.147 | 42.0 | 124.6 | 0.337 | 0.781 |
| gorilla–rhesus | 28.82 | 0.191 | 0.103 | 0.146 | 41.5 | 122.9 | 0.338 | 0.763 |
| human–marmoset | 42.90 | 0.144 | 0.106 | 0.178 | 65.8 | 158.2 | 0.416 | 1.236 |
| chimp–marmoset | 42.90 | 0.168 | 0.122 | 0.187 | 60.8 | 160.1 | 0.380 | 1.111 |
| gorilla–marmoset | 42.90 | 0.164 | 0.120 | 0.159 | 54.9 | 156.9 | 0.350 | 0.970 |
| rhesus–marmoset | 42.90 | 0.196 | 0.122 | 0.179 | 44.3 | 156.0 | 0.284 | 0.913 |

- **Against time** (Spearman ρ, ceiling 0.953):
  - clock A 0.515; `pearson_dist` 0.934; euclidean 0.890;
  - clock B 0.934;
  - in-span 0.890; out-of-span 0.934; in/out 0.756.
- **ρ(A, B) = 0.564.** With `pearson_dist` as A it would be 0.915; with euclidean, 0.830.
- **B/A.** ρ against time −0.40. Its range is 0.76–0.84 within 28.8 Ma and 0.91–1.24 within 42.9 Ma.

**Jorstad reading: the two-clock condition is met, through ρ(A, B) < 0.8.** The other two triggers are not
met: |ρ(B/A, time)| 0.40 and |ρ(in/out, time)| 0.76.
- **Verdict now: "indeterminate".** The two-clock branch needs replication in direction on a second
  dataset, and R1-T produced none (below).
- **Context (no rule).** ρ(A, B) falls below 0.8 because the pre-registered A, `spearman_dist`, puts every
  ape–rhesus pair above the corresponding ape–marmoset pair, against divergence time. `pearson_dist` and
  euclidean do not.

## R5: the per-type divergence rate (Jorstad and HMBA)

`r5_rate.json`. `pearson_dist` is the rule's metric; `spearman_dist` is reported.

**R5a, reproducibility across lineages.**

| | Jorstad, no-shared-arm (15 pairings) | Jorstad, shared-arm (30) | HMBA, shared-arm (3) |
|---|---|---|---|
| `pearson_dist` median ρ | **0.665** (range 0.46–0.80) | 0.759 | 0.749 |
| `spearman_dist` median ρ | 0.370 | 0.453 | 0.632 |

- **Jorstad reading: "partial"** (0.5–0.7).
- The rule's "reproducible" branch needs ≥ 0.7 in Jorstad *and* in the R1 dataset. Jorstad's 0.665 already
  rules it out, whatever the retina set shows.

**Named types (two-metric agreement; thirds of 13 and 16).**
- **Jorstad.**
  - Fast: Astro_1, Micro-PVM_1, Oligo_1, Lamp5_1, Lamp5_Lhx6_1, Sncg_2, Vip_1, Vip_3, Vip_5.
  - Slow: Chandelier_1, L2/3 IT_3, L6 CT_1, L6 IT_1, Pax6_1, Pvalb_2, Pvalb_4, Sst_2.
- **HMBA.**
  - Fast: BAM, COP, ImOligo, LAMP5-LHX6 GABA, OT D1 ICj, STR D1D2 Hybrid MSN, STR TAC3-PLPP4 GABA,
    STR-BF TAC3-PLPP4-LHX8 GABA, STRd D2 StrioMat Hybrid MSN, STRd D2 Striosome MSN.
  - Slow: AMY-SLEA-BNST GABA, BF SKOR1 Glut, GPe MEIS2-SOX6 GABA, GPe SOX6-CTXND1 GABA,
    GPe-NDB-SI LHX6-LHX8-GBX1 GABA, GPi Core, OPC, SN-VTR CALB1 Dopa, SN-VTR-HTH GATA3-TCF7L2 GABA, VIP GABA,
    VTR-HTH Glut, ZI-HTH GABA.
- R5a is "partial", so these are the two-metric sets and not a reproducible ordering.

**R5b, across tissues, at the class level** (mean type rate, `pearson_dist`):

| class | MTG (Jorstad) | BG (HMBA) |
|---|---|---|
| oligodendrocyte | 0.887 (1 type) | 0.728 (4) |
| astrocyte | 0.849 (1) | 0.493 (1) |
| microglia | 0.785 (1) | 0.640 (2) |
| inhibitory neuron | 0.559 (22) | 0.513 (31) |
| OPC | 0.372 (1) | 0.020 (1) |
| excitatory neuron | 0.369 (13) | 0.329 (3) |
| vascular | not in the 39 types | 0.567 (3) |

- **Ordering.** MTG–BG ρ over the six shared classes is **0.771**, with exact permutation p **0.10** (720
  orderings). `spearman_dist` gives 0.714 (p 0.14).
  - **Reading: "conserved" (ρ ≥ 0.7) between MTG and BG,** the only tissue pair. The permutation p, reported
    beside ρ as the adviser asked, shows that six classes cannot establish it.
- **Non-neuronal minus neuronal.** MTG **+0.234** (p 0.080); BG **+0.086** (p 0.358).
  - **Reading:** the same direction (glia faster) in both tissues, but p < 0.05 in neither. So "the
    glia-faster pattern is general" is **not** established.
  - The direction agrees with Jorstad et al.: "Microglia, astrocytes, and oligodendrocytes had more-divergent
    expression across species compared with neurons or oligodendrocyte precursor cells". OPC is among the
    slowest here too.

**R5c, what predicts the rate?** Spearman ρ with the rate (`pearson_dist`; (v) against the non-TF rate):

| predictor | Jorstad | HMBA | identified |
|---|---|---|---|
| (i) class (non-neuronal) | 0.263 | 0.157 | no |
| (ii) specificity norm | 0.037 | 0.049 | no |
| (iii) expression breadth | 0.444 | −0.300 | no (sign differs) |
| (iv) abundance | −0.115 | 0.108 | no |
| (v) TF-specificity conservation (cross-species, TF genes) → non-TF rate | −0.064 | −0.116 | no |

- In the regression of the non-TF rate: breadth has coefficient p 0.004 in Jorstad and 0.063 in HMBA, with
  opposite signs. TF conservation has p 0.27 and 0.019.
- **Reading: "no predictor".**

## R6: lineage-specific acceleration per type (Jorstad)

`r6_lineage_acceleration.json`. The rule reads `pearson_dist`, split-data median over 20 splits.

| lineage | split median ρ | 5th pct | median split's ρ [Fisher; bootstrap] | full-data ρ | donor halves | cov (median) | ρ(acc, Δdet), split |
|---|---|---|---|---|---|---|---|
| human | **0.268** | 0.235 | 0.268 [−0.07, 0.55; −0.05, 0.54] | 0.360 | 0.201 | 4.87 | **−0.054** |
| chimp | 0.160 | 0.074 | 0.163 [−0.18, 0.47; −0.16, 0.47] | 0.211 | 0.098 | 0.99 | −0.068 |
| gorilla | 0.272 | 0.184 | 0.271 [−0.07, 0.55; −0.09, 0.59] | 0.305 | −0.008 | 2.86 | −0.386 |

- **Shared-noise inflation.** The full-data ρ exceeds the split-data median in every lineage: by 0.09
  (human), 0.05 (chimp) and 0.03 (gorilla).
- **`spearman_dist`** (reported): human 0.414, chimp 0.011, gorilla 0.373.
- **Heterogeneity (covariance-based F).**
  - human/chimp 4.92 [0.81, 48.1], with 24% of resamples excluded because a covariance was ≤ 0;
  - human/gorilla 1.70 [0.55, 9.8]. Both CIs contain 1.
- **Lineage-wide offset** (unadjusted `pearson_dist`, full data; mean acc over types):
  - human −0.011 (rhesus) and −0.015 (marmoset);
  - chimp −0.001 and +0.006;
  - gorilla +0.012 and +0.009.
  - Human's type centroids sit slightly closer to the outgroups than the other apes' do. That fits human's
    deeper sequencing. The adjusted acc has mean 0 by construction (ruling Q1).
- **A structural property.**
  - The three lineages' accelerations sum to zero for every type and outgroup:
    acc_human + acc_chimp + acc_gorilla = 0.
  - So a type high on one lineage is low on the others, and the chimp and gorilla lists are partly mirror
    images of the human list rather than independent controls.
  - For example, Chandelier_1 is human-top and gorilla-bottom.
- **Named types (two-metric agreement)** are recorded in the JSON and not interpreted, since the rule did not
  pass. Human top: Chandelier_1, L4 IT_2, L5 IT_2; human bottom: Vip_7.
  - Jorstad et al. report that "neuronal expression diverged more rapidly on the human lineage" and that
    "chimpanzee neuronal subclasses were significantly more similar to gorilla than to human". They state this
    at the subclass level. The type-level ranking here does not resolve it.

**Verdict (rule): "lineage-specific acceleration per type is not resolvable at this n".** The human split
median ρ is 0.268, below 0.4.

## R7: is the direction of a type's divergence reproducible? (Jorstad)

`r7_direction.json`.

**Reliability guard.**
- Every displacement's split-half reliability is 0.95–0.98, so all five comparisons count.
- Caution: A2's halves share every donor, so this measures cell-sampling noise, not donor-level variation.

**Test** (five branch-disjoint comparisons, |cos|). Each cell gives the median |cos| / the share of the 35
types above the class-matched null's 95th percentile / the share above the type-mismatched null's:

| comparison | full space (the rule's) | in-span | out-of-span |
|---|---|---|---|
| human–chimp vs gorilla–rhesus | 0.050 / 0.40 / 0.40 | 0.585 / 0.86 / 0.91 | 0.035 / 0.14 / 0.14 |
| human–chimp vs gorilla–marmoset | 0.049 / 0.29 / 0.23 | 0.583 / 0.83 / 0.91 | 0.034 / 0.11 / 0.14 |
| human–chimp vs rhesus–marmoset | 0.037 / 0.23 / 0.17 | 0.450 / 0.77 / 0.86 | 0.036 / 0.31 / 0.43 |
| human–gorilla vs rhesus–marmoset | 0.038 / 0.29 / 0.29 | 0.489 / 0.89 / 0.97 | 0.075 / 0.60 / 0.63 |
| chimp–gorilla vs rhesus–marmoset | 0.025 / 0.26 / 0.26 | 0.391 / 0.71 / 0.80 | 0.063 / 0.51 / 0.57 |

- The disattenuated median |cos| in the full space is 0.03–0.05.
- The four types alone in their class are reported separately in the JSON.

**Verdict (rule, full space): "directions are not reproducible across lineages".**
- **In-span: "directions are class-specific, not type-specific".** The class-matched share reaches 0.80 in
  three of the five comparisons; the mismatched share exceeds 0.50 in all five.
- **Out-of-span: "not reproducible".**

**Context (no rule).**
- **The six shared-stem comparisons** have signed cosines of 0.235–0.265, against their Brownian expectations
  of 0.288–0.319. The alignment Q5 flagged is there, at about the size shared history predicts.
- **Shared-arm comparisons:** 0.72–0.82 where the outgroup is shared, 0.47–0.49 where the ape is shared.
- **HMBA human–macaque vs human–marmoset:** 0.478, the same number R2 reports.

## R1-T: label transfer within species, and the Step 0 recount

`r1t_step1_genespace.json`, `r1t_steps2to6.json`; labels are in `r1t_scp3480_labels.csv.gz`.

**Step 1: gene space.** The 7,219 human genes are one-to-one in all 12 Hahn Ensembl species, with pairwise
agreement (list in `r1t_genespace_7219.csv`).

| species | GEO nuclei | recovery | retained |
|---|---|---|---|
| human | 184,808 | 0.942 | yes |
| marmoset | 64,000 | 0.926 | yes |
| deer mouse | 47,167 | 0.949 | yes |
| squirrel | 23,999 | 0.987 | yes |
| ferret | 64,000 | 0.976 | yes |
| pig | 88,000 | 0.960 | yes |
| sheep | 74,111 | 0.890 | yes |
| cow | 92,649 | 0.985 | yes |
| opossum | 90,328 | 0.989 | yes |
| tree shrew | 81,902 | **0.741** | **no** |
| cynomolgus, mouse | — | no public processed matrix | **no** |

**Step 2: labels.**
- Labelled cells found in GEO: human 8,495, marmoset 8,568, deer mouse 8,701, squirrel 7,424, ferret 6,146,
  pig 9,451, sheep 3,795, cow 2,607 (no RGC labels), opossum 5,864.
- **No amacrine-labelled cell is in any GEO matrix.** The Tommasini et al. 2026 amacrine data come from other
  libraries. So the primary type set (BC + RGC + AC) coincides with the sensitivity set (BC + RGC), and they
  cannot disagree.

**Step 3: class gate.** The authors' first marker block per species, scored per cell. The pre-registered rule
needs ≥ 0.95 of labelled cells to gate to their class:

| species | labelled BC gating as bipolar | labelled RGC gating as RGC | passes |
|---|---|---|---|
| human | 0.831 | 0.697 | no |
| marmoset | 0.652 | **0.985** | no (BC) |
| deer mouse | 0.796 | 0.900 | no |
| squirrel | 0.573 | 0.735 | no |
| ferret | 0.667 | 0.918 | no |
| pig | 0.754 | 0.917 | no |
| sheep | 0.680 | 0.895 | no |
| cow | 0.685 | (no RGC labels) | no |
| opossum | 0.749 | 0.879 | no |

- **Every species fails the bipolar check.** The misgated cells spread over several classes. Human BC:
  Müller glia 6.0%, horizontal 3.8%, photoreceptor 3.5%, other 2.8%. Human RGC: horizontal 18%.
- **Markers.** Every marker in each species' list was found in eight species. The opossum matrix lacks 25 of
  its notebook's markers, including every `ENSMODG…` ID and CRX, SAG, LHX1 and CABP5, so its gate used the
  rest.
- The pattern fits per-cell scoring of a few markers in sparse nuclear data, where one stray read of a rare
  marker carries a large z. The authors called classes at the cluster level.
- Under the rule, **every species is dropped at step 3.**

**Steps 4 and 6** ran for the record.
- **Classifier admissions** (F1 ≥ 0.90 and ≥ 30 training cells), BC / RGC:
  - human 2 of 14 / **0 of 21**; marmoset 12/14 / 6/21; deer mouse 8/14 / 19/21; squirrel 8/14 / 3/21;
  - ferret 6/13 / 4/21; pig 7/14 / 10/21; sheep 10/14 / 11/20; cow 12/14 / —; opossum 4/14 / 2/20.
- **Validation.** Labelled-only against transferred-only centroids over the 123 admitted cases: median r
  0.987, with 35 below 0.95 (flagged in the JSON).

**Step 5: recount.**
- **Reading: "not run: no subset reaches ≥ 4 distinct times and ≥ 20 shared types".** No species passed step
  3, and primary and sensitivity agree.
- **Context, with no rule.** Ignoring the gate, the transferred counts would give at most **4** shared types
  at ≥ 100 per half on any subset with ≥ 4 distinct times (cow, deer mouse, marmoset, pig, sheep). Human
  reaches ≥ 100 per half in only 2 types (RBC, BC3A). The series would not qualify with or without the gate.

## Where the paper decision stands

- **R1 cannot run.** R1-T gives no qualifying series, so R1's pre-registered consequences stand:
  - R1 is "not run: no qualifying series";
  - the third claim (configuration divergence scales with divergence time) is a single-dataset observation
    (Jorstad), in the Results and not the Abstract;
  - R4 stays "indeterminate".
- **The R5 route is closed.** "Reproducible" needs ≥ 0.7 in Jorstad and in a second dataset. Jorstad is at
  0.665.
- **The R6/R7 route is closed.** R6 reads "not resolvable at this n" and R7 "not reproducible across
  lineages".
- **In the rule's words:** "the material stays as the reproducibility record and the first paper's revision."
  This is already fixed by the Jorstad and HMBA results. The retina set could not have changed it.
- **What remains open.**
  - The author request (Step 0 decision (b)) is drafted, for the user to send. If the full annotations arrive,
    Step 0 is recounted on them. That could qualify a retina series for R1 and for R4's replication; it
    cannot reopen the paper decision.
  - `RESULTS_gate3.md`, with the "What this means" sections, follows the adviser's reading of this report.
