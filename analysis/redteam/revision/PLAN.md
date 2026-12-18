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

2026-11-19. Brief 4. Reading rules written by the adviser before any script below existed.

## RV5: integer counts recovered from the basal-ganglia matrix (a gate)

Data. ~/cellwarp_plans/cellwarp-basal-ganglia/analysis/hmba_data/aligned_log2_20250630.h5ad
(the matrix as held in the basal-ganglia repository; 1,896,133 nuclei x 16,630 genes);
cell_labels.parquet; analysis/hmba_meta/aligned_cell_metadata_20250630.csv.

Design.
1. Provenance. Record the file's size and sha256. State whether the basal-ganglia repository
   records a source and a checksum for it and whether the file matches. State, from files already
   on disk, whether the same release offers a counts file. No download.
2. Recovery, for every nucleus, by the inversion of LOOKUPS_brief3.md L3(b): w = 2^x - 1; the
   constant a from the two lowest levels; k for every stored value; counts = round(k).
3. Outputs under data/revision/: a counts file (integer, same rows and columns, with per-nucleus
   total count and genes detected) and a mirror of the basal-ganglia input holding log1p CP10K of
   those counts, built as the primary pipeline builds its values (normalize_total(1e4), then log1p,
   over the 16,630 aligned genes).

Gate (fixed). Pass if all four hold:
(i)   in at least 99.99% of nuclei every stored value inverts to within 0.001 of an integer >= 1;
(ii)  in those nuclei a x (sum of k) is within 0.1% of 1,000,000;
(iii) the recovered total and the metadata umi_count have Spearman rho >= 0.99 in human and in
      macaque;
(iv)  the forward transform applied to the recovered counts reproduces the stored values to
      within 1e-4 in a random sample of 10,000 nuclei (seed 42).
- Pass: the counts are used for everything below. Nuclei that fail (i) or (ii) are dropped and
  reported by species and type.
- Fail: stop and report.

## RV6: every quoted basal-ganglia number, in log1p CP10K of the recovered counts

