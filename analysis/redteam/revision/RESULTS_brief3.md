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

---

## RV2: partition structure of the marker-similarity null under both linkages

Script `rv2_partition_structure.py`, output `rv2_partition_structure.json`. Deposited data only.
100,000 permutations per run, seed 42, 40 runs. Run time 97 s on 8 processes, peak memory 0.3 GiB.
The permutation code is the deposited one, imported from `analysis/sensitivity_analyses/markernull.py`
and `scripts/test_lineage_stratified_permutation.py`.

### Rule (quoted from PLAN.md)

> Reading rule (fixed).
> - The full sweep for both linkages is reported in the S10 table with the group-structure columns,
>   whatever it shows.
> - The manuscript's statement on correlation linkage is worded from the sweep: "significant at every
>   K from 1 to 15" only if p < 0.05 at each of those K; otherwise the text names each K at which it
>   fails. No claim of robustness to linkage is made if correlation linkage fails at any K <= 10.
> - The loss of significance at high K is described through the null's freedom: the text gives the
>   number of non-singleton groups and the log10 permutation count at the K where each linkage first
>   fails.
> - Every test in the sweep enters the test inventory. Whether each joins the correction family
>   follows the S13 membership rule and is settled by the adviser from the L2 listing, not here.

### Step 1. Reproduction gate: passed, 6 of 6 rows

Gate: obs/null equal to three decimals; p within 3·sqrt(p(1−p)/100000) of the deposited value, or equal
to it where the deposited value is the permutation floor 1/100001 (printed as 1.0e-05).

| Deposited row (S10 Table) | obs/null deposited | obs/null here | p deposited | p here | Allowed difference | Pass |
|---|---:|---:|---:|---:|---:|---|
| Unrestricted (K = 1 anchor) | 0.522 | 0.522268 | 1.0e-05 (floor) | 9.99990e-06 (floor) | must be equal | yes |
| Ward K = 5 | 0.721 | 0.720811 | 1.0e-05 (floor) | 9.99990e-06 (floor) | must be equal | yes |
| Ward K = 8 | 0.807 | 0.807418 | 1.0e-05 (floor) | 9.99990e-06 (floor) | must be equal | yes |
| Ward K = 10 | 0.903 | 0.903283 | 1.4e-03 | 1.419986e-03 | 3.5e-04 | yes |
| Ward K = 15 | 0.963 | 0.963092 | 8.6e-02 | 8.586914e-02 | 2.7e-03 | yes |
| Correlation linkage K = 15 | 0.902 | 0.901722 | 5.6e-04 | 5.599944e-04 | 2.2e-04 | yes |

Beyond the gate: all 20 runs in the deposited `markernull_results.json` (Ward K = 1 to 16, correlation
linkage K = 5, 8, 10, 15) are reproduced with max |Δ obs/null| = 2.2e-16 and max |Δp| = 0, and the
same group sizes. The run is bit-for-bit the deposited one.

### Step 2. The sweep, K = 1 to 20

"log10 permutations" is the sum over groups of log10(n_g!), the number of distinct within-group label
permutations. `fcluster` returned exactly K groups at every K for both linkages. Group membership by
type name is in the JSON (`step2_sweep.<linkage>[].groups`).

**Ward (as deposited)**

