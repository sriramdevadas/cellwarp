#!/usr/bin/env python3
"""
compare_with_third_build.py -- the files of tables/ of the fourth pass of brief 10A against the third build
(fourth pass, Part 2, steps 2 and 4; stop point 4).

Paper PONE-D-26-42571, major revision, 2026-12-10. It changes no table. It reads every file that stands directly
in docs/submission/plosone/revision/tables/ as it is now and as the commit THIRD_BUILD holds it (read from the
repository with git show), and writes two records in that folder:

  third_build_comparison.csv       one line for each file: its md5 in the third build and now, whether the two are
                                   byte-identical, and for S13_Table.xlsx and table_values.json what differs;
  S13_Table_third_build_cells.csv  the cells of S13_Table.xlsx that differ from the third build, cell by cell:
                                   sheet, row identifier or line, column, the cell of the third build, the cell now.

What must hold (the brief; if it does not, exit status 1 and the table of the third build is to be kept):

  * the changes file: the rows of the third issue (read at THIRD_BUILD) stand unchanged at the head of the fourth,
    and every row after them has an empty `old` and names the column "Source file" or "Source field";
  * first sheet of S13_Table.xlsx: same rows, same columns, and the cells that differ are exactly the cells that
    those new rows name; each was empty in the third build and is now the `new` text of its row;
  * second sheet: the same number of lines; one line differs, the caption. It was the line of the third build's
    manuscript_combined.txt that gives the legend of S13 Table and is now the same line of the revised
    manuscript. The title and the footnote items do not differ, and the footnote of the supporting input file is
    the same in the two issues;
  * table_values.json: its entries that differ from the third build are the entries of the cells that differ on
    the first sheet, and no other; each recorded an empty value and now records the `new` text of its row;
  * every other file is byte-identical to the third build.

Nothing is typed here that a table or a text prints: the cells expected to differ are worked out from the two issues
of the changes file, and the caption from the two builds of the manuscript text.

Usage:  .venv/bin/python -I -B docs/submission/plosone/revision/tables/src/compare_with_third_build.py
"""

import csv
import hashlib
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
TABLES = HERE.parent
REV = TABLES.parent
REPO = REV.parents[3]
THIRD_BUILD = "7f52190"
OUT = TABLES / "third_build_comparison.csv"
OUT_CELLS = TABLES / "S13_Table_third_build_cells.csv"
SOURCE_COLUMNS = ("Source file", "Source field")       # the two columns that the brief names (Part 2, step 1)
VALUES = "table_values.json"

sys.dont_write_bytecode = True
sys.path.insert(0, str(REV / "text" / "src"))
import proposed_inputs as P     # noqa: E402


