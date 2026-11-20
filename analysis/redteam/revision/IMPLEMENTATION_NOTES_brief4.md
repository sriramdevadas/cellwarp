# IMPLEMENTATION_NOTES_brief4.md

What was done differently from a literal reading of brief 4 or of PLAN.md, what was added, and what was stopped.
Session of 2026-11-19 in `~/cellwarpnext/cellwarp`, branch `plosone-revision`.

## Stopped items

- **RV5 stopped once, at its gate, and resumed on the adviser's ruling.** Condition (i) as registered gave two answers
  (next section). Nothing else ran until the ruling arrived.
- No other stop point was reached. Step 0 passed. After amendment 1 the RV5 gate passed, so RV6 and RV7 ran.
- Nothing needed an edit to an existing file other than the two appends to `PLAN.md` that the brief and the ruling
  order, a download of expression data, or a departure from PLAN.md as amended.

## The stop at the RV5 gate, and amendment 1

- **What happened.** All RV5 stages ran under the gate as registered. Condition (i) reads "every stored value inverts
  to within 0.001 of an integer". Read as a relative deviation (the measure `LOOKUPS_brief3.md` L3(b) reported), every
  nucleus passes. Read as an absolute deviation, 59.03% pass, because float32 storage cannot resolve large counts to
  0.001. PLAN.md says a failed gate stops RV6 and RV7.
- **What I did.** I did not choose a reading. I put the question to the user in a dialog; the user declined the dialog,
  and the session stopped with the two readings and their numbers stated in chat. On request that text was written to a
  scratch folder for the user to pass on.
- **The ruling.** The user pasted the adviser's ruling at 18:36: neither reading; condition (i) is replaced by a dated
  amendment. Lines 12 to 28 of the cached paste (`~/.claude/paste-cache/578064a2096bbb53.txt`) were appended to
  `PLAN.md` with `sed` after one blank line, checked with `diff` against the paste, and committed alone as `4e783e3`
  at 18:37:41, before anything else ran.
- **State at the time of the amendment.** No RV6 or RV7 result existed.
  - `rv6_bg_quoted_numbers.py` and `rv7_bg_harmonized_concordance.py` had been written, neither had been run.
  - The only RV6 code executed was a dry test of its collector on the two columns that already existed (the deposit
    and the Gate 3 mirror), to check that it reproduces Gate 3's JSON. One rounding flaw in four of its "holds as
    worded" tests was fixed after that dry test, still before any RV6 run.
  - The RV5 mirror had been built, with no nucleus dropped (the relative reading drops none). The amended gate drops
    none either, so the mirror did not need rebuilding and was not rebuilt.
- **After the amendment.** A new stage `verify` reads the finished counts file back in full for condition (i-b). The
  gate stage was rerun (`RV5_FORCE=1`) with the amended conditions added; it still reports both readings of the
  registered condition (i). The recovery pass, the counts file, the mirror and the build check were not rerun.

## The adviser's instruction of 2026-11-19 on L4

Recorded here as the ruling asks. It arrived in the same paste as amendment 1 (lines 31 to 55 of the cached paste).

