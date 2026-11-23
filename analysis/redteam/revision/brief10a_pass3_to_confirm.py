#!/usr/bin/env python3
"""
brief10a_pass3_to_confirm.py -- the points to confirm of the third pass of brief 10A, checked against the record.

Paper PONE-D-26-42571, major revision, 2026-11-22. Writes analysis/redteam/revision/TO_CONFIRM_brief10a_pass3.md, in
the form of the two earlier files and with the same three verdicts (holds, does not hold, cannot tell):

  one row for each of the 4 points at the end of the third issue of MAIN_TEXT_PROPOSED.md;
  and the three items of Part 6 of the third-pass brief:
    1. S13 Table, footnote item 8: the values of Status that it names for an entry added in revision, against the
       Status column of the 155 entries;
    2. S13 Table, the notes of T209 to T213, each against the row of item 3 of TO_CONFIRM_brief10a_pass2.md;
    3. places seen while building that read wrong and are not in an input file (reported, not fixed).

The 14 points of the supporting file were confirmed in the second build and are not confirmed again, as the brief
says. No analysis is run. Every value is read from a text or a table of this build, from the second build (read from
the repository, commit SECOND_BUILD) or from a file of the record. The wording of a point, the string it says stands
nowhere, the pairs of old and new words, the names and numbers of the references and the values of Status are read
from the two input files; none is typed here. Two words are searched for in the notes of item 2, "stored values"
and "converted": they are the words of the finding of the second pass, with which each note is compared.

One verdict for each row. A point with several parts holds only if every part holds; it does not hold if any part
does not hold; otherwise, if any part cannot be told, it cannot be told. The notes give the parts.

Reads the outputs of two scripts that must be run first: brief10a_pass3_stale_checklist.py and
brief10a_pass3_number_trace.py.

Usage:  .venv/bin/python -I -B analysis/redteam/revision/brief10a_pass3_to_confirm.py
"""

import csv
import hashlib
import io
import json
import re
import subprocess
import sys
from pathlib import Path

import openpyxl

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PLOS = REPO / "docs/submission/plosone"
REV = PLOS / "revision"
TEXT, TABLES, INPUTS, FIELDS = REV / "text", REV / "tables", REV / "inputs", REV / "fields"
OUT = HERE / "TO_CONFIRM_brief10a_pass3.md"
SECOND_BUILD = "1f498e2"
sys.path.insert(0, str(TEXT / "src"))
import proposed_inputs  # noqa: E402

HOLDS, NOT, CANNOT = "holds", "does not hold", "cannot tell"
EN_DASH, EM_DASH = chr(0x2013), chr(0x2014)
BRACKET = re.compile(r"\[(\d+(?:[,%s-]\d+)*)\]" % EN_DASH)
NUMBERED = re.compile(r"^(\d+)\. (.*)$")
ROWS_2 = ("T209", "T210", "T211", "T212", "T213")       # the rows of item 2 of Part 6 of the brief


def lines_of_text(text):
    return [None] + text.split("\n")


def at_second_build(path, binary=False):
    done = subprocess.run(["git", "show", "%s:%s" % (SECOND_BUILD, Path(path).relative_to(REPO))],
                          capture_output=True, cwd=str(REPO))
    if done.returncode != 0:
        raise RuntimeError("cannot read %s at %s" % (path, SECOND_BUILD))
    return done.stdout if binary else done.stdout.decode("utf-8")


def rows_of(path):
    with Path(path).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def rows_of_text(text):
    return list(csv.DictReader(io.StringIO(text, newline="")))


def combine(parts):
    verdicts = [v for v, _ in parts]
    if all(v == HOLDS for v in verdicts):
        return HOLDS
    return NOT if any(v == NOT for v in verdicts) else CANNOT


def part_lines(parts):
    return ["%s: %s" % (verdict, text) for verdict, text in parts]


class Lines(list):
    def __str__(self):
        return ", ".join(str(n) for n in self) if self else "not found"

    __repr__ = __str__


REV_MS = lines_of_text((TEXT / "manuscript_combined.txt").read_text(encoding="utf-8"))
OLD_MS = lines_of_text(at_second_build(TEXT / "manuscript_combined.txt"))
REV_S1 = lines_of_text((TEXT / "S1_Text.txt").read_text(encoding="utf-8"))
REV_S2 = lines_of_text((TEXT / "S2_Text.txt").read_text(encoding="utf-8"))
MAIN_LOG = json.loads((TEXT / "apply_main_text.entries.json").read_text(encoding="utf-8"))
STRUCTURE = json.loads((TEXT / "manuscript_structure.json").read_text(encoding="utf-8"))
OLD_STRUCTURE = json.loads(at_second_build(TEXT / "manuscript_structure.json"))
MAIN = proposed_inputs.parse_main(INPUTS / "MAIN_TEXT_PROPOSED.md")
SUPP = proposed_inputs.parse_supporting(INPUTS / "SUPPORTING_TEXT_PROPOSED.md")
REFMAP = rows_of(TEXT / "reference_map.csv")
OLD_REFMAP = rows_of_text(at_second_build(TEXT / "reference_map.csv"))


