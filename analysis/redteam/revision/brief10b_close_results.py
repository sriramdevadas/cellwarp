#!/usr/bin/env python3
"""Brief 10B, closing step (the adviser's rulings on gate 1): assembles
analysis/redteam/revision/RESULTS_brief10b_close.md from the records of the step.

Usage (clone root):  .venv/bin/python -I -B analysis/redteam/revision/brief10b_close_results.py SCRATCH

No number of the results file is typed here. Each is read from a tracked record (the check file at its two
states, the table of checks, the readings, the result files, the manuscript, the record of the figures, the
history) or, where only the run of a command showed it, from an output that was kept in the scratch folder of
the session. SCRATCH is that folder: it holds the copy of the brief (b10c_brief.md), the outputs that the log
helper kept for the entries of the command log (outc/<n>.out), and the outputs of pytest, of the gates and of
the checks of Step 0.3 before the first change (b10c_*_before.txt) and after the last (b10c_*_after.txt). What
the brief gives (the table of Step 1, the three labels, the two sentences of Step 2, the expected counts, the
expected numbers of the gates and the two md5) is taken from its copy by patterns. Every sentence that
describes a state is tied to that state by a check; if one does not hold, the script lists all that do not
hold, writes nothing and ends with status 1. An entry of the log is cited by its number together with words
that its command or its output must hold.

It runs two things, both of which write nothing: git (log, show, diff, grep, status) and
analysis/redteam/revision/brief10b_step4_apply.py --check.
"""
import ast
import csv
import hashlib
import io
import json
import re
import subprocess
import sys
from collections import Counter, OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
A = "analysis/redteam/revision"
PLOS = "docs/submission/plosone"
START = "76d5391"            # the tip before the step: the closing commit of brief 10B
OUT = A + "/RESULTS_brief10b_close.md"
LOG = A + "/COMMANDS_brief10b_close.log"
SELF = A + "/brief10b_close_results.py"
VALIDATE = "reproduce/validate.py"
TABLE = A + "/validate_checks_after_promotion.csv"
READINGS = A + "/brief10b_step4_readings.json"
APPLY = A + "/brief10b_step4_apply.py"
PLAN = A + "/PLAN.md"
RESULTS_10B = A + "/RESULTS_brief10b.md"
SCRIPT_10B = A + "/brief10b_results.py"
MS = PLOS + "/manuscript_combined.txt"
FIGURE_VALUES = PLOS + "/revision/figures/figure_values.json"
MANIFEST = PLOS + "/upload_manifest.csv"
UPLOAD = PLOS + "/upload"
CLEAN = "CellWarp_PLOSONE_manuscript.docx"
MARKED = "CellWarp_PLOSONE_manuscript_tracked_changes.docx"
INVENTORY = A + "/s13_inventory_closed_v2.json"
RUN_1M = "analysis/permutation_1M/results_1M.json"
NOT_OF_THE_STEP = "analysis/conserved_contribution/"     # four untracked files that were there before
SUBJECTS = ("Revision plan: amendment to the block of brief 10B",
            "Revision brief 10B, closing step: the adviser's rulings on gate 1 applied to 18 checks",
            "Revision brief 10B, closing step: results")

problems = []


def need(cond, what):
    if not cond:
        problems.append(what)
    return bool(cond)


def stop_if_problems():
    if problems:
        print("%d CHECKS DO NOT HOLD; nothing is written" % len(problems))
        for p in problems:
            print("  - " + p)
        sys.exit(1)


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT)] + list(args), capture_output=True, text=True, check=True).stdout


def at(commit, path):
    """The text of a file as it stood at a commit."""
    return subprocess.run(["git", "-C", str(ROOT), "show", commit + ":" + path], capture_output=True, check=True).stdout.decode("utf-8")


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def find(pattern, text, what, flags=0):
    m = re.search(pattern, text, flags)
    need(m is not None, "not found in %s: %s" % (what, pattern))
    return m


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


def numbers(text):
    """'63, 135, 222, 226 to 229' -> [63, 135, 222, 226, 227, 228, 229]."""
    out = []
    for part in re.split(r", | and ", text):
        m = re.fullmatch(r"(\d+) to (\d+)", part)
        out += list(range(int(m.group(1)), int(m.group(2)) + 1)) if m else [int(part)]
    return sorted(out)


_json = {}


def load(path):
    if path not in _json:
        _json[path] = json.loads(read(path))
    return _json[path]


def resolve(data, key):
    """A field by its dotted address, as reproduce/validate.py resolves it: a part of a list is its position."""
    for part in key.split("."):
        data = data[int(part)] if isinstance(data, list) else data[part]
    return data


def expects(c):
    if "expected_below" in c:
        return "below %r" % c["expected_below"]
    if "expected_in_range" in c:
        return "in the range [%r, %r]" % tuple(c["expected_in_range"])
    return "%r, tolerance %r" % (c["expected"], c["tolerance"])


def meets(c, x):
    if "expected_below" in c:
        return x < c["expected_below"]
    if "expected_in_range" in c:
        return c["expected_in_range"][0] <= x <= c["expected_in_range"][1]
    return abs(x - c["expected"]) <= c["tolerance"]


def held(x):
    return json.dumps(x)


if len(sys.argv) != 2 or not Path(sys.argv[1]).is_dir():
    sys.exit(__doc__)
S = Path(sys.argv[1])


def kept(name):
    p = S / name
    need(p.is_file(), "no kept output %s in the scratch folder" % name)
    return p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""


# ---- the command log, by entry ------------------------------------------------------------------------------
log_text = read(LOG)
heads = [(m.start(), int(m.group(1))) for m in re.finditer(r"^\[(\d+) \d\d:\d\d:\d\d\] ", log_text, flags=re.M)]
in_order, want = [], 1
for pos, num in heads:
    if num == want:
        in_order.append((pos, num))
        want += 1
E = OrderedDict()
for k, (pos, num) in enumerate(in_order):
    E[num] = log_text[pos:in_order[k + 1][0] if k + 1 < len(in_order) else len(log_text)]


def out_of(n):
    p = S / "outc" / ("%d.out" % n)
    need(p.is_file(), "no output kept for entry %d" % n)
    return p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""


def entry(n, command=(), output=()):
    """'entry n', after its command and its output were found to hold the given words."""
    need(n in E, "the log has no entry %d" % n)
    for words in command:
        need(words in E.get(n, ""), "entry %d: its command does not hold %r" % (n, words))
    if output:
        o = out_of(n)
        for words in output:
            need(words in o, "entry %d: its output does not hold %r" % (n, words))
    return "entry %d" % n


brief = kept("b10c_brief.md")
stop_if_problems()

# ---- the commits --------------------------------------------------------------------------------------------
history = [ln.split("\t") for ln in git("log", "--reverse", "--format=%h%x09%ad%x09%s", "--date=format:%Y-%m-%d %H:%M",
                                        START + "..HEAD").split("\n") if ln]
need(len(history) in (2, 3), "commits after %s: %d" % (START, len(history)))
for k, c in enumerate(history[:3]):
    need(c[2].startswith(SUBJECTS[k]), "commit %d after %s does not begin with %r" % (k + 1, START, SUBJECTS[k]))
stop_if_problems()
C_PLAN, C_CHECKS = history[0][0], history[1][0]
need(git("log", "-1", "--format=%h", C_PLAN + "^").strip() == START, "the commit of the amendment does not stand on " + START)
FOUR = sorted([APPLY, READINGS, TABLE, VALIDATE])


