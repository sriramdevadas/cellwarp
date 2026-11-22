"""s13_compare_numeric.py: every numeric cell of the public S13 Table against the closed table (brief 10A, Part 3).

Reads tables/S13_Table.xlsx as written and analysis/redteam/revision/s13_inventory_closed_v2.csv, and compares, row
by row, the cells that hold numbers: n, Value, Raw p and the corrected p. It does not use the build script.

  n            the same text
  Value        the same text; where the public cell is reworded, the same numbers in the same order. A reworded
               cell may replace identifiers that hold a digit by words; tables/src/s13_public_text_other_cells.csv
               names them in its column closed_tokens_replaced, each must occur in the closed cell, and they are
               taken out of the closed cell before its numbers are read. They are printed.
  Raw p        a family row: the same digits, the same number, and a bound marked where the closed table marks one;
               the family row without a p: no number on either side; a pass-rate row: the closed table's two
               counts; a descriptive row: no number on either side
  corrected p  a family row: as for the raw p; a row outside the family: an em dash and no number on either side

It also checks that the rows are the 219 of the closed table in order, and that the family size in the header of
the corrected column is the number of family rows.

Exit status 0 when no cell differs; 1 otherwise.

Usage (clone root):  .venv/bin/python -I -B docs/submission/plosone/revision/tables/src/s13_compare_numeric.py
"""
import csv
import re
import sys

sys.dont_write_bytecode = True
from pathlib import Path

import openpyxl

SRC = Path(__file__).resolve().parent
TABLES = SRC.parent
REPO = TABLES.parents[4]
CLOSED = REPO / "analysis/redteam/revision/s13_inventory_closed_v2.csv"
TABLE = TABLES / "S13_Table.xlsx"
OTHER = SRC / "s13_public_text_other_cells.csv"

NUMBER = re.compile(r"[-+%s]?\d[\d,]*\.?\d*(?:e[-+]?\d+)?" % chr(0x2212))
BOUND = chr(0x2264)
EM_DASH = chr(0x2014)


def numbers(text):
    return [m.replace(chr(0x2212), "-") for m in NUMBER.findall(text or "")]


def main():
    with CLOSED.open(newline="", encoding="utf-8") as fh:
        closed = list(csv.DictReader(fh))
    ws = openpyxl.load_workbook(TABLE)["S13 Table"]
    header = [c.value for c in ws[1]]
    col = {name: i for i, name in enumerate(header)}
    corrected_name = [h for h in header if h.startswith("Bonferroni p")][0]
    rows = [[("" if v is None else v) for v in r] for r in ws.iter_rows(min_row=2, values_only=True)]
    differences = []
    compared = 0
    with OTHER.open(newline="", encoding="utf-8") as fh:
        replaced = {(r["number"], r["column"]): [t for t in r["closed_tokens_replaced"].split("|") if t]
                    for r in csv.DictReader(fh)}

    def differ(number, column, public, stored):
        differences.append("%s, %s: the table has %r, the closed table %r" % (number, column, public, stored))

    if [r[col["ID"]] for r in rows] != [r["number"] for r in closed]:
        differences.append("the rows are not the %d rows of the closed table in order" % len(closed))
    family = sum(1 for r in closed if r["class"] == "family")
    stated = re.search(r"k=(\d+)", corrected_name)
    if not stated or int(stated.group(1)) != family:
        differences.append("the header %r does not name the family size %d" % (corrected_name, family))

    for public, stored in zip(rows, closed):
        number = stored["number"]
        # n
        if public[col["n"]] != stored["n"]:
            differ(number, "n", public[col["n"]], stored["n"])
        compared += bool(numbers(stored["n"]))
        # Value
        if public[col["Value"]] != stored["value"]:
            stripped = stored["value"]
            for token in replaced.get((number, "value"), []):
                if stripped.count(token) < 1:
                    differ(number, "Value", "the declared token %r" % token, "not in the closed cell")
                stripped = stripped.replace(token, "")
                print("  %s, Value: identifier %r of the closed cell is replaced by words in the table" % (number, token))
            if numbers(public[col["Value"]]) != numbers(stripped):
                differ(number, "Value", public[col["Value"]], stored["value"])
        compared += bool(numbers(stored["value"]))
        # Raw p and the corrected p
        for column, key, bound_key in (("Raw p", "raw_p", "raw_p_bound"),
                                       (corrected_name, "corrected_p", "corrected_p_bound")):
            cell = public[col[column]]
            if stored["class"] == "family" and stored[key]:
                is_bound = cell.startswith(BOUND)
                digits = cell[len(BOUND):].strip() if is_bound else cell
                if digits != stored[key] or float(digits) != float(stored[key]) or \
                        is_bound != (stored[bound_key] == "<="):
                    differ(number, column, cell, stored[bound_key] + " " + stored[key])
                compared += 1
            elif stored["class"] == "family":
                if numbers(cell) or stored[key]:
                    differ(number, column, cell, stored[key])
            elif stored["class"] == "pass rate" and key == "raw_p":
                if numbers(cell) != [stored["cells_passing"], stored["cells"]]:
                    differ(number, column, cell, "%s of %s" % (stored["cells_passing"], stored["cells"]))
                compared += 1
            else:
                if cell != EM_DASH or stored[key]:
                    differ(number, column, cell, stored[key] or "(empty)")
    print("rows compared: %d; cells that hold a number: %d; differences: %d"
          % (len(closed), compared, len(differences)))
    for line in differences[:40]:
        print("  DIFFERENT:", line)
    return 1 if differences else 0


if __name__ == "__main__":
    sys.exit(main())
