# LOOKUPS_brief9.md

The three lookups of engineer brief 9 (Part A). Read-only: everything below is read from files on disk, and no file
of the repository was changed. No network request was made. The commands are in `COMMANDS_brief9.log`. The rules for
L9(a) and L9(c) are in `PLAN.md`, "Brief 9 (2026-11-22)", committed alone as `0cac763` before any lookup was made.

Two things to know before reading:

- **L9(a): the marker list holds whole lists of symbols in one cell.** 790 of its 1,101 distinct `gene_symbol` values
  contain a comma. The three scripts match the whole cell value against a gene symbol, so only the 297 values that
  are a single symbol can match: 256 genes of the gene space. A split of the lists would give 612, which is 356 more.
- **L9(c): the raw downloaded file is not in this clone's history. It is in the earlier history, which is on disk.**
  The history of this clone starts on 2026-06-17 with one commit. The earlier history is kept as backup bundles in
  `~/cellwarp_plans/cellwarp-backups/`. I cloned one bundle into the session's scratch folder, outside every
  repository, and read the raw file from it. Nothing was added to the tree.

---

## L9(a). How the marker list meets the gene space

File: `data/validation/cellmarker/cellmarker_human_filtered.csv` (145,408 bytes; sha256 `006d0809…f871d8`, as in
lookup L8). Counts only; no enrichment and no null was computed.

### 1. Rows and kinds of value

| | |
|---|---:|
| Rows | 2,218 |
| Distinct `gene_symbol` values | 1,101 |
| Empty or "NA" values | 0 |

| Kind of value | Distinct values | Rows |
|---|---:|---:|
| Contains a comma | 790 | 1,104 |
| Contains a bracket | 58 | 129 |
| Contains a space | 804 | 1,135 |
| Contains a lower-case letter | 93 | 140 |
| At least one of the four | 804 | 1,135 |
| None of the four (capital letters and digits only) | 297 | 1,083 |

Every comma is followed by a space, so the 804 values with a space are the 790 with a comma and 14 more. Every value
with a bracket also has a comma. Of the 93 values with a lower-case letter, 79 have a comma and 14 do not; those 14
are the same 14 values that have a space and no comma.

Ten examples of each kind, in alphabetical order:

- **Comma:** `ABCB1, ABCG2, PROM1`; `ABCB1, ALDH1A1`; `ABCB1, ALDH1A1, CD44`; `ABCB5, NGFR, MCAM, SMCP`;
  `ABCG2, ALDH1A1, BMI1`; `ABCG2, ALDH1A1, BMI1, PROM1`; `ABCG2, ALDH1A1, CD44`; `ABCG2, ALDH1A1, PROM1, CD44`;
  `ABCG2, CD34, THY1, TP63`; `ABCG2, CD44`.
- **Bracket:** `ABCG2, PROM1, CD44, CXCR4, [ITGA2, ITGB1]`; `ADGRE1, [ITGAM, ITGB2]`;
  `ALDH1A1, PROM1, CD24, CD44, [ITGA1, ITGA2, ITGA3, ITGA4, ITGA5, ITGA6], CXCR4, EPCAM`; `BCL6, [CD3D, CD3E, CD3G]`;
  `CCR3, CD14, FUT4, [FCGR3A, FCGR3B], ENPP3, CD44, PTPRC, ITGA4, CD63, CEACAM8`;
  `CCR7, IL7R, IL2RA, CD27, BTLA, CD28, [CD3D, CD3E, CD3G], CD4, PTPRC, PTPRC, SELL, CD8A, CTLA4, PDCD1, HAVCR2`;
  `CCR7, [CD3D, CD3E, CD3G], CD4, PTPRC, SELL, CD8A, TRA, TRB`;
  `CD14, CD19, MS4A1, CD27, [CD3D, CD3E, CD3G], CD38, CD79A, IgG family`;
  `CD14, CD19, MS4A1, [CD3D, CD3E, CD3G], NCAM1`; `CD14, [FCGR3A, FCGR3B]`.
  Two values are one bracketed group and nothing else: `[CD3D, CD3E, CD3G]` and `[FCGR3A, FCGR3B]`.
- **Space:** the first ten in alphabetical order are the ten comma examples above. The first ten of the 14 with a
  space and no comma: `ALDH family`; `Albumin family`; `Aldehyde dehydrogenase 1 family`; `CD1 family`;
  `Calponin family`; `Chromogranin family`; `Cytokeratin family`; `HLA-ABC family`; `HLA-DR family`; `MB2 family`.
  The other four are `MHC class I`, `S100 family`, `TSC-22 family` and
  `macrophage galactose-type C-type lectin family`.
