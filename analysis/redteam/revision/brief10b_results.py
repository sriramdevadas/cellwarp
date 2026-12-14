#!/usr/bin/env python3
"""Brief 10B: assembles analysis/redteam/revision/RESULTS_brief10b.md from the records of the steps.

Usage (clone root):  .venv/bin/python -I -B analysis/redteam/revision/brief10b_results.py SCRATCH

No number of the results file is typed here. Each is read from a tracked record (the tables, the records of
the steps, the files themselves, the history) or, where only the run of a command showed it, from the output
that the log helper kept for that entry of the command log. SCRATCH is the scratch folder of the session: it
holds those outputs (out/<n>.out), the copy of the brief (b10b_brief.md) and the outputs of the gates and of
pytest that three entries wrote there. Every sentence that describes a state is tied to that state by a
check; if one does not hold, the script lists all that do not hold, writes nothing and ends with status 1.
An entry of the log is cited by its number together with words that its command or its output must hold.

It runs two things, both of which write nothing: git (log, show, diff, grep, ls-files) and
docs/submission/plosone/promote_review_copy.py --check.

Since the closing step of brief 10B (2026-12-14, the adviser's rulings on gate 1) the file describes the state
at the closing commit of brief 10B, CLOSE below, and no longer the tip: the history is read up to that commit,
and the five files that the closing step changed (AS_AT_CLOSE) are read as they stood there. Without that the
results file would no longer come out of this script, because the table of checks that it describes has
changed. One sentence of section B2 was corrected in that step, where it is written below, with its date; the
results of the closing step itself are in RESULTS_brief10b_close.md.
"""
import ast
import csv
import hashlib
import io
import json
import re
import subprocess
import sys
import zipfile
from collections import Counter, OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
A = "analysis/redteam/revision"
PLOS = "docs/submission/plosone"
REV = PLOS + "/revision"
START = "b83d580"
OUT = ROOT / A / "RESULTS_brief10b.md"
LOG = A + "/COMMANDS_brief10b.log"
CLOSE = "76d5391"            # the closing commit of brief 10B: the state that the results file describes
# The files that the closing step of brief 10B changed; they are read as they stood at CLOSE.
AS_AT_CLOSE = {A + "/PLAN.md", A + "/brief10b_step4_readings.json", A + "/brief10b_step4_apply.py",
               A + "/validate_checks_after_promotion.csv", "reproduce/validate.py"}
CORRECTED = "2026-12-14"     # the day on which one sentence of section B2 was corrected
problems = []


def need(cond, what):
    if not cond:
        problems.append(what)
    return bool(cond)


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT)] + list(args), capture_output=True, text=True, check=True).stdout


def at_close(path):
    """The bytes of a file as it stood at the closing commit of brief 10B."""
    return subprocess.run(["git", "-C", str(ROOT), "show", CLOSE + ":" + path], capture_output=True, check=True).stdout


def read(path):
    if path in AS_AT_CLOSE:
        return at_close(path).decode("utf-8")
    return (ROOT / path).read_text(encoding="utf-8")


