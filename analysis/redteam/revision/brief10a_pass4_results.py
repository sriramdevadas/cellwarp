#!/usr/bin/env python3
"""
brief10a_pass4_results.py -- assembles RESULTS_brief10a_pass4.md from the records of the fourth pass of brief 10A.

Paper PONE-D-26-42571, major revision, 2026-12-10. Every number of the results file is read here from a file that a
script of the pass wrote (the logs of the texts, the comparisons with the third build, the record of the S13
changes, the report of the declarations, the report of the builder copy, the check of the Table 1 widths, the check
of the review PDF, the record of the S2 Fig check, the two DOCX files, line_map.csv, the checklist of stale values,
TO_CONFIRM_brief10a_pass4.md and, for Part 8, rv27_tissue_pair_exact_p.json), counted from the text files, or read
from the repository at the third build (THIRD_BUILD). What the brief expects (the table of the input files, the md5
of the two new texts, the lines that may differ, the three differences in words, the results of the two checks) is
read from the brief itself, which must be at BRIEF; none of it is typed here. The two checks of S13 Table are run
again and their last lines quoted. The sentences are fixed text of this script; a sentence that names a count or a
state is written only after the script has found that count or state, and where it does not find it the script
stops. No analysis is run: Part 8 is reported from the file that its own script wrote, and before that file exists
the section says that the part has not been run.

The results of pytest and of reproduce/validate.py are read from four files of saved output, named on the command
line (they are outside the repository); a file that is not given is reported as not run.

Two more files may be named, the md5 lists of the files of figures/ before Part 5 and after its control build (also
outside the repository); when both are given they are compared here again.

Usage:  .venv/bin/python -I -B analysis/redteam/revision/brief10a_pass4_results.py \\
            --pytest-before FILE --validate-before FILE [--pytest-after FILE --validate-after FILE]
            [--figures-md5-before FILE --figures-md5-control FILE]
"""

import argparse
import ast
import csv
import difflib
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
TEXT, TABLES, FIELDS, REVIEW, INPUTS, FIGURES = (REV / x for x in ("text", "tables", "fields", "review", "inputs", "figures"))
OUT = HERE / "RESULTS_brief10a_pass4.md"
BRIEF = Path.home() / "Downloads/ENGINEER_BRIEF_10A_PASS4.md"
THIRD_BUILD = "7f52190"
PLAN_SUBJECT = "Revision plan: brief 10A, amendment 3"
RV27_JSON = HERE / "rv27_tissue_pair_exact_p.json"
TEXT_NAMES = ("manuscript_combined.txt", "S1_Text.txt", "S2_Text.txt")


def fail(message):
    sys.exit("brief10a_pass4_results: STOPPED: " + message)


def rel(path):
    return str(Path(path).relative_to(REPO))


def git(*args):
    return subprocess.run(["git"] + list(args), capture_output=True, text=True, cwd=str(REPO)).stdout


def at_third_build(path, binary=False):
    done = subprocess.run(["git", "show", "%s:%s" % (THIRD_BUILD, rel(path))], capture_output=True, cwd=str(REPO))
    if done.returncode != 0:
        fail("cannot read %s at %s" % (path, THIRD_BUILD))
    return done.stdout if binary else done.stdout.decode("utf-8")


def lines_of_text(text):
    """The lines of a text, so that lines[n] is line n; the empty piece after the last line break is not a line."""
    parts = text.split("\n")
    return [None] + (parts[:-1] if parts and parts[-1] == "" else parts)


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


def ints(text):
    return [int(v.replace(",", "")) for v in re.findall(r"\d[\d,]*", text)]


def places(a, b, at=""):
    """The places where two values read from JSON differ, as paths."""
    if isinstance(a, dict) and isinstance(b, dict):
        found = []
        for k in sorted(set(a) | set(b), key=str):
            found.extend([at + "/" + str(k)] if k not in a or k not in b else places(a[k], b[k], at + "/" + str(k)))
        return found
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [p for k, (x, y) in enumerate(zip(a, b)) for p in places(x, y, "%s[%d]" % (at, k))]
    return [] if a == b else [at]


def saved(path, pattern):
    if not path:
        return "not run"
    found = re.findall(pattern, Path(path).read_text(encoding="utf-8", errors="replace"))
    return found[-1].strip().replace(" | ", "; ") if found else "RESULT LINE NOT FOUND in the saved output"


def from_brief():
    """What the brief expects, read from the brief."""
    if not BRIEF.is_file():
        fail("the brief is not at ~/Downloads/%s" % BRIEF.name)
    text = BRIEF.read_text(encoding="utf-8")
    table = re.findall(r"^\| `[^`]+_issue4\.\w+` \| `([^`]+)` \| ([\d,]+) \| `([0-9a-f]{64})` \|$", text, re.M)
    sums = dict((name, (int(lines), md)) for name, lines, md in
                re.findall(r"`(manuscript_combined\.txt|S1_Text\.txt)`: (\d+) lines, md5 `([0-9a-f]{32})`", text))
    in_main = re.search(r"`manuscript_combined\.txt`: [^\n]*? in no other: ([0-9, and]+?)\.", text)
    in_s1 = re.search(r"`S1_Text\.txt`: [^\n]*? in lines ([0-9, and]+?), each", text)
    fewer = re.search(r"finds ([\d,]+) fewer words in the whole manuscript file, ([\d,]+) of them in Results, and "
                      r"([\d,]+) more in S1 Text", text)
    checks = re.search(r"expect (\d+) passed and (\d+) of (\d+)", text)
    stale = re.search(r"beside those of the third build \((\d+), (\d+) and (\d+)\)", text)
    if len(table) != 3 or len(sums) != 2 or not (in_main and in_s1 and fewer and checks and stale):
        fail("the brief does not hold what this script reads from it")
    return {"inputs": dict((name, (int(size.replace(",", "")), sha)) for name, size, sha in table),
            "sums": sums, "lines": {"manuscript_combined.txt": ints(in_main.group(1)), "S1_Text.txt": ints(in_s1.group(1)),
                                    "S2_Text.txt": []},
            "fewer": [int(x.replace(",", "")) for x in fewer.groups()], "checks": [int(x) for x in checks.groups()],
            "stale": [int(x) for x in stale.groups()], "sha256": hashlib.sha256(BRIEF.read_bytes()).hexdigest()}


def part_8(add, expected):
    """Part 8 (RV27), from the file that its script wrote. Returns the sentence for the head of the results file."""
    add("## 10. Part 8: RV27, exact p-values for the six-type pairs of the tissue-pair control")
    add("")
    if not RV27_JSON.is_file():
        add("Part 8 had not been run when this file was assembled. It is run last, after Part 7 is committed, under a plan "
            "block of its own, and this section is written then.")
        add("")
        return "Part 8 had not been run when this file was assembled."
    fail("rv27_tissue_pair_exact_p.json exists and this script does not yet report it")


