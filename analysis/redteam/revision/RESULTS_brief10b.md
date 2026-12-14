# Results of brief 10B: promotion of the review copy to the canonical paper

Paper PONE-D-26-42571, major revision. Clone `~/cellwarpnext/cellwarp`, branch `plosone-revision`; the tip before the brief was `b83d580`. This file is written by `analysis/redteam/revision/brief10b_results.py`: every number in it is read from a tracked record, from the files themselves, from the history, or from the output that was kept for an entry of the command log (`analysis/redteam/revision/COMMANDS_brief10b.log`), and each sentence on a state is tied to that state by a check of the script. Entries of the log are cited by their number.

## In short

The review copy that the author signed off is the canonical paper. No stop point was reached. Nothing was pushed, fetched, tagged, deposited or uploaded.

| Commit | Time | What |
| --- | --- | --- |
| `62ab6f2` | 2026-12-14 09:06 | Revision plan: brief 10B, rules of the promotion |
| `1e2cffb` | 2026-12-14 09:12 | Revision brief 10B, Step 1: the review copy promoted to the canonical files |
| `bda9e82` | 2026-12-14 09:12 | Revision brief 10B, Step 2: the mirrors of gate 3 follow the promoted files |
| `c1678a3` | 2026-12-14 09:14 | Revision brief 10B, Step 3: the tests pin the promoted files |
| `0eaccf1` | 2026-12-14 10:37 | Revision brief 10B, Step 4: gate 1 follows the revised paper |
| `d50ec46` | 2026-12-14 10:38 | Revision brief 10B, Step 5: the four gates pass at 0eaccf1 |
| `4fcddcf` | 2026-12-14 10:44 | Revision brief 10B, Step 6: the clean DOCX is built from the canonical text |
| `25f8f21` | 2026-12-14 10:53 | Revision brief 10B, Step 7: the marked-up DOCX for upload |
| `d418b09` | 2026-12-14 10:57 | Revision brief 10B, Step 8: the upload set |

The closing commit, which adds this file, its script and the command log, follows them.

- **Step 0** holds: the clone at `b83d580`, clean apart from the four untracked files of `analysis/conserved_contribution/` (entry 1); the four gates before the first change, 232 of 232 checks, 195 tests passed, 30 of 30 pairs, 3 of 3 pins (entry 7); the five md5 of item 3 as the brief gives them; 48 of 48 review files of the file map exist and are tracked, 8 of them with other bytes than at the lookup, taken as they are now.
- **Step 1**: 59 rows of the map; 40 canonical files replaced with other bytes, 10 already equal to their source, 9 written new; the check after the run passed. Today `promote_review_copy.py --check` says: "CHECK OK: 60 of 60 canonical files are their sources (49 equal to the tracked source byte for byte and to the record; 11, whose source is not tracked, equal to the md5 of the record)".
- **Step 2**: 9 mirrors changed, the number that the lookup expects; gate 3 then finds 30 of 30 pairs equal.
- **Step 3**: pytest collects 506 tests and 506 pass; this is the standing number. Three constants and one pattern changed in two test files, and one test file is new.
- **Step 4**, gate 1 over 232 checks: 188 unchanged, 21 with a new expected value in the file they read, 16 pointed at another file with a new expected value, 0 removed, 7 not settled and left exactly as they were. No check falls under Step 4.7.
- **Step 5**: the four gates pass at `0eaccf1`: 232 of 232 checks, 506 tests, 30 of 30 pairs, 3 of 3 pins.
- **Step 6**: the part `word/document.xml` of the clean DOCX is that of the signed-off review DOCX (154,309 bytes, md5 `063d25589c7d1c1aed55210ebe310c69`): equal, and so are all 17 parts.
- **Step 7**: the unchanged and the added runs of the marked-up DOCX give the text of the clean DOCX: equal. The unchanged and the struck runs give the manuscript as submitted, in order, everywhere but inside the reference list, where each of the 36 submitted references is given back once in the order of the revised list. The number of numbered lines was not read: it needs the file laid out, and no window application was started.
- **Step 8**: the upload set holds 32 files: 30 under the journal's names, one for each of the 30 items that the promoted manuscript cites, and the two DOCX. Every cited item is present exactly once and no other file is in the folder. The five main figures are within the limits.
- The four gates pass with Step 8 in place (entry 150): 232 of 232, 506, 30 of 30, 3 of 3.

## At the head: what the brief asks to be reported first

### A. Checks of Step 4.7, where the result file and the paper disagree at the digits printed

None. For each of the 37 checks that were changed (Steps 4.1, 4.2, 4.5 and 4.6), the value that the result file holds rounds to every number that the revised paper prints for the quantity, or meets the statement that the paper makes of it; the column `agreement_of_file_and_paper` of `validate_checks_after_promotion.csv` gives the place and the comparison for each.