- **Lower-case letter:** `ACTA1, Calponin family, SMTN`; `AFP, Albumin family, MET, KRT19`; `ALDH family`;
  `ALDH family, ALDH1A1, CD44`; `ALDH family, CD24, CD44`; `ALDH family, CD34`; `ALDH family, CD44`;
  `ALDH family, CD44, TFRC, ITGA6`; `ALDH family, POU5F1`; `ALDH family, PROM1`.

### 2. Values that equal a gene symbol

| Compared with | Distinct values that match |
|---|---:|
| A human gene symbol of `data/phase1/orthologs_human_mouse.csv` (`human_gene_name`; 17,093 distinct names) | 257 |
| A symbol of the 16,959-gene table (`analysis/conserved_contribution/gene_conservation_core.csv`) | 257 |
| The 15,940-gene space with a defined C | **256** |

- The script's line "CellMarker symbols: 1101 unique; in valid space: 256" is returned: 1,101 and 256.
- The one value in the 16,959-gene table without a defined C is `MUC16`.
- All 256 are among the 297 single-symbol values. Of the other 41 single-symbol values, 40 are not in the ortholog
  table and one (`MUC16`) has no defined C.
- 938 of the 2,218 rows carry one of the 256 matching values; 1,280 rows do not.
- The gene space was read from the stored table of `gate_lib.build_gene_table()`, which `run_gate.py` writes on its
  line 35; "defined C" is a non-empty `C_pearson`, as in `highN_tf_pvalues.py`, line 38.

The twenty values outside the gene space with the most rows (845 values are outside; these twenty are all those with
six rows or more, so there is no tie at the cut):

| Rows | Value | Kind |
|---:|---|---|
| 39 | `CD68` | single symbol, not in the ortholog table |
| 27 | `[CD3D, CD3E, CD3G]` | list |
| 22 | `ALDH1A1` | single symbol, not in the ortholog table |
| 20 | `CD24, CD44` | list |
| 19 | `PROM1, CD44` | list |
| 11 | `POU5F1` | single symbol, not in the ortholog table |
| 10 | `CD14, [FCGR3A, FCGR3B]` | list |
| 10 | `ITGAM, ITGAX, IL3RA, CD14, FUT4, [FCGR3A, FCGR3B], CD33, CEACAM8, HLA-DR family` | list |
| 9 | `ENG, NT5E, THY1` | list |
| 8 | `ALDH family` | a family name |
| 8 | `ALDH1A1, CD24, CD44` | list |
| 8 | `ALPG` | single symbol, not in the ortholog table |
| 8 | `[CD3D, CD3E, CD3G], CD4, CD8A` | list |
| 7 | `ALDH1A1, PROM1` | list |
| 7 | `CD19, CD27, IgD family` | list |
| 7 | `ENG, CD44, NT5E, THY1` | list |
| 7 | `PECAM1, CD34` | list |
| 6 | `KRT19, KRT7` | list |
| 6 | `PROM1, NES` | list |
| 6 | `[CD3D, CD3E, CD3G], NCAM1` | list |

### 3. The code that makes the join

In all three places the column read is `gene_symbol`, and a value matches when the whole cell value is equal, as a
string, to a gene symbol. Nothing is split, trimmed or changed in case.