| K | Group sizes | Non-singleton groups | Types in non-singleton groups | log10 permutations | obs/null | p | p < 0.05 |
|---:|---|---:|---:|---:|---:|---:|---|
| 1 | 35 | 1 | 35 | 40.01 | 0.522 | 1.0e-05 (floor) | yes |
| 2 | 18, 17 | 2 | 35 | 30.36 | 0.592 | 1.0e-05 (floor) | yes |
| 3 | 18, 9, 8 | 3 | 35 | 25.97 | 0.647 | 1.0e-05 (floor) | yes |
| 4 | 9, 9, 9, 8 | 4 | 35 | 21.28 | 0.697 | 1.0e-05 (floor) | yes |
| 5 | 9, 9, 8, 7, 2 | 5 | 35 | 19.73 | 0.721 | 1.0e-05 (floor) | yes |
| 6 | 9, 8, 7, 7, 2, 2 | 6 | 35 | 18.17 | 0.782 | 1.0e-05 (floor) | yes |
| 7 | 9, 8, 7, 7, 2, 1, 1 | 5 | 33 | 17.87 | 0.782 | 1.0e-05 (floor) | yes |
| 8 | 9, 8, 7, 4, 3, 2, 1, 1 | 6 | 33 | 16.33 | 0.807 | 1.0e-05 (floor) | yes |
| 9 | 9, 7, 6, 4, 3, 2, 2, 1, 1 | 7 | 33 | 14.88 | 0.852 | 2.0e-05 | yes |
| 10 | 7, 6, 5, 4, 4, 3, 2, 2, 1, 1 | 8 | 33 | 12.78 | 0.903 | 0.0014 | yes |
| 11 | 7, 6, 5, 4, 3, 3, 2, 2, 1, 1, 1 | 8 | 32 | 12.18 | 0.923 | 0.0050 | yes |
| 12 | 7, 6, 5, 3, 3, 2, 2, 2, 2, 1, 1, 1 | 9 | 32 | 11.40 | 0.922 | 0.0025 | yes |
| 13 | 7, 6, 5, 3, 2, 2, 2, 2, 2, 1, 1, 1, 1 | 9 | 31 | 10.92 | 0.932 | 0.0064 | yes |
| 14 | 7, 6, 5, 3, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1 | 8 | 29 | 10.62 | 0.934 | 0.0080 | yes |
| 15 | 6, 5, 4, 3, 3, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1 | 9 | 29 | 9.08 | 0.963 | 0.0859 | **no** |
| 16 | 6, 5, 4, 3, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1 | 9 | 28 | 8.60 | 0.972 | 0.1517 | **no** |
| 17 | 6, 5, 4, 3, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1 | 8 | 26 | 8.30 | 0.976 | 0.1850 | **no** |
| 18 | 6, 5, 4, 3, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1 | 7 | 24 | 8.00 | 0.984 | 0.2686 | **no** |
| 19 | 5, 5, 4, 3, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1 | 7 | 23 | 7.22 | 0.991 | 0.3652 | **no** |
| 20 | 5, 5, 4, 3, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1 | 6 | 21 | 6.92 | 0.989 | 0.3289 | **no** |

**Correlation linkage (average linkage on correlation distance, as the deposited K = 15 row defines it)**

