# IMPLEMENTATION_NOTES_brief9_pass2.md

How the second pass of engineer brief 9 was carried out (2026-11-22). The results are in
`RESULTS_brief9_pass2.md`; every shell command is in `COMMANDS_brief9_pass2.log`, whose entry numbers are cited
here. The session is the one that ran brief 9.

## Order of work

| Step | Entries of the log | Commit |
|---|---|---|
| 0. Clone, tip, the two checks; the amendment appended to `PLAN.md` and committed alone | 1 to 7 | `f465b79` |
| Reading of the scripts to be mirrored | 8 to 16 | |
| 1. RV24 | 17 to 19 | `2582065` |
| 2. RV25 | 20 to 22 | `4b2188b` |
| 3. The third repeat; the tracked copy | 23 to 26 | `98e0147` |
| 4. The inventory with the changed rows | 27 to 36 | `6637015` |
| 5. The figures | 37 to 57 | `f3f9425` |
| 6. Lookup L10 | 58 to 77 | `2747bc5` |
| The two checks after the last change | 78 | |
| 7. Results, these notes, the review, the log | 79 onward | the closing commit |

The log has a gap of half an hour between entries 33 and 34. The session was paused there by a usage limit and
resumed; no command ran during the pause.

## Step 0

- The amendment is appended to `PLAN.md` under the line "2026-11-22. Brief 9, amendment 1. Written by the adviser
  after RESULTS_brief9.md, LOOKUPS_brief9.md and the notes had been read in full and every revised figure had
  been looked at." The 41 lines after it are the block of the brief byte for byte (`cmp`), and the 834 lines
  before it are unchanged.
- As in brief 9 the log was kept in the scratch folder until that commit, so that the commit holds `PLAN.md` alone.

## RV24

- **The mirror.** As in RV22, the source of `block2_w3_tfcensus.py` is executed in the process with lines replaced
  as text. The script checks that each replaced line occurs once, on the line number it expects, and that the
  source it runs differs from the submitted file in those lines only (a diff of the two).
- **The split** is one expression on line 121, the expression lookup L9(a) used for its count: for each value,
  brackets removed, split on commas, blanks trimmed, empty entries dropped.
- **Two runs in one process.** Each run executes the script's whole source in its own namespace, so the gene table
  is built twice. The two runs took 34 and 35 seconds.
- **The percentiles.** The script's `high_n()` keeps the null medians only long enough to take their median, mean
  and sd. To get the 2.5th and 97.5th percentiles the script's own loop is replayed with its seeds (20240802 joint,
  20240801 expression-matched), keeping the 50,000 medians. The replay must return the script's count, null
  median, null mean and null sd exactly, and does, for both nulls and both runs. The percentiles are
  `numpy.percentile` with its default (linear interpolation).
- **"Lies between"** is tested with both ends included. The set's median is far from either end, so the choice
  does not matter here.
- **The null medians are the same 50,000 values in both runs.** The script draws its null sets for the 73 master
  regulators whatever set is under test (ruling 3 of brief 9), so the split changes the observed median and the
  count, and nothing of the null. The script checks this.
- **The file beside the submitted script.** `block2_w3_results.json` is one of the four untracked files. Each run
  writes over it. After the second run the script puts back the bytes that were there before it started (the
  file RV22 left; sha256 `f0a87578…`). The reason: `s13_inventory_closed.py`, which step 4 imports, checks that
  this file has the sha256 RV22 recorded. What each run wrote is in the output, under `run_split_off` and
  `run_split_on`.
- **A sentence quoted by the reading rule.** The rule quotes "Sit at the jointly matched background". The four
  submitted sentences say "null". The output records both wordings and the lines.

## RV25

- **The folder the script writes into.** `scripts/cellmarker_35type_rerun.py` is top-level code that writes
  `cellmarker_35type_results.json` and `identity_genes_35type_top500.csv` over two tracked files. Ground rule 4
  speaks of a script that writes beside itself into an untracked place; this one would have changed tracked files,
  which rule 2 forbids. So the mirror replaces one more line, line 30, and the script writes into
  `data/revision/rv25/split_off/` and `split_on/`. This is the one change beyond the join, in both runs.
