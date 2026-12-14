# Revision brief 10A, fifth pass, closing step: results

Paper PONE-D-26-42571, major revision. Engineer brief 10A, fifth pass, closing step ("one ruling, one number, one comment"), written by the adviser on 2026-12-13 after the send-back of the fifth pass (tip `fff6f32`). Carried out on 2026-12-13 in `~/cellwarpnext/cellwarp` on `plosone-revision`, in the session that ran the fifth pass. The brief came as text pasted into the session and not as a file of `~/Downloads`; the session cut it from its own transcript into its scratch folder (13,126 bytes, 130 lines, sha256 `906ab46158c44c5cfb34b946396e075e478747d21bee954a43b5fafc0415b5db`), and the words that Step 0 and Step 2 take from the brief are read from that copy by a pattern.

**No stop point was reached.** No analysis ran. No figure and no table was rebuilt. The network was not used, no package was installed and no window application was started. Nothing was pushed, fetched or tagged, no git command ran in `~/cellwarp`, `~/plos_submission/` was not opened, and nothing became canonical. The 26 tracked files that differ from the fifth build before the closing commit lie under `analysis/redteam/revision/` (9) and, under `docs/submission/plosone/revision/`, in `inputs/SUPPORTING_TEXT_PROPOSED.md`, `text/` (9), `review/` (5) and the two scripts of `figures/src/`. No file of `figures/out/`, of `tables/` or of `fields/` differs.

## 1. The commits, on `fff6f32`, in order

| commit | entry of the log | what it holds |
|---|---|---|
| `b1c3130` | 8 | the plan amendment alone: amendment 5 appended to `PLAN.md`, word for word |
| `a5f32c0` | 11 | step 0: the sixth issue of the supporting input file |
| `1baf45f` | 16 | Step 1: the header of the copy `figures/src/make_figure7.py`, with the record and its script |
| `cead3a3` | 21 | Step 2: the comment in the copy `figures/src/polish_figS7.py`, with the record and its script |
| `d161de0` | 38 | Step 3: the texts, the comparison with the fifth build, and the record of the scripts that read the supporting file |
| `11999c8` | 47 | Step 4: the review copies, the review PDF, and the record of their comparison with the fifth build |
| the closing commit | the last entry | the results: this file, the command log, and the two records of Step 5 with their scripts |

The tip is the closing commit. A file cannot hold the hash of the commit that adds it: the hash is in the message for the adviser, `~/Downloads/revision_brief10a_pass5_close_for_adviser.txt`, which the script after the commit writes. The brief lists no commit for Step 5, which changes no file of the copy; its records go into the commit of the results.

## 2. The two checks

| when | `.venv/bin/python -m pytest -q` | `.venv/bin/python reproduce/validate.py` |
|---|---|---|
| before the first change (entry 3) | 195 passed | 232/232 passed, 0 failed, 0 errors |
| after the last change of a file of the copy and of its records (entry 60) | 195 passed | 232/232 passed, 0 failed, 0 errors |

Both checks run once more with this file in place, in the closing sequence of the log before the commit (the closing block of the log names the entry), and again on the tip, in the script after the commit (the message for the adviser gives the result).

## 3. Step 0: preconditions, the plan, the input file

- Entry 1: the tip is `fff6f32` on `plosone-revision`, and the tree is clean apart from the four untracked result files in `analysis/conserved_contribution/`, which are not touched.
- Amendment 5 is appended to `analysis/redteam/revision/PLAN.md` under a date line, as amendment 4 was: 25 lines added, of which the 22 lines of the block are the block of the brief word for word (entry 7). `PLAN.md` now has 1,170 lines. The commit changes that file alone.
- `~/Downloads/SUPPORTING_TEXT_PROPOSED_issue6.md` has 73,069 bytes and sha256 `f62c721cc8b958bfbd9fbcc620ef6c07b7cd6ac8dc64f1d927abfd4a74317427`, the values of the brief, and was copied byte for byte over `inputs/SUPPORTING_TEXT_PROPOSED.md`. `inputs/MAIN_TEXT_PROPOSED.md` and `inputs/S13_PUBLIC_CHANGES.csv` have the sha256 that the brief states and are the files of `fff6f32` (entry 9).
- Against the fifth issue (352 lines, 74,335 bytes) the sixth (340 lines) differs in its head (lines 5 and 7 and the list under them, 13 items before and one now) and in one character of the entry "S2 Fig (line 298): rewritten", and in nothing else.

