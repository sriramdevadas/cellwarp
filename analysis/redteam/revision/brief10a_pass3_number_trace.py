#!/usr/bin/env python3
"""
brief10a_pass3_number_trace.py -- the numbers that the third issue brings in (brief 10A, third pass, Part 6).

Nothing is computed from data. The brief says that the fences that differ from the second issue bring in no number
other than citation numbers. This script looks: for every entry of the two input files whose text in the third
build differs from its text in the second build (read from the repository, commit SECOND_BUILD), it takes the
numbers that stand in the entry's lines now and did not stand in them in the second build, and looks each one up
among the stored values, as brief10a_number_trace.py and brief10a_pass2_number_trace.py did (their functions are
used; whole numbers below 100 are left out there, and a citation number is such a number). It then lists, apart
from that lookup, what the lookup leaves out by its rule:

  - the numbers in citation brackets of those entries, now and in the second build;
  - the numbers of the entries of the reference list that are new (the list is not an entry of the input files;
    its new entries are the texts of the new references). They are a year, a volume, pages and a DOI, and are not
    looked up.

Writes analysis/redteam/revision/number_trace_brief10a_pass3.csv (one row for each new number that the lookup
handles; the header only, if there is none) and .json (the counts and the two lists).

Usage:  .venv/bin/python -I -B analysis/redteam/revision/brief10a_pass3_number_trace.py
"""

import csv
import json
import math
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))

import brief10a_number_trace as first  # noqa: E402
import brief10a_pass2_number_trace as second  # noqa: E402

SECOND_BUILD = "1f498e2"
TEXT = REPO / "docs/submission/plosone/revision/text"
OUT = HERE / "number_trace_brief10a_pass3.csv"
EN_DASH = chr(0x2013)
BRACKET = re.compile(r"\[(\d+(?:[,%s-]\d+)*)\]" % EN_DASH)
NUMBERED = re.compile(r"^(\d+)\. (.*)$")


def at_second_build(path):
    done = subprocess.run(["git", "show", "%s:%s" % (SECOND_BUILD, Path(path).relative_to(REPO))],
                          capture_output=True, cwd=str(REPO))
    if done.returncode != 0:
        sys.exit("brief10a_pass3_number_trace: cannot read %s at %s" % (path, SECOND_BUILD))
    return done.stdout.decode("utf-8")


def lines_of(text):
    return [None] + text.split("\n")


def cited(text):
    """The numbers in the citation brackets of a text, a range counted by each of its numbers."""
    numbers = []
    for found in BRACKET.finditer(text):
        for part in found.group(1).split(","):
            bounds = re.split("[%s-]" % EN_DASH, part)
            numbers += list(range(int(bounds[0]), int(bounds[-1]) + 1))
    return numbers


