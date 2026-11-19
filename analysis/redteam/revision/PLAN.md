2026-11-19. Reading rules written by the adviser before any script below existed.

## RV1: does the CellHint arm contain Tabula Sapiens cells?

Reviewer 2 (minor 1) asks whether the CellHint comparison is independent of the primary human atlas.

Data. The CellHint human cells behind the manuscript's comparison (scripts/33_cellhint_replication.py;
output/validation/cellhint_replication/cellhint_inventory.json); the Gate 2 rebuild
(data/redteam_gate2/cellhint/cellhint_cells.h5ad); the Census dataset "Tabula Sapiens - All Cells";
the primary human cells (data/redteam_gate1/ts_primary_cells.h5ad).

Design.
1. List every Census dataset that supplies CellHint cells (dataset_id, title, collection_id,
   collection name, cells used) and quote the code that implements "TS-independent subset".
2. Collection test: is any of those datasets in the Tabula Sapiens collection?
3. Donor test: intersect the donor_id values of the CellHint cells used with the donor_id values of
   the whole Tabula Sapiens dataset (read from Census obs, not only the 24 donors among the primary
   cells). Report both set sizes and the intersection; for each shared ID give cells, tissues, sex
   and assay on each side.
4. Cell test, where soma_joinid is recoverable for the CellHint cells: intersect with the Tabula
   Sapiens dataset's soma_joinid.
5. If the manuscript's run and the Gate 2 rebuild selected different datasets, do 2 to 4 for each.

Reading rule (fixed).
- No CellHint source dataset in the Tabula Sapiens collection and no shared donor_id (and no shared
  soma_joinid where tested): the manuscript states that the CellHint arm shares no dataset and no
  donor with Tabula Sapiens, with the numbers compared. No rerun.
- Any shared cell, any source dataset in the Tabula Sapiens collection, or any shared donor_id whose
  sex, tissue and assay are compatible with the same individual: the overlap is treated as real. The
  three CellHint comparisons (Layer 1 replication; Procrustes ranking at matched n as in V8;
  alternative measures as in 1b) are rerun without the overlapping donors in a later brief, and the
  manuscript reports both versions.
- A shared donor_id whose metadata rule out the same individual: reported as a label collision, with
  the evidence. No rerun.
RV1 reports. It reruns nothing.

## RV2: partition structure of the marker-similarity null under both linkages

Reviewer 2 (major 1) asks how the grouping and the null shape the Layer 1 statistic.

Data. Deposited centroids and the machinery of analysis/sensitivity_analyses/markernull.py; the
deposited table_S10_markernull.csv.

Design.
1. Reproduction gate: the deposited rows (K = 1: 0.522; Ward K = 5, 8, 10, 15: 0.721, 0.807, 0.903,
   0.963; correlation linkage K = 15: 0.902) to three decimals, and each p within
   3*sqrt(p(1-p)/100000) of the deposited value, or equal to it where the deposited value is the
   permutation floor. If the gate fails, stop.
2. For each linkage (Ward as deposited; correlation linkage exactly as the deposited K = 15 row
   defines it) and each K from 1 to 20: the group sizes; the number of non-singleton groups; the
   number of types in non-singleton groups; log10 of the number of distinct within-group label
   permutations (sum over groups of log10(n_g!)); obs/null; p (100,000 permutations, seed 42).
3. Which K the deposited script ran for each linkage, where those outputs are, and which S13 rows
   cover them.

Reading rule (fixed).
- The full sweep for both linkages is reported in the S10 table with the group-structure columns,
  whatever it shows.
- The manuscript's statement on correlation linkage is worded from the sweep: "significant at every
  K from 1 to 15" only if p < 0.05 at each of those K; otherwise the text names each K at which it
  fails. No claim of robustness to linkage is made if correlation linkage fails at any K <= 10.
- The loss of significance at high K is described through the null's freedom: the text gives the
  number of non-singleton groups and the log10 permutation count at the K where each linkage first
  fails.
