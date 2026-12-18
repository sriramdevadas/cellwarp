# Brief 11, Part 5.7: the values that the manifest's table of versions needs for the release of December 2026

Written on 17 December 2026, after the release commit of the closing step of brief 11 and before anything was made public. It replaces the note of 14 December 2026, which gave the values of the release commit `0ed4547`: that release was never uploaded or published. A commit cannot hold its own name, so these values are not in the release commit. Part 9 of brief 11 enters them in `DEPOSIT_MANIFEST.md` after publication, with the day of publication, which is not known yet and is not in this note.

Every value was read by script from the three archives as they lie in `~/Downloads/`, from the listing and from the two repositories, and each was compared with the stored checks of Steps 5 and 6 of the closing step of brief 11 (`RESULTS_brief11_close.md` names them). No value was typed.

## The release commit

| | |
|---|---|
| commit | `62ce95f8fd8833be7b8cda702c81495221ea1464` (short `62ce95f`) |
| date of the commit | 2026-12-17 23:12:47 -0500 |
| tracked files (`git ls-files`) | 1,742 |
| listing | `deposit_listing_62ce95f.csv`, 1,742 rows, sha256 `9f4531c0259c1c8306ca08c1a7a49e7f7e142c1362101f96487bf010a8a8a452`; it is kept beside this note |
| written with | git version 2.50.1 (Apple Git-155) |

The commit of the basal-ganglia repository, which has no remote: `30fca3c92afa34712fe64597e99c0783c2db5345` (short `30fca3c`), 2026-12-17 23:27:53 -0500.

## The three archives

| | CODE, version 4 | DATA, version 3 | basal-ganglia record, version 2 |
|---|---|---|---|
| version DOI, reserved | 10.5281/zenodo.25196279 | 10.5281/zenodo.25196340 | 10.5281/zenodo.25124411 |
| built from | `62ce95f` | `62ce95f` | `30fca3c` of its own repository |
| file | `cellwarp-code-62ce95f.zip` | `cellwarp-data-62ce95f.zip` | `cellwarp-basal-ganglia-30fca3c.zip` |
| files | 1,742 | 729 | 113 |
| entries of the zip | 1,916 (1,742 files and 174 folders) | 850 (729 files and 121 folders) | 123 (113 files and 10 folders) |
| wrapper folder | `cellwarp-code-62ce95f/` | `cellwarp-data-62ce95f/` | `cellwarp-basal-ganglia-30fca3c/` |
| bytes | 188,378,470 | 137,806,064 | 104,348,656 |
| md5 | `a09d4d4d40ba21620cee42ca07846b48` | `8335733a59e91dfdab46089d0ff6c8b7` | `d614123474899f53d48e1c1fe00b0fce` |
| sha256 | `88e242a7f26bd5a286945a297d42151d220e10df6ccba530dc725a267c967653` | `89ce29a14b42522c4cd3b44eef4e32b490be2c9855275762a52223a23c36edad` | `e29a5c0ed3ee5561527e4c60497fbfb920d39a9f1420c3fe58b743c6df5e9d04` |
| bytes of the files, unpacked | 322,526,534 | 208,672,361 | 143,190,418 |
| comment of the zip | the commit | the commit | the commit |

The DATA selection by top folder: `output/` 435 (440 tracked, less the 5 `.gitkeep` placeholders), `figures/` 166, `analysis/` 128.

## The column of this release, in the form of the manifest's table

```
                     release of December 2026
  commit             62ce95f
  published          (the day of publication, entered in Part 9)
  CODE entries       1,742 (git ls-files)
  CODE version DOI   10.5281/zenodo.25196279
  CODE wrapper dir   cellwarp-code-62ce95f/
  CODE zip bytes     188,378,470
  CODE zip md5       a09d4d4d40ba21620cee42ca07846b48
  DATA entries       729
    output/          435 (440 tracked - 5)
    figures/         166
    analysis/        128
  DATA version DOI   10.5281/zenodo.25196340
  DATA wrapper dir   cellwarp-data-62ce95f/
  DATA zip bytes     137,806,064
  DATA zip md5       8335733a59e91dfdab46089d0ff6c8b7
```

The table of the manifest has no rows for the wrapper, the bytes and the md5 of a DATA archive; the last three lines are given for the commit of Part 9 to place.

## How the table counts

The "entries" of the manifest's table are files: 1,097 for CODE v3 is the count of `git ls-files`. A zip that `git archive` writes also holds one entry for each folder, so a tool that counts the entries of the zip gives 1,916 for the CODE archive, 850 for the DATA archive and 123 for the archive of the basal-ganglia record. Both counts are in the table above.

## The places of the manifest that wait for these values

Line numbers are those of `DEPOSIT_MANIFEST.md` at the release commit; each was found by its words.

- line 7: the head, on CODE: the commit and the day in the place of "the release commit named in the archive's file name" and "released in December 2026".
- line 8: the head, on DATA: the same.
- line 9: the head, on the basal-ganglia record: the commit of that repository and the day.
- line 11: the sentence that says the day is entered after publication.
- line 32: CODE record, what it holds: the count of files of v4.
- line 80: DATA record, counts: the files of v3.
- line 91: basal-ganglia record: the commit and the archive of v2.
- line 233: the table of versions: a column for this release (the heading of the table then no longer says "before December 2026").
- line 251: the list of the archives with md5 and entries: the three archives of this release.
- line 287: the subsection on this release: its last paragraph says that these values are entered later.

## Not known before publication

The day of publication of each of the three versions, and what DataCite gives for the three version DOIs and for the DOI of all versions of the basal-ganglia record (10.5281/zenodo.22073207, which did not resolve on 14 December 2026 with one version published).
