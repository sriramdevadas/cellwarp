#!/usr/bin/env python3
"""
apply_supporting_text.py -- the revised S1 Text and S2 Text of the review copy (brief 10A, Part 2).

Paper PONE-D-26-42571, major revision, 2026-11-22. Nothing here is canonical: the submitted files
are read and not changed.

Reads
    docs/submission/plosone/S1_Text.txt, S2_Text.txt                       the submitted texts
    docs/submission/plosone/revision/inputs/SUPPORTING_TEXT_PROPOSED.md    (its S1 and S2 parts)
    docs/submission/plosone/revision/inputs/MAIN_TEXT_PROPOSED.md          (the two new references)
Writes, all under docs/submission/plosone/revision/text/
    S1_Text.txt, S2_Text.txt                the revised texts
    S1_Text.diff, S2_Text.diff              unified diffs, submitted against revised
    apply_supporting_text.log               one row per entry, and the lists the brief asks for
    apply_supporting_text.entries.json      the same rows for other scripts (line map of Part 5)

How the text is applied
  * A rewritten paragraph replaces the paragraph at the line its entry names. An entry for one line
    takes its first paragraph; a further paragraph under the same heading is a note to the
    engineer and is logged, not applied. An entry for a range of lines replaces the range by its
    paragraphs, and the pattern of text and empty lines must be that of the submitted range.
  * A phrase change replaces the "Submitted" string, which must occur exactly once in its line, by
    the "Replace with" string. The one insertion ('After "..." insert: "..."') needs its anchor
    exactly once in its line.
  * The new sections follow the last section of the submitted S1 Text, each as a heading line and
    a paragraph, laid out as the submitted sections are.
  * If one string is not found exactly once, nothing is written for that file but the log, which
    lists every such string with the line as it stands in the submitted file.
  * No string of manuscript text is typed in this script.

The two new references in S1 Text
    The submitted S1 Text and S2 Text hold no bracketed reference number; they name sources by
    author and year ("Lambert et al. 2018"). "[ref A]" and "[ref B]" therefore become the first
    author's surname, "et al." and the year, all read from the reference as the main input file
    gives it: after a comma when the place lies inside a parenthesis, in a parenthesis of its own
    otherwise. The log shows each place before and after.

Usage:  .venv/bin/python -I -B docs/submission/plosone/revision/text/src/apply_supporting_text.py
Exit status 0 when both texts were written and every check passed; 1 otherwise.
"""

import difflib
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import proposed_inputs as P     # noqa: E402  (same folder)

TEXT = HERE.parent
REV = TEXT.parent
PLOS = REV.parent
REPO = PLOS.parent.parent.parent
MAIN_IN = REV / "inputs" / "MAIN_TEXT_PROPOSED.md"
SUPP_IN = REV / "inputs" / "SUPPORTING_TEXT_PROPOSED.md"
OUT_LOG = TEXT / "apply_supporting_text.log"
OUT_ENTRIES = TEXT / "apply_supporting_text.entries.json"

SECTION_HEADING = re.compile(r"^(\d+)\. (.*)$")
NEW_REF = re.compile(r"\[ref ([A-Z])\]")
ANY_BRACKET = re.compile(r"\[[^\]]*\]")
NUMERIC_CITATION = re.compile(r"\[\d+(?:[,%s-]\d+)*\]" % chr(0x2013))
AUTHOR_YEAR = re.compile(r"\b[A-Z][A-Za-z-]+ et al\.(?: \(?(?:19|20)\d{2}\)?)?")
SECTION_REF = re.compile(r"\b[Ss]ections? (\d+)(?: to (\d+))?|" + chr(0x00A7) + r"(\d+)")


def rel(path):
    return str(Path(path).resolve().relative_to(REPO))


def occurrences(haystack, needle):
    count, start = 0, 0
    while True:
        index = haystack.find(needle, start)
        if index < 0:
            return count
        count += 1
        start = index + 1