### B. Items that are not settled

**B1. 7 checks of gate 1 are left exactly as they were** (class `not settled`): 147, 222 and 226 to 230. Each still passes, and each confirms something that the revised paper no longer reports in that form. None could be changed or removed under the rules: rule 2 of the plan block allows a new expected value only where a tracked file holds it and the paper prints it, and rule 3 allows a removal only where the check reads a result file that the revision superseded.

- **Check 147**, "Cross-atlas CI (pan-Census): interval contains 0.20" (expects 1, tolerance 0; reads `analysis/ranking_replication/cross_atlas_ci_results.json`, `pairs.pan_census.ci_contains_0_20`). The check confirms that the interval of pan-Census contains 0.20. That held for the submitted interval ([-0.485, +0.400]) and does not hold for the revised one: Table 1 prints (−0.659, 0.161), and Results section 4 says that three of the four intervals extend past +0.20. The revised paper therefore reports another value for the quantity, but no tracked file stores it: the rebuild (rv10_pan_census_rebuild.json, step4_ranking_at_matched_n_as_V8.corrected) stores the two ends of the interval (matched_n_ci95_fisher) and a flag for zero, none for 0.20. A ruling would settle it: either the check reads the stored upper end and expects the 0.161 that Table 1 prints, or it is removed.
- **Check 222**, "Worked example: Layer-2 S at k=5, post-rotation" (expects 0.2383, tolerance 0.0005; reads `analysis/worked_example/worked_example_hepatocyte.json`, `layer2.S_post`). The revised paper neither prints nor draws the hepatocyte's S after rotation at k = 5: the submitted Results section 4 printed 0.238, the revised section does not, and Fig 2A draws S before rotation only. The check therefore confirms a value that the revised paper does not report. It is not removed, because the second condition of a removal is not met: the field is a cell of output/mechanistic/ellipsoid_alignment/35type_alignment_scores.csv, which the revision did not supersede. A ruling would settle it: remove the check, or keep it as a check on one of the 35 values behind the mean that Fig 2B draws.
- **Check 226**, "Worked example: distinct comparisons behind those columns" (expects 5, tolerance 0; reads `analysis/worked_example/worked_example_hepatocyte.json`, `cross_atlas.n_distinct_comparisons`). The revised Results section 4 no longer counts five comparisons behind six columns; it gives the type's position in the four replication pairs of Table 1. The first condition of a removal is met. The second is in doubt: the check reads the cross-atlas record of analysis/worked_example/worked_example_hepatocyte.json, which was built on the master ranking table, and the revision replaced one column of that table (pan-Census, rv13_precision_vs_shift_corrected.json, columns_replaced); the count that this check reads does not depend on that column, and other checks of the same file stand. A ruling would settle the four checks 226 to 229 together: whether the cross-atlas record counts as a result file that the revision superseded. If it does, they are removed.
- **Check 227**, "Worked example: columns ranking it most divergent" (expects 4, tolerance 0; reads `analysis/worked_example/worked_example_hepatocyte.json`, `cross_atlas.n_columns_ranking_first`). As check 226. The revised paper reports no count of columns that rank the type first; S1 Table still shows rank 1 in the columns of Sun 2023, CellHint and Macaque, and the fourth column that the check counts, CellHint harmonized, is no column of S1 Table.
- **Check 228**, "Worked example: distinct comparisons ranking it most divergent" (expects 3, tolerance 0; reads `analysis/worked_example/worked_example_hepatocyte.json`, `cross_atlas.n_distinct_comparisons_ranking_first`). As check 226. The submitted count of comparisons that rank the type first is not in the revised text, which counts two of the four replication pairs of Table 1; no tracked file stores that count.
- **Check 229**, "Worked example: comparisons sharing neither arm with the primary" (expects 1, tolerance 0; reads `analysis/worked_example/worked_example_hepatocyte.json`, `cross_atlas.n_comparisons_sharing_no_arm_with_primary`). As check 226. The revised paragraph no longer says how many of the comparisons replace both arms.
- **Check 230**, "Worked example: cross-atlas mean rank shift" (expects 9.8333, tolerance 0.001; reads `analysis/worked_example/worked_example_hepatocyte.json`, `cross_atlas.mean_rank_shift`). The check confirms 9.8333, the type's mean rank shift over the six columns of the submitted master table. The revised Fig 4B draws the shifts with the rebuilt pan-Census column (figure_values.json: analysis/redteam/revision/rv13_precision_vs_shift_corrected.json, per_type_mean_rank_shift[*].mean_rank_shift_rv13), where the value of this type is 10.0. The paper prints no number for a single type, now or when submitted, and rule 2 of the plan allows a new expected value only where the paper prints it. A ruling would settle it: whether a value that a figure draws, tied to its field by the record of the figure, may be gated (then the check reads that field and expects 10.0), or whether the check is removed with 226 to 229.

