# IMPLEMENTATION_NOTES.md: brief 3

What was done differently from a literal reading of the brief or of PLAN.md, what was added, and what
was stopped. Session of 2026-11-19 in `~/cellwarpnext/cellwarp`, branch `plosone-revision`.

## Stopped items

None. No stop point of the brief was reached: Step 0 passed, both reproduction gates passed (RV2 step
1, RV3 step 1), RV1 found no overlap, RV4 stayed at 3.1 GiB and passed its gate, and nothing needed an
edit to an existing file, a download beyond the Census reads, or a departure from PLAN.md.

## Step 0

- Brief 3 and `STATE.md` were compared on every path, commit, count and tool the brief names. No
  disagreement was found.
- `git bundle verify` on `cellwarp_all_refs.bundle`: "is okay", 11 refs, complete history; its SHA-256
  equals the one in `MANIFEST.txt`.
- `PLAN.md` was not typed. The brief as pasted into the session is cached by the session tool at
  `~/.claude/paste-cache/273e0317bb1fdad3.txt`; lines 33 to 157 of that file are the fenced "PLAN text"
  block and were written into `PLAN.md` with `sed`, after a first line "2026-11-19. Reading rules
  written by the adviser before any script below existed." A `diff` of the block against the brief is
  empty. Commit `677dbb4` holds `PLAN.md` alone.

## The command log

- `COMMANDS_brief3.log` did not exist before the branch did. Commands 1 to 10 were written into it
  from the session record immediately after the PLAN commit and carry no clock time. From command 11
  on, every command appended itself to the log before it ran.
- Files read with the session's file-read tool are not shell commands; the ones read before the log
  existed are listed in it as `# READ` lines. Later reads of repository files through that tool are
  not listed one by one: the deposited scripts `33_cellhint_replication.py`, `markernull.py`,
  `cross_reference_analysis.py`, `t3b_ellipsoid_alignment.py`, `gate2/prep4_cellhint.py`, the deposited
  `cellhint_inventory.json`, and the background-task output files of the RV2 and RV4 runs.
- **`*.log` is git-ignored in this repository.** The log was added with `git add -f`. `.gitignore`
  was not touched.
- In command 25 a scratch file `analysis/redteam/revision/.rv1_time.txt` was written and removed
  again in the same command (it held the `/usr/bin/time` output). It was this session's own file.

## Files outside `analysis/redteam/revision/`

- None was created, edited, moved or deleted. A `find` for files changed during the session (command
  28) showed one: `.pytest_cache/v/cache/nodeids`, rewritten by the `pytest` run the brief requires.
- The four scripts import deposited modules. RV2, RV3 and RV4 set `sys.dont_write_bytecode` and
  `PYTHONDONTWRITEBYTECODE` so that no `__pycache__` appears beside those modules. RV1 was written
  before that was added; it loads `scripts/33_cellhint_replication.py`, whose `.pyc` already existed
  from September and was not rewritten.
- Deposited modules run code at import. `scripts/test_lineage_stratified_permutation.py` and
  `scripts/t3b_ellipsoid_alignment.py` call `mkdir(exist_ok=True)` on their output folders; both folders
  exist and are tracked, so nothing changed. `analysis/cross_reference/cross_reference_analysis.py` has
  no main guard and rewrites its outputs when imported, so RV3 mirrors its definition instead of
  importing it, and checks the mirror cell by cell against the deposited table.
- Read-only use of places outside the clone: `~/Downloads/revision_discovery_for_adviser/`
  (`STATE.md`, `line_crosswalk.csv`), `~/Downloads/cellwarp_backup_2026-11-19/`, the paste cache named
  above, and `~/cellwarp_plans/cellwarp-basal-ganglia/` (L3 b and e).

## Network

Census 2025-11-08 only, through `cellxgene_census.open_soma(census_version="2025-11-08")`:

