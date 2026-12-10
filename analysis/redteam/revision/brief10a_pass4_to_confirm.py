#!/usr/bin/env python3
"""
brief10a_pass4_to_confirm.py -- the points to confirm of the fourth pass of brief 10A, checked against the record.

Paper PONE-D-26-42571, major revision, 2026-12-10. Writes analysis/redteam/revision/TO_CONFIRM_brief10a_pass4.md, in
the form of the three earlier files and with the same three verdicts (holds, does not hold, cannot tell).

The points are the seven of Part 7 of the brief of the fourth pass. Their words are read from
brief10a_pass4_points_from_brief.md, which a logged command cut from the brief, and so are the values they name: the
quoted words of point 4, the numbers of point 5, the values, lines and tables of point 6 and the three counts of the
checklist. None is typed here. The sentences of the paper are read from the texts of this build and of the third
build (read from the repository, commit THIRD_BUILD).

  1. the per-donor aggregate files that block3_form_b.py and the build of Fig 5 read, against the four that
     DEPOSIT_LOOKUP.md lists. The scripts are read as syntax trees and not run: every string of the code that names
     an aggregate file, and every call of the class that opens them, with its arguments;
  2. the 18 new cells of S13 Table: the file tracked at the tip, the field against the printed value, and both
     against the table of Part L2 of PROMOTION_LOOKUP.md;
  3. the two scripts that the caption of S5 Table names: tracked at the tip, the lines that Part L3 of
     PROMOTION_LOOKUP.md quotes at the places it gives, and the rule of the second script applied to the tracked
     inventory against the 35 rows of S5 Table;
  4. the two sentences added to line 140 of S1 Text, against the result file of RV14;
  5. line 116 of S1 Text and the part of the legend of S2 Fig on panel E: the seven statements of the brief, and
     every number of the two passages, against the files of the control;
  6. the values that no text prints any more: for each the cell of the named table that holds it at the precision
     of the table;
  7. places seen while building that read wrong and are not in an input file (reported, not fixed);
  and the checklist of stale values, whose record brief10a_pass4_stale_checklist.py must have written first.

No analysis is run. A table is filtered once (point 3: the rows of the tracked inventory at or above the gate that
the script names) and columns of stored result files are counted and averaged (point 5); nothing is recomputed from
cells. Files of the other clone (~/cellwarp) are listed and hashed in place for a note of point 1; no git command is
run there.

One verdict for each row. A point with several rows holds only if every row holds; it does not hold if any row does
not hold; otherwise, if any row cannot be told, it cannot be told. The notes give the parts.

Names typed here are addresses and not values: paths of files, names of columns and of fields, and names of the
functions, classes and constants of the scripts that are read.

Usage:  .venv/bin/python -I -B analysis/redteam/revision/brief10a_pass4_to_confirm.py
"""

import ast
import csv
import hashlib
import json
import re
import subprocess
import sys
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path

import fitz
import numpy as np
import openpyxl

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
REV = REPO / "docs/submission/plosone/revision"
TEXT, TABLES, FIGURES = REV / "text", REV / "tables", REV / "figures"
OUT = HERE / "TO_CONFIRM_brief10a_pass4.md"
POINTS = HERE / "brief10a_pass4_points_from_brief.md"
THIRD_BUILD = "7f52190"

HOLDS, NOT, CANNOT = "holds", "does not hold", "cannot tell"
EN_DASH, MINUS = chr(0x2013), chr(0x2212)

CC = REPO / "analysis/conserved_contribution"
BLOCK3 = CC / "block3_form_b.py"
FIG5_BUILD = FIGURES / "src/make_figure7.py"        # "the build of Fig 5", as the lookup names it (its line on the four files)
FIG5_CANONICAL = CC / "make_figure7.py"
DONOR_HERE = CC / "donor_stability"
DONOR_OTHER_CLONE = Path.home() / "cellwarp/analysis/conserved_contribution/donor_stability"
DEPOSIT_LOOKUP = HERE / "DEPOSIT_LOOKUP.md"
PROMOTION_LOOKUP = HERE / "PROMOTION_LOOKUP.md"
RV14 = HERE / "rv14_layer2_primary_sensitivity.json"
CONTROL = REPO / "analysis/expanded_negative_controls"
CONTROL_SCRIPT = CONTROL / "expanded_negative_controls.py"
PAIRS = CONTROL / "within_species_pairs.csv"
SELF = CONTROL / "self_comparison_results.csv"
MATCHED = REPO / "analysis/within_species_matched/matched_control_results.json"
PANEL_SCRIPT = FIGURES / "src/negative_control_figure.py"
CANONICAL_PANEL = REPO / "figures/supplementary/negative_control_distributions.pdf"      # read, never written
NOTE_FILL = (1.0, 1.0, 224 / 255)                   # 'lightyellow', the facecolor of the box of the note in both panel scripts
FIGURE_VALUES = FIGURES / "figure_values.json"
S2FIG_RECORD = HERE / "brief10a_pass4_s2fig_check.txt"
# The result file behind S8 Table: tables/src/copy_tables.py copies the table from
# docs/supplementary_materials/table_S9_genestd_standardization.csv, which reproduce/figure_script_map.md gives to
# analysis/sensitivity_analyses/genestd_standardization.py; that script writes this file beside itself.
GENESTD = REPO / "analysis/sensitivity_analyses/genestd_results.json"
KEY_COLUMNS = {"S14": 3}                               # the leading cells that name a row of a table (1 where not listed)


# ------------------------------------------------------------------------------------------------ reading

def rel(path):
    return str(Path(path).relative_to(REPO))


def git(*args):
    done = subprocess.run(["git", *args], capture_output=True, cwd=str(REPO))
    if done.returncode != 0:
        raise RuntimeError("git %s: %s" % (" ".join(args), done.stderr.decode("utf-8", "replace").strip()))
    return done.stdout.decode("utf-8")


def at_third_build(path):
    return git("show", "%s:%s" % (THIRD_BUILD, rel(path)))


def at_the_tip(path):
    return git("show", "HEAD:%s" % path)


def lines_of_text(text):
    """The lines of a text, so that lines[n] is line n; the empty piece after the last line break is not a line."""
    parts = text.split("\n")
    return [None] + (parts[:-1] if parts and parts[-1] == "" else parts)


def rows_of(path):
    with Path(path).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


SENTENCE = re.compile(r"(?<=[.;:]) (?=[A-Z(])")


def sentences(line):
    return SENTENCE.split(line)


def cell(text):
    return str(text).replace("|", "/").replace("\n", " ")


def listed(items, last=" and "):
    items = [str(x) for x in items]
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + last + items[-1] if items else "none"


def at_lines(numbers):
    numbers = sorted(set(numbers))
    return ("line %s" if len(numbers) == 1 else "lines %s") % listed(numbers)


def combine(verdicts):
    if all(v == HOLDS for v in verdicts):
        return HOLDS
    return NOT if any(v == NOT for v in verdicts) else CANNOT


TRACKED = set(git("ls-tree", "-r", "HEAD", "--name-only").split("\n"))
REV_MS = lines_of_text((TEXT / "manuscript_combined.txt").read_text(encoding="utf-8"))
OLD_MS = lines_of_text(at_third_build(TEXT / "manuscript_combined.txt"))
REV_S1 = lines_of_text((TEXT / "S1_Text.txt").read_text(encoding="utf-8"))
OLD_S1 = lines_of_text(at_third_build(TEXT / "S1_Text.txt"))
REV_S2 = lines_of_text((TEXT / "S2_Text.txt").read_text(encoding="utf-8"))
REVISED_TEXTS = (("the manuscript", REV_MS), ("S1 Text", REV_S1), ("S2 Text", REV_S2))


def read_points():
    """The seven points of the brief, the sub-items of each, and the paragraph after them, from the cut file."""
    points, subs, tail, current = {}, {}, [], None
    for line in POINTS.read_text(encoding="utf-8").split("\n")[2:]:
        found = re.match(r"^(\d+)\. (.*)$", line)
        if found:
            current = int(found.group(1))
            points[current], subs[current] = found.group(2), []
        elif current is not None and line.startswith("   - "):
            subs[current].append(line[5:])
        elif current is not None and line.strip():
            tail.append(line)
    if sorted(points) != list(range(1, 8)) or len(tail) != 1:
        raise RuntimeError("the cut file does not hold seven points and one paragraph after them")
    return points, subs, tail[0]


# ------------------------------------------------------------------------------------------------ point 1

AGG_FILE = re.compile(r"agg_[A-Za-z0-9_{}]+\.(?:npz|csv)")


def parse(path):
    source = Path(path).read_text(encoding="utf-8")
    return source, ast.parse(source)


def strings_with_agg(node):
    """(line, text) of every string of the code under a node that holds 'agg_': constants and f-strings, the
    docstrings apart (comments are not part of the tree). In the text of an f-string each field stands in braces."""
    docstrings = set()
    for n in ast.walk(node):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            body = n.body
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
                    and isinstance(body[0].value.value, str):
                docstrings.add(id(body[0].value))
    found = []

    def visit(n):
        if isinstance(n, ast.JoinedStr):
            found.append((n.lineno, "".join(v.value if isinstance(v, ast.Constant) else "{%s}" % ast.unparse(v.value)
                                            for v in n.values)))
            return                                  # the pieces of an f-string are not read again as constants
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docstrings:
            found.append((n.lineno, n.value))
        for child in ast.iter_child_nodes(n):
            visit(child)

    visit(node)
    return [(line, text) for line, text in found if "agg_" in text]


def named_files(node):
    """The aggregate files that the strings of the code name, as (line, name or template); and the strings that
    hold 'agg_' and name no file."""
    files, other = [], []
    for line, text in strings_with_agg(node):
        hits = AGG_FILE.findall(text)
        files += [(line, h) for h in hits]
        if not hits:
            other.append((line, text))
    return files, other


def classes(tree, name):
    return [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef) and n.name == name]


def calls(tree, name):
    return sorted((n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                   and n.func.id == name), key=lambda n: (n.lineno, n.col_offset))


def init_of(cls):
    init = [n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "__init__"][0]
    names = [a.arg for a in init.args.args][1:]
    defaults = init.args.defaults
    return names, {a: ast.literal_eval(d) for a, d in zip(names[len(names) - len(defaults):], defaults)}


def strings_in_order(node):
    """The string constants under a node, from left to right as the source writes them."""
    if isinstance(node, ast.Constant):
        return [node.value] if isinstance(node.value, str) else []
    out = []
    for child in ast.iter_child_nodes(node):
        out += strings_in_order(child)
    return out


