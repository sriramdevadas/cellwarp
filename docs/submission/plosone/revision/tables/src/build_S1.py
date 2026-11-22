"""build_S1.py: S1 Table of the review copy (brief 10A, Part 3).

The submitted workbook docs/supplementary_materials/table_S1.xlsx is opened, three things are changed in the
copy, and the copy is saved as tables/S1_Table.xlsx. The submitted file is not written to.

  Sheet 1, "Biological Predictors": nothing is changed.
  Sheet 2, "Cross-Atlas Ranking": the columns PanCensus_rank and Mouse_lemur_rank are written again from the
      columns that RV13 used (rv13_precision_vs_shift_corrected.json, columns_replaced): for every cell type the
      rank of its residual in the corrected replication run, rank 1 the largest. A type that the replication does
      not hold keeps its "--".
  Sheet 3, "Three-Species Summary": the obs/null ratio of the human-mouse lemur row is taken from the corrected
      run (rv11_mouse_lemur_rebuild.json, corrected.obs_null_ratio), rounded to three decimals as the sheet's
      ratios are.

Checks made before anything is written (the build stops if one fails):
  - each rank the submitted sheet holds in the two columns equals the rank the same JSON records for the deposited
    run (replication_rank_rv3), and the sheet marks with "--" exactly the types the column does not hold;
  - the corrected ranks of a column are 1..n, each once;
  - the types that hold a rank in each of the two columns are the same before and after, so that the column
    n_replications, which is not written, still counts what it counted;
  - on sheet 3, the row's n_types, n_genes and p as printed agree with the corrected run.

Writes tables/S1_Table.xlsx, tables/S1_Table_changes.csv (every cell whose value changes, old and new) and the
entries of S1 Table in tables/table_values.json (every cell written, changed or not).

Usage (clone root):  .venv/bin/python -I -B docs/submission/plosone/revision/tables/src/build_S1.py
"""
import csv
import sys

sys.dont_write_bytecode = True
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import openpyxl

from common import SUPP, TABLES, Values, jget, rel, save_workbook_fixed

SOURCE = SUPP / "table_S1.xlsx"
TARGET = TABLES / "S1_Table.xlsx"
CHANGES = TABLES / "S1_Table_changes.csv"
RV13 = "analysis/redteam/revision/rv13_precision_vs_shift_corrected.json"
RV11 = "analysis/redteam/revision/rv11_mouse_lemur_rebuild.json"

RANK_SHEET = "Cross-Atlas Ranking"
SUMMARY_SHEET = "Three-Species Summary"
# sheet column -> the key of that column in RV13's columns_replaced
RANK_COLUMNS = {"PanCensus_rank": "Pan_Census", "Mouse_lemur_rank": "Mouse_lemur"}
ABSENT = "--"
LEMUR_ROW = "Human-mouse lemur"
RATIO_DECIMALS = 3


def header_map(ws):
    return {c.value: c.column for c in ws[1] if c.value is not None}


def fail(message):
    sys.exit("build_S1: STOPPED: " + message)


