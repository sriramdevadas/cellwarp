# LOOKUPS_brief3.md: L1 to L3

Reports, not analyses: no rule, no manuscript claim. Every figure below comes from a command in
`COMMANDS_brief3.log` (the lookups were run as inline commands, recorded there in full) or from a file
named beside it. Network use was limited to CZ CELLxGENE Census 2025-11-08 reads.

**One finding is outside what the brief expected and is flagged first because it bears on the
corrections table: the basal-ganglia matrix is not log2(CPM + 1) of counts, and the Gate 3 "log1p
CP10K" copy is therefore not log1p CP10K of counts. See L3(b).**

---

## L1. The two primary atlases, as used

Sources: the tracked `analysis/census_replication/census_datasets_full.csv`; the Census `datasets`
table and obs; `src/cellwarp/data_loader.py` and `scripts/08_scaled_procrustes.py`; the Gate 1 cell
files. The tracked CSV is identical to the Census `datasets` table read today (1,845 rows, all 11
columns), so "tracked CSV" and "Census" agree for every field below.

| | Human arm | Mouse arm |
|---|---|---|
| Collection name | Tabula Sapiens | Tabula Muris Senis |
| Collection id | `e5f58829-1a66-40b5-a624-9046778e74f5` | `0b9d8a04-bb9d-44da-aa27-705bb65b54eb` |
| Collection DOI | 10.1126/science.abl4896 (label "The Tabula Sapiens Consortium* et al. (2022) Science") | 10.1038/s41586-020-2496-1 (label "The Tabula Muris Consortium et al. (2020) Nature") |
| Datasets in the collection (Census) | 35 | 42 |
| Datasets that supply the cells used | 1 | 2 |
| dataset_id | `53d208b0-2cfd-4366-9866-c3c6114081bc` | `48b37086-25f7-4ecd-be66-f5bb378e3aea` (10x) and `98e5ea9f-16d6-47ec-a529-686e76515e39` (Smart-seq2) |
| Dataset title | "Tabula Sapiens - All Cells" | "All - A single-cell transcriptomic atlas characterizes ageing tissues in the mouse - 10x" and "… - Smart-seq2" |
| dataset_version_id | `5a495302-b7cd-4bf9-853e-95627b00bb03` | `e2ffd4e4-9e8e-43c7-acb5-79486754ffd0` (10x); `6fe2c25b-bf92-454a-98b6-c5f8b0690507` (Smart-seq2) |
| Total cells in the dataset(s) | **1,136,218** | 245,389 (10x) + 110,824 (Smart-seq2) = 356,213 |
| Distinct `donor_id`, whole dataset | **24** | 23 (10x); 21 (Smart-seq2) |
| Cells used | **62,708** | 59,745 (40,019 from 10x; 19,726 from Smart-seq2) |
| Distinct `donor_id` among cells used | 24 | 43 (23 + 20; see the note on animals below) |
| Assays, whole dataset | 10x 3' v3 1,025,717; 10x 5' v2 67,331; Smart-seq2 41,501; Smart-seq3 1,669 | 10x 3' v2 245,389; Smart-seq2 110,824 |
| Assays among cells used | 10x 3' v3 55,262; Smart-seq2 3,851; 10x 5' v2 3,018; Smart-seq3 577 | 10x 3' v2 40,019; Smart-seq2 19,726 |

Citation strings (Census `citation`, identical in the tracked CSV):

- Human: "Publication: https://doi.org/10.1126/science.abl4896 Dataset Version:
  https://datasets.cellxgene.cziscience.com/5a495302-b7cd-4bf9-853e-95627b00bb03.h5ad curated and
  distributed by CZ CELLxGENE Discover in Collection:
  https://cellxgene.cziscience.com/collections/e5f58829-1a66-40b5-a624-9046778e74f5"
- Mouse, 10x: "Publication: https://doi.org/10.1038/s41586-020-2496-1 Dataset Version:
  https://datasets.cellxgene.cziscience.com/e2ffd4e4-9e8e-43c7-acb5-79486754ffd0.h5ad curated and
  distributed by CZ CELLxGENE Discover in Collection:
  https://cellxgene.cziscience.com/collections/0b9d8a04-bb9d-44da-aa27-705bb65b54eb"
- Mouse, Smart-seq2: the same with dataset version `6fe2c25b-bf92-454a-98b6-c5f8b0690507`.

**Code path that selects the cells used** (`scripts/08_scaled_procrustes.py`, `_download_from_census`,
with `src/cellwarp/data_loader.py`):

1. `cellxgene_census.open_soma(census_version="2025-11-08")`.
2. `get_dataset_ids_for_collection(census, "Tabula Sapiens")` and `(…, "Tabula Muris Senis")`: every
   dataset whose `collection_name` equals the name (35 and 42 dataset ids).
3. `build_obs_value_filter(cell_types, dataset_ids)`:
   `cell_type in [35 types] and is_primary_data == True and disease == 'normal' and dataset_id in [...]`.
   The 35 types are those with `min_count >= 500` in `output/phase2/cell_type_inventory_passing.csv`.
   The filter matches 804,639 human and 187,553 mouse obs rows (Gate 1 prep JSONs).
