"""compare_with_first_build.py: the tables of the second pass against those of the first build (brief 10A, second pass).

The brief changes five tables (S10, S13, S15, S16, S17) and asks that every other table of tables/ be shown to be
byte-identical to the first build. This script reads each file of tables/ as the first build committed it (commit
FIRST_BUILD, through git show) and as it stands now, and writes tables/first_build_comparison.csv: one line for each
file, with the md5 of both and, for a table that changed, what changed, cell by cell. Nothing else is written and no
table is changed.

For the five changed tables it also checks that nothing changed beyond what the brief rules, and ends with status 1
if something did:
    S10   only cells of n_within_group_relabelings and log10_n_within_group_relabelings that were empty are filled
    S13   sheet 1: only the cells that inputs/S13_PUBLIC_CHANGES.csv names; sheet 2: the caption and the footnote
    S15   only the eight empty cells of the bootstrap interval, which now hold the dash
    S16   only the column measure
    S17   only the column prenatal_share_of_cells_used, which is gone

Usage (clone root):  .venv/bin/python -I -B docs/submission/plosone/revision/tables/src/compare_with_first_build.py
"""
import csv
import hashlib
import io
import subprocess
import sys

sys.dont_write_bytecode = True
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import openpyxl

from common import REPO, REVISION, TABLES, rel

FIRST_BUILD = "a2f344a"
OUT = TABLES / "first_build_comparison.csv"
CHANGES = REVISION / "inputs" / "S13_PUBLIC_CHANGES.csv"
CHANGED = ("S10_Table.csv", "S13_Table.xlsx", "S15_Table.csv", "S16_Table.csv", "S17_Table.csv")
problems = []


def first_build(path):
    done = subprocess.run(["git", "show", "%s:%s" % (FIRST_BUILD, rel(path))], capture_output=True, cwd=str(REPO))
    return done.stdout if done.returncode == 0 else None


def md5(data):
    return hashlib.md5(data).hexdigest()


def csv_table(data):
    rows = list(csv.reader(io.StringIO(data.decode("utf-8"), newline="")))
    return rows[0], rows[1:]


def s10(old, new):
    (h0, r0), (h1, r1) = csv_table(old), csv_table(new)
    filled, other = {}, 0
    if h0 != h1 or len(r0) != len(r1):
        problems.append("S10: the header or the number of rows changed")
        return "header or rows changed"
    for a, b in zip(r0, r1):
        for name, x, y in zip(h0, a, b):
            if x != y:
                if x == "" and name in ("n_within_group_relabelings", "log10_n_within_group_relabelings"):
                    filled[name] = filled.get(name, 0) + 1
                else:
                    other += 1
    if other:
        problems.append("S10: %d cells changed that were not empty relabeling cells" % other)
    return "%d rows, %d columns; cells filled that were empty: %s; other cells changed: %d" \
        % (len(r1), len(h1), ", ".join("%s %d" % kv for kv in filled.items()), other)


def s13(old, new):
    w0, w1 = openpyxl.load_workbook(io.BytesIO(old)), openpyxl.load_workbook(io.BytesIO(new))
    a, b = w0["S13 Table"], w1["S13 Table"]
    header = [str(c.value).replace("\n", " ") for c in b[1]]
    if [str(c.value).replace("\n", " ") for c in a[1]] != header or a.max_row != b.max_row:
        problems.append("S13: the header or the number of rows changed")
    with CHANGES.open(newline="", encoding="utf-8") as fh:
        named = {(r["number"], r["column"]) for r in csv.DictReader(fh)}
    differ, by_column = set(), {}
    for ra, rb in zip(a.iter_rows(min_row=2, values_only=True), b.iter_rows(min_row=2, values_only=True)):
        for name, x, y in zip(header, ra, rb):
            if (x or "") != (y or ""):
                differ.add((rb[0], name))
                by_column[name] = by_column.get(name, 0) + 1
    if differ != named:
        problems.append("S13: the cells that changed are not the cells the changes file names (%d changed and not "
                        "named, %d named and not changed)" % (len(differ - named), len(named - differ)))
    empty = sum(1 for rb in b.iter_rows(min_row=2, values_only=True) for name, y in zip(header, rb)
                if name in ("Status", "Figure/Table") and not y)
    s0 = [c.value or "" for c in w0["Caption and footnote"]["A"]]
    s1 = [c.value or "" for c in w1["Caption and footnote"]["A"]]
    same_lines = sum(1 for x in s1 if x in s0)
    return "%d rows, %d columns; cells changed on sheet 1: %d (%s), the %d cells the changes file names: %s; empty " \
        "cells of Status and Figure/Table: %d; sheet 2: %d lines (first build %d), of which %d stand as in the first " \
        "build" % (b.max_row - 1, len(header), len(differ), ", ".join("%s %d" % kv for kv in sorted(by_column.items())),
                   len(named), differ == named, empty, len(s1), len(s0), same_lines)


