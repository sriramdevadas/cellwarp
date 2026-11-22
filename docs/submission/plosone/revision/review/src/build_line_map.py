#!/usr/bin/env python3
"""
build_line_map.py -- where every entry of the two input files now stands (engineer brief 10A, Part 5).

Paper PONE-D-26-42571, major revision, 2026-11-22. Writes docs/submission/plosone/revision/review/line_map.csv:
one row for each entry of MAIN_TEXT_PROPOSED.md and of SUPPORTING_TEXT_PROPOSED.md, with the line or lines of the
revised text file where the entry now stands. The rows are read from the two logs that the scripts of Parts 1
and 2 wrote when they applied the entries; nothing is located again here, and no text of the paper is typed.

Reads
    docs/submission/plosone/revision/text/apply_main_text.entries.json          51 entries of the main file and
                                                                               15 caption entries
    docs/submission/plosone/revision/text/apply_supporting_text.entries.json   S1 Text (27 entries, 9 new
                                                                               sections) and S2 Text (2)
    docs/submission/plosone/revision/text/reference_map.csv                    the reference block of the main file
    the two input files (through text/src/proposed_inputs.py), to count their entries
    the three revised text files, to check that every line named exists and holds text

Columns
    row_type         "entry", or "instruction outside the entries" for the two instructions of the input files
                     that are not entries and still move text: the reference block of the main file (two
                     references added, two removed) and the phrase rule of the supporting captions (each place
                     it was applied). These rows follow the entry rows.
    input_file       the input file the row comes from
    input_line       the line of that file where the entry begins
    entry            the key under which the logs of Parts 1 and 2 list it (M01 to M51 main text, C01 to C15
                     captions, A01 to A27 and N15 to N23 S1 Text, B01 and B02 S2 Text)
    heading          the heading of the entry, as the input file writes it
    kind             how the entry was applied (the word the log uses)
    submitted_file   the submitted file the entry speaks of
    submitted_lines  its lines there; for an insertion, the line after which the text was put
    revised_file     the revised file
    revised_lines    the line or lines where the entry stands now; empty where the entry removes text
    lines_note       what the two line columns mean for this row, where that is not plain

There is no column of PDF line numbers: no PDF of the revised DOCX was made (see RESULTS_brief10a.md).

Usage:  .venv/bin/python -I -B docs/submission/plosone/revision/review/src/build_line_map.py
"""

import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
REVISION = REVIEW.parent
PLOS = REVISION.parent
REPO = PLOS.parent.parent.parent
TEXT = REVISION / "text"
INPUTS = REVISION / "inputs"
OUT = REVIEW / "line_map.csv"

sys.path.insert(0, str(TEXT / "src"))
import proposed_inputs  # noqa: E402

COLUMNS = ["row_type", "input_file", "input_line", "entry", "heading", "kind", "submitted_file",
           "submitted_lines", "revised_file", "revised_lines", "lines_note"]
MAIN_INPUT = "MAIN_TEXT_PROPOSED.md"
SUPP_INPUT = "SUPPORTING_TEXT_PROPOSED.md"
MANUSCRIPT = "manuscript_combined.txt"
NOTE = {
    "after": "inserted text: the submitted line is the one it was put after",
    "new_captions": "inserted captions: the submitted line is the one they were put after",
    "new_section": "a new section: its heading and its paragraph",
    "unchanged": "named in the input file as unchanged",
    "none": "the input file asks for no change here",
    "titlepage": "the lines of the title page, in order",
}


def fail(message):
    sys.exit("build_line_map: STOPPED: " + message)


def lines_of(path):
    lines = path.read_text(encoding="utf-8").split("\n")
    return [None] + lines


def spans(numbers):
    return " ".join(str(n) for n in numbers)


