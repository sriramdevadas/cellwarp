# RESULTS_brief9.md: three lookups and the figure rebuild

Paper PONE-D-26-42571, revision. Branch `plosone-revision`. The rules are in `PLAN.md`, "Brief 9 (2026-11-22)",
appended and committed alone as `0cac763` before any other file of this brief existed. Nothing here is manuscript
text. No analysis was run apart from the two repeats the plan allows. No existing tracked file was edited, moved
or deleted except `PLAN.md` (44 lines appended).

Files of this brief:

- `analysis/redteam/revision/`: `LOOKUPS_brief9.md`; `rv11_mouse_lemur_null_draws.py`, `.json`, `.npy` (repeat 1);
  `fig4c_simulation_replicates.py`, `.json` (repeat 2); this file; `IMPLEMENTATION_NOTES_brief9.md`;
  `COMMANDS_brief9.log`.
- `docs/submission/plosone/revision/figures/`: `src/` (13 copied builders, each with a header that names its
  source, the commit and every change; and two new files, `revfig_common.py` and `check_figures.py`), `out/`
  (the figures and the reports of the checks) and `figure_values.json` (322 entries).

**In short.** All five main figures are built in the journal's format and pass every requirement; all five
supporting figures are built with text of 8 points or more. Both repeats returned their stored values exactly.
One stop point was reached: one small panel of S2 Fig F has no histogram, because the null draws of the corrected
pan-Census run were never stored. The raw CellMarker file was found, in a backup of the history from before June.

## Things for the adviser

1. **The raw CellMarker file is not in this clone's history; it is in a backup of the earlier history.** This
   clone starts on 2026-06-17 with one commit. `~/cellwarp_plans/cellwarp-backups/` holds git bundles of the
   history before that. I cloned one bundle into the session's scratch folder and read the file from commit
   `0f2c22d` (2026-03-16). No repository was changed and no git command was run in `~/cellwarp`.
2. **The recorded filter does not return the 2,218 rows by itself.** "Experiment" gives 2,258 rows of the raw
   file; the tracked list is those rows less the 40 whose gene symbol is "NA", row for row.
3. **The marker list holds whole lists of symbols in one cell.** 790 of its 1,101 values contain a comma. The
   scripts match the whole value, so 256 genes match; a split would give 612 (356 more).
4. **Stop point 4, once: S2 Fig F, pan-Census (T22).** RV10 stored the null median of the corrected run and not its
   10,000 draws, and they are not on disk. The plan allows two repeats and this is not one of them. The panel
   shows the observed distance and the null median as lines and says "null draws of the corrected run not
   stored". A histogram needs a repeat of RV10.
5. **Two figure inputs are files that git ignores.**
   - Fig 5D: the 100 donor-split values are recomputed from the per-donor aggregates, as the submitted builder
     does. The aggregates are in the other clone only. They were read there, in place, as ruling 1 accepted for
     RV23.
   - S2 Fig F, MCA × HCA (T24): the histogram is the 10,000 draws that RV9's run left in
     `data/revision/rv9/out_script14/`. Their median equals RV9's stored null median exactly.
   Brief 10 may want tracked copies of both, as was done for the mouse lemur draws.
6. **An exponent makes its line larger.** Arial has no superscript digits, and mathtext would embed a second font
   and set the exponent at 5.6 points. So an exponent is a separate Arial text object at 8 points, raised, and
   the line that carries it is set at 10 or 11 points. A line "p < 10⁻⁴" is therefore larger than "n = 15" beside it.
7. **Fig 2C keeps the value above each bar and the arrow from the bar before to the bar after rotation.** They are
   part of the submitted design. If "nothing else is written inside the plot area" was meant to remove them too,
   it is two calls in `src/build_fig2c_bg.py`.
8. **Fig 4B has no fitted line.** The submitted panel drew a least-squares line computed when the figure was
   built; its two coefficients are in no result file.
