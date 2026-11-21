# RESULTS_brief8_census.md: the census of printed tests and the final inventory

Paper PONE-D-26-42571, revision. Branch `plosone-revision`.
The rules are in `PLAN.md`: "Brief 8, amendment 3 (2026-11-21): rulings on item 8 of the ruling pass, and the census",
appended and committed alone as `0820a45` before any script of this pass existed. Nothing here is manuscript text.
The S13 file was not edited, and the draft and ruled files of the earlier passes are unchanged.

Files of this pass, under `analysis/redteam/revision/`:

- `rv21_nested_labels_ratio.py` and `.json`: RV21.
- `census_printed_tests.py`, `.csv` and `.json`: the census, 544 lines. 372 checks, all passing.
- `s13_inventory_final.py`, `.csv` and `.json`: the final table. It imports the row builder of the ruled script,
  checks that it returns the committed ruled table cell for cell, and applies the rulings and the census. 290 checks,
  all passing. Every number of items 1 to 7 is in one of the three JSON files or is a sum of numbers in them; item 8
  is read from the stored CSV.

Before the first change: `195 passed in 2.31s` (pytest) and `232/232 passed | 0 failed | 0 errors`
(`reproduce/validate.py`). The same two checks after the last change are at the end of this file.

**In short.** The final inventory has 215 entries and a family of **174**. It was 170 before the census, as the
adviser expected; the census adds four tests that the submitted texts describe without a number. T189 is the only row
whose status differs from the ruled table: it is now significant before correction only. T95 stays below 0.05
(0.0487; its headroom is 178). The widest reading is **321**, and T95 is the only row that differs there.

Three things need the adviser:

1. **Six items are borderline and were not applied.** If all were read the larger way the family would be 182, and
   at 179 or more T95 is no longer below 0.05. They are in item 2.
2. **Three of the four joining tests have no stored result.** The transcription-factor census and the
   non-transcription-factor markers are stated in the texts as failing to beat their nulls; the script that computes
   them writes a file that is not on disk. The rows are listed without a p. A p could be stored only by running that
   script again, which this brief does not allow. Its input, a third-party census file, is not tracked; the script
   looks for it in its own folder, where it is not, and a copy that gate 3 fetched is on disk under
   `data/redteam_gate3/step0/tf/`.
3. **The fourth joining test has a stored count, not a stored p.** The derangement control has 0 of 1,000 draws at or
   below the real value. The row takes p ≤ 1/1,001 by the paper's own convention; at this family that cannot be shown
   below 0.05 after correction.

---

## Stop points

1. **Step 0: passed.** Clone clean; tip `6e2cedf`, the last commit of the ruling pass; `d7754c6` among its ancestors;
   no file outside `analysis/redteam/revision/` differs from `2f739b3`; 195 passed; 232 of 232.
2. **Family above 400: not reached.** The family is 174.
3. **RV21 gate: passed.** Not reached.
4. **A premise of a ruling that does not hold in the record: none found** (item 9).
5. **A source of step 2 that cannot be read at all: none.** All thirteen supporting tables, all ten figures (producing
   script and rendered file) and the three texts were read.

---

## 1. The final family and the counts by class

**215 entries; 174 in the family; 19 pass-rate rows; 22 descriptive rows.** Corrected p = min(1, 174 × raw p).

| What changed against the ruled table (190 entries, family 158) | Rows | Family | Pass rate | Descriptive |
|---|---|---:|---:|---:|
| The ruled table | T01 to T195 | 158 | 15 | 17 |
| Ruling A: filtered transcription-factor pool against the expression-matched null | T196 | +1 | | |
| Ruling E: eleven predictor correlations of S1 Table, in the order of the sheet | T197 to T207 | +11 | | |
| Ruling F: V2, G1, C1, G5, A4, G4 | T208 to T213 | | +1 (G4) | +5 |
| **Before the census adds anything** | | **170** | 16 | 22 |
| Census, P4: tests stated without a number | T216, T217, T218, T220 | +4 | | |
| Census, P2: sweeps and repeats with no row | T214, T215, T219 | | +3 | |
| **Final** | T01 to T220 | **174** | **19** | **22** |

