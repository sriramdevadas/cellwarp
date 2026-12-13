#!/usr/bin/env python3
"""
compare_texts_with_fourth_build.py -- the three revised texts of the fifth pass of brief 10A against those of the
fourth build (fifth pass, Part 1, steps 2 and 4; stop point 3).

Paper PONE-D-26-42571, major revision, 2026-12-13. It changes no text. It reads the three revised text files and
reference_map.csv as they stand and as the commit FOURTH_BUILD holds them (read from the repository with git show),
the records of the two apply scripts (apply_main_text.entries.json, apply_supporting_text.entries.json) and the two
input files. It writes docs/submission/plosone/revision/text/fourth_build_comparison.txt.

What it shows, and what it checks against the result that the brief expects (Part 1, step 2):

  1. S2_Text.txt and reference_map.csv are byte-identical to the fourth build.
  2. manuscript_combined.txt has EXPECTED_LINES lines, as the fourth build has, and the md5 of EXPECTED_MD5. Compared
     line by line with the fourth build, the lines that differ are those of EXPECTED_DIFFER and no other.
  3. S1_Text.txt: the same three checks with its own expected values.
  4. The lines that differ against the entries that the input files say differ. Each such line stands in the revised
     lines of exactly one entry of the record of the apply script. Every entry so found must be named by an item of
     the section "Changed since the fourth issue" of the main input file or of the list of the same name in the head
     of the supporting input file, and every item must name an entry with a line that differs. An item names an
     entry by the words before its first colon, with which the heading of the entry begins: after those words the
     heading ends or goes on with a character that is neither a letter nor a digit. Where two entries begin with
     the words of one item (two entries follow the same submitted line), both are listed.
  5. For each line that differs: its words (split at blanks) in the fourth build and now, how many words of the
     fourth build are gone and how many are new (difflib.SequenceMatcher on the words), and the words that are gone
     when they are few. This is reported, not checked.

The unified diffs of manuscript_combined.txt and of S1_Text.txt against the fourth build are appended to the record.

The only constants are the commit of the fourth build and the expected result that the brief gives. No string of
manuscript text is typed here. Exit status 0 when every check passes; 1 otherwise (stop point 3 of the brief: build
nothing further from a file that fails).

Made for the fifth pass from compare_texts_with_third_build.py, the script of the fourth pass, which stays as it
is: the same code, with the fourth build (commit c13e86f) in the place of the third, the two lists "Changed since
the fourth issue" in the place of those of the third issue, and the expected result of the fifth-pass brief (Part 1,
step 2) as its constants. One rule is wider than in that script (entry_named): the words of an item had to be
followed in the heading by a blank or a colon; here they may be followed by any character that is neither a letter
nor a digit, because the heading of the new section 22 of S1 Text goes on with a comma after the words of its item.

Usage:  .venv/bin/python -I -B docs/submission/plosone/revision/text/src/compare_texts_with_fourth_build.py
"""

import difflib
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import proposed_inputs as P     # noqa: E402  (same folder)

TEXT = HERE.parent
REV = TEXT.parent
REPO = REV.parents[3]
OUT = TEXT / "fourth_build_comparison.txt"
FOURTH_BUILD = "c13e86f"
# Part 1, step 2, of the fifth-pass brief
EXPECTED_LINES = {"manuscript_combined.txt": 409, "S1_Text.txt": 148}
EXPECTED_MD5 = {"manuscript_combined.txt": "7c7e5b4e91e95b582e9859c642e62216",
                "S1_Text.txt": "4b9bb5dc2df279e01ba32a94949afd0d"}
EXPECTED_DIFFER = {"manuscript_combined.txt": (52, 68, 70, 72, 76, 95, 114, 116, 126, 140, 162, 172, 180, 182,
                                               186, 216, 234, 337, 340, 346, 388),
                   "S1_Text.txt": (56, 58, 64, 104, 116, 120, 140, 144, 148)}
IDENTICAL = ("S2_Text.txt", "reference_map.csv")
LIST_NAME = "Changed since the fourth issue"
SHOW_GONE_UP_TO = 12        # words: the words of the fourth build that are gone are quoted when they are this few

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    return bool(ok)


def at_fourth_build(path):
    done = subprocess.run(["git", "show", "%s:%s" % (FOURTH_BUILD, Path(path).relative_to(REPO))],
                          capture_output=True, cwd=str(REPO))
    if done.returncode != 0:
        sys.exit("compare_texts_with_fourth_build: cannot read %s at %s" % (path, FOURTH_BUILD))
    return done.stdout


def md5(data):
    return hashlib.md5(data).hexdigest()


def lines_of(data):
    """The lines of a text file that ends with a newline, numbered from 1."""
    lines = data.decode("utf-8").split("\n")
    if lines[-1] != "":
        sys.exit("compare_texts_with_fourth_build: a text file does not end with a newline")
    return [None] + lines[:-1]


