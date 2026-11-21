# RESULTS_brief7.md: RV17 to RV19

Paper PONE-D-26-42571, revision. Branch `plosone-revision`.
The reading rules are in `PLAN.md` (the block dated 2026-11-20, "Brief 7"), committed alone as `06585c4` before any
script here existed. Amendment 1 (RV19) and amendment 2 (RV18) were committed alone as `f937032`, after the results
of both tests were seen; no test was rerun after them. Each section below quotes its rule from `PLAN.md`, gives
the gate result and the numbers, and ends with one verdict line that names the branch of each rule.
Every number is in the JSON named in the section; nothing here is manuscript text.

Before the first change: `195 passed in 2.31s` (pytest) and `232/232 passed | 0 failed | 0 errors`
(`reproduce/validate.py`). The same two checks after the last change are at the end of this file.

The sections are in the order the tests ran: RV19, RV18, RV17. The lookups L5(a) to L5(f) are in
`LOOKUPS_brief7.md`.

---

## RV19: exact permutation p for the tests on six landmarks

Script `rv19_exact_p_six_landmarks.py`, output `rv19_exact_p_six_landmarks.json`. Tracked centroid tables and the
stored results of the runs on record; no cell is read and there is no network. Run time 4 s. After the ruling,
`brief7_amendments_record.py rv19` added the gate of (b) as amended, and its verdict, to the JSON. It computes
nothing: it compares values the JSON already held.

**Test (b), the within-human control, stopped at its gate as registered (stop point 2 of the brief): the first
condition is not met, by 3.3e-07 against a tolerance of 1e-9, because `scripts/15` computes in single precision.
The adviser then replaced that condition, for a computation the deposited script makes in single precision, by
amendment 1 to `PLAN.md`. Under it the gate of (b) is passed and the verdict names its branch. Nothing was rerun:
every number below was computed before the amendment. Tests (a), (c) and (d) pass as registered. Test (c) was
computed twice, as PLAN.md asks; the computation the paper prints passes, the other does not, and both give the
same count. Amendment 1 keeps the branch of (c) as named from the first.**

### Rule (quoted from PLAN.md)

As registered (`06585c4`):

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

Amendment 1 (`f937032`), written by the adviser after the results of this section were seen:

> 2026-11-20. Brief 7, amendment 1 (RV19). Written by the adviser after the RV19 results were
> seen. Condition 1 of the RV19 gate assumed double precision. scripts/15 computes in single
> precision, where two computations of the same arrangement agree to about 1e-7 of the
> distance, so that script cannot meet the condition as written. For a computation that the
> deposited script makes in single precision, condition 1 is replaced by two conditions:
> (1a) the enumeration reproduces the stored run exactly: the stored observed distance, and
>      every stored draw equal to the enumerated distance of the same relabeling;
> (1b) the same computation repeated in double precision returns the identity relabeling
>      within 1e-9 of its observed distance and gives the same count of relabelings at or
>      below the observed one.
> Condition 2 is unchanged. Where 1a, 1b and 2 hold, the gate is passed, the exact p is that
> count over 720, and the reading rules apply as written. This applies to test (b). For test
> (c) the branch stays the one already named from the scripts/04 computation, which passes
> the gate as registered; the scripts/15 computation of (c) stays in the results as computed.

### What ran, in order

1. RV19 ran once, under the gate as registered. Test (b) did not meet condition 1 and stopped there. It was
   committed in that state (`f526059`), with its numbers and no branch named. The same run made the
   double-precision repeat of (b), as an addition that no rule read at the time.
2. The adviser replaced condition 1, for a computation the deposited script makes in single precision, by
   amendment 1 (`f937032`), after these results were seen.
3. Nothing was computed after the amendment. `brief7_amendments_record.py rv19` read the values of step 1 from the
   JSON, compared them as conditions 1a, 1b and 2 ask, and added the result to the JSON under two new keys
   (`amendment_1`, and `under_amendment_1` in the verdict of (b)). No value the test script wrote was changed.
   This section was then completed with the gate of (b) as amended and its verdict.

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

### Gate as registered

Tolerance 1e-9. Condition 1: the identity relabeling against the stored observed distance. Condition 2: every one
of the script's 10,000 draws occurs among the 720. Condition 2 is evaluated on the draws regenerated here by the
deposited function and on every stored array of draws of the run on record.