## 4. Step 1: the header of `make_figure7.py` (stop point 7 of the fifth pass, ruled for reading 2)

The stored patch, `brief10a_pass5_part4_make_figure7.patch`, was applied with `git apply`, after `git apply --check` had ended with status 0. Nothing was typed. Record: `brief10a_pass5_close_step1_check.txt`, written by `brief10a_pass5_close_step1_check.py`.

- The working file is byte for byte what the stored patch makes of the file of the fifth build, and `git diff` against `fff6f32` is the stored patch byte for byte: one hunk, one line taken out (line 43) and two put in (lines 43 and 44). Every changed line is a line of item 7 of the header (lines 40 to 44).
- `ast.dump` of the whole tree differs in one place, the docstring of the module (4,652 characters before, 4,711 after). The tree without the docstring is the same before and after: 3,877 nodes, each of them one line later and at the same column.
- Of 4,346 tokens one differs: token 1, the string of the docstring.
- md5 `47d63619dd260dd0715047560fa9effb` before and `6992149fa71d3ff0e143879c0be1d077` after, which is the md5 that the record of Part 4 gives for the edited file and the one that the brief states.
- Of the 50 files of `figures/` (34 of them in `out/`) the script alone differs from the fifth build, and no file of `out/`. Fig 5 was not rebuilt.
- Stop point 2 was not reached.

A reading of the engineer: "the check script of Part 4 changed so far as it must be" is carried out as a copy of that script under a new name, changed in the seven ways that its header lists (a to g). The script and the record of Part 4 stay as the fifth pass committed them, so that the record of the fifth pass keeps its producer. Beyond what the step asks, the record lists the tracked files that hold a checksum of the script: three, all of the fifth pass (its command log, its results file and the record of Part 4), and none outside them.

## 5. Step 2: the comment in `polish_figS7.py` (point 19)

The comment line of `panel_stability()` (line 190) and the last sentence of item 7 of the header (lines 46 and 47) now read as the brief words them; both texts were taken from the brief by a pattern and not typed. Item 7 is wrapped again at 113 characters, the width at which the header wraps its items (entry 18: wrapped again at 113, items 1 to 5 and 7 each give their own lines; at 112 items 5 and 7 do not, at 114 items 2 and 4 do not; item 6 holds the rows of a list). Record: `brief10a_pass5_close_step2_check.txt`, written by `brief10a_pass5_close_step2_check.py`.

- Lines changed: 46, 47 and 190, and no other; the file has 232 lines before and after.
- The tree without the docstring is the same before and after, with the line and the column of every node: 1,851 nodes. The whole tree differs in the docstring alone (4,198 characters before, 4,163 after).
- Of 2,169 tokens two differ: token 3, the string of the docstring, and token 1631, the comment of line 190. No other token differs.
- `git diff` against `fff6f32`: two hunks, three lines taken out and three put in, which are those lines and no other.
- md5 `c54fdcb98c71f64892c1b71c04cac586` before (14,685 bytes) and `e56f90b72542ff5b054fe11b29f7cb1f` after (14,686 bytes).
- **Records that hold a checksum of the script as it stood: two, each in one line, both left as they are.** `analysis/redteam/revision/brief10a_pass5_s1fig_check.txt`, line 9, and `analysis/redteam/revision/RESULTS_brief10a_pass5.md`, line 268, which quotes that line of the record in its section 6. The field is the same in both: in the list "files that differ from the fourth build" of Part 5 of the fifth pass, the row `src/polish_figS7.py`, the second md5 of the row, the md5 of the script as the fifth pass left it. Both say what the script was when the fifth pass ended. The search (md5, sha1, sha256 and git blob, each whole and by its first 16, 12, 10 and 8 characters, in every tracked text file) finds no other file.
- S1 Fig was not rebuilt. Of the 50 files of `figures/` the two scripts of Steps 1 and 2 alone differ from the fifth build, and no file of `out/`. In the code of the 15 scripts of `figures/src/` nothing reads a docstring or the text of a script.
- Stop point 3 was not reached.

