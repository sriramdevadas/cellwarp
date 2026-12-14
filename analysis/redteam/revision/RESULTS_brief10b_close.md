# Results of brief 10B, closing step: the rulings on gate 1

Paper PONE-D-26-42571, major revision. Clone `~/cellwarpnext/cellwarp`, branch `plosone-revision`; the tip before the step was `76d5391`, the closing commit of brief 10B. This file is written by `analysis/redteam/revision/brief10b_close_results.py`: every number in it is read from a tracked record, from the files themselves, from the history, or from an output that was kept in the scratch folder of the session for an entry of the command log (`analysis/redteam/revision/COMMANDS_brief10b_close.log`), and each sentence on a state is tied to that state by a check of the script. Entries of the log are cited by their number.

## At the head

**Step 1.5: nothing to report.** Each of the 3 checks that now read an end of an interval reads a stored end that rounds to the end that Table 1 prints:

| Check | Row of Table 1 | Manuscript line | Table 1 prints | The file stores, lower and upper end | The check expects |
| --- | --- | --- | --- | --- | --- |
| 139 | Sun 2023 | 103 | (−0.387, 0.659) | -0.387 and 0.659 | 0.659, tolerance 0.0005 |
| 143 | PanSci | 104 | (−0.409, 0.616) | -0.409 and 0.616 | 0.616, tolerance 0.0005 |
| 147 | pan-Census | 106 | (−0.659, 0.161) | -0.6589353864540262 and 0.16091028901281082 | 0.161, tolerance 0.0005 |

The lower ends round to the printed ones as well. So no check is left unchanged under Step 1.5.

**Stops: none.** No stop point was reached.

1. Each of the 13 fields of Step 1 was read at the tip before anything was changed (entry 13) and holds the value that the table of the brief gives: 13 of 13. The record of Fig 4B names the file and the field of check 230 (Step 1.2, below).
2. No field needed a change to the checker. The second number of a list is addressed by its position, as check 136 addresses a row of a list (`rows.24.value`): the fields of checks 139, 143 and 147 end in `.1`. Outside its list of checks, `reproduce/validate.py` is the text it was at `76d5391`.
3. The four gates pass after the change (section 3).
4. The step changed 10 files, listed in section 7. None is a file of the paper, a test, a document of the submission or a file of the upload folder; the check of the upload set and the md5 of the two DOCX are the same before and after (section 4).

**Departures from the brief, and what was done beyond its words.**

1. Three comment paragraphs of `reproduce/validate.py` were rewritten. They stand before the checks of the mouse lemur, of the cross-atlas intervals and of the worked example, were written in brief 10B, and said that these checks were as they were, read the file of the submitted run, or were listed as not settled in `analysis/redteam/revision/RESULTS_brief10b.md`. The brief does not name them; left as they were, they would have been untrue. They were changed as every other line of the check file was, through the readings (3 of its 12 entries `comment_edits`) and the apply script.
2. `analysis/redteam/revision/brief10b_results.py` now reads 5 files as they stood at `76d5391` (the plan, the readings, the apply script, the table of checks and the check file) and the history up to that commit. Step 4 asks that `analysis/redteam/revision/RESULTS_brief10b.md` still come out of its script; without this the script would describe the table of this step and stop. It also holds one new check, on row T01 of the closed inventory.
3. This file is written by a script, `analysis/redteam/revision/brief10b_close_results.py`, which is committed with it. The brief names the file and not a script.
4. The gates and the three results of Step 0.3 that stand here as "after" were run after the last change, with every file of the step in place, this one among them, and before the closing commit, of which this file is a part. The run on the tip after that commit is made by the script that the closing block of the command log prints, and its results are in the text file beside the zip.
5. The brief calls the class of the 50 checks "changed". The table writes `value changed`, the word it has had since Step 4 of brief 10B, also for the 7 that are pointed elsewhere and keep their expected value; the column `what_was_done` tells the two apart.

## In short