| K | Group sizes | Non-singleton groups | Types in non-singleton groups | log10 permutations | obs/null | p | p < 0.05 |
|---:|---|---:|---:|---:|---:|---:|---|
| 1 | 35 | 1 | 35 | 40.01 | 0.522 | 1.0e-05 (floor) | yes |
| 2 | 34, 1 | 1 | 34 | 38.47 | 0.531 | 1.0e-05 (floor) | yes |
| 3 | 33, 1, 1 | 1 | 33 | 36.94 | 0.535 | 1.0e-05 (floor) | yes |
| 4 | 31, 2, 1, 1 | 2 | 33 | 34.22 | 0.549 | 1.0e-05 (floor) | yes |
| 5 | 23, 8, 2, 1, 1 | 3 | 33 | 27.32 | 0.607 | 1.0e-05 (floor) | yes |
| 6 | 16, 8, 7, 2, 1, 1 | 4 | 33 | 21.93 | 0.705 | 1.0e-05 (floor) | yes |
| 7 | 16, 8, 5, 2, 2, 1, 1 | 5 | 33 | 20.61 | 0.721 | 1.0e-05 (floor) | yes |
| 8 | 16, 8, 4, 2, 2, 1, 1, 1 | 5 | 32 | 19.91 | 0.730 | 1.0e-05 (floor) | yes |
| 9 | 15, 8, 4, 2, 2, 1, 1, 1, 1 | 5 | 31 | 18.70 | 0.739 | 1.0e-05 (floor) | yes |
| 10 | 15, 6, 4, 2, 2, 2, 1, 1, 1, 1 | 6 | 31 | 17.26 | 0.771 | 1.0e-05 (floor) | yes |
| 11 | 8, 7, 6, 4, 2, 2, 2, 1, 1, 1, 1 | 7 | 31 | 13.45 | 0.879 | 4.0e-05 | yes |
| 12 | 8, 7, 6, 4, 2, 2, 1, 1, 1, 1, 1, 1 | 6 | 29 | 13.15 | 0.880 | 4.0e-05 | yes |
| 13 | 7, 7, 6, 4, 2, 2, 1, 1, 1, 1, 1, 1, 1 | 6 | 28 | 12.24 | 0.897 | 2.5e-04 | yes |
| 14 | 7, 7, 6, 4, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1 | 5 | 26 | 11.94 | 0.896 | 1.3e-04 | yes |
| 15 | 7, 7, 6, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1 | 6 | 26 | 11.17 | 0.902 | 5.6e-04 | yes |
| 16 | 7, 7, 6, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1 | 5 | 24 | 10.86 | 0.915 | 0.0010 | yes |
| 17 | 7, 6, 6, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1 | 5 | 23 | 10.02 | 0.931 | 0.0046 | yes |
| 18 | 7, 6, 6, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1 | 4 | 21 | 9.72 | 0.939 | 0.0084 | yes |
| 19 | 7, 6, 5, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1 | 4 | 20 | 8.94 | 0.960 | 0.0438 | yes |
| 20 | 7, 5, 5, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1 | 4 | 19 | 8.16 | 0.967 | 0.0741 | **no** |

### Inputs to the rule

| | Ward | Correlation linkage |
|---|---|---|
| K with p < 0.05 | 1 to 14 | 1 to 19 |
| K with p ≥ 0.05 | 15, 16, 17, 18, 19, 20 | 20 |
| p < 0.05 at every K from 1 to 15 | no (fails at 15) | **yes** (largest p in that range: 5.6e-04 at K = 15) |
| Fails at any K ≤ 10 | no | **no** |
| First failing K | 15 | 20 |
| Non-singleton groups at the first failing K | 9 (sizes 6, 5, 4, 3, 3, 2, 2, 2, 2) | 4 (sizes 7, 5, 5, 2) |
| Types in non-singleton groups there | 29 of 35 | 19 of 35 |
| log10 permutations there | 9.08 (1,194,393,600 permutations) | 8.16 (145,152,000 permutations) |
| obs/null and p there | 0.963, p = 0.0859 | 0.967, p = 0.0741 |
| Last K before it, with its log10 permutations | K = 14: 10.62, p = 0.0080 | K = 19: 8.94, p = 0.0438 |

### What else the sweep shows (facts for the adviser; no rule reads them)

1. **At the same K the two linkages are not nulls of the same freedom.** Correlation linkage first
   splits off single types: at K = 2, 3 and 4 its largest group has 34, 33 and 31 types. At K = 10 its
   largest group still has 15 types and log10 permutations is 17.26, against 12.78 for Ward. At K = 15
   it is 11.17 against 9.08: the correlation-linkage K = 15 partition has about the freedom of Ward at
   K = 12 to 13 (11.40 and 10.92), where Ward is also significant (p = 0.0025 and 0.0064).
2. Read by freedom instead of by K: Ward is significant down to log10 = 10.62 and not at 9.08 or below;
   correlation linkage is significant down to 8.94 and not at 8.16. Around log10 = 9 the two differ:
   Ward 0.0859 at 9.08, correlation linkage 0.0438 at 8.94 and 0.0084 at 9.72.
3. p is not monotone in K. Ward: 0.0050 at K = 11 and 0.0025 at K = 12; 0.3652 at K = 19 and 0.3289 at
   K = 20. Correlation linkage: 2.5e-04 at K = 13 and 1.3e-04 at K = 14.
4. The deposited S10 row for correlation linkage K = 15 prints "-" for non-singleton groups. The value
   is 6.
