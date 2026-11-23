# TO_CONFIRM_brief10a_pass3.md

Paper PONE-D-26-42571, major revision. Brief 10A, third pass, Part 6, 2026-11-22. Written by `analysis/redteam/revision/brief10a_pass3_to_confirm.py`; nothing here is typed by hand. The points are those at the end of the third issue of `MAIN_TEXT_PROPOSED.md` (4), in the words of that file, and the three items of Part 6 of the third-pass brief. The 14 points of the supporting file were confirmed in the second build (`TO_CONFIRM_brief10a_pass2.md`) and are not confirmed again, as the brief says.

No analysis was run. Each value is read from a text or a table of this build, from the second build (commit `1f498e2`) or from a file of the record. Nothing in the texts was changed for a point.

One verdict for each row: a point with several parts holds only if every part holds; it does not hold if any part does not hold; otherwise it cannot be told. The notes under each table give the parts.

| | rows | holds | does not hold | cannot tell |
|---|---|---|---|---|
| the 4 points of the main input file | 4 | 4 | 0 | 0 |
| item 1: footnote item 8 of S13 Table | 1 | 1 | 0 | 0 |
| item 2: the notes of T209 to T213 | 5 | 5 | 0 | 0 |
| all rows with a verdict | 10 | 10 | 0 | 0 |
| item 3: places seen while building, reported | 1 | | | |

## MAIN_TEXT_PROPOSED.md (third issue), 'To confirm when the review copy is built'

| n | the point | verdict | the file and field or line that shows it | value |
|---|---|---|---|---|
| 1 | The wording: the string "not reproducible" stands nowhere in the revised manuscript, in S1 Text or in S2 Text. The six places named under "Changed since the second issue" read as given there. | **holds** | revision/text/manuscript_combined.txt, S1_Text.txt, S2_Text.txt; inputs/MAIN_TEXT_PROPOSED.md, section 'Changed since the second issue' | the string stands 0 times in the three files; 6 of 6 places read as given |
| 2 | The references: the list has 38 entries, numbered in order of first citation. `[ref C]` is 35 and `[ref D]` is 36; Benjamini and Hochberg is 37 and Qu et al. is 38; no other number differs from the second build. Every number from 1 to 38 is cited at least once and no bracket holds a number above 38. | **holds** | revision/text/manuscript_combined.txt (the list and every bracket); revision/text/reference_map.csv, against the map at 1f498e2 | 38 entries; ref C is 35, ref D is 36; Benjamini is 37, Qu is 38; cited 1 to 38 |
| 3 | Nothing else: apart from the six places, the sentence at M154, the brackets that take a new number and the reference list, the revised manuscript is that of the second build, character for character. | **holds** | revision/text/manuscript_combined.txt, against the file at 1f498e2, line by line; revision/text/second_build_comparison.txt | 9 lines differ before the list: 6 in the agreed words, 3 in brackets only; the list; nothing after it |
| 4 | Abstract: still 300 words; title and short title unchanged. | **holds** | revision/text/manuscript_combined.txt, lines 6, 8 and 22, against the same lines at 1f498e2 | abstract 300 words; title 113 characters; short title line 103 characters; each equal to the second build: True |

