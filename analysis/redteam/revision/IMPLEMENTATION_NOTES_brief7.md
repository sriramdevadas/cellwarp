# IMPLEMENTATION_NOTES_brief7.md

What was done differently from a literal reading of brief 7 or of PLAN.md, what was added, and what was stopped.
Session of 2026-11-20 in `~/cellwarpnext/cellwarp`, branch `plosone-revision`. The adviser's ruling on the
results reopened it the same night (pasted at 23:51; the work after it ran into the first minutes of 2026-11-21).
Item 4 below says what was done after the ruling; items 1 to 3 are kept as written at the first close, each with
the ruling's answer added.

## Stopped items, and questions for the adviser

1. **RV19 (b), the within-human control, stopped at its gate as registered (stop point 2). At the stop no branch
   was named for it. It has since been ruled: under amendment 1 its gate is passed (item 4).**
   - The gate's first condition asks that the identity relabeling return the stored observed distance to 1e-9. It
     returns 10.477477470 against RV9's stored 10.477477136: 3.3e-07 apart. The second condition is met.
   - The cause is in `scripts/15`, not in the enumeration. The script holds its centroids in single precision.
     `permutation_test` computes the observed distance on the PCA output as returned (a view, not contiguous in
     memory) and each permuted distance on `Y[perm]` (a contiguous copy). The two take different arithmetic paths,
     and in single precision the same arrangement comes out 3.3e-07 apart. RV9's own stored draws show it: its 12
     identity draws are 3.3e-07 above its own observed distance, which is also why its stored p was the floor.
   - The enumeration itself reproduces RV9's run bit for bit (alignment distance equal to the stored one exactly;
     all 10,000 stored draws equal the enumerated distances of the same relabelings exactly).
   - What the ruling had to decide, with the numbers under each option (both are in the JSON):
     - the single-precision computation as the script makes it: 1 of 720, p = 0.0014; obs/null 0.27480 (script's
       definition), 0.27459 (exact median);
     - the same computation with the centroid values held in double precision (an addition, below): identity
       relabeling within 1.8e-15 of the observed distance; 1 of 720; obs/null 0.27480 and 0.27459.
     Under either the count is 1 of 720; no other relabeling is within 0.70 of the observed distance.
2. **RV19 (c): one of its two computations does not meet the gate, and the verdict is named from the other.**
   PLAN.md asks for (c) "as scripts/15 computes it and as scripts/09 computes it". The second (the value the paper
   prints) passes. The first is single precision like (b): 2.4e-08 from RV9's stored distance and 3.5e-05 from the
   deposited one, and the deposited run's draws are up to 5.1e-05 from the 720. Both computations give 2 of 720. I
   named the branch for (c) from the computation that passes and gave the other's numbers without a rule. If (c)
   should be held until both pass, the verdict line for (c) is to be read as computed, not as gated.
   **Answered by amendment 1:** the branch stays the one named from the `scripts/04` computation, and the
   `scripts/15` computation of (c) stays in the results as computed. Nothing was evaluated or changed for (c).
3. **RV18: the rule gives one count and two values.** PLAN.md says "V3's adjustment, unchanged" and lists "cells
   per type from RV10 and from the primary" as data. V3 took its cell-count covariate from the primary arms only.
   Both readings were computed: V3's covariates as they are (0.327 [−0.178, +0.696]) and the smaller of the four
   cell counts (0.372 [−0.128, +0.721]). Both intervals include zero, so k = 2 of 4 under both and the branch is
   named. Which of the two values the manuscript gives for the pan-Census row is for the adviser to say.
   **Answered by amendment 2:** reading A, V3's covariate table as it is. Reading B and the three variants stay
   in the results and are not reported as the adjusted value.
