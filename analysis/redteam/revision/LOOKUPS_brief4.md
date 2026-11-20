# LOOKUPS_brief4.md: L4

A report, not an analysis: no rule, no manuscript claim, nothing rerun and nothing fixed. Every figure comes from a
command in `COMMANDS_brief4.log` or from a file named beside it. The three added checks and the two rules of conduct
are the adviser's of 2026-11-19 (`IMPLEMENTATION_NOTES_brief4.md` quotes the instruction).

Network use: 30 CELLxGENE Discover curation records and 15 HEAD requests for the pan-Census files; Census 2025-11-08
`datasets` and obs tables for checks a and b. No expression data was downloaded.

## What is flagged

Seven things, the largest first. The first two are outside what the brief expected.

1. **Andrews and HCA: the cells are not the labelled cells.** Both scripts pass the row positions of a metadata query
   as Census cell coordinates. Of 72,116 cells fetched for Andrews, 164 carry the requested label. For HCA, 61 of 5,000
   (B cell), 48 of 5,000 (endothelial cell) and 6 of 15,358 (hepatocyte) do. This reaches three reported numbers: the
   Andrews value (0.797), the HCA × MCA value (1.003) and the HCA × Tabula Sapiens within-human control (0.728).
   Check a, below.
2. **Pan-Census: for 14 of the 15 files the script normalized `X`, and the source's record says the raw counts are in
   `raw.X`, not `X`.** Only "Adult duodenum" has its raw counts in `X`. Which of the 15 files were in the cache is not
   recorded; two exceed the downloader's 5 GB limit. Check c.
3. **Basal ganglia: the matrix is neither counts nor log2(CPM + 1).** The scripts applied no normalization of their
   own. RV5 to RV7 deal with this.
4. **Mouse lemur: cannot tell.** The script chose one of three treatments from the largest value in the first 100
   cells, and only printed which.
5. **Mouse Cell Atlas: cannot tell.** The script's docstring says integer UMI counts; the code does not test it and
   the file is not on disk.
6. **PanSci: cannot tell.** The file is named `genecount`; the code does not test it and nothing is on disk.
7. **Macaque (Qu): counts by the code path, not checked by content.** Nothing is on disk.

Not flagged: Tabula Sapiens, Tabula Muris Senis, CellHint and Sun2023. Their pre-normalization matrices are on disk
and every stored value is an integer (check b).

## The table

One row per dataset: `l4_inputs.csv` (27 rows, the 15 pan-Census files one row each). The same content, shortened:

