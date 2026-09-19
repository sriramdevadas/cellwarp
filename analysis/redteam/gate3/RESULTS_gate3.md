# Gate 3: results (final)

This is the final Gate 3 report. It is assembled from `RESULTS_gate3_part1.md` (commit `62e12fe`) and the JSONs
committed with it. **Nothing was recomputed; no test was rerun for this file.**

Part 1 left five things for the close-out, and this file adds them:
- each rule, quoted verbatim from `PLAN.md`;
- the full R1-T count table, read from `r1t_steps2to6.json`;
- the paper decision, in the R5 rule's words;
- the optional Gate 4 note;
- the "What this means" sections.

`RESULTS_gate3_part1.md` stays as committed.

**Pre-registration.** Every test ran after the commit that fixed it, on branch `redteam-gate3`, which was cut
from `redteam-gate2` at `b8a3ccb`.

| commit | date (−0400) | subject | fixed |
|---|---|---|---|
| `fc3c129` | 2026-09-18 20:41 | redteam: pre-specified Gate 3 plan | `PLAN.md` (the plan, verbatim); `FEASIBILITY.md` (Step 0); the R5b class map; the R5c TF list |
| `b1ef4da` | 2026-09-18 21:42 | redteam: Gate 3 Step 0 amendments | appended verbatim to `PLAN.md`: the Step 0 decisions (which define R1-T), the R1-T marker list, the R6/R7 addendum and its rulings. Also `IMPLEMENTATION_NOTES.md` |
| `32f0218` | 2026-09-19 05:42 | redteam: Gate 3 R1-T AC-label ruling and label file (before step 2) | the ruling on the amacrine labels; `r1t_scp3480_labels.csv.gz` (md5 `12779d25…20983`) |
| `62e12fe` | 2026-09-19 06:04 | redteam: Gate 3 part 1 results (R2-R7, R1-T recount) | `RESULTS_gate3_part1.md`, the scripts, one JSON per test |

This file is in the close-out commit ("redteam: Gate 3 close-out"), together with `../MANUSCRIPT_CORRECTIONS.md` and
`../README.md`.

**Environment.** Unchanged from Gate 1 (`../gate1/env.txt`).

**pytest.** 195 passed before and after part 1, and 195 passed before and after the close-out.

**Data.** Gitignored, under `data/redteam_gate3/`:
- the ten GEO GSE237215 subseries matrices (1.71 GB);
- R3's log1p CP10K mirror of the HMBA h5ad (20 GB);
- the Jorstad and HMBA caches.

No portal account was created. The SCP3480 labels came from the portal's public plotting endpoint.

## Verdicts

| test | verdict, in the rule's words |
|---|---|
| R1-T | **"not run: no subset reaches ≥ 4 distinct times and ≥ 20 shared types"** |
| R1 | **"not run"** |
| R2 | Descriptive, with no rule. The data show a uniform shift of the human arm, not type-specific structure. For the Discussion: most plausibly technical |
| R3 | Recorded, not tested. Every significance statement holds in log1p CP10K. The quoted values in ten items change (items 6–9, 11–13 and 16–18 of the R3 table) |
| R4 | **"indeterminate"**; "the clock result stays confirmatory". The two-clock condition is met on Jorstad, but there is no second dataset |
| R5a | **"partial"**. Jorstad's `pearson_dist` no-shared-arm concordance is 0.665 |
| R5b | By the threshold, **"the rate ordering is conserved across tissues"**: MTG vs BG, the only tissue pair, ρ 0.771, exact permutation p 0.10. **"The glia-faster pattern is general" is not reached** |
| R5c | **"no predictor"** |
| R6 | **"lineage-specific acceleration per type is not resolvable at this n"** |
| R7 | **"directions are not reproducible across lineages"** in the full space. In-span: "directions are class-specific, not type-specific" |
| **Paper decision** | **"the material stays as the reproducibility record and the first paper's revision"**: the second paper is not written |

## Deviations and operational notes

From part 1, unchanged:

1. **R3's first gate attempt stopped at import.** The driver had resolved the venv's interpreter symlink to the
   base Python. It was fixed and rerun; no output was affected.
2. **R3, "compression marginally stronger under restriction in eleven of twelve comparisons" (S1 Text).**
   - It is read as the larger drop S_pre − S_post, which is the definition that reproduces the deposit's own
     11 of 12.
   - A lower S_post gives the same counts in both transforms. The post/pre ratio gives 10 of 12 in both.
3. **R3 found a manuscript error that has nothing to do with the transform.**
   - The S14 Table caption says "k = 1 carries the smallest margin in all twelve pair, weighting and
     rotation-arm combinations".
   - On the deposit's own log2 values it is 11 of 12. For Macaque–Marmoset, standardized, post-rotation, the
     k = 3 margin (0.097) is below the k = 1 margin (0.102).
4. **R5c on HMBA.**
   - The five HMBA types without a class (Ependymal, GPi Shell and three dopaminergic groups) cannot take the
     class covariate, so the regression uses the 45 mapped types.
   - Marginal ρ on all 50 types is reported alongside.
5. **R1-T step 1.**
   - The cynomolgus and mouse originals have no public processed matrices, so both were dropped. This was
     recorded in `32f0218`, before any label was used.
   - Parsing the ten wide CSVs took 4.3 h, with no effect on any value.