9. **Fig 5 prints stored values; three arrays are still made when it is drawn**, as in the submitted builder,
   because no file holds them: the two sets of 1,000 matched-null medians of panel C (seeds 42 and 123) and the
   100 donor-split values of panel D. The printed medians come from the files the rows name, and the build stops
   if an array disagrees with its printed median.
10. **Things I noticed in panels the brief leaves unchanged, and left as they are.**
    - S1 Fig E prints "real replication ρ ≈ 0.15", typed in the submitted builder. The matched-n values are now
      +0.19 (T25) and +0.14 (T26).
    - S2 Fig C and D carry the note "Colors as in Fig. 3A". No figure of this paper has that panel.
    - S1 Fig D: its y axis starts at −0.15, so the mean recovery at signal 0.5 and 1.0 (−0.54 to −0.30) lies below
      the axis and is not shown.
    - S3 Fig A is titled "… per-type divergence rankings" and its x label says "most diverged" and "most
      conserved". The brief renames this wording in Fig 1A and Fig 4A only.
11. **T50 takes +0.429 against the residual itself** (lookup L9(b)). S1 Text line 62 prints −0.429; S1 Table has no
    row for it.

---

## Stop points

| | |
|---|---|
| 1. Step 0 | Passed. Clone clean apart from the four untracked result files; `8bb6415`; 195 passed; 232 of 232 |
| 2. A repeat that does not return its stored values | Not reached. Both repeats are exact (below) |
| 3. A label computed from several values that is false | Not reached. All 36 p-values of the Fig 2C grid are below 10⁻⁴ (largest 9.999 × 10⁻⁵); the label is printed |
| 4. A value with no result file | **Reached once:** the null draws behind the pan-Census panel of S2 Fig F (thing 4) |
| 5. Arial not installed, or size and text limits not met together | Not reached. Arial is installed; every main figure meets both |
| 6. A lookup that needs a file changed or a network request | Not reached. L9(c) needed a backup outside the clone; nothing was changed (thing 1) |

---

## Part A: the three lookups in short

Full text: `LOOKUPS_brief9.md`. A script recomputed all its numbers and re-read all its quoted lines (171 checks).

**L9(a). The marker list and the gene space.**

| | |
|---|---:|
| Rows; distinct `gene_symbol` values | 2,218; 1,101 |
| Values with a comma; a bracket; a space; a lower-case letter | 790; 58; 804; 93 |
| Values that are a single symbol | 297 |
| Values equal to a symbol of the ortholog table; in the 15,940-gene space with a defined C | 257; **256** |
| Distinct entries after a split; of them in the gene space | 765; **612** (356 more) |
| Of the 232 genes of T217, listed for at least one "Normal cell" row | **205** (27 for "Cancer cell" rows only) |

The three scripts read `gene_symbol` and match the whole cell value as a string
(`block2_w3_tfcensus.py` line 122; `scripts/cellmarker_35type_rerun.py` line 68; `run_gate.py` lines 146 to 148
through `gate_lib.CELLMARKER_H`). Of a split's 612 genes, 73 are census transcription factors and 539 are not.

**L9(b). The sign of T49 and T50.** Both stored values are correlations with `rigidity_score`, defined as minus the
residual (`scripts/t3e_step2_phastcons.py` line 481).

| | Stored | Against the residual itself | p | S1 Table | S1 Text line 62 |
|---|---:|---:|---:|---|---|
| T49 | −0.058263 | **+0.058263** | 0.739546, as stored | 0.0583 | −0.058 |
| T50 | −0.428571 | **+0.428571** | 0.3965014577259473, as stored | no row | −0.429 |

**L9(c). The download of the marker list.** What the record shows; no conclusion on the release is drawn.

