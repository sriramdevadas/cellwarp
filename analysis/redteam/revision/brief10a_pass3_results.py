#!/usr/bin/env python3
"""
brief10a_pass3_results.py -- assembles RESULTS_brief10a_pass3.md from the records of the third pass of brief 10A.

Paper PONE-D-26-42571, major revision, 2026-11-22. Every number of the results file is read here from a file that a
script of the brief wrote (the logs of the texts, the two comparisons with the second build, the record of the S13
changes, the report of the builder copy, the check of the Table 1 widths, the check of the review PDF, the two DOCX
files, line_map.csv, the checklist of stale values, the number trace, TO_CONFIRM_brief10a_pass3.md) or counted from
the text files. The second build is read from the repository (SECOND_BUILD). The two checks of S13 Table are run
again here and their last lines quoted. The sentences are fixed text of this script; a sentence that names a count
or a state is written only after the script has found that count or state, and where it does not find it the
script stops. Three things are taken from the brief and held here as constants: the md5 that the adviser expects
of the new manuscript text, and the two differences in words that he expects. No analysis is run.

The results of pytest and of reproduce/validate.py are read from four files of saved output, named on the command
line (they are outside the repository); a file that is not given is reported as not run.

Usage:  .venv/bin/python -I -B analysis/redteam/revision/brief10a_pass3_results.py \\
            --pytest-before FILE --validate-before FILE [--pytest-after FILE --validate-after FILE]
"""

import argparse
import ast
import csv
import difflib
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
from importlib import metadata
from pathlib import Path

import openpyxl
from docx import Document

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PLOS = REPO / "docs/submission/plosone"
REV = PLOS / "revision"
TEXT, TABLES, FIELDS, REVIEW, INPUTS = REV / "text", REV / "tables", REV / "fields", REV / "review", REV / "inputs"
OUT = HERE / "RESULTS_brief10a_pass3.md"
FIRST_BUILD, SECOND_BUILD = "a2f344a", "1f498e2"
EXPECTED_MD5 = "20d00f2719b77d696cf2e0f1e61a09cd"            # Part 1, step 3, of the third-pass brief
EXPECTED_MORE_WORDS = {"main text": 3, "whole file": 61}     # the brief, under "Outputs"
EM_DASH = chr(0x2014)


def fail(message):
    sys.exit("brief10a_pass3_results: STOPPED: " + message)


def at_second_build(path, binary=False):
    done = subprocess.run(["git", "show", "%s:%s" % (SECOND_BUILD, Path(path).relative_to(REPO))],
                          capture_output=True, cwd=str(REPO))
    if done.returncode != 0:
        fail("cannot read %s at %s" % (path, SECOND_BUILD))
    return done.stdout if binary else done.stdout.decode("utf-8")


def git(*args):
    return subprocess.run(["git"] + list(args), capture_output=True, text=True, cwd=str(REPO)).stdout


def lines_of_text(text):
    return [None] + text.split("\n")


def rows_of(path):
    with Path(path).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def rows_of_text(text):
    return list(csv.DictReader(io.StringIO(text, newline="")))


def md5(data):
    return hashlib.md5(data if isinstance(data, bytes) else Path(data).read_bytes()).hexdigest()


def words(text):
    return len(text.split())


def n(value):
    return "{:,}".format(value)


