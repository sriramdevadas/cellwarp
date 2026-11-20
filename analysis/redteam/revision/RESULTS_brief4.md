# RESULTS_brief4.md: RV5 to RV7

Paper PONE-D-26-42571, revision. Branch `plosone-revision`. The reading rules are in `PLAN.md`. The brief 4 block was
committed alone as `11b1ca7` before any script here existed. Amendment 1 to RV5 was committed alone as `4e783e3`, after
the RV5 numbers were seen and before RV6 or RV7 ran. Each section below quotes its rule from `PLAN.md`, gives the
numbers, and ends with one verdict line. Every number is in the JSON named in the section; nothing here is manuscript
text.

Before the first change: `195 passed in 1.99s` (pytest) and `232/232 passed | 0 failed | 0 errors`
(`reproduce/validate.py`). The same two checks after the last change are at the end of this file.

---

## RV5: integer counts recovered from the basal-ganglia matrix (a gate)

Script `rv5_bg_counts_recovery.py`, output `rv5_bg_counts_recovery.json`. The basal-ganglia repository was only read.

### Gate (quoted from PLAN.md)

As registered (`11b1ca7`):

> Gate (fixed). Pass if all four hold:
> (i)   in at least 99.99% of nuclei every stored value inverts to within 0.001 of an integer >= 1;
> (ii)  in those nuclei a x (sum of k) is within 0.1% of 1,000,000;
> (iii) the recovered total and the metadata umi_count have Spearman rho >= 0.99 in human and in
>       macaque;
> (iv)  the forward transform applied to the recovered counts reproduces the stored values to
>       within 1e-4 in a random sample of 10,000 nuclei (seed 42).
> - Pass: the counts are used for everything below. Nuclei that fail (i) or (ii) are dropped and
>   reported by species and type.
> - Fail: stop and report.

Amendment 1 (`4e783e3`):

> Condition (i) is replaced by two conditions that test what the gate is for, exact recovery:
> (i-a) in every nucleus, every stored value inverts to a number less than 0.25 from the nearest
>       integer >= 1, so that rounding is never ambiguous;
> (i-b) the forward transform applied to the recovered integer counts reproduces every stored value
>       of the file exactly (bit for bit in float32), over all nuclei and not a sample.
> Conditions (ii), (iii) and (iv) stand as registered.

### What ran, in order

1. Every RV5 stage ran under the gate as registered: provenance, the recovery pass, the gate, the mirror, the build
   check. Condition (i) passed under one reading and failed under another (below). The session stopped there. RV6 and
   RV7 were not run.
2. The adviser replaced condition (i) by amendment 1.
3. After the amendment two things ran: a new read-back check of the counts file (stage `verify`), and the gate stage
   again, with the amended conditions added. The recovery pass, the counts file, the mirror and the build check are the
   ones made before the amendment. None was rerun, and the amendment drops no nucleus, so none needed to be.

### Step 1. Provenance of the matrix

| | |
|---|---|
| File | `~/cellwarp_plans/cellwarp-basal-ganglia/analysis/hmba_data/aligned_log2_20250630.h5ad` (git-ignored there; modified 2025-10-22) |
| Size | 15,810,211,358 bytes |
| sha256 | `5345d7003a8dc8d10eef2bd47769a363599fca02b48f5ddb19674c2adb6af35e` |
| md5 | `f59d4120ddd157ba0ca002c553e28d36` |
| Layout | 1,896,133 nuclei × 16,630 genes; CSR, float32, 6,659,444,242 stored values; no layers, no `raw`, empty `uns` |

- **Does the repository record a source and a checksum? Yes, both.** `README.md` (lines 143 to 151) and
  `DEPOSIT_DATA_MANIFEST.md` (lines 17 to 27) give the source as dataset HMBA-BG, component
  `HMBA-10XMultiome-BG-Aligned`, taxonomy `HMBA-BG-taxonomy-CCN20250428`, version 20250630, bucket
  `s3://allen-brain-cell-atlas/`, and give the size (15810211358 bytes) and the md5. No sha256 is recorded. Both files
  say that how the file was retrieved was not recorded.
- **Does the file match? Yes.** Size and md5 are equal to the recorded ones.
- **Does the same release offer a counts file? Files on disk do not settle it.**
  - The basal-ganglia repository names only the log2 file. 84 text files were searched: its tracked text files, the
    working notes beside it, and the Gate 2 and Gate 3 feasibility and implementation notes. None of the repository's
    files or notes mentions a raw or counts file.
  - One of the 84 says there is one: `analysis/redteam/gate2/FEASIBILITY.md`, lines 115 to 116, written at Gate 2's
    Step 0 on 2026-09-18: "If raw counts are wanted, the same release has `HMBA-10xMultiome-BG-Aligned-raw.h5ad`,
    17.16 GB, in the public bucket `s3://allen-brain-cell-atlas`. It was not downloaded."
  - The bucket listing behind that sentence was not saved, so it cannot be checked without a network read. None was
    made.

### Step 2. The recovery

Per nucleus, as PLAN.md specifies: w = 2^x − 1; the two lowest distinct stored values are taken as counts 1 and 2 and
give `a`; k = expm1(w/S)/a for every stored value, with S = w₁/ln(1 + a); counts = round(k). One streaming pass.

| | |
|---|---|
| Nuclei, stored values | 1,896,133; 6,659,444,242 |
| Nuclei with fewer than two distinct levels | **0** |
| Nuclei whose two lowest levels give no `a` | 0 |
| Smallest and largest recovered count | 1; 5,560 |
| Largest count in a nucleus, median | 140 |
| Sum of all recovered counts | 28,111,261,081 |
| Share of stored values that are a count of 1, 2, 3 | 46.7%, 18.8%, 9.8% |
| `a` (CPM of one count), min / median / max | 10.7 / 98.3 / 817.7 |

- **Treatment of nuclei with fewer than two levels.** `a` cannot be solved for them, so the script counts them as
  failing condition (i), writes their counts as 0 and leaves them out of the mirror. There are none.
- **The vectorized inversion against brief 3's.** On 600 nuclei (200 per species) the counts equal those of the
  per-nucleus `brentq` inversion that `LOOKUPS_brief3.md` L3(b) used: 0 of 2,005,860 values differ, and `a` agrees to
  1.5e-07.

### The gate as amended

| Condition | Result | Holds |
|---|---|---|
| (i-a) every value less than 0.25 from an integer ≥ 1, in every nucleus | 1,896,133 of 1,896,133 nuclei. Largest deviation anywhere **0.053** (in a nucleus whose largest count is 5,417). Smallest recovered integer 1 | yes |
| (i-b) forward transform reproduces every stored value bit for bit, all nuclei | **0 of 6,659,444,242** values differ. Checked twice: during recovery, and again by reading the finished counts file back in full | yes |
| (ii) a × Σk within 0.1% of 1,000,000 | 999,957.4 to 1,000,042.6 over all nuclei (largest distance 0.0043%). 0 nuclei fail | yes |
| (iii) Spearman of recovered total against `umi_count` ≥ 0.99 | Human **0.99976** (1,034,819 nuclei); macaque **0.99985** (548,281) | yes |
| (iv) forward transform within 1e-4 on 10,000 nuclei (seed 42) | Largest error **4.8e-07** over 35,077,866 values (5,563 human, 2,825 macaque, 1,612 marmoset nuclei) | yes |