| | |
|---|---|
| Address in the record of the download (commit `0f2c22d`, 2026-03-16, and the files written on 2026-03-22) | `http://xteam.xbio.top/CellMarker/` |
| Address in `DATA_SOURCES.md` and `docs/declarations.txt` (first written 2026-04-04) | `http://bio-bigdata.hrbmu.edu.cn/CellMarker/` |
| Address of the file itself; a download command; shell history; session record of March | None found |
| Raw file | `Human_cell_markers.txt`, 1,450,206 bytes, sha256 `c74c8ed9…5132d16`, 15 tab-separated columns |
| Rows (all "Human") | 2,868 |
| Distinct cell names; tissues; marker sources | 467; 159 (158 without "Undefined"); 4 |
| Distinct entries of the marker column, split on comma and space | 13,605 |
| Filter "Experiment" | 2,258 rows; 2,218 once the 40 without a gene symbol are dropped, equal to the tracked list row for row |

---

## Part B: the two repeats

Both were needed and both were run. Each has a script and is committed with its output.

| Repeat | Why | What was run | Result |
|---|---|---|---|
| 1. Null draws of RV11's corrected run (Fig 1D) | RV11 stored no array of draws and none is on disk | `rv11_mouse_lemur_rebuild.py`, `main()` whole, on the file it read, with the deposited script's seed; four names rebound so that nothing of RV11 is overwritten and the draws are kept | **24 of 24 checks equal exactly.** Observed distance 21.34944411312249, null median 61.97638620589332, null mean, p 9.999 × 10⁻⁵ and obs/null 0.344477072964483 as stored; all 100 values of the corrected block and all 141 of the three reproduction blocks equal; the centroid table has the recorded sha256. 10,000 draws stored in `rv11_mouse_lemur_null_draws.npy` |
| 2. Per-replicate recovery values (Fig 4C) | The two result files store mean, sd and median, not the 100 values | `simulation_study.py` loaded without its `main()`; `run_single()` with the seeds of `run_ranking_recovery()` for signal 3.0 and 5.0, and `calibrate()` then the loop of `sweep_spread.py` at the deposited spread; 4 cell counts × 100 replicates each | **42 of 42 checks equal exactly.** All 12 medians, means and standard deviations as stored; the calibrated signal 3.683416443528231 and its calibration table as stored. 1,200 values stored in `fig4c_simulation_replicates.json`, with the quartiles |

---

## Part B: the five main figures

Requirements checked for each figure (16): one-page TIFF; RGB at 8 bits per channel; LZW; no alpha channel; under
10 MB; 300 to 600 dpi; width 2.63 to 7.5 in; height at most 8.75 in; white margin of about 2 points; every text
object in Arial; only Arial embedded in the PDF, as TrueType; no mathtext; smallest text at least 8 points;
largest at most 12 points; panel letters bold 12 point; no pasted panel image. Text size is measured twice: from
the figure's text objects when it is built, and from the text of the PDF.

| Figure | Inches | Pixels | dpi | TIFF size | Text, smallest to largest | White margin (points) | Text objects | 16 requirements |
|---|---|---|---:|---:|---|---|---:|---|
| Fig 1 | 7.432 × 4.462 | 4,459 × 2,677 | 600 | 1.01 MB | 8 to 12 pt | 2.0 to 2.2 | 85 | **all pass** |
| Fig 2 | 7.370 × 8.142 | 4,422 × 4,885 | 600 | 1.77 MB | 8 to 12 pt | 1.9 to 2.2 | 112 | **all pass** |
| Fig 3 | 7.210 × 3.300 | 4,326 × 1,980 | 600 | 0.60 MB | 8 to 11 pt | 1.8 to 2.2 | 42 | **all pass** |
| Fig 4 | 7.442 × 2.953 | 4,465 × 1,772 | 600 | 0.59 MB | 8 to 12 pt | 1.8 to 2.2 | 52 | **all pass** |
| Fig 5 | 7.435 × 6.575 | 4,461 × 3,945 | 600 | 2.02 MB | 8 to 12 pt | 2.0 to 2.3 | 103 | **all pass** |

