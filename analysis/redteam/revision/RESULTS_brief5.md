# RESULTS_brief5.md: RV8 to RV13

Paper PONE-D-26-42571, revision. Branch `plosone-revision`.
The reading rules are in `PLAN.md` (the block dated 2026-11-20), committed alone as `46ffb3d` before any script
here existed. Each section below quotes its rule from `PLAN.md`, gives the gate result and the deposited and
corrected values side by side, and ends with one verdict line that names the branch of the rule.
Every number is in the JSON named in the section; nothing here is manuscript text.

Before the first change: `195 passed in 2.33s` (pytest) and `232/232 passed | 0 failed | 0 errors`
(`reproduce/validate.py`). The same two checks after the last change are at the end of this file.

The rules common to RV8 to RV12, quoted once from `PLAN.md`:

> - For each dataset, the value computed from counts, with the cells selected by id and normalized
>   once (normalize to 10,000, then log1p), is the value the manuscript reports.
> - "Replicates" means the corrected obs/null has p < 0.05 against the same permutation null the
>   deposited script used. A dataset that does not replicate is reported as a non-replication.
> - An explanation the submitted text gives for a non-replication (reduced power; low sensitivity
>   of microwell-seq) is kept only if the corrected dataset still does not replicate. It is never
>   carried over to a dataset that now replicates.
> - Counts are established by content: a matrix counts as counts if at least 99.99% of its stored
>   non-zero values are integers. Report the share and the maximum for every matrix used.

---

## RV8: Andrews, rebuilt with the cells selected by id

Script `rv8_andrews_rebuild.py`, output `rv8_andrews_rebuild.json`, corrected centroids
`rv8_andrews_centroids_corrected.csv` (6 types × 16,959 genes). Census 2025-11-08 (schema 2.4.0), read with
cellxgene-census 1.17.0. Run time 802 s, of which 799 s is the fetch; peak memory 6.7 GiB.

### Rule (quoted from PLAN.md)

> Design. scripts/31_andrews_replication.py as written, with one change: soma_joinid is requested
> in the obs query and passed as obs_coords. Everything else as the script (collection, labels,
> filters, ortholog order, one normalization, mouse arm centroids_mouse_35.csv, null and seed).
> Gate (fixed). Every fetched cell carries the requested cell_type, and the cells per label equal
> those in data/replication/andrews_download_stats.json. If the gate fails, stop.
> Report. obs/null, p, n; a marker table for the six centroids, as in L4.
> Reading rule. The common rules.

### How it was run

- The deposited script is imported and not edited. Its own `download_andrews_data()` (lines 162 to 305: the 11
  label queries, the collection, adult and 10x filters, the fetch, the ortholog restriction, the normalization)
  and `compute_centroids()` run unchanged.
- **The one change** is made outside the script. Inside the imported module the name `cellxgene_census` is
  replaced by a stand-in whose `get_obs` is the script's own call with `soma_joinid` added to the columns and
  which returns the table indexed by `soma_joinid`. The script's unchanged line 233,
  `soma_joinids = obs_df.index.values`, then yields `soma_joinid` values, and line 239 passes them as
  `obs_coords`. The stand-in also checks, for each fetch, that the cells returned are exactly the cells requested,
  in order (11 of 11).
- `main()` is not called, because it writes under `data/replication/` and `output/validation/`. Its analysis
  lines (345, 400, 411 to 438, 444 to 456, 459 to 467) are mirrored.
- **Ortholog order.** The script takes its gene list from `data/phase1/human_qc.h5ad` when that file exists and
  from the 17,187-row ortholog table otherwise. The deposited centroid table has 16,959 gene columns, so the
  deposited run took the first branch. The file is not on this machine. The gene order used is the column order
  of the deposited table, which is sorted and identical to the columns of five other tracked centroid tables.
- **Control (an addition; no rule reads it).** The mirrored analysis lines, run on the deposited centroid table,
  give obs/null 0.7969511279 and p 0.1158884112: the deposited values, to 1e-16 and exactly.

### Gate: passed

Condition 1: 72,116 of 72,116 fetched cells carry the requested `cell_type`. Condition 2: the cells per label
equal `andrews_download_stats.json` for 11 of 11 labels.

| Label queried | Mapped type | Cells fetched | With the requested label | Stats file | Donors (selected / stats file / fetched) |
|---|---|---:|---:|---:|---|
| hepatocyte | hepatocyte | 2,709 | 2,709 | 2,709 | 23 / 23 / 23 |
| periportal region hepatocyte | hepatocyte | 33,995 | 33,995 | 33,995 | 23 / 23 / 23 |
| centrilobular region hepatocyte | hepatocyte | 11,578 | 11,578 | 11,578 | 23 / 23 / 23 |
| midzonal region hepatocyte | hepatocyte | 8,376 | 8,376 | 8,376 | 23 / 23 / 23 |
| endothelial cell of pericentral hepatic sinusoid | endothelial cell | 4,727 | 4,727 | 4,727 | 23 / 23 / 23 |
| endothelial cell of periportal hepatic sinusoid | endothelial cell | 1,560 | 1,560 | 1,560 | 22 / 22 / 22 |
| vein endothelial cell | endothelial cell | 790 | 790 | 790 | 22 / 22 / 22 |
| CD8-positive, alpha-beta T cell | CD8-positive, alpha-beta T cell | 3,557 | 3,557 | 3,557 | 21 / 21 / 21 |
| CD4-positive, alpha-beta T cell | CD4-positive, alpha-beta T cell | 2,463 | 2,463 | 2,463 | 23 / 23 / 23 |
| B cell | B cell | 632 | 632 | 632 | 23 / 23 / 23 |
| macrophage | macrophage | 1,729 | 1,729 | 1,729 | 22 / 22 / 22 |

- In all 11 obs queries the table's default index is 0 to n−1, and in no row does the row position equal the
  `soma_joinid` (L4 found the same). The requested ids run from 31,847 to 10,033,123.
- All 72,116 cells are primary data, `disease` normal, tissue "caudate lobe of liver", from seven datasets of
  the Andrews collection, 23 donors; assays 10x 3' v2 (36,929) and 10x 5' v1 (35,187).
- **Counts.** Census `X["raw"]` of the fetched cells, all genes: 79,742,216 stored values, 0 non-integer
  (share of integers 1.0), maximum 23,207. Counts by the rule.

### Deposited and corrected values

| | Deposited | Corrected (cells selected by id) |
|---|---:|---:|
| **obs/null** | **0.797** (0.79695) | **0.656** (0.65568) |
| **p** (10,000 permutations, seed 42) | **0.116** (0.11589) | **0.024** (0.02420; 241 permuted distances at or below the observed one) |
| **n** (types) | 6 | 6 |
| Cells | 72,116, of which 164 carried the requested label (L4) | 72,116, all carrying the requested label |
| PCA components at 95% variance | 6 | 7 |
| Procrustes distance | 10.845 | 15.502 |
| Null median | 13.608 | 23.643 |
| Scaling | 0.229 | 0.601 |

Cells per type in the corrected run: hepatocyte 56,658; endothelial cell 7,077; CD8-positive, alpha-beta T cell
3,557; CD4-positive, alpha-beta T cell 2,463; macrophage 1,729; B cell 632.

### Marker table for the six centroids

Centroid values (log1p of counts per 10,000). Genes as in L4's check.

**Corrected**

| Type | ALB | APOA1 | CD79A | MS4A1 | CD3E | CD4 | CD8A | PECAM1 | VWF | C1QA | PTPRC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B cell | 3.550 | 2.738 | 1.010 | 0.016 | 0.048 | 0.079 | 0.031 | 0.429 | 0.015 | 0.240 | 0.188 |
| CD4-positive, alpha-beta T cell | 3.402 | 2.442 | 0.017 | 0.025 | 1.325 | 0.168 | 0.397 | 0.049 | 0.007 | 0.213 | 1.065 |
| CD8-positive, alpha-beta T cell | 3.298 | 2.355 | 0.011 | 0.069 | 1.470 | 0.053 | 1.036 | 0.122 | 0.013 | 0.213 | 1.284 |
| endothelial cell | 4.540 | 3.563 | 0.006 | 0.003 | 0.026 | 0.702 | 0.009 | 0.659 | 0.655 | 0.318 | 0.044 |
| hepatocyte | 5.670 | 4.731 | 0.002 | 0.002 | 0.011 | 0.058 | 0.005 | 0.018 | 0.018 | 0.180 | 0.028 |
| macrophage | 3.561 | 2.581 | 0.009 | 0.004 | 0.023 | 0.778 | 0.013 | 0.304 | 0.006 | 3.799 | 0.875 |

