# IMPLEMENTATION_NOTES_brief6.md

What was done differently from a literal reading of brief 6 or of PLAN.md, what was added, and what was stopped.
Session of 2026-11-20 in `~/cellwarpnext/cellwarp`, branch `plosone-revision`.

## Stopped items

- **RV16 stopped at stop point 4, because its reading rule as registered gave two answers. It has since been ruled
  (see the next bullet).** The rule is read on gene-standardized correlation. The 1b function `divergences()`
  standardizes each gene over the centroids it is handed, so the per-type distance of the primary pair (step 1)
  depends on the set of types passed in, and PLAN.md as registered did not fix that set.
  - Step 1 taken once on the primary's 35 types, the 14 common types then taken from it: human ρ = +0.596, Fisher
    interval [+0.060, +0.865]; mouse ρ = +0.244, [−0.360, +0.704]. This is the first branch.
  - Step 1 recomputed on the 14 common types of each comparison, as the 1b script and RV10 do: human ρ = +0.288,
    [−0.319, +0.727]; mouse ρ = +0.429, [−0.167, +0.795]. This is the second branch.
  - Both readings were computed for every comparison and are in `rv16_same_species_baseline.json` and in the
    results file. At the stop no branch was named. The script, the JSON and the section were committed with the
    stop recorded (`a83f38c`), so that the adviser had the numbers.
- **The ruling on RV16.** It came back the same day as amendment 1 to `PLAN.md`, written by the adviser after both
  sets of numbers were seen, and was committed alone (`8543951`): step 1 is computed on the types of the
  comparison (the 14 common types). Under it both intervals include zero, which is the second branch, and the
  amendment tightens that branch (both readings are reported with their intervals, the result is said to depend
  on the standardization set, and no statement is made that a shared ordering is absent).
  - As the ruling orders, nothing was rerun. The amendment was taken from the ruling as pasted (cached at
    `~/.claude/paste-cache/eba285edaffcb99f.txt`, lines 13 to 25) and appended with `sed`; a `diff` against the
    ruling is empty and the text above it is unchanged (14 insertions, no deletion).
  - The RV16 section of the results file was completed with the amendment, the order of events and the verdict
    (`7bb53d6`). Both sets of numbers are kept.
  - **The RV16 JSON was not regenerated.** It is the file written before the amendment: it holds both readings,
    the branch each gives and the record of the stop, and it names no branch. The branch as amended is stated in
    the results file only. The script's docstring likewise describes the rule as it stood when the script ran.
- **RV15 was run after RV16 stopped.** The brief says "stop and ask" where a rule gives two answers, and says
  "stop that item, report, carry on with the others" only for a failed gate. I stopped RV16 and carried on with
  RV15, because RV15 reads nothing from RV16 and its rule and gate were fixed before either ran. The question was
  put in the session's chat as soon as it arose, before RV15 started. The adviser's ruling says that this was
  right.
- Nothing else was stopped: Step 0 passed, both gates passed, and no run reached 20 GiB of resident memory (8.5 GiB
  at most; see RV15 for the macOS footprint figure, which reached 19.7 GiB).
- No existing file of this clone was edited, moved or deleted, apart from the one append to `PLAN.md` that the
  brief orders. One file outside it was rewritten by a `git status` of mine (see "Other").

## Step 0

- Brief 6 was compared with `STATE.md`, `RESULTS_brief3.md` (RV4), `LOOKUPS_brief3.md` (L1, L3a, L3b, L3c),
  `RESULTS_brief4.md` (RV5, RV6) and `RESULTS_brief5.md` (RV9, RV10): the tip `6ef2ed1`; 195 and 232; 25 of 35
  ribosomal drivers; the 32 animals or pools; `raw_sum` and `nnz` by `soma_joinid`; the 47, 46 and 47 types; the
  16,959-gene centroid sets; gene-standardized correlation as the measure whose interval excludes zero on all
  four pooled pairs. No disagreement was found.
