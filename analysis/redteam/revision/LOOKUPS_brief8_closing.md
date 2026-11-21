# LOOKUPS_brief8_closing.md

The one lookup of the closing pass of brief 8 (step 5). Read-only: everything below is read from files on disk, and
nothing was changed. The commands are in `COMMANDS_brief8_closing.log` (the entries from the search for the census
file to the check for a script that makes the marker subset).

## L8. Third-party inputs of the conserved-gene analyses that the manuscript does not cite

**In short.** The marker list is tracked and deposited, and the repository records where it came from and when. The
census file is neither tracked nor deposited, and the only record of its source is in the files of gate 3, which are
later than the deposit. Neither is named in the manuscript's reference list or its availability statement.

### The transcription-factor census

| | |
|---|---|
| File name | `DatabaseExtract_v_1.01.csv` |
| Read by | `analysis/conserved_contribution/block2_w3_tfcensus.py` (rows T216, T217 and T220). Line 39: `LAMBERT = W3 / "DatabaseExtract_v_1.01.csv"`, with `W3 = HERE` |
| Where the script expects it | `analysis/conserved_contribution/DatabaseExtract_v_1.01.csv`. It is not there |
| Copies on disk | (1) `data/redteam_gate3/step0/tf/DatabaseExtract_v_1.01.csv`: 2,107,299 bytes, file date 2026-09-18, fetched by `analysis/redteam/gate3/prep0_tf_list.py`. RV22 read this copy. (2) `~/scratchpad/w3/DatabaseExtract_v_1.01.csv`, outside any repository: file date 2026-08-02 19:21, beside the August copy of the script and its result file (see `rv22_rv23_earlier_runs.json`) |
| sha256 | `5438940ddef71b6fb8017af609e7599338159f47e2e03ca0439dc0711a8d4cc9`, the same for both copies |
| Tracked | No. `data/` is ignored by git (`.gitignore`, line 2) and this file was not added |
| In a deposit | No. The code deposit is the tracked files of commit `5e77414` (`DEPOSIT_MANIFEST.md`), and the file is not in that commit. The script, which is in it, says in its header that the file "is not deposited in this repository and must be obtained from its own source" |
| Its source, as the repository records it | Address: `http://humantfs.ccbr.utoronto.ca/download/v_1.01/` (`prep0_tf_list.py`, line 37; `r5c_tf_genes_by_dataset.json`, `source.url`). Version: "Human TFs v1.01"; Lambert et al. 2018, Cell 172:650-665, doi 10.1016/j.cell.2018.01.029. Checksum: `r5c_tf_genes_by_dataset.json`, `source.sha256`. **Date of download: not recorded.** The two file dates above are the only dates |
| Where that record sits | In the files of gate 3 (`analysis/redteam/gate3/`, added 2026-09-18), which are not in the deposited commit. The conserved-contribution folder records the file name and nothing else. `DATA_SOURCES.md` names neither the census, nor Lambert, nor the site |
| A tracked list made from it | `analysis/redteam/gate3/r5c_tf_list_lambert2018.csv`: the 1,639 entries with "Is TF?" = Yes. Tracked since `fc3c129` (2026-09-18); not in the deposited commit |
| What the run takes from it | The 1,639 rows of 2,765 with "Is TF?" = Yes, joined to the gene space by Ensembl ID: 1,217 genes with a defined C (RV22) |
| In the submitted texts | S1 Text line 96 names "Lambert et al. 2018". The manuscript's reference list (41 entries) and its availability statement (line 196) do not |

### The marker list

| | |
|---|---|
| File name | `cellmarker_human_filtered.csv` |
| Read by | T217: `block2_w3_tfcensus.py`, line 120, through `gate_lib.CELLMARKER_H` (`gate_lib.py`, line 28). T34 and T35: `scripts/cellmarker_35type_rerun.py`, line 29, which writes the result file of both rows (`output/validation/cellmarker_35type_rerun/cellmarker_35type_results.json`); `scripts/cellmarker_background_validated.py`, line 36, holds the unrounded fold of T35. Also read by `run_gate.py`, `run_robustness.py`, `run_donor_stability.py` and `analysis/sensitivity_analyses/ortholog_retention.py` |
| Where the scripts expect it | `data/validation/cellmarker/cellmarker_human_filtered.csv`. It is there |
| Copies on disk | That path: 145,408 bytes; 2,218 rows; 1,101 gene symbols; 327 cell types; five columns (`cell_type`, `gene_symbol`, `cell_category`, `tissue`, `marker_source`). The same file is at the same path in two other clones on this machine (`~/cellwarp` and `~/cellwarp_plans/cellwarp-selection-null/cellwarp`; same sha256) |
| sha256 | `006d08098298838662dee9490b8778fb1f8d448fdc24d7bf446c6debe5f871d8` |
| Tracked | Yes, since the first commit (`7ff03f8`, 2026-06-17) |
| In a deposit | Yes. It is in the deposited commit `5e77414`, and `DEPOSIT_MANIFEST.md` names it among the tracked data of the code deposit ("the retained CellMarker derived subset cellmarker_human_filtered.csv"; concept DOI 10.5281/zenodo.20735611) |
| Its source, as the repository records it | `DATA_SOURCES.md`, lines 157 to 162: a derived subset of CellMarker 2.0, "the experimentally-validated human marker entries (flow cytometry, immunohistochemistry, in-situ hybridization)"; the raw database "is not redistributed here; obtain it from CellMarker 2.0 (http://bio-bigdata.hrbmu.edu.cn/CellMarker/, downloaded 2026-03-16) and apply the same filter to regenerate"; reference "Hu et al., CellMarker 2.0, Nucleic Acids Research, 2023". `docs/declarations.txt`, lines 75 to 80, gives the same address and date. Version: "CellMarker 2.0" and no more; `docs/REPRODUCIBILITY_AUDIT_v2.md` says "No version number – only download date" |
| What does not fit in that record | (a) A second address is written into retained validation outputs: `http://xteam.xbio.top/CellMarker/` (`output/validation/v3_cellmarker/v3_cellmarker_results.json`; `scripts/v3_cellmarker_validation.py`; `output/validation/issue073_cellmarker/issue073_summary.md`). (b) No tracked script makes the subset from the raw database; the raw tables were removed (`DEPOSIT_MANIFEST.md`, line 82). (c) `DATA_SOURCES.md` gives the columns as `gene_symbol, cell_type`; the file has five. (d) Every row has `marker_source` "Experiment"; 1,625 rows are "Normal cell" and 593 "Cancer cell" |
| What the runs take from it | T217: 1,101 symbols, 256 of them in the gene space with a defined C, 232 once the census genes are taken out (RV22). T34 and T35: its symbols as the reference set of the enrichment |
| In the submitted texts | None of the three texts names CellMarker (no line of the manuscript, S1 Text or S2 Text). `DATA_SOURCES.md` says so itself: "The current manuscript and S1 Text do not name CellMarker, so this paragraph, not the Methods, is the record of the criteria." `docs/declarations.txt` says "the filtering criteria are in Materials and Methods"; they are not in the submitted manuscript |

### What this means for the three rows

- T34 and T35 rest on a file that is deposited but that the paper does not name.
- T217 rests on that file and on the census. T216 and T220 rest on the census alone.
- The August run and RV22 read the same census file (one checksum), so the rows do not depend on which copy is used.
- To make the census citable from the deposit, the record of gate 3 (address, version, checksum) would have to be
  carried into `DATA_SOURCES.md` or the availability statement. That is a change to an existing file or to the
  manuscript and was not made.
