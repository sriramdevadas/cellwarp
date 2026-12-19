# Revision brief 11, closing step: results

Paper PONE-D-26-42571, major revision. The clone on branch `plosone-revision`, and the basal-ganglia repository.

The brief, "Engineer brief 11, closing step: the corrections after brief 12, and the release made again", was issued by the adviser on 2026-12-17 and came as text pasted into the session. His rulings on the stop before Step 5 came the same way on the same day. Each was cut from the transcript of the session by a script and kept in the scratch folder: the brief, 34,566 bytes, sha256 `f8a6836be75c480e09725f929f5e4412874fd1b4fb0596212826764095e4f1f6`; the rulings, 4,609 bytes, sha256 `d2c2f3281f573c3a3f5a5d8a6c482bf48e9290b3ed3c755be084f795de544afa`.

This file was written by a script of the scratch folder (`close/mk_results.py`; its text is in the command log) from the facts files that the scripts of the steps kept, from the kept outputs of the entries of the command log, from the files of the step and from the history of the two repositories. The values and the counts in it are read by the script. Its fixed sentences carry names of steps, rules and days. Where one names a status that a command printed, the script holds the printed words against the kept output of that entry, and the status of an entry is read from the file in which the helper of the log keeps it. An entry is an entry of `COMMANDS_brief11_close.log`; each one named here was found by the words that it printed, exactly once.

**Nothing is pushed, tagged, uploaded or published.** This is the send-back before the go. Parts 8 and 9 wait for the word of the author.

## At the head: stop points, and what is not settled

### Stop points

No stop point of the brief stands open, and none of its nine was reached: no stored value, checksum, comparison, census count, archive, deposit sentence, statement of the new description or gate failed.

One stop was made, before Step 5, and the adviser has ruled on it. In Step 2.7 the entry point of the clean Word file ended with status 1 after it had written the file (entry 53), and `build_upload_set.py` stopped in both of its modes (entry 58): both held the document part of the clean Word file against that of the review file signed off on 13 December, rule 5 of the plan block of brief 10B, and the two approved corrections had changed that part. No script was changed to get past the rule. Step 2 was committed less the upload set, Steps 3 and 4 were done, the later steps were rehearsed in the scratch folder so that everything open went out in one message, and the stop was noted in the log (entry 131). The question went to the adviser as `~/Downloads/revision_brief11_close_question_for_adviser.txt` (entry 133; 290 lines, 20,043 bytes, sha256 `2330cbfc79f9d766984b97ba0c2e1732a85e7e0637477e67a51df6c55380d8cb`). The rulings came as text pasted into the session; the first entry after them is entry 135, at 23:01. Ruling 1 and ruling 2 are carried out, as the section "The stop and the rulings" below reports, and nothing of them is open.

### For the adviser to read: departures from the letter, and what he may want to rule on

None of these stopped the step. Each is reported again where its step is described.

1. **Ruling 1, point 4, "in the clone".** The clean Word file of 14 December was refused by the script of the clone, which was run for this on a copy of the upload folder in the scratch folder (entry 157). That file was never put into the upload folder of the clone, so that the folder from which the author uploads never held a superseded file. If the adviser wants the refusal shown in the folder itself, that is one more run.
2. **Ruling 1, the order of its points 2 and 4.** The build of the upload set and its `--check` ran before the commit of the two scripts, and so did the gates, so that the one commit holds `upload_manifest.csv` as the changed script writes it. The ruling lists the build as its point 4, after the commit.
3. **Ruling 1, the words applied.** The code of the change is that of the trial which the question showed. Its words differ from that trial in 6 places, which the section on the rulings lists and shows as a diff.
4. **Two record scripts of brief 10B would now report a difference.** `analysis/redteam/revision/brief10b_step6_docx_check.py` and `analysis/redteam/revision/brief10b_results.py` hold the clean Word file of the upload folder against the review file, and would report a difference if they were run today. They are records of 14 December; no test, no gate and no other script runs them (entry 60), and they are not changed.
5. **The outputs archive differs from that of 14 December in more than the name of its folder.** The brief expected the name of the folder alone. The 729 files are the same, in the same order, with the same bytes and sha256, the folder entries are the same, and the two archives have the same size, 137,806,064 bytes. Three things differ and no other: the name of the wrapper folder, the comment of the archive, which is the commit, and the time that every entry carries, which is that of the commit. So the md5 of the archive is another.
6. **The census, two counts.** The census made again gives "agrees" 1,495 where the brief expected 1,494, and "not read" 824 where it expected 825; every other count is that of the brief. The 2 of "≥2" on line 352 of the manuscript is a parameter; its sentence is now changed against the paper as submitted, so rule (iv) of the block of brief 12 asks for its source, and it agrees. The rulings accept the two counts.
7. **The table of the deposit sentences has a new name.** By ruling 2 the table of this release is `deposit_statements_at_release_62ce95f.csv`. `deposit_statements_at_release.csv` is not touched: it has the bytes of the tip and stands as the record of 14 December.
8. **The note for Part 9 is committed with the records.** `analysis/redteam/revision/brief11_note_for_part9.md` is a tracked file. Step 8.4 writes it again, so it goes into the closing commit, though Step 10.2 does not name it.
9. **The forms rest on the reading of 14 December.** Every field that no ruling changes is given as the published version has it, and the published versions were read on 14 December (the answers of zenodo.org and api.datacite.org that brief 11 kept in the scratch folder and recorded in `brief11_part0_as_found.json`). They were not read again in this step, and the forms say "read on 14 December 2026" where the forms of that day said it.
10. **The README of the basal-ganglia record names a tag that does not exist yet.** By Step 6.1 the README, and so the archive of that record, names the release commit of the code repository by the tag `zenodo-v4-2026-12`. Part 8 makes that tag after the go. Until then the clone holds no such tag (its tags: `pcompbiol-submission-2026-06`, `zenodo-v2-2026-08`, `zenodo-v3-2026-08`).
11. **The engine of the clean-environment test.** The Docker engine was running when the session first looked (entry 129); the session did not start it, and it started no window application.
12. **A process of the Word bundle runs on this machine.** Word was not started, and the application does not run. One extension of its bundle runs (WordWidget_mac, started Thu Dec 10 17:04:41 2026); it began before this session.
13. **The two Word files were built once.** They were built in Step 2.7, before the stop. After ruling 1 they were not built again: the upload set took them as built, and the entry point of the clone was run once more only to a path of the scratch folder.
14. **The lookup on S1 Table.** The rulings ask for a read-only report; it stands in the section on the rulings. In short: the seventh replication is the harmonized CellHint run, `analysis/harmonized_replication/harmonized_residuals_cellhint.csv`; sheet 2 as submitted had the same six rank columns and the same count.
15. **The command log, one correction.** One entry of the command log was changed after it was written. The command of entry 279 had spelled out, in two quoted pieces, the name of an item of `~/Downloads` that belongs to the author and has nothing to do with this work, to ask whether the log held that name. A private name does not belong in a record that is to be public, so entry 289 took the 22 characters of the two quoted pieces out of the log and put the quoted words [a name, taken out of the log] in their place; nothing else of the log was changed, and the log had not been committed. The closing block of the log says so, and its audit of the transcript shows that entry as the one whose command is not equal to the call that ran.

## Step 0: preconditions

Every precondition held, and stop point 1 was not reached. As the commit of Step 1 records them (the message of each commit of this step was composed by a script from the facts that the step kept):

- tip 52aada0, no tracked file modified, no untracked file
- the basal-ganglia repository at 1dc8263, clean
- the two input files in the folder of downloads with the bytes and the sha256 of the brief
- the three archives of 14 December with the md5 of the results of brief 11, moved with the forms file into a new folder superseded_2026-12-14 there, nothing deleted
- promote_review_copy.py --check 60 of 60, build_upload_set.py --check 32 of 32, brief12_numbers_census.py --check OK with both controls as brief 12 fixed them
- the two Word files of the upload folder with the md5 of the brief, copied into the scratch folder
- the four gates before the first change and with the block in place: 232 of 232, 506, 30 of 30, 3 of 3

The folder `~/Downloads/superseded_2026-12-14/` as it stands now (Step 0.3; made in entry 8):

| file | bytes | md5 |
|---|---:|---|
| `cellwarp-basal-ganglia-1dc8263.zip` | 104,348,646 | `5f6a639b82cc22a104c98626840dcfba` |
| `cellwarp-code-0ed4547.zip` | 187,320,714 | `4f37d5a95ad8fb6e7a59a8f08cda85d0` |
| `cellwarp-data-0ed4547.zip` | 137,806,064 | `4a131c3457184d349506fd92adb8f68e` |
| `zenodo_forms_december_2026.md` | 16,162 | `c724eb6b368169725fc7d52b4385f39f` |

Nothing was deleted. `deposit_listing_0ed4547.csv`, which Step 0.3 does not name, stands in `~/Downloads` as before. The session was a fresh one: the scratch folder of brief 11 was unpacked from its archive after the sha256 of the archive was held against the brief (entry 12), and the kept generators of brief 11 ran from that copy.

## Step 1: the plan block

Commit `2333d17` (2026-12-17 21:29:00 -0500): `PLAN.md` alone, first.

- analysis/redteam/revision/PLAN.md: the block "Brief 11, closing step (issued 2026-12-17): the corrections after brief 12, and the release made again", 78 lines after one empty line, appended word for word: it was cut by a script from the copy of the brief and the file was read back against it byte for byte
- it fixes the corrections of the ten numbers that brief 12 reports as not agreeing and the three ranges of S2 Text, each with its stored value and the point of the reading rule, the md5 of the three texts as the build must give them, what follows the texts, what the census made again must show, and that the release of 14 December is superseded and made again
- no other file changes

## Step 2: the texts

Commit `110db5f` (2026-12-17 21:50:52 -0500), 25 files, less the upload set. The upload set followed in commit `df56d03`, after ruling 1 (see "The stop and the rulings"). Stop points 2 and 3 were not reached.

- inputs: SUPPORTING_TEXT_PROPOSED.md, seventh issue, 76,731 bytes, and MAIN_TEXT_PROPOSED.md, sixth issue, 92,688 bytes, with the sha256 of the brief
- against the tip they differ only as the brief lists
- before the build the stored values of list a of the plan block were read at the tip: 24 comparisons, each equal to the value of the block
- the build ran in an export of the tip with the four files of 4b2d14b at their canonical paths there, never in the clone: with the inputs of the tip the four scripts gave back every file byte for byte
- with the two new inputs they gave manuscript_combined.txt md5 499a9d7352069b313420019ba55901f2, 409 lines, 125,611 bytes, S1_Text.txt md5 074caa73451929b6e89b0f37e477bced, 148 lines, 60,527 bytes, S2_Text.txt md5 d8a51bb95fa6e32db07305990a19ccc8, 17 lines, 6,841 bytes, reference_map.csv unchanged, 71, 37 and 2 entries all passed, 12, 12 and 24 checks none failed, line_map.csv 117 rows
- seven lines differ from the texts of the tip and no other, manuscript 188 and 352, S1 Text 100, 106, 124 and 132, S2 Text 13, each as the table of the brief gives it, character for character
- the 15 files that differ under docs/submission/plosone/revision/ are those that the brief names and no other
- new: text/src/compare_texts_with_sixth_build.py, written from the script of the fifth build, and text/sixth_build_comparison.txt, 25 checks, none failed
- in the clone: promote_review_copy.py wrote the three canonical texts and their rows of promotion_record.csv, the three lines of reproduce/MANUSCRIPT_MD5 were written from the record, promote_review_copy.py --check 60 of 60
- gate 1: the reference text of check 163 follows the corrected sentence through brief10b_step4_readings.json and brief10b_step4_apply.py, which wrote reproduce/validate.py, one line, and validate_checks_after_promotion.csv, one field of one row
- no other reference text quotes a corrected sentence, and no expected value, file or field of a check changes
- the two Word files were built into the upload folder, which is not tracked: the clean file differs from that of 14 December in the part word/document.xml alone, in the two corrected places and nowhere else, and the marked-up file passes the two comparisons of Step 7.4 of brief 10B
- not done, and put to the adviser: build_upload_set.py stops in both of its modes on the rule that the document part of the clean file is that of the review file signed off, rule 5 of the block of brief 10B, and build_manuscript_docx.py ends with status 1 on the same rule after it has written the file
- no script was changed to get past the rule, so the copies of S1 Text and S2 Text in the upload folder and upload_manifest.csv are those of 14 December and have not followed
- no tracked file under revision/review/ changed but line_map.csv, by its own script
- the four gates pass with the changes in place: 232 of 232, 506, 30 of 30, 3 of 3

### Step 2.1: the stored values of list a, read at the tip before anything was built

Entry 23: 24 comparisons, 0 that differ. The values of the block were taken from its text by patterns.

| item | what | where it is stored | stored at the tip | the block gives |
|---:|---|---|---|---|
| 1 | the number of narrowings | rv6_bg_quoted_numbers.json, sides.recovered_counts.ontology_details.narrowing_exceptions | 19 | 19 |
| 1 | the largest narrowing, as a size | the same field | 0.03551710426091259 | 0.03551710426091259 |
| 2 | upper end, mouse, common types | rv16_same_species_baseline.json, reading_rule.by_convention.primary_on_common_types.mouse.fisher_ci95.1 | 0.7948817261477134 | 0.7948817261477134 |
| 2 | upper end, human, 35 types | rv16_same_species_baseline.json, reading_rule.by_convention.primary_on_35_types.human.fisher_ci95.1 | 0.8649609219607093 | 0.8649609219607093 |
| 3 | median, random direction, all cells | v4_plant_mechanics.json, recovery_table.random_direction.2000.pearson_dist.median | 0.6046218487394959 | 0.6046218487394959 |
| 3 | median, identity axis, all cells | v4_plant_mechanics.json, recovery_table.identity_axis.2000.pearson_dist.median | 0.6747899159663866 | 0.6747899159663866 |
| 4 | lower edge of the terminal bin | breadth_sensitivity_results.json, figure_5A_terminal_bin.lower_edge | 0.9738335417259514 | 0.9738335417259514 |
| 4 | genes of the terminal bin | breadth_sensitivity_results.json, figure_5A_terminal_bin.n_genes | 221 | 221 |
| 5 | genes of the conserved set | breadth_sensitivity_results.json, conserved_set.n_genes | 3985 | 3985 |
| 5 | stored share times the genes, to the nearest whole | breadth_sensitivity_results.json, conserved_set.frac_breadth_min_le_5 (0.008531994981179424) | 34 | 34 |
| 5 | the stored share is that quotient | the same field | 0.008531994981179424 | 0.008531994981179424 |
| 6 | number of shares (pairs by length directions) | l5c_loading_length_definition.json, trees.recovered_counts_mirror | 6 | 6 |
| 6 | the smallest share, per cent (100 times the stored fraction 0.0033296398716327986; float product) | the same field | 0.33296398716327985 | 0.33296398716327985 |
| 6 | the largest share, per cent (100 times the stored fraction 0.01204178722439913; exact product) | the same field | 1.204178722439913 | 1.204178722439913 |
| 7 | types with n_replications of 2 or more (sheet 'Cross-Atlas Ranking', 35 types) | docs/supplementary_materials/table_S1.xlsx, sheet 2, column n_replications | 20 | 20 |
| 7 | rank columns other than the primary | the same sheet, columns that end in _rank (7) | 6 | 6 |
| 7 | the canonical S1 Table is the review file, byte for byte | table_S1.xlsx against revision/tables/S1_Table.xlsx | True | True |
| 8 | pairs in the record | rv6_bg_quoted_numbers.json, sides.recovered_counts.length_regression | 3 | 3 |
| 8 | unscaled, transcript length: smallest | the same record, pooled_rho | 0.3987629527244023 | 0.3987629527244023 |
| 8 | unscaled, transcript length: largest | the same record, pooled_rho | 0.4132325295581829 | 0.4132325295581829 |
| 8 | unscaled, genomic span: smallest | the same record, pooled_rho | 0.5626458859483322 | 0.5626458859483322 |
| 8 | unscaled, genomic span: largest | the same record, pooled_rho | 0.5840658324114181 | 0.5840658324114181 |
| 8 | standardized, both lengths: smallest of 6 | the same record, pooled_rho | 0.15260227576213065 | 0.15260227576213065 |
| 8 | standardized, both lengths: largest of 6 | the same record, pooled_rho | 0.2546782778972407 | 0.2546782778972407 |

