#!/usr/bin/env python3
"""
brief10a_pass5_close_step3_readers.py -- closing step of the fifth pass of brief 10A, Step 3, item 4: every script
outside docs/submission/plosone/revision/text/src/ that reads the supporting input file, and whether what it reads
is the same in the fifth issue of that file (commit FIFTH_BUILD) and in the sixth (the working tree).

Paper PONE-D-26-42571, major revision, 2026-12-13. The script changes nothing but its own record,
brief10a_pass5_close_step3_readers.txt. No table, no field file and no figure is built: no builder is run or
imported. The scripts are read as text and parsed (ast); the two issues of the input file are parsed with the parser
that every one of these scripts uses, text/src/proposed_inputs.py (parse_supporting), which is imported.

Parts of the record:

  1. The two issues, parsed: every place of the parsed file at which they differ.
  2. The scripts: every tracked .py or .sh file outside text/src/ that names the file, calls parse_supporting, or
     reads the folder inputs/ by a name that it does not type; for each, the lines at which it reads and the keys
     of the parsed file that its code takes.
  3. The three builders of tables/ (build_S13.py, build_S15.py, build_S16.py): the values that each takes, worked
     out here as its own lines work them out, in both issues.
  4. The other scripts, by what they are.
  5. Beside the input file: the builders of tables/ and of fields/ that read the rebuilt text of text/, and whether
     the lines that each takes are the same in the fifth build and now.

Exit status: 0 when the three builders of tables/ take the same values from both issues, no script of fields/src/ or
figures/src/ reads the file, every script found is one of the kinds that part 4 names, and part 5 holds; 1
otherwise; 2 when a part of this script could not be made.

Usage:  .venv/bin/python -I -B analysis/redteam/revision/brief10a_pass5_close_step3_readers.py
"""

import ast
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
REV = "docs/submission/plosone/revision"
SUPP = REV + "/inputs/SUPPORTING_TEXT_PROPOSED.md"
NAME = "SUPPORTING_TEXT_PROPOSED"
FIFTH_BUILD = "fff6f32"
OUT = HERE / "brief10a_pass5_close_step3_readers.txt"
POSITIONS = ("input_line", "first", "last", "n_lines", "path")     # where a thing stands in the input file

sys.dont_write_bytecode = True
sys.path.insert(0, str(REPO / REV / "text" / "src"))
import proposed_inputs as P     # noqa: E402


def git(*args):
    done = subprocess.run(["git", *args], capture_output=True, cwd=str(REPO))
    if done.returncode != 0:
        raise RuntimeError("git %s: %s" % (" ".join(args), done.stderr.decode("utf-8", "replace").strip()))
    return done.stdout


def places(a, b, path):
    """Every place at which two parsed files differ, as (path, before, now)."""
    if type(a) is not type(b):
        return [(path, a, b)]
    if isinstance(a, dict):
        out = []
        for k in sorted(set(a) | set(b), key=str):
            if k not in a or k not in b:
                out.append(("%s.%s" % (path, k), a.get(k, "<absent>"), b.get(k, "<absent>")))
            else:
                out += places(a[k], b[k], "%s.%s" % (path, k))
        return out
    if isinstance(a, (list, tuple)):
        if len(a) != len(b):
            return [(path, "%d members" % len(a), "%d members" % len(b))]
        out = []
        for i, (x, y) in enumerate(zip(a, b)):
            out += places(x, y, "%s[%d]" % (path, i))
        return out
    return [] if a == b else [(path, a, b)]


def keys_taken(tree):
    """What the code of a script takes from the parsed supporting file: the names to which it gives the parsed file
    (a name assigned from a call of parse_supporting, or a parameter of the same name), the keys with which it
    subscripts them, the keys with which it subscripts the call itself, and the functions to which it passes them."""
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
            func = node.value.func
            if (isinstance(func, ast.Attribute) and func.attr == "parse_supporting") or \
                    (isinstance(func, ast.Name) and func.id == "parse_supporting"):
                names |= {t.id for t in node.targets if isinstance(t, ast.Name)}
    keys, passed = set(), set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant) and isinstance(node.slice.value, str):
            value = node.value
            if isinstance(value, ast.Name) and value.id in names:
                keys.add(node.slice.value)
            if isinstance(value, ast.Call) and getattr(value.func, "attr", getattr(value.func, "id", "")) == "parse_supporting":
                keys.add(node.slice.value)
        if isinstance(node, ast.Call) and getattr(node.func, "attr", getattr(node.func, "id", "")) != "parse_supporting":
            if any(isinstance(a, ast.Name) and a.id in names for a in node.args):
                passed.add(getattr(node.func, "attr", getattr(node.func, "id", "?")))
    return sorted(names), sorted(keys), sorted(passed)