| Commit | Time | What |
| --- | --- | --- |
| `d71a4fd` | 2026-12-14 13:16 | Revision plan: amendment to the block of brief 10B, the adviser's rulings on gate 1 |
| `7e8764b` | 2026-12-14 13:35 | Revision brief 10B, closing step: the adviser's rulings on gate 1 applied to 18 checks |

The closing commit, which adds this file, its script and the command log and holds the correction of Step 4, follows them.

- **Step 0** holds: the clone at `76d5391`, clean apart from the four untracked files of `analysis/conserved_contribution/` (entry 1); before the first change pytest alone gives 506 passed, and the four gates give 232 of 232 checks, 506 tests passed, 30 of 30 pairs and 3 of 3 pins, the numbers of rule 2; the check of the promotion covers 60 of 60 files, the check of the upload set 32 of 32, and the two DOCX have the md5 of the manifest and of the brief (entry 5).
- **The plan amendment** is the quoted paragraph of the brief, taken from its copy and not typed, with the date of the commit in front (entry 8); it was committed alone and first, as `d71a4fd` (entry 9).
- **Step 1**: 13 checks read the file of the recomputation. 7 keep their expectation (107, 108, 137, 141, 145, 146 and 185); 6 have a new one (138, 139, 142, 143, 147 and 230).
- **Step 2**: 5 checks (222 and 226 to 229) keep file, field, expected value and tolerance, are classed as no longer reported, and carry the sentence of the brief in front of their reference text.
- **Step 3**: the table has 232 rows and none is not settled; the expected counts are confirmed, none is corrected (section 2). Gate 1 has 232 checks and 232 pass; the four gates pass (section 3).
- **Step 4**: row T01 says what the ruling says, and the sentence of section B2 was corrected where it is written (section 5).
- Nothing was pushed, fetched, tagged, deposited or uploaded. No result file was written into, no file of the paper, no test and no document was changed, and nothing in the upload folder was built again.

## 1. The 18 checks

For each check: what it read before, what it reads now, the expectation before and after, and the value that the field holds. "Before" is the check file at `76d5391`. The values are read from the result files as they are; the checker reads a stored `true` as 1 and a stored `false` as 0. All 18 pass in the run of gate 1 after the last change.

### Step 1: thirteen checks read the file of the recomputation

