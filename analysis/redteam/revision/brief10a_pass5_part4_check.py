#!/usr/bin/env python3
"""
brief10a_pass5_part4_check.py -- Part 4 of the fifth pass of brief 10A: one sentence in the header of the copy of
the Fig 5 build script, docs/submission/plosone/revision/figures/src/make_figure7.py, and stop point 7.

Paper PONE-D-26-42571, major revision, 2026-12-13. The script changes nothing but its own record. It reads

  the copy as the fourth build holds it (git show FOURTH_BUILD), called "before";
  the stored edit, brief10a_pass5_part4_make_figure7.patch, which is the output of git diff while the edit stood in
  the working file; "after" is the text that the patch makes of "before";
  the copy as it stands in the working tree;
  the source of the copy, analysis/conserved_contribution/make_figure7.py (read, not run);

and writes brief10a_pass5_part4_check.txt with seven parts:

  1. the two facts of step 1: the source holds a check of the ceiling against the cell-split aggregates, the copy
     holds none, and the copy draws the stored value;
  2. what the header is: a comment or a node of the syntax tree;
  3. the edit: the lines of the copy that the patch changes, and whether all of them are lines of item 7;
  4. the syntax trees before and after (ast.dump), where they differ, and the tokens;
  5. the files of figures/ against the fourth build;
  6. the tracked files that hold a checksum of the copy;
  7. the working file: the text before, or the text after.

Nothing is run or imported from the two figure scripts: they are parsed (ast, tokenize) and read as text.

Exit status: 1 when ast.dump of the whole tree differs between before and after, which is stop point 7 as the
fifth-pass brief words it ("the syntax tree of the script differs after the edit"); 0 when it does not; 2 when a
part of this script could not be made.

Usage:  .venv/bin/python -I -B analysis/redteam/revision/brief10a_pass5_part4_check.py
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
FOURTH_BUILD = "c13e86f"
COPY = "docs/submission/plosone/revision/figures/src/make_figure7.py"
SOURCE = "analysis/conserved_contribution/make_figure7.py"
FIGURES = "docs/submission/plosone/revision/figures"
PATCH = HERE / "brief10a_pass5_part4_make_figure7.patch"
OUT = HERE / "brief10a_pass5_part4_check.txt"
ITEM = 7                                       # the item of the header list that the brief names
STORED_KEY = "ceiling_cellsplit_spearman_median"   # the key of the stored result that the brief names (point 8)

sys.dont_write_bytecode = True


def git(*args):
    done = subprocess.run(["git", *args], capture_output=True, cwd=str(REPO))
    if done.returncode != 0:
        raise RuntimeError("git %s: %s" % (" ".join(args), done.stderr.decode("utf-8", "replace").strip()))
    return done.stdout


def apply_patch(text, patch):
    """The text that a unified diff of one file makes of a text. Every context line and every removed line of the
    patch must stand in the text where the patch says."""
    src, out, pos = text.split("\n"), [], 0
    for hunk in re.split(r"(?m)^@@ ", patch)[1:]:
        head, *body = hunk.split("\n")
        start = int(re.match(r"-(\d+)", head).group(1)) - 1
        out.extend(src[pos:start])
        pos = start
        for line in body:
            if line.startswith("+"):
                out.append(line[1:])
            elif line.startswith("-") or line.startswith(" "):
                if src[pos] != line[1:]:
                    raise RuntimeError("the patch does not apply at line %d" % (pos + 1))
                if line.startswith(" "):
                    out.append(src[pos])
                pos += 1
    return "\n".join(out + src[pos:])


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


def code_strings(tree):
    """Every string constant of a tree but its docstring, with its line."""
    doc = tree.body[0].value if (tree.body and isinstance(tree.body[0], ast.Expr)
                                 and isinstance(getattr(tree.body[0], "value", None), ast.Constant)
                                 and isinstance(tree.body[0].value.value, str)) else None
    return [(n.lineno, n.value) for n in ast.walk(tree)
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and n is not doc]


def names_of(tree):
    """Every name, attribute and argument name of a tree."""
    return ({n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
            | {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
            | {n.arg for n in ast.walk(tree) if isinstance(n, ast.arg)})


def item_lines(lines, number):
    """The lines (numbered from 1) of an item of the header list: from the line that begins with two blanks, the
    number and a full stop to the line before the next empty line or the next item."""
    starts = [k for k, x in enumerate(lines) if re.match(r"  %d\. " % number, x)]
    if len(starts) != 1:
        raise RuntimeError("%d lines begin item %d" % (len(starts), number))
    end = starts[0] + 1
    while end < len(lines) and lines[end].strip() and not re.match(r" {1,2}\d+\. ", lines[end]):
        end += 1
    return starts[0] + 1, end


def main():
    w = []
    before = git("show", "%s:%s" % (FOURTH_BUILD, COPY)).decode("utf-8")
    patch = PATCH.read_text(encoding="utf-8")
    after = apply_patch(before, patch)
    working = (REPO / COPY).read_text(encoding="utf-8")
    source = (REPO / SOURCE).read_text(encoding="utf-8")
    t_before, t_after, t_source = ast.parse(before), ast.parse(after), ast.parse(source)
    b_lines, a_lines = before.split("\n"), after.split("\n")

    w.append("Part 4 of the fifth pass of brief 10A: the sentence of item %d in the header of %s" % (ITEM, COPY))
    w.append("Written by analysis/redteam/revision/brief10a_pass5_part4_check.py. 'before' is the file of the fourth "
             "build (%s); 'after' is what the stored edit (%s) makes of it." % (FOURTH_BUILD, PATCH.name))
    w.append("")

    # ---- 1. the two facts ---------------------------------------------------------------------------------
    w.append("1. The two facts of step 1")
    # the check in the source: the module-level `if` whose body recomputes the ceiling and stops when it disagrees
    checks = [n for n in t_source.body if isinstance(n, ast.If)
              and any(isinstance(x, ast.Raise) for x in ast.walk(n))
              and any("ceiling" in s for _, s in code_strings(ast.Module(body=[n], type_ignores=[])))]
    if len(checks) != 1:
        raise RuntimeError("%d statements of the source look like the check of the ceiling" % len(checks))
    check = checks[0]
    # the sentence written below about the check is tied to its code: it stops with SystemExit under a comparison
    # with a tolerance, and its else branch prints the word "skipped"
    stops_on_tolerance = any(isinstance(n, ast.If) and any(isinstance(c, ast.Name) and "TOLERANCE" in c.id
                                                           for c in ast.walk(n.test))
                             and any(isinstance(x, ast.Raise) and "SystemExit" in ast.unparse(x) for x in n.body)
                             for n in ast.walk(check))
    else_says_skipped = any("skipped" in s for n in check.orelse
                            for _, s in code_strings(ast.Module(body=[n], type_ignores=[])))
    if not (stops_on_tolerance and else_says_skipped):
        raise RuntimeError("the check of the source is not of the form that the record describes")
    in_test = sorted({n.id for n in ast.walk(check.test) if isinstance(n, ast.Name)} - set(dir(__builtins__)))
    assigned = [n for n in t_source.body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id in in_test for t in n.targets)]
    files = sorted({s for n in assigned for _, s in code_strings(ast.Module(body=[n], type_ignores=[]))})
    # the constants of the check: names in capitals that the check reads, that the source assigns once at the level
    # of the module, and that no other statement of the source reads
    capitals = sorted({n.id for n in ast.walk(check) if isinstance(n, ast.Name) and n.id.isupper() and len(n.id) > 2})
    own_names = []
    for name in capitals:
        sets = [n for n in t_source.body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == name for t in n.targets)]
        elsewhere = [n for n in t_source.body if n is not check and n not in sets
                     and any(isinstance(x, ast.Name) and x.id == name for x in ast.walk(n))]
        if len(sets) == 1 and not elsewhere:
            own_names.append("%s (line %d)" % (name, sets[0].lineno))
    w.append("   The source (%s) holds the check: the statement of lines %d to %d, 'if %s:', reads the files named in "
             "line %d (%s), computes the ceiling again and stops with SystemExit when it differs from the stored value "
             "by more than the tolerance; its 'else' (line %d) prints that the check is skipped. It runs when those "
             "files are on disk." % (SOURCE, check.lineno, check.end_lineno, ast.unparse(check.test),
                                     assigned[0].lineno if assigned else 0, ", ".join(files),
                                     check.orelse[0].lineno if check.orelse else 0))
    copy_names, copy_strings = names_of(t_before), code_strings(t_before)
    hits_names = [n for n in own_names if n.split(" ")[0] in copy_names]
    hits_files = [(k, s) for k, s in copy_strings if any(f in s for f in files)]
    w.append("   Constants that the source sets for the check and reads nowhere else (%d: %s): found among the names of "
             "the code of the copy: %d. The file names of the check in a string of the copy: %d."
             % (len(own_names), ", ".join(own_names), len(hits_names), len(hits_files)))
    agg = sorted({s for _, s in copy_strings if re.search(r"agg_", s)})
    w.append("   Strings of the copy that name an aggregate file (%d): %s." % (len(agg), "; ".join(agg)))
    stops = [n for n in ast.walk(t_before) if isinstance(n, ast.Raise)]
    stop_texts = []
    for n in stops:
        text = " ".join(s for _, s in code_strings(ast.Module(body=[n], type_ignores=[])))
        stop_texts.append((n.lineno, text))
    about_ceiling = [(k, s) for k, s in stop_texts if "ceiling" in s]
    w.append("   Statements of the copy that stop the build (raise): %d, at lines %s; of them with the word 'ceiling' in "
             "their message: %d." % (len(stops), ", ".join(str(k) for k, _ in stop_texts), len(about_ceiling)))
    reads = [n for n in ast.walk(t_before) if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call)
             and any(isinstance(x, ast.Constant) and x.value == STORED_KEY for x in ast.walk(n.value))]
    if len(reads) != 1:
        raise RuntimeError("%d assignments of the copy read %s" % (len(reads), STORED_KEY))
    read = reads[0]
    keys = [t.slice.value for t in ast.walk(read.targets[0]) if isinstance(t, ast.Subscript)
            and isinstance(t.slice, ast.Constant)]
    uses = sorted((n.lineno, type(n.ctx).__name__) for n in ast.walk(t_before) if isinstance(n, ast.Subscript)
                  and isinstance(n.slice, ast.Constant) and n.slice.value == keys[0])
    draws = [n for n in ast.walk(t_before) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
             and any(isinstance(x, ast.Subscript) and isinstance(x.slice, ast.Constant) and x.slice.value == keys[0]
                     for a in n.args for x in ast.walk(a))]
    w.append("   The copy draws the stored value: lines %d to %d assign %s from the call %s(...), whose arguments name the "
             "key %r of %s. The subscript [%r] stands in the code of the copy %d times (%s); the place where it is read "
             "is an argument of the call %s(...) of line %d, which draws the line."
             % (read.lineno, read.end_lineno, ast.unparse(read.targets[0]), ast.unparse(read.value.func), STORED_KEY,
                [s for _, s in copy_strings if s.endswith("donor_stability_results.json")][0], keys[0], len(uses),
                "; ".join("line %d, %s" % (k, {"Store": "written", "Load": "read"}[c]) for k, c in uses),
                ast.unparse(draws[0].func) if draws else "?", draws[0].lineno if draws else 0))
    fact_1 = bool(own_names) and bool(files) and not hits_names and not hits_files and not about_ceiling
    fact_2 = len(uses) == 2 and len(draws) == 1 and uses[0] == (read.lineno, "Store")
    w.append("   So: the copy holds no check of the ceiling against the cell-split aggregates: %s; it draws the ceiling "
             "from the stored result and from nothing else: %s." % (fact_1, fact_2))
    w.append("")

    # ---- 2. what the header is ----------------------------------------------------------------------------
    w.append("2. What the header is")
    first = t_before.body[0]
    is_doc = (isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant)
              and isinstance(first.value.value, str) and ast.get_docstring(t_before, clean=False) == first.value.value)
    b_item, a_item = item_lines(b_lines, ITEM), item_lines(a_lines, ITEM)
    comments = [t for t in tokenize.generate_tokens(io.StringIO(before).readline) if t.type == tokenize.COMMENT]
    in_comments = [t.start[0] for t in comments if b_item[0] <= t.start[0] <= b_item[1]]
    w.append("   The first statement of the module is a string, lines %d to %d, and it is the docstring of the module: %s. "
             "Item %d of its list stands on lines %d to %d, inside that string. Comments (lines that begin with #) "
             "among those lines: %d. So the header is not a comment: it is a node of the syntax tree."
             % (first.lineno, first.end_lineno, is_doc, ITEM, b_item[0], b_item[1], len(in_comments)))
    doc_reads = []
    for path in sorted((REPO / FIGURES / "src").glob("*.py")):
        for k, line in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
            if "__doc__" in line:
                doc_reads.append("%s:%d" % (path.name, k))
    w.append("   Lines of the scripts of %s/src/ that read a docstring (__doc__): %d%s."
             % (FIGURES, len(doc_reads), (" (" + ", ".join(doc_reads) + ")") if doc_reads else ""))
    w.append("")

    # ---- 3. the edit --------------------------------------------------------------------------------------
    w.append("3. The edit")
    codes = [c for c in difflib.SequenceMatcher(None, b_lines, a_lines, autojunk=False).get_opcodes() if c[0] != "equal"]
    changed_before = [k + 1 for _, i1, i2, _, _ in codes for k in range(i1, i2)]
    changed_after = [k + 1 for _, _, _, j1, j2 in codes for k in range(j1, j2)]
    inside = (all(b_item[0] <= k <= b_item[1] for k in changed_before)
              and all(a_item[0] <= k <= a_item[1] for k in changed_after))
    w.append("   Lines of the file before: %d; after: %d. Lines that the edit takes out: %s; lines that it puts in: %s. "
             "Item %d stands on lines %d to %d before and %d to %d after. Every changed line is a line of item %d: %s."
             % (len(b_lines) - 1, len(a_lines) - 1, ", ".join(map(str, changed_before)),
                ", ".join(map(str, changed_after)), ITEM, b_item[0], b_item[1], a_item[0], a_item[1], ITEM, inside))
    w.append("   Item %d before:" % ITEM)
    w.extend("      %3d| %s" % (k, b_lines[k - 1]) for k in range(b_item[0], b_item[1] + 1))
    w.append("   Item %d after:" % ITEM)
    w.extend("      %3d| %s" % (k, a_lines[k - 1]) for k in range(a_item[0], a_item[1] + 1))
    w.append("   The stored edit (git diff of the working file while the edit stood):")
    w.extend("      " + x for x in patch.rstrip("\n").split("\n"))
    w.append("")

    # ---- 4. the syntax trees ------------------------------------------------------------------------------
    w.append("4. The syntax trees (ast.dump) and the tokens")
    same_whole = ast.dump(t_before) == ast.dump(t_after)
    leaves = leaves_that_differ(t_before, t_after)
    nodes = sum(1 for _ in ast.walk(t_before))
    w.append("   ast.dump of the whole tree, before against after: %s. Nodes of the tree before: %d; after: %d. Places at "
             "which the two trees differ: %d%s."
             % ("the same" if same_whole else "NOT the same", nodes, sum(1 for _ in ast.walk(t_after)), len(leaves),
                "".join(" (%s, a string of %d characters before and %d after)" % (p, len(x), len(y))
                        for p, x, y in leaves if isinstance(x, str) and isinstance(y, str))))
    only_doc = len(leaves) == 1 and leaves[0][0] == "Module.body[0].value.value"
    rest_b = ast.Module(body=t_before.body[1:], type_ignores=[])
    rest_a = ast.Module(body=t_after.body[1:], type_ignores=[])
    same_rest = ast.dump(rest_b) == ast.dump(rest_a)
    shift = {(y.lineno - x.lineno, y.col_offset - x.col_offset) for x, y in zip(ast.walk(rest_b), ast.walk(rest_a))
             if hasattr(x, "lineno")}
    w.append("   The one place is the docstring: %s. ast.dump of the tree without its first statement (the docstring), "
             "that is of every statement of the code: %s (%d nodes). With the positions of the nodes included, each "
             "node of the code stands %s later and at the same column: %s."
             % (only_doc, "the same" if same_rest else "NOT the same", sum(1 for _ in ast.walk(rest_b)),
                " or ".join("%d line%s" % (d, "" if d == 1 else "s") for d in sorted({s[0] for s in shift})),
                {s[1] for s in shift} == {0}))
    tok_b = [(t.type, t.string) for t in tokenize.generate_tokens(io.StringIO(before).readline)]
    tok_a = [(t.type, t.string) for t in tokenize.generate_tokens(io.StringIO(after).readline)]
    tok_diff = [k for k, (x, y) in enumerate(zip(tok_b, tok_a)) if x != y]
    w.append("   Tokens before: %d; after: %d. Tokens that differ: %d%s."
             % (len(tok_b), len(tok_a), len(tok_diff) + abs(len(tok_b) - len(tok_a)),
                "".join(" (token %d, a %s)" % (k + 1, tokenize.tok_name[tok_b[k][0]]) for k in tok_diff)))
    w.append("")

    # ---- 5. the files of figures/ -------------------------------------------------------------------------
    w.append("5. The files of %s/ against the fourth build" % FIGURES)
    listing = [x for x in git("ls-tree", "-r", "--name-only", FOURTH_BUILD, FIGURES + "/").decode("utf-8").split("\n") if x]
    differ = [x for x in listing if not (REPO / x).is_file() or (REPO / x).read_bytes() != git("show", "%s:%s" % (FOURTH_BUILD, x))]
    out_files = [x for x in listing if x.startswith(FIGURES + "/out/")]
    w.append("   Files of the folder in the fourth build: %d, of them in out/: %d. Files that differ from the fourth build "
             "now: %d%s. Files of out/ that differ: %d. Fig 5 was not rebuilt."
             % (len(listing), len(out_files), len(differ), (" (" + ", ".join(x[len(FIGURES) + 1:] for x in differ) + ")")
                if differ else "", sum(x in out_files for x in differ)))
    w.append("")

    # ---- 6. records that hold a checksum of the copy ------------------------------------------------------
    w.append("6. Tracked files that hold a checksum of the copy")
    sums = {}
    for label, text in (("before", before), ("after", after)):
        data = text.encode("utf-8")
        sums[label] = {"md5": hashlib.md5(data).hexdigest(), "sha1": hashlib.sha1(data).hexdigest(),
                       "sha256": hashlib.sha256(data).hexdigest(),
                       "git blob": hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()}
    found = []
    for label in ("before", "after"):
        for kind, value in sums[label].items():
            for n in (len(value), 16, 12, 10, 8):
                done = subprocess.run(["git", "grep", "-l", "-I", "-F", "-e", value[:n], "--", "."],
                                      capture_output=True, text=True, cwd=str(REPO))
                for name in done.stdout.split("\n"):
                    if name and name != str(OUT.relative_to(REPO)):
                        found.append((label, kind, n, name))
    w.append("   Checksums of the file before: %s. After: %s."
             % ("; ".join("%s %s" % kv for kv in sums["before"].items()),
                "; ".join("%s %s" % kv for kv in sums["after"].items())))
    w.append("   Searched in every tracked text file of the clone (git grep), each checksum whole and its first 16, 12, 10 "
             "and 8 characters: files found: %d%s. This record itself is left out of the search."
             % (len({f[3] for f in found}), "".join("\n      %s %s, first %d characters: %s" % f for f in found)))
    w.append("   So no tracked record holds a checksum of this script: %s." % (not found))
    w.append("")

    # ---- 7. the working file ------------------------------------------------------------------------------
    w.append("7. The working file")
    state = ("the text before: byte-identical to the fourth build" if working == before
             else "the text after: the edit stands in it" if working == after else "NEITHER the text before nor the text after")
    w.append("   %s as it stands is %s (md5 %s)." % (COPY, state, hashlib.md5(working.encode("utf-8")).hexdigest()))
    w.append("")

    # ---- the result ---------------------------------------------------------------------------------------
    w.append("Result")
    if same_whole:
        w.append("   The syntax tree of the script is the same before and after the edit (ast.dump).")
    else:
        w.append("   STOP POINT 7, as the brief words it: the syntax tree of the script differs after the edit (ast.dump of "
                 "the whole tree). It differs in one place, the docstring of the module, which holds the header: %s. The "
                 "code is the same: the tree without the docstring does not differ (%s), and the tokens differ in that "
                 "one string (%s). No file of %s/out/ differs (%s)."
                 % (only_doc, same_rest, len(tok_diff) == 1 and len(tok_b) == len(tok_a), FIGURES,
                    not any(x in out_files for x in differ)))
        w.append("   The brief says for stop point 7: restore the script from %s and report. Whether the script was "
                 "restored is part 7 above." % FOURTH_BUILD)
    OUT.write_text("\n".join(w) + "\n", encoding="utf-8")
    print("\n".join(w))
    print("wrote %s (%d lines)" % (OUT.relative_to(REPO), len(w)))
    return 0 if same_whole else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:                  # a part of this script could not be made
        print("the check did not run: %s: %s" % (type(error).__name__, error))
        sys.exit(2)