def main():
    main_log = json.loads((TEXT / "apply_main_text.entries.json").read_text(encoding="utf-8"))
    supp_log = json.loads((TEXT / "apply_supporting_text.entries.json").read_text(encoding="utf-8"))
    revised = {name: lines_of(TEXT / name) for name in (MANUSCRIPT, "S1_Text.txt", "S2_Text.txt")}
    submitted = {MANUSCRIPT: lines_of(PLOS / MANUSCRIPT), "S1_Text.txt": lines_of(PLOS / "S1_Text.txt"),
                 "S2_Text.txt": lines_of(PLOS / "S2_Text.txt")}

    rows = []
    for entry in main_log["entries"]:
        rows.append({
            "row_type": "entry",
            "input_file": MAIN_INPUT if entry["source"] == MAIN_INPUT else SUPP_INPUT,
            "input_line": entry["input_line"], "entry": entry["key"], "heading": entry["heading"],
            "kind": entry["kind"], "submitted_file": "docs/submission/plosone/" + MANUSCRIPT,
            "submitted_lines": entry.get("submitted_lines", []),
            "revised_file": "docs/submission/plosone/revision/text/" + MANUSCRIPT,
            "revised_lines": entry.get("revised_lines", []), "lines_note": NOTE.get(entry["kind"], ""),
            "_file": MANUSCRIPT, "_result": entry["result"],
        })
    for entry in supp_log["entries"]:
        rows.append({
            "row_type": "entry", "input_file": SUPP_INPUT, "input_line": entry["input_line"],
            "entry": entry["key"], "heading": entry["heading"], "kind": entry["kind"],
            "submitted_file": "docs/submission/plosone/" + entry["file"],
            "submitted_lines": entry.get("submitted_lines", []),
            "revised_file": "docs/submission/plosone/revision/text/" + entry["file"],
            "revised_lines": entry.get("revised_lines", []), "lines_note": NOTE.get(entry["kind"], ""),
            "_file": entry["file"], "_result": entry["result"],
        })

    # ---- the entries are those of the two input files ---------------------------------------------------------
    parsed_main = proposed_inputs.parse_main(INPUTS / MAIN_INPUT)
    parsed_supp = proposed_inputs.parse_supporting(INPUTS / SUPP_INPUT)
    expected = {
        "M": len(parsed_main["entries"]), "C": len(parsed_supp["caption_entries"]),
        "A": len(parsed_supp["s1_entries"]), "N": len(parsed_supp["new_sections"]),
        "B": len(parsed_supp["s2_entries"]),
    }
    found = {letter: sum(1 for r in rows if r["entry"][0] == letter) for letter in expected}
    if found != expected:
        fail("the logs hold %s entries, the input files %s" % (found, expected))
    if len({r["entry"] for r in rows}) != len(rows):
        fail("an entry key occurs twice")
    not_passed = [r["entry"] for r in rows if r["_result"] != "pass"]
    if not_passed:
        fail("entries that the logs do not mark as applied: %s" % not_passed)
    n_entries = len(rows)

    # ---- the two instructions that are not entries --------------------------------------------------------------
    references_line = [n for n, line in enumerate((INPUTS / MAIN_INPUT).read_text(encoding="utf-8").split("\n"), 1)
                       if line == "## References"]
    if len(references_line) != 1:
        fail("the reference block of the main input file was not found exactly once")
    rule_line = [n for n, line in enumerate((INPUTS / SUPP_INPUT).read_text(encoding="utf-8").split("\n"), 1)
                 if parsed_supp["caption_rule"]["old"] in line and parsed_supp["caption_rule"]["new"] in line]
    if len(rule_line) != 1:
        fail("the line of the supporting input file that states the phrase rule was not found exactly once")
    with (TEXT / "reference_map.csv").open(newline="", encoding="utf-8") as fh:
        refmap = list(csv.DictReader(fh))

    def reference_line(lines, number, author):
        start = "%s. %s" % (number, author)
        hits = [n for n in range(1, len(lines)) if lines[n].startswith(start)]
        if len(hits) != 1:
            fail("reference %s (%s) is not on exactly one line" % (number, author))
        return hits[0]

    k = 0
    for ref in refmap:
        if ref["note"] == "new reference":
            k += 1
            place = reference_line(revised[MANUSCRIPT], ref["new_number"], ref["first_author"])
            rows.append({
                "row_type": "instruction outside the entries", "input_file": MAIN_INPUT,
                "input_line": references_line[0], "entry": "REF%d" % k,
                "heading": "References: %s added as reference %s (%s %s)"
                           % (ref["old_number"], ref["new_number"], ref["first_author"], ref["year"]),
                "kind": "reference added", "submitted_file": "", "submitted_lines": [],
                "revised_file": "docs/submission/plosone/revision/text/" + MANUSCRIPT,
                "revised_lines": [int(ref["first_citation_line"]), place],
                "lines_note": "the line of its first citation, then its line in the reference list",
                "_file": MANUSCRIPT, "_result": "pass",
            })
        elif ref["note"] == "removed":
            k += 1
            place = reference_line(submitted[MANUSCRIPT], ref["old_number"], ref["first_author"])
            rows.append({
                "row_type": "instruction outside the entries", "input_file": MAIN_INPUT,
                "input_line": references_line[0], "entry": "REF%d" % k,
                "heading": "References: reference %s removed (%s %s)"
                           % (ref["old_number"], ref["first_author"], ref["year"]),
                "kind": "reference removed", "submitted_file": "docs/submission/plosone/" + MANUSCRIPT,
                "submitted_lines": [place], "revised_file": "", "revised_lines": [],
                "lines_note": "its line in the submitted reference list; it is not in the revised text",
                "_file": MANUSCRIPT, "_result": "pass",
            })
    for k, hit in enumerate(main_log["caption_rule_hits"], 1):
        rows.append({
            "row_type": "instruction outside the entries", "input_file": SUPP_INPUT, "input_line": rule_line[0],
            "entry": "RULE%d" % k,
            "heading": "Phrase rule of the supporting captions: \"%s\" becomes \"%s\"" % (hit["from"], hit["to"]),
            "kind": "phrase rule", "submitted_file": "docs/submission/plosone/" + MANUSCRIPT,
            "submitted_lines": [hit["submitted_line"]],
            "revised_file": "docs/submission/plosone/revision/text/" + MANUSCRIPT,
            "revised_lines": [hit["revised_line"]], "lines_note": "one place where the rule was applied",
            "_file": MANUSCRIPT, "_result": "pass",
        })

    # ---- every line named exists and holds text ----------------------------------------------------------------
    for row in rows:
        for n in row["revised_lines"]:
            lines = revised[row["_file"]]
            if not (1 <= n < len(lines)) or not lines[n].strip():
                fail("%s: revised line %s of %s does not hold text" % (row["entry"], n, row["_file"]))
        for n in row["submitted_lines"]:
            lines = submitted[row["_file"]]
            if not (1 <= n < len(lines)):
                fail("%s: submitted line %s of %s does not exist" % (row["entry"], n, row["_file"]))
        if row["row_type"] == "entry" and not row["revised_lines"]:
            fail("%s: an entry without a revised line" % row["entry"])

    with OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS, lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            out = dict(row)
            out["submitted_lines"] = spans(row["submitted_lines"])
            out["revised_lines"] = spans(row["revised_lines"])
            writer.writerow(out)

    by_file = {}
    for row in rows[:n_entries]:
        by_file[row["input_file"]] = by_file.get(row["input_file"], 0) + 1
    print("entry rows: %d (%s); by letter %s" % (n_entries, "; ".join("%s %d" % kv for kv in sorted(by_file.items())),
                                              found))
    print("rows for the two instructions outside the entries: %d (references %d, phrase rule %d)"
          % (len(rows) - n_entries, sum(1 for r in rows if r["entry"].startswith("REF")),
             sum(1 for r in rows if r["entry"].startswith("RULE"))))
    print("every revised line named holds text; every submitted line named exists")
    print("wrote %s: %d rows, %d columns" % (OUT.relative_to(REPO), len(rows), len(COLUMNS)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
