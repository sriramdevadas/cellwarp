# RESULTS, brief 11B. RV26: the raw matrix of the basal-ganglia release against the recovered counts

Paper PONE-D-26-42571, major revision. Branch `plosone-revision`. The plan block (RV26) was committed alone as `ed915c4` before any file list or matrix was requested (Step 1).

How to read the sources. **JSON** is `analysis/redteam/revision/rv26_bg_raw_counts_check.json`, and a name in code type after it is a field of that file. **Entry n** is entry n of `analysis/redteam/revision/COMMANDS_brief11b.log`, the command that printed the number; the log holds the commands and not their outputs. **List 6.1** and **list 6.2** are the two CSV files of Step 6 in the zip. This file is written by a scratch script from those sources, and its text is in the closing block of the log.

## The rule that applied

**Rule (c) applied.** R1, the raw matrix of the version analysed (20250630), does not hold whole numbers: its 6,659,444,242 stored values are float64 and not one of them is a whole number (JSON: `describe_R1.values`). It holds ln(1 + CPM) of the recovered counts over the 16,630 genes, value by value: largest absolute error 1.78e-15, largest relative error 2.22e-16, 0 values with a relative error above 1e-5 (JSON: `summary.R1_under_rule_c`).

**As rule (c) directs, R2 was then compared under rules (a) and (b), and rule (a) holds for R2.** R2, the raw matrix of version 20261031, holds whole numbers (int32). It has the same 1,896,133 nuclei and the same 16,630 genes as the recovered-counts file, in the same order, and it equals the recovered counts in every value: 6,659,444,242 stored values compared, 0 differ, 0 positions are stored in one file and not in the other (JSON: `summary.R2_against_the_recovered_counts`).

**What the paper may now state by that rule, in one sentence.** By rule (c) it says what each raw matrix holds, and by rule (a), read for R2, it states the equality: the file that the source calls raw in the version analysed (20250630) holds ln(1 + CPM) and not counts, the raw matrix of the version now listed (20261031, under the name HMBA-10xMultiome-BG-Cross-Species) holds integer counts, and the counts recovered from the analysed matrix equal those raw counts in every value, for the same 1,896,133 nuclei and 16,630 genes.

The equality is with the raw matrix of version 20261031. The version analysed has no matrix of counts to compare with: its raw file is the transform above. Rule (a) is written for R1 ("the raw counts of the release"); rule (c) passes it to R2, and the wording of the sentence in the paper is the adviser's.

**What the source lists for this dataset, in one place.** Version 20250630, the one analysed: a log2 file, which is the matrix analysed (L1; log2(1 + v), RV5), and a raw file, which holds ln(1 + CPM) in float64 (R1). Version 20260331, listed from the list 20260331 on, and version 20261031, which by the lists is the same bytes under the name HMBA-10xMultiome-BG-Cross-Species from the list 20261031 on: a log2 file of 15,833,210,094 bytes (L2, not downloaded) and a raw file, which holds integer counts (R2) equal to the recovered counts. (JSON: `lists.versions_listed.distinct_files`; Steps 2 to 5 below.)

**No stop point was reached.** The test changed no result file of the paper, not the recovered counts and no file of the basal-ganglia repository. No text, table or figure was changed.

## Step 0. Preconditions

All hold. Stop point 1 was not reached.

|  | The brief expects | Found | Source |
| --- | --- | --- | --- |
| 0.1 tip and branch | `fff151c` | `fff151c` on `plosone-revision` | entry 1 |
| 0.1 status | only the four untracked files in `analysis/conserved_contribution/` | 4 untracked files, all in `analysis/conserved_contribution/`; nothing else | entry 1 |
| 0.1 the two checks | 195 passed; 232 of 232 | 195 passed; 232 of 232, 0 failed, 0 errors | entry 2 |
| 0.2 recovered counts, bytes | 14,117,004,666 | 14,117,004,666 | JSON: `inputs.recovered_counts.bytes` |
| 0.2 it opens | opens | X csr_matrix, 1,896,133 x 16,630, data int32, 6,659,444,242 stored values | JSON: `inputs.recovered_counts.layout.X`; entry 4 |
| 0.2 its sha256 | to be recorded | `9b952aeaff04b2688f57734aa3dc6f11988461dd8baba4b4f56a16ba00a814e6` | JSON: `inputs.recovered_counts.sha256`; entry 3 |
| 0.3 matrix in the basal-ganglia repository, bytes | 15,810,211,358 | 15,810,211,358 | JSON: `inputs.analysed_matrix.bytes` |
| 0.3 its md5, recomputed | `f59d4120ddd157ba0ca002c553e28d36` | `f59d4120ddd157ba0ca002c553e28d36` | JSON: `inputs.analysed_matrix.md5`; entry 3 |
| 0.4 free space | 40 GB or more: go on | 348.9 GB (324.9 GiB) | entry 3 |

The md5 of the analysed matrix was computed twice, by `md5` in entry 3 and by the script in entry 25, with the same result. Its sha256 is `5345d7003a8dc8d10eef2bd47769a363599fca02b48f5ddb19674c2adb6af35e`, which is the one `rv5_bg_counts_recovery.json` records (JSON: `inputs.analysed_matrix.sha256`, `.sha256_equals_rv5_json` = true). The md5 of the recovered-counts file is `56235d1d66bb629953a805a82bb6bd67` (JSON: `inputs.recovered_counts.md5`). With 348.9 GB free both raw matrices were kept. The basal-ganglia repository stood at `b62df80` (Version 2: report prose and documents corrected), clean, before the first step (entry 3).

## Step 1. The plan block

The block of the brief was appended to `analysis/redteam/revision/PLAN.md` under the line "2026-12-09. Brief 11B. Reading rules written by the adviser before any file of a raw matrix was downloaded." and committed alone: `ed915c4`, 2026-12-09 18:00:05 -0500, "Revision plan: brief 11B reading rules (RV26)", 1 file changed, 42 insertions (entry 7). The block is 39 lines and 2918 bytes and was taken from the brief by a script, not typed; `PLAN.md` went from 67,792 to 70,821 bytes, the old bytes unchanged at its head, and the block in the file is byte for byte the block of the brief (entry 6; checked again in entry 52). `data/revision/rv26/` did not exist when the commit was made (entry 7). The first request to the source is entry 9.

## Step 2. The file lists

### 2.1 The lists held

The two lists that the brief names were downloaded first (entry 9). The listing of `releases/` works: status 200, 21 folders, not truncated (JSON: `lists.listing_of_releases`; entry 11, after entry 10 had failed to split the XML with `tr` and listed none). The 12 folders from 20250531 on each hold a `manifest.json`, and all 12 were downloaded; the 9 earlier folders (20230630 to 20250331) were not. There is no folder `releases/20250630`: that number is a version of the dataset and not a release.