- All five are at 600 dpi; none comes near 10 MB.
- Fonts embedded in the PDFs: ArialMT and Arial-BoldMT in all five; Arial-ItalicMT also in Fig 5.
- Fig 3 has no panel letter (one panel) and no 12-point text.
- The two images in the PDF of Fig 2 are the heat map of panel A and its colour bar, drawn from the data. No
  figure contains a pasted panel.
- `figure_values.json`: 322 entries for the ten figures. 319 were read again from their file and field by
  `check_figures.py` and all 319 are equal; all 135 printed texts that have a format were formed again from the
  value read. The other 3 entries are the arrays of Fig 5 that are made when it is drawn (thing 9). 176 entries
  carry a row of the closed table (32 rows).
- `out/compare_Fig1.png` to `compare_Fig5.png` show the submitted and the revised figure side by side at the same
  scale; `out/contact_sheet.png` shows the five revised figures.
- I looked at every revised figure at full size. What I found and fixed is listed in
  `IMPLEMENTATION_NOTES_brief9.md`: text on text, on data or on a line in Fig 1C, Fig 2C, Fig 4B and eight panels
  of the supporting figures; one page wider than 7.5 in (Fig 5); three white margins wider than 3 points.

### Where a main figure differs from the brief's table, and why

| Figure | Difference | Why |
|---|---|---|
| All | A line with an exponent is set at 10 or 11 points, its neighbours at 8 or 9 | Thing 6 |
| Fig 1A | "2 spp" is read as the number of centroid tables (two files) | No result file holds the number of species; the wording is as submitted |
| Fig 1B, 1C | No white box behind the statistics. In 1C the y range is extended and the two blocks stand above the histograms; the key is one column above the panel | A block with a raised exponent is several text objects and has no common box. At 8 points the block of 1C does not fit beside the histograms |
| Fig 1D | The null median is a dashed line with its value | The brief lists it among the panel's values; the submitted panel did not show it |
| Fig 1D | The divergence time in the title is read from the deposited result file | The corrected result file does not hold it |
| Fig 2B | Each label ends or starts at the edge of its bar; the key is under the axes | At 8 points centred labels of neighbouring bars run into each other |
| Fig 2C | The value above each bar and the arrow are kept; the names of the pairs are in two lines | Thing 7; three names side by side touch at 8 points |
| Fig 3 | The bars follow the groups, so Andrews stands before pan-Census; colour follows the group | The brief asks for grouped bars |
| Fig 4B | No fitted line; head room above the points for the statistics | Thing 8; the corrected values put a point in the corner where the submitted panel printed ρ |
| Fig 4C | The three curves are offset sideways by a few percent; the ceiling is named in the key | So that the bars of the interquartile range do not hide one another or the label |
| Fig 5 | Keys of C and D under the axes; title of C in two lines; x label of D without subscripts; C, n, D, ρ, p upright | Format: 8 points and Arial only. Content unchanged |
| Fig 5C | The medians in the key are those of the 1,000,000-draw run (the file of T93 and T94): 0.54 and 0.76. The histograms are the builder's 1,000 draws, whose medians are 0.5412 and 0.7611 | "Use the file and field that row names". The printed digits are the same |

---

## Part B: the supporting figures

Each is drawn on one page by the copied producing functions, in Arial, with every text object at 8 points or more.
The submitted ones were assembled from finished panel files and had text of 4 to 7 points.

- **S1 Fig** (7.33 × 8.73 in; text 8 to 12 pt). Panel A: obs/null 0.473, "p < 10⁻⁶" and the number of permutations
  are read from the file of T05; the builder typed the last two. Panels B to F unchanged in content.
- **S2 Fig** (7.41 × 16.34 in; text 8 to 12 pt). Panel F: every value, p and star is read from the file its row
  names (T19 to T24, T90). The orange frame now marks "significant before correction only": Andrews (T23) and the
  within-human diagnostic (T90). Andrews and the diagnostic show the exact null of 720 relabelings. The
  pan-Census panel has no histogram (thing 4). Panels A to E unchanged in content.