## 6. Step 3: the texts (point 10, row 2)

The three scripts of `text/src/` are the files of `fff6f32` and were run as in the fifth pass.

- `apply_main_text.py`: 71 entries for the manuscript, 71 passed, 0 failed (54 of the main file, 17 captions). `apply_supporting_text.py`: S1 Text 37 entries, 37 passed; S2 Text 2 entries, 2 passed. `check_revised_texts.py`: 24 checks, 0 failed. Each ended with status 0.
- `manuscript_combined.txt`: 409 lines, md5 `ee8684e72ff9a921ac9267548789e913`, the md5 that the brief expects (fifth build: `7c7e5b4e91e95b582e9859c642e62216`). It differs from the fifth build in line 340 and in no other, and on that line in one character, the 203rd: in the legend of S2 Fig "0.756" reads "0.755". The line has 438 words and 2,786 characters before and after.
- `S1_Text.txt` (md5 `4b9bb5dc2df279e01ba32a94949afd0d`), `S2_Text.txt` (md5 `9d5da1fe9b2ac8e74d5548990ac3ae83`) and `reference_map.csv` (md5 `ecf2b7b1349efff0d2083473c627c715`) are byte-identical to the fifth build and have the md5 of the brief.
- The comparison, `text/fifth_build_comparison.txt`, is written by `text/src/compare_texts_with_fifth_build.py`, new, made from the comparison script of the fifth pass: 15 checks, 0 failed. The list of changed entries is read from the supporting file alone; its one item names entry C02, the entry of the line that differs, and gives both readings of the number.
- The other files of `text/` that the rebuild changed: `manuscript_combined.diff` (the same one line), `manuscript_structure.json` (the md5 of its source), and the two apply logs with their records, which differ in the sha256 of the input file, the md5 of the manuscript and the line of each entry in the input file, 12 lower.
- **No table and no field file was rebuilt.** `brief10a_pass5_close_step3_readers.txt`, written by `brief10a_pass5_close_step3_readers.py`: of the 379 tracked scripts outside `text/src/` (the record script apart), 15 read the supporting input file. Three are builders of `tables/`: `build_S13.py` takes the footnote and the caption of S13 Table, `build_S15.py` one new section of S1 Text, `build_S16.py` the caption of S16 Table; each takes the same values from the fifth and from the sixth issue. One is the builder of the line map, which Step 4 runs. Three are comparison scripts of earlier passes in `tables/src/` and eight wrote the reports of the passes; none of these is run. No script of `fields/` or of `figures/` reads the file. Parsed, the file differs between the two issues in 73 places: the name of the file read, the count of its lines, 69 line numbers, each 12 lower, and two places that hold text, both in the one entry of the legend of S2 Fig.
- Stop point 4 was not reached.

## 7. Step 4: the review copies and the PDF

All were built as in the fifth pass, by its scripts, none of them changed. Record of the comparison with the fifth build: `brief10a_pass5_close_step4_check.txt`, written by `brief10a_pass5_close_step4_check.py`.

