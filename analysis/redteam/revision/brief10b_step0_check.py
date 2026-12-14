#!/usr/bin/env python3
"""Brief 10B, Step 0, items 3 and 4: the signed-off review copy, checked before any canonical file changes.

Reads only. Writes one record beside itself, brief10b_step0_check.txt, and prints it.

Item 3. The three review texts must have the md5 that the brief gives, and the signed-off review DOCX must have
the md5 that the brief gives, with a part word/document.xml of the md5 and the size that the brief gives.

Item 4. promotion_file_map.csv (the table of the 10B lookup, written at fa7ec98) must still describe the review
copy: for each of its 48 rows the review file must exist. Where the bytes of a review file have changed since the
lookup, the file is taken as it is now and the new md5 is recorded here. The canonical file of a row, where the
row names one, must still be the file of the lookup (the canonical files have not been touched since).

The only constants are the values of the brief. Exit status 0: Step 0, items 3 and 4, hold. Exit status 1: stop
point 1.
"""
import csv
import hashlib
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
REVISION = ROOT / "docs" / "submission" / "plosone" / "revision"
MAP = HERE / "promotion_file_map.csv"
OUT = HERE / "brief10b_step0_check.txt"

# The values of the brief (Step 0, item 3).
TEXT_MD5 = {
    "text/manuscript_combined.txt": "ee8684e72ff9a921ac9267548789e913",
    "text/S1_Text.txt": "4b9bb5dc2df279e01ba32a94949afd0d",
    "text/S2_Text.txt": "9d5da1fe9b2ac8e74d5548990ac3ae83",
}
DOCX = "review/CellWarp_PLOSONE_manuscript_revised.docx"
DOCX_MD5 = "46d70bb704051d70058cacf77c20aae7"
PART = "word/document.xml"
PART_MD5 = "063d25589c7d1c1aed55210ebe310c69"
PART_BYTES = 154309
ROWS_EXPECTED = 48


def md5(data):
    return hashlib.md5(data).hexdigest()


def tracked(paths):
    out = subprocess.run(["git", "ls-files", "--"] + paths, cwd=ROOT, capture_output=True, text=True, check=True)
    return set(out.stdout.split("\n"))


def last_commit(path):
    out = subprocess.run(["git", "log", "-1", "--format=%h %ad", "--date=short", "--", path], cwd=ROOT,
                         capture_output=True, text=True, check=True)
    return out.stdout.strip()


def main():
    lines = []
    failures = []

    def say(text=""):
        lines.append(text)

    tip = subprocess.run(["git", "log", "-1", "--format=%h"], cwd=ROOT, capture_output=True, text=True,
                         check=True).stdout.strip()
    say("Brief 10B, Step 0, items 3 and 4. Written by analysis/redteam/revision/brief10b_step0_check.py.")
    say("Tip of the clone when the check ran: %s." % tip)
    say()
    say("Item 3. The review texts and the signed-off review DOCX (paths under docs/submission/plosone/revision/).")
    for rel, want in TEXT_MD5.items():
        data = (REVISION / rel).read_bytes()
        got = md5(data)
        ok = got == want
        if not ok:
            failures.append("md5 of %s is %s, the brief gives %s" % (rel, got, want))
        say("  %-32s %9d bytes  md5 %s  %s" % (rel, len(data), got, "as the brief gives it" if ok else
                                                "NOT the md5 of the brief (%s)" % want))
    data = (REVISION / DOCX).read_bytes()
    got = md5(data)
    ok = got == DOCX_MD5
    if not ok:
        failures.append("md5 of the review DOCX is %s, the brief gives %s" % (got, DOCX_MD5))
    say("  %-32s %9d bytes  md5 %s  %s" % ("review/..._manuscript_revised.docx", len(data), got,
                                            "as the brief gives it" if ok else "NOT the md5 of the brief"))
    with zipfile.ZipFile(REVISION / DOCX) as archive:
        names = archive.namelist()
        part = archive.read(PART)
    got = md5(part)
    ok = got == PART_MD5 and len(part) == PART_BYTES
    if not ok:
        failures.append("part %s: md5 %s and %d bytes, the brief gives %s and %d" % (PART, got, len(part), PART_MD5,
                                                                                 PART_BYTES))
    say("  its part %-23s %9d bytes  md5 %s  %s" % (PART, len(part), got,
                                                    "as the brief gives it (md5 and bytes)" if ok else
                                                    "NOT as the brief gives it"))
    say("  the DOCX holds %d parts." % len(names))
    say()

    with open(MAP, newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    say("Item 4. promotion_file_map.csv against the review copy as it is now: %d rows." % len(rows))
    if len(rows) != ROWS_EXPECTED:
        failures.append("the map has %d rows, the brief says %d" % (len(rows), ROWS_EXPECTED))
    review_paths = [row["review_path"] for row in rows]
    is_tracked = tracked(review_paths)
    missing = 0
    changed = []
    canonical_changed = []
    for row in rows:
        path = ROOT / row["review_path"]
        if not path.is_file():
            missing += 1
            failures.append("review file missing: %s" % row["review_path"])
            continue
        data = path.read_bytes()
        got = md5(data)
        if got != row["review_md5"] or len(data) != int(row["review_bytes"]):
            changed.append((row, len(data), got))
        if row["canonical_file"] != "new":
            cdata = (ROOT / row["canonical_file"]).read_bytes()
            if md5(cdata) != row["canonical_md5"]:
                canonical_changed.append(row["canonical_file"])
    say("  review files that exist: %d of %d; tracked: %d of %d." % (len(rows) - missing, len(rows),
                                                                 sum(1 for p in review_paths if p in is_tracked),
                                                                 len(rows)))
    say("  review files whose bytes are those of the lookup: %d; changed since the lookup: %d."
        % (len(rows) - missing - len(changed), len(changed)))
    for row, size, got in changed:
        say("    %s (%s, %s)" % (row["review_path"][len("docs/submission/plosone/revision/"):], row["kind"],
                                 row["item"]))
        say("      at the lookup %9s bytes  md5 %s" % (row["review_bytes"], row["review_md5"]))
        say("      now           %9d bytes  md5 %s  (last commit of the file: %s)" % (size, got,
                                                                                     last_commit(row["review_path"])))
    with_canonical = [row for row in rows if row["canonical_file"] != "new"]
    say("  rows with a canonical file: %d; rows marked new: %d." % (len(with_canonical),
                                                                 len(rows) - len(with_canonical)))
    say("  canonical files whose bytes are no longer those of the lookup: %d." % len(canonical_changed))
    for name in canonical_changed:
        failures.append("canonical file changed since the lookup: %s" % name)
        say("    %s" % name)
    by_kind = {}
    for row in rows:
        by_kind.setdefault(row["kind"], [0, 0])
        by_kind[row["kind"]][0] += 1
    for row, _size, _got in changed:
        by_kind[row["kind"]][1] += 1
    say("  by kind (rows, of them changed since the lookup): " + "; ".join(
        "%s %d, %d" % (kind, n, c) for kind, (n, c) in sorted(by_kind.items())))
    say()
    if failures:
        say("RESULT: Step 0, items 3 and 4, do NOT hold (%d findings):" % len(failures))
        for failure in failures:
            say("  - " + failure)
    else:
        say("RESULT: Step 0, items 3 and 4, hold. The files that changed since the lookup are taken as they are now.")
    text = "\n".join(lines) + "\n"
    OUT.write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
