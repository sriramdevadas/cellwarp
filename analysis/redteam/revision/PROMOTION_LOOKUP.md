# Promotion lookup: what promotion of the review copy will touch

Revision brief 10B, lookup, for the paper PONE-D-26-42571 (major revision). Made on 6 December 2026 in the clone on `plosone-revision`, whose tip was `fa7ec98` when the lookup began.

The lookup is read-only. It reports what the repository shows about the step that brief 10B will set: making the review copy under `docs/submission/plosone/revision/` the paper that the repository holds as canonical. It says which files that step would replace, what refers to them, which gates and tests would then pass or fail, what the builds need that is not tracked, and what the repository leaves open. No tracked file was changed, nothing was fixed and nothing was chosen. The dry run was made on an export of the tip in a scratch folder (Part F). The files written in the repository are this report, its nine tables and the command log, all of them new and all under `analysis/redteam/revision/`.

## How to read it

- Paths are written from the root of the clone. `revision/...` is short for `docs/submission/plosone/revision/...`, the **review copy**: the revised paper as the adviser checked it, 137 tracked files.
- A **canonical file** is the file outside the review copy that the gates, the tests and the maps of the repository treat as the paper's. The 39 canonical files that have a counterpart in the review copy lie in `docs/`, `docs/submission/plosone/`, `docs/submission/plosone/figures/`, `docs/supplementary_materials/` and `figures/submission/supplementary/`.
- **Promotion** is the step that brief 10B will set, in which the review copy takes the place of the canonical files. This lookup does not define it.
- The **four gates** are those of `scripts/run-gates.sh`: gate 1 is `reproduce/validate.py` (232 of 232 checks at the tip), gate 2 is `pytest` (195 passed), gate 3 is `scripts/build_submission_packet.py --verify` (30 of 30 pairs) and gate 4 is the md5 of the three texts against `reproduce/MANUSCRIPT_MD5` (3 of 3 pins).
- `MS:n` is line n of `manuscript_combined.txt` and `S1:n` is line n of `S1_Text.txt`; the text says each time whether the submitted or the revised file is meant.
- A quotation is written as a place and a text: `path:a-b` and then the words of lines a to b, joined by blanks; "…" marks where a quotation was cut. Every quotation of this report was compared with its file by script before the commit (Appendix A).
- B is bytes. The dates and times of commits are the author dates that git gives.
- The counts were computed by scripts whose texts are in the command log. The numbers that the brief itself gives (the seven commits, the nine rows, the ten documents) are written as it gives them.
- **Not settled** marks a question that the repository does not decide. What would settle it is said each time, and the items are gathered in a list near the end.
- "The brief 11 lookup" is `analysis/redteam/revision/DEPOSIT_LOOKUP.md` with its four tables. Where it holds a count that a part below needs, the count is cited, checked at the tip and not derived again.

## Tables beside this report

| Table | Part | Rows | One row is |
| --- | --- | ---: | --- |
| `promotion_file_map.csv` | A | 48 | a file of the review copy that is part of the paper or of its upload |
| `promotion_references.csv` | B | 714 | a line of a tracked file that names a canonical file, or a canonical producer or builder, by name or stem (710 rows), or names canonical files by a pattern (4 rows) |
| `promotion_validate_checks.csv` | C | 232 | a check of `reproduce/validate.py` |
| `promotion_tests.csv` | D | 44 | a test function of the nine files of `tests/` |
| `promotion_builder_constants.csv` | E | 135 | a constant, or a guard that one file has and the other lacks, of the canonical DOCX builder and of its copy in the review copy |
| `promotion_dry_run.csv` | F | 3,200 | a check, a test, a pair, a pin or a build of one run of the dry run |
| `promotion_documents.csv` | H | 210 | a line of one of ten documents that names a canonical file or prints a submitted value |
| `promotion_upload_set.csv` | I | 54 | an item uploaded in August, an item that is new in this revision, or another file of the review copy |
| `promotion_gate_order.csv` | L | 133 | in four parts: a file of one of the seven commits of 18 September (62 rows); a row of S13 Table with one of its source files under a gate folder (29); a block of the revision plan (17); a test of the revision plan by its code (25), which is an addition to what the brief asks |

Parts G, J and K are report only, as the brief sets them, and have no table. `COMMANDS_brief10b_lookup.log` holds every command of the lookup and, in its closing block, the texts of the scripts that wrote the tables and this report.

## In short

- **Step 0 and Step 0b.** The clone was as the brief expects: tip `fa7ec98`, clean apart from the four untracked result files, `195 passed in 1.97s` and 232 of 232, and the four gates passed (232 of 232, 195 passed, 30 of 30 pairs, 3 of 3 pins). The safety copy of the 39 recomputed basal-ganglia files is `~/Downloads/revision_bg_recomputed_results.tar` (107,837,440 B, sha256 `f93599dcad8759be16bcc28bf9893dac9b905772266cc8c6bf2ef6f860f4ca91`) with `revision_bg_recomputed_results.sha256.txt` beside it; all 39 members read back equal to their sources.
- **Part A, the file map.** Of the 137 tracked files of the review copy, 48 are part of the paper or of its upload. 25 replace a canonical file with other bytes (3 texts, 21 figure files, 1 field) and 4 tables are rebuilt in the place of one; 10 tables are byte copies of a canonical table under another name; 9 are new (4 tables, 4 figure files, 1 field). 31 of the 39 files that have a canonical file carry another file name than it. TIFF files were found for all five main figures, tracked, at 600 dpi where the canonical ones are at 300 dpi.
- **Part B, what refers to the canonical files.** 39 canonical files and 33 canonical scripts (29 of them producers that `reproduce/figure_script_map.md` or `MANIFEST.md` names) are named in 710 lines of 79 tracked files outside `analysis/redteam/` and the review copy; 4 more lines name canonical files by a pattern. The referring files by kind: gate 3, test 3, producer 19, builder 4, document 20, CI 0, other script 24, configuration 2, data or result file 4. No file of CI names any of them.
- **Part C, the 232 checks of gate 1.** 39 stand, 15 have a value that changed, 2 are no longer reported and 176 are not settled, 157 of them because none of the three rules of the brief decides. No check reads a canonical file of Part A, so gate 1 does not move when the texts, the tables and the figures are replaced. Of the 15 checks whose value changed, 7 read result files that promotion does not replace and go on passing on the submitted value; the other 8 read the vendored basal-ganglia files and fail once those hold the recomputed values. `validate.py` points into the paper 456 times, by the name of a section, a figure or a table and never by a line number.
- **Part D, the tests.** 44 functions in 9 files make 195 tests at the tip and 505 once the revised S13 Table is in place, because 3 functions are parametrised. 6 functions read a canonical file of Part A and 11 hold a constant pinned to content. Tests that fail: 1 of 195 in run 1; 12 of 505 in run 2; 17 of 505 in run 3; 17 of 505 in run 4.
- **Part E, the DOCX builder.** The copy in the review copy differs from the canonical builder in 38 places, 820 changed lines (493 added, 327 removed). For the copy to stand in the place of the canonical builder four things would have to be settled: its paths (lines 131 to 137), the structure file it reads, the md5 it checks the text against, and the name and place of its output. None of the three pins of `reproduce/MANUSCRIPT_MD5` equals the md5 of the review text that would replace the pinned file.
- **Part F, the dry run.** The baseline passed. Of the 3,200 rows of the table 75 failed, each in a group that Parts A to E predict: run 1: canonical builder 1, gate 2 1, gate 4 3; run 2: gate 2 12, gate 3 2, gate 4 3; run 3: gate 2 17, gate 3 8, gate 4 3; run 4: gate 1 8, gate 2 17. In run 1 the canonical builder refused to build, on the pin; the copy of the builder, pointed at the canonical path, built a DOCX whose 17 parts equal those of the tracked revised DOCX. Run 4 fails on exactly the 8 checks that section C3 of the brief 11 lookup predicts.
- **Part G, the figures.** 15 scripts under `revision/figures/src/` build the ten review figures, 13 of them copies of a canonical script. Two inputs of the builds are not tracked in this clone: four aggregate files that the Fig 5 build reads from another clone (54,770,068 B) and the Arial font of the system. `build_submission_tiffs.py` fixes 300 dpi and a pixel size for each figure; the review TIFF files are at 600 dpi and none has the page of its canonical figure. No figure was rebuilt, and the TIFF builder was not run.
- **Part H, the declarations and the documents.** `revision/fields/declarations_revised.txt` cites two lines of the manuscript, 136 and 134; both are right for the submitted manuscript, and the passages stand 20 lines lower in the revised one. Section 3 reads the same in the canonical and in the revised declarations. In the ten documents 96 lines name a canonical file and 73 print a submitted value of the census, 27 of them a value that the revision changed.
- **Part I, the upload set.** The record of August lists 28 items. 27 have a successor in the review copy: 17 with other bytes and 10 byte-equal, 20 under another file name and 7 under the same. 4 items are new (`S15_Table.csv`, `S16_Table.csv`, `S17_Table.csv` and `S18_Table.csv`). Without a successor in the review copy: coverletter.txt; coverletter.docx (took the place of coverletter.txt); Human Participants Research Checklist (added). A tracked file records the journal's rule for the names of figure files; none records one for the names of supporting-information files.
- **Part J, the marked-up copy.** The marked-up DOCX has the page and the margins of the revised DOCX (8.5 by 11 in). It differs in the size of type (11 pt against 12 pt), in line spacing (none set against double) and in having no line numbers and no page numbers. What it would take, by item: one constant for the size, a few lines for the spacing, and more for the line numbers and the page numbers, which the revised DOCX gets from two functions of the builder copy.
- **Part K, untracked files.** The static reading of the brief 11 lookup holds at the tip: 47 files (162,592,500 B) are needed in a record and not tracked, 11 rows (241,204,029 B) are not settled and 5 are not needed. No run of the dry run failed for want of a file that is not tracked.
- **Part L, three lookups for the text.** (1) The plan came first for all 29 pairs of a row of S13 Table and a source file under a gate folder (28 rows) and for all 25 tests of the revision plan. None of the seven commits of 18 September is a plan alone and none holds a result of a test that the plan specifies; their 62 files are 7 plans, 18 scripts, 30 inputs fetched or prepared before the tests and 7 other files. Of the 17 blocks of the revision plan 9 came before the first result file of their brief; the 8 that did not are all amendments, and one further amendment that is first by the order of the commits says of itself that it was written after numbers had been seen. (2) A tracked file holds the printed value of each of the nine rows; for T04, T09, T10 and T64 more than one file holds a candidate. (3) Two scripts and the inventory they write state how the 35 cell types were selected; no tracked file says how the markers of the column `matching_basis` were chosen.
- **Stop points.** None of the four was reached. Step 0 passed; the baseline of the dry run passed; no step was taken that needs a change to a tracked file, the network, a package, a window application or an analysis; and `validate.py` (232 of 232 checks) and the nine test files (44 functions) were read into the tables by script.

## Step 0. State at the start

- Branch `plosone-revision`, tip `fa7ec98`, as the brief states. `git status` showed the four untracked result files of `analysis/conserved_contribution/` and nothing else: `block1_form_a_results.json`, `block2_w3_results.json`, `block3_form_b_results.json`, `item1_retention_results.json`. (The command log of this lookup is ignored by `.gitignore:64:*.log`.)
- The two checks before the first step: `195 passed in 1.97s` and `232/232 passed | 0 failed | 0 errors`.
- The four gates on the working tree before the first step (`sh scripts/run-gates.sh all`, which writes nothing into the tree): 232 of 232, 195 passed, 30 of 30 pairs and 3 of 3 pins; its last line is "RESULT: all four gates ran and passed".
- The two checks after the last step: `195 passed in 1.92s` and `232/232 passed | 0 failed | 0 errors`.
- No stop point was reached. Step 0 passed (stop point 1). The baseline of the dry run came out as expected (stop point 2). No step needed a change to a tracked file, a network request, an installed package, a window application or an analysis (stop point 3); where a run that the brief does not allow would settle a question, the question is listed under "Items not settled" and the run was not made. `reproduce/validate.py` and the nine test files were read into the inventory by script in full: 232 of 232 entries of `CHECKS` and 44 of 44 test functions (stop point 4).

## Step 0b. The safety copy of the recomputed basal-ganglia results

- **Archive:** `~/Downloads/revision_bg_recomputed_results.tar`, 107,837,440 B, a plain tar, not compressed. sha256 `f93599dcad8759be16bcc28bf9893dac9b905772266cc8c6bf2ef6f860f4ca91`.
- **Content:** 39 files, 107,761,864 B together: the rows of `deposit_untracked_needed.csv` whose record is "basal ganglia" and that are needed in a record (39 rows, 107,761,864 B in that table). The member names are the paths as they stand under the mirror `data/revision/bg_mirror_counts_log1p/`.
- **Read back:** each of the 39 members was read out of the archive and compared with its source in the mirror, byte for byte, when the archive was written (2026-12-06 21:23:46) and again when this report was made: 39 of 39 equal both times.
- **Sums:** `~/Downloads/revision_bg_recomputed_results.sha256.txt` (88 lines, 6,550 B) holds the sha256 of the archive and of each of the 39 files, in the form that `shasum -a 256 -c` reads. The sums in it equal those computed again for this report.
- **The mirror:** nothing in it was changed. None of the 39 sources is newer than the archive; the folder is ignored by `.gitignore:2:data/` and holds no tracked file.
- The archive lies on the same volume as the clone, so it guards against the loss of the mirror folder and not against the loss of the disk. It is the only write of this lookup outside the repository apart from the scratch folder and the zip.

## Part A. The map of files (`promotion_file_map.csv`)

The review copy holds 137 tracked files. 48 of them are part of the paper or of its upload and have a row in `promotion_file_map.csv`; 37 are records of the builds; 42 are build or check scripts; 7 are inputs of a build that are not scripts; 3 are documents built from the text for review (the two DOCX files and the review PDF, which are in Parts E, I and J).

| Kind | Replaced (bytes differ) | Rebuilt (bytes differ) | Byte copy under a new name | New | All |
| --- | ---: | ---: | ---: | ---: | ---: |
| text | 3 | 0 | 0 | 0 | 3 |
| table | 0 | 4 | 10 | 4 | 18 |
| figure | 21 | 0 | 0 | 4 | 25 |
| field | 1 | 0 | 0 | 1 | 2 |
| **all** | 25 | 4 | 10 | 9 | 48 |

"Replaced" and "rebuilt" both mean that a canonical file exists and that its bytes differ from those of the review file; the table rows are called rebuilt because the brief calls them so. No row of the map is left without a canonical file or the word `new`.

**What the adviser expected, item by item.**

- *Texts.* Confirmed: `manuscript_combined.txt`, `S1_Text.txt` and `S2_Text.txt` under `revision/text/` stand for the three files of the same names in `docs/submission/plosone/`. The bytes differ in all three (manuscript_combined.txt 137,013 B against 104,756 B; S1_Text.txt 58,571 B against 40,043 B; S2_Text.txt 6,794 B against 6,703 B).
- *Tables.* Confirmed. Ten are byte copies under new names, and the 10 rows of `revision/tables/byte_copies.csv` name the same ten pairs: S2 to S9, S11 and S12 Table. S8 Table and S9 Table are the two former S9 files (`table_S9_genestd_standardization.csv` and `table_S9_schemeB_CPC1_markers.csv`). Four are rebuilt and differ from their canonical files: S1 Table for `table_S1.xlsx`, S10 Table for `table_S10_markernull.csv`, S13 Table for `table_S13_test_inventory.xlsx` and S14 Table for `table_S14_layer2_dimension.csv`. Four are new: S15 Table, S16 Table, S17 Table and S18 Table.
- *Figures.* Confirmed, and more than expected. The ten PDF files `revision/figures/out/Fig1.pdf` to `Fig5.pdf` and `S1_Fig.pdf` to `S5_Fig.pdf` stand for the five composites of `docs/submission/plosone/figures/` and the five files of `figures/submission/supplementary/`; all ten differ in bytes. Beside them the review copy holds a PNG of each of the ten figures (6 have a canonical PNG, which differs; 4 have none: `S1_Fig.png`, `S2_Fig.png`, `S3_Fig.png` and `S5_Fig.png`) and a TIFF of each of the five main figures (item 1 below).
- *Fields.* Confirmed: `revision/fields/declarations_revised.txt` stands for `docs/declarations.txt` (15,459 B against 11,584 B), and `revision/fields/ABSTRACT.txt` (2,118 B) is new: no canonical file holds the abstract alone.

**The eighteen tables.**

| Item | Review file (`revision/tables/`) | Canonical file (`docs/supplementary_materials/`) | Class | Script of the review copy |
| --- | --- | --- | --- | --- |
| S1 Table | `S1_Table.xlsx` | `table_S1.xlsx` | rebuilt | `src/build_S1.py` |
| S2 Table | `S2_Table.xlsx` | `table_S2.xlsx` | byte copy under a new name | `src/copy_tables.py` |
| S3 Table | `S3_Table.csv` | `table_S3.csv` | byte copy under a new name | `src/copy_tables.py` |
| S4 Table | `S4_Table.csv` | `table_S4.csv` | byte copy under a new name | `src/copy_tables.py` |
| S5 Table | `S5_Table.csv` | `table_S5.csv` | byte copy under a new name | `src/copy_tables.py` |
| S6 Table | `S6_Table.xlsx` | `Table_S6_CPC1_driver_genes.xlsx` | byte copy under a new name | `src/copy_tables.py` |
| S7 Table | `S7_Table.csv` | `table_S7_layer1_housekeeping_exclusion.csv` | byte copy under a new name | `src/copy_tables.py` |
| S8 Table | `S8_Table.csv` | `table_S9_genestd_standardization.csv` | byte copy under a new name | `src/copy_tables.py` |
| S9 Table | `S9_Table.csv` | `table_S9_schemeB_CPC1_markers.csv` | byte copy under a new name | `src/copy_tables.py` |
| S10 Table | `S10_Table.csv` | `table_S10_markernull.csv` | rebuilt | `src/build_S10.py` |
| S11 Table | `S11_Table.csv` | `table_S11_gene_conservation.csv` | byte copy under a new name | `src/copy_tables.py` |
| S12 Table | `S12_Table.csv` | `table_S12_software_environment.csv` | byte copy under a new name | `src/copy_tables.py` |
| S13 Table | `S13_Table.xlsx` | `table_S13_test_inventory.xlsx` | rebuilt | `src/build_S13.py (wording from apply_s13_public_changes.py)` |
| S14 Table | `S14_Table.csv` | `table_S14_layer2_dimension.csv` | rebuilt | `src/build_layer2_dimension_table.py` |
| S15 Table | `S15_Table.csv` | new | new | `src/build_S15.py` |
| S16 Table | `S16_Table.csv` | new | new | `src/build_S16.py` |
| S17 Table | `S17_Table.csv` | new | new | `src/build_S17.py` |
| S18 Table | `S18_Table.csv` | new | new | `src/build_S18.py` |

**The ten figures.** Canonical names in `docs/submission/plosone/figures/` (main) and `figures/submission/supplementary/` (supporting):

| Item | Canonical PDF | Canonical PNG | Canonical TIFF | Review files (`revision/figures/out/`) |
| --- | --- | --- | --- | --- |
| Fig 1 | `Fig1_configuration_conserved.pdf` | `Fig1_configuration_conserved.png` | `Fig1.tif` | `Fig1.pdf`, `Fig1.png`, `Fig1.tif` |
| Fig 2 | `Fig2_two_layers_bg.pdf` | `Fig2_two_layers_bg.png` | `Fig2.tif` | `Fig2.pdf`, `Fig2.png`, `Fig2.tif` |
| Fig 3 | `Fig3_configuration_robust.pdf` | `Fig3_configuration_robust.png` | `Fig3.tif` | `Fig3.pdf`, `Fig3.png`, `Fig3.tif` |
| Fig 4 | `Fig4_pertype_not_resolvable.pdf` | `Fig4_pertype_not_resolvable.png` | `Fig4.tif` | `Fig4.pdf`, `Fig4.png`, `Fig4.tif` |
| Fig 5 | `Fig5_conserved_identity_genes.pdf` | `Fig5_conserved_identity_genes.png` | `Fig5.tif` | `Fig5.pdf`, `Fig5.png`, `Fig5.tif` |
| S1 Fig | `figS1_pipeline_validation.pdf` | none (the review PNG is new) | no TIFF on either side | `S1_Fig.pdf`, `S1_Fig.png` |
| S2 Fig | `figS2_parameter_protocol_sensitivity.pdf` | none (the review PNG is new) | no TIFF on either side | `S2_Fig.pdf`, `S2_Fig.png` |
| S3 Fig | `figS3_bootstrap_rankings.pdf` | none (the review PNG is new) | no TIFF on either side | `S3_Fig.pdf`, `S3_Fig.png` |
| S4 Fig | `figS4_matched_scale_control.pdf` | `figS4_matched_scale_control.png` | no TIFF on either side | `S4_Fig.pdf`, `S4_Fig.png` |
| S5 Fig | `figS5_markernull.pdf` | none (the review PNG is new) | no TIFF on either side | `S5_Fig.pdf`, `S5_Fig.png` |

**Canonical files that the review copy does not replace.** Promotion as mapped here leaves these tracked files as they are; they are named because other files refer to them or because they sit beside files that change.

- `docs/supplementary_materials/`: `table_S8_marker_ortholog_retention.csv` (1,376 B), `MANIFEST.md` (3,552 B), `figure_S8_markernull.pdf` (24,130 B), `figure_S8_markernull.png` (120,377 B), `supplementary_legends.md` (574 B). The first is the S8 Table of an earlier layout (`docs/supplementary_materials/MANIFEST.md:46-47` "- 'table_S8_marker_ortholog_retention.csv': the S8 Table was cut from the current paper."); the review copy has no counterpart for it, and S8 Table of the revision is another file.
- `docs/submission/plosone/figures/`: `FIGURE_ASSEMBLY.md`, `Fig2C_bg_replication.pdf`, `Fig2C_bg_replication.png`, `Fig2C_bg_replication.tiff`, `build_fig2c_bg.py`, `build_main_figures.py`, `build_submission_tiffs.py`. The three `Fig2C_bg_replication` files are a panel, not a figure of the paper (`build_submission_tiffs.py` line 114: `NOT_A_SUBMISSION_FIGURE = "Fig2C_bg_replication"`); the three scripts are in Parts B and G.
- The sources and mirrors of an earlier layout: `figures/main/` (14 files), `figures/panels/` (108), `figures/supplementary/` (34) and the packet `docs/submission/figures_for_review/` (26). Gate 3 compares 30 pairs among these folders and the canonical files (Part F).

### A1. TIFF files of the five main figures

TIFF files exist in the review copy for all five main figures, and all five are tracked. Each is one RGB image with LZW compression at 600 dpi. The canonical TIFF files are at 300 dpi.

| Figure | Review TIFF | Tracked | Bytes | Pixels | dpi | Inches | Canonical TIFF | Bytes | Pixels | dpi | Inches |
| --- | --- | --- | ---: | --- | --- | --- | --- | ---: | --- | --- | --- |
| Fig 1 | `revision/figures/out/Fig1.tif` | yes | 1,015,300 | 4459 x 2677 | 600 | 7.432 x 4.462 | `Fig1.tif` | 337,886 | 2220 x 1248 | 300 | 7.400 x 4.160 |
| Fig 2 | `revision/figures/out/Fig2.tif` | yes | 1,768,048 | 4422 x 4885 | 600 | 7.370 x 8.142 | `Fig2.tif` | 539,834 | 2220 x 1860 | 300 | 7.400 x 6.200 |
| Fig 3 | `revision/figures/out/Fig3.tif` | yes | 598,868 | 4326 x 1980 | 600 | 7.210 x 3.300 | `Fig3.tif` | 245,284 | 2220 x 900 | 300 | 7.400 x 3.000 |
| Fig 4 | `revision/figures/out/Fig4.tif` | yes | 592,976 | 4465 x 1772 | 600 | 7.442 x 2.953 | `Fig4.tif` | 189,214 | 2220 x 960 | 300 | 7.400 x 3.200 |
| Fig 5 | `revision/figures/out/Fig5.tif` | yes | 1,920,582 | 4461 x 3668 | 600 | 7.435 x 6.113 | `Fig5.tif` | 630,936 | 1905 x 1644 | 300 | 6.350 x 5.480 |

The pages differ as well as the resolution: no review figure has the size in inches of its canonical figure. The one other TIFF under the canonical figures folder is `Fig2C_bg_replication.tiff`, the panel named above.

### A2. Records of the builds, by folder

37 files of the review copy are records of the builds and not part of the paper:

| Folder (under `revision/`) | Files | Names |
| --- | ---: | --- |
| `fields/` | 3 | `declarations.diff`, `declarations_report.txt`, `declarations_submitted.txt` |
| `figures/` | 1 | `figure_values.json` |
| `figures/out/` | 9 | `build_reports.json`, `check_report.json`, `compare_Fig1.png`, `compare_Fig2.png`, `compare_Fig3.png`, `compare_Fig4.png`, `compare_Fig5.png`, `contact_sheet.png`, `text_audit.json` |
| `review/` | 4 | `build_manuscript_docx_review.report.txt`, `line_map.csv`, `review_pdf_check.txt`, `table1_widths_check.txt` |
| `review/src/` | 1 | `build_manuscript_docx_review.diff` |
| `tables/` | 7 | `S10_Table_rule1_check.csv`, `S13_Table_second_build_cells.csv`, `S1_Table_changes.csv`, `byte_copies.csv`, `first_build_comparison.csv`, `second_build_comparison.csv`, `table_values.json` |
| `tables/src/` | 1 | `s13_public_changes_applied.csv` |
| `text/` | 11 | `S1_Text.diff`, `S2_Text.diff`, `apply_main_text.entries.json`, `apply_main_text.log`, `apply_supporting_text.entries.json`, `apply_supporting_text.log`, `check_revised_texts.log`, `manuscript_combined.diff`, `manuscript_structure.json`, `reference_map.csv`, `second_build_comparison.txt` |

The other files of the review copy that are not part of the paper: 42 build or check scripts (fields 1, figures 15, review 6, tables 15, text 5); 7 inputs that are not scripts (`revision/fields/src/da_entries_from_brief.md`, `revision/fields/src/da_entries_from_brief_pass2.md`, `revision/inputs/MAIN_TEXT_PROPOSED.md`, `revision/inputs/S13_PUBLIC_CHANGES.csv`, `revision/inputs/SUPPORTING_TEXT_PROPOSED.md`, `revision/tables/src/s13_public_text.csv`, `revision/tables/src/s13_public_text_other_cells.csv`); and the three documents built for review (`revision/review/CellWarp_PLOSONE_manuscript_markup.docx`, `revision/review/CellWarp_PLOSONE_manuscript_revised.docx`, `revision/review/CellWarp_PLOSONE_review_revised.pdf`).

Four of the records are read again by a builder of the review copy, so they are also inputs: `revision/text/apply_main_text.entries.json`, `revision/text/apply_supporting_text.entries.json`, `revision/text/manuscript_structure.json`, `revision/text/reference_map.csv`.

**Not settled in Part A:** nothing.

## Part B. Who refers to what (`promotion_references.csv`)

**What was searched.** The targets are the 39 canonical files of Part A and 33 canonical scripts: 29 producers that `reproduce/figure_script_map.md` or `MANIFEST.md` names for those files, and 4 scripts of which a script of the review copy is a copy (two of them are builders that read the canonical text). Each target was searched by its file name and by its stem (132 terms); a term counts where no letter, digit or underscore stands before or after it. 6 canonical files were searched by their full name alone, because their stems are too general to mean them (`Fig1.tif`, `Fig2.tif`, `Fig3.tif`, `Fig4.tif`, `Fig5.tif`, `declarations.txt`). The search read the 1,182 tracked text files outside `analysis/redteam/` and the review copy; 426 tracked files are binary and were not searched (png 220, pdf 121, npy 35, gz 14, xlsx 12, tif 10, npz 9, ttf 2, docx 2, tiff 1).

`promotion_references.csv` has 714 rows: 710 where a file names a target by name or stem, and 4 where a file names canonical files by a pattern (`table_S<any>` in `docs/supplementary_materials/MANIFEST.md` and `scripts/build_submission_packet.py`; `figS<any>` in `scripts/build_submission_packet.py`). Each row gives the target, the referring file, the line number, the line cut to 200 characters, the kind, and whether the name stands in code, in a string, in a comment or in running text.

**Kinds.** The six of the brief, decided by the path of the referring file: `gate` (the four files the brief names), `test` (under `tests/`), `CI` (under `.github/`), `builder` (a script that builds a document of the submission from the texts), `producer` (a script that is itself one of the targets), `document` (by its extension, with `CITATION.cff`, `.zenodo.json` and `LICENSE`). Three kinds were added for the files that are none of the six: `other script`, `configuration` (`.gitignore`, `pyproject.toml` and the like) and `data or result file`.

**Referring files by kind** (distinct files; first over all targets, then over the canonical files alone):

|  | gate | test | producer | builder | document | CI | other script | configuration | data or result file |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| referring files, all targets | 3 | 3 | 19 | 4 | 20 | 0 | 24 | 2 | 4 |
| referring files, canonical files of Part A | 2 | 3 | 15 | 4 | 16 | 0 | 8 | 1 | 1 |

Left out of the referring side and counted apart, as the brief asks: `analysis/redteam/` has 105 files that name a target (3,469 lines), and the review copy has 53 (622 lines).

**For each canonical file, the number of referring files by kind.** The last two columns are the files counted apart (files, then lines).

