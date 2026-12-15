# Brief 11, Part 5.7: the values that the manifest's table of versions needs for the release of December 2026

Written on 14 December 2026, after the release commit and before anything was made public. A commit cannot hold its own name, so these values are not in the release commit. Part 9 of brief 11 enters them in `DEPOSIT_MANIFEST.md` after publication, with the day of publication, which is not known yet and is not in this note.

Every value was read by script from the three archives as they lie in `~/Downloads/`, from the listing and from the two repositories, and each was compared with the stored checks of Parts 4 and 5 (`RESULTS_brief11.md` names them). No value was typed.

## The release commit

| | |
|---|---|
| commit | `0ed454728786ecf35df4e350716aae80f74d5291` (short `0ed4547`) |
| date of the commit | 2026-12-14 17:57:26 -0500 |
| tracked files (`git ls-files`) | 1,729 |
| listing | `deposit_listing_0ed4547.csv`, 1,729 rows, sha256 `64474ffd0729f2c921d180abd0ce0a6f0caf30b67780af4a6cf89ae12b20073b`; it is kept beside this note |
| written with | git version 2.50.1 (Apple Git-155) |

The commit of the basal-ganglia repository, which has no remote: `1dc82631066ba86173f5cbbedecc455e1a68499a` (short `1dc8263`), 2026-12-14 18:16:22 -0500.

## The three archives

| | CODE, version 4 | DATA, version 3 | basal-ganglia record, version 2 |
|---|---|---|---|
| version DOI, reserved | 10.5281/zenodo.25196279 | 10.5281/zenodo.25196340 | 10.5281/zenodo.25124411 |
| built from | `0ed4547` | `0ed4547` | `1dc8263` of its own repository |
| file | `cellwarp-code-0ed4547.zip` | `cellwarp-data-0ed4547.zip` | `cellwarp-basal-ganglia-1dc8263.zip` |
| files | 1,729 | 729 | 113 |
| entries of the zip | 1,903 (1,729 files and 174 folders) | 850 (729 files and 121 folders) | 123 (113 files and 10 folders) |
| wrapper folder | `cellwarp-code-0ed4547/` | `cellwarp-data-0ed4547/` | `cellwarp-basal-ganglia-1dc8263/` |
| bytes | 187,320,714 | 137,806,064 | 104,348,646 |
| md5 | `4f37d5a95ad8fb6e7a59a8f08cda85d0` | `4a131c3457184d349506fd92adb8f68e` | `5f6a639b82cc22a104c98626840dcfba` |
| sha256 | `b42ce7eaacf6be3a9ba86c76d8eb8c11e3dd41499c12c68783f9bd5edbc8e523` | `5cb38fd0a1c956ce6f82d6f1888a979a890570e4b3c5749dc5b1dfb884d2b3e0` | `c419d3a9204529298e62a28fcba956df5e4d509b457bd03ac8ca765e54b579f5` |
| bytes of the files, unpacked | 317,807,718 | 208,672,361 | 143,190,404 |
| comment of the zip | the commit | the commit | the commit |

The DATA selection by top folder: `output/` 435 (440 tracked, less the 5 `.gitkeep` placeholders), `figures/` 166, `analysis/` 128.

## The column of this release, in the form of the manifest's table

```
                     release of December 2026
  commit             0ed4547
  published          (the day of publication, entered in Part 9)
  CODE entries       1,729 (git ls-files)
  CODE version DOI   10.5281/zenodo.25196279
  CODE wrapper dir   cellwarp-code-0ed4547/
  CODE zip bytes     187,320,714
  CODE zip md5       4f37d5a95ad8fb6e7a59a8f08cda85d0
  DATA entries       729
    output/          435 (440 tracked - 5)
    figures/         166
    analysis/        128
  DATA version DOI   10.5281/zenodo.25196340
  DATA wrapper dir   cellwarp-data-0ed4547/
  DATA zip bytes     137,806,064
  DATA zip md5       4a131c3457184d349506fd92adb8f68e
```

The table of the manifest has no rows for the wrapper, the bytes and the md5 of a DATA archive; the last three lines are given for the commit of Part 9 to place.

## How the table counts

The "entries" of the manifest's table are files: 1,097 for CODE v3 is the count of `git ls-files`. A zip that `git archive` writes also holds one entry for each folder, so a tool that counts the entries of the zip gives 1,903 for the CODE archive, 850 for the DATA archive and 123 for the archive of the basal-ganglia record. Both counts are in the table above.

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
