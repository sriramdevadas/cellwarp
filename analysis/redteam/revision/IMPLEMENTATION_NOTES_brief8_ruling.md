# IMPLEMENTATION_NOTES_brief8_ruling.md

What was done differently from a literal reading of the ruling brief or of `PLAN.md`, what was added, and what was not
done. Session of 2026-11-21 in `~/cellwarpnext/cellwarp`, branch `plosone-revision`; the same session that ran brief 8.

Nothing was stopped. Stop point 2 (a premise of a ruling that does not hold in the record) was reached in part for
three rulings; each case is reported in `RESULTS_brief8_ruling.md`, item 8, and the rest was carried on. Stop points
1, 3 and 4 were not reached.

## Flags for the adviser

1. **Ruling 7 rests on a sentence of mine that was wrong.** `RESULTS_brief8.md` (Borderline, item 6) called the 81
   stored p-values "not reported" by the texts. Three of them are reported in S1 Text line 100 ("report that run's
   floor of 1.0 × 10⁻⁵"), and a fourth is printed in S4 Table (CellHint Level 3). The read-only pass of brief 8 had
   noted both ("mentioned in prose, no row of its own"; "printed in S4 Table"); I summarized its list without
   carrying the notes over.
   - What was done: ruling 7 is applied to the 77 for which its premise holds. The four are listed with the evidence
     and stay as the draft has them, with no row. The family of 158 does not count them.
   - One of the four is a test with a printed p and no row of any kind: the filtered transcription-factor pool against
     the expression-matched null. The other three repeat a row's computation (T93, T94, T98).
2. **Ruling 6 speaks of "the descriptive rows of the draft" for V2, G1, C1, G5, A4 and G4. The draft has none.** My
   send-back line of brief 8 ("151 as descriptive rows, 207 if their stored p counted") read as if it had; the results
   file said "Not listed". Step 2, item 2, says no row is added, and the expected count of 17 descriptive rows is the
   draft's, so the ruled table has no row for the six.
3. **Ruling 2 says no p is printed for any other cell of either sweep.** That holds for the prose. S10 Table has a p
   column and prints it for Ward at K = 5, 8 and 10 and for the K = 1 anchor. Those cells stay in T108 under F3 either
   way; the ruling's own decision (K = 20 joins) does not depend on it.
4. **Found beside the rulings: eleven printed p-values with no row.** S1 Table's sheet "Biological Predictors" prints
   ρ and p for 15 features; 11 have no row in S13, in the draft or among the nine items. Brief 3's list (L2) did not
   cover the supporting tables other than S10. None of the eleven has a raw p below 0.05. If they counted, the family
   would be 169 and T189 (headroom 166) would no longer be below 0.05.
5. **Premises about the revised text could not be checked.** It is not in the repository. This applies to "the
   revised text prints all six" (ruling 1), "prints its p" (ruling 2), "prints no p for any of the nine" (ruling 3),
   "does not print the 17-type variant" (ruling 4) and "prints none of their p-values" (ruling 6). For ruling 4 the
   nearest record words it differently: the corrections file proposes "Kendall's W is 0.12–0.15 (p ≥ 0.73)", a range
   over both variants.
6. **Ground (a) for the rows added after submission is taken from the classification or the ruling**, for the same
   reason. Where a PLAN reading rule names the row, (c) is given beside it.
7. **Two existing rows differ from the draft in wording beyond what the brief lists**: one clause of T109's note and
   one parenthesis of T83's description. Both are under "The ruled table" below, with the reason, so that either can
   be undone.

## Step 0

- Clone clean (0 status lines, 0 stashes), `plosone-revision` at `2f739b3a2fd23de5efd1c5e7dcd2c98945201e1a`,
  `195 passed in 1.84s`, `232/232 passed | 0 failed | 0 errors`.
- The brief as pasted is cached by the session tool (`~/.claude/paste-cache/4481a06d89f1a6d6.txt`, 135 lines). Its
  fenced "PLAN text" block, lines 27 to 90, was appended to `PLAN.md` with `sed`, after one line of my own:
  "2026-11-21. Brief 8, amendments 1 and 2. Written by the adviser after the draft table of brief 8 had been seen."
  The form of that line follows the amendment lines already in the file.
- `PLAN.md` went from 575 lines to 642: 67 insertions, no deletion. `diff` of the appended block against the brief:
  identical. Committed alone as `ef58ca8` at 12:21:14, before any script existed. The command log was held in a
  scratch copy until after that commit.

## Rules of conduct, as applied

- **Clone and branch.** All work in `~/cellwarpnext/cellwarp` on `plosone-revision`. No push, no tag, no rebase, no
  other branch touched. No git command was run in `~/cellwarp`, and that folder was not opened. The basal-ganglia
  repository was not read or touched.
- **Files.** New tracked files only under `analysis/redteam/revision/`. The only existing file changed is `PLAN.md`,
  by the append the brief orders. The draft files of brief 8 (`s13_inventory_draft.py`, `.csv`, `.json`,
  `RESULTS_brief8.md`, `LOOKUPS_brief8.md`, `IMPLEMENTATION_NOTES_brief8.md`, `COMMANDS_brief8.log`) are unchanged:
  the ruled script records the sha256 of the three draft table files before and after its run, and none of the seven
  is in `git diff 2f739b3`. Nothing was moved or deleted. No manuscript, supporting, figure or deposit file was
  changed.
- **No network.** None was used.
- **No new analysis except RV20.** RV20 repeats two submitted tests. The ruled script reads stored results. What it
  computes: min(1, 158 × p) and the headroom, with the draft's own functions; counts of cells that pass; and, as
  checks, `spearmanr` on the per-type tables behind T60 and T61 (item 7).
- **Seed 42** in RV20, as in the submitted run. Nothing else here draws random numbers.
- **Python.** Always `.venv/bin/python -I -B`. The ruled script also sets `sys.dont_write_bytecode` before it loads
  the draft script, so that importing it leaves no `__pycache__` beside it. Syntax was checked with `ast.parse`.
- **Commands.** The shell commands are in `COMMANDS_brief8_ruling.log`, through a helper that writes the entry
  before it runs the command. What did not go through it is named in the log: three commands before the helper
  existed, its set-up, the lines that add NOTE and READ entries, the small scratch scripts written with `cat`, and a
  few corrections of the log itself.
- **A correction of the log.** Its NOTE lines first cited entry numbers that I wrote from memory, and nearly all were
  wrong (the first RV20 run is entry 40, not 32, and so on). They were rewritten against the numbered entries before
  the closing commit. The commands and their times were never affected.
- **No delegated passes** were used in this pass. The record of brief 8's read-only pass over block B (in the
  session's scratch folder) was read again for the premise of ruling 7.

## RV20

- **Mirrored, not imported.** `analysis/sensitivity_analyses/layer1_exclusion.py` cannot be imported for its function:
  it is a flat script, importing it runs all three variants and rewrites `layer1_exclusion_results.json` and three
  ranking tables, and `run_variant()` discards the p in any case (line 55). RV20 repeats the statements of that
  script and imports unchanged the two package functions it calls, `procrustes_align` and `permutation_test` of
  `src/cellwarp/procrustes.py`.
- **How the mirror is tied to the original.** The script holds the 30 repeated statements as text and checks that
  each occurs exactly once in the submitted script as it stands (its lines 19 to 78), spacing aside. It then compares
  every number the submitted run stored for the two variants with what the mirrored path returns, and the two
  per-type ranking tables.
- **Result of that comparison.** Counts and the ranking correlation are identical. Of the ten stored numbers per
  variant, six (T82) and five (T83) are identical to the last bit; the others differ in the last digit (largest
  relative difference 8.0e-16). The ranking tables have the same order and magnitudes within 6e-14.
- **The count** of permuted distances at or below the observed one is taken three ways, which agree: as
  `permutation_test` prints it, from its p, and counted again from the null it returns.
- **Only the two tests were run.** The third variant of the submitted script ("full_sanity", no gene excluded) was not
  run: the PLAN text names two tests.
- **Stored beyond the five quantities the PLAN text names:** genes excluded and kept, components, the smallest and
  largest permuted distance, the lines the two functions print, the comparison with the submitted run, the checks,
  and the sha256 of every file read.
- **Warnings from numpy.** In this environment (numpy 2.4.3 built on Apple Accelerate) `numpy.linalg.det` raises three
  floating-point warnings ("divide by zero", "overflow", "invalid value") on every call. A scratch probe over the
  observed pairing and the 10,000 permutations of T82 showed 10,001 of 10,001 calls warning, every determinant
  finite, equal to plus or minus one within 2e-14, and of the sign `slogdet` gives. The script records the warnings
  in its result file (10,004 of each kind per test, the number of `det` calls) with two checks: every distance is
  finite, and the fitted rotation is orthogonal. A null with a NaN in it would have shown as a NaN median; the
  medians equal the stored ones.
- **The script was run four times** while it was written (entries 40, 44, 45 and 46 of the command log: the warnings
  recorded, a printed line reworded). The numbers were the same in every run; the committed output is the last. The
  JSON carries a `date` field.

## The ruled table

- **Import.** The ruled script loads `s13_inventory_draft.py` from its file and calls its `assemble()`. Importing that
  script builds its rows from stored results and writes nothing (its output is behind `__main__`). The ruled script
  first checks that the rows it gets equal the committed `s13_inventory_draft.csv` cell for cell (183 × 29).
- **New rows.** Block "E" (tests added after submission) and label "post hoc" for all seven: RV14 and the K = 20
  run of RV2 are both after submission. Each note says which ruling brought the row in.
- **Exact fractions.** The new rows carry their p as a fraction (3/10,001; 7,412/100,001). An exact p over the 720
  relabelings is written over 720 in the JSON (6/720, not 1/120).
- **Three changes to existing rows beyond what the brief lists.** Each is small, and each is here so that it can be
  undone:
  1. *T109, one clause of the note.* The brief says the two sweep rows are unchanged. Their cells, counts, class,
     description and label are. But the draft note of T109 says "the K = 15 row of block B is its one family member",
     which ruling 2 makes false. The clause now reads "Its family members are the K = 15 row of block B (T70) and, by
     ruling 2 of amendment 1, the K = 20 row (T195)".
  2. *T83, one parenthesis of the description.* The draft said "(1,158 further genes)". RV20 stores the counts: 1,158
     is everything excluded, the 68 ribosomal-protein genes included, so 1,090 are further. The parenthesis now says
     so. See "Seen in passing", item 1, for the sentence of S1 Text behind it.
  3. *T82 and T83, the note and the source.* They take RV20's values, as the brief says; their note also drops the
     draft's sentence "No tracked file stores this p" and gives RV20's numbers in its place.
- **Column names.** The draft already has a column `status` (new, corrected, unchanged). The status the brief asks
  for is in `significance_status`, and its value at 313 in `significance_status_at_313`. The draft's
  `largest_family_with_corrected_p_below_0.05` is kept (filled where the corrected p is below 0.05); `headroom` is
  the same number for every family row with a p, and 0 where the raw p is not below 0.05.
- **"A bound where the raw p is a bound."** Written as "significant after correction (a bound)": the raw p is a
  permutation floor, so the corrected p is known as "at most". No row is in the state "raw p a bound and the
  corrected p not shown to be below 0.05", at 158 or at 313.
- **Status at 313** is the status of each row of the ruled table at that family size. It does not model which
  p-values the widest reading would add: those 155 have no row.
- **The ground of membership** is one column. Its code comes first ("F2 a", "F2 b", "F2 a, c", "F2 c", "F3", "F4",
  "R0") and the basis after a colon. For block B the basis is what the submitted texts print, as brief 3 recorded
  it. T72 and T75 have no p in the prose; their ground cites Fig 2B, whose legend says it gives each cell's p. I did
  not open the figure image.
- **Not recomputed here:** the upper bound of brief 8 (1,417). The ruling pass does not ask for it, and the draft's
  item list counts family rows per test at 151.

## The premise checks (item 8)

- **What was read:** every place where the three submitted texts print a p or speak of a p-value or a floor (129
  matches of the search pattern: 95 in the manuscript, 31 in S1 Text, 3 in S2 Text); the supporting tables on disk
  (S3, S4, S5, S7, S9 and S10 in full; the workbooks S1, S2 and S6 by their sheet headers and a search of every cell
  for a p, a correlation or an obs/null, with the two sheets of S1 that print a p read in full; S8, S11 and S14 by
  their columns; S12, the software list, and the second S9 file were not opened); the corrections file; the stored
  results behind each ruling.
- **How it is stored.** The ruled script reads the passages again and stores each premise with the text found
  (`item_8_premises`), so the evidence does not rest on my reading alone. Whether a premise "holds" is a pattern
  match on those passages; the judgement on what follows is in the results file.
- **Not read:** figure images. Figure legends are part of `manuscript_combined.txt` and were read.
- **A first count was wrong and was corrected before the results were written.** The script first matched the
  features of S1 Table's predictor sheet to rows by printed value and found twelve without a row. "Mean expression
  level" is one of T47's eleven sub-tests (the same per-type column), so the number is eleven. An intermediate
  version matched by p alone and paired another feature with a sub-test of T48 that has the same p by coincidence;
  the match now requires the same column. Commit `4c9f9c7` holds the corrected JSON.

## Seen in passing, not acted on

1. **S1 Text line 23** says obs/null goes to "0.479 with an additional MSigDB housekeeping set of 1,158 genes". RV20
   counts 1,158 genes excluded in all in that variant: 68 ribosomal-protein genes and 1,090 further housekeeping
   genes. The housekeeping list has 1,129 symbols, 1,096 of them in the gene space, six of which are also
   ribosomal-protein genes. S7 Table's column `genes_excluded` gives 1,158 for the variant, which is the total.
2. **T60 has the same ρ and p, to the last digit, as one of T47's sub-tests** (mouse mean expression against the
   residual: +0.041736694677871146, p = 0.8118393458822922; T60 is −0.0417… against rank). They are not the same
   test: the two per-type vectors (Smart-seq2 fraction, mean expression) have a rank correlation of 0.519 with each
   other. Two rank correlations without ties at n = 35 can only take the values 1 − Σd²/7,140, and both have
   Σd² = 6,842. A reader who compares the tables may take it for a duplicate.
3. **S3 and S4 Tables print the "original" CellHint ranking correlation** (ρ = −0.386, p = 0.156, n = 15) and call it
   superseded by T27. It has no row; T27 is the computation that replaced it.
4. **The submitted S13 footnote ends** "Intermediate unharmonized values discussed in the manuscript text are
   documented in S4 Table rather than the unified test inventory". That sentence is the submitted table's own account
   of the S4 rows, Level 3 among them.

## Other

- The date line added to `PLAN.md` is the only text of mine in that file.
- Both JSON files carry a `date` field, so rerunning a script changes one line of its JSON; the ruled CSV is
  byte-stable (checked by running the script twice).
- Scratch folder (outside the repository, cleared on restart): the helper, the scratch copy of the log, small scripts
  that print lines of the submitted texts or parts of the JSON, the determinant probe, the table generator for the
  results file, and the send-back text.