| Computation | Stored observed distance | Identity relabeling | Condition 1: difference | Condition 2: largest distance from a draw to the nearest of the 720 | Gate |
|---|---:|---:|---:|---|---|
| (a) Andrews, corrected | 15.502069094630375 (RV8) | 15.502069094630377 | 1.8e-15 | regenerated draws 0 (RV8 stored no array; the regenerated median and mean equal RV8's stored ones exactly) | **passed** |
| (b) within-human control | 10.477477135956683 (RV9) | 10.477477470097032 | **3.3e-07** | regenerated draws 0; RV9's stored array 0 | **not met** (condition 1); passed under amendment 1, next subsection |
| (c) `scripts/04`, read by `scripts/09` | 12.427310325548715 (deposit) | 12.427310325548735 | 2.0e-14 | regenerated draws 0; deposited array 7.1e-14 | **passed** |
| (c) `scripts/15` | 12.42737147942534 (RV9) | 12.427371503302563 | **2.4e-08** | regenerated draws 0; RV9's stored array 0; **deposited array 5.1e-05** | **not met** (both conditions) |
| (d) S4 Fig control | 24.008688408425147 (deposit) | 24.008688408425147 | 0 | regenerated draws 0; deposited array 3.6e-14 | **passed** |

- **(b).** The enumeration reproduces RV9's run of `scripts/15` bit for bit: the alignment distance equals the
  stored one exactly, and all 10,000 draws RV9 stored equal the enumerated distances of the same relabelings
  exactly. Condition 1 fails all the same, because in that run the identity relabeling computed as a permuted
  distance (10.477477470) is not the observed distance (10.477477136): RV9's own 12 identity draws are 3.3e-07
  above its own observed distance. The script computes in single precision, where the two ways of computing the
  same arrangement agree to eight significant digits, not to 1e-9. The gate as registered cannot be met by this
  script's arithmetic. Amendment 1 replaces condition 1 for this computation (next subsection).
- **(c) as `scripts/15` computes it.** The same, at 2.4e-08 against RV9's run. Against the deposited run of
  `scripts/15` the difference is 3.5e-05 (stored distance 12.427336431) and its stored draws are up to 5.1e-05
  from the nearest of the 720: that run was made in single precision elsewhere, and RV9 had already recorded its
  obs/null as 9.7e-07 away. Amendment 1 leaves this computation as computed.

### Gate of (b) under amendment 1: passed

Evaluated from the values already computed; nothing was rerun. Each value is in the JSON block `amendment_1`, with
the place it was copied from.

| Condition | What it asks | Value | Holds |
|---|---|---|---|
| 1a | the stored observed distance is reproduced exactly | stored by RV9: 10.477477135956683; this run: 10.477477135956683; difference 0 | **yes** |
| 1a | every stored draw equals the enumerated distance of the same relabeling | RV9's stored array, 10,000 draws: largest difference 0 | **yes** |
| 1b | in double precision the identity relabeling is within 1e-9 of its observed distance | identity minus observed: −1.8e-15 | **yes** |
| 1b | in double precision the count of relabelings at or below the observed one is the same | 1 in single precision, 1 in double precision | **yes** |
| 2 | unchanged: every one of the script's 10,000 draws occurs among the 720 to 1e-9 | regenerated draws 0; RV9's stored array 0 | **yes** |

- **1a, the observed distance.** `scripts/15` stores the distance that `procrustes_align` returns. In the run that
  made the enumeration, that distance is RV9's stored one in every digit.
- **1a, the draws.** RV9 stored the 10,000 draws of its run of `scripts/15`
  (`data/revision/rv9/out_script15/null_a_hca_vs_tabula.npy`). Each equals the enumerated distance of the
  relabeling drawn at its position. Also equal, though the condition does not ask for it: the draws regenerated
  here, the null median (38.12773606430393) and the script's p (a count of 0 in both).
- **1b reads the double-precision repeat,** the first addition below, which no rule read when the script ran. The
  amendment reads two of its values: the identity relabeling minus the observed distance, and the count.
- **1b, the count.** Both counts are the one PLAN.md registers for the exact p: the identity, which is the observed
  arrangement, and every other relabeling at or below the observed distance. No other relabeling is within 0.6985
  of the observed distance in either precision. In single precision the identity computed as a permuted distance
  lies 3.3e-07 above the observed one, which is why condition 1 as registered failed; it is counted all the same,
  as the registered method says ("the identity included").
- **Exact p** is that count over 720: 1/720 = 0.0014. The reading rules then apply as written (below).

### Exact values

"Computed" marks a computation whose gate is not met; its values are given and no rule is applied to them. Test
(b) carried that mark until amendment 1; its gate is now passed.

| Computation | Relabelings at or below the observed, identity included | Exact p | Gap to the nearest other relabeling | Null median: all 720 | Null median: the script's 10,000 draws | obs/null against the exact median | obs/null as the script defines it (stored) |
|---|---:|---:|---:|---:|---:|---:|---:|
| (a) Andrews, corrected | **16** | **16/720 = 0.0222** | 0.0126 | 23.6559 | 23.6429 | 0.6553 | 0.6557 |
| (b) within-human control (gate passed under amendment 1) | **1** | **1/720 = 0.0014** | 0.6985 | 38.1573 | 38.1277 | 0.2746 | 0.2748 |
| (c) `scripts/04`, read by `scripts/09` | **2** | **2/720 = 0.0028** | 0.2192 | 39.2649 | 39.2576 | 0.3165 | 0.3166 |
| (c) `scripts/15` (computed) | 2 | 2/720 = 0.0028 | 0.2192 | 39.2649 | 39.2576 | 0.3165 | 0.3166 |
| (d) S4 Fig control | **6** | **6/720 = 0.0083** | 0.0633 | 39.5780 | 39.5763 | 0.6066 | 0.6066 |

All 720 distances are distinct in every computation. The relabelings at or below the observed distance are listed
in the JSON with the number of times each was drawn.

### The rules applied

**First rule: the exact p is reported; obs/null is kept as the scripts define it unless the exact null median
changes it in the second decimal.** For the gated tests, (b) under amendment 1:

| Test | obs/null as the script defines it | Against the exact median | Rounded to two decimals | First two decimals | Second decimal changes |
|---|---:|---:|---|---|---|
| (a) Andrews | 0.65568 | 0.65532 | 0.66 and 0.66 | 0.65 and 0.65 | no |
| (b) | 0.27480 | 0.27459 | 0.27 and 0.27 | 0.27 and 0.27 | no |
| (c) | 0.31656 | 0.31650 | 0.32 and 0.32 | 0.31 and 0.31 | no |
| (d) | 0.60664 | 0.60662 | 0.61 and 0.61 | 0.60 and 0.60 | no |

"Changes in the second decimal" was checked both ways (the value rounded to two decimals; its second decimal
digit). They agree in every test: no change. So obs/null stays as the deposited scripts define it.

**Andrews.** The exact p is 0.0222, below 0.05: "significant before correction only" stays.

**(b), (c) and (d).** Exact p 0.0014, 0.0028 and 0.0083, all below 0.05: each is said to clear its null, and the
exact p is given. For (b) this rests on the gate as amended.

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

### Test (b) at the stop: what the ruling had to decide

This subsection is as it stood at the stop, with the ruling added at its end. The gate's first condition as
registered fails by 3.3e-07 for a reason that lies in `scripts/15`, not in the enumeration. Two ways to settle it,
with the numbers each gives:

| | Count of 720 | p | obs/null, script's definition | obs/null, exact median | Identity relabeling minus observed |
|---|---:|---:|---:|---:|---:|
| The single-precision computation as `scripts/15` makes it (above) | 1 | 1/720 = 0.0014 | 0.27480 | 0.27459 | 3.3e-07 |
| The same computation in double precision (first addition below) | 1 | 1/720 = 0.0014 | 0.27480 | 0.27459 | −1.8e-15 |

Under either, the count is 1 of 720: no relabeling but the identity is within 0.70 of the observed distance.
Nothing was decided here. The adviser ruled by amendment 1: condition 1 is replaced by 1a, which the computation
of the first row meets, and 1b, which that of the second row meets; the exact p is the count the two share, over
720.

### Additions (no rule as registered reads them)

Amendment 1 now reads two values of the first addition, for (b): the identity relabeling minus the observed
distance, and the count (condition 1b, above).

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
   T cells. (b): the smallest.
2. **Stored p against exact p.** Andrews 0.0242 against 0.0222; (b) 1.0e-04 against 0.0014; (c) 0.0035
   (paper) and 0.0023 (record) against 0.0028; (d) 0.0088 against 0.0083.
3. **Third decimal.** The exact null median changes obs/null in the third printed decimal for Andrews (0.656 to
   0.655) and for (c) as `scripts/09` has it (0.317 to 0.316); the rule reads the second decimal only.
4. **The exact null median is above the 10,000-draw median in all five computations**, by 0.002 to 0.030.
5. **The deposit of (d) is reproduced bit for bit** (distance, null median, null mean and the count 87), and so is
   RV8's Andrews run (distance, null median, null mean and the count 241).

### Verdict

**RV19 (a), Andrews: gate passed (identity relabeling within 1.8e-15 of RV8's stored distance; every regenerated draw among the 720). Exact p = 16/720 = 0.0222. First rule: the manuscript reports the exact p, and obs/null stays as the deposited script defines it (0.656; against the exact null median 0.655, the second decimal does not change). Andrews rule: exact p below 0.05, so "significant before correction only" stays.**

**RV19 (b), within-human control: gate passed under amendment 1 (`PLAN.md`, commit `f937032`): 1a, RV9's stored run of `scripts/15` is reproduced exactly (the stored observed distance, and every one of its 10,000 draws equal to the enumerated distance of the same relabeling); 1b, in double precision the identity relabeling is within 1.8e-15 of the observed distance and the count is the same, 1; condition 2 is met. Exact p = 1/720 = 0.0014. First rule: the exact p is reported and obs/null stays as the deposited script defines it (0.275; second decimal unchanged). Third rule: exact p below 0.05, so the control is said to clear its null, and the exact p is given. As registered the gate was not met (condition 1, by 3.3e-07) and the test had stopped; nothing was rerun.**

**RV19 (c), Tabula Sapiens against Tabula Muris Senis: gate passed for the computation `scripts/09` uses (`scripts/04`, the paper's value), not met for the `scripts/15` computation (2.4e-08 against RV9's run, 3.5e-05 against the deposit's). Both give 2 of 720. From the gated computation: exact p = 2/720 = 0.0028. First rule: the exact p is reported and obs/null stays as the deposited script defines it (0.317; second decimal unchanged). Third rule: exact p below 0.05, so the pair is said to clear its null, and the exact p is given. Amendment 1 (`f937032`) keeps this branch; the `scripts/15` computation stays as computed.**

**RV19 (d), S4 Fig control: gate passed (identity relabeling equal to the deposited distance; every draw, regenerated and deposited, among the 720). Exact p = 6/720 = 0.0083. First rule: the exact p is reported and obs/null stays as the deposited script defines it (0.607; second decimal unchanged). Third rule: exact p below 0.05, so the pair is said to clear its null, and the exact p is given.**

---

## RV18: gene-standardized agreement on the pan-Census pair after adjustment

Script `rv18_pan_census_adjusted_genestd.py`, output `rv18_pan_census_adjusted_genestd.json`. The corrected
pan-Census centroids of RV10, the two primary centroid tables, V3's stored result and the cell counts on record;
no network. Run time 1 s. After the ruling, `brief7_amendments_record.py rv18` added the reported reading to the
JSON (key `amendment_2`). It computes nothing.

**The gate passes. The count is the same under both readings of the cell-count covariate: the agreement holds
after adjustment on 2 of the four pairs. The adjusted value of the pan-Census pair differs between the two
readings (0.327 and 0.372, both with an interval that includes zero). Which one the manuscript gives was a
question for the adviser. Amendment 2 to `PLAN.md` answers it: reading A, V3's covariate table as it is, so the
value reported for the pan-Census pair is +0.327 [−0.178, +0.696]. Nothing was rerun.**

### Rule (quoted from PLAN.md)

As registered (`06585c4`):

> Data. The corrected pan-Census centroids of RV10 and the primary pair on the same 22 types and
> 12,816 genes; cells per type from RV10 and from the primary.
> Method. V3's adjustment, unchanged: both per-type vectors rank-residualized on the specificity
> norm in each species and on the smaller cell count; Fisher interval with standard error
> 1.06/sqrt(n - 6).
> Gate. The same function returns V3's three stored adjusted values (0.668, 0.038, 0.761). If not,
> stop.
> Reading rule (fixed). The manuscript gives the adjusted value and interval for each of the four
> pairs and says that the agreement holds after adjustment "on k of the four pairs", where a pair
> counts if its adjusted interval excludes zero. No other wording follows from this test.

Amendment 2 (`f937032`), written by the adviser after both adjusted values were seen:

> 2026-11-20. Brief 7, amendment 2 (RV18). Written by the adviser after both adjusted values
> were seen. The method line governs: V3's covariate table as it is (reading A), because the
> gate's three values and the manuscript's three other pairs are computed with it. The
> manuscript reports reading A for the pan-Census pair. Reading B and the three variants stay
> in the results file and are not reported as the adjusted value. The count k is 2 under
> either reading, so this choice does not change the branch.

### How it was computed

- **Imported and called unchanged:** `load_primary` and `divergences` of the 1b script
  (`analysis/redteam/gate1/gate1_genespace_concordance.py`); `specnorm`, `rank_resid`, `COVS` and `Z` of the V3
  script (`analysis/redteam/gate1/followup/v3_divergence_vs_distinctiveness.py`).
- **Mirrored from V3's `main()`:** lines 60 to 72 (the covariate table of the primary pair) and lines 88 to 107
  (the adjusted concordance of one pair). The second is one function here, called for the three one-arm pairs of
  the gate and for the pan-Census pair.
- **The covariate table rebuilt here equals V3's stored one exactly** (largest difference 0 in all five columns).
- **The pan-Census pair,** as RV10 formed it (its lines 568 to 571 mirrored): the 22 types, the 12,816 shared
  genes; the replication vector is `pearson_dist_genestd` between the pan-Census human and mouse centroids, the
  primary vector is the same measure between Tabula Sapiens and Tabula Muris Senis on the same types and genes.
  The unadjusted value is RV10's: +0.631 [+0.260, +0.839].
- **The adjustment** (V3's): each vector is ranked and regressed, with intercept, on the ranks of three covariates;
  the adjusted value is the Spearman correlation of the two residual vectors; its interval is Fisher's with
  standard error 1.06/√(n − 6).

### Gate: passed

The same function, on V3's inputs, returns V3's three stored values and intervals.

| Pair (arm replaced) | n | Genes | Unadjusted, here | Adjusted, here | Interval, here | V3 stored: unadjusted, adjusted, interval | Equal |
|---|---:|---:|---:|---:|---|---|---|
| Sun2023 (mouse) | 15 | 16,959 | 0.657 | 0.668 | [+0.114, +0.905] | 0.657, 0.668, [+0.114, +0.905] | yes |
| PanSci (mouse) | 16 | 16,959 | 0.753 | 0.038 | [−0.550, +0.601] | 0.753, 0.038, [−0.550, +0.601] | yes |
| CellHint (human) | 15 | 16,959 | 0.932 | 0.761 | [+0.296, +0.934] | 0.932, 0.761, [+0.296, +0.934] | yes |

### The three covariates for the 22 types, and two readings of the third

V3 took all three covariates from the primary arms and restricted them to the matched types: the specificity norm
of each type among the 35 Tabula Sapiens centroids, the same among the 35 Tabula Muris Senis centroids (16,745 and
16,041 genes with non-zero spread), and the smaller of the two primary cell counts. It used no cell count of a
replication arm.

PLAN.md says "V3's adjustment, unchanged" and lists as data "cells per type from RV10 and from the primary". The
two cannot both be taken literally for the cell-count covariate, so both readings were computed; they were fixed
in the script before any value was seen. Amendment 2 settles it: the method line governs, which is reading A.

- **Reading A (the reading amendment 2 fixes):** V3's covariate table as it is. RV10's cell counts are not used.
- **Reading B (kept here; not reported as the adjusted value):** the same two specificity norms, and the smaller
  of the four cell counts of the type (pan-Census human, pan-Census mouse, primary human, primary mouse).

The covariate differs in three types (bold): mature NK T cell, myeloid leukocyte and smooth muscle cell.

| Type | Specificity norm, human | Specificity norm, mouse | Cells: primary human | primary mouse | pan-Census human | pan-Census mouse | Smaller count, reading A | Smaller count, reading B |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B cell | 110.8 | 93.3 | 2,000 | 2,000 | 2,000 | 2,000 | 2,000 | 2,000 |
| CD4-positive, alpha-beta T cell | 98.3 | 92.9 | 2,000 | 1,721 | 2,000 | 2,000 | 1,721 | 1,721 |
| CD8-positive, alpha-beta T cell | 96.0 | 88.2 | 2,000 | 1,940 | 2,000 | 2,000 | 1,940 | 1,940 |
| T cell | 107.1 | 80.9 | 2,000 | 2,000 | 2,000 | 2,000 | 2,000 | 2,000 |
| basal cell | 141.8 | 149.3 | 2,000 | 2,000 | 2,000 | 2,000 | 2,000 | 2,000 |
| endothelial cell | 131.1 | 123.9 | 2,000 | 2,000 | 2,000 | 2,000 | 2,000 | 2,000 |
| epithelial cell | 125.0 | 172.8 | 1,675 | 764 | 2,000 | 2,000 | 764 | 764 |
| fibroblast | 102.3 | 115.4 | 2,000 | 2,000 | 2,000 | 2,000 | 2,000 | 2,000 |
| fibroblast of cardiac tissue | 137.9 | 123.2 | 1,947 | 2,000 | 2,000 | 2,000 | 1,947 | 1,947 |
| granulocyte | 150.5 | 124.5 | 769 | 2,000 | 1,635 | 2,000 | 769 | 769 |
| hepatocyte | 193.4 | 167.7 | 2,000 | 2,000 | 2,000 | 2,000 | 2,000 | 2,000 |
| macrophage | 94.6 | 75.1 | 2,000 | 2,000 | 2,000 | 2,000 | 2,000 | 2,000 |
| mature NK T cell | 97.7 | 88.8 | 2,000 | 2,000 | 2,000 | 739 | 2,000 | **739** |
| mesenchymal stem cell | 119.2 | 103.2 | 2,000 | 2,000 | 2,000 | 2,000 | 2,000 | 2,000 |
| monocyte | 94.0 | 86.6 | 2,000 | 2,000 | 2,000 | 2,000 | 2,000 | 2,000 |
| myeloid leukocyte | 110.0 | 83.2 | 1,002 | 516 | 222 | 1,255 | 516 | **222** |
| natural killer cell | 115.6 | 81.7 | 2,000 | 2,000 | 2,000 | 2,000 | 2,000 | 2,000 |
| neutrophil | 173.6 | 136.1 | 2,000 | 705 | 2,000 | 2,000 | 705 | 705 |
| pancreatic ductal cell | 156.0 | 167.7 | 2,000 | 651 | 2,000 | 2,000 | 651 | 651 |
| plasma cell | 126.8 | 109.0 | 2,000 | 1,646 | 2,000 | 2,000 | 1,646 | 1,646 |
| smooth muscle cell | 139.2 | 135.7 | 2,000 | 1,704 | 2,000 | 1,232 | 1,704 | **1,232** |
| stromal cell | 153.2 | 104.5 | 2,000 | 2,000 | 2,000 | 2,000 | 2,000 | 2,000 |

### Values

| Pair | n | Unadjusted (1b), Fisher interval with SE 1.06/√(n − 3) | Adjusted | Adjusted 95% interval, SE 1.06/√(n − 6) | Interval excludes zero |
|---|---:|---|---:|---|---|
| Sun2023 | 15 | +0.657 [+0.186, +0.883] | **+0.668** | [+0.114, +0.905] | **yes** |
| PanSci | 16 | +0.753 [+0.383, +0.915] | **+0.038** | [−0.550, +0.601] | no |
| CellHint | 15 | +0.932 [+0.791, +0.979] | **+0.761** | [+0.296, +0.934] | **yes** |
| pan-Census, reading A: V3's covariates as they are. **Reported (amendment 2)** | 22 | +0.631 [+0.260, +0.839] | **+0.327** | [−0.178, +0.696] | no |
| pan-Census, reading B: the smaller of the four cell counts. Not reported as the adjusted value | 22 | +0.631 [+0.260, +0.839] | **+0.372** | [−0.128, +0.721] | no |

With n = 22 and three covariates the interval excludes zero when |ρ| is above 0.477.

Under both readings the pan-Census interval includes zero. A pair counts if its adjusted interval excludes zero:
Sun2023 and CellHint count, PanSci and pan-Census do not, so **k = 2** under either reading. With amendment 2 the
adjusted values of the four pairs are +0.668 [+0.114, +0.905], +0.038 [−0.550, +0.601], +0.761 [+0.296, +0.934]
and, for pan-Census, +0.327 [−0.178, +0.696].

### Facts for the adviser (no rule reads them)

1. **Both vectors follow the specificity norm.** Spearman correlation of each per-type vector with each covariate,
   over the 22 types:

| Per-type vector | Specificity norm, human | Specificity norm, mouse | Smaller count, reading A | Smaller count, reading B |
|---|---:|---:|---:|---:|
| Primary pair, on the 22 types and 12,816 genes | −0.765 | −0.773 | +0.199 | +0.065 |
| pan-Census pair | −0.591 | −0.471 | +0.170 | +0.157 |

2. **The adjusted value moves with the definition of the covariates.** Three variants that depart from V3's
   adjustment (V3 took its specificity norms from the primary arms over their 35 types and all genes, and its
   cell count from the primary arms):

| Variant (none is V3's adjustment) | Adjusted | 95% interval | Excludes zero |
|---|---:|---|---|
| Cell count: the smaller of the two pan-Census counts only; specificity norms as V3 | +0.221 | [−0.287, +0.631] | no |
| Specificity norms of the primary arms recomputed on the 22 types and 12,816 genes; cell count as reading A | +0.408 | [−0.086, +0.741] | no |
| Specificity norms of the pan-Census arms (22 types, 12,816 genes); cell count as reading B | +0.574 | [+0.134, +0.825] | **yes** |

   The third takes the specificity norms from the pan-Census arms themselves; its interval excludes zero. It is
   not V3's adjustment, and no rule reads it. It is listed because the count would be 3 of 4 under it. Amendment 2
   keeps the three variants in this file and reports none of them as the adjusted value.
3. **Unadjusted against adjusted.** Sun2023 does not fall (0.657 to 0.668); CellHint falls from 0.932 to 0.761;
   PanSci from 0.753 to 0.038; pan-Census from 0.631 to 0.327 (A) or 0.372 (B).

### Verdict

**RV18: gate passed (the same function returns V3's 0.668, 0.038 and 0.761 with their intervals; the covariate table equals V3's). The value reported for the pan-Census pair is reading A, V3's covariate table as it is, fixed by amendment 2 (`PLAN.md`, commit `f937032`): adjusted +0.327 [−0.178, +0.696], n = 22 (unadjusted +0.631 [+0.260, +0.839]). The interval includes zero. Branch: the agreement holds after adjustment on 2 of the four pairs (Sun2023 and CellHint). Reading B (+0.372 [−0.128, +0.721]) and the three variants stay in the results and are not reported as the adjusted value; k is 2 under either reading. No other wording follows from this test.**

---

## RV17: variance components of the Procrustes-residual ranking, with the corrected columns

Script `rv17_variance_components_corrected.py`, output `rv17_variance_components_corrected.json`. Tracked result
files and RV10's corrected residuals; no network. Run time 223 s (two runs of 1f and V5: 112 s on the deposited
columns, 111 s with the corrected column).

**The gate passes: with the deposited columns the same code returns every stored value of 1f and V5. Only the
pan-Census column changes. The intraclass correlation is still 0.000; its interval is [0.000, 0.087].**

### Rule (quoted from PLAN.md)

> Data. The inputs of tests 1f and V5, with the pan-Census column replaced by the corrected
> matched-n ranks of RV10 and the mouse lemur column, if it enters either test, by those of RV11.
> Nothing else changes: the same types, statistics and code, imported or mirrored.
> Gate. With the deposited columns the same code returns the stored 1f and V5 values. If not, stop.
> Reading rule (fixed). The recomputed values replace the old ones wherever the manuscript quotes
> them: the intraclass correlation with its interval, Kendall's W with its p, the top-set overlap
> p, and the count of atlases in which the consensus is no better than the median single atlas.
> The sentence "cell type accounts for none of the variance in rank" stays if the intraclass
> correlation rounds to 0.00. If it is positive and the upper end of its interval is below 0.25,
> the text says "little of the variance" and gives the value and interval. Otherwise the text
> gives the value and interval with no such phrase.

### Which columns enter, and which changed

Test 1f reads five human-mouse comparisons, each with the per-type residual magnitudes of its own Procrustes run.
Its docstring says "Macaque and mouse lemur are excluded (different species pairs)". V5 reads no data file of its
own: it takes 1f's result (the z-table and the statistics) and adds one statistic, Kendall's W over all 17 types.
So the same five columns enter both tests.

| Column | Types | File and field read by 1f | Changed in this test |
|---|---:|---|---|
| primary | 35 | `output/phase2/scaled_35types/residuals_ranked.csv`, `residual_magnitude` | no |
| Sun2023 | 15 | `output/validation/sun2023_replication_expanded/ranking_comparison.csv`, `sun2023_residual` | no |
| PanSci | 16 | `output/validation/pansci_replication/ranking_comparison.csv`, `pansci_residual` | no |
| CellHint level 0 | 15 | `analysis/harmonized_replication/harmonized_residuals_cellhint_level0.csv`, `residual_magnitude` | no |
| pan-Census | 22 | `analysis/census_replication/replication_residuals.csv`, `residual_magnitude` | **yes**: replaced by RV10's corrected residuals |

- **Mouse lemur enters neither test,** so RV11's corrected residuals are not used here.
- **The replacement.** 1f takes residual magnitudes and derives z-scores and ranks from them itself, so the
  corrected column is RV10's corrected per-type residuals of the pan-Census pair on its 22 types; their ranks are
  RV10's corrected ranks. PLAN.md calls them "the corrected matched-n ranks of RV10": the column is the pan-Census
  run's own, at its own n of 22, as in 1f.
- All 22 residuals changed and 15 of the 22 ranks; the Spearman correlation between the deposited and the
  corrected column is 0.94. Sixteen of the 22 types are in 1f's 17-type analysis set. The other four columns are
  the deposited ones, unchanged.

### How it was computed

- **Imported and called unchanged** from `analysis/redteam/gate1/test1f_atlas_variance.py`: `load`,
  `master_table_check`, `icc_mixedlm`, `icc1_anova`, `boot_icc`, `kendall_w` and the constants (seed 42, 2,000
  bootstrap resamples, 10,000 permutations, three optimizers). From
  `analysis/redteam/gate1/followup/v5_1f_statistics.py`: `w_incomplete` and its constants.
- **Mirrored,** because each `main()` writes its JSON beside the deposited script: 1f `main()` lines 154 to 235
  and V5 `main()` lines 41 to 75, line for line, with the columns (for 1f) and the 1f result (for V5) handed in.
  V5 receives the 1f result as the script stores it (the z-table rounded to four decimals).
- The same types, statistics and code: the 17-type analysis set, the 12-type complete block and the per-atlas
  type counts are identical in the two runs.

### Gate: passed

With the deposited columns the rerun was compared with every value in the two stored files.

| Stored file | Numbers compared | Largest difference | Other fields that differ |
|---|---:|---:|---|
| `analysis/redteam/gate1/test1f_atlas_variance.json` | 245 | 0 | none |
| `analysis/redteam/gate1/followup/v5_1f_statistics.json` | 34 | 0 | none |

### Old and new values

| Quantity | Old: deposited columns (stored 1f and V5, reproduced) | New: corrected pan-Census column |
|---|---|---|
| **ICC(type)**, REML, z scale, with the 95% bootstrap interval over types | **0.000 [0.000, 0.112]** | **0.000 [0.000, 0.087]** |
| Variance components: type, atlas, residual | 0.000, 0.000, 0.846 | 0.000, 0.000, 0.816 |
| Bootstrap resamples: completed, failed | 2,000, 0 | 2,000, 0 |
| ANOVA ICC(1), cross-check | −0.037 | −0.063 |
| ICC(type), rank/n scale (sensitivity) | 0.000 [0.000, 0.079] | 0.000 [0.000, 0.064] |
| Sensitivity: statsmodels' default L-BFGS alone, z scale | point 0.076; interval [0.0010, 0.114]; below the REML maximum in 1,911 of 2,000 resamples | point 0.092; interval [0.0026, 0.119]; below the REML maximum in 1,952 of 2,000 resamples |
| **Kendall's W**, complete block (12 types × 5 comparisons) | **W = 0.124**; χ² p = 0.81; **permutation p = 0.85** | **W = 0.103**; χ² p = 0.90; **permutation p = 0.92** |
| Kendall's W, all 17 types (V5; incomplete block) | W = 0.153; mean pairwise Spearman −0.059 over 10 pairs; permutation p = 0.73 | W = 0.142; mean pairwise Spearman −0.072 over 10 pairs; permutation p = 0.79 |
| **Top-set overlap** (top quartile, 4 per comparison; types in the top set of 3 or more) | observed 2 (hepatocyte, myeloid leukocyte); null mean 1.55 (SD 0.90); **permutation p = 0.51** | observed 1 (myeloid leukocyte); null mean 1.55 (SD 0.90); **permutation p = 0.89** |
| **Atlases in which the consensus is no better than the median single atlas** | **4 of 5** | **4 of 5** |
| Atlases in which the consensus beats the best single atlas | 0 of 5 | 0 of 5 |

Bold marks the four quantities the rule names. Full precision is in the JSON; the new intraclass correlation is
1.2e-09 (the variance attributed to type is 9.4e-10 against a residual variance of 0.816).

Leave-one-atlas-out, old and new. "Consensus" is the correlation of the held-out comparison with the consensus of
the others; "best" and "median" are over the single comparisons.

| Held-out | n | Consensus: old, new | Best single: old, new | Median single: old, new | Beats best: old, new | At or below the median: old, new |
|---|---:|---|---|---|---|---|
| primary | 17 | −0.012, −0.049 | +0.238 (pan-Census), +0.212 (pan-Census) | +0.168, +0.168 | no, no | yes, yes |
| Sun2023 | 15 | −0.089, −0.129 | +0.146 (primary), +0.146 (primary) | −0.026, −0.088 | no, no | yes, yes |
| PanSci | 15 | −0.225, −0.261 | +0.189 (primary), +0.189 (primary) | −0.186, −0.149 | no, no | yes, yes |
| CellHint level 0 | 15 | −0.136, −0.179 | +0.042 (Sun2023), +0.042 (Sun2023) | −0.131, −0.160 | no, no | yes, yes |
| pan-Census | 16 | +0.215, +0.103 | +0.238 (primary), +0.212 (primary) | −0.066, −0.084 | no, no | no, no |

The pan-Census column, deposited and corrected:

| Type | In the 17-type analysis set | Residual: deposited | corrected | Rank (1 = largest): deposited | corrected | z within the column: deposited | corrected |
|---|---|---:|---:|---:|---:|---:|---:|
| B cell | yes | 9.532 | 8.493 | 12 | 17 | −0.494 | −0.622 |
| CD4-positive, alpha-beta T cell | yes | 11.637 | 12.145 | 9 | 8 | −0.058 | +0.135 |
| CD8-positive, alpha-beta T cell | yes | 11.409 | 12.392 | 10 | 7 | −0.106 | +0.186 |
| T cell | yes | 11.169 | 10.229 | 11 | 11 | −0.155 | −0.262 |
| basal cell | no | 6.210 | 5.997 | 22 | 22 | −1.180 | −1.139 |
| endothelial cell | yes | 8.709 | 8.541 | 17 | 15 | −0.664 | −0.612 |
| epithelial cell | yes | 9.284 | 9.101 | 13 | 13 | −0.545 | −0.496 |
| fibroblast | yes | 9.041 | 8.887 | 15 | 14 | −0.595 | −0.540 |
| fibroblast of cardiac tissue | no | 25.401 | 27.121 | 1 | 1 | +2.787 | +3.238 |
| granulocyte | yes | 15.464 | 12.461 | 6 | 6 | +0.733 | +0.200 |
| hepatocyte | yes | 16.218 | 12.103 | 5 | 9 | +0.889 | +0.126 |
| macrophage | yes | 7.552 | 7.925 | 20 | 19 | −0.903 | −0.740 |
| mature NK T cell | no | 17.258 | 18.192 | 4 | 2 | +1.104 | +1.388 |
| mesenchymal stem cell | no | 9.169 | 8.524 | 14 | 16 | −0.569 | −0.616 |
| monocyte | yes | 8.196 | 8.125 | 18 | 18 | −0.770 | −0.698 |
| myeloid leukocyte | yes | 14.706 | 15.566 | 7 | 4 | +0.576 | +0.844 |
| natural killer cell | yes | 8.731 | 9.693 | 16 | 12 | −0.659 | −0.373 |
| neutrophil | yes | 18.500 | 17.106 | 2 | 3 | +1.360 | +1.163 |
| pancreatic ductal cell | no | 17.848 | 14.998 | 3 | 5 | +1.226 | +0.726 |
| plasma cell | yes | 12.090 | 10.968 | 8 | 10 | +0.035 | −0.109 |
| smooth muscle cell | yes | 6.321 | 6.492 | 21 | 21 | −1.157 | −1.037 |
| stromal cell | no | 7.790 | 7.812 | 19 | 20 | −0.854 | −0.763 |

### Facts for the adviser (no rule reads them)

1. **Top-set overlap fell from 2 types to 1.** The pan-Census top set was neutrophil, hepatocyte, granulocyte and
   myeloid leukocyte; with the corrected column it is neutrophil, myeloid leukocyte, granulocyte and CD8-positive,
   alpha-beta T cell. Hepatocyte is now in two top sets, not three. The other four top sets are unchanged.
2. **Every statistic moved away from agreement:** the interval of the intraclass correlation narrowed towards zero
   (upper end 0.112 to 0.087), both values of W fell, and every p rose.
3. **The reading still depends on reaching the REML maximum,** as Gate 1 recorded. statsmodels' default optimizer
   alone gives a point of 0.092 with an interval of [0.0026, 0.119]; it falls short of the REML maximum in 1,952
   of 2,000 resamples. The value the rule reads is the REML maximum over the three optimizers, as registered in 1f.
4. **1f's check against the deposited master table** reports identical ranks for four columns and, as expected,
   not for the corrected pan-Census column: `analysis/cross_reference/master_ranking_table.csv` still holds the
   deposited pan-Census ranks.
5. In the leave-one-atlas-out table the consensus is at or below the median single atlas in the same four
   held-out comparisons as before, and above it when pan-Census is held out (+0.103 against −0.084).

### Verdict

**RV17: gate passed (245 values of the stored 1f result and 34 of the stored V5 result reproduced with a largest difference of 0). The pan-Census column is the only one that changes; mouse lemur enters neither test. New values, which replace the old ones wherever the manuscript quotes them: intraclass correlation 0.000 with interval [0.000, 0.087] (old 0.000 [0.000, 0.112]); Kendall's W = 0.103, permutation p = 0.92 (old 0.124, p = 0.85), and over all 17 types W = 0.142, p = 0.79 (old 0.153, p = 0.73); top-set overlap p = 0.89 (old 0.51); the consensus is no better than the median single atlas in 4 of 5 atlases (old 4 of 5). Branch: first. The intraclass correlation rounds to 0.00, so the sentence "cell type accounts for none of the variance in rank" stays.**

---

## Summary, closing checks and commits

| Item | Gate | Result | Branch of the rule |
|---|---|---|---|
| RV19 (a), Andrews | passed | 16 of 720, **exact p = 0.0222** (stored 0.0242); obs/null 0.656 as the script defines it, 0.655 against the exact median | The exact p is reported; obs/null stays as the script defines it. Exact p below 0.05: "significant before correction only" stays |
| RV19 (b), within-human control | as registered **not met** (condition 1, by 3.3e-07; single precision); **passed under amendment 1** (1a, 1b and 2 hold) | 1 of 720, **exact p = 0.0014** (stored 1.0e-04); obs/null 0.275 either way | The exact p is reported; obs/null stays as the script defines it. Exact p below 0.05: said to clear its null |
| RV19 (c), Tabula Sapiens against Tabula Muris Senis | passed for the computation `scripts/09` uses; not met for the `scripts/15` computation (2.4e-08; 3.5e-05 against the deposit) | 2 of 720 in both, **exact p = 0.0028** (paper 0.0035, record 0.0023); obs/null 0.317, 0.316 against the exact median | From the gated computation: the exact p is reported; obs/null stays. Exact p below 0.05: said to clear its null. Amendment 1 keeps this branch |
| RV19 (d), S4 Fig control | passed | 6 of 720, **exact p = 0.0083** (stored 0.0088); obs/null 0.607 either way | The exact p is reported; obs/null stays. Exact p below 0.05: said to clear its null |
| RV18, pan-Census after adjustment | passed (V3's 0.668, 0.038, 0.761 and their intervals returned) | unadjusted +0.631 [+0.260, +0.839]; adjusted **+0.327 [−0.178, +0.696]** (reading A, V3's covariates as they are: the value reported, by amendment 2); reading B, +0.372 [−0.128, +0.721] (smaller of the four cell counts), is kept and not reported as the adjusted value | **k = 2 of 4**, under either reading |
| RV17, variance components | passed (245 and 34 stored values, largest difference 0) | ICC **0.000 [0.000, 0.087]** (old [0.000, 0.112]); W = 0.103, p = 0.92 (old 0.124, 0.85); top-set overlap p = 0.89 (old 0.51); consensus no better than the median single atlas in 4 of 5 (old 4 of 5) | First: the ICC rounds to 0.00, the sentence stays. The new values replace the old |
| L5(a) (in `LOOKUPS_brief7.md`) | none | no dataset of the 15 in a Tabula collection; no donor identifier shared with the primary cells; all 83,083 used cells normal | "Share neither original atlas" stays; the disease clause does not apply |

**RV19 (b) stopped and has been ruled.** As registered its gate cannot be met by `scripts/15`'s own arithmetic: in
RV9's run of that script the 12 identity draws are 3.3e-07 above the observed distance, because the script
computes in single precision. The test was first committed with its numbers and no branch named (`f526059`). The
adviser's amendment 1 to `PLAN.md` (`f937032`, committed alone with amendment 2) replaces condition 1 for such a
computation by 1a and 1b. Both hold on the values already computed, and so does condition 2: the gate is passed,
the exact p is 1/720 = 0.0014, and the control is said to clear its null. Nothing was rerun. The RV19 section and
its JSON were completed with the gate as amended and the verdict (`b92f65d`).

**Two questions that stopped nothing, both answered by the amendments.** RV19 (c): whether the branch may be named
from the computation that passes the gate while the second computation PLAN.md asks for does not (both give 2 of
720). Amendment 1: the branch stays the one named from the `scripts/04` computation, and the `scripts/15`
computation stays as computed. RV18: which of the two adjusted values is given for the pan-Census pair (the count
is 2 of 4 under both). Amendment 2: reading A, +0.327 [−0.178, +0.696]; recorded in the RV18 section and its JSON
(`1ed3d7b`).

No computed value changed after the ruling. No zip was rebuilt, as the ruling asks for none unless a value
changes; the zip in `~/Downloads` is that of the first close and does not hold the changes listed here.

Nothing else was stopped. Step 0 passed. The longest run was RV17 (223 s). Memory use was not measured; no
committed script of this brief reads an expression matrix.

**Checks after the last change.** Run after the ruling, when every file but this section, the notes and the command
log was final: `195 passed in 2.87s` (pytest) and `232/232 passed | 0 failed | 0 errors`
(`reproduce/validate.py`). They are the same as before the first change (`195 passed in 2.31s`, `232/232`) and as
at the first close of the session, before the ruling (`195 passed in 1.71s`, `232/232`).
`md5sum -c reproduce/MANUSCRIPT_MD5`: 3 of 3 OK. `git diff 86ddef5` outside `analysis/redteam/revision/`: no file
changed; within it no existing file changed but `PLAN.md`, which has 88 insertions (the brief 7 block, 66; the two
amendments, 22) and no deletion. After the ruling no test script changed and no test was rerun; the two JSON files
gained the keys named in their sections and lost nothing (`brief7_amendments_record.py`). Every quoted line in
this file (63) and in `LOOKUPS_brief7.md` (9) is a line of `PLAN.md`, and the verdict lines of RV19 (b) and RV18
are those of the two JSON files.

**Commits on `plosone-revision`** (local; no push, no tag, no rebase):

| Commit | Content |
|---|---|
| `06585c4` | `PLAN.md` with the brief 7 block, alone, before any script |
| `f526059` | RV19: script, JSON, results section; test (b) recorded as stopped |
| `6ff2bcc` | RV18: script, JSON, results section |
| `4c57e15` | RV17: script, JSON, results section |
| `49e02b7` | `LOOKUPS_brief7.md` with the four lookup scripts and their outputs, `l5a_pan_census_datasets.csv` among them |
| `aafebf1` | `IMPLEMENTATION_NOTES_brief7.md`, `COMMANDS_brief7.log`, this section as it stood with RV19 (b) stopped |
| `f937032` | `PLAN.md` with amendments 1 (RV19) and 2 (RV18), alone |
| `b92f65d` | RV19 (b): `brief7_amendments_record.py`; the gate as amended and the verdict, in the JSON and in the results section. No test script changed |
| `1ed3d7b` | RV18: reading A recorded as the reported value, in the JSON and in the results section |
| the commit that adds these lines | this section, `IMPLEMENTATION_NOTES_brief7.md` and `COMMANDS_brief7.log`, after the ruling |
