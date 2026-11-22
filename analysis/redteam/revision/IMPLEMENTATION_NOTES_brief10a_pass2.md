# IMPLEMENTATION_NOTES_brief10a_pass2.md

Paper PONE-D-26-42571, major revision. Engineer brief 10A, second pass (the review copy rebuilt from the second
issue of the input files), 2026-11-22. These notes say how the work was done and what a reader of the build should
know before trusting it. The results are in `RESULTS_brief10a_pass2.md`, the points to confirm in
`TO_CONFIRM_brief10a_pass2.md`, the commands in `COMMANDS_brief10a_pass2.log`.

## 1. The session and step 0

The pass was done by the session that ran the first pass of brief 10A, which had closed with `a2f344a`. It has its
own command log and its own helper, with entries numbered from 1.

- The clone was clean apart from the four untracked result files of `analysis/conserved_contribution/`, on
  `plosone-revision` at `a2f344a`; the two checks gave 195 passed and 232 of 232.
- The plan text was not typed. A script cut it from the brief as pasted (the 31 lines between the two fences under
  "PLAN text") and appended it to `PLAN.md` under a date line in the form of the earlier ones, then checked that the
  appended block equals the block of the brief and that the file before the append is unchanged. It was committed
  alone (`e6b7f9b`). Until that commit the command log was kept outside the repository, so that no other file was
  written first; the log says so in a note.
- The three input files were in `~/Downloads/` under their own names. Each was identified by its size and sha256,
  copied byte for byte into `inputs/` (the first two over the first issue) and committed alone (`41ce752`). The
  first issue of the two text files is at `fec8154`.

## 2. The texts (Part 1)

- The parser and the two apply scripts of the first build read and applied the second issue without a change. The
  counts are those the brief expects: 51 entries and 36 OLD strings in the main text, 15 caption entries, 36
  entries in S1 Text, 2 in S2 Text.
- One script changed: `text/src/check_revised_texts.py` has a new function with two checks for each file, six in
  all (the first build had 17 checks, this one has 23). A square bracket is a placeholder if it is not a citation
  and does not stand in the submitted file, that is, if an entry brought it in; none may remain. An em dash may not
  stand in the manuscript at all (the DOCX builder stops on one); in S1 Text and S2 Text the check is that no entry
  brought one in: each dash, with the twelve characters on either side of it, must stand in the submitted file.
  S1 Text has six em dashes, all in words that stand as submitted.
- The reference map is the file of the first build, byte for byte.

## 3. The tables (Part 2)

- **S10.** The number of relabelings of a row is computed from the group sizes that the row shows, as a product of
  factorials in exact integer arithmetic, and written in full (the K = 1 row has 41 digits). The rule for "equal"
  was fixed in the script before it was run: the integer must equal a stored integer exactly; a logarithm must agree
  with a stored logarithm to within 1e-9 and as written at three decimals. No comparison failed; the largest
  difference between two logarithms is 3.6e-15. The comparisons are written to `tables/S10_Table_rule1_check.csv`,
  one line for each row and stored value. If a row had failed, the script would have stopped before writing
  anything.
- **S13.** `tables/src/apply_s13_public_changes.py` applies the adviser's file. Four things to know:
  - It does not start from the working files. It reads the public table and the two wording files of the first
    build from the repository (`git show a2f344a:...`), so that it gives the same result whenever it is run, and it
    prints the first sixteen digits of the sha256 of each. It therefore needs the history of the branch.
  - It checks all 335 rows first and writes nothing if one does not apply as stated. Two cells are named by more
    than one row (the Value cells of T209 and T210); those rows are applied one after another, each tested on the
    cell as the rows before it left it.
  - The changes are written into the two wording files, which stay the one source that `build_S13.py` reads. A
    description or a note goes into `s13_public_text.csv`; any other cell into `s13_public_text_other_cells.csv`.
    That file used to hold only reworded cells of columns that the closed table has. It now also holds the cells
    Status and Figure/Table, under those two names: Status for the 155 entries added in revision, Figure/Table for
    the same entries and for T51. With four cells of Statistic and Value that the changes file rewords and that
    the file did not hold before, that makes 315 new rows, which is why it has 329 rows where it had 14.
    `build_S13.py` reads Status and Figure/Table from it where it holds them, and from the submitted table
    otherwise, and stops if a cell of either column is empty.
  - `tables/src/s13_public_changes_applied.csv` records every row of the changes file: the cell in the first build,
    before the row and after it, and where the new cell is kept.
