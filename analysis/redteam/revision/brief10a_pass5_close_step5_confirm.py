#!/usr/bin/env python3
"""
brief10a_pass5_close_step5_confirm.py -- closing step of the fifth pass of brief 10A, Step 5: the two things to
confirm.

Paper PONE-D-26-42571, major revision, 2026-12-13. The script changes nothing but its own record,
brief10a_pass5_close_step5_confirm.txt. No analysis is run: stored files are read.

  1. The two numbers of the range that the legend of S2 Fig prints for panel A against the stored result
     (STORED): the smaller is the stored correlation at k = 10 at three decimals and the larger is the largest
     stored correlation at three decimals, the reference run apart. Then every place where the number that the
     legend printed before stands, as a number of its own, in the three revised texts, in the files of fields/
     (the declarations among them) and in the files of tables/. Each place found is tied to the record of the
     value that stands there: for a row of S13 Table the row of the inventory that its builder reads, and the
     stored numbers of the source file that the row names; for a cell of another table its record in
     tables/table_values.json, with the source file, the field and the stored value. A place is of another
     quantity when that source is not a stored result of the sensitivity to k and holds a value that is the
     number at three decimals.
  2. The words of the three texts in the fifth build and now, and of the abstract; and the checklist of stale
     values of this build (written by brief10a_pass5_close_stale_checklist.py) against that of the fifth pass.

No number of the manuscript is typed here. The number that the legend printed before and the number that it prints
now are read from the two builds of the text file: they are the two readings of the one place at which line 340
differs. The word counts and the counts of the checklist that the brief of the closing step gives are the
constants EXPECTED_*.

Exit status: 0 when both things hold; 1 when one does not; 2 when a part of this script could not be made.

Usage:  .venv/bin/python -I -B analysis/redteam/revision/brief10a_pass5_close_step5_confirm.py
"""

import csv
import io
import json
import re
import subprocess
import sys
from collections import Counter
from decimal import Decimal, ROUND_HALF_EVEN, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
REV = "docs/submission/plosone/revision"
TEXTS = ("manuscript_combined.txt", "S1_Text.txt", "S2_Text.txt")
STORED = "output/validation/pca_sensitivity/pca_sensitivity_results.json"      # the file that the brief names
FIELD = "spearman_rho_vs_reference"
STORED_SECOND = "output/phase2/diagnostics/pca_sensitivity/pca_sensitivity_results.json"
FIELD_SECOND = "spearman_rho_vs_baseline"
S13_BUILDER = REV + "/tables/src/build_S13.py"
VALUES = REV + "/tables/table_values.json"
ROW_LABEL = ("atlas", "design", "pairing", "measure")       # the columns that make the name of a row in VALUES
FIFTH_BUILD = "fff6f32"
OUT = HERE / "brief10a_pass5_close_step5_confirm.txt"
CHECKLIST_FIFTH = HERE / "stale_checklist_brief10a_pass5.csv"
CHECKLIST_NOW = HERE / "stale_checklist_brief10a_pass5_close.csv"
# Step 5, item 2, of the brief of the closing step
EXPECTED_WORDS = {"manuscript_combined.txt": 18726}
EXPECTED_ABSTRACT = 300
EXPECTED_CHECKLIST = {"gone": 75, "still present": 1, "not in a file of this build": 14}

sys.dont_write_bytecode = True


def git(*args):
    done = subprocess.run(["git", *args], capture_output=True, cwd=str(REPO))
    if done.returncode != 0:
        raise RuntimeError("git %s: %s" % (" ".join(args), done.stderr.decode("utf-8", "replace").strip()))
    return done.stdout


def fifth(path):
    return git("show", "%s:%s" % (FIFTH_BUILD, path))


def number_around(line, place):
    """The run of digits and full stops of a line that holds a place (counted from 0), and where it begins."""
    start, end = place, place + 1
    while start > 0 and (line[start - 1].isdigit() or line[start - 1] == "."):
        start -= 1
    while end < len(line) and (line[end].isdigit() or line[end] == "."):
        end += 1
    return line[start:end].rstrip("."), start


