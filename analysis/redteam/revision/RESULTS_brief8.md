# RESULTS_brief8.md: the test inventory of the revised paper, as a draft table

Paper PONE-D-26-42571, revision. Branch `plosone-revision`.
The membership and reading rules are in `PLAN.md` (the block "Brief 8: the test inventory of the revised paper", dated
2026-11-21), committed alone as `06853f5` before any script here existed. This file gives what the rules produce when
applied to the stored results. Nothing here is manuscript text, and the S13 file was not edited.

Files: `s13_inventory_draft.py` (the script), `s13_inventory_draft.csv` (one row per inventory entry),
`s13_inventory_draft.json` (the same rows at full precision, the summary, the checks). Every number below is in the
JSON. The script reads stored results and runs no analysis; its 174 internal checks all pass.

Before the first change: `195 passed in 2.33s` (pytest) and `232/232 passed | 0 failed | 0 errors`
(`reproduce/validate.py`). The same two checks after the last change are at the end of this file.

**In short.** The revised inventory has 183 rows and a family of **151** (submitted: 64 and 55). 75 family rows have a
corrected p below 0.05; the smallest headroom among them is 178 (one row), then 500 (45 rows at the
10,000-permutation floor). All 15 rows that were significant after correction in the submitted table still are. Three
submitted rows become significant after correction (T24, T07, T08), none loses it, and 13 new rows are significant
before correction only. Gene-standardized agreement: the interval excludes zero on 4 of 4 pairs and 1 of 4 is
significant after correction, so the abstract rule takes its second branch. One submitted row does not reproduce from
its stored result (T28: stored p 0.816, printed 0.817).

---

## Stop points

1. **Step 0: passed.** Clone clean, `plosone-revision` at `f334163`, 195 passed, 232 of 232. `PLAN.md` with the
   brief 8 block was committed alone as `06853f5` before any script was written.
2. **Family size above 400: not reached.** The family is 151.
3. **A submitted family row whose stored raw p differs from the submitted table's: one row, T28.** Reported here and
   carried on, as the brief says.

| Row | Printed in the submitted table | Stored result | Difference |
|---|---|---|---|
| **T28**, pan-Census ranking correlation | ρ = −0.05, p = **0.817** | `analysis/census_replication/replication_results.json`, `ranking_correlation`: ρ = −0.05251, p = **0.81647** | The stored p rounds to 0.816. The producer's own summary (`census_replication_summary.md`, line 7) prints 0.816. No tracked result rounds to 0.817 |

T28 is one of the rows that takes a corrected value (RV10), so the difference does not reach the revised table.

Four further things belong beside it. None is a stored p that differs from the printed one, and none stopped anything.

| Rows | What was found | What the draft table carries |
|---|---|---|
| **T60, T61** (Smart-seq2 fraction against the residual, mouse and human) | No tracked file stores either correlation as a number. T60 is reproduced from two deposited per-type tables (ρ = −0.04174, p = 0.8118). T61 is reproduced only from the brief 3 lookup `l3a_primary_cells_per_type.csv` (ρ = +0.08297, p = 0.6356; Smart-seq2 cells only): the deposit holds no human per-type Smart-seq2 fraction | The recomputed values, by `scipy.stats.spearmanr` on the per-type tables; they round to the printed ones |
| **T82, T83** (Layer 1 after gene exclusion; new rows of block B) | No tracked file stores their p. `analysis/sensitivity_analyses/layer1_exclusion.py` line 55 reads `_, null = permutation_test(...)`: it keeps obs/null and the null median and discards the p. S7 Table has no p column. The submitted texts print "each p < 10⁻⁴" for both | The printed bound, marked "NOT STORED". It cannot be checked without rerunning the script |
| **T14** (macaque, seven non-immune types) | Two stored values: 0.012799 (128/10,001) in `m1_close_table1_summary.json`, whose own note calls it canonical, and 0.012499 (125/10,001) in the producer's `reconstruction_qu7_D1_results.json`, which that note says it supersedes | The first, which the printed 0.013 reproduces |
| **T07, T08** (Mantel tests) | Printed as raw p "< 0.001", corrected "< 0.055". The stored p is the floor of the 10,000 permutations, 1/10,001, the value other rows print as 0.0001 | The stored floor. This changes their status (Step 2, item 2) |

For the 49 submitted family rows not named above, the stored raw p rounds to the printed one (T11 has no p; T44, T47
and T48 were checked on all 6, 11 and 27 of their sub-test p-values).

---

## Step 1. The draft table

183 rows: the 64 submitted rows with their numbers and in their order, then 119 new rows, T70 to T188, in the order of
the classification.