What I would do, if asked: remove 226 to 229 (the counts of a paragraph that the revision rewrote); point 147 at the stored upper end of the revised interval; and decide 222 and 230 together with the question whether gate 1 may hold a value that the paper only draws.

**B2. 3 standing checks hold the headline ratio at more digits than the manuscript prints, and S13 Table prints other digits there** (checks 72, 105 and 203). The lookup lets them stand, and Step 4.4 says that the 39 that stand stay as they are, so nothing was changed and Step 4.7, which speaks of the changed checks, does not reach them. The table records it all the same: each expects 0.5222043226858066, tolerance 1e-09, the value of the run with 10,000 permutations, which its file holds; the manuscript prints 0.522 (line 172), to which that value rounds; row T01 of the revised S13 Table prints 0.522268, which is the ratio of the run with 1,000,000 permutations (0.5222683641667457 in row T01 of the closed inventory, from `analysis/permutation_1M/results_1M.json`); the value of the run with 100,000 permutations, as the reference text of check 72 gives it (0.5222677), rounds to the same six digits. (Corrected on 2026-12-14, in the closing step of brief 10B: this sentence said that the row prints the value of the run with 100,000 permutations.) A ruling would settle whether these three follow S13 Table at its six digits or stay as anchors of the stored run.

**B3. The marked-up DOCX.** (a) The second comparison of Step 7.4 does not hold over the whole text in order: the first 11,403 words agree and the first difference falls in line 256 of the submitted text, inside the reference list. Up to the heading of the list (10,904 words) and from the next heading on (3,258 words) the order is that of the submitted manuscript. Inside the list the file gives the references in the order of the revised list, with the removed ones after it: 30 of the 36 stand in rising order and 6 would have to be moved. The pairing and the marking of the builder were not changed. (b) The number of lines that Word numbers was not read. (c) The file holds 18 parts, 1 more than the clean DOCX: `docProps/thumbnail.jpeg`, the picture that the library puts into every new file; the builder of the clean DOCX takes it out, this one does not.

**B4. 10 build scripts of the review copy name, in their code, a canonical file that now holds the revised bytes, or put a path together from the folder of the canonical texts and a variable.** The design keeps these scripts as the producers of the revised paper (design point 1), and they read the canonical file as the paper as submitted. Two were changed in this brief because a step needed them (`review/src/build_markup_docx.py` and `tables/src/build_layer2_dimension_table.py`: the first now takes the submitted text from the history, the second the submitted table from an option). The other 8 were neither changed (rule 3) nor run: as they stand they would no longer find the submitted input at the canonical path. What would settle it: a word, in a later brief, on how each is to come to the submitted file, from the history or by an option.

| Script under `revision/` | Line: canonical file that it names, or the path it puts together |
| --- | --- |
| `fields/src/build_declarations.py` | 116, 565: `declarations.txt` |
| `review/src/build_line_map.py` | 90: `PLOS / MANUSCRIPT`; 90: `S1_Text.txt`; 91: `S2_Text.txt` |
| `review/src/build_markup_docx.py` (changed in this brief) | 108: `manuscript_combined.txt` |
| `tables/src/build_S1.py` | 40: `table_S1.xlsx` |
| `tables/src/build_S10.py` | 71: `table_S10_markernull.csv` |
| `tables/src/build_S13.py` | 79: `table_S13_test_inventory.xlsx` |
| `tables/src/build_layer2_dimension_table.py` (changed in this brief) | 62: `table_S14_layer2_dimension.csv` |
| `text/src/apply_main_text.py` | 66: `manuscript_combined.txt`; 67: `build_manuscript_docx.py` |
| `text/src/apply_supporting_text.py` | 110: `PLOS / name` |
| `text/src/check_revised_texts.py` | 71: `manuscript_combined.txt`; 300, 386: `PLOS / name` |

The list is that of a search for the canonical paths and names of the 41 files that were replaced with other bytes, and for the canonical DOCX builder, in the code of the 47 Python files under `revision/` (the docstring at the head of each and comment lines left out), together with every place where a script joins its constant `PLOS`, the folder of the canonical texts, to a variable. A line that names a file is not yet a line that reads it; the scripts were not run.

### C. Done beyond the words of the brief; each can be taken out on a word