4. **The ruling, and what was done after it.** It came as two amendments to `PLAN.md`, written by the adviser
   after the results were seen, with the instruction that no test is rerun.
   - **The amendments were appended first and committed alone.** They were taken from the ruling as pasted (cached
     at `~/.claude/paste-cache/f596fad8d2915707.txt`, lines 6 to 26: amendment 1, one blank line, amendment 2) and
     appended with `sed` after one blank line. A `diff` against the ruling is empty and the text above is unchanged
     (22 insertions, no deletion). The commit is `f937032`, at 23:58:07, with the message the ruling gives.
     Nothing else had changed by then: the three log entries of that step were held in a scratch copy of the log
     and added to it after the commit.
   - **No test was rerun and no test script was changed.** Their docstrings describe the rules as they stood when
     the scripts ran.
   - **RV19 (b), the gate as amended, from the values already in the JSON.**
     - 1a, "the stored observed distance": RV9's stored distance against the distance `procrustes_align` returns in
       the run that made the enumeration. That is the value `scripts/15` stores, and the two are equal in every
       digit (10.477477135956683). The enumerated identity relabeling is the value that is 3.3e-07 away, which is
       the reason for the amendment, so 1a cannot refer to it.
     - 1a, "every stored draw": RV9's stored array of the 10,000 draws of its run, each against the enumerated
       distance of the relabeling drawn at that position. Largest difference 0.
     - 1b, "within 1e-9 of its observed distance": the double-precision repeat's identity relabeling minus the
       observed distance of that same computation as `permutation_test` forms it (line 459): −1.8e-15.
     - 1b, "the same count": both counts are the registered one, with the identity included. They are 1 and 1. A
       count that left the identity out in single precision, because it is computed 3.3e-07 above the observed
       distance, would be 0; the amendment's "the exact p is that count over 720" could not then hold, and PLAN.md
       registers the count with the identity included. I saw one reading.
     - 1b reads the double-precision repeat, which the script made as an addition that no rule read. Its key in
       the JSON still says so (`addition_no_rule_reads_it`); the block added after the ruling says that
       amendment 1 reads two of its values.
     - Condition 2 is unchanged and was met.
     - All three hold. The exact p is 1/720 = 0.0014. The rules as written: the second decimal of obs/null does not
       change (0.27480 and 0.27459), so obs/null stays as the deposited script defines it; the exact p is below
       0.05, so the control is said to clear its null. Commit `b92f65d`.
   - **RV18.** Reading A is recorded as the value reported for the pan-Census pair, in the verdict line and in
     the JSON. Commit `1ed3d7b`.
   - **How the two JSON files were added to: one new script, `brief7_amendments_record.py`.** It reads values the
     test scripts had written, compares them, and adds keys (`amendment_1` and
     `verdicts.b_within_human_control.under_amendment_1` in the RV19 file; `amendment_2` in the RV18 file). It
     computes no distance and no correlation and reads no table, array or cell. It checks that each file, reloaded
     and rewritten, is byte for byte the file on disk, and that the new content without the added keys is the old
     file. In `git diff` the RV19 file has 97 insertions and 2 deletions, and the RV18 file 64 and 1. The deleted
     lines are the ones before each added key; they come back unchanged but for a comma.
     - **Ground rule 3 says one script and one JSON per test.** Each test still has its one script and one JSON.
       The recording script belongs to neither test. It was added because the ruling asks for additions to the two
       JSON files without a rerun. A test script rerun alone writes its JSON as it stood at the first close; the
       recording script then adds the same keys again.
     - In the RV19 file the verdict of (b) keeps its three fields as written at the stop (`gate_passed` false,
       `stopped`, `computed_exact_p`) and gains `under_amendment_1`, with a note. A program that reads only
       `verdicts.b_within_human_control.gate_passed` gets the gate as registered.
   - **The results file.** The RV19 and RV18 sections and the closing section were completed. Text written at the
     stop was kept where it records what happened then and reworded where it said that something was still open.
     The two verdict lines are the ones the recording script wrote to the JSON files, with Markdown marks added.
   - **No zip was rebuilt.** The ruling asks for none unless a value changes, and no computed value changed.
     `~/Downloads/revision_brief7_for_adviser.zip` is the zip of the first close (sha256 `c1362dbe…2ee284`). It
     holds `PLAN.md`, `RESULTS_brief7.md`, the two JSON files, these notes and the log as they stood then, and it
     does not hold the recording script.
   - **One file was removed, a by-product of this session.** A compile check of the new script at 00:03 wrote
     `analysis/redteam/revision/__pycache__/brief7_amendments_record.cpython-312.pyc`. The folder did not exist
     before, held nothing else and is git-ignored. Both were removed a minute later (log entries 97 and 98). The
     brief says to delete nothing; it is named here for that reason.
   - **Checks after the ruling's changes:** `195 passed in 2.87s`; `232/232 passed | 0 failed | 0 errors`;
     `md5sum -c reproduce/MANUSCRIPT_MD5` 3 of 3 OK; no file changed outside `analysis/redteam/revision/`.