| Canonical file | gate | test | producer | builder | document | CI | other script | configuration | data or result file | all | lines | apart: red-team | apart: review copy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `docs/submission/plosone/manuscript_combined.txt` | 1 | 3 | 2 | 4 | 13 | 0 | 3 | 1 | 0 | 27 | 40 | 65 / 1011 | 25 / 145 |
| `docs/submission/plosone/S1_Text.txt` | 1 | 1 | 2 | 0 | 5 | 0 | 1 | 0 | 0 | 10 | 13 | 59 / 594 | 12 / 160 |
| `docs/submission/plosone/S2_Text.txt` | 1 | 0 | 1 | 0 | 4 | 0 | 1 | 0 | 0 | 7 | 10 | 40 / 139 | 11 / 43 |
| `docs/supplementary_materials/table_S1.xlsx` | 1 | 1 | 2 | 1 | 4 | 0 | 1 | 0 | 0 | 10 | 17 | 23 / 73 | 1 / 2 |
| `docs/supplementary_materials/table_S2.xlsx` | 1 | 1 | 2 | 1 | 4 | 0 | 1 | 0 | 0 | 10 | 20 | 7 / 15 | 2 / 2 |
| `docs/supplementary_materials/table_S3.csv` | 1 | 1 | 1 | 1 | 4 | 0 | 0 | 0 | 0 | 8 | 11 | 16 / 22 | 2 / 2 |
| `docs/supplementary_materials/table_S4.csv` | 1 | 1 | 1 | 1 | 4 | 0 | 0 | 0 | 0 | 8 | 9 | 17 / 39 | 2 / 2 |
| `docs/supplementary_materials/table_S5.csv` | 1 | 1 | 1 | 1 | 4 | 0 | 2 | 0 | 0 | 10 | 11 | 4 / 5 | 2 / 2 |
| `docs/supplementary_materials/Table_S6_CPC1_driver_genes.xlsx` | 1 | 1 | 2 | 1 | 4 | 0 | 0 | 0 | 0 | 9 | 18 | 6 / 7 | 2 / 2 |
| `docs/supplementary_materials/table_S7_layer1_housekeeping_exclusion.csv` | 1 | 1 | 0 | 1 | 3 | 0 | 0 | 0 | 0 | 6 | 7 | 10 / 14 | 2 / 2 |
| `docs/supplementary_materials/table_S9_genestd_standardization.csv` | 1 | 1 | 1 | 1 | 4 | 0 | 0 | 0 | 0 | 8 | 10 | 16 / 25 | 2 / 2 |
| `docs/supplementary_materials/table_S9_schemeB_CPC1_markers.csv` | 1 | 1 | 1 | 0 | 4 | 0 | 0 | 0 | 0 | 7 | 7 | 5 / 6 | 2 / 2 |
| `docs/supplementary_materials/table_S10_markernull.csv` | 1 | 1 | 1 | 1 | 3 | 0 | 0 | 0 | 0 | 7 | 8 | 21 / 60 | 1 / 1 |
| `docs/supplementary_materials/table_S11_gene_conservation.csv` | 1 | 1 | 1 | 1 | 3 | 0 | 1 | 0 | 0 | 8 | 10 | 11 / 14 | 4 / 5 |
| `docs/supplementary_materials/table_S12_software_environment.csv` | 1 | 1 | 0 | 1 | 3 | 0 | 0 | 0 | 0 | 6 | 8 | 6 / 7 | 2 / 2 |
| `docs/supplementary_materials/table_S13_test_inventory.xlsx` | 0 | 2 | 1 | 0 | 4 | 0 | 0 | 0 | 0 | 7 | 9 | 25 / 291 | 2 / 129 |
| `docs/supplementary_materials/table_S14_layer2_dimension.csv` | 0 | 0 | 1 | 0 | 5 | 0 | 0 | 0 | 1 | 7 | 8 | 12 / 100 | 1 / 2 |
| `docs/submission/plosone/figures/Fig1_configuration_conserved.pdf` | 0 | 0 | 2 | 1 | 2 | 0 | 0 | 0 | 0 | 5 | 5 | 1 / 2 | 0 / 0 |
| `docs/submission/plosone/figures/Fig1_configuration_conserved.png` | 0 | 0 | 2 | 1 | 3 | 0 | 0 | 0 | 0 | 6 | 6 | 3 / 10 | 0 / 0 |
| `docs/submission/plosone/figures/Fig1.tif` | 0 | 0 | 1 | 0 | 2 | 0 | 0 | 0 | 0 | 3 | 5 | 1 / 1 | 1 / 1 |
| `docs/submission/plosone/figures/Fig2_two_layers_bg.pdf` | 0 | 0 | 2 | 1 | 2 | 0 | 0 | 0 | 0 | 5 | 6 | 1 / 2 | 0 / 0 |
| `docs/submission/plosone/figures/Fig2_two_layers_bg.png` | 0 | 0 | 2 | 1 | 2 | 0 | 0 | 0 | 0 | 5 | 6 | 3 / 11 | 0 / 0 |
| `docs/submission/plosone/figures/Fig2.tif` | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 2 | 3 | 1 / 1 | 1 / 1 |
| `docs/submission/plosone/figures/Fig3_configuration_robust.pdf` | 0 | 0 | 2 | 1 | 2 | 0 | 0 | 0 | 0 | 5 | 5 | 1 / 2 | 0 / 0 |
| `docs/submission/plosone/figures/Fig3_configuration_robust.png` | 0 | 0 | 2 | 1 | 2 | 0 | 0 | 0 | 0 | 5 | 5 | 3 / 10 | 0 / 0 |
| `docs/submission/plosone/figures/Fig3.tif` | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 2 | 2 | 1 / 1 | 1 / 1 |
| `docs/submission/plosone/figures/Fig4_pertype_not_resolvable.pdf` | 0 | 0 | 2 | 1 | 2 | 0 | 0 | 0 | 0 | 5 | 5 | 1 / 1 | 0 / 0 |
| `docs/submission/plosone/figures/Fig4_pertype_not_resolvable.png` | 0 | 0 | 2 | 1 | 2 | 0 | 0 | 0 | 0 | 5 | 5 | 3 / 7 | 0 / 0 |
| `docs/submission/plosone/figures/Fig4.tif` | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 2 | 2 | 1 / 1 | 1 / 1 |
| `docs/submission/plosone/figures/Fig5_conserved_identity_genes.pdf` | 0 | 0 | 2 | 1 | 2 | 0 | 0 | 0 | 0 | 5 | 6 | 1 / 2 | 0 / 0 |
| `docs/submission/plosone/figures/Fig5_conserved_identity_genes.png` | 0 | 0 | 2 | 1 | 3 | 0 | 0 | 0 | 0 | 6 | 7 | 3 / 10 | 0 / 0 |
| `docs/submission/plosone/figures/Fig5.tif` | 0 | 0 | 1 | 0 | 2 | 0 | 0 | 0 | 0 | 3 | 4 | 1 / 4 | 1 / 1 |
| `figures/submission/supplementary/figS1_pipeline_validation.pdf` | 1 | 1 | 1 | 1 | 2 | 0 | 0 | 0 | 0 | 6 | 8 | 4 / 10 | 0 / 0 |
| `figures/submission/supplementary/figS2_parameter_protocol_sensitivity.pdf` | 1 | 1 | 2 | 1 | 2 | 0 | 2 | 0 | 0 | 9 | 13 | 4 / 12 | 0 / 0 |
| `figures/submission/supplementary/figS3_bootstrap_rankings.pdf` | 1 | 1 | 2 | 1 | 4 | 0 | 0 | 0 | 0 | 9 | 16 | 3 / 7 | 1 / 1 |
| `figures/submission/supplementary/figS4_matched_scale_control.pdf` | 1 | 1 | 2 | 1 | 1 | 0 | 0 | 0 | 0 | 6 | 12 | 4 / 8 | 1 / 1 |
| `figures/submission/supplementary/figS4_matched_scale_control.png` | 1 | 1 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 8 | 4 / 7 | 1 / 1 |
| `figures/submission/supplementary/figS5_markernull.pdf` | 1 | 1 | 1 | 1 | 5 | 0 | 0 | 0 | 0 | 9 | 13 | 7 / 14 | 0 / 0 |
| `docs/declarations.txt` | 0 | 0 | 0 | 0 | 4 | 0 | 0 | 0 | 0 | 4 | 4 | 23 / 54 | 2 / 4 |

Every canonical file is named by at least one file outside the two folders.

**The gates, the tests and CI.** These are the referring files whose reading of a name can make a gate fail:

| Kind | Referring file | Rows | Canonical files named | Canonical scripts named | Where the names stand | Lines |
| --- | --- | ---: | ---: | ---: | --- | --- |
| gate | `reproduce/MANUSCRIPT_MD5` | 3 | 3 | 0 | text 3 | 1, 2, 3 |
| gate | `reproduce/validate.py` | 5 | 0 | 4 | comment 4, string 1 | 221, 281, 979, 1670, 1835 |
| gate | `scripts/build_submission_packet.py` | 30 | 18 | 5 | string 29, comment 1 | 7, 8, 12, 14, 15, 17, 19, 79, 81, 83, 85, 90, 92, 94 … |
| gate | `scripts/run-gates.sh` | 0 | 0 | 0 | names no target |  |
| test | `tests/test_submission_packet_consistency.py` | 27 | 21 | 2 | comment 9, string 18 | 32, 33, 34, 35, 53, 55, 57, 59, 61, 62, 64, 65, 69, 71 … |
| test | `tests/test_table1_callouts.py` | 2 | 2 | 0 | string 2 | 38, 39 |
| test | `tests/test_tabula_microcebus_metadata.py` | 1 | 1 | 0 | string 1 | 12 |

No file under `.github/` names a target (0 rows of kind CI): `.github/workflows/gates.yml` starts the four gates through `scripts/run-gates.sh`, and neither names a file of the paper. `reproduce/validate.py` names no canonical file; it names 4 canonical scripts, in comments and in one reference text (`make_figure7.py`, `build_layer2_dimension_table.py`, `genestd_standardization.py`, `build_main_figures.py`), and none of its 232 checks reads a canonical file (Part C). The names that a gate reads as paths are those of `reproduce/MANUSCRIPT_MD5` (the three texts), of `scripts/build_submission_packet.py` and of the two test files.

**For each canonical script, the number of referring files by kind.**

| Canonical script | Why a target | gate | test | producer | builder | document | CI | other script | configuration | data or result file | all | apart: red-team | apart: review copy |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `analysis/biological_predictors/biological_predictors.py` | producer | 0 | 0 | 0 | 0 | 4 | 0 | 2 | 0 | 1 | 7 | 14 / 81 | 0 / 0 |
| `analysis/ranking_replication/ranking_replication_analysis.py` | producer | 0 | 0 | 0 | 0 | 2 | 0 | 1 | 0 | 0 | 3 | 1 / 1 | 0 / 0 |
| `scripts/create_table_S1.py` | producer | 0 | 0 | 0 | 0 | 3 | 0 | 1 | 0 | 0 | 4 | 2 / 2 | 0 / 0 |
| `scripts/46_synthesis_pass_supplementary_table_edits.py` | producer | 1 | 0 | 1 | 0 | 4 | 0 | 1 | 0 | 0 | 7 | 2 / 2 | 0 / 0 |
| `analysis/simulation_study/simulation_study.py` | producer | 0 | 0 | 1 | 0 | 4 | 0 | 6 | 0 | 0 | 11 | 18 / 37 | 0 / 0 |
| `analysis/bootstrap_rankings/bootstrap_ranking_analysis.py` | producer | 0 | 0 | 2 | 0 | 2 | 0 | 1 | 0 | 0 | 5 | 6 / 11 | 1 / 1 |
| `scripts/create_table_S2.py` | producer | 0 | 0 | 1 | 0 | 4 | 0 | 1 | 0 | 0 | 6 | 0 / 0 | 0 / 0 |
| `analysis/cellhint_investigation/investigate_rank_reversal.py` | producer | 0 | 0 | 0 | 0 | 2 | 0 | 1 | 0 | 0 | 3 | 4 / 5 | 0 / 0 |
| `analysis/harmonized_replication/harmonized_replication.py` | producer | 0 | 0 | 0 | 0 | 2 | 0 | 3 | 0 | 1 | 6 | 7 / 19 | 0 / 0 |
| `scripts/08_cell_type_inventory.py` | producer | 0 | 0 | 0 | 0 | 4 | 0 | 1 | 0 | 0 | 5 | 1 / 1 | 0 / 0 |
| `scripts/generate_table_S6.py` | producer | 0 | 0 | 1 | 0 | 4 | 0 | 1 | 0 | 0 | 6 | 8 / 9 | 0 / 0 |
| `analysis/sensitivity_analyses/layer1_exclusion.py` | producer | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 2 | 18 / 69 | 0 / 0 |
| `analysis/sensitivity_analyses/genestd_standardization.py` | producer | 1 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 4 | 9 / 12 | 3 / 4 |
| `analysis/sensitivity_analyses/markernull.py` | producer | 0 | 0 | 0 | 0 | 5 | 0 | 0 | 0 | 0 | 5 | 22 / 81 | 6 / 11 |
| `analysis/conserved_contribution/make_table_s11.py` | producer | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 3 | 0 / 0 | 0 / 0 |
| `analysis/conserved_contribution/run_gate.py` | producer | 0 | 0 | 0 | 0 | 3 | 0 | 5 | 0 | 0 | 8 | 14 / 28 | 1 / 1 |
| `scripts/table1_formatting.py` | producer | 0 | 1 | 1 | 0 | 4 | 0 | 0 | 0 | 0 | 6 | 0 / 0 | 0 / 0 |
| `analysis/layer2_dimension_table/build_layer2_dimension_table.py` | producer | 1 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 4 | 4 / 9 | 1 / 2 |
| `docs/submission/plosone/figures/build_main_figures.py` | producer | 1 | 0 | 3 | 0 | 4 | 0 | 1 | 0 | 0 | 9 | 12 / 42 | 3 / 5 |
| `scripts/generate_phase2_figures.py` | producer | 0 | 0 | 0 | 0 | 3 | 0 | 2 | 0 | 1 | 6 | 6 / 17 | 2 / 4 |
| `scripts/generate_phase1_figures.py` | producer | 0 | 0 | 0 | 0 | 3 | 0 | 2 | 0 | 0 | 5 | 13 / 86 | 4 / 10 |
| `docs/submission/plosone/figures/build_submission_tiffs.py` | producer | 0 | 0 | 1 | 0 | 2 | 0 | 0 | 0 | 0 | 3 | 2 / 3 | 1 / 1 |
| `scripts/generate_phase3_figures.py` | producer | 1 | 1 | 2 | 0 | 4 | 0 | 1 | 0 | 0 | 9 | 10 / 58 | 3 / 10 |
| `docs/submission/plosone/figures/build_fig2c_bg.py` | producer | 0 | 0 | 2 | 0 | 3 | 0 | 1 | 0 | 0 | 6 | 8 / 20 | 2 / 4 |
| `analysis/conserved_contribution/make_figure7.py` | producer | 1 | 0 | 2 | 0 | 5 | 0 | 2 | 0 | 1 | 11 | 9 / 44 | 4 / 14 |
| `scripts/build_submission_figures.py` | producer | 0 | 0 | 1 | 0 | 4 | 0 | 1 | 0 | 0 | 6 | 7 / 32 | 4 / 7 |
| `scripts/56_add_figs2_panel_f.py` | producer | 0 | 0 | 1 | 0 | 3 | 0 | 1 | 0 | 0 | 5 | 13 / 72 | 2 / 5 |
| `scripts/composite_figS3.py` | producer | 0 | 0 | 1 | 0 | 6 | 0 | 1 | 0 | 0 | 8 | 10 / 28 | 2 / 5 |
| `scripts/49_build_figS7_matched_scale.py` | producer | 1 | 0 | 2 | 0 | 3 | 0 | 0 | 0 | 0 | 6 | 13 / 30 | 2 / 5 |
| `analysis/expanded_negative_controls/negative_control_figure.py` | copied | 0 | 0 | 1 | 0 | 1 | 0 | 2 | 0 | 0 | 4 | 6 / 14 | 2 / 4 |
| `scripts/polish_figS7.py` | copied | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 6 / 31 | 2 / 5 |
| `docs/submission/plosone/build_manuscript_docx.py` | copied; builder | 0 | 0 | 0 | 0 | 4 | 0 | 0 | 2 | 0 | 6 | 6 / 13 | 3 / 6 |
| `docs/submission/plosone/build_review_pdf.py` | copied; builder | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 0 | 2 | 5 / 13 | 1 / 1 |

**Limits of the search.** It finds a name where a tracked text file spells it. It does not find a name that a script puts together at run time (the four pattern rows are the places where a pattern was seen), and it does not look inside binary files.

**Not settled in Part B:** nothing.

## Part C. The gate that pins numbers (`promotion_validate_checks.csv`)

`reproduce/validate.py` was parsed, not run: its list `CHECKS` has 232 entries, and the table has one row for each. The checks read 42 files. **None of the 232 checks reads a canonical file of Part A.** 26 read the vendored basal-ganglia files under `docs/submission/plosone/figures/bg_results/`, which lie under the canonical figures folder and are not figures; 14 read `analysis/layer2_dimension_table/table_S14_summary.json`, the summary that the producer of the canonical S14 Table writes beside it.

**How the class was decided.** By the three rules of the brief, in their order, and by nothing else but the check's own label.

- *Rule 1:* the file the check reads is a source file of a row of `s13_inventory_closed_v2.csv`, and the field it reads is the source field of that row or one of the fields that the source field names.
- *Rule 2:* failing that, the label or the reference text of the check names a test number (`T` and digits) that the closed inventory holds.
- *Rule 3:* failing that, the check expects one value, and that value is a submitted value or a submitted raw p of `census_stale_values.csv`, equal as written or equal when rounded to the digits of the submitted value.
- Where a rule names a row, the class is read from the number that the row prints in the revised S13 Table, in the column (Value, Raw p or n) that the check's number belongs to: `stands` if the printed number equals the expected value at the digits of the check, or meets the check's condition where the check is an inequality; `value changed` otherwise. The cells were read from `revision/tables/S13_Table.xlsx`; 354 of 354 single-number cells of Value and Raw p agree with the closed inventory.
- The 26 checks on the vendored basal-ganglia files carry the reading of the brief 11 lookup (below) and were not derived again.

**1. Counts by class and by rule.**

| Decided by | stands | value changed | no longer reported | not settled | all |
| --- | ---: | ---: | ---: | ---: | ---: |
| rule 1 | 21 | 0 | 0 | 1 | 22 |
| rule 2 | 3 | 3 | 0 | 0 | 6 |
| rule 3 | 10 | 4 | 0 | 0 | 14 |
| rule 3 finds the number, the label names another quantity | 0 | 0 | 0 | 5 | 5 |
| carried from the brief 11 lookup (C3) | 5 | 8 | 0 | 13 | 26 |
| the check's own label | 0 | 0 | 2 | 0 | 2 |
| no rule decides | 0 | 0 | 0 | 157 | 157 |
| **all** | 39 | 15 | 2 | 176 | 232 |

- **stands, 39:** checks 1, 3 to 6, 14 and 15, 17, 22 and 23, 31, 34, 45, 47, 49, 53, 57, 72, 78, 82, 88, 90 and 91, 93, 95 and 96, 98, 101 and 102, 105, 112, 114, 125, 128, 133 and 134, 152, 203, 224. Each row of the table gives the cell of the revised S13 Table or the line of the revised manuscript.
- **value changed, 15:** the table below.
- **no longer reported, 2:** checks 63 and 135. No rule names a row for them, and the reference text of each begins with the words "No manuscript value" (63: "Simulation sweep: zero-spread negative control near zero"; 135: "Ribosomal exclusion actually removed the ribosomal drivers"). By the same words the quantity was not in the submitted paper either: the class says here that the paper holds no value for the check, not that the revision took a value out. The same words begin the reference text of check 133, for which a rule names a row (133: rule 1, class `stands`).
- **not settled, 176:** see the end of this part.

The 15 checks whose value changed:

| Check | Label | Expects | The revised paper reports | Place | Result file and field that hold it | By |
| ---: | --- | --- | --- | --- | --- | --- |
| 9 | CellMarker enrichment fold | 4.49, tolerance 0.1 | 4.164 | S13 Table, cell G34 (row T34, column Value): 4.164 | analysis/redteam/revision/rv25_marker_split_t34_t35.json: before_and_after_the_split.T34.split_on (as_the_script_stores_them.fold; p) [the number stands in analysis/redteam/revision/rv25_marker_split_t34_t35.json: before_and_after_the_split.T34.split_on.fold; before_and_after_the_split.T34.split_on.as_the_script_stores_them.fold (and 3 more)] | rule 3 |
| 44 | BG Human-Macaque: identity-marker driver count (W2) | 18, tolerance 0 | 11 | MS:186 ("11 of 55") | data/revision/bg_mirror_counts_log1p/analysis/bg/results/layer2_results_Human_Macaque.json (git-ignored); tracked record of the value: analysis/redteam/revision/rv6_bg_quoted_numbers.json: W2_schemeB.rank1_class_counts.canonical identity marker | C3 |
| 46 | BG Human-Macaque (M. mulatta restricted): identity-marker driver count (W2) | 25, tolerance 0 | 24 | MS:186 ("24 of 54") | data/revision/bg_mirror_counts_log1p/analysis/bg/results_mulatta/layer2_results_Human_Macaque.json (git-ignored); tracked record of the value: analysis/redteam/revision/rv6_bg_quoted_numbers.json: W2_schemeB.rank1_class_counts.canonical identity marker | C3 |
| 48 | BG Macaque-Marmoset (M. mulatta restricted): identity-marker driver count (W2) | 8, tolerance 0 | 10 | MS:186 ("10 of 51") | data/revision/bg_mirror_counts_log1p/analysis/bg/results_mulatta/layer2_results_Macaque_Marmoset.json (git-ignored); tracked record of the value: analysis/redteam/revision/rv6_bg_quoted_numbers.json: W2_schemeB.rank1_class_counts.canonical identity marker | C3 |
| 52 | BG Human-Marmoset: identity-marker driver count (W2) | 7, tolerance 0 | 9 | MS:186 ("9 of 52") | data/revision/bg_mirror_counts_log1p/analysis/bg/results/layer2_results_Human_Marmoset.json (git-ignored); tracked record of the value: analysis/redteam/revision/rv6_bg_quoted_numbers.json: W2_schemeB.rank1_class_counts.canonical identity marker | C3 |
| 56 | BG Macaque-Marmoset: identity-marker driver count (W2) | 5, tolerance 0 | 8 | MS:186 ("8 of 52") | data/revision/bg_mirror_counts_log1p/analysis/bg/results/layer2_results_Macaque_Marmoset.json (git-ignored); tracked record of the value: analysis/redteam/revision/rv6_bg_quoted_numbers.json: W2_schemeB.rank1_class_counts.canonical identity marker | C3 |
| 106 | Mouse lemur: obs/null | 0.3463, tolerance 0.001 | 0.344477 | S13 Table, cell G14 (row T13, column Value): 0.344477 | analysis/redteam/revision/rv11_mouse_lemur_rebuild.json: corrected.p_value [the number stands in analysis/redteam/revision/rv11_mouse_lemur_rebuild.json: corrected.obs_null_ratio] | rule 2 |
| 113 | Matched-scale: human-mouse 6-type permutation p | 0.0035, tolerance 0.001 | 0.00277778 | S13 Table, cell H18 (row T17, column Raw p): 0.00277778 | analysis/redteam/revision/rv19_exact_p_six_landmarks.json: tests.c_scripts09.exact.exact_p [the number stands in analysis/redteam/revision/rv19_exact_p_six_landmarks.json: tests.c_scripts09.exact.exact_p; tests.c_scripts15.exact.exact_p (and 2 more)] | rule 2 |
| 115 | Matched-scale: human-human 6-type permutation p | 0.0088, tolerance 0.001 | 0.00833333 | S13 Table, cell H17 (row T16, column Raw p): 0.00833333 | analysis/redteam/revision/rv19_exact_p_six_landmarks.json: tests.d_s4_control.exact.exact_p [the number stands in analysis/redteam/revision/rv19_exact_p_six_landmarks.json: tests.d_s4_control.exact.exact_p; verdicts.d_s4_control.exact_p] | rule 2 |
| 136 | Cross-atlas CI (Sun2023): rho as read from the source artifact | 0.1464, tolerance 0.0001 | 0.189286 | S13 Table, cell G26 (row T25, column Value): 0.189286 | analysis/redteam/gate1/followup/v8_matched_n_reruns.json; output/validation/sun2023_replication_expanded/ranking_comparison.csv: rows.Sun2023.primary_matched_n_residuals; column sun2023_residual | rule 3 |
| 140 | Cross-atlas CI (PanSci): rho as read from the source artifact | 0.1941, tolerance 0.0001 | 0.141176 | S13 Table, cell G27 (row T26, column Value): 0.141176 | analysis/redteam/gate1/followup/v8_matched_n_reruns.json; output/validation/pansci_replication/ranking_comparison.csv: rows.PanSci.primary_matched_n_residuals; column pansci_residual | rule 3 |
| 144 | Cross-atlas CI (pan-Census): rho as read from the source artifact | -0.0525, tolerance 0.0001 | -0.304348 | S13 Table, cell G29 (row T28, column Value): -0.304348 | analysis/redteam/revision/rv10_pan_census_rebuild.json: step4_ranking_at_matched_n_as_V8.corrected.primary_matched_n_residuals; step3_corrected.per_type_residuals [the number stands in analysis/redteam/revision/rv10_pan_census_rebuild.json: step4_ranking_at_matched_n_as_V8.corrected.matched_n_rho; reading_rules.ranking_correlation.rho] | rule 3 |
| 163 | Ontology restriction: restricted margin wider than full-set margin | 34, tolerance 0 | 17 | S1:106 ("17 of those 36 cells") | data/revision/bg_mirror_counts_log1p/analysis/bg/results/ontology_restriction_results.json (git-ignored); tracked record of the value: analysis/redteam/revision/rv6_bg_quoted_numbers.json: summary.n_restricted_margin_wider_than_full | C3 |
| 164 | Ontology restriction: k=1 direction, non-corroborated higher | 11, tolerance 0 | 3 | S1:108 ("9 of 12 at k = 1") | data/revision/bg_mirror_counts_log1p/analysis/bg/results/ontology_restriction_results.json (git-ignored); tracked record of the value: analysis/redteam/revision/rv6_bg_quoted_numbers.json: summary.direction_counts_by_k.1.non_corroborated_higher | C3 |
| 165 | Ontology restriction: k=5 direction, corroborated higher | 11, tolerance 0 | 7 | S1:108 ("7 of 12 combinations at k = 5") | data/revision/bg_mirror_counts_log1p/analysis/bg/results/ontology_restriction_results.json (git-ignored); tracked record of the value: analysis/redteam/revision/rv6_bg_quoted_numbers.json: summary.direction_counts_by_k.5.corroborated_higher | C3 |

7 of these 15 (checks 9, 106, 113, 115, 136, 140 and 144) read result files that promotion of the review copy does not replace, so they went on passing in every run of Part F: as the gate stands it would keep confirming the submitted value of a quantity for which the revised paper prints another. The other 8 are the checks on the vendored basal-ganglia files (run 4 of Part F).

**2. The four checks whose reference text says "Must FAIL to pass".**

| Check | Line of `validate.py` | Label | Expects | Class |
| ---: | ---: | --- | --- | --- |
| 78 | 723 | Marker-null Ward K=15: no longer clears p = 0.05 | in the range [0.05, 1.0] | stands |
| 90 | 837 | Layer 2: pre-rotation k=1 is NOT significant | in the range [0.05, 1.0] | stands |
| 133 | 1253 | Ribosomal-excluded Layer 2: pre-rotation k=1 is NOT significant | in the range [0.05, 1.0] | stands |
| 134 | 1263 | Ribosomal-excluded Layer 2: post-rotation k=1 is NOT significant | in the range [0.05, 1.0] | stands |

**3. Where `validate.py` quotes or points into the text of the manuscript.**

`validate.py` cites no line number of the manuscript. It points into the text by the name of a section, a figure, a table or a supporting text, and by quoted phrases: 456 such pointers in the labels and reference texts of 224 checks and in the comments that belong to them (385 in labels and reference texts, 71 in comments). Each was resolved against the submitted and the revised texts by script: a numbered section of Results by its number and heading, a figure or table by its caption, a section of Methods or of S1 Text by its heading, a quoted phrase by search.

| Pointer to | stands | stands, heading reworded | stands, legend changed | stands, title reworded | does not stand | does not stand in either text | in neither | names another table in the revised text | names no heading of either text | the name carries another title in the revised text | all |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Abstract | 5 |  |  |  |  |  |  |  |  |  | 5 |
| Methods | 47 |  |  |  |  |  |  |  | 6 |  | 53 |
| S1 Text | 105 |  |  | 1 |  |  |  |  |  |  | 106 |
| Table 1 |  |  |  |  |  |  |  | 5 |  |  | 5 |
| main figure |  |  | 81 |  |  | 3 |  |  |  | 7 | 91 |
| quoted phrase | 13 |  |  |  | 2 |  | 5 |  |  |  | 20 |
| section of Results | 85 | 34 |  |  |  | 2 |  |  |  |  | 121 |
| supporting figure |  |  | 10 |  |  |  |  |  |  |  | 10 |
| supporting table | 1 |  | 39 |  |  |  |  |  |  | 5 | 45 |
| **all** | 256 | 34 | 130 | 1 | 2 | 5 | 5 | 5 | 6 | 12 | 456 |

421 pointers stand in the revised text as written, some with a reworded heading or a changed legend; 35 do not stand as written. Those 35, grouped by what is written:

| Pointer to | Written | Checks | Verdict | What the texts hold |
| --- | --- | --- | --- | --- |
| main figure | `Fig 7A` | 14 and 15 | does not stand in either text | no caption "Fig 7." in either text |
| quoted phrase | `'vs both'` | 23 | in neither | in neither the submitted nor the revised texts |
| quoted phrase | `'vs one'` | 23 | in neither | in neither the submitted nor the revised texts |
| main figure | `Fig 4C` | 58 to 60 | the name carries another title in the revised text | submitted line 93 "Per-type divergence rankings are precise within an atlas but not resolvable across atlases."; revised line 97 "Rankings by Procrustes residual are stable within an atlas but do not reproduce across atlases." (nearest title in the revised text: Fig 4, line 97, similarity 0.63) |
| section of Results | `Results section 8` | 61 and 62 | does not stand in either text | no section of that number in either text (5 sections in both) |
| Table 1 | `Table 1` | 101, 106, 112, 114 | names another table in the revised text | "Table 1" stands on 0 lines of the submitted text; in the revised text Table 1 is a table of the main text (line 100: Agreement of per-type rankings between the primary pair and four further atlas pairs.) |
| supporting table | `S9 Table` | 172 to 175 | the name carries another title in the revised text | submitted line 330 "Layer-1 coherence, per-type ranking, and CPC1 driver composition under per-gene standardization."; revised line 375 "Rank-1 CPC1 driver genes under per-gene standardization (Scheme B)." (nearest title in the revised text: S8 Table, line 372, similarity 0.73) |
| quoted phrase | `'52 to 55 matched cell types, a few hundred to over 100,000 cells each'` | 176 | in neither | in neither the submitted nor the revised texts |
| Methods | `Methods (mouse-lemur extension)` | 181 to 185 | names no heading of either text | no heading of Methods is named "mouse-lemur extension" in either text (submitted: Ethics statement; Data and cell-type matching; The Procrustes framework; The two-layer decomposition; Primate replication (basal ganglia); Simulation; Statistical analysis; Conserved-contribution and identity-gene analysis; Data and code availability; Use of generative AI; revised: Ethics statement; Data and cell-type matching; The Procrustes framework; The two-layer decomposition; Primate replication (basal ganglia); Simulation; Analyses added after submission; Statistical analysis; Conserved-contribution and identity-gene analysis; Data and code availability; Use of generative AI) |
| main figure | `Fig 4A` | 186, 188, 220 | the name carries another title in the revised text | submitted line 93 "Per-type divergence rankings are precise within an atlas but not resolvable across atlases."; revised line 97 "Rankings by Procrustes residual are stable within an atlas but do not reproduce across atlases." (nearest title in the revised text: Fig 4, line 97, similarity 0.63) |
| quoted phrase | `'All 35 types classified stable (95% CI width <= 10)'` | 186 | in neither | in neither the submitted nor the revised texts |
| quoted phrase | `'the pooled replication and the two non-replications sit 0.382 to 0.474 above theirs'` | 212 and 214 | does not stand | submitted S1:50; not in the revised texts |
| main figure | `Fig 4B` | 230 | the name carries another title in the revised text | submitted line 93 "Per-type divergence rankings are precise within an atlas but not resolvable across atlases."; revised line 97 "Rankings by Procrustes residual are stable within an atlas but do not reproduce across atlases." (nearest title in the revised text: Fig 4, line 97, similarity 0.63) |
| Methods | `Methods §Mechanistic null tests` | 12 | names no heading of either text | no heading of Methods is named "Mechanistic null tests" in either text (submitted: Ethics statement; Data and cell-type matching; The Procrustes framework; The two-layer decomposition; Primate replication (basal ganglia); Simulation; Statistical analysis; Conserved-contribution and identity-gene analysis; Data and code availability; Use of generative AI; revised: Ethics statement; Data and cell-type matching; The Procrustes framework; The two-layer decomposition; Primate replication (basal ganglia); Simulation; Analyses added after submission; Statistical analysis; Conserved-contribution and identity-gene analysis; Data and code availability; Use of generative AI) |
| quoted phrase | `'<1e-4'` | 123 | in neither | in neither the submitted nor the revised texts |