- **Nuclei dropped: 0.** No nucleus fails (i-a), (i-b) or (ii), so there is nothing to report by species and type.
- (iii) cannot be computed for marmoset: `umi_count` is empty for all 313,033 marmoset nuclei.
- Context for (iii): the recovered total is the share of UMIs that fall in the 16,630 aligned genes. Its ratio to
  `umi_count` has median 0.864 in human and 0.921 in macaque, and no nucleus has a recovered total above its
  `umi_count` (0 of 1,583,100).
- Context for (i-b): the largest difference before the cast to float32 is 4.77e-07, half the spacing of float32
  values between 8 and 16 (9.54e-07).

### Condition (i) as registered: the two readings

Reported as the ruling asks. Neither is the gate now.

| Reading of "within 0.001 of an integer" | Nuclei passing | Would (i) hold at 99.99%? |
|---|---|---|
| Relative, \|k − n\| / n ≤ 0.001 (the measure L3(b) reported) | 1,896,133 of 1,896,133 (100%); largest 3.3e-05 | yes |
| Absolute, \|k − n\| ≤ 0.001 | 1,119,193 of 1,896,133 (**59.03%**); largest 0.053 | no |

Nuclei failing the absolute reading: 776,940 (human 456,858; macaque 224,008; marmoset 96,074). Conditions (ii) to
(iv) hold under either reading.

**Why the absolute reading fails: float32, not the counts.**

- The stored values are float32. Near the values held here, two adjacent float32 numbers are 9.5e-07 apart. Moving a
  stored value by half that spacing moves the inverted count by more as the count grows: at the median `a` it is
  0.001 at a count of about 295.
- `a` itself is solved from two float32 values, which adds an error that grows in proportion to the count.
- So the deviation tracks the size of the count, not the integer model:

| Recovered count | Stored values | Of them more than 0.001 from an integer |
|---|---:|---:|
| 1 | 3,108,336,299 | 0 |
| 2 to 9 | 3,031,157,490 | 0 |
| 10 to 49 | 465,639,119 | 329 |
| 50 to 99 | 36,770,346 | 279,596 |
| 100 to 299 | 15,846,217 | 2,376,819 |
| 300 to 999 | 1,657,695 | 1,038,420 |
| 1,000 and above | 37,076 | 32,810 |

  The smallest count with a deviation above 0.001 is 42. In all, 3,727,974 values (0.056%) are above 0.001, 6,573 are
  above 0.01 and none is above 0.1.
- With `a` taken exactly from the counts (10⁶/Σk) instead of from two levels, 1,712,004 nuclei (90.29%) pass the
  absolute reading, still short of 99.99%. What remains is the rounding of single stored values:

| Largest count in the nucleus | Nuclei | Pass, `a` from two levels | Pass, `a` from the counts |
|---|---:|---:|---:|
| below 42 | 215,816 | 215,816 | 215,816 |
| 42 to 99 | 506,148 | 446,070 | 506,148 |
| 100 to 299 | 753,410 | 389,159 | 753,400 |
| 300 to 999 | 390,700 | 67,916 | 235,677 |
| 1,000 and above | 30,059 | 232 | 963 |

- Rounding is never in doubt. Re-inverting every value with `a` taken from the counts changes no rounded count (0 of
  6,659,444,242).

### Total counts and genes detected, by species

Over the 16,630 aligned genes. Genes detected is the number of stored non-zeros.

| | Nuclei | Min | 5% | 25% | Median | 75% | 95% | Max | Mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Human, total count | 1,034,819 | 1,316 | 2,449 | 5,082 | 10,772 | 24,022 | 51,481 | 89,923 | 16,998 |
| Macaque, total count | 548,281 | 1,223 | 2,400 | 4,575 | 10,498 | 17,965 | 32,370 | 93,443 | 13,003 |
| Marmoset, total count | 313,033 | 1,703 | 2,122 | 3,593 | 7,941 | 15,228 | 28,382 | 92,099 | 10,835 |
| All, total count | 1,896,133 | 1,223 | 2,342 | 4,637 | 10,170 | 20,050 | 43,930 | 93,443 | 14,826 |
| Human, genes detected | 1,034,819 | 853 | 1,378 | 2,190 | 3,436 | 5,191 | 6,649 | 9,541 | 3,720 |
| Macaque, genes detected | 548,281 | 889 | 1,298 | 2,019 | 3,341 | 4,418 | 5,748 | 9,189 | 3,344 |
| Marmoset, genes detected | 313,033 | 857 | 1,160 | 1,723 | 3,027 | 4,291 | 5,634 | 9,414 | 3,120 |
| All, genes detected | 1,896,133 | 853 | 1,297 | 2,065 | 3,338 | 4,772 | 6,396 | 9,541 | 3,512 |

Medians per species and type (174 rows) are in the JSON (`gate.per_species_and_type`).

### Step 3. Outputs under `data/revision/`

**The counts file**, `data/revision/rv5/aligned_counts_20250630.h5ad` (14,117,004,666 bytes).

- X is int32 with the same rows, columns and sparsity structure as the source. The column indices are byte-identical
  to the deposit's in all 332,973 stored chunks, and the row pointers are equal.
- `obs` keeps the source's five columns and adds `total_count`, `n_genes_detected`, `cpm_of_one_count` (`a`),
  `a_times_total_count`, `max_abs_dev_from_integer` and `max_rel_dev_from_integer`.
- It opens with anndata. On read-back, `total_count` equals the row sum and `n_genes_detected` equals the stored
  non-zeros in every nucleus.

**The mirror**, `data/revision/bg_mirror_counts_log1p/`, in the layout Gate 3's R3 used.

- `analysis/hmba_data/aligned_log2_20250630.h5ad` holds log1p CP10K of the recovered counts (21,157,363,403 bytes,
  sha256 `4093548c…770be9d7`). **The file name still says log2**: it is the deposit's name, kept so that the unmodified
  scripts find the file.
- The values were built block by block with the primary pipeline's two calls, `scanpy.pp.normalize_total(target_sum=10_000)`
  and `scanpy.pp.log1p` (scanpy 1.12), on float32 counts.
  - Against ln(1 + 10⁴·k/Σk) computed in float64 the largest difference is 3.4e-07.
  - Row sums of expm1 are 9,999.9987 to 10,000.0013. Values run from 0.102 to 7.973.
- All 1,896,133 nuclei are in it. Its row pointers and column indices are byte-identical to the deposit's.
- `pseudobulk_recon.npz` and `pseudobulk.npz` hold the per-(donor, group) sums of those values in the deposit's schema.
  The nuclei per (donor, group) equal the deposit's. The same sums in float64 are in
  `data/revision/rv5/pseudobulk_counts_log1p.npz`, for RV7.
- The 16 scripts under `analysis/bg/` are byte-identical to the deposit's and to the ones R3 ran (sha256).

**Build check (an addition; no gate reads it).** The deposit's own `build_pseudobulk.py`, a byte-identical copy, was
run on the mirror's h5ad in a separate tree. Its sums are identical to the mirror's as float32 (largest difference
0.0), with the same 1,896,133 nuclei per (donor, group).

### Wall time and peak memory

Each stage ran under `/usr/bin/time -l`.

