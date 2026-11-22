#!/usr/bin/env python3
"""
brief10a_stale_checklist.py -- census_stale_values.csv run as a checklist over the review copy (brief 10A, Part 6).

Paper PONE-D-26-42571, major revision, 2026-11-22. For each of the 90 lines of
analysis/redteam/revision/census_stale_values.csv the script says whether the stale value is gone from the file of
this build that takes the place of the file the line names, still present there (and where), or not in a file of
this build. Nothing is computed from data and nothing is changed: the script reads the checklist, the submitted
and the revised texts, the logs of Parts 1 and 2 and three tables of Part 3, and writes
analysis/redteam/revision/stale_checklist_brief10a.csv.

Which file of this build stands for which source
    docs/submission/plosone/manuscript_combined.txt   -> docs/submission/plosone/revision/text/manuscript_combined.txt
    docs/submission/plosone/S1_Text.txt               -> docs/submission/plosone/revision/text/S1_Text.txt
    docs/supplementary_materials/table_S1.xlsx        -> docs/submission/plosone/revision/tables/S1_Table.xlsx
    .../table_S13_test_inventory.xlsx                 -> .../tables/S13_Table.xlsx
    .../table_S14_layer2_dimension.csv                -> .../tables/S14_Table.csv
    a figure script (scripts/..., analysis/...)       -> none: no figure is built in brief 10A

The rule for a line of text (sources "statement" and "text p")
    The line names a line of the submitted file. The revised line or lines that took its place are read from the
    logs of Parts 1 and 2 (an unchanged line is found by its text).
    1. If the words the checklist quotes stand unchanged in those revised lines, the line is "still present".
    2. Otherwise each stale number of the line (its value, its p, its corrected p) is looked for together with
       the 14 characters that stood before it in the submitted text. Found: "still present".
       One exception: a line can quote two values of one sentence although its row holds one of them. A
       quoted value that another row of the closed inventory with the same source file still holds, at the
       printed precision, is not stale; it is left out of the test and named in the column "note".
    3. Otherwise the line is "gone". If the same digits still occur somewhere in the revised paragraph, the
       places are quoted in the column "same_digits_elsewhere", so that a reader can see that they belong to
       another statement. A line without a number of its own (a statement in words) is "gone" when its words no
       longer stand; the column "closest_sentence_now" then quotes the sentence of the revised paragraph that is
       most like them, with the likeness (0 to 1).

The rule for a line of a table
    The cell is found by the row the line names. The stale number is compared, as a number, with the numbers
    the cell now holds: none equal, "gone"; one equal, "still present". For S13 Table the note of the row is
    read as well, because a corrected row gives its submitted value there.
    One addition: where the cell still holds the printed value, the value is also compared with the closed
    inventory (s13_inventory_closed_v2.csv); if they now agree, the column "note" says so. That happens where
    the inventory changed after the checklist was written.

Usage:  .venv/bin/python -I -B analysis/redteam/revision/brief10a_stale_checklist.py
"""

import csv
import difflib
import json
import re
import sys
from pathlib import Path

import openpyxl

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PLOS = REPO / "docs/submission/plosone"
REV = PLOS / "revision"
STALE = HERE / "census_stale_values.csv"
CLOSED = HERE / "s13_inventory_closed_v2.csv"
OUT = HERE / "stale_checklist_brief10a.csv"

MINUS = chr(0x2212)
NUMBER = re.compile(r"[-+%s]?\d[\d,]*\.?\d*(?:e[-+]?\d+)?" % MINUS)
CONTEXT = 14
COLUMNS = ["census_line", "row", "source", "source_file", "where", "what_differs", "printed", "verdict",
           "file_of_this_build", "place", "now", "same_digits_elsewhere", "closest_sentence_now", "note"]
GONE, PRESENT, NOT_HERE = "gone", "still present", "not in a file of this build"


def fail(message):
    sys.exit("brief10a_stale_checklist: STOPPED: " + message)


def lines_of(path):
    return [None] + path.read_text(encoding="utf-8").split("\n")


def as_float(token):
    return float(token.replace(MINUS, "-").replace(",", ""))


def numbers(text):
    out = []
    for token in NUMBER.findall(str(text if text is not None else "")):
        try:
            out.append(as_float(token))
        except ValueError:
            pass
    return out


def same(a, b):
    """Equal as numbers, to nine significant digits (a relative test: the table holds p-values near 1e-24)."""
    return a == b or abs(a - b) <= 1e-9 * max(abs(a), abs(b))


