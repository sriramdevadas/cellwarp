# RESULTS_brief10a_pass3.md

Paper PONE-D-26-42571, major revision. Engineer brief 10A, third pass: two agreed points, the corrections the second build called for, and a review PDF. 2026-11-22. Assembled by `analysis/redteam/revision/brief10a_pass3_results.py` from the records of the build; the numbers are read, not typed. The second build is the state of commit `1f498e2`.

Nothing became canonical. No submitted or deposited file, pin, check, canonical builder or figure file was changed, no analysis was run, no package was installed, no window application was started and no number of the closed inventory changed. **No stop point of the brief was reached.** When this file was assembled, 41 tracked files differed from the second build (this file, the notes, this script and the command log were not yet tracked): none outside `analysis/redteam/revision/` and `docs/submission/plosone/revision/`, none under `figures/`, and not the closed inventory.

The plan amendment was committed alone before any other file was written (`5475b18`), then the three input files alone under their standing names (`d7a180b`): `MAIN_TEXT_PROPOSED.md` 91,932 bytes, sha256 `133243ec35c677da32cfd3893d6cba9b9b6c86ec268f9d2347bf755aee819eba`; `SUPPORTING_TEXT_PROPOSED.md` 68,139 bytes, sha256 `40e2d5fd4fc5108a13dbc12395287e326e3825918d00363eed1e2fdc0e7147b6`; `S13_PUBLIC_CHANGES.csv` 9,975 bytes, sha256 `3242846613a701d4c31535fd6e5f28df3eb17035c690170b50af5e4e12d02b44`. These are the sizes and the sums of the table in the brief; a logged command compared them with it before the files were copied.

## 1. The text files: entries applied, and the lines that differ from the second build

| file of the build | entries | applied | failed | strings | lines | md5 | byte-identical to the second build |
|---|---|---|---|---|---|---|---|
| `text/manuscript_combined.txt`, main text | 51 (4 line, 1 titlepage, 21 whole, 18 fragments, 6 after, 1 unchanged) | 51 | 0 | 36 | 409 | `20d00f2719b77d696cf2e0f1e61a09cd` | no (405 lines in the second build) |
| the same file, supporting captions | 15 (7 changes, 6 rewrite, 1 none, 1 new_captions) | 15 | 0 | 17 | | | |
| `text/S1_Text.txt` | 36 (19 rewrite, 8 changes, 9 new_section) | 36 | 0 | 9 | 148 | `0becfc178f796eb38a50ea12cada862a` | yes |
| `text/S2_Text.txt` | 2 (2 changes) | 2 | 0 | 3 | 17 | `9d5da1fe9b2ac8e74d5548990ac3ae83` | yes |

- No string failed: every OLD string of the main input file (36, in 18 entries that replace fragments) and every `Submitted` string of the supporting input file was found exactly once in the submitted text before anything was written.
- **The md5 of the new `manuscript_combined.txt` is `20d00f2719b77d696cf2e0f1e61a09cd`, the md5 that the brief gives for the text the adviser expects.**
- Against the second build (`text/second_build_comparison.txt`, written by `text/src/compare_texts_with_second_build.py`: 19 checks, 0 failed), the manuscript goes from 405 to 409 lines:
  - before the reference list, 9 lines differ, each on the same line number in both builds: 35, 93, 95, 97, 128, 146, 176, 216, 234. In 6 of them words change (35, 93, 95, 97, 128, 146): one of the pairs that the section 'Changed since the second issue' of the main input file quotes, applied once to the line of the second build, gives the line of this build, and nothing else differs. The other 3 differ in citation brackets only (176, 216, 234): with the brackets taken out the two lines are equal;
    - line 176, 3 of its 8 brackets: `...e taken from two named Enrichr[35]` (second build: no citation here); `...llection and Reactome pathways[36]` (second build: no citation here); `...false-discovery-rate procedure[37]` (second build: [35]);
    - line 216, 1 of its 1 brackets: `...d are identified as such there[37]` (second build: [35]);
    - line 234, 1 of its 15 brackets: `...through the Census), Qu et al.[38]` (second build: [36]);
  - the reference list (lines 254 to 328; 254 to 324 in the second build) has 38 entries where it had 36: entry 35 on line 322 and entry 36 on line 324 new (35 Kuleshov MV; 36 Milacic M); the former 35 is 37 (line 326); the former 36 is 38 (line 328); every other entry has the number and the text it had;
  - after the list, the 81 lines are those of the second build, each 4 lines further down.