### Step 2.4: the seven lines

Entry 36: against the texts of the tip the built texts differ in 7 lines and in no other, and each line of the tip with the rows of the table of the brief applied is the built line, character for character (9 rows of the table).

| text | line | rows of the table of the brief | the line of the tip with the rows applied is the built line |
|---|---:|---:|---|
| `manuscript_combined.txt` | 188 | 1 | yes |
| `manuscript_combined.txt` | 352 | 1 | yes |
| `S1_Text.txt` | 100 | 2 | yes |
| `S1_Text.txt` | 106 | 1 | yes |
| `S1_Text.txt` | 124 | 1 | yes |
| `S1_Text.txt` | 132 | 1 | yes |
| `S2_Text.txt` | 13 | 2 | yes |

### Step 2.7: the two Word files

**The clean file** (entry 53; 79,570 bytes, md5 `10d0cfda3f1731e52ae368a4f010681a`). The read-back of brief 10B is the round trip that the entry point prints: the text of the written document part against the promoted manuscript.

```
ROUND TRIP
  source lines joined bare            122885 characters (table rows and markers apart)
  caption boundaries taking ' '       30
  joined characters                   122915
  joined words                        18478
  character-identical                 True
  joined incl. Heading 1 paragraphs   123020
```

Against the clean file of 14 December (79,566 bytes, md5 `99d116365c2eef305ad0ee14a54daaf8`): of the 17 parts of the package `word/document.xml` alone differs. Its text has 197 paragraphs; paragraphs 105 and 178 differ and no other.

- paragraph 105, line 188 of the manuscript: "at most" became "0.3% to" ("with transcript length −0.03 to 0.00; at most 1.2% of the loading's squared norm" became "with transcript length −0.03 to 0.00; 0.3% to 1.2% of the loading's squared norm").
- paragraph 178, line 352 of the manuscript: "datasets)." became "of the 6)." ("6 replications/extensions; 20 types in ≥2 datasets). Sheet 3: Three-species Procrustes results summary" became "6 replications/extensions; 20 types in ≥2 of the 6). Sheet 3: Three-species Procrustes results summary").

**The marked-up file** (entry 57): the two comparisons of Step 7.4 of brief 10B, by the check script of that step, whose tracked record was left as it was.

```
Comparison 1: the unchanged and the added runs, in order, against the text of the clean DOCX
RESULT: EQUAL
Comparison 2: the unchanged and the struck runs, in order, against the manuscript as submitted
RESULT: EQUAL in order outside the reference list; inside it every submitted reference is there once, in the order of the revised list
```

No tracked file under `revision/review/` changed but `line_map.csv`, by its own script; nothing had to be restored. The builder asked for no new word. The four files of the upload folder that changed are reported with ruling 1.

## Step 3: the census made again

Commit `42682c2` (2026-12-17 22:05:39 -0500), 5 files. Stop point 4 was not reached: the three things that the block fixes hold.

- analysis/redteam/revision/brief12_numbers_sources.csv, brought up to the corrected sentences: only rows of the seven corrected lines change, 1 removed, 13 changed, 7 added, and one row moved with its number, 1,559 rows before and 1,565 now
- every row of another line keeps its bytes
- brief12_numbers_census.py: the first control and nothing else, S1 Text, line 106, 0.036, outcome "agrees"
- brief12_numbers_census.csv and brief12_numbers_census.json, written again by the script
- --check OK, both controls as fixed
- 2,396 numbers: manuscript 1,223, S1 Text 1,006, S2 Text 73, declarations 94
- by outcome: agrees 1,495
- agrees (tie) 1
- does not agree 0
- approximate, not the rounding 7
- no source found 13
- unchanged since submission, not read again 56
- not read 824
- the three things that point d of the plan block fixes hold: no number has the outcome "does not agree" (10 in the census of fde0040)
- the 19 numbers of list a agree, each by the point that the block names
- the 2,271 numbers of the lines that the corrections do not touch equal the census of fde0040 in outcome, source and stored value, and in every other column
- against the counts of the brief one number differs, agrees 1,495 for 1,494 and not read 824 for 825: the 2 of "≥2" on line 352 of the manuscript is a parameter by the table of brief 12, its sentence is now changed against the paper as submitted, so rule (iv) of the block of brief 12 asks for its source, the threshold of analysis/cross_reference/cross_reference_analysis.py, and it agrees
- RESULTS_brief12.md: the addendum of 17 December 2026 under its title, one paragraph, cut from the brief by a script, and nothing else
- no text, no input of a build, no check and no test changes
- the four gates pass with the changes in place: 232 of 232, 506, 30 of 30, 3 of 3

| | the brief expected | the census made again | the census of `fde0040` |
|---|---:|---:|---:|
| numbers | 2,396 | 2,396 | 2,390 |
| numbers, MS | 1,223 | 1,223 | |
| numbers, S1 | 1,006 | 1,006 | |
| numbers, S2 | 73 | 73 | |
| numbers, DECL | 94 | 94 | |
| agrees | 1,494 | 1,495 | 1,475 |
| agrees (tie) | 1 | 1 | 1 |
| does not agree | 0 | 0 | 10 |
| approximate, not the rounding | 7 | 7 | 10 |
| no source found | 13 | 13 | 13 |
| unchanged since submission, not read again | 56 | 56 | 56 |
| not read | 825 | 824 | 825 |

The third thing, by a comparison of the two tables: the 2,271 numbers of the lines that the corrections do not touch are the 2,271 numbers of the census of `fde0040`, in the same order; 0 differ in outcome, source or stored value, and no column differs anywhere.

The 19 numbers of list a:

| item | text and line | printed | point of the block | value compared | outcome |
|---:|---|---|---|---|---|
| 1 | S1, 106 | 0.036 | 2 | 0.03551710426091259 | agrees |
| 2 | S1, 124 | +0.79 | 1 | 0.7948817261477134 | agrees |
| 2 | S1, 124 | 0.86 | 1 | 0.8649609219607093 | agrees |
| 3 | S1, 132 | +0.60 | 1 | 0.6046218487394959 | agrees |
| 3 | S1, 132 | +0.67 | 1 | 0.6747899159663866 | agrees |
| 4 | S1, 100 | 0.974 | 1 | 0.9738335417259514 | agrees |
| 5 | S1, 100 | 0.9% | 5 | 0.853199498117942400 | agrees |
| 6 | MS, 188 | 0.3% | 3, 5 | 0.3329639871632798600 | agrees |
| 6 | MS, 188 | 1.2% | 3, 5 | 1.20417872243991300 | agrees |
| 6 | S2, 13 | 0.3% | 3, 5 | 0.3329639871632798600 | agrees |
| 6 | S2, 13 | 1.2% | 3, 5 | 1.20417872243991300 | agrees |
| 7 | MS, 352 | 20 | 4 | 20 | agrees |
| 7 | MS, 352 | 6 | 4 | 6 | agrees |
| 8 | S2, 13 | 0.40 | 3 | 0.3987629527244023 | agrees |
| 8 | S2, 13 | 0.41 | 3 | 0.4132325295581829 | agrees |
| 8 | S2, 13 | 0.56 | 3 | 0.5626458859483322 | agrees |
| 8 | S2, 13 | 0.58 | 3 | 0.5840658324114181 | agrees |
| 8 | S2, 13 | 0.15 | 3 | 0.15260227576213065 | agrees |
| 8 | S2, 13 | 0.25 | 3 | 0.2546782778972407 | agrees |

### Step 3.6: the rows of the table of sources that changed

`brief12_numbers_sources.csv`: 1,559 rows before, 1,565 now. Rows removed 1, changed 13, added 7; rows of a corrected line that only changed their place in the file: 1. Every row is a row of one of the seven corrected lines. The diff of the table is in the send-back.

| what | text and line | printed | occurrence | source file | rule | columns of the row that changed |
|---|---|---|---:|---|---|---|
| changed | MS, 188 | 1.2% | 1 | `l5c_loading_length_definition.json` | 5f, 3max | formula, note, rule, source_field |
| changed | MS, 352 | 20 | 1 | `S1_Table.xlsx` | 7, 4 | formula, note, source_field |
| changed | MS, 352 | 2 | 2 | `cross_reference_analysis.py` | 4 | note, rule, source_field, source_file |
| changed | S1, 100 | 0.974 | 1 | `breadth_sensitivity_results.json` | 1 | formula, note, rule, source_field, source_file |
| changed | S1, 100 | 0.9% | 1 | `breadth_sensitivity_results.json` | 5f | formula, note, rule, source_field, source_file |
| changed | S1, 106 | 0.035, now 0.036 | 1 | `rv6_bg_quoted_numbers.json` | 7, 2<= | note, printed |
| changed | S1, 124 | +0.80, now +0.79 | 1 | `rv16_same_species_baseline.json` | 1 | printed |
| changed | S1, 124 | 0.87, now 0.86 | 1 | `rv16_same_species_baseline.json` | 1 | printed |
| changed | S1, 132 | +0.61, now +0.60 | 1 | `v4_plant_mechanics.json` | 1 | printed |
| changed | S1, 132 | +0.68, now +0.67 | 1 | `v4_plant_mechanics.json` | 1 | printed |
| changed | S2, 13 | 0.41 | 1 | `rv6_bg_quoted_numbers.json` | 3max | note, rule |
| changed | S2, 13 | 0.58 | 1 | `rv6_bg_quoted_numbers.json` | 3max | note, rule |
| removed | S2, 13 | 0.19 | 1 | `rv6_bg_quoted_numbers.json` | 6, each |  |
| changed | S2, 13 | 1.2% | 1 | `l5c_loading_length_definition.json` | 5f, 3max | formula, note, rule, source_field |
| added | MS, 188 | 0.3% | 1 | `l5c_loading_length_definition.json` | 5f, 3min |  |
| added | MS, 352 | 6 | 2 | `S1_Table.xlsx` | 7, 4 |  |
| added | S2, 13 | 0.40 | 1 | `rv6_bg_quoted_numbers.json` | 3min |  |
| added | S2, 13 | 0.56 | 1 | `rv6_bg_quoted_numbers.json` | 3min |  |
| added | S2, 13 | 0.15 | 1 | `rv6_bg_quoted_numbers.json` | 3min |  |
| added | S2, 13 | 0.25 | 1 | `rv6_bg_quoted_numbers.json` | 3max |  |
| added | S2, 13 | 0.3% | 1 | `l5c_loading_length_definition.json` | 5f, 3min |  |
| moved | S1, 100 | 221 | 1 | | | (its place in the file) |

## Step 4: the file list of the licence note, and the documents

Commit `6abe49f` (2026-12-17 22:25:42 -0500), 7 files. The five points of the step fell together and are one commit (Step 4.6).

- LICENSE-DATA.files.csv: four rows, the four tables from Ensembl BioMart, data/phase1/orthologs_human_mouse.csv, data/macaque/biomart_macaque_human_orthologs.csv, analysis/mouse_lemur/biomart_mouse_lemur_human_orthologs.csv and analysis/gene_conservation/biomart_homology.csv, with the source and the terms of the 13 rows of the ortholog tables of gate 2 and the bytes of each file at the tip, after the last row and in the order of the brief, 55 rows before and 59 now
- LICENSE-DATA.md keeps its bytes
- DEPOSIT_MANIFEST.md, 1 change: the sentence on analysis/gene_conservation/biomart_homology.csv gains the clause that the list names the table and that Ensembl places no restriction on the use of its data
- SCOPE.md, 5 changes: the row of analysis/redteam/revision/PLAN.md, whose dates now run to 2026-12-17 and which names the two blocks that the file has gained
- the script files under analysis/redteam/, 137 for 136, of them 83 for 82 of the revision
- a row for revision/brief12_numbers_census.py in the list of the helpers, builders and records
- the paragraph on the build scripts of the revised paper, of which 47 of 48 built the review copy and the other one is text/src/compare_texts_with_sixth_build.py
- and the row of the comparison scripts of the texts
- every one of the 137 script files under analysis/redteam/ stands in exactly one list, by a script
- CROSSWALK.md, 2 changes: the two rows on the pooled correlations of line 13 of S2 Text take the ranges of the corrected text and give the values of the three pairs
- reproduce/figure_script_map.md, 1 change: the share of the conserved set at low breadth takes the words of line 100 of S1 Text as corrected, and the largest narrowing, 0.0355, stays as the brief says
- docs/submission/plosone/revision/README.md, 1 change: a paragraph that says that the reading copy under review/ is the copy signed off on 13 December 2026 and holds the text as it was before the corrections of 17 December
- RESULTS_brief11.md: the addendum of 17 December 2026 under its title, one paragraph, cut from the brief by a script, and nothing else
- each change is made from the file that holds the fact, and no other document outside the records of the briefs prints a corrected number or quotes a corrected phrase
- the five points of the step are one commit
- not changed: docs/submission/plosone/upload_manifest.csv and the two scripts that carry rule 5 of the block of brief 10B, build_manuscript_docx.py and build_upload_set.py, whose rule on the document part of the clean Word file is put to the adviser (Step 2: the upload set has not followed)
- no text, no input of a build, no check, no test and no script changes
- scripts/check_doc_links.py: 17 anchors in 2 files, 0 dead
- the four gates pass with the changes in place: 232 of 232, 506, 30 of 30, 3 of 3

`LICENSE-DATA.files.csv`, the four rows (55 rows before, 59 now; `LICENSE-DATA.md` keeps its bytes):

