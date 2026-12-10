# RESULTS_brief10a_pass4.md

Paper PONE-D-26-42571, major revision. Engineer brief 10A, fourth pass: the accepted cuts, the tissue-pair control described, and exact p-values for its six-type pairs. 2026-12-10. Assembled by `analysis/redteam/revision/brief10a_pass4_results.py` from the records of the build; the numbers are read, not typed, and what the brief expects is read from the brief (sha256 `35828e7387dabbc5a3d2ac1a945e86ea89cc62fdea5d4fc496d6f4dd646d90ee`). The third build is the state of commit `7f52190`; the pass started on the tip `04b9a52`.

Nothing became canonical. No submitted or deposited file, pin, check or canonical builder was changed, no package was installed, no window application was started, nothing was sent over the network, and no number of the closed inventory changed. Parts 1 to 7 ran no analysis. **No stop point of the brief was reached in Parts 1 to 7**; one reading of stop point 7 is put to the adviser in section 6. Part 8 (RV27) ran one analysis, under its own plan block, which was committed first: the gate passes for all 24 pairs, the 11 six-type pairs were enumerated, and 20 of 24 pairs pass under rule (a). Stop point 8 was not reached, and no text, table or figure was changed for the result. When this file was assembled, 53 tracked files differed from the start of the pass: none outside `analysis/redteam/revision/` and `docs/submission/plosone/revision/`, and under `figures/` only the 5 that Part 5 names (`out/S2_Fig.pdf`, `out/S2_Fig.png`, `out/check_report.json`, `out/text_audit.json`, `src/negative_control_figure.py`).

## 1. The three texts: entries applied, and the lines that differ from the third build

| file of the build | entries | applied | failed | strings | lines | md5 | byte-identical to the third build |
|---|---|---|---|---|---|---|---|
| `text/manuscript_combined.txt`, main text | 52 (4 line, 1 titlepage, 23 whole, 17 fragments, 6 after, 1 unchanged) | 52 | 0 | 33 | 409 | `aec8a09d26e9f98558e26e369ddaf5ea` | no |
| the same file, supporting captions | 17 (13 rewrite, 1 none, 2 changes, 1 new_captions) | 17 | 0 | 4 | | | |
| `text/S1_Text.txt` | 36 (19 rewrite, 8 changes, 9 new_section) | 36 | 0 | 9 | 148 | `51d1545d2bc2abc8d6a32ed76168ad89` | no |
| `text/S2_Text.txt` | 2 (2 changes) | 2 | 0 | 3 | 17 | `9d5da1fe9b2ac8e74d5548990ac3ae83` | yes |

- **No string failed.** `apply_main_text.py`: 69 entries, 69 passed, 0 failed; main file: 52 entries = 23 whole paragraphs, 4 lines, 17 with fragments (33 OLD strings, 3 of them deleted), 6 inserts, 1 title page, 1 named as unchanged; captions part of the supporting file: 17 entries = 13 rewritten, 2 with quoted changes (4 strings in all), 1 with no change, 1 with the new captions. `apply_supporting_text.py`: S1_Text.txt: 36 entries, 36 passed, 0 failed (19 rewrite; 8 changes; 9 new_section); S2_Text.txt: 2 entries, 2 passed, 0 failed (2 changes). None of the three scripts was changed.
- The rule on the phrase in supporting captions applies in 1 place, where it applied in 5. References: 36 in the submitted list; [29, 30] removed; 4 added; 38 in the revised list; 36 citation brackets rewritten.
- **The md5 of the new `manuscript_combined.txt` is `aec8a09d26e9f98558e26e369ddaf5ea` and that of the new `S1_Text.txt` is `51d1545d2bc2abc8d6a32ed76168ad89`: each is the md5 that the brief gives for the text the adviser expects.** `S2_Text.txt` is byte-identical to the third build (md5 `9d5da1fe9b2ac8e74d5548990ac3ae83`).
- Against the third build (`text/third_build_comparison.txt`, written by `text/src/compare_texts_with_third_build.py`, which is new: 13 checks, 0 failed): `manuscript_combined.txt` differs in 32 of its 409 lines and `S1_Text.txt` in 3 of its 148, **the lines that the brief names and no other**; each of these lines stands in the revised lines of exactly one entry of the apply records. Worked out here again from the two builds:

| file | line | words in the third build | words now | the entry that gives the line (its kind; its line in the input file) |
|---|---|---|---|---|
| `manuscript_combined.txt` | 56 | 421 | 241 | M10 (after; line 113 of `MAIN_TEXT_PROPOSED.md`): After M54: insert a new paragraph (Results 1, paragraph 3: the marker-similarity null) |
| `manuscript_combined.txt` | 58 | 125 | 89 | M11 (fragments; line 120 of `MAIN_TEXT_PROPOSED.md`): M56 (review PDF lines 125-134): replace two fragments |
| `manuscript_combined.txt` | 68 | 440 | 362 | M12 (fragments; line 148 of `MAIN_TEXT_PROPOSED.md`): M66 (review PDF lines 169-198): replace one fragment (Fig 2 legend) |
| `manuscript_combined.txt` | 70 | 374 | 244 | M13 (after; line 163 of `MAIN_TEXT_PROPOSED.md`): After M66: insert a new paragraph (Results 2, paragraph 2: sensitivity to technical factors) |
| `manuscript_combined.txt` | 72 | 323 | 255 | M14 (whole; line 171 of `MAIN_TEXT_PROPOSED.md`): M68 (review PDF lines 199-217): replace the whole paragraph |
| `manuscript_combined.txt` | 74 | 256 | 161 | M15 (whole; line 178 of `MAIN_TEXT_PROPOSED.md`): M70 (review PDF lines 218-232): replace the whole paragraph |
| `manuscript_combined.txt` | 83 | 304 | 268 | M16 (whole; line 191 of `MAIN_TEXT_PROPOSED.md`): M79 (review PDF lines 243-259): replace the whole paragraph |
| `manuscript_combined.txt` | 86 | 246 | 186 | M17 (whole; line 198 of `MAIN_TEXT_PROPOSED.md`): M82 (review PDF lines 260-279): replace the whole paragraph |
| `manuscript_combined.txt` | 88 | 150 | 137 | M18 (whole; line 206 of `MAIN_TEXT_PROPOSED.md`): M84 (review PDF lines 280-291): replace the whole paragraph |
| `manuscript_combined.txt` | 98 | 251 | 153 | M23 (whole; line 243 of `MAIN_TEXT_PROPOSED.md`): M94 (review PDF lines 315-330): replace the whole paragraph |
| `manuscript_combined.txt` | 112 | 174 | 129 | M25 (after; line 269 of `MAIN_TEXT_PROPOSED.md`): After M94: insert two new paragraphs after Table 1 (Results 4, paragraphs 2 and 3) |
| `manuscript_combined.txt` | 116 | 181 | 133 | M27 (whole; line 287 of `MAIN_TEXT_PROPOSED.md`): M98 (review PDF lines 358-371): replace the whole paragraph |
| `manuscript_combined.txt` | 123 | 267 | 233 | M29 (whole; line 305 of `MAIN_TEXT_PROPOSED.md`): M105 (review PDF lines 392-411): replace the whole paragraph |
| `manuscript_combined.txt` | 126 | 231 | 207 | M30 (fragments; line 313 of `MAIN_TEXT_PROPOSED.md`): M108 (review PDF lines 413-430): replace one fragment (Fig 5 legend) |
| `manuscript_combined.txt` | 186 | 522 | 405 | M42 (whole; line 499 of `MAIN_TEXT_PROPOSED.md`): M164 (review PDF lines 660-693): replace the whole paragraph |
| `manuscript_combined.txt` | 188 | 318 | 320 | M43 (fragments; line 507 of `MAIN_TEXT_PROPOSED.md`): M166 (review PDF lines 694-710): replace one fragment |
| `manuscript_combined.txt` | 218 | 174 | 177 | M47 (fragments; line 627 of `MAIN_TEXT_PROPOSED.md`): M180 (review PDF lines 764-773): replace one fragment |
| `manuscript_combined.txt` | 234 | 389 | 392 | M51 (fragments; line 685 of `MAIN_TEXT_PROPOSED.md`): M196 (review PDF lines 836-865): replace eight fragments (Data and code availability) |
| `manuscript_combined.txt` | 337 | 266 | 151 | C01 (rewrite; line 244 of `SUPPORTING_TEXT_PROPOSED.md`): S1 Fig (line 295): rewritten |
| `manuscript_combined.txt` | 340 | 544 | 421 | C02 (rewrite; line 248 of `SUPPORTING_TEXT_PROPOSED.md`): S2 Fig (line 298): rewritten |
| `manuscript_combined.txt` | 343 | 113 | 67 | C03 (rewrite; line 252 of `SUPPORTING_TEXT_PROPOSED.md`): S3 Fig (lines 300 and 301): rewritten |
| `manuscript_combined.txt` | 346 | 136 | 81 | C04 (rewrite; line 258 of `SUPPORTING_TEXT_PROPOSED.md`): S4 Fig (line 304): rewritten |
| `manuscript_combined.txt` | 349 | 129 | 93 | C05 (rewrite; line 262 of `SUPPORTING_TEXT_PROPOSED.md`): S5 Fig (line 307): rewritten |
| `manuscript_combined.txt` | 358 | 244 | 183 | C07 (rewrite; line 270 of `SUPPORTING_TEXT_PROPOSED.md`): S3 Table (lines 315 and 316): rewritten |
| `manuscript_combined.txt` | 361 | 142 | 99 | C08 (rewrite; line 276 of `SUPPORTING_TEXT_PROPOSED.md`): S4 Table (line 319): rewritten |
| `manuscript_combined.txt` | 364 | 142 | 145 | C09 (changes; line 280 of `SUPPORTING_TEXT_PROPOSED.md`): S5 Table (line 322) |
| `manuscript_combined.txt` | 367 | 432 | 225 | C10 (rewrite; line 286 of `SUPPORTING_TEXT_PROPOSED.md`): S6 Table (line 325): rewritten |
| `manuscript_combined.txt` | 373 | 129 | 92 | C11 (rewrite; line 290 of `SUPPORTING_TEXT_PROPOSED.md`): S8 Table and S9 Table (lines 330 and 331): the former S9 caption, split in two |
| `manuscript_combined.txt` | 379 | 261 | 119 | C12 (rewrite; line 300 of `SUPPORTING_TEXT_PROPOSED.md`): S10 Table (line 334): rewritten |
| `manuscript_combined.txt` | 382 | 146 | 117 | C13 (rewrite; line 304 of `SUPPORTING_TEXT_PROPOSED.md`): S11 Table (line 337): rewritten |
| `manuscript_combined.txt` | 388 | 201 | 124 | C14 (rewrite; line 308 of `SUPPORTING_TEXT_PROPOSED.md`): S13 Table (line 343): rewritten |
| `manuscript_combined.txt` | 391 | 167 | 113 | C15 (rewrite; line 324 of `SUPPORTING_TEXT_PROPOSED.md`): S14 Table (line 346): rewritten |
| `S1_Text.txt` | 27 | 177 | 207 | A06 (rewrite; line 57 of `SUPPORTING_TEXT_PROPOSED.md`): Section 4, line 27 (marker-classification scope): the three fractions |
| `S1_Text.txt` | 116 | 198 | 353 | N15 (new_section; line 181 of `SUPPORTING_TEXT_PROPOSED.md`): 15. Within-atlas floors and the composition-matched comparison |
| `S1_Text.txt` | 140 | 324 | 357 | N21 (new_section; line 205 of `SUPPORTING_TEXT_PROPOSED.md`): 21. Sensitivity of the covariance layer to library complexity and to donors |

  The record also holds, for each line, the words of the third build that are gone and the words that are new, and the unified diff of the two files.
- The checks of the main-text script: 12, none failed. The second reading (`text/src/check_revised_texts.py`, unchanged): 24 checks, 0 failed. The third build had 24 checks, the same ones. Square brackets that are not citations: manuscript_combined.txt [Preprint] x2; S1_Text.txt none; S2_Text.txt none.
- The three `.diff` files against the submitted texts and the logs of `text/` are those of this build (each `.diff` holds the changed lines of a fresh comparison).

## 2. The reference map

`text/reference_map.csv` is **byte-identical to the third build** (md5 `ecf2b7b1349efff0d2083473c627c715`, 40 rows). No citation moves.

## 3. S13 Table, and the other tables

- Rows applied: `inputs/S13_PUBLIC_CHANGES.csv` has 353 rows, the 335 of the third issue unchanged and 18 new at the end; every row was checked before any was applied, and **all 353 applied as stated**. `tables/src/apply_s13_public_changes.py` keeps the wording of two more columns, `Source file` and `Source field` (the change the brief names, in its header); `build_S13.py` is unchanged.
- The cells that differ from the workbook of the third build, cell by cell (`tables/S13_Table_third_build_cells.csv`, written by `tables/src/compare_with_third_build.py`, which is new): on the first sheet **18 cells and no other** of its 219 rows and 18 columns, `Source file` and `Source field` of T03, T04, T09, T10, T18, T62, T63, T64, T65, each empty in the third build; on the second sheet 1 line, the caption, and nothing else: the title and the footnote items are the same.