5. In none of the 40 runs was the identity permutation drawn (no null distance equal to the observed
   one), so no p is inflated by ties with the observed value.

### Step 3. What the deposited script ran, where, and the S13 rows

- `markernull.py` ran Ward at K = 1 to 16 and correlation linkage at K = 5, 8, 10 and 15, each at 10,000
  and at 100,000 permutations. All of it is in `analysis/sensitivity_analyses/markernull_results.json`
  (keys `ward_sweep`, `correlation_linkage`).
- S10 Table (`table_S10_markernull.csv`) prints Ward K = 1, 5, 8, 10, 15 and correlation linkage K = 15,
  plus the lineage anchor and the monotonicity row. S5 Fig A plots Ward K = 1 to 16.
- S13 has two rows for this analysis: **T67** (Ward K = 15: 0.963, p = 0.0859) and **T68** (the
  monotonicity correlation, which is not a partition test). T01 is the K = 1 null at 1,000,000
  permutations and T02 is the lineage anchor.
- No S13 row: Ward K = 5, 8, 10 and correlation linkage K = 15 (all in S10 Table); Ward K = 2 to 4, 6,
  7, 9, 11 to 14 and 16, and correlation linkage K = 5, 8, 10 (results JSON only).
- New in this sweep: Ward K = 17 to 20; correlation linkage K = 1 to 4, 6, 7, 9, 11 to 14 and 16 to 20.
- All 40 runs are listed in `l2_postsubmission_tests.csv` (rows RV2-*) for the adviser's membership
  decision.

### Verdict

**RV2: gate passed (6 of 6 rows; all 20 deposited runs reproduced exactly). Correlation linkage has p < 0.05 at every K from 1 to 15, so the "significant at every K from 1 to 15" wording condition is met, and it does not fail at any K ≤ 10, so the bar on a robustness-to-linkage claim is not triggered. First failures: Ward at K = 15 (9 non-singleton groups, log10 permutations 9.08), correlation linkage at K = 20 (4 non-singleton groups, log10 permutations 8.16).**

---

## RV3: within-atlas precision against cross-atlas rank shift, at matched n

Script `rv3_precision_vs_shift.py`, output `rv3_precision_vs_shift.json`. Deposited data plus the V8
refits. Run time 5 s.

### Rule (quoted from PLAN.md)

> Reading rule (fixed), applied to the Fisher interval of the primary recomputation.
> - Interval excludes zero and rho < 0: the manuscript states that the types ranked most precisely
>   within an atlas shift most across atlases.
> - Interval includes zero and rho <= -0.30: the present "suggestive" wording stays, with the
>   interval.
> - Interval includes zero and rho > -0.30: the directional sentence is removed from Results, the
>   Fig 4B legend, the S3 Fig caption and S1 Text, and the panel is described as showing no detectable
>   relation, with the interval.
> - Interval excludes zero and rho > 0: the manuscript states that precisely ranked types shift less,
>   and the sentence "Precision within a dataset buys nothing across datasets" is removed.
> In every case the recomputed value replaces -0.41 wherever it appears, including S13 row T59.

### Step 1. Reproduction gate: passed

From `analysis/cross_reference/master_ranking_table.csv` alone: **ρ = −0.410 (−0.40984), p = 0.073
(0.07271), n = 20.** Expected −0.410, 0.073, 20.

The exact definition, read from `cross_reference_analysis.py` and checked by rebuilding every column
from the underlying files (all seven rank columns, the presence counts and `mean_rank_shift` equal the
deposited table; max |Δ| = 0):

- **Statistic.** Spearman ρ (scipy, two-sided p) between `bootstrap_CI_width` (the `ci_width` of
  `analysis/bootstrap_rankings/bootstrap_summary.csv`) and `mean_rank_shift`.
- **Replication columns entering `mean_rank_shift`: seven.** Sun2023 (15 types), PanSci (16),
  CellHint (15), CellHint_harmonized (12), Pan_Census (22), Macaque (12), Mouse_lemur (15).
