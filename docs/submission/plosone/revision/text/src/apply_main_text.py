#!/usr/bin/env python3
"""
apply_main_text.py -- the revised manuscript text of the review copy (engineer brief 10A, Part 1).

Paper PONE-D-26-42571, major revision, 2026-11-22. Nothing here is canonical: the submitted file,
its md5 pin and its builder are read and not changed.

Reads
    docs/submission/plosone/manuscript_combined.txt              the submitted text (352 lines)
    docs/submission/plosone/build_manuscript_docx.py             its line-number lists, read with ast
    docs/submission/plosone/revision/inputs/MAIN_TEXT_PROPOSED.md
    docs/submission/plosone/revision/inputs/SUPPORTING_TEXT_PROPOSED.md   (its captions part)
Writes, all under docs/submission/plosone/revision/text/
    manuscript_combined.txt          the revised text
    manuscript_combined.diff         unified diff, submitted against revised (one line of context)
    apply_main_text.log              one row per entry, the reference map, the checks
    apply_main_text.entries.json     the same rows for other scripts (line map of Part 5)
    manuscript_structure.json        where the title page, headings and Table 1 stand in the
                                     revised file, for the builder copy of Part 5
    reference_map.csv                old number, new number, first-citation line, author and year

How the text is applied
  * An entry of the main file does what its heading says: replace the whole paragraph at line n by
    the fenced paragraph or paragraphs; replace a line; replace each OLD string by its NEW string
    inside line n; insert the fenced paragraphs after line n, each as its own paragraph.
  * Before anything is applied, every quotation is checked against the submitted file: each OLD
    string and each "Submitted" string must occur exactly once in its line, and the beginning that
    an entry quotes must be the beginning of its line. If one check fails nothing is written but
    the log, which lists every failure with the line as it stands in the submitted file.
  * No string of manuscript text is typed in this script. Text comes from the two input files; the
    banner names are the submitted ones in sentence case (str.capitalize); the plural of the
    caption rule is formed from the rule's own words.

Markers of Table 1 in the text file
    A table stands in the text file as: its title line; the line "#TABLE-BEGIN"; one line per row
    with the cells separated by a TAB, the header row first; the line "#TABLE-END"; its legend
    line. No blank line stands between these lines, as none stands between a figure title and its
    legend. No other line of the file starts with "#" or holds a TAB.

Title page
    The affiliation number is written with the superscript-one character the file already uses for
    superscripts (U+00B9), which the builder turns into a superscript run. The asterisk on the
    author line is a plain "*"; manuscript_structure.json names it as a superscript.

Usage:  .venv/bin/python -I -B docs/submission/plosone/revision/text/src/apply_main_text.py
Exit status 0 when the text was written and every check passed; 1 otherwise.
"""

import ast
import csv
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
SUBMITTED = PLOS / "manuscript_combined.txt"
BUILDER = PLOS / "build_manuscript_docx.py"
MAIN_IN = REV / "inputs" / "MAIN_TEXT_PROPOSED.md"
SUPP_IN = REV / "inputs" / "SUPPORTING_TEXT_PROPOSED.md"

OUT_TEXT = TEXT / "manuscript_combined.txt"
OUT_DIFF = TEXT / "manuscript_combined.diff"
OUT_LOG = TEXT / "apply_main_text.log"
OUT_ENTRIES = TEXT / "apply_main_text.entries.json"
OUT_STRUCTURE = TEXT / "manuscript_structure.json"
OUT_REFMAP = TEXT / "reference_map.csv"

TABLE_BEGIN = "#TABLE-BEGIN"
TABLE_END = "#TABLE-END"
TAB = "\t"
EM_DASH = chr(0x2014)
EN_DASH = chr(0x2013)
SUPERSCRIPT_DIGIT = {"1": chr(0x00B9), "2": chr(0x00B2), "3": chr(0x00B3)}

CITATION = re.compile(r"\[(\d+(?:[,%s-]\d+)*)\]" % EN_DASH)
NEW_REF = re.compile(r"\[ref ([A-Z])\]")
ANY_BRACKET = re.compile(r"\[[^\]]*\]")
NUMBERED = re.compile(r"^(\d+)\. (.*)$")
FIG_CAPTION = re.compile(r"^Fig \d+\. ")
SI_CAPTION = re.compile(r"^(S\d+ (?:Fig|Table|Text))\. ")


def rel(path):
    return str(Path(path).resolve().relative_to(REPO))


def builder_constants():
    """The line-number lists of the canonical builder, read without importing it."""
    wanted = ("SECTIONS", "TITLE_LINES", "RESULTS_HEADING_LINES", "METHODS_HEADING_LINES",
              "METHODS_HEADINGS", "BODY_WITHOUT_TERMINAL_PERIOD")
    tree = ast.parse(BUILDER.read_text(encoding="utf-8"))
    found = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            name = getattr(node.targets[0], "id", None)
            if name in wanted:
                found[name] = ast.literal_eval(node.value)
    missing = [name for name in wanted if name not in found]
    if missing:
        raise P.InputError("the canonical builder does not define %s" % missing)
    return found


def occurrences(haystack, needle):
    count, start = 0, 0
    while True:
        index = haystack.find(needle, start)
        if index < 0:
            return count
        count += 1
        start = index + 1


def replace_spans(text, spans):
    """Replace non-overlapping (start, end, new) spans of text, all at once."""
    spans = sorted(spans)
    for (s1, e1, _), (s2, e2, _) in zip(spans, spans[1:]):
        if s2 < e1:
            raise P.InputError("two strings to be replaced overlap at characters %d and %d" % (s1, s2))
    for start, end, new in reversed(spans):
        text = text[:start] + new + text[end:]
    return text