def main():
    files = {}
    for name in ("manuscript_combined.txt", "S1_Text.txt", "S2_Text.txt"):
        files[name] = (lines_of(at_second_build(TEXT / name)), lines_of((TEXT / name).read_text(encoding="utf-8")))
    logs = {}
    for name in ("apply_main_text.entries.json", "apply_supporting_text.entries.json"):
        logs[name] = (json.loads(at_second_build(TEXT / name)), json.loads((TEXT / name).read_text(encoding="utf-8")))

    entries = []        # (key, heading, file, second-build lines, third-build lines)
    old_log, new_log = logs["apply_main_text.entries.json"]
    old_by_key = {e["key"]: e for e in old_log["entries"]}
    for e in new_log["entries"]:
        entries.append((e["key"], e["heading"], "manuscript_combined.txt",
                        old_by_key[e["key"]].get("revised_lines", []), e.get("revised_lines", [])))
    old_log, new_log = logs["apply_supporting_text.entries.json"]
    old_by_key = {e["key"]: e for e in old_log["entries"]}
    for e in new_log["entries"]:
        entries.append((e["key"], e["heading"], e["file"],
                        old_by_key[e["key"]].get("revised_lines", []), e.get("revised_lines", [])))

    pool, n_files = first.build_pool()
    index = {}
    for value, where in pool:
        for decimals in range(0, 7):
            for scale, tag in ((1.0, ""), (100.0, " (x 100)")):
                key = (decimals, round(abs(value) * scale, decimals), value < 0, bool(tag))
                index.setdefault(key, [])
                if len(index[key]) < 3:
                    index[key].append(where + tag)

    rows, counts, differing, small_total, removed_total, brackets = [], {}, [], 0, 0, {}
    for key, heading, name, old_lines, new_lines in entries:
        old_text = " ".join(files[name][0][n] for n in old_lines)
        new_text = " ".join(files[name][1][n] for n in new_lines)
        if old_text == new_text:
            continue
        differing.append(key)
        was, now = cited(old_text), cited(new_text)
        brackets[key] = {"heading": heading[:70], "lines_now": new_lines,
                         "cited_in_the_second_build": sorted(set(was)), "cited_now": sorted(set(now)),
                         "cited_now_and_not_in_the_second_build": sorted(set(now) - set(was)),
                         "cited_in_the_second_build_and_not_now": sorted(set(was) - set(now)),
                         "the_text_without_its_brackets_is_the_same": BRACKET.sub("", old_text) == BRACKET.sub("", new_text)}
        old_tokens, _ = first.tokens(old_text.replace("\t", " ; "))
        old_left = [t[0].lstrip("+") for t in old_tokens]
        for n in new_lines:
            line = files[name][1][n]
            new_tokens, small = first.tokens(line.replace("\t", " ; "))
            small_total += small
            used = {}
            for token in new_tokens:
                printed = token[0]
                at = second.place(line, printed, used)
                if printed.lstrip("+") in old_left:
                    old_left.remove(printed.lstrip("+"))
                    continue
                value, decimals, kind = token[1], token[2], token[3]
                hits = []
                if kind == "scientific":
                    for v, where in pool:
                        if v > 0 and value > 0 and abs(math.log10(v) - math.log10(value)) < 0.5 and \
                                float("%.*g" % (decimals, v)) == float("%.*g" % (decimals, value)):
                            hits.append(where)
                    hits = hits[:3]
                else:
                    signed = token[4]
                    for scaled in ((True, False) if kind == "percent" else (False,)):
                        for negative in ((value < 0,) if signed else (False, True)):
                            hits += index.get((decimals, round(abs(value), decimals), negative, scaled), [])
                strong = first.significant(printed) >= 3
                status = "not found" if not hits else ("found, strong" if strong else "found, weak")
                counts[status] = counts.get(status, 0) + 1
                rows.append({"entry": key, "file": name, "heading": heading[:70], "revised_line": n,
                             "number": printed, "kind": kind, "status": status,
                             "a_stored_value_that_rounds_to_it": hits[0] if hits else "",
                             "context": line[max(0, at - 48):at + len(printed) + 24].replace("\t", " | ")})
        removed_total += len(old_left)

    # the reference list: the entries whose text the second build does not have
    def reference_entries(lines):
        return {m.group(2): int(m.group(1)) for m in (NUMBERED.match(x) for x in lines[1:] if x) if m
                and re.search(r"doi:|\b(?:19|20)\d\d[;.]", m.group(2))}
    old_refs, new_refs = reference_entries(files["manuscript_combined.txt"][0]), reference_entries(files["manuscript_combined.txt"][1])
    new_entries = []
    for text, number in sorted(new_refs.items(), key=lambda kv: kv[1]):
        if text not in old_refs:
            new_entries.append({"number_in_the_list": number, "first_words": " ".join(text.split()[:3]),
                                "words_of_the_entry_that_hold_a_digit": [w for w in text.split()
                                                                         if any(c.isdigit() for c in w)]})

    with OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["entry", "file", "heading", "revised_line", "number", "kind",
                                                "status", "a_stored_value_that_rounds_to_it", "context"],
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    summary = {"what": "summary of number_trace_brief10a_pass3.csv", "second_build": SECOND_BUILD,
               "script": "analysis/redteam/revision/brief10a_pass3_number_trace.py",
               "stored_values_searched": len(pool), "files_read_besides_the_inventory_and_table_values": n_files,
               "entries_read": len(entries), "entries_whose_text_differs_from_the_second_build": differing,
               "numbers_new_in_the_third_build": len(rows),
               "numbers_of_the_second_build_no_longer_in_those_entries": removed_total,
               "whole_numbers_below_100_in_those_lines_left_out": small_total, "by_status": counts,
               "citation_brackets_of_those_entries": brackets,
               "entries_of_the_reference_list_that_are_new": new_entries}
    OUT.with_suffix(".json").write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("stored values searched: %d, from %d files and the inventory and table_values.json" % (len(pool), n_files))
    print("entries read: %d; entries whose text differs from the second build: %d (%s)"
          % (len(entries), len(differing), ", ".join(differing)))
    print("numbers in those entries that the second build did not have (whole numbers below 100 left out): %d; "
          "numbers of the second build no longer there: %d" % (len(rows), removed_total))
    for row in rows:
        print("  %s %s line %s: %s (%s) ...%s..." % (row["status"], row["entry"], row["revised_line"], row["number"],
                                                     row["kind"], row["context"]))
    for key, b in brackets.items():
        print("  %s (lines %s): cited now and not in the second build %s; cited then and not now %s; the text without "
              "its brackets is the same: %s" % (key, b["lines_now"], b["cited_now_and_not_in_the_second_build"],
                                                b["cited_in_the_second_build_and_not_now"],
                                                b["the_text_without_its_brackets_is_the_same"]))
    for e in new_entries:
        print("  new entry %d of the reference list (%s ...): words that hold a digit: %s"
              % (e["number_in_the_list"], e["first_words"], " ".join(e["words_of_the_entry_that_hold_a_digit"])))
    print("wrote %s" % OUT.relative_to(REPO))
    return 0


if __name__ == "__main__":
    sys.exit(main())
