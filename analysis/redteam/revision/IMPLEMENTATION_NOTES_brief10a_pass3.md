# IMPLEMENTATION_NOTES_brief10a_pass3.md

Paper PONE-D-26-42571, major revision. Engineer brief 10A, third pass (two agreed points, the corrections the second
build called for, and a review PDF), 2026-11-22. These notes say how the work was done and what a reader of the
build should know before trusting it. The results are in `RESULTS_brief10a_pass3.md`, the points to confirm in
`TO_CONFIRM_brief10a_pass3.md`, the commands in `COMMANDS_brief10a_pass3.log`.

## 1. The session and step 0

The pass was done by the session that ran the first and second passes of brief 10A; the second had closed with
`1f498e2`. It has its own command log and its own helper, with entries numbered from 1.

- The clone was clean apart from the four untracked result files of `analysis/conserved_contribution/`, on
  `plosone-revision` at `1f498e2`; the two checks gave 195 passed and 232 of 232.
- The plan text was not typed. A script cut it from the brief as pasted (the 23 lines between the two fences under
  "PLAN text") and appended it to `PLAN.md` under a date line in the form of the earlier ones, then checked that the
  appended block equals the block of the brief and that the file before the append is unchanged. It was committed
  alone (`5475b18`). Until that commit the command log was kept outside the repository, so that no other file was
  written first; the log says so in a note.
- The three input files were in `~/Downloads/` under their `_issue3` names. A script read the table of the pasted
  brief, checked the size and the sha256 of each file against it, and only then copied each to `inputs/` under its
  standing name, over the second issue. They were committed alone (`d7a180b`). The first issue is at `fec8154` and
  the second at `41ce752`.

## 2. The texts (Part 1)

