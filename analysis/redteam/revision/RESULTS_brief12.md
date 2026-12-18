# Brief 12: the numbers of the texts, read against the stored values

Addendum, 17 December 2026. The ten numbers that this file reports as not agreeing were corrected in the closing step of brief 11 (PLAN.md, block "Brief 11, closing step"). The two tables beside this file were then made again on the corrected texts and show no disagreement. The tables that this file reports are those of commit `fde0040`.

Paper PONE-D-26-42571, major revision. Brief of 14 December 2026, as pasted into the session (sha256 of the copy `41a182307e8a97670d345330aff5ff5fe850ded1ddd58bee1f0e8ba04137802d`). Clone `~/cellwarpnext/cellwarp`, branch `plosone-revision`. The brief began on the tip `a126d3a`. The plan block of the brief was committed first and alone (`c1124e8`). The script, the table of sources and the two output tables are in `fde0040`; this file and the command log are in the commit after it.

**This brief finds and reports. It corrects nothing.** No text, no input of a build, no script of the paper, no check, no test and no document was changed. Nothing was pushed, fetched, tagged or uploaded.

## At the head

### The two controls

Both controls have the outcome that the plan block fixes.

| Control | Number | Outcome fixed by the block | Outcome of the census | Value held against the number | Source |
|---|---|---|---|---|---|
| 1. S1 Text, line 106, "narrower in 19, by at most 0.035" | `0.035` | does not agree | does not agree | 0.03551710426091259: 0.03551710426091259 \<= 0.035 is false | `analysis/redteam/revision/rv6_bg_quoted_numbers.json`, `sides.recovered_counts.ontology_details.narrowing_exceptions` |
| 2. Manuscript, line 340, "0.755" | `0.755` | agrees | agrees | 0.7554621848739497, which point 1 gives as 0.755 | `output/validation/pca_sensitivity/pca_sensitivity_results.json`, `10.spearman_rho_vs_reference` |

Each control had its outcome from the first run of the census that reached its sentence, and in every run since; neither needed a correction of the script or of the table of sources. The script does not write its tables if a control has another outcome than the block fixes, and `--check` fails in that case; that provision was tried once on an altered copy of the table in the scratch folder, where control 1 was given the rule "at least" and the run stopped.

### Stop points

None of the three stop points was reached.

1. Step 0 held: the tip was `a126d3a`, no tracked file was modified and no file was untracked, the four texts and `ABSTRACT.txt` had the md5 of the brief, the two banners of the manuscript stood once each, and the four gates passed before the first change (232 of 232 checks, 506 tests passed, 30 of 30 pairs, 3 of 3 pins).
2. Both controls came to their outcomes.
3. No step needed the network, an analysis, a change of a tracked file outside rule 1, or anything public.

### Parts not reached

None. All 2,390 numbers of the four files have an outcome, in every part of the order that the brief gives for a session that cannot finish: the bounds and extremes of all four files; S1 Text and S2 Text; the Results, Table 1 and the legends; the Abstract, the Introduction and the Discussion; Materials and methods; the captions under "Supporting information"; the declarations. No number has an outcome without a source: the 1,496 numbers with one of the four outcomes of a reading each have a row of the table of sources with a file and a field.

### The outcomes

| File | numbers | agrees | agrees (tie) | does not agree | approximate, not the rounding | no source found | unchanged, not read again | not read |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Manuscript | 1,221 | 706 | 1 | 2 | 5 | 7 | 15 | 485 |
| S1 Text | 1,006 | 738 | 0 | 7 | 0 | 5 | 34 | 222 |
| S2 Text | 69 | 24 | 0 | 1 | 4 | 0 | 7 | 33 |
| Declarations | 94 | 7 | 0 | 0 | 1 | 1 | 0 | 85 |
| All four | 2,390 | 1,475 | 1 | 10 | 10 | 13 | 56 | 825 |

"Not read" is the outcome of a citation, a label, a date, a version or an identifier, and of a parameter outside a new or changed sentence.

### What does not agree, in one line each

10 numbers do not agree. The entries are in "Numbers that do not agree" below.

| File and line | As printed | Value held against it | Point of the reading rule | The rule gives |
|---|---|---|---|---|
| Manuscript, line 188 | `1.2%` | 1.20417872243991300 (per cent) | points 7, 5, 2 | 1.20417872243991300 \<= 1.2 is false |
| Manuscript, line 352 | `20` | 27 | points 7, 4 | 27 |
| S1 Text, line 100 | `0.974` | 0.97384591348593 | points 7, 2 | 0.97384591348593 \>= 0.974 is false |
| S1 Text, line 100 | `0.9%` | 0.67754077791718946048… (per cent) | points 7, 5 | 0.7 |
| S1 Text, line 106 | `0.035` | 0.03551710426091259 | points 7, 2 | 0.03551710426091259 \<= 0.035 is false |
| S1 Text, line 124 | `+0.80` | 0.7948817261477134 | point 1 | 0.79 |
| S1 Text, line 124 | `0.87` | 0.8649609219607093 | point 1 | 0.86 |
| S1 Text, line 132 | `+0.61` | 0.6046218487394959 | point 1 | 0.60 |
| S1 Text, line 132 | `+0.68` | 0.6747899159663866 | point 1 | 0.67 |
| S2 Text, line 13 | `1.2%` | 1.20417872243991300 (per cent) | points 7, 5, 2 | 1.20417872243991300 \<= 1.2 is false |

The 10 are of four kinds.

- 4 are bounds that the stored extreme passes when it is read in full: Manuscript, line 188 (`1.2%`); S1 Text, line 100 (`0.974`); S1 Text, line 106 (`0.035`); S2 Text, line 13 (`1.2%`). The two "at most 1.2%" rest on one stored value.
- In 4 the printed number is not the rounding of the stored value; it is the rounding of the stored value at three decimals: S1 Text, line 124 (`+0.80`, `0.87`); S1 Text, line 132 (`+0.61`, `+0.68`). For the first, the file stores 0.7948817261477134, which point 1 gives as 0.79, and 0.795 gives 0.80.
- In 1 the words of the sentence state another condition than the stored field with which the printed number agrees: S1 Text, line 100 (`0.9%`). The sentence says "below five types"; the record holds the share at five or fewer types.
- In 1 the words of a caption name another set than the column of the table with which the printed count agrees: Manuscript, line 352 (`20`).

### The other outcomes that are not "agrees"

- **Approximate, not the rounding: 10.** Six are the "ρ ≈ 0.45" of the simulation, in five sentences that say that the recovery peaks at that value (manuscript, lines 22, 98, 114 and 140; declarations, line 260: the largest stored median of the curve is 0.4604) and in one that gives it for the whole curve (manuscript, line 194). Three are the pooled correlations of S2 Text, line 13, where the printed value is that of one of three pairs. One is the "up to about 8-fold" of S2 Text, line 11 (the largest stored ratio is 8.71).
- **Agrees (tie): 1.** The second `0.16` of line 110 of the manuscript: the file stores 0.155, at three decimals.
- **No source found: 13.** 4 are the value 1 of the observed-to-null ratio at chance, which follows from the definition of the ratio and is stored nowhere (manuscript, lines 22, 49 and 340; declarations, line 260). The others: the counts 71 and 147 of the two wider ribosomal definitions (S1 Text, line 25, twice each); the "8e-16" of S1 Text, line 74; the power of 37% at ρ ≈ 0.30 (manuscript, line 95, two numbers); the 7,934 cells of line 164 of the manuscript; the "10+" epithelial subtypes of line 358.
- **Unchanged since submission, not read again: 56.** These are the results of unchanged sentences that state no bound or extreme and for which no check of gate 1, no entry of the closed inventory, no record of `figure_values.json` and no row of `CROSSWALK.md` names a file and a field. They are listed in "How the census was made".

### The ground rules

- Rule 1. The tracked changes are the plan block in `analysis/redteam/revision/PLAN.md` and six new files in `analysis/redteam/revision/`: `brief12_numbers_census.py`, `brief12_numbers_sources.csv`, `brief12_numbers_census.csv`, `brief12_numbers_census.json`, this file, and `COMMANDS_brief12.log`. No other tracked file changed.
- Rule 2. No analysis was run, and no figure or table was built. The script reads stored values; where a sentence implies arithmetic it applies a formula to stored values (287 numbers, point 7). Three uses of that go beyond a field of a record, and I name them so that the adviser can judge them: for 84 numbers the stored count is the number of rows of a stored table or of the entries of a stored list; for 2 numbers of line 100 of S1 Text an extreme and a share are taken over the rows of the stored per-gene table `analysis/conserved_contribution/breadth_per_gene.csv`; and the "300 words" of the declarations are the words of the abstract in `docs/submission/plosone/ABSTRACT.txt`, counted.
- Rule 3. No network request, no package, no window application. Nothing in `~/Downloads` was changed or moved; the send-back adds two new files there. `~/plos_submission/` was not opened, and no git command ran in `~/cellwarp`.
- Rule 4. The basal-ganglia repository was read, and only read. 6 numbers of the census, all in the manuscript (lines 68, 186, 188), have their source there, in 3 files: `analysis/bg/layer2_analyze.py`, `analysis/bg/layer2_covariance.py`, `analysis/bg/results/l2resid_results_Human_Mouse.json`. That repository stands at `1dc8263` (2026-12-14) with no modified and no untracked file, read when this file was written. Three git commands ran there, each with optional locks off and none of them one that writes: `ls-files`, by the script at each run, to make sure that a file it reads there is tracked; and `log -1` and `status --porcelain --branch`, to record the state. Look-up commands of the session also read there: a listing of its top folder, searches of its files by name and by fixed strings, and readings of scripts and of a result file under `analysis/bg/`. Nothing was written into it.
- Rule 5. The four gates before the first change: 232 of 232 checks, 506 tests passed, 30 of 30 pairs, 3 of 3 pins. With the four files of the census in place, before their commit: 232 of 232 checks, 506 tests passed, 30 of 30 pairs, 3 of 3 pins. The run after the last commit follows the commit of this file and of the command log, and neither can hold it: the closing block of the log says what runs, and the outcome is in the message for the adviser.
- Rule 6. Every stored value was read by the script from the file at the tip. Where a registry or an earlier record of the revision says that a number agrees, the census took from it the file and the field and nothing else.
- Rule 7. The commands are in `COMMANDS_brief12.log`.

