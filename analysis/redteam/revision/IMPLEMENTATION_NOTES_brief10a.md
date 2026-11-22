# IMPLEMENTATION_NOTES_brief10a.md

Paper PONE-D-26-42571, major revision. Engineer brief 10A (the review copy of the revised paper, built by copy),
2026-11-22. These notes say how the work was done and what a reader of the build should know before trusting it.
The results are in `RESULTS_brief10a.md`, the points to confirm in `TO_CONFIRM_brief10a.md`, the commands in
`COMMANDS_brief10a.log`.

## 1. Two sessions

The brief was started twice. A first session wrote the plan block of the brief into `PLAN.md` and committed it alone
(`add239a`), ran the two checks and began a lookup; the author stopped it at 13:35 (its entries are 1 to 42 of the
command log). The second session began at 13:36, says so in a note in the log, and did everything else. It checked
step 0 again before building: `add239a` holds `PLAN.md` alone, and the block equals the brief word for word.

Nothing of the first session was reused unchecked. It left drafts and lookups in its scratch folder; one lookup was
wrong (it named a line of `gseapy/enrichr.py` as the place the Enrichr library is fetched from; the call goes through
`gseapy/parser.py`, `get_library` and `download_library`). Every fact that the results give about the gene-set
libraries was read again from the code.

## 2. The texts (Parts 1 and 2)

- `text/src/proposed_inputs.py` reads the two input files into entries. Three scripts use it:
  `apply_main_text.py`, `apply_supporting_text.py` and `check_revised_texts.py`. No string of manuscript text is typed
  in any of them; every OLD, NEW, `Submitted` and `Replace with` string comes from an input file.
- Each apply script finds every string first and writes nothing unless every string of the file is found exactly
  once. All replacements of a paragraph are made at once on the submitted paragraph, so one replacement cannot
  create or destroy the place of another.
- Decisions that the input files left to the build, all visible in the logs beside the text files:
  - Title page: the affiliation number is the superscript-one character (the text file's own way of writing a
    superscript) and the asterisk a plain asterisk; `text/manuscript_structure.json` tells the DOCX builder that the
    asterisk of the author line is a superscript. The line "Authors:" is dropped, as the journal's sample has none.
  - The section banners are in sentence case. The line that marks the title page is kept as a marker and is not
    printed.
  - Table 1 stands in the text file between two marker lines, its cells separated by a TAB, its title on the line
    above and its legend on the line below.
  - The four new captions (S15 to S18 Table) are split as the others are: the label and first sentence are the title
    line, the rest the legend line.
  - The references are numbered in order of first citation, legends and Table 1 counting where they stand.
  - S1 Text cites by author and year (the submitted file has no bracketed number), so `[ref A]` and `[ref B]` there
    became ", Lambert et al. 2018" and ", Zhang et al. 2019".
  - The entry for S1 Text line 19 has a second paragraph that is a note to the engineer; it is logged and not put
    into the text.
- `check_revised_texts.py` is a second reading that shares no code with the apply scripts beyond the parser: it
  rebuilds the expected lines one entry at a time, accounts for every line, and maps every citation back through the
  reference map.

## 3. The tables (Part 3)

- Ten tables are byte copies (`copy_tables.py`, `byte_copies.csv`).
- Every other table is written by a script of `tables/src/` that reads stored results only. Each value written is
  recorded in `tables/table_values.json` with the file and field it was read from. The rule for a value that no
  result file stores is the brief's: the cell is left empty and listed in the same file. Nothing was computed to
  fill a cell; the one exception is stated in the results (three group counts of the lineage row of S10, counted
  from the stored block sizes).
- S13 Table. The public table is made from `s13_inventory_closed_v2.csv`. The descriptions and notes that a reader
  of the journal can follow were written by the engineer and are kept apart in `tables/src/s13_public_text.csv` and
  `s13_public_text_other_cells.csv`, so that they can be read and corrected without touching code. Two scripts check
  the result without using the build script: `s13_compare_numeric.py` (every numeric cell against the closed table)
  and `s13_public_check.py` (no number of a brief, lookup, ruling or amendment and no internal file label in a cell a
  reader sees). The header of the corrected column has a line break inside the cell.
- S14 Table is written by a copy of its builder (`build_layer2_dimension_table.py`), with a header naming the source,
  the commit and the changes. Before writing, the copy checks that the as-distributed rows of the record of RV6 give
  back the submitted table.
- Workbooks are saved with a fixed date so that a second build gives the same bytes.

## 4. The fields (Part 4)