| Where | What was read |
|---|---|
| command 22 (connectivity check for RV1) | the `datasets` table and the `summary` table |
| RV1 script (run twice) | `datasets`, `summary`; obs columns `soma_joinid`, `dataset_id`, `donor_id`, `sex`, `tissue`, `assay` for the nine CellHint datasets, the Tabula Sapiens dataset and the three excluded CellHint datasets |
| L1 | `datasets`; the same six obs columns for the Tabula Sapiens dataset and the two Tabula Muris Senis datasets |
| L3 (a) | obs columns `soma_joinid`, `raw_sum`, `nnz`, `n_measured_vars` for 1,000 human and 1,000 mouse cells |

No expression data and no file was downloaded.

## RV1

- **Whose cells.** The manuscript's run saved no cells. The cells tested are the Gate 2 rebuild's,
  which reproduces all 22 deposited centroids to 4.4e-16 and takes its dataset list from the script by
  import. PLAN.md step 5 ("if the two selected different datasets") therefore did not branch.
- **"Cells used" at four levels.** PLAN.md says "the CellHint cells used". The test is reported for
  the 297,514 cells behind the deposited centroids, for the 250,435 of them in the 15 matched types,
  for the 324,447 selected before QC, and for all 3,226,012 cells of the nine datasets. All four give
  the same answer.
- **Addition, labelled "control" everywhere: the donor test on the three excluded CellHint datasets.**
  It is not in PLAN.md and no rule reads it. Reason: an empty donor intersection is only informative if
  Tabula Sapiens cells inside a CellHint dataset would keep their donor labels. The control shows they
  do (seven TSP donors found in the three excluded datasets). The read used the same obs columns as
  the main test, on three dataset ids that the script itself names.
- **A second pass with normalised labels** (case-folded, letters and digits only) was added to the
  donor test to catch trivial spelling variants. It found nothing.
- **The cell test is empty by construction.** `soma_joinid` is a row id of the Census obs table and
  every row belongs to one dataset, so two datasets cannot share one. The test was run as written and
  this limit is stated beside the result. Columns that could bear on one cell deposited twice
  (`is_primary_data`, `observation_joinid`) were outside the reads the brief allowed and were not read.

## RV2

- `markernull.run_null` returns obs/null and p but not the null. The script's `null_run` makes the
  same two calls and keeps the null; it is asserted equal to `run_null` on two partitions before use.
- The 40 runs are spread over 8 processes. Each run builds its own `RandomState(42)`, as the
  deposited script does, so the numbers do not depend on the number of processes; all 20 deposited runs
  are reproduced to 2.2e-16 in obs/null and exactly in p.
- K = 1 is the same partition under both linkages and appears in both tables.
- The gate was applied to p against both the printed table value and the full-precision value in
  `markernull_results.json`.
- Extra columns beyond PLAN.md: the exact permutation count where it fits a double, the null's median,
  mean, SD and 5th percentile, and the number of null draws equal to the observed distance (0 in every
  run).

## RV3

- The deposited definition is mirrored, not imported (see above). The mirror equals
  `master_ranking_table.csv` in every rank column, every presence count and `mean_rank_shift` (max
  |Δ| 0).
- "Both rankings come from the matched-n refits of V8" was implemented as: primary side = the primary
  re-fitted on the comparison's matched types (V8 JSON; for CellHint level 0 the deposited
  `harmonized_residuals_primary_level0.csv`, which V8's gate reproduces); replication side = the
  residual table V8 correlates against. V8 does not re-fit the replication side; those residuals already
  come from a fit on the matched types. In all four comparisons they are identical to the residuals the
  deposited table used.
- The pan-Census replication residuals are read from `replication_residuals.csv` as V8 does; the
  deposited script reads `ranking_comparison.csv`. The two columns are identical.
- The bootstrap uses `numpy.random.default_rng(42)`, the generator the red-team scripts use, with
  `scipy.stats.spearmanr` on each resample of the 20 types. No resample was undefined.
