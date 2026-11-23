#!/usr/bin/env python3
"""
proposed_inputs.py -- parsers for the two input files of engineer brief 10A.

Paper PONE-D-26-42571, major revision. Written for brief 10A (2026-11-22): the review copy of the
revised paper, built by copy. This module is imported by apply_main_text.py and
apply_supporting_text.py (same folder) and by the scripts of the other parts that need a string of
the two input files (the S13 caption and footnote, the "to confirm" lists).

It reads
    docs/submission/plosone/revision/inputs/MAIN_TEXT_PROPOSED.md
    docs/submission/plosone/revision/inputs/SUPPORTING_TEXT_PROPOSED.md
and returns their entries as plain Python structures. It changes no file.

Rule of the brief that shapes this module: no string of manuscript text is typed into a script.
Every string of manuscript text comes out of an input file here. The literal strings below are the
instruction words of the input files (for example "OLD (occurs once in this paragraph):"), which
are outside their fences and are not manuscript text.

The parsers refuse to guess: a heading or a body line that fits none of the known forms raises
InputError, and the caller applies nothing.

Changed in the third pass of brief 10A (2026-11-22), in one place: the "Add" line of the References
section of the main file. The first and second issues add two references ("Add the two references
below. `[ref A]` is first cited ... and `[ref B]` in the same sentence, after it."); the third issue
adds four, names their order ("Add the four references below, in the order A, B, C, D.") and gives one
such sentence for each pair of tags. The line is now read in that general form: a number word, an
optional order, and one or more sentences that each name two tags. The number word, the order (where
given), the tags named and the number of fences that follow must agree, or InputError is raised. The
line of the second issue is read as before.
"""

import re
from pathlib import Path

ELLIPSIS = chr(0x2026)          # the character that ends a "begins" quotation in the main file
FENCE_OPEN = "~~~text"
FENCE_CLOSE = "~~~"

NUMBER_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
                "six": 6, "seven": 7, "eight": 8, "nine": 9}


class InputError(Exception):
    """An input file does not have the form this module was written for."""


def need(condition, message):
    if not condition:
        raise InputError(message)


def read_text_lines(path):
    """The lines of a UTF-8 text file, without a final empty line. No CR, no BOM."""
    raw = Path(path).read_bytes()
    text = raw.decode("utf-8")
    need("\r" not in text, "%s contains a carriage return" % path)
    need(not text.startswith(chr(0xFEFF)), "%s starts with a byte-order mark" % path)
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines


# ---------------------------------------------------------------------------------------------
# MAIN_TEXT_PROPOSED.md
# ---------------------------------------------------------------------------------------------

H_WHOLE = re.compile(r"^M(\d+) \(review PDF lines? [\d-]+\): replace the whole paragraph$")
H_LINE = re.compile(r"^M(\d+) \(review PDF lines? [\d-]+\): replace the "
                    r"(title|short title|heading|Fig \d+ title)$")
H_FRAG = re.compile(r"^M(\d+) \(review PDF lines? [\d-]+\): replace "
                    r"(one|two|three|four|five|six|seven|eight|nine) fragments?(?: \((.*)\))?$")
H_AFTER = re.compile(r"^After M(\d+): insert (.*)$")
H_TITLEPAGE = re.compile(r"^M(\d+) to M(\d+): title page in the journal's style "
                         r"\(journal requirement 1\)$")
H_UNCHANGED = re.compile(r"^M(\d+) and M(\d+) \(Use of generative AI\): unchanged$")

DECL_UNCHANGED = re.compile(r"^M\d+.* (?:is|are) unchanged\.$")
M_REF = re.compile(r"M(\d+)(?: to M(\d+))?")

BEGINS = re.compile(r"(?:Submitted paragraph begins|Paragraph begins): \"(.*?)" + ELLIPSIS + r"\"")
SUBMITTED_FULL = re.compile(r"Submitted: \"(.*)\"$")

TP_DROP = re.compile(r"^- M(\d+) `([^`]*)` is dropped\.")
TP_AUTHOR = re.compile(r"^- M(\d+) becomes `([^`]*)` with the affiliation number and the "
                       r"corresponding-author asterisk as superscripts \((\S+) and (\S+)\)\.$")
TP_AFFIL = re.compile(r"^- M(\d+) becomes `([^`]*)` \(the number as a superscript\)\.$")
TP_TWO = re.compile(r"^- M(\d+) becomes two lines: `([^`]*)` and `([^`]*)`\.$")