| Dataset | Script that read it | Source | Matrix read | Integer counts? How known | Normalization applied | Flag |
|---|---|---|---|---|---|---|
| Tabula Sapiens (primary human) | `scripts/08_scaled_procrustes.py`, `src/cellwarp/data_loader.py`; phase-1 path `scripts/01`, `02`, `src/cellwarp/qc.py` | Census API, 2025-11-08 | Census X layer; `X_name` not passed, the client's default is `"raw"` | **Yes**, content check: 0 of 181,374,973 values non-integer, four assays | `normalize_total(1e4)`, `log1p` | none |
| Tabula Muris Senis (primary mouse) | same | Census API, 2025-11-08 | same | **Yes**, content check: 0 of 115,188,340, two assays | same | none |
| Sun2023 | `scripts/17_sun2023_expanded.py` | Cell Ranger output, OMIX002605 | MatrixMarket matrix via `read_10x_mtx` | **Yes**, content check on Gate 2's copies of the source files: 0 of 121,476,588, headers say "integer" | `normalize_total(1e4)`, `log1p` | none for the matrix |
| PanSci | `scripts/pansci_replication.py` | local `<tissue>_genecount.mtx.gz`; GEO GSE247719 | MatrixMarket matrix via `mmread` | **Cannot tell**: file name and code path only | 1e4 / row sum, `log1p` | cannot tell |
| CellHint | `scripts/33_cellhint_replication.py` | Census API, 2025-11-08 | Census X layer, default `"raw"` | **Yes**, content check: 0 of 383,491,905, seven assays | `normalize_total(1e4)`, `log1p` | none for the matrix |
| Pan-Census, 15 files | `analysis/census_replication/02d_download_h5ad.py`, `02_run_replication.py` | h5ad files downloaded from CELLxGENE Discover | `adata.X` of each file; `.raw` never read | **No for 14, yes for 1**, per each file's curation record; no content check (not on disk) | `normalize_total(1e4)`, `log1p` on `X` | **flagged, 14 files** |
| Andrews 2024 liver | `scripts/31_andrews_replication.py` | Census API, 2025-11-08 (the manuscript cites GEO GSE240429) | Census X layer, default `"raw"` | Raw layer by the code path; **the cells fetched are not the intended ones** | 1e4 × value / row sum, `log1p` | **flagged, cell selection** |
| HCA (pooled Census query) | `scripts/13_t1a_hca_download.py`; read by `scripts/14` and `scripts/15` | Census API; stats file records version "stable" | Census X layer, default `"raw"` | Raw layer by the code path; **the cells fetched are not the intended ones** | 1e4 × value / row sum, `log1p` | **flagged, cell selection** |
| Mouse Cell Atlas | `scripts/12_t1a_mca_download.py`; read by `scripts/14` | GEO GSE108097, "BatchRemoved" DGE text | text parsed with `float()` | **Cannot tell**: docstring says integer UMI counts, no test | 1e4 × value / row sum, `log1p` | cannot tell |
| HCA × Tabula Sapiens control, Tabula Sapiens arm | `scripts/15_hca_centroid_comparison.py` | phase-1 cells (`data/phase1/human_qc.h5ad`) | `X` of the normalized file | Yes by the code path of the phase-1 cells | none in `scripts/15` | none for this arm |
| Mouse lemur | `analysis/mouse_lemur/01_run_pipeline.py` | h5ad downloaded from CELLxGENE Discover, 2026-04-05 | `adata.X`; `.raw` never read | **Cannot tell** | one of three, not recorded | cannot tell |
| Macaque (Qu 2022) | `analysis/macaque/qu_dry_run.py`, `reconstruct_qu12_and_hm_control.py` | GEO GSE196792, 10x matrices | MatrixMarket matrices via `mmread` | Yes by the code path; not checked by content | `normalize_total(1e4)`, `log1p` | content not checked |
| Basal ganglia (HMBA) | basal-ganglia repository, `analysis/bg/*.py` | consortium file `aligned_log2_20250630.h5ad` | `X` as stored | **No**: log2(1 + [ln(1 + CPM) rescaled to 10⁶]) | none | **flagged** |

Notes on the table:

- **No script passes `X_name`.** A search of `scripts/`, `src/` and `analysis/` outside the red-team folders finds
  none. That the Census reads returned the raw layer rests on the client's default and, for the three datasets on
  disk, on rebuilds that read `X["raw"]` by name and reproduce the deposited centroids (2.4e-07 for the two primary
  arms, 4.4e-16 for CellHint).
- **Several scripts say "CPM" in a comment and use 10⁴.** The code is what the table reports.
- **PanSci.** `DATA_SOURCES.md` line 19 gives `data/replication/pansci/pansci.h5ad` as the required path; the script
  reads the three per-tissue `genecount` files instead.
- **Andrews.** The manuscript and `docs/declarations.txt` give GEO GSE240429 as the source; the code reads Census.
- **Mouse lemur.** The branches are: largest value above 50, normalize and log; above 15, log only; otherwise
  nothing (lines 215 to 233). The Discover curation record of the dataset would say where its raw counts are; that
  read was outside what this brief allows.
- **CellHint, seen in passing.** The obs read for check b shows `is_primary_data` False for 291,241 of the 324,447
  cells selected before QC. It does not bear on the matrix question. Brief 3's RV1 noted that this column was outside
  its reads.

