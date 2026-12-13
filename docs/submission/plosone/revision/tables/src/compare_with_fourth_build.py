#!/usr/bin/env python3
"""
compare_with_fourth_build.py -- the files of tables/ of the fifth pass of brief 10A against the fourth build
(fifth pass, Part 2, steps 1 and 3; stop point 4).

Paper PONE-D-26-42571, major revision, 2026-12-13. It changes no table. It reads every file that stands directly
in docs/submission/plosone/revision/tables/ as it is now and as the commit FOURTH_BUILD holds it (read from the
repository with git show), and writes two records in that folder:

  fourth_build_comparison.csv       one line for each file: its md5 in the fourth build and now, whether the two are
                                    byte-identical, and for S13_Table.xlsx and table_values.json what was found;
                                    then one line for each file of tables/src/, reported in the same way;
  S13_Table_fourth_build_cells.csv  the cells of S13_Table.xlsx that differ from the fourth build, cell by cell:
                                    sheet, row identifier or line, column, the cell of the fourth build, the cell
                                    now, and the words (split at blanks) that are gone and that are new.

What must hold (the brief; if it does not, exit status 1 and the table of the fourth build is to be kept):

  * the changes file: the rows of the fourth issue (read at FOURTH_BUILD) stand unchanged at the head of the fifth;
    N_NEW_ROWS rows follow them, each in one of the columns NEW_COLUMNS, no two of them naming the same cell;
  * first sheet of S13_Table.xlsx: same rows, same columns, and the cells that differ are exactly the cells that
    those new rows name. Each is what its row makes of the cell of the fourth build: a row with an empty `old`
    names a cell that was empty and is now the `new` text; a row with an `old` text names a cell in which that
    text stood exactly once, and the cell is now that cell with the `old` text replaced by the `new` text;
  * second sheet: the same number of lines; one line differs, the caption. It was the line of the fourth build's
    manuscript_combined.txt that gives the legend of S13 Table and is now the same line of the revised manuscript,
    and the two differ in CAPTION_WORDS word. The title and the footnote items do not differ, and the footnote of
    the supporting input file is the same in the two issues;
  * table_values.json is byte-identical to the fourth build, and none of its entries is of a cell of S13 Table in
    one of the columns NEW_COLUMNS: the cells that differ are not among its entries;
  * every other file that stands directly in tables/ is byte-identical to the fourth build.

Reported and not checked: for each cell that differs, the words that are gone and that are new, whether the cell of
the fourth build stands unchanged at the head of the cell now, and the number of sentences then and now (full stops
followed by a blank or by the end of the cell); the files of tables/src/ against the fourth build, with the cells
of the wording file s13_public_text.csv that differ.

The only constants are the commit of the fourth build and what the brief expects (Part 2, step 1): the number of
new rows, their two columns, and the one word of the caption. Nothing is typed here that a table or a text prints:
the cells expected to differ are worked out from the two issues of the changes file, and the caption from the two
builds of the manuscript text.

Made for the fifth pass after compare_with_third_build.py, the script of the fourth pass, which stays as it is. What
is different here: the new rows of the changes file change cells that held text, so a cell is compared with what
its row makes of the cell of the fourth build and not with an empty cell; table_values.json must not differ; the
caption must differ in one word; the two records of the fourth pass (third_build_comparison.csv and
S13_Table_third_build_cells.csv) are files of the folder like any other; the files of src/ are listed.

Usage:  .venv/bin/python -I -B docs/submission/plosone/revision/tables/src/compare_with_fourth_build.py
"""

import csv
import difflib
import hashlib
import io
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
TABLES = HERE.parent
REV = TABLES.parent
REPO = REV.parents[3]
FOURTH_BUILD = "c13e86f"
OUT = TABLES / "fourth_build_comparison.csv"
OUT_CELLS = TABLES / "S13_Table_fourth_build_cells.csv"
# Part 2, step 1, of the fifth-pass brief
N_NEW_ROWS = 9
NEW_COLUMNS = ("Note", "Description")
CAPTION_WORDS = 1
VALUES = "table_values.json"
WORDING = "s13_public_text.csv"

sys.dont_write_bytecode = True
sys.path.insert(0, str(REV / "text" / "src"))
import proposed_inputs as P     # noqa: E402


