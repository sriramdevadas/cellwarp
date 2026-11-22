# RESULTS_brief10a_pass2.md

Paper PONE-D-26-42571, major revision. Engineer brief 10A, second pass: the review copy rebuilt from the second issue of the input files. 2026-11-22. Assembled by `analysis/redteam/revision/brief10a_pass2_results.py` from the records of the build; the numbers are read, not typed. The first build is the state of commit `a2f344a`.

Nothing became canonical. No submitted or deposited file, pin, check, canonical builder or figure file was changed, no analysis was run and no number of the closed inventory changed. **No stop point of the brief was reached.** When this file was assembled, 53 tracked files differed from the first build (this file, the notes, this script and the command log were not yet tracked): none outside `analysis/redteam/revision/` and `docs/submission/plosone/revision/`, none under `figures/`, and not the closed inventory.

The plan amendment was committed alone before any other file was written (`e6b7f9b`), then the three input files alone (`41ce752`): `MAIN_TEXT_PROPOSED.md` 92,426 bytes, sha256 `4e7efec2e66c3926e3e06c0f45a392b69a5cb722e6aa2f5bfaefd73a5464f0cc`; `SUPPORTING_TEXT_PROPOSED.md` 69,092 bytes, sha256 `cbbb9f55828254b5c0cab8966d786acfc2b0fad4e2c11b0104fa4dd2b29699bc`; `S13_PUBLIC_CHANGES.csv` 9,799 bytes, sha256 `6983015c986482f4f2fd6dbd77561e963022a1b670fd3d1bf2367e4ea65efbc3`. These are the sizes and the sums of the table in the brief; a logged command compared them with it.

## 1. The text files: entries applied

| file of the build | entries | applied | failed | strings | lines | lines that differ from the first build | md5 |
|---|---|---|---|---|---|---|---|
| `text/manuscript_combined.txt`, main text | 51 (4 line, 1 titlepage, 21 whole, 18 fragments, 6 after, 1 unchanged) | 51 | 0 | 36 | 405 | 16 (108, 110, 172, 176, 188, 194, 202, 210, 234, 333, 363, 375, 390, 393, 396, 402) | `2839d79ddb9248d4d588cc25ebf65e51` |
| the same file, supporting captions | 15 (7 changes, 6 rewrite, 1 none, 1 new_captions) | 15 | 0 | 17 | | | |
| `text/S1_Text.txt` | 36 (19 rewrite, 8 changes, 9 new_section) | 36 | 0 | 9 | 148 | 7 (52, 62, 88, 120, 128, 132, 136) | `0becfc178f796eb38a50ea12cada862a` |
| `text/S2_Text.txt` | 2 (2 changes) | 2 | 0 | 3 | 17 | none: the same file | `9d5da1fe9b2ac8e74d5548990ac3ae83` |

- No string failed: every OLD string of the main input file (36, in 18 entries that replace fragments) and every `Submitted` string of the supporting input file was found exactly once in the submitted text before anything was written. The parser and the two apply scripts are those of the first build, unchanged.
- The checks of the main-text script (12, none failed): (1) no em dash; (2) no '[ref' left; (3) every reference of the list is cited at least once; (4) every citation is in the list; (5) first citations are in ascending order, 1 to 36; (6) the reference list is numbered 1 to 36 in order; (7) TAB only in table rows; '#' at the start of a line only on the two markers; (8) no line with leading or trailing blanks; (9) no double space in any line; (10) no run of three empty lines; (11) an inserted or replaced paragraph is separated from the one before by an empty line; (12) the phrase of the caption rule no longer stands in a supporting caption.
- The second reading (`text/src/check_revised_texts.py`): 23 checks, 0 failed. The first build had 17 checks; the 6 new ones, two for each file, are of square brackets that an entry brought in and of em dashes:
  - pass: manuscript_combined.txt: no square bracket that an entry brought in is left (a placeholder) (brackets that are not citations and stand in the submitted file too: [A] x3, [B] x3, [Preprint] x2, [human] x1, [mouse] x1)
  - pass: manuscript_combined.txt: no em dash (0 found)
  - pass: S1_Text.txt: no square bracket that an entry brought in is left (a placeholder) (brackets that are not citations and stand in the submitted file too: none)
  - pass: S1_Text.txt: no em dash brought in by an entry (6 in the file, at lines [7, 27, 52, 106], each with the words around it as in the submitted file (which has 12))
  - pass: S2_Text.txt: no square bracket that an entry brought in is left (a placeholder) (brackets that are not citations and stand in the submitted file too: none)
  - pass: S2_Text.txt: no em dash brought in by an entry (0 in the file, at lines [], each with the words around it as in the submitted file (which has 0))
