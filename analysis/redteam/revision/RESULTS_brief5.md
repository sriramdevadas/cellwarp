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