| Stage | When | Wall time | Maximum resident set size |
|---|---|---:|---:|
| provenance (two hashes of 15.8 GB) | before the amendment | 22.8 s | 0.14 GiB |
| recover (the streaming pass) | before | 382.2 s | 7.40 GiB |
| gate, registered conditions | before | 13.3 s | 2.53 GiB |
| mirror | before | 258.9 s | 6.86 GiB |
| build check | before | 144.9 s | 6.86 GiB |
| verify (full read-back) | after | 147.6 s | 9.04 GiB |
| gate, rerun with the amended conditions | after | 16.0 s | 1.90 GiB |

The five stages before the amendment took 13 min 43 s end to end. macOS's separate "peak memory footprint" figure was
12.0 GB for the recovery pass and 11.7 GB for the mirror.

### Verdict

**RV5: the gate as amended passes. (i-a) holds in all 1,896,133 nuclei (largest deviation 0.053); (i-b) holds for all 6,659,444,242 stored values; (ii) holds in every nucleus (within 0.0043%); (iii) Spearman 0.99976 human, 0.99985 macaque; (iv) largest error 4.8e-07. No nucleus is dropped. Pass branch: the recovered counts are used for RV6 and RV7.**

---

## RV6: every quoted basal-ganglia number, in log1p CP10K of the recovered counts

Script `rv6_bg_quoted_numbers.py`, output `rv6_bg_quoted_numbers.json`. Per-step logs: `rv6_logs/` (26 step logs
and the driver's log).

### Rule (quoted from PLAN.md)

> Design. Repeat R3 exactly (analysis/redteam/gate3/RESULTS_gate3.md, "R3: every quoted
> basal-ganglia number", items 1 to 18): same scripts, same mirror method, same seeds, same
> permutation counts, with the RV5 log1p CP10K mirror as input. Report each item in three columns:
> the matrix as distributed; the Gate 3 mirror; the recovered counts.
>
> Reading rules (fixed).
> - General. For every item, the value under log1p CP10K of the recovered counts is the value the
>   manuscript reports. A statement of the form "in all N", "in every", "never" or "none" is kept
>   only if it holds exactly under that normalization; otherwise the manuscript gives the count
>   obtained. No statement is kept on the strength of the other two columns.
> - The replication sentence (abstract: "The decomposition replicates across three primate pairs";
>   Results: "The two-layer structure replicates in all three"). A pair replicates if, under the
>   unscaled weighting at k = 5, the post-rotation statistic exceeds its permutation null at
>   p < 0.05 and the rotation lowers the statistic (post below pre). This is the form of the primary
>   test (S13 row T30). All three pairs replicate: the sentence stays. Exactly two: it says two of
>   three and names the third. Fewer: it is removed from the abstract and the Results report what
>   was found.
> - "At every subspace dimension tested", "under both weightings", "all p < 10^-4". Restated as
>   counts over the 18 post-rotation tests and the 36 cells, whatever they are; the p printed is the
>   largest among the tests the sentence covers.
> - Where an item's verdict under the recovered counts differs from its verdict on the matrix as
>   distributed, Methods say so in one sentence that names the item.

### What ran

- **Same scripts.** The 16 scripts in the mirror are byte-identical to the deposit's and to the ones R3 ran. The R3
  driver (`gate3/r3_transform_policy.py`) was imported unchanged and its run sequence called as it stands; only the
  mirror and log locations were pointed at the new tree. Seeds and permutation counts are the scripts' own (42;
  10,000).
- **Same environment** as Gate 3: `pip freeze` equals `gate1/env.txt` in every package (the repository's own
  editable install apart).
- **All 26 steps exited 0.** 31 min 53 s in all (the five covariance passes take 204 to 340 s each). Largest resident
  memory of any step: 7.3 GiB.
- **Stop point 3 not reached.** The retained types are the deposit's: 55, 52 and 52, the same names. No nucleus was
  dropped, so the nuclei per type are the deposit's as well.
- **The collector is R3's own.** Applied to the deposit and to the Gate 3 mirror it reproduces Gate 3's JSON exactly,
  block for block.
- **One cell is new in the first column.** The deposit does not hold the output of `block1_w1a.py` (the restricted
  half of item 17), and Gate 3 quoted the paper for it. Here it is computed on the matrix as distributed, in a second
  mirror whose data files are links to the deposit's. The same mirror reproduces the deposit's Layer 1 result exactly
  (largest difference 0).

### The three columns

- **matrix as distributed**: the deposit's own results, computed on the stored values (log2 of one plus a rescaled
  ln(1 + CPM)).
- **Gate 3 mirror**: Gate 3's R3, computed on ln(1 + (2^x − 1)/100) of the stored values.
- **recovered counts**: log1p CP10K of the integer counts recovered in RV5. This is the column the reading rules
  apply to.

Each cell ends with whether the statement holds as the paper words it. A value statement "holds" when the value
rounds to the quoted one. **Bold with "(changed)"** marks a cell whose verdict differs from the first column's.
p is printed as 1.0e-04 where it is the permutation floor, 1/10,001 = 9.999e-05.