def at_three(value):
    """A stored value at three decimals, rounded half to even and half up from its shortest decimal form; the two
    must agree, and agree with the formatting of the float."""
    d = Decimal(repr(value))
    a, b = d.quantize(Decimal("0.001"), ROUND_HALF_EVEN), d.quantize(Decimal("0.001"), ROUND_HALF_UP)
    if a != b or str(a) != "%.3f" % value:
        raise RuntimeError("the value %r does not round to one number at three decimals" % value)
    return str(a)


def token(number):
    """A number as a number of its own: not a part of a longer number."""
    return re.compile(r"(?<![\d.])" + re.escape(number) + r"(?!\d)")


def leaves(x, path=""):
    """The values of a stored JSON file, each with its field."""
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, path + "." + str(k) if path else str(k))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, "%s[%d]" % (path, i))
    else:
        yield path, x


def files_of(folder):
    return sorted(p for p in (REPO / REV / folder).rglob("*") if p.is_file() and "__pycache__" not in p.parts)


def text_places(paths, pattern):
    """The places of a pattern in the files that read as text: (file, line, the words around it); and the files
    that were read."""
    read, found = [], []
    for p in paths:
        try:
            text = p.read_text(encoding="utf-8").split("\n")
        except UnicodeDecodeError:
            continue
        read.append(p)
        found += [(p, k + 1, x[max(0, m.start() - 60):m.start() + 30]) for k, x in enumerate(text) for m in pattern.finditer(x)]
    return read, found


def workbook_places(books, number, pattern):
    """The cells of the workbooks that hold a number: the text cells that hold it as a number of its own, and the
    number cells whose value is it at three decimals. Also the count of the cells that hold something."""
    import openpyxl
    count, found = 0, []
    for p in books:
        book = openpyxl.load_workbook(str(p), data_only=True)
        for sheet in book.worksheets:
            for row in sheet.iter_rows():
                for cell in row:
                    v = cell.value
                    if v is None:
                        continue
                    count += 1
                    if isinstance(v, str):
                        m = pattern.search(v)
                        if m:
                            found.append((p, sheet.title, cell.coordinate, [c.value for c in row], "text",
                                          v[max(0, m.start() - 60):m.start() + 30]))
                    elif isinstance(v, (int, float)) and not isinstance(v, bool):
                        if "%.3f" % v == number:
                            found.append((p, sheet.title, cell.coordinate, [c.value for c in row], "number", repr(v)))
    return count, found


