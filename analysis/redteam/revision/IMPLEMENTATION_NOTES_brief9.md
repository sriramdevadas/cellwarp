# IMPLEMENTATION_NOTES_brief9.md

Notes on how engineer brief 9 was carried out: what was done in what order, what was decided where the brief left
room, and what was found on the way. The results are in `RESULTS_brief9.md`; the commands are in
`COMMANDS_brief9.log`.

## Order of work

1. Step 0: clone clean apart from the four untracked result files, `plosone-revision` at `8bb6415`, 195 passed,
   232 of 232. The PLAN block was appended under a dated line in the form of the earlier ones and committed alone
   (`0cac763`). The appended 41 lines were compared byte for byte with the block of the brief as pasted.
2. Reading: `reproduce/figure_script_map.md` in full; `PLAN.md` from the brief 8 block to the end;
   `RESULTS_brief8_closing.md`; the closed table (every row on one line, then in full the rows the figures use);
   the list of stale values (the 14 figure lines in full).
3. Part A, the three lookups, committed as `39b446b`.
4. The two repeats, each committed with its output (`36a82a2`, `d465d6c`).
5. Part B, the figures, committed as `a1a7f1d`.
6. The two checks again, then this file, the results and the log.

## Part A

- **L9(c): where the raw file was.** `git log --all --diff-filter=D --name-only` in this clone finds no CellMarker
  raw file: the history starts at `7ff03f8` (2026-06-17), a single commit that already lacks it. A search of the
  home folder by file name found no copy. The result file `v3_cellmarker_results.json` names a "download_commit"
  `0f2c22d`, which is not an object of this clone. A search for archives with "cellwarp" in the name found
  `~/cellwarp_plans/cellwarp-backups/`, with bundles of the history before the squash. I cloned
  `cellwarp-full-history-20260531-144719-presquash.bundle` with `git clone --bare` into the session's scratch
  folder and read commit `0f2c22d` there. The clone, the two raw files and the two filtered files extracted from
  it are in the scratch folder only; nothing was added to the tree and the backup folder was not changed.
- **L9(c): what was searched for the record of the download.** This clone's working tree (tracked, untracked and
  ignored files); this clone's history on all refs; the working tree of `~/cellwarp` with `grep` (no git command);
  the earlier history in the scratch clone, at the download commit, at the last commit and across all commits
  (`git log -S` and `-G`); `~/.zsh_history`, `~/.bash_history`, `~/.zsh_sessions/`; the session records under
  `~/.claude/projects/` (they begin on 2026-10-21); the folders `~/.gemini`, `~/.codex`, `~/.cursor`, `~/.config`
  and `~/.local/share`; the BFG report of 2026-03-20; the home folder by file name. The search by name could not
  read 131 folders under `~/Library` and the trash folder.
- **L9(a): the gene space was read, not recomputed.** `gene_conservation_core.csv` is the stored output of
  `gate_lib.build_gene_table()`. The census file is the copy RV22 read (same sha256). The script's own counts
  (1,101; 256; 232; 1,217) are returned.
- **L9(b)** recomputes two rank correlations from stored per-type values, as the brief asks. Nothing else was
  computed in Part A.
- **The lookup was checked by a script before it was committed.** It recomputes every number and re-reads every
  quoted line of code (171 checks). Its first run failed on one item, a locator the text cites by line number
  and does not quote; the script was wrong there, not the text. Sentences written from memory were corrected
  before the commit: the 41 single-symbol values outside the gene space (40 are not in the ortholog table; one
  has no defined C); the wording of two "first written" cells; a record in `DECISIONS.md` of the earlier history
  that I had missed; the count of folders the search could not read (131 under `~/Library` and the trash folder,
  not 132 under `~/Library`); and the wording of where the raw file and the earlier history are.

## The two repeats

- **Repeat 1 runs RV11's script whole, not a shortened path.** RV11 stored its corrected centroid table, and the
  null could be regenerated from that table alone. I did not do that: the table is written as text and read back,
  which need not return the same last digits, and the plan asks for the run's own code path. The script
  `rv11_mouse_lemur_null_draws.py` imports RV11's module and calls its `main()`. Four names of the module are
  rebound: the two output paths and the output folder of the deposited step 3 (so that RV11's tracked files and
  its working folder are not overwritten), and `load_script`, wrapped so that a copy of the third return value
  of the deposited `step2_procrustes()` is kept. The run wrote its working files to
  `data/revision/rv11_repeat_brief9/`, which git ignores. RV11's result file and centroid table have the same
  sha256 before and after. The run took 24 seconds.