| Block of the classification | Rows | Numbers | Family | Pass rate (F3) | Descriptive (F4) |
|---|---:|---|---:|---:|---:|
| Submitted rows, unchanged | 54 | T01 to T69 | 45 | 5 | 4 |
| A. Submitted family rows with corrected values | 10 | T13, T16, T17, T22 to T26, T28, T59 | 10 | | |
| B. Reported in the submitted texts without a row | 29 | T70 to T98 | 29 | | |
| C. Basal ganglia (values of RV6) | 9 | T99 to T107 | 3 | 6 | |
| D. Marker-similarity null, the two sweeps | 2 | T108, T109 | | 2 | |
| E. Tests added after submission | 79 | T110 to T188 | 64 | 2 | 13 |
| **Total** | **183** | | **151** | **15** | **17** |

**Family size: 151** = 55 + 29 + 3 + 64. Corrected p = min(1, 151 × raw p).

- T51 and T52 stay in the family, relabelled "performed, not reported" (F5). T67 is unchanged and noted as one cell of
  the Ward sweep (T108). T27 is unchanged ("already at matched n").
- Label "post hoc": the 79 rows of block E. The two sweep rows of block D are labelled "post hoc in part" (Ward K = 17
  to 20 and sixteen of the twenty correlation-linkage values of K were added by RV2). Blocks B and C are not labelled:
  those tests were performed before submission and the texts report them.
- The classification lists nine descriptive items for block E; the table gives them 13 rows, one per quantity (1d
  and V4; the intraclass correlation and the consensus count of RV17; RV1 and L5(a); the cortex designs and the other
  measures of S16 Table are each two rows). This does not touch the family.

### The ten corrected rows (block A)

| Row | Test | Submitted: value, raw p, corrected p (k = 55) | Now: value | Raw p | How obtained | Corrected p (k = 151) |
|---|---|---|---:|---:|---|---:|
| T13 | Human–mouse lemur coherence (15 types), RV11 | 0.346, 0.0001, 0.0055 | 0.344 | ≤ 1/10,001 | stored permutation p, at the floor | ≤ 0.0151 |
| T16 | Human-vs-human control (6 types), RV19 (d) | 0.607, 0.0088, 0.484 | 0.607 | 6/720 = 0.0083 | exact p | 1 |
| T17 | Human-vs-mouse matched-scale control (6 types), RV19 (c) | 0.317, 0.0035, 0.1925 | 0.317 | 2/720 = 0.0028 | exact p | 0.419 |
| T22 | Pan-Census replication (22 types), RV10 | 0.811, 0.0001, 0.0055 | 0.812 | ≤ 1/10,001 | stored permutation p, at the floor | ≤ 0.0151 |
| T23 | Andrews, now a replication on six types, RV8 and RV19 (a) | 0.797, 0.116, 1 | 0.656 | 16/720 = 0.0222 | exact p | 1 |
| T24 | MCA × HCA, now a replication (17 types), RV9 | 1.003, 0.542, 1 | 0.733 | ≤ 1/10,001 | stored permutation p, at the floor | ≤ 0.0151 |
| T25 | Sun2023 ranking correlation, matched n (V8) | 0.146, 0.603, 1 | 0.189 | 0.499 | recomputed correlation p, stored vectors | 1 |
| T26 | PanSci ranking correlation, matched n (V8) | 0.194, 0.471, 1 | 0.141 | 0.602 | recomputed correlation p, stored vectors | 1 |
| T28 | Pan-Census ranking correlation, matched n (RV10) | −0.05, 0.817, 1 | −0.304 | 0.168 | recomputed correlation p, stored vectors | 1 |
| T59 | Bootstrap CI width against rank shift (RV13) | −0.41, 0.073, 1 | −0.401 | 0.0801 | stored p | 1 |

### How the raw p of each family row was obtained

| How | Rows | Which |
|---|---:|---|
| Stored permutation or empirical p | 62 | 49 of them at a floor (a bound): 43 at 1/10,001, 2 at 1/100,001, 4 at 1/1,000,001 |
| Stored p of another test (Spearman, hypergeometric, Mann–Whitney, dip) | 32 | |
| Recomputed correlation p, `spearmanr` on stored per-type vectors | 24 | T25, T26, T28; T60, T61; T118; the 18 rows of RV7 (T156 to T173) |
| Recomputed correlation p from the stored ρ and n (no per-type vectors stored) | 23 | T111 to T117, T119 to T130 (19 of the 20 cross-atlas correlations); T131 to T134 (the four adjusted values) |
| Exact p (count over 720, RV19) | 4 | T16, T17, T23, T90 |
| Stored p-values of several sub-tests, the smallest shown | 3 | T44, T47, T48 (in the family by judgement, as the submitted footnote says) |
| Not stored: the bound the submitted texts print | 2 | T82, T83 |
| No p | 1 | T11 |

