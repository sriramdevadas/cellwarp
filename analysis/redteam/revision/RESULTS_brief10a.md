# RESULTS_brief10a.md

Paper PONE-D-26-42571, major revision. Engineer brief 10A: the review copy of the revised paper, built by copy. 2026-11-22. Assembled by `analysis/redteam/revision/brief10a_results.py` from the records of the build; the numbers are read, not typed.

Nothing became canonical. No submitted or deposited file, pin, check, canonical builder or figure file was changed, and no analysis was run. Everything built is under `docs/submission/plosone/revision/` (folders `inputs/`, `text/`, `tables/`, `fields/`, `review/`) and the records are under `analysis/redteam/revision/`. No stop point of the brief was reached. The cases the brief tells the engineer to report and carry on with are in sections 3 (cells left empty), 6 (no PDF) and 8.

## 1. The text files: entries applied

| file of the build | entries | applied | failed | lines | md5 |
|---|---|---|---|---|---|
| `text/manuscript_combined.txt`, main text | 51 (4 line, 1 titlepage, 21 whole, 18 fragments, 6 after, 1 unchanged) | 51 | 0 | 405 | `7a46449c54f640a4995ce5ee85d3e98e` |
| the same file, supporting captions | 15 (7 changes, 6 rewrite, 1 none, 1 new_captions) | 15 | 0 | | |
| `text/S1_Text.txt` | 36 (19 rewrite, 8 changes, 9 new_section) | 36 | 0 | 148 | `ad1c1fcc67e8df0172ed65f956d8712d` |
| `text/S2_Text.txt` | 2 (2 changes) | 2 | 0 | 17 | `9d5da1fe9b2ac8e74d5548990ac3ae83` |