| File | Line | Code | What it does |
|---|---:|---|---|
| `analysis/conserved_contribution/gate_lib.py` | 28 | `CELLMARKER_H = ROOT / "data/validation/cellmarker/cellmarker_human_filtered.csv"` | The path. `gate_lib.py` does not read the file itself |
| `gate_lib.py` | 71 | `ens2sym = dict(zip(o.human_ensembl_id, o.human_gene_name))` | The symbol of each gene, from the ortholog table |
| `gate_lib.py` | 105 | `"symbol": [ens2sym.get(g, g) for g in genes],` | The `symbol` column of the gene table |
| `analysis/conserved_contribution/block2_w3_tfcensus.py` | 99 | `sym_to_pos = {s: i for i, s in enumerate(valid["symbol"].values)}   # published: last wins` | Symbol to position in the 15,940-gene space |
| `block2_w3_tfcensus.py` | 120 | `cm = pd.read_csv(G.CELLMARKER_H)` | Reads the file |
| `block2_w3_tfcensus.py` | 121 | `cm_syms = set(cm["gene_symbol"].dropna().astype(str))` | The column, as a set of whole values |
| `block2_w3_tfcensus.py` | 122 | `cm_all_pos = {sym_to_pos[s] for s in cm_syms if s in sym_to_pos}` | **The join:** the whole value must be a key of `sym_to_pos` |
| `block2_w3_tfcensus.py` | 123 | `cm_nontf_pos = np.array(sorted(cm_all_pos - set(census_pos.tolist())), int)` | The 232 genes of T217 |
| `scripts/cellmarker_35type_rerun.py` | 55 | `ens_to_symbol = dict(zip(orthologs["human_ensembl_id"], orthologs["human_gene_name"]))` | The symbol of each gene |
| `scripts/cellmarker_35type_rerun.py` | 59 | `gene_symbols = [ens_to_symbol.get(g, g) for g in gene_ids]` | Symbols of the 16,959 centroid columns |
| `scripts/cellmarker_35type_rerun.py` | 66 | `cellmarker_all_genes = set(cellmarker["gene_symbol"].dropna().unique())` | The column, as a set of whole values |
| `scripts/cellmarker_35type_rerun.py` | 68 | `cellmarker_in_bg = cellmarker_all_genes & set(gene_symbols)` | **The join:** a set intersection of whole values with symbols |
| `scripts/cellmarker_35type_rerun.py` | 87 to 89 | `matches = cellmarker[cellmarker["cell_type"].str.lower() == cm_name.lower()]` … `cellmarker_per_type[cw_type] = markers & set(gene_symbols)` | The same join for the markers of one cell type |

- The rerun script joins against all 16,959 columns, so it finds 257 (with `MUC16`). Its result file stores that
  count: `"n_cellmarker_genes": 257`. These are the reference set of T34 and T35.
- The conserved-contribution gate reaches the file through `gate_lib.CELLMARKER_H` in the same way
  (`run_gate.py`, lines 146 to 148: `cm_syms = cm["gene_symbol"].dropna().unique().tolist()`, then
  `cm_pos = syms_to_pos(cm_syms)`, which keeps a value `if s in sym_to_pos`, lines 130 to 134).

### 4. After splitting the lists (a count only)

Split rule used for the count: brackets removed, the value split on commas, blanks trimmed.

| | Distinct entries |
|---|---:|
| After the split | 765 |
| Capital letters and digits only | 729 |
| Other | 36 |
| In the ortholog table | 620 |
| In the 16,959-gene table | 619 |
| **In the 15,940-gene space with a defined C** | **612** |
| Further genes of the gene space, over the 256 of the exact match | **356** |
| Genes of the exact match that the split loses | 0 |

- The 36 other entries are 33 names of families or classes (for example `ALDH family`, `HLA class II`,
  `Cytokeratin family`) and three hyphenated gene symbols: `HLA-DRA`, `NKX2-5`, `NKX6-1`.
- Seven entries are in the 16,959-gene table without a defined C: `ADGRA3`, `CSF2RA`, `HMGA1`, `IGHM`, `IGKC`,
  `MUC16`, `PRSS50`. One (`AHSP`) is in the ortholog table and not in the 16,959-gene table.
- An addition to what was asked, also a count: of the 612, 73 are census transcription factors (joined by Ensembl
  ID, as the script joins the census) and 539 are not. The corresponding numbers of the exact match are 24 and 232.

### 5. The 232 genes of T217 and "Normal cell"

The 232 genes were rebuilt by the script's definition (the 256 less the 24 census genes; RV22 stores the counts
256, 232 and 1,217, and all three are returned).

| Of the 232 genes of T217 | Genes |
|---|---:|
| Listed for at least one row whose `cell_category` is "Normal cell" | **205** |
| of which listed for "Normal cell" rows only | 171 |
| of which listed for both categories | 34 |
| Listed for "Cancer cell" rows only | 27 |

"Listed" means that the row's whole `gene_symbol` value is the gene's symbol, which is how the script matches. The
file has two categories: 1,625 rows are "Normal cell" and 593 are "Cancer cell". For the 256 genes before the census
is taken out, the same counts are 222 and 34.

---

## L9(b). The sign of T49 and T50

Both stored correlations are against the "rigidity score", which the scripts define as minus the residual. Against
the residual itself both take the opposite sign. Neither p changes.