1. **Step 6.** The entry point compares the part `word/document.xml` of the file it wrote with that of the signed-off review DOCX and ends with status 1 if they differ. The brief asks for the two checks before the build; this third one is rule 5 of the plan block made part of the build. The brief also asks for an output path in the review builder: none was needed, because the builder already takes `--output`, so only the two header lines changed there (2 lines added, 2 removed).
2. **Step 7.** `build_markup_docx.py` read the canonical text as the submitted one, and since Step 1 that path holds the revised text. It now takes the submitted text from the history at `4b2d14b`, or from a file given with `--submitted`, and requires the md5 that the log of Part 1 of brief 10A records (`a225aff3ac1a40fc5a0898da9bf11c25`). The brief does not name this change; the step could not be done without it.
3. **Step 7.2.** The review markup opened with a banner and, after it, a key to the marks. Both give way to the one line of the brief, since the line says what the key said. If only the banner was meant, the key comes back in one edit.
4. **Step 4.6.** For the same reason as in point 2 the review builder of S14 Table takes the submitted table from an option (`--submitted PATH`); its default is the canonical path as before.
5. **The plan block.** The brief gives it as a quoted block whose first words are "2026-12 (date of the commit).". `PLAN.md` holds it without the quote marks and with the date of the commit written out, "2026-12-14."; every other character is that of the brief (4 lines added, the block and an empty line before it).
6. **Records.** Where the brief says "record" or "check by script", the record is a text file beside a small script that writes it (Steps 0, 1, 5, 6, 7 and 8). The scripts are named with each step below.
7. **Step 4.8.** 6 reference texts were corrected beyond the 35 pointers and the 11 numbers of the lookup, because the sentence they quoted is no longer in the paper (checks 143, 179, 180, 218, 221 and 231); the note of each says so.

### D. Left as they are, and now describing the paper as submitted

By design point 5 no document was changed, and by rule 3 no file of the review copy beyond the three named.

- 6 tracked files outside the review copy and the red-team folder name `build_manuscript_docx.py` where they speak of the build of the submitted DOCX, which that path held until `d50ec46`: `.gitignore`, `SCOPE.md`, `docs/submission/plosone/SUBMISSION_RECORD.md`, `pyproject.toml`, `reproduce/README.md`, `reproduce/environment_ground_truth.txt`. Of these only `.gitignore` was changed, and not in the lines that name it.
- `review/src/build_manuscript_docx_review.diff`, the tracked diff of the review builder against the canonical builder, no longer comes out of the two files at the tip: the canonical path now holds the entry point. The builder as submitted is `git show d50ec46:docs/submission/plosone/build_manuscript_docx.py`.
- `review/build_manuscript_docx_review.report.txt` of brief 10A holds the path of the home folder in 3 of its lines (1, 21, 84). It is a file of the review copy and was not changed; it would have to be dealt with before a deposit.
- `review/CellWarp_PLOSONE_manuscript_markup.docx` is the marked-up copy as brief 10A built it; the changed builder no longer writes it and it stays as it is.

## Step 0: preconditions

Record: `brief10b_step0_check.txt`, written by `brief10b_step0_check.py`.

- Item 1 (entry 1): branch `plosone-revision`, tip `b83d580`, four untracked files, all under `analysis/conserved_contribution/`.
- Item 2 (entry 7): `sh scripts/run-gates.sh all` gave 232 of 232 checks, 195 tests passed, 30 of 30 pairs and 3 of 3 pins, the numbers of the brief.
- Item 3: the three review texts, the signed-off review DOCX and its part `word/document.xml` have the md5 that the brief gives (and the part its 154,309 bytes).
- Item 4: the file map of the lookup has 48 rows; 48 review files exist and all are tracked; 40 have the bytes of the lookup and 8 have changed since, in later passes of the review copy: `text/manuscript_combined.txt`, `text/S1_Text.txt`, `tables/S13_Table.xlsx`, `figures/out/S1_Fig.pdf`, `figures/out/S1_Fig.png`, `figures/out/S2_Fig.pdf`, `figures/out/S2_Fig.png`, `fields/declarations_revised.txt`. They were taken as they are now, and the record holds both md5 of each. 39 rows have a canonical file and 9 are marked new.

## The plan block

`62ab6f2` changes `PLAN.md` alone (4 lines added, 0 removed) and stands directly on `b83d580`. See C5 for the date line.

## Step 1: the promotion script and the copies

Files: `docs/submission/plosone/promotion_map.csv`, `promotion_record.csv` and `promote_review_copy.py`; record of the vendored sources: `brief10b_step1_bg_check.txt`, written by `brief10b_step1_bg_check.py`.

| Kind | Rows | Replaced with other bytes | Already equal | New |
| --- | ---: | ---: | ---: | ---: |
| text | 3 | 3 | 0 | 0 |
| table | 18 | 4 | 10 | 4 |
| figure | 25 | 21 | 0 | 4 |
| field | 2 | 1 | 0 | 1 |
| vendored basal-ganglia result | 11 | 11 | 0 | 0 |
| summary (added in Step 4.6) | 1 | 1 | 0 | 0 |
| all | 60 | 41 | 10 | 9 |