- `PLAN.md` was not typed. The brief as pasted is cached at `~/.claude/paste-cache/4ac3c4917bd8f081.txt`; lines 32
  to 108 are the fenced "PLAN text" block and were appended with `sed` after the line "2026-11-20. Brief 6.
  Reading rules written by the adviser before any script below existed." A `diff` of the block against the brief
  is empty and the text above it is unchanged (80 insertions, no deletion). Commit `93820d5` holds `PLAN.md`
  alone; no script existed at that time.
- My project memory was not relied on for any fact; it was read only for the note on how to raise a ruling.

## Rules of conduct, as applied

- **Interpreter.** Every script runs as `.venv/bin/python -I -B` from the repository root.
- **One script and one JSON per test.** No helper module was added this time. Three table printers
  (`rv14_tables.py`, `rv16_tables.py`, `rv15_tables.py`) and two closing checkers live in the session's scratch
  folder; they read the JSON files and compute nothing.
- **Deposited code is imported, not copied, wherever it could be.** What is mirrored is listed per item below and
  in each script's docstring.
- **Order.** RV14, then RV16, then RV15, in running and in commits.
- **Network.** One use: Census 2025-11-08 obs of the 122,453 primary cells, read by `soma_joinid` (columns
  `soma_joinid`, `raw_sum`, `nnz`, `n_measured_vars`, `assay`, `donor_id`, `cell_type`, `dataset_id`), 22 s. The
  last four columns were read only to check each row against the Gate 1 file. Nothing else was read from the
  network.

## RV14

- **"Through the RV4 script."** `rv4_layer2_primary_gate.py` is imported and its `load_t3b()` and
  `project_gate1_cells()` are called unchanged. Its memory watchdog is not used, because on a stop it writes RV4's
  JSON; RV14 has its own.
- **What the gate compares, and how.** The six mean S, nine p-values with their counts of null values at or above
  the observed one, nine null means, 210 per-type S, the rank-1 driver and the five leading genes of each type, and
  the ribosomal count, against the "recomputed" values stored in `rv4_layer2_primary_gate.json`. "Equal" is tested
  as exactly equal, and every value is.
- **Detection rate.** PLAN.md defines it as the share of the analysed genes with a non-zero value. It is taken from
  the matrix itself: stored non-zeros of the cell's row over the 16,959 genes (the matrix holds no stored zero).
  Census `nnz` counts genes over everything the dataset measured (60,606 human; 17,943 or 21,025 mouse), so it
  is not the share of the analysed genes; it was read as rule 5 of the brief foresees and is used only in an
  addition (below).
- **Total count** is Census `raw_sum`, over all measured genes, as PLAN.md says. It is a UMI count for some
  assays and a read count for others (L3a); the results file gives its range per species and assay.
- **Donor group** is the pair (donor, assay). For mouse the donor is the animal or pool: `animal()` is mirrored
  from the command that produced L1 and L3a (`COMMANDS_brief3.log`, command 50, lines 668 to 675).
- **A** is fitted by least squares with an intercept, per type and species, on all cells of the type. **C** is
  taken literally as "B, then A": the group-centred coordinates of the kept cells are regressed, with an
  intercept, on the two covariates as they are (not centred on the group). The joint regression on donor group
  and covariates, in which the covariates are centred on the group too, is a different estimator; it is run as an
  addition and gives the same branches.
- **The adjusted coordinates go through the deposited functions unchanged.** The deposited covariance divides by
  n − 1; no degrees of freedom are subtracted for the regression or for the group means. S depends on the
  eigenvectors only and is unaffected; CPC1 is the leading eigenvector of n_h·cov_h + n_m·cov_m as deposited.
- **The joint PCA space and the rotation are the deposited ones in every version.** The adjustments are made
  within type and species and are not allowed to move the centroids.
- **Which null.** The rules are read on the label shuffle, the script's permutation null for the mean S before and
  after rotation, as RV4's gate was. The random-rotation null is reported beside it and gives the same decisions.