def stale_numbers(printed):
    """The stale numbers a checklist line prints: [(kind, text as the checklist writes it)]."""
    out = []
    for part in printed.split(";"):
        part = part.strip()
        head = part.split("(")[0].strip()
        if head.startswith("value "):
            for token in head[len("value "):].split(","):
                out.append(("value", token.strip()))
        elif head.startswith("corrected p"):
            out.append(("corrected p", NUMBER.findall(head)[-1]))
        elif head.startswith("p "):
            out.append(("p", NUMBER.findall(head)[-1]))
        elif part.startswith("(no number"):
            continue
        else:
            fail("a 'printed' field that is not understood: %r" % printed)
    return out


def text_forms(token):
    """The ways a number of the checklist can stand in the text (the text writes U+2212 for a minus)."""
    forms = {token, token.replace("-", MINUS)}
    if token.startswith("+"):
        forms.add(token[1:])
    return sorted(forms, key=len, reverse=True)


def occurrences(haystack, needle):
    """Start positions of needle in haystack where no digit, point or sign runs on at either end."""
    out, start = [], 0
    while True:
        i = haystack.find(needle, start)
        if i < 0:
            return out
        before = haystack[i - 1] if i else " "
        after = haystack[i + len(needle)] if i + len(needle) < len(haystack) else " "
        after2 = haystack[i + len(needle) + 1] if i + len(needle) + 1 < len(haystack) else " "
        runs_on = after.isdigit() or (after in ".," and after2.isdigit())
        leads_in = needle[0].isdigit() and (before.isdigit() or before in ".+-" + MINUS)
        if not runs_on and not leads_in:
            out.append(i)
        start = i + 1