4. `subsample_per_cell_type(max_cells=2000, random_seed=42)`: at most 2,000 cells per type,
   `numpy.random.default_rng(42)`, types in sorted order.
5. `filter_to_shared_orthologs` (16,959 one-to-one orthologs), `normalize_total(1e4)`, `log1p`.

Although the filter lists every dataset of each collection, `is_primary_data == True` leaves cells of
one human dataset and two mouse datasets only (table above; read from the obs of the cells used).

**Note on mouse donors.** The two mouse datasets label the same animals differently: 10x ids are
`age-sex-number` (`24-M-58`), Smart-seq2 ids are `age_number_sex` (`24_58_M`). Parsed that way, 11
animals appear under two ids (18mo-M-53, 21mo-F-54, 21mo-F-55, 24mo-M-58 to 61, 3mo-F-56, 3mo-F-57,
3mo-M-8, 3mo-M-9), and four ids are pools (`3-M-5/6`, `3-M-7/8`, `3-M-8/9`, `3_10_M/3_11_M`). So the 43
`donor_id` strings among the cells used are 32 animals or pools. A donor-level split of the mouse arm
by `donor_id` would put the same animal on both sides.

**Where "v1.0; 483,152 cells" comes from.** Search of every tracked file at every ref (branches `main`,
`redteam-gate1/2/3`, `plosone-revision`, `origin/main`, `origin/plosone`; tags
`pcompbiol-submission-2026-06` = `4fca942`, `zenodo-v2-2026-08` = `5e77414`, `zenodo-v3-2026-08` =
`98e67a7`; eight distinct commits) for `483,152`, for `483152` as a whole number, and for `v1.0` within
two lines of "Tabula":

| File and line | Refs | Text |
|---|---|---|
| `docs/submission/plosone/manuscript_combined.txt:142` | all except `4fca942` | "Primary human data were from Tabula Sapiens[17] (v1.0; 483,152 cells, 24 donors, 10x Chromium and Smart-seq2) …" |
| `docs/submission/manuscript_combined.txt:224` | `4fca942` only | "… obtained from the Tabula Sapiens[25] consortium (v1.0; TSP1), a multi-organ human cell atlas profiling 483,152 cells across 24 donors using a combination of 10x Chromium and Smart-seq2 protocols." |
| `CROSSWALK.md:587` (line 416 at `4fca942`) | all eight | "\| Tabula Sapiens cells \| 483,152 \| (Tabula Sapiens v1.0 paper) \| n/a \| n/a \|  \| anchor \|" |
| `CROSSWALK.md:588` (line 417 at `4fca942`) | all eight | "\| Tabula Sapiens donors \| 24 \| (Tabula Sapiens v1.0 paper) \| n/a \| n/a \|  \| anchor \|" |
| `CROSSWALK.md:178` | `4fca942` only | "- anchor -- anchored to source publication (e.g., Tabula Sapiens v1.0 paper);" |
| `analysis/census_replication/census_datasets_full.csv`, 19 lines | all eight | not about Tabula Sapiens: rows of the collection "Human Brain Cell Atlas v1.0" that sit within two lines of a Tabula row |

No other hit. `483152` occurs elsewhere only inside longer decimal numbers in data files.

What the search and the history show:

- The string first appears in the squashed first commit `7ff03f8` (2026-06-17), in the PLOS
  Computational Biology manuscript and in `CROSSWALK.md`. `git log -S` shows it carried into the PLOS
  ONE manuscript at `6cd4435` (2026-07-16); the parent manuscript was retired at `96db700` (2026-08-03).
- No tracked script or output computes 483,152. `CROSSWALK.md` classes both the cell count and the
  donor count as "anchor -- anchored to a source publication, not produced by this pipeline", with
  source "(Tabula Sapiens v1.0 paper)".
- The only tracked place that holds the size of the dataset actually read is the Census dump
  `census_datasets_full.csv`: 1,136,218 cells. Nothing in the Census `datasets` table calls this
  dataset "v1.0"; its identifier there is the `dataset_version_id` above.
- So, against the sentence in Methods: the dataset read has 1,136,218 cells, not 483,152; it has 24
  donors, which is the figure the sentence gives; the cells used are 62,708; and the assays among the
  cells used are four, including 10x 5' v2 and Smart-seq3 (577 cells), not only "10x Chromium and
  Smart-seq2".
- Lead, not verified here (no download was allowed): from memory the 2022 Science paper reports about
  483,152 cells from 15 donors. If that is right, the sentence joins the paper's cell count to the
  Census dataset's donor count.

---

## L2. Tests against the inventory rule

The S13 membership rule, quoted from the footnote of the submitted `table_S13_test_inventory.xlsx`:

> Bonferroni correction applied over the k = 55 principal inferential tests (k = 55 = 64 − 9).
> Membership rule: a test joins the family when it yields a single p-value for a single hypothesis.
> The 9 excluded IDs do not.