| File list | Bytes | sha256 | Last-Modified of the list | Name of the dataset (HMBA-10xMultiome-BG-...) | Version of its matrices |
| --- | ---: | --- | --- | --- | --- |
| `releases/20250531/manifest.json` | 253,138 | `12a58f42c06aff0a0cb8bdd7069b73273f64dbd144557d46a7a3242887f14478` | Mon, 12 May 2025 18:40:23 GMT | Aligned | 20250531 |
| `releases/20250930/manifest.json` | 348,465 | `c05959608c286cdcc80bc44a0182e3880eded5fb1d350a98f6e477b0f9d91ddd` | Wed, 05 Nov 2025 18:07:38 GMT | Aligned | 20250630 |
| `releases/20251031/manifest.json` | 382,286 | `c62ab913b6f952861dd6e1801e9e041fe55285569625dd21fba00f2b4d53ef49` | Fri, 07 Nov 2025 18:47:49 GMT | Aligned | 20250630 |
| `releases/20260131/manifest.json` | 394,141 | `9b18dd469ed2d802ecc595509f553df60812490228968c608393692517fda278` | Tue, 10 Feb 2026 19:56:16 GMT | Aligned | 20250630 |
| `releases/20260228/manifest.json` | 403,949 | `f87449ce1728bcbbb4d1e4deb47fab9d789833b604bbf5da28ff8da4fa0faac0` | Wed, 18 Feb 2026 18:11:33 GMT | Aligned | 20250630 |
| `releases/20260331/manifest.json` | 403,949 | `7a4936999e4ac2c8cdea95c17c64728a2e6695b9d19506077d897cc0dcdf7db7` | Tue, 07 Apr 2026 18:08:46 GMT | Aligned | 20260331 |
| `releases/20260415/manifest.json` | 403,949 | `3c7bd1c5e91001dd6421f9aae27f5af4fcb9d3acb57d7973fcdba9518c19a4c4` | Mon, 13 Apr 2026 21:20:20 GMT | Aligned | 20260331 |
| `releases/20260711/manifest.json` | 441,132 | `67a6af49af3e304e10c2550d2e00bdc6fed71c8e7db8f8b0687017db0817355f` | Wed, 08 Jul 2026 16:11:07 GMT | Aligned | 20260331 |
| `releases/20261031/manifest.json` | 443,730 | `e7b1aa9ef7971786e8acdb9324fa020614d8d26b56166b3f74a54b64b6322990` | Wed, 14 Oct 2026 17:38:41 GMT | Cross-Species | 20261031 |
| `releases/20261101/manifest.json` | 445,374 | `3c5143c424c8ebd956f8f8a1de3698bf466d070fdfef2a33d7ac8253443a0a65` | Tue, 03 Nov 2026 17:56:30 GMT | Cross-Species | 20261031 |
| `releases/20261130/manifest.json` | 507,380 | `e354db649b1fc2ba9ed8a3cecfec0e59dcb000afeb972d172a15b47478dac0ba` | Fri, 13 Nov 2026 02:10:18 GMT | Cross-Species | 20261031 |
| `releases/20261201/manifest.json` | 515,241 | `06a99f49fdbba5b244b16770374f5841c86a3193c204f037a939f0b4bb830dfd` | Tue, 01 Dec 2026 19:15:40 GMT | Cross-Species | 20261031 |

Source: JSON, `lists.file_lists.<release>` (`bytes`, `sha256`, `response`, `entries`). Each list came with status 200, and its ETag is the md5 of the bytes held (`.etag_equals_md5`). The entries of the dataset, cut from each list, are the 12 files `manifest_entries/<release>_entries.json` of the zip.

### 2.2 The entries of the dataset, under either name

| Version | Name (HMBA-10xMultiome-BG-...) | Kind | File | Bytes | Checksum in the list (md5) | Lists that carry this entry |
| --- | --- | --- | --- | ---: | --- | --- |
| 20250531 | Aligned | log2 | `HMBA-10xMultiome-BG-Aligned-log2.h5ad` | 17,308,829,774 | `15551f46a92fbcb3b9ddfd64fe255e19` | 20250531 |
| 20250531 | Aligned | raw | `HMBA-10xMultiome-BG-Aligned-raw.h5ad` | 18,790,452,467 | `b67a224b1b2f45979dbc493dd3458707` | 20250531 |
| 20250630 | Aligned | log2 | `HMBA-10xMultiome-BG-Aligned-log2.h5ad` | 15,810,211,358 | `f59d4120ddd157ba0ca002c553e28d36` | 20250930, 20251031, 20260131, 20260228 |
| 20250630 | Aligned | raw | `HMBA-10xMultiome-BG-Aligned-raw.h5ad` | 17,163,888,519 | `ec00a93eaf5154de3a3517c074a2080d` | 20250930, 20251031, 20260131, 20260228 |
| 20260331 | Aligned | log2 | `HMBA-10xMultiome-BG-Aligned-log2.h5ad` | 15,833,210,094 | `095b9a64cfbc6c5ed1f5e20130e1d23c` | 20260331, 20260415, 20260711 |
| 20260331 | Aligned | raw | `HMBA-10xMultiome-BG-Aligned-raw.h5ad` | 15,393,010,459 | `35dbaad0d1e30b096e8f96dcd87e719c` | 20260331, 20260415, 20260711 |
| 20261031 | Cross-Species | log2 | `HMBA-10xMultiome-BG-Cross-Species-log2.h5ad` | 15,833,210,094 | `095b9a64cfbc6c5ed1f5e20130e1d23c` | 20261031, 20261101, 20261130, 20261201 |
| 20261031 | Cross-Species | raw | `HMBA-10xMultiome-BG-Cross-Species-raw.h5ad` | 15,393,010,459 | `35dbaad0d1e30b096e8f96dcd87e719c` | 20261031, 20261101, 20261130, 20261201 |

Source: JSON, `lists.versions_listed.distinct_files` and `lists.matrix_entries`. Every list names one log2 file and one raw file for the dataset, under `file_listing > <name> > expression_matrices > <name> > log2 | raw > files > h5ad`, and an entry is the same in every list that carries it. The two files of version 20261031 under the new name have the bytes and the checksums of the two files of version 20260331 under the old name: by the lists, the same bytes stand at two paths.

### 2.3 The adviser's table, row by row