- **How the primary rank is expressed, in all seven columns as deposited:** the residual from the
  35-type primary fit (`output/phase2/scaled_35types/residuals_ranked.csv`), re-ranked among the types
  that column shares with the primary. The primary is not re-fitted on the shared types. Rank 1 is the
  largest residual. The replication's residuals are ranked the same way among the same types.
- **Rank shift** = |primary rank − replication rank| per type and column; `mean_rank_shift` = the mean
  over the columns in which the type is present.
- **Inclusion rule that gives n = 20:** types present in at least two of the seven columns. Of the 35
  types, 8 are in no column and 7 are in one; the other 20 are in two (4 types), three (1), four (2),
  five (3), six (4) or seven (6).
- The CellHint column is the level-0 (unharmonized) run: its residuals are identical to
  `harmonized_residuals_cellhint_level0.csv`. CellHint_harmonized is the restricted 12-type set and is
  not one of the four pooled comparisons.

### Step 2. Primary recomputation

One substitution: in Sun2023, PanSci, CellHint level 0 and pan-Census, the primary side is the primary
re-fitted on that comparison's matched types (the V8 refits; for CellHint level 0 the deposited
`harmonized_residuals_primary_level0.csv` that V8's gate reproduces), and the replication side is the
residual table V8 correlates against. CellHint_harmonized, Macaque and Mouse_lemur, the CI widths and
the inclusion rule are as deposited.

Checks on the substitution: the V8 refits were recomputed through the V8 script's own `rerun()` and
equal the stored values (max |Δ| 0 for three, 3.1e-14 for CellHint level 0), and they give V8's ρ
(0.189, 0.141, −0.139, −0.292). In all four comparisons the replication residuals are identical to the
ones the deposited table used, so the replication ranks do not move; only the primary ranks do.

| Comparison | Types | Types whose primary rank changed | Types whose rank shift changed |
|---|---:|---:|---:|
| Sun2023 | 15 | 13 | 13 |
| PanSci | 16 | 14 | 13 |
| CellHint level 0 | 15 | 12 | 12 |
| pan-Census | 22 | 21 | 21 |

The matched-n per-type ranks used are in the JSON (`step2_matched_n_ranks_used`), with the deposited
ranks beside them; the per-type mean shifts before and after are in `per_type`.

| | ρ | p | n | Fisher 95% interval (SE 1.06/√(n−3) = 0.257) | Percentile bootstrap over types (10,000, seed 42) |
|---|---:|---:|---:|---|---|
| Deposited definition (gate value) | −0.410 | 0.073 | 20 | [−0.735, +0.068] | [−0.793, +0.125] |
| **Primary recomputation, matched n** | **−0.332** | **0.152** | **20** | **[−0.691, +0.157]** | [−0.747, +0.186] |

Full precision: ρ = −0.33221, p = 0.15242. No bootstrap resample was undefined; 89.6% of resampled ρ
are below zero (94.0% for the deposited definition).

### Step 3. Sensitivity (labelled as such; no rule reads it)

The same statistic with `mean_rank_shift` taken over the four pooled comparisons only, at matched n.
PLAN.md does not say how the inclusion rule carries over to four columns, so both readings are given.

| Four pooled comparisons only | ρ | p | n | Fisher 95% interval | Percentile bootstrap |
|---|---:|---:|---:|---|---|
| A. Inclusion rule re-applied: types in at least two of the four | −0.160 | 0.539 | 17 | [−0.615, +0.375] | [−0.614, +0.388] |
| B. The deposited 20 types (each has at least one of the four) | −0.285 | 0.223 | 20 | [−0.663, +0.207] | [−0.655, +0.187] |
| Context: A with the deposited (projected) ranks | −0.361 | 0.154 | 17 | [−0.732, +0.175] | [−0.741, +0.176] |
| Context: B with the deposited (projected) ranks | −0.375 | 0.104 | 20 | [−0.715, +0.110] | [−0.732, +0.111] |

### Notes for the adviser (facts; no rule reads them)

