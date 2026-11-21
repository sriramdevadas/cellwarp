# IMPLEMENTATION_NOTES_brief8_census.md

What was done differently from a literal reading of the census brief or of `PLAN.md`, what was added, and what was not
done. Session of 2026-11-21 in `~/cellwarpnext/cellwarp`, branch `plosone-revision`; the same session that ran brief 8
and its ruling pass.

Nothing was stopped. No stop point was reached: step 0 passed, the family is 174, the RV21 gate passed, no premise
of a ruling failed, and every source of the census could be read.

## Flags for the adviser

1. **Six borderline items were not applied** (B1 to B6; `RESULTS_brief8_census.md`, item 2). The family is 174 without
   them and 182 with all of them. T95 has a headroom of 178, so its status turns on them.
2. **Three joining rows have no stored result: T216, T217 and T220** (the transcription-factor census against the two
   matched nulls; the non-transcription-factor markers against the joint null). The texts state their outcome in
   words. `analysis/conserved_contribution/block2_w3_tfcensus.py` computes them and writes `block2_w3_results.json`,
   which is neither tracked nor anywhere in the clone. The rows are in the family with no p, as P4 says ("the row is
   listed with that fact and reported"). Storing their p needs that script run again, which is new analysis under
   ground rule 3 and was not done. Its input is a third-party census file, `DatabaseExtract_v_1.01.csv`, which is not
   tracked. The script looks for it in its own folder, where it is not. A file of that name, fetched for gate 3, is
   on disk under `data/redteam_gate3/step0/tf/` (`data/` is ignored by git); its sha256 is the one that
   `analysis/redteam/gate3/r5c_tf_genes_by_dataset.json` records. The script as tracked draws 50,000 sets per null.
   (The first version of this flag said the census file was not on disk. That was wrong; the review after the closing
   commit found the file.)
3. **T218 takes a p that no file stores as a p.** The derangement summary stores the count (0 of 1,000 draws at or
   below the real value) and an "empirical percentile" of 0.0. The row takes (0 + 1)/(1,000 + 1), the convention the
   paper states for its permutation tests, as a bound. The other reading of P4 would list the row with no p. Either
   way the family is the same; only this row's status differs. With 1,000 draws its corrected p cannot be shown below
   0.05 at any family above 50.
4. **The outcome of the 37 statements that had no row is my reading of the rules.** Twelve state the four joining
   tests (the three above and T218), seven fall in three new pass-rate rows, twelve are the six borderline items, and
   six are "not a test": the
   four sentences "all 35 types stable" (a rule on the width of a bootstrap interval; no null) and the two sentences
   "outperforms the full unselected gene space in all forty comparisons" (two arms of one split; no null). If either
   kind were read as a test, it would be a pass-rate row, outside the family.
5. **The widest reading is 321, not comparable with the 313 of brief 8.** The sensitivity statement counts what R0, P1
   or P3 keeps out. That leaves out G4's 52 stored p-values (a grid, F3), which 313 included, and adds 41 sub-tests
   of T44, T47 and T48 (P1 iv), which 313 did not. The make-up is in `RESULTS_brief8_census.md`, item 6.
6. **Two readings inside ruling F** that do not touch the family: A4 is classed R0 (its two own p-values are the
   same test in two normalizations; a two-cell grid would make it F3), and C1 is one row for C1a and C1b.
7. **What the revised text prints is taken as the adviser states it** (ruling G; grounds of the rows added after
   submission). It is not in the repository.

## Step 0

- Clone clean (0 status lines, 0 stashes). Tip `6e2cedf79e192058443e341f81eb6a27505e2bcb`, the last commit of the ruling
  pass; `d7754c6` is among its ancestors; no file outside `analysis/redteam/revision/` differs from `2f739b3`.
  `195 passed in 2.31s`, `232/232 passed | 0 failed | 0 errors`.
- The brief as pasted is cached by the session tool (`~/.claude/paste-cache/7c091e35137f75dd.txt`, 165 lines). Its fenced
  "PLAN text" block, lines 28 to 103, was appended to `PLAN.md` with `sed`, after one line of my own: "2026-11-21.
  Brief 8, amendment 3. Written by the adviser after the ruled table and item 8 of RESULTS_brief8_ruling.md had been
  seen." Its form follows the amendment lines already in the file.
- `PLAN.md` went from 642 lines to 721: 79 insertions, no deletion. `diff` of the appended block against the brief:
  identical. Committed alone as `0820a45` at 13:54:34, before any script existed. The command log was held in a
  scratch copy until after that commit.

## Rules of conduct, as applied

- **Clone and branch.** All work in `~/cellwarpnext/cellwarp` on `plosone-revision`. No push, no tag, no rebase, no
  other branch touched. No git command was run in `~/cellwarp`, and that folder was not opened. The basal-ganglia
  repository was not read or touched.
- **Files.** New tracked files only under `analysis/redteam/revision/`. The only existing file changed is `PLAN.md`,
  by the append the brief orders. The draft and ruled files of the earlier passes are unchanged: the final script
  records the sha256 of the six table files before and after its run. Nothing was moved or deleted. No manuscript,
  supporting, figure or deposit file was changed, and no figure script was run.
- **No network.** None was used.
- **No new analysis except RV21.** The census and the final table read stored results and printed text.
- **Seed 42** in RV21, as in the submitted run.
- **Python.** Always `.venv/bin/python -I -B`. Scripts that import an earlier script set `sys.dont_write_bytecode`
  first. Syntax was checked with `ast.parse`.
- **The revised text** is not in the repository. Where a rule turns on what it prints, the brief's statement is
  taken as given and marked "as the adviser states" (ground rule 6).

## RV21

- **Imported, not mirrored.** `analysis/sensitivity/parent_child/run.py` keeps everything it runs behind
  `if __name__ == "__main__"`, and its `run_variant()` writes no file, so the script can be imported. RV21 calls
  `run_variant()` as it is and compares what it returns with the stored `results.json`.
- **The null is not stored and `run_variant()` does not return it** (only its mean). So its steps (lines 112 to 141)
  are taken a second time with the same functions (`procrustes_full`, `procrustes_distance`), constants and seed,
  keeping the 10,000 permuted distances. The script checks that this second pass returns the observed distance, the
  null mean and the p of the first to the last bit.
- **Against the stored run.** Observed distance, null mean, ratio, p, scaling, cumulative variance and components:
  4 of 7 identical to the last bit, the rest within 4e-16 relative; the per-type ranking is the stored one.
- **Result.** T80: observed 54.5411, null mean 104.6866, null median 104.8669; ratio to the mean 0.520993 (printed
  0.521), to the median 0.520098. T81: observed 51.0064, null mean 93.7509, null median 93.9237; ratio to the mean
  0.544064 (printed 0.544), to the median 0.543062. In both runs no permuted distance is at or below the observed one,
  p = 1/10,001, equal to the stored p. Gate passed.
- The numpy warnings described in the notes of the ruling pass (RV20) occur here too and are recorded in the result
  file with the same check that every distance is finite.

## The census

- **One script, four sources, 544 lines.** `census_printed_tests.py` writes one line per printed p, q or mark and per
  statement, with the row it maps to or the rule that classifies it.
- **Source 1, the tables,** is read cell by cell by the script itself: every sheet and file of S1 to S7 and S9 to S14
  (the paper has no S8 Table; `table_S8_marker_ortholog_retention.csv` on disk is the cut table and was left out). The
  64 rows of S13 are lines too, each mapped to itself, with three footnote sentences on sub-tests.
- **Source 4, the printed p-values of the texts,** uses the search pattern of the ruling pass unchanged. It gives the
  same 129 matches (95, 31, 3). A table in the script maps every match, line by line, and the script fails if a line
  has more or fewer matches than the table. Two matches cover tests with different outcomes and give two and three
  lines (manuscript line 331; S1 Text line 100), hence 132 lines.
- **Sources 2 and 3** were located by delegated passes (next section) and are re-read by the script.
- **Two cells of S2 Table** (the false-positive rate at 0.01 and the mean null p) are mapped to the descriptive row
  T63 as the same calibration check, not placed under P1: they are a rejection rate and a mean, not p-values, and
  counting them as p-values kept out would have put them in the widest reading.
- **Lines that map to more than one row** name all of them ("each p < 10⁻⁴" over three replications is one line).
- **"Kept out" bookkeeping.** Every line under P1 or P3 carries a key for the p-value it stands for and the number
  of p-values under that key; a key is counted once however many places print it. The final script builds the widest
  reading from these keys and from the nine items of brief 8.
- **A coverage check of my own.** 61 lines of the three texts contain a word of significance (a list of patterns in
  the script). 57 carry a statement or a printed p. The other four are listed in the JSON and were read: manuscript
  lines 33, 98 and 142 and S1 Text line 50 state no comparison with a null.

## Delegated reading passes

Three read-only subagents of this session, as in briefs 3, 4 and 8: the main figures; the supplementary figures; the
statements without a number. Each was given the rules in writing: read-only in this clone, no repository script run
(the figure scripts rewrite deposited files), no network, no git in `~/cellwarp`, Python only as
`.venv/bin/python -I -B`, writing only into its own scratch folder, and a record of every shell command.

- **What came back.** 23 drawn p-values or marks in Fig 1 to Fig 5 and 28 in S1 Fig to S5 Fig, each with the
  producing script, the line, the source line verbatim, and what the rendered file shows; and 218 statements, each
  with its line, a verbatim quote and the row the pass matched it to.
- **How it was checked.** I took no number from their lists. The census script re-reads every one of the 51 cited
  source lines and all 218 quotes and fails on a mismatch; none failed. Stored values are read by the script (T62's
  p) or come from the row the line maps to.
- **Row assignments of the statements.** For the 181 statements that have a row, the row is the pass's reading. I
  read a random sample of 26 against the row descriptions (seed 42; all sound) and every one of the 37 without a row
  against the texts and the stored results.
- **Not checked by me:** what the rendered figures show. Both figure passes report that every item found in a
  script is visible in the deposited file, except the tick-label colours of Fig 3, and that nothing is visible in a
  render that is not in a script. I did not open the images.
- **Their departures, as they reported them.** The two figure passes could not write their `summary.md` (the tool
  refused a report file from a subagent) and gave its text in their final message. All three added keys beyond the
  shape asked for. The main-figure pass ran four `grep` commands that failed on quoting and replaced them. Both figure
  passes noted that files under `analysis/redteam/revision/` changed while they ran: that was this session writing
  its scripts. None wrote in the repository, ran git or used the network.
- **Their commands** are appended to `COMMANDS_brief8_census.log` as three blocks, from their own records.

## The final table

- **Import.** `s13_inventory_final.py` loads `s13_inventory_ruled.py` from its file, which loads the draft script.
  Neither writes anything when imported. The ruled script has no single builder function, so the final script calls
  its functions in the order of its `main()` (`apply_rv20`, `add_ruled_rows`, `recompute`, `ground`, `status_at`,
  `headroom`) and checks the result against the committed ruled CSV cell for cell (190 × 33).
- **Order of application** as the brief sets it: rulings A to G; the census; the adjusted p; RV21; then every
  corrected p, status and headroom.
- **Numbering.** T196 (ruling A); T197 to T207 (ruling E, in the order of the sheet); T208 to T213 (ruling F: V2, G1,
  C1, G5, A4, G4); T214 to T220 (the census rows, in the order in which each first appears in the census file, which
  runs tables, figures, statements, printed p-values).
- **Block label.** New rows carry "amd3" in the column `block`. The earlier labels A to E are those of the brief 8
  classification, and none of them fits a row added by amendment 3.
- **P1 notes** are written into the row each item belongs to, from the census file: one sentence per kept-out key,
  with the places that print it.
- **A sixth status value.** T218 has a raw p that is a bound below 0.05 and a corrected bound above it. Its status
  reads "significant before correction; after correction not shown (the raw p is a bound)", the wording the ruled
  script already had for that case. No other row is in it.
- **Rows with no p** (T216, T217, T220) have blank p, corrected p, status "n.a. (no p)" and no headroom, like T11.
- **The adjusted p** is `2 * t.sf(|t|, n − 5)` with t from each row's adjusted ρ and n, the value the draft script
  had already computed for information and put in the row's note.
- **The widest reading** is computed in the script (`widest()`), item by item.
- **Changes against the ruled table** are listed row by row in the JSON (`changes_against_the_ruled_table`): 25 new
  rows and 28 existing rows (notes for P1 and rulings; the thirteen adjusted p-values; T60, T61, T80, T81).

## Seen in passing, not acted on

1. **The out-of-sample numbers of S1 Text line 76 have no stored result.** `block1_form_a.py`, `block3_form_b.py` and
   `item1_retention.py` write `block1_form_a_results.json`, `block3_form_b_results.json` and
   `item1_retention_results.json`; none is tracked or anywhere in the clone. This covers "all forty comparisons", the
   margins 0.121 and 0.092, z = −8.9 and −12.4, the 90% retention and the three mean C values.
2. **Typed values in figure scripts.** The seven p-values, the obs/null values and the "success" or "failure" type of
   S2 Fig F are typed in `scripts/56_add_figs2_panel_f.py`; the hatching of Fig 3 follows a typed flag in
   `scripts/generate_phase1_figures.py`; "p < 10⁻⁶" in Fig 1A and S1 Fig A and "all p < 10⁻⁴" in Fig 2C are typed.
   Where a value has been corrected since (T23, T24, T90), these do not follow a result file.
3. **The donor-split file stores a second share that is not printed:** the CellMarker overlap test is below 0.05 in
   0.81 of the 200 halves (`frac_halves_cm_enrich_sig`).
4. **`reproduce/figure_script_map.md`, "Known gaps",** says Fig 1D's label is hard-coded; the script now reads it from
   the result file (reported by the main-figure pass).
5. **S1 Text line 25** says the Layer 1 conclusion "is invariant across all of these definitions" of the ribosomal
   set. Two were run (68 genes; 1,158 genes); the 71- and 147-gene sets it names were not.
6. **Places that print a submitted value where the row has since been corrected**, as the census lines note them.
   Tables and figures only, and not a full list: S13 Table and the texts are not covered. S1 Table, sheet
   "Three-Species Summary", and Fig 1D (T13: obs/null 0.346, now 0.344); Fig 3 (T23: p = 0.12; T24: p = 0.54); S2 Fig F
   (T23: 0.797, p = 0.116, "n.s."; T24: 1.003, p = 0.542, "n.s."; T90: 0.728, p = 0.0030, "**"); S3 Fig B (T59:
   ρ = −0.410, p = 0.073; now −0.401, p = 0.080). T24 is now among the rows significant after correction, and Fig 3
   hatches it as one of the two comparisons that the submitted text calls non-replications.

## Other

- The date line added to `PLAN.md` is the only text of mine in that file.
- The three JSON files of this pass carry a `date` field; both CSV files are byte-stable (the final CSV was checked
  by running the script twice).
- **Commands.** The shell commands are in `COMMANDS_brief8_census.log`, through the helper of the earlier passes,
  which writes the entry before it runs the command. Scripted edits of the two long scripts (search-and-replace
  through `.venv/bin/python -I -B -`), the scratch generators that built the figure and statement tables, and the
  runs between those edits did not go through the helper; each group is described in a NOTE at the place where it
  happened. Entry numbers in the notes were computed from the helper's counter, not written from memory.
- **Review after the closing commit.** Before the send-back I compared `RESULTS_brief8_census.md` and this file with
  the stored tables by script, and the command log with the session's own record of its commands (entries 45 to 68
  of the log). No number was wrong. Wordings were corrected in both documents; the results file lists them. In the
  log, the entry numbers cited in the notes are right; a few commands that ran outside the helper had not been
  named, and two counts in its notes were wrong. The addendum at the end of the log lists them. This added one
  commit after `1fce43e`.
- Scratch folder (outside the repository, cleared on restart): the helper, the scratch copy of the log, the three
  passes' folders, the generators and small printing scripts, and the send-back text.