|  | Release file list | Dataset name | Version | File | Bytes | Checksum in the list | Against the list |
| --- | --- | --- | --- | --- | ---: | --- | --- |
| L1 | `releases/20260228/manifest.json` | HMBA-10xMultiome-BG-Aligned | 20250630 | `HMBA-10xMultiome-BG-Aligned-log2.h5ad` | 15,810,211,358 | `f59d4120ddd157ba0ca002c553e28d36` | **right** |
| R1 | `releases/20260228/manifest.json` | HMBA-10xMultiome-BG-Aligned | 20250630 | `HMBA-10xMultiome-BG-Aligned-raw.h5ad` | 17,163,888,519 | `ec00a93eaf5154de3a3517c074a2080d` | **right** |
| L2 | `releases/20261201/manifest.json` | HMBA-10xMultiome-BG-Cross-Species | 20261031 | `HMBA-10xMultiome-BG-Cross-Species-log2.h5ad` | 15,833,210,094 | `095b9a64cfbc6c5ed1f5e20130e1d23c` | **right** |
| R2 | `releases/20261201/manifest.json` | HMBA-10xMultiome-BG-Cross-Species | 20261031 | `HMBA-10xMultiome-BG-Cross-Species-raw.h5ad` | 15,393,010,459 | `35dbaad0d1e30b096e8f96dcd87e719c` | **right** |

All 4 rows are right: version, file name, bytes and checksum of each are those of the list named, and nothing is corrected (JSON: `lists.adviser_table`, `.verdict` and `.corrections`). The table as typed into the script was compared with the table of the brief by a script (entry 52).

### 2.4 The HEAD request for each of the four files

|  | Status | Content-Length | ETag | Last-Modified |
| --- | --- | ---: | --- | --- |
| L1 | 200 | 15,810,211,358 | `aa1fc4f4e50b9c83a3eadbeb70cafceb-1885` | Wed, 22 Oct 2025 22:45:26 GMT |
| R1 | 200 | 17,163,888,519 | `a8eb2fe71767ec9a4a8cf1b074425805-2047` | Wed, 22 Oct 2025 22:45:26 GMT |
| L2 | 200 | 15,833,210,094 | `839489a3b9a2d82ffffe66ee16b668fd-1888` | Tue, 13 Oct 2026 02:00:02 GMT |
| R2 | 200 | 15,393,010,459 | `24d33e89ed886aed59a42360a861bd69-1835` | Tue, 13 Oct 2026 02:00:20 GMT |

Source: JSON, `lists.head_requests`; the responses are in `data/revision/rv26/heads/` (entry 14; the responses are dated Wed, 09 Dec 2026 23:01:48 GMT to 23:01:50 GMT). Each request went to the URL that the list gives, and each Content-Length is the number of bytes of the list.

### 2.5 The three sentences

1. **The file in the basal-ganglia repository is byte for byte L1 as listed**: it has the 15,810,211,358 bytes and the md5 `f59d4120ddd157ba0ca002c553e28d36` of the list's entry for version 20250630 (JSON: `summary.analysed_file_against_L1`), and, as an addition, the ETag that S3 gives these bytes when they are uploaded in parts of 8 MiB, `aa1fc4f4e50b9c83a3eadbeb70cafceb-1885`, is the ETag served for L1 today (JSON: `inputs.analysed_matrix.etag_of_these_bytes_by_part_size`), so it is also the object that the source serves now.
2. **The source has listed 4 versions since the list 20250531, and the name changed between the list 20260711 and the list 20261031**: version 20250531 in the list 20250531; version 20250630 in the lists 20250930 to 20260228; version 20260331 in the lists 20260331 to 20260711; version 20261031 in the lists 20261031 to 20261201; the first three under the name HMBA-10xMultiome-BG-Aligned and the fourth under HMBA-10xMultiome-BG-Cross-Species; no list carries both names or neither, and the list 20260711 is dated Wed, 08 Jul 2026 16:11:07 GMT and the list 20261031 Wed, 14 Oct 2026 17:38:41 GMT (JSON: `lists.versions_listed`; `lists.file_lists.<release>.response`). The adviser's table shows two of the 4.
3. **Version 20250630 is still served**: the HEAD requests for L1 and R1 gave status 200 and 200 at Wed, 09 Dec 2026 23:01:48 GMT and 23:01:49 GMT (JSON: `summary.version_20250630_served`), and R1 was then downloaded whole (Step 3); the lists 20250930 to 20260228 name the version, and none of the 7 lists after them does.

## Step 3. R1: the download and what the file holds

### 3.1 The download

R1 was downloaded to `data/revision/rv26/HMBA-10xMultiome-BG-Aligned-raw.h5ad` with `curl -C -`, wrapped in `caffeinate -i`, in two transfers:

| Transfer | Entry | Status | Response dated | From byte | Bytes kept | ETag of the response |
| --- | --- | --- | --- | ---: | ---: | --- |
| 1 | 15 | 200 | Wed, 09 Dec 2026 23:02:05 GMT | 0 | 226,504,704 | `a8eb2fe71767ec9a4a8cf1b074425805-2047` |
| 2 | 20 | 206 | Wed, 09 Dec 2026 23:05:22 GMT | 226,504,704 | 16,937,383,815 | `a8eb2fe71767ec9a4a8cf1b074425805-2047` |

Source: JSON, `downloads.R1`, read from the response headers that the commands saved in `data/revision/rv26/heads/` and from the file. **Time**: 994 seconds from the first response to the last change of the file (2026-12-09 18:18:38 local time), of which the second transfer took 797 seconds at 21.3 MB/s (`downloads.R1`); by the clock of the commands, 18:02:04 to 18:05:12 and 18:05:21 to 18:18:38 (entries 15 and 20).

Why two transfers, which is a departure from one plain run. The first transfer ran at 1.2 MB/s, which meant 228 minutes for the rest (entry 17). A probe, a second request for the last 163,888,519 bytes of R1 written nowhere, got 19.4 MB/s while the download held 1.1 MB/s (entry 18). The first transfer was therefore stopped (`pkill -x curl`, curl exit 143, entry 19) and the same `curl -C -` was started again, which resumed at byte 226,504,704; the server answered 206 with `Content-Range: bytes 226504704-17163888518/17163888519` and the same ETag and version id as before. The first command also carried `--retry 8 --retry-delay 10`; the second carried `--speed-limit 3000000 --speed-time 30` inside a loop that would have started `curl -C -` again after a stall, and it needed one start (entry 20).

**The md5 of the file is the checksum of the list**: `ec00a93eaf5154de3a3517c074a2080d`, 17,163,888,519 bytes (JSON: `describe_R1.md5`, `.md5_equals_the_checksum_of_the_file_list` = true; entry 31). No second download was needed and stop point 2 was not reached. sha256: `202e4d417a5e0975cd8eb519ca321eed2e59caffa18549deb7ff6df8728a895e` (`describe_R1.sha256`). As an addition, the ETag of these bytes in parts of 8 MiB, `a8eb2fe71767ec9a4a8cf1b074425805-2047`, is the ETag of the HEAD response (`describe_R1.etag_of_these_bytes_by_part_size`).

### 3.2 What R1 holds

