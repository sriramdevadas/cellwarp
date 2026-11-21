# LOOKUPS_brief8.md: L6(a) and L6(b)

Paper PONE-D-26-42571, revision. Branch `plosone-revision`. Reports, not analyses: no rule, no manuscript claim.
Both lookups were run as inline commands, recorded in full in `COMMANDS_brief8.log` (entries 35 to 39 for L6(a),
40 to 44 for L6(b)).
No network. No file outside `analysis/redteam/revision/` was written.

---

## L6(a). The macaque "hepatocyte" centroid

**The unverified note of brief 4 is confirmed: ALB 0.400, PTPRC 2.376, CD3E 0.302.** In the tracked macaque centroid
table the row labelled hepatocyte has low ALB and APOA1 and the highest PTPRC and CD3E of the twelve rows. It is rank
1 of 12 in the macaque comparison and carries 47% of the squared residual.

Files:

- Macaque: `output/macaque_pipeline/reconstruction_qu12_centroids.csv` (tracked; 12 types × 13,927 genes, human
  Ensembl ids; sha256 `d9602520e45354e4…`). Written by `analysis/macaque/reconstruct_qu12_and_hm_control.py`
  (line 257) from the Qu cells after `normalize_total(1e4)` and `log1p`.
- Tabula Sapiens "on the same gene space": the comparison takes the human side as
  `human_full.loc[TYPES_12, gene_ids]` (same script, line 268), i.e. the rows of the tracked
  `output/phase2/scaled_35types/centroids_human_35.csv` (35 types × 16,959 genes; sha256 `d15cdbad63ab1d33…`)
  restricted to the 13,927 macaque columns, with no renormalization. All 13,927 macaque genes are columns of the
  human table.
- Gene symbols to Ensembl ids from `data/phase1/orthologs_human_mouse.csv` (17,187 rows), as RV8 mapped its
  markers: ALB `ENSG00000163631`, APOA1 `ENSG00000118137`, PTPRC `ENSG00000081237`, CD3E `ENSG00000198851`,
  CD79A `ENSG00000105369`, C1QA `ENSG00000173372`. Each symbol maps to one id; all six are columns of both tables.

Centroid values (log1p of counts per 10,000), the hepatocyte row of each table:

| Gene | Macaque "hepatocyte" (`reconstruction_qu12_centroids.csv`) | Tabula Sapiens hepatocyte (`centroids_human_35.csv`) | Rank of the hepatocyte row among the 12 macaque rows (1 = highest) | The same among the 12 human rows |
|---|---:|---:|---:|---:|
| ALB | **0.4004** (0.4004447183646444) | 4.5796 | 1 | 1 |
| APOA1 | **0.0618** (0.0618440409819366) | 2.7032 | 2 | 1 |
| PTPRC | **2.3757** (2.3757467389176696) | 0.0570 | 1 | 10 |
| CD3E | **0.3024** (0.3024171614358276) | 0.0058 | 1 | 11 |
| CD79A | **0.0058** (0.0058483543694891) | 0.0006 | 3 | 12 |
| C1QA | **0.1525** (0.1524558135886476) | 0.0885 | 3 | 7 |

For context, the same six genes in all twelve rows.

Macaque (Qu), `reconstruction_qu12_centroids.csv`:

| Type | ALB | APOA1 | PTPRC | CD3E | CD79A | C1QA |
|---|---:|---:|---:|---:|---:|---:|
| B cell | 0.0155 | 0.0054 | 1.4469 | 0.0155 | 0.1309 | 0.0058 |
| bladder urothelial cell | 0.0000 | 0.0018 | 0.0086 | 0.0060 | 0.0000 | 0.0123 |
| endothelial cell | 0.0102 | 0.3368 | 0.0865 | 0.0064 | 0.0037 | 0.0034 |
| epithelial cell | 0.0021 | 0.0301 | 0.1855 | 0.0252 | 0.0051 | 0.0036 |
| fibroblast | 0.0040 | 0.0466 | 0.0171 | 0.0020 | 0.0000 | 0.0010 |
| **hepatocyte** | **0.4004** | **0.0618** | **2.3757** | **0.3024** | **0.0058** | **0.1525** |
| macrophage | 0.2217 | 0.0398 | 0.6972 | 0.0103 | 0.0015 | 1.6290 |
| monocyte | 0.0732 | 0.0171 | 2.2658 | 0.0134 | 0.0010 | 0.5439 |
| neutrophil | 0.2102 | 0.0345 | 1.9923 | 0.0506 | 0.0026 | 0.0509 |
| plasma cell | 0.0196 | 0.0202 | 0.4998 | 0.0149 | 0.1156 | 0.0115 |
| smooth muscle cell | 0.0008 | 0.0297 | 0.0309 | 0.0014 | 0.0000 | 0.0028 |
| stromal cell | 0.0095 | 0.0459 | 0.0225 | 0.0022 | 0.0000 | 0.0098 |

Tabula Sapiens, the same twelve types, `centroids_human_35.csv`:

| Type | ALB | APOA1 | PTPRC | CD3E | CD79A | C1QA |
|---|---:|---:|---:|---:|---:|---:|
| B cell | 0.0062 | 0.0073 | 2.0328 | 0.0387 | 2.1200 | 0.0828 |
| bladder urothelial cell | 0.0005 | 0.0018 | 0.0531 | 0.0075 | 0.0028 | 0.0368 |
| endothelial cell | 0.1821 | 0.1183 | 0.0981 | 0.0148 | 0.0128 | 0.1409 |
| epithelial cell | 0.0488 | 0.0137 | 0.0961 | 0.0081 | 0.0587 | 0.1352 |
| fibroblast | 0.0032 | 0.0065 | 0.1023 | 0.0141 | 0.0136 | 0.1620 |
| **hepatocyte** | **4.5796** | **2.7032** | **0.0570** | **0.0058** | **0.0006** | **0.0885** |
| macrophage | 0.1340 | 0.0943 | 1.7088 | 0.0280 | 0.0353 | 2.7103 |
| monocyte | 0.1633 | 0.0819 | 2.3709 | 0.0515 | 0.0167 | 0.8142 |
| neutrophil | 0.0256 | 0.0136 | 3.3442 | 0.0141 | 0.0129 | 0.0795 |
| plasma cell | 0.0777 | 0.0721 | 0.9425 | 0.0718 | 1.2081 | 0.0881 |
| smooth muscle cell | 0.0000 | 0.0095 | 0.0616 | 0.0070 | 0.0085 | 0.0885 |
| stromal cell | 0.0025 | 0.0992 | 0.0106 | 0.0049 | 0.0038 | 0.0128 |

**Rank of hepatocyte in the macaque comparison** (`output/macaque_pipeline/reconstruction_qu12_results.json`,
`per_type_residuals_ranked`; human against macaque, 12 types, 13,927 genes; this is the run behind S13 row T12:
obs/null 0.8105, p = 0.0043, 42 of 10,000 permuted distances at or below the observed one):

| Rank | Type | Residual magnitude | Share of the squared residual |
|---:|---|---:|---:|
| **1** | **hepatocyte** | **27.42** | **47.3%** |
| 2 | stromal cell | 11.56 | 8.4% |
| 3 | neutrophil | 11.37 | 8.1% |
| 4 | epithelial cell | 10.75 | 7.3% |
| 5 | macrophage | 10.18 | 6.5% |
| 6 | monocyte | 10.02 | 6.3% |
| 7 | B cell | 9.72 | 5.9% |
| 8 | endothelial cell | 8.24 | 4.3% |
| 9 | fibroblast | 5.51 | 1.9% |
| 10 | plasma cell | 5.11 | 1.6% |
| 11 | smooth muscle cell | 4.43 | 1.2% |
| 12 | bladder urothelial cell | 4.19 | 1.1% |

Facts beside the lookup (no rule reads them):

1. The macaque hepatocyte centroid is the mean of 1,101 cells (`per_type_cells`: 1,101 available, 1,101 used).
2. Its PTPRC (2.376) is the highest of the twelve macaque rows, above monocyte (2.266), neutrophil (1.992) and B cell
   (1.447). Its ALB (0.400) is the highest of the twelve macaque rows as well, but is 0.09 of the Tabula Sapiens
   hepatocyte value (4.580); macrophage (0.222) and neutrophil (0.210) follow.
3. The hepatocyte residual (27.42) is 2.4 times the next one (11.56).
4. Nothing was recomputed: the rank and the residuals are the stored ones, and the six values are read from the two
   tracked tables.

---

## L6(b). The pan-Census retained dimension

**The corrected pan-Census run (RV10) retains 23 joint-PCA components of 43 possible; the cumulative variance at 23 is
95.21% (0.95208), and at 22 it is 94.65% (0.94649).** The count is stored; the cumulative variance is not, and was
computed here from the stored corrected centroids with the deposited function.

| | Value | Where it comes from |
|---|---:|---|
| Components retained, corrected run | **23** | stored: `rv10_pan_census_rebuild.json`, `step3_corrected.procrustes.pca_components` |
| Components possible (2n − 1, n = 22 types) | 43 | the stacked fit of 44 centroids |
| Cumulative variance at 23 components | **0.952083** (95.2%) | computed here (see below); the function's own printed line reads "Cumulative variance explained: 95.2%" |
| Cumulative variance at 22 components | 0.946492 (94.6%) | computed here; below the 95% threshold, so 23 is the smallest count that reaches it |
| Components retained, reproduction of the deposited run (`X` as it comes, all 15 files) | 23 | stored: `step2_reproduction.all_15.procrustes.pca_components` |

How the cumulative variance was obtained, since no tracked artifact and no run log holds it (the RV10 logs under
`data/revision/rv10/logs/` do not contain the function's printed lines; RV10 captured them and stored the count only):

- `cellwarp.procrustes.pca_reduce_centroids` (the call `analysis/census_replication/02_run_replication.py` makes at
  line 298, threshold 0.95, full SVD) was applied to the two tracked corrected centroid tables,
  `rv10_pan_census_centroids_human_corrected.csv` (sha256 `f3b2b0b1…e2b810`) and
  `rv10_pan_census_centroids_mouse_corrected.csv` (sha256 `760d3633…d32424`), 22 types × 12,816 genes each. The
  checksums equal those RV10 recorded for the tables it wrote.
- The tables were read as single precision and the frame was built as `compute_centroids` builds it, as RV19 did.
  **Check that these are the inputs of the stored run:** `procrustes_align` on the resulting coordinates returns a
  distance of 58.271863998351144, the stored `step3_corrected.procrustes.distance`, with a difference of 0.
- Read as double precision instead, the same tables give 23 components, 0.952083 and 0.946492 (the same to six
  decimals), and a distance 2.3e-06 away from the stored one.

So the sentence of the submitted S1 Text (line 52), "its retained component count is recorded in no tracked artifact
and is recoverable only by re-running data acquisition", no longer holds for the corrected run: the count (23 of 22
matched types) is in the tracked RV10 result, and the cumulative variance (95.2%) follows from the tracked corrected
centroids. The chance level k/p that S1 Text says cannot be computed is not computed here.