| Item | Statement | Quoted in the paper | Matrix as distributed | Gate 3 mirror | Recovered counts, log1p CP10K |
|---|---|---|---|---|---|
| 1 | 1 | the decomposition replicates across three primate pairs / in all three | 3 of 3 pairs; Human-Macaque S 0.736 to 0.519, null 0.368, p 1.0e-04; Human-Marmoset S 0.687 to 0.431, null 0.356, p 1.0e-04; Macaque-Marmoset S 0.702 to 0.497, null 0.389, p 1.0e-04 [holds] | 3 of 3 pairs; Human-Macaque S 0.693 to 0.432, null 0.291, p 1.0e-04; Human-Marmoset S 0.678 to 0.375, null 0.298, p 1.0e-04; Macaque-Marmoset S 0.678 to 0.429, null 0.327, p 1.0e-04 [holds] | 3 of 3 pairs; Human-Macaque S 0.673 to 0.496, null 0.278, p 1.0e-04; Human-Marmoset S 0.646 to 0.384, null 0.267, p 1.0e-04; Macaque-Marmoset S 0.593 to 0.427, null 0.283, p 1.0e-04 [holds] |
| 2 | 2 | 52 to 55 matched cell types | 55/52/52 [holds] | 55/52/52 [holds] | 55/52/52 [holds] |
| 3 | 3 | per-type counts 108 to 145,491; macaque-marmoset 110 to 83,269 | 108 to 145,491; 110 to 83,269 [holds] | 108 to 145,491; 110 to 83,269 [holds] | 108 to 145,491; 110 to 83,269 [holds] |
| 4 | 4a | in every pair, at every k, the rotation compresses the covariance axis (post below pre) | 18 of 18 [holds] | 18 of 18 [holds] | 18 of 18 [holds] |
| 4 | 4b | each post-rotation statistic beyond its permutation null | 18 of 18 above null at p < 0.05; 18 of 18 at the floor; largest p 1.0e-04 [holds] | 18 of 18 above null at p < 0.05; 18 of 18 at the floor; largest p 1.0e-04 [holds] | 18 of 18 above null at p < 0.05; 18 of 18 at the floor; largest p 1.0e-04 [holds] |
| 4 | 4c | all p < 10⁻⁴ (36 cells: 3 pairs x 2 weightings x 3 k x pre and post) | 36 of 36 with p < 1e-4; 36 of 36 with p < 0.05; largest p 1.0e-04 [holds] | 36 of 36 with p < 1e-4; 36 of 36 with p < 0.05; largest p 1.0e-04 [holds] | 36 of 36 with p < 1e-4; 36 of 36 with p < 0.05; largest p 1.0e-04 [holds] |
| 5 | 5 | six M. mulatta donors (382,079 nuclei), two M. nemestrina donors (166,202 nuclei, 30.3%) | 6 donors, 382,079; 2 donors, 166,202 (30.3%) [holds] | 6 donors, 382,079; 2 donors, 166,202 (30.3%) [holds] | 6 donors, 382,079; 2 donors, 166,202 (30.3%) [holds] |
| 6 | 6a | the restriction reproduces the compression at every k under both weightings, post above its null | 12 of 12 compressed; 12 of 12 above null [holds] | 12 of 12 compressed; 12 of 12 above null [holds] | 12 of 12 compressed; 12 of 12 above null [holds] |
| 6 | 6b | every permutation p at its floor (24 cells: 2 pairs x 2 weightings x 3 k x pre and post) | 24 of 24 at the floor; largest p 1.0e-04 [holds] | 24 of 24 at the floor; largest p 1.0e-04 [holds] | 24 of 24 at the floor; largest p 1.0e-04 [holds] |
| 6 | 6c | compression marginally stronger under restriction in eleven of twelve comparisons | 11 of 12 [holds] | **10 of 12 [does not hold]** (changed) | **9 of 12 [does not hold]** (changed) |
| 7 | 7 | under unscaled weighting the rank-1 CPC1 driver was never a canonical identity marker (fractions 0) | 0/55, 0/52, 0/52 [holds] | **1/55, 3/52, 1/52 [does not hold]** (changed) | **1/55, 2/52, 2/52 [does not hold]** (changed) |
| 8 | 8a | standardized: 18 of 55, 7 of 52, 5 of 52 | 18/55, 7/52, 5/52 [holds] | **7/55, 7/52, 5/52 [does not hold]** (changed) | **11/55, 9/52, 8/52 [does not hold]** (changed) |
| 8 | 8b | a minority in every pair | 18/55, 7/52, 5/52 [holds] | 7/55, 7/52, 5/52 [holds] | 11/55, 9/52, 8/52 [holds] |
| 9 | 9a | restriction raises these fractions to 25 of 54 and 8 of 51 | 25/54, 8/51 [holds] | **29/54, 5/51 [does not hold]** (changed) | **24/54, 10/51 [does not hold]** (changed) |
| 9 | 9b | the fractions rise under restriction (in each of the two pairs) | rises in 2 of 2 [holds] | rises in 2 of 2 [holds] | rises in 2 of 2 [holds] |
| 9 | 9c | the retained subspace dimension under standardization falls by one in each pair | Human-Macaque W2 -1, W0 +0; Macaque-Marmoset W2 -1, W0 +0 [holds] | **Human-Macaque W2 +0, W0 +0; Macaque-Marmoset W2 -1, W0 -1 [does not hold]** (changed) | **Human-Macaque W2 +0, W0 +0; Macaque-Marmoset W2 -1, W0 -1 [does not hold]** (changed) |
| 9 | 9d | one type falls below the 100-cell threshold, leaving 54 and 51 matched types | 54 and 51 [holds] | 54 and 51 [holds] | 54 and 51 [holds] |
| 10 | 10 | every name resolves (55/55, 52/52, 52/52); strict 24, 20, 20; permissive 50, 48, 48 | 3 of 3 pairs resolve fully; strict 24/20/20; permissive 50/48/48 [holds] | 3 of 3 pairs resolve fully; strict 24/20/20; permissive 50/48/48 [holds] | 3 of 3 pairs resolve fully; strict 24/20/20; permissive 50/48/48 [holds] |
| 11 | 11a | above a permutation null built on the restricted subset in all 36 cells, each at the floor | 36 of 36 above; 36 of 36 at the floor [holds] | **36 of 36 above; 35 of 36 at the floor [does not hold]** (changed) | 36 of 36 above; 36 of 36 at the floor [holds] |
| 11 | 11b | in 34 of those 36 the margin is wider under restriction; the two exceptions narrow by 0.003 and 0.004 | 34 of 36; exceptions -0.004, -0.003 [holds] | **28 of 36; exceptions -0.017, -0.011, -0.008, -0.007, -0.004, -0.001, -0.001, -0.001 [does not hold]** (changed) | **17 of 36; exceptions -0.035, -0.028, -0.027, -0.025, -0.023, -0.021, -0.018, -0.017, -0.015, -0.014, -0.014, -0.013, -0.012, -0.008, -0.005, -0.004, -0.003, -0.002, -0.001 [does not hold]** (changed) |
| 12 | 12a | at k = 5 the restriction raises S in 11 of 12 | 11 of 12 [holds] | **7 of 12 [does not hold]** (changed) | **7 of 12 [does not hold]** (changed) |
| 12 | 12b | at k = 1 it lowers S in 11 of 12 | 11 of 12 [holds] | 11 of 12 [holds] | **3 of 12 [does not hold]** (changed) |
| 12 | 12c | non-corroborated types carry higher S at k = 1 in 11 of 12 | 11 of 12 [holds] | 11 of 12 [holds] | **3 of 12 [does not hold]** (changed) |
| 12 | 12d | corroborated types carry higher S at k = 5 in 11 of 12 | 11 of 12 [holds] | **7 of 12 [does not hold]** (changed) | **7 of 12 [does not hold]** (changed) |
| 12 | 12e | largest shift 0.16 of a margin at k ≥ 3 and 0.25 at k = 1 | 0.16 (k ≥ 3); 0.25 (k = 1) [holds] | **0.23 (k ≥ 3); 0.43 (k = 1) [does not hold]** (changed) | **0.23 (k ≥ 3); 0.62 (k = 1) [does not hold]** (changed) |
| 13 | 13a | post-rotation S shifts by at most 0.06 (mostly ≤ 0.02) | max 0.064; 67% ≤ 0.02 [holds] | max 0.023; 93% ≤ 0.02 [holds] | **max 0.069; 59% ≤ 0.02 [does not hold]** (changed) |
| 13 | 13b | continues to clear its null at p < 10⁻⁴ wherever the un-residualized statistic did | clears [holds] | clears [holds] | clears [holds] |
| 13 | 13c | the loading-length correlation collapses from about 0.24-0.33 to about 0.05-0.11, confirming the direction was removed | 0.237-0.334 to 0.051-0.108; falls in 12 of 12 [holds] | **0.145-0.200 to 0.132-0.233; falls in 4 of 12 [does not hold]** (changed) | **0.153-0.255 to 0.152-0.236; falls in 8 of 12 [does not hold]** (changed) |
| 14 | 14 | 42/55, 37/52, 39/52 types have ≥ 500 cells in both species | 42, 37, 39 [holds] | 42, 37, 39 [holds] | 42, 37, 39 [holds] |
| 15 | 15 | restricting to those types leaves the compression and its significance unchanged in all three pairs and both weightings (k = 5: post below pre, all p < 10⁻⁴) | 6 of 6; largest p 1.0e-04 [holds] | 6 of 6; largest p 1.0e-04 [holds] | 6 of 6; largest p 1.0e-04 [holds] |
| 16 | 16a | k = 1 carries the smallest margin in all twelve pair, weighting and rotation-arm combinations | 11 of 12 [does not hold] | 9 of 12 [does not hold] | 6 of 12 [does not hold] |
| 16 | 16b | the smallest of them 0.014 (Human-Marmoset, unscaled, post-rotation) against a largest of 0.316 | 0.0137 (Human-Marmoset, unscaled, post); largest 0.316 [holds] | **0.0174 (Human-Marmoset, unscaled, post); largest 0.317 [does not hold]** (changed) | **0.0891 (Macaque-Marmoset, standardized, post); largest 0.427 [does not hold]** (changed) |
| 16 | 16c | retained joint-PCA dimension p (S14 Table) | W0 37/40/39; W2 48/49/47 [holds] | **W0 43/45/44; W2 49/51/49 [does not hold]** (changed) | **W0 46/49/48; W2 49/51/49 [does not hold]** (changed) |
| 17 | 17a | Layer 1 obs/null 0.360 pooled against 0.361 restricted | 0.360 pooled; 0.361 restricted [holds] | **0.232 pooled; 0.232 restricted [does not hold]** (changed) | **0.160 pooled; 0.159 restricted [does not hold]** (changed) |
| 17 | 17b | the retained dimension unchanged at 37 | 37 pooled; 37 restricted [holds] | **43 pooled; 43 restricted [does not hold]** (changed) | **46 pooled; 46 restricted [does not hold]** (changed) |
| 17 | 17b2 | the retained dimension unchanged (under restriction) | 37 pooled; 37 restricted [holds] | 43 pooled; 43 restricted [holds] | 46 pooled; 46 restricted [holds] |
| 17 | 17c | the same type most divergent | SN SOX6 Dopa; SN SOX6 Dopa [holds] | SN SOX6 Dopa; SN SOX6 Dopa [holds] | Monocyte; Monocyte [holds] |
| 17 | 17d | ranking Spearman 0.883 | 0.883 [holds] | **0.940 [does not hold]** (changed) | **0.949 [does not hold]** (changed) |
| 18 | 18a | pooled Spearman rho about 0.34 (canonical transcript length) and about 0.44 (genomic span) | Human-Macaque 0.341, 0.445; Human-Marmoset 0.332, 0.427; Macaque-Marmoset 0.346, 0.453 [holds] | **Human-Macaque 0.333, 0.436; Human-Marmoset 0.320, 0.410; Macaque-Marmoset 0.307, 0.400 [does not hold]** (changed) | **Human-Macaque 0.413, 0.584; Human-Marmoset 0.399, 0.564; Macaque-Marmoset 0.408, 0.563 [does not hold]** (changed) |
| 18 | 18b | per-type p < 0.05 in every type | 6 of 6 pair-by-measure sets have every type at p < 0.05 [holds] | 6 of 6 pair-by-measure sets have every type at p < 0.05 [holds] | 6 of 6 pair-by-measure sets have every type at p < 0.05 [holds] |
| 18 | 18c | attenuating to rho about 0.24 under per-gene standardization | 0.243 [holds] | **0.169 [does not hold]** (changed) | **0.189 [does not hold]** (changed) |