The function behind the submitted rows T25 to T28 is `scipy.stats.spearmanr(x, y)` with default arguments (two-sided,
Student's t with n − 2 degrees of freedom), called on per-type residual magnitudes: `scripts/17_sun2023_expanded.py`
line 601, `scripts/pansci_replication.py` line 620, `analysis/harmonized_replication/harmonized_replication.py` line
489 and `analysis/census_replication/02_run_replication.py` line 328. Re-applied to the stored vectors it returns each
stored ρ and p.

**The 23 rows without stored per-type vectors.** Rule 3 of the brief asks for the p "recomputed from its stored
per-type vectors". For these rows no file stores the vectors: test 1b and RV10 kept ρ (three decimals), n and the
intervals; RV18 kept the adjusted ρ at full precision. Their p is computed from the stored ρ and n by the formula
`spearmanr` itself applies. On every row where both routes are possible (30 checks) the two give the same p. For the 16
rows whose ρ is stored at three decimals the p is given at the stored ρ, with its range over the rounding interval
(table under "Facts for the adviser"). No vector was rebuilt from centroids: that would have been a rerun.

### Rows whose corrected p is below 0.05, and the largest family at which each stays below

75 rows. By headroom:

| Largest family with corrected p < 0.05 | Rows | Count |
|---:|---|---:|
| **178** | T95 (transcription-factor conservation, filtered pool, joint-matched null: raw p 28/100,001 = 0.00028, corrected 0.0423) | 1 |
| **500** | Every row at the floor of 10,000 permutations (raw p ≤ 1/10,001, corrected ≤ 0.0151): T02, T07, T08, T13, T19, T20, T21, T22, T24, T30, T66, T69; T72, T73, T75, T78 to T81, T84 to T87, T91; T99, T100, T101; T110; T141 to T155. Also T82 and T83, on the printed bound "< 10⁻⁴" | 45 |
| 1,782 | T92 (Hartigan dip test, raw p 2.80e-05, corrected 0.0042) | 1 |
| 1,829 | T123 (`euclidean`, Sun2023: raw p 2.73e-05, corrected 0.0041) | 1 |
| 2,463 | T112 (`pearson_dist`, PanSci, ρ = −0.859: raw p 2.03e-05, corrected 0.0031) | 1 |
| 2,605 | T165 (RV7, human–macaque against macaque–marmoset, raw correlation, adjusted: raw p 1.92e-05, corrected 0.0029) | 1 |
| 5,000 | T88, T89 (Layer 1 under per-gene standardization, floor of 100,000 permutations) | 2 |
| 20,012 and 20,768 | T156, T157 (RV7, human–macaque against human–marmoset, Procrustes residual, unadjusted and adjusted) | 2 |
| 50,000 | T01, T05, T93, T94 (floor of 1,000,000 permutations or draws) | 4 |
| 62,598 | T111 (`pearson_dist`, Sun2023) | 1 |
| 117,890 | T117 (gene-standardized, CellHint) | 1 |
| over 1,000,000 | T06, T34, T35, T38; T158 to T161, T164, T166, T167, T170 to T173 (RV7: raw and gene-standardized correlation) | 15 |

With the printed floor 0.0001 in place of the stored 1/10,001 the figure 500 becomes 499. The exact value for every
row is in the CSV (`largest_family_with_corrected_p_below_0.05`).

---

## Step 2. What changes in the text

### 1. Every corrected p and family size the submitted texts print

Line numbers are those of `manuscript_combined.txt` at `4b2d14b`, with the PDF lines of brief 1's crosswalk.

| Where | Printed | New value |
|---|---|---|
| Manuscript line 84 (PDF 288 to 289) | "raw p = 0.0043 becomes 0.2365 corrected" (human–macaque, T12) | raw p 0.0043 (stored 0.0042996, unchanged); corrected **0.649** at k = 151. Still not below 0.05 |
| Manuscript line 100 (PDF 379 to 380) | "neither value clears Bonferroni correction over the inferential family (0.484 and 0.193)" (T16 and T17) | T16: exact p 6/720 = 0.0083, corrected **1** (151 × p = 1.26). T17: exact p 2/720 = 0.0028, corrected **0.419**. Neither is below 0.05 |
| S1 Text line 58 | "Bonferroni p = 0.2365 across the k = 55 inferential family" (T12) | **0.649** across k = 151 |
| Manuscript line 39 (PDF 79) | "an inventory of all 64 statistical tests with its 55-member correction family" | 183 rows; family 151 |
| Manuscript line 84 | "the 55-member inferential family enumerated in S13 Table (64 numbered tests, less the nine excluded there)" | 151; 183 rows less the 32 outside the family |
| Manuscript line 84 | "The primary and the single-source replications survive that correction at their permutation floors" | Still true: T01 ≤ 1.5e-04; T19, T20, T21 ≤ 0.0151 |
| Manuscript line 178 | "Sixty-four tests were performed in total. Fifty-five of them constitute the principal inferential family ... the nine excluded ...: five report a pass rate over repeated sub-tests, and four are descriptive" | 183; 151; 32 outside the family, of which 15 report a pass rate and 17 are descriptive |
| S13 caption (manuscript lines 342 to 343) | "the 55-member inferential family ... the nine entries excluded from it" | 151; 32 |
| S13 footnote | "k = 55 = 64 − 9"; "the inventory totals 64 tests" | 151 = 183 − 32 |
| S1 Text line 98 | "This module was pre-specified with its own matched-null thresholds and is evaluated outside the k = 55 Bonferroni family" (the transcription-factor module) | Under block B its three tests are family rows (T93, T94, T95) and the dip test of the same module is T92. The sentence no longer describes the table |

The corrected values of the submitted table that change because the family grows, with their raw p unchanged, are in
the CSV (`corrected_p` beside `submitted_corrected_p_k55`); none of them is printed in the three texts.

### 2. Results whose status changes

"Significant" means a corrected p below 0.05 (second reading rule).

**Significant after correction in the submitted table and not now: none.** All 15 such rows stay below 0.05: T01,
T02, T05, T06, T13, T19, T20, T21, T22, T30, T34, T35, T38, T66, T69.

**The reverse: three rows.**

| Row | Submitted: raw p, corrected p (k = 55) | Now: raw p, corrected p (k = 151) | Why |
|---|---|---|---|
| **T24**, MCA × HCA | 0.542, 1 | ≤ 1/10,001, ≤ 0.0151 | Corrected value of RV9: obs/null 0.733, no permuted distance at or below the observed one |
| **T07**, Mantel test (Pearson) | "< 0.001", "< 0.055" | ≤ 1/10,001, ≤ 0.0151 | Nothing was recomputed. The stored p is the 10,000-permutation floor; the submitted table printed it as a looser bound, under which the corrected p could not be shown to be below 0.05. At k = 55 the stored value already gives ≤ 0.0055 |
| **T08**, Mantel test (Spearman) | "< 0.001", "< 0.055" | ≤ 1/10,001, ≤ 0.0151 | The same |

**New family rows with a raw p below 0.05 and a corrected p of 0.05 or more ("significant before correction only"):
13.**

| Row | Test | Label | Raw p | Corrected p (k = 151) |
|---|---|---|---:|---:|
| T70 | Marker-similarity null, correlation linkage, K = 15 | reported in the submitted texts | 5.60e-04 | 0.0846 |
| T90 | Within-human control of `scripts/15`, corrected (RV9, RV19 b) | reported in the submitted texts | 1/720 = 0.0014 | 0.210 |
| T115 | Gene-standardized correlation, Sun2023 | post hoc | 0.00777 | 1 |
| T116 | Gene-standardized correlation, PanSci | post hoc | 7.61e-04 | 0.115 |
| T118 | Gene-standardized correlation, pan-Census | post hoc | 0.00165 | 0.249 |
| T119 | `spearman_dist`, Sun2023 | post hoc | 6.90e-04 | 0.104 |
| T122 | `spearman_dist`, pan-Census | post hoc | 0.00164 | 0.247 |
| T124 | `euclidean`, PanSci (ρ = −0.550) | post hoc | 0.0273 | 1 |
| T131 | Adjusted gene-standardized correlation, Sun2023 | post hoc | 0.00651 | 0.983 |
| T133 | Adjusted gene-standardized correlation, CellHint | post hoc | 9.91e-04 | 0.150 |
| T137 | Same-species baseline (RV16), human, 35-type standardization | post hoc | 0.0246 | 1 |
| T168 | RV7, human–marmoset against macaque–marmoset, Procrustes residual, unadjusted | post hoc | 0.00858 | 1 |
| T169 | The same, adjusted | post hoc | 0.0163 | 1 |

For T70 the submitted text reads "a correlation-linkage clustering beats the null even at K = 15 (p = 5.6 × 10⁻⁴)".
For T90 the RV19 rule ("said to clear its null if its exact p is below 0.05") and the second reading rule of this
brief both apply; the row is significant before correction only.

For reference, the submitted family rows that are significant before correction only, as they already were: T12
(0.0043, corrected 0.649), T14 (0.0128, 1), T16 (0.0083, 1), T17 (0.0028, 0.419), T23 (0.0222, 1; the RV19 rule keeps
"significant before correction only" for Andrews), T33 (0.0188, 1), T39 (0.031, 1), T40 (0.0102, 1), T44 (smallest of
six 0.0449, 1), T58 (0.044, 1).

### 3. The two reading rules applied

**Gene-standardized agreement on the four atlas pairs.**

| Row | Pair | n | ρ | Fisher 95% interval | Interval excludes zero | Raw p | Corrected p (k = 151) | Significant after correction |
|---|---|---:|---:|---|---|---:|---:|---|
| T115 | Sun2023 | 15 | +0.657 | [+0.186, +0.883] | yes | 0.00777 | 1 | no |
| T116 | PanSci | 16 | +0.753 | [+0.383, +0.915] | yes | 7.61e-04 | 0.115 | no |
| T117 | CellHint | 15 | +0.932 | [+0.791, +0.979] | yes | 4.24e-07 | 6.40e-05 | **yes** |
| T118 | pan-Census | 22 | +0.631 | [+0.260, +0.839] | yes | 0.00165 | 0.249 | no |

- **Pairs whose interval excludes zero: 4 of 4. Pairs significant after correction: 1 of 4 (CellHint).**
- **Branch of the abstract rule: the second.** Not all four are significant after correction, so the abstract describes
  the agreement by its range of ρ, **0.63 to 0.93**, and Results 4 gives both counts.
- After V3's adjustment (T131 to T134): interval excludes zero on 2 of 4 (Sun2023, CellHint), as RV18 found;
  significant after correction on 0 of 4 (raw p 0.0065, 0.89, 0.00099, 0.14; corrected 0.98, 1, 0.150, 1).

**Harmonized design (basal ganglia, RV7): pairings whose corrected p is below 0.05.**

| Measure | Unadjusted | Adjusted | The pairings that are not |
|---|---|---|---|
| Procrustes residual | **1 of 3** | **1 of 3** | human–macaque against macaque–marmoset (ρ = 0.128, raw p 0.38; adjusted 0.025, raw p 0.86); human–marmoset against macaque–marmoset (ρ = 0.368, raw p 0.0086, corrected 1; adjusted 0.338, raw p 0.016, corrected 1). The one that is: human–macaque against human–marmoset (ρ = 0.611, corrected 3.8e-04; adjusted 0.611, 3.6e-04) |
| Raw correlation (`pearson_dist`) | **3 of 3** | **3 of 3** | none (largest corrected p: 0.0029, adjusted, human–macaque against macaque–marmoset) |
| Gene-standardized correlation | **3 of 3** | **3 of 3** | none (largest corrected p: 5.4e-08) |

### 4. Borderline

Rows or cells that the rules as written do not place, or place in two ways. Reading 1 is the classification as the
adviser wrote it, which the table follows: **family 151**. Reading 2 is what another sentence of the same PLAN block,
or an earlier reading rule, would give.

| # | What | Reading 1 (the table) | Reading 2 | Family under reading 2 |
|---|---|---|---|---:|
| 1 | **The six k = 1 cells of RV14** (versions A, B, C; before and after rotation) | Outside the family: block E puts "the other cells of RV14" in one F3 row (T174) | The RV14 reading rule says "k = 1. Reported as found, with its p, for each version". A test whose p the paper reports joins the family (F2 a). Their raw p: 3.0e-04, 0.99 (A); 0.71, 0.96 (B); 0.0086, 0.96 (C) | **157** |
| 2 | **The other nine fits of G3** (same-species composition-matched, unweighted, matched-type cross-species, and the two log2 fits) | Descriptive (F4): "the same-species composition-matched values of G3 other than the row above" (T188) | F4 covers "quantities with no null"; each of these has a permutation null and a stored p (8 at the floor, one 0.0002). Corrections row 13 calls the same-species comparison "now a tested result". If the text prints their p they join (F2 a) | 153 (the two same-species composition-matched values) to **160** |
| 3 | **Kendall's W over all 17 types** (V5's statistic; W = 0.142, permutation p = 0.79) and the chi-square p of W on the complete block (0.90) | Not rows: block E names "Kendall's W on the complete block and the top-set overlap ..., each with its permutation p" | RV17's rule says "Kendall's W with its p" without naming the block; RESULTS_brief7 gives both W. If the text reports the 17-type W with its p it joins | 152 |
| 4 | **Post-submission tests that the corrections file cites and the classification does not name**: V2 (rows 1, 6, 13), G1 and C1 (row 9), G5 (row 15), A4 (rows 12, 18), G4 (row 18) | Not listed | F6 leaves out only a test that the corrections file does not cite and the paper does not report; these are cited in rows 1 to 27. Listed, V2, C1 and G5 would be descriptive (no p stored). G1 stores 2 p-values (its calibration targets), A4 2 of its own, G4 52 (one per pair fit, all at the floor) with no p for its rule statistic | 151 as descriptive or pass-rate rows; **207** if every stored p counted |
| 5 | **Layer 1 on the basal ganglia** (RV6 item 17; S1 Text line 29; corrections row 18): obs/null 0.160 pooled and 0.159 restricted, each with a stored permutation p at the floor | Not a row: block C lists the Layer 2 cells only | The value is reported in S1 Text without its p. If the p is printed the two tests join | 153 |
| 6 | **Stored p-values in the result files of block B's analyses that the texts do not report**: 81 (after the 14 that are cells of the two sweeps of block D). Among them: the random-rotation null of the primary Layer 2 statistic (3); the six-type Layer 2 run (9); k = 3 after ribosomal exclusion (2); the 10,000-permutation "gate" runs of the marker null (20); ranking correlations stored beside the Layer 1 variants (6); CellHint level 3 and off-ladder variants (13); the other transcription-factor draws and overlap tests (16); the stored p of T62 | Not rows | F3 would enter the remaining cells of a sweep or grid as pass-rate rows. The first paragraph of the block ("the family counts tests performed, not only tests reported") would count them | 151 as pass-rate rows; **232** if every one counted |
| 7 | **The deposited scripts' own ranking correlations for MCA × HCA and mouse lemur** (corrected: ρ = 0.463, p = 0.061; ρ = 0.318, p = 0.248) | Not rows. The submitted table has such rows for macaque, Sun2023, PanSci, CellHint and pan-Census (T15, T25 to T28) and none for these two | Tests performed and not reported, of the same kind as T25 to T28 | 153 |
| 8 | **Correlation linkage at K = 20**, the first K at which that linkage fails (p = 0.0741) | A cell of the F3 row T109 | The RV2 rule has the text describe "the K where each linkage first fails". For Ward that cell is the family row T67. If the text prints the p at K = 20 it joins | 152 |
| 9 | **Matched-n human–mouse controls of the macaque comparison** (S1 Text line 58: 0.440 on 12 types, 0.485 on 7), each with a stored p that the text does not print; and the paired t-test and Wilcoxon p stored beside T11's delta (4.7e-68, 3.9e-18) | Not rows | Tests performed, not reported | 155 |