def extracted(tree):
    """The calls extract(<a path that ends in a file name>, {names}, ns) of a script: (file name, names, line)."""
    return [(strings_in_order(c.args[0])[-1], sorted(ast.literal_eval(c.args[1])), c.lineno) for c in calls(tree, "extract")]


def aggregates_read(path):
    """The aggregate files a script reads, from its syntax tree: the names its strings give, and the names that
    the calls of the class Agg open (each template of the class with the arguments of each call). The class is the
    script's own, or the one it takes from another file by extract(). Returns a dictionary."""
    source, tree = parse(path)
    files, other = named_files(tree)
    names, problems = {}, []
    plain = [(n, f) for n, f in files if "{" not in f]
    for n, f in plain:
        names.setdefault(f, []).append(n)
    keys = sorted({t for n, t in other if re.fullmatch(r"[A-Za-z_]+", t)})
    problems += ["line %d: the string %r holds 'agg_' and is neither a file name nor a plain key" % (n, t)
                 for n, t in other if not re.fullmatch(r"[A-Za-z_]+", t)]
    providers, taken = [], []
    for cls in classes(tree, "Agg"):
        providers.append((cls, path, "its own class Agg (line %d)" % cls.lineno))
    for file_name, wanted, line in extracted(tree):
        found = sorted(CC.rglob(file_name))
        if len(found) != 1:
            problems.append("line %d: %s is found %d times under %s" % (line, file_name, len(found), rel(CC)))
            continue
        _, other_tree = parse(found[0])
        taken.append((line, rel(found[0]), wanted))
        for want in wanted:
            for node in [n for n in ast.walk(other_tree) if isinstance(n, (ast.ClassDef, ast.FunctionDef))
                         and n.name == want]:
                if isinstance(node, ast.ClassDef) and want == "Agg":
                    providers.append((node, found[0], "the class Agg that line %d takes from `%s` (lines %d to %d there)"
                                      % (line, rel(found[0]), node.lineno, node.end_lineno)))
                elif named_files(node)[0]:
                    problems.append("%s of %s names an aggregate file and is not the class Agg" % (want, file_name))
    outside = [(n, f) for n, f in files if "{" in f]
    opened, templates_seen = [], []
    for cls, where, text in providers:
        templates = [(n, f) for n, f in named_files(cls)[0] if "{" in f]
        templates_seen += [(text, n, f) for n, f in templates]
        if Path(where) == Path(path):
            outside = [x for x in outside if not cls.lineno <= x[0] <= cls.end_lineno]
        params, defaults = init_of(cls)
        for c in calls(tree, "Agg"):
            values, fixed = dict(defaults), True
            try:
                for a, arg in zip(params, c.args):
                    values[a] = ast.literal_eval(arg)
                for kw in c.keywords:
                    values[kw.arg] = ast.literal_eval(kw.value)
            except (ValueError, SyntaxError):
                fixed = False
            if not fixed or any(p not in values for p in params):
                problems.append("line %d: the call %s has an argument that is not a constant" % (c.lineno, ast.unparse(c)))
                continue
            for n, f in templates:
                name = f.format(**values)
                names.setdefault(name, []).append(c.lineno)
                opened.append((c.lineno, ast.unparse(c), name))
    problems += ["line %d: the template %s stands outside the class Agg" % x for x in outside]
    return {"names": names, "problems": problems, "keys": keys, "plain": plain, "opened": opened,
            "templates": templates_seen, "taken": taken, "tree": tree, "source": source}