Notes.
- Point 1. Holds: the string 'not reproducible' stands 0 times in the revised manuscript; 0 times in S1 Text; 0 times in S2 Text
- Point 1, further. Holds: the 6 places named under 'Changed since the second issue' (the point says six) read as given there: item 1, M35, revised line 35: "does not reproduce across atlases"; item 2, M89, revised line 93: "but do not reproduce across atlases"; item 3, M91, revised line 95: "Across atlases the ranking does not reproduce."; item 4, M93, revised line 97: "but do not reproduce across atlases"; item 5, M110, revised line 128: "and does not reproduce across atlases"; item 6, M126, revised line 146: "does not reproduce across atlases"
- Point 2. Holds: the list has 38 entries, numbered 1 to 38 (lines 254 to 328)
- Point 2, further. Holds: the order of first citation in the revised text, the list left out, is 1 to 38 without a gap: True
- Point 2, further. Holds: the reference map: ref C is 35 (first cited on line 176); ref D is 36 (first cited on line 176)
- Point 2, further. Holds: the entries that the point names: 37 begins 'Benjamini Y, Hochberg Y.'; 38 begins 'Qu J, Yang F,'
- Point 2, further. Holds: against the reference map of the second build: rows whose new number differs: old 31, 35 to 37; old 35, 36 to 38; new rows: ref C, ref D; every other row of the 38 has the number it had
- Point 2, further. Holds: numbers cited in brackets, the list left out: 38 distinct, the smallest 1 and the largest 38; every number from 1 to 38 is among them: True
- Point 3. Holds: before the reference list the two builds have the same lines but 9: 35, 93, 95, 97, 128, 146, 176, 216, 234
- Point 3, further. Holds: 6 of them differ in the agreed words and in nothing else (one pair of the input file, applied once to the line of the second build, gives the line of this build): lines 35, 93, 95, 97, 128, 146; the six places stand on lines 35, 93, 95, 97, 128, 146
- Point 3, further. Holds: the sentence at M154 is on line 176; with its citation brackets taken out it is the line of the second build, word for word: True
- Point 3, further. Holds: the other lines that differ, 216, 234, differ only in brackets that take a new number (35 becomes 37; 36 becomes 38)
- Point 3, further. Holds: the reference list: every entry of the second build stands with its text, with its number or with the new number the map gives it; the entries that are new are 35, 36
- Point 3, further. Holds: after the reference list the 81 lines are those of the second build, each 4 lines further down
- Point 4. Holds: the abstract (line 22) has 300 words; the point says 300
- Point 4, further. Holds: title (line 6), short title (line 8) and abstract are those of the second build, character for character: True
- Point 4, further. Holds: fields/ABSTRACT.txt holds the same abstract by its count of words ([300]), and the file is byte-identical to that of the second build: True

## Item 1 of the brief: S13 Table, footnote item 8

| n | the statement | verdict | the file and field or line that shows it | value |
|---|---|---|---|---|
| 1 | S13 Table, footnote item 8: that the three values it names for an entry added in revision ("Post hoc", "Post hoc in part", a dash) are all the values the Status column holds for the 155 entries, and that "Post hoc in part" stands for T108 and T109 only. | **holds** | tables/S13_Table.xlsx, sheet 'S13 Table', columns Status and Status in revision; inputs/SUPPORTING_TEXT_PROPOSED.md, footnote item 8 | 155 entries added in revision: Post hoc 92; Post hoc in part 2; — 61 |

Notes.
- Point 1. Holds: item 8 names for an entry added in revision: "Post hoc", "Post hoc in part" and a dash; the Status column holds for the 155 entries: Post hoc 92; Post hoc in part 2; — 61
- Point 1, further. Holds: the second value it names, "Post hoc in part", stands for T108 and T109; the item names T108 and T109
- Point 1, further. Holds: no cell of Status or Figure/Table is empty in the 219 rows of the table
- Point 1, further. The sentence of item 8: Status is the design status given in the submitted inventory; an entry added in revision shows "Post hoc" where the test was added after submission, "Post hoc in part" for the two sweeps over the number of groups of which some values were run after submission (T108 and T109), and a dash where it belonged to the submitted analyses and had not been inventoried.

## Item 2 of the brief: the notes of T209 to T213, against item 3 of TO_CONFIRM_brief10a_pass2.md

