# RESULTS_brief7.md: RV17 to RV19

Paper PONE-D-26-42571, revision. Branch `plosone-revision`.
The reading rules are in `PLAN.md` (the block dated 2026-11-20, "Brief 7"), committed alone as `06585c4` before any
script here existed. Each section below quotes its rule from `PLAN.md`, gives the gate result and the numbers, and
ends with one verdict line that names the branch of each rule.
Every number is in the JSON named in the section; nothing here is manuscript text.

Before the first change: `195 passed in 2.31s` (pytest) and `232/232 passed | 0 failed | 0 errors`
(`reproduce/validate.py`). The same two checks after the last change are at the end of this file.

The sections are in the order the tests ran: RV19, RV18, RV17. The lookups L5(a) to L5(f) are in
`LOOKUPS_brief7.md`.

---

## RV19: exact permutation p for the tests on six landmarks

Script `rv19_exact_p_six_landmarks.py`, output `rv19_exact_p_six_landmarks.json`. Tracked centroid tables and the
stored results of the runs on record; no cell is read and there is no network. Run time 4 s.

**Test (b), the within-human control, stopped at its gate (stop point 2 of the brief): the first condition of the
gate is not met, by 3.3e-07 against a tolerance of 1e-9. Its numbers are below; no branch is named for it. Tests
(a), (c) and (d) pass. Test (c) was computed twice, as PLAN.md asks; the computation the paper prints passes, the
other does not, and both give the same count.**

### Rule (quoted from PLAN.md)

> Six landmarks have 720 relabelings. A p below 1/720 cannot be reached, and 10,000 random draws
> revisit each relabeling about fourteen times.
> Tests. (a) Andrews against Tabula Muris Senis, corrected (RV8). (b) The within-human control:
> the pooled human arm against Tabula Sapiens, corrected (RV9; scripts/15, comparison A).
> (c) Tabula Sapiens against Tabula Muris Senis on the same six types (the 0.317 value), as
> scripts/15 computes it and as scripts/09 computes it. (d) The S4 Fig control of scripts/09
> (the 0.607 value).
> Method. For each test, the distance for every one of the 720 relabelings of the arm the script
> permutes, computed exactly as that script computes one permuted distance. Exact p = (number of
> relabelings with a distance at or below the observed one, the identity included) / 720. Also the
> exact null median and obs/null against it.
> Gate. For each test the identity relabeling returns the stored observed distance to 1e-9, and
> every distance among the script's 10,000 draws occurs among the 720 to 1e-9. If not, stop that
> test.
> Reading rules (fixed).
> - The manuscript reports the exact p for these tests. It keeps obs/null as the deposited scripts
>   define it unless the exact null median changes obs/null in the second decimal; then it gives
>   the exact value and says so.
> - Andrews: "significant before correction only" stays if the exact p is below 0.05. Otherwise
>   Andrews is described as not significant, in Results 3, in Fig 3 and in its legend.
> - (b), (c), (d): each is said to clear its null if its exact p is below 0.05, and the exact p is
>   given. Nothing in this test compares a within-species value with a cross-species one.

### How it was computed

- **Imported and called unchanged** from `src/cellwarp/procrustes.py`: `pca_reduce_centroids`, `procrustes_align`,
  `permutation_test`, and `_procrustes_distance`, the function `permutation_test` calls for the observed distance
  (line 459) and for each permuted distance (line 465).
- **All four deposited scripts call that one `permutation_test`**, with 10,000 draws and seed 42. It draws
  `numpy.random.RandomState(42).permutation(6)` and permutes the rows of its second argument. So the four tests
  draw the same sequence of 10,000 relabelings.
- **The 720 relabelings** are `itertools.permutations(range(6))`. The distance of each is
  `_procrustes_distance(X, Y[perm])`, the call of line 465, on the PCA coordinates `X`, `Y` the script hands to
  `permutation_test`.
- **Exact p** = (relabelings at or below the observed distance, the identity included) / 720. The identity is the
  observed arrangement and is counted as such. A non-identity relabeling counts if its distance is at or below the
  observed one plus 1e-9; none is within 0.012 of it in any test, so the counts do not depend on that tolerance.