| row | Source file | Source field |
|---|---|---|
| T03 | `output/phase3/bootstrap/bootstrap_summary.json` | `distances.cv` |
| T04 | `output/phase3/loocv/loocv_summary.json` | `per_type_summary.mean_ratio` |
| T09 | `analysis/donor_split/donor_split_shared_pca_results.json` | `within_species.median_obs_null_ratio` |
| T10 | `analysis/donor_split/donor_split_shared_pca_results.json` | `cross_species_matched.median_obs_null_ratio` |
| T18 | `analysis/within_species_matched/matched_control_results.json` | `all_pairs_stats.mean_obs_null` |
| T62 | `output/phase2/sensitivity/smartseq2/sensitivity_results.json` | `rigidity_comparison.spearman_rho_ranks` |
| T63 | `analysis/simulation_study/simulation_results.json` | `null_calibration.rejection_rate_05` |
| T64 | `analysis/simulation_study/sweep_spread_results.json` | `sweep.3.recovery.1.median_rho` |
| T65 | `analysis/simulation_study/simulation_results.json` | `stability.3.mean_rho` |

- The numeric check against the closed inventory (`s13_compare_numeric.py`, exit 0): rows compared: 219; cells that hold a number: 756; differences: 0
- The wording check (`s13_public_check.py`, exit 0): text cells checked: 3235 (all columns but Source file and Source field, and the second sheet); cells with a listed item: 0
- Status of the 155 entries added in revision: Post hoc 92; Post hoc in part 2; — 61. No cell of Status or Figure/Table is empty.
- The workbook: md5 `38f7ef78a218ac48ec7f666426f8514d` (third build `9a1be5f06b515754aacfe04247b8d15b`). `tables/table_values.json` (md5 `209f441e2492fd341461149925bfd69e`, third build `c61b5ab87a32b71e1155b0df4b61b5a8`) differs in 18 entries, one for each of the new cells, and in no other.

Every other file of `tables/`, 23 files, is byte-identical to the third build (`tables/third_build_comparison.csv`, md5 before and after):

| file | md5 in the third build | md5 now |
|---|---|---|
| `S10_Table.csv` | `f2fd2f66f1344a05f4f26d081626d474` | `f2fd2f66f1344a05f4f26d081626d474` |
| `S10_Table_rule1_check.csv` | `74836949ff744c1b35a5c915b9294fc0` | `74836949ff744c1b35a5c915b9294fc0` |
| `S11_Table.csv` | `18ccbdd76d18a25e2c86e7157f6789b0` | `18ccbdd76d18a25e2c86e7157f6789b0` |
| `S12_Table.csv` | `1a208d4e44f2854a2c104bd78d039b59` | `1a208d4e44f2854a2c104bd78d039b59` |
| `S13_Table_second_build_cells.csv` | `53a21a22943de90fb7f9a5e1100040fe` | `53a21a22943de90fb7f9a5e1100040fe` |
| `S14_Table.csv` | `ebf7ea74d9d961b59861872e3296fedf` | `ebf7ea74d9d961b59861872e3296fedf` |
| `S15_Table.csv` | `6d9fcb6f9ed1d0395506b80758454381` | `6d9fcb6f9ed1d0395506b80758454381` |
| `S16_Table.csv` | `c86272ddbe6b7f76e401a038652ad2a1` | `c86272ddbe6b7f76e401a038652ad2a1` |
| `S17_Table.csv` | `1800c9a39cca430391ae6a841b817afb` | `1800c9a39cca430391ae6a841b817afb` |
| `S18_Table.csv` | `75d5141126491be4b968aaf2f150d8e4` | `75d5141126491be4b968aaf2f150d8e4` |
| `S1_Table.xlsx` | `c6960a2470bc1c39e93d86c6febcd7cc` | `c6960a2470bc1c39e93d86c6febcd7cc` |
| `S1_Table_changes.csv` | `4a35a61d8e0f3c8e59b06a01bfb30b15` | `4a35a61d8e0f3c8e59b06a01bfb30b15` |
| `S2_Table.xlsx` | `8870b738a2d93fea58d422d63267ecb0` | `8870b738a2d93fea58d422d63267ecb0` |
| `S3_Table.csv` | `85481d90eb703c13f16ca916e9c4cbbd` | `85481d90eb703c13f16ca916e9c4cbbd` |
| `S4_Table.csv` | `22d16410ce5bde2abd1a94ce2d4785cc` | `22d16410ce5bde2abd1a94ce2d4785cc` |
| `S5_Table.csv` | `b961236aad7a1d4a939b50ee49021983` | `b961236aad7a1d4a939b50ee49021983` |
| `S6_Table.xlsx` | `df2b3767768645c3a71cf123ff5db048` | `df2b3767768645c3a71cf123ff5db048` |
| `S7_Table.csv` | `302c45fb2aca9b41827b5a838b006c0b` | `302c45fb2aca9b41827b5a838b006c0b` |
| `S8_Table.csv` | `64525cf0007cd47b0b01d851a9c76609` | `64525cf0007cd47b0b01d851a9c76609` |
| `S9_Table.csv` | `87dcb0b27606aafc0ef4f97f1a6c3661` | `87dcb0b27606aafc0ef4f97f1a6c3661` |
| `byte_copies.csv` | `0f10c538365055c402e711b39115364f` | `0f10c538365055c402e711b39115364f` |
| `first_build_comparison.csv` | `47f5fd5209b09a91bfb09aabc551f878` | `47f5fd5209b09a91bfb09aabc551f878` |
| `second_build_comparison.csv` | `797c5c2dd43a07f5d23e6590a1ae10db` | `797c5c2dd43a07f5d23e6590a1ae10db` |

## 4. The declarations

`fields/src/build_declarations.py` reads the table of Part 3 of the brief after the other two (cut by a logged command into `fields/src/da_entries_from_brief_pass4.md`); its row form is new and is named in the header of the script. Rows of the three tables: 11 applied, 1 left as the first brief says, 0 not applied; **both rows of the fourth pass applied, each passage and its words found exactly once**. `fields/declarations_revised.txt` (md5 `b0ee32461ff09f8f0b0c9b2f471a03ca`) differs from the third build in 2 places, the two passages, and in nothing else. Title, short title and abstract are unchanged: `ABSTRACT.txt` is byte-identical and the abstract has 300 words. The diff against the third build:

```diff
@@ -30,2 +30,3 @@ The plans, scripts and result files of the analyses added after submission
-are in the code deposit. The per-donor aggregate files and the result files
-of the conserved-contribution analyses are in the outputs deposit.
+are in the code deposit. The four per-donor aggregate files that the
+conserved-contribution analyses read, and their result files, are in the
+outputs deposit.
@@ -218,6 +219,6 @@ Ethics statement
-Methods in the manuscript, at manuscript_combined.txt:136 under the heading
-at :134, and the same text was entered verbatim into the Editorial Manager
-ethics field at submission. It is reproduced below on a single unwrapped
-line, deliberately: that makes it byte-comparable against the manuscript
-line it came from, which is the only way this file can be shown to still
-agree with the submitted text. Do not re-wrap it.)
+methods in the manuscript, under the heading "Ethics statement", and the
+same text was entered verbatim into the Editorial Manager ethics field at
+submission. It is reproduced below on a single unwrapped line, deliberately:
+that makes it byte-comparable against the manuscript line it came from,
+which is the only way this file can be shown to still agree with the
+submitted text. Do not re-wrap it.)
```

Files of `fields/` that differ from the third build: `src/da_entries_from_brief_pass4.md` (new), `declarations.diff` (changed), `declarations_report.txt` (changed), `declarations_revised.txt` (changed), `src/build_declarations.py` (changed).

## 5. The review copies

| file of `review/` | what was rebuilt |
|---|---|
| `CellWarp_PLOSONE_manuscript_revised.docx` (md5 `fdee8e48a60e19e6926f16fcc28e945a`) | by the builder copy from the new text (md5 of the source `aec8a09d26e9f98558e26e369ddaf5ea`); paragraphs, all and without the level 1 headings: 167 / 159; references 38; the text read back from the file is character-identical to the source: True (121,505 characters, 18,232 words) |
| `CellWarp_PLOSONE_manuscript_markup.docx` (md5 `b028777d5a5bc4f8ffa80271556378ce`) | by `src/build_markup_docx.py`, unchanged, against the submitted text; 202 paragraphs |
| `line_map.csv` | by `src/build_line_map.py`, unchanged; 114 rows where the third build had 115: 107 for the entries of the two input files (third build 104) and 7 for the instructions outside the entries (third build 11) |
| `table1_widths_check.txt` | by `src/check_table_widths.py`, unchanged, on both DOCX files: no cell has to break inside a word in either; the tightest piece takes 0.82 of its room in `CellWarp_PLOSONE_manuscript_revised.docx` and 0.75 of its room in `CellWarp_PLOSONE_manuscript_markup.docx`; the file is byte-identical to the third build: True |
| `CellWarp_PLOSONE_review_revised.pdf`, `review_pdf_check.txt` | section 7 |

**Words added to `NOT_A_GENUS`: 1, "Additional"** (under change 9 of the header of the builder copy; nothing else of the builder changes, and no word was taken out). The check of binomial names stopped the builder once, on the pair "Additional columns" in line 367 of the text, the legend of S6 Table, as the adviser's run did; no other word tripped it, and with the word added the builder ended with status 0.

Files of `review/` that differ from the third build: `CellWarp_PLOSONE_manuscript_markup.docx`, `CellWarp_PLOSONE_manuscript_revised.docx`, `CellWarp_PLOSONE_review_revised.pdf`, `build_manuscript_docx_review.report.txt`, `line_map.csv`, `review_pdf_check.txt`, `src/build_manuscript_docx_review.diff`, `src/build_manuscript_docx_review.py`.

## 6. Part 5: S2 Fig, panel E

In the copy `figures/src/negative_control_figure.py` the last lines of the note of panel E became one line that points to S1 Text; the change is item 5 of the list in the header of the script, and nothing else of the call changed. The canonical script and the panel files under `figures/supplementary/` were not touched. Before the edit, a control build with the unedited script gave every file of the third build byte for byte (the command log holds that build and the comparison of its md5 list with that of the files before it; the two lists were compared here again: 50 files, the same sums). S2 Fig was then rebuilt by the command of entry 54 of `COMMANDS_brief9_pass2.log`, and `figures/src/check_figures.py` run as brief 9 ran it. The record is `analysis/redteam/revision/brief10a_pass4_s2fig_check.txt`, written by `brief10a_pass4_s2fig_check.py` (new); its last line: "RESULT: every expected thing holds; nothing else of figures/ changed". From it:

```text
1, 2. FILES. files of figures/ in the third build 50, now 50, the same names: True
   files that differ from the third build: 5
      out/S2_Fig.pdf                     md5 720a869cb112cc385041d294693202f1 -> 4eb7cad603f5d2179871045624870180; 82425 -> 82295 bytes
      out/S2_Fig.png                     md5 64edd26be8a5fe3d9d1695d03d614a65 -> 6b8cb20de45c0dcc12168382e42ecc55; 260759 -> 257482 bytes
      out/check_report.json              md5 e1e1ec73418a3b7bfda6ba29adbf92f8 -> 616a400cb19d97ae1c9b4955ac681ad5; 23352 -> 23352 bytes
      out/text_audit.json                md5 a44bdcdd6966d2b323bbab1ae34b481e -> 8fd7df215b15f749571b2054696d3d53; 164573 -> 164543 bytes
      src/negative_control_figure.py     md5 95c27f345fc35049b3e700d6a327bdc1 -> 006bdfd15111e5eb3a70b152bdc312f8; 6316 -> 6945 bytes
   the files of S2 Fig in out/ (the formats the build writes for a supporting figure): out/S2_Fig.pdf, out/S2_Fig.png; each differs: True
   files of out/ that belong to another figure of the paper: 23 (Fig1, Fig2, Fig3, Fig4, Fig5, S1_Fig, S3_Fig, S4_Fig, S5_Fig); byte-identical to the third build: 23
   sheets of the build checks: 6 (compare_Fig1.png, compare_Fig2.png, compare_Fig3.png, compare_Fig4.png, compare_Fig5.png, contact_sheet.png); byte-identical: 6. None shows S2 Fig: each compares or lists main figures.
   other files of out/: build_reports.json; byte-identical: 1 of 1
   figure_values.json byte-identical: True; scripts of src/: 15, of which 1 differ (src/negative_control_figure.py)
3. TEXT AUDIT. places where out/text_audit.json differs from the third build: 1
   text objects of S2 Fig: third build 250, now 250 (the brief: 250)
   lines of the note: third build 4, now 3; lines kept, in the same order: 2 (True); lines lost: ['(see Methods,', ' Expanded negative controls)']; lines new: ['(see S1 Text)']
4. CHECK REPORT. all_pass: True; failures: []; places where out/check_report.json differs from the third build: 3
   format requirements of S2 Fig: 4, the same as in the third build: True; all met: True; S2 Fig passes: True (third build: True)
5. VALUES. entries of figure_values.json: third build 326, now 326; for panel E of S2 Fig: 6 and 6; the same: True
6. TEXT LAYER of out/S2_Fig.pdf. pages: 1 (third build 1); page 533.2 x 1194.1 pt (third build 533.2 x 1194.1); words 345 (third build 347)
   line of the note now 'Within-species: 17/24 pairs (71%)': stands 1 times in the text layer
   line of the note now 'more coherent than cross-species': stands 1 times in the text layer
   line of the note now '(see S1 Text)': stands 1 times in the text layer
   line the note lost '(see Methods,': stands 0 times in the text layer now (third build: 1)
   line the note lost ' Expanded negative controls)': stands 0 times in the text layer now (third build: 1)
   the lines of the note stand in the text layer in their order, the last of them '(see S1 Text)': True
```

