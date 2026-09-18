# Gate 2: results

**Pre-registration.** Every test ran after the commit that fixed it, on branch `redteam-gate2`:

| commit | subject | fixed |
|---|---|---|
| `475e827` | redteam: pre-specified Gate 2 plan | `PLAN.md` (G1–G5, verbatim) and `FEASIBILITY.md` |
| `e55a3dc` | redteam: Gate 2 Step 0 amendments | A1–A7, G6 and the run order, appended to `PLAN.md`; `IMPLEMENTATION_NOTES.md`; every type set and donor partition (`prep3_typesets.json`) |
| `731585d` | redteam: Gate 2 part 1 results | A4, G1, G6 and G2 (`RESULTS_gate2_part1.md`) |
| `68594c4` | redteam: pre-specified Gate 2 part 2 | C1–C3 and the second transform for G4 and G3 (`PLAN.md`, "Part 2 amendments"), with the operational choices (`IMPLEMENTATION_NOTES.md`, "Part 2 addendum") |
| `61e7ef2` | redteam: Gate 2 G3 addendum | the same-species tissue mapping, committed before any Sun2023 or CellHint expression value was read |

This file, the part-2 scripts and one JSON per test are in the final commit. The part-1 verdicts
stand as recorded; the confirmation rules are additive.

**Environment.** Unchanged from Gate 1 (`../gate1/env.txt`). R 4.5.3 was used only to read the NeMO
`.RDS` files.

**pytest.**
- Before part 1: `195 passed in 1.79s`.
- Before part 2: `195 passed in 1.80s`.
- After: `195 passed in 1.83s`.

**Data added in part 2.**
- **CellHint** (the TS-vs-CellHint arm). 3,226,012 cells were streamed from the 9 Census datasets;
  324,447 were selected by `scripts/33_cellhint_replication.py`'s own rule, and 297,514 remain
  after its QC. **The gate passed exactly:** the same 22 types, max |Δ| 4.4e-16 against
  `centroids_cellhint.csv`.
- **Sun2023** (the TMS-vs-Sun2023 arm). The 8 young-control tarballs from OMIX002605, 0.47 GB;
  57,462 cells of the kept types.
  - **The gate was missed.** The re-run Leiden annotation gives 16 types rather than 15:
    hematopoietic stem cell reaches the 200-cell cut. Max |Δ| on the 15 deposited types is 0.49,
    concentrated in smooth muscle, epithelial and NK cells.
  - Every type's centroid correlates with the deposited one at Pearson r ≥ 0.996, and B cell and
    hepatocyte are exact.
  - As pre-registered, the arm is used and reported as **rebuilt, not the exact deposited arm**,
    restricted to the deposited 15 types.

## Deviations and operational notes, recorded as they arose

1. **C1's first run stopped at its own gate (Jorstad, max |Δ| 3.2e-5 against 1e-9).**
   - My C1 code averaged each half's cells in file order, whereas part 1 had averaged them in its
     permuted draw order. float32 sums depend on the order.
   - The script was corrected to rebuild the centroids exactly as part 1 and V4 did. The gate then
     passed at 0.0 in all three datasets.
   - The stopped run wrote no JSON. Its log holds calibration lines only (scale, achieved obs/null)
     and no recovery.
2. **OMIX file names.** The OMIX page lists `.tar`, but the server holds `.tar.gz`, and the eight
   files were fetched under that name. Their md5s are in `prep5_sun2023.json`. The tarballs are
   0.47 GB in total; the addendum's 0.44 GB was the page's listed sizes.
3. **G5** ran in 5 worker processes. Every subset is seeded, so scheduling does not affect a value.
4. **G3's matched-type cross-species comparison** uses those same-species types that also belong
   to G3's 29-type cross-species set, since that set's own tissue restriction must hold. That is 12
   of 13 types for TS vs CellHint, and 10 of 11 for TMS vs Sun2023.

## Part 1, as recorded (unchanged)