def main():
    import fitz
    import openpyxl
    w = []
    w.append("Closing step of the fifth pass of brief 10A, Step 5: the two things to confirm")
    w.append("Written by analysis/redteam/revision/brief10a_pass5_close_step5_confirm.py. The fifth build is commit %s. "
             "No analysis is run: stored files are read." % FIFTH_BUILD)
    w.append("")

    # ---- the legend and its two numbers, from the two builds of the text file -------------------------------
    path = REV + "/text/" + TEXTS[0]
    t_old, t_new = fifth(path).decode("utf-8").split("\n"), (REPO / path).read_text(encoding="utf-8").split("\n")
    lines = [k for k in range(max(len(t_old), len(t_new))) if t_old[k:k + 1] != t_new[k:k + 1]]
    if len(lines) != 1:
        raise RuntimeError("the manuscript file does not differ from the fifth build in one line")
    line = lines[0]
    where = [k for k in range(min(len(t_old[line]), len(t_new[line]))) if t_old[line][k] != t_new[line][k]]
    if len(where) != 1 or len(t_old[line]) != len(t_new[line]):
        raise RuntimeError("the line does not differ in one character")
    was, start = number_around(t_old[line], where[0])
    now, _ = number_around(t_new[line], where[0])
    upper = re.match(r"[–-](\d+\.\d+)", t_new[line][start + len(now):])
    if not upper:
        raise RuntimeError("the number that differs is not followed by a dash and a second number")
    upper = upper.group(1)
    word = t_new[line][t_new[line].rfind(" ", 0, where[0]) + 1:].split(" ")[0]
    title = t_new[line - 1].split(". ")[0]

    # ---- 1. the stored values -------------------------------------------------------------------------------
    w.append("1. The range of the legend of %s against the stored result, and the number that the legend printed before"
             % title)
    w.append("   The legend (line %d of %s, the one line that differs from the fifth build) prints the range as '%s': "
             "%s to %s. In the fifth build the smaller number read %s." % (line + 1, TEXTS[0], word, now, upper, was))
    stored = json.loads((REPO / STORED).read_text(encoding="utf-8"))
    runs = [(key, value) for key, value in stored.items() if isinstance(value, dict) and FIELD in value]
    w.append("   %s (tracked: %s) holds %d runs with the field %s:"
             % (STORED, bool(git("ls-files", "--", STORED).strip()), len(runs), FIELD))
    reference = [key for key, value in runs if value[FIELD] == 1.0]
    for key, value in runs:
        w.append("      run '%s' (%s; %s components): %r, which is %s at three decimals%s"
                 % (key, value.get("label", ""), value.get("n_components", "?"), value[FIELD], at_three(value[FIELD]),
                    "; the ranking of this run is the reference itself" if key in reference else ""))
    others = [(key, value[FIELD]) for key, value in runs if key not in reference]
    low, high = min(others, key=lambda kv: kv[1]), max(others, key=lambda kv: kv[1])
    first = low[0] == "10" and at_three(low[1]) == now and at_three(high[1]) == upper
    w.append("   The reference apart (the runs '%s', whose correlation with the reference is 1): the smallest stored "
             "value is that of the run '%s', %r, which is %s at three decimals; the largest is that of the run '%s', %r, "
             "which is %s at three decimals."
             % ("' and '".join(reference), low[0], low[1], at_three(low[1]), high[0], high[1], at_three(high[1])))
    second_file = json.loads((REPO / STORED_SECOND).read_text(encoding="utf-8"))
    both = [key for key, value in runs if isinstance(second_file.get(key), dict) and FIELD_SECOND in second_file[key]]
    agree = [key for key in both if second_file[key][FIELD_SECOND] == stored[key][FIELD]]
    w.append("   A second stored file of the sensitivity to k, %s (tracked: %s), holds the correlation under the field %s "
             "for %d of these runs ('%s'); the value is the same number in both files for %d of them."
             % (STORED_SECOND, bool(git("ls-files", "--", STORED_SECOND).strip()), FIELD_SECOND, len(both), "', '".join(both),
                len(agree)))
    w.append("   So %s is the stored value at k = 10 at three decimals: %s; and %s is the largest stored value at three "
             "decimals: %s. The number that the legend printed before, %s, is not the stored value at three decimals: %s."
             % (now, low[0] == "10" and at_three(low[1]) == now, upper, at_three(high[1]) == upper, was,
                at_three(low[1]) != was))
    w.append("")

    # ---- where the number that the legend printed before stands ---------------------------------------------
    w.append("   Where %s stands as a number of its own (not as a part of a longer number):" % was)
    pattern = token(was)
    text_files = [REPO / REV / "text" / name for name in TEXTS]
    _, in_texts = text_places(text_files, pattern)
    for p in text_files:
        mine = [h for h in in_texts if h[0] == p]
        w.append("      text/%s (%d lines): %d%s"
                 % (p.name, len(p.read_text(encoding="utf-8").split("\n")) - 1, len(mine),
                    "".join("; line %d: '...%s...'" % (k, c) for _, k, c in mine)))
    field_files = files_of("fields")
    fields_read, in_fields = text_places(field_files, pattern)
    w.append("      fields/ (%d files, all read as text: %s; the declarations, declarations_revised.txt, among them: %s): %d%s"
             % (len(field_files), len(fields_read) == len(field_files),
                any(p.name == "declarations_revised.txt" for p in fields_read), len(in_fields),
                "".join("; %s, line %d: '...%s...'" % (p.relative_to(REPO / REV), k, c) for p, k, c in in_fields)))
    table_files = files_of("tables")
    books = [p for p in table_files if p.suffix == ".xlsx"]
    not_books = [p for p in table_files if p.suffix != ".xlsx"]
    cells, in_books = workbook_places(books, was, pattern)
    others_read, in_others = text_places(not_books, pattern)
    w.append("      tables/ (%d files): in the %d workbooks (%d cells that hold something), cells that hold it: %d; in the "
             "%d other files, all read as text (%s), lines that hold it: %d. Each place:"
             % (len(table_files), len(books), cells, len(in_books), len(not_books), len(others_read) == len(not_books),
                len(in_others)))

    # the records that tie a place of tables/ to the value that stands there
    closed = re.search(r'^CLOSED = "([^"]+)"', (REPO / S13_BUILDER).read_text(encoding="utf-8"), re.M).group(1)
    inventory = {r["number"]: r for r in csv.DictReader((REPO / closed).open(newline="", encoding="utf-8"))}
    values = json.loads((REPO / VALUES).read_text(encoding="utf-8"))["values"]
    sensitivity = (STORED, STORED_SECOND)
    tied, not_tied, quantities = 0, [], []

    def of_s13(number):
        """What the inventory says of a row of S13 Table, and the stored numbers of its source that are the number:
        the name of the quantity, whether it is tied, and the sentence."""
        row = inventory.get(number)
        if row is None:
            return None, False, "no row %s in %s" % (number, closed)
        source = row["source_file"]
        found = []
        if source.endswith(".json") and (REPO / source).is_file():
            found = [(f, x) for f, x in leaves(json.loads((REPO / source).read_text(encoding="utf-8")))
                     if isinstance(x, float) and "%.3f" % x == was]
        grouped = Counter((re.sub(r"\[\d+\]", "[*]", f), x) for f, x in found)
        says = ("Row %s of S13 Table, '%s' (statistic: %s; class: %s). The inventory that the builder reads, %s, gives "
                "its source as %s; stored numbers of that file that are %s at three decimals: %d%s"
                % (number, row["description"], row["statistic"], row["class"], closed.rsplit("/", 1)[1], source, was,
                   len(found), "".join("; %s = %r%s" % (f, x, " (%d fields)" % n if n > 1 else "")
                                       for (f, x), n in sorted(grouped.items()))))
        return ("S13 Table", number), source not in sensitivity and bool(found), says

    for p, sheet, coordinate, row, kind, context in in_books:
        number = next((v for v in row if isinstance(v, str) and re.fullmatch(r"T\d+", v)), None)
        if p.name == "S13_Table.xlsx" and number:
            key, ok, says = of_s13(number)
        else:
            key, ok, says = None, False, "No record is looked up for this file"
        w.append("         %s, sheet '%s', cell %s (a %s cell): '...%s...'. %s."
                 % (p.name, sheet, coordinate, kind, context, says))
        if ok:
            tied += 1
            quantities += [key] if key not in quantities else []
        else:
            not_tied.append("%s %s" % (p.name, coordinate))
    for p, k, context in in_others:
        rel = str(p.relative_to(REPO / REV))
        if p == REPO / VALUES:
            continue                                   # the lines of the record of values are taken below
        if p.name == "s13_public_text.csv":
            rows = [r for r in csv.DictReader(p.open(newline="", encoding="utf-8"))
                    if any(pattern.search(v or "") for v in r.values())]
            if len(rows) == 1:
                key, ok, says = of_s13(rows[0]["number"])
            else:
                key, ok, says = None, False, "The number is not in one row of the file"
            w.append("         %s, line %d: '...%s...'. The file holds the wording of S13 Table for readers, from which the "
                     "builder writes the cell. %s." % (rel, k, context, says))
        elif p.suffix == ".csv" and p.parent == REPO / REV / "tables":
            raw = p.read_text(encoding="utf-8").split("\n")
            reader = list(csv.DictReader(p.open(newline="", encoding="utf-8")))
            row = reader[k - 2] if 2 <= k <= len(reader) + 1 else None
            table = p.stem.replace("_", " ")
            if row is None or list(row.values()) != next(csv.reader([raw[k - 1]])) or not all(c in row for c in ROW_LABEL):
                key, ok = None, False
                w.append("         %s, line %d: '...%s...'. The line is not found as a row with the columns %s."
                         % (rel, k, context, ", ".join(ROW_LABEL)))
            else:
                label = ", ".join(row[c] for c in ROW_LABEL)
                key, ok = [], True
                for column in [c for c, v in row.items() if v and pattern.search(v)]:
                    record = [x for x in values if x["table"] == table and x["row"] == label and x["column"] == column]
                    if len(record) != 1 or "source_value" not in record[0]:
                        ok = False
                        w.append("         %s, line %d, column %s: no one record with a stored value in table_values.json."
                                 % (rel, k, column))
                        continue
                    record = record[0]
                    ok = ok and (record["source_file"] not in sensitivity and record["value"] == row[column]
                                 and "%.3f" % float(record["source_value"]) == was)
                    key.append((table, label, column))
                    w.append("         %s, line %d: the row '%s', column %s. Its record in table_values.json gives the source "
                             "as %s, field %s, stored value %r, %s."
                             % (rel, k, label, column, record["source_file"], record["source_field"], record["source_value"],
                                record.get("rule", "")))
        else:
            key, ok = None, False
            w.append("         %s, line %d: '...%s...'. No record is looked up for this file." % (rel, k, context))
        if ok:
            tied += 1
            quantities += [q for q in (key if isinstance(key, list) else [key]) if q not in quantities]
        else:
            not_tied.append("%s line %d" % (rel, k))
    lines_in_values = [h for h in in_others if h[0] == REPO / VALUES]
    records = [(x, [f for f, v in x.items() if pattern.search(json.dumps(v, ensure_ascii=False))]) for x in values]
    records = [(x, f) for x, f in records if f]
    known = all((x["table"], x["row"], x["column"]) in quantities for x, _ in records)
    w.append("         tables/table_values.json, the record of the values of the tables: %d lines (%s). They are %d fields of "
             "%d records: %s. Each is the record of a cell named above: %s."
             % (len(lines_in_values), ", ".join(str(k) for _, k, _ in lines_in_values), sum(len(f) for _, f in records),
                len(records), "; ".join("%s, '%s', column %s (field%s %s)" % (x["table"], x["row"], x["column"],
                                                                          "" if len(f) == 1 else "s", " and ".join(f))
                                        for x, f in records), known))
    if known and sum(len(f) for _, f in records) == len(lines_in_values):
        tied += len(lines_in_values)
    elif lines_in_values:
        not_tied.append("table_values.json")
    places = len(in_texts) + len(in_fields) + len(in_books) + len(in_others)
    w.append("   Places in all: %d; in the three texts %d, in fields/ %d, in tables/ %d. Of those in tables/, tied to a "
             "record whose source is not a stored result of the sensitivity to k and holds a value that is %s at three "
             "decimals: %d; not tied: %d%s. They are %d values, each of another quantity: %s."
             % (places, len(in_texts), len(in_fields), len(in_books) + len(in_others), was, tied, len(not_tied),
                (" (" + "; ".join(not_tied) + ")") if not_tied else "", len(quantities),
                "; ".join("%s, %s" % (q[0], " | ".join(q[1:])) for q in quantities)))

    # the stored quantity itself, and the places of the two numbers that the legend prints now
    near = []
    for p in books:
        book = openpyxl.load_workbook(str(p), data_only=True)
        for sheet in book.worksheets:
            for row in sheet.iter_rows():
                near += [(p.name, sheet.title, c.coordinate, c.value) for c in row
                         if isinstance(c.value, (int, float)) and not isinstance(c.value, bool) and abs(c.value - low[1]) < 5e-4]
    from_sensitivity = [(x["table"], x["row"], x["column"]) for x in values if str(x.get("source_file")) in sensitivity]
    rows_sensitivity = [(n, r["source_field"]) for n, r in inventory.items() if r["source_file"] in sensitivity]
    rows_correlation = [n for n, f in rows_sensitivity if "spearman_rho" in f]
    w.append("   The stored quantity itself in tables/: number cells of a workbook within 0.0005 of %r: %d%s. Records of "
             "table_values.json whose source is one of the two stored files of the sensitivity to k: %d. Rows of the "
             "inventory of S13 Table whose source is one of them: %d%s; of them rows whose field is the correlation: %d."
             % (low[1], len(near), "".join("; %s, sheet '%s', %s: %r" % n for n in near), len(from_sensitivity),
                len(rows_sensitivity), "".join(" (%s, field %s)" % r for r in rows_sensitivity), len(rows_correlation)))
    for label, number in (("the number that the legend prints now", now), ("the larger number of the range", upper)):
        pat = token(number)
        _, a = text_places(text_files, pat)
        _, b = text_places(field_files, pat)
        _, c = workbook_places(books, number, pat)
        _, d = text_places(not_books, pat)
        w.append("   For comparison, %s, %s, as a number of its own: in the three texts %d%s; in fields/ %d; in tables/ %d "
                 "cells of workbooks and %d lines of other files%s."
                 % (label, number, len(a), "".join(" (%s, line %d)" % (p.name, k) for p, k, _ in a), len(b), len(c), len(d),
                    (" (" + "; ".join(["%s %s" % (p.name, co) for p, _, co, _, _, _ in c][:8] +
                                       ["%s line %d" % (p.name, k) for p, k, _ in d][:8]) + ")") if c or d else ""))
    figure = REPO / REV / "figures" / "out" / (title.replace(" ", "_") + ".pdf")
    figure_words = [x[4] for page in fitz.open(str(figure)) for x in page.get_text("words")]
    w.append("   The figure itself as built, figures/out/%s (read, not rebuilt): %d words; words that hold %s: %d; that "
             "hold %s: %d."
             % (figure.name, len(figure_words), was, sum(1 for x in figure_words if pattern.search(x)), now,
                sum(1 for x in figure_words if token(now).search(x))))
    second = (not in_texts and not in_fields and not not_tied and not near and not from_sensitivity
              and not rows_correlation and tied == len(in_books) + len(in_others))
    w.append("   So for the quantity of the legend, %s stands nowhere in the three revised texts, in the files of tables/ or "
             "in the files of fields/: %s. As a number it stands nowhere at all in the three texts and in fields/ (%s); in "
             "tables/ it stands as the value of %d other quantities, each with a stored source of its own, and as nothing "
             "else (%s)."
             % (was, second, not in_texts and not in_fields, len(quantities), not not_tied))
    w.append("")

    # ---- 2. the words, and the checklist --------------------------------------------------------------------
    w.append("2. The words of the texts, and the checklist of stale values")
    words_hold = True
    for name in TEXTS:
        a = fifth(REV + "/text/" + name).decode("utf-8")
        b = (REPO / REV / "text" / name).read_text(encoding="utf-8")
        na, nb = len(a.split()), len(b.split())
        words_hold = words_hold and na == nb and (name not in EXPECTED_WORDS or nb == EXPECTED_WORDS[name])
        w.append("   %s, split on blanks: %d words in the fifth build, %d now%s."
                 % (name, na, nb, (" (the brief: %d)" % EXPECTED_WORDS[name]) if name in EXPECTED_WORDS else ""))
    rule = "=" * 72
    src = t_new
    banners = [i for i in range(1, len(src) - 1) if src[i - 1] == rule and src[i + 1] == rule]
    k = [j for j, i in enumerate(banners) if src[i].lower() == "abstract"]
    if len(k) != 1:
        raise RuntimeError("the banner of the abstract is not found once")
    end = banners[k[0] + 1] - 1 if k[0] + 1 < len(banners) else len(src)
    abstract = " ".join(x for x in src[banners[k[0]] + 2:end] if x.strip() and not x.startswith("Keywords:"))
    abstract_file = (REPO / REV / "fields" / "ABSTRACT.txt").read_text(encoding="utf-8").split("\n")[0]
    words_hold = words_hold and len(abstract.split()) == EXPECTED_ABSTRACT
    w.append("   The abstract (the lines of the abstract section of the manuscript file, the line of keywords apart): %d "
             "words (the brief: %d). The first line of fields/ABSTRACT.txt, which is not built again: '%s'."
             % (len(abstract.split()), EXPECTED_ABSTRACT, abstract_file))
    old_rows = list(csv.DictReader(io.StringIO(CHECKLIST_FIFTH.read_text(encoding="utf-8"), newline="")))
    new_rows = list(csv.DictReader(io.StringIO(CHECKLIST_NOW.read_text(encoding="utf-8"), newline="")))
    counts = Counter(r["verdict"] for r in new_rows)
    cells_differ = sum(1 for a, b in zip(old_rows, new_rows) for c in b if a.get(c) != b.get(c))
    checklist_holds = dict(counts) == EXPECTED_CHECKLIST and len(old_rows) == len(new_rows) and cells_differ == 0
    w.append("   The checklist of stale values over this build (%s, written by brief10a_pass5_close_stale_checklist.py, "
             "which runs the script of the first pass unchanged): %d lines; %s. The brief: %s. Against the record of the "
             "fifth pass (%s): %d lines there; cells that differ: %d; the two files are byte-identical: %s."
             % (CHECKLIST_NOW.name, len(new_rows), "; ".join("%s %d" % kv for kv in sorted(counts.items())),
                "; ".join("%s %d" % kv for kv in sorted(EXPECTED_CHECKLIST.items())), CHECKLIST_FIFTH.name, len(old_rows),
                cells_differ, CHECKLIST_NOW.read_bytes() == CHECKLIST_FIFTH.read_bytes()))
    w.append("")

    # ---- the result ---------------------------------------------------------------------------------------
    w.append("Result")
    shown = [
        ("%s is the stored value at k = 10 at three decimals, and %s the largest stored value at three decimals" % (now, upper), first),
        ("for that quantity %s stands nowhere in the three revised texts, in the files of tables/ or in the files of "
         "fields/, the declarations among them" % was, second),
        ("the words of the texts are as many as in the fifth build, %d in the manuscript file, and the abstract has %d"
         % (EXPECTED_WORDS[TEXTS[0]], EXPECTED_ABSTRACT), words_hold),
        ("the checklist of stale values gives the counts of the fifth pass, %s"
         % ", ".join(str(EXPECTED_CHECKLIST[k]) for k in ("gone", "still present", "not in a file of this build")), checklist_holds),
    ]
    w.extend("   %s: %s." % row for row in shown)
    all_hold = all(v for _, v in shown)
    w.append("   RESULT: %s" % ("both things hold." if all_hold else "NOT every one of these holds."))
    OUT.write_text("\n".join(w) + "\n", encoding="utf-8")
    print("\n".join(w))
    print("wrote %s (%d lines)" % (OUT.relative_to(REPO), len(w)))
    return 0 if all_hold else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:                  # a part of this script could not be made
        print("the check did not run: %s: %s" % (type(error).__name__, error))
        sys.exit(2)
