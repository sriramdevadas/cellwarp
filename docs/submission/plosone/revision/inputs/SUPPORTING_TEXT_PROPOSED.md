# PONE-D-26-42571: supporting text and captions, proposed in full

Drafted by the adviser on 2026-11-22 for the revision. Four parts: S1 Text sections 1 to 7; S1 Text sections 8 to 13; the new S1 Text sections 15 to 23 with the S2 Text changes; and the supporting captions with the S13 caption and footnote. Each part ends with the points to confirm against the record when the review copy is built.

**Second issue.** This file replaces the first issue, which brief 10A applied (sha256 `bb3bc985...fc95e`). It is applied to the submitted files in the same way. The entries that differ from the first issue are listed here; every other entry is word for word that of the first issue. No value stands in square brackets any more.

Changed since the first issue:

1. S1 Text line 52: the last sentence gives the three stored percentages, and the bracket is gone.
2. S1 Text line 62: the parenthesis in the first sentence names the one test that is not a correlation.
3. S1 Text line 88: the agreement of the two correlation distances on the donor halves, which Results 4 cites from S1 Text.
4. Section 16: every correlation at three decimals, as S15 Table has them; the sentence on the bootstrap interval; the Euclidean distance on Sun2023 named among the results significant after correction; and the correlations with distinctiveness, which Results 4 cites from S1 Text.
5. Section 18: the number of types in the complete block.
6. Section 19: what the median retained share is taken over.
7. Section 20: three decimals, as S16 Table has them, and the cortex series written out in place of the bracket.
8. S1 Fig, panel C: the signal at which the power curve stores the detection rate.
9. S6 Table: "Materials and Methods" becomes "Materials and methods" in two places.
10. S10 Table: one sentence on the permutation floor.
11. S13 Table, footnote: item 4 rewritten; items 8 and 9 added.
12. S15, S16 and S17 Table: captions brought into line with the files.
13. S1 Text caption: "ten" becomes "nine".
14. The four lists of points to confirm are those of the second build.

---

# S1 Text, proposed in full: sections 1 to 7

Paper PONE-D-26-42571, revision. Drafted by the adviser on 2026-11-22. Line numbers are those of the submitted `docs/submission/plosone/S1_Text.txt` (commit `4b2d14b`). Each entry gives the whole paragraph as it should read. Paragraphs not listed are unchanged: lines 1 to 11, 31 to 33 and the section headings.

## Section 2, line 13 (marker-similarity-stratified null): rewritten from the full sweep

Marker-similarity-stratified null. To test whether the configuration carries information beyond the marker-based matching that defined the landmarks, labels were permuted only within groups of transcriptionally similar cell types. The answer depends on how finely the types are grouped and on how the groups are formed, so the null was run at every number of groups K from 1 to 20 under two hierarchical clusterings of the same species-averaged centroids: Ward linkage, the primary partition, and average linkage on correlation distance (S10 Table, S5 Fig). Each cell of the sweep used 100,000 permutations, and within the sweep the configuration is said to clear the null at p < 0.05 before correction. Under Ward linkage obs/null rises from 0.52 unrestricted to 0.72 at K = 5, 0.81 at K = 8, 0.90 at K = 10 and 0.93 at K = 14. The observed configuration clears the null at every K through 14 and at no K from 15 on (0.96, p = 0.086 at K = 15). Under correlation linkage it clears the null through K = 19 (0.96) and not at K = 20 (0.97, p = 0.074). The two clusterings differ less than these thresholds suggest. Correlation linkage splits off single types first and keeps large groups intact, so at a given K it leaves the null more freedom: its K = 15 partition permits about 10¹¹ distinct relabelings, the same order as Ward's at K = 12 and 13, and at that matched grain the two agree (0.90 against 0.92 and 0.93). The correlation-linkage result at K = 15 (p = 5.6 × 10⁻⁴; 0.098 after correction over the family of S13 Table) therefore matches the Ward result at a comparable grain and does not extend it to finer groups. Part of the rise with K is mechanical: singleton groups are frozen and contribute identically to the observed and permuted statistics. The remainder is a loss of signal rather than an exhausted null. Where each linkage first fails, the Ward partition (K = 15; nine groups of two or more types and six singletons) still admits about 1.2 billion within-group relabelings, and the correlation-linkage partition (K = 20; four such groups and 16 singletons) about 10⁸, against the 100,000 drawn. Most of the unrestricted signal is therefore attributable to coarse marker structure, with a smaller residual that persists within marker-similarity groups under either clustering. Conservation of the arrangement among the most similar types is not demonstrated. The per-type residual is independent of marker-distinctness (Spearman ρ = −0.14, p = 0.44). The strata are built from species-averaged centroids of the correctly paired types, so the true correspondence defines the groups within which labels are then permuted. (analysis/sensitivity_analyses/markernull.py)

## Section 2, line 15 (parent-and-child landmark sensitivity): two values

Parent-and-child landmark sensitivity. The 35 landmarks include Cell Ontology parent labels alongside their own child types (for example monocyte with classical, non-classical and intermediate monocyte; T cell with CD4-positive, CD8-positive and NK T cell; epithelial cell with several of its subtypes). A matched near-duplicate pair contributes a small residual while a shuffled label separates it, so nested labels could contribute disproportionately to a low ratio. Dropping the five parent labels whose children are also present leaves obs/null = 0.520 on the remaining 30 types (p < 10⁻⁴, ranking Spearman 0.936 against the full set); dropping the nine children instead leaves obs/null = 0.543 on 26 types (p < 10⁻⁴, ranking Spearman 0.911). Because both reduced sets have fewer landmarks than the full 35, these ratios are not directly comparable to 0.522; what they establish is that the configuration clears its own null at the permutation floor under either resolution of the nesting.

## Section 3, line 19 (normalization schemes): table numbers only

The configuration result is robust to per-gene normalization. Under Scheme A (z-scoring each gene across the 70 centroids of the two species) and Scheme B (scanpy-style scaling across cells), the configuration stays coherent (obs/null 0.522 -> 0.606 / 0.487) and the per-type ranking is largely preserved (Spearman ρ = 0.54 / 0.76; S8 Table). These schemes are distinct from the ribosomal/housekeeping gene-exclusion check (below). For Layer 2, per-gene standardization (Scheme B) is the biological-axis control: it removes the dominance of a few high-variance genes, and under it the leading conserved within-type axis resolves from ribosomal structure (25/35 ribosomal-dominated types under unscaled weighting) to canonical cell-type markers (1/35 ribosomal; S9 Table). (analysis/sensitivity_analyses/genestd_standardization.py)

The submitted paragraph says 'across the 35 centroids'. The caption of the standardization table and, by an earlier pass that did not check it directly, the script say 70, so the paragraph now says 70; the engineer confirms it against the script.

## Section 4, line 23 (ribosomal-protein-gene exclusion)

To confirm that neither the Layer-1 configuration nor the Layer-2 statistic is carried solely by ribosomal-protein genes, the pipeline was re-run with ribosomal-protein genes excluded. Layer 1: excluding the 68 ribosomal-protein genes leaves the configuration essentially unchanged (obs/null 0.522 -> 0.501), and excluding 1,090 further housekeeping genes as well, 1,158 genes in all, gives 0.479 (both p < 10⁻⁴, with no permuted distance at or below the observed one in 10,000; ranking Spearman ρ = 0.91–0.94; S7 Table). Layer 2: after ribosomal exclusion, pre-rotation S = 0.445 (null 0.329) and post-rotation S = 0.234 (null 0.180), both p < 10⁻⁴, so the covariance statistic persists.

## Section 4, line 25 (ribosomal-set definition): the claim of invariance is narrowed

