#!/usr/bin/env python3
"""
brief10a_pass5_close_step2_check.py -- closing step of the fifth pass of brief 10A, Step 2: the comment over the label
of panel E in the copy docs/submission/plosone/revision/figures/src/polish_figS7.py, and the sentence of item 7 of
its header that speaks of that comment (PLAN.md, brief 10A, amendment 5, item d).

Paper PONE-D-26-42571, major revision, 2026-12-13. The script changes nothing but its own record. It reads

  the copy as the fifth build holds it (git show FIFTH_BUILD), called "before";
  the copy as it stands in the working tree, called "after";
  the record of Part 5 of the fifth pass, brief10a_pass5_s1fig_check.txt, for the md5 that it gives for the script;

and writes brief10a_pass5_close_step2_check.txt with six parts:

  1. the edit: the lines that differ, and whether each is a line of item 7 of the header or the one comment line;
  2. the syntax trees before and after (ast.dump), where they differ, and the tokens that differ;
  3. git diff against the fifth build;
  4. the files of figures/ against the fifth build, and what in the scripts of figures/src/ could read a docstring
     or the text of a script;
  5. the tracked files that hold a checksum of the script as it stood, with the line of each;
  6. the md5 of the script before and after.

Nothing is run or imported from the figure scripts: they are parsed (ast, tokenize) and read as text. The functions
git(), leaves_that_differ() and item_lines() are those of brief10a_pass5_part4_check.py.

Exit status: 0 when the tree without the module docstring is the same, the tokens that differ are the docstring and
the one comment and no other, every changed line is a line of item 7 or that comment line, and no file of figures/out/
differs; 1 when one of these does not hold, which is stop point 3 of the closing step; 2 when a part of this script
could not be made.

Usage:  .venv/bin/python -I -B analysis/redteam/revision/brief10a_pass5_close_step2_check.py
"""

import ast
import difflib
import hashlib
import io
import re
import subprocess
import sys
import tokenize
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
FIFTH_BUILD = "fff6f32"
COPY = "docs/submission/plosone/revision/figures/src/polish_figS7.py"
STEP_1 = "docs/submission/plosone/revision/figures/src/make_figure7.py"    # the script that Step 1 changed
FIGURES = "docs/submission/plosone/revision/figures"
RECORD_OF_PART_5 = HERE / "brief10a_pass5_s1fig_check.txt"
OUT = HERE / "brief10a_pass5_close_step2_check.txt"
ITEM = 7                                       # the item of the header list that the brief names
FUNCTION = "panel_stability"                   # the function in which the comment stands
READS_SOURCE = r"__doc__|\binspect\b|getsource|linecache|\btokenize\b"   # ways to read a docstring or a script's text
# the files of this folder that report on the fifth pass and on its closing step: they quote checksums in sentences
REPORTS = re.compile(r"analysis/redteam/revision/[A-Za-z_]*brief10a_pass5[A-Za-z0-9_]*\.(md|txt|log|py|csv|patch)$")

sys.dont_write_bytecode = True


def git(*args):
    done = subprocess.run(["git", *args], capture_output=True, cwd=str(REPO))
    if done.returncode != 0:
        raise RuntimeError("git %s: %s" % (" ".join(args), done.stderr.decode("utf-8", "replace").strip()))
    return done.stdout


def leaves_that_differ(a, b, path="Module"):
    """The places at which two syntax trees differ, as (path, what stands there before, what after)."""
    if type(a) is not type(b):
        return [(path, type(a).__name__, type(b).__name__)]
    if isinstance(a, ast.AST):
        out = []
        for name in a._fields:
            out += leaves_that_differ(getattr(a, name, None), getattr(b, name, None), "%s.%s" % (path, name))
        return out
    if isinstance(a, list):
        if len(a) != len(b):
            return [(path, "%d members" % len(a), "%d members" % len(b))]
        out = []
        for k, (x, y) in enumerate(zip(a, b)):
            out += leaves_that_differ(x, y, "%s[%d]" % (path, k))
        return out
    return [] if a == b else [(path, a, b)]


def item_lines(lines, number):
    """The lines (numbered from 1) of an item of the header list: from the line that begins with two blanks, the
    number and a full stop to the line before the next empty line, the next item or the end of the docstring."""
    starts = [k for k, x in enumerate(lines) if re.match(r"  %d\. " % number, x)]
    if len(starts) != 1:
        raise RuntimeError("%d lines begin item %d" % (len(starts), number))
    end = starts[0] + 1
    while (end < len(lines) and lines[end].strip() and lines[end].strip() != '"""'
           and not re.match(r" {1,2}\d+\. ", lines[end])):
        end += 1
    return starts[0] + 1, end