def how_read(read):
    """One sentence on how a script comes to the files it reads."""
    parts = []
    by_name = {}
    for n, f in read["plain"]:
        by_name.setdefault(f, []).append(n)
    if by_name:
        parts.append("its strings name %s" % listed("`%s` (%s)" % (f, at_lines(ns)) for f, ns in by_name.items()))
    call_lines = {}
    for n, text, name in read["opened"]:
        call_lines.setdefault((n, text), []).append(name)
    if call_lines:
        templates = sorted({f for _, _, f in read["templates"]})
        provider = sorted({t for t, _, _ in read["templates"]})
        parts.append("the calls %s open the files of the %d templates %s of %s"
                     % (listed("`%s` (line %d)" % (text, n) for (n, text) in call_lines), len(templates),
                        listed("`%s`" % t for t in templates), listed(provider)))
    taker = [n for n in ast.walk(read["tree"]) if isinstance(n, ast.FunctionDef) and n.name == "extract"]
    imports = sorted({a.name for n in ast.walk(read["tree"]) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
                     | {n.module for n in ast.walk(read["tree"]) if isinstance(n, ast.ImportFrom) and n.module})
    for line, where, wanted in read["taken"]:
        parts.append("line %d takes %s from `%s` by the function `extract` (lines %s), which compiles the definitions it is "
                     "asked for and does not run that file, and the script imports no module of that name: %s"
                     % (line, listed("`%s`" % w for w in wanted), where,
                        listed("%d to %d" % (t.lineno, t.end_lineno) for t in taker),
                        not any(Path(where).stem in m for m in imports)))
    if read["keys"]:
        parts.append("the other strings that hold 'agg_' are plain keys, not files (%s)" % listed("`%s`" % k for k in read["keys"]))
    return "; ".join(parts)


def four_of_the_lookup():
    """The four files that the lookup lists, with their sizes: its item 2 and its line of confirmation."""
    lines = DEPOSIT_LOOKUP.read_text(encoding="utf-8").split("\n")
    item = [(n, x) for n, x in enumerate(lines, 1) if re.match(r"^2\. ", x) and "(cap 10000)" in x]
    confirmed = [(n, x) for n, x in enumerate(lines, 1) if x.startswith("- *The four per-donor aggregate files")]
    if len(item) != 1 or len(confirmed) != 1:
        raise RuntimeError("item 2 or the line of the four files is not found once in the lookup")
    sizes = {name: int(size.replace(",", "")) for name, size in
             re.findall(r"`(agg_\w+\.(?:npz|csv))` ([\d,]+) B", confirmed[0][1])}
    total = int(re.search(r"\(cap 10000\) are ([\d,]+) B together", item[0][1]).group(1).replace(",", ""))
    build = re.search(r"the build of Fig 5.*?`([^`:]+\.py):(\d+)`", confirmed[0][1])
    unsettled = [n for n, x in enumerate(lines, 1) if re.match(r"^1\. Which files \"per-donor aggregate files\" means", x)]
    if len(sizes) != 4 or sum(sizes.values()) != total:
        raise RuntimeError("the lookup does not list four files whose sizes add up to the total of its item 2")
    if build is None or REPO / build.group(1) != FIG5_BUILD:
        raise RuntimeError("the lookup does not name %s as the build of Fig 5" % rel(FIG5_BUILD))
    if len(unsettled) != 1:
        raise RuntimeError("the item of the lookup on which files the sentence means is not found once")
    return sizes, total, item[0][0], confirmed[0][0], "%s:%s" % build.groups(), unsettled[0]


def point_1(text, subs):
    sizes, total, item_line, confirmed_line, build_place, unsettled_line = four_of_the_lookup()
    wanted = set(sizes)
    rows, further = [], []
    reads = {}
    for label, path in (("`%s` reads the four files and no other aggregate file" % rel(BLOCK3), BLOCK3),
                        ("The build of Fig 5, `%s`, reads the four files and no other aggregate file" % rel(FIG5_BUILD),
                         FIG5_BUILD)):
        read = reads[path] = aggregates_read(path)
        got = set(read["names"])
        verdict = HOLDS if got == wanted and not read["problems"] else NOT if got != wanted else CANNOT
        value = ("aggregate files read: %d (%s); of the four of the lookup: %d; any other: %s"
                 % (len(got), listed(sorted(got)), len(got & wanted), listed(sorted(got - wanted)) if got - wanted else "none"))
        notes = ["%s: %s." % (verdict, how_read(read))]
        notes += ["could not be read as a constant: %s" % p for p in read["problems"]]
        rows.append((label, verdict, "`%s`, read as a syntax tree; `%s`, line %d (item 2) and line %d (the four files)"
                     % (rel(path), rel(DEPOSIT_LOOKUP), item_line, confirmed_line), value, notes))

    further.append("The four files, as `%s` lists them (line %d): %s; %s B together, the total of its item 2 (line %d). "
                   "It names the build of Fig 5 by `%s`."
                   % (rel(DEPOSIT_LOOKUP), confirmed_line,
                      listed("`%s` %s B" % (n, format(s, ",")) for n, s in sizes.items()), format(total, ","), item_line,
                      build_place))
    here = sorted(p.name for p in DONOR_HERE.glob("agg_*"))
    record = [e for e in load_json(FIGURE_VALUES)["entries"] if "aggregates" in e]
    recorded = record[0]["aggregates"] if len(record) == 1 else {}
    sentence = ("In this clone `%s/` holds %d files named `agg_*`. " % (rel(DONOR_HERE), len(here)))
    if DONOR_OTHER_CLONE.is_dir():
        there = {p.name: p.stat().st_size for p in sorted(DONOR_OTHER_CLONE.glob("agg_*"))}
        same_size = all(there.get(n) == s for n, s in sizes.items())
        same_hash = bool(recorded) and all(
            n in there and hashlib.sha256((DONOR_OTHER_CLONE / n).read_bytes()).hexdigest() == recorded.get(n) for n in sizes)
        sentence += ("The same folder of the other clone (`~/%s/`, listed and read in place, no git command) holds %d, "
                     "%s B together; the four are among them with the sizes the lookup gives: %s; and their sha256 "
                     "today are those that `%s` recorded when Fig 5 was built in brief 9 (%s, panel %s, %d files): %s. "
                     "Fig 5 was not rebuilt in this pass."
                     % (DONOR_OTHER_CLONE.relative_to(Path.home()), len(there), format(sum(there.values()), ","), same_size,
                        rel(FIGURE_VALUES), record[0]["figure"] if record else "no entry", record[0]["panel"] if record else "",
                        len(recorded), same_hash))
    else:
        sentence += "The folder of the other clone was not found when this file was written."
    further.append(sentence)

    canonical = aggregates_read(FIG5_CANONICAL)
    extra = sorted(set(canonical["names"]) - wanted)
    guard = [n for n in ast.walk(canonical["tree"]) if isinstance(n, ast.If) and "CS_AGGREGATES" in ast.unparse(n.test)]
    if len(guard) != 1 or set(canonical["names"]) - set(extra) != wanted:
        raise RuntimeError("the canonical script of Fig 5 is not as the note describes it")
    further.append("Not asked, reported. The canonical script of the figure, `%s`, which this pass does not touch, reads "
                   "the same four files and %d more: %s. They are opened only when both are on disk (line %d: `if %s:`), "
                   "to recompute the cell-sampling ceiling as a check on the stored value; without them the script "
                   "builds the figure from the stored value. The copy that builds the revised figure has no such step "
                   "(see the first place under point 7)."
                   % (rel(FIG5_CANONICAL), len(extra), listed("`%s` (%s)" % (n, at_lines(canonical["names"][n])) for n in extra),
                      guard[0].lineno, ast.unparse(guard[0].test)))

    others = []
    for name in sorted(TRACKED):
        path = REPO / name
        if not name.endswith(".py") or path in (BLOCK3, FIG5_BUILD, FIG5_CANONICAL) or not path.is_file():
            continue
        source = path.read_text(encoding="utf-8", errors="replace")
        if "agg_" not in source:
            continue
        try:
            tree = ast.parse(source)
        except SyntaxError:
            continue
        files, _ = named_files(tree)
        if not files:
            continue
        by_name = {}
        for n, f in files:
            by_name.setdefault(f, []).append(n)
        text_of = "`%s`: %s" % (name, listed("`%s` (%s)" % (f, at_lines(ns)) for f, ns in by_name.items()))
        agg_calls = calls(tree, "Agg")
        if agg_calls:
            text_of += "; the class is called as %s" % listed("`%s` (line %d)" % (ast.unparse(c), c.lineno) for c in agg_calls)
            used = {a.id for c in agg_calls for a in c.args if isinstance(a, ast.Name)}
            loops = [n for n in ast.walk(tree) if isinstance(n, ast.For) and isinstance(n.target, ast.Name)
                     and n.target.id in used and isinstance(n.iter, (ast.Tuple, ast.List))]
            if loops:
                text_of += ", with %s" % listed("`%s` in `%s` (line %d)" % (n.target.id, ast.unparse(n.iter), n.lineno)
                                                for n in loops)
        others.append(text_of)
    stability = DONOR_HERE / "run_donor_stability.py"
    result_name = sorted({name for node in ast.walk(parse(stability)[1]) if isinstance(node, ast.Call)
                          and ast.unparse(node.func) == "json.dump" for s in strings_in_order(node)
                          for name in re.findall(r"\w+\.json", s)})                    # the file that its json.dump writes
    read_by_build = [n for n, x in enumerate(reads[FIG5_BUILD]["source"].split("\n"), 1)
                     if len(result_name) == 1 and result_name[0] in x]
    quoted = re.findall(r"\"([^\"]+)\"", text)
    if (len(result_name) != 1 or not read_by_build or len(quoted) != 1
            or not any(rel(stability) in x and "_cs.npz" in x and "(500, 2000, 10000)" in x for x in others)):
        raise RuntimeError("the note on run_donor_stability.py does not hold as written")
    further.append("Not asked, reported. The other tracked scripts whose code names an aggregate file (%d): %s."
                   % (len(others), "; ".join(others)))
    further.append("Not asked, reported. `%s` writes `%s`, the file from which the build of Fig 5 takes the stored values of "
                   "panel D (%s of the build script). As listed above, that script reads per-donor aggregates of three caps "
                   "and the cell-split pair. So the words \"%s\" are exact for the two scripts of this point and not for that "
                   "one. Which files the sentence means was left to the author in `%s` (line %d, the first of its items not "
                   "settled)." % (rel(stability), result_name[0], at_lines(read_by_build), quoted[0], rel(DEPOSIT_LOOKUP),
                                  unsettled_line))
    return rows, further


# ------------------------------------------------------------------------------------------------ point 2

SOURCE_COLUMNS = ("Source file", "Source field")


def s13_rows():
    sheet = openpyxl.load_workbook(TABLES / "S13_Table.xlsx", read_only=True).worksheets[0]
    rows = list(sheet.iter_rows(values_only=True))
    head = [str(c).replace("\n", " ") for c in rows[0]]
    return {r[0]: dict(zip(head, r)) for r in rows[1:] if r[0]}


def l2_table():
    """The table of Part L2 of the lookup: for each row its candidates (file, field, value found), in its order."""
    lines = PROMOTION_LOOKUP.read_text(encoding="utf-8").split("\n")
    start = [n for n, x in enumerate(lines) if x.startswith("### L2.")][0]
    head = [n for n in range(start, len(lines)) if lines[n].startswith("| Row |")][0]
    out, current, printed = {}, None, {}
    for n in range(head + 2, len(lines)):
        if not lines[n].startswith("|"):
            break
        cells = [c.strip() for c in lines[n].strip().strip("|").split("|")]
        if cells[0]:
            current = cells[0]
            printed[current] = cells[2]
        out.setdefault(current, []).append((cells[3].strip("`"), cells[4].strip("`"), cells[5], n + 1))
    return out, printed, start + 1


def field_of(data, path):
    node = data
    for key in path.split("."):
        node = node[int(key)] if isinstance(node, list) else node[key]
    return node


def printed_agrees(printed, value):
    """Whether a number rounds to the printed one, at the decimals of the printed one; a printed percentage is
    compared with the number times 100."""
    found = re.fullmatch(r"(-?\d+(?:\.(\d+))?)(%?)", str(printed).strip())
    if found is None or not isinstance(value, (int, float)):
        return None
    return "%.*f" % (len(found.group(2) or ""), value * 100 if found.group(3) else value) == found.group(1)


def point_2(text, subs):
    table = s13_rows()
    record = [r for r in rows_of(TABLES / "S13_Table_third_build_cells.csv") if r["column"] in SOURCE_COLUMNS]
    ids = list(dict.fromkeys(r["row"] for r in record))
    candidates, lookup_printed, l2_line = l2_table()
    rows = []
    for number in ids:
        row = table[number]
        file_name, field, printed = row[SOURCE_COLUMNS[0]], row[SOURCE_COLUMNS[1]], str(row["Value"])
        as_recorded = [r["cell_now"] for r in record if r["row"] == number] == [file_name, field]
        tracked = file_name in TRACKED
        value = field_of(load_json(REPO / file_name), field) if tracked else None
        agrees = printed_agrees(printed, value)
        cands = candidates.get(number, [])
        place = [k for k, c in enumerate(cands, 1) if (c[0], c[1]) == (file_name, field)]
        in_lookup = bool(place) and float(cands[place[0] - 1][2]) == value and lookup_printed.get(number) == printed
        parts = [tracked, agrees is True, in_lookup, as_recorded]
        verdict = HOLDS if all(parts) else NOT if (not tracked or agrees is False or not in_lookup) else CANNOT
        notes = ["%s: the file is tracked at the tip: %s; the field holds %r, which is the printed %s at its decimals: %s; "
                 "Part L2 of the lookup (line %s) names this file and field for the row, as candidate %s of %d, with the "
                 "value found %s and the printed value %s: %s; the two cells are those that Part 2 recorded as new: %s."
                 % (verdict, tracked, value, printed, agrees, cands[place[0] - 1][3] if place else "none",
                    place[0] if place else "none", len(cands), cands[place[0] - 1][2] if place else "none",
                    lookup_printed.get(number), in_lookup, as_recorded)]
        rows.append(("%s (%s; %s): the file is tracked and the field holds the printed value" % (number, row["Description"], row["Statistic"]),
                     verdict, "`%s`, field `%s`" % (file_name, field), "printed %s; the field holds %r" % (printed, value), notes))
    further = ["The nine rows are those of the 18 cells that `%s` records as differing from the third build in the columns "
               "%s. Part L2 of `%s` begins at its line %d." % (rel(TABLES / "S13_Table_third_build_cells.csv"),
                                                                listed("\"%s\"" % c for c in SOURCE_COLUMNS),
                                                                rel(PROMOTION_LOOKUP), l2_line)]
    if len(ids) != 9 or len(record) != 18:
        raise RuntimeError("the record of Part 2 does not hold 18 source cells of nine rows")
    return rows, further


# ------------------------------------------------------------------------------------------------ point 3

def l3_quotes(script):
    """The lines of a script that item 1 or 2 of Part L3 of the lookup quotes: (first line, last line, the text)."""
    lines = PROMOTION_LOOKUP.read_text(encoding="utf-8").split("\n")
    start = [n for n, x in enumerate(lines) if x.startswith("### L3.")][0]
    end = [n for n in range(start + 1, len(lines)) if lines[n].startswith("#")][0]
    items = [(n + 1, x) for n, x in enumerate(lines[start:end], start) if re.match(r"^\d+\. \*\*`%s`" % re.escape(script), x)]
    if len(items) != 1:
        raise RuntimeError("Part L3 does not hold one item on %s" % script)
    line, item = items[0]
    quotes = [(int(a), int(a), q) for a, q in re.findall(r"line (\d+): `([^`]*)`", item)]
    quotes += [(int(a), int(b), q) for a, b, q in re.findall(r"`%s:(\d+)-(\d+)` \"([^\"]*)\"" % re.escape(script), item)]
    return sorted(quotes), line


def module_constants(tree):
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            try:
                out[node.targets[0].id] = (ast.literal_eval(node.value), node.lineno)
            except (ValueError, SyntaxError):
                strings = strings_in_order(node.value)       # a path written as PROJECT_ROOT / "a" / "b", or Path("a/b")
                if strings:
                    out[node.targets[0].id] = ("/".join(strings), node.lineno)
    return out


def point_3(text, subs):
    scripts = re.findall(r"`(scripts/[^`]+)`", text)
    if len(scripts) != 2:
        raise RuntimeError("the point does not name two scripts")
    title = [n for n in range(1, len(REV_MS)) if REV_MS[n].startswith("S5 Table.")]
    caption = [s for s in re.split(r"(?<=[.;]) ", REV_MS[title[0] + 1]) if all(x in s for x in scripts)]
    if len(title) != 1 or len(caption) != 1:
        raise RuntimeError("the clause of the caption that names the two scripts is not found once")
    rows, sources, constants, trees = [], {}, {}, {}
    for script in scripts:
        tracked = script in TRACKED
        source = at_the_tip(script) if tracked else ""
        same_on_disk = tracked and (REPO / script).read_text(encoding="utf-8") == source
        lines = lines_of_text(source)
        quotes, lookup_line = l3_quotes(script)
        stand = [(a, b, " ".join(" ".join(x.strip() for x in lines[a:b + 1]).split()) == " ".join(q.split())) for a, b, q in quotes]
        trees[script] = ast.parse(source)
        constants[script] = module_constants(trees[script])
        sources[script] = lines
        verdict = HOLDS if tracked and quotes and all(ok for _, _, ok in stand) else NOT
        where = listed(("%d" % a if a == b else "%d to %d" % (a, b)) for a, b, _ in stand)
        rows.append(("`%s` is tracked at the tip and holds the lines of the selection that Part L3 quotes" % script, verdict,
                     "`%s` at the tip; `%s`, line %d (Part L3)" % (script, rel(PROMOTION_LOOKUP), lookup_line),
                     "tracked: %s; lines quoted by Part L3: %d; each stands at the place it gives: %s"
                     % (tracked, len(quotes), all(ok for _, _, ok in stand)),
                     ["%s: tracked at the tip: %s, and the file on disk is the tracked one: %s. Part L3 quotes %d places of "
                      "the script (lines %s); read again at the tip, each holds the quoted words: %s."
                      % (verdict, tracked, same_on_disk, len(quotes), where, listed(ok for _, _, ok in stand))]))

    first, second = scripts
    gate_1 = constants[first].get("MIN_CELLS")
    gate_2 = constants[second].get("MIN_CELLS_SCALED")
    inventory = constants[second].get("INVENTORY_PATH")
    function = [n for n in ast.walk(trees[second]) if isinstance(n, ast.FunctionDef) and n.name == "get_passing_cell_types"][0]
    default = ast.unparse(function.args.defaults[-1])
    called = calls(trees[second], "get_passing_cell_types")
    written = sorted({(t, n) for n, t in ((x.lineno, x.value) for x in ast.walk(trees[first])
                                           if isinstance(x, ast.Constant) and isinstance(x.value, str))
                      if "cell_type_inventory" in t and t.endswith(".csv")})
    inventory_path = REPO / inventory[0].replace("./", "", 1)
    passing = rows_of(inventory_path)
    whole = rows_of(inventory_path.with_name(inventory_path.name.replace("_passing", "")))
    kept = sorted(r["cell_type"] for r in passing if int(r["min_count"]) >= gate_2[0])
    s5 = rows_of(TABLES / "S5_Table.csv")
    s5_names = sorted(r["human_cell_type"] for r in s5)
    same_names = kept == s5_names and all(r["human_cell_type"] == r["mouse_cell_type"] for r in s5)
    by_type = {r["cell_type"]: r for r in passing}
    same_counts = sum(1 for r in s5 if r["human_cell_type"] in by_type
                      and (by_type[r["human_cell_type"]]["human_count"], by_type[r["human_cell_type"]]["mouse_count"])
                      == (r["human_cell_count"], r["mouse_cell_count"]))
    selects = (same_names and default == "MIN_CELLS_SCALED" and rel(inventory_path) in TRACKED
               and all(int(r["min_count"]) >= gate_1[0] for r in passing))
    verdict = HOLDS if selects else NOT
    rows.append(("The rule of the two scripts, applied to the tracked inventory, gives the 35 types of S5 Table", verdict,
                 "`%s` (written by the first script), filtered as line %d of `%s` filters it; `%s`"
                 % (rel(inventory_path), [a for a, b, q in l3_quotes(second)[0] if "min_count" in q][0], second,
                    rel(TABLES / "S5_Table.csv")),
                 "types of the inventory at or above the gate of %d cells: %d; rows of S5 Table: %d; the same names: %s"
                 % (gate_2[0], len(kept), len(s5), same_names),
                 ["%s: the first script keeps the types present in both atlases under one label and writes the inventory "
                  "(`MIN_CELLS = %d`, line %d; its strings name %s); `%s` has %d rows and `%s`, tracked: %s, has %d, each with "
                  "at least %d cells in both species: %s. The second script reads that file (`INVENTORY_PATH`, line %d) and "
                  "keeps the types at or above `MIN_CELLS_SCALED = %d` (line %d), the default of `get_passing_cell_types` "
                  "(line %d; its default is `%s`; called as %s). That rule keeps %d types, and their names are the %d names of "
                  "S5 Table, human and mouse: %s. Both cell counts of S5 Table equal those of the inventory in %d of %d rows."
                  % (verdict, gate_1[0], gate_1[1], listed("`%s` (line %d)" % x for x in written), rel(inventory_path.with_name(
                      inventory_path.name.replace("_passing", ""))), len(whole), rel(inventory_path), rel(inventory_path) in TRACKED,
                     len(passing), gate_1[0], all(int(r["min_count"]) >= gate_1[0] for r in passing), inventory[1], gate_2[0],
                     gate_2[1], function.lineno, default, listed("`%s` (line %d)" % (ast.unparse(c), c.lineno) for c in called),
                     len(kept), len(s5_names), same_names, same_counts, len(s5))]))
    further = ["The clause of the caption (line %d of the revised manuscript): \"%s\"" % (title[0] + 1, caption[0]),
               "No script was run for this point: the first needs the Census, which is a network request. The scripts were "
               "read, and the one filter of the second was applied to the tracked table that the first wrote."]
    return rows, further


# ------------------------------------------------------------------------------------------------ point 4

def new_sentences(now, then, number):
    old = sentences(then[number])
    return [s for s in sentences(now[number]) if s not in old]


def point_4(text, subs):
    number = int(re.search(r"S1 Text, line (\d+)", text).group(1))
    phrases = re.findall(r"\"([^\"]+)\"", text)
    added = new_sentences(REV_S1, OLD_S1, number)
    if len(phrases) != 2 or len(added) != 2:
        raise RuntimeError("the point quotes %d phrases and line %d of S1 Text has %d new sentences" % (len(phrases), number, len(added)))
    data = load_json(RV14)
    tracked = rel(RV14) in TRACKED
    rows = []

    sentence = [s for s in added if phrases[0] in s]
    counts = data["reading_rules"]["ribosomal_caveat"]["counts"]
    same_cells = {v: data["versions"][v]["unadjusted_on_the_same_types_and_cells"]["n_ribosomal_rank1"] for v in ("B", "C")}
    what = {v: data["versions"][v]["unadjusted_on_the_same_types_and_cells"]["what"] for v in ("B", "C")}
    stored = counts["unadjusted_on_the_types_and_cells_of_B_and_C"]
    printed = [int(x) for x in re.findall(r"\d+", phrases[0])]
    kept = data["kept_under_B_and_C"]
    ok = len(sentence) == 1 and printed == [stored] and set(same_cells.values()) == {stored} and tracked
    verdict = HOLDS if ok else NOT
    rows.append(("\"%s\"" % (sentence[0] if sentence else phrases[0]), verdict,
                 "`%s`, fields `reading_rules.ribosomal_caveat.counts.unadjusted_on_the_types_and_cells_of_B_and_C` and "
                 "`versions.B` and `versions.C`, `unadjusted_on_the_same_types_and_cells.n_ribosomal_rank1`" % rel(RV14),
                 "printed %s; stored %d; under B %d and under C %d" % (listed(printed), stored, same_cells["B"], same_cells["C"]),
                 ["%s: the sentence is new in line %d against the third build: %s. The result file of the adjusted versions "
                  "(RV14; tracked: %s) holds the count of types with a ribosomal-protein rank-1 driver in the unadjusted run "
                  "on the cells that B and C keep: %d (\"%s\"; \"%s\"). Those versions keep %d types and %s human and %s mouse "
                  "cells of %s and %s. The counts of the sentence before it are in the same field: unadjusted %d, A %d, B %d, "
                  "C %d."
                  % (verdict, number, len(sentence) == 1, tracked, stored, what["B"], what["C"], kept["types_kept"],
                     format(kept["cells_kept"]["human"], ","), format(kept["cells_kept"]["mouse"], ","),
                     format(kept["cells_all"]["human"], ","), format(kept["cells_all"]["mouse"], ","),
                     counts["unadjusted"], counts["A"], counts["B"], counts["C"])]))

    sentence = [s for s in added if phrases[1] in s]
    changes = data["rank1_driver_changes_no_rule"]
    all_cells = {v: changes[v]["same_rank1_gene_as_unadjusted_all_cells"] for v in ("A", "B", "C")}
    like = {v: data["versions"][v]["types_with_same_rank1_driver_as_unadjusted_same_cells"] for v in ("A", "B", "C")}
    printed = [int(x) for x in re.findall(r"\d+", phrases[1])]
    ok = len(sentence) == 1 and printed == [min(all_cells.values()), max(all_cells.values())] and tracked
    verdict = HOLDS if ok else NOT
    notes = ["%s: the sentence is new in line %d against the third build: %s. The number of types whose rank-1 gene under a "
             "version is the rank-1 gene of the unadjusted run on all cells is %d under A, %d under B and %d under C "
             "(`rank1_driver_changes_no_rule.<version>.same_rank1_gene_as_unadjusted_all_cells`): %d to %d, as printed."
             % (verdict, number, len(sentence) == 1, all_cells["A"], all_cells["B"], all_cells["C"], min(all_cells.values()),
                max(all_cells.values()))]
    if (min(like.values()), max(like.values())) != (min(all_cells.values()), max(all_cells.values())):
        notes.append("the file holds a second comparison, and the sentence does not say which it means. Against the unadjusted "
                     "run on the cells that each version keeps (`versions.<version>.types_with_same_rank1_driver_as_unadjusted_"
                     "same_cells`) the numbers are %d under A, %d under B and %d under C: %d to %d. The printed range is that of "
                     "the comparison with the run on all cells, so for B and C it holds the effect of dropping cells together "
                     "with that of the adjustment: the unadjusted run on the kept cells itself has the rank-1 gene of the run on "
                     "all cells in %d of %d types (`rank1_driver_changes_no_rule.U_same_as_B`). The sentence before it in the "
                     "text speaks of the cells that B and C retain. Reported, not changed."
                     % (like["A"], like["B"], like["C"], min(like.values()), max(like.values()),
                        changes["U_same_as_B"]["same_rank1_gene_as_unadjusted_all_cells"], kept["types_kept"]))
    rows.append(("\"%s\"" % (sentence[0] if sentence else phrases[1]), verdict,
                 "`%s`, fields `rank1_driver_changes_no_rule.A`, `.B` and `.C`, `same_rank1_gene_as_unadjusted_all_cells`" % rel(RV14),
                 "printed %s; stored %d, %d and %d" % (listed(printed, " to "), all_cells["A"], all_cells["B"], all_cells["C"]),
                 notes))
    return rows, ["Line %d of S1 Text has %d sentences that the third build did not have; they are the two of the point."
                  % (number, len(added))]


# ------------------------------------------------------------------------------------------------ point 5

NUMBER_WORDS = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
                "eleven": 11, "twelve": 12, "twenty": 20}