def list_items(path, main_file):
    """The names of the entries that an input file says differ from the fourth issue: for each item of its list,
    the words before the first colon. In the main input file the list is a section of that name; in the supporting
    input file it stands in the head, under a line of that name that ends with a colon."""
    lines = P.read_text_lines(path)
    head = "## " + LIST_NAME if main_file else LIST_NAME + ":"
    starts = [k for k, line in enumerate(lines) if line == head]
    if len(starts) != 1:
        sys.exit("compare_texts_with_fourth_build: %s does not hold the line %r exactly once" % (path.name, head))
    items, numbers = [], []
    for line in lines[starts[0] + 1:]:
        if line.startswith("#") or line == "---":
            break
        item = re.match(r"^(\d+)\. (.+?): ", line)
        if item:
            numbers.append(int(item.group(1)))
            items.append(item.group(2))
        elif items and line.strip():
            break                           # the paragraph after the list
    if numbers != list(range(1, len(numbers) + 1)):
        sys.exit("compare_texts_with_fourth_build: the list of %s is not numbered from 1 without a gap" % path.name)
    return items


def entry_named(name, entries):
    """The entries whose heading begins with the name an item gives: the name, and then the end of the heading or a
    character that is neither a letter nor a digit (a blank, a colon, a comma)."""
    return [e for e in entries if e["heading"].startswith(name)
            and not e["heading"][len(name):len(name) + 1].isalnum()]