| n | the row | verdict | the file and field or line that shows it | value |
|---|---|---|---|---|
| 1 | T209: the note against the row of item 3 of TO_CONFIRM_brief10a_pass2.md. | **holds** | tables/S13_Table.xlsx, Note of T209; TO_CONFIRM_brief10a_pass2.md, item 3, row T209 | values converted from the matrix as distributed |
| 2 | T210: the note against the row of item 3 of TO_CONFIRM_brief10a_pass2.md. | **holds** | tables/S13_Table.xlsx, Note of T210; TO_CONFIRM_brief10a_pass2.md, item 3, row T210 | values converted from the matrix as distributed |
| 3 | T211: the note against the row of item 3 of TO_CONFIRM_brief10a_pass2.md. | **holds** | tables/S13_Table.xlsx, Note of T211; TO_CONFIRM_brief10a_pass2.md, item 3, row T211 | values converted from the matrix as distributed |
| 4 | T212: the note against the row of item 3 of TO_CONFIRM_brief10a_pass2.md. | **holds** | tables/S13_Table.xlsx, Note of T212; TO_CONFIRM_brief10a_pass2.md, item 3, row T212 | the stored values of the matrix as distributed and values converted from them |
| 5 | T213: the note against the row of item 3 of TO_CONFIRM_brief10a_pass2.md. | **holds** | tables/S13_Table.xlsx, Note of T213; TO_CONFIRM_brief10a_pass2.md, item 3, row T213 | the stored values of the matrix as distributed and values converted from them |

