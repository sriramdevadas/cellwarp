#!/usr/bin/env python3
"""
Write the upload set of the revised paper: the files for the journal under the journal's names.

Engineer brief 10B, Step 8. Paper PONE-D-26-42571, major revision.

Reads
    docs/submission/plosone/upload_map.csv        one row a file: canonical path, name for upload, item
    docs/submission/plosone/promotion_map.csv     the review file that each canonical file is a byte copy of
Writes
    docs/submission/plosone/upload/<name>         a byte copy of each canonical file under its upload name
    docs/submission/plosone/upload_manifest.csv   item, name, bytes, md5, source: the copies, and the two
                                                  DOCX files of the folder as they were built

The folder is not tracked (.gitignore). The map, this script and the manifest are.

The two DOCX files are neither copied nor built here. They are built into the folder by

    docs/submission/plosone/build_manuscript_docx.py
        CellWarp_PLOSONE_manuscript.docx, the manuscript
    docs/submission/plosone/revision/review/src/build_markup_docx.py
        CellWarp_PLOSONE_manuscript_tracked_changes.docx, the manuscript with the changes marked

and the manifest lists them with their bytes and md5 as built. A DOCX is a zip whose container
carries the time of the build: build one again and the md5 of the file changes, though its parts
do not, and this script has to be run again for the manifest to follow.

Checks. The script stops if one fails, and then writes no manifest.
  * Every row of the map names a canonical file of the promotion map, with the item of that
    row; its upload name is the name of the review file, and follows from the item (Fig 1 is
    Fig1, S1 Table is S1_Table).
  * Every canonical file has the bytes of its review file, so that each copy is the file of the
    review copy: the file that the author signed off on 13 December 2026 or, for S1 Text and
    S2 Text, that file with the corrections that he approved on 17 December.
  * The two DOCX files are in the folder, and the part word/document.xml of the manuscript is
    the part that the author approved on 17 December 2026 (APPROVED_DOCUMENT_PART_MD5 below):
    that of the review DOCX that he signed off, with the two corrections of the closing step
    of brief 11 and no other difference (rule 5 of the plan block of brief 10B, as the
    amendment of 2026-12-17 to the block "Brief 11, closing step" restates it).
  * After copying, every copy has the bytes of its source, and the folder holds no other file
    (a file whose name begins with a dot is not counted and is named in the output).

The cover letter and the response to the reviewers are written outside the repository and are
not part of the set.

Usage:  python build_upload_set.py            copy, and write the manifest
        python build_upload_set.py --check    copy nothing and write nothing; exit status 1 unless
                                              the folder is the set that the manifest records
"""

import argparse
import csv
import hashlib
import shutil
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent.parent.parent
UPLOAD = HERE / "upload"
UPLOAD_MAP = HERE / "upload_map.csv"
PROMOTION_MAP = HERE / "promotion_map.csv"
MANIFEST = HERE / "upload_manifest.csv"
DOCUMENT_PART = "word/document.xml"
# The md5 of the document part as the author approved it on 17 December 2026: the part word/document.xml of
# the review file that he signed off on 13 December, with the two corrections of 17 December (lines 188 and
# 352 of the manuscript) and no other difference. Rule 5 of the plan block of brief 10B, as the amendment of
# 2026-12-17 to the block "Brief 11, closing step" restates it (analysis/redteam/revision/PLAN.md).
# docs/submission/plosone/build_manuscript_docx.py holds the same value.
APPROVED_DOCUMENT_PART_MD5 = "fb609009f6a651efd0d7bacabc00303f"

# The two files that are built into the folder: name, item, the script that builds it.
BUILT = (
    ("CellWarp_PLOSONE_manuscript.docx", "manuscript",
     "docs/submission/plosone/build_manuscript_docx.py"),
    ("CellWarp_PLOSONE_manuscript_tracked_changes.docx", "manuscript with the changes marked",
     "docs/submission/plosone/revision/review/src/build_markup_docx.py"),
)
MAP_COLUMNS = ["canonical_path", "upload_name", "item"]
MANIFEST_COLUMNS = ["item", "name", "bytes", "md5", "source"]


def fail(message):
    sys.exit("build_upload_set: STOPPED: " + message)


def md5(data):
    return hashlib.md5(data).hexdigest()


def read_csv(path, columns):
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames != columns:
            fail("%s has the columns %s, not %s" % (path.name, reader.fieldnames, columns))
        return list(reader)


def read_map():
    """The rows of the upload map, each held against the promotion map."""
    rows = read_csv(UPLOAD_MAP, MAP_COLUMNS)
    with PROMOTION_MAP.open(newline="", encoding="utf-8") as fh:
        promoted = {row["canonical_path"]: row for row in csv.DictReader(fh)}
    for row in rows:
        source = promoted.get(row["canonical_path"])
        if source is None:
            fail("%s is not a canonical file of the promotion map" % row["canonical_path"])
        if source["item"] != row["item"]:
            fail("%s is %s in the promotion map and %s in the upload map"
                 % (row["canonical_path"], source["item"], row["item"]))
        if Path(source["review_path"]).name != row["upload_name"]:
            fail("the upload name %s is not the name of the review file %s"
                 % (row["upload_name"], source["review_path"]))
        stem = row["item"].replace(" ", "") if row["item"].startswith("Fig ") else row["item"].replace(" ", "_")
        if Path(row["upload_name"]).stem != stem:
            fail("the upload name %s does not follow from the item %s" % (row["upload_name"], row["item"]))
        canonical, review = REPO_ROOT / row["canonical_path"], REPO_ROOT / source["review_path"]
        for path in (canonical, review):
            if not path.is_file():
                fail("missing: %s" % path.relative_to(REPO_ROOT))
        if canonical.read_bytes() != review.read_bytes():
            fail("%s does not have the bytes of its review file %s; "
                 "docs/submission/plosone/promote_review_copy.py --check names every such file"
                 % (row["canonical_path"], source["review_path"]))
    names = [row["upload_name"] for row in rows] + [name for name, _, _ in BUILT]
    if len(set(names)) != len(names):
        fail("an upload name stands twice: %s" % sorted(n for n in set(names) if names.count(n) > 1))
    return rows