REF_REMOVE = re.compile(r"^- Remove reference (\d+) \(([^)]*)\) and reference (\d+) \(([^)]*)\)\.")
REF_ADD = re.compile(r"^- Add the (two|three|four|five|six|seven|eight|nine) references below"
                     r"(?:, in the order ([A-Z](?:, [A-Z])*))?\. (.*)$")
REF_ADD_PAIR = re.compile(r"`\[ref ([A-Z])\]` is first cited [^`]* and `\[ref ([A-Z])\]` in the same "
                          r"sentence, after it\.")


def _tokenize_main(lines):
    """Split the file into sections and entries; body items are ('text'|'fence', value, line)."""
    sections = []          # {'title', 'line', 'items': [...], 'entries': [...]}
    current_section = None
    current_entry = None
    fence = None           # (start line, [content lines])
    for number, line in enumerate(lines, 1):
        if fence is not None:
            if line == FENCE_CLOSE:
                content = fence[1]
                need(len(content) == 1,
                     "the fence that opens at input line %d holds %d lines, not one"
                     % (fence[0], len(content)))
                target = current_entry if current_entry is not None else current_section
                need(target is not None, "a fence at input line %d stands before any heading"
                     % fence[0])
                target["items"].append(("fence", content[0], fence[0]))
                fence = None
            else:
                fence[1].append(line)
            continue
        if line == FENCE_OPEN:
            fence = (number, [])
            continue
        need(line != FENCE_CLOSE, "a closing fence without an opening one at input line %d" % number)
        if line.startswith("### "):
            need(current_section is not None, "an entry before any section, input line %d" % number)
            current_entry = {"heading": line[4:], "line": number, "items": [],
                             "section": current_section["title"]}
            current_section["entries"].append(current_entry)
            continue
        if line.startswith("## "):
            current_section = {"title": line[3:], "line": number, "items": [], "entries": []}
            sections.append(current_section)
            current_entry = None
            continue
        if line.startswith("# "):
            need(number == 1, "a second top-level heading at input line %d" % number)
            continue
        if line == "":
            continue
        target = current_entry if current_entry is not None else current_section
        if target is None:
            continue        # the two lines under the title, before "How to read this file"
        target["items"].append(("text", line, number))
    need(fence is None, "the file ends inside a fence")
    return sections


def _check_quotes(entry, text_items):
    """The quotations of the submitted text that an entry's 'Source:' line carries."""
    for value, _ in text_items:
        match = BEGINS.search(value)
        if match:
            entry["begins"] = match.group(1)
        match = SUBMITTED_FULL.search(value)
        if match and value.startswith("Source:"):
            entry["submitted_full"] = match.group(1)