- **Shape**: 1,896,133 nuclei x 16,630 genes (JSON: `describe_R1.layout.X.shape`).
- **X**: `csr_matrix` (encoding version 0.1.0); `data` float64, `indices` int64, `indptr` int64; 6,659,444,242 stored values; chunks of 20,000 values, gzip level 4 (`.layout.X`).
- **layers, raw, uns**: `layers` is a group with no member; there is no group `raw`; `uns` is a group with no member; `obsm`, `varm`, `obsp` and `varp` are empty too (`.layout`).
- **obs**: index `cell_label`; columns `cell_barcode` (categorical), `barcoded_cell_sample_label` (categorical), `donor_label` (categorical), `library_label` (categorical), `alignment_job_id` (categorical). **var**: index `gene_identifier`; column `gene_symbol` (`.layout.obs`, `.layout.var`).
- **Stored values**: smallest 2.45973508782902, largest 12.5781576191644; **6,659,444,242 of 6,659,444,242 are not whole numbers**; 0 stored zeros, 0 negative, 0 not finite; per nucleus between 853 and 9,541 stored values, median 3,338 (`.values`).
- **Labels**: the 1,896,133 cell labels are those of the recovered-counts file, in the same order; the 16,630 gene identifiers are those of the recovered-counts file, in the same order, and the gene symbols are equal (`.labels`).
- **A look at the first nucleus** (`AAACAGCCAAATGCCC-2362_A05`, total recovered count 12,700): its first five stored values are 4.37877, 5.75562, 5.97813, 4.37877, 4.37877, where the recovered counts are 1, 4, 5, 1, 1 (`.values.first_nucleus`).

Every stored value was read once, in slices (entry 31).

## Step 4. R1 against the recovered counts

### 4.1 Not run for R1

R1 does not hold whole numbers, so there are no counts in it to compare, and rules (a) and (b) do not apply to it. Stop point 3 was not reached.

### 4.2 What rule (c) names

Every stored value of R1 was compared with transforms of the recovered counts, for all 1,896,133 nuclei, in 116 blocks of 16,384 nuclei, array against array: the two files store the same positions (JSON: `compare_R1.blocks`, `.same_positions_stored` = true; entry 36). CPM of a count k in a nucleus is 1e6 x k / (the sum of the recovered counts of that nucleus over the 16,630 genes).

| Transform of the recovered counts | Named by | Largest absolute error | Largest relative error | Values with relative error above 1e-5 | Equal to 1e-5 in every value | Equal to float32 precision |
| --- | --- | ---: | ---: | ---: | --- | --- |
| ln(1 + CPM) | the plan and the brief | 1.78e-15 | 2.22e-16 | 0 | **yes** | **yes** |
| CPM | the brief | 2.90e+05 | 1.00e+00 | 6,659,444,242 | no | no |
| log2(1 + CPM) | the brief | 5.57e+00 | 3.07e-01 | 6,659,444,242 | no | no |
| log1p of counts per 10,000 | the brief | 4.60e+00 | 2.32e+01 | 6,659,444,242 | no | no |
| S * ln(1 + CPM), S scaling the nucleus to 1e6 | neither: an addition | 2.18e+03 | 9.94e-01 | 6,659,444,242 | no | no |
| log2(1 + S * ln(1 + CPM)), the forward transform of RV5 | neither: an addition | 4.54e+00 | 6.25e-01 | 6,659,439,557 | no | no |

Source: JSON, `compare_R1.transforms_of_the_recovered_counts`; 6,659,444,242 values in every row.

**R1 equals ln(1 + CPM) of the recovered counts over the 16,630 genes, to the relative error of 1e-5 that rule (c) names, in every stored value.** The agreement is far closer than the rule asks: the largest relative error, 2.22e-16, is of the size of the rounding of a float64 (it is below 2^-52). 387,914,906 of the 6,659,444,242 values (5.8%) differ from the value computed here in the last bits of the float64, and none differs once both are rounded to float32 (the fields `values_not_bit_identical_as_float64` and `values_not_bit_identical_as_float32` of its row in that table of the JSON). R1 is none of the three other transforms that the brief names, CPM, log2(1 + CPM) and log1p of counts per 10,000: in each of the three every one of the 6,659,444,242 values is off by more than 1e-5. Two further transforms were tried as an addition, the two stages by which the analysed matrix L1 was built from ln(1 + CPM) (RV5): R1 is neither.

"Equal to float32 precision" means here: every stored value within 4 float32 spacings of the transform computed in float64 and cast to float32 (JSON: `compare_R1.float32_precision_means`).

So the raw file of version 20250630 is the inner transform of the analysed matrix. RV5 found that L1 stores log2(1 + v), v being ln(1 + CPM) rescaled to sum to one million in each nucleus; R1 stores that ln(1 + CPM) before the rescaling. The run took 772 seconds (`compare_R1.seconds`). A trial on the first 20,000 nuclei came before it (entry 35).

## Step 5. R2: Steps 3 and 4.1

Rule (c) applied, so R2 was needed. Its download began after R1 had been described (entry 34).

### 5.1 The download

R2 was downloaded to `data/revision/rv26/HMBA-10xMultiome-BG-Cross-Species-raw.h5ad` by the command that resumed R1, with the names of R2, in one transfer: status 200, 15,393,010,459 bytes, response dated Wed, 09 Dec 2026 23:21:33 GMT, 754 seconds to the last change of the file (2026-12-09 18:34:06 local time), 20.4 MB/s (JSON: `downloads.R2`; entry 34, 18:21:32 to 18:34:06 by the clock; 331.4 GB were free before it). **The md5 of the file is the checksum of the list**: `35dbaad0d1e30b096e8f96dcd87e719c` (JSON: `describe_R2.md5`, `.md5_equals_the_checksum_of_the_file_list` = true; entry 54). No second download was needed and stop point 2 was not reached. sha256: `42bd37d03f8b3ca590872eb38b9e3b7e708fa04b9137f80a514bdef3a88bd93e`. The ETag of these bytes in parts of 8 MiB, `24d33e89ed886aed59a42360a861bd69-1835`, is the ETag of the HEAD response.

### 5.2 What R2 holds

- **Shape**: 1,896,133 nuclei x 16,630 genes (JSON: `describe_R2.layout.X.shape`).
- **X**: `csr_matrix` (encoding version 0.1.0); `data` int32, `indices` int64, `indptr` int64; 6,659,444,242 stored values; chunks of 20,000 values, gzip level 4 (`.layout.X`).
- **layers, raw, uns**: `layers` is a group with no member; there is no group `raw`; `uns` is a group with no member; `obsm`, `varm`, `obsp` and `varp` are empty too (`.layout`).
- **obs**: index `cell_label`; columns `cell_barcode` (categorical), `barcoded_cell_sample_label` (categorical), `donor_label` (categorical), `library_label` (categorical), `alignment_job_id` (categorical). **var**: index `gene_identifier`; column `gene_symbol` (`.layout.obs`, `.layout.var`).
- **Stored values**: smallest 1, largest 5560; **0 of 6,659,444,242 are not whole numbers**; 0 stored zeros, 0 negative, 0 not finite; per nucleus between 853 and 9,541 stored values, median 3,338 (`.values`).
- **Labels**: the 1,896,133 cell labels are those of the recovered-counts file, in the same order; the 16,630 gene identifiers are those of the recovered-counts file, in the same order, and the gene symbols are equal (`.labels`).
- **A look at the first nucleus** (`AAACAGCCAAATGCCC-2362_A05`, total recovered count 12,700): its first five stored values are 1, 4, 5, 1, 1, where the recovered counts are 1, 4, 5, 1, 1 (`.values.first_nucleus`).

