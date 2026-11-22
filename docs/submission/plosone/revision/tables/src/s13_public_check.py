"""s13_public_check.py: the wording of the public S13 Table (brief 10A, Part 3).

Fails if any text cell of tables/S13_Table.xlsx outside the two source columns carries an identifier of the record
of the revision. The cells checked: every column of the sheet "S13 Table" except "Source file" and "Source field"
(paths are exempt), and every cell of the sheet "Caption and footnote".

What must not appear (the list of the brief)
  - an RV number (RV6, RV 14)
  - one of the codes V, G, C, N, B or P followed by a digit, standing as a separate word (V8, G3, C1a, P4)
  - the number of a brief, an amendment, a ruling or a lookup (brief 8; any use of "amendment" or "ruling";
    "lookup L9", L5a). The word "lookup" in its ordinary sense stays allowed: the paper itself speaks of a
    cell-ontology lookup.
  - a membership code (F2 b, F3, R0)
  - the words adviser, gate, census pass, closing pass
Added by the engineer, stricter than the list: the identifiers of the earliest post-submission tests, 1b, 1d, 1e
and 1f, standing as separate words.

Exit status 0 when no cell matches; 1 otherwise, with every match printed.

Usage (clone root):  .venv/bin/python -I -B docs/submission/plosone/revision/tables/src/s13_public_check.py
"""
import re
import sys

sys.dont_write_bytecode = True
from pathlib import Path

import openpyxl

TABLE = Path(__file__).resolve().parent.parent / "S13_Table.xlsx"
EXEMPT = ("Source file", "Source field")

PATTERNS = [
    ("RV number", re.compile(r"(?<![A-Za-z0-9_])RV\s?\d+")),
    ("code V, G, C, N, B or P with a digit", re.compile(r"(?<![A-Za-z0-9_])[VGCNBP]\d+[a-z]?(?![A-Za-z0-9_])")),
    ("brief number", re.compile(r"\bbriefs?[\s_]*\d", re.I)),
    ("amendment", re.compile(r"\bamend(?:ment|ments|ed)\b", re.I)),
    ("ruling", re.compile(r"\b(?:rulings?|ruled)\b", re.I)),
    ("lookup number", re.compile(r"\blookups?\s+L?\d|(?<![A-Za-z0-9_])L\d{1,2}[a-z]?(?![A-Za-z0-9_])|\(L\d", re.I)),
    ("membership code", re.compile(r"(?<![A-Za-z0-9_])(?:F[0-9]|R0)(?![A-Za-z0-9_])")),
    ("adviser", re.compile(r"\badvis[eo]rs?\b", re.I)),
    ("gate", re.compile(r"\bgates?\b", re.I)),
    ("census pass", re.compile(r"census\s+pass", re.I)),
    ("closing pass", re.compile(r"closing\s+pass", re.I)),
    ("earlier test identifier (1b, 1d, 1e, 1f)", re.compile(r"(?<![\w.\-])1[bdf](?![\w\-])|(?<![\w.\-])1e(?![\w+\-])")),
]


def hits(text):
    return [(name, match.group(0)) for name, pattern in PATTERNS for match in pattern.finditer(text or "")]


def main():
    wb = openpyxl.load_workbook(TABLE)
    found = []
    checked = 0
    ws = wb["S13 Table"]
    header = [c.value for c in ws[1]]
    for name in EXEMPT:
        if name not in header:
            sys.exit("s13_public_check: the sheet has no column %r" % name)
    for row in ws.iter_rows(min_row=1):
        for cell, name in zip(row, header):
            if name in EXEMPT or cell.value is None:
                continue
            checked += 1
            for what, text in hits(str(cell.value)):
                found.append("%s (%s, row %s): %s: %r" % (cell.coordinate, name.replace("\n", " "),
                                                         row[0].value, what, text))
    for row in wb["Caption and footnote"].iter_rows():
        for cell in row:
            if cell.value is None:
                continue
            checked += 1
            for what, text in hits(str(cell.value)):
                found.append("%s (second sheet): %s: %r" % (cell.coordinate, what, text))
    print("text cells checked: %d (all columns but %s, and the second sheet); cells with a listed item: %d"
          % (checked, " and ".join(EXEMPT), len(found)))
    for line in found:
        print("  FOUND:", line)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