| test | verdict |
|---|---|
| A4 (HMBA gate) | passed at the deposit's tolerance: obs/null 0.35982847 reproduced to 7.7e-11 |
| G1 | **profiles are dataset-specific; criterion 1 fails.** Direction change breaks: ρ 0.257 (HMBA), −0.314 (Jorstad) |
| G6 | primary plant model: random direction in HMBA, Jorstad and TS. Secondary: direction change (HMBA); identity axis (Jorstad, TS) |
| A7 (criterion 2) | **criterion 2 not met as pre-specified** |
| G2 | **mixed; tabulate, no verdict** |

## C2: is the "out of span" component divergence or noise?

> **Rule (fixed).** If the cross-species out-of-span fraction exceeds the within-species one by
> ≥ 0.20 in every dataset, the G6 statement stands ("most real divergence lies outside the identity
> span"); otherwise it is narrowed to "the out-of-span component is dominated by within-species
> variation" and the manuscript must not quote the 59–81%.

`c2_span_noise_control.json`. G6's decomposition is applied to the donor-half displacement, over all
cells, with half A defining the span. Each cell gives the median fractions (a), (b), (c), pooled over
types × partitions.

| dataset (types; partitions) | within-species (a, b, c); per-partition (c) range | cross-species, same types (a, b, c) | cross − within, (c) | (c) as G6 reported it | cross ÷ within, median ‖d‖² | noise bound x·y |
|---|---|---|---|---|---|---|
| HMBA (50; 20) | 0.019, 0.219, **0.741**; 0.646–0.812 | 0.076, 0.090, **0.828** | **+0.088** | 0.814 (+0.073) | 7.9 | 0.094 |
| Jorstad (39; 8) | 0.016, 0.102, **0.870**; 0.834–0.919 | 0.227, 0.058, **0.715** | **−0.155** | 0.705 (−0.165) | 12.0 | 0.072 |
| TS (35; 20) | 0.052, 0.290, **0.611**; 0.556–0.649 | 0.299, 0.103, **0.594** | **−0.017** | 0.594 (−0.017) | 5.9 | 0.104 |

**Verdict: narrowed.** "The out-of-span component is dominated by within-species variation", and the
manuscript must not quote the 59–81%.
- In no dataset does the cross-species out-of-span fraction exceed the within-species one by ≥ 0.20.
- Against G6's own reported fractions the reading is the same.

**Also reported, with no rule.**
- The cross-species displacement is 6–12 times larger than the within-species one in squared norm.
- So the adviser's bound on noise's share of the cross-species (c) is 0.07–0.10 in every dataset.

## C3: is cross-arm reproducibility distinctiveness?

> **Rule (fixed).** For each metric: adjusted concordance ≥ 0.7 in the rhesus trio and HMBA →
> "reproducible beyond distinctiveness"; a drop of > 0.3 from unadjusted → "reproducibility is
> substantially distinctiveness".

`c3_distinctiveness_control.json`. Each pair's per-type divergence is rank-residualised within the
pair, on both species' specificity norms and the minimum cell count (V3's adjustment). Each cell
gives the design median over its three pairings, unadjusted → adjusted.

| metric | rhesus trio | HMBA | marmoset trio (no rule) | no shared arm (no rule) | reading |
|---|---|---|---|---|---|
| Procrustes | 0.604 → 0.457 | 0.557 → 0.499 | 0.603 → 0.571 | −0.063 → −0.092 | neither branch |
| `pearson_dist` | 0.911 → **0.923** | 0.881 → **0.749** | 0.952 → 0.909 | 0.858 → 0.754 | **reproducible beyond distinctiveness** |
| `spearman_dist` | 0.848 → 0.754 | 0.867 → 0.632 | 0.948 → 0.862 | 0.444 → 0.418 | neither branch |
| `euclidean` | 0.860 → 0.753 | 0.796 → 0.656 | 0.905 → 0.816 | 0.795 → 0.582 | neither branch |
| `pearson_dist_genestd` | 0.957 → **0.714** | 0.931 → **0.728** | 0.976 → 0.778 | 0.908 → 0.435 | **reproducible beyond distinctiveness** |
| `pearson_dist_specificity` | 0.928 → **0.870** | 0.886 → **0.749** | 0.936 → 0.827 | 0.825 → 0.615 | **reproducible beyond distinctiveness** |