How to read three of these verdicts. For a figure or a table the script compares the title sentence of the caption under the same name, and "the name carries another title" says only that the two title sentences differ. For Fig 4 (checks 58 to 60, 186, 188, 220, 230) the title is reworded and the nearest title of the revised text is that of Fig 4 itself. For S9 Table (checks 172 to 175) the nearest title of the revised text is that of S8 Table: the two files of the former S9 Table are S8 Table and S9 Table of the revision (Part A), so that name now means another file. "Table 1" (checks 101, 106, 112, 114) stands on no line of the submitted text; in the files of the gates it is an earlier name of the test inventory, which is S13 Table (`tests/test_submission_packet_consistency.py` calls the md5 of that file `TABLE_1_LOCK_MD5`, Part D), and the revised text has a Table 1 of its own, a table of the main text.

The column `pointers_into_the_paper` of the table holds every pointer of every check with its verdict; Appendix B lists all 456 by what is written.

The reference texts also quote numbers of the paper: 125 numbers in all. 98 are printed in the submitted and in the revised texts, 11 in the submitted texts only, 2 in the revised texts only and 14 in neither (a reference text may quote a number in more digits than the paper prints).
The 11 that the submitted texts print and the revised texts do not: check 68, 0.544 (S1:15); check 113, 0.0035 (MS:304); check 115, 0.0088 (MS:304); check 123, 0.446 (S1:23); check 163, 0.003 (MS:84, MS:298, S1:46, S1:106); check 212, 0.382 (MS:82, S1:50); check 212, 0.474 (MS:82, S1:50); check 214, 0.382 (MS:82, S1:50); check 214, 0.474 (MS:82, S1:50); check 216, 0.382 (MS:82, S1:50); check 216, 0.474 (MS:82, S1:50).

**4. The converse, as counts.** Of the rows of the closed inventory whose status is new or corrected, how many have a check in `validate.py` that reads their source file:

| Block | Rows with status new | of them with a check on their source file | Rows with status corrected | of them with a check on their source file |
| --- | ---: | ---: | ---: | ---: |
| A | 0 | 0 | 12 | 0 |
| B | 29 | 17 | 0 | 0 |
| C | 9 | 0 | 0 | 0 |
| D | 2 | 0 | 0 | 0 |
| E | 86 | 0 | 0 | 0 |
| amd3 | 25 | 4 | 0 | 0 |
| amd4 | 4 | 3 | 0 | 0 |
| **all** | 155 | 24 | 12 | 0 |

So 24 of the 155 new rows and 0 of the 12 corrected rows have a check that reads their source file. Reading the same file is not the same as pinning the row's value: rule 1, which asks for the same field as well, names a row for 22 checks in all.

**The 26 checks carried from the brief 11 lookup.** Section C3 of `DEPOSIT_LOOKUP.md` reads the 26 checks that take their value from 6 vendored files and sets the recomputed values beside them: 15 the same, 11 different, 8 that would not pass as written. That reading holds at the tip: the lines of `validate.py` it cites (407, 421, 443, 461, 479, 493, 509, 523, 1591, 1600, 1609) are the lines of those checks, the values of the vendored files and of the recomputed files are those it gives, and the places of the revised manuscript it names print the recomputed values. Carried into the table, the 26 rows are: 8 `value changed` (the 8 that would not pass: checks 44, 46, 48, 52, 56, 163, 164 and 165), 5 `stands` (checks 45, 47, 49, 53 and 57, which pin the number of cell types, a number that the revised text prints unchanged) and 13 `not settled` (checks 42 and 43, 50 and 51, 54 and 55, 162, 166 to 171: C3 gives no place of the revised paper for the quantity, and no rule names a row).

**Not settled in Part C: 176 checks.**

- **157 checks that no rule decides.** No row of the closed inventory has their file and field as its source, their label names no test number, and their expected value is no submitted value of the census. For 70 of them a row of the closed inventory reads the same file by another field; for 97 the revised texts print the expected value on at least one line. Neither fact decides the class, and the brief rules out a reading by hand. The table gives both for each check (columns `rows_of_the_closed_inventory_that_read_the_same_file` and `lines_of_the_revised_texts_that_print_the_expected_value`).
- **5 checks where rule 3 finds the number and the label names another quantity** (checks 60, 74, 126, 209 and 211). The expected value equals a submitted value of the census by coincidence: check 60: rule 3 finds 0.43, the submitted value of T40 (progenitor status against the residual); the label names the median recovery rho of the simulation grid; check 74: rule 3 finds 0.81, the submitted value of T12 (human-macaque coherence, 12 types); the label names the marker-similarity null at K = 8; check 126: rule 3 finds 0.23, the submitted value of T30 (Layer 2 of the primary, after rotation); the label names the run without ribosomal-protein genes; check 209: rule 3 finds 0.43, the submitted value of T40 (progenitor status against the residual); the label names the matched-n baseline of CellHint; check 211: rule 3 finds 0.43, the submitted value of T40 (progenitor status against the residual); the label names the matched-n baseline of pan-Census.
- **Check 39**, where rule 1 names row T218 and the number the check reads is none of the numbers the row prints: the number the check reads (0) is none of the numbers that row T218 prints (value 0.384349; raw p 0.000999001; n 35).
- **13 checks of C3** for which that section gives no place in the revised paper (above).
- Among all 176, 19 have a row of the closed inventory that reads the same file and prints the very number the check reads (checks 8, 12, 16, 24, 35, 76, 81, 121, 123, 126, 129, 131, 153 and 154, 156 and 157, 161, 172 and 173): the nearest thing to a fourth rule that the files offer.
- *What would settle them:* a ruling on a fourth rule (for example, the same file and the same number), or a source file and field for the rows of the inventory that have none, or a reading of each check by hand against the revised text, which this lookup was told not to make.

## Part D. The tests (`promotion_tests.csv`)

The nine files of `tests/` hold 44 test functions, which pytest collects as 195 tests at the tip. The functions were read by script (`ast`), and the tests were counted from the collection of pytest; the two agree for every function.

| File | Lines | Functions | Tests | Functions that name a canonical file of Part A | Functions with a constant pinned to submitted content |
| --- | ---: | ---: | ---: | ---: | ---: |
| `tests/test_fast_path.py` | 39 | 2 | 2 | 0 | 1 |
| `tests/test_integration.py` | 118 | 2 | 2 | 0 | 0 |
| `tests/test_manifest_sync.py` | 213 | 5 | 5 | 0 | 0 |
| `tests/test_pan_census_manifest.py` | 145 | 7 | 7 | 0 | 2 |
| `tests/test_permutation.py` | 109 | 3 | 3 | 0 | 0 |
| `tests/test_procrustes.py` | 213 | 10 | 10 | 0 | 0 |
| `tests/test_submission_packet_consistency.py` | 159 | 3 | 28 | 2 | 2 |
| `tests/test_table1_callouts.py` | 149 | 4 | 130 | 4 | 4 |
| `tests/test_tabula_microcebus_metadata.py` | 138 | 8 | 8 | 0 | 2 |
| **all** | 1283 | 44 | 195 | 6 | 11 |

**6 functions read a canonical file of Part A**, all in two files: `tests/test_submission_packet_consistency.py` and `tests/test_table1_callouts.py`. **11 functions hold a constant pinned to content**; what each pins was read from the function and its module constants, and the column `pinned_to_submitted_content` gives the constant with its value and line. 5 of the 11 read no file of Part A (they pin values of other files) and passed in every run.

| Function | Pinned to | run 0 | run 1 | run 2 | run 3 | run 4 |
| --- | --- | --- | --- | --- | --- | --- |
| `test_fast_path.py::test_fast_path_headline_distance_reproduces` | fp.PUBLISHED_OBS_NULL == 0.522 (line 29), a constant of reproduce/fast_path.py | passed 1 (of 1) | passed 1 (of 1) | passed 1 (of 1) | passed 1 (of 1) | passed 1 (of 1) |
| `test_pan_census_manifest.py::test_manifest_uuids_match_script` | 9 mouse and 6 human dataset identifiers in analysis/census_replication/02_run_replication.py (lines 77 and 80); reads no file of Part A | passed 1 (of 1) | passed 1 (of 1) | passed 1 (of 1) | passed 1 (of 1) | passed 1 (of 1) |
| `test_pan_census_manifest.py::test_collection_count` | 15 collections in data/replication/pan_census_manifest.csv (line 142); reads no file of Part A | passed 1 (of 1) | passed 1 (of 1) | passed 1 (of 1) | passed 1 (of 1) | passed 1 (of 1) |
| `test_submission_packet_consistency.py::test_packet_matches_canonical` | PACKET_CANONICAL_MAP, lines 39 to 98: 26 pairs (mirror, canonical) whose md5 must be equal; 14 of the canonical sides are files of Part A (table_S1.xlsx, table_S2.xlsx, table_S3.csv, table_S4.csv, table_S5.csv, Table_S6_CPC1_driver_genes.xlsx, table_S7_layer1_housekeeping_exclusion.csv, table_S11_gene_conservation.csv, table_S12_software_environment.csv; figS1 to figS4 as PDF, and figS4 as PNG and as PDF against a second mirror) | passed 26 (of 26) | passed 26 (of 26) | failed 1; passed 25 (of 26) | failed 6; passed 20 (of 26) | failed 6; passed 20 (of 26) |
| `test_submission_packet_consistency.py::test_table_1_lock_md5` | TABLE_1_LOCK_MD5 = "b88e57aebb7af47bfd4ea63e7cdbbe39" (line 132): the md5 of docs/supplementary_materials/table_S13_test_inventory.xlsx (path at line 139) | passed 1 (of 1) | passed 1 (of 1) | failed 1 (of 1) | failed 1 (of 1) | failed 1 (of 1) |
| `test_table1_callouts.py::test_manuscript_captions_parse` | counts of caption lines of docs/submission/plosone/manuscript_combined.txt (path at line 39): 5 main figures (line 113) and 20 supporting items (line 114), parsed by CAPTION_RE (line 48), which reads "Fig n." and "Sn Fig\|Table\|Text." and not "Table n." | passed 1 (of 1) | failed 1 (of 1) | failed 1 (of 1) | failed 1 (of 1) | failed 1 (of 1) |
| `test_table1_callouts.py::test_table_1_has_rows` | count of numbered rows of the sheet: 64 (line 120); sheet name SHEET = "S13 Table" (line 41); ID_COL = 1 (line 43) | passed 1 (of 1) | passed 1 (of 1) | failed 1 (of 1) | failed 1 (of 1) | failed 1 (of 1) |
| `test_table1_callouts.py::test_figure_cell_is_not_blank` | parametrised over the rows of the sheet (64 as submitted); FIG_COL = 11, the column "Figure/Table" (line 42); SHEET = "S13 Table" (line 41) | passed 64 (of 64) | passed 64 (of 64) | passed 219 (of 219) | passed 219 (of 219) | passed 219 (of 219) |
| `test_table1_callouts.py::test_figure_cell_names_a_real_display_item` | parametrised over the rows of the sheet (64 as submitted); each cell of column 11 must be the em dash or a name that CAPTION_RE finds in the manuscript: "Fig n", "Sn Fig", "Sn Table", "Sn Text" (lines 48, 61 to 63); "Table n" is not among them | passed 64 (of 64) | passed 64 (of 64) | failed 8; passed 211 (of 219) | failed 8; passed 211 (of 219) | failed 8; passed 211 (of 219) |
| `test_tabula_microcebus_metadata.py::test_manifest_anchors_present_in_manuscript` | MANUSCRIPT = DATA_SOURCES.md (line 26): the four deposit identifiers of the manifest must stand in it; reads no file of Part A | passed 1 (of 1) | passed 1 (of 1) | passed 1 (of 1) | passed 1 (of 1) | passed 1 (of 1) |
| `test_tabula_microcebus_metadata.py::test_assay_filter_matches_manuscript` | MANUSCRIPT = DATA_SOURCES.md (line 26): the assay of the manifest must stand in it; reads no file of Part A | passed 1 (of 1) | passed 1 (of 1) | passed 1 (of 1) | passed 1 (of 1) | passed 1 (of 1) |

**Parametrised functions.** 3 functions are parametrised: `test_packet_matches_canonical` over the 26 pairs of `PACKET_CANONICAL_MAP`, and `test_figure_cell_is_not_blank` and `test_figure_cell_names_a_real_display_item` over the numbered rows of the sheet "S13 Table" of `docs/supplementary_materials/table_S13_test_inventory.xlsx`. The submitted sheet has 64 such rows and the revised one 219, so from run 2 on pytest collects 505 tests where it collected 195.

**Tests that fail in each run.**

| Run | Tests | Passed | Failed | Failing functions (tests) |
| --- | ---: | ---: | ---: | --- |
| run 0 (baseline) | 195 | 195 | 0 | none |
| run 1 (texts) | 195 | 194 | 1 | test_manuscript_captions_parse (1) |
| run 2 (tables) | 505 | 493 | 12 | test_packet_matches_canonical (1); test_table_1_lock_md5 (1); test_manuscript_captions_parse (1); test_table_1_has_rows (1); test_figure_cell_names_a_real_display_item (8) |
| run 3 (figures) | 505 | 488 | 17 | test_packet_matches_canonical (6); test_table_1_lock_md5 (1); test_manuscript_captions_parse (1); test_table_1_has_rows (1); test_figure_cell_names_a_real_display_item (8) |
| run 4 (vendored basal-ganglia files) | 505 | 488 | 17 | test_packet_matches_canonical (6); test_table_1_lock_md5 (1); test_manuscript_captions_parse (1); test_table_1_has_rows (1); test_figure_cell_names_a_real_display_item (8) |

The other 33 functions (33 tests) neither read a file of Part A nor hold a constant pinned to submitted content; all of them passed in every run. No test was skipped or ended in an error in any run.

**Not settled in Part D:** nothing.

## Part E. The DOCX builder and the pin (`promotion_builder_constants.csv`)

The canonical builder `docs/submission/plosone/build_manuscript_docx.py` has 1,157 lines; the review copy `revision/review/src/build_manuscript_docx_review.py` has 1,323. Both were parsed (`ast`), not run, for this part.

**The table.** 135 rows: every module-level constant of either file that is tied to the text, to a path or to the style, and every condition of a `require()` guard that one file has and the other lacks. 22 constants have the same value in both, 10 differ, 47 rows are in the canonical builder only and 56 in the copy only.

| Tied to | same | differs | canonical only | copy only | all |
| --- | ---: | ---: | ---: | ---: | ---: |
| guard condition that the other file does not have | 0 | 0 | 33 | 36 | 69 |
| other | 9 | 2 | 1 | 7 | 19 |
| count or total of the text | 2 | 0 | 11 | 2 | 15 |
| style | 7 | 1 | 0 | 2 | 10 |
| line numbers or structure of the text | 0 | 3 | 1 | 5 | 9 |
| path | 1 | 3 | 1 | 4 | 9 |
| list of binomials or of words that are not a genus | 3 | 1 | 0 | 0 | 4 |

The canonical builder calls `require()` 84 times and the copy 87 times; 33 conditions of the canonical builder are not in the copy and 36 of the copy are not in the canonical builder (the rows "guard condition that the other file does not have").

The constants that differ:

| Constant | Tied to | Canonical builder (line: value) | Review copy (line: value) |
| --- | --- | --- | --- |
| `REPO_ROOT` | path | 68: HERE.parent.parent.parent | 134: REVISION.parent.parent.parent.parent |
| `SOURCE` | path | 69: HERE / "manuscript_combined.txt" | 135: REVISION / "text" / "manuscript_combined.txt" |
| `DEFAULT_OUTPUT` | path | 72: HERE / "CellWarp_PLOSONE_manuscript.docx" | 137: REVIEW / "CellWarp_PLOSONE_manuscript_revised.docx" |
| `SECTIONS` | other | 80: tuple of 9: ( "TITLE", "Abstract", "INTRODUCTION", "RESULTS", "DISCUSSION", "Materials and Methods", "ACKNOWLEDGMENTS", "REFERENCES", "Supporting Inf… | 152: tuple(banner["revised"] for banner in STRUCTURE["banners"]) |
| `TITLE_LINES` | line numbers or structure of the text | 95: (6, 8, 10, 11, 12, 14) | 160: tuple(sorted(TITLE_PAGE.values())) |
| `RESULTS_HEADING_LINES` | line numbers or structure of the text | 96: (47, 61, 77, 89, 103) | 167: tuple(STRUCTURE["results_heading_lines"]) |
| `METHODS_HEADING_LINES` | line numbers or structure of the text | 97: tuple of 10: (134, 140, 148, 156, 162, 170, 174, 184, 194, 198) | 168: tuple(STRUCTURE["methods_heading_lines"]) |
| `BODY_WITHOUT_TERMINAL_PERIOD` | other | 115: (25,) | 189: tuple(STRUCTURE["body_without_terminal_period"]) |
| `NOT_A_GENUS` | list of binomials or of words that are not a genus | 237: tuple of 163: ( # Added with the Fig 2A / Fig 3 / Fig 4C caption edits: "Read each", # "Horizontal segments", "Six bars", "Against those", "Andrews a… | 263: tuple of 206: ( # Added with the Fig 2A / Fig 3 / Fig 4C caption edits: "Read each", # "Horizontal segments", "Six bars", "Against those", "Andrews a… |
| `HEADING1_SIZE` | style | 279: Pt(14) | 320: Pt(18) |

The counts and totals of the submitted text that the canonical builder holds as constants and the copy does not (11): `HANDLER_COUNTS` = { "title": 6, "h2": 15, "caption": 25, "legend": 25, "refer… (line 129); `EXPECTED_CAPTION_BOUNDARIES` = 25 (line 138); `EXPECTED_RAW_JOINED_CHARS` = 102462 (line 144); `EXPECTED_JOINED_CHARS` = 102487 (line 147); `EXPECTED_JOINED_WORDS` = 14989 (line 148); `EXPECTED_ASCII_T` = 310 (line 157); `EXPECTED_REFERENCES` = 36 (line 158); `EXPECTED_FIG_CAPTIONS` = 5 (line 159); `EXPECTED_SI_CAPTIONS` = 20 (line 160); `SUPERSCRIPT_EXPECTED` = dict of 7: { "\u00b9": 1, "\u00b2": 1, "\u2074": 34, "\u207… (line 186); `LITERAL_EXPECTED` = dict of 18: { "\u00d7": 15, # MULTIPLICATION SIGN "\u00e9":… (line 199). The copy takes the corresponding values from the text it reads or from its structure file, and checks them against each other.

### E1. Where the copy differs from the canonical builder, by purpose

The tracked diff `revision/review/src/build_manuscript_docx_review.diff` (1,263 lines) has **38 places** (hunks) with **820 changed lines: 493 added and 327 removed**. A comparison made again for this lookup gives the same 493 and 327. `RESULTS_brief10a_pass2.md` gives 798 changed lines in 38 places: that number is reproduced by counting the lines of the diff that begin with + or - and go on with another character, which leaves out the 22 added or removed lines that are empty (798 + 22 = 820).

Each changed line was given a purpose by a rule in two steps, so that the grouping can be repeated: (1) the first of Table 1, paths, guards and counts, the journal's style whose words the line holds (the word lists are in the script `part_e2.py`, in the command log); (2) failing that, the purpose of the function or section the line stands in, by a fixed table. The lines of the docstring at the head of the file are counted apart, as are empty lines. Each place has as its main purpose the one with the most of its lines.

| Purpose | Changed lines | Places with this as main purpose | Places that hold such lines | Sections and functions of the copy |
| --- | ---: | ---: | ---: | --- |
| paths | 44 | 1 | 4 | Entry point / check_constants, Entry point / main, Entry point / parse_args, Paths, Report / print_report, Source loading / load_source, Source loading / read_pinned_md5, Source structure, before the first section |
| the journal's style | 88 | 7 | 22 | Character-level formatting, Document assembly / build_document, Document assembly / configure_styles, Page setup, Parsing / classify, Parsing / validate_headings, Parsing / validate_species, Paths, Report / print_report … |
| Table 1 | 121 | 4 | 17 | Character-level formatting, Document assembly / build_document, Document assembly / table_column_widths, Page setup, Parsing / classify, Parsing / plan_text, Parsing / split_sections, Paths, Report / print_report … |
| guards and counts | 440 | 19 | 27 | Character-level formatting, Document assembly / build_document, Document assembly / table_column_widths, Entry point / check_constants, Entry point / main, Entry point / parse_args, Parsing / classify, Parsing / plan_text, Parsing / split_sections … |
| anything else | 48 | 6 | 10 | Document assembly / build_document, Parsing / classify, Parsing / plan_text, Parsing / split_sections, Paths, Source structure, before the first section |
| the header of the file | 57 | 1 | 1 | the docstring of the file |
| empty lines | 22 |  |  |  |
| **all** | 820 | 38 |  |  |

Decided by a word of the line: 437 lines; by the function: 196; by the section: 105; the docstring: 57; by neither step: 3, counted under "anything else".

What the groups are, in a sentence each:

- *Paths:* the copy lies in `revision/review/src/` and takes every path from there (lines 131 to 137); it reads the revised text and a structure file, writes the review DOCX, and compares the md5 of the text with the one in the structure file and not with `reproduce/MANUSCRIPT_MD5` (the canonical functions `check_constants` and `read_pinned_md5` are not in the copy).
- *The journal's style:* three heading sizes as constants, 18, 16 and 14 points at lines 320, 321 and 322, where the canonical builder has one, `HEADING1_SIZE` of 14 points at its line 279; the title sentence of every caption in bold; the superscripts of the title page (item 8 of the header of the copy, below). Double spacing, the page number in the footer and continuous line numbers are the same in both files.
- *Table 1:* the copy sets a table in the body of the text, which the submitted manuscript did not have: the markers of the table in the source (`TABLE_BEGIN` and `TABLE_END`, lines 200 and 201), the column widths (`TABLE_COLUMN_WIDTHS`, line 329, and the function `table_column_widths`), and the cells in the reading back of the written file.
- *Guards and counts:* the constants of the submitted text (totals of characters and words, counts of code points and superscripts, tallies by handler, line numbers of headings) give way to values read from the structure file `revision/text/manuscript_structure.json` or counted from the source, with guards that compare the two. By the rule this group also takes the words added to `NOT_A_GENUS` (the place `@@ -269,6 +295,20 @@`) and the two superscript code points added to the substitution map, because they stand in the section of the character-level checks.
- *Anything else:* the parsing of sections and lines that the new elements need (`split_sections`, `classify`, the new function `plan_text`) and the assembly of the document.

The copy gives its own account of its changes in its header, under the words "Every change made in this copy", in 10 numbered items (lines 12 to 58). The last column is the reading of this report, not a statement of the file:

| Item | Lines of the copy | As the header begins it | Group of this report |
| ---: | --- | --- | --- |
| 1 | 12 to 14 | "Source and output. The source is docs/submission/plosone/revision/text/manuscript_combined.txt, the revised text. The output is docs/submission/plosone/revision/review/ CellWarp_PLOSONE_manuscript_revised.docx." | paths |
| 2 | 15 to 18 | "The md5 pin (reproduce/MANUSCRIPT_MD5) is not checked: the revised text has no pin. The md5 of the source is printed. One check takes the pin's place: the text must be the one that docs/submission/plosone/revi…" | paths; guards and counts |
| 3 | 19 to 22 | "The line-number lists of the source (title lines, Results and Methods sub-headings, the one body line without a final period) and the nine banner names are not typed here. They are read from the structure file…" | guards and counts |
| 4 | 23 to 26 | "Hard-coded expected counts are replaced by computed counts that are printed: content lines and their split by handler, captions, references, joined characters and words, each superscript code point, each liter…" | guards and counts |
| 5 | 27 | "The em-dash guard stays: the build fails if the text holds an em dash (U+2014)." | guards and counts (a guard that stays) |
| 6 | 28 to 29 | "Two superscript code points are added to the substitution map, because the revised text uses them: U+2078 (8) and U+2079 (9)." | guards and counts (by the rule) |
| 7 | 30 to 33 | "Table 1. The block of the text file between the lines "#TABLE-BEGIN" and "#TABLE-END" becomes a cell-based Word table, with its title in a paragraph above (bold) and its legend in a paragraph below (regular). …" | Table 1 |
| 8 | 34 to 46 | "The journal's style, as its two samples give it (PLOSOne_formatting_sample_main_body.pdf and PLOSOne_formatting_sample_title_authors_affiliations.pdf): - level 1 headings bold, 18 pt (the banners are already i…" | the journal's style |
| 9 | 47 to 50 | "Words added to NOT_A_GENUS for the revised text: sentence-initial words and names that form a binomial-shaped pair. Each pair was read; none is a species name. The guard itself is unchanged. Second pass of bri…" | guards and counts (by the rule) |
| 10 | 51 to 58 | "Second pass of brief 10A: the column widths of Table 1. In the first build each of the six columns was 1 in wide and the table was left to the automatic fit, so that the header "Gene-standardized correlation" …" | Table 1 |

The 38 places:

| Place (hunk of the tracked diff) | Removed | Added | Where in the copy | Main purpose | Lines by purpose |
| --- | ---: | ---: | --- | --- | --- |
| `@@ -1,5 +1,68 @@` | 0 | 63 | the docstring of the file | the header of the file | the header of the file 57, empty lines 6 |
| `@@ -45,6 +108,7 @@` | 0 | 1 | before the first section | anything else | anything else 1 |
| `@@ -57,46 +121,56 @@` | 26 | 36 | Source structure; Paths; before the first section | guards and counts | anything else 2, paths 14, guards and counts 38, Table 1 1, the journal's style 6, empty lines 1 |
| `@@ -112,54 +186,28 @@` | 40 | 14 | Source structure | guards and counts | guards and counts 42, Table 1 6, empty lines 2, the journal's style 4 |
| `@@ -168,12 +216,10 @@` | 6 | 4 | Character-level formatting | guards and counts | guards and counts 9, the journal's style 1 |
| `@@ -183,41 +229,21 @@` | 31 | 11 | Character-level formatting | guards and counts | guards and counts 39, the journal's style 3 |
| `@@ -269,6 +295,20 @@` | 0 | 14 | Character-level formatting | guards and counts | guards and counts 13, Table 1 1 |
| `@@ -276,10 +316,17 @@` | 1 | 8 | Page setup | the journal's style | the journal's style 5, Table 1 4 |
| `@@ -312,32 +359,21 @@` | 21 | 10 | Source loading / load_source; Source loading / read_pinned_md5 | paths | paths 26, guards and counts 2, empty lines 3 |
| `@@ -361,9 +397,11 @@` | 1 | 3 | Parsing / split_sections | anything else | anything else 3, guards and counts 1 |
| `@@ -375,30 +413,35 @@` | 8 | 13 | Parsing / split_sections; Parsing / plan_text; Parsing / classify | anything else | guards and counts 3, anything else 8, Table 1 8, empty lines 2 |
| `@@ -419,7 +462,7 @@` | 1 | 1 | Parsing / classify | anything else | anything else 2 |
| `@@ -429,6 +472,41 @@` | 0 | 35 | Parsing / classify | Table 1 | anything else 10, Table 1 22, guards and counts 2, empty lines 1 |
| `@@ -448,13 +526,15 @@` | 3 | 5 | Parsing / classify | anything else | anything else 5, the journal's style 2, guards and counts 1 |
| `@@ -462,9 +542,9 @@` | 3 | 3 | Parsing / classify | the journal's style | the journal's style 3, anything else 3 |
| `@@ -474,13 +554,9 @@` | 7 | 3 | Parsing / classify | guards and counts | guards and counts 7, anything else 3 |
| `@@ -501,8 +577,8 @@` | 2 | 2 | Parsing / validate_headings | guards and counts | guards and counts 2, the journal's style 2 |
| `@@ -511,13 +587,16 @@` | 4 | 7 | Parsing / validate_headings | guards and counts | guards and counts 6, the journal's style 5 |
| `@@ -526,47 +605,42 @@` | 23 | 18 | Parsing / validate_captions; Parsing / validate_references; Parsing / validate_species | guards and counts | guards and counts 41 |
| `@@ -574,7 +648,7 @@` | 1 | 1 | Parsing / validate_species | guards and counts | guards and counts 2 |
| `@@ -582,15 +656,12 @@` | 5 | 2 | Parsing / validate_species; Run building / build_spans | guards and counts | guards and counts 5, the journal's style 2 |
| `@@ -605,6 +676,9 @@` | 0 | 3 | Run building / build_spans | the journal's style | the journal's style 3 |
| `@@ -623,8 +697,8 @@` | 2 | 2 | Run building / add_runs | the journal's style | the journal's style 4 |
| `@@ -653,7 +727,8 @@` | 1 | 2 | Document assembly / configure_styles | the journal's style | the journal's style 3 |
| `@@ -712,6 +787,22 @@` | 0 | 16 | Document assembly / table_column_widths | Table 1 | Table 1 12, empty lines 3, guards and counts 1 |
| `@@ -720,11 +811,31 @@` | 2 | 22 | Document assembly / build_document | anything else | anything else 11, Table 1 11, guards and counts 1, the journal's style 1 |
| `@@ -745,6 +856,7 @@` | 0 | 1 | Document assembly / build_document | Table 1 | Table 1 1 |
| `@@ -763,19 +875,20 @@` | 6 | 7 | Verification of the file actually written / reconstruct_source_lines | guards and counts | guards and counts 8, Table 1 4, the journal's style 1 |
| `@@ -794,10 +907,7 @@` | 4 | 1 | Verification of the file actually written / reconstruct_source_lines | guards and counts | guards and counts 4, Table 1 1 |
| `@@ -805,18 +915,22 @@` | 11 | 15 | Verification of the file actually written / verify | guards and counts | guards and counts 18, the journal's style 1, empty lines 1, Table 1 6 |
| `@@ -829,18 +943,21 @@` | 7 | 10 | Verification of the file actually written / verify | the journal's style | the journal's style 9, guards and counts 8 |
| `@@ -854,110 +971,158 @@` | 63 | 111 | Verification of the file actually written / verify; Verification of the file actually written / verify_xml | guards and counts | guards and counts 122, Table 1 32, the journal's style 19, empty lines 1 |
| `@@ -980,7 +1145,9 @@` | 1 | 3 | Verification of the file actually written / verify_xml | Table 1 | Table 1 4 |
| `@@ -1009,12 +1176,19 @@` | 1 | 8 | Verification of the file actually written / verify_xml | guards and counts | guards and counts 4, Table 1 1, the journal's style 4 |
| `@@ -1029,6 +1203,7 @@` | 0 | 1 | Verification of the file actually written / verify_xml | the journal's style | the journal's style 1 |
| `@@ -1038,50 +1213,60 @@` | 23 | 33 | Report / print_report | guards and counts | paths 2, guards and counts 41, Table 1 6, the journal's style 7 |
| `@@ -1092,12 +1277,12 @@` | 3 | 3 | Report / print_report | guards and counts | guards and counts 3, Table 1 1, the journal's style 2 |
| `@@ -1111,34 +1296,15 @@` | 20 | 1 | Entry point / check_constants; Entry point / parse_args; Entry point / main | guards and counts | paths 2, guards and counts 17, empty lines 2 |

Functions: 25 are in both files; `check_constants`, `read_pinned_md5` are in the canonical builder only; `plan_text`, `table_column_widths` are in the copy only.

### E2. What would have to change in the copy for it to stand in the place of the canonical builder

Nothing was changed. These are the lines of the copy that fix where it reads and where it writes (30 lines), with the lines of the canonical builder that do the same (19 lines).

| Line of the copy | Section or function | Text |
| ---: | --- | --- |
| 131 | Paths | `HERE = Path(__file__).resolve().parent            # docs/submission/plosone/revision/review/src` |
| 132 | Paths | `REVIEW = HERE.parent` |
| 133 | Paths | `REVISION = REVIEW.parent` |
| 134 | Paths | `REPO_ROOT = REVISION.parent.parent.parent.parent` |
| 135 | Paths | `SOURCE = REVISION / "text" / "manuscript_combined.txt"` |
| 136 | Paths | `STRUCTURE_PATH = REVISION / "text" / "manuscript_structure.json"` |
| 137 | Paths | `DEFAULT_OUTPUT = REVIEW / "CellWarp_PLOSONE_manuscript_revised.docx"` |
| 148 | Source structure | `STRUCTURE = json.loads(STRUCTURE_PATH.read_text(encoding="utf-8"))` |
| 152 | Source structure | `SECTIONS = tuple(banner["revised"] for banner in STRUCTURE["banners"])` |
| 153 | Source structure | `_REVISED_NAME = {banner["submitted"]: banner["revised"] for banner in STRUCTURE["banners"]}` |
| 159 | Source structure | `TITLE_PAGE = STRUCTURE["title_page"]` |
| 164 | Source structure | `for _span in STRUCTURE["title_superscripts"]:` |
| 166 | Source structure | `TITLE_SUPERSCRIPT_TEXT = "".join(_span["text"] for _span in STRUCTURE["title_superscripts"])` |
| 167 | Source structure | `RESULTS_HEADING_LINES = tuple(STRUCTURE["results_heading_lines"])` |
| 168 | Source structure | `METHODS_HEADING_LINES = tuple(STRUCTURE["methods_heading_lines"])` |
| 169 | Source structure | `NEW_METHODS_HEADING_LINES = tuple(STRUCTURE["new_methods_heading_lines"])` |
| 189 | Source structure | `BODY_WITHOUT_TERMINAL_PERIOD = tuple(STRUCTURE["body_without_terminal_period"])` |
| 199 | Source structure | `TABLES = STRUCTURE["tables"]` |
| 200 | Source structure | `TABLE_BEGIN = STRUCTURE["table_markers"]["begin"]` |
| 201 | Source structure | `TABLE_END = STRUCTURE["table_markers"]["end"]` |
| 369 | Source loading / load_source | `require(SOURCE.is_file(), "manuscript source missing: %s" % SOURCE)` |
| 370 | Source loading / load_source | `raw = SOURCE.read_bytes()` |
| 373 | Source loading / load_source | `digest == STRUCTURE["source_md5"],` |
| 376 | Source loading / load_source | `% (STRUCTURE_PATH.name, STRUCTURE["source_md5"], SOURCE.name, digest),` |
| 403 | Parsing / split_sections | `require([i + 1 for i in banners] == [banner["line"] for banner in STRUCTURE["banners"]],` |
| 1215 | Report / print_report | `print("SOURCE  %s" % SOURCE)` |
| 1217 | Report / print_report | `print("  structure file                      %s (describes this md5)" % STRUCTURE_PATH.name)` |
| 1225 | Report / print_report | `added = [repr(t) for t in STRUCTURE["methods_headings"] if t not in METHODS_HEADINGS]` |
| 1300 | Entry point / parse_args | `parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT,` |
| 1313 | Entry point / main | `document.save(str(args.output))` |

| Line of the canonical builder | Function | Text |
| ---: | --- | --- |
| 67 | (module level) | `HERE = Path(__file__).resolve().parent` |
| 68 | (module level) | `REPO_ROOT = HERE.parent.parent.parent` |
| 69 | (module level) | `SOURCE = HERE / "manuscript_combined.txt"` |
| 70 | (module level) | `MD5_PIN = REPO_ROOT / "reproduce" / "MANUSCRIPT_MD5"` |
| 71 | (module level) | `MD5_PIN_PATH = "docs/submission/plosone/manuscript_combined.txt"` |
| 72 | (module level) | `DEFAULT_OUTPUT = HERE / "CellWarp_PLOSONE_manuscript.docx"` |
| 315 | read_pinned_md5 | `def read_pinned_md5():` |
| 316 | read_pinned_md5 | `require(MD5_PIN.is_file(), "md5 pin file missing: %s" % MD5_PIN)` |
| 318 | read_pinned_md5 | `for line in MD5_PIN.read_text(encoding="utf-8").splitlines():` |
| 320 | read_pinned_md5 | `if len(parts) == 2 and parts[1].lstrip("*") == MD5_PIN_PATH:` |
| 325 | read_pinned_md5 | `% (MD5_PIN_PATH, MD5_PIN, len(matches)),` |
| 332 | load_source | `require(SOURCE.is_file(), "manuscript source missing: %s" % SOURCE)` |
| 333 | load_source | `raw = SOURCE.read_bytes()` |
| 335 | load_source | `pinned = read_pinned_md5()` |
| 340 | load_source | `% (SOURCE.name, digest, MD5_PIN.name, pinned),` |
| 1040 | print_report | `print("SOURCE  %s" % SOURCE)` |
| 1041 | print_report | `print("  md5 matches %-24s %s" % (MD5_PIN.name, digest))` |
| 1115 | parse_args | `parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT,` |
| 1147 | main | `document.save(str(args.output))` |

Read together, they show four things that a copy standing where the canonical builder stands would have to settle:

1. **The paths, lines 131 to 137.** `HERE` is the folder of the script, and `REVIEW`, `REVISION` and `REPO_ROOT` are found by going up from it (four levels from `REVISION` to the root). In `docs/submission/plosone/` those lines would point above the repository. The canonical builder has `REPO_ROOT = HERE.parent.parent.parent`, `SOURCE = HERE / "manuscript_combined.txt"` and `DEFAULT_OUTPUT = HERE / "CellWarp_PLOSONE_manuscript.docx"` (its lines 68, 69 and 72).
2. **The structure file, lines 136 and 148, and the 16 places that read it.** The copy takes 11 of the 16 keys of `revision/text/manuscript_structure.json` (`banners`, `title_page`, `title_superscripts`, `results_heading_lines`, `methods_heading_lines`, `new_methods_heading_lines`, `body_without_terminal_period`, `tables`, `table_markers`, `source_md5`, `methods_headings`; at lines 152, 153, 159, 164, 166, 167, 168, 169, 189, 199, 200, 201, 373, 376, 403, 1225). That file names its writer in its key `written_by`: `revision/text/src/apply_main_text.py`, a script of the review copy, which holds the path at its line 75 (`OUT_STRUCTURE = TEXT / "manuscript_structure.json"`). The structure file has no canonical counterpart, and no canonical script writes one.
3. **The md5 of the source, lines 369 to 376.** The copy compares the md5 of the text with `source_md5` of the structure file. The canonical builder compares it with the line of `reproduce/MANUSCRIPT_MD5` that names `docs/submission/plosone/manuscript_combined.txt` (its functions `read_pinned_md5` and `load_source`, lines 315 to 340) and refuses to build otherwise; gate 4 reads the same file.
4. **The output, lines 137, 1300 and 1313, and the header.** The copy writes `CellWarp_PLOSONE_manuscript_revised.docx` into `revision/review/`, where it is tracked, and its header says of that file that it is not the file for upload (`revision/review/src/build_manuscript_docx_review.py:7-8` "the submitted text it builds and the md5 pin of that text are not changed. Nothing built here is canonical, and the DOCX it writes is not the file for upload."). The canonical builder writes `CellWarp_PLOSONE_manuscript.docx` beside itself, and a rule of the repository keeps every DOCX of that folder untracked (`.gitignore:201-204` "# PLOS ONE submission DOCX: a build artifact of # docs/submission/plosone/build_manuscript_docx.py, regenerated on demand. # A DOCX carries creation timestamps, so it cannot be pinned to a stable hash. docs/submission/plosone/*.docx").

**What run 1 of Part F showed.** With one line changed in a scratch copy (line 135: `SOURCE = REVISION / "text" / "manuscript_combined.txt"` became `SOURCE = REPO_ROOT / "docs" / "submission" / "plosone" / "manuscript_combined.txt"`) and the output given by `--output`, the copy read the revised text at the canonical path and built a DOCX of 83,458 B. All 17 parts of that file equal the parts of the tracked `revision/review/CellWarp_PLOSONE_manuscript_revised.docx` (83,458 B), `word/document.xml` among them; the two files differ only as zip containers (their md5 differ). The structure file was still read from the review copy.

**Who names the canonical builder.** 6 tracked files outside the two folders: `.gitignore` (configuration), `SCOPE.md` (document), `docs/submission/plosone/SUBMISSION_RECORD.md` (document), `pyproject.toml` (configuration), `reproduce/README.md` (document), `reproduce/environment_ground_truth.txt` (document). No gate, no test, no file of CI and no script names it, so no tracked file starts it.

### E3. `reproduce/MANUSCRIPT_MD5`

| Line of the pin file | md5 of the canonical file now | Review text | md5 of the review text | Equal |
| --- | --- | --- | --- | --- |
| `a225aff3ac1a40fc5a0898da9bf11c25  docs/submission/plosone/manuscript_combined.txt` | `a225aff3ac1a40fc5a0898da9bf11c25` | `revision/text/manuscript_combined.txt` | `20d00f2719b77d696cf2e0f1e61a09cd` | no |
| `412e83edd33b623dceb284802bdc68ef  docs/submission/plosone/S1_Text.txt` | `412e83edd33b623dceb284802bdc68ef` | `revision/text/S1_Text.txt` | `0becfc178f796eb38a50ea12cada862a` | no |
| `ad93400db8743c0d2b2214af7dd9f135  docs/submission/plosone/S2_Text.txt` | `ad93400db8743c0d2b2214af7dd9f135` | `revision/text/S2_Text.txt` | `9d5da1fe9b2ac8e74d5548990ac3ae83` | no |

The three pins hold for the canonical texts at the tip, and none equals the md5 of the review text that would replace it.

**Not settled in Part E.** What the other guards of the canonical builder would say of the revised text. In run 1 it stopped at its first guard, the pin, and went no further; its 11 constants of the submitted text (above) are not expected to hold for a text of another length, but no run showed which guard fails first or how many do. *What would settle it:* a run of the canonical builder in scratch with the pin of the revised text, which is not one of the runs the brief defines.

## Part F. The dry run (`promotion_dry_run.csv`)

**Where and how.** The scratch folder of the dry run is `/private/tmp/claude-501/s/706502810677/scratchpad/dryrun`. It was made new for this run and is left in place; it lies under `/private/tmp`, which a restart of the machine may clear. It holds `export/` (the `git archive` of the tip `fa7ec98`, 1,608 files), `logs/` (the output of every command and the result files of pytest), `out/` (the two DOCX files built) and four empty cache folders. Nothing was copied back from it but the table of this part.

The environment is that of rule 3 of the brief: the export as working directory, `PYTHONPATH=<export>/src`, `PYTHONDONTWRITEBYTECODE=1`, and `TMPDIR`, `MPLCONFIGDIR`, `NUMBA_CACHE_DIR` and `XDG_CACHE_HOME` pointed into the scratch folder; the interpreter is `.venv/bin/python` of the clone (Python 3.12.13), and the package was imported from `<export>/src/cellwarp/__init__.py`. The four gates were run as the four commands of `scripts/run-gates.sh` (`scripts/run-gates.sh:48-51` "gate_1() { "$PY" reproduce/validate.py; } gate_2() { "$PY" -m pytest -q; } gate_3() { "$PY" scripts/build_submission_packet.py --verify; } gate_4() { md5sum -c reproduce/MANUSCRIPT_MD5; }"), one by one, so that each item could be read. Two things were added and are said here: pytest was given `-p no:cacheprovider`, so that it writes no cache into the export, and `--junitxml` with a file in `logs/`, from which the result of each test was read; and `CELLWARP_PY` was set to the interpreter. Each run starts from the state the run before it left.

**What each run put in place.**

| Run | Put in place | Files copied | of them over a file, bytes changed | over a file, same bytes | new in the export |
| --- | --- | ---: | ---: | ---: | ---: |
| run 0 (baseline) | nothing: the export as it is | 0 | 0 | 0 | 0 |
| run 1 (texts) | the three review texts over the three canonical texts | 3 | 3 | 0 | 0 |
| run 2 (tables) | the fourteen tables that have a canonical file, each under its canonical name, and the four new tables beside them in `docs/supplementary_materials/` under their review names | 18 | 4 | 10 | 4 |
| run 3 (figures) | the ten figure PDF files, each under its canonical name, and the five TIFF files over `Fig1.tif` to `Fig5.tif` | 15 | 15 | 0 | 0 |
| run 4 (vendored basal-ganglia files) | the recomputed counterpart from the mirror over each of the 11 files of `docs/submission/plosone/figures/bg_results/` | 11 | 11 | 0 | 0 |

The brief names the texts, the tables, the figure files and the TIFF files. 7 canonical files of Part A were therefore not replaced in any run: the PNG files of the figures (6) and `docs/declarations.txt`. Their review counterparts differ in bytes; what follows from that for gate 3 is said below.

**Results.** The table has 3,200 rows: one for each check, test, pair, pin and build of each run.

| Run | Gate 1 (`validate.py`) | Gate 2 (pytest) | Gate 3 (packet) | Gate 4 (pins) | Canonical builder | Review builder copy |
| --- | --- | --- | --- | --- | --- | --- |
| run 0 (baseline) | 232 of 232 | 195 passed, 0 failed (of 195) | 30 of 30 pairs | 3 of 3 pins | built, 72,741 B | not run |
| run 1 (texts) | 232 of 232 | 194 passed, 1 failed (of 195) | 30 of 30 pairs | 0 of 3 pins | refused to build | built, 83,458 B |
| run 2 (tables) | 232 of 232 | 493 passed, 12 failed (of 505) | 28 of 30 pairs | 0 of 3 pins | not run | not run |
| run 3 (figures) | 232 of 232 | 488 passed, 17 failed (of 505) | 22 of 30 pairs | 0 of 3 pins | not run | not run |
| run 4 (vendored basal-ganglia files) | 224 of 232 | 488 passed, 17 failed (of 505) | not run | not run | not run | not run |

**Run 0** is as the brief expects: 232 of 232, 195 passed, 30 of 30, 3 of 3, and a built DOCX (`out/run0_canonical_builder.docx`, 72,741 B; the submission record gives the same size for the file rebuilt on 25 August). Stop point 2 was not reached. Runs 2 and 3 ran gates 1 to 4 and no builder; run 4 ran gates 1 and 2, as the brief sets.

**Failures by run and gate, and whether Parts B to E had predicted them.**

| Run | Gate or builder | Group | Failures | Items | Message of the first | Predicted |
| --- | --- | --- | ---: | --- | --- | --- |
| run 1 | gate 2 (pytest) | `test_manuscript_captions_parse` | 1 |  | AssertionError: expected 20 supporting-information captions, parsed 25 assert 25 == 20 + where 25 = len({'S1 Fig', 'S1 Table', 'S1 Text', 'S10 Table', 'S11 Table', 'S12 … | yes: Part D (counts of caption lines of docs/submission/plosone/manuscript_combined.txt (path at line 39): 5 main figures (line 113) and 20 supporting items (line…) |
| run 1 | gate 4 (md5 of the texts) | the pin of a text | 3 | `manuscript_combined.txt`, `S1_Text.txt`, `S2_Text.txt` | docs/submission/plosone/manuscript_combined.txt: FAILED | yes: Part E3 (the md5 of each review text differs from its pin) and Part B (`reproduce/MANUSCRIPT_MD5` names the three texts) |
| run 1 | canonical builder | the first guard, the md5 of the source against the pin | 1 |  | ERROR: manuscript md5 mismatch: manuscript_combined.txt is 20d00f2719b77d696cf2e0f1e61a09cd but MANUSCRIPT_MD5 pins a225aff3ac1a40fc5a0898da9bf11c25. Refusing to build a… | yes: Part E (`load_source` and `read_pinned_md5`, lines 315 to 340 of the canonical builder) |
| run 2 | gate 2 (pytest) | `test_packet_matches_canonical` | 1 |  | AssertionError: Packet drift: docs/submission/figures_for_review/Table_S1.xlsx md5=48f3138a7c91390265cec72f5a290ccf != canonical docs/supplementary_materials/table_S1.xl… | yes: Part D (PACKET_CANONICAL_MAP, lines 39 to 98: 26 pairs (mirror, canonical) whose md5 must be equal; 14 of the canonical sides are files of Part A (table_S1.x…) |
| run 2 | gate 2 (pytest) | `test_table_1_lock_md5` | 1 |  | AssertionError: Table_1.xlsx md5 drift: got 9a1be5f06b515754aacfe04247b8d15b, expected R20 lock b88e57aebb7af47bfd4ea63e7cdbbe39 assert '9a1be5f06b51...fe04247b8d15b' ==… | yes: Part D (TABLE_1_LOCK_MD5 = "b88e57aebb7af47bfd4ea63e7cdbbe39" (line 132): the md5 of docs/supplementary_materials/table_S13_test_inventory.xlsx (path at line…) |
| run 2 | gate 2 (pytest) | `test_manuscript_captions_parse` | 1 |  | AssertionError: expected 20 supporting-information captions, parsed 25 assert 25 == 20 + where 25 = len({'S1 Fig', 'S1 Table', 'S1 Text', 'S10 Table', 'S11 Table', 'S12 … | yes: Part D (counts of caption lines of docs/submission/plosone/manuscript_combined.txt (path at line 39): 5 main figures (line 113) and 20 supporting items (line…) |
| run 2 | gate 2 (pytest) | `test_table_1_has_rows` | 1 |  | AssertionError: expected 64 numbered test rows, found 219 assert 219 == 64 + where 219 = len([('T01', 'Fig 1B'), ('T02', 'Fig 1C'), ('T03', 'S1 Text'), ('T04', 'S1 Text'… | yes: Part D (count of numbered rows of the sheet: 64 (line 120); sheet name SHEET = "S13 Table" (line 41); ID_COL = 1 (line 43)) |
| run 2 | gate 2 (pytest) | `test_figure_cell_names_a_real_display_item` | 8 | [T111-Table 1], [T112-Table 1], [T113-Table 1], [T114-Table 1], [T115-Table 1], [T116-Table 1], [T117-Table 1], [T118-Table 1] | AssertionError: T111 names 'Table 1' (resolved to 'Table 1'), which the manuscript does not caption. Captioned items are: ['Fig 1', 'Fig 2', 'Fig 3', 'Fig 4', 'Fig 5', '… | yes: Part D (parametrised over the rows of the sheet (64 as submitted); each cell of column 11 must be the em dash or a name that CAPTION_RE finds in the manuscri…) |
| run 2 | gate 3 (packet --verify) | a pair whose canonical side was replaced | 2 | `table_S1.xlsx`, `table_S10_markernull.csv` | canonical md5 c6960a2470bc1c39e93d86c6febcd7cc, mirror md5 48f3138a7c91390265cec72f5a290ccf | yes: Part A (the review file differs from the canonical file) and Part B (`scripts/build_submission_packet.py` names it) |
| run 2 | gate 4 (md5 of the texts) | the pin of a text | 3 | `manuscript_combined.txt`, `S1_Text.txt`, `S2_Text.txt` | docs/submission/plosone/manuscript_combined.txt: FAILED | yes: Part E3 (the md5 of each review text differs from its pin) and Part B (`reproduce/MANUSCRIPT_MD5` names the three texts) |
| run 3 | gate 2 (pytest) | `test_packet_matches_canonical` | 6 | [Figure_S1.pdf-figS1_pipeline_validation.pdf], [Figure_S2.pdf-figS2_parameter_protocol_sensitivity.pdf], [Figure_S3.pdf-figS3_bootstrap_rankings.pdf], [Figure_S4.pdf-figS4_matched_scale_control.pdf], [Table_S1.xlsx-table_S1.xlsx], [figS4_matched_scale_control.pdf-figS4_matched_scale_control.pdf] | AssertionError: Packet drift: docs/submission/figures_for_review/Figure_S1.pdf md5=a3e97cafb7ec3e2f5e5f962354e55236 != canonical figures/submission/supplementary/figS1_p… | yes: Part D (PACKET_CANONICAL_MAP, lines 39 to 98: 26 pairs (mirror, canonical) whose md5 must be equal; 14 of the canonical sides are files of Part A (table_S1.x…) |
| run 3 | gate 2 (pytest) | `test_table_1_lock_md5` | 1 |  | AssertionError: Table_1.xlsx md5 drift: got 9a1be5f06b515754aacfe04247b8d15b, expected R20 lock b88e57aebb7af47bfd4ea63e7cdbbe39 assert '9a1be5f06b51...fe04247b8d15b' ==… | yes: Part D (TABLE_1_LOCK_MD5 = "b88e57aebb7af47bfd4ea63e7cdbbe39" (line 132): the md5 of docs/supplementary_materials/table_S13_test_inventory.xlsx (path at line…) |
| run 3 | gate 2 (pytest) | `test_manuscript_captions_parse` | 1 |  | AssertionError: expected 20 supporting-information captions, parsed 25 assert 25 == 20 + where 25 = len({'S1 Fig', 'S1 Table', 'S1 Text', 'S10 Table', 'S11 Table', 'S12 … | yes: Part D (counts of caption lines of docs/submission/plosone/manuscript_combined.txt (path at line 39): 5 main figures (line 113) and 20 supporting items (line…) |
| run 3 | gate 2 (pytest) | `test_table_1_has_rows` | 1 |  | AssertionError: expected 64 numbered test rows, found 219 assert 219 == 64 + where 219 = len([('T01', 'Fig 1B'), ('T02', 'Fig 1C'), ('T03', 'S1 Text'), ('T04', 'S1 Text'… | yes: Part D (count of numbered rows of the sheet: 64 (line 120); sheet name SHEET = "S13 Table" (line 41); ID_COL = 1 (line 43)) |
| run 3 | gate 2 (pytest) | `test_figure_cell_names_a_real_display_item` | 8 | [T111-Table 1], [T112-Table 1], [T113-Table 1], [T114-Table 1], [T115-Table 1], [T116-Table 1], [T117-Table 1], [T118-Table 1] | AssertionError: T111 names 'Table 1' (resolved to 'Table 1'), which the manuscript does not caption. Captioned items are: ['Fig 1', 'Fig 2', 'Fig 3', 'Fig 4', 'Fig 5', '… | yes: Part D (parametrised over the rows of the sheet (64 as submitted); each cell of column 11 must be the em dash or a name that CAPTION_RE finds in the manuscri…) |
| run 3 | gate 3 (packet --verify) | a pair whose canonical side was replaced | 8 | `figS1_pipeline_validation.pdf`, `figS2_parameter_protocol_sensitivity.pdf`, `figS3_bootstrap_rankings.pdf`, `figS4_matched_scale_control.pdf`, `table_S1.xlsx`, `figS4_matched_scale_control.pdf`, `figS5_markernull.pdf`, `table_S10_markernull.csv` | canonical md5 91c0e067fab35d7a37f432a65a6ccf29, mirror md5 a3e97cafb7ec3e2f5e5f962354e55236 | yes: Part A (the review file differs from the canonical file) and Part B (`scripts/build_submission_packet.py` names it) |
| run 3 | gate 4 (md5 of the texts) | the pin of a text | 3 | `manuscript_combined.txt`, `S1_Text.txt`, `S2_Text.txt` | docs/submission/plosone/manuscript_combined.txt: FAILED | yes: Part E3 (the md5 of each review text differs from its pin) and Part B (`reproduce/MANUSCRIPT_MD5` names the three texts) |
| run 4 | gate 1 (validate.py) | a check on a vendored basal-ganglia file | 8 | checks 44, 46, 48, 52, 56, 163, 164 and 165 | got 11.0000, expected 18.0000, diff 7.0000, tol 0 | yes: Part C (the 8 checks of C3 that would not pass as written) |
| run 4 | gate 2 (pytest) | `test_packet_matches_canonical` | 6 | [Figure_S1.pdf-figS1_pipeline_validation.pdf], [Figure_S2.pdf-figS2_parameter_protocol_sensitivity.pdf], [Figure_S3.pdf-figS3_bootstrap_rankings.pdf], [Figure_S4.pdf-figS4_matched_scale_control.pdf], [Table_S1.xlsx-table_S1.xlsx], [figS4_matched_scale_control.pdf-figS4_matched_scale_control.pdf] | AssertionError: Packet drift: docs/submission/figures_for_review/Figure_S1.pdf md5=a3e97cafb7ec3e2f5e5f962354e55236 != canonical figures/submission/supplementary/figS1_p… | yes: Part D (PACKET_CANONICAL_MAP, lines 39 to 98: 26 pairs (mirror, canonical) whose md5 must be equal; 14 of the canonical sides are files of Part A (table_S1.x…) |
| run 4 | gate 2 (pytest) | `test_table_1_lock_md5` | 1 |  | AssertionError: Table_1.xlsx md5 drift: got 9a1be5f06b515754aacfe04247b8d15b, expected R20 lock b88e57aebb7af47bfd4ea63e7cdbbe39 assert '9a1be5f06b51...fe04247b8d15b' ==… | yes: Part D (TABLE_1_LOCK_MD5 = "b88e57aebb7af47bfd4ea63e7cdbbe39" (line 132): the md5 of docs/supplementary_materials/table_S13_test_inventory.xlsx (path at line…) |
| run 4 | gate 2 (pytest) | `test_manuscript_captions_parse` | 1 |  | AssertionError: expected 20 supporting-information captions, parsed 25 assert 25 == 20 + where 25 = len({'S1 Fig', 'S1 Table', 'S1 Text', 'S10 Table', 'S11 Table', 'S12 … | yes: Part D (counts of caption lines of docs/submission/plosone/manuscript_combined.txt (path at line 39): 5 main figures (line 113) and 20 supporting items (line…) |
| run 4 | gate 2 (pytest) | `test_table_1_has_rows` | 1 |  | AssertionError: expected 64 numbered test rows, found 219 assert 219 == 64 + where 219 = len([('T01', 'Fig 1B'), ('T02', 'Fig 1C'), ('T03', 'S1 Text'), ('T04', 'S1 Text'… | yes: Part D (count of numbered rows of the sheet: 64 (line 120); sheet name SHEET = "S13 Table" (line 41); ID_COL = 1 (line 43)) |
| run 4 | gate 2 (pytest) | `test_figure_cell_names_a_real_display_item` | 8 | [T111-Table 1], [T112-Table 1], [T113-Table 1], [T114-Table 1], [T115-Table 1], [T116-Table 1], [T117-Table 1], [T118-Table 1] | AssertionError: T111 names 'Table 1' (resolved to 'Table 1'), which the manuscript does not caption. Captioned items are: ['Fig 1', 'Fig 2', 'Fig 3', 'Fig 4', 'Fig 5', '… | yes: Part D (parametrised over the rows of the sheet (64 as submitted); each cell of column 11 must be the em dash or a name that CAPTION_RE finds in the manuscri…) |

Every one of the 75 failing rows falls in a group that Parts A to E predict; the script that wrote this table checks that and would have stopped otherwise. In words:

- **Gate 1 does not move in runs 1 to 3.** No check reads a text, a table or a figure of Part A. The gate goes on passing with the revised texts and tables in place, on the submitted values.
- **Gate 4 fails on all three pins from run 1 on,** and the canonical builder refuses to build for the same reason. Its message: "ERROR: manuscript md5 mismatch: manuscript_combined.txt is 20d00f2719b77d696cf2e0f1e61a09cd but MANUSCRIPT_MD5 pins a225aff3ac1a40fc5a0898da9bf11c25. Refusing to build a submission DOCX from an unpinned manuscript."
- **Gate 2, run 1:** one test, `test_manuscript_captions_parse`: the manuscript now has 25 captions of supporting items where the test expects 20.
- **Gate 2, run 2:** 12 tests. The md5 lock of Table 1 (`TABLE_1_LOCK_MD5`); the count of 64 rows (the revised sheet has 219); the packet pair of `table_S1.xlsx`; and 8 tests of `test_figure_cell_names_a_real_display_item`, for rows T111 to T118, whose cell names "Table 1": the pattern `CAPTION_RE` of the test finds captions of figures and supporting items, and the revised manuscript captions Table 1 in another form.
- **Gate 2, run 3:** the same 12 and 5 more packet pairs, those of the supporting figures that the test maps.
- **Gate 3:** 2 pairs differ in run 2 and 8 in run 3. The packet is compared with the canonical files, so every canonical file that changes breaks its pair.

**Run 4 against the prediction of the brief 11 lookup.** Section C3 predicts that 8 checks of gate 1 fail once the vendored files hold the recomputed values. Gate 1 fails on exactly those 8:

| Check | Label | Message of the gate | C3: value as submitted | C3: value recomputed | Predicted to fail |
| ---: | --- | --- | --- | --- | --- |
| 44 | BG Human-Macaque: identity-marker driver count (W2) | got 11.0000, expected 18.0000, diff 7.0000, tol 0 | 18 | 11 | yes |
| 46 | BG Human-Macaque (M. mulatta restricted): identity-marker driver count (W2) | got 24.0000, expected 25.0000, diff 1.0000, tol 0 | 25 | 24 | yes |
| 48 | BG Macaque-Marmoset (M. mulatta restricted): identity-marker driver count (W2) | got 10.0000, expected 8.0000, diff 2.0000, tol 0 | 8 | 10 | yes |
| 52 | BG Human-Marmoset: identity-marker driver count (W2) | got 9.0000, expected 7.0000, diff 2.0000, tol 0 | 7 | 9 | yes |
| 56 | BG Macaque-Marmoset: identity-marker driver count (W2) | got 8.0000, expected 5.0000, diff 3.0000, tol 0 | 5 | 8 | yes |
| 163 | Ontology restriction: restricted margin wider than full-set margin | got 17.0000, expected 34.0000, diff 17.0000, tol 0 | 34 | 17 | yes |
| 164 | Ontology restriction: k=1 direction, non-corroborated higher | got 3.0000, expected 11.0000, diff 8.0000, tol 0 | 11 | 3 | yes |
| 165 | Ontology restriction: k=5 direction, corroborated higher | got 7.0000, expected 11.0000, diff 4.0000, tol 0 | 11 | 7 | yes |

No check fails that C3 does not predict, and none that it predicts passes. The other 18 checks on the vendored files pass on the recomputed values. Gate 2 in run 4: 17 failed, the same tests as in run 3; no test reads a vendored file.

**The 30 pairs of gate 3.** `scripts/build_submission_packet.py --verify` compares 30 pairs of a canonical file and a mirror. Its docstring says of the packet: `scripts/build_submission_packet.py:29-38` "Consistency test: tests/test_submission_packet_consistency.py parametrizes over the same manifest. The two lists are NOT in sync and are not being resynchronised: this manifest holds 30 (canonical, mirror) pairs, the test's PACKET_CANONICAL_MAP holds 26. The four the test does not cover are exactly the Group E rules below (Figure_S5.pdf, Table_S9.csv, Table_S9_schemeB_CPC1_markers.csv, Table_S10.csv). Nothing in the test contradicts this manifest; it is a strict subset, so --verify is the stricter check and covers all 30. The packet itself pins the superseded 7-figure layout (Figure_1..7, Table_S8) and is retained deliberately, not maintained against the current display items."

**19 of the 30 pairs name a file of Part A** on their canonical side. 8 of those 19 differ by the end of run 3. 10 stay equal because the review file is a byte copy of the canonical file. One was not tested: `figures/submission/supplementary/figS4_matched_scale_control.png` is paired with `figures/supplementary/figS4_matched_scale_control.png`, the review PNG differs from it, and the brief did not have the PNG files copied; with it in place that pair would differ too, which would make 9. The other 11 pairs name files that the review copy does not replace (the sources of the seven-figure layout, two panels and the preregistration); they stayed equal in every run. The full list is in Appendix C.

**Want of a file.** No run failed for want of a file that is not tracked: no message of a failing row speaks of a missing file, and no test was skipped (Part K).

**Not settled in Part F.** (1) What the canonical builder does beyond its first guard (Part E). (2) Gate 3 with the PNG files in place: read from the bytes, not run. (3) `build_submission_tiffs.py` was not run on the review figures; it is not one of the programs that rule 4 allows in scratch (Part G).

## Part G. The figures (report only)

No figure was rebuilt. The ten figures of the review copy were built by two scripts of `revision/figures/src/`: `build_main_figures.py` (Fig 1 to Fig 5) and `build_submission_figures.py` (S1 Fig to S5 Fig). Both are copies of canonical scripts of the same names, and they load further copies from the same folder. The folder holds 15 scripts: 13 are copies of a canonical script, and two have no canonical counterpart, `revfig_common.py` (641 lines: the style, the limits of the page and the writing of the files; 14 of the other 14 scripts import it) and `check_figures.py` (424 lines: the checks of the built figures).

### G1. The canonical files and the chain of producers that `reproduce/figure_script_map.md` gives

The map has a table of panels for each main figure and one row for each supporting figure, with the columns "Producing script" and "Depends on". It names the assembler of the five main figures in its running text: `reproduce/figure_script_map.md:15-18` "The five main composites are assembled by 'docs/submission/plosone/figures/build_main_figures.py' (PDF + PNG, 300 dpi) into 'docs/submission/plosone/figures/', which holds the deposited figures; the TIFFs uploaded to PLOS are rasterised from those PDFs (see Submission TIFFs below)."

| Figure | Canonical files | Producing scripts that the map names | Scripts under "Depends on", as written | Place in the map |
| --- | --- | --- | --- | --- |
| Fig 1 | `Fig1_configuration_conserved.pdf` (176,349 B), `Fig1_configuration_conserved.png` (211,821 B), `Fig1.tif` (337,886 B) | 1A: `scripts/generate_phase2_figures.py`; 1B, 1C: `scripts/generate_phase1_figures.py`; 1D: `build_main_figures.py` | `scripts/permutation_1M.py`, `scripts/test_lineage_stratified_permutation.py` | lines 27 to 34 |
| Fig 2 | `Fig2_two_layers_bg.pdf` (327,004 B), `Fig2_two_layers_bg.png` (319,657 B), `Fig2.tif` (539,834 B) | 2A, 2B: `scripts/generate_phase3_figures.py`; 2C: `docs/submission/plosone/figures/build_fig2c_bg.py` | `scripts/t3b_ellipsoid_alignment.py` | lines 36 to 47 |
| Fig 3 | `Fig3_configuration_robust.pdf` (133,627 B), `Fig3_configuration_robust.png` (161,705 B), `Fig3.tif` (245,284 B) | the one panel: `scripts/generate_phase1_figures.py` | `scripts/16_sun2023_replication.py`, `scripts/pansci_replication.py`, `scripts/33_cellhint_replication.py` | lines 49 to 65 |
| Fig 4 | `Fig4_pertype_not_resolvable.pdf` (26,391 B), `Fig4_pertype_not_resolvable.png` (164,166 B), `Fig4.tif` (189,214 B) | 4A, 4B, 4C: `build_main_figures.py` | `analysis/bootstrap_rankings/bootstrap_ranking_analysis.py`, `analysis/cross_reference/cross_reference_analysis.py`, `simulation_study.py`, `sweep_spread.py` | lines 67 to 75 |
| Fig 5 | `Fig5_conserved_identity_genes.pdf` (81,813 B), `Fig5_conserved_identity_genes.png` (357,708 B), `Fig5.tif` (630,936 B) | 5A-5D: `analysis/conserved_contribution/make_figure7.py`, `build_main_figures.py` | `analysis/conserved_contribution/run_gate.py`, `run_robustness.py` | lines 77 to 92 |
| S1 Fig | `figS1_pipeline_validation.pdf` (637,070 B) | `scripts/build_submission_figures.py` | `analysis/independent_pca_sensitivity/run_independent_pca.py`, `analysis/simulation_study/simulation_figures.py` | line 115 |
| S2 Fig | `figS2_parameter_protocol_sensitivity.pdf` (1,118,522 B) | `scripts/build_submission_figures.py`, `scripts/56_add_figs2_panel_f.py` | `scripts/17_pca_sensitivity.py`, `scripts/18_pca_sensitivity_v2.py`, `scripts/14_smartseq2_sensitivity.py`, `analysis/expanded_negative_controls/expanded_negative_controls.py` | line 116 |
| S3 Fig | `figS3_bootstrap_rankings.pdf` (525,295 B) | `scripts/composite_figS3.py`, `build_submission_figures.py` | `analysis/bootstrap_rankings/bootstrap_ranking_analysis.py` | line 117 |
| S4 Fig | `figS4_matched_scale_control.pdf` (58,243 B), `figS4_matched_scale_control.png` (118,932 B) | `scripts/49_build_figS7_matched_scale.py` | `scripts/test_35type_human_control.py` | line 118 |
| S5 Fig | `figS5_markernull.pdf` (24,130 B) | `analysis/sensitivity_analyses/markernull.py` | no script named | line 119 |

The canonical folders of the figures are `docs/submission/plosone/figures/` (main) and `figures/submission/supplementary/` (supporting). The TIFF files of the main figures have a producer of their own, `docs/submission/plosone/figures/build_submission_tiffs.py` (G4).

### G2. The scripts of the review build, the canonical scripts they are copies of, and the lines that differ

Each copy was compared with its canonical script line by line (Python `difflib`, without its junk rule). "Canonical lines not in the copy" and "copy lines not in the canonical script" are the two sides of the difference; a changed line counts once on each side.

| Copy (`revision/figures/src/`) | Canonical script | Lines, canonical | Lines, copy | Canonical lines not in the copy | Copy lines not in the canonical script | Lines that differ | Places | Loaded for |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `49_build_figS7_matched_scale.py` | `scripts/49_build_figS7_matched_scale.py` | 194 | 126 | 155 | 87 | 242 | 25 | S4 Fig |
| `56_add_figs2_panel_f.py` | `scripts/56_add_figs2_panel_f.py` | 435 | 214 | 412 | 191 | 603 | 17 | S2 Fig |
| `build_fig2c_bg.py` | `docs/submission/plosone/figures/build_fig2c_bg.py` | 111 | 119 | 101 | 109 | 210 | 10 | Fig 2 |
| `build_main_figures.py` | `docs/submission/plosone/figures/build_main_figures.py` | 189 | 385 | 175 | 371 | 546 | 11 | Fig 1, Fig 2, Fig 3, Fig 4, Fig 5 |
| `build_submission_figures.py` | `scripts/build_submission_figures.py` | 378 | 202 | 350 | 174 | 524 | 20 | S1 Fig, S2 Fig, S3 Fig, S4 Fig, S5 Fig |
| `composite_figS3.py` | `scripts/composite_figS3.py` | 454 | 187 | 412 | 145 | 557 | 23 | S3 Fig |
| `generate_phase1_figures.py` | `scripts/generate_phase1_figures.py` | 1,020 | 386 | 963 | 329 | 1,292 | 36 | Fig 1, Fig 3, S1 Fig |
| `generate_phase2_figures.py` | `scripts/generate_phase2_figures.py` | 259 | 109 | 230 | 80 | 310 | 20 | Fig 1 |
| `generate_phase3_figures.py` | `scripts/generate_phase3_figures.py` | 1,060 | 298 | 1,018 | 256 | 1,274 | 28 | Fig 2, S2 Fig |
| `make_figure7.py` | `analysis/conserved_contribution/make_figure7.py` | 324 | 372 | 284 | 332 | 616 | 34 | Fig 5 |
| `markernull.py` | `analysis/sensitivity_analyses/markernull.py` | 237 | 140 | 223 | 126 | 349 | 10 | S5 Fig |
| `negative_control_figure.py` | `analysis/expanded_negative_controls/negative_control_figure.py` | 148 | 110 | 107 | 69 | 176 | 23 | S2 Fig |
| `polish_figS7.py` | `scripts/polish_figS7.py` | 205 | 225 | 155 | 175 | 330 | 26 | S1 Fig |

The function that builds each figure, the copies it loads, and how that stands beside the producers that the map names for the canonical figure (for the five main figures the assembler `build_main_figures.py` counts as named, by the sentence quoted in G1):

| Figure | Function of the review build | Copies it loads | Beside the producers that the map names |
| --- | --- | --- | --- |
| Fig 1 | `build_main_figures.py`, `build_fig1` (lines 136 to 156) | `generate_phase1_figures.py` (line 137), `generate_phase2_figures.py` (line 138) | the same scripts |
| Fig 2 | `build_main_figures.py`, `build_fig2` (lines 160 to 189) | `build_fig2c_bg.py` (line 161), `generate_phase3_figures.py` (line 162) | the same scripts |
| Fig 3 | `build_main_figures.py`, `build_fig3` (lines 193 to 200) | `generate_phase1_figures.py` (line 194) | the same scripts |
| Fig 4 | `build_main_figures.py`, `build_fig4` (lines 326 to 341) | none: it draws its panels itself (`fig4a_forest`, `fig4b_precision_vs_shift`, `fig4c_recovery`) | the same scripts |
| Fig 5 | `build_main_figures.py`, `build_fig5` (lines 345 to 364) | `make_figure7.py` (line 346) | the same scripts |
| S1 Fig | `build_submission_figures.py`, `build_s1` (lines 76 to 93) | `generate_phase1_figures.py` (line 77), `polish_figS7.py` (line 78) | it loads a copy of a script that the map does not name as a producer of this figure: `generate_phase1_figures.py`, `polish_figS7.py` |
| S2 Fig | `build_submission_figures.py`, `build_s2` (lines 97 to 133) | `generate_phase3_figures.py` (line 98), `negative_control_figure.py` (line 99), `56_add_figs2_panel_f.py` (line 100) | it loads a copy of a script that the map does not name as a producer of this figure: `generate_phase3_figures.py`, `negative_control_figure.py` |
| S3 Fig | `build_submission_figures.py`, `build_s3` (lines 137 to 148) | `composite_figS3.py` (line 138) | the same scripts |
| S4 Fig | `build_submission_figures.py`, `build_s4` (lines 152 to 158) | `49_build_figS7_matched_scale.py` (line 153) | the function stands in the copy of `build_submission_figures.py`, which the map does not name for this figure |
| S5 Fig | `build_submission_figures.py`, `build_s5` (lines 162 to 173) | `markernull.py` (line 163) | the function stands in the copy of `build_submission_figures.py`, which the map does not name for this figure |

### G3. Inputs of the review build that are not tracked in this clone

**Fig 5, panel D: four aggregate files, 54,770,068 B together, which are not in this clone.** The copy of `make_figure7.py` looks for them in this clone and then in the other clone: `revision/figures/src/make_figure7.py:80` "AGG_DIRS = [CC / "donor_stability", Path.home() / "cellwarp/analysis/conserved_contribution/donor_stability"]". Its header says the same (`revision/figures/src/make_figure7.py:40-42` "Panel D needs the per-donor aggregates agg_{human,mouse}_cap10000.npz and their _groups.csv, which git ignores. They are read from analysis/conserved_contribution/donor_stability/ of this clone if they are there, otherwise in place from the same folder of the other clone (~/cellwarp), read-only."). They are not on disk here, so the build read them in the other clone, as `RESULTS_brief9.md` records (`analysis/redteam/revision/RESULTS_brief9.md:37-39` "Fig 5D: the 100 donor-split values are recomputed from the per-donor aggregates, as the submitted builder does. The aggregates are in the other clone only. They were read there, in place, as ruling 1 accepted for RV23."). This lookup opened no file of the other clone; the sizes are those of a directory listing, and they equal the sizes in `deposit_untracked_needed.csv`, where the brief 11 lookup has the four as needed in the outputs record and not tracked.

| File | Bytes | Where | Rule that ignores such a file in this clone |
| --- | ---: | --- | --- |
| `agg_human_cap10000.npz` | 22,673,994 | `~/cellwarp/analysis/conserved_contribution/donor_stability/` (not in this clone) | `analysis/conserved_contribution/.gitignore:5:donor_stability/agg_*.npz` |
| `agg_human_cap10000_groups.csv` | 20,185 | `~/cellwarp/analysis/conserved_contribution/donor_stability/` (not in this clone) | `analysis/conserved_contribution/.gitignore:6:donor_stability/agg_*_groups.csv` |
| `agg_mouse_cap10000.npz` | 32,043,249 | `~/cellwarp/analysis/conserved_contribution/donor_stability/` (not in this clone) | `analysis/conserved_contribution/.gitignore:5:donor_stability/agg_*.npz` |
| `agg_mouse_cap10000_groups.csv` | 32,640 | `~/cellwarp/analysis/conserved_contribution/donor_stability/` (not in this clone) | `analysis/conserved_contribution/.gitignore:6:donor_stability/agg_*_groups.csv` |

**All ten figures: the Arial font of the system.** The builds set every text in Arial and stop if it is not installed: `revision/figures/src/revfig_common.py:72-73` "def require_arial(): """Stop point 5 of the brief: no figure is built if Arial is not installed."""". The function asks the font manager of matplotlib for each of four faces (`fm.findfont`, line 77) and stops unless the file found bears the expected name (the four names at lines 62 to 65); no path is written in the build scripts. The one path written out is in the check script (`revision/figures/src/check_figures.py` line 297: `/System/Library/Fonts/Supplemental/Arial.ttf`). On this machine that folder holds the four files: `Arial.ttf` 773,236 B, `Arial Bold.ttf` 750,984 B, `Arial Italic.ttf` 553,284 B, `Arial Bold Italic.ttf` 558,672 B. The clone tracks 2 font files (`assets/fonts/DejaVuSans-Bold.ttf`, `assets/fonts/DejaVuSans.ttf`); they are not Arial, and 0 of the 15 scripts name them.

**S2 Fig, panel F: the draws are tracked now.** `RESULTS_brief9.md` names draws kept under an ignored folder (`analysis/redteam/revision/RESULTS_brief9.md:40-42` "S2 Fig F, MCA × HCA (T24): the histogram is the 10,000 draws that RV9's run left in 'data/revision/rv9/out_script14/'. Their median equals RV9's stored null median exactly. Brief 10 may want tracked copies of both, as was done for the mouse lemur draws."). The second pass changed that (`analysis/redteam/revision/RESULTS_brief9_pass2.md:38` "**The MCA × HCA panel of S2 Fig F now reads the tracked copy** of RV9's draws."): the copy `56_add_figs2_panel_f.py` names the tracked file at its line 64, `RV9_DRAWS = "analysis/redteam/revision/rv9_mca_hca_null_draws.npy"`. `analysis/redteam/revision/rv9_mca_hca_null_draws.npy` (80,128 B) holds the same bytes as `data/revision/rv9/out_script14/null_distribution.npy`, which is still on disk and is ignored by `.gitignore:2:data/`.

**Everything else that the 15 scripts name is tracked,** by the static reading of the brief 11 lookup (`DEPOSIT_LOOKUP.md` line 352), which still holds: no file of the review copy has changed since `7f52190`, the commit at which that reading was made (0 files changed). For this part the strings of the 15 scripts were read again: 54 resolve to tracked files as written, and 14 do not. Of those 14, each is one of the four aggregate files: `agg_human_cap10000.npz`, `agg_human_cap10000_groups.csv`, `agg_mouse_cap10000.npz`, `agg_mouse_cap10000_groups.csv`; or the Arial font: `/System/Library/Fonts/Supplemental/Arial.ttf`, `Arial.ttf`; or a file name that a script joins to a folder, with the tracked file of that name: `build_reports.json` (`revision/figures/out/build_reports.json`), `centroids_human_35.csv` (`output/phase2/scaled_35types/centroids_human_35.csv`), `centroids_mouse_35.csv` (`output/phase2/scaled_35types/centroids_mouse_35.csv`), `check_report.json` (`revision/figures/out/check_report.json`), `contact_sheet.png` (`revision/figures/out/contact_sheet.png`), `pca_centroids_35.npz` (`output/phase2/scaled_35types/pca_centroids_35.npz`), `s13_inventory_closed.csv` (`analysis/redteam/revision/s13_inventory_closed.csv`), `text_audit.json` (`revision/figures/out/text_audit.json`).

| Figure | Inputs that are not tracked in this clone |
| --- | --- |
| Fig 1 | the Arial font of the system |
| Fig 2 | the Arial font of the system |
| Fig 3 | the Arial font of the system |
| Fig 4 | the Arial font of the system |
| Fig 5 | the four aggregate files (54,770,068 B), in the other clone; the Arial font of the system |
| S1 Fig | the Arial font of the system |
| S2 Fig | the Arial font of the system |
| S3 Fig | the Arial font of the system |
| S4 Fig | the Arial font of the system |
| S5 Fig | the Arial font of the system |

### G4. What `build_submission_tiffs.py` fixes in code, beside what the review figures are

The canonical TIFF files are written by `docs/submission/plosone/figures/build_submission_tiffs.py`, which rasterises the canonical PDF files and does not draw them again: `docs/submission/plosone/figures/build_submission_tiffs.py:10-13` "This rasterises the existing PDFs. It does not regenerate them: Fig 5D is not bit-reproducible from tracked data, so running the producers could change a deposited figure. The PDFs are the vector origin and at 300 dpi they land on the pixel dimensions tabulated in FIGURES, so nothing is resampled.". The review TIFF files did not come from it. `revfig_common.py` writes them with the figure, at 600 dpi, or at 300 if the file at 600 would pass its limit of bytes (`revision/figures/src/revfig_common.py:573` """"Write out/<stem>.pdf, .png (150 dpi) and .tif (RGB, LZW, 600 dpi; 300 if 600 passes 10 MB).""""; the limit at line 60: `TIFF_MAX_BYTES = 10 * 1000 * 1000`).

| Constant of the builder | Line | Value | What the review TIFF files are |
| --- | --- | --- | --- |
| `DPI` | 119 | 300 | 600 in all five |
| `PLOS_MIN_WIDTH_PX`, `PLOS_MAX_WIDTH_PX` | 120, 121 | 789 to 2250 pixels (2.63 to 7.5 in at 300 dpi) | 4,326 to 4,465 pixels at 600 dpi (7.21 to 7.44 in) |
| `PLOS_MAX_HEIGHT_PX` | 122 | 2625 pixels (8.75 in at 300 dpi) | 1,772 to 4,885 pixels at 600 dpi (2.95 to 8.14 in) |
| `PLOS_MAX_BYTES` | 123 | 10 * 1024 * 1024 (10,485,760 B) | 592,976 to 1,920,582 B |
| `COMPRESSION_LZW` | 146 | 5, the tag value of LZW | LZW, RGB, one image each |
| `FIGURES` | 103 | one row a figure: the name of the TIFF, the stem of its source, the exact pixel size of the TIFF and that of the PNG beside it | the table below |

| Figure | TIFF name | Source stem in the table | TIFF pixels fixed | PNG pixels fixed | Page of the review PDF, points | That page at 300 dpi, pixels | Review TIFF | Review PNG, pixels | Page within a pixel of the fixed size |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Fig 1 | `Fig1.tif` | `Fig1_configuration_conserved` | 2220 x 1248 | 2220 x 1248 | 535.12 x 321.25 | 2229.7 x 1338.5 | 4459 x 2677 at 600 dpi | 1114 x 669 | no |
| Fig 2 | `Fig2.tif` | `Fig2_two_layers_bg` | 2220 x 1860 | 2220 x 1860 | 530.69 x 586.24 | 2211.2 x 2442.7 | 4422 x 4885 at 600 dpi | 1105 x 1221 | no |
| Fig 3 | `Fig3.tif` | `Fig3_configuration_robust` | 2220 x 900 | 2220 x 900 | 519.15 x 237.68 | 2163.1 x 990.3 | 4326 x 1980 at 600 dpi | 1081 x 495 | no |
| Fig 4 | `Fig4.tif` | `Fig4_pertype_not_resolvable` | 2220 x 960 | 2220 x 960 | 535.92 x 212.73 | 2233.0 x 886.4 | 4465 x 1772 at 600 dpi | 1116 x 443 | no |
| Fig 5 | `Fig5.tif` | `Fig5_conserved_identity_genes` | 1905 x 1644 | 1902 x 1641 | 535.33 x 440.22 | 2230.6 x 1834.3 | 4461 x 3668 at 600 dpi | 1115 x 917 | no |

Read from these numbers, and not run. The builder takes each source from its own folder by the stem of its table (line 311: `rendered, box_width, box_height = render_pdf(HERE / (stem + ".pdf"))`), requires the page rasterised at 300 dpi to have exactly the pixel size of the table (line 312) and the PNG beside it to have the size fixed for it (line 322), and writes where `--output-dir` says, by default into that same folder (line 388). The review figures are named `Fig1` to `Fig5`, not by those stems; no page of a review figure is within a pixel of the size that the table fixes for it; and the review PNG files are written at 150 dpi (`revfig_common.py` line 590), half the pixels of the page at 300. The builder was not run on the review figures: it is not among the programs that rule 4 of the brief allows in scratch.

**Not settled in Part G.** (1) What `build_submission_tiffs.py` does with the review figures: read from its table and its guards above, not run. *What would settle it:* a run in scratch, which this brief does not allow. (2) Whether a figure build reads a file whose name it puts together at run time: the static reading finds the names that the scripts spell (item 7 of the brief 11 lookup). *What would settle it:* a run of the builds, which this lookup may not make. (3) Which files the manuscript means by "per-donor aggregate files", the four that the Fig 5 build reads or all 14 of the folder (item 1 of the brief 11 lookup, open still). *What would settle it:* the author.

## Part H. The declarations and the documents (`promotion_documents.csv`)

### H1. Line numbers of the manuscript that `revision/fields/declarations_revised.txt` cites

The file was searched for every form in which a line can be cited (`manuscript_combined.txt:<n>`, `line <n>`, `lines <n> to <m>`, `MS:<n>`, `l. <n>`, and a bare `:<n>` after a blank). It cites a line of the manuscript in 2 places, both in one sentence: `revision/fields/declarations_revised.txt:217-220` "(This statement appears as a dedicated subsection of the Materials and Methods in the manuscript, at manuscript_combined.txt:136 under the heading at :134, and the same text was entered verbatim into the Editorial Manager ethics field at submission."

| Line of the revised declarations | Written | Line cited | That line of the canonical manuscript | That line of the revised manuscript | Where the text of the canonical line stands in the revised manuscript | The same citation in `docs/declarations.txt` |
| ---: | --- | ---: | --- | --- | --- | --- |
| 218 | `manuscript_combined.txt:136` | 136 | "This study is a computational reanalysis of previously published, publicly available single-cell and single-n…" | "Treating cell types as landmarks and comparing species by superimposition separates two things that a single …" | line 156 | line 198 |
| 219 | `:134` | 134 | "Ethics statement" | an empty line | line 154 | line 199 |

Both numbers are right for the canonical manuscript, `docs/submission/plosone/manuscript_combined.txt`, which is the text as submitted. In the revised manuscript the heading and the statement stand 20 lines further down, and the two cited lines hold other text. `docs/declarations.txt` holds the same two citations, and there they point where they say.

### H2. Section 3, quoted in full from both files

`docs/declarations.txt`, lines 127 to 134:

```
================================================================
SECTION 3 — DECLARATION OF INTERESTS
================================================================

Declaration of Interests

The author declares no competing interests.

```

`revision/fields/declarations_revised.txt`, lines 147 to 154:

```
================================================================
SECTION 3 — DECLARATION OF INTERESTS
================================================================

Declaration of Interests

The author declares no competing interests.

```

The two sections are the same, line for line. Nothing was changed.

### H3. The ten documents

`promotion_documents.csv` has 210 rows of two kinds. (a) *Names a canonical file of Part A:* the rows of Part B whose referring file is one of the ten documents; the column `detail` says whether the file is named by its name or by its stem. (b) *Prints a submitted value of the census:* the line holds, as a whole number, the first decimal number of a cell `submitted_value` or `submitted_raw_p` of `census_stale_values.csv` (49 distinct numbers; integers were left out, because they would match everywhere). For each row of the census that has that number, `detail` says whether the closed inventory prints the same number at those digits or another ("now ..."). A match is of digits, not of meaning: a number such as 0.0001 belongs to many rows of the census, and a line may print it for another quantity.

| Document | Lines | Lines that name a canonical file | Files named | Which lines | Lines that print a submitted value | Values | Which lines | of them, lines where the number has changed | Which lines |
| --- | ---: | ---: | ---: | --- | ---: | ---: | --- | ---: | --- |
| `CROSSWALK.md` | 750 | 23 | 27 | 65, 93, 95, 104, 115 to 117, 153, 165 to 177, 395, 565 | 51 | 29 | 132 and 133, 222 and 223, 226 and 227, 237, 245 and 246, 265, 318, 339, 360, 364, 372, 374, 394, 438 and 439, 441 and 442, 445 and 446, 449 to 451, 454 and 455, 457, 473, 485, 487 and 488, 518 and 519, 532, 534, 536, 552 and 553, 565, 598, 612 to 614, 616, 634, 658, 682, 695 and 696 | 17 | 132, 245, 449, 451, 454 and 455, 457, 473, 532, 536, 552 and 553, 565, 614, 634, 682, 695 |
| `reproduce/figure_script_map.md` | 301 | 22 | 27 | 7, 27, 36, 49, 67, 77, 97, 119, 131 to 141, 152, 281, 296 | 3 | 3 | 74, 151, 279 | 1 | 74 |
| `reproduce/README.md` | 740 | 33 | 14 | 296 and 297, 299, 301, 304, 312, 317, 328, 331, 372, 385, 389 and 390, 394 to 396, 400 to 402, 421, 425 and 426, 521 and 522, 538, 640 and 641, 643, 647, 691, 734 to 736 | 1 | 2 | 153 | 0 | none |
| `README.md` | 342 | 3 | 5 | 200, 233, 335 | 1 | 1 | 256 | 0 | none |
| `docs/supplementary_materials/MANIFEST.md` | 62 | 6 | 6 | 8, 17, 19, 24, 36, 57 | 0 | 0 | none | 0 | none |
| `DEPOSIT_MANIFEST.md` | 199 | 1 | 1 | 102 | 0 | 0 | none | 0 | none |
| `DATA_SOURCES.md` | 195 | 1 | 1 | 6 | 0 | 0 | none | 0 | none |
| `SCOPE.md` | 280 | 5 | 4 | 127, 131, 190, 238, 241 | 4 | 4 | 77, 83, 188, 231 | 2 | 77 and 188 |
| `docs/submission/plosone/NUMBER_DIFF.md` | 160 | 2 | 3 | 10 and 11 | 13 | 18 | 14, 27, 29, 32 to 39, 41, 44 | 7 | 14, 27, 35 to 38, 41 |
| `CITATION.cff` | 39 | 0 | 0 | none | 0 | 0 | none | 0 | none |
| **all** |  | 96 |  |  | 73 |  |  | 27 |  |

`CITATION.cff` names no canonical file and prints no submitted value. Nothing was edited.

**Not settled in Part H:** nothing by the files. Whether Section 3 changes is with the author, as the brief says.

## Part I. The upload set (`promotion_upload_set.csv`)

`docs/submission/plosone/SUBMISSION_RECORD.md` is the record of what was sent in August. Its table lists the 28 files of the submission of 24 August, and its text says what the resubmission of 25 August changed: `docs/submission/plosone/SUBMISSION_RECORD.md:86-90` "**This table is the 24 August submission, 28 files assembled at '5e77414'.** The 25 August resubmission changed three of its rows and is recorded in the resubmission section below: the manuscript DOCX was rebuilt (72,741 B, from the abstract edit at '4b2d14b'), 'coverletter.txt' was replaced by 'coverletter.docx', and the completed Human Participants Research Checklist was added, taking the File Inventory from 28 items to 29. Every other row below is still current."

`promotion_upload_set.csv` has 54 rows: the 28 items of August, 2 notes on the resubmission of 25 August, 4 new items and 20 files of the review copy that take the place of no August item.

- **27 of the 28 August items have a file of the review copy that would take their place.** The bytes differ in 17 and are equal in 10, all of them tables (`S2_Table.xlsx`, `S3_Table.csv`, `S4_Table.csv`, `S5_Table.csv`, `S6_Table.xlsx`, `S7_Table.csv`, `S8_Table.csv`, `S9_Table.csv`, `S11_Table.csv`, `S12_Table.csv`). The name differs in 20 and is the same in 7 (`Fig1.tif`, `Fig2.tif`, `Fig3.tif`, `Fig4.tif`, `Fig5.tif`, `S1_Text.txt`, `S2_Text.txt`).
- **New in this revision, 4:** `S15_Table.csv`, `S16_Table.csv`, `S17_Table.csv`, `S18_Table.csv` (S15 to S18 Table).
- **August items without a successor in the review copy:** `coverletter.txt` (item 28 of the table). By the text of the record two more things were sent on 25 August that the review copy does not hold either: coverletter.docx (took the place of coverletter.txt); Human Participants Research Checklist (added). The review copy has no cover letter and no checklist.
- **Files of the review copy that take the place of no August item, 20:** the source text of the manuscript 1; another format of a figure 15; a field 2; a document of the review copy 2. They are listed so that the table accounts for every file of Part A and for the three review documents.
- **The record against the canonical files:** 26 of the 28 August items have a tracked canonical file at the tip, and the md5 of each equals the md5 that the record gives. The other 2 are the DOCX and the cover letter, which rules of `.gitignore` keep out of the repository (`.gitignore:204` "docs/submission/plosone/*.docx"; `.gitignore:195-196` "# Editor cover letters: submission correspondence, kept local, never tracked or shipped cover*letter*.txt"). The script that builds the cover letter, `docs/submission/plosone/build_coverletter_docx.py`, is tracked.

| Item | Uploaded in August as | Bytes then | File of the review copy | Bytes | Bytes differ | Name differs |
| ---: | --- | ---: | --- | ---: | --- | --- |
| 1 | `CellWarp_PLOSONE_manuscript.docx` | 72,805 | `revision/review/CellWarp_PLOSONE_manuscript_revised.docx` | 83,458 | yes | yes |
| 2 | `Fig1.tif` | 337,886 | `revision/figures/out/Fig1.tif` | 1,015,300 | yes | no |
| 3 | `Fig2.tif` | 539,834 | `revision/figures/out/Fig2.tif` | 1,768,048 | yes | no |
| 4 | `Fig3.tif` | 245,284 | `revision/figures/out/Fig3.tif` | 598,868 | yes | no |
| 5 | `Fig4.tif` | 189,214 | `revision/figures/out/Fig4.tif` | 592,976 | yes | no |
| 6 | `Fig5.tif` | 630,936 | `revision/figures/out/Fig5.tif` | 1,920,582 | yes | no |
| 7 | `figS1_pipeline_validation.pdf` | 637,070 | `revision/figures/out/S1_Fig.pdf` | 61,466 | yes | yes |
| 8 | `figS2_parameter_protocol_sensitivity.pdf` | 1,118,522 | `revision/figures/out/S2_Fig.pdf` | 82,425 | yes | yes |
| 9 | `figS3_bootstrap_rankings.pdf` | 525,295 | `revision/figures/out/S3_Fig.pdf` | 55,320 | yes | yes |
| 10 | `figS4_matched_scale_control.pdf` | 58,243 | `revision/figures/out/S4_Fig.pdf` | 51,024 | yes | yes |
| 11 | `figS5_markernull.pdf` | 24,130 | `revision/figures/out/S5_Fig.pdf` | 39,960 | yes | yes |
| 12 | `table_S1.xlsx` | 9,161 | `revision/tables/S1_Table.xlsx` | 9,165 | yes | yes |
| 13 | `table_S2.xlsx` | 8,634 | `revision/tables/S2_Table.xlsx` | 8,634 | no | yes |
| 14 | `table_S3.csv` | 1,759 | `revision/tables/S3_Table.csv` | 1,759 | no | yes |
| 15 | `table_S4.csv` | 394 | `revision/tables/S4_Table.csv` | 394 | no | yes |
| 16 | `table_S5.csv` | 4,338 | `revision/tables/S5_Table.csv` | 4,338 | no | yes |
| 17 | `Table_S6_CPC1_driver_genes.xlsx` | 59,428 | `revision/tables/S6_Table.xlsx` | 59,428 | no | yes |
| 18 | `table_S7_layer1_housekeeping_exclusion.csv` | 190 | `revision/tables/S7_Table.csv` | 190 | no | yes |
| 19 | `table_S9_genestd_standardization.csv` | 298 | `revision/tables/S8_Table.csv` | 298 | no | yes |
| 20 | `table_S9_schemeB_CPC1_markers.csv` | 175 | `revision/tables/S9_Table.csv` | 175 | no | yes |
| 21 | `table_S10_markernull.csv` | 598 | `revision/tables/S10_Table.csv` | 5,832 | yes | yes |
| 22 | `table_S11_gene_conservation.csv` | 2,788,747 | `revision/tables/S11_Table.csv` | 2,788,747 | no | yes |
| 23 | `table_S12_software_environment.csv` | 784 | `revision/tables/S12_Table.csv` | 784 | no | yes |
| 24 | `table_S13_test_inventory.xlsx` | 12,545 | `revision/tables/S13_Table.xlsx` | 45,130 | yes | yes |
| 25 | `table_S14_layer2_dimension.csv` | 3,732 | `revision/tables/S14_Table.csv` | 3,747 | yes | yes |
| 26 | `S1_Text.txt` | 40,043 | `revision/text/S1_Text.txt` | 58,571 | yes | no |
| 27 | `S2_Text.txt` | 6,703 | `revision/text/S2_Text.txt` | 6,794 | yes | no |
| 28 | `coverletter.txt` | 3,347 | none |  |  |  |

The first item is the manuscript as a DOCX. The record gives 72,805 B for the file of 24 August and 72,741 B for the file rebuilt on 25 August; the canonical DOCX is not tracked, and the header of the builder copy says of the DOCX it writes that it is not the file for upload (Part E).

**The journal's rule for file names.** The tracked files record a rule for the figures and none for the other items:

- `docs/submission/plosone/figures/build_submission_tiffs.py:5-8` "PLOS accepts TIFF or EPS only, at 300 to 600 ppi, RGB (8 bit/channel) or grayscale, under 10 MB, and requires the file name to match the in-text citation, so a citation of Fig 1 needs a file named Fig1.tif. The deposited figures exist as PDF and PNG only."
- `docs/submission/plosone/figures/build_submission_tiffs.py:96` "# A citation of "Fig N" in the manuscript must resolve to the file "FigN.tif"."
- `reproduce/figure_script_map.md:105-107` "few pixels differently. The '.tif' files are the artifacts uploaded to PLOS, whose file names must match the in-text citations; the '.pdf' and '.png' remain the deposited figures."
- `docs/supplementary_materials/MANIFEST.md:41-43` "No combined Supporting Information PDF is built or deposited; Supporting Information travels as the separate PLOS-named items listed above, and 'scripts/assemble_supplementary_pdf.py' is retired."

The first three say that the name of a figure file must match its citation in the text (`Fig1.tif` for Fig 1). The fourth says that the supporting information travels as separate items "PLOS-named"; it does not state the rule. The record itself speaks of the format of the supporting texts and not of names: among what passed the journal's check without remark (`docs/submission/plosone/SUBMISSION_RECORD.md:219-220` "All of the following passed **unchanged and unremarked**") it lists `docs/submission/plosone/SUBMISSION_RECORD.md:226-227` "**the '.txt' Supporting Information files**, 'S1_Text.txt' and 'S2_Text.txt', uploaded as plain text rather than converted -- the DOC/DOCX/RTF rule reaches the manuscript, not SI".

**No tracked document records the journal's rule for the names of supporting-information files** (`S1_Table.xlsx` or another form). Two searches were made over every tracked text file outside `analysis/redteam/` and the review copy. For a sentence on naming (file names that "must" match or be named, a naming rule or convention, what PLOS requires or accepts of a name): 4 lines, of which one is the line of the figure map quoted above and the other 3 speak of other conventions (`analysis/bootstrap_rankings/bootstrap_ranking_analysis.py:276`, `output/validation/t3e_feasibility/tier2_feasibility_report.md:37`, `output/validation/t3e_feasibility/tier2_raw/calderon_geo_metadata.txt:56`). For a file name of the form `S<n>_Table`, `S<n>_Fig` or `S<n>_Text`: 14 lines in 9 files (`CROSSWALK.md` 1, `README.md` 1, `docs/submission/plosone/NUMBER_DIFF.md` 1, `docs/submission/plosone/SUBMISSION_RECORD.md` 3, `reproduce/README.md` 4, `reproduce/run_all.sh` 1, `scripts/46_synthesis_pass_supplementary_table_edits.py` 1, `scripts/table1_formatting.py` 1, `tests/test_submission_packet_consistency.py` 1); each names a file or stands in a comment, and none states a rule for names. The two passages of `build_submission_tiffs.py` and the sentence of `MANIFEST.md` were found by reading those files for Parts G and A.

**Not settled in Part I.** The journal's rule for the names of supporting-information files, and with it whether the names of the review copy (`S1_Table.xlsx` to `S18_Table.csv`, `S1_Fig.pdf` to `S5_Fig.pdf`) are the names to upload. *What would settle it:* the journal's guidelines, which this lookup may not fetch, or a word of the author.

## Part J. The marked-up copy (report only)

Nothing was rebuilt. The two DOCX files of `revision/review/` were opened and their parts read; the two builders were read as text. `revision/review/CellWarp_PLOSONE_manuscript_markup.docx` is written by `revision/review/src/build_markup_docx.py` (487 lines), `revision/review/CellWarp_PLOSONE_manuscript_revised.docx` by the builder copy of Part E.

|  | Revised DOCX | Where the builder copy sets it | Marked-up DOCX | Where `build_markup_docx.py` sets it |
| --- | --- | --- | --- | --- |
| Page size | 8.5 x 11 in | not set in the builder copy: the page of the default document of python-docx | 8.5 x 11 in | not set (`Document()` at line 357) |
| Margins | top and bottom 1 in, left and right 1.25 in | not set: the default document | top and bottom 1 in, left and right 1.25 in | not set |
| Font | Times New Roman | `FONT_NAME = "Times New Roman"` (line 317), put on the styles by `set_style_font` (lines 714 to 725) from `configure_styles` (lines 728 to 734) | Times New Roman | `FONT = "Times New Roman"` (line 97), put on three styles at lines 358 to 367 |
| Size of the text | 12 pt | `FONT_SIZE = Pt(12)` (line 318) | 11 pt | `document.styles["Normal"].font.size = Pt(11)` (line 368) |
| Sizes of the headings | 18, 16 and 14 pt | `HEADING1_SIZE`, `HEADING2_SIZE`, `HEADING3_SIZE` (lines 320 to 322) | 16 and 13 pt | `document.styles["Heading 1"].font.size = Pt(16)`, `document.styles["Heading 2"].font.size = Pt(13)` (lines 369 and 370) |
| Line spacing | 197 paragraphs at double spacing (480 twentieths of a point, rule auto) | `LINE_SPACING = 2.0` (line 324), set on each paragraph at lines 832 and 862 | 232 paragraphs at the spacing of the style, which sets none: single | not set: no line of the script sets a spacing |
| Line numbers | continuous, every line (`w:lnNumType`, countBy 1, restart continuous) | `configure_section` (lines 750 to 769; the element at lines 766 to 768) | none | not set: the script has no such element |
| Page numbers | a PAGE field in the footer (1 footer) | `add_page_field` (lines 737 to 747), called from `configure_section` | none: the file has no footer | not set |

The revised DOCX has 197 paragraphs and one table in 83,458 B; the marked-up DOCX has 232 paragraphs and one table in 95,513 B. The marked-up copy holds the text that was struck out as well as the text that was added, so its lines are not those of the revised DOCX: line numbers in it would count its own lines.

**What it would take for the marked-up copy to carry the page style of the revised DOCX with continuous line numbers.** More than a constant, and less than a rewrite. By what it would touch:

- *Page size and margins:* nothing. Both files take them from the default document, and they are equal.
- *Font:* nothing; it is the same.
- *Size of the text:* one constant, the `Pt(11)` of line 368. The sizes of the headings are two more, at lines 369 and 370.
- *Line spacing:* a few lines. The script sets no spacing. The builder copy sets it paragraph by paragraph (lines 832 and 862); the script of the marked-up copy adds its paragraphs in 5 calls of `add_paragraph` and builds 1 table.
- *Line numbers and page numbers:* more. The script has nothing for a section or a footer. In the builder copy they are the work of two functions, `configure_section` (20 lines) and `add_page_field` (11 lines), with one call (line 810: `configure_section(document.sections[0])`). The script of the marked-up copy does not import the builder copy: it reads one constant out of its text (line 90: `BUILDER_COPY = HERE / "build_manuscript_docx_review.py"     # holds the column widths of Table 1 (third pass)`; line 109: `found = re.findall(r"^TABLE_COLUMN_WIDTHS = (\{.*\})$", BUILDER_COPY.read_text(encoding="utf-8"), flags=re.M)`). If it imported the two functions, the import would run the module of the builder copy, which reads the structure file as it loads (its line 148; Part E2).

**Not settled in Part J:** nothing by the files; which of the ways is taken is a choice (last section).

## Part K. Untracked files that a build or a record needs

The brief 11 lookup answered this part by a static reading, and the brief asks that it be cited and checked, not done again: step 1 is its section B3 with `deposit_untracked_needed.csv` (`DEPOSIT_LOOKUP.md` lines 329 to 353), step 2 its section B2 (lines 241 to 328), step 3 its section D2 (lines 782 to 818).

**Do they hold at the tip?** Yes, with the differences that the lookup itself made by being committed:

| Section | Line of `DEPOSIT_LOOKUP.md` | What | As the brief 11 lookup has it | At the tip `fa7ec98` | Difference |
| --- | ---: | --- | --- | --- | --- |
| B2 | 243 | tracked files added since 4b2d14b | 507 files, 67,312,923 B | 513 files, 68,066,763 B | 6 files, 753,840 B |
| B2 | 243 | tracked files modified since 4b2d14b | 8 | 8 | none |
| B2 | 282 | of them under analysis/redteam/ | 365 files, 49,259,367 B | 371 files, 50,013,207 B | 6 files, 753,840 B |
| B2 | 283 | of them under docs/submission/plosone/revision/ | 137 files, 18,028,378 B | 137 files, 18,028,378 B | none |
| B3 | 331 | rows of deposit_untracked_needed.csv | 63 | 63 | none |
| B3 | 331 | files needed in a record and not tracked | 47 files, 162,592,500 B | 47 files, 162,592,500 B | none |
| B3 | 331 | of them for the outputs record | 8 files, 54,830,636 B | 8 files, 54,830,636 B | none |
| B3 | 331 | of them for the basal-ganglia record | 39 files, 107,761,864 B | 39 files, 107,761,864 B | none |
| B3 | 331 | not settled | 11 files, 241,204,029 B | 11 files, 241,204,029 B | none |
| D2 | 784 | commits ahead of origin/main | 117 | 119 | 2 commits |
| D2 | 803 | tracked files that hold the home path | 52 (40 .log, 10 .json, 1 .py, 1 .txt) | 52 (40 .log, 10 .json, 1 .py, 1 .txt) | none |

Every difference is the 6 records of that lookup (753,840 B, added by `fff9a12`) and its two commits (`fff9a12` and `fa7ec98`). No other tracked file has changed since it began.

- **Step 1, files needed and not tracked** (`deposit_untracked_needed.csv`, 63 rows): 47 files needed in a record and not tracked, 162,592,500 B (8 for the outputs record, 54,830,636 B; 39 for the basal-ganglia record, 107,761,864 B); 11 not settled, 241,204,029 B; 5 not needed. Of the 63 rows 49 lie in this clone, and all 49 have the size that the table gives; none has become tracked.
  The 39 files of the basal-ganglia record are the 39 members of the safety copy of Step 0b.
- **The builds of the review copy** (line 352 of that report): 42 build scripts, 423 files named, 420 inside the clone and all of them tracked, 3 outside it, which are system fonts. The folder holds the same 42 scripts now (fields 1, figures 15, review 6, tables 15, text 5), and no file of the review copy has changed since `7f52190` (Part G3). The one read of files that are not tracked is the read of the four aggregate files for Fig 5.
- **Step 2, what the branch adds** (section B2): 513 files added and 8 modified since `4b2d14b`, 68,066,763 B added; 371 of them under `analysis/redteam/` (50,013,207 B) and 137 in the review copy (18,028,378 B). One tracked file is above 10 MB, `output/phase2/dnds/gene_loadings_all.csv` (13,042,537 B), and it was not added by this branch.
- **Step 3, the public step** (section D2): the branch is 119 commits ahead of `origin/main` as the clone holds it (no fetch was made), and 52 tracked files hold the path of the home folder (40 .log, 10 .json, 1 .py, 1 .txt; 51 of them under `analysis/redteam/`, 1 in the review copy).

**Added by the dry run.** No run of Part F failed for want of a file that is not tracked. Every run was made on the export, which holds tracked files only. The 3,200 rows of `promotion_dry_run.csv` have these results: passed 3,125, failed 75. None of the rows that did not pass has a message that speaks of a missing file. So no gate, test or DOCX builder that was run needs a file of the clone that is not tracked. The figure builds were not run (Part G).

**Not settled in Part K.** The 11 rows that the brief 11 lookup left not settled (241,204,029 B) are not settled still: 10 further aggregate files of the folder `donor_stability/`, which are in the other clone (239,096,730 B; item 1 of that lookup: which files the manuscript means by "per-donor aggregate files"), and `data/redteam_gate3/step0/tf/DatabaseExtract_v_1.01.csv` (2,107,299 B; item 2: whether a record must hold it). *What would settle them:* the author for the first, and the terms of the source of the file for the second.

## Part L. Three lookups for the text

### L1. The order of plans and results (`promotion_gate_order.csv`)

The sentence of the revised manuscript: `revision/text/manuscript_combined.txt:218` "For the analyses added after submission the repository does record the order: each plan, with the rule for reading its result, is a commit of its own that precedes the commit of the corresponding script and result, and later amendments are appended and dated, not edited in place."

The history of the branch has 318 commits and no merge, so that "before" is the order of the commits; the dates are given beside. `promotion_gate_order.csv` has 133 rows in four parts: 62 files of the seven commits, 29 pairs of a row of S13 Table and a source file, 17 blocks of `analysis/redteam/revision/PLAN.md`, and 25 tests of that plan by their code. The fourth part is not asked for by the brief; it was added because the blocks alone do not answer the sentence (see (d)).

**(a) The seven commits of 18 September 2026.** Each changes the plan of a gate together with other files. The class of each file was decided by rule, in this order: *plan*, a file named `PLAN.md`; *script*, a `.py` or `.sh` file; *other*, another `.md` file (notes or a report); *result of a test that the plan specifies*, a file that is the source file of a row of S13 Table; *input fetched or prepared before the tests*, a file in a folder `orthologs/`, a file whose name begins with `prep`, or a file that a script named `prep...` names; *other* failing all of these. The column `decided_by` gives the rule and the scripts for each file.

| Commit | Date | Message | plan | script | input | result | other | all | What it does to the plan |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `a00f887` | 18 Sep 13:30 | pre-specified Gate 1 plan | 1 | 3 | 0 | 0 | 1 | 5 | adds `analysis/redteam/PLAN.md`, 192 lines |
| `79084d3` | 18 Sep 15:39 | pre-specified Gate 1 follow-up | 1 | 1 | 0 | 0 | 1 | 3 | appends 178 lines to `analysis/redteam/PLAN.md` |
| `475e827` | 18 Sep 16:51 | pre-specified Gate 2 plan | 1 | 4 | 18 | 0 | 1 | 24 | adds `analysis/redteam/gate2/PLAN.md`, 215 lines |
| `e55a3dc` | 18 Sep 17:35 | Gate 2 Step 0 amendments | 1 | 3 | 2 | 0 | 1 | 7 | appends 105 lines to `analysis/redteam/gate2/PLAN.md` |
| `68594c4` | 18 Sep 18:31 | pre-specified Gate 2 part 2 | 1 | 0 | 0 | 0 | 1 | 2 | appends 121 lines to `analysis/redteam/gate2/PLAN.md` |
| `fc3c129` | 18 Sep 20:41 | pre-specified Gate 3 plan | 1 | 6 | 9 | 0 | 1 | 17 | adds `analysis/redteam/gate3/PLAN.md`, 166 lines |
| `b1ef4da` | 18 Sep 21:42 | Gate 3 Step 0 amendments | 1 | 1 | 1 | 0 | 1 | 4 | appends 294 lines to `analysis/redteam/gate3/PLAN.md` |
| **all** |  |  | 7 | 18 | 30 | 0 | 7 | 62 |  |

- **No file of the seven commits is the source file of a row of S13 Table,** so by the rule none is a result of a test that the plan specifies: 7 of the 62 files are plans, 18 scripts, 30 inputs and 7 notes or reports.
- **None of the seven is a commit of a plan alone.** Each holds the plan, a notes file or a report and, in all but `68594c4`, scripts or prepared inputs.
- **Where a plan is changed it is appended:** in the 4 commits that change a plan already there, the old text is the beginning of the new.
- **The plans of gates 2 and 3 ask for this themselves.** Each has a "Step 0", a feasibility check (`analysis/redteam/gate2/PLAN.md:27` "## Step 0 — feasibility check (STOP POINT: report before downloading or running)"; `analysis/redteam/gate3/PLAN.md:10` "## Step 0 — feasibility (STOP POINT)"), and asks that the plan be committed with its report: `analysis/redteam/gate2/PLAN.md:63-65` "Then pre-register: 'analysis/redteam/gate2/PLAN.md' with G1–G5 verbatim, commit 'redteam: pre-specified Gate 2 plan' together with FEASIBILITY.md, and stop."; `analysis/redteam/gate3/PLAN.md:153-155` "After Step 0: FEASIBILITY.md and PLAN.md committed ('redteam: pre-specified Gate 3 plan'); **stop and report**, with the R5b class mapping and the TF list committed in the same commit.". The later commits say when they were appended: `analysis/redteam/gate2/PLAN.md:221-222` "Appended after the Step 0 report (commit '475e827') and before any test ran. Everything above this heading is the plan as pre-registered, unedited."; `analysis/redteam/gate3/PLAN.md:172` "Appended after the Step 0 report (commit 'fc3c129'), before any R1–R7 statistic was computed". The plan of gate 1 has no Step 0.
- **3 prepared files hold fields whose names are those of a verdict, a p-value or a statistic** (a search of the field names; each is classed as an input because a script named `prep0...` of the same commit names it): `gate2/prep0_feasibility.json` in `475e827` (64 such fields, for example `A_hmba.donor_halves_on_human_macaque_55.Human.min50.types_pass_every_partition` = 45; the plan of the commit does not name the file); `gate2/prep0_regate_cells.json` in `475e827` (2 such fields, for example `human.passed` = True; the plan of the commit does not name the file); `gate3/prep0_regates.json` in `fc3c129` (19 such fields, for example `gate1_centroids.human.passed` = True; the plan of the commit does not name the file). They are the files of Step 0. Whether its checks are tests that the plan specifies is not settled (below).

**(b) The rows of S13 Table with a source under a gate folder.** 28 rows of `revision/tables/S13_Table.xlsx` name a source file under `analysis/redteam/gate1/` or `gate2/`; one of them, T186, names two, which makes 29 pairs. No row names a file under `gate3/`. The part of the plan was identified for all 29 pairs, by one of three rules, and none was guessed: 12 by rule 1, the plan names the script that writes the file, under the heading of the test; 16 by rule 2, the name of the file begins with the code of the heading (`v8_...` under "V8", `g3_...` under "G3"); 1 by rule 3, the script that writes the file gives the code in its first lines and the plan has an item of that code (T212, code A4). The plans are `analysis/redteam/PLAN.md` (20 pairs) and `analysis/redteam/gate2/PLAN.md` (9 pairs).

| Rows | Source file (under `analysis/redteam/`) | Part of the plan (file under `analysis/redteam/`) | Part of the plan first added | Source file first added | Script first added | Plan first |
| --- | --- | --- | --- | --- | --- | --- |
| T25, T26 | `gate1/followup/v8_matched_n_reruns.json` | `PLAN.md`: V8, lines 358 to 371 | `79084d3`, 18 Sep 15:39 | `b3f67d9`, 18 Sep 16:08 | `b3f67d9`, with the result | yes |
| T110, T188 | `gate2/g3_composition_matched.json` | `gate2/PLAN.md`: G3, lines 133 to 162 | `475e827`, 18 Sep 16:51 | `b8a3ccb`, 18 Sep 19:16 | `b8a3ccb`, with the result | yes |
| T111 to T113, T119 to T121, T123 to T125, T127 to T129 | `gate1/gate1_genespace_concordance_results.json` | `PLAN.md`: Test 1b, lines 24 to 55 | `a00f887`, 18 Sep 13:30 | `2b16c5d`, 18 Sep 15:16 | `a00f887`, with the plan | yes |
| T176 | `gate1/followup/v6_within_atlas_floor.json` | `PLAN.md`: V6, lines 310 to 335 | `79084d3`, 18 Sep 15:39 | `b3f67d9`, 18 Sep 16:08 | `b3f67d9`, with the result | yes |
| T177 | `gate1/followup/v7_within_atlas_precision.json` | `PLAN.md`: V7, lines 336 to 357 | `79084d3`, 18 Sep 15:39 | `b3f67d9`, 18 Sep 16:08 | `b3f67d9`, with the result | yes |
| T178 | `gate1/test1e_simulation_rerun.json` | `PLAN.md`: Test 1e, lines 121 to 138 | `a00f887`, 18 Sep 13:30 | `2b16c5d`, 18 Sep 15:16 | `2b16c5d`, with the result | yes |
| T179 | `gate1/test1d_plant_recover.json` | `PLAN.md`: Test 1d, lines 67 to 120 | `a00f887`, 18 Sep 13:30 | `2b16c5d`, 18 Sep 15:16 | `2b16c5d`, with the result | yes |
| T180 | `gate1/followup/v4_plant_mechanics.json` | `PLAN.md`: V4, lines 267 to 298 | `79084d3`, 18 Sep 15:39 | `b3f67d9`, 18 Sep 16:08 | `b3f67d9`, with the result | yes |
| T186 | `gate2/g2_cross_arm_concordance.json` | `gate2/PLAN.md`: G2, lines 103 to 132 | `475e827`, 18 Sep 16:51 | `731585d`, 18 Sep 17:50 | `731585d`, with the result | yes |
| T186 | `gate2/c3_distinctiveness_control.json` | `gate2/PLAN.md`: C3, lines 393 to 405 | `68594c4`, 18 Sep 18:31 | `b8a3ccb`, 18 Sep 19:16 | `b8a3ccb`, with the result | yes |
| T208 | `gate1/followup/v2_arm_perturbation.json` | `PLAN.md`: V2, lines 211 to 237 | `79084d3`, 18 Sep 15:39 | `b3f67d9`, 18 Sep 16:08 | `b3f67d9`, with the result | yes |
| T209 | `gate2/g1_benchmark_transfer.json` | `gate2/PLAN.md`: G1, lines 69 to 102 | `475e827`, 18 Sep 16:51 | `731585d`, 18 Sep 17:50 | `731585d`, with the result | yes |
| T210 | `gate2/c1_displacement_confirmation.json` | `gate2/PLAN.md`: C1, lines 345 to 374 | `68594c4`, 18 Sep 18:31 | `b8a3ccb`, 18 Sep 19:16 | `b8a3ccb`, with the result | yes |
| T211 | `gate2/g5_type_count_comparability.json` | `gate2/PLAN.md`: G5, lines 182 to 195 | `475e827`, 18 Sep 16:51 | `b8a3ccb`, 18 Sep 19:16 | `b8a3ccb`, with the result | yes |
| T212 | `gate2/prep1_hmba.json` | `gate2/PLAN.md`: A4, lines 262 to 269 | `e55a3dc`, 18 Sep 17:35 | `731585d`, 18 Sep 17:50 | `731585d`, with the result | yes |
| T213 | `gate2/g4_phylogenetic_validity.json` | `gate2/PLAN.md`: G4, lines 163 to 181 | `475e827`, 18 Sep 16:51 | `b8a3ccb`, 18 Sep 19:16 | `b8a3ccb`, with the result | yes |

- **The plan came first in 29 of 29 pairs** (28 of 28 rows): in each, the commit that added the part of the plan is an ancestor of the commit that added the source file, and the text of the part has not changed since.
- **The scripts.** For 17 pairs the script that writes the source file was first added by the commit that added the result; for 12, the rows of Test 1b, it was added by the commit that added the part of the plan (`a00f887`), so that plan and script are one commit and the result a later one.
- **Codes that the plan names again in lines added after the result was committed:** Test 1b and Test 1d, in lines added by `79084d3`; G1 and G2, in lines added by `68594c4`. The part that specifies each of these tests is unchanged since its commit. For Test 1b the later lines include the part of V1, which reads the result: `analysis/redteam/PLAN.md:194-197` "## V1 — the raw-correlation sign flip From 'gate1_genespace_concordance_results.json', tabulate per pair (Sun 2023, PanSci, CellHint): matched n, and ρ with both CIs for every metric.".
- **Two rows name a second file outside the gate folders:** T25 `output/validation/sun2023_replication_expanded/ranking_comparison.csv`; T26 `output/validation/pansci_replication/ranking_comparison.csv`. Those files were added by the first commit of the clone (`7ff03f8`, 2026-06-17); the history before that date is not in the clone.

**(c) The blocks of `analysis/redteam/revision/PLAN.md`.** The file has 970 lines in 17 blocks, one for each of the 17 commits that change it; each of those commits changes that file alone and appends to it. The rule for the other side, as the column `decided_by` has it: "the brief is the one that the message of the commit names; a result file is a file added by a commit of the same brief whose name ends in .json, .csv, .npz, .npy, .xlsx, .tif, .pdf, .png, .docx or .txt, or begins with RESULTS, LOOKUPS or TO_CONFIRM". Since the first block the branch has 104 commits: these 17, whose messages begin "Revision plan: brief", and 87 whose messages begin "Revision RV" or "Revision brief".

| Block | Lines | Added by | First result file of the same brief | Commits of the brief with result files before the block | Plan first |
| --- | --- | --- | --- | ---: | --- |
| brief 3 | 1 to 127 | `677dbb4`, 19 Nov 14:09 | `612efe1`, 19 Nov 14:21, `RESULTS_brief3.md` | 0 | yes |
| brief 4 | 128 to 195 | `11b1ca7`, 19 Nov 17:17 | `78b41a9`, 19 Nov 18:45, `RESULTS_brief4.md` | 0 | yes |
| brief 4, amendment 1 | 196 to 213 | `4e783e3`, 19 Nov 18:37 | `78b41a9`, 19 Nov 18:45, `RESULTS_brief4.md` | 0 | yes |
| brief 5 | 214 to 311 | `46ffb3d`, 20 Nov 05:49 | `f07b7fd`, 20 Nov 06:15, `RESULTS_brief5.md` | 0 | yes |
| brief 6 | 312 to 391 | `93820d5`, 20 Nov 11:28 | `53c4804`, 20 Nov 11:43, `RESULTS_brief6.md` | 0 | yes |
| brief 6, amendment 1 | 392 to 405 | `8543951`, 20 Nov 12:46 | `53c4804`, 20 Nov 11:43, `RESULTS_brief6.md` | 3 | no |
| brief 7 | 406 to 471 | `06585c4`, 20 Nov 21:42 | `f526059`, 20 Nov 22:01, `RESULTS_brief7.md` | 0 | yes |
| brief 7, amendment 1 and 2 | 472 to 493 | `f937032`, 20 Nov 23:58 | `f526059`, 20 Nov 22:01, `RESULTS_brief7.md` | 4 | no |
| brief 8 | 494 to 575 | `06853f5`, 21 Nov 10:09 | `a1e91d7`, 21 Nov 11:01, `s13_inventory_draft.csv` | 0 | yes |
| brief 8, amendment 1 and 2 | 576 to 642 | `ef58ca8`, 21 Nov 12:21 | `a1e91d7`, 21 Nov 11:01, `s13_inventory_draft.csv` | 3 | no |
| brief 8, amendment 3 | 643 to 721 | `0820a45`, 21 Nov 13:54 | `a1e91d7`, 21 Nov 11:01, `s13_inventory_draft.csv` | 6 | no |
| brief 8, amendment 4 | 722 to 790 | `cac0576`, 21 Nov 16:23 | `a1e91d7`, 21 Nov 11:01, `s13_inventory_draft.csv` | 10 | no |
| brief 9 | 791 to 834 | `0cac763`, 22 Nov 07:55 | `39b446b`, 22 Nov 08:15, `LOOKUPS_brief9.md` | 0 | yes |
| brief 9, amendment 1 | 835 to 878 | `f465b79`, 22 Nov 09:34 | `39b446b`, 22 Nov 08:15, `LOOKUPS_brief9.md` | 5 | no |
| brief 10A | 879 to 910 | `add239a`, 22 Nov 13:14 | `2b6275f`, 22 Nov 14:00, `apply_main_text.entries.json` | 0 | yes |
| brief 10A, amendment 1 | 911 to 944 | `e6b7f9b`, 22 Nov 17:14 | `2b6275f`, 22 Nov 14:00, `apply_main_text.entries.json` | 7 | no |
| brief 10A, amendment 2 | 945 to 970 | `5475b18`, 22 Nov 20:22 | `2b6275f`, 22 Nov 14:00, `apply_main_text.entries.json` | 12 | no |

- **The plan came first in 9 of 17 blocks.** The 8 exceptions, by name: brief 6, amendment 1; brief 7, amendment 1 and 2; brief 8, amendment 1 and 2; brief 8, amendment 3; brief 8, amendment 4; brief 9, amendment 1; brief 10A, amendment 1; brief 10A, amendment 2. Every one is an amendment, appended after the first results of its brief had been committed.
- **One amendment is first by the order of the commits and says of itself that it followed the numbers.** `brief 4, amendment 1` was committed by `4e783e3` (19 Nov 18:37), before the commit that first added a result file of its brief and of RV5 (`78b41a9`, 19 Nov 18:45). Its first paragraph says that it was written "after the RV5 numbers were seen and before RV6 or RV7 ran" (it begins at line 197 of the plan).
- **Every block is dated, and every amendment says after what it was written.** Each of the 17 blocks opens with a paragraph that begins with its date. 9 of the 9 amendment blocks have in that paragraph the words "Written by the adviser after" and then name what had been seen. The dated paragraphs, each cut at 260 characters (`PLAN.md` is `analysis/redteam/revision/PLAN.md`):

    - brief 3: `PLAN.md:1` "2026-11-19. Reading rules written by the adviser before any script below existed."
    - brief 4: `PLAN.md:129` "2026-11-19. Brief 4. Reading rules written by the adviser before any script below existed."
    - brief 4, amendment 1: `PLAN.md:197-198` "2026-11-19. Brief 4, amendment 1 to RV5. Written by the adviser after the RV5 numbers were seen and before RV6 or RV7 ran."
    - brief 5: `PLAN.md:215` "2026-11-20. Brief 5. Reading rules written by the adviser before any script below existed."
    - brief 6: `PLAN.md:313` "2026-11-20. Brief 6. Reading rules written by the adviser before any script below existed."
    - brief 6, amendment 1: `PLAN.md:393-394` "2026-11-20. Brief 6, amendment 1 to RV16. Written by the adviser after both sets of RV16 numbers were seen."
    - brief 7: `PLAN.md:407` "2026-11-20. Brief 7. Reading rules written by the adviser before any script below existed."
    - brief 7, amendment 1 and 2: `PLAN.md:473-486` "2026-11-20. Brief 7, amendment 1 (RV19). Written by the adviser after the RV19 results were seen. Condition 1 of the RV19 gate assumed double precision. scripts/15 computes in single precision, where two computations of the same arrangement agree to about 1e-…"
    - brief 7, amendment 1 and 2: `PLAN.md:488-493` "2026-11-20. Brief 7, amendment 2 (RV18). Written by the adviser after both adjusted values were seen. The method line governs: V3's covariate table as it is (reading A), because the gate's three values and the manuscript's three other pairs are computed with…"
    - brief 8: `PLAN.md:495` "2026-11-21. Brief 8. Membership and reading rules written by the adviser before the table below existed."
    - brief 8, amendment 1 and 2: `PLAN.md:577` "2026-11-21. Brief 8, amendments 1 and 2. Written by the adviser after the draft table of brief 8 had been seen."
    - brief 8, amendment 3: `PLAN.md:644` "2026-11-21. Brief 8, amendment 3. Written by the adviser after the ruled table and item 8 of RESULTS_brief8_ruling.md had been seen."
    - brief 8, amendment 4: `PLAN.md:723` "2026-11-21. Brief 8, amendment 4. Written by the adviser after the census, the final table and the six borderline items of RESULTS_brief8_census.md had been seen."
    - brief 9: `PLAN.md:792` "2026-11-22. Brief 9. Written by the adviser after RESULTS_brief8_closing.md, its notes and its lookup, the closed table and the list of stale values had been read in full, and before any lookup or figure below existed."
    - brief 9, amendment 1: `PLAN.md:836` "2026-11-22. Brief 9, amendment 1. Written by the adviser after RESULTS_brief9.md, LOOKUPS_brief9.md and the notes had been read in full and every revised figure had been looked at."
    - brief 10A: `PLAN.md:880` "2026-11-22. Brief 10A. Written by the adviser after RESULTS_brief9_pass2.md, its notes and s13_inventory_closed_v2.csv had been read in full, and before any file of the review copy existed."
    - brief 10A, amendment 1: `PLAN.md:912` "2026-11-22. Brief 10A, amendment 1. Written by the adviser after RESULTS_brief10a.md, TO_CONFIRM_brief10a.md and IMPLEMENTATION_NOTES_brief10a.md had been read in full, the three revised text files compared with his own assembled copy and every row of tables/…"
    - brief 10A, amendment 2: `PLAN.md:946` "2026-11-22. Brief 10A, amendment 2. Written by the adviser after RESULTS_brief10a_pass2.md, TO_CONFIRM_brief10a_pass2.md and IMPLEMENTATION_NOTES_brief10a_pass2.md had been read, the three rebuilt text files compared with his own assembled copy, and the five…"

**(d) The tests of that plan, by their code (added).** The plan sets out 25 tests under the codes RV1 to RV25: 19 by a heading that begins with the code, 1 by a heading that names it and 5 by a paragraph that begins with it. For each, the block that holds that line was set beside the first commit that added a script, and the first that added another file, whose name begins with `rv<n>_`.

| Block that sets the test out | Added by | Test: commit that first added its script and its result file, and date | Plan first |
| --- | --- | --- | --- |
| brief 3 | `677dbb4`, 19 Nov 14:09 | RV1 `612efe1` 19 Nov 14:21; RV2 `01d5918` 19 Nov 14:27; RV3 `c3774d8` 19 Nov 14:28; RV4 `0345957` 19 Nov 14:33 | yes |
| brief 4 | `11b1ca7`, 19 Nov 17:17 | RV5 `78b41a9` 19 Nov 18:45; RV6 `c535d63` 19 Nov 19:19; RV7 `f6e5399` 19 Nov 19:21 | yes |
| brief 5 | `46ffb3d`, 20 Nov 05:49 | RV8 `f07b7fd` 20 Nov 06:15; RV9 `6dd9042` 20 Nov 07:49; RV10 `649b1b2` 20 Nov 07:49; RV11 `a93498f` 20 Nov 07:49; RV12 `4da96b6` 20 Nov 07:49; RV13 `2e3c286` 20 Nov 07:49 | yes |
| brief 6 | `93820d5`, 20 Nov 11:28 | RV14 `53c4804` 20 Nov 11:43; RV15 `5bc4a54` 20 Nov 12:17; RV16 `a83f38c` 20 Nov 11:53 | yes |
| brief 7 | `06585c4`, 20 Nov 21:42 | RV17 `4c57e15` 20 Nov 22:16; RV18 `6ff2bcc` 20 Nov 22:06; RV19 `f526059` 20 Nov 22:01 | yes |
| brief 8, amendment 1 and 2 | `ef58ca8`, 21 Nov 12:21 | RV20 `fa941a5` 21 Nov 12:36 | yes |
| brief 8, amendment 3 | `0820a45`, 21 Nov 13:54 | RV21 `a31557d` 21 Nov 13:57 | yes |
| brief 8, amendment 4 | `cac0576`, 21 Nov 16:23 | RV22 `344bd88` 21 Nov 16:39; RV23 `d720815` 21 Nov 16:39 | yes |
| brief 9, amendment 1 | `f465b79`, 22 Nov 09:34 | RV24 `2582065` 22 Nov 09:41; RV25 `4b2188b` 22 Nov 09:43 | yes |

- **In 25 of 25 tests the block that sets the test out is an ancestor of the commit that first added its script and its result file;** in all 25 the script and the result came in one commit. 6 of the tests are set out by an amendment (RV20, RV21, RV22, RV23, RV24 and RV25), and for these too the amendment precedes script and result.
- **Read together with (c):** every test has its block before its script and result. Of the 9 amendment blocks, 4 set out a test under a code of its own, which ran after them (brief 8, amendment 1 and 2: RV20; brief 8, amendment 3: RV21; brief 8, amendment 4: RV22 and RV23; brief 9, amendment 1: RV24 and RV25). The other 5 set out no test of their own (brief 4, amendment 1; brief 6, amendment 1; brief 7, amendment 1 and 2; brief 10A, amendment 1; brief 10A, amendment 2); what each of them rules is in its text, whose opening is quoted in (c).

**Not settled in L1.** (1) Whether "a commit of its own" is meant of the three gates of 18 September as well (item 10 of the brief 11 lookup): none of the seven commits is the plan alone, the plans of gates 2 and 3 themselves ask that the plan be committed with the feasibility report, and for the 12 rows of Test 1b the script is in the commit of the plan. For the plan of the revision the words hold as written: 17 commits that change the plan and nothing else. *What would settle it:* the adviser's reading of which analyses the sentence covers. (2) Whether the checks of Step 0, whose counts and verdicts the 3 prepared files hold, are tests that the plan specifies; the plans call Step 0 a feasibility check that is reported before any test runs. *What would settle it:* a ruling on the word. (3) Whether "precedes" is to be read of the rules as amended: 8 of the 9 amendment blocks follow results of their brief by the order of the commits, and 9 say in their first paragraph that they were written after numbers, results or tables had been seen. What the sentence says of amendments, that they are appended and dated, holds for all 9. *What would settle it:* the adviser.

### L2. Nine rows of S13 Table without a source file

For each of the nine rows a tracked file holds the printed value. The files were looked for by the three ways of the brief: the checks of `reproduce/validate.py`, the sentence of the text or the panel that reports the value, and `reproduce/figure_script_map.md` with `CROSSWALK.md`. Every field of a candidate file was then set beside the printed number, and the table lists each field that rounds to it.

| Row | What the row is | Value printed | Tracked file | Field | Value found | Conditions stored beside it | `reproduce/validate.py` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T03 | Bootstrap stability (100 iter, 50% subsample) | 0.004 | `output/phase3/bootstrap/bootstrap_summary.json` | `distances.cv` | 0.003966463464261856 |  | no check reads the file |
|  |  |  | `output/phase3/bootstrap/bootstrap_summary.json` | `gate_criterion.cv` | 0.003966463464261856 |  | no check reads the file |
| T04 | LOOCV predictive stability (35 folds) | 0.4201 | `output/phase3/loocv/loocv_summary.json` | `per_type_summary.mean_ratio` | 0.42009306522869616 |  | no check reads the file |
|  |  |  | `output/validation/v2_loocv/v2_loocv_results.json` | `mean_ratio` | 0.42009306522869616 |  | no check reads the file |
| T09 | Donor-split within-species Procrustes (median of 100 splits) | 0.375 | `analysis/donor_split/donor_split_shared_pca_results.json` | `within_species.median_obs_null_ratio` | 0.37512203195461846 |  | no check reads this field; checks 152 to 156 read the file |
|  |  |  | `analysis/donor_split/donor_split_comparison.json` | `shared_pca.ws_median` | 0.37512203195461846 |  | no check reads the file |
|  |  |  | `analysis/sensitivity_analyses/effect_size.json` | `donor_split_canonical.within_species_median` | 0.3751 |  | no check reads the file |
| T10 | Donor-split cross-species matched Procrustes (median of 100 splits) | 0.527 | `analysis/donor_split/donor_split_shared_pca_results.json` | `cross_species_matched.median_obs_null_ratio` | 0.5273208201812027 |  | no check reads this field; checks 152 to 156 read the file |
|  |  |  | `analysis/donor_split/donor_split_comparison.json` | `shared_pca.cs_median` | 0.5273208201812027 |  | no check reads the file |
|  |  |  | `analysis/sensitivity_analyses/effect_size.json` | `donor_split_canonical.cross_species_median` | 0.5273 |  | no check reads the file |
| T18 | Within-species 24 tissue-pair controls | 0.466 | `analysis/within_species_matched/matched_control_results.json` | `all_pairs_stats.mean_obs_null` | 0.4657442934902251 |  | no check reads the file |
| T62 | 10x-only vs full ranking correlation | 0.754 | `output/phase2/sensitivity/smartseq2/sensitivity_results.json` | `rigidity_comparison.spearman_rho_ranks` | 0.7535014005602241 |  | no check reads this field; check 7 reads the file |
|  |  |  | `output/phase2/sensitivity/smartseq2/sensitivity_results.json` | `rigidity_comparison.spearman_rho_magnitudes` | 0.7535014005602241 |  | no check reads this field; check 7 reads the file |
| T63 | FPR calibration (α = 0.05) | 4.8% | `analysis/simulation_study/simulation_results.json` | `null_calibration.rejection_rate_05` | 0.048 |  | no check reads this field; checks 58 to 60 read the file |
| T64 | Ranking recovery ceiling (calibrated signal) | 0.45 | `analysis/simulation_study/sweep_spread_results.json` | `sweep.3.recovery.1.median_rho` | 0.4494397759103642 | `label` deposited sigma=1.0 (~65x), `calibrated_signal` 3.68342, `n_cells` 200 | check 61 pins this field ("Simulation sweep: median recovery rho at the calibrated signal, 200 cells": 0.4494, tolerance 0.001) |
|  |  |  | `analysis/simulation_study/sweep_spread_results.json` | `sweep.3.recovery.1.mean_rho` | 0.4466414565826331 | `label` deposited sigma=1.0 (~65x), `calibrated_signal` 3.68342, `n_cells` 200 | no check reads this field; checks 61 to 63 and 110 and 111 read the file |
|  |  |  | `analysis/simulation_study/simulation_results.json` | `ranking_recovery.16.median_rho` | 0.446218487394958 | `signal_strength` 3, `n_cells_per_type` 50 | no check reads this field; checks 58 to 60 read the file |
| T65 | Test-retest stability | 0.994 | `analysis/simulation_study/simulation_results.json` | `stability.3.mean_rho` | 0.9937675070028011 | `signal_strength` 3.683, `n_cells_per_type` 200 | no check reads this field; checks 58 to 60 read the file |
|  |  |  | `analysis/simulation_study/simulation_results.json` | `stability.1.ci_upper` | 0.993984593837535 | `signal_strength` 3.683, `n_cells_per_type` 50 | no check reads this field; checks 58 to 60 read the file |

The other two columns of those rows, where they print something that a file holds:

| Row | Column | Printed | Tracked file | Field or count | Found | `reproduce/validate.py` |
| --- | --- | --- | --- | --- | --- | --- |
| T03 | Raw p | 100 of 100 pass | `output/phase3/bootstrap/bootstrap_summary.json` | n_bootstrap | 100 |  |
| T03 | Raw p | 100 of 100 pass | `output/phase3/bootstrap/bootstrap_summary.json` | p_values.fraction_significant_001 | 1.0 |  |
| T03 | Raw p | 100 of 100 pass | `output/phase3/bootstrap/bootstrap_results.csv` | column p_value, rows with p_value < 0.01 | 100 of 100 rows |  |
| T04 | Raw p | 35 of 35 pass | `output/phase3/loocv/loocv_summary.json` | n_better_than_chance | 35 |  |
| T04 | Raw p | 35 of 35 pass | `output/phase3/loocv/loocv_summary.json` | n_cell_types | 35 |  |
| T04 | Raw p | 35 of 35 pass | `output/validation/v2_loocv/v2_loocv_results.json` | n_correct | 35 |  |
| T04 | Raw p | 35 of 35 pass | `output/validation/v2_loocv/v2_loocv_results.json` | n_total | 35 |  |
| T04 | Raw p | 35 of 35 pass | `output/phase3/loocv/loocv_results.csv` | column ratio, rows with ratio < 1.0 | 35 of 35 rows |  |
| T09 | Raw p | 100 of 100 pass | `analysis/donor_split/donor_split_shared_pca_results.json` | n_splits | 100 | check 156 pins this field |
| T09 | Raw p | 100 of 100 pass | `analysis/donor_split/donor_split_shared_pca_results.json` | within_species.pct_significant_p001 | 1.0 |  |
| T09 | Raw p | 100 of 100 pass | `analysis/donor_split/donor_split_shared_pca_distributions.csv` | column ws_p_value, rows with ws_p_value < 0.01 | 100 of 100 rows |  |
| T09 | n | 27–32 types per split | `analysis/donor_split/donor_split_shared_pca_distributions.csv` | column n_types, least and greatest | 27 to 32 over 100 rows |  |
| T09 | n | 27–32 types per split | `analysis/donor_split/donor_split_shared_pca_results.json` | within_species.median_n_types | 31.0 |  |
| T10 | Raw p | 100 of 100 pass | `analysis/donor_split/donor_split_shared_pca_results.json` | n_splits | 100 | check 156 pins this field |
| T10 | Raw p | 100 of 100 pass | `analysis/donor_split/donor_split_shared_pca_results.json` | cross_species_matched.pct_significant_p001 | 1.0 |  |
| T10 | Raw p | 100 of 100 pass | `analysis/donor_split/donor_split_shared_pca_distributions.csv` | column cs_p_value, rows with cs_p_value < 0.01 | 100 of 100 rows |  |
| T10 | n | 27–32 types per split | `analysis/donor_split/donor_split_shared_pca_distributions.csv` | column n_types, least and greatest | 27 to 32 over 100 rows |  |
| T18 | n | 24 pairs | `analysis/within_species_matched/matched_control_results.json` | all_pairs_stats.n | 24 |  |
| T18 | Raw p | 20 of 24 pass | `analysis/expanded_negative_controls/negative_control_summary.md` | line 21 | - **Significant (p<0.01):** 20/24 (83.3%) |  |
| T18 | Raw p | 20 of 24 pass | `analysis/expanded_negative_controls/within_species_pairs.csv` | column p_value, rows with p_value < 0.01 | 20 of 24 rows |  |
| T18 | Raw p | 20 of 24 pass | `analysis/expanded_negative_controls/within_species_pairs.csv` | column significant_001, rows with significant_001 == True | 20 of 24 rows |  |

Where the texts and the two maps lead for each row:

| Row | Shown in (S13 Table) | Lines of the revised texts that print the value | Lines of the figure map that name the file or its folder | Lines of `CROSSWALK.md` that name the file |
| --- | --- | --- | --- | --- |
| T03 | S1 Text | `revision/text/S1_Text.txt` 86; `revision/text/manuscript_combined.txt` 176 | none | 89, 252, 639 |
| T04 | S1 Text | `revision/text/S1_Text.txt` 90; `revision/text/manuscript_combined.txt` 176 | none | 89, 257, 635 |
| T09 | S1 Text | `revision/text/S1_Text.txt` 68 | 119, 137 to 139, 276, 296 | 286 and 733 |
| T10 | S1 Text | `revision/text/S1_Text.txt` 68 | 119, 137 to 139, 276, 296 | 286 and 733 |
| T18 | S2 Fig E | `revision/text/manuscript_combined.txt` 340 | 116 and 283 | 149 and 283 |
| T62 | S2 Fig C | `revision/text/manuscript_combined.txt` 340 | 154 | 147 and 148, 221, 388, 595, 598 |
| T63 | S1 Fig F | `revision/text/manuscript_combined.txt` 194 and 337 | 75, 115, 132, 151, 179 | 92, 133, 146, 166, 530, 534, 565 |
| T64 | S1 Fig D | `revision/text/manuscript_combined.txt` 22, 98, 114, 140, 194, 337 | 75, 115, 132, 151, 179 | 92, 133, 146, 166, 530, 533 and 534, 565 |
| T65 | S1 Fig E | `revision/text/manuscript_combined.txt` 114, 194, 337 | 75, 115, 132, 151, 179 | 92, 133, 146, 166, 530, 534, 565 |

- **All nine values are held by a tracked file.** T18 and T63 have one such field. For T03, T04, T09, T10 and T62 more than one field holds the number, in one file or in several, and it is one number in all of them (for T09 and T10 one of the files stores it to four decimals).
- **For T64 and T65, fields that hold different numbers round to the printed value.** T64: the check of `validate.py` pins one of the three, `sweep.3.recovery.1.median_rho` of `analysis/simulation_study/sweep_spread_results.json`, the entry of the calibrated signal at 200 cells; the text prints the value for that condition (`revision/text/manuscript_combined.txt:194` "reached ρ ≈ 0.45 at the calibrated signal"). T65: the legend of the panel gives the condition (`revision/text/manuscript_combined.txt:337` "Within-atlas test-retest ρ = 0.994 at 200 cells/type."); the entry of 200 cells per type is `stability.3`, whose `mean_rho` is the first of the two fields, and the second, `stability.1.ci_upper`, is the upper bound of the entry of 50 cells per type.
- **A check of `validate.py` pins the value itself for T64 only.** For T09 and T10 a check pins the number of splits (the 100 of "100 of 100"), not the median. For T03, T04 and T18 no check reads the file.

**Not settled in L2:** nothing as to where the values are held. What a cell under "Source file" would name is a choice where more than one file holds a candidate (T04, T09, T10 and T64), and it is listed in the last section; item 12 of the brief 11 lookup asked what the nine rows should cite, if anything.

### L3. The matching criteria that the caption of S5 Table points to

The caption (line 364 of the revised manuscript): `revision/text/manuscript_combined.txt:364` "Cell Ontology IDs were retrieved from CELLxGENE Census metadata; cross-species correspondence was established by exact-label matching on canonical CL display strings (no manual marker re-annotation during selection). Marker gene expression and published literature were used as supporting validation rather than as primary matching criteria; detailed matching criteria are documented in the code repository."

The tracked files in which criteria of the matching are written down, with what each states:

1. **`scripts/08_cell_type_inventory.py`, the script that makes the match.** It asks the Census for the cell types of both atlases and keeps those present in both under the same label, with a first gate of cells: `scripts/08_cell_type_inventory.py:4-5` "Queries CZ CELLxGENE Census for ALL cell types present in both Tabula Sapiens (human) and Tabula Muris Senis (mouse) with ≥200 cells per species."; line 14: `Filters: is_primary_data=True, disease="normal" (same as Phase 1 download).`; line 33: `MIN_CELLS = 200  # Minimum cells per species to include`; line 114: `shared_types = human_types & mouse_types`; line 186: `passing_500 = df[df["min_count"] >= 500]`.
2. **`scripts/08_scaled_procrustes.py`, the script of the 35-type analysis.** It takes from the inventory the types with at least 500 cells in both species: line 103: `MIN_CELLS_SCALED = 500  # ≥500 cells in both species`; line 109: `INVENTORY_PATH = Path("./output/phase2/cell_type_inventory_passing.csv")`; line 131: `passing = df[df["min_count"] >= min_cells]`.
3. **`output/phase2/cell_type_inventory.csv` and `output/phase2/cell_type_inventory_passing.csv`, the tables that the first script writes.** 66 shared types, 45 of them with at least 200 cells in both species (the second file), 35 with at least 500. Those 35 are the 35 rows of S5 Table, name for name; the 10 types between 200 and 500 are not in S5 Table (vein endothelial cell, thymocyte, microglial cell, regular atrial cardiac myocyte, erythrocyte, basophil, pulmonary alveolar type 2 cell, Schwann cell, bronchial smooth muscle cell, leukocyte).
4. **Methods of the manuscript** (line 166 of the revised text, line 144 of the canonical one): `revision/text/manuscript_combined.txt:166` "Cross-species correspondence was defined operationally by shared Cell Ontology[27] label: a type was included when it appeared under an identical canonical Cell Ontology display string in both atlases and reached at least 500 cells per species. No marker re-annotation was applied."
5. **`docs/supplementary_table_S5_caption.txt`, an earlier caption of the table, tracked.** It names a file for the criteria: `docs/supplementary_table_S5_caption.txt:3` "Matching was performed by cross-referencing Cell Ontology identifiers, marker gene expression profiles, and published literature; detailed matching criteria are documented in the code repository (src/data_loader.py).". No file of the path `src/data_loader.py` is tracked. The one tracked file of that name is `src/cellwarp/data_loader.py`, the loader of the first phase. Its header speaks of five cell types (`src/cellwarp/data_loader.py:13-15` "For each atlas we extract five homologous cell types (hepatocytes, CD8+ T cells, endothelial cells, cardiomyocytes, pancreatic beta cells) chosen for tissue diversity and well-characterized biology."). Its map `CELL_TYPE_MAP` (lines 47 to 54) has 6 entries, from a name of the project to candidate labels of the Census (`src/cellwarp/data_loader.py:44-46` "# Cell type mapping: our project name → candidate CZ CELLxGENE Cell Ontology terms. # Some cell types may use different names across Census versions, so we list # alternatives and discover which one exists at runtime."), with the gate of cells (line 66: `MIN_CELLS_PER_TYPE = 500   # Phase 1 gate criterion`) and a function that checks which labels exist (`src/cellwarp/data_loader.py:252-254` "Verify which cell type names exist in the Census for a given organism and dataset. Biology: Cell Ontology terms can vary between Census versions."). 6 of the 35 labels of S5 Table stand in it as a label (CD8-positive, alpha-beta T cell; endothelial cell; hepatocyte; B cell; macrophage; CD4-positive, alpha-beta T cell); it does not hold the matching of the 35.
6. **The column `matching_basis` of the table itself** (`docs/supplementary_materials/table_S5.csv`, the same bytes as `revision/tables/S5_Table.csv`): 25 rows give markers in parentheses and 10 read "Cell Ontology + marker gene expression", one of them with a note on an annotation split. No script writes the table (`reproduce/README.md:402-403` "'table_S3.csv', 'table_S4.csv' and 'table_S5.csv' have no generator at all -- 'run_all.sh' never writes them, so those three remain as deposited."), and a script that edited it left the markers as they were (`scripts/46_synthesis_pass_supplementary_table_edits.py:41-42` "- Marker completeness NOT addressed here (requires canonical marker list; 10 rows remain "Cell Ontology + marker gene expression")").
7. **The maps of the repository name the script of item 1 as the matching.** `CROSSWALK.md:88` "| Data and cell-type matching | 'scripts/02_qc_and_normalize.py' (Census fetch, QC, CP10K normalization, centroids); 'scripts/08_cell_type_inventory.py' (35-type Cell-Ontology matching, S5 Table); Ensembl BioMart q…"; `CROSSWALK.md:169` "| S5 Table (35-type matching) | 'scripts/08_cell_type_inventory.py'; canonical via '46_synthesis…' ('edit_table_s5') | 'scripts/02_qc_and_normalize.py' | 'output/phase2/cell_type_inventory.csv' → 'docs/supplementar…"; `reproduce/figure_script_map.md:135` "| S5 Table | 35-type cell-type matching | 'scripts/08_cell_type_inventory.py' -> 'output/phase2/cell_type_inventory*.csv' | 'scripts/46_synthesis_pass_supplementary_table_edits.py' ('edit_table_s5') -> 'table_S5.cs…"; `SCOPE.md:125` "| '08_cell_type_inventory.py' | 35-type matching inventory (Table S5) |".

**What no tracked file states.** The criteria that are written down are those of the selection: the same label in both atlases, primary data of normal tissue, and at least 500 cells in each species. For the markers of the column `matching_basis`, which the caption calls supporting validation, no tracked file was found that says how they were chosen or checked. The name of the column stands in 6 lines of 4 files (`analysis/sensitivity_analyses/ortholog_retention.py` 5, 22, 32; `docs/submission/figures_for_review/Table_S5.csv` 1; `docs/supplementary_materials/table_S5.csv` 1; `docs/supplementary_table_S5_caption.txt` 5): the header of the two copies of the table, the earlier caption, which describes the column, and one script, `analysis/sensitivity_analyses/ortholog_retention.py`, which reads the markers out of it. The search read 698 tracked text files outside `analysis/redteam/` and the review copy for five things: the column name, the inventory files (25 lines in 16 files), a threshold of cells (266 in 60), the words of the caption (3 in 2) and markers of the table (12 in 5).

**Not settled in L3.** Which document the caption means by "detailed matching criteria are documented in the code repository" (item 3 of the brief 11 lookup): the two scripts and the inventory state the selection, the earlier caption names a path that is not tracked, and nothing states criteria for the markers. The two gates of cells are written in different places: 200 in the inventory script, which writes the table of 45, and 500 in the script of the analysis, in Methods and in the earlier caption (`docs/supplementary_table_S5_caption.txt:3` "All 35 types passed the pre-specified inclusion criterion of >= 500 cells per type per species."). *What would settle it:* the author.

## Items not settled

12 items, gathered from the parts. Each part says more under its own "Not settled" paragraph. Nothing is open in Parts A, B, D, H and J, nor in L2 as to where the nine values are held.

1. **Part C.** 176 of the 232 checks of `validate.py` have no class by the three rules of the brief: 157 that no rule decides, 5 where rule 3 finds the number and the label names another quantity (checks 60, 74, 126, 209, 211), check 39, where rule 1 names a row that does not print the number the check reads, and 13 of the 26 checks carried from section C3 of the brief 11 lookup, for which that section gives no place in the revised paper. *What would settle it:* a ruling on a fourth rule (for example the same file and the same number, which would name a row for 19 of them), a source file and field for the rows of the inventory that have none, or a reading of each check by hand, which the brief rules out.
2. **Part E, F.** What the guards of the canonical DOCX builder beyond the first would say of the revised text. In run 1 it stopped at the first, the pin. *What would settle it:* a run of the canonical builder in scratch with the pin of the revised text, which is not one of the runs the brief defines.
3. **Part F.** Gate 3 with the PNG files of the figures in place. The brief did not have them copied; by the bytes, 1 more pair would differ, which would make 9 of 30. *What would settle it:* a fifth run with the PNG files copied.
4. **Part F, G.** What `docs/submission/plosone/figures/build_submission_tiffs.py` does with the review figures. Its table and its guards were read; it was not run, because rule 4 of the brief does not list it among the programs allowed in scratch. *What would settle it:* a run in scratch.
5. **Part G.** Whether a figure build reads a file whose name it puts together at run time. The static reading finds only the names that the scripts spell (item 7 of the brief 11 lookup). *What would settle it:* a run of the figure builds, which this lookup may not make.
6. **Part G, K.** Which files the manuscript means by "per-donor aggregate files": the four that the Fig 5 build reads (54,770,068 B) or these and the 10 further aggregate files of the same folder (239,096,730 B), all of them in the other clone (item 1 of the brief 11 lookup). *What would settle it:* the author.
7. **Part K.** Whether a record must hold `data/redteam_gate3/step0/tf/DatabaseExtract_v_1.01.csv` (2,107,299 B), which is not tracked (item 2 of the brief 11 lookup). *What would settle it:* the terms of the source of the file.
8. **Part I.** The journal's rule for the names of supporting-information files, and with it whether the names of the review copy are the names to upload. No tracked document records such a rule. *What would settle it:* the journal's guidelines, which this lookup may not fetch, or a word of the author.
9. **Part L1.** Whether the words "a commit of its own" (line 218 of the revised manuscript) are meant of the three gates of 18 September as well. None of the seven commits is a plan alone, and for 12 of the 29 pairs the script is in the commit of the plan (item 10 of the brief 11 lookup). For the plan of the revision the words hold as written. *What would settle it:* the adviser's reading of which analyses the sentence covers.
10. **Part L1.** Whether the checks of Step 0 of gates 2 and 3, whose counts and verdicts stand in prepared files of the seven commits, are tests that the plan specifies. The plans call Step 0 a feasibility check that is reported before any test runs. *What would settle it:* a ruling on the word.
11. **Part L1.** Whether "precedes" is to be read of the rules as amended. 8 of the 9 amendment blocks of the revision plan follow result files of their brief by the order of the commits, and all 9 say in their first paragraph after what they were written. *What would settle it:* the adviser.
12. **Part L3.** Which document the caption of S5 Table means by "detailed matching criteria are documented in the code repository" (line 364 of the revised manuscript; item 3 of the brief 11 lookup). Two scripts and the inventory state the selection, an earlier caption names a path that is not tracked, and nothing states criteria for the markers. *What would settle it:* the author.

Two matters are with the author and not with the files: whether Section 3 of the declarations changes (Part H), and what the nine empty cells under "Source file" of S13 Table should name, if anything (Part L2; item 12 of the brief 11 lookup). They are listed with the choices below.

## Choices that brief 10B will have to make

Listed and not chosen. Each item names a place where the repository allows more than one way, with what each way would touch as far as this lookup counted it. The order follows the parts.

1. **Whether a canonical file keeps its name (Parts A, B, I).** The review copy names its files by display item (`S1_Table.xlsx`, `Fig1.pdf`, `S1_Fig.pdf`); 31 of the 39 files of the map that have a canonical file carry another name than it, and the canonical name of 1 table carries another number than its display item (`table_S9_genestd_standardization.csv` is S8 Table). The August upload used the canonical names: 26 of 26 uploaded items that have a tracked canonical file bear its name.
    - *The canonical names stay*, and the review files are written over them, as the dry run did. The 362 lines in which a tracked file names a canonical file go on naming a file that exists. The names then differ from those of the review copy for 20 of the 27 August items that have a successor.
    - *The names of the review copy are taken.* Then each of those 362 lines names a file that is no longer there. The files that hold them, by kind: gate 2, test 3, producer 15, builder 4, document 16, other script 8, configuration 1, data or result file 1. Among them are the manifest of gate 3 (19 of its 30 pairs have a file of Part A on the canonical side) and `PACKET_CANONICAL_MAP` of the tests.
2. **Where the new files go (Part A).** 9 files of the map have no canonical file: `S15_Table.csv`, `S16_Table.csv`, `S17_Table.csv`, `S18_Table.csv`, `S1_Fig.png`, `S2_Fig.png`, `S3_Fig.png`, `S5_Fig.png` and `ABSTRACT.txt`. No canonical name or folder exists for them; in run 2 of the dry run the four tables were put into `docs/supplementary_materials/` under their review names, and no failing row of that run names one of them. What a place for them would touch: `docs/supplementary_materials/MANIFEST.md`, which names the files of that folder (6 of its lines name a canonical file of Part A), and the manifest of gate 3 and the map of the tests, if the new files are to be covered.
3. **The three pins of `reproduce/MANUSCRIPT_MD5` (Parts E, F).** Gate 4 and the first guard of the canonical builder read that file; the copy of the builder compares the text with `source_md5` of the structure file and does not read it.
    - *The three lines take the md5 of the review texts.* Gate 4 then passes on the texts, and the canonical builder goes on to guards that this lookup did not run (item 2 of the list above).
    - *The md5 is held in the structure file, as the copy has it.* Two files then hold an md5 of the manuscript, and gate 4 reads only the first.
4. **Which builder builds the DOCX (Part E).**
    - *The copy takes the place of the canonical builder.* To settle: its paths (lines 131 to 137), the structure file (where it lies, and that a script of the review copy writes it), the md5 guard, and the output (name, folder, tracked or not). Section E2 names the lines. 6 tracked files name the canonical builder; none is a gate, a test or a file of CI.
    - *The canonical builder stays and is brought to the revised text.* It holds 11 counts and totals of the submitted text as constants, which the copy does not hold, and 33 guard conditions that the copy lacks; the copy changed 121 lines for Table 1 and 88 for the journal's style.
    - *Both stay as they are.* The canonical builder then refuses the revised text as long as the pin holds the md5 of the submitted one (run 1).
5. **The constants of the tests (Part D).** 11 functions hold a constant pinned to content. With the review copy in place 17 tests fail, in 5 functions: `test_packet_matches_canonical` (6), `test_table_1_lock_md5` (1), `test_manuscript_captions_parse` (1), `test_table_1_has_rows` (1), `test_figure_cell_names_a_real_display_item` (8). They pin the count of captions of supporting items, the count of rows of S13 Table, the md5 of that table (`TABLE_1_LOCK_MD5`), the md5 pairs of `PACKET_CANONICAL_MAP`, and the pattern `CAPTION_RE`, which does not find a caption of Table 1, the item that 8 rows of the revised S13 Table name.
    - *The constants take the values of the revised files.* This touches the 2 test files in which tests fail: `tests/test_submission_packet_consistency.py` and `tests/test_table1_callouts.py`.
    - *For `CAPTION_RE` there are three places:* the pattern of the test, the cells of those 8 rows of S13 Table, or the form of the caption in the manuscript, which is a change to the text.
    - Either way pytest collects 505 tests where it collected 195, so the number that the standing check of the briefs expects changes.
6. **The packet of gate 3 (Part F).** `scripts/build_submission_packet.py --verify` compares 30 canonical files with mirrors, and its docstring says that the packet "pins the superseded 7-figure layout" and "is retained deliberately, not maintained against the current display items" (quoted in full in Part F). With the review copy in place 8 pairs differ (9 with the PNG file that the brief did not have copied).
    - *The mirrors follow the canonical files.*
    - *The pairs whose canonical side is replaced leave the manifest,* and the map of the tests with them (6 of its pairs fail in run 3).
    - *The canonical files that the pairs name stay as they are,* and the revised files take other places, which is the second way of item 1.
7. **The checks of gate 1 (Part C, run 4).** 15 checks expect a value where the revised paper reports another.
    - *The 8 checks on the vendored basal-ganglia files* (checks 44, 46, 48, 52, 56, 163 to 165). Either the vendored files take the recomputed values and the checks take new expected values (the table gives both), or the vendored files stay and gate 1 goes on confirming the submitted values.
    - *The other 7* (checks 9, 106, 113, 115, 136, 140, 144). Either each is pointed at the result file that holds the revised value (the table names the file and the field), or it stays on the file of the submitted value, which promotion does not replace, and goes on passing.
    - *The 2 checks on quantities that are no longer reported* (checks 63 and 135) stay or go.
    - For the 176 checks without a class nothing can be listed until item 1 of the list above is settled.
8. **The TIFF files of the main figures (Parts A, G).** The review TIFF files are at 600 dpi with pages of their own; `build_submission_tiffs.py` fixes 300 dpi, a width between 789 and 2,250 px and a pixel size for each figure (its table at line 103), and finds each figure by its canonical stem (`Fig1_configuration_conserved` for `Fig1.tif`).
    - *The review TIFF files are taken as they are.* The table of the builder then describes none of the files beside it. No gate, test or file of CI names the builder (5 lines of 3 files name it: document 4, producer 1).
    - *The TIFF files are built again by that builder from the review figures.* Its pixel sizes fit none of the review pages; what it then does was not run (item 4 of the list above).
    - *The table of the builder takes the sizes of the review figures.*
9. **The other formats of the figures and their mirrors (Parts A, F).** The review copy holds a PDF, a PNG and a TIFF of each main figure and a PDF and a PNG of each supporting figure. The canonical side has a PNG for 6 of them (4 review PNG files are new), and mirrors of files of Part A in `docs/submission/figures_for_review/` and `figures/supplementary/`, which gate 3 compares.
    - *Every format is replaced,* or *only the files that the upload needs.* Each file that is replaced breaks the pair of gate 3 that names it until its mirror follows (item 6).
10. **Which scripts the maps name as producers (Parts A, B, G).** `reproduce/figure_script_map.md` and `MANIFEST.md` name 29 canonical producers for the canonical files, and 331 lines of tracked files name one of them. The review copy has 42 build or check scripts of its own under `revision/`; 13 of the figure scripts are copies of canonical scripts, with 4,585 lines removed and 2,444 added over all of them.
    - *The maps name the review scripts where they lie.*
    - *The review scripts move to the canonical places.* The copies then stand where the scripts they were copied from stand, and `revfig_common.py`, which the figure scripts import and which has no canonical counterpart, comes with them.
    - *The canonical producers are changed to give the revised files.*
11. **The ten documents (Part H).** 96 of their lines name a canonical file and 73 print a submitted value of the census, 27 of them a value that changed. Each document is either brought to the revised paper or left as a record of the submission; the table of section H3 gives the lines for each, and `promotion_documents.csv` every line.
12. **The two line citations of the declarations (Part H).** Lines 218 and 219 of `revision/fields/declarations_revised.txt` cite lines 136 and 134 of the manuscript; in the revised manuscript the passages stand at lines 156 and 154.
    - *The numbers are changed,* and change again whenever the text moves.
    - *The citations name the heading and no line.*
    - *They stay,* if the declarations are to cite the submitted file.
13. **The name of the DOCX and whether it is tracked (Parts E, I).** The canonical builder writes `CellWarp_PLOSONE_manuscript.docx` beside itself, in a folder whose DOCX files a rule of `.gitignore` keeps untracked; that is the name uploaded in August. The copy writes `CellWarp_PLOSONE_manuscript_revised.docx` into `revision/review/`, where the file is tracked. The choice is the name of the file for upload and whether the repository tracks it.
14. **The page style of the marked-up copy (Part J).** It stays as built (11 pt, no line spacing set, no line numbers, no page numbers), or it takes the page style of the revised DOCX. For the second, Part J gives the cost by item: a constant, a few lines, and the two functions of the builder copy, which are either imported (the import runs the module, which reads the structure file) or copied.
15. **The nine empty cells under "Source file" of S13 Table (Part L2).** T03, T04, T09, T10, T18, T62, T63, T64 and T65. They stay empty, or each names the tracked file that holds its value; for T04, T09, T10 and T64 more than one file holds a candidate, and section L2 lists them. A cell that changes means a new build of S13 Table.
16. **The caption of S5 Table (Part L3).** It stays, and "the code repository" then means the scripts and tables of section L3 without naming them; or it names a file; or a document of the criteria is written. The files that state the selection are listed in L3; the earlier caption names a path that is not tracked. A change to the caption is a change to the text of the manuscript, with its pin and its DOCX.
17. **The sentence on the order of plans and results (Part L1).** Line 218 of the revised manuscript stays as worded or is reworded for what the history shows of the three gates and of the amendments. That turns on items 9 to 11 of the list above. A change is a change to the text of the manuscript.
18. **The untracked inputs of the Fig 5 build (Parts G, K).** The four aggregate files (54,770,068 B) lie in another clone. Either they come into this clone, tracked or ignored, or they stay where they are and the build goes on reading outside the clone. Which files a record must hold is item 6 of the list above.
19. **The August items without a successor (Part I).** coverletter.txt; coverletter.docx (took the place of coverletter.txt); Human Participants Research Checklist (added). The review copy holds no cover letter and no checklist. `docs/submission/plosone/build_coverletter_docx.py` is tracked, and the cover letter itself is kept out of the repository by `.gitignore`. Whether the letter of the revision is built in the repository, and where, is open.
20. **Section 3 of the declarations (Part H).** It reads the same in `docs/declarations.txt` and in `revision/fields/declarations_revised.txt`. The brief says that the adviser has raised it with the author; nothing was changed here.

## Appendix A. How the lookup was made

- **Commands.** Every shell command was given to a helper that writes the command into `analysis/redteam/revision/COMMANDS_brief10b_lookup.log` before it runs it. The closing block of that log gives the number of entries, the reads and edits of scratch files that were made with the editor and not through the helper, the count of the session taken from its transcript, and the texts of all scratch scripts.
- **Scripts.** One script for each part wrote the table of the part and a file of facts: `part_a.py`, `part_b.py`, `c_parse.py` and `part_c.py` (with `part_c_rule3_reading.py`), `part_d.py`, `part_e.py` and `part_e2.py`, `part_f.py` (the dry run), `part_gjk.py`, `part_hi.py`, `part_l.py`, `part_l1b.py` and `part_l23.py`, with `step0b_safety_copy.py` and `part_s0.py` for the two steps before them. The report was written by `rep_a_f.py`, `rep_g_l.py` and `gen_report.py` from those tables and facts.
- **What was run.** On the working tree: the two checks before the first step and after the last, and the four gates once at Step 0 (`sh scripts/run-gates.sh all`). In the scratch folder of the dry run, on an export of the tip: the four gates, the tests and the two DOCX builders, in five runs (Part F). Nothing else was run: no analysis script, no build of a figure or a table, and not `build_submission_tiffs.py`.
- **What was read outside the clone.** The brief. One listing of the folder of the other clone that holds the aggregate files, for their sizes; no file of that clone was opened and no git command was run there. The sizes of font files of the system. The scratch folder of the session of the brief 11 lookup, for the texts of its closing scripts, which were taken as patterns. The basal-ganglia repository was not opened: the safety copy of Step 0b was made from the mirror of its results inside this clone, `data/revision/bg_mirror_counts_log1p/`, which git ignores. `~/plos_submission/` was not opened.
- **What was written outside the repository.** The safety copy of Step 0b and its sha256 file in `~/Downloads`; the scratch folder of the session, with the folder of the dry run in it (`/private/tmp/claude-501/s/706502810677/scratchpad/dryrun`, left in place); and, after the commit, the zip for the adviser and the text of the message beside it.
- **Checks before the commit.** A script compared every quotation of this report with the lines of the file it names (80 quotations), the counts of the summary with the tables, and searched every file of the lookup for the path of the home folder and the name of the account.
- **Software.** The interpreter of the clone, `.venv/bin/python` (Python 3.12.13), started with `-I -B`. No package was installed, no network request was made and no window application was started.

## Appendix B. The 456 pointers of `validate.py` into the paper

Part C, section 3, counts them by kind and verdict. Here they are listed by what is written: 79 different pointers. "Pointers" counts the places in the labels, reference texts and comments of the checks; "Checks" names the checks by their index in `promotion_validate_checks.csv`. The column `pointers_into_the_paper` of that table has every pointer under its check.

| Kind | Written | Pointers | Checks | Resolves to | Verdict |
| --- | --- | ---: | --- | --- | --- |
| Abstract | Abstract | 2 | 87 and 88 | submitted line 18, revised line 18 (the banner) | stands |
| Abstract | abstract | 3 | 172 and 175 | submitted line 18, revised line 18 (the banner) | stands |
| section of Results | Results section 1 | 3 | 1 and 3 | submitted line 47, revised line 47: the same heading | stands |
| section of Results | Results section 2 | 18 | 16 and 17, 31, 42 to 45, 50 to 57, 223 and 224 | submitted line 61, revised line 63: the same heading | stands |
| section of Results | Results section 5 | 13 | 20 and 21, 25 to 27, 29 to 35 | submitted line 103, revised line 121: the same heading | stands |
| section of Results | Results section 8 | 2 | 61 and 62 | no section of that number in either text (5 sections in both) | does not stand in either text |
| section of Results | Results §1 | 19 | 64, 66, 68, 70, 72 and 73, 75, 78, 101 and 102, 105 to 107, 109, 121, 203 | submitted line 47, revised line 47: the same heading | stands |
| section of Results | Results §2 | 26 | 83 and 84, 87 to 89, 91, 94 to 100, 123, 129 to 133, 176 to 180 | submitted line 61, revised line 63: the same heading | stands |
| section of Results | Results §4 | 21 | 112, 114, 136 to 151 | submitted line 89, revised line 93: the heading is reworded: "4. Per-type divergence rankings are precise within an atlas but not resolvable across atlases" / "4. Rankings by Procrustes residual are stable within an atlas but do not reprod… | stands, heading reworded |
| section of Results | Results §5 | 5 | 157 to 161 | submitted line 103, revised line 121: the same heading | stands |
| section of Results | Results §3 | 1 | 203 | submitted line 77, revised line 81: the same heading | stands |
| section of Results | Results section 4 | 13 | 217 to 222, 226 to 229, 231 and 232 | submitted line 89, revised line 93: the heading is reworded: "4. Per-type divergence rankings are precise within an atlas but not resolvable across atlases" / "4. Rankings by Procrustes residual are stable within an atlas but do not reprod… | stands, heading reworded |
| main figure | Figure 1 | 1 | 1 | submitted line 51, revised line 51: the same title, the legend differs | stands, legend changed |
| main figure | Figure 1B | 1 | 3 | submitted line 51, revised line 51: the same title, the legend differs | stands, legend changed |
| main figure | Figure 3 | 2 | 5 and 6 | submitted line 81, revised line 85: the same title, the legend differs | stands, legend changed |
| main figure | Figure 3C | 1 | 5 | submitted line 81, revised line 85: the same title, the legend differs | stands, legend changed |
| main figure | Fig 7A | 3 | 14 and 15 | no caption "Fig 7." in either text | does not stand in either text |
| main figure | Figure 2 | 3 | 16 and 17 | submitted line 65, revised line 67: the same title, the legend differs | stands, legend changed |
| main figure | Figure 5 | 1 | 20 | submitted line 107, revised line 125: the same title, the legend differs | stands, legend changed |
| main figure | Figure 5C | 6 | 20 to 24 | submitted line 107, revised line 125: the same title, the legend differs | stands, legend changed |
| main figure | Fig 5C | 11 | 22 to 24, 42, 157 to 161 | submitted line 107, revised line 125: the same title, the legend differs | stands, legend changed |
| main figure | Figure 5B | 2 | 25 and 26 | submitted line 107, revised line 125: the same title, the legend differs | stands, legend changed |
| main figure | Figure 5D | 1 | 27 | submitted line 107, revised line 125: the same title, the legend differs | stands, legend changed |
| main figure | Fig 5D | 2 | 28 | submitted line 107, revised line 125: the same title, the legend differs | stands, legend changed |
| main figure | Figure 5A | 1 | 35 | submitted line 107, revised line 125: the same title, the legend differs | stands, legend changed |
| main figure | Fig 2C | 1 | 42 | submitted line 65, revised line 67: the same title, the legend differs | stands, legend changed |
| main figure | Figure 2C | 13 | 42 to 45 and 50 to 57 | submitted line 65, revised line 67: the same title, the legend differs | stands, legend changed |
| main figure | Fig 4C | 3 | 58 to 60 | submitted line 93 "Per-type divergence rankings are precise within an atlas but not resolvable across atlases."; revised line 97 "Rankings by Procrustes residual are stable within an atlas but do not reproduce across atlases." (nearest tit… | the name carries another title in the revised text |
| main figure | Fig 2B | 7 | 83 to 86 and 223 and 224 | submitted line 65, revised line 67: the same title, the legend differs | stands, legend changed |
| main figure | Fig 2 | 9 | 87 to 89, 92, 95, 97 to 100 | submitted line 65, revised line 67: the same title, the legend differs | stands, legend changed |
| main figure | Fig 1B | 2 | 101 and 104 | submitted line 51, revised line 51: the same title, the legend differs | stands, legend changed |
| main figure | Fig 1C | 2 | 101 and 102 | submitted line 51, revised line 51: the same title, the legend differs | stands, legend changed |
| main figure | Fig 1D | 6 | 106 to 109 | submitted line 51, revised line 51: the same title, the legend differs | stands, legend changed |
| main figure | Fig 1 | 1 | 109 | submitted line 51, revised line 51: the same title, the legend differs | stands, legend changed |
| main figure | Fig 4A | 3 | 186, 188, 220 | submitted line 93 "Per-type divergence rankings are precise within an atlas but not resolvable across atlases."; revised line 97 "Rankings by Procrustes residual are stable within an atlas but do not reproduce across atlases." (nearest tit… | the name carries another title in the revised text |
| main figure | Fig 3 | 7 | 203, 205, 207, 209, 211, 213, 215 | submitted line 81, revised line 85: the same title, the legend differs | stands, legend changed |
| main figure | Fig 2A | 1 | 221 | submitted line 65, revised line 67: the same title, the legend differs | stands, legend changed |
| main figure | Fig 4B | 1 | 230 | submitted line 93 "Per-type divergence rankings are precise within an atlas but not resolvable across atlases."; revised line 97 "Rankings by Procrustes residual are stable within an atlas but do not reproduce across atlases." (nearest tit… | the name carries another title in the revised text |
| Table 1 | Table 1 | 5 | 101, 106, 112, 114 | "Table 1" stands on 0 lines of the submitted text; in the revised text Table 1 is a table of the main text (line 100: Agreement of per-type rankings between the primary pair and four further atlas pairs.) | names another table in the revised text |
| Methods | Methods | 38 | 2 and 3, 18 and 19, 46 to 49, 58, 83 and 84, 87 to 90, 92 to 95, 97 and 98, 101 and 102, 104, 122 and 123, 126 to 128, 162, 167 | the banner: submitted line 130, revised line 150 | stands |
| Methods | Methods §Mechanistic null tests | 1 | 12 | no heading of Methods is named "Mechanistic null tests" in either text (submitted: Ethics statement; Data and cell-type matching; The Procrustes framework; The two-layer decomposition; Primate replication (basal ganglia); Simulation; Stati… | names no heading of either text |
| Methods | Methods, Simulation study | 8 | 58 to 62 and 110 and 111 | heading "Simulation": submitted line 170, revised line 192 | stands |
| Methods | Methods (primate replication) | 1 | 162 | heading "Primate replication (basal ganglia)": submitted line 162, revised line 184 | stands |
| Methods | Methods (mouse-lemur extension) | 5 | 181 to 185 | no heading of Methods is named "mouse-lemur extension" in either text (submitted: Ethics statement; Data and cell-type matching; The Procrustes framework; The two-layer decomposition; Primate replication (basal ganglia); Simulation; Statis… | names no heading of either text |
| supporting figure | S1 Fig | 1 | 4 | submitted line 294, revised line 336: the same title, the legend differs | stands, legend changed |
| supporting figure | S2 Fig | 3 | 5, 7, 13 | submitted line 297, revised line 339: the same title, the legend differs | stands, legend changed |
| supporting figure | S5 Fig | 1 | 72 | submitted line 306, revised line 348: the same title, the legend differs | stands, legend changed |
| supporting figure | S4 Fig | 5 | 112 to 115 | submitted line 303, revised line 345: the same title, the legend differs | stands, legend changed |
| supporting table | S10 Table | 7 | 72 to 76 and 79 | submitted line 333, revised line 378: the same title, the legend differs | stands, legend changed |
| supporting table | S13 Table | 3 | 112 and 113 and 115 | submitted line 342, revised line 387: the same title, the legend differs | stands, legend changed |
| supporting table | S4 Table | 1 | 149 | submitted line 318, revised line 360: the same title, the same legend | stands |
| supporting table | S9 Table | 5 | 172 to 175 | submitted line 330 "Layer-1 coherence, per-type ranking, and CPC1 driver composition under per-gene standardization."; revised line 375 "Rank-1 CPC1 driver genes under per-gene standardization (Scheme B)." (nearest title in the revised tex… | the name carries another title in the revised text |
| supporting table | S14 Table | 29 | 189 to 202 | submitted line 345, revised line 390: the same title, the legend differs | stands, legend changed |
| S1 Text | S1 Text §8 | 1 | 12 | section 8: submitted line 60, revised line 60: the title is reworded: "Ten mechanistic null tests for the per-type ranking" / "Nine mechanistic null tests for the per-type residual" | stands, title reworded |
| S1 Text | S1 Text §12 | 1 | 28 | section 12: submitted line 92, revised line 92: the same title | stands |
| S1 Text | S1 Text §10 | 8 | 36 to 41 and 136 | section 10: submitted line 70, revised line 70: the same title | stands |
| S1 Text | S1 Text | 21 | 46 to 49, 148, 162 to 171, 186 to 188 | the file is in both | stands |
| S1 Text | S1 Text §2 | 32 | 64 to 82, 101 to 103, 116 to 120, 122 | section 2: submitted line 9, revised line 9: the same title | stands |
| S1 Text | S1 Text §9 | 14 | 114 and 152 to 156 | section 9: submitted line 66, revised line 66: the same title | stands |
| S1 Text | S1 Text §4 | 7 | 123 to 128 | section 4: submitted line 21, revised line 21: the same title | stands |
| S1 Text | S1 Text §6 | 22 | 136, 140, 144, 148, 190, 203 to 216 | section 6: submitted line 35, revised line 35: the same title | stands |
| quoted phrase | 'vs both' | 1 | 23 | in neither the submitted nor the revised texts | in neither |
| quoted phrase | 'vs one' | 1 | 23 | in neither the submitted nor the revised texts | in neither |
| quoted phrase | 'a 0.94 cell-sampling ceiling' | 1 | 28 | submitted S1:98; revised S1:98 | stands |
| quoted phrase | '<1e-4' | 1 | 123 | in neither the submitted nor the revised texts | in neither |
| quoted phrase | '52 to 55 matched cell types, a few hundred to over 100,000 cells each' | 1 | 176 | in neither the submitted nor the revised texts | in neither |
| quoted phrase | 'over 100,000' | 1 | 179 | submitted MS:164; revised MS:186 | stands |
| quoted phrase | 'All 35 types classified stable (95% CI width <= 10)' | 1 | 186 | in neither the submitted nor the revised texts | in neither |
| quoted phrase | 'median width 3, maximum 7' | 1 | 187 | submitted S1:88; revised S1:88 | stands |
| quoted phrase | 'median 95% confidence interval = 3 ranks' | 1 | 188 | submitted MS:94; revised MS:98 | stands |
| quoted phrase | 'median width 3' | 1 | 188 | submitted S1:88; revised S1:88 | stands |
| quoted phrase | '0.436 (Sun2023, n = 15)' | 1 | 205 | submitted S1:50; revised S1:50 | stands |
| quoted phrase | 'the three single-source replications sit 0.017 to 0.118 above their baselines' | 2 | 206 and 210 | submitted S1:50; revised S1:50 | stands |
| quoted phrase | '0.445 (PanSci, 16)' | 1 | 207 | submitted S1:50; revised S1:50 | stands |
| quoted phrase | '0.430 (CellHint, 15)' | 1 | 209 | submitted S1:50; revised S1:50 | stands |
| quoted phrase | '0.429 (pan-Census, 22)' | 1 | 211 | submitted S1:50; revised S1:50 | stands |
| quoted phrase | 'the pooled replication and the two non-replications sit 0.382 to 0.474 above theirs' | 2 | 212 and 214 | submitted S1:50; not in the revised texts | does not stand |
| quoted phrase | '0.323 (Andrews, 6)' | 1 | 213 | submitted S1:50; revised S1:50 | stands |
| quoted phrase | '0.543 (MCA x HCA, 17)' | 1 | 215 | submitted S1:50; revised S1:50 | stands |

## Appendix C. The 30 pairs of gate 3

The pairs of `scripts/build_submission_packet.py --verify`, in the order of its manifest, with the result of each in runs 0 to 3 of the dry run (run 4 does not run gate 3). "File of Part A" gives the display item and the class of the file map when the canonical side is a canonical file of Part A.

| # | Canonical file | Mirror | File of Part A | Bytes of the review file and the canonical file | Run 0 | Run 1 | Run 2 | Run 3 |
| ---: | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `figures/main/fig1_global_coherence.pdf` | `docs/submission/figures_for_review/Figure_1.pdf` | no |  | passed | passed | passed | passed |
| 2 | `figures/main/fig2_two_layer.pdf` | `docs/submission/figures_for_review/Figure_4.pdf` | no |  | passed | passed | passed | passed |
| 3 | `figures/main/fig3_replication.pdf` | `docs/submission/figures_for_review/Figure_3.pdf` | no |  | passed | passed | passed | passed |
| 4 | `figures/main/fig4_human_macaque.pdf` | `docs/submission/figures_for_review/Figure_5.pdf` | no |  | passed | passed | passed | passed |
| 5 | `figures/main/fig5_rigidity_ranking.pdf` | `docs/submission/figures_for_review/Figure_6.pdf` | no |  | passed | passed | passed | passed |
| 6 | `figures/main/fig6_l1000_nulls.pdf` | `docs/submission/figures_for_review/Figure_7.pdf` | no |  | passed | passed | passed | passed |
| 7 | `figures/submission/supplementary/figS1_pipeline_validation.pdf` | `docs/submission/figures_for_review/Figure_S1.pdf` | S1 Fig, replaced | differ | passed | passed | passed | failed |
| 8 | `figures/submission/supplementary/figS2_parameter_protocol_sensitivity.pdf` | `docs/submission/figures_for_review/Figure_S2.pdf` | S2 Fig, replaced | differ | passed | passed | passed | failed |
| 9 | `figures/submission/supplementary/figS3_bootstrap_rankings.pdf` | `docs/submission/figures_for_review/Figure_S3.pdf` | S3 Fig, replaced | differ | passed | passed | passed | failed |
| 10 | `figures/submission/supplementary/figS4_matched_scale_control.pdf` | `docs/submission/figures_for_review/Figure_S4.pdf` | S4 Fig, replaced | differ | passed | passed | passed | failed |
| 11 | `docs/supplementary_materials/table_S1.xlsx` | `docs/submission/figures_for_review/Table_S1.xlsx` | S1 Table, rebuilt | differ | passed | passed | failed | failed |
| 12 | `docs/supplementary_materials/table_S2.xlsx` | `docs/submission/figures_for_review/Table_S2.xlsx` | S2 Table, byte copy under a new name | equal | passed | passed | passed | passed |
| 13 | `docs/supplementary_materials/table_S3.csv` | `docs/submission/figures_for_review/Table_S3.csv` | S3 Table, byte copy under a new name | equal | passed | passed | passed | passed |
| 14 | `docs/supplementary_materials/table_S4.csv` | `docs/submission/figures_for_review/Table_S4.csv` | S4 Table, byte copy under a new name | equal | passed | passed | passed | passed |
| 15 | `docs/supplementary_materials/table_S5.csv` | `docs/submission/figures_for_review/Table_S5.csv` | S5 Table, byte copy under a new name | equal | passed | passed | passed | passed |
| 16 | `docs/supplementary_materials/Table_S6_CPC1_driver_genes.xlsx` | `docs/submission/figures_for_review/Table_S6.xlsx` | S6 Table, byte copy under a new name | equal | passed | passed | passed | passed |
| 17 | `docs/supplementary_materials/table_S7_layer1_housekeeping_exclusion.csv` | `docs/submission/figures_for_review/Table_S7.csv` | S7 Table, byte copy under a new name | equal | passed | passed | passed | passed |
| 18 | `docs/supplementary_materials/table_S8_marker_ortholog_retention.csv` | `docs/submission/figures_for_review/Table_S8.csv` | no |  | passed | passed | passed | passed |
| 19 | `docs/supplementary_materials/table_S12_software_environment.csv` | `docs/submission/figures_for_review/Table_S12.csv` | S12 Table, byte copy under a new name | equal | passed | passed | passed | passed |
| 20 | `figures/submission/supplementary/figS4_matched_scale_control.png` | `figures/supplementary/figS4_matched_scale_control.png` | S4 Fig, replaced | differ; not copied in any run | passed | passed | passed | passed |
| 21 | `figures/submission/supplementary/figS4_matched_scale_control.pdf` | `figures/supplementary/figS4_matched_scale_control.pdf` | S4 Fig, replaced | differ | passed | passed | passed | failed |
| 22 | `output/cancer/scaled/cross_analysis_scaled.png` | `figures/panels/suppl_text_s1_cancer.png` | no |  | passed | passed | passed | passed |
| 23 | `output/disease_replication/covid/covid_cross_analysis.png` | `figures/panels/suppl_text_s1_covid.png` | no |  | passed | passed | passed | passed |
| 24 | `figures/submission/supplementary/figS5_markernull.pdf` | `docs/submission/figures_for_review/Figure_S5.pdf` | S5 Fig, replaced | differ | passed | passed | passed | failed |
| 25 | `docs/supplementary_materials/table_S9_genestd_standardization.csv` | `docs/submission/figures_for_review/Table_S9.csv` | S8 Table, byte copy under a new name | equal | passed | passed | passed | passed |
| 26 | `docs/supplementary_materials/table_S9_schemeB_CPC1_markers.csv` | `docs/submission/figures_for_review/Table_S9_schemeB_CPC1_markers.csv` | S9 Table, byte copy under a new name | equal | passed | passed | passed | passed |
| 27 | `docs/supplementary_materials/table_S10_markernull.csv` | `docs/submission/figures_for_review/Table_S10.csv` | S10 Table, rebuilt | differ | passed | passed | failed | failed |
| 28 | `figures/main/fig7_conserved_contribution.pdf` | `docs/submission/figures_for_review/Figure_2.pdf` | no |  | passed | passed | passed | passed |
| 29 | `docs/supplementary_materials/table_S11_gene_conservation.csv` | `docs/submission/figures_for_review/Table_S11.csv` | S11 Table, byte copy under a new name | equal | passed | passed | passed | passed |
| 30 | `docs/preregistration_conserved_contribution_2026-06-05.md` | `docs/submission/figures_for_review/Supplementary_Preregistration.md` | no |  | passed | passed | passed | passed |

19 of the 30 pairs name a file of Part A; 8 of them fail by run 3; 22 pass in every run.