and, on the exceptions the table already makes: "Four rows are exceptions to the membership rule in the
other direction, retained in the family by judgement and named here rather than left to inference"
(T11, T44, T47, T48).

Lists only. Nothing below classifies a test as in or out, and S13 was not edited.

### `l2_postsubmission_tests.csv`

85 rows. Rows 1 to 37 are every test of Gate 1, the follow-up, Gate 2 and Gate 3. Rows 38 to 85 are
this brief's own tests (RV1, the 40 RV2 runs, six RV3 statistics, RV4), added because PLAN.md says
every test in the RV2 sweep enters the inventory.

Columns: `id`, `gate`, `plan_file`, `plan_line`, `question`, `datasets`, `statistic`, `value`,
`value_source`, `yields_one_p_for_one_hypothesis`, `raw_p`, `p_source`, `n_p_values_in_test`,
`all_p_values`, `verdict_quoted`, `script`, `json`, `corrections_rows`, `notes`.

The 37 rows were drafted by a delegated read-only pass over the plans, results files, notes and JSONs,
and checked here before use: each `plan_line` is the line that defines the test; every script and JSON
path exists; every JSON path cited as a source resolves; and `corrections_rows` equals the "test(s)"
column of `MANUSCRIPT_CORRECTIONS.md` for all 29 rows (`IMPLEMENTATION_NOTES.md` has the detail).

- **Unit.** One row per test as the plans name it. C1 is split into C1a and C1b and R5 into R5a, R5b
  and R5c, as the record splits them. Three rows are not G, C or R tests but carry a verdict or
  p-values in the record: A4 (the HMBA faithfulness gate), A7 (the criterion 2 scoring rule) and A4 as
  re-run in Gate 3.
- **Count.** Gate 1: 1a to 1f (6). Follow-up: V1 to V8 (8). Gate 2: G1 to G6, A4, A7, C1a, C1b, C2, C3
  (12). Gate 3: R1, R1-T, R2, R3, R4, R5a, R5b, R5c, R6, R7 and the A4 re-run (11).
- **None of the 37 yields exactly one p-value for one hypothesis.** 25 report no p-value at all: they
  are read by intervals, medians, thresholds or counts. 12 report p-values: 1b (1, the deposit's own p
  quoted in a footnote; 1b computes none), 1f (3), V1 (2), V5 (4, three of them 1f's values), G1 (2,
  for the calibration targets, not the rule), G3 (10), G4 (52), A4 (3), R3 (748, the deposit's tests
  recomputed), R5b (6), R5c (40), A4 re-run (5). Each is listed or described in `all_p_values`.
- **Tests whose parts each carry one p-value for one hypothesis** still say "no", with the parts in
  `all_p_values` and `notes`: V1 (two gene sets, p = 0.004 and 0.19), 1f and V5 (Kendall W; top-set
  overlap), R5b (class ordering, exact permutation p = 0.10; two per-tissue contrasts), G3 (one per
  fit), G4 (one per pair), R5c (regression coefficients). Whether to split them by hypothesis is left
  to the adviser.
- R1 was never run and has no script or JSON. R1-T ran; its verdict is "not run" for R1, by its rule.
- **Corrections rows.** No numbered row of `MANUSCRIPT_CORRECTIONS.md` cites 1a, V1, G6, A7, C2, R1,
  R1-T, R4, R5a, R5b, R5c, R6 or R7. R3 is cited by 13 rows (12 and 16 to 27); see L3(b) for what the
  basal-ganglia transform finding means for those rows.
- **Brief 3 rows.** 46 of the 48 yield one p-value for one hypothesis: the 40 RV2 runs (39 distinct
  partitions, since K = 1 is the same under both linkages; 20 are the deposited runs, reproduced
  exactly) and six RV3 statistics (one is the reproduction of T59, one the primary recomputation that
  replaces its value, four are labelled sensitivity or context). RV1 has no p-value. RV4 is a gate
  whose nine p-values equal the deposited ones.

### `l2_s13_family_headroom.csv`

One row for each of the 55 in-family rows of S13 (the 64 rows less the nine with an em-dash in the
corrected column: T03, T04, T09, T10, T18, T62 to T65). Columns: id, description, raw p as printed, the
kind of raw p, the number used, the corrected p as printed and recomputed (min(1, 55 × raw p)),
`floor(0.05 / raw p)` as the brief defines it, and beside it the largest k for which k × p is strictly
below 0.05 (the two differ by one when 0.05 / p is a whole number). Arithmetic is exact on the printed
value.

- Raw p kinds: 46 exact, 5 printed as upper bounds (`< 1e-6`, `< 1e-13`, `< 0.001`), 1 range (T44), 1
  lower bound (T47), 1 "best of 27" (T48), 1 with no p (T11).
- 26 rows have raw p < 0.05. 15 of them are below 0.05 after correction at k = 55: T01, T02, T05, T06,
  T13, T19, T20, T21, T22, T30, T34, T35, T38, T66, T69.
