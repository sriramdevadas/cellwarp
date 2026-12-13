# PONE-D-26-42571: proposed main text, keyed to the submitted file

Built by script on 2026-11-22 from the changes document at revision 162. Target: `docs/submission/plosone/manuscript_combined.txt` at commit `4b2d14b` (352 lines). Companion file for the supporting text and captions: `SUPPORTING_TEXT_PROPOSED.md`.

**Fifth issue.** Made on 2026-12-13 by script from the fourth issue, which the fourth pass of brief 10A applied (sha256 `76780644...0c1aa711`). It is applied to the submitted file in the same way, entry by entry. The entries that differ from the fourth issue are listed under "Changed since the fourth issue"; every other entry is word for word that of the fourth issue.

## How to read this file

- `M n` is line n of the submitted `manuscript_combined.txt`. The review-PDF line numbers are given beside it.
- **Replace the whole paragraph**: the paragraph at that line is replaced by the text in the fence, exactly.
- **Replace fragments**: inside that paragraph each OLD string occurs exactly once and is replaced by its NEW string. Nothing else in the paragraph changes.
- **After M n**: new paragraphs or a table are placed after that line, each as its own paragraph.
- Paragraphs and lines that are not listed are unchanged.
- Citation numbers in the proposed text are those of the SUBMITTED reference list. `[ref A]`, `[ref B]`, `[ref C]` and `[ref D]` are the four new references. All numbers are reassigned at the end by the rule under References.
- Text inside a fence is manuscript text. Text outside a fence is instruction.

## Title page

### M6 (review PDF lines 1-2): replace the title
Source: changes document, table .593. Submitted: "Conserved geometry of cell-type identity across mammals, and a resolution limit on per-type divergence"

~~~text
Conserved geometry of cell-type identity across mammals, and a limit on ranking cell types by Procrustes residual
~~~

### M8 (review PDF lines 3-4): replace the short title
Source: changes document, table .593. Submitted: "Short title: Conserved cell-type geometry across mammals and the limits of per-type divergence"

~~~text
Short title: Conserved cell-type geometry across mammals and the limits of Procrustes residual rankings
~~~

Lengths: title 113 characters, short title 90 characters.

### M10 to M14: title page in the journal's style (journal requirement 1)
These lines follow the PLOS ONE title-page sample. The wording of the affiliation changes; nothing else about the author does.

- M10 `Authors:` is dropped. The sample has no such label.
- M11 becomes `Sriram Devadas` with the affiliation number and the corresponding-author asterisk as superscripts (1 and *).
- M12 becomes `1 Independent Researcher, Acton, Massachusetts, United States of America` (the number as a superscript).
- M14 becomes two lines: `* Corresponding author` and `E-mail: sriram@sriramdevadas.com (SD)`.

## Abstract

### M22 (review PDF lines 10-32): replace the whole paragraph
Source: changes document, block .1092. Submitted paragraph begins: "The relative positions of cell types in transcriptomic space (the geom…"
Agreed on 20 November. 300 words.

~~~text
The relative positions of cell types in transcriptomic space (the geometry of cell-type identity) are widely assumed conserved across species, and comparative studies rank cell types by how far each has diverged. These are different claims, and they fare differently. We treat each type as a landmark (its mean expression across orthologous genes) and use Procrustes superimposition to separate the configuration of types from the orientation of each type's internal spread. In human and mouse, the configuration is conserved far beyond chance: cross-species disparity is 0.52 times the null median (1 = chance; p < 10⁻⁶). Much of that margin reflects coarse marker structure, though a smaller residual persists when labels are permuted only within marker-similarity groups. The conservation is carried disproportionately by the genes whose own expression is most conserved, themselves enriched for identity transcription factors. Within-type covariance orientation is also shared: matched types agree more closely than mismatched ones, before and after the centroid-optimal rotation and after adjusting for library size, detection rate and donor. After rotation it is absent at one dimension, and its leading axis is ribosomal in most types. The rotation compresses statistic and null together, so the agreement does not show that the two layers carry independent information. The decomposition replicates across three primate pairs from a harmonized basal-ganglia atlas (p < 10⁻⁴). Rankings of cell types by Procrustes residual behave differently: stable when cells are resampled, less so across donors, and not demonstrably correlated across four atlas pairs. The limit belongs to the measure. In a calibrated simulation of the pipeline, rank recovery peaks at ρ ≈ 0.45 and does not rise with more cells. Rankings by gene-standardized correlation, however, agree more closely (ρ = 0.63–0.93). A Procrustes-residual ranking from a single atlas pair is an atlas-specific observation, not a resolved biological ordering.
~~~

M25 (keywords) is unchanged.

## Introduction

M33 and M37 are unchanged.

### M35 (review PDF lines 48-54): replace one fragment
Source: changes document, blocks .34141 and .34328. Paragraph begins: "The two levels behave differently. Layer 1 is the arrangement of those…"

Fragment 1: the last two sentences
OLD (occurs once in this paragraph):
~~~text
The conserved arrangement is reproducible. The per-type divergence ranking that the same framework yields, though widely reported[2,3], is not recoverable from current data.
~~~

NEW:
~~~text
The conserved arrangement is reproducible. Rankings of cell types by divergence are widely reported[2,3]; the one this framework yields, by Procrustes residual, does not reproduce across atlases, whereas a ranking by gene-standardized correlation computed on the same data agrees across them more closely.
~~~

### M39 (review PDF lines 65-79): replace the whole paragraph
Source: changes document, block .34652. Submitted paragraph begins: "Applying Procrustes superimposition to ontology-matched cell-type cent…"

~~~text
Applying Procrustes superimposition to ontology-matched cell-type centroids, we find the configuration conserved across the primate–rodent divergence and independently within primates; the second layer (the orientation of within-type covariance) conserved as well and replicating in an independent primate atlas; and the configuration carried by the genes whose expression is most conserved across species. The ranking of cell types by Procrustes residual, by contrast, is stable when cells are resampled within an atlas, less so across donors, and not demonstrably correlated across atlases. A simulation of the pipeline, calibrated to the observed signal, and orderings planted in real cells show that this limit belongs to the measure and that more cells do not lift it. On the same atlas pairs a ranking by gene-standardized correlation agrees more closely (ρ = 0.63 to 0.93), though we do not show that it orders types by divergence. Conserved cell-type geometry is therefore measurable; which types have diverged most is not resolved by the Procrustes residual. Concretely, a Procrustes-residual ranking reported from a single atlas pair should be read as an atlas-specific observation rather than a resolved biological ordering. This paper marks where that boundary falls. Because the ranking result is negative, the paper reports the checks behind it: a simulation with measured detection power and false-positive rate (100% and 4.8% against a nominal 5%), leave-one-out cross-validation of the configuration, a 1,000-iteration bootstrap of the rankings, a comparison with alternative per-type measures, and an inventory of every statistical test performed, with its correction family.
~~~

## Results 1

M47 (heading) is unchanged.

### M49 (review PDF lines 82-92): replace the whole paragraph
Source: changes document, block .14901. Submitted paragraph begins: "Across 35 cell types matched between human and mouse by Cell Ontology …"

~~~text
Across 35 cell types matched between human and mouse by Cell Ontology label, the arrangement of cell-type centroids in transcriptomic space is conserved far beyond chance. Representing each type as its mean expression across 16,959 one-to-one orthologs and aligning the two species' configurations by Procrustes superimposition, the observed cross-species disparity is roughly half that of randomized configurations (observed-to-null ratio 0.52; p < 10⁻⁶, one million permutations; Fig 1A,B). Lower ratios indicate stronger conservation. The scale has no absolute interpretation, so 0.52 is read against measured anchors and not against a threshold. Chance is 1. At the other end, two halves of the human atlas drawn within tissue sit at 0.03, whereas two halves that divide its 24 donors sit at 0.39: donors and tissues are confounded in that atlas, so the donor halves differ in which tissues they contain (S1 Text). Pairs of tissues within a species average 0.47 (S2 Fig). What two samples share can therefore move the ratio a long way before any species difference enters, and the cross-species value has to be read with composition matched. When the cells of each type are reweighted so that the two species have the same tissue mixture, over the 29 types present in the 15 tissues that both atlases sample, the ratio is 0.505 (p < 10⁻⁴), against 0.489 on the same types without reweighting (S1 Text). Tissue composition thus contributes little to the cross-species value, which stands far above the tissue-matched floor. The ratio also depends on the expression transform and on the number of landmarks, so magnitudes are compared only within one transform and one landmark set (Materials and methods), and between independently built atlases it carries technical differences that can be as large as the species difference (Results section 4). The 1:1 ortholog restriction also means this magnitude characterizes the conserved orthologous portion of the transcriptome, not the transcriptome as a whole.
~~~

### M52 (review PDF lines 94-107): replace two fragments (Fig 1 legend)
Source: changes document, block .65172. Paragraph begins: "(A) Pipeline. Cell-type centroids are computed independently for human…"

Fragment 1: Fig 1 legend, panel D: two values
OLD (occurs once in this paragraph):
~~~text
(obs/null 0.35; p < 10⁻⁴; n = 15). This panel plots a different species pair, so its observed distance (21.8)
~~~

NEW:
~~~text
(obs/null 0.34; p < 10⁻⁴; n = 15). This panel plots a different species pair, so its observed distance (21.35)
~~~

Fragment 2: Fig 1 legend, panel C: one spelling
OLD (occurs once in this paragraph):
~~~text
versus the grey global null
~~~

NEW:
~~~text
versus the gray global null
~~~

### M54 (review PDF lines 108-124): replace the whole paragraph
Source: changes document, block .16915. Submitted paragraph begins: "Two controls rule out the two measurement explanations most likely to …"
This is the submitted paragraph without its two sentences on the marker-similarity null, which move into the new paragraph below.

~~~text
Two controls rule out the two measurement explanations most likely to produce this result. The signal is not manufactured by the shared embedding: when each species is embedded independently and the configurations aligned without any joint basis, conservation is at least as strong (S1 Fig). And it is not merely lineage-level clustering (immune cells near immune cells, epithelial near epithelial), because a permutation test that shuffles labels only within lineage blocks, holding coarse structure fixed, still finds the observed configuration significantly ordered (obs/null 0.67; p < 10⁻⁴; Fig 1C). Cell types occupy conserved positions relative to their neighbors, not just conserved neighborhoods. Dropping parent labels whose child types are also present, or the children in their place, leaves the configuration conserved at the permutation floor on the reduced landmark sets (obs/null 0.52 at 30 types and 0.54 at 26; each p < 10⁻⁴; S1 Text).
~~~