- The builder of the clean DOCX ended with status 0 at its first run. **No word was added to `NOT_A_GENUS`**, which holds 207 words, the same as in the fifth build; the seven files of `review/src/` are byte-identical to the fifth build. The text read back from the DOCX is character-identical to the source: 122,915 characters, 18,476 words, 167 paragraphs.
- `CellWarp_PLOSONE_manuscript_revised.docx`: of the 17 parts of the package one differs, `word/document.xml`. Of 197 paragraphs (those of the cells of Table 1 counted) one differs, paragraph 174, the caption of S2 Fig, in one character of its text; the number that holds it reads 0.756 in the fifth build and 0.755 now. Nothing else differs, in text or in the formatting of a run.
- `CellWarp_PLOSONE_manuscript_markup.docx`: of 17 parts one differs, `word/document.xml`; of 232 paragraphs one, paragraph 186, the legend of S2 Fig. Its submitted reading is the same in both builds, as is that of every paragraph; its revised reading differs in the one character. The number is now marked as a change against the submitted text: "0.756–0.901)." struck through and "0.755–0.901)." underlined (runs struck through 413 in the fifth build and 414 now, underlined 476 and 477).
- `line_map.csv`: 117 rows and 11 columns in both builds; 57 cells differ, all in the column `input_line`: the line in the input file of the 57 rows of the supporting input file, each 12 lower. No other cell differs.
- `table1_widths_check.txt` and `review_pdf_check.txt` are byte-identical to the fifth build; the report of the builder differs in the one line that holds the md5 of its source.
- `CellWarp_PLOSONE_review_revised.pdf`: 38 pages and 657,429 bytes, as in the fifth build; its check passes. The ten figure pages, pages 29 to 38, are those of the fifth build pixel for pixel at 150 dpi. Of the 28 text pages one differs, page 24: one word of its 667 ("0.756–0.901)." became "0.755–0.901).") and 75 of its 2,103,750 pixels, all in a rectangle of 3.8 by 6.2 pt at that word.
- The second reading of the two copies prints the same 8 lines as in the fifth pass.

## 8. Step 5: the two things to confirm

Record: `brief10a_pass5_close_step5_confirm.txt`, written by `brief10a_pass5_close_step5_confirm.py`. No analysis is run: stored files are read.

1. **Both numbers of the legend are the stored values at three decimals.** In `output/validation/pca_sensitivity/pca_sensitivity_results.json`, field `spearman_rho_vs_reference`, the value at k = 10 is 0.7554621848739497, which is 0.755; the largest value, the reference apart, is that of k = 50, 0.900560224089636, which is 0.901 (k = 20: 0.8490196078431372). A second stored file of the same runs, `output/phase2/diagnostics/pca_sensitivity/pca_sensitivity_results.json`, holds the same four numbers.
   **For that quantity "0.756" stands nowhere.** As a number it stands nowhere at all in the three revised texts and in the 10 files of `fields/`, the declarations among them. In the 49 files of `tables/` it stands in 7 places, which are three values of other quantities, each tied by the record to a stored source of its own: the false-discovery q of row T48 of S13 Table (stored 0.7561147998119533 in `output/mechanistic/ppi_centrality/ppi_centrality_results.json`; the note of the row in the workbook and in `tables/src/s13_public_text.csv`), and two bounds of intervals in S16 Table (the lower bootstrap bound of the basal ganglia row "human-marmoset vs macaque-marmoset", stored 0.756, and the lower Fisher bound of the adjusted correlation of the cortex row "human-rhesus vs chimp-rhesus", stored 0.7560499366253677; each in `S16_Table.csv` and in its record in `table_values.json`). No cell of a workbook of `tables/` holds the stored correlation itself, and no row of S13 Table and no record of `table_values.json` takes it. The figure as built (`figures/out/S2_Fig.pdf`, read, not rebuilt) prints neither 0.756 nor 0.755.
2. **The words are as many as in the fifth build**, split on blanks: the manuscript file 18,726, S1 Text 9,424, S2 Text 990; the abstract has 300. **The checklist of stale values gives the counts of the fifth pass**: 75 gone, 1 still present, 14 not in a file of this build. It was written under a name of its own, `stale_checklist_brief10a_pass5_close.csv`, by `brief10a_pass5_close_stale_checklist.py`, which runs the checklist script of the first pass unchanged, and is byte-identical to the record of the fifth pass.

## 9. The md5 values, fifth build and now