- So no square-bracketed placeholder is left in any of the three files. The manuscript has no em dash; S1 Text has 6, each in words that stand as submitted.
- The three `.diff` files against the submitted texts and the logs of `text/` are those of this build.

## 2. The reference map

**The map did not change**: `text/reference_map.csv` is byte-identical to that of the first build (True). References: 36 in the submitted list; [29, 30] removed; 2 added; 36 in the revised list; 38 citation brackets rewritten. 1 to 14 unchanged; 15 to 17; 16 to 18; 17 to 19; 18 to 20; 19 to 21; 20 to 22; 21 to 27; 22 to 28; 23 to 29; 24 to 30; 25 to 31; 26 to 32; 27 to 33; 28 to 34; 31 to 35; 32 to 23; 33 to 24; 34 to 26; 35 to 36; 36 to 25; ref A is 15 and ref B is 16; 29 and 30 removed. Reference 2 is first cited on line 35 (Introduction). The first build cites it on line 35 only; the second issue adds 3 citations, on lines 210 (Materials and methods), 234 (Materials and methods), 393 (Supporting information), all after the first one, so the order of first citation is the same.

## 3. The tables

Five tables change, as the brief rules. Every other file of `tables/` is byte-identical to the first build (`tables/first_build_comparison.csv`, written by `tables/src/compare_with_first_build.py`, which also checks that nothing changed in the five beyond what is ruled).

| table | what changed |
|---|---|
| S10 | 43 rows, 12 columns; cells filled that were empty: n_within_group_relabelings 20, log10_n_within_group_relabelings 1; other cells changed: 0 |
| S13 | 219 rows, 18 columns; cells changed on sheet 1: 332 (Description 8, Figure/Table 156, Note 8, Statistic 2, Status 155, Value 3), the 332 cells the changes file names: True; empty cells of Status and Figure/Table: 0; sheet 2: 12 lines (first build 10), of which 9 stand as in the first build |
| S15 | 24 rows, 14 columns; empty cells of the bootstrap interval that now hold the dash: 8; other cells changed: 0; empty cells left: 0 |
| S16 | 78 rows, 22 columns; the column measure renamed in every row (procrustes_residual to 'Procrustes residual'; pearson_dist to 'raw correlation distance'; spearman_dist to 'rank-correlation distance'; euclidean to 'Euclidean distance'; pearson_dist_genestd to 'gene-standardized correlation distance'; pearson_dist_specificity to 'specificity distance'); other cells changed: 0 |
| S17 | 15 rows, 12 columns (first build 13); column dropped: prenatal_share_of_cells_used, empty in every row of the first build: True; other cells changed: 0 |

- S10, rule 1 of the amendment (`tables/S10_Table_rule1_check.csv`): the number of within-group relabelings is written for the 42 rows that show group sizes, as the product of the factorials of the sizes by exact integer arithmetic. It equals the stored number in 22 of the 22 rows for which a result file stores one, and its logarithm equals the stored logarithm in 42 of 42 comparisons (40 sweep rows, and the K = 1 anchor against 2 result files; largest difference 3.6e-15). One row has no stored value, 'Lineage (5 blocks, anchor)'; its number and its logarithm are written from its sizes. No row differs, so stop point 4 was not reached.
- S16: the names are taken from `build_S15.py` (`measure_labels`), which reads them from the sentence of section 16 of S1 Text. One more change in `build_S16.py` was needed by the second issue: its caption of S16 Table sets a parenthesis between the label "Cortex" and its colon, and the script reads the two atlas labels from the caption.