- **S15, S16, S17.** As ruled. The measure names of S16 are taken from a function of `build_S15.py`
  (`measure_labels`), which reads them from the sentence of section 16 of S1 Text; before, that reading was inside
  the main function of `build_S15.py`. `build_S16.py` needed one more change that the brief does not name: it reads
  the two atlas labels from the caption of S16 Table, and the second issue of that caption sets a parenthesis
  between "Cortex" and its colon.
- **The other tables.** `tables/src/compare_with_first_build.py` reads every file of `tables/` at `a2f344a` and as
  it stands, writes `tables/first_build_comparison.csv`, and ends with status 1 if a table that was not to change
  changed, or if one of the five changed in a cell that the brief does not rule. Only the build scripts of the
  five changed tables were run in this pass. S1, S14 and S18 Tables were not rebuilt and the ten byte copies (S2 to
  S9, S11 and S12 Tables) were not copied again; they are the files of the first build.

## 4. The fields (Part 3)

The three new rows are in `fields/src/da_entries_from_brief_pass2.md`, cut from the pasted brief by a logged
command, and are applied after the seven rows of the first brief. `build_declarations.py` learned two forms of row
that the first table did not have: a new entry "after the entry that begins" quoted words, and a change of quoted
words inside a named entry "as revised", where the words must occur exactly once in that entry. The report still
shows the row of the first brief that left the MSigDB entry; the first row of the second pass then rewrites it.

## 5. The review copies (Part 4)

- **The widths of Table 1.** The first build gave each of the six columns 1 in and left the table to the automatic
  fit. The widths are now fixed in the builder copy (change 10 of its header) at 0.85, 0.90, 0.70, 1.10, 1.30 and
  1.15 in, with a fixed table layout. They were chosen by measuring, in Times New Roman 12 pt (bold for the header
  row), every piece of every cell that cannot break, a word or the part of a word up to a hyphen, and giving each
  column the room that makes its widest piece take about four fifths of it. The text block is 6.00 in wide, because
  the canonical builder keeps side margins of 1.25 in, and the widths add up to it; the builder copy refuses widths
  that do not.
- `review/src/check_table_widths.py` makes that measurement on the written file and writes
  `review/table1_widths_check.txt`. It is arithmetic on glyph widths read from the font files of this machine, not
  a rendering: it cannot show the page as another program sets it. Its last line says how much wider than Times New
  Roman a font could be before a piece stops fitting (22%).
- One word was added to the builder copy's list of words that are not a genus: "Reactome", for the pair "Reactome
  pathways" that the second issue brings into Methods. The guard stopped the first build attempt on it, as it is
  meant to.
- The marked-up copy and the line map were rebuilt by their scripts unchanged. The Table 1 of the marked-up copy
  therefore still has equal columns left to the automatic fit; this is reported as a place seen while building.

## 6. The points to confirm (Part 5)

Scripts under `analysis/redteam/revision/`, to be run in this order: `brief10a_pass2_stale_checklist.py`,
`brief10a_pass2_number_trace.py`, `brief10a_pass2_to_confirm.py`, then `brief10a_pass2_results.py`.

- The checklist of stale values is the script of the first pass, run unchanged through a wrapper that only gives
  the output another name, so that the record of the first pass stays as committed.
- The number trace compares each entry's lines in the second build with the same entry's lines in the first build
  (read from the repository) and looks up the numbers that are new. It uses the lookup of the first pass. A lookup
  by value has a known weakness, and this pass met an instance of it: the "100" of "100 replicates each" was
  "found" in a field that has nothing to do with it (a count of cells in the inventory). For that reason the
  numbers of the changed main-text fences are each checked against their own field in the to-confirm script, and
  the wide lookup is not relied on for a verdict.