### After M54: insert a new paragraph (Results 1, paragraph 3: the marker-similarity null)
Source: changes document, block .17931.

~~~text
A stricter null asks how much of the signal lies beyond marker-defined structure: it shuffles labels only within groups of cell types with similar expression profiles. Its answer depends on how finely the types are grouped and on how the groups are formed, so we ran it at every number of groups K from 1 to 20 under two hierarchical clusterings of the same centroids (S5 Fig, S10 Table). Within this sweep, clearing the null means p < 0.05 before correction. Under Ward linkage, the primary partition, obs/null rises from 0.52 with no restriction to 0.72 at K = 5 and 0.90 at K = 10. The observed configuration clears the null at every K through 14 and no longer does from K = 15 (0.96, p = 0.086). Under average linkage on correlation distance it clears the null through K = 19. That clustering splits off single types first and so leaves the null more freedom at a given K; at a matched grain the two agree, and its result at K = 15 does not extend the Ward result to finer groups (S1 Text). Three statements follow, and the conclusions drawn from the configuration are limited to them. Most of the unrestricted margin reflects coarse marker structure: the ratio is already 0.90 at ten Ward groups. A smaller residual persists within marker-similarity groups under either clustering. And conservation of the arrangement among the most similar types is not demonstrated.
~~~

### M56 (review PDF lines 125-134): replace two fragments
Source: changes document, block .20295. Paragraph begins: "The conservation is not confined to a single atlas pair, and the mamma…"

Fragment 1: mouse lemur value
OLD (occurs once in this paragraph):
~~~text
(obs/null 0.35; p < 10⁻⁴; Fig 1D)
~~~

NEW:
~~~text
(obs/null 0.34; p < 10⁻⁴; Fig 1D)
~~~

Fragment 2: the last sentence, deleted (cut list for Results, item 8a)
OLD (occurs once in this paragraph):
~~~text
 Conserved cell-type configuration is thus a property of more than one species pair: it holds across the primate–rodent divergence (~90 Myr, two mammalian orders), the deepest split tested, and extends to a shallower split within primates.
~~~

NEW: nothing. The old string is deleted.

M58 is unchanged.

## Results 2

M61 (heading), M63 and M65 (Fig 2 title) are unchanged.

### M66 (review PDF lines 169-198): replace two fragments (Fig 2 legend)
Source: changes document, block .65523. Paragraph begins: "Krzanowski subspace similarity S measures the agreement between two se…"
The OLD string of fragment 1 runs from "(C) The decomposition replicates" to the end of the legend. Panel B is unchanged, and panel A apart from the spelling of one sentence (fragment 2).

Fragment 1: Fig 2 legend, panel C to the end of the legend
OLD (occurs once in this paragraph):
~~~text
(C) The decomposition replicates on three same-protocol primate pairs from a harmonized 10x basal-ganglia atlas (Human–Macaque, Human–Marmoset, Macaque–Marmoset), under unscaled and per-gene-standardized weightings: in every pair, at every k, the centroid-optimal rotation compresses the covariance axis while it stays above its permutation null (all p < 10⁻⁴; diamonds mark null means). S14 Table gives the underlying values with the retained dimension, the chance level and the observed-minus-null margin for each cell. Italic fractions (18/55, 7/52, 5/52) give the number of types whose top standardized covariance driver is a canonical identity marker, against a fixed 95-gene marker list: a minority in every pair. A driver counts as canonical by membership in a fixed brain-marker list applied globally, without checking that the marker is specific to the type it drives, so these index proximity to identity structure rather than validated per-type marker calls; the corresponding unscaled fractions are 0. The list is closed, so a genuine identity marker absent from it goes uncounted; the absent specificity check works the other way, so the net direction of bias is unknown. The macaque arm also pools two Macaca species at genus level (S1 Text). Under standardization the axis moves off housekeeping structure toward identity markers without resolving to them for most types.
~~~

NEW:
~~~text
(C) The decomposition replicates on three same-protocol primate pairs from a harmonized 10x basal-ganglia atlas (Human–Macaque, Human–Marmoset, Macaque–Marmoset), computed from recovered counts under unscaled and per-gene-standardized weightings: in every pair, at every k, the centroid-optimal rotation compresses the covariance axis while it stays above its permutation null (all p < 10⁻⁴). The panel shows k = 5, and diamonds mark null means. S14 Table gives the underlying values at every k, with the retained dimension, the chance level and the observed-minus-null margin for each cell. A canonical identity marker is the top standardized covariance driver in 11 of 55, 9 of 52 and 8 of 52 types, against a fixed 95-gene marker list: a minority in every pair (1, 2 and 2 under unscaled weighting). These fractions are a coarse index and not validated per-type marker calls (Materials and methods; S1 Text). The macaque arm also pools two Macaca species at genus level (S1 Text).
~~~

Fragment 2: Fig 2 legend, panel A: spelling
OLD (occurs once in this paragraph):
~~~text
The colour scale is global; no column is normalised against its own null.
~~~

NEW:
~~~text
The color scale is global; no column is normalized against its own null.
~~~

### After M66: insert a new paragraph (Results 2, paragraph 2: sensitivity to technical factors)
Source: changes document, block .22090.
It follows the Fig 2 legend, which stays directly after its first citing paragraph (M63).

~~~text
Two technical factors could produce shared orientation without shared biology, and we tested both. A leading within-type axis can track how many genes or molecules a cell yields, and a type sampled from several donors or assays can carry between-donor shifts inside its covariance. We repeated the analysis after (A) regressing each cell's detection rate and log total count out of its coordinates within each type and species, (B) centering each cell on the mean of its donor-and-assay group, and (C) both (Materials and methods). The adjustments are not small: they remove a median of 21% to 58% of the within-type variance, depending on version and species. Under every version the agreement at k = 3 and k = 5 remains above its null at the permutation floor, before and after rotation, and the ratio of the post-rotation statistic to its null stays between 1.27 and 1.31 (S18 Table). Both caveats survive the adjustments. At k = 1 the post-rotation statistic lies below its null in every version; before rotation the k = 1 p-value falls under two of the adjustments but is not significant after correction, so we draw no conclusion at one dimension. A ribosomal-protein gene remains the strongest driver in 13 to 23 of the 35 types, against 25 unadjusted (S1 Text). Shared orientation at k = 3 and k = 5 is therefore not explained by library complexity or donor composition, and the k = 1 and ribosomal caveats stand.
~~~

### M68 (review PDF lines 199-217): replace the whole paragraph
Source: changes document, block .24128. Submitted paragraph begins: "This second layer is estimated from individual cells, which raises a q…"

~~~text
This second layer is estimated from individual cells, which raises a question the configuration does not: is the conserved orientation a property of the biology, or of the particular atlas in which it was measured? We tested it on an independent, same-protocol atlas, the harmonized 10x basal-ganglia atlas of the Human and Mammalian Brain Atlas consortium[12], in three cross-species pairs among human, macaque, and marmoset (52 to 55 matched cell types, each above a 100-cell inclusion threshold; per-type counts run from 108 to 145,491, and in the macaque–marmoset pair from 110 to 83,269). Expression was normalized as in the primary pair, from integer counts that were recovered exactly from the analyzed matrix and equal the raw counts of a later version of the atlas (Materials and methods). The two-layer structure replicates in all three: the centroid-optimal rotation compresses the covariance agreement at every subspace dimension tested, each beyond its permutation null (all p < 10⁻⁴; Fig 2C, S14 Table). Those p-values test each post-rotation statistic against its own label-shuffle null; the pre-versus-post difference is not itself tested. The replication also holds in all three pairs after each of the adjustments for detection rate, library size and donor described above (S1 Text). The macaque arm is a genus-level pool of two Macaca species, following the source atlas; restricting it to the six Macaca mulatta donors and recomputing both affected pairs reproduces the compression at every subspace dimension under both weightings (S1 Text). The three pairs come from one atlas and are not independent of one another, but they reproduce the human–mouse finding in a second consortium, protocol, and tissue.
~~~

### M70 (review PDF lines 218-232): replace the whole paragraph
Source: changes document, block .26269. Submitted paragraph begins: "The conserved orientation is not explained by expression magnitude or …"

~~~text
The conserved orientation does not depend on expression magnitude, and it survives removal of the transcript-length direction. Per-gene standardization removes the dominance of high-mean housekeeping genes: the ribosomal-protein driver that tops the axis in 25 of 35 human–mouse types unscaled drops to 1 of 35. Projecting the transcript-length axis out of the standardized expression leaves the compression essentially unchanged in every pair: post-rotation S shifts by at most 0.07 in absolute terms and still clears its null wherever it did before. A weaker association, of loading size with gene length, is not removed by the projection (Materials and methods). Under standardization the axis moves off housekeeping structure toward cell-identity markers, though a canonical marker is the single strongest driver for only a minority of types: 11 of 55 in Human–Macaque, 9 of 52 in Human–Marmoset and 8 of 52 in Macaque–Marmoset, against 1, 2 and 2 under unscaled weighting. These fractions are a coarse index and are reported descriptively (S1 Text).
~~~

### M72 (review PDF lines 233-237): replace one fragment
Source: corrections of 13 December. Paragraph begins: "Same protocol is the point: a whole-cell to single-nucleus comparison …"

Fragment 1: the first sentence becomes two
OLD (occurs once in this paragraph):
~~~text
Same protocol is the point: a whole-cell to single-nucleus comparison would confound assay with biology, in nuclear data the leading covariance axis tracks transcript length, not identity (S2 Text), so the primate replication, not a cross-protocol pair, is the informative test of Layer 2.
~~~

NEW:
~~~text
Same protocol is the point. A whole-cell to single-nucleus comparison would confound assay with biology, because in nuclear data the leading covariance axis tracks transcript length, not identity (S2 Text); the primate replication, not a cross-protocol pair, is therefore the informative test of Layer 2.
~~~

M74 is unchanged.

## Results 3

M77 (heading) and M81 (Fig 3 title) are unchanged.

### M79 (review PDF lines 243-259): replace the whole paragraph
Source: changes document, block .29271. Submitted paragraph begins: "The configuration signal is not specific to one atlas pair; it recurs …"