def files_of(commit):
    return sorted(x for x in git("show", "--name-only", "--format=", commit).split("\n") if x)


need(files_of(C_PLAN) == [PLAN], "the commit of the amendment holds other files than the plan")
need(files_of(C_CHECKS) == FOUR, "the second commit does not hold the four files of the checks")
need(git("diff", "--name-only", C_CHECKS, "--", *FOUR).strip() == "", "one of the four files of the second commit has changed since")
DAY = git("log", "-1", "--format=%ad", "--date=short", C_PLAN).strip()
need(git("status", "--porcelain", "--branch").split("\n")[0].startswith("## plosone-revision"), "the branch is not plosone-revision")

# ---- Step 0 -------------------------------------------------------------------------------------------------
E1 = entry(1, command=["Step 0.1"], output=["## plosone-revision"])
o1 = out_of(1).split("\n")
status1 = [ln for ln in o1 if re.match(r"^(\?\?| M|M |A | D|D |AM|MM) ", ln)]
need(len(status1) == 4 and all(ln.startswith("?? " + NOT_OF_THE_STEP) for ln in status1), "entry 1: the state of the clone")
tips1 = [ln for ln in o1 if re.match(r"^[0-9a-f]{7} \d{4}-\d\d-\d\d ", ln)]
need(bool(tips1) and tips1[0].startswith(START + " "), "entry 1: the tip")
E5 = entry(5, command=["Step 0.2 and 0.3", "b10c_pytest_before.txt", "b10c_gates_before.txt", "b10c_promcheck_before.txt",
                       "b10c_uploadcheck_before.txt", "b10c_docx_md5_before.txt"])
mx = find(r"Expected before: (\d+) of (\d+) checks, (\d+) tests passed, (\d+) of (\d+) pairs, (\d+) of (\d+) pins\.", brief, "the brief, rule 2")
mg = find(r"Gate 1 has (\d+) checks and (\d+) pass\.", brief, "the brief, Step 3.3")
stop_if_problems()
RULE2 = OrderedDict(checks=mx.group(1), tests=mx.group(3), pairs=mx.group(4), pins=mx.group(6))
need(mx.group(1) == mx.group(2) == mg.group(1) == mg.group(2) and mx.group(4) == mx.group(5) and mx.group(6) == mx.group(7),
     "the brief: the expected numbers of the gates")
N = int(mg.group(1))


def gates(text, what):
    g1 = find(r"(\d+)/(\d+) passed \| (\d+) failed \| (\d+) errors", text, what)
    g2 = find(r"^(\d+) passed in", text, what, re.M)
    g3 = find(r"VERIFY OK: (\d+) / (\d+) pairs match", text, what)
    g4 = len(re.findall(r"^docs/submission/plosone/\S+: OK$", text, flags=re.M))
    need("### RESULT: all four gates ran and passed ###" in text, what + ": the result line")
    stop_if_problems()
    need(g1.group(1) == g1.group(2) and g1.group(3) == g1.group(4) == "0", what + ": gate 1")
    need(g3.group(1) == g3.group(2), what + ": gate 3")
    got = OrderedDict(checks=g1.group(1), tests=g2.group(1), pairs=g3.group(1), pins=str(g4))
    need(got == RULE2, what + ": the numbers are not those of rule 2: %s" % dict(got))
    return got


def pytest_alone(text, what):
    m = find(r"^(\d+) passed in", text, what, re.M)
    need("failed" not in text.strip().split("\n")[-1] and " error" not in text.strip().split("\n")[-1], what + ": the last line")
    stop_if_problems()
    need(m.group(1) == RULE2["tests"], what + ": the number of tests")
    return m.group(1)


manifest = {r["name"]: r for r in csv.DictReader(io.StringIO(read(MANIFEST), newline=""))}
brief_md5 = {kind: value for value, kind in re.findall(r"`([0-9a-f]{32})` \((clean|marked-up)\)", brief)}
need(sorted(brief_md5) == ["clean", "marked-up"], "the brief: the two md5 of Step 0.3")
need(CLEAN in manifest and MARKED in manifest, "the manifest of the upload set: the two DOCX")
stop_if_problems()


def three(tag, what):
    prom, up = kept("b10c_promcheck_%s.txt" % tag).strip(), kept("b10c_uploadcheck_%s.txt" % tag).strip()
    md = [ln.split(" ", 1) for ln in kept("b10c_docx_md5_%s.txt" % tag).strip().split("\n")]
    p = find(r"^CHECK OK: (\d+) of (\d+) canonical files are their sources", prom, what + ", the check of the promotion")
    u = find(r"^CHECK OK: (\d+) of (\d+) files of the folder are those of the manifest", up, what + ", the check of the upload set")
    need(len(prom.split("\n")) == 1 and len(up.split("\n")) == 1, what + ": a check printed more than its one line")
    need(len(md) == 2 and [x[1] for x in md if len(x) == 2] == [UPLOAD + "/" + CLEAN, UPLOAD + "/" + MARKED], what + ": the two md5 lines")
    stop_if_problems()
    need(p.group(1) == p.group(2) and u.group(1) == u.group(2), what + ": a check does not cover all its files")
    need(md[0][0] == manifest[CLEAN]["md5"] == brief_md5["clean"], what + ": the md5 of the clean DOCX")
    need(md[1][0] == manifest[MARKED]["md5"] == brief_md5["marked-up"], what + ": the md5 of the marked-up DOCX")
    need(int(u.group(1)) == len(manifest), what + ": the files of the upload set and the rows of the manifest")
    return OrderedDict(prom=prom, up=up, n_prom=p.group(1), n_up=u.group(1), clean=md[0][0], marked=md[1][0])


G_BEFORE = gates(kept("b10c_gates_before.txt"), "the gates before the first change")
P_BEFORE = pytest_alone(kept("b10c_pytest_before.txt"), "pytest before the first change")
T_BEFORE = three("before", "Step 0.3 before the first change")
G_AFTER = gates(kept("b10c_gates_after.txt"), "the gates after the last change")
P_AFTER = pytest_alone(kept("b10c_pytest_after.txt"), "pytest after the last change")
T_AFTER = three("after", "Step 0.3 after the last change")
need(T_BEFORE == T_AFTER, "the three results of Step 0.3 are not the same before and after")
E32 = entry(32, command=["Step 3.3: gate 1 alone", "b10c_gate1_after_apply.txt", "b10c_gates_after_apply.txt"], output=["gate 1 exit 0", "gates exit 0"])
G_APPLY = gates(kept("b10c_gates_after_apply.txt"), "the gates after the apply")
g1_alone = find(r"(\d+)/(\d+) passed \| (\d+) failed \| (\d+) errors", kept("b10c_gate1_after_apply.txt"), "gate 1 alone after the apply")
E38 = entry(38, command=["the second commit of rule 3", "b10c_gates_before_commit2.txt"], output=["gates exit 0", "check exit 0", "commit exit 0", C_CHECKS])
G_COMMIT2 = gates(kept("b10c_gates_before_commit2.txt"), "the gates before the second commit")
stop_if_problems()
need(g1_alone.group(1) == g1_alone.group(2) == str(N) and g1_alone.group(3) == g1_alone.group(4) == "0", "gate 1 alone after the apply")