Changes to existing rows, and nothing else:

- **Rulings B, C, D: notes, no row.** T93 and T94 (the same tests at 100,000 draws); T98 (CellHint Level 3) and T27
  (the "original" value); T01 (the K = 1 anchor of S10 Table and the primary row of S9 Table, both at 100,000
  permutations); T108 (the cells S10 Table prints).
- **Ruling F.** V2, C1 and G5 store no p (F4). G1 and A4 store p-values that nothing prints (R0). G4's 52 stored
  p-values are a grid, pair by series (F3): 52 of 52 below 0.05.
- **Ruling G.** No change. T139 says so.
- **Census, P1: notes.** T02 (repeated as the anchor of the marker-null script); T44, T47 and T48 (their sub-tests).
- **Adjusted rows.** T131 to T134 and the nine adjusted rows of RV7 (T157, T159, T161, T163, T165, T167, T169, T171,
  T173) take the two-sided t p with n − 5 degrees of freedom. The `spearmanr` p is in each note. No row changes side
  of 0.05, before or after correction.
- **RV21.** T80 and T81 take the ratio to the null median (item 7).
- **T60 and T61** are given against the residual itself: +0.042 and −0.083. The submitted signs are in the notes. T60's
  note keeps the coincidence with a sub-test of T47.

New rows carry the block label "amd3". The last column is `significance_status_at_321`.

---

## 2. The census in numbers

**544 lines**: one for every printed p, q or significance mark and for every statement of significance without a
number.

| Source | Lines | Maps to an existing row | P1 i | P1 ii | P1 iii | P1 iv | P2 | P3 | Joins (P4) | Borderline (P5) | Not a test |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1. Supporting tables (S1 to S7, S9 to S14) | 143 | 85 | 2 | 2 | 2 | 4 | 37 | | 11 | | |
| 2. Figure panels (Fig 1 to 5, S1 to S5 Fig) | 51 | 38 | | | | | 4 | 1 | | | 8 |
| 3. Statements without a number | 218 | 159 | | | | | 29 | | 12 | 12 | 6 |
| 4. Printed p-values of the three texts (129 matches) | 132 | 97 | 3 | | | | 11 | | 1 | | 20 |
| **All** | **544** | **379** | **5** | **2** | **2** | **4** | **81** | **1** | **24** | **12** | **34** |

- **Source 4.** Every one of the 129 matches maps to a row or to P1 to P3, except the ruling A item (which joins)
  and 20 that are not the p of a comparison: sentences and captions on how p-values are computed or reported (13),
  the key to the marks of S2 Fig F (4), the title of reference 24 (2), and "k/p = 0.152", where p is a dimension.
- **Source 1.** Thirteen tables, every sheet and file. S5, S6, S7, S11, S12 and the second S9 file print no p. The
  paper has no S8 Table.
- **Source 2.** For all ten figures both checks were done, by the two delegated reading passes (see the notes): the
  producing script was read, and each mark was looked for in the rendered, deposited file. All were seen there but
  one, which is not a test: the tick-label colours of Fig 3, which the script sets and the render does not show. The
  passes found no p and no mark in Fig 4. No q-value and no dagger is drawn anywhere. Stars and "n.s." beside a p are
  drawn only in S2 Fig F; S5 Fig A colours its points by p < 0.05 and says so on its axis ("blue p<0.05, red n.s.").
  The census script re-reads each of the 51 cited source lines.
- **Source 3.** The census script checks that each of the 218 quotes stands on the line cited. As an independent
  look, 61 lines of the three texts use a word of significance; 57 carry a statement or a printed p, and the other
  four were read and state no comparison with a null (manuscript lines 33, 98, 142; S1 Text line 50).
- **"Not a test"** among the figures (8 lines) and statements (6): colour codes by a bootstrap stability category,
  tick-label colours set by a typed flag, a star-shaped data marker, axis labels and reference lines, "all 35 types
  stable" (an interval-width rule, no null), and "outperforms the full unselected gene space in all forty
  comparisons" (two arms, no null).

**The 24 "joins" lines are 16 rows.**