Notes.
- Point 1. Holds: item 3 of TO_CONFIRM_brief10a_pass2.md, row T209: holds; found there: on the matrix as distributed: values converted from it (log1p CP10K by the conversion of the gate's assumption A4); not on the recovered counts
- Point 1, further. Holds: the note now names values converted from the matrix as distributed; the finding of the second pass was values converted from the matrix as distributed
- Point 1, further. Holds: against the note of the second build the note differs in one place: '' became 'values converted from '; the 81 characters before it and the 60 after it are the same
- Point 1, further. The note now in S13 Table: Not presented elsewhere in this paper. Its basal-ganglia values were computed on values converted from the matrix as distributed, before the counts were recovered.
- Point 2. Holds: item 3 of TO_CONFIRM_brief10a_pass2.md, row T210: holds; found there: on the matrix as distributed: values converted from it; not on the recovered counts
- Point 2, further. Holds: the note now names values converted from the matrix as distributed; the finding of the second pass was values converted from the matrix as distributed
- Point 2, further. Holds: against the note of the second build the note differs in one place: '' became 'values converted from '; the 81 characters before it and the 60 after it are the same
- Point 2, further. The note now in S13 Table: Not presented elsewhere in this paper. Its basal-ganglia values were computed on values converted from the matrix as distributed, before the counts were recovered.
- Point 3. Holds: item 3 of TO_CONFIRM_brief10a_pass2.md, row T211: holds; found there: on the matrix as distributed: values converted from it; not on the recovered counts
- Point 3, further. Holds: the note now names values converted from the matrix as distributed; the finding of the second pass was values converted from the matrix as distributed
- Point 3, further. Holds: against the note of the second build the note differs in one place: '' became 'values converted from '; the 81 characters before it and the 60 after it are the same
- Point 3, further. The note now in S13 Table: Not presented elsewhere in this paper. Its basal-ganglia values were computed on values converted from the matrix as distributed, before the counts were recovered.
- Point 4. Holds: item 3 of TO_CONFIRM_brief10a_pass2.md, row T212: holds; found there: on the matrix as distributed: both: the stored values themselves and values converted from them; not on the recovered counts
- Point 4, further. Holds: the note now names the stored values of the matrix as distributed and values converted from them; the finding of the second pass was the stored values of the matrix as distributed and values converted from them
- Point 4, further. Holds: against the note of the second build the note differs in one place: 'matrix as distributed' became 'stored values of the matrix as distributed and on values converted from them'; the 94 characters before it and the 35 after it are the same
- Point 4, further. The note now in S13 Table: Not presented elsewhere in this paper. It checks the analysis code against the deposit on the stored values of the matrix as distributed and on values converted from them, before the counts were recovered.
- Point 5. Holds: item 3 of TO_CONFIRM_brief10a_pass2.md, row T213: holds; found there: on the matrix as distributed: both: the stored values themselves (the series in log2) and values converted from them (the series in log1p CP10K); not on the recovered counts
- Point 5, further. Holds: the note now names the stored values of the matrix as distributed and values converted from them; the finding of the second pass was the stored values of the matrix as distributed and values converted from them
- Point 5, further. Holds: against the note of the second build the note differs in one place: 'matrix as distributed' became 'stored values of the matrix as distributed and on values converted from them'; the 174 characters before it and the 35 after it are the same
- Point 5, further. The note now in S13 Table: Counts the configuration test of each pair fit, 13 pairs × 4 series; none is a family row. Not presented elsewhere in this paper; its basal-ganglia fits were computed on the stored values of the matrix as distributed and on values converted from them, before the counts were recovered.

## Item 3 of the brief: places seen while building that read wrong and are not in an input file

Looked for: the string of point 1 of the main list, "not reproducible", in every file of `docs/submission/plosone/revision/` that holds text, the input files apart (111 files: texts, tables, fields, the figure PDFs of brief 9, scripts and records; the two DOCX files are built from the texts). It stands in 3 of them: `text/check_revised_texts.log` (once); `text/manuscript_combined.diff` (once); `text/second_build_comparison.txt` (17 times). These are the log of the check that names it, the diff against the submitted text, in a line that the revision removes, and the record of the comparison with the second build, which quotes both wordings. In the paper nothing was seen that reads wrong. Reported, not fixed:

| n | the place | where | what was seen |
|---|---|---|---|
| 1 | a record of the second pass that is no longer current | tables/first_build_comparison.csv | Its line for S13_Table.xlsx gives 074f5f4d63bda90d4d8f41a5999c6f09 under 'md5_now'; that is the workbook of the second build, and the workbook is now 9a1be5f06b515754aacfe04247b8d15b. The file is the record of the second pass and was not written again; the record of this pass is tables/second_build_comparison.csv. It is not part of the paper. |

## The checklist of stale values, run once more

`census_stale_values.csv` over the revised texts and the tables of the third build (`brief10a_pass3_stale_checklist.py`, which runs the script of the first pass unchanged; `stale_checklist_brief10a_pass3.csv`).

| gone | still present | not in a file of this build |
|---|---|---|
| 75 | 1 | 14 |

- The verdict of every line is that of the second pass: True. 12 lines differ from the record of the second pass, in the cell `place` only: the line number of a place in the revised manuscript, now 4 lines further down.
- Still present: C013 (T49), docs/submission/plosone/revision/tables/S1_Table.xlsx, sheet 'Biological Predictors', row 14 (Chromatin conservation): the printed value +0.0583; the row holds 0.0583, 0.7395, 35. The cell agrees with the closed inventory as it now is (T49 = 0.058263); the checklist was written when the inventory held -0.058263

## The number trace over the fences that differ from the second issue

`brief10a_pass3_number_trace.py`, `number_trace_brief10a_pass3.csv`. The brief says that the fences that differ from the second issue bring in no number other than citation numbers. **The trace agrees.** Entries whose text differs from the second build: 9 (M05, M20, M21, M22, M30, M34, M39, M45, M50). Numbers in them that the second build did not have, whole numbers below 100 left out as in the earlier passes: 0; numbers of the second build no longer in them: 0.

- M39 (line 176): citation numbers now and not in the second build [36, 37]; then and not now none; the text without its brackets is the same: True.
- M45 (line 216): citation numbers now and not in the second build [37]; then and not now [35]; the text without its brackets is the same: True.
- M50 (line 234): citation numbers now and not in the second build [38]; then and not now [36]; the text without its brackets is the same: True.
- These lists compare the numbers an entry cites, not their places. In M39 the number 35 is cited in both builds, but not by the same reference: the reference that had it in the second build is now 37, and the number now belongs to a new reference. `docs/submission/plosone/revision/text/second_build_comparison.txt` gives every bracket of these lines by its place in the sentence.
- M05, M20, M21, M22, M30, M34: the wording changes; no citation number and no other number differs.
- The reference list is not an entry of the trace. Its new entry 35 (Kuleshov MV, Jones ...) holds these words with a digit: 2016 2016;44: W90–W97. doi:10.1093/nar/gkw377. They are the year, the volume, the pages and the DOI of a paper, not results.
- The reference list is not an entry of the trace. Its new entry 36 (Milacic M, Beavers ...) holds these words with a digit: 2024. 2024;52: D672–D678. doi:10.1093/nar/gkad1025. They are the year, the volume, the pages and the DOI of a paper, not results.