def main():
    out = ["fourth_build_comparison.txt",
           "Engineer brief 10A, fifth pass, Part 1, steps 2 and 4. Written by "
           "docs/submission/plosone/revision/text/src/compare_texts_with_fourth_build.py.",
           "The fourth build is commit %s; its files are read from the repository." % FOURTH_BUILD, ""]

    # ---- 1. the two files that must not change
    for name in IDENTICAL:
        old, new = at_fourth_build(TEXT / name), (TEXT / name).read_bytes()
        check("%s is byte-identical to the fourth build" % name, old == new,
              "md5 %s; %d lines" % (md5(new), len(lines_of(new)) - 1))

    # ---- 2 and 3. the two files that change
    main_record = json.loads((TEXT / "apply_main_text.entries.json").read_text(encoding="utf-8"))
    supp_record = json.loads((TEXT / "apply_supporting_text.entries.json").read_text(encoding="utf-8"))
    entries_of = {"manuscript_combined.txt": main_record["entries"],
                  "S1_Text.txt": [e for e in supp_record["entries"] if e["file"] == "S1_Text.txt"]}
    found_entries = {}      # key of an entry -> the lines that differ in it
    diffs = []
    for name in ("manuscript_combined.txt", "S1_Text.txt"):
        old_bytes, new_bytes = at_fourth_build(TEXT / name), (TEXT / name).read_bytes()
        old, new = lines_of(old_bytes), lines_of(new_bytes)
        n_old, n_new = len(old) - 1, len(new) - 1
        out.append("%s: %d lines in the fourth build (md5 %s), %d now (md5 %s)."
                   % (name, n_old, md5(old_bytes), n_new, md5(new_bytes)))
        check("%s has the %d lines that the brief expects, as the fourth build has" % (name, EXPECTED_LINES[name]),
              n_new == EXPECTED_LINES[name] and n_old == n_new, "%d lines now, %d in the fourth build" % (n_new, n_old))
        check("%s has the md5 that the brief expects" % name, md5(new_bytes) == EXPECTED_MD5[name],
              "md5 %s; expected %s" % (md5(new_bytes), EXPECTED_MD5[name]))
        differ = [n for n in range(1, min(n_old, n_new) + 1) if old[n] != new[n]] + \
            list(range(min(n_old, n_new) + 1, max(n_old, n_new) + 1))
        expected = list(EXPECTED_DIFFER[name])
        check("%s: the lines that differ from the fourth build are the %d that the brief names, and no other"
              % (name, len(expected)), differ == expected,
              "lines that differ: %s" % ", ".join(str(n) for n in differ) if differ == expected else
              "lines that differ: %s; expected: %s; not expected: %s; expected and equal: %s"
              % (differ, expected, sorted(set(differ) - set(expected)), sorted(set(expected) - set(differ))))
        by_line = {}
        for e in entries_of[name]:
            for n in e.get("revised_lines", []):
                by_line.setdefault(n, []).append(e)
        out.append("THE LINES OF %s THAT DIFFER: %d (%s)" % (name, len(differ), ", ".join(str(n) for n in differ)))
        out.append("  line: words in the fourth build -> words now; words of the fourth build that are gone, words that "
                   "are new | the entry of the input file that gives the line")
        one_entry = True
        for n in differ:
            a = old[n].split(" ") if n <= n_old else []
            b = new[n].split(" ") if n <= n_new else []
            codes = difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
            gone = [w for tag, i1, i2, j1, j2 in codes if tag in ("delete", "replace") for w in a[i1:i2]]
            added = sum(j2 - j1 for tag, i1, i2, j1, j2 in codes if tag in ("insert", "replace"))
            here = by_line.get(n, [])
            one_entry = one_entry and len(here) == 1
            for e in here:
                found_entries.setdefault((name, e["key"]), []).append(n)
            out.append("  line %3d: %3d -> %3d; gone %3d, new %3d | %s" % (
                n, len(a), len(b), len(gone), added,
                "; ".join("%s (%s; line %d of %s): %s" % (e["key"], e["kind"], e["input_line"], e["source"],
                                                         e["heading"]) for e in here) or "NO ENTRY"))
            if gone and len(gone) <= SHOW_GONE_UP_TO:
                out.append("            the words of the fourth build that are gone: %s" % " ".join(gone))
        check("%s: each line that differs stands in the revised lines of exactly one entry of the apply record" % name,
              one_entry, "%d lines, %d entries" % (len(differ), len([k for k in found_entries if k[0] == name])))
        out.append("")
        diffs.append((name, old, new))

    # ---- 4. the entries so found against the two lists of the input files
    main_items = list_items(REV / "inputs" / "MAIN_TEXT_PROPOSED.md", True)
    supp_items = list_items(REV / "inputs" / "SUPPORTING_TEXT_PROPOSED.md", False)
    main_entries = [e for e in main_record["entries"] if e["source"] == "MAIN_TEXT_PROPOSED.md"]
    supp_entries = [e for e in main_record["entries"] if e["source"] != "MAIN_TEXT_PROPOSED.md"] + supp_record["entries"]
    named, unmatched, silent, several = set(), [], [], []
    out.append("THE ENTRIES THAT THE INPUT FILES SAY DIFFER FROM THE FOURTH ISSUE")
    for label, items, pool in (("MAIN_TEXT_PROPOSED.md", main_items, main_entries),
                               ("SUPPORTING_TEXT_PROPOSED.md", supp_items, supp_entries)):
        out.append("  %s, '%s': %d items" % (label, LIST_NAME, len(items)))
        for k, name in enumerate(items, 1):
            hits = entry_named(name, pool)
            if not hits:
                unmatched.append("%s item %d (%s)" % (label, k, name))
                out.append("    item %2d, %s: NO ENTRY BEGINS WITH THESE WORDS" % (k, name))
                continue
            if len(hits) > 1:
                several.append("%s item %d (%s): %s" % (label, k, name, " and ".join(e["key"] for e in hits)))
            with_lines = 0
            for e in hits:
                where = "manuscript_combined.txt" if "file" not in e else e["file"]
                named.add((where, e["key"]))
                lines = found_entries.get((where, e["key"]), [])
                with_lines += bool(lines)
                out.append("    item %2d, %s: entry %s of %s (%s); its lines that differ: %s"
                           % (k, name, e["key"], where, e["heading"][:70], ", ".join(str(n) for n in lines) or "none"))
            if not with_lines:
                silent.append("%s item %d (%s)" % (label, k, name))
    check("every item of the two lists names an entry by the words with which its heading begins", not unmatched,
          "items without an entry: %s" % "; ".join(unmatched) if unmatched else
          "%d and %d items; items whose words begin two entries: %s"
          % (len(main_items), len(supp_items), "; ".join(several) or "none"))
    check("every item of the two lists names an entry with a line that differs", not silent,
          "items whose entries have no line that differs: %s" % ("; ".join(silent) or "none"))
    check("every entry with a line that differs is named by an item of the two lists", set(found_entries) <= named,
          "%d entries with a line that differs; not named by an item: %s; named by an item and without a line that "
          "differs: %s" % (len(found_entries), sorted(set(found_entries) - named) or "none",
                          ", ".join("%s of %s" % (key, where) for where, key in sorted(named - set(found_entries)))
                          or "none"))
    out.append("")

    out.append("CHECKS")
    for name, ok, detail in results:
        out.append("  %s: %s%s" % ("pass" if ok else "FAIL", name, " (%s)" % detail if detail else ""))
    failed = [r for r in results if not r[1]]
    out.append("")
    out.append("%d checks, %d failed." % (len(results), len(failed)))
    cut = len(out)
    for name, old, new in diffs:
        out.append("")
        out.append("THE UNIFIED DIFF of %s, fourth build (-) against this build (+), no context lines" % name)
        out.extend(difflib.unified_diff(old[1:], new[1:], "%s at %s" % (name, FOURTH_BUILD), name, lineterm="", n=0))
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(x[:300] for x in out[3:cut]))
    print("wrote %s (%d lines)" % (OUT.relative_to(REPO), len(out)))
    return 1 if failed else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except P.InputError as error:
        sys.exit("ERROR: %s" % error)