| file | bytes | source | terms |
|---|---:|---|---|
| `data/phase1/orthologs_human_mouse.csv` | 1,115,348 | Ensembl BioMart, ortholog table | Third-party table; it stays under the terms of its source: no restriction on the use of its data |
| `data/macaque/biomart_macaque_human_orthologs.csv` | 1,527,862 | Ensembl BioMart, ortholog table | Third-party table; it stays under the terms of its source: no restriction on the use of its data |
| `analysis/mouse_lemur/biomart_mouse_lemur_human_orthologs.csv` | 690,620 | Ensembl BioMart, ortholog table | Third-party table; it stays under the terms of its source: no restriction on the use of its data |
| `analysis/gene_conservation/biomart_homology.csv` | 1,470,809 | Ensembl BioMart, ortholog table | Third-party table; it stays under the terms of its source: no restriction on the use of its data |

The changes of the documents (Step 4.2 to 4.4), each made from the file that holds the fact. The diffs are in the send-back; here each change with its place and the source of the new statement:

| document | place | now reads | the fact comes from |
|---|---|---|---|
| `CROSSWALK.md` | line 461 | \| primate CPC1 loading vs gene length, pooled Spearman ρ \| 0.40 to 0.41 (transcript) and 0.56 to 0.58 (genomic span) across the three pairs; ≈0.34 and ≈0.44 as submitted \| (basal-ganglia deposit); the quoted values are collected h (cut) | line 13 of S2 Text as corrected in Step 2 of this brief (list a, item 8, of the plan block); analysis/redteam/revision/rv6_bg_quoted_numbers.json, `table`, statements 18a and 18c, and `sides.recovered_counts.length_regression` |
| `CROSSWALK.md` | line 462 | \| the same correlation under per-gene standardization \| between 0.15 and 0.25 across the three pairs and the two length measures (≈0.24 as submitted) \| same \| same \| `table`, statement 18a, `recovered_counts.value`, `standardized_ (cut) | line 13 of S2 Text as corrected in Step 2 of this brief (list a, item 8, of the plan block); analysis/redteam/revision/rv6_bg_quoted_numbers.json, `table`, statements 18a and 18c, and `sides.recovered_counts.length_regression` |
| `DEPOSIT_MANIFEST.md` | line 77 | as it was in v1 and v2: analysis/gene_conservation/biomart_homology.csv; LICENSE-DATA.files.csv lists the table, and Ensembl places no restriction on the use of its data. | Step 4.2 of the brief (ruling C of the adviser); LICENSE-DATA.files.csv, which lists the table since Step 4.1; point 3 of LICENSE-DATA.md and the table of terms of DATA_SOURCES.md (Ensembl: no restriction on the use of its data) |
| `SCOPE.md` | line 53 | \| `analysis/redteam/revision/PLAN.md` \| 2026-11-19 to 2026-12-17 \| **Yes** \| PAPER \| The reading rules of the analyses of the revision (RV1 to RV27), of the test inventory that is S13 Table, of the builds of the revised paper, of  (cut) | analysis/redteam/revision/PLAN.md and its history: the commits of the file run from 2026-11-19 to 2026-12-17, as do the dates written in it; since the release commit of 14 December it has gained two blocks, "Brief 12 (issued 2026-12-14)" and "Brief 11, closing (cut) |
| `SCOPE.md` | line 234 | The folder holds 137 script files at the release of December 2026: 17 of Gate 1 and its follow-up, 19 of Gate 2, 18 of Gate 3 and 83 of the revision. | git ls-files at the tip, counted by the rule of Part 3.3 of brief 11 (files under analysis/redteam/ that end in .py, .sh or .R): brief 12 added revision/brief12_numbers_census.py, and no other script file of the folder is new or gone since 0ed4547 |
| `SCOPE.md` | after line 334 | \| PAPER \| Revision: the census of the numbers of the texts (brief 12). It lists every number written in digits in the manuscript outside its reference list, in S1 Text, in S2 Text and in the declarations, and reads each number tha (cut) | the header of analysis/redteam/revision/brief12_numbers_census.py; the plan block of brief 12; Step 3 of this brief (the census made again, commit 42682c2) |
| `SCOPE.md` | lines 362 to 366 | All PAPER. 47 of these 48 scripts built the review copy of the revised paper, which was promoted to the canonical paths in December 2026; `docs/submission/plosone/promotion_map.csv` pairs each canonical file with its review file,  (cut) | git ls-files at the tip (script files under docs/submission/plosone/revision/: one more than at 0ed4547, text/src/compare_texts_with_sixth_build.py); Step 2 of this brief (commit 110db5f): the lines of the three texts that differ from the tip before the step,  (cut) |
| `SCOPE.md` | line 381 | `compare_texts_with_fourth_build.py`, `compare_texts_with_fifth_build.py`, `compare_texts_with_sixth_build.py` \| Compare the three texts of each pass with those of the pass before; the last, written on 17 December 2026, compares t (cut) | docs/submission/plosone/revision/text/src/compare_texts_with_sixth_build.py and what it wrote, text/sixth_build_comparison.txt, both new in Step 2 of this brief |
| `docs/submission/plosone/revision/README.md` | after line 10 | The reading copy under `review/`, its DOCX files and its PDF, is the copy that the author read and signed off on 13 December 2026. It is a record and is not built again. On 17 December 2026 seven lines of the three texts were corr (cut) | ground rule 3 and Step 4.4 of the brief; the plan block "Brief 11, closing step" (points b and c); Step 2 of this brief (commit 110db5f): of the files under review/ only line_map.csv changed, and the three canonical texts are the files under text/, byte for by (cut) |
| `reproduce/figure_script_map.md` | line 229 | has median breadth 35 with 0.9% detected in five or fewer types; | line 100 of S1 Text as corrected in Step 2 of this brief (list a, item 5, of the plan block), whose words the row takes; analysis/conserved_contribution/breadth_sensitivity_results.json, `conserved_set.frac_breadth_min_le_5`, the share of the conserved set at  (cut) |

`RESULTS_brief11.md` gained the addendum of 17 December under its title (483 characters, cut from the brief by a script) and nothing else. Changes by document: `CROSSWALK.md` 2; `DEPOSIT_MANIFEST.md` 1; `SCOPE.md` 5; `docs/submission/plosone/revision/README.md` 1; `reproduce/figure_script_map.md` 1. The three that the brief does not name, `CROSSWALK.md`, `reproduce/figure_script_map.md` and the README of the revision folder, are accepted in the rulings.

## The stop and the rulings

The stop is described at the head. The rulings are in `b11c_ruling1.md` of the scratch folder as they came; the brief stands in everything that they do not change.

### Ruling 1: the rule on the document part of the clean Word file

**Point 1, the plan line, as its own commit:** `1ce0455` (2026-12-17 23:05:54 -0500), `PLAN.md` alone.

- analysis/redteam/revision/PLAN.md: the amendment "Amendment of 2026-12-17 to the block of the closing step: the rule on the document part of the clean Word file", 16 lines after one empty line, appended under the block of the closing step word for word: it was cut by a script from the copy of the rulings of the adviser on the stop before Step 5, and the file was read back against it byte for byte
- it restates rule 5 of the block of brief 10B as build_manuscript_docx.py, in its check 4, and build_upload_set.py carry it: the document part of the clean Word file must have the md5 fb609009f6a651efd0d7bacabc00303f
- no other file changes, and neither script is changed in this commit
- the stop: after Step 4 the upload set of Step 2 had not followed, since both scripts held the document part of the clean Word file against that of the review file signed off on 13 December
- the four gates pass with the amendment in place: 232 of 232, 506, 30 of 30, 3 of 3

**Point 2, the two scripts, as one commit, with the manifest as the changed script writes it:** `df56d03` (2026-12-17 23:11:23 -0500), 3 files.

- docs/submission/plosone/build_manuscript_docx.py, in its check 4, and build_upload_set.py: the document part of the clean Word file must have the md5 fb609009f6a651efd0d7bacabc00303f, which both hold as APPROVED_DOCUMENT_PART_MD5
- the value was not typed: it was taken from the clean file that Step 2 built, and it is the value that the entry point printed then and the value of the amendment
- at the constant a comment says what it is, the document part of the review file signed off on 13 December with the two corrections of 17 December, and names the plan block and its amendment
- each message of refusal names the rule
- nothing changes in either script but the rule and the words that state it, in comments, docstrings and messages: 28 lines added and 14 removed in the first, 22 and 11 in the second
- the code is that of the change tried before the rulings, and the words differ from it in 6 places, which the results of the step list
- the docstrings that stated the rule in its first form and now state it as it is: point 4 of the header of the first script, and in the second the line of its header on the two DOCX files and the docstring of check_built
- the line of that header and the message on the copies now say that each copy is the file of the review copy, which for S1 Text and S2 Text carries the corrections approved on 17 December
- no document outside the records of the briefs states the rule, and the records of brief 10B, which state it as it stood on 14 December, stay
- build_upload_set.py: 2 copies written, 28 already there
- --check: 32 of 32
- upload_manifest.csv, as the script wrote it: 4 rows of 32 change and no other: CellWarp_PLOSONE_manuscript.docx, 79,570 bytes, md5 10d0cfda3f1731e52ae368a4f010681a
- CellWarp_PLOSONE_manuscript_tracked_changes.docx, 96,038 bytes, md5 e9bca1c80a3dea3db4c17954460db18b
- S1_Text.txt, 60,527 bytes, md5 074caa73451929b6e89b0f37e477bced
- S2_Text.txt, 6,841 bytes, md5 d8a51bb95fa6e32db07305990a19ccc8
- the two Word files are those that Step 2 built and were not built again
- the document part of the review file signed off on 13 December and that of the clean file of 14 December have the md5 063d25589c7d1c1aed55210ebe310c69, that of the new clean file fb609009f6a651efd0d7bacabc00303f
- cut before every paragraph, the first and the third differ in paragraphs 105 and 178 of 197 and in no other: "at most" became "0.3% to" in line 188 of the manuscript and "datasets)." became "of the 6)." in line 352
- the clean file of 14 December is refused by build_upload_set.py: in both of its modes in an export in the scratch folder, and by the script of the clone run on a copy of the upload folder in the scratch folder, so that the file never stood in the upload folder itself
- the entry point, put into an export of 52aada0, builds the document part of 14 December from the texts before the corrections and refuses it
- the entry point of the clone, writing to a scratch path, ends with status 0
- the four gates pass with the changes in place: 232 of 232, 506, 30 of 30, 3 of 3

**"If the diff you apply differs from the one you tried, say where."** The code is that of the trial; only words differ, in 6 places, one for each hunk of the diff below (the trial against what was applied; lines added and removed against the tip before the commit: `build_manuscript_docx.py` +28 -14; `build_upload_set.py` +22 -11; `upload_manifest.csv` +4 -4):

1. `build_manuscript_docx.py`, point 4 of its header: the last clause names the plan block of brief 10B and the amendment of 2026-12-17 that restates its rule 5, where the trial named the plan block of this step.
2. `build_manuscript_docx.py`, the comment at the constant: it says what the constant is, the document part as the author approved it (the review file of 13 December with the two corrections of 17 December), and names the plan block and its amendment, as the ruling asks.
3. `build_manuscript_docx.py`, the message of refusal: it gives the md5 that is asked for and names the rule.
4. `build_upload_set.py`, the line of its header on the two DOCX files: it names the rule and its amendment.
5. `build_upload_set.py`, the comment at the constant: as in the entry point, with one line that the entry point holds the same value.
6. `build_upload_set.py`, the message of refusal: it names the rule.

```diff
--- tried/build_manuscript_docx.py
+++ to-apply/build_manuscript_docx.py
@@ -30,8 +30,8 @@
      built again. The md5 of the written part, of the approved part and of the part
      of the review DOCX are printed. If the written part is not the approved part,
      the written file stays where it is and this script ends with status 1 (rule 5
-     of the plan block of brief 10B in analysis/redteam/revision/PLAN.md, as point c
-     of the block "Brief 11, closing step" restates it).
+     of the plan block of brief 10B in analysis/redteam/revision/PLAN.md, as the
+     amendment of 2026-12-17 to the block "Brief 11, closing step" restates it).
 
 If check 1 or 2 fails, nothing is built.
 
@@ -71,8 +71,11 @@
 REVIEW_DOCX = HERE / "revision" / "review" / "CellWarp_PLOSONE_manuscript_revised.docx"
 DEFAULT_OUTPUT = HERE / "upload" / "CellWarp_PLOSONE_manuscript.docx"
 DOCUMENT_PART = "word/document.xml"
-# The document part that the author approved on 17 December 2026 (analysis/redteam/revision/PLAN.md,
-# block "Brief 11, closing step", point c): that of the review DOCX with the two corrections of that step.
+# The md5 of the document part as the author approved it on 17 December 2026: the part
+# word/document.xml of the review file that he signed off on 13 December, with the two
+# corrections of 17 December (lines 188 and 352 of the manuscript) and no other difference.
+# Rule 5 of the plan block of brief 10B, as the amendment of 2026-12-17 to the block
+# "Brief 11, closing step" restates it (analysis/redteam/revision/PLAN.md).
 APPROVED_DOCUMENT_PART_MD5 = "fb609009f6a651efd0d7bacabc00303f"
 
 