- `S1_Text.txt` and `S2_Text.txt` are byte-identical to the second build.
- The checks of the main-text script (12, none failed): (1) no em dash; (2) no '[ref' left; (3) every reference of the list is cited at least once; (4) every citation is in the list; (5) first citations are in ascending order, 1 to 38; (6) the reference list is numbered 1 to 38 in order; (7) TAB only in table rows; '#' at the start of a line only on the two markers; (8) no line with leading or trailing blanks; (9) no double space in any line; (10) no run of three empty lines; (11) an inserted or replaced paragraph is separated from the one before by an empty line; (12) the phrase of the caption rule no longer stands in a supporting caption.
- The second reading (`text/src/check_revised_texts.py`): 24 checks, 0 failed. The second build had 23 checks; the one new check is the last of this list. The checks that Part 1, step 4, of the brief names:
  - pass: manuscript: the revised list is the submitted list less [29, 30] plus the 4 new references (38 references)
  - pass: manuscript: the list is numbered in the order of first citation, counted again here (order of first citation, in submitted numbers: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 'ref A', 'ref B', 15, 16, 17, 18, 19, 20, 32, 33, 36, 34, 21, 22, 23, 24, 25, 26, 27, 28, 'ref C', 'ref D', 31, 35])
  - pass: manuscript: no '[ref' left
  - pass: S1_Text.txt: no '[ref' left
  - pass: S2_Text.txt: no '[ref' left
  - pass: manuscript_combined.txt: no square bracket that an entry brought in is left (a placeholder) (brackets that are not citations and stand in the submitted file too: [A] x3, [B] x3, [Preprint] x2, [human] x1, [mouse] x1)
  - pass: manuscript_combined.txt: no em dash (0 found)
  - pass: S1_Text.txt: no square bracket that an entry brought in is left (a placeholder) (brackets that are not citations and stand in the submitted file too: none)
  - pass: S1_Text.txt: no em dash brought in by an entry (6 in the file, at lines [7, 27, 52, 106], each with the words around it as in the submitted file (which has 12))
  - pass: S2_Text.txt: no square bracket that an entry brought in is left (a placeholder) (brackets that are not citations and stand in the submitted file too: none)
  - pass: S2_Text.txt: no em dash brought in by an entry (0 in the file, at lines [], each with the words around it as in the submitted file (which has 0))
  - pass: the string 'not reproducible', which the main input file says stands nowhere, stands 0 times in the three files (manuscript_combined.txt 0; S1_Text.txt 0; S2_Text.txt 0)
- The three `.diff` files against the submitted texts and the logs of `text/` are those of this build (each `.diff` holds the changed lines of a fresh comparison).

## 2. The reference map

References: 36 in the submitted list; [29, 30] removed; 4 added; 38 in the revised list; 40 citation brackets rewritten. `text/reference_map.csv` has 40 rows where it had 38. The rows that changed:

| row | in the second build | now | first cited on line | first author, year |
|---|---|---|---|---|
| old 31 | 35 | 37 | 176 (second build: 176) | Benjamini Y, 1995 |
| old 35 | 36 | 38 | 234 (second build: 234) | Qu J, 2022 |
| ref C | (new row) | 35 | 176 | Kuleshov MV, 2016 |
| ref D | (new row) | 36 | 176 | Milacic M, 2024 |

Every other row, 36 of them, is as in the second build.

## 3. S13 Table, and the other tables