| Row | Test | Raw p | Where printed or stated |
|---|---|---|---|
| T196 | Ruling A: filtered transcription-factor pool against the expression-matched null | ≤ 1/100,001 | S1 Text line 100 |
| T197 to T207 | Ruling E: eleven per-type features against the residual | 0.080 to 0.94 | S1 Table, sheet "Biological Predictors" |
| **T216** | Full transcription-factor census (1,217 genes) against the expression-matched null | **no stored result** | "shows no enrichment" (manuscript lines 105, 190; S1 Text line 80); "indistinguishable from the expression-matched null" (S1 Text line 96) |
| **T217** | Non-transcription-factor markers against the joint null | **no stored result** | "sit at the jointly matched null" (manuscript lines 105, 190; S1 Text lines 80, 96) |
| **T218** | Conserved-quartile configuration against the correspondence-derangement null | ≤ 1/1,001, from the stored count | S1 Text line 74 ("z = −29.5, 0 of 1,000 draws at or below the real value"); manuscript line 188 |
| **T220** | Full transcription-factor census against the joint null | **no stored result** | "below the jointly matched one" (S1 Text line 96) |

**The three new pass-rate rows (P2).**

| Row | Sweep or repeats | Cells, passing | Where |
|---|---|---|---|
| T214 | Simulation: replicates in which the planted configuration is detected, at signal 3.0 with 15, 25 and 35 types | 300, 300 | S2 Table; S1 Fig C; manuscript lines 39, 172, 295 |
| T215 | Master-regulator enrichment recovered in the halves of 100 donor splits | 200, 200 | Fig 5D; manuscript lines 108, 192; S1 Text line 98 |
| T219 | Layer 1 across the number of retained components (10, 20, 33, 50) | 4, 4 | manuscript line 298 ("significant across the full range tested") |

**P3:** one line. S2 Fig C prints the p of T62 (1.75 × 10⁻⁷). T62 is already a descriptive row on that ground.

**The six borderline items (P5). None is applied.** Family 174 without them.

| # | Item | Where | One answer | The other answer | Family if it joins |
|---|---|---|---|---|---:|
| B1 | The conserved-quartile configuration against 20 expression-matched random gene sets (0.384 against 0.525 ± 0.012; ">11 SD below") | S1 Text line 98; manuscript lines 105, 108, 188 | P4: a test with no row. No p is stored; 0 of the 20 stored ratios are at or below | A magnitude: the paper reports it "as a contrast ... rather than as an absolute effect" (the ground of T62). Outside | 175 |
| B2 | The out-of-sample selected set against 100 expression-matched random sets ("falls below all one hundred"; z = −8.9 and −12.4) | S1 Text line 76; manuscript line 105 | P4: two tests with no row. No result is stored | P2: repeats of one comparison in two directions. A pass-rate row | 176 |
| B3 | The conserved set against the label-shuffle cross-check of the derangement null (z = −25.3) | S1 Text line 74 | P4: a second null, its own test. Stored: 0 of 1,000 draws at or below | P2: a second cell of the derangement control | 175 |
| B4 | The full gene space against the derangement null ("also passes, at 0.522 and z = −22.8") | S1 Text line 74 | P4: a comparison said to clear its null. No p stored; the smallest of the 1,000 stored draws is 0.885 | P2: a second cell of the same control, cited to say the control is uninformative | 175 |
| B5 | The master-regulator enrichment within each protocol (10x only; Smart-seq2 only) | S1 Text line 98 | P4: two tests with no row (stored p 0.004 and 0.001, two of the 81) | P2: the same test on two subsets of the cells, with the 200 halves | 176 |
| B6 | The hepatocyte-rigidity / drug-induced-liver-injury landmark test ("executed; null under its own ... gate") | S1 Text line 64 | P4: a named test said to be null; joins as performed, not reported, like T51 and T52 (first test: p = 0.054; 12 p-values stored) | Outside: S1 Text calls it "preregistered but unreported" and "catalogued in SCOPE.md", which lists it as banked | 175 |

**If every borderline item joined: 182.** At 179 or more T95 is no longer below 0.05 (182 × p = 0.0510). No other row
would change.

---

## 3. Raw and corrected p at the final family (174)

"k × p" is given where the corrected p is capped at 1.