**What the rendered panel shows.** The two pages were rendered at 200 dpi and the panel was looked at. The note is the pale yellow box in the upper right corner of panel E, now with three lines of text, the last of them the pointer to S1 Text. It lies inside the axes and clear of the frame; no violin and no point reaches it. The record, on the vector paths of the PDF: "now: filled shapes (a violin, a point, the star) that meet the box: 0; solid lines (an axis) that meet it: 0; dashed lines that meet it: 1"; "the paths that meet the box now are those that met it in the third build, at the same places: True"; "the box now against the box of the third build: same left, right and top edge: True; its bottom edge is 8.7 pt higher". On the pixels: "rows of pixels with a pixel that differs: 53 of 3318; every pixel that differs lies in x 346.0 to 472.0, y 494.3 to 513.4 pt"; "that rectangle lies inside the box of the note as the third build drew it (x 346.3 to 471.7, y 474.9 to 513.0 pt), to within one pixel (0.36 pt): True".

**One reading is put to the adviser.** The one path that meets the box of the note is the grey dashed reference line at ratio 1.0 ("a dashed line: x 74.2 to 477.4, y 488.4 to 488.4 pt; stroke (0.5, 0.5, 0.5), dashed [ 2.96 1.28 ] 0; fill None"), which passes behind the box and shows faintly through it. It is not new: it met the box at the same place in the third build, and it does so in the panel file of the canonical script. Step 4 of Part 5 names a violin, a point and the frame, and the note touches none of them; stop point 7 says "the note touches another element of the panel". The engineer read step 4 as the list that the stop point means, did not treat the reference line as a stop, and kept the new figure files, because the stop's remedy (keep the figure files of the third build) would not take the line from behind the note. If the adviser reads it as stop point 7, the four files of `figures/out/` and the script can be restored from `7f52190` and the review PDF rebuilt; nothing else depends on them. The place is also reported under point 7 of `TO_CONFIRM_brief10a_pass4.md`.

## 7. Part 6: the review PDF

- `review/CellWarp_PLOSONE_review_revised.pdf`: **38 pages, 657,021 bytes** (md5 `d46cde7111b1bd5b23f084bf7d4d6283`), where the third build had 40 pages and 667,102 bytes; built by `review/src/build_review_pdf_review.py`, unchanged, with `.venv/bin/python` and `pdfunite`; nothing was installed and no window application was started.
- The check (`review/review_pdf_check.txt`, written by `review/src/check_review_pdf.py`, unchanged) ends "PASSED: the five main figures are each on a page, and the text is read back in full." It gives text pages: 28 (pages 1 to 28); Table 1 (lines 102 to 106 of the text file): on page 8 of the PDF, between rules that give 5 rows and 6 columns; and the ten figures on pages 29 Fig1; 30 Fig2; 31 Fig3; 32 Fig4; 33 Fig5; 34 S1 Fig; 35 S2 Fig; 36 S3 Fig; 37 S4 Fig; 38 S5 Fig.

## 8. Word counts

Strings between blanks, as a word processor counts; the rule lines around the section banners are not counted (the counting of the earlier passes).

| | third build | this build | difference |
|---|---|---|---|
| abstract | 300 | 300 | +0 |
| main text (Introduction, Results, Discussion, Materials and methods: headings, legends and Table 1 included) | 15,194 | 14,140 | -1054 |
| of it, Results | 6,650 | 5,705 | -945 |
| the whole manuscript file | 20,540 | 18,464 | -2076 |
| S1 Text | 9,057 | 9,275 | +218 |
| S2 Text | 990 | 990 | +0 |

Each file split on blanks with nothing left out, as the adviser counted: the whole manuscript file 20,558 words in the third build and 18,482 now, 2,076 fewer; S1 Text 9,057 and 9,275, 218 more; S2 Text 990 and 990. Results has 945 fewer words. **The brief gives 2,076 fewer in the whole manuscript file, 945 of them in Results, and 218 more in S1 Text: the counts found here are the same.**

## 9. Part 7: the points to confirm, and the checklist of stale values

`TO_CONFIRM_brief10a_pass4.md` (written by `brief10a_pass4_to_confirm.py`; the points in the words of the brief, cut into `brief10a_pass4_points_from_brief.md`). **Of the 6 points with a verdict: 6 hold, 0 do not hold, 0 cannot be told.** In rows: 49 with a verdict, 49 hold, 0 do not hold, 0 cannot be told.

| | rows | holds | does not hold | cannot tell | the point |
|---|---|---|---|---|---|
| point 1 | 2 | 2 | 0 | 0 | **holds** |
| point 2 | 9 | 9 | 0 | 0 | **holds** |
| point 3 | 3 | 3 | 0 | 0 | **holds** |
| point 4 | 2 | 2 | 0 | 0 | **holds** |
| point 5 | 8 | 8 | 0 | 0 | **holds** |
| point 6 | 25 | 25 | 0 | 0 | **holds** |

The points and rows that do not hold or cannot be told: none.

Reported beside the verdicts, and not changed: the scripts that read other aggregate files (point 1); the second comparison of the strongest gene (point 4); the decimals of S8 Table (point 6); and the 2 places of point 7. Each is reported there with the file that shows it, and nothing was changed for it.

Point 7, places seen while building that read wrong and are not in an input file, reported and not fixed (2):

- The header of the script that builds Fig 5, item 7 of its list of changes: "The check of the ceiling against the cell-split aggregates is kept and, as in the source, is skipped when those are absent." Where: `docs/submission/plosone/revision/figures/src/make_figure7.py`.
- Panel E of S2 Fig: the note that Part 5 shortened, and the dashed reference line at ratio 1.0. Where: `docs/submission/plosone/revision/figures/out/S2_Fig.pdf`, page 1.

The checklist of stale values, run once more over the texts and tables of this build (`stale_checklist_brief10a_pass4.csv`): **75 gone, 1 still present, 14 not in a file of this build** (of 90 lines), beside 75, 1 and 14 in the third build and in the brief. No count differs, and the verdict of every line is that of the third build; 3 lines differ from the third record in another cell (C257, C258, C276), as `TO_CONFIRM_brief10a_pass4.md` shows.

