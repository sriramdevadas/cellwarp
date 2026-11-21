# IMPLEMENTATION_NOTES_brief8.md

What was done differently from a literal reading of brief 8 or of PLAN.md, what was added, and what was not done.
Session of 2026-11-21 in `~/cellwarpnext/cellwarp`, branch `plosone-revision`.

Nothing was stopped. Stop point 1 (Step 0) and stop point 2 (family above 400) were not reached. Stop point 3 was
reached for one row (T28) and, as the brief says, it was reported and the rest carried on.

## Flags for the adviser

1. **Rule 3 could not be met as written for 23 family rows.** It asks that a correlation's p be "recomputed from its
   stored per-type vectors". For the 20 cross-atlas correlations of the five alternative measures (T111 to T130) and
   the four adjusted values (T131 to T134) the vectors are not stored, with one exception (T118, pan-Census
   gene-standardized, whose two vectors RV18 stored).
   - What is stored: test 1b and RV10 keep ρ at three decimals, n and the two intervals; RV18 keeps the three
     one-arm gene-standardized values and the four adjusted values at full precision. `STATE.md` (item 10 of its
     summary) had already noted that the Gate 1 result files of 1a, 1b and 1c keep summary values only.
   - What was done: the p is computed from the stored ρ and n by the formula `scipy.stats.spearmanr` applies
     (t = ρ·√((n − 2)/((1 + ρ)(1 − ρ))), two-sided, n − 2 degrees of freedom). This uses stored numbers only. The
     script checks on all 30 rows where vectors are stored that the two routes give the same p.
   - For the 16 rows whose ρ has three decimals the table gives the p at that ρ. `RESULTS_brief8.md` (facts, item 1)
     gives its range over the rounding interval and the p at the one untied Spearman value that rounds to the stored
     ρ. That value is unique in every row, and equals the full-precision ρ in the four rows where one exists.
   - What was not done: rebuilding the vectors from the stored centroid tables with the functions of the 1b and V3
     scripts (as RV16's control and RV18 did for their own purposes). It would give every p from vectors, but it is a
     rerun, and ground rule 3 says no new analysis. If the adviser wants it, it is a short brief: the functions are
     imported unchanged and the rebuilt ρ must equal the stored ones.
2. **Two family rows of block B have no stored p at all: T82 and T83** (Layer 1 after gene exclusion). The submitted
   texts print "each p < 10⁻⁴". `analysis/sensitivity_analyses/layer1_exclusion.py` line 55 discards the p
   (`_, null = permutation_test(...)`); the results JSON, S7 Table and every other tracked file hold obs/null and the
   null median only. The table carries the printed bound, marked "NOT STORED" in `raw_p_how`, so that the family has
   its two rows and their status is visible. Storing the p needs the script rerun with the p kept.
3. **Two submitted family rows have no stored number: T60 and T61.** `CROSSWALK.md` says of T60 "Not persisted as a
   scalar". Both are recomputed in the script with `spearmanr` from per-type tables, which rule 3 allows for a
   correlation; both round to the printed values. T61's human Smart-seq2 fractions exist only in the brief 3 lookup
   `l3a_primary_cells_per_type.csv`, not in the deposit. Both printed values are correlations with the residual
   rank, not with the residual magnitude that the row descriptions name; the sign is the opposite for the magnitude.
4. **T07 and T08 change status without any recomputation.** The stored Mantel p is the 10,000-permutation floor; the
   submitted table printed "< 0.001" and "< 0.055". Rule 3 makes the stored value the raw p, so both rows are below
   0.05 after correction (≤ 0.0151 at 151; ≤ 0.0055 at 55).
5. **The adjusted correlations.** F1 words the p as that of the same correlation on the same vectors by the function
   of T25 to T28, which has n − 2 degrees of freedom. A partial correlation with three covariates would have n − 5.
   The table follows F1; each adjusted row's note gives the other p. No row changes side of 0.05.
6. **Borderline rows** are in `RESULTS_brief8.md`, Step 2, item 4: nine items, each with the family size under the
   other reading. The one that follows directly from an earlier reading rule is the six k = 1 cells of RV14 ("Reported
   as found, with its p, for each version"), which would make the family 157.
7. **S1 Text line 98** says the transcription-factor module "is evaluated outside the k = 55 Bonferroni family".
   Block B puts its tests in the family (T92 to T95). The table follows block B.

## Step 0

- Clone clean (0 status lines, 0 stashes), `plosone-revision` at `f334163eafef88b7670bd0cfdbcc30bec70bdac4`,
  `195 passed in 2.33s`, `232/232 passed | 0 failed | 0 errors`, `md5sum -c reproduce/MANUSCRIPT_MD5` 3 of 3.
- The brief as pasted is cached by the session tool (`~/.claude/paste-cache/cc0e51283427dfea.txt`, 12,555 bytes). Its
  fenced "PLAN text" block, lines 30 to 108, was appended to `PLAN.md` with `sed`, after one line of my own:
  "2026-11-21. Brief 8. Membership and reading rules written by the adviser before the table below existed." The
  form of that line (date, the brief's phrase, a full stop) follows the brief 7 line already in the file.
- `PLAN.md` went from 493 lines to 575: 82 insertions, no deletion. `diff` of the appended block against the brief:
  identical. Committed alone as `06853f5` at 10:09:22, before any script existed. To keep that commit to `PLAN.md`
  alone the command log was held in a scratch copy until after it, as in brief 7.

## Rules of conduct, as applied

- **Clone and branch.** All work in `~/cellwarpnext/cellwarp` on `plosone-revision`. No push, no tag, no rebase, no
  other branch touched. No git command was run in `~/cellwarp`, and that folder was not opened. The basal-ganglia
  repository was not read or touched: nothing in this brief needed it.
- **Files.** New tracked files only under `analysis/redteam/revision/`: `s13_inventory_draft.py`, `.csv`, `.json`,
  `RESULTS_brief8.md`, `LOOKUPS_brief8.md`, this file, `COMMANDS_brief8.log`. The only existing file changed is
  `PLAN.md`, by the append the brief orders. Nothing was moved or deleted. No manuscript, supporting, figure or
  deposit file was changed; the S13 workbook was read, not written.
- **No network.** None was used.
- **No new analysis.** The script reads stored results. What it computes:
  - `scipy.stats.spearmanr` on stored per-type vectors (24 rows) and its formula on a stored ρ and n (23 rows);
  - min(1, 151 × p), and the largest family below 0.05 (exact fractions);
  - counts of cells that pass, for the pass-rate rows.
  The one computation outside the script is in lookup L6(b): the cumulative variance of the retained components of
  the corrected pan-Census run, from the two stored corrected centroid tables with the deposited function (see
  Lookups below). It is flagged there as computed here.
- **Python.** Always `.venv/bin/python -I -B`, so no bytecode was written into the repository. Syntax was not checked
  with `py_compile`. `git status --ignored` shows no new ignored file under `analysis/redteam/revision/` other than
  the command log, which `.gitignore` covers by `*.log` and which is added with `-f`, as in the earlier briefs.
- **Commands.** Every shell command is in `COMMANDS_brief8.log`, through the same helper as brief 7 (`S/runlog`).
  The entries that did not go through it are named in the log: the six before the helper existed; the set-up of the
  helper; the `cat >>` calls that add NOTE and READ lines; a handful of status checks on the delegated passes; and
  one `sed -i` that corrected a wrong clock time in a NOTE of my own ("about 10:40" for the start of the delegated
  passes, which was 10:14).

## The script and the table

- **One script, three outputs.** `s13_inventory_draft.py` builds the rows in the order the brief sets (the 64
  submitted rows, then B, C, D, E from T70), numbers them, counts the family, corrects, and writes the CSV and the
  JSON. The JSON also holds the summary, the two reading rules applied, the upper bound with its items, the 16
  rounded-ρ rows, the 174 checks with their outcomes, and the sha256 of each of the 84 files read (all tracked).
- **Where each stored result lives** is written into the script as two tables, `SOURCES_T` (the 55 submitted family
  rows) and `SOURCES_B` (the 29 tests of block B). They were located by a delegated read-only pass (next section).
  The script evaluates every locator when it runs and compares the stored number with the printed one: a wrong
  locator fails the run or shows as a disagreement. For the rows of blocks C, D and E the paths are in the builder
  functions and were read by me from the result files of briefs 3 to 7.
- **"Rounds to the printed value".** A stored number agrees with a printed cell if it lies within half a unit of the
  last printed decimal (or equals it at the printed significant digits for a value in scientific notation, or lies
  below a printed bound). The workbook holds numbers, not text, so trailing zeros are not available; 0.81 is read at
  two decimals.
- **Columns added to the brief's list:** `block` (A to E), `category` and `test_type` (the submitted table's own
  columns), `raw_p_bound` and `corrected_p_bound` ("<=" for a permutation floor, "<" for a printed bound),
  `raw_p_below_0.05`, `corrected_p_below_0.05`, `largest_family_with_corrected_p_below_0.05`, and for the submitted
  rows `submitted_raw_p_stored` and `submitted_raw_p_reproduced` (the stop point 3 check, row by row).
- **`status` and `label`.** `status`: unchanged, corrected, new, and "unchanged (relabelled)" for T51 and T52.
  `label`: "post hoc" for the 79 rows of block E; "post hoc in part" for the two sweep rows of block D, with the
  values of K that RV2 added; "performed, not reported" for T51 and T52. The submitted table's own Status column
  (Confirmatory, Exploratory, Diagnostic) is carried in each submitted row's note.
- **A floor stays a bound.** A stored p equal to 1/(permutations + 1) is written with `raw_p_bound` "<=" and its
  corrected p likewise. "Largest family" for such a row is the largest k with k/(permutations + 1) below 0.05: 500
  for 10,000 permutations.
- **Descriptive rows of block E.** The classification names nine items; the table has 13 rows, one per quantity, in
  the same order. Values of V6, V7, 1e, 1d and V4 are taken from `l2_postsubmission_tests.csv` (brief 3), which
  already gives each test's statistic, value and source field.
- **What counts as a cell in each pass-rate row** (F3), since the brief does not define it:
  - T102: the 36 cells of S14 Table (three of them are the family rows T99 to T101).
  - T103: the 24 cells of the *Macaca mulatta* restriction. T104: the 36 cells of the ontology restriction, strict
    reading (the only one stored).
  - T105: the 27 rows RV6's item 13 reads (log-length regression, three primate pairs, three parameterizations,
    k = 1, 3, 5), post-rotation residualized p. The note gives the count over all 108 residualized p-values.
  - T106: the six post-rotation p-values at k = 5 of the well-sampled-type restriction.
  - T107: one test per type, pair and length measure under the unscaled weighting, 318 in all. The result file
    stores the share of types below 0.05 for each pair and measure (1.0 in all six), not each p.
  - T108, T109: the 20 values of K of each sweep, the family cell included.
  - T174: the 12 adjusted label-shuffle cells of RV14 at k = 1 and 3. T175: the 99 cells of RV15's three versions
    that are not family rows.
- **Choices inside blocks.** G3's family row is the log1p CP10K fit, the one G3's own rule reads. The five
  alternative measures are in the order of RV10's table; the four pairs in the order Sun2023, PanSci, CellHint,
  pan-Census. RV7's 18 rows are pairing by measure by unadjusted and adjusted. RV16's four rows: the reading
  amendment 1 fixes first (human, mouse), then the other.
- **T90** (the within-human control) is a new row with a corrected value. Its `submitted_*` columns hold what the
  submitted texts print and the deposit stores (0.728, p = 0.0030), since the brief asks for the submitted value
  beside the new one for a corrected value.
- **T14.** Of its two stored values the table uses the one the producer's summary calls canonical (0.012799), which
  the printed 0.013 reproduces; the other (0.012499) is in the row's note.
- **The upper bound** needs a definition of "every single p-value of every listed post-submission test". Used: every
  further p-value that the stored result of such a test holds for the normalization and reading the paper reports,
  and one for every correlation it reports with an interval. Not counted: reproductions of deposited values,
  superseded columns, the two other columns of RV6. The items and counts are in the JSON (`upper_bound.items`).

## Delegated reading passes

Three read-only subagents of this session located the stored results, as in briefs 3 and 4: A1 (submitted rows T01
to T33), A2 (T34 to T69), B (the 29 tests of block B, and any further cell stored beside them). Each was given the
ground rules in writing: read-only in this clone, no network, read-only git here and no git in `~/cellwarp`, Python
only as `.venv/bin/python -I -B`, no repository script run or imported, writing only into its own scratch folder,
and a record of every shell command.

- **What came back and how it was checked.** Each returned a JSON of locators with the stored numbers at full
  precision, and each re-evaluated its own locators with a second script (204, 352 and 639 checks, no failure). I did
  not take the numbers from those files: the locators were turned into the two source tables of the script, and the
  script reads every value itself. Their summaries were then compared with the script's output. Of the 55 submitted
  family rows, 52 have a stored p, T11 has none by design, and T60 and T61 have no stored number (flag 3). Of the 29
  block B tests, 27 have a stored p; T82 and T83 do not (flag 2).
- **Checked by me directly, beyond the locators:** line 55 of `layer1_exclusion.py` and the keys of its results JSON
  and of S7 Table (flag 2); the ratio to the null mean in `parent_child/run.py`; the "p = 0.816" line of
  `census_replication_summary.md`; the two stored values of T14 and the note that ranks them; S1 Text lines 52, 58
  and 98; the per-type tables behind T60 and T61.
- **Reported by the passes and not checked by me:** the remarks on provenance in the facts of `RESULTS_brief8.md`
  (item 8) and under "Seen in passing" below, such as "no tracked writer" or "one-sided".
- **Their departures from the instructions I gave, as they reported them.** A2 ran `git rev-parse` twice in this
  clone (read-only; not among the commands I had named). A1 ran one `find` over the working tree, `data/` pruned,
  metadata only. B recomputed four stored values in memory from tracked files with third-party libraries (the dip
  test, two Spearman correlations, counts from four null arrays), as checks; A2 did the same for some rows. None of
  these recomputed values is used: the script takes T60 and T61 from the per-type tables itself. Each pass used
  `git --no-optional-locks`. None wrote inside the repository.
- **Their commands** are appended to `COMMANDS_brief8.log` as blocks A1-n, A2-n and B-n, from their own records.

## Lookups

- **L6(a)** reads two tracked tables and one tracked result file; nothing is computed. Gene symbols were mapped to
  Ensembl ids through `data/phase1/orthologs_human_mouse.csv`, as RV8 did. "On the same gene space" is taken from
  the macaque script itself: it restricts the Tabula Sapiens table to the macaque columns and does not renormalize.
  The twelve rows of both tables are given for context, beyond the one row the brief asks for.
- **L6(b).** The count of retained components (23) is stored. The cumulative variance at that count is not stored
  anywhere: `pca_reduce_centroids` prints it, and RV10 captured the printed lines without keeping them. It was
  obtained by calling that function on the two tracked corrected centroid tables. As a check that these are the
  inputs of the stored run, `procrustes_align` on the result returns the stored distance exactly when the tables are
  read in single precision, as RV10 held them. This is a small computation, not a lookup in the strict sense; it is
  stated as such in `LOOKUPS_brief8.md`.

## Seen in passing, not acted on

1. S1 Text line 58 reads "hepatocyte reverses from most-conserved (rank 12/12) to most-flexible (rank 1/12)". L6(a)
   bears on it: the macaque row labelled hepatocyte has the highest PTPRC and CD3E of the twelve macaque rows.
2. S1 Text line 52 says the pan-Census retained component count "is recorded in no tracked artifact". For the
   corrected run it is now recorded (L6 b).
3. Reported by the delegated passes, not checked here:
   - S1 Text line 19 describes Scheme A as z-scoring "across the 35 centroids"; the script and manuscript line 331
     say 70.
   - `CROSSWALK.md` names `reconstruct_macaque_pipeline.py` for T12 and T14; the writers are
     `reconstruct_qu12_and_hm_control.py` and `reconstruct_qu_pipeline.py`.
   - For T31, `35type_rigidity_correlation.csv` and `layer_correlation_results.json` agree on the row's cell (k = 3,
     before rotation) and differ on another (k = 5, after rotation: −0.2162 against −0.2207).
   - T49 and T50 are stored against a "rigidity score" that is minus the residual; T53's stored file carries a
     `convention` key its tracked writer does not produce.
   - The result files of T36 and T37, and the array of draws behind T39, have no tracked writer. `output/t3g/`
     (T51, T52) has no producing script in the repository.
   - The transcription-factor census comparison of S1 Text line 96 ("0.53") is computed by a script whose output
     file is neither tracked nor on disk.
4. The submitted S13 footnote says of T34 and T35 that a per-type test "is a pass-rate rather than a single inventory
   p-value, and is not reported in this paper". It has no row and none was added.

## Other

- The date line added to `PLAN.md` is the only text of mine in that file.
- The JSON carries a `date` field, so rerunning the script changes one line of it; the CSV is byte-stable.
- Scratch folder (outside the repository, cleared on restart): the helper, the scratch copy of the log, the three
  delegated passes' folders, the table and source-map generators used while writing the script and the results file,
  and the send-back text.