| | T49 (promoter phastCons conservation) | T50 (H3K27ac enhancer conservation) |
|---|---|---|
| File of the stored statistic | `output/validation/t3e_chromatin/spearman_primary_result.json` | `output/validation/t3e_enhancer/spearman_primary_result.json` |
| Field, and stored value | `rho`: −0.058263 | `spearman_rho`: −0.4285714285714286 |
| Stored p | `p_value`: 0.739546 (rounded by the script to six decimals) | `p_value`: 0.3965014577259473 |
| n | 35 | 6 |
| Line that computes it | `scripts/t3e_step2_compute.py`, line 230: `rho, p = stats.spearmanr(merged['mean_phastCons'], merged['rigidity_score'])` | `scripts/t3e_step3b_enhancer.py`, lines 797 and 798: `rho, pval, ci_lo, ci_hi = spearman_ci(` / `df['mean_jaccard'].values, df['rigidity_score'].values, n)` |
| What the predictor was correlated with | `rigidity_score`. Defined in `scripts/t3e_step2_phastcons.py`, line 481: `df['rigidity_score'] = -df['residual_magnitude']  # higher = more rigid` | The same `rigidity_score`, read from `output/validation/t3e_chromatin/rigidity_scores.csv` (line 577) and taken per type on line 740: `rig_score = rig_row['rigidity_score'].values[0]` |
| Stored per-type values used here | `output/validation/t3e_chromatin/rigidity_conservation_merged.csv`: `mean_phastCons`, `residual_magnitude`, `rigidity_score`, 35 types | `output/validation/t3e_enhancer/conservation_scores.csv`: `mean_jaccard`, `rigidity_score`, 6 types; `residual_magnitude` from `rigidity_scores.csv` |
| Recomputed as the script does (against `rigidity_score`) | ρ = −0.058263, p = 0.739546 | ρ = −0.428571, p = 0.3965014577259473 |
| **Against the per-type residual itself** | **ρ = +0.058263, p = 0.739546** | **ρ = +0.428571, p = 0.3965014577259473** |
| Does the p equal the stored p | Yes, at the six decimals stored (recomputed 0.7395459178859107) | Yes, exactly |
| S1 Table | Sheet "Biological Predictors", row 14, "Chromatin conservation": 0.0583, p 0.7395, n 35. That is the sign against the residual itself | No row. The sheet has 15 features and none is the enhancer test |
| S1 Text, line 62 | "(8) Promoter phastCons conservation (UCSC 20-way), ρ = −0.058, NS." | "(9) H3K27ac enhancer conservation (ENCODE), ρ = −0.429, n = 6, NS." |

- For every type `rigidity_score` equals minus `residual_magnitude` in the stored tables (35 of 35; 6 of 6).
- The same two values are returned when the residual is taken from `output/phase2/scaled_35types/residuals_ranked.csv`
  instead. Its residuals differ from those of `rigidity_scores.csv` by at most 8.5 × 10⁻⁶ and are in the same order.
- S1 Text line 62 opens with "all Spearman ρ against the residual unless noted" and then prints both values with the
  sign they have against minus the residual. S1 Table prints T49 with the other sign. The S1 Table value comes from
  `analysis/biological_predictors/univariate_correlations.csv` (row "Chromatin conservation": 0.0583, p 0.7395).
- By ruling 5 of the brief 9 block, T49 takes +0.058 and T50 takes +0.429. The table of this lookup changes no file.

---

## L9(c). Where the marker list was downloaded from, and which release it is

What the record shows is stated below. No conclusion is drawn about the release.

### 1. Every record of the download found on this machine

**Records that carry an address.** "First written" is the date of the earliest commit that has the line.

