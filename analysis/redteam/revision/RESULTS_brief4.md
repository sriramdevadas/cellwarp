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
