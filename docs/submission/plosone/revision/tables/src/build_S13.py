"""build_S13.py: S13 Table of the review copy (brief 10A, Part 3; second pass, Part 2).

The public form of the closed inventory analysis/redteam/revision/s13_inventory_closed_v2.csv: 219 entries, every
value unchanged. No analysis is run and no value is computed.

Reads
  analysis/redteam/revision/s13_inventory_closed_v2.csv          every value
  docs/supplementary_materials/table_S13_test_inventory.xlsx     the submitted table: its column names and order,
                                                                 its header look, and its columns "Status" and
                                                                 "Figure/Table" for the 64 submitted rows
  tables/src/s13_public_text.csv                                 the wording for readers: number, description, note
  tables/src/s13_public_text_other_cells.csv                     the cells of other columns: number, column, text
                                                                 (a fourth column, read by s13_compare_numeric.py,
                                                                 names the identifiers with a digit that the text
                                                                 replaces). The column is a column of the closed
                                                                 table for a reworded cell, or one of the two
                                                                 public columns "Status" and "Figure/Table"
  docs/submission/plosone/revision/text/manuscript_combined.txt  the title and caption of S13 Table as revised
  docs/submission/plosone/revision/inputs/SUPPORTING_TEXT_PROPOSED.md   the footnote (nine items in the second issue)

Second pass of brief 10A. The two wording files were changed by apply_s13_public_changes.py from the adviser's file
inputs/S13_PUBLIC_CHANGES.csv (amendment 1 of the brief 10A block of PLAN.md, rule 2); this script reads the two
files and not the changes file, so the public wording has one source. What changed here: the cells "Status" and
"Figure/Table" are read from the other-cells file where it holds them (the 155 entries added in revision, and T51),
and a cell of either column may no longer be empty.

Columns of the sheet "S13 Table"
  The eleven columns of the submitted table, names and order kept, with one change of necessity: the submitted
  header "Bonferroni p (k=55)" names the size of the family, which is now the number of family rows of the closed
  table, so the header is formed from that count. Then the columns the submitted table lacks: Class, Status in
  revision, Label, Significance status, Note, Source file, Source field.

  ID, n, Value        number, n and value of the closed table, as written there (a reworded text value keeps
                      every number; s13_compare_numeric.py checks it)
  Raw p               family rows: raw_p of the closed table, with a leading "≤ " where the closed table marks a
                      bound; "no p-value" for the family row without one. Pass-rate rows: the closed table's
                      counts, "<cells_passing> of <cells> pass" (the submitted table also printed its pass
                      counts in this column). Descriptive rows: an em dash.
  Bonferroni p        family rows: corrected_p of the closed table, a bound shown as a bound. Rows outside the
                      family: an em dash, as the caption says.
  Status, Figure/Table   the cell that s13_public_text_other_cells.csv holds for the row, if it holds one (the
                      155 rows added in revision, written by the adviser; T51's Figure/Table); otherwise the
                      submitted table's cell (the 64 rows it has). The build stops if a cell is empty.
  Category, Test Type, Statistic, Class, Status in revision, Label, Significance status, Source file, Source field
                      the closed table's cells, or the reworded cell where the second csv holds one
  Description, Note   s13_public_text.csv

The sheet "Caption and footnote" holds the title and caption of S13 Table as the revised manuscript has them and
the items of the footnote as the supporting input file has them.

Checks before the file is written (the build stops if one fails): the wording file names exactly the 219 rows, in
order; every reworded cell names a row and a column that exist; the "Status" and "Figure/Table" cells of the
submitted workbook are those the closed table's notes record for the 64 submitted rows; a bound is marked on the
raw p wherever it is marked on the corrected p of a row whose corrected p is below 1.

Writes tables/S13_Table.xlsx and the entries of S13 Table in tables/table_values.json. Two further scripts read
the written file: s13_compare_numeric.py and s13_public_check.py.

Usage (clone root):  .venv/bin/python -I -B docs/submission/plosone/revision/tables/src/build_S13.py
"""
import copy
import csv
import re
import sys

sys.dont_write_bytecode = True
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "text" / "src"))

import openpyxl
from openpyxl.styles import Alignment, Font

