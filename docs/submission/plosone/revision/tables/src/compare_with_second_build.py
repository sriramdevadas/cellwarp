#!/usr/bin/env python3
"""
compare_with_second_build.py -- the files of tables/ of the third pass of brief 10A against the second build
(third pass, Part 2, steps 1 and 3; stop point 4).

Paper PONE-D-26-42571, major revision, 2026-11-22. It changes no table. It reads every file that stands directly
in docs/submission/plosone/revision/tables/ as it is now and as the commit SECOND_BUILD holds it (read from the
repository with git show), and writes two records in that folder:

  second_build_comparison.csv       one line for each file: its md5 in the second build and now, whether the two
                                    are byte-identical, and for S13_Table.xlsx what differs;
  S13_Table_second_build_cells.csv  the cells of S13_Table.xlsx that differ from the second build, cell by cell:
                                    sheet, row identifier or line, column, the cell of the second build, the cell
                                    now.

What must hold (the brief; if it does not, exit status 1 and the table of the second build is to be kept):

  * every file but S13_Table.xlsx is byte-identical to the second build (table_values.json too, unless it holds
    one of the cells that changed; the record says whether it changed);
  * first sheet of S13_Table.xlsx: same rows, same columns, and the cells that differ are exactly the cells whose
    `new` text differs between the second and the third issue of inputs/S13_PUBLIC_CHANGES.csv (the second issue is
    read at SECOND_BUILD); each such cell is now the `new` text of the third issue;
  * second sheet: the lines that differ are exactly the footnote items that differ between the second and the third
    issue of inputs/SUPPORTING_TEXT_PROPOSED.md, and each is now the item of the third issue.

Nothing is typed here that a table or a text prints: the cells and items expected to differ are worked out from the
two issues of the input files.

Usage:  .venv/bin/python -I -B docs/submission/plosone/revision/tables/src/compare_with_second_build.py
"""

import csv
import hashlib
import io
import subprocess
import sys
import tempfile
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
TABLES = HERE.parent
REV = TABLES.parent
REPO = REV.parents[3]
SECOND_BUILD = "1f498e2"
OUT = TABLES / "second_build_comparison.csv"
OUT_CELLS = TABLES / "S13_Table_second_build_cells.csv"

sys.dont_write_bytecode = True
sys.path.insert(0, str(REV / "text" / "src"))
import proposed_inputs as P     # noqa: E402


def at_second_build(path):
    done = subprocess.run(["git", "show", "%s:%s" % (SECOND_BUILD, Path(path).relative_to(REPO))],
                          capture_output=True, cwd=str(REPO))
    return done.stdout if done.returncode == 0 else None


def md5(data):
    return hashlib.md5(data).hexdigest()


def sheets(data):
    book = openpyxl.load_workbook(io.BytesIO(data), read_only=True)
    return [(ws.title, [list(row) for row in ws.iter_rows(values_only=True)]) for ws in book.worksheets]


