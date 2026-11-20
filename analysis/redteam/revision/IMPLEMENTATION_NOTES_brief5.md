# IMPLEMENTATION_NOTES_brief5.md

What was done differently from a literal reading of brief 5 or of PLAN.md, what was added, and what was stopped.
Session of 2026-11-20 in `~/cellwarpnext/cellwarp`, branch `plosone-revision`.

## Stopped items

- **None.** Step 0 passed, no gate failed, no download exceeded a limit, and no run reached 20 GiB.
- No existing file was edited, moved or deleted, apart from the one append to `PLAN.md` that the brief orders.
- **One point is put to the adviser and stops nothing** (RV10, alternative measures): for `euclidean` the number
  of pairs whose interval excludes zero is 2 of 4 with the Fisher interval and 1 of 4 with the bootstrap interval.
  The branch of the rule is the same either way (not all four). The difference comes from the PanSci pair, a Gate 1
  value. Both counts are reported; which the text prints depends on which interval the table shows.

## Step 0

- Brief 5 was compared with `STATE.md`, `LOOKUPS_brief4.md` (L4) and `RESULTS_brief3.md` (RV3), and with the
  deposited files it names: every path, the tip `002baf5`, and the deposited values 0.797 / 0.116, 1.003 / 0.542,
  0.728 / 0.003, 0.317, 0.811 with 41,857 and 41,226 cells and 22 types, and 0.346. No disagreement was found.
- `PLAN.md` was not typed. The brief as pasted is cached at `~/.claude/paste-cache/c333ec4917fa5423.txt`; lines 32 to
  126 are the fenced "PLAN text" block and were appended with `sed` after the line "2026-11-20. Brief 5. Reading
  rules written by the adviser before any script below existed." A `diff` of the block against the brief is empty
  and the text above it is unchanged. Commit `46ffb3d` holds `PLAN.md` alone; no script existed at that time.
- The first `pytest` run used `-q`; the closing run uses the command as the brief writes it.
- Four read-only prints of tracked JSON files before the PLAN commit used the system `python3`, not
  `.venv/bin/python`. Nothing was computed or written by them. Everything after uses `.venv/bin/python`.

## Rules of conduct, as applied

- **Isolated interpreter.** Every script that reads a downloaded file runs as `.venv/bin/python -I -B`, from the
  repository root, with the downloaded files in their own folders under `data/revision/<item>/`. `-I` keeps the
  interpreter from importing anything from the working directory; `-B` writes no bytecode.
- **Two helper files that are not tests** were added beside the six test scripts: `brief5_common.py` (the memory
  watchdog, the counts rule, the download helper, the loader for deposited scripts, the Census stand-in, the h5ad
  readers) and `brief5_downloads.py` (the list of files fetched and where each URL comes from). The rule "one script
  and one JSON per test" is kept for the six tests; the helpers have no result of their own. They are there so that
  the six scripts share one implementation of the counts rule and of the memory rule.
- **Deposited code is imported, not copied, wherever it could be.** Where a deposited function could not run
  within the memory rule, or writes to a tracked path, its lines are mirrored and the script says which. The
  list per item is below and in each script's docstring.
- **Order.** The runs overlapped in time (downloads and Census reads take long), but the commits are in the
  brief's order: RV8, RV9, RV11, RV12, RV10, RV13.
- **Memory.** Every script has a watchdog that ends it if resident memory passes 20 GiB; where a test runs
  several worker processes the limit is applied to their sum. Largest values seen: RV8 6.7 GiB; RV9 6.9 GiB in one
  process and at most 16.1 GiB over its fetch workers together; RV10 5.4 GiB; RV11 2.3 GiB; RV12 7.9 GiB.
  This Mac also runs a Docker virtual machine, so the heaviest stages were not run side by side.

## Network

Everything read from the network, in the order of first use.