- **Inputs: centroid tables only.** Where a script computes its centroids from cells they are single-precision
  numbers; the tables hold them in shortest single-precision form and are read back as such, as RV8 and RV9 did.
  The frame is then built as `compute_centroids` builds it (`procrustes.py` lines 118 to 134 mirrored: one vector
  per type, `pd.DataFrame(centroids, index=gene_ids).T`). This matters: read straight from the table the same
  values sit in memory in the other order, and the last digits of the result move (second addition below).

| Test | Deposited script; lines mirrored | Reference `X` | Arm permuted, `Y` | Arithmetic of the PCA |
|---|---|---|---|---|
| (a) Andrews, corrected | `scripts/31`; 345, 411 to 413, 431 to 438, 446 to 456, 461 | Andrews centroids, corrected (`rv8_andrews_centroids_corrected.csv`) | Tabula Muris Senis, six types of `centroids_mouse_35.csv` | double |
| (b) within-human control, corrected | `scripts/15`, comparison A; 107, 159 to 170 | pooled human arm, corrected (`rv9_hca_centroids_corrected.csv`) | Tabula Sapiens (`output/phase2/centroids_human.csv`) | **single** |
| (c) as `scripts/09` has it | `scripts/04`; 114 to 115, 143 to 145, 164, 174 | Tabula Sapiens (`centroids_human.csv`) | Tabula Muris Senis (`centroids_mouse.csv`) | double |
| (c) as `scripts/15` computes it | `scripts/15`, comparison B; 185 to 195 | Tabula Sapiens (same table) | Tabula Muris Senis (same table) | **single** |
| (d) S4 Fig control | `scripts/09`; 432 to 434, 476 to 489, 511 to 513, 522, 531, 638 | Tabula Sapiens (`centroids_human.csv`) | second human atlas (`negative_control_v2/centroids_human2_v2.csv`) | double |

All six types are the same in every test: B cell; CD4-positive, alpha-beta T cell; CD8-positive, alpha-beta T
cell; endothelial cell; hepatocyte; macrophage. All six tables have the same 16,959 gene columns in the same order.

**(c) "as `scripts/09` computes it".** `scripts/09` does not compute the cross-species value. Its lines 583 to 609
read `output/phase2/procrustes_results.json`, which `scripts/04_procrustes_analysis.py` wrote, and divide the
stored distance by the stored null median. The computation mirrored is therefore `scripts/04`. Its stored distance
is reproduced by the branch that reads the two centroid tables with pandas' default type (double precision), not
by the branch that computes centroids from cells.

### The scripts' draws: the identity, and how a tie is counted

- **The draws can return the identity.** 12 of the 10,000 draws at seed 42 are the identity, in every one of the
  four scripts. Each of the 720 relabelings is drawn between 3 and 25 times (median 14).
- **The stored p** is (count + 1) / 10,001, where count is the number of draws whose distance is `<=` the observed
  distance in floating point (`procrustes.py` lines 468 to 469).
- **Whether an identity draw is counted is decided by rounding.** The observed distance is computed on the PCA
  output as it is returned (a view that is not contiguous in memory); a permuted distance is computed on
  `Y[perm]`, a contiguous copy. For the identity the two hold the same numbers, and the results differ in the last
  digits, in either direction: by a few 1e-15 in double precision, by up to 3.3e-07 in single precision. The same
  call on contiguous copies of `X` and `Y` returns the identity relabeling's value in all five computations.
- So the 12 identity draws entered some stored p values and not others:

| Computation | Stored p | Stored count | Draws of a relabeling strictly below the observed | Identity draws counted | Identity draw minus observed, in the stored run |
|---|---:|---:|---:|---:|---:|
| (a) Andrews, corrected (RV8) | 0.0242 | 241 | 241 | **0 of 12** | +1.8e-15 |
| (b) within-human control, corrected (RV9) | 1.0e-04 | 0 | 0 | **0 of 12** | +3.3e-07 |
| (c) `scripts/04`, read by `scripts/09` (the paper's 0.0035) | 0.0035 | 34 | 22 | **12 of 12** | 0 |
| (c) `scripts/15` (the record's 0.0023; deposit and RV9 alike) | 0.0023 | 22 | 22 | **0 of 12** | +2.4e-08 (RV9), +2.6e-07 (deposit) |
| (d) S4 Fig control (the paper's 0.0088) | 0.0088 | 87 | 75 | **12 of 12** | −7.1e-15 |

A stored p of one of these tests therefore carries 12/10,001 = 0.0012 that depends on the last binary digit. The
second addition below shows the count flipping between 241 and 253, 22 and 34, and 87 and 75 when nothing but the
memory layout of the input changes.

### Gate

Tolerance 1e-9. Condition 1: the identity relabeling against the stored observed distance. Condition 2: every one
of the script's 10,000 draws occurs among the 720. Condition 2 is evaluated on the draws regenerated here by the
deposited function and on every stored array of draws of the run on record.

| Computation | Stored observed distance | Identity relabeling | Condition 1: difference | Condition 2: largest distance from a draw to the nearest of the 720 | Gate |
|---|---:|---:|---:|---|---|
| (a) Andrews, corrected | 15.502069094630375 (RV8) | 15.502069094630377 | 1.8e-15 | regenerated draws 0 (RV8 stored no array; the regenerated median and mean equal RV8's stored ones exactly) | **passed** |
| (b) within-human control | 10.477477135956683 (RV9) | 10.477477470097032 | **3.3e-07** | regenerated draws 0; RV9's stored array 0 | **not met** (condition 1) |
| (c) `scripts/04`, read by `scripts/09` | 12.427310325548715 (deposit) | 12.427310325548735 | 2.0e-14 | regenerated draws 0; deposited array 7.1e-14 | **passed** |
| (c) `scripts/15` | 12.42737147942534 (RV9) | 12.427371503302563 | **2.4e-08** | regenerated draws 0; RV9's stored array 0; **deposited array 5.1e-05** | **not met** (both conditions) |
| (d) S4 Fig control | 24.008688408425147 (deposit) | 24.008688408425147 | 0 | regenerated draws 0; deposited array 3.6e-14 | **passed** |

- **(b).** The enumeration reproduces RV9's run of `scripts/15` bit for bit: the alignment distance equals the
  stored one exactly, and all 10,000 draws RV9 stored equal the enumerated distances of the same relabelings
  exactly. Condition 1 fails all the same, because in that run the identity relabeling computed as a permuted
  distance (10.477477470) is not the observed distance (10.477477136): RV9's own 12 identity draws are 3.3e-07
  above its own observed distance. The script computes in single precision, where the two ways of computing the
  same arrangement agree to eight significant digits, not to 1e-9. The gate as registered cannot be met by this
  script's arithmetic.
- **(c) as `scripts/15` computes it.** The same, at 2.4e-08 against RV9's run. Against the deposited run of
  `scripts/15` the difference is 3.5e-05 (stored distance 12.427336431) and its stored draws are up to 5.1e-05
  from the nearest of the 720: that run was made in single precision elsewhere, and RV9 had already recorded its
  obs/null as 9.7e-07 away.

### Exact values

"Computed" marks a computation whose gate is not met; its values are given and no rule is applied to them.

| Computation | Relabelings at or below the observed, identity included | Exact p | Gap to the nearest other relabeling | Null median: all 720 | Null median: the script's 10,000 draws | obs/null against the exact median | obs/null as the script defines it (stored) |
|---|---:|---:|---:|---:|---:|---:|---:|
| (a) Andrews, corrected | **16** | **16/720 = 0.0222** | 0.0126 | 23.6559 | 23.6429 | 0.6553 | 0.6557 |
| (b) within-human control (computed) | 1 | 1/720 = 0.0014 | 0.6985 | 38.1573 | 38.1277 | 0.2746 | 0.2748 |
| (c) `scripts/04`, read by `scripts/09` | **2** | **2/720 = 0.0028** | 0.2192 | 39.2649 | 39.2576 | 0.3165 | 0.3166 |
| (c) `scripts/15` (computed) | 2 | 2/720 = 0.0028 | 0.2192 | 39.2649 | 39.2576 | 0.3165 | 0.3166 |
| (d) S4 Fig control | **6** | **6/720 = 0.0083** | 0.0633 | 39.5780 | 39.5763 | 0.6066 | 0.6066 |

All 720 distances are distinct in every computation. The relabelings at or below the observed distance are listed
in the JSON with the number of times each was drawn.

### The rules applied

**First rule: the exact p is reported; obs/null is kept as the scripts define it unless the exact null median
changes it in the second decimal.** For the three gated tests:

| Test | obs/null as the script defines it | Against the exact median | Rounded to two decimals | First two decimals | Second decimal changes |
|---|---:|---:|---|---|---|
| (a) Andrews | 0.65568 | 0.65532 | 0.66 and 0.66 | 0.65 and 0.65 | no |
| (c) | 0.31656 | 0.31650 | 0.32 and 0.32 | 0.31 and 0.31 | no |
| (d) | 0.60664 | 0.60662 | 0.61 and 0.61 | 0.60 and 0.60 | no |

"Changes in the second decimal" was checked both ways (the value rounded to two decimals; its second decimal
digit). They agree in every test: no change. So obs/null stays as the deposited scripts define it. For (b) the
computed pair is 0.27480 and 0.27459 (0.27 and 0.27).

**Andrews.** The exact p is 0.0222, below 0.05: "significant before correction only" stays.

**(c) and (d).** Exact p 0.0028 and 0.0083, both below 0.05: each is said to clear its null, and the exact p is
given. **(b)** is stopped; its computed p is 0.0014.

### (c): do `scripts/15` and `scripts/09` give the same statistic?

Yes, the same statistic, computed in two precisions; the two stored p differ only in the 12 identity draws.

- Both use the same six types, the same centroids (the tables equal the centroids computed from the cells bit for
  bit, RV9 step 3), the same PCA rule, the same alignment and the same 10,000 relabelings.
- `scripts/04` (which `scripts/09` reads) ran in double precision from the tables: distance 12.427310, obs/null
  0.316558. `scripts/15` runs in single precision from the cells' centroids: distance 12.427336 in the deposit and
  12.427371 in RV9's run, obs/null 0.316559 and 0.316560. The three distances agree to 5e-06 of their value.
- In both, 22 of the 10,000 draws are the one relabeling that beats the observed arrangement (it exchanges the two
  T-cell types of the mouse arm; distance 12.208 against 12.427).
- `scripts/04` then counted its 12 identity draws as ties (they equal its observed distance exactly): 22 + 12 = 34,
  p = 35/10,001 = 0.0035. `scripts/15` did not (its identity draws are 2.4e-08 above its observed distance):
  22, p = 23/10,001 = 0.0023.
- Exact: 2 of 720 = 0.0028 in both.

### The stopped test (b): what a ruling would decide

The gate's first condition fails by 3.3e-07 for a reason that lies in `scripts/15`, not in the enumeration. Two
ways to settle it, with the numbers each gives:

| | Count of 720 | p | obs/null, script's definition | obs/null, exact median | Identity relabeling minus observed |
|---|---:|---:|---:|---:|---:|
| The single-precision computation as `scripts/15` makes it (above) | 1 | 1/720 = 0.0014 | 0.27480 | 0.27459 | 3.3e-07 |
| The same computation in double precision (first addition below) | 1 | 1/720 = 0.0014 | 0.27480 | 0.27459 | −1.8e-15 |

Under either, the count is 1 of 720: no relabeling but the identity is within 0.70 of the observed distance.
Nothing was decided here; the branch for (b) waits for the adviser.

### Additions (no rule reads them)

1. **Double precision.** The two computations `scripts/15` makes in single precision, repeated with the same
   centroid values held as double precision and the same functions.
   - (b): distance 10.477488 (1.1e-05 above the single-precision one); identity relabeling minus observed
     −1.8e-15; 1 of 720; exact null median 38.1573; obs/null 0.27459 against it and 0.27480 with the 10,000 draws.
     The script's own p would be 13/10,001 = 0.0013 (the 12 identity draws are counted).
   - (c): distance 12.427310; identity relabeling minus observed −3.6e-15; 2 of 720; obs/null 0.31650 against the
     exact median and 0.31656 with the 10,000 draws; the script's own p would be 0.0035.
   - In both, the 720 distances differ from the single-precision ones by at most 6.3e-05 and stand in the same
     order.
2. **Memory layout.** Each computation that holds a single-precision frame, repeated with that frame read straight
   from the table (Fortran-ordered) instead of built as `compute_centroids` builds it (C-ordered). The values are
   identical.

| Computation | Distance moves by | Script's count, of record | Script's count, other layout | Identity draws counted, other layout | Exact count |
|---|---:|---:|---:|---:|---:|
| (a) Andrews | 1.4e-14 | 241 (p = 0.0242) | **253** (p = 0.0254) | 12 | 16 |
| (b) within-human control | 3.2e-07 | 0 | 0 | 0 | 1 |
| (c) `scripts/15` | −2.9e-06 | 22 (p = 0.0023) | **34** (p = 0.0035) | 12 | 2 |
| (d) S4 Fig control | 7.1e-15 | 87 (p = 0.0088) | **75** (p = 0.0076) | 0 | 6 |

### Facts for the adviser (no rule reads them)

1. **Where the observed arrangement stands among the 720.** Andrews: 16th smallest. The 15 relabelings that beat it
   all keep the two T-cell types on the two T-cell types (in either order) and otherwise rearrange only B cell,
   endothelial cell, hepatocyte and macrophage; the smallest distance is 12.347 against the observed 15.502.
   (c): 2nd smallest; the one relabeling below it exchanges the CD4 and CD8 T cells. (d): 6th smallest; the five
   below it permute endothelial cell, hepatocyte and macrophage, with or without an exchange among B cell and the
   T cells. (b), computed: the smallest.
2. **Stored p against exact p.** Andrews 0.0242 against 0.0222; (b) 1.0e-04 against a computed 0.0014; (c) 0.0035
   (paper) and 0.0023 (record) against 0.0028; (d) 0.0088 against 0.0083.
3. **Third decimal.** The exact null median changes obs/null in the third printed decimal for Andrews (0.656 to
   0.655) and for (c) as `scripts/09` has it (0.317 to 0.316); the rule reads the second decimal only.
4. **The exact null median is above the 10,000-draw median in all five computations**, by 0.002 to 0.030.
5. **The deposit of (d) is reproduced bit for bit** (distance, null median, null mean and the count 87), and so is
   RV8's Andrews run (distance, null median, null mean and the count 241).

### Verdict

**RV19 (a), Andrews: gate passed (identity relabeling within 1.8e-15 of RV8's stored distance; every regenerated draw among the 720). Exact p = 16/720 = 0.0222. First rule: the manuscript reports the exact p, and obs/null stays as the deposited script defines it (0.656; against the exact null median 0.655, the second decimal does not change). Andrews rule: exact p below 0.05, so "significant before correction only" stays.**

**RV19 (b), within-human control: gate not met. Condition 1 fails by 3.3e-07 (tolerance 1e-9) because `scripts/15` computes in single precision; condition 2 is met. The test is stopped and no branch is named. Computed: 1 of 720, p = 0.0014; the double-precision repeat gives the same count.**

**RV19 (c), Tabula Sapiens against Tabula Muris Senis: gate passed for the computation `scripts/09` uses (`scripts/04`, the paper's value), not met for the `scripts/15` computation (2.4e-08 against RV9's run, 3.5e-05 against the deposit's). Both give 2 of 720. From the gated computation: exact p = 2/720 = 0.0028. First rule: the exact p is reported and obs/null stays as the deposited script defines it (0.317; second decimal unchanged). Third rule: exact p below 0.05, so the pair is said to clear its null, and the exact p is given.**

**RV19 (d), S4 Fig control: gate passed (identity relabeling equal to the deposited distance; every draw, regenerated and deposited, among the 720). Exact p = 6/720 = 0.0083. First rule: the exact p is reported and obs/null stays as the deposited script defines it (0.607; second decimal unchanged). Third rule: exact p below 0.05, so the pair is said to clear its null, and the exact p is given.**

---
