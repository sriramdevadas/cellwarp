"""apply_s13_public_changes.py: the adviser's changes to the public wording of S13 Table (brief 10A, second pass).

Reads   inputs/S13_PUBLIC_CHANGES.csv      rows written by the adviser (335 in the second and third issue, 353 in
                                           the fourth): number, column, old, new
Writes  tables/src/s13_public_text.csv              descriptions and notes
        tables/src/s13_public_text_other_cells.csv  every other cell whose words differ from the closed table, and
                                                    now also the cells Status and Figure/Table that the submitted
                                                    table does not hold (or that change)
        tables/src/s13_public_changes_applied.csv   the record: one row for each row of the changes file

No word of the table is typed here. The two text files stay the one source of the public wording; build_S13.py reads
them and nothing else for it. The changes file is an input and is not read by the build.

What a row of the changes file says (the brief's words). It names a table row (number), a column of the public
table (column) and one change:
    old empty                              the cell is empty now and takes new
    old equal to "(whole cell)"            the cell is replaced by new, whatever it holds
    old ending in " [every occurrence: k]" the string before the bracket occurs k times in the cell, and every
                                           occurrence is replaced by new
    otherwise                              old occurs exactly once in the cell and is replaced by new

"The cell" is the cell of the public table as the first build wrote it. So that this script gives the same result
whenever it is run, it does not start from the working files: it reads the first build from the repository
(commit FIRST_BUILD): the public table and the two text files as committed there. Rows that name the same cell are
applied one after another, each tested on the cell as the rows before it left it.

Every row is checked before any is applied. If one row does not apply as stated, nothing is written, every such row
is listed, and the script ends with status 1 (stop point 3 of the brief).

Where a new cell goes
    Description, Note                      s13_public_text.csv, columns description and note
    Statistic, Value (and any other column that the closed table holds)
                                           s13_public_text_other_cells.csv, under the closed table's column name,
                                           as the first build keeps such cells
    Status, Figure/Table                   s13_public_text_other_cells.csv, under the public column name: the closed
                                           table has no such column

A check that is reported and does not stop the script (rule 2 of amendment 1 of the brief 10A block of PLAN.md): for
the entries added in revision, Status follows the Label of the closed table: "Post hoc" where the label is "post
hoc", "Post hoc in part" where it begins "post hoc in part", a dash otherwise.

Changed in the fourth pass of brief 10A (2026-12-10), in one place: CLOSED_NAME names two more columns of the public
table, "Source file" and "Source field" (source_file and source_field in the closed table). The fourth issue of the
changes file has 18 rows for them, each with an empty old: the two cells of nine entries that held no source. A new
cell of either column is kept in s13_public_text_other_cells.csv under the closed table's column name, as every other
cell of a column that the closed table holds; build_S13.py already reads a reworded cell of either column from that
file. Nothing else is changed: the rules for a row, the checks and the report are those of the second pass.

Usage (clone root):  .venv/bin/python -I -B docs/submission/plosone/revision/tables/src/apply_s13_public_changes.py
"""
import csv
import hashlib
import io
import re
import subprocess
import sys

sys.dont_write_bytecode = True
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import openpyxl

from common import REPO, REVISION, SRC, csv_rows, rel

FIRST_BUILD = "a2f344a"         # the closing commit of the first pass of brief 10A
CHANGES = REVISION / "inputs" / "S13_PUBLIC_CHANGES.csv"
CLOSED = "analysis/redteam/revision/s13_inventory_closed_v2.csv"
PUBLIC = SRC / "s13_public_text.csv"
OTHER = SRC / "s13_public_text_other_cells.csv"
TABLE = SRC.parent / "S13_Table.xlsx"
RECORD = SRC / "s13_public_changes_applied.csv"
SHEET = "S13 Table"
WHOLE = "(whole cell)"
EVERY = re.compile(r"^(.*) \[every occurrence: (\d+)\]$", re.S)
EM_DASH = chr(0x2014)
# public column -> where its wording is kept: ("public", field) or ("other", column name in the other-cells file)
TEXT_COLUMNS = {"Description": ("public", "description"), "Note": ("public", "note")}
PUBLIC_ONLY = ("Status", "Figure/Table")        # columns of the public table that the closed table does not hold
CLOSED_NAME = {"Category": "category", "Test Type": "test_type", "Statistic": "statistic", "Value": "value",
               "Class": "class", "Status in revision": "status", "Label": "label",
               "Significance status": "significance_status",
               "Source file": "source_file", "Source field": "source_field"}     # fourth pass: the two source columns