- Rows applied: `inputs/S13_PUBLIC_CHANGES.csv` has 335 rows; every row was checked before any was applied, and **all 335 applied as stated** (`tables/src/apply_s13_public_changes.py`, unchanged, on the first build as before). The file differs from the second issue in 5 rows: Note of T209; Note of T210; Note of T211; Note of T212; Note of T213.
- The cells that differ from the workbook of the second build, cell by cell (`tables/S13_Table_second_build_cells.csv`, written by `tables/src/compare_with_second_build.py`): on the first sheet 5 cells, Note of T209; Note of T210; Note of T211; Note of T212; Note of T213, and no other of its 219 rows and 18 columns; on the second sheet 1 line, item 8 of the footnote, and nothing else. They are the cells and the item that differ between the two issues of the input files.
- The numeric check (`s13_compare_numeric.py`, exit 0): rows compared: 219; cells that hold a number: 756; differences: 0
- The wording check (`s13_public_check.py`, exit 0): text cells checked: 3235 (all columns but Source file and Source field, and the second sheet); cells with a listed item: 0
- Status of the 155 entries added in revision: Post hoc 92; Post hoc in part 2; — 61. No cell of Status or Figure/Table is empty (0).
- The workbook: md5 `9a1be5f06b515754aacfe04247b8d15b` (second build `074f5f4d63bda90d4d8f41a5999c6f09`); it rebuilds to the same bytes.
- `tables/table_values.json` did not change: it is byte-identical to the second build (it holds none of the five cells).

Every other file of `tables/`, 22 files, is byte-identical to the second build (`tables/second_build_comparison.csv`):

| file | md5 in the second build | md5 now |
|---|---|---|
| `S10_Table.csv` | `f2fd2f66f1344a05f4f26d081626d474` | `f2fd2f66f1344a05f4f26d081626d474` |
| `S10_Table_rule1_check.csv` | `74836949ff744c1b35a5c915b9294fc0` | `74836949ff744c1b35a5c915b9294fc0` |
| `S11_Table.csv` | `18ccbdd76d18a25e2c86e7157f6789b0` | `18ccbdd76d18a25e2c86e7157f6789b0` |
| `S12_Table.csv` | `1a208d4e44f2854a2c104bd78d039b59` | `1a208d4e44f2854a2c104bd78d039b59` |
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
| `table_values.json` | `c61b5ab87a32b71e1155b0df4b61b5a8` | `c61b5ab87a32b71e1155b0df4b61b5a8` |

`first_build_comparison.csv` in that list is the record of the second pass and was not written again; its line for S13 Table gives the workbook of the second build (item 3 of `TO_CONFIRM_brief10a_pass3.md`).

## 4. The declarations

`fields/declarations_revised.txt` was rebuilt by `fields/src/build_declarations.py`, unchanged, with the nine rows applied as before (9 applied, 1 left as the first brief said). **It is byte-identical to the second build** (md5 `73a8b40ad86fd6adfae97e58cf1e26d1`), and so is every other file of `fields/` (8 files). Title, short title and abstract did not change; the abstract has 300 words. Section 7 keeps its line numbers, as ruled. Part 3 changed no file, so it has no commit.

## 5. The review copies

| file of `review/` | what was rebuilt |
|---|---|
| `CellWarp_PLOSONE_manuscript_revised.docx` | by the builder copy from the new text (md5 of the source: `20d00f2719b77d696cf2e0f1e61a09cd`); paragraphs, all and without the level 1 headings: 167 / 159; the text read back from the file is character-identical to the source: True (134,166 characters, 20,308 words). The builder copy is unchanged: no word of the new text or of the two new reference entries tripped its check of binomial names |
| `CellWarp_PLOSONE_manuscript_markup.docx` | by `src/build_markup_docx.py`, changed in one place that its header names: Table 1 takes the six widths of the revised copy, read from the builder copy, with the fixed layout; 202 paragraphs; 2,483 words struck through, 7,885 underlined |
| `line_map.csv` | by `src/build_line_map.py`, unchanged; 115 rows: 104 for the entries of the two input files and 11 for the reference block and the phrase rule |
| `table1_widths_check.txt` | by `src/check_table_widths.py`, which now measures both DOCX files |
| `CellWarp_PLOSONE_review_revised.pdf`, `review_pdf_check.txt` | new: section 6 |