### The replication sentence

Unscaled weighting, k = 5, recovered counts:

| Pair | S before rotation | S after rotation | Null mean after | p after | Post below pre | Replicates |
|---|---:|---:|---:|---:|---|---|
| Human–Macaque | 0.673 | 0.496 | 0.278 | 9.999e-05 | yes | yes |
| Human–Marmoset | 0.646 | 0.384 | 0.267 | 9.999e-05 | yes | yes |
| Macaque–Marmoset | 0.593 | 0.427 | 0.283 | 9.999e-05 | yes | yes |

**Branch of the replication-sentence rule: all three pairs replicate, so the sentence stays.**

### "At every subspace dimension tested", "under both weightings", "all p < 10⁻⁴", restated as counts

Recovered counts.

| Set of tests | Compressed (post below pre) | Above its null at p < 0.05 | p at the floor | Largest p |
|---|---:|---:|---:|---:|
| The 18 post-rotation tests | 18 of 18 | 18 of 18 | 18 of 18 | 9.999e-05 |
| by weighting: unscaled; standardized | 9 of 9; 9 of 9 | 9 of 9; 9 of 9 | 9 of 9; 9 of 9 | 9.999e-05 |
| by k: 1; 3; 5 | 6 of 6 each | 6 of 6 each | 6 of 6 each | 9.999e-05 |
| The 36 cells (pre and post) | | 36 of 36 | 36 of 36 | 9.999e-05 |

Every p of the 36 is the permutation floor, which is below 10⁻⁴.

### The 36 cells, recovered counts

The values behind S14 Table. Margin is S minus its null mean.

| Pair | Weighting | k | Retained dimension | S pre | Null pre | Margin pre | p pre | S post | Null post | Margin post | p post |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Human–Macaque | unscaled | 1 | 46 | 0.525 | 0.097 | 0.427 | 9.999e-05 | 0.379 | 0.075 | 0.304 | 9.999e-05 |
| Human–Macaque | unscaled | 3 | 46 | 0.637 | 0.338 | 0.298 | 9.999e-05 | 0.459 | 0.242 | 0.217 | 9.999e-05 |
| Human–Macaque | unscaled | 5 | 46 | 0.673 | 0.381 | 0.292 | 9.999e-05 | 0.496 | 0.278 | 0.217 | 9.999e-05 |
| Human–Macaque | standardized | 1 | 49 | 0.571 | 0.224 | 0.348 | 9.999e-05 | 0.384 | 0.173 | 0.210 | 9.999e-05 |
| Human–Macaque | standardized | 3 | 49 | 0.714 | 0.332 | 0.382 | 9.999e-05 | 0.479 | 0.235 | 0.244 | 9.999e-05 |
| Human–Macaque | standardized | 5 | 49 | 0.726 | 0.367 | 0.359 | 9.999e-05 | 0.495 | 0.256 | 0.240 | 9.999e-05 |
| Human–Marmoset | unscaled | 1 | 49 | 0.331 | 0.100 | 0.231 | 9.999e-05 | 0.155 | 0.060 | 0.095 | 9.999e-05 |
| Human–Marmoset | unscaled | 3 | 49 | 0.574 | 0.372 | 0.202 | 9.999e-05 | 0.316 | 0.214 | 0.102 | 9.999e-05 |
| Human–Marmoset | unscaled | 5 | 49 | 0.646 | 0.433 | 0.213 | 9.999e-05 | 0.384 | 0.267 | 0.117 | 9.999e-05 |
| Human–Marmoset | standardized | 1 | 51 | 0.553 | 0.291 | 0.262 | 9.999e-05 | 0.255 | 0.144 | 0.111 | 9.999e-05 |
| Human–Marmoset | standardized | 3 | 51 | 0.650 | 0.406 | 0.244 | 9.999e-05 | 0.361 | 0.246 | 0.115 | 9.999e-05 |
| Human–Marmoset | standardized | 5 | 51 | 0.712 | 0.445 | 0.267 | 9.999e-05 | 0.411 | 0.268 | 0.143 | 9.999e-05 |
| Macaque–Marmoset | unscaled | 1 | 48 | 0.442 | 0.133 | 0.310 | 9.999e-05 | 0.267 | 0.097 | 0.171 | 9.999e-05 |
| Macaque–Marmoset | unscaled | 3 | 48 | 0.555 | 0.333 | 0.222 | 9.999e-05 | 0.399 | 0.261 | 0.138 | 9.999e-05 |
| Macaque–Marmoset | unscaled | 5 | 48 | 0.593 | 0.369 | 0.224 | 9.999e-05 | 0.427 | 0.283 | 0.145 | 9.999e-05 |
| Macaque–Marmoset | standardized | 1 | 49 | 0.367 | 0.188 | 0.179 | 9.999e-05 | 0.219 | 0.130 | 0.089 | 9.999e-05 |
| Macaque–Marmoset | standardized | 3 | 49 | 0.635 | 0.385 | 0.250 | 9.999e-05 | 0.436 | 0.297 | 0.139 | 9.999e-05 |
| Macaque–Marmoset | standardized | 5 | 49 | 0.693 | 0.407 | 0.286 | 9.999e-05 | 0.478 | 0.302 | 0.176 | 9.999e-05 |