- The map had 59 rows in Step 1 and has 60 since Step 4.6. The 39 files that had a canonical file keep its path.
- **Names chosen for the 9 new files**, each after the pattern of its folder: `docs/supplementary_materials/table_S15_ranking_agreement.csv`, `docs/supplementary_materials/table_S16_harmonized_concordance.csv`, `docs/supplementary_materials/table_S17_pan_census_datasets.csv`, `docs/supplementary_materials/table_S18_layer2_adjustments.csv`, `figures/submission/supplementary/figS1_pipeline_validation.png`, `figures/submission/supplementary/figS2_parameter_protocol_sensitivity.png`, `figures/submission/supplementary/figS3_bootstrap_rankings.png`, `figures/submission/supplementary/figS5_markernull.png`, `docs/submission/plosone/ABSTRACT.txt`.
- **The 11 vendored basal-ganglia files** take their recomputed counterparts of `data/revision/bg_mirror_counts_log1p/`, paired as run 4 of the lookup paired them and marked in the map as sources that are not tracked. Each source has the sha256 of the safety list and the bytes of the file of the same path in the basal-ganglia repository, which was read only: it is at `b62df80` (2026-12-07), no longer at `bf562d2`, and clean; all 11 files are tracked there.
- The script was tried twice on an export of the tip in the scratch folder before it ran in the clone (entries 20, 21). The run (entry 22): 40 files replaced with other bytes, 10 already equal, the tables that are byte copies of the submitted ones, and 9 written new; `--check` then passed. The commit of Step 1 holds 57 files.
- Today: 60 of 60 canonical files have the md5 of the record; 49 of 49 tracked sources have it too; of the 11 sources that are not tracked, 11 are on this disk and 11 of them have it.
- `reproduce/MANUSCRIPT_MD5` holds the three md5 of the promoted texts, read from the record: `ee8684e72ff9a921ac9267548789e913` (manuscript_combined.txt), `4b9bb5dc2df279e01ba32a94949afd0d` (S1_Text.txt), `9d5da1fe9b2ac8e74d5548990ac3ae83` (S2_Text.txt).

## Step 2: the mirrors of gate 3

`scripts/build_submission_packet.py --rebuild` wrote 9 mirrors, then `--verify` found 30 of 30 pairs equal (entry 26). They are the 9 that the lookup expects, no more and no fewer: `docs/submission/figures_for_review/Figure_S1.pdf`, `docs/submission/figures_for_review/Figure_S2.pdf`, `docs/submission/figures_for_review/Figure_S3.pdf`, `docs/submission/figures_for_review/Figure_S4.pdf`, `docs/submission/figures_for_review/Figure_S5.pdf`, `docs/submission/figures_for_review/Table_S1.xlsx`, `docs/submission/figures_for_review/Table_S10.csv`, `figures/supplementary/figS4_matched_scale_control.pdf`, `figures/supplementary/figS4_matched_scale_control.png`. The script and its manifest were not changed.

## Step 3: the tests

- `tests/test_submission_packet_consistency.py`: `TABLE_1_LOCK_MD5` was `b88e57aebb7af47bfd4ea63e7cdbbe39` and is `4401839dcb0ca033b416f92929034953`, the md5 of the promoted `table_S13_test_inventory.xlsx`, read from the record.
- `tests/test_table1_callouts.py`: the number of numbered rows was 64 and is 219; the number of supporting captions was 20 and is 25; `CAPTION_RE` was `^(Fig \d+|S\d+ (?:Fig|Table|Text))\.` and is `^(Fig \d+|Table \d+|S\d+ (?:Fig|Table|Text))\.`, and the captions of tables of the main text are counted by an assert of their own, which expects 1. Both counts were taken from the promoted files and are the numbers that the brief expects.
- `tests/test_promotion_sync.py` is new: one test, `test_canonical_files_are_their_sources`, which runs `promote_review_copy.py --check`.
- Before the change (entry 28) 11 of 505 tests failed: `test_figure_cell_names_a_real_display_item` (8); `test_manuscript_captions_parse` (1); `test_table_1_has_rows` (1); `test_table_1_lock_md5` (1). The lookup counts 17 for this state (run 4 of its Part D); the 6 fewer are the tests of the mirrors (`test_packet_matches_canonical`), which Step 2 had already brought into line.
- After it (entry 31) pytest collects 506 tests and 506 pass. **506 is the standing number.**

## Step 4: gate 1

Files: `validate_checks_after_promotion.csv` (one row for each of the 232 checks, 21 columns); `brief10b_step4_readings.json`, the reading by hand (203 readings and 12 corrections of comments); `brief10b_step4_apply.py`, which writes `reproduce/validate.py` from the check file at `c1678a3` and the readings, writes the table, and with `--check` finds both unchanged.

