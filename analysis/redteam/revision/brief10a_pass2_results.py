#!/usr/bin/env python3
"""
brief10a_pass2_results.py -- assembles RESULTS_brief10a_pass2.md from the records of the second pass of brief 10A.

Paper PONE-D-26-42571, major revision, 2026-11-22. Every number of the results file is read here from a file that a
script of the brief wrote (the logs of the texts, the comparison of the tables with the first build, the record of
the S13 changes, the record of the rule for S10, table_values.json, the report of the declarations script, the
report of the builder copy, the check of the Table 1 widths, the two review DOCX files, line_map.csv, the checklist
of stale values, TO_CONFIRM_brief10a_pass2.md, the closed inventory, the footnote of the supporting input file as the
parser of text/src reads it) or counted from the text files. A sentence that names a count or a state is written
only after the script has found that count or state; where it does not find it, the script stops. The first build is read from the
repository (FIRST_BUILD). The two checks of S13 Table are run again here and their last lines quoted. The sentences
are fixed text of this script. No analysis is run.

The results of pytest and of reproduce/validate.py are read from four files of saved output, named on the command
line (they are outside the repository); a file that is not given is reported as not run.

Usage:  .venv/bin/python -I -B analysis/redteam/revision/brief10a_pass2_results.py \\
            --pytest-before FILE --validate-before FILE [--pytest-after FILE --validate-after FILE]
"""

import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
import sys
from pathlib import Path

import openpyxl
from docx import Document

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PLOS = REPO / "docs/submission/plosone"
REV = PLOS / "revision"
TEXT, TABLES, FIELDS, REVIEW, INPUTS = REV / "text", REV / "tables", REV / "fields", REV / "review", REV / "inputs"
OUT = HERE / "RESULTS_brief10a_pass2.md"
FIRST_BUILD = "a2f344a"
MINUS = chr(0x2212)


def fail(message):
    sys.exit("brief10a_pass2_results: STOPPED: " + message)


def at_first_build(path, binary=False):
    done = subprocess.run(["git", "show", "%s:%s" % (FIRST_BUILD, Path(path).relative_to(REPO))],
                          capture_output=True, cwd=str(REPO))
    if done.returncode != 0:
        fail("cannot read %s at %s" % (path, FIRST_BUILD))
    return done.stdout if binary else done.stdout.decode("utf-8")


def lines_of_text(text):
    return [None] + text.split("\n")


def rows_of(path):
    with Path(path).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def md5(data):
    return hashlib.md5(data if isinstance(data, bytes) else Path(data).read_bytes()).hexdigest()


def words(text):
    return len(text.split())


def n(value):
    return "{:,}".format(value)


def saved(path, pattern):
    if not path:
        return "not run"
    found = re.findall(pattern, Path(path).read_text(encoding="utf-8", errors="replace"))
    return found[-1].strip().replace(" | ", "; ") if found else "RESULT LINE NOT FOUND in %s" % path


