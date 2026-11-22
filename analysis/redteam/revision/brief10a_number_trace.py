#!/usr/bin/env python3
"""
brief10a_number_trace.py -- the numbers that the main-text entries bring in, looked up in the stored results
(brief 10A, Part 6; point 1 of the list at the end of MAIN_TEXT_PROPOSED.md).

Paper PONE-D-26-42571, major revision, 2026-11-22. Nothing is computed from data. For each of the 51 entries of
the main input file the script takes the numbers that stand in the revised lines of the entry and did not stand
in the submitted lines it replaces (a number that only moved is not new), and looks each one up, at the precision
the text prints, among the values that result files store. It writes
analysis/redteam/revision/number_trace_brief10a.csv, one row for each such number, and number_trace_brief10a.json,
the counts.

What this can and cannot show. A hit says that a stored value rounds to the printed number. It does not say that
the value is the one the sentence is about: at two decimals many stored values round to the same number. Hits are
therefore graded. "strong": the printed number has three or more significant digits after rounding (0.807, 62,708,
1.2%), and the file and field of a stored value that rounds to it are given. "weak": fewer digits, so a hit is
little evidence. "not found": no stored value among the files searched rounds to it; the number may be a count
made for the text, a difference or a share worked out from stored values, or a value from a file not searched.
The points of the to-confirm list that name single values are checked one by one, against the named field, in
brief10a_to_confirm.py; this script is the wide and shallow pass.

Where the stored values come from (all read, none written)
    analysis/redteam/revision/s13_inventory_closed_v2.csv (value, raw p, corrected p, n, cells)
    docs/submission/plosone/revision/tables/table_values.json (every value the table scripts of Part 3 wrote,
        with its source file and field) and the byte-copied tables S2 to S9, S11, S12
    the JSON result files under analysis/redteam/revision, analysis/redteam/gate1 (and followup), gate2, gate3,
        analysis/simulation_study, analysis/conserved_contribution, analysis/ranking_replication,
        analysis/within_species_matched, and the CSV analysis/expanded_negative_controls/within_species_pairs.csv

Numbers left out as not being results: reference and figure numbers, dates, accession numbers, addresses,
version strings, and whole numbers below 100 (counts of types, donors, pairs and the like, which the text states
and the stored files rarely hold as a field of their own). Their count is printed.

Usage:  .venv/bin/python -I -B analysis/redteam/revision/brief10a_number_trace.py
"""

import csv
import glob
import json
import math
import re
import sys
from pathlib import Path

import openpyxl

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PLOS = REPO / "docs/submission/plosone"
REV = PLOS / "revision"
OUT = HERE / "number_trace_brief10a.csv"
MINUS = chr(0x2212)
SUPER = {chr(0x2070): "0", chr(0xB9): "1", chr(0xB2): "2", chr(0xB3): "3", chr(0x2074): "4", chr(0x2075): "5",
         chr(0x2076): "6", chr(0x2077): "7", chr(0x2078): "8", chr(0x2079): "9", chr(0x207B): "-"}
SUPER_CLASS = "[" + "".join(SUPER) + "]"
SCI = re.compile(r"(\d+(?:\.\d+)?) %s 10(%s+)" % (chr(0xD7), SUPER_CLASS))
TOKEN = re.compile(r"(?<![\w.,/:%s+-])([+%s-]?)(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?(%%?)(?![\w/]|[.,:]\d|-\d)" % (MINUS, MINUS))
JSON_GLOBS = ["analysis/redteam/revision/rv*.json", "analysis/redteam/revision/l5*.json",
              "analysis/redteam/revision/fig4c_simulation_replicates.json", "analysis/redteam/gate1/*.json",
              "analysis/redteam/gate1/followup/*.json", "analysis/redteam/gate2/*.json",
              "analysis/redteam/gate3/*.json", "analysis/simulation_study/*.json",
              "analysis/conserved_contribution/*results*.json", "analysis/ranking_replication/*.json",
              "analysis/within_species_matched/*.json"]
MAX_LIST = 120          # longer lists are per-cell or per-draw arrays, not results the text quotes
MAX_BYTES = 60_000_000


def lines_of(path):
    return [None] + path.read_text(encoding="utf-8").split("\n")


