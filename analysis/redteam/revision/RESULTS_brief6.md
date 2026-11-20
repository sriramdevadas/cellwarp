# RESULTS_brief6.md: RV14 to RV16

Paper PONE-D-26-42571, revision. Branch `plosone-revision`.
The reading rules are in `PLAN.md` (the block dated 2026-11-20, "Brief 6"), committed alone as `93820d5` before any
script here existed. Amendment 1 to RV16 was committed alone as `8543951`, after both sets of RV16 numbers were
seen; nothing was rerun after it. Each section below quotes its rule from `PLAN.md`, gives the gate result and the
numbers, and ends with one verdict line that names the branch of each rule.
Every number is in the JSON named in the section; nothing here is manuscript text.

Before the first change: `195 passed in 2.28s` (pytest) and `232/232 passed | 0 failed | 0 errors`
(`reproduce/validate.py`). The same two checks after the last change are at the end of this file.

The definitions common to RV14 and RV15, quoted once from `PLAN.md`:

> The deposited Layer 2 computation works on each cell's coordinates in the joint PCA space. Three
> adjusted versions of those coordinates are made within each type and species, and every Layer 2
> statistic is recomputed from each.
> - A, covariates: the residuals of a linear regression (with intercept) of the coordinates on two
>   per-cell covariates, the detection rate (share of the analysed genes with a non-zero value) and
>   the log10 of the cell's total count.
> - B, donors: the coordinates centred on the mean of the cell's donor group; groups with fewer
>   than 50 cells of the type are dropped; a type is kept only if both species have at least two
>   such groups.
> - C, both: B, then A.
> For each version the unadjusted statistic is also recomputed on the same types and cells, so that
> the effect of the adjustment is separated from the effect of dropping types or cells.
> Statistics: mean S at k = 1, 3, 5 before and after the centroid-optimal rotation, each with its
> permutation null and p; per-type S; the rank-1 CPC1 driver of each type.

---

## RV14: primary pair

Script `rv14_layer2_primary_sensitivity.py`, output `rv14_layer2_primary_sensitivity.json`. Census 2025-11-08, read
with cellxgene-census 1.17.0 (obs only). Run time: the Census read 22 s (0.7 GiB); the analysis 60 s under
`/usr/bin/time -l`, peak resident memory 3.76 GiB.

### Rule (quoted from PLAN.md)

> Data. The Gate 1 cells, through the RV4 script. Total count: Census raw_sum by soma_joinid.
> Donor group: donor by assay; mouse donor labels are first mapped to the 32 animals or pools of
> LOOKUPS_brief3.md L1.
> Gate. The unadjusted statistics on all 35 types equal RV4's. If not, stop.
>
> Reading rules (fixed).
> - The orientation claim (abstract: matched types agree more closely than mismatched types,
>   before and after the centroid-optimal rotation). It stays as written if, under each of A, B and
>   C, mean S at k = 5 exceeds its null at p < 0.05 both before and after rotation. If it fails
>   under a version, the abstract and Discussion name the adjustment that removes it and limit the
>   claim to the unadjusted data.
> - The ribosomal caveat. The text gives, for each version, how many of the 35 types have a
>   ribosomal-protein rank-1 driver (25 unadjusted). If the number under A or C is below 18, the
>   text says the ribosomal dominance is tied to library complexity; otherwise that the adjustment
>   does not remove it.
> - k = 1. Reported as found, with its p, for each version. The existing caveat stays unless k = 1
>   exceeds its null at p < 0.05 before and after rotation under all three versions.
> - The Spearman correlation across types between unadjusted and adjusted per-type S is reported
>   for each version, without a rule.

### How it was computed

- **Cells, through the RV4 script.** `rv4_layer2_primary_gate.py` is imported; its `load_t3b()` and
  `project_gate1_cells()` give each cell's coordinates in the deposited 33-D joint PCA space, as in RV4.
- **Statistics by the deposited functions**, imported and not copied (`scripts/t3b_ellipsoid_alignment.py`):
  `compute_covariance_eigen`, `compute_alignment_scores`, `perm_test_label_shuffle` (10,000 permutations,
  `RandomState(42)`, one stream for pre and post), `perm_test_random_rotation` (10,000, `RandomState(43)`),
  `common_principal_components`. For each version the adjusted coordinates are handed to them in place of the
  unadjusted ones. The joint PCA space and the centroid-optimal rotation are the deposited ones throughout.
- **Detection rate:** the stored non-zero values of the cell's row over the 16,959 analysed genes, divided by
  16,959 (the matrix holds no stored zero). **Total count:** Census `raw_sum`, read by `soma_joinid` for all
  122,453 cells; the covariate is its log10. For every cell the Census `assay`, `donor_id`, `cell_type` and
  `dataset_id` equal those of the Gate 1 file.
- **Donor group:** donor by assay. Mouse `donor_id` values are mapped to animals or pools by the function that
  produced L1 (mirrored from `COMMANDS_brief3.log`, command 50): 43 labels become 32 animals or pools (four are
  pools), in 43 animal-by-assay groups. Human: 24 donors in 46 donor-by-assay groups.
- **A:** per type and species, least-squares residuals of the 33 coordinates on an intercept and the two
  covariates. **B:** coordinates minus the mean of the cell's group, over groups of at least 50 cells of the
  type. **C:** the B coordinates regressed on an intercept and the two covariates of the same cells, residuals
  taken ("B, then A", in that order).
- **The null the rules read** is the label shuffle, the script's permutation null for the mean S before and
  after rotation, as in RV4's gate. The script's second null for the post-rotation values (random rotation) is
  given under the facts; it leads to the same decision at 0.05 in all nine cells.

### Gate: passed

The unadjusted statistics on all 35 types, recomputed here, against the values RV4 stored
(`rv4_layer2_primary_gate.json`):

| Compared | Values | Result |
|---|---:|---|
| Mean S at k = 1, 3, 5, before and after rotation (0.129077, 0.025611, 0.385024, 0.167141, 0.482587, 0.229548) | 6 | identical; largest difference 0.0 |
| p and the count of null values at or above the observed one: label shuffle before and after, random rotation after | 9 | identical |
| Null means of the same nine tests | 9 | identical; largest difference 0.0 |
| Per-type S (35 types × 3 k × before and after) | 210 | identical; largest difference 0.0 |
| Rank-1 CPC1 driver; the five leading genes in order | 35; 35 | the same in 35 of 35; rank-1 loading difference 0.0 |
| Types with a ribosomal-protein rank-1 driver | | 25 of 35, as RV4 |

Every value is bit-for-bit the one RV4 stored.

### Cells, covariates and groups

Covariate ranges per species and assay (min / median / max):

| Species | Assay | Cells | Types | Groups | Detection rate | Genes detected of 16,959 | `raw_sum` | log10 `raw_sum` |
|---|---|---:|---:|---:|---|---|---|---|
| human | all assays | 62,708 | 35 | 46 | 0.0118 / 0.1524 / 0.6510 | 200 / 2,584 / 11,041 | 2,509 / 11,112 / 72,259,560 | 3.40 / 4.05 / 7.86 |
| human | 10x 3' v3 | 55,262 | 35 | 22 | 0.0118 / 0.1589 / 0.6510 | 200 / 2,695 / 11,041 | 2,509 / 10,437 / 416,110 | 3.40 / 4.02 / 5.62 |
| human | Smart-seq2 | 3,851 | 31 | 17 | 0.0142 / 0.0810 / 0.4170 | 241 / 1,373 / 7,072 | 5,263 / 1,378,261 / 72,259,560 | 3.72 / 6.14 / 7.86 |
| human | 10x 5' v2 | 3,018 | 20 | 5 | 0.0155 / 0.1191 / 0.4651 | 263 / 2,020 / 7,888 | 2,528 / 6,178 / 138,265 | 3.40 / 3.79 / 5.14 |
| human | Smart-seq3 | 577 | 3 | 2 | 0.0226 / 0.2590 / 0.4968 | 383 / 4,393 / 8,426 | 8,555 / 348,675 / 2,258,165 | 3.93 / 5.54 / 6.35 |
| mouse | all assays | 59,745 | 35 | 43 | 0.0099 / 0.0944 / 0.4886 | 168 / 1,601 / 8,287 | 847 / 8,149 / 43,472,572 | 2.93 / 3.91 / 7.64 |
| mouse | 10x 3' v2 | 40,019 | 35 | 23 | 0.0099 / 0.0803 / 0.4430 | 168 / 1,362 / 7,512 | 847 / 5,186 / 132,961 | 2.93 / 3.71 / 5.12 |
| mouse | Smart-seq2 | 19,726 | 34 | 20 | 0.0229 / 0.1471 / 0.4886 | 388 / 2,495 / 8,287 | 2,875 / 664,818 / 43,472,572 | 3.46 / 5.82 / 7.64 |