### Items whose verdict differs from the matrix as distributed

Ten of the 18 items: **6, 7, 8, 9, 11, 12, 13, 16, 17, 18.** By statement:

| Item | Statement | As distributed | Recovered counts |
|---|---|---|---|
| 6 | marginally stronger under restriction "in eleven of twelve" | 11 of 12 | 9 of 12 |
| 7 | unscaled rank-1 driver "never" a canonical marker | 0/55, 0/52, 0/52 | 1/55, 2/52, 2/52 |
| 8 | standardized fractions 18/55, 7/52, 5/52 | as quoted | 11/55, 9/52, 8/52 (still a minority in every pair) |
| 9 | restricted fractions 25/54 and 8/51 | as quoted | 24/54 and 10/51 (both still rise under restriction) |
| 9 | retained dimension "falls by one in each pair" | −1 in both | Human–Macaque 0; Macaque–Marmoset −1 |
| 11 | margin wider under restriction "in 34 of those 36" | 34 of 36 | 17 of 36; 19 exceptions, the largest −0.035 |
| 12 | at k = 5 the restriction raises S "in 11 of 12" | 11 | 7 |
| 12 | at k = 1 it lowers S "in 11 of 12" | 11 | 3 |
| 12 | non-corroborated types higher at k = 1 "in 11 of 12" | 11 | 3 |
| 12 | corroborated types higher at k = 5 "in 11 of 12" | 11 | 7 |
| 12 | largest shift 0.16 (k ≥ 3) and 0.25 (k = 1) of a margin | as quoted | 0.23 and 0.62 |
| 13 | post-rotation S shifts "by at most 0.06 (mostly ≤ 0.02)" | 0.064; 67% | 0.069; 59% |
| 13 | loading–length correlation "collapses", "direction was removed" | 0.24–0.33 to 0.05–0.11; falls in 12 of 12 | 0.15–0.26 to 0.15–0.24; falls in 8 of 12 |
| 16 | smallest k = 1 margin 0.014 (Human–Marmoset, unscaled, post); largest 0.316 | as quoted | 0.089 (Macaque–Marmoset, standardized, post); largest 0.427 |
| 16 | retained dimensions | unscaled 37/40/39; standardized 48/49/47 | 46/49/48; 49/51/49 |
| 17 | Layer 1 obs/null 0.360 pooled, 0.361 restricted | as quoted | 0.160 and 0.159 |
| 17 | retained dimension "unchanged at 37" | 37 and 37 | 46 and 46 (unchanged, at 46) |
| 17 | ranking Spearman 0.883 | 0.883 | 0.949 |
| 18 | pooled ρ ≈ 0.34 (transcript) and ≈ 0.44 (span) | 0.341, 0.445 | 0.413, 0.584 |
| 18 | ≈ 0.24 under standardization | 0.243 | 0.189 |

Statements that hold under the recovered counts, as they do on the matrix as distributed:

- the replication sentence (item 1);
- compression in 18 of 18, each above its null, every p at the floor (item 4);
- the *M. mulatta* restriction's compression in 12 of 12 and its 24 p-values at the floor (item 6);
- the standardized marker driver a minority in every pair (item 8), and the fractions rising under restriction
  (item 9);
- the restricted statistic above its own null in 36 of 36 cells, each at the floor (item 11);
- the residualized statistic clearing its null wherever the un-residualized one did (item 13);
- the low-n robustness, 6 of 6 (item 15);
- "the same type most divergent" and the retained dimension unchanged under restriction (item 17);
- per-type p < 0.05 in every type (item 18);
- the five invariant items (2, 3, 5, 10, 14), identical in all three columns.

One statement holds in no column: "k = 1 carries the smallest margin in all twelve" (item 16) is 11 of 12 as
distributed, 9 of 12 in the Gate 3 mirror and **6 of 12** under the recovered counts.

### Facts for the adviser (no rule reads them)

1. **The most divergent Layer 1 type changes.** "The same type most divergent" holds, pooled against restricted, in
   every column. But the type is SN SOX6 Dopa as distributed and in the Gate 3 mirror, and **Monocyte** under the
   recovered counts. The Layer 1 per-type ranking under the recovered counts correlates at Spearman 0.545 with the
   deposit's ranking of the same 55 types.
2. **Against the Gate 3 mirror, four verdicts differ:** the "each at the floor" clause of item 11 (35 of 36 in the
   Gate 3 mirror, where Human–Marmoset, unscaled, k = 1, post-rotation has restricted p = 0.0008; 36 of 36 under the
   recovered counts); the two k = 1 statements of item 12 (11 of 12 there, 3 of 12 here); and the 0.06 bound of
   item 13 (0.023 there, 0.069 here). Gate 3's table read item 11 on "above its own null" only.
3. **The margins are no longer smallest at k = 1.** As distributed the k = 1 margins are the small ones (0.014 the
   smallest). Under the recovered counts the largest margin of all 36 cells is at k = 1 (Human–Macaque, unscaled,
   pre-rotation, 0.427).
4. **Item 6 by the two other definitions** Gate 3 recorded (lower S after rotation; lower post/pre ratio) is also
   9 of 12.
5. **Item 13, all rows.** Over every row of the residualization table for the three primate pairs, both length
   parameterizations, the largest shift of post-rotation S is 0.095.

### Verdict

**RV6: no stop point reached; all 26 mirror steps ran and the retained types are 55, 52 and 52. Replication-sentence rule: all three pairs replicate, so the sentence stays. Over the 18 post-rotation tests, 18 are compressed and 18 exceed their null, and all 36 cells have p = 9.999e-05. The verdict under the recovered counts differs from the matrix as distributed in items 6, 7, 8, 9, 11, 12, 13, 16, 17 and 18.**

---

## RV7: harmonized-design concordances for the basal-ganglia arms, on the recovered counts

Script `rv7_bg_harmonized_concordance.py`, output `rv7_bg_harmonized_concordance.json`. Run time 27 s, maximum
resident memory 8.5 GiB.

### Rule (quoted from PLAN.md)

