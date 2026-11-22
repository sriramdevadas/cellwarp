# RESULTS_brief9_pass2.md

Results of the second pass of engineer brief 9 (paper PONE-D-26-42571, major revision), 2026-11-22. Branch
`plosone-revision`, local. The rules are in `PLAN.md`, "Brief 9, amendment 1 (2026-11-22)", committed alone as
`f465b79` before any script of this pass was written or run. How the work was done is in
`IMPLEMENTATION_NOTES_brief9_pass2.md`; the commands are in `COMMANDS_brief9_pass2.log`.

## In short

- **RV24 (T217).** Gate passed. With the marker list split the set has 539 genes and a median percentile of 0.7506.
  The joint-null median is 0.7603 and the set's median lies inside the 2.5th to 97.5th percentile range
  (0.6256 to 0.8556). p = 28,869/50,001 = 0.577. By the reading rule the sentence stays.
- **RV25 (T34, T35).** Gate passed. With the split, T34: fold 4.164, p = 8.9 × 10⁻²⁷. T35: fold 3.201,
  p = 7.0 × 10⁻²⁶. Neither row changes its status after correction.
- **The third repeat** returned RV10's stored values exactly (29 of 29 checks), and the pan-Census draws are stored.
  The copy of RV9's draws is byte for byte the source, and its median is RV9's stored null median.
- **The inventory.** Five rows changed and no cell of any other row. No row changes its status. The family is 175.
- **The figures.** Every change of the table of step 5 is made. All ten figures were built again; the five main
  figures pass all 16 requirements. Two axis labels could not take a capital and are left (item 5).
- **Lookup L10.** The paper prints nothing of the gate's marker check.
- **No stop point was reached.**

## Things for the adviser

1. **Seven scripts read the marker list, not three, and all seven match the whole cell value** (L10, section 4).
   Three of them give T217, T34 and T35, which this pass corrects. The other four are the gate's check 3b, the
   same check against the joint null, a per-type retention table and the validation record of March. None of
   the four is printed in the current paper, so the three reruns cover every printed use. Their stored result
   files keep the values of the whole-cell join. Lookup L9(a) had listed three of the seven; that was incomplete.
2. **T34 and T35 are marked as corrected rows in the new inventory.** The brief names value, raw p, corrected p,
   status, headroom and note. The table's own convention for a submitted family row that takes a corrected value
   also sets the column `status` to "corrected", `block` to "A" and the membership ground to "…; takes a
   corrected value under F5". I applied it with the table's own function. Say if those three cells should stay as
   they were.
3. **Two axis labels do not start with a capital letter.** "ρ vs k=33 ranking" (S2 Fig A) starts with a symbol
   and "10x-only ranking" (S2 Fig C) with the name of the protocol. Capitalising either would change a symbol or
   a name, and rewording was not allowed. Both are left.
4. **The MCA × HCA panel of S2 Fig F now reads the tracked copy** of RV9's draws. The table of step 5 does not
   list this; I took it to be the purpose of the copy. The panel is unchanged.
5. **The key of S3 Fig A is in a new order** (high, intermediate, low), the order the brief gives and the key of
   panel B already had. It was high, low, intermediate.
6. **Repository files that still carry the submitted values of the marker tests**, none of them changed here:
   `reproduce/validate.py` (three of its 232 checks compare the stored fold and p of T34 and T35 with typed
   values; they still pass, because the tracked result file is untouched); `CROSSWALK.md`, lines 313 and 314
   (lists 1.67 and 1.89 as claims of Results §5, which the texts do not print); the deposited plan of 5 June,
   which calls the list "CellMarker 2.0" (item 7).

## 1. RV24: T217 with the marker list split

Script `rv24_marker_split_t217.py`, output `rv24_marker_split_t217.json` (42 checks, none failed). The submitted
script `analysis/conserved_contribution/block2_w3_tfcensus.py` was run twice through the mirrored code path of RV22.