If every item were read the larger way at once the family would be 151 + 6 + 9 + 1 + 56 + 2 + 81 + 2 + 1 + 4 = **313**,
still below the guard of 400. At 313 the floor rows stay below 0.05 (313/10,001 = 0.031) and T95 does not (0.088).
Under item 1 alone (157) T95 stays below 0.05 (0.044).

No audit of the deposited scripts for further tests that were run and never printed was made here. Items 6, 7 and 9
are what turned up in the result files this brief had to open.

### 5. Upper bound

**1,417**: the family size if every single p-value of every listed post-submission test were a family member. Without
the 636 per-type length correlations of RV6, whose p-values are not stored one by one: **781**. Both are above 500, the
size at which results at the 10,000-permutation floor stop being below 0.05. This is a check on headroom, not a
proposal.

Counted: every further p-value that the stored result of a listed post-submission test holds for the normalization
and reading the paper reports, and one for every correlation it reports with an interval (F1). Not counted:
reproductions of deposited values, superseded columns, the other two columns of RV6.

| Listed post-submission test | p-values | Of which family rows | Added |
|---|---:|---:|---:|
| RV2, marker-similarity null, both sweeps | 40 | 2 | 38 |
| RV6, basal-ganglia grid (S14 Table) | 36 | 3 | 33 |
| RV6, *Macaca mulatta* restriction | 24 | 0 | 24 |
| RV6, ontology restriction | 36 | 0 | 36 |
| RV6, length projection (54 rows × before and after rotation) | 108 | 0 | 108 |
| RV6, well-sampled-type restriction | 6 | 0 | 6 |
| RV6, per-type length correlations ((55 + 52 + 52) types × 2 measures × 2 weightings) | 636 | 0 | 636 |
| RV6, pooled length correlations | 12 | 0 | 12 |
| RV6, Layer 1 configuration test (pooled and restricted) | 2 | 0 | 2 |
| RV7, harmonized-design agreement in the basal ganglia (3 pairings × 6 measures × 2) | 36 | 18 | 18 |
| G2 and C3 of Gate 2, cortex designs (S16 Table; 7 comparisons × 6 measures × 2) | 84 | 0 | 84 |
| 1b and RV10, alternative measures (20, and 10 for context in RV10) | 30 | 20 | 10 |
| V3 and RV18, adjusted agreement (4; reading B and three variants) | 8 | 4 | 4 |
| RV16, same-species baselines (independent, context and Mouse Cell Atlas variant) | 56 | 4 | 52 |
| RV17 (W: permutation and chi-square p; W over 17 types; top-set overlap) | 4 | 2 | 2 |
| RV14 (adjusted 18 + 9 random-rotation; unadjusted on the kept cells 9; two check variants 18) | 54 | 6 | 48 |
| RV15 (three versions 108; unadjusted on the kept types and nuclei 36) | 144 | 9 | 135 |
| G3, composition-matched fits | 10 | 1 | 9 |
| RV13 and RV3, precision against rank shift | 7 | 1 | 6 |
| RV9, RV10, RV11: the scripts' own ranking correlations with the primary | 3 | 0 | 3 |
| RV8, RV9, RV10, RV11, RV19, V8: the corrected values themselves (they replace rows one for one) | 0 | 0 | 0 |
| V6, V7, 1e, 1d, V4, RV1, L5(a), RV5 (no p stored) | 0 | 0 | 0 |
| **Sum added to the family of 151** | | | **1,266** |