- **Smallest headroom among those 15: 500.** Nine of them (T02, T13, T19 to T22, T30, T66, T69) are
  printed as 0.0001, the 10,000-permutation floor. With p = 0.0001 exactly, `floor(0.05/p)` is 500 and
  500 × p equals 0.05, so the last family size strictly below 0.05 is 499; with the exact floor value
  1/10001 it is 500. T01 and T05 (`< 1e-6`) hold to at least 50,000; T38, T35, T34, T06 far beyond.
- The 11 rows with raw p < 0.05 that are already at or above 0.05 at k = 55: T07 and T08 (`< 0.001`,
  printed corrected `< 0.055`, floor 50), T17 (0.0035, floor 14), T12 (0.0043, 11), T16 (0.0088, 5),
  T40 (0.01, 5; 4 strictly), T14 (0.013, 3), T33 (0.019, 2), T39 (0.031, 1), T58 (0.044, 1), T44
  (smallest of its range 0.045, 1).
- The other 28 rows have raw p ≥ 0.05 (floor 0).

### `l2_reported_not_inventoried.csv`

Method: every p-value printed in `manuscript_combined.txt`, `S1_Text.txt` and `S2_Text.txt` at
`4b2d14b` was extracted (pattern: "p", an operator, a number, including the 10⁻ⁿ and a × 10⁻ⁿ forms)
and compared with the 64 S13 rows by statistic and value. 107 printed p-values were found: 77 in the
manuscript, 27 in S1 Text, 3 in S2 Text.

- 60 match an S13 row (30 distinct rows).
- 6 are not test results: four entries of the significance key in the S2 Fig caption, the definition
  of the permutation floor in Methods, and "k/p = 0.152", a ratio of dimensions.
- **41 match no S13 row.** They are the first 41 rows of the CSV, grouped under 23 test keys, with file,
  source line, PDF line numbers for the manuscript (from brief 1's `line_crosswalk.csv`), the p as
  printed, the statistic and value as printed, how many tests the mention covers, where else the test
  is reported, and the nearest S13 row with the reason it is not a match. Five further rows give the
  S10 Table entries the brief names (a table, not one of the three texts).

The 23 keys, starting with the marker-similarity null:

| Key | What is reported without an S13 row | Mentions |
|---|---|---|
| MARKERNULL-WARD-K1-14 | Ward partitions below K = 15: "p < 0.05 at every K from 1 through 14", with obs/null printed for K = 5, 8, 10 | manuscript 307, 334; S1 13; S10 Table rows K = 1, 5, 8, 10 |
| MARKERNULL-CORR-K15 | Correlation linkage at K = 15, obs/null 0.902, p = 5.6 × 10⁻⁴ | manuscript 334; S10 Table |
| L2-PRIMARY-PRE-K1 | Layer 2 pre-rotation k = 1, p = 0.22 | manuscript 66 |
| L2-PRIMARY-PRE-K5 | Layer 2 pre-rotation k = 5, S 0.483 against 0.375, p < 10⁻⁴ | manuscript 66, 158 |
| L2-PRIMARY-POST-K1 | Layer 2 post-rotation k = 1, p = 0.77 | manuscript 63, 158 |
| L2-RIBOEXCL-K1 | Layer 2 k = 1 after ribosomal exclusion, p = 0.065 and 0.089 | manuscript 63 |
| L2-RIBOEXCL-K5 | Layer 2 after ribosomal exclusion, pre 0.446 and post 0.234, p < 10⁻⁴ | manuscript 160; S1 23 |
| L2-BG, L2-BG-LENGTH, L2-BG-LOWN | Every basal-ganglia Layer 2 p-value ("all p < 10⁻⁴"): S13 has no basal-ganglia row | manuscript 22, 66, 68, 70, 164, 166, 168 |
| L1-NESTING | Layer 1 on 30 and 26 types (0.521, 0.544) | manuscript 54; S1 15 |
| L1-EXCLUSION | Layer 1 after gene exclusions (0.501, 0.479) | manuscript 150; S1 23 |
| L1-PSEUDOBULK | Layer 1 with pseudobulk centroids (0.487, 0.620; lineage-stratified 0.650, 0.799) | manuscript 150; S1 33 |
| L1-GENESTD | Layer 1 under per-gene standardization (0.606, 0.487) | manuscript 331 |
| HCA-TS-CONTROL | HCA × Tabula Sapiens within-human control, 0.728, p = 0.003 | manuscript 84, 298; S1 46 |
| SUN-TISSUE-MATCHED | Sun 2023 tissue-matched variant, 0.490 | S1 39 |
| DIP | Hartigan dip test, p = 2.8 × 10⁻⁵ | manuscript 108; S1 94 |
| TF-MATCHED-NULL, TF-FILTERED-JOINT | Transcription-factor conservation against matched nulls (p < 10⁻⁶; filtered joint test p = 2.8 × 10⁻⁴) | manuscript 108, 190; S1 96, 100 |
| PROTOCOL-RANKCHANGE | Rank change against Smart-seq2 fraction, ρ = 0.137, p = 0.433 | manuscript 298 |
| CELLHINT-LEVEL1, CELLHINT-LEVEL2 | Harmonization levels 1 and 2 (p = 0.899, 0.897); the S13 footnote sends these to S4 Table | manuscript 319 |
| S2-CPC1-LENGTH | PanSci CPC1 loading against gene length, "per-type p < 0.05 in every type" | S2 13 |

Two places print an S13 value in a different form: the S1 Fig caption (manuscript line 295) gives T06
as p = 1.4 × 10⁻¹⁴ where S13 prints `< 1e-13`; and manuscript line 100 gives corrected values "(0.484
and 0.193)", which are T16 and T17 (S13: 0.484 and 0.1925). The second is not preceded by "p" and so
is outside the 107.