def main():
    w = []
    before_bytes = git("show", "%s:%s" % (FIFTH_BUILD, COPY))
    after_bytes = (REPO / COPY).read_bytes()
    before, after = before_bytes.decode("utf-8"), after_bytes.decode("utf-8")
    t_before, t_after = ast.parse(before), ast.parse(after)
    b_lines, a_lines = before.split("\n"), after.split("\n")

    w.append("Closing step of the fifth pass of brief 10A, Step 2: the comment over the label of panel E in %s, and the "
             "sentence of item %d of its header on that comment" % (COPY, ITEM))
    w.append("Written by analysis/redteam/revision/brief10a_pass5_close_step2_check.py. 'before' is the file of the "
             "fifth build (%s); 'after' is the working file." % FIFTH_BUILD)
    w.append("")

    # ---- 1. the edit --------------------------------------------------------------------------------------
    w.append("1. The edit")
    doc_b, doc_a = t_before.body[0], t_after.body[0]
    is_doc = all(isinstance(d, ast.Expr) and isinstance(d.value, ast.Constant) and isinstance(d.value.value, str)
                 for d in (doc_b, doc_a))
    if not is_doc:
        raise RuntimeError("the first statement of the script is not a docstring")
    b_item, a_item = item_lines(b_lines, ITEM), item_lines(a_lines, ITEM)
    codes = [c for c in difflib.SequenceMatcher(None, b_lines, a_lines, autojunk=False).get_opcodes() if c[0] != "equal"]
    changed_before = [k + 1 for _, i1, i2, _, _ in codes for k in range(i1, i2)]
    changed_after = [k + 1 for _, _, _, j1, j2 in codes for k in range(j1, j2)]
    out_b = [k for k in changed_before if not b_item[0] <= k <= b_item[1]]
    out_a = [k for k in changed_after if not a_item[0] <= k <= a_item[1]]
    fn_b = [n for n in t_before.body if isinstance(n, ast.FunctionDef) and n.name == FUNCTION]
    fn_a = [n for n in t_after.body if isinstance(n, ast.FunctionDef) and n.name == FUNCTION]
    if len(fn_b) != 1 or len(fn_a) != 1:
        raise RuntimeError("the function %s() is not found once" % FUNCTION)
    one_comment = (len(out_b) == 1 and len(out_a) == 1
                   and b_lines[out_b[0] - 1].lstrip().startswith("#") and a_lines[out_a[0] - 1].lstrip().startswith("#")
                   and fn_b[0].lineno <= out_b[0] <= fn_b[0].end_lineno
                   and fn_a[0].lineno <= out_a[0] <= fn_a[0].end_lineno)
    w.append("   Lines of the file before: %d; after: %d. The header is the docstring of the module, lines %d to %d before "
             "and %d to %d after; item %d of its list stands on lines %d to %d before and %d to %d after."
             % (len(b_lines) - 1, len(a_lines) - 1, doc_b.lineno, doc_b.end_lineno, doc_a.lineno, doc_a.end_lineno,
                ITEM, b_item[0], b_item[1], a_item[0], a_item[1]))
    w.append("   Lines that the edit takes out: %s; lines that it puts in: %s. Of them outside item %d: %s before and %s "
             "after. That one line is a comment (it begins with #) inside %s() (lines %d to %d before, %d to %d after), "
             "before and after: %s. So every changed line is a line of item %d of the header or that one comment "
             "line: %s."
             % (", ".join(map(str, changed_before)), ", ".join(map(str, changed_after)), ITEM,
                ", ".join(map(str, out_b)) or "none", ", ".join(map(str, out_a)) or "none", FUNCTION,
                fn_b[0].lineno, fn_b[0].end_lineno, fn_a[0].lineno, fn_a[0].end_lineno, one_comment, ITEM, one_comment))
    w.append("   Item %d before:" % ITEM)
    w.extend("      %3d| %s" % (k, b_lines[k - 1]) for k in range(b_item[0], b_item[1] + 1))
    w.append("   Item %d after:" % ITEM)
    w.extend("      %3d| %s" % (k, a_lines[k - 1]) for k in range(a_item[0], a_item[1] + 1))
    widest = max(len(a_lines[k - 1]) for k in range(a_item[0], a_item[1] + 1))
    w.append("   The longest line of the item after: %d characters; the longest line of the items of the header before: "
             "%d." % (widest, max(len(x) for x in b_lines[doc_b.lineno - 1:doc_b.end_lineno]
                                  if re.match(r"  \d+\. |     \S", x))))
    if one_comment:
        kb, ka = out_b[0], out_a[0]
        w.append("   The comment line before:")
        w.append("      %3d| %s" % (kb, b_lines[kb - 1]))
        w.append("   The comment line after, with the two statements under it (the line at 200 and its label):")
        under = [n for n in fn_a[0].body if n.lineno > ka][:2]
        last = under[-1].end_lineno if under else ka
        w.extend("      %3d| %s" % (k, a_lines[k - 1]) for k in range(ka, last + 1))
    w.append("")

    # ---- 2. the syntax trees and the tokens ---------------------------------------------------------------
    w.append("2. The syntax trees (ast.dump) and the tokens")
    same_whole = ast.dump(t_before) == ast.dump(t_after)
    leaves = leaves_that_differ(t_before, t_after)
    only_doc = len(leaves) == 1 and leaves[0][0] == "Module.body[0].value.value"
    w.append("   ast.dump of the whole tree, before against after: %s. Nodes of the tree before: %d; after: %d. Places at "
             "which the two trees differ: %d%s. The one place is the docstring: %s."
             % ("the same" if same_whole else "NOT the same", sum(1 for _ in ast.walk(t_before)),
                sum(1 for _ in ast.walk(t_after)), len(leaves),
                "".join(" (%s, a string of %d characters before and %d after)" % (p, len(x), len(y))
                        for p, x, y in leaves if isinstance(x, str) and isinstance(y, str)), only_doc))
    rest_b = ast.Module(body=t_before.body[1:], type_ignores=[])
    rest_a = ast.Module(body=t_after.body[1:], type_ignores=[])
    same_rest = ast.dump(rest_b) == ast.dump(rest_a)
    same_places = ast.dump(rest_b, include_attributes=True) == ast.dump(rest_a, include_attributes=True)
    w.append("   ast.dump of the tree without its first statement (the docstring), that is of every statement of the "
             "code: %s (%d nodes). With the positions of the nodes included (line and column of each): %s. A comment "
             "is not a node of the tree."
             % ("the same" if same_rest else "NOT the same", sum(1 for _ in ast.walk(rest_b)),
                "the same" if same_places else "NOT the same"))
    tok_b = list(tokenize.generate_tokens(io.StringIO(before).readline))
    tok_a = list(tokenize.generate_tokens(io.StringIO(after).readline))
    tok_diff = [k for k, (x, y) in enumerate(zip(tok_b, tok_a)) if (x.type, x.string) != (y.type, y.string)]
    w.append("   Tokens before: %d; after: %d. Tokens that differ: %d%s."
             % (len(tok_b), len(tok_a), len(tok_diff) + abs(len(tok_b) - len(tok_a)),
                "".join(" (token %d, a %s, line %d before and line %d after)"
                        % (k + 1, tokenize.tok_name[tok_b[k].type], tok_b[k].start[0], tok_a[k].start[0])
                        for k in tok_diff)))
    doc_tok = [k for k in tok_diff if tok_b[k].type == tokenize.STRING and tok_a[k].type == tokenize.STRING
               and ast.literal_eval(tok_b[k].string) == ast.get_docstring(t_before, clean=False)
               and ast.literal_eval(tok_a[k].string) == ast.get_docstring(t_after, clean=False)]
    com_tok = [k for k in tok_diff if tok_b[k].type == tokenize.COMMENT and tok_a[k].type == tokenize.COMMENT
               and one_comment and tok_b[k].start[0] == out_b[0] and tok_a[k].start[0] == out_a[0]
               and tok_b[k].string == b_lines[out_b[0] - 1].strip() and tok_a[k].string == a_lines[out_a[0] - 1].strip()]
    only_two = (len(tok_b) == len(tok_a) and len(tok_diff) == 2 and len(doc_tok) == 1 and len(com_tok) == 1
                and sorted(doc_tok + com_tok) == tok_diff)
    w.append("   Of them the string of the module docstring: %d; the comment of the one comment line, the whole of that "
             "line but its indent: %d; any other token: %d. So the tokens that differ are the docstring and that one "
             "comment, and no other: %s."
             % (len(doc_tok), len(com_tok), len(tok_diff) - len(doc_tok) - len(com_tok), only_two))
    w.append("")

    # ---- 3. git diff --------------------------------------------------------------------------------------
    w.append("3. git diff against the fifth build")
    diff_now = git("diff", "--no-color", "--no-ext-diff", FIFTH_BUILD, "--", COPY).decode("utf-8")
    hunks = re.findall(r"(?m)^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", diff_now)
    minus = [x[1:] for x in diff_now.split("\n") if x.startswith("-") and not x.startswith("---")]
    plus = [x[1:] for x in diff_now.split("\n") if x.startswith("+") and not x.startswith("+++")]
    diff_holds = (minus == [b_lines[k - 1] for k in changed_before] and plus == [a_lines[k - 1] for k in changed_after])
    w.append("   Hunks: %d; lines taken out: %d; lines put in: %d. The lines that git diff takes out and puts in are the "
             "changed lines of part 1, in their order: %s. So git diff shows the lines of item %d and the one comment "
             "line, and no other: %s." % (len(hunks), len(minus), len(plus), diff_holds, ITEM, diff_holds and one_comment))
    w.append("   git diff as it prints:")
    w.extend("      " + x for x in diff_now.rstrip("\n").split("\n"))
    w.append("")

    # ---- 4. the files of figures/ -------------------------------------------------------------------------
    w.append("4. The files of %s/ against the fifth build" % FIGURES)
    listing = [x for x in git("ls-tree", "-r", "--name-only", FIFTH_BUILD, FIGURES + "/").decode("utf-8").split("\n") if x]
    differ = [x for x in listing if not (REPO / x).is_file() or (REPO / x).read_bytes() != git("show", "%s:%s" % (FIFTH_BUILD, x))]
    out_files = [x for x in listing if x.startswith(FIGURES + "/out/")]
    untracked = [x[3:] for x in git("status", "--porcelain=v1", "--untracked-files=all", "--", FIGURES).decode("utf-8").split("\n")
                 if x.startswith("??")]
    s1 = sorted(x.rsplit("/", 1)[1] for x in out_files if x.rsplit("/", 1)[1].startswith("S1_Fig."))
    w.append("   Files of the folder in the fifth build: %d, of them in out/: %d. Files that differ from the fifth build "
             "now: %d%s. They are the script of Step 1 and this script, and no other: %s. Files of out/ that differ: %d. "
             "Files in the folder that git does not track and does not ignore: %d. S1 Fig was not rebuilt: its files "
             "in out/ (%s) are among those that do not differ."
             % (len(listing), len(out_files), len(differ), (" (" + ", ".join(x[len(FIGURES) + 1:] for x in differ) + ")")
                if differ else "", sorted(differ) == sorted([COPY, STEP_1]), sum(x in out_files for x in differ),
                len(untracked), ", ".join(x for x in s1 if (FIGURES + "/out/" + x) not in differ)))
    readers = []
    scripts = sorted((REPO / FIGURES / "src").glob("*.py"))
    for path in scripts:
        code = path.read_text(encoding="utf-8")
        body = ast.parse(code)
        # looked for in the code alone: the docstring of each script and its comments are left out
        doc = body.body[0] if (body.body and isinstance(body.body[0], ast.Expr)
                               and isinstance(getattr(body.body[0], "value", None), ast.Constant)
                               and isinstance(body.body[0].value.value, str)) else None
        skip = set(range(doc.lineno, doc.end_lineno + 1)) if doc else set()
        for tok in tokenize.generate_tokens(io.StringIO(code).readline):
            if tok.type in (tokenize.NAME, tokenize.STRING) and tok.start[0] not in skip and re.search(READS_SOURCE, tok.string):
                readers.append("%s:%d" % (path.name, tok.start[0]))
    w.append("   Neither a comment nor the docstring reaches the figure: the code of the script is the same (part 2), and "
             "in the code of the %d scripts of %s/src/ the names and strings that would read a docstring or the text "
             "of a script (__doc__, inspect, getsource, linecache, tokenize) number %d%s."
             % (len(scripts), FIGURES, len(readers), (" (" + ", ".join(readers) + ")") if readers else ""))
    w.append("")

    # ---- 5. tracked files that hold a checksum of the script ----------------------------------------------
    w.append("5. Tracked files that hold a checksum of the script")
    sums = {}
    for label, data in (("before", before_bytes), ("after", after_bytes)):
        sums[label] = {"md5": hashlib.md5(data).hexdigest(), "sha1": hashlib.sha1(data).hexdigest(),
                       "sha256": hashlib.sha256(data).hexdigest(),
                       "git blob": hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()}
    found = []
    for label in ("before", "after"):
        for kind, value in sums[label].items():
            for n in (len(value), 16, 12, 10, 8):
                done = subprocess.run(["git", "grep", "-n", "-I", "-F", "-e", value[:n], "--", "."],
                                      capture_output=True, text=True, cwd=str(REPO))
                for hit in done.stdout.split("\n"):
                    if not hit:
                        continue
                    name, number, line = hit.split(":", 2)
                    if name != str(OUT.relative_to(REPO)):
                        found.append((name, int(number), label, kind, n, line))
    w.append("   Checksums of the script as it stood (before): %s. After: %s."
             % ("; ".join("%s %s" % kv for kv in sums["before"].items()),
                "; ".join("%s %s" % kv for kv in sums["after"].items())))
    names = sorted({f[0] for f in found})
    places = sorted({(f[0], f[1]) for f in found})
    w.append("   Searched in every tracked text file of the clone (git grep), each checksum whole and its first 16, 12, 10 "
             "and 8 characters: files found: %d, lines found: %d. This record itself is left out of the search."
             % (len(names), len(places)))
    for name, number in places:
        here = [f for f in found if (f[0], f[1]) == (name, number)]
        longest = {}
        for _, _, label, kind, n, _ in here:
            longest[(label, kind)] = max(n, longest.get((label, kind), 0))
        line = here[0][5].strip()
        w.append("      %s, line %d: %s. The line%s: %s"
                 % (name, number, "; ".join("%s of the script %s%s" % (kind, label, "" if n == len(sums[label][kind])
                                                                     else " (its first %d characters)" % n)
                                            for (label, kind), n in sorted(longest.items())),
                    "" if len(line) <= 260 else ", its first 260 characters", line[:260]))
    others = [x for x in names if not REPORTS.search(x)]
    w.append("   Of the files found, %d are files of the fifth pass in analysis/redteam/revision/ (its reports, its "
             "records, its scripts and its command log), which quote the checksum from Part 5 of the pass. Files found "
             "outside them: %d%s. Each line found is left as it is: it says what the script was when the fifth pass "
             "ended."
             % (len(names) - len(others), len(others), (" (" + ", ".join(others) + ")") if others else ""))
    w.append("   So no tracked file outside the files of the fifth pass holds a checksum of this script: %s." % (not others))
    w.append("")

    # ---- 6. the md5 ---------------------------------------------------------------------------------------
    w.append("6. The md5 of the script")
    record = RECORD_OF_PART_5.read_text(encoding="utf-8")
    given = re.search(r"(?m)^\s*src/polish_figS7\.py\s+md5 [0-9a-f]{32} -> ([0-9a-f]{32});", record)
    if not given:
        raise RuntimeError("the record of Part 5 does not give the md5 of the script")
    md5_before_holds = sums["before"]["md5"] == given.group(1)
    w.append("   Before: md5 %s, %d bytes; it is the md5 that the record of Part 5 (%s) gives for the script of the fifth "
             "build: %s. After: md5 %s, %d bytes."
             % (sums["before"]["md5"], len(before_bytes), RECORD_OF_PART_5.name, md5_before_holds, sums["after"]["md5"],
                len(after_bytes)))
    w.append("")

    # ---- the result ---------------------------------------------------------------------------------------
    w.append("Result")
    shown = [
        ("the syntax tree without the module docstring is the same before and after (ast.dump)", same_rest),
        ("the whole tree differs in the docstring and in no other place", (not same_whole) and only_doc),
        ("the tokens that differ are the docstring and that one comment, and no other", only_two),
        ("every changed line is a line of item %d of the header or the one comment line" % ITEM, one_comment),
        ("git diff shows those lines and no other", diff_holds and one_comment),
        ("no file of %s/out/ differs from the fifth build" % FIGURES, not any(x in out_files for x in differ)),
        ("of the files of %s/ the two scripts of the closing step alone differ from the fifth build" % FIGURES,
         sorted(differ) == sorted([COPY, STEP_1])),
        ("the script before is the script of the fifth build, by the md5 of the record of Part 5", md5_before_holds),
    ]
    w.extend("   %s: %s." % row for row in shown)
    all_hold = all(v for _, v in shown)
    w.append("   RESULT: %s" % ("every one of these holds; stop point 3 of the closing step is not reached." if all_hold
                                else "STOP POINT 3 of the closing step: not every one of these holds."))
    OUT.write_text("\n".join(w) + "\n", encoding="utf-8")
    print("\n".join(w))
    print("wrote %s (%d lines)" % (OUT.relative_to(REPO), len(w)))
    return 0 if all_hold else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:                  # a part of this script could not be made
        print("the check did not run: %s: %s" % (type(error).__name__, error))
        sys.exit(2)