## 10. Part 8: RV27, exact p-values for the six-type pairs of the tissue-pair control

**The plan first.** The block RV27 of the brief was appended to `PLAN.md` word for word (the 37 lines between the fences of the brief, compared here again), under the line "2026-12-10. Brief 10A, fourth pass, Part 8. Reading rules written by the adviser before any exact p-value of these pairs was computed.", and committed alone as `1575f42` (`Revision plan: RV27 reading rules`), after the commit of Part 7 (`5005ac3`) and before the script existed: the tree of that commit holds no file of RV27.

**The inputs and the loader (step 2).** The two files of the cells of the primary analysis as Gate 1 rebuilt them. Both already hold the form the input of the control had, so nothing was normalized. They were read by two tracked loaders of this revision: obs by `rv14_layer2_primary_sensitivity.read_obs`; X by `brief5_common.backed_rows`. The matrix was inspected by `brief5_common.h5ad_matrix_check`.

| | human | mouse |
|---|---|---|
| file | `data/redteam_gate1/ts_primary_cells.h5ad` | `data/redteam_gate1/tms/tms_primary_cells.h5ad` |
| bytes; sha256 | 1,456,907,736; `34fb20954e61aa2ea6c7c4a5516ad4e22ee9bc7d67ff4dbd9cfe0937eaaf0606` | 926,416,098; `8ed7e4867cd852758cdfa8616115b6a7c04392c9019ff831faad6941b900a33c` |
| X | csr_matrix, float32, 62,708 x 16,959, 181,374,973 stored values | csr_matrix, float32, 59,745 x 16,959, 115,188,340 stored values |
| counts or normalized values | normalized, not counts: share of whole numbers among the stored values 1.7e-08, largest value 9.080 | normalized, not counts: share of whole numbers among the stored values 2.6e-08, largest value 8.835 |
| sum of expm1 over a row, all rows | 9999.9964 to 10000.0034 | 9999.9971 to 10000.0027 |
| other matrices | layers none; raw: False; uns: log1p | layers none; raw: False; uns: log1p |
| genes | 16,959 (first: ENSG00000000003); the columns of `output/phase2/scaled_35types/centroids_human_35.csv`, in their order: True | 16,959 (first: ENSG00000000003); the columns of `output/phase2/scaled_35types/centroids_mouse_35.csv`, in their order: True |
| columns of obs | `assay`, `cell_type`, `cell_type_ontology_term_id`, `dataset_id`, `disease`, `donor_id`, `is_primary_data`, `sex`, `soma_joinid`, `tissue`, `tissue_general` | `assay`, `cell_type`, `cell_type_ontology_term_id`, `dataset_id`, `disease`, `donor_id`, `is_primary_data`, `sex`, `soma_joinid`, `tissue`, `tissue_general` |
| cells | 62,708 (the RV4 record: 62,708) | 59,745 (the RV4 record: 59,745) |
| types; cells of a type | 35, those of the tracked centroids: True; 571 to 2,000 cells | 35, those of the tracked centroids: True; 516 to 2,000 cells |
| tissues (`tissue_general`); of them with a type of at least 50 cells | 30; 27 | 17; 16 |
| means of the 35 types against the tracked centroids | largest absolute difference 2.4e-07 | largest absolute difference 2.4e-07 |
| has the form of the input of the control | True (8 checks of 8) | True (8 checks of 8) |

The brief names 62,708 human and 59,745 mouse cells, 16,959 shared orthologs, 35 types and at most 2,000 cells per type, with `tissue_general` and `cell_type`: **the two files are that: True.**

**The gate (step 4), as the plan block fixes it.** The rule of the control, run on these cells by its own functions (`compute_tissue_centroids`, `enumerate_tissue_pairs`, `_pca_and_procrustes`, `_procrustes_distance_silent`; its `main` was not run), returns 24 pairs, and `analysis/expanded_negative_controls/within_species_pairs.csv` stores 24: the same pairs, none more and none fewer, in the same order. Every pair has the stored number of types and of components. The largest relative difference of a recomputed distance from the stored one is 1.63e-06 (allowed 1e-05), and of a recomputed ratio, with the stored seed of each pair, 1.78e-06 (allowed 0.0001). **The gate passes for 24 of 24 pairs.**

| pair | types, stored / recomputed | components, stored / recomputed | distance, stored | distance, recomputed | relative difference | ratio, stored | ratio, recomputed | relative difference | gate |
|---|---|---|---|---|---|---|---|---|---|
| human: adipose tissue / bladder organ | 6 / 6 | 6 / 6 | 16.612219 | 16.612201 | 1.09e-06 | 0.475851 | 0.475851 | 1.36e-06 | passes |
| human: adipose tissue / blood | 8 / 8 | 9 / 9 | 15.070680 | 15.070686 | 3.98e-07 | 0.377586 | 0.377586 | 1.02e-06 | passes |
| human: adipose tissue / endocrine gland | 6 / 6 | 7 / 7 | 10.377330 | 10.377328 | 2.41e-07 | 0.352429 | 0.352429 | 4.00e-07 | passes |
| human: adipose tissue / exocrine gland | 6 / 6 | 7 / 7 | 11.114436 | 11.114441 | 4.32e-07 | 0.423192 | 0.423192 | 7.45e-07 | passes |
| human: adipose tissue / lymph node | 8 / 8 | 8 / 8 | 17.077873 | 17.077845 | 1.63e-06 | 0.488372 | 0.488372 | 1.32e-06 | passes |
| human: adipose tissue / spleen | 11 / 11 | 12 / 12 | 20.666946 | 20.666947 | 6.87e-08 | 0.426237 | 0.426237 | 1.85e-07 | passes |
| human: blood / bone marrow | 9 / 9 | 9 / 9 | 24.037216 | 24.037210 | 2.42e-07 | 0.516200 | 0.516200 | 1.27e-07 | passes |
| human: blood / endocrine gland | 6 / 6 | 7 / 7 | 17.060447 | 17.060431 | 9.59e-07 | 0.710225 | 0.710225 | 2.22e-07 | passes |
| human: blood / liver | 6 / 6 | 6 / 6 | 7.305926 | 7.305929 | 3.82e-07 | 0.206291 | 0.206291 | 2.87e-07 | passes |
| human: blood / lung | 6 / 6 | 6 / 6 | 13.696599 | 13.696605 | 4.70e-07 | 0.378489 | 0.378489 | 3.56e-07 | passes |
| human: blood / lymph node | 10 / 10 | 9 / 9 | 25.964646 | 25.964651 | 1.87e-07 | 0.538156 | 0.538156 | 3.77e-07 | passes |
| human: blood / spleen | 12 / 12 | 10 / 10 | 15.542770 | 15.542757 | 8.38e-07 | 0.268630 | 0.268630 | 3.61e-07 | passes |
| human: bone marrow / liver | 6 / 6 | 8 / 8 | 12.756193 | 12.756185 | 6.06e-07 | 0.461903 | 0.461903 | 1.80e-07 | passes |
| human: bone marrow / lymph node | 7 / 7 | 9 / 9 | 13.698221 | 13.698226 | 3.67e-07 | 0.452135 | 0.452135 | 1.01e-06 | passes |
| human: bone marrow / spleen | 8 / 8 | 8 / 8 | 20.122305 | 20.122287 | 9.19e-07 | 0.519909 | 0.519908 | 9.23e-07 | passes |
| human: endocrine gland / spleen | 6 / 6 | 6 / 6 | 17.458808 | 17.458829 | 1.25e-06 | 0.525741 | 0.525742 | 1.15e-06 | passes |
| human: exocrine gland / spleen | 6 / 6 | 8 / 8 | 16.316451 | 16.316455 | 2.46e-07 | 0.797291 | 0.797291 | 7.68e-07 | passes |
| human: liver / lymph node | 8 / 8 | 9 / 9 | 22.770199 | 22.770209 | 4.22e-07 | 0.651176 | 0.651176 | 5.78e-07 | passes |
| human: liver / spleen | 8 / 8 | 8 / 8 | 10.467572 | 10.467568 | 4.24e-07 | 0.274402 | 0.274402 | 8.27e-07 | passes |
| human: lung / lymph node | 7 / 7 | 7 / 7 | 11.190846 | 11.190851 | 4.87e-07 | 0.307818 | 0.307818 | 4.84e-07 | passes |
| human: lung / spleen | 7 / 7 | 7 / 7 | 9.600216 | 9.600209 | 7.08e-07 | 0.265401 | 0.265401 | 1.78e-06 | passes |
| human: lymph node / spleen | 12 / 12 | 10 / 10 | 21.501214 | 21.501213 | 1.35e-08 | 0.428394 | 0.428394 | 9.53e-08 | passes |
| mouse: adipose tissue / spleen | 6 / 6 | 6 / 6 | 15.303009 | 15.302996 | 8.43e-07 | 0.693213 | 0.693212 | 9.11e-07 | passes |
| mouse: lung / spleen | 6 / 6 | 5 / 5 | 15.785920 | 15.785905 | 9.97e-07 | 0.638823 | 0.638823 | 3.42e-07 | passes |