- **Check 107**, "Mouse lemur: permutation p below the stated bound". Read before: `analysis/mouse_lemur/procrustes_results.json`, `permutation_test.p_value`, expecting below 0.0001; that field holds 9.999000099990002e-05. Reads now: `analysis/redteam/revision/rv11_mouse_lemur_rebuild.json`, `corrected.p_value`, expecting below 0.0001, as before. The field holds 9.999000099990002e-05, the value that the table of the brief gives.
- **Check 108**, "Mouse lemur: matched cell types". Read before: `analysis/mouse_lemur/procrustes_results.json`, `n_types`, expecting 15, tolerance 0; that field holds 15. Reads now: `analysis/redteam/revision/rv11_mouse_lemur_rebuild.json`, `corrected.n_types`, expecting 15, tolerance 0, as before. The field holds 15, the value that the table of the brief gives.
- **Check 185**, "Mouse-lemur: shared ortholog gene space". Read before: `analysis/mouse_lemur/procrustes_results.json`, `gene_space`, expecting 13796, tolerance 0; that field holds 13796. Reads now: `analysis/redteam/revision/rv11_mouse_lemur_rebuild.json`, `corrected.genes`, expecting 13796, tolerance 0, as before. The field holds 13796, the value that the table of the brief gives.
- **Check 137**, "Cross-atlas CI (Sun2023): n as read from the source artifact". Read before: `analysis/ranking_replication/cross_atlas_ci_results.json`, `pairs.sun2023.n`, expecting 15, tolerance 0; that field holds 15. Reads now: `analysis/redteam/gate1/followup/v8_matched_n_reruns.json`, `rows.Sun2023.n`, expecting 15, tolerance 0, as before. The field holds 15, the value that the table of the brief gives.
- **Check 138**, "Cross-atlas CI (Sun2023): interval contains zero". Read before: `analysis/ranking_replication/cross_atlas_ci_results.json`, `pairs.sun2023.ci_contains_zero`, expecting 1, tolerance 0; that field holds true. Reads now: `analysis/redteam/gate1/followup/v8_matched_n_reruns.json`, `rows.Sun2023.ci_excludes_zero`, expecting 0, tolerance 0. The field holds false, the value that the table of the brief gives.
- **Check 139**, "Cross-atlas CI (Sun2023): upper end of the interval, past 0.20" (until this step: "Cross-atlas CI (Sun2023): interval contains 0.20"). Read before: `analysis/ranking_replication/cross_atlas_ci_results.json`, `pairs.sun2023.ci_contains_0_20`, expecting 1, tolerance 0; that field holds true. Reads now: `analysis/redteam/gate1/followup/v8_matched_n_reruns.json`, `rows.Sun2023.matched_n_ci95.1`, expecting 0.659, tolerance 0.0005. The field holds 0.659, the value that the table of the brief gives.
- **Check 141**, "Cross-atlas CI (PanSci): n as read from the source artifact". Read before: `analysis/ranking_replication/cross_atlas_ci_results.json`, `pairs.pansci.n`, expecting 16, tolerance 0; that field holds 16. Reads now: `analysis/redteam/gate1/followup/v8_matched_n_reruns.json`, `rows.PanSci.n`, expecting 16, tolerance 0, as before. The field holds 16, the value that the table of the brief gives.
- **Check 142**, "Cross-atlas CI (PanSci): interval contains zero". Read before: `analysis/ranking_replication/cross_atlas_ci_results.json`, `pairs.pansci.ci_contains_zero`, expecting 1, tolerance 0; that field holds true. Reads now: `analysis/redteam/gate1/followup/v8_matched_n_reruns.json`, `rows.PanSci.ci_excludes_zero`, expecting 0, tolerance 0. The field holds false, the value that the table of the brief gives.
- **Check 143**, "Cross-atlas CI (PanSci): upper end of the interval, past 0.20" (until this step: "Cross-atlas CI (PanSci): interval contains 0.20"). Read before: `analysis/ranking_replication/cross_atlas_ci_results.json`, `pairs.pansci.ci_contains_0_20`, expecting 1, tolerance 0; that field holds true. Reads now: `analysis/redteam/gate1/followup/v8_matched_n_reruns.json`, `rows.PanSci.matched_n_ci95.1`, expecting 0.616, tolerance 0.0005. The field holds 0.616, the value that the table of the brief gives.
- **Check 145**, "Cross-atlas CI (pan-Census): n as read from the source artifact". Read before: `analysis/ranking_replication/cross_atlas_ci_results.json`, `pairs.pan_census.n`, expecting 22, tolerance 0; that field holds 22. Reads now: `analysis/redteam/revision/rv10_pan_census_rebuild.json`, `step4_ranking_at_matched_n_as_V8.corrected.n`, expecting 22, tolerance 0, as before. The field holds 22, the value that the table of the brief gives.
- **Check 146**, "Cross-atlas CI (pan-Census): interval contains zero". Read before: `analysis/ranking_replication/cross_atlas_ci_results.json`, `pairs.pan_census.ci_contains_zero`, expecting 1, tolerance 0; that field holds true. Reads now: `analysis/redteam/revision/rv10_pan_census_rebuild.json`, `step4_ranking_at_matched_n_as_V8.corrected.ci_includes_zero`, expecting 1, tolerance 0, as before. The field holds true, the value that the table of the brief gives.
- **Check 147**, "Cross-atlas CI (pan-Census): upper end of the interval, short of 0.20" (until this step: "Cross-atlas CI (pan-Census): interval contains 0.20"). Read before: `analysis/ranking_replication/cross_atlas_ci_results.json`, `pairs.pan_census.ci_contains_0_20`, expecting 1, tolerance 0; that field holds true. Reads now: `analysis/redteam/revision/rv10_pan_census_rebuild.json`, `step4_ranking_at_matched_n_as_V8.corrected.matched_n_ci95_fisher.1`, expecting 0.161, tolerance 0.0005. The field holds 0.16091028901281082, the value that the table of the brief gives.
- **Check 230**, "Worked example: cross-atlas mean rank shift". Read before: `analysis/worked_example/worked_example_hepatocyte.json`, `cross_atlas.mean_rank_shift`, expecting 9.8333, tolerance 0.001; that field holds 9.833333333333334. Reads now: `analysis/redteam/revision/rv13_precision_vs_shift_corrected.json`, `per_type_mean_rank_shift.hepatocyte.mean_rank_shift_rv13`, expecting 10.0, tolerance 0.001. The field holds 10.0, the value that the table of the brief gives.