- **S3 Fig** (7.39 × 7.06 in; text 8 to 12 pt). Panel B: the 20 points, ρ = −0.401, p = 0.080 and n = 20 are read
  from the file of T59. Panel A unchanged in content.
- **S4 Fig** (4.92 × 3.92 in; text 8 to 9 pt). obs/null 0.317 with exact p = 0.0028 (2 of 720; T17) and 0.607 with
  exact p = 0.0083 (6 of 720; T16), from `rv19_exact_p_six_landmarks.json`. The violins are unchanged.
- **S5 Fig** (7.35 × 3.77 in; text 8 to 12 pt). Panel A: both clusterings at every K from 1 to 20, a filled mark
  where p < 0.05 and an open one where not (Ward: open from K = 15; correlation linkage: open at K = 20 only).
  The line and note at Ward K = 15 are gone. **The two K = 15 points equal the values of T67 and T70 at the
  printed precision:** Ward 0.963, p = 0.086 (the two files differ in the 16th digit of obs/null); correlation
  linkage 0.902, p = 0.00056 (equal exactly). Panel B unchanged in content.

Changes of layout that follow from the 8 points, with no change of content: labels of S1 Fig B stand in a column
beside the plot; labels of S2 Fig C are placed by hand; labels of S3 Fig B are placed by `adjustText`; the
logarithmic axis of S1 Fig E is labelled 100 and 1,000 in place of powers of ten; S2 Fig is one page of 16 inches.

**Numbers still typed in panels the brief leaves unchanged** (typed in the submitted builders; no result file
holds them): S1 Fig C and F, "α = 0.05" and "(expected: 5.0%)"; S1 Fig E, "~200 cells/type" and "ρ ≈ 0.15" with
their two lines; S2 Fig E, the 500 null ratios sampled for the violin; S3 Fig A, the two dotted lines at the thirds
of 35; S4 Fig, "6-type" in the tick labels and "obs/null = 1.0" on the dashed line. In the main figures: the step
numbers of Fig 1A, "k = 5" in the y label of Fig 2C (the cell of the grid the panel selects) and "obs/null = 1" on
the dashed line of Fig 3.

---

## Closing checks and commits

**The two checks.**

| | Before the first change | After the last change |
|---|---|---|
| `.venv/bin/python -m pytest` | 195 passed | 195 passed |
| `.venv/bin/python reproduce/validate.py` | 232/232 passed, 0 failed, 0 errors | 232/232 passed, 0 failed, 0 errors |

`md5sum -c reproduce/MANUSCRIPT_MD5`: 3 of 3 OK. Since `8bb6415`, 56 files were added and one existing file
changed: `PLAN.md`, 44 insertions and no deletion. No tracked file outside `analysis/redteam/revision/` and
`docs/submission/plosone/revision/figures/` differs from `8bb6415`. `git status` lists the four untracked result
files that the closing pass of brief 8 left, and nothing else. Only this file, the notes and the command log were
written after these checks.

**Commits on `plosone-revision`** (local; no push, no tag, no rebase):

| Commit | Content |
|---|---|
| `0cac763` | `PLAN.md` with the brief 9 block, alone, before any other file |
| `39b446b` | `LOOKUPS_brief9.md` |
| `36a82a2` | Repeat 1: `rv11_mouse_lemur_null_draws.py`, `.json`, `.npy` |
| `d465d6c` | Repeat 2: `fig4c_simulation_replicates.py`, `.json` |
| `a1a7f1d` | `docs/submission/plosone/revision/figures/`: `src/`, `out/`, `figure_values.json` |
| the commit that adds this file | this file, `IMPLEMENTATION_NOTES_brief9.md`, `COMMANDS_brief9.log` |