- Every test in the sweep enters the test inventory. Whether each joins the correction family
  follows the S13 membership rule and is settled by the adviser from the L2 listing, not here.

## RV3: within-atlas precision against cross-atlas rank shift, at matched n

The manuscript reports rho = -0.410 (p = 0.073, n = 20) between bootstrap CI width and mean
cross-atlas rank shift (Results 4, Fig 4B, S3 Fig B, S1 Text, S13 row T59), from
analysis/cross_reference/cross_reference_analysis.py and master_ranking_table.csv. The cross-atlas
ranks behind it are the submitted ones; V8 replaced them with matched-n refits.

Design.
1. Reproduction gate: -0.410, p = 0.073, n = 20 from the deposited table, to three decimals. Record
   the exact definition: which replication columns enter mean_rank_shift, how the primary rank is
   expressed for each comparison, and the inclusion rule that gives n = 20. If the gate fails, stop.
2. Primary recomputation: the same definition with one substitution. For the four pooled cross-atlas
   comparisons (Sun2023, PanSci, CellHint level 0, pan-Census) both rankings come from the matched-n
   refits of V8. Every other column, the bootstrap CI widths and the inclusion rule stay as
   deposited. Report rho, p, n, the Fisher interval with SE 1.06/sqrt(n - 3) as in V8, and a
   percentile bootstrap interval over types (10,000 resamples, seed 42).
3. Sensitivity, labelled as such and with no rule: the same statistic from the four pooled
   comparisons only.

Reading rule (fixed), applied to the Fisher interval of the primary recomputation.
- Interval excludes zero and rho < 0: the manuscript states that the types ranked most precisely
  within an atlas shift most across atlases.
- Interval includes zero and rho <= -0.30: the present "suggestive" wording stays, with the
  interval.
- Interval includes zero and rho > -0.30: the directional sentence is removed from Results, the
  Fig 4B legend, the S3 Fig caption and S1 Text, and the panel is described as showing no detectable
  relation, with the interval.
- Interval excludes zero and rho > 0: the manuscript states that precisely ranked types shift less,
  and the sentence "Precision within a dataset buys nothing across datasets" is removed.
In every case the recomputed value replaces -0.41 wherever it appears, including S13 row T59.

## RV4: Layer 2 reproduction on the primary pair (a gate, not a result)

Reviewer 2 (major 3) asks for a sensitivity analysis of the Layer 2 result. Those runs need the
Layer 2 computation to work on this machine from the Gate 1 cells.

Data. data/redteam_gate1/ts_primary_cells.h5ad and data/redteam_gate1/tms/tms_primary_cells.h5ad;
scripts/t3b_ellipsoid_alignment.py and what it reads; its deposited outputs under
output/mechanistic/ellipsoid_alignment/ (summary_stats.json, permutation_results.json,
35type_alignment_scores.csv, cpc_gene_table.csv).

Design.
1. Read the script: its inputs, outputs, seeds and statistics. State whether its inputs can be
   built from the two Gate 1 files without the original pipeline inputs.
2. In a new script, compute the same statistics from the Gate 1 cells: mean Krzanowski S at
   k = 1, 3, 5, before and after the centroid-optimal rotation, each with its permutation null and
   p (10,000 permutations); the per-type scores; the rank-1 CPC1 driver of each type. Run under
   /usr/bin/time -l. Stop the run if resident memory passes 20 GiB.
3. Compare with the deposited values.

Gate (fixed). Pass if each of the six mean S values is within 0.001 of its deposited value, each p
leads to the same decision at 0.05 and equals the deposited value where that is the permutation
floor, and 25 of 35 types have a ribosomal-protein rank-1 driver. Also report, without a gate: the
largest per-type |difference in S|, the number of types with the same rank-1 driver, and the
correlation the manuscript reports as T31.
- Pass: the major 3 sensitivity runs for the primary pair run on this machine, from these cells,
  through this script.
- Fail: stop and report every difference. The primary-pair runs then need the 128 GiB cloud route
  and a separate brief.
No manuscript claim is read from RV4.