Nothing else was stopped. Step 0 passed. The gates of RV17 and RV18, and of RV19 (a), (c) as `scripts/09` has it,
and (d), passed as registered; the gate of RV19 (b) passed as amended.

## Step 0

- Clone clean, `plosone-revision` at `86ddef5`, no stash. `195 passed in 2.31s`; `232/232 passed | 0 failed | 0
  errors`; `md5sum -c reproduce/MANUSCRIPT_MD5` 3 of 3 OK.
- The block "PLAN text" was appended to `PLAN.md` from the session tool's cached copy of the pasted brief (lines 31
  to 93 of `~/.claude/paste-cache/456f9f5588bbdb8a.txt`, between the two fences), after one line "2026-11-20. Brief
  7. Reading rules written by the adviser before any script below existed." in the form of the earlier blocks.
  `diff` confirms the block is identical to the brief and the earlier text unchanged (66 insertions, no deletion).
  It was committed alone as `06585c4` at 21:42:47, before any script was written.
- Before that commit the files the brief names were read. Nothing in them contradicts the brief's premises. Two
  points of fact differ from its wording and stop nothing: RV19 (c) "as scripts/09 computes it" (that script reads
  the value, it does not compute it; see RV19 below), and RV17's mouse lemur column (it enters neither test).

## Rules of conduct, as applied

- **Rule 1.** All work in `~/cellwarpnext/cellwarp` on `plosone-revision`. No push, no tag, no rebase, no other
  branch touched. **No git command was run in `~/cellwarp`, and none in the basal-ganglia repository,** before or
  after the ruling; after it neither was read at all. For L5(c)
  files of that repository were read (two Markdown and Python files with the file tool; npz, csv and Python files
  by the lookup script, which reads and hashes them). Nothing was imported from it or written to it: the
  modification times of its `.git`, `analysis/bg` and `analysis/bg/results` are unchanged, and the one bytecode
  file in it dates from 18 September.
- **Rule 2.** New tracked files only under `analysis/redteam/revision/`. New data only under `data/revision/`
  (`l5/` and `rv17/`). No existing file was edited, moved or deleted; `PLAN.md` was appended to, as Step 0 asks.
  After the ruling `PLAN.md` was appended to once more, as the ruling asks, and four files this session had
  written for brief 7 were added to or completed (the two JSON files, the results file, these notes) along with
  the command log. No other file changed, and no new data was written.
- **Rule 3.** Seeds, permutation schemes and statistics are those of the scripts each item names; where a deposited
  function could be imported it was, and each mirrored line carries its line number. `.venv/bin/python` throughout.
  One script and one JSON per test. The four lookups that needed computation have a script each as well. After the
  ruling one further script records the two amendments in the JSON files (item 4 above).
- **Rule 5.** Network: the Census `datasets` table and obs tables at 2025-11-08 (L5(a), L5(b)), and 17 Discover
  collection records fetched with curl under a neutral user agent. No expression matrix was downloaded.
  **One read of expression values happened, in an exploratory probe and not in any committed script:** log entry
  22 read RV9's two rebuilt six-type Tabula caches (`data/revision/rv9/phase1/*.h5ad`) and computed their
  centroids, to find why the centroid tables did not reproduce RV9's stored distance (they did once the frame was
  built as `compute_centroids` builds it; see RV19). The brief's note for RV19 says "no cell is read"; the
  committed RV19 script reads no cell.
- **Rule 6.** No manuscript, supporting, figure or deposit file changed. Commands are in `COMMANDS_brief7.log`.

## RV19

- **"As scripts/09 computes it".** `scripts/09` does not compute the cross-species value: its lines 583 to 609 read
  `output/phase2/procrustes_results.json`, which `scripts/04_procrustes_analysis.py` wrote. The computation
  mirrored is `scripts/04`, on its branch that reads the two centroid tables with pandas' default type. That branch
  reproduces the stored distance to 2e-14; the branch that computes centroids from cells would be single precision
  and does not.