- **Two lines carry the join**: line 66 for the two overall tests, line 88 for the markers of one cell type. Both
  take the same split.
- **The per-type part** runs because the script is one piece. It is not reported: the output leaves out the
  per-type block of the result, the two per-type pass fields and the per-type lines of the printed report (24
  lines in the first run, 25 in the second). The gate still compares the whole result with the tracked file.
- **Unrounded values.** The script stores the fold at three decimals and the expected overlap at two. The output
  holds both those and the unrounded values, read from the variables of the run.
- The script has no random step. Each run took about a second.

## The third repeat, and the copy

- **Run whole.** `rv10_pan_census_rebuild.py`'s `stage_analyze()` was run as it stands. That also repeats the two
  reproduction runs on X as it comes and the step that compares rankings, because they are part of the stage;
  repeat 1 of brief 9 did the same with RV11's three reproduction runs. Their values came back equal too (the
  4,568 values of the whole file). Nothing of them is used.
- **What was rebound**: `JSON_PATH`, `CENT_H`, `CENT_M` (the three output paths, into
  `data/revision/rv10_repeat_brief9_pass2/`); `pipeline`, wrapped only to note which run is in progress;
  `cellwarp.procrustes.permutation_test`, wrapped to keep a copy of the array it returns. `pipeline()` imports the
  test when it is called, so the wrapper has to be on the module. Both are put back after the run.
- **Which array is stored**: the one of the call made inside `pipeline("all_15", "counts")`. The record lists the
  three calls and the p each returned.
- It reads RV10's saved rows (`data/revision/rv10/rows/`, 596 MB, untracked). Peak memory was 7.8 GiB.
- **The copy** of RV9's draws was made with `shutil.copyfile` in one logged command (entry 25), which also wrote
  the small JSON. No script was added for it, because the brief lists none.

## The inventory

- **The rebuild.** `s13_inventory_closed.py` does its work inside `main()`, which also writes the closed files. So
  the new script calls the builder's functions in the order of that `main()` (its lines 439 to 477), as the
  closed script itself did with the final script, and never calls `main()`. One sentence that `main()` adds to
  the note of T218 inline is read from the source of the closed script with `ast`, so that it is word for word.
  The check is cell for cell against the committed CSV: 219 rows, 33 columns, 7,227 cells.
- **Corrected p is min(1, 175 × raw p)**, so a row's corrected p depends on that row alone. All rows are computed
  again by the same functions after the five changes, and the script checks that no cell of another row moves.
- **T34 and T35** are changed with the draft script's own `correct()`, the function that made the ten corrected
  rows of block A. That is what sets `status`, `block` and, through `ground()`, the membership ground.
- **The fold of T34 and T35** is the one the script stores, at three decimals, as in the closed table. The note
  gives the unrounded value.
- **T49 and T50.** The value is minus the stored one. As a check both correlations are recomputed with
  `scipy.stats.spearmanr` from the stored per-type tables. For T50 the table holds the "rigidity score" and not the
  residual, so the residual is taken as minus the score, which is how the scripts define the score.
- **Run twice.** After the first run (entry 31) I changed the wording of three notes: a doubled phrase in T34's,
  and what S1 Text and S1 Table print in T49's and T50's. No value or rule changed. The second run is entry 33.
  The premise of the two notes about S1 Table was then checked against the workbook (entry 35).
- The three "CHECK FAILED" lines on standard error are explained in the results, section 4.

## The figures

- **How the copies were edited.** Five small scratch scripts (`p2_edit_figs_1.py` to `_5.py`), each a list of
  texts to replace. Each text must occur exactly once, and nothing is written unless every text is found. Their
  text is not in the log; what they changed is the diff of commit `f3f9425`, and each of the 11 changed copies lists
  it in its header under "second pass of brief 9".