| Run | Lines that differ from the submitted script |
|---|---|
| Split off (the gate) | Line 39, the path of the census file: the one line RV22 changes |
| Split on | Line 39, and line 121: `cm_syms = {e.strip() for v in cm["gene_symbol"].dropna().astype(str) for e in v.replace("[", "").replace("]", "").split(",") if e.strip()}` in place of `cm_syms = set(cm["gene_symbol"].dropna().astype(str))` |

**Gate: passed.** With the split off the run returns RV22's stored values for T217 exactly.

| | This run | RV22 |
|---|---|---|
| Genes | 232 | 232 |
| Observed median | 0.7433500627352572 | 0.7433500627352572 |
| Null median | 0.760288582183187 | 0.760288582183187 |
| Count | 31,430 | 31,430 |

The whole result of that run equals the one RV22 stored, and the file the script wrote has the sha256 RV22 recorded.

**The set, before and after the split.**

| | Split off (submitted join) | Split on |
|---|---:|---:|
| Distinct entries of `gene_symbol` as matched | 1,101 | 765 |
| Marker genes with a defined C | 256 | 612 |
| of which census genes (removed) | 24 | 73 |
| The set | 232 | 539 |
| Median conservation percentile of the set | 0.7434 | **0.7506** |

The split adds 356 marker genes (49 of them census genes) and loses none. The 307 genes it adds to the set have a
median percentile of 0.7541. The output lists them.

**Against the joint null** (50,000 null medians; the null sets are those drawn for the 73 master regulators, by
ruling 3 of brief 9, so the same 50,000 values serve both runs).

| | Split off | Split on |
|---|---:|---:|
| Median of the null medians | 0.7603 | 0.7603 |
| 2.5th and 97.5th percentiles of the null medians | 0.6256; 0.8556 | 0.6256; 0.8556 |
| Null medians at or above the set's median | 31,430 | **28,868** |
| p, as the script computes it | 31,431/50,001 = 0.6286 | **28,869/50,001 = 0.5774** |

The percentiles are from a replay of the script's sampler with its seed (20240802), which returns the script's
count, null median, null mean and null sd exactly.

**What the reading rule gives.** The set's median (0.7506) lies between the 2.5th and 97.5th percentiles (0.6256
and 0.8556), 0.0097 below the null median.

| Sentence | Outcome |
|---|---|
| Manuscript line 105: "canonical non-transcription-factor markers of the same types sit at the jointly matched null" | Stays. The text gives the two medians, 0.75 and 0.76 |
| Manuscript line 190: "canonical non-transcription-factor markers sit at the jointly matched null" | Stays, as above |
| S1 Text line 80: the same sentence, then "so it is not a general property of annotation markers either" | Stays. The second clause is reworded only if the set lies above the range, which it does not |
| S1 Text line 96: "canonical non-transcription-factor markers of these cell types sit at the jointly matched null" | Stays, as above |

T217 takes n = 539, 0.7506 and p = 28,869/50,001. Its note keeps the submitted values.

**Against the expression-matched null, in one line.** Set median 0.7506 against a null median of 0.5397 (2.5th and
97.5th percentiles 0.4343 and 0.6417); 1 of 50,000 null medians at or above it; p = 2/50,001 = 4.0 × 10⁻⁵
(submitted join: 2 of 50,000, p = 3/50,001 = 6.0 × 10⁻⁵). This comparison has no row.

The script writes `block2_w3_results.json` beside itself. What each run wrote is in the output. After the second
run the file beside the script was put back as it was (the file RV22 left, same sha256), because the builder of
the closed inventory checks it.

## 2. RV25: T34 and T35 with the marker list split

Script `rv25_marker_split_t34_t35.py`, output `rv25_marker_split_t34_t35.json` (23 checks, none failed).
`scripts/cellmarker_35type_rerun.py` was run twice through a mirrored code path.

| Run | Lines that differ from the submitted script |
|---|---|
| Split off (the gate) | Line 30, the folder it writes into. As tracked the script writes over two tracked result files; here it writes into `data/revision/rv25/` (untracked) |
| Split on | Line 30, and lines 66 and 88, the two places where the `gene_symbol` values are read, with the same split as RV24 |