def main():
    wb = openpyxl.load_workbook(SOURCE)
    values = Values("S1 Table")
    changes = []
    checks = []

    # ---- sheet 2 ---------------------------------------------------------------------------------------------
    ws = wb[RANK_SHEET]
    cols = header_map(ws)
    for name in ["Cell_type"] + list(RANK_COLUMNS):
        if name not in cols:
            fail("sheet %r has no column %r" % (RANK_SHEET, name))
    type_rows = {ws.cell(row=r, column=cols["Cell_type"]).value: r for r in range(2, ws.max_row + 1)}

    for sheet_col, key in RANK_COLUMNS.items():
        per_type, field = jget(RV13, ["columns_replaced", key, "per_type"])
        missing = sorted(set(per_type) - set(type_rows))
        if missing:
            fail("%s: types of the corrected column that the sheet does not list: %s" % (sheet_col, missing))
        new_ranks = sorted(v["replication_rank_corrected"] for v in per_type.values())
        if new_ranks != list(range(1, len(per_type) + 1)):
            fail("%s: the corrected ranks are not 1..%d, each once" % (sheet_col, len(per_type)))
        n_changed = 0
        for cell_type, r in type_rows.items():
            cell = ws.cell(row=r, column=cols[sheet_col])
            old = cell.value
            if cell_type not in per_type:
                if old != ABSENT:
                    fail("%s, %s: the sheet holds %r but the column has no such type" % (sheet_col, cell_type, old))
                continue
            deposited = per_type[cell_type]["replication_rank_rv3"]
            if old != deposited:
                fail("%s, %s: the submitted sheet holds %r, the deposited rank on record is %r"
                     % (sheet_col, cell_type, old, deposited))
            new = per_type[cell_type]["replication_rank_corrected"]
            cell.value = new
            source_field = "%s[%s].replication_rank_corrected" % (field, cell_type)
            values.add(RANK_SHEET, "%d (%s)" % (r, cell_type), sheet_col, new, RV13, source_field,
                       cell=cell.coordinate, submitted_value=old, changed=(new != old))
            if new != old:
                n_changed += 1
                changes.append({"sheet": RANK_SHEET, "cell": cell.coordinate, "row": cell_type,
                                "column": sheet_col, "old": old, "new": new, "source_file": RV13,
                                "source_field": source_field})
        checks.append("%s: %d types; every submitted rank equals the deposited rank on record; %d cells change, "
                      "%d keep their value" % (sheet_col, len(per_type), n_changed, len(per_type) - n_changed))
    checks.append("the types that hold a rank in the two columns are the same before and after (a rank is written "
                  "only where the submitted sheet holds one); the column n_replications is not written")

    # ---- sheet 3 ---------------------------------------------------------------------------------------------
    ws = wb[SUMMARY_SHEET]
    cols = header_map(ws)
    rows = {ws.cell(row=r, column=cols["Species_pair"]).value: r for r in range(2, ws.max_row + 1)}
    if LEMUR_ROW not in rows:
        fail("sheet %r has no row %r" % (SUMMARY_SHEET, LEMUR_ROW))
    for r in rows.values():
        submitted_ratio = ws.cell(row=r, column=cols["obs_null_ratio"]).value
        if round(submitted_ratio, RATIO_DECIMALS) != submitted_ratio:
            fail("sheet %r, row %d: a submitted ratio has more than %d decimals" % (SUMMARY_SHEET, r, RATIO_DECIMALS))
    r = rows[LEMUR_ROW]
    ratio, field = jget(RV11, ["corrected", "obs_null_ratio"])
    n_types, _ = jget(RV11, ["corrected", "n_types"])
    n_genes, _ = jget(RV11, ["corrected", "genes"])
    p_value, _ = jget(RV11, ["corrected", "p_value"])
    if ws.cell(row=r, column=cols["n_types"]).value != n_types:
        fail("sheet 3: n_types of the mouse lemur row differs from the corrected run")
    if ws.cell(row=r, column=cols["n_genes"]).value != n_genes:
        fail("sheet 3: n_genes of the mouse lemur row differs from the corrected run")
    if ws.cell(row=r, column=cols["p_value"]).value != "%.2e" % p_value:
        fail("sheet 3: the p of the mouse lemur row as printed differs from the corrected run's")
    checks.append("sheet 3, mouse lemur row: n_types (%d), n_genes (%d) and the printed p (%s) agree with the "
                  "corrected run and are not written" % (n_types, n_genes, "%.2e" % p_value))
    cell = ws.cell(row=r, column=cols["obs_null_ratio"])
    old, new = cell.value, round(ratio, RATIO_DECIMALS)
    cell.value = new
    values.add(SUMMARY_SHEET, "%d (%s)" % (r, LEMUR_ROW), "obs_null_ratio", new, RV11, field, cell=cell.coordinate,
               submitted_value=old, changed=(new != old), source_value=ratio,
               rule="rounded to %d decimals, as the ratios of the sheet are" % RATIO_DECIMALS)
    if new != old:
        changes.append({"sheet": SUMMARY_SHEET, "cell": cell.coordinate, "row": LEMUR_ROW, "column": "obs_null_ratio",
                        "old": old, "new": new, "source_file": RV11, "source_field": field})

    # ---- write ----------------------------------------------------------------------------------------------
    save_workbook_fixed(wb, TARGET)
    with open(CHANGES, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["sheet", "cell", "row", "column", "old", "new", "source_file",
                                           "source_field"], lineterminator="\n")
        w.writeheader()
        w.writerows(changes)
    n_values, n_empty = values.save()

    # ---- read the written file back: only the listed cells differ from the submitted workbook ------------------
    a, b = openpyxl.load_workbook(SOURCE), openpyxl.load_workbook(TARGET)
    if a.sheetnames != b.sheetnames:
        fail("the sheets of the written workbook differ from the submitted ones")
    differing = []
    for name in a.sheetnames:
        wa, wb2 = a[name], b[name]
        if (wa.max_row, wa.max_column) != (wb2.max_row, wb2.max_column):
            fail("sheet %r changed its size" % name)
        for row in wa.iter_rows():
            for c in row:
                if c.value != wb2[c.coordinate].value:
                    differing.append((name, c.coordinate))
    listed = [(c["sheet"], c["cell"]) for c in changes]
    if sorted(differing) != sorted(listed):
        fail("the cells that differ from the submitted workbook are not the cells listed as changed")
    checks.append("read back: the written workbook differs from the submitted one in the %d listed cells and in "
                  "no other cell of any sheet" % len(listed))

    for c in checks:
        print("check:", c)
    print("cells written: %d; cells whose value changes: %d (listed in %s)" % (n_values, len(changes), rel(CHANGES)))
    for c in changes:
        print("   %-24s %-5s %-44s %-18s %6s -> %s" % (c["sheet"], c["cell"], c["row"], c["column"], c["old"], c["new"]))
    print("wrote", rel(TARGET))


if __name__ == "__main__":
    main()