The names of the shared types of each pair, which no file held, are stored in `rv27_tissue_pair_exact_p.json` (`pairs[*].shared_types`; 24 pairs, 6 to 12 names each).

**The test (step 5), as the plan block fixes it**, for the 11 pairs with six types: the distance for all 720 orderings of the rows of the second matrix, after the PCA of the pair; m is 1, for the identity, plus the number of the other 719 orderings at or below the observed distance times (1 + 1e-9); the exact p-value is m/720.

| pair | shared types | m | exact p | smallest distance among the other 719, as a multiple of the observed | stored p | stored count of draws at or below the observed | passes under rule (a) |
|---|---|---|---|---|---|---|---|
| human: adipose tissue / bladder organ | CD8-positive, alpha-beta T cell; T cell; fibroblast; macrophage; monocyte; smooth muscle cell | 7 | 7/720 = 0.00972 | 0.9556 | 0.009299 | 92 of 10,000 | yes |
| human: adipose tissue / endocrine gland | B cell; CD4-positive, alpha-beta T cell; CD8-positive, alpha-beta T cell; hematopoietic precursor cell; natural killer cell; smooth muscle cell | 2 | 2/720 = 0.00278 | 0.9020 | 0.002000 | 19 of 10,000 | yes |
| human: adipose tissue / exocrine gland | B cell; CD8-positive, alpha-beta T cell; T cell; endothelial cell; fibroblast; macrophage | 3 | 3/720 = 0.00417 | 0.8419 | 0.002300 | 22 of 10,000 | yes |
| human: blood / endocrine gland | B cell; CD4-positive, alpha-beta T cell; CD8-positive, alpha-beta T cell; hematopoietic precursor cell; natural killer cell; plasma cell | 30 | 30/720 = 0.04167 | 0.7925 | 0.041096 | 410 of 10,000 | no |
| human: blood / liver | intermediate monocyte; mature NK T cell; monocyte; natural killer cell; non-classical monocyte; plasma cell | 3 | 3/720 = 0.00417 | 0.9344 | 0.004700 | 46 of 10,000 | yes |
| human: blood / lung | CD8-positive, alpha-beta T cell; classical monocyte; intermediate monocyte; mature NK T cell; natural killer cell; non-classical monocyte | 58 | 58/720 = 0.08056 | 0.6528 | 0.073693 | 736 of 10,000 | no |
| human: bone marrow / liver | intermediate monocyte; monocyte; myeloid dendritic cell; natural killer cell; non-classical monocyte; plasma cell | 9 | 9/720 = 0.01250 | 0.7119 | 0.011399 | 113 of 10,000 | no |
| human: endocrine gland / spleen | B cell; CD4-positive, alpha-beta T cell; CD8-positive, alpha-beta T cell; hematopoietic precursor cell; natural killer cell; plasma cell | 1 | 1/720 = 0.00139 | 1.0119 | 0.000100 | 0 of 10,000 | yes |
| human: exocrine gland / spleen | B cell; CD8-positive, alpha-beta T cell; T cell; endothelial cell; macrophage; plasma cell | 116 | 116/720 = 0.16111 | 0.6465 | 0.163184 | 1631 of 10,000 | no |
| mouse: adipose tissue / spleen | B cell; CD4-positive, alpha-beta T cell; CD8-positive, alpha-beta T cell; T cell; macrophage; natural killer cell | 1 | 1/720 = 0.00139 | 1.0174 | 0.001300 | 12 of 10,000 | yes |
| mouse: lung / spleen | B cell; CD4-positive, alpha-beta T cell; CD8-positive, alpha-beta T cell; mature NK T cell; natural killer cell; plasma cell | 7 | 7/720 = 0.00972 | 0.8700 | 0.009299 | 92 of 10,000 | yes |