Ribosomal-set definition and a correction. The deposited exclusion uses the strict regex ^(RPL|RPS)\d, which matches 68 genes in the 16,959-ortholog space (analysis/sensitivity_analyses/layer1_exclusion_results.json). This regex undercounts ribosomal-related genes: it misses the RPS30 fusion FAU, the 40S-associated RACK1, the ubiquitin-fusion UBA52, and the 76 mitochondrial ribosomal genes (MRPL*/MRPS*). The acidic stalk proteins RPLP0/RPLP1/RPLP2 and RPSA would also escape the regex, but they have no rows in the tracked ortholog table, so they are absent from the analysis rather than missed by the filter. A corrected cytoplasmic-plus-associated ribosomal set is therefore larger than 68; on the tracked ortholog table the cytoplasmic set including FAU, RACK1 and UBA52 is 71 genes, and adding mitochondrial ribosomal genes brings the ribosomal-related total to 147. The Layer-1 result was computed under two exclusions: the deposited 68-gene exclusion leaves obs/null = 0.501, and the broader exclusion of 1,158 genes leaves 0.479. The 71-gene and 147-gene definitions were not run separately. An earlier internal count of 79 corrected ribosomal genes is not reproduced from the tracked ortholog table: the strict regex gives 68 and a cytoplasmic-inclusive definition gives 71. The Layer-1 conclusion is the same under both exclusions that were run, so no single corrected count is relied upon here.

## Section 4, line 27 (marker-classification scope): the three fractions

Marker-classification scope. Within-type rank-1 CPC1 drivers are scored as canonical identity markers by membership in a fixed list of basal-ganglia lineage markers, applied globally — a driver counts whenever its symbol is in the list, with no check that the marker is appropriate to the type it drives. Because the list is region-specific, the rule is informative only where the panel matches the tissue: on the basal-ganglia atlas the fractions (11/55, 9/52, 8/52; Fig 2C) index proximity to identity structure, whereas on whole-body types most types have no eligible marker in a basal-ganglia panel at all, so a marker fraction there is bounded low by panel mismatch rather than biology and is not commensurable with the basal-ganglia fractions — the reason the human–mouse marker fraction is not reported in the main text. These fractions are a coarse index rather than a validated per-type marker call; no per-type marker verification was performed, and the classifier's imprecision affects the exact fractions but not the qualitative conclusion that a canonical marker tops the standardized axis for a minority of types.

## Section 4, line 29 (Macaca pooling sensitivity): on the recovered counts

Macaca pooling sensitivity (primate replication). The macaque arm of the basal-ganglia atlas is a genus-level pool, following the source atlas's own grouping: six Macaca mulatta donors (382,079 nuclei) and two Macaca nemestrina donors (166,202 nuclei, 30.3% of macaque cells), assigned by NCBI taxon identifier in the atlas's donor table rather than by the donor-prefix rule, which does not separate them. Because Layer 2 measures within-type covariance orientation, a pooled arm places a between-species component inside the measured quantity, and the label-shuffle null cannot remove a component that varies across types. Restricting the macaque arm to the six Macaca mulatta donors and recomputing both affected pairs from the recovered counts, refitting the joint-PCA basis, the centroid-optimal rotation and the per-type covariances on the restricted donor set, reproduces the result: post-rotation subspace similarity remains below pre-rotation and above its permutation null at k = 1, 3 and 5 under both weightings in both pairs, with every permutation p at the 10⁻⁴ floor, and the compression is marginally stronger under restriction in nine of twelve comparisons. Three differences travel with the restricted run and prevent a direct comparison of the statistics themselves: the arm has six donors rather than eight, the retained subspace dimension falls by one in the Macaque–Marmoset pair under both weightings and is unchanged in the Human–Macaque pair, and one sparsely sampled dopaminergic type falls below the 100-cell inclusion threshold, leaving 54 and 51 matched types. The canonical identity-marker fractions under restriction are 24 of 54 and 10 of 51, against 11 of 55 and 8 of 52 pooled, so the pooled fractions reported in the main text understate; the restricted statistics, results and driver tables are deposited alongside the scripts that produced them. Layer 1 is nearly unmoved (obs/null 0.160 pooled against 0.159 restricted, the retained dimension unchanged at 46, the same type most divergent, ranking Spearman 0.949).

## Section 6, lines 37 to 44 (replication inventory)

The configuration result was tested across six independent cross-atlas attempts plus one pooled-heterogeneity attempt; the permutation procedure was identical throughout (label-shuffle null, 10,000 iterations, seed 42). For the comparisons on six landmarks the p-value is exact, from all 720 relabelings. Every comparison clears its null.