| Row | Test | Value | Raw p | Corrected p | Status | Headroom |
|---|---|---:|---:|---:|---|---:|
| T12 | Human–macaque coherence, 12 types | 0.810 | 0.0043 | **0.748** | before correction only | 11 |
| T16 | Human-vs-human control, 6 types (RV19 d) | 0.607 | 6/720 = 0.0083 | **1** (174 × p = 1.45) | before correction only | 5 |
| T17 | Human-vs-mouse matched-scale control (RV19 c) | 0.317 | 2/720 = 0.0028 | **0.483** | before correction only | 17 |
| T90 | Within-human control of `scripts/15`, corrected | 0.275 | 1/720 = 0.0014 | **0.242** | before correction only | 35 |
| T23 | Andrews, six types, corrected | 0.656 | 16/720 = 0.0222 | **1** (174 × p = 3.87) | before correction only | 2 |
| T70 | Marker null, correlation linkage, K = 15 | 0.902 | 5.60e-4 | **0.0974** | before correction only | 89 |
| T195 | Marker null, correlation linkage, K = 20 | 0.967 | 7,412/100,001 = 0.0741 | **1** (174 × p = 12.9) | not significant | 0 |
| T95 | Transcription factors, filtered pool, joint null | 0.921 | 28/100,001 = 2.80e-4 | **0.0487** | significant after correction | 178 |
| T189 | RV14, k = 1, A, before rotation | 0.2355 | 3/10,001 = 3.00e-4 | **0.0522** | **before correction only** | 166 |
| T190 | RV14, k = 1, A, after | 0.0198 | 9,924/10,001 = 0.992 | 1 | not significant | 0 |
| T191 | RV14, k = 1, B, before | 0.1061 | 7,148/10,001 = 0.715 | 1 | not significant | 0 |
| T192 | RV14, k = 1, B, after | 0.0457 | 9,571/10,001 = 0.957 | 1 | not significant | 0 |
| T193 | RV14, k = 1, C, before | 0.1137 | 86/10,001 = 0.0086 | 1 (174 × p = 1.50) | before correction only | 5 |
| T194 | RV14, k = 1, C, after | 0.0240 | 9,599/10,001 = 0.960 | 1 | not significant | 0 |
| T196 | Ruling A: filtered pool, expression-matched null | 0.921 | ≤ 1/100,001 | **≤ 0.0017** | significant after correction (a bound) | 5,000 |
| T115 | Gene-standardized, Sun2023 | +0.657 | 0.00777 | 1 (174 × p = 1.35) | before correction only | 6 |
| T116 | Gene-standardized, PanSci | +0.753 | 7.61e-4 | 0.132 | before correction only | 65 |
| T117 | Gene-standardized, CellHint | +0.932 | 4.24e-7 | **7.38e-5** | significant after correction | 117,890 |
| T118 | Gene-standardized, pan-Census | +0.631 | 0.00165 | 0.287 | before correction only | 30 |
| T137 | RV16, human, 35-type standardization | +0.596 | 0.0246 | 1 (174 × p = 4.28) | before correction only | 2 |

None of the k = 1 cells before rotation (T189, T191, T193) is significant after correction.

**T131 to T134, with both p-values.**

| Row | Pair | n | Adjusted ρ | p at n − 5 (the row) | Corrected | p at n − 2 (`spearmanr`) | Corrected | Status |
|---|---|---:|---:|---:|---:|---:|---:|---|
| T131 | Sun2023 | 15 | +0.668 | 0.0176 | 1 (174 × p = 3.07) | 0.00651 | 1 | before correction only |
| T132 | PanSci | 16 | +0.038 | 0.901 | 1 | 0.888 | 1 | not significant |
| T133 | CellHint | 15 | +0.761 | 0.00407 | 0.708 | 9.91e-4 | 0.172 | before correction only |
| T134 | pan-Census | 22 | +0.327 | 0.172 | 1 | 0.138 | 1 | not significant |