**How the adjusted values vary by comparison.** Fisher CIs use SE 1.06/√(n − 6); every comparison's
bootstrap CIs are in the JSON. Adjusted `spearman_dist` / genestd / Procrustes:

| comparison | `spearman_dist` | genestd | Procrustes |
|---|---|---|---|
| human–rhesus vs chimp–rhesus (n 42) | 0.608 [0.344, 0.782] | 0.714 [0.499, 0.846] | 0.457 [0.146, 0.686] |
| human–rhesus vs gorilla–rhesus (42) | 0.778 [0.601, 0.882] | 0.636 [0.384, 0.800] | 0.532 [0.241, 0.735] |
| chimp–rhesus vs gorilla–rhesus (42) | 0.754 [0.562, 0.869] | 0.727 [0.520, 0.854] | 0.415 [0.095, 0.657] |
| HMBA human–macaque vs human–marmoset (50) | 0.632 [0.406, 0.785] | 0.728 [0.545, 0.845] | 0.669 [0.459, 0.808] |
| HMBA human–macaque vs macaque–marmoset (50) | 0.539 [0.281, 0.724] | 0.681 [0.476, 0.816] | 0.400 [0.110, 0.627] |
| HMBA human–marmoset vs macaque–marmoset (50) | 0.753 [0.583, 0.860] | 0.758 [0.591, 0.863] | 0.499 [0.231, 0.697] |

**Verdict, per metric.**
- **Reproducible beyond distinctiveness:** `pearson_dist`, `pearson_dist_genestd` and
  `pearson_dist_specificity`. The adjusted concordance is ≥ 0.7 in both designs.
- **Neither branch:** `spearman_dist`, `euclidean` and Procrustes. None drops by more than 0.3; the
  largest drop is `spearman_dist` in HMBA, 0.235.
- The prompt expected the displacement metrics to hold and the gene-standardized metric to drop.
  The result runs the other way: gene-standardized holds, and `spearman_dist` does not reach 0.7 in
  HMBA.
- **Context, with no rule.** Without a shared arm, genestd's concordance falls from 0.908 to 0.435
  on adjustment.

## C1: direction change calibrated to displacement

`c1_displacement_confirmation.json`. The direction-change model is rerun at all cells over 20
replicates, with part 1's (and V4's) draws. The rotation amounts a_i are set by bisection so that the
median realised ‖δ_i‖ equals that of the same replicate's random-direction plant.
- **Gate.** Part 1's configuration-calibrated plant is reproduced at max |Δ| 0.0 in HMBA, Jorstad
  and TS, and each replicate's m is identical.
- **Calibration.** Every replicate reached tolerance ("ok").

| dataset | target median ‖δ‖ (random direction) | part 1's median ‖δ‖ (configuration-calibrated) | scale | achieved obs/null (context), median [range] | PCA retention |
|---|---|---|---|---|---|
| HMBA | 2.06 | 0.137 | 5.56 | 0.689 [0.506, 0.731] | 0.824 |
| Jorstad | 2.38 | 0.137 | 5.85 | 0.679 [0.469, 0.738] | 0.882 |
| TS | 5.63 | 0.358 | 5.93 | 0.796 [0.677, 0.853] | 0.917 |

**Recovery at all cells, scored against ‖δ_i‖ (primary),** median over 20 replicates:

| dataset | Procrustes | `pearson_dist` | `spearman_dist` | `euclidean` | `pearson_dist_genestd` | `pearson_dist_specificity` |
|---|---|---|---|---|---|---|
| HMBA | +0.667 | +0.808 | +0.887 | +0.807 | +0.719 | +0.766 |
| Jorstad | +0.654 | +0.846 | +0.895 | +0.857 | +0.753 | +0.844 |
| TS | +0.549 | +0.819 | +0.914 | +0.819 | +0.792 | +0.815 |

**Scored against m, alongside:**
- **HMBA:** 0.639, 0.763, 0.851, 0.765, 0.726, 0.767.
- **Jorstad:** 0.669, 0.806, 0.855, 0.816, 0.759, 0.823.
- **TS:** 0.552, 0.757, 0.858, 0.762, 0.783, 0.789.