### Step 2: five checks that the revised paper no longer reports

- **Check 222**, "Worked example: Layer-2 S at k=5, post-rotation". Reads, as before, `analysis/worked_example/worked_example_hepatocyte.json`, `layer2.S_post`, expecting 0.2383, tolerance 0.0005, as before. The field holds 0.238256672325875. Class: no longer reported.
- **Check 226**, "Worked example: distinct comparisons behind those columns". Reads, as before, `analysis/worked_example/worked_example_hepatocyte.json`, `cross_atlas.n_distinct_comparisons`, expecting 5, tolerance 0, as before. The field holds 5. Class: no longer reported.
- **Check 227**, "Worked example: columns ranking it most divergent". Reads, as before, `analysis/worked_example/worked_example_hepatocyte.json`, `cross_atlas.n_columns_ranking_first`, expecting 4, tolerance 0, as before. The field holds 4. Class: no longer reported.
- **Check 228**, "Worked example: distinct comparisons ranking it most divergent". Reads, as before, `analysis/worked_example/worked_example_hepatocyte.json`, `cross_atlas.n_distinct_comparisons_ranking_first`, expecting 3, tolerance 0, as before. The field holds 3. Class: no longer reported.
- **Check 229**, "Worked example: comparisons sharing neither arm with the primary". Reads, as before, `analysis/worked_example/worked_example_hepatocyte.json`, `cross_atlas.n_comparisons_sharing_no_arm_with_primary`, expecting 1, tolerance 0, as before. The field holds 1. Class: no longer reported.

The reference text of each begins with the sentence of the brief, taken from its copy by a pattern and not typed, and goes on with the text the check had:

- Check 222: "No longer reported: the revised paper neither prints nor draws this type's S after rotation; it is one of the 35 values behind the mean after rotation at k = 5 (check 224), and its file was not superseded. As submitted:"
- Checks 226 to 229, the same sentence for each: "No longer reported: the revised Results section 4 gives this type's position in the four replication pairs of Table 1 and counts neither columns nor comparisons. As submitted:"

## 2. The counts of Step 3.2

`analysis/redteam/revision/validate_checks_after_promotion.csv` was written again by the apply script, and its `--check` passes: run by the script of this file, it builds the check file and the table again from the readings and finds both files on disk equal ("CHECK OK"). No row is "not settled".

| Count | The brief expects | Found in the table |
| --- | --- | --- |
| By class: stands | 175 | 175 |
| By class: no longer reported | 7 (63, 135, 222, 226 to 229) | 7 (63, 135, 222 and 226 to 229) |
| By class: changed (`value changed` in the table) | 50 | 50 |
| Unchanged in file, field and expected value | 182 | 182 |
| Expected value changed in the file the check reads | 21 | 21 |
| Pointed elsewhere | 29 | 29 |
| Of them, with the expected value unchanged | seven (107, 108, 185, 137, 141, 145 and 146) | 7 (107, 108, 137, 141, 145, 146 and 185) |
| Removed | 0 | 0 |
| Not settled | 0 | 0 |

All expected counts are confirmed; none had to be corrected. Of the 29 checks pointed elsewhere, 22 have a new expected value: the 16 that brief 10B pointed elsewhere and the 6 of this step that do not keep theirs (138, 139, 142, 143, 147 and 230). The 7 checks that are no longer reported are the 2 that the lookup classed so and the 5 of Step 2.

## 3. The gates, before and after