def revised_of(submitted_line):
    for entry in MAIN_LOG["entries"]:
        if entry["kind"] not in ("after", "new_captions") and submitted_line in entry.get("submitted_lines", []):
            return entry["revised_lines"]
    return [MAIN_LOG["submitted_to_revised_line"][str(submitted_line)]]


def changed_since_the_second_issue():
    """The numbered items of the section 'Changed since the second issue' of the main input file: (n, the M line
    it names or None, the pairs "X" becomes "Y" it quotes, its text)."""
    lines = proposed_inputs.read_text_lines(INPUTS / "MAIN_TEXT_PROPOSED.md")
    start = lines.index("## Changed since the second issue")
    items = []
    for line in lines[start + 1:]:
        if line.startswith("## "):
            break
        found = re.match(r"^(\d+)\. (.*)$", line)
        if found:
            m = re.match(r"M(\d+)\b", found.group(2))
            items.append((int(found.group(1)), int(m.group(1)) if m else None,
                          re.findall(r'"([^"]+)" becomes "([^"]+)"', found.group(2)), found.group(2)))
    return items


def reference_list(lines, structure):
    banners = structure["banners"]
    at = [k for k, b in enumerate(banners) if b["submitted"] == "REFERENCES"][0]
    numbered = [n for n in range(banners[at]["line"], banners[at + 1]["line"]) if NUMBERED.match(lines[n])]
    return numbered[0], numbered[-1]


def cited_numbers(text):
    numbers = []
    for found in BRACKET.finditer(text):
        for part in found.group(1).split(","):
            bounds = re.split("[%s-]" % EN_DASH, part)
            numbers += list(range(int(bounds[0]), int(bounds[-1]) + 1))
    return numbers


def wording_places():
    """The places of the wording point: (item, M line, revised lines, old words, new words). An item that quotes no
    pair and says that it reads as the heading takes the pair of the item that names the heading."""
    items = changed_since_the_second_issue()
    heading_pairs = [pairs for _, _, pairs, text in items if pairs and "heading" in text.split(":")[0]]
    places = []
    for n, m_line, pairs, text in items:
        if m_line is None:
            continue
        if not pairs and "as the heading" in text and heading_pairs:
            pairs = heading_pairs[0]
        if pairs:
            places.append((n, m_line, revised_of(m_line), pairs[0][0], pairs[0][1]))
    return places


# ====================================================================================== the points of the main file
def main_1(point):
    strings = re.findall(r'the string "([^"]+)" stands nowhere', point)
    if len(strings) != 1:
        raise RuntimeError("the point does not name one string")
    string = strings[0]
    counts = [(name, sum(line.count(string) for line in lines[1:]))
              for name, lines in (("the revised manuscript", REV_MS), ("S1 Text", REV_S1), ("S2 Text", REV_S2))]
    places = wording_places()
    said = re.search(r"The (\w+) places named", point)
    words = proposed_inputs.NUMBER_WORDS
    parts = [(HOLDS if all(n == 0 for _, n in counts) else NOT,
              "the string %r stands %s" % (string, "; ".join("%d times in %s" % (n, name) for name, n in counts)))]
    reads = []
    for n, m_line, revised, old, new in places:
        text = " ".join(REV_MS[k] for k in revised)
        ok = text.count(new) == 1 and text.count(old) == 0
        reads.append((ok, "item %d, M%d, revised line %s: %s" % (n, m_line, Lines(revised), '"%s"' % new if ok else
                                                               "DOES NOT READ AS GIVEN (%r)" % new)))
    n_said = words.get(said.group(1)) if said else None
    parts.append((HOLDS if reads and all(ok for ok, _ in reads) and len(reads) == n_said else NOT,
                  "the %d places named under 'Changed since the second issue' (the point says %s) read as given there: %s"
                  % (len(reads), said.group(1) if said else "?", "; ".join(text for _, text in reads))))
    return combine(parts), "revision/text/manuscript_combined.txt, S1_Text.txt, S2_Text.txt; inputs/MAIN_TEXT_PROPOSED.md, " \
        "section 'Changed since the second issue'", \
        "the string stands 0 times in the three files; %d of %d places read as given" \
        % (sum(ok for ok, _ in reads), len(reads)) if combine(parts) == HOLDS else "see the notes", part_lines(parts)


