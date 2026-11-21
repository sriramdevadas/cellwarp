# IMPLEMENTATION_NOTES_brief8_closing.md

What was done differently from a literal reading of the closing brief or of `PLAN.md`, what was added, and what was
not done. Session of 2026-11-21 in `~/cellwarpnext/cellwarp`, branch `plosone-revision`; the same session that ran
brief 8 and its ruling and census passes.

Nothing was stopped. Step 0 passed, the family is 175, the RV22 gate passed, RV23 returned 40 of 40 and 100 of 100
with no number more than a tenth away, and no premise stops a ruling.

## Flags for the adviser

They are the eight "Things for the adviser" at the top of `RESULTS_brief8_closing.md`. In one line each:

1. RV23 read the per-donor aggregates from the other clone, in place.
2. The null of T216, T217 and T220 is drawn for the 73 master regulators, as the submitted script is written.
3. The August result files exist outside the repository, and the reruns are identical to them. A record of the
   comparison was added to the outputs.
4. The liver-injury result file stores 10 p-values; I had written 12 in the census.
5. The widest reading is 330 with those ten, 321 with one, 320 with none.
6. Four untracked result files are left beside the submitted scripts, as ground rule 4 says.
7. T49 differs in sign between S1 Table and its row.
8. The pass-rate row of B3 and B4 has two cells.

## Step 0

- Clone clean (0 status lines, 0 stashes). Tip `5bebba1364d60391d9dc2558e3ef4e5ae0059fbf`. No file outside
  `analysis/redteam/revision/` differs from `2f739b3`. `195 passed in 1.72s`, `232/232 passed | 0 failed | 0 errors`.
- The brief as pasted is cached by the session tool (`~/.claude/paste-cache/261b6857938ab9e6.txt`, 152 lines). Its
  fenced "PLAN text" block, lines 28 to 93, was appended to `PLAN.md` after one line of my own: "2026-11-21. Brief 8,
  amendment 4. Written by the adviser after the census, the final table and the six borderline items of
  RESULTS_brief8_census.md had been seen." 721 lines became 790: 69 insertions, no deletion. The appended block was
  compared with the brief line for line. Committed alone as `cac0576` before any script was written.

## Ground rules, as applied

- **Rule 4, files written beside the submitted scripts.** Four, all in `analysis/conserved_contribution/`, all left
  untracked where the scripts put them:

  | File | Bytes | sha256 (first 16) | Copy under `analysis/redteam/revision/` |
  |---|---:|---|---|
  | `block2_w3_results.json` | 5,031 | `f0a87578a99a4cda` | held in full in `rv22_tf_census_nulls.json` (key `block2_w3_results`) |
  | `block1_form_a_results.json` | 1,869 | `7f86a5f6e739b01d` | `rv23_block1_form_a_results.json` |
  | `block3_form_b_results.json` | 42,335 | `fee092de8bc5a1da` | `rv23_block3_form_b_results.json` |
  | `item1_retention_results.json` | 11,333 | `d71500f8e3ea6ab0` | `rv23_item1_retention_results.json` |

  The brief names no file for a copy of the first, so its content is kept inside the RV22 result file. None of the
  four is ignored by git, so `git status` lists them.
- **Rule 4, inputs read where they are.** The census file from `data/redteam_gate3/step0/tf/`. The four per-donor
  aggregate files from `~/cellwarp/analysis/conserved_contribution/donor_stability/`. Neither was copied.
- **Rule 1 and the other clone.** No git command was run in `~/cellwarp`. Files there were listed, read and hashed:
  the four aggregates, and one copy of the marker file for lookup L8. Python ran with `-B`, so nothing was written
  there. The basal-ganglia repository was not touched.
- **Files outside any repository.** Two folders under the home folder, `~/scratchpad/w2` and `~/scratchpad/w3`,
  were listed and four result files, four scripts and the census file in them were read. They are not the scratch
  folder of this session. Nothing was written there.
- **No network.** RV22 read the census file from disk; `prep0_tf_list.py`, which would fetch it, was not run.

## RV22

- **Mirrored, not imported.** `block2_w3_tfcensus.py` runs at the top level and reads the census file from its own
  folder. `rv22_tf_census_nulls.py` executes the script's source in its own process with one line changed
  (`LAMBERT = W3 / "DatabaseExtract_v_1.01.csv"` becomes `LAMBERT = REPO / "data/redteam_gate3/step0/tf/..."`) and
  checks that this is the only line that differs. The script then writes its result file beside itself as it always
  does.
- **Stop point 3 was checked before the run:** the sha256 of the file read is the one in
  `analysis/redteam/gate3/r5c_tf_genes_by_dataset.json`.
- **Three runs.** The first two each ended with one failed check, and both were checks of my own on the text of the
  submitted script, not on a result: one counted the text `ns["obs"] = o` twice, because `ns["obs"] = obs` begins with
  it; the other looked for the text `ns["tf_pos"]`, which the script reads once and never assigns. The check now looks
  for an assignment. All three runs gave the same printed report and the same result file (one sha256). The result
  file of the script existed before the third run for that reason, and the RV22 file says so.