6. **R1-T step 4's PCA** uses ARPACK on the sparse matrix. It gives the same 50 components as a full PCA (tested
   to 1e-12).
7. **R1-T step 3's amacrine check applies "if present"** (the adviser's wording).
   - No SCP3480 amacrine-labelled cell appears in any GEO matrix.
   - The first run treated "absent" as "failed"; the rerun reads it as "not applicable". The outcome is
     identical.
8. **Jorstad et al. 2023's statements** are quoted from the NIH author manuscript, PMC10659116.

Added at the close-out, both read from the committed `r1t_steps2to6.json`:

9. **The count table.** The R1-T count table below is rendered from `count_table_guaranteed_half`. The four
   types shared without the gate (BC3A, BC4, BC7, RBC) are read off that same table.
10. **Squirrel's libraries.** Squirrel has two GEO libraries, below the ≥ 3 samples the recount requires. The JSON
    records this (`ge3_samples`), but part 1 did not state it.

## R1-T: label transfer within species, and the Step 0 recount

> The Step 0 bar for R1 (≥ 4 distinct divergence times, ≥ 20 shared
> types at ≥ 100 cells per stratified half in every retained species) is
> **unchanged**.

> 3. **Class gate.** Commit a marker list before use (photoreceptor, bipolar,
>    amacrine, horizontal, RGC, Müller glia, other). Assign every GEO cell of
>    a species to a class by marker score. **Gate check:** ≥ 0.95 of that
>    species' labelled BC cells must gate as bipolar, and ≥ 0.95 of labelled
>    RGC cells as RGC (and AC likewise if present); a species failing the check
>    is dropped from R1-T and reported.

> 5. **Recount Step 0** on the transferred labels with the unchanged bar.
>    **Species-set selection rule:** among subsets with ≥ 4 distinct times and
>    ≥ 20 shared types, take the one with the most species, tie broken by more
>    distinct times; **it must contain at least two primates**, or R1 is
>    "not run: no qualifying series with primates" and the pre-registered
>    consequences stand. Report the full count table regardless.

`r1t_step1_genespace.json` and `r1t_steps2to6.json`; the labels are in `r1t_scp3480_labels.csv.gz`.

**Verdict: "not run: no subset reaches ≥ 4 distinct times and ≥ 20 shared types".**
- No species passed step 3.
- The primary type set (BC + RGC + AC) and the sensitivity set (BC + RGC) agree. They cannot disagree, because no
  amacrine-labelled cell is in GEO.

**Step 1: gene space.** The 7,219 human genes that are one-to-one in all 12 Hahn Ensembl species, with pairwise
agreement (listed in `r1t_genespace_7219.csv`). A species is retained only if ≥ 85% of the space is recovered.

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
| cynomolgus macaque, mouse | — | no public processed matrix | **no** |

**Step 2: labels.**
- **Labelled cells found in GEO:** human 8,495, marmoset 8,568, deer mouse 8,701, squirrel 7,424, ferret 6,146,
  pig 9,451, sheep 3,795, cow 2,607 (no RGC labels), opossum 5,864.
- **No amacrine-labelled cell is in any GEO matrix.** The Tommasini et al. 2026 amacrine data come from other
  libraries.

**Step 3: class gate.** The authors' first marker block per species, scored per cell.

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

- **Every species fails the bipolar check.** Between 57% and 83% of labelled bipolar cells gate as bipolar,
  against the 95% required. Only marmoset's RGCs pass (0.985).
- **Where the misgated cells go.** They spread over several classes. Human BC: Müller glia 6.0%, horizontal 3.8%,
  photoreceptor 3.5%, other 2.8%. Human RGC: horizontal 18%.
- **Markers.** Every listed marker was found in eight species. The opossum matrix lacks 25 of its notebook's
  markers, including every `ENSMODG…` ID and CRX, SAG, LHX1 and CABP5, so its gate used the rest.
- **Why it fails.** The pattern fits per-cell scoring of a few markers in sparse nuclear data, where one stray read
  of a rare marker carries a large z. The authors called classes at the cluster level.
- **Under the rule, every species is dropped at step 3.**

**Steps 4 and 6** ran for the record.
- **Classifier admissions** (F1 ≥ 0.90 and ≥ 30 training cells), BC / RGC:
  - human 2 of 14 / **0 of 21**; marmoset 12/14 / 6/21; deer mouse 8/14 / 19/21; squirrel 8/14 / 3/21;
  - ferret 6/13 / 4/21; pig 7/14 / 10/21; sheep 10/14 / 11/20; cow 12/14 / —; opossum 4/14 / 2/20.
- **Validation.** Labelled-only against transferred-only centroids over the 123 admitted cases: median r 0.987,
  minimum 0.435, 35 below 0.95 (flagged in the JSON).

**Step 5: the full count table** (`count_table_guaranteed_half`).
- **What the table shows.** Cells per stratified half: Σ floor(n/2) over GEO libraries, for labelled plus kept
  transferred cells of each admitted orthotype.
- **The gate is ignored here.** Every species failed step 3, so under the rule none enters the recount. The table
  shows what the transferred labels give if it had passed.