def main_2(point):
    first, last = reference_list(REV_MS, STRUCTURE)
    entries = {int(m.group(1)): m.group(2) for m in (NUMBERED.match(REV_MS[n]) for n in range(first, last + 1)) if m}
    n_said = int(re.search(r"the list has (\d+) entries", point).group(1))
    order = []
    for n in range(1, len(REV_MS)):
        if first <= n <= last:
            continue
        for number in cited_numbers(REV_MS[n]):
            if number not in order:
                order.append(number)
    by_old = {r["old_number"]: r for r in REFMAP}
    tags = re.findall(r"`\[ref ([A-Z])\]` is (\d+)", point)
    named = re.findall(r"([A-Z][a-z]+) and [A-Z][a-z]+ is (\d+)", point) + re.findall(r"([A-Z][a-z]+) et al\. is (\d+)", point)
    old_by = {r["old_number"]: r for r in OLD_REFMAP}
    differ = sorted(r["old_number"] for r in REFMAP if r["old_number"] in old_by and old_by[r["old_number"]]["new_number"] != r["new_number"])
    new_rows = sorted(r["old_number"] for r in REFMAP if r["old_number"] not in old_by)
    expected_differ = sorted(r["old_number"] for r in REFMAP if r["new_number"] in {number for _, number in named})
    cited = sorted(set(order))
    parts = [
        (HOLDS if sorted(entries) == list(range(1, n_said + 1)) else NOT,
         "the list has %d entries, numbered 1 to %d (lines %d to %d)" % (len(entries), max(entries), first, last)),
        (HOLDS if order == list(range(1, len(order) + 1)) and len(order) == len(entries) else NOT,
         "the order of first citation in the revised text, the list left out, is 1 to %d without a gap: %s"
         % (len(order), order == list(range(1, len(order) + 1)))),
        (HOLDS if tags and all(by_old.get("ref " + t, {}).get("new_number") == number for t, number in tags) else NOT,
         "the reference map: %s" % "; ".join("ref %s is %s (first cited on line %s)"
                                             % (t, by_old["ref " + t]["new_number"], by_old["ref " + t]["first_citation_line"])
                                             for t, _ in tags)),
        (HOLDS if named and all(entries.get(int(number), "").startswith(name) for name, number in named) else NOT,
         "the entries that the point names: %s" % "; ".join("%s begins %r" % (number, " ".join(entries[int(number)].split()[:4]))
                                                           for _, number in named)),
        (HOLDS if differ == expected_differ and sorted(new_rows) == sorted("ref " + t for t, _ in tags) else NOT,
         "against the reference map of the second build: rows whose new number differs: %s; new rows: %s; every "
         "other row of the %d has the number it had"
         % ("; ".join("old %s, %s to %s" % (k, old_by[k]["new_number"], by_old[k]["new_number"]) for k in differ),
            ", ".join(new_rows), len(old_by))),
        (HOLDS if cited == list(range(1, n_said + 1)) else NOT,
         "numbers cited in brackets, the list left out: %d distinct, the smallest %d and the largest %d; every "
         "number from 1 to %d is among them: %s" % (len(cited), min(cited), max(cited), n_said,
                                                    cited == list(range(1, n_said + 1)))),
    ]
    return combine(parts), "revision/text/manuscript_combined.txt (the list and every bracket); revision/text/reference_map.csv, " \
        "against the map at %s" % SECOND_BUILD, \
        "%d entries; ref %s; %s; cited 1 to %d" % (len(entries), ", ref ".join("%s is %s" % t for t in tags),
                                                  ", ".join("%s is %s" % t for t in named), max(cited)), part_lines(parts)