def main():
    with STALE.open(newline="", encoding="utf-8") as fh:
        stale = list(csv.DictReader(fh))
    if len(stale) != 90:
        fail("the checklist has %d lines, not 90" % len(stale))
    with CLOSED.open(newline="", encoding="utf-8") as fh:
        closed = {r["number"]: r for r in csv.DictReader(fh)}

    sub = {"manuscript_combined.txt": lines_of(PLOS / "manuscript_combined.txt"),
           "S1_Text.txt": lines_of(PLOS / "S1_Text.txt")}
    rev = {"manuscript_combined.txt": lines_of(REV / "text/manuscript_combined.txt"),
           "S1_Text.txt": lines_of(REV / "text/S1_Text.txt")}
    main_log = json.loads((REV / "text/apply_main_text.entries.json").read_text(encoding="utf-8"))
    supp_log = json.loads((REV / "text/apply_supporting_text.entries.json").read_text(encoding="utf-8"))

    line_map = {"manuscript_combined.txt": {}, "S1_Text.txt": {}}
    for key, value in main_log["submitted_to_revised_line"].items():
        line_map["manuscript_combined.txt"][int(key)] = ([value], "no entry")
    for entry in main_log["entries"]:
        if entry["kind"] in ("after", "new_captions"):
            continue                                    # their submitted line is only the anchor
        for n in entry.get("submitted_lines", []):
            line_map["manuscript_combined.txt"][n] = (entry["revised_lines"], entry["key"])
    for entry in supp_log["entries"]:
        if entry["file"] != "S1_Text.txt" or entry["kind"] == "new_section":
            continue
        for n in entry.get("submitted_lines", []):
            line_map["S1_Text.txt"][n] = (entry["revised_lines"], entry["key"])

    def revised_lines(name, n):
        if n in line_map[name]:
            return line_map[name][n]
        hits = [k for k in range(1, len(rev[name])) if rev[name][k] == sub[name][n]]
        if len(hits) != 1:
            fail("%s line %d: no entry names it and its text is not on exactly one revised line" % (name, n))
        return hits, "no entry"

    # ---- the three tables ---------------------------------------------------------------------------------------
    s13 = openpyxl.load_workbook(REV / "tables/S13_Table.xlsx")["S13 Table"]
    s13_header = [c.value for c in s13[1]]
    s13_col = {name: i for i, name in enumerate(s13_header)}
    corrected_name = [h for h in s13_header if h.startswith("Bonferroni p")][0]
    s13_rows = {row[s13_col["ID"]]: row for row in s13.iter_rows(min_row=2, values_only=True)}
    s1 = openpyxl.load_workbook(REV / "tables/S1_Table.xlsx")
    with (REV / "tables/S14_Table.csv").open(newline="", encoding="utf-8") as fh:
        s14 = list(csv.DictReader(fh))

    out = []
    for line in stale:
        row = {c: line.get(c, "") for c in COLUMNS}
        row.update({"verdict": "", "file_of_this_build": "", "place": "", "now": "", "same_digits_elsewhere": "",
                    "closest_sentence_now": "", "note": ""})
        source_name = line["source_file"].split("/")[-1]
        parts = stale_numbers(line["printed"])

        if line["source"] == "figure":
            row["verdict"] = NOT_HERE
            row["note"] = "a figure script; brief 10A builds no figure"

        elif line["source"] in ("statement", "text p"):
            if source_name not in sub:
                fail("%s: a text line of a file this script does not know: %s" % (line["census_line"], source_name))
            n = int(re.fullmatch(r"line (\d+)", line["where"]).group(1))
            snippet = line["printed_text_of_the_census_line"].replace("[[", "").replace("]]", "")
            if snippet not in sub[source_name][n]:
                fail("%s: the quoted words are not in line %d of the submitted %s" % (line["census_line"], n,
                                                                                    source_name))
            targets, entry_key = revised_lines(source_name, n)
            row["file_of_this_build"] = "docs/submission/plosone/revision/text/" + source_name
            row["place"] = "line%s %s (entry %s)" % ("s" if len(targets) > 1 else "",
                                                     ", ".join(str(t) for t in targets), entry_key)
            texts = [(t, rev[source_name][t]) for t in targets]
            whole = [t for t, text in texts if snippet in text]
            tight, loose, kept = [], [], []
            for kind, token in parts:
                if kind == "value":
                    digits = len(token.split(".")[-1]) if "." in token else 0
                    holders = [r["number"] for r in closed.values()
                               if r["source_file"] == closed[line["row"]]["source_file"]
                               and r["number"] != line["row"] and numbers(r["value"])
                               and same(round(numbers(r["value"])[0], digits), as_float(token))]
                    if holders:
                        kept.append("%s is the value of %s, which the closed inventory still holds (%s)"
                                    % (token, holders[0], closed[holders[0]]["value"]))
                        continue
                found_form = None
                for form in text_forms(token):
                    places = occurrences(snippet, form)
                    if places:
                        found_form = (form, places[0])
                        break
                if found_form is None:
                    fail("%s: the stale number %s is not in the quoted words" % (line["census_line"], token))
                form, at = found_form
                probe = snippet[max(0, at - CONTEXT):at + len(form)]
                for t, text in texts:
                    if occurrences(text, probe):
                        tight.append("%s %s at line %d, after the same words" % (kind, form, t))
                    else:
                        for i in occurrences(text, form):
                            loose.append("line %d: ...%s..." % (t, text[max(0, i - 34):i + len(form) + 22]))
            if whole:
                row["verdict"] = PRESENT
                row["now"] = "the quoted words stand unchanged at line %s" % ", ".join(str(t) for t in whole)
            elif tight:
                row["verdict"] = PRESENT
                row["now"] = "; ".join(tight)
            else:
                row["verdict"] = GONE
                row["now"] = "the quoted words no longer stand" if not parts else \
                    "no stale number of the line stands after its submitted words"
                row["same_digits_elsewhere"] = " | ".join(dict.fromkeys(loose))
                if not parts:
                    sentences = [s for _, text in texts for s in re.split(r"(?<=[.;:]) ", text)]
                    best = max(sentences, key=lambda s: difflib.SequenceMatcher(None, snippet, s).ratio())
                    ratio = difflib.SequenceMatcher(None, snippet, best).ratio()
                    row["closest_sentence_now"] = "%.2f: %s" % (ratio, best[:260])
            row["note"] = "; ".join(kept)

        elif source_name == "table_S13_test_inventory.xlsx":
            number = line["row"]
            cells = s13_rows[number]
            row["file_of_this_build"] = "docs/submission/plosone/revision/tables/S13_Table.xlsx"
            row["place"] = "sheet 'S13 Table', row %s" % number
            column_of = {"value": "Value", "p": "Raw p", "corrected p": corrected_name}
            verdicts, now, notes = [], [], []
            for kind, token in parts:
                cell = cells[s13_col[column_of[kind]]]
                present = any(same(as_float(token), x) for x in numbers(cell))
                verdicts.append(present)
                now.append("%s: %s" % (column_of[kind], cell))
                if any(same(as_float(token), x) for x in numbers(cells[s13_col["Note"]])):
                    notes.append("the note of the row names %s as the submitted %s" % (token, kind))
            row["verdict"] = PRESENT if any(verdicts) else GONE
            row["now"] = "; ".join(now)
            row["note"] = "; ".join(notes)

        elif source_name == "table_S14_layer2_dimension.csv":
            found = re.fullmatch(r"row \d+ \(([^,]+), ([^,]+), k = (\d+)\), (\w+)", line["where"])
            pair, scheme, k, column = found.groups()
            keys = list(s14[0].keys())
            hits = [r for r in s14 if pair in r.values() and scheme in r.values()
                    and any(key.lower() == "k" and r[key] == k for key in keys)]
            if len(hits) != 1:
                fail("%s: %d rows of S14 Table for %s" % (line["census_line"], len(hits), line["where"]))
            row["file_of_this_build"] = "docs/submission/plosone/revision/tables/S14_Table.csv"
            row["place"] = "the row of %s, %s, k = %s" % (pair, scheme, k)
            present = [key for key in keys for kind, token in parts
                       if any(same(as_float(token), x) for x in numbers(hits[0][key]))
                       and key.lower() != "k"]
            row["verdict"] = PRESENT if present else GONE
            row["now"] = "; ".join("%s: %s" % (key, hits[0][key]) for key in keys if key.startswith("S_"))

        elif source_name == "table_S1.xlsx":
            found = re.fullmatch(r"sheet '([^']+)', row (\d+) \(([^)]+)\)", line["where"])
            sheet, r, label = found.group(1), int(found.group(2)), found.group(3)
            cells = [c.value for c in s1[sheet][r]]
            if not any(label.lower().replace("-", " ") in str(c).lower().replace("-", " ") for c in cells):
                fail("%s: row %d of sheet %r is not the row of %r: %r" % (line["census_line"], r, sheet, label,
                                                                        cells[:3]))
            row["file_of_this_build"] = "docs/submission/plosone/revision/tables/S1_Table.xlsx"
            row["place"] = "sheet '%s', row %d (%s)" % (sheet, r, label)
            present = [c for c in cells for kind, token in parts
                       if isinstance(c, (int, float)) and not isinstance(c, bool)
                       and same(round(float(c), len(token.split(".")[-1])), abs(as_float(token)))
                       and (float(c) < 0) == (as_float(token) < 0)]
            row["verdict"] = PRESENT if present else GONE
            row["now"] = "the row holds %s" % ", ".join(str(c) for c in cells if isinstance(c, (int, float)))
            if present:
                stored = as_float(closed[line["row"]]["value"])
                printed = as_float(parts[0][1])
                digits = len(parts[0][1].split(".")[-1])
                if same(round(stored, digits), printed):
                    row["note"] = ("the cell agrees with the closed inventory as it now is (%s = %s); the "
                                   "checklist was written when the inventory held %s"
                                   % (line["row"], closed[line["row"]]["value"], line["current_value"]))
        else:
            fail("%s: a source this script does not know: %s" % (line["census_line"], line["source_file"]))
        out.append(row)

    with OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(out)

    counts = {v: sum(1 for r in out if r["verdict"] == v) for v in (GONE, PRESENT, NOT_HERE)}
    print("lines: %d; gone %d; still present %d; not in a file of this build %d"
          % (len(out), counts[GONE], counts[PRESENT], counts[NOT_HERE]))
    by_source = {}
    for r in out:
        by_source.setdefault(r["source"], {}).setdefault(r["verdict"], 0)
        by_source[r["source"]][r["verdict"]] += 1
    for source in sorted(by_source):
        print("  %-9s %s" % (source, by_source[source]))
    for r in out:
        if r["verdict"] == PRESENT:
            print("STILL PRESENT %s %s | %s | %s | %s %s" % (r["census_line"], r["row"], r["place"], r["printed"],
                                                             r["now"][:150], ("| " + r["note"]) if r["note"] else ""))
    for r in out:
        if r["source"] != "figure" and r["note"] and r["verdict"] == GONE:
            print("note, %s %s: %s" % (r["census_line"], r["row"], r["note"][:260]))
    for r in out:
        if r["same_digits_elsewhere"]:
            print("same digits elsewhere, %s %s (%s): %s" % (r["census_line"], r["row"], r["printed"],
                                                             r["same_digits_elsewhere"][:330]))
    for r in out:
        if r["closest_sentence_now"]:
            print("closest sentence, %s %s: %s" % (r["census_line"], r["row"], r["closest_sentence_now"][:300]))
    print("wrote %s" % OUT.relative_to(REPO))
    return 0


if __name__ == "__main__":
    sys.exit(main())