- **"Exceeds its null at p < 0.05"** is implemented as p < 0.05 and S above the null mean.
- **Ribosomal** is RV4's classifier (`^(RPL|RPS|Rpl|Rps)\d` on the human symbol).
- **Additions, none read by a rule:** the random-rotation p; the share of within-type variance each adjustment
  removes; the cross-table of driver changes and the count of types with at least three ribosomal genes among the
  five leading loadings; the joint-regression variant of C; versions A and C with the detection rate from Census
  `nnz`; a check of every version's scatter matrix against the closed form RV15 uses (relative difference at
  most 8e-13).
- **The analysis stage ran three times.** The second run added the closed-form check, the joint variant and the
  driver cross-table; the third added the top-five count. The gate line, the six lines of values and the three
  rule lines that the first and the last run print are identical (a `diff` in the log; the first run's log is kept
  as `data/revision/rv14/logs/analyze_first_run.log`).

## RV16

- **Imported and called unchanged:** `load_primary`, `divergences`, `rho_ci` (1b); `boot_interval` and `load_v8`
  (`rv3_precision_vs_shift.py`); `fisher` (V8). The Fisher and bootstrap intervals are therefore the ones RV3 and
  RV13 used (z = 1.959964; 10,000 resamples, `default_rng(42)`, a fresh generator for each statistic). `rho_ci`
  with 10,000 resamples is reported beside them and agrees to three decimals in all 80 statistics.
- **Type order** is alphabetical. It affects only which types a given bootstrap resample draws.
- **The Mouse Cell Atlas centroids** were not saved by RV9. They are computed here from the arm RV9 rebuilt
  (`data/revision/rv9/replication/mca_t1a.h5ad`) with `cellwarp.procrustes.compute_centroids`, the call
  `scripts/14` makes, and written to `data/revision/rv16/mca_centroids_rv9.csv` (not tracked; sha256 in the JSON).
  That arm holds zero for 2,306 genes in every centroid; the context pair is given on all 16,959 genes, as PLAN.md
  states the gene space, and again on the other 14,653 as an addition.
- **Control (an addition).** The three cross-atlas blocks of the stored 1b result are rebuilt through the same
  functions and equal the stored JSON in every value.
- **The two readings of step 1** are described under "Stopped items". The script computes both for every
  comparison, evaluates the rule under each, and records the stop when they differ.
- **Run twice.** The second run added the Spearman correlation between the two primary vectors and the explicit
  "stopped" entry; no other value changed.

## RV15

- **The deposit's scripts are imported from the RV5 mirror, not from the basal-ganglia repository.** The mirror's
  copies are byte-identical to the repository's (sha256 of the three files used, checked in every run). Importing
  them where they lie in the mirror also makes their own paths point at the mirror's data.
- **`layer2_covariance.py`: `main()` is mirrored, lines 57 to 163**, because it cannot be called (it writes its
  result into the mirror) and because the addition has to sit inside its pass-2 loop. `build_basis()`, the
  `bg_common` helpers, the paths and the chunk size are imported. The mirrored statements keep the deposit's
  per-(species, type) sums exactly as the deposit forms them; the addition is a second set of sums beside them.
- **One streaming run per pair, each with its own pass 1,** as the deposit's script does it, so that each run is
  the deposit's run plus the addition. Pass 1 is therefore read three times.
- **`layer2_analyze.py`: `analyze_scheme()` is called unchanged for every version.** A version is handed to it as
  Σz = 0, Σzz′ = the version's scatter matrix, n = the nuclei entering, so that it forms scatter/(n − 1) and the
  n-weighted CPC exactly as for the unadjusted data; no degrees of freedom are subtracted for the regression or
  the donor means. Its lines 104 to 133 are mirrored only to keep the per-type S, and each call asserts equality
  with what `analyze_scheme()` returns.
- **What the gate compares.** PLAN.md's statistics as RV6 stored them: mean S, its null mean and p at k = 1, 3, 5
  before and after rotation, both weightings, three pairs, and the rank-1 driver of each type; with them the
  retained dimension, the nuclei per type, the 20 leading genes and the driver classes. "Equal" is tested as
  exactly equal, and all are. RV6 stored no per-type S; in their place the arrays of each streaming run are
  compared with the arrays RV6's run saved, and are bit-for-bit the same.
