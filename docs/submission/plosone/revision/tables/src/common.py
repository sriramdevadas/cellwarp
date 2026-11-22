"""common.py: paths, readers and the value record shared by the table scripts of the review copy (brief 10A).

Every value that a script of this folder writes into a table is read from a stored result file through jget() or
csv_rows(), and is recorded with the file and the field it came from. The record of all tables is
tables/table_values.json: one entry per value, with the table, the sheet, the row, the column, the value as
written, the source file and the source field. A script replaces the entries of its own table and leaves the
others, so the tables can be built one at a time and in any order.

No value is typed here or in the scripts that import this module.
"""
import csv
import datetime
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True

SRC = Path(__file__).resolve().parent        # docs/submission/plosone/revision/tables/src
TABLES = SRC.parent                            # docs/submission/plosone/revision/tables
REVISION = TABLES.parent                       # docs/submission/plosone/revision
REPO = REVISION.parents[3]                     # the clone
SUPP = REPO / "docs/supplementary_materials"   # the submitted supporting tables (read only)
RV = REPO / "analysis/redteam/revision"        # the stored results of the revision (read only)
VALUES = TABLES / "table_values.json"

# The order of the tables in table_values.json.
TABLE_ORDER = ["S%d Table" % i for i in range(1, 19)]

_json_cache = {}


def rel(path):
    """A path of the clone, written relative to its root."""
    return str(Path(path).relative_to(REPO)) if Path(path).is_absolute() else str(path)


def load_json(path):
    """A stored result file, read once. `path` is relative to the clone."""
    key = str(path)
    if key not in _json_cache:
        with open(REPO / path, encoding="utf-8") as fh:
            _json_cache[key] = json.load(fh)
    return _json_cache[key]


def csv_rows(path):
    """The rows of a stored CSV file as dictionaries. `path` is relative to the clone."""
    with open(REPO / path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def field_text(steps):
    """The written form of a field path: keys joined by dots, list positions and selectors in brackets."""
    out = ""
    for step in steps:
        if isinstance(step, dict):
            out += "[" + ",".join("%s=%s" % (k, v) for k, v in step.items()) + "]"
        elif isinstance(step, int):
            out += "[%d]" % step
        else:
            out += ("." if out else "") + str(step)
    return out


def jget(path, steps):
    """Read one value from a stored JSON file.

    `steps` is a list: a string is a key of an object, an integer a position in a list, and a dictionary selects
    the one element of a list of objects whose fields equal the dictionary's (exactly one must match).
    Returns (value, field text). Raises if the path does not lead to exactly one value.
    """
    node = load_json(path)
    for i, step in enumerate(steps):
        where = "%s: %s" % (path, field_text(steps[:i + 1]))
        if isinstance(step, dict):
            if not isinstance(node, list):
                raise KeyError("%s: a selector needs a list" % where)
            hits = [e for e in node if isinstance(e, dict) and all(e.get(k) == v for k, v in step.items())]
            if len(hits) != 1:
                raise KeyError("%s: %d elements match, expected 1" % (where, len(hits)))
            node = hits[0]
        elif isinstance(step, int):
            if not isinstance(node, list) or not -len(node) <= step < len(node):
                raise KeyError("%s: no such position" % where)
            node = node[step]
        else:
            if not isinstance(node, dict) or step not in node:
                raise KeyError("%s: no such key" % where)
            node = node[step]
    return node, field_text(steps)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


# The date written into a workbook built here (its "modified" property and the date of each entry of the
# file's zip container), in place of the clock, so that building a table again gives the same bytes.
# It is the date of brief 10A. It is file metadata, not a value of any table.
BUILD_DATE = datetime.datetime(2026, 11, 22, 0, 0, 0)


def save_workbook_fixed(workbook, path):
    """Save an openpyxl workbook with BUILD_DATE in place of the clock (see BUILD_DATE)."""
    from openpyxl.writer.excel import ExcelWriter

    workbook.properties.modified = BUILD_DATE
    buffer = io.BytesIO()
    archive = zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED)
    ExcelWriter(workbook, archive).save()          # writes the parts and closes the archive
    written = zipfile.ZipFile(io.BytesIO(buffer.getvalue()))
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as out:
        for info in written.infolist():
            fixed = zipfile.ZipInfo(info.filename, date_time=BUILD_DATE.timetuple()[:6])
            fixed.compress_type = zipfile.ZIP_DEFLATED
            fixed.external_attr = 0o644 << 16
            out.writestr(fixed, written.read(info.filename))


class Values:
    """The value record of one table."""

    def __init__(self, table):
        if table not in TABLE_ORDER:
            raise ValueError("unknown table %r" % table)
        self.table = table
        self.entries = []
        self.empty = []      # cells left empty because no stored result holds the value

    def add(self, sheet, row, column, value, source_file, source_field, **more):
        """Record one value as written. `row` and `column` name the cell as a reader finds it."""
        entry = {"table": self.table, "sheet": sheet, "row": row, "column": column, "value": value,
                 "source_file": str(source_file), "source_field": source_field}
        entry.update(more)
        self.entries.append(entry)
        return value

    def add_empty(self, sheet, row, column, why):
        """Record a cell that is left empty because no stored result holds its value."""
        self.empty.append({"table": self.table, "sheet": sheet, "row": row, "column": column, "why": why})

    def save(self):
        """Replace this table's entries in table_values.json and keep those of the other tables."""
        doc = {"what": "One entry for every value that a script under tables/src/ wrote into a supporting table "
                       "of the review copy (brief 10A): the table, sheet, row and column, the value as written, "
                       "and the file and field it was read from. 'empty' lists the cells left empty because no "
                       "stored result holds the value. Byte copies of submitted tables have no entry.",
               "values": [], "empty": []}
        if VALUES.exists():
            with open(VALUES, encoding="utf-8") as fh:
                old = json.load(fh)
            doc["values"] = [e for e in old.get("values", []) if e["table"] != self.table]
            doc["empty"] = [e for e in old.get("empty", []) if e["table"] != self.table]
        doc["values"].extend(self.entries)
        doc["empty"].extend(self.empty)
        doc["values"].sort(key=lambda e: TABLE_ORDER.index(e["table"]))     # stable: keeps the order within a table
        doc["empty"].sort(key=lambda e: TABLE_ORDER.index(e["table"]))
        doc["counts"] = {t: sum(1 for e in doc["values"] if e["table"] == t) for t in TABLE_ORDER
                         if any(e["table"] == t for e in doc["values"])}
        doc["empty_counts"] = {t: sum(1 for e in doc["empty"] if e["table"] == t) for t in TABLE_ORDER
                               if any(e["table"] == t for e in doc["empty"])}
        with open(VALUES, "w", encoding="utf-8") as fh:
            json.dump(doc, fh, indent=1, ensure_ascii=False)
            fh.write("\n")
        return len(self.entries), len(self.empty)