1. The primary recomputation is 0.032 inside the −0.30 line of the rule (−0.332). Both sensitivity
   readings are on the other side of it (−0.160 and −0.285). The rule is fixed on the primary
   recomputation and is applied to it below.
2. In the primary recomputation three of the seven columns (CellHint_harmonized, Macaque, Mouse_lemur)
   still rank the primary by projection from the 35-type fit, as PLAN.md specifies. They carry 36 of the
   100 type-by-column rank shifts that enter the 20 types' means.
3. Every interval in both tables includes zero.

### Verdict

**RV3: gate passed (−0.410, p = 0.073, n = 20). Primary recomputation ρ = −0.332, p = 0.152, n = 20, Fisher interval [−0.691, +0.157]: second branch of the rule (interval includes zero and ρ ≤ −0.30). The recomputed value −0.332 replaces −0.41 wherever it appears, including S13 row T59.**

---

## RV4: Layer 2 reproduction on the primary pair (a gate, not a result)

Script `rv4_layer2_primary_gate.py`, output `rv4_layer2_primary_gate.json`. Run under
`/usr/bin/time -l` with a 20 GiB watchdog inside the script.

### Gate (quoted from PLAN.md)

> Gate (fixed). Pass if each of the six mean S values is within 0.001 of its deposited value, each p
> leads to the same decision at 0.05 and equals the deposited value where that is the permutation
> floor, and 25 of 35 types have a ribosomal-protein rank-1 driver. Also report, without a gate: the
> largest per-type |difference in S|, the number of types with the same rank-1 driver, and the
> correlation the manuscript reports as T31.
> - Pass: the major 3 sensitivity runs for the primary pair run on this machine, from these cells,
>   through this script.
> - Fail: stop and report every difference. The primary-pair runs then need the 128 GiB cloud route
>   and a separate brief.
> No manuscript claim is read from RV4.

### Step 1. The deposited script (`scripts/t3b_ellipsoid_alignment.py`)

- **Inputs, tracked and present:** `output/phase2/scaled_35types/pca_centroids_35.npz`,
  `centroids_human_35.csv`, `centroids_mouse_35.csv`, `procrustes_results_35.json` (the 33 × 33
  rotation), `residuals_ranked.csv`.
- **Inputs, git-ignored and not on this machine:** `data/phase2_scaled/human_scaled.h5ad` and
  `mouse_scaled.h5ad` (its 35-type run), `data/phase1/human_qc.h5ad` and `mouse_qc.h5ad` (its 6-type run).
- **Outputs:** `output/mechanistic/ellipsoid_alignment/` (alignment scores, eigenvalue conservation and
  rigidity correlations per scale; `permutation_results.json`, `cpc_genes.json`, `summary_stats.json`;
  ten plots).
- **Seeds:** label shuffle `RandomState(42)`, one permutation stream shared by pre and post; random
  rotation `RandomState(43)`; 10,000 permutations each; PCA refit with the deterministic full SVD.
- **Statistics:** within-type covariance in the 33-D joint PCA space; Krzanowski S(k)/k at k = 1, 3, 5
  per type, before and after rotating the mouse eigenvectors by the Procrustes R; label-shuffle p for
  the mean S (pre and post); random-rotation p for the mean post-rotation S; Spearman of per-type S
  against the Layer 1 residual; eigenvalue-profile conservation; CPC1 back-projected to genes.
- **Can its inputs be built from the two Gate 1 files without the original pipeline inputs? Yes for the
  35-type run.** `human_scaled.h5ad` and `mouse_scaled.h5ad` are the 35-type cells (at most 2,000 per
  type, log1p CP10K over the 16,959 orthologs). The Gate 1 files are rebuilds of exactly those cells,
  with the same gene ids in the same order; everything else the run reads is tracked. **No for the
  6-type run:** it reads the phase-1 cells, a different selection that the Gate 1 files do not hold.
  RV4 is the 35-type run.

### Step 2. How it was computed here