~~~text
The configuration signal is not specific to one atlas pair; it recurs across independently constructed atlases. Three single-source cross-species replications are each significantly conserved (obs/null 0.45–0.55, each p < 10⁻⁴; Fig 3). A second mouse atlas (Sun 2023) and a single-nucleus mouse atlas built on an assay independent of both original datasets (PanSci) each replace the mouse arm of the primary comparison, and a human harmonized meta-atlas (CellHint) replaces the human arm. None of the nine CellHint datasets used belongs to the Tabula Sapiens collection, and the two share no donor (Materials and methods). Because obs/null is not comparable across analyses with different type counts, each replication is read against a matched baseline: the primary restricted to that replication's own matched types, rather than the primary at 35 types. On that basis the three single-source replications sit 0.02 to 0.12 above their matched baselines. Two further comparisons replace both arms. A pooled replication assembled from fifteen datasets in fifteen collections (six human, nine mouse) that share neither original atlas is significantly conserved (pan-Census; obs/null 0.812, p < 10⁻⁴, n = 22). So is a pairing of a microwell-based mouse atlas (MCA[13]) with a pooled human set drawn from the CZ CELLxGENE Census[14] outside Tabula Sapiens (HCA; obs/null 0.733, p < 10⁻⁴, n = 17). These sit 0.38 and 0.19 above their baselines. Replacing one arm of the comparison costs little; replacing both costs more, though both of these comparisons also pool heterogeneous sources, and their magnitudes are not on the scale of the single-source pairs. The signal is present even in data that share nothing with the primary.
~~~

### M82 (review PDF lines 260-279): replace the whole paragraph
Source: changes document, block .67020. Submitted paragraph begins: "Obs/null is the observed cross-species Procrustes distance over its pe…"
Fig 3 legend.

~~~text
Obs/null is the observed cross-species Procrustes distance over its permutation-null median (below 1 indicates conservation; 1, the dashed line, is chance); each bar shows obs/null with n and p. Bars are grouped by the arm of the primary comparison they replace. Mouse arm replaced: a second mouse atlas (Sun 2023) and a single-nucleus atlas (PanSci). Human arm replaced: a human meta-atlas (CellHint), which shares no dataset or donor with Tabula Sapiens, and a six-type liver atlas (Andrews), which is significant before correction only (hatched bar; exact p). Both arms replaced: a pooled replication drawn from fifteen datasets that share neither original atlas (pan-Census), and a microwell-based mouse atlas against a pooled human Census set (MCA[13] × HCA[14]). Horizontal segments mark each replication's matched-n primary baseline: the primary re-run on that bar's own matched types, because obs/null is not comparable across analyses with different type counts. The primary carries none, since its matched set is all 35 types and the same computation returns its own value. Significance and distance above baseline answer different questions, and only the second is on a common scale across bars (S1 Text).
~~~

### M84 (review PDF lines 280-291): replace the whole paragraph
Source: changes document, block .31243. Submitted paragraph begins: "Two attempts do not reach significance, and in both the cause is techn…"

~~~text
Two further comparisons are weaker, and we report them with their limits. A six-type liver atlas (Andrews), which replaces the human arm with a single tissue, is conserved at the uncorrected level only (obs/null 0.656; exact p = 0.022; n = 6), 0.33 above its matched baseline. With six landmarks no permutation p-value can fall below 1/720, so this result cannot survive correction for multiple testing. A human–macaque comparison is consistent in direction but underpowered at twelve matched types, one of which carries the markers of another lineage (S1 Text), and it does not clear Bonferroni correction over the inferential family enumerated in S13 Table either (raw p = 0.0043; 0.75 corrected). Neither is interpreted further. The primary, the three single-source replications and the two comparisons that replace both arms survive that correction at their permutation floors.
~~~

### M86 (review PDF lines 292-295): replace the whole paragraph
Source: changes document, block .32099. Submitted paragraph begins: "The configuration, then, recurs across independent atlases, and where …"

~~~text
The configuration, then, recurs across independent atlases, including two comparisons that share neither arm with the primary. This makes the behavior of the per-type readout the same alignment produces, the ranking of cell types by Procrustes residual, all the more striking, because it shares none of this robustness.
~~~

## Results 4

### M89 (review PDF lines 296-297): replace the heading
Source: changes document, block .3949. Submitted: "4. Per-type divergence rankings are precise within an atlas but not resolvable across atlases"

~~~text
4. Rankings by Procrustes residual are stable within an atlas but do not reproduce across atlases
~~~

### M91 (review PDF lines 298-313): replace the whole paragraph
Source: changes document, block .4084. Submitted paragraph begins: "The same alignment that yields the conserved configuration also yields…"

~~~text
The same alignment that yields the conserved configuration also yields the single most-requested output of a cross-species comparison, a ranking of cell types by how far each has moved. Here that ranking is the per-type Procrustes residual, and it behaves nothing like the global signal. Within one atlas it is stable when cells are resampled: every one of the 35 types holds its rank, with a median 95% confidence interval of three ranks (Fig 4A; S3 Fig), and rankings from two halves of the cells drawn within tissue agree at ρ = 0.99. That interval excludes donor-level variation. When the 24 human donors are instead split into two halves of 12, with the mouse arm held fixed, the two rankings agree at ρ = 0.73 (range over 20 splits, 0.63 to 0.81), against 0.88 and 0.94 for raw and gene-standardized correlation distance on the same halves (S1 Text). No single pre-specified factor we tested explains the ranking (network centrality, sequence conservation, expression-level confounds, and others; S1 Table, S1 Text), although at 35 types those tests have roughly 37% power against a correlation of 0.30 and so rule out strong rather than moderate associations. Across atlases the ranking does not reproduce. Recomputed on the cell types each pair shares, it is not demonstrably correlated between the primary pair and four further atlas pairs (Table 1): Spearman ρ = +0.19, +0.14, −0.14 and −0.30, each with a 95% confidence interval that includes zero. Three of the four replace one arm of the primary comparison and so are not independent of it; the fourth, pan-Census, replaces both. With atlas treated as a factor, cell type accounts for none of the variance in rank (intraclass correlation 0.00, 95% CI 0.00 to 0.09; S1 Text). The types ranked most precisely within an atlas tend, if anything, to shift most across them, though the trend is only suggestive (ρ = −0.40, 95% CI −0.73 to +0.08, p = 0.080, n = 20; Fig 4B).
~~~

### M93 (review PDF lines 314-315): replace the Fig 4 title
Source: changes document, block .68576. Submitted: "Fig 4. Per-type divergence rankings are precise within an atlas but not resolvable across atlases."

~~~text
Fig 4. Rankings by Procrustes residual are stable within an atlas but do not reproduce across atlases.
~~~

### M94 (review PDF lines 315-330): replace the whole paragraph
Source: changes document, block .68679. Submitted paragraph begins: "(A) Within-atlas precision: each of the 35 cell types holds a stable d…"
Fig 4 legend.

~~~text
(A) Within-atlas stability: each of the 35 cell types holds its rank by Procrustes residual when cells are resampled (median 95% confidence interval = 3 ranks; all 35 stable). The intervals resample cells within type and exclude donor-level variation. (B) Across atlases the ranking does not reproduce (Table 1). Plotting within-atlas precision (95% CI width) against cross-atlas rank shift, the types pinned most precisely within an atlas tend to move most across them, though at this n the trend is only suggestive. (C) A plant-and-recover simulation of the pipeline: at the calibrated signal, recovery of the planted ranking peaks at ρ ≈ 0.45 and does not rise as more cells are sampled (50–2,000; three signal levels shown). Points are medians of 100 replicates and bars show the interquartile range. The ceiling is a property of this model, its calibration and this measure; it does not establish that the limit lies in the atlases.
~~~

### After M94: insert Table 1
Source: changes document, blocks .5982 (title), .6077 (table) and .6551 (legend). Table 1 is set as a Word table after the Fig 4 legend: Fig 4 and Table 1 are both first cited in the paragraph at M91, Fig 4 first. The title goes above the table and the legend below it.

~~~text
Table 1. Agreement of per-type rankings between the primary pair and four further atlas pairs.
~~~

| Atlas pair | Arm replaced | Types | Procrustes residual | Gene-standardized correlation | Raw correlation |
| --- | --- | --- | --- | --- | --- |
| Sun 2023 | mouse | 15 | +0.189 (−0.387, 0.659) | +0.657 (0.186, 0.883) | +0.925 (0.771, 0.977)* |
| PanSci | mouse | 16 | +0.141 (−0.409, 0.616) | +0.753 (0.383, 0.915) | −0.859 (−0.953, −0.612)* |
| CellHint | human | 15 | −0.139 (−0.629, 0.430) | +0.932 (0.791, 0.979)* | +0.118 (−0.447, 0.616) |
| pan-Census | both | 22 | −0.304 (−0.659, 0.161) | +0.631 (0.260, 0.839) | +0.404 (−0.049, 0.719) |

~~~text
Spearman ρ across the cell types each pair shares with the primary, with both rankings recomputed on those types. Intervals are Fisher 95% intervals (standard error 1.06/√(n − 3)). Three further measures, and bootstrap intervals for the five alignment-free measures, are in S15 Table. An asterisk marks a correlation that is significant after Bonferroni correction over the family of S13 Table.
~~~

### After M94: insert two new paragraphs after Table 1 (Results 4, paragraphs 2 and 3)
Source: changes document, blocks .6823 and .8095.

~~~text
The failure is specific to the measure, and three observations show it. First, on the same four atlas pairs a ranking by gene-standardized correlation distance between centroids agrees with the primary on every pair: ρ = +0.66, +0.75, +0.93 and +0.63, every interval excluding zero (Table 1). It is the only one of five alternative measures for which that holds. Under the correction this paper applies to every test, one of the four (CellHint) is significant, and the other three are significant before correction only (S13 Table). Raw correlation distance agrees on the same-protocol pair, reverses on the single-nucleus pair and is unresolved on the other two (Table 1). Second, rankings from different measures do not agree with one another on identical data: the Procrustes ranking correlates at 0.16 with the raw-correlation ranking and at 0.16 with the gene-standardized one, and those two correlate at 0.08. A divergence ranking is therefore not one quantity, and each ranking has to be named by its measure. Third, in a harmonized single-protocol atlas the correlation-based measures agree across species arms far better than the Procrustes residual does: in the basal-ganglia atlas the cross-arm concordance is 0.96 for gene-standardized correlation and 0.90 for raw correlation, against 0.37 for the Procrustes residual (0.79, 0.68 and 0.34 after adjustment for cell-type distinctiveness and cell number; S16 Table). Both correlation-based measures are significant after correction in all three pairings of that atlas, adjusted or not; the Procrustes residual is in one of the three.
~~~