| Record | Line quoted | First written | File date on disk |
|---|---|---|---|
| `output/validation/issue073_cellmarker/issue073_summary.md`, line 43 | `- CellMarker 2.0 (http://xteam.xbio.top/CellMarker/)` | 2026-03-16, commit `0f2c22d` of the earlier history: the commit that added the raw files | 2026-09-18 (this clone); 2026-07-14 (`~/cellwarp`) |
| `scripts/v3_cellmarker_validation.py`, lines 347 to 351 | `"version": "CellMarker 2.0",` / `"filter": "Experiment (wet-lab validated only)",` / `"download_date": "2026-03-16",` / `"download_commit": "0f2c22d",` / `"source_url": "http://xteam.xbio.top/CellMarker/",` | 2026-03-22, commit `c74d4dc` of the earlier history | 2026-09-18; 2026-07-14 |
| `output/validation/v3_cellmarker/v3_cellmarker_results.json`, lines 74 to 78 | The same five fields, written by that script; line 78: `"source_url": "http://xteam.xbio.top/CellMarker/",` | 2026-03-22, commit `c74d4dc` | 2026-09-18; 2026-07-14 |
| `DECISIONS.md`, line 2150 (earlier history only; removed on 2026-05-01 by `baac40c`) | `**CellMarker metadata:** CellMarker 2.0, wet-lab validated (Experiment source only), downloaded 2026-03-16 (commit 0f2c22d), http://xteam.xbio.top/CellMarker/` | 2026-03-22, commit `c0c6c27` of the earlier history | not on disk |
| `docs/submission/key_resources_table.md`, line 17 (earlier history only; not in this clone) | `\| CellMarker 2.0 \| CellMarker database \| http://xteam.xbio.top/CellMarker \|` | 2026-04-05, commit `18459fe` of the earlier history; the line number is that of the last commit of the bundle (`220ae50`, 2026-05-31) | not on disk |
| `docs/declarations.txt`, line 75 | `- CellMarker 2.0 (http://bio-bigdata.hrbmu.edu.cn/CellMarker/, downloaded` / `2026-03-16). …` | 2026-04-04, commit `80a584c` of the earlier history, as `- CellMarker 2.0: http://bio-bigdata.hrbmu.edu.cn/CellMarker/ (downloaded 2026-03-16).` **This is the first appearance of this address in either history.** The present wording is from `2520d5d` (2026-07-25) | 2026-09-18; 2026-08-24 |
| `DATA_SOURCES.md`, line 162 | `The raw CellMarker database is not redistributed here; obtain it from CellMarker 2.0 (http://bio-bigdata.hrbmu.edu.cn/CellMarker/, downloaded 2026-03-16) and apply the same filter to regenerate. Reference: Hu et al., CellMarker 2.0, Nucleic Acids Research, 2023.` | The file carries this address since the first commit of this clone (`7ff03f8`, 2026-06-17) and not at the last commit of the bundle (2026-05-31); the present wording of the line is from `7533498` (2026-07-26) | 2026-09-18; 2026-08-22 |