def _parse_main_entry(raw):
    heading = raw["heading"]
    items = raw["items"]
    texts = [(v, n) for kind, v, n in items if kind == "text"]
    fences = [(v, n) for kind, v, n in items if kind == "fence"]
    entry = {"heading": heading, "input_line": raw["line"], "section": raw["section"],
             "notes": [v for v, _ in texts]}
    _check_quotes(entry, texts)

    match = H_WHOLE.match(heading)
    if match:
        need(fences, "entry at input line %d has no fence" % raw["line"])
        entry.update(kind="whole", line=int(match.group(1)), paragraphs=[v for v, _ in fences])
        need("begins" in entry, "whole-paragraph entry at input line %d quotes no beginning"
             % raw["line"])
        return entry

    match = H_LINE.match(heading)
    if match:
        need(len(fences) == 1, "line entry at input line %d has %d fences" % (raw["line"], len(fences)))
        entry.update(kind="line", line=int(match.group(1)), what=match.group(2), text=fences[0][0])
        need("submitted_full" in entry, "line entry at input line %d quotes no submitted line"
             % raw["line"])
        return entry

    match = H_FRAG.match(heading)
    if match:
        fragments = []
        fragment = None
        expect = None
        for kind, value, number in items:
            if kind == "text":
                found = re.match(r"^Fragment (\d+): (.*)$", value)
                if found:
                    fragment = {"n": int(found.group(1)), "label": found.group(2),
                                "old": None, "new": None, "deleted": False, "input_line": number}
                    fragments.append(fragment)
                    expect = None
                elif value == "OLD (occurs once in this paragraph):":
                    need(fragment is not None, "OLD before a fragment, input line %d" % number)
                    expect = "old"
                elif value == "NEW:":
                    need(fragment is not None, "NEW before a fragment, input line %d" % number)
                    expect = "new"
                elif value == "NEW: nothing. The old string is deleted.":
                    need(fragment is not None, "NEW before a fragment, input line %d" % number)
                    fragment["new"] = ""
                    fragment["deleted"] = True
                    expect = None
                continue
            need(fragment is not None and expect in ("old", "new"),
                 "a fence that is neither OLD nor NEW at input line %d" % number)
            need(fragment[expect] is None, "a second %s fence at input line %d" % (expect, number))
            fragment[expect] = value
            expect = None
        count = NUMBER_WORDS[match.group(2)]
        need(len(fragments) == count, "entry at input line %d announces %d fragments and has %d"
             % (raw["line"], count, len(fragments)))
        need([f["n"] for f in fragments] == list(range(1, count + 1)),
             "fragments of the entry at input line %d are not numbered 1..%d" % (raw["line"], count))
        for f in fragments:
            need(f["old"], "fragment %d at input line %d has no OLD string" % (f["n"], f["input_line"]))
            need(f["new"] is not None, "fragment %d at input line %d has no NEW string"
                 % (f["n"], f["input_line"]))
        entry.update(kind="fragments", line=int(match.group(1)), fragments=fragments)
        need("begins" in entry, "fragments entry at input line %d quotes no beginning" % raw["line"])
        return entry

    match = H_AFTER.match(heading)
    if match:
        entry.update(kind="after", line=int(match.group(1)), what=match.group(2))
        table_rows = [v for v, _ in texts if v.startswith("|")]
        if table_rows:
            # a title fence, a table in Markdown, a legend fence, in that order
            order = [(kind, v) for kind, v, _ in items if kind == "fence" or v.startswith("|")]
            need(len(fences) == 2 and order[0][0] == "fence" and order[-1][0] == "fence"
                 and all(kind == "text" for kind, _ in order[1:-1]),
                 "the table entry at input line %d is not title fence, table, legend fence"
                 % raw["line"])
            cells = []
            for row in table_rows:
                need(row.startswith("| ") and row.endswith(" |"),
                     "table row is not '| ... |': %r" % row)
                cells.append([c.strip() for c in row[1:-1].split("|")])
            need(all(re.fullmatch(r"-{3,}", c) for c in cells[1]),
                 "the second table row is not the Markdown separator")
            header, body = cells[0], cells[2:]
            need(all(len(r) == len(header) for r in body), "table rows differ in length")
            entry.update(table={"title": fences[0][0], "header": header, "rows": body,
                                "legend": fences[1][0]})
            entry["notes"] = [v for v, _ in texts if not v.startswith("|")]
        else:
            need(fences, "insert entry at input line %d has no fence" % raw["line"])
            entry.update(paragraphs=[v for v, _ in fences])
            entry["subsection"] = entry["what"].startswith("a new subsection")
        return entry

    match = H_TITLEPAGE.match(heading)
    if match:
        entry.update(kind="titlepage", first=int(match.group(1)), last=int(match.group(2)))
        actions = []
        for value, number in texts:
            if not value.startswith("- "):
                continue
            for pattern, name in ((TP_DROP, "drop"), (TP_AUTHOR, "author"),
                                  (TP_AFFIL, "affiliation"), (TP_TWO, "two")):
                found = pattern.match(value)
                if found:
                    actions.append({"action": name, "line": int(found.group(1)),
                                    "groups": list(found.groups()[1:]), "input_line": number})
                    break
            else:
                raise InputError("title-page line of an unknown form at input line %d: %r"
                                 % (number, value))
        need([a["action"] for a in actions] == ["drop", "author", "affiliation", "two"],
             "the title-page entry does not hold the four expected lines")
        entry.update(actions=actions)
        return entry

    match = H_UNCHANGED.match(heading)
    if match:
        need(not fences, "the 'unchanged' entry at input line %d has a fence" % raw["line"])
        entry.update(kind="unchanged", lines=[int(match.group(1)), int(match.group(2))])
        return entry

    raise InputError("entry heading of an unknown form at input line %d: %r" % (raw["line"], heading))