| file | fifth build | now |
|---|---|---|
| `figures/src/make_figure7.py` | `47d63619dd260dd0715047560fa9effb` | `6992149fa71d3ff0e143879c0be1d077` |
| `figures/src/polish_figS7.py` | `c54fdcb98c71f64892c1b71c04cac586` | `e56f90b72542ff5b054fe11b29f7cb1f` |
| `text/manuscript_combined.txt` | `7c7e5b4e91e95b582e9859c642e62216` | `ee8684e72ff9a921ac9267548789e913` |
| `text/S1_Text.txt` | `4b9bb5dc2df279e01ba32a94949afd0d` | the same |
| `text/S2_Text.txt` | `9d5da1fe9b2ac8e74d5548990ac3ae83` | the same |
| `text/reference_map.csv` | `ecf2b7b1349efff0d2083473c627c715` | the same |
| `review/CellWarp_PLOSONE_manuscript_revised.docx` | `593fecaf7e0a393b6a48814fa97c0c9b` | `46d70bb704051d70058cacf77c20aae7` |
| `review/CellWarp_PLOSONE_manuscript_markup.docx` | `b3542775038da7f3ff776c0134c715f2` | `6d4581582271470abcab5e05049f0585` |
| `review/CellWarp_PLOSONE_review_revised.pdf` | `ebb279d0001f415f129f666f65609c48` | `508ef8e2a133148161fbb61b1074a2cc` |
| `review/line_map.csv` | `3b259a4419da8778be4b4724697fdc0c` | `f5df1c73eb4c8b6713755d3318253830` |
| `review/build_manuscript_docx_review.report.txt` | `5edf55cfb2523d30c50eeac774df46b2` | `908f306e59807c954217612bd94562cf` |

## 10. What went wrong and was put right, and what the adviser may want to know

- The first run of the check of Step 4 (entry 45) and the first run of the confirmation of Step 5 (entry 50) each ended with status 1, on a rule of the script itself and not on the files. The first held the paragraph that differs to begin with the label of the caption, and in the marked-up copy the title of a caption and its legend are two paragraphs (corrected in entry 46). The second asked that 0.756 stand nowhere at all, where the brief asks it for that quantity; it found the 7 places of section 8, and the script now ties each to its stored source (entry 54). Neither is a stop point.
- Entry 36 names a wrong entry for a list that it compares (26 for 23) and its marks do not do what its last line says; entry 37 says so and makes the comparison again.
- In six entries (19, 32, 42, 49, 51 and 55) a status printed after a pipe into `cut` is that of `cut` and says nothing of the `diff` or the `grep` before it. Two comparisons had leaned on it and were made again without a pipe in entry 62: the second reading of Step 4 and the checklist of stale values are each byte-identical to those of the fifth pass.
- The record of Step 3, item 4, was written three times (entries 30, 31 and 35), each run with status 0: the script was widened and a fifth part added before the commit.
- The records of Steps 3, 4 and 5 are more than the brief asks for ("the records of Steps 1 and 2"); they hold what sections 6 to 8 state, and they are in the zip beside the files that the brief lists.
- `review/build_manuscript_docx_review.report.txt` holds the path of the home folder in three lines, as it does in the fifth build and in the builds before it, because the builder prints the full path of its files. It is a file of `review/`, the whole of which the brief asks for, and so it is in the zip; no other file of `text/` or of `review/` holds that path.
- Entry 73, a look before the close, holds the name of the other clone (`~/cellwarp`) inside the pattern of a search: an inline script that looks, in the scripts that the step started, for lines that build a path from the home folder, and finds none. No command ran in that folder and nothing was read there; the closing block of the log says where the name stands.
- The scratch scripts of the close (the second reading of this file, the transcript audit, the builder of the closing block of the log) were tried after this file was written. Where a trial printed a finding or ended with a status other than 0, the closing block of the log names the entry and says what it was.
- As ruled, nothing was done for point 17, row 2, and the word "analysed" in Section 7 of the declarations is left as it is.