The sum of all stored values of R2 is 28,111,261,081 (JSON: `describe_R2.values.sum`).

### 5.3 The nuclei and the genes shared, counted before the comparison

|  | In R2 | In the recovered-counts file | In both | In R2 only | In the recovered-counts file only | Same order |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Nuclei (cell labels) | 1,896,133 | 1,896,133 | 1,896,133 | 0 | 0 | yes |
| Genes (gene identifiers) | 16,630 | 16,630 | 16,630 | 0 | 0 | yes |

Source: JSON, `compare_R2.nuclei` and `compare_R2.genes` (the same counts stand in `describe_R2.labels`, entry 54, which was run before the comparison). The matched part is the whole of both files.

### 5.4 The comparison (Step 4.1 for R2)

|  | Number | Field of `compare_R2` |
| --- | ---: | --- |
| Nuclei compared | 1,896,133 | `matched_nuclei_compared` |
| Stored values of R2 read | 6,659,444,242 | `stored_values.of_the_raw_file_read` |
| Stored values of the recovered-counts file read | 6,659,444,242 | `stored_values.of_the_recovered_counts_file_read` |
| Positions stored in both files and compared | 6,659,444,242 | `stored_values.positions_stored_in_both_and_compared` |
| Positions stored in R2 only | 0 | `stored_values.positions_stored_in_the_raw_file_only` |
| Positions stored in the recovered-counts file only | 0 | `stored_values.positions_stored_in_the_recovered_counts_file_only` |
| **Positions whose two values differ** | **0** | `differences.positions_whose_values_differ_counting_a_position_not_stored_as_0` |
| Nuclei with any difference | 0 | `differences.nuclei_with_any_difference` |
| Genes with any difference | 0 | `differences.genes_with_any_difference` |
| Sum of all values, R2 | 28,111,261,081 | `sum_over_the_matched_nuclei_and_genes.raw_file` |
| Sum of all values, recovered counts | 28,111,261,081 | `sum_over_the_matched_nuclei_and_genes.recovered_counts_file` |
| Nuclei whose two sums differ | 0 | `sum_over_the_matched_nuclei_and_genes.nuclei_whose_two_sums_differ` |

| Species | Donors | Nuclei of R2 | Nuclei compared | Positions that differ | Sum of the values in R2 | Sum of the recovered counts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Human | 10 | 1,034,819 | 1,034,819 | 0 | 17,589,985,383 | 17,589,985,383 |
| Macaque | 8 | 548,281 | 548,281 | 0 | 7,129,473,439 | 7,129,473,439 |
| Marmoset | 4 | 313,033 | 313,033 | 0 | 3,391,802,259 | 3,391,802,259 |

Source: JSON, `compare_R2.by_species`, and `compare_R2.by_donor` for the 22 donors, each with 0 positions that differ. Species and donor of a nucleus are those of `analysis/hmba_meta/cell_labels.parquet` of the basal-ganglia repository, by cell label; the donor that R2 itself gives differs from it for 0 of the 1,896,133 nuclei (`compare_R2.matched_nuclei_whose_donor_in_the_raw_file_is_not_the_donor_in_cell_labels`).

All 116 blocks of 16,384 nuclei were compared array against array, the rows, the columns and the stored positions of a block being the same in both files (`compare_R2.blocks`); the run took 242 seconds (entry 55). **Rule (a) holds for R2: it holds whole numbers, has the same nuclei and genes, and equals the recovered counts in every value.** Rule (b) does not apply and stop point 3 was not reached.

## Step 6. Where the word stands (report only)

Nothing was changed. The stem "distribut" was searched, in any case, by a scratch script whose text is in the log (entries 32, 37, 39; the last run is the one reported), and each occurrence was sorted by its form. Four forms answer the brief: "is distributed" (a form of "to be" at most two words before the word), "as distributed" (also inside a file or column name, as `as_distributed`), "distributed matrix", and "distributed by". The other forms are listed for completeness and are not what the brief asks: "redistribute", "distribution", "distributed" of a random quantity (Haar-distributed, log-normally distributed, uniformly distributed), and the verb of the MIT licence.

### 6.1 The review copy: `text/`, `fields/` and the cells of `tables/S13_Table.xlsx`

27 tracked files under `docs/submission/plosone/revision/text/` and `docs/submission/plosone/revision/fields/` were searched, and every cell of the two sheets of `S13_Table.xlsx` (3,657 cells with text). The texts as a reader meets them are `text/manuscript_combined.txt`, `text/S1_Text.txt`, `text/S2_Text.txt`, `fields/ABSTRACT.txt`, `fields/declarations_revised.txt` and the cells of the table. **13 places in them hold one of the forms asked for: 4 sentences of the two texts and 9 cells of S13 Table.** `S2_Text.txt` and `ABSTRACT.txt` hold none, and `declarations_revised.txt` holds only "The raw database is not redistributed." (line 90).