def table(path):
    if path in AS_AT_CLOSE:
        return list(csv.DictReader(io.StringIO(at_close(path).decode("utf-8"), newline="")))
    with open(ROOT / path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def md5(path):
    if path in AS_AT_CLOSE:
        return hashlib.md5(at_close(path)).hexdigest()
    return hashlib.md5((ROOT / path).read_bytes()).hexdigest()


def md5_at(commit, path):
    return hashlib.md5(subprocess.run(["git", "-C", str(ROOT), "show", commit + ":" + path],
                                      capture_output=True, check=True).stdout).hexdigest()


def lines_of(text):
    return len(text.split("\n")) - (1 if text.endswith("\n") else 0)


def numstat(a, b, path):
    out = git("diff", "--numstat", a, b, "--", path).split()
    need(len(out) == 3, "no numstat for %s between %s and %s" % (path, a, b))
    return (out[0], out[1]) if len(out) == 3 else ("?", "?")


def span(nums):
    """[9, 10, 11, 64] -> '9 to 11 and 64'."""
    nums = sorted(int(x) for x in nums)
    runs, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        if j == i:
            runs.append(str(nums[i]))
        elif j == i + 1:
            runs += [str(nums[i]), str(nums[j])]
        else:
            runs.append("%d to %d" % (nums[i], nums[j]))
        i = j + 1
    return runs[0] if len(runs) == 1 else ", ".join(runs[:-1]) + " and " + runs[-1]


def find(pattern, text, what, flags=0):
    m = re.search(pattern, text, flags)
    need(m is not None, "not found in %s: %s" % (what, pattern))
    return m


def thousands(n):
    return "{:,}".format(int(n))


if len(sys.argv) != 2 or not Path(sys.argv[1]).is_dir():
    sys.exit(__doc__)
S = Path(sys.argv[1])

# ---- the command log, by entry ------------------------------------------------------------------------------
log_text = read(LOG)
heads = [(m.start(), int(m.group(1))) for m in re.finditer(r"^\[(\d+) \d\d:\d\d:\d\d\] ", log_text, flags=re.M)]
kept, want = [], 1
for pos, num in heads:
    if num == want:
        kept.append((pos, num))
        want += 1
E = OrderedDict()
for i, (pos, num) in enumerate(kept):
    E[num] = log_text[pos:kept[i + 1][0] if i + 1 < len(kept) else len(log_text)]


def out_of(n):
    p = S / "out" / ("%d.out" % n)
    need(p.is_file(), "no output kept for entry %d" % n)
    return p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""


def entry(n, command=(), output=()):
    """'entry n', after its command and its output were found to hold the given words."""
    need(n in E, "the log has no entry %d" % n)
    for w in command:
        need(w in E.get(n, ""), "entry %d: its command does not hold %r" % (n, w))
    if output:
        o = out_of(n)
        for w in output:
            need(w in o, "entry %d: its output does not hold %r" % (n, w))
    return "entry %d" % n


# ---- the commits --------------------------------------------------------------------------------------------
history = [ln.split("\t") for ln in git("log", "--reverse", "--format=%h%x09%ad%x09%s", "--date=format:%Y-%m-%d %H:%M",
                                        START + ".." + CLOSE).split("\n") if ln]
commits = [c for c in history if re.match(r"Revision (plan: brief 10B|brief 10B, Step \d)", c[2])]
need(len(commits) == 9, "the commits of the brief: %d" % len(commits))
need([c[0] for c in history[:9]] == [c[0] for c in commits], "the nine commits are not the first nine after the start")
need(len(history) - len(commits) in (0, 1), "commits after the start that are not of the steps: %d" % (len(history) - len(commits)))
need(commits[0][2].startswith("Revision plan: brief 10B"), "the first commit is not the plan block")
for k in range(1, 9):
    need(commits[k][2].startswith("Revision brief 10B, Step %d:" % k), "commit %d is not Step %d" % (k, k))
H = {"plan": commits[0][0]}
H.update({k: commits[k][0] for k in range(1, 9)})
need(git("log", "-1", "--format=%h", H["plan"] + "^").strip() == START, "the plan commit does not stand on " + START)
DAY = git("log", "-1", "--format=%ad", "--date=short", H["plan"]).strip()

# ---- Step 0 -------------------------------------------------------------------------------------------------
r0 = read(A + "/brief10b_step0_check.txt")
need("Tip of the clone when the check ran: %s." % START in r0, "Step 0 record: the tip")
need(r0.count("as the brief gives it") == 5, "Step 0 record: the five md5 of item 3")
need("RESULT: Step 0, items 3 and 4, hold." in r0, "Step 0 record: the result line")
m0a = find(r"review files that exist: (\d+) of (\d+); tracked: (\d+) of (\d+)\.", r0, "Step 0 record")
m0b = find(r"review files whose bytes are those of the lookup: (\d+); changed since the lookup: (\d+)\.", r0, "Step 0 record")
m0c = find(r"rows with a canonical file: (\d+); rows marked new: (\d+)\.", r0, "Step 0 record")
changed0 = re.findall(r"^    (\S+) \((\w+), ([^)]+)\)$", r0, flags=re.M)
need(len(changed0) == int(m0b.group(2)), "Step 0 record: the list of changed review files")
need(m0a.group(1) == m0a.group(2) == m0a.group(3) == m0a.group(4), "Step 0 record: a review file is missing or not tracked")
gates0 = (S / "b10b_gates_before.txt").read_text(encoding="utf-8", errors="replace")


def gates(text, what):
    g1 = find(r"(\d+)/(\d+) passed \| (\d+) failed \| (\d+) errors", text, what)
    g2 = find(r"^(\d+) passed in", text, what, re.M)
    g3 = find(r"VERIFY OK: (\d+) / (\d+) pairs match", text, what)
    g4 = len(re.findall(r"^docs/submission/plosone/\S+: OK$", text, flags=re.M))
    need("### RESULT: all four gates ran and passed ###" in text, what + ": the result line")
    need(g1.group(1) == g1.group(2) and g1.group(3) == g1.group(4) == "0", what + ": gate 1")
    need(g3.group(1) == g3.group(2), what + ": gate 3")
    return OrderedDict(checks=g1.group(1), tests=g2.group(1), pairs=g3.group(1), pins=str(g4))


G0 = gates(gates0, "the gates before the first change")
E1 = entry(1, command=["step 0, item 1"], output=["## plosone-revision", START])
status1 = [ln for ln in out_of(1).split("\n") if ln.startswith(("?? ", " M ", "M  ", "A  ", " D "))]
need(len(status1) == 4 and all(ln.startswith("?? analysis/conserved_contribution/") for ln in status1), "entry 1: the state of the clone")
E7 = entry(7, command=["step 0, item 2", "b10b_gates_before.txt"])

# ---- the plan block -----------------------------------------------------------------------------------------
brief = (S / "b10b_brief.md").read_text(encoding="utf-8")
block = [ln[2:] if ln.startswith("> ") else ln[1:] for ln in brief.split("\n") if ln.startswith(">")]
OPEN_DATE = "2026-12 (date of the commit)."
need(len(block) == 3 and block[0].startswith(OPEN_DATE) and block[1] == "", "the block of the brief is not three quoted lines")
plan_lines = read(A + "/PLAN.md").rstrip("\n").split("\n")
dated = [block[0].replace(OPEN_DATE, DAY + ".", 1)] + block[1:]
need(plan_lines[-3:] == dated, "PLAN.md does not end with the block of the brief")
need(plan_lines[-4] == "", "no empty line before the block in PLAN.md")
plan_stat = numstat(START, H["plan"], A + "/PLAN.md")
need(git("show", "--name-only", "--format=", H["plan"]).split() == [A + "/PLAN.md"], "the plan commit changes another file")

# ---- Step 1 -------------------------------------------------------------------------------------------------
pmap = table(PLOS + "/promotion_map.csv")
rec = table(PLOS + "/promotion_record.csv")
need([r["canonical_path"] for r in pmap] == [r["canonical_path"] for r in rec], "map and record do not hold the same rows")
state = []
for mrow, rrow in zip(pmap, rec):
    before = rrow["md5_of_the_canonical_file_before"]
    state.append("new" if before == "new" else "same" if before == rrow["md5"] else "other")
    need(before == "new" or re.fullmatch(r"[0-9a-f]{32}", before), "record: the md5 before of " + rrow["canonical_path"])
    need((before == "new") == (mrow["place"] == "new file, name chosen in brief 10B"), "map and record on a new file: " + rrow["canonical_path"])
kinds = Counter(r["kind"] for r in pmap)
step1 = [(mrow, rrow, st) for mrow, rrow, st in zip(pmap, rec, state) if mrow["kind"] != "summary"]
step1_state = Counter(st for _, _, st in step1)
need(all(mrow["kind"] == "table" for mrow, _, st in step1 if st == "same"), "a file that was already equal is not a table")
need(sum(1 for mrow in pmap if mrow["kind"] == "summary") == 1, "the map does not hold one row of kind summary")
now_equal = sum(1 for rrow in rec if md5(rrow["canonical_path"]) == rrow["md5"])
src_equal = sum(1 for mrow, rrow in zip(pmap, rec) if mrow["source_tracked"] == "yes" and md5(mrow["review_path"]) == rrow["md5"])
untracked = [mrow for mrow in pmap if mrow["source_tracked"] == "no"]
need(all(mrow["kind"] == "vendored basal-ganglia result" for mrow in untracked) and len(untracked) == kinds["vendored basal-ganglia result"],
     "the sources that are not tracked are not exactly the vendored files")
mirror_there = sum(1 for mrow in untracked if (ROOT / mrow["review_path"]).is_file())
mirror_equal = sum(1 for mrow, rrow in zip(pmap, rec) if mrow["source_tracked"] == "no" and (ROOT / mrow["review_path"]).is_file()
                   and md5(mrow["review_path"]) == rrow["md5"])
need(now_equal == len(rec), "a canonical file does not have the md5 of the record")
need(src_equal == sum(1 for mrow in pmap if mrow["source_tracked"] == "yes"), "a tracked source does not have the md5 of the record")
check_run = subprocess.run([sys.executable, "-I", "-B", str(ROOT / PLOS / "promote_review_copy.py"), "--check"], capture_output=True, text=True)
check_line = (check_run.stdout.strip().split("\n") or [""])[-1]
need(check_run.returncode == 0 and check_line.startswith("CHECK OK"), "promote_review_copy.py --check does not pass: " + check_line)
new_names = [mrow["canonical_path"] for mrow in pmap if mrow["place"] == "new file, name chosen in brief 10B"]
pins = dict(reversed(ln.split()) for ln in read("reproduce/MANUSCRIPT_MD5").strip().split("\n"))
texts = [rrow for mrow, rrow in zip(pmap, rec) if mrow["kind"] == "text"]
need(len(pins) == 3 and all(pins.get(rrow["canonical_path"]) == rrow["md5"] for rrow in texts), "reproduce/MANUSCRIPT_MD5 does not hold the md5 of the record")
rb = read(A + "/brief10b_step1_bg_check.txt")
bg_commit = find(r"^  commit (\w+) (\d{4}-\d\d-\d\d)", rb, "the record of the vendored sources", re.M)
need("lines of changes: 0" in rb and "it is no longer at the commit of the lookups (bf562d2)." in rb, "the record of the vendored sources: the repository")
need(rb.count("safety list: equal; repository: tracked, same bytes") == len(untracked), "the record of the vendored sources: a source")
E20 = entry(20, command=["a trial of promote_review_copy.py on an export of the tip"])
E21 = entry(21, command=["the trial again on a fresh export"])
E22 = entry(22, command=["Step 1, item 3: the promotion is run on the clone, then the check"], output=["CHECK OK"])
step1_files = [p for p in git("show", "--name-only", "--format=", H[1]).split("\n") if p]

# ---- Step 2 -------------------------------------------------------------------------------------------------
mirrors = [p for p in git("show", "--name-only", "--format=", H[2]).split("\n") if p]
E26 = entry(26, command=["Step 2: the mirrors of gate 3"], output=["VERIFY OK: 30 / 30 pairs match"])

# ---- Step 3 -------------------------------------------------------------------------------------------------
LOCK = r'^TABLE_1_LOCK_MD5 = "([0-9a-f]{32})"'
T1, T2, T3 = "tests/test_submission_packet_consistency.py", "tests/test_table1_callouts.py", "tests/test_promotion_sync.py"
lock_before = find(LOCK, git("show", START + ":" + T1), T1 + " before", re.M).group(1)
lock_now = find(LOCK, read(T1), T1, re.M).group(1)
s13_row = [rrow for rrow in rec if rrow["canonical_path"].endswith("table_S13_test_inventory.xlsx")]
need(len(s13_row) == 1 and lock_now == s13_row[0]["md5"], "the lock is not the md5 of the promoted S13 Table")
c_before, c_now = git("show", START + ":" + T2), read(T2)
n_rows = [find(r"assert len\(rows\) == (\d+)", t, T2).group(1) for t in (c_before, c_now)]
n_sis = [find(r"assert len\(sis\) == (\d+)", t, T2).group(1) for t in (c_before, c_now)]
n_tab = find(r"assert len\(tables\) == (\d+)", c_now, T2).group(1)
need("assert len(tables)" not in c_before, T2 + " counted tables of the main text before")
re_before = find(r'^CAPTION_RE = re\.compile\(r"(.*)"\)$', c_before, T2, re.M).group(1)
re_now = find(r'^CAPTION_RE = re\.compile\(r"(.*)"\)$', c_now, T2, re.M).group(1)
need("Table \\d+" in re_now and "|Table \\d+|" not in re_before, "CAPTION_RE")
sync_tests = [node.name for node in ast.parse(read(T3)).body if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")]
need(len(sync_tests) == 1 and "promote_review_copy.py" in read(T3), T3 + " is not one test on the check of the promotion")
need(not git("ls-tree", "--name-only", START, "--", T3).strip(), T3 + " was there before the brief")
py_before = (S / "b10b_pytest_step3_before.txt").read_text(encoding="utf-8", errors="replace")
py_after = (S / "b10b_pytest_step3_final.txt").read_text(encoding="utf-8", errors="replace")
pb = find(r"^(\d+) failed, (\d+) passed", py_before, "pytest before Step 3", re.M)
pa = find(r"^(\d+) passed in", py_after, "pytest after Step 3", re.M)
failed_by = Counter(re.sub(r"^FAILED [^:]+::([a-z_0-9]+).*", r"\1", ln) for ln in py_before.split("\n") if ln.startswith("FAILED "))
need(sum(failed_by.values()) == int(pb.group(1)), "pytest before Step 3: the list of failed tests")
E28 = entry(28, command=["Step 3: the tests as they stand after Steps 1 and 2", "b10b_pytest_step3_before.txt"])
E31 = entry(31, command=["pytest again, then the commit of Step 3"])
lookup = read(A + "/PROMOTION_LOOKUP.md")
lk = find(r"^\| run 4 \(vendored basal-ganglia files\) \| (\d+) \| (\d+) \| (\d+) \| (.*) \|$", lookup, "Part D of the lookup", re.M)
lk_by = dict(re.findall(r"(test_[a-z_0-9]+) \((\d+)\)", lk.group(4)))
need(lk.group(1) == str(int(pb.group(1)) + int(pb.group(2))), "the lookup and the run count other numbers of tests")
packet = int(lk_by.get("test_packet_matches_canonical", 0))
need(int(lk.group(3)) - packet == int(pb.group(1)) and "test_packet_matches_canonical" not in failed_by
     and all(str(v) == lk_by.get(k) for k, v in failed_by.items()), "the failures before Step 3 are not those of the lookup less the mirrors")

# ---- Step 4 -------------------------------------------------------------------------------------------------
V = table(A + "/validate_checks_after_promotion.csv")
before_table = table(A + "/promotion_validate_checks.csv")
need(len(V) == len(before_table) and [r["index"] for r in V] == [str(k) for k in range(1, len(V) + 1)], "the table of checks does not hold the checks 1 to n")
by_class = Counter(r["class"] for r in V)
by_done = Counter(r["what_was_done"] for r in V)


def who(r):
    need(r["classed_by"].startswith(("the lookup", "by hand")), "check %s: classed by %r" % (r["index"], r["classed_by"]))
    return "the lookup" if r["classed_by"].startswith("the lookup") else "by hand"


by_class_who = Counter((r["class"], who(r)) for r in V)
idx = lambda cond: [int(r["index"]) for r in V if cond(r)]
in_place = idx(lambda r: r["what_was_done"] == "expected value changed")
elsewhere = idx(lambda r: r["what_was_done"] == "pointed elsewhere, expected value changed")
unsettled = idx(lambda r: r["class"] == "not settled")
not_reported = idx(lambda r: r["class"] == "no longer reported")
changed = in_place + elsewhere
need(set(by_class) == {"stands", "value changed", "no longer reported", "not settled"}, "the classes of the table: %s" % dict(by_class))
need(sorted(changed) == idx(lambda r: r["class"] == "value changed"), "the changed checks are not those of the class value changed")
need(all(r["what_was_done"] == "unchanged" for r in V if r["class"] in ("stands", "no longer reported")), "a standing check was changed")
need(all(r["what_was_done"] == "left as it is (not settled)" for r in V if r["class"] == "not settled"), "a check that is not settled was changed")
need(all(r["the_check_passes"] == "yes" for r in V), "a check of the table does not pass")
for r in V:
    same = (r["expected_before"], r["file_before"], r["field_before"]) == (r["expected_after"], r["file_after"], r["field_after"])
    need(same == (int(r["index"]) not in changed), "check %s: the columns before and after against what was done" % r["index"])
    tol = [re.search(r", tolerance (.*)$", r[c]) for c in ("expected_before", "expected_after")]
    need((tol[0] is None) == (tol[1] is None) and (tol[0] is None or tol[0].group(1) == tol[1].group(1)), "check %s: the tolerance" % r["index"])
    if int(r["index"]) in elsewhere:
        need((r["file_before"], r["field_before"]) != (r["file_after"], r["field_after"]), "check %s is not pointed elsewhere" % r["index"])
    if int(r["index"]) in in_place:
        need((r["file_before"], r["field_before"]) == (r["file_after"], r["field_after"]), "check %s is pointed elsewhere" % r["index"])
OK_PIECES = ("rounds to the printed number", "meets the condition of the check", "a statement", "is True for the value of the file",
             "the file holds", "drawn by the figure", "no number is held against the file", "(y of the points))", "(the cells of the heat map))")
other_digits = []
for r in V:
    pieces = [p for p in r["agreement_of_file_and_paper"].split("; ") if p.strip()]
    for p in pieces:
        if "has other digits than the file" in p:
            other_digits.append(int(r["index"]))
        else:
            need(any(k in p for k in OK_PIECES), "check %s: a piece of the column of agreement is of no known kind: %s" % (r["index"], p[:80]))
    if int(r["index"]) in changed:
        need(pieces and not any("other digits" in p for p in pieces), "check %s was changed although file and paper disagree" % r["index"])
    need(bool(pieces) == (r["class"] in ("stands", "value changed")), "check %s: the column of agreement against its class" % r["index"])
other_digits = sorted(set(other_digits))
need(all(V[k - 1]["class"] == "stands" and who(V[k - 1]) == "the lookup" for k in other_digits), "a check with other digits is not one that the lookup lets stand")
texts_corrected = idx(lambda r: r["reference_text_corrected"] == "yes")
texts_only = idx(lambda r: r["reference_text_corrected"] == "yes" and r["what_was_done"] == "unchanged")
readings = json.loads(read(A + "/brief10b_step4_readings.json"))
beyond_pointers = idx(lambda r: "Not one of the 35 pointers" in r["note"])
pointers_left = idx(lambda r: "not changed" in r["note"] and re.search(r"(?i)pointer", r["note"]))
need(230 not in pointers_left and V[229]["class"] == "not settled" and "Fig 4B" in V[229]["reference_text_after"], "the pointer of check 230")
by_letter = idx(lambda r: r["class"] == "stands" and ("Stands by the letter" in r["note"] or re.match(r"As check 13[789]\b", r["note"])))
need(all("submitted" in V[k - 1]["note"] or re.match(r"As check 13[789]\b", V[k - 1]["note"]) for k in by_letter), "the notes of the checks that stand by the letter")
departs = idx(lambda r: "Departs from the lookup" in r["note"])
s41 = [int(x) for x in find(r"\*\*The 8 checks on the vendored files\*\* \(([\d, ]+)\)", brief, "Step 4.1 of the brief").group(1).split(", ")]
s41_values = re.split(r", | and ", find(r"The expected values become ([\d, and]+), as section C3", brief, "Step 4.1 of the brief").group(1))
need([V[k - 1]["expected_after"].split(", tolerance")[0] for k in s41] == s41_values and all(k in in_place for k in s41),
     "the eight checks of Step 4.1 do not expect the values of the brief")
s42 = [int(x) for x in find(r"\*\*The 7 checks whose result file promotion does not replace\*\* \(([\d, ]+)\)", brief, "Step 4.2 of the brief").group(1).split(", ")]
need(all(k in elsewhere for k in s42), "a check of Step 4.2 is not pointed elsewhere")
need(unsettled == [147, 222, 226, 227, 228, 229, 230], "the checks that are not settled are not those that the recommendation names")
need("12 less 9" in V[163]["note"] and "range" in V[9]["note"] and V[10]["note"].startswith("As check 10"), "the notes of checks 164, 10 and 11")
validate_stat = numstat(START, CLOSE, "reproduce/validate.py")
validate_text = read("reproduce/validate.py")
B14 = REV + "/tables/src/build_layer2_dimension_table.py"
b14_stat = numstat(START, CLOSE, B14)
need("--submitted" in read(B14) and "--submitted" not in git("show", START + ":" + B14), "the builder of S14 Table and --submitted")
s14 = REV + "/tables/S14_Table.csv"
need(md5(s14) == md5_at(START, s14), "S14_Table.csv is not byte for byte as it was")
summary_row = [(mrow, rrow) for mrow, rrow in zip(pmap, rec) if mrow["kind"] == "summary"][0]
s14_checks = idx(lambda r: r["file_after"] == summary_row[0]["canonical_path"])
need(len(s14_checks) > 1 and all(k in in_place or V[k - 1]["class"] == "stands" for k in s14_checks), "the checks that read the summary of S14 Table")
need(md5(summary_row[0]["review_path"]) == md5(summary_row[0]["canonical_path"]) == summary_row[1]["md5"], "the summary of S14 Table")
need(not git("ls-tree", "--name-only", START, "--", summary_row[0]["review_path"]).strip(), "the review summary was there before")
apply_text = read(A + "/brief10b_step4_apply.py")
E97 = entry(97, command=["NOTE (Step 4). Two files of this step are written with the editor"])
E98 = entry(98, command=["Step 4: the script in its mode --report"], output=["1 ERRORS; nothing is written"])
E100 = entry(100, command=["Step 4: nine places added to the readings and one corrected"])
E101 = entry(101, command=["Step 4: the script applied to scratch paths first"])
E103 = entry(103, command=["then the script applied in the clo"])
E104 = entry(104, command=["the script in its mode --check, then reproduce/validate.py"], output=["CHECK OK"])
E106 = entry(106, command=["the count that the last command of entry 105 missed"], output=["232"])
E112 = entry(112, command=["names the two files by their path in the repository"])
E77 = entry(77, command=["Step 4.6: the review builder of S14 Table was changed with the editor"])
E78 = entry(78, command=["Step 4.6: the trial of entry 77 pass"])

# ---- Step 5 -------------------------------------------------------------------------------------------------
r5 = read(A + "/brief10b_step5_gates.txt")
need("commit: " + H[4] in r5 and "tracked files that differ from the commit: none" in r5 and "exit status of the run: 0" in r5, "the record of Step 5")
G5 = OrderedDict(checks=find(r"gate 1, reproduce/validate\.py: exit status 0; (\d+)/(\d+) passed \| 0 failed \| 0 errors", r5, "Step 5 record").group(1),
                 tests=find(r"gate 2, pytest -q: exit status 0; (\d+) passed", r5, "Step 5 record").group(1),
                 pairs=find(r"VERIFY OK: (\d+) / (\d+) pairs match", r5, "Step 5 record").group(1),
                 pins=find(r"gate 4, md5sum -c reproduce/MANUSCRIPT_MD5: exit status 0; (\d+) of (\d+) OK", r5, "Step 5 record").group(1))
need("### RESULT: all four gates ran and passed ###" in r5, "the record of Step 5: the result line")
need(G5["checks"] == str(len(V)) and G5["tests"] == pa.group(1), "the record of Step 5 against the table and pytest")
need(git("show", "--name-only", "--format=", H[5]).split() == [A + "/brief10b_step5_gates.py", A + "/brief10b_step5_gates.txt"], "the commit of Step 5 holds other files")
E114 = entry(114, command=["Step 5: the four gates at " + H[4]], output=["run-gates.sh all: exit status 0"])

# ---- Step 6 -------------------------------------------------------------------------------------------------
r6 = read(A + "/brief10b_step6_docx_check.txt")
p6 = find(r"^parts equal: (\d+) of (\d+)$", r6, "Step 6 record", re.M)
d6 = find(r"^word/document\.xml: ([\d,]+) bytes and md5 ([0-9a-f]{32}) in the review DOCX \(the brief gives ([0-9a-f]{32}) and ([\d,]+) bytes: yes\)", r6, "Step 6 record", re.M)
need("the document part of the clean DOCX is that of the review DOCX: EQUAL" in r6 and p6.group(1) == p6.group(2) and d6.group(2) == d6.group(3), "the record of Step 6")
BUILDER = PLOS + "/build_manuscript_docx.py"
REVIEW_BUILDER = REV + "/review/src/build_manuscript_docx_review.py"
builder_before = git("show", H[5] + ":" + BUILDER)
builder_last = git("log", "-1", "--format=%h %ad", "--date=short", H[5], "--", BUILDER).split()
need(builder_last[0] in read(BUILDER) and H[5] in read(BUILDER), "the header of the entry point does not name the commits")
rb_stat = numstat(START, CLOSE, REVIEW_BUILDER)
ignore_stat = numstat(START, CLOSE, ".gitignore")
need(PLOS + "/upload/" in read(".gitignore").split("\n"), ".gitignore does not hold the upload folder")
need(not git("ls-files", "--", PLOS + "/upload").strip(), "a file of the upload folder is tracked")
with zipfile.ZipFile(ROOT / PLOS / "upload" / "CellWarp_PLOSONE_manuscript.docx") as z1, \
        zipfile.ZipFile(ROOT / REV / "review" / "CellWarp_PLOSONE_manuscript_revised.docx") as z2:
    clean_doc, review_doc = z1.read("word/document.xml"), z2.read("word/document.xml")
    clean_parts = z1.namelist()
need(clean_doc == review_doc and hashlib.md5(clean_doc).hexdigest() == d6.group(2), "the document part of the clean DOCX of the upload folder")
E126 = entry(126, command=["Step 6.4: the build through the entry point"])
E130 = entry(130, command=["Step 6: the entry point tried on a copy"])
E128 = entry(128, command=["revision/text/src/apply_main_text.py, which reads the canonical builder with ast"])
named = sorted(p for p in git("grep", "-l", "-F", "build_manuscript_docx.py", "--", ".", ":!analysis/redteam", ":!" + REV).split("\n") if p)
named_new = [BUILDER, PLOS + "/build_upload_set.py", PLOS + "/upload_manifest.csv"]
need(all(p in named for p in named_new), "the files of this brief that name the builder")
named_old = [p for p in named if p not in named_new]
need(all(git("diff", "--numstat", START, CLOSE, "--", p).strip() == "" for p in named_old if p != ".gitignore"), "a document that names the builder was changed")
REPORT = REV + "/review/build_manuscript_docx_review.report.txt"
home = str(Path.home())
report_lines = [k for k, ln in enumerate(read(REPORT).split("\n"), 1) if home in ln]
need(git("diff", "--numstat", START, CLOSE, "--", REPORT).strip() == "", "the report of the review builder was changed")
DIFF = REV + "/review/src/build_manuscript_docx_review.diff"
need((ROOT / DIFF).is_file() and git("diff", "--numstat", START, CLOSE, "--", DIFF).strip() == "", "the tracked diff of the review builder")

# ---- Step 7 -------------------------------------------------------------------------------------------------
r7 = read(A + "/brief10b_step7_markup_check.txt")
MARKUP = REV + "/review/src/build_markup_docx.py"
mk_stat = numstat(START, CLOSE, MARKUP)
m7 = OrderedDict()
m7["parts"] = find(r"tracked_changes\.docx \(not tracked\); (\d+) parts", r7, "Step 7 record").group(1)
m7["first"] = "first paragraph: the line of Step 7.2, word for word: yes; neither struck nor underlined: yes" in r7
m7["paras"] = find(r"^paragraphs after it: (\d+) of the body and (\d+) of table cells$", r7, "Step 7 record", re.M).groups()
m7["runs"] = find(r"^runs: (\d+) unchanged, (\d+) struck through and red, (\d+) underlined and blue, (\d+) of any other kind$", r7, "Step 7 record", re.M).groups()
m7["words"] = find(r"^words: (\d+) unchanged, (\d+) struck, (\d+) added$", r7, "Step 7 record", re.M).groups()
m7["c1"] = find(r"character for character: (\d+)\n.*the title and the legend of a caption: (\d+)\n\s+table cells equal, character for character: (\d+); Table 1 counts as added: yes", r7, "Step 7 record").groups()
m7["sub"] = find(r"manuscript as submitted: (\d+) lines, of them (\d+) lines of text \((\d+) up to the heading of the reference list, (\d+) references, (\d+) from the next heading on\), ([\d,]+) words", r7, "Step 7 record").groups()
m7["c2"] = find(r"the whole text, in order: NOT EQUAL; the first ([\d,]+) words agree, and the first difference falls in line (\d+) of the submitted text, which is in the reference list: yes", r7, "Step 7 record").groups()
m7["up"] = find(r"the text up to the heading of the reference list, in order: EQUAL \(([\d,]+) words\)", r7, "Step 7 record").group(1)
m7["after"] = find(r"the text from the next heading on, in order: EQUAL \(([\d,]+) words\)", r7, "Step 7 record").group(1)
m7["refs"] = find(r"each of the (\d+) submitted references given back exactly, once: yes", r7, "Step 7 record").group(1)
m7["order"] = find(r"^\s+(\d+) of them stand in rising order; (\d+) would have to be moved", r7, "Step 7 record", re.M).groups()
m7["dbl"] = find(r"marked-up DOCX: text 12 pt; headings 18, 16, 14 pt, bold: yes, yes, yes; (\d+) of (\d+) paragraphs double spaced", r7, "Step 7 record").groups()
need(m7["first"] and m7["runs"][3] == "0" and m7["dbl"][0] == m7["dbl"][1], "the record of Step 7: the first line, the runs or the spacing")
need("    RESULT: EQUAL\n" in r7 and "RESULT: EQUAL in order outside the reference list" in r7, "the record of Step 7: the two results")
need("the same sizes, every paragraph double spaced, the same line numbering and footer in both: yes" in r7, "the record of Step 7: the page style")
need("copied from the review builder and the same text in both scripts: 4 of 4" in r7, "the record of Step 7: the copied functions")
need("so that number was not read." in r7, "the record of Step 7: the numbered lines")
sub7 = find(r"manuscript as submitted: (\S+) at commit (\w+), ([\d,]+) bytes, md5 ([0-9a-f]{32})", r7, "Step 7 record").groups()
need(hashlib.md5(subprocess.run(["git", "-C", str(ROOT), "show", sub7[1] + ":" + sub7[0]], capture_output=True, check=True).stdout).hexdigest() == sub7[3],
     "the submitted text of the record of Step 7")
markup_text = read(MARKUP)
FIRST_LINE = "Changes from the submitted manuscript: deleted text is struck through in red; added text is underlined in blue."
need(FIRST_LINE in brief and " ".join(markup_text.split()).count("deleted text is struck through in red; added text is") >= 1, "the line of Step 7.2")
with zipfile.ZipFile(ROOT / PLOS / "upload" / "CellWarp_PLOSONE_manuscript_tracked_changes.docx") as z3:
    markup_parts = z3.namelist()
need(str(len(markup_parts)) == m7["parts"], "the parts of the marked-up DOCX")
need("strip_package_thumbnail(document)" in read(REVIEW_BUILDER) and "thumbnail" not in markup_text.lower(), "which builder takes the picture part out")
extra_parts = [p for p in markup_parts if p not in clean_parts]
REVIEW_MARKUP = REV + "/review/CellWarp_PLOSONE_manuscript_markup.docx"
need(git("diff", "--numstat", START, CLOSE, "--", REVIEW_MARKUP).strip() == "" and git("ls-files", "--", REVIEW_MARKUP).strip(), "the review markup")
E139 = entry(139, command=["Step 7: the build of the marked-up DOCX"])
E140 = entry(140, command=["Step 7.4: the check by script"])
E142 = entry(142, command=["Step 7: the option --submitted tried twice"])

# ---- Step 8 -------------------------------------------------------------------------------------------------
r8 = read(A + "/brief10b_step8_upload_check.txt")
umap = table(PLOS + "/upload_map.csv")
manifest = table(PLOS + "/upload_manifest.csv")
need("build_upload_set.py --check: exit status 0; CHECK OK" in r8, "the record of Step 8: the check of the folder")
tif = re.findall(r"^    (Fig \d) \| (Fig\d\.tif) \| TIFF \| (\d+) x (\d+) \| (\d+) \| ([\d.]+) x ([\d.]+) \| (RGB, 3 channels of 8 bit) \| (LZW) \| (1) \| ([\d,]+) \| yes \| yes \| yes \| yes \| yes$", r8, flags=re.M)
need(len(tif) == 5, "the record of Step 8: the five TIFF lines")
limits = find(r'^    "(PLOS accepts TIFF or EPS only.*)"$', r8, "Step 8 record", re.M).group(1)
need(limits in " ".join(read(PLOS + "/figures/build_submission_tiffs.py").split()), "the sentence of the limits is not in the header of the TIFF script")
c8 = find(r"cites (\d+) items: (\d+) main figures, (\d+) supporting figures, (\d+) supporting tables, (\d+) supporting texts", r8, "Step 8 record").groups()
need("no more and no fewer: yes" in r8, "the record of Step 8: the cited items")
one8 = find(r"cited items with exactly one file in the set: (\d+) of (\d+)$", r8, "Step 8 record", re.M).groups()
set8 = find(r"files of the set: (\d+), apart from the two DOCX, which are both there: yes; files that belong to no cited item: (\d+)$", r8, "Step 8 record", re.M).groups()
need(one8[0] == one8[1] == c8[0] == set8[0] == str(len(umap)) and set8[1] == "0", "the record of Step 8: every cited item has one file and no file is left over")
folder = sorted(p.name for p in (ROOT / PLOS / "upload").iterdir() if not p.name.startswith("."))
need(folder == sorted(m["name"] for m in manifest), "the upload folder is not the set of the manifest")
for m in manifest:
    data = (ROOT / PLOS / "upload" / m["name"]).read_bytes()
    need(str(len(data)) == m["bytes"] and hashlib.md5(data).hexdigest() == m["md5"], "the manifest against the folder: " + m["name"])
docx = [m for m in manifest if m["name"].endswith(".docx")]
need(len(docx) == 2 and len(manifest) == len(umap) + 2, "the manifest does not hold the files of the map and two DOCX")
ext = Counter(Path(m["name"]).suffix for m in manifest)
tables_ext = Counter(Path(u["upload_name"]).suffix for u in umap if u["item"].endswith(" Table"))
E147 = entry(147, command=["Step 8.1: docs/submission/plosone/build_upload_set.py"], output=["copies: 30 written"])
E149 = entry(149, command=["build_upload_set.py --check tried on the folder"], output=["STOPPED: S4_Table.csv does not have the bytes", "another.txt"])
E150 = entry(150, command=["Step 8: the four gates with the files of Step 8 in place"], output=["run-gates.sh all: exit status 0"])
G8 = gates((S / "b10b_gates_step8.txt").read_text(encoding="utf-8", errors="replace"), "the gates with Step 8 in place")
need(G8 == G5, "the gates with Step 8 in place are not those of Step 5")

# ---- the producers of the review copy that name a canonical file which now holds other bytes ------------------
replaced = {rrow["canonical_path"] for mrow, rrow, st in zip(pmap, rec, state) if st == "other"}
review_names = {Path(mrow["review_path"]).name for mrow in pmap}
producers = OrderedDict()
for script in [p for p in git("ls-files", "--", REV).split("\n") if p.endswith(".py")]:
    src = read(script)
    doc = ast.get_docstring(ast.parse(src), clean=False) or ""
    doc_end = (src.find(doc) + len(doc)) if doc and src.find(doc) >= 0 else 0
    first_code = src.count("\n", 0, doc_end) + 1
    hits = []
    for k, line in enumerate(src.split("\n"), 1):
        if k <= first_code or line.lstrip().startswith("#"):
            continue
        for path in sorted(replaced):
            name = Path(path).name
            if path in line or (name not in review_names and '"%s"' % name in line) or \
                    (name in review_names and re.search(r'\bPLOS\s*/\s*"%s"' % re.escape(name), line)):
                hits.append((k, name))
        for var in re.findall(r"\bPLOS\s*/\s*([A-Za-z_][A-Za-z_0-9]*)", line):
            hits.append((k, "PLOS / " + var))
    if BUILDER in src[doc_end:] or re.search(r'\bPLOS\s*/\s*"build_manuscript_docx\.py"', src[doc_end:]):
        k = [i for i, line in enumerate(src.split("\n"), 1) if i > first_code and "build_manuscript_docx.py" in line and not line.lstrip().startswith("#")]
        hits += [(i, "build_manuscript_docx.py") for i in k]
    if hits:
        producers[script[len(REV) + 1:]] = sorted(set(hits))
fixed_here = ["review/src/build_markup_docx.py", "tables/src/build_layer2_dimension_table.py"]
need(all(p in producers for p in fixed_here), "the two builders that this brief changed are not among the producers found")
E151 = entry(151, command=["which build scripts of the review copy name a canonical file that the promotion replaced"])

# ---- the entries that stopped ---------------------------------------------------------------------------------
STOPS = [
    (entry(2, output=["syntax error near unexpected token"]), "its first words were a slip of typing and the shell stopped on them before any command ran",
     entry(3, command=["entry 2 did not run"])),
    (entry(55, output=["KeyError"]), "a reading aid typed inline stopped on a wrong key; nothing was written", entry(56, command=["entry 55 stopped on a wrong key"])),
    (entry(69, output=["grep: maximum repetition exceeds 255"]), "the pattern of a search asked for more repetitions than this grep takes, and nothing was printed",
     entry(70, command=["entry 69 printed nothing"])),
    (entry(105, command=["the number of lines that begin with a mark of a passed check"]),
     "its last command counted 0 lines, because its pattern did not allow for the sign before the word, and so ended with status 1; nothing was written",
     entry(106, command=["the count that the last command of entry 105 missed"])),
    (entry(136, output=["ValueError"]), "a reading aid typed inline stopped on a reference without a number; nothing was written",
     entry(137, command=["entry 136 stopped with a ValueError"])),
    (entry(153, output=["KeyError: 'kind'"]), "a reading aid typed inline asked the record for a column that only the map has; nothing was written",
     entry(154, command=["the reading of the entry before, made again"])),
]

# ---- the text -----------------------------------------------------------------------------------------------
L = []
w = L.append
w("# Results of brief 10B: promotion of the review copy to the canonical paper")
w("")
w("Paper PONE-D-26-42571, major revision. Clone `~/cellwarpnext/cellwarp`, branch `plosone-revision`; the tip before the brief was `%s`. "
  "This file is written by `%s/brief10b_results.py`: every number in it is read from a tracked record, from the files themselves, from the "
  "history, or from the output that was kept for an entry of the command log (`%s`), and each sentence on a state is tied to that state by "
  "a check of the script. Entries of the log are cited by their number." % (START, A, LOG))
w("")
w("## In short")
w("")
w("The review copy that the author signed off is the canonical paper. No stop point was reached. Nothing was pushed, fetched, tagged, "
  "deposited or uploaded.")
w("")
w("| Commit | Time | What |")
w("| --- | --- | --- |")
for c in commits:
    w("| `%s` | %s | %s |" % (c[0], c[1], c[2].split(" (")[0]))
w("")
w("The closing commit, which adds this file, its script and the command log, follows them.")
w("")
w("- **Step 0** holds: the clone at `%s`, clean apart from the four untracked files of `analysis/conserved_contribution/` (%s); the four gates "
  "before the first change, %s of %s checks, %s tests passed, %s of %s pairs, %s of 3 pins (%s); the five md5 of item 3 as the brief gives them; "
  "%s of %s review files of the file map exist and are tracked, %s of them with other bytes than at the lookup, taken as they are now."
  % (START, E1, G0["checks"], G0["checks"], G0["tests"], G0["pairs"], G0["pairs"], G0["pins"], E7, m0a.group(1), m0a.group(2), m0b.group(2)))
w("- **Step 1**: %d rows of the map; %d canonical files replaced with other bytes, %d already equal to their source, %d written new; the check "
  "after the run passed. Today `promote_review_copy.py --check` says: \"%s\"."
  % (len(step1), step1_state["other"], step1_state["same"], step1_state["new"], check_line))
w("- **Step 2**: %d mirrors changed, the number that the lookup expects; gate 3 then finds %s of %s pairs equal." % (len(mirrors), G5["pairs"], G5["pairs"]))
w("- **Step 3**: pytest collects %s tests and %s pass; this is the standing number. Three constants and one pattern changed in two test files, and "
  "one test file is new." % (pa.group(1), pa.group(1)))
w("- **Step 4**, gate 1 over %d checks: %d unchanged, %d with a new expected value in the file they read, %d pointed at another file with a new "
  "expected value, %d removed, %d not settled and left exactly as they were. No check falls under Step 4.7."
  % (len(V), by_done["unchanged"], len(in_place), len(elsewhere), len(before_table) - len(V), len(unsettled)))
w("- **Step 5**: the four gates pass at `%s`: %s of %s checks, %s tests, %s of %s pairs, %s of 3 pins." % (H[4], G5["checks"], G5["checks"], G5["tests"], G5["pairs"], G5["pairs"], G5["pins"]))
w("- **Step 6**: the part `word/document.xml` of the clean DOCX is that of the signed-off review DOCX (%s bytes, md5 `%s`): equal, and so are all "
  "%s parts." % (d6.group(1), d6.group(2), p6.group(1)))
w("- **Step 7**: the unchanged and the added runs of the marked-up DOCX give the text of the clean DOCX: equal. The unchanged and the struck runs "
  "give the manuscript as submitted, in order, everywhere but inside the reference list, where each of the %s submitted references is given "
  "back once in the order of the revised list. The number of numbered lines was not read: it needs the file laid out, and no window "
  "application was started." % m7["refs"])
w("- **Step 8**: the upload set holds %d files: %d under the journal's names, one for each of the %s items that the promoted manuscript cites, and "
  "the two DOCX. Every cited item is present exactly once and no other file is in the folder. The five main figures are within the limits."
  % (len(manifest), len(umap), c8[0]))
w("- The four gates pass with Step 8 in place (%s): %s of %s, %s, %s of %s, %s of 3." % (E150, G8["checks"], G8["checks"], G8["tests"], G8["pairs"], G8["pairs"], G8["pins"]))
w("")
w("## At the head: what the brief asks to be reported first")
w("")
w("### A. Checks of Step 4.7, where the result file and the paper disagree at the digits printed")
w("")
w("None. For each of the %d checks that were changed (Steps 4.1, 4.2, 4.5 and 4.6), the value that the result file holds rounds to every number "
  "that the revised paper prints for the quantity, or meets the statement that the paper makes of it; the column "
  "`agreement_of_file_and_paper` of `validate_checks_after_promotion.csv` gives the place and the comparison for each." % len(changed))
w("")
w("### B. Items that are not settled")
w("")
w("**B1. %d checks of gate 1 are left exactly as they were** (class `not settled`): %s. Each still passes, and each confirms something that the "
  "revised paper no longer reports in that form. None could be changed or removed under the rules: rule 2 of the plan block allows a new "
  "expected value only where a tracked file holds it and the paper prints it, and rule 3 allows a removal only where the check reads a "
  "result file that the revision superseded." % (len(unsettled), span(unsettled)))
w("")
for k in unsettled:
    r = V[k - 1]
    need(r["note"].startswith("What would settle it: "), "check %d: the note of a check that is not settled" % k)
    w("- **Check %d**, \"%s\" (expects %s; reads `%s`, `%s`). %s" % (k, r["label"], r["expected_after"], r["file_after"], r["field_after"],
                                                                 r["note"][len("What would settle it: "):]))
w("")
w("What I would do, if asked: remove 226 to 229 (the counts of a paragraph that the revision rewrote); point 147 at the stored upper end of the "
  "revised interval; and decide 222 and 230 together with the question whether gate 1 may hold a value that the paper only draws.")
w("")
if other_digits:
    r = V[other_digits[0] - 1]
    printed = r["printed_there"].split("; ")
    need(all(V[k - 1]["printed_there"] == r["printed_there"] and V[k - 1]["place_in_the_revised_paper"] == r["place_in_the_revised_paper"]
             and V[k - 1]["expected_after"] == r["expected_after"] for k in other_digits), "the checks with other digits do not share place and value")
    need(len(printed) == 2 and r["place_in_the_revised_paper"] == "S13 Table, row T01, column Value; MS:172", "the place of the checks with other digits")
    ref72 = V[71]["reference_text_after"]
    need(len(other_digits) == 3 and 72 in other_digits and "10,000 permutations" in ref72 and "the 100k value (0.5222677)" in ref72
         and "%.6f" % 0.5222677 == printed[0], "the three checks with other digits and the reference text of check 72")
    # The source of row T01, read for the correction of 2026-12-14: the closed inventory from which S13 Table was written.
    t01 = [x for x in json.loads(read(A + "/s13_inventory_closed_v2.json"))["rows"] if x.get("number") == "T01"]
    run_1m = json.loads(read("analysis/permutation_1M/results_1M.json"))
    need(len(t01) == 1 and t01[0]["source_file"] == "analysis/permutation_1M/results_1M.json" and "The 1,000,000-permutation run." in t01[0]["note"]
         and run_1m["n_permutations"] == 1000000 and run_1m["obs_null_ratio"] == t01[0]["value"] and "%.6f" % t01[0]["value"] == printed[0],
         "row T01 of the closed inventory and the run with 1,000,000 permutations")
    w("**B2. %d standing checks hold the headline ratio at more digits than the manuscript prints, and S13 Table prints other digits there** "
      "(checks %s). The lookup lets them stand, and Step 4.4 says that the %d that stand stay as they are, so nothing was changed and Step 4.7, "
      "which speaks of the changed checks, does not reach them. The table records it all the same: each expects %s, the value of the run "
      "with 10,000 permutations, which its file holds; the manuscript prints %s (line 172), to which that value rounds; row T01 of the "
      "revised S13 Table prints %s, which is the ratio of the run with 1,000,000 permutations (%r in row T01 of the closed inventory, from "
      "`%s`); the value of the run with 100,000 permutations, as the reference text of check 72 gives it (0.5222677), rounds to the same "
      "six digits. (Corrected on %s, in the closing step of brief 10B: this sentence said that the row prints the value of the run with "
      "100,000 permutations.) A ruling would settle whether these three follow S13 Table at its six digits or stay as anchors of "
      "the stored run." % (len(other_digits), span(other_digits), by_class_who[("stands", "the lookup")], r["expected_after"], printed[1], printed[0],
                           t01[0]["value"], t01[0]["source_file"], CORRECTED))
    w("")
w("**B3. The marked-up DOCX.** (a) The second comparison of Step 7.4 does not hold over the whole text in order: the first %s words agree and "
  "the first difference falls in line %s of the submitted text, inside the reference list. Up to the heading of the list (%s words) and from "
  "the next heading on (%s words) the order is that of the submitted manuscript. Inside the list the file gives the references in the order of "
  "the revised list, with the removed ones after it: %s of the %s stand in rising order and %s would have to be moved. The pairing and the "
  "marking of the builder were not changed. (b) The number of lines that Word numbers was not read. (c) The file holds %s parts, %d more than "
  "the clean DOCX: %s, the picture that the library puts into every new file; the builder of the clean DOCX takes it out, this one does not."
  % (m7["c2"][0], m7["c2"][1], m7["up"], m7["after"], m7["order"][0], m7["refs"], m7["order"][1], m7["parts"], len(extra_parts),
     ", ".join("`%s`" % p for p in extra_parts)))
w("")
others = [p for p in producers if p not in fixed_here]
w("**B4. %d build scripts of the review copy name, in their code, a canonical file that now holds the revised bytes, or put a path together "
  "from the folder of the canonical texts and a variable.** The design keeps these scripts as the producers of the revised paper (design "
  "point 1), and they read the canonical file as the paper as submitted. Two were changed in this brief because a step needed them (`%s`: "
  "the first now takes the submitted text from the history, the second the submitted table from an option). The other %d were neither "
  "changed (rule 3) nor run: as they stand they would no longer find the submitted input at the canonical path. What would settle it: a "
  "word, in a later brief, on how each is to come to the submitted file, from the history or by an option."
  % (len(producers), "` and `".join(fixed_here), len(others)))
w("")
w("| Script under `revision/` | Line: canonical file that it names, or the path it puts together |")
w("| --- | --- |")
for p, hits in producers.items():
    by_name = OrderedDict()
    for k, name in hits:
        by_name.setdefault(name, []).append(k)
    w("| `%s`%s | %s |" % (p, " (changed in this brief)" if p in fixed_here else "",
                        "; ".join("%s: `%s`" % (", ".join(str(k) for k in ks), name) for name, ks in by_name.items())))
w("")
w("The list is that of a search for the canonical paths and names of the %d files that were replaced with other bytes, and for the canonical "
  "DOCX builder, in the code of the %d Python files under `revision/` (the docstring at the head of each and comment lines left out), "
  "together with every place where a script joins its constant `PLOS`, the folder of the canonical texts, to a variable. "
  "A line that names a file is not yet a line that reads it; the scripts were not run."
  % (len(replaced), len([p for p in git("ls-files", "--", REV).split("\n") if p.endswith(".py")])))
w("")
w("### C. Done beyond the words of the brief; each can be taken out on a word")
w("")
w("1. **Step 6.** The entry point compares the part `word/document.xml` of the file it wrote with that of the signed-off review DOCX and ends "
  "with status 1 if they differ. The brief asks for the two checks before the build; this third one is rule 5 of the plan block made part of "
  "the build. The brief also asks for an output path in the review builder: none was needed, because the builder already takes `--output`, so "
  "only the two header lines changed there (%s lines added, %s removed)." % rb_stat)
w("2. **Step 7.** `build_markup_docx.py` read the canonical text as the submitted one, and since Step 1 that path holds the revised text. It now "
  "takes the submitted text from the history at `%s`, or from a file given with `--submitted`, and requires the md5 that the log of Part 1 "
  "of brief 10A records (`%s`). The brief does not name this change; the step could not be done without it." % (sub7[1], sub7[3]))
w("3. **Step 7.2.** The review markup opened with a banner and, after it, a key to the marks. Both give way to the one line of the brief, "
  "since the line says what the key said. If only the banner was meant, the key comes back in one edit.")
w("4. **Step 4.6.** For the same reason as in point 2 the review builder of S14 Table takes the submitted table from an option "
  "(`--submitted PATH`); its default is the canonical path as before.")
w("5. **The plan block.** The brief gives it as a quoted block whose first words are \"%s\". `PLAN.md` holds it without the quote marks and "
  "with the date of the commit written out, \"%s.\"; every other character is that of the brief (%s lines added, the block and an empty "
  "line before it)." % (OPEN_DATE, DAY, plan_stat[0]))
w("6. **Records.** Where the brief says \"record\" or \"check by script\", the record is a text file beside a small script that writes it "
  "(Steps 0, 1, 5, 6, 7 and 8). The scripts are named with each step below.")
w("7. **Step 4.8.** %d reference texts were corrected beyond the 35 pointers and the 11 numbers of the lookup, because the sentence they "
  "quoted is no longer in the paper (checks %s); the note of each says so." % (len(beyond_pointers), span(beyond_pointers)))
w("")
w("### D. Left as they are, and now describing the paper as submitted")
w("")
w("By design point 5 no document was changed, and by rule 3 no file of the review copy beyond the three named.")
w("")
w("- %d tracked files outside the review copy and the red-team folder name `build_manuscript_docx.py` where they speak of the build of the "
  "submitted DOCX, which that path held until `%s`: %s. Of these only `.gitignore` was changed, and not in the lines that name it."
  % (len(named_old), H[5], ", ".join("`%s`" % p for p in named_old)))
w("- `%s`, the tracked diff of the review builder against the canonical builder, no longer comes out of the two files at the tip: the canonical "
  "path now holds the entry point. The builder as submitted is `git show %s:%s`." % (DIFF[len(REV) + 1:], H[5], BUILDER))
w("- `%s` of brief 10A holds the path of the home folder in %d of its lines (%s). It is a file of the review copy and was not changed; it "
  "would have to be dealt with before a deposit." % (REPORT[len(REV) + 1:], len(report_lines), ", ".join(str(k) for k in report_lines)))
w("- `%s` is the marked-up copy as brief 10A built it; the changed builder no longer writes it and it stays as it is."
  % REVIEW_MARKUP[len(REV) + 1:])
w("")
w("## Step 0: preconditions")
w("")
w("Record: `brief10b_step0_check.txt`, written by `brief10b_step0_check.py`.")
w("")
w("- Item 1 (%s): branch `plosone-revision`, tip `%s`, four untracked files, all under `analysis/conserved_contribution/`." % (E1, START))
w("- Item 2 (%s): `sh scripts/run-gates.sh all` gave %s of %s checks, %s tests passed, %s of %s pairs and %s of 3 pins, the numbers of the brief."
  % (E7, G0["checks"], G0["checks"], G0["tests"], G0["pairs"], G0["pairs"], G0["pins"]))
w("- Item 3: the three review texts, the signed-off review DOCX and its part `word/document.xml` have the md5 that the brief gives "
  "(and the part its %s bytes)." % d6.group(4))
w("- Item 4: the file map of the lookup has %s rows; %s review files exist and all are tracked; %s have the bytes of the lookup and %s have "
  "changed since, in later passes of the review copy: %s. They were taken as they are now, and the record holds both md5 of each. "
  "%s rows have a canonical file and %s are marked new."
  % (m0a.group(2), m0a.group(1), m0b.group(1), m0b.group(2), ", ".join("`%s`" % c[0] for c in changed0), m0c.group(1), m0c.group(2)))
w("")
w("## The plan block")
w("")
w("`%s` changes `PLAN.md` alone (%s lines added, %s removed) and stands directly on `%s`. See C5 for the date line." % (H["plan"], plan_stat[0], plan_stat[1], START))
w("")
w("## Step 1: the promotion script and the copies")
w("")
w("Files: `%s/promotion_map.csv`, `promotion_record.csv` and `promote_review_copy.py`; record of the vendored sources: `brief10b_step1_bg_check.txt`, "
  "written by `brief10b_step1_bg_check.py`." % PLOS)
w("")
w("| Kind | Rows | Replaced with other bytes | Already equal | New |")
w("| --- | ---: | ---: | ---: | ---: |")
for kind in kinds:
    sub = [st for mrow, st in zip(pmap, state) if mrow["kind"] == kind]
    w("| %s%s | %d | %d | %d | %d |" % (kind, " (added in Step 4.6)" if kind == "summary" else "", len(sub), sub.count("other"), sub.count("same"), sub.count("new")))
w("| all | %d | %d | %d | %d |" % (len(pmap), state.count("other"), state.count("same"), state.count("new")))
w("")
w("- The map had %d rows in Step 1 and has %d since Step 4.6. The %d files that had a canonical file keep its path." % (len(step1), len(pmap), len(pmap) - len(new_names) - len(untracked) - 1))
w("- **Names chosen for the %d new files**, each after the pattern of its folder: %s." % (len(new_names), ", ".join("`%s`" % p for p in new_names)))
w("- **The %d vendored basal-ganglia files** take their recomputed counterparts of `data/revision/bg_mirror_counts_log1p/`, paired as run 4 of "
  "the lookup paired them and marked in the map as sources that are not tracked. Each source has the sha256 of the safety list and the bytes "
  "of the file of the same path in the basal-ganglia repository, which was read only: it is at `%s` (%s), no longer at `bf562d2`, and clean; all "
  "%d files are tracked there." % (len(untracked), bg_commit.group(1), bg_commit.group(2), len(untracked)))
w("- The script was tried twice on an export of the tip in the scratch folder before it ran in the clone (%s, %s). The run (%s): %d files "
  "replaced with other bytes, %d already equal, the tables that are byte copies of the submitted ones, and %d written new; `--check` then "
  "passed. The commit of Step 1 holds %d files." % (E20.replace("entry", "entries"), E21.replace("entry ", ""), E22, step1_state["other"], step1_state["same"], step1_state["new"], len(step1_files)))
w("- Today: %d of %d canonical files have the md5 of the record; %d of %d tracked sources have it too; of the %d sources that are not tracked, "
  "%d are on this disk and %d of them have it." % (now_equal, len(rec), src_equal, len(rec) - len(untracked), len(untracked), mirror_there, mirror_equal))
w("- `reproduce/MANUSCRIPT_MD5` holds the three md5 of the promoted texts, read from the record: %s."
  % ", ".join("`%s` (%s)" % (rrow["md5"], Path(rrow["canonical_path"]).name) for rrow in texts))
w("")
w("## Step 2: the mirrors of gate 3")
w("")
w("`scripts/build_submission_packet.py --rebuild` wrote %d mirrors, then `--verify` found 30 of 30 pairs equal (%s). They are the %d that the "
  "lookup expects, no more and no fewer: %s. The script and its manifest were not changed."
  % (len(mirrors), E26, len(mirrors), ", ".join("`%s`" % p for p in mirrors)))
w("")
w("## Step 3: the tests")
w("")
w("- `%s`: `TABLE_1_LOCK_MD5` was `%s` and is `%s`, the md5 of the promoted `table_S13_test_inventory.xlsx`, read from the record." % (T1, lock_before, lock_now))
w("- `%s`: the number of numbered rows was %s and is %s; the number of supporting captions was %s and is %s; `CAPTION_RE` was `%s` and is `%s`, "
  "and the captions of tables of the main text are counted by an assert of their own, which expects %s. Both counts were taken from the "
  "promoted files and are the numbers that the brief expects." % (T2, n_rows[0], n_rows[1], n_sis[0], n_sis[1], re_before, re_now, n_tab))
w("- `%s` is new: one test, `%s`, which runs `promote_review_copy.py --check`." % (T3, sync_tests[0]))
w("- Before the change (%s) %s of %s tests failed: %s. The lookup counts %s for this state (run 4 of its Part D); the %d fewer are the tests of "
  "the mirrors (`test_packet_matches_canonical`), which Step 2 had already brought into line."
  % (E28, pb.group(1), int(pb.group(1)) + int(pb.group(2)), "; ".join("`%s` (%d)" % kv for kv in sorted(failed_by.items())), lk.group(3), packet))
w("- After it (%s) pytest collects %s tests and %s pass. **%s is the standing number.**" % (E31, pa.group(1), pa.group(1), pa.group(1)))
w("")
w("## Step 4: gate 1")
w("")
w("Files: `validate_checks_after_promotion.csv` (one row for each of the %d checks, %d columns); `brief10b_step4_readings.json`, the reading by "
  "hand (%d readings and %d corrections of comments); `brief10b_step4_apply.py`, which writes `reproduce/validate.py` from the check file at "
  "`%s` and the readings, writes the table, and with `--check` finds both unchanged."
  % (len(V), len(V[0]), len(readings["readings"]), len(readings["comment_edits"]), H[3]))
w("")
w("| Class | Checks | Classed by the lookup | Classed by hand | What was done |")
w("| --- | ---: | ---: | ---: | --- |")
for cls, done in (("stands", "unchanged"), ("value changed", "%d expected value changed in the file they read; %d pointed elsewhere, expected value changed" % (len(in_place), len(elsewhere))),
                  ("no longer reported", "unchanged (Step 4.3)"), ("not settled", "left as they are")):
    w("| %s | %d | %d | %d | %s |" % (cls, by_class[cls], by_class_who[(cls, "the lookup")], by_class_who[(cls, "by hand")], done))
w("| all | %d | %d | %d | |" % (len(V), sum(v for (c, a), v in by_class_who.items() if a == "the lookup"), sum(v for (c, a), v in by_class_who.items() if a == "by hand")))
w("")
w("As the send-back counts them: unchanged %d; expected value changed %d; pointed elsewhere %d; removed %d; not settled %d."
  % (by_done["unchanged"], len(in_place), len(elsewhere), len(before_table) - len(V), len(unsettled)))
w("")
w("- **Expected value changed in the file the check reads (%d).** %s." % (len(in_place), "; ".join(
    "%d: %s to %s" % (k, V[k - 1]["expected_before"].split(", tolerance")[0], V[k - 1]["expected_after"].split(", tolerance")[0]) for k in in_place)))
w("- **Pointed elsewhere, with the value that the revised paper prints (%d).** %s." % (len(elsewhere), "; ".join(
    "%d: `%s`, `%s`" % (k, Path(V[k - 1]["file_after"]).name, V[k - 1]["field_after"]) for k in elsewhere)))
w("- **Not changed:** %d stand; %s stay as Step 4.3 says; %s are not settled (B1 above). No check was removed, so gate 1 still has %d checks. "
  "No tolerance was changed, and no value was typed into a result file: every new expected value is a number as the revised paper prints it, "
  "written after the value of the file was found to round to it, or follows from a printed number as the note of the check says (164: 12 "
  "less 9; 10 and 11: a range at the last printed digit)." % (by_class["stands"], span(not_reported), span(unsettled), len(V)))
if departs:
    w("- **Other file than the lookup names:** checks %s; the note of each gives the reason." % span(departs))
w("- **Step 4.7.** None (A above). Outside it, the table records other digits for %s (B2)." % (span(other_digits) if other_digits else "no check"))
w("- **Step 4.8.** %d reference texts were corrected, %d of them on checks that are otherwise unchanged, and %d comments. Pointers of Part C "
  "that were left as written, each with its reason in the column `note`: checks %s. The pointer of check 230, Fig 4B, stays with the check, "
  "which is not settled." % (len(texts_corrected), len(texts_only), len(readings["comment_edits"]), span(pointers_left)))
w("- **Standing by the letter, on a file of the submitted run (%d checks: %s).** Each is a count, a floor or a condition that the revised paper "
  "still states, so the class is `stands` and nothing changed; the file it reads is that of the submitted run, and the note of each says "
  "what the files of the rebuild hold for it." % (len(by_letter), span(by_letter)))
w("- **Step 4.6.** Checks %s read `%s`, a byte copy of `%s`, which the build of the revised table now writes by reading the written "
  "table back from disk. `S14_Table.csv` came out byte for byte as it was (md5 `%s`). The builder changed by %s lines added and %s removed "
  "(%s, %s); the summary is promoted through the map (md5 before `%s`, now `%s`)."
  % (span(s14_checks), summary_row[0]["canonical_path"], summary_row[0]["review_path"][len(REV) + 1:], md5(s14), b14_stat[0], b14_stat[1],
     E77.replace("entry", "entries"), E78.replace("entry ", ""),
     summary_row[1]["md5_of_the_canonical_file_before"], summary_row[1]["md5"]))
w("- **How it was applied.** The readings and the script were written with the editor (%s). In its mode `--report` the script first found one "
  "place that did not agree with its file (%s: \"1 ERRORS; nothing is written\"); the place was a slip of the reading and was corrected with "
  "nine added places (%s). The script then ran on scratch paths (%s), in the clone (%s), and its `--check` and gate 1 passed (%s, %s)."
  % (E97, E98, E100, E101, E103, E104.replace("entry", "entries"), E106.replace("entry ", "")))
w("- `reproduce/validate.py`: %s lines added and %s removed against `%s`; %d lines; md5 `%s`. Gate 1: %s of %s checks pass."
  % (validate_stat[0], validate_stat[1], START, lines_of(validate_text), md5("reproduce/validate.py"), G5["checks"], G5["checks"]))
w("")
w("## Step 5: the four gates")
w("")
w("Record: `brief10b_step5_gates.txt`, written by `brief10b_step5_gates.py`, which runs the gates once more and keeps the lines that count; the "
  "commit of the step holds these two files and nothing else.")
w("")
w("At `%s`, with no tracked file changed (%s and the record): gate 1, %s of %s checks; gate 2, %s tests passed; gate 3, %s of %s pairs; gate 4, "
  "%s of 3 pins. No gate fails, so nothing is left of the groups of failures that Part F of the lookup predicts, and stop point 3 is not reached."
  % (H[4], E114, G5["checks"], G5["checks"], G5["tests"], G5["pairs"], G5["pairs"], G5["pins"]))
w("")
w("## Step 6: the clean DOCX")
w("")
w("Record: `brief10b_step6_docx_check.txt`, written by `brief10b_step6_docx_check.py`.")
w("")
w("- `.gitignore`: %s lines added; `%s/upload/` is not tracked, and no file of it is." % (ignore_stat[0], PLOS))
w("- `%s` is the entry point of the revised build (%d lines; the builder as submitted had %d). It requires that the canonical manuscript has the "
  "md5 of `reproduce/MANUSCRIPT_MD5` and the bytes of `revision/text/manuscript_combined.txt`, runs the review builder with `--output` and "
  "writes `%s/upload/CellWarp_PLOSONE_manuscript.docx`. Its header says that the builder as submitted stood at this path until `%s` and was "
  "last changed in `%s` (%s)." % (BUILDER, lines_of(read(BUILDER)), lines_of(builder_before), PLOS, H[5], builder_last[0], builder_last[1]))
w("- `%s`: the two header lines only (C1)." % REVIEW_BUILDER[len(REV) + 1:])
w("- The build (%s): %s of %s parts of the clean DOCX are those of the review DOCX; `word/document.xml` has %s bytes and md5 `%s` in both. "
  "**Equal; stop point 4 is not reached.** The md5 of the DOCX as a file changes with every build, because the package carries the time of "
  "the build; the record therefore holds the parts." % (E126, p6.group(1), p6.group(2), d6.group(1), d6.group(2)))
w("- The entry point was tried on a copy in the scratch folder (%s): it builds; it refuses a canonical text with a byte added, a builder's "
  "text with a byte added, and the review DOCX as its output." % E130)
w("")
w("## Step 7: the marked-up DOCX")
w("")
w("Record: `brief10b_step7_markup_check.txt`, written by `brief10b_step7_markup_check.py`. Builder: `%s`, %s lines added and %s removed, %d lines."
  % (MARKUP[len(REV) + 1:], mk_stat[0], mk_stat[1], lines_of(markup_text)))
w("")
w("- **Page style** (7.1): text 12 pt; headings 18, 16 and 14 pt, bold; %s of %s paragraphs double spaced, the cells of Table 1 among them; "
  "continuous line numbers and a page number in the footer, by the two functions of the review builder, copied with the two lists they need: "
  "the same text in both scripts, and the same settings in both files." % m7["dbl"])
w("- **The first line** (7.2) is the sentence of the brief, word for word, neither struck nor underlined (C3).")
w("- **Output** (7.3): `%s/upload/CellWarp_PLOSONE_manuscript_tracked_changes.docx` (%s)." % (PLOS, E139))
w("- **The runs** (7.4, %s), the first line left out: %s paragraphs of the body and %s of table cells; %s runs unchanged, %s struck through and "
  "red, %s underlined and blue, %s of any other kind; %s words unchanged, %s struck, %s added."
  % ((E140,) + m7["paras"] + m7["runs"] + tuple(thousands(x) for x in m7["words"])))
w("- **Comparison 1**, unchanged and added runs against the clean DOCX: **equal**. %s paragraphs agree character for character, %s more as the "
  "title and the legend of a caption that the clean DOCX joins into one paragraph, and the %s cells of Table 1, which is new and counts as "
  "added." % m7["c1"])
w("- **Comparison 2**, unchanged and struck runs against the manuscript as submitted (`%s` at `%s`, %s lines, %s of them with text, %s words): "
  "**equal in order outside the reference list**, %s words up to its heading and %s from the next heading on; **inside the list each of the %s "
  "submitted references is given back exactly once, in the order of the revised list** (B3). Over the whole text in order the comparison "
  "does not hold." % (sub7[0], sub7[1], m7["sub"][0], m7["sub"][1], m7["sub"][5], m7["up"], m7["after"], m7["refs"]))
w("- **Numbered lines:** not read (B3).")
w("- The option `--submitted` was tried (%s): the canonical text, which is the revised one, is refused before anything is written; the "
  "submitted text builds, and the record comes out with the same bytes." % E142)
w("")
w("## Step 8: the upload set")
w("")
w("Files: `%s/upload_map.csv` (%d rows), `build_upload_set.py`, `upload_manifest.csv` (%d rows); record: `brief10b_step8_upload_check.txt`, "
  "written by `brief10b_step8_upload_check.py`. The folder `%s/upload/` is not tracked." % (PLOS, len(umap), len(manifest), PLOS))
w("")
w("- **The set:** %d files, %s bytes in all: %d TIFF, %d PDF, %d tables (%s), %d texts and the %d DOCX. The names are those of the review copy. "
  "Each of the %d copies has the bytes of its canonical file, and that file the bytes of its review file; the two DOCX stand in the manifest "
  "with their bytes and md5 as built (%s and %s bytes) and were not built again after it was written."
  % (len(manifest), thousands(sum(int(m["bytes"]) for m in manifest)), ext[".tif"], ext[".pdf"], sum(tables_ext.values()),
     ", ".join("%d %s" % (v, k) for k, v in sorted(tables_ext.items())), ext[".txt"], ext[".docx"], len(umap),
     thousands(docx[0]["bytes"]), thousands(docx[1]["bytes"])))
w("- `build_upload_set.py` (%s) wrote the %d copies; with `--check` it copies nothing and fails unless the folder is the set of the manifest. "
  "Tried (%s): a byte added to a copy and a file too many are both refused; with them put right the manifest came out as it was." % (E147, len(umap), E149))
w("- **The main figures** (8.3), from the tags of each file, beside the limits as the header of `figures/build_submission_tiffs.py` states "
  "them: \"%s\" The script was read and not run." % limits)
w("")
w("| Figure | File | Pixels | Resolution, ppi | Size, in | Color mode | Compression | Bytes |")
w("| --- | --- | --- | ---: | --- | --- | --- | ---: |")
for t in tif:
    w("| %s | `%s` | %s x %s | %s | %s x %s | %s | %s | %s |" % (t[0], t[1], t[2], t[3], t[4], t[5], t[6], t[7], t[8], t[10]))
w("")
w("Each is a TIFF file with one image, within 300 to 600 ppi, RGB with 8 bit a channel and under 10 MB, and within the width and height that "
  "the script holds as constants.")
w("")
w("- **Cited and present** (8.4): the promoted manuscript cites %s items, %s main figures, %s supporting figures, %s supporting tables and %s "
  "supporting texts; each has exactly one file in the set, and the set holds no file that belongs to no cited item. Table 1 is part of the "
  "two DOCX. The cover letter and the response to the reviewers are not part of the set." % c8)
w("")
w("## Notes on the run")
w("")
w("- **Entries that stopped.** %s" % " ".join("%s: %s; done again in %s." % (a[0].upper() + a[1:], b, c) for a, b, c in STOPS))
w("- %s is no failure of a command: the script reported a finding and wrote nothing, as it is built to." % (E98[0].upper() + E98[1:]))
need(home in out_of(111) and home not in log_text and Path.home().name not in log_text, "the home path: the output of entry 111 and the log")
need(lock_before != lock_now and n_rows[0] != n_rows[1] and n_sis[0] != n_sis[1] and re_before != re_now, "the three constants and the pattern of the tests")
w("- The output of entry 111 in the scratch folder holds the path of the home folder, printed by the script of Step 4; the log does not, and "
  "the script prints repository paths since %s." % E112)
w("- **Outside the log.** Some files were written with the editor's tools and not by a command of the log, and some looks were made without "
  "the helper. The closing block of the log counts every such call from the transcript of the session and prints the scripts of the close; "
  "trials of those scripts that stop are named there.")
need("a first draft before entry 79, rewritten in full after entry 96" in E.get(97, "")
     and "written after entry 89 and changed after entry 96" in E.get(97, ""), "the words of entry 97 on when the two files were written")
E169 = entry(169, command=["the second trial of the audit of the session"],
             output=["analysis/redteam/revision/brief10b_step4_readings.json: Write after entry 80; Write after entry 91 (FAILED); Write after entry 96",
                     "analysis/redteam/revision/brief10b_step4_apply.py: Write after entry 88; Edit after entry 96"])
w("- **Two entry numbers of %s are off.** Its note says, in numbers typed from memory, that the first draft of the readings was written "
  "\"before entry 79\" and the script \"after entry 89\". The count from the transcript of the session (%s, a trial of the audit of the "
  "close) has the readings written after entry 80, a second Write call refused after entry 91, and the file written in full after entry "
  "96; and the script written after entry 88 and changed after entry 96. Nothing else leans on the two numbers; the closing block of the "
  "log gives the final count." % (E97, E169))
w("- **Read only.** No git command was run in `~/cellwarp` and no file opened there; `~/plos_submission/` was not opened; the basal-ganglia "
  "repository was read with locks off and nothing was written in it. No network, no package, no window application, no analysis and no "
  "canonical producer. The closing block gives the counts behind these sentences.")
w("")

if problems:
    print("NOT WRITTEN. %d checks do not hold:" % len(problems))
    for p in problems:
        print("  - " + p)
    sys.exit(1)
text_out = "\n".join(L)
for bad in (home, Path.home().name):
    if bad in text_out:
        sys.exit("NOT WRITTEN: the text holds the home path or the account name")
OUT.write_text(text_out, encoding="utf-8")
print("wrote %s: %d lines, %d characters, md5 %s" % (OUT.relative_to(ROOT), len(L), len(text_out), hashlib.md5(text_out.encode("utf-8")).hexdigest()))