- **Formatting.** Bold marks ≥ 100, the Step 0 bar; · is 0.
- **Omitted row.** RGC orthotype 3 was admitted in no species (F1 0.35–0.84), so it has no row.

| orthotype | human | marmoset | deer mouse | squirrel | ferret | pig | sheep | cow | opossum |
|---|---|---|---|---|---|---|---|---|---|
| BC1A | · | **1,355** | · | **144** | · | **656** | **417** | **126** | · |
| BC1B | · | · | · | 40 | · | · | · | · | · |
| BC2 | · | **259** | **230** | **109** | 65 | · | · | · | **113** |
| BC3A | **216** | **305** | **133** | **178** | 38 | **3,474** | **530** | **677** | **105** |
| BC3B | · | **888** | · | · | **206** | **221** | **349** | **497** | · |
| BC4 | · | **628** | **282** | · | **446** | **145** | **161** | **183** | · |
| BC5A | · | **1,110** | **230** | · | · | · | **114** | **167** | · |
| BC5B | · | · | · | · | · | · | · | **112** | · |
| BC5C | · | **892** | 39 | · | · | · | · | **196** | **157** |
| BC5D | · | **143** | · | · | · | · | 78 | **129** | · |
| BC6 | · | 80 | **149** | 45 | · | · | **155** | **151** | · |
| BC7 | · | **650** | **149** | 66 | · | **203** | **186** | **350** | · |
| BC8/9 | · | **321** | · | 61 | 79 | **383** | **165** | **340** | · |
| RBC | **2,083** | **403** | **1,667** | **254** | **3,897** | **5,449** | **9,156** | **8,763** | **5,892** |
| RGC 1 | · | · | **229** | · | · | · | 40 | · | · |
| RGC 2 | · | **292** | **145** | · | · | · | **257** | · | · |
| RGC 4 | · | · | 52 | · | · | · | · | · | · |
| RGC 5 | · | · | 75 | · | · | · | · | · | · |
| RGC 6 | · | · | **256** | · | · | · | · | · | · |
| RGC 7 | · | **116** | **214** | · | · | · | 38 | · | · |
| RGC 8 | · | **304** | · | · | · | · | · | · | · |
| RGC 9 | · | · | **185** | · | · | **176** | · | · | · |
| RGC 10 | · | · | **235** | · | · | **181** | 78 | · | · |
| RGC 11 | · | · | **170** | · | · | **117** | 29 | · | · |
| RGC 12 | · | **193** | **324** | **281** | · | · | 50 | · | · |
| RGC 13 | · | 93 | **142** | · | **241** | **163** | 29 | · | · |
| RGC 14 | · | · | **302** | **463** | · | **325** | 49 | · | · |
| RGC 15 | · | · | **305** | · | · | · | · | · | · |
| RGC 16 | · | · | **462** | · | · | **641** | **155** | · | · |
| RGC 17 | · | · | **383** | **167** | **115** | **388** | 21 | · | · |
| RGC 18 | · | 45 | **464** | · | **286** | **332** | · | · | **301** |
| RGC 19 | · | · | **145** | · | **217** | 55 | · | · | **167** |
| RGC 20 | · | · | **261** | · | · | **157** | · | · | · |
| RGC 21 | · | · | **363** | · | · | · | 35 | · | · |
| **types at ≥ 100 per half** | **2** | **15** | **24** | **7** | **7** | **16** | **11** | **12** | **6** |
| GEO libraries (≥ 3 needed) | 24 | 8 | 8 | 2 | 8 | 11 | 8 | 10 | 11 |
| passes step 3 | no | no | no | no | no | no | no | no | no |

The table is the same in the primary and sensitivity versions, since there are no amacrine rows.

**The class-gate failure is not what closes the series.** A different gate, or no gate, would not change the
outcome, for four reasons:
1. **Even without the gate, at most 4 types are shared.** The best subset with ≥ 4 distinct times is cow, deer
   mouse, marmoset, pig and sheep, and it shares only BC3A, BC4, BC7 and RBC at ≥ 100 per half. The bar is 20.
   Human reaches ≥ 100 per half in only 2 types (RBC, BC3A), and squirrel has only 2 libraries.
2. **The mouse and macaque processed counts are login-gated.** GEO holds no processed per-cell matrix for the
   cynomolgus macaque or mouse originals: GSE118480 and GSE137400 hold raw reads, and GSE81905 holds aligned BAMs.
   The portal copies need an account, which the adviser's ruling excludes ("No portal accounts").
3. **Tree shrew's gene recovery is 0.741, below the 85% the rule requires.**
4. **AC-labelled cells are absent from GEO.** The 42 amacrine orthotypes cannot add rows.

The shortage is labelled cells at depth: the public labels are capped near 200 cells per species cluster
(`FEASIBILITY.md`). Only the authors' full per-cell annotations could change that. See the optional addendum.

## R1: G4 replication

> **Rule (fixed).** Spearman ρ(floored excess, divergence time) ≥ 0.8 **and**
> every pair at each depth level lies below every pair at the next deeper
> level with ≥ 2 pairs → "replicated". ρ ≥ 0.8 with overlap → "partial".
> < 0.5 → "not replicated". Report the raw obs/null series and the log2 series
> alongside, and whether their orderings agree with the primary.
>
> The paper's third claim is written as follows, depending on the verdict:
> replicated → "configuration divergence scales with divergence time in two
> independent multi-species designs"; partial → "…in cortex, with partial
> support in [tissue]"; not replicated → the claim is reported as a
> single-dataset observation in the Results and not in the Abstract.