**Deposited** (`output/validation/andrews_replication/centroids_andrews_human.csv`)

| Type | ALB | APOA1 | CD79A | MS4A1 | CD3E | CD4 | CD8A | PECAM1 | VWF | C1QA | PTPRC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B cell | 0.482 | 0.232 | 0.105 | 0.041 | 0.115 | 0.117 | 0.042 | 0.163 | 0.074 | 1.287 | 0.322 |
| CD4-positive, alpha-beta T cell | 0.261 | 0.170 | 0.098 | 0.078 | 0.073 | 0.293 | 0.020 | 0.178 | 0.032 | 0.508 | 0.620 |
| CD8-positive, alpha-beta T cell | 0.180 | 0.119 | 0.068 | 0.055 | 0.052 | 0.264 | 0.014 | 0.162 | 0.033 | 0.466 | 0.720 |
| endothelial cell | 0.272 | 0.175 | 0.072 | 0.051 | 0.052 | 0.211 | 0.019 | 0.169 | 0.041 | 0.516 | 0.637 |
| hepatocyte | 0.184 | 0.149 | 0.558 | 0.390 | 0.334 | 0.994 | 0.206 | 0.077 | 0.026 | 0.216 | 0.515 |
| macrophage | 0.000 | 0.013 | 0.062 | 0.066 | 0.053 | 0.370 | 0.009 | 0.151 | 0.018 | 0.310 | 0.771 |

**Tabula Sapiens, the same six types, for reference** (`output/phase2/scaled_35types/centroids_human_35.csv`)

| Type | ALB | APOA1 | CD79A | MS4A1 | CD3E | CD4 | CD8A | PECAM1 | VWF | C1QA | PTPRC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B cell | 0.006 | 0.007 | 2.120 | 2.119 | 0.039 | 0.012 | 0.009 | 0.179 | 0.010 | 0.083 | 2.033 |
| CD4-positive, alpha-beta T cell | 0.006 | 0.024 | 0.078 | 0.053 | 1.607 | 0.451 | 0.125 | 0.079 | 0.019 | 0.064 | 2.688 |
| CD8-positive, alpha-beta T cell | 0.074 | 0.090 | 0.034 | 0.066 | 1.508 | 0.040 | 1.213 | 0.252 | 0.017 | 0.098 | 3.073 |
| endothelial cell | 0.182 | 0.118 | 0.013 | 0.013 | 0.015 | 0.092 | 0.046 | 2.001 | 2.239 | 0.141 | 0.098 |
| hepatocyte | 4.580 | 2.703 | 0.001 | 0.001 | 0.006 | 0.043 | 0.004 | 0.016 | 0.016 | 0.088 | 0.057 |
| macrophage | 0.134 | 0.094 | 0.035 | 0.027 | 0.028 | 0.667 | 0.011 | 0.757 | 0.066 | 2.710 | 1.709 |

### Facts for the adviser (no rule reads them)

1. In the corrected table each type shows its own markers (hepatocyte ALB 5.67; B cell CD79A 1.01; T cells CD3E
   1.33 and 1.47, CD8A 1.04 in the CD8 row; endothelial PECAM1 0.66 and VWF 0.66; macrophage C1QA 3.80).
2. ALB and APOA1 are also high in the five non-hepatocyte corrected centroids (ALB 3.30 to 4.54, APOA1 2.36 to
   3.56). In the Tabula Sapiens centroids of the same types ALB is 0.006 to 0.18. All Andrews cells are liver cells.
3. The hepatocyte centroid is the mean of 56,658 cells. The script defines a cap of 5,000 cells per type
   (`MAX_CELLS_PER_TYPE`, line 79) and never applies it; that is as deposited.
4. With six types the permutation null has at most 720 distinct values; 241 of the 10,000 draws are at or below
   the observed distance.
5. The script's `per_type_ssr_fraction` (line 464) subtracts the aligned mouse points from uncentred human points.
   The JSON gives that quantity as the script computes it and, beside it, the per-type residual norms.

### Verdict

**RV8: gate passed (72,116 of 72,116 cells carry the requested label; 11 of 11 labels equal the stats file). Corrected obs/null 0.656, p = 0.024, n = 6 (deposited 0.797, p = 0.116). Common rules: the corrected value is the value the manuscript reports; p < 0.05, so Andrews replicates; under the third common rule the explanation given for its non-replication is not carried over.**

---

## RV9: the pooled-Census human arm ("HCA"), MCA × HCA, and the within-human control

Script `rv9_hca_mca_rebuild.py`, output `rv9_hca_mca_rebuild.json`, corrected HCA centroids
`rv9_hca_centroids_corrected.csv` (23 types × 16,959 genes). Census 2025-11-08, cellxgene-census 1.17.0.
Run times: selection of the HCA cells 18 min; fetching them 80 min (seven worker processes at most); the Mouse
Cell Atlas 107 s; the Tabula caches 4 min of selection, 15 min of fetching, 30 s of building; `scripts/14` and
`scripts/15` 4 s. Peak memory of a single process 6.9 GiB. The fetch workers together peaked at 11.2 GiB while
they were watched as one group; before that the two groups' own peaks (8.9 and 7.2 GiB) bound the total at 16.1 GiB.

### Rule (quoted from PLAN.md)

> Design.
> 1. Human arm: scripts/13_t1a_hca_download.py as written, with soma_joinid requested and passed as
>    obs_coords, at census_version 2025-11-08 (the deposited run recorded "stable").
>    Gate: every fetched cell carries the requested cell_type. Report cells per type beside
>    data/replication/hca_download_stats.json.
> 2. Mouse arm: scripts/12_t1a_mca_download.py as written, from the GEO file it names.
>    Gate: the parsed matrix is counts by the common rule. If not, stop this item and report.
> 3. The six-type Tabula caches (human_qc, mouse_qc): scripts/01 and scripts/02 as written.
>    Gate: the tracked output/phase2/centroids_human.csv and centroids_mouse.csv are reproduced to
>    1e-5.
> 4. Recompute scripts/14_t1a_replication.py (MCA x HCA) and scripts/15_hca_centroid_comparison.py
>    (HCA against Tabula Sapiens; and the same-types cross-species comparison, whose deposited
>    value 0.317 must be reproduced to 0.001 as a check on step 3).
> Reading rule. The common rules, for MCA x HCA and for the within-human control separately. The
> sentence that contrasts the two (the within-human pair clears its null where MCA x HCA does not)
> stays only if the corrected values still show that contrast; otherwise it is rewritten from them.

### Step 1. Human arm: gate passed

The deposited `download_cell_type()` ran unchanged for each of the 23 types, with the one change made as in RV8
(the obs query also returns `soma_joinid`, and the script's line 253 then passes `soma_joinid` values as
`obs_coords`). 114,260 of 114,260 fetched cells carry the requested `cell_type`.

| Type | Cells matching the query | After the script's filters | Fetched | With the requested label | Stats file | Datasets among the fetched cells | Datasets in the stats file | Donors |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B cell | 538,478 | 311,123 | 5,000 | 5,000 | 5,000 | 81 | 85 | 593 |
| CD4-positive, alpha-beta T cell | 633,359 | 325,633 | 5,000 | 5,000 | 5,000 | 36 | 78 | 592 |
| CD8-positive, alpha-beta T cell | 488,936 | 268,293 | 5,000 | 5,000 | 5,000 | 16 | 69 | 677 |
| T cell | 432,537 | 301,386 | 5,000 | 5,000 | 5,000 | 66 | 90 | 720 |
| basal cell | 244,270 | 159,365 | 5,000 | 5,000 | 5,000 | 17 | 53 | 175 |
| endothelial cell | 450,001 | 216,537 | 5,000 | 5,000 | 5,000 | 124 | 74 | 598 |
| enterocyte of epithelium of large intestine | 6,583 | 2,016 | 2,016 | 2,016 | 2,016 | 1 | 5 | 3 |
| epithelial cell | 662,260 | 351,628 | 5,000 | 5,000 | 5,000 | 15 | 96 | 161 |
| fibroblast | 2,103,552 | 1,115,609 | 5,000 | 5,000 | 5,000 | 81 | 176 | 471 |
| granulocyte | 4,269 | 539 | 539 | 539 | 539 | 8 | 3 | 29 |
| hematopoietic precursor cell | 250,317 | 246,618 | 5,000 | 5,000 | 5,000 | 9 | 73 | 177 |
| hepatocyte | 44,544 | 15,358 | 15,358 | 15,358 | 15,358 | 5 | 8 | 39 |
| luminal epithelial cell of mammary gland | 172,975 | 151,997 | 5,000 | 5,000 | 5,000 | 3 | 55 | 171 |
| macrophage | 825,160 | 412,676 | 5,000 | 5,000 | 5,000 | 57 | 116 | 477 |
| mesenchymal stem cell | 65,326 | 14,404 | 5,000 | 5,000 | 5,000 | 4 | 11 | 32 |
| monocyte | 224,243 | 116,696 | 5,000 | 5,000 | 5,000 | 37 | 39 | 439 |
| myeloid dendritic cell | 5,527 | 1,347 | 1,347 | 1,347 | 1,347 | 5 | 5 | 113 |
| natural killer cell | 727,436 | 527,672 | 5,000 | 5,000 | 5,000 | 79 | 133 | 1,335 |
| neutrophil | 122,079 | 35,992 | 5,000 | 5,000 | 5,000 | 20 | 17 | 142 |
| pancreatic acinar cell | 80,164 | 67,206 | 5,000 | 5,000 | 5,000 | 4 | 30 | 35 |
| pancreatic ductal cell | 44,958 | 25,634 | 5,000 | 5,000 | 5,000 | 5 | 11 | 42 |
| smooth muscle cell | 149,741 | 61,923 | 5,000 | 5,000 | 5,000 | 32 | 33 | 307 |
| stromal cell | 488,551 | 133,275 | 5,000 | 5,000 | 5,000 | 9 | 51 | 68 |
| **Total** | | | **114,260** | **114,260** | **114,260** | | | |