TOKEN = re.compile(r"\d[\d,]*(?:\.\d+)?%?|\b(?:" + "|".join(NUMBER_WORDS) + r")\b", re.I)
LABEL = re.compile(r"\bS\d+ (?:Fig|Table|Text)\b|\bFig \d+\b")


def tokens(text):
    """The numbers of a passage, as the passage writes them: labels of figures, tables and texts left out, the
    comma of thousands removed, a number word turned into its digits."""
    out = []
    for found in TOKEN.finditer(LABEL.sub(" ", text)):
        t = found.group(0)
        out.append(str(NUMBER_WORDS[t.lower()]) if t.lower() in NUMBER_WORDS else t.replace(",", ""))
    return out


def conditions_around(tree, name):
    """Each call of a function, with the tests of the if statements it stands under."""
    out = []

    def visit(node, tests):
        if isinstance(node, ast.If):
            for child in node.body:
                visit(child, tests + [ast.unparse(node.test)])
            for child in node.orelse:
                visit(child, tests + ["not (%s)" % ast.unparse(node.test)])
            visit(node.test, tests)
            return
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == name:
            out.append((node.lineno, tests, ast.unparse(node.args[0]) if node.args else ""))
        for child in ast.iter_child_nodes(node):
            visit(child, tests)

    visit(tree, [])
    return out