**Gate: passed.** With the split off the run returns the stored fold and p of both rows exactly (4.487 and
2.096811988750795 × 10⁻¹³; 3.325 and 1.1476529395303218 × 10⁻¹²). The whole result of that run equals the tracked
result file, and both files it wrote have the sha256 of the tracked files. The tracked files were not touched.

| | T34 split off | T34 split on | T35 split off | T35 split on |
|---|---:|---:|---:|---:|
| Background | 16,959 genes | 16,959 genes | 2,738 genes | 2,738 genes |
| Marker genes in the background | 257 | **619** | 56 | **130** |
| Overlap with the 500 identity genes | 34 | **76** | 34 | **76** |
| Expected overlap | 7.58 | 18.25 | 10.23 | 23.74 |
| Fold, as the script stores it | 4.487 | **4.164** | 3.325 | **3.201** |
| Fold, unrounded | 4.4872 | 4.1644 | 3.3247 | 3.2014 |
| p | 2.10 × 10⁻¹³ | **8.89 × 10⁻²⁷** | 1.15 × 10⁻¹² | **6.98 × 10⁻²⁶** |
| Corrected p at 175 | 3.67 × 10⁻¹¹ | 1.56 × 10⁻²⁴ | 2.01 × 10⁻¹⁰ | 1.22 × 10⁻²³ |

- Both folds fall a little and both p-values fall by 13 orders of magnitude: more markers, more overlap.
- **No change of status after correction**: both rows stay significant after correction.
- The identity set and the two backgrounds are the same in both runs. The split loses no marker gene.
- The per-cell-type part of the script runs with the rest, because the script is one piece of top-level code. It is
  not reported and is left out of the output. For the gate the whole result, that part included, was compared with
  the tracked file.

## 3. The third repeat, and the tracked copy

**The third repeat.** Script `rv10_pan_census_null_draws.py`; outputs `.json` and `.npy`. RV10's analysis stage
(`stage_analyze()`) was run whole with its own seed, as repeat 1 of brief 9 ran RV11's `main()`. It read the rows
RV10 had saved; no h5ad file was opened. Three output paths were rebound so that nothing of RV10's was written
over, and the permutation test was wrapped to keep its draws.

**29 of 29 checks equal exactly.**

| | Repeated | Stored by RV10 |
|---|---|---|
| Observed distance | 58.271863998351144 | 58.271863998351144 |
| Null median | 71.77624293534029 | 71.77624293534029 |
| p | 9.999000099990002e-05 | 9.999000099990002e-05 |

- All 259 values of the corrected block are equal, and all 4,568 values of the whole result file apart from the
  date and the block of run times.
- Both repeated centroid tables have the sha256 of the tracked ones.
- From the kept array itself: 10,000 draws; its median, mean and standard deviation equal the stored ones; none at
  or below the observed distance, as stored; (0 + 1)/10,001 is the stored p.
- 10,000 draws stored in `rv10_pan_census_null_draws.npy` (sha256 `2519ea1e…d2e35495`). The run took 18 seconds.

**The tracked copy.** `rv9_mca_hca_null_draws.npy` is a byte-for-byte copy of
`data/revision/rv9/out_script14/null_distribution.npy` (80,128 bytes; sha256 `c4a70831…` for both).
`rv9_mca_hca_null_draws.json` records the source, both checksums and seven checks, all true: 10,000 draws; the median
(56.238406149817806) equals RV9's stored null median exactly; the observed distance over that median equals the
stored obs/null; (0 + 1)/10,001 equals the stored p. The copy was made by one logged command, not by a script.

## 4. The inventory with the changed rows

Script `s13_inventory_closed_v2.py`; outputs `s13_inventory_closed_v2.csv` and `.json` (335 checks, none failed).
It imports the builder of the closed table and rebuilds that table through the builder's own functions:
**7,227 cells, all equal to the committed closed table.** It then changes five rows. No cell of any other row
differs. The family is 175 and the widest reading 330.