| # | Place | Form | The sentence |
| --- | --- | --- | --- |
| 1 | `text/S1_Text.txt`:144 | is distributed | First, the basal-ganglia atlas is distributed as a matrix of transformed values, log2(1 + v), where v is log(1 + CPM) rescaled to sum to one million, and the submitted analysis applied its normalization to those values. |
| 2 | `text/S1_Text.txt`:144 | distributed matrix | Integer counts were recovered exactly from the distributed matrix for all 1,896,133 nuclei, with every stored value reproduced, and every basal-ganglia result in this paper is recomputed from them. |
| 3 | `text/manuscript_combined.txt`:72 | distributed matrix | Expression was normalized as in the primary pair, from integer counts recovered exactly from the consortium's distributed matrix (Materials and methods). |
| 4 | `text/manuscript_combined.txt`:186 | is distributed | The atlas is distributed as a matrix of transformed values, log2(1 + v), where v is ln(1 + counts per million) rescaled to sum to one million in each nucleus. |
| 5 | `S13_Table.xlsx`, sheet S13 Table, cell P95 (row T99, column Note) | as distributed | The submitted S14 Table printed 0.519, computed on the matrix as distributed. |
| 6 | `S13_Table.xlsx`, sheet S13 Table, cell P96 (row T100, column Note) | as distributed | The submitted S14 Table printed 0.431, computed on the matrix as distributed. |
| 7 | `S13_Table.xlsx`, sheet S13 Table, cell P97 (row T101, column Note) | as distributed | The submitted S14 Table printed 0.498, computed on the matrix as distributed. |
| 8 | `S13_Table.xlsx`, sheet S13 Table, cell C181 (row T185, column Description) | as distributed | Counts recovery: integer counts recovered from the basal-ganglia matrix as distributed |
| 9 | `S13_Table.xlsx`, sheet S13 Table, cell P205 (row T209, column Note) | as distributed | Its basal-ganglia values were computed on values converted from the matrix as distributed, before the counts were recovered. |
| 10 | `S13_Table.xlsx`, sheet S13 Table, cell P206 (row T210, column Note) | as distributed | Its basal-ganglia values were computed on values converted from the matrix as distributed, before the counts were recovered. |
| 11 | `S13_Table.xlsx`, sheet S13 Table, cell P207 (row T211, column Note) | as distributed | Its basal-ganglia values were computed on values converted from the matrix as distributed, before the counts were recovered. |
| 12 | `S13_Table.xlsx`, sheet S13 Table, cell P208 (row T212, column Note) | as distributed | It checks the analysis code against the deposit on the stored values of the matrix as distributed and on values converted from them, before the counts were recovered. |
| 13 | `S13_Table.xlsx`, sheet S13 Table, cell P209 (row T213, column Note) | as distributed | Not presented elsewhere in this paper; its basal-ganglia fits were computed on the stored values of the matrix as distributed and on values converted from them, before the counts were recovered. |

Source: list 6.1 (`step6_1_review_copy.csv`), rows with `asked_for` = yes and `kind_of_file` = "text as read". A line of the two text files is a whole paragraph; the two sentences of `S1_Text.txt` line 144 stand in one paragraph.

The same sentences stand 6 more times in tracked files under `text/` that are records of the build and not text that is read:

| Place | Form | What the file is |
| --- | --- | --- |
| `text/S1_Text.diff`:150 | is distributed | the diff of the text against the second build |
| `text/S1_Text.diff`:150 | distributed matrix | the diff of the text against the second build |
| `text/apply_main_text.entries.json`:896 | distributed matrix | the entries applied to the main text (the place is in the label of an entry) |
| `text/apply_main_text.log`:109 | distributed matrix | the log of applying them |
| `text/manuscript_combined.diff`:82 | distributed matrix | the diff of the text against the second build |
| `text/manuscript_combined.diff`:232 | is distributed | the diff of the text against the second build |

Forms that the brief does not ask for, in the same files (list 6.1, `asked_for` = no): record of the build, distributed, of a random quantity: 6; record of the build, distribution: 16; record of the build, redistribute: 4; text as read, distributed, of a random quantity: 3; text as read, distribution: 11; text as read, redistribute: 1.

**An addition: the other tracked files of the review copy.** The brief names `text/`, `fields/` and the cells of S13 Table. The forms asked for also stand in 44 more places of 10 other tracked files of `docs/submission/plosone/revision/`, which a change of the wording would have to follow or leave by decision. They are sources and records of the build and the two DOCX files of `review/`:

| File | Places | Lines (for a DOCX: paragraphs) | Forms |
| --- | ---: | --- | --- |
| `inputs/MAIN_TEXT_PROPOSED.md` | 3 | 167, 500, 508 | distributed matrix x2, is distributed x1 |
| `inputs/S13_PUBLIC_CHANGES.csv` | 5 | 332, 333, 334, 335, 336 | as distributed x5 |
| `inputs/SUPPORTING_TEXT_PROPOSED.md` | 2 | 195 | distributed matrix x1, is distributed x1 |
| `review/CellWarp_PLOSONE_manuscript_markup.docx` | 2 | 32, 112 | distributed matrix x1, is distributed x1 |
| `review/CellWarp_PLOSONE_manuscript_revised.docx` | 2 | 27, 104 | distributed matrix x1, is distributed x1 |
| `tables/S13_Table_second_build_cells.csv` | 10 | 2, 3, 4, 5, 6 | as distributed x10 |
| `tables/src/build_S16.py` | 1 | 18 | as distributed x1 |
| `tables/src/build_layer2_dimension_table.py` | 5 | 21, 22, 61, 125, 126 | as distributed x5 |
| `tables/src/s13_public_changes_applied.csv` | 5 | 332, 333, 334, 335, 336 | as distributed x5 |
| `tables/src/s13_public_text.csv` | 9 | 95, 96, 97, 181, 205, 206, 207, 208, 209 | as distributed x9 |

Source: `data/revision/rv26/step6/step6_1b_other_files_of_the_review_copy.csv`, which is not one of the two lists and is not in the zip; a `git grep` gave the same files (entry 33). With the files of 6.1 that makes 105 of the 137 tracked files of the review copy searched; the 11 PDF, 16 PNG and 5 TIFF files were not, and the review PDF is built from the same manuscript text. `tables/src/s13_public_text.csv` is the source from which the cells of S13 Table are built.

### 6.2 The basal-ganglia repository: `README.md`, `DEPOSIT_DATA_MANIFEST.md`, `LICENSE`

**HEAD is `b62df80`, as expected** (2026-12-07 12:16:53 -0500 Version 2: report prose and documents corrected). The three documents were read at HEAD with `git --no-optional-locks show`, each has the bytes of the file on disk, and the status of the repository is clean (`step6_facts.json`, `basal_ganglia_repository`; entry 39). **16 occurrences in 14 sentences hold one of the forms asked for: 12 in 10 sentences of `README.md`, 3 in `DEPOSIT_DATA_MANIFEST.md`, 1 in `LICENSE`.** These files are hard-wrapped, so a sentence can run over several lines; the table gives the lines of the sentence and the line of each occurrence.