- **Builds.** All ten figures were built (entries 48 and 49), S3 Fig again after the order of its key (50), all ten
  again after the axis-label check was refined (52), and S2 Fig again after one logged text was corrected (54:
  the PDF came out byte for byte the same). The files of Fig 2 and Fig 3 never differed from the committed ones.
- **The axis-label check.** `revfig_common.axis_labels()` records the x and y label of every axes when a figure is
  built; `check_figures.py` reads them. A label passes if its first letter or digit is a capital letter. One that
  starts with a Greek symbol or a number is listed and does not fail. The first version tested the first letter
  and failed "10x-only ranking" on the x of "10x" (entry 51); that is why it was refined.
- **What I looked at.** Every changed figure as a whole (the eight PNG files), and close-ups rendered from the
  PDFs of S2 Fig (the key under C and D; panels C and D; panel F), S3 Fig (panel A) and S1 Fig (panels C to F).
  I found nothing overlapping. One thing was changed after looking: the order of the key of S3 Fig A.
- **S1 Fig D.** The lower limit is the lowest end of a bar less 0.06. The upper limit stays 1.08.
- **S1 Fig E.** Which two of the four values are the ends is decided when the figure is built. The two ends are
  logged with the text printed; the two others are logged as inside the band and not printed.
- **S2 Fig F.** The branch that drew a panel without a histogram is removed, because every panel now has its draws.
  For both corrected runs the build stops if the median of the draws is not the stored null median.
- **A log text corrected.** The stored null median that only checks the draws of two panels was logged as
  "(drawn, not printed)". It is not drawn. It now reads "(not drawn; it checks the draws)".

## Lookup L10

- Read: `run_gate.py` in full, the stored result, and the other scripts that read the list.
- Searched for the numbers: the three submitted texts, the legends file and the manifest, every cell of the 15
  table files under `docs/supplementary_materials/`, and the text objects of the ten revised figures.
- **A limit.** The submitted figure PDFs hold several panels as pasted images, so a search of their text proves
  little. The stronger evidence is that no figure builder reads `check3b`.
- I did not establish whether the p of the check is one of the 16 "other transcription-factor draws and overlap
  tests" of `RESULTS_brief8.md`, item 6. No file of the revision lists those 16.

## Mistakes made and corrected during the pass

| What | How it was found | What was done |
|---|---|---|
| Two NOTE lines of the log cited entry numbers written from memory (28 for 31; 43 and 44 for 48 and 49) | `grep -n` of the log | Corrected, and a NOTE added that says so |
| A glob for the S1 Table file found nothing and stopped a check with an error (entry 33) | The error | The file is `docs/supplementary_materials/table_S1.xlsx`; the check was run in entry 35 |
| One text of the first edit script held the character ρ where the builder file has an escape sequence | I looked at the script before running it | Corrected before the run; nothing was half-edited |
| The first axis-label check failed a label that starts with a name | The check itself | The rule was refined, as above |
| Lookup L9(a) had listed three of the seven scripts that read the marker list | The search made for L10 | Reported in L10, section 4, and in the results |

## Things left on disk that git does not track

| Path | What |
|---|---|
| `data/revision/rv25/split_off/`, `split_on/` | What the mirrored script wrote in each run: the result file, per-type part included, and the list of the 500 identity genes |
| `data/revision/rv10_repeat_brief9_pass2/` | The repeated result file and the two repeated centroid tables |
| `analysis/conserved_contribution/block2_w3_results.json` | As before this pass (put back by RV24) |

Nothing was deleted. The scratch folder of the session holds the edit scripts, the review scripts and the printed
output of the runs.

## For the next brief

- If the corrected values of T34 and T35 become the values of record, three checks of `reproduce/validate.py`
  (lines 102 to 126) and the tracked result file they read still hold the submitted ones.
- `CROSSWALK.md`, lines 313 and 314, maps two numbers that the texts do not print.
- The figures read `s13_inventory_closed.csv`. None of the five changed rows is drawn, so nothing changes if they
  are pointed at `s13_inventory_closed_v2.csv`.
- Fig 5D still reads the per-donor aggregates in place from the other clone, as in brief 9.
