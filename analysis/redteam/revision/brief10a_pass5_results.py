#!/usr/bin/env python3
"""
brief10a_pass5_results.py -- assembles RESULTS_brief10a_pass5.md from the records of the fifth pass of brief 10A.

Paper PONE-D-26-42571, major revision, 2026-12-13. Every number of the results file is read here from a file that a
script of the pass wrote (the logs of the texts, the comparisons with the fourth build, the record of the S13
changes, the report of the declarations, the record of Part 4 and the stored edit, the record of the S1 Fig check,
the report of the builder copy, the check of the Table 1 widths, the check of the review PDF, the two DOCX files,
line_map.csv, the checklist of stale values and TO_CONFIRM_brief10a_pass5.md), counted from the text files, or read
from the repository at the fourth build (FOURTH_BUILD). What the brief expects (the table of the input files, the
md5 of the new texts, the lines that may differ, the counts of entries and of rows, the differences in words, the
results of the two checks, the wording of stop point 7) is read from the brief itself, which must be at BRIEF; none
of it is typed here. The two checks of S13 Table are run again and their last lines quoted. The sentences are fixed
text of this script; a sentence that names a count or a state is written only after the script has found that count
or state, and where it does not find it the script stops. No analysis is run.

The results of pytest and of reproduce/validate.py are read from four files of saved output, named on the command
line (they are outside the repository); a file that is not given is reported as not run.

Two more files may be named, the md5 lists of the files of figures/ before Part 5 and after its control build (also
outside the repository); when both are given they are compared here again.

Usage:  .venv/bin/python -I -B analysis/redteam/revision/brief10a_pass5_results.py \\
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
OUT = HERE / "RESULTS_brief10a_pass5.md"
BRIEF = Path.home() / "Downloads/ENGINEER_BRIEF_10A_PASS5.md"
FOURTH_BUILD = "c13e86f"
PLAN_SUBJECT = "Revision plan: brief 10A, amendment 4"
TEXT_NAMES = ("manuscript_combined.txt", "S1_Text.txt", "S2_Text.txt")
FIG5_COPY = FIGURES / "src/make_figure7.py"
PART4_RECORD = HERE / "brief10a_pass5_part4_check.txt"
PART4_PATCH = HERE / "brief10a_pass5_part4_make_figure7.patch"
S1FIG_RECORD = HERE / "brief10a_pass5_s1fig_check.txt"
CONFIRM = HERE / "TO_CONFIRM_brief10a_pass5.md"


def fail(message):
    sys.exit("brief10a_pass5_results: STOPPED: " + message)


def rel(path):
    return str(Path(path).relative_to(REPO))


def git(*args):
    return subprocess.run(["git"] + list(args), capture_output=True, text=True, cwd=str(REPO)).stdout


def at_fourth_build(path, binary=False):
    done = subprocess.run(["git", "show", "%s:%s" % (FOURTH_BUILD, rel(path))], capture_output=True, cwd=str(REPO))
    if done.returncode != 0:
        fail("cannot read %s at %s" % (path, FOURTH_BUILD))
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


def ints(text):
    return [int(v.replace(",", "")) for v in re.findall(r"\d[\d,]*", text)]


def listed(items):
    items = [str(x) for x in items]
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1] if items else ""


def saved(path, pattern):
    if not path:
        return "not run"
    found = re.findall(pattern, Path(path).read_text(encoding="utf-8", errors="replace"))
    return found[-1].strip().replace(" | ", "; ") if found else "RESULT LINE NOT FOUND in the saved output"


def one(lines, start, what):
    """The one line of a record that begins with the given words."""
    hit = [x.strip() for x in lines if x.strip().startswith(start)]
    if len(hit) != 1:
        fail("%s does not hold exactly one line that begins %r (it holds %d)" % (what, start, len(hit)))
    return hit[0]


def from_brief():
    """What the brief expects, read from the brief."""
    if not BRIEF.is_file():
        fail("the brief is not at ~/Downloads/%s" % BRIEF.name)
    text = BRIEF.read_text(encoding="utf-8")
    table = re.findall(r"^\| `[^`]+_issue5\.\w+` \| `([^`]+)` \| ([\d,]+) \| `([0-9a-f]{64})` \|$", text, re.M)
    sums = dict((name, (int(lines), md)) for name, lines, md in
                re.findall(r"`(manuscript_combined\.txt|S1_Text\.txt)`: (\d+) lines, md5 `([0-9a-f]{32})`", text))
    same = dict(re.findall(r"`(S2_Text\.txt|reference_map\.csv)` is byte-identical to the fourth build \(md5 `([0-9a-f]{32})`\)", text))
    in_main = re.search(r"`manuscript_combined\.txt`: [^\n]*? in the (\d+) lines ([0-9, and]+?), and in no other\.", text)
    in_s1 = re.search(r"`S1_Text\.txt`: [^\n]*? in the (\d+) lines ([0-9, and]+?), and in no other\.", text)
    entries = re.search(r"Expected: (\d+) entries for the manuscript \(main file (\d+), captions (\d+)\), (\d+) passed, (\d+) failed", text)
    supp = re.search(r"S1 Text (\d+) entries \([^)]*\); S2 Text (\d+); (\d+) references; (\d+) square brackets", text)
    text_checks = re.search(r"the (\d+) checks of `check_revised_texts\.py` as in the fourth build, with (\d+) failed", text)
    s13 = re.search(r"Expected: (\d+) of (\d+) rows applied\. On the first sheet, (\d+) cells differ", text)
    issue = re.search(r"the (\d+) rows of the fourth issue, unchanged, and (\d+) new rows at the end", text)
    status = re.search(r"Status of the (\d+) entries added in revision is (\d+) \"Post hoc\", (\d+) \"Post hoc in part\" and (\d+) dashes", text)
    more = re.search(r"finds (\d+) more words in the whole manuscript file, ([\d,]+) in all, and (\d+) more in S1 Text, ([\d,]+) in "
                     r"all; the abstract stays at (\d+)", text)
    checks = re.search(r"expect (\d+) passed and (\d+) of (\d+)", text)
    stale = re.search(r"beside those of the fourth build \((\d+), (\d+) and (\d+)\)", text)
    label = re.search(r"the text of the annotation, `\"([^`]+)\"`, becomes `\"([^`]+)\"`", text)
    stop7 = re.search(r"^7\. (Part 4: [^\n]+)$", text, re.M)
    step3 = re.search(r"^3\. (Show that only that comment changed: [^\n]+)$", text, re.M)
    passages = re.search(r"differs from the fourth build in those (\w+) passages and in nothing else", text)
    counted = {"five": 5}
    if len(table) != 3 or len(sums) != 2 or len(same) != 2 or not (in_main and in_s1 and entries and supp and text_checks and s13
                                                                  and issue and status and more and checks and stale and label
                                                                  and stop7 and step3 and passages) \
            or passages.group(1) not in counted:
        fail("the brief does not hold what this script reads from it")
    lines = {"manuscript_combined.txt": ints(in_main.group(2)), "S1_Text.txt": ints(in_s1.group(2)), "S2_Text.txt": []}
    if len(lines["manuscript_combined.txt"]) != int(in_main.group(1)) or len(lines["S1_Text.txt"]) != int(in_s1.group(1)):
        fail("the brief does not name as many lines as it counts")
    return {"inputs": dict((name, (int(size.replace(",", "")), sha)) for name, size, sha in table),
            "sums": sums, "same": same, "lines": lines,
            "entries": [int(x) for x in entries.groups()], "supp": [int(x) for x in supp.groups()],
            "text_checks": [int(x) for x in text_checks.groups()],
            "s13": [int(x) for x in s13.groups()], "issue": [int(x) for x in issue.groups()],
            "status": [int(x) for x in status.groups()],
            "more": [int(x.replace(",", "")) for x in more.groups()], "checks": [int(x) for x in checks.groups()],
            "stale": [int(x) for x in stale.groups()], "label": label.groups(), "stop7": stop7.group(1), "step3": step3.group(1),
            "passages": counted[passages.group(1)], "sha256": hashlib.sha256(BRIEF.read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser()
    for name in ("pytest-before", "validate-before", "pytest-after", "validate-after", "figures-md5-before", "figures-md5-control"):
        parser.add_argument("--" + name)
    args = parser.parse_args()
    expected = from_brief()
    out = []
    add = out.append

    # ------------------------------------------------------------------------------------------ the state of the pass
    subjects = git("log", "--format=%h %s", "%s..HEAD" % FOURTH_BUILD).strip().split("\n")
    plan_at = [k for k, x in enumerate(subjects) if x.split(" ", 1)[1] == PLAN_SUBJECT]
    if len(plan_at) != 1 or plan_at[0] != len(subjects) - 1:
        fail("the commit of the plan amendment is not the first commit after the fourth build")
    log = subjects                                                  # the commits of the pass, the newest first
    plan_commit, inputs_commit = log[-1].split(" ", 1)[0], log[-2].split(" ", 1)[0]
    start = git("log", "-1", "--format=%h", plan_commit + "^").strip()
    if start != FOURTH_BUILD:
        fail("the pass did not start on the fourth build")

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

    add("# RESULTS_brief10a_pass5.md")
    add("")
    add("Paper PONE-D-26-42571, major revision. Engineer brief 10A, fifth pass: the source of the basal-ganglia atlas, "
        "the exact p-values, and the corrections of 13 December. 2026-12-13. Assembled by "
        "`analysis/redteam/revision/brief10a_pass5_results.py` from the records of the build; the numbers are read, "
        "not typed, and what the brief expects is read from the brief (sha256 `%s`). The fourth build is the state of "
        "commit `%s`, the tip on which the pass started." % (expected["sha256"], FOURTH_BUILD))
    add("")
    head_at = len(out)
    add("")
    add("")

    # ------------------------------------------------------------------------------------------------------- the texts
    main_log = json.loads((TEXT / "apply_main_text.entries.json").read_text(encoding="utf-8"))
    supp_log = json.loads((TEXT / "apply_supporting_text.entries.json").read_text(encoding="utf-8"))
    structure = json.loads((TEXT / "manuscript_structure.json").read_text(encoding="utf-8"))
    old_structure = json.loads(at_fourth_build(TEXT / "manuscript_structure.json"))
    old_main_log = json.loads(at_fourth_build(TEXT / "apply_main_text.entries.json"))
    texts = {}
    for name in TEXT_NAMES:
        texts[name] = {"then": lines_of_text(at_fourth_build(TEXT / name)),
                       "now": lines_of_text((TEXT / name).read_text(encoding="utf-8"))}
    m_entries = [e for e in main_log["entries"] if e["key"].startswith("M")]
    c_entries = [e for e in main_log["entries"] if e["key"].startswith("C")]
    s1_entries = [e for e in supp_log["entries"] if e["file"] == "S1_Text.txt"]
    s2_entries = [e for e in supp_log["entries"] if e["file"] == "S2_Text.txt"]
    for group in (m_entries, c_entries, s1_entries, s2_entries):
        if any(e["result"] != "pass" for e in group):
            fail("an entry is not marked as applied")
    if [len(m_entries) + len(c_entries), len(m_entries), len(c_entries), len(m_entries) + len(c_entries), 0] != expected["entries"] \
            or [len(s1_entries), len(s2_entries)] != expected["supp"][:2]:
        fail("the numbers of entries are not those that the brief expects")
    text_scripts = ("apply_main_text.py", "apply_supporting_text.py", "check_revised_texts.py")
    if any(at_fourth_build(TEXT / "src" / x, binary=True) != (TEXT / "src" / x).read_bytes() for x in text_scripts):
        fail("one of the three text scripts differs from the fourth build")

    def kinds(entries):
        count = {}
        for e in entries:
            count[e["kind"]] = count.get(e["kind"], 0) + 1
        return ", ".join("%d %s" % (v, k) for k, v in count.items())

    add("## 1. The three texts: entries applied, and the lines that differ from the fourth build")
    add("")
    add("| file of the build | entries | applied | failed | strings | lines | md5 | byte-identical to the fourth build |")
    add("|---|---|---|---|---|---|---|---|")
    for label, entries, name in (("`text/manuscript_combined.txt`, main text", m_entries, "manuscript_combined.txt"),
                                 ("the same file, supporting captions", c_entries, None),
                                 ("`text/S1_Text.txt`", s1_entries, "S1_Text.txt"),
                                 ("`text/S2_Text.txt`", s2_entries, "S2_Text.txt")):
        strings = sum(e.get("strings", 0) for e in entries)
        if name:
            same = at_fourth_build(TEXT / name, binary=True) == (TEXT / name).read_bytes()
            add("| %s | %d (%s) | %d | 0 | %d | %d | `%s` | %s |"
                % (label, len(entries), kinds(entries), len(entries), strings, len(texts[name]["now"]) - 1,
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
            or "%d entries, %d passed, 0 failed" % ((len(m_entries) + len(c_entries),) * 2) not in result_line[0] \
            or "%d in the revised list" % expected["supp"][2] not in refs_line[0]:
        fail("the logs of the two text scripts are not as section 1 quotes them")
    add("- **No string failed.** `apply_main_text.py`: %s; %s; %s. `apply_supporting_text.py`: %s; %s. None of the "
        "three scripts was changed (each is byte-identical to the fourth build). The numbers of entries are those "
        "that the brief expects (%d for the manuscript, %d of the main file and %d captions; S1 Text %d; S2 Text %d)."
        % (result_line[0].split(". Revised file")[0].replace("RESULT: ", ""), counted[0], counted[1], s_lines[0], s_lines[1],
           expected["entries"][0], expected["entries"][1], expected["entries"][2], expected["supp"][0], expected["supp"][1]))
    rule_now, rule_then = len(main_log["caption_rule_hits"]), len(old_main_log["caption_rule_hits"])
    add("- The rule on the phrase in supporting captions applies in %d place, where it applied in %d. %s."
        % (rule_now, rule_then, refs_line[0].capitalize().rstrip(".")))
    for name in ("manuscript_combined.txt", "S1_Text.txt"):
        if (len(texts[name]["now"]) - 1, md5(TEXT / name)) != expected["sums"][name]:
            fail("%s does not have the lines and the md5 that the brief gives" % name)
    s2_same = at_fourth_build(TEXT / "S2_Text.txt", binary=True) == (TEXT / "S2_Text.txt").read_bytes()
    if not s2_same or md5(TEXT / "S2_Text.txt") != expected["same"]["S2_Text.txt"]:
        fail("S2_Text.txt is not byte-identical to the fourth build, or does not have the md5 that the brief gives")
    add("- **The md5 of the new `manuscript_combined.txt` is `%s` and that of the new `S1_Text.txt` is `%s`: each is the "
        "md5 that the brief gives for the text the adviser expects.** `S2_Text.txt` is byte-identical to the fourth "
        "build (md5 `%s`, the md5 that the brief gives)."
        % (md5(TEXT / "manuscript_combined.txt"), md5(TEXT / "S1_Text.txt"), md5(TEXT / "S2_Text.txt")))

    # the lines that differ, worked out here again from the two builds and held against the record and the brief
    record = (TEXT / "fourth_build_comparison.txt").read_text(encoding="utf-8").split("\n")
    record_checks = [x for x in record if re.match(r"^\d+ checks, \d+ failed\.$", x)]
    if len(record_checks) != 1 or not record_checks[0].endswith(" 0 failed."):
        fail("the comparison of the texts with the fourth build has a failed check")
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
        then, now = texts[name]["then"], texts[name]["now"]
        if len(then) != len(now):
            fail("%s does not have the number of lines of the fourth build" % name)
        differ[name] = [k for k in range(1, len(now)) if then[k] != now[k]]
        if differ[name] != expected["lines"][name]:
            fail("the lines of %s that differ from the fourth build are not those the brief names" % name)
        rows = per_line.get(name, [])
        if [int(r[0]) for r in rows] != differ[name] \
                or any((words(then[int(r[0])]), words(now[int(r[0])])) != (int(r[1]), int(r[2])) for r in rows):
            fail("the record of the comparison does not give the lines of %s that differ, with their words" % name)
    add("- Against the fourth build (`text/fourth_build_comparison.txt`, written by "
        "`text/src/compare_texts_with_fourth_build.py`, which is new: %s): `manuscript_combined.txt` differs in %d of its "
        "%d lines and `S1_Text.txt` in %d of its %d, **the lines that the brief names and no other**; each of these "
        "lines stands in the revised lines of exactly one entry of the apply records, and the entries with such a line "
        "are those that the two input files list as changed since the fourth issue. No line was added or taken out: "
        "each file has the number of lines of the fourth build. Worked out here again from the two builds:"
        % (record_checks[0].rstrip("."), len(differ["manuscript_combined.txt"]),
           len(texts["manuscript_combined.txt"]["now"]) - 1, len(differ["S1_Text.txt"]), len(texts["S1_Text.txt"]["now"]) - 1))
    add("")
    add("| file | line | words in the fourth build | words now | words gone | words new | the entry that gives the line (its kind; its line in the input file) |")
    add("|---|---|---|---|---|---|---|")
    for name in ("manuscript_combined.txt", "S1_Text.txt"):
        for line, was, now, gone, new, key, kind, input_line, source, heading in per_line[name]:
            add("| `%s` | %s | %s | %s | %s | %s | %s (%s; line %s of `%s`): %s |"
                % (name, line, was, now, gone, new, key, kind, input_line, source, heading.replace("|", "/")[:110]))
    add("")
    add("  The record also holds, for each line, the words of the fourth build that are gone and the words that are new, "
        "the items of the two lists of changed entries with the lines of each, and the unified diff of the two files.")
    main_checks, checks_at = [], [k for k, x in enumerate(main_text_log) if x.startswith("CHECKS OF THE RESULT")][0]
    for x in main_text_log[checks_at + 1:]:
        if not x.strip():
            break
        main_checks.append(x.strip())
    check_log = (TEXT / "check_revised_texts.log").read_text(encoding="utf-8").strip().split("\n")
    fourth_check_log = at_fourth_build(TEXT / "check_revised_texts.log").strip().split("\n")
    now_checks, then_checks = (int(re.match(r"(\d+) checks", x[-1]).group(1)) for x in (check_log, fourth_check_log))
    brackets = [x.strip() for x in check_log if "no square bracket that an entry brought in is left" in x]
    if not main_checks or any(not x.startswith("pass: ") for x in main_checks) or not check_log[-1].endswith(" 0 failed.") \
            or now_checks != then_checks or [now_checks, 0] != expected["text_checks"] \
            or any(not x.strip().startswith("pass") for x in check_log[:-1] if x.strip().startswith(("pass", "FAIL", "fail"))) \
            or len(brackets) != 3:
        fail("the checks of the text scripts are not as section 1 describes them")
    add("- The checks of the main-text script: %d, none failed. The second reading (`text/src/check_revised_texts.py`, "
        "unchanged): %s The fourth build had %d checks, the same ones. Square brackets that are not citations: %s."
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
    if refmap != at_fourth_build(TEXT / "reference_map.csv", binary=True) or md5(refmap) != expected["same"]["reference_map.csv"]:
        fail("the reference map is not that of the fourth build, or does not have the md5 that the brief gives")
    add("## 2. The reference map")
    add("")
    add("`text/reference_map.csv` is **byte-identical to the fourth build** (md5 `%s`, the md5 that the brief gives; %d "
        "rows). No citation moves." % (md5(refmap), len(rows_of(TEXT / "reference_map.csv"))))
    add("")

    # --------------------------------------------------------------------------------------------------- S13 Table
    applied = rows_of(TABLES / "src/s13_public_changes_applied.csv")
    changes = rows_of(INPUTS / "S13_PUBLIC_CHANGES.csv")
    old_changes = rows_of_text(at_fourth_build(INPUTS / "S13_PUBLIC_CHANGES.csv"))
    if len(changes) != len(applied) or [(r["number"], r["column"]) for r in changes] != [(r["number"], r["column"]) for r in applied]:
        fail("the record of the S13 changes does not have a row for each row of the changes file, in its order")
    new_rows = changes[len(old_changes):]
    if changes[:len(old_changes)] != old_changes or [len(old_changes), len(new_rows)] != expected["issue"] \
            or [len(applied), len(changes)] != expected["s13"][:2]:
        fail("the changes file is not the fourth issue with the new rows of the brief at its end")
    cells = rows_of(TABLES / "S13_Table_fourth_build_cells.csv")
    sheets = []
    for c in cells:
        if c["sheet"] not in sheets:
            sheets.append(c["sheet"])
    sheet1, sheet2 = [c for c in cells if c["sheet"] == sheets[0]], [c for c in cells if c["sheet"] != sheets[0]]
    comparison = {r["file"]: r for r in rows_of(TABLES / "fourth_build_comparison.csv")}
    in_folder = {name: row for name, row in comparison.items() if "/" not in name}
    in_src = {name: row for name, row in comparison.items() if "/" in name}
    for name, row in comparison.items():
        then = subprocess.run(["git", "show", "%s:%s" % (FOURTH_BUILD, rel(TABLES / name))], capture_output=True, cwd=str(REPO))
        if row["md5_now"] != md5(TABLES / name) or row["md5_fourth_build"] != (md5(then.stdout) if then.returncode == 0 else ""):
            fail("tables/fourth_build_comparison.csv is not that of the files as they stand (%s)" % name)
    differing = [name for name, row in in_folder.items() if row["byte_identical"] != "yes"]
    if sorted((c["row"], c["column"]) for c in sheet1) != sorted((r["number"], r["column"]) for r in new_rows) \
            or len(sheet1) != expected["s13"][2] or len(sheet2) != 1 or len(sheets) != 2 or differing != ["S13_Table.xlsx"]:
        fail("S13 Table or another file of tables/ differs from the fourth build in a way section 3 does not describe")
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
    other_status = [k for k in status if k not in ("Post hoc", "Post hoc in part")]
    if empty or len(other_status) != 1 or [len(added), status.get("Post hoc"), status.get("Post hoc in part"),
                                           status[other_status[0]]] != expected["status"]:
        fail("a cell of Status or Figure/Table is empty, or the Status counts are not those that the brief gives")
    s13_scripts = ("apply_s13_public_changes.py", "build_S13.py", "s13_compare_numeric.py", "s13_public_check.py")
    if any(at_fourth_build(TABLES / "src" / x, binary=True) != (TABLES / "src" / x).read_bytes() for x in s13_scripts):
        fail("a script of S13 Table differs from the fourth build")
    values_same = at_fourth_build(TABLES / "table_values.json", binary=True) == (TABLES / "table_values.json").read_bytes()
    if not values_same or comparison["table_values.json"]["byte_identical"] != "yes":
        fail("tables/table_values.json is not byte-identical to the fourth build")
    by_column = {}
    for c in sheet1:
        by_column.setdefault(c["column"], []).append(c["row"])
    add("## 3. S13 Table, and the other tables")
    add("")
    add("- Rows applied: `inputs/S13_PUBLIC_CHANGES.csv` has %d rows, the %d of the fourth issue unchanged and %d new "
        "at the end; every row was checked before any was applied, and **all %d applied as stated** (%d of %d, as the "
        "brief expects). `tables/src/apply_s13_public_changes.py` and `build_S13.py` are unchanged."
        % (len(changes), len(old_changes), len(new_rows), len(applied), len(applied), len(changes)))
    add("- The cells that differ from the workbook of the fourth build, cell by cell "
        "(`tables/S13_Table_fourth_build_cells.csv`, written by `tables/src/compare_with_fourth_build.py`, which is "
        "new): on the first sheet **%d cells and no other** of its %d rows and %d columns, %s; on the second sheet %d "
        "line, the caption, and nothing else: the title and the footnote items are the same."
        % (len(sheet1), len(table) - 1, len(header),
           " and ".join("the `%s` of %s" % (k, listed(v)) for k, v in sorted(by_column.items(), reverse=True)), len(sheet2)))
    add("")
    add("| sheet | row | column | words of the fourth build that are gone | words that are new |")
    add("|---|---|---|---|---|")
    for c in sheet1 + sheet2:
        add("| %s | %s | %s | %s | %s |" % ("first" if c["sheet"] == sheets[0] else "second", c["row"], c["column"] or "(the caption)",
                                           c["words_gone"].replace("|", "/") or "(none: %s)"
                                           % ("the cell was empty" if not c["cell_in_the_fourth_build"] else "every word stays"),
                                           c["words_new"].replace("|", "/")))
    add("")
    add("- The numeric check against the closed inventory (`s13_compare_numeric.py`, exit %d): %s" % checks["s13_compare_numeric.py"])
    add("- The wording check (`s13_public_check.py`, exit %d): %s" % checks["s13_public_check.py"])
    add("- Status of the %d entries added in revision: %s, as the brief gives them. No cell of Status or Figure/Table is empty."
        % (len(added), "; ".join("%s %d" % (k, v) for k, v in sorted(status.items()))))
    add("- The workbook: md5 `%s` (fourth build `%s`). `tables/table_values.json` is byte-identical to the fourth build "
        "(md5 `%s`), and nothing in it had to change; the record says of it: \"%s\"."
        % (comparison["S13_Table.xlsx"]["md5_now"], comparison["S13_Table.xlsx"]["md5_fourth_build"],
           comparison["table_values.json"]["md5_now"], comparison["table_values.json"]["what"]))
    add("")
    then_files = sorted(x.split("/")[-1] for x in git("ls-tree", "--name-only", FOURTH_BUILD, rel(TABLES) + "/").split("\n")
                        if x and "." in x.split("/")[-1])
    now_files = sorted(q.name for q in TABLES.iterdir() if q.is_file())
    new_files = [x for x in now_files if x not in then_files]
    if sorted(in_folder) != then_files or [x for x in then_files if x not in now_files] \
            or new_files != ["S13_Table_fourth_build_cells.csv", "fourth_build_comparison.csv"]:
        fail("the files of tables/ are not those of the fourth build with the two records of the comparison")
    add("Every other file that stood in `tables/` in the fourth build, %d files, is byte-identical to it "
        "(`tables/fourth_build_comparison.csv`, md5 before and after); the folder holds the %d files of the fourth build "
        "and two new ones, the two records of this comparison (%s):"
        % (len(in_folder) - len(differing), len(then_files), listed("`%s`" % x for x in new_files)))
    add("")
    add("| file | md5 in the fourth build | md5 now |")
    add("|---|---|---|")
    for name, row in in_folder.items():
        if row["byte_identical"] == "yes":
            add("| `%s` | `%s` | `%s` |" % (name, row["md5_fourth_build"], row["md5_now"]))
    add("")
    add("Of the %d files of `tables/src/`, %d are byte-identical to the fourth build; the others: %s."
        % (len(in_src), sum(1 for r in in_src.values() if r["byte_identical"] == "yes"),
           "; ".join("`%s` (%s)" % (name.split("/", 1)[1], row["what"].split(";")[0].split(":")[0] if not row["md5_fourth_build"]
                                    else row["what"].split(";")[0])
                     for name, row in in_src.items() if row["byte_identical"] != "yes")))
    add("")

    # ------------------------------------------------------------------------------------------------ the declarations
    report = (FIELDS / "declarations_report.txt").read_text(encoding="utf-8").rstrip("\n").split("\n")
    decl = FIELDS / "declarations_revised.txt"
    diff = [x for x in git("diff", "--no-color", "-U0", FOURTH_BUILD, "--", rel(decl)).split("\n") if x]
    hunks = [x for x in diff if x.startswith("@@")]
    body = [x for x in diff if x.startswith(("@@", "+", "-")) and not x.startswith(("+++", "---"))]
    plus, minus = (sum(1 for x in body if x.startswith(sign)) for sign in ("+", "-"))
    fifth = [x for x in report if "of the table of the fifth pass" in x]
    field_changes = sorted(x.split("\t") for x in git("diff", "--name-status", FOURTH_BUILD, "--", rel(FIELDS)).split("\n") if x)
    abstract_same = at_fourth_build(FIELDS / "ABSTRACT.txt", binary=True) == (FIELDS / "ABSTRACT.txt").read_bytes()
    abstract_words = [words(x) for x in (FIELDS / "ABSTRACT.txt").read_text(encoding="utf-8").split("\n") if words(x) > 50]
    if len(hunks) != len(fifth) or len(fifth) != expected["passages"] or any(not x.startswith("applied") for x in fifth) \
            or any(x.startswith("NOT APPLIED") for x in report) or not abstract_same or abstract_words != [expected["more"][4]]:
        fail("the declarations are not as section 4 describes them")
    section_6 = [x for x in body if re.match(r"^[-+].*SECTION 6", x)]
    then_decl, now_decl = at_fourth_build(decl).split("\n"), decl.read_text(encoding="utf-8").split("\n")
    marks_then, marks_now = ([k for k, x in enumerate(t) if x.startswith("SECTION ")] for t in (then_decl, now_decl))

    def section(lines, marks, number):
        at = [k for k in marks if lines[k].startswith("SECTION %d " % number)]
        if len(at) != 1:
            fail("section %d of the declarations is not found once" % number)
        later = [k for k in marks if k > at[0]]
        return lines[at[0]:later[0] if later else len(lines)]
    if section(then_decl, marks_then, 6) != section(now_decl, marks_now, 6) or section_6:
        fail("section 6 of the declarations differs from the fourth build")
    add("## 4. The declarations")
    add("")
    add("`fields/src/build_declarations.py` reads the table of Part 3 of the brief after the other three (cut by a logged "
        "command into `fields/src/da_entries_from_brief_pass5.md`); the four new ways of naming a passage, and the rule "
        "on the width at which a passage is wrapped, are named in the header of the script. Rows of the four tables: %d "
        "applied, %d left as the first brief says, 0 not applied; **all %d rows of the fifth pass applied, each passage "
        "and its words found exactly once**. `fields/declarations_revised.txt` (md5 `%s`) differs from the fourth build "
        "in %d places, the %d passages, and in nothing else (%d lines for %d). Section 6 is the same line for line. "
        "Title, short title and abstract are unchanged: `ABSTRACT.txt` is byte-identical and the abstract has %d words. "
        "The diff against the fourth build:"
        % (sum(x.startswith("applied") for x in report), sum(x.startswith("left") for x in report), len(fifth), md5(decl),
           len(hunks), len(fifth), plus, minus, abstract_words[0]))
    add("")
    add("```diff")
    out.extend(body)
    add("```")
    add("")
    add("Files of `fields/` that differ from the fourth build: %s."
        % ", ".join("`%s` (%s)" % (path.split("fields/", 1)[1], "new" if state == "A" else "changed") for state, path in field_changes))
    add("")

    # ---------------------------------------------------------------------------------------------------------- Part 4
    p4 = PART4_RECORD.read_text(encoding="utf-8").rstrip("\n").split("\n")
    facts = one(p4, "So: the copy holds no check of the ceiling", "the record of Part 4")
    docstring = one(p4, "The first statement of the module is a string", "the record of Part 4")
    edit = one(p4, "Lines of the file before:", "the record of Part 4")
    trees = one(p4, "ast.dump of the whole tree, before against after:", "the record of Part 4")
    code = one(p4, "The one place is the docstring:", "the record of Part 4")
    tokens = one(p4, "Tokens before:", "the record of Part 4")
    files_then = one(p4, "Files of the folder in the fourth build:", "the record of Part 4")
    sums = one(p4, "So no tracked record holds a checksum of this script:", "the record of Part 4")
    working = one(p4, "docs/submission/plosone/revision/figures/src/make_figure7.py as it stands is the text before:",
                  "the record of Part 4")
    stop = one(p4, "STOP POINT 7, as the brief words it:", "the record of Part 4")
    body_at = [k for k, x in enumerate(p4) if x.startswith("1. The two facts of step 1")]
    copy_same = at_fourth_build(FIG5_COPY, binary=True) == FIG5_COPY.read_bytes()
    applies = subprocess.run(["git", "apply", "--check", rel(PART4_PATCH)], capture_output=True, cwd=str(REPO)).returncode == 0
    patch = PART4_PATCH.read_text(encoding="utf-8").rstrip("\n").split("\n")
    patch_changes = [x for x in patch if x.startswith(("+", "-")) and not x.startswith(("+++", "---"))]
    if not facts.endswith("True.") or facts.count("True") != 2 or "it is the docstring of the module: True" not in docstring \
            or "NOT the same" not in trees or "the same (" not in code or not sums.endswith("True.") \
            or "byte-identical to the fourth build" not in working or not copy_same or not applies or len(body_at) != 1 \
            or "Every changed line is a line of item 7: True" not in edit or "Files of out/ that differ: 0" not in files_then \
            or rel(FIG5_COPY) in touched or [x[:1] for x in patch_changes] != ["-", "+", "+"]:
        fail("Part 4 is not as section 5 describes it")
    add("## 5. Part 4: the sentence in the header of the copy of the Fig 5 build script (stop point 7 reached)")
    add("")
    add("**Stop point 7 was reached as the brief words it, and was followed: `figures/src/make_figure7.py` is the file of "
        "the fourth build, byte for byte (md5 `%s`), and the sentence of item 7 of its header is not corrected.** The "
        "record is `analysis/redteam/revision/brief10a_pass5_part4_check.txt`, written by `brief10a_pass5_part4_check.py` "
        "(new); the edit is kept beside it as `brief10a_pass5_part4_make_figure7.patch`, which applies to the file as it "
        "stands (`git apply --check`: %s)." % (md5(FIG5_COPY), "yes" if applies else "no"))
    add("")
    add("- The two facts of step 1 hold. \"%s\"" % facts)
    add("- What the header is. \"%s\"" % docstring)
    add("- The edit was made as step 2 words it, one line replaced by two. \"%s\" The diff showed the lines of item 7 "
        "and no other:" % edit)
    add("")
    add("```diff")
    out.extend(patch)
    add("```")
    add("")
    add("- The syntax-tree comparison of step 3. \"%s\" \"%s\" \"%s\"" % (trees, code, tokens))
    add("- No file of the figures changed by it. \"%s\"" % files_then)
    add("- No record holds a checksum of the script. \"%s\"" % sums)
    add("- The working file. \"%s\"" % working)
    add("- The result of the record: \"%s\"" % stop)
    add("")
    add("**The question that is put to the adviser.** The brief, Part 4, step 3: \"%s\" Stop point 7: \"%s\" The header of "
        "this script is not a comment: it is the docstring of the module, and a docstring is a node of the syntax tree. "
        "Any change of a sentence of the header therefore changes `ast.dump` of the tree, in that one node, while every "
        "statement of the code, and every token but that one string, stays the same. Two readings:"
        % (expected["step3"], expected["stop7"]))
    add("")
    add("1. By the letter. The tree differs, so the stop point is reached: the script is restored from `%s` and the "
        "matter reported. This is the state that the pass leaves. Under this reading nothing more is done: the header "
        "keeps the sentence that point 7 of the fourth pass found wrong, item x of amendment 4 of `PLAN.md` is not "
        "carried out, and the zip holds the script of the fourth build." % FOURTH_BUILD)
    add("2. By the purpose of step 3, \"only that comment changed\". The header is the comment that the brief means, and "
        "the test is met by the tree of the code, which is the same, and by the diff, which shows the lines of item 7 "
        "and no other. Under this reading the stored patch is applied to the script and committed, after an amendment "
        "of the plan if the adviser wants one; nothing is rebuilt and nothing else is rerun, because no file of "
        "`figures/out/` depends on the header (none differed while the edit stood) and no record holds a checksum of "
        "the script.")
    add("")
    add("The engineer took reading 1 because the stop point names its own test and its own remedy. A third way was not "
        "taken and is named only so that it is not overlooked: a line that begins with `#` is not in the syntax tree, so "
        "a correction written as such a line would leave `ast.dump` the same, but `git diff` would then show a line "
        "that is not a line of item 7, and the sentence of the header would stay as it is.")
    add("")
    add("The record, from its first section to its end:")
    add("")
    add("```text")
    out.extend(x.rstrip() for x in p4[body_at[0]:])
    add("```")
    add("")

    # ---------------------------------------------------------------------------------------------------------- S1 Fig
    s1 = S1FIG_RECORD.read_text(encoding="utf-8").rstrip("\n").split("\n")
    changed_figs = [x.split()[0] for x in s1 if re.match(r"^      (out|src)/\S+ +md5 ", x)]
    check_report = json.loads((FIGURES / "out/check_report.json").read_text(encoding="utf-8"))
    inside = one(s1, "the label: x", "the record of the S1 Fig check")
    right_of = one(s1, "the dashed line stands at", "the record of the S1 Fig check")
    by_paths = one(s1, "by the paths and the text:", "the record of the S1 Fig check")
    ring = one(s1, "rendered at 600 dpi", "the record of the S1 Fig check")
    first_pixel = one(s1, "the first pixel that is not white", "the record of the S1 Fig check")
    pixels = [one(s1, "pixels that differ:", "the record of the S1 Fig check"),
              one(s1, "that rectangle lies inside the axes of panel E", "the record of the S1 Fig check")]
    audit = one(s1, "3. TEXT AUDIT.", "the record of the S1 Fig check")
    objects = one(s1, "text objects of S1 Fig:", "the record of the S1 Fig check")
    report_line = one(s1, "4. CHECK REPORT.", "the record of the S1 Fig check")
    formats = one(s1, "format requirements of S1 Fig:", "the record of the S1 Fig check")
    values_line = one(s1, "5. VALUES.", "the record of the S1 Fig check")
    layer = [x.strip() for x in s1 if x.strip().startswith(("line that the label lost", "the label '"))]
    label_then, label_now = expected["label"]
    lost = label_then.split("\\n")
    if sorted(changed_figs) != figure_files or s1[-1] != "RESULT: every expected thing holds; nothing else of figures/ changed" \
            or check_report.get("all_pass") is not True or "all_pass: True; failures: []" not in report_line \
            or not by_paths.startswith("by the paths and the text: the label is inside the axes and to the right of the dashed "
                                       "line, and meets no path of the panel and no other text: True") \
            or "of them not white: 0" not in ring or not pixels[1].endswith("True") or "The label lies inside it: True" not in inside \
            or not right_of.endswith("True") or len(layer) != len(lost) + 1 \
            or any("'%s'" % piece not in x for piece, x in zip(lost, layer)) or "'%s'" % label_now not in layer[-1] \
            or any("lines of the text layer that read it: 0 now" not in x for x in layer[:-1]) \
            or "lines of the text layer that read it: 2 now" not in layer[-1] \
            or "places where out/text_audit.json differs from the fourth build: 1" not in audit \
            or at_fourth_build(FIGURES / "figure_values.json", binary=True) != (FIGURES / "figure_values.json").read_bytes():
        fail("the record of the S1 Fig check is not as section 6 describes it")
    add("## 6. Part 5: S1 Fig, panel E")
    add("")
    control = "the command log holds that build and the comparison of its md5 list with that of the files before it"
    if args.figures_md5_before and args.figures_md5_control:
        lists = [sorted(re.sub(r"\s+", " ", x).strip() for x in Path(p).read_text(encoding="utf-8").split("\n") if x.strip())
                 for p in (args.figures_md5_before, args.figures_md5_control)]
        if lists[0] != lists[1] or len(lists[0]) < 50:
            fail("the md5 list of the control build of the figures is not that of the files before it")
        control += "; the two lists were compared here again: %d files, the same sums" % len(lists[0])
    add("In the copy `figures/src/polish_figS7.py`, in `panel_stability()`, the text of the annotation, `\"%s\"`, became "
        "`\"%s\"`; the change is item 7 of the list in the header of the script, and nothing else of the call changed: the "
        "dashed line at 200 stays, and items 4 and 6 of the header are left. The canonical script and the figure files "
        "outside `docs/submission/plosone/revision/figures/` were not touched. Before the edit, a control build of S1 Fig "
        "alone with the unedited script gave every file of `figures/` of the fourth build byte for byte (%s). S1 Fig was "
        "then rebuilt alone, in the form of the command with which the fourth pass rebuilt S2 Fig, and "
        "`figures/src/check_figures.py` run as brief 9 ran it. **Stop point 8 was not reached.** The record is "
        "`analysis/redteam/revision/brief10a_pass5_s1fig_check.txt`, written by `brief10a_pass5_s1fig_check.py` (new); its "
        "last line: \"%s\". From it (the md5 lines of the 23 files of the other figures and the eight entries of the "
        "values of panel E are left to the record):" % (label_then, label_now, control, s1[-1]))
    add("")
    add("```text")
    in_values = False
    for x in s1[2:-2]:
        if re.match(r"^      \w+\.(pdf|png|tif) +md5 in the fourth build ", x):
            continue
        if re.match(r"^\d[\d, ]*\. ", x):
            in_values = x.startswith("5. VALUES.")
        if in_values and x.startswith("      "):
            continue
        add(x.rstrip())
    add("```")
    add("")
    add("**The control build, the files that differ, the text audit and the check report, in short.** Five files of "
        "`figures/` differ from the fourth build: %s. %s; %s. %s; %s. %s."
        % (listed("`%s`" % x for x in figure_files), audit.replace("3. TEXT AUDIT. ", "Text audit: "), objects,
           report_line.replace("4. CHECK REPORT. ", "Check report: "), formats,
           values_line.replace("5. VALUES. ", "Values: ").rstrip(".")))
    add("")
    add("**The text layer of the new `out/S1_Fig.pdf`**, by the record: %s." % "; ".join(x.rstrip(".") for x in layer))
    add("")
    add("**What the rendered panel shows.** The page was rendered and the panel was looked at, beside the panel of the "
        "fourth build. The label is one grey line of text that stands just to the right of the grey dashed line at 200 "
        "cells per type, about half-way between the curve at the top of the panel and the pale band of the cross-atlas "
        "correlations below it. White ground lies all around it. It is inside the axes; the curve with its band and its "
        "points is well above it, the shaded band and the two lines of its label are well below it, and the frame is far "
        "from it. Where the fourth build had two lines of text there is now one, shorter; nothing else of the panel "
        "looks different. The record, on the vector paths and the text of the PDF: \"%s\"; \"%s\"; \"%s\". On the pixels "
        "around the label: \"%s\"; \"%s\". On the pixels of the whole page against the fourth build: \"%s\"; \"%s\"."
        % (inside, right_of, by_paths, ring, first_pixel, pixels[0], pixels[1]))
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
    genus_now, genus_then = not_a_genus(builder.read_text(encoding="utf-8")), not_a_genus(at_fourth_build(builder))
    added_words = [w for w in genus_now if w not in genus_then]
    review_scripts = sorted(q.name for q in (REVIEW / "src").glob("*.py"))
    review_same = [x for x in review_scripts if at_fourth_build(REVIEW / "src" / x, binary=True) == (REVIEW / "src" / x).read_bytes()]
    revised_docx, markup_docx = REVIEW / "CellWarp_PLOSONE_manuscript_revised.docx", REVIEW / "CellWarp_PLOSONE_manuscript_markup.docx"
    markup = Document(str(markup_docx))
    line_map, old_line_map = rows_of(REVIEW / "line_map.csv"), rows_of_text(at_fourth_build(REVIEW / "line_map.csv"))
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
    review_changes = sorted(x.split("\t") for x in git("diff", "--name-status", FOURTH_BUILD, "--", rel(REVIEW)).split("\n") if x)
    if from_report("character-identical") != "True" or from_report("md5 of the source (no pin checked)") != md5(TEXT / "manuscript_combined.txt") \
            or added_words or [x for x in genus_then if x not in genus_now] or len(fits) != 2 or len(tightest) != 2 \
            or review_same != review_scripts:
        fail("the review copies are not as section 7 describes them")
    add("## 7. Part 6: the review copies")
    add("")
    add("| file of `review/` | what was rebuilt |")
    add("|---|---|")
    add("| `CellWarp_PLOSONE_manuscript_revised.docx` (md5 `%s`) | by the builder copy, unchanged, from the new text (md5 "
        "of the source `%s`); paragraphs, all and without the level 1 headings: %s; references %s; the text read back from "
        "the file is character-identical to the source: %s (%s characters, %s words) |"
        % (md5(revised_docx), from_report("md5 of the source (no pin checked)"), from_report("paragraphs, all / content"),
           from_report("references"), from_report("character-identical"), n(int(from_report("joined characters"))),
           n(int(from_report("joined words")))))
    add("| `CellWarp_PLOSONE_manuscript_markup.docx` (md5 `%s`) | by `src/build_markup_docx.py`, unchanged, against the "
        "submitted text; %d paragraphs |" % (md5(markup_docx), len(markup.paragraphs)))
    add("| `line_map.csv` | by `src/build_line_map.py`, unchanged; %d rows where the fourth build had %d: %d for the "
        "entries of the two input files (fourth build %d) and %d for the instructions outside the entries (fourth "
        "build %d) |" % (len(line_map), len(old_line_map), entry_rows, old_entry_rows, len(line_map) - entry_rows,
                         len(old_line_map) - old_entry_rows))
    add("| `table1_widths_check.txt` | by `src/check_table_widths.py`, unchanged, on both DOCX files: no cell has to "
        "break inside a word in either; the tightest piece takes %s; the file is byte-identical to the fourth build: %s |"
        % (" and ".join("%.2f of its room in `%s`" % (v, name) for name, v in tightest),
           at_fourth_build(REVIEW / "table1_widths_check.txt", binary=True) == (REVIEW / "table1_widths_check.txt").read_bytes()))
    add("| `CellWarp_PLOSONE_review_revised.pdf`, `review_pdf_check.txt` | section 8 |")
    add("")
    add("**Words added to `NOT_A_GENUS`: none.** No word of the new text tripped the check of binomial names, as in the "
        "adviser's run; the builder ended with status 0 at its first run, and the list has the %d words of the fourth "
        "build. None of the %d scripts of `review/src/` was changed: each is byte-identical to the fourth build."
        % (len(genus_now), len(review_scripts)))
    add("")
    add("Files of `review/` that differ from the fourth build: %s."
        % ", ".join("`%s`" % path.split("review/", 1)[1] for _, path in review_changes))
    add("")

    # ---------------------------------------------------------------------------------------------------------- the PDF
    pdf = REVIEW / "CellWarp_PLOSONE_review_revised.pdf"
    pdf_check = (REVIEW / "review_pdf_check.txt").read_text(encoding="utf-8").rstrip("\n").split("\n")
    old_pdf_check = at_fourth_build(REVIEW / "review_pdf_check.txt").rstrip("\n").split("\n")
    pages, old_pages = (re.search(r"(\d+) pages; ([\d,]+) bytes", x[1]) for x in (pdf_check, old_pdf_check))
    figure_pages = [x.strip() for x in pdf_check if x.strip().startswith("- Figures.")]
    text_pages = [x.strip() for x in pdf_check if re.search(r"text pages: \d+", x)]
    table_page = [x.strip() for x in pdf_check if re.search(r"on page \d+ of the PDF", x)]
    s1_page = [re.search(r"in the PDF on page (\d+)", x).group(1) for x in pdf_check if x.strip().startswith("S1_Fig.pdf")]
    if not pdf_check[-1].startswith("PASSED") or int(pages.group(2).replace(",", "")) != pdf.stat().st_size \
            or len(figure_pages) != 1 or not text_pages or not table_page or len(s1_page) != 1:
        fail("review_pdf_check.txt is not the check of the PDF as it stands")
    add("## 8. Part 7: the review PDF")
    add("")
    add("- `review/CellWarp_PLOSONE_review_revised.pdf`: **%s pages, %s bytes** (md5 `%s`), where the fourth build had %s "
        "pages and %s bytes; built by `review/src/build_review_pdf_review.py`, unchanged, with `.venv/bin/python` and "
        "`pdfunite`; nothing was installed and no window application was started. **S1 Fig, the figure of Part 5, "
        "stands on page %s**; the other nine figure files are those of the fourth build."
        % (pages.group(1), pages.group(2), md5(pdf), old_pages.group(1), old_pages.group(2), s1_page[0]))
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
    ms = texts["manuscript_combined.txt"]
    counts = [("abstract", words(ms["then"][old_structure["abstract_line"]]), words(ms["now"][structure["abstract_line"]])),
              ("main text (%s: headings, legends and Table 1 included)"
               % ", ".join(b["revised"] for b in structure["banners"] if b["submitted"] in wanted),
               section_words(ms["then"], main_names), section_words(ms["now"], main_names)),
              ("the whole manuscript file", file_words(ms["then"]), file_words(ms["now"])),
              ("S1 Text", file_words(texts["S1_Text.txt"]["then"]), file_words(texts["S1_Text.txt"]["now"])),
              ("S2 Text", file_words(texts["S2_Text.txt"]["then"]), file_words(texts["S2_Text.txt"]["now"]))]
    blanks = {name: (words(at_fourth_build(TEXT / name)), words((TEXT / name).read_text(encoding="utf-8"))) for name in TEXT_NAMES}
    found_more = [blanks["manuscript_combined.txt"][1] - blanks["manuscript_combined.txt"][0], blanks["manuscript_combined.txt"][1],
                  blanks["S1_Text.txt"][1] - blanks["S1_Text.txt"][0], blanks["S1_Text.txt"][1], counts[0][2]]
    add("## 9. Word counts")
    add("")
    add("Strings between blanks, as a word processor counts; the rule lines around the section banners are not counted "
        "(the counting of the earlier passes).")
    add("")
    add("| | fourth build | this build | difference |")
    add("|---|---|---|---|")
    for label, then, now in counts:
        add("| %s | %s | %s | %+d |" % (label, n(then), n(now), now - then))
    add("")
    add("Each file split on blanks with nothing left out, as the adviser counted: the whole manuscript file %s words "
        "in the fourth build and %s now, %s more; S1 Text %s and %s, %s more; S2 Text %s and %s; the abstract %s words. "
        "**The brief gives %s more in the whole manuscript file, %s in all, and %s more in S1 Text, %s in all, with the "
        "abstract at %s: the counts found here are %s.**"
        % (n(blanks["manuscript_combined.txt"][0]), n(blanks["manuscript_combined.txt"][1]), n(found_more[0]),
           n(blanks["S1_Text.txt"][0]), n(blanks["S1_Text.txt"][1]), n(found_more[2]), n(blanks["S2_Text.txt"][0]),
           n(blanks["S2_Text.txt"][1]), n(found_more[4]), n(expected["more"][0]), n(expected["more"][1]), n(expected["more"][2]),
           n(expected["more"][3]), n(expected["more"][4]),
           "the same" if found_more == expected["more"] else "NOT the same: %s" % found_more))
    add("")

    # --------------------------------------------------------------------------------------------------- the points
    confirm = CONFIRM.read_text(encoding="utf-8").split("\n")
    summary = [[c.strip() for c in x.strip("|").split("|")] for x in confirm
               if re.match(r"^\| (point \d+|the \d+ points with a verdict|all rows with a verdict|point 19: .*) \|", x)]
    points = [x for x in summary if re.match(r"^point \d+$", x[0])]
    total = [x for x in summary if x[0].endswith("points with a verdict")]
    all_rows = [x for x in summary if x[0] == "all rows with a verdict"]
    seen = [x for x in summary if x[0].startswith("point 19:")]
    if len(total) != 1 or len(all_rows) != 1 or len(seen) != 1 or len(points) != int(re.search(r"\d+", total[0][0]).group(0)):
        fail("the table of counts of TO_CONFIRM_brief10a_pass5.md is not as section 10 reads it")
    add("## 10. Part 8: the points to confirm, and the checklist of stale values")
    add("")
    add("`TO_CONFIRM_brief10a_pass5.md` (written by `brief10a_pass5_to_confirm.py`; the points in the words of the "
        "brief, cut into `brief10a_pass5_points_from_brief.md`). **Of the %d points with a verdict: %s hold, %s do not "
        "hold, %s cannot be told.** In rows: %s with a verdict, %s hold, %s do not hold, %s cannot be told."
        % (len(points), total[0][2], total[0][3], total[0][4], all_rows[0][1], all_rows[0][2], all_rows[0][3], all_rows[0][4]))
    add("")
    add("| | rows | holds | does not hold | cannot tell | the point |")
    add("|---|---|---|---|---|---|")
    for x in points:
        add("| %s |" % " | ".join(x))
    add("")
    # notes of TO_CONFIRM that are quoted beside a row that does not hold, by the words with which each begins
    beside = {("Point 10", "2"): ("- Where the printed", "- The submitted manuscript prints the same range"),
              ("Point 17", "2"): ("- Row 2, further. What follows for the point:",)}
    section_name, section_at, not_holding = "", 0, []
    for k, x in enumerate(confirm):
        if x.startswith("## "):
            section_name, section_at = x[3:], k
        found = re.match(r"\| (\d+) \| (.*?) \| \*\*(does not hold|cannot tell)\*\* \| (.*) \|$", x)
        if found:
            ends = [j for j in range(section_at + 1, len(confirm)) if confirm[j].startswith("## ")]
            notes = confirm[section_at:ends[0] if ends else len(confirm)]
            quoted = []
            for begin in beside.get((section_name.split(":")[0], found.group(1)), ()):
                hit = [y for y in notes if y.startswith(begin)]
                if len(hit) != 1:
                    fail("the note of %s that begins %r is not found once" % (section_name.split(":")[0], begin))
                quoted.append(hit[0][2:].replace("Row %s, further. " % found.group(1), ""))
            not_holding.append("- %s, row %s: **%s**. %s. What the record gives: %s. Shown by: %s.%s"
                               % (section_name.split(":")[0], found.group(1), found.group(3), found.group(2).rstrip("."),
                                  found.group(4).rsplit(" | ", 1)[1].rstrip("."), found.group(4).rsplit(" | ", 1)[0],
                                  " From its notes: %s" % " ".join(quoted) if quoted else ""))
    if len(not_holding) != int(all_rows[0][3]) + int(all_rows[0][4]):
        fail("the rows that do not hold are not found in TO_CONFIRM_brief10a_pass5.md as its counts give them")
    add("The points and rows that do not hold or cannot be told:%s" % (" none." if not not_holding else ""))
    out.extend(not_holding)
    add("")
    add("Each is reported in `TO_CONFIRM_brief10a_pass5.md` with the file that shows it and with what else was found "
        "around it, and nothing was changed for it: the texts, the tables and the figures are those of the input files.")
    add("")
    add("Point 19, places seen while building that read wrong and are not in an input file, reported and not fixed (%s):" % seen[0][1])
    add("")
    at19 = [k for k, y in enumerate(confirm) if y.startswith("## Point 19")][0]
    end19 = [k for k, y in enumerate(confirm) if y.startswith("## The checklist")][0]
    place_rows = [x for x in confirm[at19:end19] if re.match(r"^\| \d+ \| ", x)]
    if len(place_rows) != int(seen[0][1]):
        fail("the places of point 19 are not found as the table of counts gives them")
    for x in place_rows:
        parts = [p.strip() for p in x.strip("|").split(" | ")]
        add("- %s Where: %s." % (parts[1] if parts[1].endswith((".", ".\"")) else parts[1] + ".", parts[2].rstrip(".")))
    add("")
    stale, fourth_stale = rows_of(HERE / "stale_checklist_brief10a_pass5.csv"), rows_of(HERE / "stale_checklist_brief10a_pass4.csv")
    order = ("gone", "still present", "not in a file of this build")
    tally, then_tally = ([sum(1 for r in rows if r["verdict"] == v) for v in order] for rows in (stale, fourth_stale))
    same_verdicts = sorted((r["census_line"], r["row"], r["verdict"]) for r in stale) == \
        sorted((r["census_line"], r["row"], r["verdict"]) for r in fourth_stale)
    other_cells = [(r["census_line"], sorted(k for k in r if r[k] != t.get(k))) for r in stale for t in fourth_stale
                   if (r["census_line"], r["row"]) == (t["census_line"], t["row"]) and r != t]
    columns = sorted({k for _, ks in other_cells for k in ks})
    if sum(tally) != len(stale) or tally != expected["stale"] or then_tally != expected["stale"] or not same_verdicts:
        fail("the checklist of stale values does not give the counts of the fourth build")
    add("The checklist of stale values, run once more over the texts and tables of this build "
        "(`stale_checklist_brief10a_pass5.csv`, written by `brief10a_pass5_stale_checklist.py`, which runs the script "
        "of the first pass unchanged): **%d gone, %d still present, %d not in a file of this build** (of %d lines), "
        "beside %d, %d and %d in the fourth build and in the brief. No count differs, and the verdict of every line is "
        "that of the fourth build; %d lines differ from the fourth record in another cell (the column %s, where the "
        "number of an entry of the input file moved by one), as `TO_CONFIRM_brief10a_pass5.md` shows line by line."
        % (tally[0], tally[1], tally[2], len(stale), then_tally[0], then_tally[1], then_tally[2], len(other_cells),
           listed("`%s`" % c for c in columns)))
    add("")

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
    add("- All three are in `~/cellwarpnext/cellwarp`, and copies are in the zip sent back, under the same path.")
    add("")

    # ------------------------------------------------------------------------------------------ the scripts that changed
    changed_now = [x.split("\t") for x in git("diff", "--name-status", start, "--", rel(REV)).split("\n") if x]
    scripts = sorted((path.split("revision/", 1)[1], state) for state, path in changed_now if "/src/" in path and path.endswith(".py"))
    described = {
        "text/src/compare_texts_with_fourth_build.py": ("A", "new, made from the script of the fourth pass that compared with the third build",
                                                         "Part 1, steps 2 and 4: the comparison with the fourth build, and stop point 3"),
        "tables/src/compare_with_fourth_build.py": ("A", "new, made from the script of the fourth pass that compared with the third build",
                                                     "Part 2, steps 1 and 3: the cell-by-cell comparison of S13 Table and the md5 of the other files"),
        "fields/src/build_declarations.py": ("M", "reads a fourth table; four new ways of naming a passage; a passage is wrapped at the "
                                             "width at which its own lines stood", "Part 3"),
        "figures/src/polish_figS7.py": ("M", "the label of panel E, and item 7 of the header", "Part 5, step 1"),
    }
    if scripts != sorted((k, v[0]) for k, v in described.items()):
        fail("the scripts that differ from the start of the pass are not those of section 13: %s" % scripts)
    all_scripts = sorted(str(q.relative_to(REV)) for folder in (TEXT, TABLES, FIELDS, REVIEW, FIGURES) for q in (folder / "src").glob("*.py"))
    own = sorted(q.name for q in HERE.glob("*.py") if q.name.startswith("brief10a_pass5_"))
    add("## 13. Scripts changed in this pass, and why")
    add("")
    add("| script under `docs/submission/plosone/revision/` | change | why |")
    add("|---|---|---|")
    for name, (_, what, why) in described.items():
        add("| `%s` | %s | %s |" % (name, what, why))
    add("| `figures/src/make_figure7.py` | none: edited in Part 4 and restored from `%s` under stop point 7 | section 5 |" % FOURTH_BUILD)
    add("| the other %d scripts of the five `src/` folders | none | |" % (len(all_scripts) - len(described) - 1))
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
        "package was installed, no window application was started, nothing was sent over the network, no analysis was "
        "run, and no number of the closed inventory changed. **One stop point of the brief was reached, stop point 7 "
        "(Part 4), and it was followed**: the header of the copy of the Fig 5 build script is as the fourth build has "
        "it, and a question on the reading of the stop point is put to the adviser in section 5. **No other stop point "
        "was reached.** Two rows of the points to confirm do not hold (section 10); each is reported and nothing was "
        "changed for it. When this file was assembled, %d tracked files differed from the start of the pass: none "
        "outside `analysis/redteam/revision/` and `docs/submission/plosone/revision/`, and under `figures/` only the %d "
        "that Part 5 names (%s)."
        % (len(touched), len(figure_files), ", ".join("`%s`" % x for x in figure_files)))
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("wrote %s: %d lines" % (rel(OUT), len(out)))
    for x in out:
        if x.startswith(("| abstract", "| main text", "| S1 Text |", "| S2 Text |", "| the whole", "Each file split")) \
                or "pytest" in x or "validate.py" in x or x.startswith(("`TO_CONFIRM", "- **The md5", "**Words added")):
            print("  " + x[:330])
    return 0


if __name__ == "__main__":
    sys.exit(main())