**Verdict: "not run".** R1-T gives no qualifying series.
- **The pre-registered consequence.** It was proposed in `FEASIBILITY.md` and approved with the Step 0 decisions
  (`b1ef4da`): "R1 is recorded as 'not run: no qualifying series'. The third claim is then written as a
  single-dataset observation, the rule's own consequence for 'not replicated'."
- **So the configuration clock is a single-dataset observation.** It is G4's Jorstad series (ρ 0.934), reported in
  the Results and not in the Abstract.
- **Knock-on effects.** R4 stays "indeterminate". R4 and R5a have no retina set.

## R2: the HMBA human-arm offset (descriptive; no rule)

> In HMBA, every pair containing human sits ~0.08 above macaque–marmoset.
> Report: per-species primary floors; the human-vs-NHP and NHP-vs-NHP
> obs/null in both transforms; per-type distinctiveness (specificity norm)
> and detection rate by species; and the fraction of each type's human–macaque
> displacement that is shared with human–marmoset (cosine between the two
> displacement vectors, per type). A human-specific technical offset predicts
> high cosines and a uniform shift; a biological human acceleration predicts
> type-specific structure. Report which pattern the data show, in one
> paragraph, for the paper's Discussion.

`r2_hmba_offset.json`. HMBA's 50 G4 types.

| | human–macaque | human–marmoset | macaque–marmoset |
|---|---|---|---|
| obs/null, log1p CP10K | 0.245 | 0.261 | 0.171 |
| floored excess, log1p CP10K | **0.229** | **0.241** | **0.150** |
| obs/null, log2(CPM + 1) | 0.386 | 0.391 | 0.241 |
| floored excess, log2(CPM + 1) | 0.366 | 0.367 | 0.215 |

- **Floors.** Per-species primary floors in log1p CP10K: human 0.023, macaque 0.019, marmoset 0.029. In log2: 0.035,
  0.027, 0.040.
- **The 55-type human–macaque value** (A4): 0.232 in log1p CP10K and 0.360 in log2.
- **Detection.** The median genes detected per nucleus, over types: human **5,046**, macaque 3,930, marmoset 4,091.
  Human minus the NHP mean has a per-type median of +1,034 genes (5th–95th percentile −436 to +1,793).
- **Distinctiveness.** The median specificity norm: human 106.5, macaque 99.7, marmoset 98.7.
- **Per-type cosine between the human→macaque and human→marmoset displacements** (log1p CP10K):
  - centred: median **0.48** (IQR 0.45–0.52; range 0.31–0.91);
  - raw: 0.52 (IQR 0.49–0.55);
  - in log2: centred 0.54, raw 0.60.
- **What the cosine is not related to.** Neither distinctiveness (ρ 0.01) nor the detection difference (ρ 0.06).
- **Brownian expectation** for the centred cosine, from the shared human-to-catarrhine path:
  28.82/√(57.64 × 85.8) = **0.41**.
- **Common component.** The share of raw displacement energy in the pair's mean vector is 0.50 (human–macaque),
  0.49 (human–marmoset) and **0.48 (macaque–marmoset)**. The cosine between the two human pairs' mean vectors
  is 0.53.

**Which pattern the data show: the uniform shift, not type-specific structure.** The cosines are narrow and
moderate (0.48) rather than high.

**The paragraph, for the Discussion.** In HMBA, both pairs that contain human sit about 0.08 above
macaque–marmoset (floored excess 0.229 and 0.241 against 0.150), and the species' floors are small and similar,
so the excess is not a floor effect. The data show the pattern a uniform human-arm shift predicts rather than
type-specific acceleration: a type's displacement from human to macaque points the same way as its displacement
from human to marmoset, with a narrow spread across types (centred cosine 0.48, IQR 0.45–0.52), only modestly
above the 0.41 that the shared human lineage alone would give, and where a type falls in that spread is unrelated
to its distinctiveness or to its detection difference. Human nuclei detect about a thousand more genes each than
macaque or marmoset nuclei, a depth or capture difference in the human arm and the likeliest source of a shift
common to every human type. Half of each pair's displacement is a vector shared by all its types, and that is
equally true of macaque–marmoset, so a pair-wide offset is not peculiar to human. The human-pair excess is
therefore best read as a uniform shift of the human arm, most plausibly technical; these data cannot distinguish
a technical offset from a uniform biological one, and they give no support to type-specific human acceleration.

## R3: every quoted basal-ganglia number, recomputed in log1p CP10K

> Adopt log1p CP10K as the primary space for every statistic in the paper.
> Every number quoted from the basal-ganglia deposit is recomputed in that
> space; the deposit's log2 values are given as sensitivity with the transform
> named. Add a one-line note in Methods that the configuration statistic is
> transform-dependent (0.36 vs 0.23 on the same 55 types) and that
> comparisons are made within one transform only.

R3 is recorded, not tested. The output is `r3_transform_policy.py` → `r3_transform_policy.json`.
- **Method.** The deposit's own scripts, byte-identical copies, run in a mirror whose data files hold log1p CP10K.
- **Gate** (log2 mirror, Human–Macaque Layer 2). The deposit's results are reproduced at max |Δ| **0.0** over 158
  values, and the CPC1 driver tables are identical.