~~~text
Agreement across atlases is not the same as ordering by divergence. The gene-standardized distance tracks how distinctive a type's expression profile is (|ρ| 0.68 to 0.78; S1 Text), and after adjustment for distinctiveness and cell number its cross-atlas concordance is 0.67, 0.04, 0.76 and 0.33 on the Sun 2023, PanSci, CellHint and pan-Census pairs. The interval excludes zero on the first and third only, and none of the four is significant after correction. Whether the same ordering appears between two atlases of one species is not settled by these data (S1 Text). In the planting test described below it recovers a planted ordering under one design (ρ = +0.83) and inverts it under another (−0.65). We therefore report the agreement and make no claim that this ranking measures divergence.
~~~

### M96 (review PDF lines 331-357): replace the whole paragraph
Source: changes document, block .8893. Submitted paragraph begins: "Reproducible is not the same as accurate, and a plant-and-recover simu…"

~~~text
Why the Procrustes residual fails can be studied by planting a known ranking and trying to recover it. In a simulation of the pipeline (500 genes, Gaussian expression, one true ranking, and a signal calibrated to one summary statistic of the real data), re-sampling the same data recovers the same ranking almost perfectly (test-retest ρ = 0.994), which is the within-atlas stability reproduced in silico. But recovery of the planted order peaks at ρ ≈ 0.45 and does not rise as more cells are sampled, from 50 to 2,000 per type (Fig 4C). Across 100 replicates the median is 0.44 to 0.46 at the calibrated signal, and the largest decline with cell number (0.025 to 0.045) lies well inside the spread between replicates (interquartile range at least 0.18). The ceiling is a property of this model and its calibration, not a universal constant: recovery is not monotone in signal strength (0.42 and 0.43 at the two bracketing strengths), and sweeping the assumed spread of true divergences over a six-fold range moves it between 0.45 and 0.50 (sweep_spread_results.json, deposited with the code). The same behavior appears with real cells. When a ranking is planted in the Tabula Sapiens cells themselves, as a displacement of each type in a random direction, along its own identity axis, or as a change in the direction of that axis, the Procrustes residual recovers it at ρ = +0.24, −0.39 and +0.29, where a rank-correlation distance recovers it at +0.91, +0.78 and +0.59 (S1 Text). Part of the cause is the joint principal-component step, which retains a median 14% of a displacement in a random direction, so most of that movement never reaches the residual. It is not the whole cause: a displacement along the identity axis is retained almost entirely (97%), yet the residual orders it inversely. Recovery is flat from 100 cells per type to all cells under the first two designs, so sampling depth is not the binding constraint for this measure. What the ceiling implies for agreement between two atlases cannot be read off it directly. Two estimates of one truth share most of their recovery error (0.994), two atlases do not share a truth, and nothing here fixes where the cross-atlas case lies between those extremes. What can be said is that the observed agreement is unresolved in either direction: all four intervals in Table 1 contain zero, and three of them extend past +0.20.
~~~

### M98 (review PDF lines 358-371): replace the whole paragraph
Source: changes document, block .11058. Submitted paragraph begins: "One cell type makes the boundary concrete. Hepatocytes sit near the co…"

~~~text
One cell type makes the boundary concrete. In the primary pair, hepatocytes have the smallest or second-smallest residual in every matched set of types, and the within-atlas bootstrap places their rank within two positions. In the replication pairs the position does not hold: hepatocytes have the largest residual of 15 types in Sun 2023 and in CellHint, the second-smallest of 16 in PanSci, and the ninth-largest of 22 in pan-Census. A reader taking the primary ranking at face value would conclude that hepatocytes are among the most conserved types between human and mouse; two of the four replications place them at the opposite extreme. We do not read the disagreement as evidence about hepatocyte biology: annotation granularity and tissue composition differ across these atlases (S3 Table, S4 Table), and nothing here separates those differences from a real one.
~~~

### M100 (review PDF lines 372-390): replace the whole paragraph
Source: changes document, block .12194. Submitted paragraph begins: "The consequence for how these rankings should be read is concrete. Wit…"

~~~text
The consequence for how these rankings should be read is concrete. Within a single atlas, with protocol held fixed, the ordering is the expected one: across 100 donor splits the cross-species value exceeded the within-species value in every split (median difference +0.159, 95% CI +0.100 to +0.218; S1 Text). Between independently constructed atlases of one species the ordering is not stable. On six landmarks, Tabula Sapiens was compared with two sets of human cells drawn from the Census outside Tabula Sapiens. A set in which each type comes from a single dataset (three datasets, 11,640 cells) lies further from it (obs/null 0.607; S4 Fig) than mouse does on the same landmarks (0.317). A set pooled across 203 datasets (40,358 cells) lies closer (0.275). With tissue composition matched, Tabula Sapiens and CellHint sit further apart (0.458) than human and mouse on the same types (0.391). We report these as indications that atlas-level technical differences can be as large as the species difference, not as tested contrasts. With six landmarks no permutation p-value can fall below 1/720, so none of the three six-landmark values can clear Bonferroni correction over the inferential family (corrected p = 1, 0.49 and 0.24, in the order given), and their differences are not themselves tested. The within-atlas donor split is the valid test of this contrast (S1 Text). A Procrustes-residual ranking from a single atlas pair is therefore an atlas-specific observation, not a resolved biological ordering. Two readings remain open: a single true ordering may exist that this measure cannot resolve, or per-type divergence may itself be context-dependent, so that a cell type's divergence measured from one tissue mixture need not equal its divergence measured from another. The practical conclusion is the same either way: resolving which cell types have diverged most will require harmonized, within-protocol designs and a measure shown to recover a planted ordering, not deeper sequencing of the atlases we have.
~~~

## Results 5

M103 (heading) and M107 (Fig 5 title) are unchanged.

### M105 (review PDF lines 392-411): replace the whole paragraph
Source: changes document, blocks .110620, .111082 and .111319. Paragraph begins: "Having drawn that boundary, we can say what its measurable side rests …"
The paragraph is given whole in the fourth issue. It holds the two changes of the third issue and the shorter out-of-sample clause (cut list for Results, item 8d).

~~~text
Having drawn that boundary, we can say what its measurable side rests on: the conserved configuration is carried by the genes whose expression is most conserved across species. Restricting the configuration to the top conservation quartile preserves the signal. Because the conservation score is estimated on the same centroids that produce the geometry, the selection was tested out of sample: with the quartile selected on one half of the donors and the configuration evaluated on the other, the selected set retains a median 90% of the advantage that in-sample selection obtains (S1 Text). The substantive result is independent of that check: these conserved genes are enriched for canonical master and identity transcription factors, above backgrounds matched for both expression level and cell-type specificity (median conservation percentile 0.94, versus 0.54 for an expression-matched and 0.76 for a jointly matched background; Fig 5, S11 Table). The enrichment is a property of this curated set of lineage-defining regulators for these cell types, not of transcription factors as a class: a full human transcription-factor census[ref A] shows no enrichment against the same expression-matched background (median percentile 0.53 against 0.54), and canonical markers that are not transcription factors[ref B] sit at the same jointly matched background (0.75 against 0.76). Because the set was assembled against the same matched types that define the conservation score, we read this as a quantification of the identity interpretation rather than a discovery about regulation.
~~~

### M108 (review PDF lines 413-430): replace two fragments (Fig 5 legend)
Source: cut list for Results, item 8e. Paragraph begins: "C is the cross-species conservation of a gene: the Pearson correlation…"

Fragment 1: the last sentence, deleted
OLD (occurs once in this paragraph):
~~~text
 Restricting the configuration analysis to the top-C quartile preserves the conserved signal (main text), so the conserved arrangement is carried by these identity genes.
~~~

NEW: nothing. The old string is deleted.

Fragment 2: Fig 5 legend, panel D: the two reference lines
OLD (occurs once in this paragraph):
~~~text
these are resamples of one atlas, not independent replications.
~~~

NEW:
~~~text
these are resamples of one atlas, not independent replications. The dashed line marks the cell-sampling ceiling (0.94) and the dotted line the 95th percentile of a gene-shuffle null (0.015; S1 Text).
~~~

### M110 (review PDF lines 431-438): replace the whole paragraph
Source: changes document, block .37171. Submitted paragraph begins: "Taken together, the results draw a clean line through what current dat…"

~~~text
Taken together, the results draw a clean line through what this framework can and cannot support. The configuration of cell types is conserved across two mammalian orders, the primate–rodent divergence of roughly 90 million years, replicates at the level of within-type covariance in three primate pairs, and is carried by conserved identity genes. The ranking of cell types by Procrustes residual that the same framework produces is stable when cells are resampled within an atlas, less so across donors, and does not reproduce across atlases, and more cells do not resolve it. Conserved cell-type geometry is measurable; the finer question of which types have diverged most is not answered by the Procrustes residual, and a measure whose rankings agree across atlases is not thereby shown to rank types by divergence.
~~~

## Discussion

### M118 (review PDF lines 440-450): replace the whole paragraph
Source: changes document, blocks .38064, .39101. Submitted paragraph begins: "Treating cell types as landmarks and comparing species by superimposit…"
One submitted paragraph becomes two.

~~~text
Treating cell types as landmarks and comparing species by superimposition separates two things that a single similarity score conflates: whether the arrangement of cell types is conserved, and whether the shape of variation around each type is conserved. Both are, each within stated limits. The arrangement is conserved far beyond chance, and the result recurs across independent atlases, including two comparisons that share neither arm with the primary. Its magnitude has no absolute scale. It is read against a composition-matched floor and within one expression transform and landmark set, and matching tissue composition changes it little (0.505 against 0.489 on the same 29 types). Most of the margin over chance reflects coarse marker structure. A smaller residual persists when labels are permuted only within marker-similarity groups, under either of two clusterings, and conservation of the arrangement among the most similar cell types is not demonstrated.
~~~