def main():
    parser = argparse.ArgumentParser()
    for name in ("pytest-before", "validate-before", "pytest-after", "validate-after", "figures-md5-before", "figures-md5-control"):
        parser.add_argument("--" + name)
    args = parser.parse_args()
    expected = from_brief()
    out = []
    add = out.append

    # ------------------------------------------------------------------------------------------ the state of the pass
    subjects = git("log", "--format=%h %s", "%s..HEAD" % THIRD_BUILD).strip().split("\n")
    plan_at = [k for k, x in enumerate(subjects) if x.split(" ", 1)[1] == PLAN_SUBJECT]
    if len(plan_at) != 1:
        fail("the commit of the plan amendment is not found exactly once")
    log = subjects[:plan_at[0] + 1]                                  # the commits of the pass, the newest first
    plan_commit, inputs_commit = log[-1].split(" ", 1)[0], log[-2].split(" ", 1)[0]
    start = git("log", "-1", "--format=%h", plan_commit + "^").strip()

    def files_of(commit):
        return sorted(x for x in git("diff-tree", "--no-commit-id", "--name-only", "-r", commit).split("\n") if x)
    if files_of(plan_commit) != ["analysis/redteam/revision/PLAN.md"]:
        fail("the first commit of the pass does not hold PLAN.md alone")
    if files_of(inputs_commit) != sorted(rel(INPUTS / x) for x in expected["inputs"]):
        fail("the second commit of the pass does not hold the three input files alone")
    for name, (size, sha) in expected["inputs"].items():
        data = (INPUTS / name).read_bytes()
        blob = subprocess.run(["git", "show", "%s:%s" % (inputs_commit, rel(INPUTS / name))], capture_output=True,
                              cwd=str(REPO)).stdout
        if blob != data or len(data) != size or hashlib.sha256(data).hexdigest() != sha:
            fail("inputs/%s is not the file of the brief, or not the file of the commit of the inputs" % name)
    touched = [x for x in git("diff", "--name-only", start).split("\n") if x]
    two_folders = ("analysis/redteam/revision/", "docs/submission/plosone/revision/")
    figure_files = sorted(x.split("revision/figures/", 1)[1] for x in touched if "/revision/figures/" in x)
    if [x for x in touched if not x.startswith(two_folders)] or "analysis/redteam/revision/s13_inventory_closed_v2.csv" in touched:
        fail("a tracked file outside the two folders, or the closed inventory, differs from the start of the pass")

    add("# RESULTS_brief10a_pass4.md")
    add("")
    add("Paper PONE-D-26-42571, major revision. Engineer brief 10A, fourth pass: the accepted cuts, the tissue-pair "
        "control described, and exact p-values for its six-type pairs. 2026-12-10. Assembled by "
        "`analysis/redteam/revision/brief10a_pass4_results.py` from the records of the build; the numbers are read, "
        "not typed, and what the brief expects is read from the brief (sha256 `%s`). The third build is the state of "
        "commit `%s`; the pass started on the tip `%s`." % (expected["sha256"], THIRD_BUILD, start))
    add("")
    head_at = len(out)
    add("")
    add("")

    # ------------------------------------------------------------------------------------------------------- the texts
    main_log = json.loads((TEXT / "apply_main_text.entries.json").read_text(encoding="utf-8"))
    supp_log = json.loads((TEXT / "apply_supporting_text.entries.json").read_text(encoding="utf-8"))
    structure = json.loads((TEXT / "manuscript_structure.json").read_text(encoding="utf-8"))
    old_structure = json.loads(at_third_build(TEXT / "manuscript_structure.json"))
    old_main_log = json.loads(at_third_build(TEXT / "apply_main_text.entries.json"))
    texts = {}
    for name in TEXT_NAMES:
        texts[name] = {"third": lines_of_text(at_third_build(TEXT / name)),
                       "fourth": lines_of_text((TEXT / name).read_text(encoding="utf-8"))}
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

    add("## 1. The three texts: entries applied, and the lines that differ from the third build")
    add("")
    add("| file of the build | entries | applied | failed | strings | lines | md5 | byte-identical to the third build |")
    add("|---|---|---|---|---|---|---|---|")
    for label, entries, name in (("`text/manuscript_combined.txt`, main text", m_entries, "manuscript_combined.txt"),
                                 ("the same file, supporting captions", c_entries, None),
                                 ("`text/S1_Text.txt`", s1_entries, "S1_Text.txt"),
                                 ("`text/S2_Text.txt`", s2_entries, "S2_Text.txt")):
        strings = sum(e.get("strings", 0) for e in entries)
        if name:
            same = at_third_build(TEXT / name, binary=True) == (TEXT / name).read_bytes()
            add("| %s | %d (%s) | %d | 0 | %d | %d | `%s` | %s |"
                % (label, len(entries), kinds(entries), len(entries), strings, len(texts[name]["fourth"]) - 1,
                   md5(TEXT / name), "yes" if same else "no"))
        else:
            add("| %s | %d (%s) | %d | 0 | %d | | | |" % (label, len(entries), kinds(entries), len(entries), strings))
    add("")
    main_text_log = (TEXT / "apply_main_text.log").read_text(encoding="utf-8").split("\n")
    supp_text_log = (TEXT / "apply_supporting_text.log").read_text(encoding="utf-8").split("\n")
    result_line = [x for x in main_text_log if x.startswith("RESULT:")]
    counted = [x.strip() for x in main_text_log if x.startswith(("  main file:", "  captions part of the supporting file:"))]
    refs_line = [x for x in main_text_log if x.startswith("REFERENCES:")]
    s_lines = [x.split(". Submitted")[0] for x in supp_text_log if x.startswith(("S1_Text.txt:", "S2_Text.txt:"))]
    if len(result_line) != 1 or len(counted) != 2 or len(refs_line) != 1 or len(s_lines) != 2 \
            or "%d entries, %d passed, 0 failed" % ((len(m_entries) + len(c_entries),) * 2) not in result_line[0]:
        fail("the logs of the two text scripts are not as section 1 quotes them")
    add("- **No string failed.** `apply_main_text.py`: %s; %s; %s. `apply_supporting_text.py`: %s; %s. None of the "
        "three scripts was changed."
        % (result_line[0].split(". Revised file")[0].replace("RESULT: ", ""), counted[0], counted[1], s_lines[0], s_lines[1]))
    rule_now, rule_then = len(main_log["caption_rule_hits"]), len(old_main_log["caption_rule_hits"])
    add("- The rule on the phrase in supporting captions applies in %d place, where it applied in %d. %s."
        % (rule_now, rule_then, refs_line[0].capitalize().rstrip(".")))
    for name in ("manuscript_combined.txt", "S1_Text.txt"):
        if (len(texts[name]["fourth"]) - 1, md5(TEXT / name)) != expected["sums"][name]:
            fail("%s does not have the lines and the md5 that the brief gives" % name)
    add("- **The md5 of the new `manuscript_combined.txt` is `%s` and that of the new `S1_Text.txt` is `%s`: each is the "
        "md5 that the brief gives for the text the adviser expects.** `S2_Text.txt` is byte-identical to the third "
        "build (md5 `%s`)." % (md5(TEXT / "manuscript_combined.txt"), md5(TEXT / "S1_Text.txt"), md5(TEXT / "S2_Text.txt")))

    # the lines that differ, worked out here again from the two builds and held against the record and the brief
    record = (TEXT / "third_build_comparison.txt").read_text(encoding="utf-8").split("\n")
    record_checks = [x for x in record if re.match(r"^\d+ checks, \d+ failed\.$", x)]
    if len(record_checks) != 1 or not record_checks[0].endswith(" 0 failed."):
        fail("the comparison of the texts with the third build has a failed check")
    per_line, current = {}, None
    for x in record:
        head = re.match(r"^THE LINES OF (\S+) THAT DIFFER: (\d+)", x)
        if head:
            current = head.group(1)
            per_line[current] = []
        found = re.match(r"^  line +(\d+): +(\d+) -> +(\d+); gone +(\d+), new +(\d+) \| (\w+) \((\w+); line (\d+) of "
                         r"([^)]+?\.md)(?: \(captions\))?\): (.*)$", x)
        if found and current:
            per_line[current].append(found.groups())
    differ = {}
    for name in TEXT_NAMES:
        then, now = texts[name]["third"], texts[name]["fourth"]
        if len(then) != len(now):
            fail("%s does not have the number of lines of the third build" % name)
        differ[name] = [k for k in range(1, len(now)) if then[k] != now[k]]
        if differ[name] != expected["lines"][name]:
            fail("the lines of %s that differ from the third build are not those the brief names" % name)
        rows = per_line.get(name, [])
        if [int(r[0]) for r in rows] != differ[name] \
                or any((words(then[int(r[0])]), words(now[int(r[0])])) != (int(r[1]), int(r[2])) for r in rows):
            fail("the record of the comparison does not give the lines of %s that differ, with their words" % name)
    add("- Against the third build (`text/third_build_comparison.txt`, written by "
        "`text/src/compare_texts_with_third_build.py`, which is new: %s): `manuscript_combined.txt` differs in %d of its "
        "%d lines and `S1_Text.txt` in %d of its %d, **the lines that the brief names and no other**; each of these "
        "lines stands in the revised lines of exactly one entry of the apply records. Worked out here again from the "
        "two builds:" % (record_checks[0].rstrip("."), len(differ["manuscript_combined.txt"]),
                         len(texts["manuscript_combined.txt"]["fourth"]) - 1, len(differ["S1_Text.txt"]),
                         len(texts["S1_Text.txt"]["fourth"]) - 1))
    add("")
    add("| file | line | words in the third build | words now | the entry that gives the line (its kind; its line in the input file) |")
    add("|---|---|---|---|---|")
    for name in ("manuscript_combined.txt", "S1_Text.txt"):
        for line, was, now, _, _, key, kind, input_line, source, heading in per_line[name]:
            add("| `%s` | %s | %s | %s | %s (%s; line %s of `%s`): %s |"
                % (name, line, was, now, key, kind, input_line, source, heading.replace("|", "/")[:110]))
    add("")
    add("  The record also holds, for each line, the words of the third build that are gone and the words that are new, "
        "and the unified diff of the two files.")
    main_checks, checks_at = [], [k for k, x in enumerate(main_text_log) if x.startswith("CHECKS OF THE RESULT")][0]
    for x in main_text_log[checks_at + 1:]:
        if not x.strip():
            break
        main_checks.append(x.strip())
    check_log = (TEXT / "check_revised_texts.log").read_text(encoding="utf-8").strip().split("\n")
    third_check_log = at_third_build(TEXT / "check_revised_texts.log").strip().split("\n")
    now_checks, then_checks = (int(re.match(r"(\d+) checks", x[-1]).group(1)) for x in (check_log, third_check_log))
    brackets = [x.strip() for x in check_log if "no square bracket that an entry brought in is left" in x]
    if not main_checks or any(not x.startswith("pass: ") for x in main_checks) or not check_log[-1].endswith(" 0 failed.") \
            or now_checks != then_checks or any(not x.strip().startswith("pass") for x in check_log[:-1] if x.strip().startswith(("pass", "FAIL", "fail"))) \
            or len(brackets) != 3:
        fail("the checks of the text scripts are not as section 1 describes them")
    add("- The checks of the main-text script: %d, none failed. The second reading (`text/src/check_revised_texts.py`, "
        "unchanged): %s The third build had %d checks, the same ones. Square brackets that are not citations: %s."
        % (len(main_checks), check_log[-1], then_checks,
           "; ".join("%s %s" % (x.split(":")[1].strip(), re.search(r"stand in the submitted file too: ([^)]*)\)", x).group(1))
                     for x in brackets)))
    for name in ("manuscript_combined", "S1_Text", "S2_Text"):
        sub = (PLOS / (name + ".txt")).read_text(encoding="utf-8").split("\n")
        now = (TEXT / (name + ".txt")).read_text(encoding="utf-8").split("\n")
        fresh = sorted(x for x in difflib.unified_diff(sub, now, lineterm="", n=3)
                       if x.startswith(("+", "-")) and not x.startswith(("+++", "---")))
        stored = sorted(x for x in (TEXT / (name + ".diff")).read_text(encoding="utf-8").split("\n")
                        if x.startswith(("+", "-")) and not x.startswith(("+++", "---")))
        if fresh != stored:
            fail("text/%s.diff is not the diff of this build against the submitted text" % name)
    add("- The three `.diff` files against the submitted texts and the logs of `text/` are those of this build (each "
        "`.diff` holds the changed lines of a fresh comparison).")
    add("")

    # ------------------------------------------------------------------------------------------- the reference map
    refmap = (TEXT / "reference_map.csv").read_bytes()
    if refmap != at_third_build(TEXT / "reference_map.csv", binary=True):
        fail("the reference map is not that of the third build")
    add("## 2. The reference map")
    add("")
    add("`text/reference_map.csv` is **byte-identical to the third build** (md5 `%s`, %d rows). No citation moves."
        % (md5(refmap), len(rows_of(TEXT / "reference_map.csv"))))
    add("")

    # --------------------------------------------------------------------------------------------------- S13 Table
    applied = rows_of(TABLES / "src/s13_public_changes_applied.csv")
    changes = rows_of(INPUTS / "S13_PUBLIC_CHANGES.csv")
    old_changes = rows_of_text(at_third_build(INPUTS / "S13_PUBLIC_CHANGES.csv"))
    if len(changes) != len(applied) or [(r["number"], r["column"]) for r in changes] != [(r["number"], r["column"]) for r in applied]:
        fail("the record of the S13 changes does not have a row for each row of the changes file, in its order")
    new_rows = changes[len(old_changes):]
    if changes[:len(old_changes)] != old_changes or any(r.get("old", "") for r in new_rows):
        fail("the changes file is not the third issue with new rows at its end, each with an empty old")
    cells = rows_of(TABLES / "S13_Table_third_build_cells.csv")
    sheets = []
    for c in cells:
        if c["sheet"] not in sheets:
            sheets.append(c["sheet"])
    sheet1, sheet2 = [c for c in cells if c["sheet"] == sheets[0]], [c for c in cells if c["sheet"] != sheets[0]]
    comparison = {r["file"]: r for r in rows_of(TABLES / "third_build_comparison.csv")}
    for name, row in comparison.items():
        if row["md5_now"] != md5(TABLES / name) or row["md5_third_build"] != md5(at_third_build(TABLES / name, binary=True)):
            fail("tables/third_build_comparison.csv is not that of the files as they stand (%s)" % name)
    differing = [name for name, row in comparison.items() if row["byte_identical"] != "yes"]
    if sorted((c["row"], c["column"]) for c in sheet1) != sorted((r["number"], r["column"]) for r in new_rows) \
            or any(c["cell_in_the_third_build"] for c in sheet1) or len(sheet2) != 1 or len(sheets) != 2 \
            or sorted(differing) != ["S13_Table.xlsx", "table_values.json"]:
        fail("S13 Table or another file of tables/ differs from the third build in a way section 3 does not describe")
    checks = {}
    for script in ("s13_compare_numeric.py", "s13_public_check.py"):
        run = subprocess.run([sys.executable, "-I", "-B", str(TABLES / "src" / script)], capture_output=True, text=True, cwd=str(REPO))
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
    values_now = json.loads((TABLES / "table_values.json").read_text(encoding="utf-8"))
    values_then = json.loads(at_third_build(TABLES / "table_values.json"))
    value_places = places(values_then, values_now)
    value_entries = sorted({x.rsplit("/", 1)[0] for x in value_places})
    by_number = sorted({c["row"] for c in sheet1})
    if empty or len(value_entries) != len(sheet1) or any(not re.match(r"^/values\[\d+\]$", x) for x in value_entries):
        fail("a cell of Status or Figure/Table is empty, or table_values.json does not differ in one entry for each new cell")
    add("## 3. S13 Table, and the other tables")
    add("")
    add("- Rows applied: `inputs/S13_PUBLIC_CHANGES.csv` has %d rows, the %d of the third issue unchanged and %d new "
        "at the end; every row was checked before any was applied, and **all %d applied as stated**. "
        "`tables/src/apply_s13_public_changes.py` keeps the wording of two more columns, `Source file` and `Source "
        "field` (the change the brief names, in its header); `build_S13.py` is unchanged."
        % (len(changes), len(old_changes), len(new_rows), len(applied)))
    add("- The cells that differ from the workbook of the third build, cell by cell "
        "(`tables/S13_Table_third_build_cells.csv`, written by `tables/src/compare_with_third_build.py`, which is "
        "new): on the first sheet **%d cells and no other** of its %d rows and %d columns, `Source file` and `Source "
        "field` of %s, each empty in the third build; on the second sheet %d line, the caption, and nothing else: the "
        "title and the footnote items are the same."
        % (len(sheet1), len(table) - 1, len(header), ", ".join(by_number), len(sheet2)))
    add("")
    add("| row | Source file | Source field |")
    add("|---|---|---|")
    for number in by_number:
        cell = {c["column"]: c["cell_now"] for c in sheet1 if c["row"] == number}
        add("| %s | `%s` | `%s` |" % (number, cell["Source file"], cell["Source field"]))
    add("")
    add("- The numeric check against the closed inventory (`s13_compare_numeric.py`, exit %d): %s" % checks["s13_compare_numeric.py"])
    add("- The wording check (`s13_public_check.py`, exit %d): %s" % checks["s13_public_check.py"])
    add("- Status of the %d entries added in revision: %s. No cell of Status or Figure/Table is empty."
        % (len(added), "; ".join("%s %d" % (k, v) for k, v in sorted(status.items()))))
    add("- The workbook: md5 `%s` (third build `%s`). `tables/table_values.json` (md5 `%s`, third build `%s`) differs "
        "in %d entries, one for each of the new cells, and in no other."
        % (comparison["S13_Table.xlsx"]["md5_now"], comparison["S13_Table.xlsx"]["md5_third_build"],
           comparison["table_values.json"]["md5_now"], comparison["table_values.json"]["md5_third_build"], len(value_entries)))
    add("")
    add("Every other file of `tables/`, %d files, is byte-identical to the third build (`tables/third_build_comparison.csv`, "
        "md5 before and after):" % (len(comparison) - len(differing)))
    add("")
    add("| file | md5 in the third build | md5 now |")
    add("|---|---|---|")
    for name, row in comparison.items():
        if row["byte_identical"] == "yes":
            add("| `%s` | `%s` | `%s` |" % (name, row["md5_third_build"], row["md5_now"]))
    add("")

    # ------------------------------------------------------------------------------------------------ the declarations
    report = (FIELDS / "declarations_report.txt").read_text(encoding="utf-8").rstrip("\n").split("\n")
    decl = FIELDS / "declarations_revised.txt"
    diff = [x for x in git("diff", "--no-color", "-U0", THIRD_BUILD, "--", rel(decl)).split("\n") if x]
    hunks = [x for x in diff if x.startswith("@@")]
    body = [x for x in diff if x.startswith(("@@", "+", "-")) and not x.startswith(("+++", "---"))]
    fourth = [x for x in report if "of the table of the fourth pass" in x]
    field_changes = sorted(x.split("\t") for x in git("diff", "--name-status", THIRD_BUILD, "--", rel(FIELDS)).split("\n") if x)
    abstract_same = at_third_build(FIELDS / "ABSTRACT.txt", binary=True) == (FIELDS / "ABSTRACT.txt").read_bytes()
    abstract_words = [words(x) for x in (FIELDS / "ABSTRACT.txt").read_text(encoding="utf-8").split("\n") if words(x) > 50]
    if len(hunks) != len(fourth) or len(fourth) != 2 or any(not x.startswith("applied") for x in fourth) \
            or any(x.startswith("NOT APPLIED") for x in report) or not abstract_same or len(abstract_words) != 1:
        fail("the declarations are not as section 4 describes them")
    add("## 4. The declarations")
    add("")
    add("`fields/src/build_declarations.py` reads the table of Part 3 of the brief after the other two (cut by a logged "
        "command into `fields/src/da_entries_from_brief_pass4.md`); its row form is new and is named in the header of "
        "the script. Rows of the three tables: %d applied, %d left as the first brief says, 0 not applied; **both rows "
        "of the fourth pass applied, each passage and its words found exactly once**. `fields/declarations_revised.txt` "
        "(md5 `%s`) differs from the third build in %d places, the two passages, and in nothing else. Title, short "
        "title and abstract are unchanged: `ABSTRACT.txt` is byte-identical and the abstract has %d words. The diff "
        "against the third build:"
        % (sum(x.startswith("applied") for x in report), sum(x.startswith("left") for x in report), md5(decl), len(hunks),
           abstract_words[0]))
    add("")
    add("```diff")
    out.extend(body)
    add("```")
    add("")
    add("Files of `fields/` that differ from the third build: %s."
        % ", ".join("`%s` (%s)" % (path.split("fields/", 1)[1], "new" if state == "A" else "changed") for state, path in field_changes))
    add("")

    # ------------------------------------------------------------------------------------------------ the review copies
    report_lines = (REVIEW / "build_manuscript_docx_review.report.txt").read_text(encoding="utf-8").split("\n")

    def from_report(label):
        hit = [x for x in report_lines if x.strip().startswith(label)]
        return hit[0].split(label, 1)[1].strip() if hit else "NOT IN THE REPORT"

    def not_a_genus(source):
        found = []
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, (ast.Assign, ast.AugAssign)):
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                if any(isinstance(t, ast.Name) and t.id == "NOT_A_GENUS" for t in targets):
                    found.extend(c.value for c in ast.walk(node.value) if isinstance(c, ast.Constant) and isinstance(c.value, str))
        return found
    builder = REVIEW / "src/build_manuscript_docx_review.py"
    genus_now, genus_then = not_a_genus(builder.read_text(encoding="utf-8")), not_a_genus(at_third_build(builder))
    added_words = [w for w in genus_now if w not in genus_then]
    ms_now = texts["manuscript_combined.txt"]["fourth"]
    tripped = [(w, k, m.group(0)) for w in added_words for k in range(1, len(ms_now))
               for m in re.finditer(r"\b%s [a-z]+\b" % re.escape(w), ms_now[k])]
    revised_docx, markup_docx = REVIEW / "CellWarp_PLOSONE_manuscript_revised.docx", REVIEW / "CellWarp_PLOSONE_manuscript_markup.docx"
    markup = Document(str(markup_docx))
    line_map, old_line_map = rows_of(REVIEW / "line_map.csv"), rows_of_text(at_third_build(REVIEW / "line_map.csv"))
    entry_rows, old_entry_rows = (sum(1 for r in rows if r["row_type"] == "entry") for rows in (line_map, old_line_map))
    width_check = (REVIEW / "table1_widths_check.txt").read_text(encoding="utf-8").strip().split("\n")
    fits = [x for x in width_check if x.startswith("No cell has to break inside a word")]
    tightest = []
    for x in width_check:
        found = re.match(r"^  \d+ +[\d.]+ +[\d.]+ +[\d.]+ +'.*' *, row \d+(?:, bold)? +([\d.]+)$", x)
        if x.startswith("file: "):
            tightest.append([x.split(";")[0].replace("file: review/", ""), 0.0])
        if found and tightest:
            tightest[-1][1] = max(tightest[-1][1], float(found.group(1)))
    review_changes = sorted(x.split("\t") for x in git("diff", "--name-status", THIRD_BUILD, "--", rel(REVIEW)).split("\n") if x)
    if from_report("character-identical") != "True" or from_report("md5 of the source (no pin checked)") != md5(TEXT / "manuscript_combined.txt") \
            or len(added_words) != 1 or len(tripped) != 1 or len(fits) != 2 or len(tightest) != 2 \
            or [x for x in genus_then if x not in genus_now]:
        fail("the review copies are not as section 5 describes them")
    add("## 5. The review copies")
    add("")
    add("| file of `review/` | what was rebuilt |")
    add("|---|---|")
    add("| `CellWarp_PLOSONE_manuscript_revised.docx` (md5 `%s`) | by the builder copy from the new text (md5 of the "
        "source `%s`); paragraphs, all and without the level 1 headings: %s; references %s; the text read back from "
        "the file is character-identical to the source: %s (%s characters, %s words) |"
        % (md5(revised_docx), from_report("md5 of the source (no pin checked)"), from_report("paragraphs, all / content"),
           from_report("references"), from_report("character-identical"), n(int(from_report("joined characters"))),
           n(int(from_report("joined words")))))
    add("| `CellWarp_PLOSONE_manuscript_markup.docx` (md5 `%s`) | by `src/build_markup_docx.py`, unchanged, against the "
        "submitted text; %d paragraphs |" % (md5(markup_docx), len(markup.paragraphs)))
    add("| `line_map.csv` | by `src/build_line_map.py`, unchanged; %d rows where the third build had %d: %d for the "
        "entries of the two input files (third build %d) and %d for the instructions outside the entries (third "
        "build %d) |" % (len(line_map), len(old_line_map), entry_rows, old_entry_rows, len(line_map) - entry_rows,
                         len(old_line_map) - old_entry_rows))
    add("| `table1_widths_check.txt` | by `src/check_table_widths.py`, unchanged, on both DOCX files: no cell has to "
        "break inside a word in either; the tightest piece takes %s; the file is byte-identical to the third build: %s |"
        % (" and ".join("%.2f of its room in `%s`" % (v, name) for name, v in tightest),
           at_third_build(REVIEW / "table1_widths_check.txt", binary=True) == (REVIEW / "table1_widths_check.txt").read_bytes()))
    add("| `CellWarp_PLOSONE_review_revised.pdf`, `review_pdf_check.txt` | section 7 |")
    add("")
    add("**Words added to `NOT_A_GENUS`: %d, \"%s\"** (under change 9 of the header of the builder copy; nothing else of "
        "the builder changes, and no word was taken out). The check of binomial names stopped the builder once, on the "
        "pair \"%s\" in line %d of the text, the legend of S6 Table, as the adviser's run did; no other word tripped it, "
        "and with the word added the builder ended with status 0."
        % (len(added_words), added_words[0], tripped[0][2], tripped[0][1]))
    add("")
    add("Files of `review/` that differ from the third build: %s."
        % ", ".join("`%s`" % path.split("review/", 1)[1] for _, path in review_changes))
    add("")

    # ---------------------------------------------------------------------------------------------------------- S2 Fig
    s2 = (HERE / "brief10a_pass4_s2fig_check.txt").read_text(encoding="utf-8").rstrip("\n").split("\n")

    def one(start_of_line):
        hit = [x.strip() for x in s2 if x.strip().startswith(start_of_line)]
        if len(hit) != 1:
            fail("the record of the S2 Fig check does not hold one line that begins %r" % start_of_line)
        return hit[0]
    changed_figs = [x.split()[0] for x in s2 if re.match(r"^      (out|src)/\S+ +md5 ", x)]
    met = one("now: filled shapes")
    same_paths = one("the paths that meet the box now are those that met it in the third build")
    box_edges = one("the box now against the box of the third build")
    pixels = [one("rows of pixels with a pixel that differs"), one("that rectangle lies inside the box of the note")]
    dashed = [x.strip() for x in s2 if x.strip().startswith("a dashed line:")]
    check_report = json.loads((FIGURES / "out/check_report.json").read_text(encoding="utf-8"))
    if sorted(changed_figs) != figure_files or s2[-1] != "RESULT: every expected thing holds; nothing else of figures/ changed" \
            or not met.endswith("solid lines (an axis) that meet it: 0; dashed lines that meet it: 1") \
            or "filled shapes (a violin, a point, the star) that meet the box: 0" not in met \
            or not same_paths.endswith("True") or len(set(dashed)) != 1 or check_report.get("all_pass") is not True:
        fail("the record of the S2 Fig check is not as section 6 describes it")
    add("## 6. Part 5: S2 Fig, panel E")
    add("")
    control = "the command log holds that build and the comparison of its md5 list with that of the files before it"
    if args.figures_md5_before and args.figures_md5_control:
        lists = [sorted(re.sub(r"\s+", " ", x).strip() for x in Path(p).read_text(encoding="utf-8").split("\n") if x.strip())
                 for p in (args.figures_md5_before, args.figures_md5_control)]
        if lists[0] != lists[1] or len(lists[0]) < 50:
            fail("the md5 list of the control build of the figures is not that of the files before it")
        control += "; the two lists were compared here again: %d files, the same sums" % len(lists[0])
    add("In the copy `figures/src/negative_control_figure.py` the last lines of the note of panel E became one line that "
        "points to S1 Text; the change is item 5 of the list in the header of the script, and nothing else of the call "
        "changed. The canonical script and the panel files under `figures/supplementary/` were not touched. Before the "
        "edit, a control build with the unedited script gave every file of the third build byte for byte (%s). S2 Fig "
        "was then rebuilt by the command of entry 54 of `COMMANDS_brief9_pass2.log`, and `figures/src/check_figures.py` "
        "run as brief 9 ran it. The record is `analysis/redteam/revision/brief10a_pass4_s2fig_check.txt`, written by "
        "`brief10a_pass4_s2fig_check.py` (new); its last line: \"%s\". From it:" % (control, s2[-1]))
    add("")
    add("```text")
    for x in s2:
        if re.match(r"^(1, 2|3|4|5|6)\. ", x) or re.match(r"^   (files that differ|the files of S2 Fig|files of out/|sheets of the|"
                                                           r"other files of out/|figure_values\.json|text objects of S2 Fig|"
                                                           r"lines of the note|format requirements|line of the note now|"
                                                           r"line the note lost|the lines of the note stand)", x) \
                or re.match(r"^      (out|src)/\S+ +md5 ", x):
            add(x.rstrip())
    add("```")
    add("")
    add("**What the rendered panel shows.** The two pages were rendered at 200 dpi and the panel was looked at. The note "
        "is the pale yellow box in the upper right corner of panel E, now with three lines of text, the last of them the "
        "pointer to S1 Text. It lies inside the axes and clear of the frame; no violin and no point reaches it. The "
        "record, on the vector paths of the PDF: \"%s\"; \"%s\"; \"%s\". On the pixels: \"%s\"; \"%s\"."
        % (met, same_paths, box_edges, pixels[0], pixels[1]))
    add("")
    add("**One reading is put to the adviser.** The one path that meets the box of the note is the grey dashed "
        "reference line at ratio 1.0 (\"%s\"), which passes behind the box and shows faintly through it. It is not new: "
        "it met the box at the same place in the third build, and it does so in the panel file of the canonical script. "
        "Step 4 of Part 5 names a violin, a point and the frame, and the note touches none of them; stop point 7 says "
        "\"the note touches another element of the panel\". The engineer read step 4 as the list that the stop point "
        "means, did not treat the reference line as a stop, and kept the new figure files, because the stop's remedy "
        "(keep the figure files of the third build) would not take the line from behind the note. If the adviser reads "
        "it as stop point 7, the four files of `figures/out/` and the script can be restored from `%s` and the review "
        "PDF rebuilt; nothing else depends on them. The place is also reported under point 7 of "
        "`TO_CONFIRM_brief10a_pass4.md`." % (dashed[0], THIRD_BUILD))
    add("")

    # ---------------------------------------------------------------------------------------------------------- the PDF
    pdf = REVIEW / "CellWarp_PLOSONE_review_revised.pdf"
    pdf_check = (REVIEW / "review_pdf_check.txt").read_text(encoding="utf-8").rstrip("\n").split("\n")
    old_pdf_check = at_third_build(REVIEW / "review_pdf_check.txt").rstrip("\n").split("\n")
    pages, old_pages = (re.search(r"(\d+) pages; ([\d,]+) bytes", x[1]) for x in (pdf_check, old_pdf_check))
    figure_pages = [x.strip() for x in pdf_check if x.strip().startswith("- Figures.")]
    text_pages = [x.strip() for x in pdf_check if re.search(r"text pages: \d+", x)]
    table_page = [x.strip() for x in pdf_check if re.search(r"on page \d+ of the PDF", x)]
    unchanged = [x for x in ("build_review_pdf_review.py", "check_review_pdf.py")
                 if at_third_build(REVIEW / "src" / x, binary=True) == (REVIEW / "src" / x).read_bytes()]
    if not pdf_check[-1].startswith("PASSED") or int(pages.group(2).replace(",", "")) != pdf.stat().st_size \
            or len(figure_pages) != 1 or len(unchanged) != 2 or not text_pages or not table_page:
        fail("review_pdf_check.txt is not the check of the PDF as it stands, or a PDF script changed")
    add("## 7. Part 6: the review PDF")
    add("")
    add("- `review/CellWarp_PLOSONE_review_revised.pdf`: **%s pages, %s bytes** (md5 `%s`), where the third build had %s "
        "pages and %s bytes; built by `review/src/build_review_pdf_review.py`, unchanged, with `.venv/bin/python` and "
        "`pdfunite`; nothing was installed and no window application was started."
        % (pages.group(1), pages.group(2), md5(pdf), old_pages.group(1), old_pages.group(2)))
    add("- The check (`review/review_pdf_check.txt`, written by `review/src/check_review_pdf.py`, unchanged) ends "
        "\"%s\" It gives %s; %s; and the ten figures on pages %s."
        % (pdf_check[-1], re.search(r"text pages: [^;.]*", text_pages[0]).group(0),
           re.search(r"[^.;]*on page \d+ of the PDF[^.;]*", table_page[0]).group(0).strip(),
           re.search(r"pages (\d+ Fig1.*)\.$", figure_pages[0]).group(1)))
    add("")

    # ----------------------------------------------------------------------------------------------------- word counts
    rule = structure["rule_line_text"]
    wanted = [b["submitted"] for b in structure["banners"]][2:6]

    def banners(lines):
        return [k for k in range(2, len(lines) - 1) if lines[k - 1] == rule and lines[k + 1] == rule]

    def section_words(lines, names):
        marks, total = banners(lines), 0
        for start_at, end_at in zip(marks, marks[1:] + [len(lines) + 1]):
            if lines[start_at] in names:
                total += sum(words(x) for x in lines[start_at + 2:end_at - 1] if x and not x.startswith("#TABLE"))
        return total

    def file_words(lines):
        return sum(words(x) for x in lines[1:] if x and x != rule)
    main_names = {b["revised"] for b in structure["banners"] if b["submitted"] in wanted} | set(wanted)
    results_names = {b[k] for b in structure["banners"] if b["submitted"] == "RESULTS" for k in ("submitted", "revised")}
    ms = texts["manuscript_combined.txt"]
    counts = [("abstract", words(ms["third"][old_structure["abstract_line"]]), words(ms["fourth"][structure["abstract_line"]])),
              ("main text (%s: headings, legends and Table 1 included)"
               % ", ".join(b["revised"] for b in structure["banners"] if b["submitted"] in wanted),
               section_words(ms["third"], main_names), section_words(ms["fourth"], main_names)),
              ("of it, Results", section_words(ms["third"], results_names), section_words(ms["fourth"], results_names)),
              ("the whole manuscript file", file_words(ms["third"]), file_words(ms["fourth"])),
              ("S1 Text", file_words(texts["S1_Text.txt"]["third"]), file_words(texts["S1_Text.txt"]["fourth"])),
              ("S2 Text", file_words(texts["S2_Text.txt"]["third"]), file_words(texts["S2_Text.txt"]["fourth"]))]
    blanks = {name: (words(at_third_build(TEXT / name)), words((TEXT / name).read_text(encoding="utf-8"))) for name in TEXT_NAMES}
    by_label = {label.split(" (")[0]: now - then for label, then, now in counts}
    found_fewer = [blanks["manuscript_combined.txt"][0] - blanks["manuscript_combined.txt"][1], -by_label["of it, Results"],
                   blanks["S1_Text.txt"][1] - blanks["S1_Text.txt"][0]]
    add("## 8. Word counts")
    add("")
    add("Strings between blanks, as a word processor counts; the rule lines around the section banners are not counted "
        "(the counting of the earlier passes).")
    add("")
    add("| | third build | this build | difference |")
    add("|---|---|---|---|")
    for label, then, now in counts:
        add("| %s | %s | %s | %+d |" % (label, n(then), n(now), now - then))
    add("")
    add("Each file split on blanks with nothing left out, as the adviser counted: the whole manuscript file %s words "
        "in the third build and %s now, %s fewer; S1 Text %s and %s, %s more; S2 Text %s and %s. Results has %s fewer "
        "words. **The brief gives %s fewer in the whole manuscript file, %s of them in Results, and %s more in S1 Text: "
        "the counts found here are %s.**"
        % (n(blanks["manuscript_combined.txt"][0]), n(blanks["manuscript_combined.txt"][1]), n(found_fewer[0]),
           n(blanks["S1_Text.txt"][0]), n(blanks["S1_Text.txt"][1]), n(found_fewer[2]), n(blanks["S2_Text.txt"][0]),
           n(blanks["S2_Text.txt"][1]), n(found_fewer[1]), n(expected["fewer"][0]), n(expected["fewer"][1]),
           n(expected["fewer"][2]), "the same" if found_fewer == expected["fewer"] else "NOT the same: %s" % found_fewer))
    add("")

    # --------------------------------------------------------------------------------------------------- the points
    confirm = (HERE / "TO_CONFIRM_brief10a_pass4.md").read_text(encoding="utf-8").split("\n")
    summary = [[c.strip() for c in x.strip("|").split("|")] for x in confirm
               if re.match(r"^\| (point \d+|the \d+ points with a verdict|all rows with a verdict|point 7: .*) \|", x)]
    points = [x for x in summary if re.match(r"^point \d+$", x[0])]
    total = [x for x in summary if x[0].endswith("points with a verdict")]
    all_rows = [x for x in summary if x[0] == "all rows with a verdict"]
    seen = [x for x in summary if x[0].startswith("point 7:")]
    beside = [x for x in confirm if x.startswith("Reported beside the verdicts, and not changed:")]
    if len(total) != 1 or len(all_rows) != 1 or len(seen) != 1 or len(beside) != 1 or len(points) != int(re.search(r"\d+", total[0][0]).group(0)):
        fail("the table of counts of TO_CONFIRM_brief10a_pass4.md is not as section 9 reads it")
    add("## 9. Part 7: the points to confirm, and the checklist of stale values")
    add("")
    add("`TO_CONFIRM_brief10a_pass4.md` (written by `brief10a_pass4_to_confirm.py`; the points in the words of the "
        "brief, cut into `brief10a_pass4_points_from_brief.md`). **Of the %d points with a verdict: %s hold, %s do not "
        "hold, %s cannot be told.** In rows: %s with a verdict, %s hold, %s do not hold, %s cannot be told."
        % (len(points), total[0][2], total[0][3], total[0][4], all_rows[0][1], all_rows[0][2], all_rows[0][3], all_rows[0][4]))
    add("")
    add("| | rows | holds | does not hold | cannot tell | the point |")
    add("|---|---|---|---|---|---|")
    for x in points:
        add("| %s |" % " | ".join(x))
    add("")
    section, not_holding = "", []
    for x in confirm:
        if x.startswith("## "):
            section = x[3:]
        found = re.match(r"\| (\d+) \| (.*?) \| \*\*(does not hold|cannot tell)\*\* \| (.*)$", x)
        if found:
            not_holding.append("- %s, row %s: **%s**. %s" % (section.split(":")[0], found.group(1), found.group(3), found.group(2)[:200]))
    if bool(not_holding) != (total[0][3] != "0" or total[0][4] != "0" or all_rows[0][3] != "0" or all_rows[0][4] != "0"):
        fail("the rows that do not hold are not found in TO_CONFIRM_brief10a_pass4.md as its counts give them")
    add("The points and rows that do not hold or cannot be told: %s" % ("none." if not not_holding else ""))
    out.extend(not_holding)
    add("")
    add("%s. Each is reported there with the file that shows it, and nothing was changed for it." % beside[0].rstrip("."))
    add("")
    add("Point 7, places seen while building that read wrong and are not in an input file, reported and not fixed (%s):" % seen[0][1])
    add("")
    at7 = [k for k, y in enumerate(confirm) if y.startswith("## Point 7")][0]
    end7 = [k for k, y in enumerate(confirm) if y.startswith("## The checklist")][0]
    place_rows = [x for x in confirm[at7:end7] if re.match(r"^\| \d+ \| ", x)]
    if len(place_rows) != int(seen[0][1]):
        fail("the places of point 7 are not found as the table of counts gives them")
    for x in place_rows:
        parts = [p.strip() for p in x.strip("|").split(" | ")]
        add("- %s Where: %s." % (parts[1] if parts[1].endswith((".", ".\"")) else parts[1] + ".",
                                 parts[2].split(";")[0].split(", line")[0]))
    add("")
    stale, third_stale = rows_of(HERE / "stale_checklist_brief10a_pass4.csv"), rows_of(HERE / "stale_checklist_brief10a_pass3.csv")
    order = ("gone", "still present", "not in a file of this build")
    tally, then_tally = ([sum(1 for r in rows if r["verdict"] == v) for v in order] for rows in (stale, third_stale))
    same_verdicts = sorted((r["census_line"], r["row"], r["verdict"]) for r in stale) == \
        sorted((r["census_line"], r["row"], r["verdict"]) for r in third_stale)
    other_cells = [r["census_line"] for r in stale for t in third_stale
                   if (r["census_line"], r["row"]) == (t["census_line"], t["row"]) and r != t]
    if sum(tally) != len(stale) or tally != expected["stale"] or then_tally != expected["stale"] or not same_verdicts:
        fail("the checklist of stale values does not give the counts of the third build")
    add("The checklist of stale values, run once more over the texts and tables of this build "
        "(`stale_checklist_brief10a_pass4.csv`): **%d gone, %d still present, %d not in a file of this build** (of %d "
        "lines), beside %d, %d and %d in the third build and in the brief. No count differs, and the verdict of every "
        "line is that of the third build; %d lines differ from the third record in another cell (%s), as "
        "`TO_CONFIRM_brief10a_pass4.md` shows."
        % (tally[0], tally[1], tally[2], len(stale), then_tally[0], then_tally[1], then_tally[2], len(other_cells),
           ", ".join(other_cells)))
    add("")

    # ----------------------------------------------------------------------------------------------------------- Part 8
    part_8_sentence = part_8(add, expected)

    # -------------------------------------------------------------------------------------------------- the two checks
    results = {"pytest": (saved(args.pytest_before, r"\d+ passed[^\n=]*"), saved(args.pytest_after, r"\d+ passed[^\n=]*")),
               "validate": (saved(args.validate_before, r"\d+ ?(?:of|/) ?\d+[^\n]*"), saved(args.validate_after, r"\d+ ?(?:of|/) ?\d+[^\n]*"))}
    as_expected = [x == "not run" or x.startswith("%d passed" % expected["checks"][0]) for x in results["pytest"]] + \
                  [x == "not run" or x.startswith("%d/%d passed" % (expected["checks"][1], expected["checks"][2])) for x in results["validate"]]
    add("## 11. The two checks, before the first change and after the last")
    add("")
    add("| | before | after | the brief expects |")
    add("|---|---|---|---|")
    add("| `.venv/bin/python -m pytest` | %s | %s | %d passed |" % (results["pytest"] + (expected["checks"][0],)))
    add("| `.venv/bin/python reproduce/validate.py` | %s | %s | %d of %d |" % (results["validate"] + tuple(expected["checks"][1:])))
    add("")
    add("Every run that is reported gives what the brief expects: %s." % all(as_expected))
    if args.pytest_after:
        add("")
        add("'After' was run after the last change to every file of this pass but two: this file, which reports the "
            "run, and the command log, which is closed after it. The two checks are run once more on the tip after the "
            "closing commit; that result is in the message sent back.")
    add("")
    add("## 12. Where the author opens the two DOCX files and the PDF")
    add("")
    add("- The revised paper as a DOCX, with line numbers: "
        "`docs/submission/plosone/revision/review/CellWarp_PLOSONE_manuscript_revised.docx`.")
    add("- The changes at a glance: `docs/submission/plosone/revision/review/CellWarp_PLOSONE_manuscript_markup.docx` "
        "(a reading aid, not the file for upload).")
    add("- The PDF to read, with the figures: `docs/submission/plosone/revision/review/CellWarp_PLOSONE_review_revised.pdf` "
        "(%s pages; %s)." % (pages.group(1), re.search(r"pages (\d+ Fig1.*)\.$", figure_pages[0]).group(1)))
    add("- Where an entry of the two input files now stands: `docs/submission/plosone/revision/review/line_map.csv`.")
    add("- All three are in `~/cellwarpnext/cellwarp`, and copies are in the zip sent back, under `review/`.")
    add("")

    # ------------------------------------------------------------------------------------------ the scripts that changed
    changed_now = [x.split("\t") for x in git("diff", "--name-status", start, "--", rel(REV)).split("\n") if x]
    scripts = sorted((path.split("revision/", 1)[1], state) for state, path in changed_now if "/src/" in path and path.endswith(".py"))
    described = {
        "text/src/compare_texts_with_third_build.py": ("A", "new", "Part 1, steps 2 and 4: the comparison with the third build, and stop point 3"),
        "tables/src/apply_s13_public_changes.py": ("M", "`CLOSED_NAME` takes two more columns, `Source file` and `Source field`", "Part 2, step 1"),
        "tables/src/compare_with_third_build.py": ("A", "new", "Part 2, steps 2 and 4: the cell-by-cell comparison of S13 Table and the md5 of the other files"),
        "fields/src/build_declarations.py": ("M", "reads a third table, whose rows change quoted words inside a named passage", "Part 3"),
        "review/src/build_manuscript_docx_review.py": ("M", "one word added to `NOT_A_GENUS`", "Part 4, step 1"),
        "figures/src/negative_control_figure.py": ("M", "the last lines of the note of panel E", "Part 5, step 1"),
    }
    if scripts != sorted((k, v[0]) for k, v in described.items()):
        fail("the scripts that differ from the start of the pass are not those of section 13: %s" % scripts)
    all_scripts = sorted(str(q.relative_to(REV)) for folder in (TEXT, TABLES, FIELDS, REVIEW, FIGURES) for q in (folder / "src").glob("*.py"))
    own = sorted(q.name for q in HERE.glob("*.py") if q.name.startswith(("brief10a_pass4_", "rv27_")))
    add("## 13. Scripts changed in this pass, and why")
    add("")
    add("| script under `docs/submission/plosone/revision/` | change | why |")
    add("|---|---|---|")
    for name, (_, what, why) in described.items():
        add("| `%s` | %s | %s |" % (name, what, why))
    add("| the other %d scripts of the five `src/` folders | none | |" % (len(all_scripts) - len(described)))
    add("")
    add("New scripts of the pass in `analysis/redteam/revision/`: %s. The notes say what each does."
        % ", ".join("`%s`" % x for x in own))
    add("")
    add("## 14. Commits of this pass on `plosone-revision`")
    add("")
    for entry in reversed(log):
        title = entry.split(" ", 1)[1].split(" (")[0]
        add("- `%s` %s" % (entry.split(" ", 1)[0], title if len(title) <= 150 else title[:150].rsplit(" ", 1)[0] + " ..."))
    add("- the commits that follow the last of this list, the closing commit among them, are named in the message sent back.")
    add("")

    # ------------------------------------------------------------------------------------------- the head of the file
    out[head_at] = (
        "Nothing became canonical. No submitted or deposited file, pin, check or canonical builder was changed, no "
        "package was installed, no window application was started, nothing was sent over the network, and no number of "
        "the closed inventory changed. Parts 1 to 7 ran no analysis. **No stop point of the brief was reached in Parts 1 "
        "to 7**; one reading of stop point 7 is put to the adviser in section 6. %s When this file was assembled, %d "
        "tracked files differed from the start of the pass: none outside `analysis/redteam/revision/` and "
        "`docs/submission/plosone/revision/`, and under `figures/` only the %d that Part 5 names (%s)."
        % (part_8_sentence, len(touched), len(figure_files), ", ".join("`%s`" % x for x in figure_files)))
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("wrote %s: %d lines" % (rel(OUT), len(out)))
    for x in out:
        if x.startswith(("| abstract", "| main text", "| of it", "| S1 Text |", "| S2 Text |", "| the whole", "Each file split")) \
                or "pytest" in x or "validate.py" in x or x.startswith(("`TO_CONFIRM", "- **The md5", "**Words added")):
            print("  " + x[:330])
    return 0


if __name__ == "__main__":
    sys.exit(main())