def check_built():
    """The two DOCX files must be in the folder; the manuscript must hold the approved document part."""
    for name, _, builder in BUILT:
        if not (UPLOAD / name).is_file():
            fail("%s is not in %s; build it with %s" % (name, UPLOAD.relative_to(REPO_ROOT), builder))
    with zipfile.ZipFile(UPLOAD / BUILT[0][0]) as built:
        if md5(built.read(DOCUMENT_PART)) != APPROVED_DOCUMENT_PART_MD5:
            fail("the part %s of %s is not the part that the author approved on 17 December 2026 (md5 %s): "
                 "rule 5 of the plan block of brief 10B, as the amendment of 2026-12-17 to the block "
                 '"Brief 11, closing step" restates it (analysis/redteam/revision/PLAN.md)'
                 % (DOCUMENT_PART, BUILT[0][0], APPROVED_DOCUMENT_PART_MD5))


def folder_rows(rows):
    """The manifest as the folder gives it: the two DOCX files first, then the copies in the order of the map."""
    out = []
    for name, item, builder in BUILT:
        data = (UPLOAD / name).read_bytes()
        out.append({"item": item, "name": name, "bytes": str(len(data)), "md5": md5(data),
                    "source": "built by " + builder})
    for row in rows:
        copy = UPLOAD / row["upload_name"]
        if not copy.is_file():
            fail("%s is not in the folder" % row["upload_name"])
        data = copy.read_bytes()
        if data != (REPO_ROOT / row["canonical_path"]).read_bytes():
            fail("%s does not have the bytes of %s" % (row["upload_name"], row["canonical_path"]))
        out.append({"item": row["item"], "name": row["upload_name"], "bytes": str(len(data)),
                    "md5": md5(data), "source": row["canonical_path"]})
    return out


def others(rows):
    """What the folder holds beside the set: other files and folders, and files whose name begins with a dot."""
    expected = {row["upload_name"] for row in rows} | {name for name, _, _ in BUILT}
    names = sorted(path.name for path in UPLOAD.iterdir())
    return ([n for n in names if n not in expected and not n.startswith(".")],
            [n for n in names if n.startswith(".")])


def main(argv=None):
    parser = argparse.ArgumentParser(description="Write the upload set of the revised paper.")
    parser.add_argument("--check", action="store_true",
                        help="copy nothing and write nothing; compare the folder with the manifest")
    args = parser.parse_args(argv)

    rows = read_map()
    if not UPLOAD.is_dir():
        fail("%s is not there; the two DOCX files are built into it first" % UPLOAD.relative_to(REPO_ROOT))
    check_built()

    written = same = 0
    if not args.check:
        for row in rows:
            source, copy = REPO_ROOT / row["canonical_path"], UPLOAD / row["upload_name"]
            if copy.is_file() and copy.read_bytes() == source.read_bytes():
                same += 1
            else:
                shutil.copyfile(source, copy)
                written += 1

    manifest = folder_rows(rows)
    other, hidden = others(rows)
    if other:
        fail("the folder holds what is not part of the set: %s" % ", ".join(other))

    if args.check:
        recorded = read_csv(MANIFEST, MANIFEST_COLUMNS) if MANIFEST.is_file() else None
        if recorded is None:
            fail("%s is not there" % MANIFEST.relative_to(REPO_ROOT))
        if recorded != manifest:
            differ = [m["name"] for m, r in zip(manifest, recorded) if m != r]
            fail("the folder is not the set that the manifest records (%d rows against %d; rows that differ: %s)"
                 % (len(manifest), len(recorded), ", ".join(differ) or "none of those compared"))
        print("CHECK OK: %d of %d files of the folder are those of the manifest: %d byte copies of their "
              "canonical files, and %d DOCX files as built" % (len(manifest), len(recorded), len(rows), len(BUILT)))
    else:
        with MANIFEST.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=MANIFEST_COLUMNS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(manifest)
        print("copies: %d written, %d already there with the bytes of their source; each is the file of the "
              "review copy" % (written, same))
        print("built files found: %s" % ", ".join(name for name, _, _ in BUILT))
        print("wrote %s: %d rows, %d bytes in all"
              % (MANIFEST.relative_to(REPO_ROOT), len(manifest), sum(int(m["bytes"]) for m in manifest)))
    if hidden:
        print("files whose name begins with a dot, not part of the set: %s" % ", ".join(hidden))
    return 0


if __name__ == "__main__":
    sys.exit(main())