def replace_spans(text, spans):
    spans = sorted(spans)
    for (s1, e1, _), (s2, e2, _) in zip(spans, spans[1:]):
        if s2 < e1:
            raise P.InputError("two strings to be replaced overlap at characters %d and %d" % (s1, s2))
    for start, end, new in reversed(spans):
        text = text[:start] + new + text[end:]
    return text


def author_year(reference):
    """'Lambert SA, Jolma A, ... et al. Title. Cell. 2018;172: ...' -> 'Lambert et al. 2018'."""
    first = reference.split(",", 1)[0].strip()
    surname = first.rsplit(" ", 1)[0] if " " in first else first
    head = reference.split(" doi:", 1)[0]
    years = re.findall(r"\b((?:19|20)\d{2})(?=[;.])", head)
    if not years:
        raise P.InputError("no year in the reference %r" % reference[:60])
    etal = " et al." if "et al." in reference else ""
    return "%s%s %s" % (surname, etal, years[-1])


class TextFile:
    def __init__(self, name):
        self.name = name
        self.path = PLOS / name
        raw = self.path.read_bytes()
        self.md5 = hashlib.md5(raw).hexdigest()
        self.ends_with_newline = raw.endswith(b"\n")
        self.sub = [None] + P.read_text_lines(self.path)
        self.n = len(self.sub) - 1
        self.pieces = {i: [(self.sub[i], None, "unchanged")] for i in range(1, self.n + 1)}
        self.tail = []              # pieces appended after the last line
        self.replaced_by = {}
        self.failures = []
        self.rows = []
        self.sections = {}          # submitted line -> section number
        current = None
        self.heading_lines = {}
        for i in range(1, self.n + 1):
            found = SECTION_HEADING.match(self.sub[i])
            if found and len(self.sub[i]) < 120 and not self.sub[i].endswith("."):
                expected = (current or 0) + 1
                if int(found.group(1)) == expected:
                    current = expected
                    self.heading_lines[current] = i
            self.sections[i] = current

    def fail(self, key, message, line=None):
        entry = {"entry": key, "message": message}
        if line is not None and 1 <= line <= self.n:
            entry["line"] = line
            entry["submitted_line_text"] = self.sub[line]
        self.failures.append(entry)

    def claim(self, key, line):
        if line in self.replaced_by:
            self.fail(key, "line %d is already changed by entry %s" % (line, self.replaced_by[line]), line)
        self.replaced_by[line] = key

    def apply_entry(self, key, entry):
        row = {"key": key, "file": self.name, "source": "SUPPORTING_TEXT_PROPOSED.md",
               "input_line": entry["input_line"], "heading": entry["heading"], "kind": entry["action"],
               "strings": 0, "submitted_lines": list(range(entry["first"], entry["last"] + 1))}
        before = len(self.failures)
        lines = row["submitted_lines"]
        if not all(1 <= n <= self.n for n in lines) or not self.sub[lines[0]] or not self.sub[lines[-1]]:
            self.fail(key, "line(s) %s are not lines of text of %s" % (lines, self.name), lines[0])
            row["result"] = "FAIL"
            self.rows.append(row)
            return
        if "section" in entry and self.sections[lines[0]] != entry["section"]:
            self.fail(key, "line %d lies in section %s of the submitted file, and the entry names "
                      "section %d" % (lines[0], self.sections[lines[0]], entry["section"]), lines[0])
        row["chars_before"] = sum(len(self.sub[n]) for n in lines)
        if entry["action"] == "rewrite":
            blocks = entry["paragraph_blocks"]
            if len(lines) == 1:
                if len(blocks[0]) != 1:
                    self.fail(key, "the first paragraph of the entry is %d lines" % len(blocks[0]), lines[0])
                else:
                    new = blocks[0][0]
                    row["notes_not_applied"] = [line for block in blocks[1:] for line in block]
                    self.claim(key, lines[0])
                    self.pieces[lines[0]] = [(new, key, "paragraph")]
                    row["action"] = "replace the paragraph at line %d" % lines[0]
                    if row["notes_not_applied"]:
                        row["action"] += ("; %d further paragraph of the entry is a note to the engineer "
                                          "and is not applied" % len(row["notes_not_applied"]))
                    row["chars_after"] = len(new)
                    row["similarity"] = round(difflib.SequenceMatcher(
                        None, self.sub[lines[0]], new, autojunk=False).ratio(), 3)
            else:
                proposed = []
                for k, block in enumerate(blocks):
                    if k:
                        proposed.append("")
                    proposed.extend(block)
                shape_old = [bool(self.sub[n]) for n in lines]
                shape_new = [bool(x) for x in proposed]
                if shape_old != shape_new:
                    self.fail(key, "the entry's %d lines do not have the pattern of text and empty lines "
                              "of the submitted lines %d to %d" % (len(proposed), lines[0], lines[-1]),
                              lines[0])
                else:
                    for n, new in zip(lines, proposed):
                        if new:
                            self.claim(key, n)
                            self.pieces[n] = [(new, key, "paragraph")]
                    row["action"] = ("replace lines %d to %d, line for line (%d lines of text)"
                                     % (lines[0], lines[-1], sum(shape_new)))
                    row["chars_after"] = sum(len(x) for x in proposed)
        elif entry["action"] == "changes":
            n = lines[0]
            if len(lines) != 1:
                self.fail(key, "a phrase change that names more than one line", n)
            spans, details = [], []
            for change in entry["changes"]:
                count = occurrences(self.sub[n], change["submitted"])
                details.append({"label": change["label"], "occurrences": count,
                                "old_chars": len(change["submitted"]), "new_chars": len(change["replace"])})
                if count != 1:
                    self.fail(key, "%s: the Submitted string occurs %d times in line %d, not once: %r"
                              % (change["label"], count, n, change["submitted"]), n)
                else:
                    start = self.sub[n].find(change["submitted"])
                    spans.append((start, start + len(change["submitted"]), change["replace"]))
            for special in entry["special"]:
                if special["form"] != "after_insert":
                    self.fail(key, "a form the text parts are not expected to use: %s" % special["form"], n)
                    continue
                count = occurrences(self.sub[n], special["anchor"])
                details.append({"label": "insert after an anchor", "occurrences": count, "old_chars": 0,
                                "new_chars": len(special["insert"])})
                if count != 1:
                    self.fail(key, "the anchor of the insertion occurs %d times in line %d, not once: %r"
                              % (count, n, special["anchor"]), n)
                else:
                    at = self.sub[n].find(special["anchor"]) + len(special["anchor"])
                    spans.append((at, at, special["insert"]))
            row["strings"] = len(details)
            row["fragments"] = details
            if len(self.failures) == before:
                new = replace_spans(self.sub[n], spans)
                self.claim(key, n)
                self.pieces[n] = [(new, key, "paragraph")]
                row["action"] = "replace %d string%s in line %d" % (len(details),
                                                                   "" if len(details) == 1 else "s", n)
                row["chars_after"] = len(new)
        else:
            self.fail(key, "an entry of a kind the text parts are not expected to use: %s" % entry["action"])
        row["result"] = "pass" if len(self.failures) == before else "FAIL"
        self.rows.append(row)

    def append_sections(self, sections):
        last_number = max(self.heading_lines)
        numbers = [s["number"] for s in sections]
        key0 = "N%02d" % numbers[0]
        if numbers != list(range(last_number + 1, last_number + 1 + len(numbers))):
            self.fail(key0, "the new sections are numbered %s and the submitted file ends with section %d"
                      % (numbers, last_number))
        # how the submitted file lays out a section: heading, empty line, text
        h = self.heading_lines[last_number]
        if not (self.sub[h + 1] == "" and self.sub[h + 2] != "" and self.sub[h - 1] == ""):
            self.fail(key0, "the last submitted section is not laid out as heading, empty line, text", h)
        for section in sections:
            key = "N%02d" % section["number"]
            self.tail.extend([("", key, "blank"), (section["heading"], key, "heading"),
                              ("", key, "blank"), (section["paragraph"], key, "paragraph")])
            self.rows.append({"key": key, "file": self.name, "source": "SUPPORTING_TEXT_PROPOSED.md",
                              "input_line": section["input_line"], "heading": section["heading"],
                              "kind": "new_section", "strings": 0, "submitted_lines": [],
                              "action": "append a new section after section %d: its heading and one "
                                        "paragraph" % last_number,
                              "chars_before": 0,
                              "chars_after": len(section["heading"]) + len(section["paragraph"]),
                              "result": "pass" if not self.failures else "FAIL"})

    def assemble(self):
        final = []
        for i in range(1, self.n + 1):
            for text, key, role in self.pieces[i]:
                final.append({"text": text, "key": key, "role": role, "sub": i})
        for text, key, role in self.tail:
            final.append({"text": text, "key": key, "role": role, "sub": None})
        return final