- No string failed. Every OLD string of the main input file and every `Submitted` string of the supporting input file was found exactly once in the submitted text before anything was written (46 strings in the main text and captions, 12 in S1 Text and S2 Text).
- The phrase rule of the supporting captions was applied at 5 places (revised lines 333, 336, 336, 354, 366).
- A second reading of the three revised texts by its own script (`text/src/check_revised_texts.py`): 17 checks, 0 failed.
- Lines of the submitted manuscript that no entry changes and that the input file does not name as unchanged; they stand as submitted: [51, 140, 148, 156, 162, 170, 194] (unchanged by the file's rule: 'Paragraphs and lines that are not listed are unchanged'); line 51: Fig 1. The cell-type configuration is conserved across two mammalian orders and within pri; line 140: Data and cell-type matching; line 148: The Procrustes framework; line 156: The two-layer decomposition; line 162: Primate replication (basal ganglia); line 170: Simulation; line 194: Data and code availability

## 2. The reference map

References: 36 in the submitted list; [29, 30] removed; 2 added; 36 in the revised list; 38 citation brackets rewritten. Old number to new number: 1 to 14 unchanged; 15 to 17; 16 to 18; 17 to 19; 18 to 20; 19 to 21; 20 to 22; 21 to 27; 22 to 28; 23 to 29; 24 to 30; 25 to 31; 26 to 32; 27 to 33; 28 to 34; 31 to 35; 32 to 23; 33 to 24; 34 to 26; 35 to 36; 36 to 25; ref A is 15 (Lambert SA 2018); ref B is 16 (Zhang X 2019); removed: 29 (Mendez D 2019) and 30 (Wishart DS 2018). The list is numbered in order of first citation in the revised text (`text/reference_map.csv`).

## 3. The supporting tables

One line for each table of `tables/`. A value is a cell written by a script of `tables/src/`; each is recorded with its source file and field in `tables/table_values.json` (5,530 values in all). A cell with no stored result is left empty and listed there (354 cells).

| table | what it is | values written | cells left empty |
|---|---|---|---|
| S1 Table | cells changed: 25 (the pan-Census and mouse lemur ranks and the mouse lemur ratio); every other cell as submitted | 38 | 0 |
| S2 Table | byte copy of `docs/supplementary_materials/table_S2.xlsx` | | |
| S3 Table | byte copy of `docs/supplementary_materials/table_S3.csv` | | |
| S4 Table | byte copy of `docs/supplementary_materials/table_S4.csv` | | |
| S5 Table | byte copy of `docs/supplementary_materials/table_S5.csv` | | |
| S6 Table | byte copy of `docs/supplementary_materials/Table_S6_CPC1_driver_genes.xlsx` | | |
| S7 Table | byte copy of `docs/supplementary_materials/table_S7_layer1_housekeeping_exclusion.csv` | | |
| S8 Table | byte copy of `docs/supplementary_materials/table_S9_genestd_standardization.csv` | | |
| S9 Table | byte copy of `docs/supplementary_materials/table_S9_schemeB_CPC1_markers.csv` | | |
| S11 Table | byte copy of `docs/supplementary_materials/table_S11_gene_conservation.csv` | | |
| S12 Table | byte copy of `docs/supplementary_materials/table_S12_software_environment.csv` | | |
| S10 Table | rebuilt over K = 1 to 20 under both linkages; 43 rows | 359 | 21: the exact number of relabelings where the result file stores only its logarithm, and the two relabeling cells of the lineage row |
| S13 Table | rebuilt as the public form of the closed inventory; 219 rows, 18 columns | 2,908 | 310: Status and Figure/Table for the 155 rows added in revision |
| S14 Table | rebuilt on the recovered counts by a copy of its builder; 18 rows; 144 of 234 cells differ from the submitted table at its printed decimals | 180 | 0 |
| S15 Table | new; 24 rows (six measures, four atlas pairs) | 188 | 8: the bootstrap interval of the four correlations of the Procrustes residual |
| S16 Table | new; 78 rows (basal ganglia and cortex) | 732 | 0 |
| S17 Table | new; 15 rows | 180 | 15: the prenatal share of each dataset |
| S18 Table | new; 105 rows | 945 | 0 |

- S8 Table and S9 Table are the two files of the submitted S9 Table, as the captions now have them.
- No line of `census_stale_values.csv` names a byte-copied table.
- Choices made in building, for a ruling if they are not wanted. S10: the row on monotonicity of the submitted table is kept, because the caption still cites it; the column is `p` with `n_permutations` beside it; the p of the lineage row is that of the inventory row T02 (10,000 permutations); the three group counts of the lineage row are counted from the stored block sizes. S13: the header of the corrected column reads k=175; pass counts stand in the raw p column of the pass-rate rows; T51 keeps 'S1 Text' in Figure/Table although the test is no longer reported there. S17: the checksum is that of the download record of RV10, because the dataset list has no checksum; a column of development stages with counts stands beside the empty share.

## 4. S13 Table

Columns (18): ID | Category | Description | Test Type | n | Statistic | Value | Raw p | Bonferroni p (k=175) | Status | Figure/Table | Class | Status in revision | Label | Significance status | Note | Source file | Source field. A second sheet holds the caption and the footnote.

- Check 1, the numbers (`tables/src/s13_compare_numeric.py`, exit 0): rows compared: 219; cells that hold a number: 756; differences: 0
- Check 2, the wording (`tables/src/s13_public_check.py`, exit 0): text cells checked: 2917 (all columns but Source file and Source field, and the second sheet); cells with a listed item: 0
- The public descriptions and notes are in `tables/src/s13_public_text.csv` (219 rows), the one file of the build that holds text written by the engineer; it is sent back for reading. `s13_public_text_other_cells.csv` lists the 14 other cells whose words were changed.

## 5. The declarations

`fields/declarations_submitted.txt` is a byte copy of `docs/declarations.txt` (md5 `01e64bf0273fd7d537759914b6a2dc10`, equal: True). `fields/declarations_revised.txt` is made from it by `fields/src/build_declarations.py`. Of the seven rows of the table of the brief, 6 were applied and 1 was left as the brief says; none was missing or found more than once. The report of the script:

```text
checked      the Census version of the Andrews entry (2025-11-08) is the version that rv8_andrews_rebuild.py opened, as its result file records it
applied      row 1 of the table (`- Andrews et al. (2024): GEO GSE240429.`): named in full, found once; 1 lines became 2 (1 entry)
applied      row 2 of the table (The entry that begins `- Pooled human comparison set:` and ends `data/replication/pan_c...): named by its first and last words, found once; 4 lines became 7 (2 entries)
applied      row 3 of the table (The entry that begins `- CellMarker 2.0` and ends `(Fig 5).`): named by its first and last words, found once; 6 lines became 8 (1 entry)
applied      row 4 of the table ((new entry, after the CellMarker entry)): one entry of 4 lines inserted after the entry that begins '- CellMarker'
left         row 5 of the table (The entry that begins `- MSigDB, supplying the niche-adaptation gene sets`): found once (lines 91 to 92 of the submitted file); the brief says not to rewrite it
applied      row 6 of the table (The entry that begins `- ChEMBL and DrugBank` and ends `See DATA_SOURCES.md.`): named by its first and last words, found once; 5 lines became 0 (removed)
applied      row 7 of the table ((new sentence, at the end of the Deposits block)): 3 lines added after the last entry of the Deposits block
added        section 8 at the end: full title (113 characters), short title (90 characters) and abstract (300 words), read from the revised manuscript
```

What the code shows for the gene-set libraries (the MSigDB entry was left for this reason):

- `scripts/12_niche_hypothesis.py` takes its gene sets from two Enrichr libraries, named at lines 59 and 63: `Reactome_Pathways_2024` (4 sets) and `MSigDB_Hallmark_2020` (5 sets). Six are the niche sets (four Reactome, two Hallmark); three more Hallmark sets are fetched as a negative control and two differentiation-output sets, and the false-discovery correction is over the nine. They are fetched by `gseapy.get_library` (line 92), which downloads the library by name from the Enrichr address `maayanlab.cloud/Enrichr/geneSetLibrary` unless a copy is cached; no release or date of the library is recorded.
- The housekeeping set is HOUNKPE_HOUSEKEEPING_GENES of MSigDB (collection C2:CGP), written into `scripts/12_housekeeping_ratio.py` as a list of symbols (the set is named at line 32); `analysis/sensitivity_analyses/layer1_exclusion.py` reads the set out of that script (line 23). No release of MSigDB is named.
- So the six niche sets come from Enrichr libraries, two of which are Enrichr's copy of the MSigDB Hallmark collection, and the other four are Reactome pathways; only the housekeeping set is taken from MSigDB itself.
- Section 7 of the declarations cites two lines of the manuscript by their submitted line numbers (`manuscript_combined.txt:136` and `:134`); the brief gave no entry for it and it stands.

## 6. The review copies

| file of `review/` | what it is and how it was made |
|---|---|
| `src/build_manuscript_docx_review.py` | a copy of `docs/submission/plosone/build_manuscript_docx.py`; its header names the source, the commit and nine changes; `src/build_manuscript_docx_review.diff` is the difference from the source (742 changed lines in 37 places) |
| `CellWarp_PLOSONE_manuscript_revised.docx` | built by the copy from `text/manuscript_combined.txt` (md5 of the source printed: `7a46449c54f640a4995ce5ee85d3e98e`); paragraphs, all and without the level 1 headings: 165 / 157; tables: 5 x 6; 30 cells, the header row bold; the text read back from the file is character-identical to the source: True (132,363 characters, 20,034 words) |
| `build_manuscript_docx_review.report.txt` | the report the copy printed: every count it computes, the code points, the facts of the XML |
| `CellWarp_PLOSONE_manuscript_markup.docx` | made by `src/build_markup_docx.py` from the submitted and the revised text, paragraphs paired by the log of Part 1; 200 paragraphs; 2,465 words struck through in red (397 runs), 7,591 underlined in blue (431 runs, and Table 1 as a table of inserted cells); first line: "Review markup of the changes. Not the file for upload." |
| `line_map.csv` | 113 rows: one for each of the 104 entries of the two input files, and 9 for the reference block and the phrase rule; made by `src/build_line_map.py` from the logs |

- The journal's style in the revised DOCX, as the report and a second reading of the file show: level 1 headings bold 18 pt in sentence case, level 2 bold 16 pt, the level 3 style bold 14 pt (the text has no level 3 heading); the title of every figure, table and supporting caption bold and its legend regular; Table 1 a Word table between its title and its legend; the affiliation number and the asterisk of the author line as superscripts; double spacing, the page number and continuous line numbers as in the submitted file. Heading styles: level 1: 18, True; level 2: 16, True; level 3: 14, True.
- The canonical builder was then run once, unchanged, to a path outside the repository. It checked the pin of the submitted text, built the submitted DOCX and reported its text character-identical to the submitted source; that file was deleted.
- The two DOCX files are not the same bytes on a second build, because the archive stores the time of writing; their text is what is checked. md5 as committed: revised `6c2df08bf66cacc7a6e4eb14c8c622ea`, markup `35c10b6809a3ae90ae4afd40b372861b`.
- **No PDF was made.** A conversion that keeps the page of the DOCX needs Word, Pages or LibreOffice. LibreOffice is not installed. Word and Pages are window applications: starting Word sends requests to the network, and driving either from a script can raise a permission window that needs an answer. The one converter on this machine that needs no window and no network (MuPDF, through PyMuPDF) was tried on a copy outside the repository: it sets the text in another font, without line numbers or page numbers, with none of the 57 superscripts raised (so ten to the minus six reads as 10−6) and with Table 1 as a column of paragraphs. That file was not kept as the PDF. `line_map.csv` therefore has no column of PDF line numbers.
- The marked-up copy shows one rule beyond a plain word difference: an unchanged stretch of one or two words between two longer changes is shown inside the change. The title page is paired line by line.

## 7. Word counts

Strings between blanks, as a word processor counts.

| | submitted | revised |
|---|---|---|
| abstract | 280 | 300 |
| main text (Introduction, Results, Discussion, Materials and methods: headings, legends and Table 1 included) | 10,500 | 15,081 |
| the whole manuscript file (title page, references and supporting captions included) | 15,136 | 20,264 |
| S1 Text | 5,979 | 8,702 |
| S2 Text | 975 | 990 |

Title: 113 characters. Short title line: 103 characters with its label. The abstract is counted without the line that follows it in the section (Keywords), in both texts.

## 8. The points to confirm and the checklist of stale values

`TO_CONFIRM_brief10a.md` has one row for each of the 34 points, with the file and field that shows it: **24 hold, 4 do not hold, 6 cannot be told.** The points that do not hold or cannot be told:

- Main text, point 1: **cannot tell**. 280 numbers: 107 strong, 170 weak, 3 not in a result field; stale values: 75 gone, 1 still present, 14 not in this build
- Main text, point 5: **cannot tell**. largest shift of post-rotation S 0.0686 (27 rows, centred-log, primate pairs), 0.0953 over all rows
- Main text, point 6: **does not hold**. declines to three decimals: signal 3.0 0.032; signal 5.0 0.045; calibrated signal 0.025
- Main text, point 8: **cannot tell**. 4 result files on disk here; 0 of the 4 aggregate files in this clone; S17: 15 of 15 identifiers, 15 of 15 checksums
- S1 Text sections 1 to 7, point 5: **cannot tell**. primary 95.2%; Andrews corrected 96.0%; mouse lemur corrected 95.8%; five arms not stored
- S1 Text sections 1 to 7, point 6: **cannot tell**. 24 rows of the restricted run on the recovered counts are stored; files of the restricted run in the mirror tree: 1
- S1 Text sections 15 to 23 and S2 Text, point 2: **cannot tell**. 24 of 24 correlations; Fisher counts 0/4/2/2/2/0
- S1 Text sections 15 to 23 and S2 Text, point 4: **does not hold**. no-plant control: median over 20 replicates; retained shares: median over 700 type-by-replicate values
- Supporting captions, point 3: **does not hold**. 155 = 96 + 41 + 1 + 2 + 4 + 1 + 10; rows with a p from a stored correlation and n: 32, not 23
- Supporting captions, point 6: **does not hold**. 7 of the 8 columns named are filled; the prenatal share is empty in 15 of 15 rows

Nothing in the texts was changed for these. Three further things that the checks turned up are in the notes of that file: the Euclidean distance on Sun2023 is also significant after correction (T123), which S1 Text section 16 does not name; the caption of S6 Table holds if 'the joint covariance matrix' is read as the cell-number-weighted sum of the two within-type covariance matrices; and three correlations of section 16 are stored at three decimals ending in 5, so their second decimal rests on a digit the record does not hold.

The checklist of stale values, `census_stale_values.csv` over the revised texts and the tables of this build (`stale_checklist_brief10a.csv`): **75 gone, 1 still present, 14 not in a file of this build** (of 90 lines).

- Still present: C013 (T49), S1_Table.xlsx, sheet 'Biological Predictors', row 14 (Chromatin conservation). The cell agrees with the closed inventory as it now is (T49 = 0.058263); the checklist was written when the inventory held -0.058263.
- Not in a file of this build: the 14 lines whose source is a figure script.

## 9. The two checks, before the first change and after the last

| | before | after |
|---|---|---|
| `.venv/bin/python -m pytest` | 195 passed in 1.87s | 195 passed in 1.79s |
| `.venv/bin/python reproduce/validate.py` | 232/232 passed; 0 failed; 0 errors | 232/232 passed; 0 failed; 0 errors |

'After' was run when every file that the two checks can read was final; the results file, the notes and the command log were written after it.

## 10. Built files that git ignores

The repository ignores `*.log` (`.gitignore`, line 64). That rule covers four files of this brief: the three logs of `text/` and `COMMANDS_brief10a.log`. Each is added by name with `git add -f`, so that it is in the commit; tracked now: `docs/submission/plosone/revision/text/apply_main_text.log`, `docs/submission/plosone/revision/text/apply_supporting_text.log`, `docs/submission/plosone/revision/text/check_revised_texts.log`; still ignored at the time this file was written: `analysis/redteam/revision/COMMANDS_brief10a.log`. No other built file is ignored: the DOCX files, the tables and the CSV and JSON records are tracked.

## 11. Where the author opens the review copy

- The revised paper: `docs/submission/plosone/revision/review/CellWarp_PLOSONE_manuscript_revised.docx`.
- The changes at a glance: `docs/submission/plosone/revision/review/CellWarp_PLOSONE_manuscript_markup.docx` (a reading aid, not the file for upload).
- Where a given entry of the two input files now stands: `docs/submission/plosone/revision/review/line_map.csv`.
- The supporting texts: `docs/submission/plosone/revision/text/S1_Text.txt` and `S2_Text.txt`, each with a `.diff` against the submitted file beside it.
- The supporting tables: `docs/submission/plosone/revision/tables/`. The fields of the submission system: `docs/submission/plosone/revision/fields/`.

## 12. Seen while building, reported and not changed

None of these was fixed: no sentence was added, no placeholder filled and no submitted string altered beyond the entries.

1. The caption of S1 Text (revised manuscript line 402) still speaks of "the ten mechanistic null tests"; S1 Text section 8 is now headed "8. Nine mechanistic null tests for the per-type residual" and its paragraph begins "Nine".
2. "Materials and Methods" keeps its capital M in running text at revised manuscript lines 172 (1 time) and 363 (2 times), while the section banner is now "Materials and methods".
3. The supporting input file says that each new section of S1 Text opens with "Added after submission; post hoc." Sections 22 and 23 open with "Added after submission." as the file writes them.
4. Square-bracketed placeholders left as they are: manuscript line 393 [the comparisons the result file holds, including the one without a shared species arm]; S1 Text line 52 [95.1% and 96.9%]; line 136 [values and the comparison without a shared arm, from the result file].
5. `[ref A]` and `[ref B]` in S1 Text line 96 are set by author and year after a comma, inside the parenthesis where each tag stood; the punctuation is the engineer's.
6. S13 footnote 4 gives 23 rows; the inventory has 32 by its own column (section 8). S13 Table's notes for 88 rows were written by the engineer from the closed inventory and want reading (`tables/src/s13_public_text.csv`).
7. The legend of Table 1 says that bootstrap intervals are in S15 Table; for the Procrustes residual none is stored, so those four pairs of cells are empty.
8. S17 Table's caption names the prenatal share of each dataset; it is not stored for a single dataset, and the column is empty.

## 13. Commits of this brief on `plosone-revision`

- `add239a` Revision plan: brief 10A
- `fec8154` Revision brief 10A, step 0: the two input files as received
- `2b6275f` Revision brief 10A, Part 1: the revised manuscript text of the review copy
- `3f6c748` Revision brief 10A, Part 2: the revised S1 Text and S2 Text of the review copy
- `5fd2163` Revision brief 10A, Part 3: the supporting tables of the review copy
- `c355b35` Revision brief 10A, Part 4: the fields of the submission system for the review copy
- `a0bcbe5` Revision brief 10A, Part 5: the review copies
- `5f33287` Revision brief 10A, Part 6: the to-confirm points and the checklist of stale values
- the closing commit, which holds this file, the notes and the command log, follows; its id is in the message sent back.