The two covariates have Spearman 0.69 (human) and 0.73 (mouse) over all cells of a species. In every type and
species the regression design has full rank (3).

Kept under B and C (the same types and cells under both):

| | Human | Mouse |
|---|---:|---:|
| Types kept, of 35 | **35** | **35** |
| Cells kept, of all | **57,539** of 62,708 | **50,499** of 59,745 |
| Cells dropped (in groups of fewer than 50 cells of the type) | 5,169 | 9,246 |
| Groups of at least 50 cells per type, min / median / max | 2 / 6 / 13 | 2 / 11 / 20 |
| Cells kept per type, min / median / max | 220 / 1,805 / 2,000 | 136 / 1,609 / 2,000 |
| Types with exactly two such groups | epithelial cell; luminal epithelial cell of mammary gland; pancreatic acinar cell; pancreatic ductal cell | myeloid dendritic cell |
| Distinct groups, and donors or animals, among the kept cells | 33; 21 | 42; 31 |

No type is dropped. The fewest cells are kept for myeloid dendritic cell (220 of 571 human, 136 of 618 mouse).
Cells and groups kept for every type are in the JSON (`per_type`).

### Values

Mean S with its label-shuffle null mean and p (10,000 permutations; "floor" is 1/10,001 = 9.999e-05). For each
version the first block is the adjusted statistic and the second the unadjusted statistic on the same types and
cells. For A that is all cells, i.e. the gate run.

| Version | Coordinates | Types | Cells, human / mouse | k | S before | Null mean | p | S after | Null mean | p |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| A | adjusted | 35 | 62,708 / 59,745 | 1 | 0.2355 | 0.1924 | 3.0e-04 | 0.0198 | 0.0300 | 0.9923 |
| A | adjusted | 35 | 62,708 / 59,745 | 3 | 0.3589 | 0.2423 | 1.0e-04 (floor) | 0.1280 | 0.0907 | 1.0e-04 (floor) |
| A | adjusted | 35 | 62,708 / 59,745 | 5 | **0.4538** | 0.3350 | **1.0e-04 (floor)** | **0.2189** | 0.1670 | **1.0e-04 (floor)** |
| A | unadjusted, same types and cells | 35 | 62,708 / 59,745 | 1 | 0.1291 | 0.1192 | 0.2212 | 0.0256 | 0.0296 | 0.7651 |
| A | unadjusted, same types and cells | 35 | 62,708 / 59,745 | 3 | 0.3850 | 0.3012 | 1.0e-04 (floor) | 0.1671 | 0.1418 | 1.0e-04 (floor) |
| A | unadjusted, same types and cells | 35 | 62,708 / 59,745 | 5 | 0.4826 | 0.3749 | 1.0e-04 (floor) | 0.2295 | 0.1801 | 1.0e-04 (floor) |
| B | adjusted | 35 | 57,539 / 50,499 | 1 | 0.1061 | 0.1132 | 0.7147 | 0.0457 | 0.0585 | 0.9570 |
| B | adjusted | 35 | 57,539 / 50,499 | 3 | 0.3648 | 0.2698 | 1.0e-04 (floor) | 0.1775 | 0.1452 | 1.0e-04 (floor) |
| B | adjusted | 35 | 57,539 / 50,499 | 5 | **0.4750** | 0.3635 | **1.0e-04 (floor)** | **0.2354** | 0.1845 | **1.0e-04 (floor)** |
| B | unadjusted, same types and cells | 35 | 57,539 / 50,499 | 1 | 0.1257 | 0.1199 | 0.3407 | 0.0361 | 0.0410 | 0.7361 |
| B | unadjusted, same types and cells | 35 | 57,539 / 50,499 | 3 | 0.3553 | 0.2790 | 1.0e-04 (floor) | 0.1623 | 0.1386 | 1.0e-04 (floor) |
| B | unadjusted, same types and cells | 35 | 57,539 / 50,499 | 5 | 0.4767 | 0.3695 | 1.0e-04 (floor) | 0.2334 | 0.1831 | 1.0e-04 (floor) |
| C | adjusted | 35 | 57,539 / 50,499 | 1 | 0.1137 | 0.0896 | 0.0086 | 0.0240 | 0.0317 | 0.9598 |
| C | adjusted | 35 | 57,539 / 50,499 | 3 | 0.3168 | 0.2015 | 1.0e-04 (floor) | 0.1430 | 0.1056 | 1.0e-04 (floor) |
| C | adjusted | 35 | 57,539 / 50,499 | 5 | **0.4419** | 0.3256 | **1.0e-04 (floor)** | **0.2275** | 0.1750 | **1.0e-04 (floor)** |
| C | unadjusted, same types and cells | 35 | 57,539 / 50,499 | 1 | 0.1257 | 0.1199 | 0.3407 | 0.0361 | 0.0410 | 0.7361 |
| C | unadjusted, same types and cells | 35 | 57,539 / 50,499 | 3 | 0.3553 | 0.2790 | 1.0e-04 (floor) | 0.1623 | 0.1386 | 1.0e-04 (floor) |
| C | unadjusted, same types and cells | 35 | 57,539 / 50,499 | 5 | 0.4767 | 0.3695 | 1.0e-04 (floor) | 0.2334 | 0.1831 | 1.0e-04 (floor) |

Per-type S and the rank-1 driver of every type under every version are in the JSON (`versions`).

### The rules applied

**Orientation claim (k = 5).** Under each of A, B and C the mean S exceeds its null at the permutation floor
both before and after rotation (no permuted value reaches the observed one in any of the six tests).

| Version | S before | Null mean | p | S after | Null mean | p | Exceeds before and after |
|---|---:|---:|---:|---:|---:|---:|---|
| Unadjusted, all cells (RV4) | 0.4826 | 0.3749 | 1.0e-04 (floor) | 0.2295 | 0.1801 | 1.0e-04 (floor) | |
| A | 0.4538 | 0.3350 | 1.0e-04 (floor) | 0.2189 | 0.1670 | 1.0e-04 (floor) | yes |
| B | 0.4750 | 0.3635 | 1.0e-04 (floor) | 0.2354 | 0.1845 | 1.0e-04 (floor) | yes |
| C | 0.4419 | 0.3256 | 1.0e-04 (floor) | 0.2275 | 0.1750 | 1.0e-04 (floor) | yes |