| Class | Checks | Classed by the lookup | Classed by hand | What was done |
| --- | ---: | ---: | ---: | --- |
| stands | 186 | 39 | 147 | unchanged |
| value changed | 37 | 15 | 22 | 21 expected value changed in the file they read; 16 pointed elsewhere, expected value changed |
| no longer reported | 2 | 2 | 0 | unchanged (Step 4.3) |
| not settled | 7 | 0 | 7 | left as they are |
| all | 232 | 56 | 176 | |

As the send-back counts them: unchanged 188; expected value changed 21; pointed elsewhere 16; removed 0; not settled 7.

- **Expected value changed in the file the check reads (21).** 44: 18 to 11; 46: 25 to 24; 48: 8 to 10; 52: 7 to 9; 56: 5 to 8; 163: 34 to 17; 164: 11 to 3; 165: 11 to 7; 190: 37 to 46; 191: 48 to 49; 192: 40 to 49; 193: 49 to 51; 194: 39 to 48; 195: 47 to 49; 196: 0.027 to 0.0217; 197: 0.0208 to 0.0204; 198: 0.025 to 0.0204; 199: 0.0204 to 0.0196; 200: 0.0256 to 0.0208; 201: 0.0213 to 0.0204; 202: 0.0137 to 0.08910490654292133.
- **Pointed elsewhere, with the value that the revised paper prints (16).** 9: `rv25_marker_split_t34_t35.json`, `before_and_after_the_split.T34.split_on.fold`; 10: `rv25_marker_split_t34_t35.json`, `before_and_after_the_split.T34.split_on.p`; 11: `rv25_marker_split_t34_t35.json`, `before_and_after_the_split.T35.split_on.p`; 64: `rv21_nested_labels_ratio.json`, `runs.T80.obs_over_null_median`; 68: `rv21_nested_labels_ratio.json`, `runs.T81.obs_over_null_median`; 106: `rv11_mouse_lemur_rebuild.json`, `corrected.obs_null_ratio`; 113: `rv19_exact_p_six_landmarks.json`, `tests.c_scripts09.exact.exact_p`; 115: `rv19_exact_p_six_landmarks.json`, `tests.d_s4_control.exact.exact_p`; 136: `s13_inventory_closed_v2.json`, `rows.24.value`; 140: `s13_inventory_closed_v2.json`, `rows.25.value`; 144: `rv10_pan_census_rebuild.json`, `step4_ranking_at_matched_n_as_V8.corrected.matched_n_rho`; 184: `rv11_mouse_lemur_rebuild.json`, `corrected.pca_components`; 212: `l5d_matched_baselines.json`, `differences_now.pan-Census`; 214: `l5d_matched_baselines.json`, `differences_now.Andrews`; 216: `l5d_matched_baselines.json`, `differences_now.MCA x HCA`; 232: `rv13_precision_vs_shift_corrected.json`, `columns_replaced.Pan_Census.per_type.hepatocyte.replication_rank_corrected`.
- **Not changed:** 186 stand; 63 and 135 stay as Step 4.3 says; 147, 222 and 226 to 230 are not settled (B1 above). No check was removed, so gate 1 still has 232 checks. No tolerance was changed, and no value was typed into a result file: every new expected value is a number as the revised paper prints it, written after the value of the file was found to round to it, or follows from a printed number as the note of the check says (164: 12 less 9; 10 and 11: a range at the last printed digit).
- **Other file than the lookup names:** checks 136 and 140; the note of each gives the reason.
- **Step 4.7.** None (A above). Outside it, the table records other digits for 72, 105 and 203 (B2).
- **Step 4.8.** 59 reference texts were corrected, 28 of them on checks that are otherwise unchanged, and 12 comments. Pointers of Part C that were left as written, each with its reason in the column `note`: checks 23, 58 to 60, 123, 186, 188 and 220. The pointer of check 230, Fig 4B, stays with the check, which is not settled.
- **Standing by the letter, on a file of the submitted run (11 checks: 107, 108, 137 to 139, 141 to 143, 145, 146 and 185).** Each is a count, a floor or a condition that the revised paper still states, so the class is `stands` and nothing changed; the file it reads is that of the submitted run, and the note of each says what the files of the rebuild hold for it.
- **Step 4.6.** Checks 189 to 202 read `analysis/layer2_dimension_table/table_S14_summary.json`, a byte copy of `tables/S14_Table_summary.json`, which the build of the revised table now writes by reading the written table back from disk. `S14_Table.csv` came out byte for byte as it was (md5 `ebf7ea74d9d961b59861872e3296fedf`). The builder changed by 52 lines added and 4 removed (entries 77, 78); the summary is promoted through the map (md5 before `f153925052feb248f6704a06fc065aa7`, now `1a94fe2ca63faa5f8c735e827f91491f`).
- **How it was applied.** The readings and the script were written with the editor (entry 97). In its mode `--report` the script first found one place that did not agree with its file (entry 98: "1 ERRORS; nothing is written"); the place was a slip of the reading and was corrected with nine added places (entry 100). The script then ran on scratch paths (entry 101), in the clone (entry 103), and its `--check` and gate 1 passed (entries 104, 106).
- `reproduce/validate.py`: 252 lines added and 183 removed against `b83d580`; 2460 lines; md5 `068d92728cc5bffa241e26d911d346ce`. Gate 1: 232 of 232 checks pass.

