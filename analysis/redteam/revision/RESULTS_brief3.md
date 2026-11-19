# RESULTS_brief3.md: RV1 to RV4

Paper PONE-D-26-42571, revision. Branch `plosone-revision`, cut from `redteam-gate3` (`d0636e8`).
The reading rules are in `PLAN.md`, committed alone as `677dbb4` before any script here existed.
Each section below quotes its rule from `PLAN.md`, gives the numbers, and ends with one verdict line.
Every number is in the JSON named in the section; nothing here is manuscript text.

Before the first change: `195 passed in 2.41s` (pytest) and `232/232 passed | 0 failed | 0 errors`
(`reproduce/validate.py`). The same two checks after the last change are at the end of this file.

---

## RV1: does the CellHint arm contain Tabula Sapiens cells?

Script `rv1_cellhint_ts_overlap.py`, output `rv1_cellhint_ts_overlap.json`. Census 2025-11-08
(schema 2.4.0), read with cellxgene-census 1.17.0. Run time 34 s, peak memory 4.6 GiB.

### Rule (quoted from PLAN.md)

> Reading rule (fixed).
> - No CellHint source dataset in the Tabula Sapiens collection and no shared donor_id (and no shared
>   soma_joinid where tested): the manuscript states that the CellHint arm shares no dataset and no
>   donor with Tabula Sapiens, with the numbers compared. No rerun.
> - Any shared cell, any source dataset in the Tabula Sapiens collection, or any shared donor_id whose
>   sex, tissue and assay are compatible with the same individual: the overlap is treated as real. The
>   three CellHint comparisons (Layer 1 replication; Procrustes ranking at matched n as in V8;
>   alternative measures as in 1b) are rerun without the overlapping donors in a later brief, and the
>   manuscript reports both versions.
> - A shared donor_id whose metadata rule out the same individual: reported as a label collision, with
>   the evidence. No rerun.
> RV1 reports. It reruns nothing.

### Which cells were tested

The manuscript's run (`scripts/33_cellhint_replication.py`) saved centroids and an inventory, not cells.
The Gate 2 rebuild (`analysis/redteam/gate2/prep4_cellhint.py`) imports that script's dataset list,
type map, constants and QC and reproduces all 22 deposited centroids to 4.4e-16
(`prep4_cellhint.json`), so its 297,514 cells are the manuscript's cells. Their `soma_joinid` is the
suffix of the obs index of `data/redteam_gate2/cellhint/cellhint_cells.h5ad`; all 297,514 were found in
the Census obs of the nine datasets, with the same `donor_id` and the same dataset.

### Step 1. Source datasets and the code that defines the subset

All nine are in one Census collection: `854c0855-23ad-4362-8b77-6b1639e7a9fc`, "Automatic cell-type
harmonization and integration across Human Cell Atlas datasets" (doi 10.1016/j.cell.2023.11.026,
Xu et al. (2023) Cell).

| Script label | dataset_id | Census title | Cells in dataset | donor_id in dataset | Selected before QC | Used after QC | Used, 15 matched types |
|---|---|---|---:|---:|---:|---:|---:|
| Heart | `364bd0c7-f7fd-48ed-99c1-ae26872b1042` | Heart | 931,012 | 50 | 42,229 | 40,400 | 22,982 |
| Hippocampus | `74014ef8-d2d0-4cbc-8ba2-037f30753ffd` | Hippocampus | 676,845 | 17 | 26,898 | 26,720 | 11,086 |
| Blood | `d86edd6a-4b5d-437a-ad80-1fd976a5e23a` | Blood | 335,916 | 65 | 35,570 | 35,472 | 35,472 |
| Lung | `493a8b60-d676-44d1-b022-d14c1ad0b36c` | Lung | 318,426 | 43 | 60,534 | 59,099 | 51,432 |
| Intestine | `cbec7853-d996-4493-bbf8-5d82857a4e51` | Intestine | 263,275 | 26 | 45,372 | 37,354 | 34,486 |
| Liver | `1d89d081-f43d-401a-be76-bd6ef9259f4e` | Liver | 259,678 | 36 | 56,167 | 51,394 | 47,971 |
| Kidney | `f95d8919-1f2a-405f-8776-bfecc0ab0f3f` | Kidney | 194,504 | 62 | 32,254 | 22,591 | 22,591 |
| Lymph_node | `ec062e17-ed4b-41a5-b13a-4712b6de5543` | Lymph_node | 124,440 | 22 | 22,766 | 21,950 | 21,881 |
| Pancreas | `31f657dc-1875-4c4b-a5ca-ce63b3ef3a82` | Pancreas | 121,916 | 20 | 2,657 | 2,534 | 2,534 |
| **Total** | | | **3,226,012** | **322 distinct** | **324,447** | **297,514** | **250,435** |