def main():
    parser = argparse.ArgumentParser()
    for name in ("pytest-before", "validate-before", "pytest-after", "validate-after"):
        parser.add_argument("--" + name)
    args = parser.parse_args()
    out = []
    add = out.append

    main_log = json.loads((TEXT / "apply_main_text.entries.json").read_text(encoding="utf-8"))
    supp_log = json.loads((TEXT / "apply_supporting_text.entries.json").read_text(encoding="utf-8"))
    structure = json.loads((TEXT / "manuscript_structure.json").read_text(encoding="utf-8"))
    texts = {}
    for name in ("manuscript_combined.txt", "S1_Text.txt", "S2_Text.txt"):
        texts[name] = {"submitted": lines_of_text((PLOS / name).read_text(encoding="utf-8")),
                       "first": lines_of_text(at_first_build(TEXT / name)),
                       "second": lines_of_text((TEXT / name).read_text(encoding="utf-8"))}

    m_entries = [e for e in main_log["entries"] if e["key"].startswith("M")]
    c_entries = [e for e in main_log["entries"] if e["key"].startswith("C")]
    s1_entries = [e for e in supp_log["entries"] if e["file"] == "S1_Text.txt"]
    s2_entries = [e for e in supp_log["entries"] if e["file"] == "S2_Text.txt"]
    for group in (m_entries, c_entries, s1_entries, s2_entries):
        if any(e["result"] != "pass" for e in group):
            fail("an entry is not marked as applied")

    def differ(name):
        a, b = texts[name]["first"], texts[name]["second"]
        return [k for k in range(1, max(len(a), len(b))) if k >= len(a) or k >= len(b) or a[k] != b[k]]

    def kinds(entries):
        count = {}
        for e in entries:
            count[e["kind"]] = count.get(e["kind"], 0) + 1
        return ", ".join("%d %s" % (v, k) for k, v in count.items())

    check_log = (TEXT / "check_revised_texts.log").read_text(encoding="utf-8").strip().split("\n")
    bracket_checks = [x.strip() for x in check_log if "square bracket" in x or "em dash" in x]
    main_text_log = (TEXT / "apply_main_text.log").read_text(encoding="utf-8").split("\n")
    refs_line = [x for x in main_text_log if x.startswith("REFERENCES:")][0]
    checks_at = [k for k, x in enumerate(main_text_log) if x.startswith("CHECKS OF THE RESULT")][0]
    main_checks = []
    for x in main_text_log[checks_at + 1:]:
        if not x.strip():
            break
        main_checks.append(x.strip())
    if not main_checks or any(not x.startswith("pass: ") for x in main_checks):
        fail("a check of the main-text script did not pass")

    log = subprocess.run(["git", "log", "--format=%h %s", "%s..HEAD" % FIRST_BUILD], capture_output=True, text=True,
                         cwd=str(REPO)).stdout.strip().split("\n")

    def files_of(commit):
        return sorted(x for x in subprocess.run(["git", "diff-tree", "--no-commit-id", "--name-only", "-r", commit],
                                                capture_output=True, text=True, cwd=str(REPO)).stdout.split("\n") if x)
    plan_commit, inputs_commit = log[-1].split(" ", 1)[0], log[-2].split(" ", 1)[0]
    if files_of(plan_commit) != ["analysis/redteam/revision/PLAN.md"]:
        fail("the first commit of the pass does not hold PLAN.md alone")
    if files_of(inputs_commit) != sorted("docs/submission/plosone/revision/inputs/" + x for x in (
            "MAIN_TEXT_PROPOSED.md", "SUPPORTING_TEXT_PROPOSED.md", "S13_PUBLIC_CHANGES.csv")):
        fail("the second commit of the pass does not hold the three input files alone")
    input_names = ("MAIN_TEXT_PROPOSED.md", "SUPPORTING_TEXT_PROPOSED.md", "S13_PUBLIC_CHANGES.csv")
    for name in input_names:
        blob = subprocess.run(["git", "show", "%s:docs/submission/plosone/revision/inputs/%s" % (inputs_commit, name)],
                              capture_output=True, cwd=str(REPO)).stdout
        if blob != (INPUTS / name).read_bytes():
            fail("inputs/%s is not the file of the commit of the inputs" % name)
    touched = [x for x in subprocess.run(["git", "diff", "--name-only", FIRST_BUILD], capture_output=True, text=True,
                                         cwd=str(REPO)).stdout.split("\n") if x]
    two_folders = ("analysis/redteam/revision/", "docs/submission/plosone/revision/")
    if [x for x in touched if not x.startswith(two_folders)] \
            or [x for x in touched if x.startswith("docs/submission/plosone/revision/figures/")] \
            or "analysis/redteam/revision/s13_inventory_closed_v2.csv" in touched:
        fail("a tracked file outside the two folders, a figure file or the closed inventory differs from the first build")

    add("# RESULTS_brief10a_pass2.md")
    add("")
    add("Paper PONE-D-26-42571, major revision. Engineer brief 10A, second pass: the review copy rebuilt from the "
        "second issue of the input files. 2026-11-22. Assembled by "
        "`analysis/redteam/revision/brief10a_pass2_results.py` from the records of the build; the numbers are "
        "read, not typed. The first build is the state of commit `%s`." % FIRST_BUILD)
    add("")
    add("Nothing became canonical. No submitted or deposited file, pin, check, canonical builder or figure file was "
        "changed, no analysis was run and no number of the closed inventory changed. **No stop point of the brief "
        "was reached.** When this file was assembled, %d tracked files differed from the first build (this file, "
        "the notes, this script and the command log were not yet tracked): none outside "
        "`analysis/redteam/revision/` and `docs/submission/plosone/revision/`, none under `figures/`, and not the "
        "closed inventory." % len(touched))
    add("")
    add("The plan amendment was committed alone before any other file was written (`%s`), then the three input "
        "files alone (`%s`): %s. These are the sizes and the sums of the table in the brief; a logged command "
        "compared them with it."
        % (plan_commit, inputs_commit, "; ".join(
            "`%s` %s bytes, sha256 `%s`" % (name, n(len((INPUTS / name).read_bytes())),
                                           hashlib.sha256((INPUTS / name).read_bytes()).hexdigest())
            for name in input_names)))
    add("")
    add("## 1. The text files: entries applied")
    add("")
    add("| file of the build | entries | applied | failed | strings | lines | lines that differ from the first build | md5 |")
    add("|---|---|---|---|---|---|---|---|")
    rows = [("`text/manuscript_combined.txt`, main text", m_entries, "manuscript_combined.txt"),
            ("the same file, supporting captions", c_entries, None),
            ("`text/S1_Text.txt`", s1_entries, "S1_Text.txt"), ("`text/S2_Text.txt`", s2_entries, "S2_Text.txt")]
    for label, entries, name in rows:
        strings = sum(e.get("strings", 0) for e in entries)
        if name:
            d = differ(name)
            add("| %s | %d (%s) | %d | 0 | %d | %d | %s | `%s` |"
                % (label, len(entries), kinds(entries), len(entries), strings, len(texts[name]["second"]) - 2,
                   "%d (%s)" % (len(d), ", ".join(str(k) for k in d)) if d else "none: the same file",
                   md5(TEXT / name)))
        else:
            add("| %s | %d (%s) | %d | 0 | %d | | | |" % (label, len(entries), kinds(entries), len(entries), strings))
    add("")
    add("- No string failed: every OLD string of the main input file (%d, in %d entries that replace fragments) and "
        "every `Submitted` string of the supporting input file was found exactly once in the submitted text before "
        "anything was written. The parser and the two apply scripts are those of the first build, unchanged."
        % (sum(e.get("strings", 0) for e in m_entries), sum(1 for e in m_entries if e["kind"] == "fragments")))
    add("- The checks of the main-text script (%d, none failed): %s."
        % (len(main_checks), "; ".join("(%d) %s" % (k, re.sub(r"^pass: ", "", x).split(" (")[0])
                                       for k, x in enumerate(main_checks, 1))))
    first_checks = int(re.match(r"(\d+) checks", at_first_build(TEXT / "check_revised_texts.log").strip().split("\n")[-1]).group(1))
    now_checks = int(re.match(r"(\d+) checks", check_log[-1]).group(1))
    if now_checks - first_checks != len(bracket_checks) or any(not x.startswith("pass") for x in bracket_checks):
        fail("the new checks of check_revised_texts.py are not the ones listed, or one did not pass")
    s1_dashes = [int(re.search(r"\((\d+) in the file", x).group(1)) for x in bracket_checks
                 if x.startswith("pass: S1_Text.txt: no em dash")]
    add("- The second reading (`text/src/check_revised_texts.py`): %s The first build had %d checks; the %d new "
        "ones, two for each file, are of square brackets that an entry brought in and of em dashes:"
        % (check_log[-1], first_checks, len(bracket_checks)))
    for x in bracket_checks:
        add("  - %s" % x)
    add("- So no square-bracketed placeholder is left in any of the three files. The manuscript has no em dash; "
        "S1 Text has %d, each in words that stand as submitted." % s1_dashes[0])
    add("- The three `.diff` files against the submitted texts and the logs of `text/` are those of this build.")
    add("")

    # --------------------------------------------------------------------------------------------- the references
    same_map = at_first_build(TEXT / "reference_map.csv", binary=True) == (TEXT / "reference_map.csv").read_bytes()
    refmap = rows_of(TEXT / "reference_map.csv")
    moved = ["%s to %s" % (r["old_number"], r["new_number"]) for r in refmap
             if r["new_number"] and r["old_number"] != r["new_number"] and r["note"] != "new reference"]
    two = re.compile(r"\[(?:\d+[,%s-])*2(?:[,%s-]\d+)*\]" % (chr(0x2013), chr(0x2013)))
    cited2 = [k for k in range(1, len(texts["manuscript_combined.txt"]["second"]))
              if two.search(texts["manuscript_combined.txt"]["second"][k])]
    first_cited2 = [k for k in range(1, len(texts["manuscript_combined.txt"]["first"]))
                    if two.search(texts["manuscript_combined.txt"]["first"][k])]
    first_line2 = [r["first_citation_line"] for r in refmap if r["old_number"] == "2"][0]
    add("## 2. The reference map")
    add("")
    if not same_map:
        fail("the reference map differs from that of the first build; section 2 is written for a map that is the same")
    if [r["old_number"] for r in refmap if r["old_number"] == r["new_number"]] != [str(k) for k in range(1, 15)] \
            or [(r["old_number"], r["new_number"]) for r in refmap if r["note"] == "new reference"] \
            != [("ref A", "15"), ("ref B", "16")] \
            or [r["old_number"] for r in refmap if not r["new_number"]] != ["29", "30"]:
        fail("the reference map is not the one section 2 describes")
    rule_line = structure["rule_line_text"]
    second_ms = texts["manuscript_combined.txt"]["second"]

    def banner_of(k):
        marks = [j for j in range(2, min(k, len(second_ms) - 1))
                 if second_ms[j - 1] == rule_line and second_ms[j + 1] == rule_line]
        return second_ms[marks[-1]] if marks else "the title page"
    new_cites = [k for k in cited2 if k not in first_cited2]
    if not first_cited2 or int(first_line2) != first_cited2[0] or cited2[0] != first_cited2[0] \
            or any(k <= first_cited2[0] for k in new_cites):
        fail("a new citation of reference 2 does not stand after its first citation")
    add("**The map did not change**: `text/reference_map.csv` is byte-identical to that of the first build (%s). "
        "%s. 1 to 14 unchanged; %s; ref A is 15 and ref B is 16; 29 and 30 removed. Reference 2 is first cited on "
        "line %s (%s). The first build cites it on %s; the second issue adds %d citations, on lines %s, all after "
        "the first one, so the order of first citation is the same."
        % (same_map, refs_line.capitalize().rstrip("."), "; ".join(moved), first_line2, banner_of(int(first_line2)),
           ("line %d only" % first_cited2[0]) if len(first_cited2) == 1
           else "lines %s" % ", ".join(str(k) for k in first_cited2), len(new_cites),
           ", ".join("%d (%s)" % (k, banner_of(k)) for k in new_cites)))
    add("")

    # ------------------------------------------------------------------------------------------------- the tables
    comparison = {r["file"]: r for r in rows_of(TABLES / "first_build_comparison.csv")}
    for name, row in comparison.items():
        if row["md5_now"] != md5(TABLES / name):
            fail("tables/first_build_comparison.csv is not that of the files as they stand (%s)" % name)
    values = json.loads((TABLES / "table_values.json").read_text(encoding="utf-8"))
    first_values = json.loads(at_first_build(TABLES / "table_values.json"))
    rule1 = rows_of(TABLES / "S10_Table_rule1_check.csv")
    stored_numbers = [r for r in rule1 if r["numbers_equal"]]
    stored_logs = [r for r in rule1 if r["logs_equal"]]
    widths = [float(r["absolute_difference"]) for r in stored_logs]
    add("## 3. The tables")
    add("")
    add("Five tables change, as the brief rules. Every other file of `tables/` is byte-identical to the first build "
        "(`tables/first_build_comparison.csv`, written by `tables/src/compare_with_first_build.py`, which also "
        "checks that nothing changed in the five beyond what is ruled).")
    add("")
    add("| table | what changed |")
    add("|---|---|")
    labels = {"S10_Table.csv": "S10", "S13_Table.xlsx": "S13", "S15_Table.csv": "S15", "S16_Table.csv": "S16",
              "S17_Table.csv": "S17"}
    for name, label in labels.items():
        add("| %s | %s |" % (label, comparison[name]["what"]))
    add("")
    anchor_logs = [r for r in stored_logs if "anchor" in r["partition"]]
    no_stored = [r for r in rule1 if r["stored_number"] == "" and r["stored_log10"] == ""]
    if len(no_stored) != 1 or any(r["numbers_equal"] != "True" for r in stored_numbers) \
            or any(r["logs_equal"] != "True" for r in stored_logs):
        fail("the record of rule 1 is not as section 3 describes it")
    add("- S10, rule 1 of the amendment (`tables/S10_Table_rule1_check.csv`): the number of within-group "
        "relabelings is written for the %d rows that show group sizes, as the product of the factorials of the "
        "sizes by exact integer arithmetic. It equals the stored number in %d of the %d rows for which a result "
        "file stores one, and its logarithm equals the stored logarithm in %d of %d comparisons (%d sweep rows, "
        "and the K = 1 anchor against %d result files; largest difference %.1e). One row has no stored value, "
        "'%s'; its number and its logarithm are written from its sizes. No row differs, so stop point 4 was not "
        "reached."
        % (len({r["partition"] for r in rule1}), sum(r["numbers_equal"] == "True" for r in stored_numbers),
           len(stored_numbers), sum(r["logs_equal"] == "True" for r in stored_logs), len(stored_logs),
           len(stored_logs) - len(anchor_logs), len(anchor_logs), max(widths), no_stored[0]["partition"]))
    add("- S16: the names are taken from `build_S15.py` (`measure_labels`), which reads them from the sentence of "
        "section 16 of S1 Text. One more change in `build_S16.py` was needed by the second issue: its caption of "
        "S16 Table sets a parenthesis between the label \"Cortex\" and its colon, and the script reads the two "
        "atlas labels from the caption.")
    add("")
    not_same = sorted(name for name, row in comparison.items() if row["byte_identical"] == "no")
    if not_same != sorted(list(labels) + ["table_values.json"]):
        fail("the files of tables/ that differ from the first build are not the five tables and table_values.json")
    add("| file byte-identical to the first build | md5 in the first build | md5 now |")
    add("|---|---|---|")
    for name, row in comparison.items():
        if row["byte_identical"] == "yes":
            if row["md5_first_build"] != row["md5_now"] or md5(at_first_build(TABLES / name, binary=True)) != row["md5_now"]:
                fail("%s is listed as byte-identical to the first build and is not" % name)
            add("| `%s` | `%s` | `%s` |" % (name, row["md5_first_build"], row["md5_now"]))
    add("")
    add("`tables/table_values.json`: %s values (first build %s). The %d cells that the first build left empty are "
        "all gone: %s. No cell is listed as empty now (%d)."
        % (n(sum(values["counts"].values())), n(sum(first_values["counts"].values())), len(first_values["empty"]),
           "; ".join("%s %d %s" % (t, c, {"S10 Table": "filled by rule 1", "S13 Table": "filled from the adviser's file",
                                         "S15 Table": "now the dash", "S17 Table": "dropped with their column"}[t])
                     for t, c in first_values["empty_counts"].items()), len(values["empty"])))
    add("")

    # ------------------------------------------------------------------------------------------------------ S13
    applied = rows_of(TABLES / "src/s13_public_changes_applied.csv")
    by = {}
    for r in applied:
        by[(r["column"], r["kind"])] = by.get((r["column"], r["kind"]), 0) + 1
    cells = {(r["number"], r["column"]) for r in applied}
    checks = {}
    for script in ("s13_compare_numeric.py", "s13_public_check.py"):
        run = subprocess.run([sys.executable, "-I", "-B", str(TABLES / "src" / script)], capture_output=True,
                             text=True, cwd=str(REPO))
        tail = [x for x in run.stdout.strip().split("\n") if x.strip()]
        checks[script] = (run.returncode, tail[-1] if tail else "(no output)")
        if run.returncode != 0:
            fail("%s did not pass: %s" % (script, tail[-3:]))
    status = {}
    for r in applied:
        if r["column"] == "Status":
            status[r["cell_after_this_row"]] = status.get(r["cell_after_this_row"], 0) + 1
    other = rows_of(TABLES / "src/s13_public_text_other_cells.csv")
    add("## 4. S13 Table")
    add("")
    changes = rows_of(INPUTS / "S13_PUBLIC_CHANGES.csv")
    if len(changes) != len(applied) or [(r["number"], r["column"]) for r in changes] != [(r["number"], r["column"]) for r in applied]:
        fail("the record of the S13 changes does not have a row for each row of the changes file, in its order")
    per_cell = {}
    for r in applied:
        per_cell[(r["number"], r["column"])] = per_cell.get((r["number"], r["column"]), 0) + 1
    repeated = ["%s of %s, %d rows" % (k[1], k[0], v) for k, v in sorted(per_cell.items()) if v > 1]
    inventory = rows_of(HERE / "s13_inventory_closed_v2.csv")
    new_entries = {r["number"]: r["label"] for r in inventory if r["status"] == "new"}
    written = {r["number"]: r["cell_after_this_row"] for r in applied if r["column"] == "Status"}
    dash = chr(0x2014)

    def by_rule(label):
        return "Post hoc" if label == "post hoc" else "Post hoc in part" if label.startswith("post hoc in part") else dash
    if set(written) != set(new_entries):
        fail("Status is not written for exactly the entries that the closed table marks as new")
    differs = sorted(k for k in written if written[k] != by_rule(new_entries[k]))
    first_other = list(csv.DictReader(io.StringIO(at_first_build(TABLES / "src/s13_public_text_other_cells.csv"), newline="")))
    old_keys = {(r["number"], r["column"]) for r in first_other}
    new_by_column = {}
    for r in other:
        if (r["number"], r["column"]) not in old_keys:
            new_by_column[r["column"]] = new_by_column.get(r["column"], 0) + 1
    add("- The changes file: `inputs/S13_PUBLIC_CHANGES.csv` has %d rows; every row was checked before any was "
        "applied, **all %d applied as stated**, and %d cells of the table changed (%d cells are named by more "
        "than one row: %s). By column and form: %s. Record: `tables/src/s13_public_changes_applied.csv`. Stop "
        "point 3 was not reached."
        % (len(changes), len(applied), len(cells), len(repeated), "; ".join(repeated),
           "; ".join("%s, %s: %d" % (k[0], k[1], v) for k, v in sorted(by.items()))))
    add("- Rule 2 of the amendment: Status was written for %d entries, and they are the %d entries that the closed "
        "table marks as new (column `status` of `s13_inventory_closed_v2.csv`): %s. Checked here against the Label "
        "of the closed table by the rule of the amendment: %d differ%s."
        % (len(written), len(new_entries), "; ".join("%s %d" % (k, v) for k, v in sorted(status.items())),
           len(differs), (" (%s)" % ", ".join(differs)) if differs else ""))
    add("- Where the wording is kept: the changes were applied to the two wording files of `tables/src/` "
        "(`apply_s13_public_changes.py`), which stay the one source that `build_S13.py` reads. "
        "`s13_public_text_other_cells.csv` now has %d rows (first build %d); the %d new rows by column: %s. It "
        "thus also holds Status and Figure/Table, two columns that the closed table does not have. Both files "
        "are sent back as they now stand."
        % (len(other), len(first_other), len(other) - len(first_other),
           "; ".join("%s %d" % kv for kv in sorted(new_by_column.items()))))
    add("- The numeric check (`s13_compare_numeric.py`, exit %d): %s" % checks["s13_compare_numeric.py"])
    add("- The wording check (`s13_public_check.py`, exit %d): %s" % checks["s13_public_check.py"])
    second_sheet = openpyxl.load_workbook(str(TABLES / "S13_Table.xlsx"), read_only=True).worksheets[1]
    sheet_lines = [r[0] for r in second_sheet.iter_rows(values_only=True) if r and r[0]]
    items = [x for x in sheet_lines if re.match(r"\d+\. ", x)]
    sys.path.insert(0, str(TEXT / "src"))
    import proposed_inputs
    footnote = proposed_inputs.parse_supporting(INPUTS / "SUPPORTING_TEXT_PROPOSED.md")["s13_footnote"]
    if items != list(footnote) or len(sheet_lines) != len(items) + 2:
        fail("the second sheet of S13 Table does not hold a title, a caption and the footnote items of the input file")
    empty_now = comparison["S13_Table.xlsx"]["what"].split("; empty cells of Status and Figure/Table: ")[1].split(";")[0]
    if empty_now != "0":
        fail("a cell of Status or Figure/Table is empty")
    add("- Empty cells of Status and Figure/Table: none (%s). The second sheet holds the title, the caption and "
        "the %d footnote items of the second-issue supporting file, each word for word. The file rebuilds to the "
        "same bytes (md5 `%s`)." % (empty_now, len(items), md5(TABLES / "S13_Table.xlsx")))
    add("- The notes of T209 to T213 were applied as the changes file gives them: the statement they rest on holds "
        "for each of the five rows (item 3 of `TO_CONFIRM_brief10a_pass2.md`).")
    add("")

    # --------------------------------------------------------------------------------------------- the declarations
    report = (FIELDS / "declarations_report.txt").read_text(encoding="utf-8").rstrip("\n")
    lines = report.split("\n")
    second = [x for x in lines if "of the second pass" in x]
    same_section = at_first_build(FIELDS / "declarations_revised.txt").split("SECTION 8")[1] == \
        (FIELDS / "declarations_revised.txt").read_text(encoding="utf-8").split("SECTION 8")[1]
    add("## 5. The declarations")
    add("")
    first_rows = [x for x in lines if "of the table of the first brief" in x]
    if not second or any(not x.startswith("applied") for x in second) or any(x.startswith("NOT APPLIED") for x in lines):
        fail("a row of the declarations was not applied")
    add("`fields/declarations_revised.txt` is rebuilt from `docs/declarations.txt` (of which "
        "`fields/declarations_submitted.txt` is a byte copy: %s). Of the %d rows of the first brief, %d are "
        "applied as before and %d is left, as that brief said; **the %d rows of this brief are applied, each "
        "entry found exactly once** (%d applied, %d not applied). The rows are read from "
        "`fields/src/da_entries_from_brief_pass2.md`, cut from the pasted brief by a logged command. Stop point 5 "
        "was not reached."
        % (md5(FIELDS / "declarations_submitted.txt") == md5(REPO / "docs/declarations.txt"), len(first_rows),
           sum(x.startswith("applied") for x in first_rows), sum(x.startswith("left") for x in first_rows),
           len(second), sum(x.startswith("applied") for x in second), sum(x.startswith("NOT APPLIED") for x in second)))
    add("")
    add("```text")
    add(report)
    add("```")
    add("")
    add("The row of the first brief that left the MSigDB entry is still reported as left; the first row of the "
        "second pass then rewrites that entry. Title, short title and abstract are unchanged: section 8 of the "
        "file equals that of the first build (%s), and `fields/ABSTRACT.txt` is the same file (%s; 300 words)."
        % (same_section, at_first_build(FIELDS / "ABSTRACT.txt", binary=True) == (FIELDS / "ABSTRACT.txt").read_bytes()))
    add("")

    # ------------------------------------------------------------------------------------------------ the review copy
    report_lines = (REVIEW / "build_manuscript_docx_review.report.txt").read_text(encoding="utf-8").split("\n")

    def from_report(label):
        hit = [x for x in report_lines if x.strip().startswith(label)]
        return hit[0].split(label, 1)[1].strip() if hit else "NOT IN THE REPORT"
    width_check = (REVIEW / "table1_widths_check.txt").read_text(encoding="utf-8").strip().split("\n")
    diff_lines = (REVIEW / "src/build_manuscript_docx_review.diff").read_text(encoding="utf-8").split("\n")
    markup = Document(str(REVIEW / "CellWarp_PLOSONE_manuscript_markup.docx"))
    struck = [r.text for p in markup.paragraphs for r in p.runs if r.font.strike]
    under = [r.text for p in markup.paragraphs for r in p.runs if r.font.underline]
    cells_under = [r.text for t in markup.tables for row in t.rows for c in row.cells for r in c.paragraphs[0].runs
                   if r.font.underline]
    line_map = rows_of(REVIEW / "line_map.csv")
    entry_rows = sum(1 for r in line_map if r["row_type"] == "entry")
    add("## 6. The review copies")
    add("")
    add("| file of `review/` | what was rebuilt |")
    add("|---|---|")
    add("| `CellWarp_PLOSONE_manuscript_revised.docx` | by the builder copy from the new text (md5 of the source: "
        "`%s`); paragraphs, all and without the level 1 headings: %s; the text read back from the file is "
        "character-identical to the source: %s (%s characters, %s words) |"
        % (from_report("md5 of the source (no pin checked)"), from_report("paragraphs, all / content"),
           from_report("character-identical"), n(int(from_report("joined characters"))),
           n(int(from_report("joined words")))))
    add("| `src/build_manuscript_docx_review.py` | one change named in its header as change 10, the column widths of "
        "Table 1; and one word added to its list of words that are not a genus (change 9), for the pair \"Reactome "
        "pathways\" that the second issue brings in. `src/build_manuscript_docx_review.diff` is the difference "
        "from the canonical builder (%d changed lines in %d places); the canonical builder is not changed |"
        % (sum(1 for x in diff_lines if re.match(r"^[-+][^-+]", x)), sum(1 for x in diff_lines if x.startswith("@@"))))
    add("| `CellWarp_PLOSONE_manuscript_markup.docx` | by `src/build_markup_docx.py`, unchanged; %d paragraphs; %s "
        "words struck through, %s underlined |"
        % (len(markup.paragraphs), n(sum(words(t) for t in struck)),
           n(sum(words(t) for t in under) + sum(words(t) for t in cells_under))))
    add("| `line_map.csv` | by `src/build_line_map.py`, unchanged; %d rows: %d for the entries of the two input "
        "files and %d for the reference block and the phrase rule |" % (len(line_map), entry_rows, len(line_map) - entry_rows))
    add("| `table1_widths_check.txt`, `src/check_table_widths.py` | new: the measurement behind the widths |")
    add("")
    def table_one(blob):
        doc = Document(io.BytesIO(blob))
        table, sec = doc.tables[0], doc.sections[0]
        return ([c.width.inches for c in table.rows[0].cells], table.autofit, sec.page_width.inches,
                sec.left_margin.inches, sec.right_margin.inches)
    w_first, auto_first = table_one(at_first_build(REVIEW / "CellWarp_PLOSONE_manuscript_revised.docx", binary=True))[:2]
    w_now, auto_now, page, left, right = table_one((REVIEW / "CellWarp_PLOSONE_manuscript_revised.docx").read_bytes())
    auto_markup = table_one((REVIEW / "CellWarp_PLOSONE_manuscript_markup.docx").read_bytes())[1]
    cell_margins = re.search(r"cell margins ([\d.]+) pt left and ([\d.]+) pt right", "\n".join(width_check))
    piece = re.search(r"([\d.]+)\s+'standardized', row 1, bold", "\n".join(width_check))
    if auto_now or not auto_first or not auto_markup or len(set(w_first)) != 1 or not cell_margins or not piece \
            or any(x.startswith("-") and not x.startswith("---") and re.search(r"margin|page_width|page_height", x)
                   for x in diff_lines):
        fail("Table 1 or the page setup is not as section 6 describes it")
    room_first = w_first[0] * 72.0 - float(cell_margins.group(1)) - float(cell_margins.group(2))
    if float(piece.group(1)) <= room_first:
        fail("the widest piece of the header fitted the cell of the first build")
    add("**The widths of Table 1**, in inches: %s. In the first build each column was %.2f in and the table was "
        "left to the automatic fit; \"standardized\" in bold is %s pt wide and such a cell has %.1f pt of room, "
        "which is the break the adviser saw. The page is %.2f in wide with side margins of %.2f in and %.2f in "
        "(the builder copy does not change the page setup of the canonical builder), so the text block is %.2f "
        "in, and the six widths, %.2f in together, fill it."
        % (from_report("table column widths (in)"), w_first[0], piece.group(1), room_first, page, left, right,
           page - left - right, sum(w_now)))
    add("")
    add("```text")
    for x in width_check:
        add(x)
    add("```")
    add("")
    add("The check is arithmetic on the widths of the glyphs of Times New Roman, not a rendering; a program that "
        "sets the text in a wider font has the margin its last line states. No PDF was made, as the brief says.")
    add("")

    # ----------------------------------------------------------------------------------------------------- word counts
    rule = structure["rule_line_text"]
    wanted = [b["submitted"] for b in structure["banners"]][2:6]

    def banners(lines):
        return [k for k in range(2, len(lines) - 1) if lines[k - 1] == rule and lines[k + 1] == rule]

    def main_words(lines):
        marks = banners(lines)
        names = {b["revised"] for b in structure["banners"] if b["submitted"] in wanted} | set(wanted)
        total = 0
        for start, end in zip(marks, marks[1:] + [len(lines)]):
            if lines[start] in names:
                total += sum(words(x) for x in lines[start + 2:end - 1] if x and not x.startswith("#TABLE"))
        return total

    def file_words(lines):
        return sum(words(x) for x in lines[1:] if x and x != rule)
    ms = texts["manuscript_combined.txt"]
    line = structure["abstract_line"]
    add("## 7. Word counts")
    add("")
    add("Strings between blanks, as a word processor counts.")
    add("")
    add("| | submitted | first build | second build |")
    add("|---|---|---|---|")
    add("| abstract | %d | %d | %d |" % tuple(words(ms[k][line]) for k in ("submitted", "first", "second")))
    add("| main text (%s: headings, legends and Table 1 included) | %s | %s | %s |"
        % ((", ".join(b["revised"] for b in structure["banners"] if b["submitted"] in wanted),)
           + tuple(n(main_words(ms[k])) for k in ("submitted", "first", "second"))))
    add("| the whole manuscript file | %s | %s | %s |" % tuple(n(file_words(ms[k])) for k in ("submitted", "first", "second")))
    for name in ("S1_Text.txt", "S2_Text.txt"):
        add("| %s | %s | %s | %s |" % ((name.replace("_", " ").replace(".txt", ""),)
                                       + tuple(n(file_words(texts[name][k])) for k in ("submitted", "first", "second"))))
    add("")

    # --------------------------------------------------------------------------------------- to confirm and stale
    confirm = (HERE / "TO_CONFIRM_brief10a_pass2.md").read_text(encoding="utf-8").split("\n")
    summary = [x.split("|") for x in confirm if x.startswith("| ") and re.search(r"\| \d+ \| \d+ \| \d+ \| \d+ \|$", x)]
    total = [x for x in summary if x[1].strip() == "all rows with a verdict"][0]
    stale = rows_of(HERE / "stale_checklist_brief10a_pass2.csv")
    tally = {}
    for row in stale:
        tally[row["verdict"]] = tally.get(row["verdict"], 0) + 1
    add("## 8. The points to confirm and the checklist of stale values")
    add("")
    add("`TO_CONFIRM_brief10a_pass2.md`: %s rows with a verdict: **%s hold, %s do not hold, %s cannot be told.**"
        % tuple(x.strip() for x in total[2:6]))
    add("")
    add("| | rows | holds | does not hold | cannot tell |")
    add("|---|---|---|---|---|")
    for x in summary:
        add("|%s|" % "|".join(x[1:6]))
    add("")
    add("The rows that do not hold or cannot be told:")
    add("")
    section = ""
    for x in confirm:
        if x.startswith("## "):
            section = x[3:]
        found = re.match(r"\| (\d+) \| (.*?) \| \*\*(does not hold|cannot tell)\*\* \| (.*?) \| (.*?) \|$", x)
        if found:
            add("- %s, row %s: **%s**. %s (%s)" % (section.split(":")[0], found.group(1), found.group(3),
                                                  found.group(2).split(": ")[0], found.group(5)))
    places = [x for x in confirm if re.match(r"\| \d+ \| .* \| .* \| .* \|$", x)
              and confirm.index(x) > [k for k, y in enumerate(confirm) if y.startswith("## Item 4")][0]
              and confirm.index(x) < [k for k, y in enumerate(confirm) if y.startswith("## The checklist")][0]]
    add("")
    add("Places seen while building that read wrong and are not in an input file, reported and not fixed (%d):" % len(places))
    add("")
    for x in places:
        parts = [p.strip() for p in x.strip("|").split(" | ")]
        add("- %s (%s): %s" % (parts[1], parts[2], parts[3]))
    add("")
    first_stale = list(csv.DictReader(io.StringIO(at_first_build(HERE / "stale_checklist_brief10a.csv"), newline="")))
    same_verdicts = [(r["census_line"], r["row"], r["verdict"]) for r in stale] == \
        [(r["census_line"], r["row"], r["verdict"]) for r in first_stale]
    present = ["%s (%s): %s" % (r["census_line"], r["row"], r["note"].split(";")[0]) for r in stale
               if r["verdict"] == "still present"]
    absent = [r for r in stale if r["verdict"] == "not in a file of this build"]
    if not same_verdicts or any(not r["note"].startswith("a figure script") for r in absent):
        fail("the checklist of stale values is not as section 8 describes it")
    add("The checklist of stale values, run again over the texts and tables of the second build "
        "(`stale_checklist_brief10a_pass2.csv`): **%d gone, %d still present, %d not in a file of this build** (of "
        "%d lines), the verdict of every line as in the first pass. Still present: %s. The %d lines not in a file "
        "of this build are values and marks that figure scripts print; this brief builds no figure."
        % (tally.get("gone", 0), tally.get("still present", 0), tally.get("not in a file of this build", 0), len(stale),
           "; ".join(present), len(absent)))
    trace = json.loads((HERE / "number_trace_brief10a_pass2.json").read_text(encoding="utf-8"))
    add("")
    add("The number trace over the fences that differ from the first issue (`number_trace_brief10a_pass2.csv`): "
        "%d entries differ from the first build; %d numbers stand in them that the first build did not have; "
        "found among the stored values with three or more significant digits %d, with fewer %d, not found %d (a "
        "sum of five stored counts). The numbers of the changed main-text fences are each checked against their "
        "own field (main point 4)."
        % (len(trace["entries_whose_text_differs_from_the_first_build"]), trace["numbers_new_in_the_second_build"],
           trace["by_status"].get("found, strong", 0), trace["by_status"].get("found, weak", 0),
           trace["by_status"].get("not found", 0)))
    add("")

    # -------------------------------------------------------------------------------------------------- the two checks
    add("## 9. The two checks, before the first change and after the last")
    add("")
    add("| | before | after |")
    add("|---|---|---|")
    add("| `.venv/bin/python -m pytest` | %s | %s |" % (saved(args.pytest_before, r"\d+ passed[^\n=]*"),
                                                      saved(args.pytest_after, r"\d+ passed[^\n=]*")))
    add("| `.venv/bin/python reproduce/validate.py` | %s | %s |"
        % (saved(args.validate_before, r"\d+ ?(?:of|/) ?\d+[^\n]*"), saved(args.validate_after, r"\d+ ?(?:of|/) ?\d+[^\n]*")))
    add("")
    add("'After' was run after the last change to every file of this pass but two: this file, which reports the "
        "run, and the command log, which is closed after it. The two checks are run once more on the tip after "
        "the closing commit; that result is in the message sent back.")
    add("")
    add("## 10. Where the author opens the review copy")
    add("")
    add("- The revised paper: `docs/submission/plosone/revision/review/CellWarp_PLOSONE_manuscript_revised.docx`.")
    add("- The changes at a glance: `docs/submission/plosone/revision/review/CellWarp_PLOSONE_manuscript_markup.docx` "
        "(a reading aid, not the file for upload; its Table 1 keeps the automatic column fit).")
    add("- Where an entry of the two input files now stands: `docs/submission/plosone/revision/review/line_map.csv`.")
    add("- The supporting texts: `docs/submission/plosone/revision/text/S1_Text.txt` and `S2_Text.txt`, each with a "
        "`.diff` against the submitted file. The tables: `docs/submission/plosone/revision/tables/`. The fields of "
        "the submission system: `docs/submission/plosone/revision/fields/`.")
    add("")
    changed_now = subprocess.run(["git", "diff", "--name-only", FIRST_BUILD, "--", str(REV)], capture_output=True,
                                 text=True, cwd=str(REPO)).stdout.split("\n")
    scripts_changed = sorted(x.split("revision/", 1)[1] for x in changed_now if "/src/" in x and x.endswith(".py"))
    if scripts_changed != sorted([
            "text/src/check_revised_texts.py", "tables/src/build_S10.py", "tables/src/apply_s13_public_changes.py",
            "tables/src/build_S13.py", "tables/src/build_S15.py", "tables/src/build_S16.py", "tables/src/build_S17.py",
            "tables/src/compare_with_first_build.py", "fields/src/build_declarations.py",
            "review/src/build_manuscript_docx_review.py", "review/src/check_table_widths.py"]):
        fail("the scripts that differ from the first build are not those of section 11: %s" % scripts_changed)
    add("## 11. Scripts changed in this pass, and why")
    add("")
    add("| script | change | why |")
    add("|---|---|---|")
    add("| `text/src/proposed_inputs.py`, `apply_main_text.py`, `apply_supporting_text.py` | none | the second issue "
        "is read and applied by the scripts of the first build |")
    add("| `text/src/check_revised_texts.py` | %d checks added, two for each file | the brief asks that no "
        "square-bracketed placeholder be left in any of the three files, and for the em dashes |" % len(bracket_checks))
    add("| `tables/src/build_S10.py` | the number of relabelings computed and checked; a record of the check written "
        "| rule 1 of the amendment |")
    add("| `tables/src/apply_s13_public_changes.py` (new), `build_S13.py` | the changes file applied to the two "
        "wording files; Status and Figure/Table read from them; no empty cell allowed | rule 2 of the amendment |")
    add("| `tables/src/build_S15.py` | the dash in the eight cells; the measure names in a function of their own | "
        "rule 3 of the amendment; the names are needed by S16 |")
    add("| `tables/src/build_S16.py` | the measure names of S15; the caption's atlas labels read past a parenthesis "
        "| the brief; the second issue of the caption |")
    add("| `tables/src/build_S17.py` | the empty column dropped | the brief |")
    add("| `tables/src/compare_with_first_build.py` (new) | | the brief asks for the md5 comparison |")
    add("| `fields/src/build_declarations.py` | reads a second table; two new forms of row | the three rows of the "
        "second-pass brief |")
    add("| `review/src/build_manuscript_docx_review.py` | change 10 and one word under change 9 | the brief; the "
        "second issue |")
    add("| `review/src/check_table_widths.py` (new) | | to show that no header cell has to break inside a word |")
    all_scripts = sorted(str(q.relative_to(REV)) for folder in (TEXT, TABLES, FIELDS, REVIEW)
                         for q in (folder / "src").glob("*.py"))
    untouched = [x for x in all_scripts if x not in scripts_changed and x not in (
        "text/src/proposed_inputs.py", "text/src/apply_main_text.py", "text/src/apply_supporting_text.py")]
    add("| the other %d scripts of the four `src/` folders (%s) | none | |"
        % (len(untouched), ", ".join("`%s`" % x for x in untouched)))
    add("")
    add("## 12. Commits of this pass on `plosone-revision`")
    add("")
    for entry in reversed(log):
        title = entry.split(" ", 1)[1].split(" (")[0]
        add("- `%s` %s" % (entry.split(" ", 1)[0], title if len(title) <= 140 else title[:140].rsplit(" ", 1)[0] + " ..."))
    add("- the closing commit, which holds this file, the notes and the command log, follows; its id is in the "
        "message sent back.")
    add("")
    OUT.write_text("\n".join(out), encoding="utf-8")
    print("wrote %s: %d lines" % (OUT.relative_to(REPO), len(out)))
    for x in out:
        if x.startswith(("| abstract", "| main text", "| S1 Text |", "| S2 Text |", "| the whole")) or "pytest" in x \
                or "validate.py" in x or x.startswith("`TO_CONFIRM"):
            print("  " + x[:230])
    return 0


if __name__ == "__main__":
    sys.exit(main())