## Added check a: which cells Andrews and HCA fetched

Census 2025-11-08, obs and `datasets` tables only. Each script's own `get_obs` call was repeated with `soma_joinid`
added to the columns, its own later filters were applied, and obs was read for the index values it passes as
`obs_coords`. Table: `l4a_cell_selection.csv`.

**The fault.** `scripts/31_andrews_replication.py` line 233 and `scripts/13_t1a_hca_download.py` line 253 both read

    soma_joinids = obs_df.index.values

and pass that to `get_anndata(obs_coords=...)`. Neither asks `get_obs` for `soma_joinid`.

- In every one of the 23 queries replayed, `obs_df.index` is a plain 0 to n−1 row index and differs from
  `soma_joinid`. In the 11 Andrews queries, where rows were counted, the two agree in no row.
- So the scripts fetch the cells whose `soma_joinid` equals a row position. Those are cells near the start of the
  Census table, whatever they are.

**Andrews** (11 queried labels, mapped to six types; 72,116 cells).

| Mapped type | Labels queried | Cells after the script's filters | Same as `andrews_download_stats.json` | Index values passed | `soma_joinid` of the intended cells | Fetched cells with the requested label |
|---|---:|---:|---|---|---|---:|
| hepatocyte | 4 | 56,658 | yes, all 4 | 0 to 33,994 | 942,200 to 10,033,123 | 6 |
| endothelial cell | 3 | 7,077 | yes, all 3 | 0 to 4,726 | 31,847 to 950,664 | 0 |
| CD8-positive, alpha-beta T cell | 1 | 3,557 | yes | 0 to 3,556 | 1,838,837 to 1,854,887 | 0 |
| CD4-positive, alpha-beta T cell | 1 | 2,463 | yes | 0 to 2,462 | 1,838,836 to 1,854,914 | 0 |
| B cell | 1 | 632 | yes | 0 to 631 | 66,911 to 68,129 | 0 |
| macrophage | 1 | 1,729 | yes | 974 to 2,702 | 1,153,041 to 1,163,294 | 158 |

- None of the index values passed is the `soma_joinid` of an intended cell, for any label.
- What was fetched instead, for the label "hepatocyte" (rows 0 to 2,708): mature microglial cell 792, macrophage 549,
  erythrocyte 319, monocyte 147 and 16 other types, from five datasets; tissues endocrine gland 843, brain 792,
  liver 711, immune system 363. None of the 2,709 is primary data.
- The six "types" largely share cells. Ten of the 11 labels fetch rows starting at 0, so rows 0 to 631 enter five of
  the six types.
- This agrees with the tracked centroids. In `output/validation/andrews_replication/centroids_andrews_human.csv` the
  "hepatocyte" row has ALB at 0.184. In four other tracked human centroid tables hepatocyte ALB is 4.62 (Tabula
  Sapiens, six types), 4.58 (Tabula Sapiens, 35 types), 4.58 (CellHint) and 5.41 (the second human atlas of
  `scripts/09`). The Andrews "hepatocyte" row has CD4 at 0.994 and CD79A at 0.558, against 0.04 and 0.001 in Tabula
  Sapiens hepatocytes. The "B cell" row has CD79A at 0.105 against 2.12.