- **Deposit side.** The collector reproduces every quoted deposit value except those in notes 2 and 3 above.
- **Invariant items** (2, 3, 5, 10, 14) are identical in the two transforms.

"M" is `docs/submission/plosone/manuscript_combined.txt`; "S1" and "S2" are `S1_Text.txt` and `S2_Text.txt`.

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

**The Methods sentence** (proposed; no manuscript file was edited). "The configuration statistic depends on the
expression transform: on the same 55 human–macaque basal-ganglia types it is 0.36 in log2(CPM + 1) and 0.23 in
log1p CP10K. Every statistic in this paper is computed in log1p CP10K, and comparisons are made within one transform
only."

**What R3 changes.**
- **Unchanged in log1p CP10K:** every significance statement. All p are at the floor, there is compression in every
  cell, and the *mulatta* and low-n robustness hold.
- **Transform-dependent:**
  - the unscaled "never a canonical marker";
  - the Human–Macaque marker fraction (18/55 → 7/55);
  - the ontology-restriction counts;
  - the Layer 1 obs/null and retained dimension;
  - the length-residualization check. In log1p CP10K the residualization leaves S essentially unchanged but does
    **not** lower the loading–length correlation, so "confirming the direction was removed" holds only in log2.
- **Wrong in either transform:** "k = 1 smallest margin in all twelve" (note 3).

## R4: two clocks, or one? (Jorstad)

> **Rule (fixed).**
> - ρ(A, B) ≥ 0.9 across pairs and no trend in B/A with time (|ρ| < 0.5) →
>   **"one clock"**: the configuration statistic is redundant with per-type
>   divergence, and the clock result is confirmatory. It is reported in the
>   Results and does not lead the paper.
> - ρ(A, B) < 0.8, or a trend in B/A with |ρ| ≥ 0.8, or an in-span/out-of-span
>   ratio that trends with time at |ρ| ≥ 0.8, **replicated in direction on the
>   R1 dataset** → **"two clocks"**: the relational geometry of the cell-type
>   map evolves on a schedule distinguishable from per-type displacement. This
>   is a headline candidate.
> - Anything else, or no second dataset → **"indeterminate"**; the clock result
>   stays confirmatory.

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

**Verdict: "indeterminate"; "the clock result stays confirmatory".**
- **Jorstad meets the two-clock condition** through ρ(A, B) < 0.8. The other two triggers are not met:
  |ρ(B/A, time)| is 0.40 and |ρ(in/out, time)| is 0.76.
- **There is no second dataset.** The "two clocks" branch needs replication in direction on the R1 dataset, and
  R1-T produced none.
- **Context, with no rule.** ρ(A, B) falls below 0.8 because the pre-registered clock A, `spearman_dist`, puts every
  ape–rhesus pair above the corresponding ape–marmoset pair, against divergence time. `pearson_dist` and
  euclidean do not.

## R5: the per-type divergence rate (Jorstad and HMBA)

> **Rule (fixed).**
> - R5a: `pearson_dist` no-shared-arm concordance ≥ 0.7 in Jorstad and in the
>   R1 dataset → "the per-type rate ordering is reproducible across lineages";
>   < 0.5 → "not reproducible"; between → "partial".
> - R5b: class-level ordering ρ ≥ 0.7 between every tissue pair → "the rate
>   ordering is conserved across tissues"; the non-neuronal-vs-neuronal
>   contrast in the same direction in every tissue (permutation p < 0.05 in
>   each) → "the glia-faster pattern is general".
> - R5c: a predictor with |ρ| ≥ 0.5, the same sign in every dataset, and
>   surviving class as a covariate → "predictor identified"; otherwise "no
>   predictor".

The Step 0 decisions add two notes (`b1ef4da`):
- **R5c.** "predictor (v) is a cross-species quantity on a gene set disjoint from the outcome (TF conservation
  predicting non-TF divergence). Report it under that description; (i)–(iv) are the within-species predictors."
- **R5b.** "with one tissue pair and seven classes, report the permutation p beside ρ; the rule stands."

`r5_rate.json`. `pearson_dist` is the rule's metric; `spearman_dist` is reported alongside.

**R5a, reproducibility across lineages.**

| | Jorstad, no shared arm (15 pairings) | Jorstad, shared arm (30) | HMBA, shared arm (3) |
|---|---|---|---|
| `pearson_dist` median ρ | **0.665** (range 0.46–0.80) | 0.759 | 0.749 |
| `spearman_dist` median ρ | 0.370 | 0.453 | 0.632 |

**Verdict R5a: "partial"** (Jorstad, 0.5–0.7). "Reproducible" needs ≥ 0.7 in Jorstad and in the R1 dataset.
Jorstad's 0.665 rules it out, whatever a retina set would show.

**Named types** (two-metric agreement; thirds of 13 in Jorstad and 16 in HMBA). R5a is "partial", so these are
the two-metric sets, not a reproducible ordering.
- **Jorstad.**
  - Fast: Astro_1, Micro-PVM_1, Oligo_1, Lamp5_1, Lamp5_Lhx6_1, Sncg_2, Vip_1, Vip_3, Vip_5.
  - Slow: Chandelier_1, L2/3 IT_3, L6 CT_1, L6 IT_1, Pax6_1, Pvalb_2, Pvalb_4, Sst_2.