~~~text
For the second layer, the alignment that best matches the centroids compresses the covariance orientation rather than absorbing it, and correctly matched types agree more than mismatched types do, before and after that alignment and after adjustment for library size, detection rate and donor. Three qualifications bound this result. Whether the two layers carry independent conserved information is left open, because the test after rotation is conditional on that rotation. In the human–mouse pair the agreement is absent at a single dimension after rotation, with or without adjustment. And the leading unscaled axis in that pair is led by a ribosomal-protein gene in 25 of 35 types, and in 13 to 23 after adjustment, so it is not an identity axis. The covariance result reproduces across three primate pairs from a single harmonized atlas and survives the same adjustments there, which indicates that it is not a coincidence of one dataset. Under gene-level standardization the leading axis moves off housekeeping structure, but a canonical identity marker leads it in only a minority of types (8 to 11 of 52 to 55 in the primate pairs), and in those pairs it keeps a modest association with gene length. We therefore describe the shared orientation as a reproducible property of these data and do not assign it a single biological driver.
~~~

### M120 (review PDF lines 451-465): replace the whole paragraph
Source: changes document, block .40494. Submitted paragraph begins: "The more consequential result is a boundary. The per-type divergence r…"

~~~text
The second result is a boundary, and it belongs to a measure. Which cell types have diverged most between species is among the most natural quantities to extract from a cross-species comparison, and such rankings are widely reported. The ranking this framework yields, by Procrustes residual, is stable when cells are resampled within an atlas, less stable when donors are (ρ = 0.73 between rankings from two halves of the human donors), and not demonstrably correlated across four atlas pairs: every confidence interval contains zero, and three of the four extend past +0.20. The limit is not a property of the atlases. On the same four pairs a ranking by gene-standardized correlation agrees at ρ = +0.63 to +0.93, with every interval excluding zero and one of the four significant after correction for multiple testing, and in a harmonized single-protocol atlas it agrees across species arms at 0.96 where the Procrustes residual reaches 0.37. Rankings from different measures agree only weakly with one another on identical data (ρ = 0.08 to 0.16), so a divergence ranking is not one quantity and has to be named by its measure. Nor is the limit one of sampling depth. In a simulation of the pipeline, under a 500-gene Gaussian model calibrated to one summary statistic of the data, recovery of a planted ranking peaks at ρ ≈ 0.45 and does not rise as more cells are sampled; that value is a property of the model and its calibration, not a constant of the data. The same behavior appears when orderings are planted in real cells: the residual recovers them poorly where a rank-correlation distance recovers them well, in part because the joint projection retains little of a displacement in a random direction. Agreement, however, is not validity. The gene-standardized ranking tracks how distinctive a type's expression profile is, keeps an interval that excludes zero on only two of the four pairs once distinctiveness is adjusted for, neither significant after correction, and inverts one kind of planted ordering. Whether it orders types by divergence is not settled here. In practical terms, a Procrustes-residual ranking from a single atlas pair should be read as atlas-specific rather than as a resolved biological ordering. This does not mean cross-species divergence is unmeasurable in principle; it means that measuring it will require harmonized, within-protocol designs, since matching tissue composition alone does not remove the difference between atlases, and a measure shown to recover a planted ordering. What is needed is a change of design and of measure, not deeper sequencing.
~~~

### M122 (review PDF lines 466-476): replace the whole paragraph
Source: changes document, block .42735. Submitted paragraph begins: "Three bounds delimit these conclusions. First, the covariance-layer re…"

~~~text
Three bounds delimit these conclusions. First, the covariance-layer replication is demonstrated across primates; whether it extends to greater divergence, such as the primate–rodent split at which the configuration is conserved, remains to be tested with same-protocol atlases at that distance. Second, the ranking result is a statement about the Procrustes residual, established on the species, tissues and atlases examined here; it does not show that per-type divergence is unmeasurable, and it does not validate any alternative measure as a measure of divergence. Third, the framework compares configurations of ontology-matched types and inherits the granularity of those annotations: a coarsely annotated type and a finely annotated one are not equivalent landmarks[16], which is one reason harmonized annotation is among the requirements for resolving per-type divergence. Each of these is a boundary on scope, and none is contradicted by the results within it.
~~~

M124 is unchanged.

### M126 (review PDF lines 485-490): replace the whole paragraph
Source: changes document, block .43803. Submitted paragraph begins: "The methodological contribution is the pair of findings taken together…"

~~~text
The methodological contribution is the pair of findings taken together: that conserved cell-type geometry is real, replicable, and identity-bearing, and that the per-type ranking the same method produces does not reproduce across atlases, for reasons that lie in the measure. Reporting both, rather than the positive alone, is what the measurement supports; it marks the line between what landmark superimposition can establish about cell-type evolution and what it cannot.
~~~

## Materials and methods

M134 to M138 are unchanged.

### M142 (review PDF lines 503-524): replace three fragments
Source: changes document, blocks .47854 and .48413. Paragraph begins: "Primary human data were from Tabula Sapiens[17] (v1.0; 483,152 cells, …"

Fragment 1: the first sentence
OLD (occurs once in this paragraph):
~~~text
Primary human data were from Tabula Sapiens[17] (v1.0; 483,152 cells, 24 donors, 10x Chromium and Smart-seq2) and primary mouse data from Tabula Muris Senis[18] (whole-organism, multiple ages, 10x Chromium and Smart-seq2), both accessed via CZ CELLxGENE Census[14] (version 2025-11-08), which is the reproducibility anchor for these datasets.
~~~

NEW:
~~~text
Primary human data were from Tabula Sapiens[17] (Census dataset 'Tabula Sapiens - All Cells', 1,136,218 cells, of which the 62,708 analyzed come from 24 donors; 10x Chromium, Smart-seq2 and Smart-seq3) and primary mouse data from Tabula Muris Senis[18] (two Census datasets, 356,213 cells, of which 59,745 were analyzed; whole-organism, multiple ages, 10x Chromium and Smart-seq2), both accessed via CZ CELLxGENE Census[14] (version 2025-11-08), which is the reproducibility anchor for these datasets.
~~~

Fragment 2: mouse lemur: centroids from raw counts
OLD (occurs once in this paragraph):
~~~text
centroids used the same 500-cell inclusion threshold and 2,000-cell cap as the primary
~~~

NEW:
~~~text
centroids were computed from the file's raw counts, with the same 500-cell inclusion threshold and 2,000-cell cap as the primary
~~~

Fragment 3: mouse lemur: retained components
OLD (occurs once in this paragraph):
~~~text
retained fifteen components
~~~

NEW:
~~~text
retained sixteen components
~~~

### After M142: insert a new paragraph (which arm each replication replaces)
Source: changes document, block .48689.

~~~text
Each replication replaces one or both arms of the primary comparison. Sun 2023[32] (mouse; eight tissues, 10x) and PanSci[33] (mouse; single-nucleus combinatorial indexing) replace the mouse arm and are compared with the primary Tabula Sapiens centroids on 15 and 16 matched types. CellHint[36] (human; nine tissue datasets read from the Census) replaces the human arm and is compared with the primary Tabula Muris Senis centroids on 15 types; this arm has its own quality filter (at least 200 genes and at most 20% mitochondrial counts per cell) and its own cap (5,000 cells per type per tissue). None of the nine CellHint datasets belongs to the Tabula Sapiens collection, and the two share no donor identifier (320 donors against 24). Three further CellHint tissue datasets (skeletal muscle, spleen, bone marrow) do include Tabula Sapiens donors and are not used. The liver atlas of Andrews et al.[34] (human; read from the Census) replaces the human arm on six types. Two comparisons replace both arms. The first sets the Mouse Cell Atlas[13] against a pooled human set: Census cells outside Tabula Sapiens that are primary data, adult and from normal tissue, with up to 5,000 drawn per type (17 matched types). The second, pan-Census, pools fifteen datasets from fifteen collections (six human, nine mouse; S17 Table) on 22 types: its cells are primary data from normal tissue, at most 2,000 per type and species, with no restriction on developmental stage or assay, so that 27.5% of the human and 19.6% of the mouse cells used are prenatal. None of the fifteen datasets belongs to the Tabula Sapiens or Tabula Muris Senis collection, and no donor identifier is shared with the primary cells. The replication sources are not all independent of one another: the pooled human set includes cells from the Andrews collection and from four of the six human pan-Census datasets (7,934 of its 114,260 cells). The mouse lemur and macaque extensions replace the mouse arm with another species and retain the primary human arm. For every dataset except the macaque atlas we verified on the files themselves that the matrix entering normalization holds integer counts; where a source file stores transformed values, counts were taken from its raw-count matrix (S1 Text). The macaque matrices are read as 10x count matrices and were not re-checked.
~~~

### M144 (review PDF lines 525-540): replace one fragment
Source: changes document, block .50408. Paragraph begins: "Cross-species correspondence was defined operationally by shared Cell …"

Fragment 1: no quality filter in the 35-type path
OLD (occurs once in this paragraph):
~~~text
reached at least 500 cells per species after quality filtering
~~~

NEW:
~~~text
reached at least 500 cells per species
~~~

M146 is unchanged.

### M150 (review PDF lines 558-577): replace one fragment
Source: changes document, the file-naming entry of the supporting section (block .79068) and block .137605. Paragraph begins: "Cell-type centroids were computed as the mean of log1p-transformed, li…"

Fragment 1: the two schemes are defined where they are first named, and the standardization summary is now S8 Table
OLD (occurs once in this paragraph):
~~~text
(0.606 under Scheme A and 0.487 under Scheme B, the two standardizations defined in Materials and Methods; S9 Table, S1 Text)
~~~

NEW:
~~~text
(0.606 under Scheme A, which z-scores each gene across the 70 centroids of the two species, and 0.487 under Scheme B, which standardizes each gene across the cells of each species; S8 Table, S1 Text)
~~~

M152 is unchanged.

### M154 (review PDF lines 595-618): replace three fragments
Source: changes document, blocks .77547, .50688 and .51200. Paragraph begins: "Significance was assessed by a permutation null that shuffles cell-typ…"

Fragment 1: one sentence added: exact p-values on six landmarks
OLD (occurs once in this paragraph):
~~~text
used 10,000 permutations (floor p < 10⁻⁴). The observed-to-null ratio
~~~