---

## L3. What exists for the next two briefs

### (a) Primary cells

Files: `data/redteam_gate1/ts_primary_cells.h5ad` (human) and `data/redteam_gate1/tms/tms_primary_cells.h5ad`
(mouse). Per-type and per-donor tables: `l3a_primary_cells_per_type.csv` (70 rows) and
`l3a_primary_cells_by_type_donor.csv` (1,488 rows: species, type, donor_id, animal or donor, assay,
cells).

| | Human | Mouse |
|---|---:|---:|
| Cells | 62,708 | 59,745 |
| Types | 35 | 35 |
| Cells per type, min to max | 571 to 2,000 | 516 to 2,000 |
| Types at the 2,000 cap | 26 | 22 |
| Distinct `donor_id` | 24 | 43 (32 animals or pools, see L1) |
| Donors per type, min / median / max | 2 / 13 / 23 | 15 / 27 / 37 |
| Types with at least 2 donors of at least 50 cells | **35** | **35** |
| Types with at least 3 donors of at least 50 cells | **31** | **34** |
| Types with exactly 2 such donors | epithelial cell; luminal epithelial cell of mammary gland; pancreatic acinar cell; pancreatic ductal cell | myeloid dendritic cell |
| Types by number of assays | 1 assay: 3; 2: 13; 3: 16; 4: 3 | 1 assay: 1; 2: 34 |

- In both species at once: 35 types have at least 2 donors of at least 50 cells; **30** have at least 3.
- The mouse counts are the same whether a donor is a `donor_id` string or a parsed animal.
- Assays per type are in the per-type CSV (column `assays`).

**Per-cell columns in obs** (identical in both files, 11): `soma_joinid`, `cell_type`, `tissue`,
`tissue_general`, `assay`, `sex`, `dataset_id`, `donor_id`, `cell_type_ontology_term_id`,
`is_primary_data`, `disease`. The obs index is the `soma_joinid` as a string. `var` has no columns (the
index is the human Ensembl id, also in the mouse file). No layers. No count or depth column.

**How X was confirmed to be log1p CP10K.** For every cell of both files the sum of `expm1(X)` over the
16,959 genes is 10,000 (human 9,999.995 to 10,000.005; mouse 9,999.996 to 10,000.004; float32
rounding). `uns['log1p']` is `{'base': None}`, which scanpy writes for the natural log. No stored value
is zero. This agrees with the rebuild scripts (`normalize_total(1e4)`, then `log1p`) and with their
centroid gates (2.4e-07 against the deposited centroids).

**Census `raw_sum` and `nnz` by `soma_joinid`: yes.** A read of 1,000 cells (random, seed 42) by
`obs.read(coords=(soma_joinids,), column_names=["soma_joinid","raw_sum","nnz","n_measured_vars"])`
returned all 1,000 rows in 6.2 s (human) and 7.1 s (mouse), plus about 1 s to open the Census.

| On those 1,000 cells | Human | Mouse |
|---|---:|---:|
| `raw_sum`, median | 10,960.5 | 7,958.5 |
| `nnz`, median | 3,006.5 | 1,737.5 |
| `n_measured_vars` | 60,606 | 17,943 or 21,025 |
| Stored non-zeros of X per cell (16,959 genes) over Census `nnz`, median | 0.85 | 0.90 |
| Spearman, X non-zeros against Census `nnz` | 0.995 | 0.9997 |
| 10,000 / (smallest non-zero `expm1(X)`), over `raw_sum`, median, cells not Smart-seq2 | 0.78 | 0.76 |
| Spearman of that quantity against `raw_sum`, cells not Smart-seq2 | 0.993 | 0.977 |

So genes detected within the 16,959-gene space can be counted from X directly, and Census supplies the
all-gene `raw_sum` and `nnz`. `raw_sum` is over every measured gene, not the ortholog space, and it
mixes UMI and read-count assays: its maximum on the sample is 7.1 million (human) and 12.8 million
(mouse).

### (b) Basal ganglia, the copy under `data/redteam_gate3/r3/mirror_log1p/`

File: `…/mirror_log1p/analysis/hmba_data/aligned_log2_20250630.h5ad` (21.1 GB; 1,896,133 nuclei ×
16,630 genes; CSR float32, lzf). Labels: `cell_labels.parquet` in the basal-ganglia repository
(`species`, `group`, `donor_label`; row order equal to the h5ad). Per-type and per-donor tables:
`l3b_basal_ganglia_nuclei_per_type.csv` (174 rows) and `l3b_basal_ganglia_nuclei_by_type_donor.csv`
(1,159 rows).