def point_5(text, subs):
    body = text.split("holds it: ", 1)[1].split(". The lookup found", 1)[0]
    statements = [s.strip() for s in body.split(";")]
    if len(statements) != 7:
        raise RuntimeError("the point holds %d statements, not seven" % len(statements))
    s1_line = int(re.search(r"S1 Text, line (\d+)", text).group(1))

    source, tree = parse(CONTROL_SCRIPT)
    const = module_constants(tree)
    pairs, halves = rows_of(PAIRS), rows_of(SELF)
    ratio = np.array([float(r["obs_to_null_ratio"]) for r in pairs])
    n_types = [int(r["n_types"]) for r in pairs]
    species = [r["species"] for r in pairs]
    primary = load_json(REPO / const["CROSS_SPECIES_RESULTS"][0])
    xsp = primary["procrustes"]["distance"] / primary["permutation_test"]["null_distribution_summary"]["median"]
    matched = load_json(MATCHED)["all_pairs_stats"]
    mean, median = float(np.mean(ratio)), float(np.median(ratio))
    at_or_below = int(np.sum(ratio <= xsp))
    mouse = [float(r["obs_to_null_ratio"]) for r in pairs if r["species"] == "mouse"]
    p_low = [r for r in pairs if float(r["p_value"]) < 0.01]
    flagged = [r for r in pairs if r["significant_001"] == "True"]
    self_ratio = np.array([float(r["obs_to_null_ratio"]) for r in halves])
    self_median = float(np.median(self_ratio))
    files = "`%s`" % rel(PAIRS)
    rows = []

    def row(k, computed, extra, shown_by, value, note):
        wanted = tokens(statements[k])
        ok = wanted == computed and all(extra)
        verdict = HOLDS if ok else NOT
        rows.append((statements[k][:1].upper() + statements[k][1:], verdict, shown_by, value,
                     ["%s: %s The numbers of the statement, as the brief writes them: %s; as the files give them: %s."
                      % (verdict, note, listed(wanted) if wanted else "none", listed(computed) if computed else "none")]))

    row(0, [str(len(pairs)), str(species.count("human")), str(species.count("mouse")), str(min(n_types)), str(max(n_types))],
        [set(species) == {"human", "mouse"}], files,
        "%d rows; species: %d human, %d mouse; n_types from %d to %d" % (len(pairs), species.count("human"), species.count("mouse"),
                                                                       min(n_types), max(n_types)),
        "the file has one row for each pair, with its species and its number of shared types (column `n_types`).")

    uses = sorted(n.lineno for n in ast.walk(tree) if isinstance(n, ast.Compare) and isinstance(n.ops[0], ast.GtE)
                  and ast.unparse(n.comparators[0]) in ("min_shared", "min_cells"))      # the code; the docstrings say the same
    row(1, [str(const["MIN_SHARED_TYPES"][0]), str(const["MIN_CELLS_PER_TYPE"][0])],
        [min(n_types) >= const["MIN_SHARED_TYPES"][0], len(uses) == 2],
        "`%s`, lines %d and %d (the constants) and lines %s (where they are applied)"
        % (rel(CONTROL_SCRIPT), const["MIN_SHARED_TYPES"][1], const["MIN_CELLS_PER_TYPE"][1], listed(uses)),
        "MIN_SHARED_TYPES = %d; MIN_CELLS_PER_TYPE = %d" % (const["MIN_SHARED_TYPES"][0], const["MIN_CELLS_PER_TYPE"][0]),
        "a type counts in a tissue when it has at least MIN_CELLS_PER_TYPE cells there (`compute_tissue_centroids`), and a "
        "pair of tissues is taken when it shares at least MIN_SHARED_TYPES such types (`enumerate_tissue_pairs`); no stored "
        "pair has fewer types than the rule asks.")

    close = abs(mean - matched["mean_obs_null"]) <= 1e-12 and abs(median - matched["median_obs_null"]) <= 1e-12
    row(2, ["%.3f" % mean, "%.3f" % median], [close, matched["n"] == len(pairs)],
        "%s, column `obs_to_null_ratio`; `%s`, fields `all_pairs_stats.mean_obs_null` and `.median_obs_null`" % (files, rel(MATCHED)),
        "mean %r and median %r of the column; stored %r and %r" % (mean, median, matched["mean_obs_null"], matched["median_obs_null"]),
        "the mean and the median of the %d stored ratios, taken here from the column, equal the stored statistics to within "
        "1e-12: %s." % (len(pairs), close))

    row(3, [str(at_or_below)], [len(mouse) == 2, all(x > xsp for x in mouse),
                                abs(at_or_below / len(pairs) - matched["fraction_lower_than_cross_species"]) <= 1e-12],
        "%s, column `obs_to_null_ratio`; `%s`, fields `procrustes.distance` and `permutation_test.null_distribution_summary.median`"
        % (files, const["CROSS_SPECIES_RESULTS"][0]),
        "cross-species ratio %r; pairs at or below it: %d of %d; the mouse pairs: %s" % (xsp, at_or_below, len(pairs),
                                                                                         listed("%r" % x for x in mouse)),
        "the cross-species ratio is the distance of the primary result over the median of its null, as the control script "
        "and the panel take it; %d of the %d stored ratios are at or below it, the share that `%s` stores "
        "(`all_pairs_stats.fraction_lower_than_cross_species`, %r); the %d mouse pairs are both above it: %s."
        % (at_or_below, len(pairs), rel(MATCHED), matched["fraction_lower_than_cross_species"], len(mouse),
           all(x > xsp for x in mouse)))

    threshold = [n for n in ast.walk(tree) if isinstance(n, ast.Compare) and isinstance(n.comparators[0], ast.Constant)
                 and n.comparators[0].value == 0.01 and ast.unparse(n.left) == "p_value"]
    row(4, [str(len(p_low)), repr(threshold[0].comparators[0].value) if threshold else "not found"],
        [len(flagged) == len(p_low), [r["pair_id"] for r in flagged] == [r["pair_id"] for r in p_low]],
        "%s, columns `p_value` and `significant_001`; `%s`, line %s (`%s`)"
        % (files, rel(CONTROL_SCRIPT), listed(n.lineno for n in threshold), ast.unparse(threshold[0]) if threshold else ""),
        "rows with p_value below 0.01: %d; rows with significant_001 True: %d" % (len(p_low), len(flagged)),
        "the stored p of a pair is (draws at or below the observed distance + 1) / (draws + 1) over %s random relabelings, "
        "uncorrected; the column `significant_001` marks the same %d pairs." % (format(const["N_PERMUTATIONS"][0], ","), len(flagged)))

    around = conditions_around(tree, "random_half_split_comparison")
    function = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "random_half_split_comparison"][0]
    within = [n for n in ast.walk(function) if isinstance(n, ast.For) and ast.unparse(n.iter) == "valid_types"
              and any(isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute) and c.func.attr == "permutation"
                      for c in ast.walk(n))]
    human_only = len(around) == 1 and around[0][1] == ["species_label == 'human'"]
    row(5, [str(len(halves)), "%.3f" % self_median],
        [human_only, len(within) == 1, len(halves) == const["N_SELF_COMPARISONS"][0],
         {r["n_types"] for r in halves} == {str(len(primary["cell_types"]))}],
        "`%s`, column `obs_to_null_ratio`; `%s`, line %s (the one call, under `if %s:`) and line %s (the split inside the "
        "loop over the types)" % (rel(SELF), rel(CONTROL_SCRIPT), listed(a[0] for a in around),
                                 listed(t for a in around for t in a[1]), listed(n.lineno for n in within)),
        "%d rows, each on %s types; median %r" % (len(halves), listed(sorted({r["n_types"] for r in halves})), self_median),
        "the file has %d rows, the constant N_SELF_COMPARISONS (line %d). The control script calls the comparison of halves "
        "once, for the human cells only: %s. Inside it the cells of each type are permuted and cut in two halves, type by "
        "type: %s." % (len(halves), const["N_SELF_COMPARISONS"][1], human_only, len(within) == 1))

    panel_source, panel_tree = parse(PANEL_SCRIPT)
    panel_const = module_constants(panel_tree)
    null = np.load(REPO / panel_const["CROSS_SPECIES_NULL"][0])
    summary = primary["permutation_test"]["null_distribution_summary"]
    same_null = (panel_const["CROSS_SPECIES_NULL"][0] == const["CROSS_SPECIES_NULL"][0]
                 and len(null) == primary["permutation_test"]["n_permutations"]
                 and abs(float(np.median(null)) - summary["median"]) <= 1e-9 * summary["median"]
                 and abs(float(np.mean(null)) - summary["mean"]) <= 1e-9 * summary["mean"])
    drawn = [e for e in load_json(FIGURE_VALUES)["entries"] if e.get("figure") == "S2 Fig" and e.get("panel") == "E"
             and e.get("kind") == "npy"]
    sample = [kw.value.value for n in ast.walk(panel_tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
              and n.func.attr == "choice" for kw in n.keywords if kw.arg == "size"]
    row(6, [], [same_null, len(drawn) == 1 and drawn[0]["file"] == panel_const["CROSS_SPECIES_NULL"][0], len(sample) == 1],
        "`%s`, line %d (`CROSS_SPECIES_NULL`); `%s` against `%s`; `%s`"
        % (rel(PANEL_SCRIPT), panel_const["CROSS_SPECIES_NULL"][1], panel_const["CROSS_SPECIES_NULL"][0],
           const["CROSS_SPECIES_RESULTS"][0], rel(FIGURE_VALUES)),
        "%s draws; median %r, stored %r; mean %r, stored %r" % (format(len(null), ","), float(np.median(null)), summary["median"],
                                                               float(np.mean(null)), summary["mean"]),
        "the panel script reads one file of null draws, the one the control script names as the null of the cross-species "
        "test. It holds %s distances, the number of permutations of the primary result, and their median and mean are those "
        "the primary result stores for its null: %s. The violin is a sample of %s of them, each over that median. The record "
        "of the figure build names the same file for the violin: %s. No null of a tissue pair is stored: `%s` keeps only the "
        "median of each."
        % (format(len(null), ","), same_null, listed(sample), bool(drawn) and drawn[0]["file"] == panel_const["CROSS_SPECIES_NULL"][0],
           rel(PAIRS)))

    # every number of the two passages
    title = [n for n in range(1, len(REV_MS)) if REV_MS[n].startswith("S2 Fig.")]
    legend = sentences(REV_MS[title[0] + 1])
    start = [k for k, s in enumerate(legend) if s.startswith("(E)")][0]
    end = [k for k, s in enumerate(legend) if s.startswith("(F)")][0]
    legend_e = legend[start:end] + [s for s in legend[end:] if "(E):" in s]
    passage_s1 = new_sentences(REV_S1, OLD_S1, s1_line)
    null_over_median = float(np.median(null / np.median(null)))
    script, null_file = "`%s`" % rel(CONTROL_SCRIPT), "`%s`" % panel_const["CROSS_SPECIES_NULL"][0]
    facts = [(str(len(pairs)), "the number of pairs", files),
             (str(species.count("human")), "the number of human pairs", files),
             (str(species.count("mouse")), "the number of mouse pairs", files),
             (str(min(n_types)), "the fewest shared types of a pair", files),
             (str(const["MIN_SHARED_TYPES"][0]), "the constant MIN_SHARED_TYPES", script),
             (str(max(n_types)), "the most shared types of a pair", files),
             (str(const["MIN_CELLS_PER_TYPE"][0]), "the constant MIN_CELLS_PER_TYPE", script),
             (str(len(halves)), "the number of halves, one row each", "`%s`" % rel(SELF)),
             (str(const["N_SELF_COMPARISONS"][0]), "the constant N_SELF_COMPARISONS", script),
             ("%.3f" % mean, "the mean ratio of the pairs", files),
             ("%.2f" % mean, "the mean ratio of the pairs, at two decimals", files),
             ("%.3f" % median, "the median ratio of the pairs", files),
             (str(at_or_below), "the number of pairs at or below the cross-species ratio", files),
             ("%.0f%%" % (100 * at_or_below / len(pairs)), "the share of the pairs at or below the cross-species ratio", files),
             (str(len(p_low)), "the number of pairs with a stored p below the threshold", files),
             (repr(threshold[0].comparators[0].value) if threshold else "", "the threshold of the control script", script),
             ("%.3f" % self_median, "the median ratio of the halves", "`%s`" % rel(SELF)),
             ("%.3f" % xsp, "the cross-species ratio", "`%s`" % const["CROSS_SPECIES_RESULTS"][0]),
             ("%.1f" % null_over_median, "the median of the drawn null over its own median", null_file),
             (str(sample[0]) if sample else "", "the size of the sample of the null that the panel draws", "`%s`" % rel(PANEL_SCRIPT)),
             (str(const["N_PERMUTATIONS"][0]), "the constant N_PERMUTATIONS", script),
             (str(len(null)), "the number of draws in the null file", null_file)]
    seen, missing = [], []
    for sentence in passage_s1 + legend_e:
        for t in tokens(sentence):
            hits = [f for f in facts if f[0] == t]
            if not hits and t not in missing:
                missing.append(t)
            for f in hits:
                if f not in seen:
                    seen.append(f)
    ordered = self_median < mean < xsp < null_over_median
    verdict = HOLDS if not missing and ordered else NOT
    rows.append(("Every number of the two passages, the seven statements included", verdict,
                 "the files of the rows above",
                 "numbers in the %d new sentences of line %d of S1 Text and the %d sentences of the legend on panel E: %d "
                 "different ones; with a value of the files: %d; without: %s"
                 % (len(passage_s1), s1_line, len(legend_e), len({t for s in passage_s1 + legend_e for t in tokens(s)}),
                    len({t for s in passage_s1 + legend_e for t in tokens(s)} - set(missing)),
                    listed(missing) if missing else "none"),
                 ["%s: each number of the two passages equals a value of the files: %s. The order that the legend gives "
                  "(halves below pairs below cross-species below the null) holds on those values: %s."
                  % (verdict, "; ".join("%s is %s (%s)" % f for f in seen), ordered)]))
    further = ["Line %d of S1 Text, the %d sentences that the third build did not have: %s"
               % (s1_line, len(passage_s1), " ".join("\"%s\"" % s for s in passage_s1)),
               "The legend of S2 Fig (line %d of the revised manuscript), the %d sentences on panel E: %s"
               % (title[0] + 1, len(legend_e), " ".join("\"%s\"" % s for s in legend_e)),
               "Read as numbers: digits, with the comma of thousands removed, and the number words from two to twelve and "
               "twenty; the labels of figures, tables and texts are left out. The exact p-values of the 11 pairs on six "
               "types are the subject of Part 8 and are not part of this point."]
    return rows, further


# ------------------------------------------------------------------------------------------------ point 6

def numeric(text):
    text = str(text).strip().replace(MINUS, "-")
    return text if re.fullmatch(r"-?\d+(?:\.\d+)?", text) else None


def decimals(text):
    return len(text.split(".")[1]) if "." in text else 0


def at(text, d):
    return Decimal(text).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_EVEN)