**The widths of Table 1 in both DOCX files**, in inches: revised copy 0.85, 0.90, 0.70, 1.10, 1.30, 1.15; marked-up copy 0.85, 0.90, 0.70, 1.10, 1.30, 1.15; together 6.00 in in each, the width of the text block of each (6.00 in and 6.00 in); fixed layout in both.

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
  widths together: 6.00 in
  header row (bold): Atlas pair | Arm replaced | Types | Procrustes residual | Gene-standardized correlation | Raw correlation
  pieces of the header row that do not fit in their cell: 0 of 12
  pieces of any row that do not fit in their cell: 0

No cell has to break inside a word in Times New Roman. The tightest piece takes 0.82 of its room, so a font up to 22% wider than Times New Roman would still fit.

----------------------------------------------------------------------------------------------------

file: review/CellWarp_PLOSONE_manuscript_markup.docx; body text Times New Roman 11 pt; fonts measured: Times New Roman.ttf, Times New Roman Bold.ttf

table 1: 5 rows, 6 columns; table style 'TableGrid', cell margins 5.4 pt left and 5.4 pt right; layout fixed: True
  column  width (in)  room (pt)  widest piece that cannot break (pt)            piece / room
  1       0.85        50.4       37.9  'CellHint', row 4                          0.75
  2       0.90        54.0       37.2  'replaced', row 1                          0.69
  3       0.70        39.6       26.9  'Types', row 1                             0.68
  4       1.10        68.4       45.8  'Procrustes', row 1                        0.67
  5       1.30        82.8       55.6  'standardized', row 1                      0.67
  6       1.15        72.0       47.6  'correlation', row 1                       0.66
  widths together: 6.00 in
  header row (not bold): Atlas pair | Arm replaced | Types | Procrustes residual | Gene-standardized correlation | Raw correlation
  pieces of the header row that do not fit in their cell: 0 of 12
  pieces of any row that do not fit in their cell: 0

