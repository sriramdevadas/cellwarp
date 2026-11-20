# RESULTS_brief6.md: RV14 to RV16

Paper PONE-D-26-42571, revision. Branch `plosone-revision`.
The reading rules are in `PLAN.md` (the block dated 2026-11-20, "Brief 6"), committed alone as `93820d5` before any
script here existed. Each section below quotes its rule from `PLAN.md`, gives the gate result and the numbers, and
ends with one verdict line that names the branch of each rule.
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

**RV14: gate passed (the unadjusted statistics on all 35 types are bit-for-bit RV4's). Orientation claim: first branch, it stays as written (k = 5 before / after: A 0.454 / 0.219, B 0.475 / 0.235, C 0.442 / 0.228, every p at the floor 1.0e-04). Ribosomal caveat: second branch, the adjustment does not remove it (25 unadjusted; 23 under A, 13 under B, 20 under C; neither A nor C is below 18). k = 1: the existing caveat stays (after rotation p = 0.99, 0.96 and 0.96 under A, B and C). Spearman between unadjusted and adjusted per-type S at k = 5: 0.92 / 0.84 (A), 0.93 / 0.85 (B), 0.89 / 0.84 (C).**

---

## RV16: is the ordering of types shared with a same-species baseline?

Script `rv16_same_species_baseline.py`, output `rv16_same_species_baseline.json`. Tracked centroid tables and the
Mouse Cell Atlas arm RV9 rebuilt; no network. Run time 123 s, peak memory 0.6 GiB.

**RV16 is stopped at stop point 4 of the brief: the reading rule gives two answers. Both are set out below and no
branch is named.**

### Rule (quoted from PLAN.md)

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

### Why the rule gives two answers

`divergences()` standardizes each gene over the centroids it is handed (`pearson_dist_genestd`) and centres each
arm on the types it is handed (`pearson_dist_specificity`). For these two measures the per-type distance of the
primary pair therefore depends on which types are passed in. PLAN.md does not say which, and the two available
readings give different branches on the rule's measure.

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

| Step 1 taken | Human: CellHint against the pooled human arm | Mouse: Sun2023 against PanSci | Fisher interval excludes zero | Branch this reading would give |
|---|---|---|---|---|
| once, on the 35 types | **+0.596** [+0.060, +0.865] {+0.092, +0.878} | **+0.244** [−0.360, +0.704] {−0.407, +0.808} | human yes (ρ > 0); mouse no | first |
| recomputed on the 14 common types | **+0.288** [−0.319, +0.727] {−0.385, +0.718} | **+0.429** [−0.167, +0.795] {−0.219, +0.911} | human no; mouse no | second |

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

**RV16: stopped at stop point 4 (a rule gives two answers). On gene-standardized correlation, n = 14 in each species: with step 1 taken once on the 35 types, human ρ = +0.596 [+0.060, +0.865] and mouse ρ = +0.244 [−0.360, +0.704], which is the first branch; with step 1 recomputed on the 14 common types, as the 1b script does, human ρ = +0.288 [−0.319, +0.727] and mouse ρ = +0.429 [−0.167, +0.795], which is the second branch. No branch is named; the adviser rules.**

---