| Item | What was read | Why |
|---|---|---|
| RV8, RV9 | Census API, `census_version="2025-11-08"`: obs, var and `datasets` tables; `X["raw"]` of the selected cells | the rebuilds |
| RV11 | Discover curation API, two metadata requests for dataset `a392ab34-…` (its version list; its record in the collection) | to find the h5ad URL of the mouse lemur dataset and which version was current on the deposited download date |
| RV11 | `https://datasets.cellxgene.cziscience.com/49f31029-….h5ad` (1,655,525,193 bytes) | the mouse lemur file |
| RV12 | GEO: the directory listing of `GSE247719/suppl/` and its `filelist.txt` (3,139 bytes) | to find the nine files the PanSci script reads and their sizes, for the 30 GB stop point |
| RV12 | GEO: nine supplementary files of GSM7899265, GSM7899274 and GSM7899311 (13,473,282,008 bytes) | the PanSci files |
| RV9 | GEO: `GSE108097_MCA_Figure2_BatchRemoved_dge.txt.tar.gz` (64,141,421 bytes) | the file `scripts/12` names |
| RV9 | FigShare API record of dataset 5435866 (8,252 bytes), then `MCA_CellAssignments.csv` (40,592,809 bytes) | the cell-assignment table `scripts/12` reads; the record gives the file's download URL |
| RV10 | the 15 h5ad files of the manifest (37,138,337,516 bytes) | the pan-Census files |

- **Four metadata reads are outside the letter of ground rule 5** (the two Discover requests, the GEO listing with
  its file list, the FigShare record). Each was the only way to locate a file the rule allows, none carries
  expression data, and all are saved under `data/revision/<item>/meta/`. If the adviser reads rule 5 more
  narrowly, these are the departures.
- Every downloaded file's URL, size and sha256 is in the JSON of the test that used it, and the sha256 was checked
  again by the test before the file was read. Each download was preceded by a HEAD request to the same URL. For
  26 of the 27 files the size equals the server's `content-length`; the FigShare URL answers a HEAD request with a
  redirect and no size, and that file's size and md5 equal those in the FigShare record instead.

## RV8

- **How the one change is made.** The deposited `download_andrews_data()` runs unchanged. Inside the imported module
  the name `cellxgene_census` is replaced by a stand-in (`brief5_common.CensusByIdProxy`): its `get_obs` passes every
  argument through, adds `soma_joinid` to the columns and returns the table indexed by `soma_joinid`. The script's
  own line 233 then yields `soma_joinid` values and line 239 passes them as `obs_coords`. The script file is not
  touched. The stand-in's `get_anndata` also asks for `soma_joinid`, checks that the cells returned are the cells
  requested, in order, and removes the column again, so the script sees the columns it asked for.
- **`main()` is mirrored** (lines 345, 400, 411 to 438, 444 to 456, 459 to 467), because it writes under
  `data/replication/` and `output/validation/`.
- **Ortholog order.** `data/phase1/human_qc.h5ad` is not on this machine, and without it the script falls back to
  the 17,187-row ortholog table. The deposited centroid table has 16,959 columns, so the deposited run had the
  file. The gene order is taken from the deposited table's columns. RV9 later rebuilt `human_qc.h5ad` and its gene
  list is the same list in the same order.
- **Control (an addition).** The mirrored analysis lines on the deposited centroid table give the deposited obs/null
  to 1e-16 and the deposited p exactly. For that the table has to be read as float32, the type the deposited run
  held it in: read as float64 the result differs in the ninth decimal.
- **Two failed starts, both my errors, before any expression data was read.** (1) The control's tolerance failed
  on the float64 read just described. (2) The stand-in's `get_obs` passed `coords=()` where the library's default is
  "all rows", so every label query returned no rows and the script stopped with "No cells downloaded". Both were
  fixed in the helper and the script was rerun; nothing was written by either failed start.
- **Counts.** The stand-in tests every matrix it hands to the script (Census `X["raw"]`, all genes) before the script
  normalizes it.
- **Marker table.** The 11 genes are those of L4's check (its command S79). The Tabula Sapiens rows are added for
  reference.
- The fetched cells are saved under `data/revision/rv8/` with their `soma_joinid`.

## RV9