NEW:
~~~text
used 10,000 permutations (floor p < 10⁻⁴). For the tests on six landmarks, which have 720 possible relabelings, the p-value is exact: the share of all 720 relabelings whose distance is at or below the observed one, the identity included. The observed-to-null ratio
~~~

Fragment 2: two sentences added: the marker-similarity null
OLD (occurs once in this paragraph):
~~~text
(obs/null 0.668, p < 10⁻⁴). Robustness was confirmed
~~~

NEW:
~~~text
(obs/null 0.668, p < 10⁻⁴). A marker-similarity null shuffles labels only within groups obtained by hierarchical clustering of the species-averaged centroids, with Ward linkage on Euclidean distance as the primary partition and average linkage on correlation distance as a second, at every number of groups K from 1 to 20 (100,000 permutations each; S10 Table). For each partition we report the number of groups with two or more types and the number of distinct within-group relabelings it permits. Robustness was confirmed
~~~

Fragment 3: the sentence on the mechanistic tests
OLD (occurs once in this paragraph):
~~~text
Ten mechanistic hypotheses for the per-type residual were tested using DoRothEA[25], MSigDB[26], STRING v12[27], the UCSC phastCons 20-way alignment[28], and the ChEMBL[29] and DrugBank[30] target sets; the citations are to the resources rather than to the releases used, which were not recorded for four of them (see Data and code availability).
~~~

NEW:
~~~text
Nine mechanistic hypotheses for the per-type residual were tested using DoRothEA[25], MSigDB[26], STRING v12[27] and the UCSC phastCons 20-way alignment[28]; the citations are to the resources rather than to the releases used: no release was recorded for the DoRothEA regulon or for the MSigDB housekeeping gene set, and the niche-adaptation gene sets were taken from two named Enrichr[ref C] libraries (the MSigDB hallmark collection and Reactome pathways[ref D]) and not from a numbered release (see Data and code availability).
~~~

### M158 (review PDF lines 620-644): replace one fragment
Source: changes document, block .51582. Paragraph begins: "Layer 1 is centroid position (the primary Procrustes result). For Laye…"

Fragment 1: the sentence on library complexity becomes the description of the sensitivity analysis
OLD (occurs once in this paragraph):
~~~text
Per-cell detection rate and library complexity are not controlled for in this layer: a leading within-type eigenvector can carry a complexity axis, and a label shuffle does not remove one that varies by type.
~~~

NEW:
~~~text
Per-cell detection rate and library complexity are not controlled for in the primary Layer 2 statistic: a leading within-type eigenvector can carry a complexity axis, and a label shuffle does not remove one that varies by type. A sensitivity analysis, added after submission, repeated the Layer 2 analysis on adjusted coordinates in three versions. In version A, within each type and species, each of the 33 coordinates was regressed on the cell's detection rate (the fraction of the 16,959 genes with a non-zero count) and the log10 of its total count, and the residuals were kept. In version B, each cell's coordinates were centered on the mean of its donor-by-assay group, over groups of at least 50 cells of the type; cells in smaller groups were dropped (5,169 of 62,708 human and 9,246 of 59,745 mouse cells), and all 35 types were retained. Mouse donor labels were first mapped to the 32 animals or pools they denote. Version C applied B and then A. The joint PCA space, the centroid-optimal rotation, the nulls and the permutation counts were those of the primary analysis. The same three versions were applied to the basal-ganglia pairs, where 47, 46 and 47 types are retained under B and C.
~~~

### M160 (review PDF lines 645-658): replace one fragment
Source: corrections of 13 December. Paragraph begins: "The leading conserved axis per type (CPC1; the top eigenvector of the …"

Fragment 1: S8 Table and S9 Table are cited
OLD (occurs once in this paragraph):
~~~text
which per-gene standardization under Scheme B removes (1 of 35 ribosomal);
~~~

NEW:
~~~text
which per-gene standardization under Scheme B removes (1 of 35 ribosomal; S8 Table, S9 Table);
~~~

### M164 (review PDF lines 660-693): replace the whole paragraph
Source: changes document, blocks .52833, .53318 and .53679. Paragraph begins: "The Layer 2 decomposition was replicated on the harmonized 10x basal-g…"
The paragraph is given whole in the fourth issue. It holds the changes of the third issue and the three changes of the cut list for the captions and Methods, item M1. In the fifth issue three of its sentences change and one is added, after the check of the source of 9 December, and the range of cells per type is given in numbers.

~~~text
The Layer 2 decomposition was replicated on the harmonized 10x basal-ganglia atlas of the Human and Mammalian Brain Atlas consortium across three same-protocol cross-species pairs (Human–Macaque, Human–Marmoset, Macaque–Marmoset; 52 to 55 matched cell types, 108 to 145,491 cells per type). The matrix analyzed is the log2 file of version 20250630 of the atlas. It holds transformed values, log2(1 + v), where v is ln(1 + counts per million) rescaled to sum to one million in each nucleus; the file labeled raw in that version holds ln(1 + counts per million) and not counts. Integer counts were recovered from the analyzed matrix exactly: for all 1,896,133 nuclei, applying the forward transform to the recovered counts reproduces every stored value bit for bit. The recovered counts equal, in every value, the integer counts in the raw file of a later version of the atlas (20261031), for the same nuclei and genes. Counts were then normalized as in the primary analysis, and every basal-ganglia value in this paper is computed from them. The three pairs are drawn from this one atlas and are not mutually independent, but the atlas is independent of the human–mouse primary in consortium, protocol, and tissue. For each pair, centroids and per-type covariances were computed on the shared ortholog space, joint PCA was fit per pair at the 95% variance threshold, and the two-layer statistics S(k) were computed pre- and post-centroid-rotation at k ∈ {1, 3, 5} against a 10,000-permutation label-shuffle null, as in the primary analysis, under two weightings, unscaled and per-gene standardized. The macaque arm of this atlas pools two Macaca species at genus level; the analysis was repeated with the arm restricted to the six Macaca mulatta donors, and the restricted run's producers and outputs are deposited with the basal-ganglia record (S1 Text). The rank-1 driver of the leading axis counts as a canonical identity marker by membership in a fixed brain-marker list, applied without checking that the marker is specific to the type it drives; the fractions reported in Results are therefore a coarse index of proximity to identity structure rather than a validated per-type marker rate (S1 Text). Cross-species type correspondence in this atlas is inherited from the consortium's own consensus taxonomy, which was constructed by cross-species integration, so the safeguard that centroids are computed with no cross-species alignment holds for the centroids here but not for the matching between them; integration optimizes centroid correspondence rather than within-type covariance orientation, which is the quantity Layer 2 measures. Restricting each pair to the types whose labels an independent cell-ontology lookup corroborates, which discards more than half of them, leaves the covariance agreement above a permutation null built on the restricted subset at every subspace dimension in every pair (S1 Text).
~~~

### M166 (review PDF lines 694-710): replace one fragment
Source: changes document, block .54147. Paragraph begins: "To test directly whether the conserved axis is a shared transcript-len…"
The OLD string runs from "Across all three primate pairs" to the end of the paragraph. The two sentences before it, on the design, are unchanged.

Fragment 1: the results sentences, to the end of the paragraph
OLD (occurs once in this paragraph):
~~~text
Across all three primate pairs and the primary human–mouse pair, and all three length variants, the post-rotation compression is essentially unchanged: post-rotation S shifts by at most 0.06 (mostly ≤ 0.02) and continues to clear its null at p < 10⁻⁴ wherever the un-residualized statistic did, while the residual correlation between the axis loading and gene length collapses from about 0.24–0.33 to about 0.05–0.11, confirming the direction was removed. The conserved axis is therefore nearly orthogonal to the length axis. Both parameterizations reach the same verdict, so the conclusion does not depend on the length parameterization (L2_LENGTH_RESIDUALIZATION.md, deposited with the basal-ganglia analysis).
~~~