def main_3(point):
    old_first, old_last = reference_list(OLD_MS, OLD_STRUCTURE)
    new_first, new_last = reference_list(REV_MS, STRUCTURE)
    differ = [n for n in range(1, min(old_first, new_first)) if OLD_MS[n] != REV_MS[n]]
    places = wording_places()
    six = sorted({k for _, _, revised, _, _ in places for k in revised})
    by_words = [n for n in differ if any(OLD_MS[n].count(old) == 1 and OLD_MS[n].replace(old, new) == REV_MS[n]
                                         for _, _, _, old, new in places)]
    by_brackets = [n for n in differ if n not in by_words and BRACKET.sub("", OLD_MS[n]) == BRACKET.sub("", REV_MS[n])]
    sentence = revised_of([m for _, m, pairs, text in changed_since_the_second_issue() if m is not None and not pairs
                           and "as the heading" not in text][0])
    by_old = {r["old_number"]: r for r in OLD_REFMAP}
    renumbered = {int(by_old[r["old_number"]]["new_number"]): int(r["new_number"]) for r in REFMAP
                  if r["old_number"] in by_old and r["new_number"] and by_old[r["old_number"]]["new_number"] != r["new_number"]}
    new_numbers = {int(r["new_number"]) for r in REFMAP if r["old_number"] not in by_old}

    def brackets_explained(n):
        """Outside the sentence of the new citations, a line differs only in brackets that take a new number."""
        was, now = [m.group(0) for m in BRACKET.finditer(OLD_MS[n])], [m.group(0) for m in BRACKET.finditer(REV_MS[n])]
        return len(was) == len(now) and all(a == b or cited_numbers(b) == [renumbered.get(x, x) for x in cited_numbers(a)]
                                            for a, b in zip(was, now))
    other = [n for n in by_brackets if n not in sentence]
    old_refs = {m.group(2): int(m.group(1)) for m in (NUMBERED.match(OLD_MS[n]) for n in range(old_first, old_last + 1)) if m}
    new_refs = {m.group(2): int(m.group(1)) for m in (NUMBERED.match(REV_MS[n]) for n in range(new_first, new_last + 1)) if m}
    list_ok = all(new_refs.get(text) == renumbered.get(number, number) for text, number in old_refs.items()) \
        and sorted(number for text, number in new_refs.items() if text not in old_refs) == sorted(new_numbers)
    tail_same = OLD_MS[old_last + 1:] == REV_MS[new_last + 1:]
    parts = [
        (HOLDS if sorted(by_words + by_brackets) == differ else NOT,
         "before the reference list the two builds have the same lines but %d: %s" % (len(differ), Lines(differ))),
        (HOLDS if sorted(by_words) == six else NOT,
         "%d of them differ in the agreed words and in nothing else (one pair of the input file, applied once to the "
         "line of the second build, gives the line of this build): lines %s; the six places stand on lines %s"
         % (len(by_words), Lines(by_words), Lines(six))),
        (HOLDS if sentence and all(n in by_brackets for n in sentence) else NOT,
         "the sentence at M154 is on line %s; with its citation brackets taken out it is the line of the second build, "
         "word for word: %s" % (Lines(sentence), all(n in by_brackets for n in sentence))),
        (HOLDS if all(brackets_explained(n) for n in other) else NOT,
         "the other lines that differ, %s, differ only in brackets that take a new number (%s)"
         % (Lines(other), "; ".join("%d becomes %d" % kv for kv in sorted(renumbered.items())))),
        (HOLDS if list_ok else NOT,
         "the reference list: every entry of the second build stands with its text, with its number or with the new "
         "number the map gives it; the entries that are new are %s" % Lines(sorted(new_numbers))),
        (HOLDS if tail_same else NOT,
         "after the reference list the %d lines are those of the second build, each %d lines further down"
         % (len(REV_MS) - new_last - 2, new_last - old_last)),
    ]
    return combine(parts), "revision/text/manuscript_combined.txt, against the file at %s, line by line; " \
        "revision/text/second_build_comparison.txt" % SECOND_BUILD, \
        "%d lines differ before the list: %d in the agreed words, %d in brackets only; the list; nothing after it" \
        % (len(differ), len(by_words), len(by_brackets)), part_lines(parts)


def main_4(point):
    said = int(re.search(r"still (\d+) words", point).group(1))
    title, short, abstract = STRUCTURE["title_page"]["title"], STRUCTURE["title_page"]["short_title"], STRUCTURE["abstract_line"]
    old = (OLD_STRUCTURE["title_page"]["title"], OLD_STRUCTURE["title_page"]["short_title"], OLD_STRUCTURE["abstract_line"])
    same = [REV_MS[a] == OLD_MS[b] for a, b in zip((title, short, abstract), old)]
    words = len(REV_MS[abstract].split())
    fields_abstract = [len(x.split()) for x in (FIELDS / "ABSTRACT.txt").read_text(encoding="utf-8").split("\n") if len(x.split()) > 50]
    parts = [(HOLDS if words == said else NOT, "the abstract (line %d) has %d words; the point says %d" % (abstract, words, said)),
             (HOLDS if all(same) else NOT,
              "title (line %d), short title (line %d) and abstract are those of the second build, character for "
              "character: %s" % (title, short, all(same))),
             (HOLDS if fields_abstract == [words] else NOT,
              "fields/ABSTRACT.txt holds the same abstract by its count of words (%s), and the file is byte-identical "
              "to that of the second build: %s"
              % (fields_abstract, (FIELDS / "ABSTRACT.txt").read_bytes() == at_second_build(FIELDS / "ABSTRACT.txt", binary=True)))]
    return combine(parts), "revision/text/manuscript_combined.txt, lines %d, %d and %d, against the same lines at %s" \
        % (title, short, abstract, SECOND_BUILD), "abstract %d words; title %d characters; short title line %d " \
        "characters; each equal to the second build: %s" % (words, len(REV_MS[title]), len(REV_MS[short]), all(same)), \
        part_lines(parts)


# =========================================================================================== the items of the brief
def s13_sheet():
    sheet = openpyxl.load_workbook(TABLES / "S13_Table.xlsx")["S13 Table"]
    header = [str(c.value).replace("\n", " ") for c in sheet[1]]
    col = {name: i for i, name in enumerate(header)}
    return col, list(sheet.iter_rows(min_row=2, values_only=True))


