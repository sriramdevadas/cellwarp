#!/usr/bin/env python3
"""
compare_texts_with_second_build.py -- the three revised texts of the third pass of brief 10A against those of the
second build (third pass, Part 1, step 3; stop point 3).

Paper PONE-D-26-42571, major revision, 2026-11-22. It changes no text. It reads the three revised text files,
reference_map.csv and manuscript_structure.json as they stand and as the commit SECOND_BUILD holds them (read from
the repository with git show), and the main input file. It writes
docs/submission/plosone/revision/text/second_build_comparison.txt.

What it shows, and what it checks against the result that the brief expects:

  1. S1_Text.txt and S2_Text.txt are byte-identical to the second build.
  2. manuscript_combined.txt, before the reference list: the two builds have the same number of lines there, and
     the lines that differ are those of EXPECTED_WORDING and EXPECTED_CITATIONS (the line numbers that Part 1, step
     3, of the brief gives).
       - A line of EXPECTED_WORDING differs in the agreed words and in nothing else: one of the pairs "X" becomes
         "Y" that the section 'Changed since the second issue' of the main input file quotes, applied once to the
         line of the second build, gives the line of this build. The pairs are read from that section.
       - A line of EXPECTED_CITATIONS differs in citation brackets only: with the brackets taken out the two lines
         are equal. The brackets of both lines are listed, with the words before each bracket that is new.
  3. The reference list: an entry whose text is not in the list of the second build is new, and must be the text
     that the main input file gives for a tag that the reference map of this build has and that of the second
     build has not. Every other entry keeps its text; where its number changes, the two reference maps must say so.
  4. After the reference list: the lines are those of the second build, each further down by the number of lines
     that the list has grown.
  5. reference_map.csv: the rows that differ from the second build.

The unified diff of manuscript_combined.txt against the second build is appended to the record.

No string of manuscript text is typed here. Exit status 0 when every check passes; 1 otherwise (stop point 3 of
the brief: build nothing further from a file that fails).

Usage:  .venv/bin/python -I -B docs/submission/plosone/revision/text/src/compare_texts_with_second_build.py
"""

import csv
import difflib
import hashlib
import io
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
OUT = TEXT / "second_build_comparison.txt"
SECOND_BUILD = "1f498e2"
EXPECTED_WORDING = (35, 93, 95, 97, 128, 146)       # Part 1, step 3, of the third-pass brief
EXPECTED_CITATIONS = (176, 216, 234)

EN_DASH = chr(0x2013)
BRACKET = re.compile(r"\[(\d+(?:[,%s-]\d+)*)\]" % EN_DASH)
NUMBERED = re.compile(r"^(\d+)\. (.*)$")

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    return bool(ok)


def at_second_build(path):
    done = subprocess.run(["git", "show", "%s:%s" % (SECOND_BUILD, Path(path).relative_to(REPO))],
                          capture_output=True, cwd=str(REPO))
    if done.returncode != 0:
        sys.exit("compare_texts_with_second_build: cannot read %s at %s" % (path, SECOND_BUILD))
    return done.stdout


def md5(data):
    return hashlib.md5(data).hexdigest()


def reference_list(lines, structure):
    """(first line, last line) of the numbered entries between the banner of the references and the next banner."""
    banners = structure["banners"]
    at = [k for k, b in enumerate(banners) if b["submitted"] == "REFERENCES"]
    if len(at) != 1 or at[0] + 1 >= len(banners):
        sys.exit("compare_texts_with_second_build: the banner of the references was not found once")
    first_banner, next_banner = banners[at[0]]["line"], banners[at[0] + 1]["line"]
    numbered = [n for n in range(first_banner, next_banner) if NUMBERED.match(lines[n])]
    return numbered[0], numbered[-1]


def brackets_in_place(line):
    """The citation brackets of a line as (place, bracket, start): the place is where the bracket stands in the
    line with all brackets taken out, so that the same place in two lines that differ only in brackets is the same
    place in the sentence."""
    found, taken_out = [], 0
    for m in BRACKET.finditer(line):
        found.append((m.start() - taken_out, m.group(0), m.start()))
        taken_out += len(m.group(0))
    return found


def wording_pairs():
    """The pairs "X" becomes "Y" of the section 'Changed since the second issue' of the main input file."""
    lines = P.read_text_lines(REV / "inputs" / "MAIN_TEXT_PROPOSED.md")
    starts = [k for k, line in enumerate(lines) if line == "## Changed since the second issue"]
    if len(starts) != 1:
        sys.exit("compare_texts_with_second_build: the main input file has no section 'Changed since the second issue'")
    pairs = []
    for line in lines[starts[0] + 1:]:
        if line.startswith("## "):
            break
        item = re.match(r"^(\d+)\. ", line)
        if item:
            for old, new in re.findall(r'"([^"]+)" becomes "([^"]+)"', line):
                pairs.append((int(item.group(1)), old, new))
    return pairs