NEW:
~~~text
Across all three primate pairs and the primary human–mouse pair, and all three length variants, the post-rotation compression is essentially unchanged: under the centered-log parameterization post-rotation S shifts by at most 0.07 (by 0.02 or less in 25 of 36 comparisons) and continues to clear its null wherever the un-residualized statistic did. Under the raw-base-pair parameterization the largest shift is 0.10, and post-rotation S again clears its null wherever the un-residualized statistic did. The projection sets to zero the signed component of the axis loading along the length direction. On the recovered counts that component is already negligible in the primate pairs before the projection (correlation of loading with transcript length −0.03 to 0.00; at most 1.2% of the loading's squared norm along either length direction), so the conserved axis is nearly orthogonal to the length direction. The deposited table of this analysis (L2_LENGTH_RESIDUALIZATION.md, with the basal-ganglia analysis) also reports a pooled Spearman correlation between the absolute loading and gene length, over all types and genes. The projection does not act on that quantity: it is 0.15 to 0.25 before and 0.15 to 0.24 after in the primate pairs, and falls from 0.06 and 0.14 to 0.05 or less in the human–mouse pair. Longer genes therefore carry somewhat larger loadings of either sign, an association this analysis does not remove.
~~~

M168 is unchanged.

### M172 (review PDF lines 719-748): replace five fragments
Source: changes document, blocks .54977, .133827, .136001, .55359 and .136393. Paragraph begins: "Pipeline statistical properties were characterized by a plant-and-reco…"

Fragment 1: one sentence added: the five assumptions
OLD (occurs once in this paragraph):
~~~text
Pipeline statistical properties were characterized by a plant-and-recover simulation. Synthetic paired configurations
~~~

NEW:
~~~text
Pipeline statistical properties were characterized by a plant-and-recover simulation. The model makes five assumptions: expression is Gaussian in a 500-gene space generated from 50 latent factors; the two species differ by a rigid rotation; per-type divergence is Gaussian noise whose scale is log-normal across types; one true ranking exists; and a single signal parameter is calibrated to one summary statistic, the primary obs/null. Synthetic paired configurations
~~~

Fragment 2: one phrase brought into line with Results 4
OLD (occurs once in this paragraph):
~~~text
the in-silico analog of the high within-atlas precision seen in the real data
~~~

NEW:
~~~text
the in-silico analog of the within-atlas stability seen in the real data when cells are resampled
~~~

Fragment 3: the sentence on detection power is made exact
OLD (occurs once in this paragraph):
~~~text
Global detection power was 100% at the calibrated signal across n = 15, 25, 35
~~~

NEW:
~~~text
Global detection power was already 100% at signal 3.0, below the calibrated signal, at each of n = 15, 25 and 35 (100 replicates each)
~~~

Fragment 4: the parenthesis on spread becomes three sentences
OLD (occurs once in this paragraph):
~~~text
did not rise with cells sampled per type (50–2,000; the small decline across that range is within the spread across replicates at the calibrated signal); recovery is not monotone in the signal parameter
~~~

NEW:
~~~text
did not rise with cells sampled per type (50–2,000). Across the 100 replicates the median recovery at the calibrated signal is 0.44 to 0.46 for 50 to 2,000 cells per type, with interquartile ranges of 0.19 to 0.25. The largest decline with cell number is 0.025 at the calibrated signal and 0.032 and 0.045 at the two bracketing signals, in every case smaller than the replicate interquartile range, so the plateau is flat within replicate noise. All replicate values are retained in the deposit and drawn in Fig 4C. Recovery is not monotone in the signal parameter
~~~

Fragment 5: the last sentence is made exact
OLD (occurs once in this paragraph):
~~~text
per-condition summaries in S2 Table.
~~~

NEW:
~~~text
the simulation parameters and summary values are in S2 Table.
~~~

### After M172: insert a new subsection, before M174 (Statistical analysis)
Source: changes document, blocks .55924, .56156, .56780, .57739, .58491, .58829, .59505. The heading is set as the other Methods subsection headings are. Each paragraph after the first opens with a run-in title that ends at its first full stop.

~~~text
Analyses added after submission
~~~

~~~text
The analyses in this subsection were added after submission and are post hoc. For each, the design and the rule for reading its result were written and committed to the repository before the analysis was run (Statistical analysis).
~~~

~~~text
Composition and within-atlas floors. The 62,708 Tabula Sapiens cells were split into two halves in two ways, 20 times each: by donor (12 against 12), and at the cell level within type and tissue. The primary pipeline was run on each pair of halves. For the composition-matched cross-species value, cells of each type were restricted to the 15 tissues sampled in both atlases and reweighted so that the tissue mixture of each type is the same in the two species (the target mixture is the mean of the two); centroids, joint PCA, Procrustes distance and a 10,000-permutation null were then recomputed on the 29 types present.
~~~

~~~text
Alternative per-type measures. Five alignment-free distances between the two species' centroids of a type were computed in gene space: one minus the Pearson correlation across genes (raw correlation distance); one minus the Spearman correlation (rank-correlation distance); Euclidean distance; the Pearson distance after each gene is standardized across the stacked centroids of both species (gene-standardized correlation distance); and the Pearson distance after each species' mean centroid is subtracted (specificity distance). For each replication, the primary pair and the replication pair were both recomputed on the types and genes they share, the Procrustes residual by rerunning the primary pipeline on those types. Agreement is the Spearman correlation between the two per-type vectors, with a Fisher 95% interval (standard error 1.06/√(n − 3)) and, for the five alignment-free measures, a percentile bootstrap interval over types (2,000 resamples). Table 1 reports the Fisher interval; S15 Table adds the bootstrap interval. Each of these correlations enters the correction family with its two-sided p-value (S13 Table).
~~~

~~~text
Distinctiveness and the same-species baseline. A type's distinctiveness is the norm of its centroid after the species mean centroid is subtracted. Adjusted agreement is the Spearman correlation after both per-type vectors are rank-residualized on distinctiveness in each species and on the smaller of the two cell counts. For the same-species baseline, the gene-standardized distance between two atlases of one species that share no centroid with the primary pair (CellHint against the pooled human set; Sun 2023 against PanSci) was correlated with the cross-species distance of the primary pair over the 14 types common to all three, with genes standardized over those types; the value with genes standardized over all 35 types is reported beside it.
~~~

~~~text
Within-atlas stability by donor. Per-type rankings were computed from each half of the 20 donor partitions of Tabula Sapiens against the fixed mouse centroids, for the Procrustes residual and the two correlation distances, and compared between halves by Spearman correlation. Only human donors are resampled; the mouse arm is held fixed.
~~~

~~~text
Planted orderings in real cells. In each of 20 replicates the Tabula Sapiens donors were split into halves A and B, and a known per-type displacement, log-normal across types, was added to every cell of B under one of three designs: a random direction in gene space; the type's own identity axis (its centroid minus the grand centroid of A); or a change in the direction of that axis at fixed length. The overall magnitude was set so that obs/null between A and the altered B is 0.52. Recovery is the Spearman correlation between the planted magnitudes and each measure's per-type values, at 100 to all cells per type for the first two designs and at all cells for the third.
~~~

~~~text
Harmonized designs. In the basal-ganglia atlas, per-type values were computed for the three species pairs on their 50 common types, and concordance is the Spearman correlation between two pairs that share one species, summarized as the median over the three such pairings (S16 Table). For the Procrustes residual, raw correlation and gene-standardized correlation, the correlation of each pairing enters the correction family, unadjusted and adjusted. The comparison was repeated in a second harmonized atlas, the primate cortex series of Jorstad et al.[2], which also allows one pairing with no shared species (S1 Text); its correlations are tabulated in S16 Table and do not enter the correction family.
~~~

M174 (heading) and M176 are unchanged.

### M178 (review PDF lines 755-763): replace the whole paragraph
Source: changes document, block .59827. Submitted paragraph begins: "Sixty-four tests were performed in total. Fifty-five of them constitut…"
The last sentence, on false-discovery-rate correction, is the submitted one and stays.

~~~text
The inventory in S13 Table has 219 entries. Of these, 175 are tests that form the inferential family and carry Bonferroni-corrected p-values taken over that family. A test joins the family when it yields a single p-value for a single hypothesis and the paper prints that p-value in the text, a table or a figure panel, states in words whether the comparison clears its null, reads the test's confidence interval against zero, or names the test in a reading rule fixed before the analysis was run; a correlation whose interval is read against zero enters with its two-sided p-value. The 44 entries outside the family do not meet this rule: 22 report a pass rate over a sweep or over repeated sub-tests, whose p-values are uncorrected, and 22 are descriptive or diagnostic quantities, among them values that the paper uses for their magnitude and not for their difference from a null. No test left the family in revision: a test whose computation was corrected keeps its entry, and two tests that are no longer reported remain counted. Tests added after submission are labeled post hoc. Throughout, 'significant' without qualification means a corrected p below 0.05, and a raw p below 0.05 that does not meet this is called significant before correction only. Four rows are in the family although they do not yield a single p-value for a single hypothesis: one has no p-value, and three each stand for a set of sub-tests. They are named in the footnote of S13 Table, which also states how the family would change under wider readings of the rule. The full inventory, with each test's raw and corrected p-value and its family membership, is given in S13 Table. Two analyses in S1 Text instead apply false-discovery-rate correction within their own sets of sub-tests, and are identified as such there[31].
~~~

### M180 (review PDF lines 764-773): replace one fragment
Source: changes document, block .60129. Paragraph begins: "Dated internal analysis plans were written before the corresponding st…"

Fragment 1: one sentence added: the order of plan and result for the added analyses
OLD (occurs once in this paragraph):
~~~text
The dates the plans carry are the author's record, not a verifiable timestamp. Separately,
~~~

NEW:
~~~text
The dates the plans carry are the author's record, not a verifiable timestamp. For the analyses added after submission the repository does record the order: the plan of every test, with the rule for reading its result, was committed before that result, and later amendments are appended and dated, each stating what had been seen when it was written; nothing is edited in place. Separately,
~~~

M182, M184 (heading) and M186 are unchanged.

### M188 (review PDF lines 794-804): replace one fragment
Source: changes document, block .108064. Paragraph begins: "Genes in the top quartile of C were taken as the conserved set and tho…"

Fragment 1: the last clause becomes two sentences
OLD (occurs once in this paragraph):
~~~text
, and a derangement null that breaks the gene-to-geometry correspondence while preserving both marginal distributions confirms the association is not an artifact of the selection (S1 Text).
~~~

NEW:
~~~text
. Whether the selection itself produces the advantage was tested out of sample, by selecting the conserved set on one half of the donors and evaluating the configuration on the other (Results section 5; S1 Text). A pre-specified derangement null, which breaks the gene-to-geometry correspondence while preserving both marginal distributions, is reported in S1 Text; it shows that a cross-species correspondence exists and does not by itself answer the selection objection.
~~~

### M190 (review PDF lines 805-821): replace one fragment
Source: changes document, blocks .111959 and .112264. Paragraph begins: "The substantive claim is independent of that geometric re-run: the mos…"

Fragment 1: the sentence on the census and the markers
OLD (occurs once in this paragraph):
~~~text
It is, however, specific to this curated set: a full human transcription-factor census of 1,217 genes in the ortholog space shows no enrichment against the expression-matched background (median percentile 0.53), and canonical non-transcription-factor markers sit at the jointly matched null.
~~~

NEW:
~~~text
It is, however, specific to this curated set. Scored against the same two backgrounds, a full human transcription-factor census (Human TFs v1.01[ref A]; 1,217 of its genes lie in the ortholog space with a defined C) shows no enrichment (median percentile 0.53, against 0.54 for the expression-matched background), and canonical markers that are not transcription factors sit at the jointly matched background (0.75 against 0.76). The markers come from the human entries of the CellMarker database[ref B] whose marker source is experimental and which name a gene (2,218 entries; file Human_cell_markers.txt, downloaded 16 March 2026). Of the genes they name, 612 lie in the ortholog space with a defined C, and 539 remain once census genes are removed. In both comparisons the background sets are those drawn for the 73 regulators (73 genes per draw), so each sets a median against a common reference and not against a null matched to that set.
~~~

### M192 (review PDF lines 822-834): replace one fragment
Source: changes document, block .60509. Paragraph begins: "Two checks establish that C itself is a stable quantity rather than an…"

Fragment 1: two percentages
OLD (occurs once in this paragraph):
~~~text
93.0% are 10x and 7.0% are Smart-seq2 or Smart-seq3
~~~

NEW:
~~~text
92.9% are 10x and 7.1% are Smart-seq2 or Smart-seq3
~~~

### M196 (review PDF lines 836-865): replace nine fragments (Data and code availability)
Source: changes document, list .60677 (items .60678, .60816, .60885, .137186, .60994, .61148, .109035, .113103). Paragraph begins: "All analysis code, the archived Ensembl/BioMart ortholog tables, and t…"
The DOIs of the code and of the outputs in this paragraph are those of all versions of each record and stay as submitted. The DOI of the basal-ganglia deposit becomes the one reserved for its version 2 (fragment 9).

Fragment 1: the count of classes
OLD (occurs once in this paragraph):
~~~text
Intermediate files fall into four classes.
~~~

NEW:
~~~text
Intermediate files fall into three classes.
~~~

Fragment 2: Enrichr joins the second class
OLD (occurs once in this paragraph):
~~~text
the UCSC refGene tables and the DoRothEA regulon.
~~~

NEW:
~~~text
the UCSC refGene tables, the DoRothEA regulon and the Enrichr gene-set libraries.
~~~

Fragment 3: the sentence on the ChEMBL and DrugBank tables goes
OLD (occurs once in this paragraph):
~~~text
 A third class is not reconstructible from the deposit at all: the ChEMBL and DrugBank derived tables, for which no release, version or download date was recorded, supporting one exploratory and non-significant test reported in S1 Text.
~~~

NEW: nothing. The old string is deleted.

Fragment 4: renumbered class
OLD (occurs once in this paragraph):
~~~text
A fourth class consists of deposited artifacts
~~~

NEW:
~~~text
A third class consists of deposited artifacts
~~~

Fragment 5: one sentence added
OLD (occurs once in this paragraph):
~~~text
are run outside the automated reproduction script and must be invoked directly.
~~~

NEW:
~~~text
are run outside the automated reproduction script and must be invoked directly. Their result files are in the outputs deposit, with the four per-donor aggregate files that the out-of-sample check and the build of Fig 5 read; the other aggregates are written by the deposited code.
~~~

Fragment 6: Andrews read through the Census
OLD (occurs once in this paragraph):
~~~text
Andrews et al.[34] (GEO GSE240429)
~~~

NEW:
~~~text
Andrews et al.[34] (GEO GSE240429; read through the Census)
~~~

Fragment 7: the basal-ganglia source is named by dataset and version, and one sentence is added: where the cortex series came from
OLD (occurs once in this paragraph):
~~~text
(https://brain-map.org/consortia/hmba).
~~~

NEW:
~~~text
(https://brain-map.org/consortia/hmba): the log2 matrix of dataset HMBA-10xMultiome-BG-Aligned, version 20250630; from version 20261031 the dataset is named HMBA-10xMultiome-BG-Cross-Species. The primate cortex series[2] was obtained from the authors' release at the Neuroscience Multi-omic Archive (https://data.nemoarchive.org/publication_release/Great_Ape_MTG_Analysis/).
~~~

Fragment 8: the last sentence is replaced and three sentences are added
OLD (occurs once in this paragraph):
~~~text
The 15-dataset pan-Census UUID manifest is archived with the code.
~~~

NEW:
~~~text
The fifteen pan-Census datasets, six human and nine mouse, are listed in S17 Table with their identifiers and file checksums. The human transcription-factor census is Human TFs v1.01[ref A] (http://humantfs.ccbr.utoronto.ca/download/v_1.01/; file DatabaseExtract_v_1.01.csv), and the code deposit records its checksum. The marker list is a subset of the first release of CellMarker[ref B] (http://xteam.xbio.top/CellMarker/, file Human_cell_markers.txt, downloaded 2026-03-16) and is deposited with the code. The plans, scripts and result files for the analyses added after submission are in the code deposit, and the corrected values in this revision are reproduced by them.
~~~

Fragment 9: the DOI of the basal-ganglia deposit is that of its version 2
OLD (occurs once in this paragraph):
~~~text
(https://doi.org/10.5281/zenodo.22073208)
~~~

NEW:
~~~text
(https://doi.org/10.5281/zenodo.25124411)
~~~

### M198 and M200 (Use of generative AI): unchanged
The heading and the statement stay word for word as submitted. Nothing is added to them or about them anywhere.

M204 to M208 (Acknowledgments) are unchanged.

## References

- Remove reference 29 (ChEMBL) and reference 30 (DrugBank). They are cited only in the sentence at M154 that changes.
- Add the four references below, in the order A, B, C, D. `[ref A]` is first cited in Results 5 (M105) and `[ref B]` in the same sentence, after it. `[ref C]` is first cited in Materials and methods (M154) and `[ref D]` in the same sentence, after it.
- Then number the whole list in order of first citation in the revised main text, as the submitted list is (PLOS ONE style). Legends and Table 1 count where they stand in the text. Apply the same old-to-new map to every bracketed citation in the manuscript file, the supporting captions included, and report the map.

~~~text
Lambert SA, Jolma A, Campitelli LF, Das PK, Yin Y, Albu M, et al. The Human Transcription Factors. Cell. 2018;172: 650–665. doi:10.1016/j.cell.2018.01.029
~~~

~~~text
Zhang X, Lan Y, Xu J, Quan F, Zhao E, Deng C, et al. CellMarker: a manually curated resource of cell markers in human and mouse. Nucleic Acids Res. 2019;47: D721–D728. doi:10.1093/nar/gky900
~~~

~~~text
Kuleshov MV, Jones MR, Rouillard AD, Fernandez NF, Duan Q, Wang Z, et al. Enrichr: a comprehensive gene set enrichment analysis web server 2016 update. Nucleic Acids Res. 2016;44: W90–W97. doi:10.1093/nar/gkw377
~~~

~~~text
Milacic M, Beavers D, Conley P, Gong C, Gillespie M, Griss J, et al. The Reactome Pathway Knowledgebase 2024. Nucleic Acids Res. 2024;52: D672–D678. doi:10.1093/nar/gkad1025
~~~

## Supporting information captions (M294 to M352)

Every caption that changes is in `SUPPORTING_TEXT_PROPOSED.md`, with the new captions for S15 to S18 Table.

## Changed since the fourth issue

Three groups of changes. (1) Two results of 9 and 10 December are written into the text: the check of the source of the basal-ganglia atlas (M68, M164, M196), and the exact p-values of the six-type pairs of the tissue-pair control, which change the supporting file only. (2) In Data and code availability one sentence is made exact and the DOI of the basal-ganglia deposit is that of its version 2 (M196). (3) Corrections of 13 December, from a reading of the review copy of 12 December against its figures and tables: legends say what their panels show, S1 Table and S9 Table are cited in the text, two pointers are replaced by what they pointed to, two sentences are divided, and the spelling is American throughout. Two entries are new (M72, M160); the statements that named those two lines as unchanged are withdrawn. Nothing else changes in this file.

1. M52: Fig 1 legend: the observed distance of panel D is given as the panel prints it (21.35); one American spelling in panel C (fragment 2, new).
2. M66: Fig 2 legend, panel A: American spelling in one sentence (fragment 2, new).
3. After M66: Results 2, the paragraph on technical factors: one American spelling.
4. M68: Results 2: the counts are described as recovered from the analyzed matrix and equal to the raw counts of a later version of the atlas (check of the source, 9 December).
5. M72: Results 2, the paragraph on the same protocol: the first sentence, which joined three clauses with commas, becomes two sentences (new entry).
6. M91: Results 4: S1 Table is cited where the tests of single factors are summarized.
7. M96: Results 4, the paragraph on planted rankings: one American spelling.
8. M98: Results 4, the hepatocyte paragraph: the positions in the four replication pairs are given in words (largest, second-smallest, ninth-largest), so that no rank number is read without its direction.
9. M108: Fig 5 legend, panel D: one sentence names the two reference lines of the panel (fragment 2, new).
10. M120: Discussion, second paragraph: one long sentence is divided; one American spelling.
11. M142: Methods, data sources: American spelling in two places.
12. M150: Methods, centroids: the two standardization schemes are defined where they are first named, in place of a pointer to Materials and methods from inside it.
13. M158: Methods, Layer 2: one American spelling.
14. M160: Methods, the leading conserved axis: S8 Table (the count of ribosomal-dominated types) and S9 Table (the driver genes under Scheme B) are cited (new entry).
15. M164: Methods, primate replication: the analyzed matrix is named by its version; what the raw file of that version holds; the recovered counts equal the raw counts of version 20261031 (check of the source, 9 December); the range of cells per type is given as in Results 2.
16. M178: Methods, the family of tests: the sentence on the four rows says what sets them apart; one American spelling.
17. M196: Data and code availability: the sentence on the aggregate files is made exact (fragment 5); the basal-ganglia source is named by dataset and version (fragment 7); the DOI of the basal-ganglia deposit is the one reserved for its version 2 (fragment 9, new).

## Added while assembling this file

These points are not in the changes document as separate entries, or were made exact while this file was built. Each is small. They are listed so that nothing enters the text unseen.

1. M150: the citation of S9 Table becomes S8 Table. The changes document says the citation is split; this file names the table.
2. M154: the sentence on the mechanistic tests is written out whole. The changes document gave its parts; joined as given, the sentence was not grammatical.
3. M166: the sentence that begins "The deposited table of this analysis" names the file. The proposed text said "The table" after the sentence naming it had gone.
4. M172: "high within-atlas precision" becomes "within-atlas stability ... when cells are resampled", to match Results 4.
5. M196: with the ChEMBL and DrugBank sentence gone, "four classes" becomes "three" and "A fourth class" becomes "A third class".
6. Cross-references to a Results section read "Results section N", as the submitted text does at M196 (M49 and M188).
7. "Sun 2023" is written with a space throughout the main text and Table 1, as in the submitted main text.
8. Title page lines M10 to M14 follow the journal's sample.
9. M91 (Results 4, paragraph 1): the intraclass correlation gains the pointer "; S1 Text", because the method is described there only.

## To confirm when the review copy is built

Each point is checked against the submitted text or a result file. A point that does not hold is reported, not fixed silently.

1. The wording: the string "not reproducible" stands nowhere in the revised manuscript, in S1 Text or in S2 Text. The six places named under "Changed since the second issue" read as given there.
2. The references: the list has 38 entries, numbered in order of first citation. `[ref C]` is 35 and `[ref D]` is 36; Benjamini and Hochberg is 37 and Qu et al. is 38; no other number differs from the second build. Every number from 1 to 38 is cited at least once and no bracket holds a number above 38.
3. Nothing else: apart from the six places, the sentence at M154, the brackets that take a new number and the reference list, the revised manuscript is that of the second build, character for character.
4. Abstract: still 300 words; title and short title unchanged.