| file byte-identical to the first build | md5 in the first build | md5 now |
|---|---|---|
| `S11_Table.csv` | `18ccbdd76d18a25e2c86e7157f6789b0` | `18ccbdd76d18a25e2c86e7157f6789b0` |
| `S12_Table.csv` | `1a208d4e44f2854a2c104bd78d039b59` | `1a208d4e44f2854a2c104bd78d039b59` |
| `S14_Table.csv` | `ebf7ea74d9d961b59861872e3296fedf` | `ebf7ea74d9d961b59861872e3296fedf` |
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

`tables/table_values.json`: 5,861 values (first build 5,530). The 354 cells that the first build left empty are all gone: S10 Table 21 filled by rule 1; S13 Table 310 filled from the adviser's file; S15 Table 8 now the dash; S17 Table 15 dropped with their column. No cell is listed as empty now (0).

## 4. S13 Table

- The changes file: `inputs/S13_PUBLIC_CHANGES.csv` has 335 rows; every row was checked before any was applied, **all 335 applied as stated**, and 332 cells of the table changed (2 cells are named by more than one row: Value of T209, 2 rows; Value of T210, 3 rows). By column and form: Description, once: 8; Figure/Table, old empty: 155; Figure/Table, whole cell: 1; Note, old empty: 6; Note, whole cell: 2; Statistic, every occurrence: 1; Statistic, once: 1; Status, old empty: 155; Value, every occurrence: 5; Value, once: 1. Record: `tables/src/s13_public_changes_applied.csv`. Stop point 3 was not reached.
- Rule 2 of the amendment: Status was written for 155 entries, and they are the 155 entries that the closed table marks as new (column `status` of `s13_inventory_closed_v2.csv`): Post hoc 92; Post hoc in part 2; — 61. Checked here against the Label of the closed table by the rule of the amendment: 0 differ.
- Where the wording is kept: the changes were applied to the two wording files of `tables/src/` (`apply_s13_public_changes.py`), which stay the one source that `build_S13.py` reads. `s13_public_text_other_cells.csv` now has 329 rows (first build 14); the 315 new rows by column: Figure/Table 156; Status 155; statistic 2; value 2. It thus also holds Status and Figure/Table, two columns that the closed table does not have. Both files are sent back as they now stand.
- The numeric check (`s13_compare_numeric.py`, exit 0): rows compared: 219; cells that hold a number: 756; differences: 0
- The wording check (`s13_public_check.py`, exit 0): text cells checked: 3235 (all columns but Source file and Source field, and the second sheet); cells with a listed item: 0
- Empty cells of Status and Figure/Table: none (0). The second sheet holds the title, the caption and the 9 footnote items of the second-issue supporting file, each word for word. The file rebuilds to the same bytes (md5 `074f5f4d63bda90d4d8f41a5999c6f09`).
- The notes of T209 to T213 were applied as the changes file gives them: the statement they rest on holds for each of the five rows (item 3 of `TO_CONFIRM_brief10a_pass2.md`).

## 5. The declarations

`fields/declarations_revised.txt` is rebuilt from `docs/declarations.txt` (of which `fields/declarations_submitted.txt` is a byte copy: True). Of the 7 rows of the first brief, 6 are applied as before and 1 is left, as that brief said; **the 3 rows of this brief are applied, each entry found exactly once** (3 applied, 0 not applied). The rows are read from `fields/src/da_entries_from_brief_pass2.md`, cut from the pasted brief by a logged command. Stop point 5 was not reached.