# ---- the plan amendment -------------------------------------------------------------------------------------
quoted = [ln[2:] for ln in brief.split("\n") if ln.startswith("> ")]
need(len(quoted) == 1, "the brief: the amendment is not one quoted line")
plan_start, plan_now = at(START, PLAN).rstrip("\n").split("\n"), read(PLAN).rstrip("\n").split("\n")
need(plan_now[:len(plan_start)] == plan_start and plan_now[len(plan_start):] == ["", DAY + ". " + quoted[0]],
     "PLAN.md: after the text of %s there is not exactly a blank line and the quoted line of the brief with its date" % START)
need(at(C_PLAN, PLAN) == read(PLAN), "PLAN.md has changed since the commit of the amendment")
points = re.findall(r"\(([a-e])\) ", quoted[0])
need(points == ["a", "b", "c", "d", "e"], "the amendment: its points")
E8 = entry(8, command=["the plan amendment"], output=["equal"])
E9 = entry(9, command=["committed alone"], output=[C_PLAN])

# ---- the check file at its two states -----------------------------------------------------------------------


def checks_of(text, what):
    nodes = [n for n in ast.parse(text).body if isinstance(n, ast.Assign) and len(n.targets) == 1
             and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "CHECKS"]
    need(len(nodes) == 1 and isinstance(nodes[0].value, ast.List), what + ": the list CHECKS")
    stop_if_problems()
    lines = text.split("\n")
    return ([ast.literal_eval(e) for e in nodes[0].value.elts],
            ("\n".join(lines[:nodes[0].lineno - 1]), "\n".join(lines[nodes[0].end_lineno:])))


v_old, v_new = at(START, VALIDATE), read(VALIDATE)
old, outside_old = checks_of(v_old, "the check file at " + START)
new, outside_new = checks_of(v_new, "the check file now")
need(len(old) == len(new) == N, "the number of checks: %d before, %d now" % (len(old), len(new)))
need(outside_old == outside_new, "reproduce/validate.py differs outside its list of checks")
changed_checks = [k + 1 for k, (a, b) in enumerate(zip(old, new)) if a != b]
T = list(csv.DictReader(io.StringIO(read(TABLE), newline="")))
T_old = list(csv.DictReader(io.StringIO(at(START, TABLE), newline="")))
need(len(T) == len(T_old) == N and [int(r["index"]) for r in T] == list(range(1, N + 1)), "the table: its rows")
need(list(T[0]) == list(T_old[0]), "the table: its columns are not those of " + START)
need([r["label"] for r in T] == [c["name"] for c in new], "the table: its labels are not those of the check file")
R_old, R_new = json.loads(at(START, READINGS)), json.loads(read(READINGS))
RD = {r["i"]: r for r in R_new["readings"]}

# the table of Step 1, the labels and the sentences of Step 2, from the brief
rows, last_file = OrderedDict(), None
for ln in brief.split("\n"):
    m = re.fullmatch(r"\| (\d+) \| (`([^`]+)`|the same) \| `([^`]+)`(, its second number)? \| ([^|]+) \| ([^|]+) \|", ln)
    if m:
        last_file = m.group(3) or last_file
        rows[int(m.group(1))] = OrderedDict(file=last_file, key=m.group(4) + (".1" if m.group(5) else ""), second=bool(m.group(5)),
                                            expectation=m.group(6).strip(), holds=m.group(7).strip())
labels = {int(a): b for a, b in re.findall(r'(\d+) becomes "([^"]+)"', brief)}
m_five = find(r"Checks (\d+) and (\d+) to (\d+) keep their file, field, expected value and tolerance\.", brief, "the brief, Step 2")
m222 = find(r"^- 222: `([^`]+)`$", brief, "the brief, the sentence of check 222", re.M)
m226 = find(r"^- (\d+) to (\d+), the same sentence for each: `([^`]+)`$", brief, "the brief, the sentence of checks 226 to 229", re.M)
m_lines = find(r"manuscript lines (\d+), (\d+) and (\d+)", brief, "the brief, Step 1.5")
mc = find(r"By class: stands (\d+); no longer reported (\d+) \(([^)]*)\); changed (\d+)\.", brief, "the brief, Step 3.2, by class")
ms = find(r"unchanged in file, field and expected value (\d+); expected value changed in the file the check reads (\d+); pointed elsewhere (\d+), "
          r"seven of them with the expected value unchanged \(([^)]*)\); removed (\d+); not settled (\d+)\.", brief, "the brief, Step 3.2, as the send-back counts")
stop_if_problems()
THIRTEEN = list(rows)
FIVE = [int(m_five.group(1))] + list(range(int(m_five.group(2)), int(m_five.group(3)) + 1))
need(FIVE == [222] + list(range(int(m226.group(1)), int(m226.group(2)) + 1)), "the brief: the five checks of Step 2 and their sentences")
EIGHTEEN = sorted(THIRTEEN + FIVE)
need(len(THIRTEEN) == 13 and len(EIGHTEEN) == 18, "the brief: %d rows in the table of Step 1, %d checks in all" % (len(THIRTEEN), len(EIGHTEEN)))
need(changed_checks == EIGHTEEN, "the checks that differ from %s are not the 18: %s" % (START, changed_checks))
need(sorted(int(a["index"]) for a, b in zip(T_old, T) if a != b) == EIGHTEEN, "the rows of the table that differ are not the 18")
need(sorted(r["i"] for a, r in zip(R_old["readings"], R_new["readings"]) if a != r) == EIGHTEEN, "the readings that differ are not the 18")
need(sorted(labels) == sorted(set(labels) & set(THIRTEEN)) and len(labels) == 3, "the brief: the three labels")
gate1_after = kept("b10c_gates_after.txt")