- Rows of the to-confirm file beyond the 19 points of the input files:
  - Item 1 has 11 rows for the 10 points of the first pass that did not hold or could not be told, because the
    point on M166 has two parts with different answers (the deposit, and the sentence on the two
    parameterizations). The first point of the first pass (every number of the main text against its result file)
    is listed as "cannot tell": the second issue does not change it and does not claim to answer it in full; its own
    point 4 asks the same question of the changed fences, and that holds.
  - Item 2 uses "holds" for an item that is settled: gone from the second build, or kept as the adviser ruled. The
    value column says which.
  - Item 3 rests on three things for each row: the lines of the gate 2 script that read the basal-ganglia data, the
    result file that the closed inventory names for the row, and the dates on which that result file and the
    recovery of the counts entered the repository.
  - Item 4 lists four places. One of them is in the adviser's own words (the notes of T209 to T211 and T213 say
    "the matrix as distributed" where the scripts used values converted from it); it is reported and the notes were
    applied as given, because the statement of the brief covers both.

## 7. Things that could be mistaken for faults

- Several scripts of this pass read the first build with `git show a2f344a:...`. That is deliberate: the first
  build is the reference of the brief, and reading it from the history keeps the scripts repeatable after the
  working files have changed.
- `tables/first_build_comparison.csv` gives the md5 of each file as it stood when the comparison ran; the results
  script checks that these are still the md5 of the files before it uses the comparison.
- The two DOCX files differ in bytes between builds, because the archive stores the time of writing; their text is
  what is checked. `tables/S13_Table.xlsx` is written with a fixed date and rebuilds to the same bytes.
- In `S10_Table.csv` the K = 1 anchor and the two K = 1 sweep rows show the same number of relabelings (35!),
  because they are the same partition.
- The first-pass files `RESULTS_brief10a.md`, `TO_CONFIRM_brief10a.md`, `stale_checklist_brief10a.csv` and
  `number_trace_brief10a.csv` are not changed by this pass.

## 8. What was read outside the repository, and what was not touched

- Read: the three input files in `~/Downloads/`; the brief as pasted, in `~/.claude/paste-cache/` (to cut the plan
  text and the table of Part 3 from it, and to compare the sizes and the sha256 of the input files with its table);
  the two font files of Times New Roman under `/System/Library/Fonts/Supplemental/`; the transcript of the session,
  for the audit of the command log; the engineer's own scratch folder and working notes.
- Not touched: no git command was run in `~/cellwarp` and no file there was opened; the basal-ganglia repository was
  not opened. No network request was made; no analysis was run; nothing was pushed, tagged or deposited; no other
  branch or clone was changed. The folder `figures/` of brief 9 was not touched.
- No tracked file outside `analysis/redteam/revision/` and `docs/submission/plosone/revision/` was edited, moved or
  deleted. Inside `analysis/redteam/revision/`, the only file of an earlier pass that changed is `PLAN.md`, by the
  append of step 0.

## 9. The command log

Every command that built, checked or committed something went through a helper that writes the command into
`COMMANDS_brief10a_pass2.log` before running it. Scripts were written and corrected with the editor's file tools
and with short patches that replace an exact text. Those, the reading of files with the editor and the commands
that ran outside the helper (the clock, looks at the log and at the scratch folder, the audit of the transcript)
are accounted for by kind in the closing block of the log, with counts taken from the transcript of the session.
The commands that follow the closing commit (the two checks on the tip, the zip, the message) are in a script whose
text stands in that block.

## 10. The review before closing

`RESULTS_brief10a_pass2.md` is assembled by `brief10a_pass2_results.py`. Its numbers are read from the records of
the build, and a sentence that names a count or a state is written only after the script has found that count or
state; where it does not, the script stops. `TO_CONFIRM_brief10a_pass2.md` is written by its script in the same
way. For the sentences of these notes, which are written by hand, a scratch script printed the facts behind them
(the rows of the wording files, the record of the S13 changes, the record of rule 1, the two DOCX files of both
builds, the lines of the scripts described, the widths of the declarations, the three `.diff` files against a
fresh comparison, the reference map), and the notes were read against its output and corrected in six places
before the closing commit.