| # | File | Lines of the sentence | Line of each occurrence | Form | The sentence |
| --- | --- | --- | --- | --- | --- |
| 1 | `README.md` | 12 to 14 | 12 | is distributed | The atlas is distributed as a matrix of transformed values, log2(1 + v), where v is ln(1 + counts per million) rescaled to sum to one million in each nucleus. |
| 2 | `README.md` | 14 to 15 | 15 | as distributed | Version 1 of this record computed every statistic on that matrix as distributed. |
| 3 | `README.md` | 23 to 25 | 25 | as distributed | Version 1 stays available under its own DOI, 10.5281/zenodo.22073208, and holds the results on the matrix as distributed. |
| 4 | `README.md` | 331 to 332 | 332 | as distributed | The seven logs of version 1 were transcripts of runs on the matrix as distributed and are not in this version. |
| 5 | `README.md` | 335 to 339 | 337 (in the name `as_distributed`) | as distributed | - `rv6_bg_quoted_numbers.json` sets three columns side by side for each number it collects: `recovered_counts`, which are the values of this version; `as_distributed`, the values of version 1; and `gate3_mirror`, the values of an earlier check that rescaled the matrix value by value without recovering the counts. |
| 6 | `README.md` | 343 to 346 | 343 (in the name `mirror_as_distributed__gate1_layer1`), 344 (in the name `mirror_as_distributed__block1_w1a`), 345 | as distributed | - Two of the 27 logs, `mirror_as_distributed__gate1_layer1.log` and `mirror_as_distributed__block1_w1a.log`, are of the two Layer-1 scripts run on the matrix as distributed, in a second mirror, for the comparison with version 1; `driver.log` lists those two runs first. |
| 7 | `README.md` | 348 to 349 | 349 | as distributed | Docstrings and comments of several scripts quote results on the matrix as distributed. |
| 8 | `README.md` | 376 to 379 | 378 | as distributed | - `analysis/results/primary_human_macaque_ranking.csv` - the Human-Macaque per-type divergence ranking of version 1, computed on the matrix as distributed: 55 rows of cell type, residual magnitude and rank, most divergent `SN SOX6 Dopa` at 239.76. |
| 9 | `README.md` | 380 to 384 | 381 | as distributed | It is the one result on the matrix as distributed that this version keeps among its results, as a fixture: `gate1_layer1.py` rebuilds the ranking from the pseudobulk archive and Spearman-correlates the two on `cell_type`, recording `ranking_spearman_vs_primary`. |
| 10 | `README.md` | 400 to 403 | 402 | distributed by | The source data is the work of the **Human and Mammalian Brain Atlas (HMBA) consortium** within the **BRAIN Initiative Cell Atlas Network (BICAN)**, distributed by the **Allen Institute for Brain Science** through the Allen Brain Cell Atlas. |
| 11 | `DEPOSIT_DATA_MANIFEST.md` | 44 to 47 | 47 | as distributed | Regenerating the archives themselves, and the Layer-1 / Gate-1 arm, requires the h5ad above and, since version 2, the recovery of the integer counts from it and their normalization (README, "Rebuilding from the atlas"): the archives of version 2 were computed from that normalized matrix and not from the file as distributed. |
| 12 | `DEPOSIT_DATA_MANIFEST.md` | 152 to 154 | 153 | as distributed | Two of the 27 are of the two Layer-1 scripts run on the matrix as distributed, for comparison (README, "Known limits"). |
| 13 | `DEPOSIT_DATA_MANIFEST.md` | 154 to 156 | 155 | as distributed | The seven logs that version 1 tracked under `analysis/bg/results/` and `analysis/bg/results_mulatta/` were transcripts of runs on the matrix as distributed and are not in version 2. |
| 14 | `LICENSE` | 86 to 89 | 88 | distributed by | The source data is the work of the Human and Mammalian Brain Atlas (HMBA) consortium within the BRAIN Initiative Cell Atlas Network (BICAN), distributed by the Allen Institute for Brain Science through the Allen Brain Cell Atlas. |

Source: list 6.2 (`step6_2_basal_ganglia_repository.csv`), rows with `asked_for` = yes. Forms that the brief does not ask for (list 6.2, `asked_for` = no): another form of the verb at `LICENSE`:50; redistribute at `README.md`:199, `README.md`:412, `README.md`:419, `DEPOSIT_DATA_MANIFEST.md`:11, `DEPOSIT_DATA_MANIFEST.md`:14, `LICENSE`:5, `LICENSE`:66, `LICENSE`:99.

### 6.3 How RV5 is recorded in the inventory and in the public S13 Table

**RV5 has a row of its own in both.** In `analysis/redteam/revision/s13_inventory_closed_v2.csv` it is record 180 of 219 (line 181 of the file), number **T185**, the only record that names RV5 (in its `description` and its `note`):

| Column of the inventory | Value |
| --- | --- |
| `number` | T185 |
| `block` | E |
| `category` | Two-layer, basal ganglia |
| `description` | Counts recovery (RV5): integer counts recovered from the basal-ganglia matrix as distributed, with the gate as amended |
| `class` | descriptive |
| `status` | new |
| `label` | post hoc |
| `test_type` | Descriptive (gate on data recovery) |
| `n` | 1,896,133 nuclei |
| `statistic` | nuclei recovered exactly; stored values not reproduced; nuclei dropped |
| `value` | 1,896,133 of 1,896,133; 0; 0 |
| `source_file` | analysis/redteam/revision/rv5_bg_counts_recovery.json |
| `source_field` | gate_summary.amended_gate |
| `note` | Gate passes: True. No manuscript claim is read from RV5. |
| `membership_ground` | F4: no null (descriptive) |
| `significance_status` | outside the family |
| `significance_status_at_330` | outside the family |

In the public table, `docs/submission/plosone/revision/tables/S13_Table.xlsx`, the same row is sheet row 181, ID T185:

| Column of S13 Table | Value |
| --- | --- |
| ID | T185 |
| Category | Two-layer, basal ganglia |
| Description | Counts recovery: integer counts recovered from the basal-ganglia matrix as distributed |
| Test Type | Descriptive (check of data recovery) |
| n | 1,896,133 nuclei |
| Statistic | nuclei recovered exactly; stored values not reproduced; nuclei dropped |
| Value | 1,896,133 of 1,896,133; 0; 0 |
| Raw p | — |
| Bonferroni p (k=175) | — |
| Status | Post hoc |
| Figure/Table | S1 Text |
| Class | descriptive |
| Status in revision | new |
| Label | post hoc |
| Significance status | outside the family |
| Source file | analysis/redteam/revision/rv5_bg_counts_recovery.json |
| Source field | gate_summary.amended_gate |

The public row does not name RV5, and no cell of the public table names an RV number (0 of its cells), while 102 records of the inventory name one. Its Description drops "(RV5)" and "with the gate as amended", and its Test Type reads "Descriptive (check of data recovery)" where the inventory has "Descriptive (gate on data recovery)", which is the test type of this record alone (1 record). The public row holds the form "as distributed" (place 8 of the table of 6.1). Source: `data/revision/rv26/step6/step6_3_rv5_in_the_inventory.json`, written by the script of entry 39. Neither file was changed.

## Step 7. The JSON and the commits

`rv26_bg_raw_counts_check.json` holds what Steps 2 to 5 report: the sha256 of each file list (`lists.file_lists.<release>.sha256`), the md5 and the sha256 of each downloaded matrix (`describe_R1.md5`, `describe_R1.sha256`, `describe_R2.md5`, `describe_R2.sha256`), the rule that applied (`summary.rule`), and the parts of the stages: `lists`, `inputs`, `downloads`, `describe_R1`, `compare_R1`, `describe_R2`, `compare_R2`, `selftest_first_run`, `selftest`. One script made it, `rv26_bg_raw_counts_check.py`, in the stages that its docstring lists; each stage left a part file under `data/revision/rv26/`, and the stage `collect` joined them (entry 61; it was run again with the script as it is committed, entry 73, and wrote the same bytes). The script, the JSON, this file and the command log are committed together, after the commit of the plan block (Step 1). The zip holds this file, the script, the JSON, the 12 files of entries cut from the file lists, the two lists of Step 6 and the command log.