E13 = entry(13, command=["Step 1, first", "the record of Fig 4B"], output=["fields that are missing or hold another value: 0 of %d" % len(THIRTEEN)])
I = OrderedDict()
for i in EIGHTEEN:
    o, n, t, rd = old[i - 1], new[i - 1], T[i - 1], RD[i]
    c = OrderedDict(o=o, n=n, before=resolve(load(o["file"]), o["key"]), now=resolve(load(n["file"]), n["key"]))
    need(set(o) == set(n), "check %d: its items are not those it had" % i)
    need(meets(n, float(c["now"])) and t["the_check_passes"] == "yes", "check %d does not pass" % i)
    need(re.search(r"^\s*\+ PASS\s+%s$" % re.escape(n["name"]), gate1_after, flags=re.M) is not None, "check %d: no line of gate 1 after the last change" % i)
    need(t["file_before"] == o["file"] and t["field_before"] == o["key"] and t["file_after"] == n["file"] and t["field_after"] == n["key"]
         and t["expected_before"] == expects(o) and t["expected_after"] == expects(n) and t["value_the_result_file_holds"] == str(c["now"]),
         "check %d: the row of the table is not what the check file and the result file give" % i)
    need(t["classed_by"].startswith("the adviser's ruling (closing step of brief 10B): amendment to the plan block, point") and "ruling" in rd,
         "check %d: not classed by the ruling" % i)
    if i in rows:
        r = rows[i]
        c["as_now"] = r["expectation"].endswith(", as now")
        need(n["file"] == r["file"] and n["key"] == r["key"] and o["file"] != n["file"], "check %d: file and field are not those of the brief" % i)
        need(held(c["now"]) == r["holds"], "check %d: the field holds %s, the brief gives %s" % (i, held(c["now"]), r["holds"]))
        need(expects(n) + (", as now" if c["as_now"] else "") == r["expectation"], "check %d: expects %s, the brief gives %s" % (i, expects(n), r["expectation"]))
        need((expects(o) == expects(n)) == c["as_now"], "check %d: the expectation and the words 'as now' of the brief" % i)
        need(rd["to"]["file"] == r["file"] and rd["to"]["key"] == r["key"] and rd["to"]["ruled"] == {"expectation": r["expectation"], "holds": r["holds"]},
             "check %d: the reading does not hold what the brief gives" % i)
        need(n["name"] == labels.get(i, o["name"]) and (i in labels) == (n["name"] != o["name"]) and rd["to"].get("name") == labels.get(i),
             "check %d: the label" % i)
        need(t["class"] == "value changed" and t["what_was_done"] == ("pointed elsewhere, expected value as before" if c["as_now"]
                                                                     else "pointed elsewhere, expected value changed"), "check %d: class and what was done" % i)
        need(not r["second"] or (n["key"].endswith(".1") and isinstance(resolve(load(n["file"]), n["key"][:-2]), list)
                                 and len(resolve(load(n["file"]), n["key"][:-2])) == 2), "check %d: the second number of a list of two" % i)
        need(re.search(r"[.!?] [A-Z]", n["paper_ref"]) is None and Path(n["file"]).name in n["paper_ref"],
             "check %d: the reference text is not one sentence that names the file" % i)
    else:
        prefix = m222.group(1) if i == 222 else m226.group(3)
        c["prefix"] = prefix
        need({k: v for k, v in o.items() if k != "paper_ref"} == {k: v for k, v in n.items() if k != "paper_ref"},
             "check %d: more than its reference text has changed" % i)
        need(n["paper_ref"] == prefix + o["paper_ref"] and prefix.startswith("No longer reported: ") and prefix.endswith(" As submitted: ")
             and rd.get("ref_prefix") == prefix, "check %d: the reference text is not the sentence of the brief in front of the text it had" % i)
        need(t["class"] == "no longer reported" and t["what_was_done"] == "unchanged", "check %d: class and what was done" % i)
    I[i] = c
stop_if_problems()

# ---- Step 1.1: addressing -----------------------------------------------------------------------------------
second = [i for i in THIRTEEN if rows[i]["second"]]
need(old[135]["key"] == new[135]["key"] and re.fullmatch(r"rows\.\d+\.value", new[135]["key"]) is not None and new[135]["name"].startswith("Cross-atlas CI (Sun2023): rho"),
     "check 136 does not address a row of a list by its position")
need(second == sorted(labels), "the checks that read a second number are not the three with a new label")

# ---- Step 1.2: the record of Fig 4B -------------------------------------------------------------------------
n230 = new[229]
need(230 in rows and n230["name"].startswith("Worked example: cross-atlas mean rank shift"), "check 230")
fig = [e for e in load(FIGURE_VALUES)["entries"] if e.get("figure") == "Fig 4" and e.get("panel") == "B" and "rank shift" in e["what"]]
parts230 = n230["key"].split(".")
row230 = resolve(load(n230["file"]), ".".join(parts230[:-1]))
need(len(fig) == 1 and fig[0]["file"] == n230["file"] and fig[0]["kind"] == "json_table" and fig[0]["path"] == parts230[:-2]
     and fig[0]["table_field"] == parts230[-1] and bool(fig[0]["where"]) and all(row230.get(k) == v for k, v in fig[0]["where"].items()),
     "the record of Fig 4B does not name the file and field of check 230")
stop_if_problems()
n_drawn = sum(1 for x in resolve(load(n230["file"]), ".".join(parts230[:-2])).values() if all(x.get(k) == v for k, v in fig[0]["where"].items()))
need(n_drawn == fig[0]["value_read"]["n"], "the record of Fig 4B: the number of values it read")

# ---- Step 1.3: the labels -----------------------------------------------------------------------------------
old_labels = OrderedDict((i, old[i - 1]["name"]) for i in sorted(labels))
named = Counter()
for i, label in old_labels.items():
    g = subprocess.run(["git", "-C", str(ROOT), "grep", "-n", "-F", "-e", label, "--", ".", ":(exclude)" + OUT, ":(exclude)" + LOG],
                       capture_output=True, text=True)
    need(g.returncode in (0, 1), "git grep for the old label of check %d" % i)
    for ln in g.stdout.split("\n"):
        if ln:
            named[ln.split(":", 1)[0]] += 1
WHERE_NAMED = OrderedDict([
    (A + "/promotion_validate_checks.csv", "the table of checks of the lookup of brief 10B, a record of the state before the promotion"),
    (A + "/promotion_dry_run.csv", "the record of the dry runs of that lookup, one line for each run and check"),
    (RESULTS_10B, "the results of brief 10B, which list check %d as not settled under the label it had" % max(labels)),
    (READINGS, "the readings, in the notes of the three checks, which give the label of before"),
    (TABLE, "the table of checks, in the same notes"),
])
need(set(named) == set(WHERE_NAMED), "the tracked files that name an old label: %s" % sorted(named))
need(not any(f.startswith("tests/") for f in named) and VALIDATE not in named, "a test or the check file names an old label")
E17 = entry(17, command=["Step 1.3"], output=["tests/test_submission_packet_consistency.py"])

# ---- Step 1.5: the stored end and the end that Table 1 prints -----------------------------------------------
ms_lines = read(MS).split("\n")


def three_places(x):
    return ("%.3f" % x).replace("-", "\u2212")


ENDS = OrderedDict()
for i, line_no in zip(sorted(labels), [int(x) for x in m_lines.groups()]):
    n = new[i - 1]
    cells = ms_lines[line_no - 1].split("\t")
    m = re.fullmatch(r"[+\u2212]\d\.\d+ \((\u2212?\d\.\d+), (\u2212?\d\.\d+)\)", cells[3]) if len(cells) > 3 else None
    need(m is not None, "check %d: line %d of the manuscript is not a row of Table 1 with an interval in its fourth cell" % (i, line_no))
    stop_if_problems()
    pair = resolve(load(n["file"]), n["key"][:-2])
    e = OrderedDict(line=line_no, row=cells[0], n_cell=cells[2], printed="(%s, %s)" % m.groups(), low=pair[0], high=pair[1],
                    high_ok=three_places(pair[1]) == m.group(2), low_ok=three_places(pair[0]) == m.group(1))
    need(e["high_ok"], "check %d: the stored upper end %r does not round to the printed %s" % (i, pair[1], m.group(2)))
    need(repr(n["expected"]) == m.group(2), "check %d: the expected value is not the printed upper end" % i)
    need(e["printed"] in n["paper_ref"], "check %d: the reference text does not give the interval as Table 1 prints it" % i)
    need("MS:%d: the value of the file rounds to number 2 of those printed there" % line_no in T[i - 1]["agreement_of_file_and_paper"],
         "check %d: the table does not record the agreement with line %d" % (i, line_no))
    ENDS[i] = e
past = [i for i in ENDS if ENDS[i]["high"] > 0.20]
need(len(past) == 2 and all("past 0.20" in new[i - 1]["name"] for i in past) and all("short of 0.20" in new[i - 1]["name"] for i in ENDS if i not in past),
     "the labels of the three ends and the side of 0.20 on which the stored ends lie")