> Design. Recompute G2 and C3 (analysis/redteam/gate2/PLAN.md, "G2" and "C3") for the designs that
> use the basal-ganglia atlas, with centroids built from the RV5 log1p CP10K mirror. Everything else
> as registered. Report the Gate 2 values and the new values side by side, per measure,
> unadjusted and adjusted.
> Before running, establish by content what transform the cortex series (Jorstad) values are in,
> with the checks of LOOKUPS_brief3.md L3(b) (row sums; whether values invert to integer counts).
> If they are not log1p CP10K of counts, do not recompute them here: report it.
>
> Reading rule (fixed). G2's and C3's rules as registered in gate2/PLAN.md, applied to the new
> values. The manuscript reports the new values for the basal-ganglia designs.

G2's rule, from `gate2/PLAN.md`:

> - Procrustes < 0.5 and (genestd ≥ 0.7 or spearman_dist ≥ 0.7) in the
>   matched-depth Jorstad trio and in HMBA → **prediction holds**; the
>   Procrustes instability is not a pooled-atlas artefact.
> - Procrustes ≥ 0.8 in harmonized designs → **the Procrustes instability was
>   a pooled-atlas phenomenon** […]
> - Alignment-free concordance < 0.5 in the matched-depth trio → fine-grained
>   divergence rankings do not resolve even in the best available design […]
> - Mixed → tabulate, no verdict.

C3's rule, from `gate2/PLAN.md`:

> For each metric: adjusted concordance ≥ 0.7 in the rhesus
> trio and HMBA → "reproducible beyond distinctiveness"; a drop of > 0.3 from
> unadjusted → "reproducibility is substantially distinctiveness".

### Step 1. The cortex series: its values are log1p CP10K of counts

Checked on every nucleus of the five files Gate 2 built (`data/redteam_gate2/jorstad/<species>.h5ad`), which are
what G2 and C3 read.

| Species | Nuclei | Stored values | Row sums of expm1(X) | Nuclei where every value is an integer count | Largest relative deviation from an integer | Counts sum to `n_counts_common` |
|---|---:|---:|---|---:|---:|---:|
| Human | 141,782 | 499,539,944 | 9,999.998 to 10,000.001 | 141,782 | 3.5e-07 | 141,782 |
| Chimpanzee | 109,096 | 364,521,097 | 9,999.998 to 10,000.002 | 109,096 | 3.4e-07 | 109,096 |
| Gorilla | 135,568 | 469,599,681 | 9,999.999 to 10,000.001 | 135,568 | 3.5e-07 | 135,568 |
| Rhesus | 89,136 | 271,185,794 | 9,999.999 to 10,000.001 | 89,136 | 3.5e-07 | 89,136 |
| Marmoset | 75,861 | 198,113,001 | 9,999.998 to 10,000.002 | 75,861 | 3.4e-07 | 75,861 |

- **Row sums:** expm1(X) sums to 10,000 in every one of the 551,443 nuclei.
- **Integer counts:** expm1(x) × `n_counts_common` / 10⁴ is an integer for every one of the 1,802,959,517 stored
  values (largest absolute deviation 0.0007, at counts in the thousands). The integers sum to the nucleus's
  `n_counts_common`, the smallest is 1 in every nucleus, and the largest is 5,115.
- This agrees with how the files were made: Gate 2's `prep2_jorstad_nemo.py` read integer UMI matrices from the
  NeMO release and applied `normalize_total(10_000)` and `log1p`.

**So the cortex values are log1p CP10K of counts, and nothing in the cortex series needs recomputing.** Gate 2's
cortex values stand in the rules below.

### Step 2. Check of the code path (an addition; no rule reads it)

The Gate 2 scripts' own functions are called (`comparison`, `design_summary`, `classify`, `adjust`). Run on Gate 2's
sums, this script reproduces Gate 2's basal-ganglia G2 and C3 exactly: 1,923 and 2,823 numeric values, largest
difference 0.

### Step 3. Gate 2 values and new values

Basal-ganglia design: the 50 types the three pairs share, three pairings, each sharing one arm. Design value = median
over the three pairings, as in Gate 2. "Adjusted" is C3's residualization on distinctiveness and cell count.

| Measure | Gate 2, unadjusted | New, unadjusted | Gate 2, adjusted | New, adjusted |
|---|---:|---:|---:|---:|
| Procrustes residual | 0.557 | **0.368** | 0.499 | **0.338** |
| `pearson_dist` | 0.881 | **0.903** | 0.749 | **0.683** |
| `spearman_dist` | 0.867 | **0.861** | 0.632 | **0.597** |
| `euclidean` | 0.796 | **0.889** | 0.656 | **0.673** |
| `pearson_dist_genestd` | 0.931 | **0.961** | 0.728 | **0.787** |
| `pearson_dist_specificity` | 0.886 | **0.876** | 0.749 | **0.647** |

Per pairing, with the new intervals:

| Pairing (shared arm) | Measure | Gate 2 ρ | New ρ | New Fisher 95% | New bootstrap 95% | Gate 2 adjusted | New adjusted | New adjusted Fisher 95% |
|---|---|---:|---:|---|---|---:|---:|---|
| human–macaque vs human–marmoset (human) | Procrustes residual | 0.707 | 0.611 | [0.386, 0.767] | [0.323, 0.798] | 0.669 | 0.611 | [0.378, 0.772] |
| | `pearson_dist` | 0.881 | 0.903 | [0.829, 0.946] | [0.791, 0.961] | 0.750 | 0.683 | [0.478, 0.817] |
| | `spearman_dist` | 0.867 | 0.861 | [0.758, 0.921] | [0.738, 0.933] | 0.632 | 0.597 | [0.358, 0.762] |
| | `euclidean` | 0.831 | 0.889 | [0.806, 0.938] | [0.767, 0.951] | 0.841 | 0.673 | [0.465, 0.811] |
| | `pearson_dist_genestd` | 0.931 | 0.961 | [0.929, 0.978] | [0.913, 0.979] | 0.728 | 0.787 | [0.635, 0.880] |
| | `pearson_dist_specificity` | 0.927 | 0.902 | [0.827, 0.945] | [0.816, 0.951] | 0.830 | 0.762 | [0.596, 0.865] |
| human–macaque vs macaque–marmoset (macaque) | Procrustes residual | 0.547 | 0.128 | [−0.173, 0.407] | [−0.203, 0.430] | 0.400 | 0.025 | [−0.280, 0.326] |
| | `pearson_dist` | 0.754 | 0.864 | [0.764, 0.923] | [0.724, 0.943] | 0.624 | 0.565 | [0.316, 0.741] |
| | `spearman_dist` | 0.831 | 0.822 | [0.696, 0.899] | [0.651, 0.926] | 0.539 | 0.436 | [0.153, 0.653] |
| | `euclidean` | 0.649 | 0.816 | [0.687, 0.895] | [0.654, 0.914] | 0.656 | 0.360 | [0.063, 0.598] |
| | `pearson_dist_genestd` | 0.872 | 0.954 | [0.917, 0.974] | [0.900, 0.974] | 0.681 | 0.750 | [0.579, 0.858] |
| | `pearson_dist_specificity` | 0.838 | 0.820 | [0.694, 0.898] | [0.687, 0.904] | 0.713 | 0.633 | [0.408, 0.786] |
| human–marmoset vs macaque–marmoset (marmoset) | Procrustes residual | 0.557 | 0.368 | [0.083, 0.597] | [0.068, 0.615] | 0.499 | 0.338 | [0.039, 0.582] |
| | `pearson_dist` | 0.886 | 0.949 | [0.908, 0.972] | [0.876, 0.982] | 0.749 | 0.763 | [0.597, 0.866] |
| | `spearman_dist` | 0.930 | 0.933 | [0.881, 0.963] | [0.840, 0.976] | 0.753 | 0.598 | [0.360, 0.763] |
| | `euclidean` | 0.796 | 0.928 | [0.872, 0.960] | [0.836, 0.969] | 0.646 | 0.729 | [0.547, 0.845] |
| | `pearson_dist_genestd` | 0.937 | 0.974 | [0.952, 0.986] | [0.939, 0.985] | 0.758 | 0.880 | [0.787, 0.934] |
| | `pearson_dist_specificity` | 0.886 | 0.876 | [0.785, 0.931] | [0.756, 0.948] | 0.749 | 0.647 | [0.428, 0.795] |