def at_fourth_build(path):
    done = subprocess.run(["git", "show", "%s:%s" % (FOURTH_BUILD, Path(path).relative_to(REPO))],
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


def words_gone_and_new(a, b):
    """The words (split at blanks) of a that are not in b, and of b that are not in a, in order."""
    x, y = a.split(" ") if a else [], b.split(" ") if b else []
    codes = difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes()
    gone = [w for tag, i1, i2, j1, j2 in codes if tag in ("delete", "replace") for w in x[i1:i2]]
    new = [w for tag, i1, i2, j1, j2 in codes if tag in ("insert", "replace") for w in y[j1:j2]]
    return gone, new


def sentences(text):
    return len(re.findall(r"\.(?= |$)", text or ""))


def main():
    problems = []

    # ---- what the two issues of the changes file say should differ
    changes_path = REV / "inputs" / "S13_PUBLIC_CHANGES.csv"
    supporting_path = REV / "inputs" / "SUPPORTING_TEXT_PROPOSED.md"
    old_changes, new_changes = rows_of(at_fourth_build(changes_path)), rows_of(changes_path.read_bytes())
    if new_changes[:len(old_changes)] != old_changes:
        problems.append("the rows of the fourth issue of the changes file do not stand unchanged at the head of the fifth")
    added = new_changes[len(old_changes):]
    if len(added) != N_NEW_ROWS or any(r["column"] not in NEW_COLUMNS for r in added):
        problems.append("the new rows of the changes file are not %d rows in the columns %s"
                        % (N_NEW_ROWS, " and ".join(NEW_COLUMNS)))
    row_of_cell = {(r["number"], r["column"]): r for r in added}
    if len(row_of_cell) != len(added):
        problems.append("two new rows of the changes file name the same cell")
    old_items, new_items = footnote(at_fourth_build(supporting_path)), footnote(supporting_path.read_bytes())
    if old_items != new_items:
        problems.append("the footnote of S13 Table differs between the two issues of the supporting file")

    # ---- S13_Table.xlsx, cell by cell
    old_book, new_book = sheets(at_fourth_build(TABLES / "S13_Table.xlsx")), sheets((TABLES / "S13_Table.xlsx").read_bytes())
    cells = []
    if [name for name, _ in old_book] != [name for name, _ in new_book]:
        problems.append("the sheets of S13_Table.xlsx are not those of the fourth build")
    (name1, old1), (_, new1) = old_book[0], new_book[0]
    header = [str(c).replace("\n", " ") for c in new1[0]]
    if old1[0] != new1[0] or len(old1) != len(new1) or [r[0] for r in old1] != [r[0] for r in new1]:
        problems.append("first sheet: the header or the rows are not those of the fourth build")
    differing, kinds, facts = {}, {}, []
    for old_row, new_row in zip(old1[1:], new1[1:]):
        for k, (a, b) in enumerate(zip(old_row, new_row)):
            if a != b:
                key = (new_row[0], header[k])
                a, b = "" if a is None else str(a), "" if b is None else str(b)
                differing[key] = (a, b)
                gone, new = words_gone_and_new(a, b)
                cells.append({"sheet": name1, "row": key[0], "column": key[1], "cell_in_the_fourth_build": a,
                              "cell_now": b, "words_gone": " ".join(gone), "words_new": " ".join(new)})
                facts.append((key, len(gone), len(new), bool(a) and b.startswith(a), sentences(a), sentences(b)))
    if set(differing) != set(row_of_cell):
        problems.append("first sheet: the cells that differ (%s) are not the cells that the new rows of the changes file "
                        "name (%s)" % (sorted(differing), sorted(row_of_cell)))
    not_as_the_row_says = []
    for key, (a, b) in differing.items():
        row = row_of_cell.get(key)
        if row is None:
            continue
        if row["old"] == "":
            kinds[key] = "the cell was empty and is now the new text of its row"
            ok = a == "" and b == row["new"]
        else:
            kinds[key] = "the old text of its row stood once in the cell and is replaced by the new text"
            ok = a.count(row["old"]) == 1 and b == a.replace(row["old"], row["new"])
        if not ok:
            not_as_the_row_says.append(key)
    if not_as_the_row_says:
        problems.append("first sheet: a cell that differs is not what its row makes of the cell of the fourth build: %s"
                        % not_as_the_row_says)

    # ---- the second sheet: title, caption, an empty line, the footnote items
    (name2, old2), (_, new2) = old_book[1], new_book[1]
    old_lines, new_lines = [r[0] for r in old2], [r[0] for r in new2]
    lines_differ = [k for k in range(max(len(old_lines), len(new_lines)))
                    if k >= len(old_lines) or k >= len(new_lines) or old_lines[k] != new_lines[k]]
    caption_gone, caption_new = [], []
    for k in lines_differ:
        a = str(old_lines[k]) if k < len(old_lines) and old_lines[k] is not None else ""
        b = str(new_lines[k]) if k < len(new_lines) and new_lines[k] is not None else ""
        caption_gone, caption_new = words_gone_and_new(a, b)
        cells.append({"sheet": name2, "row": "line %d" % (k + 1), "column": "", "cell_in_the_fourth_build": a,
                      "cell_now": b, "words_gone": " ".join(caption_gone), "words_new": " ".join(caption_new)})
    old_text = text_lines(at_fourth_build(REV / "text" / "manuscript_combined.txt"))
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
        if len(caption_gone) != CAPTION_WORDS or len(caption_new) != CAPTION_WORDS:
            problems.append("second sheet: the caption differs in %d words gone and %d new, not in %d word"
                            % (len(caption_gone), len(caption_new), CAPTION_WORDS))
    items_on_sheet = [x for x in new_lines if x in new_items]
    if items_on_sheet != new_items:
        problems.append("second sheet: the footnote items of the supporting file do not stand on the sheet in order")
    by_column = {}
    for row, column in differing:
        by_column.setdefault(column, []).append(row)
    what_s13 = ("%d rows, %d columns, as in the fourth build; cells that differ on sheet 1: %d (%s), the cells that the %d "
                "new rows of the fifth issue of the changes file name: %s, each what its row makes of the cell of the "
                "fourth build: %s (%s); words gone and new in each cell: %s; sheet 2: %d lines, as in the fourth build, of "
                "which %d differs (line %s), the legend of S13 Table, line %s of manuscript_combined.txt in both builds: "
                "%s; it differs in %d word gone (%s) and %d new (%s); the title and the %d footnote items do not differ: %s"
                % (len(new1) - 1, len(header), len(differing),
                   "; ".join("%s of %s" % (c, ", ".join(sorted(r, key=lambda t: int(t[1:])))) for c, r in sorted(by_column.items()))
                   or "none", len(added), set(differing) == set(row_of_cell), not not_as_the_row_says,
                   "; ".join("%s %s: %s" % (key[0], key[1], kinds.get(key, "no row names it")) for key in differing),
                   "; ".join("%s %s %d and %d%s" % (key[0], key[1], g, n, " (the cell of the fourth build, %d sentences, "
                                                    "stands unchanged at its head; %d sentences now)" % (s0, s1) if kept else "")
                             for key, g, n, kept, s0, s1 in facts),
                   len(new_lines), len(lines_differ), ", ".join(str(k + 1) for k in lines_differ) or "none",
                   caption_line, caption_ok, len(caption_gone), " ".join(caption_gone), len(caption_new),
                   " ".join(caption_new), len(new_items),
                   title_ok and old_items == new_items and items_on_sheet == new_items and len(lines_differ) == 1))

    # ---- table_values.json: byte-identical; the cells that differ are not among its entries
    old_values_bytes, new_values_bytes = at_fourth_build(TABLES / VALUES), (TABLES / VALUES).read_bytes()
    values = json.loads(new_values_bytes)["values"]
    s13_entries = [e for e in values if e.get("table") == "S13 Table"]
    of_the_columns = [e for e in s13_entries if e.get("column") in NEW_COLUMNS]
    if old_values_bytes != new_values_bytes:
        problems.append("table_values.json differs from the fourth build")
    if of_the_columns:
        problems.append("table_values.json holds %d entries of S13 Table in the columns %s"
                        % (len(of_the_columns), " and ".join(NEW_COLUMNS)))
    what_values = ("byte-identical to the fourth build: %s; %d entries, %d of them of S13 Table, in the columns %s; entries "
                   "of S13 Table in the columns %s, in which the %d cells that differ stand: %d, so none of those cells is "
                   "among its entries"
                   % (old_values_bytes == new_values_bytes, len(values), len(s13_entries),
                      ", ".join(sorted({str(e.get("column")).replace("\n", " ") for e in s13_entries})),
                      " and ".join(NEW_COLUMNS), len(differing), len(of_the_columns)))

    # ---- every file that stands directly in the folder
    listing = subprocess.run(["git", "ls-tree", "--name-only", FOURTH_BUILD, str(TABLES.relative_to(REPO)) + "/"],
                             capture_output=True, text=True, cwd=str(REPO)).stdout.split("\n")
    then = sorted(Path(x).name for x in listing if x and (REPO / x).suffix)          # files; src/ has no suffix
    now = sorted(p.name for p in TABLES.iterdir() if p.is_file() and p.name not in (OUT.name, OUT_CELLS.name))
    if then != now:
        problems.append("the files of tables/ are not those of the fourth build: gone %s, new %s"
                        % (sorted(set(then) - set(now)), sorted(set(now) - set(then))))
    out = []
    for name in sorted(set(then) | set(now)):
        old, new = at_fourth_build(TABLES / name), (TABLES / name).read_bytes() if (TABLES / name).exists() else None
        same = old is not None and new is not None and old == new
        what = ""
        if name == "S13_Table.xlsx":
            what = what_s13
        elif name == VALUES:
            what = what_values
        elif not same:
            what = "DIFFERS FROM THE FOURTH BUILD"
            problems.append("%s differs from the fourth build" % name)
        out.append({"file": name, "md5_fourth_build": md5(old) if old is not None else "",
                    "md5_now": md5(new) if new is not None else "", "byte_identical": "yes" if same else "no",
                    "what": what})
    if [r for r in out if r["file"] == "S13_Table.xlsx"][0]["byte_identical"] == "yes":
        problems.append("S13_Table.xlsx is byte-identical to the fourth build: the changes were not built in")
    n_top = len(out)

    # ---- the files of src/, reported
    listing = subprocess.run(["git", "ls-tree", "--name-only", FOURTH_BUILD, str(HERE.relative_to(REPO)) + "/"],
                             capture_output=True, text=True, cwd=str(REPO)).stdout.split("\n")
    src_then = sorted(Path(x).name for x in listing if x)
    src_now = sorted(p.name for p in HERE.iterdir() if p.is_file())
    for name in sorted(set(src_then) | set(src_now)):
        old, new = at_fourth_build(HERE / name), (HERE / name).read_bytes() if (HERE / name).exists() else None
        same = old is not None and new is not None and old == new
        what = ""
        if old is None:
            what = "not in the fourth build: new in this pass"
        elif new is None:
            what = "IN THE FOURTH BUILD AND NOT HERE"
        elif not same and name == WORDING:
            a_rows, b_rows = rows_of(old), rows_of(new)
            key = list(b_rows[0])[0]
            wording_cells = sorted({(b[key], c) for a, b in zip(a_rows, b_rows) for c in b if a.get(c) != b[c]},
                                   key=lambda t: (t[1], int(t[0][1:])))
            what = ("the wording of the Description and Note cells; %d rows then and now; cells that differ: %d (%s); "
                    "they are the cells that differ on the first sheet of S13 Table: %s"
                    % (len(b_rows), len(wording_cells), "; ".join("%s %s" % t for t in wording_cells),
                       len(a_rows) == len(b_rows)
                       and {(n, c.lower()) for n, c in wording_cells} == {(n, c.lower()) for n, c in differing}))
        elif not same and name.endswith(".csv"):
            a_rows, b_rows = rows_of(old), rows_of(new)
            what = ("%d rows in the fourth build, %d now; the rows of the fourth build stand unchanged at its head: %s"
                    % (len(a_rows), len(b_rows), b_rows[:len(a_rows)] == a_rows))
        elif not same:
            what = "differs from the fourth build"
        out.append({"file": "src/" + name, "md5_fourth_build": md5(old) if old is not None else "",
                    "md5_now": md5(new) if new is not None else "", "byte_identical": "yes" if same else "no",
                    "what": what})

    with OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["file", "md5_fourth_build", "md5_now", "byte_identical", "what"],
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(out)
    with OUT_CELLS.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["sheet", "row", "column", "cell_in_the_fourth_build", "cell_now",
                                                "words_gone", "words_new"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(cells)

    top, src = out[:n_top], out[n_top:]
    print("files that stand directly in tables/, compared with %s: %d; byte-identical: %d; not: %s"
          % (FOURTH_BUILD, len(top), sum(r["byte_identical"] == "yes" for r in top),
             ", ".join(r["file"] for r in top if r["byte_identical"] != "yes")))
    print("S13_Table.xlsx: " + what_s13)
    print("table_values.json: " + what_values)
    for c in cells:
        print("  %s | %s | %s | words gone: %s | words new: %d" % (c["sheet"], c["row"], c["column"],
                                                                  c["words_gone"] or "none", len(c["words_new"].split())))
        print("      fourth build: %s" % str(c["cell_in_the_fourth_build"])[:200])
        print("      now:          %s" % str(c["cell_now"])[:200])
    print("files of tables/src/ (reported, not checked): %d in the fourth build, %d now; byte-identical: %d"
          % (len(src_then), len(src_now), sum(r["byte_identical"] == "yes" for r in src)))
    for r in src:
        if r["byte_identical"] != "yes":
            print("  %s: %s" % (r["file"], r["what"]))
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