def main():
    supp = P.parse_supporting(SUPP_IN)
    main_in = P.parse_main(MAIN_IN)
    references = main_in["references"]["add"]

    log = ["apply_supporting_text.log",
           "Engineer brief 10A, Part 2. Written by docs/submission/plosone/revision/text/src/"
           "apply_supporting_text.py."]
    for path in (SUPP_IN, MAIN_IN):
        log.append("Input file: %s, sha256 %s" % (rel(path), hashlib.sha256(path.read_bytes()).hexdigest()))
    log.append("")

    files = {"S1_Text.txt": TextFile("S1_Text.txt"), "S2_Text.txt": TextFile("S2_Text.txt")}
    s1, s2 = files["S1_Text.txt"], files["S2_Text.txt"]
    for index, entry in enumerate(supp["s1_entries"], 1):
        s1.apply_entry("A%02d" % index, entry)
    s1.append_sections(supp["new_sections"])
    for index, entry in enumerate(supp["s2_entries"], 1):
        s2.apply_entry("B%02d" % index, entry)

    # how the submitted texts cite sources
    cite_form = {}
    for name, f in files.items():
        numeric = [(i, m.group(0)) for i in range(1, f.n + 1) for m in NUMERIC_CITATION.finditer(f.sub[i])]
        named = [(i, m.group(0)) for i in range(1, f.n + 1) for m in AUTHOR_YEAR.finditer(f.sub[i])]
        cite_form[name] = {"numeric": numeric, "author_year": named}

    all_ok = True
    results = {}
    exit_status = 0
    for name, f in files.items():
        if f.failures:
            all_ok = False
            exit_status = 1
            log.append("%s: NOTHING WAS APPLIED TO THIS FILE: %d check(s) failed." % (name, len(f.failures)))
            for failure in f.failures:
                log.append("  FAIL %s: %s" % (failure["entry"], failure["message"]))
                if "line" in failure:
                    log.append("       line %d as it stands in the submitted file: %s"
                               % (failure["line"], failure["submitted_line_text"]))
            log.append("")
            continue
        final = f.assemble()
        # the two new references, in the form the submitted texts use
        ref_places = []
        use_author_year = not cite_form[name]["numeric"]
        for number, item in enumerate(final, 1):
            text = item["text"]
            spans = []
            for match in NEW_REF.finditer(text):
                if not use_author_year:
                    raise P.InputError("%s cites by number; this script renders author and year only" % name)
                cited = author_year(references[match.group(1)])
                depth = text[:match.start()].count("(") - text[:match.start()].count(")")
                rendered = (", " + cited) if depth > 0 else (" (" + cited + ")")
                spans.append((match.start(), match.end(), rendered))
                ref_places.append({"line": number, "tag": match.group(0), "rendered": rendered,
                                   "inside_parenthesis": depth > 0,
                                   "before": text[max(0, match.start() - 70):match.end() + 30]})
            if spans:
                item["text"] = replace_spans(text, spans)
                for place, (start, _, rendered) in zip(ref_places[-len(spans):], spans):
                    place["after"] = item["text"][max(0, start - 70):start + len(rendered) + 60]
        lines = [item["text"] for item in final]
        text = "\n".join(lines) + ("\n" if f.ends_with_newline else "")
        where = {}
        for number, item in enumerate(final, 1):
            if item["key"] and item["role"] != "blank":
                where.setdefault(item["key"], []).append(number)
        for row in f.rows:
            row["revised_lines"] = where.get(row["key"], [])
        out = TEXT / name
        out.write_text(text, encoding="utf-8")
        diff = difflib.unified_diff(f.sub[1:], lines, fromfile=rel(f.path) + " (submitted)",
                                    tofile=rel(out) + " (revised)", lineterm="", n=1)
        (TEXT / name.replace(".txt", ".diff")).write_text("\n".join(diff) + "\n", encoding="utf-8")
        results[name] = {"final": final, "lines": lines, "text": text, "ref_places": ref_places,
                         "md5": hashlib.md5(text.encode("utf-8")).hexdigest()}

    for name, f in files.items():
        if name not in results:
            continue
        r = results[name]
        kinds = {}
        for row in f.rows:
            kinds[row["kind"]] = kinds.get(row["kind"], 0) + 1
        passed = sum(1 for row in f.rows if row["result"] == "pass")
        log.append("%s: %d entries, %d passed, %d failed (%s). Submitted: %d lines, md5 %s. Revised: %s, "
                   "%d lines, %d bytes, md5 %s"
                   % (name, len(f.rows), passed, len(f.rows) - passed,
                      "; ".join("%d %s" % (v, k) for k, v in kinds.items()), f.n, f.md5,
                      rel(TEXT / name), len(r["lines"]), len(r["text"].encode("utf-8")), r["md5"]))
        log.append("  'Submitted'/'Replace with' pairs applied: %d; insertions after an anchor: %d"
                   % (sum(1 for row in f.rows for d in row.get("fragments", [])
                          if d["label"] != "insert after an anchor"),
                      sum(1 for row in f.rows for d in row.get("fragments", [])
                          if d["label"] == "insert after an anchor")))
    log.append("")

    log.append("ENTRIES (one row per entry: key | file | input line | submitted line(s) | action | strings | "
               "characters before -> after | revised line(s) | result)")
    for name, f in files.items():
        for row in f.rows:
            log.append("%s | %s | %4d | %s | %s | %d | %s -> %s | %s | %s" % (
                row["key"], row["file"], row["input_line"],
                ",".join(map(str, row["submitted_lines"])) or "-", row.get("action", "(not applied)"),
                row["strings"], row.get("chars_before", "-"), row.get("chars_after", "-"),
                ",".join(map(str, row.get("revised_lines", []))) or "-", row["result"]))
            log.append("      heading: %s" % row["heading"])
            if "similarity" in row:
                log.append("      similarity of the submitted and the proposed paragraph (0 to 1): %.3f"
                           % row["similarity"])
            for fragment in row.get("fragments", []):
                log.append("      %s: occurrences in the submitted line %s; %s -> %s characters"
                           % (fragment["label"], fragment["occurrences"], fragment["old_chars"],
                              fragment["new_chars"]))
            for note in row.get("notes_not_applied", []):
                log.append("      note of the entry, not applied: %s" % note)
    log.append("")

    checks = []

    def check(name, ok, detail=""):
        checks.append({"check": name, "result": "pass" if ok else "FAIL", "detail": detail})

    log.append("HOW THE SUBMITTED TEXTS CITE SOURCES")
    for name in files:
        form = cite_form[name]
        log.append("  %s: %d bracketed reference numbers; %d places that name a source by author%s"
                   % (name, len(form["numeric"]), len(form["author_year"]),
                      ": " + "; ".join("line %d %r" % place for place in form["author_year"])
                      if form["author_year"] else ""))
    log.append("  Form used for the two new references: author and year (no reference number), as the "
               "submitted S1 Text does at its line 96.")
    for tag in sorted(references):
        log.append("  [ref %s] -> %r, from the reference %r" % (tag, author_year(references[tag]),
                                                               references[tag][:70] + "..."))
    for name in results:
        for place in results[name]["ref_places"]:
            log.append("  %s line %d: %s rendered %r (%s)" % (
                name, place["line"], place["tag"], place["rendered"],
                "inside a parenthesis: after a comma" if place["inside_parenthesis"]
                else "outside a parenthesis: in a parenthesis of its own"))
            log.append("      before: ...%s..." % place["before"])
            log.append("      after:  ...%s..." % place["after"])
    if "S1_Text.txt" in results:
        derived = author_year(references["A"])
        in_submitted = any(derived in s1.sub[i] for i in range(1, s1.n + 1))
        check("the author-and-year form derived for [ref A] is the form the submitted S1 Text already "
              "uses for that source", in_submitted, "%r %s in the submitted S1 Text"
              % (derived, "stands" if in_submitted else "does not stand"))
    log.append("")

    log.append("REFERENCES TO A SECTION NUMBER IN THE REVISED TEXTS (with the heading that number has in "
               "the file as built)")
    if "S1_Text.txt" in results:
        built = {}
        for number, line in enumerate(results["S1_Text.txt"]["lines"], 1):
            found = SECTION_HEADING.match(line)
            if found and len(line) < 120 and not line.endswith(".") and int(found.group(1)) == len(built) + 1:
                built[int(found.group(1))] = (number, line)
        log.append("  sections of the revised S1 Text: %d, numbered 1 to %d"
                   % (len(built), max(built)))
        check("the sections of the revised S1 Text are numbered 1 to %d without a gap" % max(built),
              sorted(built) == list(range(1, max(built) + 1)), "%d headings" % len(built))
        missing = []
        for name in results:
            for number, line in enumerate(results[name]["lines"], 1):
                for match in SECTION_REF.finditer(line):
                    first = int(match.group(1) or match.group(3))
                    last = int(match.group(2)) if match.group(2) else first
                    context = line[max(0, match.start() - 60):match.end() + 40]
                    is_results = line[max(0, match.start() - 8):match.start()].endswith("Results ") \
                        or match.group(3) is not None
                    if is_results:
                        log.append("  %s line %d: %r points to a Results section of the main text: ...%s..."
                                   % (name, number, match.group(0), context))
                        continue
                    for target in sorted({first, last}):
                        if target not in built:
                            missing.append((name, number, target))
                    log.append("  %s line %d: %r -> %s: ...%s..." % (
                        name, number, match.group(0),
                        " to ".join("'%s' (line %d)" % (built[t][1], built[t][0]) if t in built else "NO SUCH SECTION"
                                    for t in sorted({first, last})), context))
        check("every section number cited in the revised S1 Text and S2 Text exists in the file as built",
              not missing, "%s" % missing if missing else "all exist")
    log.append("")

    log.append("VALUES IN SQUARE BRACKETS THAT STAY IN BRACKETS")
    for name in results:
        found = [(number, m.group(0)) for number, line in enumerate(results[name]["lines"], 1)
                 for m in ANY_BRACKET.finditer(line)]
        log.append("  %s: %d" % (name, len(found)))
        for number, value in found:
            log.append("    line %d: %s" % (number, value))
        left = [(number, v) for number, v in found if v.startswith("[ref")]
        check("%s: no '[ref' left" % name, not left, "%s" % left if left else "0 found")
        lines = results[name]["lines"]
        check("%s: no line with leading or trailing blanks, no double space" % name,
              not [n for n, line in enumerate(lines, 1) if line != line.strip() or "  " in line], "")
        check("%s: no run of two empty lines" % name,
              not [n for n in range(1, len(lines)) if lines[n - 1] == "" and lines[n] == ""], "")
        f = files[name]
        untouched = [i for i in range(1, f.n + 1) if i not in f.replaced_by]
        same = all(results[name]["final"][k]["text"] == f.sub[item["sub"]]
                   for k, item in enumerate(results[name]["final"])
                   if item["sub"] in untouched and item["role"] == "unchanged")
        check("%s: every line that no entry names is as submitted" % name, same,
              "%d of %d submitted lines are untouched" % (len(untouched), f.n))
    log.append("")

    log.append("LINES OF TEXT OF THE SUBMITTED FILES THAT NO ENTRY CHANGES")
    for name, f in files.items():
        untouched = [i for i in range(1, f.n + 1) if f.sub[i] and i not in f.replaced_by]
        log.append("  %s: %s" % (name, untouched))
    # what the supporting file itself names as unchanged in S1 Text
    stated = re.findall(r"Paragraphs not listed are unchanged: ([^.]*)\.",
                        "\n".join(P.read_text_lines(SUPP_IN)))
    named = set()
    headings_named = False
    for sentence in stated:
        log.append("  the supporting file says: 'Paragraphs not listed are unchanged: %s.'" % sentence)
        for first, last in re.findall(r"(\d+)(?: to (\d+))?", sentence):
            named.update(range(int(first), int(last or first) + 1))
        headings_named = headings_named or "section headings" in sentence
    untouched_text = {i for i in range(1, s1.n + 1) if s1.sub[i] and i not in s1.replaced_by}
    headings = set(s1.heading_lines.values())
    not_named = sorted(i for i in untouched_text if i not in named and not (headings_named and i in headings))
    named_and_changed = sorted(i for i in named if i in s1.replaced_by)
    check("S1 Text: every line that no entry changes is one the supporting file names as unchanged, "
          "and no line it names as unchanged is changed", not not_named and not named_and_changed,
          "untouched and not named: %s; named and changed: %s" % (not_named, named_and_changed))
    intro = " ".join(supp["new_sections_intro"])
    log.append("")
    log.append("WHAT THE SUPPORTING FILE SAYS OF THE NEW SECTIONS: %s" % intro)
    opening = re.search(r"\"(Added after submission; post hoc\.)\"", intro)
    if opening and "S1_Text.txt" in results:
        new_rows = [row for row in s1.rows if row["kind"] == "new_section"]
        label = opening.group(1)
        short = label.split(";")[0] + "."
        for section in supp["new_sections"]:
            starts = "the label" if section["paragraph"].startswith(label) else (
                "the shorter label %r" % short if section["paragraph"].startswith(short) else "NEITHER LABEL")
            log.append("  section %d opens with %s" % (section["number"], starts))
        del new_rows
    log.append("")

    log.append("CHECKS OF THE RESULT")
    for item in checks:
        log.append("  %s: %s%s" % (item["result"], item["check"], " (%s)" % item["detail"] if item["detail"] else ""))
    OUT_LOG.write_text("\n".join(log) + "\n", encoding="utf-8")

    OUT_ENTRIES.write_text(json.dumps({
        "written_by": rel(Path(__file__)),
        "files": {name: {"revised_file": rel(TEXT / name), "revised_md5": results[name]["md5"]}
                  for name in results},
        "entries": [row for f in files.values() for row in f.rows],
        "reference_places": {name: results[name]["ref_places"] for name in results},
    }, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    failed = [c for c in checks if c["result"] != "pass"]
    for line in log[5:8]:
        print(line)
    print("checks: %d, failed: %d" % (len(checks), len(failed)))
    for item in failed:
        print("  FAIL %s (%s)" % (item["check"], item["detail"]))
    return exit_status or (1 if failed else 0)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except P.InputError as error:
        sys.exit("ERROR: %s" % error)