@@ -191,8 +194,11 @@
           % (len(signed), hashlib.md5(signed).hexdigest()))
     if built_md5 != APPROVED_DOCUMENT_PART_MD5:
         sys.exit("ERROR: the document part of %s is not the part that the author approved on "
-                 "17 December 2026. The written file is left where it is; it is not the DOCX for upload."
-                 % shown(output))
+                 "17 December 2026 (md5 %s). The written file is left where it is; it is not the "
+                 "DOCX for upload. The rule is rule 5 of the plan block of brief 10B, as the "
+                 'amendment of 2026-12-17 to the block "Brief 11, closing step" restates it '
+                 "(analysis/redteam/revision/PLAN.md)."
+                 % (shown(output), APPROVED_DOCUMENT_PART_MD5))
     print("  the written part is the approved    yes")
     print()
     print("WRITTEN  %s  (%d bytes, md5 %s)"
--- tried/build_upload_set.py
+++ to-apply/build_upload_set.py
@@ -35,7 +35,8 @@
   * The two DOCX files are in the folder, and the part word/document.xml of the manuscript is
     the part that the author approved on 17 December 2026 (APPROVED_DOCUMENT_PART_MD5 below):
     that of the review DOCX that he signed off, with the two corrections of the closing step
-    of brief 11 and no other difference.
+    of brief 11 and no other difference (rule 5 of the plan block of brief 10B, as the
+    amendment of 2026-12-17 to the block "Brief 11, closing step" restates it).
   * After copying, every copy has the bytes of its source, and the folder holds no other file
     (a file whose name begins with a dot is not counted and is named in the output).
 
@@ -62,8 +63,11 @@
 PROMOTION_MAP = HERE / "promotion_map.csv"
 MANIFEST = HERE / "upload_manifest.csv"
 DOCUMENT_PART = "word/document.xml"
-# The document part that the author approved on 17 December 2026 (analysis/redteam/revision/PLAN.md, block
-# "Brief 11, closing step", point c); docs/submission/plosone/build_manuscript_docx.py holds the same value.
+# The md5 of the document part as the author approved it on 17 December 2026: the part word/document.xml of
+# the review file that he signed off on 13 December, with the two corrections of 17 December (lines 188 and
+# 352 of the manuscript) and no other difference. Rule 5 of the plan block of brief 10B, as the amendment of
+# 2026-12-17 to the block "Brief 11, closing step" restates it (analysis/redteam/revision/PLAN.md).
+# docs/submission/plosone/build_manuscript_docx.py holds the same value.
 APPROVED_DOCUMENT_PART_MD5 = "fb609009f6a651efd0d7bacabc00303f"
 
 # The two files that are built into the folder: name, item, the script that builds it.
@@ -132,7 +136,9 @@
             fail("%s is not in %s; build it with %s" % (name, UPLOAD.relative_to(REPO_ROOT), builder))
     with zipfile.ZipFile(UPLOAD / BUILT[0][0]) as built:
         if md5(built.read(DOCUMENT_PART)) != APPROVED_DOCUMENT_PART_MD5:
-            fail("the part %s of %s is not the part that the author approved on 17 December 2026 (md5 %s)"
+            fail("the part %s of %s is not the part that the author approved on 17 December 2026 (md5 %s): "
+                 "rule 5 of the plan block of brief 10B, as the amendment of 2026-12-17 to the block "
+                 '"Brief 11, closing step" restates it (analysis/redteam/revision/PLAN.md)'
                  % (DOCUMENT_PART, BUILT[0][0], APPROVED_DOCUMENT_PART_MD5))
 
 
```

**"A document or a docstring that states the rule in its first form states it as it now is. List each."**

- `docs/submission/plosone/build_manuscript_docx.py`, the docstring at its head, point 4.
- `docs/submission/plosone/build_upload_set.py`, the docstring at its head, the line on the two DOCX files.
- `docs/submission/plosone/build_upload_set.py`, the docstring of `check_built()`.
- With them, in the same file, the line of the header and the message on the 30 byte copies now say that each copy is the file of the review copy, which for S1 Text and S2 Text carries the corrections approved on 17 December. These two do not state the rule on the document part; they would have been untrue of the two corrected texts.
- No document outside the records of the briefs states the rule: `promote_review_copy.py` states rule (1) of the block of brief 10B, and `reproduce/README.md` and the README of the revision folder describe the entry point without the rule (entry 144).
- Records that state the rule as it stood on 14 December, and stay: the block of brief 10B in `PLAN.md`, `RESULTS_brief10b.md`, `brief10b_results.py`, `brief10b_step0_check.py`, `brief10b_step6_docx_check.py` with its record, `brief10b_step7_markup_check.py`, and the command logs (entry 142).

**Point 3, the document part of three files** (entry 156):

| file | bytes | md5 of the file | bytes of `word/document.xml` | md5 of `word/document.xml` |
|---|---:|---|---:|---|
| the review file signed off on 13 December | 79,566 | `46d70bb704051d70058cacf77c20aae7` | 154,309 | `063d25589c7d1c1aed55210ebe310c69` |
| the clean file of 14 December | 79,566 | `99d116365c2eef305ad0ee14a54daaf8` | 154,309 | `063d25589c7d1c1aed55210ebe310c69` |
| the new clean file | 79,570 | `10d0cfda3f1731e52ae368a4f010681a` | 154,309 | `fb609009f6a651efd0d7bacabc00303f` |

The first two are equal, and the third is `fb609009f6a651efd0d7bacabc00303f`, the value of the amendment and of the constant in both scripts. Cut before every paragraph, the first and the third have 198 pieces each (197 paragraphs); pieces 105 and 178 differ and no other. The difference as text:

- paragraph 105 (line 188 of the manuscript): "at most" became "0.3% to". Before: "with transcript length −0.03 to 0.00; at most 1.2% of the loading's squared norm". After: "with transcript length −0.03 to 0.00; 0.3% to 1.2% of the loading's squared norm". The characters that differ: "at most" and "0.3% to".
- paragraph 178 (line 352 of the manuscript; the paragraph joins the title of the caption with that line): "datasets)." became "of the 6).". Before: "6 replications/extensions; 20 types in ≥2 datasets). Sheet 3: Three-species Procrustes results summary". After: "6 replications/extensions; 20 types in ≥2 of the 6). Sheet 3: Three-species Procrustes results summary". The characters that differ: "datasets" and "of the 6".

**Point 4, in the clone** (entry 154): `build_upload_set.py`, then its `--check`.

```
copies: 2 written, 28 already there with the bytes of their source; each is the file of the review copy
built files found: CellWarp_PLOSONE_manuscript.docx, CellWarp_PLOSONE_manuscript_tracked_changes.docx
wrote docs/submission/plosone/upload_manifest.csv: 32 rows, 9401528 bytes in all
CHECK OK: 32 of 32 files of the folder are those of the manifest: 30 byte copies of their canonical files, and 2 DOCX files as built
```

Of the 32 rows of `upload_manifest.csv`, 4 changed and no other; the same four files of the upload folder are the ones that differ from the set of 14 December:

| file | bytes, 14 December | md5, 14 December | bytes now | md5 now |
|---|---:|---|---:|---|
| `CellWarp_PLOSONE_manuscript.docx` | 79,566 | `99d116365c2eef305ad0ee14a54daaf8` | 79,570 | `10d0cfda3f1731e52ae368a4f010681a` |
| `CellWarp_PLOSONE_manuscript_tracked_changes.docx` | 96,019 | `a55cc56689731b982c92f3f6c09e40ce` | 96,038 | `e9bca1c80a3dea3db4c17954460db18b` |
| `S1_Text.txt` | 60,499 | `4b9bb5dc2df279e01ba32a94949afd0d` | 60,527 | `074caa73451929b6e89b0f37e477bced` |
| `S2_Text.txt` | 6,794 | `9d5da1fe9b2ac8e74d5548990ac3ae83` | 6,841 | `d8a51bb95fa6e32db07305990a19ccc8` |

The clean file of 14 December is refused (entry 157). The script of the clone was loaded with its folder set to a copy of the upload folder in the scratch folder. On the copy as it stands it ends with status 0; with the file of 14 December in the place of the clean file it ends with status 1 and names the rule:

```
CHECK OK: 32 of 32 files of the folder are those of the manifest: 30 byte copies of their canonical files, and 2 DOCX files as built
build_upload_set: STOPPED: the part word/document.xml of CellWarp_PLOSONE_manuscript.docx is not the part that the author approved on 17 December 2026 (md5 fb609009f6a651efd0d7bacabc00303f): rule 5 of the plan block of brief 10B, as the amendment of 2026-12-17 to the block "Brief 11, closing step" restates it (analysis/redteam/revision/PLAN.md)
```

Before the clone was changed the same two scripts, byte for byte, were tried in an export of the tip in the scratch folder (entry 151): the check before the copies follow stops, the build writes two copies, the check then passes, four rows of the manifest change, and the file of 14 December is refused in both modes. The entry point was tried on an export of `52aada0`, which holds the texts before the corrections: it builds the document part of 14 December and refuses it (entry 152). The gates then ran in the clone with the changes in place, before the commit.

### Ruling 2: the table of the deposit sentences

Carried out in Step 7: the table is `deposit_statements_at_release_62ce95f.csv`, and `deposit_statements_at_release.csv` is not touched. Step 10.2 and the send-back take the new file.

### Noted in the rulings: the lookup on S1 Table (read-only, no file changes)

By a scratch script that opens the workbooks and reads the scripts as text; it runs no analysis (24 checks, 0 not holding, at its second run, entry 202). The upload file `S1_Table.xlsx` has 9,165 bytes and the md5 `c6960a2470bc1c39e93d86c6febcd7cc`, the value of the rulings. Sheet 2, "Cross-Atlas Ranking", has 35 rows; in 12 of them the column `n_replications` is one more than the six rank columns show, in 23 it is equal, and the types with two or more are 20 by either count.

- **Which dataset the seventh is.** The harmonized CellHint replication: the rank column `CellHint_harmonized_rank` of the table of ranks, read from `analysis/harmonized_replication/harmonized_residuals_cellhint.csv`, column `residual_magnitude` (the comment of the script: "CellHint harmonized (12-type restricted set)"). The file has 12 rows, and the 12 types among the 35 are the 12 types in which the column is one more: B cell; CD4-positive, alpha-beta T cell; CD8-positive, alpha-beta T cell; endothelial cell; fibroblast; hepatocyte; macrophage; monocyte; myeloid dendritic cell; natural killer cell; plasma cell; smooth muscle cell.
- **Which script computes the column, and from which file.** `analysis/cross_reference/cross_reference_analysis.py` counts, for each type, the replications that hold it (line 180; the 7 replications are named in lines 134 to 144: Sun2023, PanSci, CellHint, CellHint_harmonized, Pan_Census, Macaque, Mouse_lemur) and writes the count as the column `n_replications_present` of `analysis/cross_reference/master_ranking_table.csv` (line 195). `scripts/create_table_S1.py` reads that table (line 129) and writes the column onto the sheet as `n_replications` (line 151); of the rank columns it writes six, not the seventh. The builder of the revised table, `docs/submission/plosone/revision/tables/src/build_S1.py`, does not write the column.
- **Whether sheet 2 as submitted had the same six rank columns and the same count.** Yes. At `4b2d14b` the workbook is tracked at two paths with the same bytes (`docs/supplementary_materials/table_S1.xlsx`, 9,161 bytes, md5 `48f3138a7c91390265cec72f5a290ccf`; `docs/submission/figures_for_review/Table_S1.xlsx`, 9,161 bytes, md5 `48f3138a7c91390265cec72f5a290ccf`). Its sheet 2 has the same header, the same six rank columns in the same order and the column `n_replications`, with the same value in every row; there too it is one more than the six show in 12 rows and equal in 23. Between the sheet as submitted and the upload file the cells of two rank columns differ, those that the revision wrote again (`PanCensus_rank` 15 cells, `Mouse_lemur_rank` 9 cells), and no other. The table of ranks and the two scripts are at the tip the files of `4b2d14b`.

The canonical path `docs/supplementary_materials/table_S1.xlsx` holds since the promotion of brief 10B (commit `1e2cffb`) the revised table, with the bytes of the upload file.

## Step 5: the release commit and the two archives

**5.1. The release commit:** `62ce95f` (`62ce95f8fd8833be7b8cda702c81495221ea1464`, 2026-12-17 23:12:47 -0500), `CITATION.cff` alone: line 13, "date-released: 2026-12-14" became "date-released: 2026-12-17", the day that the commit carries. 11 commits stand after `0ed4547` and before it. Stop point 5 was not reached.

- CITATION.cff, line 13: "date-released: 2026-12-14" becomes "date-released: 2026-12-17", the day that this commit carries, and nothing else changes
- this commit is the release commit: the last of the commits that the two archives hold
- it supersedes the release commit of 14 December, 0ed4547, whose archives were never uploaded or published
- 11 commits stand after 0ed4547 and before this one: the two commits of the records of brief 11, the commits of brief 12 and the commits of this step
- the four gates pass with the change in place: 232 of 232, 506, 30 of 30, 3 of 3
- they run once more on this commit, and scripts/build_deposit_archives.py builds the two archives from it
- nothing is pushed, tagged, uploaded or published

**5.2. The two archives** (entry 165), built by `scripts/build_deposit_archives.py` from the release commit into `~/Downloads`, with the listing `deposit_listing_62ce95f.csv` (1,742 rows, sha256 `9f4531c0259c1c8306ca08c1a7a49e7f7e142c1362101f96487bf010a8a8a452`). The check of brief 11, run on them: 19 checks, none failed.

- the listing has one row for each tracked file of the commit: 1742 rows, 1742 tracked files
- the bytes of the listing are those of git ls-tree -l
- the work tree is at the commit and clean, and every file of it has the sha256 of its row: 1742 files read
- every row is in the code selection
- cellwarp-code-62ce95f.zip: every entry lies under the one wrapper cellwarp-code-62ce95f/
- cellwarp-code-62ce95f.zip: the path list without the wrapper equals the selection of the listing, in the order of git: 1742 files
- cellwarp-code-62ce95f.zip: unzip -t finds every stored checksum good: No errors detected in compressed data
- cellwarp-code-62ce95f.zip: every file entry has the bytes and the sha256 of its row of the listing: 1742 entries read
- cellwarp-code-62ce95f.zip: the comment of the archive is the commit
- cellwarp-data-62ce95f.zip: every entry lies under the one wrapper cellwarp-data-62ce95f/
- cellwarp-data-62ce95f.zip: the path list without the wrapper equals the selection of the listing, in the order of git: 729 files
- cellwarp-data-62ce95f.zip: unzip -t finds every stored checksum good: No errors detected in compressed data
- cellwarp-data-62ce95f.zip: every file entry has the bytes and the sha256 of its row of the listing: 729 entries read
- cellwarp-data-62ce95f.zip: the comment of the archive is the commit
- the outputs archive holds the eight files of Part 1: 8 of 8
- the eight have the sha256 that Part 1 recorded for them: 8 of 8 found equal in the records of Part 1
- the outputs archive holds no file under analysis/redteam/
- the outputs archive holds no .gitkeep and not the ortholog reference table
- every file of the outputs archive is under output/, figures/ or analysis/

**5.3. Against the archives of `0ed4547`.** The code archive: 1,729 files then, 1,742 now; new 13, gone 0, changed 34. Every file that differs is touched by a commit between the two, each commit is a step of this brief, a step of brief 12 or a record of brief 11, and no commit touches a file that does not differ.

| accounted for by | what | files |
|---|---|---:|
| brief 12, Step 1 | changed | 1 |
| brief 12, Step 4 | new | 2 |
| brief 12, Steps 2 and 3 | new | 4 |
| record of brief 11 | new | 5 |
| this brief, Step 1 | changed | 1 |
| this brief, Step 2 | changed | 26 |
| this brief, Step 2 | new | 2 |
| this brief, Step 3 | new | 5 |
| this brief, Step 4 | changed | 6 |
| this brief, Step 4 | new | 1 |
| this brief, Step 5 | changed | 1 |
| this brief, the amendment of the plan (ruling 1) | changed | 1 |

| file | what | commits | accounted for by |
|---|---|---|---|
| `analysis/redteam/revision/COMMANDS_brief11.log` | new | `567fab7`, `a126d3a` | record of brief 11 |
| `analysis/redteam/revision/COMMANDS_brief12.log` | new | `52aada0` | brief 12, Step 4 |
| `analysis/redteam/revision/RESULTS_brief11.md` | new | `567fab7`, `6abe49f` | record of brief 11; this brief, Step 4 |
| `analysis/redteam/revision/RESULTS_brief12.md` | new | `52aada0`, `42682c2` | brief 12, Step 4; this brief, Step 3 |
| `analysis/redteam/revision/brief11_note_for_part9.md` | new | `567fab7` | record of brief 11 |
| `analysis/redteam/revision/brief12_numbers_census.csv` | new | `fde0040`, `42682c2` | brief 12, Steps 2 and 3; this brief, Step 3 |
| `analysis/redteam/revision/brief12_numbers_census.json` | new | `fde0040`, `42682c2` | brief 12, Steps 2 and 3; this brief, Step 3 |
| `analysis/redteam/revision/brief12_numbers_census.py` | new | `fde0040`, `42682c2` | brief 12, Steps 2 and 3; this brief, Step 3 |
| `analysis/redteam/revision/brief12_numbers_sources.csv` | new | `fde0040`, `42682c2` | brief 12, Steps 2 and 3; this brief, Step 3 |
| `analysis/redteam/revision/deposit_listing_0ed4547.csv` | new | `567fab7` | record of brief 11 |
| `analysis/redteam/revision/deposit_statements_at_release.csv` | new | `567fab7` | record of brief 11 |
| `docs/submission/plosone/revision/text/sixth_build_comparison.txt` | new | `110db5f` | this brief, Step 2 |
| `docs/submission/plosone/revision/text/src/compare_texts_with_sixth_build.py` | new | `110db5f` | this brief, Step 2 |
| `CITATION.cff` | changed | `62ce95f` | this brief, Step 5 |
| `CROSSWALK.md` | changed | `6abe49f` | this brief, Step 4 |
| `DEPOSIT_MANIFEST.md` | changed | `6abe49f` | this brief, Step 4 |
| `LICENSE-DATA.files.csv` | changed | `6abe49f` | this brief, Step 4 |
| `SCOPE.md` | changed | `6abe49f` | this brief, Step 4 |
| `analysis/redteam/revision/PLAN.md` | changed | `c1124e8`, `2333d17`, `1ce0455` | brief 12, Step 1; this brief, Step 1; this brief, the amendment of the plan (ruling 1) |
| `analysis/redteam/revision/brief10b_step4_readings.json` | changed | `110db5f` | this brief, Step 2 |
| `analysis/redteam/revision/validate_checks_after_promotion.csv` | changed | `110db5f` | this brief, Step 2 |
| `docs/submission/plosone/S1_Text.txt` | changed | `110db5f` | this brief, Step 2 |
| `docs/submission/plosone/S2_Text.txt` | changed | `110db5f` | this brief, Step 2 |
| `docs/submission/plosone/build_manuscript_docx.py` | changed | `df56d03` | this brief, Step 2 |
| `docs/submission/plosone/build_upload_set.py` | changed | `df56d03` | this brief, Step 2 |
| `docs/submission/plosone/manuscript_combined.txt` | changed | `110db5f` | this brief, Step 2 |
| `docs/submission/plosone/promotion_record.csv` | changed | `110db5f` | this brief, Step 2 |
| `docs/submission/plosone/revision/README.md` | changed | `6abe49f` | this brief, Step 4 |
| `docs/submission/plosone/revision/inputs/MAIN_TEXT_PROPOSED.md` | changed | `110db5f` | this brief, Step 2 |
| `docs/submission/plosone/revision/inputs/SUPPORTING_TEXT_PROPOSED.md` | changed | `110db5f` | this brief, Step 2 |
| `docs/submission/plosone/revision/review/line_map.csv` | changed | `110db5f` | this brief, Step 2 |
| `docs/submission/plosone/revision/text/S1_Text.diff` | changed | `110db5f` | this brief, Step 2 |
| `docs/submission/plosone/revision/text/S1_Text.txt` | changed | `110db5f` | this brief, Step 2 |
| `docs/submission/plosone/revision/text/S2_Text.diff` | changed | `110db5f` | this brief, Step 2 |
| `docs/submission/plosone/revision/text/S2_Text.txt` | changed | `110db5f` | this brief, Step 2 |
| `docs/submission/plosone/revision/text/apply_main_text.entries.json` | changed | `110db5f` | this brief, Step 2 |
| `docs/submission/plosone/revision/text/apply_main_text.log` | changed | `110db5f` | this brief, Step 2 |
| `docs/submission/plosone/revision/text/apply_supporting_text.entries.json` | changed | `110db5f` | this brief, Step 2 |
| `docs/submission/plosone/revision/text/apply_supporting_text.log` | changed | `110db5f` | this brief, Step 2 |
| `docs/submission/plosone/revision/text/check_revised_texts.log` | changed | `110db5f` | this brief, Step 2 |
| `docs/submission/plosone/revision/text/manuscript_combined.diff` | changed | `110db5f` | this brief, Step 2 |
| `docs/submission/plosone/revision/text/manuscript_combined.txt` | changed | `110db5f` | this brief, Step 2 |
| `docs/submission/plosone/revision/text/manuscript_structure.json` | changed | `110db5f` | this brief, Step 2 |
| `docs/submission/plosone/upload_manifest.csv` | changed | `df56d03` | this brief, Step 2 |
| `reproduce/MANUSCRIPT_MD5` | changed | `110db5f` | this brief, Step 2 |
| `reproduce/figure_script_map.md` | changed | `6abe49f` | this brief, Step 4 |
| `reproduce/validate.py` | changed | `110db5f` | this brief, Step 2 |

The outputs archive: see item 5 at the head. It holds the same 729 files with the same content; the wrapper folder, the comment and the time of the entries differ, and nothing else.

**5.4.** The code archive holds the three texts with the md5 of Step 2.4 (`manuscript_combined.txt` `499a9d7352069b313420019ba55901f2`; `S1_Text.txt` `074caa73451929b6e89b0f37e477bced`; `S2_Text.txt` `d8a51bb95fa6e32db07305990a19ccc8`) and both input files with the sha256 of Step 0.2 (`SUPPORTING_TEXT_PROPOSED.md` `2e4508679be778db4e3322e233a38116bded0c5cd620ee057ec50de5c8353570`; `MAIN_TEXT_PROPOSED.md` `5a8ab5c6dfd06e2e3f25d15689d19b18793d465cc900249e173e38cd66370bae`).

**5.5. The clean-environment test**, on the unpacked code archive, by the route of its README ("Reproduce in Docker") and with the commands of 14 December. Stop point 8 was not reached. The build (entry 172; start 2026-12-17 23:15:04 -0500, real 2m11.017s, end 2026-12-17 23:17:15 -0500): the four gates ran in it, 232 of 232 checks, 506 tests, 30 of 30 pairs, 3 pins. The run (entry 173; start 2026-12-17 23:17:22 -0500, real 5m20.744s, end 2026-12-17 23:22:43 -0500): the four gates again, 232 of 232 checks, 506 tests, 30 of 30 pairs, 3 pins, and the fast path without a download, obs/null 0.5223 (published 0.522, PASS), runtime 313.9 s. The image was removed afterwards.

What was installed, and from where (entry 174, by the kept script of brief 11 on the two kept outputs):

- the base image: `FROM --platform=linux/amd64 ubuntu:22.04` (docker.io/library/ubuntu:22.04@sha256:f8094bc50f643efc04935a4bc01e4050c7e117cfaefc6653c8215aa876f7762f)
- apt, requests by host: archive.ubuntu.com 130; security.ubuntu.com 11; ppa.launchpadcontent.net 6; packages newly installed by the two `apt-get install` of the Dockerfile: 111 and 6; packages set up: 118
- Python: libpython3.12-stdlib:amd64 3.12.16-1+jammy1; python3.12 3.12.16-1+jammy1; python3.12-venv 3.12.16-1+jammy1, from the deadsnakes PPA (Adding deb entry to /etc/apt/sources.list.d/deadsnakes-ubuntu-ppa-jammy.list)
- pip, by the commands of the Dockerfile `.venv/bin/pip install --upgrade pip` and `.venv/bin/pip install -e ".[dev]"`: pip-26.3.1, then 59 packages, with 116 downloads from the index that pip is configured for; the Dockerfile holds no curl and no wget

## Step 6: the basal-ganglia repository

**6.1.** Confirmed on the release commit before the words were written (entry 177): `src/cellwarp/procrustes.py` is the blob `04cd70de886b1e9c17701b8576bd4af553dc0186` at the pin `4fca942` and at the release commit; the pin is an ancestor of the release commit, and none of the 386 commits between them touches the file; of the 9 files of `src/cellwarp/` at the release commit `figure_style.py` alone differs, and `procrustes.py` does not name it.

`README.md`, paragraph "What is pinned": the words "(`0ed4547`, from which version 4 of the code record 10.5281/zenodo.20735611 was built)" became "(tag `zenodo-v4-2026-12`, from which version 4 of the code record 10.5281/zenodo.20735611 was built)". The paragraph is wrapped as the README wraps it: 9 lines before and after, the longest 80 characters; the file keeps its 488 lines (29,812 bytes then, 29,826 now). It now reads:

```
`src/cellwarp/procrustes.py` is byte-identical between the pinned commit and the
release commit of the paper's code repository for the revised paper (tag
`zenodo-v4-2026-12`, from which version 4 of the code record
10.5281/zenodo.20735611 was built), so the pin is not stale: the only module
that differs in `src/cellwarp/` between them is `figure_style.py`, a plotting
helper that nothing here imports and that `procrustes.py` does not reach. The
recomputation of version 2 imported `cellwarp` from that repository and not from
an install of the pin; `procrustes.py` has no commit there after the pinned one,
so the module that ran is the pinned file.
```

**6.2.** One commit, `30fca3c` (2026-12-17 23:27:53 -0500): "Version 2: the release commit of the code repository named by its tag". No rerun. `git diff --stat 1dc8263..HEAD` names `README.md` alone (entry 181):

```
README.md | 16 ++++++++--------
 1 file changed, 8 insertions(+), 8 deletions(-)
```

**6.3.** The archive by the rule of Part 4 of brief 11, `~/Downloads/cellwarp-basal-ganglia-30fca3c.zip` (entry 183). Read back: its path list is that of `git ls-files`, 113 paths in the same order; every checksum of an entry is good; the extracted files equal the work tree, 113 of 113. Against the archive of `1dc8263`: the same paths in the same order and the same folder entries; 112 files with the same content; `README.md` alone differs.

## Step 7: the deposit sentences

`analysis/redteam/revision/deposit_statements_at_release_62ce95f.csv` (entry 185), written by the kept script of brief 11 as it is, against the three archives of this step. Stop point 6 was not reached: 72 rows, borne out 66; no file implied 6; the table of 14 December had the same.

| record meant | borne out | no file implied |
|---|---:|---:|
| code | 41 | 3 |
| basal ganglia | 10 | 0 |
| not named in the sentence | 8 | 2 |
| code; outputs | 1 | 1 |
| outputs | 4 | 0 |
| code (the manifest) | 1 | 0 |
| basal ganglia; outputs | 1 | 0 |

Against the table of 14 December, row by row (entry 186): the same 72 ids in the same order; every row has the outcome, the sentence and the text that it had; no row names a file that an archive does not hold. Columns that differ, with the count of rows: `archives` 69; `other_checks` 5; `n_files` 2; `n_held` 2; `files_held_and_where` 2. The column `archives` names the archive files, which carry the new commits. The other columns differ in counts that follow the tree; `files_held_and_where`, which lists the files, differs in the rows in which `n_files` does (MS:234.18, DECL:29.1) and is not printed here:

| id | column | 14 December | now |
|---|---|---|---|
| MS:234.1 | `other_checks` | the archive holds every tracked file of the release commit: 1729 of 1729 \| LICENSE in the archive begins 'MIT License' | the archive holds every tracked file of the release commit: 1742 of 1742 \| LICENSE in the archive begins 'MIT License' |
| MS:234.18 | `n_files` | 449 | 460 |
| MS:234.18 | `n_held` | 449 | 460 |
| MS:234.18 | `other_checks` | under analysis/redteam/ the code archive holds 449 files: 4 plans, 136 scripts, 165 result files of the data types; the outputs archive holds 0 | under analysis/redteam/ the code archive holds 460 files: 4 plans, 137 scripts, 170 result files of the data types; the outputs archive holds 0 |
| DECL:19.1 | `other_checks` | the archive holds every tracked file of the release commit: 1729 of 1729 \| LICENSE in the archive begins 'MIT License' | the archive holds every tracked file of the release commit: 1742 of 1742 \| LICENSE in the archive begins 'MIT License' |
| DECL:29.1 | `n_files` | 449 | 460 |
| DECL:29.1 | `n_held` | 449 | 460 |
| DECL:29.1 | `other_checks` | under analysis/redteam/ the code archive holds 449 files: 4 plans, 136 scripts, 165 result files of the data types; the outputs archive holds 0 | under analysis/redteam/ the code archive holds 460 files: 4 plans, 137 scripts, 170 result files of the data types; the outputs archive holds 0 |
| DECL:141.1 | `other_checks` | the archive holds every tracked file of the release commit: 1729 of 1729 | the archive holds every tracked file of the release commit: 1742 of 1742 |

Every sentence stands at the place that its id gives, in the texts of the new code archive (MS 29; S1 16; S2 5; DECL 23); the places are 73 for 72 rows, since the row "MS:234.8 and DECL:30.1, the clause" names two. The seven corrected lines: the deposit sentences that stand on a corrected line stand word for word in both versions of the line, and no piece of a line that changed holds a word of deposit:

| text | line | deposit sentences on the line | they stand in both versions | pieces of the line that changed | changed pieces with a word of deposit |
|---|---:|---|---|---:|---:|
| MS | 188 | MS:188.7 | yes | 1 | 0 |
| MS | 352 | none | yes | 1 | 0 |
| S1 | 100 | S1:100.5 | yes | 2 | 0 |
| S1 | 106 | none | yes | 1 | 0 |
| S1 | 124 | none | yes | 2 | 0 |
| S1 | 132 | none | yes | 1 | 0 |
| S2 | 13 | none | yes | 2 | 0 |

## Step 8: the forms

`~/Downloads/zenodo_forms_december_2026.md` (433 lines, 17,200 bytes, sha256 `465050e0e32049389004315a7e5f3f0b8f04247ecc031c448b653e3383c95b53`), written on 17 December 2026 by the generator of brief 11, adapted by exact replacement (entry 193; the file was written twice within the same minutes, see the list of the steps that did not go as written). 29 checks of the generator, none failed. Stop point 7 was not reached.

Fields marked as differing from the published version: the code record, Publication date, Creators, Version; the outputs record, Publication date, Description, Version; the basal-ganglia record, Publication date, Description, Version. The day of publication, the version and the description of the outputs record were marked so on 14 December too. The two fields changed by ruling:

- **Code record, creator.** Affiliation: `Independent Researcher`, marked as differing from the published version, which has none.
- **Basal-ganglia record, description.** The text of the brief, character for character (7 sentences where the published version 1 has 5), marked as differing.

The new description, statement by statement, against the archive of the new commit of that repository. The two new sentences and the last clause are checked against its README and its `LICENSE`:

| statement | borne out | how it was checked |
|---|---|---|
| Independent primate replication of the CellWarp two-layer decomposition, containing both the analysis code and the derived data it runs on. | yes | the archive holds 16 scripts under analysis/bg/ and 8 statistic archives (.npz) |
| On a harmonized 10x basal-ganglia atlas it reproduces the finding that the configuration-optimal Procrustes alignment compresses the within-type covariance axis while it remains above its permutation null, across three same-protocol cross-species pairs (Human–Macaque, Human–Marmoset, Macaque–Marmoset) under both unscaled and per-gene-standardized weightings. | yes | the three result files of version 2, 3 pairs by 2 weightings by k = 1, 3, 5: S after the rotation below S before it in 18 of 18, above the mean of its null in 18 of 18, largest p after the rotation 0.0001 |
| Version 2 holds the statistics and results recomputed from integer counts that were recovered exactly from the atlas matrix and normalized as in the primary analysis of the paper (counts per 10,000, log1p); | yes | README of the archive, paragraph "Version 2.": the integer counts were recovered from the matrix exactly, the forward transform of the recovered counts gives every stored value bit for bit, and the counts were then normalized as in the primary analysis (counts per 10,000, log1p) and the statistics and results recomputed from them |
| its README names the few files that were not recomputed. | yes | README of the archive: the paragraph "Version 2." says that the few files that were not recomputed are named under "Known limits", and that section names them (a file that the recomputation did not touch and that is the file of version 1, unchanged; a file that is kept unchanged) |
| Version 1 holds the results on the matrix as distributed. | yes | README of the archive, paragraph "Version 2.": version 1 computed every statistic on the matrix as distributed, stays available under its own DOI and holds the results on the matrix as distributed |
| The CellWarp method is pinned as a versioned dependency rather than vendored. | yes | requirements.txt of the archive pins the tag; the archive holds no copy of the package |
| The source atlas is not redistributed; see doi:10.64898/2025.12.15.694496. | yes | no .h5ad file in the archive; the README gives the same DOI |
| Licensed CC BY-NC 4.0 as a whole, following the source atlas; the Python sources under analysis/bg/ and recomputation/ are additionally offered under MIT. | yes | LICENSE of the archive gives the additional MIT grant to the Python sources under analysis/bg/ and under recomputation/, its README says the same, and the archive holds 4 Python sources under recomputation/; the statement names both folders |

Every other field is as the forms of 14 December give it. The DOI that each draft must show: 10.5281/zenodo.25196279 for the code record; 10.5281/zenodo.25196340 for the outputs record; 10.5281/zenodo.25124411 for the basal-ganglia record. The forms give no date, and the titles are unchanged. Against the forms file of 14 December, 34 lines stand only in the old file and 35 only in the new: the names, bytes and md5 of the three files, the version strings, the two fields above with their notes, the line on the day of writing, and the lines that say where a text comes from.

**8.4. The note for Part 9**, `analysis/redteam/revision/brief11_note_for_part9.md`, written again by its generator with the values of this step (entry 194): 81 lines, 5,412 bytes, sha256 `33265a4124a18410fd2c97a4a937e4a0417f8ca19f0fb9ee08cb38f65b8b53ee`; against the note of 14 December 24 lines added and 24 removed. The places of `DEPOSIT_MANIFEST.md` that wait for the values were found again by their words at the release commit.

## Step 9: copies of the two Word files for the author

The folder `~/Desktop/word_pdf_closing` was made new; the Desktop could be written. The two Word files of the upload folder were copied into it with `cp -p`, under their own names (entry 203). 10 checks, none not holding (entry 206): the folder holds the two files and nothing else; each copy has the bytes and the md5 that `upload_manifest.csv` gives, the bytes of its source and the time of its source; the two sources have the bytes, the time and the md5 that they had. Word was not started.

| file | bytes | md5 |
|---|---:|---|
| `CellWarp_PLOSONE_manuscript.docx` | 79,570 | `10d0cfda3f1731e52ae368a4f010681a` |
| `CellWarp_PLOSONE_manuscript_tracked_changes.docx` | 96,038 | `e9bca1c80a3dea3db4c17954460db18b` |

## The commits of both repositories

The clone, branch `plosone-revision`, from `52aada0` to the release commit `62ce95f`, which is the tip as this file is written: 7 commits, all of 2026-12-17. The records of this step are committed after it, in one closing commit, which this file cannot name.

| commit | date | what | files |
|---|---|---|---:|
| `2333d17` | 2026-12-17 21:29:00 -0500 | Revision brief 11, closing step, Step 1: the plan block of the step, alone and before any other change | 1 |
| `110db5f` | 2026-12-17 21:50:52 -0500 | Revision brief 11, closing step, Step 2: the texts corrected through their two input files, and what follows them, less the upload set | 25 |
| `42682c2` | 2026-12-17 22:05:39 -0500 | Revision brief 11, closing step, Step 3: the census of the numbers of the texts, made again on the corrected texts | 5 |
| `6abe49f` | 2026-12-17 22:25:42 -0500 | Revision brief 11, closing step, Step 4: the file list of the licence note, and the documents | 7 |
| `1ce0455` | 2026-12-17 23:05:54 -0500 | Revision brief 11, closing step, amendment of 2026-12-17 to the plan block: the rule on the document part of the clean Word file, alone and before the change that it allows | 1 |
| `df56d03` | 2026-12-17 23:11:23 -0500 | Revision brief 11, closing step, Step 2, the upload set, after ruling 1 of the adviser on the stop before Step 5: the rule on the document part of the clean Word file as the amendment of 2026-12-17 restates it, in the two scripts that carry it, and the manifest as the changed script writes it | 3 |
| `62ce95f` | 2026-12-17 23:12:47 -0500 | Revision brief 11, closing step, Step 5: the release commit of the code record, version 4, and of the outputs record, version 3, made again | 1 |

The state of the work tree as this file is written, the file itself left out: `M analysis/redteam/revision/brief11_note_for_part9.md`; `?? analysis/redteam/revision/deposit_listing_62ce95f.csv`; `?? analysis/redteam/revision/deposit_statements_at_release_62ce95f.csv`. The remote-tracking branches, as the clone holds them without a fetch: `origin/main` at `adc9e09`, `origin/plosone` at `adc9e09`; the tip is 189 commits ahead of `origin/main`. The tags of the clone are the 3 that it held: `pcompbiol-submission-2026-06`, `zenodo-v2-2026-08`, `zenodo-v3-2026-08`. Nothing is pushed, and no tag is made.

The basal-ganglia repository, branch `main`, which has no remote: one commit after `1dc8263`, `30fca3c` (2026-12-17 23:27:53 -0500), "Version 2: the release commit of the code repository named by its tag"; `README.md` alone; the tree is clean; no tag.

## The three archives

| | code record, version 4 | outputs record, version 3 | basal-ganglia record, version 2 |
|---|---|---|---|
| file in `~/Downloads` | `cellwarp-code-62ce95f.zip` | `cellwarp-data-62ce95f.zip` | `cellwarp-basal-ganglia-30fca3c.zip` |
| built from | `62ce95f` | `62ce95f` | `30fca3c` of its own repository |
| entries | 1,916 (1,742 files, 174 folders) | 850 (729 files, 121 folders) | 123 (113 files, 10 folders) |
| bytes | 188,378,470 | 137,806,064 | 104,348,656 |
| md5 | `a09d4d4d40ba21620cee42ca07846b48` | `8335733a59e91dfdab46089d0ff6c8b7` | `d614123474899f53d48e1c1fe00b0fce` |
| sha256 | `88e242a7f26bd5a286945a297d42151d220e10df6ccba530dc725a267c967653` | `89ce29a14b42522c4cd3b44eef4e32b490be2c9855275762a52223a23c36edad` | `e29a5c0ed3ee5561527e4c60497fbfb920d39a9f1420c3fe58b743c6df5e9d04` |
| against 14 December | new 13, gone 0, changed 34 files | the same 729 files; wrapper, comment and time of the entries differ | `README.md` alone differs |

The archives of 14 December lie in `~/Downloads/superseded_2026-12-14/` and were never uploaded. The listing `deposit_listing_62ce95f.csv` lies beside the new archives and, with the same bytes, at `analysis/redteam/revision/deposit_listing_62ce95f.csv`.

## The gates

`sh scripts/run-gates.sh all`, each run read from its kept output; rule 5 expects 232 of 232 checks, 506 tests passed, 30 of 30 pairs and 3 of 3 pins.

| run | checks, tests, pairs, pins | entry |
|---|---|---|
| before the first change | 232 of 232, 506, 30 of 30, 3 of 3 | 3 |
| with the plan block in place, before the commit of Step 1 | 232 of 232, 506, 30 of 30, 3 of 3 | 18 |
| with the changes of Step 2 in place, before its commit | 232 of 232, 506, 30 of 30, 3 of 3 | 61 |
| with the changes of Step 3 in place, before its commit | 232 of 232, 506, 30 of 30, 3 of 3 | 76 |
| with the changes of Step 4 in place, before its commit | 232 of 232, 506, 30 of 30, 3 of 3 | 104 |
| with the amendment of the plan in place, before its commit | 232 of 232, 506, 30 of 30, 3 of 3 | 147 |
| with the two scripts and the manifest changed, before the commit of ruling 1 | 232 of 232, 506, 30 of 30, 3 of 3 | 158 |
| with the day of the release set, before the release commit | 232 of 232, 506, 30 of 30, 3 of 3 | 162 |
| on the release commit | 232 of 232, 506, 30 of 30, 3 of 3 | 163 |
| in the clean environment, in the build of the image | 232 of 232, 506, 30 of 30, 3 of 3 | 172 |
| in the clean environment, in the run of the image | 232 of 232, 506, 30 of 30, 3 of 3 | 173 |

Every run gave the counts of rule 5. The gates run once more with the records of this step in place, before the closing commit, and once on the closing commit; this file is one of those records, so it does not report these two runs. The closing block of the command log reports the first of them, and the message of the send-back reports both.

## Steps that did not go as written, and what followed

Before this file was written, the kept outputs of all entries were searched for the marks of a failed step (entry 210). A step that failed by a fault of a command or of a scratch script, with the entry that followed it up:

| entry | status that the helper kept for the entry | what did not go as written | followed up in entry | what was done |
|---:|---:|---|---:|---|
| 10 | 2 | the last step, a look at the manifest of the upload set at a path typed from memory, failed, and the entry ended with status 2: the manifest stands beside the upload folder, not in it. The copies and their md5 were made before that step | 11 | the manifest was found and its two rows read |
| 120 | 0 | the new comparison script ended with status 1 on a fault of its own: its pattern for the commits of brief 12 did not name two of them | 121 | the pattern was corrected by exact replacement and the script ran: status 0 |
| 124 | 1 | an inline check of the rehearsal stopped on an assumption of its own (a row of the table can name two texts), and the entry ended with status 1 | 125 | the check was made again and stopped once more (the next row) |
| 125 | 0 | the same check stopped on the form of an id: not every id of the table has the form text:line.sentence | 126 | the ids were read first, and the check ran: status 0 |
| 127 | 0 | `cat -A` is not an option of the `cat` of this machine, so the lines were not shown | 128 | the lines were printed another way |
| 155 | 0 | the first run of the script ended with status 1: checks of the script did not hold, each by a fault of the check and not of the files (the rows of the table of the brief are indented; the changed words stand more than once in their paragraph; one paragraph is not a whole line of the manuscript) | 156 | three rules were corrected by exact replacement; the second run ended with status 0 |
| 171 | 0 | the last comparison, of the Dockerfile with that of the unpacked archive of 14 December, ended with status 2: the path was guessed, and that folder is not kept | 172 | the Dockerfile of the release commit was held against that of `0ed4547` by git, and that of the unpacked archive against the clone, both with status 0 |
| 179 | 0 | the status printed after the search was that of the last command of a pipe, not of the search | 180 | the search was made again without a pipe: no other file of that repository names the release commit of 14 December |
| 180 | 0 | the composer of the message of the commit stopped on its own check of the length of a line, so no message file was written and `git commit` ended with status 128; `README.md` stayed staged, and nothing else happened | 181 | the composer wraps each paragraph itself; the commit was made, status 0 |
| 195 | 1 | the entry ended with status 1: its last search found no path with S1_Table in its name at `4b2d14b`, which is a finding and not a fault | 196 | the spreadsheet files tracked at that commit were listed |
| 200 | 0 | one check of the script did not hold: it expected the canonical path of the table to hold the workbook as submitted, and since the promotion of brief 10B that path holds the revised table | 202 | the check was replaced by the statement that holds; second run status 0 |
| 204 | 0 | one check did not hold: the script took a widget extension of the Word bundle for the application | 206 | the check was made exact (the program of the application, the extensions listed apart) and the script ran again: status 0 |
| 208 | 0 | a list of a folder that was guessed found no such folder: the kept outputs stand in `out/` of the scratch folder, as the text of the helper shows, which the same entry printed | 209 | the scan read the kept outputs and the statuses where the helper puts them |
| 224 | 0 | the first trial of the generator of this file ended with status 1 and wrote nothing: two of its own checks did not hold, each by a fault of the check (one row of the table of statements names two texts; lines of the quoted diff end with a blank) | 227 | the checks were made exact by exact replacement; the second trial ended with status 0 |
| 225 | 0 | a copy of the generator, made to print the lines that end with a blank, stopped at once: it stood in another folder and took that folder for the folder of the facts | 226 | the copy was put beside the generator and printed the lines |

The status that the helper keeps is that of the last command of an entry; an entry that printed the status of a step and went on ends with the status of what came after.

Sentences and counts that were put right before they were used: three wordings of the record of the comparison script of Step 2.3 (entry 35); one count of the message of the commit of Step 4, which had been formed with a typed number and was counted again (entry 108); one sentence of the message of the commit of ruling 1 (entry 159); and one sentence of the forms file, which was therefore written a second time, the first version kept in the scratch folder (entry 193). Where an echo of this last step said more or less than its entry did, the echo of a later entry says so (entries 222, 223 and 228).

A status other than 0 that was the outcome asked for, or the finding of a check:

- entry 37: planted runs of the comparison script, each of which had to end with status 1
- entry 39: more planted runs, as above
- entry 46: the check of the readings of gate 1 before the one reading followed the corrected sentence
- entry 53: the entry point of the clean Word file on rule 5 of the block of brief 10B: the stop
- entry 58: `build_upload_set.py` on the same rule, in both modes: the stop
- entry 99: the check of the lists of `SCOPE.md` before its edits
- entry 112: the trial before the question: the check before the copies follow, and the file of 14 December refused
- entry 151: the trial after the rulings: the same two refusals
- entry 152: the entry point refusing a build from the texts before the corrections
- entry 157: the script of the clone refusing the file of 14 December on a copy of the upload folder
- entry 192: a `diff` that shows the differences which the step makes (status 1)
- entry 194: the same, for the note for Part 9

The scan marked 67 entries. In those that this file does not name no step failed: they print lines that hold a marked word, either lines of files, of this log or of earlier outputs (the name of an error class in a script, the word FAIL in a reference text of a check) or lines that the entry made itself (a count, a status of 0, the list of the words that a search looked for, and in one entry the message of ls for a folder that did not exist yet, a look before the folder was made). The closing block of the command log says so entry by entry, and covers the entries made after the scan.

## Where the files are

- The records, committed after the release commit: this file; `COMMANDS_brief11_close.log`; `deposit_listing_62ce95f.csv`; `deposit_statements_at_release_62ce95f.csv`; `brief11_note_for_part9.md`. All under `analysis/redteam/revision/`.
- For upload, in `~/Downloads`: the three archives of the table above, and `zenodo_forms_december_2026.md` with the forms.
- For the author, in `~/Desktop/word_pdf_closing`: the two Word files.
- The send-back: `~/Downloads/revision_brief11_close_for_adviser.zip` and, as text, `~/Downloads/revision_brief11_close_for_adviser.txt`. The zip holds `revision_brief11_close_question_for_adviser.txt` as the rulings ask.
- Superseded, kept: `~/Downloads/superseded_2026-12-14/`.

After the go: Part 8 (the fetch, the three tags, the push of the release commit and of the two tags) and Part 9, as the brief restates them, with the values of this file and of the note for Part 9.

## Addendum: Parts 8 and 9

Added on 19 December 2026 by a script of the scratch folder (`close/p9_addendum.py`; its text is in the command log), by ruling 2 of the adviser on the report of Part 8, and committed with the commit of Part 9, "Record the deposits of December 2026". Nothing above this heading is changed: the 822 lines above it are those of the closing commit `75e96f0` of 2026-12-18 01:36:18 -0500. They describe the step as it stood then, before the go, and the sentence at their head, that nothing is pushed, tagged, uploaded or published, was true then. This addendum reports what was done after the go.

The values and the counts below are read by the script: from the kept outputs of the entries of the command log, from the answers of the hosts as they are kept in the scratch folder, from the two repositories, from the forms file, from the note for Part 9 and from the copy of the rulings. An entry named here is an entry of `COMMANDS_brief11_close.log` and was found by the words that it printed, exactly once. The addendum cannot hold the commit that carries it, the push of that commit or the workflow runs of the new head: these are in the send-back of Part 9, `~/Downloads/revision_brief11_close_part9_for_adviser.txt` and `.zip`.

### At the head of the addendum

No stop point of the rulings was reached: the reading rule of ruling 1 gave a pass, no record as published differs from the forms file or from the note for Part 9 in a DOI, a file or an md5, and no step needed a forced action, a change to a tag or a request beyond rule 2 as the rulings widen it. For the adviser to read, each reported again in its section:

1. **The word of the author and the first reading did not agree.** When the author wrote that the three records were published, version 2 of the basal-ganglia record was not public yet; it was published 14 minutes later. Nothing was changed or committed on the first two readings, and the third reading, of all three records, is the one of the record.
2. **DataCite now has the DOI of all versions of the basal-ganglia record.** It registered `10.5281/zenodo.22073207` when version 2 was published. So the manifest changes in 3 lines beyond the ten places of the note and the table: lines 13, 93 and 264.
3. **Three values of the note have no row in the table of versions.** The wrapper folder, the bytes and the md5 of the DATA archive stand in the sentence under the table (line 251); no row was added.
4. **Lines 24 and 56 of the manifest still say "built from the release commit named in the archive's file name".** The note does not name them, they remain true, and they are not changed.
5. **The record of the submission at the tag `plosone-submission-2026-08` is an earlier state** than at the release commit (ruling 3, note (a), below). The tag is not touched.

### The go, the rulings and the words of the author

| what | when, local time | line of the transcript | found in entry |
|---|---|---:|---:|
| the go of the author, written in the session | 2026-12-18 10:41:14 -0500 | 5,500 | 356 |
| the rulings of the adviser on the report of Part 8, pasted into the session and cut into the scratch folder as `close/b11c_ruling2.md` (55 lines, sha256 `28b42f6510f7acc9cd966cd32778ac3203dee9f3beead16cb11cdaf081e91c96`) | 2026-12-18 12:47:04 -0500 | 5,750 | 372 |
| the word of the author that the three records are published | 2026-12-19 11:24:48 -0500 | 6,288 | 404 |
| the word of the author that the basal-ganglia record is published now | 2026-12-19 11:39:09 -0500 | 6,513 | 425 |

The rulings accept Part 8. Ruling 1 had the workflow runs of the release commit read with the tool `gh` before the records were published, and widened rule 2 of brief 11 by that one item. Ruling 2 says what the commit of Part 9 holds: `DEPOSIT_MANIFEST.md`, the command log and this file with this addendum, and no other file. Ruling 3 leaves the three tags as they are and asks for two notes, which stand below.

### Part 8: the fetch and the three tags

The fetch of Part 8.1 ended with status 0 and brought nothing new (entry 360). By the listing of the remote (entry 361) `main` and `plosone` stood at `adc9e09`, and the remote had 3 tags.

The three tags were made in entry 365, at 2026-12-18 10:49:34 -0500, annotated, after the go. A script composed their messages from the records (entry 363), and each message is stored byte for byte as composed.

| tag | repository | tag object | commit that it names | on the remote |
|---|---|---|---|---|
| `plosone-submission-2026-08` | the clone | `216da1a5e4d3eb0458b23e990d6b4f1691611285` | `4b2d14be3d2e2d2e442852270664bb3dce1580ac` | pushed in Part 8 |
| `zenodo-v4-2026-12` | the clone | `27ce8c53ac1efb81b2682adba7e254cdcab25bff` | `62ce95f8fd8833be7b8cda702c81495221ea1464` | pushed in Part 8 |
| `zenodo-v2-2026-12` | the basal-ganglia repository | `45cfd01b129d24b37cd7ee9cd45bbbb2bba86720` | `30fca3c92afa34712fe64597e99c0783c2db5345` | that repository has no remote |

The 3 tags that the clone had before are unchanged, in the clone and on the remote: `pcompbiol-submission-2026-06` (`4db20be` on `4fca942`); `zenodo-v2-2026-08` (`b0e1b9e` on `5e77414`); `zenodo-v3-2026-08` (`f9fa721` on `98e67a7`).

The messages as stored. The header of a tag object also names the tagger with an address; that line is not quoted here.

`plosone-submission-2026-08`, on `4b2d14b`:

```text
The text of the paper as submitted to PLOS ONE: PONE-D-26-42571

The three text files of the paper at this commit are the texts as submitted.
reproduce/MANUSCRIPT_MD5 at this commit pins them (md5):

  a225aff3ac1a40fc5a0898da9bf11c25  docs/submission/plosone/manuscript_combined.txt
  412e83edd33b623dceb284802bdc68ef  docs/submission/plosone/S1_Text.txt
  ad93400db8743c0d2b2214af7dd9f135  docs/submission/plosone/S2_Text.txt

docs/submission/plosone/SUBMISSION_RECORD.md is the record of the submission.
This ref marks a text and not a deposit.
```

`zenodo-v4-2026-12`, on `62ce95f`:

```text
The commit the version-4 CODE and version-3 DATA Zenodo archives were built from.

git ls-files at this commit is 1742 files, which is exactly what the CODE
archive contains:

  CODE v4  10.5281/zenodo.25196279   1742 files, git ls-files verbatim
  DATA v3  10.5281/zenodo.25196340   729 files, the outputs selection of
                                     DEPOSIT_MANIFEST.md at this commit

Each archive unpacks into a single directory, cellwarp-code-62ce95f/ and
cellwarp-data-62ce95f/:

  cellwarp-code-62ce95f.zip   188,378,470 bytes   md5 a09d4d4d40ba21620cee42ca07846b48
  cellwarp-data-62ce95f.zip   137,806,064 bytes   md5 8335733a59e91dfdab46089d0ff6c8b7

The two DOIs are the version DOIs reserved for this release. What this tag
asserts is narrow and checkable from the ref alone: the two archives above were
built here, and their file counts can be verified against it
(scripts/build_deposit_archives.py lists both selections from a commit).
```

`zenodo-v2-2026-12`, on `30fca3c` of the basal-ganglia repository:

```text
The commit the version-2 Zenodo archive of the basal-ganglia record was built from.

git ls-files at this commit is 113 files, which is exactly what the archive
contains:

  v2  10.5281/zenodo.25124411   113 files, git ls-files verbatim

The archive unpacks into a single directory, cellwarp-basal-ganglia-30fca3c/:

  cellwarp-basal-ganglia-30fca3c.zip   104,348,656 bytes   md5 d614123474899f53d48e1c1fe00b0fce

The DOI is the version DOI reserved for this release. What this tag asserts is
narrow and checkable from the ref alone: the archive above was built here, and
its 113 files can be verified against git ls-files at this commit.
```

### Part 8: the push

A dry run with the same refs ended with status 0 (entry 366). The push ran on 2026-12-18 from 10:50:26 to 10:50:42 and ended with status 0 (entry 367): `git push --atomic --porcelain origin`, with the full id of the release commit for `refs/heads/main` and `refs/heads/plosone` and with the two tags of the clone, all or nothing and with no option that forces. Its output:

```text
To https://github.com/sriramdevadas/cellwarp.git
     62ce95f8fd8833be7b8cda702c81495221ea1464:refs/heads/main    adc9e09..62ce95f
     62ce95f8fd8833be7b8cda702c81495221ea1464:refs/heads/plosone    adc9e09..62ce95f
*    refs/tags/plosone-submission-2026-08:refs/tags/plosone-submission-2026-08    [new tag]
*    refs/tags/zenodo-v4-2026-12:refs/tags/zenodo-v4-2026-12    [new tag]
Done
```

Both branches went from `adc9e09` to `62ce95f`, each as a fast-forward, and the two tags were new refs. The push carried 189 commits, 914 trees, 964 files (162,592,607 bytes before compression, the largest 32,043,249 bytes) and 2 tag objects. The remote by its own listing after the push: `HEAD`, `main` and `plosone` at `62ce95f`, and 5 tags, the 3 as before, `plosone-submission-2026-08` on `4b2d14b` and `zenodo-v4-2026-12` on `62ce95f`. The tip of the clone, `75e96f0`, was not pushed in Part 8; it goes out with the commit of Part 9, which stands on it.

### The workflow runs of the release commit, as read under ruling 1

Read on 2026-12-18 from 12:51:25 -0500 with the tool `gh` under the sign-in of the author on this machine, reading only (entries 378 to 381): 20 calls (`gh run list` once, `gh api` with the method GET 9 times, `gh run view` once for the fields and once for the log of each run), none with an error. The answers are kept in `close/runs` of the scratch folder; of the answers of the API only the fields named in the filter were kept.

Found by time (created from 2026-12-18T15:50:00Z on) and by commit (head commit `62ce95f`): the same 5 runs, of 34 that the repository had in all; none had the head commit `4b2d14b`. Each: event `push`, attempt 1, status `completed`, conclusion `success`.

| workflow | ref | run | number | created, UTC | last update, UTC |
|---|---|---:|---:|---|---|
| gates | `main` | 50331107531 | 22 | 2026-12-18 15:50:44 | 2026-12-18 15:51:45 |
| gates | `plosone` | 50331107735 | 23 | 2026-12-18 15:50:44 | 2026-12-18 15:51:54 |
| readme install | `main` | 50331107639 | 10 | 2026-12-18 15:50:44 | 2026-12-18 15:52:24 |
| readme install | `plosone` | 50331107759 | 11 | 2026-12-18 15:50:44 | 2026-12-18 15:52:30 |
| readme install | tag `zenodo-v4-2026-12` | 50331107484 | 9 | 2026-12-18 15:50:44 | 2026-12-18 15:52:22 |

The address of a run is `https://github.com/sriramdevadas/cellwarp/actions/runs/<run>`. Against what the ruling expected: "gates" for `main` and for `plosone` and "readme install" for `main` and for `plosone` are there; the third run of "readme install", for the tag `zenodo-v4-2026-12`, is there as well; there is no run on `4b2d14b` and no other run.

Each run has one job, in one attempt, completed with success, on `ubuntu-latest`. "gates", job "four gates on a clean install of .[dev]": 11 steps, each completed with success (Set up job; Run actions/checkout@v4; Run actions/setup-python@v5; Install the documented way -- .[dev] and nothing else; Gate 1 -- reproduce/validate.py; Gate 2 -- pytest; Gate 3 -- submission packet --verify; Gate 4 -- manuscript md5 pin; Post Run actions/setup-python@v5; Post Run actions/checkout@v4; Complete job). "readme install", job "the README's own blocks, on a bare ubuntu:24.04": 6 steps, each completed with success (Set up job; Run actions/checkout@v4; Execute README.md's prerequisite, verification and install blocks; Internal markdown links resolve; Post Run actions/checkout@v4; Complete job).

The count lines of the four gates, from the logs (entries 382 and 383), the same in all 5 runs: `232/232 passed | 0 failed | 0 errors`; `506 passed`; `VERIFY OK: 30 / 30 pairs match`; and `OK` for each of the 3 texts. No log line is marked as an error. Each run carries one warning of the host, on the version of Node.js that its actions target, which is no failure; nothing was done about it.

The reading rule of ruling 1 gave a pass: each of the 4 expected runs exists, and every run found, 5 in all, is completed with the conclusion success. The reading went to the adviser as `~/Downloads/revision_brief11_close_part8_runs_for_adviser.txt` (entry 396; 24 lines, sha256 `803e7ed70d7794f7e2f330a33bf9d49dfc770783294cc8c71ff91f68dce85345`); its first line is the sentence that the ruling gives for a pass, "All workflow runs passed. You can publish the three records."

What the tool does on its own account: by its own help text `gh` 2.92.0 sends usage reports, and checks for a new release once in 24 hours, unless it is told not to (entries 373 and 374 read its program file before the first call). Both were off for every call, by environment variables; no setting of the tool was changed, no token was printed or stored, nothing was asked about another repository, and `gh auth` was not run. The tool wrote 5 files of its own on this machine, the log archives of the runs, into `~/.cache/gh` (entry 387); they stay.

### Part 9.1: the three records as published

The records were read at zenodo.org (each record and its list of versions by the API, and the status of its public page) and at api.datacite.org (the version DOI and the DOI of all versions), with GET requests and with no redirect followed; doi.org was not asked.

| reading | begun | ended | requests | answered 200 | answered 404 | entry | what it found |
|---|---|---|---:|---:|---:|---:|---|
| first, all three records | 2026-12-19 11:29:20 -0500 | 2026-12-19 11:29:28 -0500 | 15 | 11 | 4 | 407 | the code record and the outputs record public; version 2 of the basal-ganglia record not public |
| second, the basal-ganglia record alone | 2026-12-19 11:34:53 -0500 | 2026-12-19 11:34:56 -0500 | 5 | 1 | 4 | 411 | as the first |
| third, all three records | 2026-12-19 11:41:01 -0500 | 2026-12-19 11:41:11 -0500 | 15 | 15 | 0 | 414 | all three public |

The word of the author came at 2026-12-19 11:24:48 -0500. In the first reading the code record and the outputs record were public, and every check on them held (47 and 47 checks, entry 410). For version 2 of the basal-ganglia record zenodo.org answered 404 for the record ("The persistent identifier is not registered.") and for its page, its list of versions held version 1 alone, and DataCite answered 404 for the version DOI and for the DOI of all versions; the second reading found the same. The session said so in the chat, changed nothing in the clone and committed nothing; it went on with what did not depend on that record (entries 408 to 413). At 2026-12-19 11:39:09 -0500 the author wrote that the basal-ganglia record was published now; zenodo.org made that version at 2026-12-19 11:38:58 -0500. The third reading is the one of the record, and everything below is from it (entries 414 and 415).

| | the code record, version 4 | the outputs record, version 3 | the basal-ganglia record, version 2 |
|---|---|---|---|
| version DOI | 10.5281/zenodo.25196279 | 10.5281/zenodo.25196340 | 10.5281/zenodo.25124411 |
| DOI of all versions | 10.5281/zenodo.20735611 | 10.5281/zenodo.20735639 | 10.5281/zenodo.22073207 |
| publication date of the record | 2026-12-19 | 2026-12-19 | 2026-12-19 |
| made at zenodo.org | 2026-12-19 10:34:21 -0500 (2026-12-19 15:34:21 UTC) | 2026-12-19 11:04:00 -0500 (2026-12-19 16:04:00 UTC) | 2026-12-19 11:38:58 -0500 (2026-12-19 16:38:58 UTC) |
| title | CellWarp: analysis code for the cross-species transcriptomic-geometry study | CellWarp: original analysis outputs (Class-O) | CellWarp: basal-ganglia primate replication of the two-layer decomposition |
| version | `62ce95f` | `62ce95f` | `30fca3c` |
| resource type | Software | Dataset | Dataset |
| licence | MIT License (`mit-license`) | Creative Commons Zero v1.0 Universal (`cc-zero`) | Creative Commons Attribution Non Commercial 4.0 International (`cc-by-nc-4.0`) |
| related identifiers | isSupplementTo https://github.com/sriramdevadas/cellwarp (url, software); references 10.5281/zenodo.20735639 (doi, dataset) | references 10.5281/zenodo.20735611 (doi, software); isSupplementTo https://github.com/sriramdevadas/cellwarp (url, software) | isDerivedFrom 10.64898/2025.12.15.694496 (doi, dataset); references 10.5281/zenodo.20735612 (doi, software); isSupplementedBy https://github.com/sriramdevadas/cellwarp (url, software) |
| file | `cellwarp-code-62ce95f.zip` | `cellwarp-data-62ce95f.zip` | `cellwarp-basal-ganglia-30fca3c.zip` |
| bytes of the file | 188,378,470 | 137,806,064 | 104,348,656 |
| md5 of the file at zenodo.org | `a09d4d4d40ba21620cee42ca07846b48` | `8335733a59e91dfdab46089d0ff6c8b7` | `d614123474899f53d48e1c1fe00b0fce` |
| versions that zenodo.org lists | 4 | 3 | 2 |
| DataCite, the version DOI | findable, registered 2026-12-19 10:34:24 -0500 | findable, registered 2026-12-19 11:04:03 -0500 | findable, registered 2026-12-19 11:39:00 -0500 |
| DataCite, the DOI of all versions | findable, names 4 versions | findable, names 3 versions | findable, names 2 versions |
| checks, and how many hold | 47 of 47 | 47 of 47 | 48 of 48 |

Each record was held against the forms file (`~/Downloads/zenodo_forms_december_2026.md`, sha256 `465050e0e32049389004315a7e5f3f0b8f04247ecc031c448b653e3383c95b53`), against the note for Part 9, against its archive as it lies in `~/Downloads` (bytes, and md5 and sha256 computed again), against the version before it as zenodo.org listed it on 14 December, and against DataCite, by `close/p9_records.py`: 142 checks, and all hold (12 on a DOI, 15 on a file, 12 on an md5, 72 on a field of the forms, 31 at DataCite). No record differs from the forms file or from the note in a DOI, a file or an md5. Every field that the forms file marks as the same as in the version before is the same, and every field that it marks as differing differs; title, version, resource type, creator, description, licence, related identifiers and visibility are as the forms give them. The forms file gives no publication date (it says "the day on which you publish"): the date of each record is the day on which zenodo.org made it, 2026-12-19, in local time and in UTC. The earlier versions of the three records stand as they were listed on 14 December.

The DOI of all versions of the basal-ganglia record (ruling F of the closing brief). With one version published DataCite did not resolve `10.5281/zenodo.22073207`: not on 14 December 2026, and not in the first two readings of 19 December 2026, which were made before version 2 was published. In the third reading it answers with 200: state `findable`, registered 2026-12-19 16:39:01 UTC, within 3 seconds after zenodo.org made version 2, with the address `https://zenodo.org/doi/10.5281/zenodo.22073207`, and it names both versions (`HasVersion` 10.5281/zenodo.22073208 and 10.5281/zenodo.25124411). The manifest says so now.

### Part 9.2: the manifest

`close/p9_manifest.py` entered the values in `DEPOSIT_MANIFEST.md` (entry 433): 26 replacements, each old text found exactly once. The file has 287 lines before and after, and 26 of them change: the 10 that the note for Part 9 names (7, 8, 9, 11, 32, 80, 91, 233, 251 and 287), the 13 rows of the table of versions (lines 236 to 248), which gain a column for this release, and lines 13, 93 and 264. While the basal-ganglia record was not public the real run of the script was refused, as it must be (entry 413).

The column of the note for Part 9, and where each of its values stands now:

| row of the note | value | in the manifest |
|---|---|---|
| commit | 62ce95f | the table of versions, line 237 |
| published | 2026-12-19 | the table of versions, line 238 |
| CODE entries | 1,742 (git ls-files) | the table of versions, line 239 |
| CODE version DOI | 10.5281/zenodo.25196279 | the table of versions, line 240 |
| CODE wrapper dir | cellwarp-code-62ce95f/ | the table of versions, line 241 |
| CODE zip bytes | 188,378,470 | the table of versions, line 242 |
| CODE zip md5 | a09d4d4d40ba21620cee42ca07846b48 | the table of versions, line 243 |
| DATA entries | 729 | the table of versions, line 244 |
| output/ | 435 (440 tracked - 5) | the table of versions, line 245 |
| figures/ | 166 | the table of versions, line 246 |
| analysis/ | 128 | the table of versions, line 247 |
| DATA version DOI | 10.5281/zenodo.25196340 | the table of versions, line 248 |
| DATA wrapper dir | cellwarp-data-62ce95f/ | line 251 |
| DATA zip bytes | 137,806,064 | line 251 |
| DATA zip md5 | 8335733a59e91dfdab46089d0ff6c8b7 | line 251 |

The day of publication, 2026-12-19, stands in lines 7, 8, 9, 11 and 91. Every value of the table of the three archives in the note (file, wrapper folder, bytes, md5, sha256, count of files, entries of the zip) stands in line 251.

Read against the letter of the note:

1. The three values that the table of versions has no row for (the wrapper folder, the bytes and the md5 of the DATA archive) stand in the sentence under the table, line 251, which names the three archives of this release, each with its wrapper folder, bytes, md5, sha256 and count of files. No row was added to the table.
2. Lines 13, 93 and 264 are not among the ten places of the note. They say what DataCite gives for the DOI of all versions of the basal-ganglia record, and after the publication of version 2 their old words would have been out of date. Old and new:
   - line 13: "but on 14 December 2026, with one version published, DataCite did not resolve it (`analysis/redteam/revision/brief11_part0_as_found.json`)." became "but on 14 December 2026, with one version published, DataCite did not resolve it (`analysis/redteam/revision/brief11_part0_as_found.json`); DataCite registered it on 2026-12-19, when version 2 was published."
   - line 93: "DataCite did not resolve it on 14 December 2026, when one version was published, so it is not given here as a DOI to cite." became "DataCite did not resolve it on 14 December 2026, when one version was published. It registered the DOI on 2026-12-19, when version 2 was published, and holds it as findable (read on 2026-12-19; `analysis/redteam/revision/RESULTS_brief11_close.md`, addendum "Parts 8 and 9"). The paper cites the DOI of version 2."
   - line 264: "The basal-ganglia record has no all-versions DOI that resolves; its new version is made on the record of version 1, 10.5281/zenodo.22073208." became "The basal-ganglia record had no all-versions DOI that resolved until its version 2 was published (DataCite registered 10.5281/zenodo.22073207 on 2026-12-19); its new version was made on the record of version 1, 10.5281/zenodo.22073208."
3. Lines 24 and 56 still say that an archive was "built from the release commit named in the archive's file name". The note does not name them, they remain true, and they are not changed.
4. No name of a tag was added to the manifest: it names `pcompbiol-submission-2026-06` as before, and the tags of Part 8 are not named in it. Nothing else of the manifest was changed.

The difference against `62ce95f` is in the zip of the send-back.

### The two notes of ruling 3

(a) The file `docs/submission/plosone/SUBMISSION_RECORD.md` at the tag `plosone-submission-2026-08` (`4b2d14b`) is an earlier state than the file at the release commit, and `4aa97ec` holds its last state. The tag is not touched.

At `4b2d14b` the file has 150 lines and 8,510 bytes; it names the submission id PONE-S-26-56365 and not yet PONE-D-26-42571. 2 commits changed it after `4b2d14b`: `532393c` (2026-08-25 13:03:08 -0400; 153 lines added, 21 removed: the record of the resubmission, with the manuscript number), which the ruling has as its last change, and after it `4aa97ec` (2026-12-14 17:35:33 -0500, brief 11, Part 3.8; 2 lines added, 0 removed: a paragraph of 14 December 2026). At the release commit the file has 284 lines and 17,203 bytes.

(b) `git rev-list --count 62ce95f` gives 388. The adviser read 388 commits on `main` on the front page of the repository on 18 December 2026. The two numbers agree (199 commits up to `adc9e09`, 189 after it).

### The gates

`sh scripts/run-gates.sh all`, each run read from its kept output; rule 5 expects 232 of 232, 506, 30 of 30, 3 of 3.

| run | checks, tests, pairs, pins | entry |
|---|---|---:|
| before the first change of Part 9 | 232 of 232, 506, 30 of 30, 3 of 3 | 422 |
| with the manifest changed | 232 of 232, 506, 30 of 30, 3 of 3 | 433 |

The gates run again with this addendum in place, before the commit, and once on the commit. This addendum is written before those two runs and does not report them: the note of Part 9 in the command log reports the first, and the send-back both. `scripts/check_doc_links.py` with the manifest changed: 17 anchors checked in 2 files, 0 dead (entry 433).

### Steps that did not go as written, after the closing commit

Every entry after the closing commit, from entry 356 on, ended with status 0 as a whole. The kept outputs of these entries were searched for the marks of a failed step (entry 426, `close/p9_scan.py`). A step that failed by a fault of a command or of a scratch script:

| entry | what did not go as written | followed up in entry | what was done |
|---:|---|---:|---|
| 389 | the script that composed the text of the reading of the runs ended with status 1 on a check of its own that was wrong: it took the words that the entry printed, which name the calls, for the first call of the tool | 390 | the check was put right and the script ran |
| 392 | a patch of that script stopped at its last place, where its own search text was wrong, before it wrote anything | 393 | the patch was made again with a shorter search text |
| 393 | the script stopped once more on a check of its own: it looked for the date of the state file of the tool in a kept output that does not name that file | 394 | the check was taken out, since the check before it holds the same, and the script ran |
| 398 | the script of the note of that part stopped, before it wrote anything, on its own search for an entry: two entries share the first words that it looked for | 399 | the search words were made exact |
| 399 | the script of the note stopped a second time on its own search for an entry: a form of command that the search did not allow for | 400 | the search was put right and the note was tried without the append; entry 401 appended it |
| 419 | a search of the log for the heads of four entries found nothing: its pattern did not fit the heads | 420 | the entries were found by the lines that hold their words, and printed |
| 423 | the search for the line of the transcript with the second word of the author found two lines and kept neither: the line at which the message was queued and the line at which the session took it | 425 | the line was found as the one at which the message was queued |
| 427 | the status printed after the comparison of two trial copies of the manifest was that of the last command of a pipe and not that of the comparison; the lines that differ are printed above it and are the one line that was to differ |  |  |
| 429 | the first trial of the script of this addendum ended with status 1 and wrote nothing: two of its own checks did not hold, each by a fault of the check (the count of output/ is the same for version 2 and for this release, so the old row of the table holds that value already; and the manifest of the tip names one tag already) | 430 | the two checks were made exact by exact replacement, and the second trial ended with status 0 |
| 434 | a trial of the script of this addendum after the values were entered in the manifest was refused by a check of its own: its trial mode takes the manifest of the tip | 435 | the script gained a third mode, which takes the manifest as entered and writes its text to the scratch folder |

One command was run outside the helper of the log: a count of the lines of the log, after the note of entry 401. Entry 402 records it and repeats it through the helper; it read one number and changed nothing.

Findings, not faults: the 404 answers of the first two readings on the basal-ganglia record (entries 407 and 411). An outcome that was asked for: the refusal of the real run of `close/p9_manifest.py` while that record was not public (entry 413).

### What was changed after the go, and what was not

- On the remote: `main` and `plosone` from `adc9e09` to `62ce95f`, and the two new tags (Part 8). The push of the commit of Part 9 follows this addendum.
- In the basal-ganglia repository: the tag `zenodo-v2-2026-12` and nothing else. It stands at `30fca3c`, clean, with no remote.
- In the clone: the two tags; the command log, entries 356 on with their notes; and in Part 9 `DEPOSIT_MANIFEST.md` and this file. No text of the paper, no script, no result, no figure, no table and no archive was changed, and no analysis was run.
- At zenodo.org nothing was done from this session: the author published the three records.
- In `~/Downloads`: the texts for the adviser on Part 8 and on the runs, and the send-back of Part 9 to come. The three archives and the forms file are as they were.
- In the folder of cache of the tool `gh`: the 5 log archives.
- No tag was moved, deleted or made again. No history was rewritten and no push was forced. No window application was started. Nothing under `data/revision/rv26/` was touched.

The network after the go: `git fetch`, `git ls-remote` and the one push to the remote (Part 8); 20 calls of `gh`, reading only, on the workflow runs of the repository (ruling 1); and 35 GET requests to zenodo.org and api.datacite.org (Part 9.1). The fetch, the push and the reading of the runs that belong to the commit of Part 9 follow this addendum.

### How this addendum was checked

A second script of the scratch folder, `close/p9_addendum_review.py`, reads the text of this addendum and takes its values again by other routes: the objects of the push are counted again from the history, the tags are read from their objects, the runs from the other kept answer of each run and the count lines from the logs themselves, the records from the answers of the two hosts and not from the facts file, the md5 of the three archives is computed once more, the four lines of the transcript are read again, and the lines of the manifest are compared again. Run on a trial of this text it made 188 checks and had no finding (entry 431). It was then tried on 8 copies of the trial with one value altered in each, and it found every one (entry 432). It is run once more on this file after the append; the note of Part 9 in the command log reports that run.
