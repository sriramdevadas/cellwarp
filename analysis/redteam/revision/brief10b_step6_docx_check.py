#!/usr/bin/env python3
"""Brief 10B, Step 6.4: the clean DOCX of the upload folder against the review DOCX signed off.

Reads docs/submission/plosone/upload/CellWarp_PLOSONE_manuscript.docx, which
docs/submission/plosone/build_manuscript_docx.py builds (the folder is not tracked), and
docs/submission/plosone/revision/review/CellWarp_PLOSONE_manuscript_revised.docx, the review
DOCX that the author signed off. Writes brief10b_step6_docx_check.txt beside this file: the
two checks of the entry point on the canonical text, every part of the two packages with its
bytes and md5, and whether the part word/document.xml is the same in both. It builds nothing.

The md5 of the clean DOCX as a file is not written here: the zip container carries the time
of the build, so that md5 changes with every build while the parts do not. The manifest of
the upload set (Step 8) holds it as built. With that left out, a second build followed by a
second run of this script writes the same bytes.

Exit status 1 if the document part differs, or if the review DOCX or its document part does
not have the md5 that the brief gives (Step 0.3).
"""
import hashlib
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).with_name("brief10b_step6_docx_check.txt")
PLOS = "docs/submission/plosone/"
CLEAN = PLOS + "upload/CellWarp_PLOSONE_manuscript.docx"
REVIEW = PLOS + "revision/review/CellWarp_PLOSONE_manuscript_revised.docx"
CANONICAL_TEXT = PLOS + "manuscript_combined.txt"
REVIEW_TEXT = PLOS + "revision/text/manuscript_combined.txt"
PIN = "reproduce/MANUSCRIPT_MD5"
PART = "word/document.xml"
# Step 0.3 of the brief
REVIEW_MD5 = "46d70bb704051d70058cacf77c20aae7"
PART_MD5 = "063d25589c7d1c1aed55210ebe310c69"
PART_BYTES = 154309


def md5(data):
    return hashlib.md5(data).hexdigest()


def parts(path):
    with zipfile.ZipFile(ROOT / path) as package:
        return [(info.filename, package.read(info)) for info in package.infolist()]


def yes(condition):
    return "yes" if condition else "NO"


def main():
    if not (ROOT / CLEAN).is_file():
        sys.exit(f"{CLEAN} is not there; build it with {PLOS}build_manuscript_docx.py")
    review_bytes = (ROOT / REVIEW).read_bytes()
    text = (ROOT / CANONICAL_TEXT).read_bytes()
    pins = dict(reversed(line.split()) for line in (ROOT / PIN).read_text(encoding="utf-8").splitlines()
                if len(line.split()) == 2)
    review, clean = parts(REVIEW), parts(CLEAN)
    names_same = [n for n, _ in review] == [n for n, _ in clean]
    r, c = dict(review), dict(clean)
    ok_review = md5(review_bytes) == REVIEW_MD5
    ok_part = md5(r[PART]) == PART_MD5 and len(r[PART]) == PART_BYTES
    equal = c.get(PART) == r[PART]

    out = ["Brief 10B, Step 6.4: the clean DOCX against the review DOCX that the author signed off",
           "",
           f"canonical manuscript: {CANONICAL_TEXT}, md5 {md5(text)}",
           f"    the md5 that {PIN} pins for it: {pins.get(CANONICAL_TEXT)}: {yes(pins.get(CANONICAL_TEXT) == md5(text))}",
           f"    the bytes of {REVIEW_TEXT}, which the builder reads: {yes((ROOT / REVIEW_TEXT).read_bytes() == text)}",
           f"review DOCX: {REVIEW}, {len(review_bytes):,} bytes, md5 {md5(review_bytes)}",
           f"    the md5 that the brief gives, {REVIEW_MD5}: {yes(ok_review)}",
           f"clean DOCX: {CLEAN} (not tracked; its md5 as a file changes with every build and is not written here)",
           "",
           f"parts: {len(review)} in the review DOCX, {len(clean)} in the clean DOCX; the same names in the same order: "
           f"{yes(names_same)}",
           "part | bytes, review | bytes, clean | md5, review | md5, clean | equal"]
    n_equal = 0
    for name, data in review:
        other = c.get(name)
        same = other == data
        n_equal += same
        out.append(f"{name} | {len(data)} | {len(other) if other is not None else 'not there'} | {md5(data)} | "
                   f"{md5(other) if other is not None else 'not there'} | {yes(same)}")
    for name in [n for n, _ in clean if n not in r]:
        out.append(f"{name} | not there | {len(c[name])} | not there | {md5(c[name])} | NO")
    out += ["",
            f"parts equal: {n_equal} of {len(review)}",
            f"{PART}: {len(r[PART]):,} bytes and md5 {md5(r[PART])} in the review DOCX "
            f"(the brief gives {PART_MD5} and {PART_BYTES:,} bytes: {yes(ok_part)}); "
            f"{len(c[PART]):,} bytes and md5 {md5(c[PART])} in the clean DOCX" if PART in c else f"{PART}: not in the clean DOCX",
            f"the document part of the clean DOCX is that of the review DOCX: {'EQUAL' if equal else 'DIFFERENT'}"]
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))
    sys.exit(0 if (equal and ok_review and ok_part) else 1)


if __name__ == "__main__":
    main()