Design. Repeat R3 exactly (analysis/redteam/gate3/RESULTS_gate3.md, "R3: every quoted
basal-ganglia number", items 1 to 18): same scripts, same mirror method, same seeds, same
permutation counts, with the RV5 log1p CP10K mirror as input. Report each item in three columns:
the matrix as distributed; the Gate 3 mirror; the recovered counts.

Reading rules (fixed).
- General. For every item, the value under log1p CP10K of the recovered counts is the value the
  manuscript reports. A statement of the form "in all N", "in every", "never" or "none" is kept
  only if it holds exactly under that normalization; otherwise the manuscript gives the count
  obtained. No statement is kept on the strength of the other two columns.
- The replication sentence (abstract: "The decomposition replicates across three primate pairs";
  Results: "The two-layer structure replicates in all three"). A pair replicates if, under the
  unscaled weighting at k = 5, the post-rotation statistic exceeds its permutation null at
  p < 0.05 and the rotation lowers the statistic (post below pre). This is the form of the primary
  test (S13 row T30). All three pairs replicate: the sentence stays. Exactly two: it says two of
  three and names the third. Fewer: it is removed from the abstract and the Results report what
  was found.
- "At every subspace dimension tested", "under both weightings", "all p < 10^-4". Restated as
  counts over the 18 post-rotation tests and the 36 cells, whatever they are; the p printed is the
  largest among the tests the sentence covers.
- Where an item's verdict under the recovered counts differs from its verdict on the matrix as
  distributed, Methods say so in one sentence that names the item.

## RV7: harmonized-design concordances for the basal-ganglia arms, on the recovered counts

Design. Recompute G2 and C3 (analysis/redteam/gate2/PLAN.md, "G2" and "C3") for the designs that
use the basal-ganglia atlas, with centroids built from the RV5 log1p CP10K mirror. Everything else
as registered. Report the Gate 2 values and the new values side by side, per measure,
unadjusted and adjusted.
Before running, establish by content what transform the cortex series (Jorstad) values are in,
with the checks of LOOKUPS_brief3.md L3(b) (row sums; whether values invert to integer counts).
If they are not log1p CP10K of counts, do not recompute them here: report it.

Reading rule (fixed). G2's and C3's rules as registered in gate2/PLAN.md, applied to the new
values. The manuscript reports the new values for the basal-ganglia designs.

2026-11-19. Brief 4, amendment 1 to RV5. Written by the adviser after the RV5 numbers were seen
and before RV6 or RV7 ran.

Condition (i) as registered asked that every stored value invert "to within 0.001 of an integer".
That tolerance is absolute, and float32 storage cannot resolve a count above about 42 to 0.001. The
condition therefore fails for a reason unrelated to whether the values come from integer counts
(59.03% of nuclei pass it; the largest deviation is 0.053, at a count of 5,417).

Condition (i) is replaced by two conditions that test what the gate is for, exact recovery:
(i-a) in every nucleus, every stored value inverts to a number less than 0.25 from the nearest
      integer >= 1, so that rounding is never ambiguous;
(i-b) the forward transform applied to the recovered integer counts reproduces every stored value
      of the file exactly (bit for bit in float32), over all nuclei and not a sample.
Conditions (ii), (iii) and (iv) stand as registered.

RV5 is a gate on data recovery. It reads no manuscript claim, and no RV6 or RV7 result existed when
this amendment was written.

2026-11-20. Brief 5. Reading rules written by the adviser before any script below existed.

## Rules common to RV8 to RV12

- For each dataset, the value computed from counts, with the cells selected by id and normalized
  once (normalize to 10,000, then log1p), is the value the manuscript reports.
- "Replicates" means the corrected obs/null has p < 0.05 against the same permutation null the
  deposited script used. A dataset that does not replicate is reported as a non-replication.
- An explanation the submitted text gives for a non-replication (reduced power; low sensitivity
  of microwell-seq) is kept only if the corrected dataset still does not replicate. It is never
  carried over to a dataset that now replicates.
- Counts are established by content: a matrix counts as counts if at least 99.99% of its stored
  non-zero values are integers. Report the share and the maximum for every matrix used.

## RV8: Andrews, rebuilt with the cells selected by id

Design. scripts/31_andrews_replication.py as written, with one change: soma_joinid is requested
in the obs query and passed as obs_coords. Everything else as the script (collection, labels,
filters, ortholog order, one normalization, mouse arm centroids_mouse_35.csv, null and seed).
Gate (fixed). Every fetched cell carries the requested cell_type, and the cells per label equal
those in data/replication/andrews_download_stats.json. If the gate fails, stop.
Report. obs/null, p, n; a marker table for the six centroids, as in L4.
Reading rule. The common rules.

## RV9: the pooled-Census human arm ("HCA"), MCA x HCA, and the within-human control

Design.
1. Human arm: scripts/13_t1a_hca_download.py as written, with soma_joinid requested and passed as
   obs_coords, at census_version 2025-11-08 (the deposited run recorded "stable").
   Gate: every fetched cell carries the requested cell_type. Report cells per type beside
   data/replication/hca_download_stats.json.
2. Mouse arm: scripts/12_t1a_mca_download.py as written, from the GEO file it names.
   Gate: the parsed matrix is counts by the common rule. If not, stop this item and report.
3. The six-type Tabula caches (human_qc, mouse_qc): scripts/01 and scripts/02 as written.
   Gate: the tracked output/phase2/centroids_human.csv and centroids_mouse.csv are reproduced to
   1e-5.
4. Recompute scripts/14_t1a_replication.py (MCA x HCA) and scripts/15_hca_centroid_comparison.py
   (HCA against Tabula Sapiens; and the same-types cross-species comparison, whose deposited
   value 0.317 must be reproduced to 0.001 as a check on step 3).
Reading rule. The common rules, for MCA x HCA and for the within-human control separately. The
sentence that contrasts the two (the within-human pair clears its null where MCA x HCA does not)
stays only if the corrected values still show that contrast; otherwise it is rewritten from them.

## RV10: pan-Census from raw counts

Design.
1. Download the 15 files of data/replication/pan_census_manifest.csv. For each: size, and by
   content what X holds and whether a raw matrix exists and holds counts.
2. Reproduction. Run the deposited selection and normalization (02_run_replication.py, on X as
   it comes) for two file sets: all 15, and the files at or under the downloader's 5 GB limit. A
   set reproduces the deposit if it gives 41,857 human and 41,226 mouse cells, 22 types, and
   obs/null within 0.001 of 0.811.
3. Corrected run. The same cells as the reproducing set, with counts taken from the raw matrix
   wherever X is not counts, normalized once. If no set reproduces, use all 15 files and label the
   result a rebuild, not a correction of the same cells. Save the 22 centroids in gene space.
4. From the corrected centroids: obs/null and p; per-type residuals; the ranking correlation
   with the primary at matched n, as V8 computes it; the alternative measures, as 1b computes
   them, with intervals. State the gene space used.
Reading rules.
- Replication: the common rules.
- Ranking correlation: the corrected matched-n rho and its interval replace the pan-Census value.
  The statement that every cross-atlas interval includes zero stays only if this interval does;
  otherwise the text names pan-Census as the exception.
- Alternative measures: the pan-Census column of the comparison table is filled with these
  values. A measure is said to reproduce "on all four pairs" only if its interval excludes zero
  on all four; otherwise the text gives the count.

## RV11: mouse lemur

Design.
1. Download the file analysis/mouse_lemur/01_run_pipeline.py names. By content: what X holds,
   and whether a raw matrix exists and holds counts.
2. Reproduction. With the script's own selection, apply each of its three treatments to X in
   turn. The one that gives obs/null within 0.001 of 0.346 is the treatment the deposited run
   used.
3. Corrected run. Counts (the raw matrix if X is not counts), the script's selection, one
   normalization over the script's ortholog set; obs/null, p, per-type residuals. Save the
   centroids.
Reading rule. If the deposited treatment was "normalize and log" applied to counts, the deposited
value stands and the text is unchanged. Otherwise the common rules, with the corrected value.

## RV12: PanSci

Design. Download the files scripts/pansci_replication.py reads. If they total more than 30 GB,
stop and report the sizes. Test them for counts by the common rule. Rebuild the 16 centroids by
the script as written.
Gate. The matrices are counts, and the tracked data/centroids/pansci_16type_centroids.csv is
reproduced to 1e-4.
Reading rule. Gate passed: the PanSci values stand as reported. Gate failed: stop and report; no
PanSci value is recomputed in this brief.

## RV13: RV3 again, with the corrected columns

Design. RV3's primary recomputation exactly as registered, with the pan-Census residuals of RV10
and the mouse lemur residuals of RV11 in place of the deposited ones (at matched n where RV3
used matched n). Run only if RV10 or RV11 changed a residual.
Reading rule. RV3's rule as registered, applied to this value, which then replaces RV3's.

2026-11-20. Brief 6. Reading rules written by the adviser before any script below existed.

## Definitions common to RV14 and RV15

The deposited Layer 2 computation works on each cell's coordinates in the joint PCA space. Three
adjusted versions of those coordinates are made within each type and species, and every Layer 2
statistic is recomputed from each.
- A, covariates: the residuals of a linear regression (with intercept) of the coordinates on two
  per-cell covariates, the detection rate (share of the analysed genes with a non-zero value) and
  the log10 of the cell's total count.
- B, donors: the coordinates centred on the mean of the cell's donor group; groups with fewer
  than 50 cells of the type are dropped; a type is kept only if both species have at least two
  such groups.
- C, both: B, then A.
For each version the unadjusted statistic is also recomputed on the same types and cells, so that
the effect of the adjustment is separated from the effect of dropping types or cells.
Statistics: mean S at k = 1, 3, 5 before and after the centroid-optimal rotation, each with its
permutation null and p; per-type S; the rank-1 CPC1 driver of each type.

## RV14: primary pair

Data. The Gate 1 cells, through the RV4 script. Total count: Census raw_sum by soma_joinid.
Donor group: donor by assay; mouse donor labels are first mapped to the 32 animals or pools of
LOOKUPS_brief3.md L1.
Gate. The unadjusted statistics on all 35 types equal RV4's. If not, stop.

Reading rules (fixed).
- The orientation claim (abstract: matched types agree more closely than mismatched types,
  before and after the centroid-optimal rotation). It stays as written if, under each of A, B and
  C, mean S at k = 5 exceeds its null at p < 0.05 both before and after rotation. If it fails
  under a version, the abstract and Discussion name the adjustment that removes it and limit the
  claim to the unadjusted data.
- The ribosomal caveat. The text gives, for each version, how many of the 35 types have a
  ribosomal-protein rank-1 driver (25 unadjusted). If the number under A or C is below 18, the
  text says the ribosomal dominance is tied to library complexity; otherwise that the adjustment
  does not remove it.
- k = 1. Reported as found, with its p, for each version. The existing caveat stays unless k = 1
  exceeds its null at p < 0.05 before and after rotation under all three versions.
- The Spearman correlation across types between unadjusted and adjusted per-type S is reported
  for each version, without a rule.

## RV15: basal ganglia, on the recovered counts

Data. The RV5 log1p CP10K mirror and counts file; detection rate and total count from the counts
file; donor group: donor. The three pairs, both weightings, as the deposit.
Gate. The unadjusted statistics on the full type sets equal RV6's. If not, stop.

Reading rule (fixed). A pair holds under a version if, under the unscaled weighting at k = 5, the
post-rotation statistic exceeds its permutation null at p < 0.05 and the rotation lowers the
statistic. The manuscript states, for each of A, B and C, in how many of the three pairs the
replication holds, and names any pair where it does not. The replication sentence in the abstract
is unchanged by this test unless the replication holds in fewer than two pairs under A or under
C; in that case the abstract adds that the replication does not survive that adjustment.

## RV16: is the ordering of types shared with a same-species baseline?

Data. Gene-space centroids (16,959 genes): the two primary arms; CellHint; the corrected pooled
human arm of RV9; Sun2023 and PanSci as deposited; the Mouse Cell Atlas arm of RV9. Per-type
distances by the divergences() function of the 1b script.
Design.
1. Cross-species distance per type on the primary pair, for each of the five measures.
2. Independent same-species distance per type: human, CellHint against the pooled human arm;
   mouse, Sun2023 against PanSci. Neither shares a centroid with the primary pair.
3. For each species and measure: Spearman rho across the types common to the primary 35 and to
   both atlases, between 1 and 2, with the Fisher interval (SE 1.06/sqrt(n - 3)) and a percentile
   bootstrap over types (10,000, seed 42).
4. Context, no rule: the same against the baselines that share an arm with the primary (Tabula
   Sapiens against CellHint and against the pooled human arm; Tabula Muris Senis against Sun2023,
   PanSci and the Mouse Cell Atlas).

Reading rule (fixed), on gene-standardized correlation, the measure whose interval excludes zero
on all four pooled pairs, using the Fisher interval of step 3.
- The interval excludes zero with rho > 0 in either species: the manuscript says that the
  reproducible ordering is also seen between two atlases of one species, and does not describe
  it as an ordering by divergence.
- Both intervals include zero: the manuscript says that no such shared ordering is detected at
  this number of types, gives both intervals, and describes the ordering as reproducible without
  claiming that it measures divergence.
The other four measures are tabulated without a rule.

2026-11-20. Brief 6, amendment 1 to RV16. Written by the adviser after both sets of RV16 numbers
were seen.

Step 1 as registered did not say over which types the genes are standardized. It is fixed here:
step 1 is computed on the types of the comparison (the 14 common types), as the 1b script and RV10
compute every cross-atlas value. Reasons: the ordering whose reproducibility the paper reports is
the one computed that way; and step 2 can only be computed on those types, so the two distances
are like for like only under this reading.

Under it both intervals include zero, which is the second branch. Because the other reading gives
an interval that excludes zero in the human baseline, the second branch is tightened: the
manuscript reports both readings with their intervals, says that the result depends on the
standardization set, and makes no statement that a shared ordering is absent.

2026-11-20. Brief 7. Reading rules written by the adviser before any script below existed.

## RV17: variance components of the Procrustes-residual ranking, with the corrected columns

Data. The inputs of tests 1f and V5, with the pan-Census column replaced by the corrected
matched-n ranks of RV10 and the mouse lemur column, if it enters either test, by those of RV11.
Nothing else changes: the same types, statistics and code, imported or mirrored.
Gate. With the deposited columns the same code returns the stored 1f and V5 values. If not, stop.
Reading rule (fixed). The recomputed values replace the old ones wherever the manuscript quotes
them: the intraclass correlation with its interval, Kendall's W with its p, the top-set overlap
p, and the count of atlases in which the consensus is no better than the median single atlas.
The sentence "cell type accounts for none of the variance in rank" stays if the intraclass
correlation rounds to 0.00. If it is positive and the upper end of its interval is below 0.25,
the text says "little of the variance" and gives the value and interval. Otherwise the text
gives the value and interval with no such phrase.

## RV18: gene-standardized agreement on the pan-Census pair after adjustment

Data. The corrected pan-Census centroids of RV10 and the primary pair on the same 22 types and
12,816 genes; cells per type from RV10 and from the primary.
Method. V3's adjustment, unchanged: both per-type vectors rank-residualized on the specificity
norm in each species and on the smaller cell count; Fisher interval with standard error
1.06/sqrt(n - 6).
Gate. The same function returns V3's three stored adjusted values (0.668, 0.038, 0.761). If not,
stop.
Reading rule (fixed). The manuscript gives the adjusted value and interval for each of the four
pairs and says that the agreement holds after adjustment "on k of the four pairs", where a pair
counts if its adjusted interval excludes zero. No other wording follows from this test.

## RV19: exact permutation p for the tests on six landmarks

Six landmarks have 720 relabelings. A p below 1/720 cannot be reached, and 10,000 random draws
revisit each relabeling about fourteen times.
Tests. (a) Andrews against Tabula Muris Senis, corrected (RV8). (b) The within-human control:
the pooled human arm against Tabula Sapiens, corrected (RV9; scripts/15, comparison A).
(c) Tabula Sapiens against Tabula Muris Senis on the same six types (the 0.317 value), as
scripts/15 computes it and as scripts/09 computes it. (d) The S4 Fig control of scripts/09
(the 0.607 value).
Method. For each test, the distance for every one of the 720 relabelings of the arm the script
permutes, computed exactly as that script computes one permuted distance. Exact p = (number of
relabelings with a distance at or below the observed one, the identity included) / 720. Also the
exact null median and obs/null against it.
Gate. For each test the identity relabeling returns the stored observed distance to 1e-9, and
every distance among the script's 10,000 draws occurs among the 720 to 1e-9. If not, stop that
test.
Reading rules (fixed).
- The manuscript reports the exact p for these tests. It keeps obs/null as the deposited scripts
  define it unless the exact null median changes obs/null in the second decimal; then it gives
  the exact value and says so.
- Andrews: "significant before correction only" stays if the exact p is below 0.05. Otherwise
  Andrews is described as not significant, in Results 3, in Fig 3 and in its legend.
- (b), (c), (d): each is said to clear its null if its exact p is below 0.05, and the exact p is
  given. Nothing in this test compares a within-species value with a cross-species one.

## L5(a): do the fifteen pan-Census datasets share anything with the two primary atlases?

For each of the fifteen files of data/replication/pan_census_manifest.csv: dataset title and id;
collection name, id and DOI; species; cells in the file; cells used in the corrected RV10 run;
the donor identifiers and the disease values of the used cells; and the filters the deposited
script applies when it chooses cells.
Reading rule (fixed). "Share neither original atlas" stays if none of the fifteen datasets
belongs to the Tabula Sapiens or Tabula Muris Senis collection and no donor identifier of the
used cells occurs among the donors of the primary cells. Otherwise the text names the overlap.
If the used cells include a disease value other than normal, the text says that the pooled set
is not restricted to normal tissue and gives the share of such cells per species.

2026-11-20. Brief 7, amendment 1 (RV19). Written by the adviser after the RV19 results were
seen. Condition 1 of the RV19 gate assumed double precision. scripts/15 computes in single
precision, where two computations of the same arrangement agree to about 1e-7 of the
distance, so that script cannot meet the condition as written. For a computation that the
deposited script makes in single precision, condition 1 is replaced by two conditions:
(1a) the enumeration reproduces the stored run exactly: the stored observed distance, and
     every stored draw equal to the enumerated distance of the same relabeling;
(1b) the same computation repeated in double precision returns the identity relabeling
     within 1e-9 of its observed distance and gives the same count of relabelings at or
     below the observed one.
Condition 2 is unchanged. Where 1a, 1b and 2 hold, the gate is passed, the exact p is that
count over 720, and the reading rules apply as written. This applies to test (b). For test
(c) the branch stays the one already named from the scripts/04 computation, which passes
the gate as registered; the scripts/15 computation of (c) stays in the results as computed.

2026-11-20. Brief 7, amendment 2 (RV18). Written by the adviser after both adjusted values
were seen. The method line governs: V3's covariate table as it is (reading A), because the
gate's three values and the manuscript's three other pairs are computed with it. The
manuscript reports reading A for the pan-Census pair. Reading B and the three variants stay
in the results file and are not reported as the adjusted value. The count k is 2 under
either reading, so this choice does not change the branch.

2026-11-21. Brief 8. Membership and reading rules written by the adviser before the table below existed.

## Brief 8: the test inventory of the revised paper

The submitted S13 Table lists 64 tests; 55 form the family for the Bonferroni correction. Its
rule is kept: a test joins the family when it yields one p-value for one hypothesis, and the
family counts tests performed, not only tests reported.

Membership rules for the revision (fixed).
F1. A test is one comparison of one statistic with its null that yields one p-value. A
    correlation reported with an interval that the text reads against zero is a test of zero
    correlation; its p is the two-sided p of the same correlation on the same per-type vectors,
    computed as the submitted rows T25 to T28 computed theirs.
F2. A test joins the family if (a) the revised paper or its supporting text reports its p-value
    or reads its interval against zero; or (b) it is a family row of the submitted table; or
    (c) a reading rule in a PLAN file names it as the cell on which a claim rests.
F3. The remaining cells of a sweep or grid enter as one row per sweep, outside the family, giving
    the number of cells that pass. Their p-values are uncorrected.
F4. Quantities with no null (floors, shares, recovery medians, ranks, counts) enter as
    descriptive rows, outside the family.
F5. No row leaves the family. A corrected computation keeps its row number and takes the
    corrected value. T51 and T52 stay in the family, relabelled "performed, not reported".
F6. A post-submission test that the corrections file does not cite for a verdict on a manuscript
    claim (rows 1 to 27 and 29) and whose result the revised paper does not report is not part
    of this study and is not listed; SCOPE.md lists it as held in reserve.
Corrected p = min(1, family size x raw p). A raw p at a permutation floor stays a bound.

Classification under these rules.
A. Submitted family rows that take corrected values (F5): T13 (RV11); T16 and T17 (exact p,
   RV19 d and c); T22 (RV10); T23 (RV8, exact p of RV19 a; described as a replication on six
   types); T24 (RV9; described as a replication); T25 and T26 (matched-n values of V8); T28
   (RV10); T59 (RV13). T27 is already at matched n. T67 is unchanged and noted as one cell of the
   Ward sweep.
B. Tests the submitted texts report without a row (L2 of brief 3). Family, one row each: the
   correlation-linkage marker null at K = 15; the five cells of Layer 2 on the primary pair that
   T30 does not cover (k = 1, 3, 5 before rotation; k = 1, 3 after); the four cells after
   ribosomal-gene exclusion; Layer 1 with nested labels dropped (2), after gene exclusion (2),
   with pseudobulk centroids (4) and under per-gene standardization (2); the within-human control
   of scripts/15 (corrected, exact p of RV19 b); the tissue-matched Sun 2023 variant; the dip
   test; the transcription-factor matched nulls (2) and the filtered joint null; the protocol
   rank-change correlation; CellHint harmonization levels 1 and 2.
C. Basal ganglia (values of RV6). Family: unscaled weighting, k = 5, after rotation, one row per
   pair (3), the cells the replication rule names. Outside the family, one row each (F3): all 36
   cells; the Macaca mulatta restriction; the ontology restriction; the length projection; the
   well-sampled-type restriction; the per-type length correlations of S2 Text.
D. Marker-similarity null. Outside the family (F3): the Ward sweep and the correlation-linkage
   sweep, K = 1 to 20, one row each. T67 and the K = 15 row of B are the two family members.
E. Tests added after submission.
   Family: the composition-matched cross-species value of G3 (its p). The cross-atlas
   correlations of the five alternative measures on the four pairs (1b, RV10): 20. The adjusted
   gene-standardized agreement on the four pairs (V3, RV18 reading A): 4. The same-species
   baseline of RV16, at matched types and with 35-type standardization, human and mouse: 4.
   Kendall's W on the complete block and the top-set overlap of RV17, each with its permutation
   p: 2. Layer 2 sensitivity on the primary pair (RV14): k = 5, before and after rotation, under
   A, B and C: 6. Layer 2 sensitivity on the basal ganglia (RV15): unscaled, k = 5, after
   rotation, three pairs under A, B and C: 9. Harmonized-design agreement in the basal ganglia
   (RV7): the three pairings, for the Procrustes residual, raw correlation and gene-standardized
   correlation, unadjusted and adjusted: 18.
   Outside the family (F3): the other cells of RV14 and of RV15, one row each.
   Descriptive (F4): the within-atlas floors (V6); donor-half stability (V7); the simulation
   rerun (1e); planted orderings (1d, V4); the intraclass correlation and the consensus count of
   RV17; the overlap checks (RV1, L5 a); the counts recovery (RV5); harmonized-design agreement
   in the cortex and for the other measures (S16 Table); the same-species composition-matched
   values of G3 other than the row above.

Reading rules for the text (fixed).
- The family size and every corrected p in the text are replaced by the values of this table.
- "Significant" with no qualifier is used only for a corrected p below 0.05. A raw p below 0.05
  with a corrected p of 0.05 or more is "significant before correction only".
- Gene-standardized agreement on the four atlas pairs: the text gives the number of pairs whose
  interval excludes zero and the number significant after correction. If all four are
  significant after correction, the abstract keeps "are correlated across all four pairs".
  Otherwise the abstract describes the agreement by its range of rho, and Results 4 gives both
  counts.
- Harmonized design: the text says a measure agrees across arms for the pairings whose corrected
  p is below 0.05, and gives the count.
- Guard: results at the 10,000-permutation floor stay below 0.05 after correction only for a
  family below 500. If the family size exceeds 400, stop and report before anything else.
Before writing these rules the adviser had computed approximate p-values for the 20 cross-atlas
correlations from their rounded rho values (gene-standardized: about 0.008, 0.0008, 4e-07 and
0.002), so the abstract rule was written knowing that not all four are likely to survive.

2026-11-21. Brief 8, amendments 1 and 2. Written by the adviser after the draft table of brief 8 had been seen.

## Brief 8, amendment 1 (2026-11-21): ruling on the nine borderline items

Written by the adviser on 2026-11-21, after the draft table of brief 8 (183 entries, family 151)
and its list of nine borderline items had been seen. Rules F1 to F6 and the reading rules are
unchanged. Where the classification and a rule give different answers, the rule governs.

R0. One reading of F2 is applied to all nine items. A p-value belongs to a test of this paper
    only if F2 holds for it: the revised paper or its supporting text prints that p-value or
    reads the interval against zero; or the row was in the submitted family; or a PLAN reading
    rule names it. A p-value that a script stores, but that no text prints and no rule names, is
    not a family member, whatever its size. This is the ground on which the submitted footnote
    excludes T62: the claim rests on the magnitude, so the p tests a hypothesis the paper does
    not advance.

Rulings.
1. RV14, k = 1, before and after rotation, under A, B and C (six cells): JOIN the family. The
   RV14 rule says they are reported with their p, and the revised text prints all six (F2 a, c).
2. Correlation linkage at K = 20: JOIN. The revised text prints its p as the first K at which
   that linkage no longer clears the null, as the submitted text does for Ward at K = 15 (T67)
   (F2 a). The revised text prints no p for any other cell of either sweep (none at Ward K = 14,
   none at correlation K = 19); those cells stay in the two pass-rate rows.
3. The nine other fits of G3: OUTSIDE, descriptive. The revised text gives 0.489, 0.458 and
   0.391 as magnitudes beside 0.505 and prints no p for any of the nine (R0).
4. Kendall's W over all 17 types: OUTSIDE. The supporting text reports W on the complete block
   with its p, which is a family row already, and does not print the 17-type variant.
5. Layer 1 on the basal ganglia, pooled and restricted: OUTSIDE. S1 Text gives the two ratios as
   magnitudes and prints no p.
6. V2, G1, C1, G5, A4 and G4: OUTSIDE, as the descriptive rows of the draft. The revised text
   uses their values as magnitudes and prints none of their p-values.
7. The 81 p-values stored in block B's result files that no text reports: OUTSIDE, not listed.
8. The ranking correlations of MCA x HCA and of the mouse lemur comparison: OUTSIDE. No text
   prints them.
9. The matched-n controls of the macaque section and the two p-values stored beside T11:
   OUTSIDE. S1 Text gives the two control ratios as magnitudes; T11 stays one family row.
Expected family: 151 + 6 + 1 = 158.

Confirmed without change. Block B governs the conservation-score module: the dip test, the two
matched nulls and the filtered joint null (T92 to T95) are family rows, and the revised S1 Text
says so in place of "evaluated outside the k = 55 Bonferroni family". T07 and T08 take their
stored permutation p in place of the printed "< 0.001".

Sensitivity statement (fixed). The S13 footnote gives the family under the widest reading of the
nine items (313, as brief 8 reported) and names every row whose status, corrected p below 0.05
or not, differs between the ruled family and 313.

What the adviser knew when ruling. Two rows have little headroom: T95 (the family could reach
178) and the k = 1 cell before rotation under A, which joins by ruling 1 (raw p about 3.0e-4,
headroom about 166). At 158 both stay below 0.05; at 313 neither does. The revised text gives
both with raw and corrected p and rests no claim on either.

## Brief 8, amendment 2 (2026-11-21): RV20, storing the p-values of T82 and T83

T82 and T83 are Layer 1 after excluding ribosomal-protein genes, and after excluding ribosomal
plus housekeeping genes (S7 Table). The submitted texts print "p < 10^-4" for each. The script
that ran them does not store a p-value, so the draft table carries the printed bound.
RV20 repeats the two tests through the code path of the submitted run (same inputs, same gene
lists, same number of permutations, seed 42) from a new script, and stores for each: observed
distance, null median, obs/null, the number of permutations at or below the observed distance,
and the p-value.
Gate. obs/null equals the values of S7 Table (0.501 and 0.479) to three decimals. If not, or if
the inputs are not on disk, stop RV20 and report; the two rows keep the printed bound.
Rule (fixed). Each row takes the stored p. If a stored p is above 1.0e-4, the revised texts
replace "p < 10^-4" for that test by the stored value. The rows stay in the family either way,
and no other result depends on RV20.

2026-11-21. Brief 8, amendment 3. Written by the adviser after the ruled table and item 8 of RESULTS_brief8_ruling.md had been seen.

## Brief 8, amendment 3 (2026-11-21): rulings on item 8 of the ruling pass, and the census

Written by the adviser on 2026-11-21, after the ruled table (190 entries, family 158) and item 8 of
RESULTS_brief8_ruling.md had been seen. The adviser knew when writing it that the eleven predictor
correlations of S1 Table take the family past 166, the headroom of T189, and that T95 has a
headroom of 178. Rules F1 to F6 and R0 stand; this amendment says what "prints" covers and how a
printed p with no row is classified.

Scope (clarifies F2 a and R0). "Reports" and "prints" cover a p-value printed anywhere in the paper:
the manuscript and its captions, S1 Text, S2 Text, a supporting table, or a figure panel. They also
cover a statement, made without a number, that a named comparison is significant, clears or beats
its null, or fails to. A p-value that only a result file stores stays outside under R0.

Census rules (fixed before the census is run). A printed p, or such a statement, that has no row is
classified by the first rule that fits.
P1. Counted once. It gets no row, and is noted in the row it belongs to, when it is (i) the same
    test as an inventoried row at a different number of permutations or draws; (ii) the same
    computation printed in a second place or under a second label; (iii) a computation that the
    paper presents as superseded by an inventoried row (the submitted footnote's ground for the
    unharmonized CellHint value); (iv) a sub-test of a row that the submitted footnote names as
    reporting a range or a bound over its sub-tests (T44, T47, T48).
P2. Sweeps and grids (F3). A cell of a sweep or grid over a parameter of one test (number of
    groups, subspace dimension, number of retained components, weighting, pair by dimension,
    per-type or per-split repeats) belongs to a pass-rate row, wherever it is printed. A sweep or
    grid that has no row gets one, outside the family.
P3. Magnitudes (R0, the ground of T62). A p attached to a correlation between two versions of the
    same per-type quantity, such as one ranking under two pipeline variants, where the paper's
    claim is the size of the correlation, gets a descriptive row outside the family.
P4. Everything else is a test of the paper and joins the family as its own row: one p for one
    hypothesis. A statement of significance without a number joins with its stored p. If no p is
    stored, the row is listed with that fact and reported.
P5. An item that fits no rule, or fits two that give different answers, is listed as borderline
    with both answers and the family under each. It is not applied.

Rulings on item 8. Each follows from the rules above.
A. The filtered transcription-factor pool against the expression-matched null (S1 Text line 100;
   p at the floor of 100,000 draws): JOINS (P4).
B. The unfiltered pool against the expression-matched null and against the joint null at 100,000
   draws: no row; noted in T93 and T94 (P1 i).
C. CellHint harmonization Level 3: no row; noted in T98 (P1 ii). The "original" CellHint
   correlation of S3 and S4 Tables (rho = -0.386, p = 0.156): no row; noted in T27 (P1 iii).
D. The cells of the Ward sweep that S10 Table prints at K = 5, 8 and 10 stay in T108 (P2). Its
   K = 1 anchor is T01 at 100,000 permutations (P1 i).
E. The eleven predictor correlations of S1 Table that have no row: JOIN, one row each (P4).
F. V2, G1, C1, G5, A4 and G4 are cited by the corrections file for a verdict, so each is part of
   this study (F6) and gets one row outside the family: F4 where no p is stored; F3 where its
   stored p-values are the cells of a grid; R0 otherwise.
G. Kendall's W: the supporting text gives W on the complete block with its p (T139) and prints
   neither the 17-type variant nor a range over both. Ruling 4 of amendment 1 stands.
Expected family before the census adds anything: 158 + 1 + 11 = 170.

Adjusted correlations (clarifies F1). An adjusted agreement is a correlation of rank residuals
after three covariates, so its p is the two-sided t p with n - 5 degrees of freedom, not the n - 2
of spearmanr. T131 to T134 and the adjusted rows of RV7 take that p, and the spearmanr p moves to
the note. Brief 8 reported that no row changes side of 0.05 either way, before or after correction;
the adviser knew this when ruling.

RV21 (T80, T81). The script behind Layer 1 with nested labels dropped divides the observed distance
by the mean of its null. The paper defines obs/null as the observed distance over the null median.
RV21 stores, for each of the two runs, the observed distance, the null mean, the null median, both
ratios and the p: from the stored null if it is stored, otherwise by repeating the run through the
code path of the submitted run with seed 42.
Gate. The ratio to the null mean equals the printed 0.521 and 0.544 to three decimals and, where
the run is repeated, the p equals the stored one. If not, stop RV21 and report.
Rule (fixed). The two rows and the revised texts take the ratio to the null median. The p stands.

Reading rules (unchanged; restated for the two rows near the line). The revised text gives T95 and
T189 with raw and corrected p and rests no claim on either. At a family of 167 or more T189 is
significant before correction only, and the text then says that none of the k = 1 cells before
rotation is significant after correction. T95 stays below 0.05 up to a family of 178; its status is
whatever the final family gives, and the text attaches no status word to it.
Sensitivity statement (replaces the number in amendment 1). The S13 footnote gives the widest
reading: the final family plus every stored or printed p-value that R0, P1 or P3 keeps out, among
the nine items of brief 8 and the items of this census. It names every row whose status differs
between the final family and that reading.
Guard. If the family exceeds 400, stop and report before anything else.

2026-11-21. Brief 8, amendment 4. Written by the adviser after the census, the final table and the six borderline items of RESULTS_brief8_census.md had been seen.

## Brief 8, amendment 4 (2026-11-21): the six borderline items, and the results that are not stored

Written by the adviser on 2026-11-21, after the census (544 lines), the final table (215 entries,
family 174) and the six borderline items of RESULTS_brief8_census.md had been seen. The adviser
knew when writing it that T95 stays below 0.05 up to a family of 178, that reading all six items
the larger way gives 182, and that the rulings below give 175. The rules of amendment 3 stand.

Rulings on the borderline items.
B1. The conserved-quartile configuration against the expression-matched random gene sets: JOINS
    (P4). The paper states this contrast as a distance from the distribution of the random sets
    ("more than 11 SD below"), which is a comparison with a null and is the comparison its claim
    about the conserved genes rests on. Its p is the bound (0 + 1)/(20 + 1) from the 20 stored
    ratios. The sentences "restricting the configuration to the top conservation quartile
    preserves the signal" belong to this row: the paper reports the restricted configuration as a
    contrast and not as an absolute effect (manuscript line 188), so no row is added for the
    restricted configuration against its own permutation null.
B2. The out-of-sample selected set against the 100 expression-matched random sets, in two
    directions: one pass-rate row (P2: repeats of one comparison over splits and directions),
    with the counts of RV23.
B3, B4. The label-shuffle cross-check, and the full gene space against the derangement null:
    the remaining cells of the derangement control, whose pre-specified cell is T218. One
    pass-rate row for the two (F3, P2), with T218 noted as the control's family member, as T67 is
    for the Ward sweep.
B5. The master-regulator enrichment within each protocol: one pass-rate row (P2: the same test on
    two subsets of the cells), two cells, from the two stored p-values.
B6. The hepatocyte-rigidity / drug-induced-liver-injury landmark test: OUTSIDE, no row. S1 Text
    places it in SCOPE.md as preregistered and unreported; it tests no claim of this paper (the
    ground of T62); and decision D6 holds tests of other questions in reserve, as F6 does for
    tests run after submission. The census line keeps this ground.
Expected family: 174 + 1 = 175.

T218 keeps its bound, p <= 1/1,001 from the stored count. The revised text says that the
derangement control has 1,000 draws and gives its corrected bound; it attaches no claim to it,
as S1 Text line 74 already does not.

RV22 (T216, T217, T220). The script analysis/conserved_contribution/block2_w3_tfcensus.py computes
the three comparisons and writes a result file that is not on disk. RV22 runs it as tracked (its
own draws and seed), reading the census file from the copy whose sha256 the gate 3 record holds.
Gate. The run reproduces the two values the texts print for the census: 1,217 genes in the
ortholog space with a defined C, and a median conservation percentile of 0.53 to two decimals.
If not, stop RV22 and report; the three rows stay without a p.
Rule (fixed). Each row takes the p the script computes for its comparison, one-sided for
enrichment as T93 to T95 take theirs; if the script computes another p, the row says which. The
sentences "shows no enrichment against the expression-matched background" (T216) and "sit at the
jointly matched null" (T217) stay if that p is 0.05 or more. If it is below 0.05, the revised
text states the enrichment with its raw and corrected p in place of the sentence, and the
sentence that the enrichment is "not of transcription factors as a class" is reworded to what
the numbers show. "Below the jointly matched one" (T220) stays if the census median is below the
median of the joint null; the row carries the script's p either way.

RV23 (the out-of-sample selection control). The scripts block1_form_a.py, block3_form_b.py and
item1_retention.py write three result files that are not on disk. They hold the numbers of S1 Text
line 76 and manuscript line 105: the forty comparisons with the full gene space and their margins
(median 0.121, minimum 0.092); the one hundred random sets and the two z values (-8.9, -12.4);
the retained share (median 90%, interquartile range 79% to 99%); and the three mean C values
(0.663, 0.730, 0.318). RV23 runs the three scripts as tracked, with their own seeds and inputs.
There is no stored run to reproduce, so there is no gate; the printed numbers are the comparison.
Rule (fixed). The values of this run are the values of record. Where a value equals the printed
one at the printed precision, the text stands. Where it differs, the revised text takes the value
of this run. "In every one of forty" and "below all one hundred" stay only if the counts are 40 of
40 and 100 of 100; otherwise the text gives the counts found. The pass-rate row of B2 takes its
counts from this run.

Reading rules (unchanged). The text attaches no status word to T95. The sensitivity statement of
amendment 3 stands, with the closed family in place of 174 and the widest reading recomputed.
Guard. If the family exceeds 400, stop and report before anything else.

2026-11-22. Brief 9. Written by the adviser after RESULTS_brief8_closing.md, its notes and its lookup, the closed table and the list of stale values had been read in full, and before any lookup or figure below existed.

## Brief 9 (2026-11-22): rulings after the closing pass, three lookups and the figure rebuild

Rulings after the closing pass. The adviser had read RESULTS_brief8_closing.md, its notes and its
lookup in full. Sriram agreed ruling 3 on 22 November.
1. Reading the per-donor aggregates in place from the other clone was within ground rule 4 of the
   closing brief. RV23 and T222 stand.
2. The record of the August result files (rv22_rv23_earlier_runs) is accepted as an output. "No
   stored run" was true of the repository only. No ruling changes.
3. No null is drawn for each set in the census and marker comparisons. T216, T217 and T220 keep the
   p of the submitted script, with the note that its null sets are those drawn for the 73
   regulators. The revised text keeps the three statements, gives both medians and says which
   background sets the comparisons use.
4. The S13 footnote gives 330 as the widest reading and names T95 as the one row whose status
   differs there.
5. Sign convention. A correlation with the per-type Procrustes residual is given against the
   residual itself, as was done for T60 and T61. T49 takes +0.058. T50 is checked by lookup L9(b)
   and takes the sign it has against the residual itself. No p changes.
6. T223 keeps two cells.

Lookups (rules fixed before they are made).
L9(a) Marker list and gene space. Counts only; no enrichment and no null is computed. If the
   gene_symbol values of the marker list include entries that are not single gene symbols, the
   lookup reports how many further genes of the gene space a split of those entries would give.
   The adviser then rules whether T217, T34 and T35 are run again, with a reading rule fixed first.
L9(c) Which release of CellMarker the marker list comes from. The paper cites the release whose
   published counts the raw downloaded file fits, and names the address that the record of the
   download shows. Published counts: first release (Zhang et al. 2019), 13,605 human markers in
   467 human cell types and 158 human tissues; CellMarker 2.0 (Hu et al. 2023), 83,361 entries,
   2,578 cell types and 656 tissues over human and mouse. If the raw file cannot be read, or its
   counts fit neither, the paper names the address and the download date and says that the release
   was not recorded.

Figures. No analysis is run. Two stored runs may be repeated, each through its own code path and
seed, only to store an array that a figure needs: the null draws of RV11 (Fig 1D) and the
per-replicate values of the simulation sweep (Fig 4C). Each repeat must return its stored values
exactly. If it does not, the panel is not built and the difference is reported.
Every number that a figure draws or prints is read from a result file when the figure is built.
A label that states something about several values ("all p < 10^-4") is computed from those values,
and the build stops if the statement is false.
Fig 3: a bar is hatched when its row in s13_inventory_closed.csv has the status "significant
before correction only". Hatching no longer marks a failed replication.

2026-11-22. Brief 9, amendment 1. Written by the adviser after RESULTS_brief9.md, LOOKUPS_brief9.md and the notes had been read in full and every revised figure had been looked at.

## Brief 9, amendment 1 (2026-11-22): the marker list, its release, one more repeat and the figure changes

Written by the adviser after reading RESULTS_brief9.md, LOOKUPS_brief9.md and the notes in full, and after
looking at every revised figure.

Rulings on the lookups.
1. L9(c). The raw file has 467 cell names, 158 tissues without "Undefined" and 13,605 markers, all human.
   These are the counts of the first CellMarker release. By the rule fixed in brief 9 the paper cites Zhang et
   al. 2019, names http://xteam.xbio.top/CellMarker/ and the download date of 16 March 2026, and does not say
   "2.0".
2. L9(b). T49 takes +0.058 and T50 +0.429, in the inventory and in S1 Text. No p changes.
3. L9(a). The submitted scripts match a whole cell of the list, so 256 of its genes entered where 612 are
   named. This is a defect of the join and it is corrected: T217, T34 and T35 are run again with the list split
   (RV24, RV25). Each row keeps its number and the family stays 175.

RV24 (T217). The submitted script through the mirrored code path of RV22, with one further change: each
gene_symbol value is split by the rule of lookup L9(a) (brackets removed, split on commas, blanks trimmed)
before it is matched. Everything else is as in RV22, including the null sets (ruling 3 of brief 9 stands).
Gate. With the split switched off the run returns RV22's stored values for T217 exactly: 232 genes, the
observed median, the null median and the count. If not, stop RV24.
Stored: the number of marker genes with a defined C, how many of them are census genes, the size of the set
once those are removed, its median percentile, the median and the 2.5th and 97.5th percentiles of the 50,000
joint-null medians, the count and the script's p; and the same against the expression-matched null.
Reading rule (fixed). The text gives the two medians. "Sit at the jointly matched background" stays if the
set's median lies between the 2.5th and 97.5th percentiles of the joint-null medians. Below that range the text
says "lie below". Above it the text says "lie above", and the sentence of S1 Text line 80 on annotation markers
is reworded to say by how much. T217 takes the values of this run and the script's p, and its note keeps the
submitted ones.

RV25 (T34, T35). scripts/cellmarker_35type_rerun.py through a mirrored code path with the same split.
Gate. With the split switched off the run returns the stored fold and p of both rows exactly. If not, stop
RV25.
Rule (fixed). The two rows take the fold and p of this run, and their notes keep the submitted ones. No
sentence of the paper depends on either. A change of status after correction is reported.

A third repeat. The corrected pan-Census run (RV10) may be repeated through its own script and seed to store
its null draws for S2 Fig F, on the terms of the two repeats of brief 9: the observed distance, the null median
and the p must equal the stored ones exactly.

What the adviser knew when ruling: the counts of lookup L9(a) (765 entries after the split, 612 in the gene
space, 73 of them census genes and 539 not), and nothing about the conservation scores of the added genes.

2026-11-22. Brief 10A. Written by the adviser after RESULTS_brief9_pass2.md, its notes and s13_inventory_closed_v2.csv had been read in full, and before any file of the review copy existed.

## Brief 10A (2026-11-22): review copy of the revised paper, built by copy

No analysis is run and no result changes. The revised manuscript, supporting text, tables and
submission-system fields are assembled by copy under docs/submission/plosone/revision/ from two
input files written by the adviser (MAIN_TEXT_PROPOSED.md, SUPPORTING_TEXT_PROPOSED.md) and from
stored result files. The submitted files, their pins and their builders are not changed. A later
brief makes the revised files the canonical ones, after the author's review.

Rules fixed before the build.
1. Text is applied mechanically. A string to be replaced must occur exactly once where the input
   file says it is. If one does not, nothing is applied to that file and every such string is
   reported.
2. Every value in a table built here is read from a stored result file by a script. A value with
   no stored result is left empty and listed.
3. Each point of the "to confirm" lists is answered as holds, does not hold or cannot tell, with
   the file that shows it. A point that does not hold is reported. The text is not changed to fit.
4. S13 Table is the closed table s13_inventory_closed_v2 with every value unchanged. Its wording
   for readers carries no identifier of a plan block, an amendment, a ruling or a lookup.
5. References are numbered in order of first citation in the revised text.

Proposed by the adviser on 22 November for the author's review; the review copy is built with
them.
a. The drug-target test (T51, T52) stays counted and is no longer reported. The note on its two
   rows says that its inputs cannot be reconstructed from the deposit, and both availability
   statements drop its entry.
b. The Data Availability statement held in the submission system is revised with the Methods
   section: the marker list is the first CellMarker release, the transcription-factor census gets
   an entry, the Andrews data are read through the Census, and pan-Census gets an entry of its own.
c. The citation of the standardization summary in Methods becomes S8 Table.

2026-11-22. Brief 10A, amendment 1. Written by the adviser after RESULTS_brief10a.md, TO_CONFIRM_brief10a.md and IMPLEMENTATION_NOTES_brief10a.md had been read in full, the three revised text files compared with his own assembled copy and every row of tables/src/s13_public_text.csv read.

## Brief 10A, amendment 1 (2026-11-22): second issue of the input files

No analysis is run and no result changes. The review copy is rebuilt from the second issue of
MAIN_TEXT_PROPOSED.md and SUPPORTING_TEXT_PROPOSED.md, in which the adviser corrected the
statements that TO_CONFIRM_brief10a.md and RESULTS_brief10a.md showed to be wrong or inexact.
Nothing becomes canonical.

Rules 1, 3, 4 and 5 of the brief 10A block stand. Rule 2 is amended in three places, each fixed
here before the tables are rebuilt.
1. S10 Table. The number of within-group relabelings of a row is the product of the factorials
   of its group sizes. It is written for every row that shows group sizes, by exact integer
   arithmetic from those sizes, and must equal the stored number, and its logarithm the stored
   logarithm, wherever the result file stores one.
2. S13 Table. For the 155 entries added in revision the cells Status and Figure/Table are
   written by the adviser, in S13_PUBLIC_CHANGES.csv, with the other changes of public wording
   that file lists. Status follows the Label of the closed table: "Post hoc" where the label is
   post hoc, "Post hoc in part" for the two sweeps labelled so, a dash otherwise. No number of
   the closed table changes.
3. S15 Table. The bootstrap interval of the four correlations of the Procrustes residual is not
   stored. Those eight cells carry the dash that the table uses for a cell with no value, and
   the caption says which measures have a bootstrap interval.

Proposed by the adviser on 22 November for the author's review; the review copy is built with
them.
d. The primate cortex series behind half of S16 Table (Jorstad et al. 2023; analysis/redteam/
   gate2) is described in S1 Text section 20 and named in Methods and in both availability
   statements. The submitted paper cites its publication and did not use its data.
e. The sentence on detection power in Methods and the caption of S1 Fig, panel C, name the
   signal at which the stored power curve holds the rate.
f. The Data Availability statement names the two Enrichr libraries that supplied the
   niche-adaptation gene sets and the MSigDB set that supplied the housekeeping genes.

2026-11-22. Brief 10A, amendment 2. Written by the adviser after RESULTS_brief10a_pass2.md, TO_CONFIRM_brief10a_pass2.md and IMPLEMENTATION_NOTES_brief10a_pass2.md had been read, the three rebuilt text files compared with his own assembled copy, and the five changed tables and the declarations checked against his files.

## Brief 10A, amendment 2 (2026-11-22): third issue of the input files, and a review PDF

No analysis is run and no result changes. The review copy is rebuilt from the third issue of
MAIN_TEXT_PROPOSED.md, SUPPORTING_TEXT_PROPOSED.md and S13_PUBLIC_CHANGES.csv. Nothing becomes
canonical. The rules of the brief 10A block and of amendment 1 stand.

Agreed by the author on 22 November:
g. Where the text said that the ranking by Procrustes residual is "not reproducible across
   atlases", it says that the ranking "does not reproduce across atlases": the heading of
   Results 4, the title of Fig 4 and four sentences. No number and no other claim changes.
h. Enrichr and Reactome, named in Methods since the second issue, are cited there (Kuleshov et
   al. 2016; Milacic et al. 2024). The reference list has 38 entries.

Corrections of wording that the report of the second build called for:
i. S13 Table. Item 8 of the footnote names the third value of Status, "Post hoc in part". The
   notes of T209 to T213 say whether the row's basal-ganglia values were computed on the stored
   values of the matrix as distributed, on values converted from them, or on both, as item 3 of
   TO_CONFIRM_brief10a_pass2.md found. No number of the closed table changes.

Added to the review folder as reading aids:
j. Table 1 of the marked-up copy takes the column widths of the revised copy.
k. A PDF of the revised manuscript with the revised figures, built by a copy of
   docs/submission/plosone/build_review_pdf.py. The canonical script is not changed.

2026-12-09. Brief 11B. Reading rules written by the adviser before any file of a raw matrix was downloaded.

## RV26: the raw matrix of the basal-ganglia release against the recovered counts (a check of the source)

Written by the adviser on 2026-12-08, after reading analysis/redteam/gate2/FEASIBILITY.md lines 115
to 118 (the same release has a raw matrix, 17.16 GB, which was not downloaded; newer releases
exist), rv5_bg_counts_recovery.json (provenance.counts_file_in_same_release), and the release file
lists of the Allen Brain Cell Atlas as a web reading tool showed them on 2026-12-08 (bytes and
checksums of the log2 and raw files of version 20250630; the dataset re-released under the name
HMBA-10xMultiome-BG-Cross-Species, version 20261031). No value of any raw matrix had been seen by
the adviser.

Why. The revised paper says that the atlas is distributed as a matrix of transformed values and
that integer counts were recovered from it (RV5). The same release distributes a second matrix,
labelled raw. The paper must say what that matrix holds and how the recovered counts relate to it.

Data. R1: HMBA-10xMultiome-BG-Aligned-raw.h5ad of version 20250630, from the public bucket of the
atlas, with the checksum that its release file list gives. The recovered counts of RV5,
data/revision/rv5/aligned_counts_20250630.h5ad (1,896,133 nuclei x 16,630 genes). If rule (c) or
(d) applies, R2: HMBA-10xMultiome-BG-Cross-Species-raw.h5ad of version 20261031.

Design. Rows are matched by cell label and columns by gene identifier. Differences between the two
files in the set of nuclei or of genes are counted first. Then every stored value of every matched
nucleus is compared, and positions stored in one matrix and not in the other are counted.

Reading rules (fixed).
(a) R1 holds whole numbers, has the same nuclei and genes, and equals the recovered counts in every
    value: the paper states that the recovered counts equal the raw counts of the release.
(b) R1 holds whole numbers and differs in any value, nucleus or gene: the differences are reported
    by number, size, species, donor and gene, and the test stops there. Until the adviser has read
    the report, the paper may not describe the basal-ganglia values as computed from the atlas's
    counts without qualification. Whether any value is recomputed is decided in a new amendment,
    written before any recomputation.
(c) R1 does not hold whole numbers: what it holds is reported (whether it equals ln(1 + CPM) of the
    recovered counts over the 16,630 genes, which the forward transform of RV5 implies, to a
    relative error of 1e-5 in every stored value), and R2 is then compared under rules (a) and (b).
    The paper says what each raw matrix holds.
(d) R1 is no longer served: R2 is compared under rules (a) and (b), and the paper says that the
    raw matrix of the release analysed could not be obtained.
In no case does this test change a result file of the paper, the recovered counts, or any file of
the basal-ganglia repository.

2026-12-10. Brief 10A, amendment 3. Written by the adviser on 2026-12-09, after the author accepted two lists of cuts and after the lookup of 9 December (TISSUE_PAIR_LOOKUP.md).

## Brief 10A, amendment 3 (2026-12-09): fourth issue of the input files

No analysis is run under this amendment and no result changes; RV27 has a block of its own. The
review copy is rebuilt from the fourth issue of MAIN_TEXT_PROPOSED.md, SUPPORTING_TEXT_PROPOSED.md
and S13_PUBLIC_CHANGES.csv. Nothing becomes canonical. The rules of the brief 10A block and of
amendments 1 and 2 stand.

Agreed by the author on 8 December:
l. Twenty-nine cuts: 15 in Results, one paragraph of Methods and 13 legends of supporting
   captions. A cut removes words that another place of the paper already holds. Three sentences
   that had Results as their only place move to S1 Text (sections 4 and 21). Three details
   leave the paper, and none carried a claim: six numbers of the hepatocyte example, one
   quotient in the legend of S4 Fig, and a note on the third level in the legend of S4 Table.
m. The caption of S5 Table names the two scripts that implement the selection.

Corrections and sentences made exact by the adviser:
n. Methods, length control: "0.15 to 0.25 before" (the unrounded value is 0.2547); "0.05 or less"
   in the human-mouse pair after the projection; the raw-base-pair sentence ends "wherever the
   un-residualized statistic did".
o. Methods, pre-specification: the plan of every test was committed before its result, and each
   amendment says what had been seen when it was written (Part L1 of the 10B lookup).
p. Data and code availability: the four per-donor aggregate files (item 2 of the brief 11 lookup).
q. S13 Table: nine rows that had no source get the file and field that hold their value (Part L2
   of the 10B lookup). No number of the closed table changes.
r. S1 Text section 15 describes the within-species tissue-pair control of S2 Fig panel E, which
   the submitted texts used and did not describe (TISSUE_PAIR_LOOKUP.md of 9 December). The legend
   of S2 Fig says "uncorrected permutation p" where it said "significant", says what the
   self-comparison and the null of the panel are, and points to S1 Text.
s. Panel E of S2 Fig points to S1 Text. The heading it named stands in no version of the PLOS ONE
   texts (Part C of the same lookup). No value of the panel changes.

A value that the text no longer prints is not thereby removed from a table or a figure.

2026-12-10. Brief 10A, fourth pass, Part 8. Reading rules written by the adviser before any exact p-value of these pairs was computed.

## RV27: exact p-values for the six-type pairs of the within-species tissue-pair control (entry T18)

Written by the adviser on 2026-12-09, after reading TISSUE_PAIR_LOOKUP.md (the lookup for the fourth
issue, 2026-12-09): the control behind panel E of S2 Fig tests each of its 24 pairs of tissues with
10,000 random relabelings; 11 pairs share exactly six types, for which only 720 relabelings exist;
two of them hold a stored p below 1/720. The stored distances, ratios, p-values and counts of draws
of all 24 pairs had been seen. No exact p-value of any of the 11 pairs had been computed or seen.

Why. Methods and S1 Text section 23 say that the p-values of the tests on six landmarks are exact.
That holds for the four comparisons enumerated under brief 7 and not yet for these 11 pairs.

Data and code. The cells of the primary analysis as rebuilt in Gate 1 (data/redteam_gate1/),
normalized as the primary pipeline normalizes them. The functions of
analysis/expanded_negative_controls/expanded_negative_controls.py, imported unchanged, with its
constants: compute_tissue_centroids, enumerate_tissue_pairs, _pca_and_procrustes,
_procrustes_distance_silent.

Gate (fixed). The rule of the control must return the 24 pairs of within_species_pairs.csv and no
other, each with the stored number of types and of components. The recomputed distance of every
pair must equal the stored one within a relative 1e-5, and the recomputed ratio, with the stored
seeds, within a relative 1e-4. If any pair fails, nothing is enumerated, and the paper states that
the 11 pairs were tested by random relabelings and that their p-values are approximate.

Test. For each of the 11 pairs with six types, the distance for all 720 orderings of the rows of
the second matrix, after the PCA of that pair. m is 1, for the identity, plus the number of the
other 719 orderings whose distance is at or below the observed distance times (1 + 1e-9). The
exact p-value is m/720.

Reading rules (fixed).
(a) A six-type pair passes when its exact p-value is below 0.01, that is when m is 7 or less. The
    13 pairs with more than six types keep their stored p-value. The number of pairs that pass, of
    24, is reported whatever it is, and the legend of S2 Fig, S1 Text sections 15 and 23 and entry
    T18 of S13 Table take it.
(b) Entry T18 stays a pass rate outside the inferential family. The family does not change.
(c) The stored ratios, their mean of 0.466 and the count of 17 pairs at or below the cross-species
    value are not replaced: the recomputed ratios serve the gate only.
(d) No stored result file of the control is changed.

2026-12-13. Brief 10A, amendment 4. Written by the adviser on 2026-12-13, after the fourth pass (RESULTS_brief10a_pass4.md, tip c13e86f) and brief 11B (RESULTS_brief11b.md, commits ed915c4 and 04b9a52).

## Brief 10A, amendment 4 (2026-12-13): fifth issue of the input files

No analysis is run under this amendment and no result changes. The review copy is rebuilt from the
fifth issue of MAIN_TEXT_PROPOSED.md, SUPPORTING_TEXT_PROPOSED.md and S13_PUBLIC_CHANGES.csv.
Nothing becomes canonical. The rules of the brief 10A block and of amendments 1 to 3 stand.

Results written into the text, each under the reading rule that was committed before it:
t. RV26 (brief 11B), rule (c) and then rule (a) for the raw matrix of version 20261031. The text
   names the analyzed matrix by its version (20250630, the log2 file), says what the file labeled
   raw in that version holds (ln(1 + CPM), not counts), and states that the recovered counts equal,
   in every value, the integer counts of the raw file of version 20261031. Places: Results 2,
   Methods (primate replication), Data and code availability, S1 Text section 22, and the note of
   entry T185 of S13 Table. The inventory keeps its 219 entries: the comparison is recorded under
   the entry of the counts recovery. No value of the closed table changes.
u. RV27 (fourth pass, Part 8), rule (a): the gate passed, the 11 six-type pairs were enumerated,
   and 20 of 24 pairs pass, the same pairs as by the stored p-values. S1 Text sections 15 and 23,
   the legend of S2 Fig and the note of entry T18 say which p-values are exact. By rules (b), (c)
   and (d) entry T18 stays a pass rate outside the family, its value and its count stay, and no
   stored file of the control changes.

Sentences made exact by the adviser after the points of the fourth pass:
v. S1 Text section 21: the single strongest gene is compared with the unadjusted run on all cells
   (point 4).
w. Data and code availability, and the same sentence of the declarations: the result files are in
   the outputs deposit with the four per-donor aggregate files that the out-of-sample check and
   the build of Fig 5 read; the other aggregates are written by the deposited code (point 1).
x. The header of the copy of the script that builds Fig 5 says what the copy does (point 7). No
   figure changes by it.

y. The author read the review copy of 12 December and has no marks of his own.

Corrections of 13 December, made by the adviser on reading that copy against its figures and
tables. None changes a result, a value of a table or a number of the closed inventory:
y1. Legends say what their panels show: Fig 1 (the distance as panel D prints it), Fig 5 (the two
   reference lines of panel D), S1 Fig (panels C, D and E, and where the key to the colors of
   panel B stands), S2 Fig (panel A), S4 Fig (the one within-human comparison that it shows).
y2. S1 Fig, panel E: the label of the dashed line at 200 cells per type, which the source typed as
   "real sample size (~200 cells/type)", becomes "200 cells/type". The primary analysis keeps a
   type with at least 500 cells per species and caps it at 2,000, so the old label was not the
   sample size of the real data. No value that the panel draws changes. S1 Fig is rebuilt from
   its review-build script; no other figure changes.
y3. Text: S1 Table and S9 Table are cited in the main text; the two standardization schemes are
   defined where Methods first names them; the sentence on four rows of the family says what
   sets them apart; the hepatocyte positions in the four replication pairs are given in words;
   two long sentences are divided; one range of cell counts is given in numbers.
y4. Spelling is American in the three texts, in the public wording of S13 Table and in Section 1
   of the declarations.

Decided by the author on 11 December:
z. Section 3 of the declarations file takes the competing-interests statement that the submission
   system of the journal has held since submission. The file said that there were none.

z2. Data and code availability and the declarations cite the DOI that the author reserved on
    12 December for version 2 of the basal-ganglia deposit, 10.5281/zenodo.25124411. It is
    registered when that version is published; nothing is published under this amendment.

2026-12-13. Brief 10A, amendment 5. Written by the adviser on 2026-12-13, after the send-back of the fifth pass (RESULTS_brief10a_pass5.md, tip fff6f32).

## Brief 10A, amendment 5 (2026-12-13): closing step of the fifth pass

No analysis is run under this amendment and no result changes. Nothing becomes canonical.

a. Ruling on stop point 7 of the fifth pass. The header of figures/src/make_figure7.py is the
   docstring of the module, so the test of Part 4, step 3, as the brief worded it, could not be
   met by any correction of the header. The test is read by its purpose, that no code changed:
   the syntax tree of the script with the module docstring left out is the same before and
   after, and the diff shows the lines of item 7 and no other. The record of the fifth pass
   shows both. The stored patch is applied, and item x of amendment 4 is thereby carried out.
b. Point 10, row 2, of the fifth pass. The legend of S2 Fig gives the smallest correlation of
   panel A as 0.755: the stored value, 0.7554621848739497, at three decimals. The legend
   printed 0.756, as the submitted legend did, the rounding of a value already rounded to
   0.7555. No other place of the paper prints the number. This is the sixth issue of
   SUPPORTING_TEXT_PROPOSED.md; MAIN_TEXT_PROPOSED.md and S13_PUBLIC_CHANGES.csv are not
   reissued.
c. Point 17, row 2, of the fifth pass: no change. The sentence of line 95 cites S1 Table and
   S1 Text together, and the two hold every factor that it names.
d. Point 19 of the fifth pass. The comment over the label of panel E in
   figures/src/polish_figS7.py is brought into line with the label. A comment is not in the
   syntax tree, and no figure changes by it. The word "analysed" in a note of Section 7 of
   the declarations is left: the note is not text of the journal's form.

2026-12-14. Brief 10B. Written by the adviser after PROMOTION_LOOKUP.md and DEPOSIT_LOOKUP.md had been read, and before any canonical file was changed.

Promotion runs no analysis and computes no new value. (1) A canonical file of the paper is replaced only by a byte copy of the file of the review copy that the author signed off; the md5 of every pair is recorded. (2) An expected value of reproduce/validate.py is changed only to a value that a tracked result file holds and that the revised paper prints for the same quantity; where the file and the paper disagree at the digits printed, neither is changed and the check is reported. (3) A check is removed only if the revised paper no longer reports its quantity and the check reads a result file that the revision superseded; every removal is listed with its reason. (4) A constant of a test is changed only to the value of the promoted file it pins. (5) The DOCX built from the canonical text must hold the same document part as the review DOCX that the author signed off; if it does not, promotion stops.

2026-12-14. Amendment to the block of brief 10B: the adviser's rulings on its results, written before any of the checks they concern was changed. (a) In rule 2, a value that a figure of the paper draws counts as printed where the record of the figure ties the drawn value to a field of a tracked result file; gate 1 held such a value when the paper was submitted (check 230), and the table of brief 10B lets checks 219 and 221 stand on values that are drawn. (b) A check on a statement that the revised paper makes of a recomputed analysis reads the file of that recomputation where it stores the quantity. Where that file stores the two ends of an interval and no flag for the statement, the check reads the end that decides the statement and expects it as Table 1 prints it. (c) A check whose quantity the revised paper no longer reports, and whose file the revision did not supersede, stays as it is in file, field and expected value, in the class "no longer reported", as checks 63 and 135 do, and its reference text says so. Rule 3 stands as written and no check is removed. (d) Checks 72, 105 and 203 stay as they are: they pin three stored copies of the ratio of the run with 10,000 permutations to the same value. (e) The marked-up DOCX and the upload set stay as brief 10B built them.

## Brief 12 (issued 2026-12-14): the numbers of the texts, read against the stored values

No analysis is run under this block and no result changes. Nothing of the paper is changed
under it: a number that does not agree is reported, and the text is corrected afterwards
through the inputs of the text build.

What is read. Every number written in digits in docs/submission/plosone/manuscript_combined.txt
outside its reference list, in S1_Text.txt, in S2_Text.txt and in docs/declarations.txt, as
promoted. Numbers written as words are not read.

Kinds. Each number is one of: a citation; a label (the number of a figure, table, section,
panel, item or line); a date, a version or an identifier; a parameter (a setting of a method
that a script or a configuration file holds); a result (anything else that a tracked file can
confirm about the data or about an analysis: a statistic, a p-value, a count, a percentage,
an end of an interval, a bound, an extreme, a rank).

Which numbers get a source.
(i)   Every result in a sentence that is new or changed against the paper as submitted (the
      files at commit 4b2d14b). Citations in square brackets are left out of that comparison,
      since the revision renumbered the references.
(ii)  Every result in a sentence that states a bound or an extreme, new or not.
(iii) A result in a sentence unchanged since submission, where a check of gate 1, an entry of
      the closed inventory, a record of figure_values.json or a row of CROSSWALK.md names its
      file and field. The other results of unchanged sentences are counted as "unchanged
      since submission, not read again".
(iv)  A parameter in a new or changed sentence is held against the script or the file that
      sets it. Other parameters are counted.

The source of a number is a tracked file and a field of it, or a cell of a deposited table,
that the sentence is about. Agreement of digits with some stored value is not a source. Where
a value is stored at full precision and also rounded, the full-precision value is the source.

The reading rule.
1. A value printed with d decimals, or with s significant digits where it is printed with a
   power of ten, agrees if it is the stored value rounded to that precision, half away from
   zero. Where the stored value lies within 1e-9, relative, of the midpoint between two
   printed values, either agrees, and the row is marked as a tie.
2. A bound ("at most", "at least", "no more than", "up to", "below", "above", "under",
   "over", "within", "exceeds", "<", ">" and the like) is read literally: it agrees if the
   stored value, at full precision, satisfies it. A stored 0.0355 is not "at most 0.035".
3. A range ("from a to b", "between a and b", "a to b" written with a dash) agrees if a and b
   agree, by rule 1, with the smallest and the largest stored value of the set that the
   sentence names.
4. A count ("n of m", "n types") agrees if it equals the stored count.
5. A percentage agrees, by rule 1, with one hundred times the stored fraction, or with the
   stored percentage.
6. A value given as approximate ("about", "roughly", "nearly", "~" and the like) is held to
   rule 1 at the precision printed. Where it fails rule 1 it is reported as "approximate,
   not the rounding", with the stored value, and is not counted as a disagreement.
7. A number that the sentence derives from stored values (a difference, a ratio, a sum, a
   mean or a median of values that it names) is computed from the stored values at full
   precision and then held to rules 1 to 6. The row gives the formula.
8. A statement that p lies below a bound agrees if the stored p lies below it.

Outcomes. agrees; agrees (tie); does not agree; approximate, not the rounding; no source
found; unchanged since submission, not read again; not read (a citation, a label, a date, a
version or an identifier; a parameter outside a new or changed sentence).

Two controls decide whether the census works, and are read before its results are used.
S1 Text, line 106, "narrower in 19, by at most 0.035": the largest stored narrowing is
0.0355171 (analysis/redteam/revision/rv6_bg_quoted_numbers.json), so the number must come
out as "does not agree", by rule 2. Manuscript, line 340, "0.755": the stored value is
0.7554621848739497 (output/validation/pca_sensitivity/pca_sensitivity_results.json), so the
number must come out as "agrees". A census that gives either control another outcome is not
used.

Records, under analysis/redteam/revision/: one script, brief12_numbers_census.py; the table
of sources that it reads, brief12_numbers_sources.csv; and what it writes,
brief12_numbers_census.csv (one row for each number) and brief12_numbers_census.json (the
counts).

## Brief 11, closing step (issued 2026-12-17): the corrections after brief 12, and the release made again

No analysis is run under this block, no figure and no table is built, and no result file
changes. A text changes only through its input file and by the scripts of the text build.

a. The corrections. Brief 12 read the numbers of the four texts against the stored values
   (RESULTS_brief12.md). The ten numbers that it reports as "does not agree" are corrected,
   and three approximate values of S2 Text are given as ranges. Each corrected number is
   read by the reading rule of the block of brief 12, which is not changed, against the
   stored value named here:
   1. S1 Text, line 106: "by at most 0.036". Stored: 0.03551710426091259, the largest of the
      19 narrowings (rv6_bg_quoted_numbers.json). Point 2: the value is at most 0.036.
   2. S1 Text, line 124: "+0.79" and "0.86". Stored: 0.7948817261477134 and
      0.8649609219607093 (rv16_same_species_baseline.json). Point 1.
   3. S1 Text, line 132: "+0.60" and "+0.67". Stored: 0.6046218487394959 and
      0.6747899159663866 (v4_plant_mechanics.json). Point 1.
   4. S1 Text, line 100: the last bin of the histogram of Fig 5A is described by its lower
      edge, "0.974". Stored: 0.9738335417259514 (breadth_sensitivity_results.json,
      figure_5A_terminal_bin.lower_edge). Point 1. The 221 genes are the stored count of
      that bin, as before.
   5. S1 Text, line 100: "0.9% detected in five or fewer types". Stored: the share of the
      conserved set at five or fewer types (breadth_sensitivity_results.json,
      conserved_set.frac_breadth_min_le_5; 34 of 3,985). Point 5.
   6. Manuscript, line 188, and S2 Text, line 13: "0.3% to 1.2%" of the squared norm.
      Stored: the six shares of l5c_loading_length_definition.json
      (trees.recovered_counts_mirror: three primate pairs by the two length directions,
      centered-log form, loading before the projection), from 0.33296398716327985 to
      1.204178722439913 per cent. Points 5 and 3: the smallest gives 0.3, the largest 1.2.
   7. Manuscript, line 352: "20 types in ≥2 of the 6". Stored: sheet 2 of S1 Table; the
      types whose column n_replications is 2 or more are 20. Point 4. The second "6" of
      the line is the number of rank columns other than the primary, as the first is.
   8. S2 Text, line 13: "0.40 to 0.41", "0.56 to 0.58" and "between 0.15 and 0.25".
      Stored: the pooled correlations of the three primate pairs (rv6_bg_quoted_numbers.json,
      sides.recovered_counts.length_regression). Unscaled, canonical transcript length:
      0.3987629527244023 to 0.4132325295581829. Unscaled, genomic span: 0.5626458859483322
      to 0.5840658324114181. Per-gene standardized, both length measures:
      0.15260227576213065 to 0.2546782778972407. Point 3.
   If a stored value at the tip is not the value given here, nothing is built and the
   step stops. No other number of the four texts changes.

b. The build. The two input files are reissued: SUPPORTING_TEXT_PROPOSED.md (seventh
   issue; six entries differ) and MAIN_TEXT_PROPOSED.md (sixth issue; one entry, M166).
   The texts are built again from the submitted files of commit 4b2d14b by the unchanged
   scripts of the text build, in an export of the tip and never at the canonical paths of
   the clone. The adviser ran the same scripts on the same inputs before this block was
   written; the built texts must have these md5: manuscript_combined.txt
   499a9d7352069b313420019ba55901f2, S1_Text.txt 074caa73451929b6e89b0f37e477bced,
   S2_Text.txt d8a51bb95fa6e32db07305990a19ccc8. They differ from the texts of the tip in
   seven lines (manuscript 188 and 352; S1 Text 100, 106, 124 and 132; S2 Text 13) and in
   those lines only as list a gives it.

c. What follows the texts. The promotion of the three texts, their three checksums in
   reproduce/MANUSCRIPT_MD5, the reference text of each check of gate 1 that quotes a
   corrected sentence (one is known, on the ontology restriction), the two Word files and
   the upload set follow, each by its script.
   No expected value, file or field of a check changes. The reading copy under
   revision/review/ is the copy that the author signed off on 13 December and is not
   built again: the document part of the clean Word file differs from that of the
   signed-off review file in the two corrected places of the manuscript and nowhere
   else, and the author approved both on 17 December.

d. The census made again. brief12_numbers_census.py is run again on the four texts at
   the new tip, with its table of sources brought up to the corrected sentences and with
   its first control set to the corrected sentence (S1 Text, line 106, "0.036", outcome
   "agrees"); the second control stays. The reading rule and every other row of the table
   stay as brief 12 left them. Fixed before the run: (1) no number has the outcome "does
   not agree"; (2) every number of list a has the outcome "agrees", by the point named
   there; (3) every number on a line that the corrections do not touch has the outcome,
   the source and the stored value that the census of brief 12 gave it. If one of the
   three does not hold, the census is reported as it came out and nothing is released.
   The tables of brief 12 stand in the history at commit fde0040, and RESULTS_brief12.md
   reports them.

e. The release. The release commit of 14 December (0ed4547) is superseded: its archives
   were never uploaded or published. RESULTS_brief11.md, deposit_listing_0ed4547.csv and
   deposit_statements_at_release.csv describe that commit and stand as records. The
   release is made again by the rules of Part 5 of brief 11, from the commit that closes
   this step, and the records of the new release are committed after it.

### Amendment of 2026-12-17 to the block of the closing step: the rule on the document part of the clean Word file

Committed before the change that it allows. build_manuscript_docx.py (its check 4) and
build_upload_set.py held the rule of brief 10B in its first form: the document part of the
clean Word file must be, byte for byte, the document part of the review file that the
author signed off on 13 December. After the two corrections of list a in the manuscript
(lines 188 and 352), which the author approved on 17 December, the two parts differ, as
point c of this block says, and both scripts stop.

The rule is restated, and nothing else in the two scripts changes: the document part of
the clean Word file must have the md5 fb609009f6a651efd0d7bacabc00303f. That is the
document part of the file built from the promoted manuscript (md5
499a9d7352069b313420019ba55901f2). It differs from the document part of the signed-off
review file in the two corrected paragraphs and nowhere else; the results of the closing
step show the comparison. The review file stays as the record of the sign-off, and the
clean Word file of 14 December no longer passes.