for i in ENDS:
    ref = new[i - 1]["paper_ref"]
    need("no flag" in ref and ("three of the four intervals extend past +0.20" in ref if i in past else "does not reach +0.20" in ref),
         "check %d: the reference text and what the brief asks of it" % i)
need(sum("three of them extend past +0.20" in ln for ln in ms_lines) == 1, "the sentence of Results section 4 on +0.20")
for i in (138, 142):
    need(i in rows and "ci_excludes_zero = false" in new[i - 1]["paper_ref"] and I[i]["now"] is False, "check %d: the statement on zero" % i)
need("Fig 4B draws" in n230["paper_ref"] and "prints no number" in n230["paper_ref"] and repr(old[229]["expected"]) in n230["paper_ref"],
     "check 230: the reference text and what the brief asks of it")

# ---- Step 3: the table and the mechanism --------------------------------------------------------------------
by_class, by_done = Counter(r["class"] for r in T), Counter(r["what_was_done"] for r in T)
no_longer = [int(r["index"]) for r in T if r["class"] == "no longer reported"]
as_before = [int(r["index"]) for r in T if r["what_was_done"] == "pointed elsewhere, expected value as before"]
elsewhere = [int(r["index"]) for r in T if r["what_was_done"].startswith("pointed elsewhere")]
not_settled = [int(r["index"]) for r in T if "not settled" in r["class"] or "not settled" in r["what_was_done"]]
FOUND = OrderedDict([
    ("stands", (mc.group(1), by_class["stands"])),
    ("no longer reported", (mc.group(2), by_class["no longer reported"])),
    ("changed", (mc.group(4), by_class["value changed"])),
    ("unchanged in file, field and expected value", (ms.group(1), by_done["unchanged"])),
    ("expected value changed in the file the check reads", (ms.group(2), by_done["expected value changed"])),
    ("pointed elsewhere", (ms.group(3), len(elsewhere))),
    ("removed", (ms.group(5), len(old) - len(new))),
    ("not settled", (ms.group(6), len(not_settled))),
])
for name, (expected, found) in FOUND.items():
    need(int(expected) == found, "the count '%s': the brief expects %s, found %d" % (name, expected, found))
need(numbers(mc.group(3)) == no_longer, "the checks no longer reported: %s" % no_longer)
need(numbers(ms.group(4)) == as_before and len(as_before) == 7, "the checks pointed elsewhere with the expected value as before: %s" % as_before)
need(sum(by_class.values()) == N == sum(by_done.values()) and set(by_class) == {"stands", "value changed", "no longer reported"}
     and len(by_done) == 4, "the classes and the kinds of change of the table")
need(all(r["the_check_passes"] == "yes" for r in T), "a row of the table says that its check does not pass")
done_old, class_old = Counter(r["what_was_done"] for r in T_old), Counter(r["class"] for r in T_old)
need(done_old["pointed elsewhere, expected value changed"] == len(elsewhere) - len(THIRTEEN) and done_old["pointed elsewhere, expected value as before"] == 0
     and class_old["no longer reported"] == len(no_longer) - len(FIVE), "the table at %s: the checks pointed elsewhere and those no longer reported" % START)
need(git("log", "-1", "--format=%s", "--diff-filter=A", "--", A + "/promotion_validate_checks.csv", A + "/promotion_dry_run.csv").startswith("Revision brief 10B, lookup"),
     "the two tables of the lookup were not added by the lookup of brief 10B")
check_run = subprocess.run([sys.executable, "-I", "-B", APPLY, "--check"], cwd=str(ROOT), capture_output=True, text=True)
check_lines = check_run.stdout.strip().split("\n")
need(check_run.returncode == 0 and check_lines[-1] == "CHECK OK" and check_lines[-3].endswith("is the file that the readings give: True")
     and check_lines[-2].endswith("is the table that the readings give: True"), "--check of the apply script")
edits = [k for k, (a, b) in enumerate(zip(R_old["comment_edits"], R_new["comment_edits"])) if a != b]
need(len(R_old["comment_edits"]) == len(R_new["comment_edits"]) and len(edits) == 3 and all(R_new["comment_edits"][k]["new"] in v_new for k in edits)
     and all(R_new["comment_edits"][k]["old"] == R_old["comment_edits"][k]["old"] for k in edits), "the comment paragraphs of the check file")
NS = OrderedDict((p, numstat(START, C_CHECKS, p)) for p in (VALIDATE, TABLE, READINGS, APPLY))
E24 = entry(24, command=["Steps 1 and 2, the readings"], output=["from the brief: %d rows of the table, %d labels, %d sentences of Step 2" % (len(THIRTEEN), len(labels), len(FIVE))])
E25 = entry(25, command=["--report, which writes nothing"], output=["report exit 0"])
E28 = entry(28, command=["--apply writes the check file and the table from the readings"], output=["apply exit 0", "check exit 0", "CHECK OK"])
E29 = entry(29, command=["the diff of the check file against the tip, without context lines"])
E34 = entry(34, command=["tried on altered copies of the readings in the scratch folder"])
E36 = entry(36, command=["the cases of stop point 1 again"], output=["check exit 0", "CHECK OK"])
E37 = entry(37, command=["the counts of Step 3.2 taken from the table itself"])
codes34 = find(r"^exit codes in the order run: ([01 ]+)$", out_of(34), "entry 34", re.M)
codes36 = find(r"^exit codes in the order run: ([01 ]+)$", out_of(36), "entry 36", re.M)
stop_if_problems()
codes34, codes36 = codes34.group(1).split(), codes36.group(1).split()
left34 = re.findall(r"^   \| Step 4\.7, checks left as they were because the file does not round to the printed value: \[(\d+)\]$", out_of(34), flags=re.M)
need(codes34[0] == "0" and codes34.count("0") - 1 == len(left34) == 2 and set(left34) <= {str(i) for i in ENDS},
     "entry 34: the control, the refused cases and the two cases that leave a check as it was")
need(set(codes36) == {"1"}, "entry 36: a case was not refused")

# ---- Step 4 -------------------------------------------------------------------------------------------------
r_old, r_new = at(START, RESULTS_10B).split("\n"), read(RESULTS_10B).split("\n")
differ = [k for k, (a, b) in enumerate(zip(r_old, r_new)) if a != b]
need(len(r_old) == len(r_new) and len(differ) == 1 and r_new[differ[0]].startswith("**B2. "), "RESULTS_brief10b.md differs from %s in more than the paragraph B2" % START)
stop_if_problems()
PRINTS = r"row T01 of the revised S13 Table prints (.*?) A ruling would settle"
was = find(PRINTS, r_old[differ[0]], "paragraph B2 at " + START)
now = find(PRINTS, r_new[differ[0]], "paragraph B2 now")
stop_if_problems()
need(r_old[differ[0]].replace(was.group(1), "") == r_new[differ[0]].replace(now.group(1), ""), "paragraph B2 differs outside the sentence on row T01")
corrected = find(r"\(Corrected on (\d{4}-\d\d-\d\d), in the closing step of brief 10B: ", now.group(1), "the mark of the correction")
inventory = load(INVENTORY)["rows"]
t01 = [x for x in inventory if x.get("number") == "T01"]
run_1m = load(RUN_1M)
t72 = T[71]
v100k = find(r"the 100k value \((\d\.\d+)\)", new[71]["paper_ref"], "the reference text of check 72")
stop_if_problems()
printed72 = t72["printed_there"].split("; ")
need(len(t01) == 1 and inventory[0] is t01[0] and t01[0]["source_file"] == RUN_1M and "The 1,000,000-permutation run." in t01[0]["note"]
     and run_1m["n_permutations"] == 1000000 and run_1m["obs_null_ratio"] == t01[0]["value"], "row T01 of the closed inventory and the run it names")