**A row at the 10,000-permutation floor:** raw p ≤ 1/10,001, corrected p ≤ 174/10,001 = **0.0174**, headroom 500 (45
rows). At the 100,000 floor (T88, T89, T196) the bound is 0.0017; at the 1,000,000 floor (T01, T05, T93, T94) it is
1.74e-4. At the 1,000-draw floor (T218) it is 0.174, which is not below 0.05.

The corrected values of brief 8's list of printed values: 0.2365 (T12) becomes **0.748**; "(0.484 and 0.193)" (T16,
T17) becomes **1** and **0.483**; "64 tests, 55-member family, nine excluded" becomes 215, 174 and 41 (19 pass rate,
22 descriptive).

---

## 4. Status lists, and what differs from the ruled table

**Corrected p below 0.05: 76 rows** (52 at a permutation floor).

T01, T02, T05 to T08, T13, T19 to T22, T24, T30, T34, T35, T38, T66, T69, T72, T73, T75, T78 to T89, T91 to T95, T99
to T101, T110 to T112, T117, T123, T141 to T161, T164 to T167, T170 to T173, T196.

Smallest headroom: T95 at 178, then 500 (the 45 rows at the 10,000 floor), then T165 at 1,420.

**Significant before correction only: 25 rows.**

T12, T14, T16, T17, T23, T33, T39, T40, T44, T58, T70, T90, T115, T116, T118, T119, T122, T124, T131, T133, T137,
T168, T169, T189, T193.

**One more row has a raw p below 0.05 that is a bound: T218** (≤ 1/1,001, corrected ≤ 0.174). Its status column reads
"significant before correction; after correction not shown (the raw p is a bound)".

**Not significant: 68 rows.** **No p: 4 rows** (T11, as before; T216, T217, T220, which have no stored result).

**Every row whose status differs from the ruled table at 158: one, as the adviser expected.**

| Row | Raw p | Corrected at 158 | Corrected at 174 | Status at 158 | Status at 174 |
|---|---:|---:|---:|---|---|
| **T189** | 3/10,001 | 0.0474 | 0.0522 | significant after correction | significant before correction only |

T95 keeps its status (0.0442 at 158, 0.0487 at 174). The thirteen adjusted rows keep theirs under the n − 5 p.

---

## 5. The counts of the two reading rules at the final family

**Gene-standardized agreement on the four atlas pairs.**

| Count | Result |
|---|---|
| Pairs whose interval excludes zero | **4 of 4** |
| Pairs significant after correction | **1 of 4** (CellHint) |
| After adjustment, interval excludes zero | **2 of 4** (Sun2023, CellHint) |
| After adjustment, significant after correction | **0 of 4** |

The abstract rule takes its second branch, as before. The range of ρ is 0.63 to 0.93.

**Harmonized design (basal ganglia, RV7): pairings whose corrected p is below 0.05.**

| Measure | Unadjusted | Adjusted (n − 5 p) |
|---|---|---|
| Procrustes residual | **1 of 3** (T156) | **1 of 3** (T157) |
| Raw correlation (`pearson_dist`) | **3 of 3** | **3 of 3** (largest corrected p 0.0061, T165) |
| Gene-standardized correlation | **3 of 3** | **3 of 3** |

All of these counts are the same as at 158.

---

## 6. The widest reading

**321** = the final family, 174, plus **147** stored or printed p-values that R0, P1 or P3 keeps out.

| Kept out by | What | p-values |
|---|---|---:|
| R0 | G3: the nine other fits | 9 |
| R0 | Kendall's W over all 17 types | 1 |
| R0 | G1: the two calibration targets | 2 |
| R0 | A4: the two fits of the faithfulness gate | 2 |
| R0 | Layer 1 on the basal ganglia, pooled and restricted | 2 |
| R0 | The 81 stored p-values of block B's result files, less the one that joins (T196) and the four counted below | 76 |
| R0 | The ranking correlations of MCA × HCA and of the mouse lemur comparison | 2 |
| R0 | The two matched-n controls of the macaque section and the two p-values beside T11 | 4 |
| P1 i | T93 and T94 at 100,000 draws (two of the 81) | 2 |
| P1 i | T01 at 100,000 permutations: the K = 1 run of the marker-null script, and the base run of the standardization script | 2 |
| P1 ii | CellHint Level 3 (one of the 81); T02 repeated as the anchor of the marker-null script | 2 |
| P1 iii | The "original" CellHint ranking correlation | 1 |
| P1 iv | Sub-tests beyond the one each row shows: T44 (5), T47 (10), T48 (26) | 41 |
| P3 | The p of T62 that S2 Fig C prints (one of the 81) | 1 |
| | **Sum** | **147** |