## Counts: kind against outcome

### Manuscript (`docs/submission/plosone/manuscript_combined.txt`)

| Kind | numbers | agrees | agrees (tie) | does not agree | approximate, not the rounding | no source found | unchanged, not read again | not read |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| citation | 63 | 0 | 0 | 0 | 0 | 0 | 0 | 63 |
| label | 215 | 0 | 0 | 0 | 0 | 0 | 0 | 215 |
| date, version or identifier | 117 | 0 | 0 | 0 | 0 | 0 | 0 | 117 |
| parameter | 225 | 131 | 0 | 0 | 0 | 4 | 0 | 90 |
| result | 601 | 575 | 1 | 2 | 5 | 3 | 15 | 0 |
| all kinds | 1,221 | 706 | 1 | 2 | 5 | 7 | 15 | 485 |

409 lines (the reference list, lines 251 to 331, is not read), 703 sentences, 411 of them with a number, 250 of those new or changed against `4b2d14b`. 799 numbers stand in new or changed sentences and 463 in sentences that state a bound or an extreme.

### S1 Text (`docs/submission/plosone/S1_Text.txt`)

| Kind | numbers | agrees | agrees (tie) | does not agree | approximate, not the rounding | no source found | unchanged, not read again | not read |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| citation | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 4 |
| label | 103 | 0 | 0 | 0 | 0 | 0 | 0 | 103 |
| date, version or identifier | 64 | 0 | 0 | 0 | 0 | 0 | 0 | 64 |
| parameter | 112 | 61 | 0 | 0 | 0 | 0 | 0 | 51 |
| result | 723 | 677 | 0 | 7 | 0 | 5 | 34 | 0 |
| all kinds | 1,006 | 738 | 0 | 7 | 0 | 5 | 34 | 222 |

148 lines, 345 sentences, 240 of them with a number, 135 of those new or changed against `4b2d14b`. 664 numbers stand in new or changed sentences and 461 in sentences that state a bound or an extreme.

### S2 Text (`docs/submission/plosone/S2_Text.txt`)

| Kind | numbers | agrees | agrees (tie) | does not agree | approximate, not the rounding | no source found | unchanged, not read again | not read |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| citation | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| label | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| date, version or identifier | 21 | 0 | 0 | 0 | 0 | 0 | 0 | 21 |
| parameter | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| result | 36 | 24 | 0 | 1 | 4 | 0 | 7 | 0 |
| all kinds | 69 | 24 | 0 | 1 | 4 | 0 | 7 | 33 |

17 lines, 41 sentences, 18 of them with a number, 3 of those new or changed against `4b2d14b`. 17 numbers stand in new or changed sentences and 21 in sentences that state a bound or an extreme.

### Declarations (`docs/declarations.txt`)

| Kind | numbers | agrees | agrees (tie) | does not agree | approximate, not the rounding | no source found | unchanged, not read again | not read |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| citation | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| label | 18 | 0 | 0 | 0 | 0 | 0 | 0 | 18 |
| date, version or identifier | 57 | 0 | 0 | 0 | 0 | 0 | 0 | 57 |
| parameter | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| result | 8 | 7 | 0 | 0 | 1 | 0 | 0 | 0 |
| all kinds | 94 | 7 | 0 | 0 | 1 | 1 | 0 | 85 |

260 lines, 128 sentences, 47 of them with a number, 19 of those new or changed against `4b2d14b`. 42 numbers stand in new or changed sentences and 10 in sentences that state a bound or an extreme.

### All four files

| Kind | numbers | agrees | agrees (tie) | does not agree | approximate, not the rounding | no source found | unchanged, not read again | not read |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| citation | 77 | 0 | 0 | 0 | 0 | 0 | 0 | 77 |
| label | 346 | 0 | 0 | 0 | 0 | 0 | 0 | 346 |
| date, version or identifier | 259 | 0 | 0 | 0 | 0 | 0 | 0 | 259 |
| parameter | 340 | 192 | 0 | 0 | 0 | 5 | 0 | 143 |
| result | 1,368 | 1,283 | 1 | 10 | 10 | 8 | 56 | 0 |
| all kinds | 2,390 | 1,475 | 1 | 10 | 10 | 13 | 56 | 825 |

## Numbers that do not agree

One entry each. No wording is proposed.

**D1. Manuscript, line 188: `1.2%`**