- **The parser.** `text/src/proposed_inputs.py` changed in one place, named in its header: the "Add" line of the
  References section. It is now read in a general form: a number word ("two", "four"), an optional order ("in the
  order A, B, C, D") and one or more sentences that each name two tags. The number word, the order where it is
  given, the tags named and the number of fences that follow must agree, or the parser stops. Both issues were read
  with it: the third gives four references in the order A, B, C, D, and the second, read from the repository, two,
  as before. Nothing else in the parser changed.
- **The two apply scripts** are unchanged. They took the new references as they took the two of the earlier issues:
  the tags are numbered by the order of first citation with everything else.
- **The check script** `text/src/check_revised_texts.py` has one new check, for Part 1, step 4. The string that must
  stand nowhere is not typed in the script: it is read from point 1 of the list "To confirm when the review copy is
  built" of the main input file, which names it, and counted in the three revised files. The script now makes 24
  checks.
- **The comparison with the second build** is a new script, `text/src/compare_texts_with_second_build.py`. It reads
  the second build from the repository (`git show 1f498e2:...`) and writes `text/second_build_comparison.txt`, which
  ends with the unified diff of the manuscript. What it checks is the list of Part 1, step 3, of the brief. The nine
  line numbers of that list are constants of the script; nothing else of the expectation is typed:
  - a line that should change in the agreed words is compared with the line of the second build after one of the
    pairs "X" becomes "Y" has been applied to it once, and the pairs are read from the section "Changed since the
    second issue" of the main input file;
  - a line that should change in its citations is compared with the brackets taken out of both lines, and its
    brackets are compared by their place in the sentence, not by their number. This matters for line 176: the
    number 35 stands there in both builds, in the second for Benjamini and Hochberg and now for Enrichr;
  - the new entries of the reference list are compared with the fences of the input file for the tags that are new
    in the reference map.
  It ends with status 1 if a line outside the list differs, which is stop point 3. It made 19 checks and none
  failed.
- The md5 of the new `manuscript_combined.txt` is the one the brief gives, so the text is the one the adviser
  expects; the diff was recorded all the same.

## 3. The tables (Part 2)

- `tables/src/apply_s13_public_changes.py` and `tables/src/build_S13.py` ran unchanged. The first applies the whole
  changes file to the first build, as before, so that the third issue needed nothing new. Of the files of
  `tables/src/`, two changed, each in five lines: `s13_public_text.csv` (the five notes) and the record
  `s13_public_changes_applied.csv`.
- `tables/src/compare_with_second_build.py` is new. It works out what should differ from the two issues of the
  input files themselves: the cells whose `new` text differs between the second and the third issue of the changes
  file, and the footnote items that differ between the two issues of the supporting file. It then compares the
  workbook with that of the second build cell by cell, and every file that stands directly in `tables/` by md5. It
  writes `tables/second_build_comparison.csv` and `tables/S13_Table_second_build_cells.csv`, and ends with status 1
  if anything else differs, which is stop point 4.
- `tables/first_build_comparison.csv` is the record of the second pass. It was not written again, and its line for
  S13 Table now gives the md5 of the second build's workbook under `md5_now`. This is reported as the one place of
  item 3 of the points to confirm.
- `tables/table_values.json` did not change.

## 4. The fields (Part 3)

`fields/src/build_declarations.py` ran unchanged and wrote the files it had written in the second pass, byte for
byte. Part 3 therefore has no commit.

## 5. The review copies (Part 4)

- The builder copy `review/src/build_manuscript_docx_review.py` is unchanged: no word of the new text or of the two
  new reference entries tripped its check of binomial names.
- `review/src/build_markup_docx.py` changed in one place, named in its header. Table 1 of the marked-up copy takes
  the six widths of the revised copy, with the fixed layout. The widths are not written a second time: the script
  reads the line `TABLE_COLUMN_WIDTHS` of the builder copy and evaluates it as a literal, without importing that
  script. It stops if the widths do not add up to the text block of its own file, and after writing it opens the
  file again and compares the widths and the layout of every table row with what it set.
- `review/src/check_table_widths.py` now measures both DOCX files and writes one record for both. One thing in it
  was made exact on the way: the header row is measured in the weight its runs have. In the marked-up copy the
  header is not bold and the body text is 11 pt, so its cells have more room than those of the revised copy.
- `review/src/build_line_map.py` ran unchanged; the map has two more rows, for the two new references.

## 6. The review PDF (Part 5)

### What the canonical script is

`docs/submission/plosone/build_review_pdf.py` has 59 lines and was last changed on 29 July 2026.

- **It reads** `manuscript_combined.txt` in its own folder, and five figure PDFs in `figures/` beside it, named in a
  list in the script.
- **It imports** from the standard library `subprocess`, `textwrap`, `pathlib` and `shutil`, and one package,
  matplotlib (the `Agg` backend, `pyplot` and `PdfPages`). It also calls a program, `pdfunite`, and falls back on
  `gs` if `pdfunite` is not found.
- **It writes** `CellWarp_PLOSONE_review.pdf` in its own folder, and beside it a temporary file
  `_manuscript_text.pdf`, which it removes.
- **How it sets the text.** Every line of the text file is a paragraph. A paragraph is wrapped at 96 characters
  with `textwrap`, no word broken and no break at a hyphen; an empty line stays an empty line. The lines are cut
  into pages of 60. Each page is one matplotlib figure of 8.5 by 11 in, and all its lines are drawn as a single
  block of text from a point near the top left, in the family `monospace` at 7.2 pt. In `.venv` that family is the
  DejaVu Sans Mono that matplotlib carries with it.
  - Page numbers: none.
  - Headings: none as such. A heading is a line like any other, and the banner and rule lines of the text file are
    printed as they stand.
  - Superscripts: none as such. The script prints the characters of the text file, so a superscript that the file
    writes as a Unicode superscript character shows as that character.
  - A table: the script has no way to set one. The text of July had none.
- **How it adds a figure.** It does not draw figures. It hands the path of the text PDF and the paths of the figure
  PDFs to `pdfunite`, which writes them one after another into the output. A figure page is the page of the figure
  file, in its own size, with no label and no legend.

### The copy

`review/src/build_review_pdf_review.py` is the canonical script with six changes, each named in its header and
marked `change N` where it stands. Changes 1 to 5 are asked for by the brief; change 6 is not. Two need a word.

**Change 4, Table 1.** The brief asks for a table if the script's own library can set one. Matplotlib can, so the
table is set as a table, but not with matplotlib's table object: that object does not wrap the text of a cell and
does not follow a grid of text lines, and a cell of this table needs two lines. The copy instead wraps each cell
inside a column of the script's own monospace grid and draws rules around the cells with matplotlib lines. The
columns take the proportions of the columns of the DOCX table, in whole characters that add up to the 96 of a line:
14, 14, 11, 18, 21 and 18.

One thing follows from how matplotlib sets a block of text. The step from one line of a block to the next is not
constant: it depends on the tallest characters of the line (in the review PDF the baselines of an ordinary page are
7.88 to 7.94 pt apart, now and then 8.08). The place of a line in the middle of a page is therefore not known to
the script without asking the renderer. To draw rules that meet the text, the copy lets the title of the table
start a page and places the title and the lines of the table one by one from the top of that page, 8.64 pt apart
(1.2 times the size of the font), each on its baseline. The text that follows the table is then set under them as
one block, as the canonical script sets a page. The cost is that the page before the table ends early: it holds 34
lines. Every other page is set exactly as the canonical script sets it. The rules were looked at in a rendering of
the page made with PyMuPDF.

**Change 6, the font embedding.** This is a change the brief does not name. Matplotlib embeds a font in a PDF as
Type 3 by default, and then draws every character outside Latin-1 as a shape. The revised text has 21 such
characters, in 320 places and 271 words: the en dash, ρ, the minus sign, the superscripts and others. In a trial in
the scratch folder with the default embedding, none of the 128 distinct words that hold such a character could be
read back from the text pages; with the TrueType embedding (`pdf.fonttype` 42) all 128 are read back. Since Part 5
asks that the text be read back from the PDF, and since an author who reads the PDF will want to search it, the
copy sets `pdf.fonttype` to 42. The trial also compared the two: the baselines of all 1,574 lines of the 30 text
pages are the same to 0.001 pt, the right ends of the 1,359 lines of plain ASCII are the same, and the font and its
size are the same. The pictures of the pages are not the same pixel for pixel when rendered at 100 dpi (none of
the 30): a Type 3 character is drawn as a filled outline and a TrueType character by the font machinery, and the
edges of the letters differ. The font has a glyph for every character of the text.

**How it was run.** With `.venv/bin/python`, which has matplotlib. `pdfunite` is on this machine, and so is `gs`.
Nothing was installed, no other interpreter was needed, and no window application was started. Stop point 5 was
not reached.

**The supporting figures** are added by five more paths in the list of figures, which is all the script's way of
adding a figure needs. The figure pages carry no label: the script never adds one. They follow the text in the
order Fig 1 to Fig 5, S1 Fig to S5 Fig; the results and the check record give the page of each.

**Tracked or not.** The ignore rule for the canonical review PDF names the folder of the canonical script and does
not reach `revision/review/`. The rules were not changed, so the PDF is tracked, and it is in the zip.

### The check

`review/src/check_review_pdf.py` is a reading of the finished file that shares no code with the script that builds
it. It uses PyMuPDF, which is in `.venv`.

- A page of the PDF is a figure when it has the size of the figure's own page, the same words in the same places,
  and the same picture when both are rendered at 50 dpi.
- The words of a text page are put in reading order by their place on the page and compared, paragraph by
  paragraph, with the lines of the text file. Every line of the text file is compared, not only the main text,
  because the script prints every line; the record gives the main text and the rest apart.
- Table 1 is found by its rules: the lines that the PDF draws give the rows and the columns, and the words inside
  each cell are compared with the cell of the text file. This does not use the arithmetic of the build script.
- The last part of the record says what the PDF does not show as the DOCX does, with the counts read from the two
  files.

## 7. The points to confirm (Part 6)

Scripts under `analysis/redteam/revision/`, to be run in this order: `brief10a_pass3_stale_checklist.py`,
`brief10a_pass3_number_trace.py`, `brief10a_pass3_to_confirm.py`, then `brief10a_pass3_results.py`.

- The to-confirm file has 10 rows with a verdict: the 4 points of the main file, one row for footnote item 8, and
  five rows for the notes of T209 to T213, one for each note, as item 3 of the second pass had five. The 14 points
  of the supporting file are not confirmed again, as the brief says.
- What a point quotes is read from the input files: the string that must stand nowhere, the pairs of old and new
  words, the tags and their numbers, the two names of point 2, the values of Status and the two rows that item 8
  of the footnote names.
- Item 2 compares each note with the finding of the second pass, which is read from the table of item 3 of
  `TO_CONFIRM_brief10a_pass2.md`. Two words are searched for in a note, "stored values" and "converted"; they are
  the words of that finding. The row also shows where the note differs from the note of the second build.
- Item 3. A search for the earlier wording was made over the 111 files of the revision folder that hold text, the
  input files apart. It stands in three, all in `text/`: the log of the check, which names it; the diff against the
  submitted text, in a line that the revision removes; and the record of the comparison with the second build,
  which quotes both wordings. Nothing was seen in the paper that reads wrong. One place is reported: the record of
  the second pass named in section 3.
- The number trace compares each entry's lines with the same entry in the second build. Its lookup leaves out
  whole numbers below 100, as in the earlier passes, and a citation number is such a number; so the script also
  lists the numbers in the citation brackets of the entries that differ, then and now. These lists compare the
  numbers an entry cites, not their places; the to-confirm file says so where it matters, for the number 35 in the
  sentence of M154. The reference list is not an entry of the input files, so its two new entries are listed apart;
  their numbers are a year, a volume, pages and a DOI.
- The checklist of stale values gives the verdicts of the second pass line for line. Twelve of its lines differ
  from the record of the second pass in one cell, the line number of a supporting caption, which is four lines
  further down.

## 8. Things that could be mistaken for faults

- Several scripts of this pass read the second build with `git show 1f498e2:...`. That is deliberate: the second
  build is the reference of the brief, and reading it from the history keeps the scripts repeatable after the
  working files have changed. They therefore need the history of the branch.
- `text/second_build_comparison.txt` holds the earlier wording 17 times. It quotes the pairs of the input file and
  carries the diff.
- Page 8 of the review PDF is short, and the text of the PDF ends well above the foot of each page. The first is
  change 4; the second is how the canonical script sets a page.
- The review PDF was built twice in this pass, the second time after a sentence of the header of its script was
  made exact. The file that is committed is the second.
- The two DOCX files hold the time of their building, so a later build gives other bytes; their text is what is
  checked. Whether the PDF rebuilds to the same bytes was not tested; its text and its figure pages are what is
  checked. `tables/S13_Table.xlsx` rebuilds to the same bytes.
- The records of the earlier passes are not changed by this pass, `PLAN.md` apart, which has the amendment.

## 9. What was read outside the repository, and what was not touched

- Read: the three input files in `~/Downloads/`; the brief as pasted, in `~/.claude/paste-cache/` (to cut the plan
  text from it and to read the table of the input files); the two font files of Times New Roman under
  `/System/Library/Fonts/Supplemental/` (by `check_table_widths.py`); the font and the code of matplotlib in
  `.venv`; the program `pdfunite` in `/opt/homebrew/bin/`; the transcript of the session, for the audit of the
  command log; the engineer's own scratch folder and working notes.
- Not touched: no git command was run in `~/cellwarp` and no file there was opened; the basal-ganglia repository
  was not opened. No network request was made; no analysis was run; no package was installed; no window
  application was started (the zip is not shown in the file manager this time, for that reason); nothing was
  pushed, tagged or deposited; no other branch or clone was changed.
- The folder `figures/` of brief 9 was read (the ten figure PDFs of `figures/out/`) and not changed. The canonical
  script `docs/submission/plosone/build_review_pdf.py` was read and not changed; no PDF of its making stands in its
  folder in this clone.
- No tracked file outside `analysis/redteam/revision/` and `docs/submission/plosone/revision/` was edited, moved or
  deleted.

## 10. The command log and the review before closing

Every command that built, checked or committed something went through a helper that writes the command into
`COMMANDS_brief10a_pass3.log` before running it. Scripts were written and corrected with the editor's file tools
and with short patches that replace an exact text. Those, the reading of files with the editor and the commands
that ran outside the helper are accounted for by kind in the closing block of the log, with counts taken from the
transcript of the session. The commands that follow the closing commit (the two checks on the tip, the zip, the
message) are in a script whose text stands in that block.

`RESULTS_brief10a_pass3.md` and `TO_CONFIRM_brief10a_pass3.md` are assembled by scripts; a sentence that names a
count or a state is written only after the script has found it. These notes are written by hand. Before the
closing commit a scratch script printed the facts behind their numbers, and the notes were read against its output.
