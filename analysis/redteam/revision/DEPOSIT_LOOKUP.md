# Deposit lookup for brief 11: what the deposits and the public step will need

PONE-D-26-42571. Lookup of 6 December 2026 in `~/cellwarpnext/cellwarp` on `plosone-revision` at `7f52190`. It is read-only: no tracked file was edited, moved or deleted in this clone or in any other repository; nothing was archived, tagged, pushed, fetched or uploaded; no analysis script was run; no network request was made. The files written are this report, four tables and the command log, all new, in `analysis/redteam/revision/`.

**How to read it.** A sentence of the review copy is cited as `MS:line.k`, `S1:line.k`, `S2:line.k` or `DECL:line.k`: the file (`manuscript_combined.txt`, `S1_Text.txt` and `S2_Text.txt` under `docs/submission/plosone/revision/text/`, `declarations_revised.txt` under `docs/submission/plosone/revision/fields/`), the line, and the number of the sentence in that line. The declarations are hard-wrapped, so there the line is the one on which the sentence starts, and the number counts the sentences that start on that line. "CODE rule" and "DATA rule" are the two selection rules of `DEPOSIT_MANIFEST.md` (its lines 63 to 69 and 175 to 179), applied to the tracked files of the tip as a listing. "The repository" in Part C is `~/cellwarp_plans/cellwarp-basal-ganglia`. "The mirror" is `data/revision/bg_mirror_counts_log1p/` in this clone, which git ignores, where brief 4 recomputed the basal-ganglia results on the recovered counts. "As submitted" means computed on the atlas matrix as distributed; "recomputed" means computed on log1p CP10K of the recovered counts. Sizes are bytes of the files as git holds them at the tip unless a line says otherwise. A quotation is given as `file:line` followed by the text of that line; "bg" before a file name means a file of the repository of Part C.

**Tables beside this report:** `deposit_statements.csv` (74 rows), `deposit_named_files.csv` (109 rows), `deposit_untracked_needed.csv` (63 rows), `deposit_bg_map.csv` (11 rows). Commands: `COMMANDS_brief11_lookup.log`.

## In short

1. The review copy makes 74 statements about deposits: 44 name or mean the code record, 4 the outputs record, 10 the basal-ganglia record, 3 two records at once, and in 13 the record is not settled (in each of those both rules take the files, so no listing depends on it).
2. Every file that a statement places in the **code** record is tracked at the tip. The **outputs** statement on the conserved-contribution analyses (MS:234.8, DECL:30.1) is not met: the per-donor aggregate files are git-ignored, absent from this clone and marked "Not deposited." in a tracked file, and four result files are untracked (three of them have tracked copies of the same bytes under other names).
3. The **basal-ganglia** statements point at a record whose files hold the results as submitted. The revised paper prints the recomputed values. The recomputed result files (39 files, 107.8 MB) lie only in a git-ignored folder of this clone and are in neither repository; what is tracked of them is the collected table `analysis/redteam/revision/rv6_bg_quoted_numbers.json` and the logs of the runs.
4. `reproduce/validate.py` reads the vendored basal-ganglia files as submitted in 26 of its 232 checks. In 11 of them the recomputed file holds another value, and in 8 of those the check as written would not pass on the recomputed value. The two checks of this lookup (195 passed, 232 of 232) therefore confirm the submitted values on those items.
5. The DATA rule takes nothing under `docs/submission/plosone/revision/` (137 tracked files, 18.0 MB): the revised figures and tables are not under `figures/` or `output/`. It takes 144 files of `analysis/redteam/` (36.6 MB), among them results computed from the basal-ganglia atlas and the cortex series, 5 centroid tables and the transcription-factor list.
6. `DEPOSIT_MANIFEST.md` holds no list of artifacts without a producing script (MS:234.6 says it does). `SCOPE.md` does not cover `analysis/redteam/`, its four plans or the build scripts of the review copy (156 script files in all). `DATA_SOURCES.md` has no entry for the basal-ganglia atlas, the cortex series, the transcription-factor census or the Enrichr libraries, and states no licence for any source.
7. A push of `plosone-revision` adds 117 commits and 654 new blobs (79.8 MB uncompressed). `gates.yml` runs on pushes to `main` and `plosone` only. No tag marks `4b2d14b`. The remote was last read when this clone was made, on 18 September 2026.
8. No stop point ended the lookup. Stop point 2 applied in one place: the medians that S2:9.3 prints, and the two multipliers of S2:9.4, are stored in no file, and taking them from the gene-length table would be a computation, so `deposit_bg_map.csv` gives no value from the table in those two rows (C3). The 10B lookup has not run in this clone, so nothing was cited from it; the reads of the builds (its Part K) were established here by a static reading of the 42 build scripts.

## Step 0. State at the start

- Branch `plosone-revision`, tip `7f52190`, as the brief states. `git status` showed four untracked files and nothing else: `analysis/conserved_contribution/block1_form_a_results.json`, `analysis/conserved_contribution/block2_w3_results.json`, `analysis/conserved_contribution/block3_form_b_results.json`, `analysis/conserved_contribution/item1_retention_results.json`. (The command log of this lookup is ignored by `.gitignore:64:*.log`.)
- The two checks before the first step: `195 passed in 2.41s` and `232/232 passed | 0 failed | 0 errors`.
- The two checks after the last step: `195 passed in 1.67s` and `232/232 passed | 0 failed | 0 errors`.
- The 10B lookup has not run: no commit follows the tip that the brief names, no file of `analysis/redteam/revision/`, tracked or on disk, has "10b" in its name, and `~/Downloads` holds no zip of it. Rule 7 therefore had nothing to cite, and the copies for the adviser are all in the zip of this lookup.
- Stop point 3 was not reached: the basal-ganglia repository is at `bf562d2` and clean (Part C).

## Part A. What the review copy says is deposited

### A1. Sentences that state a deposit (`deposit_statements.csv`)

The four texts were split into sentences (MS 929, S1 347, S2 45, DECL 118; the captions are part of the manuscript file). Every sentence carrying one of the words of the brief (deposit, archive, tracked, retained, repository, Zenodo, manifest, a document name, "with the code", "recorded with", "shipped", and their kin) was read, and 74 were kept: MS 31, S1 16, S2 5, DECL 22. Left out, and not counted: sentences in which "retained" or "repository" means something else, and the sentences that give only the accession of a third-party dataset. One unit of the declarations held two sentences, the second beginning in lower case with a path at line 41 (`tests/test_pan_census_manifest.py::test_census_version_uniform asserts …`); it is cited as DECL:41.1 and the first as DECL:37.1.

By record meant: code 44, outputs 4, basal ganglia 10, two records 3, not settled 13.

"Not settled" here means that the sentence says "the deposit", "deposited" or "shipped" without naming a record. In all 13 the files, where any are named, are tracked under `analysis/` or `output/`, so the CODE rule and the DATA rule both take them. The author would settle the word; no listing depends on it.