## Step 5: the four gates

Record: `brief10b_step5_gates.txt`, written by `brief10b_step5_gates.py`, which runs the gates once more and keeps the lines that count; the commit of the step holds these two files and nothing else.

At `0eaccf1`, with no tracked file changed (entry 114 and the record): gate 1, 232 of 232 checks; gate 2, 506 tests passed; gate 3, 30 of 30 pairs; gate 4, 3 of 3 pins. No gate fails, so nothing is left of the groups of failures that Part F of the lookup predicts, and stop point 3 is not reached.

## Step 6: the clean DOCX

Record: `brief10b_step6_docx_check.txt`, written by `brief10b_step6_docx_check.py`.

- `.gitignore`: 5 lines added; `docs/submission/plosone/upload/` is not tracked, and no file of it is.
- `docs/submission/plosone/build_manuscript_docx.py` is the entry point of the revised build (196 lines; the builder as submitted had 1156). It requires that the canonical manuscript has the md5 of `reproduce/MANUSCRIPT_MD5` and the bytes of `revision/text/manuscript_combined.txt`, runs the review builder with `--output` and writes `docs/submission/plosone/upload/CellWarp_PLOSONE_manuscript.docx`. Its header says that the builder as submitted stood at this path until `d50ec46` and was last changed in `4b2d14b` (2026-08-25).
- `review/src/build_manuscript_docx_review.py`: the two header lines only (C1).
- The build (entry 126): 17 of 17 parts of the clean DOCX are those of the review DOCX; `word/document.xml` has 154,309 bytes and md5 `063d25589c7d1c1aed55210ebe310c69` in both. **Equal; stop point 4 is not reached.** The md5 of the DOCX as a file changes with every build, because the package carries the time of the build; the record therefore holds the parts.
- The entry point was tried on a copy in the scratch folder (entry 130): it builds; it refuses a canonical text with a byte added, a builder's text with a byte added, and the review DOCX as its output.

## Step 7: the marked-up DOCX

Record: `brief10b_step7_markup_check.txt`, written by `brief10b_step7_markup_check.py`. Builder: `review/src/build_markup_docx.py`, 180 lines added and 31 removed, 635 lines.

- **Page style** (7.1): text 12 pt; headings 18, 16 and 14 pt, bold; 231 of 231 paragraphs double spaced, the cells of Table 1 among them; continuous line numbers and a page number in the footer, by the two functions of the review builder, copied with the two lists they need: the same text in both scripts, and the same settings in both files.
- **The first line** (7.2) is the sentence of the brief, word for word, neither struck nor underlined (C3).
- **Output** (7.3): `docs/submission/plosone/upload/CellWarp_PLOSONE_manuscript_tracked_changes.docx` (entry 139).
- **The runs** (7.4, entry 140), the first line left out: 200 paragraphs of the body and 30 of table cells; 557 runs unchanged, 414 struck through and red, 477 underlined and blue, 0 of any other kind; 11,218 words unchanged, 3,917 struck, 7,487 added.
- **Comparison 1**, unchanged and added runs against the clean DOCX: **equal**. 137 paragraphs agree character for character, 30 more as the title and the legend of a caption that the clean DOCX joins into one paragraph, and the 30 cells of Table 1, which is new and counts as added.
- **Comparison 2**, unchanged and struck runs against the manuscript as submitted (`docs/submission/plosone/manuscript_combined.txt` at `4b2d14b`, 352 lines, 169 of them with text, 15,135 words): **equal in order outside the reference list**, 10,904 words up to its heading and 3,258 from the next heading on; **inside the list each of the 36 submitted references is given back exactly once, in the order of the revised list** (B3). Over the whole text in order the comparison does not hold.
- **Numbered lines:** not read (B3).
- The option `--submitted` was tried (entry 142): the canonical text, which is the revised one, is refused before anything is written; the submitted text builds, and the record comes out with the same bytes.

## Step 8: the upload set