**The download itself.** Commit `0f2c22d` of the earlier history ("analysis: ISSUE-073 CellMarker validation —
identity gene circularity CLOSED", 2026-03-16 10:53:39 −0400) added four files under `data/validation/cellmarker/`:
`Human_cell_markers.txt`, `Mouse_cell_markers.txt`, `cellmarker_human_filtered.csv` and
`cellmarker_mouse_filtered.csv`, with the four result files of issue 073. Its message says "CellMarker 2.0 wet-lab
markers (Experiment source only)". The only address in the tree of that commit is the line of
`issue073_summary.md` quoted above.

**What no record shows.**

- No file of this clone (the files of this brief apart), of `~/cellwarp` or of the earlier history holds the text
  `Human_cell_markers` or `Cell_marker_Human`: no script reads the raw file by name and no download command is
  recorded. The filtered file was committed with the raw file and without a script that makes it.
- No record gives the address of the file itself (`…/CellMarker/download/Human_cell_markers.txt`). Every address is
  the address of the site.
- Shell history (`~/.zsh_history`, `~/.bash_history`, `~/.zsh_sessions/`): no line with CellMarker, either address or
  issue 073.
- The session records under `~/.claude/projects/` begin on 2026-10-21, so the session of 16 March 2026 is not
  among them. The only records there that name either address are those of the revision sessions of November.
- No file named `Human_cell_markers.txt`, `Mouse_cell_markers.txt` or `Cell_marker_Human.xlsx` exists under the home
  folder (search by name, any case, for `*cell_marker*`, `*cellmarker*` and `issue073*`; 131 folders under
  `~/Library` and the trash folder could not be read). `issue073*` exists only as the output folder
  `issue073_cellmarker` in this clone, in `~/cellwarp`, and in three copies under `~/cellwarp_plans/`.
- A report of the BFG repository cleaner dated 2026-03-20 (`~/cellwarp.bfg-report/`) names no CellMarker file.

**Where the earlier history is.** `~/cellwarp_plans/cellwarp-backups/` holds git bundles dated 30 May to 10 June
2026 and two bare mirrors dated 30 and 31 May, whose contents I did not read. I used
`cellwarp-full-history-20260531-144719-presquash.bundle` (287,558,760 bytes; file date 2026-05-31 14:47; sha256
`c82d15d0…3db7f04`; 617 commits from 2026-03-12 to 2026-05-31). It was cloned with `git clone --bare` into the
session's scratch folder and read there. The bundle and the backup folder were not changed, and no git command was
run in `~/cellwarp`.

### 2. The raw downloaded file

| | |
|---|---|
| Name | `data/validation/cellmarker/Human_cell_markers.txt` |
| Where found | In the earlier history: added by `0f2c22d` (2026-03-16) and still in the tree at the last commit of the bundle (`220ae50`, 2026-05-31), with the same blob (`59d7f846…`). Not in any commit of this clone, whose first commit is dated 2026-06-17. Not on disk as a file |
| Size | 1,450,206 bytes |
| sha256 | `c74c8ed94bc2bdf7e540054d4a86cb9df94c955312e3c7cc0154582cf5132d16` |
| Form | Tab-separated text, ASCII, lines ending in CR LF, 15 columns |
| Header line | `speciesType	tissueType	UberonOntologyID	cancerType	cellType	cellName	CellOntologyID	cellMarker	geneSymbol	geneID	proteinName	proteinID	markerResource	PMID	Company` |
| Rows | 2,868 (2,869 lines with the header); every row has 15 fields |
| Species | `speciesType` is "Human" in all 2,868 rows |

Distinct values for the human rows (all rows):

| Column | Distinct values | Note |
|---|---:|---|
| Cell name (`cellName`) | **467** | 449 among the 2,117 "Normal cell" rows; 75 among the 751 "Cancer cell" rows |
| Tissue (`tissueType`) | **159** | One of them is "Undefined" (560 rows); 158 without it |
| Marker source (`markerResource`) | **4** | Experiment 2,258; Company 248; Single-cell sequencing 215; Review 147 |

Further counts of the same file, an addition to what was asked:

| | |
|---|---:|
| Entries of the marker column (`cellMarker`) when each cell is split on comma and space | 33,251 |
| Distinct entries of the marker column, split that way | 13,605 |
| The same when split on the comma alone and trimmed | 13,604 |
| Distinct publications (`PMID`) | 1,764 |
| Rows whose `geneSymbol` holds a comma | 1,651 |
| Rows whose `geneSymbol` is "NA" | 43 |

The mouse file of the same commit is `Mouse_cell_markers.txt`: 773,481 bytes, sha256 `5a8c6d48…c26cfc7`, 1,255
rows, all "Mouse", the same 15 columns; 389 cell names, 82 tissues (81 without "Undefined").

The file was written to the session's scratch folder to be read. It was not added to the tree.

### 3. Does the recorded filter return the 2,218 rows?

**Not by itself. With one more step it returns them exactly.**

| Step | Rows |
|---|---:|
| Raw file | 2,868 |
| `markerResource` equal to "Experiment" (the same rows contain "Experiment") | 2,258 |
| of which `geneSymbol` is "NA" | 40 |
| "Experiment" rows with a `geneSymbol` other than "NA" | **2,218** |

- The 2,218 rows, in the order of the raw file, with the columns `cellName`, `geneSymbol`, `cellType`, `tissueType`
  and `markerResource`, are equal row for row and value for value to `cellmarker_human_filtered.csv` (columns
  `cell_type`, `gene_symbol`, `cell_category`, `tissue`, `marker_source`).
- So the tracked list is the "Experiment" rows of the raw file less the 40 that have no gene symbol. The second
  step is not recorded in `DATA_SOURCES.md`.
- The filter keeps both cell categories: `DATA_SOURCES.md` describes the list as "experimentally-validated human
  marker entries", and 593 of its rows are "Cancer cell".
- `DATA_SOURCES.md` names the evidence classes "flow cytometry, immunohistochemistry, in-situ hybridization". The
  raw file has no column for the method; "Experiment" is the only value the filter reads.
- The filtered file committed on 2026-03-16 has the sha256 of the file tracked today, so the list has not changed
  since the download.

---

## L10. The marker check of the conserved-contribution gate (`run_gate.py`, lines 146 to 148)

Added in the second pass of brief 9 (step 6), on 2026-11-22. Read-only: nothing was run, and no file other than
this one was changed. The commands are in `COMMANDS_brief9_pass2.log`.

**In short.** The lines feed the second arm of the gate's "check 3b": is the top quartile of genes by C enriched
for marker genes. The result is stored in `analysis/conserved_contribution/gate_results.json`
(`check3b.H_cellmarker`: 124 genes against 65.5 expected, 1.89-fold, p at the floor of 1,000 draws). No text, table
or figure of the paper prints it, or a number derived from it.

### 1. What the check computes

`analysis/conserved_contribution/run_gate.py`:

| Lines | What they do |
|---|---|
| 126 to 135 | `sym_to_pos` maps a gene symbol to its position among the 15,940 genes with a defined C. `syms_to_pos()` keeps a value only `if s in sym_to_pos` |
| 146 to 148 | Read the marker list through `gate_lib.CELLMARKER_H` and take the distinct `gene_symbol` values: `cm_pos = syms_to_pos(cm_syms)`. The whole cell value is matched, as in the three scripts of lookup L9(a), so `cm_pos` holds the 256 genes of the whole-cell match |
| 182 to 213 | "CHECK 3b — coherent enrichment (expr-matched)", the only place `cm_pos` is used (line 196) |
| 185 to 191 | `overlap_enrichment(set_pos, ref_pos, n=1000)`: the number of genes of a set that are in a reference list, against the same number in 1,000 random sets drawn to match the set over 20 bins of mean expression; p = (random sets with at least the observed overlap + 1)/1,001, one-sided |
| 194, 196 | The set is the conserved set, the top quartile by C (C ≥ Q75 = 0.592; 3,985 genes). Arm H3b-i: its overlap with the transcription factors of the CollecTRI list. Arm H3b-ii: its overlap with the marker genes |
| 198 to 200 | The two p-values are adjusted together (Benjamini–Hochberg) |
| 207 | `pass_3b` is true if either arm has an adjusted p below 0.05 and more overlap than expected |
| 320 | The gate's verdict is "PASS" only if `pass_3b` is true (with checks 2, 3a and 4) |

The random generator is seeded once, at line 23 (`G.SEED`, 42), and is used by check 3a before check 3b.

The check is hypothesis H3b-ii of the deposited plan, `docs/preregistration_conserved_contribution_2026-06-05.md`,
lines 96 and 97: "H3b-ii: the conserved set is enriched for **CellMarker 2.0 canonical identity markers**". Its
lines 98 and 99 give the rule: "PASS(3b) iff ≥ 1 hypothesis is significant vs the expression-matched background
after FDR".

### 2. Where the result is stored

`analysis/conserved_contribution/gate_results.json` (tracked; unchanged since the first commit of this clone):

| Field | Stored value |
|---|---|
| `check3b.H_cellmarker.ref_n` | 256 |
| `check3b.H_cellmarker.observed` | 124 |
| `check3b.H_cellmarker.expected_matched` | 65.49 |
| `check3b.H_cellmarker.fold` | 1.8934188425713852 |
| `check3b.H_cellmarker.p` | 0.000999000999000999 (1/1,001: no random set reaches the observed overlap) |
| `check3b.H_cellmarker.p_adj` | 0.000999000999000999 |
| `check3b.H_tf` (the other arm) | `ref_n` 287; 127 against 75.932; fold 1.6725; p and adjusted p 1/1,001 |
| `check3b.pass`; `verdict.pass_3b`; `verdict.verdict` | true; true; "PASS" |

Numbers derived from the marker arm: the adjusted p of the other arm (the two are adjusted together),
`check3b.pass`, `verdict.pass_3b` and `verdict.verdict`. As stored, the pass does not rest on the marker arm: the
transcription-factor arm is at the floor, so its adjusted p is at most 2/1,001 whatever the marker p is.

### 3. Whether the paper prints it

**It does not.**

- Searched for the fold (1.89), the counts (124; 65.49 or 65.5), "H3b", "3b", "coherent enrichment" and "CellMarker",
  and for the same of the other arm (1.67; 127; 75.9): the three submitted texts (`manuscript_combined.txt`,
  `S1_Text.txt`, `S2_Text.txt`), every cell of the files of the supporting tables under
  `docs/supplementary_materials/` (11 CSV files, 4 workbooks) and the 958 text objects of the ten revised
  figures. No number of the check is in any of them. The only matches were by accident, all in the per-gene
  table S11: 12 gene names such as `SH3BP2` for "H3b", and digits inside other numbers. The searchable text of the
  11 submitted figure files has no match either, but several of their panels are pasted images, so that is weak
  evidence; the stronger one is that no builder of a figure of the paper reads `check3b` (the only tracked script
  that reads it besides `run_gate.py` is `make_figure.py`, below).
- The word "CellMarker" is in two cells of the paper's files and nowhere else: S13 Table, rows 34 and 35, the
  descriptions of T34 and T35. It is not in the manuscript, in S1 Text or in S2 Text.
- The texts do not mention the gate, its verdict or check 3b. What they state about the conserved genes and
  transcription factors (manuscript lines 22, 105, 124 and 190) is check 3a and its run at 1,000,000 draws
  (T93, T94), the 73 master regulators, not check 3b.
- No row of the inventory reads `check3b`. Its p is a stored p-value that no row carries. `RESULTS_brief8.md`,
  item 6, counts 16 "other transcription-factor draws and overlap tests" among the 81 stored p-values that the texts
  do not report; no file of the revision names those 16 one by one, so the record does not say whether this p is
  among them.

Three files of the repository that are not part of the paper do name the check:

| File | What it says |
|---|---|
| `CROSSWALK.md`, lines 313 and 314 | Lists "TF fold-enrichment at conserved end (joint-matched) \| 1.67" and "CellMarker fold-enrichment (raw) \| 1.89" among the claims of Results §5, with the status "mapped". The submitted texts print neither number |
| `docs/preregistration_conserved_contribution_2026-06-05.md`, lines 91 to 99 (mirrored as `docs/submission/figures_for_review/Supplementary_Preregistration.md`) | Pre-specifies the check and calls the list "CellMarker 2.0". `SCOPE.md`, lines 36 and 37, marks both files as the pre-specification of record of the paper |
| `analysis/conserved_contribution/make_figure.py`, lines 66 and 67 | Draws the two folds into `gate_figure.png`, which is not a figure of the paper (`reproduce/figure_script_map.md` does not list it) |

### 4. An addition: every script that reads the marker list

Not asked. Lookup L9(a), section 3, gave the join of the scripts of T217, T34 and T35 and, in a note, of
`run_gate.py`: three of the scripts below. It did not list the other four, although its own search reaches them
(entry 21 of `COMMANDS_brief9.log`, a grep of every Python file for the path of the list). A search of all tracked
scripts for that path finds seven that read the list, and all seven match the whole cell value.

| Script | Lines of the join | What it computes | Stored in | Printed in the paper |
|---|---|---|---|---|
| `analysis/conserved_contribution/block2_w3_tfcensus.py` | 120 to 123 | T217 | RV22; with the split, RV24 | Yes: the sentence on the markers (manuscript lines 105, 190; S1 Text lines 80, 96) |
| `scripts/cellmarker_35type_rerun.py` | 66, 68; 87 to 89 | T34, T35 | Its result file; with the split, RV25 | Yes: S13 Table, rows 34 and 35 |
| `analysis/conserved_contribution/run_gate.py` | 146 to 148 | Check 3b, marker arm (this lookup) | `gate_results.json`, `check3b.H_cellmarker` | No |
| `analysis/conserved_contribution/run_robustness.py` | 65, 66, 70; used at 94 | The same overlap against sets matched on expression and specificity | `robustness_results.json`, `joint_matched_3b.CellMarker`: 124 against 107.3, fold 1.156, p = 0.011 (11/1,001) | No: none of its numbers was found by the search of section 3 |
| `analysis/sensitivity_analyses/ortholog_retention.py` | 47 to 61 | For each cell type, the share of its marker values that are one-to-one ortholog symbols; a value that is a list of symbols counts as one marker that is not retained | `cellmarker_retention.csv`; `ortholog_retention_results.json`, `cellmarker_secondary` (ρ = 0.308, p = 0.086, 32 types) | No. `docs/supplementary_materials/table_S8_marker_ortholog_retention.csv` is this file byte for byte, and `MANIFEST.md` lists it as a legacy file: "the S8 Table was cut from the current paper". "S8" does not occur in the manuscript or in S1 Text |
| `scripts/cellmarker_background_validated.py` | 70, 71 | The expression-matched test of T35, rebuilt in March | `output/validation/v3_cellmarker/v3_background_validated.json` (fold 3.3247, the unrounded form of T35's stored 3.325) | Only as T35 |
| `scripts/v3_cellmarker_validation.py` | 118, 122 | The validation record of March | `output/validation/v3_cellmarker/v3_cellmarker_results.json` | No |

- Four more tracked files name the list or its results without reading the list: `reproduce/validate.py` (lines 102
  to 126: three of its 232 checks compare the stored fold and two p-values of T34 and T35 with typed values, each
  marked "not in current paper (CellMarker validation tooling; old Fig S6, cut)"),
  `scripts/54_rebuild_figS6_matplotlib.py` and `scripts/generate_phase1_figures.py` (`fig2b_cellmarker`), which draw
  panels that are not in the current paper from the result file of T34 and T35, and
  `scripts/hpa_35type_validation.py`, which copies its numbers for comparison.
- RV24 and RV25 wrote their results under `analysis/redteam/revision/`. The result files of the seven scripts
  above are as they were: they hold the values of the whole-cell join.
