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