- **Sensitivity (step 3).** PLAN.md does not say how the inclusion rule carries to four columns. Both
  readings are reported: types in at least two of the four (n = 17), and the deposited 20 types (each
  has at least one of the four; n = 20). The same two with the deposited ranks are given as context.

## RV4

- **One function replaced.** The statistics are the deposited functions, imported. The cell loader
  (`project_cells`) is replaced because its inputs are not on this machine: the new one reads the Gate
  1 files and applies the same expression, `(X - pca.mean_) @ pca.components_.T` on float32 X, in
  blocks of 4,000 rows. The deposited function holds the whole dense matrix (about 13 GiB per species
  on this data). A 1,000-cell check in each species gives a block-size difference of exactly 0.
- **Which p-values the gate reads.** PLAN.md says "each with its permutation null and p". The script
  has one null that exists for all six mean S (label shuffle) and a second one for the three
  post-rotation values (random rotation). The gate is read on the six label-shuffle p-values; the three
  random-rotation p-values are computed and reported under the same criterion. All nine equal the
  deposited values, so the choice does not affect the outcome.
- **Not run:** the script's 6-type analysis (its cells are the phase-1 cells, which the Gate 1 files do
  not contain), `make_plots` and `save_outputs` (they write under `output/`).
- **Memory rule.** A thread inside the script reads the process's peak resident memory every 0.2 s and
  ends the run with exit status 3 above 20 GiB. Peak was 3.11 GiB.
- numpy printed "divide by zero / overflow / invalid value encountered in det". These are spurious
  floating-point flags from LAPACK on this platform; the deposited `markernull.py` silences the same
  message. The affected calls are `np.linalg.det` of the rotation (printed +1.0000) and of the random
  orthogonal matrices; all results equal the deposit.

## Lookups

- The lookups were run as inline commands and are in the log in full. No script was added for them, so
  the folder holds the four scripts the brief lists.
- Six CSVs beyond the three `l2_*.csv` were added because the per-type tables are too long for the
  lookup file: `l3a_primary_cells_per_type.csv`, `l3a_primary_cells_by_type_donor.csv`,
  `l3b_basal_ganglia_nuclei_per_type.csv`, `l3b_basal_ganglia_nuclei_by_type_donor.csv`,
  `l3b_basal_ganglia_transform_check.csv`, `l3c_centroid_sets_cells_per_type.csv`.
- **L1, "every ref".** Searched: the tree of each of the eight distinct commits behind the five
  branches, three remote-tracking refs and three tags. `483152` was searched as a whole number (not
  preceded or followed by a digit or a decimal point), because as a bare substring it also occurs inside
  long decimals in data files. "Near" for `v1.0` and "Tabula" was taken as within two lines.
- **L2, `l2_s13_family_headroom.csv`.** `floor(0.05 / raw p)` is computed exactly on the printed value.
  A second column gives the largest k with k × p strictly below 0.05, because the two differ when
  0.05 / p is a whole number (p = 0.0001 gives 500 and 499). Rows whose raw p is printed as a bound, a
  range or "best of" are marked; the number used for each is in the file.
- **L2, `l2_reported_not_inventoried.csv`.** A p-value was counted as printed when the text has "p", an
  operator and a number. 107 such places were found. Matching to S13 was automatic where the printed p
  agrees with an S13 raw p at the printed precision and the S13 value stands in the surrounding text;
  the other 83 were decided by reading, and those decisions are the table `R` in the logged command.
  Values printed without "p" (for example "0.089 post-rotation") are mentioned in the row of the
  p-value they accompany. The five S10 Table rows the brief names were added at the end and are marked
  as table rows.
- **L3 (a), Census `raw_sum` and `nnz`.** Tried on 1,000 cells per species as the brief asks; no full
  read was made.