- **Repeat 2 covers the twelve conditions Fig 4C draws and no others**: signal 3.0 and 5.0 of the deposited grid,
  and the calibrated signal at the deposited spread, each at four cell counts. The other five signals of the grid
  and the other four spreads of the sweep were not rerun, because the plan allows a repeat "only to store an
  array that a figure needs". The run took 203 seconds.
- Both scripts write their record with every check, the two sets of values and a verdict, and write the array only
  if every check is equal.

## Part B: how the figures are built

- **One page per figure, every panel drawn on it.** `build_main_figures.py` and `build_submission_figures.py`
  place axes in inches on a canvas 7.44 in wide and call the copied producing functions, each of which now takes
  the axes it draws into. No panel file is read. The submitted builders, panel files, figure files, `bg_results`
  and `build_submission_tiffs.py` are untouched.
- **Copies.** Thirteen builders were copied under their own names into `src/`. Each header names the source path,
  the commit (`8bb6415`; with the commit and sha256 of the source's last change) and every change. Functions the
  revised figures do not use were removed from the copies of the three `generate_phase*` scripts, and the headers
  list them. `markernull.py` is an analysis script; only its figure block was kept. Two files in `src/` are new and
  are not copies: `revfig_common.py` (format, text with a raised exponent, reading with a log, writers, audit) and
  `check_figures.py`.
- **To rebuild** (repository root):
  ```
  .venv/bin/python -I -B docs/submission/plosone/revision/figures/src/build_main_figures.py        # or: 1 2 3 4 5
  .venv/bin/python -I -B docs/submission/plosone/revision/figures/src/build_submission_figures.py  # or: S1 ... S5
  .venv/bin/python -I -B docs/submission/plosone/revision/figures/src/check_figures.py
  ```
  A second build from an empty `out/` gave TIFFs of the same pixel size and the same number of bytes.
- **Environment:** Python 3.12.13, matplotlib 3.10.8 with FreeType 2.6.1 (the `.venv` interpreter that
  `figure_script_map.md` names), numpy 2.4.3, Pillow 12.3.0, PyMuPDF 1.27.2. Arial from
  `/System/Library/Fonts/Supplemental/` (regular, bold, italic, bold italic).
- **The page.** matplotlib's tight bounding box left 3.7 to 5.2 points of white on one side of three figures (it
  measures text by font metrics and includes legend padding). `revfig_common.page_bbox()` therefore finds the ink
  on a 300 dpi rendering and adds 2 points; the PDF, the PNG and the TIFF are then written from that one box. The
  white margins measured on the TIFFs are 1.8 to 2.3 points.
- **The TIFF** is written from the figure itself at 600 dpi (not from the PDF), composited on white, saved as RGB
  with LZW. The builder would fall back to 300 dpi if a file reached 10 MB; the largest is 2.0 MB.
- **Text.** No mathtext anywhere, so that Arial is the only font in every PDF. An exponent is drawn by
  `revfig_common.stat_lines()` as a separate text object at 8 points, raised by a third of the line's size; widths
  are measured from the font, so the block is placed in points and does not depend on the layout. The builders
  stop if a text object is not Arial, is outside 8 to 12 points (main figures) or under 8 points (supporting
  figures), or contains mathtext. That audit caught one thing my eye had not: the default labels of a logarithmic
  axis (S1 Fig E) are mathtext.
- **Whether a p is printed as a bound.** In Fig 1 and S1 Fig A the builder reads the number of permutations from
  the result file, and a p is a bound when it equals 1/(n + 1). In Fig 2B, Fig 3 and S2 Fig F, where not every
  result file holds that number, the builder takes it from the row of the closed table (`raw_p_bound` is "<=").
  In Fig 2B, Fig 3, S2 Fig F and S1 Fig A the builder stops if a value it reads differs from the value of its row.
- **figure_values.json.** One entry per value drawn or printed: figure, panel, what it is, the text as drawn, the
  file, the field (as text and as a path a script can follow), the value read, and for a value with a row the
  row and the file and field the row names. A series (the points of a scatter, the draws of a histogram, the
  cells of the heat map) is one entry with its number, extremes, median and a sha256 of its values.
  `check_figures.py` reads every entry again. Three entries cannot be read again because no file holds them
  (the three arrays of Fig 5); they are marked as such.