import proposed_inputs as P                                    # the parser of the two input files
from common import BUILD_DATE, REVISION, SRC, SUPP, TABLES, Values, csv_rows, rel, save_workbook_fixed

CLOSED = "analysis/redteam/revision/s13_inventory_closed_v2.csv"
SUBMITTED = SUPP / "table_S13_test_inventory.xlsx"
PUBLIC = SRC / "s13_public_text.csv"
OTHER = SRC / "s13_public_text_other_cells.csv"
MANUSCRIPT = REVISION / "text" / "manuscript_combined.txt"
OUT = TABLES / "S13_Table.xlsx"

EM_DASH = chr(0x2014)
BOUND = chr(0x2264) + " "
SHEET = "S13 Table"
SHEET2 = "Caption and footnote"
NEW_COLUMNS = ["Class", "Status in revision", "Label", "Significance status", "Note", "Source file", "Source field"]
PUBLIC_ONLY = ("Status", "Figure/Table")     # columns of the public table that the closed table does not hold
# public column -> column of the closed table (None: formed in this script or read elsewhere)
FROM_CLOSED = {"ID": "number", "Category": "category", "Test Type": "test_type", "n": "n", "Statistic": "statistic",
               "Value": "value", "Class": "class", "Status in revision": "status", "Label": "label",
               "Significance status": "significance_status", "Source file": "source_file",
               "Source field": "source_field"}
NEW_WIDTHS = {"Class": 12, "Status in revision": 16, "Label": 26, "Significance status": 30, "Note": 70,
              "Source file": 50, "Source field": 50}


def fail(message):
    sys.exit("build_S13: STOPPED: " + message)