**HCA** (three types as instructed; the generator was replayed through the earlier types in the script's order).

| Type | Cells matching the filter | After the script's filters | Sampled | Same count as `hca_download_stats.json` | Index values passed | Fetched cells with the requested label | Datasets among the fetched cells | Datasets in the stats file | Datasets among the intended cells |
|---|---:|---:|---:|---|---|---:|---:|---:|---:|
| B cell | 538,478 | 311,123 | 5,000 | yes | 160 to 423,971 | 61 | 85 | 85 | 81 |
| endothelial cell | 450,001 | 216,537 | 5,000 | yes | 0 to 416,276 | 48 | 74 | 74 | 124 |
| hepatocyte (not capped) | 44,544 | 15,358 | all | yes | 0 to 24,892 | 6 | 8 | 8 | 5 |

- None of the index values passed is the `soma_joinid` of an intended cell.
- The fetched "B cells" are 151 cell types, led by oligodendrocyte 487, myeloid cell 249 and mature NK T cell 195;
  1,548 of the 5,000 are from brain. The fetched "hepatocytes" are 57 types, led by classical monocyte 3,217; 5,626
  are from bone marrow and 5,374 from blood. All 15,358 intended hepatocytes are liver cells.
- **The stats file records the fetched cells, not the intended ones.** Its dataset counts (85, 74, 8) equal those of
  the cells at the row positions, not those of the intended cells (81, 124, 5). So the deposited `hca_t1a.h5ad` was
  built this way. The stats file gives the Census version as "stable"; the replay on 2025-11-08 reproduces its
  numbers.
- For the nine other HCA types replayed only to advance the generator, the cell counts also equal the stats file.

**What it touches.** Read from the scripts, not rerun:

- `scripts/31` computes the Andrews value (obs/null 0.797, p 0.116, reported as a non-replication) from these cells.
- `scripts/14` computes the HCA × MCA value (1.003, p 0.542) with `hca_t1a.h5ad` as its human arm.
- `scripts/15` computes the within-human control (0.728, p 0.003) with `hca_t1a.h5ad` against the phase-1 Tabula
  Sapiens cells.
- Both scripts save each fetched cell's own Census `cell_type` beside the assigned label, so `andrews_t1a.h5ad` and
  `hca_t1a.h5ad`, where they still exist, show this directly. Neither is on this machine.
- No other script has the pattern. A search of `scripts/`, `analysis/` and `src/` (red-team folders apart) for
  `index.values`, or for `obs_coords` set from an index, finds these two lines only. The other Census reads select
  cells with a value filter. The second human atlas of `scripts/09`, also a Census query, shows its own markers
  (hepatocyte ALB 5.41, B cell CD79A 3.04).

## Added check b: integer check on the pre-normalization matrices on disk

Table: `l4b_integer_check.csv` (21 rows). Every stored value of every file was tested.

| Dataset | Files | Cells or barcodes | Stored values | Non-integer | Largest value |
|---|---|---:|---:|---:|---:|
| Tabula Sapiens | `data/redteam_gate1/ckpt/` (35) | 62,708 | 181,374,973 | **0** | 6,552,045 |
| Tabula Muris Senis | `data/redteam_gate1/tms/ckpt/` (35) | 59,745 | 115,188,340 | **0** | 9,523,593 |
| CellHint | `data/redteam_gate2/cellhint/*.npz` (9) | 324,447 | 383,491,905 | **0** | 39,865 |
| Sun2023 | `data/redteam_gate2/sun2023/extracted/` (8) | 65,282 | 121,476,588 | **0** | 32,681 |
| All | | | 801,531,806 | **0** | |

By assay, the share of non-integer values is 0 in every one:

- Tabula Sapiens: 10x 3' v3 (55,262 cells), 10x 5' v2 (3,018), Smart-seq2 (3,851), Smart-seq3 (577).
- Tabula Muris Senis: 10x 3' v2 (40,019), Smart-seq2 (19,726).
- CellHint: 10x 3' v2 (127,539), 10x 3' v3 (102,277), 10x 5' v2 (42,090), 10x 5' v1 (18,380), 10x 5' transcription
  profiling (18,287), 10x 3' v1 (12,861), CEL-seq2 (3,013). The files carry no assay column; it was read from Census
  obs by `soma_joinid`.
- Sun2023: one protocol; each of the eight files declares itself "integer" in its MatrixMarket header.

The largest values are Smart-seq2 read counts. All are below 2²⁴, so float32 holds them exactly. The smallest stored
value is 1 everywhere.

Two limits. These are the red-team rebuilds' files, not the original runs' inputs: for three of the four the rebuild
reproduces the deposited centroids; for Sun2023 it does not (Gate 2). And the phase-1 six-type cells are a different
selection that is not on disk.

## Added check c: the 15 pan-Census files

Table: `l4c_pan_census_records.csv`. The record is the Discover curation record of the dataset version named in
`data/replication/pan_census_manifest.csv`; the size is the `content-length` of a HEAD request to the file's URL,
and equals the size the record gives in all 15.

| Read order | Dataset (id) | Record: where the raw counts are | h5ad size, GB | Above 5 GB |
|---|---|---|---:|---|
| mouse 1 | Mouse -- all cells (`7b6bab5a`) | `raw.X` | 2.28 | no |
| mouse 2 | A scRNA-seq atlas of immune cells at the CNS borders (`58b01044`) | `raw.X` | 1.05 | no |
| mouse 3 | mouse_limb_scRNAseq (`4c4cfb38`) | `raw.X` | 3.58 | no |
| mouse 4 | A Single-Cell Atlas of Mouse White Adipose Tissue (`a2da8d7b`) | `raw.X` | 1.45 | no |
| mouse 5 | Mouse perinatal heart maturation scRNA-seq (`731e0ae7`) | `raw.X` | 0.32 | no |
| mouse 6 | Developmental single-cell atlas of the murine lung (`047d57f2`) | `raw.X` | 0.74 | no |
| mouse 7 | Time-resolved single-cell analysis of Brca1 associated mammary tumourigenesis… (`6c6b4c47`) | `raw.X` | 2.00 | no |
| mouse 8 | Mouse pancreatic islet scRNA-seq atlas… (`49e4ffcc`) | `raw.X` | 4.07 | no |
| mouse 9 | Multi-omic and spatial analysis of mouse kidneys… (`25818bf7`) | `raw.X` | 1.56 | no |
| human 1 | Construction of a human cell landscape at single-cell level (`2adb1f8a`) | `raw.X` | 1.40 | no |
| human 2 | A Unique Cellular Organization of Human Distal Airways… (`b61a921b`) | `raw.X` | 1.23 | no |
| human 3 | Full dataset of single-cell RNA-seq profiles from 9 developmental tissues… (`fd072bc3`) | `raw.X` | **9.67** | **yes** |
| human 4 | Multiomics single-cell analysis of human pancreatic islets… (`37b21763`) | `raw.X` | 0.85 | no |
| human 5 | Adult duodenum (`ee195b7d`) | **`X`** | 0.04 | no |
| human 6 | DCM/ACM heart cell atlas: All cells (`65badd7a`) | `raw.X` | **6.89** | **yes** |

- **What the record says about `X`: nothing directly.** Its field `x_approximate_distribution` is empty in all 15.
  `raw_data_location` says where the raw counts are: `raw.X` for 14, `X` for one. As I know the CELLxGENE schema
  (not read here), `raw.X` is used when `X` holds a normalized matrix.
- **What the script does** (`02_run_replication.py`): opens each file (line 74), takes the selected rows of `X` to
  memory (line 98), never reads `.raw`, and applies `normalize_total(1e4)` and `log1p` (lines 284 to 285). It has no
  test of what `X` holds.
- **Versions.** Every dataset's current version differs from the one in the manifest; the current records give the
  same `raw_data_location`. For "human cell landscape" the record counts 599,926 cells and the manifest 598,266.
- **The 5 GB limit.** Two human files are above it. Whether they were skipped is not recorded, and the limit may not
  have operated at all: `02d_download_h5ad.py` looks for a header spelled `Content-Length` (line 73), and the server
  answers today over HTTP/2 with `content-length` in lower case, which that test does not match, so the script would
  print "Size: unknown (proceeding)" and download every file. `02_run_replication.py` prints "MISSING" and carries
  on when a file is absent (line 115).
- No tracked output records which files contributed, or how many cells each gave.

## Basal ganglia: what the repository says about the matrix, and what is on Zenodo

**Every statement about the matrix's normalization in the repository's tracked files** (every tracked text file
searched for log2, CPM, "normaliz", "counts per", "per million", "raw count" and UMI; the binary archives, the label
table and the four gene tables apart):

- The file name `aligned_log2_20250630.h5ad`, wherever it appears (`README.md` lines 150 and 173,
  `DEPOSIT_DATA_MANIFEST.md` line 25, `LICENSE` line 78, four scripts).
- `analysis/bg/bg_common.py` line 18: "acc   : (nD*nG, G) per-(donor,group) summed log2-normalized expression,
  donor-major".
- `analysis/bg/layer2_covariance.py` line 6: "W0 = unscaled  : PCA basis fit on the raw log2 centroids (matches the
  shipped primary)."