def at_third_build(path):
    done = subprocess.run(["git", "show", "%s:%s" % (THIRD_BUILD, Path(path).relative_to(REPO))],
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


def text_lines(data):
    return [None] + data.decode("utf-8").split("\n")


def main():
    problems = []

    # ---- what the two issues of the changes file say should differ
    changes_path = REV / "inputs" / "S13_PUBLIC_CHANGES.csv"
    supporting_path = REV / "inputs" / "SUPPORTING_TEXT_PROPOSED.md"
    old_changes, new_changes = rows_of(at_third_build(changes_path)), rows_of(changes_path.read_bytes())
    if new_changes[:len(old_changes)] != old_changes:
        problems.append("the rows of the third issue of the changes file do not stand unchanged at the head of the fourth")
    added = new_changes[len(old_changes):]
    if any(r["old"] != "" or r["column"] not in SOURCE_COLUMNS for r in added):
        problems.append("a new row of the changes file has an old text or names another column than the two source columns")
    expected_cells = {(r["number"], r["column"]): r["new"] for r in added}
    if len(expected_cells) != len(added):
        problems.append("two new rows of the changes file name the same cell")
    old_items, new_items = footnote(at_third_build(supporting_path)), footnote(supporting_path.read_bytes())
    if old_items != new_items:
        problems.append("the footnote of S13 Table differs between the two issues of the supporting file")

    # ---- S13_Table.xlsx, cell by cell
    old_book, new_book = sheets(at_third_build(TABLES / "S13_Table.xlsx")), sheets((TABLES / "S13_Table.xlsx").read_bytes())
    cells = []
    if [name for name, _ in old_book] != [name for name, _ in new_book]:
        problems.append("the sheets of S13_Table.xlsx are not those of the third build")
    (name1, old1), (_, new1) = old_book[0], new_book[0]
    header = [str(c).replace("\n", " ") for c in new1[0]]
    if old1[0] != new1[0] or len(old1) != len(new1) or [r[0] for r in old1] != [r[0] for r in new1]:
        problems.append("first sheet: the header or the rows are not those of the third build")
    differing = {}
    for old_row, new_row in zip(old1[1:], new1[1:]):
        for k, (a, b) in enumerate(zip(old_row, new_row)):
            if a != b:
                differing[(new_row[0], header[k])] = (a, b)
                cells.append({"sheet": name1, "row": new_row[0], "column": header[k],
                              "cell_in_the_third_build": "" if a is None else a, "cell_now": "" if b is None else b})
    if set(differing) != set(expected_cells):
        problems.append("first sheet: the cells that differ (%s) are not the cells that the new rows of the changes file "
                        "name (%s)" % (sorted(differing), sorted(expected_cells)))
    not_empty_before = [key for key, (a, b) in differing.items() if a not in (None, "")]
    if not_empty_before:
        problems.append("first sheet: a cell that differs was not empty in the third build: %s" % not_empty_before)
    not_the_new_text = [key for key, (a, b) in differing.items() if key in expected_cells and b != expected_cells[key]]
    if not_the_new_text:
        problems.append("first sheet: a cell that differs is not the new text of the changes file: %s" % not_the_new_text)

    # ---- the second sheet: title, caption, an empty line, the footnote items
    (name2, old2), (_, new2) = old_book[1], new_book[1]
    old_lines, new_lines = [r[0] for r in old2], [r[0] for r in new2]
    lines_differ = [k for k in range(max(len(old_lines), len(new_lines)))
                    if k >= len(old_lines) or k >= len(new_lines) or old_lines[k] != new_lines[k]]
    for k in lines_differ:
        cells.append({"sheet": name2, "row": "line %d" % (k + 1), "column": "",
                      "cell_in_the_third_build": old_lines[k] if k < len(old_lines) else "",
                      "cell_now": new_lines[k] if k < len(new_lines) else ""})
    old_text = text_lines(at_third_build(REV / "text" / "manuscript_combined.txt"))
    new_text = text_lines((REV / "text" / "manuscript_combined.txt").read_bytes())
    caption_ok, caption_line, title_ok = False, None, False
    if len(old_lines) != len(new_lines) or len(lines_differ) != 1:
        problems.append("second sheet: %d lines differ, not the one line of the caption" % len(lines_differ))
    else:
        k = lines_differ[0]
        was_at = [n for n in range(1, len(old_text)) if old_text[n] == old_lines[k]]
        if len(was_at) == 1 and was_at[0] < len(new_text) and new_text[was_at[0]] == new_lines[k]:
            caption_ok, caption_line = True, was_at[0]
            title_ok = k >= 1 and old_text[caption_line - 1] == old_lines[k - 1] == new_lines[k - 1] == new_text[caption_line - 1]
        if not caption_ok:
            problems.append("second sheet: the line that differs is not the legend of S13 Table of the two builds of the "
                            "manuscript text")
        if not title_ok:
            problems.append("second sheet: the line above the caption is not the title of S13 Table in both builds")
    items_on_sheet = [x for x in new_lines if x in new_items]
    if items_on_sheet != new_items:
        problems.append("second sheet: the footnote items of the supporting file do not stand on the sheet in order")
    by_column = {}
    for row, column in differing:
        by_column.setdefault(column, []).append(row)
    what_s13 = ("%d rows, %d columns, as in the third build; cells that differ on sheet 1: %d (%s), the cells that the %d "
                "new rows of the fourth issue of the changes file name: %s, each empty in the third build: %s, each now "
                "the new text of its row: %s; sheet 2: %d lines, as in the third build, of which %d differs (line %s), the "
                "legend of S13 Table, line %s of manuscript_combined.txt in both builds (%d words in the third build, %d "
                "now): %s; the title and the %d footnote items do not differ: %s"
                % (len(new1) - 1, len(header), len(differing),
                   "; ".join("%s of %s" % (c, ", ".join(sorted(r))) for c, r in sorted(by_column.items())) or "none",
                   len(added), set(differing) == set(expected_cells), not not_empty_before, not not_the_new_text,
                   len(new_lines), len(lines_differ), ", ".join(str(k + 1) for k in lines_differ) or "none",
                   caption_line, len(str(old_lines[lines_differ[0]]).split()) if lines_differ else 0,
                   len(str(new_lines[lines_differ[0]]).split()) if lines_differ else 0, caption_ok, len(new_items),
                   title_ok and old_items == new_items and items_on_sheet == new_items and len(lines_differ) == 1))

    # ---- table_values.json: the entries of the cells that differ, and no other
    old_values, new_values = json.loads(at_third_build(TABLES / VALUES)), json.loads((TABLES / VALUES).read_text(encoding="utf-8"))
    other_keys_same = all(old_values[k] == new_values[k] for k in set(old_values) | set(new_values) if k != "values"
                          and k in old_values and k in new_values) and set(old_values) == set(new_values)
    a_list, b_list = old_values["values"], new_values["values"]
    changed = [(a, b) for a, b in zip(a_list, b_list) if a != b]
    changed_cells = {(b["row"], b["column"]) for a, b in changed if b.get("table") == "S13 Table" and b.get("sheet") == name1}
    fields_changed = sorted({k for a, b in changed for k in set(a) | set(b) if a.get(k) != b.get(k)})
    values_ok = (len(a_list) == len(b_list) and other_keys_same and len(changed) == len(expected_cells)
                 and changed_cells == set(expected_cells)
                 and all(a["value"] == "" and b["value"] == expected_cells[(b["row"], b["column"])] for a, b in changed))
    if not values_ok:
        problems.append("table_values.json: the entries that differ are not those of the cells that differ on the first sheet")
    what_values = ("%d entries, as in the third build; entries that differ: %d, those of the %d cells that differ on the "
                   "first sheet of S13 Table and no other: %s; in each the fields that differ are %s: the value was empty "
                   "and is now the new text of its row, and the file and field it is read from are those of the wording "
                   "file (%s) where they were those of the closed table (%s); every other key of the record is unchanged: %s"
                   % (len(b_list), len(changed), len(expected_cells), changed_cells == set(expected_cells),
                      ", ".join(fields_changed) or "none",
                      "; ".join(sorted({b["source_file"] for a, b in changed})) or "none",
                      "; ".join(sorted({a["source_file"] for a, b in changed})) or "none", other_keys_same))

    # ---- every file of the folder
    listing = subprocess.run(["git", "ls-tree", "--name-only", THIRD_BUILD, str(TABLES.relative_to(REPO)) + "/"],
                             capture_output=True, text=True, cwd=str(REPO)).stdout.split("\n")
    then = sorted(Path(x).name for x in listing if x and (REPO / x).suffix)          # files; src/ has no suffix
    now = sorted(p.name for p in TABLES.iterdir() if p.is_file() and p.name not in (OUT.name, OUT_CELLS.name))
    if then != now:
        problems.append("the files of tables/ are not those of the third build: gone %s, new %s"
                        % (sorted(set(then) - set(now)), sorted(set(now) - set(then))))
    out = []
    for name in sorted(set(then) | set(now)):
        old, new = at_third_build(TABLES / name), (TABLES / name).read_bytes() if (TABLES / name).exists() else None
        same = old is not None and new is not None and old == new
        what = ""
        if name == "S13_Table.xlsx":
            what = what_s13
        elif name == VALUES:
            what = what_values
        elif not same:
            what = "DIFFERS FROM THE THIRD BUILD"
            problems.append("%s differs from the third build" % name)
        out.append({"file": name, "md5_third_build": md5(old) if old is not None else "",
                    "md5_now": md5(new) if new is not None else "", "byte_identical": "yes" if same else "no",
                    "what": what})
    if [r for r in out if r["file"] == "S13_Table.xlsx"][0]["byte_identical"] == "yes":
        problems.append("S13_Table.xlsx is byte-identical to the third build: the changes were not built in")

    with OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["file", "md5_third_build", "md5_now", "byte_identical", "what"],
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(out)
    with OUT_CELLS.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["sheet", "row", "column", "cell_in_the_third_build", "cell_now"],
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(cells)

    print("files of tables/ compared with %s: %d; byte-identical: %d; not: %s"
          % (THIRD_BUILD, len(out), sum(r["byte_identical"] == "yes" for r in out),
             ", ".join(r["file"] for r in out if r["byte_identical"] != "yes")))
    print("S13_Table.xlsx: " + what_s13)
    print("table_values.json: " + what_values)
    for c in cells:
        print("  %s | %s | %s" % (c["sheet"], c["row"], c["column"]))
        print("      third build: %s" % str(c["cell_in_the_third_build"])[:200])
        print("      now:         %s" % str(c["cell_now"])[:200])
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