def item_1():
    item = SUPP["s13_footnote"][7]
    if not item.startswith("8. "):
        raise RuntimeError("the eighth item of the footnote is not numbered 8")
    sentence = [s for s in re.split(r"(?<=\.) (?=[A-Z])", item) if "an entry added in revision" in s][0]
    quoted = re.findall(r'"([^"]+)"', sentence)
    names_dash = "a dash" in sentence
    named_rows = sorted(re.findall(r"T\d+", sentence))
    col, rows = s13_sheet()
    added = [row for row in rows if row[col["Status in revision"]] == "new"]
    held = {}
    for row in added:
        held[row[col["Status"]]] = held.get(row[col["Status"]], 0) + 1
    expected = set(quoted) | ({EM_DASH} if names_dash else set())
    in_part = sorted(row[col["ID"]] for row in added if row[col["Status"]] in quoted[1:])
    parts = [
        (HOLDS if set(held) == expected else NOT,
         "item 8 names for an entry added in revision: %s%s; the Status column holds for the %d entries: %s"
         % (", ".join('"%s"' % v for v in quoted), " and a dash" if names_dash else "", len(added),
            "; ".join("%s %d" % (k, v) for k, v in sorted(held.items())))),
        (HOLDS if in_part == named_rows and len(quoted) == 2 else NOT,
         "the second value it names, \"%s\", stands for %s; the item names %s"
         % (quoted[1] if len(quoted) > 1 else "?", " and ".join(in_part) or "no row", " and ".join(named_rows) or "no row")),
        (HOLDS if not any(not row[col[c]] for row in rows for c in ("Status", "Figure/Table")) else NOT,
         "no cell of Status or Figure/Table is empty in the %d rows of the table" % len(rows)),
    ]
    return combine(parts), "tables/S13_Table.xlsx, sheet 'S13 Table', columns Status and Status in revision; " \
        "inputs/SUPPORTING_TEXT_PROPOSED.md, footnote item 8", \
        "%d entries added in revision: %s" % (len(added), "; ".join("%s %d" % (k, v) for k, v in sorted(held.items()))), \
        part_lines(parts) + ["the sentence of item 8: %s" % sentence]


def second_pass_findings():
    """The rows of item 3 of TO_CONFIRM_brief10a_pass2.md: {row: (verdict, the value cell)}."""
    lines = (HERE / "TO_CONFIRM_brief10a_pass2.md").read_text(encoding="utf-8").split("\n")
    start = [k for k, x in enumerate(lines) if x.startswith("## Item 3 of the brief")][0]
    found = {}
    for x in lines[start + 1:]:
        if x.startswith("## "):
            break
        m = re.match(r"^\| \d+ \| (T\d+): .* \| \*\*(.+?)\*\* \| .* \| (.*) \|$", x)
        if m:
            found[m.group(1)] = (m.group(2), m.group(3))
    return found


def item_2(number):
    verdict_then, value_then = second_pass_findings()[number]
    basis_then = "both" if "both:" in value_then else "converted" if "converted" in value_then else "stored"
    col, rows = s13_sheet()
    note = [row[col["Note"]] for row in rows if row[col["ID"]] == number][0]
    stored, converted = "stored values" in note, "converted" in note
    basis_now = "both" if stored and converted else "converted" if converted else "stored" if stored else "neither"
    words = {"both": "the stored values of the matrix as distributed and values converted from them",
             "converted": "values converted from the matrix as distributed",
             "stored": "the stored values of the matrix as distributed", "neither": "neither named"}
    second = rows_of_text(at_second_build(TABLES / "src/s13_public_text.csv"))
    note_then = [r["note"] for r in second if r["number"] == number][0]
    head = 0
    while head < min(len(note), len(note_then)) and note[head] == note_then[head]:
        head += 1
    tail = 0
    while tail < min(len(note), len(note_then)) - head and note[-1 - tail] == note_then[-1 - tail]:
        tail += 1
    parts = [(HOLDS if verdict_then == HOLDS else CANNOT,
              "item 3 of TO_CONFIRM_brief10a_pass2.md, row %s: %s; found there: %s" % (number, verdict_then, value_then)),
             (HOLDS if basis_now == basis_then else NOT,
              "the note now names %s; the finding of the second pass was %s" % (words[basis_now], words[basis_then])),
             (HOLDS if 0 < head and 0 < tail else CANNOT,
              "against the note of the second build the note differs in one place: %r became %r; the %d characters "
              "before it and the %d after it are the same"
              % (note_then[head:len(note_then) - tail], note[head:len(note) - tail], head, tail))]
    return combine(parts), "tables/S13_Table.xlsx, Note of %s; TO_CONFIRM_brief10a_pass2.md, item 3, row %s" % (number, number), \
        words[basis_now], part_lines(parts) + ["the note now in S13 Table: %s" % note]