class Table:
    """A table of the build, read as text. The precision of a column is the largest number of decimals of its
    numeric cells; a value and a cell are compared as numbers at the smaller of that and the decimals of the value."""

    def __init__(self, name):
        self.name, self.path = name, TABLES / ("%s_Table.csv" % name)
        with self.path.open(newline="", encoding="utf-8") as fh:
            rows = list(csv.reader(fh))
        self.head, self.rows = rows[0], rows[1:]
        self.precision = {}
        for j, column in enumerate(self.head):
            found = [decimals(numeric(r[j])) for r in self.rows if j < len(r) and numeric(r[j]) is not None]
            self.precision[column] = max(found) if found else None

    def holds(self, value, i, column):
        j = self.head.index(column)
        c = numeric(self.rows[i][j]) if j < len(self.rows[i]) else None
        if c is None or self.precision[column] is None or numeric(value) is None:
            return False
        d = min(decimals(value), self.precision[column])
        if d < 1 or self.precision[column] < decimals(value) - 1:
            return False        # a column of whole numbers, or one coarser than the text by more than a decimal, holds no such value
        return at(c, d) == at(value, d)

    def cells(self, value, rows=None, columns=None):
        return [(i, column) for i in (range(len(self.rows)) if rows is None else rows)
                for column in (self.head if columns is None else columns) if self.holds(value, i, column)]

    def where(self, i, column):
        keys = KEY_COLUMNS.get(self.name, 1)
        return "line %d (%s), column `%s`" % (i + 2, ", ".join(self.rows[i][:keys]), column)

    def shown(self, value, i, column):
        c = self.rows[i][self.head.index(column)]
        d = min(decimals(value), self.precision[column])
        if self.precision[column] < decimals(value):
            return "%s: the column gives %d decimals where the text gave %d" % (c, self.precision[column], decimals(value))
        return c if decimals(numeric(c)) == d else "%s, which is %s at %d decimals" % (c, at(numeric(c), d), d)


def digits_in(value, line):
    return re.search(r"(?<![\d.])%s(?!\d)" % re.escape(value.lstrip("-")), line) is not None


def stands_now(value, most=4):
    """Where the digits of a value stand in the three revised texts, as words: for each text its first lines."""
    parts = []
    for name, lines in REVISED_TEXTS:
        hits = [n for n in range(1, len(lines)) if digits_in(value, lines[n])]
        if hits:
            parts.append("%s, %s%s" % (name, at_lines(hits[:most]), " and %d more" % (len(hits) - most) if len(hits) > most else ""))
    return "; ".join(parts)