- **L3 (b).** The brief expected the mirror to be identified as log1p CP10K. By row sums it is. The
  level structure within nuclei shows that the deposit's values, and so the mirror's, are a second log
  transform of renormalised log(1 + CPM). This was checked on 6,600 nuclei (300 per donor) and is
  reported in `LOOKUPS_brief3.md`. No basal-ganglia analysis was rerun and no count matrix was written.
- **L3 (d), (e).** No pan-Census file was downloaded and no basal-ganglia Layer 2 run was repeated;
  both answers are from code and logs.

## Delegated reading pass (L2)

- Rows 1 to 37 of `l2_postsubmission_tests.csv` (Gate 1 to Gate 3) were drafted by a subagent of this
  session. It was started with written rules: read-only, no network, no state-changing git command,
  standard-library Python only, one output file. It read the three plans, the six results files, the
  notes, `MANUSCRIPT_CORRECTIONS.md` and the JSONs, and wrote `l2_postsubmission_tests_draft.csv`.
- The draft was checked here before use: every `plan_line` against an independent `grep` of the plan
  headings; every script and JSON path for existence; every JSON path cited as a source for
  resolution (all resolve; 311 cited values were matched in the row text by rounding, the rest are
  printed at full precision or described in bulk); `corrections_rows` against the "test(s)" column of
  all 29 rows of `MANUSCRIPT_CORRECTIONS.md` (identical); and the p-value counts against an independent
  count of p-value fields in the 54 JSONs (equal for 1f, V1, V5, G1, G3, G4 and both A4 rows; for R5
  the JSON has 48 fields, of which 2 restate R5b's contrast p-values, leaving its 6 + 40; for R3 the
  two counts are not comparable, because it also counts the p-values inside a CSV table embedded in the
  JSON). Four rows were read in full.
- The draft was then renamed to `l2_postsubmission_tests.csv` and the 48 brief 3 rows were appended.
  Rows 1 to 37 are byte for byte the draft (its sha256 begins `0479c95fc95784ad`). The rename is of a
  file this session created.
- The subagent's 38 shell commands are at the end of `COMMANDS_brief3.log` as S1 to S38, appended by
  the subagent itself from its own record. They ran in parallel with entries 44 to 85.
- Its judgement calls, as it reported them and as kept:
  - one row per test as the plans name it, with C1 split into C1a and C1b and R5 into R5a, R5b, R5c;
  - three rows beyond the G, C and R tests (A4, A7, the Gate 3 re-run of A4), because the record gives
    them a verdict or p-values;
  - "yields one p-value for one hypothesis" is "no" for every one of the 37, including 1b, whose only
    p-value is the deposit's own and is quoted, not computed; tests whose parts each have one p-value
    (V1, 1f, V5, R5b, G3, G4, R5c) were not split, and the parts are in `all_p_values` and `notes`;
  - for R3, 748 is 940 stored p-value entries less 192 exact restatements; further entries repeat the
    same baseline statistics, so the number of distinct tests is lower;
  - six quoted verdicts run to 31 to 33 words against a 30-word target.

## Other

- The session's own memory notes (the tool's `memory/` folder for this clone) were not updated,
  because rule 2 allows new files only in this folder. They still describe the state before brief 1.
- Commands that could not log themselves are recorded in the log as notes or as entries written
  beforehand: the background wait for the draft file (entry 84) and the append of that entry; a size
  and checksum read of the log before the subagent appended to it; the subagent's eight appends and its
  checks; the note block itself; and the last three entries (the final commit, the zip and the closing
  verification), which were written into the log before they were run, so that the committed log and
  the zipped log are complete and identical.
- The RV3 section of `RESULTS_brief3.md` as committed in `c3774d8` had three p-values rounded by hand
  one unit off in the last digit (0.540 for 0.539, 0.155 for 0.154, 0.15240 for 0.15242). They were
  found by a check of the results file against the JSONs and corrected in the final commit. No ρ,
  interval or verdict was affected.