- **Cells per type equal `hca_download_stats.json` in all 23 types** (114,260 in total, 23 types, 35 Tabula
  Sapiens datasets excluded, as the stats file records). The dataset counts differ because the stats file counted
  the datasets of the cells at the row positions (L4); the counts here are those of the intended cells and agree
  with L4's three (B cell 81, endothelial cell 124, hepatocyte 5).
- In all 23 obs queries the default index is 0 to n−1 and in no row does the row position equal the
  `soma_joinid`. In all 23 fetches the cells returned are exactly the cells requested, in order. No cell was
  fetched under two labels. Every cell is primary data and none is from a Tabula Sapiens dataset.
- **Counts.** Census `X["raw"]` of the fetched cells, all genes: 187,573,550 stored values, 0 non-integer,
  maximum 378,758. Counts by the rule.
- Markers of the corrected HCA centroids, the six types of the within-human control (log1p of counts per
  10,000):

| Type | ALB | APOA1 | CD79A | MS4A1 | CD3E | CD4 | CD8A | PECAM1 | VWF | C1QA | PTPRC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B cell | 0.034 | 0.032 | 1.944 | 2.564 | 0.055 | 0.021 | 0.019 | 0.137 | 0.009 | 0.019 | 1.888 |
| CD4-positive, alpha-beta T cell | 0.025 | 0.024 | 0.073 | 0.045 | 1.532 | 0.256 | 0.091 | 0.029 | 0.001 | 0.016 | 1.915 |
| CD8-positive, alpha-beta T cell | 0.048 | 0.053 | 0.057 | 0.049 | 2.034 | 0.037 | 1.245 | 0.163 | 0.001 | 0.016 | 2.267 |
| endothelial cell | 0.029 | 0.017 | 0.005 | 0.004 | 0.007 | 0.036 | 0.007 | 1.616 | 1.691 | 0.074 | 0.054 |
| hepatocyte | 4.440 | 2.770 | 0.002 | 0.002 | 0.012 | 0.051 | 0.008 | 0.028 | 0.048 | 0.146 | 0.057 |
| macrophage | 0.045 | 0.024 | 0.027 | 0.004 | 0.009 | 0.459 | 0.004 | 0.609 | 0.039 | 1.835 | 1.286 |

### Step 2. Mouse arm: gate passed