- **Rows whose status differs between 174 and 321: one, T95** (0.0487, then 0.0899). T189 is already significant
  before correction only at 174. The rows at the 10,000 floor stay below 0.05 at 321 (≤ 0.0321).
- **Not counted, as the statement defines it:** cells of sweeps and grids (F3, P2) and quantities with no p (F4). That
  leaves out G4's 52 stored p-values, which the 313 of brief 8 counted. With them the number would be 373.
- **Not counted either:** the six borderline items, which no rule has placed. Read the larger way they add 8 to the
  family (182) and to this number (329).

---

## 7. RV21: T80 and T81

Gate: **passed** for both. The submitted script is imported, not mirrored.

| Row | Run | Observed distance | Null mean | Null median | Ratio to the mean (printed) | **Ratio to the median** | Permuted distances at or below | p |
|---|---|---:|---:|---:|---|---:|---:|---|
| **T80** | Five parent labels dropped, 30 types | 54.5411 | 104.6866 | 104.8669 | 0.520993 (0.521) | **0.520098** | 0 of 10,000 | 1/10,001, as stored |
| **T81** | Nine child labels dropped, 26 types | 51.0064 | 93.7509 | 93.9237 | 0.544064 (0.544) | **0.543062** | 0 of 10,000 | 1/10,001, as stored |

- **Rule.** The two rows take the ratio to the null median: 0.520 and 0.543 to three decimals. The p stands.
- The null was not stored, so both runs were repeated with the submitted script's own functions and seed 42. The
  repeated run returns the stored observed distance, null mean, ratio and p (4 of 7 stored numbers to the last bit,
  the rest within 4e-16) and the stored per-type ranking.

---

## 8. Lookup: T44

The stored q-values of T44 are Benjamini–Hochberg over **nine** gene sets
(`output/phase2/progenitor_analysis/niche_hypothesis/fisher_progenitor_divergence.csv`; one-sided Fisher's exact test
of each set against 200 foreground genes). The submitted footnote lists the **six "niche" sets**: 0.045, 0.069, 0.112,
0.761, 1.0, 1.0.

| Gene set | Category in the file | Overlap | p | q | In the footnote's six |
|---|---|---:|---:|---:|---|
| ECM_Organization | niche | 7 | 0.0449 | 0.309 | yes |
| Integrin_Interactions | niche | 3 | 0.0687 | 0.309 | yes |
| Interleukin_Signaling | niche | 8 | 0.112 | 0.335 | yes |
| Myc_Targets_V1 | neg_control | 2 | 0.629 | 1 | no |
| Bile_Acid_Metabolism | diff_output | 1 | 0.720 | 1 | no |
| Growth_Factor_Receptors | niche | 4 | 0.761 | 1 | yes |
| Inflammatory_Response | niche | 0 | 1 | 1 | yes |
| TGF_beta_Signaling | niche | 0 | 1 | 1 | yes |
| Oxidative_Phosphorylation | diff_output | 0 | 1 | 1 | no |

The three sets outside the footnote's six are the negative control (Myc_Targets_V1) and the two
differentiation-output sets (Bile_Acid_Metabolism, Oxidative_Phosphorylation). The footnote's "all q > 0.05 after
FDR" holds over the nine as well. A second file of the same folder holds the same nine tests for the differentiated
foreground; the census found no place that prints them.

---

## 9. Premises of the rulings that the record does not bear out

**None.** The premises of rulings A, E and F, the family of 170, the adjusted rows and RV21 are checked by the scripts
of this pass. Those of rulings B, C and D were read in the stored files while the census was built, and read again by
code in the review after the closing commit (command log, entries 57, 59 and 60).