def old_wording_search():
    """Where the string that point 1 of the main list says stands nowhere still stands, among the files of the
    revision folder that hold text: (files searched, [(file, times)])."""
    import fitz
    string = re.findall(r'the string "([^"]+)" stands nowhere', MAIN["to_confirm"][0]["text"])[0]
    searched, hits = 0, []
    for path in sorted(REV.rglob("*")):
        rel = str(path.relative_to(REV))
        if not path.is_file() or rel.startswith("inputs/") or path.suffix not in (".txt", ".csv", ".json", ".md", ".log",
                                                                                 ".diff", ".xlsx", ".pdf", ".py"):
            continue
        searched += 1
        if path.suffix == ".xlsx":
            book = openpyxl.load_workbook(str(path), read_only=True)
            n = sum(str(c).count(string) for ws in book.worksheets for row in ws.iter_rows(values_only=True)
                    for c in row if c is not None)
        elif path.suffix == ".pdf":
            n = sum(" ".join(w[4] for w in page.get_text("words")).count(string) for page in fitz.open(str(path)))
        else:
            n = path.read_text(encoding="utf-8", errors="replace").count(string)
        if n:
            hits.append((rel, n))
    return string, searched, hits


def item_3():
    out = []
    record = rows_of(TABLES / "first_build_comparison.csv")
    row = [r for r in record if r["file"] == "S13_Table.xlsx"][0]
    now = hashlib.md5((TABLES / "S13_Table.xlsx").read_bytes()).hexdigest()
    if row["md5_now"] != now:
        out.append(("a record of the second pass that is no longer current", "tables/first_build_comparison.csv",
                    "its line for S13_Table.xlsx gives %s under 'md5_now'; that is the workbook of the second build, "
                    "and the workbook is now %s. The file is the record of the second pass and was not written "
                    "again; the record of this pass is tables/second_build_comparison.csv. It is not part of the "
                    "paper." % (row["md5_now"], now)))
    return out


CHECKS = [main_1, main_2, main_3, main_4]


def cell(text):
    return str(text).replace("|", "/").replace("\n", " ")