That is all. No file says "CPM", "counts per million" or "log2(CPM + 1)", and none describes how the consortium
produced the values. `README.md` and `DEPOSIT_DATA_MANIFEST.md` identify the file by dataset, component, version,
size and md5 only. The label "log2(CPM + 1)" first appears in the red-team record (Gate 2), not in the repository.

**The copy of the Zenodo description** (`~/cellwarp_plans/cellwarp-bg-working-notes/ZENODO_UPLOAD.md`, lines 73 to
78) says of the matrix: "The source expression matrix is not redistributed. It is HMBA-BG (Human-Mammalian Brain -
Basal Ganglia, BICAN / HMBA consortium), component HMBA-10XMultiome-BG-Aligned, taxonomy HMBA-BG-taxonomy-CCN20250428,
version 20250630, from the AWS Open Data bucket s3://allen-brain-cell-atlas/ under CC BY-NC 4.0. The file used is
aligned_log2_20250630.h5ad, 15810211358 bytes, md5 f59d4120ddd157ba0ca002c553e28d36." It says nothing about the
normalization.

**Is the matrix on Zenodo? No.** The upload archive
(`~/cellwarp_plans/cellwarp_zenodo/cellwarp-basal-ganglia-bf562d2.zip`, md5 `ab2f678d…`, 82 entries, the tracked
files) holds no h5ad and no pseudobulk file. It holds the code, the label table `cell_labels.parquet`, the eight
statistic archives (`layer2_stats*.npz`, `l2resid_moments_*.npz`) and the results computed from the matrix. The
repository says so itself (`README.md` line 270: "The expression matrix itself is not redistributed in any form").
Whether the file on Zenodo is byte-identical to this local archive was not checked.