`GSE108097_MCA_Figure2_BatchRemoved_dge.txt.tar.gz` from the URL the script names (64,141,421 bytes) and
`MCA_CellAssignments.csv` of FigShare dataset 5435866 (40,592,809 bytes; md5 equal to the FigShare record's).
URLs and sha256 are in the JSON. The text file holds 25,133 genes × 61,637 cells.

| Matrix | Values tested | Non-zero | Non-integer | Share of integers | Maximum | Counts by the rule |
|---|---:|---:|---:|---:|---:|---|
| Every value of the text file | 1,549,122,721 | 49,485,077 | 0 | 1.0 | 581 | yes |
| **The parsed matrix** (the 23,765 cells × 14,819 ortholog genes the script keeps) | 352,173,535 | 15,198,057 | 0 | 1.0 | 504 | **yes** |

The deposited functions then ran unchanged. The rebuilt arm has 22,002 cells in 17 types, with the same cells
per type, the same six excluded types and the same CD4 rescue counts (136 CD4, 713 CD8, 157 ambiguous, 978
neither) as the tracked `mca_download_stats.json`. Median count total per cell over the kept genes: 825.

### Step 3. The six-type Tabula caches: gate passed

| | Human (Tabula Sapiens) | Mouse (Tabula Muris Senis) |
|---|---:|---:|
| Datasets of the collection | 35 | 42 |
| Cells matching the script's filter | 398,091 | 68,554 |
| Selected (at most 2,000 per type, seed 42) | 12,000 | 11,661 |
| Raw counts: non-integer stored values / maximum | 0 / 928,762 | 0 / 1,084,135 |
| Genes after the ortholog alignment | 16,959 | 16,959 |
| Cells after the QC of `scripts/02` | 12,000 | 11,661 |
| **Largest difference from the tracked centroid table** | **0.0** (`centroids_human.csv`) | **0.0** (`centroids_mouse.csv`) |

Both tracked tables are reproduced exactly (tolerance 1e-5). The 16,959 genes of the rebuilt caches are the genes
of the deposited tables, in the same order: the gene list RV8 and RV9 took from the deposited tables is confirmed.

### Step 4. `scripts/14` and `scripts/15` on the rebuilt data

Both `main()` functions ran unchanged, reading the rebuilt arms.

**Check on step 3: passed.** The same-types cross-species comparison (Tabula Sapiens against Tabula Muris Senis,
six types) gives obs/null 0.31656, p = 0.0023; deposited 0.31656, p = 0.0023 (difference 9.7e-07, tolerance 0.001).

**MCA × HCA** (`scripts/14`):

| | Deposited | Corrected |
|---|---:|---:|
| **obs/null** | **1.003** (1.00305) | **0.733** (0.73266) |
| **p** (10,000 permutations, seed 42) | **0.542** | **1.0e-04 (floor; no permuted distance at or below the observed one)** |
| n (types) | 17 | 17 (the same) |
| Human cells of the 17 types | of 114,260 fetched, the cells at the row positions | 5,000 per type (enterocyte 2,016; myeloid dendritic cell 1,347) |
| PCA components at 95% variance | 14 | 21 |
| Procrustes distance | 32.823 | 41.204 |
| Null median | 32.723 | 56.238 |
| Scaling | 0.267 | 1.142 |
| Ranking correlation with the 35-type primary, as the script computes it | ρ = 0.120 (p = 0.646) | ρ = 0.463 (p = 0.061) |

**Within-human control, HCA against Tabula Sapiens** (`scripts/15`, comparison A; six types):

| | Deposited | Corrected |
|---|---:|---:|
| **obs/null** | **0.728** (0.72807) | **0.275** (0.27480) |
| **p** (10,000 permutations, seed 42) | **0.003** | **1.0e-04 (floor; no permuted distance at or below the observed one)** |
| n (types) | 6 | 6 |
| PCA components at 95% variance | 6 | 6 |
| Procrustes distance | 14.317 | 10.477 |
| Null median | 19.664 | 38.128 |
| Scaling | 0.300 | 0.948 |

Per-type residuals, MCA × HCA:

| Type | MCA cells | HCA cells | Deposited residual | Corrected residual |
|---|---:|---:|---:|---:|
| B cell | 2,047 | 5,000 | 3.884 | 8.988 |
| CD8-positive, alpha-beta T cell | 1,019 | 5,000 | 3.422 | 7.171 |
| endothelial cell | 1,464 | 5,000 | 4.632 | 8.908 |
| enterocyte of epithelium of large intestine | 713 | 2,016 | 13.875 | 12.193 |
| epithelial cell | 1,248 | 5,000 | 7.282 | 15.313 |
| hematopoietic precursor cell | 1,022 | 5,000 | 4.179 | 14.936 |
| luminal epithelial cell of mammary gland | 794 | 5,000 | 3.228 | 11.915 |
| macrophage | 2,405 | 5,000 | 7.081 | 6.410 |
| mesenchymal stem cell | 1,677 | 5,000 | 6.692 | 8.121 |
| monocyte | 323 | 5,000 | 5.273 | 6.757 |
| myeloid dendritic cell | 903 | 1,347 | 16.271 | 7.608 |
| natural killer cell | 329 | 5,000 | 6.471 | 5.677 |
| neutrophil | 1,128 | 5,000 | 10.026 | 10.592 |
| pancreatic acinar cell | 272 | 5,000 | 4.833 | 12.939 |
| pancreatic ductal cell | 236 | 5,000 | 13.173 | 11.723 |
| smooth muscle cell | 278 | 5,000 | 3.721 | 5.327 |
| stromal cell | 6,144 | 5,000 | 3.888 | 7.051 |

Per-type residuals, within-human control:

| Type | Deposited residual | Corrected residual |
|---|---:|---:|
| B cell | 4.672 | 4.092 |
| CD4-positive, alpha-beta T cell | 4.304 | 3.792 |
| CD8-positive, alpha-beta T cell | 3.602 | 4.805 |
| endothelial cell | 6.273 | 5.522 |
| hepatocyte | 9.024 | 4.324 |
| macrophage | 5.555 | 2.526 |

### Facts for the adviser (no rule reads them)

1. The mouse arm did not change: it is the deposited arm, cell for cell by count, and it is counts. Only the
   human arm changed in MCA × HCA.
2. `scripts/15` prints its own verdict from its own thresholds (obs/null below 0.80 and p below 0.05): on the
   corrected data it prints "A_SUPPORTED", as it did on the deposited data.
3. With six types the control's null has 720 distinct values; none of the 10,000 draws is at or below the
   observed distance.
4. The deposited residuals in the two tables above are residuals of the cells at the row positions; they are
   shown only for the side-by-side.

### Verdict

**RV9, gates: all three passed (step 1: 114,260 of 114,260 cells carry the requested label; step 2: the parsed Mouse Cell Atlas matrix is counts; step 3: both tracked Tabula centroid tables reproduced, largest difference 0.0), and the step 4 check reproduces 0.317.**

**RV9, MCA × HCA: corrected obs/null 0.733, p = 1.0e-04 (the permutation floor), n = 17 (deposited 1.003, p = 0.542). Common rules: the corrected value is the value the manuscript reports; p < 0.05, so MCA × HCA replicates; under the third common rule the explanation given for its non-replication (low sensitivity of microwell-seq) is not carried over.**

**RV9, within-human control: corrected obs/null 0.275, p = 1.0e-04 (the permutation floor), n = 6 (deposited 0.728, p = 0.003). Common rules: the corrected value is the value the manuscript reports; p < 0.05, so the within-human pair clears its null.**

**RV9, the contrast sentence: the corrected values no longer show the contrast (both pairs clear their nulls), so the sentence is rewritten from them.**

---

## RV11: mouse lemur

Script `rv11_mouse_lemur_rebuild.py`, output `rv11_mouse_lemur_rebuild.json`, corrected centroids
`rv11_mouse_lemur_centroids_corrected.csv` (15 types × 13,796 genes). Run time 22 s, peak memory 2.25 GiB.

### Rule (quoted from PLAN.md)

> Design.
> 1. Download the file analysis/mouse_lemur/01_run_pipeline.py names. By content: what X holds,
>    and whether a raw matrix exists and holds counts.
> 2. Reproduction. With the script's own selection, apply each of its three treatments to X in
>    turn. The one that gives obs/null within 0.001 of 0.346 is the treatment the deposited run
>    used.
> 3. Corrected run. Counts (the raw matrix if X is not counts), the script's selection, one
>    normalization over the script's ortholog set; obs/null, p, per-type residuals. Save the
>    centroids.
> Reading rule. If the deposited treatment was "normalize and log" applied to counts, the deposited
> value stands and the text is unchanged. Otherwise the common rules, with the corrected value.

### Step 1. The file, and what it holds

- **Which file.** The script names a local path (`data/mouse_lemur/tabula_microcebus_LCA_complete.h5ad`). The
  tracked `data/replication/tabula_microcebus_metadata.csv` gives the Discover dataset (`a392ab34-…`) and the
  download date, 2026-04-05. Discover lists two versions of that dataset: `49f31029-…`, published 2025-11-11
  (1,655,525,193 bytes), and `ada2175b-…`, published 2026-06-11 (1,661,231,325 bytes). The version current on
  the download date was fetched. Its size is the 1.54 GB (GiB) that `analysis/mouse_lemur/feasibility_check.md`
  records.
- URL `https://datasets.cellxgene.cziscience.com/49f31029-ba87-4a53-a92f-acd7fdc2336a.h5ad`, 1,655,525,193
  bytes, sha256 `2cde6a80757a5efffce585a96d3b4d1a4c6f343758eadbb0097aa43614defa4e`.

Every stored value of both matrices was tested (244,081 cells × 16,400 genes; 316,982,130 stored values each).

| Matrix | Storage | Non-integer stored values | Share of integers | Maximum | Counts by the rule |
|---|---|---:|---:|---:|---|
| `X` | sparse, float32 | 316,982,129 | 3.2e-09 | 9.143 | **no** |
| `raw.X` | sparse, float32 | 0 | 1.0 | 8,422,696 | **yes** |

- **A raw matrix exists and holds counts.** It has the same genes in the same order as `X`.
- **What `X` holds.** On 2,000 sampled cells `X` and `raw.X` have the same non-zero pattern, and within each
  cell expm1(`X`) divided by the count is one constant (largest relative spread 6.9e-07). So
  `X` = log1p(count × a per-cell factor). The factor times the cell's count total over the file's 16,400 genes
  is 1,615 to 9,789 (median 8,995), not 10,000: `X` differs from log1p of counts per 10,000 over the file's
  genes by up to 1.81. Those sums are what a normalization to 10,000 over more genes than the file keeps would
  give; the file does not say how `X` was made.

### Step 2. Which treatment the deposited run used

The script's selection is reproduced: 10x 3' v2 only (231,752 of 244,081 cells), the 15 types, at most 2,000
cells per type with `default_rng(42)`: 24,917 cells from 4 donors, with the same cells per type as the
deposited `centroid_cell_counts.csv`, and 13,796 ortholog genes, the deposited gene space.

| Treatment applied to `X` | obs/null | Difference from the deposited 0.34626 | p | Largest difference in a per-type residual | Within 0.001 |
|---|---:|---:|---:|---:|---|
| normalize to 10,000, then log1p (the script's branch for a maximum above 50) | 0.3640 | 0.0177 | 1.0e-04 | 4.4 | no |
| log1p only (maximum above 15) | 0.4423 | 0.0961 | 1.0e-04 | 5.4 | no |
| **nothing** (maximum 15 or below) | **0.3463** | **0.0000** | 1.0e-04 | 4.4e-14 | **yes** |

- Exactly one treatment reproduces the deposit: **nothing**. It reproduces obs/null to 1e-15 and every
  per-type residual to 4e-14, so the deposited run read this file's `X` as it is.
- The script's own test gives the same answer on this file: the largest value among the first 100 selected
  cells is 5.758, which takes its third branch ("already log-normalized. No transformation needed").

### Step 3. Corrected run

Counts from `raw.X` (the selected cells × the 13,796 ortholog genes: 21,240,799 stored values, 0 non-integer,
maximum 7,949; counts by the rule), the script's selection, `normalize_total(1e4)` over the 13,796 genes and
`log1p`, once. Median count total per cell over those genes: 1,473.

| | Deposited (`X` as it is) | Corrected (counts, normalized once) |
|---|---:|---:|
| **obs/null** | **0.346** (0.34626) | **0.344** (0.34448) |
| **p** (10,000 permutations, seed 42) | 1.0e-04 (floor) | **1.0e-04 (floor; no permuted distance at or below the observed one)** |
| n (types) | 15 | 15 |
| Cells | 24,917 | 24,917 (the same cells) |
| Genes | 13,796 | 13,796 |
| PCA components at 95% variance | 15 | 16 |
| Procrustes distance | 21.765 | 21.349 |
| Null median | 62.858 | 61.976 |
| Ranking correlation with the 35-type primary, as the script computes it | ρ = 0.157 (p = 0.576) | ρ = 0.318 (p = 0.248) |

Per-type residuals (rank 1 = largest):

| Type | Cells | Deposited residual | Corrected residual | Difference | Rank deposited | Rank corrected |
|---|---:|---:|---:|---:|---:|---:|
| B cell | 2,000 | 6.221 | 5.443 | -0.778 | 4 | 7 |
| CD4-positive, alpha-beta T cell | 2,000 | 5.160 | 5.191 | +0.030 | 8 | 9 |
| CD8-positive, alpha-beta T cell | 2,000 | 2.958 | 3.288 | +0.331 | 13 | 13 |
| T cell | 2,000 | 9.844 | 9.542 | -0.302 | 1 | 1 |
| endothelial cell | 878 | 9.235 | 6.986 | -2.249 | 2 | 2 |
| enterocyte of epithelium of large intestine | 633 | 4.899 | 6.002 | +1.103 | 9 | 5 |
| fibroblast | 2,000 | 2.365 | 2.428 | +0.063 | 15 | 15 |
| macrophage | 2,000 | 3.605 | 3.263 | -0.342 | 12 | 14 |
| mature NK T cell | 1,826 | 3.962 | 3.521 | -0.441 | 10 | 12 |
| mesenchymal stem cell | 546 | 5.496 | 5.929 | +0.433 | 6 | 6 |
| monocyte | 2,000 | 6.538 | 6.209 | -0.329 | 3 | 4 |
| natural killer cell | 2,000 | 5.325 | 4.611 | -0.714 | 7 | 10 |
| neutrophil | 2,000 | 5.877 | 6.799 | +0.922 | 5 | 3 |
| pancreatic acinar cell | 1,034 | 3.960 | 3.762 | -0.198 | 11 | 11 |
| plasma cell | 2,000 | 2.762 | 5.315 | +2.554 | 14 | 8 |

All 15 residuals changed; 9 of the 15 ranks changed. The largest changes are plasma cell (+2.55) and
endothelial cell (−2.25). The Spearman correlation between the deposited and the corrected residuals is 0.85.
So RV13 runs.

### Verdict

**RV11: the deposited run applied no transformation (the script's third branch) to `X`, which is not counts; `raw.X` exists and is counts. Second branch of the rule: the common rules apply to the corrected value. Corrected obs/null 0.344, p = 1.0e-04 (the permutation floor), n = 15 (deposited 0.346, same p): the corrected value is the value the manuscript reports, and mouse lemur replicates.**

---

## RV12: PanSci

Script `rv12_pansci_counts_check.py`, output `rv12_pansci_counts_check.json`. Run times: reading the three
matrices 139 s, 119 s and 63 s; the script's `main()` 29 s. Peak memory 7.9 GiB.

### Rule (quoted from PLAN.md)

> Design. Download the files scripts/pansci_replication.py reads. If they total more than 30 GB,
> stop and report the sizes. Test them for counts by the common rule. Rebuild the 16 centroids by
> the script as written.
> Gate. The matrices are counts, and the tracked data/centroids/pansci_16type_centroids.csv is
> reproduced to 1e-4.
> Reading rule. Gate passed: the PanSci values stand as reported. Gate failed: stop and report; no
> PanSci value is recomputed in this brief.

### The files

The script reads `<tissue>_genecount.mtx.gz`, `<tissue>_df_cell.csv.gz` and `<tissue>_df_gene.csv.gz` for lung,
liver and colon. GEO series GSE247719 holds them as the supplementary files of samples GSM7899265 (lung),
GSM7899274 (liver) and GSM7899311 (colon). Sizes as GEO lists them: **13,473,282,008 bytes in total, under the
30 GB limit**; the downloaded sizes equal the listing in all nine files. URLs and sha256 are in the JSON.

| Tissue | Matrix file | Bytes | Genes × nuclei | Stored values | Nuclei WT, 06_months |
|---|---|---:|---|---:|---:|
| lung | `GSM7899265_PanSci_lung_genecount.mtx.gz` | 5,860,299,236 | 55,416 × 2,544,936 | 1,520,370,162 | 442,657 |
| liver | `GSM7899274_PanSci_liver_genecount.mtx.gz` | 4,685,776,376 | 55,416 × 1,902,395 | 1,236,865,840 | 386,346 |
| colon | `GSM7899311_PanSci_colon_genecount.mtx.gz` | 2,771,158,878 | 55,416 × 1,300,240 | 740,942,051 | 223,475 |

### Gate, condition 1: the matrices are counts

Every stored value of the three matrices was tested, 3,498,178,053 values, and separately the values of the
nuclei the script goes on to use (genotype WT, age group 06_months).

| Tissue | Whole matrix: non-integer values | Share of integers | Maximum | Rows used: stored values | Non-integer | Maximum | Counts by the rule |
|---|---:|---:|---:|---:|---:|---:|---|
| lung | 0 | 1.0 | 91,509 | 242,558,935 | 0 | 89,400 | **yes** |
| liver | 0 | 1.0 | 138,870 | 232,414,892 | 0 | 25,258 | **yes** |
| colon | 0 | 1.0 | 180,818 | 119,894,616 | 0 | 119,553 | **yes** |

The MatrixMarket header of each file declares the field "real"; the values are whole numbers throughout. No
coordinate is repeated among the entries kept.

### Gate, condition 2: the tracked centroids are reproduced

The script's `main()` ran unchanged (see the notes for how its matrix loader was replaced within the memory
rule, and how its one relative output path was kept off the tracked file). As the brief notes, it normalizes
over all 55,416 genes before the ortholog restriction; that is kept.

| | Value |
|---|---|
| Rebuilt table | 16 types × 16,959 genes, the same types and genes in the same order |
| Largest absolute difference from `data/centroids/pansci_16type_centroids.csv` | **0.0** (tolerance 1e-4) |
| sha256 of the rebuilt file and of the tracked file | both `b34a8908e447a63f255715c5b91c3b797ee4a8fb1add5ff5879c34e0c4f56e2b` |

The rebuilt file is byte-identical to the tracked one. The other values of that run, beside the deposited ones:

| | This run | Deposited |
|---|---:|---:|
| obs/null | 0.55186 | 0.55186 |
| p | 1.0e-04 (floor) | 1.0e-04 (floor) |
| Types | 16 | 16 |
| Ranking correlation with the primary (as the script computes it) | 0.194 | 0.194 |
| Median genes per nucleus | 502 | 502 |
| Cell-count audit (cells per type and tissue) | identical | |
| Largest difference in a per-type residual | 2.5e-14 | |

Nuclei after the script's QC (at least 200 genes, at most 20% mitochondrial): lung 406,537 of 442,657; liver
350,468 of 386,346; colon 180,725 of 223,475.

### Verdict

**RV12: gate passed. The three matrices are counts (3,498,178,053 stored values, none non-integer), and the tracked `pansci_16type_centroids.csv` is reproduced exactly (largest difference 0.0; the rebuilt file is byte-identical). First branch of the rule: the PanSci values stand as reported.**

---

## RV10: pan-Census from raw counts

Script `rv10_pan_census_rebuild.py`, output `rv10_pan_census_rebuild.json`, corrected centroids
`rv10_pan_census_centroids_human_corrected.csv` and `rv10_pan_census_centroids_mouse_corrected.csv` (22 types ×
12,816 genes each). Run times: inspection 98 s (three processes), selection 17 s, reading the selected rows 60 s,
analysis 28 s. Peak memory 5.4 GiB (analysis); the worker processes together stayed under 3.7 GiB.

### Rule (quoted from PLAN.md)

> Design.
> 1. Download the 15 files of data/replication/pan_census_manifest.csv. For each: size, and by
>    content what X holds and whether a raw matrix exists and holds counts.
> 2. Reproduction. Run the deposited selection and normalization (02_run_replication.py, on X as
>    it comes) for two file sets: all 15, and the files at or under the downloader's 5 GB limit. A
>    set reproduces the deposit if it gives 41,857 human and 41,226 mouse cells, 22 types, and
>    obs/null within 0.001 of 0.811.
> 3. Corrected run. The same cells as the reproducing set, with counts taken from the raw matrix
>    wherever X is not counts, normalized once. If no set reproduces, use all 15 files and label the
>    result a rebuild, not a correction of the same cells. Save the 22 centroids in gene space.
> 4. From the corrected centroids: obs/null and p; per-type residuals; the ranking correlation
>    with the primary at matched n, as V8 computes it; the alternative measures, as 1b computes
>    them, with intervals. State the gene space used.
> Reading rules.
> - Replication: the common rules.
> - Ranking correlation: the corrected matched-n rho and its interval replace the pan-Census value.
>   The statement that every cross-atlas interval includes zero stays only if this interval does;
>   otherwise the text names pan-Census as the exception.
> - Alternative measures: the pan-Census column of the comparison table is filled with these
>   values. A measure is said to reproduce "on all four pairs" only if its interval excludes zero
>   on all four; otherwise the text gives the count.

### Step 1. The 15 files, by content

All 15 were downloaded from the URLs in the manifest (the dataset versions it names), 37,138,337,516 bytes in
total; each URL, size and sha256 is in the JSON (`downloads`). Every stored value of every matrix was tested:
7,641,032,119 values of `X` and 7,628,583,405 of `raw.X`.

| Read order | Dataset (id) | Size, GB | Above 5 GB | Cells × genes | `X`: share of integers | `X`: maximum | What `X` holds | `raw.X`: share of integers | `raw.X`: maximum | Counts taken from |
|---|---|---:|---|---|---:|---:|---|---:|---:|---|
| mouse 1 | Mouse -- all cells (`7b6bab5a`) | 2.28 | no | 194,315 × 22,728 | 1.6e-07 | 16.733 | log2(1 + count × per-cell factor), target 8,949 | 1.0 | 43,584 | `raw.X` |
| mouse 2 | A scRNA-seq atlas of immune cells at the CNS borders (`58b01044`) | 1.05 | no | 130,908 × 25,069 | 0 | 8.826 | ln(1 + count × per-cell factor), target 9,856 | 1.0 | 11,542 | `raw.X` |
| mouse 3 | mouse_limb_scRNAseq (`4c4cfb38`) | 3.58 | no | 215,067 × 24,406 | 1.4e-09 | 8.821 | ln(1 + count × per-cell factor), target 9,994 | 1.0 | 21,283 | `raw.X` |
| mouse 4 | A Single-Cell Atlas of Mouse White Adipose Tissue (`a2da8d7b`) | 1.45 | no | 197,721 × 24,551 | 0 | 8.783 | ln(1 + count × per-cell factor), target 9,905 | 1.0 | 7,775 | `raw.X` |
| mouse 5 | Mouse perinatal heart maturation scRNA-seq (`731e0ae7`) | 0.32 | no | 49,769 × 22,965 | 0 | 7.588 | ln(1 + count × per-cell factor), target 9,992 | 1.0 | 822 | `raw.X` |
| mouse 6 | Developmental single-cell atlas of the murine lung (`047d57f2`) | 0.74 | no | 67,794 × 22,073 | 4.6e-06 | 12.646 | log2(1 + count × per-cell factor), target 9,979 | 1.0 | 13,859 | `raw.X` |
| mouse 7 | Time-resolved single-cell analysis of Brca1 associated mammary tumourigenesis… (`6c6b4c47`) | 2.00 | no | 197,896 × 21,205 | 0 | 13.213 | log2(1 + count × per-cell factor), target 4,506 | 1.0 | 5,286 | `raw.X` |
| mouse 8 | Mouse pancreatic islet scRNA-seq atlas… (`49e4ffcc`) | 4.07 | no | 301,796 × 30,849 | 0 | 12.182 | ln(1 + count × per-cell factor), target 15,014 | 1.0 | 102,214 | `raw.X` |
| mouse 9 | Multi-omic and spatial analysis of mouse kidneys… (`25818bf7`) | 1.56 | no | 203,139 × 31,671 | 0 | 8.321 | ln(1 + count × per-cell factor), target 9,919 | 1.0 | 2,315 | `raw.X` |
| human 1 | Construction of a human cell landscape at single-cell level (`2adb1f8a`) | 1.40 | no | 599,926 × 26,069 | 0 | 8.686 | ln(1 + count × per-cell factor), target 9,973 | 1.0 | 513 | `raw.X` |
| human 2 | A Unique Cellular Organization of Human Distal Airways… (`b61a921b`) | 1.23 | no | 115,788 × 35,468 | 0 | 8.138 | ln(1 + count × per-cell factor), target 4,034 | 1.0 | 34,567 | `raw.X` |
| human 3 | Full dataset of single-cell RNA-seq profiles from 9 developmental tissues… (`fd072bc3`) | 9.67 | **yes** | 908,046 × 32,383 | 2.0e-08 | 11.263 | ln(1 + count × per-cell factor), target 99,950 | 1.0 | 21,842 | `raw.X` |
| human 4 | Multiomics single-cell analysis of human pancreatic islets… (`37b21763`) | 0.85 | no | 69,645 × 25,629 | 6.4e-08 | 9.042 | ln(1 + count × per-cell factor), target 9,991 | 1.0 | 56,505 | `raw.X` |
| human 5 | Adult duodenum (`ee195b7d`) | 0.04 | no | 5,200 × 30,172 | 1.0 | 28,005 | counts | no raw matrix | | `X` |
| human 6 | DCM/ACM heart cell atlas: All cells (`65badd7a`) | 6.89 | **yes** | 881,081 × 32,383 | 7.4e-10 | 8.956 | ln(1 + count × per-cell factor), target 9,958 | 1.0 | 8,499 | `raw.X` |

- **`X` is counts in 1 of the 15 files and not counts in 14. A raw matrix exists in those 14 and is counts in
  all 14** (no non-integer value in any). This is what the curation records said (L4, check c), now by content.
- **What `X` holds** was read from 1,000 sampled cells per file: within a cell, the back-transformed `X` divided
  by the count is one constant (relative spread below 1e-06 in every sampled cell) in natural log for 11 files
  and in log base 2 for three (`7b6bab5a`, `047d57f2`, `6c6b4c47`). "Target" is the median over cells of that
  constant times the cell's count total: between 9,856 and 9,994 in nine files; 4,034, 4,506, 8,949, 15,014 and
  99,950 in the other five.
- In all 14 files `raw.X` has the same genes in the same order as `X`. Two files mark genes as filtered in `X`
  (`58b01044`: 4,774; `49e4ffcc`: 693).
- "Human cell landscape" holds 599,926 cells; the manifest says 598,266 (L4 noted the record's count).

### Step 2. Which file set reproduces the deposit

"At or under 5 GB" is the downloader's own test (`size_bytes / 1e9 > 5` skips): it leaves out `fd072bc3` and
`65badd7a`. The deposited selection and normalization, on `X` as it comes:

| File set | Files | Human cells | Mouse cells | Types | Genes | obs/null | p | Reproduces |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Deposited | | 41,857 | 41,226 | 22 | 12,816 | 0.81127 | 1.0e-04 (floor) | |
| **All 15** | 15 | **41,857** | **41,226** | **22** | 12,816 | **0.81127** | 1.0e-04 (floor) | **yes** |
| At or under 5 GB | 13 | 36,222 | 35,226 | 19 | 12,816 | 0.82003 | 2.0e-04 | no |

- **The set of all 15 files reproduces the deposit**: the same cell counts and types, obs/null equal to 1e-16
  and every per-type residual to 3e-14. The deposited run therefore read all 15 files, the two above 5 GB
  included, and normalized `X` as it came. The downloader's 5 GB limit did not operate.
- In that run the human matrix entering `normalize_total` held 1.2% integer values (the duodenum file's
  counts) and the mouse matrix almost none (a share of 2.6e-08); the largest mouse value was 11.99. The other
  14 files' values were log-transformed already and were normalized and log-transformed a second time.
- The 5 GB set loses three types besides pancreatic acinar cell: fibroblast of cardiac tissue (human cells
  only in `65badd7a`), granulocyte and hepatocyte (human cells only in `fd072bc3`).

Cells contributed by each file ("after the type filter" = after the types with fewer than 200 cells in either
species are dropped):

| Read order | File | All 15: matching cells | All 15: selected | All 15: after the type filter | At or under 5 GB: selected | At or under 5 GB: after the type filter |
|---|---|---:|---:|---:|---:|---:|
| mouse 1 | `7b6bab5a` | 72,000 | 17,297 | 17,297 | 17,297 | 13,297 |
| mouse 2 | `58b01044` | 122,618 | 9,500 | 9,500 | 9,500 | 9,500 |
| mouse 3 | `4c4cfb38` | 22,744 | 4,360 | 4,360 | 4,360 | 4,360 |
| mouse 4 | `a2da8d7b` | 78,370 | 1,546 | 1,546 | 1,546 | 1,546 |
| mouse 5 | `731e0ae7` | 16,463 | 2,000 | 2,000 | 2,000 | 0 |
| mouse 6 | `047d57f2` | 16,928 | 2,000 | 2,000 | 2,000 | 2,000 |
| mouse 7 | `6c6b4c47` | 26,880 | 1,711 | 1,711 | 1,711 | 1,711 |
| mouse 8 | `49e4ffcc` | 6,471 | 2,071 | 2,000 | 2,071 | 2,000 |
| mouse 9 | `25818bf7` | 61,028 | 812 | 812 | 812 | 812 |
| human 1 | `2adb1f8a` | 392,786 | 26,000 | 26,000 | 26,000 | 26,000 |
| human 2 | `b61a921b` | 38,060 | 8,000 | 8,000 | 8,000 | 8,000 |
| human 3 | `fd072bc3` | 346,732 | 3,635 | 3,635 | absent | absent |
| human 4 | `37b21763` | 21,073 | 4,000 | 2,000 | 4,000 | 2,000 |
| human 5 | `ee195b7d` | 1,595 | 222 | 222 | 222 | 222 |
| human 6 | `65badd7a` | 18,929 | 2,000 | 2,000 | absent | absent |

The mouse selection is the same in both sets (no mouse file is above 5 GB).

### Step 3. Corrected run: a correction of the same cells

The same 41,857 human and 41,226 mouse cells as the reproducing set, with counts from `raw.X` for the 14 files
whose `X` is not counts and from `X` for the duodenum file, normalized to 10,000 and log1p-transformed once.
Both matrices entering the normalization are all integers (human maximum 11,640; mouse 10,210).

| | Deposited | Corrected (counts, normalized once) |
|---|---:|---:|
| **obs/null** | **0.811** (0.81127) | **0.812** (0.81185) |
| **p** (10,000 permutations, seed 42) | 1.0e-04 (floor) | **1.0e-04 (floor; no permuted distance at or below the observed one)** |
| Types | 22 | 22 (the same) |
| Cells, human / mouse | 41,857 / 41,226 | 41,857 / 41,226 (the same cells) |
| Genes (shared orthologs) | 12,816 | 12,816 |
| PCA components at 95% variance | 23 (from the reproduction; the deposited file does not record it) | 23 |
| Procrustes distance | 60.143 | 58.272 |
| Null median | 74.134 | 71.776 |

Per-type residuals (rank 1 = largest):

| Type | Human cells | Mouse cells | Deposited | Corrected | Difference | Rank deposited | Rank corrected |
|---|---:|---:|---:|---:|---:|---:|---:|
| B cell | 2,000 | 2,000 | 9.532 | 8.493 | -1.039 | 12 | 17 |
| CD4-positive, alpha-beta T cell | 2,000 | 2,000 | 11.637 | 12.145 | +0.507 | 9 | 8 |
| CD8-positive, alpha-beta T cell | 2,000 | 2,000 | 11.409 | 12.392 | +0.983 | 10 | 7 |
| T cell | 2,000 | 2,000 | 11.169 | 10.229 | -0.940 | 11 | 11 |
| basal cell | 2,000 | 2,000 | 6.210 | 5.997 | -0.213 | 22 | 22 |
| endothelial cell | 2,000 | 2,000 | 8.709 | 8.541 | -0.168 | 17 | 15 |
| epithelial cell | 2,000 | 2,000 | 9.284 | 9.101 | -0.184 | 13 | 13 |
| fibroblast | 2,000 | 2,000 | 9.041 | 8.887 | -0.154 | 15 | 14 |
| fibroblast of cardiac tissue | 2,000 | 2,000 | 25.401 | 27.121 | +1.719 | 1 | 1 |
| granulocyte | 1,635 | 2,000 | 15.464 | 12.461 | -3.002 | 6 | 6 |
| hepatocyte | 2,000 | 2,000 | 16.218 | 12.103 | -4.115 | 5 | 9 |
| macrophage | 2,000 | 2,000 | 7.552 | 7.925 | +0.373 | 20 | 19 |
| mature NK T cell | 2,000 | 739 | 17.258 | 18.192 | +0.934 | 4 | 2 |
| mesenchymal stem cell | 2,000 | 2,000 | 9.169 | 8.524 | -0.645 | 14 | 16 |
| monocyte | 2,000 | 2,000 | 8.196 | 8.125 | -0.071 | 18 | 18 |
| myeloid leukocyte | 222 | 1,255 | 14.706 | 15.566 | +0.860 | 7 | 4 |
| natural killer cell | 2,000 | 2,000 | 8.731 | 9.693 | +0.963 | 16 | 12 |
| neutrophil | 2,000 | 2,000 | 18.500 | 17.106 | -1.394 | 2 | 3 |
| pancreatic ductal cell | 2,000 | 2,000 | 17.848 | 14.998 | -2.850 | 3 | 5 |
| plasma cell | 2,000 | 2,000 | 12.090 | 10.968 | -1.122 | 8 | 10 |
| smooth muscle cell | 2,000 | 1,232 | 6.321 | 6.492 | +0.171 | 21 | 21 |
| stromal cell | 2,000 | 2,000 | 7.790 | 7.812 | +0.022 | 19 | 20 |

All 22 residuals changed; the Spearman correlation between the deposited and the corrected residuals is 0.94.
The largest changes are hepatocyte (−4.12), granulocyte (−3.00) and pancreatic ductal cell (−2.85). So RV13 runs.

### Step 4. Ranking correlation and alternative measures from the corrected centroids

**Ranking correlation with the primary at matched n, as V8 computes it** (the primary re-fitted on the 22
matched types, Spearman against the pan-Census residuals, Fisher interval with SE 1.06/√(n − 3)):

| | ρ | 95% interval | n |
|---|---:|---|---:|
| Deposited residuals (V8's value, reproduced here) | −0.292 | [−0.651, +0.174] | 22 |
| **Corrected residuals** | **−0.304** | **[−0.659, +0.161]** | 22 |

For reference, the correlation as the deposited script computes it (against the primary's 35-type residuals, no
refit) is −0.053 deposited and −0.094 corrected.

**Alternative measures, as 1b computes them.** Gene space: the 12,816 shared orthologs of the corrected
pan-Census centroids, all of which are among the 16,959 genes of the primary centroid tables. Pan-Census
replaces both arms, so the replication pair is pan-Census human against pan-Census mouse, and the primary pair
is Tabula Sapiens against Tabula Muris Senis on the same 22 types and the same 12,816 genes. Each cell gives ρ,
the Fisher 95% interval in brackets and the type-bootstrap 95% interval in braces, as in the Gate 1 table.

| Measure | pan-Census, corrected (n = 22) | For context: `X` as it comes, all 15 files |
|---|---|---|
| `pearson_dist` | +0.404 [−0.049, 0.719] {−0.034, 0.752} | +0.318 [−0.146, 0.667] {−0.113, 0.696} |
| `pearson_dist_genestd` | **+0.631** [0.260, 0.839] {0.240, 0.838} | +0.593 [0.203, 0.821] {0.220, 0.818} |
| `spearman_dist` | **+0.631** [0.260, 0.839] {0.245, 0.870} | +0.631 [0.260, 0.839] {0.245, 0.870} |
| `euclidean` | +0.144 [−0.320, 0.552] {−0.332, 0.556} | −0.001 [−0.444, 0.443] {−0.472, 0.453} |
| `pearson_dist_specificity` | +0.394 [−0.061, 0.713] {−0.053, 0.726} | +0.339 [−0.123, 0.680] {−0.078, 0.677} |

Bold marks an interval that excludes zero. For pan-Census the Fisher and the bootstrap interval agree on
exclusion in all five measures.

Pairs on which the interval excludes zero, with the three one-arm pairs of Gate 1 (Sun2023, PanSci, CellHint):

| Measure | ρ: Sun2023, PanSci, CellHint, pan-Census | Fisher interval excludes zero | Bootstrap interval excludes zero | Interval entirely above zero (Fisher / bootstrap) |
|---|---|---|---|---|
| `pearson_dist` | +0.925, −0.859, +0.118, +0.404 | 2 of 4 | 2 of 4 | 1 / 1 |
| `pearson_dist_genestd` | +0.657, +0.753, +0.932, +0.631 | **4 of 4** | **4 of 4** | 4 / 4 |
| `spearman_dist` | +0.775, −0.065, +0.346, +0.631 | 2 of 4 | 2 of 4 | 2 / 2 |
| `euclidean` | +0.868, −0.550, −0.011, +0.144 | 2 of 4 | 1 of 4 | 1 / 1 |
| `pearson_dist_specificity` | +0.496, +0.497, +0.386, +0.394 | 0 of 4 | 0 of 4 | 0 / 0 |

### Facts for the adviser (no rule reads them)

1. The two `pearson_dist` pairs whose interval excludes zero have opposite signs (Sun2023 +0.925, PanSci −0.859).
   Gate 1 counted only intervals entirely above zero; that count is in the last column.
2. For `euclidean` the count depends on the interval: 2 of 4 by Fisher, 1 of 4 by bootstrap. The difference is
   PanSci (Fisher [−0.832, −0.042], bootstrap {−0.890, 0.056}), a Gate 1 value, not pan-Census. The rule's branch
   is the same either way (not all four); which count the text prints is the adviser's choice of interval.
3. The corrected obs/null moved by 0.0006, although every per-type residual moved and the normalization of 14
   of the 15 files changed.

### Verdict

**RV10, replication: the set of all 15 files reproduces the deposit, so the corrected run is a correction of the same cells. Corrected obs/null 0.812, p = 1.0e-04 (the permutation floor), 22 types (deposited 0.811, same p). Common rules: the corrected value is the value the manuscript reports, and pan-Census replicates.**

**RV10, ranking correlation: corrected matched-n ρ = −0.304, interval [−0.659, +0.161], n = 22, replaces the pan-Census value. The interval includes zero, so the statement that every cross-atlas interval includes zero stays.**

**RV10, alternative measures: the pan-Census column is filled with the values above. `pearson_dist_genestd` has an interval that excludes zero on all four pairs (Fisher and bootstrap), so it can be said to reproduce on all four pairs. For the others the text gives the count: `pearson_dist` 2 of 4, `spearman_dist` 2 of 4, `euclidean` 2 of 4 (Fisher) or 1 of 4 (bootstrap), `pearson_dist_specificity` 0 of 4.**

---

## RV13: RV3 again, with the corrected columns

Script `rv13_precision_vs_shift_corrected.py`, output `rv13_precision_vs_shift_corrected.json`. Deposited data,
the V8 refits, and the corrected residuals of RV10 and RV11. Run time 6 s.

### Rule (quoted from PLAN.md)

> Design. RV3's primary recomputation exactly as registered, with the pan-Census residuals of RV10
> and the mouse lemur residuals of RV11 in place of the deposited ones (at matched n where RV3
> used matched n). Run only if RV10 or RV11 changed a residual.
> Reading rule. RV3's rule as registered, applied to this value, which then replaces RV3's.

RV3's rule, as registered in PLAN.md:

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

### Run condition: met

RV10 changed all 22 pan-Census residuals and RV11 changed all 15 mouse lemur residuals.

### How it was computed

`rv3_precision_vs_shift.py` is imported and its functions are called unchanged.

- **Control.** RV3's primary recomputation, rebuilt through those functions from the deposited columns, gives
  ρ = −0.33221, p = 0.15242, n = 20: RV3's stored value, exactly.
- **Pan_Census column** (RV3 used matched n here). Replication side: RV10's corrected residuals. Primary side:
  the V8 refit on the same 22 types, so the primary ranks are RV3's. The rank shift changed for 15 of the 22
  types.
- **Mouse_lemur column** (RV3 left it as deposited: the primary's 35-type residuals re-ranked among the 15
  shared types, no refit). Built the same way with RV11's corrected residuals. The rank shift changed for 9 of
  the 15 types.
- Sun2023, PanSci and CellHint level 0 at matched n, CellHint_harmonized and Macaque as deposited, the bootstrap
  CI widths and the inclusion rule: as in RV3. The same 20 types are included (each type is present in the same
  columns as before); the mean rank shift changed for 13 of the 20.

### Values

| | ρ | p | n | Fisher 95% interval (SE 1.06/√(n − 3) = 0.257) | Percentile bootstrap over types (10,000, seed 42) |
|---|---:|---:|---:|---|---|
| Deposited definition (S13 row T59) | −0.410 | 0.073 | 20 | [−0.735, +0.068] | [−0.793, +0.125] |
| RV3, primary recomputation | −0.332 | 0.152 | 20 | [−0.691, +0.157] | [−0.747, +0.186] |
| **RV13: RV3 with the corrected pan-Census and mouse lemur columns** | **−0.401** | **0.080** | **20** | **[−0.730, +0.079]** | [−0.754, +0.090] |

Full precision: ρ = −0.40056, p = 0.08009. No bootstrap resample was undefined; 94.8% of resampled ρ are below
zero.

One substitution at a time (no rule reads these): only the pan-Census column corrected, ρ = −0.413
(p = 0.070, interval [−0.737, +0.064]); only the mouse lemur column corrected, ρ = −0.403 (p = 0.078,
interval [−0.731, +0.076]).

### Facts for the adviser (no rule reads them)

1. The value moved from −0.332 to −0.401, back to within 0.01 of the deposited −0.410, although the definition
   is RV3's (matched n in the four pooled comparisons). Either corrected column alone moves it about as far as
   the two together (−0.413 and −0.403).
2. All three intervals in the table include zero.
3. RV3's note 2 still holds: CellHint_harmonized, Macaque and Mouse_lemur rank the primary by projection from
   the 35-type fit, as registered.

### Verdict

**RV13: run condition met (RV10 and RV11 both changed residuals). ρ = −0.401, p = 0.080, n = 20, Fisher interval [−0.730, +0.079]: second branch of RV3's rule (interval includes zero and ρ ≤ −0.30). This value replaces RV3's −0.332, and with it −0.41, wherever it appears, including S13 row T59.**

---

## Summary, closing checks and commits

| Item | Gate | Deposited | Corrected | Branch of the rule |
|---|---|---|---|---|
| RV8, Andrews | passed (72,116 of 72,116 cells; 11 of 11 labels) | obs/null 0.797, p = 0.116 | **0.656, p = 0.024**, n = 6 | Replicates. The explanation given for its non-replication is not carried over |
| RV9, MCA × HCA | passed (human arm 114,260 of 114,260 cells; Mouse Cell Atlas matrix is counts; Tabula centroids reproduced, difference 0.0; check 0.317 reproduced) | 1.003, p = 0.542 | **0.733, p = 1.0e-04**, n = 17 | Replicates. The explanation given for its non-replication is not carried over |
| RV9, within-human control | as above | 0.728, p = 0.003 | **0.275, p = 1.0e-04**, n = 6 | Clears its null. The contrast sentence is rewritten: both pairs now clear their nulls |
| RV11, mouse lemur | none; the deposited treatment is identified (no transformation of `X`, which is not counts) | 0.346, p = 1.0e-04 | **0.344, p = 1.0e-04**, n = 15 | Second branch: the common rules with the corrected value. Replicates |
| RV12, PanSci | passed (three matrices are counts; tracked centroids reproduced, difference 0.0) | 0.552 | not recomputed; the rebuild is byte-identical | First branch: the PanSci values stand as reported |
| RV10, pan-Census | no gate; the set of all 15 files reproduces the deposit (to 1e-16), the set at or under 5 GB does not | 0.811, p = 1.0e-04 | **0.812, p = 1.0e-04**, 22 types (a correction of the same cells) | Replicates. Matched-n ρ = −0.304 [−0.659, +0.161]: the interval includes zero, the statement stays. `pearson_dist_genestd` excludes zero on 4 of 4 pairs; the others 2, 2, 2 or 1, and 0 of 4 |
| RV13 | run condition met | −0.410 deposited; −0.332 in RV3 | **ρ = −0.401, p = 0.080**, n = 20, interval [−0.730, +0.079] | Second branch of RV3's rule (interval includes zero, ρ ≤ −0.30). Replaces RV3's value |

Nothing was stopped. No stop point of the brief was reached: Step 0 passed, no gate failed, the PanSci files
total 13.5 GB (limit 30 GB), and no run reached 20 GiB.

One point for the adviser that stops nothing (RV10, facts, item 2): for `euclidean` the count of pairs whose
interval excludes zero is 2 of 4 with the Fisher interval and 1 of 4 with the bootstrap interval.

**Checks after the last change.** Run after every analysis file was final: `195 passed in 1.72s` (pytest) and
`232/232 passed | 0 failed | 0 errors` (`reproduce/validate.py`), the same as before the first change
(`195 passed in 2.33s`, `232/232`). `md5sum -c reproduce/MANUSCRIPT_MD5`: 3 of 3 OK.
`git diff 002baf5` outside `analysis/redteam/revision/`: no file changed; within it, `PLAN.md` has 98
insertions and no deletion. Only this section, `IMPLEMENTATION_NOTES_brief5.md` and the command log were written
after these checks.

**Commits on `plosone-revision`** (local; no push, no tag, no rebase):

| Commit | Content |
|---|---|
| `46ffb3d` | `PLAN.md` with the brief 5 block, alone, before any script |
| `f07b7fd` | RV8: script, JSON, corrected centroids, results section; the two helper files |
| `6dd9042` | RV9: script, JSON, corrected HCA centroids, results section |
| `a93498f` | RV11: script, JSON, corrected centroids, results section |
| `4da96b6` | RV12: script, JSON, results section |
| `649b1b2` | RV10: script, JSON, corrected human and mouse centroids, results section |
| `2e3c286` | RV13: script, JSON, results section |
| the commit that adds this section | `IMPLEMENTATION_NOTES_brief5.md`, `COMMANDS_brief5.log`, this section |