> L4: three added checks and two rules of conduct. All report-only. Record this instruction in
> IMPLEMENTATION_NOTES_brief4.md as the adviser's of 2026-11-19.
>
> 4. Verify the subagent's draft yourself before any of it enters LOOKUPS_brief4.md: check each code
>    quotation against the file and each number against its source, and mark every row verified or
>    not verified. Keep its "cannot tell" labels where you cannot do better.
>
> 5. Added checks. Network reads allowed for these only: Census obs and datasets tables (no
>    expression), census_version "2025-11-08"; HTTP HEAD requests for file sizes. No expression
>    download.
>    a. Andrews and HCA cell selection. For each of the six Andrews labels and for three HCA types
>       (hepatocyte, B cell, endothelial cell), run the script's own get_obs call with soma_joinid
>       added to the columns. Report whether obs_df.index equals soma_joinid. Apply the script's own
>       later filters (and, for HCA, its sampling with its seed) to get the index values it would
>       have passed as obs_coords. Read obs for the cells with those soma_joinid values and tabulate
>       their actual cell_type, tissue_general and dataset_id against the requested label. Compare
>       the per-label cell counts with andrews_download_stats.json and hca_download_stats.json.
>    b. Integer check on the pre-normalization matrices already on disk
>       (data/redteam_gate1/ckpt, data/redteam_gate1/tms/ckpt, data/redteam_gate2/cellhint/*.npz,
>       data/redteam_gate2/sun2023/extracted): share of non-integer stored values and the maximum,
>       by assay where the file allows.
>    c. Pan-Census: one row per dataset with what its curation record says about X and about where
>       the raw counts are, and the size of its h5ad (HEAD request), marked against the 5 GB limit
>       at which 02d_download_h5ad.py skips a file.
>
> 6. Fix nothing and rerun nothing for the flagged datasets (pan-Census, Andrews, HCA and MCA, mouse
>    lemur). They go to the next brief, with rules fixed first.

## Step 0

- Brief 4 was compared with `STATE.md`, `LOOKUPS_brief3.md` L3(b) and `RESULTS_brief3.md` on every path, commit,
  count and tool it names. No disagreement was found.
- `PLAN.md` was not typed. The brief as pasted is cached at `~/.claude/paste-cache/7bcaa86bd739fd06.txt`; lines 37 to
  101 are the fenced "PLAN text" block and were appended with `sed` after the line "2026-11-19. Brief 4. Reading rules
  written by the adviser before any script below existed." A `diff` of the block against the brief is empty, and the
  brief 3 text above it is unchanged. Commit `11b1ca7` holds `PLAN.md` alone.

## The command log

- `COMMANDS_brief4.log` did not exist before the PLAN commit. Commands 1 to 8 were written into it from the session
  record straight after that commit and carry no clock time. From command 9 on, every command appends itself before it
  runs, through a helper kept outside the repository (it reads the command from a here-document, appends it with a
  number and the time, and evals it from the clone root).
- A few shell commands were not run through the helper. They are listed in a note near the end of the log: the
  appends of note blocks and of two prose sections with `cat`; the creation and three small edits of the quotation
  checker before it was copied into this folder as `l4_check_draft_citations.py`; and one read-back of file tails.
- Files read or written with the session's file tools are not shell commands. Reads before the log existed are listed
  in it as `# READ` lines; later reads of repository files are not listed one by one.
- `*.log` is git-ignored in this repository. The log and the RV6 run logs were added with `git add -f`. `.gitignore`
  was not touched.
- One long-running command was started in the background three times (the RV5 stages, the RV5 read-back, the RV6 run)
  and one lookup once (L4 check a). Their log entries carry the start time.

## Files and places outside `analysis/redteam/revision/`

- **Repository.** No existing file was edited, moved or deleted, apart from the two appends to `PLAN.md`. New data is
  only under `data/revision/` (git-ignored).
- **The basal-ganglia repository was only read.** Its scripts ran as byte-identical copies inside mirrors under
  `data/revision/`; nothing was written to it. One `git status` there at 17:18, run without `--no-optional-locks`,
  changed the modification time of its `.git` directory; `.git/index` is unchanged (still dated 23 August) and the
  working tree is clean. Later git commands there used `--no-optional-locks`.
- **Files that changed in the clone outside the two revision folders** (a `find` for anything modified since the
  session began): `.pytest_cache/v/cache/nodeids`, rewritten by the `pytest` runs the brief requires, and three numba
  cache files under `.venv/…/scanpy/preprocessing/__pycache__/`, written by scanpy the first time its
  `normalize_total` ran on a sparse matrix here. Both locations are git-ignored. Nothing else.
- **Scratch.** The session's scratch folder holds the logging helper, a 40,000-nucleus dry run of the RV5 script
  (`RV5_TEST_ROWS`, `RV5_TEST_DIR`), the copy of `PLAN.md` used for the Step 0 diff, the subagent's draft files and the
  terminal text written for the user.
- **Imports of existing modules.** RV6 imports `gate3/r3_transform_policy.py`; RV7 imports
  `gate2/g2_cross_arm_concordance.py` and `gate2/c3_distinctiveness_control.py`, which in turn load Gate 1 scripts; L4
  check a loads `scripts/31_andrews_replication.py` and `scripts/13_t1a_hca_download.py` for their constants. All set
  `sys.dont_write_bytecode`, so no `__pycache__` was written beside them. None has code that runs at import beyond
  definitions and reads.

## Network

| Where | What was read |
|---|---|
| L4, pan-Census (allowed by the brief) | 30 CELLxGENE Discover curation records (metadata JSON): for each of the 15 datasets, the record of the dataset version named in the manifest and the dataset's current record |
| L4 check c (allowed by the ruling) | 15 HTTP HEAD requests to `datasets.cellxgene.cziscience.com/<dataset_version_id>.h5ad` |
| L4 check b (allowed by the ruling) | Census 2025-11-08 obs, columns `soma_joinid`, `assay`, `dataset_id`, `is_primary_data`, for the 324,447 CellHint cells on disk |
| L4 check a (allowed by the ruling) | Census 2025-11-08 `datasets` table and obs (the two scripts' own `get_obs` calls with `soma_joinid` added, and obs for the index values they pass) |

No expression data and no data file was downloaded. Raw responses are under `data/revision/l4/`.

## RV5

- **One script, staged.** `provenance`, `recover`, `gate`, `mirror`, `pbcheck`, `collect`, later `verify`. Each stage
  leaves a part file under `data/revision/rv5/`; `collect` assembles the one JSON.
- **The inversion is vectorized.** The two lowest distinct stored float32 values of each nucleus are taken as counts 1
  and 2; `a` is the root of ln(1 + 2a)/ln(1 + a) = w₂/w₁, found by 100 bisections on ln a over [1e-6, 1e9]. On 600
  nuclei it gives the same counts as brief 3's per-nucleus `brentq` inversion.
- **"Levels"** are distinct stored float32 values. Brief 3 rounded 2^x − 1 to six decimals first; at the values held
  here that merges nothing.
- **Nuclei with fewer than two levels.** Defined as failing condition (i), counts written as 0, left out of the mirror.
  There are none, and none whose two levels give no root.
- **Gate (ii), "in those nuclei".** Read as the nuclei that pass (i), now (i-a) and (i-b). All nuclei pass and none
  fails (ii), so the reading does not matter.
- **Gate (iv)** is computed from the files, not from the pass's memory: 10,000 nuclei (`default_rng(42).choice`) are
  read back from the counts file and from the deposit's file.
- **Condition (i-b)** is evaluated twice: during the recovery pass, and by the `verify` stage on the finished counts
  file. "Bit for bit" compares the uint32 bit patterns of the float32 values. The forward transform is computed in
  float64 and cast to float32.
- **Additions, none read by the gate:** the per-count table of deviations; the comparison with `a` taken from the
  counts; the build check with the deposit's `build_pseudobulk.py`; the byte comparison of the column indices of the
  counts file and the mirror with the deposit's (raw HDF5 chunks, 332,973 each); the check against brief 3's
  inversion.
- **The counts file** stores X as int32 (the largest count is 5,560), gzip with byte shuffle. Its column indices and
  row pointers are HDF5 copies of the deposit's.
- **The mirror** follows `r3_transform_policy.py`'s layout and keeps the deposit's file name
  `aligned_log2_20250630.h5ad`, although it holds log1p CP10K of counts. The values come from scanpy's
  `normalize_total(target_sum=10_000)` and `log1p` applied to float32 counts in blocks of 16,384 nuclei; both act row
  by row, so the block size does not matter. `obs`, `var` and the empty groups are copies of the deposit's, as in R3.
- **Pseudobulk sums.** R3 took them from Gate 2's file. There is no such file for the new values, so the mirror stage
  sums them itself (float64 sums of the float32 values written), stores them in the deposit's schema (float32), and the
  build check confirms them with the deposit's own script.
- **Provenance, counts file.** No download was allowed, so the statement rests on files on disk: only Gate 2's
  `FEASIBILITY.md` names a raw file, and the bucket listing behind it was not saved.

## RV6

- **How R3 was reused.** `gate3/r3_transform_policy.py` is imported as a module, unchanged. Three of its module
  variables are set to new locations (`ROOT`, `M1`, `LOGS`) and its `run_log1p()` is called as it stands, so the
  deposit's scripts run in R3's order with R3's arguments. Its `collect()` is not called, because it writes Gate 3's
  JSON; the functions `collect()` is made of are called instead, for three columns.
- **One addition: the first column's missing cell.** The deposit holds no output of `block1_w1a.py`, so Gate 3's
  first column quoted the paper for the restricted half of item 17. Here a second mirror, built by R3's own
  `build(..., "log2")` with links to the deposit's data files, runs `gate1_layer1.py` and `block1_w1a.py` on the matrix
  as distributed. It reproduces the deposit's Layer 1 result exactly and gives 0.361, 37 and 0.883 for the restricted
  run, the values the paper quotes.
- **"Holds as worded."** Each statement of the 18 items has a test fixed in the script before the RV6 run:
  - a value statement holds when the value rounds to the quoted one;
  - "at the floor" is R3's test, p ≤ 1.0001e-4;
  - item 1 is PLAN.md's rule (unscaled, k = 5, post-rotation p < 0.05 and post below pre);
  - item 6's "marginally stronger" is the definition R3 fixed (the larger drop from pre to post);
  - item 13's "at most 0.06 (mostly ≤ 0.02)" holds when the largest shift rounds to 0.06 or less and more than half
    are at most 0.02; its "direction was removed" holds when the correlation falls in every comparison and the whole
    residualized range lies below the baseline range;
  - items 13 and 18 are read as R3 read them (the centred-log10 rows of the three primate pairs; Human–Macaque for
    the quoted pooled correlations).
  A cell is marked "(changed)" when this test gives a different answer from the first column's.
- **Tables in the results file** for RV6 (the three-column table and the 36 cells) were inserted by a command from the
  script's output and the JSON, not typed.
- **Logs.** R3's driver writes one log per step under the run folder. All 26, and the driver's own log, are copied to
  `rv6_logs/` and committed, so they travel with the folder. They carry this machine's absolute paths.
- **Run time.** The sequence took 32 minutes here against about 108 minutes in Gate 3 (its covariance passes took 606
  to 1,225 s; here 204 to 340 s). Same scripts, same file layout. I did not look into why; Gate 3's notes say its
  mirror ran in the background beside other tests.
- **Order.** RV6 was started as soon as the amended gate passed, while the RV5 results section was being written. The
  RV5 commit was made before any RV6 result was collected.

## RV7

- **How Gate 2 was reused.** `g2_cross_arm_concordance.py` and `c3_distinctiveness_control.py` are imported and their
  functions called (`comparison`, `design_summary`, `classify`, `adjust`). The two scripts hard-code the path of Gate
  2's sums, so the eleven lines that turn per-(donor, group) sums into centroids and counts are repeated here with the
  file and array name as parameters.
- **Check of that path (an addition).** Run on Gate 2's own sums it reproduces Gate 2's basal-ganglia values exactly
  (4,746 numeric values, largest difference 0). The script stops if it does not.
- **New centroids.** From `data/revision/rv5/pseudobulk_counts_log1p.npz`: float64 sums of the mirror's float32
  values, divided by the nuclei per type, all donors of a species pooled, as in Gate 2.
- **Cortex check.** Every nucleus of the five files, not a sample. "Inverts to integer counts" is tested as
  expm1(x) × `n_counts_common` / 10⁴ within 0.001 (relative) of an integer ≥ 1, with the integers summing to
  `n_counts_common`. The count total comes from the file's own obs column, written by Gate 2's preparation script.
- **Rules.** The cortex half of G2's and C3's rules uses Gate 2's stored values; only the basal-ganglia half is new.
  The marmoset trio with the basal ganglia is classified as well, as Gate 2 did; it is also "mixed".
- RV7 ran after RV6 was committed.

## L4

- **Delegated draft.** The code-path rows were drafted by a read-only subagent of this session, started while RV5 ran.
  Its written rules: no edit, move or delete anywhere; no network; no state-changing git command; no repository
  script run or imported; two output files in the scratch folder; every shell command logged. It wrote 41 rows and a
  notes file (sha256 of the draft CSV `3ca8fdf4…`). Its 93 shell commands and 57 file reads are at the end of
  `COMMANDS_brief4.log` as an S-block, copied from its own log.
- **Verification, as the adviser's rule 4 asks.**
  - A checker (`l4_check_draft_citations.py`) reads every `file:line` citation in the draft and tests each quoted
    snippet against the cited lines, ignoring whitespace. A bare `:line` is tried against the files named earlier in
    the row. 778 quotations: 769 identical at the cited lines, 9 resolved by reading (wrong-file attributions by the
    checker, and two quotations that run across comment markers). Three line references carry no quotation.
  - I read the loading and normalization code of every dataset in the L4 table myself (line ranges are in
    `l4_codepath_rows.csv`, column `code_read_by_the_session`).
  - Numbers: each value that enters `LOOKUPS_brief4.md` was checked against its source file. The draft's incidental
    numbers (cell caps, file sizes, counts in passing) were not checked one by one; the rows say so.
  - 30 rows are marked verified, 11 not verified beyond their quotations. The L4 table does not rest on those 11.
- **One correction to my own first reading.** The subagent's summary compared the Andrews "hepatocyte" ALB with "4.6
  and 5.4" in two other tables. I first took 5.4 for an error; it is the second human atlas of `scripts/09`
  (5.414, confirmed). The lookup file gives all four comparison values.
- **Check a.** Run as the adviser specifies, on Census 2025-11-08, obs and `datasets` tables only.
  - "The six Andrews labels" are six mapped types reached through 11 queried labels; all 11 were replayed.
  - For HCA the script draws from one generator in type order, so the sample for "endothelial cell" depends on the
    five types before it. Those were replayed with three columns only (the row count after the filters is all that
    is needed). The loop also ran the five types between endothelial cell and hepatocyte, which was not needed
    (hepatocyte is not sampled); their counts are reported, nothing else is read from them.
  - The constants and label maps are the scripts' own, taken by loading the two scripts as modules. Their filters
    were re-typed from the scripts (the adult filter and its two different keyword lists, the collection filter, the
    10x filter, the Tabula Sapiens exclusion); the counts equal both stats files in all 23 queries.
  - The replay cannot show what the expression of the fetched cells was. It shows which cells the coordinates name.
- **Check b.** Every stored value of every file was tested, not a sample. Assay for the two primary arms comes from
  the selection tables beside the checkpoints; for CellHint it was read from Census obs by `soma_joinid`. That read
  also returned `is_primary_data`, which is where the 291,241 figure in the lookup comes from.
- **Check c.** The curation records had been fetched before the ruling, as the brief allows. The HEAD requests use
  the command the downloader itself uses (`curl -sI -L`). The observation that the downloader's size test would not
  match today's lower-case header is from reading its line 73 against the response; I did not run the downloader.
- **Statement from memory, labelled as such in the lookup:** that the CELLxGENE schema puts raw counts in `raw.X`
  when `X` is normalized. The schema was not read; the records' `raw_data_location` field was.
- **Not done, by rule 6:** nothing was fixed or rerun for pan-Census, Andrews, HCA, the Mouse Cell Atlas or mouse
  lemur. For mouse lemur one metadata read (its Discover curation record) would say where its raw counts are; it is
  not among the reads this brief allows.

## Other

- **Closing checks.** `pytest` and `reproduce/validate.py` were run after every analysis file was final and before
  the closing section of the results file, this section and the command log were finished; they were run once more
  after the last commit, and that run is in the last entries of the log and in the hand-over message.
- **Memory folder of the session tool.** Brief 3's session left it untouched. This session added one note there (how
  a ruling on a brief's rule should be requested: in plain text for the adviser, not through a dialog) and one index
  line. The folder is outside the repository; the older notes in it were not edited. If rule 2 is meant to cover that
  folder too, this is a departure and the note can be removed.
- **Scratch file for the user.** At the user's request the session's last two chat messages before the ruling were
  written to a scratch folder and the folder opened in Finder.
- **Log entries written before they ran.** The last entries of `COMMANDS_brief4.log` (the final commit, the zip, the
  closing verification) were written into the log before they were run, so that the committed log and the zipped log
  are complete and identical.
- **What the adviser may want to know that no item asked for.**
  - The most divergent basal-ganglia type in Layer 1 is Monocyte under the recovered counts; it was SN SOX6 Dopa on
    the matrix as distributed (RV6, facts).
  - In Gate 3's own column one of the 36 restricted permutation p-values is 0.0008, not the floor (RV6, facts).
  - 291,241 of the 324,447 CellHint cells selected before QC are not primary data (L4, check b).
  - The pan-Census downloader's 5 GB limit would not operate against today's server response (L4, check c).