---

## Facts for the adviser (no rule reads them)

1. **The 16 cross-atlas correlations whose ρ is stored at three decimals.** p at the stored ρ (the table's value), its
   range over the rounding interval, and the p at the one Spearman value of n untied pairs that rounds to the stored ρ
   (ρ = 1 − 6D/(n(n² − 1)) with D even; there is exactly one in every row). No status depends on the rounding. One raw
   p lies within 0.0002 of 0.05: **T128** (`pearson_dist_specificity`, PanSci), 0.0502 at the stored ρ, 0.0501 at the
   untied value; its corrected p is 1 either way. Where a full-precision ρ exists (the four gene-standardized rows) it
   equals that one untied value.

| Row | Measure, pair | n | Stored ρ | p at the stored ρ | p over the rounding interval of ρ | The one untied Spearman value that rounds to it | p at that value |
|---|---|---:|---:|---:|---|---:|---:|
| T111 | `pearson_dist`, Sun2023 | 15 | +0.925 | 7.99e-07 | 7.66e-07 to 8.33e-07 | +0.925000 | 7.99e-07 |
| T112 | `pearson_dist`, PanSci | 16 | −0.859 | 2.03e-05 | 1.98e-05 to 2.08e-05 | −0.858824 | 2.05e-05 |
| T113 | `pearson_dist`, CellHint | 15 | +0.118 | 0.675 | 0.674 to 0.677 | +0.117857 | 0.676 |
| T114 | `pearson_dist`, pan-Census | 22 | +0.404 | 0.0622 | 0.0619 to 0.0626 | +0.403727 | 0.0624 |
| T119 | `spearman_dist`, Sun2023 | 15 | +0.775 | 6.90e-04 | 6.81e-04 to 6.99e-04 | +0.775000 | 6.90e-04 |
| T120 | `spearman_dist`, PanSci | 16 | −0.065 | 0.811 | 0.810 to 0.812 | −0.064706 | 0.812 |
| T121 | `spearman_dist`, CellHint | 15 | +0.346 | 0.206 | 0.206 to 0.207 | +0.346429 | 0.206 |
| T122 | `spearman_dist`, pan-Census | 22 | +0.631 | 0.00164 | 0.00162 to 0.00166 | +0.630717 | 0.00165 |
| T123 | `euclidean`, Sun2023 | 15 | +0.868 | 2.73e-05 | 2.67e-05 to 2.80e-05 | +0.867857 | 2.75e-05 |
| T124 | `euclidean`, PanSci | 16 | −0.550 | 0.0273 | 0.0271 to 0.0275 | −0.550000 | 0.0273 |
| T125 | `euclidean`, CellHint | 15 | −0.011 | 0.969 | 0.968 to 0.970 | −0.010714 | 0.970 |
| T126 | `euclidean`, pan-Census | 22 | +0.144 | 0.523 | 0.521 to 0.524 | +0.143986 | 0.523 |
| T127 | `pearson_dist_specificity`, Sun2023 | 15 | +0.496 | 0.0601 | 0.0598 to 0.0604 | +0.496429 | 0.0598 |
| T128 | `pearson_dist_specificity`, PanSci | 16 | +0.497 | 0.0502 | 0.0499 to 0.0504 | +0.497059 | 0.0501 |
| T129 | `pearson_dist_specificity`, CellHint | 15 | +0.386 | 0.155 | 0.155 to 0.156 | +0.385714 | 0.156 |
| T130 | `pearson_dist_specificity`, pan-Census | 22 | +0.394 | 0.0696 | 0.0692 to 0.0700 | +0.393563 | 0.0700 |

2. **The adjusted correlations and their degrees of freedom.** F1 gives an adjusted correlation the p of `spearmanr`
   on the residual vectors, which has n − 2 degrees of freedom; the intervals of V3, C3 and RV18 use n − 6
   (three covariates). With n − 5 degrees of freedom the four adjusted cross-atlas p-values would be 0.0176, 0.90,
   0.0041 and 0.17 (against 0.0065, 0.89, 0.00099 and 0.14), and those of RV7 change in the same direction. No row
   changes side of 0.05, before or after correction. The alternative p of each adjusted row is in its note.
3. **T95 has the least headroom of any significant row.** The filtered transcription-factor test has 27 exceedances in
   100,000 draws, raw p 0.00028, corrected 0.0423 at k = 151. It stops being below 0.05 at a family of 179.
4. **T82 and T83 rest on a printed bound.** Counted among the 75 significant rows only because the submitted texts
   print "p < 10⁻⁴". Without them the count is 73.
5. **T80 and T81 are not built like the other Layer 1 ratios.** `analysis/sensitivity/parent_child/run.py` divides the
   observed distance by the mean of the null (lines 139 to 140), not by its median as the primary does. The printed
   0.521 and 0.544 are those ratios. The p does not depend on this.
6. **T91 has 14 types, not 15.** The tissue-matched Sun 2023 run has no "T cell"; S1 Text prints it beside the
   15-type value of T19. **T78** (Layer 2 after ribosomal exclusion, k = 5, before rotation): the stored S is 0.44549;
   S1 Text prints 0.446.
7. **T60 and T61 carry the sign of a correlation with rank.** The printed −0.042 and +0.083 are correlations of the
   Smart-seq2 fraction with the residual rank (rank 1 = largest residual). Against the residual magnitude, which the
   row descriptions name, the signs are the opposite. The p is the same.
8. **Other notes on submitted rows**, each in the row's note: T35 (stored fold 3.325 at three decimals; unrounded
   3.3247 rounds to the printed 3.32); T39 (empirical p is 31 of 1,000, count/n); T41 (one-sided Mann–Whitney);
   T44 (Fisher tests on genes, not on the 35 types printed as n; stored q-values are over nine gene sets); T51 and
   T52 (no producing script is tracked; `spearmanr` on the tracked per-type table reproduces both); T59 (the deposit
   stores rounded text only); T11 (the file also stores a paired t-test p and a Wilcoxon p of the delta).