def main():
    out = ["second_build_comparison.txt",
           "Engineer brief 10A, third pass, Part 1, step 3. Written by "
           "docs/submission/plosone/revision/text/src/compare_texts_with_second_build.py.",
           "The second build is commit %s; its files are read from the repository." % SECOND_BUILD, ""]

    # ---- 1. the supporting texts
    for name in ("S1_Text.txt", "S2_Text.txt"):
        old, new = at_second_build(TEXT / name), (TEXT / name).read_bytes()
        check("%s is byte-identical to the second build" % name, old == new, "md5 %s; %d lines"
              % (md5(new), len(new.decode("utf-8").split("\n")) - 1))

    # ---- 2. the manuscript before the reference list
    old_bytes, new_bytes = at_second_build(TEXT / "manuscript_combined.txt"), (TEXT / "manuscript_combined.txt").read_bytes()
    old = [None] + old_bytes.decode("utf-8").split("\n")
    new = [None] + new_bytes.decode("utf-8").split("\n")
    n_old, n_new = len(old) - 2, len(new) - 2        # the files end with a newline
    old_first, old_last = reference_list(old, json.loads(at_second_build(TEXT / "manuscript_structure.json")))
    new_first, new_last = reference_list(new, json.loads((TEXT / "manuscript_structure.json").read_text(encoding="utf-8")))
    out.append("manuscript_combined.txt: %d lines in the second build (md5 %s), %d now (md5 %s)."
               % (n_old, md5(old_bytes), n_new, md5(new_bytes)))
    out.append("The reference list: lines %d to %d in the second build, %d to %d now." % (old_first, old_last, new_first, new_last))
    out.append("")
    check("the reference list begins on the same line in both builds", old_first == new_first, "line %d" % new_first)
    differ = [n for n in range(1, min(old_first, new_first)) if old[n] != new[n]]
    expected = sorted(EXPECTED_WORDING + EXPECTED_CITATIONS)
    check("before the reference list, the lines that differ are the nine that the brief names", differ == expected,
          "lines that differ: %s; expected: %s" % (differ, expected))

    pairs = wording_pairs()
    out.append("BEFORE THE REFERENCE LIST: %d lines differ (%s)" % (len(differ), ", ".join(str(n) for n in differ)))
    out.append("The pairs of the section 'Changed since the second issue' of the main input file: %s"
               % "; ".join('item %d, "%s" becomes "%s"' % p for p in pairs))
    for n in differ:
        fits = [p for p in pairs if old[n].count(p[1]) == 1 and old[n].replace(p[1], p[2]) == new[n]]
        bare_old, bare_new = BRACKET.sub("", old[n]), BRACKET.sub("", new[n])
        if n in EXPECTED_WORDING or fits:
            check("line %d differs in the agreed words and in nothing else" % n, len({(p[1], p[2]) for p in fits}) == 1,
                  "the pair of item %s applied once to the line of the second build gives the line of this build"
                  % " and ".join(str(p[0]) for p in fits) if fits else "no pair of the input file gives the new line")
            out.append("  line %d: %s" % (n, '"%s" becomes "%s" (item %s)' % (fits[0][1], fits[0][2],
                                                                          ", ".join(str(p[0]) for p in fits))
                                         if fits else "NO PAIR OF THE INPUT FILE EXPLAINS THE DIFFERENCE"))
        else:
            check("line %d differs in citation brackets only" % n, bare_old == bare_new,
                  "with the brackets taken out the two lines are equal" if bare_old == bare_new
                  else "the lines differ outside the brackets")
            old_b, new_b = brackets_in_place(old[n]), brackets_in_place(new[n])
            out.append("  line %d: brackets in the second build: %s" % (n, " ".join(b for _, b, _ in old_b)))
            out.append("  line %d: brackets now:                 %s" % (n, " ".join(b for _, b, _ in new_b)))
            was_at = {place: bracket for place, bracket, _ in old_b}
            if len(was_at) == len(old_b) and len({place for place, _, _ in new_b}) == len(new_b):
                for place, bracket, start in new_b:
                    if was_at.get(place) != bracket:
                        out.append("      ...%s%s   in the second build, at this place: %s"
                                   % (new[n][max(0, start - 44):start], bracket, was_at.get(place, "no citation")))
    out.append("")

    # ---- 3. the reference list
    def entries(lines, first, last):
        found = {}
        for n in range(first, last + 1):
            m = NUMBERED.match(lines[n])
            if m:
                found[int(m.group(1))] = m.group(2)
            elif lines[n] != "":
                sys.exit("compare_texts_with_second_build: line %d of a reference list is neither an entry nor empty" % n)
        return found
    old_refs, new_refs = entries(old, old_first, old_last), entries(new, new_first, new_last)
    old_by_text = {text: number for number, text in old_refs.items()}
    main = P.parse_main(REV / "inputs" / "MAIN_TEXT_PROPOSED.md")

    def rows(data):
        return list(csv.DictReader(io.StringIO(data.decode("utf-8"), newline="")))
    old_map, new_map = rows(at_second_build(TEXT / "reference_map.csv")), rows((TEXT / "reference_map.csv").read_bytes())
    old_map_by = {r["old_number"]: r for r in old_map}
    new_tags = [r for r in new_map if r["old_number"] not in old_map_by]
    tag_text = {int(r["new_number"]): main["references"]["add"][r["old_number"].replace("ref ", "")] for r in new_tags}
    new_entries = sorted(number for number, text in new_refs.items() if text not in old_by_text)
    moved = sorted((old_by_text[text], number) for number, text in new_refs.items()
                   if text in old_by_text and old_by_text[text] != number)
    gone = sorted(number for number, text in old_refs.items() if text not in new_refs.values())
    map_moves = sorted((int(old_map_by[r["old_number"]]["new_number"]), int(r["new_number"])) for r in new_map
                       if r["old_number"] in old_map_by and r["new_number"]
                       and old_map_by[r["old_number"]]["new_number"] != r["new_number"])
    check("the reference list: the entries that are new are the texts of the input file for the new tags",
          new_entries == sorted(tag_text) and all(new_refs[k] == tag_text[k] for k in new_entries),
          "new entries %s; new rows of the reference map: %s" % (new_entries, ", ".join(
              "%s as %s" % (r["old_number"], r["new_number"]) for r in new_tags)))
    check("the reference list: no entry of the second build is gone", not gone, "gone: %s" % gone if gone else "none gone")
    check("the reference list: an entry changes its number only as the two reference maps say", moved == map_moves,
          "by the two lists: %s; by the two maps: %s" % (moved, map_moves))
    check("the reference list is numbered 1 to %d without a gap" % len(new_refs),
          sorted(new_refs) == list(range(1, len(new_refs) + 1)), "%d entries (second build %d)" % (len(new_refs), len(old_refs)))
    out.append("THE REFERENCE LIST: %d entries in the second build, %d now" % (len(old_refs), len(new_refs)))
    for number in new_entries:
        out.append("  new entry %d: %s" % (number, new_refs[number][:110]))
    for was, now in moved:
        out.append("  entry %d of the second build is now %d: %s" % (was, now, new_refs[now][:90]))
    out.append("  every other entry has the number and the text it had: %s"
               % all(old_refs[k] == new_refs.get(k) for k in old_refs if k not in [m[0] for m in moved]
                     and k not in new_entries))
    out.append("")

    # ---- 4. after the reference list
    shift = new_last - old_last
    tail_old, tail_new = old[old_last + 1:], new[new_last + 1:]
    check("after the reference list the lines are those of the second build, %d lines further down" % shift,
          tail_old == tail_new and shift == n_new - n_old,
          "%d lines; the file has grown by %d lines" % (len(tail_new) - 1, n_new - n_old))
    out.append("AFTER THE REFERENCE LIST: %d lines (second build: lines %d to %d; now: %d to %d); equal line by line: %s"
               % (len(tail_new) - 1, old_last + 1, n_old, new_last + 1, n_new, tail_old == tail_new))
    out.append("")

    # ---- 5. the reference map
    out.append("reference_map.csv: %d rows in the second build, %d now; the rows that differ:" % (len(old_map), len(new_map)))
    for r in new_map:
        was = old_map_by.get(r["old_number"])
        if was is None:
            out.append("  new row: %s is %s, first cited on line %s (%s %s)"
                       % (r["old_number"], r["new_number"], r["first_citation_line"], r["first_author"], r["year"]))
        elif was != r:
            out.append("  old %s: %s in the second build, %s now (%s %s); first cited on line %s, as before: %s"
                       % (r["old_number"], was["new_number"], r["new_number"], r["first_author"], r["year"],
                          r["first_citation_line"], was["first_citation_line"] == r["first_citation_line"]))
    changed_rows = [r["old_number"] for r in new_map if old_map_by.get(r["old_number"]) != r]
    check("reference_map.csv: no row of the second build is missing", all(r["old_number"] in {x["old_number"] for x in new_map}
                                                                         for r in old_map), "%d rows changed or new" % len(changed_rows))
    out.append("")

    out.append("CHECKS")
    for name, ok, detail in results:
        out.append("  %s: %s%s" % ("pass" if ok else "FAIL", name, " (%s)" % detail if detail else ""))
    failed = [r for r in results if not r[1]]
    out.append("")
    out.append("%d checks, %d failed." % (len(results), len(failed)))
    out.append("")
    out.append("THE UNIFIED DIFF of manuscript_combined.txt, second build (-) against this build (+), no context lines")
    out.extend(difflib.unified_diff(old[1:], new[1:], "manuscript_combined.txt at %s" % SECOND_BUILD,
                                    "manuscript_combined.txt", lineterm="", n=0))
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
    cut = out.index("THE UNIFIED DIFF of manuscript_combined.txt, second build (-) against this build (+), no context lines")
    print("\n".join(x[:260] for x in out[3:cut]))
    print("wrote %s (%d lines)" % (OUT.relative_to(REPO), len(out)))
    return 1 if failed else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except P.InputError as error:
        sys.exit("ERROR: %s" % error)