Every statistic comes from the deposited functions, imported and not copied. One function is replaced:
the cell loader. It reads the Gate 1 files and applies the deposited projection expression in blocks of
4,000 cells instead of on the whole dense matrix (block size makes no difference: max |Δ| = 0 on a
1,000-cell check in each species). Cells: human 62,708 (35 types, 571 to 2,000 per type, 24 donors),
mouse 59,745 (35 types, 516 to 2,000 per type, 43 donors). Nothing was written outside this folder.

### Step 3. Comparison with the deposited values

| Mean S | Deposited | Here | \|Δ\| | Within 0.001 |
|---|---:|---:|---:|---|
| k = 1, pre-rotation | 0.129077 | 0.129077 | 1.9e-16 | yes |
| k = 1, post-rotation | 0.025611 | 0.025611 | 5.6e-17 | yes |
| k = 3, pre-rotation | 0.385024 | 0.385024 | 5.6e-17 | yes |
| k = 3, post-rotation | 0.167141 | 0.167141 | 1.7e-16 | yes |
| k = 5, pre-rotation | 0.482587 | 0.482587 | 1.1e-16 | yes |
| k = 5, post-rotation | 0.229548 | 0.229548 | 1.9e-16 | yes |

| Permutation p (10,000) | Deposited | Here | Deposited is the floor 1/10001 | Same decision at 0.05 | Equal where floor |
|---|---:|---:|---|---|---|
| Label shuffle, pre, k = 1 | 0.221178 | 0.221178 | no | yes (both n.s.) | n/a |
| Label shuffle, pre, k = 3 | 9.999e-05 | 9.999e-05 | yes | yes | yes |
| Label shuffle, pre, k = 5 | 9.999e-05 | 9.999e-05 | yes | yes | yes |
| Label shuffle, post, k = 1 | 0.765123 | 0.765123 | no | yes (both n.s.) | n/a |
| Label shuffle, post, k = 3 | 9.999e-05 | 9.999e-05 | yes | yes | yes |
| Label shuffle, post, k = 5 | 9.999e-05 | 9.999e-05 | yes | yes | yes |
| Random rotation, post, k = 1 (not in the gate) | 0.500650 | 0.500650 | no | yes | n/a |
| Random rotation, post, k = 3 (not in the gate) | 0.002600 | 0.002600 | no | yes | n/a |
| Random rotation, post, k = 5 (not in the gate) | 9.999e-05 | 9.999e-05 | yes | yes | yes |

The gate is read on the six label-shuffle p-values, the script's permutation null for each of the six
mean S. The script's second null for the post-rotation values, random rotation, is shown for
completeness and agrees as well. All nine p-values equal the deposited ones exactly (|Δp| = 0), as do
the null means to 13 digits.

| Rank-1 CPC1 driver | Here | Deposited |
|---|---:|---:|
| Types with a ribosomal-protein rank-1 driver (symbol matches `^(RPL\|RPS\|Rpl\|Rps)\d`) | **25 of 35** | 25 of 35 |
| Types with the same rank-1 driver as deposited (not gated) | 35 of 35 | |
| Types with the same top-5 driver set as deposited | 35 of 35 | |

The 25 ribosomal drivers are RPL35A (14 types), RPL39 (4), RPL10 (4), RPS8 (2) and RPS28 (1). The ten
others are CFD (stromal cell), MACROH2A1 (hematopoietic stem cell), NAMPT (neutrophil), SSR4 (plasma
cell), S100A4 (classical monocyte), AGR2 (large intestine goblet cell), S100A8 (monocyte), DPYD
(intermediate monocyte), PARP8 (mature NK T cell) and FTH1 (hepatocyte), the same ten the S6 Table
caption names.

Reported without a gate:

- Largest per-type |ΔS| over the 35 types × 3 k × pre and post: **2.6e-15** (non-classical monocyte,
  k = 5, post-rotation).