def parse_main(path):
    """Parse MAIN_TEXT_PROPOSED.md. Returns a dict; see the keys at the end."""
    lines = read_text_lines(path)
    sections = _tokenize_main(lines)
    by_title = {s["title"]: s for s in sections}

    entries = []
    for section in sections:
        for raw in section["entries"]:
            entries.append(_parse_main_entry(raw))

    # lines the file names as unchanged (outside the entries' own headings)
    declared_unchanged = []
    for section in sections:
        pools = [section["items"]] + [e["items"] for e in section["entries"]]
        for pool in pools:
            for kind, value, number in pool:
                if kind == "text" and DECL_UNCHANGED.match(value):
                    for found in M_REF.finditer(value):
                        first = int(found.group(1))
                        last = int(found.group(2)) if found.group(2) else first
                        declared_unchanged.append({"first": first, "last": last,
                                                   "input_line": number, "text": value})

    # references
    refs = by_title.get("References")
    need(refs is not None, "no section 'References' in the main file")
    remove, add_order = None, None
    for kind, value, number in refs["items"]:
        if kind != "text":
            continue
        found = REF_REMOVE.match(value)
        if found:
            remove = [(int(found.group(1)), found.group(2)), (int(found.group(3)), found.group(4))]
        found = REF_ADD.match(value)
        if found:
            pairs = REF_ADD_PAIR.findall(found.group(3))
            rest = REF_ADD_PAIR.sub("", found.group(3)).strip()
            need(pairs and not rest,
                 "the 'Add' line of the References section has a part of an unknown form: %r" % rest)
            add_order = [tag for pair in pairs for tag in pair]
            need(len(set(add_order)) == len(add_order),
                 "the 'Add' line of the References section names a tag twice: %s" % add_order)
            need(len(add_order) == NUMBER_WORDS[found.group(1)],
                 "the 'Add' line of the References section says %s references and names %d tags"
                 % (found.group(1), len(add_order)))
            need(found.group(2) is None or found.group(2).split(", ") == add_order,
                 "the 'Add' line of the References section gives the order %s and names the tags %s"
                 % (found.group(2), add_order))
    ref_fences = [v for kind, v, _ in refs["items"] if kind == "fence"]
    need(remove is not None and add_order is not None and len(ref_fences) == len(add_order),
         "the References section does not hold one 'Remove' line, one 'Add' line and one fence for "
         "each reference that the 'Add' line names")
    references = {"remove": remove, "add": dict(zip(add_order, ref_fences)), "add_order": add_order,
                  "instructions": [v for kind, v, _ in refs["items"] if kind == "text"]}

    def numbered(title_prefix):
        found = [s for s in sections if s["title"].startswith(title_prefix)]
        need(len(found) == 1, "expected one section that starts %r, found %d"
             % (title_prefix, len(found)))
        out = []
        for kind, value, number in found[0]["items"]:
            item = re.match(r"^(\d+)\. (.*)$", value) if kind == "text" else None
            if item:
                out.append({"n": int(item.group(1)), "text": item.group(2), "input_line": number})
        return out

    return {
        "path": str(path),
        "n_lines": len(lines),
        "sections": [{"title": s["title"], "line": s["line"]} for s in sections],
        "entries": entries,
        "declared_unchanged": declared_unchanged,
        "references": references,
        "added_while_assembling": numbered("Added while assembling this file"),
        "to_confirm": numbered("To confirm when the review copy is built"),
        "section_titles": [s["title"] for s in sections],
    }


# ---------------------------------------------------------------------------------------------
# SUPPORTING_TEXT_PROPOSED.md
# ---------------------------------------------------------------------------------------------

S_SECTION = re.compile(r"^Section (\d+), lines? (\d+)(?: to (\d+))?(?: \(([^)]*)\))?(?:: (.*))?$")
S_NEWSEC = re.compile(r"^(\d+)\. (.*)$")
S_LINE = re.compile(r"^Line (\d+) \(([^)]*)\): (.*)$")
S_CAPTION = re.compile(r"^(S\d+ (?:Fig|Table|Text))(?: and (S\d+ (?:Fig|Table|Text)))? "
                       r"\(lines? (\d+)(?: and (\d+))?\)(?:, ([^:]*))?(?:: (.*))?$")
SI_LABEL = re.compile(r"^S\d+ (?:Fig|Table|Text)\. ")