| | Human | Macaque | Marmoset |
|---|---:|---:|---:|
| Nuclei | 1,034,819 | 548,281 | 313,033 |
| Donors | 10 | 8 (6 *M. mulatta*, 382,079 nuclei; 2 *M. nemestrina*, 166,202) | 4 |
| Types (`group`) present, of 61 | 60 | 58 | 56 |
| Nuclei per type, min / median / max | 42 / 2,724 / 145,491 | 110 / 2,546 / 83,269 | 49 / 1,446 / 65,164 |
| Types with at least 2 donors of at least 50 nuclei | 52 | 53 | 51 |
| Types with at least 3 such donors | 47 | 50 | 27 |

| Pair, types with at least 100 nuclei in both (the deposit's rule) | Types | Both species have ≥ 2 donors of ≥ 50 | Both have ≥ 3 |
|---|---:|---:|---:|
| Human × Macaque | 55 | 47 | 44 |
| Human × Marmoset | 52 | 46 | 27 |
| Macaque × Marmoset | 52 | 47 | 27 |

(50 types have at least 100 nuclei in all three species. The 55 / 52 / 52 agree with the deposit's logs.)

**The transform, identified by content.** On 2,000 nuclei (the first 1,000 and 1,000 at random):

- Mirror file: the sum of `expm1(X)` over a nucleus is 10,000 (9,999.997 to 10,000.003).
- Deposit file (`~/cellwarp_plans/cellwarp-basal-ganglia/analysis/hmba_data/`, same name, 15.8 GB,
  gzip): the sum of `2^X − 1` is 1,000,000 (999,999.75 to 1,000,000.28).
- Value by value the mirror equals `log1p((2^X_deposit − 1) / 100)` to 1.2e-07, and the two files
  have the same sparsity structure (`indptr` equal).

So the mirror is what Gate 3 built: the deposit's values, taken as CPM, rescaled to CP10K and
log1p-transformed. The file name still says log2.

**But the deposit's values are not CPM of counts, so the mirror is not log1p CP10K of counts.** Gate 2
(`gate2/FEASIBILITY.md`, lines 109 to 112) recorded both facts that matter: rows of `2^x − 1` sum to
10⁶, and "the values are not multiples of integer counts … So raw counts are not in this file." The
second observation has an exact explanation. Within a nucleus the stored values take few distinct
levels (median 54 levels over a median 3,511 stored values), and the levels follow

    2^x − 1  =  S · log(1 + a·k),   k = 1, 2, 3, …

with `a` and `S` constant within the nucleus. Example, the first nucleus of the file (human, VLMC):
its five lowest levels of `2^x − 1` stand in the ratio 1 : 1.157 : 1.249 : 1.314 : 1.365, where counts
of 1 to 5 under a linear reading would give 1 : 2 : 3 : 4 : 5; they are log(1 + 78.74·k)/log(1 + 78.74)
for k = 1 to 5, the recovered counts sum to 12,700, and the metadata `umi_count` is 15,259.

Tested on 300 nuclei from each of the 22 donors (6,600 nuclei;
`l3b_basal_ganglia_transform_check.csv`):

- With `a` solved from the two lowest levels alone, **every stored value of every one of the 6,600
  nuclei inverts to an integer k** (largest relative deviation from an integer 2.5e-05). No nucleus
  fits the linear reading (values as integer multiples of the row minimum): 0 of 6,600.
- `a × Σk` is 1,000,000 in every nucleus (999,960 to 1,000,038). So `a` is the CPM of one count over
  the 16,630 aligned genes, and k is the count.
- For human and macaque, Σk tracks the `umi_count` of the upstream metadata with Spearman 0.9997; the
  median ratio is 0.86 (human) and 0.92 (macaque), the share of UMIs that fall in the aligned genes.

In words: the deposit's X is log2(1 + v), where v is **log(1 + CPM) renormalised to sum to 10⁶**. A
log transform was applied twice, with a renormalisation between. I can say what the values are; I
cannot say from the file whether the consortium distributed it this way or where the second step
happened.

Consequences, stated as facts about the files:

- The "log1p CP10K" mirror holds log1p of a renormalised log quantity. In it one count has a median
  value of 1.28 and the largest value in a nucleus has a median of 1.85 (range of the whole sample 0.57
  to 2.93). In true log1p CP10K of the recovered counts, one count is 0.67 at the median and the
  per-nucleus maximum is 4.92 (up to 6.3). The mirror is a monotone but strongly compressed version
  (within-nucleus Pearson r against the true values: median 0.98).
- Every basal-ganglia number in the record was computed either on the deposit's values ("log2(CPM +
  1)") or on the mirror ("log1p CP10K"). Neither label describes the values. In
  `MANUSCRIPT_CORRECTIONS.md` the affected wording is the header note on R3 (lines 32 to 33) and rows
  12 and 16 to 27, which read claims "in log1p CP10K" against "the deposit's log2(CPM + 1)". The three
  submitted texts do not name the basal-ganglia transform at all (no "log2" or "CPM" in them).
- Whether any basal-ganglia result changes under true log1p CP10K is not known. Nothing was rerun.

**Raw counts, total counts, genes detected: where they are.**

| | Raw counts | Per-nucleus total count | Per-nucleus genes detected |
|---|---|---|---|
| Mirror h5ad | no (X only; no layers, no `raw`) | no column | not a column, but equal to the stored non-zeros per row: `diff(indptr)`, read in 0.03 s (min 853, median 3,338, max 9,541) |
| Deposit h5ad (basal-ganglia repo, git-ignored) | no | no column | same `indptr` |
| obs of both h5ad files | — | — | columns are `cell_label`, `cell_barcode`, `barcoded_cell_sample_label`, `donor_label`, `library_label`, `alignment_job_id` only |
| Zenodo deposit (the 82 tracked files) | no | no | no; it has `cell_labels.parquet` and `cellmeta_head.csv` (a header and a few rows) |
| `~/cellwarp_plans/cellwarp-basal-ganglia/analysis/hmba_meta/aligned_cell_metadata_20250630.csv` (425 MB, git-ignored, "re-fetchable from the same release as the h5ad") | no | **`umi_count`**, for human and macaque only: it is empty for all 313,033 marmoset nuclei (so is `doublet_score`) | no |
| `data/redteam_gate3/hmba_pass.npz` | no | no | medians per species and type only |

What it would take:

- **Genes detected:** nothing; it is `diff(indptr)`.
- **Total count over the aligned genes, all three species, and the integer counts themselves:**
  recoverable exactly from either h5ad by the inversion above (per nucleus: the two lowest levels give
  `a`; then k for every value; Σk is the total). One streaming pass over 6.66 × 10⁹ stored values. The
  Gate 3 conversion pass took 219 s and its per-type accumulation pass 718 s on this machine, so this
  is a matter of minutes to tens of minutes, with no download. It was not done here.
- **All-gene UMI total:** `umi_count` in the metadata CSV for human and macaque; for marmoset it would
  have to come from the consortium.

### (c) Gene-space centroid sets on disk (16,959 genes)

All five have the same 16,959 gene columns in the same order (human Ensembl ids). Cells per type behind
each: `l3c_centroid_sets_cells_per_type.csv`.

| Set | File | Types | Cells behind the centroids | Cells on disk |
|---|---|---:|---|---|
| Tabula Sapiens | `output/phase2/scaled_35types/centroids_human_35.csv` | 35 | 62,708 (571 to 2,000 per type) | yes, Gate 1 file; reproduces the centroids to 2.4e-07 |
| Tabula Muris Senis | `output/phase2/scaled_35types/centroids_mouse_35.csv` | 35 | 59,745 (516 to 2,000) | yes, Gate 1 file; 2.4e-07 |
| Sun2023 | `data/centroids/sun2023_15type_centroids.csv` | 15 | 57,443 after QC (513 to 16,125; `sun2023_expanded.json`) | a Gate 2 rebuild exists (`data/redteam_gate2/sun2023/sun2023_cells.h5ad`, 57,462 cells) **but does not reproduce the deposited centroids** (gate failed, max \|Δ\| 0.49; only hepatocyte matches) |
| PanSci | `data/centroids/pansci_16type_centroids.csv` | 16 | 873,605 (1,316 to 292,135; `pansci_replication.json`) | no |
| CellHint | `output/validation/cellhint_replication/centroids_cellhint.csv` | 22 (15 in the primary 35) | 297,474 over the 22 types (2,885 to 28,666); 297,514 with the 40 erythrocytes that got no centroid | yes, Gate 2 rebuild; reproduces the centroids to 4.4e-16 |

Type overlaps:

- Sun2023 ∩ PanSci: **14** (B cell; CD4-positive, alpha-beta T cell; CD8-positive, alpha-beta T cell; T
  cell; endothelial cell; epithelial cell; fibroblast; granulocyte; hepatocyte; macrophage; monocyte;
  myeloid dendritic cell; plasma cell; smooth muscle cell). Sun2023 only: natural killer cell. PanSci
  only: large intestine goblet cell, myeloid leukocyte.
- Sun2023 ∩ primary 35: **15** (all of Sun2023). PanSci ∩ primary 35: **16** (all of PanSci).
- For reference: CellHint ∩ primary 35: 15; Sun2023 ∩ CellHint: 14; PanSci ∩ CellHint: 13; all three
  replication sets: 13.

Per-type vectors in the four JSONs:

| JSON | Cross-species distance per type and measure | Same-species, arm against arm |
|---|---|---|
| 1b, `gate1/gate1_genespace_concordance_results.json` | **None stored.** Only summaries: per measure (pearson_dist, spearman_dist, euclidean, pearson_dist_genestd, pearson_dist_specificity) the agreement with the Procrustes residual over 35 types, and per replication pair the cross-atlas ρ with intervals. The per-type values can be recomputed from the centroid CSVs with the script's `divergences()` | none |
| V2, `gate1/followup/v2_arm_perturbation.json` | none | **Yes:** `pairs.<pair>.per_type_genestd_r.values`, the gene-standardized Pearson r between the original and the replacement arm's centroid, per type: Sun2023 15 types, PanSci 16, CellHint 15. Also per pair one original-against-replacement Procrustes obs/null, and 10 sham-split concordances (no per-type vectors) |
| V3, `gate1/followup/v3_divergence_vs_distinctiveness.json` | **None stored.** It holds nine per-type covariates for the 35 types (`cells_h`, `cells_m`, `cells_min`, `specnorm_h`, `specnorm_m`, `nn_h`, `nn_m`, `detect_h`, `detect_m`) and correlation matrices; the divergences it correlates are recomputed in the script and not saved | none |
| V7, `gate1/followup/v7_within_atlas_precision.json` | **Yes, for split halves only:** for each of 20 donor partitions and 20 tissue-stratified splits of the human arm, and for each half (A, B), three per-type vectors over 35 types: `procrustes_residual`, `pearson_dist`, `pearson_dist_genestd` (mouse arm = deposited centroids). No full-data vector for the two alignment-free measures | none |

Elsewhere: the full-data Procrustes residual per type is `output/phase2/scaled_35types/residuals_ranked.csv`;
matched-n primary residuals per type are in `v8_matched_n_reruns.json` (three pairs) and
`harmonized_residuals_primary_level0.csv`; `rv3_precision_vs_shift.json` adds the ranks.

### (d) Pan-Census

`analysis/census_replication/02_run_replication.py`:

- **Reads** `analysis/census_replication/h5ad_cache/<dataset_id>.h5ad` for 9 mouse and 6 human datasets
  (downloaded by `02d_download_h5ad.py` from datasets.cellxgene.cziscience.com), plus
  `output/phase2/scaled_35types/residuals_ranked.csv` and `data/phase1/orthologs_human_mouse.csv`.
- Per file: opens it backed, keeps cells of 23 target types with `is_primary_data == True` and
  `disease == "normal"`, loads **all** matching cells of that file into memory, then takes up to 2,000
  cells per type, the quota filling in file order (`default_rng(42)`). Files are merged on the genes
  they share, cut to one-to-one orthologs, normalised (`normalize_total(1e4)`, `log1p`), and centroids
  are computed.
- **Writes** `cell_type_matching.csv`, `replication_residuals.csv`, `ranking_comparison.csv`,
  `null_distribution.npy`, `replication_results.json`, `dataset_selection.md`,
  `census_replication_summary.md`. Result: 22 types, 41,857 human and 41,226 mouse cells.
- **Gene-space centroids for the 22 types were not saved anywhere.** The script holds them in memory
  (`hc`, `mc`) and writes none. No centroid file and no cell cache for pan-Census is on this machine,
  tracked or not.
- Its gene space is **12,816 genes**, not 16,959 (`n_shared_genes` in `replication_results.json`):
  the genes common to every file, then the orthologs. A rebuild as the script runs gives 12,816-gene
  centroids.
- **Download size and peak memory of a rebuild: not recorded** in `README.md`, `reproduce/README.md`,
  `DATA_SOURCES.md` or the manifest. `data/replication/pan_census_manifest.csv` gives cells per dataset
  (mouse 49,769 to 301,796, total 1,558,405; human 5,200 to 908,046, total 2,578,026), not bytes.
- Two things in the code that a rebuild has to respect: `02d` skips any file larger than 5 GB, and
  `02_run` prints "MISSING" and carries on if a listed file is absent. Which of the 15 files were
  actually in the cache when the deposited result was made is not recorded on this machine. And the
  script normalises whatever each file holds in `X`; the Census API serves raw counts, so a rebuild
  through the API equals the script only for files whose `X` is raw.
- **Do I expect a centroid rebuild to fit in 24 GiB? Yes, with one reservation.** The merged data are
  small (83,083 cells). Peak memory is set by the single largest file's matching cells, which the
  script loads whole. With the 5 GB cap on file size that should be a few GiB to perhaps 10 GiB, but it
  was not measured and the two largest human datasets have about 900,000 cells each. The selection needs
  only obs and file order, so reading just the selected rows from each backed file would give the same
  cells within about 2 GiB. Disk is not a limit (390 GiB free; at most 15 files of at most 5 GB if the
  cap applied to all). A rebuild needs downloads that this brief does not allow.

### (e) Layer 2 on basal ganglia: one R3 mirror run

From `data/redteam_gate3/r3/driver.log` and `logs/mirror_log1p__cov_Human_Macaque.log`:

- One run = `analysis/bg/layer2_covariance.py Human Macaque` on the log1p mirror: **1,225 s** wall time
  (pass 1: 424 s; pass 2: 795 s), 1,579,478 nuclei in 55 types; the analysis step after it takes 1 s.
- The other mirror runs: Human × Marmoset 1,067 s; Macaque × Marmoset 675 s; the two *M. mulatta*-only
  runs 1,147 s and 606 s. The same pair on the log2 mirror: 1,319 s.
- **Peak memory: not recorded.** The logs carry progress lines and exit status only. The script streams
  the file in two passes, and the runs completed on this 24 GiB machine; no figure can be given from
  the logs.
