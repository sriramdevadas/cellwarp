#!/usr/bin/env python3
"""
compare_texts_with_fifth_build.py -- the three revised texts of the closing step of the fifth pass of brief 10A
against those of the fifth build (closing step, Step 3, items 2 and 3; stop point 4).

Paper PONE-D-26-42571, major revision, 2026-12-13. It changes no text. It reads the three revised text files and
reference_map.csv as they stand and as the commit FIFTH_BUILD holds them (read from the repository with git show),
the records of the two apply scripts (apply_main_text.entries.json, apply_supporting_text.entries.json) and the
supporting input file. It writes docs/submission/plosone/revision/text/fifth_build_comparison.txt.

What it shows, and what it checks against the result that the brief of the closing step expects (Step 3, item 2):

  1. S1_Text.txt, S2_Text.txt and reference_map.csv are byte-identical to the fifth build, each with the md5 that
     the brief gives.
  2. manuscript_combined.txt has EXPECTED_LINES lines, as the fifth build has, and the md5 of EXPECTED_MD5. Compared
     line by line with the fifth build, the lines that differ are those of EXPECTED_DIFFER and no other.
  3. On each line that differs, the characters that differ: the two lines have the same length and differ at
     EXPECTED_CHARACTERS places. The number in which the place stands (the digits and full stops around it) is
     reported as it reads in the fifth build and as it reads now; both readings must stand in the item of the list
     of the input file that names the entry.
  4. The lines that differ against the entries that the input file says differ. Each such line stands in the revised
     lines of exactly one entry of the record of the apply script. Every entry so found must be named by an item of
     the list "Changed since the fifth issue" in the head of the supporting input file, and every item must name an
     entry with a line that differs. An item names an entry by the words before its first colon, with which the
     heading of the entry begins: after those words the heading ends or goes on with a character that is neither a
     letter nor a digit.
  5. For each line that differs: its words (split at blanks) in the fifth build and now, how many words of the
     fifth build are gone and how many are new (difflib.SequenceMatcher on the words), and the words that are gone
     when they are few. This is reported, not checked.

The unified diff of manuscript_combined.txt against the fifth build is appended to the record.

The only constants are the commit of the fifth build and the expected result that the brief gives. No string of
manuscript text is typed here: the two readings of the number are read from the two builds. Exit status 0 when
every check passes; 1 otherwise (stop point 4 of the closing step: keep the texts of the fifth build and report).

Made for the closing step from compare_texts_with_fourth_build.py, the script of the fifth pass, which stays as it
is: the same code, with the fifth build (commit fff6f32) in the place of the fourth and the expected result of the
closing step as its constants. What differs from that script:
  a. S1_Text.txt is expected to be byte-identical, with S2_Text.txt and reference_map.csv, and each of the three
     is also held against the md5 that the brief gives.
  b. The main input file is not reissued, and its section "Changed since the fourth issue" still describes the
     fifth issue. The list of changed entries is therefore read from the supporting input file alone, from the
     list "Changed since the fifth issue" in its head.
  c. Part 3 above, the characters that differ on a line, is new: the brief expects one character.

Usage:  .venv/bin/python -I -B docs/submission/plosone/revision/text/src/compare_texts_with_fifth_build.py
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
OUT = TEXT / "fifth_build_comparison.txt"
FIFTH_BUILD = "fff6f32"
# Step 3, item 2, of the brief of the closing step
EXPECTED_LINES = {"manuscript_combined.txt": 409}
EXPECTED_MD5 = {"manuscript_combined.txt": "ee8684e72ff9a921ac9267548789e913",
                "S1_Text.txt": "4b9bb5dc2df279e01ba32a94949afd0d",
                "S2_Text.txt": "9d5da1fe9b2ac8e74d5548990ac3ae83",
                "reference_map.csv": "ecf2b7b1349efff0d2083473c627c715"}
EXPECTED_DIFFER = {"manuscript_combined.txt": (340,)}
EXPECTED_CHARACTERS = 1     # on a line that differs, the number of characters that differ
IDENTICAL = ("S1_Text.txt", "S2_Text.txt", "reference_map.csv")
LIST_NAME = "Changed since the fifth issue"
SHOW_GONE_UP_TO = 12        # words: the words of the fifth build that are gone are quoted when they are this few

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    return bool(ok)


def at_fifth_build(path):
    done = subprocess.run(["git", "show", "%s:%s" % (FIFTH_BUILD, Path(path).relative_to(REPO))],
                          capture_output=True, cwd=str(REPO))
    if done.returncode != 0:
        sys.exit("compare_texts_with_fifth_build: cannot read %s at %s" % (path, FIFTH_BUILD))
    return done.stdout


def md5(data):
    return hashlib.md5(data).hexdigest()


def lines_of(data):
    """The lines of a text file that ends with a newline, numbered from 1."""
    lines = data.decode("utf-8").split("\n")
    if lines[-1] != "":
        sys.exit("compare_texts_with_fifth_build: a text file does not end with a newline")
    return [None] + lines[:-1]


def list_items(path):
    """The entries that the supporting input file says differ from the fifth issue: for each item of the list in
    its head, under a line of that name that ends with a colon, the words before the first colon and the whole
    text of the item."""
    lines = P.read_text_lines(path)
    head = LIST_NAME + ":"
    starts = [k for k, line in enumerate(lines) if line == head]
    if len(starts) != 1:
        sys.exit("compare_texts_with_fifth_build: %s does not hold the line %r exactly once" % (path.name, head))
    items, numbers = [], []
    for line in lines[starts[0] + 1:]:
        if line.startswith("#") or line == "---":
            break
        item = re.match(r"^(\d+)\. (.+?): ", line)
        if item:
            numbers.append(int(item.group(1)))
            items.append((item.group(2), line))
        elif items and line.strip():
            break                           # the paragraph after the list
    if numbers != list(range(1, len(numbers) + 1)):
        sys.exit("compare_texts_with_fifth_build: the list of %s is not numbered from 1 without a gap" % path.name)
    return items


def entry_named(name, entries):
    """The entries whose heading begins with the name an item gives: the name, and then the end of the heading or a
    character that is neither a letter nor a digit (a blank, a colon, a comma)."""
    return [e for e in entries if e["heading"].startswith(name)
            and not e["heading"][len(name):len(name) + 1].isalnum()]


def number_around(line, place):
    """The run of digits and full stops of a line that holds a place (counted from 0)."""
    start, end = place, place + 1
    while start > 0 and (line[start - 1].isdigit() or line[start - 1] == "."):
        start -= 1
    while end < len(line) and (line[end].isdigit() or line[end] == "."):
        end += 1
    return line[start:end].rstrip(".")


def main():
    out = ["fifth_build_comparison.txt",
           "Engineer brief 10A, fifth pass, closing step, Step 3, items 2 and 3. Written by "
           "docs/submission/plosone/revision/text/src/compare_texts_with_fifth_build.py.",
           "The fifth build is commit %s; its files are read from the repository." % FIFTH_BUILD, ""]

    # ---- 1. the three files that must not change
    for name in IDENTICAL:
        old, new = at_fifth_build(TEXT / name), (TEXT / name).read_bytes()
        check("%s is byte-identical to the fifth build" % name, old == new,
              "md5 %s; %d lines" % (md5(new), len(lines_of(new)) - 1))
        check("%s has the md5 that the brief gives" % name, md5(new) == EXPECTED_MD5[name],
              "md5 %s; the brief: %s" % (md5(new), EXPECTED_MD5[name]))

    # ---- 2 and 3. the file that changes
    main_record = json.loads((TEXT / "apply_main_text.entries.json").read_text(encoding="utf-8"))
    supp_record = json.loads((TEXT / "apply_supporting_text.entries.json").read_text(encoding="utf-8"))
    entries_of = {"manuscript_combined.txt": main_record["entries"]}
    found_entries = {}      # key of an entry -> the lines that differ in it
    readings = {}           # key of an entry -> the readings of the numbers that differ, (before, now)
    diffs = []
    for name in ("manuscript_combined.txt",):
        old_bytes, new_bytes = at_fifth_build(TEXT / name), (TEXT / name).read_bytes()
        old, new = lines_of(old_bytes), lines_of(new_bytes)
        n_old, n_new = len(old) - 1, len(new) - 1
        out.append("%s: %d lines in the fifth build (md5 %s), %d now (md5 %s)."
                   % (name, n_old, md5(old_bytes), n_new, md5(new_bytes)))
        check("%s has the %d lines that the brief expects, as the fifth build has" % (name, EXPECTED_LINES[name]),
              n_new == EXPECTED_LINES[name] and n_old == n_new, "%d lines now, %d in the fifth build" % (n_new, n_old))
        check("%s has the md5 that the brief expects" % name, md5(new_bytes) == EXPECTED_MD5[name],
              "md5 %s; expected %s" % (md5(new_bytes), EXPECTED_MD5[name]))
        differ = [n for n in range(1, min(n_old, n_new) + 1) if old[n] != new[n]] + \
            list(range(min(n_old, n_new) + 1, max(n_old, n_new) + 1))
        expected = list(EXPECTED_DIFFER[name])
        check("%s: the lines that differ from the fifth build are the %d that the brief names, and no other"
              % (name, len(expected)), differ == expected,
              "lines that differ: %s" % ", ".join(str(n) for n in differ) if differ == expected else
              "lines that differ: %s; expected: %s; not expected: %s; expected and equal: %s"
              % (differ, expected, sorted(set(differ) - set(expected)), sorted(set(expected) - set(differ))))
        by_line = {}
        for e in entries_of[name]:
            for n in e.get("revised_lines", []):
                by_line.setdefault(n, []).append(e)
        out.append("THE LINES OF %s THAT DIFFER: %d (%s)" % (name, len(differ), ", ".join(str(n) for n in differ)))
        out.append("  line: words in the fifth build -> words now; words of the fifth build that are gone, words that "
                   "are new | the entry of the input file that gives the line")
        one_entry = True
        characters = True
        for n in differ:
            a = old[n].split(" ") if n <= n_old else []
            b = new[n].split(" ") if n <= n_new else []
            codes = difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
            gone = [w for tag, i1, i2, j1, j2 in codes if tag in ("delete", "replace") for w in a[i1:i2]]
            new_words = [w for tag, i1, i2, j1, j2 in codes if tag in ("insert", "replace") for w in b[j1:j2]]
            here = by_line.get(n, [])
            one_entry = one_entry and len(here) == 1
            for e in here:
                found_entries.setdefault((name, e["key"]), []).append(n)
            out.append("  line %3d: %3d -> %3d; gone %3d, new %3d | %s" % (
                n, len(a), len(b), len(gone), len(new_words),
                "; ".join("%s (%s; line %d of %s): %s" % (e["key"], e["kind"], e["input_line"], e["source"],
                                                         e["heading"]) for e in here) or "NO ENTRY"))
            if gone and len(gone) <= SHOW_GONE_UP_TO:
                out.append("            the words of the fifth build that are gone: %s" % " ".join(gone))
                out.append("            the words that are new: %s" % " ".join(new_words))
            # the characters of the line that differ
            x, y = (old[n] if n <= n_old else ""), (new[n] if n <= n_new else "")
            places = [k for k in range(min(len(x), len(y))) if x[k] != y[k]]
            same_length = len(x) == len(y)
            characters = characters and same_length and len(places) == EXPECTED_CHARACTERS
            out.append("            characters of the line: %d in the fifth build, %d now; places at which the two lines "
                       "differ: %d%s" % (len(x), len(y), len(places) + abs(len(x) - len(y)),
                                         "".join(" (character %d: %r in the fifth build, %r now)" % (k + 1, x[k], y[k])
                                                 for k in places[:8])))
            for k in places[:8]:
                before, now = number_around(x, k), number_around(y, k)
                out.append("            the number in which character %d stands: %s in the fifth build, %s now; the word "
                           "that holds it, from blank to blank: %s in the fifth build, %s now"
                           % (k + 1, before, now, x[x.rfind(" ", 0, k) + 1:].split(" ")[0],
                              y[y.rfind(" ", 0, k) + 1:].split(" ")[0]))
                for e in here:
                    readings.setdefault((name, e["key"]), []).append((before, now))
        check("%s: each line that differs stands in the revised lines of exactly one entry of the apply record" % name,
              one_entry, "%d lines, %d entries" % (len(differ), len([k for k in found_entries if k[0] == name])))
        check("%s: each line that differs has the length that it had and differs in %d character, as the brief expects"
              % (name, EXPECTED_CHARACTERS), characters and bool(differ),
              "; ".join("%s: %s read %s" % (key, " and ".join(sorted({r[0] for r in rs})),
                                           " and ".join(sorted({r[1] for r in rs})))
                        for (_, key), rs in sorted(readings.items())) or "no reading")
        out.append("")
        diffs.append((name, old, new))

    # ---- 4. the entries so found against the list of the supporting input file
    supp_items = list_items(REV / "inputs" / "SUPPORTING_TEXT_PROPOSED.md")
    supp_entries = [e for e in main_record["entries"] if e["source"] != "MAIN_TEXT_PROPOSED.md"] + supp_record["entries"]
    named, unmatched, silent, several, unread = set(), [], [], [], []
    out.append("THE ENTRIES THAT THE INPUT FILE SAYS DIFFER FROM THE FIFTH ISSUE")
    for label, items, pool in (("SUPPORTING_TEXT_PROPOSED.md", supp_items, supp_entries),):
        out.append("  %s, '%s': %d item%s" % (label, LIST_NAME, len(items), "" if len(items) == 1 else "s"))
        for k, (name, text) in enumerate(items, 1):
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
                for before, now in readings.get((where, e["key"]), []):
                    both = before in text and now in text and before != now
                    out.append("             the item gives both readings of the number, %s and %s: %s" % (before, now, both))
                    if not both:
                        unread.append("%s item %d: %s and %s" % (label, k, before, now))
            if not with_lines:
                silent.append("%s item %d (%s)" % (label, k, name))
    check("every item of the list names an entry by the words with which its heading begins", not unmatched,
          "items without an entry: %s" % "; ".join(unmatched) if unmatched else
          "%d item%s; items whose words begin two entries: %s"
          % (len(supp_items), "" if len(supp_items) == 1 else "s", "; ".join(several) or "none"))
    check("every item of the list names an entry with a line that differs", not silent,
          "items whose entries have no line that differs: %s" % ("; ".join(silent) or "none"))
    check("every entry with a line that differs is named by an item of the list", set(found_entries) <= named,
          "%d entr%s with a line that differs; not named by an item: %s; named by an item and without a line that "
          "differs: %s" % (len(found_entries), "y" if len(found_entries) == 1 else "ies",
                          sorted(set(found_entries) - named) or "none",
                          ", ".join("%s of %s" % (key, where) for where, key in sorted(named - set(found_entries)))
                          or "none"))
    check("the item of the list gives both readings of each number that differs, the one of the fifth build and the "
          "one that stands now", bool(readings) and not unread and set(readings) <= named,
          "; ".join("%s: %s" % (key, ", ".join("%s became %s" % r for r in rs)) for (_, key), rs in sorted(readings.items()))
          if not unread else "not given: %s" % "; ".join(unread))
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
        out.append("THE UNIFIED DIFF of %s, fifth build (-) against this build (+), no context lines" % name)
        out.extend(difflib.unified_diff(old[1:], new[1:], "%s at %s" % (name, FIFTH_BUILD), name, lineterm="", n=0))
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(x[:300] for x in out[3:cut]))
    print("wrote %s (%d lines)" % (OUT.relative_to(REPO), len(out)))
    return 1 if failed else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except P.InputError as error:
        sys.exit("ERROR: %s" % error)