- Types with the same rank-1 driver: **35 of 35**.
- The correlation the manuscript reports as T31 (Spearman of per-type pre-rotation S at k = 3 against
  the Layer 1 residual, n = 35): **ρ = −0.2658, p = 0.1227**, identical to the deposited
  `35type_rigidity_correlation.csv` (S13: −0.266, 0.123). The other five correlations in that file and
  the eigenvalue-conservation correlation (ρ = 0.3952, p = 0.0188) are reproduced as well.

Resources:

| | Value |
|---|---|
| Wall time (`/usr/bin/time -l`, real) | 13.4 s (13.1 s inside the script) |
| Peak resident memory (`maximum resident set size`) | 3,340,353,536 bytes = 3.11 GiB |
| Limit | 20 GiB; not approached |
| Of which: label shuffle 3.7 s, random rotation 4.6 s, reading and projecting the cells 3.3 s | |

numpy printed "divide by zero / overflow / invalid value encountered in det" warnings from
`np.linalg.det`. They are the spurious floating-point flags the deposited `markernull.py` already
silences on this platform; the determinant printed is +1.0000 and every number above equals the deposit.

### Verdict

**RV4: gate passed. All six mean S are within 2e-16 of the deposited values, all six label-shuffle p-values are identical to the deposited ones (four at the permutation floor), and 25 of 35 types have a ribosomal-protein rank-1 driver. Pass branch: the major 3 sensitivity runs for the primary pair can run on this machine, from the Gate 1 cells, through this script (13 s, 3.1 GiB).**

---

## Summary, closing checks and commits

| Item | Reproduction gate | Verdict |
|---|---|---|
| RV1 | none | First branch: no CellHint source dataset in the Tabula Sapiens collection, no shared `donor_id`, no shared `soma_joinid`. No rerun |
| RV2 | passed, 6 of 6 rows | Correlation linkage: p < 0.05 at every K from 1 to 15, no failure at K ≤ 10. First failures: Ward K = 15 (9 non-singleton groups, log10 permutations 9.08); correlation linkage K = 20 (4 groups, 8.16) |
| RV3 | passed (−0.410, 0.073, 20) | Second branch: ρ = −0.332, Fisher interval [−0.691, +0.157] includes zero and ρ ≤ −0.30. −0.332 replaces −0.41, including in S13 row T59 |
| RV4 | passed | Pass branch: the primary-pair Layer 2 runs can be done on this machine from the Gate 1 cells through `rv4_layer2_primary_gate.py` (13 s, 3.1 GiB) |

Nothing was stopped. No stop point of the brief was reached.

**Checks after the last change.** Run after every analysis file was final: `195 passed in 1.77s`
(pytest) and `232/232 passed | 0 failed | 0 errors` (`reproduce/validate.py`), the same as before the
first change (`195 passed in 2.41s`, `232/232`). `md5sum -c reproduce/MANUSCRIPT_MD5`: 3 of 3 OK.
`git diff d0636e8` outside `analysis/redteam/revision/`: no file changed. Only this section, one
bullet of `IMPLEMENTATION_NOTES.md` and the command log were written after these checks.

**Commits on `plosone-revision`** (local branch cut from `redteam-gate3` at `d0636e8`; no push, no tag,
no rebase):

| Commit | Content |
|---|---|
| `677dbb4` | `PLAN.md`, alone, before any script |
| `612efe1` | RV1: script, JSON, results section |
| `01d5918` | RV2: script, JSON, results section |
| `c3774d8` | RV3: script, JSON, results section |
| `0345957` | RV4: script, JSON, results section |
| the commit that adds this section | `LOOKUPS_brief3.md`, the three `l2_*.csv`, six `l3*.csv`, `IMPLEMENTATION_NOTES.md`, `COMMANDS_brief3.log`, this section, and three p-values in the RV3 section corrected in the last digit (0.539, 0.154, 0.15242) |

One finding outside RV1 to RV4 is reported in `LOOKUPS_brief3.md`, L3(b): the basal-ganglia deposit's
values are a second log transform of renormalised log(1 + CPM), so neither "log2(CPM + 1)" nor the Gate
3 "log1p CP10K" describes them. It touches no number in this file.