def rows_of(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8"), newline="")))


def footnote(data):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "SUPPORTING_TEXT_PROPOSED.md"
        path.write_bytes(data)
        return list(P.parse_supporting(path)["s13_footnote"])


def main():
    problems = []

    # ---- what the two issues of the input files say should differ
    changes_path = REV / "inputs" / "S13_PUBLIC_CHANGES.csv"
    supporting_path = REV / "inputs" / "SUPPORTING_TEXT_PROPOSED.md"
    old_changes, new_changes = rows_of(at_second_build(changes_path)), rows_of(changes_path.read_bytes())
    if [(r["number"], r["column"], r["old"]) for r in old_changes] != [(r["number"], r["column"], r["old"]) for r in new_changes]:
        problems.append("the two issues of the changes file do not have the same rows in the same order")
    expected_cells = {(b["number"], b["column"]): b["new"] for a, b in zip(old_changes, new_changes) if a["new"] != b["new"]}
    old_items, new_items = footnote(at_second_build(supporting_path)), footnote(supporting_path.read_bytes())
    expected_items = {new_items[k] for k in range(len(new_items)) if k >= len(old_items) or old_items[k] != new_items[k]}

    # ---- S13_Table.xlsx, cell by cell
    old_book, new_book = sheets(at_second_build(TABLES / "S13_Table.xlsx")), sheets((TABLES / "S13_Table.xlsx").read_bytes())
    cells = []
    if [name for name, _ in old_book] != [name for name, _ in new_book]:
        problems.append("the sheets of S13_Table.xlsx are not those of the second build")
    (name1, old1), (name1_new, new1) = old_book[0], new_book[0]
    header = [str(c).replace("\n", " ") for c in new1[0]]
    if old1[0] != new1[0] or len(old1) != len(new1) or [r[0] for r in old1] != [r[0] for r in new1]:
        problems.append("first sheet: the header or the rows are not those of the second build")
    differing = {}
    for old_row, new_row in zip(old1[1:], new1[1:]):
        for k, (a, b) in enumerate(zip(old_row, new_row)):
            if a != b:
                differing[(new_row[0], header[k])] = (a, b)
                cells.append({"sheet": name1, "row": new_row[0], "column": header[k],
                              "cell_in_the_second_build": a, "cell_now": b})
    if set(differing) != set(expected_cells):
        problems.append("first sheet: the cells that differ (%s) are not the cells whose new text differs between the "
                        "two issues of the changes file (%s)" % (sorted(differing), sorted(expected_cells)))
    not_the_new_text = [key for key, (a, b) in differing.items() if key in expected_cells and b != expected_cells[key]]
    if not_the_new_text:
        problems.append("first sheet: a cell that differs is not the new text of the changes file: %s" % not_the_new_text)
    (name2, old2), (_, new2) = old_book[1], new_book[1]
    old_lines, new_lines = [r[0] for r in old2], [r[0] for r in new2]
    lines_differ = [k for k in range(max(len(old_lines), len(new_lines)))
                    if k >= len(old_lines) or k >= len(new_lines) or old_lines[k] != new_lines[k]]
    for k in lines_differ:
        cells.append({"sheet": name2, "row": "line %d" % (k + 1), "column": "",
                      "cell_in_the_second_build": old_lines[k] if k < len(old_lines) else "",
                      "cell_now": new_lines[k] if k < len(new_lines) else ""})
    if len(old_lines) != len(new_lines) or {new_lines[k] for k in lines_differ} != expected_items:
        problems.append("second sheet: the lines that differ are not the footnote items that differ between the two "
                        "issues of the supporting file")
    by_column = {}
    for row, column in differing:
        by_column.setdefault(column, []).append(row)
    what_s13 = ("%d rows, %d columns, as in the second build; cells that differ on sheet 1: %d (%s), the cells whose new "
                "text differs between the second and the third issue of the changes file: %s, each now the new text of "
                "the third issue: %s; sheet 2: %d lines, as in the second build, of which %d differ (%s), the footnote "
                "items that differ between the two issues of the supporting file: %s"
                % (len(new1) - 1, len(header), len(differing),
                   "; ".join("%s of %s" % (c, ", ".join(sorted(r))) for c, r in sorted(by_column.items())) or "none",
                   set(differing) == set(expected_cells), not not_the_new_text, len(new_lines), len(lines_differ),
                   ", ".join("item %s" % str(new_lines[k]).split(".")[0] for k in lines_differ) or "none",
                   {new_lines[k] for k in lines_differ} == expected_items))

    # ---- every file of the folder
    listing = subprocess.run(["git", "ls-tree", "--name-only", SECOND_BUILD, str(TABLES.relative_to(REPO)) + "/"],
                             capture_output=True, text=True, cwd=str(REPO)).stdout.split("\n")
    then = sorted(Path(x).name for x in listing if x and (REPO / x).suffix)          # files; src/ has no suffix
    now = sorted(p.name for p in TABLES.iterdir() if p.is_file() and p.name not in (OUT.name, OUT_CELLS.name))
    if then != now:
        problems.append("the files of tables/ are not those of the second build: gone %s, new %s"
                        % (sorted(set(then) - set(now)), sorted(set(now) - set(then))))
    out = []
    for name in sorted(set(then) | set(now)):
        old, new = at_second_build(TABLES / name), (TABLES / name).read_bytes() if (TABLES / name).exists() else None
        same = old is not None and new is not None and old == new
        what = ""
        if name == "S13_Table.xlsx":
            what = what_s13
        elif not same:
            what = "DIFFERS FROM THE SECOND BUILD"
            problems.append("%s differs from the second build" % name)
        out.append({"file": name, "md5_second_build": md5(old) if old is not None else "",
                    "md5_now": md5(new) if new is not None else "", "byte_identical": "yes" if same else "no",
                    "what": what})
    if [r for r in out if r["file"] == "S13_Table.xlsx"][0]["byte_identical"] == "yes":
        problems.append("S13_Table.xlsx is byte-identical to the second build: the changes were not built in")

    with OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["file", "md5_second_build", "md5_now", "byte_identical", "what"],
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(out)
    with OUT_CELLS.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["sheet", "row", "column", "cell_in_the_second_build", "cell_now"],
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(cells)

    print("files of tables/ compared with %s: %d; byte-identical: %d; not: %s"
          % (SECOND_BUILD, len(out), sum(r["byte_identical"] == "yes" for r in out),
             ", ".join(r["file"] for r in out if r["byte_identical"] != "yes")))
    print("S13_Table.xlsx: " + what_s13)
    for c in cells:
        print("  %s | %s | %s" % (c["sheet"], c["row"], c["column"]))
        print("      second build: %s" % str(c["cell_in_the_second_build"])[:330])
        print("      now:          %s" % str(c["cell_now"])[:330])
    print("wrote %s (%d lines) and %s (%d cells)" % (OUT.relative_to(REPO), len(out), OUT_CELLS.relative_to(REPO), len(cells)))
    if problems:
        print("STOP POINT 4:")
        for p in problems:
            print("  " + p)
        return 1
    print("nothing differs but what the brief expects")
    return 0


if __name__ == "__main__":
    sys.exit(main())