## How the delegated draft was verified

The code-path rows were drafted by a read-only subagent with no network access (41 rows; its commands are at the end
of `COMMANDS_brief4.log`). Nothing from it entered this file unchecked.

- **Code quotations.** A checker compared every quoted snippet with the cited lines of the cited file: 778
  quotations, 769 identical at the cited lines. The other nine were read by hand and are correct; they are citations
  the checker attributed to the wrong file or quotations that span comment lines.
- **Code.** I read the loading and normalization code of every dataset in the table myself.
- **Numbers.** Checked against their sources: every reported value named in the table, the 15 × 10 manifest fields
  of the pan-Census rows, and the marker values of the Andrews centroid table and of the four tables it is compared
  with. All agree with the draft.
- **Marks.** `l4_codepath_rows.csv` holds the 41 rows with a `verified` column: 30 verified; 11 marked not verified
  beyond their quotations. Those 11 are secondary read paths of the two primary atlases, Sun2023, PanSci, CellHint
  and macaque, which the table above does not rest on.
- **"Cannot tell" kept** for mouse lemur, the Mouse Cell Atlas and PanSci. Changed from the draft: Andrews and HCA
  are no longer "cannot tell"; check a settles them.

## Files

`l4_inputs.csv` (the table), `l4_codepath_rows.csv` (the verified draft rows), `l4a_cell_selection.csv`,
`l4b_integer_check.csv`, `l4c_pan_census_records.csv`, `l4_check_draft_citations.py` (the quotation checker).
Raw responses and working JSON are under `data/revision/l4/`.