- **One quantity was taken out of the gate after a test.** My first version of the gate also required the CPC1
  variance fractions per type to equal RV6's JSON exactly. In a test on the first pair that comparison failed by
  8e-17 while everything else was equal. The cause is in how RV6's JSON came by those numbers (read back from the
  deposit's CSV with pandas' default number parser, which is not exact in the last bit): against the same CSV read
  with round-trip precision the difference is 0.0. The variance fraction is not among the statistics PLAN.md
  lists, so it is reported beside the gate and not in it. If the adviser reads the gate as covering every number
  RV6 stored, this is the one difference, 9.7e-17 at most, with that cause.
- **The covariates are shifted by constants** (0.2 and 4.0) before the sums are formed, for numerical conditioning.
  The intercept (in A and C) and the donor means (in B and C) absorb any constant shift.
- **The bases and rotations are those of the full type sets** in every version; under B and C the types that are
  dropped leave the comparison but the basis is not refitted.
- **"Exceeds its null at p < 0.05"** is implemented as p < 0.05 and S above the null mean, as in RV14.
- **The ribosomal count** uses the deposit's own classifier (`classify`: prefixes RPL, RPS, MRPL, MRPS and eight
  named genes), which is the one RV6's driver classes come from. RV14 uses RV4's pattern for the primary pair.
- **Checks on the addition:** the per-donor sums against the deposit's sums; the closed forms against explicit
  regression and centring on the kept coordinates of two types per pair (the two smallest types that B and C
  keep). Both are in the JSON (`checks_no_rule`).
- **A test before the full analysis.** While the second and third streaming runs were going, the analysis stage was
  run once on the first pair alone through a scratch driver that sends its output to the scratch folder. That is
  where the variance-fraction difference was found.
- **The script was edited while streaming runs were in progress,** in its analysis stage only (the gate, as just
  described, and one output string). The streaming stage's code was last changed before the first streaming run
  started, so the three runs executed the same streaming code.
- **Memory.** The watchdog reads the maximum resident set size, the figure `/usr/bin/time -l` reports and the one
  briefs 3 to 5 used: 8.5 GiB at most. macOS also reports a "peak memory footprint", which for the streaming runs
  was 19.7 GiB, 19.7 GiB and 14.2 GiB. `vmmap` on a running stream showed where the difference lies: freed blocks
  still held by the allocator ("MALLOC_LARGE (empty)", 11.6G, of which 9.1G swapped). The same pass 1 runs in the
  deposit's own script, so RV6's runs will have behaved the same way; their footprint was not recorded. I did not
  stop the runs: the rule names resident memory, the footprint itself stayed under 20 GiB, and the runs kept
  RV6's pace (333 s against RV6's 340 s for the first pair). If the adviser wants the rule read on the footprint,
  the margin was 0.3 GiB.

## Other

- **Results file.** Tables were printed from the JSON files by the scratch printers and pasted; the smaller ones
  were typed from the same output. Two closing checks are in the log: 127 table rows rebuilt from the three JSON
  files are all found in the file, and its quoted lines (63 at the first close, 74 with the amendment) are all
  lines of `PLAN.md`. Both checks were run again after the RV16 section was completed. One figure in prose was
  wrong in the RV14 commit and is corrected in the last commit: C after rotation at k = 5 is 0.227 (0.2275 in the
  tables), where the RV14 verdict line had 0.228.
- **Files that changed in the clone outside `analysis/redteam/revision/` and `data/revision/`** (a `find` for
  anything modified since the session began): `.pytest_cache/v/cache/nodeids`, rewritten by the `pytest` runs the
  brief requires. Nothing else. `git diff 6ef2ed1` outside `analysis/redteam/revision/` is empty.