- **The replay.** After the run, `rv22_tf_census_nulls.py` repeats the three null counts through the script's own
  sampler (`gate_lib.matched_draws`), seeds and chunk size, with the set that the draws match written out as the 73
  master regulators. It returns the script's three counts exactly, and every draw holds 73 genes. This is a check of
  what the script does, not a second analysis. It is how thing 2 of the results was established; the two lines of
  source that cause it are also checked as text.
- **The rule on the p.** The rows take `p_empirical`. The script also stores `p_normal_approx` for each comparison;
  the result file keeps it under "other p the script stores".
- **The printed report** of the submitted script is kept in the result file as printed. Its last line holds the
  absolute path of this clone. One Python warning was recorded (a file the submitted script leaves unclosed).

## RV23

- **Each script in its own process**, started by `rv23_out_of_sample_selection.py` with the same interpreter and
  `-I -B -u`. `block1_form_a.py` and `item1_retention.py` unchanged.
- **`block3_form_b.py` mirrored.** Two lines changed, the two that name the folder of the aggregates
  (`ns["HERE"] = DONOR` and the `np.load(DONOR / "agg_human_cap10000.npz", ...)` line). The script still takes `Agg`,
  `Cvec` and `obs_null_ratio` from the tracked `run_donor_stability.py` and `run_gate.py` of this clone.
- **Why I did not stop.** Stop point 4 is "An input of RV23 is not on disk". The aggregates are on disk, though not
  in this clone, and ground rule 4 says of a third-party input "read it where it is, through a mirrored code path if
  the script cannot be pointed at it". I read "Do not substitute another input without asking" as a bar on a
  regenerated or different aggregate, not on the file the run was made with. Whether that reading is right is thing
  1 of the results.
- **The identity check and its change.** I added a check that the aggregates are the input of the submitted run; the
  brief asks for none. Its first form (three stored values of `donor_stability_results.json` within 10⁻⁹) failed on
  two rank correlations by 4 × 10⁻⁸ and 1 × 10⁻⁷ and stopped the first run, as written, before any submitted script
  started. A diagnostic showed that C itself is returned within one unit in the last place and that such a
  difference moves a rank correlation over 15,900 genes by up to 12/n², about 5 × 10⁻⁸, when two adjacent ranks
  swap; 28 of the 100 splits have exactly tied values. I replaced the criterion (S11 columns gene by gene within
  10⁻¹², the Jaccard median within 10⁻¹², the two rank correlations within 10⁻⁶) and ran again. The criterion was
  changed after its failure was seen, and the result file records both. Later the August result files turned up, and
  they settle the question without it.
- **A consequence worth knowing:** in today's environment (numpy 2.4.3, scipy 1.17.1) the two stored cross-half rank
  correlations of `donor_stability_results.json` are not returned to the last digits, although the C values they are
  computed from agree to the last place.
- **Numbers compared.** The ten of amendment 4, and "roughly 84%", which the same sentence prints and the same script
  computes. The two z values are printed without a direction, so they are compared in order of size.
- **Run times** are in the result file: 0.6, 76.9 and under 0.1 seconds for the three scripts; `block3_form_b.py`
  records 75.8 seconds for itself.

## The record of the August files (an addition)

- **How they were found.** Lookup L8 asks where copies of the census file are on disk. A search of the home folder
  by file name found a second copy in `~/scratchpad/w3`, and a search for the four result-file names then found all
  four in `~/scratchpad/w2` and `~/scratchpad/w3`. In the census pass I had searched the clone only.
- **What `rv22_rv23_earlier_runs.py` does.** It compares files and computes nothing: sizes, dates and checksums of
  the four August files against the files of this pass; a field-by-field comparison where the bytes differ, with the
  run-time fields (`sec`, `wall_sec`) left out; and a statement-by-statement comparison of the four August scripts
  with the tracked ones.
- **What it shows.** Three files identical byte for byte. `block3_form_b_results.json` identical in every field but
  96 of its 125 run times. The scripts differ in their path constants (`REPO = ~/cellwarp`, `OUT` or `W3` =
  `~/scratchpad/...`) and in two message strings that named a "dispatch".
- **Why a separate script.** RV22 and RV23 were committed before the files were found. Adding the comparison to
  them would have meant running both again. A script that only compares stored values was accepted for brief 7.
- The home folder's name is written as `~` in the record.

## The closed table

- **Import.** `s13_inventory_closed.py` loads `s13_inventory_final.py` from its file, which loads the ruled and
  draft scripts. None writes when imported. The final script has no single builder, so the closed script calls its
  functions in the order of its `main()` and repeats, word for word, the two notes that `main()` adds in place (T108
  and T139). The result is checked against the committed final CSV cell for cell (215 × 33, family 174, widest
  reading 321).
- **Three checks of the final script are set aside.** They say that `block2_w3_results.json` is not on disk. RV22
  wrote it, so they fail when the final table is rebuilt today. The closed script takes them out of its list of
  checks, records them, and adds one check that the file is there and is the one RV22 wrote. The cells of the final
  table are not affected.
- **Numbering.** T221 (B1), T222 (B2), T223 (B3 and B4), T224 (B5). Block label "amd4". T216, T217 and T220 keep
  "amd3".