- **Step 1, human arm. The deposited `download_cell_type()` runs unchanged for each of the 23 types**, with the same
  stand-in for `cellxgene_census` as RV8. Three things differ from running the script's `main()`:
  - *Parallel processes.* A fetch of 5,000 cells scattered over the whole Census takes up to 32 minutes here, so
    the 23 types were fetched by several processes side by side. The script draws its samples from one generator in
    type order, so the order matters. Stage `hca-select` first runs the script's own function for every type in
    order with a stand-in that stops at the fetch, and records the generator state before and after each type and
    the cells selected. Stage `hca-fetch` then runs the unchanged function per type from the recorded state and
    asserts that it selects the same cells and leaves the generator in the same state. All 23 assertions held.
  - *Worker settings.* The worker processes open Census with smaller read buffers and two threads each
    (`WORKER_TILEDB_CONFIG`), as Gate 1 did, so that several fit in memory. This changes speed, not data.
  - *More workers part-way.* Four workers were started (`hca-fetch-all 4`); when the first types showed the pace,
    three more were added for types the first four had not reached (`hca-fetch-extra`, with explicit type lists),
    and a monitor applied the 20 GiB rule to all of them together (`hca-monitor`, started 25 minutes after the
    first workers; it saw a peak of 11.2 GiB, and the two groups' own peaks, 8.9 and 7.2 GiB, bound the total
    before that at 16.1 GiB). Which worker fetched a type does not affect its result.
  - *One type was fetched twice.* Hepatocyte finished much sooner than I had allowed for, so one of the first
    workers reached monocyte while an added worker was still fetching it. Both fetched it (finishing at 07:14 and
    07:21), both asserted the same selected cells, and the second write replaced the first. The file in use holds
    the 5,000 selected cells (checked after the run). The other 22 types were fetched once.
  - `main()` lines 339 to 340, 351 to 353, 360 to 383, 398 and 402 are mirrored (it writes under
    `data/replication/`). The gene order is the deposited 16,959 genes, as in RV8.
- **Census version.** The tracked script already says `2025-11-08`; the deposited stats file says "stable". PLAN.md
  fixes 2025-11-08, and L4 showed that the stats file's numbers are reproduced on it.
- **"Report cells per type beside hca_download_stats.json".** The cells per type are equal in all 23 types. The
  dataset counts differ, as L4 explained: the stats file counted the datasets of the cells at the row positions.
- **Step 2, mouse arm.** The deposited functions run unchanged (`load_type_mapping`, `ensure_cell_assignments`,
  `ensure_dge_matrix`, `phase_1a_format_inspection`, `phase_1b_full_parse`, `phase_1c_cd4_rescue`), with the
  module's path constants pointed into `data/revision/rv9/mca/`. Mirrored: `load_ortholog_table()` lines 134 to 140
  (its gene-order branch needs `human_qc.h5ad` at a tracked path) and the final filtering of `main()`, lines 698 to
  722. The tar was unpacked by this script with `tarfile`'s `filter="data"` before `ensure_dge_matrix()` was
  called, which then found the text file; the script's own `extractall` has no filter.
- **The counts gate of step 2** is a second pass over the same text file: every value of the file, and the
  values of the parsed matrix (the cells `phase_1b_full_parse` keeps × the genes it keeps). The gate is read on
  the parsed matrix; the whole file is reported beside it.
- **The cell-assignment table** is `MCA_CellAssignments.csv` of FigShare dataset 5435866, which the script's error
  message names. Its md5 equals the one in the FigShare record.
- **Check on the mouse arm (an addition).** The rebuilt arm has the cells per type, the excluded types and the
  CD4 rescue counts of the tracked `mca_download_stats.json`, all identical.
- **Step 3, the Tabula caches.** `scripts/01` downloads every cell of the six types and then subsamples. That
  pull does not fit the memory rule, so the cells are selected from obs first and only those are fetched, the way
  Gate 1 rebuilt the 35-type cells: the repository's `get_dataset_ids_for_collection`, `discover_cell_type_names`,
  `build_obs_value_filter` and `subsample_per_cell_type` run unchanged, obs is read with the same filter in the
  order `get_anndata` returns it, the selected cells are fetched by `soma_joinid` with all genes, and
  `filter_to_shared_orthologs` and `run_full_qc_pipeline` (scripts/02) run unchanged. The QC pipeline's plots go to
  `data/revision/rv9/phase1_qc/`. **The route is validated by its gate:** both tracked centroid tables are
  reproduced with a largest difference of 0.0.