def point_6(text, subs):
    if len(subs) != 5:
        raise RuntimeError("the point holds %d sub-items, not five" % len(subs))
    rows, further, items = [], [], []
    for sub in subs:
        head = re.match(r"^line (\d+) \(([^)]*)\)", sub)
        table = re.search(r": (S\d+) Table[;.]$", sub)
        items.append((int(head.group(1)), head.group(2), sub[head.end():table.start()].replace(MINUS, "-"), Table(table.group(1))))

    def add(line, value, table, cells, label, extra=None):
        printed, here_now = digits_in(value, OLD_MS[line]), digits_in(value, REV_MS[line])
        elsewhere = stands_now(value)
        verdict = HOLDS if cells else NOT
        shown_by = "; ".join("`%s`, %s" % (rel(table.path), table.where(i, c)) for i, c in cells) if cells \
            else "no cell of `%s` holds it" % rel(table.path)
        value_text = "; ".join(table.shown(value, i, c) for i, c in cells) if cells else "none"
        note = ("%s: the third build printed these digits in line %d: %s; that line prints them now: %s; the same digits "
                "stand now in: %s." % (verdict, line, printed, here_now, elsewhere or "no line of the three revised texts"))
        notes = [note] + (extra or [])
        rows.append(("%s (%s)" % (value.replace("-", MINUS), label), verdict, shown_by, value_text, notes))

    # 1: S at one k under one weighting, for each pair: the value, its pair, and the row of the table
    line, place, desc, table = items[0]
    k = re.search(r"k = (\d+)", desc).group(1)
    weighting = re.search(r"under (\w+) weighting", desc).group(1)
    groups = re.findall(r"((?:-?\d+\.\d+(?:, | and )?)+) \(([^)]+)\)", desc)
    for values, pair in groups:
        row_of = [i for i, r in enumerate(table.rows) if r[0] == pair.replace(EN_DASH, "-") and weighting in r[1] and r[2] == k]
        if len(row_of) != 1:
            raise RuntimeError("the row of %s at k = %s under %s weighting is not found once in %s" % (pair, k, weighting, table.name))
        for value in re.findall(r"-?\d+\.\d+", values):
            add(line, value, table, table.cells(value, rows=row_of), "line %d, %s, k = %s, %s weighting" % (line, pair, k, weighting))
    # 2: the correlations and their p-values, each in its column
    line, place, desc, table = items[1]
    left, right = desc.split(" with p = ")
    rho_column = [c for c in table.head if "rho" in c.lower()]
    p_column = [c for c in table.head if c.lower().startswith("p")]
    rhos, ps = re.findall(r"-?\d+\.\d+", left), re.findall(r"-?\d+\.\d+", right)
    for k_, value in enumerate(rhos):
        together = [i for i, c in table.cells(value, columns=rho_column) if table.holds(ps[k_], i, p_column[0])]
        add(line, value, table, table.cells(value, columns=rho_column), "line %d, %s, a correlation" % (line, place),
            ["in %d of these rows the p-value of the same place in the list, %s, stands beside it." % (len(together), ps[k_])])
    for value in ps:
        add(line, value, table, table.cells(value, columns=p_column), "line %d, %s, a p-value" % (line, place))
    # 3: the two values of the base run: the row that holds both
    line, place, desc, table = items[2]
    values = re.findall(r"-?\d+\.\d+", desc)
    base = [i for i in range(len(table.rows)) if all(table.cells(v, rows=[i]) for v in values)]
    leaves = []

    def walk(node, path):
        if isinstance(node, dict):
            for key, child in node.items():
                walk(child, path + [str(key)])
        elif isinstance(node, list):
            for key, child in enumerate(node):
                walk(child, path + [str(key)])
        elif isinstance(node, float):
            leaves.append((path, node))

    walk(load_json(GENESTD), [])
    for value in values:
        same = [(p, x) for p, x in leaves if "%.*f" % (decimals(value), x) == value]
        parents = [".".join(p[:-1]) for p, x in same]
        both = sorted({q for q in parents if all(any(".".join(p[:-1]) == q and "%.*f" % (decimals(v), x) == v for p, x in leaves)
                                                 for v in values)})
        shown = ["`%s` = %r" % (".".join(p), x) for p, x in same if ".".join(p[:-1]) in both]
        add(line, value, table, table.cells(value, rows=base), "line %d, %s, the base run" % (line, place),
            ["the row of the base run is the one row of the table in which both values of the item stand (%d found). At the "
             "decimals of the text the value is in the result file behind the table, `%s`, tracked: %s, in the one object "
             "that holds both values: %s." % (len(base), rel(GENESTD), rel(GENESTD) in TRACKED, listed(shown) if shown else "not found")])
    # 4: the ratios of the sweep, in the column of the ratio
    line, place, desc, table = items[3]
    for value in re.findall(r"-?\d+\.\d+", desc):
        add(line, value, table, table.cells(value, columns=["obs_null"]), "line %d, %s" % (line, place))
    # 5: the largest margin
    line, place, desc, table = items[4]
    value = re.findall(r"-?\d+\.\d+", desc)[0]
    margins = [(Decimal(numeric(r[j])), i, c) for i, r in enumerate(table.rows) for j, c in enumerate(table.head)
               if c.startswith("margin") and numeric(r[j]) is not None]
    top = max(margins)
    add(line, value, table, [(top[1], top[2])] if table.holds(value, top[1], top[2]) else [],
        "line %d, %s, the largest margin" % (line, place),
        ["the largest of the %d cells of the margin columns (%s) is %s." % (len(margins), listed(sorted({c for _, _, c in margins})), top[0])])

    # the other values that the cut sentences of the five lines printed
    listed_values = {(item[0], v.lstrip("-")) for item in items for v in re.findall(r"-?\d+\.\d+", item[2])}
    number = re.compile(r"\d[\d,]*\.\d+|\d{1,3}(?:,\d{3})+")
    for line, place, desc, table in dict((item[0], item) for item in items).values():
        old, new = sentences(OLD_MS[line]), sentences(REV_MS[line])
        gone = [s for s in old if s not in new]
        kept_text = " ".join(s for s in new if s not in old)
        others = []
        for s in gone:
            for found in number.findall(s):
                if (line, found) not in listed_values and not digits_in(found, kept_text) and found not in others:
                    others.append(found)
        still = [(v, stands_now(v, most=3)) for v in others]
        nowhere = [v for v, where in still if not where]
        tables_of_line = [t for l2, _, _, t in items if l2 == line]
        further.append("Not asked, reported. Line %d (%s): numbers with a decimal point or a comma of thousands that the "
                       "sentences cut by the fourth issue printed, that the item does not list and that the line no longer "
                       "prints: %d. The same digits still stand in a revised text for: %s. In no revised text: %s."
                       % (line, place, len(others),
                          " / ".join("%s (%s)" % (v, where) for v, where in still if where) or "none",
                          " / ".join("%s (%s)" % (v, "; ".join("`%s`, %s" % (rel(t.path), t.where(i, c)) for t in tables_of_line
                                                                  for i, c in t.cells(v)) or "no cell of the named table")
                                     for v in nowhere) or "none"))
    if len(REV_MS) != len(OLD_MS):
        raise RuntimeError("the revised manuscript and the third build's do not have the same number of lines")
    further.insert(0, "A cell holds a value when the two are the same number at the precision of the table: at the decimals "
                   "of the text, or at those of the column when the column gives one decimal fewer (the precision of a column "
                   "is the largest number of decimals among its cells, so a cell such as 0.73 in a column of three decimals is "
                   "read as 0.730; a column of whole numbers, or one coarser than the text by more than one decimal, is not "
                   "taken to hold the value). The lines are those of the third build's manuscript, as the brief says; the "
                   "revised manuscript has the same %d lines." % (len(REV_MS) - 1))
    return rows, further


# ------------------------------------------------------------------------------------------------ point 7