| Ruling | Premise | What the record shows |
|---|---|---|
| A | The filtered pool against the expression-matched null has its p at the floor of 100,000 draws; S1 Text line 100 prints it | Holds. 0 exceedances in 100,000 draws; p = 1/100,001 |
| B | The unfiltered pool at 100,000 draws is the test of T93 and of T94 | Holds. The same statistic (0.938) and null medians (0.540, 0.761) |
| C | Level 3 is the Level 2 computation; the "original" value is presented as superseded by T27 | Holds. S4 Table: "identical to Level 2". S3 Table: "superseded by the matched 15-type baseline ... T27" |
| D | The K = 1 anchor of S10 Table is T01 at 100,000 permutations | Holds. The marker-null file marks its K = 1 run as identical to the unrestricted null |
| E | Eleven predictor correlations of S1 Table have no row | Holds. Eleven, in the order of the sheet |
| F | V2, G1, C1, G5, A4 and G4 are cited by the corrections file for a verdict | Holds. Rows 1, 6, 13; 9; 9; 15; 12, 18; 18, 28 |
| G | The supporting text prints neither the 17-type variant nor a range | As the adviser states (the revised text is not in the repository) |
| Family | 158 + 1 + 11 = 170 before the census | Holds |
| Adjusted rows | No row changes side of 0.05 between the two p-values, before or after correction | Holds at 174 for all thirteen |
| RV21 | The script divides by the null mean; the printed ratios are 0.521 and 0.544 | Holds |

Two readings of mine inside ruling F, neither of which touches the family: A4's stored p-values are two of its own
(the same test in two normalizations) and the deposit's, so it is classed R0, not as a two-cell grid (F3); and C1 is
one row for the run that the lookup of brief 3 lists as C1a and C1b.

---

## Closing checks and commits

**Checks after the last change to an analysis file** (run after `f77cedc`): `195 passed in 1.74s` (pytest) and
`232/232 passed | 0 failed | 0 errors` (`reproduce/validate.py`), the same as before the first change
(`195 passed in 2.31s`, `232/232`). `md5sum -c reproduce/MANUSCRIPT_MD5`: 3 of 3 OK. No file outside
`analysis/redteam/revision/` differs from `2f739b3`. Since the tip of the ruling pass (`6e2cedf`) no existing file has
changed but `PLAN.md`, which has 79 insertions and no deletion; the draft and ruled files are unchanged. Only this
file, `IMPLEMENTATION_NOTES_brief8_census.md` and the command log were written after these checks.

**Commits on `plosone-revision`** (local; no push, no tag, no rebase):

| Commit | Content |
|---|---|
| `0820a45` | `PLAN.md` with amendment 3, alone, before any script |
| `a31557d` | `rv21_nested_labels_ratio.py` and `.json` |
| `81a90a9` | `census_printed_tests.py`, `.csv` and `.json` |
| `f77cedc` | `s13_inventory_final.py`, `.csv` and `.json` |
| `1fce43e` | this file, `IMPLEMENTATION_NOTES_brief8_census.md`, `COMMANDS_brief8_census.log` |
| the commit after it | the review below: wording in this file and in the notes, and an addendum to the log. No script, table or number changed |

**Review after `1fce43e`, before the send-back.** I compared this file with the stored tables by script: every
value, p, corrected p, status and headroom of item 3; the status lists of item 4; the counts of items 1, 2, 5 and 6;
RV21; the T44 lookup; the lines cited for the joining rows, the pass-rate rows and the borderline items; and the
quotations. No number differed. The review changed wording only:

- the list of files at the top: where the numbers of each item are stored;
- the second of the three things for the adviser: where the census file is;
- item 2, source 2: who read the rendered files, the one mark that a render does not show, and the "n.s." on the
  axis of S5 Fig A;
- item 2, source 4 and "not a test": counts added, and the tick-label colours of Fig 3 added to the list;
- item 2, T216: its wording on S1 Text line 96 quoted separately;
- item 8: "nothing prints them" narrowed to what the census found;
- item 9: which premises a script checks and which were read in the files (rulings B, C and D);
- in the notes: flags 2 and 4, the count of matches that give more than one line, and two items seen in passing.

The review also compared the command log with the session's own record of its commands. What it found there, and
the commands of the review itself, are in an addendum at the end of the log.