| Row | Cell | Closed table | This pass |
|---|---|---|---|
| T34 | value | 4.487 | **4.164** |
| | raw p | 2.09681e-13 | **8.89235e-27** |
| | corrected p at 175 | 3.66942e-11 | 1.55616e-24 |
| | status after correction; at 330 | significant after correction; the same | unchanged |
| | headroom | 238,457,240,173 | 5.6 × 10²⁴ |
| T35 | value | 3.325 | **3.201** |
| | raw p | 1.14765e-12 | **6.98328e-26** |
| | corrected p at 175 | 2.00839e-10 | 1.22207e-23 |
| | status after correction; at 330 | significant after correction; the same | unchanged |
| | headroom | 43,567,178,088 | 7.2 × 10²³ |
| T49 | value | −0.058263 | **+0.058263** |
| | raw p; corrected p; status; headroom | 0.739546; 1; not significant; 0 | unchanged |
| T50 | value | −0.428571 | **+0.428571** |
| | raw p; corrected p; status; headroom | 0.396501; 1; not significant; 0 | unchanged |
| T217 | n | 232 | **539** |
| | value | 0.74335 | **0.750627** |
| | raw p | 0.628607 | **0.577368** |
| | corrected p; status; at 330; headroom | 1; not significant; not significant; 0 | unchanged |

- **No row changes its status after correction, at 175 or at 330.** The counts of family rows by status are
  those of the closed table.
- Each of the five notes keeps what it had and adds the new values, the submitted ones and the reason. T217, T34
  and T35 also change the cells that say where the p is read (`raw_p_how`, `source_file`, `source_field`).
- T34 and T35 change three more cells, by the table's own convention for a corrected row: `status` from
  "unchanged" to "corrected", `block` from empty to "A", and the membership ground gains "; takes a corrected
  value under F5". Item 2 of "Things for the adviser".
- T49 and T50: the script recomputes both correlations from the stored per-type tables. Against the "rigidity
  score" they are the stored values; against the residual itself they are the opposite, with the same p. Their
  notes say what the texts print: the submitted table and S1 Text line 62 print −0.058 and −0.429; S1 Table prints
  0.0583 for T49 and has no row for T50.