- **Centroid tables are enough, on one condition.** Where a script computes centroids from cells they are single
  precision, and the frame `compute_centroids` returns is C-ordered. Read straight from a CSV the same values are
  Fortran-ordered; `numpy.vstack` then returns a Fortran-ordered matrix, and the column means that PCA subtracts
  are summed in another order (3,890 of 16,959 single-precision means differ in the last digits; log entry 29).
  The first probe (entry 20) read the tables straight and missed RV9's stored distances by 3e-07 and 3e-06. The
  script therefore rebuilds each such frame as `compute_centroids` builds it (lines 118 to 134 mirrored), and then
  reproduces RV8's and RV9's stored distances exactly.
- **Counting at or below the observed.** The identity is counted as the observed arrangement, by construction. A
  non-identity relabeling counts if its distance is at or below the observed distance plus 1e-9. Without the first
  convention the single-precision counts would depend on rounding (in one probe the identity came out 1e-07 below
  the observed distance). The nearest non-identity relabeling is 0.0126 away in the closest case, so the counts do
  not depend on the tolerance.
- **Condition 2 of the gate** was evaluated on the draws regenerated by the deposited function and on every stored
  array of draws of the run on record: the deposit's arrays for (c) and (d), and RV9's own arrays under
  `data/revision/rv9/out_script15/` for (b) and (c). Those two are untracked data; if they were absent the script
  would say so and rest condition 2 on the regenerated draws. RV8 stored no array; for (a) the regenerated draws'
  median and mean equal RV8's stored ones exactly.
- **"Changes in the second decimal"** was read both ways (the value rounded to two decimals; its second decimal
  digit). The two agree in every test, so no question arises.
- **Two additions outside PLAN.md,** marked as such in the JSON and read by no rule: the two single-precision
  computations repeated in double precision, and each computation repeated with the other memory layout of the
  input frame. The second shows the script's own count flipping (241 and 253; 22 and 34; 87 and 75). Since the
  ruling, condition 1b of amendment 1 reads two values of the first addition for test (b).
- `_procrustes_distance` is a private helper of the deposited module; it is imported because `permutation_test`
  calls it for every distance.
- The script ran three times: the first stopped on a syntax error before computing; the third added the
  memory-layout block. The second and third agree in every other field (log entry 27).

## RV18

- **The two readings were fixed in the script before any value was seen** (its docstring); the first run printed
  both. After the first run only wording changed: the note on the three context variants, one field replaced by
  the rank table and the Fisher threshold. No computed value changed between the two runs.
- The gate compares, for each of the three pairs, n and the unadjusted, adjusted and interval values rounded to
  three decimals, which is how V3 stored them; the covariate table is compared at full precision (difference 0).
- The unadjusted interval is 1b's (1.96 and SE 1.06/√(n − 3)); the adjusted one is V3's (z = 1.959964 and SE
  1.06/√(n − 6)).
- **Three context variants** are in the JSON and in the results section, read by no rule. One of them (specificity
  norms taken from the pan-Census arms themselves) gives an interval that excludes zero. It is not V3's
  adjustment. It is reported because the count would be 3 of 4 under it and the adviser should know that the count
  depends on where the covariates are taken from.

## RV17

- **"The corrected matched-n ranks of RV10"** was read as the corrected per-type residuals of the pan-Census pair's
  own run on its 22 types. 1f takes residual magnitudes and derives z-scores and ranks itself; the pan-Census
  column of 1f is the pan-Census run's own, at its own n. RV10 has no other pan-Census column (its "matched n"
  refit is of the primary). I saw one reading only.
- Each `main()` writes its JSON beside the deposited script, so both were mirrored line for line into functions.
  The gate compares every value of the two stored JSON files with the rerun (245 and 34 numbers, largest
  difference 0, no other field differing).
- The run was started in the background (223 s); its console output is `data/revision/rv17/rv17_run.log`.
- 1f's own check against `master_ranking_table.csv` reports that the corrected pan-Census ranks are not the
  deposited ones. That is expected and is part of the stored corrected result.

## Lookups

- **L5(a).** "Cells in the file" is the row count of the h5ad RV10 downloaded. Donor identifiers are compared as
  strings, within and across species, against the primary cells' donors and against every donor of the two Tabula
  collections in the Census. A second table with one row per dataset, donor and disease value was written beside
  the one the brief asks for. The split of stage labels into prenatal and not is mine (labels containing
  embryonic, fetal, post-fertilization, Carnegie or Theiler); no rule reads it and the JSON lists every label.