def numbers(values):
    return ", ".join(str(v) for v in values)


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

    # ------------------------------------------------------------------------------------------ the state of the pass
    log = git("log", "--format=%h %s", "%s..HEAD" % SECOND_BUILD).strip().split("\n")

    def files_of(commit):
        return sorted(x for x in git("diff-tree", "--no-commit-id", "--name-only", "-r", commit).split("\n") if x)
    plan_commit, inputs_commit = log[-1].split(" ", 1)[0], log[-2].split(" ", 1)[0]
    input_names = ("MAIN_TEXT_PROPOSED.md", "SUPPORTING_TEXT_PROPOSED.md", "S13_PUBLIC_CHANGES.csv")
    if files_of(plan_commit) != ["analysis/redteam/revision/PLAN.md"]:
        fail("the first commit of the pass does not hold PLAN.md alone")
    if files_of(inputs_commit) != sorted("docs/submission/plosone/revision/inputs/" + x for x in input_names):
        fail("the second commit of the pass does not hold the three input files alone")
    for name in input_names:
        blob = subprocess.run(["git", "show", "%s:docs/submission/plosone/revision/inputs/%s" % (inputs_commit, name)],
                              capture_output=True, cwd=str(REPO)).stdout
        if blob != (INPUTS / name).read_bytes():
            fail("inputs/%s is not the file of the commit of the inputs" % name)
    touched = [x for x in git("diff", "--name-only", SECOND_BUILD).split("\n") if x]
    two_folders = ("analysis/redteam/revision/", "docs/submission/plosone/revision/")
    if [x for x in touched if not x.startswith(two_folders)] \
            or [x for x in touched if x.startswith("docs/submission/plosone/revision/figures/")] \
            or "analysis/redteam/revision/s13_inventory_closed_v2.csv" in touched:
        fail("a tracked file outside the two folders, a figure file or the closed inventory differs from the second build")

    add("# RESULTS_brief10a_pass3.md")
    add("")
    add("Paper PONE-D-26-42571, major revision. Engineer brief 10A, third pass: two agreed points, the corrections "
        "the second build called for, and a review PDF. 2026-11-22. Assembled by "
        "`analysis/redteam/revision/brief10a_pass3_results.py` from the records of the build; the numbers are "
        "read, not typed. The second build is the state of commit `%s`." % SECOND_BUILD)
    add("")
    add("Nothing became canonical. No submitted or deposited file, pin, check, canonical builder or figure file was "
        "changed, no analysis was run, no package was installed, no window application was started and no number "
        "of the closed inventory changed. **No stop point of the brief was reached.** When this file was assembled, "
        "%d tracked files differed from the second build (this file, the notes, this script and the command log "
        "were not yet tracked): none outside `analysis/redteam/revision/` and "
        "`docs/submission/plosone/revision/`, none under `figures/`, and not the closed inventory." % len(touched))
    add("")
    add("The plan amendment was committed alone before any other file was written (`%s`), then the three input "
        "files alone under their standing names (`%s`): %s. These are the sizes and the sums of the table in the "
        "brief; a logged command compared them with it before the files were copied."
        % (plan_commit, inputs_commit, "; ".join(
            "`%s` %s bytes, sha256 `%s`" % (name, n(len((INPUTS / name).read_bytes())),
                                           hashlib.sha256((INPUTS / name).read_bytes()).hexdigest())
            for name in input_names)))
    add("")

    # ------------------------------------------------------------------------------------------------------- the texts
    main_log = json.loads((TEXT / "apply_main_text.entries.json").read_text(encoding="utf-8"))
    supp_log = json.loads((TEXT / "apply_supporting_text.entries.json").read_text(encoding="utf-8"))
    structure = json.loads((TEXT / "manuscript_structure.json").read_text(encoding="utf-8"))
    old_structure = json.loads(at_second_build(TEXT / "manuscript_structure.json"))
    texts = {}
    for name in ("manuscript_combined.txt", "S1_Text.txt", "S2_Text.txt"):
        texts[name] = {"second": lines_of_text(at_second_build(TEXT / name)),
                       "third": lines_of_text((TEXT / name).read_text(encoding="utf-8"))}
    m_entries = [e for e in main_log["entries"] if e["key"].startswith("M")]
    c_entries = [e for e in main_log["entries"] if e["key"].startswith("C")]
    s1_entries = [e for e in supp_log["entries"] if e["file"] == "S1_Text.txt"]
    s2_entries = [e for e in supp_log["entries"] if e["file"] == "S2_Text.txt"]
    for group in (m_entries, c_entries, s1_entries, s2_entries):
        if any(e["result"] != "pass" for e in group):
            fail("an entry is not marked as applied")

    def kinds(entries):
        count = {}
        for e in entries:
            count[e["kind"]] = count.get(e["kind"], 0) + 1
        return ", ".join("%d %s" % (v, k) for k, v in count.items())

    add("## 1. The text files: entries applied, and the lines that differ from the second build")
    add("")
    add("| file of the build | entries | applied | failed | strings | lines | md5 | byte-identical to the second build |")
    add("|---|---|---|---|---|---|---|---|")
    for label, entries, name in (("`text/manuscript_combined.txt`, main text", m_entries, "manuscript_combined.txt"),
                                 ("the same file, supporting captions", c_entries, None),
                                 ("`text/S1_Text.txt`", s1_entries, "S1_Text.txt"),
                                 ("`text/S2_Text.txt`", s2_entries, "S2_Text.txt")):
        strings = sum(e.get("strings", 0) for e in entries)
        if name:
            same = at_second_build(TEXT / name, binary=True) == (TEXT / name).read_bytes()
            add("| %s | %d (%s) | %d | 0 | %d | %d | `%s` | %s |"
                % (label, len(entries), kinds(entries), len(entries), strings, len(texts[name]["third"]) - 2,
                   md5(TEXT / name), "yes" if same else "no (%d lines in the second build)" % (len(texts[name]["second"]) - 2)))
        else:
            add("| %s | %d (%s) | %d | 0 | %d | | | |" % (label, len(entries), kinds(entries), len(entries), strings))
    add("")
    add("- No string failed: every OLD string of the main input file (%d, in %d entries that replace fragments) and "
        "every `Submitted` string of the supporting input file was found exactly once in the submitted text before "
        "anything was written."
        % (sum(e.get("strings", 0) for e in m_entries), sum(1 for e in m_entries if e["kind"] == "fragments")))
    new_md5 = md5(TEXT / "manuscript_combined.txt")
    add("- **The md5 of the new `manuscript_combined.txt` is `%s`, %s.**"
        % (new_md5, "the md5 that the brief gives for the text the adviser expects" if new_md5 == EXPECTED_MD5
           else "WHICH IS NOT the md5 that the brief gives (`%s`)" % EXPECTED_MD5))

    # the lines that differ, worked out here again from the two files
    old, new = texts["manuscript_combined.txt"]["second"], texts["manuscript_combined.txt"]["third"]
    numbered = re.compile(r"^(\d+)\. (.*)$")

    def reference_list(lines, struct):
        banners = struct["banners"]
        at = [k for k, b in enumerate(banners) if b["submitted"] == "REFERENCES"][0]
        found = [k for k in range(banners[at]["line"], banners[at + 1]["line"]) if numbered.match(lines[k])]
        return found[0], found[-1]
    old_first, old_last = reference_list(old, old_structure)
    new_first, new_last = reference_list(new, structure)
    before = [k for k in range(1, min(old_first, new_first)) if old[k] != new[k]]
    bracket = re.compile(r"\[(\d+(?:[,%s-]\d+)*)\]" % chr(0x2013))
    brackets_only = [k for k in before if bracket.sub("", old[k]) == bracket.sub("", new[k])]
    words_changed = [k for k in before if k not in brackets_only]
    old_refs = {numbered.match(old[k]).group(2): int(numbered.match(old[k]).group(1))
                for k in range(old_first, old_last + 1) if numbered.match(old[k])}
    new_refs = {numbered.match(new[k]).group(2): int(numbered.match(new[k]).group(1))
                for k in range(new_first, new_last + 1) if numbered.match(new[k])}
    new_entries = sorted(number for text, number in new_refs.items() if text not in old_refs)
    moved_entries = sorted((old_refs[text], number) for text, number in new_refs.items()
                           if text in old_refs and old_refs[text] != number)
    tail_same = old[old_last + 1:] == new[new_last + 1:]
    record = (TEXT / "second_build_comparison.txt").read_text(encoding="utf-8").split("\n")
    record_checks = [x for x in record if re.match(r"^\d+ checks, \d+ failed\.$", x)]
    if not record_checks or not record_checks[0].endswith(" 0 failed.") or not tail_same \
            or old_first != new_first or set(old_refs) - set(new_refs):
        fail("the comparison of the manuscript with the second build is not as section 1 describes it")
    lines_of_new = {number: [k for k in range(new_first, new_last + 1) if new[k].startswith("%d. " % number)][0]
                    for number in new_entries + [b for _, b in moved_entries]}
    add("- Against the second build (`text/second_build_comparison.txt`, written by "
        "`text/src/compare_texts_with_second_build.py`: %s), the manuscript goes from %d to %d lines:"
        % (record_checks[0].rstrip("."), len(old) - 2, len(new) - 2))
    add("  - before the reference list, %d lines differ, each on the same line number in both builds: %s. In %d of "
        "them words change (%s): one of the pairs that the section 'Changed since the second issue' of the main "
        "input file quotes, applied once to the line of the second build, gives the line of this build, and "
        "nothing else differs. The other %d differ in citation brackets only (%s): with the brackets taken out "
        "the two lines are equal;"
        % (len(before), numbers(before), len(words_changed), numbers(words_changed), len(brackets_only),
           numbers(brackets_only)))
    def in_place(text):
        """The brackets of a line as (place, bracket, start): the place is where the bracket stands in the line
        with all brackets taken out, so that it is the same place in two lines that differ only in brackets."""
        found, taken_out = [], 0
        for m in bracket.finditer(text):
            found.append((m.start() - taken_out, m.group(0), m.start()))
            taken_out += len(m.group(0))
        return found
    for k in brackets_only:
        was = {place: b for place, b, _ in in_place(old[k])}
        changed = ["`...%s%s` (second build: %s)" % (new[k][max(0, start - 30):start], b, was.get(place, "no citation here"))
                   for place, b, start in in_place(new[k]) if was.get(place) != b]
        add("    - line %d, %d of its %d brackets: %s;" % (k, len(changed), len(in_place(new[k])), "; ".join(changed)))
    add("  - the reference list (lines %d to %d; %d to %d in the second build) has %d entries where it had %d: "
        "%s new (%s); %s; every other entry has the number and the text it had;"
        % (new_first, new_last, old_first, old_last, len(new_refs), len(old_refs),
           " and ".join("entry %d on line %d" % (k, lines_of_new[k]) for k in new_entries),
           "; ".join("%d %s" % (k, " ".join([t for t, v in new_refs.items() if v == k][0].split()[:2]).rstrip(","))
                     for k in new_entries),
           "; ".join("the former %d is %d (line %d)" % (a, b, lines_of_new[b]) for a, b in moved_entries)))
    add("  - after the list, the %d lines are those of the second build, each %d lines further down."
        % (len(new) - new_last - 2, new_last - old_last))
    add("- `S1_Text.txt` and `S2_Text.txt` are byte-identical to the second build.")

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
    check_log = (TEXT / "check_revised_texts.log").read_text(encoding="utf-8").strip().split("\n")
    second_check_log = at_second_build(TEXT / "check_revised_texts.log").strip().split("\n")
    now_checks = int(re.match(r"(\d+) checks", check_log[-1]).group(1))
    then_checks = int(re.match(r"(\d+) checks", second_check_log[-1]).group(1))
    if not check_log[-1].endswith(" 0 failed."):
        fail("a check of check_revised_texts.py failed")
    asked = [x.strip() for x in check_log if re.search(r"em dash|square bracket|no '\[ref' left|the revised list is the submitted "
                                                      r"list|numbered in the order of first citation|stands nowhere", x)]
    new_check = [x for x in asked if "stands nowhere" in x]
    if now_checks - then_checks != 1 or len(new_check) != 1 or any(not x.startswith("pass") for x in asked):
        fail("the checks of check_revised_texts.py are not as section 1 describes them")
    add("- The checks of the main-text script (%d, none failed): %s."
        % (len(main_checks), "; ".join("(%d) %s" % (k, re.sub(r"^pass: ", "", x).split(" (")[0])
                                       for k, x in enumerate(main_checks, 1))))
    add("- The second reading (`text/src/check_revised_texts.py`): %s The second build had %d checks; the one new "
        "check is the last of this list. The checks that Part 1, step 4, of the brief names:"
        % (check_log[-1], then_checks))
    for x in asked:
        add("  - %s" % x)
    for name in ("manuscript_combined", "S1_Text", "S2_Text"):
        sub = (PLOS / (name + ".txt")).read_text(encoding="utf-8").split("\n")
        now = (TEXT / (name + ".txt")).read_text(encoding="utf-8").split("\n")
        fresh = sorted(x for x in difflib.unified_diff(sub, now, lineterm="", n=3)
                       if x.startswith(("+", "-")) and not x.startswith(("+++", "---")))
        stored = sorted(x for x in (TEXT / (name + ".diff")).read_text(encoding="utf-8").split("\n")
                        if x.startswith(("+", "-")) and not x.startswith(("+++", "---")))
        if fresh != stored:
            fail("text/%s.diff is not the diff of this build against the submitted text" % name)
    add("- The three `.diff` files against the submitted texts and the logs of `text/` are those of this build "
        "(each `.diff` holds the changed lines of a fresh comparison).")
    add("")

    # ------------------------------------------------------------------------------------------- the reference map
    refmap, old_refmap = rows_of(TEXT / "reference_map.csv"), rows_of_text(at_second_build(TEXT / "reference_map.csv"))
    old_by = {r["old_number"]: r for r in old_refmap}
    changed_rows = [r for r in refmap if r["old_number"] in old_by and old_by[r["old_number"]] != r]
    new_rows = [r for r in refmap if r["old_number"] not in old_by]
    if [r for r in old_refmap if r["old_number"] not in {x["old_number"] for x in refmap}]:
        fail("a row of the reference map of the second build is gone")
    add("## 2. The reference map")
    add("")
    add("%s. `text/reference_map.csv` has %d rows where it had %d. The rows that changed:"
        % (refs_line.capitalize().rstrip("."), len(refmap), len(old_refmap)))
    add("")
    add("| row | in the second build | now | first cited on line | first author, year |")
    add("|---|---|---|---|---|")
    for r in changed_rows:
        add("| old %s | %s | %s | %s (second build: %s) | %s, %s |"
            % (r["old_number"], old_by[r["old_number"]]["new_number"], r["new_number"], r["first_citation_line"],
               old_by[r["old_number"]]["first_citation_line"], r["first_author"], r["year"]))
    for r in new_rows:
        add("| %s | (new row) | %s | %s | %s, %s |" % (r["old_number"], r["new_number"], r["first_citation_line"],
                                                    r["first_author"], r["year"]))
    add("")
    add("Every other row, %d of them, is as in the second build." % (len(refmap) - len(changed_rows) - len(new_rows)))
    add("")

    # --------------------------------------------------------------------------------------------------- S13 Table
    applied = rows_of(TABLES / "src/s13_public_changes_applied.csv")
    changes = rows_of(INPUTS / "S13_PUBLIC_CHANGES.csv")
    if len(changes) != len(applied) or [(r["number"], r["column"]) for r in changes] != [(r["number"], r["column"]) for r in applied]:
        fail("the record of the S13 changes does not have a row for each row of the changes file, in its order")
    old_changes = rows_of_text(at_second_build(INPUTS / "S13_PUBLIC_CHANGES.csv"))
    rows_new_text = [(b["number"], b["column"]) for a, b in zip(old_changes, changes) if a != b]
    cells = rows_of(TABLES / "S13_Table_second_build_cells.csv")
    comparison = {r["file"]: r for r in rows_of(TABLES / "second_build_comparison.csv")}
    for name, row in comparison.items():
        if row["md5_now"] != md5(TABLES / name):
            fail("tables/second_build_comparison.csv is not that of the files as they stand (%s)" % name)
        if row["md5_second_build"] != md5(at_second_build(TABLES / name, binary=True)):
            fail("tables/second_build_comparison.csv does not give the md5 of %s in the second build" % name)
    sheet1 = [c for c in cells if c["column"]]
    sheet2 = [c for c in cells if not c["column"]]
    if sorted((c["row"], c["column"]) for c in sheet1) != sorted(rows_new_text) or len(sheet2) != 1 \
            or [name for name, row in comparison.items() if row["byte_identical"] != "yes"] != ["S13_Table.xlsx"]:
        fail("S13 Table or another file of tables/ differs from the second build in a way section 3 does not describe")
    checks = {}
    for script in ("s13_compare_numeric.py", "s13_public_check.py"):
        run = subprocess.run([sys.executable, "-I", "-B", str(TABLES / "src" / script)], capture_output=True,
                             text=True, cwd=str(REPO))
        tail = [x for x in run.stdout.strip().split("\n") if x.strip()]
        checks[script] = (run.returncode, tail[-1] if tail else "(no output)")
        if run.returncode != 0:
            fail("%s did not pass: %s" % (script, tail[-3:]))
    book = openpyxl.load_workbook(str(TABLES / "S13_Table.xlsx"), read_only=True)
    table = [list(row) for row in book.worksheets[0].iter_rows(values_only=True)]
    header = [str(c).replace("\n", " ") for c in table[0]]
    col = {name: k for k, name in enumerate(header)}
    added = [row for row in table[1:] if row[col["Status in revision"]] == "new"]
    status = {}
    for row in added:
        status[row[col["Status"]]] = status.get(row[col["Status"]], 0) + 1
    empty = sum(1 for row in table[1:] for name in ("Status", "Figure/Table") if not row[col[name]])
    if empty:
        fail("a cell of Status or Figure/Table is empty")
    add("## 3. S13 Table, and the other tables")
    add("")
    add("- Rows applied: `inputs/S13_PUBLIC_CHANGES.csv` has %d rows; every row was checked before any was applied, "
        "and **all %d applied as stated** (`tables/src/apply_s13_public_changes.py`, unchanged, on the first build "
        "as before). The file differs from the second issue in %d rows: %s."
        % (len(changes), len(applied), len(rows_new_text), "; ".join("%s of %s" % (c, t) for t, c in rows_new_text)))
    add("- The cells that differ from the workbook of the second build, cell by cell "
        "(`tables/S13_Table_second_build_cells.csv`, written by `tables/src/compare_with_second_build.py`): on the "
        "first sheet %d cells, %s, and no other of its %d rows and %d columns; on the second sheet %d line, %s, "
        "and nothing else. They are the cells and the item that differ between the two issues of the input files."
        % (len(sheet1), "; ".join("%s of %s" % (c["column"], c["row"]) for c in sheet1), len(table) - 1, len(header),
           len(sheet2), "item %s of the footnote" % sheet2[0]["cell_now"].split(".")[0]))
    add("- The numeric check (`s13_compare_numeric.py`, exit %d): %s" % checks["s13_compare_numeric.py"])
    add("- The wording check (`s13_public_check.py`, exit %d): %s" % checks["s13_public_check.py"])
    add("- Status of the %d entries added in revision: %s. No cell of Status or Figure/Table is empty (%d)."
        % (len(added), "; ".join("%s %d" % (k, v) for k, v in sorted(status.items())), empty))
    add("- The workbook: md5 `%s` (second build `%s`); it rebuilds to the same bytes."
        % (comparison["S13_Table.xlsx"]["md5_now"], comparison["S13_Table.xlsx"]["md5_second_build"]))
    add("- `tables/table_values.json` did not change: it is byte-identical to the second build (it holds none of "
        "the five cells).")
    add("")
    add("Every other file of `tables/`, %d files, is byte-identical to the second build "
        "(`tables/second_build_comparison.csv`):" % (len(comparison) - 1))
    add("")
    add("| file | md5 in the second build | md5 now |")
    add("|---|---|---|")
    for name, row in comparison.items():
        if row["byte_identical"] == "yes":
            add("| `%s` | `%s` | `%s` |" % (name, row["md5_second_build"], row["md5_now"]))
    add("")
    add("`first_build_comparison.csv` in that list is the record of the second pass and was not written again; its "
        "line for S13 Table gives the workbook of the second build (item 3 of `TO_CONFIRM_brief10a_pass3.md`).")
    add("")

    # ------------------------------------------------------------------------------------------------ the declarations
    field_files = sorted(x for x in git("ls-files", str(FIELDS.relative_to(REPO))).split("\n") if x)
    same_fields = [(x, at_second_build(REPO / x, binary=True) == (REPO / x).read_bytes()) for x in field_files]
    report = (FIELDS / "declarations_report.txt").read_text(encoding="utf-8").rstrip("\n").split("\n")
    if not all(same for _, same in same_fields) or any(x.startswith("NOT APPLIED") for x in report):
        fail("a file of fields/ differs from the second build, or a row of the declarations was not applied")
    add("## 4. The declarations")
    add("")
    add("`fields/declarations_revised.txt` was rebuilt by `fields/src/build_declarations.py`, unchanged, with the "
        "nine rows applied as before (%d applied, %d left as the first brief said). **It is byte-identical to the "
        "second build** (md5 `%s`), and so is every other file of `fields/` (%d files). Title, short title and "
        "abstract did not change; the abstract has %d words. Section 7 keeps its line numbers, as ruled. Part 3 "
        "changed no file, so it has no commit."
        % (sum(x.startswith("applied") for x in report), sum(x.startswith("left") for x in report),
           md5(FIELDS / "declarations_revised.txt"), len(same_fields),
           [words(x) for x in (FIELDS / "ABSTRACT.txt").read_text(encoding="utf-8").split("\n") if words(x) > 50][0]))
    add("")

    # ------------------------------------------------------------------------------------------------ the review copies
    report_lines = (REVIEW / "build_manuscript_docx_review.report.txt").read_text(encoding="utf-8").split("\n")

    def from_report(label):
        hit = [x for x in report_lines if x.strip().startswith(label)]
        return hit[0].split(label, 1)[1].strip() if hit else "NOT IN THE REPORT"

    def table_one(path):
        doc = Document(str(path))
        t, sec = doc.tables[0], doc.sections[0]
        return ([c.width.inches for c in t.rows[0].cells], t.autofit, sec.page_width.inches - sec.left_margin.inches
                - sec.right_margin.inches, doc)
    w_revised, auto_revised, block_revised, _ = table_one(REVIEW / "CellWarp_PLOSONE_manuscript_revised.docx")
    w_markup, auto_markup, block_markup, markup = table_one(REVIEW / "CellWarp_PLOSONE_manuscript_markup.docx")
    if auto_revised or auto_markup or [round(w, 2) for w in w_revised] != [round(w, 2) for w in w_markup] \
            or from_report("character-identical") != "True" or from_report("md5 of the source (no pin checked)") != new_md5:
        fail("the two review copies are not as section 5 describes them")
    unchanged_scripts = [x for x in ("build_manuscript_docx_review.py", "build_manuscript_docx_review.diff", "build_line_map.py")
                         if at_second_build(REVIEW / "src" / x, binary=True) == (REVIEW / "src" / x).read_bytes()]
    if len(unchanged_scripts) != 3:
        fail("the builder copy, its diff or the script of the line map differs from the second build")
    struck = [r.text for p in markup.paragraphs for r in p.runs if r.font.strike]
    under = [r.text for p in markup.paragraphs for r in p.runs if r.font.underline]
    cells_under = [r.text for t in markup.tables for row in t.rows for c in row.cells for r in c.paragraphs[0].runs
                   if r.font.underline]
    line_map = rows_of(REVIEW / "line_map.csv")
    entry_rows = sum(1 for r in line_map if r["row_type"] == "entry")
    width_check = (REVIEW / "table1_widths_check.txt").read_text(encoding="utf-8").strip().split("\n")
    fits = [x for x in width_check if x.startswith("No cell has to break inside a word")]
    measured = [x.split(";")[0].replace("file: review/", "") for x in width_check if x.startswith("file: ")]
    if len(fits) != 2 or len(measured) != 2 or any("do not fit in their cell: 0" not in x and "pieces of" in x for x in width_check):
        fail("table1_widths_check.txt does not show two files in which every piece fits")
    add("## 5. The review copies")
    add("")
    add("| file of `review/` | what was rebuilt |")
    add("|---|---|")
    add("| `CellWarp_PLOSONE_manuscript_revised.docx` | by the builder copy from the new text (md5 of the source: "
        "`%s`); paragraphs, all and without the level 1 headings: %s; the text read back from the file is "
        "character-identical to the source: %s (%s characters, %s words). The builder copy is unchanged: no word of "
        "the new text or of the two new reference entries tripped its check of binomial names |"
        % (from_report("md5 of the source (no pin checked)"), from_report("paragraphs, all / content"),
           from_report("character-identical"), n(int(from_report("joined characters"))), n(int(from_report("joined words")))))
    add("| `CellWarp_PLOSONE_manuscript_markup.docx` | by `src/build_markup_docx.py`, changed in one place that its "
        "header names: Table 1 takes the six widths of the revised copy, read from the builder copy, with the "
        "fixed layout; %d paragraphs; %s words struck through, %s underlined |"
        % (len(markup.paragraphs), n(sum(words(t) for t in struck)),
           n(sum(words(t) for t in under) + sum(words(t) for t in cells_under))))
    add("| `line_map.csv` | by `src/build_line_map.py`, unchanged; %d rows: %d for the entries of the two input "
        "files and %d for the reference block and the phrase rule |" % (len(line_map), entry_rows, len(line_map) - entry_rows))
    add("| `table1_widths_check.txt` | by `src/check_table_widths.py`, which now measures both DOCX files |")
    add("| `CellWarp_PLOSONE_review_revised.pdf`, `review_pdf_check.txt` | new: section 6 |")
    add("")
    add("**The widths of Table 1 in both DOCX files**, in inches: revised copy %s; marked-up copy %s; together %.2f "
        "in in each, the width of the text block of each (%.2f in and %.2f in); fixed layout in both."
        % (", ".join("%.2f" % w for w in w_revised), ", ".join("%.2f" % w for w in w_markup), sum(w_revised),
           block_revised, block_markup))
    add("")
    add("```text")
    for x in width_check:
        add(x)
    add("```")
    add("")
    add("The check is arithmetic on the widths of the glyphs of Times New Roman, not a rendering.")
    add("")

    # ---------------------------------------------------------------------------------------------------------- the PDF
    canonical = PLOS / "build_review_pdf.py"
    copy = REVIEW / "src/build_review_pdf_review.py"
    pdf = REVIEW / "CellWarp_PLOSONE_review_revised.pdf"
    if git("status", "--porcelain", "--", str(canonical.relative_to(REPO))).strip() \
            or canonical.read_bytes() != at_second_build(canonical, binary=True):
        fail("the canonical PDF script is not that of the second build")
    imports = sorted({a.name.split(".")[0] for node in ast.walk(ast.parse(canonical.read_text(encoding="utf-8")))
                      if isinstance(node, ast.Import) for a in node.names}
                     | {node.module.split(".")[0] for node in ast.walk(ast.parse(canonical.read_text(encoding="utf-8")))
                        if isinstance(node, ast.ImportFrom)})
    doc = ast.get_docstring(ast.parse(copy.read_text(encoding="utf-8")), clean=False)
    start = doc.index("Changes against the canonical script")
    stop = doc.index("Everything else is the canonical script")
    changes_text = doc[start:stop].rstrip().split("\n")
    n_changes = sum(1 for x in changes_text if re.match(r"^  \d+\. ", x))
    pdf_check = (REVIEW / "review_pdf_check.txt").read_text(encoding="utf-8").rstrip("\n").split("\n")
    if not pdf_check[-1].startswith("PASSED"):
        fail("review_pdf_check.txt does not end with PASSED")
    pages = re.search(r"(\d+) pages; ([\d,]+) bytes", pdf_check[1])
    if int(pages.group(2).replace(",", "")) != pdf.stat().st_size:
        fail("review_pdf_check.txt is not the check of the PDF as it stands")
    tracked = git("ls-files", "--", str(pdf.relative_to(REPO))).strip() != ""
    ignored = subprocess.run(["git", "check-ignore", "-q", str(pdf.relative_to(REPO))], cwd=str(REPO)).returncode == 0
    add("## 6. The review PDF")
    add("")
    add("- **What the script is.** `docs/submission/plosone/build_review_pdf.py` (%d lines; unchanged) sets the "
        "text of `manuscript_combined.txt` on pages with matplotlib and appends the figure PDFs with `pdfunite`. It "
        "imports %s. `review/src/build_review_pdf_review.py` is a copy of it with %d changes, each named in its "
        "header and marked where it stands. The notes say how the script sets the text."
        % (len(canonical.read_text(encoding="utf-8").rstrip("\n").split("\n")), ", ".join("`%s`" % x for x in imports),
           n_changes))
    add("- **How it was run.** With `.venv/bin/python`, which has matplotlib %s; `pdfunite` is on this machine (`%s`). "
        "Nothing was installed and no window application was started. Stop point 5 was not reached."
        % (metadata.version("matplotlib"), shutil.which("pdfunite")))
    add("- **The file.** `review/CellWarp_PLOSONE_review_revised.pdf`: %s pages, %s bytes (md5 `%s`). The ignore "
        "rules of the repository %s; the file is %s. A copy is in the zip."
        % (pages.group(1), pages.group(2), md5(pdf),
           "ignore it" if ignored else "do not ignore it (the rule for the review PDF is anchored one folder up)",
           "tracked" if tracked else "not tracked"))
    add("")
    add("The changes of the copy, from its header:")
    add("")
    add("```text")
    for x in changes_text:
        add(x)
    add("```")
    add("")
    add("The checks of Part 5, step 5 (`review/review_pdf_check.txt`, written by `review/src/check_review_pdf.py`, "
        "an independent reading with PyMuPDF):")
    add("")
    add("```text")
    for x in pdf_check:
        add(x)
    add("```")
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
        for start_at, end_at in zip(marks, marks[1:] + [len(lines)]):
            if lines[start_at] in names:
                total += sum(words(x) for x in lines[start_at + 2:end_at - 1] if x and not x.startswith("#TABLE"))
        return total

    def file_words(lines):
        return sum(words(x) for x in lines[1:] if x and x != rule)
    ms = texts["manuscript_combined.txt"]
    line = structure["abstract_line"]
    old_line = old_structure["abstract_line"]
    counts = [("abstract", words(ms["second"][old_line]), words(ms["third"][line]), 0),
              ("main text (%s: headings, legends and Table 1 included)"
               % ", ".join(b["revised"] for b in structure["banners"] if b["submitted"] in wanted),
               main_words(ms["second"]), main_words(ms["third"]), EXPECTED_MORE_WORDS["main text"]),
              ("the whole manuscript file", file_words(ms["second"]), file_words(ms["third"]),
               EXPECTED_MORE_WORDS["whole file"]),
              ("S1 Text", file_words(texts["S1_Text.txt"]["second"]), file_words(texts["S1_Text.txt"]["third"]), 0),
              ("S2 Text", file_words(texts["S2_Text.txt"]["second"]), file_words(texts["S2_Text.txt"]["third"]), 0)]
    add("## 7. Word counts")
    add("")
    add("Strings between blanks, as a word processor counts.")
    add("")
    add("| | second build | third build | more | the brief expects |")
    add("|---|---|---|---|---|")
    for label, then, now, expected in counts:
        add("| %s | %s | %s | %d | %d |" % (label, n(then), n(now), now - then, expected))
    add("")
    add("The differences are those the adviser expects: %s." % all(now - then == expected for _, then, now, expected in counts))
    add("")

    # --------------------------------------------------------------------------------------- to confirm and the rest
    confirm = (HERE / "TO_CONFIRM_brief10a_pass3.md").read_text(encoding="utf-8").split("\n")
    summary = [x.split("|") for x in confirm if x.startswith("| ") and re.search(r"\| \d+ \| \d+ \| \d+ \| \d+ \|$", x)]
    total = [x for x in summary if x[1].strip() == "all rows with a verdict"][0]
    add("## 8. The points to confirm, the checklist of stale values and the number trace")
    add("")
    add("`TO_CONFIRM_brief10a_pass3.md`: %s rows with a verdict: **%s hold, %s do not hold, %s cannot be told.**"
        % tuple(x.strip() for x in total[2:6]))
    add("")
    add("| | rows | holds | does not hold | cannot tell |")
    add("|---|---|---|---|---|")
    for x in summary:
        add("|%s|" % "|".join(x[1:6]))
    add("")
    section, not_holding = "", []
    for x in confirm:
        if x.startswith("## "):
            section = x[3:]
        found = re.match(r"\| (\d+) \| (.*?) \| \*\*(does not hold|cannot tell)\*\* \| (.*?) \| (.*?) \|$", x)
        if found:
            not_holding.append("- %s, row %s: **%s**. %s (%s)" % (section.split(":")[0], found.group(1), found.group(3),
                                                                 found.group(2)[:160], found.group(5)))
    add("The rows that do not hold or cannot be told: %s" % ("none." if not not_holding else ""))
    out.extend(not_holding)
    add("")
    at3 = [k for k, y in enumerate(confirm) if y.startswith("## Item 3")][0]
    end3 = [k for k, y in enumerate(confirm) if y.startswith("## The checklist")][0]
    places = [x for x in confirm[at3:end3] if re.match(r"\| \d+ \| .* \| .* \| .* \|$", x)]
    add("Places seen while building that read wrong and are not in an input file, reported and not fixed (%d):" % len(places))
    add("")
    for x in places:
        parts = [p.strip() for p in x.strip("|").split(" | ")]
        add("- %s (%s): %s" % (parts[1], parts[2], parts[3]))
    add("")
    stale = rows_of(HERE / "stale_checklist_brief10a_pass3.csv")
    second_stale = rows_of_text(at_second_build(HERE / "stale_checklist_brief10a_pass2.csv"))
    tally = {}
    for row in stale:
        tally[row["verdict"]] = tally.get(row["verdict"], 0) + 1
    same_verdicts = [(r["census_line"], r["row"], r["verdict"]) for r in stale] == \
        [(r["census_line"], r["row"], r["verdict"]) for r in second_stale]
    then_tally = {}
    for row in second_stale:
        then_tally[row["verdict"]] = then_tally.get(row["verdict"], 0) + 1
    if not same_verdicts or tally != then_tally:
        fail("the checklist of stale values does not give the verdicts of the second pass")
    add("The checklist of stale values, run once more over the texts and tables of the third build "
        "(`stale_checklist_brief10a_pass3.csv`): **%d gone, %d still present, %d not in a file of this build** (of "
        "%d lines). These are the three counts of the second build, and the verdict of every line is that of the "
        "second pass."
        % (tally.get("gone", 0), tally.get("still present", 0), tally.get("not in a file of this build", 0), len(stale)))
    add("")
    trace = json.loads((HERE / "number_trace_brief10a_pass3.json").read_text(encoding="utf-8"))
    agrees = trace["numbers_new_in_the_third_build"] == 0 and trace["numbers_of_the_second_build_no_longer_in_those_entries"] == 0
    add("The number trace over the fences that differ from the second issue (`number_trace_brief10a_pass3.csv`): "
        "%d entries differ from the second build (%s); numbers in them that the second build did not have, the "
        "citation numbers apart: %d; numbers of the second build no longer in them: %d. **The trace %s the brief**, "
        "which says that these fences bring in no number other than citation numbers. The reference list, which is "
        "not an entry, has %d new entries, and their numbers are a year, a volume, pages and a DOI."
        % (len(trace["entries_whose_text_differs_from_the_second_build"]),
           ", ".join(trace["entries_whose_text_differs_from_the_second_build"]), trace["numbers_new_in_the_third_build"],
           trace["numbers_of_the_second_build_no_longer_in_those_entries"],
           "agrees with" if agrees else "DOES NOT AGREE WITH", len(trace["entries_of_the_reference_list_that_are_new"])))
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
    add("## 10. Where the author opens the PDF and the two DOCX files")
    add("")
    add("- The PDF to read, with the figures: `docs/submission/plosone/revision/review/CellWarp_PLOSONE_review_revised.pdf` "
        "(text on pages 1 to 30, Table 1 on page 9, Fig 1 to Fig 5 on pages 31 to 35, S1 Fig to S5 Fig on pages 36 "
        "to 40)." if pdf_check and any("pages 31 Fig1; 32 Fig2; 33 Fig3; 34 Fig4; 35 Fig5; 36 S1 Fig; 37 S2 Fig; 38 S3 Fig; "
                                       "39 S4 Fig; 40 S5 Fig" in x for x in pdf_check)
        and any("text pages: 30 (pages 1 to 30)" in x for x in pdf_check)
        and any("on page 9 of the PDF" in x for x in pdf_check)
        else "- The PDF to read, with the figures: `docs/submission/plosone/revision/review/CellWarp_PLOSONE_review_revised.pdf` "
             "(the pages are listed in section 6).")
    add("- The revised paper as a DOCX, with line numbers: "
        "`docs/submission/plosone/revision/review/CellWarp_PLOSONE_manuscript_revised.docx`.")
    add("- The changes at a glance: `docs/submission/plosone/revision/review/CellWarp_PLOSONE_manuscript_markup.docx` "
        "(a reading aid, not the file for upload).")
    add("- Where an entry of the two input files now stands: `docs/submission/plosone/revision/review/line_map.csv`.")
    add("")

    # ------------------------------------------------------------------------------------------ the scripts that changed
    changed_now = [x for x in git("diff", "--name-status", SECOND_BUILD, "--", str(REV.relative_to(REPO))).split("\n") if x]
    scripts = sorted((x.split("\t")[1].split("revision/", 1)[1], x.split("\t")[0]) for x in changed_now
                     if "/src/" in x and x.endswith(".py"))
    described = {
        "text/src/proposed_inputs.py": ("M", "the 'Add' line of the References section is read in a general form: two "
                                             "references as before, or four with their order", "the third issue adds four references"),
        "text/src/check_revised_texts.py": ("M", "one check added: the string that the main input file says stands "
                                                 "nowhere is counted in the three files", "Part 1, step 4"),
        "text/src/compare_texts_with_second_build.py": ("A", "new", "Part 1, step 3: the diff against the second build, and stop point 3"),
        "tables/src/compare_with_second_build.py": ("A", "new", "Part 2: the cell-by-cell comparison of S13 Table and the md5 of the other files"),
        "review/src/build_markup_docx.py": ("M", "Table 1 takes the widths of the revised copy, with the fixed layout", "Part 4, step 2"),
        "review/src/check_table_widths.py": ("M", "measures both DOCX files; the header row in the weight its runs have", "Part 4, step 2"),
        "review/src/build_review_pdf_review.py": ("A", "new: the copy of the canonical PDF script", "Part 5"),
        "review/src/check_review_pdf.py": ("A", "new: the reading of the PDF", "Part 5, step 5"),
    }
    if scripts != sorted((k, v[0]) for k, v in described.items()):
        fail("the scripts that differ from the second build are not those of section 11: %s" % scripts)
    all_scripts = sorted(str(q.relative_to(REV)) for folder in (TEXT, TABLES, FIELDS, REVIEW) for q in (folder / "src").glob("*.py"))
    untouched = [x for x in all_scripts if x not in described]
    add("## 11. Scripts changed in this pass, and why")
    add("")
    add("| script | change | why |")
    add("|---|---|---|")
    for name, (_, what, why) in described.items():
        add("| `%s` | %s | %s |" % (name, what, why))
    add("| the other %d scripts of the four `src/` folders (%s) | none | |"
        % (len(untouched), ", ".join("`%s`" % x for x in untouched)))
    add("")
    add("## 12. Commits of this pass on `plosone-revision`")
    add("")
    for entry in reversed(log):
        title = entry.split(" ", 1)[1].split(" (")[0]
        add("- `%s` %s" % (entry.split(" ", 1)[0], title if len(title) <= 140 else title[:140].rsplit(" ", 1)[0] + " ..."))
    add("- Part 3 changed no file and has no commit.")
    add("- the closing commit, which holds this file, the notes and the command log, follows; its id is in the "
        "message sent back.")
    add("")
    OUT.write_text("\n".join(out), encoding="utf-8")
    print("wrote %s: %d lines" % (OUT.relative_to(REPO), len(out)))
    for x in out:
        if x.startswith(("| abstract", "| main text", "| S1 Text |", "| S2 Text |", "| the whole", "The differences are")) \
                or "pytest" in x or "validate.py" in x or x.startswith(("`TO_CONFIRM", "- **The md5")):
            print("  " + x[:230])
    return 0


if __name__ == "__main__":
    sys.exit(main())