| Sentence | Record meant | What it says | Files implied | Files | Enters that record at the tip |
| --- | --- | --- | --- | --- | --- |
| MS:114.5 | code | deposited with the code | the file of the spread sweep | 1 tracked, 0 not | yes |
| MS:168.5 | code | archived | the human-mouse ortholog table (the record is not named here; MS:234.1 places the ortholog tables with the co… | 1 tracked, 0 not | yes |
| MS:186.10 | basal ganglia | deposited with the basal-ganglia record | the producers and outputs of the run restricted to Macaca mulatta donors | 14 tracked, 9 not | as submitted: 13 of 13 files of the repository are tracked at bf562d2; as recomputed: no (9 files in the git-ignored mi… |
| MS:188.7 | basal ganglia | deposited (with the basal-ganglia analysis) | the table L2_LENGTH_RESIDUALIZATION.md | 1 tracked, 1 not | as submitted: 1 of 1 files of the repository are tracked at bf562d2; as recomputed: no (1 files in the git-ignored mirr… |
| MS:190.1 | basal ganglia | names a file of the basal-ganglia analysis as its source | layer2_lowN_robustness.json | 1 tracked, 1 not | as submitted: 1 of 1 files of the repository are tracked at bf562d2; as recomputed: no (1 files in the git-ignored mirr… |
| MS:190.2 | basal ganglia | deposited with the basal-ganglia analysis | per-pair statistics and CPC1 driver classifications | 9 tracked, 9 not | as submitted: 9 of 9 files of the repository are tracked at bf562d2; as recomputed: no (9 files in the git-ignored mirr… |
| MS:194.10 | not settled | retained in the deposit | all replicate values of the simulation drawn in Fig 4C (the sentence says "the deposit"; the file is tracked… | 2 tracked, 0 not | record not settled; CODE rule takes 2 of 2 files, DATA rule 2 of 2 |
| MS:194.11 | not settled | deposited (recovery grid; spread sweep) | the recovery grid and the spread sweep of the simulation (record not named) | 2 tracked, 0 not | record not settled; CODE rule takes 2 of 2 files, DATA rule 2 of 2 |
| MS:194.13 | code | deposited with the code | the file of the spread sweep | 1 tracked, 0 not | yes |
| MS:198.2 | code | committed to the repository before the analysis was run | the plans of the analyses added after submission, and the order of their commits | 4 tracked, 0 not | yes |
| MS:218.2 | code | the history of the repository was collapsed before deposition | no file: a statement about the history of the repository as deposited | none named | no file named |
| MS:218.4 | code | the repository records the order (each plan a commit of its own) | the plans of the analyses added after submission, and the order of their commits | 4 tracked, 0 not | yes |
| MS:218.5 | code | deposited plans | the dated plans | 10 tracked, 0 not | yes |
| MS:218.6 | code | deposited plans; classification provided in the repository as SCOPE.md | SCOPE.md and the plans | 11 tracked, 0 not | yes |
| MS:220.1 | code | deposited with the code | the pinned dependency manifests | 3 tracked, 0 not | yes |
| MS:220.2 | code; outputs | pointer to the availability statement | no file named | none named | no file named |
| MS:234.1 | code | deposited at Zenodo (DOI of the code record) and mirrored on GitHub | all analysis code, the ortholog tables, the pinned dependency manifest | 4 tracked, 0 not | yes |
| MS:234.2 | outputs | deposited at Zenodo (DOI of the outputs record) | the original analysis outputs | none named | no file named |
| MS:234.4 | code | regenerate from the deposited code | no file named | none named | no file named |
| MS:234.6 | not settled | listed in the deposit manifest | a list of deposited artifacts with no producing script, in the deposit manifest | 1 tracked, 0 not | record not settled; CODE rule takes 1 of 1 files, DATA rule 0 of 1 |
| MS:234.8 | outputs | in the outputs deposit | the per-donor aggregate files and the result files of the conserved-contribution analyses | 10 tracked, 8 not | in part: the DATA rule takes 10 of 18 files |
| MS:234.9 | basal ganglia | archived at Zenodo (DOI of the basal-ganglia record) | the basal-ganglia deposit | none named | no file named |
| MS:234.16 | code | the code deposit records its checksum | a file that holds the checksum of DatabaseExtract_v_1.01.csv | 5 tracked, 0 not | yes |
| MS:234.17 | code | deposited with the code | the marker list (subset of CellMarker) | 1 tracked, 0 not | yes |
| MS:234.18 | code | in the code deposit | the plans, scripts and result files of the analyses added after submission | 365 tracked, 0 not | yes |
| MS:358.5 | code | provided in the accompanying repository | the tissue counts of S3 Table | 2 tracked, 0 not | yes |
| MS:364.4 | code | documented in the code repository | the detailed matching criteria of S5 Table | none named | no file named |
| MS:373.1 | not settled | shipped (a synonym; listed for completeness) | the centroids of the primary analysis | 2 tracked, 0 not | record not settled; CODE rule takes 2 of 2 files, DATA rule 2 of 2 |
| MS:373.4 | not settled | shipped values (a synonym; listed for completeness) | the values of the primary analysis that the control reproduces | 2 tracked, 0 not | record not settled; CODE rule takes 2 of 2 files, DATA rule 2 of 2 |
| MS:379.1 | not settled | shipped (a synonym; listed for completeness) | the stratified-permutation machinery that the marker-similarity null reuses | none named | no file named |
| MS:385.1 | code | archived with the analysis code | requirements.txt | 1 tracked, 0 not | yes |
| S1:3.3 | code; outputs | tracked artifact in the deposited code and outputs | every statistic of S1 Text; the files S1 Text names are in deposit_named_files.csv | none named | no file named |
| S1:25.2 | not settled | deposited | the result file of the exclusion (record not named; both rules take the file) | 1 tracked, 0 not | record not settled; CODE rule takes 1 of 1 files, DATA rule 1 of 1 |
| S1:25.4 | code | tracked | the ortholog table | 1 tracked, 0 not | yes |
| S1:25.5 | code | tracked | the ortholog table | 1 tracked, 0 not | yes |
| S1:25.6 | not settled | deposited | the 68-gene exclusion (record not named) | 1 tracked, 0 not | record not settled; CODE rule takes 1 of 1 files, DATA rule 1 of 1 |
| S1:25.8 | code | tracked | the ortholog table | 1 tracked, 0 not | yes |
| S1:29.6 | basal ganglia | deposited alongside the scripts that produced them | the restricted statistics, results and driver tables (MS:186.10 names the record) | 14 tracked, 9 not | as submitted: 13 of 13 files of the repository are tracked at bf562d2; as recomputed: no (9 files in the git-ignored mi… |
| S1:33.3 | not settled | deposited | the obs/null of the primary analysis (record not named) | 1 tracked, 0 not | record not settled; CODE rule takes 1 of 1 files, DATA rule 1 of 1 |
| S1:52.7 | not settled | not stored (negative) | the cumulative variance of the other arms | none named | no file named |
| S1:64.1 | code | catalogued in SCOPE.md | SCOPE.md | 1 tracked, 0 not | yes |
| S1:74.3 | code | deposited | the per-gene definition of the conservation score | 2 tracked, 0 not | yes |
| S1:86.4 | not settled | deposited artifacts | the bootstrap artifacts (record not named) | 2 tracked, 0 not | record not settled; CODE rule takes 2 of 2 files, DATA rule 2 of 2 |
| S1:100.5 | not settled | deposited centroids; per-cell matrices not deposited | the centroids of the primary analysis (record not named) | 2 tracked, 0 not | record not settled; CODE rule takes 2 of 2 files, DATA rule 2 of 2 |
| S1:112.1 | code | archived | requirements.txt | 1 tracked, 0 not | yes |
| S1:112.3 | code | archived as a CSV | the ortholog tables | 3 tracked, 0 not | yes |
| S1:112.5 | code | provided as SCOPE.md | SCOPE.md | 1 tracked, 0 not | yes |
| S2:9.3 | basal ganglia | tracked | the gene-length table | 1 tracked, 0 not | as submitted: 1 of 1 files of the repository are tracked at bf562d2 |
| S2:9.4 | basal ganglia | tracked | the gene-length table | 1 tracked, 0 not | as submitted: 1 of 1 files of the repository are tracked at bf562d2 |
| S2:15.1 | basal ganglia | not available from the deposited statistics (negative) | the stored statistics of the basal-ganglia analysis | 5 tracked, 0 not | as submitted: 5 of 5 files of the repository are tracked at bf562d2 |
| S2:15.3 | not settled | deposited analyses | no file named | none named | no file named |
| S2:17.1 | basal ganglia; outputs | names its sources; "basal-ganglia deposit" for two of them | the five sources named (three paths under output/, two names of the basal-ganglia deposit) | 7 tracked, 3 not | as submitted: 4 of 4 files of the repository are tracked at bf562d2; as recomputed: no (3 files in the git-ignored mirr… |
| DECL:13.2 | code | documented in DATA_SOURCES.md at the repository root | DATA_SOURCES.md | 1 tracked, 0 not | yes |
| DECL:19.1 | code | DOI of the code record; GitHub | analysis code, ortholog tables, pinned dependency manifest | 4 tracked, 0 not | yes |
| DECL:23.1 | outputs | DOI of the outputs record | original analysis outputs | none named | no file named |
| DECL:25.1 | basal ganglia | DOI of the basal-ganglia record | the basal-ganglia deposit | none named | no file named |
| DECL:29.1 | code | in the code deposit | the plans, scripts and result files of the analyses added after submission | 365 tracked, 0 not | yes |
| DECL:30.1 | outputs | in the outputs deposit | the per-donor aggregate files and the result files of the conserved-contribution analyses | 10 tracked, 8 not | in part: the DATA rule takes 10 of 18 files |
| DECL:37.1 | code | pinned in three named files | environment.yml, requirements.txt, pyproject.toml | 3 tracked, 0 not | yes |
| DECL:41.1 | code | the archived pan-Census manifest | the test file and the manifest | 2 tracked, 0 not | yes |
| DECL:51.1 | code | recorded in DATA_SOURCES.md and in a named file | both files | 2 tracked, 0 not | yes |
| DECL:72.1 | code | archived with the code | the pan-Census manifest | 1 tracked, 0 not | yes |
| DECL:78.1 | code | recorded with the code | the checksums of the cortex files read | 2 tracked, 0 not | yes |
| DECL:85.1 | code | archived in the code deposit | the three ortholog tables | 3 tracked, 0 not | yes |
| DECL:90.1 | code | not redistributed (negative) | the raw CellMarker file | none named | no file named |
| DECL:90.2 | code | archived in the code deposit | the marker subset | 1 tracked, 0 not | yes |
| DECL:98.1 | code | the code deposit records its checksum | a file that holds the checksum of the transcription-factor census | 5 tracked, 0 not | yes |
| DECL:103.1 | code | written into the analysis code | the housekeeping gene list | 1 tracked, 0 not | yes |
| DECL:111.1 | code | retains no local copy (negative) | no file | none named | no file named |
| DECL:123.1 | code | SCOPE.md records | SCOPE.md | 1 tracked, 0 not | yes |
| DECL:124.1 | code | documented in DATA_SOURCES.md | DATA_SOURCES.md | 1 tracked, 0 not | yes |
| DECL:137.1 | code | archived at Zenodo (DOI of the code record); GitHub | all analysis code | none named | no file named |
| DECL:143.1 | code | the repository contains | the ortholog tables and the pre-registration document of the DILI analysis | 4 tracked, 0 not | yes |
| DECL:199.1 | code | tracked output files | reproduce/validate.py and the files it reads | 1 tracked, 0 not | yes |

The table gives the reading; the CSV adds the sentence, each file with its path, state and size, and a note.

### A2. File names and paths that the review copy quotes (`deposit_named_files.csv`)

- Distinct names and paths quoted: **109**. 19 stand in the three texts and the captions, 92 in the column "Source file" of `tables/S13_Table.xlsx`, 2 in both.
- Found: **108** of 109. Tracked in this clone: **103**. Tracked in the basal-ganglia repository and not in this clone: **4**. Tracked nowhere: **2** (`DatabaseExtract_v_1.01.csv`, `Human_cell_markers.txt`).
- Taken by the DATA rule: **98** (for a folder, at least one of its files). Tracked in this clone and not taken by it: `SCOPE.md`, `analysis/sensitivity_analyses/genestd_standardization.py`, `analysis/sensitivity_analyses/markernull.py`, `reproduce/validate.py`, `requirements.txt`.
- S13 Table: 219 rows. The source cell is empty in **9** (T03, T04, T09, T10, T18, T62, T63, T64, T65). The other 210 rows hold 87 distinct cells, 7 of which give more than one path, and 92 distinct paths. All 92 paths are tracked files of this clone, and the DATA rule takes 92 of them.
- Words with an underscore in the captions of S13, S14 and S6 Tables are names of sheets and columns, not of files, and are not listed.

The names of the texts:

| Name as quoted | Where | Resolves to | Tracked | Bytes | DATA rule | Note |
| --- | --- | --- | --- | --- | --- | --- |
| DatabaseExtract_v_1.01.csv | MS:234.16 | data/redteam_gate3/step0/tf/DatabaseExtract_v_1.01.csv | no: ignored (.gitignore:2:data/) | 2,107,299 | no | tracked in neither repository |
| Human_cell_markers.txt | MS:228.8 MS:234.17 | not found | no |  | no | no file of this name on disk in this clone or tracked in the basal-ganglia repository |
| L2_LENGTH_RESIDUALIZATION.md | MS:188.7 | analysis/bg/results/L2_LENGTH_RESIDUALIZATION.md | yes, at bf562d2 | 10,050 | not in this clone | a file of the same name in this clone, git-ignored: data/revision/bg_mirror_counts_log1p/analysis/bg/results/L2_LENGTH_RESIDUALIZATION.md (10052 B, d… |
| SCOPE.md | MS:218.6 S1:64.1 S1:112.5 | SCOPE.md | yes | 29,857 | no |  |
| analysis/conserved_contribution/ | S1:98.11 | analysis/conserved_contribution/ | 28 tracked files | 2,799,362 | 10 of 28 files (2661566 B) | 4 files on disk under the folder are not tracked |
| analysis/independent_pca_sensitivity/ | S1:7.7 | analysis/independent_pca_sensitivity/ | 6 tracked files | 8,083,551 | 4 of 6 files (8051313 B) |  |
| analysis/selection_null/ | S1:82.3 | analysis/selection_null/ | 9 tracked files | 768,850 | 6 of 9 files (747247 B) |  |
| analysis/sensitivity_analyses/genestd_standardization.py | S1:19.5 | analysis/sensitivity_analyses/genestd_standardization.py | yes | 14,385 | no |  |
| analysis/sensitivity_analyses/layer1_exclusion_results.json | S1:25.2 | analysis/sensitivity_analyses/layer1_exclusion_results.json | yes | 2,568 | yes |  |
| analysis/sensitivity_analyses/markernull.py | S1:13.18 | analysis/sensitivity_analyses/markernull.py | yes | 12,377 | no |  |
| gene_lengths.csv | S2:17.1 | analysis/bg/results/gene_lengths.csv | yes, at bf562d2 | 651,282 | not in this clone | a file of the same name in this clone, git-ignored: data/revision/bg_mirror_counts_log1p/analysis/bg/results/gene_lengths.csv (651282 B, identical) |
| layer2_length_regression*.json | S2:17.1 | analysis/bg/results/layer2_length_regression_Human_Macaque.json ; analysis/bg/r… | yes, 3 files at bf562d2 | 4,038 | not in this clone | recomputed files of the same names in this clone, git-ignored: data/revision/bg_mirror_counts_log1p/analysis/bg/results/layer2_length_regression_Huma… |
| layer2_lowN_robustness.json | MS:190.1 | analysis/bg/results/layer2_lowN_robustness.json | yes, at bf562d2 | 3,198 | not in this clone | a file of the same name in this clone, git-ignored: data/revision/bg_mirror_counts_log1p/analysis/bg/results/layer2_lowN_robustness.json (3203 B, dif… |
| output/phase2/sensitivity/smartseq2/sensitivity_results.json | S2:17.1 | output/phase2/sensitivity/smartseq2/sensitivity_results.json | yes | 2,442 | yes |  |
| output/twolayer_pansci_replication/cpc1_drivers_pansci.csv | S2:17.1 | output/twolayer_pansci_replication/cpc1_drivers_pansci.csv | yes | 3,444 | yes |  |
| output/twolayer_pansci_replication/pansci_layer2_summary.json | S2:17.1 | output/twolayer_pansci_replication/pansci_layer2_summary.json | yes | 7,398 | yes |  |
| reproduce/validate.py | MS:238.2 S1:3.3 | reproduce/validate.py | yes | 113,114 | no |  |
| requirements.txt | MS:385.1 S1:112.1 | requirements.txt | yes | 3,870 | no | a file of the same name is tracked in the basal-ganglia repository: requirements.txt (1693 B) |
| sweep_spread_results.json | MS:114.5 MS:194.13 | analysis/simulation_study/sweep_spread_results.json | yes | 11,270 | yes |  |

### A3. Listed apart: no tracked file, or a tracked file that would not enter the record named

**Sentences.**

1. The basal-ganglia sentences, MS:186.10, MS:188.7, MS:190.1, MS:190.2, S1:29.6, S2:17.1. Each points to results of the basal-ganglia record or names a file of it. The files of that record at `bf562d2` hold the results as submitted. The values the revised paper prints are the recomputed ones (MS:186.4: "every basal-ganglia value in this paper is computed from them"), and the recomputed files are in `data/revision/bg_mirror_counts_log1p/`, ignored by `.gitignore:2:data/`, in neither repository. Part C sets the values side by side.
2. MS:234.8 "Their per-donor aggregate files and their result files are in the outputs deposit."; DECL:30.1 says the same of "the conserved-contribution analyses". The aggregate files are not in this clone at all. A directory listing of `~/cellwarp/analysis/conserved_contribution/donor_stability/` gives 14 of them; the four that `block3_form_b.py` and the Fig 5 build read (cap 10000) are 54,770,068 B together. They are ignored by `analysis/conserved_contribution/.gitignore` lines 5 and 6, and that tracked file opens: `analysis/conserved_contribution/.gitignore:1-2` "# Large, regenerable Census aggregates produced by donor_stability/pull_aggregate.py # (rebuilt from CELLxGENE Census 2025-11-08; ~280 MB). Not deposited." The four new result files (`block1_form_a_results.json`, `block2_w3_results.json`, `block3_form_b_results.json`, `item1_retention_results.json`) are untracked and not ignored.
3. MS:234.6 "A third class consists of deposited artifacts with no producing script in the repository, listed in the deposit manifest." `DEPOSIT_MANIFEST.md` is tracked and holds no such list (Part B, step 6b).
4. MS:364.4 (caption of S5 Table): "detailed matching criteria are documented in the code repository". No document is named. Outside the revision folders the words "matching criteria" stand in one tracked file, `docs/supplementary_table_S5_caption.txt`, which is a copy of the caption. Not settled which document is meant; the author would settle it.

**Sentences whose file is tracked and enters the record, and does not hold all that the sentence says.** Step 3 does not ask for these by its letter; they are listed because a deposit built by the rules would leave them as they are.

5. DECL:13.2 says that fetch instructions and accession numbers "for the datasets not obtained through CELLxGENE" are documented in `DATA_SOURCES.md`. That file has no entry for the basal-ganglia atlas (DECL:54.1), the primate cortex series (DECL:74.1) or the GEO accession of the Mouse Cell Atlas (DECL:66.1). Step 6a.
6. S1:112.5 says that `SCOPE.md` gives "The full classification of every script, analysis directory, output directory, and dated pre-specification", MS:218.6 "the full classification of every script, analysis, and plan", and DECL:123.1 that it "records what this paper reports and what it does not". It does not cover `analysis/redteam/` or its four plans. Step 6c.
7. MS:238.2 names `reproduce/validate.py` among the suites the author ran, and DECL:199.1 says that it "checks reported statistics against tracked output files". 26 of its 232 checks read the vendored basal-ganglia results as submitted; in 11 of those the recomputed file holds another value, and in 8 the check as written would not pass on it. Part C, step 3.
8. MS:198.2 and MS:218.4 describe the order of commits. The files are tracked; the order is in the history of the branch, which an archive of files does not carry. Part D, step 2.

**Names.**

- `Human_cell_markers.txt` (MS:228.8, MS:234.17; the declarations name it at DECL:88.1): on disk in neither repository. DECL:90.1 says the raw database is not redistributed; the subset `data/validation/cellmarker/cellmarker_human_filtered.csv` is tracked (145,408 B).
- `DatabaseExtract_v_1.01.csv` (MS:234.16; the declarations name it at DECL:96.1): on disk at `data/redteam_gate3/step0/tf/DatabaseExtract_v_1.01.csv` (2,107,299 B), ignored by `.gitignore:2:data/`. The sentences say that "the code deposit records its checksum", and it does: the sha256 stands in 5 tracked files (r5c_tf_genes_by_dataset.json, rv22_tf_census_nulls.json, rv22_rv23_earlier_runs.json, rv24_marker_split_t217.json, LOOKUPS_brief8_closing.md).
- `L2_LENGTH_RESIDUALIZATION.md`, `gene_lengths.csv`, `layer2_length_regression*.json`, `layer2_lowN_robustness.json`: tracked in the basal-ganglia repository only. For the three that are results, a recomputed file of the same name lies in the mirror and differs; `gene_lengths.csv` is an input and is byte-identical there.
- "the tracked gene-length table" (S2:9.3; S2:9.4 "the tracked table"): no gene-length table is tracked in this clone. The only tracked file of the kind is `analysis/bg/results/gene_lengths.csv` of the basal-ganglia repository (651,282 B), which S2:17.1 names.

## Part B. The two records of this clone

### B1. The selection rules applied to the tip (a listing; no archive was built)

The rules, as the manifest gives them: `DEPOSIT_MANIFEST.md:179` "and the zip's path list with the prefix stripped 'diff's clean against 'git ls-files'. DATA archive: the selection above - all output/ minus the .gitkeep placeholders, all figures/, and the analysis/ data-type files minus the ortholog reference table. Record both counts at build time; the table above is the v1 and v2 record, not a target to copy."

The record of the earlier versions in the manifest (`DEPOSIT_MANIFEST.md` lines 157 to 169):

```
                     v1                        v2                        v3  (CODE only)
  commit             4fca942                   5e77414                   98e67a7
  published          2026-06-17                2026-08-24                2026-08-26
  CODE entries       1,100 (git ls-tree -r)    1,094 (git ls-files)      1,097 (git ls-files)
  CODE version DOI   10.5281/zenodo.20735612   10.5281/zenodo.22083132   10.5281/zenodo.22104908
  CODE wrapper dir   none                      none                      cellwarp-code-98e67a7/
  CODE zip bytes     not recorded              101,906,462               101,528,695
  CODE zip md5       not recorded              2db39f94...               98efed5492ace31e776670f74f1a66bd
  DATA entries         761                       717                     not re-deposited
    output/            491 (496 tracked - 5)     435 (440 tracked - 5)     "
    figures/           165                       162                       "
    analysis/          105                       120                       "
  DATA version DOI   10.5281/zenodo.20735640   10.5281/zenodo.22083465   stays at v2
```

The same rules applied by this lookup to each commit:

| Commit | CODE files | CODE bytes | DATA files | DATA bytes | output/ | figures/ | analysis/ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `4fca942` (version 1) | 1,100 | 185,348,864 | 761 | 156,188,040 | 491 | 165 | 105 |
| `5e77414` (version 2) | 1,094 | 188,565,685 | 717 | 155,336,846 | 435 | 162 | 120 |
| `98e67a7` (CODE version 3) | 1,097 | 188,613,144 | 717 | 155,336,846 | 435 | 162 | 120 |
| `4b2d14b` (the text as submitted) | 1,095 | 188,579,076 | 717 | 155,336,846 | 435 | 162 | 120 |
| `origin/main` (`adc9e09`) | 1,100 | 188,637,695 | 717 | 155,336,846 | 435 | 162 | 120 |
| **tip `7f52190`** | 1,602 | 255,925,440 | 861 | 191,915,966 | 435 | 162 | 264 |

At the three deposited commits the listing gives the numbers of entries that the manifest records (CODE 1,100, 1,094 and 1,097; DATA 761 and 717), so the listing at the tip is made by the rule the earlier archives were made by.

- **CODE at the tip:** 1,602 files, 255,925,440 B (255.9 MB). `git ls-files` and `git ls-tree -r HEAD` give the same paths, and no tracked file differs in size on disk.
- **DATA at the tip:** 861 files, 191,915,966 B (191.9 MB): `output/` 435 files, 110,646,927 B; `figures/` 162 files, 15,426,463 B; `analysis/` 264 files, 65,842,576 B. Against version 2, `output/` and `figures/` have the same numbers of files; `analysis/` has 144 more, all of them under `analysis/redteam/`.

CODE by top folder: `(root)` 15 files, 196,311 B; `.github` 2 files, 10,120 B; `analysis` 587 files, 80,286,834 B; `assets` 3 files, 1,465,016 B; `data` 16 files, 12,685,741 B; `docs` 232 files, 32,547,370 B; `figures` 162 files, 15,426,463 B; `output` 440 files, 110,646,927 B; `reproduce` 9 files, 226,721 B; `scripts` 117 files, 2,227,517 B; `src` 9 files, 150,039 B; `tests` 10 files, 56,381 B.

DATA under `analysis/redteam/`: `analysis/redteam/gate1/` 18 files, 3,743,112 B; `analysis/redteam/gate2/` 19 files, 7,632,343 B; `analysis/redteam/gate3/` 22 files, 1,380,203 B; `analysis/redteam/revision/` 85 files, 23,823,462 B.

The twenty largest files of the CODE listing:

| Bytes | Path | DATA rule | Added since 4b2d14b |
| ---: | --- | --- | --- |
| 13,042,537 | output/phase2/dnds/gene_loadings_all.csv | yes |  |
| 8,000,128 | analysis/independent_pca_sensitivity/null_distribution_independent_pca.npy | yes |  |
| 8,000,128 | analysis/permutation_1M/null_distribution_1M.npy | yes |  |
| 6,987,155 | output/validation/cellhint_replication/centroids_cellhint.csv | yes |  |
| 6,714,491 | output/phase2/scaled_35types/centroids_human_35.csv | yes |  |
| 6,351,096 | output/phase2/scaled_35types/centroids_mouse_35.csv | yes |  |
| 5,306,621 | data/centroids/pansci_16type_centroids.csv | no |  |
| 4,447,708 | analysis/redteam/revision/rv9_hca_centroids_corrected.csv | yes | yes |
| 4,406,619 | analysis/redteam/gate2/g1_benchmark_transfer.json | yes | yes |
| 3,982,019 | output/validation/t3e_enhancer_feasibility/encode_raw/human_tissue_h3k27ac.json | yes |  |
| 3,241,651 | analysis/redteam/revision/rv10_pan_census_centroids_human_corrected.csv | yes | yes |
| 3,225,868 | analysis/redteam/revision/rv10_pan_census_centroids_mouse_corrected.csv | yes | yes |
| 3,171,003 | output/macaque_pipeline/reconstruction_qu12_centroids.csv | yes |  |
| 3,137,732 | output/validation/t3e_enhancer_feasibility/encode_raw/mouse_tissue_h3k27ac.json | yes |  |
| 3,096,814 | output/macaque_pipeline/reconstruction_rira13_centroids.csv | yes |  |
| 2,966,821 | analysis/gene_conservation/gene_conservation_table.csv | yes |  |
| 2,964,240 | output/disease_replication/covid/centroids_covid.csv | yes |  |
| 2,891,944 | output/disease_replication/covid/centroids_normal.csv | yes |  |
| 2,801,272 | data/centroids/sun2023_15type_centroids.csv | no |  |
| 2,788,747 | docs/submission/figures_for_review/Table_S11.csv | no |  |

### B2. Tracked files added since `4b2d14b`

`4b2d14b` is the commit of the text as submitted (2026-08-25 10:59:59 -0400). Since then: **507 files added (67,312,923 B)**, 8 modified, 0 deleted. The modified files are `CITATION.cff`, `DEPOSIT_MANIFEST.md`, `Dockerfile`, `README.md`, `analysis/biological_predictors/biological_predictors.py`, `docs/submission/plosone/SUBMISSION_RECORD.md`, `pyproject.toml`, `reproduce/README.md`. All 8 changes lie between `4b2d14b` and `origin/main`: the 117 commits of `origin/main..plosone-revision` add 502 files and modify none.

| Folder | Files | Bytes | Taken by the DATA rule | Bytes taken |
| --- | ---: | ---: | ---: | ---: |
| .github/workflows/ | 2 | 10,120 | 0 | 0 |
| analysis/redteam/ (files) | 3 | 52,635 | 0 | 0 |
| analysis/redteam/gate1/ | 40 | 3,959,074 | 18 | 3,743,112 |
| analysis/redteam/gate2/ | 56 | 13,817,555 | 19 | 7,632,343 |
| analysis/redteam/gate3/ | 46 | 3,114,151 | 22 | 1,380,203 |
| analysis/redteam/revision/ | 220 | 28,315,952 | 85 | 23,823,462 |
| docs/submission/ | 1 | 5,467 | 0 | 0 |
| docs/submission/plosone/revision/fields/ | 8 | 59,049 | 0 | 0 |
| docs/submission/plosone/revision/figures/ | 50 | 10,800,788 | 0 | 0 |
| docs/submission/plosone/revision/inputs/ | 3 | 170,046 | 0 | 0 |
| docs/submission/plosone/revision/review/ | 14 | 1,091,278 | 0 | 0 |
| docs/submission/plosone/revision/tables/ | 43 | 5,115,551 | 0 | 0 |
| docs/submission/plosone/revision/text/ | 19 | 791,666 | 0 | 0 |
| scripts/ | 2 | 9,591 | 0 | 0 |
| **all** | 507 | 67,312,923 | 144 | 36,579,120 |

| Extension | Files | Bytes | Taken by the DATA rule | Bytes taken |
| --- | ---: | ---: | ---: | ---: |
| .json | 108 | 22,007,283 | 100 | 19,715,152 |
| .csv | 67 | 19,639,223 | 41 | 16,623,584 |
| .gz | 14 | 7,229,342 | 0 | 0 |
| .tif | 5 | 5,895,774 | 0 | 0 |
| .png | 16 | 3,755,001 | 0 | 0 |
| .py | 153 | 2,989,641 | 0 | 0 |
| .log | 44 | 1,736,862 | 0 | 0 |
| .md | 59 | 1,659,068 | 0 | 0 |
| .pdf | 11 | 1,204,952 | 0 | 0 |
| .diff | 5 | 358,361 | 0 | 0 |
| .txt | 12 | 280,337 | 0 | 0 |
| .npy | 3 | 240,384 | 3 | 240,384 |
| .docx | 2 | 178,971 | 0 | 0 |
| .xlsx | 4 | 122,357 | 0 | 0 |
| .yml | 2 | 10,120 | 0 | 0 |
| .sh | 2 | 5,247 | 0 | 0 |

- **`analysis/redteam/`:** 365 files, 49,259,367 B. The DATA rule takes 144 (36,579,120 B): 41 `.csv`, 100 `.json` and 3 `.npy`. It does not take the 14 `.gz`, the 41 `.log`, the 55 `.md`, the 109 `.py`, the 1 `.sh` and the 1 `.txt`; those are in the CODE listing only.
- **`docs/submission/plosone/revision/`:** 137 files, 18,028,378 B. The DATA rule takes **none**, because the folder is under `docs/`. That holds for its figures and tables as for its scripts and texts.
- By top-level folder: `.github` 2 files, 10,120 B, 0 taken by the DATA rule; `analysis` 365 files, 49,259,367 B, 144 taken by the DATA rule; `docs` 138 files, 18,033,845 B, 0 taken by the DATA rule; `scripts` 2 files, 9,591 B, 0 taken by the DATA rule.

The 38 binary files under `docs/submission/plosone/revision/` (11,157,055 B):

| Bytes | Path under the review copy |
| ---: | --- |
| 52,770 | figures/out/Fig1.pdf |
| 108,301 | figures/out/Fig1.png |
| 1,015,300 | figures/out/Fig1.tif |
| 53,925 | figures/out/Fig2.pdf |
| 153,563 | figures/out/Fig2.png |
| 1,768,048 | figures/out/Fig2.tif |
| 40,803 | figures/out/Fig3.pdf |
| 55,077 | figures/out/Fig3.png |
| 598,868 | figures/out/Fig3.tif |
| 40,196 | figures/out/Fig4.pdf |
| 83,944 | figures/out/Fig4.png |
| 592,976 | figures/out/Fig4.tif |
| 59,961 | figures/out/Fig5.pdf |
| 194,951 | figures/out/Fig5.png |
| 1,920,582 | figures/out/Fig5.tif |
| 61,466 | figures/out/S1_Fig.pdf |
| 205,219 | figures/out/S1_Fig.png |
| 82,425 | figures/out/S2_Fig.pdf |
| 260,759 | figures/out/S2_Fig.png |
| 55,320 | figures/out/S3_Fig.pdf |
| 174,824 | figures/out/S3_Fig.png |
| 51,024 | figures/out/S4_Fig.pdf |
| 53,265 | figures/out/S4_Fig.png |
| 39,960 | figures/out/S5_Fig.pdf |
| 81,570 | figures/out/S5_Fig.png |
| 336,902 | figures/out/compare_Fig1.png |
| 476,312 | figures/out/compare_Fig2.png |
| 196,809 | figures/out/compare_Fig3.png |
| 274,313 | figures/out/compare_Fig4.png |
| 622,078 | figures/out/compare_Fig5.png |
| 477,114 | figures/out/contact_sheet.png |
| 95,513 | review/CellWarp_PLOSONE_manuscript_markup.docx |
| 83,458 | review/CellWarp_PLOSONE_manuscript_revised.docx |
| 667,102 | review/CellWarp_PLOSONE_review_revised.pdf |
| 45,130 | tables/S13_Table.xlsx |
| 9,165 | tables/S1_Table.xlsx |
| 8,634 | tables/S2_Table.xlsx |
| 59,428 | tables/S6_Table.xlsx |

### B3. Files the revised paper needs in a record and that are not tracked (`deposit_untracked_needed.csv`)

63 rows: **47 files needed, 162,592,500 B** (8 for the outputs record, 54,830,636 B; 39 for the basal-ganglia record, 107,761,864 B); 11 not settled (241,204,029 B); 5 that no sentence and no build needs, listed because the record of the adviser or Part C names them (35,274,608,453 B).

| Group | Files | Bytes | Ignore rule (`git check-ignore -v`) | Needed | Record | Source of the rows |
| --- | ---: | ---: | --- | --- | --- | --- |
| Per-donor aggregates, cap 10000 (in `~/cellwarp`; not in this clone) | 4 | 54,770,068 | analysis/conserved_contribution/.gitignore:5:donor_stability/agg_*.npz; analysis/conserved_contribution/.giti… | yes | outputs | sentence; build of Fig 5; adviser |
| Per-donor aggregates, the other caps and the cell-split pair (in `~/cellwarp`) | 10 | 239,096,730 | analysis/conserved_contribution/.gitignore:5:donor_stability/agg_*.npz; analysis/conserved_contribution/.giti… | not settled | outputs | sentence (completion) |
| Result files of the conserved-contribution analyses | 4 | 60,568 | none (untracked, not ignored) | yes | outputs | sentence; adviser |
| Recomputed basal-ganglia results, counterparts of tracked files of the repository | 36 | 107,751,530 | .gitignore:2:data/ | yes | basal ganglia | sentences (completion) |
| Recomputed basal-ganglia results with no counterpart in the repository | 3 | 10,334 | .gitignore:2:data/ | yes | basal ganglia | sentences (completion) |
| Transcription-factor census file | 1 | 2,107,299 | .gitignore:2:data/ | not settled | code | adviser |
| Null draws under `data/revision/rv9/` | 3 | 240,384 | .gitignore:2:data/ | no | code | adviser (corrected) |
| Recovered counts and the mirror matrix | 2 | 35,274,368,069 | .gitignore:2:data/ | no | basal ganglia | Part C (completion) |

**The record of the adviser, item by item.**

- *The four per-donor aggregate files, in `~/cellwarp`.* Confirmed. `agg_human_cap10000.npz` 22,673,994 B, `agg_human_cap10000_groups.csv` 20,185 B, `agg_mouse_cap10000.npz` 32,043,249 B, `agg_mouse_cap10000_groups.csv` 32,640 B: 54,770,068 B together. They are not on disk in this clone. They are needed by the sentences MS:234.8 and DECL:30.1, by `analysis/conserved_contribution/block3_form_b.py` (`analysis/conserved_contribution/block3_form_b.py:16-17` "NOT TRACKED: reads a capped per-donor aggregate (agg_human_cap10000.npz) that is not deposited in this repository."), and by the build of Fig 5, which looks in this clone first and then in `~/cellwarp`: `docs/submission/plosone/revision/figures/src/make_figure7.py:80` "AGG_DIRS = [CC / "donor_stability", Path.home() / "cellwarp/analysis/conserved_contribution/donor_stability"]" **Completed:** the same folder holds 10 more aggregate files (239,096,730 B); `run_donor_stability.py` reads the cell-split pair among them (`analysis/conserved_contribution/donor_stability/run_donor_stability.py:213` "csh = np.load(HERE / "agg_human_cs.npz"); csm = np.load(HERE / "agg_mouse_cs.npz")"), 158,770,328 B. The sentences say "per-donor aggregate files" without saying which. Not settled; the author would settle it.
- *The four result files untracked in this clone.* Confirmed untracked and not ignored (60,568 B together). **Corrected:** 3 of them have a tracked file with the same bytes (the same blob), which the DATA rule takes: `block1_form_a_results.json` = `analysis/redteam/revision/rv23_block1_form_a_results.json`; `block3_form_b_results.json` = `analysis/redteam/revision/rv23_block3_form_b_results.json`; `item1_retention_results.json` = `analysis/redteam/revision/rv23_item1_retention_results.json`. The fourth, `block2_w3_results.json`, has no tracked copy of the same bytes; its content equals, as JSON, the key `block2_w3_results` of tracked `analysis/redteam/revision/rv22_tf_census_nulls.json` (`analysis/redteam/revision/IMPLEMENTATION_NOTES_brief8_closing.md:41` "| 'block2_w3_results.json' | 5,031 | 'f0a87578a99a4cda' | held in full in 'rv22_tf_census_nulls.json' (key 'block2_w3_results') |").
- *The draws under `data/revision/rv9/`.* **Corrected:** the draws that the build of S2 Fig panel F reads are tracked. `analysis/redteam/revision/rv9_mca_hca_null_draws.npy` (80,128 B) holds the same bytes as `data/revision/rv9/out_script14/null_distribution.npy`, and the build names the tracked copy (`docs/submission/plosone/revision/figures/src/56_add_figs2_panel_f.py:64` "RV9_DRAWS = "analysis/redteam/revision/rv9_mca_hca_null_draws.npy" # second pass: the tracked copy"). Two more files of draws lie under `out_script15/` (80,128 B each); no tracked file holds their bytes, and no sentence and no build needs them.
- *The transcription-factor census file.* Confirmed on disk and ignored: `data/redteam_gate3/step0/tf/DatabaseExtract_v_1.01.csv`, 2,107,299 B. MS:234.16 and DECL:98.1 claim its checksum, not the file. Two tracked scripts of the revision read it where it lies (`analysis/redteam/revision/rv22_tf_census_nulls.py:40` "CENSUS = REPO / "data/redteam_gate3/step0/tf/DatabaseExtract_v_1.01.csv""; `rv24_marker_split_t217.py` line 62 likewise). The submitted script looks for it beside itself, where it is not: `analysis/conserved_contribution/block2_w3_tfcensus.py:39` "LAMBERT = W3 / "DatabaseExtract_v_1.01.csv"", with `W3 = HERE` at line 33. Whether a record must hold the file is not settled; no document of the repository states the terms of the source (step 5).
- **Completed with the basal-ganglia files:** 39 recomputed result files, 107,761,864 B, all in the mirror and all ignored by `.gitignore:2:data/`. 36 are counterparts of tracked files of the repository and differ from them; 3 have no counterpart there (`block1_w1a_results.json`, `w1a_ranking_restricted_mulatta.csv` and `w1a_ranking_unrestricted.csv`, which `block1_w1a.py` writes).

**The builds of the review copy (Part K of the 10B lookup, which has not run).** A static reading of the 42 build scripts under `docs/submission/plosone/revision/` (fields 1, figures 15, review 6, tables 15, text 5) finds 423 files named: 420 inside the clone, all 420 tracked, and 3 outside it, which are system fonts (`Arial.ttf`, `Times New Roman Bold.ttf`, `Times New Roman.ttf`). The three records of the builds name 66, 107 and 10 paths (`figure_values.json`, `table_values.json`, `byte_copies.csv`), all tracked. The one read of files that are not tracked is the aggregate read of `make_figure7.py` above. A static reading cannot see a name that a script computes: 54 strings of the scripts did not resolve to a file and were read one by one (name fragments, sheet names, format strings and the four aggregate names). A run of the builds would settle the rest; this lookup may not run them.

### B4. Working papers among the files added since `4b2d14b`

No file added since `4b2d14b` is itself a brief, a letter, a reviewer report, the decision letter or a hand-off note, by its name or by its first line. By name: 77 of the added files carry "brief" or "letter" in their name ("reviewer", "decision" and "hand-off" stand in no name); 76 of them are in the groups below, being records written for a brief, and the other is a script, `docs/submission/plosone/build_coverletter_docx.py` (5,467 B), which renders the cover letter of the submission as a DOCX file and was added on 2026-08-25. By first line: the only first lines that open with "Brief" and a number are the docstrings of 13 analysis scripts of `analysis/redteam/revision/` (for example `rv7_bg_harmonized_concordance.py:1` "Brief 4, RV7: harmonized-design concordances for the basal-ganglia arms, on the recovered counts."). The repository has a rule for correspondence, which is why none is tracked: `.gitignore:195-196` "# Editor cover letters: submission correspondence, kept local, never tracked or shipped cover*letter*.txt" and `.gitignore:198-199` "# Suggested-reviewers list: editor correspondence and third-party names; kept local for the PLOS form, never tracked or shipped suggested_reviewers*.txt"

(As a measure of how far the working vocabulary reaches into the tree: of the 507 files added, the word "adviser" stands in 90, "engineer" in 66, "brief" in 203, "reviewer" in 2, "decision letter" in 0, "hand-off" in 0.)

**Plainly working papers: 5 files, 174,214 B.**

- Input files of the adviser (proposed text and the changes file of S13 Table): `docs/submission/plosone/revision/inputs/MAIN_TEXT_PROPOSED.md` 91,932 B; `docs/submission/plosone/revision/inputs/S13_PUBLIC_CHANGES.csv` 9,975 B; `docs/submission/plosone/revision/inputs/SUPPORTING_TEXT_PROPOSED.md` 68,139 B.
- Tables copied out of a brief: `docs/submission/plosone/revision/fields/src/da_entries_from_brief.md` 2,568 B; `docs/submission/plosone/revision/fields/src/da_entries_from_brief_pass2.md` 1,600 B.

**Not plainly one or the other: 111 files, 4,926,023 B.** Each group is a record of how the revision was made, written for the adviser, and is also the provenance of a result or of a build. Paths, sizes and first lines are in Appendix A.

| Group | What it is | Files | Bytes |
| --- | --- | ---: | ---: |
| U1 | session records of the revision, named for a brief (results, notes, lookups, points to confirm) | 37 | 996,418 |
| U2 | command logs of the revision sessions | 14 | 1,633,075 |
| U3 | checks made for a brief (number traces, checklists and the scripts that write the records) | 24 | 598,504 |
| U4 | records of the three gates (results, notes, feasibility, programme record, corrections list) | 15 | 364,808 |
| U6 | review copies of the manuscript and their check reports | 8 | 951,140 |
| U7 | comparisons with the submitted text or with an earlier build | 13 | 382,078 |

The brief counts session notes among the working papers. By their names, 28 of the files above are notes and logs of sessions (1,880,796 B): the 14 `IMPLEMENTATION_NOTES*.md` files of group U1 and the 14 command logs of group U2. They are listed as not plain because each is also the only tracked record of how a result or a build of the revision was made. Which of the six groups count is left to the adviser.

All groups together: 116 files, 5,100,237 B. Every one of these files is in the CODE listing; the DATA rule takes 9 of them (.csv and .json files of the checks under `analysis/redteam/revision/`).

Counted in neither list, and named here because the question is open for them: the four plans of `analysis/redteam/` (`analysis/redteam/PLAN.md` 20,895 B; `analysis/redteam/gate2/PLAN.md` 23,848 B; `analysis/redteam/gate3/PLAN.md` 24,868 B; `analysis/redteam/revision/PLAN.md` 67,792 B; 137,403 B together). They are the dated plans of the analyses (step 6c and Part D, step 2), and the plan of the revision also holds text of the adviser: `analysis/redteam/revision/PLAN.md:1` "2026-11-19. Reading rules written by the adviser before any script below existed." If the adviser counts them as working papers, the lists above grow by 4 files.

### B5. Results derived from third-party sources

**The rule of the listing.** Among the 158 files of value type (.json, .csv, .tsv, .npy, .npz, .png, .gz) added under `analysis/redteam/`, a file counts as holding values computed from a source when the script that wrote it names the data files of that source. The script is taken to be the tracked .py of the same folder whose name shares the longest beginning with the name of the file; 38 files have no such script and are named in Appendix B. Inventories and traces (names beginning `s13_inventory`, `census_`, `l2_`, `l3a_` to `l3c_`, `l4_`, `number_trace`, `stale_checklist`) copy values out of result files and are counted in a column of their own. This is a listing by a stated rule, not a judgment of what a licence reaches; Appendix B names every file.

Values computed from **the basal-ganglia atlas**:

| Folder | Result files whose script reads the source | Bytes | of them taken by the DATA rule | Inventories and traces that name it | Bytes | Other files that only name it |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| analysis/redteam/gate2/ | 11 | 7,544,326 | 11 | 0 | 0 | 9 |
| analysis/redteam/gate3/ | 6 | 591,682 | 6 | 0 | 0 | 8 |
| analysis/redteam/revision/ | 5 | 2,430,453 | 5 | 25 | 4,189,917 | 0 |
| **all** | 22 | 10,566,461 | 22 | 25 | 4,189,917 | 17 |

Values computed from **the primate cortex series**:

| Folder | Result files whose script reads the source | Bytes | of them taken by the DATA rule | Inventories and traces that name it | Bytes | Other files that only name it |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| analysis/redteam/gate2/ | 12 | 7,065,360 | 12 | 0 | 0 | 5 |
| analysis/redteam/gate3/ | 6 | 544,775 | 6 | 0 | 0 | 7 |
| analysis/redteam/revision/ | 1 | 247,777 | 1 | 8 | 2,091,966 | 1 |
| **all** | 19 | 7,857,912 | 19 | 8 | 2,091,966 | 13 |

The rule over-counts in one place that was seen: `gate2/prep0_divergence_times.csv` and `.json` (8,126 B together) are counted for the cortex series because their script names it, and hold divergence times between species (header `species_a,species_b,median_time_Ma,ci_low_Ma,ci_high_Ma,n_studies,adj…`).

Every file of the first column is in the CODE listing (MIT) and, where the DATA rule takes it, in the DATA listing (CC0). Under `docs/submission/plosone/revision/`, 13 value files (.json, .csv, .xlsx; 2,231,389 B) name the basal-ganglia atlas or the cortex series: they hold values copied from the result files for the figures and tables of the review copy. The DATA rule takes none of them. They are named at the end of Appendix B.

Already tracked at `4b2d14b`, and so in CODE versions 2 and 3: `docs/submission/plosone/figures/bg_results/`, 11 files, 123,431 B, each byte-identical to the as-submitted file of the basal-ganglia repository. The DATA rule does not take them (`docs/`).

**Other third-party tables.**

| File | Bytes | What it holds | Listing that takes it |
| --- | ---: | --- | --- |
| `data/validation/cellmarker/cellmarker_human_filtered.csv` (tracked before the revision) | 145,408 | a subset of CellMarker, first release (DECL:88.1), 2,218 rows; DECL:90.2 gives "2,218 entries" | CODE only (`data/`) |
| `analysis/redteam/gate3/r5c_tf_list_lambert2018.csv` | 88,372 | the list derived from the transcription-factor census (Human TFs v1.01) | CODE and DATA |
| `analysis/redteam/gate3/r5c_tf_genes_by_dataset.json` | 32,189 | the same list by dataset, with the sha256 of the census files | CODE and DATA |
| `analysis/redteam/gate2/orthologs/` (13 files, 13 of them .gz) | 5,832,295 | ortholog tables fetched from Ensembl BioMart | CODE only for the .gz files (not a data type of the rule) |
| `analysis/redteam/gate3/r1t_scp3480_labels.csv.gz` | 1,397,047 | per-cell labels of a Single Cell Portal study (SCP3480) | CODE only (.gz) |
| 5 corrected centroid tables under `analysis/redteam/revision/` | 14,524,515 | centroids rebuilt from third-party atlases: `rv10_pan_census_centroids_human_corrected.csv`, `rv10_pan_census_centroids_mouse_corrected.csv`, `rv11_mouse_lemur_centroids_corrected.csv`, `rv8_andrews_centroids_corrected.csv`, `rv9_hca_centroids_corrected.csv` | CODE and DATA |

**What the documents say on licence and terms.**

`DATA_SOURCES.md` (this clone) states **no licence and no terms of use for any source**. The words "licence", "license", "CC BY", "CC0", "Creative Commons" and "terms of use" stand in one line, 172, where "license" is an argument of a software call ("accepts organism, levels, dict_weights, license and verbose"). "Redistributed" stands in 5 lines (162, 165, 181, 183, 191), each saying of a file that it is not redistributed here. On the licence of results derived from a source it says nothing.

| Source | Lines of `DATA_SOURCES.md` that name it | Licence or terms stated there | Licence stated in the documents of the basal-ganglia repository |
| --- | --- | --- | --- |
| Basal-ganglia atlas (HMBA; DECL:54.1) | none: no entry | none | CC BY-NC 4.0: bg README.md lines 149, 255, 272 and 296; bg LICENSE lines 11 to 17; bg DEPOSIT_DATA_MANIFEST.md line 23 |
| Primate cortex series (DECL:74.1) | none: no entry | none | not named there |
| Transcription-factor census (DECL:96.1) | none: no entry | none | not named there |
| CellMarker (DECL:88.1) | 3 lines (the first is line 157) | none | not named there |
| Enrichr libraries (DECL:100.2) | none: no entry | none | not named there |
| Mouse Cell Atlas (DECL:66.1) | 1 line (the first is line 174) | none | not named there |
| Ensembl BioMart ortholog tables | 14 lines (the first is line 68) | none | not named there |
| Single Cell Portal study SCP3480 | none: no entry | none | not named there |
| CELLxGENE Census | 4 lines (the first is line 4) | none | not named there |

`LICENSE` at the root of this clone is the MIT licence (21 lines) and names no data. `DEPOSIT_MANIFEST.md` gives MIT for the CODE record (line 24) and CC0 for the DATA record (line 54) and has no statement on the terms of a source beyond its heading `DEPOSIT_MANIFEST.md:81` "Removed third-party material (referenced by accession, not redistributed):"

Elsewhere among the tracked files of this clone, the words "CC BY", "non-commercial", "Creative Commons" and "terms of use" (in any case) stand in 3 files: `analysis/redteam/revision/LOOKUPS_brief4.md`, `analysis/redteam/revision/rv5_bg_counts_recovery.json`, `output/validation/mouse_atlas_search/candidate_list.md`.

The basal-ganglia repository, on its source and on results derived from it:

- `bg README.md:143-151` "Dataset HMBA-BG (Human-Mammalian Brain - Basal Ganglia), BICAN / HMBA consortium Component HMBA-10XMultiome-BG-Aligned Taxonomy HMBA-BG-taxonomy-CCN20250428 Version 20250630 Bucket s3://allen-brain-cell-atlas/ Registry https://registry.opendata.aws/allen-hmba-releases/ Licence CC BY-NC 4.0 h5ad aligned_log2_20250630.h5ad 15810211358 bytes, md5 f59d4120ddd157ba0ca002c553e28d36"
- `bg README.md:154-158` "The atlas is **not redistributed** in this deposit. The identifiers and the hash above are what this deposit asserts about it: obtain the file, check the md5, and you have the same object this analysis used. **How that file was originally retrieved was not recorded**, so no acquisition command is documented here and none should be inferred - the accession is sufficient to fetch it."
- `bg README.md:252-256` "The source data is the work of the **Human and Mammalian Brain Atlas (HMBA) consortium** within the **BRAIN Initiative Cell Atlas Network (BICAN)**, distributed by the **Allen Institute for Brain Science** through the Allen Brain Cell Atlas. It is licensed **CC BY-NC 4.0**, <https://creativecommons.org/licenses/by-nc/4.0/>, and should be cited as"
- `bg README.md:264-270` "**The HMBA material redistributed here has been modified.** No upstream file is presented unchanged and unlabelled as though it were original to this record: 'cell_labels.parquet' is a join of two upstream tables on 'cell_label', filtered and projected to six columns of which one is computed here; everything under 'analysis/bg/results/', 'analysis/results/' and the six '.npz' archives is a statistic or result computed from the atlas rather than a copy of it. The expression matrix itself is not redistributed in any form."
- `bg README.md:272-273` "This record as a whole is offered under CC BY-NC 4.0 to match, with the Python sources under 'analysis/bg/' additionally under MIT. See 'LICENSE'."
- `bg LICENSE:4-5` "This record contains material of two kinds, licensed differently, and it redistributes no source atlas data at all."
- `bg LICENSE:11-17` "The record as a whole is offered under the Creative Commons Attribution-NonCommercial 4.0 International licence (CC BY-NC 4.0), https://creativecommons.org/licenses/by-nc/4.0/ This is the licence of the source atlas, and it is applied here to the whole record so that nothing in it can over-claim rights in HMBA-derived material. Two categories of file are HMBA-derived in a way that matters:"
- `bg LICENSE:27-29` "* the six .npz archives listed in DEPOSIT_DATA_MANIFEST.md, and everything under analysis/bg/results/ and analysis/results/ -- statistics and results computed from the atlas."
- `bg LICENSE:35-39` "The Python sources under analysis/bg/ are the author's own work and are additionally offered under the MIT licence, so the code stays permissively usable independently of the data it was written to process. The grant is the directory, not a list of filenames: it covers every .py file under analysis/bg/ in this record, whenever it was added."
- `bg DEPOSIT_DATA_MANIFEST.md:13-14` "The pipeline's origin is a single atlas file, which this deposit does **not** contain and does **not** redistribute. It is public."
- `bg DEPOSIT_DATA_MANIFEST.md:23` "Licence CC BY-NC 4.0"

Those three documents say nothing on the cortex series, the transcription-factor census or CellMarker; the repository does not use them.

### B6. The deposit documents (nothing was edited)

#### (a) Statements that the revision makes stale

The brief names some of these already; they are marked *(the adviser's record)*. The others were found here. "Stale before the revision" marks a statement that was already out of date at `4b2d14b`.

**The title.** The paper as submitted is "Conserved geometry of cell-type identity across mammals, and a resolution limit on per-type divergence"; the revised copy is "Conserved geometry of cell-type identity across mammals, and a limit on ranking cell types by Procrustes residual". **Neither stands in any of the five documents.** The manifest says why its deposit titles carry no paper title: `DEPOSIT_MANIFEST.md:41-46` "- Why the title changes between versions: v1 carries the superseded PLOS Computational Biology paper title, which appears nowhere in this repository - it was typed at the upload form. The FINAL title above contains no paper title at all, so it cannot go stale again if the manuscript title moves in review, and it reuses the phrasing already used in the DATA record's description below. The link to the article is a rel […]" Tracked text files that hold the submitted title on one line: `docs/submission/plosone/manuscript_combined.txt`, `docs/submission/plosone/revision/inputs/MAIN_TEXT_PROPOSED.md`, `docs/submission/plosone/revision/text/manuscript_combined.diff`. In the basal-ganglia repository it stands in `bg README.md:3-5` "This deposit is the independent primate replication of the CellWarp two-layer decomposition reported as Fig 2 of "Conserved geometry of cell-type identity across mammals, and a resolution limit on per-type divergence". On a"

**`DEPOSIT_MANIFEST.md` (198 lines)**

Lines that give the present state of the records and will need the new version when one is published, by number only: 3, 7, 8, 16, 51, 106 to 108, 157 to 170, 172. Checked and still true at the tip: there is no `.gitattributes` (line 177); `.gitignore:196` is `cover*letter*.txt` (line 182).

- *(the adviser's record)* `DEPOSIT_MANIFEST.md:21` "- Current version: **v2 10.5281/zenodo.22083132** (commit 5e77414, published 2026-08-24)." — the CODE section names version 2 as current, while line 7 opens "**CODE is at version 3**". Stale before the revision.
- `DEPOSIT_MANIFEST.md:26` "- Cross-link, as actually set on v2: 'References -> 10.5281/zenodo.20735639' (the DATA **concept** DOI) and 'IsIdenticalTo -> https://github.com/sriramdevadas/cellwarp'. Cross-links point a […]" — the cross-links "as actually set on v2"; of version 3 the manifest says at `DEPOSIT_MANIFEST.md:189` "At the v3 upload both survived, verified at DataCite after publication: 'IsSupplementTo', 'References', three 'HasVersion' entries, no 'IsIdenticalTo', 'version' '98e67a7'.". Stale before the revision.
- `DEPOSIT_MANIFEST.md:29` "- The full git-tracked repository snapshot at the public root: every tracked file (1,100 files). This includes src/, scripts/, analysis/, reproduce/, […]" — the count is that of version 1. The tip has 1,602 tracked files, and the line names neither `analysis/redteam/` nor `.github/`.
- `DEPOSIT_MANIFEST.md:16` "Two Zenodo records: CODE at version 3, DATA at version 2. Published records are permanent, so each deposit is […]" — the review copy cites three records (MS:234.1, MS:234.2, MS:234.9). The manifest has no line on the basal-ganglia record: "basal" stands in 0 lines and "22073208" in 0.
- `DEPOSIT_MANIFEST.md:63` "- Description (FINAL): Original analysis outputs from the CellWarp cross-species transcriptomic-geometry study. Contains computed outputs only: all tracked files under output/, all figures under figures/, and the data-type result files under analysis/ (.csv/.json/.npy/.png/.tsv/.npz). Raw third-party atlases (Class-R) and derived intermediates (Class-D centroids) are not included and are regenerable - see the dropped-classes regenerati […]" — at the tip the DATA rule takes 5 centroid tables (14,524,515 B) and the transcription-factor list under `analysis/redteam/`, so "computed outputs only" and the sentence on derived intermediates would not describe an archive built by the rule.
- `DEPOSIT_MANIFEST.md:65-68` "Contents (Class-O original analysis outputs), as built (761 files): - output/ : all 496 tracked files. The 5 empty .gitkeep placeholders are dropped from the deposit; ~424 further files under output/ are gitignored scratch/large artifacts and are intentionally excluded. - figures/ : all 165 tracked files (main and supplementary […]" — the counts are those of version 1 (761 files: 496 less 5 placeholders, 165 and 105). The rule gives 717 at version 2 and 861 at the tip (435, 162 and 264).
- `DEPOSIT_MANIFEST.md:78` "- The 2 tracked centroid files under data/centroids/ (pansci_16type_centroids.csv, sun2023_15type_centroids.csv) ship in the CODE record only; additional centroid intermediates are gitignored." — 5 corrected centroid tables are tracked at the tip under `analysis/redteam/revision/`.
- `DEPOSIT_MANIFEST.md:82` "- d53 removals: ChEMBL target/mechanism tables, tms_facs metadata, raw CellMarker human/mouse tables, Mouse Cell Atlas (MCA) cell assignments, and MSigDB .gmt catalogs - removed from the tree. Where a release or accession was recorded, DATA_SOURCES.md carries it: CellMarker, MCA and MSigDB each have one. ChEMBL and DrugBank do not: DATA_SOURCES.md records that no release, version, accession or download date was captured, so that input […]" — the revised texts and declarations no longer name ChEMBL or DrugBank (0 lines in the four files).
- `DEPOSIT_MANIFEST.md:85-92` "Per-source regeneration (accessions from DATA_SOURCES.md): - Sun et al.: OMIX002605 / CRA007207 - PanSci: GSE247719 - Macaque (analysis): GSE196792 (Qu et al. 2022) plus RIRA - Macaque (scouting QC tables, not used): CNP0001469 (NHPCA, Han et al. 2022) - Mouse lemur: DOI 10.1038/s41586-025-09113-9 (Tabula Microcebus) - DILI: GSE92742 - Ortholog tables: Ensembl BioMart. Human-mouse and human-macaque are pinned to rel […]" — the list of sources has no line for the basal-ganglia atlas (DECL:54.1), the primate cortex series (DECL:74.1), the GEO accession of the Mouse Cell Atlas (DECL:66.1), the transcription-factor census (DECL:96.1), the first release of CellMarker (DECL:88.1) or the Enrichr libraries (DECL:100.2), all of which the revised declarations name.

**`CITATION.cff` (38 lines)**

The title of the paper is not in the file; its `title` is "CellWarp" (line 4). `version: "0.1.0"` (line 12) equals `pyproject.toml` line 7 and is not touched by the revision.

- *(the adviser's record)* `CITATION.cff:13` "date-released: 2026-08-24" — the date of version 2; the manifest gives 2026-08-26 for CODE version 3 (its line 7). Stale before the revision.
- `CITATION.cff:16-22` "identifiers: - type: doi value: "10.5281/zenodo.20735611" description: "Archived analysis code (Zenodo)" - type: doi value: "10.5281/zenodo.20735639" description: "Archived dataset (Zenodo)"" — two DOIs; the basal-ganglia record is not among the identifiers.

**`.zenodo.json` (31 lines)**

Its `title` is "CellWarp" (line 2), which the manifest says not to take as a deposit title (its lines 36 to 40), and it carries one related identifier, the GitHub address (lines 23 to 30); both as before the revision.

- `.zenodo.json:22` "See docs/declarations.txt in the deposited code for the full disclosure statement." — `docs/declarations.txt` is byte-identical to the declarations as submitted (`docs/submission/plosone/revision/fields/declarations_submitted.txt`); the revised declarations are `docs/submission/plosone/revision/fields/declarations_revised.txt`.

**`DATA_SOURCES.md` (194 lines)**

Entries that are missing. The revised declarations name these sources, none obtained through CELLxGENE, and `DATA_SOURCES.md` has no entry for them. The adviser's record: the transcription-factor census (DECL:96.1; "humantfs", "Lambert": 0 lines), the primate cortex series (DECL:74.1; "nemoarchive", "NeMO", "Jorstad": 0 lines) and the Enrichr libraries (DECL:100.2; 0 lines). Found here: the basal-ganglia atlas (DECL:54.1; "brain-map", "HMBA": 0 lines) and the GEO accession of the Mouse Cell Atlas (DECL:66.1; "GSE108097": 0 lines). The gene set HOUNKPE_HOUSEKEEPING_GENES of DECL:103.1 is not named either (0 lines); the declarations say that it is written into the analysis code.

- *(the adviser's record)* `DATA_SOURCES.md:158` "The repository retains only a small derived subset, cellmarker_human_filtered.csv (columns: gene_symbol, cell_type). It contains the experimentally-validated human marker entries (flow cytometry, immunohistochemistry, in-situ hybridization) drawn from CellMarker 2.0; those three evidence classes are the filter. The current manuscript and S1 Text do not name CellMarker, so this paragraph, not the Methods, is the record of the […]" — three things. The header of the file is `cell_type,gene_symbol,cell_category,tissue,marker_source`, five columns. The revised paper says the list comes from the first release of CellMarker (MS:234.17, DECL:88.1), not from CellMarker 2.0. And the revised manuscript does name CellMarker (3 lines; S1 Text 1).
- *(the adviser's record)* `DATA_SOURCES.md:162` "The raw CellMarker database is not redistributed here; obtain it from CellMarker 2.0 (http://bio-bigdata.hrbmu.edu.cn/CellMarker/, downloaded 2026-03-16) and apply the same filter to regenerate. Reference: Hu et al., CellMarker 2.0, Nucleic Acids Research, 2023." — the revised declarations give another release, address, reference and file: DECL:88.1 "CellMarker, first release (Zhang et al., 2019; http://xteam.xbio.top/CellMarker/, file Human_cell_markers.txt, downloaded 2026-03-16)."
- *(the adviser's record)* `DATA_SOURCES.md:164-165` "## ChEMBL / DrugBank drug-target annotations (not retained, not reconstructible) Mechanistic null 10 in S1 Text — drug-target conservation against per-type divergence, reported as an exploratory and non-significant test — used drug-target and mechanism tables derived from ChEMBL and DrugBank. Those […]" — the revised S1 Text has nine mechanistic nulls (`docs/submission/plosone/revision/text/S1_Text.txt:60` "8. Nine mechanistic null tests for the per-type residual") and no tenth, and no line of the revised texts or declarations names ChEMBL or DrugBank.
- `DATA_SOURCES.md:175-176` "Source: figshare 5435866 (MCA_CellAssignments.csv). Used only by the T1a Mouse-Cell-Atlas feasibility check (scripts/t1a_mca_feasibility.py), which is not a manuscript figure." — the revised paper uses the Mouse Cell Atlas in a reported replication (MS:234.13 "The Mouse Cell Atlas[13] was accessed from GEO (GSE108097)."; `analysis/redteam/revision/rv9_hca_mca_rebuild.py` rebuilt it). The entry does not give the GEO accession ("GSE108097" stands in 0 lines of the file).

Checked against the revised texts and still true: the references of the file to sections 7 and 8 of S1 Text (lines 56, 90 and 152) and to mechanistic nulls 2, 7 and 9 (lines 106, 122, 135 and 172), which keep their numbers; the statement of lines 99 to 102 on the access dates of the ortholog tables (2026-03-12 stands in the revised manuscript under the heading "Data and cell-type matching", line 168, and 2026-03-15 in neither the manuscript nor S1 Text). Lines 4 to 6 point to `docs/declarations.txt` for the Census release; that file has not changed since `4b2d14b`, and the release it gives ("2025-11-08", 6 lines) is the one the revised declarations give (8 lines).

**`README.md` (341 lines)**

Lines 101 to 102 give the counts of the four gates (`README.md:101-102` "Gate 1 232/232, Gate 2 195 passed, Gate 3 30/30 pairs, Gate 4 3 of 3"); the first two are what this lookup measured at the tip, the other two were not run here. The table of data sources (lines 276 to 281) and the paragraph under it list none of the sources that the revision added (in the whole file, "HMBA", "Jorstad", "nemoarchive", "humantfs" and "Enrichr" stand in 0 lines). Checked and still true: the mouse-lemur comparison is Fig 1D and the replication inventory is panel F of S2 Fig in the revised text (lines 299 and 300).

- `README.md:233` "After completion, 'reproduce/validate.py' checks key statistics against the manuscript values, and the frozen submission text is pinned by 'reproduce/MANUSCRIPT_MD5': the manuscript ('docs/submission/plosone/manuscript_combined.txt') and both supporting-information texts ('S1_Text.txt', 'S2_Text.txt'), verified with 'md5sum -c reproduce/MANUSCRIPT_MD5', Gate 4." — the text pinned by `reproduce/MANUSCRIPT_MD5` is the paper as submitted; the revised texts are under `docs/submission/plosone/revision/text/`. On the basal-ganglia items the values that `validate.py` checks are the submitted ones (Part C, step 3).
- `README.md:268` "docs/ Manuscript materials (current PLOS ONE submission: docs/submission/plosone/)" — the revised copy is one folder further down, `docs/submission/plosone/revision/`.
- `README.md:306-307` "See [reproduce/figure_script_map.md](reproduce/figure_script_map.md) for a complete table mapping every figure and table in the paper to its generating script." — the map covers the paper as submitted: `reproduce/figure_script_map.md:3-5` "Every display item in the current CellWarp paper (PLOS ONE submission: 5 main figures, S1-S5 Fig, and 11 supplementary tables S1-S7 and S9-S12), mapped to the script that produces the deposited file." The revised captions name S1 to S18 Tables, and the revised figures and tables are built by scripts under `docs/submission/plosone/revision/figures/src/` and `docs/submission/plosone/revision/tables/src/`, which the map does not name ("revision/" stands in 0 of its lines).
- `README.md:316-319` "195 tests covering Procrustes alignment, permutation calibration, end-to-end integration, manifest sync, and the submission packet. The count is larger than the number of test functions because 'tests/test_table1_callouts.py' parametrizes two checks over all 64 numbered S13 Table rows." — 195 is the count this lookup measured. The test reads the table and the text as submitted (`tests/test_table1_callouts.py:38` "TABLE_1 = REPO_ROOT / "docs/supplementary_materials/table_S13_test_inventory.xlsx""; `tests/test_table1_callouts.py:39` "MANUSCRIPT = REPO_ROOT / "docs/submission/plosone/manuscript_combined.txt""); the revised S13 Table, `docs/submission/plosone/revision/tables/S13_Table.xlsx`, has 219 rows.
- `README.md:323` "If you use this work, please cite it according to the metadata in 'CITATION.cff' (machine-readable Citation File Format) at the repository root. The analysis code is archived at Zenodo: https://doi.org/10.5281/zenodo.20735611 (MIT License). The analysis outputs are archived at Zenodo: https://doi.org/10.5281/zenodo.20735639 (CC […]" — two records; the basal-ganglia record is named nowhere in the file ("basal" stands in 0 lines).
- `README.md:332-333` "**Reviewer entry-point:** ['CROSSWALK.md'](CROSSWALK.md) maps every Methods subsection, figure, and numerical claim to its generating code and output file." — `CROSSWALK.md` is unchanged since `4b2d14b` and maps the paper as submitted ("revision/" stands in 0 of its lines).
- `README.md:335` "See 'docs/declarations.txt' for the full disclosure statement and 'docs/REPRODUCIBILITY_AUDIT_v2.md' for a reproducibility audit of an earlier state of this repository (historical snapshot, 2026-04-06; the current reproduction path is the four gates described above)." — as `.zenodo.json` line 22: `docs/declarations.txt` is the declarations as submitted.
- `README.md:12-14` "> Two things that bite only on the archive route. **Versions 1 and 2 of the zip have no wrapper > directory**, so all 1,094 files land wherever you unpack them: unpack those into an empty > directory rather than into '~/Downloads'; version 3 onward carries a […]" — version 1 has 1,100 files (manifest line 7); 1,094 is the count of version 2. Stale before the revision.

Stale statements by file, counting the quoted items above: `DEPOSIT_MANIFEST.md` 9, `CITATION.cff` 2, `.zenodo.json` 1, `DATA_SOURCES.md` 4 and five missing entries, `README.md` 8.

#### (b) Where the list of artifacts with no producing script is

The revised availability statement says of these artifacts that they are "listed in the deposit manifest" (MS:234.6). **`DEPOSIT_MANIFEST.md` holds no such list.** None of its 198 lines carries "producer", "producing", "scripted writer", "hand-authored" or "hand-copied"; its classes are O (original outputs), D (derived intermediates) and R (raw third-party) (lines 14 and 65 to 79), which sort files by kind and not by whether a script writes them. No other tracked file is such a list either. Notes of the kind are spread over four documents of this clone:

- `reproduce/figure_script_map.md`: a section "Known gaps" (line 274) with **12 entries** (lines 276 to 300), which are gaps of several kinds. Two of them concern artifacts without a producing script: `reproduce/figure_script_map.md:281` "- The canonical 'table_S7_layer1_housekeeping_exclusion.csv' has no scripted writer (the analysis script writes only the per-variant ranking CSVs in its own directory); 'table_S12_software_environment.csv' is hand-authored, its authoritative source being 'req […]"; `reproduce/figure_script_map.md:296` "- 'analysis/sensitivity_analyses/markernull.py' writes its figure to 'docs/supplementary_materials/figure_S8_markernull.{pdf,png}' (old stem and directory), not to the deposited 'figures/submission/supplementary/figS5_markernull. […]". One more names the ignored aggregates of step 3: `reproduce/figure_script_map.md:280` "- Fig 5D is not bit-reproducible from tracked data alone: 'make_figure7.py' reads gitignored Census aggregates ('analysis/conserved_contribution/donor_stability/agg_*.npz') for the donor-split recompute.". The table of supplementary tables marks two rows the same way, at lines 137 and 141.
- `CROSSWALK.md`: the same two tables, at lines 171 and 175.
- `SCOPE.md`: a section `SCOPE.md:218` "## Support a reader cannot reproduce -- three known instances", the first of which is `SCOPE.md:238` "1. **'figS5_markernull.pdf' -- a hand-copied hop that '--verify' cannot see.**".
- `reproduce/README.md`: `reproduce/README.md:300-302` "'[S32]' states that the deposited figures are not rebuilt by this pipeline at all, so 'figS1_pipeline_validation.pdf' and 'figS2_parameter_protocol_sensitivity.pdf' have no producer here."
- The basal-ganglia repository has its own list of three: `bg README.md:228-231` "- **Three tracked files have no producer in this deposit.** Every result the no-download section regenerates does have one; these are inputs and historical artifacts that were brought in from elsewhere, and nothing here can rebuild them. They are shipped precisely because they cannot be regenerated:"

All of these describe the paper as submitted. None names an artifact of the revision. No list was built here.

#### (c) What `SCOPE.md` covers

`SCOPE.md` (279 lines, 29,857 B) opens: `SCOPE.md:3-10` "This repository holds more analysis than the PLOS ONE manuscript reports. That is by design: the paper is a principled subset of a longer research program, and several dated pre-specifications on disk cover analyses that are **reported elsewhere or held in reserve, not in this paper**. This file classifies every 'scripts/*.py', 'analysis/*/', 'output/*/', and preregistration so that the boundary between reported and unreported work is explicit and auditable. Its purpose is to make clear that unreported analyses are scoped-out on stated grounds, not selectively suppressed."

It classifies **by file** for `scripts/` (tables of file names, lines 93 to 160) and for the dated plans (a table of 6 rows, lines 36 to 41), and **by folder** for `analysis/` (lines 161 to 194) and `output/` (lines 195 to 215). No line of these sections names files by a pattern. One folder of scripts is classified as a folder, `scripts/office/` (line 131). Its closing sentence names "the three trees classified here"; a section inserted at line 218 splits that sentence in two: `SCOPE.md:216-217` "*Every statistic checked by 'reproduce/validate.py' resolves either to a PAPER artifact above or to the vendored basal-ganglia inputs in" and `SCOPE.md:276-277` "'docs/submission/plosone/figures/bg_results/', which sit outside the three trees classified here."

Not covered at the tip:

- `scripts/`: 2 of 117 tracked files are not named: `scripts/check_doc_links.py` and `scripts/run-gates.sh`. Both were added after `4b2d14b`; the second is not a `.py` file, which is the kind the opening names.
- `analysis/`: 2 of 33 folders are not classified: `analysis/redteam/` (365 files, 110 of them scripts, 49,259,367 B); `analysis/selection_null/` (9 files, 2 of them scripts, 768,850 B). ("redteam" stands in 0 lines of `SCOPE.md` and "selection_null" in 0; S1:82.3 names `analysis/selection_null/`, and the folder was tracked before `4b2d14b`.)
- `output/`: all 20 folders are classified.
- Dated plans: 4 of 10 are not named: `analysis/redteam/PLAN.md` (20,895 B), `analysis/redteam/gate2/PLAN.md` (23,848 B), `analysis/redteam/gate3/PLAN.md` (24,868 B), `analysis/redteam/revision/PLAN.md` (67,792 B). The six it names are the five `docs/preregistration_*.md` and `docs/submission/figures_for_review/Supplementary_Preregistration.md`.

Script files (.py, .R, .sh) by tree:

| Tree | Script files | Covered | Not covered | of them added since 4b2d14b |
| --- | ---: | ---: | ---: | ---: |
| analysis/ (other folders) | 74 | 72 | 2 | 0 |
| analysis/redteam/gate1/ | 17 | 0 | 17 | 17 |
| analysis/redteam/gate2/ | 19 | 0 | 19 | 19 |
| analysis/redteam/gate3/ | 18 | 0 | 18 | 18 |
| analysis/redteam/revision/ | 56 | 0 | 56 | 56 |
| docs/submission/ | 6 | 0 | 6 | 1 |
| docs/submission/plosone/revision/ | 42 | 0 | 42 | 42 |
| reproduce/ | 4 | 0 | 4 | 0 |
| scripts/ | 117 | 115 | 2 | 2 |
| src/ | 9 | 0 | 9 | 0 |
| tests/ | 10 | 0 | 10 | 0 |
| **all** | 372 | 187 | 185 | 155 |

`docs/submission/`, `reproduce/`, `src/` and `tests/` lie outside the three trees that `SCOPE.md` sets out to classify; their 29 script files are in the table for completeness. Inside those trees, and counting the build scripts of the review copy with them, **156 script files are not covered**: `analysis/redteam/` 110, the other folders of `analysis/` 2, `scripts/` 2, `docs/submission/plosone/revision/` 42.

## Part C. The basal-ganglia record

### C1. State of the repository

`~/cellwarp_plans/cellwarp-basal-ganglia`: HEAD `bf562d2b9e18` (2026-08-23 17:32:13 -0400, "State the MIT grant as the directory, not as twelve filenames"), branch `main`, clean (`git status --porcelain` prints nothing), **82 tracked files, 130,616,444 B**, remotes: none, tags: none. It is at `bf562d2` and clean, so stop point 3 does not apply.

Every git command there was run with `--no-optional-locks`, and nothing was written: of the 1,045 files under the folder, `.git` included, none is newer than the first check of this lookup, and the newest, `analysis/bg/__pycache__/bg_common.cpython-312.pyc`, is of 18 September 2026. The commands were `status`, `log`, `ls-files`, `ls-tree`, `remote -v` and `tag -l`, which rule 2 lists, and one that it does not list: `rev-parse`, which earlier runs of four of the scratch scripts used to read the commit and the branch. It writes nothing. The scripts as last run use `log` and `status` for it, except `c_bg.py`, which was not run again.

### C2. The tracked tree, the input matrix and the pin

| Folder | Files | Bytes |
| --- | ---: | ---: |
| (root) | 5 | 33,660 |
| analysis/bg/ | 16 | 135,116 |
| analysis/bg/results/ | 31 | 10,206,476 |
| analysis/bg/results_mulatta/ | 9 | 72,780 |
| analysis/hmba_data/ | 5 | 86,681,282 |
| analysis/hmba_meta/ | 15 | 33,485,064 |
| analysis/results/ | 1 | 2,066 |
| **all** | 82 | 130,616,444 |

The listing of all 82 files with sizes is Appendix C.

What `README.md` says about the input matrix:

- `bg README.md:14-17` "Clone this repository and run the commands below. Beyond installing four common packages, you need **no network access, no atlas download and no CellWarp install** - the analysis itself fetches nothing. The 15.8 GB source matrix is not required for any of it."
- `bg README.md:138-140` "Everything above starts from stored sufficient statistics. Regenerating those statistics from the source matrix instead needs the atlas, the pinned CellWarp, and about 16 GB of download."
- `bg README.md:143-151` "Dataset HMBA-BG (Human-Mammalian Brain - Basal Ganglia), BICAN / HMBA consortium Component HMBA-10XMultiome-BG-Aligned Taxonomy HMBA-BG-taxonomy-CCN20250428 Version 20250630 Bucket s3://allen-brain-cell-atlas/ Registry https://registry.opendata.aws/allen-hmba-releases/ Licence CC BY-NC 4.0 h5ad aligned_log2_20250630.h5ad 15810211358 bytes, md5 f59d4120ddd157ba0ca002c553e28d36"
- `bg README.md:154-158` "The atlas is **not redistributed** in this deposit. The identifiers and the hash above are what this deposit asserts about it: obtain the file, check the md5, and you have the same object this analysis used. **How that file was originally retrieved was not recorded**, so no acquisition command is documented here and none should be inferred - the accession is sufficient to fetch it."
- `bg README.md:160-164` "**This path is documented, not demonstrated.** Everything in the no-download section above was executed and verified; the commands below were not, because running them requires the atlas. Their argument handling is validated and the dependency resolve is checked, but the numbers they would produce are the ones already deposited."
- `bg README.md:173` "Place it at 'analysis/hmba_data/aligned_log2_20250630.h5ad', then:"

**On the transform of the matrix the README says nothing.** The file name `aligned_log2_20250630.h5ad` is the only trace: "log2" stands in 2 lines of the README, each time inside that name, and "transform" in 0. `DEPOSIT_DATA_MANIFEST.md` likewise ("transform": 0 lines). The revised paper states the transform and that counts were recovered from it (MS:186.2, MS:186.3); the script that established it is in this clone: `analysis/redteam/revision/rv5_bg_counts_recovery.py:5-8` "The deposit's matrix (~/cellwarp_plans/cellwarp-basal-ganglia/analysis/hmba_data/aligned_log2_20250630.h5ad, 1,896,133 nuclei x 16,630 genes) stores x = log2(1 + w) with w = S * ln(1 + a * k): k is the integer count, a the CPM of one count over the 16,630 aligned genes (a = 1e6 / sum of k) and S the constant that makes w sum to 1e6 within the nucleus (LOOKUPS_brief3.md, L3(b)). The basal-ganglia repository is only read; nothing is written to it."

The dependency pin:

- `bg requirements.txt:26` "cellwarp @ git+https://github.com/sriramdevadas/cellwarp.git@pcompbiol-submission-2026-06"
- `bg requirements.txt:29-33` "anndata>=0.10,<0.13 scipy==1.17.1 numpy>=2.0,<2.5 pandas>=2.2,<2.4 pyarrow>=15,<26"
- `bg requirements.txt:10-13` "# The CellWarp method is pinned to the exact commit that produced the paper's # results (tag pcompbiol-submission-2026-06 == commit 4fca942 == the Zenodo code # deposit 10.5281/zenodo.20735612), so the rebuild uses the same method as the # published analysis rather than whatever is current."
- `bg README.md:120-123` "Tag 'pcompbiol-submission-2026-06' == commit '4fca9428dc1b5aae34029572cf3e1920bafb7847' == the archived code deposit **Zenodo 10.5281/zenodo.20735612**, publicly resolvable. 'requirements.txt' resolves it."
- `bg README.md:131-134` "'src/cellwarp/procrustes.py' is byte-identical between the pinned commit and the commit this paper publishes from, so the pin is not stale: the only module that moved in 'src/cellwarp/' between them is 'figure_style.py', a plotting helper that nothing here imports and that 'procrustes.py' does not reach." At the tip of this clone: between `4fca942` and `7f52190`, the only file of `src/cellwarp/` that differs is `figure_style.py`.
- The tag `pcompbiol-submission-2026-06` exists in this clone and points to `4fca942` (Part D). Whether it is on the remote today was not looked up (no network).

### C3. The sentences that point to the record (`deposit_bg_map.csv`)

| Sentence | Points to | The revised paper prints | In the file of the repository (as submitted) | In the file of this clone (recomputed; git-ignored) |
| --- | --- | --- | --- | --- |
| MS:186.10 | the producers and outputs of the run restricted to Macaca mulatta donors | MS:186.9: identity-marker fractions under restriction 24 of 54 and 10 of 51; the retained dimension falls by one in the Macaque-Marmoset pair only | fractions 25/54, 8/51; retained dimension pooled [Human-Macaque W0 37, W2 48; Human-Marmoset W0 40, W2 49; Macaque-Marmoset W0 39, W2 47] against restricted [Human-Macaque W0 37, W2 47; Macaque-Marmoset W0 39,… | fractions 24/54, 10/51; retained dimension pooled [Human-Macaque W0 46, W2 49; Human-Marmoset W0 49, W2 51; Macaque-Marmoset W0 48, W2 49] against restricted [Human-Macaque W0 46, W2 49; Macaque-Marmoset W0 47… |
| S1:29.6 | the restricted statistics, results and driver tables, and the scripts that prod… | S1:29.4 to S1:29.7: compression stronger under restriction in nine of twelve comparisons; 24 of 54 and 10 of 51 against 11 of 55 and 8 of 52 pooled; Layer 1 obs/null 0.160 pooled against 0.… | stronger in 11 of 12; fractions 25/54, 8/51 against 18/55, 5/52 pooled; Layer 1 obs/null 0.360 pooled, dimension 37; restricted Layer 1: in no file of the repository (the tracked record gives 0.361 and Spearma… | stronger in 9 of 12; fractions 24/54, 10/51 against 11/55, 8/52 pooled; Layer 1 obs/null 0.160 pooled against 0.159 restricted, dimension 46, Spearman 0.949 |
| MS:188.7 | the table of the length-residualization analysis, with its pooled correlation o… | MS:188.8: 0.15 to 0.26 before and 0.15 to 0.24 after in the primate pairs; 0.06 and 0.14 to 0.01 and 0.04 in the human-mouse pair; MS:188.3: post-rotation S shifts by at most 0.07 | primate pairs 0.237 to 0.334 before, 0.051 to 0.108 after; human-mouse transcript 0.064, span 0.135 before, transcript 0.008, span 0.044 after; largest shift of S over the 27 rows of the three primate pairs 0.… | primate pairs 0.153 to 0.255 before, 0.152 to 0.236 after; human-mouse transcript 0.064, span 0.135 before, transcript 0.008, span 0.044 after; largest shift of S over the 27 rows of the three primate pairs 0.… |
| MS:190.1 | layer2_lowN_robustness.json | MS:190.1: 42/55, 37/52, 39/52 types have at least 500 cells in both species; compression unchanged, all p < 10^-4 | types 42/37/39; largest p 0.0001 | types 42/37/39; largest p 0.0001 |
| MS:190.2 | per-pair statistics and CPC1 driver classifications | MS:186.8: unscaled 1 of 55, 2 of 52, 2 of 52; standardized 11 of 55, 9 of 52, 8 of 52; MS:72.5 and S14 Table: S before and after rotation at k = 5, unscaled, 0.673 to 0.496, 0.646 to 0.384,… | unscaled 0/55, 0/52, 0/52; standardized 18/55, 7/52, 5/52; S Human-Macaque 0.736 to 0.519; Human-Marmoset 0.687 to 0.431; Macaque-Marmoset 0.702 to 0.497; retained dimension Human-Macaque W0 37, W2 48; Human-M… | unscaled 1/55, 2/52, 2/52; standardized 11/55, 9/52, 8/52; S Human-Macaque 0.673 to 0.496; Human-Marmoset 0.646 to 0.384; Macaque-Marmoset 0.593 to 0.427; retained dimension Human-Macaque W0 46, W2 49; Human-M… |
| MS:234.9 | the deposit as "independent reproduction of the Fig 2 two-layer decomposition f… | MS:186.2 to MS:186.4: the atlas is distributed as transformed values; integer counts were recovered; "every basal-ganglia value in this paper is computed from them"; Fig 2 and S14 Table car… | computed on the matrix as distributed: retained dimension Human-Macaque W0 37, W2 48; Human-Marmoset W0 40, W2 49; Macaque-Marmoset W0 39, W2 47; S Human-Macaque 0.736 to 0.519; Human-Marmoset 0.687 to 0.431;… | computed on log1p CP10K of the recovered counts: retained dimension Human-Macaque W0 46, W2 49; Human-Marmoset W0 49, W2 51; Macaque-Marmoset W0 48, W2 49; S Human-Macaque 0.673 to 0.496; Human-Marmoset 0.646… |
| DECL:25.1 | the deposit, in the same words as MS:234.9 | as MS:234.9 | as MS:234.9 | as MS:234.9 |
| S2:9.3 | the tracked gene-length table | S2:9.3: median genomic span 334,401 bp against 11,898 bp; median transcript length 4,392 bp against 994 bp | not read here: the medians are over gene sets and would be a computation | the same file, byte for byte |
| S2:9.4 | the tracked gene-length table, as S2:9.3 | S2:9.4: "the two multipliers above" (about 28-fold and about 4.4-fold in S2:9.3); the 44-fold of an earlier analysis "is not reproduced from the tracked table" | not read here: as S2:9.3 | the same file, byte for byte |
| S2:15.1 | the deposited statistics (a test that they do not allow) | no value printed | no value | no value |
| S2:17.1 | layer2_length_regression*.json and gene_lengths.csv, named as sources "basal-ga… | S2:13.7: pooled Spearman rho about 0.41 for canonical transcript length and about 0.58 for genomic span, about 0.19 under per-gene standardization | unscaled: transcript 0.341/0.332/0.346, span 0.445/0.426/0.453; standardized: transcript 0.243/0.237/0.261 (pairs Human-Macaque/Human-Marmoset/Macaque-Marmoset) | unscaled: transcript 0.413/0.399/0.408, span 0.584/0.564/0.563; standardized: transcript 0.189/0.164/0.153 |

Wherever the two files hold different values, the revised paper prints the value of the recomputed file. The two files agree in the row of MS:190.1 and in the human-mouse values of the row of MS:188.7 (`l2resid_results_Human_Mouse.json` was copied into the mirror, not recomputed). The CSV names the files of both sides. The recomputed files are tracked nowhere; the tracked record of their values is `analysis/redteam/revision/rv6_bg_quoted_numbers.json` (500,781 B), whose table holds, for 41 statements, the value as distributed, on the mirror of Gate 3 and on the recovered counts.

**The vendored copies and the validation script.** `docs/submission/plosone/figures/bg_results/` holds 11 files (123,431 B), tracked since before `4b2d14b`; each is byte-identical to the as-submitted file of the repository and differs from the recomputed one. `reproduce/validate.py` has 232 checks over 42 files; **26 of the checks read 6 of the vendored files**. In 15 of the 26 the recomputed file holds the same value. In **11** it holds another, and in **8** of those the recomputed value would not meet the condition of the check as it is written (the condition is applied as `run_checks()` applies it, `reproduce/validate.py` lines 2347 to 2356; the script itself was not run on other files):

| validate.py line | Check | Condition | Vendored file (as submitted) | Recomputed file | Condition met by the recomputed value |
| ---: | --- | --- | ---: | ---: | --- |
| 407 | BG Human-Macaque: post-rotation compression (k=5, W2) | below 1.0 | 0.6283 | 0.6823 | yes |
| 421 | BG Human-Macaque: identity-marker driver count (W2) | 18 exactly | 18 | 11 | no |
| 443 | BG Human-Macaque (M. mulatta restricted): identity-marker driver count (W2) | 25 exactly | 25 | 24 | no |
| 461 | BG Macaque-Marmoset (M. mulatta restricted): identity-marker driver count (W2) | 8 exactly | 8 | 10 | no |
| 479 | BG Human-Marmoset: post-rotation compression (k=5, W2) | below 1.0 | 0.5936 | 0.5774 | yes |
| 493 | BG Human-Marmoset: identity-marker driver count (W2) | 7 exactly | 7 | 9 | no |
| 509 | BG Macaque-Marmoset: post-rotation compression (k=5, W2) | below 1.0 | 0.7039 | 0.6899 | yes |
| 523 | BG Macaque-Marmoset: identity-marker driver count (W2) | 5 exactly | 5 | 8 | no |
| 1591 | Ontology restriction: restricted margin wider than full-set margin | 34 exactly | 34 | 17 | no |
| 1600 | Ontology restriction: k=1 direction, non-corroborated higher | 11 exactly | 11 | 3 | no |
| 1609 | Ontology restriction: k=5 direction, corroborated higher | 11 exactly | 11 | 7 | no |

So "232 of 232" at the tip says that the tracked files hold the values of the paper as submitted. On the 8 checks marked "no" in the last column, the value checked is not the one the revised paper prints: the five driver counts are 11, 9 and 8 in MS:186.8 and 24 and 10 in MS:186.9, and the three counts of the ontology restriction are "17 of those 36 cells" and "7 of 12 combinations at k = 5 and 9 of 12 at k = 1" in section 13 of the revised S1 Text (lines 106 and 108; 9 of 12 with the corroborated types higher is 3 of 12 with the others higher).

### C4. How a reader would repeat the recomputation

From the scripts and the logs; nothing was run. Steps 3 and 4 run scripts of the repository, unchanged; the scripts of steps 1, 2, 5 and 6 exist only in this clone.

1. **Recover the counts** (only in this clone). `analysis/redteam/revision/rv5_bg_counts_recovery.py`, seven stages chosen by its first argument (line 831): `provenance` (line 137), `recover` (line 267), `verify` (line 366), `gate` (line 445), `mirror` (line 652), `pbcheck` (line 752), `collect` (line 794). It reads the distributed matrix in place in the repository and writes `data/revision/rv5/aligned_counts_20250630.h5ad` (14,117,004,666 B). `analysis/redteam/revision/rv5_bg_counts_recovery.py:13-17` "recover one streaming pass. Per nucleus: w = 2^x - 1; the two lowest distinct stored values are taken as counts 1 and 2 and give a (the root of ln(1 + 2a) / ln(1 + a) = w2 / w1) and S = w1 / ln(1 + a); k = expm1(w / S) / a for every stored value; counts = round(k). Writes the counts file (data/revision/rv5/aligned_counts_20250630.h5ad: X integer, same rows, columns and sparsity structure; obs gains the per-nucleus total count and genes detected) and per-nucleus statistics."
2. **Lay out the mirror** (only in this clone). Stage `mirror` of the same script: `analysis/redteam/revision/rv5_bg_counts_recovery.py:23-27` "mirror log1p CP10K of the counts, built with scanpy's normalize_total(target_sum=10_000) and log1p, the calls the primary pipeline makes (scripts/08_scaled_procrustes.py, lines 196 to 199), written in the mirror layout of Gate 3's R3 (analysis/redteam/gate3/r3_transform_policy.py: byte-identical copies of the deposit's analysis/bg/*.py, the deposit's file names, hmba_meta symlinked), with the per-(donor, group) sums in the deposit's pseudobulk schema." The layout is written by its `build_tree()` (line 631), which repeats `build()` of `analysis/redteam/gate3/r3_transform_policy.py` (line 60): copies of the scripts of `analysis/bg/` with their hashes compared, copies of three inputs (`gene_lengths.csv`, `l2resid_results_Human_Mouse.json`, `primary_human_macaque_ranking.csv`), and `analysis/hmba_meta` as a link to the folder of the repository.
3. **Run the scripts of the repository in the mirror** (scripts of the repository, unchanged). `analysis/redteam/revision/rv6_bg_quoted_numbers.py`, stage `run`: `analysis/redteam/revision/rv6_bg_quoted_numbers.py:6-9` "Nothing is re-implemented. The R3 driver (analysis/redteam/gate3/r3_transform_policy.py) is imported unchanged and three of its module variables are pointed at new locations: M1 (the mirror the deposit's scripts run in), LOGS and ROOT. Its run_log1p() then runs the deposit's own scripts, byte-identical copies, in the same order and with the same arguments as in Gate 3. Its collector functions build the three columns:" `run_log1p()` is at line 177 of `analysis/redteam/gate3/r3_transform_policy.py` and names 12 of the 16 scripts of `analysis/bg/`. All 16 scripts in the mirror are byte-identical to the tracked ones (md5). The record of the run has 26 steps, 24 in the mirror and 2 in a second mirror on the matrix as distributed (`analysis/redteam/revision/rv6_bg_quoted_numbers.py:14-16` "One addition: the deposit does not hold the output of block1_w1a.py (the Layer 1 half of item 17; Gate 3 quoted the paper for that cell). It is computed here on the matrix as distributed, in a second mirror whose data files are symlinks to the deposit's (r3's build(..., "log2")), together with gate1_layer1.py as a check of the […]"):

| Step | Seconds |
| --- | ---: |
| analyze_Human_Macaque | 1 |
| analyze_Human_Marmoset | 1 |
| analyze_Macaque_Marmoset | 1 |
| analyze_mulatta_Human_Macaque | 1 |
| analyze_mulatta_Macaque_Marmoset | 1 |
| block1_w1a | 5 |
| cov_Human_Macaque | 340 |
| cov_Human_Marmoset | 319 |
| cov_Macaque_Marmoset | 221 |
| cov_mulatta_Human_Macaque | 331 |
| cov_mulatta_Macaque_Marmoset | 204 |
| gate1_layer1 | 12 |
| l2resid_analyze_Human_Macaque | 6 |
| l2resid_analyze_Human_Marmoset | 6 |
| l2resid_analyze_Macaque_Marmoset | 6 |
| l2resid_assemble | 0 |
| l2resid_stream_Human_Macaque | 179 |
| l2resid_stream_Human_Marmoset | 160 |
| l2resid_stream_Macaque_Marmoset | 95 |
| lenreg_Human_Macaque | 2 |
| lenreg_Human_Marmoset | 2 |
| lenreg_Macaque_Marmoset | 2 |
| lowN | 1 |
| ontology_restriction | 2 |
| (as distributed) block1_w1a | 4 |
| (as distributed) gate1_layer1 | 12 |

4. **The restricted run** (scripts of the repository, unchanged) is inside step 3: `layer2_covariance_donorsubset.py` and `layer2_analyze_donorsubset.py`, started with three environment variables (`analysis/redteam/gate3/r3_transform_policy.py:186` "env={"BG_RESTRICT_SPECIES": "Macaque", "BG_RESTRICT_DONORS": MULATTA, "BG_OUT": out})"), the donors being `analysis/redteam/gate3/r3_transform_policy.py:42` "MULATTA = "Q19.26.010,QM21.26.001,QM21.26.003,QM23.50.001,QM23.50.002,QM23.50.003" # results_mulatta/l2_restricted.log"
5. **The harmonized-design concordances, RV7** (only in this clone). `analysis/redteam/revision/rv7_bg_harmonized_concordance.py`: `analysis/redteam/revision/rv7_bg_harmonized_concordance.py:3-6` "PLAN.md (brief 4 block, commit 11b1ca7): recompute Gate 2's G2 and C3 for the designs that use the basal-ganglia atlas, with centroids built from the RV5 log1p CP10K mirror; everything else as registered; Gate 2 values and new values side by side, per measure, unadjusted and adjusted. Before that, establish by content what transform the cortex series (Jorstad) values are in. If they are not log1p CP10K of counts they are not recomputed […]" It reads `data/revision/rv5/pseudobulk_counts_log1p.npz` (180,424,226 B, git-ignored).
6. **Collect** (only in this clone). `analysis/redteam/revision/rv6_bg_quoted_numbers.py`, stage `collect`, writes `rv6_bg_quoted_numbers.json`.

The 4 scripts of `analysis/bg/` that step 3 does not start: `bg_common.py`, a module that 6 of the others import; `build_pseudobulk.py`, which stage `pbcheck` of step 1 runs once on the matrix of the mirror (`analysis/redteam/revision/rv5_bg_counts_recovery.py:28-29` "pbcheck an addition; no gate reads it. The deposit's own build_pseudobulk.py (a byte-identical copy) is run on the mirror's h5ad and its sums are compared with the mirror's."); `l2resid_humanmouse.py`, whose output file was copied and not regenerated (`bg README.md:216-219` "- **'l2resid_humanmouse.py' cannot run from a clone.** It is the human-mouse arm of the residualization analysis and reads the primary CellWarp repository and per-cell scaled h5ads held outside this deposit and gitignored upstream. It requires 'CELLWARP_REPO' and 'CELLWARP_SCALED_REPO' to point at […]"); and `test_resid_algebra.py`.

**Run time and memory, as the logs record them.**

- Step 1: the table under this line is `analysis/redteam/revision/RESULTS_brief4.md` lines 215 to 223, as they stand. `analysis/redteam/revision/RESULTS_brief4.md:225-226` "The five stages before the amendment took 13 min 43 s end to end. macOS's separate "peak memory footprint" figure was 12.0 GB for the recovery pass and 11.7 GB for the mirror."

| Stage | When | Wall time | Maximum resident set size |
|---|---|---:|---:|
| provenance (two hashes of 15.8 GB) | before the amendment | 22.8 s | 0.14 GiB |
| recover (the streaming pass) | before | 382.2 s | 7.40 GiB |
| gate, registered conditions | before | 13.3 s | 2.53 GiB |
| mirror | before | 258.9 s | 6.86 GiB |
| build check | before | 144.9 s | 6.86 GiB |
| verify (full read-back) | after | 147.6 s | 9.04 GiB |
| gate, rerun with the amended conditions | after | 16.0 s | 1.90 GiB |

- Step 3: `analysis/redteam/revision/RESULTS_brief4.md:272-273` "- **All 26 steps exited 0.** 31 min 53 s in all (the five covariance passes take 204 to 340 s each). Largest resident memory of any step: 7.3 GiB." The record of the run gives 1912.5 s for 26 steps, a largest resident size of 7.34 GiB and OMP threads "4 (set by the R3 driver)".
- Step 5: `analysis/redteam/revision/RESULTS_brief4.md:459-460` "Script 'rv7_bg_harmonized_concordance.py', output 'rv7_bg_harmonized_concordance.json'. Run time 27 s, maximum resident memory 8.5 GiB."
- Memory is recorded per stage for step 1 and as one largest figure for step 3; no log gives it per step of step 3 or for the restricted run alone.

**How each script of the repository finds its input matrix.** A fixed path is a path built from the location of the script (`B`, the root of the deposit, is taken from `__file__`).

| Script of `analysis/bg/` | How it finds its input | File, line and text |
| --- | --- | --- |
| bg_common.py | does not read the matrix: a module of helpers that 6 of the scripts import; it loads the file whose path the caller passes | `bg_common.py:32` `d = np.load(path, allow_pickle=True)` |
| block1_w1a.py | does not read the matrix; fixed paths to stored files | `block1_w1a.py:41` `PB = BG / "analysis/hmba_data/pseudobulk_recon.npz"` |
| build_pseudobulk.py | reads the matrix, by a fixed path | `build_pseudobulk.py:29` `H5 = B / "analysis/hmba_data/aligned_log2_20250630.h5ad"` |
| gate1_layer1.py | does not read the matrix; an argument may replace the default path of the stored file | `gate1_layer1.py:107` `pb_path = sys.argv[1] if len(sys.argv) > 1 else str(B / "analysis/hmba_data/pseudobulk.npz")` |
| l2resid_analyze.py | does not read the matrix; an argument names the pair | `l2resid_analyze.py:154` `pair = bg.parse_pair(sys.argv)      # rejects an unrecognised pair, never defaults` |
| l2resid_assemble.py | does not read the matrix; fixed paths to stored files | `l2resid_assemble.py:19` `RES = HERE / "results"` |
| l2resid_humanmouse.py | does not read the matrix; environment variables CELLWARP_REPO, CELLWARP_SCALED_REPO | `l2resid_humanmouse.py:45` `value = os.environ.get(var)`; `l2resid_humanmouse.py:55` `REPO = _external_root("CELLWARP_REPO", "the primary CellWarp repository")` |
| l2resid_stream.py | reads the matrix, by a fixed path; an argument names the pair | `l2resid_stream.py:45` `H5 = B / "analysis/hmba_data/aligned_log2_20250630.h5ad"`; `l2resid_stream.py:53` `PAIR = bg.parse_pair(sys.argv)          # rejects an unrecognised pair, never defaults` |
| layer2_analyze.py | does not read the matrix; an argument may replace the default path of the stored file | `layer2_analyze.py:26` `STATS = Path(sys.argv[1]) if len(sys.argv) > 1 else B / "analysis/hmba_data/layer2_stats.npz"` |
| layer2_analyze_donorsubset.py | does not read the matrix; an argument may replace the default path of the stored file; environment variable BG_RES | `layer2_analyze_donorsubset.py:32` `STATS = Path(sys.argv[1]) if len(sys.argv) > 1 else B / "analysis/hmba_data/layer2_stats.npz"`; `layer2_analyze_donorsubset.py:34` `RES = Path(os.environ.get("BG_RES", str(HERE / "results_mulatta"))); RES.mkdir(parents=True, exist_ok=True)`; `layer2_analyze_donorsubset.py:35` `_LOADDIR = Path(os.environ.get("BG_RES", str(HERE / "results_mulatta")))` |
| layer2_covariance.py | reads the matrix, by a fixed path; an argument names the pair | `layer2_covariance.py:39` `H5 = B / "analysis/hmba_data/aligned_log2_20250630.h5ad"`; `layer2_covariance.py:43` `PAIR = bg.parse_pair(sys.argv)          # rejects an unrecognised pair, never defaults` |
| layer2_covariance_donorsubset.py | reads the matrix, by a fixed path; an argument names the pair; environment variables BG_OUT, BG_RESTRICT_DONORS, BG_RESTRICT_SPECIES, none of them the path of the matrix | `layer2_covariance_donorsubset.py:52` `H5 = B / "analysis/hmba_data/aligned_log2_20250630.h5ad"`; `layer2_covariance_donorsubset.py:56` `PAIR = bg.parse_pair(sys.argv)          # rejects an unrecognised pair, never defaults`; `layer2_covariance_donorsubset.py:48` `_rd = os.environ.get("BG_RESTRICT_DONORS", "").strip()`; `layer2_covariance_donorsubset.py:50` `RESTRICT_SPECIES = os.environ.get("BG_RESTRICT_SPECIES", "").strip() or None`; `layer2_covariance_donorsubset.py:51` `OUT_OVERRIDE = os.environ.get("BG_OUT", "").strip() or None` |
| layer2_length_regression.py | does not read the matrix; an argument may replace the default path of the stored file | `layer2_length_regression.py:27` `LOAD = Path(sys.argv[1]) if len(sys.argv) > 1 else B / "analysis/hmba_data/layer2_cpc1_loadings_Human_Macaque.npz"` |
| layer2_lowN_robustness.py | does not read the matrix; fixed paths to stored files | `layer2_lowN_robustness.py:7` `STATS = {"Human_Macaque":"analysis/hmba_data/layer2_stats.npz",` |
| ontology_restriction.py | does not read the matrix; fixed paths to stored files | `ontology_restriction.py:55` `DATA = B / "analysis/hmba_data"` |
| test_resid_algebra.py | does not read the matrix; opens no file |  |

4 of the 16 scripts read the matrix: `build_pseudobulk.py`, `l2resid_stream.py`, `layer2_covariance.py`, `layer2_covariance_donorsubset.py`. Each names it by one fixed path, `analysis/hmba_data/aligned_log2_20250630.h5ad` under the root of the deposit; none takes the path of the matrix as an argument or from the environment. That is why the recomputation placed its own matrix under that name in a mirror, where copies of the scripts find it, instead of passing a path. The other 12 scripts read stored statistics and results.

### C5. What a second version of the record would have to hold (a list)

**Group 1. In the repository and still right: 37 files, 34,292,740 B.** Unchanged by the recomputation.

- The 16 scripts of `analysis/bg/` (135,116 B). The recomputation ran byte-identical copies.
- The 15 files of `analysis/hmba_meta/` (33,485,064 B), which the mirror reads in place.
- `analysis/bg/results/gene_lengths.csv` and `analysis/bg/results/l2resid_results_Human_Mouse.json`: inputs, byte-identical in the mirror.
- `analysis/results/primary_human_macaque_ranking.csv`: byte-identical in the mirror, **with a caution**. It is a fixture that holds the ranking as submitted (`bg README.md:236-238` "'analysis/results/primary_human_macaque_ranking.csv' - the Human-Macaque per-type divergence ranking on this atlas: 55 rows of cell type, residual magnitude and rank, most divergent 'SN SOX6 Dopa' at 239.76."). In `gate1_recon_results.json` of the repository the key `ranking_spearman_vs_primary` is 1.0000; in the recomputed file it is 0.5445.
- `.gitignore`, `LICENSE`, `requirements.txt`: not touched by the recomputation. The pin of `requirements.txt` is in C2. Apart from the revision, the documents of the record give two numbers for its `.npz` archives: six in `bg LICENSE:27` "* the six .npz archives listed in DEPOSIT_DATA_MANIFEST.md, and everything" and in `bg README.md:267-268` "the six '.npz' archives"; eight in `bg DEPOSIT_DATA_MANIFEST.md:3` "This deposit tracks eight binary archives that its own '.gitignore' would otherwise exclude." and in `bg README.md:294` "the eight tracked '.npz' archives". 8 `.npz` files are tracked, 5 under `analysis/hmba_data/` and 3 under `analysis/bg/results/`.

**Group 2. In the repository and superseded: 45 files, 96,323,704 B.**

- 36 result and statistic files that differ in the recomputed tree (96,272,308 B as submitted, 107,751,530 B recomputed): 25 of `analysis/bg/results/`; 6 of `analysis/bg/results_mulatta/`; 5 of `analysis/hmba_data/`. 8 of them are the `.npz` archives. They are marked "differs" in Appendix C.
- 7 logs (25,205 B; 4 of `analysis/bg/results/`; 3 of `analysis/bg/results_mulatta/`), as-run transcripts of the runs on the matrix as distributed. The logs of the recomputation are tracked in this clone, `analysis/redteam/revision/rv6_logs/` (27 files).
- `DEPOSIT_DATA_MANIFEST.md` (8,989 B): it records byte counts and md5 of the 8 archives, all of which differ.
- `README.md` (17,202 B), in these statements:
  - `bg README.md:3-5` "This deposit is the independent primate replication of the CellWarp two-layer decomposition reported as Fig 2 of "Conserved geometry of cell-type identity across mammals, and a resolution limit on per-type divergence". […]" — the title as submitted.
  - `bg README.md:65-68` "Nineteen files under 'analysis/bg/results/', each **byte-identical** to the copy tracked here." — a statement about the files as submitted; 19 of the 19 files that lines 70 to 83 list differ in the recomputed tree.
  - `bg README.md:70-74` "These are the Fig 2 source numbers." — said of the three `layer2_results_*.json`; Fig 2 of the revised paper is drawn from the recomputed values (`docs/submission/plosone/revision/figures/src/build_fig2c_bg.py:12-16` "2. The values are those on the recovered counts (brief 9): for each pair and each weighting, S at k = 5 before and after rotation and the two null means are read from analysis/redteam/revision/rv6_bg_quoted_numbers.json, s14_rows.recovered_counts (rows T99 to T101; grid T102). The source read the vendored bg_results/layer2_resu […]").
  - `bg README.md:85-86` "It also reproduces the **identity-marker fractions quoted in the paper**: 18/55 for Human-Macaque, 7/52 for Human-Marmoset, 5/52 for Macaque-Marmoset." — the revised paper prints "11 of 55, 9 of 52 and 8 of 52" (MS:186.8).
  - `bg README.md:160-164` "**This path is documented, not demonstrated.** Everything in the no-download section above was executed and verified; the commands below were not, because running them requires the atlas. Their argument handling is validated and the dependency resolve is checked, but the numbers they would produce are the ones already deposited." — brief 4 ran scripts of this path in the mirror, on its own matrix (C4).
  - `bg README.md:173` "Place it at 'analysis/hmba_data/aligned_log2_20250630.h5ad', then:" — the matrix the revised paper computes from is not the distributed file.
  - `bg README.md:240-243` "It is a regression fixture: 'gate1_layer1.py' rebuilds the same ranking from the atlas and Spearman-correlates the two on 'cell_type', recording 'ranking_spearman_vs_primary', currently 1.0 across all 55 types." — recomputed, the Spearman against this fixture is 0.5445.
  - `bg README.md:288-292` "This is what the paper's Macaca pooling sensitivity rests on: the macaque arm of this atlas pools two *Macaca* species at genus level, and restricting it to the six *M. mulatta* donors reproduces the compression at every k under both weightings, with one type dropping below the 100-cell threshold and the retained dimension falling by one in each pair." — the revised paper says "the retained subspace dimension falls by one in the Macaque–Marmoset pair only" (MS:186.9).

**Group 3. In this clone and not in the repository.**

- (a) The recomputed results, git-ignored, in the mirror: **39 files, 107,761,864 B**. 36 are the counterparts of the superseded result files of group 2; 3 are new (`block1_w1a_results.json` 6,589 B, `w1a_ranking_restricted_mulatta.csv` 1,855 B, `w1a_ranking_unrestricted.csv` 1,890 B).
- (b) Tracked here, the scripts and records that the recomputation of the results of the record needs: **33 files, 897,848 B**: `rv5_bg_counts_recovery.py` 54,432 B, `rv5_bg_counts_recovery.json` 60,384 B, `rv6_bg_quoted_numbers.py` 37,661 B, `rv6_bg_quoted_numbers.json` 500,781 B, `r3_transform_policy.py` 19,084 B, `r3_transform_policy.json` 168,122 B; and the 27 logs of `rv6_logs/` (57,384 B). S13 Table cites `rv6_bg_quoted_numbers.json` in 9 rows and `rv5_bg_counts_recovery.json` in 1.
- (c) Tracked here, further analyses of the revised paper on the recovered counts of this atlas: 6 files, 1,946,634 B: `rv7_bg_harmonized_concordance.py` 15,661 B, `rv7_bg_harmonized_concordance.json` 247,777 B, `rv15_layer2_bg_sensitivity.py` 50,323 B, `rv15_layer2_bg_sensitivity.json` 1,576,437 B, `l5c_loading_length_definition.py` 11,362 B, `l5c_loading_length_definition.json` 45,074 B. S13 Table cites `rv7_bg_harmonized_concordance.json` in 19 rows, `rv15_layer2_bg_sensitivity.json` in 10 rows and `l5c_loading_length_definition.json` in no row.
- (d) On disk and git-ignored, the matrices: the recovered counts, `data/revision/rv5/aligned_counts_20250630.h5ad`, 14,117,004,666 B; the matrix of the mirror under the file name of the repository, 21,157,363,403 B; and run-time files of the mirror that the repository also leaves out (5 loading archives, 79,596,040 B; `pseudobulk.npz` and `pseudobulk_recon.npz`, 91,154,362 B each).

### C6. Numbers of the list of step 5

| Group | Files | Bytes |
| --- | ---: | ---: |
| 1. In the repository and still right | 37 | 34,292,740 |
| 2. In the repository and superseded | 45 | 96,323,704 |
| Groups 1 and 2: the first version (its archive has 82 entries) | 82 | 130,616,444 |
| 3a. Recomputed results, in this clone, git-ignored | 39 | 107,761,864 |
| 3b. Scripts, records and logs of the recomputation, tracked in this clone | 33 | 897,848 |
| 3c. Further analyses on the recovered counts, tracked in this clone | 6 | 1,946,634 |
| 3d. The two matrices, git-ignored | 2 | 35,274,368,069 |

The whole list without the two matrices comes to 160 files and 241,222,790 B. Groups 1, 3a and 3b together, that is the record with the superseded files replaced and the scripts of the recomputation added, are 109 files and 142,952,452 B. Which of the groups a second version holds, and whether the superseded files stay beside the recomputed ones, is for brief 11 (last section).

## Part D. The public step

### D1. Remote, branches, tags

- `git remote -v`: `origin https://github.com/sriramdevadas/cellwarp.git (fetch)`; `origin https://github.com/sriramdevadas/cellwarp.git (push)`.
- Local branches: `main` `adc9e09` (2026-08-26); `plosone-revision` `7f52190` (2026-11-22); `redteam-gate1` `b3f67d9` (2026-09-18); `redteam-gate2` `b8a3ccb` (2026-09-18); `redteam-gate3` `d0636e8` (2026-09-19). All 4 other branches are ancestors of `plosone-revision`.
- Remote-tracking branches: `origin/main` `adc9e09` (2026-08-26); `origin/plosone` `adc9e09` (2026-08-26). **They are as of the day this clone was made.** There is no `.git/FETCH_HEAD`, and the only entry of the reflog of `origin/HEAD` is "clone: from https://github.com/sriramdevadas/cellwarp.git"; the first commit made in this clone is of 18 September 2026. Nothing has been fetched since; what the remote holds today was not looked up.
- `plosone-revision` is **117 commits ahead of and 0 behind** `origin/main`, and the same against `origin/plosone` (117 and 0). The range has 0 merge commits; its first commit is `a00f887 2026-09-18 13:30:42 -0400 redteam: pre-specified Gate 1 plan`.
- Local tags: `pcompbiol-submission-2026-06` -> `4fca942` (tagged 2026-07-14); `zenodo-v2-2026-08` -> `5e77414` (tagged 2026-08-25); `zenodo-v3-2026-08` -> `98e67a7` (tagged 2026-08-25). All are annotated tags.
- **No tag marks `4b2d14b`** (`4b2d14b 2026-08-25 10:59:59 -0400 The abstract states the practice it contradicts, and states it in the first…`). It is an ancestor of `origin/main` and of every local branch.

### D2. What a push of `plosone-revision` would add

- **117 commits**, 525 trees, **654 blobs**. The blobs are 79,786,345 B uncompressed (79.8 MB) and 40,160,498 B as git stores them now.
- Against `origin/main` the tip **adds 502 files**, modifies 0 and deletes 0. The 654 blobs cover 490 distinct paths; 109 paths have more than one version in the range, so the push carries earlier versions of files as well as the files of the tip.
- The 502 added files are 490 distinct new blobs at the tip, one for each of the 490 paths: 1 of the files holds the same bytes as another added file, and 11 hold bytes that are already in the history of `origin/main`.

| Bytes | Path of the ten largest new blobs |
| ---: | --- |
| 4,447,708 | analysis/redteam/revision/rv9_hca_centroids_corrected.csv |
| 4,406,619 | analysis/redteam/gate2/g1_benchmark_transfer.json |
| 3,241,651 | analysis/redteam/revision/rv10_pan_census_centroids_human_corrected.csv |
| 3,225,868 | analysis/redteam/revision/rv10_pan_census_centroids_mouse_corrected.csv |
| 2,607,876 | analysis/redteam/gate1/followup/v4_plant_mechanics.json |
| 2,297,947 | analysis/redteam/revision/rv11_mouse_lemur_centroids_corrected.csv |
| 2,021,798 | docs/submission/plosone/revision/figures/out/Fig5.tif |
| 1,920,582 | docs/submission/plosone/revision/figures/out/Fig5.tif |
| 1,849,441 | docs/submission/plosone/revision/tables/table_values.json |
| 1,821,146 | docs/submission/plosone/revision/tables/table_values.json |

(`Fig5.tif` and `table_values.json` each appear twice: two versions of the same path.)

Seen while listing, and not asked: **52 tracked files hold the absolute path of the home folder of this machine** (`/Users/` followed by the account name): 40 `.log`, 10 `.json`, 1 `.py`, 1 `.txt`. None of them is in `origin/main` as last fetched; all would be new to the remote. The files other than logs and result files are `analysis/redteam/revision/l4_check_draft_citations.py` and `docs/submission/plosone/revision/review/build_manuscript_docx_review.report.txt`. The command log of this lookup does not hold that path; 1 line of it holds the account name, in the name of the folder of the session transcript. A push makes these paths public.

**What the history holds on the order of plans and results.** MS:218.4 says of the analyses added after submission that "each plan, with the rule for reading its result, is a commit of its own that precedes the commit of the corresponding script and result". In the 117 commits of the range, 24 change a `PLAN.md`. 17 of them, dated 19 November 2026 to 22 November 2026, change `analysis/redteam/revision/PLAN.md` and nothing else. The other 7, all of 18 September 2026, change the plan of a gate together with other files:

| Commit | Subject | Files changed | By extension |
| --- | --- | ---: | --- |
| `a00f887` | redteam: pre-specified Gate 1 plan | 5 | 2 .md, 3 .py |
| `79084d3` | redteam: pre-specified Gate 1 follow-up | 3 | 2 .md, 1 .py |
| `475e827` | redteam: pre-specified Gate 2 plan | 24 | 1 .csv, 13 .gz, 4 .json, 2 .md, 4 .py |
| `e55a3dc` | redteam: Gate 2 Step 0 amendments | 7 | 2 .json, 2 .md, 2 .py, 1 .sh |
| `68594c4` | redteam: pre-specified Gate 2 part 2 | 2 | 2 .md |
| `fc3c129` | redteam: pre-specified Gate 3 plan | 17 | 3 .csv, 6 .json, 2 .md, 6 .py |
| `b1ef4da` | redteam: Gate 3 Step 0 amendments | 4 | 1 .json, 2 .md, 1 .py |

Whether the sentence holds for the three gates as worded is not for this lookup to judge. MS:218.2 says of the plans written before submission that the history "was collapsed before deposition": the history of this clone has 1 root commit, `7ff03f8` of 17 June 2026.

### D3. The workflows

`.github/workflows/gates.yml` (76 lines):

- Branches: `.github/workflows/gates.yml:31-35` "on: push: branches: [main, plosone] pull_request: workflow_dispatch:" So it runs on a push to `main` or `plosone`, on any pull request, and by hand. **A push of `plosone-revision` under its own name does not match.**
- Gates: one job (`.github/workflows/gates.yml:38-39` "gates: name: four gates on a clean install of .[dev]"), which installs the package with its `dev` extra (`.github/workflows/gates.yml:52` "pip install -e ".[dev]"") and then runs four steps, each of which calls `scripts/run-gates.sh` with the number of a gate: `.github/workflows/gates.yml:62-64` "- name: Gate 1 -- reproduce/validate.py if: ${{ !cancelled() && steps.install.outcome == 'success' }} run: sh scripts/run-gates.sh 1"; `.github/workflows/gates.yml:66-68` "- name: Gate 2 -- pytest if: ${{ !cancelled() && steps.install.outcome == 'success' }} run: sh scripts/run-gates.sh 2"; `.github/workflows/gates.yml:70-72` "- name: Gate 3 -- submission packet --verify if: ${{ !cancelled() && steps.install.outcome == 'success' }} run: sh scripts/run-gates.sh 3"; `.github/workflows/gates.yml:74-76` "- name: Gate 4 -- manuscript md5 pin if: ${{ !cancelled() && steps.install.outcome == 'success' }} run: sh scripts/run-gates.sh 4".
- What the four gates run: `scripts/run-gates.sh:48-51` "gate_1() { "$PY" reproduce/validate.py; } gate_2() { "$PY" -m pytest -q; } gate_3() { "$PY" scripts/build_submission_packet.py --verify; } gate_4() { md5sum -c reproduce/MANUSCRIPT_MD5; }"
- Gates 1 and 2 are the two checks of this lookup. Gates 3 and 4 were not run here. Gate 4 checks the md5 of `docs/submission/plosone/manuscript_combined.txt`, `docs/submission/plosone/S1_Text.txt` and `docs/submission/plosone/S2_Text.txt`, the texts as submitted. `scripts/build_submission_packet.py`, which Gate 3 runs, names no file of the review copy ("plosone/revision" stands in none of its 260 lines).

A second workflow, `.github/workflows/readme-install.yml` (131 lines), runs on a push that changes one of 6 paths (`README.md`, `reproduce/README.md`, `pyproject.toml`, `scripts/run-gates.sh`, `scripts/check_doc_links.py`, `.github/workflows/readme-install.yml`), on any pull request, and by hand. None of them differs between `origin/main` and the tip.

## Items not settled

1. Which files "per-donor aggregate files" means in MS:234.8 and DECL:30.1: the four of cap 10000 (54,770,068 B) or all 14 of the folder (293,866,798 B). The author would settle it.
2. Whether a record must hold the transcription-factor census file. The sentences claim its checksum only. The terms of the source would settle it, and no document of the repository states them.
3. Which document MS:364.4 means by "documented in the code repository". The author would settle it.
4. Which record "the deposit", "deposited" and "shipped" mean in 13 sentences (MS:194.10, MS:194.11, MS:234.6, MS:373.1, MS:373.4, MS:379.1, S1:25.2, S1:25.6, S1:33.3, S1:52.7, S1:86.4, S1:100.5, S2:15.3). Both rules take the files, so no listing depends on it.
5. What the remote holds today: its branches, whether the three tags are there, whether `plosone` still equals `main`. A fetch or `git ls-remote` would settle it; rule 4 excludes both.
6. What the three Zenodo records show today (titles, versions, related identifiers), against what the manifest says of them. Reading the records would settle it; no network.
7. Whether any build of the review copy reads a file by a name it computes. The static reading found none beyond the aggregates; a run of the builds would settle it.
8. The licence or terms of the cortex series, the transcription-factor census, CellMarker, the Single Cell Portal labels and the BioMart tables, and whether any of them reaches derived results. `DATA_SOURCES.md` states none. The pages of the sources would settle it.
9. Which of the files of B5 a licence of the source reaches. The listing is by a stated rule (the producing script names the data files of the source); it does not decide what counts as derived.
10. Whether MS:218.4 holds for the three gates as worded: their plan commits carry other files beside the plan (D2). The adviser would settle the reading.
11. Memory of each step of the recomputation and of the restricted run alone: the logs give one largest figure for the 26 steps.
12. What the 9 S13 rows with an empty source cell (T03, T04, T09, T10, T18, T62, T63, T64, T65) should cite, if anything.

## Choices that brief 11 will have to make

Each item names a place where more than one way is open, and what each way would touch. Nothing is chosen here.

1. **The revised figures and tables and the outputs record.** The DATA rule takes nothing under `docs/submission/plosone/revision/` (137 files; figures in `figures/out/`, tables in `tables/`).
   - Leave the rule as it is: they are in the CODE record only. Touches nothing.
   - Widen the DATA rule to folders of the review copy: touches `DEPOSIT_MANIFEST.md` lines 63 to 69 and 179, its counts, and the description of the record.
   - Place the revised figures and tables under `figures/` and `output/`: touches tracked files, `reproduce/figure_script_map.md`, and whatever Gate 3 verifies.
2. **The per-donor aggregates.** MS:234.8 and DECL:30.1 place them in the outputs deposit; they are ignored, absent from this clone, and `analysis/conserved_contribution/.gitignore` line 2 says "Not deposited."
   - Track the four files of cap 10000 (54,770,068 B): touches that `.gitignore` (lines 2, 5, 6) and both listings; the files would come from `~/cellwarp` or from a rerun of `pull_aggregate.py`.
   - Track all 14 (293,866,798 B): the same, larger.
   - Put them into the outputs archive without tracking them: the archive is then no longer a selection from `git ls-files`, and this line of the manifest no longer holds: `DEPOSIT_MANIFEST.md:30` "- The CODE record is a superset of the DATA record; the DATA record re-publishes the orig […]"
   - Leave them out: the two sentences then say more than the record holds.
3. **The four untracked result files.** 3 have tracked copies of the same bytes under `analysis/redteam/revision/rv23_*`; the fourth is held as a key of `rv22_tf_census_nulls.json`.
   - Track them where the scripts write them: four files, 60,568 B; 3 then exist twice in both records.
   - Rely on the tracked copies: nothing changes in the tree; the files are in the outputs record under other names, and one of them only as part of another file.
4. **What the second version of the basal-ganglia record holds.** C5 lists the groups.
   - Replace the superseded results by the recomputed ones, or keep both side by side: 39 files, 107,761,864 B, to be written into that repository, which this lookup may not do.
   - The scripts that exist only in this clone (recovery, mirror layout, collection): copy them into the repository, or leave them in the code record and say so. MS:186.10 says of the restricted run that its "producers and outputs are deposited with the basal-ganglia record"; the producers of the restricted run are in the repository, the script that recovers the counts is not.
   - The recovered counts (14,117,004,666 B) or the matrix of the mirror (21,157,363,403 B): hold a matrix, or hold the script and let the reader recover the counts from the distributed file. The source is CC BY-NC 4.0, and the record says of itself: `bg LICENSE:4-5` "This record contains material of two kinds, licensed differently, and it redistributes no source atlas data at all."
   - The file name the scripts read: keep `aligned_log2_20250630.h5ad` for a matrix that is not log2 (the scripts then run unchanged), or let the scripts take a path (a change to the scripts, after which "run unchanged" no longer describes them).
   - The pin of `requirements.txt` (tag `pcompbiol-submission-2026-06`, the first code version): keep it, or move it to the new code version.
   - The documents of the record: `README.md` (8 statements, C5), `DEPOSIT_DATA_MANIFEST.md` (md5 of 8 archives), the title, the count of archives in `LICENSE`.
5. **The vendored basal-ganglia files and Gate 1.** `docs/submission/plosone/figures/bg_results/` holds the files as submitted; 26 checks read them and in 11 the recomputed file holds another value.
   - Leave both: Gate 1 goes on checking the paper as submitted on these items.
   - Replace the vendored files and the expected values: touches `reproduce/validate.py`, 11 files, and the figure builds of the paper as submitted that read them.
   - Add checks of the revised values beside the old ones: touches `reproduce/validate.py` and the count 232, which `README.md` (line 101) and the manifest (lines 152, 193 and 195) print.
6. **The gates and the pinned text.** Gate 3 verifies the packet and Gate 4 the md5 of the text as submitted; the revised text is under `docs/submission/plosone/revision/text/`.
   - Keep the pins on the paper as submitted: touches nothing; the gates say nothing of the revised text.
   - Move or add pins for the revised text: touches `reproduce/MANUSCRIPT_MD5`, `scripts/run-gates.sh`, and `README.md` lines 233 and 256.
7. **Third-party-derived values and the licences of the records.** At the tip the DATA rule (CC0) takes results computed from the basal-ganglia atlas and the cortex series, the transcription-factor list and 5 centroid tables; the CODE listing (MIT) takes all of them and the vendored files. The basal-ganglia repository counts as derived from the atlas `bg LICENSE:27-29` "* the six .npz archives listed in DEPOSIT_DATA_MANIFEST.md, and everything under analysis/bg/results/ and analysis/results/ -- statistics and results computed from the atlas."
   - Rules unchanged: those files enter both records under the licences of the records.
   - Exclude folders or files from the DATA rule: touches the manifest. MS:234.18 places the result files of the added analyses in the code deposit.
   - State a licence per source in `DATA_SOURCES.md` and in the descriptions of the records: touches those documents.
   - Move the basal-ganglia results of this clone to the basal-ganglia record: touches both repositories and the S13 rows that cite the files.
8. **The entries of `DATA_SOURCES.md`.** Five sources have no entry; the CellMarker, ChEMBL and Mouse Cell Atlas entries describe the paper as submitted.
   - Write the entries and correct the three: touches `DATA_SOURCES.md` and manifest lines 82 to 92.
   - Leave the file: DECL:13.2 then says more than the file holds.
9. **The list that MS:234.6 says is in the manifest.** There is none.
   - Write it into `DEPOSIT_MANIFEST.md`, from the notes named in step 6b and from the artifacts of the revision.
   - Leave the manifest: the sentence then points at nothing.
10. **The reach of `SCOPE.md`.** 156 script files, 2 analysis folders and 4 plans are outside it.
   - Extend it to `analysis/redteam/`, `analysis/selection_null/`, the four plans and the build scripts.
   - Leave it: MS:218.6 and S1:112.5 then say more than it holds.
11. **The working papers in the public tree.** 5 files plainly (174,214 B) and 111 not plainly (4,926,023 B) are tracked.
   - Leave them tracked: they go public with the push and into the CODE archive, which the manifest defines so: `DEPOSIT_MANIFEST.md:175` "1. CODE archive: a zip of exactly 'git ls-files' at the release commit. **v3 wa […]"
   - Remove some from the tree in a commit before the release: the archive no longer holds them; the pushed history still does.
   - Keep them tracked and leave them out of the archive: the archive is then no longer `git ls-files`.
12. **The history that is pushed.** MS:218.4 rests on the order of the 117 commits.
   - Push the branch as it is: the order is public, and so is every earlier version of every file (654 blobs for 490 paths).
   - Squash or rebase before pushing: the order that MS:218.4 describes is no longer in the public history.
13. **The branch that receives the push, and what runs.** `gates.yml` runs on pushes to `main` and `plosone`, and on pull requests.
   - Push `plosone-revision` under its own name: neither workflow starts by the push.
   - Fast-forward `main` (the branch is 117 ahead and 0 behind as last fetched): the four gates run; Gates 3 and 4 check the paper as submitted.
   - Open a pull request: both workflows run.
14. **Tags.** No tag marks `4b2d14b`; the 3 tags of earlier versions are in this clone.
   - Tag the release commit of each record in the manner of `zenodo-v2-2026-08` and `zenodo-v3-2026-08`; whether to tag the commit of the paper as submitted as well.
15. **The lines of the documents that name the present versions.** Manifest lines 3, 7, 8, 16, 21, 26, 29, 51, 65 to 68, 106 to 108, 157 to 172; `CITATION.cff` line 13 and its identifiers; `README.md` lines 12 to 14 and 323.
   - Whether the manifest gains a section for the basal-ganglia record, and whether `CITATION.cff` and `README.md` name it.

## Appendix A. Working papers: paths, sizes, first lines

**W1 plainly: input files of the adviser (proposed text and the changes file of S13 Table)** (3 files, 170,046 B)

| Bytes | Path | First line |
| ---: | --- | --- |
| 91,932 | docs/submission/plosone/revision/inputs/MAIN_TEXT_PROPOSED.md | PONE-D-26-42571: proposed main text, keyed to the submitted file |
| 9,975 | docs/submission/plosone/revision/inputs/S13_PUBLIC_CHANGES.csv | number,column,old,new |
| 68,139 | docs/submission/plosone/revision/inputs/SUPPORTING_TEXT_PROPOSED.md | PONE-D-26-42571: supporting text and captions, proposed in full |

**W2 plainly: tables copied out of a brief** (2 files, 4,168 B)

| Bytes | Path | First line |
| ---: | --- | --- |
| 2,568 | docs/submission/plosone/revision/fields/src/da_entries_from_brief.md | The table of Part 4 of engineer brief 10A (the entries of the Data Availability statement), lines 141 to 149… |
| 1,600 | docs/submission/plosone/revision/fields/src/da_entries_from_brief_pass2.md | The table of Part 3 of engineer brief 10A, second pass (three more entries of the Data Availability statement… |

**U1 not plainly: session records of the revision, named for a brief (results, notes, lookups, points to confirm)** (37 files, 996,418 B)

| Bytes | Path | First line |
| ---: | --- | --- |
| 16,273 | analysis/redteam/revision/IMPLEMENTATION_NOTES.md | IMPLEMENTATION_NOTES.md: brief 3 |
| 10,693 | analysis/redteam/revision/IMPLEMENTATION_NOTES_brief10a.md | IMPLEMENTATION_NOTES_brief10a.md |
| 14,290 | analysis/redteam/revision/IMPLEMENTATION_NOTES_brief10a_pass2.md | IMPLEMENTATION_NOTES_brief10a_pass2.md |
| 19,849 | analysis/redteam/revision/IMPLEMENTATION_NOTES_brief10a_pass3.md | IMPLEMENTATION_NOTES_brief10a_pass3.md |
| 22,513 | analysis/redteam/revision/IMPLEMENTATION_NOTES_brief4.md | IMPLEMENTATION_NOTES_brief4.md |
| 21,775 | analysis/redteam/revision/IMPLEMENTATION_NOTES_brief5.md | IMPLEMENTATION_NOTES_brief5.md |
| 21,887 | analysis/redteam/revision/IMPLEMENTATION_NOTES_brief6.md | IMPLEMENTATION_NOTES_brief6.md |
| 23,788 | analysis/redteam/revision/IMPLEMENTATION_NOTES_brief7.md | IMPLEMENTATION_NOTES_brief7.md |
| 18,596 | analysis/redteam/revision/IMPLEMENTATION_NOTES_brief8.md | IMPLEMENTATION_NOTES_brief8.md |
| 17,603 | analysis/redteam/revision/IMPLEMENTATION_NOTES_brief8_census.md | IMPLEMENTATION_NOTES_brief8_census.md |
| 16,570 | analysis/redteam/revision/IMPLEMENTATION_NOTES_brief8_closing.md | IMPLEMENTATION_NOTES_brief8_closing.md |
| 16,404 | analysis/redteam/revision/IMPLEMENTATION_NOTES_brief8_ruling.md | IMPLEMENTATION_NOTES_brief8_ruling.md |
| 14,191 | analysis/redteam/revision/IMPLEMENTATION_NOTES_brief9.md | IMPLEMENTATION_NOTES_brief9.md |
| 13,289 | analysis/redteam/revision/IMPLEMENTATION_NOTES_brief9_pass2.md | IMPLEMENTATION_NOTES_brief9_pass2.md |
| 35,248 | analysis/redteam/revision/LOOKUPS_brief3.md | LOOKUPS_brief3.md: L1 to L3 |
| 21,532 | analysis/redteam/revision/LOOKUPS_brief4.md | LOOKUPS_brief4.md: L4 |
| 34,180 | analysis/redteam/revision/LOOKUPS_brief7.md | LOOKUPS_brief7.md: L5(a) to L5(f) |
| 8,894 | analysis/redteam/revision/LOOKUPS_brief8.md | LOOKUPS_brief8.md: L6(a) and L6(b) |
| 7,174 | analysis/redteam/revision/LOOKUPS_brief8_closing.md | LOOKUPS_brief8_closing.md |
| 32,376 | analysis/redteam/revision/LOOKUPS_brief9.md | LOOKUPS_brief9.md |
| 21,683 | analysis/redteam/revision/RESULTS_brief10a.md | RESULTS_brief10a.md |
| 26,554 | analysis/redteam/revision/RESULTS_brief10a_pass2.md | RESULTS_brief10a_pass2.md |
| 30,449 | analysis/redteam/revision/RESULTS_brief10a_pass3.md | RESULTS_brief10a_pass3.md |
| 37,067 | analysis/redteam/revision/RESULTS_brief3.md | RESULTS_brief3.md: RV1 to RV4 |
| 49,092 | analysis/redteam/revision/RESULTS_brief4.md | RESULTS_brief4.md: RV5 to RV7 |
| 59,581 | analysis/redteam/revision/RESULTS_brief5.md | RESULTS_brief5.md: RV8 to RV13 |
| 59,083 | analysis/redteam/revision/RESULTS_brief6.md | RESULTS_brief6.md: RV14 to RV16 |
| 55,655 | analysis/redteam/revision/RESULTS_brief7.md | RESULTS_brief7.md: RV17 to RV19 |
| 34,213 | analysis/redteam/revision/RESULTS_brief8.md | RESULTS_brief8.md: the test inventory of the revised paper, as a draft table |
| 27,199 | analysis/redteam/revision/RESULTS_brief8_census.md | RESULTS_brief8_census.md: the census of printed tests and the final inventory |
| 27,812 | analysis/redteam/revision/RESULTS_brief8_closing.md | RESULTS_brief8_closing.md: the borderline items, the missing result files and the closed inventory |
| 29,138 | analysis/redteam/revision/RESULTS_brief8_ruling.md | RESULTS_brief8_ruling.md: the test inventory after the ruling on the nine borderline items |
| 18,672 | analysis/redteam/revision/RESULTS_brief9.md | RESULTS_brief9.md: three lookups and the figure rebuild |
| 23,430 | analysis/redteam/revision/RESULTS_brief9_pass2.md | RESULTS_brief9_pass2.md |
| 46,830 | analysis/redteam/revision/TO_CONFIRM_brief10a.md | TO_CONFIRM_brief10a.md |
| 45,272 | analysis/redteam/revision/TO_CONFIRM_brief10a_pass2.md | TO_CONFIRM_brief10a_pass2.md |
| 17,563 | analysis/redteam/revision/TO_CONFIRM_brief10a_pass3.md | TO_CONFIRM_brief10a_pass3.md |

**U2 not plainly: command logs of the revision sessions** (14 files, 1,633,075 B)

| Bytes | Path | First line |
| ---: | --- | --- |
| 166,106 | analysis/redteam/revision/COMMANDS_brief10a.log | COMMANDS_brief10a.log |
| 82,015 | analysis/redteam/revision/COMMANDS_brief10a_pass2.log | [1 17:14:06] date '+%Y-%m-%d %H:%M:%S'; git status --porcelain=v1; echo "--- branch and tip"; git rev-parse -… |
| 69,288 | analysis/redteam/revision/COMMANDS_brief10a_pass3.log | [1 20:21:57] date '+%Y-%m-%d %H:%M:%S'; git status --porcelain=v1; echo "--- branch and tip"; git rev-parse -… |
| 222,844 | analysis/redteam/revision/COMMANDS_brief3.log | COMMANDS_brief3.log |
| 158,875 | analysis/redteam/revision/COMMANDS_brief4.log | COMMANDS_brief4.log |
| 85,503 | analysis/redteam/revision/COMMANDS_brief5.log | COMMANDS_brief5.log |
| 70,939 | analysis/redteam/revision/COMMANDS_brief6.log | COMMANDS_brief6.log |
| 122,094 | analysis/redteam/revision/COMMANDS_brief7.log | COMMANDS_brief7.log |
| 203,352 | analysis/redteam/revision/COMMANDS_brief8.log | COMMANDS_brief8.log |
| 162,589 | analysis/redteam/revision/COMMANDS_brief8_census.log | COMMANDS_brief8_census.log |
| 64,765 | analysis/redteam/revision/COMMANDS_brief8_closing.log | COMMANDS_brief8_closing.log |
| 48,935 | analysis/redteam/revision/COMMANDS_brief8_ruling.log | COMMANDS_brief8_ruling.log |
| 105,363 | analysis/redteam/revision/COMMANDS_brief9.log | COMMANDS_brief9.log |
| 70,407 | analysis/redteam/revision/COMMANDS_brief9_pass2.log | COMMANDS_brief9_pass2.log |

**U3 not plainly: checks made for a brief (number traces, checklists and the scripts that write the records)** (24 files, 598,504 B)

| Bytes | Path | First line |
| ---: | --- | --- |
| 14,116 | analysis/redteam/revision/brief10a_number_trace.py | brief10a_number_trace.py -- the numbers that the main-text entries bring in, looked up in the stored results |
| 10,018 | analysis/redteam/revision/brief10a_pass2_number_trace.py | brief10a_pass2_number_trace.py -- the numbers that the second issue brings in, looked up in the stored results |
| 45,841 | analysis/redteam/revision/brief10a_pass2_results.py | brief10a_pass2_results.py -- assembles RESULTS_brief10a_pass2.md from the records of the second pass of brief… |
| 898 | analysis/redteam/revision/brief10a_pass2_stale_checklist.py | brief10a_pass2_stale_checklist.py -- the checklist of stale values over the second build (brief 10A, second p… |
| 72,320 | analysis/redteam/revision/brief10a_pass2_to_confirm.py | brief10a_pass2_to_confirm.py -- the points to confirm of the second pass of brief 10A, checked against the re… |
| 11,017 | analysis/redteam/revision/brief10a_pass3_number_trace.py | brief10a_pass3_number_trace.py -- the numbers that the third issue brings in (brief 10A, third pass, Part 6). |
| 48,116 | analysis/redteam/revision/brief10a_pass3_results.py | brief10a_pass3_results.py -- assembles RESULTS_brief10a_pass3.md from the records of the third pass of brief… |
| 944 | analysis/redteam/revision/brief10a_pass3_stale_checklist.py | brief10a_pass3_stale_checklist.py -- the checklist of stale values over the third build (brief 10A, third pas… |
| 38,858 | analysis/redteam/revision/brief10a_pass3_to_confirm.py | brief10a_pass3_to_confirm.py -- the points to confirm of the third pass of brief 10A, checked against the rec… |
| 36,166 | analysis/redteam/revision/brief10a_results.py | brief10a_results.py -- assembles RESULTS_brief10a.md from the records of the build (brief 10A). |
| 19,380 | analysis/redteam/revision/brief10a_stale_checklist.py | brief10a_stale_checklist.py -- census_stale_values.csv run as a checklist over the review copy (brief 10A, Pa… |
| 76,700 | analysis/redteam/revision/brief10a_to_confirm.py | brief10a_to_confirm.py -- the to-confirm points of the two input files, checked against the record (brief 10A… |
| 18,167 | analysis/redteam/revision/brief5_common.py | brief5_common.py: helpers shared by the brief 5 scripts (rv8 ... rv13). Not a test; it has no JSON. |
| 5,342 | analysis/redteam/revision/brief5_downloads.py | brief5_downloads.py: fetch the files brief 5 allows, and nothing else. Not a test; it has no result. |
| 24,494 | analysis/redteam/revision/brief7_amendments_record.py | Brief 7, after the ruling: record amendments 1 and 2 of PLAN.md in the two result files. |
| 67,292 | analysis/redteam/revision/number_trace_brief10a.csv | entry,heading,revised_line,number,kind,status,a_stored_value_that_rounds_to_it,context |
| 384 | analysis/redteam/revision/number_trace_brief10a.json | { |
| 23,412 | analysis/redteam/revision/number_trace_brief10a_pass2.csv | entry,file,heading,revised_line,number,kind,status,a_stored_value_that_rounds_to_it,context |
| 750 | analysis/redteam/revision/number_trace_brief10a_pass2.json | { |
| 92 | analysis/redteam/revision/number_trace_brief10a_pass3.csv | entry,file,heading,revised_line,number,kind,status,a_stored_value_that_rounds_to_it,context |
| 4,520 | analysis/redteam/revision/number_trace_brief10a_pass3.json | { |
| 26,559 | analysis/redteam/revision/stale_checklist_brief10a.csv | census_line,row,source,source_file,where,what_differs,printed,verdict,file_of_this_build,place,now,same_digit… |
| 26,559 | analysis/redteam/revision/stale_checklist_brief10a_pass2.csv | census_line,row,source,source_file,where,what_differs,printed,verdict,file_of_this_build,place,now,same_digit… |
| 26,559 | analysis/redteam/revision/stale_checklist_brief10a_pass3.csv | census_line,row,source,source_file,where,what_differs,printed,verdict,file_of_this_build,place,now,same_digit… |

**U4 not plainly: records of the three gates (results, notes, feasibility, programme record, corrections list)** (15 files, 364,808 B)

| Bytes | Path | First line |
| ---: | --- | --- |
| 24,581 | analysis/redteam/MANUSCRIPT_CORRECTIONS.md | Manuscript corrections, consolidated across Gates 1–3 |
| 7,159 | analysis/redteam/README.md | Red-team of the cellwarp manuscript: programme record |
| 12,928 | analysis/redteam/gate1/IMPLEMENTATION_NOTES.md | Gate 1: implementation notes, fixed before any test was run |
| 29,607 | analysis/redteam/gate1/RESULTS.md | Gate 1 red-team: results |
| 3,800 | analysis/redteam/gate1/env.txt | pip freeze of .venv used for Gate 1 (Python 3.12.13, Darwin arm64), recorded 2026-09-18 14:17 EDT |
| 12,165 | analysis/redteam/gate1/followup/IMPLEMENTATION_NOTES_followup.md | Gate 1 follow-up: implementation notes, fixed before any check was run |
| 27,631 | analysis/redteam/gate1/followup/RESULTS_followup.md | Gate 1 follow-up (V1–V8): results |
| 27,836 | analysis/redteam/gate2/FEASIBILITY.md | Gate 2, Step 0: feasibility |
| 41,837 | analysis/redteam/gate2/IMPLEMENTATION_NOTES.md | Gate 2: implementation notes, fixed before any test was run |
| 25,498 | analysis/redteam/gate2/RESULTS_gate2.md | Gate 2: results |
| 21,100 | analysis/redteam/gate2/RESULTS_gate2_part1.md | Gate 2, part 1 (A4, G1, G6, G2): results |
| 26,278 | analysis/redteam/gate3/FEASIBILITY.md | Gate 3, Step 0: feasibility |
| 34,465 | analysis/redteam/gate3/IMPLEMENTATION_NOTES.md | Gate 3: implementation notes, fixed before any R1–R7 statistic was computed |
| 44,762 | analysis/redteam/gate3/RESULTS_gate3.md | Gate 3: results (final) |
| 25,161 | analysis/redteam/gate3/RESULTS_gate3_part1.md | Gate 3, part 1 (R2–R7 and the R1-T recount): results |

**U6 not plainly: review copies of the manuscript and their check reports** (8 files, 951,140 B)

| Bytes | Path | First line |
| ---: | --- | --- |
| 95,513 | docs/submission/plosone/revision/review/CellWarp_PLOSONE_manuscript_markup.docx | (binary) |
| 83,458 | docs/submission/plosone/revision/review/CellWarp_PLOSONE_manuscript_revised.docx | (binary) |
| 667,102 | docs/submission/plosone/revision/review/CellWarp_PLOSONE_review_revised.pdf | (binary) |
| 4,816 | docs/submission/plosone/revision/review/build_manuscript_docx_review.report.txt | SOURCE  ~/cellwarpnext/cellwarp/docs/submission/plosone/revision/text/manuscript_combined.txt |
| 26,877 | docs/submission/plosone/revision/review/line_map.csv | row_type,input_file,input_line,entry,heading,kind,submitted_file,submitted_lines,revised_file,revised_lines,l… |
| 3,679 | docs/submission/plosone/revision/review/review_pdf_check.txt | file: docs/submission/plosone/revision/review/CellWarp_PLOSONE_review_revised.pdf |
| 66,955 | docs/submission/plosone/revision/review/src/build_manuscript_docx_review.diff | --- docs/submission/plosone/build_manuscript_docx.py	2026-09-18 12:49:22 |
| 2,740 | docs/submission/plosone/revision/review/table1_widths_check.txt | file: review/CellWarp_PLOSONE_manuscript_revised.docx; body text Times New Roman 12 pt; fonts measured: Times… |

**U7 not plainly: comparisons with the submitted text or with an earlier build** (13 files, 382,078 B)

| Bytes | Path | First line |
| ---: | --- | --- |
| 7,409 | docs/submission/plosone/revision/fields/declarations.diff | --- docs/declarations.txt (submitted) |
| 2,243 | docs/submission/plosone/revision/fields/declarations_report.txt | checked      the Census version of the Andrews entry (2025-11-08) is the version that rv8_andrews_rebuild.py… |
| 11,584 | docs/submission/plosone/revision/fields/declarations_submitted.txt | Declarations and Boilerplate — CellWarp Manuscript |
| 3,093 | docs/submission/plosone/revision/tables/S13_Table_second_build_cells.csv | sheet,row,column,cell_in_the_second_build,cell_now |
| 3,145 | docs/submission/plosone/revision/tables/first_build_comparison.csv | file,md5_first_build,md5_now,byte_identical,what |
| 2,457 | docs/submission/plosone/revision/tables/second_build_comparison.csv | file,md5_second_build,md5_now,byte_identical,what |
| 9,842 | docs/submission/plosone/revision/tables/src/compare_with_first_build.py | compare_with_first_build.py: the tables of the second pass against those of the first build (brief 10A, secon… |
| 10,787 | docs/submission/plosone/revision/tables/src/compare_with_second_build.py | compare_with_second_build.py -- the files of tables/ of the third pass of brief 10A against the second build |
| 79,665 | docs/submission/plosone/revision/text/S1_Text.diff | --- docs/submission/plosone/S1_Text.txt (submitted) |
| 4,765 | docs/submission/plosone/revision/text/S2_Text.diff | --- docs/submission/plosone/S2_Text.txt (submitted) |
| 199,567 | docs/submission/plosone/revision/text/manuscript_combined.diff | --- docs/submission/plosone/manuscript_combined.txt (submitted) |
| 31,520 | docs/submission/plosone/revision/text/second_build_comparison.txt | second_build_comparison.txt |
| 16,001 | docs/submission/plosone/revision/text/src/compare_texts_with_second_build.py | compare_texts_with_second_build.py -- the three revised texts of the third pass of brief 10A against those of… |

The 5 files added outside `analysis/redteam/` and the review copy, none of them a working paper: `.github/workflows/gates.yml` 3,396 B; `.github/workflows/readme-install.yml` 6,724 B; `docs/submission/plosone/build_coverletter_docx.py` 5,467 B; `scripts/check_doc_links.py` 5,481 B; `scripts/run-gates.sh` 4,110 B.

## Appendix B. Value files under `analysis/redteam/` whose script reads a third-party source

B = the script names the data files of the basal-ganglia atlas; C = of the cortex series; b, c = the file itself names the source. Inventories and traces are left out.

| Flags | Bytes | Path under analysis/redteam/ | Script | DATA rule |
| --- | ---: | --- | --- | --- |
| Bb Cc | 1,102,002 | gate2/c1_displacement_confirmation.json | c1_displacement_confirmation.py | yes |
| Bb Cc | 433,650 | gate2/c2_span_noise_control.json | c2_span_noise_control.py | yes |
| Bb Cc | 357,017 | gate2/c3_distinctiveness_control.json | c3_distinctiveness_control.py | yes |
| Bb Cc | 4,406,619 | gate2/g1_benchmark_transfer.json | g1_benchmark_transfer.py | yes |
| Bb Cc | 254,183 | gate2/g2_cross_arm_concordance.json | g2_cross_arm_concordance.py | yes |
| Bb Cc | 266,771 | gate2/g4_phylogenetic_validity.json | g4_phylogenetic_validity.py | yes |
| B- -- | 487,370 | gate2/g5_type_count_comparability.json | g5_type_count_comparability.py | yes |
| Bb Cc | 121,612 | gate2/g6_real_divergence.json | g6_real_divergence.py | yes |
| -b Cc | 1,189 | gate2/prep0_divergence_times.csv | prep0_divergence_times.py | yes |
| -b Cc | 6,937 | gate2/prep0_divergence_times.json | prep0_divergence_times.py | yes |
| Bb Cc | 22,202 | gate2/prep0_feasibility.json | prep0_feasibility.py | yes |
| Bb -- | 8,799 | gate2/prep1_hmba.json | prep1_hmba.py | yes |
| -- Cc | 9,077 | gate2/prep2_jorstad_nemo.json | prep2_jorstad_nemo.py | yes |
| Bb Cc | 84,101 | gate2/prep3_typesets.json | prep3_typesets.py | yes |
| Bb Cc | 3,928 | gate3/prep0_regates.json | prep0_regates.py | yes |
| -- Cc | 1,603 | gate3/prep2_jorstad_cache.json | prep2_jorstad_cache.py | yes |
| Bb -- | 12,437 | gate3/prep3_hmba_pass.json | prep3_hmba_pass.py | yes |
| Bb -- | 26,121 | gate3/r2_hmba_offset.json | r2_hmba_offset.py | yes |
| Bb -- | 168,122 | gate3/r3_transform_policy.json | r3_transform_policy.py | yes |
| -b Cc | 77,634 | gate3/r4_two_clocks.json | r4_two_clocks.py | yes |
| Bb Cc | 218,731 | gate3/r5_rate.json | r5_rate.py | yes |
| -- Cc | 80,536 | gate3/r6_lineage_acceleration.json | r6_lineage_acceleration.py | yes |
| Bb Cc | 162,343 | gate3/r7_direction.json | r7_direction.py | yes |
| Bb -- | 45,074 | revision/l5c_loading_length_definition.json | l5c_loading_length_definition.py | yes |
| Bb -- | 1,576,437 | revision/rv15_layer2_bg_sensitivity.json | rv15_layer2_bg_sensitivity.py | yes |
| Bb -- | 60,384 | revision/rv5_bg_counts_recovery.json | rv5_bg_counts_recovery.py | yes |
| Bb -- | 500,781 | revision/rv6_bg_quoted_numbers.json | rv6_bg_quoted_numbers.py | yes |
| Bb Cc | 247,777 | revision/rv7_bg_harmonized_concordance.json | rv7_bg_harmonized_concordance.py | yes |

Files with no script of a like name in their folder (38): `gate2/orthologs/five_primate_one2one_ens115.csv.gz`, `gate2/orthologs/human_chimp_biomart_raw_ens115.tsv.gz`, `gate2/orthologs/human_chimp_one2one_ens115.csv.gz`, `gate2/orthologs/human_gorilla_biomart_raw_ens115.tsv.gz`, `gate2/orthologs/human_gorilla_one2one_ens115.csv.gz`, `gate2/orthologs/human_macaque_biomart_raw_ens115.tsv.gz`, `gate2/orthologs/human_macaque_one2one_ens115.csv.gz`, `gate2/orthologs/human_marmoset_biomart_raw_ens115.tsv.gz`, `gate2/orthologs/human_marmoset_one2one_ens115.csv.gz`, `gate2/orthologs/human_mouse_biomart_raw_ens115.tsv.gz`, `gate2/orthologs/human_mouse_one2one_ens115.csv.gz`, `gate2/orthologs/macaque_marmoset_biomart_raw_ens115.tsv.gz`, `gate2/orthologs/macaque_marmoset_one2one_ens115.csv.gz`, `gate3/r5b_class_map.csv`, `gate3/r5b_class_map.json`, `gate3/r5c_tf_genes_by_dataset.json`, `gate3/r5c_tf_list_lambert2018.csv`, `revision/l2_postsubmission_tests.csv`, `revision/l2_reported_not_inventoried.csv`, `revision/l2_s13_family_headroom.csv`, `revision/l3a_primary_cells_by_type_donor.csv`, `revision/l3a_primary_cells_per_type.csv`, `revision/l3b_basal_ganglia_nuclei_by_type_donor.csv`, `revision/l3b_basal_ganglia_nuclei_per_type.csv`, `revision/l3b_basal_ganglia_transform_check.csv`, `revision/l3c_centroid_sets_cells_per_type.csv`, `revision/l4a_cell_selection.csv`, `revision/l4b_integer_check.csv`, `revision/l4c_pan_census_records.csv`, `revision/number_trace_brief10a.csv`, `revision/number_trace_brief10a.json`, `revision/number_trace_brief10a_pass2.csv`, `revision/number_trace_brief10a_pass2.json`, `revision/number_trace_brief10a_pass3.csv`, `revision/number_trace_brief10a_pass3.json`, `revision/stale_checklist_brief10a.csv`, `revision/stale_checklist_brief10a_pass2.csv`, `revision/stale_checklist_brief10a_pass3.csv`.

The 13 value files of the review copy that name the basal-ganglia atlas or the cortex series (B5): `figures/figure_values.json` 189,213 B; `inputs/S13_PUBLIC_CHANGES.csv` 9,975 B; `tables/S13_Table_second_build_cells.csv` 3,093 B; `tables/S14_Table.csv` 3,747 B; `tables/S16_Table.csv` 12,567 B; `tables/S18_Table.csv` 19,186 B; `tables/src/s13_public_changes_applied.csv` 46,714 B; `tables/src/s13_public_text.csv` 42,339 B; `tables/src/s13_public_text_other_cells.csv` 9,769 B; `tables/table_values.json` 1,849,441 B; `text/apply_main_text.entries.json` 41,749 B; `text/manuscript_structure.json` 2,385 B; `text/reference_map.csv` 1,211 B.

## Appendix C. The tracked tree of the basal-ganglia repository at `bf562d2`

| Bytes | Path | In the recomputed tree |
| ---: | --- | --- |
| 613 | .gitignore | not in the mirror |
| 8,989 | DEPOSIT_DATA_MANIFEST.md | not in the mirror |
| 5,163 | LICENSE | not in the mirror |
| 17,202 | README.md | not in the mirror |
| 5,091 | analysis/bg/bg_common.py | identical |
| 10,257 | analysis/bg/block1_w1a.py | identical |
| 3,552 | analysis/bg/build_pseudobulk.py | identical |
| 7,751 | analysis/bg/gate1_layer1.py | identical |
| 12,664 | analysis/bg/l2resid_analyze.py | identical |
| 14,180 | analysis/bg/l2resid_assemble.py | identical |
| 15,285 | analysis/bg/l2resid_humanmouse.py | identical |
| 9,008 | analysis/bg/l2resid_stream.py | identical |
| 7,982 | analysis/bg/layer2_analyze.py | identical |
| 8,317 | analysis/bg/layer2_analyze_donorsubset.py | identical |
| 7,983 | analysis/bg/layer2_covariance.py | identical |
| 9,418 | analysis/bg/layer2_covariance_donorsubset.py | identical |
| 3,830 | analysis/bg/layer2_length_regression.py | identical |
| 3,781 | analysis/bg/layer2_lowN_robustness.py | identical |
| 12,786 | analysis/bg/ontology_restriction.py | identical |
| 10,050 | analysis/bg/results/L2_LENGTH_RESIDUALIZATION.md | differs (10,052 B there) |
| 453 | analysis/bg/results/build_pseudobulk.log | not in the mirror |
| 2,059 | analysis/bg/results/gate1_recon_ranking.csv | differs (2,060 B there) |
| 663 | analysis/bg/results/gate1_recon_results.json | differs (675 B there) |
| 651,282 | analysis/bg/results/gene_lengths.csv | identical |
| 2,211 | analysis/bg/results/l2resid_marker_rho.csv | differs (2,217 B there) |
| 11,499 | analysis/bg/results/l2resid_master_table.csv | differs (11,482 B there) |
| 3,194,558 | analysis/bg/results/l2resid_moments_Human_Macaque.npz | differs (3,284,350 B there) |
| 3,156,362 | analysis/bg/results/l2resid_moments_Human_Marmoset.npz | differs (3,331,146 B there) |
| 2,988,242 | analysis/bg/results/l2resid_moments_Macaque_Marmoset.npz | differs (3,156,370 B there) |
| 11,754 | analysis/bg/results/l2resid_results_Human_Macaque.json | differs (11,757 B there) |
| 11,755 | analysis/bg/results/l2resid_results_Human_Marmoset.json | differs (11,761 B there) |
| 11,743 | analysis/bg/results/l2resid_results_Human_Mouse.json | identical |
| 11,744 | analysis/bg/results/l2resid_results_Macaque_Marmoset.json | differs (11,764 B there) |
| 4,438 | analysis/bg/results/layer2_cov.log | not in the mirror |
| 4,641 | analysis/bg/results/layer2_cov_HMarm.log | not in the mirror |
| 4,470 | analysis/bg/results/layer2_cov_MaqMarm.log | not in the mirror |
| 12,417 | analysis/bg/results/layer2_cpc1_drivers_Human_Macaque_W0_unscaled.csv | differs (12,435 B there) |
| 12,392 | analysis/bg/results/layer2_cpc1_drivers_Human_Macaque_W2_schemeB.csv | differs (12,142 B there) |
| 11,810 | analysis/bg/results/layer2_cpc1_drivers_Human_Marmoset_W0_unscaled.csv | differs (11,662 B there) |
| 11,479 | analysis/bg/results/layer2_cpc1_drivers_Human_Marmoset_W2_schemeB.csv | differs (11,459 B there) |
| 11,748 | analysis/bg/results/layer2_cpc1_drivers_Macaque_Marmoset_W0_unscaled.csv | differs (11,597 B there) |
| 11,396 | analysis/bg/results/layer2_cpc1_drivers_Macaque_Marmoset_W2_schemeB.csv | differs (11,490 B there) |
| 1,344 | analysis/bg/results/layer2_length_regression_Human_Macaque.json | differs (1,343 B there) |
| 1,351 | analysis/bg/results/layer2_length_regression_Human_Marmoset.json | differs (1,341 B there) |
| 1,343 | analysis/bg/results/layer2_length_regression_Macaque_Marmoset.json | differs (1,347 B there) |
| 3,198 | analysis/bg/results/layer2_lowN_robustness.json | differs (3,203 B there) |
| 7,438 | analysis/bg/results/layer2_results_Human_Macaque.json | differs (7,481 B there) |
| 7,177 | analysis/bg/results/layer2_results_Human_Marmoset.json | differs (7,219 B there) |
| 7,181 | analysis/bg/results/layer2_results_Macaque_Marmoset.json | differs (7,227 B there) |
| 28,278 | analysis/bg/results/ontology_restriction_results.json | differs (28,331 B there) |
| 962 | analysis/bg/results_mulatta/analyze_l2_HMaq_MULATTA.log | not in the mirror |
| 967 | analysis/bg/results_mulatta/analyze_l2_MaqMarm_MULATTA.log | not in the mirror |
| 9,274 | analysis/bg/results_mulatta/l2_restricted.log | not in the mirror |
| 12,100 | analysis/bg/results_mulatta/layer2_cpc1_drivers_Human_Macaque_W0_unscaled.csv | differs (12,240 B there) |
| 12,357 | analysis/bg/results_mulatta/layer2_cpc1_drivers_Human_Macaque_W2_schemeB.csv | differs (12,466 B there) |
| 11,387 | analysis/bg/results_mulatta/layer2_cpc1_drivers_Macaque_Marmoset_W0_unscaled.csv | differs (11,405 B there) |
| 11,313 | analysis/bg/results_mulatta/layer2_cpc1_drivers_Macaque_Marmoset_W2_schemeB.csv | differs (11,357 B there) |
| 7,341 | analysis/bg/results_mulatta/layer2_results_Human_Macaque.json | differs (7,382 B there) |
| 7,079 | analysis/bg/results_mulatta/layer2_results_Macaque_Marmoset.json | differs (7,131 B there) |
| 3,231 | analysis/bg/test_resid_algebra.py | identical |
| 17,319,142 | analysis/hmba_data/layer2_stats.npz | differs (19,408,338 B there) |
| 17,042,658 | analysis/hmba_data/layer2_stats_Human_Macaque_mulatta.npz | differs (19,334,410 B there) |
| 17,949,886 | analysis/hmba_data/layer2_stats_Human_Marmoset.npz | differs (20,263,318 B there) |
| 17,320,638 | analysis/hmba_data/layer2_stats_Macaque_Marmoset.npz | differs (19,612,230 B there) |
| 17,048,958 | analysis/hmba_data/layer2_stats_Macaque_Marmoset_mulatta.npz | differs (19,109,342 B there) |
| 6,200 | analysis/hmba_meta/abbreviation_term.csv | read in place |
| 20,988,761 | analysis/hmba_meta/cell_labels.parquet | read in place |
| 4,001 | analysis/hmba_meta/cellmeta_head.csv | read in place |
| 79,917 | analysis/hmba_meta/cluster.csv | read in place |
| 206,458 | analysis/hmba_meta/cluster_annotation_term.csv | read in place |
| 223 | analysis/hmba_meta/cluster_annotation_term_set.csv | read in place |
| 14,932 | analysis/hmba_meta/cluster_annotation_to_abbreviation_map.csv | read in place |
| 538,798 | analysis/hmba_meta/cluster_to_cluster_annotation_membership.csv | read in place |
| 1,968 | analysis/hmba_meta/donor_20250630.csv | read in place |
| 1,968 | analysis/hmba_meta/donor_aligned.csv | read in place |
| 1,147,879 | analysis/hmba_meta/gene_aligned.csv | read in place |
| 1,838 | analysis/hmba_meta/group_species_counts.csv | read in place |
| 2,626,056 | analysis/hmba_meta/human_gene.csv | read in place |
| 5,251,514 | analysis/hmba_meta/macaque_gene.csv | read in place |
| 2,614,551 | analysis/hmba_meta/marmoset_gene.csv | read in place |
| 2,066 | analysis/results/primary_human_macaque_ranking.csv | identical |
| 1,693 | requirements.txt | not in the mirror |

## Appendix D. How the lookup was made

The shell commands of the lookup are the numbered entries of `COMMANDS_brief11_lookup.log`; the few that were run outside its helper are named in its closing block, which also says what the session read and wrote with the tools of the editor. The log holds the texts of the scratch scripts as well. The facts of this report were gathered by nine scripts kept outside the clone and written into the log: `a_scan.py` and `a_units.py` (the sentences), `facts_b.py` (Part B, steps 1 and 2), `k_build_reads.py` (the reads of the builds), `facts_b5.py` (working papers), `c_bg.py` (the two basal-ganglia trees), `scope_cover.py` (step 6c), `facts_d_b5.py` (Part D and step 5) and `build_csvs.py` (the four tables). This report was written by `gen_report.py` from their records and from the files it quotes: the numbers are read, not typed, and each quotation is taken from its file by line. The outputs were then read a second time by `final_check.py`, which checks the tables against the sentences, the ignore rules and the sizes on disk, and counts the chief numbers again with plain git commands. No file of `~/cellwarp` was opened: the sizes of the aggregate files come from a directory listing. `~/plos_submission/` was not opened.