LABEL = re.compile(r"(?:(?<=^)|(?<=\n)|(?<= ))(?:[A-Z][A-Za-z ]*, )?[Ss]ubmitted[^:\"\n]*: \""
                   r"|(?:(?<=^)|(?<=\n)|(?<= ))Replace with: \"")
AFTER_INSERT = re.compile(r"^After \"(.*?)\" insert: \"(.*?)\"\. No other change\.$")
APPEND = re.compile(r"^Append one sentence to the caption: \"(.*)\"$")
FROM_TO = re.compile(r"^(Panel [A-Z]), from \"(.*?)\" to \"(.*?)\", replace the whole passage with: "
                     r"\"(.*)\"$")
PANEL_UNCHANGED = re.compile(r" Panel ([A-Z]) is unchanged\.$")
CAPTION_RULE = re.compile(r"One rule applies to every supporting caption: \"(.*?)\" becomes "
                          r"\"(.*?)\", with the plural and the word order adjusted to the sentence\.")


def _blocks(lines, first, last):
    """Blocks of consecutive non-empty lines in lines[first-1:last], with their line numbers."""
    blocks, current = [], None
    for number in range(first, last + 1):
        line = lines[number - 1]
        if line == "" or line == "---":
            current = None
            continue
        if current is None:
            current = {"line": number, "lines": []}
            blocks.append(current)
        current["lines"].append(line)
    return blocks


def _quoted_changes(block_lines):
    """The 'Submitted: "..."' / 'Replace with: "..."' pairs of an entry body, in order."""
    text = "\n".join(block_lines)
    labels = list(LABEL.finditer(text))
    values = []
    for index, label in enumerate(labels):
        end = labels[index + 1].start() if index + 1 < len(labels) else len(text)
        segment = text[label.end():end].rstrip()
        if segment.endswith(".") and segment[:-1].endswith("\""):
            segment = segment[:-1]
        need(segment.endswith("\""), "a quotation that does not close: %r" % segment[-60:])
        kind = "replace" if label.group(0).startswith("Replace with") else "submitted"
        values.append((kind, segment[:-1], label.group(0)[:-3]))
    need(len(values) % 2 == 0 and all(values[i][0] == "submitted" and values[i + 1][0] == "replace"
                                      for i in range(0, len(values), 2)),
         "the quotations do not alternate 'Submitted' and 'Replace with': %r"
         % [v[0] for v in values])
    return [{"label": values[i][2], "submitted": values[i][1], "replace": values[i + 1][1]}
            for i in range(0, len(values), 2)]


def _classify_body(entry, blocks):
    """Decide what an entry's body asks for. Fills entry['changes'] / ['paragraphs'] / ..."""
    flat = [line for block in blocks for line in block["lines"]]
    entry["body_blocks"] = [block["lines"] for block in blocks]
    has_quoted = any(re.search(r"[Ss]ubmitted[^:\"\n]*: \"", line) for line in flat)
    special = []
    rest = []
    for line in flat:
        found = FROM_TO.match(line)
        if found:
            special.append({"form": "from_to", "label": found.group(1), "from": found.group(2),
                            "to": found.group(3), "replace": found.group(4)})
            continue
        found = AFTER_INSERT.match(line)
        if found:
            special.append({"form": "after_insert", "anchor": found.group(1),
                            "insert": found.group(2)})
            continue
        found = APPEND.match(line)
        if found:
            special.append({"form": "append", "sentence": found.group(1)})
            continue
        rest.append(line)
    if has_quoted or special:
        entry["action"] = "changes"
        entry["changes"] = _quoted_changes(rest) if has_quoted else []
        entry["special"] = special
        if not has_quoted:
            need(not rest, "text beside a special form that is neither: %r" % rest)
        return
    if flat and flat[0].startswith("No change to the caption."):
        entry["action"] = "none"
        entry["instruction"] = " ".join(flat)
        return
    entry["action"] = "rewrite"
    entry["paragraph_blocks"] = [block["lines"] for block in blocks]