class Build:
    def __init__(self):
        raw = SUBMITTED.read_bytes()
        self.submitted_md5 = hashlib.md5(raw).hexdigest()
        text = raw.decode("utf-8")
        self.ends_with_newline = text.endswith("\n")
        self.sub = [None] + P.read_text_lines(SUBMITTED)        # 1-based
        self.n = len(self.sub) - 1
        self.const = builder_constants()
        self.main = P.parse_main(MAIN_IN)
        self.supp = P.parse_supporting(SUPP_IN)
        self.failures = []          # pre-check failures (stop point 2)
        self.rows = []              # one per entry, for the log
        self.notes = []             # things reported, not failures
        self.pieces = {i: [(self.sub[i], None, "unchanged")] for i in range(1, self.n + 1)}
        self.after = {i: [] for i in range(1, self.n + 1)}
        self.replaced_by = {}       # submitted line -> entry key
        self.rule = "=" * 72
        rules = [i for i in range(1, self.n + 1) if self.sub[i] == self.rule]
        self.banners = sorted(i + 1 for i in rules if i + 2 in rules)
        names = tuple(self.sub[i] for i in self.banners)
        if names != tuple(self.const["SECTIONS"]):
            raise P.InputError("the banners of the submitted file are not the builder's nine: %r"
                               % (names,))
        self.section_of = {}
        current = None
        for i in range(1, self.n + 1):
            if i in self.banners:
                current = self.sub[i]
            self.section_of[i] = current
        self.si_first = [i for i in self.banners if self.sub[i] == self.const["SECTIONS"][-1]][0]
        self.ref_banner = [i for i in self.banners if self.sub[i] == "REFERENCES"][0]

    # -- bookkeeping ---------------------------------------------------------------------------
    def fail(self, key, message, line=None):
        entry = {"entry": key, "message": message}
        if line is not None:
            entry["line"] = line
            entry["submitted_line_text"] = self.sub[line]
        self.failures.append(entry)

    def claim(self, key, line):
        if line in self.replaced_by:
            self.fail(key, "line %d is already changed by entry %s" % (line, self.replaced_by[line]),
                      line)
        self.replaced_by[line] = key

    def content_line(self, key, line):
        ok = 1 <= line <= self.n and self.sub[line] != "" and self.sub[line] != self.rule \
            and line not in self.banners
        if not ok:
            self.fail(key, "line %d of the submitted file is not a line of text" % line,
                      line if 1 <= line <= self.n else None)
        return ok

    # -- the main file -------------------------------------------------------------------------
    def check_quotes(self, key, entry, line):
        if "begins" in entry and not self.sub[line].startswith(entry["begins"]):
            self.fail(key, "line %d does not begin with the quoted beginning %r"
                      % (line, entry["begins"]), line)
        if "submitted_full" in entry and self.sub[line] != entry["submitted_full"]:
            self.fail(key, "line %d is not the quoted submitted line %r"
                      % (line, entry["submitted_full"]), line)

    def apply_main(self):
        for index, entry in enumerate(self.main["entries"], 1):
            key = "M%02d" % index
            row = {"key": key, "source": "MAIN_TEXT_PROPOSED.md", "input_line": entry["input_line"],
                   "heading": entry["heading"], "kind": entry["kind"], "strings": 0}
            before_failures = len(self.failures)
            kind = entry["kind"]
            if kind in ("whole", "line", "fragments"):
                line = entry["line"]
                row["submitted_lines"] = [line]
                if self.content_line(key, line):
                    self.check_quotes(key, entry, line)
                    self.claim(key, line)
                    row["chars_before"] = len(self.sub[line])
                    if kind == "whole":
                        paragraphs = entry["paragraphs"]
                        pieces = []
                        for k, paragraph in enumerate(paragraphs):
                            if k:
                                pieces.append(("", key, "blank"))
                            pieces.append((paragraph, key, "paragraph"))
                        self.pieces[line] = pieces
                        row["action"] = "replace the whole paragraph by %d paragraph%s" % (
                            len(paragraphs), "" if len(paragraphs) == 1 else "s")
                        row["chars_after"] = sum(len(p) for p in paragraphs)
                    elif kind == "line":
                        self.pieces[line] = [(entry["text"], key, "line")]
                        row["action"] = "replace the line (%s)" % entry["what"]
                        row["chars_after"] = len(entry["text"])
                    else:
                        spans, details = [], []
                        for fragment in entry["fragments"]:
                            count = occurrences(self.sub[line], fragment["old"])
                            details.append({"n": fragment["n"], "label": fragment["label"],
                                            "occurrences": count, "old_chars": len(fragment["old"]),
                                            "new_chars": len(fragment["new"]),
                                            "deleted": fragment["deleted"]})
                            if count != 1:
                                self.fail(key, "fragment %d: the OLD string occurs %d times in line %d, "
                                          "not once: %r" % (fragment["n"], count, line, fragment["old"]),
                                          line)
                            else:
                                start = self.sub[line].find(fragment["old"])
                                spans.append((start, start + len(fragment["old"]), fragment["new"]))
                        row["strings"] = len(entry["fragments"])
                        row["fragments"] = details
                        row["action"] = "replace %d OLD string%s in the line" % (
                            len(entry["fragments"]), "" if len(entry["fragments"]) == 1 else "s")
                        if len(spans) == len(entry["fragments"]):
                            new = replace_spans(self.sub[line], spans)
                            self.pieces[line] = [(new, key, "paragraph")]
                            row["chars_after"] = len(new)
            elif kind == "after":
                line = entry["line"]
                row["submitted_lines"] = [line]
                row["chars_before"] = 0
                if self.content_line(key, line):
                    if "table" in entry:
                        table = entry["table"]
                        block = [("", key, "blank"), (table["title"], key, "table_title"),
                                 (TABLE_BEGIN, key, "table_begin"),
                                 (TAB.join(table["header"]), key, "table_row")]
                        block += [(TAB.join(r), key, "table_row") for r in table["rows"]]
                        block += [(TABLE_END, key, "table_end"), (table["legend"], key, "table_legend")]
                        if any(TAB in cell for r in [table["header"]] + table["rows"] for cell in r):
                            self.fail(key, "a table cell holds a TAB")
                        self.after[line].extend(block)
                        row["action"] = ("insert after the line: a table of %d columns and %d rows "
                                         "with its title and legend" % (len(table["header"]),
                                                                       len(table["rows"])))
                        row["chars_after"] = (len(table["title"]) + len(table["legend"])
                                              + sum(len(c) for r in [table["header"]] + table["rows"]
                                                    for c in r))
                    else:
                        for k, paragraph in enumerate(entry["paragraphs"]):
                            role = "paragraph"
                            if entry.get("subsection") and k == 0:
                                role = "new_methods_heading"
                            self.after[line].append(("", key, "blank"))
                            self.after[line].append((paragraph, key, role))
                        row["action"] = "insert after the line: %d paragraph%s%s" % (
                            len(entry["paragraphs"]), "" if len(entry["paragraphs"]) == 1 else "s",
                            ", the first of them a subsection heading" if entry.get("subsection") else "")
                        row["chars_after"] = sum(len(p) for p in entry["paragraphs"])
            elif kind == "titlepage":
                actions = {a["action"]: a for a in entry["actions"]}
                lines = [a["line"] for a in entry["actions"]]
                row["submitted_lines"] = lines
                row["chars_before"] = sum(len(self.sub[n]) for n in lines)
                title_lines = self.const["TITLE_LINES"]
                if not all(n in title_lines for n in lines):
                    self.fail(key, "a title-page line is not one of the builder's TITLE_LINES %r"
                              % (title_lines,))
                drop = actions["drop"]
                if self.sub[drop["line"]] != drop["groups"][0]:
                    self.fail(key, "line %d is not %r" % (drop["line"], drop["groups"][0]), drop["line"])
                author = actions["author"]
                name, number, star = author["groups"]
                if not self.sub[author["line"]].startswith(name):
                    self.fail(key, "line %d does not start with the author's name %r"
                              % (author["line"], name), author["line"])
                if number not in SUPERSCRIPT_DIGIT:
                    self.fail(key, "no superscript character for the affiliation number %r" % number)
                affiliation = actions["affiliation"]
                text = affiliation["groups"][0]
                if not text.startswith(number + " "):
                    self.fail(key, "the affiliation line does not start with the number %r" % number)
                two = actions["two"]
                if not two["groups"][0].startswith(star + " "):
                    self.fail(key, "the corresponding-author line does not start with %r" % star)
                if len(self.failures) == before_failures:
                    for a in entry["actions"]:
                        self.claim(key, a["line"])
                    sup = SUPERSCRIPT_DIGIT[number]
                    author_text = name + sup + star
                    self.pieces[drop["line"]] = []
                    self.pieces[author["line"]] = [(author_text, key, "tp_author")]
                    self.pieces[affiliation["line"]] = [(sup + text[len(number):], key, "tp_affiliation")]
                    self.pieces[two["line"]] = [(two["groups"][0], key, "tp_corresponding"),
                                                (two["groups"][1], key, "tp_email")]
                    self.title_star = {"char": star, "offset": len(name) + len(sup)}
                    row["action"] = ("title page: line %d dropped; lines %d and %d rewritten; line %d "
                                     "becomes two lines" % (drop["line"], author["line"],
                                                            affiliation["line"], two["line"]))
                    row["chars_after"] = (len(author_text) + len(text) + len(two["groups"][0])
                                          + len(two["groups"][1]))
            elif kind == "unchanged":
                row["submitted_lines"] = entry["lines"]
                row["action"] = "none: the file says these lines stay as submitted"
                row["chars_before"] = sum(len(self.sub[n]) for n in entry["lines"])
                row["chars_after"] = row["chars_before"]
                row["must_stay"] = entry["lines"]
            row["result"] = "pass" if len(self.failures) == before_failures else "FAIL"
            self.rows.append(row)

    # -- the captions part of the supporting file ---------------------------------------------
    def apply_captions(self):
        for index, entry in enumerate(self.supp["caption_entries"], 1):
            key = "C%02d" % index
            row = {"key": key, "source": "SUPPORTING_TEXT_PROPOSED.md (captions)",
                   "input_line": entry["input_line"], "heading": entry["heading"],
                   "kind": entry["action"], "strings": 0}
            before_failures = len(self.failures)
            action = entry["action"]
            if action == "new_captions":
                numbers = [int(SI_CAPTION.match(p).group(1).split()[0][1:]) for p in entry["paragraphs"]]
                kinds = {SI_CAPTION.match(p).group(1).split()[1] for p in entry["paragraphs"]}
                previous = "S%d %s. " % (min(numbers) - 1, kinds.pop())
                anchors = [i for i in range(self.si_first, self.n + 1) if self.sub[i].startswith(previous)]
                if len(anchors) != 1:
                    self.fail(key, "the caption that starts %r was found %d times" % (previous, len(anchors)))
                else:
                    legend_line = anchors[0] + 1
                    row["submitted_lines"] = [legend_line]
                    row["chars_before"] = 0
                    total = 0
                    split = []
                    for paragraph in entry["paragraphs"]:
                        label = SI_CAPTION.match(paragraph).group(0)
                        cut = paragraph.find(". ", len(label))
                        if cut < 0:
                            self.fail(key, "a new caption has no legend after its title: %r" % paragraph[:80])
                            continue
                        title, legend = paragraph[:cut + 1], paragraph[cut + 2:]
                        split.append({"title": title, "legend_begins": legend[:60]})
                        self.after[legend_line].extend([("", key, "blank"), (title, key, "caption"),
                                                        (legend, key, "legend")])
                        total += len(title) + len(legend)
                    row["action"] = ("insert after line %d (the legend of the caption that starts %r): "
                                     "%d captions, each split into its title (the label and the first "
                                     "sentence) and its legend" % (legend_line, previous.strip(),
                                                                   len(entry["paragraphs"])))
                    row["chars_after"] = total
                    row["new_captions"] = split
            else:
                lines = list(range(entry["first"], entry["last"] + 1))
                row["submitted_lines"] = lines
                ok = all(self.content_line(key, n) for n in lines) and all(n > self.si_first for n in lines)
                if ok:
                    # the entry must name the caption whose line it points at
                    title_line = lines[0] if SI_CAPTION.match(self.sub[lines[0]]) else lines[0] - 1
                    found = SI_CAPTION.match(self.sub[title_line])
                    named = entry["second_item"] if (entry["second_item"] and action == "rewrite") else entry["item"]
                    if not found or (found.group(1) != entry["item"] and found.group(1) != named):
                        self.fail(key, "line %d does not belong to the caption of %s (its title line %d "
                                  "starts %r)" % (lines[0], entry["item"], title_line,
                                                  self.sub[title_line][:30]), lines[0])
                    row["chars_before"] = sum(len(self.sub[n]) for n in lines)
                if ok and action == "none":
                    row["action"] = "none: " + entry["instruction"]
                    row["chars_after"] = row["chars_before"]
                elif ok and action == "changes":
                    per_line = {n: [] for n in lines}
                    details = []
                    for change in entry["changes"]:
                        counts = {n: occurrences(self.sub[n], change["submitted"]) for n in lines}
                        total = sum(counts.values())
                        details.append({"label": change["label"], "occurrences": total,
                                        "old_chars": len(change["submitted"]),
                                        "new_chars": len(change["replace"])})
                        if total != 1:
                            self.fail(key, "%s: the Submitted string occurs %d times in line%s %s, not "
                                      "once: %r" % (change["label"], total, "" if len(lines) == 1 else "s",
                                                    lines, change["submitted"]), lines[0])
                            continue
                        n = [m for m in lines if counts[m] == 1][0]
                        start = self.sub[n].find(change["submitted"])
                        per_line[n].append((start, start + len(change["submitted"]), change["replace"]))
                    for special in entry["special"]:
                        if special["form"] == "from_to":
                            n = lines[0]
                            c1 = occurrences(self.sub[n], special["from"])
                            c2 = occurrences(self.sub[n], special["to"])
                            details.append({"label": special["label"] + ", from ... to ...",
                                            "occurrences": "%d and %d" % (c1, c2),
                                            "new_chars": len(special["replace"])})
                            if c1 != 1 or c2 != 1:
                                self.fail(key, "%s: the two ends of the passage occur %d and %d times in "
                                          "line %d, not once each: %r ... %r"
                                          % (special["label"], c1, c2, n, special["from"], special["to"]), n)
                                continue
                            start = self.sub[n].find(special["from"])
                            end = self.sub[n].find(special["to"]) + len(special["to"])
                            if end <= start:
                                self.fail(key, "%s: the passage ends before it starts" % special["label"], n)
                                continue
                            details[-1]["old_chars"] = end - start
                            per_line[n].append((start, end, special["replace"]))
                        elif special["form"] == "append":
                            n = lines[0]
                            details.append({"label": "append one sentence", "occurrences": 1,
                                            "old_chars": 0, "new_chars": len(special["sentence"]) + 1})
                            per_line[n].append((len(self.sub[n]), len(self.sub[n]), " " + special["sentence"]))
                        else:
                            self.fail(key, "a form the captions part is not expected to use: %s"
                                      % special["form"])
                    row["strings"] = len(details)
                    row["fragments"] = details
                    if len(self.failures) == before_failures:
                        total = 0
                        for n in lines:
                            if per_line[n]:
                                self.claim(key, n)
                                new = replace_spans(self.sub[n], per_line[n])
                                self.pieces[n] = [(new, key, "caption" if SI_CAPTION.match(new) else "legend")]
                                total += len(new)
                            else:
                                total += len(self.sub[n])
                        row["action"] = "replace %d string%s in line%s %s" % (
                            len(details), "" if len(details) == 1 else "s",
                            "" if len(lines) == 1 else "s", ", ".join(map(str, lines)))
                        row["chars_after"] = total
                elif ok and action == "rewrite":
                    blocks = entry["paragraph_blocks"]
                    flat = [line for block in blocks for line in block]
                    qualifier = entry["qualifier"] or ""
                    panel = re.fullmatch(r"panel ([A-Z])", qualifier)
                    if panel:
                        n = lines[0]
                        text = flat[0]
                        unchanged = P.PANEL_UNCHANGED.search(text)
                        letter = panel.group(1)
                        nxt = chr(ord(letter) + 1)
                        if len(flat) != 1 or not unchanged or unchanged.group(1) != nxt:
                            self.fail(key, "the panel entry is not one paragraph that ends "
                                      "'Panel %s is unchanged.'" % nxt, n)
                        elif not (self.sub[n].startswith("(%s) " % letter)
                                  and occurrences(self.sub[n], " (%s) " % nxt) == 1
                                  and text.startswith("(%s) " % letter)):
                            self.fail(key, "line %d does not hold panel (%s) followed once by panel (%s)"
                                      % (n, letter, nxt), n)
                        else:
                            new_panel = text[:unchanged.start()]
                            cut = self.sub[n].find(" (%s) " % nxt)
                            new = new_panel + self.sub[n][cut:]
                            self.claim(key, n)
                            self.pieces[n] = [(new, key, "legend")]
                            row["action"] = ("replace panel (%s) of line %d, from the start of the line to "
                                             "the start of panel (%s), which stays; the instruction "
                                             "sentence 'Panel %s is unchanged.' is not text"
                                             % (letter, n, nxt, nxt))
                            row["chars_before"] = cut
                            row["chars_after"] = len(new_panel)
                    else:
                        titled = [bool(SI_CAPTION.match(line)) for line in flat]
                        if len(lines) == 1 and len(flat) == 1 and not titled[0]:
                            n = lines[0]
                            if SI_CAPTION.match(self.sub[n]):
                                self.fail(key, "line %d is a caption title, and the entry gives a legend" % n, n)
                            else:
                                self.claim(key, n)
                                self.pieces[n] = [(flat[0], key, "legend")]
                                row["action"] = "replace the legend at line %d" % n
                                row["chars_after"] = len(flat[0])
                        elif len(lines) == 2 and len(flat) % 2 == 0 and all(titled[0::2]) \
                                and not any(titled[1::2]) and SI_CAPTION.match(self.sub[lines[0]]) \
                                and not SI_CAPTION.match(self.sub[lines[1]]):
                            pieces = []
                            for k in range(0, len(flat), 2):
                                if k:
                                    pieces.append(("", key, "blank"))
                                pieces.append((flat[k], key, "caption"))
                                pieces.append((flat[k + 1], key, "legend"))
                            for n in lines:
                                self.claim(key, n)
                            self.pieces[lines[0]] = pieces
                            self.pieces[lines[1]] = []
                            row["action"] = ("replace the caption at lines %d and %d by %d caption%s "
                                             "(title and legend each)" % (lines[0], lines[1], len(flat) // 2,
                                                                         "" if len(flat) == 2 else "s"))
                            row["chars_after"] = sum(len(x) for x in flat)
                        else:
                            self.fail(key, "a rewritten caption of a form this script does not know: "
                                      "%d line(s), %d paragraph(s)" % (len(lines), len(flat)), lines[0])
            row["result"] = "pass" if len(self.failures) == before_failures else "FAIL"
            self.rows.append(row)

    # -- assembly ------------------------------------------------------------------------------
    def assemble(self):
        final = []
        for i in range(1, self.n + 1):
            if i in self.banners and self.sub[i] != self.const["SECTIONS"][0]:
                final.append({"text": self.sub[i].capitalize(), "key": None, "role": "banner", "sub": i})
                continue
            for text, key, role in self.pieces[i]:
                final.append({"text": text, "key": key, "role": role, "sub": i})
            for text, key, role in self.after[i]:
                final.append({"text": text, "key": key, "role": role, "sub": None, "after": i})
        return final

    def apply_caption_rule(self, final):
        old, new = self.supp["caption_rule"]["old"], self.supp["caption_rule"]["new"]
        first_word = new.split(" ", 1)[0]
        pairs = [(old + "s", new.replace(first_word, first_word + "s", 1)), (old, new)]
        self.rule_pairs = pairs
        hits = []
        in_si = False
        si_banner = self.const["SECTIONS"][-1].capitalize()
        for index, item in enumerate(final):
            if item["role"] == "banner" and item["text"] == si_banner:
                in_si = True
                continue
            if not in_si or not item["text"]:
                continue
            text = item["text"]
            for a, b in pairs:
                start = 0
                while True:
                    at = text.find(a, start)
                    if at < 0:
                        break
                    hits.append({"revised_line": index + 1, "submitted_line": item.get("sub"),
                                 "from": a, "to": b,
                                 "before": text[max(0, at - 50):at + len(a) + 40]})
                    text = text[:at] + b + text[at + len(a):]
                    hits[-1]["after"] = text[max(0, at - 50):at + len(b) + 40]
                    start = at + len(b)
            item["text"] = text
        return hits

    # -- references ----------------------------------------------------------------------------
    def renumber_references(self, final):
        ref = self.main["references"]
        ref_lines = [i for i, item in enumerate(final)
                     if item.get("sub") and self.section_of[item["sub"]] == "REFERENCES"
                     and item["role"] == "unchanged" and item["text"]
                     and item["text"] != self.rule]
        old_list = {}
        for i in ref_lines:
            found = NUMBERED.match(final[i]["text"])
            if not found:
                raise P.InputError("a line of the reference list is not numbered: %r" % final[i]["text"][:60])
            old_list[int(found.group(1))] = found.group(2)
        if sorted(old_list) != list(range(1, len(old_list) + 1)):
            raise P.InputError("the submitted reference list is not numbered 1..%d" % len(old_list))
        for number, name in ref["remove"]:
            if number not in old_list or name not in old_list[number]:
                self.fail("REF", "reference %d of the submitted list does not name %r" % (number, name))
        removed = [number for number, _ in ref["remove"]]
        first, last = ref_lines[0], ref_lines[-1]

        def tokens(text):
            found = []
            for match in CITATION.finditer(text):
                numbers = []
                for part in match.group(1).split(","):
                    bounds = re.split("[%s-]" % EN_DASH, part)
                    if len(bounds) == 2:
                        numbers.extend(range(int(bounds[0]), int(bounds[1]) + 1))
                    else:
                        numbers.append(int(part))
                found.append((match.start(), match.end(), numbers))
            for match in NEW_REF.finditer(text):
                found.append((match.start(), match.end(), [match.group(1)]))
            return sorted(found)

        order, first_line = [], {}
        cited_unknown = []
        for i, item in enumerate(final):
            if first <= i <= last:
                continue
            for _, _, numbers in tokens(item["text"]):
                for number in numbers:
                    if number not in first_line:
                        first_line[number] = i + 1
                        order.append(number)
                    known = number in ref["add"] if isinstance(number, str) else number in old_list
                    if not known or number in removed:
                        cited_unknown.append((i + 1, number))
        new_number = {old: k for k, old in enumerate(order, 1)}

        def render(numbers):
            mapped = sorted(new_number[n] for n in numbers)
            parts, k = [], 0
            while k < len(mapped):
                j = k
                while j + 1 < len(mapped) and mapped[j + 1] == mapped[j] + 1:
                    j += 1
                if j - k >= 2:
                    parts.append("%d%s%d" % (mapped[k], EN_DASH, mapped[j]))
                else:
                    parts.extend(str(v) for v in mapped[k:j + 1])
                k = j + 1
            return "[" + ",".join(parts) + "]"

        changed = 0
        for i, item in enumerate(final):
            if first <= i <= last:
                continue
            spans = [(s, e, render(numbers)) for s, e, numbers in tokens(item["text"])]
            if spans:
                new = replace_spans(item["text"], spans)
                changed += sum(1 for s, e, r in spans if item["text"][s:e] != r)
                item["text"] = new

        kept = {old: text for old, text in old_list.items() if old not in removed}
        kept.update(ref["add"])
        uncited = [old for old in kept if old not in new_number]
        entries = sorted(((new_number[old], old, text) for old, text in kept.items()
                          if old in new_number))
        block = []
        for k, (new, old, text) in enumerate(entries):
            if k:
                block.append({"text": "", "key": None, "role": "blank", "sub": None})
            block.append({"text": "%d. %s" % (new, text), "key": None, "role": "reference",
                          "sub": None, "old_reference": old})
        final[first:last + 1] = block

        refmap = []
        for old in list(range(1, len(old_list) + 1)) + ref["add_order"]:
            text = old_list.get(old) if isinstance(old, int) else ref["add"][old]
            author = text.split(",", 1)[0].strip()
            if "." in author:
                author = author.split(".", 1)[0]
            head = text.split(" doi:", 1)[0]
            years = re.findall(r"\b((?:19|20)\d{2})(?=[;.])", head)
            new = new_number.get(old)
            note = ""
            if old in removed:
                note = "removed"
            elif isinstance(old, str):
                note = "new reference"
            refmap.append({"old_number": old if isinstance(old, int) else "ref %s" % old,
                           "new_number": "" if (new is None or old in removed) else new,
                           "first_citation_line": "", "first_author": author,
                           "year": years[-1] if years else "", "note": note, "_old": old})
        return {"order": order, "new_number": new_number, "uncited": uncited,
                "cited_unknown": cited_unknown, "brackets_changed": changed, "refmap": refmap,
                "n_references": len(entries), "removed": removed}