- The exact p-values run from 1/720 = 0.00139 (2 pairs, where no other ordering is at or below the observed distance) to 116/720 = 0.1611. No ordering lies within 1e-9 of the observed distance in any pair (0 pairs with one).
- Rounding. The matrices after the PCA are float32, because the centroids are means of float32 values, so the distance of one ordering differs with the layout of the arrays in memory: by at most 4.0e-08 of itself in these pairs. That is more than the 1e-9 of the plan and far less than the gap between the observed distance and the nearest other ordering, which is at least 3.7e-04 of the observed distance. m was computed three times (as the plan says; with the distance that the control's own call returned as the observed one; with every matrix laid out afresh), and the three agree in every pair: True.
- The stored counts, read on the 720 distances. The 10,000 draws of the stored seed of a pair are orderings among the 720, so the stored count can be counted again exactly. In all 11 pairs it is the number of other draws at or below the observed distance, with the draws of the identity (7 pairs) or without them (4 pairs): by the rounding above, a draw of the identity came out at the observed distance or just above it. Over all 24 pairs the count of this run equals the stored count in 16, differs from it by exactly the draws of the identity in 8, and differs otherwise in 0. None of this is part of the gate.
- The 2 pairs with a stored p below 1/720, which an exact test cannot give: human: endocrine gland / spleen, stored p 0.000100, a stored count of 0: 0 other draws at or below the observed distance, and its 20 draws of the identity not counted; mouse: adipose tissue / spleen, stored p 0.001300, a stored count of 12: 0 other draws at or below the observed distance, and its 12 draws of the identity counted. In both, the identity is the only ordering at or below the observed distance (m = 1, exact p = 1/720). With no other ordering at or below it, a stored p falls below 1/720 when the draws of the identity are not counted, or when the identity is drawn fewer times than the 13.9 that 10,000 draws among 720 orderings give on average.

**The count under rule (a) (step 6).** A six-type pair passes when its exact p-value is below 0.01, that is when m is 7 or less: 7 of the 11 pass (m = 7, 2, 3, 3, 1, 1, 7) and 4 do not (m = 30, 58, 9, 116). The 13 pairs with more than six types keep their stored p-value, and 13 of them have it below 0.01. **20 of 24 pairs pass. The brief asks whether it is 20: it is.** The stored p-values put 20 pairs below 0.01, and the pairs are the same ones: True.

**What Part 8 changed: nothing of Parts 1 to 7.** The script `rv27_tissue_pair_exact_p.py` wrote one file, `rv27_tissue_pair_exact_p.json`. No text, table or figure was changed for the result: the texts take it in the next issue. Under rules (b), (c) and (d) of the plan, entry T18 stays a pass rate outside the inferential family, the stored ratios, their mean and the count of pairs at or below the cross-species value are not replaced, and no stored result file of the control is changed: `analysis/expanded_negative_controls/within_species_pairs.csv` and the control script have the sha256 that the record took before the run, and no file under `analysis/expanded_negative_controls/`, `analysis/within_species_matched/` or `figures/` differs from the last commit. The run took 18 seconds (python 3.12.13, numpy 2.4.3, scipy 1.17.1, scikit-learn 1.8.0, pandas 2.3.3, anndata 0.12.10, h5py 3.16.0).

## 11. The two checks, before the first change and after the last

| | before | after | the brief expects |
|---|---|---|---|
| `.venv/bin/python -m pytest` | 195 passed in 2.38s | 195 passed in 2.61s | 195 passed |
| `.venv/bin/python reproduce/validate.py` | 232/232 passed; 0 failed; 0 errors | 232/232 passed; 0 failed; 0 errors | 232 of 232 |

Every run that is reported gives what the brief expects: True.

'After' was run after the last change to every file of this pass but two: this file, which reports the run, and the command log, which is closed after it. The two checks are run once more on the tip after the closing commit; that result is in the message sent back.

## 12. Where the author opens the two DOCX files and the PDF

- The revised paper as a DOCX, with line numbers: `docs/submission/plosone/revision/review/CellWarp_PLOSONE_manuscript_revised.docx`.
- The changes at a glance: `docs/submission/plosone/revision/review/CellWarp_PLOSONE_manuscript_markup.docx` (a reading aid, not the file for upload).
- The PDF to read, with the figures: `docs/submission/plosone/revision/review/CellWarp_PLOSONE_review_revised.pdf` (38 pages; 29 Fig1; 30 Fig2; 31 Fig3; 32 Fig4; 33 Fig5; 34 S1 Fig; 35 S2 Fig; 36 S3 Fig; 37 S4 Fig; 38 S5 Fig).
- Where an entry of the two input files now stands: `docs/submission/plosone/revision/review/line_map.csv`.
- All three are in `~/cellwarpnext/cellwarp`, and copies are in the zip sent back, under the same path.

## 13. Scripts changed in this pass, and why

| script under `docs/submission/plosone/revision/` | change | why |
|---|---|---|
| `text/src/compare_texts_with_third_build.py` | new | Part 1, steps 2 and 4: the comparison with the third build, and stop point 3 |
| `tables/src/apply_s13_public_changes.py` | `CLOSED_NAME` takes two more columns, `Source file` and `Source field` | Part 2, step 1 |
| `tables/src/compare_with_third_build.py` | new | Part 2, steps 2 and 4: the cell-by-cell comparison of S13 Table and the md5 of the other files |
| `fields/src/build_declarations.py` | reads a third table, whose rows change quoted words inside a named passage | Part 3 |
| `review/src/build_manuscript_docx_review.py` | one word added to `NOT_A_GENUS` | Part 4, step 1 |
| `figures/src/negative_control_figure.py` | the last lines of the note of panel E | Part 5, step 1 |
| the other 38 scripts of the five `src/` folders | none | |

New scripts of the pass in `analysis/redteam/revision/`: `brief10a_pass4_results.py`, `brief10a_pass4_s2fig_check.py`, `brief10a_pass4_stale_checklist.py`, `brief10a_pass4_to_confirm.py`, `rv27_tissue_pair_exact_p.py`. The notes say what each does.

## 14. Commits of this pass on `plosone-revision`

- `f9a6a74` Revision plan: brief 10A, amendment 3
- `40f3299` Revision brief 10A, fourth pass, step 0: the fourth issue of the two input files and of the changes of S13 public wording, as received
- `5e55c3a` Revision brief 10A, fourth pass, Part 1: the three texts rebuilt from the fourth issue of the input files
- `9dad03d` Revision brief 10A, fourth pass, Part 2: S13 Table rebuilt from the fourth issue of the changes file
- `765793e` Revision brief 10A, fourth pass, Part 3: two passages of the declarations file
- `21de40c` Revision brief 10A, fourth pass, Part 4: the review copies rebuilt from the new text
- `b65cccd` Revision brief 10A, fourth pass, Part 5: the pointer in panel E of S2 Fig
- `437d22f` Revision brief 10A, fourth pass, Part 6: the review PDF of the revised paper rebuilt
- `5005ac3` Revision brief 10A, fourth pass, Part 7: the points to confirm
- `1575f42` Revision plan: RV27 reading rules
- `4ebbb06` Brief 10A, fourth pass, Part 8: RV27
- the commits that follow the last of this list, the closing commit among them, are named in the message sent back.