def parse_supporting(path):
    """Parse SUPPORTING_TEXT_PROPOSED.md. Returns a dict; see the keys at the end."""
    lines = read_text_lines(path)
    tops = [(n, line[2:]) for n, line in enumerate(lines, 1) if line.startswith("# ")]
    need(tops and tops[0][0] == 1, "the file does not start with a top-level heading")
    parts = []
    for index, (number, title) in enumerate(tops):
        last = tops[index + 1][0] - 1 if index + 1 < len(tops) else len(lines)
        parts.append({"title": title, "first": number, "last": last})

    def part(prefix):
        found = [p for p in parts if p["title"].startswith(prefix)]
        need(len(found) == 1, "expected one part that starts %r, found %d" % (prefix, len(found)))
        return found[0]

    def entries_of(p):
        heads = [n for n in range(p["first"] + 1, p["last"] + 1) if lines[n - 1].startswith("## ")]
        out = []
        for index, number in enumerate(heads):
            last = heads[index + 1] - 1 if index + 1 < len(heads) else p["last"]
            sub = [n for n in range(number + 1, last + 1) if lines[n - 1].startswith("### ")]
            body_last = sub[0] - 1 if sub else last
            out.append({"heading": lines[number - 1][3:], "input_line": number,
                        "blocks": _blocks(lines, number + 1, body_last),
                        "sub": [(lines[n - 1][4:], _blocks(lines, n + 1,
                                 (sub[i + 1] - 1) if i + 1 < len(sub) else last))
                                for i, n in enumerate(sub)]})
        intro = _blocks(lines, p["first"] + 1, (heads[0] - 1) if heads else p["last"])
        return intro, out

    def numbered(blocks):
        out = []
        for block in blocks:
            for line in block["lines"]:
                item = re.match(r"^(\d+)\. (.*)$", line)
                if item:
                    out.append({"n": int(item.group(1)), "text": item.group(2)})
        return out

    to_confirm = []     # {'list': name, 'n', 'text'}

    # --- S1 Text, the two parts keyed to submitted lines ---
    s1_entries = []
    for prefix, name in (("S1 Text, proposed in full: sections 1 to 7", "S1 Text sections 1 to 7"),
                         ("S1 Text, proposed in full: sections 8 to 13", "S1 Text sections 8 to 13")):
        _, raw_entries = entries_of(part(prefix))
        for raw in raw_entries:
            if raw["heading"].startswith("To confirm"):
                for item in numbered(raw["blocks"]):
                    to_confirm.append(dict(item, list=name))
                continue
            found = S_SECTION.match(raw["heading"])
            need(found, "S1 Text entry heading of an unknown form at input line %d: %r"
                 % (raw["input_line"], raw["heading"]))
            entry = {"heading": raw["heading"], "input_line": raw["input_line"], "file": "S1_Text.txt",
                     "section": int(found.group(1)), "first": int(found.group(2)),
                     "last": int(found.group(3)) if found.group(3) else int(found.group(2)),
                     "topic": found.group(4), "comment": found.group(5), "part": name}
            _classify_body(entry, raw["blocks"])
            s1_entries.append(entry)

    # --- new sections and S2 Text ---
    new_part = part("S1 Text, proposed in full: new sections")
    new_intro, raw_entries = entries_of(new_part)
    new_sections = []
    for raw in raw_entries:
        found = S_NEWSEC.match(raw["heading"])
        need(found, "new-section heading of an unknown form at input line %d: %r"
             % (raw["input_line"], raw["heading"]))
        body = [line for block in raw["blocks"] for line in block["lines"]]
        need(len(body) == 1, "new section %s holds %d paragraphs, not one"
             % (found.group(1), len(body)))
        new_sections.append({"heading": raw["heading"], "input_line": raw["input_line"],
                             "number": int(found.group(1)), "title": found.group(2),
                             "paragraph": body[0]})

    s2_part = part("S2 Text")
    _, raw_entries = entries_of(s2_part)
    s2_entries = []
    for raw in raw_entries:
        found = S_LINE.match(raw["heading"])
        need(found, "S2 Text entry heading of an unknown form at input line %d: %r"
             % (raw["input_line"], raw["heading"]))
        entry = {"heading": raw["heading"], "input_line": raw["input_line"], "file": "S2_Text.txt",
                 "first": int(found.group(1)), "last": int(found.group(1)),
                 "topic": found.group(2), "comment": found.group(3), "part": "S2 Text"}
        _classify_body(entry, raw["blocks"])
        s2_entries.append(entry)

    third = [p for p in parts if p["title"].startswith("To confirm")]
    need(len(third) == 1, "expected one top-level 'To confirm' part, found %d" % len(third))
    for item in numbered(_blocks(lines, third[0]["first"] + 1, third[0]["last"])):
        to_confirm.append(dict(item, list="S1 Text sections 15 to 23 and S2 Text"))

    # --- captions ---
    cap_part = part("Supporting captions, proposed in full")
    intro, raw_entries = entries_of(cap_part)
    intro_text = " ".join(line for block in intro for line in block["lines"])
    rule = CAPTION_RULE.search(intro_text)
    need(rule, "the captions part does not state its rule on the phrase")
    caption_entries = []
    footnote = None
    for raw in raw_entries:
        if raw["heading"].startswith("To confirm"):
            for item in numbered(raw["blocks"]):
                to_confirm.append(dict(item, list="Supporting captions"))
            continue
        if raw["heading"] == "New supporting tables":
            body = [line for block in raw["blocks"] for line in block["lines"]]
            need(all(SI_LABEL.match(line) for line in body),
                 "a paragraph under 'New supporting tables' does not start with a label")
            caption_entries.append({"heading": raw["heading"], "input_line": raw["input_line"],
                                    "action": "new_captions", "paragraphs": body,
                                    "part": "Supporting captions"})
            continue
        found = S_CAPTION.match(raw["heading"])
        need(found, "caption entry heading of an unknown form at input line %d: %r"
             % (raw["input_line"], raw["heading"]))
        entry = {"heading": raw["heading"], "input_line": raw["input_line"],
                 "file": "manuscript_combined.txt", "item": found.group(1),
                 "second_item": found.group(2), "first": int(found.group(3)),
                 "last": int(found.group(4)) if found.group(4) else int(found.group(3)),
                 "qualifier": found.group(5), "comment": found.group(6),
                 "part": "Supporting captions"}
        _classify_body(entry, raw["blocks"])
        caption_entries.append(entry)
        for title, blocks in raw["sub"]:
            need(title == "Footnote of S13 Table", "an unexpected sub-heading: %r" % title)
            footnote = [line for block in blocks for line in block["lines"]]

    need(footnote is not None, "the captions part holds no footnote of S13 Table")
    return {
        "path": str(path),
        "n_lines": len(lines),
        "parts": parts,
        "s1_entries": s1_entries,
        "new_sections": new_sections,
        "new_sections_intro": [line for block in new_intro for line in block["lines"]],
        "s2_entries": s2_entries,
        "caption_entries": caption_entries,
        "caption_rule": {"old": rule.group(1), "new": rule.group(2)},
        "s13_footnote": footnote,
        "to_confirm": to_confirm,
    }