| Run | Gate 1: checks passed | Gate 2: tests passed | Gate 3: pairs equal | Gate 4: pins |
| --- | --- | --- | --- | --- |
| Rule 2 expects | 232 of 232 | 506 | 30 of 30 | 3 of 3 |
| Before the first change (entry 5) | 232 of 232 | 506 | 30 of 30 | 3 of 3 |
| After the apply (entry 32) | 232 of 232 | 506 | 30 of 30 | 3 of 3 |
| Before the second commit (entry 38) | 232 of 232 | 506 | 30 of 30 | 3 of 3 |
| After the last change | 232 of 232 | 506 | 30 of 30 | 3 of 3 |

Each run is `sh scripts/run-gates.sh all` and ends with the line that all four gates ran and passed. pytest alone gives 506 passed before the first change (entry 5) and 506 passed after the last. Gate 1 alone, run on the check file as soon as the apply had written it, gives 232 of 232 (entry 32). The run "after the last change" is the one of departure 4: it is the last entry of the command log, before its closing block, that writes `b10c_gates_after.txt`.

## 4. The three results of Step 0.3, before and after

| Result | Before the first change (entry 5) | After the last change |
| --- | --- | --- |
| `python docs/submission/plosone/promote_review_copy.py --check` | CHECK OK: 60 of 60 canonical files are their sources (49 equal to the tracked source byte for byte and to the record; 11, whose source is not tracked, equal to the md5 of the record) | CHECK OK: 60 of 60 canonical files are their sources (49 equal to the tracked source byte for byte and to the record; 11, whose source is not tracked, equal to the md5 of the record) |
| `python docs/submission/plosone/build_upload_set.py --check` | CHECK OK: 32 of 32 files of the folder are those of the manifest: 30 byte copies of their canonical files, and 2 DOCX files as built | CHECK OK: 32 of 32 files of the folder are those of the manifest: 30 byte copies of their canonical files, and 2 DOCX files as built |
| md5 of the two DOCX of the upload folder | `99d116365c2eef305ad0ee14a54daaf8` (clean) and `a55cc56689731b982c92f3f6c09e40ce` (marked-up) | `99d116365c2eef305ad0ee14a54daaf8` (clean) and `a55cc56689731b982c92f3f6c09e40ce` (marked-up) |

The two md5 are those of the manifest (`docs/submission/plosone/upload_manifest.csv`) and of the brief, before and after. Neither DOCX was built again and the upload set was not written again: the two scripts were run with `--check` only, which writes nothing.

## 5. Step 4: the sentence on row T01 of S13 Table

**Found.** Row T01 is the first of the 219 rows of the closed inventory from which S13 Table was written (`analysis/redteam/revision/s13_inventory_closed_v2.json`), read at the tip (entry 21). It holds the value 0.5222683641667457, names `analysis/permutation_1M/results_1M.json` as its source file, and its note says "The 1,000,000-permutation run." That file gives the ratio of the run with 1,000,000 permutations as the same number. The revised S13 Table prints 0.522268 in the row. The value of the run with 100,000 permutations, as the reference text of check 72 gives it (0.5222677), rounds to the same six digits. So the row says what the ruling says, and the sentence of section B2 was wrong.

**Done.** The sentence was corrected where it is written, in `analysis/redteam/revision/brief10b_results.py`, and marked with its date; `analysis/redteam/revision/RESULTS_brief10b.md` was then written again by its script (entry 22). It differs from the file at `76d5391` in that one paragraph, 1 line added and 1 removed. Run once more after the last change, the script writes the same bytes (md5 `e4070a3aae10cdf8a6776d0890e4160a`).

- Before: "row T01 of the revised S13 Table prints 0.522268, which is the value of the run with 100,000 permutations as the reference text of check 72 gives it (0.5222677), at six digits."
- Now: "row T01 of the revised S13 Table prints 0.522268, which is the ratio of the run with 1,000,000 permutations (0.5222683641667457 in row T01 of the closed inventory, from `analysis/permutation_1M/results_1M.json`); the value of the run with 100,000 permutations, as the reference text of check 72 gives it (0.5222677), rounds to the same six digits. (Corrected on 2026-12-14, in the closing step of brief 10B: this sentence said that the row prints the value of the run with 100,000 permutations.)"