def keys_of_function(tree, name):
    """The keys with which a function of a script subscripts its first parameter."""
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == name and node.args.args:
            param = node.args.args[0].arg
            return sorted({s.slice.value for s in ast.walk(node) if isinstance(s, ast.Subscript)
                           and isinstance(s.value, ast.Name) and s.value.id == param
                           and isinstance(s.slice, ast.Constant) and isinstance(s.slice.value, str)})
    return None


def without_positions(x):
    if isinstance(x, dict):
        return {k: without_positions(v) for k, v in x.items() if k not in POSITIONS}
    if isinstance(x, (list, tuple)):
        return [without_positions(v) for v in x]
    return x


def lines_with(text, pattern):
    return [(k, line) for k, line in enumerate(text.split("\n"), 1) if re.search(pattern, line)]


def main():
    w = []
    w.append("Closing step of the fifth pass of brief 10A, Step 3, item 4: the scripts outside %s/text/src/ that read "
             "the supporting input file, and what each reads in the fifth and in the sixth issue" % REV)
    w.append("Written by analysis/redteam/revision/brief10a_pass5_close_step3_readers.py. The fifth issue is the file "
             "of commit %s; the sixth is the file of the working tree. No builder is run or imported." % FIFTH_BUILD)
    w.append("")

    # ---- 1. the two issues, parsed ------------------------------------------------------------------------
    old_bytes, new_bytes = git("show", "%s:%s" % (FIFTH_BUILD, SUPP)), (REPO / SUPP).read_bytes()
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / (NAME + ".md")
        path.write_bytes(old_bytes)
        old = P.parse_supporting(path)
    new = P.parse_supporting(REPO / SUPP)
    differ = places(old, new, "parsed")
    numbers = [(p, a, b) for p, a, b in differ if isinstance(a, int) and isinstance(b, int)]
    positions = [d for d in differ if d[0].rsplit(".", 1)[1] in POSITIONS]
    texts = [d for d in differ if d not in positions]
    steps = sorted({b - a for _, a, b in numbers})
    w.append("1. The two issues of the file, parsed (parse_supporting of text/src/proposed_inputs.py)")
    w.append("   Lines of the file: %d in the fifth issue, %d in the sixth. Keys of the parsed file: %s."
             % (old["n_lines"], new["n_lines"], ", ".join(sorted(new))))
    w.append("   Places of the parsed file at which the two issues differ: %d. Of them %d say where a thing stands in "
             "the input file (%s): the name of the file read, the number of its lines, and %d line numbers, each of "
             "which is %s in the sixth issue (the head of the sixth issue is that much shorter)."
             % (len(differ), len(positions), ", ".join(POSITIONS), len(numbers) - 1,
                " or ".join("%d lower" % -s if s < 0 else "%d higher" % s for s in steps if s != new["n_lines"] - old["n_lines"])
                or "%d lower" % (old["n_lines"] - new["n_lines"])))
    w.append("   The other places, which hold text: %d." % len(texts))
    entries_with_text = set()
    for p, a, b in texts:
        where = [k for k in range(min(len(a), len(b))) if a[k] != b[k]] if isinstance(a, str) and isinstance(b, str) else []
        found = re.match(r"parsed\.(\w+)\[(\d+)\]", p)
        heading = new[found.group(1)][int(found.group(2))].get("heading") if found else None
        if found:
            entries_with_text.add((found.group(1), int(found.group(2))))
        w.append("      %s (the entry '%s'): %s"
                 % (p, heading, "%d characters in each issue; they differ at %d place%s%s"
                    % (len(a), len(where), "" if len(where) == 1 else "s",
                       "".join(": character %d, %r in the fifth issue and %r in the sixth" % (k + 1, a[k], b[k]) for k in where[:4]))
                    if isinstance(a, str) and isinstance(b, str) and len(a) == len(b) else "%r / %r" % (a, b)))
    one_entry = len(entries_with_text) == 1
    w.append("   So the text of the parsed file differs in one entry and in no other: %s%s."
             % (one_entry, "".join(" (%s[%d])" % e for e in sorted(entries_with_text))))
    same_key = {k: without_positions(old[k]) == without_positions(new[k]) for k in new if k not in POSITIONS}
    w.append("   Key by key, the line numbers left aside: %s."
             % "; ".join("%s %s" % (k, "the same" if v else "DIFFERS") for k, v in sorted(same_key.items())))
    w.append("")

    # ---- 2. the scripts -----------------------------------------------------------------------------------
    w.append("2. The scripts that read the file")
    tracked = [x for x in git("ls-files", "--", "*.py", "*.sh").decode("utf-8").split("\n") if x]
    itself = str(Path(__file__).resolve().relative_to(REPO))
    outside = [x for x in tracked if not x.startswith(REV + "/text/src/") and x != itself]
    found = {}
    for name in outside:
        try:
            text = (REPO / name).read_text(encoding="utf-8")
        except (UnicodeDecodeError, FileNotFoundError):
            continue
        by_name = lines_with(text, NAME)
        by_call = lines_with(text, r"parse_supporting\(")
        # a path into inputs/ whose last part is not typed, or a listing of that folder
        by_folder = (lines_with(text, r"\bINPUTS\s*/\s*(?![\"'])\w|\bINPUTS\.(glob|rglob|iterdir)\(")
                     if re.search(r"INPUTS\b.*=.*[\"']inputs[\"']", text) else []) + \
            lines_with(text, r"[\"']inputs[\"']\s*/\s*(?![\"'])[A-Za-z_]|[\"']inputs[\"']\)?\.(glob|rglob|iterdir)\(")
        if by_name or by_call or by_folder:
            found[name] = (text, by_name, by_call, sorted(set(by_folder)))
    w.append("   Tracked .py and .sh files of the clone: %d; outside %s/text/src/, this script apart (it reads both "
             "issues to compare them): %d. Searched in each of those: the name of the file (%s), a call of "
             "parse_supporting, and a path into the folder inputs/ whose last part the script does not type (a "
             "variable, or a listing of the folder). Scripts found: %d."
             % (len(tracked), REV, len(outside), NAME, len(found)))
    taken = {}
    for name in sorted(found):
        text, by_name, by_call, by_folder = found[name]
        tree = ast.parse(text)
        names, keys, passed = keys_taken(tree)
        through = {}
        for func in passed:
            own = keys_of_function(tree, func)
            if own is None:     # a function of another script of the same folder
                for other in sorted((REPO / name).parent.glob("*.py")):
                    own = keys_of_function(ast.parse(other.read_text(encoding="utf-8")), func)
                    if own is not None:
                        through[func] = (other.name, own)
                        break
            else:
                through[func] = (Path(name).name, own)
        all_keys = sorted(set(keys) | {k for _, ks in through.values() for k in ks})
        whole = lines_with(text, r"%s[^\n]*\)\.read_(text|bytes)\(|read_(text|bytes)\(\)[^\n]*%s" % (NAME, NAME))
        taken[name] = (all_keys, bool(whole or by_folder))
        w.append("   %s" % name)
        w.append("      %s; %s%s"
                 % (("names the file at line%s %s" % ("" if len(by_name) == 1 else "s", ", ".join(str(k) for k, _ in by_name)))
                    if by_name else "does not name the file",
                    ("calls parse_supporting at line%s %s" % ("" if len(by_call) == 1 else "s", ", ".join(str(k) for k, _ in by_call)))
                    if by_call else "does not call parse_supporting",
                    ("; forms a path into inputs/ from a name it does not type at line%s %s"
                     % ("" if len(by_folder) == 1 else "s", ", ".join(str(k) for k, _ in by_folder))) if by_folder else ""))
        w.append("      keys of the parsed file that its code takes: %s%s%s"
                 % (", ".join(keys) or "none",
                    "".join("; through %s() of %s: %s" % (f, src, ", ".join(ks) or "none") for f, (src, ks) in sorted(through.items())),
                    ("; it also reads the file itself at line%s %s" % ("" if len(whole) == 1 else "s", ", ".join(str(k) for k, _ in whole)))
                    if whole else ""))
    w.append("")

    # ---- 3. the three builders of tables/ -----------------------------------------------------------------
    w.append("3. The builders of %s/tables/ that read the file, and the values that each takes" % REV)
    builders = sorted(x for x in found if x.startswith(REV + "/tables/src/build_"))
    ok = []

    def quote(name, pattern):
        got = lines_with(found[name][0], pattern)
        if not got:
            raise RuntimeError("%s does not hold a line with %r" % (name, pattern))
        return ["         %4d| %s" % (k, line.strip()) for k, line in got]

    # build_S13.py: the footnote, and the caption of the entry whose item is "S13 Table"
    s13 = REV + "/tables/src/build_S13.py"
    w.append("   %s takes the footnote of S13 Table and the caption of S13 Table. Its lines:" % s13)
    w.extend(quote(s13, r'supp\["s13_footnote"\]|supp\["caption_entries"\]|\["paragraph_blocks"\]\[0\]\[0\]'))
    values = []
    for parsed in (old, new):
        entry = [e for e in parsed["caption_entries"] if e.get("item") == "S13 Table"]
        if len(entry) != 1:
            raise RuntimeError("the entry of S13 Table is not found once")
        values.append((parsed["s13_footnote"], entry[0]["paragraph_blocks"][0][0], parsed["caption_entries"].index(entry[0])))
    same = values[0][0] == values[1][0] and values[0][1] == values[1][1]
    ok.append(same)
    w.append("      the footnote: %d items in the fifth issue, %d in the sixth; the same, item by item: %s. The caption "
             "(of caption_entries[%d], the entry with the item 'S13 Table'): %d characters in the fifth issue, %d in the "
             "sixth; the same: %s. The entry whose text differs is another one (%s): %s."
             % (len(values[0][0]), len(values[1][0]), values[0][0] == values[1][0], values[1][2], len(values[0][1]),
                len(values[1][1]), values[0][1] == values[1][1],
                ", ".join("%s[%d]" % e for e in sorted(entries_with_text)), ("caption_entries", values[1][2]) not in entries_with_text))

    # build_S15.py: measure_labels(), the section of S1 Text on the alternative measures
    s15 = REV + "/tables/src/build_S15.py"
    w.append("   %s takes, in measure_labels(), one new section of S1 Text. Its lines:" % s15)
    w.extend(quote(s15, r'supp\["new_sections"\]|section\[0\]\["paragraph"\]|section\[0\]\["number"\]'))
    wanted = re.search(r'if "([^"]+)" in s\["title"\]', found[s15][0])
    if not wanted:
        raise RuntimeError("build_S15.py does not choose the section by words of its title")
    values = []
    for parsed in (old, new):
        section = [s for s in parsed["new_sections"] if wanted.group(1) in s["title"]]
        if len(section) != 1:
            raise RuntimeError("the section is not found once")
        values.append((section[0]["title"], section[0]["number"], section[0]["paragraph"]))
    same = values[0] == values[1]
    ok.append(same)
    w.append("      the section chosen by the words of its title that the script holds: section %d in the fifth issue "
             "and %d in the sixth; its title, its number and its paragraph (%d characters) the same: %s. The key "
             "new_sections as a whole, the line numbers aside: %s."
             % (values[0][1], values[1][1], len(values[1][2]), same, "the same" if same_key["new_sections"] else "DIFFERS"))

    # build_S16.py: the paragraphs of the entries with the new captions, and measure_labels() of build_S15.py
    s16 = REV + "/tables/src/build_S16.py"
    w.append("   %s takes the caption of S16 Table from the entry with the new captions, and the names of the measures "
             "through measure_labels() of build_S15.py. Its lines:" % s16)
    w.extend(quote(s16, r'supp\["caption_entries"\]|e\["action"\] == "new_captions"|measure_labels\(supp\)|startswith\('))
    values = []
    for parsed in (old, new):
        entries = [e for e in parsed["caption_entries"] if e["action"] == "new_captions"]
        values.append(([p for e in entries for p in e["paragraphs"]], [parsed["caption_entries"].index(e) for e in entries]))
    same = values[0][0] == values[1][0]
    ok.append(same)
    w.append("      entries with the new captions: caption_entries%s; their paragraphs, of which the caption of S16 "
             "Table is one: %d in the fifth issue, %d in the sixth; the same, paragraph by paragraph: %s. None of these "
             "entries is the one whose text differs: %s."
             % ("".join("[%d]" % k for k in values[1][1]), len(values[0][0]), len(values[1][0]), same,
                not any(("caption_entries", k) in entries_with_text for k in values[1][1])))
    builders_hold = all(ok) and builders == sorted([s13, s15, s16])
    w.append("   Builders of tables/ that read the file: %d (%s). Each takes the same values from the fifth and from the "
             "sixth issue: %s. None of them takes a line number of the input file: %s."
             % (len(builders), ", ".join(Path(x).name for x in builders), builders_hold,
                not any(k in POSITIONS for x in builders for k in taken[x][0])))
    w.append("")

    # ---- 4. the other scripts -----------------------------------------------------------------------------
    w.append("4. The other scripts found")
    kinds = [
        ("the builder of the line map, whose file Step 4 of the closing step builds again (it takes the line of each "
         "entry in the input file, and those lines moved)", lambda x: x == REV + "/review/src/build_line_map.py"),
        ("comparison scripts of earlier passes in tables/src/, which hold the footnote of S13 Table of an earlier build "
         "against the one of their own; none is run in this step", lambda x: re.match(REV + r"/tables/src/compare_with_\w+_build\.py$", x)),
        ("scripts that wrote the results and the points to confirm of the five passes of brief 10A in "
         "analysis/redteam/revision/; each reported on the issue of its own pass, builds no file of the review copy, "
         "and is not run in this step", lambda x: re.match(r"analysis/redteam/revision/brief10a(_pass\d)?_(results|to_confirm)\.py$", x)),
    ]
    rest = [x for x in sorted(found) if x not in builders]
    placed = set()
    for label, test in kinds:
        here = [x for x in rest if test(x)]
        placed |= set(here)
        w.append("   %d: %s." % (len(here), label))
        for x in here:
            keys, whole = taken[x]
            w.append("      %s: %s%s"
                     % (x, ("keys taken: %s; each the same in both issues, the line numbers aside: %s"
                            % (", ".join(keys), all(same_key.get(k, True) for k in keys))) if keys
                        else "it takes no key of the parsed file",
                        "; it also reads the file itself, or a file of inputs/ by a name it does not type" if whole else ""))
    unplaced = [x for x in rest if x not in placed]
    fields_or_figures = [x for x in found if x.startswith(REV + "/fields/") or x.startswith(REV + "/figures/")]
    w.append("   Scripts found that are of none of these kinds: %d%s. Scripts of %s/fields/ and of %s/figures/ among "
             "those found: %d."
             % (len(unplaced), (" (" + ", ".join(unplaced) + ")") if unplaced else "", REV, REV, len(fields_or_figures)))
    w.append("")

    # ---- 5. the rebuilt text ------------------------------------------------------------------------------
    w.append("5. Beside the input file: the builders of tables/ and of fields/ that read the rebuilt text")
    text_files = ("manuscript_combined.txt", "S1_Text.txt", "S2_Text.txt", "reference_map.csv")
    lines_differ = {}
    for name in text_files:
        a = git("show", "%s:%s/text/%s" % (FIFTH_BUILD, REV, name)).decode("utf-8").split("\n")
        b = (REPO / REV / "text" / name).read_text(encoding="utf-8").split("\n")
        lines_differ[name] = [k + 1 for k in range(max(len(a), len(b))) if (a[k:k + 1] or [None]) != (b[k:k + 1] or [None])]
    old_ms = git("show", "%s:%s/text/manuscript_combined.txt" % (FIFTH_BUILD, REV)).decode("utf-8").split("\n")
    new_ms = (REPO / REV / "text" / "manuscript_combined.txt").read_text(encoding="utf-8").split("\n")
    w.append("   Lines of the files of text/ that differ from the fifth build: %s."
             % "; ".join("%s %s" % (n, ", ".join(map(str, v)) or "none") for n, v in lines_differ.items()))
    text_readers = {}
    for name in tracked:
        if name.startswith((REV + "/tables/src/", REV + "/fields/src/")):
            got = lines_with((REPO / name).read_text(encoding="utf-8"), r"manuscript_combined|S1_Text\.txt|S2_Text\.txt|reference_map")
            if got:
                text_readers[name] = got
    text_builders = sorted(x for x in text_readers if Path(x).name.startswith("build_"))
    w.append("   Scripts of tables/src/ and fields/src/ that name one of these files: %d (%s); of them builders: %d (%s); "
             "the others are the comparison scripts of earlier passes of part 4."
             % (len(text_readers), ", ".join(Path(x).name for x in sorted(text_readers)), len(text_builders),
                ", ".join(Path(x).name for x in text_builders)))
    rule = "=" * 72

    def sections(src):
        banners = [i for i in range(1, len(src) - 1) if src[i - 1] == rule and src[i + 1] == rule]
        return [(src[i], i + 1, (banners[k + 1] - 1) if k + 1 < len(banners) else len(src) - 1) for k, i in enumerate(banners)]

    def body(src, name):
        hit = [s for s in sections(src) if s[0].lower() == name]
        if len(hit) != 1:
            raise RuntimeError("the banner %r is not found once" % name)
        return [x for x in src[hit[0][1] + 1:hit[0][2]] if x.strip()]

    holds = [s for s in sections(new_ms) if any(s[1] <= k <= s[2] for k in lines_differ["manuscript_combined.txt"])]
    w.append("   The sections of the manuscript file, by its banner lines (a name between two lines of '='): %s. The "
             "line that differs lies in: %s."
             % ("; ".join("%s, lines %d to %d" % s for s in sections(new_ms)), ", ".join(s[0] for s in holds) or "none"))
    s13_lines = []
    for src in (old_ms, new_ms):
        title = [i for i, line in enumerate(src) if line.startswith("S13 Table. ")]
        if len(title) != 1:
            raise RuntimeError("the title of S13 Table is not found once")
        s13_lines.append((title[0] + 1, src[title[0]], src[title[0] + 1]))
    w.append("   build_S13.py takes the line that begins 'S13 Table. ' and the line after it. Its lines:")
    w.extend(quote(s13, r'line\.startswith\("S13 Table\. "\)|caption_title, caption = '))
    s13_same = s13_lines[0] == s13_lines[1]
    w.append("      they are lines %d and %d of the manuscript file in both builds, and the same in both: %s."
             % (s13_lines[1][0], s13_lines[1][0] + 1, s13_same))
    decl = REV + "/fields/src/build_declarations.py"
    w.append("   build_declarations.py takes, in read_title_fields(), the lines of the title section and of the abstract "
             "section. Its lines:")
    w.extend("         %4d| %s" % (k, line.strip()) for k, line in
             lines_with((REPO / decl).read_text(encoding="utf-8"), r'title_lines = body\(|abstract = \[x for x in body\('))
    decl_same = body(old_ms, "title") == body(new_ms, "title") and body(old_ms, "abstract") == body(new_ms, "abstract")
    w.append("      the lines of the two sections that are not empty: %d and %d; the same in both builds: %s."
             % (len(body(new_ms, "title")), len(body(new_ms, "abstract")), decl_same))
    text_holds = (text_builders == sorted([s13, decl]) and s13_same and decl_same
                  and all(not v for n, v in lines_differ.items() if n != "manuscript_combined.txt")
                  and [s[0].lower() for s in holds] == ["supporting information"])
    w.append("   So the two builders that read the rebuilt text take lines that are the same in both builds: %s." % text_holds)
    w.append("")

    # ---- the result ---------------------------------------------------------------------------------------
    w.append("Result")
    shown = [
        ("the text of the supporting input file, as parsed, differs between the two issues in one entry, the legend of "
         "S2 Fig, and in no other", one_entry and len(texts) > 0),
        ("the %d builders of tables/ that read the file take the same values from both issues" % len(builders), builders_hold),
        ("no script of fields/ or of figures/ reads the file", not fields_or_figures),
        ("every other script found is the builder of the line map, a comparison script of an earlier pass or a script "
         "that wrote the report of an earlier pass", not unplaced),
        ("the two builders of tables/ and fields/ that read the rebuilt text take lines that are the same in both builds",
         text_holds),
    ]
    w.extend("   %s: %s." % row for row in shown)
    all_hold = all(v for _, v in shown)
    w.append("   RESULT: %s" % ("no table and no field file has to be built again for the sixth issue." if all_hold
                                else "NOT every one of these holds."))
    OUT.write_text("\n".join(w) + "\n", encoding="utf-8")
    print("\n".join(w))
    print("wrote %s (%d lines)" % (OUT.relative_to(REPO), len(w)))
    return 0 if all_hold else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except P.InputError as error:
        print("the check did not run: InputError: %s" % error)
        sys.exit(2)
    except Exception as error:                  # a part of this script could not be made
        print("the check did not run: %s: %s" % (type(error).__name__, error))
        sys.exit(2)