- Sentence: On the recovered counts that component is already negligible in the primate pairs before the projection (correlation of loading with transcript length −0.03 to 0.00; at most 1.2% of the loading's squared norm along either length direction), so the conserved axis is nearly orthogonal to the length direction.
- Number as printed: `1.2%`. Kind: result. The sentence is new or changed against the paper as submitted; it states a bound or an extreme.
- Source: `analysis/redteam/revision/l5c_loading_length_definition.json`, field `trees.recovered_counts_mirror`
- Stored: a record with 3 keys
- Value held against the number, at the precision stored: 1.20417872243991300
- Rule: point 7 (derived from the stored values by the formula); point 5 (a percentage: 100 times the stored fraction); point 2 (a bound, read literally at full precision: at most). Formula: `max(v['by_transform']['logc'][ln]['share_of_squared_norm_along_the_removed_direction_baseline_loading'] for v in x1.values() for ln in ('transcript', 'span'))`
- The rule gives: 1.20417872243991300 \<= 1.2 is false
- Note: the largest of the six stored shares: three primate pairs by the two length directions, lengths in the centered-log form, loading before the projection (Human-Marmoset, genomic span); the joint direction, which the sentence of the manuscript does not name, has 1.30%

**D2. Manuscript, line 352: `20`**

- Sentence: Sheet 2: Cross-atlas ranking consistency master table (7 datasets, primary plus 6 replications/extensions; 20 types in ≥2 datasets).
- Number as printed: `20`. Kind: result. The sentence is unchanged since submission; it states a bound or an extreme.
- Source: `docs/submission/plosone/revision/tables/S1_Table.xlsx`, field `sheets.{Cross-Atlas Ranking}.table`
- Stored: 36 entries
- Value held against the number, at the precision stored: 27
- Rule: point 7 (derived from the stored values by the formula); point 4 (a count). Formula: `sum(1 for r in x1[1:] if sum(1 for c in r[1:8] if c is not None and c != '--' and c != '') >= 2)`
- The rule gives: 27
- Note: the types with a rank in at least two of the seven rank columns of the sheet, the primary counted, as the caption counts the datasets; the column n\_replications of the sheet is at 2 or more for 20 types, which are the types with at least two replications (the n of rv13; CROSSWALK, Section 3, row "n in ≥2 replications")

**D3. S1 Text, line 100: `0.974`**

- Sentence: C carries no detection-breadth filter: it is computed on every ortholog with a defined correlation, so a gene present in few centroids can reach a large \|C\| on little evidence, and Fig 5A's terminal histogram bin holds 221 orthologs at C ≥ 0.974.
- Number as printed: `0.974`. Kind: result. The sentence is unchanged since submission; it states a bound or an extreme.
- Source: `analysis/conserved_contribution/breadth_sensitivity_results.json`, field `figure_5A_terminal_bin.lower_edge`; `analysis/conserved_contribution/breadth_per_gene.csv`, field `rows[*].C_pearson`
- Stored: 0.9738335417259514 ;; 15940 values, from -0.5670391587885288 to 0.9999500281753492
- Value held against the number, at the precision stored: 0.97384591348593
- Rule: point 7 (derived from the stored values by the formula); point 2 (a bound, read literally at full precision: at least). Formula: `min(v for v in x2 if v >= x1)`
- The rule gives: 0.97384591348593 \>= 0.974 is false
- Note: the smallest stored C of the 221 genes of the last bin, whose lower edge is 0.9738335417259514; the per-gene table holds 220 genes at 0.974 or above

**D4. S1 Text, line 100: `0.9%`**

- Sentence: Breadth and C are positively correlated (Spearman 0.250, n = 15,940), so sparsely detected genes sit predominantly at negative C rather than at the conserved extreme; the 221 genes in that bin have median breadth 26 of 35, with 1.8% detected in three or fewer types against a base rate of 1.6%, and the conserved set (C ≥ Q75 = 0.592, 3,985 genes) has median breadth 35, with 0.9% below five types.
- Number as printed: `0.9%`. Kind: result. The sentence is unchanged since submission; it states a bound or an extreme.
- Source: `analysis/conserved_contribution/breadth_sensitivity_results.json`, field `conserved_set.q75_of_C`; `analysis/conserved_contribution/breadth_per_gene.csv`, field `rows[*].C_pearson`; `analysis/conserved_contribution/breadth_per_gene.csv`, field `rows[*].breadth_min`
- Stored: 0.5918600112339998 ;; 15940 values, from -0.5670391587885288 to 0.9999500281753492 ;; 15940 values, from 1 to 35
- Value held against the number, at the precision stored: 0.67754077791718946048…
- Rule: point 7 (derived from the stored values by the formula); point 5 (a percentage: 100 times the stored fraction). Formula: `D(sum(1 for c, b in zip(x2, x3) if c >= x1 and b < 5)) / sum(1 for c in x2 if c >= x1)`
- The rule gives: 0.7
- Note: read as the sentence words it: "below five types" is four or fewer, and the stored per-gene table has 27 such genes among the 3,985 of the conserved set (C at or above the stored Q75); the record itself holds the share at five or fewer types (conserved\_set.frac\_breadth\_min\_le\_5: 34 of 3,985, 0.8532%), which rounds to the printed 0.9%, and no share at four or fewer

**D5. S1 Text, line 106: `0.035`**

- Sentence: The observed-minus-null margin is wider under restriction than in the full set in 17 of those 36 cells and narrower in 19, by at most 0.035.
- Number as printed: `0.035`. Kind: result. The sentence is new or changed against the paper as submitted; it states a bound or an extreme.
- Source: `analysis/redteam/revision/rv6_bg_quoted_numbers.json`, field `sides.recovered_counts.ontology_details.narrowing_exceptions`
- Stored: 19 values, from -0.03551710426091259 to -0.0011699206678336682
- Value held against the number, at the precision stored: 0.03551710426091259
- Rule: point 7 (derived from the stored values by the formula); point 2 (a bound, read literally at full precision: at most). Formula: `max(abs(v) for v in x1)`
- The rule gives: 0.03551710426091259 \<= 0.035 is false
- Note: control 1 of the plan block; the largest of the 19 stored narrowings of the margin (restricted minus full set), as a size

**D6. S1 Text, line 124: `+0.80`**

- Sentence: With genes standardized over those 14 types the correlations are +0.29 in human (95% CI −0.32 to +0.73) and +0.43 in mouse (−0.17 to +0.80).
- Number as printed: `+0.80`. Kind: result. The sentence is new or changed against the paper as submitted; it states a bound or an extreme.
- Source: `analysis/redteam/revision/rv16_same_species_baseline.json`, field `reading_rule.by_convention.primary_on_common_types.mouse.fisher_ci95.1`
- Stored: 0.7948817261477134
- Value held against the number, at the precision stored: 0.7948817261477134
- Rule: point 1 (rounding to the decimals, or to the significant digits, of the printed number)
- The rule gives: 0.79
- Note: the upper end of the Fisher interval of the mouse baseline with genes standardized over the common types; the same value stands under step2\_3\_independent\_same\_species\_baselines.mouse.by\_measure.pearson\_dist\_genestd.primary\_on\_common\_types.fisher\_ci95

**D7. S1 Text, line 124: `0.87`**

- Sentence: With genes standardized over all 35 types they are +0.60 in human (0.06 to 0.87; significant before correction only) and +0.24 in mouse (−0.36 to +0.70).
- Number as printed: `0.87`. Kind: result. The sentence is new or changed against the paper as submitted; it states a bound or an extreme.
- Source: `analysis/redteam/revision/rv16_same_species_baseline.json`, field `reading_rule.by_convention.primary_on_35_types.human.fisher_ci95.1`
- Stored: 0.8649609219607093
- Value held against the number, at the precision stored: 0.8649609219607093
- Rule: point 1 (rounding to the decimals, or to the significant digits, of the printed number)
- The rule gives: 0.86
- Note: the upper end of the Fisher interval of the human baseline with genes standardized over the 35 types; the same value stands under step2\_3\_independent\_same\_species\_baselines.human.by\_measure.pearson\_dist\_genestd.primary\_on\_35\_types.fisher\_ci95

**D8. S1 Text, line 132: `+0.61`**

- Sentence: With all cells, recovery under the three designs is +0.24, −0.39 and +0.29 for the Procrustes residual; +0.91, +0.78 and +0.59 for the rank-correlation distance; +0.83, −0.65 and +0.38 for the gene-standardized distance; +0.61, +0.68 and +0.38 for the raw correlation distance; and +0.63, +0.83 and +0.37 for the Euclidean distance.
- Number as printed: `+0.61`. Kind: result. The sentence is new or changed against the paper as submitted; it states no bound or extreme.
- Source: `analysis/redteam/gate1/followup/v4_plant_mechanics.json`, field `recovery_table.random_direction.2000.pearson_dist.median`
- Stored: 0.6046218487394959
- Value held against the number, at the precision stored: 0.6046218487394959
- Rule: point 1 (rounding to the decimals, or to the significant digits, of the printed number)
- The rule gives: 0.60
- Note: the median over the 20 replicates with all cells; the gate 2 benchmark holds the same value (ts\_reference.profile.random\_direction.m.pearson\_dist), and so does test1d\_plant\_recover.json (summary.random\_direction.2000.rho\_pearson\_dist.median)

**D9. S1 Text, line 132: `+0.68`**

- Sentence: With all cells, recovery under the three designs is +0.24, −0.39 and +0.29 for the Procrustes residual; +0.91, +0.78 and +0.59 for the rank-correlation distance; +0.83, −0.65 and +0.38 for the gene-standardized distance; +0.61, +0.68 and +0.38 for the raw correlation distance; and +0.63, +0.83 and +0.37 for the Euclidean distance.
- Number as printed: `+0.68`. Kind: result. The sentence is new or changed against the paper as submitted; it states no bound or extreme.
- Source: `analysis/redteam/gate1/followup/v4_plant_mechanics.json`, field `recovery_table.identity_axis.2000.pearson_dist.median`
- Stored: 0.6747899159663866
- Value held against the number, at the precision stored: 0.6747899159663866
- Rule: point 1 (rounding to the decimals, or to the significant digits, of the printed number)
- The rule gives: 0.67
- Note: the median over the 20 replicates with all cells; the gate 2 benchmark holds the same value (ts\_reference.profile.identity\_axis.m.pearson\_dist), and so does test1d\_plant\_recover.json (summary.identity\_axis.2000.rho\_pearson\_dist.median)

**D10. S2 Text, line 13: `1.2%`**

- Sentence: The signed loadings carry almost no component along the length direction (at most 1.2% of their squared norm), and removing that component leaves the compression unchanged. The association of loading size with length is not removed by it.
- Number as printed: `1.2%`. Kind: result. The sentence is new or changed against the paper as submitted; it states a bound or an extreme.
- Source: `analysis/redteam/revision/l5c_loading_length_definition.json`, field `trees.recovered_counts_mirror`
- Stored: a record with 3 keys
- Value held against the number, at the precision stored: 1.20417872243991300
- Rule: point 7 (derived from the stored values by the formula); point 5 (a percentage: 100 times the stored fraction); point 2 (a bound, read literally at full precision: at most). Formula: `max(v['by_transform']['logc'][ln]['share_of_squared_norm_along_the_removed_direction_baseline_loading'] for v in x1.values() for ln in ('transcript', 'span'))`
- The rule gives: 1.20417872243991300 \<= 1.2 is false
- Note: the largest of the six stored shares: three primate pairs by the two length directions, lengths in the centered-log form, loading before the projection (Human-Marmoset, genomic span); the joint direction, which the sentence of the manuscript does not name, has 1.30%

## "Approximate, not the rounding", and the tie

A value that the sentence marks as approximate ("about", "roughly", "nearly", "≈", "~") and that is not the rounding of the stored value is no disagreement by point 6 of the reading rule. The tie is a stored value that lies at a midpoint, where point 1 lets either neighbour agree.

**A1. Manuscript, line 22: `0.45`**

- Sentence: In a calibrated simulation of the pipeline, rank recovery peaks at ρ ≈ 0.45 and does not rise with more cells.
- Number as printed: `0.45`. Kind: result. The sentence is new or changed against the paper as submitted; it states a bound or an extreme.
- Source: `analysis/redteam/revision/fig4c_simulation_replicates.json`, field `conditions[*curve=calibrated signal].median_rho`
- Stored: \[0.46036414565826334, 0.4494397759103642, 0.43795518207282913, 0.4354341736694678\]
- Value held against the number, at the precision stored: 0.46036414565826334
- Rule: point 6 (an approximate value, held to point 1); point 3 (the largest stored value of the set that the sentence names)
- The rule gives: 0.46
- Note: the sentence says that the recovery peaks at this value: the largest of the four stored medians of the curve at the calibrated signal, that at 50 cells per type (0.4604); gate 1, check 61, reads the point at 200 cells per type (0.4494), which rounds to 0.45

**A2. Manuscript, line 98: `0.45`**

- Sentence: (C) A plant-and-recover simulation of the pipeline: at the calibrated signal, recovery of the planted ranking peaks at ρ ≈ 0.45 and does not rise as more cells are sampled (50–2,000; three signal levels shown).
- Number as printed: `0.45`. Kind: result. The sentence is new or changed against the paper as submitted; it states a bound or an extreme.
- Source: `analysis/redteam/revision/fig4c_simulation_replicates.json`, field `conditions[*curve=calibrated signal].median_rho`
- Stored: \[0.46036414565826334, 0.4494397759103642, 0.43795518207282913, 0.4354341736694678\]
- Value held against the number, at the precision stored: 0.46036414565826334
- Rule: point 6 (an approximate value, held to point 1); point 3 (the largest stored value of the set that the sentence names)
- The rule gives: 0.46
- Note: the sentence says that the recovery peaks at this value: the largest of the four stored medians of the curve at the calibrated signal, that at 50 cells per type (0.4604); figure\_values.json, Fig 4C, names the point at 200 cells per type (0.4494), which is drawn as 0.45

**A3. Manuscript, line 114: `0.45` (occurrence 1 of 2 in the line)**

- Sentence: But recovery of the planted order peaks at ρ ≈ 0.45 and does not rise as more cells are sampled, from 50 to 2,000 per type (Fig 4C).
- Number as printed: `0.45`. Kind: result. The sentence is new or changed against the paper as submitted; it states a bound or an extreme.
- Source: `analysis/redteam/revision/fig4c_simulation_replicates.json`, field `conditions[*curve=calibrated signal].median_rho`
- Stored: \[0.46036414565826334, 0.4494397759103642, 0.43795518207282913, 0.4354341736694678\]
- Value held against the number, at the precision stored: 0.46036414565826334
- Rule: point 6 (an approximate value, held to point 1); point 3 (the largest stored value of the set that the sentence names)
- The rule gives: 0.46
- Note: the sentence says that the recovery peaks at this value: the largest of the four stored medians of the curve at the calibrated signal, that at 50 cells per type (0.4604); gate 1, check 61, reads the point at 200 cells per type (0.4494), which rounds to 0.45

**A4. Manuscript, line 140: `0.45`**

- Sentence: In a simulation of the pipeline, under a 500-gene Gaussian model calibrated to one summary statistic of the data, recovery of a planted ranking peaks at ρ ≈ 0.45 and does not rise as more cells are sampled; that value is a property of the model and its calibration, not a constant of the data.
- Number as printed: `0.45`. Kind: result. The sentence is new or changed against the paper as submitted; it states a bound or an extreme.
- Source: `analysis/redteam/revision/fig4c_simulation_replicates.json`, field `conditions[*curve=calibrated signal].median_rho`
- Stored: \[0.46036414565826334, 0.4494397759103642, 0.43795518207282913, 0.4354341736694678\]
- Value held against the number, at the precision stored: 0.46036414565826334
- Rule: point 6 (an approximate value, held to point 1); point 3 (the largest stored value of the set that the sentence names)
- The rule gives: 0.46
- Note: the sentence says that the recovery peaks at this value: the largest of the four stored medians of the curve at the calibrated signal, that at 50 cells per type (0.4604); gate 1, check 61, reads the point at 200 cells per type (0.4494), which rounds to 0.45

**A5. Manuscript, line 194: `0.45` (occurrence 1 of 2 in the line)**

- Sentence: Re-sampling the same synthetic centroids gave a within-atlas test–retest of ρ = 0.994, the in-silico analog of the within-atlas stability seen in the real data when cells are resampled. Recovery of the planted ranking, by contrast, Spearman ρ between planted and recovered orders, reached ρ ≈ 0.45 at the calibrated signal and did not rise with cells sampled per type (50–2,000).
- Number as printed: `0.45`. Kind: result. The sentence is new or changed against the paper as submitted; it states a bound or an extreme.
- Source: `analysis/redteam/revision/fig4c_simulation_replicates.json`, field `conditions[*curve=calibrated signal].median_rho`
- Stored: \[0.46036414565826334, 0.4494397759103642, 0.43795518207282913, 0.4354341736694678\]
- Value held against the number, at the precision stored: 0.46036414565826334 ;; 0.4494397759103642 ;; 0.43795518207282913 ;; 0.4354341736694678
- Rule: point 6 (an approximate value, held to point 1); each of the stored values is held against the number
- The rule gives: 0.46 ;; 0.45 ;; 0.44
- Note: the four medians of the calibrated curve, at 50, 200, 500 and 2,000 cells per type (0.460, 0.449, 0.438, 0.435): the sentence gives one approximate value for the curve

**A6. S2 Text, line 11: `8`**

- Sentence: We do not treat that as evidence of incommensurability, because asymmetries of comparable and greater magnitude, up to about 8-fold, occur between species within the whole-cell analysis itself (S6 Table).
- Number as printed: `8`. Kind: result. The sentence is unchanged since submission; it states a bound or an extreme.
- Source: `docs/submission/plosone/revision/tables/S6_Table.xlsx`, field `sheets.{CPC1_summary}.rows[*].human_CPC1_var_explained`; `docs/submission/plosone/revision/tables/S6_Table.xlsx`, field `sheets.{CPC1_summary}.rows[*].mouse_CPC1_var_explained`
- Stored: 36 entries ;; 36 entries
- Value held against the number, at the precision stored: 8.7115869017632241814…
- Rule: point 7 (derived from the stored values by the formula); point 2 (a bound, read literally at full precision: at most); point 6 (an approximate value, held to point 1). Formula: `max(max(h/m, m/h) for h, m in zip(x1, x2) if h is not None and m is not None)`
- The rule gives: 8.7115869017632241814… \<= 8 is false
- Note: S6 Table, which the sentence cites: the largest ratio between the two species of the share of variance on the leading axis, over the 35 types (fibroblast, 69.17 against 7.94; the table stores two decimals)

**A7. S2 Text, line 13: `0.41`**

- Sentence: Consistent with that, in the same-protocol primate atlas the magnitude of the CPC1 gene loading correlates with gene length (pooled Spearman ρ ≈ 0.41 for canonical transcript length and ≈ 0.58 for genomic span, with per-type p \< 0.05 in every type), attenuating to ρ ≈ 0.19 under per-gene standardization.
- Number as printed: `0.41`. Kind: result. The sentence is new or changed against the paper as submitted; it states a bound or an extreme.
- Source: `analysis/redteam/revision/rv6_bg_quoted_numbers.json`, field `sides.recovered_counts.length_regression.Human_Macaque.W0_unscaled.canonical_transcript_length.pooled_rho`; `analysis/redteam/revision/rv6_bg_quoted_numbers.json`, field `sides.recovered_counts.length_regression.Human_Marmoset.W0_unscaled.canonical_transcript_length.pooled_rho`; `analysis/redteam/revision/rv6_bg_quoted_numbers.json`, field `sides.recovered_counts.length_regression.Macaque_Marmoset.W0_unscaled.canonical_transcript_length.pooled_rho`
- Stored: 0.4132325295581829 ;; 0.3987629527244023 ;; 0.4083030983118823
- Value held against the number, at the precision stored: 0.4132325295581829 ;; 0.3987629527244023 ;; 0.4083030983118823
- Rule: point 6 (an approximate value, held to point 1); each of the stored values is held against the number
- The rule gives: 0.41 ;; 0.40
- Note: rv6, statements 18a and 18c: the pooled correlation of each of the three pairs; the values of Human-Macaque round to the printed one

**A8. S2 Text, line 13: `0.58`**

- Sentence: Consistent with that, in the same-protocol primate atlas the magnitude of the CPC1 gene loading correlates with gene length (pooled Spearman ρ ≈ 0.41 for canonical transcript length and ≈ 0.58 for genomic span, with per-type p \< 0.05 in every type), attenuating to ρ ≈ 0.19 under per-gene standardization.
- Number as printed: `0.58`. Kind: result. The sentence is new or changed against the paper as submitted; it states a bound or an extreme.
- Source: `analysis/redteam/revision/rv6_bg_quoted_numbers.json`, field `sides.recovered_counts.length_regression.Human_Macaque.W0_unscaled.genomic_span.pooled_rho`; `analysis/redteam/revision/rv6_bg_quoted_numbers.json`, field `sides.recovered_counts.length_regression.Human_Marmoset.W0_unscaled.genomic_span.pooled_rho`; `analysis/redteam/revision/rv6_bg_quoted_numbers.json`, field `sides.recovered_counts.length_regression.Macaque_Marmoset.W0_unscaled.genomic_span.pooled_rho`
- Stored: 0.5840658324114181 ;; 0.564144442800162 ;; 0.5626458859483322
- Value held against the number, at the precision stored: 0.5840658324114181 ;; 0.564144442800162 ;; 0.5626458859483322
- Rule: point 6 (an approximate value, held to point 1); each of the stored values is held against the number
- The rule gives: 0.58 ;; 0.56
- Note: rv6, statements 18a and 18c: the pooled correlation of each of the three pairs; the values of Human-Macaque round to the printed one

**A9. S2 Text, line 13: `0.19`**

- Sentence: Consistent with that, in the same-protocol primate atlas the magnitude of the CPC1 gene loading correlates with gene length (pooled Spearman ρ ≈ 0.41 for canonical transcript length and ≈ 0.58 for genomic span, with per-type p \< 0.05 in every type), attenuating to ρ ≈ 0.19 under per-gene standardization.
- Number as printed: `0.19`. Kind: result. The sentence is new or changed against the paper as submitted; it states a bound or an extreme.
- Source: `analysis/redteam/revision/rv6_bg_quoted_numbers.json`, field `sides.recovered_counts.length_regression.Human_Macaque.W2_schemeB.canonical_transcript_length.pooled_rho`; `analysis/redteam/revision/rv6_bg_quoted_numbers.json`, field `sides.recovered_counts.length_regression.Human_Marmoset.W2_schemeB.canonical_transcript_length.pooled_rho`; `analysis/redteam/revision/rv6_bg_quoted_numbers.json`, field `sides.recovered_counts.length_regression.Macaque_Marmoset.W2_schemeB.canonical_transcript_length.pooled_rho`
- Stored: 0.1894240484447219 ;; 0.1640549622326449 ;; 0.15260227576213065
- Value held against the number, at the precision stored: 0.1894240484447219 ;; 0.1640549622326449 ;; 0.15260227576213065
- Rule: point 6 (an approximate value, held to point 1); each of the stored values is held against the number
- The rule gives: 0.19 ;; 0.16 ;; 0.15
- Note: rv6, statements 18a and 18c: the pooled correlation of each of the three pairs; the values of Human-Macaque round to the printed one

**A10. Declarations, line 260: `0.45`**

- Sentence: In a calibrated simulation of the pipeline, rank recovery peaks at ρ ≈ 0.45 and does not rise with more cells.
- Number as printed: `0.45`. Kind: result. The sentence is new or changed against the paper as submitted; it states a bound or an extreme.
- Source: `analysis/redteam/revision/fig4c_simulation_replicates.json`, field `conditions[*curve=calibrated signal].median_rho`
- Stored: \[0.46036414565826334, 0.4494397759103642, 0.43795518207282913, 0.4354341736694678\]
- Value held against the number, at the precision stored: 0.46036414565826334
- Rule: point 6 (an approximate value, held to point 1); point 3 (the largest stored value of the set that the sentence names)
- The rule gives: 0.46
- Note: the sentence says that the recovery peaks at this value: the largest of the four stored medians of the curve at the calibrated signal, that at 50 cells per type (0.4604); gate 1, check 61, reads the point at 200 cells per type (0.4494), which rounds to 0.45

**T1. Manuscript, line 110: `0.16` (occurrence 2 of 2 in the line)**

- Sentence: Second, rankings from different measures do not agree with one another on identical data: the Procrustes ranking correlates at 0.16 with the raw-correlation ranking and at 0.16 with the gene-standardized one, and those two correlate at 0.08.
- Number as printed: `0.16`. Kind: result. The sentence is new or changed against the paper as submitted; it states no bound or extreme.
- Source: `analysis/redteam/gate1/followup/v3_divergence_vs_distinctiveness.json`, field `spearman_among_metrics.{pearson_dist_genestd~procrustes_residual}`
- Stored: 0.155
- Value held against the number, at the precision stored: 0.155
- Rule: point 1 (rounding to the decimals, or to the significant digits, of the printed number)
- The rule gives: 0.16 (the stored value lies at a midpoint)
- Note: stored at three decimals, as 0.155, which lies at the midpoint; analysis/redteam/gate1/gate1\_genespace\_concordance\_results.json holds the same value under within\_atlas\_agreement\_vs\_procrustes

## No source found

The note of each entry says where I looked. Nothing was guessed: a number here has no outcome of a reading.

**N1. Manuscript, line 22: `1`**

- Sentence: In human and mouse, the configuration is conserved far beyond chance: cross-species disparity is 0.52 times the null median (1 = chance; p \< 10⁻⁶).
- Number as printed: `1`. Kind: parameter. The sentence is new or changed against the paper as submitted; it states a bound or an extreme.
- Note: no source found: the value of the ratio at chance follows from its definition, the observed distance over the median of the null; no script and no record holds it as a setting (looked in analysis/permutation\_1M/results\_1M.json, in the records of Fig 1 in figure\_values.json, and in the tracked scripts for a line drawn at 1 in the script of that figure)

**N2. Manuscript, line 49: `1`**

- Sentence: Chance is 1.
- Number as printed: `1`. Kind: parameter. The sentence is new or changed against the paper as submitted; it states no bound or extreme.
- Note: no source found: the value of the ratio at chance follows from its definition, the observed distance over the median of the null; no script and no record holds it as a setting (looked in analysis/permutation\_1M/results\_1M.json, in the records of Fig 1 in figure\_values.json, and in the tracked scripts for a line drawn at 1 in the script of that figure)

**N3. Manuscript, line 95: `37%`**

- Sentence: No single pre-specified factor we tested explains the ranking (network centrality, sequence conservation, expression-level confounds, and others; S1 Table, S1 Text), although at 35 types those tests have roughly 37% power against a correlation of 0.30 and so rule out strong rather than moderate associations.
- Number as printed: `37%`. Kind: result. The sentence is new or changed against the paper as submitted; it states no bound or extreme.
- Note: no source found: no tracked file stores a power at 35 types and no tracked script computes one for a correlation (looked for files named for a power computation, for scripts that compute one, and for the value in the index of stored values; the power curve of analysis/simulation\_study is that of the simulated permutation test, another quantity); S1 Text, line 62, states the same number in a sentence unchanged since submission

**N4. Manuscript, line 95: `0.30`**

- Sentence: No single pre-specified factor we tested explains the ranking (network centrality, sequence conservation, expression-level confounds, and others; S1 Table, S1 Text), although at 35 types those tests have roughly 37% power against a correlation of 0.30 and so rule out strong rather than moderate associations.
- Number as printed: `0.30`. Kind: parameter. The sentence is new or changed against the paper as submitted; it states no bound or extreme.
- Note: no source found: the size of the correlation for which the power is stated; no tracked file holds the computation (see the 37% of the same sentence)

**N5. Manuscript, line 164: `7,934`**

- Sentence: The replication sources are not all independent of one another: the pooled human set includes cells from the Andrews collection and from four of the six human pan-Census datasets (7,934 of its 114,260 cells).
- Number as printed: `7,934`. Kind: result. The sentence is new or changed against the paper as submitted; it states no bound or extreme.
- Note: no source found: no field of a result file or of a record holds this count; as a whole number it stands only in prose and in earlier records that say the same: analysis/redteam/revision/LOOKUPS\_brief7.md (line 188), IMPLEMENTATION\_NOTES\_brief7.md (line 238), TO\_CONFIRM\_brief10a.md (line 36) and number\_trace\_brief10a.csv (row M36, 'not found'), and in the texts and their inputs; looked in the index of stored values for the count, in the records of the revision for a field on the overlap of the pooled human set with the Andrews collection and the pan-Census datasets, and in the tracked text files for the number not inside a longer number

**N6. Manuscript, line 340: `1.0`**

- Sentence: Coherence hierarchy: self-comparison of random halves within type (median obs/null = 0.033) \< within-species tissue pairs (24 pairs, mean 0.466) \< cross-species (0.522) \< permutation null (\~1.0).
- Number as printed: `1.0`. Kind: parameter. The sentence is new or changed against the paper as submitted; it states no bound or extreme.
- Note: no source found: the place of the permutation null on the scale of the ratio follows from the definition of the ratio, a distance over the median of the null, so that the null has the median 1; figure\_values.json, S2 Fig E, records the array of the null and its median as drawn and no record holds the value 1 (looked in output/phase2/scaled\_35types/procrustes\_results\_35.json and in the records of S2 Fig E)

**N7. Manuscript, line 358: `10`**

- Sentence: Three factors accompany the rank reversals: (1) annotation ontology mismatch: CellHint collapses multiple subtypes into broader categories (e.g., 10+ epithelial subtypes into a single "epithelial cell" with 9,537 cells; fibroblast at 88% cardiac tissue versus the primary analysis's separate "fibroblast of cardiac tissue"); (2) tissue composition bias: CellHint neutrophils are liver-only (tissue-resident phenotype) versus multi-tissue in the primary analysis, and CellHint plasma cells are 89% intestinal (IgA-secreting); (3) tissue count correlation with rank reversal magnitude (Spearman ρ = −0.526, p = 0.044), where types drawn from fewer tissues show the largest reversals.
- Number as printed: `10`. Kind: result. The sentence is new or changed against the paper as submitted; it states a bound or an extreme.
- Note: no source found: no file lists or counts the epithelial subtypes that CellHint collapses; the words '10+ distinct epithelial subtypes' stand in prose in analysis/cellhint\_investigation/RESULTS\_SUMMARY.md (line 108); looked in the tables of analysis/cellhint\_investigation/ and in output/validation/cellhint\_replication/cellhint\_inventory.json

**N8. S1 Text, line 25: `71` (occurrence 1 of 3 in the line)**

- Sentence: A corrected cytoplasmic-plus-associated ribosomal set is therefore larger than 68; on the tracked ortholog table the cytoplasmic set including FAU, RACK1 and UBA52 is 71 genes, and adding mitochondrial ribosomal genes brings the ribosomal-related total to 147.
- Number as printed: `71`. Kind: result. The sentence is unchanged since submission; it states a bound or an extreme.
- Note: no source found: the sentence gives the count "on the tracked ortholog table"; no check of gate 1 stands on this line for it, the closed inventory, figure\_values.json and Section 3 of CROSSWALK.md hold no such row, the result files of the exclusion (layer1\_exclusion\_results.json, layer2\_no\_ribosomal/results.json) store only the count 68 of the strict pattern, and a search of all tracked JSON, CSV and XLSX values and of the tracked scripts finds no stored count; to count the ortholog table again by the sentence's rule would be a computation from data

**N9. S1 Text, line 25: `147` (occurrence 1 of 2 in the line)**

- Sentence: A corrected cytoplasmic-plus-associated ribosomal set is therefore larger than 68; on the tracked ortholog table the cytoplasmic set including FAU, RACK1 and UBA52 is 71 genes, and adding mitochondrial ribosomal genes brings the ribosomal-related total to 147.
- Number as printed: `147`. Kind: result. The sentence is unchanged since submission; it states a bound or an extreme.
- Note: no source found: the sentence gives the count "on the tracked ortholog table"; no check of gate 1 stands on this line for it, the closed inventory, figure\_values.json and Section 3 of CROSSWALK.md hold no such row, the result files of the exclusion (layer1\_exclusion\_results.json, layer2\_no\_ribosomal/results.json) store only the count 68 of the strict pattern, and a search of all tracked JSON, CSV and XLSX values and of the tracked scripts finds no stored count; to count the ortholog table again by the sentence's rule would be a computation from data

**N10. S1 Text, line 25: `71` (occurrence 2 of 3 in the line)**

- Sentence: The 71-gene and 147-gene definitions were not run separately.
- Number as printed: `71`. Kind: result. The sentence is new or changed against the paper as submitted; it states no bound or extreme.
- Note: no source found: the sentence gives the count "on the tracked ortholog table"; no check of gate 1 stands on this line for it, the closed inventory, figure\_values.json and Section 3 of CROSSWALK.md hold no such row, the result files of the exclusion (layer1\_exclusion\_results.json, layer2\_no\_ribosomal/results.json) store only the count 68 of the strict pattern, and a search of all tracked JSON, CSV and XLSX values and of the tracked scripts finds no stored count; to count the ortholog table again by the sentence's rule would be a computation from data

**N11. S1 Text, line 25: `147` (occurrence 2 of 2 in the line)**

- Sentence: The 71-gene and 147-gene definitions were not run separately.
- Number as printed: `147`. Kind: result. The sentence is new or changed against the paper as submitted; it states no bound or extreme.
- Note: no source found: the sentence gives the count "on the tracked ortholog table"; no check of gate 1 stands on this line for it, the closed inventory, figure\_values.json and Section 3 of CROSSWALK.md hold no such row, the result files of the exclusion (layer1\_exclusion\_results.json, layer2\_no\_ribosomal/results.json) store only the count 68 of the strict pattern, and a search of all tracked JSON, CSV and XLSX values and of the tracked scripts finds no stored count; to count the ortholog table again by the sentence's rule would be a computation from data

**N12. S1 Text, line 74: `8e-16`**

- Sentence: The recomputation matches the deposited per-gene definition to within 8e-16, so the control differs from the published analysis only in the correspondence it assumes.
- Number as printed: `8e-16`. Kind: result. The sentence is unchanged since submission; it states a bound or an extreme.
- Note: no source found: the two summary files of the control (selection\_null\_summary\_derangement.json, selection\_null\_summary\_labelshuffle.json) store no difference between the recomputed and the deposited per-gene score; no check of gate 1 stands on this line for it, and the closed inventory, figure\_values.json and Section 3 of CROSSWALK.md hold no row; the one tracked place is a comment at line 15 of analysis/selection\_null/selection\_null.py ("proven identical to gate\_lib.per\_gene\_corr to 8e-16 in repro\_baseline.py"), which states the number and stores no result; repro\_baseline.py prints the largest difference and writes no file; donor\_stability\_results.json holds a like difference of another script, the donor-stability analysis (vec\_vs\_gatelib\_maxdiff, 9.992007221626409e-16), which is not the recomputation of this control

**N13. Declarations, line 260: `1`**

- Sentence: In human and mouse, the configuration is conserved far beyond chance: cross-species disparity is 0.52 times the null median (1 = chance; p \< 10⁻⁶).
- Number as printed: `1`. Kind: parameter. The sentence is new or changed against the paper as submitted; it states a bound or an extreme.
- Note: no source found: the value of the ratio at chance follows from its definition, the observed distance over the median of the null; no script and no record holds it as a setting (looked in analysis/permutation\_1M/results\_1M.json, in the records of Fig 1 in figure\_values.json, and in the tracked scripts for a line drawn at 1 in the script of that figure)

## How the census was made, and its limits

### What is read, and what a number is

The script `brief12_numbers_census.py` reads the four files at the tip: `docs/submission/plosone/manuscript_combined.txt`, `docs/submission/plosone/S1_Text.txt`, `docs/submission/plosone/S2_Text.txt`, `docs/declarations.txt`. In the manuscript the reference list is left out (lines 251 to 331, between the banners "References" and "Supporting information"); Table 1 is read where the manuscript holds it as text, and so are the captions under "Supporting information".

A number is a run of digits with what belongs to it: a sign, a decimal part, separators of thousands, a percent sign, a power of ten. Each end of a range is a number of its own. A name that holds digits (a gene symbol, an accession, a file name, a DOI, a version) is listed once, as an identifier, and is not taken apart. The census has 2,390 numbers.

That no digit was passed over is checked here, when this file is written: every digit of the lines that are read lies inside a number of the census (Manuscript 3,043 digits; S1 Text 2,799 digits; S2 Text 151 digits; Declarations 437 digits; none outside).

Not read, by the plan block or by what the census is: numbers written as words; the reference list; the figures themselves; the deposited tables and every other file of the submission. The census says nothing on whether a label points to a figure, a table or a section that exists.

### Sentences, and "new or changed"

In the three texts of the paper every non-empty line is a block (a paragraph, a heading, a row of Table 1); in the declarations, which are wrapped by hand, a block is a run of non-empty lines. A block is cut into sentences at a full stop, an exclamation mark or a question mark that is followed by blank space and a capital letter, a digit, an opening bracket or a sign, and not after an abbreviation.

A sentence is "new or changed" if it does not stand in the same file at `4b2d14b` (all four files exist there). The comparison leaves out citations in square brackets and takes runs of blank space as one. So a sentence that only moved inside its file counts as unchanged; a sentence in which one character changed counts as changed, with all its numbers; and a sentence that moved from one file to another counts as new. 1,522 of the 2,390 numbers stand in new or changed sentences.

### The kinds

A pattern gives each number its kind; where no pattern can, the table of sources decides.

| Kind | numbers | by a pattern | by the table of sources |
|---|---:|---:|---:|
| citation | 77 | 77 | 0 |
| label | 346 | 344 | 2 |
| date, version or identifier | 259 | 258 | 1 |
| parameter | 340 | 149 | 191 |
| result | 1,368 | 1,356 | 12 |

The 825 numbers that are not read (citation 77, label 346, date, version or identifier 259, parameter 143) were read once more, each with the words around it, to see whether a result hides among them. Two did, both in the manuscript and both in sentences unchanged since submission: the `95.2%` of line 52, which a pattern took for the threshold of the PCA and which is the share of variance of the 33 components, and the `3.68` of line 337, which a pattern took for a setting and which is the calibrated signal, estimated from the data. The table of sources now gives both their kind and their source, and both agree.

A value that follows from a definition and that no file stores (the value 1 of the observed-to-null ratio at chance, the two ends of the scale of a statistic, a constant of a formula) and a seed have the kind "parameter". In a sentence unchanged since submission such a number is counted and not read; in a new or changed sentence rule (iv) asks for a source, and where no script and no file holds it the outcome is "no source found" (4 numbers, the value 1 of the ratio at chance each time). One more parameter has no source: the correlation of 0.30 for which line 95 of the manuscript states a power.

### "States a bound or an extreme"

Four patterns mark a sentence: a bound word before a number (at most, at least, up to, below, above, under, over, within, exceeds, less than, more than, a comparative with "than", the signs <, >, ≤, ≥); a bound word after a number (or less, or more, at most, at least); a word for an extreme (largest, smallest, highest, lowest, maximum, minimum, strongest, weakest, peak, best, hardest, extreme, ceiling, floor, never, most divergent, at the bottom, no greater than, no better than); and a range of numbers (a dash, "to", "between … and", "from … to"). The mark is a property of the sentence, so every number of a marked sentence carries it.

By pattern 950 numbers stand in a marked sentence and 1,421 in a sentence without a mark. The table of sources decides the mark of 5 sentences (19 numbers), against the pattern:

| Sentence | Numbers | Mark | Why |
|---|---|---|---|
| Manuscript, line 52 | `16,959`, `1:1`, `33`, `95.2%` | states none | the pattern took "over 16,959 shared 1:1 orthologs" for a bound; "over" is "across" there |
| Manuscript, line 176 | `50%`, `0.004`, `100`, `35`, `35` | states none | the pattern took "over 100 iterations" for a bound; the sentence says of the coefficient of variation what it bounds, and gives no bound in numbers |
| S1 Text, line 50 | `95%`, `33`, `35`, `7`, `6` | states a bound or an extreme | no pattern sees it: the sentence gives the two ends of the retained count, "33 at 35 types down to 7 at 6" |
| S1 Text, line 68 | `24`, `100`, `42` | states none | the pattern took "over 100 random balanced splits" for a bound |
| S1 Text, line 96 | `0.76`, `0.94` | states none | the pattern took the arrow of "0.76 -> 0.94" for a range; the two are a null median and an observed median |

A mark by pattern errs on the side of reading: a sentence marked without need only adds rule (ii) to its results, and they are then read, new or not.

### Which numbers a rule asks a source for

| Rule that asks | numbers | agrees | agrees (tie) | does not agree | approximate, not the rounding | no source found | unchanged, not read again | not read |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| (i) a result in a new or changed sentence | 514 | 507 | 1 | 2 | 0 | 4 | 0 | 0 |
| (i) and (ii) a result in a new or changed sentence that states a bound or an extreme | 438 | 423 | 0 | 5 | 9 | 1 | 0 | 0 |
| (ii) a result in an unchanged sentence that states a bound or an extreme | 198 | 191 | 0 | 3 | 1 | 3 | 0 | 0 |
| (iii) a result in an unchanged sentence, where a registry names its file and field | 162 | 162 | 0 | 0 | 0 | 0 | 0 | 0 |
| (iv) a parameter in a new or changed sentence | 197 | 192 | 0 | 0 | 0 | 5 | 0 | 0 |
| no rule (a citation, a label, an identifier; a parameter or a result of an unchanged sentence that no rule reaches) | 881 | 0 | 0 | 0 | 0 | 0 | 56 | 825 |

Every number that rule (i), (ii) or (iv) asks a source for has an outcome of a reading or "no source found".

### The sources

`brief12_numbers_sources.csv` has 1,559 rows: 1,496 with a file and a field, and 63 that only decide a kind or a mark or say where I looked. I wrote it line by line in working files in the scratch folder, from which a builder made the table; the builder expands a short name of a file, copies the row of another number where a line says that two numbers have one source, and refuses a second line for one number. The committed table is the record, and the script reads nothing else. Every row was decided by reading the sentence. The joins by script that the brief allows (the checks of gate 1 by their place, the rows of `CROSSWALK.md` and the records of `figure_values.json` by their value) served as proposals and nothing more.

The order of the search was that of the brief: the checks of gate 1, by the place that `validate_checks_after_promotion.csv` gives; the closed inventory, by the test that the sentence reports; `figure_values.json`, for the legends; Section 3 of `CROSSWALK.md`; the table of `rv6_bg_quoted_numbers.json`, for the basal-ganglia numbers; S14 to S18 Table and Table 1, for a value that a text quotes from them; then the result file of the script that `SCOPE.md` names for the test. The note of a row names the registry that gave the file and the field. From a registry the census took the file and the field, and never its word that a number agrees.

The reading rule, by the points that the rows name (a row can name several):

| Point | numbers |
|---|---:|
| point 1 (rounding to the decimals, or to the significant digits, of the printed number) | 636 |
| point 2 (a bound, read literally at full precision: below) | 2 |
| point 2 (a bound, read literally at full precision: at most) | 11 |
| point 2 (a bound, read literally at full precision: above) | 3 |
| point 2 (a bound, read literally at full precision: at least) | 2 |
| point 3 (the smallest stored value of the set that the sentence names) | 57 |
| point 3 (the largest stored value of the set that the sentence names) | 61 |
| point 4 (a count) | 599 |
| point 5 (a percentage: 100 times the stored fraction) | 50 |
| point 5 (a percentage: the stored percentage) | 18 |
| point 6 (an approximate value, held to point 1) | 21 |
| point 7 (derived from the stored values by the formula) | 287 |
| point 8 (a statement that p lies below a bound) | 50 |
| point 8 (the stored share of the p-values below the bound) | 1 |
| each of the stored values is held against the number | 63 |

A parameter of a new or changed sentence is held against the line of the script that sets it, found by a pattern that must match once (69 numbers), or against the constant that a record stores. The level of an interval is derived from the quantile that the script uses, or from the two percentiles that it takes.

### Rule (iii) as I applied it

A result of an unchanged sentence that states no bound or extreme has a source where a check of gate 1, an entry of the closed inventory, a record of `figure_values.json` or a row of Section 3 of `CROSSWALK.md` names a file and a field for the quantity that the sentence gives. I took a registry row as naming the quantity wherever an unchanged sentence gives it, and not only at the place that the registry names: the 35 matched types, the 16,959 orthologs and the 33 components are read at every such place. A registry row that names no file or no field ("n/a") is no source. 162 numbers were read by rule (iii), and all of them agree.

The 56 results of unchanged sentences that no registry names are "unchanged since submission, not read again". I did not read them even where I knew a field, because rule (iii) of the block draws the line at the registries:

| File and line | Number | Where it stands |
|---|---|---|
| Manuscript, line 58 | `90` | …ch spans the deep primate–rodent divergence (\~ **90** million years\[10\]). A second pair (human and… |
| Manuscript, line 126 | `24` | …in every half of 100 donor splits of the same **24** -donor atlas, where five donors contribute rou… |
| Manuscript, line 126 | `73%` | …r atlas, where five donors contribute roughly **73%** of cells; these are resamples of one atlas, n… |
| Manuscript, line 166 | `66.7%` | …as primary data in the Census, which removes **66.7%** of both collections by excluding cells duplic… |
| Manuscript, line 166 | `66` | …ne in these two atlases. Under those filters, **66** labels were shared across the two atlases and… |
| Manuscript, line 166 | `6` | …parenchymal lineages (full list, S5 Table). A **6** -type subset (B cell, CD4+ T cell, CD8+ T cell… |
| Manuscript, line 174 | `70` | …was applied jointly to the stacked matrix of **70** centroids (35 types × 2 species) in the 16,95… |
| Manuscript, line 174 | `2` | …he stacked matrix of 70 centroids (35 types × **2** species) in the 16,959-gene space, retaining… |
| Manuscript, line 180 | `0.152` | …lue for independent random subspaces is k/p = **0.152** , so the label-shuffle null sits modestly abov… |
| Manuscript, line 345 | `6` | S4 Fig. Matched-scale **6** -type human-versus-human negative control.… |
| Manuscript, line 349 | `34` | …nctness (mean distance of a type to the other **34** in species-averaged gene space); the two are… |
| Manuscript, line 364 | `25` | …specificity reflects per-type curation depth; **25** of 35 types list explicit markers in parenthe… |
| Manuscript, line 364 | `10` | …t markers in parentheses, while the remaining **10** are validated via Cell Ontology criteria with… |
| Manuscript, line 373 | `70` | …sionality at 33 (Scheme A: z-score across the **70** centroids; Scheme B: scanpy pp.scale across c… |
| Manuscript, line 385 | `16` | …packages used across all analyses (Python and **16** libraries); the authoritative manifest is arc… |
| S1 Text, line 25 | `68` | …the strict regex ^(RPL\|RPS)\\d, which matches **68** genes in the 16,959-ortholog space (analysis/… |
| S1 Text, line 25 | `76` | …ed RACK1, the ubiquitin-fusion UBA52, and the **76** mitochondrial ribosomal genes (MRPL\*/MRPS\*).… |
| S1 Text, line 25 | `79` | …run separately. An earlier internal count of **79** corrected ribosomal genes is not reproduced f… |
| S1 Text, line 25 | `68` | …racked ortholog table: the strict regex gives **68** and a cytoplasmic-inclusive definition gives… |
| S1 Text, line 25 | `71` | …and a cytoplasmic-inclusive definition gives **71** . The Layer-1 conclusion is the same under bot… |
| S1 Text, line 29 | `382,079` | …as's own grouping: six Macaca mulatta donors ( **382,079** nuclei) and two Macaca nemestrina donors (166… |
| S1 Text, line 29 | `166,202` | …079 nuclei) and two Macaca nemestrina donors ( **166,202** nuclei, 30.3% of macaque cells), assigned by… |
| S1 Text, line 29 | `30.3%` | …two Macaca nemestrina donors (166,202 nuclei, **30.3%** of macaque cells), assigned by NCBI taxon ide… |
| S1 Text, line 33 | `36` | …ponents retained at 95% variance differs (33, **36** , and 45); the obs/null ratios, each computed… |
| S1 Text, line 33 | `45` | …retained at 95% variance differs (33, 36, and **45** ); the obs/null ratios, each computed against… |
| S1 Text, line 56 | `82.1%` | …aque ortholog intersection gave 13,927 genes ( **82.1%** of the human–mouse space), and 12 cell types… |
| S1 Text, line 62 | `0.30` | …ment). Power to detect a moderate effect (ρ ≈ **0.30** ) is \~37% at n = 35, so the tests rule out str… |
| S1 Text, line 62 | `37%` | …er to detect a moderate effect (ρ ≈ 0.30) is \~ **37%** at n = 35, so the tests rule out strong but n… |
| S1 Text, line 68 | `24` | …ividual variation under matched protocol, the **24** Tabula Sapiens donors were partitioned into t… |
| S1 Text, line 68 | `24` | …across non-independent resamples of a single **24** -donor atlas (5 of 24 donors contribute \~73% o… |
| S1 Text, line 68 | `5` | …pendent resamples of a single 24-donor atlas ( **5** of 24 donors contribute \~73% of cells), not i… |
| S1 Text, line 68 | `24` | …nt resamples of a single 24-donor atlas (5 of **24** donors contribute \~73% of cells), not indepen… |
| S1 Text, line 68 | `73%` | …le 24-donor atlas (5 of 24 donors contribute \~ **73%** of cells), not independent replication, and l… |
| S1 Text, line 68 | `+0.158` | …-PCA-per-comparison sensitivity gives delta = **+0.158** (vs +0.159). On six landmarks, two sets of hu… |
| S1 Text, line 76 | `0.663` | …es: genes selected on one half have mean C of **0.663** on the other, against 0.730 for genes selecte… |
| S1 Text, line 76 | `0.730` | …lf have mean C of 0.663 on the other, against **0.730** for genes selected on the evaluation half and… |
| S1 Text, line 76 | `0.318` | …for genes selected on the evaluation half and **0.318** for all genes, so roughly 84% of the apparent… |
| S1 Text, line 76 | `84%` | …tion half and 0.318 for all genes, so roughly **84%** of the apparent gain survives. Because the ev… |
| S1 Text, line 86 | `33` | …nt at α = 0.01; PCA component count stable at **33** across all iterations. The permutation null w… |
| S1 Text, line 90 | `0.39` | …poietic stem cell (0.796). By lineage: immune **0.39** , structural 0.39, epithelial 0.45, stem/proge… |
| S1 Text, line 90 | `0.39` | …(0.796). By lineage: immune 0.39, structural **0.39** , epithelial 0.45, stem/progenitor 0.52 (a tre… |
| S1 Text, line 90 | `0.45` | …age: immune 0.39, structural 0.39, epithelial **0.45** , stem/progenitor 0.52 (a trend, given the pro… |
| S1 Text, line 90 | `0.52` | …ctural 0.39, epithelial 0.45, stem/progenitor **0.52** (a trend, given the progenitor Smart-seq2 pro… |
| S1 Text, line 96 | `0.94` | …s a post-hoc sensitivity leaves the median at **0.94** . We therefore read this as a quantification o… |
| S1 Text, line 98 | `0.989` | …bs/null 0.521 vs 0.522) and C at Spearman ρ = **0.989** . Per-gene C attenuates across the protocol sw… |
| S1 Text, line 100 | `10⁻⁶` | …of 1.0 × 10⁻⁵. Neither is comparable with the **10⁻⁶** values quoted earlier in this section, which… |
| S1 Text, line 104 | `50` | …borated types per pair; including them leaves **50** , 48 and 48. The stricter reading is used thro… |
| S1 Text, line 104 | `48` | …ted types per pair; including them leaves 50, **48** and 48. The stricter reading is used througho… |
| S1 Text, line 104 | `48` | …es per pair; including them leaves 50, 48 and **48** . The stricter reading is used throughout belo… |
| S2 Text, line 9 | `334,401` | …ank-1 driver set has a median genomic span of **334,401** bp against 11,898 bp for the ribosomal-protei… |
| S2 Text, line 9 | `11,898` | …s a median genomic span of 334,401 bp against **11,898** bp for the ribosomal-protein genes, a dispari… |
| S2 Text, line 9 | `28` | …the ribosomal-protein genes, a disparity of ≈ **28** -fold, and a median canonical transcript lengt… |
| S2 Text, line 9 | `4,392` | …, and a median canonical transcript length of **4,392** bp against 994 bp, ≈4.4-fold. An earlier inte… |
| S2 Text, line 9 | `994` | …nonical transcript length of 4,392 bp against **994** bp, ≈4.4-fold. An earlier internal analysis r… |
| S2 Text, line 9 | `4.4` | …ranscript length of 4,392 bp against 994 bp, ≈ **4.4** -fold. An earlier internal analysis reported a… |
| S2 Text, line 9 | `44` | …fold. An earlier internal analysis reported a **44** -fold disparity; that figure is not reproduced… |

### Readings that rest on a choice

Where a sentence leaves open which stored value it gives, the note of the row says which I read and what the other reading would give. These are the rows; the adviser may read any of them otherwise.

| File and line | Number | Outcome | Note of the table |
|---|---|---|---|
| Manuscript, line 22 | `0.45` | approximate, not the rounding | the sentence says that the recovery peaks at this value: the largest of the four stored medians of the curve at the calibrated signal, that at 50 cells per type (0.4604); gate 1, check 61, reads the point at 200 cells per type (0.4494), which rounds to 0.45 |
| Manuscript, line 98 | `0.45` | approximate, not the rounding | the sentence says that the recovery peaks at this value: the largest of the four stored medians of the curve at the calibrated signal, that at 50 cells per type (0.4604); figure\_values.json, Fig 4C, names the point at 200 cells per type (0.4494), which is drawn as 0.45 |
| Manuscript, line 114 | `0.45` | approximate, not the rounding | the sentence says that the recovery peaks at this value: the largest of the four stored medians of the curve at the calibrated signal, that at 50 cells per type (0.4604); gate 1, check 61, reads the point at 200 cells per type (0.4494), which rounds to 0.45 |
| Manuscript, line 140 | `0.45` | approximate, not the rounding | the sentence says that the recovery peaks at this value: the largest of the four stored medians of the curve at the calibrated signal, that at 50 cells per type (0.4604); gate 1, check 61, reads the point at 200 cells per type (0.4494), which rounds to 0.45 |
| Manuscript, line 188 | `0.02` | agrees | the 25th smallest of the 36 shifts under the centered-log parameterization: the sentence says of 25 comparisons that they shift by 0.02 or less; the table is stored at four decimals, and the 26th smallest shift is 0.0207 |
| Manuscript, line 188 | `1.2%` | does not agree | the largest of the six stored shares: three primate pairs by the two length directions, lengths in the centered-log form, loading before the projection (Human-Marmoset, genomic span); the joint direction, which the sentence of the manuscript does not name, has 1.30% |
| Manuscript, line 188 | `0.15` | agrees | the 12 comparisons of the centered-log parameterization, which statement 13c of the table of rv6\_bg\_quoted\_numbers.json reads (0.152 to 0.236 there); the sentence does not name the parameterization, and under the raw-base-pair one the stored values after the projection run from 0.144 to 0.280 |
| Manuscript, line 188 | `0.24` | agrees | the 12 comparisons of the centered-log parameterization, which statement 13c of the table of rv6\_bg\_quoted\_numbers.json reads (0.152 to 0.236 there); the sentence does not name the parameterization, and under the raw-base-pair one the stored values after the projection run from 0.144 to 0.280 |
| Manuscript, line 188 | `0.05` | agrees | the four values after the projection under the centered-log parameterization; the sentence does not name the parameterization, and under the raw-base-pair one the largest stored value after the projection is 0.072 |
| Manuscript, line 194 | `0.45` | approximate, not the rounding | the four medians of the calibrated curve, at 50, 200, 500 and 2,000 cells per type (0.460, 0.449, 0.438, 0.435): the sentence gives one approximate value for the curve |
| Manuscript, line 194 | `0.032` | agrees | the largest decline of each of the two bracketing curves; the sentence does not say which signal has which |
| Manuscript, line 194 | `0.045` | agrees | the largest decline of each of the two bracketing curves; the sentence does not say which signal has which |
| Manuscript, line 352 | `20` | does not agree | the types with a rank in at least two of the seven rank columns of the sheet, the primary counted, as the caption counts the datasets; the column n\_replications of the sheet is at 2 or more for 20 types, which are the types with at least two replications (the n of rv13; CROSSWALK, Section 3, row "n in ≥2 replications") |
| S1 Text, line 74 | `0.08` | agrees | the column q75 of the 1,000 deranged draws; the sentence does not say which summary it gives, and the median and the mean are both read |
| S1 Text, line 100 | `0.9%` | does not agree | read as the sentence words it: "below five types" is four or fewer, and the stored per-gene table has 27 such genes among the 3,985 of the conserved set (C at or above the stored Q75); the record itself holds the share at five or fewer types (conserved\_set.frac\_breadth\_min\_le\_5: 34 of 3,985, 0.8532%), which rounds to the printed 0.9%, and no share at four or fewer |
| S2 Text, line 13 | `1.2%` | does not agree | the largest of the six stored shares: three primate pairs by the two length directions, lengths in the centered-log form, loading before the projection (Human-Marmoset, genomic span); the joint direction, which the sentence of the manuscript does not name, has 1.30% |
| Declarations, line 260 | `0.45` | approximate, not the rounding | the sentence says that the recovery peaks at this value: the largest of the four stored medians of the curve at the calibrated signal, that at 50 cells per type (0.4604); gate 1, check 61, reads the point at 200 cells per type (0.4494), which rounds to 0.45 |

### Values that a file holds only rounded

The plan block takes the value at full precision as the source where a file holds both. For 70 numbers the note of the table says that a file holds the value at two, three or four decimals; where a second file holds it in full, both are read. By point 1 a rounded value gives the same reading as the value in full unless it lies at a midpoint, and that is the one tie. A bound is another matter:

- **S1 Text, line 120: `0.169`.** The sentence says that the Procrustes residual has |ρ| of 0.169 at most. The file stores the nine correlations at three decimals, the largest as 0.169, and the script that wrote it rounds before it writes (`analysis/redteam/gate1/followup/v3_divergence_vs_distinctiveness.py`, line 78). The outcome is "agrees" for the stored value. Whether the value in full passes 0.169, as the stored narrowing of control 1 passes 0.035, cannot be told from a tracked file.
- **Manuscript, line 110: `0.16` (occurrence 2 of 2 in the line).** The tie: the same file stores 0.155 for the second correlation, and the value in full would decide between 0.15 and 0.16.

### The reviews of the census

Before this file was written the census was reviewed by scripts of the session, each in the command log: no result of a sentence that states a bound or an extreme is without a source or a "no source found"; none of a new or changed sentence is; every line that copies the source of another number was read against the sentence of both; the digits of the texts are all inside listed numbers; the numbers that are not read were read again by kind (above); the notes that say that sentence and field are worded differently, and the fields whose name states a condition, were read against their sentences. The last of these changed one outcome: the `0.9%` of line 100 of S1 Text had been read against the field for five or fewer types and is now read as the sentence words it. It also gave three sentences back to the pattern that the table had marked as stating no bound ("no p-value can fall below 1/720"), which changed no outcome.

### Searches of the look-up work that could not match

After the tables were committed, when the command log was closed, every call of `git grep` in the log was read again. Eight calls, in seven entries, give an extended pattern with a word boundary. The git of this machine does not read a word boundary in an extended pattern: the pattern, or the alternative of it that holds the boundary, finds nothing, and no message says so. Each of these calls was made again by a script that reads the boundary as it was meant, over the tracked files that the call names. They bore on five things.

- The value 1 of the ratio at chance (Manuscript, line 22: `1`; Manuscript, line 49: `1`; Manuscript, line 340: `1.0`; Declarations, line 260: `1`). The search was made again in a form that matches when it ran, and again at the close. The one stored field that it turns up, `fraction_better_than_chance` in `output/phase3/loocv/loocv_summary.json`, is the share of the 35 cell types that the leave-one-out analysis places better than chance; it is not the value of the ratio at chance. The four numbers stay "no source found".
- The count of Manuscript, line 164: `7,934`. The search was made again by fixed strings when it ran. As a whole number the count stands in the places that its note names, in the two tables of this census, and in the command logs of briefs 10A and 11, inside commands that searched for it; the note does not list those two logs. The number stays "no source found".
- The size of the fixed marker list of the basal-ganglia replication (Manuscript, line 68: `95`). A search in a form that matches followed in the next entry of the log, and at the close the search ran over all tracked text files outside the texts, their inputs and the command logs: it finds the sentence itself in built copies of the text, and besides it only lines that hold a 95 or a 0.95 of another thing next to one of the two words searched (in the promotion tables of the revision and in the records of gate 3). No tracked file of this clone holds the name of the set. 19 tracked files hold four fifths or more of its 95 symbols and none holds them all; the smallest has 310,508 bytes (`output/macaque_pipeline/reconstruction_rira13_gene_list.csv`, 83 of the symbols). The table of this census is left out of that count: it holds the set as the stored value of the number. The number keeps its source in the basal-ganglia repository.
- The divergence of primates and rodents, about 90 million years (Manuscript, line 58: `90`; Manuscript, line 128: `90`). The search made again finds lines in 12 tracked files: 6 scripts (comments, strings and printed lines), 5 files of prose (summaries, reports, a record of differences between versions of the text, an input of the text build), and one JSON record of an earlier brief, which quotes the sentence of the text. None of them stores the quantity as a value. The first of the two numbers is "unchanged since submission, not read again", which no search decides; the second has its source in the record of the mouse-lemur analysis and agrees.
- One written form of the power (Manuscript, line 95: `37%`): the value with a tilde, "~0.37", in the tracked Markdown and text files. Nothing is found, and the number stays "no source found".

No outcome changes, and no note of the table of sources is made wrong: where a note says that a search found nothing, the search made again finds nothing. One note is not complete, that of the count 7,934, as said above. The closing block of the command log lists the calls and what each finds now, under "SEARCHES THAT COULD NOT MATCH".

### Limits

1. The census holds the texts against stored values. It does not check a stored value, and it ran no analysis.
2. Which field a sentence is about is a judgment, made number by number in 1,496 rows. The script checks that the file is tracked and the field exists, and applies the rule; it cannot check the judgment. A wrong choice of field gives a wrong outcome in either direction.
3. 56 results of unchanged sentences were not read again (the list above), and 143 parameters of unchanged sentences were counted and not read, as the block provides.
4. Whether the words of a sentence state the same condition as the stored field (below against at most, a set against another set) was read number by number, and the two cases found are among the numbers that do not agree. The census has no pattern for it.
5. An agreement with a value that a file holds only rounded is an agreement with that value.
6. `--check` makes the census again from the files at the tip. It needs the history of the clone (the texts at `4b2d14b`), the deposited tables, and the basal-ganglia repository at `~/cellwarp_plans/cellwarp-basal-ganglia` with the 3 files named above as they stood; a change of one of those files changes the check and not the committed table.
7. The outcome of a number says nothing about the sentence around it. No wording is proposed here, and no number was corrected.
8. Where a note says where I looked, the search is one of the session. The searches that could not match were found and made again (above); a search by words can still miss a file that words the quantity otherwise.