Files: `docs/submission/plosone/upload_map.csv` (30 rows), `build_upload_set.py`, `upload_manifest.csv` (32 rows); record: `brief10b_step8_upload_check.txt`, written by `brief10b_step8_upload_check.py`. The folder `docs/submission/plosone/upload/` is not tracked.

- **The set:** 32 files, 9,401,430 bytes in all: 5 TIFF, 5 PDF, 18 tables (14 .csv, 4 .xlsx), 2 texts and the 2 DOCX. The names are those of the review copy. Each of the 30 copies has the bytes of its canonical file, and that file the bytes of its review file; the two DOCX stand in the manifest with their bytes and md5 as built (79,566 and 96,019 bytes) and were not built again after it was written.
- `build_upload_set.py` (entry 147) wrote the 30 copies; with `--check` it copies nothing and fails unless the folder is the set of the manifest. Tried (entry 149): a byte added to a copy and a file too many are both refused; with them put right the manifest came out as it was.
- **The main figures** (8.3), from the tags of each file, beside the limits as the header of `figures/build_submission_tiffs.py` states them: "PLOS accepts TIFF or EPS only, at 300 to 600 ppi, RGB (8 bit/channel) or grayscale, under 10 MB, and requires the file name to match the in-text citation, so a citation of Fig 1 needs a file named Fig1.tif." The script was read and not run.

| Figure | File | Pixels | Resolution, ppi | Size, in | Color mode | Compression | Bytes |
| --- | --- | --- | ---: | --- | --- | --- | ---: |
| Fig 1 | `Fig1.tif` | 4459 x 2677 | 600 | 7.43 x 4.46 | RGB, 3 channels of 8 bit | LZW | 1,015,300 |
| Fig 2 | `Fig2.tif` | 4422 x 4885 | 600 | 7.37 x 8.14 | RGB, 3 channels of 8 bit | LZW | 1,768,048 |
| Fig 3 | `Fig3.tif` | 4326 x 1980 | 600 | 7.21 x 3.30 | RGB, 3 channels of 8 bit | LZW | 598,868 |
| Fig 4 | `Fig4.tif` | 4465 x 1772 | 600 | 7.44 x 2.95 | RGB, 3 channels of 8 bit | LZW | 592,976 |
| Fig 5 | `Fig5.tif` | 4461 x 3668 | 600 | 7.43 x 6.11 | RGB, 3 channels of 8 bit | LZW | 1,920,582 |

Each is a TIFF file with one image, within 300 to 600 ppi, RGB with 8 bit a channel and under 10 MB, and within the width and height that the script holds as constants.

- **Cited and present** (8.4): the promoted manuscript cites 30 items, 5 main figures, 5 supporting figures, 18 supporting tables and 2 supporting texts; each has exactly one file in the set, and the set holds no file that belongs to no cited item. Table 1 is part of the two DOCX. The cover letter and the response to the reviewers are not part of the set.

## Notes on the run

- **Entries that stopped.** Entry 2: its first words were a slip of typing and the shell stopped on them before any command ran; done again in entry 3. Entry 55: a reading aid typed inline stopped on a wrong key; nothing was written; done again in entry 56. Entry 69: the pattern of a search asked for more repetitions than this grep takes, and nothing was printed; done again in entry 70. Entry 105: its last command counted 0 lines, because its pattern did not allow for the sign before the word, and so ended with status 1; nothing was written; done again in entry 106. Entry 136: a reading aid typed inline stopped on a reference without a number; nothing was written; done again in entry 137. Entry 153: a reading aid typed inline asked the record for a column that only the map has; nothing was written; done again in entry 154.
- Entry 98 is no failure of a command: the script reported a finding and wrote nothing, as it is built to.
- The output of entry 111 in the scratch folder holds the path of the home folder, printed by the script of Step 4; the log does not, and the script prints repository paths since entry 112.
- **Outside the log.** Some files were written with the editor's tools and not by a command of the log, and some looks were made without the helper. The closing block of the log counts every such call from the transcript of the session and prints the scripts of the close; trials of those scripts that stop are named there.
- **Two entry numbers of entry 97 are off.** Its note says, in numbers typed from memory, that the first draft of the readings was written "before entry 79" and the script "after entry 89". The count from the transcript of the session (entry 169, a trial of the audit of the close) has the readings written after entry 80, a second Write call refused after entry 91, and the file written in full after entry 96; and the script written after entry 88 and changed after entry 96. Nothing else leans on the two numbers; the closing block of the log gives the final count.
- **Read only.** No git command was run in `~/cellwarp` and no file opened there; `~/plos_submission/` was not opened; the basal-ganglia repository was read with locks off and nothing was written in it. No network, no package, no window application, no analysis and no canonical producer. The closing block gives the counts behind these sentences.