def clean(text):
    """Take out what is not a result: citations, addresses, dates, accessions, labels of figures and tables."""
    text = re.sub(r"\[\d+(?:[,%s-]\d+)*\]" % chr(0x2013), " ", text)
    text = re.sub(r"https?://\S+|\S+@\S+|\b10\.\d{4,}/\S+", " ", text)
    text = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", " ", text)
    text = re.sub(r"\b(?:GSE|OMIX|CRA|TSP)\d+\b", " ", text)
    text = re.sub(r"\b(?:Fig|Table|section|sections|Results section|Level|version|v|Sun|Scheme)\s?\d+[A-Z]?\b",
                  " ", text)
    text = re.sub(r"\bS\d+ (?:Fig|Table|Text)\b|\b10x\b|\b\d+(?:[- ]way|[′']|-seq\d*)|\bv\d[\w.]*", " ", text)
    return text


def tokens(text):
    """[(printed text, value, decimals, kind)] for the numbers of a text that can be results."""
    out, small = [], 0
    text = clean(text)
    for found in SCI.finditer(text):
        mantissa, exponent = found.group(1), "".join(SUPER[c] for c in found.group(2))
        out.append((found.group(0), float(mantissa) * 10 ** int(exponent), len(mantissa.replace(".", "")), "scientific"))
    text = SCI.sub(" ", text)
    text = re.sub(r"10%s+" % SUPER_CLASS, " ", text)            # bare powers of ten: bounds, not values
    for found in TOKEN.finditer(text):
        sign, whole, frac, percent = found.groups()
        value = float(whole.replace(",", "") + (frac or ""))
        if sign in ("-", MINUS):
            value = -value
        if not frac and "," not in whole and abs(value) < 100 and not percent:
            small += 1
            continue
        kind = "percent" if percent else ("decimal" if frac else "integer")
        out.append((found.group(0), value, len(frac) - 1 if frac else 0, kind, bool(sign)))
    return out, small


def significant(printed):
    digits = re.sub(r"[^0-9]", "", printed.split(chr(0xD7))[0]).lstrip("0")
    return len(digits)


def leaves(value, path):
    if isinstance(value, dict):
        for key, item in value.items():
            yield from leaves(item, path + "." + str(key) if path else str(key))
    elif isinstance(value, list):
        if len(value) <= MAX_LIST:
            for i, item in enumerate(value):
                yield from leaves(item, "%s[%d]" % (path, i))
    elif isinstance(value, bool) or value is None:
        return
    elif isinstance(value, (int, float)):
        if isinstance(value, float) and not math.isfinite(value):
            return
        yield path, float(value)
    elif isinstance(value, str) and re.fullmatch(r"[-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?", value.strip()):
        yield path, float(value)


def build_pool():
    pool = []       # (value, where)
    with (HERE / "s13_inventory_closed_v2.csv").open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            for column in ("value", "raw_p", "corrected_p", "n", "cells", "cells_passing"):
                for token in re.findall(r"[-+]?\d[\d,]*\.?\d*(?:e[-+]?\d+)?", row[column].replace(MINUS, "-")):
                    try:
                        pool.append((float(token.replace(",", "")),
                                     "s13_inventory_closed_v2.csv: %s, %s" % (row["number"], column)))
                    except ValueError:
                        pass
    table_values = json.loads((REV / "tables/table_values.json").read_text(encoding="utf-8"))
    entries = table_values["values"] if isinstance(table_values, dict) else table_values
    for item in entries:
        for path, value in leaves(item.get("value"), ""):
            pool.append((value, "%s :: %s (written to %s)" % (item.get("source_file"), item.get("source_field"),
                                                              item.get("table"))))
    files = 0
    for pattern in JSON_GLOBS:
        for name in sorted(glob.glob(str(REPO / pattern))):
            path = Path(name)
            if path.stat().st_size > MAX_BYTES or path.name.startswith("s13_inventory"):
                continue
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (ValueError, UnicodeDecodeError):
                continue
            files += 1
            for where, value in leaves(data, ""):
                pool.append((value, "%s :: %s" % (path.relative_to(REPO), where)))
    for name in sorted(glob.glob(str(REV / "tables/S*_Table.csv"))) + \
            [str(REPO / "analysis/expanded_negative_controls/within_species_pairs.csv")]:
        path = Path(name)
        with path.open(newline="", encoding="utf-8") as fh:
            for r, row in enumerate(csv.reader(fh), 1):
                for c, cell in enumerate(row, 1):
                    if re.fullmatch(r"[-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?", cell.strip()):
                        pool.append((float(cell), "%s :: row %d, column %d" % (path.relative_to(REPO), r, c)))
        files += 1
    for name in sorted(glob.glob(str(REV / "tables/S*_Table.xlsx"))):
        path = Path(name)
        for ws in openpyxl.load_workbook(path, read_only=True, data_only=True).worksheets:
            for r, row in enumerate(ws.iter_rows(values_only=True), 1):
                for c, cell in enumerate(row, 1):
                    if isinstance(cell, (int, float)) and not isinstance(cell, bool):
                        pool.append((float(cell), "%s :: sheet %r, row %d, column %d"
                                     % (path.relative_to(REPO), ws.title, r, c)))
        files += 1
    return pool, files