- The run prints three lines "CHECK FAILED" on standard error. They are checks of the final script (a file "is
  not on disk") that the closed script sets aside, because the file has been there since RV22. The list of
  checks has none failed.
- This pass stores one p that belongs to no row: the markers against the expression-matched null with the split
  (section 1). It is not counted in the widest reading, as the same p of RV22 is not.

## 5. The figures

Every change of the table of step 5 was made in the copies under `src/`. Each of the 11 changed copies lists the
changes of this pass in its header, under "second pass of brief 9". All ten figures were built again and
`check_figures.py` was run over all ten: **no failure.**

| Figure | What was changed |
|---|---|
| Fig 1 | D: the label of the observed line reads "Observed" over "(21.35)", the form of panels B and C; it read "observed" over "21.3". "Null median" has its capital. y label "Permutations" |
| Fig 2 | Nothing. Its three files are byte for byte as before |
| Fig 3 | Nothing. Its three files are byte for byte as before |
| Fig 4 | Axis labels: "Cell type (ranked)" (A); "Within-atlas 95% CI width" and "Cross-atlas mean rank shift" (B); "Cells sampled per type" and "Recovery ρ (true vs estimated)" (C) |
| Fig 5 | The italic note under the panels is gone. The page is 6.11 in high (it was 6.58). The value the note printed (35) is no longer logged |
| S1 Fig | D: the y range runs from −0.74 to 1.08 and shows every mean with its bar (the lowest bar ends at −0.68). E: the dotted line at 0.15 is replaced by a shaded band from −0.30 to +0.19, labelled "Cross-atlas ρ, four pairs:" over "−0.30 to +0.19"; the y range starts at −0.40 |
| S2 Fig | C, D: the note "Colors as in Fig. 3A" is gone. The builder names the groups, so a key was added under the two panels: "Lineage", with Immune, Epithelial, Stromal, Endothelial and Metabolic. The page is 0.25 in taller. F: pan-Census has its histogram, from the draws of the third repeat; the stars are gone from all seven panels |
| S3 Fig | A: title "Bootstrap 95% CI on per-type ranks by Procrustes residual" with its last line as before; header labels "High residual" and "Low residual"; x label "Rank by Procrustes residual (1 = largest, 35 = smallest)". A and B: "Stable, high residual", "Stable, intermediate", "Stable, low residual" |
| S4 Fig | y label "Obs/null ratio" |
| S5 Fig | A: "Cluster granularity K (marker-similarity groups)" and "Obs/null (lower = stronger)". B: "Marker-distinctness (mean dist. to other types)" |

**The five main figures, again.**

| Figure | Inches | Pixels | dpi | File size | Text | White margin, points | Text objects | The 16 requirements |
|---|---|---|---:|---:|---|---|---:|---|
| Fig 1 | 7.432 × 4.462 | 4,459 × 2,677 | 600 | 1.02 MB | 8 to 12 pt | 2.0 to 2.2 | 85 | **all pass** |
| Fig 2 | 7.370 × 8.142 | 4,422 × 4,885 | 600 | 1.77 MB | 8 to 12 pt | 1.9 to 2.2 | 112 | **all pass** |
| Fig 3 | 7.210 × 3.300 | 4,326 × 1,980 | 600 | 0.60 MB | 8 to 11 pt | 1.8 to 2.2 | 42 | **all pass** |
| Fig 4 | 7.442 × 2.953 | 4,465 × 1,772 | 600 | 0.59 MB | 8 to 12 pt | 1.7 to 2.2 | 52 | **all pass** |
| Fig 5 | 7.435 × 6.113 | 4,461 × 3,668 | 600 | 1.92 MB | 8 to 12 pt | 1.7 to 2.3 | 102 | **all pass** |

The 16 requirements are those of brief 9: for the TIFF, one page; RGB at 8 bits; LZW; no alpha; under 10 MB; 300
to 600 dpi; width 2.63 to 7.5 in; height at most 8.75 in; a white margin of about 2 points. For the text, Arial
only; only Arial embedded, as TrueType; no mathtext; smallest text at least 8 points; largest at most 12; panel
letters bold 12 point; no pasted panel image.

**The supporting figures.** S1 Fig 7.33 × 8.73 in; S2 Fig 7.41 × 16.59 in; S3 Fig 7.39 × 7.08 in; S4 Fig
4.92 × 3.92 in; S5 Fig 7.35 × 3.77 in. All text is Arial, 8 to 12 points (S4 Fig 8 to 9).

**The values.** `figure_values.json` has 326 entries. 323 were read again from their file and field and all are
equal; all 135 printed texts were formed again from the values. The other 3 are the arrays of Fig 5 made when it is
drawn, as in brief 9. 181 entries carry a row of the closed table (36 rows). None of the five rows changed in
section 4 is drawn in a figure, so the figures still read the closed table.

**The axis labels.** A fifth section was added to `check_figures.py`: it reads the x and y label of every axes
(a colour bar is one) as each builder recorded them. Of 69 labels, 67 start with a capital. The two others are
item 3 of "Things for the adviser".

**Places where a choice was made.**

- S1 Fig E. T25 and T26 are read from `v8_matched_n_reruns.json`, which their rows name and which stores the
  correlation to three decimals (0.189, 0.141). The rows carry 0.189286 and 0.141176, computed from two per-type
  vectors. The end of the band prints +0.19 either way. T27 is read from `sensitivity_analysis.csv` and T28
  from `rv10_pan_census_rebuild.json`. The build stops if a value differs from its row.
- S1 Fig E. The label stands inside the band, in the grey of the panel's other annotation.
- S2 Fig F. The pan-Census panel no longer prints the null median (71.8), which it printed when it had no
  histogram. The six other panels never printed theirs.
- S2 Fig F, MCA × HCA: item 4 of "Things for the adviser".
- S3 Fig A, the order of the key: item 5.
- Fig 1D. The value is now printed to two decimals, as the brief writes it and as panels B and C print theirs.

Typed values that remain, as in brief 9: "~200 cells/type" and the line at 200 in S1 Fig E; "α = 0.05" and
"(expected: 5.0%)" in S1 Fig C and F.

## 6. Lookup L10, in two lines

`run_gate.py`, lines 146 to 148, feed the marker arm of the gate's check 3b: the overlap of the top quartile of genes
by C with the marker genes (256 by the whole-cell match) against 1,000 expression-matched sets; stored in
`gate_results.json`, `check3b.H_cellmarker`: 124 against 65.5 expected, 1.89-fold, p = 1/1,001.
No text, table or figure of the paper prints it or a number derived from it; the gate's pass does not rest on it.

## 7. What the record does not bear out in a ruling's premise

No ruling was left unapplied. Five things in the record differ from what the amendment or the brief states.

| # | Stated | What the record shows |
|---|---|---|
| a | The brief: "the three tests that use the list" | Seven tracked scripts read the list and all match the whole cell value (L10, section 4). The three tests are the only uses the current paper prints. The four others are stored and not printed: `gate_results.json` `check3b.H_cellmarker` (1.89-fold, p at the floor); `robustness_results.json` `joint_matched_3b.CellMarker` (1.16-fold, p = 0.011); `cellmarker_retention.csv`, the legacy S8 Table that was cut from the paper; the two result files of March under `output/validation/v3_cellmarker/` |
| b | Ruling 3: "256 of its genes entered where 612 are named" | True of T217, which uses the 15,940 genes with a defined C. T34 uses all 16,959 genes: 257 entered where 619 are named. T35 uses the 2,738-gene background: 56 where 130 |
| c | Ruling 1: the paper "does not say '2.0'" | The submitted manuscript, S1 Text and S2 Text do not contain the word "CellMarker" at all, and the reference list cites neither release. In the paper's files the word is in two cells only, S13 Table rows 34 and 35, without "2.0". "CellMarker 2.0" is said in `DATA_SOURCES.md` (lines 158 and 162, with the reference to Hu et al. 2023), in `docs/declarations.txt` (line 75) and in the deposited plan of 5 June (`docs/preregistration_conserved_contribution_2026-06-05.md`, lines 96 and 154, and its mirror), which is dated |
| d | Ruling 1: "13,605 markers" | 13,605 is the count when the marker column is split on comma and space. Split on the comma alone and trimmed it is 13,604 (`LOOKUPS_brief9.md`, L9(c), section 2). The two other counts, 467 and 158, are exact |
| e | The reading rule: "Sit at the jointly matched background" | The four submitted sentences say "sit at the jointly matched null" (manuscript lines 105 and 190; S1 Text lines 80 and 96). No sentence has "background" there |

## Stop points

None was reached. Both gates passed, the third repeat returned its stored values exactly, the five main figures
pass every requirement, and no ruling was left unapplied.

## The two checks, and the commits

| | `.venv/bin/python -m pytest` | `.venv/bin/python reproduce/validate.py` |
|---|---|---|
| Before the first change (tip `56befa2`) | 195 passed | 232/232 |
| After the last change (tip `2747bc5`) | 195 passed | 232/232 |

Only this file, the notes and the command log were written after the second pair. At `2747bc5` the tree
differs from `56befa2` in 52 files, all under `analysis/redteam/revision/` and
`docs/submission/plosone/revision/figures/`: 12 added and 40 changed. Of the files that existed before this pass and lie outside the figures folder, two were
changed: `PLAN.md` (the amendment, appended) and `LOOKUPS_brief9.md` (L10, appended). The clone is clean apart
from the four untracked result files it had.

| Commit | What |
|---|---|
| `f465b79` | Plan: brief 9, amendment 1 (alone, first) |
| `2582065` | RV24 |
| `4b2188b` | RV25 |
| `98e0147` | The third repeat and the tracked copy |
| `6637015` | The inventory with the five changed rows |
| `f3f9425` | The figures |
| `2747bc5` | Lookup L10 |
| the commit that adds this file | Results, notes and command log |