9. **T90, the within-human control.** The deposited value (0.728, p = 0.0030) is reproduced from its stored file; the
   row carries RV9's corrected 0.275 with RV19's exact p, 1/720.

---

## Summary, closing checks and commits

| Item | Result |
|---|---|
| Step 0 | passed; `PLAN.md` committed alone as `06853f5` |
| Family size | **151** (183 rows: 151 family, 15 pass rate, 17 descriptive). Guard of 400 not reached |
| Corrected p below 0.05 | 75 rows; smallest headroom 178 (T95), then 500 (45 rows) |
| Status changes | none lost; T24, T07 and T08 gained; 13 new rows significant before correction only |
| Gene-standardized rule | interval excludes zero on 4 of 4; significant after correction on 1 of 4; second branch (range of ρ, 0.63 to 0.93) |
| Harmonized-design rule | Procrustes residual 1 of 3 (unadjusted and adjusted); raw correlation 3 of 3; gene-standardized 3 of 3 |
| Borderline | nine items; 157 under the first; 313 if all were read the larger way |
| Upper bound | 1,417 (781 without the per-type length correlations) |
| Stop point 3 | T28: stored p 0.816, printed 0.817 |
| Lookups | L6(a) and L6(b) in `LOOKUPS_brief8.md` |

Nothing was stopped. Stop point 3 was reached for one row (T28), which is reported above; the rest was carried on.

