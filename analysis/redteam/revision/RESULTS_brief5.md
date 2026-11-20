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