need(t72["place_in_the_revised_paper"] == "S13 Table, row T01, column Value; MS:172" and len(printed72) == 2
     and "%.6f" % t01[0]["value"] == printed72[0] == "%.6f" % float(v100k.group(1)), "what S13 Table prints in row T01, and the two values that round to it")
need("ratio of the run with 1,000,000 permutations" in now.group(1) and repr(t01[0]["value"]) in now.group(1) and v100k.group(1) in now.group(1)
     and "rounds to the same six digits" in now.group(1) and corrected.group(1) == DAY, "the corrected sentence")
need("the run with 100,000 permutations" in was.group(1) and "1,000,000" not in was.group(1), "the sentence as it stood at " + START)
md5_10b = hashlib.md5(read(RESULTS_10B).encode("utf-8")).hexdigest()
rerun = kept("b10c_results10b_after.txt")
need("wrote %s:" % RESULTS_10B in rerun and md5_10b in rerun, "the run of the script of brief 10B after the last change did not write the file that is in place")
NS_10B = (numstat(START, "HEAD", RESULTS_10B) if git("diff", "--name-only", "HEAD", "--", RESULTS_10B).strip() == "" else
          tuple(git("diff", "--numstat", START, "--", RESULTS_10B).split()[:2]))
need(NS_10B == ("1", "1"), "RESULTS_brief10b.md: lines added and removed against %s: %s" % (START, NS_10B))
s_old, s_new = at(START, SCRIPT_10B), read(SCRIPT_10B)
need('CLOSE = "%s"' % START in s_new and "CLOSE = " not in s_old and "AS_AT_CLOSE = {" in s_new, "the script of brief 10B: the state it describes")
as_at_close = sorted(set(re.findall(r'A \+ "(/[^"]+)"', s_new[s_new.index("AS_AT_CLOSE = {"):s_new.index("}", s_new.index("AS_AT_CLOSE = {"))])))
need(len(as_at_close) == 4 and '"reproduce/validate.py"' in s_new[s_new.index("AS_AT_CLOSE = {"):s_new.index("}", s_new.index("AS_AT_CLOSE = {"))],
     "the script of brief 10B: the five files that it reads as they stood")
E21 = entry(21, command=["Step 4: row T01 of the closed inventory at the tip"])
E22 = entry(22, command=["Step 4: the script of the results of brief 10B after eight edits"], output=["generator exit 0", md5_10b])

# ---- the files that the step changed ------------------------------------------------------------------------
status = [ln for ln in git("status", "--porcelain").split("\n") if ln]
need(sum(1 for ln in status if ln[3:].startswith(NOT_OF_THE_STEP)) == 4 == sum(1 for ln in status if ln.startswith("?? " + NOT_OF_THE_STEP)),
     "the four untracked files that were there before the step")
CLOSING = [RESULTS_10B, SCRIPT_10B, OUT, SELF, LOG]
touched = ({x for x in git("diff", "--name-only", START, "HEAD").split("\n") if x}
           | {ln[3:] for ln in status if not ln[3:].startswith(NOT_OF_THE_STEP)} | {OUT, LOG})
need(touched == set([PLAN] + FOUR + CLOSING), "the files that the step changed: %s" % sorted(touched))
need(not any(f.startswith(("docs/", "tests/", "figures/", "tables/")) for f in touched), "the step changed a file of the paper, a test or a document")
stop_if_problems()

# ---- the text -----------------------------------------------------------------------------------------------
L = []
w = L.append
w("# Results of brief 10B, closing step: the rulings on gate 1")
w("")
w("Paper PONE-D-26-42571, major revision. Clone `~/cellwarpnext/cellwarp`, branch `plosone-revision`; the tip before the step was `%s`, the "
  "closing commit of brief 10B. This file is written by `%s`: every number in it is read from a tracked record, from the files themselves, "
  "from the history, or from an output that was kept in the scratch folder of the session for an entry of the command log (`%s`), and each "
  "sentence on a state is tied to that state by a check of the script. Entries of the log are cited by their number." % (START, SELF, LOG))
w("")
w("## At the head")
w("")
w("**Step 1.5: nothing to report.** Each of the %d checks that now read an end of an interval reads a stored end that rounds to the end that "
  "Table 1 prints:" % len(ENDS))
w("")
w("| Check | Row of Table 1 | Manuscript line | Table 1 prints | The file stores, lower and upper end | The check expects |")
w("| --- | --- | --- | --- | --- | --- |")
for i, e in ENDS.items():
    w("| %d | %s | %d | %s | %s and %s | %s |" % (i, e["row"], e["line"], e["printed"], held(e["low"]), held(e["high"]), expects(new[i - 1])))
w("")
w("%s So no check is left unchanged under Step 1.5."
  % ("The lower ends round to the printed ones as well." if all(e["low_ok"] for e in ENDS.values()) else
     "Of the lower ends, which no check reads, %s do not round to the printed one."
     % span([i for i, e in ENDS.items() if not e["low_ok"]])))
w("")
w("**Stops: none.** No stop point was reached.")
w("")
w("1. Each of the %d fields of Step 1 was read at the tip before anything was changed (%s) and holds the value that the table of the brief "
  "gives: %d of %d. The record of Fig 4B names the file and the field of check 230 (Step 1.2, below)."
  % (len(THIRTEEN), E13, len(THIRTEEN), len(THIRTEEN)))
w("2. No field needed a change to the checker. The second number of a list is addressed by its position, as check 136 addresses a row of a "
  "list (`%s`): the fields of checks %s end in `.1`. Outside its list of checks, `%s` is the text it was at `%s`."
  % (new[135]["key"], span(second), VALIDATE, START))
w("3. The four gates pass after the change (section 3).")
w("4. The step changed %d files, listed in section 7. None is a file of the paper, a test, a document of the submission or a file of the "
  "upload folder; the check of the upload set and the md5 of the two DOCX are the same before and after (section 4)." % len(touched))
w("")
w("**Departures from the brief, and what was done beyond its words.**")
w("")
w("1. Three comment paragraphs of `%s` were rewritten. They stand before the checks of the mouse lemur, of the cross-atlas intervals and of "
  "the worked example, were written in brief 10B, and said that these checks were as they were, read the file of the submitted run, or were "
  "listed as not settled in `%s`. The brief does not name them; left as they were, they would have been untrue. They were changed as every "
  "other line of the check file was, through the readings (%d of its %d entries `comment_edits`) and the apply script."
  % (VALIDATE, RESULTS_10B, len(edits), len(R_new["comment_edits"])))
w("2. `%s` now reads %d files as they stood at `%s` (the plan, the readings, the apply script, the table of checks and the check file) and the "
  "history up to that commit. Step 4 asks that `%s` still come out of its script; without this the script would describe the table of this "
  "step and stop. It also holds one new check, on row T01 of the closed inventory." % (SCRIPT_10B, len(as_at_close) + 1, START, RESULTS_10B))