- **Fig 5C: which stored median is printed.** Three files store a median for the jointly matched null: the gate's
  robustness file (1,000 draws, 0.7635), the high-N file (1,000,000 draws, 0.7611) and none for the builder's own
  1,000 draws (seed 123: 0.7611). I first read the robustness file, then changed to the high-N file because it is
  the file rows T93 and T94 name. The printed "0.76" is the same under all three.
- **Fig 5: the tables are read, not recomputed.** C and mean expression come from `gene_conservation_core.csv`
  and the specificity of panel B from S11 Table (`tau`), which equals the builder's own computation to
  1.1 × 10⁻¹⁶. The joint bins of panel C still use the builder's computation, so that its seeded draws are the
  submitted ones.
- **Reading in the other clone.** For Fig 5D the four files `agg_{human,mouse}_cap10000.npz` and `_groups.csv`
  were read in place in `~/cellwarp/analysis/conserved_contribution/donor_stability/`. For L9(c) the working tree
  of `~/cellwarp` was searched with `grep`, file dates were read with `stat` and three folders were listed. No
  git command was run there and nothing was written there. Python ran with `-B` and `sys.dont_write_bytecode`; the one bytecode
  folder in that part of the other clone is dated 2026-07-29.

## What I found on looking at the figures, and fixed

| Figure | What it was | What was done |
|---|---|---|
| Fig 1C | The block of statistics lay on the within-lineage histogram; after a first fix the two blocks ran into each other | y range extended; one block above the orange null, the other in the upper right corner |
| Fig 1C | The key, in one row above the panel, ran into the letter D | Key in one column |
| Fig 2C | The names of the three pairs touched | Two lines per name |
| Fig 4B | The statistics lay on a point in the upper right corner | Head room above the points |
| Fig 4C | The label of the ceiling had no free place among the bars | Named in the key |
| Fig 5 | The page was 7.70 in wide: the key of D in two columns and the title of C were wider than their axes | Key in one column; title in two lines |
| Fig 1, 2, 3 | A white margin of 3.7 to 5.2 points on one side | Page box measured from the ink |
| S1 Fig B | Labels on labels at both ends of the diagonal; one label on a tick label | Seven labels in a column beside the plot with leader lines; one moved |
| S1 Fig C | The annotation of the dashed line lay on the key | Moved below the key |
| S1 Fig E | Tick labels of the logarithmic axis were mathtext (found by the audit) | Plain numbers |
| S2 Fig C | Labels on points; leader lines through words; two labels on each other | Each of the 18 labels placed by hand |
| S2 Fig F | In two small panels the statistics lay on the observed line; in the pan-Census panel two notes lay on the dashed line | Statistics to the right of the line; the x range of that panel reset |
| S3 Fig A, B | The title of A ran toward the letter B; leader lines through words in B | Title in three lines; leader lines drawn to the edge of a label, and only where the label stands away from its point |
| S4 Fig | The label of the dashed line lay on the second violin | Two lines, to the right of the violin |
| S5 Fig B | The x label and the title were wider than the panel | Two and three lines |

## Things left on disk that git does not track

- `data/revision/rv11_repeat_brief9/`: the working files of repeat 1 (a copy of RV11's result file and centroid
  table, and the CSV files of the deposited step 3).
- The session's scratch folder (under `/private/tmp`, cleared by the system): the bare clone of the backup bundle,
  the four files extracted from it, previews, outputs of the checks, the scratch scripts that checked the lookup
  and the documents.
- The four untracked result files in `analysis/conserved_contribution/` that the closing pass of brief 8 left.
  They were not touched.

## For brief 10

What would have to change for the revised figures to become the canonical ones (none of it was done here):

- `reproduce/figure_script_map.md` describes the submitted chain (panel files, composites, PyMuPDF assembly of the
  supporting figures, the hand copy of S5 Fig).
- `docs/submission/plosone/figures/build_submission_tiffs.py` pins the pixel sizes of the submitted TIFFs at
  300 dpi; the revised ones are at 600 dpi and of other sizes.
- The two figure inputs that git ignores (things 4 and 5 of the results): the draws behind the MCA × HCA panel of
  S2 Fig F and the per-donor aggregates of Fig 5D; and the missing draws of the corrected pan-Census run.
- The legends: Fig 1D now shows the null median; Fig 3 is grouped and its hatching has a new meaning; Fig 4B has
  an interval and no fitted line; Fig 4C has interquartile bars; S2 Fig F and S5 Fig A changed as the brief asks.