n = 50 types in every cell. The joint-PCA dimension of the three pairs is 44, 46 and 46 (Gate 2: 41, 42, 43).
Bootstrap intervals of the adjusted values, per-type vectors, residuals and covariates are in the JSON.

### The rules applied

The cortex half of each rule is Gate 2's value (step 1); the basal-ganglia half is new.

**G2.** Rhesus trio (Gate 2): Procrustes 0.604, `pearson_dist_genestd` 0.957, `spearman_dist` 0.848. Basal ganglia
(new): Procrustes 0.368, `pearson_dist_genestd` 0.961, `spearman_dist` 0.861.

- "Prediction holds" needs Procrustes < 0.5 in both designs. The basal ganglia now meet their half (0.368; it was
  0.557). The rhesus trio does not (0.604). Not met.
- "Pooled-atlas phenomenon" needs Procrustes ≥ 0.8. Not met.
- The strongest-negative branch needs alignment-free concordance < 0.5 in the trio. Not met.
- **Reading: "Mixed → tabulate, no verdict", the same branch as in Gate 2.**

**C3**, per measure (the rhesus-trio adjusted value is Gate 2's):

| Measure | Adjusted, rhesus trio | Adjusted, basal ganglia: Gate 2 → new | Drop from unadjusted, basal ganglia: Gate 2 → new | Reading, Gate 2 | Reading, new |
|---|---:|---|---|---|---|
| Procrustes residual | 0.457 | 0.499 → 0.338 | 0.058 → 0.030 | neither branch | neither branch |
| `pearson_dist` | 0.923 | 0.749 → **0.683** | 0.131 → 0.221 | reproducible beyond distinctiveness | **neither branch** |
| `spearman_dist` | 0.754 | 0.632 → 0.597 | 0.235 → 0.264 | neither branch | neither branch |
| `euclidean` | 0.753 | 0.656 → 0.673 | 0.140 → 0.216 | neither branch | neither branch |
| `pearson_dist_genestd` | 0.714 | 0.728 → 0.787 | 0.203 → 0.174 | reproducible beyond distinctiveness | reproducible beyond distinctiveness |
| `pearson_dist_specificity` | 0.870 | 0.749 → **0.647** | 0.137 → 0.229 | reproducible beyond distinctiveness | **neither branch** |

- Two readings change: `pearson_dist` and `pearson_dist_specificity` fall below 0.7 after adjustment in the basal
  ganglia, so they leave "reproducible beyond distinctiveness". `pearson_dist_genestd` keeps it.
- No measure reaches "reproducibility is substantially distinctiveness": the largest drop is 0.264.

### Facts for the adviser (no rule reads them)

1. Unadjusted, the five alignment-free measures run from 0.816 to 0.974 across the three pairings (Gate 2: 0.649 to
   0.937).
2. The Procrustes residual's concordance falls most where macaque is the shared arm: 0.547 to 0.128, with an interval
   that includes zero.
3. Measures with the "reproducible beyond distinctiveness" reading: three in Gate 2, one now.

### Verdict

**RV7: the cortex values are log1p CP10K of counts, so only the basal-ganglia design was recomputed. G2: "Mixed → tabulate, no verdict", as in Gate 2 (basal-ganglia Procrustes concordance 0.368, was 0.557; `pearson_dist_genestd` 0.961; `spearman_dist` 0.861). C3: `pearson_dist_genestd` stays "reproducible beyond distinctiveness" (0.787 adjusted); `pearson_dist` (0.683) and `pearson_dist_specificity` (0.647) move to "neither branch"; the other three stay "neither branch".**

---

## Summary, closing checks and commits

| Item | Gate or check | Verdict |
|---|---|---|
| RV5 | gate as amended (amendment 1): passed, all five conditions | Counts recovered exactly: all 6,659,444,242 stored values reproduced bit for bit; no nucleus dropped. Pass branch |
| RV6 | stop point 3 not reached; 26 of 26 mirror steps ran; retained types 55, 52, 52 | Replication sentence: all three pairs replicate, the sentence stays. 18 of 18 post-rotation tests compressed and above their null; 36 of 36 cells at p = 9.999e-05. Verdict differs from the matrix as distributed in items 6, 7, 8, 9, 11, 12, 13, 16, 17, 18 |
| RV7 | cortex values are log1p CP10K of counts; Gate 2's values reproduced exactly | G2: "Mixed → tabulate, no verdict", as in Gate 2. C3: `pearson_dist_genestd` stays "reproducible beyond distinctiveness"; `pearson_dist` and `pearson_dist_specificity` move to "neither branch" |
| L4 | report only (`LOOKUPS_brief4.md`) | Flagged: Andrews and HCA (wrong cells fetched), 14 of 15 pan-Census files (normalized a non-raw `X`), basal ganglia; cannot tell: mouse lemur, Mouse Cell Atlas, PanSci; macaque by code path only |

**Stopped once.** At the RV5 gate as registered, whose condition (i) gave two answers. Work resumed on the adviser's
ruling, which replaced the condition by amendment 1. No other stop point of the brief was reached.

**Checks after the last change.** Run after every analysis file was final: `195 passed in 1.85s` (pytest) and
`232/232 passed | 0 failed | 0 errors` (`reproduce/validate.py`), the same as before the first change
(`195 passed in 1.99s`, `232/232`). `md5sum -c reproduce/MANUSCRIPT_MD5`: 3 of 3 OK. `git diff e86e3c7` outside
`analysis/redteam/revision/`: no file changed. The basal-ganglia repository is clean at `bf562d2`, and no file in it
was modified today. Only this section, the last section of `IMPLEMENTATION_NOTES_brief4.md` and the command log were
written after these checks; both checks were run once more after the last commit (last entries of the command log).

**Commits on `plosone-revision`** (from `e86e3c7`; no push, no tag, no rebase):

| Commit | Content |
|---|---|
| `11b1ca7` | `PLAN.md` alone: the brief 4 block, before any script |
| `4e783e3` | `PLAN.md` alone: amendment 1 to RV5, before anything else ran |
| `78b41a9` | RV5: script, JSON, results section |
| `c535d63` | RV6: script, JSON, results section, the 26 step logs and the driver's log |
| `f6e5399` | RV7: script, JSON, results section |
| the commit that adds this section | `LOOKUPS_brief4.md`, the five `l4*.csv`, `l4_check_draft_citations.py`, `IMPLEMENTATION_NOTES_brief4.md`, `COMMANDS_brief4.log`, this section |