def s15(old, new):
    (h0, r0), (h1, r1) = csv_table(old), csv_table(new)
    dashed, other = 0, 0
    if h0 != h1 or len(r0) != len(r1):
        problems.append("S15: the header or the number of rows changed")
    for a, b in zip(r0, r1):
        for name, x, y in zip(h0, a, b):
            if x != y:
                if x == "" and y == "-" and name.startswith("bootstrap_ci95"):
                    dashed += 1
                else:
                    other += 1
    if other or dashed != 8:
        problems.append("S15: %d cells dashed, %d other cells changed" % (dashed, other))
    return "%d rows, %d columns; empty cells of the bootstrap interval that now hold the dash: %d; other cells " \
        "changed: %d; empty cells left: %d" % (len(r1), len(h1), dashed, other, sum(c == "" for r in r1 for c in r))


def s16(old, new):
    (h0, r0), (h1, r1) = csv_table(old), csv_table(new)
    names, other = {}, 0
    if h0 != h1 or len(r0) != len(r1):
        problems.append("S16: the header or the number of rows changed")
    for a, b in zip(r0, r1):
        for name, x, y in zip(h0, a, b):
            if x != y:
                if name == "measure":
                    names.setdefault(x, set()).add(y)
                else:
                    other += 1
    if other or any(len(v) != 1 for v in names.values()) or len(names) != 6:
        problems.append("S16: %d other cells changed; names %r" % (other, names))
    return "%d rows, %d columns; the column measure renamed in every row (%s); other cells changed: %d" \
        % (len(r1), len(h1), "; ".join("%s to '%s'" % (k, sorted(v)[0]) for k, v in names.items()), other)


def s17(old, new):
    (h0, r0), (h1, r1) = csv_table(old), csv_table(new)
    gone = [c for c in h0 if c not in h1]
    added = [c for c in h1 if c not in h0]
    other = 0
    for a, b in zip(r0, r1):
        da, db = dict(zip(h0, a)), dict(zip(h1, b))
        other += sum(1 for c in h1 if c in da and da[c] != db[c])
    was_empty = all(dict(zip(h0, a)).get(c, "") == "" for a in r0 for c in gone)
    if gone != ["prenatal_share_of_cells_used"] or added or other or len(r0) != len(r1) or not was_empty:
        problems.append("S17: columns gone %r, added %r, other cells changed %d" % (gone, added, other))
    return "%d rows, %d columns (first build %d); column dropped: %s, empty in every row of the first build: %s; " \
        "other cells changed: %d" % (len(r1), len(h1), len(h0), ", ".join(gone), was_empty, other)


def main():
    describe = {"S10_Table.csv": s10, "S13_Table.xlsx": s13, "S15_Table.csv": s15, "S16_Table.csv": s16,
                "S17_Table.csv": s17}
    lines = []
    for path in sorted(p for p in TABLES.iterdir() if p.is_file() and p.name != OUT.name):
        now = path.read_bytes()
        old = first_build(path)
        if old is None:
            lines.append({"file": path.name, "md5_first_build": "", "md5_now": md5(now), "byte_identical": "",
                          "what": "new in the second pass"})
            continue
        same = old == now
        what = ""
        if path.name in describe:
            what = describe[path.name](old, now)
            if same:
                problems.append("%s was to change and is byte-identical" % path.name)
        elif not same and path.name != "table_values.json":
            problems.append("%s changed and was not to change" % path.name)
        if path.name == "table_values.json":
            import json
            a, b = json.loads(old.decode("utf-8")), json.loads(now.decode("utf-8"))
            what = "values %d (first build %d); cells listed as empty %d (first build %d: %s)" \
                % (sum(b["counts"].values()), sum(a["counts"].values()), len(b["empty"]), len(a["empty"]),
                   ", ".join("%s %d" % kv for kv in a["empty_counts"].items()))
        lines.append({"file": path.name, "md5_first_build": md5(old), "md5_now": md5(now),
                      "byte_identical": "yes" if same else "no", "what": what})
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(lines[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(lines)
    identical = [x["file"] for x in lines if x["byte_identical"] == "yes"]
    print("files of tables/: %d; byte-identical to the first build (%s): %d; changed: %d; new: %d"
          % (len(lines), FIRST_BUILD, len(identical), sum(x["byte_identical"] == "no" for x in lines),
             sum(x["byte_identical"] == "" for x in lines)))
    print("byte-identical: " + ", ".join(identical))
    for x in lines:
        if x["byte_identical"] != "yes":
            print("%-28s %s" % (x["file"], x["what"] or "(changed)"))
    if problems:
        print("PROBLEMS: %d" % len(problems))
        for p in problems:
            print("  " + p)
    print("wrote", rel(OUT))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
