# RESULTS_brief8_ruling.md: the test inventory after the ruling on the nine borderline items

Paper PONE-D-26-42571, revision. Branch `plosone-revision`.
The ruling is in `PLAN.md`: "Brief 8, amendment 1 (2026-11-21): ruling on the nine borderline items" and "Brief 8,
amendment 2 (2026-11-21): RV20". Both were appended and committed alone as `ef58ca8` before any script of this pass
existed. Nothing here is manuscript text. The S13 file was not edited, and the draft files of brief 8 are unchanged.

Files of this pass, under `analysis/redteam/revision/`:

- `rv20_layer1_exclusion_p.py` and `.json`: RV20, the p-values of T82 and T83.
- `s13_inventory_ruled.py`, `.csv` and `.json`: the ruled table. The script imports the row builder of
  `s13_inventory_draft.py`, checks that it returns the committed draft cell for cell, and applies the ruling. Every
  number below is in the JSON. Its 222 checks all pass (174 of them are the draft builder's own).

Before the first change: `195 passed in 1.84s` (pytest) and `232/232 passed | 0 failed | 0 errors`
(`reproduce/validate.py`). The same two checks after the last change are at the end of this file.

**In short.** The ruled inventory has 190 entries and a family of **158**, as the adviser expected (15 pass-rate
rows, 17 descriptive rows). 76 family rows have a corrected p below 0.05 and 24 are significant before correction
only. Two rows change status between the ruled family and 313, the two the adviser expected: T95 and the k = 1 cell
before rotation under A (T189). RV20's gate passed: T82 and T83 both have no permuted distance at or below the
observed one in 10,000, p = 1/10,001, so "p < 10⁻⁴" stands for both.

Three things in the record do not match what a ruling says, and one more was found beside them. None changes the
table, and all are in item 8:

1. **Ruling 7.** Three of the 81 p-values are reported in the submitted S1 Text (line 100), and a fourth is printed
   in S4 Table. `RESULTS_brief8.md` called all 81 "not reported"; that was my error.
2. **Ruling 6.** The draft has no row for V2, G1, C1, G5, A4 or G4, so there are no "descriptive rows of the draft"
   for them.
3. **Ruling 2.** The prose prints a p for no other cell of either sweep, but S10 Table prints it for four cells of
   the Ward sweep.
4. **Beside the rulings.** S1 Table prints a p for 15 predictor correlations; 11 of them have no row anywhere. At a
   family of 169, T189 would no longer be below 0.05.

---

## Stop points

1. **Step 0: passed.** Clone clean, `plosone-revision` at `2f739b3`, 195 passed, 232 of 232. `PLAN.md` with the two
   amendments was committed alone as `ef58ca8`.
2. **A premise of a ruling that does not hold in the record: reached in part for rulings 7, 6 and 2.** What was done
   in each case is in item 8. In no case was a row added or removed on my own reading.
3. **The family after the rulings: 158**, as expected. Not reached.
4. **RV20 gate: passed.** Inputs on disk; obs/null 0.501 and 0.479 to three decimals. Not reached.

---

## 1. Family size and counts by class

**190 entries; 158 in the family; 15 pass-rate rows; 17 descriptive rows.** Corrected p = min(1, 158 × raw p).

| Block | Rows | Numbers | Family | Pass rate (F3) | Descriptive |
|---|---:|---|---:|---:|---:|
| Submitted rows, unchanged | 54 | T01 to T69 | 45 | 5 | 4 |
| A. Submitted family rows with corrected values | 10 | T13, T16, T17, T22 to T26, T28, T59 | 10 | | |
| B. Reported in the submitted texts without a row | 29 | T70 to T98 | 29 | | |
| C. Basal ganglia (values of RV6) | 9 | T99 to T107 | 3 | 6 | |
| D. Marker-similarity null, the two sweeps | 2 | T108, T109 | | 2 | |
| E. Tests added after submission | 79 | T110 to T188 | 64 | 2 | 13 |
| Joined by ruling 1 (RV14, k = 1) | 6 | T189 to T194 | 6 | | |
| Joined by ruling 2 (correlation linkage, K = 20) | 1 | T195 | 1 | | |
| **Total** | **190** | | **158** | **15** | **17** |

What changed against the draft of brief 8, and nothing else:

- **Seven family rows added**, numbered on from T188: T189 to T194 are the k = 1 cells of RV14 in the order A before,
  A after, B before, B after, C before, C after; T195 is correlation linkage at K = 20.
- **T174**, the pass-rate row of RV14, now covers the six cells that remain (k = 3, before and after rotation, under
  A, B and C). All six are below 0.05 (each at the floor 1/10,001). In the draft it had twelve cells, eight passing.
- **T108 and T109**, the two sweep rows, keep their 20 cells, their counts and their class. T195 is noted as one
  cell of its sweep, as T67 is. One clause of T109's note is brought up to date (see the notes file).
- **T82 and T83** take the stored p of RV20 in place of the printed bound (item 6).
- **Every corrected p** is recomputed at 158. No row changes side of 0.05 against the draft. One corrected p reaches
  the cap: T131 (0.983 at 151, 1 at 158).
- **No row was added for an item ruled outside** (rulings 3 to 9).

Four columns were added to the draft's 29:

| Column | Content |
|---|---|
| `membership_ground` | Which of F2 a, b or c puts a family row in the family; F3, F4 or R0 for a row outside it. The basis follows the colon |
| `significance_status` | At 158: significant after correction; significant before correction only; not significant. "(a bound)" where the raw p is a permutation floor |
| `headroom` | The largest family at which the corrected p stays below 0.05; 0 when the raw p is not below 0.05 |
| `significance_status_at_313` | The same status at a family of 313 |

The draft's own column `status` (new, corrected, unchanged) keeps its name.

**Grounds of membership.**

| Ground | Rows | Which |
|---|---:|---|
| F2 b: family row of the submitted table | 55 | the 55 submitted family rows (10 of them with corrected values under F5; T51 and T52 relabelled) |
| F2 a: p reported in the submitted texts | 28 | block B, less T90. For T72 the text calls the cell significant without a number, and for T75 it prints none; Fig 2B gives each cell's p (its legend, manuscript line 66) |
| F2 a, c | 54 | T90 (RV19 rule); T110 (G3's rule); the 20 cross-atlas correlations (RV10 rule; the abstract rule for the four gene-standardized ones); the 4 adjusted values (RV18 rule); the 4 rows of RV16; the 18 rows of RV7 (the harmonized-design rule); T189 to T194 (ruling 1) |
| F2 c, a | 3 | T99 to T101 (the cells the RV6 replication rule names) |
| F2 c | 15 | T141 to T146 (RV14 rule, k = 5); T147 to T155 (RV15 rule) |
| F2 a (other) | 3 | T139 and T140 (the RV17 rule has each quoted with its p); T195 (ruling 2) |
| F3 | 15 | the pass-rate rows |
| F4 | 15 | T63 to T65; T176 to T187 |
| R0 | 2 | T62 (the submitted footnote's ground, which amendment 1 names); T188 (ruling 3) |

For the rows added after submission, ground (a) rests on the classification or on the ruling: the revised text is
not in the repository, so it could not be checked that the text prints each p or reads each interval against zero.

---

## 2. Raw and corrected p for the values the text prints

Family 158. "k × p" is given where the corrected p is capped at 1.

| Row | Test | Value | Raw p | Corrected p | Status | Headroom |
|---|---|---:|---:|---:|---|---:|
| T12 | Human–macaque coherence, 12 types | 0.810 | 0.0043 (stored 0.0042996) | **0.679** | significant before correction only | 11 |
| T16 | Human-vs-human control, 6 types (RV19 d) | 0.607 | 6/720 = 0.0083 | **1** (158 × p = 1.32) | significant before correction only | 5 |
| T17 | Human-vs-mouse matched-scale control, 6 types (RV19 c) | 0.317 | 2/720 = 0.0028 | **0.439** | significant before correction only | 17 |
| T90 | Within-human control of `scripts/15`, corrected (RV9, RV19 b) | 0.275 | 1/720 = 0.0014 | **0.219** | significant before correction only | 35 |
| T23 | Andrews, six types, corrected (RV8, RV19 a) | 0.656 | 16/720 = 0.0222 | **1** (158 × p = 3.51) | significant before correction only | 2 |
| T70 | Marker null, correlation linkage, K = 15 | 0.902 | 5.60e-4 (56/100,001) | **0.0885** | significant before correction only | 89 |
| T195 | Marker null, correlation linkage, K = 20 | 0.967 | 7,412/100,001 = 0.0741 | **1** (158 × p = 11.7) | not significant | 0 |
| T95 | Transcription factors, filtered pool, joint-matched null | 0.921 | 2.80e-4 (28/100,001) | **0.0442** | significant after correction | 178 |

**The six k = 1 rows of RV14** (mean S against its label-shuffle null; 35 types).

| Row | Version, rotation | S | Null mean | Raw p | Corrected p | Status | Headroom |
|---|---|---:|---:|---:|---:|---|---:|
| T189 | A, before | 0.2355 | 0.1924 | 3/10,001 = 3.00e-4 | **0.0474** | significant after correction | 166 |
| T190 | A, after | 0.0198 | 0.0300 | 9,924/10,001 = 0.992 | 1 | not significant | 0 |
| T191 | B, before | 0.1061 | 0.1132 | 7,148/10,001 = 0.715 | 1 | not significant | 0 |
| T192 | B, after | 0.0457 | 0.0585 | 9,571/10,001 = 0.957 | 1 | not significant | 0 |
| T193 | C, before | 0.1137 | 0.0896 | 86/10,001 = 0.0086 | 1 (158 × p = 1.36) | significant before correction only | 5 |
| T194 | C, after | 0.0240 | 0.0317 | 9,599/10,001 = 0.960 | 1 | not significant | 0 |

**The four gene-standardized rows and the four adjusted rows.**

| Row | Pair | n | ρ | Raw p | Corrected p | Status | Headroom |
|---|---|---:|---:|---:|---:|---|---:|
| T115 | Sun2023 | 15 | +0.657 | 0.00777 | 1 (158 × p = 1.23) | significant before correction only | 6 |
| T116 | PanSci | 16 | +0.753 | 7.61e-4 | 0.120 | significant before correction only | 65 |
| T117 | CellHint | 15 | +0.932 | 4.24e-7 | **6.70e-5** | significant after correction | 117,890 |
| T118 | pan-Census | 22 | +0.631 | 0.00165 | 0.261 | significant before correction only | 30 |
| T131 | Sun2023, adjusted | 15 | +0.668 | 0.00651 | 1 (158 × p = 1.03) | significant before correction only | 7 |
| T132 | PanSci, adjusted | 16 | +0.038 | 0.888 | 1 | not significant | 0 |
| T133 | CellHint, adjusted | 15 | +0.761 | 9.91e-4 | 0.157 | significant before correction only | 50 |
| T134 | pan-Census, adjusted | 22 | +0.327 | 0.138 | 1 | not significant | 0 |

**The four rows of RV16** (same-species baseline, gene-standardized, 14 types).

| Row | Species, reading | ρ | Raw p | Corrected p | Status |
|---|---|---:|---:|---:|---|
| T135 | human, primary distance on the 14 common types (the reading amendment 1 of RV16 fixes) | +0.288 | 0.318 | 1 | not significant |
| T136 | mouse, the same reading | +0.429 | 0.126 | 1 | not significant |
| T137 | human, primary distance computed once on the 35 types | +0.596 | 0.0246 | 1 (158 × p = 3.89) | significant before correction only |
| T138 | mouse, the same reading | +0.244 | 0.401 | 1 | not significant |

**A row at the 10,000-permutation floor:** raw p ≤ 1/10,001, corrected p ≤ 158/10,001 = **0.0158**, headroom 500.
45 rows are at this floor: T02, T07, T08, T13, T19 to T22, T24, T30, T66, T69, T72, T73, T75, T78 to T87, T91, T99 to
T101, T110, T141 to T155. At the 100,000 floor (T88, T89) the bound is 0.0016; at the 1,000,000 floor (T01, T05, T93,
T94) it is 1.58e-4.

The corrected values of brief 8's list of printed values, at 158:

| Where | Printed | At 158 |
|---|---|---|
| Manuscript line 84 (PDF 288 to 289); S1 Text line 58 | 0.2365 (T12) | **0.679** |
| Manuscript line 100 (PDF 379 to 380) | (0.484 and 0.193) (T16, T17) | **1** and **0.439** |
| Manuscript lines 39, 84, 178; S13 caption and footnote | 64 tests, 55-member family, nine excluded | 190, 158 and 32 (15 pass rate, 17 descriptive) |

---

## 3. Rows with a corrected p below 0.05, and rows significant before correction only

**Corrected p below 0.05: 76 rows** (51 of them at a permutation floor, so their corrected p is a bound).

T01, T02, T05 to T08, T13, T19 to T22, T24, T30, T34, T35, T38, T66, T69, T72, T73, T75, T78 to T89, T91 to T95, T99
to T101, T110 to T112, T117, T123, T141 to T161, T164 to T167, T170 to T173, T189.

These are the 75 of the draft and T189. By headroom:

| Headroom | Rows | Count |
|---:|---|---:|
| **166** | T189 | 1 |
| **178** | T95 | 1 |
| 500 | the 45 rows at the 10,000-permutation floor (item 2) | 45 |
| 1,782 | T92 | 1 |
| 1,829 | T123 | 1 |
| 2,463 | T112 | 1 |
| 2,605 | T165 | 1 |
| 5,000 | T88, T89 | 2 |
| 20,012 and 20,768 | T156, T157 | 2 |
| 50,000 | T01, T05, T93, T94 | 4 |
| 62,598 | T111 | 1 |
| 117,890 | T117 | 1 |
| over 1,000,000 | T06, T34, T35, T38, T158 to T161, T164, T166, T167, T170 to T173 | 15 |

**Significant before correction only: 24 rows.**

T12, T14, T16, T17, T23, T33, T39, T40, T44, T58, T70, T90, T115, T116, T118, T119, T122, T124, T131, T133, T137,
T168, T169, T193.

Ten are submitted rows, as in the draft (T12 to T58). Fourteen are new rows: the 13 of the draft and T193.

The other 58 family rows: 57 are not significant (raw p of 0.05 or more), and T11 has no p.

Against the submitted table nothing changes from brief 8: no row that was significant after correction loses it, and
T24, T07 and T08 gain it.

---

## 4. The counts of brief 8, step 3, under the ruled family

**Gene-standardized agreement on the four atlas pairs** (rows in item 2).

| Count | Result |
|---|---|
| Pairs whose interval excludes zero | **4 of 4** |
| Pairs significant after correction | **1 of 4** (CellHint) |
| After adjustment, interval excludes zero | **2 of 4** (Sun2023, CellHint) |
| After adjustment, significant after correction | **0 of 4** |

Branch of the abstract rule: the second, as at 151. The range of ρ is 0.63 to 0.93.

**Harmonized design (basal ganglia, RV7): pairings whose corrected p is below 0.05.**

| Measure | Unadjusted | Adjusted |
|---|---|---|
| Procrustes residual | **1 of 3** (T156; not T162, T168) | **1 of 3** (T157; not T163, T169) |
| Raw correlation (`pearson_dist`) | **3 of 3** | **3 of 3** (largest corrected p 0.0030, T165) |
| Gene-standardized correlation | **3 of 3** | **3 of 3** |

All of these counts are the same as at 151.

---

## 5. Rows whose status differs between the ruled family and 313

**Two rows, the two the adviser expected.**

| Row | Test | Raw p | Corrected p at 158 | Headroom | Corrected p at 313 | Status at 158, at 313 |
|---|---|---:|---:|---:|---:|---|
| **T95** | Transcription factors, filtered pool, joint-matched null | 28/100,001 = 2.80e-4 | 0.0442 | 178 | 0.0876 | significant after correction; significant before correction only |
| **T189** | RV14, k = 1, before rotation, version A | 3/10,001 = 3.00e-4 | 0.0474 | 166 | 0.0939 | significant after correction; significant before correction only |

No other family row changes status. At 313 the rows at the 10,000-permutation floor stay below 0.05 (313/10,001 =
0.0313). The column compares each row of the ruled table at the two sizes. It does not give a status to the 155
further p-values that the widest reading would add, since they have no row.

---

## 6. RV20: the p-values of T82 and T83

Gate: **passed** for both. The inputs were on disk (all six tracked).

| Row | Test | Observed distance | Null median | obs/null | S7 Table | Permuted distances at or below the observed one | p | Gate |
|---|---|---:|---:|---:|---:|---:|---:|---|
| **T82** | Layer 1, 68 ribosomal-protein genes excluded | 57.1419 | 114.0112 | 0.501196 | 0.5012 | **0** of 10,000 | **1/10,001** = 9.999e-05 | passed (0.501) |
| **T83** | Layer 1, ribosomal-protein and housekeeping genes excluded (1,158 in all) | 53.3756 | 111.4807 | 0.478788 | 0.4788 | **0** of 10,000 | **1/10,001** = 9.999e-05 | passed (0.479) |

- **Rule.** Neither stored p is above 1.0e-4, so "p < 10⁻⁴" stands for both tests. Both rows take the stored p: it is
  the floor of the 10,000 permutations, a bound, with a corrected p ≤ 0.0158 and a headroom of 500.
- **Margin.** The smallest of the 10,000 permuted distances is 102.17 for T82 and 99.25 for T83: 1.79 and 1.86 times
  the observed distance.
- **Code path: mirrored**, not imported. `analysis/sensitivity_analyses/layer1_exclusion.py` is a flat script.
  Importing it runs its three variants and rewrites four tracked files, and its function discards the p. RV20
  repeats its statements and imports unchanged the two package functions it calls. The script checks that each of
  the 30 repeated statements occurs in the submitted script as it stands.
- **Against the submitted run.** Every number that run stored for the two variants is reproduced: genes excluded
  and kept, components, cumulative variance, distance, scaling, null median, obs/null, the ranking correlation and
  its p (6 and 5 of the 10 values to the last bit, the rest within 8e-16 relative), and the two per-type ranking
  tables (same order, magnitudes within 6e-14).
- Seed 42, 10,000 permutations. Only the two tests were run.

---

## 7. T60 and T61

| Row | Test | Submitted ρ, p | Recomputed ρ, p | From |
|---|---|---|---|---|
| T60 | Mouse Smart-seq2 fraction against the Procrustes residual | −0.042, 0.812 | −0.04174, 0.8118 | `protocol_breakdown.csv` (fraction) and `rigidity_comparison.csv` (rank), both deposited |
| T61 | Human Smart-seq2 fraction against the Procrustes residual | 0.083, 0.636 | +0.08297, 0.6356 | `l3a_primary_cells_per_type.csv` (brief 3 lookup; Smart-seq2 cells over cells) and `residuals_ranked.csv` (rank) |

**The sign.** The submitted values are correlations of the Smart-seq2 fraction with the type's rank position, not
with the residual itself. Rank position runs from 1 for the largest residual (stromal cell, 16.98) to 35 for the
smallest (CD8-positive T cell, 5.38), so against the residual magnitude the correlations are +0.042 in mouse and
−0.083 in human, with the same p.

No file of the deposit stores either correlation, as brief 8 reported; both are recomputed with
`scipy.stats.spearmanr` from per-type tables.

---

## 8. Premises of the rulings that the record does not bear out

Each premise was checked against the three submitted texts, the supporting tables, the corrections file and the
stored results. The revised text is not in the repository, so a premise about what it prints could not be checked;
those are marked. The evidence, with the lines quoted, is in the JSON (`item_8_premises`).

| Ruling | Premise | What the record shows |
|---|---|---|
| 1 | The RV14 rule says the k = 1 cells are reported with their p | **Holds.** `PLAN.md` line 349: "k = 1. Reported as found, with its p, for each version" |
| 1 | The revised text prints all six | Not checkable here |
| 2 | The submitted text prints the p of Ward at K = 15; K = 20 is the first K at which the correlation linkage fails | **Holds.** Manuscript line 334: "K = 15 → 0.963, p = 0.086". RV2: correlation linkage passes at K = 1 to 19 (K = 19: p = 0.0438) and fails first at K = 20 (p = 0.0741) |
| 2 | No p is printed for any other cell of either sweep | **Holds for the prose, not for S10 Table.** See (c) below |
| 3 | 0.489, 0.458 and 0.391 stand beside 0.505 as magnitudes; no p for any of the nine | **Holds** for the values: they are three of G3's nine other fits. The corrections file gives them with no p. The revised text is not checkable here |
| 4 | The supporting text reports W on the complete block with its p and not the 17-type variant | Not checkable here. The corrections file words it "Kendall's W is 0.12–0.15 (p ≥ 0.73)": a range over both variants, whose bound is the p of the 17-type one. See (d) below |
| 5 | S1 Text gives the two basal-ganglia Layer 1 ratios as magnitudes, with no p | **Holds.** S1 Text line 29: "Layer 1 is nearly unmoved (obs/null 0.360 pooled against 0.361 restricted, ...)" |
| 6 | V2, G1, C1, G5, A4 and G4 are descriptive rows of the draft | **Does not hold.** See (b) below |
| 6 | The text prints none of their p-values | Not checkable here. The corrections file prints none of theirs |
| 7 | No text reports the 81 p-values | **Does not hold for four of them.** See (a) below |
| 8 | No text prints the ranking correlations of MCA × HCA or of the mouse lemur comparison | **Holds.** No sentence of the three texts gives one; S1 Table sheet 2 gives ranks only |
| 9 | S1 Text gives the two matched-n control ratios as magnitudes; the two p beside T11 are not printed | **Holds.** S1 Text line 58: "(obs/null = 0.440)" and "(matched-n human–mouse control 0.485)". "Wilcoxon" and "paired t-test" do not occur in the texts |
| What the adviser knew | T95 could reach 178; the k = 1 cell under A has raw p about 3.0e-4 and headroom about 166; at 158 both stay below 0.05, at 313 neither does | **Holds.** 28/100,001 and 3/10,001; headroom 178 and 166 |
| Confirmed without change | T92 to T95 are family rows; T07 and T08 take their stored p | As in the draft |

### (a) Ruling 7: four of the 81 p-values are printed

Ruling 7 puts outside "the 81 p-values stored in block B's result files that no text reports". The wording comes from
`RESULTS_brief8.md` (Borderline, item 6), which called all 81 "not reported". **That was wrong for three of them, and
a fourth is printed in a supporting table.** The read-only pass of brief 8 had recorded both facts; my summary dropped
them.

| # | Stored p | Printed where | Row today |
|---|---|---|---|
| 1 | Transcription factors, filtered pool (genes detected in all 35 types), against the **expression-matched** null, 100,000 draws: median percentile 0.921 against 0.505, no exceedance, p ≤ 1/100,001 | S1 Text line 100: "while the unfiltered joint test and both expression-matched tests returned none and so report that run's floor of 1.0 × 10⁻⁵" | **None.** T95 is the same pool against the joint null |
| 2 | Unfiltered pool, expression-matched null, 100,000 draws: p ≤ 1/100,001 | the same sentence | None of its own. T93 is the same test at 1,000,000 draws |
| 3 | Unfiltered pool, joint-matched null, 100,000 draws: p ≤ 1/100,001 | the same sentence | None of its own. T94 is the same test at 1,000,000 draws |
| 4 | CellHint harmonization Level 3, seed 42: ρ = −0.042, p = 0.897, n = 12 | S4 Table, row "Level 3 (Level 2 + cell count cap; identical to Level 2)". Manuscript line 319 gives it in words: "no change" | None of its own. T98 (Level 2) has the same value |

**What was done.** Ruling 7 was applied to the other 77, for which its premise holds. For these four it was not
applied: they are listed here and stay as the draft has them, with no row, and the family of 158 does not count
them. The table is the same either way; only their standing differs (ruled outside, or not yet ruled).

Under R0 as worded ("the revised paper or its supporting text prints that p-value") the first is a test with a
printed p and no row. The second and third are reruns of T93 and T94 at fewer draws; the submitted table has a
precedent for that case in T01, whose 100,000-permutation run is printed (S9 and S10 Tables; manuscript line 331)
and has no row. The fourth is, by the paper's own account, the Level 2 computation unchanged.

The stored p of T62 is also one of the 81 and S2 Fig C prints it. Amendment 1 names that case under R0, so it is not
counted here.

### (b) Ruling 6: the draft has no row for V2, G1, C1, G5, A4 or G4

Ruling 6 says "OUTSIDE, as the descriptive rows of the draft". The draft has no row for any of the six
(`RESULTS_brief8.md`, Borderline item 4: "Not listed"). My send-back line "151 as descriptive rows, 207 if their stored
p counted" read as if it had.

**What was done.** Step 2, item 2, says no row is added for an item ruled outside, and the expected 17 descriptive rows
are the draft's 17. So the table has no row for the six, and nothing joins the family. If they are to be listed as
descriptive rows, that is up to six more rows (190 would become up to 196) and the family is unchanged.

### (c) Ruling 2: S10 Table prints a p for four other cells of the Ward sweep

The prose of the submitted texts prints a p for two cells only: Ward at K = 15 (0.086; T67) and correlation linkage at
K = 15 (5.6 × 10⁻⁴; T70). For K = 5, 8 and 10 it gives obs/null without a p, and "p < 0.05 at every K from 1 through
14". **S10 Table, as submitted, has a p column** and prints:

| S10 Table row | p printed | Stored (RV2) |
|---|---:|---|
| Unrestricted (K = 1 anchor) | 1.0e-05 | ≤ 1/100,001; the test of T01 at 100,000 permutations |
| Marker-similarity K = 5 (Ward) | 1.0e-05 | ≤ 1/100,001 |
| Marker-similarity K = 8 (Ward) | 1.0e-05 | ≤ 1/100,001 |
| Marker-similarity K = 10 (Ward) | 1.4e-03 | 142/100,001 = 0.00142 |

**What was done.** K = 20 joins: its own premise holds. The clause on the other cells leaves them where the draft has
them, in T108, so there was nothing to apply or withhold. F3 already treats a sweep printed in a table this way, as
it does the 36 cells that S14 Table prints (T102). The adviser may want to know that the p column is there.

### (d) Ruling 4: how the corrections file words Kendall's W

Row 6 of the corrections file proposes "Kendall's W is 0.12–0.15 (p ≥ 0.73)". On the deposited columns that range is
the complete block (0.124, p = 0.848) and the 17-type variant (0.153, p = 0.734), so its bound is the p of the
17-type variant. With the corrected pan-Census column the two are 0.103 (p = 0.919; T139) and 0.142 (p = 0.791).
If the revised text keeps a range over both, it prints a bound on the p that ruling 4 puts outside.

### (e) Beside the rulings: S1 Table prints p-values that have no row

This is not a premise of a ruling. It was found while reading the supporting tables for (a) and (c).

S1 Table, sheet "Biological Predictors" (manuscript line 310: "Spearman correlations between 15 biological features
and the Procrustes residual (n = 35)"), prints ρ and p for 15 features. They are the 15 rows of
`analysis/biological_predictors/univariate_correlations.csv`, the file T40 reads.

- **Four have a row:** Is progenitor (T40); Inter-donor variance (T46); Chromatin conservation (T49, which prints the
  opposite sign); Mean expression level (one of the 11 sub-tests of T47, on the same per-type column).
- **Eleven have no row** in the submitted S13 Table, in the draft, or among the nine borderline items:

| Feature | ρ | p |
|---|---:|---:|
| Cell cycle fraction | +0.300 | 0.0797 |
| TF entropy | −0.268 | 0.120 |
| Marker seq divergence | −0.241 | 0.163 |
| Mean active TFs | −0.190 | 0.275 |
| Within-type heterogeneity | +0.151 | 0.388 |
| Mean HK ratio | +0.137 | 0.432 |
| Tissue breadth | −0.127 | 0.466 |
| Transcriptomic complexity | +0.105 | 0.547 |
| Is endoderm | −0.078 | 0.657 |
| Log min cell count | −0.033 | 0.849 |
| N marker genes | −0.014 | 0.936 |

None has a raw p below 0.05, so none could be significant at any family size. Their only effect would be on the
family size. Brief 3's list of tests reported without a row covered the three texts and S10 Table, not this sheet,
which is why they were not seen before. No row was added for them.

### What these would do to the family, if the adviser counted them

Nothing here is applied. The ruled family is 158.

| If these joined | Family | T95 (headroom 178) | T189 (headroom 166) | Rows at the 10,000 floor |
|---|---:|---:|---:|---:|
| Nothing (the ruled table) | **158** | 0.0442 | 0.0474 | ≤ 0.0158 |
| The one test of (a) with no row | 159 | 0.0445 | 0.0477 | ≤ 0.0159 |
| All four of (a) | 162 | 0.0454 | 0.0486 | ≤ 0.0162 |
| Those and the four cells of (c) | 166 | 0.0465 | 0.0498 | ≤ 0.0166 |
| The eleven features of (e) alone | 169 | 0.0473 | **0.0507** | ≤ 0.0169 |
| All of the above | 177 | 0.0496 | **0.0531** | ≤ 0.0177 |

**T189 stays below 0.05 up to a family of 166 and T95 up to 178.** The eleven features of (e) alone would take T189
above 0.05; nothing listed here takes T95 above it. No other row is affected at any of these sizes.

The widest reading of the nine items stays 313, as amendment 1 fixes it. It contains the four of (a). It does not
contain the eleven features of (e) or the sweep cells of (c), which are not among the nine items.

---

## Closing checks and commits

**Checks after the last change to an analysis file** (run after `d7754c6`): `195 passed in 1.65s` (pytest) and
`232/232 passed | 0 failed | 0 errors` (`reproduce/validate.py`), the same as before the first change
(`195 passed in 1.84s`, `232/232`). `md5sum -c reproduce/MANUSCRIPT_MD5`: 3 of 3 OK. `git diff 2f739b3` outside
`analysis/redteam/revision/`: no file changed. Within it no existing file changed but `PLAN.md`, which has 67
insertions and no deletion; none of the brief 8 files is in the diff. Only this file,
`IMPLEMENTATION_NOTES_brief8_ruling.md` and the command log were written after these checks.

**Commits on `plosone-revision`** (local; no push, no tag, no rebase):

| Commit | Content |
|---|---|
| `ef58ca8` | `PLAN.md` with amendments 1 and 2, alone, before any script |
| `fa941a5` | `rv20_layer1_exclusion_p.py` and `.json` |
| `c4e1c27` | `s13_inventory_ruled.py`, `.csv` and `.json` |
| `4c9f9c7` | the evidence block of the ruled JSON corrected (eleven features of S1 Table without a row, not twelve); the table unchanged |
| `d7754c6` | T83's description in the ruled table corrected from RV20's counts |
| the commit that adds this file | this file, `IMPLEMENTATION_NOTES_brief8_ruling.md`, `COMMANDS_brief8_ruling.log` |