def main():
    sub = lines_of(PLOS / "manuscript_combined.txt")
    rev = lines_of(REV / "text/manuscript_combined.txt")
    log = json.loads((REV / "text/apply_main_text.entries.json").read_text(encoding="utf-8"))
    pool, files = build_pool()
    index = {}      # (decimals, rounded magnitude, negative, scaled by 100) -> the first places that hold it
    for value, where in pool:
        for decimals in range(0, 7):
            for scale, tag in ((1.0, ""), (100.0, " (x 100)")):
                key = (decimals, round(abs(value) * scale, decimals), value < 0, bool(tag))
                index.setdefault(key, [])
                if len(index[key]) < 3:
                    index[key].append(where + tag)

    rows, small_total, counts = [], 0, {}
    entries = [e for e in log["entries"] if e["key"].startswith("M")]
    for entry in entries:
        old = "" if entry["kind"] == "after" else " ".join(sub[n] for n in entry.get("submitted_lines", []))
        old_tokens, _ = tokens(old)
        old_left = [t[0].lstrip("+") for t in old_tokens]
        for n in entry.get("revised_lines", []):
            new_tokens, small = tokens(rev[n].replace("\t", " ; "))
            small_total += small
            for token in new_tokens:
                printed = token[0]
                if printed.lstrip("+") in old_left:
                    old_left.remove(printed.lstrip("+"))
                    continue                                    # stood in the submitted lines of the entry
                value, decimals, kind = token[1], token[2], token[3]
                hits = []
                if kind == "scientific":
                    for v, where in pool:
                        if v > 0 and value > 0 and abs(math.log10(v) - math.log10(value)) < 0.5:
                            if float("%.*g" % (decimals, v)) == float("%.*g" % (decimals, value)):
                                hits.append(where)
                    hits = hits[:3]
                else:
                    signed = token[4]
                    for scaled in ((True, False) if kind == "percent" else (False,)):
                        for negative in ((value < 0,) if signed else (False, True)):
                            hits += index.get((decimals, round(abs(value), decimals), negative, scaled), [])
                strong = significant(printed) >= 3
                status = "not found" if not hits else ("found, strong" if strong else "found, weak")
                counts[status] = counts.get(status, 0) + 1
                rows.append({"entry": entry["key"], "heading": entry["heading"][:70], "revised_line": n,
                             "number": printed, "kind": kind, "status": status,
                             "a_stored_value_that_rounds_to_it": hits[0] if hits else "",
                             "context": ""})
                at = rev[n].find(printed)
                rows[-1]["context"] = rev[n][max(0, at - 48):at + len(printed) + 24].replace("\t", " | ") if at >= 0 else ""

    with OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    summary = {"what": "summary of number_trace_brief10a.csv", "script": "analysis/redteam/revision/brief10a_number_trace.py",
               "stored_values_searched": len(pool), "files_read_besides_the_inventory_and_table_values": files,
               "entries": len(entries), "numbers_new_or_changed": len(rows),
               "whole_numbers_below_100_left_out": small_total, "by_status": counts}
    OUT.with_suffix(".json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    print("stored values searched: %d, from %d files and the inventory and table_values.json" % (len(pool), files))
    print("entries of the main file: %d; numbers new or changed in their revised lines: %d "
          "(whole numbers below 100 left out: %d)" % (len(entries), len(rows), small_total))
    for status in ("found, strong", "found, weak", "not found"):
        print("  %-14s %d" % (status, counts.get(status, 0)))
    by_entry = {}
    for row in rows:
        if row["status"] == "not found":
            by_entry.setdefault(row["entry"], []).append(row["number"])
    for key in sorted(by_entry):
        print("  not found, %s: %s" % (key, ", ".join(by_entry[key])))
    print("wrote %s" % OUT.relative_to(REPO))
    return 0


if __name__ == "__main__":
    sys.exit(main())