- **HMBA.**
  - Fast: BAM, COP, ImOligo, LAMP5-LHX6 GABA, OT D1 ICj, STR D1D2 Hybrid MSN, STR TAC3-PLPP4 GABA,
    STR-BF TAC3-PLPP4-LHX8 GABA, STRd D2 StrioMat Hybrid MSN, STRd D2 Striosome MSN.
  - Slow: AMY-SLEA-BNST GABA, BF SKOR1 Glut, GPe MEIS2-SOX6 GABA, GPe SOX6-CTXND1 GABA,
    GPe-NDB-SI LHX6-LHX8-GBX1 GABA, GPi Core, OPC, SN-VTR CALB1 Dopa, SN-VTR-HTH GATA3-TCF7L2 GABA, VIP GABA,
    VTR-HTH Glut, ZI-HTH GABA.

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

- **Ordering.** Over the six shared classes, the MTG–BG ρ is **0.771**, with exact permutation p **0.10** (720
  orderings). `spearman_dist` gives 0.714 (p 0.14).
- **Contrast** (non-neuronal minus neuronal): MTG **+0.234** (p 0.080), BG **+0.086** (p 0.358).

**Verdict R5b.**
- **Ordering: "the rate ordering is conserved across tissues"**, by the threshold, between MTG and BG, the only
  tissue pair. The permutation p, reported beside ρ as the Step 0 note requires, shows that six classes cannot
  establish it.
- **Contrast: "the glia-faster pattern is general" is not reached.** Glia are faster in both tissues, but p < 0.05
  in neither.
- **Agreement with Jorstad et al.** The direction agrees with their statement: "Microglia, astrocytes, and
  oligodendrocytes had more-divergent expression across species compared with neurons or oligodendrocyte precursor
  cells". OPC is among the slowest here too.

**R5c, what predicts the rate?** Spearman ρ with the rate (`pearson_dist`). Predictor (v) is taken against the
non-TF rate.

| predictor | Jorstad | HMBA | identified |
|---|---|---|---|
| (i) class (non-neuronal) | 0.263 | 0.157 | no |
| (ii) specificity norm | 0.037 | 0.049 | no |
| (iii) expression breadth | 0.444 | −0.300 | no (sign differs) |
| (iv) abundance | −0.115 | 0.108 | no |
| (v) TF-specificity conservation (cross-species, TF genes) → non-TF rate | −0.064 | −0.116 | no |

- **The regression of the non-TF rate.** Breadth's coefficient has p 0.004 in Jorstad and 0.063 in HMBA, with
  opposite signs. TF conservation has p 0.27 and 0.019.
- **Verdict R5c: "no predictor".**

## R6: lineage-specific acceleration per type (Jorstad)

> **Rule (fixed).**
> - Centred acc_human reproduces across outgroups at ρ ≥ 0.6 with CI
>   excluding 0, and is not explained by Δdetection (|ρ| < 0.4) →
>   **"type-specific human acceleration is reproducible"**. If gorilla and
>   chimp reproduce equally well with similar heterogeneity → the finding is
>   **"lineage-specific accelerations are general across apes, not
>   human-specific"**, which is reported as the headline instead.
> - ρ between 0.4 and 0.6 → "partial; replication needed on a second tissue"
>   (the retina set, if it qualifies, or HMBA's human–macaque vs
>   human–marmoset as a weaker check).
> - ρ < 0.4 → "lineage-specific acceleration per type is not resolvable at
>   this n"; recorded, no biological claim.

As amended by the rulings (`b1ef4da`):

> **Q2 — accepted, strengthened.** The rule's input is the split-data
> version: each ape's nuclei split by A2's stratified cell-level split;
> acc_X(rhesus) from half 1 and acc_X(marmoset) from half 2, for all three apes
> in every term of acc. Use **20 splits**; the rule reads the median ρ over
> splits and requires the 5th percentile over splits to exceed 0 in place of
> "CI excluding 0".

> **Q3 — accepted.** Add the branch: ρ ≥ 0.6 (per Q2) with |ρ(acc_human,
> Δdetection)| ≥ 0.4 → "reproducible but tracks detection; no biological
> claim".

`r6_lineage_acceleration.json`. The rule reads `pearson_dist`, as the split-data median over 20 splits.

| lineage | split median ρ | 5th pct | median split's ρ [Fisher; bootstrap] | full-data ρ | donor halves | cov (median) | ρ(acc, Δdet), split |
|---|---|---|---|---|---|---|---|
| human | **0.268** | 0.235 | 0.268 [−0.07, 0.55; −0.05, 0.54] | 0.360 | 0.201 | 4.87 | **−0.054** |
| chimp | 0.160 | 0.074 | 0.163 [−0.18, 0.47; −0.16, 0.47] | 0.211 | 0.098 | 0.99 | −0.068 |
| gorilla | 0.272 | 0.184 | 0.271 [−0.07, 0.55; −0.09, 0.59] | 0.305 | −0.008 | 2.86 | −0.386 |

