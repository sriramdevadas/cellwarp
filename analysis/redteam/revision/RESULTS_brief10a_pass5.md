# RESULTS_brief10a_pass5.md

Paper PONE-D-26-42571, major revision. Engineer brief 10A, fifth pass: the source of the basal-ganglia atlas, the exact p-values, and the corrections of 13 December. 2026-12-13. Assembled by `analysis/redteam/revision/brief10a_pass5_results.py` from the records of the build; the numbers are read, not typed, and what the brief expects is read from the brief (sha256 `4ae5a04f0345c8c0cb56e948ffa1278f2d59146117547ffffcfa9c96f6a85820`). The fourth build is the state of commit `c13e86f`, the tip on which the pass started.

Nothing became canonical. No submitted or deposited file, pin, check or canonical builder was changed, no package was installed, no window application was started, nothing was sent over the network, no analysis was run, and no number of the closed inventory changed. **One stop point of the brief was reached, stop point 7 (Part 4), and it was followed**: the header of the copy of the Fig 5 build script is as the fourth build has it, and a question on the reading of the stop point is put to the adviser in section 5. **No other stop point was reached.** Two rows of the points to confirm do not hold (section 10); each is reported and nothing was changed for it. When this file was assembled, 48 tracked files differed from the start of the pass: none outside `analysis/redteam/revision/` and `docs/submission/plosone/revision/`, and under `figures/` only the 5 that Part 5 names (`out/S1_Fig.pdf`, `out/S1_Fig.png`, `out/check_report.json`, `out/text_audit.json`, `src/polish_figS7.py`).

## 1. The three texts: entries applied, and the lines that differ from the fourth build

| file of the build | entries | applied | failed | strings | lines | md5 | byte-identical to the fourth build |
|---|---|---|---|---|---|---|---|
| `text/manuscript_combined.txt`, main text | 54 (4 line, 1 titlepage, 23 whole, 19 fragments, 6 after, 1 unchanged) | 54 | 0 | 39 | 409 | `7c7e5b4e91e95b582e9859c642e62216` | no |
| the same file, supporting captions | 17 (13 rewrite, 1 none, 2 changes, 1 new_captions) | 17 | 0 | 4 | | | |
| `text/S1_Text.txt` | 37 (19 rewrite, 9 changes, 9 new_section) | 37 | 0 | 11 | 148 | `4b9bb5dc2df279e01ba32a94949afd0d` | no |
| `text/S2_Text.txt` | 2 (2 changes) | 2 | 0 | 3 | 17 | `9d5da1fe9b2ac8e74d5548990ac3ae83` | yes |

- **No string failed.** `apply_main_text.py`: 71 entries, 71 passed, 0 failed; main file: 54 entries = 23 whole paragraphs, 4 lines, 19 with fragments (39 OLD strings, 3 of them deleted), 6 inserts, 1 title page, 1 named as unchanged; captions part of the supporting file: 17 entries = 13 rewritten, 2 with quoted changes (4 strings in all), 1 with no change, 1 with the new captions. `apply_supporting_text.py`: S1_Text.txt: 37 entries, 37 passed, 0 failed (19 rewrite; 9 changes; 9 new_section); S2_Text.txt: 2 entries, 2 passed, 0 failed (2 changes). None of the three scripts was changed (each is byte-identical to the fourth build). The numbers of entries are those that the brief expects (71 for the manuscript, 54 of the main file and 17 captions; S1 Text 37; S2 Text 2).
- The rule on the phrase in supporting captions applies in 1 place, where it applied in 1. References: 36 in the submitted list; [29, 30] removed; 4 added; 38 in the revised list; 36 citation brackets rewritten.
- **The md5 of the new `manuscript_combined.txt` is `7c7e5b4e91e95b582e9859c642e62216` and that of the new `S1_Text.txt` is `4b9bb5dc2df279e01ba32a94949afd0d`: each is the md5 that the brief gives for the text the adviser expects.** `S2_Text.txt` is byte-identical to the fourth build (md5 `9d5da1fe9b2ac8e74d5548990ac3ae83`, the md5 that the brief gives).
- Against the fourth build (`text/fourth_build_comparison.txt`, written by `text/src/compare_texts_with_fourth_build.py`, which is new: 13 checks, 0 failed): `manuscript_combined.txt` differs in 21 of its 409 lines and `S1_Text.txt` in 9 of its 148, **the lines that the brief names and no other**; each of these lines stands in the revised lines of exactly one entry of the apply records, and the entries with such a line are those that the two input files list as changed since the fourth issue. No line was added or taken out: each file has the number of lines of the fourth build. Worked out here again from the two builds:

| file | line | words in the fourth build | words now | words gone | words new | the entry that gives the line (its kind; its line in the input file) |
|---|---|---|---|---|---|---|
| `manuscript_combined.txt` | 52 | 169 | 169 | 2 | 2 | M08 (fragments; line 91 of `MAIN_TEXT_PROPOSED.md`): M52 (review PDF lines 94-107): replace two fragments (Fig 1 legend) |
| `manuscript_combined.txt` | 68 | 362 | 362 | 2 | 2 | M12 (fragments; line 159 of `MAIN_TEXT_PROPOSED.md`): M66 (review PDF lines 169-198): replace two fragments (Fig 2 legend) |
| `manuscript_combined.txt` | 70 | 244 | 244 | 1 | 1 | M13 (after; line 185 of `MAIN_TEXT_PROPOSED.md`): After M66: insert a new paragraph (Results 2, paragraph 2: sensitivity to technical factors) |
| `manuscript_combined.txt` | 72 | 255 | 268 | 2 | 15 | M14 (whole; line 193 of `MAIN_TEXT_PROPOSED.md`): M68 (review PDF lines 199-217): replace the whole paragraph |
| `manuscript_combined.txt` | 76 | 64 | 65 | 4 | 5 | M16 (fragments; line 207 of `MAIN_TEXT_PROPOSED.md`): M72 (review PDF lines 233-237): replace one fragment |
| `manuscript_combined.txt` | 95 | 326 | 328 | 0 | 2 | M22 (whole; line 265 of `MAIN_TEXT_PROPOSED.md`): M91 (review PDF lines 298-313): replace the whole paragraph |
| `manuscript_combined.txt` | 114 | 404 | 404 | 1 | 1 | M27 (whole; line 316 of `MAIN_TEXT_PROPOSED.md`): M96 (review PDF lines 331-357): replace the whole paragraph |
| `manuscript_combined.txt` | 116 | 133 | 138 | 4 | 9 | M28 (whole; line 323 of `MAIN_TEXT_PROPOSED.md`): M98 (review PDF lines 358-371): replace the whole paragraph |
| `manuscript_combined.txt` | 126 | 207 | 229 | 0 | 22 | M31 (fragments; line 349 of `MAIN_TEXT_PROPOSED.md`): M108 (review PDF lines 413-430): replace two fragments (Fig 5 legend) |
| `manuscript_combined.txt` | 140 | 423 | 422 | 4 | 3 | M34 (whole; line 392 of `MAIN_TEXT_PROPOSED.md`): M120 (review PDF lines 451-465): replace the whole paragraph |
| `manuscript_combined.txt` | 162 | 291 | 291 | 2 | 2 | M37 (fragments; line 419 of `MAIN_TEXT_PROPOSED.md`): M142 (review PDF lines 503-524): replace three fragments |
| `manuscript_combined.txt` | 172 | 227 | 241 | 8 | 22 | M40 (fragments; line 478 of `MAIN_TEXT_PROPOSED.md`): M150 (review PDF lines 558-577): replace one fragment |
| `manuscript_combined.txt` | 180 | 513 | 513 | 1 | 1 | M42 (fragments; line 530 of `MAIN_TEXT_PROPOSED.md`): M158 (review PDF lines 620-644): replace one fragment |
| `manuscript_combined.txt` | 182 | 169 | 173 | 1 | 5 | M43 (fragments; line 544 of `MAIN_TEXT_PROPOSED.md`): M160 (review PDF lines 645-658): replace one fragment |
| `manuscript_combined.txt` | 186 | 405 | 455 | 12 | 62 | M44 (whole; line 558 of `MAIN_TEXT_PROPOSED.md`): M164 (review PDF lines 660-693): replace the whole paragraph |
| `manuscript_combined.txt` | 216 | 282 | 306 | 7 | 31 | M48 (whole; line 678 of `MAIN_TEXT_PROPOSED.md`): M178 (review PDF lines 755-763): replace the whole paragraph |
| `manuscript_combined.txt` | 234 | 392 | 426 | 12 | 46 | M53 (fragments; line 744 of `MAIN_TEXT_PROPOSED.md`): M196 (review PDF lines 836-865): replace nine fragments (Data and code availability) |
| `manuscript_combined.txt` | 337 | 151 | 204 | 15 | 68 | C01 (rewrite; line 246 of `SUPPORTING_TEXT_PROPOSED.md`): S1 Fig (line 295): rewritten |
| `manuscript_combined.txt` | 340 | 421 | 438 | 9 | 26 | C02 (rewrite; line 250 of `SUPPORTING_TEXT_PROPOSED.md`): S2 Fig (line 298): rewritten |
| `manuscript_combined.txt` | 346 | 81 | 87 | 17 | 23 | C04 (rewrite; line 260 of `SUPPORTING_TEXT_PROPOSED.md`): S4 Fig (line 304): rewritten |
| `manuscript_combined.txt` | 388 | 124 | 124 | 1 | 1 | C14 (rewrite; line 310 of `SUPPORTING_TEXT_PROPOSED.md`): S13 Table (line 343): rewritten |
| `S1_Text.txt` | 56 | 136 | 136 | 1 | 1 | A13 (rewrite; line 88 of `SUPPORTING_TEXT_PROPOSED.md`): Section 7, line 56 (macaque extension, setup): last sentence |
| `S1_Text.txt` | 58 | 194 | 194 | 1 | 1 | A14 (rewrite; line 92 of `SUPPORTING_TEXT_PROPOSED.md`): Section 7, line 58 (macaque extension, result) |
| `S1_Text.txt` | 64 | 71 | 71 | 1 | 1 | A17 (changes; line 114 of `SUPPORTING_TEXT_PROPOSED.md`): Section 8, line 64: one word, and one spelling |
| `S1_Text.txt` | 104 | 176 | 176 | 2 | 2 | A26 (changes; line 160 of `SUPPORTING_TEXT_PROPOSED.md`): Section 13, line 104 (cross-species type correspondence): spelling |
| `S1_Text.txt` | 116 | 353 | 377 | 3 | 27 | N15 (new_section; line 183 of `SUPPORTING_TEXT_PROPOSED.md`): 15. Within-atlas floors and the composition-matched comparison |
| `S1_Text.txt` | 120 | 346 | 346 | 1 | 1 | N16 (new_section; line 187 of `SUPPORTING_TEXT_PROPOSED.md`): 16. Alternative per-type measures on the four atlas pairs |
| `S1_Text.txt` | 140 | 357 | 366 | 3 | 12 | N21 (new_section; line 207 of `SUPPORTING_TEXT_PROPOSED.md`): 21. Sensitivity of the covariance layer to library complexity and to donors |
| `S1_Text.txt` | 144 | 234 | 288 | 8 | 62 | N22 (new_section; line 211 of `SUPPORTING_TEXT_PROPOSED.md`): 22. What each input matrix held, and four corrections |
| `S1_Text.txt` | 148 | 113 | 175 | 0 | 62 | N23 (new_section; line 215 of `SUPPORTING_TEXT_PROPOSED.md`): 23. Exact p-values for the tests on six landmarks |

  The record also holds, for each line, the words of the fourth build that are gone and the words that are new, the items of the two lists of changed entries with the lines of each, and the unified diff of the two files.
- The checks of the main-text script: 12, none failed. The second reading (`text/src/check_revised_texts.py`, unchanged): 24 checks, 0 failed. The fourth build had 24 checks, the same ones. Square brackets that are not citations: manuscript_combined.txt [Preprint] x2; S1_Text.txt none; S2_Text.txt none.
- The three `.diff` files against the submitted texts and the logs of `text/` are those of this build (each `.diff` holds the changed lines of a fresh comparison).

## 2. The reference map

`text/reference_map.csv` is **byte-identical to the fourth build** (md5 `ecf2b7b1349efff0d2083473c627c715`, the md5 that the brief gives; 40 rows). No citation moves.

## 3. S13 Table, and the other tables

- Rows applied: `inputs/S13_PUBLIC_CHANGES.csv` has 362 rows, the 353 of the fourth issue unchanged and 9 new at the end; every row was checked before any was applied, and **all 362 applied as stated** (362 of 362, as the brief expects). `tables/src/apply_s13_public_changes.py` and `build_S13.py` are unchanged.
- The cells that differ from the workbook of the fourth build, cell by cell (`tables/S13_Table_fourth_build_cells.csv`, written by `tables/src/compare_with_fourth_build.py`, which is new): on the first sheet **9 cells and no other** of its 219 rows and 18 columns, the `Note` of T18 and T185 and the `Description` of T143, T144, T148, T151, T154, T191 and T192; on the second sheet 1 line, the caption, and nothing else: the title and the footnote items are the same.