def main():
    build = Build()
    build.apply_main()
    build.apply_captions()

    # lines the main file says stay as submitted must not be changed by any entry
    for declaration in build.main["declared_unchanged"]:
        for line in range(declaration["first"], declaration["last"] + 1):
            if line in build.replaced_by:
                build.fail("DECL", "line %d is named as unchanged (input line %d) and is changed by "
                           "entry %s" % (line, declaration["input_line"], build.replaced_by[line]), line)
    for row in build.rows:
        for line in row.get("must_stay", []):
            if line in build.replaced_by:
                build.fail(row["key"], "line %d must stay as submitted and is changed by entry %s"
                           % (line, build.replaced_by[line]), line)

    log = []
    log.append("apply_main_text.log")
    log.append("Engineer brief 10A, Part 1. Written by docs/submission/plosone/revision/text/src/apply_main_text.py.")
    log.append("Submitted file: %s, %d lines, md5 %s" % (rel(SUBMITTED), build.n, build.submitted_md5))
    for path in (MAIN_IN, SUPP_IN):
        log.append("Input file: %s, sha256 %s" % (rel(path), hashlib.sha256(path.read_bytes()).hexdigest()))
    log.append("")

    def entry_rows():
        out = ["ENTRIES (one row per entry: key | input line | submitted line(s) | action | strings | "
               "characters before -> after | result)"]
        for row in build.rows:
            out.append("%s | %4d | %s | %s | %d | %s -> %s | %s" % (
                row["key"], row["input_line"], ",".join(map(str, row.get("submitted_lines", []))) or "-",
                row.get("action", "(not applied)"), row["strings"], row.get("chars_before", "-"),
                row.get("chars_after", "-"), row["result"]))
            out.append("      heading: %s" % row["heading"])
            for fragment in row.get("fragments", []):
                out.append("      %s: occurrences in the submitted line %s; %s -> %s characters%s" % (
                    ("fragment %d (%s)" % (fragment["n"], fragment["label"])) if "n" in fragment
                    else fragment["label"], fragment["occurrences"], fragment.get("old_chars", "-"),
                    fragment["new_chars"], "; the old string is deleted" if fragment.get("deleted") else ""))
            for caption in row.get("new_captions", []):
                out.append("      title: %s" % caption["title"])
                out.append("      legend begins: %s" % caption["legend_begins"])
        return out

    if build.failures:
        log.append("NOTHING WAS APPLIED: %d check(s) failed before the text was written." % len(build.failures))
        for failure in build.failures:
            log.append("  FAIL %s: %s" % (failure["entry"], failure["message"]))
            if "line" in failure:
                log.append("       line %d as it stands in the submitted file: %s"
                           % (failure["line"], failure["submitted_line_text"]))
        log.append("")
        log.extend(entry_rows())
        OUT_LOG.write_text("\n".join(log) + "\n", encoding="utf-8")
        print("\n".join(log[:6 + 2 * len(build.failures)]))
        return 1

    final = build.assemble()
    rule_hits = build.apply_caption_rule(final)
    refs = build.renumber_references(final)
    if build.failures:
        for failure in build.failures:
            log.append("  FAIL %s: %s" % (failure["entry"], failure["message"]))
        OUT_LOG.write_text("\n".join(log) + "\n", encoding="utf-8")
        print("\n".join(log))
        return 1

    lines = [item["text"] for item in final]
    text = "\n".join(lines) + ("\n" if build.ends_with_newline else "")
    revised_md5 = hashlib.md5(text.encode("utf-8")).hexdigest()

    # revised line numbers per entry
    where = {}
    for number, item in enumerate(final, 1):
        if item["key"] and item["role"] != "blank":
            where.setdefault(item["key"], []).append(number)
    sub_to_new = {}
    for number, item in enumerate(final, 1):
        if item.get("sub") and item["role"] in ("unchanged", "banner") and item["sub"] not in sub_to_new:
            sub_to_new[item["sub"]] = number
    for row in build.rows:
        row["revised_lines"] = where.get(row["key"], [])
        if not row["revised_lines"] and row["kind"] in ("unchanged", "none"):
            row["revised_lines"] = [sub_to_new[n] for n in row.get("submitted_lines", []) if n in sub_to_new]

    # ---- checks of the result (Part 1, item 7) ----
    checks = []

    def check(name, ok, detail=""):
        checks.append({"check": name, "result": "pass" if ok else "FAIL", "detail": detail})

    em = [(n, line.count(EM_DASH)) for n, line in enumerate(lines, 1) if EM_DASH in line]
    check("no em dash (U+2014) in the file", not em, "lines %s" % em if em else "0 found")
    left = [(n, m.group(0)) for n, line in enumerate(lines, 1) for m in re.finditer(r"\[ref[^\]]*\]?", line)]
    check("no '[ref' left", not left, "%s" % left if left else "0 found")
    check("every reference of the list is cited at least once", not refs["uncited"],
          "not cited: %s" % refs["uncited"] if refs["uncited"] else "%d references, all cited" % refs["n_references"])
    check("every citation is in the list", not refs["cited_unknown"],
          "cited and not in the list (revised line, submitted number): %s" % refs["cited_unknown"]
          if refs["cited_unknown"] else "no citation outside the list")
    ref_first = min(n for n, item in enumerate(final, 1) if item["role"] == "reference")
    ref_last = max(n for n, item in enumerate(final, 1) if item["role"] == "reference")
    seen, order_new = set(), []
    for n, line in enumerate(lines, 1):
        if ref_first <= n <= ref_last:
            continue
        for match in CITATION.finditer(line):
            for part in match.group(1).split(","):
                bounds = [int(x) for x in re.split("[%s-]" % EN_DASH, part)]
                for value in range(bounds[0], bounds[-1] + 1):
                    if value not in seen:
                        seen.add(value)
                        order_new.append((value, n))
    ascending = [v for v, _ in order_new] == list(range(1, len(order_new) + 1))
    check("first citations are in ascending order, 1 to %d" % refs["n_references"],
          ascending and len(order_new) == refs["n_references"],
          "order of first citation in the revised file: %s" % [v for v, _ in order_new])
    listed = [int(NUMBERED.match(item["text"]).group(1)) for item in final if item["role"] == "reference"]
    check("the reference list is numbered 1 to %d in order" % refs["n_references"],
          listed == list(range(1, refs["n_references"] + 1)), "%d entries" % len(listed))
    tabs = [n for n, item in enumerate(final, 1) if TAB in item["text"] and item["role"] != "table_row"]
    hashes = [n for n, item in enumerate(final, 1) if item["text"].startswith("#")
              and item["role"] not in ("table_begin", "table_end")]
    check("TAB only in table rows; '#' at the start of a line only on the two markers",
          not tabs and not hashes, "tabs at %s, '#' at %s" % (tabs, hashes))
    ragged = [n for n, item in enumerate(final, 1) if item["text"] != item["text"].strip()
              and item["role"] != "table_row"]
    check("no line with leading or trailing blanks", not ragged, "lines %s" % ragged)
    double = [n for n, line in enumerate(lines, 1) if "  " in line]
    check("no double space in any line", not double, "lines %s" % double)
    blank_runs = [n for n in range(2, len(lines)) if lines[n - 1] == "" and lines[n - 2] == ""
                  and lines[n] == ""]
    check("no run of three empty lines", not blank_runs, "at %s" % blank_runs)
    paragraphs_touching = [n + 1 for n in range(1, len(lines)) if lines[n - 1] and lines[n]
                           and final[n]["role"] == "paragraph"
                           and not FIG_CAPTION.match(lines[n - 1]) and not SI_CAPTION.match(lines[n - 1])]
    check("an inserted or replaced paragraph is separated from the one before by an empty line",
          not paragraphs_touching, "lines %s" % paragraphs_touching)
    old_phrase = build.supp["caption_rule"]["old"]
    si_start = [n for n, item in enumerate(final, 1) if item["role"] == "banner"][-1]
    still = [(n, m.group(0)) for n, line in enumerate(lines, 1) if n > si_start
             for m in re.finditer(re.escape(old_phrase), line, flags=re.I)]
    check("the phrase of the caption rule no longer stands in a supporting caption", not still,
          "%s" % still if still else "0 found after line %d" % si_start)

    placeholders = [(n, m.group(0)) for n, line in enumerate(lines, 1) for m in ANY_BRACKET.finditer(line)
                    if not CITATION.fullmatch(m.group(0))]

    for entry in refs["refmap"]:
        old = entry.pop("_old")
        new = refs["new_number"].get(old)
        if new is not None and old not in refs["removed"]:
            entry["first_citation_line"] = dict((v, n) for v, n in order_new).get(new, "")

    structure = make_structure(build, final, lines, revised_md5)

    # ---- write ----
    OUT_TEXT.write_text(text, encoding="utf-8")
    diff = difflib.unified_diff(build.sub[1:], lines, fromfile=rel(SUBMITTED) + " (submitted)",
                                tofile=rel(OUT_TEXT) + " (revised)", lineterm="", n=1)
    OUT_DIFF.write_text("\n".join(diff) + "\n", encoding="utf-8")
    with OUT_REFMAP.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["old_number", "new_number", "first_citation_line",
                                                    "first_author", "year", "note"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(refs["refmap"])
    OUT_STRUCTURE.write_text(json.dumps(structure, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    OUT_ENTRIES.write_text(json.dumps({
        "written_by": rel(Path(__file__)), "revised_file": rel(OUT_TEXT), "revised_md5": revised_md5,
        "entries": [{k: v for k, v in row.items() if k != "must_stay"} for row in build.rows],
        "caption_rule_hits": rule_hits,
        "submitted_to_revised_line": {str(k): v for k, v in sorted(sub_to_new.items())},
    }, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    # ---- log ----
    kinds = {}
    for row in build.rows:
        kinds[row["kind"]] = kinds.get(row["kind"], 0) + 1
    passed = sum(1 for row in build.rows if row["result"] == "pass")
    log.append("RESULT: %d entries, %d passed, %d failed. Revised file: %s, %d lines, %d bytes, md5 %s"
               % (len(build.rows), passed, len(build.rows) - passed, rel(OUT_TEXT), len(lines),
                  len(text.encode("utf-8")), revised_md5))
    main_rows = [r for r in build.rows if r["key"].startswith("M")]
    cap_rows = [r for r in build.rows if r["key"].startswith("C")]
    count = lambda rows, kind: sum(1 for r in rows if r["kind"] == kind)       # noqa: E731
    log.append("  main file: %d entries = %d whole paragraphs, %d lines, %d with fragments (%d OLD strings, "
               "%d of them deleted), %d inserts, 1 title page, 1 named as unchanged"
               % (len(main_rows), count(main_rows, "whole"), count(main_rows, "line"),
                  count(main_rows, "fragments"), sum(r["strings"] for r in main_rows if r["kind"] == "fragments"),
                  sum(1 for r in main_rows for f in r.get("fragments", []) if f.get("deleted")),
                  count(main_rows, "after")))
    log.append("  captions part of the supporting file: %d entries = %d rewritten, %d with quoted changes "
               "(%d strings in all), %d with no change, %d with the new captions"
               % (len(cap_rows), count(cap_rows, "rewrite"), count(cap_rows, "changes"),
                  sum(r["strings"] for r in cap_rows if r["kind"] == "changes"), count(cap_rows, "none"),
                  count(cap_rows, "new_captions")))
    log.append("")
    log.extend(entry_rows())
    log.append("")
    log.append("WHERE EACH ENTRY STANDS IN THE REVISED FILE (key: revised line(s))")
    for row in build.rows:
        log.append("  %s: %s" % (row["key"], ",".join(map(str, row["revised_lines"])) or "-"))
    log.append("")
    log.append("BANNERS (submitted -> revised; sentence case by str.capitalize; the first is a marker "
               "that the builder does not print)")
    for item in structure["banners"]:
        log.append("  line %d: %s -> %s" % (item["line"], item["submitted"], item["revised"]))
    log.append("")
    log.append("THE RULE ON THE PHRASE IN SUPPORTING CAPTIONS: %r becomes %r (plural: %r)"
               % (old_phrase, build.supp["caption_rule"]["new"], build.rule_pairs[0][1]))
    log.append("  %d places, after the entries above were applied:" % len(rule_hits))
    for hit in rule_hits:
        log.append("  revised line %d (submitted line %s): %r -> %r" % (hit["revised_line"],
                                                                         hit["submitted_line"], hit["from"], hit["to"]))
        log.append("      before: ...%s..." % hit["before"])
        log.append("      after:  ...%s..." % hit["after"])
    log.append("")
    log.append("REFERENCES: %d in the submitted list; %s removed; %d added; %d in the revised list; "
               "%d citation brackets rewritten" % (len(refs["refmap"]) - len(build.main["references"]["add"]),
                                                   refs["removed"], len(build.main["references"]["add"]),
                                                   refs["n_references"], refs["brackets_changed"]))
    log.append("  old -> new (first-citation line in the revised file; first author, year)")
    for entry in refs["refmap"]:
        log.append("  %6s -> %-3s (%s; %s %s)%s" % (entry["old_number"], entry["new_number"] or "-",
                                                    entry["first_citation_line"] or "-", entry["first_author"],
                                                    entry["year"], "  " + entry["note"] if entry["note"] else ""))
    log.append("")
    log.append("CHECKS OF THE RESULT")
    for item in checks:
        log.append("  %s: %s (%s)" % (item["result"], item["check"], item["detail"]))
    log.append("")
    log.append("SQUARE BRACKETS THAT REMAIN AND ARE NOT CITATIONS (%d)" % len(placeholders))
    for n, value in placeholders:
        log.append("  line %d: %s" % (n, value))
    log.append("")
    log.append("LINES OF THE SUBMITTED TEXT (1 to the acknowledgments) THAT NO ENTRY CHANGES AND NO "
               "STATEMENT NAMES AS UNCHANGED")
    declared = {line for d in build.main["declared_unchanged"] for line in range(d["first"], d["last"] + 1)}
    for row in build.rows:
        declared.update(row.get("must_stay", []))
    unnamed = [i for i in range(1, build.ref_banner - 1) if build.sub[i] and build.sub[i] != build.rule
               and i not in build.banners and i not in build.replaced_by and i not in declared]
    log.append("  %s (unchanged by the file's rule: 'Paragraphs and lines that are not listed are unchanged')"
               % unnamed)
    for i in unnamed:
        log.append("    line %d: %s" % (i, build.sub[i][:90]))
    log.append("")
    log.append("SUBMITTED BANNER NAMES THAT STILL STAND IN THE RUNNING TEXT, IN THEIR SUBMITTED SPELLING")
    for banner in structure["banners"]:
        if banner["submitted"] == banner["revised"]:
            continue
        places = [(n, m.start()) for n, line in enumerate(lines, 1) for m in re.finditer(
            re.escape(banner["submitted"]), line) if final[n - 1]["role"] != "banner"]
        log.append("  %r (the banner now reads %r): %d place%s" % (banner["submitted"], banner["revised"],
                                                                  len(places), "" if len(places) == 1 else "s"))
        for n, at in places:
            log.append("    line %d: ...%s..." % (n, lines[n - 1][max(0, at - 60):at + len(banner["submitted"]) + 40]))
    log.append("")
    log.append("READINGS THAT THE MAIN FILE STATES ABOUT ITS OWN TEXT")
    all_notes = [note for entry in build.main["entries"] for note in entry["notes"]]
    title_line = lines[structure["title_page"]["title"] - 1]
    short_line = lines[structure["title_page"]["short_title"] - 1]
    label = short_line.split(": ", 1)[0] + ": "
    for note in all_notes:
        stated = re.fullmatch(r"Lengths: title (\d+) characters, short title (\d+) characters\.", note)
        if stated:
            ok = (len(title_line) == int(stated.group(1))
                  and len(short_line) - len(label) == int(stated.group(2)))
            log.append("  the file says %r. Found: title %d characters; short title %d characters without "
                       "its label %r (%d with it): %s" % (note, len(title_line), len(short_line) - len(label),
                                                          label, len(short_line), "as stated" if ok else "NOT AS STATED"))
    abstract = lines[structure["abstract_line"] - 1]
    abstract_entry = [e for e in build.main["entries"] if e.get("line") == build_abstract_line(build)][0]
    for note in abstract_entry["notes"]:
        stated = re.search(r"(\d+) words\.$", note)
        if stated:
            words = len(abstract.split())
            log.append("  the file says %r of the abstract. Found: %d words by splitting on blanks: %s"
                       % (note, words, "as stated" if words == int(stated.group(1)) else "NOT AS STATED"))
    OUT_LOG.write_text("\n".join(log) + "\n", encoding="utf-8")

    failed = [c for c in checks if c["result"] != "pass"]
    print(log[5] if len(log) > 5 else "")
    print("checks: %d, failed: %d" % (len(checks), len(failed)))
    for item in failed:
        print("  FAIL %s (%s)" % (item["check"], item["detail"]))
    print("caption-rule places: %d; references in the revised list: %d; placeholders listed: %d"
          % (len(rule_hits), refs["n_references"], len(placeholders)))
    return 0 if not failed else 1


def build_abstract_line(build):
    """The submitted line that holds the abstract: the first line of text under its banner."""
    banner = [i for i in build.banners if build.sub[i] == build.const["SECTIONS"][1]][0]
    return min(i for i in range(banner + 2, build.n + 1) if build.sub[i])


def make_structure(build, final, lines, revised_md5):
    """Where the special lines stand in the revised file, for the builder copy."""
    const = build.const
    new_of = {}
    for number, item in enumerate(final, 1):
        if item.get("sub") and item["sub"] not in new_of:
            new_of[item["sub"]] = number
    by_role = {}
    for number, item in enumerate(final, 1):
        by_role.setdefault(item["role"], []).append(number)
    title_lines = const["TITLE_LINES"]
    title_page = {"title": new_of[title_lines[0]], "short_title": new_of[title_lines[1]],
                  "author": by_role["tp_author"][0], "affiliation": by_role["tp_affiliation"][0],
                  "corresponding": by_role["tp_corresponding"][0], "email": by_role["tp_email"][0]}
    star = build.title_star
    results = [new_of[n] for n in const["RESULTS_HEADING_LINES"]]
    methods = sorted([new_of[n] for n in const["METHODS_HEADING_LINES"]]
                     + by_role.get("new_methods_heading", []))
    banners = [{"line": number, "submitted": build.sub[item["sub"]], "revised": item["text"]}
               for number, item in enumerate(final, 1)
               if item.get("sub") in build.banners and item["role"] in ("banner", "unchanged")]
    tables = []
    for begin in by_role.get("table_begin", []):
        end = min(n for n in by_role["table_end"] if n > begin)
        tables.append({"title_line": begin - 1, "begin_marker_line": begin, "end_marker_line": end,
                       "legend_line": end + 1, "header_line": begin + 1,
                       "row_lines": list(range(begin + 2, end)),
                       "columns": len(lines[begin].split(TAB))})
    abstract_banner = [b["line"] for b in banners if b["submitted"] == const["SECTIONS"][1]][0]
    abstract_line = min(n for n in range(abstract_banner + 2, len(lines) + 1) if lines[n - 1])
    return {
        "written_by": rel(Path(__file__)),
        "describes": rel(OUT_TEXT),
        "source_md5": revised_md5,
        "rule_line_text": build.rule,
        "banners": banners,
        "title_page": title_page,
        "title_superscripts": [{"line": title_page["author"], "start": star["offset"],
                                "end": star["offset"] + len(star["char"]), "text": star["char"],
                                "why": "the corresponding-author asterisk on the author line"}],
        "results_heading_lines": results,
        "methods_heading_lines": methods,
        "methods_headings": [lines[n - 1] for n in methods],
        "new_methods_heading_lines": by_role.get("new_methods_heading", []),
        "body_without_terminal_period": [new_of[n] for n in const["BODY_WITHOUT_TERMINAL_PERIOD"]],
        "abstract_line": abstract_line,
        "tables": tables,
        "table_markers": {"begin": TABLE_BEGIN, "end": TABLE_END, "cell_separator": "TAB"},
        "n_lines": len(lines),
    }


if __name__ == "__main__":
    try:
        sys.exit(main())
    except P.InputError as error:
        sys.exit("ERROR: %s" % error)