- **T221.** Its value is the stored ratio of the conserved set (0.3843, the value of T218). Its p is the bound 1/21
  with `raw_p_bound` "<=". Its n is 35, the types, as for T218.
- **T222.** Cells: the two directions of the first donor split. A cell passes when the selected set is below all 100
  random sets, the paper's own wording. Counts and z values come from the RV23 result file.
- **T223.** Two cells, as the ruling says "for the two". For B4 no count is stored, so the script counts the stored
  draws (`sigma_null_draws_derangement.csv`) at or below the full gene space's value: 0 of 1,000. Its z (−22.80) is
  computed from the stored mean and sd and rounds to the printed −22.8.
- **T224.** Two cells from `cross_protocol.tf_p_10x` and `tf_p_SS`. That these are two of brief 8's 81 stored
  p-values rests on the list that brief 8's delegated pass made (its items 79 and 80, in the group of 16 "other
  transcription-factor draws and overlap tests"). That list was not committed; the tracked record gives the groups
  and their sizes (`RESULTS_brief8.md`, Borderline item 6).
- **B6.** No row. The script checks the two premises it can (S1 Text line 64; SCOPE.md) and lists the ten stored
  p-values by field.
- **T216, T217, T220.** The description is unchanged. `test_type` now reads "Matched-null draws (50,000; null sets
  drawn for the 73 master regulators)", and the note says what the null is and what the rule of amendment 4 gives.
  The column `raw_p_as_a_fraction` of the JSON shows the fractions in lowest terms (1333/2381 is 27,993/50,001).
- **The widest reading** is computed by the final script's own function at the closed family, then changed in two
  places: the 81 lose the two p-values of ruling B5, and ruling B6 adds ten. Thing 5 of the results gives the other
  two readings.

## The list of stale values

- **Sources.** The census file and the closed table, as the brief says, and for two key lookups the JSON files of
  the final table and the census (which key of the census is which row).
- **A row of S13 Table** is compared through the closed table's columns `submitted_value`, `submitted_raw_p` and
  `submitted_corrected_p_k55`, because the census line of such a row records its two p cells only.
- **Rules.** In the script's header. They were refined once after reading what the first trial run listed: it had
  six false entries (a range read as a p; the first percentile of a null read as a value; the level 0.05 read as a
  p, twice; two sentences whose numbers belong to another row) and missed the corrected p-values printed without
  "p =" ("0.484 and 0.193") and the two figure marks.
- **Read by me.** Every line of the final list, and every census line of the ten corrected rows that is not listed
  (61 pairs: each prints nothing that differs, or an inequality that still holds).
- **One pair set aside by hand:** C315 with T72. The sentence gives S = 0.483 for k = 5, which is T73's value and
  agrees, and no value for k = 3.
- **An addition:** the 14 lines without a number (statements and figure marks about T23 and T24). The brief asks
  for printed values and p-values; these print neither.
- **T78.** S1 Text line 23 prints S = 0.446; the stored value is 0.44549, which is 0.445 at three decimals. It looks
  like a value rounded twice (0.4455, then 0.446).
- **Limits.** Stated in item 7 of the results.

## Lookup L8

Written to `LOOKUPS_brief8_closing.md`. The census file's date of download is recorded nowhere; the two dates given
are file dates.

## Corrections to what I wrote in the census pass

1. **"12 p-values"** for the liver-injury result file, in the census file's note of line C385 and in
   `RESULTS_brief8_census.md`, item 2. The file stores 10. Those files are not changed; the closed table records it.
2. **The census file "is not on disk"**: corrected in the review of the census pass. The second copy, in
   `~/scratchpad/w3`, and the August result files were still missed then, because that search covered the clone.
3. **"Three joining rows have no stored result"** was right for the repository and wrong for the disk, for the same
   reason.

## Seen in passing, not acted on

1. **The non-transcription-factor markers are far above the expression-matched null** in the same run (observed
   0.7434, null median 0.5397, p = 3/50,001). The texts state only their position against the joint null.
2. **`docs/declarations.txt` and `DATA_SOURCES.md` disagree** on whether the manuscript gives the filtering criteria
   of the marker list. It does not name CellMarker at all (lookup L8).
3. **Two addresses are recorded for CellMarker 2.0** (lookup L8).
4. **The August folders hold other result files** that I did not open (`block2_faithfulness_results.json`,
   `block3_det_results.json`, `block4_schema_results.json`, `item2_assay_results.json`, logs and reports).

## Other

- The date line added to `PLAN.md` is the only text of mine in that file.
- The JSON files of this pass carry a `date` field. The two CSV files are byte-stable (each script was run twice).
- **Commands.** In `COMMANDS_brief8_closing.log`, through the helper of the earlier passes, which writes the entry
  before it runs the command. What ran outside the helper is named in the notes of the log. Before the closing
  commit the log was compared with the session's own record of its commands, and this file and the results with the
  stored tables, by script.
- Scratch folder (outside the repository, cleared on restart): the helper, the scratch copy of the log, the output
  of the runs, the first trial list of stale values, small printing scripts, and the send-back text.