def main():
    closed = csv_rows(CLOSED)
    numbers = [r["number"] for r in closed]
    family = [r for r in closed if r["class"] == "family"]
    with PUBLIC.open(newline="", encoding="utf-8") as fh:
        public = list(csv.DictReader(fh))
    if [r["number"] for r in public] != numbers:
        fail("s13_public_text.csv does not name the %d rows of the closed table in order" % len(numbers))
    public = {r["number"]: r for r in public}
    with OTHER.open(newline="", encoding="utf-8") as fh:
        other_rows = list(csv.DictReader(fh))
    other = {}
    for r in other_rows:
        if r["number"] not in numbers or (r["column"] not in closed[0] and r["column"] not in PUBLIC_ONLY):
            fail("s13_public_text_other_cells.csv names a row or column that does not exist: %r" % r)
        if (r["number"], r["column"]) in other:
            fail("s13_public_text_other_cells.csv names a cell twice: %r" % r)
        other[(r["number"], r["column"])] = r["text"]

    # ---- the submitted workbook ---------------------------------------------------------------------------------
    sub_wb = openpyxl.load_workbook(SUBMITTED)
    sub_ws = sub_wb[sub_wb.sheetnames[0]]
    sub_header = [c.value for c in sub_ws[1]]
    sub_cols = {name: i for i, name in enumerate(sub_header)}
    corrected_header = [h for h in sub_header if h.startswith("Bonferroni p")]
    if len(corrected_header) != 1 or not re.search(r"k=\d+", corrected_header[0]):
        fail("the submitted table has no single 'Bonferroni p (k=...)' column: %r" % sub_header)
    new_corrected_header = re.sub(r"k=\d+", "k=%d" % len(family), corrected_header[0])
    submitted = {}
    for row in sub_ws.iter_rows(min_row=2, values_only=True):
        if row[0] in numbers:
            submitted[row[0]] = row
    for number, row in submitted.items():
        note = [r for r in closed if r["number"] == number][0]["note"]
        expected = "Status in the submitted table: %s; shown in: %s." % (row[sub_cols["Status"]],
                                                                         row[sub_cols["Figure/Table"]])
        if not note.startswith(expected):
            fail("%s: the submitted workbook's Status and Figure/Table are not those the closed table records"
                 % number)

    header = [new_corrected_header if h == corrected_header[0] else h for h in sub_header] + NEW_COLUMNS
    values = Values("S13 Table")
    table = []
    from_wording = {column: 0 for column in PUBLIC_ONLY}
    for r in closed:
        number = r["number"]
        row_name = number

        def closed_cell(column):
            if (number, column) in other:
                return other[(number, column)], rel(OTHER), "row[number=%s, column=%s].text" % (number, column)
            return r[column], CLOSED, "row[number=%s].%s" % (number, column)

        out = {}
        for column, source_column in FROM_CLOSED.items():
            value, source, field = closed_cell(source_column)
            out[column] = value
            if column != "ID":
                values.add(SHEET, row_name, column, value, source, field)
        out["Description"] = public[number]["description"]
        out["Note"] = public[number]["note"]

        raw_bound = r["raw_p_bound"] == "<="
        corrected_bound = r["corrected_p_bound"] == "<="
        if r["class"] == "family":
            if r["raw_p"]:
                out["Raw p"] = (BOUND if raw_bound else "") + r["raw_p"]
                values.add(SHEET, row_name, "Raw p", out["Raw p"], CLOSED,
                           "row[number=%s].raw_p%s" % (number, " (with raw_p_bound)" if raw_bound else ""))
                out[new_corrected_header] = (BOUND if corrected_bound else "") + r["corrected_p"]
                values.add(SHEET, row_name, new_corrected_header, out[new_corrected_header], CLOSED,
                           "row[number=%s].corrected_p%s" % (number, " (with corrected_p_bound)"
                                                             if corrected_bound else ""))
                if corrected_bound and not raw_bound:
                    fail("%s: a bound on the corrected p without a bound on the raw p" % number)
                if raw_bound and not corrected_bound and float(r["corrected_p"]) < 1:
                    fail("%s: a bound on the raw p is not carried to a corrected p below 1" % number)
            else:
                if r["corrected_p"]:
                    fail("%s: a corrected p without a raw p" % number)
                out["Raw p"] = out[new_corrected_header] = "no p-value"
                values.add(SHEET, row_name, "Raw p", "no p-value", CLOSED,
                           "row[number=%s].raw_p is empty; raw_p_how: %s" % (number, r["raw_p_how"]))
        else:
            if r["raw_p"] or r["corrected_p"]:
                fail("%s: a row outside the family carries a p" % number)
            out[new_corrected_header] = EM_DASH
            if r["class"] == "pass rate":
                if not (r["cells"] and r["cells_passing"]):
                    fail("%s: a pass-rate row without its counts" % number)
                out["Raw p"] = "%s of %s pass" % (r["cells_passing"], r["cells"])
                values.add(SHEET, row_name, "Raw p", out["Raw p"], CLOSED,
                           "row[number=%s].cells_passing and .cells" % number)
            else:
                out["Raw p"] = EM_DASH
        for column in PUBLIC_ONLY:
            if (number, column) in other:
                out[column] = other[(number, column)]
                values.add(SHEET, row_name, column, out[column], rel(OTHER),
                           "row[number=%s, column=%s].text" % (number, column))
                from_wording[column] += 1
            elif number in submitted:
                out[column] = submitted[number][sub_cols[column]]
                values.add(SHEET, row_name, column, out[column], rel(SUBMITTED),
                           "sheet %r, row with ID %s, column %r" % (sub_ws.title, number, column))
            else:
                fail("%s: no cell for %r: the submitted table has no such row and the wording file holds none"
                     % (number, column))
            if not out[column]:
                fail("%s: the cell %r is empty" % (number, column))
        table.append(out)

    # ---- the caption and the footnote -----------------------------------------------------------------------------
    lines = P.read_text_lines(MANUSCRIPT)
    title = [i for i, line in enumerate(lines) if line.startswith("S13 Table. ")]
    if len(title) != 1:
        fail("the revised manuscript does not hold one line that starts 'S13 Table. '")
    caption_title, caption = lines[title[0]], lines[title[0] + 1]
    supp = P.parse_supporting(REVISION / "inputs" / "SUPPORTING_TEXT_PROPOSED.md")
    footnote = supp["s13_footnote"]
    entry = [e for e in supp["caption_entries"] if e.get("item") == "S13 Table"]
    if len(entry) != 1 or entry[0]["paragraph_blocks"][0][0] != caption:
        fail("the caption in the revised manuscript is not the caption of the supporting input file")
    stated = re.search(r"taken over the (\d+)-member inferential family", caption)
    if not stated or int(stated.group(1)) != len(family):
        fail("the caption does not state the family size of the closed table (%d)" % len(family))
    stated = re.search(r"The inventory has (\d+) entries", caption)
    if not stated or int(stated.group(1)) != len(closed):
        fail("the caption does not state the number of entries of the closed table (%d)" % len(closed))

    # ---- the workbook ---------------------------------------------------------------------------------------------
    wb = openpyxl.Workbook()
    wb.properties.created = BUILD_DATE          # a new workbook takes the clock; the fixed date keeps the bytes
    ws = wb.active
    ws.title = SHEET
    last = sub_ws.cell(row=1, column=len(sub_header))
    body_template = [sub_ws.cell(row=2, column=i + 1) for i in range(len(sub_header))]
    for i, name in enumerate(header, 1):
        cell = ws.cell(row=1, column=i, value=name)
        template = sub_ws.cell(row=1, column=i) if i <= len(sub_header) else last
        cell.font = copy.copy(template.font)
        cell.fill = copy.copy(template.fill)
        cell.border = copy.copy(template.border)
        cell.alignment = copy.copy(template.alignment)
        letter = cell.column_letter
        if i <= len(sub_header):
            ws.column_dimensions[letter].width = sub_ws.column_dimensions[letter].width
        else:
            ws.column_dimensions[letter].width = NEW_WIDTHS[name]
    for k, out in enumerate(table, 2):
        for i, name in enumerate(header, 1):
            cell = ws.cell(row=k, column=i, value=out[name])
            cell.number_format = "@"
            template = body_template[i - 1] if i <= len(sub_header) else body_template[2]
            cell.font = copy.copy(template.font)
            cell.border = copy.copy(template.border)
            cell.alignment = Alignment(wrap_text=True, vertical="top",
                                       horizontal=template.alignment.horizontal)
    ws.freeze_panes = sub_ws.freeze_panes

    ws2 = wb.create_sheet(SHEET2)
    ws2.column_dimensions["A"].width = 150
    texts = [caption_title, caption, ""] + footnote
    for k, text in enumerate(texts, 1):
        cell = ws2.cell(row=k, column=1, value=text)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        if k == 1:
            cell.font = Font(bold=True)
    save_workbook_fixed(wb, OUT)

    # ---- read back --------------------------------------------------------------------------------------------------
    back = openpyxl.load_workbook(OUT)
    b = back[SHEET]
    if [c.value for c in b[1]] != header or b.max_row != len(table) + 1:
        fail("the written sheet does not read back with its header and %d rows" % len(table))
    for k, out in enumerate(table, 2):
        for i, name in enumerate(header, 1):
            got = b.cell(row=k, column=i).value
            if (got or "") != out[name]:
                fail("row %d, column %r does not read back as built" % (k, name))
    if [c.value or "" for c in back[SHEET2]["A"]] != texts:
        fail("the second sheet does not read back as built")
    n_values, n_empty = values.save()

    counts = {}
    for r in closed:
        counts[r["class"]] = counts.get(r["class"], 0) + 1
    print("rows: %d (%s); columns: %d" % (len(table), "; ".join("%d %s" % (v, k) for k, v in counts.items()),
                                          len(header)))
    print("columns: " + " | ".join(h.replace("\n", " ") for h in header))
    print("header of the corrected column: %r (submitted: %r)" % (new_corrected_header, corrected_header[0]))
    print("descriptions reworded against the closed table: %d of %d; notes: %d; other cells reworded: %d"
          % (sum(1 for r in closed if public[r["number"]]["description"] != r["description"]), len(closed),
             sum(1 for r in closed if public[r["number"]]["note"]), len(other)))
    print("Status and Figure/Table: %d rows of the submitted table; cells read from the wording file: %s; "
          "empty cells in the two columns: %d"
          % (len(submitted), ", ".join("%s %d" % kv for kv in from_wording.items()),
             sum(1 for out in table for column in PUBLIC_ONLY if not out[column])))
    print("second sheet: title, caption and %d footnote items" % len(footnote))
    print("values recorded: %d; cells left empty and listed: %d" % (n_values, n_empty))
    print("wrote", rel(OUT))


if __name__ == "__main__":
    main()
