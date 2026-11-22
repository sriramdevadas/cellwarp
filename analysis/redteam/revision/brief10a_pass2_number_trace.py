#!/usr/bin/env python3
"""
brief10a_pass2_number_trace.py -- the numbers that the second issue brings in, looked up in the stored results
(brief 10A, second pass, Part 5; point 4 of the list at the end of the second issue of MAIN_TEXT_PROPOSED.md).

Nothing is computed from data. For every entry of the two input files whose text in the second build differs from
its text in the first build, the script takes the numbers that stand in the entry's lines now and did not stand in
them in the first build, and looks each one up, at the precision the text prints, among the values that result
files store. The first build is read from the repository (commit FIRST_BUILD). It writes
analysis/redteam/revision/number_trace_brief10a_pass2.csv (one row for each such number) and .json (the counts).

The lookup, its grades ("found, strong", "found, weak", "not found") and its limits are those of
brief10a_number_trace.py, whose functions are used here: a hit says that a stored value rounds to the printed
number, not that the value is the one the sentence is about. The values that the points to confirm name are checked
against their own fields in brief10a_pass2_to_confirm.py.

Entries read: the 51 of the main file and the 15 caption entries (manuscript), and the S1 Text and S2 Text entries.

Usage:  .venv/bin/python -I -B analysis/redteam/revision/brief10a_pass2_number_trace.py
"""

import csv
import difflib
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

FIRST_BUILD = "a2f344a"
TEXT = REPO / "docs/submission/plosone/revision/text"
OUT = HERE / "number_trace_brief10a_pass2.csv"


def at_first_build(path):
    done = subprocess.run(["git", "show", "%s:%s" % (FIRST_BUILD, Path(path).relative_to(REPO))],
                          capture_output=True, cwd=str(REPO))
    if done.returncode != 0:
        sys.exit("brief10a_pass2_number_trace: cannot read %s at %s" % (path, FIRST_BUILD))
    return done.stdout.decode("utf-8")


def lines_of(text):
    return [None] + text.split("\n")


def place(line, printed, used):
    """Where a number stands in its line: the next place, after the ones already taken, where the printed
    form stands as a number of its own (no digit, point or percent sign runs on). The context that the table shows
    is cut around this place, so that a number that occurs twice in a line is shown where it is new."""
    pattern = re.compile(r"(?<![\w.,/:])" + re.escape(printed) + (r"" if printed.endswith("%") else r"(?![\w/%]|[.,:]\d)"))
    for found in pattern.finditer(line):
        if found.start() >= used.get(printed, 0):
            used[printed] = found.start() + 1
            return found.start()
    return line.find(printed)


def main():
    files = {}
    for name in ("manuscript_combined.txt", "S1_Text.txt", "S2_Text.txt"):
        files[name] = (lines_of(at_first_build(TEXT / name)), lines_of((TEXT / name).read_text(encoding="utf-8")))
    logs = {}
    for name in ("apply_main_text.entries.json", "apply_supporting_text.entries.json"):
        logs[name] = (json.loads(at_first_build(TEXT / name)), json.loads((TEXT / name).read_text(encoding="utf-8")))

    entries = []        # (key, heading, file, first-build lines, second-build lines)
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

    rows, counts, differing, small_total, removed_total = [], {}, [], 0, 0
    for key, heading, name, old_lines, new_lines in entries:
        old_text = " ".join(files[name][0][n] for n in old_lines)
        new_text = " ".join(files[name][1][n] for n in new_lines)
        if old_text == new_text:
            continue
        differing.append(key)
        old_tokens, _ = first.tokens(old_text.replace("\t", " ; "))
        old_seq = [t[0].lstrip("+") for t in old_tokens]
        new_seq = []            # every number of the entry's lines now: (token, line number, line, position)
        for n in new_lines:
            line = files[name][1][n]
            new_tokens, small = first.tokens(line.replace("\t", " ; "))
            small_total += small
            used = {}
            for token in new_tokens:
                new_seq.append((token, n, line, place(line, token[0], used)))
        # How many of each number are new: the count now less the count in the first build. Which occurrence is
        # shown as the new one: an occurrence inside a stretch that the comparison of the two sequences marks as
        # inserted, before any other.
        printed_now = [t[0][0].lstrip("+") for t in new_seq]
        matcher = difflib.SequenceMatcher(None, old_seq, printed_now, autojunk=False)
        inserted = {j for tag, _, _, j1, j2 in matcher.get_opcodes() if tag != "equal" for j in range(j1, j2)}
        old_left = list(old_seq)
        new_indexes = []
        for printed in dict.fromkeys(printed_now):
            extra = printed_now.count(printed) - old_seq.count(printed)
            for _ in range(min(old_seq.count(printed), printed_now.count(printed))):
                old_left.remove(printed)
            if extra > 0:
                where = [j for j, x in enumerate(printed_now) if x == printed]
                ordered = [j for j in where if j in inserted] + [j for j in reversed(where) if j not in inserted]
                new_indexes += ordered[:extra]
        for j in sorted(new_indexes):
            token, n, line, at = new_seq[j]
            printed = token[0]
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

    with OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["entry", "file", "heading", "revised_line", "number", "kind",
                                                "status", "a_stored_value_that_rounds_to_it", "context"],
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    summary = {"what": "summary of number_trace_brief10a_pass2.csv", "first_build": FIRST_BUILD,
               "script": "analysis/redteam/revision/brief10a_pass2_number_trace.py",
               "stored_values_searched": len(pool), "files_read_besides_the_inventory_and_table_values": n_files,
               "entries_read": len(entries), "entries_whose_text_differs_from_the_first_build": differing,
               "numbers_new_in_the_second_build": len(rows),
               "numbers_of_the_first_build_no_longer_in_those_entries": removed_total,
               "whole_numbers_below_100_in_those_lines_left_out": small_total, "by_status": counts}
    OUT.with_suffix(".json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    print("stored values searched: %d, from %d files and the inventory and table_values.json" % (len(pool), n_files))
    print("entries read: %d; entries whose text differs from the first build: %d (%s)"
          % (len(entries), len(differing), ", ".join(differing)))
    print("numbers in those entries that the first build did not have: %d; numbers of the first build no longer "
          "there: %d" % (len(rows), removed_total))
    for status in ("found, strong", "found, weak", "not found"):
        print("  %-14s %d" % (status, counts.get(status, 0)))
    for row in rows:
        if row["status"] != "found, strong":
            print("  %s %s line %s: %s (%s) ...%s..." % (row["status"], row["entry"], row["revised_line"],
                                                         row["number"], row["kind"], row["context"]))
    print("wrote %s" % OUT.relative_to(REPO))
    return 0


if __name__ == "__main__":
    sys.exit(main())