| sheet | row | column | words of the fourth build that are gone | words that are new |
|---|---|---|---|---|
| first | T18 | Note | (none: every word stays) | For the 11 pairs on six types the p-value is exact, from all 720 relabelings (1 of 720 to 116 of 720), computed in revision; the same 20 pairs pass as with 10,000 random relabelings. The plan, the script and the result file of that computation are in the code deposit. |
| first | T143 | Description | (centred | (centered |
| first | T144 | Description | (centred | (centered |
| first | T148 | Description | (centred | (centered |
| first | T151 | Description | (centred | (centered |
| first | T154 | Description | (centred | (centered |
| first | T185 | Note | (none: the cell was empty) | The recovered counts were also compared with the raw file of a later version of the atlas (20261031), which holds integer counts for the same 1,896,133 nuclei and 16,630 genes: they are equal in every one of its 6,659,444,242 stored values. The file labeled raw in the version analyzed (20250630) holds ln(1 + CPM). The plan, the script and the result file of this comparison are in the code deposit. |
| first | T191 | Description | (centred | (centered |
| first | T192 | Description | (centred | (centered |
| second | line 2 | (the caption) | labelled | labeled |

- The numeric check against the closed inventory (`s13_compare_numeric.py`, exit 0): rows compared: 219; cells that hold a number: 756; differences: 0
- The wording check (`s13_public_check.py`, exit 0): text cells checked: 3236 (all columns but Source file and Source field, and the second sheet); cells with a listed item: 0
- Status of the 155 entries added in revision: Post hoc 92; Post hoc in part 2; — 61, as the brief gives them. No cell of Status or Figure/Table is empty.
- The workbook: md5 `4401839dcb0ca033b416f92929034953` (fourth build `38f7ef78a218ac48ec7f666426f8514d`). `tables/table_values.json` is byte-identical to the fourth build (md5 `209f441e2492fd341461149925bfd69e`), and nothing in it had to change; the record says of it: "byte-identical to the fourth build: True; 5861 entries, 3218 of them of S13 Table, in the columns Bonferroni p (k=175), Category, Class, Figure/Table, Label, Raw p, Significance status, Source field, Source file, Statistic, Status, Status in revision, Test Type, Value, n; entries of S13 Table in the columns Note and Description, in which the 9 cells that differ stand: 0, so none of those cells is among its entries".

Every other file that stood in `tables/` in the fourth build, 26 files, is byte-identical to it (`tables/fourth_build_comparison.csv`, md5 before and after); the folder holds the 27 files of the fourth build and two new ones, the two records of this comparison (`S13_Table_fourth_build_cells.csv` and `fourth_build_comparison.csv`):

| file | md5 in the fourth build | md5 now |
|---|---|---|
| `S10_Table.csv` | `f2fd2f66f1344a05f4f26d081626d474` | `f2fd2f66f1344a05f4f26d081626d474` |
| `S10_Table_rule1_check.csv` | `74836949ff744c1b35a5c915b9294fc0` | `74836949ff744c1b35a5c915b9294fc0` |
| `S11_Table.csv` | `18ccbdd76d18a25e2c86e7157f6789b0` | `18ccbdd76d18a25e2c86e7157f6789b0` |
| `S12_Table.csv` | `1a208d4e44f2854a2c104bd78d039b59` | `1a208d4e44f2854a2c104bd78d039b59` |
| `S13_Table_second_build_cells.csv` | `53a21a22943de90fb7f9a5e1100040fe` | `53a21a22943de90fb7f9a5e1100040fe` |
| `S13_Table_third_build_cells.csv` | `2b57d25e14d4a384f1ac976b9e2df795` | `2b57d25e14d4a384f1ac976b9e2df795` |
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
| `table_values.json` | `209f441e2492fd341461149925bfd69e` | `209f441e2492fd341461149925bfd69e` |
| `third_build_comparison.csv` | `41e2d66300464df03f4a26a4736df5dd` | `41e2d66300464df03f4a26a4736df5dd` |

Of the 20 files of `tables/src/`, 17 are byte-identical to the fourth build; the others: `compare_with_fourth_build.py` (not in the fourth build); `s13_public_changes_applied.csv` (353 rows in the fourth build, 362 now); `s13_public_text.csv` (the wording of the Description and Note cells).

## 4. The declarations

`fields/src/build_declarations.py` reads the table of Part 3 of the brief after the other three (cut by a logged command into `fields/src/da_entries_from_brief_pass5.md`); the four new ways of naming a passage, and the rule on the width at which a passage is wrapped, are named in the header of the script. Rows of the four tables: 16 applied, 1 left as the first brief says, 0 not applied; **all 5 rows of the fifth pass applied, each passage and its words found exactly once**. `fields/declarations_revised.txt` (md5 `4aa1f86429e1299f52e82e36e1ba077a`) differs from the fourth build in 5 places, the 5 passages, and in nothing else (15 lines for 7). Section 6 is the same line for line. Title, short title and abstract are unchanged: `ABSTRACT.txt` is byte-identical and the abstract has 300 words. The diff against the fourth build:

```diff
@@ -28 +28 @@ Deposits:
-  https://doi.org/10.5281/zenodo.22073208.
+  https://doi.org/10.5281/zenodo.25124411.
@@ -30,3 +30,4 @@ The plans, scripts and result files of the analyses added after submission
-are in the code deposit. The four per-donor aggregate files that the
-conserved-contribution analyses read, and their result files, are in the
-outputs deposit.
+are in the code deposit. The result files of the conserved-contribution
+analyses are in the outputs deposit, with the four per-donor aggregate files
+that the out-of-sample check and the build of Fig 5 read; the other
+aggregates are written by the deposited code.
@@ -57 +58,3 @@ Primary atlases:
-  https://brain-map.org/consortia/hmba.
+  https://brain-map.org/consortia/hmba; the log2 matrix of dataset
+  HMBA-10xMultiome-BG-Aligned, version 20250630 (from version 20261031 the
+  dataset is named HMBA-10xMultiome-BG-Cross-Species).
@@ -130 +133 @@ combination with Qu et al. used asymmetric cross-atlas preprocessing and was
-deprecated in favour of the single-source Qu design reported here.
+deprecated in favor of the single-source Qu design reported here.
@@ -154 +157,6 @@ Declaration of Interests
-The author declares no competing interests.
+I have read the journal's policy and the authors of this manuscript have the
+following competing interests: The author is employed by Foundation
+Medicine, Inc. This work is unrelated to that employment, was conducted on
+personal time using only publicly available data, and Foundation Medicine,
+Inc. had no role in study design, data collection and analysis, decision to
+publish, or preparation of the manuscript.
```

Files of `fields/` that differ from the fourth build: `src/da_entries_from_brief_pass5.md` (new), `declarations.diff` (changed), `declarations_report.txt` (changed), `declarations_revised.txt` (changed), `src/build_declarations.py` (changed).

## 5. Part 4: the sentence in the header of the copy of the Fig 5 build script (stop point 7 reached)

**Stop point 7 was reached as the brief words it, and was followed: `figures/src/make_figure7.py` is the file of the fourth build, byte for byte (md5 `47d63619dd260dd0715047560fa9effb`), and the sentence of item 7 of its header is not corrected.** The record is `analysis/redteam/revision/brief10a_pass5_part4_check.txt`, written by `brief10a_pass5_part4_check.py` (new); the edit is kept beside it as `brief10a_pass5_part4_make_figure7.patch`, which applies to the file as it stands (`git apply --check`: yes).

- The two facts of step 1 hold. "So: the copy holds no check of the ceiling against the cell-split aggregates: True; it draws the ceiling from the stored result and from nothing else: True."
- What the header is. "The first statement of the module is a string, lines 1 to 49, and it is the docstring of the module: True. Item 7 of its list stands on lines 40 to 43, inside that string. Comments (lines that begin with #) among those lines: 0. So the header is not a comment: it is a node of the syntax tree."
- The edit was made as step 2 words it, one line replaced by two. "Lines of the file before: 371; after: 372. Lines that the edit takes out: 43; lines that it puts in: 43, 44. Item 7 stands on lines 40 to 43 before and 40 to 44 after. Every changed line is a line of item 7: True." The diff showed the lines of item 7 and no other:

```diff
diff --git a/docs/submission/plosone/revision/figures/src/make_figure7.py b/docs/submission/plosone/revision/figures/src/make_figure7.py
index 1f533c6..21e8491 100644
--- a/docs/submission/plosone/revision/figures/src/make_figure7.py
+++ b/docs/submission/plosone/revision/figures/src/make_figure7.py
@@ -40,7 +40,8 @@ Content of the four panels is unchanged (brief 9). Changes made in this copy
   7. Panel D needs the per-donor aggregates agg_{human,mouse}_cap10000.npz and their _groups.csv, which git
      ignores. They are read from analysis/conserved_contribution/donor_stability/ of this clone if they are
      there, otherwise in place from the same folder of the other clone (~/cellwarp), read-only. The check of the
-     ceiling against the cell-split aggregates is kept and, as in the source, is skipped when those are absent.
+     ceiling against the cell-split aggregates, which the source runs when those are on disk, is not in this
+     copy: the copy draws the ceiling from the stored result.
 
 Second pass of brief 9 (2026-11-22; PLAN.md, "Brief 9, amendment 1")
   8. The italic definition of C under the panels is removed; the legend of the figure carries it. With it goes
```

- The syntax-tree comparison of step 3. "ast.dump of the whole tree, before against after: NOT the same. Nodes of the tree before: 3879; after: 3879. Places at which the two trees differ: 1 (Module.body[0].value.value, a string of 4652 characters before and 4711 after)." "The one place is the docstring: True. ast.dump of the tree without its first statement (the docstring), that is of every statement of the code: the same (3877 nodes). With the positions of the nodes included, each node of the code stands 1 line later and at the same column: True." "Tokens before: 4346; after: 4346. Tokens that differ: 1 (token 1, a STRING)."
- No file of the figures changed by it. "Files of the folder in the fourth build: 50, of them in out/: 34. Files that differ from the fourth build now: 0. Files of out/ that differ: 0. Fig 5 was not rebuilt."
- No record holds a checksum of the script. "So no tracked record holds a checksum of this script: True."
- The working file. "docs/submission/plosone/revision/figures/src/make_figure7.py as it stands is the text before: byte-identical to the fourth build (md5 47d63619dd260dd0715047560fa9effb)."
- The result of the record: "STOP POINT 7, as the brief words it: the syntax tree of the script differs after the edit (ast.dump of the whole tree). It differs in one place, the docstring of the module, which holds the header: True. The code is the same: the tree without the docstring does not differ (True), and the tokens differ in that one string (True). No file of docs/submission/plosone/revision/figures/out/ differs (True)."

**The question that is put to the adviser.** The brief, Part 4, step 3: "Show that only that comment changed: the syntax tree of the script before and after the edit is the same (`ast.dump`), and `git diff` shows the lines of item 7 and no other." Stop point 7: "Part 4: the syntax tree of the script differs after the edit, or a file of `figures/out/` differs by it. Restore the script from `c13e86f` and report." The header of this script is not a comment: it is the docstring of the module, and a docstring is a node of the syntax tree. Any change of a sentence of the header therefore changes `ast.dump` of the tree, in that one node, while every statement of the code, and every token but that one string, stays the same. Two readings:

1. By the letter. The tree differs, so the stop point is reached: the script is restored from `c13e86f` and the matter reported. This is the state that the pass leaves. Under this reading nothing more is done: the header keeps the sentence that point 7 of the fourth pass found wrong, item x of amendment 4 of `PLAN.md` is not carried out, and the zip holds the script of the fourth build.
2. By the purpose of step 3, "only that comment changed". The header is the comment that the brief means, and the test is met by the tree of the code, which is the same, and by the diff, which shows the lines of item 7 and no other. Under this reading the stored patch is applied to the script and committed, after an amendment of the plan if the adviser wants one; nothing is rebuilt and nothing else is rerun, because no file of `figures/out/` depends on the header (none differed while the edit stood) and no record holds a checksum of the script.

The engineer took reading 1 because the stop point names its own test and its own remedy. A third way was not taken and is named only so that it is not overlooked: a line that begins with `#` is not in the syntax tree, so a correction written as such a line would leave `ast.dump` the same, but `git diff` would then show a line that is not a line of item 7, and the sentence of the header would stay as it is.

The record, from its first section to its end:

```text
1. The two facts of step 1
   The source (analysis/conserved_contribution/make_figure7.py) holds the check: the statement of lines 154 to 176, 'if all((p.is_file() for p in CS_AGGREGATES)):', reads the files named in line 153 (agg_human_cs.npz, agg_mouse_cs.npz), computes the ceiling again and stops with SystemExit when it differs from the stored value by more than the tolerance; its 'else' (line 175) prints that the check is skipped. It runs when those files are on disk.
   Constants that the source sets for the check and reads nowhere else (2: CEILING_TOLERANCE (line 152), CS_AGGREGATES (line 153)): found among the names of the code of the copy: 0. The file names of the check in a string of the copy: 0.
   Strings of the copy that name an aggregate file (6): agg_; agg_dir; agg_human_cap10000.npz; agg_human_cap10000_groups.csv; agg_mouse_cap10000.npz; agg_mouse_cap10000_groups.csv.
   Statements of the copy that stop the build (raise): 5, at lines 118, 122, 143, 168, 264; of them with the word 'ceiling' in their message: 0.
   The copy draws the stored value: lines 203 to 204 assign (D['ceil'], D['t_ceil']) from the call rc.read_json(...), whose arguments name the key 'ceiling_cellsplit_spearman_median' of analysis/conserved_contribution/donor_stability/donor_stability_results.json. The subscript ['ceil'] stands in the code of the copy 2 times (line 203, written; line 359, read); the place where it is read is an argument of the call axD.axvline(...) of line 359, which draws the line.
   So: the copy holds no check of the ceiling against the cell-split aggregates: True; it draws the ceiling from the stored result and from nothing else: True.

2. What the header is
   The first statement of the module is a string, lines 1 to 49, and it is the docstring of the module: True. Item 7 of its list stands on lines 40 to 43, inside that string. Comments (lines that begin with #) among those lines: 0. So the header is not a comment: it is a node of the syntax tree.
   Lines of the scripts of docs/submission/plosone/revision/figures/src/ that read a docstring (__doc__): 0.

3. The edit
   Lines of the file before: 371; after: 372. Lines that the edit takes out: 43; lines that it puts in: 43, 44. Item 7 stands on lines 40 to 43 before and 40 to 44 after. Every changed line is a line of item 7: True.
   Item 7 before:
       40|   7. Panel D needs the per-donor aggregates agg_{human,mouse}_cap10000.npz and their _groups.csv, which git
       41|      ignores. They are read from analysis/conserved_contribution/donor_stability/ of this clone if they are
       42|      there, otherwise in place from the same folder of the other clone (~/cellwarp), read-only. The check of the
       43|      ceiling against the cell-split aggregates is kept and, as in the source, is skipped when those are absent.
   Item 7 after:
       40|   7. Panel D needs the per-donor aggregates agg_{human,mouse}_cap10000.npz and their _groups.csv, which git
       41|      ignores. They are read from analysis/conserved_contribution/donor_stability/ of this clone if they are
       42|      there, otherwise in place from the same folder of the other clone (~/cellwarp), read-only. The check of the
       43|      ceiling against the cell-split aggregates, which the source runs when those are on disk, is not in this
       44|      copy: the copy draws the ceiling from the stored result.
   The stored edit (git diff of the working file while the edit stood):
      diff --git a/docs/submission/plosone/revision/figures/src/make_figure7.py b/docs/submission/plosone/revision/figures/src/make_figure7.py
      index 1f533c6..21e8491 100644
      --- a/docs/submission/plosone/revision/figures/src/make_figure7.py
      +++ b/docs/submission/plosone/revision/figures/src/make_figure7.py
      @@ -40,7 +40,8 @@ Content of the four panels is unchanged (brief 9). Changes made in this copy
         7. Panel D needs the per-donor aggregates agg_{human,mouse}_cap10000.npz and their _groups.csv, which git
            ignores. They are read from analysis/conserved_contribution/donor_stability/ of this clone if they are
            there, otherwise in place from the same folder of the other clone (~/cellwarp), read-only. The check of the
      -     ceiling against the cell-split aggregates is kept and, as in the source, is skipped when those are absent.
      +     ceiling against the cell-split aggregates, which the source runs when those are on disk, is not in this
      +     copy: the copy draws the ceiling from the stored result.

       Second pass of brief 9 (2026-11-22; PLAN.md, "Brief 9, amendment 1")
         8. The italic definition of C under the panels is removed; the legend of the figure carries it. With it goes

4. The syntax trees (ast.dump) and the tokens
   ast.dump of the whole tree, before against after: NOT the same. Nodes of the tree before: 3879; after: 3879. Places at which the two trees differ: 1 (Module.body[0].value.value, a string of 4652 characters before and 4711 after).
   The one place is the docstring: True. ast.dump of the tree without its first statement (the docstring), that is of every statement of the code: the same (3877 nodes). With the positions of the nodes included, each node of the code stands 1 line later and at the same column: True.
   Tokens before: 4346; after: 4346. Tokens that differ: 1 (token 1, a STRING).

5. The files of docs/submission/plosone/revision/figures/ against the fourth build
   Files of the folder in the fourth build: 50, of them in out/: 34. Files that differ from the fourth build now: 0. Files of out/ that differ: 0. Fig 5 was not rebuilt.

6. Tracked files that hold a checksum of the copy
   Checksums of the file before: md5 47d63619dd260dd0715047560fa9effb; sha1 a3de9cb7d50244f1c9f4db8c5937425836bed108; sha256 9add305ecdde5f5e8c68ed5950747df28bff6a89e84a3aa3204c0a9edb0d7526; git blob 1f533c6847a3e942bd36022c0f09c2e5aebaeeb7. After: md5 6992149fa71d3ff0e143879c0be1d077; sha1 2e3c4e43a02a1994a12eeb25faad462c90ff2ba8; sha256 c0e5154951983a22333b28175126fcfee648a6885a717df7de8c3fa1dfd083c4; git blob 21e8491916d67be6bb8e14b907223ba183d51de8.
   Searched in every tracked text file of the clone (git grep), each checksum whole and its first 16, 12, 10 and 8 characters: files found: 0. This record itself is left out of the search.
   So no tracked record holds a checksum of this script: True.

7. The working file
   docs/submission/plosone/revision/figures/src/make_figure7.py as it stands is the text before: byte-identical to the fourth build (md5 47d63619dd260dd0715047560fa9effb).

Result
   STOP POINT 7, as the brief words it: the syntax tree of the script differs after the edit (ast.dump of the whole tree). It differs in one place, the docstring of the module, which holds the header: True. The code is the same: the tree without the docstring does not differ (True), and the tokens differ in that one string (True). No file of docs/submission/plosone/revision/figures/out/ differs (True).
   The brief says for stop point 7: restore the script from c13e86f and report. Whether the script was restored is part 7 above.
```

## 6. Part 5: S1 Fig, panel E

In the copy `figures/src/polish_figS7.py`, in `panel_stability()`, the text of the annotation, `"real sample size\n(~200 cells/type)"`, became `"200 cells/type"`; the change is item 7 of the list in the header of the script, and nothing else of the call changed: the dashed line at 200 stays, and items 4 and 6 of the header are left. The canonical script and the figure files outside `docs/submission/plosone/revision/figures/` were not touched. Before the edit, a control build of S1 Fig alone with the unedited script gave every file of `figures/` of the fourth build byte for byte (the command log holds that build and the comparison of its md5 list with that of the files before it; the two lists were compared here again: 50 files, the same sums). S1 Fig was then rebuilt alone, in the form of the command with which the fourth pass rebuilt S2 Fig, and `figures/src/check_figures.py` run as brief 9 ran it. **Stop point 8 was not reached.** The record is `analysis/redteam/revision/brief10a_pass5_s1fig_check.txt`, written by `brief10a_pass5_s1fig_check.py` (new); its last line: "RESULT: every expected thing holds; nothing else of figures/ changed". From it (the md5 lines of the 23 files of the other figures and the eight entries of the values of panel E are left to the record):

```text
1, 2. FILES. files of figures/ in the fourth build 50, now 50, the same names: True
   files that differ from the fourth build: 5
      out/S1_Fig.pdf                     md5 91c0e067fab35d7a37f432a65a6ccf29 -> 1dd069805f7c8039f37e3cbf128c4849; 61466 -> 60900 bytes
      out/S1_Fig.png                     md5 f616ecae4ac636ebcdc03f7a24c7ce95 -> 5158638a15658942843c32a8bfb6be1b; 205219 -> 203323 bytes
      out/check_report.json              md5 616a400cb19d97ae1c9b4955ac681ad5 -> f8d8ef5f07acf4e4718fc22dfd4a75d9; 23352 -> 23352 bytes
      out/text_audit.json                md5 8fd7df215b15f749571b2054696d3d53 -> 09b242d0a03cfbe0428df3c33ec48e54; 164543 -> 164522 bytes
      src/polish_figS7.py                md5 2e40f7c10ed05232f937bbf3c104d3ef -> c54fdcb98c71f64892c1b71c04cac586; 13999 -> 14685 bytes
   the files of S1 Fig in out/ (the formats the build writes for a supporting figure): out/S1_Fig.pdf, out/S1_Fig.png; each differs: True
   files of out/ that belong to another figure of the paper: 23 (Fig1, Fig2, Fig3, Fig4, Fig5, S2_Fig, S3_Fig, S4_Fig, S5_Fig); byte-identical to the fourth build: 23
   sheets of the build checks: 6 (compare_Fig1.png, compare_Fig2.png, compare_Fig3.png, compare_Fig4.png, compare_Fig5.png, contact_sheet.png); byte-identical: 6, though check_figures.py writes them again at each run. The function of check_figures.py that writes them (compare_images) reads the list MAIN (Fig1, Fig2, Fig3, Fig4, Fig5): S1 Fig is on none of them: True. So no sheet changes because it shows S1 Fig.
   other files of out/: build_reports.json; byte-identical: 1 of 1
   figure_values.json byte-identical: True; scripts of src/: 15, of which 1 differ (src/polish_figS7.py)

3. TEXT AUDIT. places where out/text_audit.json differs from the fourth build: 1
      /S1_Fig/text_objects[107]/text
         fourth build: 'real sample size\n(~200 cells/type)'
         now:          '200 cells/type'
   text objects of S1 Fig: fourth build 151, now 151
   the label: fourth build 2 lines ['real sample size', '(~200 cells/type)'], now 1 line ['200 cells/type']; lines that it lost: ['real sample size', '(~200 cells/type)']
   the other fields of that text object (font_file, mathtext, size, style, weight) are those of the fourth build: True (font_file 'Arial.ttf'; mathtext False; size 8.0; style 'normal'; weight 'normal')

4. CHECK REPORT. all_pass: True; failures: []; places where out/check_report.json differs from the fourth build: 3
      /2_text/S1_Fig/pdf/text_spans        fourth build 136, now 135
      /supporting_pdfs/S1_Fig/bytes        fourth build 61466, now 60900
      /supporting_pdfs/S1_Fig/sha256       fourth build 'dc4c539fd7b0e16d94271694a9b52918cc7d732291172d3d32694310fce00e4c', now 'c11a99b395d57f47009a5194d5b1b2814aee4a193624094ab617c6d4c44c8de0'
   format requirements of S1 Fig: 4 (every text object in Arial; only Arial embedded in the PDF, as TrueType; no mathtext; smallest text at least 8 points (text objects and PDF)), the same as in the fourth build: True; all met: True; S1 Fig passes: True (fourth build: True)

5. VALUES. figure_values.json is byte-identical to the fourth build: True (md5 e224f8eec59ff21b51a3edf849d1ddee); entries 326; for panel E of S1 Fig: 8; entries of the whole file whose drawn text is the label or a line that it lost: 0

6. TEXT LAYER of out/S1_Fig.pdf. pages: 1 (fourth build 1); page 527.4 x 628.7 pt (fourth build 527.4 x 628.7); lines of text 133 (fourth build 134); words 210 (fourth build 213)
   line that the label lost 'real sample size': lines of the text layer that read it: 0 now (fourth build 1); times its words stand anywhere in the text layer: 0 now (fourth build 1)
   line that the label lost '(~200 cells/type)': lines of the text layer that read it: 0 now (fourth build 1); times its words stand anywhere in the text layer: 0 now (fourth build 1)
   the label '200 cells/type': lines of the text layer that read it: 2 now (fourth build 1; the brief: 2 now)
      at x 447.9 to 496.8, y 354.5 to 363.4 pt: in the axes of panel D (x 319.7 to 524.9, y 237.9 to 392.7 pt); lines of text of those axes that begin at the same x, to 0.1 pt: 4 (50 cells/type; 200 cells/type; 500 cells/type; 2000 cells/type): it is one line of a column of lines, the key of the panel
      at x 132.0 to 180.9, y 502.0 to 511.0 pt: in the axes of panel E (x 46.1 to 251.3, y 446.7 to 601.5 pt); lines of text of those axes that begin at the same x, to 0.1 pt: 1 (200 cells/type): it stands alone

7. THE LABEL IN PANEL E (vector paths and text of the PDF; then the page rendered at 600 dpi)
   the label: x 132.0 to 180.9, y 502.0 to 511.0 pt (48.9 x 8.9 pt). The ground of the axes of panel E: x 46.1 to 251.3, y 446.7 to 601.5 pt. The label lies inside it: True; it is 85.9 pt from its left edge, 70.4 pt from its right edge, 55.3 pt below its top and 90.5 pt above its bottom.
   in the fourth build the label stood on 2 lines: x 132.0 to 189.8, y 497.7 to 506.6 pt; x 132.0 to 190.9, y 506.3 to 515.2 pt.
   paths that lie in or on the axes of the panel, the white ground apart: 45
      dashed vertical line:         1; the nearest to the label: x 128.6 to 128.6, y 446.7 to 601.5 pt, dashes [ 3.7 1.6 ] 0; distance from the rectangle of the label 2.9 pt
      curve:                        1; the nearest to the label: x 55.4 to 242.0, y 455.1 to 457.8 pt; distance from the rectangle of the label 45.6 pt
      band of the curve:            1; the nearest to the label: x 55.4 to 242.0, y 455.1 to 460.5 pt, opacity of the fill 0.20; distance from the rectangle of the label 44.7 pt
      point of the curve:           8; the nearest to the label: x 126.1 to 131.1, y 453.2 to 458.2 pt; distance from the rectangle of the label 43.4 pt
      shaded band across the axes:  1; the nearest to the label: x 46.1 to 251.3, y 539.6 to 591.1 pt, opacity of the fill 0.16; distance from the rectangle of the label 28.7 pt
      line of the frame (left):     1; the nearest to the label: x 46.1 to 46.1, y 446.7 to 601.5 pt; distance from the rectangle of the label 85.6 pt
      line of the frame (bottom):   1; the nearest to the label: x 46.1 to 251.3, y 601.5 to 601.5 pt; distance from the rectangle of the label 90.2 pt
      tick:                        31; the nearest to the label: x 43.1 to 46.1, y 496.8 to 496.8 pt; distance from the rectangle of the label 85.8 pt
   the dashed line stands at x 128.6 pt, from the top to the bottom of the axes (y 446.7 to 601.5 pt); the label begins 3.4 pt to the right of its middle, 2.9 pt from its edge: to the right of the dashed line: True
   text inside the shaded band: 'Cross-atlas ρ, four pairs:' at x 154.7 to 241.9, y 541.2 to 550.2 pt; distance from the rectangle of the label 30.2 pt
   text inside the shaded band: '−0.30 to +0.19' at x 190.3 to 241.9, y 549.4 to 558.4 pt; distance from the rectangle of the label 39.6 pt
   the nearest other lines of text on the page: 'Cross-atlas ρ, four pairs:' at 30.2 pt; '−0.30 to +0.19' at 39.6 pt; 'Ranking stability' at 59.1 pt
   by the paths and the text: the label is inside the axes and to the right of the dashed line, and meets no path of the panel and no other text: True (the least distance to a path is 2.9 pt, to the dashed vertical line)
   rendered at 600 dpi (the axes with 2 pt around them, 1744 x 1325 pixels): pixels in the ring from 0.3 to 2.0 pt around the rectangle of the label: 14588; of them not white: 0
   the first pixel that is not white, looking from the rectangle of the label over its whole height (left, right) or width (above, below): to the left at 2.8 pt; to the right none up to the edge of the axes, 70.4 pt away; above at 43.4 pt; below at 28.8 pt.

8. THE TWO PAGES RENDERED at 200 dpi: 1466 x 1747 pixels (fourth build 1466 x 1747)
   pixels that differ: 3327 of 2561102, in 44 of 1747 rows; every one of them lies in x 132.1 to 190.8, y 499.3 to 515.2 pt
   that rectangle lies inside the axes of panel E (x 46.1 to 251.3, y 446.7 to 601.5 pt): True; and inside the rectangle that holds the label of the fourth build and the label now (x 132.0 to 190.9, y 497.7 to 515.2 pt), to within one pixel (0.36 pt): True. So no pixel outside panel E differs from the fourth build: True
```

**The control build, the files that differ, the text audit and the check report, in short.** Five files of `figures/` differ from the fourth build: `out/S1_Fig.pdf`, `out/S1_Fig.png`, `out/check_report.json`, `out/text_audit.json` and `src/polish_figS7.py`. Text audit: places where out/text_audit.json differs from the fourth build: 1; text objects of S1 Fig: fourth build 151, now 151. Check report: all_pass: True; failures: []; places where out/check_report.json differs from the fourth build: 3; format requirements of S1 Fig: 4 (every text object in Arial; only Arial embedded in the PDF, as TrueType; no mathtext; smallest text at least 8 points (text objects and PDF)), the same as in the fourth build: True; all met: True; S1 Fig passes: True (fourth build: True). Values: figure_values.json is byte-identical to the fourth build: True (md5 e224f8eec59ff21b51a3edf849d1ddee); entries 326; for panel E of S1 Fig: 8; entries of the whole file whose drawn text is the label or a line that it lost: 0.

**The text layer of the new `out/S1_Fig.pdf`**, by the record: line that the label lost 'real sample size': lines of the text layer that read it: 0 now (fourth build 1); times its words stand anywhere in the text layer: 0 now (fourth build 1); line that the label lost '(~200 cells/type)': lines of the text layer that read it: 0 now (fourth build 1); times its words stand anywhere in the text layer: 0 now (fourth build 1); the label '200 cells/type': lines of the text layer that read it: 2 now (fourth build 1; the brief: 2 now).

**What the rendered panel shows.** The page was rendered and the panel was looked at, beside the panel of the fourth build. The label is one grey line of text that stands just to the right of the grey dashed line at 200 cells per type, about half-way between the curve at the top of the panel and the pale band of the cross-atlas correlations below it. White ground lies all around it. It is inside the axes; the curve with its band and its points is well above it, the shaded band and the two lines of its label are well below it, and the frame is far from it. Where the fourth build had two lines of text there is now one, shorter; nothing else of the panel looks different. The record, on the vector paths and the text of the PDF: "the label: x 132.0 to 180.9, y 502.0 to 511.0 pt (48.9 x 8.9 pt). The ground of the axes of panel E: x 46.1 to 251.3, y 446.7 to 601.5 pt. The label lies inside it: True; it is 85.9 pt from its left edge, 70.4 pt from its right edge, 55.3 pt below its top and 90.5 pt above its bottom."; "the dashed line stands at x 128.6 pt, from the top to the bottom of the axes (y 446.7 to 601.5 pt); the label begins 3.4 pt to the right of its middle, 2.9 pt from its edge: to the right of the dashed line: True"; "by the paths and the text: the label is inside the axes and to the right of the dashed line, and meets no path of the panel and no other text: True (the least distance to a path is 2.9 pt, to the dashed vertical line)". On the pixels around the label: "rendered at 600 dpi (the axes with 2 pt around them, 1744 x 1325 pixels): pixels in the ring from 0.3 to 2.0 pt around the rectangle of the label: 14588; of them not white: 0"; "the first pixel that is not white, looking from the rectangle of the label over its whole height (left, right) or width (above, below): to the left at 2.8 pt; to the right none up to the edge of the axes, 70.4 pt away; above at 43.4 pt; below at 28.8 pt.". On the pixels of the whole page against the fourth build: "pixels that differ: 3327 of 2561102, in 44 of 1747 rows; every one of them lies in x 132.1 to 190.8, y 499.3 to 515.2 pt"; "that rectangle lies inside the axes of panel E (x 46.1 to 251.3, y 446.7 to 601.5 pt): True; and inside the rectangle that holds the label of the fourth build and the label now (x 132.0 to 190.9, y 497.7 to 515.2 pt), to within one pixel (0.36 pt): True. So no pixel outside panel E differs from the fourth build: True".

## 7. Part 6: the review copies

| file of `review/` | what was rebuilt |
|---|---|
| `CellWarp_PLOSONE_manuscript_revised.docx` (md5 `593fecaf7e0a393b6a48814fa97c0c9b`) | by the builder copy, unchanged, from the new text (md5 of the source `7c7e5b4e91e95b582e9859c642e62216`); paragraphs, all and without the level 1 headings: 167 / 159; references 38; the text read back from the file is character-identical to the source: True (122,915 characters, 18,476 words) |
| `CellWarp_PLOSONE_manuscript_markup.docx` (md5 `b3542775038da7f3ff776c0134c715f2`) | by `src/build_markup_docx.py`, unchanged, against the submitted text; 202 paragraphs |
| `line_map.csv` | by `src/build_line_map.py`, unchanged; 117 rows where the fourth build had 114: 110 for the entries of the two input files (fourth build 107) and 7 for the instructions outside the entries (fourth build 7) |
| `table1_widths_check.txt` | by `src/check_table_widths.py`, unchanged, on both DOCX files: no cell has to break inside a word in either; the tightest piece takes 0.82 of its room in `CellWarp_PLOSONE_manuscript_revised.docx` and 0.75 of its room in `CellWarp_PLOSONE_manuscript_markup.docx`; the file is byte-identical to the fourth build: True |
| `CellWarp_PLOSONE_review_revised.pdf`, `review_pdf_check.txt` | section 8 |

**Words added to `NOT_A_GENUS`: none.** No word of the new text tripped the check of binomial names, as in the adviser's run; the builder ended with status 0 at its first run, and the list has the 207 words of the fourth build. None of the 6 scripts of `review/src/` was changed: each is byte-identical to the fourth build.

Files of `review/` that differ from the fourth build: `CellWarp_PLOSONE_manuscript_markup.docx`, `CellWarp_PLOSONE_manuscript_revised.docx`, `CellWarp_PLOSONE_review_revised.pdf`, `build_manuscript_docx_review.report.txt`, `line_map.csv`, `review_pdf_check.txt`.

## 8. Part 7: the review PDF

- `review/CellWarp_PLOSONE_review_revised.pdf`: **38 pages, 657,429 bytes** (md5 `ebb279d0001f415f129f666f65609c48`), where the fourth build had 38 pages and 657,021 bytes; built by `review/src/build_review_pdf_review.py`, unchanged, with `.venv/bin/python` and `pdfunite`; nothing was installed and no window application was started. **S1 Fig, the figure of Part 5, stands on page 34**; the other nine figure files are those of the fourth build.
- The check (`review/review_pdf_check.txt`, written by `review/src/check_review_pdf.py`, unchanged) ends "PASSED: the five main figures are each on a page, and the text is read back in full." It gives text pages: 28 (pages 1 to 28); Table 1 (lines 102 to 106 of the text file): on page 8 of the PDF, between rules that give 5 rows and 6 columns; and the ten figures on pages 29 Fig1; 30 Fig2; 31 Fig3; 32 Fig4; 33 Fig5; 34 S1 Fig; 35 S2 Fig; 36 S3 Fig; 37 S4 Fig; 38 S5 Fig.

## 9. Word counts

Strings between blanks, as a word processor counts; the rule lines around the section banners are not counted (the counting of the earlier passes).

| | fourth build | this build | difference |
|---|---|---|---|
| abstract | 300 | 300 | +0 |
| main text (Introduction, Results, Discussion, Materials and methods: headings, legends and Table 1 included) | 14,140 | 14,308 | +168 |
| the whole manuscript file | 18,464 | 18,708 | +244 |
| S1 Text | 9,275 | 9,424 | +149 |
| S2 Text | 990 | 990 | +0 |

Each file split on blanks with nothing left out, as the adviser counted: the whole manuscript file 18,482 words in the fourth build and 18,726 now, 244 more; S1 Text 9,275 and 9,424, 149 more; S2 Text 990 and 990; the abstract 300 words. **The brief gives 244 more in the whole manuscript file, 18,726 in all, and 149 more in S1 Text, 9,424 in all, with the abstract at 300: the counts found here are the same.**

## 10. Part 8: the points to confirm, and the checklist of stale values

`TO_CONFIRM_brief10a_pass5.md` (written by `brief10a_pass5_to_confirm.py`; the points in the words of the brief, cut into `brief10a_pass5_points_from_brief.md`). **Of the 18 points with a verdict: 16 hold, 2 do not hold, 0 cannot be told.** In rows: 71 with a verdict, 69 hold, 2 do not hold, 0 cannot be told.

| | rows | holds | does not hold | cannot tell | the point |
|---|---|---|---|---|---|
| point 1 | 5 | 5 | 0 | 0 | **holds** |
| point 2 | 4 | 4 | 0 | 0 | **holds** |
| point 3 | 8 | 8 | 0 | 0 | **holds** |
| point 4 | 4 | 4 | 0 | 0 | **holds** |
| point 5 | 2 | 2 | 0 | 0 | **holds** |
| point 6 | 4 | 4 | 0 | 0 | **holds** |
| point 7 | 2 | 2 | 0 | 0 | **holds** |
| point 8 | 5 | 5 | 0 | 0 | **holds** |
| point 9 | 7 | 7 | 0 | 0 | **holds** |
| point 10 | 3 | 2 | 1 | 0 | **does not hold** |
| point 11 | 5 | 5 | 0 | 0 | **holds** |
| point 12 | 2 | 2 | 0 | 0 | **holds** |
| point 13 | 4 | 4 | 0 | 0 | **holds** |
| point 14 | 3 | 3 | 0 | 0 | **holds** |
| point 15 | 5 | 5 | 0 | 0 | **holds** |
| point 16 | 4 | 4 | 0 | 0 | **holds** |
| point 17 | 2 | 1 | 1 | 0 | **does not hold** |
| point 18 | 2 | 2 | 0 | 0 | **holds** |

The points and rows that do not hold or cannot be told:
- Point 10, row 2: **does not hold**. 0.756 is the smallest of them, the run at k = 33 apart. What the record gives: printed 0.756; the smallest stored value, at k = 10: 0.7554621848739497, which is 0.755 at 3 decimals. Shown by: `output/validation/pca_sensitivity/pca_sensitivity_results.json`, field `10.spearman_rho_vs_reference`. From its notes: Where the printed 0.756 can come from. `output/validation/pca_sensitivity/pca_sensitivity_summary.csv` (tracked at the tip: True), the summary table that the same script writes beside the result file, gives the correlations in its column `rho_vs_reference` at 4 decimals: 0.7555 at k = 10 and 0.9006 at k = 50. Rounded once more to 3 decimals these are 0.756 and 0.901, the two numbers that the legend prints: True. The stored value at k = 10 is 0.7554621848739497, which is 0.7555 at 4 decimals and 0.755 at 3: the printed 0.756 is the rounding of a rounded number and not of the stored one. The largest value is 0.901 either way. The submitted manuscript prints the same range in its legend (`docs/submission/plosone/manuscript_combined.txt`, line 298): the number is not new in the revision. The criterion that the result file records is "p < 0.01 AND rho > 0.75 at all cutoffs"; the stored value meets its part on the correlation, and so would the printed one.
- Point 17, row 2: **does not hold**. Every factor that the sentence names has a row in the sheet. What the record gives: factors that the sentence names: "network centrality", "sequence conservation" and "expression-level confounds"; with no row in the sheet: "network centrality". Shown by: `docs/submission/plosone/revision/text/manuscript_combined.txt`, line 95; `docs/submission/plosone/revision/tables/S1_Table.xlsx`, sheet 'Biological Predictors', column `Feature`; `docs/submission/plosone/revision/text/S1_Text.txt`, line 62. From its notes: What follows for the point: sheet 1 holds correlations of single factors with the residual (row 1), and of the 3 factors that the sentence names it holds a row for 2. For "network centrality" the correlation is in S1 Text and in the file that the inventory names, and not in the sheet. If the sentence is read as summing up what its two sources hold together, nothing is missing from them; if it is read as the point words it, with sheet 1 holding the correlations that the sentence sums up, the sheet does not hold that one. Reported, not changed.

Each is reported in `TO_CONFIRM_brief10a_pass5.md` with the file that shows it and with what else was found around it, and nothing was changed for it: the texts, the tables and the figures are those of the input files.

Point 19, places seen while building that read wrong and are not in an input file, reported and not fixed (2):

- A British form outside the places that point 18 names: "analysed", in "analysed are listed in Section 1; the human-derived o ..." Where: `docs/submission/plosone/revision/fields/declarations_revised.txt`: the declarations, Section 7 (SECTION 7 — ETHICS STATEMENT), line 239.
- The comment over the label of panel E of S1 Fig in the script that draws the panel: "the line at 200 cells and its label are typed in the source and kept as typed". Where: `docs/submission/plosone/revision/figures/src/polish_figS7.py`, line 190, over the call of line 192 (`'200 cells/type'`).

The checklist of stale values, run once more over the texts and tables of this build (`stale_checklist_brief10a_pass5.csv`, written by `brief10a_pass5_stale_checklist.py`, which runs the script of the first pass unchanged): **75 gone, 1 still present, 14 not in a file of this build** (of 90 lines), beside 75, 1 and 14 in the fourth build and in the brief. No count differs, and the verdict of every line is that of the fourth build; 17 lines differ from the fourth record in another cell (the column `place`, where the number of an entry of the input file moved by one), as `TO_CONFIRM_brief10a_pass5.md` shows line by line.

## 11. The two checks, before the first change and after the last

| | before | after | the brief expects |
|---|---|---|---|
| `.venv/bin/python -m pytest` | 195 passed in 2.44s | 195 passed in 2.27s | 195 passed |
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
| `text/src/compare_texts_with_fourth_build.py` | new, made from the script of the fourth pass that compared with the third build | Part 1, steps 2 and 4: the comparison with the fourth build, and stop point 3 |
| `tables/src/compare_with_fourth_build.py` | new, made from the script of the fourth pass that compared with the third build | Part 2, steps 1 and 3: the cell-by-cell comparison of S13 Table and the md5 of the other files |
| `fields/src/build_declarations.py` | reads a fourth table; four new ways of naming a passage; a passage is wrapped at the width at which its own lines stood | Part 3 |
| `figures/src/polish_figS7.py` | the label of panel E, and item 7 of the header | Part 5, step 1 |
| `figures/src/make_figure7.py` | none: edited in Part 4 and restored from `c13e86f` under stop point 7 | section 5 |
| the other 41 scripts of the five `src/` folders | none | |

New scripts of the pass in `analysis/redteam/revision/`: `brief10a_pass5_part4_check.py`, `brief10a_pass5_results.py`, `brief10a_pass5_s1fig_check.py`, `brief10a_pass5_stale_checklist.py`, `brief10a_pass5_to_confirm.py`. The notes say what each does.

## 14. Commits of this pass on `plosone-revision`

- `4a80380` Revision plan: brief 10A, amendment 4
- `37a6584` Revision brief 10A, fifth pass, step 0: the fifth issue of the two input files and of the changes of S13 public wording, as received
- `9b172cc` Revision brief 10A, fifth pass, Part 1: the three texts rebuilt from the fifth issue of the input files
- `a03c0a6` Revision brief 10A, fifth pass, Part 2: S13 Table rebuilt from the fifth issue of the changes file
- `61944a1` Revision brief 10A, fifth pass, Part 3: five passages of the declarations file
- `f9f8f51` Revision brief 10A, fifth pass, Part 4: stop point 7 is reached as the brief words it, and make_figure7.py is left as the fourth build has it
- `3d4bc90` Revision brief 10A, fifth pass, Part 5: the label of panel E of S1 Fig
- `f7d3b19` Revision brief 10A, fifth pass, Part 6: the review copies rebuilt from the new text
- `7a60147` Revision brief 10A, fifth pass, Part 7: the review PDF of the revised paper rebuilt
- `037bf8b` Revision brief 10A, fifth pass, Part 8: the points to confirm
- the commits that follow the last of this list, the closing commit among them, are named in the message sent back.