if __name__ == "__main__":      # a summary of what the parsers find; writes nothing
    import sys
    here = Path(__file__).resolve().parent
    inputs = here.parent.parent / "inputs"
    main = parse_main(inputs / "MAIN_TEXT_PROPOSED.md")
    kinds = {}
    for e in main["entries"]:
        kinds[e["kind"]] = kinds.get(e["kind"], 0) + 1
    print("MAIN: %d lines, %d entries: %s" % (main["n_lines"], len(main["entries"]), kinds))
    print("  OLD strings: %d (deleted: %d)" % (
        sum(len(e["fragments"]) for e in main["entries"] if e["kind"] == "fragments"),
        sum(f["deleted"] for e in main["entries"] if e["kind"] == "fragments" for f in e["fragments"])))
    print("  to confirm: %d; added while assembling: %d; declared unchanged: %d statements"
          % (len(main["to_confirm"]), len(main["added_while_assembling"]),
             len(main["declared_unchanged"])))
    sup = parse_supporting(inputs / "SUPPORTING_TEXT_PROPOSED.md")
    pairs = sum(len(e.get("changes", [])) for e in sup["s1_entries"] + sup["s2_entries"]
                + sup["caption_entries"])
    special = sum(len(e.get("special", [])) for e in sup["s1_entries"] + sup["s2_entries"]
                  + sup["caption_entries"])
    print("SUPPORTING: %d lines; S1 Text entries %d; new sections %d; S2 Text entries %d; "
          "caption entries %d" % (sup["n_lines"], len(sup["s1_entries"]), len(sup["new_sections"]),
                                  len(sup["s2_entries"]), len(sup["caption_entries"])))
    print("  'Submitted'/'Replace with' pairs: %d; other forms: %d; to confirm: %d; "
          "footnote items: %d" % (pairs, special, len(sup["to_confirm"]), len(sup["s13_footnote"])))
    sys.exit(0)