## 6. Step 1 in detail

**The mechanism.** No expected value was typed into `reproduce/validate.py`. File, field, expectation and the value that each field must hold were taken from the copy of the brief by a pattern and written into the readings, with the three labels and the two sentences of Step 2 (entry 24); `--report` then listed what would be done (entry 25), `--apply` wrote the check file and the table, and `--check` passed (entry 28). The apply script was changed for this (107 lines added, 13 removed): it takes a ruled expectation, a label, the second number of a printed string, the record of a figure and a sentence in front of a reference text. It holds each field against the value of the brief, and an expectation marked "as now" against the one the check has. The new provisions were tried on altered copies of the readings in the scratch folder, each with `--report`, which writes nothing: 12 cases in entry 34, of which the control passes, 9 are refused, and 2, in which the place of the paper does not bear out the stored end, leave the check exactly as it was and list it under Step 4.7, as Step 1.5 asks; and 6 cases in entry 36, all refused, after a missing file or field was made to end with a sentence.

**1.1 Addressing.** Checks 139, 143 and 147 read the second number of a list of two; their fields end in `.1`, as the field of check 136 ends in the position of a row. The code of the checker was not touched: the diff of `reproduce/validate.py` against `76d5391` (138 lines added, 86 removed) lies inside its list of checks (entry 29).

**1.2 Check 230.** The record of Fig 4B in `docs/submission/plosone/revision/figures/figure_values.json` ("mean cross-atlas rank shift of each included type, corrected columns (y of the points)") names `analysis/redteam/revision/rv13_precision_vs_shift_corrected.json` as its file and `per_type_mean_rank_shift[*].mean_rank_shift_rv13 where included=True` as its field. The hepatocyte is one of the 20 types that the record includes, and its row holds 10.0.

**1.3 Labels.** Three labels changed and the other ten stayed:

- Check 139: "Cross-atlas CI (Sun2023): interval contains 0.20" became "Cross-atlas CI (Sun2023): upper end of the interval, past 0.20".
- Check 143: "Cross-atlas CI (PanSci): interval contains 0.20" became "Cross-atlas CI (PanSci): upper end of the interval, past 0.20".
- Check 147: "Cross-atlas CI (pan-Census): interval contains 0.20" became "Cross-atlas CI (pan-Census): upper end of the interval, short of 0.20".

No test names one of the three old labels. The search was made at the tip before the change (entry 17) and is made again by the script of this file, whose result follows. `reproduce/validate.py` no longer names them. Apart from this file and the command log, these tracked files do:

- `analysis/redteam/revision/promotion_validate_checks.csv`, 3 lines: the table of checks of the lookup of brief 10B, a record of the state before the promotion.
- `analysis/redteam/revision/promotion_dry_run.csv`, 15 lines: the record of the dry runs of that lookup, one line for each run and check.
- `analysis/redteam/revision/RESULTS_brief10b.md`, 1 line: the results of brief 10B, which list check 147 as not settled under the label it had.
- `analysis/redteam/revision/brief10b_step4_readings.json`, 3 lines: the readings, in the notes of the three checks, which give the label of before.
- `analysis/redteam/revision/validate_checks_after_promotion.csv`, 3 lines: the table of checks, in the same notes.

None of them was changed for the sake of a label, since no gate fails. The readings and the table are files of this step, and the notes in them give the old label on purpose.

**1.4 Reference texts.** One sentence each, and each names the file of the recomputation that the check reads:

- 107: Results §1 and Fig 1D caption (p < 10^-4), read from the rebuild of the comparison (rv11_mouse_lemur_rebuild.json, corrected.p_value); a bound and not a value, because the stored p is the permutation floor (0+1)/(n+1), which is strictly below 1e-4
- 108: Fig 1D caption (n = 15), read from the rebuild of the comparison (rv11_mouse_lemur_rebuild.json, corrected.n_types)
- 185: Methods (Data and cell-type matching): the 16,655 BioMart pairs reduce to this many genes present in both matrices, read from the rebuild of the comparison (rv11_mouse_lemur_rebuild.json, corrected.genes)
- 137: Table 1, row Sun 2023 (n = 15), read from the row of the matched-n reruns, the file of the revised interval (v8_matched_n_reruns.json, rows.Sun2023.n); the interval depends on n, so n is gated beside it
- 138: Results §4 and Table 1: the 95% interval of Sun 2023, (−0.387, 0.659), includes zero; read from the row of the matched-n reruns (v8_matched_n_reruns.json), which stores the statement as ci_excludes_zero = false, so the check expects 0
- 139: Table 1 prints the interval of Sun 2023 as (−0.387, 0.659), and Results §4 says that three of the four intervals extend past +0.20, of which this is one; the file of the revised interval stores its two ends and no flag (v8_matched_n_reruns.json, rows.Sun2023.matched_n_ci95), so the check reads the upper end
- 141: Table 1, row PanSci (n = 16), read from the row of the matched-n reruns, the file of the revised interval (v8_matched_n_reruns.json, rows.PanSci.n)
- 142: Results §4 and Table 1: the 95% interval of PanSci, (−0.409, 0.616), includes zero; read from the row of the matched-n reruns (v8_matched_n_reruns.json), which stores the statement as ci_excludes_zero = false, so the check expects 0
- 143: Table 1 prints the interval of PanSci as (−0.409, 0.616), and Results §4 says that three of the four intervals extend past +0.20, of which this is one; the file of the revised interval stores its two ends and no flag (v8_matched_n_reruns.json, rows.PanSci.matched_n_ci95), so the check reads the upper end
- 145: Table 1, row pan-Census (n = 22), read from the rebuild of pan-Census (rv10_pan_census_rebuild.json, step4_ranking_at_matched_n_as_V8.corrected.n)
- 146: Results §4 and Table 1: the 95% interval of pan-Census, (−0.659, 0.161), includes zero; read from the rebuild of pan-Census (rv10_pan_census_rebuild.json), which stores the statement as ci_includes_zero = true
- 147: Table 1 prints the interval of pan-Census as (−0.659, 0.161): of the four intervals it is the one that does not reach +0.20, and Results §4 says that three of them extend past it; the rebuild stores the two ends and no flag (rv10_pan_census_rebuild.json, step4_ranking_at_matched_n_as_V8.corrected.matched_n_ci95_fisher), so the check reads the upper end
- 230: Fig 4B draws this type's mean cross-atlas rank shift and the paper prints no number for it; read from the file that the figure draws from (rv13_precision_vs_shift_corrected.json, per_type_mean_rank_shift.hepatocyte.mean_rank_shift_rv13), the mean with the rebuilt pan-Census column; the worked-example file holds the submitted mean, 9.8333

**1.5 The agreement of file and paper** is at the head of this file.

## 7. The commits and the files

The step changed 10 files:

- `analysis/redteam/revision/PLAN.md`, in the first commit, `d71a4fd`: the amendment, a blank line and one paragraph.
- `reproduce/validate.py`, in the second commit, `7e8764b`: the check file, 138 lines added and 86 removed.
- `analysis/redteam/revision/validate_checks_after_promotion.csv`, in the second commit, `7e8764b`: the table of checks, 18 lines added and 18 removed.
- `analysis/redteam/revision/brief10b_step4_readings.json`, in the second commit, `7e8764b`: the readings, 31 lines added and 29 removed.
- `analysis/redteam/revision/brief10b_step4_apply.py`, in the second commit, `7e8764b`: the script that applies them, 107 lines added and 13 removed.
- `analysis/redteam/revision/RESULTS_brief10b.md` and `analysis/redteam/revision/brief10b_results.py`, in the closing commit: the correction of Step 4.
- `analysis/redteam/revision/RESULTS_brief10b_close.md`, `analysis/redteam/revision/brief10b_close_results.py` and `analysis/redteam/revision/COMMANDS_brief10b_close.log`, new in the closing commit.

The four untracked files of `analysis/conserved_contribution/` were there before the step and were left alone.