- **Shared-noise inflation.** The full-data ρ exceeds the split-data median in every lineage: by 0.09 (human),
  0.05 (chimp) and 0.03 (gorilla).
- **`spearman_dist`** (reported): human 0.414, chimp 0.011, gorilla 0.373.
- **Heterogeneity** (covariance-based F). Both CIs contain 1.
  - human/chimp: 4.92 [0.81, 48.1], with 24% of resamples excluded because a covariance was ≤ 0;
  - human/gorilla: 1.70 [0.55, 9.8].
- **Lineage-wide offset** (unadjusted `pearson_dist`, full data; mean acc over types):
  - human −0.011 (rhesus) and −0.015 (marmoset);
  - chimp −0.001 and +0.006;
  - gorilla +0.012 and +0.009.
  - Human's type centroids sit slightly closer to the outgroups than the other apes' do, which fits human's deeper
    sequencing. The adjusted acc has mean 0 by construction (ruling Q1).
- **A structural property.**
  - The three lineages' accelerations sum to zero for every type and outgroup:
    acc_human + acc_chimp + acc_gorilla = 0.
  - So a type high on one lineage is low on the others. The chimp and gorilla lists are partly mirror images of
    the human list rather than independent controls.
  - For example, Chandelier_1 is human-top and gorilla-bottom.
- **Named types** (two-metric agreement). They are recorded in the JSON and not interpreted, since the rule did not
  pass. Human top: Chandelier_1, L4 IT_2, L5 IT_2; human bottom: Vip_7.
- **Jorstad et al.** report that "neuronal expression diverged more rapidly on the human lineage" and that
  "chimpanzee neuronal subclasses were significantly more similar to gorilla than to human". They state this at
  the subclass level. The type-level ranking here does not resolve it.

**Verdict: "lineage-specific acceleration per type is not resolvable at this n"; recorded, no biological
claim.** The human split median ρ is 0.268, below 0.4.

## R7: is the direction of a type's divergence reproducible? (Jorstad)

> **Rule (fixed).**
> - In the no-shared-arm comparisons, the type-matched cosine exceeds the
>   class-matched null's 95th percentile in ≥ 80% of types, in at least 4 of
>   the 6 comparisons → **"divergence directions are type-specific and
>   lineage-independent"**. Report whether this holds in-span, out-of-span,
>   or both.
> - Exceeds the type-mismatched null but not the class-matched null in most
>   types → "directions are class-specific, not type-specific".
> - Otherwise → "directions are not reproducible across lineages".

As amended by the rulings (`b1ef4da`):

> **Q5 — option (a), with a reliability guard.** The test uses the five
> branch-disjoint comparisons (human–chimp vs gorilla–rhesus; human–chimp vs
> gorilla–marmoset; human–chimp, human–gorilla and chimp–gorilla vs
> rhesus–marmoset), unsigned |cosine| against |cosine| nulls, "at least 4 of
> the 5". […] The rule reads the **observed** values; add a fourth
> branch, read before the others: if the median reliability of either
> displacement in a comparison is < 0.5, that comparison is "not
> distinguishable from null at current reliability" and does not count
> toward the 4 of 5. If fewer than 4 comparisons remain, R7's verdict is
> "underpowered at current reliability", not "directions are not
> reproducible".

`r7_direction.json`.

**Reliability guard.**
- Every displacement's split-half reliability is 0.95–0.98. So the fourth branch does not apply, and all five
  comparisons count.
- Caution: A2's halves share every donor, so this measures cell-sampling noise, not donor-level variation.

**The test.** Five branch-disjoint comparisons, scored on |cos|. Each cell gives three numbers:
- the median |cos|;
- the share of the 35 types above the class-matched null's 95th percentile;
- the share above the type-mismatched null's 95th percentile.