w("3. This file is written by a script, `%s`, which is committed with it. The brief names the file and not a script." % SELF)
w("4. The gates and the three results of Step 0.3 that stand here as \"after\" were run after the last change, with every file of the step "
  "in place, this one among them, and before the closing commit, of which this file is a part. The run on the tip after that commit is made "
  "by the script that the closing block of the command log prints, and its results are in the text file beside the zip.")
w("5. The brief calls the class of the %s checks \"changed\". The table writes `value changed`, the word it has had since Step 4 of brief "
  "10B, also for the %d that are pointed elsewhere and keep their expected value; the column `what_was_done` tells the two apart."
  % (mc.group(4), len(as_before)))
w("")
w("## In short")
w("")
w("| Commit | Time | What |")
w("| --- | --- | --- |")
for c in history[:2]:
    w("| `%s` | %s | %s |" % (c[0], c[1], c[2].split(" (")[0]))
w("")
w("The closing commit, which adds this file, its script and the command log and holds the correction of Step 4, follows them.")
w("")
w("- **Step 0** holds: the clone at `%s`, clean apart from the four untracked files of `%s` (%s); before the first change pytest alone gives "
  "%s passed, and the four gates give %s of %s checks, %s tests passed, %s of %s pairs and %s of %s pins, the numbers of rule 2; the check of "
  "the promotion covers %s of %s files, the check of the upload set %s of %s, and the two DOCX have the md5 of the manifest and of the brief (%s)."
  % (START, NOT_OF_THE_STEP, E1, P_BEFORE, G_BEFORE["checks"], G_BEFORE["checks"], G_BEFORE["tests"], G_BEFORE["pairs"], G_BEFORE["pairs"],
     G_BEFORE["pins"], mx.group(7), T_BEFORE["n_prom"], T_BEFORE["n_prom"], T_BEFORE["n_up"], T_BEFORE["n_up"], E5))
w("- **The plan amendment** is the quoted paragraph of the brief, taken from its copy and not typed, with the date of the commit in front "
  "(%s); it was committed alone and first, as `%s` (%s)." % (E8, C_PLAN, E9))
w("- **Step 1**: %d checks read the file of the recomputation. %d keep their expectation (%s); %d have a new one (%s)."
  % (len(THIRTEEN), len(as_before), span(as_before), len(THIRTEEN) - len(as_before), span([i for i in THIRTEEN if i not in as_before])))
w("- **Step 2**: %d checks (%s) keep file, field, expected value and tolerance, are classed as no longer reported, and carry the sentence of "
  "the brief in front of their reference text." % (len(FIVE), span(FIVE)))
w("- **Step 3**: the table has %d rows and none is not settled; the expected counts are confirmed, none is corrected (section 2). Gate 1 has "
  "%d checks and %d pass; the four gates pass (section 3)." % (len(T), N, int(G_AFTER["checks"])))
w("- **Step 4**: row T01 says what the ruling says, and the sentence of section B2 was corrected where it is written (section 5).")
w("- Nothing was pushed, fetched, tagged, deposited or uploaded. No result file was written into, no file of the paper, no test and no "
  "document was changed, and nothing in the upload folder was built again.")
w("")
w("## 1. The 18 checks")
w("")
w("For each check: what it read before, what it reads now, the expectation before and after, and the value that the field holds. \"Before\" "
  "is the check file at `%s`. The values are read from the result files as they are; the checker reads a stored `true` as 1 and a stored "
  "`false` as 0. All %d pass in the run of gate 1 after the last change." % (START, len(EIGHTEEN)))
w("")
w("### Step 1: thirteen checks read the file of the recomputation")
w("")
for i in THIRTEEN:
    c = I[i]
    o, n = c["o"], c["n"]
    w("- **Check %d**, \"%s\"%s. Read before: `%s`, `%s`, expecting %s; that field holds %s. Reads now: `%s`, `%s`, expecting %s%s. "
      "The field holds %s, the value that the table of the brief gives."
      % (i, n["name"], " (until this step: \"%s\")" % o["name"] if i in labels else "", o["file"], o["key"], expects(o), held(c["before"]),
         n["file"], n["key"], expects(n), ", as before" if c["as_now"] else "", held(c["now"])))
w("")
w("### Step 2: five checks that the revised paper no longer reports")
w("")
for i in FIVE:
    c = I[i]
    n = c["n"]
    w("- **Check %d**, \"%s\". Reads, as before, `%s`, `%s`, expecting %s, as before. The field holds %s. Class: no longer reported."
      % (i, n["name"], n["file"], n["key"], expects(n), held(c["now"])))
w("")
w("The reference text of each begins with the sentence of the brief, taken from its copy by a pattern and not typed, and goes on with the "
  "text the check had:")
w("")
w("- Check %d: \"%s\"" % (FIVE[0], I[FIVE[0]]["prefix"].rstrip()))
w("- Checks %s, the same sentence for each: \"%s\"" % (span(FIVE[1:]), I[FIVE[1]]["prefix"].rstrip()))
w("")
w("## 2. The counts of Step 3.2")
w("")
w("`%s` was written again by the apply script, and its `--check` passes: run by the script of this file, it builds the check file and the "
  "table again from the readings and finds both files on disk equal (\"%s\"). No row is \"not settled\"."
  % (TABLE, check_lines[-1]))
w("")
w("| Count | The brief expects | Found in the table |")
w("| --- | --- | --- |")
w("| By class: stands | %s | %d |" % FOUND["stands"])
w("| By class: no longer reported | %s (%s) | %d (%s) |" % (FOUND["no longer reported"][0], mc.group(3), FOUND["no longer reported"][1], span(no_longer)))
w("| By class: changed (`value changed` in the table) | %s | %d |" % FOUND["changed"])
w("| Unchanged in file, field and expected value | %s | %d |" % FOUND["unchanged in file, field and expected value"])
w("| Expected value changed in the file the check reads | %s | %d |" % FOUND["expected value changed in the file the check reads"])
w("| Pointed elsewhere | %s | %d |" % FOUND["pointed elsewhere"])
w("| Of them, with the expected value unchanged | seven (%s) | %d (%s) |" % (ms.group(4), len(as_before), span(as_before)))
w("| Removed | %s | %d |" % FOUND["removed"])
w("| Not settled | %s | %d |" % FOUND["not settled"])
w("")
w("All expected counts are confirmed; none had to be corrected. Of the %d checks pointed elsewhere, %d have a new expected value: the %d "
  "that brief 10B pointed elsewhere and the %d of this step that do not keep theirs (%s). The %d checks that are no longer reported are the "
  "%d that the lookup classed so and the %d of Step 2."
  % (len(elsewhere), len(elsewhere) - len(as_before), len(elsewhere) - len(THIRTEEN), len(THIRTEEN) - len(as_before),
     span([i for i in THIRTEEN if i not in as_before]), len(no_longer), len(no_longer) - len(FIVE), len(FIVE)))
w("")
w("## 3. The gates, before and after")
w("")
w("| Run | Gate 1: checks passed | Gate 2: tests passed | Gate 3: pairs equal | Gate 4: pins |")
w("| --- | --- | --- | --- | --- |")
w("| Rule 2 expects | %s of %s | %s | %s of %s | %s of %s |" % (RULE2["checks"], mx.group(2), RULE2["tests"], RULE2["pairs"], mx.group(5), RULE2["pins"], mx.group(7)))
for label, g in (("Before the first change (%s)" % E5, G_BEFORE), ("After the apply (%s)" % E32, G_APPLY),
                 ("Before the second commit (%s)" % E38, G_COMMIT2), ("After the last change", G_AFTER)):
    w("| %s | %s of %s | %s | %s of %s | %s of %s |" % (label, g["checks"], g["checks"], g["tests"], g["pairs"], g["pairs"], g["pins"], mx.group(7)))