- **L5(b).** The dataset selection of `scripts/09` was obtained by calling its own function unchanged (obs queries
  only); it returns the deposited `source_datasets.json` and `cell_availability.json` exactly. The random draw was
  mirrored on the obs table. That replay assumes the cells came back in ascending `soma_joinid`, the order the obs
  query returns; the overlap is therefore also given against every cell eligible for the draw. The `scripts/13`
  set is the obs table of RV9's rebuilt arm on disk.
- **L5(c).** The producer's code was imported from RV6's mirror tree, not from the basal-ganglia repository; the
  four Python files are byte-identical in the two (sha256). The lookup recomputes the tabulated columns (60 values,
  all equal to three decimals) and adds three quantities that are not in the deposit's tables.
- **L5(d).** `block2_matched_n.py` was not imported: it runs 6,009 pipeline calls at import and writes its JSON
  beside itself. Its two blocks that matter were mirrored.
- **L5(e), L5(f).** Read from the scripts, the tracked records and stored outputs; nothing was computed.

## Seen in passing, not acted on

1. S1 Text, mechanistic test 3, "Niche-adaptation gene sets (MSigDB)": four of the six sets are Reactome pathways
   fetched from the Enrichr library "Reactome_Pathways_2024" (`scripts/12_niche_hypothesis.py` lines 58 to 66).
2. The submitted Methods give Tabula Sapiens as "v1.0; 483,152 cells, 24 donors"; the Census dataset read,
   "Tabula Sapiens - All Cells", holds 1,136,218 cells (L5(e), item 3).
3. The Andrews matched-n baseline (0.323) is a six-landmark computation; its stored 10,000-draw p is 0.0035.
4. RESULTS_brief5.md records RV8's p as 0.024 and RV9's two floors as computed by the scripts. RV19 shows that the
   12 identity draws were not counted in RV8's p or in the within-human control's. Those files were not edited.
5. MCA × HCA has 17 types; the identity is not expected among 10,000 draws of 17! relabelings, so its floor is not
   the artifact that the six-landmark floor is. It is not an RV19 test and was not examined.
6. The `scripts/13` pooled human arm draws 7,934 of its 114,260 cells from four of the six human pan-Census
   datasets (L5(b), fact 3).

## Other

- **Command log.** Every shell command went through a helper that writes it to `COMMANDS_brief7.log` with a number
  and the clock time before running it; the log holds whole here-documents. Entries 1 to 3 predate the helper. The
  file is ignored by `.gitignore` (`*.log`) and was added with `git add -f`, as the earlier logs were. Files opened
  or written with the session's file tools, and the few shell lines that did not pass through the helper, are
  listed in the log as READ and NOTE lines.
  - **The log has two closes.** Entries 87 to 89 closed the session with RV19 (b) stopped. The ruling reopened it.
    Fourteen read-only looks came first, outside the helper, and are listed in the log's continuation header.
    Entries 90 to 92 (the amendments and their commit) went through the helper into a scratch copy, so that
    `PLAN.md` was the only changed file at that commit, and were added to the log straight after it. The entries
    after them go through the helper as before, and the last three were again written in before they ran.
- **Quoted rules** were inserted into the two Markdown files from `PLAN.md` by a helper and then checked line by
  line: every quoted line is a line of `PLAN.md`.
- **Tables** in `RESULTS_brief7.md` and `LOOKUPS_brief7.md` were generated from the JSON and CSV outputs by helper
  scripts in the scratch folder (not tracked). Figures in running text were checked against the same outputs.
- **Zip.** `~/Downloads/revision_brief7_for_adviser.zip` holds the tracked files of `analysis/redteam/revision/`
  as they stood at the first close. It was not rebuilt after the ruling (item 4 above).
- **Scratch:** `/private/tmp/claude-501/-Users-raxraja-cellwarpnext-cellwarp/d4de082a-7075-4d95-93c5-9d4fee8ab520/scratchpad`
  (the logging helper, the table and quote helpers, two probe scripts, a copy of `PLAN.md` before each of the two
  appends, copies of the log and of the results file at the first close, the folder of copies on which the
  recording script was tried before it ran on the files of record, and the two send-back texts). It is under
  `/private/tmp`, which macOS clears on restart.
- **Memory folder of the session tool.** After the ruling the note on how rulings are raised was given one
  addition, on what the adviser asks for once a ruling comes back (the amendment committed alone first, nothing
  rerun, no zip unless a value changes). It is outside the repository.