| comparison | full space (the rule's) | in-span | out-of-span |
|---|---|---|---|
| human–chimp vs gorilla–rhesus | 0.050 / 0.40 / 0.40 | 0.585 / 0.86 / 0.91 | 0.035 / 0.14 / 0.14 |
| human–chimp vs gorilla–marmoset | 0.049 / 0.29 / 0.23 | 0.583 / 0.83 / 0.91 | 0.034 / 0.11 / 0.14 |
| human–chimp vs rhesus–marmoset | 0.037 / 0.23 / 0.17 | 0.450 / 0.77 / 0.86 | 0.036 / 0.31 / 0.43 |
| human–gorilla vs rhesus–marmoset | 0.038 / 0.29 / 0.29 | 0.489 / 0.89 / 0.97 | 0.075 / 0.60 / 0.63 |
| chimp–gorilla vs rhesus–marmoset | 0.025 / 0.26 / 0.26 | 0.391 / 0.71 / 0.80 | 0.063 / 0.51 / 0.57 |

- The disattenuated median |cos| in the full space is 0.03–0.05.
- The four types alone in their class (Astro_1, Micro-PVM_1, OPC_2, Oligo_1; ruling Q6) are reported separately in
  the JSON.

**Verdict.**
- **Full space (the rule's): "directions are not reproducible across lineages".**
- **In-span: "directions are class-specific, not type-specific".** The class-matched share reaches 0.80 in three of
  the five comparisons, and the mismatched share exceeds 0.50 in all five.
- **Out-of-span:** not reproducible.

**Context, with no rule.**
- **The six shared-stem comparisons** have signed cosines of 0.235–0.265, against their Brownian expectations of
  0.288–0.319. The alignment that ruling Q5 flagged is there, at about the size shared history predicts.
- **Shared-arm comparisons:** 0.72–0.82 where the outgroup is shared, 0.47–0.49 where the ape is shared.
- **HMBA human–macaque vs human–marmoset:** 0.478, the same number R2 reports.

## The paper decision

> - **Paper decision (fixed now):** R5a reproducible **and** (R5b conserved
>   **or** R5c predictor identified) → the second paper is written, led by the
>   biology, with R4's verdict deciding whether the clock is a second headline
>   or a supporting result. Otherwise the material stays as the reproducibility
>   record and the first paper's revision.
> - **Tool decision reopens only** if the paper is written: the pipeline that
>   produces the rate estimate (adjusted `pearson_dist` with the benchmark's
>   validity checks and the concordance report) becomes the candidate, and the
>   earlier release bar applies to it.

From the R6/R7 addendum:

> The R5 paper rule stands. In addition, if R6 returns "reproducible" (either
> headline) or R7 returns "type-specific and lineage-independent", with the
> result replicated in direction on a second dataset (retina, or HMBA where a
> comparable comparison exists), the second paper is written with that
> finding as the lead and the metric-validity work as its methods. Without a
> second dataset, either result is "single-dataset" and the paper is not
> written on it alone.

**Decision: "the material stays as the reproducibility record and the first paper's revision."** The second paper is
not written, and the tool decision does not reopen.

| input | result | effect |
|---|---|---|
| R5a | "partial" (0.665 against 0.7) | the R5 route's first condition fails, so the route is closed |
| R5b | conserved at ρ 0.77, permutation p 0.10 | cannot open the route: it needs R5a "reproducible" as well |
| R5c | "no predictor" | nothing to add: the route needs R5a "reproducible" first |
| R6 | "not resolvable at this n" | the R6 route does not open |
| R7 | "not reproducible across lineages" | the R7 route does not open |
| R4 | "indeterminate" | the clock result stays confirmatory; R4 has no trigger of its own |

The decision rests on the Jorstad and HMBA results. A qualifying retina series could not have changed it: R5a's
"reproducible" needs ≥ 0.7 in Jorstad, and Jorstad is at 0.665.

## Optional addendum: a Gate 4 on the retina series (documented, not started)

The retina authors may provide full per-cell labels. The request is drafted under Step 0 decision (b), and the
user decides whether to send it; it has not been sent. If the labels arrive, a Gate 4 limited to R1 and R4 on the
retina series may be pre-registered. Step 0 would be recounted on the authors' labels against the unchanged bar,
and R1 and R4 would run as written only if a series qualifies.

Two constraints are recorded now.
- **R4 currently has no standalone paper trigger.**
  - Under the fixed rules, R4's verdict only decides whether the clock is "a second headline or a supporting
    result" in a second paper written on R5's route.
  - That route is closed at R5a, whatever the retina set shows.
  - So a retina "two clocks" verdict would change how the clock result is described, not whether a paper is
    written. R1 likewise decides only how the third claim is worded.
  - A standalone trigger for R4 would be a new rule.
- **Any such rule must be committed before the labels are examined.** This covers:
  - the R4 trigger itself;
  - any change to R1-T or the class gate;
  - the choice of retina types and species.

Nothing in Gate 4 can reopen the Gate 3 paper decision.

## What this means

### For the first paper's revision

Gate 3 adds three things. All are consolidated, with those of Gates 1 and 2, in `../MANUSCRIPT_CORRECTIONS.md`.
- **R3.** The transform policy and the basal-ganglia numbers restated in log1p CP10K. The following change:
  - Layer 1: 0.360 → 0.232;
  - the marker fraction: 18/55 → 7/55;
  - the unscaled "never a canonical marker";
  - the *mulatta* count and fractions;
  - the ontology-restriction counts;
  - the length-residualization check.

  All significance statements stand. The one-line Methods note is proposed above.
- **R3, note 3.** "k = 1 carries the smallest margin in all twelve" (S14 Table caption; S1 Text) is 11 of 12 in
  the deposit's own transform. That is a correction in any transform.
- **R2.** A Discussion paragraph: the HMBA human-pair excess is a uniform shift of the human arm, most plausibly
  technical, not type-specific acceleration.

### For the second paper

**Not written.** Its candidate claims stand as follows:
- **Per-type rate ordering: "partial"** (R5a). The fast and slow sets are two-metric sets, not a reproducible
  ordering.
- **Class-level rate ordering:** conserved between MTG and BG by the threshold, on six classes, permutation p 0.10.
  "Glia-faster" is not established.
- **Predictors of the rate:** none (R5c).
- **Configuration clock: a single-dataset observation.** On Jorstad, G4 gives ρ 0.934. R1 was not run, R4 is
  "indeterminate", HMBA's series is not consistent (G4), and G5 limits the statistic to per-pair significance.
  Per R1's consequence it belongs in the Results, not the Abstract, of anything that reports it.
- **Lineage-specific acceleration per type:** "not resolvable at this n" (R6).
- **Direction of divergence:** "not reproducible across lineages" (R7). It is class-specific within the identity
  span.