w("")
w("Each run is `sh scripts/run-gates.sh all` and ends with the line that all four gates ran and passed. pytest alone gives %s passed before "
  "the first change (%s) and %s passed after the last. Gate 1 alone, run on the check file as soon as the apply had written it, gives %s of "
  "%s (%s). The run \"after the last change\" is the one of departure 4: it is the last entry of the command log, before its closing block, "
  "that writes `b10c_gates_after.txt`." % (P_BEFORE, E5, P_AFTER, g1_alone.group(1), g1_alone.group(2), E32))
w("")
w("## 4. The three results of Step 0.3, before and after")
w("")
w("| Result | Before the first change (%s) | After the last change |" % E5)
w("| --- | --- | --- |")
w("| `python %s/promote_review_copy.py --check` | %s | %s |" % (PLOS, T_BEFORE["prom"], T_AFTER["prom"]))
w("| `python %s/build_upload_set.py --check` | %s | %s |" % (PLOS, T_BEFORE["up"], T_AFTER["up"]))
w("| md5 of the two DOCX of the upload folder | `%s` (clean) and `%s` (marked-up) | `%s` (clean) and `%s` (marked-up) |"
  % (T_BEFORE["clean"], T_BEFORE["marked"], T_AFTER["clean"], T_AFTER["marked"]))
w("")
w("The two md5 are those of the manifest (`%s`) and of the brief, before and after. Neither DOCX was built again and the upload set was not "
  "written again: the two scripts were run with `--check` only, which writes nothing." % MANIFEST)
w("")
w("## 5. Step 4: the sentence on row T01 of S13 Table")
w("")
w("**Found.** Row T01 is the first of the %d rows of the closed inventory from which S13 Table was written (`%s`), read at the tip (%s). It "
  "holds the value %r, names `%s` as its source file, and its note says \"The 1,000,000-permutation run.\" That file gives the ratio of the "
  "run with %s permutations as the same number. The revised S13 Table prints %s in the row. The value of the run with 100,000 permutations, "
  "as the reference text of check 72 gives it (%s), rounds to the same six digits. So the row says what the ruling says, and the sentence "
  "of section B2 was wrong."
  % (len(inventory), INVENTORY, E21, t01[0]["value"], t01[0]["source_file"], "{:,}".format(run_1m["n_permutations"]), printed72[0], v100k.group(1)))
w("")
w("**Done.** The sentence was corrected where it is written, in `%s`, and marked with its date; `%s` was then written again by its script "
  "(%s). It differs from the file at `%s` in that one paragraph, %s line added and %s removed. Run once more after the last change, the "
  "script writes the same bytes (md5 `%s`)." % (SCRIPT_10B, RESULTS_10B, E22, START, NS_10B[0], NS_10B[1], md5_10b))
w("")
w("- Before: \"row T01 of the revised S13 Table prints %s\"" % was.group(1))
w("- Now: \"row T01 of the revised S13 Table prints %s\"" % now.group(1))
w("")
w("## 6. Step 1 in detail")
w("")
w("**The mechanism.** No expected value was typed into `%s`. File, field, expectation and the value that each field must hold were taken from "
  "the copy of the brief by a pattern and written into the readings, with the three labels and the two sentences of Step 2 (%s); "
  "`--report` then listed what would be done (%s), `--apply` wrote the check file and the table, and `--check` passed (%s). The apply "
  "script was changed for this (%s lines added, %s removed): it takes a ruled expectation, a label, the second number of a printed "
  "string, the record of a figure and a sentence in front of a reference text. It holds each field against the value of the brief, and an "
  "expectation marked \"as now\" against the one the check has. The new provisions were tried on altered copies of the readings in the "
  "scratch folder, each with `--report`, which writes nothing: %d cases in %s, of which the control passes, %d are refused, and %d, in "
  "which the place of the paper does not bear out the stored end, leave the check exactly as it was and list it under Step 4.7, as Step "
  "1.5 asks; and %d cases in %s, all refused, after a missing file or field was made to end with a sentence."
  % (VALIDATE, E24, E25, E28, NS[APPLY][0], NS[APPLY][1], len(codes34), E34, codes34.count("1"), len(left34), len(codes36), E36))
w("")
w("**1.1 Addressing.** Checks %s read the second number of a list of two; their fields end in `.1`, as the field of check 136 ends in the "
  "position of a row. The code of the checker was not touched: the diff of `%s` against `%s` (%s lines added, %s removed) lies inside its "
  "list of checks (%s)." % (span(second), VALIDATE, START, NS[VALIDATE][0], NS[VALIDATE][1], E29))
w("")
w("**1.2 Check 230.** The record of Fig 4B in `%s` (\"%s\") names `%s` as its file and `%s` as its field. The hepatocyte is one of the %d "
  "types that the record includes, and its row holds %s."
  % (FIGURE_VALUES, fig[0]["what"], fig[0]["file"], fig[0]["field"], n_drawn, held(I[230]["now"])))
w("")
w("**1.3 Labels.** Three labels changed and the other ten stayed:")
w("")
for i in sorted(labels):
    w("- Check %d: \"%s\" became \"%s\"." % (i, old_labels[i], labels[i]))
w("")
w("No test names one of the three old labels. The search was made at the tip before the change (%s) and is made again by the script of this "
  "file, whose result follows. `%s` no longer names them. Apart from this file and the command log, these tracked files do:" % (E17, VALIDATE))
w("")
for f, what in WHERE_NAMED.items():
    w("- `%s`, %d line%s: %s." % (f, named[f], "" if named[f] == 1 else "s", what))
w("")
w("None of them was changed for the sake of a label, since no gate fails. The readings and the table are files of this step, and the "
  "notes in them give the old label on purpose.")
w("")
w("**1.4 Reference texts.** One sentence each, and each names the file of the recomputation that the check reads:")
w("")
for i in THIRTEEN:
    w("- %d: %s" % (i, new[i - 1]["paper_ref"]))
w("")
w("**1.5 The agreement of file and paper** is at the head of this file.")
w("")
w("## 7. The commits and the files")
w("")
w("The step changed %d files:" % len(touched))
w("")
w("- `%s`, in the first commit, `%s`: the amendment, a blank line and one paragraph." % (PLAN, C_PLAN))
for p, what in ((VALIDATE, "the check file"), (TABLE, "the table of checks"), (READINGS, "the readings"), (APPLY, "the script that applies them")):
    w("- `%s`, in the second commit, `%s`: %s, %s lines added and %s removed." % (p, C_CHECKS, what, NS[p][0], NS[p][1]))
w("- `%s` and `%s`, in the closing commit: the correction of Step 4." % (RESULTS_10B, SCRIPT_10B))
w("- `%s`, `%s` and `%s`, new in the closing commit." % (OUT, SELF, LOG))
w("")
w("The four untracked files of `%s` were there before the step and were left alone." % NOT_OF_THE_STEP)

stop_if_problems()
text = "\n".join(L) + "\n"
(ROOT / OUT).write_text(text, encoding="utf-8")
print("wrote %s: %d lines, %d characters, md5 %s" % (OUT, len(L), len(text), hashlib.md5(text.encode("utf-8")).hexdigest()))