- **Two things outside this clone were touched by a `git status` of mine, and should not have been.** To confirm
  that the basal-ganglia repository and the other clone (`~/cellwarp`) were unchanged I ran `git status` in each
  without `--no-optional-locks`.
  - In `~/cellwarp` this rewrote `.git/index` (git refreshes the cached file times when it can). No tracked file,
    ref, object or working-tree file changed; the clone is clean on `plosone` at `adc9e09`, as before. The index
    file's bytes did change, which is against the letter of ground rule 1.
  - In the basal-ganglia repository no file changed (`.git/index` still carries its August date); only the
    modification time of the `.git` directory moved, from a lock file created and removed. It is clean at
    `bf562d2`.
  - Both were read once more at the first close of the session, with `git --no-optional-locks`. With the ruling
    the adviser asked that no git command be run in `~/cellwarp` for the rest of this work. None has been run
    there since, and none in the basal-ganglia repository either.
- **New data, all under `data/revision/`:** `rv14/` (the Census obs of the primary cells, two CSV files of 6 MB,
  and logs), `rv15/` (the three files of sums, 157 MB, the run records and logs), `rv16/` (the Mouse Cell Atlas
  centroids, 4.6 MB, and a log). Nothing was downloaded apart from the Census obs.
- **The command log.** `COMMANDS_brief6.log` did not exist before the PLAN commit; commands 1 to 15 were written
  into it from the session record straight after that commit. From command 16 on every command appends itself
  before it runs, through a helper kept outside the repository. Some shell commands did not go through the
  helper: one edit of the RV14 script and three appends to the results file by here-document, the here-documents
  that wrote the scratch printers and checkers, one correction of a scratch printer, a background wait for the
  first streaming run, and read-only looks at logs and at the outputs of background runs. Each is recorded in the
  log as a NOTE line, at the next entry or in the list at its end. Background commands carry their start time.
  `*.log` is git-ignored here; the log was added with `git add -f`, and `.gitignore` was not touched. The last
  entries (the final commit, the zip, the closing verification) were written into the log before they ran.
  - **The log has two closes.** Entries 63 to 65 closed the session with RV16 stopped. The ruling reopened it:
    entries 66 to 68 (the amendment and its commit) were run before anything was added to the log, so that
    `PLAN.md` was the only changed file at that commit, and were written in from the session record; the entries
    after them go through the helper again, and the last three were again written in before they ran.
- **The zip was built twice,** at the first close and again after the ruling. The second replaces the first under
  the same name in `~/Downloads`; before it was replaced the first was checked to be the file this session had
  written (sha256 `b787fd5a…576255ab`).
- **The chat summary of the first close** was, at the user's request, written to a file in the scratch folder and
  shown in Finder. That file is outside the repository.
- **Scratch.** The session's scratch folder holds the logging helper and its counter, the copies of `PLAN.md` used
  for the two append checks, the three table printers, the two closing checkers, the one-pair test driver and its
  output, the RV15 rule text and the amendment as taken from `PLAN.md`, and the send-back texts.
- **Memory folder of the session tool.** One note was added at the first close, on reading other repositories with
  `git --no-optional-locks`. After the ruling it was brought up to date with the adviser's request (no git
  command in `~/cellwarp`), and the note on how to raise a ruling was given one addition (that carrying on with
  an independent item after a stop was confirmed as right).
- **What the adviser may want to know that no item asked for.**
  - RV14: the ribosomal count under B is 13, below the rule's threshold of 18, and the rule reads A and C only.
    Dropping the small donor groups alone takes the unadjusted count from 25 to 20, and the rank-1 gene itself is
    the same as in the unadjusted run in only 7, 5 and 4 of 35 types under A, B and C.
  - RV14: before rotation, k = 1 exceeds its null under A and under C, where it does not in the unadjusted run.
  - RV15: every one of the 108 tests of the three versions is at the permutation floor, and under A the margin of
    S over its null grows although S itself falls.
  - RV15: in the basal ganglia the two covariates are nearly one variable (Spearman 0.99 across nuclei).
  - RV16: on the rule's measure the two mouse atlases (Sun2023, PanSci) are about as far from each other as the
    two species are in the primary pair; the two human atlases are much closer.