def fail(message):
    sys.exit("apply_s13_public_changes: STOPPED: " + message)


def first_build(path):
    """A file as the first build committed it, read from the repository (bytes)."""
    done = subprocess.run(["git", "show", "%s:%s" % (FIRST_BUILD, rel(path))], capture_output=True, cwd=str(REPO))
    if done.returncode != 0:
        fail("cannot read %s at commit %s: %s" % (rel(path), FIRST_BUILD, done.stderr.decode()[:200]))
    return done.stdout


def read_csv_bytes(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8"), newline="")))


def main():
    with CHANGES.open(newline="", encoding="utf-8") as fh:
        changes = list(csv.DictReader(fh))
    if list(changes[0].keys()) != ["number", "column", "old", "new"]:
        fail("the changes file does not have the columns number, column, old, new")

    base = {path: first_build(path) for path in (PUBLIC, OTHER, TABLE)}
    public_rows = read_csv_bytes(base[PUBLIC])
    other_rows = read_csv_bytes(base[OTHER])
    other_fields = list(other_rows[0].keys())
    if other_fields[:3] != ["number", "column", "text"]:
        fail("the other-cells file of the first build has unexpected columns: %r" % other_fields)
    public = {r["number"]: r for r in public_rows}
    other = {(r["number"], r["column"]): r for r in other_rows}
    closed = {r["number"]: r for r in csv_rows(CLOSED)}

    sheet = openpyxl.load_workbook(io.BytesIO(base[TABLE]))[SHEET]
    header = [str(c.value).replace("\n", " ") for c in sheet[1]]
    col = {name: i for i, name in enumerate(header)}
    table = {}
    for row in sheet.iter_rows(min_row=2, values_only=True):
        table[row[col["ID"]]] = ["" if v is None else str(v) for v in row]
    if list(table) != [r["number"] for r in public_rows]:
        fail("the public table of the first build does not hold the rows of the wording file in order")

    # ---- every row is checked before any is applied -----------------------------------------------------------------
    cells = {}          # (number, column) -> the cell as it stands after the rows applied so far
    record, problems = [], []
    for k, change in enumerate(changes, 1):
        number, column, old, new = change["number"], change["column"], change["old"], change["new"]
        where = "row %d of the changes file (%s, %s)" % (k, number, column)
        if number not in table or column not in col:
            problems.append("%s: no such row or column in the public table" % where)
            continue
        if column not in TEXT_COLUMNS and column not in PUBLIC_ONLY and column not in CLOSED_NAME:
            problems.append("%s: a column whose wording this script does not keep" % where)
            continue
        key = (number, column)
        before = cells.get(key, table[number][col[column]])
        every = EVERY.match(old)
        if old == "":
            kind, found = "old empty", 0
            ok = before == ""
            after = new
            if not ok:
                problems.append("%s: old is empty but the cell holds %r" % (where, before[:80]))
        elif old == WHOLE:
            kind, found, ok, after = "whole cell", 1, True, new
        elif every:
            kind = "every occurrence"
            text, stated = every.group(1), int(every.group(2))
            found = before.count(text)
            ok = found == stated and stated > 0
            after = before.replace(text, new)
            if not ok:
                problems.append("%s: %r occurs %d times in the cell, the row says %d" % (where, text, found, stated))
        else:
            kind = "once"
            found = before.count(old)
            ok = found == 1
            after = before.replace(old, new)
            if not ok:
                problems.append("%s: %r occurs %d times in the cell, not once" % (where, old[:80], found))
        if ok and after == before:
            problems.append("%s: the change leaves the cell as it is" % where)
        cells[key] = after
        record.append({"row": k, "number": number, "column": column, "kind": kind, "occurrences_found": found,
                       "cell_in_the_first_build": table[number][col[column]], "cell_before_this_row": before,
                       "cell_after_this_row": after, "kept_in": ""})
    if problems:
        print("NOTHING WAS WRITTEN. Rows of the changes file that do not apply as stated: %d" % len(problems))
        for line in problems:
            print("  " + line)
        return 1

    # ---- the cells of the first build must be the cells the two text files give --------------------------------------
    for (number, column), after in cells.items():
        if column in TEXT_COLUMNS:
            field = TEXT_COLUMNS[column][1]
            if public[number][field] != table[number][col[column]]:
                fail("%s, %s: the first build's cell is not the text of its wording file" % (number, column))

    # ---- apply ---------------------------------------------------------------------------------------------------------
    new_other = []
    for (number, column), after in cells.items():
        if column in TEXT_COLUMNS:
            field = TEXT_COLUMNS[column][1]
            public[number][field] = after
            kept = "%s, row %s, column %s" % (PUBLIC.name, number, field)
        else:
            name = column if column in PUBLIC_ONLY else CLOSED_NAME[column]
            if (number, name) in other:
                other[(number, name)]["text"] = after
            else:
                row = {f: "" for f in other_fields}
                row.update(number=number, column=name, text=after)
                other[(number, name)] = row
                new_other.append(row)
            kept = "%s, row (%s, %s)" % (OTHER.name, number, name)
        for entry in record:
            if (entry["number"], entry["column"]) == (number, column):
                entry["kept_in"] = kept

    with PUBLIC.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(public_rows[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(public_rows)           # the same row objects, changed in place, in the same order
    with OTHER.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=other_fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(other_rows + new_other)
    with RECORD.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(record[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(record)

    # ---- the report ------------------------------------------------------------------------------------------------------
    print("first build read at commit %s: %s" % (FIRST_BUILD, "; ".join(
        "%s sha256 %s" % (path.name, hashlib.sha256(data).hexdigest()[:16]) for path, data in base.items())))
    print("rows of the changes file: %d; applied: %d; cells changed: %d" % (len(changes), len(record), len(cells)))
    by = {}
    for entry in record:
        by[(entry["column"], entry["kind"])] = by.get((entry["column"], entry["kind"]), 0) + 1
    for (column, kind), count in sorted(by.items()):
        print("  %-13s %-17s %d" % (column, kind, count))
    several = sorted({(e["number"], e["column"]) for e in record
                      if sum(1 for x in record if (x["number"], x["column"]) == (e["number"], e["column"])) > 1})
    print("cells named by more than one row, applied one after another: %s"
          % ("; ".join("%s %s" % x for x in several) or "none"))
    print("rows of %s: %d, as before; rows of %s: %d (first build %d)"
          % (PUBLIC.name, len(public_rows), OTHER.name, len(other_rows) + len(new_other), len(other_rows)))

    # rule 2 of the amendment: Status against the Label of the closed table, for the entries added in revision
    status = {e["number"]: cells[(e["number"], "Status")] for e in record if e["column"] == "Status"}
    added = [n for n, r in closed.items() if r["status"] == "new"]
    differs, tally = [], {}
    for number, value in status.items():
        label = closed[number]["label"]
        expected = "Post hoc" if label == "post hoc" else "Post hoc in part" if label.startswith("post hoc in part") \
            else EM_DASH
        tally[(label.split(":")[0], value)] = tally.get((label.split(":")[0], value), 0) + 1
        if value != expected:
            differs.append("%s: label %r, Status %r, the rule gives %r" % (number, label, value, expected))
    print("rule 2 of the amendment: Status written for %d entries; entries added in revision in the closed table: %d; "
          "the same entries: %s" % (len(status), len(added), sorted(status) == sorted(added)))
    for (label, value), count in sorted(tally.items()):
        print("  label %-18r Status %-20r %d" % (label, value, count))
    print("  Status values that differ from the rule: %d%s" % (len(differs), "".join("\n    " + d for d in differs)))
    figure = {e["number"] for e in record if e["column"] == "Figure/Table"}
    print("Figure/Table written for %d entries: the %d added in revision and %s"
          % (len(figure), len(figure & set(added)), ", ".join(sorted(figure - set(added))) or "no other"))
    print("wrote", rel(PUBLIC), rel(OTHER), rel(RECORD))
    return 0


if __name__ == "__main__":
    sys.exit(main())