"Used after QC" is the 22-type cell set behind the deposited centroids; "15 matched types" is the part
of it that enters the manuscript's comparison with the mouse arm.

The code that implements "TS-independent subset" (`scripts/33_cellhint_replication.py`, lines 106 to 126):

```python
# 9 TS-independent CellHint tissue dataset IDs (Census IDs)
# Collection ID (Discover): 854c0855-23ad-4362-8b77-6b1639e7a9fc
...
TS_INDEPENDENT_DATASETS = {
    "Heart": "364bd0c7-f7fd-48ed-99c1-ae26872b1042",
    ...
    "Pancreas": "31f657dc-1875-4c4b-a5ca-ce63b3ef3a82",
}

# Excluded tissues (contain Tabula Sapiens data):
#   Skeletal_muscle: 15d374d6-0dfd-4d8e-ade7-81f73dc921ee
#   Spleen:          72f4798d-ba94-48ec-be01-9bb8a1f11f56
#   Bone_marrow:     a20e2f2a-e171-450a-8ddc-8935c2977ad6
```

and the read of each dataset (line 385): `value_filter=f"dataset_id == '{ds_id}'"`. The full quotes,
with line numbers, are in the JSON (`step1_code_that_implements_ts_independent_subset`). In words:

- The subset is a hard-coded list of nine dataset ids. Each dataset is read whole. Nothing filters on
  donor, collection or `is_primary_data`.
- Three CellHint datasets are left out by not being in the list. The comment is the only record of why.
- The script has its own donor check (lines 305 to 316 and 394 to 405). It compares against the donors
  in `data/phase1/human_qc.h5ad`, the phase 1 human cells, not the whole Tabula Sapiens dataset. If that
  file is missing it prints a warning and skips the check. In both cases it removes nothing.
- The deposited `cellhint_inventory.json` has `"ts_donor_overlaps": {}`. That is what the script writes
  when the check finds nothing and also when the check is skipped, so the file cannot tell the two
  apart. `data/phase1/human_qc.h5ad` is not on this machine.
- `"source": "CELLxGENE Census (TS-independent subset)"` and `"ts_independent": True` in
  `cellhint_replication.json` are literals in the script (lines 818 to 823), not computed values.

### Step 2. Collection test

Tabula Sapiens in Census: dataset `53d208b0-2cfd-4366-9866-c3c6114081bc`, "Tabula Sapiens - All Cells",
in collection `e5f58829-1a66-40b5-a624-9046778e74f5` ("Tabula Sapiens", doi 10.1126/science.abl4896),
which holds 35 datasets.

**CellHint source datasets in the Tabula Sapiens collection: 0 of 9.** No dataset id is shared
between the nine and the 35.

### Step 3. Donor test

Exact string equality of `donor_id`. A second pass after label normalisation (case-folded, letters and
digits only) found no further match at any level.

| Tabula Sapiens side | Cells | Distinct donor_id |
|---|---:|---:|
| Whole dataset "Tabula Sapiens - All Cells" (Census obs) | 1,136,218 | 24 |
| Primary human cells (`ts_primary_cells.h5ad`) | 62,708 | 24 (the same 24) |