def main():
    points = [(p["n"], p["text"]) for p in MAIN["to_confirm"]]
    if len(points) != len(CHECKS):
        sys.exit("brief10a_pass3_to_confirm: STOPPED: the list of the main input file does not have the length of the checks")
    results, failed = {}, []

    def run(key, text, check, *args):
        try:
            verdict, shown_by, value, notes = check(*args)
        except Exception as error:      # a check that cannot run is reported, never passed over
            verdict, shown_by, value = CANNOT, "THE CHECK DID NOT RUN", ""
            notes = ["%s: %s" % (type(error).__name__, error)]
            failed.append("%s, %s" % key)
        results[key] = (text, verdict, shown_by, value, notes)

    for (n, text), check in zip(points, CHECKS):
        run(("main", n), text, check, text)
    run(("item 1", 1), "S13 Table, footnote item 8: that the three values it names for an entry added in revision "
        "(\"Post hoc\", \"Post hoc in part\", a dash) are all the values the Status column holds for the 155 entries, "
        "and that \"Post hoc in part\" stands for T108 and T109 only.", item_1)
    for k, number in enumerate(ROWS_2, 1):
        run(("item 2", k), "%s: the note against the row of item 3 of TO_CONFIRM_brief10a_pass2.md." % number, item_2, number)
    try:
        places = item_3()
    except Exception as error:
        places = [("THE LIST COULD NOT BE MADE", "", "%s: %s" % (type(error).__name__, error))]
        failed.append("item 3")

    groups = [("the 4 points of the main input file", [k for k in results if k[0] == "main"]),
              ("item 1: footnote item 8 of S13 Table", [k for k in results if k[0] == "item 1"]),
              ("item 2: the notes of T209 to T213", [k for k in results if k[0] == "item 2"])]
    out = ["# TO_CONFIRM_brief10a_pass3.md", "",
           "Paper PONE-D-26-42571, major revision. Brief 10A, third pass, Part 6, 2026-11-22. Written by "
           "`analysis/redteam/revision/brief10a_pass3_to_confirm.py`; nothing here is typed by hand. The points are "
           "those at the end of the third issue of `MAIN_TEXT_PROPOSED.md` (4), in the words of that file, and the "
           "three items of Part 6 of the third-pass brief. The 14 points of the supporting file were confirmed in "
           "the second build (`TO_CONFIRM_brief10a_pass2.md`) and are not confirmed again, as the brief says.", "",
           "No analysis was run. Each value is read from a text or a table of this build, from the second build "
           "(commit `%s`) or from a file of the record. Nothing in the texts was changed for a point." % SECOND_BUILD, "",
           "One verdict for each row: a point with several parts holds only if every part holds; it does not hold "
           "if any part does not hold; otherwise it cannot be told. The notes under each table give the parts.", "",
           "| | rows | holds | does not hold | cannot tell |", "|---|---|---|---|---|"]
    for title, keys in groups:
        verdicts = [results[k][1] for k in keys]
        out.append("| %s | %d | %d | %d | %d |" % (title, len(keys), verdicts.count(HOLDS), verdicts.count(NOT),
                                                   verdicts.count(CANNOT)))
    everything = [r[1] for r in results.values()]
    out.append("| all rows with a verdict | %d | %d | %d | %d |" % (len(everything), everything.count(HOLDS),
                                                                    everything.count(NOT), everything.count(CANNOT)))
    out.append("| item 3: places seen while building, reported | %d | | | |" % len(places))

    def table(title, keys, label):
        out.extend(["", "## %s" % title, "",
                    "| n | %s | verdict | the file and field or line that shows it | value |" % label,
                    "|---|---|---|---|---|"])
        for key in keys:
            text, verdict, shown_by, value, notes = results[key]
            out.append("| %d | %s | **%s** | %s | %s |" % (key[1], cell(text), verdict, cell(shown_by), cell(value)))
        out.extend(["", "Notes."])
        for key in keys:
            for k, note in enumerate(results[key][4]):
                out.append("- %s%s" % ("Point %d. " % key[1] if k == 0 else "Point %d, further. " % key[1],
                                       note[:1].upper() + note[1:]))

    table("MAIN_TEXT_PROPOSED.md (third issue), 'To confirm when the review copy is built'", groups[0][1], "the point")
    table("Item 1 of the brief: S13 Table, footnote item 8", groups[1][1], "the statement")
    table("Item 2 of the brief: the notes of T209 to T213, against item 3 of TO_CONFIRM_brief10a_pass2.md",
          groups[2][1], "the row")
    out.extend(["", "## Item 3 of the brief: places seen while building that read wrong and are not in an input file", ""])
    try:
        string, searched, hits = old_wording_search()
        out.append("Looked for: the string of point 1 of the main list, \"%s\", in every file of "
                   "`docs/submission/plosone/revision/` that holds text, the input files apart (%d files: texts, tables, "
                   "fields, the figure PDFs of brief 9, scripts and records; the two DOCX files are built from the "
                   "texts). It stands in %d of them: %s. These are the log of the check that names it, the diff "
                   "against the submitted text, in a line that the revision removes, and the record of the comparison "
                   "with the second build, which quotes both wordings. In the paper nothing was seen that reads wrong. "
                   "Reported, not fixed:"
                   % (string, searched, len(hits),
                      "; ".join("`%s` (%s)" % (h[0], "once" if h[1] == 1 else "%d times" % h[1]) for h in hits)))
        if sorted(h[0] for h in hits) != ["text/check_revised_texts.log", "text/manuscript_combined.diff",
                                          "text/second_build_comparison.txt"]:
            failed.append("item 3: the earlier wording stands in a file that the sentence does not name")
    except Exception as error:
        out.append("THE SEARCH DID NOT RUN: %s: %s" % (type(error).__name__, error))
        failed.append("item 3, the search")
    out.extend(["", "| n | the place | where | what was seen |", "|---|---|---|---|"])
    for k, (place, where, what) in enumerate(places, 1):
        out.append("| %d | %s | %s | %s |" % (k, cell(place), cell(where), cell(what[:1].upper() + what[1:])))
    if not places:
        out.append("| | none | | |")

    stale = rows_of(HERE / "stale_checklist_brief10a_pass3.csv")
    counts = {}
    for row in stale:
        counts[row["verdict"]] = counts.get(row["verdict"], 0) + 1
    second_stale = rows_of(HERE / "stale_checklist_brief10a_pass2.csv")
    same = [(a["census_line"], a["row"], a["verdict"]) for a in second_stale] == \
        [(b["census_line"], b["row"], b["verdict"]) for b in stale]
    moved = [(a, b) for a, b in zip(second_stale, stale) if a != b]
    cells_that_differ = sorted({k for a, b in moved for k in a if a[k] != b[k]})
    shifts = sorted({int(y) - int(x) for a, b in moved
                     for x, y in zip(re.findall(r"\d+", a["place"]), re.findall(r"\d+", b["place"])) if x != y})
    out.extend(["", "## The checklist of stale values, run once more", "",
                "`census_stale_values.csv` over the revised texts and the tables of the third build "
                "(`brief10a_pass3_stale_checklist.py`, which runs the script of the first pass unchanged; "
                "`stale_checklist_brief10a_pass3.csv`).", "",
                "| gone | still present | not in a file of this build |", "|---|---|---|",
                "| %d | %d | %d |" % (counts.get("gone", 0), counts.get("still present", 0),
                                      counts.get("not in a file of this build", 0)), "",
                "- The verdict of every line is that of the second pass: %s. %d lines differ from the record of the "
                "second pass, in the cell %s only: the line number of a place in the revised manuscript, now %s "
                "lines further down." % (same, len(moved), ", ".join("`%s`" % c for c in cells_that_differ),
                                         " or ".join(str(x) for x in shifts))])
    for row in stale:
        if row["verdict"] == "still present":
            out.append("- Still present: %s (%s), %s, %s: the printed %s; %s. %s"
                       % (row["census_line"], row["row"], row["file_of_this_build"], row["place"], row["printed"],
                          row["now"], row["note"][:1].upper() + row["note"][1:]))

    trace = json.loads((HERE / "number_trace_brief10a_pass3.json").read_text(encoding="utf-8"))
    brackets = trace["citation_brackets_of_those_entries"]
    agrees = trace["numbers_new_in_the_third_build"] == 0 and trace["numbers_of_the_second_build_no_longer_in_those_entries"] == 0
    out.extend(["", "## The number trace over the fences that differ from the second issue", "",
                "`brief10a_pass3_number_trace.py`, `number_trace_brief10a_pass3.csv`. The brief says that the fences "
                "that differ from the second issue bring in no number other than citation numbers. **The trace "
                "%s.** Entries whose text differs from the second build: %d (%s). Numbers in them that the second "
                "build did not have, whole numbers below 100 left out as in the earlier passes: %d; numbers of the "
                "second build no longer in them: %d."
                % ("agrees" if agrees else "DOES NOT AGREE", len(trace["entries_whose_text_differs_from_the_second_build"]),
                   ", ".join(trace["entries_whose_text_differs_from_the_second_build"]),
                   trace["numbers_new_in_the_third_build"],
                   trace["numbers_of_the_second_build_no_longer_in_those_entries"]), ""])
    for key, b in brackets.items():
        if b["cited_now_and_not_in_the_second_build"] or b["cited_in_the_second_build_and_not_now"]:
            out.append("- %s (line %s): citation numbers now and not in the second build %s; then and not now %s; "
                       "the text without its brackets is the same: %s."
                       % (key, Lines(b["lines_now"]), b["cited_now_and_not_in_the_second_build"],
                          b["cited_in_the_second_build_and_not_now"] or "none", b["the_text_without_its_brackets_is_the_same"]))
    old_by = {r["old_number"]: r for r in OLD_REFMAP}
    moved_numbers = {int(old_by[r["old_number"]]["new_number"]): int(r["new_number"]) for r in REFMAP
                     if r["old_number"] in old_by and r["new_number"] and old_by[r["old_number"]]["new_number"] != r["new_number"]}
    for key, b in brackets.items():
        reused = sorted(x for x in set(b["cited_now"]) & set(b["cited_in_the_second_build"]) if x in moved_numbers)
        if reused:
            out.append("- These lists compare the numbers an entry cites, not their places. In %s the number %s is cited "
                       "in both builds, but not by the same reference: the reference that had it in the second build "
                       "is now %s, and the number now belongs to a new reference. "
                       "`docs/submission/plosone/revision/text/second_build_comparison.txt` gives every bracket of "
                       "these lines by its place in the sentence."
                       % (key, ", ".join(str(x) for x in reused), ", ".join(str(moved_numbers[x]) for x in reused)))
    wording = [key for key, b in brackets.items() if not b["cited_now_and_not_in_the_second_build"]
               and not b["cited_in_the_second_build_and_not_now"]]
    out.append("- %s: the wording changes; no citation number and no other number differs." % ", ".join(wording))
    for e in trace["entries_of_the_reference_list_that_are_new"]:
        out.append("- The reference list is not an entry of the trace. Its new entry %d (%s ...) holds these words "
                   "with a digit: %s. They are the year, the volume, the pages and the DOI of a paper, not results."
                   % (e["number_in_the_list"], e["first_words"], " ".join(e["words_of_the_entry_that_hold_a_digit"])))
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")

    print("rows with a verdict: %d; holds %d; does not hold %d; cannot tell %d; places reported under item 3: %d"
          % (len(everything), everything.count(HOLDS), everything.count(NOT), everything.count(CANNOT), len(places)))
    for key, (text, verdict, shown_by, value, notes) in results.items():
        print("%-13s %-8s %2d  %s" % (verdict, str(key[0]), key[1], value[:170]))
    if failed:
        print("CHECKS THAT DID NOT RUN: %s" % "; ".join(failed))
        for key, r in results.items():
            if r[2] == "THE CHECK DID NOT RUN":
                print("   ", key, r[4])
    print("wrote %s (%d lines)" % (OUT.relative_to(REPO), len(out)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