**Against the no-plant band.** Every value lies far above its no-plant band. The upper edges are
0.27–0.32 for HMBA and Jorstad (part 1), and 0.32–0.43 for TS (V4's replicates; 1,000 draws).

**Context, with no rule.** At equal displacement, the direction-change plant moves the configuration
to obs/null 0.68–0.80. That is about four times the real cross-species values (0.156 and 0.172), and
above TS's 0.52.

### C1a: G1 confirmation

> **Rule C1a (G1 confirmation, fixed).** Recompute G1's transfer table with the direction-change row
> replaced by C1's values. If ρ ≥ 0.7 in all three models in both new datasets with the sign
> pattern unchanged → "criterion 1 met under displacement-matched calibration; failed under
> configuration-target calibration". Otherwise "criterion 1 failed under both".

| dataset | random direction ρ | identity axis ρ | direction change ρ (C1) | direction change ρ (part 1) | sign pattern |
|---|---|---|---|---|---|
| HMBA | 0.943 | 0.886 | **1.000** | 0.257 | unchanged: Procrustes, genestd, specificity invert |
| Jorstad | 0.943 | 0.886 | **0.943** | −0.314 | unchanged |

**Verdict: "criterion 1 met under displacement-matched calibration; failed under
configuration-target calibration".**

### C1b: criterion 2 confirmation

> **Rule C1b (criterion 2 confirmation, fixed).** A7 unchanged except that the secondary-model
> threshold (≥ 0.5) applies only when the secondary component's G6 median fraction is ≥ 0.20 […]
> Apply to the pre-named candidate `spearman_dist` with C1's direction-change values; report all six
> metrics.

Each cell gives the primary-model recovery / the secondary-model recovery.

| dataset (primary / secondary; secondary's G6 fraction) | `spearman_dist` | genestd | Procrustes | `pearson_dist` | `euclidean` | specificity |
|---|---|---|---|---|---|---|
| HMBA (random / direction change; 0.110, informational) | 0.819 / 0.887 → **passes** | 0.715 / 0.719 → passes | 0.123 → fails | 0.536 → fails | 0.558 → fails | 0.507 → fails |
| Jorstad (random / identity; 0.229, counts) | 0.929 / 0.688 → **passes** | 0.806 / −0.242 → fails | 0.255 / −0.138 → fails | 0.667 / 0.411 → fails | 0.733 / 0.543 → passes | 0.754 / −0.350 → fails |
| TS, reported only (random / identity; 0.299, counts) | 0.906 / 0.781 → passes | 0.826 / −0.654 → fails | fails | fails | 0.633 → fails | fails |

**Verdict: "criterion 2 met under C1b; not met as pre-specified in A7".** `spearman_dist` is the only
metric that passes in both new datasets.

## G4: does the floored statistic track divergence time?

> **Rule (fixed), with A3.** Spearman ρ between the floored excess and divergence time across the
> Jorstad pairs: ≥ 0.8 → the floored statistic tracks divergence time; criterion 3 met (A3: only if
> every pair at 28.8 Ma lies below every pair at 42.9 Ma; ρ ≥ 0.8 with overlap reads as partial);
> 0.5–0.8 → partial; < 0.5 → the statistic is a null test, not a measurement; criterion 3 fails.

`g4_phylogenetic_validity.json`.
- **Primary floor:** 20 stratified cell-level halves per species (donor × dissection strata).
- **Sensitivity floor:** donor halves, only where a species has ≥ 4 donors.
- **Pair obs/null:** 10,000 permutations.
- **Times:** TimeTree, from Step 0.

**Jorstad, 39 types**, pair by pair:

| pair | Ma | obs/null (log1p CP10K) | floor | floored excess | floored excess, sensitivity floor | obs/null (log2 CPM+1) | floored excess (log2) |
|---|---|---|---|---|---|---|---|
| human–chimp | 6.40 | 0.137 | 0.017 | 0.122 | 0.088 | 0.185 | 0.161 |
| human–gorilla | 8.60 | 0.122 | 0.014 | 0.109 | 0.058 | 0.170 | 0.149 |
| chimp–gorilla | 8.60 | 0.145 | 0.019 | 0.129 | 0.085 | 0.176 | 0.148 |
| human–rhesus | 28.82 | 0.156 | 0.016 | 0.143 | — | 0.191 | 0.168 |
| chimp–rhesus | 28.82 | 0.165 | 0.020 | 0.148 | — | 0.189 | 0.158 |
| gorilla–rhesus | 28.82 | 0.160 | 0.017 | 0.146 | — | 0.180 | 0.153 |
| human–marmoset | 42.90 | 0.194 | 0.020 | 0.178 | — | 0.240 | 0.215 |
| chimp–marmoset | 42.90 | 0.207 | 0.025 | 0.187 | — | 0.248 | 0.216 |
| gorilla–marmoset | 42.90 | 0.177 | 0.022 | 0.159 | — | 0.219 | 0.190 |
| rhesus–marmoset | 42.90 | 0.198 | 0.023 | 0.179 | — | 0.238 | 0.207 |

**Floors per species (log1p CP10K).**

| species | primary | sensitivity |
|---|---|---|
| human | 0.012 | 0.055 (9 partitions) |
| chimpanzee | 0.022 | 0.051 (12) |
| gorilla | 0.016 | 0.079 (2) |
| rhesus | 0.019 | none (3 donors) |
| marmoset | 0.027 | none (3 donors) |

**Readings.**

| series | ρ | 28.8 Ma all below 42.9 Ma | level order by median excess |
|---|---|---|---|
| log1p, 39 types (**the rule series**) | 0.934 (ceiling 0.953) | yes | 8.6 < 6.4 < 28.8 < 42.9 |
| log1p, raw obs/null | 0.934 | yes | |
| log1p, 31 types (sensitivity series) | 0.934 | yes | |
| log2, 39 types | 0.814 | yes | 8.6 < 28.8 < 6.4 < 42.9 |
| log2, 31 types | 0.871 | yes | |

- **The rule series in detail.** Within-level ranges: 28.82 Ma [0.143, 0.147]; 42.90 Ma [0.159,
  0.187]. Between-level medians: 6.40 → 0.122; 8.60 → 0.119; 28.82 → 0.146; 42.90 → 0.178. The
  only discordant pair is human–chimp above human–gorilla.
- **log1p vs log2.** The ordering across divergence times is **not the same** in the two
  transforms. Both separate 28.8 from 42.9 Ma, but log2 puts human–chimp (0.161) above two of the
  three 28.8 Ma pairs and above that level's median (0.158).
  Across the 10 pairs the two transforms' floored excess correlates at ρ 0.830.

**HMBA series** (floored excess, primary floor):

| series | human–macaque | human–marmoset | macaque–marmoset | consistent? |
|---|---|---|---|---|
| log1p, 50 types | 0.229 | 0.241 | **0.150** | **no** |
| log2, 50 types | 0.366 | 0.367 | **0.215** | no |
| log1p, 45 types, sensitivity floor | 0.095 | 0.119 | 0.019 | no |

In every version macaque–marmoset (42.9 Ma) sits lowest. On the 50 types no donor partition is
valid, so the sensitivity floor is not computable there.

**Verdict: "met: the floored statistic tracks divergence time; criterion 3 met"** on the Jorstad
series.
- ρ = 0.934, and every 28.8 Ma pair lies below every 42.9 Ma pair.
- The HMBA series is not consistent.
- A6: the series spans 6–43 Ma only. Human–mouse and human–mouse-lemur were omitted, since there
  are no shared cortical types.

## G5: comparability across type counts

> **Rule (fixed).** Floored excess median varies by < 0.10 across n while raw obs/null varies by
> more → the floored statistic is comparable across type counts and can be reported as one number.
> Otherwise the tool reports per-pair significance only, and criterion 3 is downgraded even if G4
> passes.

`g5_type_count_comparability.json`: HMBA human–macaque, 55 types, log1p CP10K, 100 subsets per n.

| n | raw obs/null: median [IQR] | floored excess: median [IQR] | pair floor (median) | subsets with a computable sensitivity floor |
|---|---|---|---|---|
| 15 | 0.169 [0.141, 0.223] | 0.151 [0.128, 0.209] | 0.017 | 70 |
| 25 | 0.235 [0.168, 0.265] | 0.219 [0.152, 0.251] | 0.019 | 59 |
| 35 | 0.240 [0.186, 0.253] | 0.224 [0.168, 0.236] | 0.021 | 27 |
| 45 | 0.236 [0.229, 0.242] | 0.219 [0.213, 0.224] | 0.022 | 8 |
| all 55 | 0.232 | 0.214 | 0.023 | 0 |

**Spread of the five medians:** raw 0.071, floored 0.073.

**Verdict: "the tool reports per-pair significance only; criterion 3 is downgraded even if G4
passes".**
- The floored median spreads by less than 0.10.
- But raw obs/null does not spread by more (0.071 < 0.073). The stratified floor is small (0.017 to
  0.023) and rises slightly with n.

## G3: composition-matched configuration

> **Rule (fixed).** Composition-matched human–mouse obs/null ≤ 0.30 → most of the reported 0.52 is
> composition and protocol […] ≥ 0.45 → composition contributes little to the cross-species value;
> the 0.52 stands, floored. Same-species composition-matched cross-atlas obs/null still above the
> composition-matched cross-species value → protocol dominates even with composition controlled; the
> statistic needs a within-protocol requirement, not a caveat.

`g3_composition_matched.json`.

**Cross-species (TS × TMS).** 29 types over the 15 shared `tissue_general` labels:

| | log1p CP10K (primary) | log2(CPM+1) |
|---|---|---|
| composition-matched (weighted) | **0.505** (k 29, p < 10⁻⁴) | 0.603 |
| unweighted, shared tissues only | 0.489 | 0.589 |
| deposited, all 35 types, no restriction | 0.522 | — |

**Same species (log1p CP10K).**

| pair | shared tissues | types | composition-matched obs/null | unweighted | cross-species, same types | cross-species, 29 types |
|---|---|---|---|---|---|---|
| TS vs CellHint (exact arm) | 11 | 13 | **0.458** | 0.501 | **0.391** (12 types) | 0.505 |
| TMS vs Sun2023 (rebuilt arm) | 6 | 11 | **0.533** | 0.568 | **0.381** (10 types) | 0.505 |

**Verdicts.**
- **Cross-species: "composition contributes little to the cross-species value; the 0.52 stands,
  floored"** (0.505 ≥ 0.45). The species excess over the tissue-matched within-atlas floor (0.03)
  is 0.49.
- **Same species: "protocol dominates even with composition controlled; the statistic needs a
  within-protocol requirement, not a caveat."** On the same types, both same-species atlas pairs
  sit above the cross-species pair. Against the 29-type cross-species value, TMS vs Sun2023 is above
  (0.533) and TS vs CellHint below (0.458).

## Release criteria

| criterion | verdict under the pre-specified rule | verdict under the confirmation rule |
|---|---|---|
| **1.** The benchmark's metric profiles transfer (G1); cross-arm concordance matches the profiles (G2) | G1: **"profiles are dataset-specific; criterion 1 fails."** G2: **"mixed; tabulate, no verdict."** | C1a: **"criterion 1 met under displacement-matched calibration; failed under configuration-target calibration."** G2 has no confirmation rule. C3 reads "reproducible beyond distinctiveness" for `pearson_dist`, genestd and specificity. |
| **2.** The recommended metric recovers the primary plant model (A7; G6 designates it) | **"criterion 2 not met as pre-specified."** | C1b: **"criterion 2 met under C1b; not met as pre-specified in A7."** |
| **3.** The floored statistic tracks divergence time (G4) and is comparable across type counts (G5) | G4: **"met: the floored statistic tracks divergence time; criterion 3 met."** G5: **"the tool reports per-pair significance only; criterion 3 is downgraded even if G4 passes."** | No confirmation rule; unchanged. |

**The positive module's other readings.**
- **G3:** "composition contributes little to the cross-species value; the 0.52 stands, floored"; and
  "protocol dominates even with composition controlled; the statistic needs a within-protocol
  requirement, not a caveat".
- **C2:** G6's out-of-span statement is narrowed ("the out-of-span component is dominated by
  within-species variation").

## What this means for the manuscript

Locations are lines of `docs/submission/plosone/manuscript_combined.txt`, or of `S1_Text.txt` where
named. No manuscript file was edited. Each bullet gives the claim, its location, the reading, and
the test behind it.

- **"observed cross-species disparity is 0.52 times the null median"** (Abstract, l. 22; Results
  §1, l. 49): **supported, floored; a within-protocol requirement is needed** (G3).
  - Tissue-composition matching leaves it at 0.505, with an excess of 0.49 over the tissue-matched
    floor.
  - But two same-species atlases, also composition-matched, sit further apart than human and mouse
    on the same types (0.458 and 0.533 vs 0.391 and 0.381).
- **The basal-ganglia obs/null quoted as 0.360** (S1 Text, l. 29): **transform-dependent; narrowed
  to its space** (A4, G4).
  - It is the deposit's log2(CPM+1) value. In the primary's log1p CP10K space the same 55 types give
    0.232.
  - In G4, log2 raises every HMBA and Jorstad pair's statistic, and changes the Jorstad ordering of
    the shallow divergence levels.
  - The text should name the transform, and should not set 0.360 beside the log1p 0.52.
- **"Per-type divergence rankings … not demonstrably correlated across atlases"** (Abstract,
  l. 22; Results §4, l. 91; Discussion, l. 120): **G2 gives no verdict (mixed).**
  - In harmonized single-tissue designs, at matched phylogenetic depth, pairs sharing an arm
    correlate. Procrustes concordance is 0.56–0.60, with CIs above zero. The alignment-free metrics
    reach 0.85–0.98.
  - Three alignment-free metrics stay ≥ 0.7 after the distinctiveness adjustment (C3).
  - Without a shared arm, Procrustes falls to −0.06.
  - The claim therefore stands only in Gate 1's narrowed form: the Procrustes-residual ranking,
    across atlases.
- **"Per-type divergence rankings are precise within an atlas"** (Abstract, l. 22): **not
  retested in Gate 2.** Gate 1's V7 qualification stands.
- **"In a simulation calibrated to the data, rank recovery peaks at ρ ≈ 0.45"**, and the recovery
  ceiling read as a property of real atlases (Abstract, l. 22; Results §4, l. 94–96; Discussion,
  l. 120): **the narrowing to the Procrustes residual holds in harmonized designs** (G1, C1).
  - Procrustes recovers:
    - random direction: 0.12–0.26;
    - identity axis: −0.13 to −0.14;
    - direction change calibrated to configuration: 0.10–0.20;
    - direction change calibrated to displacement: 0.65–0.67.
  - `spearman_dist` recovers 0.82–0.93 (random direction) and 0.89–0.90 (direction change
    calibrated to displacement).
  - Whether the ceiling "transfers" depends on how the plant is calibrated: C1a against G1.
- **"harmonized, composition-controlled designs … not deeper sequencing"** (Results §4, l. 100;
  Discussion, l. 120): **narrowed** (G3). Composition control does not remove the atlas difference.
  The requirement is harmonized *and* within-protocol.
- **"unmatched protocol can dominate the within-species arm"** (Results §4, l. 100; given there as
  an indication at six landmarks): **supported with composition controlled** (G3; 11 and 13 types).
- **"obs/null is not comparable across analyses with different type counts"** (Results §3, l. 79
  and l. 82; Methods, l. 154): **supported** (G5).
  - The floored statistic is not comparable across type counts either, so the tool reports
    per-pair significance only.
  - The comparisons of obs/null magnitudes on l. 79 and l. 298 should keep that caveat.
- **Criterion 3 for the tool** (not a manuscript claim): the floored statistic orders the Jorstad
  primate pairs by divergence time (G4, ρ 0.93). This does not replicate in HMBA, and it is
  downgraded by G5. The manuscript should not present obs/null as a measure of divergence time.
- **G6's "most cross-species divergence lies outside the identity span, 59–81%"** (a Gate 2
  statement, not in the manuscript): **must not be quoted** (C2). Donor halves of one species already
  put 61–87% of their displacement outside the span.