Four points for the adviser that stop nothing (details in `IMPLEMENTATION_NOTES_brief8.md`, flags 1 to 4): 23 family
rows take their p from a stored ρ and n because no per-type vectors are stored; T82 and T83 have no stored p; T60 and
T61 have no stored number; T07 and T08 change status because the stored p is read in place of the printed bound.

**Checks after the last change.** Run after every analysis file was final and committed: `195 passed in 1.75s`
(pytest) and `232/232 passed | 0 failed | 0 errors` (`reproduce/validate.py`), the same as before the first change
(`195 passed in 2.33s`, `232/232`). `md5sum -c reproduce/MANUSCRIPT_MD5`: 3 of 3 OK. `git diff f334163` outside
`analysis/redteam/revision/`: no file changed; within it no existing file changed but `PLAN.md`, which has 82
insertions and no deletion. The S13 workbook and everything under `docs/` are unchanged. Only this section,
`IMPLEMENTATION_NOTES_brief8.md` and the command log were written after these checks.

**Commits on `plosone-revision`** (local; no push, no tag, no rebase):

| Commit | Content |
|---|---|
| `06853f5` | `PLAN.md` with the brief 8 block, alone, before any script |
| `a1e91d7` | `s13_inventory_draft.py`, `s13_inventory_draft.csv`, `s13_inventory_draft.json` |
| `30551d2` | `LOOKUPS_brief8.md` (L6 a, L6 b) |
| the commit that adds this section | this file, `IMPLEMENTATION_NOTES_brief8.md`, `COMMANDS_brief8.log` |