## Additions and departures

Each is named here so that nothing in the record has to be found by reading the log.

1. **The download of R1 was not one plain run of `curl -C -`** (3.1): a slow first transfer was stopped and the same command resumed it; a probe requested the last 163,888,519 bytes of R1 a second time and wrote them nowhere; the first command carried retry options and the second a floor on the rate. All requests went to the one host that the brief allows, as GET or HEAD.
2. **Entry 10 listed no release folder**: its `tr` call did not split the XML. Entry 11 read the folders with `grep -o`. No request was lost.
3. **The ETag check is an addition** (2.5, 3.1, 5.1): for the analysed matrix, R1 and R2 the script computed the ETag that S3 gives an object uploaded in parts and compared it with the ETag of the HEAD response. All three are equal, with parts of 8 MiB.
4. **The checksums of the two matrices were computed a second time**, by `md5` and `shasum` outside the script (entry 64): the md5 and the sha256 of R1 and of R2 are those of the JSON, and so is the md5 of the recovered-counts file.
5. **The self-test is an addition.** The comparison code was run on small made-up files with planted differences (nuclei and genes added and removed, values changed, positions dropped and added, rows and columns reordered): 108 checks, 0 failed, before any value of R1 had been read (entry 22; JSON: `selftest_first_run`). It was extended while R2 was being downloaded and run again before any value of R2 had been read: 124 checks, 0 failed (entry 45; JSON: `selftest`). Between the two, one run stopped with an error in a table that had just been added (entry 44); it was corrected and run again.
6. **The script was changed after R1 had been described**, and its docstring says when. The count of values that are not bit-identical as float64 came after the description of R1 (entry 31) and before any comparison of it. The tables by species and donor were limited to a comparison of counts after the trial on the first 20,000 nuclei (entry 35) and before the comparison of all nuclei (entry 36). The lists of what is in one file only, two tables of nuclei by donor, their self-test, the stage `downloads` and the reading of a categorical column came while R2 was being downloaded, before any value of it had been read. After the JSON had been collected (entry 61) the stage `collect` was made to print the path of the JSON with ~ and the docstring was completed; the stage was then run again and wrote the same bytes (entry 73: 114,223 bytes, md5 `1a88d791bc67fa30d0a22d9829d2ec9f`, before and after). None of these changes how two values are compared or counted under rule (c) or under rules (a) and (b). The Write and Edit calls on the script, each with the entry that had run last before it, are in the closing block of the log.
7. **Two transforms that the plan does not name** were compared with R1 (4.2), the two stages of the forward transform of RV5. R1 is neither.
8. **Requests not made.** HEAD requests went to the four files of the table only. The matrices of versions 20250531 and 20260331 were not requested, and L2 was not downloaded: the brief names R1 and R2. Whether L2 holds the values of L1 is therefore not known; their bytes differ (2.2).
9. **Step 6 lists more than the brief asks** (the forms not asked for, the records of the build, the other tracked files of the review copy), each marked as such. Its script ran three times (entries 32, 37, 39), and the last run is the one reported. The first run marked 45 occurrences as asked for where the last marks 35 in the same three sections: the first version of the script had sorted 9 statistical uses of the word and the verb of the licence text at `LICENSE`:50 among the forms asked for. It also gave other lines for 4 sentences of `DEPOSIT_DATA_MANIFEST.md` and `README.md`, which are hard-wrapped, and it did not search the other tracked files of the review copy. The second run marked what the last marks and gave other lines for 11 places in 4 files that are not prose (`apply_main_text.entries.json`, `build_S16.py`, `build_layer2_dimension_table.py`, `s13_public_changes_applied.csv`), which the last version corrected.
10. **Two small failures of commands**, neither of which touched a file: `cat -A` is not an option of this system (entry 7, a look at an earlier commit message), and a check of the typed constants first looked for a heading that the brief words otherwise (corrected, entry 52).
11. **The command log was kept in the scratch folder for its first 8 entries** and copied into the clone by entry 8, after the commit of the plan block, so that the commit of Step 1 was made in a tree that held nothing new but the block. The entries are the same; none was lost.
12. **Species and donor** of the tables of 5.4 come from `analysis/hmba_meta/cell_labels.parquet` of the basal-ganglia repository, which was read and not written.
13. **No window application was started**, as rule 2 says; the folders of the outputs were not opened in the Finder.

What was not done: no text, table, figure, result file or deposit document was changed; nothing was written in the basal-ganglia repository; no basal-ganglia value was recomputed; nothing was pushed, fetched or tagged; no package was installed.

## What is left in `data/revision/rv26/`

| Item | Files | Bytes | What it is |
| --- | ---: | ---: | --- |
| `part_*.json` | 11 | 193,050 | the part files of the stages, from which the JSON is collected |
| `HMBA-10xMultiome-BG-Aligned-raw.h5ad` | 1 | 17,163,888,519 | R1 |
| `HMBA-10xMultiome-BG-Cross-Species-raw.h5ad` | 1 | 15,393,010,459 | R2 |
| `heads` | 11 | 4,170 | the responses to the HEAD requests and the headers of the GET responses |
| `manifest_entries` | 12 | 56,932 | the entries of the dataset cut from each list (in the zip) |
| `manifests` | 26 | 4,950,312 | the listing of `releases/` and the 12 file lists, each with its response headers |
| `selftest` | 5 | 169,993,770 | the made-up files of the self-test |
| `step6` | 5 | 55,529 | the lists of Step 6 (two of them in the zip) |
| **total** | **72** | **32,732,152,741** | 32.73 GB |

Source: entry 89. The folder is ignored by git. The two matrices, 17,163,888,519 and 15,393,010,459 bytes, are left as the brief says, until the adviser says they can go.

## The two checks, and the basal-ganglia repository

|  | pytest | validate.py | Entry |
| --- | --- | --- | --- |
| Before the first step | 195 passed | 232 of 232, 0 failed, 0 errors | 2 |
| After the last step | 195 passed | 232 of 232, 0 failed, 0 errors | 89 |

The checks after the last step were run in the entry that wrote this file as it is committed (entry 89), before the commit of the four files; the script that follows the commit runs both once more on the tip, and the message for the adviser gives that result.

Both were run with `-p no:cacheprovider` and `PYTHONDONTWRITEBYTECODE=1`. After the last step the basal-ganglia repository is at `b62df80` with a clean status, and none of its files is newer than the first command of this brief (entry 89).