`fields/src/build_declarations.py` applies the rows of the brief's table to a byte copy of `docs/declarations.txt`.
The rows are kept in `fields/src/da_entries_from_brief.md`, cut from the brief as it was pasted. The entries are
wrapped at the width the submitted file uses.

## 5. The review copies (Part 5)

- The builder copy was not typed afresh. A scratch script took the canonical builder and replaced whole blocks
  between anchors, each anchor required to occur exactly once; every line it did not name passed into the copy
  unchanged. The difference is shipped as `review/src/build_manuscript_docx_review.diff`. The copy keeps the
  principle of the source: the written file is opened again and its text must equal the source text character for
  character; typed expected counts became counts taken from the source and printed.
- The copy refuses to build if the text is not the one that `manuscript_structure.json` describes (md5).
- Words were added to the copy's list of sentence-initial words that are not a genus, after each pair was read; the
  guard itself is unchanged and still stops the build on a pair it does not know.
- The marked-up copy pairs paragraphs by the log of Part 1 and marks words with `difflib`. Two things go beyond a
  plain word difference and are stated in its header: a short unchanged stretch between two longer changes is shown
  inside the change, and the lines of the title page are paired by likeness. For every pair the script checks that
  the plain and struck words give the submitted text exactly and the plain and underlined words the revised text.
- No PDF: see section 6 of the results. Word was not started.
- The canonical builder was run once, unchanged, with its output outside the repository, and that file was deleted.
  It leaves nothing behind in the repository.

## 6. The points to confirm and the checklist (Part 6)

Three scripts under `analysis/redteam/revision/`, to be run in this order:

1. `brief10a_stale_checklist.py` writes `stale_checklist_brief10a.csv`.
2. `brief10a_number_trace.py` writes `number_trace_brief10a.csv` and `.json`.
3. `brief10a_to_confirm.py` reads both and writes `TO_CONFIRM_brief10a.md`.

`brief10a_results.py` then writes `RESULTS_brief10a.md` from the records of the build.

What to know about them:

- A verdict "cannot tell" means that the record was read and does not settle the point. It is used for three kinds
  of point: one that asks about a deposit that is not made in this brief; one whose value no result file stores; and
  point 1 of the main list, which asks for every number of the main text against its result file. For that point the
  script can show that a stored value rounds to each number, and it cannot show that the value is the one the
  sentence is about; the notes say so.
- Where a point asks how a quantity is computed, the answer is read from the code and the lines are given. That is
  reading a script, not running an analysis.
- The checklist of stale values tests a number together with the words that stood before it, so that the same digits
  used for another value in the same paragraph are not mistaken for a stale value; such places are quoted in a column
  of the output. One exception to the rule is stated in the header of the script and applies to one line (C360).
- Means and differences of stored values are worked out where a point asks for them (the mean of four correlations,
  the fall of a median). Nothing else is computed.

## 7. Things that could be mistaken for faults

- The two DOCX files differ in bytes between builds, because the archive stores the time of writing. Their text is
  what is checked.
- `review/line_map.csv` has 104 rows for entries and 9 more, marked in the first column, for the two instructions of
  the input files that are not entries (the reference block, the phrase rule).
- The markup file is set plainly and is not the file for upload.
- In `tables/S13_Table.xlsx` the columns Status and Figure/Table are empty for the rows added in revision; that is
  the rule for a value with no stored result, not an omission.
- `fields/ABSTRACT.txt` has a heading line above the abstract; the abstract itself has 300 words.

## 8. What was read outside the repository, and what was not touched

- Read: the two input files in `~/Downloads/` (copied byte for byte into `inputs/`, sha256 as the brief gives them);
  the two formatting samples of the journal in `~/Downloads/`; the installed `gseapy` package under `.venv/` (to see
  where a library is fetched from); the recovered-counts mirror under `data/revision/`, which git does not track
  (one results document read and the file names of its folder listed, to answer two points).
- Not touched: no git command was run in `~/cellwarp` and no file there was opened in the second session; the
  basal-ganglia repository was not opened. No network request was made; no analysis was run; nothing was pushed,
  tagged or deposited; no other branch or clone was changed.
- Python that reads the input files runs with `-I`, and every script of this brief runs with `-B`, so the scripts
  of the brief leave no bytecode folder in the repository.

## 9. The command log

Every shell command of the second session that ran in the repository went through a helper that writes the command
into `COMMANDS_brief10a.log` before running it. Scripts were written and corrected with the editor's file tools and
with short patches that replace exact text; those, and the reading of files with the editor, are not shell commands
of the build and are accounted for in the closing note of the log, with their counts taken from the transcript of
the session.