def point_7():
    """The places seen while building. Each is described in typed words; what the words rest on is read again here,
    and the place is not written if a file no longer shows it."""
    places = []

    # 1. the header of the script that builds Fig 5 names a check that its code does not hold
    source_lines = [None] + FIG5_BUILD.read_text(encoding="utf-8").split("\n")
    doc = " ".join(ast.get_docstring(ast.parse("\n".join(source_lines[1:])), clean=False).split())
    said = [s for s in re.split(r"(?<=\.) ", doc) if "cell-split" in s]
    header_line = [n for n in range(1, len(source_lines)) if "cell-split" in source_lines[n]]
    item = [re.match(r"^\s+(\d+)\. ", source_lines[n]).group(1) for n in range(header_line[0], 0, -1)
            if re.match(r"^\s+(\d+)\. ", source_lines[n])][0]
    stored = [n for n in range(1, len(source_lines)) if "ceiling_cellsplit_spearman_median" in source_lines[n]]
    copy, canonical = aggregates_read(FIG5_BUILD), aggregates_read(FIG5_CANONICAL)
    extra = sorted(set(canonical["names"]) - set(copy["names"]))
    if len(said) != 1 or len(header_line) != 1 or not extra or not stored or any("_cs" in n for n in copy["names"]):
        raise RuntimeError("the header of %s and its code are not as the first place describes them" % rel(FIG5_BUILD))
    places.append(("The header of the script that builds Fig 5, item %s of its list of changes: \"%s\"" % (item, said[0]),
                   "`%s`, line %d" % (rel(FIG5_BUILD), header_line[0]),
                   "the code of the copy holds no such check. It names no aggregate file but the four of cap 10000 (point 1) and "
                   "takes the ceiling from the stored result (line %s). The check is in the canonical script only (`%s`: %s). "
                   "The figure is not touched by this: both scripts draw the stored value. It is a sentence of a script header "
                   "written in brief 9, in a folder where this pass changes only what Part 5 names."
                   % (listed(stored), rel(FIG5_CANONICAL),
                      listed("`%s`, line %s" % (n, listed(sorted(set(canonical["names"][n])))) for n in extra))))

    # 2. the reference line behind the note of panel E
    record = S2FIG_RECORD.read_text(encoding="utf-8").split("\n")
    now = [x.strip() for x in record if x.strip().startswith("now:") and "dashed lines that meet it" in x]
    line_of = [x.strip() for x in record if x.strip().startswith("a dashed line:")]
    as_before = [x.strip() for x in record if "are those that met it in the third build" in x]
    edges = [x.strip() for x in record if x.strip().startswith("the box now against the box of the third build")]
    _, panel_tree = parse(PANEL_SCRIPT)
    boxes = [dict((kw.arg, ast.literal_eval(kw.value)) for kw in b.value.keywords)
             for n in ast.walk(panel_tree) if isinstance(n, ast.Call) for b in n.keywords
             if b.arg == "bbox" and isinstance(b.value, ast.Call)]
    rules = [n for n in ast.walk(panel_tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
             and n.func.attr == "axhline" and any(kw.arg == "y" and isinstance(kw.value, ast.Constant) for kw in n.keywords)]
    # the panel file that the canonical script wrote, read in place: the paths that meet the box of its note
    _, canonical_tree = parse(CONTROL / "negative_control_figure.py")
    canonical_boxes = [dict((kw.arg, ast.literal_eval(kw.value)) for kw in b.value.keywords)
                       for n in ast.walk(canonical_tree) if isinstance(n, ast.Call) for b in n.keywords
                       if b.arg == "bbox" and isinstance(b.value, ast.Call)]
    page = fitz.open(str(CANONICAL_PANEL))[0]
    drawn = page.get_drawings()
    note = [d for d in drawn if d.get("fill") and all(abs(a - b) < 0.01 for a, b in zip(d["fill"], NOTE_FILL))]
    met, met_dashed = [], []
    if len(note) == 1:
        r = note[0]["rect"]
        met = [d for d in drawn if d is not note[0] and min(r.x1, d["rect"].x1) >= max(r.x0, d["rect"].x0)
               and min(r.y1, d["rect"].y1) >= max(r.y0, d["rect"].y0)
               and not (d.get("fill") and all(c > 0.99 for c in d["fill"]) and not d.get("color"))]     # the white grounds apart
        met_dashed = [d for d in met if d.get("dashes") and d["dashes"].strip() != "[] 0"]
    if (len(now) != 1 or not now[0].endswith("dashed lines that meet it: 1") or len(line_of) != 2 or line_of[0] != line_of[1]
            or len(as_before) != 1 or not as_before[0].endswith("True") or len(boxes) != 1 or len(rules) != 1
            or len(edges) != 1 or "same left, right and top edge: True" not in edges[0]
            or boxes[0].get("facecolor") != "lightyellow" or canonical_boxes != boxes
            or len(note) != 1 or len(met) != 1 or len(met_dashed) != 1):
        raise RuntimeError("the record of the S2 Fig check, the two panel scripts or the panel file of the canonical script "
                           "is not as the second place describes it")
    places.append(("Panel E of S2 Fig: the note that Part 5 shortened, and the dashed reference line at ratio %s"
                   % ast.unparse([kw.value for kw in rules[0].keywords if kw.arg == "y"][0]),
                   "`%s`, page 1; `%s`, section 7; `%s`, line %d (`%s`) and the call of the note (its box: %s)"
                   % (rel(FIGURES / "out/S2_Fig.pdf"), rel(S2FIG_RECORD), rel(PANEL_SCRIPT), rules[0].lineno, ast.unparse(rules[0]),
                      ", ".join("%s %r" % kv for kv in boxes[0].items())),
                   "the grey dashed line passes behind the box of the note, at the height of its second line of text; the box is "
                   "drawn at alpha %s, so the line shows faintly through it. The record reads: \"%s\", the line being \"%s\". It "
                   "is not new. The record: \"%s\". The panel file that the canonical script wrote (`%s`, read in place here) "
                   "shows the same: %d path other than the white grounds meets the box of its note, and it is a dashed line of "
                   "stroke %s; the two scripts draw the box with the same settings: %s. Part 5 took one line of text out of the "
                   "box and moved nothing (the record: \"%s\"); the note meets no violin, no point and no axis line. The brief "
                   "names a violin, a point and the frame; whether a reference line behind the note counts under its stop point "
                   "7 is put to the adviser in the results file. Reported, not changed."
                   % (boxes[0].get("alpha"), now[0], line_of[1], as_before[0], rel(CANONICAL_PANEL), len(met),
                      tuple(round(c, 2) for c in met_dashed[0]["color"]), canonical_boxes == boxes, edges[0])))
    return places


# ------------------------------------------------------------------------------------------------ the file

def main():
    points, subs, tail = read_points()
    checks = {1: point_1, 2: point_2, 3: point_3, 4: point_4, 5: point_5, 6: point_6}
    results, failed = {}, []
    for n, check in checks.items():
        try:
            results[n] = check(points[n], subs[n])
        except Exception as error:      # a check that cannot run is reported, never passed over
            results[n] = ([("THE CHECK DID NOT RUN", CANNOT, "", "", ["%s: %s" % (type(error).__name__, error)])], [])
            failed.append("point %d" % n)
    try:
        places = point_7()
    except Exception as error:
        places = [("THE LIST COULD NOT BE MADE", "", "%s: %s" % (type(error).__name__, error))]
        failed.append("point 7")

    out = ["# TO_CONFIRM_brief10a_pass4.md", "",
           "Paper PONE-D-26-42571, major revision. Brief 10A, fourth pass, Part 7, 2026-12-10. Written by "
           "`analysis/redteam/revision/brief10a_pass4_to_confirm.py`; nothing here is typed by hand. The points are the "
           "seven of Part 7 of the brief, in its words, which are read from `%s` (cut from the brief by a logged command). "
           "The points of the earlier lists were confirmed in the earlier builds and are not confirmed again, as the brief "
           "says." % rel(POINTS), "",
           "No analysis was run. Each value is read from a text or a table of this build, from the third build (commit "
           "`%s`), from a tracked result file or from a tracked script, read and not run. Nothing in the texts, the tables "
           "or the figures was changed for a point." % THIRD_BUILD, "",
           "One verdict for each row: holds, does not hold, or cannot tell. A point with several rows holds only if every "
           "row holds; it does not hold if any row does not hold; otherwise it cannot be told. The notes under each table "
           "give the parts. \"Tracked at the tip\" is tracked in the last commit of `plosone-revision` when this file was "
           "written.", "",
           "| | rows | holds | does not hold | cannot tell | the point |", "|---|---|---|---|---|---|"]
    verdict_of, every = {}, []
    for n in sorted(results):
        verdicts = [r[1] for r in results[n][0]]
        verdict_of[n] = combine(verdicts)
        every += verdicts
        out.append("| point %d | %d | %d | %d | %d | **%s** |" % (n, len(verdicts), verdicts.count(HOLDS), verdicts.count(NOT),
                                                                  verdicts.count(CANNOT), verdict_of[n]))
    of_points = list(verdict_of.values())
    out.append("| the %d points with a verdict | | %d | %d | %d | |" % (len(of_points), of_points.count(HOLDS), of_points.count(NOT),
                                                                        of_points.count(CANNOT)))
    out.append("| all rows with a verdict | %d | %d | %d | %d | |" % (len(every), every.count(HOLDS), every.count(NOT),
                                                                      every.count(CANNOT)))
    out.append("| point 7: places seen while building, reported | %d | | | | |" % len(places))
    elsewhere = [("the scripts that read other aggregate files (point 1)", any("run_donor_stability.py" in f for f in results[1][1])),
                 ("the second comparison of the strongest gene (point 4)", any(len(r[4]) > 1 for r in results[4][0])),
                 ("the decimals of S8 Table (point 6)", any("the column gives" in r[3] for r in results[6][0]))]
    out.extend(["", "Reported beside the verdicts, and not changed: %s; and the %d places of point 7."
                % ("; ".join(what for what, there in elsewhere if there), len(places))])

    for n in sorted(results):
        rows, further = results[n]
        out.extend(["", "## Point %d: %s" % (n, verdict_of[n]), "", "> %d. %s" % (n, points[n])])
        out.extend("> - %s" % s for s in subs[n])
        out.extend(["", "| n | the part | verdict | the file and field or line that shows it | value |", "|---|---|---|---|---|"])
        for k, (text, verdict, shown_by, value, notes) in enumerate(rows, 1):
            out.append("| %d | %s | **%s** | %s | %s |" % (k, cell(text), verdict, cell(shown_by), cell(value)))
        out.extend(["", "Notes."])
        for k, (text, verdict, shown_by, value, notes) in enumerate(rows, 1):
            for j, note in enumerate(notes):
                out.append("- %s%s" % ("Row %d. " % k if j == 0 else "Row %d, further. " % k, note[:1].upper() + note[1:]))
        out.extend("- %s" % f for f in further)

    out.extend(["", "## Point 7: places seen while building", "", "> 7. %s" % points[7], "",
                "| n | the place | where | what was seen |", "|---|---|---|---|"])
    for k, (place, where, what) in enumerate(places, 1):
        out.append("| %d | %s | %s | %s |" % (k, cell(place), cell(where), cell(what[:1].upper() + what[1:])))
    if not places:
        out.append("| | none | | |")
    out.extend(["", "In the paper itself, the texts and the tables of this build, nothing was seen that reads wrong and is not in "
                    "an input file. Things seen in sentences that do come from an input file are under the points they belong "
                    "to, each reported and not changed: %s." % listed([what for what, there in elsewhere if there])])

    stale = rows_of(HERE / "stale_checklist_brief10a_pass4.csv")
    third = rows_of(HERE / "stale_checklist_brief10a_pass3.csv")
    names = ("gone", "still present", "not in a file of this build")
    count = lambda rows: [sum(1 for r in rows if r["verdict"] == name) for name in names]      # noqa: E731
    of_brief = [int(x) for x in re.search(r"\((\d+), (\d+) and (\d+)\)", tail).groups()]
    key = lambda r: (r["census_line"], r["row"])                                               # noqa: E731
    then = {key(r): r for r in third}
    same_lines = [key(r) for r in stale] == [key(r) for r in third] and len(then) == len(third)
    moved = [(then[key(r)], r) for r in stale if key(r) in then and then[key(r)] != r]
    changed_verdict = [b for a, b in moved if a["verdict"] != b["verdict"]]
    out.extend(["", "## The checklist of stale values, run once more", "",
                "> %s" % tail, "",
                "`census_stale_values.csv` over the revised texts and the tables of the fourth build "
                "(`brief10a_pass4_stale_checklist.py`, which runs the script of the first pass unchanged; "
                "`stale_checklist_brief10a_pass4.csv`).", "",
                "| | gone | still present | not in a file of this build |", "|---|---|---|---|",
                "| the third build, as the brief gives it | %d | %d | %d |" % tuple(of_brief),
                "| the third build, counted in `stale_checklist_brief10a_pass3.csv` | %d | %d | %d |" % tuple(count(third)),
                "| this build | %d | %d | %d |" % tuple(count(stale)), "",
                "- No count differs: %s. The record has the same %d lines as that of the third build, paired by census line "
                "and row: %s. The verdict of every line is that of the third build: %s."
                % (count(stale) == count(third) == of_brief, len(stale), same_lines, not changed_verdict)])
    for a, b in moved:
        cells_that_differ = [k for k in b if a[k] != b[k]]
        out.append("- %s (%s), verdict %s in both builds: the record differs in the cell %s. %s"
                   % (b["census_line"], b["row"], b["verdict"], listed("`%s`" % c for c in cells_that_differ),
                      " ".join("`%s` was \"%s\" and is now \"%s\"." % (c, a[c][:160] or "(empty)", b[c][:160] or "(empty)")
                               for c in cells_that_differ)))
    for row in stale:
        if row["verdict"] == "still present":
            out.append("- Still present, as in the third build: %s (%s), %s, %s: the printed %s; %s. %s"
                       % (row["census_line"], row["row"], row["file_of_this_build"], row["place"], row["printed"],
                          row["now"], row["note"][:1].upper() + row["note"][1:]))
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")

    print("points with a verdict: %d; holds %d; does not hold %d; cannot tell %d" % (len(of_points), of_points.count(HOLDS),
                                                                                    of_points.count(NOT), of_points.count(CANNOT)))
    print("rows with a verdict: %d; holds %d; does not hold %d; cannot tell %d; places reported under point 7: %d"
          % (len(every), every.count(HOLDS), every.count(NOT), every.count(CANNOT), len(places)))
    for n in sorted(results):
        for k, (text, verdict, shown_by, value, notes) in enumerate(results[n][0], 1):
            print("%-13s point %d row %2d  %s" % (verdict, n, k, value[:150]))
    print("stale checklist: %s; the third build %s; the brief %s" % (count(stale), count(third), of_brief))
    if failed:
        print("CHECKS THAT DID NOT RUN: %s" % "; ".join(failed))
        for n in sorted(results):
            for row in results[n][0]:
                if row[0] == "THE CHECK DID NOT RUN":
                    print("   point %d: %s" % (n, row[4]))
    print("wrote %s (%d lines)" % (rel(OUT), len(out)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