```text
checked      the Census version of the Andrews entry (2025-11-08) is the version that rv8_andrews_rebuild.py opened, as its result file records it
applied      row 1 of the table of the first brief (`- Andrews et al. (2024): GEO GSE240429.`): named in full, found once; 1 lines became 2 (1 entry)
applied      row 2 of the table of the first brief (The entry that begins `- Pooled human comparison set:` and ends `data/replication/pan_c...): named by its first and last words, found once; 4 lines became 7 (2 entries)
applied      row 3 of the table of the first brief (The entry that begins `- CellMarker 2.0` and ends `(Fig 5).`): named by its first and last words, found once; 6 lines became 8 (1 entry)
applied      row 4 of the table of the first brief ((new entry, after the CellMarker entry)): one entry of 4 lines inserted after the entry that begins '- CellMarker'
left         row 5 of the table of the first brief (The entry that begins `- MSigDB, supplying the niche-adaptation gene sets`): found once (lines 91 to 92 of the submitted file); the brief says not to rewrite it
applied      row 6 of the table of the first brief (The entry that begins `- ChEMBL and DrugBank` and ends `See DATA_SOURCES.md.`): named by its first and last words, found once; 5 lines became 0 (removed)
applied      row 7 of the table of the first brief ((new sentence, at the end of the Deposits block)): 3 lines added after the last entry of the Deposits block
applied      row 1 of the table of the second pass (The entry that begins `- MSigDB, supplying the niche-adaptation gene sets` and ends `ht...): named by its first and last words, found once; 2 lines became 8 (1 entry)
applied      row 2 of the table of the second pass ((new entry, after the entry that begins `- Pan-Census replication:`)): one entry of 6 lines inserted after the entry that begins '- Pan-Census replication:'
applied      row 3 of the table of the second pass (In the CellMarker entry as revised, the words `are in Materials and Methods.`): the words found once in the entry that begins '- CellMarker'; 8 lines became 8
added        section 8 at the end: full title (113 characters), short title (90 characters) and abstract (300 words), read from the revised manuscript
```

The row of the first brief that left the MSigDB entry is still reported as left; the first row of the second pass then rewrites that entry. Title, short title and abstract are unchanged: section 8 of the file equals that of the first build (True), and `fields/ABSTRACT.txt` is the same file (True; 300 words).

## 6. The review copies

| file of `review/` | what was rebuilt |
|---|---|
| `CellWarp_PLOSONE_manuscript_revised.docx` | by the builder copy from the new text (md5 of the source: `2839d79ddb9248d4d588cc25ebf65e51`); paragraphs, all and without the level 1 headings: 165 / 157; the text read back from the file is character-identical to the source: True (133,767 characters, 20,249 words) |
| `src/build_manuscript_docx_review.py` | one change named in its header as change 10, the column widths of Table 1; and one word added to its list of words that are not a genus (change 9), for the pair "Reactome pathways" that the second issue brings in. `src/build_manuscript_docx_review.diff` is the difference from the canonical builder (798 changed lines in 38 places); the canonical builder is not changed |
| `CellWarp_PLOSONE_manuscript_markup.docx` | by `src/build_markup_docx.py`, unchanged; 200 paragraphs; 2,482 words struck through, 7,823 underlined |
| `line_map.csv` | by `src/build_line_map.py`, unchanged; 113 rows: 104 for the entries of the two input files and 9 for the reference block and the phrase rule |
| `table1_widths_check.txt`, `src/check_table_widths.py` | new: the measurement behind the widths |

**The widths of Table 1**, in inches: 0.85, 0.90, 0.70, 1.10, 1.30, 1.15; together 6.00, the text block 6.00; fixed layout. In the first build each column was 1.00 in and the table was left to the automatic fit; "standardized" in bold is 66.7 pt wide and such a cell has 61.2 pt of room, which is the break the adviser saw. The page is 8.50 in wide with side margins of 1.25 in and 1.25 in (the builder copy does not change the page setup of the canonical builder), so the text block is 6.00 in, and the six widths, 6.00 in together, fill it.

```text
file: review/CellWarp_PLOSONE_manuscript_revised.docx; body text Times New Roman 12 pt; fonts measured: Times New Roman.ttf, Times New Roman Bold.ttf

table 1: 5 rows, 6 columns; table style 'TableGrid', cell margins 5.4 pt left and 5.4 pt right; layout fixed: True
  column  width (in)  room (pt)  widest piece that cannot break (pt)            piece / room
  1       0.85        50.4       41.3  'CellHint', row 4                          0.82
  2       0.90        54.0       44.0  'replaced', row 1, bold                    0.81
  3       0.70        39.6       30.7  'Types', row 1, bold                       0.77
  4       1.10        68.4       54.6  'Procrustes', row 1, bold                  0.80
  5       1.30        82.8       66.7  'standardized', row 1, bold                0.81
  6       1.15        72.0       56.6  'correlation', row 1, bold                 0.79
  header row: Atlas pair | Arm replaced | Types | Procrustes residual | Gene-standardized correlation | Raw correlation
  pieces of the header row that do not fit in their cell: 0 of 12
  pieces of any row that do not fit in their cell: 0

No cell has to break inside a word in Times New Roman. The tightest piece takes 0.82 of its room, so a font up to 22% wider than Times New Roman would still fit.
```

The check is arithmetic on the widths of the glyphs of Times New Roman, not a rendering; a program that sets the text in a wider font has the margin its last line states. No PDF was made, as the brief says.

## 7. Word counts

Strings between blanks, as a word processor counts.

| | submitted | first build | second build |
|---|---|---|---|
| abstract | 280 | 300 | 300 |
| main text (Introduction, Results, Discussion, Materials and methods: headings, legends and Table 1 included) | 10,500 | 15,081 | 15,191 |
| the whole manuscript file | 15,136 | 20,264 | 20,479 |
| S1 Text | 5,979 | 8,702 | 9,057 |
| S2 Text | 975 | 990 | 990 |

## 8. The points to confirm and the checklist of stale values

`TO_CONFIRM_brief10a_pass2.md`: 43 rows with a verdict: **39 hold, 0 do not hold, 4 cannot be told.**

| | rows | holds | does not hold | cannot tell |
|---|---|---|---|---|
| the 19 points of the two input files | 19 | 19 | 0 | 0 |
| item 1: the points of the first pass | 11 | 7 | 0 | 4 |
| item 2: section 12 of RESULTS_brief10a.md | 8 | 8 | 0 | 0 |
| item 3: the notes of T209 to T213 | 5 | 5 | 0 | 0 |
| all rows with a verdict | 43 | 39 | 0 | 4 |

The rows that do not hold or cannot be told:

- Item 1 of the brief, row 1: **cannot tell**. Main text, point 1 (cannot tell in the first pass) (in full, as in the first pass; for the fences that changed, see point 4 of the main list)
- Item 1 of the brief, row 2: **cannot tell**. Main text, point 5 (cannot tell in the first pass), the part on the deposit (a deposit that is not made yet)
- Item 1 of the brief, row 5: **cannot tell**. Main text, point 8 (cannot tell in the first pass) (a deposit that is not made yet)
- Item 1 of the brief, row 7: **cannot tell**. S1 Text sections 1 to 7, point 6 (cannot tell in the first pass) (a deposit that is not made yet)

Places seen while building that read wrong and are not in an input file, reported and not fixed (4):

- S13 footnote, item 8, and the Status column (tables/S13_Table.xlsx; inputs/SUPPORTING_TEXT_PROPOSED.md, footnote item 8): Item 8 of the footnote names two values of Status for an entry added in revision, "Post hoc" and a dash. The table has a third, "Post hoc in part", for T108 and T109 (the two sweeps), as the amendment rules; the item does not name it.
- Table 1 in the marked-up copy (review/CellWarp_PLOSONE_manuscript_markup.docx; review/src/build_markup_docx.py): The column widths of Part 4 are set in the builder copy, as the brief says, and so in the revised DOCX only. The marked-up copy is made by another script and its Table 1 still has equal columns left to the automatic fit (fixed layout: False), so a header word may break there as it did in the first build. It is a reading aid and was not changed.
- Data Availability file, section 7 (fields/declarations_revised.txt): Still cites lines of the manuscript by their submitted numbers, in the line 'Methods in the manuscript, at manuscript_combined.txt:136 under the heading'; no row of either table of the brief touches it. Reported in section 5 of RESULTS_brief10a.md and unchanged.
- the notes of T209 to T211 and T213 (tables/src/s13_public_text.csv; analysis/redteam/gate2/): The notes say 'on the matrix as distributed'. The record is a little narrower for four of the five rows: the values of T209, T210 and T211 were computed on values converted from that matrix, and those of T213 on both the stored values and the converted ones (point 3 above covers both, and holds). The notes are the adviser's words and were applied as given.

The checklist of stale values, run again over the texts and tables of the second build (`stale_checklist_brief10a_pass2.csv`): **75 gone, 1 still present, 14 not in a file of this build** (of 90 lines), the verdict of every line as in the first pass. Still present: C013 (T49): the cell agrees with the closed inventory as it now is (T49 = 0.058263). The 14 lines not in a file of this build are values and marks that figure scripts print; this brief builds no figure.

The number trace over the fences that differ from the first issue (`number_trace_brief10a_pass2.csv`): 20 entries differ from the first build; 101 numbers stand in them that the first build did not have; found among the stored values with three or more significant digits 85, with fewer 15, not found 1 (a sum of five stored counts). The numbers of the changed main-text fences are each checked against their own field (main point 4).

## 9. The two checks, before the first change and after the last

| | before | after |
|---|---|---|
| `.venv/bin/python -m pytest` | 195 passed in 1.86s | 195 passed in 1.63s |
| `.venv/bin/python reproduce/validate.py` | 232/232 passed; 0 failed; 0 errors | 232/232 passed; 0 failed; 0 errors |

'After' was run after the last change to every file of this pass but two: this file, which reports the run, and the command log, which is closed after it. The two checks are run once more on the tip after the closing commit; that result is in the message sent back.

## 10. Where the author opens the review copy

- The revised paper: `docs/submission/plosone/revision/review/CellWarp_PLOSONE_manuscript_revised.docx`.
- The changes at a glance: `docs/submission/plosone/revision/review/CellWarp_PLOSONE_manuscript_markup.docx` (a reading aid, not the file for upload; its Table 1 keeps the automatic column fit).
- Where an entry of the two input files now stands: `docs/submission/plosone/revision/review/line_map.csv`.
- The supporting texts: `docs/submission/plosone/revision/text/S1_Text.txt` and `S2_Text.txt`, each with a `.diff` against the submitted file. The tables: `docs/submission/plosone/revision/tables/`. The fields of the submission system: `docs/submission/plosone/revision/fields/`.

## 11. Scripts changed in this pass, and why

| script | change | why |
|---|---|---|
| `text/src/proposed_inputs.py`, `apply_main_text.py`, `apply_supporting_text.py` | none | the second issue is read and applied by the scripts of the first build |
| `text/src/check_revised_texts.py` | 6 checks added, two for each file | the brief asks that no square-bracketed placeholder be left in any of the three files, and for the em dashes |
| `tables/src/build_S10.py` | the number of relabelings computed and checked; a record of the check written | rule 1 of the amendment |
| `tables/src/apply_s13_public_changes.py` (new), `build_S13.py` | the changes file applied to the two wording files; Status and Figure/Table read from them; no empty cell allowed | rule 2 of the amendment |
| `tables/src/build_S15.py` | the dash in the eight cells; the measure names in a function of their own | rule 3 of the amendment; the names are needed by S16 |
| `tables/src/build_S16.py` | the measure names of S15; the caption's atlas labels read past a parenthesis | the brief; the second issue of the caption |
| `tables/src/build_S17.py` | the empty column dropped | the brief |
| `tables/src/compare_with_first_build.py` (new) | | the brief asks for the md5 comparison |
| `fields/src/build_declarations.py` | reads a second table; two new forms of row | the three rows of the second-pass brief |
| `review/src/build_manuscript_docx_review.py` | change 10 and one word under change 9 | the brief; the second issue |
| `review/src/check_table_widths.py` (new) | | to show that no header cell has to break inside a word |
| the other 9 scripts of the four `src/` folders (`review/src/build_line_map.py`, `review/src/build_markup_docx.py`, `tables/src/build_S1.py`, `tables/src/build_S18.py`, `tables/src/build_layer2_dimension_table.py`, `tables/src/common.py`, `tables/src/copy_tables.py`, `tables/src/s13_compare_numeric.py`, `tables/src/s13_public_check.py`) | none | |

## 12. Commits of this pass on `plosone-revision`

- `e6b7f9b` Revision plan: brief 10A, amendment 1
- `41ce752` Revision brief 10A, second pass, step 0: the second issue of the two input files and the changes of S13 public wording, as received
- `1494822` Revision brief 10A, second pass, Part 1: the three texts rebuilt from the second issue of the input files
- `881f237` Revision brief 10A, second pass, Part 2: five tables changed as ruled
- `cb6fb26` Revision brief 10A, second pass, Part 3: the Data Availability statement completed
- `82455a7` Revision brief 10A, second pass, Part 4: the review copies rebuilt from the new text
- `5709deb` Revision brief 10A, second pass, Part 5: the points to confirm
- the closing commit, which holds this file, the notes and the command log, follows; its id is in the message sent back.