No cell has to break inside a word in Times New Roman. The tightest piece takes 0.75 of its room, so a font up to 33% wider than Times New Roman would still fit.
```

The check is arithmetic on the widths of the glyphs of Times New Roman, not a rendering.

## 6. The review PDF

- **What the script is.** `docs/submission/plosone/build_review_pdf.py` (59 lines; unchanged) sets the text of `manuscript_combined.txt` on pages with matplotlib and appends the figure PDFs with `pdfunite`. It imports `matplotlib`, `pathlib`, `shutil`, `subprocess`, `textwrap`. `review/src/build_review_pdf_review.py` is a copy of it with 6 changes, each named in its header and marked where it stands. The notes say how the script sets the text.
- **How it was run.** With `.venv/bin/python`, which has matplotlib 3.10.8; `pdfunite` is on this machine (`/opt/homebrew/bin/pdfunite`). Nothing was installed and no window application was started. Stop point 5 was not reached.
- **The file.** `review/CellWarp_PLOSONE_review_revised.pdf`: 40 pages, 667,102 bytes (md5 `6efe2d55dcbe660c5f2f34b3b93b6802`). The ignore rules of the repository do not ignore it (the rule for the review PDF is anchored one folder up); the file is tracked. A copy is in the zip.

The changes of the copy, from its header:

```text
Changes against the canonical script, each marked "change N" where it stands:

  1. It reads docs/submission/plosone/revision/text/manuscript_combined.txt, as UTF-8, and, for the two marker
     lines of Table 1 and the character that separates its cells, manuscript_structure.json beside it.
  2. It takes the five revised main figures, docs/submission/plosone/revision/figures/out/Fig1.pdf to Fig5.pdf.
  3. It writes docs/submission/plosone/revision/review/CellWarp_PLOSONE_review_revised.pdf. The temporary PDF of
     the text pages is written beside it and removed at the end, as in the canonical script.
  4. Table 1, which the text of July did not have. In the text file the table stands between two marker lines,
     one row to a line, the cells separated by a tab, under its title and above its legend. It is set as a table:
       - the cells stand in six columns of the script's own monospace grid, each cell wrapped inside its column,
         with rules around the cells drawn by matplotlib, the script's library (lines; not matplotlib's table
         object, which neither wraps a cell nor follows a grid of lines). The two marker lines are not printed;
       - the columns take the proportions of the columns of the table in the review DOCX (the line
         TABLE_COLUMN_WIDTHS of build_manuscript_docx_review.py, same folder), in whole characters that add up to
         the 96 of a line;
       - the title of the table starts a page, so that the table has known room: the title lines and the lines
         of the table are placed one by one from the top of that page, GRID_ADVANCE points apart, and the text
         that follows is set under them as the canonical script sets a page (one block). On every other page
         nothing changes. The page before the table is therefore shorter than 60 lines.
  5. The five revised supporting figures follow the main ones (S1_Fig.pdf to S5_Fig.pdf of the same folder): the
     script's way of adding a figure page needs no more than a path in its list. A figure page carries no label,
     here as in the canonical script; the pages follow the text in the order of the list.
  6. The font of the text is embedded as TrueType (matplotlib's pdf.fonttype 42) and not as Type 3, its default.
     With the default, matplotlib draws every character outside Latin-1 as a shape (the Greek letters, the minus
     sign, the superscripts and the en dash among them), and such a character cannot be read back from the file,
     searched or copied. The font, its size, the baseline of every line and the width of every character are the
     same under both; a trial with the default showed it (IMPLEMENTATION_NOTES_brief10a_pass3.md).
```

The checks of Part 5, step 5 (`review/review_pdf_check.txt`, written by `review/src/check_review_pdf.py`, an independent reading with PyMuPDF):

```text
file: docs/submission/plosone/revision/review/CellWarp_PLOSONE_review_revised.pdf
1. PAGES AND SIZE: 40 pages; 667,102 bytes (0.67 MB)

2. THE FIGURES
  Fig1.pdf    1 page, 535 x 321 pt, 144 words: in the PDF on page 31
  Fig2.pdf    1 page, 531 x 586 pt, 190 words: in the PDF on page 32
  Fig3.pdf    1 page, 519 x 238 pt, 88 words: in the PDF on page 33
  Fig4.pdf    1 page, 536 x 213 pt, 106 words: in the PDF on page 34
  Fig5.pdf    1 page, 535 x 440 pt, 172 words: in the PDF on page 35
  S1_Fig.pdf  1 page, 527 x 629 pt, 213 words: in the PDF on page 36
  S2_Fig.pdf  1 page, 533 x 1194 pt, 347 words: in the PDF on page 37
  S3_Fig.pdf  1 page, 532 x 509 pt, 202 words: in the PDF on page 38
  S4_Fig.pdf  1 page, 354 x 283 pt, 48 words: in the PDF on page 39
  S5_Fig.pdf  1 page, 529 x 271 pt, 92 words: in the PDF on page 40
  each of the five main figures is on a page of the PDF: True (5 of 5); supporting figures on a page: 5 of 5
  the figure pages follow the text pages, in the order of the list above: True (text pages 1 to 30, figure pages 31, 32, 33, 34, 35, 36, 37, 38, 39, 40)
  a figure page holds the figure and nothing else: no label and no legend (the legends are in the text)

3. THE TEXT READ BACK
  text pages: 30 (pages 1 to 30); words read from them outside the table: 20,496; words of the text file outside the table and its two marker lines: 20,496; words left over at the end: 0
  paragraphs of main text: 104; read back word for word, in order: 104; missing: 0
  paragraphs of the rest of the file: 112; read back word for word, in order: 112; missing: 0
  (main text: the lines of the text file under the banners of the Introduction, the Results, the Discussion and the Methods, headings and legends included; the rest: title page, abstract, acknowledgments, references, supporting captions, and the banner and rule lines themselves)
  Table 1 (lines 102 to 106 of the text file): on page 9 of the PDF, between rules that give 5 rows and 6 columns; cells: 30; read back with the words of the text file: 30; not: 0
  nothing is missing: every paragraph of the text file, and every cell of Table 1, is read back from the PDF

4. WHAT THIS PDF DOES NOT SHOW AS THE REVIEW DOCX DOES (CellWarp_PLOSONE_manuscript_revised.docx)
  - Typeface and spacing. The PDF sets all text in one font at one size (DejaVuSansMono, Type0; 7.2 pt), single-spaced, 30 text pages. The DOCX is in Times New Roman 12 pt with line spacing 2.
  - Line numbers. The DOCX numbers its lines (continuous); the PDF has none, and no page numbers.
  - Bold and italic. The PDF has neither. In the DOCX 38 runs are bold (headings, the titles of captions, the header row of Table 1) and 6 are italic.
  - Headings. In the PDF a heading is a line like any other; the banner lines stand between two rule lines, as in the text file (9 banners; the first, which only marks the title page, is printed too). The DOCX sets 24 paragraphs in heading styles and does not print the marker of the title page.
  - Superscripts. The PDF prints the characters of the text file, of which 106 are superscript characters of Unicode. The DOCX sets 58 runs as true superscripts.
  - Table 1. A table in both: in the DOCX a Word table of 5 rows and 6 columns; in the PDF the same cells in ruled columns of the monospace grid, at the top of page 9, the page before it ending early.
  - Figures. The DOCX holds no figure. The PDF holds 10 figure pages after the text, without a label or a legend on the page: pages 31 Fig1; 32 Fig2; 33 Fig3; 34 Fig4; 35 Fig5; 36 S1 Fig; 37 S2 Fig; 38 S3 Fig; 39 S4 Fig; 40 S5 Fig.

PASSED: the five main figures are each on a page, and the text is read back in full.
```

## 7. Word counts

Strings between blanks, as a word processor counts.

| | second build | third build | more | the brief expects |
|---|---|---|---|---|
| abstract | 300 | 300 | 0 | 0 |
| main text (Introduction, Results, Discussion, Materials and methods: headings, legends and Table 1 included) | 15,191 | 15,194 | 3 | 3 |
| the whole manuscript file | 20,479 | 20,540 | 61 | 61 |
| S1 Text | 9,057 | 9,057 | 0 | 0 |
| S2 Text | 990 | 990 | 0 | 0 |

The differences are those the adviser expects: True.

## 8. The points to confirm, the checklist of stale values and the number trace

`TO_CONFIRM_brief10a_pass3.md`: 10 rows with a verdict: **10 hold, 0 do not hold, 0 cannot be told.**

| | rows | holds | does not hold | cannot tell |
|---|---|---|---|---|
| the 4 points of the main input file | 4 | 4 | 0 | 0 |
| item 1: footnote item 8 of S13 Table | 1 | 1 | 0 | 0 |
| item 2: the notes of T209 to T213 | 5 | 5 | 0 | 0 |
| all rows with a verdict | 10 | 10 | 0 | 0 |

The rows that do not hold or cannot be told: none.

Places seen while building that read wrong and are not in an input file, reported and not fixed (1):

- a record of the second pass that is no longer current (tables/first_build_comparison.csv): Its line for S13_Table.xlsx gives 074f5f4d63bda90d4d8f41a5999c6f09 under 'md5_now'; that is the workbook of the second build, and the workbook is now 9a1be5f06b515754aacfe04247b8d15b. The file is the record of the second pass and was not written again; the record of this pass is tables/second_build_comparison.csv. It is not part of the paper.

The checklist of stale values, run once more over the texts and tables of the third build (`stale_checklist_brief10a_pass3.csv`): **75 gone, 1 still present, 14 not in a file of this build** (of 90 lines). These are the three counts of the second build, and the verdict of every line is that of the second pass.

The number trace over the fences that differ from the second issue (`number_trace_brief10a_pass3.csv`): 9 entries differ from the second build (M05, M20, M21, M22, M30, M34, M39, M45, M50); numbers in them that the second build did not have, the citation numbers apart: 0; numbers of the second build no longer in them: 0. **The trace agrees with the brief**, which says that these fences bring in no number other than citation numbers. The reference list, which is not an entry, has 2 new entries, and their numbers are a year, a volume, pages and a DOI.

## 9. The two checks, before the first change and after the last

| | before | after |
|---|---|---|
| `.venv/bin/python -m pytest` | 195 passed in 2.27s | 195 passed in 2.24s |
| `.venv/bin/python reproduce/validate.py` | 232/232 passed; 0 failed; 0 errors | 232/232 passed; 0 failed; 0 errors |

'After' was run after the last change to every file of this pass but two: this file, which reports the run, and the command log, which is closed after it. The two checks are run once more on the tip after the closing commit; that result is in the message sent back.

## 10. Where the author opens the PDF and the two DOCX files

- The PDF to read, with the figures: `docs/submission/plosone/revision/review/CellWarp_PLOSONE_review_revised.pdf` (text on pages 1 to 30, Table 1 on page 9, Fig 1 to Fig 5 on pages 31 to 35, S1 Fig to S5 Fig on pages 36 to 40).
- The revised paper as a DOCX, with line numbers: `docs/submission/plosone/revision/review/CellWarp_PLOSONE_manuscript_revised.docx`.
- The changes at a glance: `docs/submission/plosone/revision/review/CellWarp_PLOSONE_manuscript_markup.docx` (a reading aid, not the file for upload).
- Where an entry of the two input files now stands: `docs/submission/plosone/revision/review/line_map.csv`.

## 11. Scripts changed in this pass, and why

| script | change | why |
|---|---|---|
| `text/src/proposed_inputs.py` | the 'Add' line of the References section is read in a general form: two references as before, or four with their order | the third issue adds four references |
| `text/src/check_revised_texts.py` | one check added: the string that the main input file says stands nowhere is counted in the three files | Part 1, step 4 |
| `text/src/compare_texts_with_second_build.py` | new | Part 1, step 3: the diff against the second build, and stop point 3 |
| `tables/src/compare_with_second_build.py` | new | Part 2: the cell-by-cell comparison of S13 Table and the md5 of the other files |
| `review/src/build_markup_docx.py` | Table 1 takes the widths of the revised copy, with the fixed layout | Part 4, step 2 |
| `review/src/check_table_widths.py` | measures both DOCX files; the header row in the weight its runs have | Part 4, step 2 |
| `review/src/build_review_pdf_review.py` | new: the copy of the canonical PDF script | Part 5 |
| `review/src/check_review_pdf.py` | new: the reading of the PDF | Part 5, step 5 |
| the other 19 scripts of the four `src/` folders (`fields/src/build_declarations.py`, `review/src/build_line_map.py`, `review/src/build_manuscript_docx_review.py`, `tables/src/apply_s13_public_changes.py`, `tables/src/build_S1.py`, `tables/src/build_S10.py`, `tables/src/build_S13.py`, `tables/src/build_S15.py`, `tables/src/build_S16.py`, `tables/src/build_S17.py`, `tables/src/build_S18.py`, `tables/src/build_layer2_dimension_table.py`, `tables/src/common.py`, `tables/src/compare_with_first_build.py`, `tables/src/copy_tables.py`, `tables/src/s13_compare_numeric.py`, `tables/src/s13_public_check.py`, `text/src/apply_main_text.py`, `text/src/apply_supporting_text.py`) | none | |

## 12. Commits of this pass on `plosone-revision`

- `5475b18` Revision plan: brief 10A, amendment 2
- `d7a180b` Revision brief 10A, third pass, step 0: the third issue of the two input files and of the changes of S13 public wording, as received
- `b986a1d` Revision brief 10A, third pass, Part 1: the three texts rebuilt from the third issue of the input files
- `2a12bc2` Revision brief 10A, third pass, Part 2: S13 Table rebuilt from the third issue of the changes file
- `eb0423a` Revision brief 10A, third pass, Part 4: the review copies rebuilt from the new text
- `07ebe9e` Revision brief 10A, third pass, Part 5: a review PDF of the revised paper
- `2c94f6f` Revision brief 10A, third pass, Part 6: the points to confirm
- Part 3 changed no file and has no commit.
- the closing commit, which holds this file, the notes and the command log, follows; its id is in the message sent back.