- **Step 4.** `scripts/14` `main()` and `scripts/15` `main()` run unchanged, with the modules' path constants
  (`MCA_PATH`, `HCA_PATH`, `TABULA_HUMAN_PATH`, `TABULA_MOUSE_PATH`, `OUTPUT_DIR`) pointed into
  `data/revision/rv9/`. The `cd4_rescue` block in `scripts/14`'s own output is read by that script from the tracked
  stats file; this run's rescue counts are in step 2 and are the same.
- **Saved.** The corrected HCA centroids for all 23 types are in `rv9_hca_centroids_corrected.csv`; the cells are
  under `data/revision/rv9/replication/` and `phase1/`.

## RV11

- **Which file.** See the network table. The two Discover versions differ in schema version (7.0.0 and 7.1.0) and
  size; only the earlier one existed on 2026-04-05. That it is the file the deposited run read is confirmed by the
  reproduction: the "nothing" treatment gives the deposited obs/null to 1e-15 and every residual to 4e-14.
- **`step1_data_preparation()` is mirrored**, not called: it loads the whole file (X and raw) and copies it twice,
  and it chooses one treatment where PLAN.md asks for all three. The selection is computed from obs alone (the same
  row positions the script's chained subsetting gives) and only the 24,917 selected rows are read from the backed
  file. `step2_procrustes()` and `step3_residuals_and_ranking()` run unchanged, with the module's `OUT_DIR` pointed
  into `data/revision/rv11/` so that the CSV files they write do not land on tracked files.
- **Ortholog order.** The script builds its gene pairs by iterating over a Python set and sorting by human id. The
  human ids are unique, so the order does not depend on the set's iteration order.
- **"What X holds"** is read from 2,000 sampled cells (seed 42): the ratio expm1(X)/count within each cell. The
  statement that the sums look like a normalization over more genes than the file keeps is my reading, labelled as
  such in the results; the file does not say.
- **"One normalization over the script's ortholog set"** is `normalize_total(target_sum=1e4)` and `log1p` on the
  count matrix restricted to the 13,796 genes, as the script's own first branch would do.

## RV12

- **Loader replaced, `main()` unchanged.** `load_tissue_data()` reads a whole tissue with `scipy.io.mmread` (the lung
  file has 1.52 billion entries). The replacement streams the same file (pyarrow CSV reader on the gzip stream),
  tests every value, and keeps the entries of the nuclei that `main()` selects at its line 282. It hands `main()` a
  matrix of the file's full shape in which the other nuclei's rows are empty, so `main()`'s own filter picks the
  same rows. The stored values are float64, as `mmread` gives for a "real" header.
- **Working directory.** `main()` writes `data/centroids/pansci_16type_centroids.csv` by a relative path (line 560),
  which is a tracked file. The script therefore runs `main()` with the working directory set to
  `data/revision/rv12/run/` and with the module's input paths made absolute. The tracked file was not written; the
  rebuilt copy is under that folder and is byte-identical to it.
- **Sizes.** The 30 GB test uses the sizes GEO lists (stage `sizes`), read before the large files were complete.
- `DATA_SOURCES.md` line 19 gives `pansci.h5ad` as the required path (L4 noted it); the files used are the ones
  the script reads.

## RV10

- **Mirrored: `load_and_filter()` and `process_species()`** (lines 72 to 171). As written they bring every matching
  cell of a file into memory before subsampling, with its raw matrix. The mirror computes the same masks from obs,
  makes the same draws from the same generator in the same order, and reads only the selected rows from the backed
  file. `filter_orthologs()` and the `cellwarp.procrustes` functions are called unchanged; `main()` lines 257 to 311
  and 320 to 328 are mirrored. **The mirror is validated by the result:** on all 15 files it gives the deposited
  obs/null to 1e-16 and every deposited residual to 3e-14.
- **"At or under 5 GB"** uses the downloader's own test, bytes / 1e9 > 5 skips. It leaves out two human files.
- **Inspection.** Every stored value of `X` and `raw.X` of every file was read (h5py, in blocks). "What `X` holds"
  comes from 1,000 sampled cells per file (seed 42), testing natural log, log 2 and log 10. The first inspection
  run tested natural log only; three mouse files did not fit, the test was extended and the inspection rerun
  (`RV10_FORCE=1`), overwriting its own part files. The counts results did not change.
- **Corrected run.** Counts come from `raw.X` for the 14 files whose `X` is not counts and from `X` for the
  duodenum file, which has no raw matrix. In all 14, `raw.X` has the same genes in the same order as `X`, so the
  gene intersection across files is unchanged.
- **Step 4.** V8's `rerun()` and `fisher()` and 1b's `load_primary()`, `divergences()` and `rho_ci()` are imported
  and called. For pan-Census both arms are replaced, so the replication pair is pan-Census human against
  pan-Census mouse (Gate 1's plan describes this pair but could not compute it). The four-pair counts combine
  these values with the three pairs stored in `gate1_genespace_concordance_results.json`.
- **Interval for the alternative measures.** PLAN.md says "its interval". The Gate 1 table gives two (Fisher and
  bootstrap); both are reported. They agree for pan-Census in all five measures.
- The "context" column (the same measures on `X` as it comes) is an addition; no rule reads it.

## RV13

- `rv3_precision_vs_shift.py` is imported and its functions are called unchanged. A control rebuilds RV3's own
  value through them first (−0.33221, exact).
- **"At matched n where RV3 used matched n."** RV3 used matched n for pan-Census and left mouse lemur as deposited
  (the primary's 35-type residuals re-ranked among the shared types). RV13 does the same with the corrected
  residuals. The pan-Census types are unchanged, so the primary side of that column is RV3's.
- The two single-substitution values are an addition; no rule reads them.

## Other

- **Results file.** Tables were printed from the JSON files by commands in the log and pasted into the file; the
  RV8 tables were typed from the script's printed output. A closing check in the log rebuilds every table row
  from the JSON files and looks for it in the results file; all rows are found (one differs by bold markup only).
- **Files that changed in the clone outside `analysis/redteam/revision/` and `data/revision/`** (a `find` for
  anything modified since the session began): `.pytest_cache/v/cache/nodeids`, rewritten by the `pytest` runs the
  brief requires, and eight numba cache files under `.venv/…/scanpy/preprocessing/__pycache__/` and
  `.venv/…/fast_array_utils/stats/__pycache__/`, written by scanpy when its normalization first ran on the matrix
  types used here. All are git-ignored. Nothing else. `git diff 002baf5` outside `analysis/redteam/revision/` is
  empty, and within it `PLAN.md` shows 98 insertions and no deletion.
- **The command log.** `COMMANDS_brief5.log` did not exist before the PLAN commit; commands 1 to 20 were written
  into it from the session record straight after that commit. From command 21 on every command appends itself
  before it runs, through a helper kept outside the repository. Some entries are waits (`sleep`) between checks
  on background runs. Background commands carry their start time. `*.log` is git-ignored here; the log was added
  with `git add -f`, and `.gitignore` was not touched. The last entries (the final commit, the zip, the closing
  verification) were written into the log before they ran, so that the committed and the zipped log are complete.
- **Scratch.** The session's scratch folder holds the logging helper, the copy of `PLAN.md` used for the Step 0
  diff, a table-printing helper for the RV9 section and the drafts of the results sections.
- **Memory folder of the session tool.** Not written to in this session.
- **What the adviser may want to know that no item asked for.**
  - Both non-replications of the submitted text (Andrews; MCA × HCA) clear their nulls once the human cells are
    the labelled cells (RV8, RV9). The Mouse Cell Atlas arm itself did not change.
  - The within-human control moves from 0.728 to 0.275 (RV9).
  - Pan-Census moves by 0.0006 in obs/null although 14 of its 15 files were normalized twice in the deposited run;
    its per-type residuals do move (RV10).
  - The deposited pan-Census run read all 15 files: the downloader's 5 GB limit did not operate (RV10), as L4
    suspected.
  - In the corrected Andrews centroids ALB and APOA1 are high in every type, not only in hepatocytes (RV8).
  - RV13 returns to −0.40 from RV3's −0.33; either corrected column alone does that.
