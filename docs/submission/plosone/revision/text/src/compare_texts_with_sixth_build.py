#!/usr/bin/env python3
"""
compare_texts_with_sixth_build.py -- the three revised texts of the closing step of brief 11 against those of the
sixth build (closing step of brief 11, Step 2, items 3 and 4; stop point 2).

Paper PONE-D-26-42571, major revision, 2026-12-17. It changes no text. It reads the three revised text files and
reference_map.csv as they stand and as the commit SIXTH_BUILD holds them (read from the repository with git show),
the records of the two apply scripts (apply_main_text.entries.json, apply_supporting_text.entries.json) and the
two input files, each as it stands and as that commit holds it. It writes
docs/submission/plosone/revision/text/sixth_build_comparison.txt.

What it shows, and what it checks against the result that the brief of the closing step expects (Step 2, item 4):

  1. reference_map.csv is byte-identical to the sixth build, with the md5 that the brief gives.
  2. Each of the three texts has the lines, the bytes and the md5 that the brief gives, and as many lines as it
     has in the sixth build. Compared line by line with the sixth build, the lines that differ are those of
     EXPECTED_DIFFER and no other.
  3. Each line that differs stands in the revised lines of exactly one entry of the record of its apply script.
  4. The changes of each line that differs. The line of the sixth build and the line as it stands are cut into
     pieces (a number, a word, a run of blanks, or one other character); a run of pieces that differ is a change,
     and two runs that only blanks part are one change. What a change brings in must stand in the lines of the
     entry in the input file as it stands. What it takes out must stand in the lines of the entry in the input
     file of the sixth build or, where the entry quotes the text that it replaces, in the input file as it stands.
  5. The entries of the two input files that differ between the issue of the sixth build and the issue that
     stands. An entry is the lines of its input file from its heading to the next heading of the same or of a
     higher level. The entries that differ must be the entries of part 3, and no other.
  6. The lines that differ against the entries that the input files say differ. Every entry of part 3 must be
     named by an item of the list of its input file (LIST_NAME_SUPPORTING in the head of the supporting file,
     the section LIST_NAME_MAIN of the main file), and every item must name exactly one entry, which has a line
     that differs. How an item names an entry is said at entries_named.
  7. For each line that differs: its words (split at blanks) in the sixth build and now, and how many words of the
     sixth build are gone and how many are new (difflib.SequenceMatcher on the words). And the lines of the two
     input files that differ between the two issues and belong to no entry, each with the heading under which it
     stands. Both are reported, not checked.

The unified diff of each of the three texts against the sixth build is appended to the record.

The only constants are the commit of the sixth build, the expected result that the brief gives, and the names of
the two lists. No string of manuscript text is typed here: what a line reads is read from the two builds and from
the input files. Exit status 0 when every check passes; 1 otherwise (stop point 2 of the closing step: nothing is
copied into the repository, and the step reports).

Made for the closing step of brief 11 from compare_texts_with_fifth_build.py, the script of the closing step of
the fifth pass of brief 10A, which stays as it is: the same code, with the sixth build (commit d161de0) in the
place of the fifth and the expected result of this step as its constants. What differs from that script:
  a. All three texts change. Each is compared line by line and held against the lines, the bytes and the md5 of
     the brief; reference_map.csv alone must be byte-identical.
  b. Both input files are reissued, so the list of changed entries is read from both, as the script of the fourth
     build read them.
  c. The items of the seventh issue of the supporting file name a place in a text (a section, a line) and not the
     first words of a heading. entries_named finds the entry from that place; an item of the main file names its
     entry by the first words of the heading, as before.
  d. Part 3 of that script, the one character that differs on a line, gives way to part 4 above: here a line
     changes by whole words and numbers, and each change is held against the lines of its entry.
  e. Part 5 above is new: the two issues of each input file are compared entry by entry.

In an export of the repository (git archive, unpacked), which holds no history, the script is run with the
environment variable GIT_DIR set to the .git folder of the repository; nothing else differs, and the record that
it writes there is the record that it writes in the repository.

Usage:  .venv/bin/python -I -B docs/submission/plosone/revision/text/src/compare_texts_with_sixth_build.py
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
OUT = TEXT / "sixth_build_comparison.txt"
SIXTH_BUILD = "d161de0"
# Step 2, item 4, of the brief of the closing step
TEXTS = ("manuscript_combined.txt", "S1_Text.txt", "S2_Text.txt")
EXPECTED_LINES = {"manuscript_combined.txt": 409, "S1_Text.txt": 148, "S2_Text.txt": 17}
EXPECTED_BYTES = {"manuscript_combined.txt": 125611, "S1_Text.txt": 60527, "S2_Text.txt": 6841}
EXPECTED_MD5 = {"manuscript_combined.txt": "499a9d7352069b313420019ba55901f2",
                "S1_Text.txt": "074caa73451929b6e89b0f37e477bced",
                "S2_Text.txt": "d8a51bb95fa6e32db07305990a19ccc8",
                "reference_map.csv": "ecf2b7b1349efff0d2083473c627c715"}
EXPECTED_DIFFER = {"manuscript_combined.txt": (188, 352), "S1_Text.txt": (100, 106, 124, 132), "S2_Text.txt": (13,)}
IDENTICAL = ("reference_map.csv",)
INPUTS = ("MAIN_TEXT_PROPOSED.md", "SUPPORTING_TEXT_PROPOSED.md")
LIST_NAME_MAIN = "Changed since the fifth issue"
LIST_NAME_SUPPORTING = "Changed since the sixth issue"
SHOW_GONE_UP_TO = 12        # words: the words of the sixth build that are gone are quoted when they are this few
# a number with its sign, its decimals and its per cent sign; a word; a run of blanks; or one other character
PIECE = re.compile(r"[+\u2212-]?\d+(?:[.,]\d+)*%?|\w+|\s+|.", re.S)
# the place that an item of the supporting file names: a text or a caption, and then where in it
PLACE = re.compile(r"^(S\d+ Text|S\d+ Table|S\d+ Fig)(?:, (.+))?$")

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    return bool(ok)


def at_sixth_build(path):
    done = subprocess.run(["git", "show", "%s:%s" % (SIXTH_BUILD, Path(path).relative_to(REPO).as_posix())],
                          capture_output=True, cwd=str(REPO))
    if done.returncode != 0:
        sys.exit("compare_texts_with_sixth_build: cannot read %s at %s" % (path, SIXTH_BUILD))
    return done.stdout


def md5(data):
    return hashlib.md5(data).hexdigest()


def lines_of(data):
    """The lines of a text file that ends with a newline, numbered from 1."""
    lines = data.decode("utf-8").split("\n")
    if lines[-1] != "":
        sys.exit("compare_texts_with_sixth_build: a text file does not end with a newline")
    return [None] + lines[:-1]


def list_items(path, main_file):
    """The entries that an input file says differ from the issue before: for each item of its list, the words
    before the first colon and the whole text of the item. In the main input file the list is a section of the
    name LIST_NAME_MAIN; in the supporting input file it stands in the head, under a line of the name
    LIST_NAME_SUPPORTING that ends with a colon."""
    lines = P.read_text_lines(path)
    head = "## " + LIST_NAME_MAIN if main_file else LIST_NAME_SUPPORTING + ":"
    starts = [k for k, line in enumerate(lines) if line == head]
    if len(starts) != 1:
        sys.exit("compare_texts_with_sixth_build: %s does not hold the line %r exactly once" % (path.name, head))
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
        sys.exit("compare_texts_with_sixth_build: the list of %s is not numbered from 1 without a gap" % path.name)
    return items


def begins(heading, name):
    """A heading begins with a name: the name, and then the end of the heading or a character that is neither a
    letter nor a digit (a blank, a colon, a comma)."""
    return heading.startswith(name) and not heading[len(name):len(name) + 1].isalnum()


def entries_named(name, entries):
    """The entries that an item names by the words before its first colon.

    An item of the main file gives the first words of the heading of its entry (M166), as the items of the
    earlier issues did. An item of the seventh issue of the supporting file gives a place: a text (S1 Text,
    S2 Text) and then a section by its number, a line of the submitted file, or both; or a caption by its name
    (S1 Table) and then its line in the submitted manuscript. The entry so named is, for a text, the entry of
    that text whose heading gives the same section (it begins "Section N" or "N.") and the same line ("line N",
    with a small or a capital letter), as far as the item gives them; for a caption, the entry of the captions
    whose heading begins with the name and gives the same line."""
    place = PLACE.match(name)
    if not place:
        return [e for e in entries if begins(e["heading"], name)]
    what, where = place.group(1), place.group(2) or ""
    section = re.search(r"\bsection (\d+)(?!\d)", where)
    line = re.search(r"\bline (\d+)(?!\d)", where)
    if what.endswith(" Text"):
        if not (section or line):
            return []
        pool = [e for e in entries if e.get("file") == what.replace(" ", "_") + ".txt"]
    else:
        pool = [e for e in entries if "file" not in e and begins(e["heading"], what)]
    hits = []
    for e in pool:
        if section and not re.match(r"(?:Section )?%s(?!\d)" % section.group(1), e["heading"]):
            continue
        if line and not re.search(r"\bline %s(?!\d)" % line.group(1), e["heading"], re.IGNORECASE):
            continue
        hits.append(e)
    return hits


def input_of(entry):
    """The input file that holds an entry (the captions part of the supporting file is named with a note)."""
    return entry["source"].split(" ")[0]


def entry_span(lines, entry):
    """The lines of an input file that are one entry, as a range of indices from 0: from its heading to the line
    before the next heading of the same or of a higher level."""
    first = entry["input_line"] - 1
    head = lines[first]
    level = len(head) - len(head.lstrip("#"))
    if not level or head.lstrip("#").strip() != entry["heading"]:
        sys.exit("compare_texts_with_sixth_build: line %d of %s is not the heading of entry %s"
                 % (entry["input_line"], input_of(entry), entry["key"]))
    last = first + 1
    while last < len(lines):
        marks = len(lines[last]) - len(lines[last].lstrip("#"))
        if 0 < marks <= level and lines[last][marks:marks + 1] == " ":
            break
        last += 1
    return range(first, last)


def changes_of(x, y):
    """The changes between two readings of a line: for each, what is taken out and what is brought in."""
    a, b = PIECE.findall(x), PIECE.findall(y)
    runs = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        if runs and all(piece.isspace() for piece in a[runs[-1][1]:i1]):
            runs[-1][1], runs[-1][3] = i2, j2       # only blanks part this run from the one before
        else:
            runs.append([i1, i2, j1, j2])
    return [("".join(a[i1:i2]).strip(), "".join(b[j1:j2]).strip()) for i1, i2, j1, j2 in runs]


def main():
    out = ["sixth_build_comparison.txt",
           "Engineer brief 11, closing step, Step 2, items 3 and 4. Written by "
           "docs/submission/plosone/revision/text/src/compare_texts_with_sixth_build.py.",
           "The sixth build is commit %s; its files are read from the repository." % SIXTH_BUILD, ""]

    # ---- 1. the file that must not change
    for name in IDENTICAL:
        old, new = at_sixth_build(TEXT / name), (TEXT / name).read_bytes()
        check("%s is byte-identical to the sixth build" % name, old == new,
              "md5 %s; %d lines" % (md5(new), len(lines_of(new)) - 1))
        check("%s has the md5 that the brief gives" % name, md5(new) == EXPECTED_MD5[name],
              "md5 %s; the brief: %s" % (md5(new), EXPECTED_MD5[name]))

    # ---- the records of the apply scripts and the input files, in the two issues
    records, records_before = {}, {}
    for record in ("apply_main_text.entries.json", "apply_supporting_text.entries.json"):
        records[record] = json.loads((TEXT / record).read_text(encoding="utf-8"))
        records_before[record] = json.loads(at_sixth_build(TEXT / record).decode("utf-8"))
    main_record, supp_record = records["apply_main_text.entries.json"], records["apply_supporting_text.entries.json"]
    all_entries = main_record["entries"] + supp_record["entries"]
    before_entries = records_before["apply_main_text.entries.json"]["entries"] + \
        records_before["apply_supporting_text.entries.json"]["entries"]

    def where_of(e):
        return e.get("file", "manuscript_combined.txt")

    key_of = {id(e): (where_of(e), e["key"]) for e in all_entries + before_entries}
    entry_before = {key_of[id(e)]: e for e in before_entries}
    entry_now = {key_of[id(e)]: e for e in all_entries}
    check("the records of the apply scripts hold the same entries, by key, as in the sixth build",
          set(entry_before) == set(entry_now) and len(entry_now) == len(all_entries),
          "%d entries now, %d in the sixth build" % (len(entry_now), len(entry_before)))
    input_now = {name: P.read_text_lines(REV / "inputs" / name) for name in INPUTS}
    input_before = {}
    for name in INPUTS:
        lines = at_sixth_build(REV / "inputs" / name).decode("utf-8").split("\n")
        input_before[name] = lines[:-1] if lines and lines[-1] == "" else lines

    def body(entry, issue):
        lines = issue[input_of(entry)]
        return "\n".join(lines[k] for k in entry_span(lines, entry))

    # ---- 2, 3 and 4. the three texts
    entries_of = {"manuscript_combined.txt": main_record["entries"],
                  "S1_Text.txt": [e for e in supp_record["entries"] if e["file"] == "S1_Text.txt"],
                  "S2_Text.txt": [e for e in supp_record["entries"] if e["file"] == "S2_Text.txt"]}
    found_entries = {}      # (text, key of an entry) -> the lines that differ in it
    diffs = []
    for name in TEXTS:
        old_bytes, new_bytes = at_sixth_build(TEXT / name), (TEXT / name).read_bytes()
        old, new = lines_of(old_bytes), lines_of(new_bytes)
        n_old, n_new = len(old) - 1, len(new) - 1
        out.append("%s: %d lines and %d bytes in the sixth build (md5 %s), %d lines and %d bytes now (md5 %s)."
                   % (name, n_old, len(old_bytes), md5(old_bytes), n_new, len(new_bytes), md5(new_bytes)))
        check("%s has the %d lines that the brief expects, as the sixth build has" % (name, EXPECTED_LINES[name]),
              n_new == EXPECTED_LINES[name] and n_old == n_new, "%d lines now, %d in the sixth build" % (n_new, n_old))
        check("%s has the %d bytes that the brief expects" % (name, EXPECTED_BYTES[name]),
              len(new_bytes) == EXPECTED_BYTES[name], "%d bytes now, %d in the sixth build" % (len(new_bytes), len(old_bytes)))
        check("%s has the md5 that the brief expects" % name, md5(new_bytes) == EXPECTED_MD5[name],
              "md5 %s; expected %s" % (md5(new_bytes), EXPECTED_MD5[name]))
        differ = [n for n in range(1, min(n_old, n_new) + 1) if old[n] != new[n]] + \
            list(range(min(n_old, n_new) + 1, max(n_old, n_new) + 1))
        expected = list(EXPECTED_DIFFER[name])
        check("%s: the lines that differ from the sixth build are the %d that the brief names, and no other"
              % (name, len(expected)), differ == expected,
              "lines that differ: %s" % ", ".join(str(n) for n in differ) if differ == expected else
              "lines that differ: %s; expected: %s; not expected: %s; expected and equal: %s"
              % (differ, expected, sorted(set(differ) - set(expected)), sorted(set(expected) - set(differ))))
        by_line = {}
        for e in entries_of[name]:
            for n in e.get("revised_lines", []):
                by_line.setdefault(n, []).append(e)
        out.append("THE LINES OF %s THAT DIFFER: %d (%s)" % (name, len(differ), ", ".join(str(n) for n in differ)))
        out.append("  line: words in the sixth build -> words now; words of the sixth build that are gone, words that "
                   "are new | the entry of the input file that gives the line")
        one_entry = True
        not_in_entry = []
        n_changes = 0
        for n in differ:
            x, y = (old[n] if n <= n_old else ""), (new[n] if n <= n_new else "")
            a, b = x.split(" "), y.split(" ")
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
                out.append("            the words of the sixth build that are gone: %s" % " ".join(gone))
                out.append("            the words that are new: %s" % " ".join(new_words))
            # the changes of the line, each held against the lines of its entry in the input file
            for k, (taken_out, brought_in) in enumerate(changes_of(x, y), 1):
                n_changes += 1
                stands_now = bool(here) and all(brought_in in body(e, input_now) for e in here)
                stood = bool(here) and all(taken_out in body(entry_before[key_of[id(e)]], input_before)
                                           or taken_out in body(e, input_now) for e in here
                                           if key_of[id(e)] in entry_before)
                out.append("            change %d: %s -> %s; in the lines of the entry: what is brought in %s, "
                           "what is taken out %s" % (k, '"%s"' % taken_out if taken_out else "nothing",
                                                     '"%s"' % brought_in if brought_in else "nothing",
                                                     ("stands" if stands_now else "DOES NOT STAND") if brought_in else "is nothing",
                                                     ("stands" if stood else "DOES NOT STAND") if taken_out else "is nothing"))
                if not (stands_now and stood):
                    not_in_entry.append("line %d, change %d" % (n, k))
        check("%s: each line that differs stands in the revised lines of exactly one entry of the apply record" % name,
              one_entry, "%d line%s, %d entr%s" % (len(differ), "" if len(differ) == 1 else "s",
                                                    len([k for k in found_entries if k[0] == name]),
                                                    "y" if len([k for k in found_entries if k[0] == name]) == 1 else "ies"))
        check("%s: what each change of a line brings in and takes out stands in the lines of its entry in the input "
              "file" % name, bool(n_changes) and not not_in_entry,
              "%d change%s on %d line%s" % (n_changes, "" if n_changes == 1 else "s", len(differ),
                                            "" if len(differ) == 1 else "s")
              if not not_in_entry else "not in the entry: %s" % "; ".join(not_in_entry))
        out.append("")
        diffs.append((name, old, new))

    # ---- 5. the entries of the input files that differ between the two issues
    out.append("THE ENTRIES OF THE INPUT FILES THAT DIFFER BETWEEN THE ISSUE OF THE SIXTH BUILD AND THE ISSUE THAT STANDS")
    differing = {}
    for e in all_entries:
        key = key_of[id(e)]
        if key in entry_before and body(e, input_now) != body(entry_before[key], input_before):
            differing[key] = e
    for name in INPUTS:
        mine = [(key, e) for key, e in differing.items() if input_of(e) == name]
        out.append("  %s: %d of its %d entries" % (name, len(mine), len([e for e in all_entries if input_of(e) == name])))
        for key, e in mine:
            before = entry_before[key]
            out.append("    %s of %s: line %d of the input file (line %d in the sixth build); %d line%s (%d in the sixth "
                       "build); %s%s" % (e["key"], key[0], e["input_line"], before["input_line"],
                                         len(entry_span(input_now[name], e)),
                                         "" if len(entry_span(input_now[name], e)) == 1 else "s",
                                         len(entry_span(input_before[name], before)), e["heading"][:90],
                                         "" if e["heading"] == before["heading"]
                                         else " (the heading in the sixth build: %s)" % before["heading"][:90]))
    check("the entries of the input files that differ between the two issues are the entries with a line that "
          "differs, and no other", set(differing) == set(found_entries) and bool(differing),
          "; ".join("%s: %s" % (name, ", ".join(e["key"] for key, e in differing.items() if input_of(e) == name) or "none")
                    for name in INPUTS) if set(differing) == set(found_entries) else
          "differ in the input and have no line that differs: %s; have a line that differs and do not differ in the "
          "input: %s" % (sorted(set(differing) - set(found_entries)) or "none",
                         sorted(set(found_entries) - set(differing)) or "none"))
    # the lines of the input files that differ and belong to no entry (reported)
    for name in INPUTS:
        inside = set()
        for e in all_entries:
            if input_of(e) == name:
                inside.update(entry_span(input_now[name], e))
        outside = []
        codes = difflib.SequenceMatcher(None, input_before[name], input_now[name], autojunk=False).get_opcodes()
        for tag, i1, i2, j1, j2 in codes:
            if tag == "equal" or any(k in inside for k in range(j1, max(j2, j1 + 1))):
                continue
            above = [line for line in input_now[name][:j1 + 1] if line.startswith("#")]
            outside.append("lines %d to %d (%d to %d in the sixth build), under: %s"
                           % (j1 + 1, j2, i1 + 1, i2, above[-1][:70] if above else "the head of the file"))
        out.append("  %s: lines that differ and belong to no entry: %s" % (name, "; ".join(outside) or "none"))
    out.append("")

    # ---- 6. the entries with a line that differs against the lists of the two input files
    main_items = list_items(REV / "inputs" / "MAIN_TEXT_PROPOSED.md", True)
    supp_items = list_items(REV / "inputs" / "SUPPORTING_TEXT_PROPOSED.md", False)
    main_entries = [e for e in main_record["entries"] if e["source"] == "MAIN_TEXT_PROPOSED.md"]
    supp_entries = [e for e in main_record["entries"] if e["source"] != "MAIN_TEXT_PROPOSED.md"] + supp_record["entries"]
    named, not_one, silent = set(), [], []
    out.append("THE ENTRIES THAT THE INPUT FILES SAY DIFFER FROM THE ISSUE BEFORE")
    for label, list_name, items, pool in (("MAIN_TEXT_PROPOSED.md", LIST_NAME_MAIN, main_items, main_entries),
                                          ("SUPPORTING_TEXT_PROPOSED.md", LIST_NAME_SUPPORTING, supp_items, supp_entries)):
        out.append("  %s, '%s': %d item%s" % (label, list_name, len(items), "" if len(items) == 1 else "s"))
        for k, (name, text) in enumerate(items, 1):
            hits = entries_named(name, pool)
            if len(hits) != 1:
                not_one.append("%s item %d (%s): %s" % (label, k, name, " and ".join(e["key"] for e in hits) or "no entry"))
                out.append("    item %2d, %s: %s" % (k, name, "NO ENTRY IS NAMED BY THESE WORDS" if not hits else
                                                    "SEVERAL ENTRIES: %s" % ", ".join(e["key"] for e in hits)))
            with_lines = 0
            for e in hits:
                named.add(key_of[id(e)])
                lines = found_entries.get(key_of[id(e)], [])
                with_lines += bool(lines)
                out.append("    item %2d, %s: entry %s of %s (%s); its lines that differ: %s"
                           % (k, name, e["key"], where_of(e), e["heading"][:70], ", ".join(str(n) for n in lines) or "none"))
            if not with_lines:
                silent.append("%s item %d (%s)" % (label, k, name))
    check("every item of the two lists names exactly one entry", not not_one,
          "not one entry: %s" % "; ".join(not_one) if not_one else
          "%d item%s of the main file, %d of the supporting file; %d entries named"
          % (len(main_items), "" if len(main_items) == 1 else "s", len(supp_items), len(named)))
    check("every item of the two lists names an entry with a line that differs", not silent,
          "items whose entries have no line that differs: %s" % ("; ".join(silent) or "none"))
    check("every entry with a line that differs is named by an item of the list of its input file",
          set(found_entries) <= named and bool(found_entries),
          "%d entr%s with a line that differs; not named by an item: %s; named by an item and without a line that "
          "differs: %s" % (len(found_entries), "y" if len(found_entries) == 1 else "ies",
                          sorted(set(found_entries) - named) or "none",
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
        out.append("THE UNIFIED DIFF of %s, sixth build (-) against this build (+), no context lines" % name)
        out.extend(difflib.unified_diff(old[1:], new[1:], "%s at %s" % (name, SIXTH_BUILD), name, lineterm="", n=0))
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(x[:300] for x in out[3:cut]))
    print("wrote %s (%d lines)" % (OUT.relative_to(REPO), len(out)))
    return 1 if failed else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except P.InputError as error:
        sys.exit("ERROR: %s" % error)