**Ribosomal caveat.** Types with a ribosomal-protein rank-1 CPC1 driver (symbol matches `^(RPL|RPS|Rpl|Rps)\d`,
RV4's classifier):

| | Types | Ribosomal rank-1 driver | Of the 25 unadjusted, still ribosomal | Of the other 10, now ribosomal | Same rank-1 gene as unadjusted |
|---|---:|---:|---:|---:|---:|
| Unadjusted, all cells (RV4) | 35 | **25** | | | |
| A | 35 | **23** | 19 | 4 | 7 |
| B | 35 | **13** | 11 | 2 | 5 |
| C | 35 | **20** | 16 | 4 | 4 |
| Unadjusted, on the cells kept under B and C | 35 | 20 | 19 | 1 | 22 |

The rule reads A (23) and C (20). Neither is below 18.

**k = 1.**

| Version | S before | Null mean | p before | S after | Null mean | p after | Exceeds before and after |
|---|---:|---:|---:|---:|---:|---:|---|
| Unadjusted, all cells (RV4) | 0.1291 | 0.1192 | 0.2212 | 0.0256 | 0.0296 | 0.7651 | no |
| A | 0.2355 | 0.1924 | 3.0e-04 | 0.0198 | 0.0300 | 0.9923 | no (before only) |
| B | 0.1061 | 0.1132 | 0.7147 | 0.0457 | 0.0585 | 0.9570 | no |
| C | 0.1137 | 0.0896 | 0.0086 | 0.0240 | 0.0317 | 0.9598 | no (before only) |

After rotation k = 1 lies below its null mean under all three versions. The condition for dropping the caveat
is not met.

**Spearman correlation across the 35 types between unadjusted and adjusted per-type S** (unadjusted on the same
types and cells; no rule):

| Version | k = 1 before | k = 1 after | k = 3 before | k = 3 after | k = 5 before | k = 5 after |
|---|---:|---:|---:|---:|---:|---:|
| A | 0.250 | 0.247 | 0.681 | 0.659 | 0.917 | 0.843 |
| B | 0.345 | 0.339 | 0.852 | 0.696 | 0.930 | 0.848 |
| C | 0.027 | 0.461 | 0.693 | 0.434 | 0.892 | 0.838 |

### Facts for the adviser (no rule reads them)

1. **The count under B is 13, below the rule's 18; the rule reads A and C only.** On the cells kept under B and C
   the unadjusted count is already 20, so the count falls by five with the dropped cells and by seven more with
   the centring. C, on the same cells, is at 20 again.
2. **The rank-1 gene itself is not stable.** It is the same gene as in the unadjusted run in 7 (A), 5 (B) and 4 (C)
   of 35 types, and in 22 of 35 when only the cells are dropped. RPL35A, the rank-1 driver of 14 types
   unadjusted, is rank-1 in one type under A and in none under B or C; RPL10 leads under A (12 types) and C (8).
   MT-ND3 is rank-1 in 4, 5 and 4 types under A, B and C (in none in the unadjusted run on all cells, and in 3
   on the cells kept under B and C).
3. **A wider count of the same thing.** Types in which at least three of the five largest CPC1 loadings are
   ribosomal-protein genes: 27 unadjusted, 27 under A, 18 under B, 25 under C, 24 unadjusted on the cells kept
   under B and C.
4. **k = 1 before rotation** exceeds its null under A (p = 3.0e-04) and under C (p = 0.0086), where it does not
   in the unadjusted run (p = 0.22) or under B (p = 0.71).
5. **The random-rotation null** of the post-rotation S gives the same decision at 0.05 as the label shuffle in
   all nine cells: k = 5, p = 4.0e-04 (A), 1.0e-04 (B, C); k = 3, p = 0.0198, 5.0e-04, 0.0025; k = 1, p = 0.72,
   0.14, 0.66.
6. **Share of the within-type variance in the 33-D space that each adjustment removes**, median over types
   (min to max): A, human 25% (13 to 59), mouse 53% (22 to 72); B, human 21% (4 to 77), mouse 39% (4 to 78); C,
   human 37% (23 to 80), mouse 58% (33 to 82).
7. **`raw_sum` is not on one scale across assays** (L3a noted that it mixes UMI and read-count assays): its
   median is 10,437 for human 10x 3' v3 and 1,378,261 for human Smart-seq2; 5,186 for mouse 10x 3' v2 and 664,818
   for mouse Smart-seq2. Under A the regression is fitted within a type across its assays; under C the group
   means, which are per donor and assay, are removed first.
8. **Two variants, run as checks.** (a) C with the covariates centred on the donor group as well, i.e. the joint
   regression on donor group and covariates: k = 5, S 0.4298 before and 0.2173 after, both at the floor; 20
   ribosomal rank-1 drivers; k = 1, p = 0.020 before and 0.84 after. (b) Detection rate taken from Census `nnz`
   over the measured genes instead of the stored non-zeros over 16,959: A, k = 5, 0.4556 and 0.2169, both at the
   floor, 24 ribosomal; C, 0.4427 and 0.2268, both at the floor, 21 ribosomal. Each gives the same branch of
   every rule.
9. Each version's scatter matrices were also computed from sums and cross-products in closed form, the route
   RV15 has to take; they agree with the ones from the adjusted coordinates to a relative 8e-13.

### Verdict

**RV14: gate passed (the unadjusted statistics on all 35 types are bit-for-bit RV4's). Orientation claim: first branch, it stays as written (k = 5 before / after: A 0.454 / 0.219, B 0.475 / 0.235, C 0.442 / 0.227, every p at the floor 1.0e-04). Ribosomal caveat: second branch, the adjustment does not remove it (25 unadjusted; 23 under A, 13 under B, 20 under C; neither A nor C is below 18). k = 1: the existing caveat stays (after rotation p = 0.99, 0.96 and 0.96 under A, B and C). Spearman between unadjusted and adjusted per-type S at k = 5: 0.92 / 0.84 (A), 0.93 / 0.85 (B), 0.89 / 0.84 (C).**

---

## RV16: is the ordering of types shared with a same-species baseline?

Script `rv16_same_species_baseline.py`, output `rv16_same_species_baseline.json`. Tracked centroid tables and the
Mouse Cell Atlas arm RV9 rebuilt; no network. Run time 123 s, peak memory 0.6 GiB.

**RV16 stopped at stop point 4 of the brief, because the reading rule as registered gave two answers. The adviser
then fixed step 1 by amendment 1 to `PLAN.md`. Nothing was rerun: every number below was computed before the
amendment, both sets are kept, and the verdict at the end applies the rule as amended.**

### Rule (quoted from PLAN.md)

As registered (`93820d5`):

> Data. Gene-space centroids (16,959 genes): the two primary arms; CellHint; the corrected pooled
> human arm of RV9; Sun2023 and PanSci as deposited; the Mouse Cell Atlas arm of RV9. Per-type
> distances by the divergences() function of the 1b script.
> Design.
> 1. Cross-species distance per type on the primary pair, for each of the five measures.
> 2. Independent same-species distance per type: human, CellHint against the pooled human arm;
>    mouse, Sun2023 against PanSci. Neither shares a centroid with the primary pair.
> 3. For each species and measure: Spearman rho across the types common to the primary 35 and to
>    both atlases, between 1 and 2, with the Fisher interval (SE 1.06/sqrt(n - 3)) and a percentile
>    bootstrap over types (10,000, seed 42).
> 4. Context, no rule: the same against the baselines that share an arm with the primary (Tabula
>    Sapiens against CellHint and against the pooled human arm; Tabula Muris Senis against Sun2023,
>    PanSci and the Mouse Cell Atlas).
>
> Reading rule (fixed), on gene-standardized correlation, the measure whose interval excludes zero
> on all four pooled pairs, using the Fisher interval of step 3.
> - The interval excludes zero with rho > 0 in either species: the manuscript says that the
>   reproducible ordering is also seen between two atlases of one species, and does not describe
>   it as an ordering by divergence.
> - Both intervals include zero: the manuscript says that no such shared ordering is detected at
>   this number of types, gives both intervals, and describes the ordering as reproducible without
>   claiming that it measures divergence.
> The other four measures are tabulated without a rule.

Amendment 1 (`8543951`):

> 2026-11-20. Brief 6, amendment 1 to RV16. Written by the adviser after both sets of RV16 numbers
> were seen.
>
> Step 1 as registered did not say over which types the genes are standardized. It is fixed here:
> step 1 is computed on the types of the comparison (the 14 common types), as the 1b script and RV10
> compute every cross-atlas value. Reasons: the ordering whose reproducibility the paper reports is
> the one computed that way; and step 2 can only be computed on those types, so the two distances
> are like for like only under this reading.
>
> Under it both intervals include zero, which is the second branch. Because the other reading gives
> an interval that excludes zero in the human baseline, the second branch is tightened: the
> manuscript reports both readings with their intervals, says that the result depends on the
> standardization set, and makes no statement that a shared ordering is absent.

### What ran, in order

1. RV16 ran once, under the rule as registered. Both readings of step 1 were computed for every comparison. On the
   rule's measure they gave different branches, so the item stopped there and was committed in that state
   (`a83f38c`), with both sets of numbers and no branch named.
2. The adviser fixed step 1 by amendment 1 (`8543951`), after both sets of numbers were seen.
3. Nothing was computed after the amendment. This section was completed with the verdict. The JSON is the one
   written before the amendment: it holds both readings and the record of the stop, and names no branch.

### How it was computed

- **Imported and called unchanged:** `load_primary`, `divergences` and `rho_ci` of the 1b script
  (`analysis/redteam/gate1/gate1_genespace_concordance.py`); `boot_interval` of `rv3_precision_vs_shift.py`
  (10,000 resamples of the types, `numpy.random.default_rng(42)`); `fisher` of the V8 script
  (tanh(atanh ρ ∓ 1.959964 × 1.06/√(n − 3))). These are the interval functions RV3 and RV13 used.
- **Control: passed.** The three cross-atlas blocks of the stored 1b result (Sun2023, n = 15; PanSci, n = 16;
  CellHint, n = 15; five measures each, with both intervals) are rebuilt through the same functions and equal the
  stored JSON in every value.
- **Centroid sets.** All seven have the same 16,959 gene columns in the same order.

| Set | Source | Types | In the primary 35 |
|---|---|---:|---:|
| Tabula Sapiens (primary human arm) | `output/phase2/scaled_35types/centroids_human_35.csv` | 35 | 35 |
| Tabula Muris Senis (primary mouse arm) | `output/phase2/scaled_35types/centroids_mouse_35.csv` | 35 | 35 |
| CellHint | `output/validation/cellhint_replication/centroids_cellhint.csv` | 22 | 15 |
| Pooled human arm, corrected (RV9) | `rv9_hca_centroids_corrected.csv` | 23 | 23 |
| Sun2023 | `data/centroids/sun2023_15type_centroids.csv` | 15 | 15 |
| PanSci | `data/centroids/pansci_16type_centroids.csv` | 16 | 16 |
| Mouse Cell Atlas (RV9) | centroids of `data/revision/rv9/replication/mca_t1a.h5ad` (22,002 cells), computed here | 17 | 17 |

- **The Mouse Cell Atlas centroids** were not saved by RV9. They are computed from the arm RV9 rebuilt with
  `cellwarp.procrustes.compute_centroids`, the call `scripts/14` makes, and written to
  `data/revision/rv16/mca_centroids_rv9.csv`. 2,306 of the 16,959 genes are zero in every one of its centroids.
- **Types (n) of each comparison of step 3:**
  - human, CellHint against the pooled human arm, **n = 14**: B cell; CD4-positive, alpha-beta T cell;
    CD8-positive, alpha-beta T cell; T cell; endothelial cell; epithelial cell; fibroblast; hepatocyte; macrophage;
    monocyte; myeloid dendritic cell; natural killer cell; neutrophil; smooth muscle cell.
  - mouse, Sun2023 against PanSci, **n = 14**: B cell; CD4-positive, alpha-beta T cell; CD8-positive, alpha-beta T
    cell; T cell; endothelial cell; epithelial cell; fibroblast; granulocyte; hepatocyte; macrophage; monocyte;
    myeloid dendritic cell; plasma cell; smooth muscle cell.

### Why the rule as registered gave two answers

`divergences()` standardizes each gene over the centroids it is handed (`pearson_dist_genestd`) and centres each
arm on the types it is handed (`pearson_dist_specificity`). For these two measures the per-type distance of the
primary pair therefore depends on which types are passed in. PLAN.md as registered did not say which, and the two
available readings give different branches on the rule's measure. Amendment 1 fixes step 1 as the second of them.

- **Step 1 once, on the 35 types.** Step 1 reads "cross-species distance per type on the primary pair"; step 3
  takes "the types common to the primary 35 and to both atlases" from it. Each type has one primary distance,
  whatever it is compared with.
- **Step 1 recomputed on the common types.** This is what the 1b script does for every comparison ("primary pair
  recomputed on the same types and genes"), and what RV10 did. The four pooled-pair intervals that single out
  gene-standardized correlation were all computed this way.

Step 2 has one reading: the types CellHint shares with the pooled human arm, and those Sun2023 shares with PanSci,
are all among the primary 35, so the same 14 types enter either way.

**Gene-standardized correlation (`pearson_dist_genestd`), n = 14 in each species.** ρ, Fisher 95% interval in
brackets, type-bootstrap 95% interval in braces.

| Step 1 taken | Human: CellHint against the pooled human arm | Mouse: Sun2023 against PanSci | Fisher interval excludes zero | Branch this reading gives |
|---|---|---|---|---|
| once, on the 35 types | **+0.596** [+0.060, +0.865] {+0.092, +0.878} | **+0.244** [−0.360, +0.704] {−0.407, +0.808} | human yes (ρ > 0); mouse no | first (not the reading of the rule as amended) |
| recomputed on the 14 common types | **+0.288** [−0.319, +0.727] {−0.385, +0.718} | **+0.429** [−0.167, +0.795] {−0.219, +0.911} | human no; mouse no | **second (the reading amendment 1 fixes)** |

Full precision: 0.59560 (p = 0.0246) and 0.24396 (p = 0.401); 0.28791 (p = 0.318) and 0.42857 (p = 0.126). With
n = 14 the Fisher interval excludes zero when |ρ| is above 0.556.

### All five measures (the other four are tabulated without a rule)

ρ [Fisher interval] {bootstrap interval}. The first three measures do not depend on the type set.

**Human, CellHint against the pooled human arm, n = 14**

| Measure | Step 1 on the 35 types | Step 1 on the 14 common types | Spearman between the two primary vectors |
|---|---|---|---:|
| `pearson_dist` | −0.196 [−0.678, +0.404] {−0.823, +0.463} | the same | 1.000 |
| `spearman_dist` | +0.187 [−0.411, +0.673] {−0.548, +0.731} | the same | 1.000 |
| `euclidean` | +0.178 [−0.419, +0.668] {−0.498, +0.695} | the same | 1.000 |
| `pearson_dist_genestd` | +0.596 [+0.060, +0.865] {+0.092, +0.878} | +0.288 [−0.319, +0.727] {−0.385, +0.718} | 0.842 |
| `pearson_dist_specificity` | +0.407 [−0.192, +0.785] {−0.202, +0.818} | +0.257 [−0.348, +0.711] {−0.330, +0.768} | 0.956 |

**Mouse, Sun2023 against PanSci, n = 14**

| Measure | Step 1 on the 35 types | Step 1 on the 14 common types | Spearman between the two primary vectors |
|---|---|---|---:|
| `pearson_dist` | −0.011 [−0.563, +0.548] {−0.685, +0.661} | the same | 1.000 |
| `spearman_dist` | +0.609 [+0.080, +0.870] {+0.027, +0.894} | the same | 1.000 |
| `euclidean` | +0.037 [−0.529, +0.581] {−0.628, +0.663} | the same | 1.000 |
| `pearson_dist_genestd` | +0.244 [−0.360, +0.704] {−0.407, +0.808} | +0.429 [−0.167, +0.795] {−0.219, +0.911} | 0.820 |
| `pearson_dist_specificity` | −0.020 [−0.569, +0.542] {−0.596, +0.564} | −0.108 [−0.626, +0.476] {−0.618, +0.434} | 0.956 |

### Per-type distances on the rule's measure

All five measures, for every comparison and both readings, are in the JSON (`per_type`).

| Type | Human: CellHint against the pooled human arm | Human types: cross-species, on 35 | Human types: cross-species, on the 14 |
|---|---:|---:|---:|
| B cell | 0.5179 | 1.0425 | 1.1424 |
| CD4-positive, alpha-beta T cell | 0.3782 | 1.0720 | 1.2064 |
| CD8-positive, alpha-beta T cell | 0.3219 | 1.1027 | 1.2259 |
| T cell | 0.5255 | 1.1496 | 1.2905 |
| endothelial cell | 0.3911 | 0.8362 | 0.9446 |
| epithelial cell | 0.8392 | 1.1296 | 1.0613 |
| fibroblast | 0.5023 | 0.9830 | 0.8842 |
| hepatocyte | 0.2278 | 0.8012 | 0.8923 |
| macrophage | 0.6764 | 1.1943 | 1.2352 |
| monocyte | 0.4540 | 1.1368 | 1.1615 |
| myeloid dendritic cell | 0.7614 | 1.0565 | 1.1204 |
| natural killer cell | 0.4097 | 1.1041 | 1.1878 |
| neutrophil | 0.2835 | 0.7430 | 0.7432 |
| smooth muscle cell | 0.4139 | 0.8501 | 0.9103 |

| Type | Mouse: Sun2023 against PanSci | Mouse types: cross-species, on 35 | Mouse types: cross-species, on the 14 |
|---|---:|---:|---:|
| B cell | 1.0438 | 1.0425 | 1.1498 |
| CD4-positive, alpha-beta T cell | 1.0638 | 1.0720 | 1.1743 |
| CD8-positive, alpha-beta T cell | 1.0286 | 1.1027 | 1.1701 |
| T cell | 1.1577 | 1.1496 | 1.2675 |
| endothelial cell | 1.0169 | 0.8362 | 0.9377 |
| epithelial cell | 1.0302 | 1.1296 | 1.0672 |
| fibroblast | 0.9713 | 0.9830 | 0.8872 |
| granulocyte | 0.8554 | 0.9435 | 0.9207 |
| hepatocyte | 1.1883 | 0.8012 | 0.8910 |
| macrophage | 1.1469 | 1.1943 | 1.2450 |
| monocyte | 1.0097 | 1.1368 | 1.1431 |
| myeloid dendritic cell | 1.0520 | 1.0565 | 1.1145 |
| plasma cell | 0.7928 | 0.9685 | 1.0134 |
| smooth muscle cell | 1.0332 | 0.8501 | 0.9093 |

### Step 4, context: baselines that share an arm with the primary (no rule)

ρ [Fisher interval]; for the two measures that depend on the type set, "on 35 / on the common types".

| Same-species pair | n | `pearson_dist` | `spearman_dist` | `euclidean` | `pearson_dist_genestd` | `pearson_dist_specificity` |
|---|---:|---|---|---|---|---|
| Tabula Sapiens against CellHint | 15 | +0.332 [−0.249, +0.737] | +0.289 [−0.293, +0.715] | +0.182 [−0.393, +0.655] | **+0.814** [+0.493, +0.940] / **+0.832** [+0.534, +0.946] | +0.254 [−0.328, +0.696] / +0.143 [−0.427, +0.631] |
| Tabula Sapiens against the pooled human arm | 23 | **+0.500** [+0.085, +0.767] | **+0.595** [+0.217, +0.818] | +0.396 [−0.045, +0.708] | +0.311 [−0.142, +0.656] / +0.362 [−0.086, +0.688] | +0.330 [−0.121, +0.668] / +0.337 [−0.113, +0.672] |
| Tabula Muris Senis against Sun2023 | 15 | −0.039 [−0.564, +0.508] | +0.450 [−0.115, +0.795] | −0.071 [−0.586, +0.484] | +0.382 [−0.195, +0.763] / +0.418 [−0.153, +0.780] | +0.071 [−0.484, +0.586] / +0.000 [−0.537, +0.537] |
| Tabula Muris Senis against PanSci | 16 | −0.141 [−0.616, +0.409] | +0.150 [−0.401, +0.621] | +0.012 [−0.511, +0.528] | **+0.826** [+0.538, +0.942] / **+0.844** [+0.578, +0.948] | +0.362 [−0.195, +0.742] / +0.359 [−0.198, +0.741] |
| Tabula Muris Senis against the Mouse Cell Atlas | 17 | +0.083 [−0.440, +0.564] | **+0.615** [+0.161, +0.854] | −0.100 [−0.576, +0.426] | +0.066 [−0.453, +0.552] / +0.071 [−0.449, +0.556] | −0.125 [−0.592, +0.405] / −0.140 [−0.602, +0.392] |

Bold marks a Fisher interval that excludes zero. The types of each context pair are in the JSON.

### Facts for the adviser (no rule reads them)

1. **How far the two readings move the primary ordering.** On the rule's measure the two primary vectors have
   Spearman 0.842 over the human pair's 14 types and 0.820 over the mouse pair's 14. Standardizing each gene over
   70 centroids (35 types, two species) or over 28 (14 types, two species) reorders the 14 types.
2. **The bootstrap interval agrees with the Fisher interval** on exclusion in all four cells of the rule's table.
3. **Among the measures without a rule,** one interval excludes zero in the independent pairs: `spearman_dist` in
   mouse, ρ = +0.609 [+0.080, +0.870]. It does not depend on the type set.
4. **The mouse pair is as far apart as the two species.** On the rule's measure the Sun2023-against-PanSci
   distances run from 0.79 to 1.19 (median 1.03); a distance of 1 is a correlation of zero between the two
   standardized profiles. The cross-species primary distances of the same types run from 0.80 to 1.19. The
   CellHint-against-pooled-human-arm distances run from 0.23 to 0.84 (median 0.43).
5. **Context pairs.** Where the baseline shares an arm with the primary, gene-standardized correlation has an
   interval that excludes zero for Tabula Sapiens against CellHint and for Tabula Muris Senis against PanSci,
   under both readings, and not for the other three pairs.
6. **Mouse Cell Atlas.** On the 14,653 genes with a non-zero value in at least one of its centroids, the last
   row of the context table becomes +0.066 [−0.453, +0.552] (`pearson_dist`), +0.684 [+0.274, +0.884]
   (`spearman_dist`), −0.103 [−0.577, +0.423] (`euclidean`), −0.044 / +0.027 (`pearson_dist_genestd`, both
   intervals include zero) and −0.091 / −0.142 (`pearson_dist_specificity`).
7. `rho_ci` of the 1b script, with 10,000 resamples, gives the same ρ and Fisher intervals to three decimals
   (it uses 1.96) and the same bootstrap intervals; no bootstrap resample was undefined.

### Verdict

**RV16: as registered the rule gave two answers and the item stopped (stop point 4); amendment 1 (`8543951`) fixes step 1 on the 14 common types of the comparison. Under the rule as amended, on gene-standardized correlation, n = 14 in each species: human ρ = +0.288 [−0.319, +0.727] and mouse ρ = +0.429 [−0.167, +0.795]; both Fisher intervals include zero, which is the second branch, as tightened by the amendment. The other reading (step 1 once on the 35 types) gives human ρ = +0.596 [+0.060, +0.865] and mouse ρ = +0.244 [−0.360, +0.704], an interval that excludes zero in the human baseline. Branch as amended: the manuscript reports both readings with their intervals, says that the result depends on the standardization set, and makes no statement that a shared ordering is absent.**

---

## RV15: basal ganglia, on the recovered counts

Script `rv15_layer2_bg_sensitivity.py`, output `rv15_layer2_bg_sensitivity.json`. The RV5 mirror and counts file;
no network. Three streaming runs (one per pair) and one analysis run, each under `/usr/bin/time -l`; times and
memory per run are in the table near the end of this section.

### Rule (quoted from PLAN.md)

> Data. The RV5 log1p CP10K mirror and counts file; detection rate and total count from the counts
> file; donor group: donor. The three pairs, both weightings, as the deposit.
> Gate. The unadjusted statistics on the full type sets equal RV6's. If not, stop.
>
> Reading rule (fixed). A pair holds under a version if, under the unscaled weighting at k = 5, the
> post-rotation statistic exceeds its permutation null at p < 0.05 and the rotation lowers the
> statistic. The manuscript states, for each of A, B and C, in how many of the three pairs the
> replication holds, and names any pair where it does not. The replication sentence in the abstract
> is unchanged by this test unless the replication holds in fewer than two pairs under A or under
> C; in that case the abstract adds that the replication does not survive that adjustment.

### How it was computed

- **The deposit's scripts, imported and not edited.** The copies in the RV5 mirror are byte-identical to the
  basal-ganglia repository's (sha256 of `layer2_covariance.py`, `layer2_analyze.py`, `bg_common.py`; the repository
  was only read, and is clean at `bf562d2`).
  - From `layer2_covariance.py`: `build_basis()`, the `bg_common` helpers, the paths and the chunk size. Its
    `main()` is not called, because it writes into the mirror. `main()` lines 57 to 163 (labels, pass 1, the two
    bases, pass 2) are mirrored statement for statement, with one addition inside the pass-2 loop.
  - From `layer2_analyze.py`: `analyze_scheme()` (S, the 10,000-permutation label-shuffle null with
    `default_rng(42)`, the CPC1 drivers and their classes), called unchanged for every version. It returns the
    mean S only, so its lines 104 to 133 are also mirrored to keep the per-type S; every call asserts that the
    mirror returns exactly what `analyze_scheme()` returns.
- **Streamed, as RV6.** Each pair is one run that reads the 21 GB matrix twice in the deposit's 50,000-row chunks
  (pass 1: per-gene mean and sd per species; pass 2: projection and sums).
- **The addition.** Besides the deposit's own per-(species, type) sums, which are kept unchanged for the gate,
  pass 2 accumulates per (species, type, donor): n, Σz, Σzz′, Σzc′, Σc and Σcc′, where z is the nucleus's
  coordinates and c its two covariates. The scatter matrix of each version follows from these in closed form
  (the formulas are in the script's docstring). Each version's scatter matrix and nucleus count are handed to
  `analyze_scheme()` in place of the unadjusted sums.
- **Covariates,** from obs of the RV5 counts file: detection rate = `n_genes_detected` / 16,630; log10 of
  `total_count`. The counts file's rows are checked against the mirror's (barcodes, sample labels, and
  `n_genes_detected` against the stored non-zeros of every row). **Donor group:** `donor_label` (10 human, 8
  macaque, 4 marmoset donors).
- **The joint PCA basis and the centroid-optimal rotation** of each pair and weighting are the ones fitted on the
  pair's full type set (55, 52, 52), in every version, including B and C where fewer types enter.
- **Checks on the addition (no rule reads them).** (a) Summed over donors, the per-donor sums give the deposit's
  own scatter matrices to a relative 2.6e-13, the same mean S to 5e-15 and the same rank-1 driver in every type.
  (b) For two types per pair the coordinates themselves were kept, and the four scatter matrices computed from
  them by explicit regression and centring agree with the closed forms to a relative 3.1e-14. (c) RV14 checked the
  same closed forms on every type of the primary pair.

### Gate: passed

The unadjusted statistics on the full type sets, recomputed here from the deposit's own sums, against RV6
(`rv6_bg_quoted_numbers.json`):

| Pair | Weighting | Mean S and null means, 12 values: largest difference | The 6 p identical | Retained dimension (RV6) | Driver classes equal | Rank-1 driver / the 20 leading genes the same | Sums and bases against the arrays RV6's run saved: largest difference |
|---|---|---:|---|---|---|---|---:|
| Human–Macaque | unscaled | 0 | yes | 46 (46) | yes | 55 / 55 of 55 | 0 |
| Human–Macaque | standardized | 0 | yes | 49 (49) | yes | 55 / 55 of 55 | 0 |
| Human–Marmoset | unscaled | 0 | yes | 49 (49) | yes | 52 / 52 of 52 | 0 |
| Human–Marmoset | standardized | 0 | yes | 51 (51) | yes | 52 / 52 of 52 | 0 |
| Macaque–Marmoset | unscaled | 0 | yes | 48 (48) | yes | 52 / 52 of 52 | 0 |
| Macaque–Marmoset | standardized | 0 | yes | 49 (49) | yes | 52 / 52 of 52 | 0 |

- All 72 mean S and null means, the 36 p-values, the retained dimensions, the nuclei per type, the rank-1 driver
  and the 20 leading genes of every type equal RV6's exactly.
- RV6 stored no per-type S. What they are computed from was compared instead: the 20 arrays of each streaming run
  (both bases, both rotations, the per-gene means and sds, and every per-type sum) are bit-for-bit the arrays
  RV6's run saved in the mirror.
- One quantity that PLAN.md does not list differs in the last bit: the CPC1 variance fractions per type differ
  from RV6's JSON by at most 9.7e-17. RV6's JSON holds them as pandas read them back from the deposit's CSV with
  its default number parser; against the same CSV read exactly, the difference is 0.0. It is not part of the gate.

### Types and nuclei kept under B and C

| Pair | Types, full set | Types kept under B and C | L3(b) expects | Nuclei kept, reference / target | Of all nuclei of the full type set | Donors of at least 50 nuclei per kept type, min / median / max |
|---|---:|---:|---:|---|---|---|
| Human–Macaque | 55 | **47** | 47 | 1,027,841 / 542,434 | 1,033,742 / 545,736 | Human 2 / 9 / 10; Macaque 2 / 7 / 8 |
| Human–Marmoset | 52 | **46** | 46 | 1,018,348 / 308,804 | 1,024,243 / 311,761 | Human 2 / 9 / 10; Marmoset 2 / 3 / 4 |
| Macaque–Marmoset | 52 | **47** | 47 | 542,332 / 309,392 | 545,190 / 312,142 | Macaque 2 / 7 / 8; Marmoset 2 / 3 / 4 |

The kept types are 47, 46 and 47, as L3(b) expected. Types dropped (in brackets, donors of at least 50 nuclei):

- Human–Macaque, 8: AMY-SLEA-BNST D1 GABA (Human 1, Macaque 4); Monocyte (1, 2); SMC (7, 1); SN-VTR CALB1 Dopa (1, 1);
  SN-VTR GAD2 Dopa (1, 0); STR Cholinergic GABA (0, 3); STR SST-ADARB2 GABA (2, 1); T cells (10, 1).
- Human–Marmoset, 6: BAM (Human 10, Marmoset 1); GPi Shell (3, 1); SN SEMA5A GABA (2, 1); SN-VTR CALB1 Dopa (1, 2);
  SN-VTR GAD2 Dopa (1, 2); STR Cholinergic GABA (0, 2).
- Macaque–Marmoset, 5: BAM (Macaque 5, Marmoset 1); GPi Shell (5, 1); SN-VTR CALB1 Dopa (1, 2); SN-VTR GAD2 Dopa (0, 2);
  STR SST-ADARB2 GABA (1, 2).

Under A all types and all nuclei enter. Donors and nuclei per type are in the JSON (`per_type_nuclei`).

### The rule's cell: unscaled weighting, k = 5

Mean S with its permutation null mean and p (10,000 permutations; "floor" is 1/10,001 = 9.999e-05). The last row of
each pair is the unadjusted statistic on the types and nuclei that B and C keep.

| Pair | Version | Types | S before | Null mean | p before | S after | Null mean | p after | After exceeds null | After below before | Holds |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| Human–Macaque | unadjusted (RV6) | 55 | 0.6726 | 0.3808 | 1.0e-04 (floor) | 0.4957 | 0.2785 | 1.0e-04 (floor) | yes | yes |  |
| Human–Macaque | A | 55 | **0.5941** | 0.2628 | 1.0e-04 (floor) | **0.4567** | 0.2100 | **1.0e-04 (floor)** | yes | yes | yes |
| Human–Macaque | B | 47 | **0.6778** | 0.3826 | 1.0e-04 (floor) | **0.4990** | 0.2779 | **1.0e-04 (floor)** | yes | yes | yes |
| Human–Macaque | C | 47 | **0.6270** | 0.3107 | 1.0e-04 (floor) | **0.4772** | 0.2388 | **1.0e-04 (floor)** | yes | yes | yes |
| Human–Macaque | unadjusted, types and cells of B and C | 47 | 0.6726 | 0.3883 | 1.0e-04 (floor) | 0.4948 | 0.2830 | 1.0e-04 (floor) | yes | yes |  |
| Human–Marmoset | unadjusted (RV6) | 52 | 0.6461 | 0.4328 | 1.0e-04 (floor) | 0.3843 | 0.2671 | 1.0e-04 (floor) | yes | yes |  |
| Human–Marmoset | A | 52 | **0.5587** | 0.3162 | 1.0e-04 (floor) | **0.3522** | 0.2183 | **1.0e-04 (floor)** | yes | yes | yes |
| Human–Marmoset | B | 46 | **0.6478** | 0.4325 | 1.0e-04 (floor) | **0.3837** | 0.2648 | **1.0e-04 (floor)** | yes | yes | yes |
| Human–Marmoset | C | 46 | **0.5828** | 0.3444 | 1.0e-04 (floor) | **0.3622** | 0.2270 | **1.0e-04 (floor)** | yes | yes | yes |
| Human–Marmoset | unadjusted, types and cells of B and C | 46 | 0.6459 | 0.4382 | 1.0e-04 (floor) | 0.3828 | 0.2671 | 1.0e-04 (floor) | yes | yes |  |
| Macaque–Marmoset | unadjusted (RV6) | 52 | 0.5930 | 0.3691 | 1.0e-04 (floor) | 0.4274 | 0.2827 | 1.0e-04 (floor) | yes | yes |  |
| Macaque–Marmoset | A | 52 | **0.5270** | 0.2473 | 1.0e-04 (floor) | **0.3746** | 0.1872 | **1.0e-04 (floor)** | yes | yes | yes |
| Macaque–Marmoset | B | 47 | **0.6020** | 0.3667 | 1.0e-04 (floor) | **0.4341** | 0.2817 | **1.0e-04 (floor)** | yes | yes | yes |
| Macaque–Marmoset | C | 47 | **0.5631** | 0.2843 | 1.0e-04 (floor) | **0.4045** | 0.2166 | **1.0e-04 (floor)** | yes | yes | yes |
| Macaque–Marmoset | unadjusted, types and cells of B and C | 47 | 0.6003 | 0.3749 | 1.0e-04 (floor) | 0.4284 | 0.2851 | 1.0e-04 (floor) | yes | yes |  |

**The rule applied.** Pairs in which the replication holds: **A, 3 of 3; B, 3 of 3; C, 3 of 3.** No pair has to be
named. It holds in at least two pairs under A and under C, so the abstract's sentence is unchanged by this test.

### All 18 cells per version (both weightings, k = 1, 3, 5)

Each cell: S before → S after (null mean after; p after).

| Pair | Weighting | k | Unadjusted (RV6) | A | B | C | Unadjusted, types and cells of B and C |
|---|---|---:|---|---|---|---|---|
| Human–Macaque | unscaled | 1 | 0.525 → 0.379 (0.075; floor) | 0.582 → 0.440 (0.048; floor) | 0.568 → 0.419 (0.076; floor) | 0.611 → 0.470 (0.056; floor) | 0.529 → 0.385 (0.075; floor) |
| Human–Macaque | unscaled | 3 | 0.637 → 0.459 (0.242; floor) | 0.572 → 0.444 (0.129; floor) | 0.670 → 0.483 (0.253; floor) | 0.584 → 0.447 (0.151; floor) | 0.644 → 0.463 (0.249; floor) |
| Human–Macaque | unscaled | 5 | 0.673 → 0.496 (0.278; floor) | 0.594 → 0.457 (0.210; floor) | 0.678 → 0.499 (0.278; floor) | 0.627 → 0.477 (0.239; floor) | 0.673 → 0.495 (0.283; floor) |
| Human–Macaque | standardized | 1 | 0.571 → 0.384 (0.173; floor) | 0.510 → 0.312 (0.041; floor) | 0.530 → 0.361 (0.148; floor) | 0.545 → 0.328 (0.053; floor) | 0.579 → 0.392 (0.187; floor) |
| Human–Macaque | standardized | 3 | 0.714 → 0.479 (0.235; floor) | 0.670 → 0.454 (0.142; floor) | 0.717 → 0.487 (0.251; floor) | 0.673 → 0.466 (0.176; floor) | 0.721 → 0.483 (0.251; floor) |
| Human–Macaque | standardized | 5 | 0.726 → 0.495 (0.256; floor) | 0.685 → 0.476 (0.198; floor) | 0.748 → 0.507 (0.268; floor) | 0.718 → 0.500 (0.232; floor) | 0.727 → 0.493 (0.265; floor) |
| Human–Marmoset | unscaled | 1 | 0.331 → 0.155 (0.060; floor) | 0.404 → 0.172 (0.029; floor) | 0.393 → 0.184 (0.057; floor) | 0.430 → 0.187 (0.030; floor) | 0.351 → 0.163 (0.060; floor) |
| Human–Marmoset | unscaled | 3 | 0.574 → 0.316 (0.214; floor) | 0.487 → 0.279 (0.132; floor) | 0.579 → 0.313 (0.206; floor) | 0.496 → 0.286 (0.135; floor) | 0.578 → 0.315 (0.211; floor) |
| Human–Marmoset | unscaled | 5 | 0.646 → 0.384 (0.267; floor) | 0.559 → 0.352 (0.218; floor) | 0.648 → 0.384 (0.265; floor) | 0.583 → 0.362 (0.227; floor) | 0.646 → 0.383 (0.267; floor) |
| Human–Marmoset | standardized | 1 | 0.553 → 0.255 (0.144; floor) | 0.456 → 0.200 (0.058; floor) | 0.546 → 0.246 (0.140; floor) | 0.493 → 0.205 (0.062; floor) | 0.558 → 0.256 (0.151; floor) |
| Human–Marmoset | standardized | 3 | 0.650 → 0.361 (0.246; floor) | 0.596 → 0.334 (0.172; floor) | 0.659 → 0.358 (0.255; floor) | 0.595 → 0.328 (0.191; floor) | 0.652 → 0.357 (0.256; floor) |
| Human–Marmoset | standardized | 5 | 0.712 → 0.411 (0.268; floor) | 0.671 → 0.402 (0.230; floor) | 0.714 → 0.407 (0.269; floor) | 0.683 → 0.401 (0.237; floor) | 0.711 → 0.407 (0.271; floor) |
| Macaque–Marmoset | unscaled | 1 | 0.442 → 0.267 (0.097; floor) | 0.429 → 0.230 (0.032; floor) | 0.477 → 0.279 (0.088; floor) | 0.475 → 0.251 (0.033; floor) | 0.467 → 0.281 (0.097; floor) |
| Macaque–Marmoset | unscaled | 3 | 0.555 → 0.399 (0.261; floor) | 0.444 → 0.299 (0.105; floor) | 0.587 → 0.412 (0.261; floor) | 0.470 → 0.320 (0.123; floor) | 0.568 → 0.402 (0.260; floor) |
| Macaque–Marmoset | unscaled | 5 | 0.593 → 0.427 (0.283; floor) | 0.527 → 0.375 (0.187; floor) | 0.602 → 0.434 (0.282; floor) | 0.563 → 0.404 (0.217; floor) | 0.600 → 0.428 (0.285; floor) |
| Macaque–Marmoset | standardized | 1 | 0.367 → 0.219 (0.130; floor) | 0.330 → 0.152 (0.036; floor) | 0.343 → 0.207 (0.105; floor) | 0.323 → 0.154 (0.038; floor) | 0.369 → 0.228 (0.135; floor) |
| Macaque–Marmoset | standardized | 3 | 0.635 → 0.436 (0.297; floor) | 0.568 → 0.347 (0.169; floor) | 0.656 → 0.448 (0.312; floor) | 0.593 → 0.370 (0.196; floor) | 0.644 → 0.442 (0.309; floor) |
| Macaque–Marmoset | standardized | 5 | 0.693 → 0.478 (0.302; floor) | 0.678 → 0.455 (0.230; floor) | 0.720 → 0.495 (0.309; floor) | 0.715 → 0.483 (0.258; floor) | 0.699 → 0.480 (0.306; floor) |

Under each of A, B and C, in all 18 cells the rotation lowers S and the post-rotation S exceeds its null. All 108
p-values of the three versions (18 cells, before and after) are at the permutation floor: no permuted value
reaches the observed one in any test. Per-type S for every cell is in the JSON.

### Rank-1 CPC1 drivers by class

The deposit's classifier (`layer2_analyze.classify`: ribosomal, mitochondrial, canonical identity marker, other).

| Pair | Weighting | Unadjusted (RV6) | A | B | C | Unadjusted, types and cells of B and C |
|---|---|---|---|---|---|---|
| Human–Macaque | unscaled | ribosomal 0, mitochondrial 0, marker 1, other 54 (of 55) | ribosomal 0, mitochondrial 0, marker 3, other 52 (of 55) | ribosomal 0, mitochondrial 0, marker 1, other 46 (of 47) | ribosomal 0, mitochondrial 0, marker 2, other 45 (of 47) | ribosomal 0, mitochondrial 0, marker 1, other 46 (of 47) |
| Human–Macaque | standardized | ribosomal 0, mitochondrial 0, marker 11, other 44 (of 55) | ribosomal 0, mitochondrial 0, marker 11, other 44 (of 55) | ribosomal 0, mitochondrial 0, marker 7, other 40 (of 47) | ribosomal 0, mitochondrial 0, marker 8, other 39 (of 47) | ribosomal 0, mitochondrial 0, marker 9, other 38 (of 47) |
| Human–Marmoset | unscaled | ribosomal 0, mitochondrial 0, marker 2, other 50 (of 52) | ribosomal 0, mitochondrial 0, marker 4, other 48 (of 52) | ribosomal 0, mitochondrial 0, marker 3, other 43 (of 46) | ribosomal 0, mitochondrial 0, marker 5, other 41 (of 46) | ribosomal 0, mitochondrial 0, marker 2, other 44 (of 46) |
| Human–Marmoset | standardized | ribosomal 0, mitochondrial 0, marker 9, other 43 (of 52) | ribosomal 0, mitochondrial 0, marker 8, other 44 (of 52) | ribosomal 0, mitochondrial 0, marker 7, other 39 (of 46) | ribosomal 0, mitochondrial 0, marker 7, other 39 (of 46) | ribosomal 0, mitochondrial 0, marker 8, other 38 (of 46) |
| Macaque–Marmoset | unscaled | ribosomal 0, mitochondrial 0, marker 2, other 50 (of 52) | ribosomal 0, mitochondrial 0, marker 3, other 49 (of 52) | ribosomal 0, mitochondrial 0, marker 2, other 45 (of 47) | ribosomal 0, mitochondrial 0, marker 3, other 44 (of 47) | ribosomal 0, mitochondrial 0, marker 2, other 45 (of 47) |
| Macaque–Marmoset | standardized | ribosomal 0, mitochondrial 0, marker 8, other 44 (of 52) | ribosomal 0, mitochondrial 0, marker 9, other 43 (of 52) | ribosomal 0, mitochondrial 0, marker 6, other 41 (of 47) | ribosomal 0, mitochondrial 0, marker 8, other 39 (of 47) | ribosomal 0, mitochondrial 0, marker 7, other 40 (of 47) |

**The ribosomal count is 0 in every pair, weighting and version**, as in the unadjusted run. The rank-1 driver and
the 20 leading genes of every type are in the JSON (`cpc1_drivers`).

### Wall time and memory per run

| Run | Nuclei used | Wall time (`/usr/bin/time -l`, real) | Pass 1 / pass 2 | Maximum resident set size | macOS "peak memory footprint" |
|---|---:|---:|---|---:|---:|
| stream, Human–Macaque | 1,579,478 | 333.4 s | 127.7 s / 201.1 s | 8.52 GiB | 19.71 GiB |
| stream, Human–Marmoset | 1,336,004 | 318.8 s | 128.1 s / 185.6 s | 8.43 GiB | 19.74 GiB |
| stream, Macaque–Marmoset | 857,332 | 210.2 s | 107.4 s / 97.8 s | 8.26 GiB | 14.17 GiB |
| analyze | | 13.9 s | | 0.27 GiB | 0.22 GiB |

The 20 GiB rule was applied to resident memory, as the brief words it and as in briefs 3 to 5; it was not
approached (8.5 GiB). The footprint figure is larger because it also counts freed blocks that the allocator had
not yet returned, most of them swapped out (`vmmap` on the running Human–Marmoset process: 11.6G of empty
allocator regions, 9.1G of it swapped). It stayed below 20 GiB as well, by 0.3 GiB in two runs.

### Facts for the adviser (no rule reads them)

1. **A lowers S and its null together.** At k = 5, unscaled, the post-rotation S falls under A in all three pairs
   (0.496 to 0.457, 0.384 to 0.352, 0.427 to 0.375) and its null mean falls by more, so the margin over the null
   rises: 0.217, 0.117 and 0.145 unadjusted; 0.247, 0.134 and 0.187 under A; 0.238, 0.135 and 0.188 under C; 0.221,
   0.119 and 0.152 under B.
2. **B changes little.** Centring on the donor removes a median 9% of the within-type variance in human and macaque
   and 4% in marmoset (unscaled; 2 to 4 donors of at least 50 nuclei per type in marmoset). A removes a median 21 to
   24% and C 24 to 28%.
3. **At k = 1 the adjusted S is not uniformly lower.** Unscaled, A and C raise the k = 1 statistic before rotation
   in Human–Macaque (0.525 to 0.582 and 0.611) and Human–Marmoset (0.331 to 0.404 and 0.430) while its null falls.
4. **The two covariates are close to one variable here.** Over all nuclei of a species, detection rate and log10
   total count have Spearman 0.986 (human), 0.985 (macaque) and 0.986 (marmoset); the atlas is one assay. The
   3 × 3 design cross-product was solved without difficulty (largest condition number 4.2e4).
5. **The rank-1 gene changes under A and C more than under B.** It is the same gene as in the unadjusted run on the
   same nuclei, unscaled: Human–Macaque 30 of 55 (A), 41 of 47 (B), 29 of 47 (C); Human–Marmoset 33 of 52, 36 of 46,
   29 of 46; Macaque–Marmoset 27 of 52, 35 of 47, 27 of 47. No ribosomal or mitochondrial gene becomes a rank-1
   driver in any version.
6. **Spearman across types between unadjusted and adjusted per-type S,** unscaled, k = 5, before / after rotation
   (no rule for RV15): A 0.71 / 0.85, 0.80 / 0.80, 0.62 / 0.72; B 0.87 / 0.90, 0.97 / 0.95, 0.89 / 0.88; C 0.72 / 0.79,
   0.84 / 0.87, 0.72 / 0.76 (Human–Macaque, Human–Marmoset, Macaque–Marmoset). All k are in the JSON.
7. **Covariate ranges per species** (all nuclei; min / median / max): detection rate 0.051 / 0.207 / 0.574 (human),
   0.053 / 0.201 / 0.553 (macaque), 0.052 / 0.182 / 0.566 (marmoset); total count 1,316 / 10,772 / 89,923,
   1,223 / 10,498 / 93,443 and 1,703 / 7,941 / 92,099, as RV5 reported.

### Verdict

**RV15: gate passed (the unadjusted mean S, null means, p and rank-1 drivers on the full type sets equal RV6's exactly, in all three pairs and both weightings). Types kept under B and C: 47, 46 and 47, as L3(b) expects. Reading rule, unscaled weighting at k = 5: the replication holds in 3 of 3 pairs under A, 3 of 3 under B and 3 of 3 under C (S before / after: Human–Macaque 0.594 / 0.457, 0.678 / 0.499, 0.627 / 0.477; Human–Marmoset 0.559 / 0.352, 0.648 / 0.384, 0.583 / 0.362; Macaque–Marmoset 0.527 / 0.375, 0.602 / 0.434, 0.563 / 0.404; every p at the floor 1.0e-04); no pair is named. It holds in at least two pairs under A and under C, so the replication sentence in the abstract is unchanged by this test. Ribosomal rank-1 drivers: 0 in every version.**

---

## Summary, closing checks and commits

| Item | Gate | Result | Branch of the rule |
|---|---|---|---|
| RV14, primary pair | passed: the unadjusted statistics on all 35 types are bit-for-bit RV4's | k = 5, S before / after, every p at the floor: A 0.454 / 0.219; B 0.475 / 0.235; C 0.442 / 0.227 (unadjusted 0.483 / 0.230). 35 of 35 types kept under B and C; cells kept 57,539 of 62,708 human and 50,499 of 59,745 mouse. Ribosomal rank-1 drivers: 25 unadjusted, 23 (A), 13 (B), 20 (C) | Orientation claim: first branch, stays as written. Ribosomal caveat: second branch, the adjustment does not remove it (the rule reads A and C). k = 1: the existing caveat stays (after rotation p = 0.99, 0.96, 0.96) |
| RV16, same-species baseline | none; control passed (the stored 1b cross-atlas values are reproduced) | Gene-standardized correlation, n = 14 per species. Step 1 once on the 35 types: human ρ = +0.596 [+0.060, +0.865], mouse +0.244 [−0.360, +0.704]. Step 1 recomputed on the 14 common types: human +0.288 [−0.319, +0.727], mouse +0.429 [−0.167, +0.795] | As registered the rule gave two answers (the first reading gives the first branch, the second the second) and the item stopped at stop point 4. **Under amendment 1 (`8543951`), which fixes step 1 on the common types: second branch, as tightened by the amendment** (both readings reported with their intervals; the result depends on the standardization set; no statement that a shared ordering is absent) |
| RV15, basal ganglia | passed: mean S, null means, p and rank-1 drivers on the full type sets equal RV6's exactly, three pairs and both weightings | Types kept under B and C: 47, 46, 47 (L3(b): 47, 46, 47). Unscaled, k = 5, S before / after, every p at the floor: Human–Macaque A 0.594 / 0.457, B 0.678 / 0.499, C 0.627 / 0.477; Human–Marmoset 0.559 / 0.352, 0.648 / 0.384, 0.583 / 0.362; Macaque–Marmoset 0.527 / 0.375, 0.602 / 0.434, 0.563 / 0.404. Ribosomal rank-1 drivers: 0 in every version | The replication holds in 3 of 3 pairs under A, under B and under C; no pair is named; the abstract's replication sentence is unchanged by this test |

**RV16 stopped and has been ruled.** As registered its rule gave two answers (stop point 4), and the item was first
committed with both sets of numbers and no branch named (`a83f38c`). The adviser's amendment 1 to `PLAN.md`
(`8543951`, committed alone) fixes step 1 on the types of the comparison; under it the rule gives the second
branch, as the amendment tightens it. Nothing was rerun; the RV16 section was completed with the verdict
(`7bb53d6`).

Nothing else was stopped. Step 0 passed, both gates passed, and no run reached 20 GiB of resident memory (the
largest was 8.5 GiB; the macOS footprint figure of the RV15 streaming runs reached 19.7 GiB, see RV15).

**Checks after the last change.** Run after the ruling, when every file but this section, the notes and the command
log was final: `195 passed in 1.67s` (pytest) and `232/232 passed | 0 failed | 0 errors`
(`reproduce/validate.py`). They are the same as before the first change (`195 passed in 2.28s`, `232/232`) and as
at the first close of the session, before the ruling (`195 passed in 1.80s`, `232/232`).
`md5sum -c reproduce/MANUSCRIPT_MD5`: 3 of 3 OK. `git diff 6ef2ed1` outside `analysis/redteam/revision/`: no file
changed; within it, `PLAN.md` has 94 insertions (the brief 6 block, 80; amendment 1, 14) and no deletion. No
script and no JSON changed after the ruling. Two further checks of this file against its sources: the 127 table
rows rebuilt from the three JSON files are all found in it, and its 74 quoted lines are all lines of `PLAN.md`.

**Commits on `plosone-revision`** (local; no push, no tag, no rebase):

| Commit | Content |
|---|---|
| `93820d5` | `PLAN.md` with the brief 6 block, alone, before any script |
| `53c4804` | RV14: script, JSON, results section |
| `a83f38c` | RV16: script, JSON, results section, recorded as stopped |
| `5bc4a54` | RV15: script, JSON, results section |
| `94e48ac` | `IMPLEMENTATION_NOTES_brief6.md`, `COMMANDS_brief6.log`, this section as it stood with RV16 stopped, and one figure of the RV14 verdict line corrected in the third decimal (C after rotation at k = 5 is 0.227, i.e. 0.2275 in the tables; `53c4804` printed 0.228) |
| `8543951` | `PLAN.md` with amendment 1 to RV16, alone |
| `7bb53d6` | RV16: its results section completed with the amendment and the verdict; no script or JSON changed |
| the commit that adds these lines | this section, `IMPLEMENTATION_NOTES_brief6.md` and `COMMANDS_brief6.log`, brought up to date after the ruling |