| CellHint side | Cells | Distinct donor_id | Shared with the whole TS dataset | Shared with the primary cells |
|---|---:|---:|---:|---:|
| Cells used, 15 matched types | 250,435 | 320 | **0** | 0 |
| Cells used, all 22 types (the PLAN test) | 297,514 | 320 | **0** | 0 |
| Cells selected before QC | 324,447 | 321 | 0 | 0 |
| Every cell of the nine datasets | 3,226,012 | 322 | 0 | 0 |

The 24 Tabula Sapiens donor ids are `TSP1` to `TSP15`, `TSP17`, `TSP19` to `TSP21`, `TSP25` to `TSP28`
and `TSP30`, without `TSP16`, `TSP18`, `TSP22` to `TSP24` and `TSP29`. None of the 322 CellHint ids
begins with `TSP`. Both lists are in the JSON.
Because the intersection is empty there is no shared id to describe by cells, tissue, sex and assay.

**Control (an addition to PLAN.md; no rule reads it).** The same test on the three datasets the script
excludes, to see whether Tabula Sapiens cells inside a CellHint dataset would show up by `donor_id`:

| Excluded dataset | Cells | donor_id | Shared with the TS dataset | Cells of the shared donors |
|---|---:|---:|---|---:|
| Skeletal_muscle `15d374d6…` | 201,575 | 32 | 4: TSP1, TSP2, TSP4, TSP14 | 30,734 |
| Spleen `72f4798d…` | 200,664 | 21 | 3: TSP2, TSP7, TSP14 | 34,004 |
| Bone_marrow `a20e2f2a…` | 66,613 | 17 | 4: TSP2, TSP11, TSP13, TSP14 | 12,293 |

Seven Tabula Sapiens donors appear, in 11 donor-by-dataset pairs. In all 11 the sex is the same on both
sides and every assay on the CellHint side is also on the Tabula Sapiens side. In 8 pairs every CellHint
tissue label is also a Tabula Sapiens label for that donor (for example TSP11: male, bone marrow,
10x 5' v2 and Smart-seq2 on both sides); in the other 3, all in Skeletal_muscle, CellHint says "muscle
tissue" or "rectus abdominis muscle" where Tabula Sapiens says "muscle of abdomen". So the donor labels
are kept when CellHint includes Tabula Sapiens cells, the test can detect them, and the script's comment
about the three excluded tissues is right. None of the three is in the Tabula Sapiens collection: the
collection test alone would not have found them.

### Step 4. Cell test

`soma_joinid` is recoverable for all 297,514 cells used.

| Comparison | Shared soma_joinid |
|---|---:|
| Cells used against the whole TS dataset (1,136,218 ids) | **0** |
| Cells selected before QC against the whole TS dataset | 0 |
| Every cell of the nine datasets against the whole TS dataset | 0 |
| Cells used against the primary cells | 0 |

Limit of this test, stated so it is not over-read: `soma_joinid` is the row number of the Census obs
table and each row carries one `dataset_id`. Each dataset read here is one contiguous block of ids. Rows
of two different datasets cannot share an id, so this intersection is empty by construction. It shows
that no Census row is counted on both sides. It cannot show whether one biological cell was deposited
twice under two datasets; the donor test and its control are the evidence on that point.

### Step 5. Manuscript run against the Gate 2 rebuild

Same datasets. The rebuild takes `TS_INDEPENDENT_DATASETS` from the script by import. The deposited
inventory lists the same nine labels, with the same cells per dataset before selection and after QC as
the rebuild (nine of nine equal), the same total of 297,514, and centroids equal to 4.4e-16. Steps 2
to 4 were therefore done once.

### Verdict

**RV1: first branch of the rule. No CellHint source dataset is in the Tabula Sapiens collection (0 of 9), no `donor_id` is shared (0 of 320 against 24, and 0 of 322 for the whole nine datasets), and no `soma_joinid` is shared (0 of 297,514 against 1,136,218). No rerun.**