- Sun et al. 2023 mouse atlas (10x 3' v3, eight tissues): obs/null = 0.554, p < 10⁻⁴, n = 15. A tissue-matched variant (lung endothelial cells from lung only; n = 14) gives 0.490, p < 10⁻⁴.
- PanSci single-nucleus (EasySci combinatorial indexing, technology independent of both 10x datasets): obs/null = 0.552, p < 10⁻⁴, n = 16.
- CellHint human harmonized meta-atlas (2.87M cells, nine tissues, human side varied): obs/null = 0.448, p < 10⁻⁴, n = 15.
- Pan-Census pooled replication (15 CZ CELLxGENE Census datasets, six human and nine mouse, listed in S17 Table; none belongs to a collection of either original atlas and none shares a donor with them): obs/null = 0.812, p < 10⁻⁴, n = 22, computed from the raw counts of the selected cells. Cells were selected by cell type, primary-data flag and normal disease status, up to 2,000 per type and species, and a type was dropped below 200 cells; developmental stage, tissue and assay were not filtered, and 27.5% of the human and 19.6% of the mouse cells used are prenatal. Reported separately because its heterogeneity-pooled effect size is not comparable to the single-source replications.
- Andrews et al. liver atlas (single tissue, read through the Census): obs/null = 0.656, exact p = 0.022 (16 of 720 relabelings), n = 6. Significant before correction only: six landmarks allow no p-value below 1/720, so this comparison cannot clear correction over the family of S13 Table.
- MCA × HCA (aggregated microwell-seq mouse against a pooled human Census set): obs/null = 0.733, p < 10⁻⁴, n = 17.

## Section 6, line 46 (within-human comparison): rewritten

Within-human comparison on six landmarks. The pooled human set that forms the HCA arm (40,358 cells in the six types, from 203 datasets) was compared with Tabula Sapiens on six landmarks: obs/null = 0.275 (exact p = 0.0014, 1 of 720 relabelings; S2 Fig). A second human set, in which each type comes from a single dataset (11,640 cells from three datasets; S4 Fig), gives 0.607 (exact p = 0.0083), and human against mouse on the same landmarks gives 0.317 (exact p = 0.0028). None of the three can clear correction, because six landmarks allow no p-value below 1/720 (corrected p = 0.24, 1 and 0.49 over the family of S13 Table). The two human sets fall on either side of the cross-species value, so these six-landmark values do not order within-species and cross-species distance. The donor split of section 9, within one atlas and one protocol, is the valid test of that contrast.

## Section 6, line 48 (ranking by Procrustes residual across atlases)

Ranking by Procrustes residual across atlases. The ranking of cell types by Procrustes residual does not reproduce across atlases in any tested case. At matched types the Spearman ρ with the primary ranking is +0.19 (Sun2023), +0.14 (PanSci), −0.14 (CellHint, at the matched 15-type baseline, moving to −0.04 under full ontology/tissue harmonization; S4 Table) and −0.30 (pan-Census), each with an interval that includes zero (Table 1, S15 Table). Their signed mean is −0.03 and their median 0.00; substituting the fully harmonized CellHint value gives a mean of 0.00. The four are not mutually independent: three replace one arm of the primary comparison and pan-Census replaces both, so shared-arm errors are positively correlated across them. The apparent unharmonized CellHint ρ = −0.39 is an artifact of comparing residuals across incompatible PCA subspaces, resolved by same-dimension recomputation (S3 Table).

## Section 6, line 50 (matched-n baselines): one sentence

Matched-n baselines for the replication panel. Because the null median varies with type count, a replication's obs/null cannot be read against the primary's 0.522 at 35 types. Restricting the primary to each replication's own matched types and re-running the identical pipeline gives each bar its own baseline: 0.436 (Sun2023, n = 15), 0.445 (PanSci, 16), 0.430 (CellHint, 15), 0.429 (pan-Census, 22), 0.323 (Andrews, 6) and 0.543 (MCA × HCA, 17). The three single-source replications sit 0.017 to 0.118 above their baselines; MCA × HCA sits 0.190 above its baseline, Andrews 0.332 and the pooled replication 0.383. The retained component count is fitted at 95% variance and falls with n (33 at 35 types down to 7 at 6), which is a further reason these are read within a bar rather than across bars. Two further points bear on how the baselines themselves should be read. The primary's own ratio rises with type count, from a median 0.464 over random 6-type subsets to 0.522 at 35, so part of any gradient across bars is n rather than data provenance; and each replication's matched types are, in five of six cases, more conserved in the primary than the types it misses, which places the matched baselines below random type sets of the same size. In the sixth, MCA × HCA, the matched types are less conserved and its baseline correspondingly sits above the random-subset median, so the distance above baseline tracks which types a replication happens to match rather than the baseline construction.

## Section 6, line 52 (retained dimension per arm)

Retained dimension per arm. Every arm reduces through the same joint PCA: human and target centroids are stacked into a single 2n-point matrix and the smallest number of components reaching 95% cumulative variance is retained. The counts are therefore not comparable to the matched-type count and do not indicate a saturated fit — the rank available is 2n − 1, not n − 1. Retained components against matched types: primary 33 of 35 types; Sun2023 17 of 15; PanSci 17 of 16; CellHint 15 of 15; pan-Census 23 of 22; Andrews 7 of 6; MCA × HCA 21 of 17; mouse lemur 16 of 15. Six arms retain more components than they have matched types, which the stacked fit permits and which means their Procrustes alignment carries more free parameters per landmark than the primary's. Cumulative variance at the retained count is 95.2% in the primary, 96.0% in the Andrews arm and 95.8% in the mouse lemur arm. For the other arms it is not stored; by the rule above it is at least 95% in each.

## Section 7, line 56 (macaque extension, setup): last sentence

CellWarp was applied to a human–macaque comparison using cynomolgus centroids from a single source, Qu et al. (GEO GSE196792), with fully symmetric raw-count preprocessing (an earlier RIRA + Qu combination used asymmetric preprocessing and is deprecated). A three-way human–mouse–macaque ortholog intersection gave 13,927 genes (82.1% of the human–mouse space), and 12 cell types matched between Tabula Sapiens and Qu. Macaque cells were processed from raw 10x UMI counts (normalize_total 1e4 then log1p; up to 2,000 cells/type, seed 42). The macaque row labelled hepatocyte was defined by organ-partitioning Qu's "Epithelial cell" annotation (Organ = Liver) without marker re-annotation. Its centroid does not carry a hepatocyte profile: it has the highest leukocyte markers of the twelve macaque rows (PTPRC 2.38, CD3E 0.30) and hepatocyte markers far below the human hepatocyte (ALB 0.40 against 4.58; APOA1 0.06 against 2.70).

## Section 7, line 58 (macaque extension, result)

Result. Procrustes coherence was detected (obs/null = 0.810, raw p = 0.0043, n = 12, 10,000 permutations) but does not clear multiple-testing correction (Bonferroni p = 0.75 over the inferential family of S13 Table; significant before correction only). It is reported as directionally consistent, not separately confirmatory, and obs/null magnitudes are not interpreted across species pairs (they are confounded by atlas and tissue composition; the macaque/mouse ordering inverts at matched granularity). A matched-n human–mouse control on the same 12-type subset is stronger (obs/null = 0.440). Excluding the five immune types (whose cross-atlas tissue composition differs most) leaves obs/null = 0.733, p = 0.013 before correction, on 7 non-immune types (matched-n human–mouse control 0.485), so composition asymmetry accounts for part but not all of the gap. The ranking by Procrustes residual does not reproduce between the two pairs (Spearman ρ = 0.147, p = 0.649). The row labelled hepatocyte accounts for 47% of the squared residual of the comparison and ranks first of twelve; given its marker profile we do not read that rank as a change in the position of hepatocytes. The sensitivity without immune types and the ranking comparison both include that row.

## To confirm with the engineer when the review copy is built

1. Line 52: the three percentages against their stored values (95.2%, 96.0% and 95.8%, as `TO_CONFIRM_brief10a.md` gives them), and that the retained count of every arm is the smallest that reaches 95%, so that "at least 95% in each" follows from the rule.

---

# S1 Text, proposed in full: sections 8 to 13

Paper PONE-D-26-42571, revision. Drafted by the adviser on 2026-11-22. Line numbers are those of the submitted `docs/submission/plosone/S1_Text.txt` (commit `4b2d14b`). Where a paragraph is rewritten the entry gives the whole paragraph. Where only a phrase changes the entry quotes the submitted words and gives their replacement, and the rest of the paragraph stays as submitted. Paragraphs not listed are unchanged: lines 72, 78, 82, 86, 90, 94, 104 and 110 to 112.

## Section 8, line 60 (heading)

8. Nine mechanistic null tests for the per-type residual

## Section 8, line 62 (mechanistic tests): rewritten

Nine mechanistic hypotheses for the per-type Procrustes residual were tested against the 35-type residual; none reached significance (Spearman ρ against the residual, except item 3, which is a Fisher exact test of gene-set enrichment). Power to detect a moderate effect (ρ ≈ 0.30) is ~37% at n = 35, so the tests rule out strong but not moderate associations. (1) Housekeeping-gene ratio, ρ = 0.167, NS. (2) TF network complexity (DoRothEA), ρ = −0.229, NS. (3) Niche-adaptation gene sets (two MSigDB hallmark sets and four Reactome pathways, taken from Enrichr libraries), 0/6 significant after false-discovery correction over the nine gene sets of that analysis: the six, one negative-control set and two differentiation-output sets. (4) Within-type expression variance, ρ = −0.038, NS. (5) Inter-donor variance, ρ = −0.127, NS. (6) Expression-level confounds, all |ρ| < 0.21, NS (11 sub-tests). (7) PPI network centrality (STRING v12), best ρ = 0.291, 0/27 metrics significant after FDR. (8) Promoter phastCons conservation (UCSC 20-way), ρ = +0.058, NS. (9) H3K27ac enhancer conservation (ENCODE), ρ = +0.429, n = 6, NS. Design status: nulls 1–6 pre-specified as confound diagnostics; 7–9 designed sequentially with ρ < 0.35 closure thresholds locked before invocation.

## Section 8, line 64: one word

Submitted: "Neither is among the ten mechanistic nulls". Replace with: "Neither is among the nine mechanistic nulls".

## Section 9, line 68 (donor-split control): the last sentence, and one sentence added

Submitted, last sentence: "A matched-scale 6-type cross-atlas variant (S4 Fig) reverses the hierarchy (within-species 0.607 vs cross-species 0.317), showing that unmatched protocol between independently constructed atlases dominates the within-species arm — which is why the within-atlas donor split, not a cross-atlas within-species comparison, is the valid test."

Replace with: "On six landmarks, two sets of human cells drawn from outside Tabula Sapiens fall on either side of the cross-species value (within-species 0.607 and 0.275 against cross-species 0.317; section 6, S4 Fig). A cross-atlas within-species comparison therefore cannot order the two distances, which is why the within-atlas donor split is the valid test. The donor-halves floor reported with the composition analysis (0.39; section 15) is a different construction from the 0.375 here: it uses 20 partitions of the donors into 12 and 12, all 35 types, and a PCA fitted on the two human halves."

## Section 10, line 74 (derangement null): one clause added

Submitted: "0 of 1,000 draws at or below the real value;". Replace with: "0 of 1,000 draws at or below the real value, so p ≤ 1/1,001 and, with 1,000 draws, the corrected p-value can only be bounded, at 0.175 over the family of S13 Table;".

## Section 10, line 76 (out-of-sample selection): one phrase

Submitted: "falls below all one hundred expression-matched random sets drawn on the evaluation half (z = −8.9 and −12.4)". Replace with: "falls below all one hundred expression-matched random sets drawn on the evaluation half, in each direction of the first split (z = −8.9 and −12.4)".

## Section 10, line 80 (annotation-derived structure in C): the two measurements

Submitted: "A full human transcription-factor census shows no enrichment against the expression-matched background, so the effect is not a general property of regulators; and canonical non-transcription-factor markers of the same types sit at the jointly matched null, so it is not a general property of annotation markers either."

Replace with: "A full human transcription-factor census shows no enrichment against the expression-matched background drawn for the 73 regulators (median percentile 0.53 against 0.54), so the effect is not a general property of regulators; and canonical markers that are not transcription factors sit at the jointly matched background (0.75 against 0.76), so it is not a general property of marker genes either."

## Section 11, line 88 (bootstrap ranking stability): rewritten

Bootstrap ranking stability. 1,000 iterations resampling cells with replacement within type, refitting PCA and Procrustes per iteration. All 35 types classified stable (95% CI width ≤ 10; median width 3, maximum 7). These intervals resample cells within a type and leave donor-level variation out. When the 24 human donors are split into two halves of 12, with the mouse arm held fixed, the rankings by residual from the two halves agree at a median Spearman ρ of 0.73 over 20 partitions (interquartile range 0.70 to 0.76); on the same halves the rankings by raw and by gene-standardized correlation distance agree at 0.88 and 0.94. Within-atlas precision against cross-atlas movement: bootstrap CI width and mean cross-atlas rank shift correlate at Spearman ρ = −0.40 (95% CI −0.73 to +0.08, p = 0.080, n = 20), so the types ranked most precisely within an atlas tend to shift most across atlases, though at this n the trend is only suggestive (Fig 4B; S3 Fig).

## Section 12, line 96 (enrichment against matched nulls): one sentence

Submitted: "Scored the same way against the same backgrounds, a full human transcription-factor census (Lambert et al. 2018; 1,217 of its genes fall in the ortholog space with a defined C) has median conservation percentile 0.53, indistinguishable from the expression-matched null and below the jointly matched one; canonical non-transcription-factor markers of these cell types sit at the jointly matched null."

Replace with: "Scored the same way against the same backgrounds, which are the null sets drawn for the 73 regulators, a full human transcription-factor census (Human TFs v1.01[ref A]; 1,217 of its genes fall in the ortholog space with a defined C) has median conservation percentile 0.53, at the median of the expression-matched background (0.54) and below the jointly matched one (0.76); canonical markers that are not transcription factors (539 genes named by the experimentally supported human entries of CellMarker[ref B]) sit at the jointly matched background (0.75 against 0.76)."

## Section 12, line 98 (geometry attribution): two changes

Submitted: "placing it >11 SD below the matched-random mean." Replace with: "placing it >11 SD below the matched-random mean; none of the 20 random sets reaches it (smallest 0.504)."

Submitted, last sentence before the path: "This module was pre-specified with its own matched-null thresholds and is evaluated outside the k = 55 Bonferroni family." Replace with: "This module was pre-specified with its own matched-null thresholds. Its tests are counted in the inferential family of S13 Table: the dip test, the two matched nulls, the filtered pool against each of the two nulls, the census and marker comparisons, and the conserved quartile against the 20 random sets. With 20 sets the last of these cannot be significant after correction, and it is reported as a contrast."

## Section 12, line 100 (detection breadth): one insertion

After "the filtered joint test returned 27 exceedances, p = 2.8 × 10⁻⁴" insert: " (0.049 after correction over the family of S13 Table)". No other change.

## Section 13, line 106 (ontology restriction, the null): rewritten on the recovered counts

Under the strict restriction the covariance statistic remains above a permutation null constructed on the restricted subset in all 36 cells — three pairs, two weightings, k ∈ {1, 3, 5}, pre- and post-rotation — each at the floor of the 10,000-permutation test. The observed-minus-null margin is wider under restriction than in the full set in 17 of those 36 cells and narrower in 19, by at most 0.035. Discarding more than half the types therefore leaves the statistic above its null in every cell, with margins that move by small amounts in both directions, which is the sense in which the replication does not depend on integration-derived matching.

## Section 13, line 108 (ontology restriction, the direction of the shift): rewritten on the recovered counts

The restriction does move the statistic, without a consistent direction. It raises S in 7 of 12 pair-weighting-arm combinations at k = 5 and in 9 of 12 at k = 1, and comparing the two strata directly gives the same counts, with corroborated types carrying the higher S in 7 of 12 combinations at k = 5 and 9 of 12 at k = 1. Expressed against the k = 5 pre-rotation observed-minus-null margin for the same pair and weighting, the largest shift at k ≥ 3 is 0.23 of a margin, while at k = 1 it reaches 0.62. We do not read the k = 1 shifts as evidence in either direction: in the primary human–mouse pair the k = 1 statistic does not clear its null, and in the primate pairs k = 1 carries the smallest margin in six of the twelve pair, weighting and rotation-arm combinations. The two strata are not size-matched and no null is available for the difference between them, so the stratum contrast is reported as direction and magnitude only.

## To confirm with the engineer when the review copy is built

1. Line 62: that item 3 is a Fisher exact test of each gene set, as `TO_CONFIRM_brief10a.md` reports from `scripts/12_niche_hypothesis.py`.
2. Line 88: 0.88 and 0.94 against the stored medians over the 20 donor partitions for the raw and the gene-standardized correlation distance (0.878 and 0.939 in row T177 of the inventory).

---

# S1 Text, proposed in full: new sections 15 to 23, and the S2 Text changes

Paper PONE-D-26-42571, revision. Drafted by the adviser on 2026-11-22. The new sections follow section 14 of the submitted S1 Text. Each opens with the same label, "Added after submission; post hoc.", as Methods does for these analyses. Sections 22 and 23 open with "Added after submission." alone: they correct inputs and recompute tests of the submitted paper, and add no test.

## 15. Within-atlas floors and the composition-matched comparison

Added after submission; post hoc. The observed-to-null ratio has no absolute scale, so the primary value of 0.52 is read against floors measured in the same atlas. The 62,708 Tabula Sapiens cells were split into two halves 20 times in each of two ways, and the primary pipeline was run on each pair of halves. Halves drawn at the cell level within type and tissue give a median ratio of 0.03. Halves that divide the 24 donors into 12 and 12 give 0.39: donors and tissues are confounded in this atlas, so two donor halves differ in which tissues they contain. Pairs of tissues within a species average 0.47 (S2 Fig). The cross-species value was then recomputed with composition matched. Cells of each type were restricted to the 15 tissues sampled in both atlases and reweighted so that the tissue mixture of each type is the same in the two species, the target mixture being the mean of the two. On the 29 types present the ratio is 0.505 (p < 10⁻⁴, 10,000 permutations), against 0.489 on the same types without reweighting. Tissue composition therefore contributes little to the cross-species value, which stands far above the tissue-matched floor.

## 16. Alternative per-type measures on the four atlas pairs

Added after submission; post hoc. Five alignment-free distances between the two species' centroids of a type were computed in gene space, as defined in Methods, and their per-type rankings were compared between the primary pair and each of four further atlas pairs at the types and genes the two pairs share (S15 Table). The Spearman correlations, in the order Sun2023, PanSci, CellHint and pan-Census, are: Procrustes residual +0.189, +0.141, −0.139, −0.304; gene-standardized correlation distance +0.657, +0.753, +0.932, +0.631; raw correlation distance +0.925, −0.859, +0.118, +0.404; rank-correlation distance +0.775, −0.065, +0.346, +0.631; Euclidean distance +0.868, −0.550, −0.011, +0.144; specificity distance +0.496, +0.497, +0.386, +0.394. By the Fisher interval the correlation excludes zero on none of the four pairs for the Procrustes residual and the specificity distance, on all four for the gene-standardized distance, and on two for each of the other three; for the raw correlation and Euclidean distances one of those two is a reversal (PanSci). The bootstrap interval, computed for the five alignment-free measures, agrees except for the Euclidean distance on PanSci. After correction over the family of S13 Table, the gene-standardized agreement is significant on one pair (CellHint), the raw correlation on Sun2023 and, as a reversal, on PanSci, and the Euclidean distance on Sun2023. The gene-standardized agreement is partly carried by how distinctive a type is. In the primary pair the gene-standardized distance falls as distinctiveness rises: Spearman ρ is −0.695 in human and −0.771 in mouse with the norm of the species-centred centroid, and −0.678 and −0.779 with the distance to the nearest other type, where the Procrustes residual has |ρ| of 0.169 at most with any type property examined. After both rankings are rank-residualized on distinctiveness in each species and on cell count, it is +0.668, +0.038, +0.761 and +0.327; the interval excludes zero on the first and third pairs, and none of the four is significant after correction. For pan-Census the adjusted value depends on how the covariates are defined, moving between +0.221 and +0.574 across three other definitions; the value reported uses the definition of the other three pairs.

## 17. Same-species baseline for the gene-standardized distance

Added after submission; post hoc. If agreement across atlases reflected divergence between species, the per-type distance between two atlases of one species should not show the same ordering. The gene-standardized distance was computed between two atlases of one species that share no centroid with the primary pair (CellHint against the pooled human set; Sun2023 against PanSci) and correlated with the cross-species distance of the primary pair over the 14 types common to all three. With genes standardized over those 14 types the correlations are +0.29 in human (95% CI −0.32 to +0.73) and +0.43 in mouse (−0.17 to +0.80). With genes standardized over all 35 types they are +0.60 in human (0.06 to 0.87; significant before correction only) and +0.24 in mouse (−0.36 to +0.70). The result depends on the standardization set, and at n = 14 it neither establishes nor excludes a shared ordering. The gene-standardized ranking is therefore described as agreeing across atlases, and is not presented as a ranking of divergence.

## 18. Variance components of the ranking by Procrustes residual

Added after submission; post hoc. Across five rankings by Procrustes residual (the primary, Sun2023, PanSci, CellHint and pan-Census, each at its own type set), the share of rank variance attributable to cell type is zero: the intraclass correlation is 0.000 (95% CI 0.000 to 0.087). On the 12 types present in all five, Kendall's W is 0.10 (permutation p = 0.92). The overlap between the sets of types ranked highest is no greater than chance (p = 0.89), and a consensus ranking predicts a held-out atlas no better than the median single atlas in four of five cases.

## 19. Planted orderings in real cells

Added after submission; post hoc. To ask whether each measure can recover a known ordering at the observed effect size, a per-type displacement of known magnitude, log-normal across types, was added to the cells of one half of the Tabula Sapiens donors, and each measure was scored by the Spearman correlation between the planted magnitudes and its per-type values (20 replicates; overall magnitude set so that the ratio between the two halves is 0.52). Three designs were used: a random direction in gene space, the type's own identity axis, and a change in the direction of that axis at fixed length. With all cells, recovery under the three designs is +0.24, −0.39 and +0.29 for the Procrustes residual; +0.91, +0.78 and +0.59 for the rank-correlation distance; +0.83, −0.65 and +0.38 for the gene-standardized distance; +0.61, +0.68 and +0.38 for the raw correlation distance; and +0.63, +0.83 and +0.37 for the Euclidean distance. With no displacement planted, the median recovery by the Procrustes residual is +0.09. Part of the residual's failure is geometric: the joint PCA retains a median 14% of a random-direction displacement (the median over types and replicates; interquartile range 7% to 35%), against 97% of a displacement along the identity axis and 84% of a change in its direction. Recovery by the residual is nonetheless poor under all three designs, so the loss in projection does not by itself account for it. No measure both recovers all three planted designs and agrees across the four atlas pairs: the rank-correlation distance recovers the planted orderings but agrees with the primary on two of the four pairs (section 16), and the gene-standardized distance agrees on all four but reverses a displacement along the identity axis. None is therefore offered as a validated ranking of divergence.

## 20. Harmonized, within-protocol designs

Added after submission; post hoc. In the basal-ganglia atlas all three species were profiled by one protocol and annotated in one taxonomy, so the ranking from one species pair can be compared with the ranking from another on their 50 common types. Concordance is the Spearman correlation between two pairs that share one species, summarized as the median over the three such pairings (S16 Table). Computed from the recovered counts it is 0.368 for the Procrustes residual, 0.903 for the raw correlation distance, 0.861 for the rank-correlation distance, 0.889 for the Euclidean distance, 0.961 for the gene-standardized distance and 0.876 for the specificity distance. After adjustment for distinctiveness and cell count the values are 0.338, 0.683, 0.597, 0.673, 0.787 and 0.647. After correction over the family of S13 Table the raw and gene-standardized correlation distances are significant in all three pairings and the Procrustes residual in one. Every pairing in this atlas shares a species arm. A second harmonized atlas adds a comparison in which none is shared. In the middle-temporal-gyrus series of Jorstad et al. (2023), nuclei of five primates (human, chimpanzee, gorilla, rhesus macaque and marmoset) carry one cross-species taxonomy of 57 types. The 551,443 nuclei profiled by 10x were taken from the authors' count matrices and normalized to log1p CP10K over the 11,292 orthologous genes common to the five species; a type entered a pair with at least 100 nuclei in both species. In the same order of measures, the median concordance among the three pairs that share the rhesus arm (42 common types) is 0.604, 0.911, 0.848, 0.860, 0.957 and 0.928 (0.457, 0.923, 0.754, 0.753, 0.714 and 0.870 after adjustment), and among the three that share the marmoset arm (43 types) 0.603, 0.952, 0.948, 0.905, 0.976 and 0.936 (0.571, 0.909, 0.862, 0.816, 0.778 and 0.827). Between human–rhesus and chimpanzee–marmoset, which share no species (39 types), the correlations are −0.063, 0.858, 0.444, 0.795, 0.908 and 0.825 (−0.092, 0.754, 0.418, 0.582, 0.435 and 0.615 after adjustment): the interval excludes zero for each of the five alignment-free measures, adjusted or not, and includes it for the Procrustes residual. Where no arm is shared the alignment-free measures therefore still agree and the Procrustes residual does not, so the agreement of the Procrustes residual within a trio is not separable from the species the two pairs share. The cortex correlations are tabulated with their intervals in S16 Table; they carry no p-value and are not part of the correction family.

## 21. Sensitivity of the covariance layer to library complexity and to donors

Added after submission; post hoc. The second layer is estimated from individual cells, so per-cell detection rate, library size and donor composition could shape the within-type covariance. Three adjusted versions were run: A, with detection rate and log library size regressed out of each gene within type; B, with each donor's mean subtracted within type; and C, both. In the primary pair the mean subspace similarity at k = 5, before and after the centroid-optimal rotation, is 0.454 and 0.219 under A, 0.475 and 0.235 under B, and 0.442 and 0.227 under C, against 0.483 and 0.230 unadjusted, each at the permutation floor; the ratio of the post-rotation statistic to its null stays between 1.27 and 1.31. The adjustments remove a median 21% to 58% of the within-type variance, depending on version and species, and the per-type values of S remain correlated with the unadjusted ones (Spearman 0.89 to 0.93 before rotation, 0.84 to 0.85 after). At k = 1 the post-rotation statistic does not clear its null in any version (p = 0.77 unadjusted; 0.96 to 0.99 adjusted). Before rotation the k = 1 p-value is 0.22 unadjusted, 0.0003 under A, 0.71 under B and 0.009 under C; none is significant after correction (0.052 for A), and no conclusion is drawn at one dimension. A ribosomal-protein gene is the rank-1 driver of the leading axis in 25 of 35 types unadjusted, 23 under A, 13 under B and 20 under C. In the three primate pairs, on the recovered counts, the replication holds under all three versions: at k = 5 the post-rotation statistic is below the pre-rotation one and above its null at the permutation floor in every pair and weighting (unscaled, before and after rotation: Human–Macaque 0.594 and 0.457 under A, 0.678 and 0.499 under B, 0.627 and 0.477 under C; Human–Marmoset 0.559 and 0.352, 0.648 and 0.384, 0.583 and 0.362; Macaque–Marmoset 0.527 and 0.375, 0.602 and 0.434, 0.563 and 0.404).

## 22. What each input matrix held, and four corrections

Added after submission. Every dataset was audited for what its input matrix held before normalization. Tabula Sapiens, Tabula Muris Senis, CellHint, Sun2023, PanSci and the Mouse Cell Atlas entered as integer counts, and the macaque input rests on its code path, which normalizes raw counts as the primary pipeline does. Four inputs were corrected. First, the basal-ganglia atlas is distributed as a matrix of transformed values, log2(1 + v), where v is log(1 + CPM) rescaled to sum to one million, and the submitted analysis applied its normalization to those values. Integer counts were recovered exactly from the distributed matrix for all 1,896,133 nuclei, with every stored value reproduced, and every basal-ganglia result in this paper is recomputed from them. Second, the scripts for the Andrews liver comparison and for the pooled human arm passed row positions where cell identifiers were required, so the wrong cells were read; both arms were rebuilt with the cells selected by identifier. Third, the pan-Census files for 14 of the 15 datasets held values that were already log-transformed, so they were normalized twice; the comparison was rebuilt from the raw counts of the same cells. Fourth, the mouse lemur comparison used the file's own log values without the primary normalization; it was rebuilt from the file's raw counts. The corrected values are those reported throughout, and the values they replace are given in the notes of S13 Table.

## 23. Exact p-values for the tests on six landmarks

Added after submission. Six landmarks admit only 720 relabelings, so a p-value from 10,000 random permutations resamples the same relabelings many times. For the four comparisons on six landmarks all 720 were enumerated, and the exact p-value is the share with a distance at or below the observed one, the identity included: Andrews, 16 of 720 (0.022); the pooled human set against Tabula Sapiens, 1 of 720 (0.0014); human against mouse on six types, 2 of 720 (0.0028); and the single-dataset human set against Tabula Sapiens, 6 of 720 (0.0083). No p-value below 1/720 is possible with six landmarks, so none of these comparisons can clear correction over the family of S13 Table.

# S2 Text

## Line 5 (setup): two percentages

Submitted: "is 93.0% 10x Chromium, with the remaining 7.0% Smart-seq2 or Smart-seq3". Replace with: "is 92.9% 10x Chromium, with the remaining 7.1% Smart-seq2 or Smart-seq3".

## Line 13 (what the same-protocol replication controls): three values and the last two sentences

Submitted: "(pooled Spearman ρ ≈ 0.34 for canonical transcript length and ≈ 0.44 for genomic span, with per-type p < 0.05 in every type), attenuating to ρ ≈ 0.24 under per-gene standardization." Replace with: "(pooled Spearman ρ ≈ 0.41 for canonical transcript length and ≈ 0.58 for genomic span, with per-type p < 0.05 in every type), attenuating to ρ ≈ 0.19 under per-gene standardization."

Submitted, last two sentences: "Attenuation is not removal. What addresses the length component in the primate pairs is the length-residualization control reported in Methods, not the same-protocol design, and that control is where the claim of near-orthogonality to length is established." Replace with: "Attenuation is not removal. The length-projection control reported in Methods addresses a different quantity. The signed loadings carry almost no component along the length direction (at most 1.2% of their squared norm), and removing that component leaves the compression unchanged. The association of loading size with length is not removed by it."

# To confirm with the engineer when the review copy is built

1. Section 16: the 24 correlations and the four adjusted values at three decimals against `tables/S15_Table.csv`; +0.221 and +0.574 against the fields that `TO_CONFIRM_brief10a.md` names; and that the four correlations with a corrected p below 0.05 are the four the section names.
2. Section 20, basal ganglia: the twelve values at three decimals against the median rows of `tables/S16_Table.csv`.
3. Section 20, cortex: the 36 values against `tables/S16_Table.csv`, and the intervals of the comparison with no shared arm, for the sentence on which exclude zero.
4. Section 20, cortex, the description, against `analysis/redteam/gate2/FEASIBILITY.md` (section B), `prep2_jorstad_nemo.json` and `IMPLEMENTATION_NOTES.md` (G2): five species; one cross-species taxonomy of 57 types; 551,443 nuclei profiled by 10x, from the authors' count matrices; log1p CP10K over 11,292 genes; types with at least 100 such nuclei in both species of a pair; 42, 43 and 39 types.
5. Section 18: 12 types in the complete block, as `TO_CONFIRM_brief10a.md` gives it.
6. Section 16, the correlations with distinctiveness: −0.695, −0.771, −0.678 and −0.779, and the largest |ρ| of the Procrustes residual (0.169), against `analysis/redteam/gate1/followup/v3_divergence_vs_distinctiveness.json`; and which type properties that file examines.

---

# Supporting captions, proposed in full

Paper PONE-D-26-42571, revision. Drafted by the adviser on 2026-11-22. Line numbers are those of the submitted `docs/submission/plosone/manuscript_combined.txt` (commit `4b2d14b`). Where a caption is rewritten the entry gives it whole. Where only a phrase changes the entry quotes the submitted words and gives their replacement. One rule applies to every supporting caption: "per-type divergence ranking" becomes "ranking by Procrustes residual", with the plural and the word order adjusted to the sentence.

## S1 Fig (line 295), panels C and E

Panel C, submitted: "At the calibrated signal strength, the global coherence test achieves 100% detection power across type counts 15–35" Replace with: "At signal 3.0, below the calibrated signal strength, the global coherence test already achieves 100% detection power at 15, 25 and 35 types"

Panel E, submitted: "(E) Simulation study: test-retest ranking stability. Within-atlas test-retest ρ = 0.994 at 200 cells/type, demonstrating that cross-atlas instability reflects atlas composition, not centroid noise."

Replace with: "(E) Simulation study: test-retest ranking stability. Within-atlas test-retest ρ = 0.994 at 200 cells/type. The shaded band spans the four cross-atlas correlations of the ranking by Procrustes residual at matched types (−0.30 to +0.19; S1 Text)."

## S2 Fig (line 298), panels C and F and the closing summary

Panel C, submitted first sentence: "(C) Per-type divergence ranking comparison between the full Tabula Muris Senis dataset (including Smart-seq2 cells) and the 10x-only subset." Replace with: "(C) Ranking by Procrustes residual in the full Tabula Muris Senis dataset (including Smart-seq2 cells) against the 10x-only subset; colours mark lineage, as in the key."

Panel C, submitted last sentence: "Neither per-type Smart-seq2 fraction correlated with Procrustes residual in mouse (ρ = −0.042, p = 0.812, n = 35) nor in human (ρ = 0.083, p = 0.636, n = 35)." Replace with: "Neither per-type Smart-seq2 fraction correlated with Procrustes residual in mouse (ρ = +0.042, p = 0.812, n = 35) nor in human (ρ = −0.083, p = 0.636, n = 35)."

Panel F, from "(F) Replication inventory" to "Significance thresholds: *** p < 10⁻⁴, ** p < 0.01, * p < 0.05, n.s. p > 0.05.", replace the whole passage with: "(F) Replication inventory: the six replications and a within-human comparison. Each mini-panel shows the permutation null distribution and the observed Procrustes distance; for the two comparisons on six landmarks the null is the exact distribution over all 720 relabelings. Every comparison clears its null: Sun et al.[32] obs/null = 0.554, p < 10⁻⁴, n = 15; PanSci[33] obs/null = 0.552, p < 10⁻⁴, n = 16; CellHint[36] obs/null = 0.448, p < 10⁻⁴, n = 15; the pan-Census panel (assembled from CZ CELLxGENE Census[14]) obs/null = 0.812, p < 10⁻⁴, n = 22; Andrews et al.[34] obs/null = 0.656, exact p = 0.022, n = 6; MCA[13] × HCA[14] obs/null = 0.733, p < 10⁻⁴, n = 17. The MCA × HCA panel is paired with a comparison of its human arm against Tabula Sapiens on six landmarks (obs/null = 0.275, exact p = 0.0014, n = 6). An orange frame marks a result that is significant before correction only, here Andrews and the within-human comparison: with six landmarks no p-value can fall below 1/720, so neither can clear correction over the family of S13 Table. The within-human comparison is not an independent replication attempt, and it does not show that human centroid geometry is consistent across atlases: a second human set gives 0.607 on the same landmarks, against 0.317 for human and mouse (S4 Fig)."

Closing summary, submitted: "Replication inventory (F): 6 attempts (4 successes, 2 failures) plus 1 within-human diagnostic; permutation tests 10,000 iterations each." Replace with: "Replication inventory (F): six replications and one within-human comparison; permutation tests 10,000 iterations each, and exact enumeration for the two on six landmarks."

## S3 Fig (lines 300 and 301): rewritten

S3 Fig. Bootstrap stability of rankings by Procrustes residual.

(A) Bootstrap ranking forest plot. 95% CIs for per-type ranks by Procrustes residual across 1,000 iterations. All 35 types stable (CI width ≤ 10); five types CI width = 0 (stromal cell, epithelial cell, hematopoietic precursor cell, hematopoietic stem cell, CD8+ T cell). Median CI width = 3 ranks, maximum = 7. (B) Bootstrap stability versus cross-atlas consistency. Within-atlas CI width versus mean cross-atlas rank shift for 20 types (ρ = −0.40, p = 0.080): the types ranked most precisely within an atlas tend to show the largest shifts across atlases, though at this n the trend is only suggestive. Bootstrap (A–B): 1,000 iterations, seed = 42. Cross-reference: 20 types, ρ = −0.40.

## S4 Fig (line 304): rewritten

In a 6-type matched-scale analysis, the human–mouse cross-species ratio (obs/null = 0.317, exact p = 0.0028) was 1.92-fold lower than a human-versus-human comparison (obs/null = 0.607, exact p = 0.0083) in which Tabula Sapiens is set against human cells from three other datasets, each type drawn from a single dataset. A second human set, pooled across 203 datasets, gives 0.275 on the same landmarks (S1 Text). The ordering of within-species and cross-species values at this scale therefore depends on the comparison set and reflects atlas-level technical differences. With six landmarks no p-value can fall below 1/720, so none of these values can clear correction over the family of S13 Table. The donor-split analysis (S1 Text), within one atlas and one protocol, gives the expected ordering. Exact p-values from all 720 relabelings; n = 6 cell types.

## S5 Fig (line 307), panel A: rewritten

(A) Observed-to-null ratio (lower = stronger coherence) against the number of marker-similarity groups K, from 1 to 20, under two hierarchical clusterings of the species-averaged gene-space centroids: Ward linkage and average linkage on correlation distance (100,000-permutation within-group null). The ratio rises from the unrestricted anchor at K = 1 (0.522) toward 1.0 as groups shrink. Filled marks show where the observed configuration clears the null (p < 0.05 before correction) and open marks where it does not: under Ward linkage it clears the null through K = 14, and under correlation linkage through K = 19. Panel B is unchanged.

## S1 Table (line 310)

No change to the caption. The file changes: sheet 2 is regenerated with the corrected pan-Census and mouse lemur columns, and sheet 3 takes the corrected mouse lemur value.

## S3 Table (lines 315 and 316)

Title, submitted: "S3 Table. CellHint rank reversal analysis identifies annotation ontology and tissue composition as systematic drivers of cross-atlas per-type divergence ranking differences." Replace with: "S3 Table. CellHint rank comparison by cell type, with annotation ontology and tissue composition."

Body, submitted: "Three factors explain the rank reversals:". Replace with: "Three factors accompany the rank reversals:".

## S5 Table (line 322)

Submitted: "Human cell types are from Tabula Sapiens (TSP1)". Replace with: "Human cell types are from Tabula Sapiens".

## S6 Table (line 325)

Submitted: "the leading common principal component (CPC1, Krzanowski method)". Replace with: "the leading common principal component (CPC1)".

Submitted: "CPC1 computed via Krzanowski common principal component analysis on within-type covariance matrices". Replace with: "CPC1 is the leading principal component of the pooled within-type covariance; the Krzanowski statistic is the subspace similarity computed from such components".

Submitted: "ribosomal-exclusion sensitivity per Materials and Methods, The two-layer decomposition". Replace with: "ribosomal-exclusion sensitivity per Materials and methods, The two-layer decomposition".

Submitted: "(see Materials and Methods, The two-layer decomposition)". Replace with: "(see Materials and methods, The two-layer decomposition)".

## S8 Table and S9 Table (lines 330 and 331): the former S9 caption, split in two

S8 Table. Layer-1 coherence and ranking by Procrustes residual under per-gene standardization.

The primary pipeline normalizes centroids as means of log1p CP10K with no per-gene scaling; this control re-runs the shipped centroid → joint-PCA(33) → Procrustes → label-permutation-null path and the CPC1 computation after injecting per-gene standardization, holding PCA dimensionality at 33 (Scheme A: z-score across the 70 centroids; Scheme B: scanpy pp.scale across cells per species). Layer-1 coherence survives both (obs/null 0.522 → 0.606 [A] / 0.487 [B]; all p < 10⁻⁵, 100,000-permutation null) and the ranking by Procrustes residual is largely preserved (Spearman ρ vs primary = 0.54 [A] / 0.76 [B]). The CPC1 ribosomal dominance does not survive: ribosomal-dominated types collapse from 25/35 to 0/35 [A] / 1/35 [B]. Base reproduces the shipped values exactly (obs/null 0.5222, ranking ρ 1.000, CPC1 25/35) as a faithfulness gate. Seed 42.

S9 Table. Rank-1 CPC1 driver genes under per-gene standardization (Scheme B).

Under Scheme B (S8 Table) the conserved within-type axis resolves to canonical cell-type markers in seven cell types (B cell MS4A1, plasma cell TNFRSF17, hepatocyte APOB, endothelial EMCN, NK NKG7, basal KRT14, smooth muscle RGS5). The table gives the rank-1 CPC1 driver gene for each.

## S10 Table (line 334): rewritten

A null stricter than the lineage-stratified null (Fig 1C): type labels are permuted only within marker-similarity groups of the species-averaged gene-space centroids, at every number of groups K from 1 to 20 and under two hierarchical clusterings, Ward linkage (the primary partition) and average linkage on correlation distance, reusing the shipped stratified-permutation machinery. For each K and clustering the table gives obs/null, the permutation p (100,000 permutations), the group sizes, the number of singleton groups and the number of distinct within-group relabelings. A p of 1.0 × 10⁻⁵ is the floor of 100,000 permutations. Continuity anchors: K = 1 recovers the unrestricted null (obs/null 0.522, bit-identical); the lineage partition recovers 0.668. Under Ward linkage the observed configuration clears the null (p < 0.05 before correction) at every K from 1 through 14 (K = 5 → 0.721, K = 8 → 0.807, K = 10 → 0.903) and at no K from 15 on (K = 15 → 0.963, p = 0.086). Under correlation linkage it clears the null through K = 19 and not at K = 20 (0.967, p = 0.074). Correlation linkage splits off single types first, so at a given K it leaves the null more freedom: its K = 15 partition (obs/null 0.902, p = 5.6 × 10⁻⁴; 0.098 after correction over the family of S13 Table) permits about as many relabelings as the Ward partitions at K = 12 and 13, where obs/null is 0.922 and 0.932. Per-type residual is independent of marker-distinctness (Spearman ρ = −0.136, p = 0.44, n = 35). Seed 42.

## S13 Table (line 343): rewritten

Every test performed in this study, numbered, with its category, description, test type, sample size, statistic, value, raw p-value and Bonferroni-corrected p-value, and with a column that shows whether the entry is unchanged, corrected or new in the revision. The inventory has 219 entries. The correction is taken over the 175-member inferential family. Membership follows a single rule: a test joins the family when it yields one p-value for one hypothesis and the paper prints that p-value, states in words whether the comparison clears its null, reads its confidence interval against zero, or names the test in a reading rule fixed before the analysis was run. Of the 44 entries outside the family, which carry an em-dash in the corrected column, 22 report a pass rate over a sweep or over repeated sub-tests and 22 are descriptive or diagnostic quantities. The family counts tests performed rather than tests reported, so it includes entries whose results are not presented elsewhere in this paper, and no test left the family in revision. Tests added after submission are labelled post hoc. Throughout, 'significant' without qualification means a corrected p below 0.05. The rule's boundary cases, in both directions, are stated in the table's footnote.

### Footnote of S13 Table

1. Wider readings of the rule. The family has 175 members. Counting in addition every stored or printed p-value that the rule keeps out would give 330. Those 155 are p-values that a result file stores and no text prints, repeats of an inventoried test at another number of permutations or in a second place, sub-tests of a row that shows a range, and one p attached to a correlation that the paper uses for its size. One result changes status under that reading: the filtered joint transcription-factor test (T95), from 0.049 to 0.092. A result at the floor of 10,000 permutations stays below 0.05 (0.033).
2. Rows in the family that are not one p for one hypothesis. T11 has no p-value. T44, T47 and T48 each stand for a set of sub-tests and show their range or their best; for T44 the false-discovery correction is taken over nine gene sets.
3. Bounds. Where no permuted value reached the observed one, the raw p is the bound 1/(N + 1) and the corrected p is a bound. Two rows have a raw bound below 0.05 that cannot be shown below 0.05 after correction: T218 (1,000 draws) and T221 (20 random sets).
4. p-values computed for this table. For 47 family rows no result file stores a p-value. For 32 of them it is computed from the stored correlation and n (two-sided); 16 of those correlations are stored at three decimals, and the 13 adjusted correlations take n − 5 degrees of freedom. For the other 15 it is computed from the stored per-type values. T07 and T08 take their stored permutation p in place of the printed "< 0.001".
5. Signs. A correlation with the per-type Procrustes residual is signed against the residual itself. For T49, T50, T60 and T61 the submitted table showed the opposite sign, from a correlation with minus the residual or with rank position. No p-value changes.
6. Pass-rate rows. A pass-rate row counts the cells of its sweep or grid, and its note names any cell that is also a family row (T67 for the Ward sweep; T70 and T195 for the correlation-linkage sweep; T218 for the derangement control).
7. Corrected rows. A row whose computation was corrected keeps its number, and its note gives the submitted value. T34, T35 and T217 were recomputed after a fault in how the marker list was read was corrected. T51 and T52 are no longer reported in the paper, because the inputs of that test cannot be reconstructed from the deposit, and they remain counted.
8. Columns carried from the submitted table. Status is the design status given in the submitted inventory; an entry added in revision shows "Post hoc" where the test was added after submission, and a dash where it belonged to the submitted analyses and had not been inventoried. Figure/Table names the figure, table or supporting text that shows the result; a dash means that none does, the result being in the main text or, for an entry whose note says so, in the deposit alone.
9. Names of the measures. A name in parentheses or in a value cell is the name in the code: procrustes_residual, Procrustes residual; pearson_dist, raw correlation distance; spearman_dist, rank-correlation distance; pearson_dist_genestd, gene-standardized correlation distance; pearson_dist_specificity, specificity distance; euclidean, Euclidean distance.

## S14 Table (line 346): two sentences

Submitted: "Values are the deposited primate-replication results reproduced unchanged; the table adds the retained dimension, the chance level and the margins, none of which is stated elsewhere." Replace with: "Values are computed from the recovered counts (Materials and methods); the table gives the retained dimension, the chance level and the margins, none of which is stated elsewhere."

Submitted: "k = 1 carries the smallest margin in all twelve pair, weighting and rotation-arm combinations, the smallest of them 0.014 (Human–Marmoset, unscaled, post-rotation) against a largest of 0.316." Replace with: "k = 1 carries the smallest margin in six of the twelve pair, weighting and rotation-arm combinations; the smallest margin is 0.089 (Macaque–Marmoset, standardized, post-rotation) and the largest 0.427."

## New supporting tables

S15 Table. Agreement of per-type rankings between the primary pair and four further atlas pairs, for the Procrustes residual and five alignment-free measures. For each measure and pair: the arm of the primary comparison that is replaced, the number of shared types, Spearman ρ with its Fisher 95% interval and, for the five alignment-free measures, a bootstrap 95% interval, the raw and Bonferroni-corrected p-value, and, for the gene-standardized distance, the value after adjustment for distinctiveness and cell count. Added after submission.

S16 Table. Concordance of per-type rankings between species pairs in two harmonized, within-protocol atlases. Basal ganglia: the three pairings of species pairs on 50 common types, for the Procrustes residual and five alignment-free measures, unadjusted and adjusted for distinctiveness and cell count, with raw and corrected p-values for the three measures that enter the family. Cortex (the middle-temporal-gyrus series of Jorstad et al.[2]; five primates): the three pairings among the species pairs that share the rhesus arm (42 common types), the three among those that share the marmoset arm (43 types), and one comparison of two pairs with no species in common (human–rhesus against chimpanzee–marmoset; 39 types), for the same six measures, unadjusted and adjusted; these correlations carry no p-value. Each correlation is given with its Fisher and bootstrap 95% intervals, and the median over each set of three pairings has a row of its own. Added after submission.

S17 Table. The fifteen datasets of the pan-Census replication. For each: species, CZ CELLxGENE dataset identifier and collection, title, assay, the number of cells used, their developmental stages with the number of cells at each, and the checksum of the file read.

S18 Table. Layer 2 under three adjustments. Subspace similarity S before and after the centroid-optimal rotation at k = 1, 3 and 5, with its permutation-null mean and p, unadjusted and under adjustments A (detection rate and library size), B (donor) and C (both), for the primary pair and the three primate pairs. Added after submission.

## S1 Text (line 349)

Submitted: "the ten mechanistic null tests for the per-type ranking". Replace with: "the nine mechanistic null tests for the per-type residual".

Append one sentence to the caption: "Sections 15 to 23 report the analyses added after submission."

## To confirm with the engineer when the review copy is built

1. S1 Fig, panel C: as point 1 of the list in `MAIN_TEXT_PROPOSED.md` (the stored power curve).
2. S13 footnote, item 4: 47 = 32 + 15, with 16 correlations stored at three decimals and 13 adjusted, by the column `raw_p_how` of `s13_inventory_closed_v2.csv`.
3. S13 footnote, item 8: that every entry added in revision has a Status and a Figure/Table cell after the build, by the rule of the brief.
4. S16 Table: that the file has the rows the caption names, with the measures named as in S15 Table.
5. S17 Table: that every column named in the caption is in the file and filled, and that the empty column is gone.
