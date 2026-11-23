#!/usr/bin/env python3
"""
check_revised_texts.py -- a second reading of the three revised texts (brief 10A, Parts 1 and 2).

Paper PONE-D-26-42571, major revision, 2026-11-22. It changes no text. It rebuilds, in its own way,
the lines that the two input files ask for and then accounts for every line of each revised file:

  * every line of a revised file must be an empty line, a banner or rule line, a table marker, a
    line of the submitted file that no entry names, or a line that an entry asks for;
  * every line that an entry asks for must stand in the revised file exactly once;
  * the lines must stand in the order of the submitted file;
  * the reference list must be the submitted list less the removed references plus the new ones,
    numbered in the order of first citation.

Where it differs from the two apply scripts: fragments and phrase changes are rebuilt one after
another with str.replace (the apply scripts replace located spans in one pass); the citations of
the revised manuscript are first mapped BACK to the submitted numbers with reference_map.csv, so
that a revised line can be compared with the text of an input file as that file gives it; the
order of first citation is counted again from the mapped-back text.

It shares with them the parser of the two input files (proposed_inputs.py) and the table markers,
which it reads from manuscript_structure.json.

Reads the two input files, the three submitted texts, the three revised texts, reference_map.csv,
manuscript_structure.json and apply_supporting_text.entries.json (for the form of the two new
references in S1 Text). Writes docs/submission/plosone/revision/text/check_revised_texts.log.

Usage:  .venv/bin/python -I -B docs/submission/plosone/revision/text/src/check_revised_texts.py
Exit status 0 when every check passes; 1 otherwise.
"""

import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import proposed_inputs as P     # noqa: E402  (same folder)

TEXT = HERE.parent
REV = TEXT.parent
PLOS = REV.parent
REPO = PLOS.parent.parent.parent
OUT_LOG = TEXT / "check_revised_texts.log"

EN_DASH = chr(0x2013)
SUP_ONE = chr(0x00B9)
BRACKET = re.compile(r"\[(\d+(?:[,%s-]\d+)*)\]" % EN_DASH)
TOKEN = re.compile(r"\[(\d+(?:[,%s-]\d+)*)\]|\[ref ([A-Z])\]" % EN_DASH)
NUMBERED = re.compile(r"^(\d+)\. (.*)$")
SI_LABEL = re.compile(r"^S\d+ (?:Fig|Table|Text)\. ")

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    return bool(ok)


def one_replace(text, old, new, what):
    if text.count(old) != 1:
        raise P.InputError("%s: the string occurs %d times: %r" % (what, text.count(old), old[:80]))
    return text.replace(old, new)


def manuscript():
    sub = [None] + P.read_text_lines(PLOS / "manuscript_combined.txt")
    rev = [None] + P.read_text_lines(TEXT / "manuscript_combined.txt")
    main = P.parse_main(REV / "inputs" / "MAIN_TEXT_PROPOSED.md")
    supp = P.parse_supporting(REV / "inputs" / "SUPPORTING_TEXT_PROPOSED.md")
    structure = json.loads((TEXT / "manuscript_structure.json").read_text(encoding="utf-8"))
    rule = structure["rule_line_text"]
    marks = structure["table_markers"]

    inverse = {}
    with (TEXT / "reference_map.csv").open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["new_number"]:
                old = row["old_number"]
                inverse[int(row["new_number"])] = int(old) if old.isdigit() else old

    banners = {b["line"]: b for b in structure["banners"]}
    ref_banner = [n for n, b in banners.items() if b["submitted"] == "REFERENCES"][0]
    si_banner = max(banners)
    sub_banners = [i for i in range(2, len(sub) - 1) if sub[i - 1] == rule and sub[i + 1] == rule]
    sub_ref = [i for i in sub_banners if sub[i] == "REFERENCES"][0]
    sub_si = max(sub_banners)

    def back(line):
        def swap(match):
            olds = []
            for part in match.group(1).split(","):
                bounds = [int(x) for x in re.split("[%s-]" % EN_DASH, part)]
                olds.extend(inverse[v] for v in range(bounds[0], bounds[-1] + 1))
            if any(isinstance(o, str) for o in olds):
                if len(olds) != 1:
                    raise P.InputError("a bracket mixes a new reference with others: %s" % match.group(0))
                return "[%s]" % olds[0]
            return "[" + ",".join(str(o) for o in olds) + "]"
        return BRACKET.sub(swap, line)

    rule_old, rule_new = supp["caption_rule"]["old"], supp["caption_rule"]["new"]
    word = rule_new.split(" ", 1)[0]

    def phrase(text):
        return text.replace(rule_old + "s", rule_new.replace(word, word + "s", 1)).replace(rule_old, rule_new)

    expected = []       # (anchor, text, entry label)
    named = set()       # submitted lines that an entry replaces or drops
    for index, entry in enumerate(main["entries"], 1):
        label = "main entry %d (%s)" % (index, entry["heading"][:40])
        kind = entry["kind"]
        if kind == "whole":
            named.add(entry["line"])
            for k, paragraph in enumerate(entry["paragraphs"]):
                expected.append((entry["line"] + k * 0.001, paragraph, label))
        elif kind == "line":
            named.add(entry["line"])
            expected.append((entry["line"], entry["text"], label))
        elif kind == "fragments":
            named.add(entry["line"])
            text = sub[entry["line"]]
            for fragment in entry["fragments"]:
                if text.count(fragment["old"]) != 1:
                    # an earlier NEW string may hold a later OLD string; say so instead of guessing
                    raise P.InputError("%s, fragment %d: after the earlier fragments the OLD string "
                                       "occurs %d times" % (label, fragment["n"], text.count(fragment["old"])))
                text = text.replace(fragment["old"], fragment["new"])
            expected.append((entry["line"], text, label))
        elif kind == "after":
            base = entry["line"] + 0.5 + index * 0.0001
            if "table" in entry:
                table = entry["table"]
                rows = [table["title"], marks["begin"], "\t".join(table["header"])]
                rows += ["\t".join(r) for r in table["rows"]] + [marks["end"], table["legend"]]
                for k, text in enumerate(rows):
                    expected.append((base + k * 0.000001, text, label))
            else:
                for k, paragraph in enumerate(entry["paragraphs"]):
                    expected.append((base + k * 0.000001, paragraph, label))
        elif kind == "titlepage":
            actions = {a["action"]: a for a in entry["actions"]}
            name, number, star = actions["author"]["groups"]
            named.update(a["line"] for a in entry["actions"])
            expected.append((actions["author"]["line"], name + number + star, label))
            expected.append((actions["affiliation"]["line"], actions["affiliation"]["groups"][0], label))
            expected.append((actions["two"]["line"], actions["two"]["groups"][0], label))
            expected.append((actions["two"]["line"] + 0.001, actions["two"]["groups"][1], label))

    for index, entry in enumerate(supp["caption_entries"], 1):
        label = "caption entry %d (%s)" % (index, entry["heading"][:40])
        action = entry["action"]
        if action == "none":
            continue
        if action == "new_captions":
            numbers = [int(p.split(" ", 1)[0][1:]) for p in entry["paragraphs"]]
            previous = "S%d " % (min(numbers) - 1)
            anchor = [i for i in range(sub_si, len(sub)) if sub[i].startswith(previous)
                      and SI_LABEL.match(sub[i])][0] + 1
            for k, paragraph in enumerate(entry["paragraphs"]):
                cut = paragraph.index(". ", SI_LABEL.match(paragraph).end())
                expected.append((anchor + 0.5 + k * 0.001, phrase(paragraph[:cut + 1]), label))
                expected.append((anchor + 0.5 + k * 0.001 + 0.0001, phrase(paragraph[cut + 2:]), label))
            continue
        lines = list(range(entry["first"], entry["last"] + 1))
        if action == "changes":
            texts = {n: sub[n] for n in lines}
            for change in entry["changes"]:
                holders = [n for n in lines if texts[n].count(change["submitted"]) == 1]
                if len(holders) != 1:
                    raise P.InputError("%s: a Submitted string is not found once" % label)
                texts[holders[0]] = texts[holders[0]].replace(change["submitted"], change["replace"])
            for special in entry["special"]:
                n = lines[0]
                if special["form"] == "from_to":
                    start = texts[n].index(special["from"])
                    end = texts[n].index(special["to"]) + len(special["to"])
                    texts[n] = texts[n][:start] + special["replace"] + texts[n][end:]
                elif special["form"] == "append":
                    texts[n] = texts[n] + " " + special["sentence"]
            for n in lines:
                if texts[n] != sub[n]:
                    named.add(n)
                    expected.append((n, phrase(texts[n]), label))
        elif action == "rewrite":
            flat = [line for block in entry["paragraph_blocks"] for line in block]
            panel = re.fullmatch(r"panel ([A-Z])", entry["qualifier"] or "")
            if panel:
                n = lines[0]
                nxt = chr(ord(panel.group(1)) + 1)
                tail = " Panel %s is unchanged." % nxt
                if not flat[0].endswith(tail):
                    raise P.InputError("%s: the panel entry does not end with its instruction" % label)
                text = flat[0][:-len(tail)] + sub[n][sub[n].index(" (%s) " % nxt):]
                named.add(n)
                expected.append((n, phrase(text), label))
            else:
                named.update(lines)
                for k, text in enumerate(flat):
                    expected.append((lines[0] + k * 0.001, phrase(text), label))

    # ---- account for every line of the revised file ----
    pool = Counter(text for _, text, _ in expected)
    anchors = {}
    for anchor, text, label in expected:
        anchors.setdefault(text, []).append((anchor, label))
    unchanged = {}
    for i in range(1, len(sub)):
        if sub[i] and sub[i] != rule and i not in sub_banners and i not in named \
                and not (sub_ref < i < sub_si - 1):
            text = phrase(sub[i]) if i > sub_si else sub[i]
            unchanged.setdefault(text, []).append(i)
    unexplained, order, used_unchanged = [], [], set()
    ref_lines = []
    for n in range(1, len(rev)):
        text = rev[n]
        if text == "" or text == rule:
            continue
        if n in banners:
            ok = text == banners[n]["revised"] and text in (banners[n]["submitted"],
                                                            banners[n]["submitted"].capitalize())
            if not ok:
                unexplained.append((n, "a banner that is not the submitted one in sentence case"))
            continue
        if ref_banner < n < si_banner - 1:
            ref_lines.append((n, text))
            continue
        mapped = back(text)
        if n in (structure["title_page"]["author"], structure["title_page"]["affiliation"]):
            mapped = mapped.replace(SUP_ONE, "1")
        if pool.get(mapped, 0) > 0:
            pool[mapped] -= 1
            order.append((anchors[mapped].pop(0)[0], n))
            continue
        if mapped in unchanged and unchanged[mapped]:
            i = unchanged[mapped].pop(0)
            used_unchanged.add(i)
            order.append((i, n))
            continue
        unexplained.append((n, text[:90]))
    check("manuscript: every line of the revised file is accounted for", not unexplained,
          "%d not accounted for: %s" % (len(unexplained), unexplained[:6]) if unexplained
          else "%d lines of text besides the reference list" % len(order))
    missing = [(text[:70], count) for text, count in pool.items() if count > 0]
    check("manuscript: every line that an entry asks for stands in the revised file once",
          not missing, "%d missing: %s" % (len(missing), missing[:4]) if missing
          else "%d lines from %d main entries and %d caption entries"
          % (len(expected), len(main["entries"]), len(supp["caption_entries"])))
    lost = sorted(i for texts in unchanged.values() for i in texts)
    check("manuscript: every submitted line that no entry names stands in the revised file",
          not lost, "missing submitted lines: %s" % lost if lost else "%d lines" % len(used_unchanged))
    disorder = [(a, n) for (a, n), (b, m) in zip(order, order[1:]) if b < a]
    check("manuscript: the lines stand in the order of the submitted file", not disorder,
          "%s" % disorder[:5] if disorder else "")

    # ---- references ----
    removed = [number for number, _ in main["references"]["remove"]]
    sub_refs = {}
    for i in range(sub_ref + 2, sub_si - 1):
        found = NUMBERED.match(sub[i]) if sub[i] and sub[i] != rule else None
        if found:
            sub_refs[int(found.group(1))] = found.group(2)
    want = {old: text for old, text in sub_refs.items() if old not in removed}
    for tag, text in main["references"]["add"].items():
        want["ref %s" % tag] = text
    got = [(int(NUMBERED.match(text).group(1)), NUMBERED.match(text).group(2)) for _, text in ref_lines]
    check("manuscript: the revised list is the submitted list less %s plus the %d new references"
          % (removed, len(main["references"]["add"])),
          Counter(text for _, text in got) == Counter(want.values()),
          "%d references" % len(got))
    first = []
    for n in range(1, len(rev)):
        if ref_banner < n < si_banner - 1:
            continue
        for match in TOKEN.finditer(back(rev[n])):
            if match.group(2):
                ids = ["ref %s" % match.group(2)]
            else:
                ids = []
                for part in match.group(1).split(","):
                    bounds = [int(x) for x in re.split("[%s-]" % EN_DASH, part)]
                    ids.extend(range(bounds[0], bounds[-1] + 1))
            for ident in ids:
                if ident not in first:
                    first.append(ident)
    numbered_right = [number for number, _ in got] == list(range(1, len(got) + 1)) and \
        all(want.get(first[number - 1]) == text for number, text in got) and len(first) == len(got)
    check("manuscript: the list is numbered in the order of first citation, counted again here",
          numbered_right, "order of first citation, in submitted numbers: %s" % first)
    left = [n for n in range(1, len(rev)) if "[ref" in rev[n]]
    check("manuscript: no '[ref' left", not left, "%s" % left if left else "")
    return len(rev) - 1


def supporting(name, entries, new_sections, rendered):
    sub = [None] + P.read_text_lines(PLOS / name)
    rev = [None] + P.read_text_lines(TEXT / name)
    expected, named = [], set()
    for index, entry in enumerate(entries, 1):
        label = "%s entry %d" % (name, index)
        lines = list(range(entry["first"], entry["last"] + 1))
        if entry["action"] == "rewrite":
            blocks = entry["paragraph_blocks"]
            if len(lines) == 1:
                named.add(lines[0])
                expected.append((lines[0], blocks[0][0], label))
            else:
                proposed = []
                for k, block in enumerate(blocks):
                    if k:
                        proposed.append("")
                    proposed.extend(block)
                if len(proposed) != len(lines):
                    raise P.InputError("%s: %d lines for a range of %d" % (label, len(proposed), len(lines)))
                for n, text in zip(lines, proposed):
                    if text:
                        named.add(n)
                        expected.append((n, text, label))
        else:
            text = sub[lines[0]]
            for change in entry["changes"]:
                text = one_replace(text, change["submitted"], change["replace"], label)
            for special in entry["special"]:
                text = one_replace(text, special["anchor"], special["anchor"] + special["insert"], label)
            named.add(lines[0])
            expected.append((lines[0], text, label))
    for k, section in enumerate(new_sections):
        expected.append((len(sub) + k, section["heading"], "new section %d" % section["number"]))
        expected.append((len(sub) + k + 0.5, section["paragraph"], "new section %d" % section["number"]))
    fixed = []
    for anchor, text, label in expected:
        for tag, form in rendered.items():
            text = text.replace(tag, form)
        fixed.append((anchor, text, label))
    pool = Counter(text for _, text, _ in fixed)
    anchors = {}
    for anchor, text, _ in fixed:
        anchors.setdefault(text, []).append(anchor)
    unchanged = {}
    for i in range(1, len(sub)):
        if sub[i] and i not in named:
            unchanged.setdefault(sub[i], []).append(i)
    unexplained, order = [], []
    for n in range(1, len(rev)):
        text = rev[n]
        if text == "":
            continue
        if pool.get(text, 0) > 0:
            pool[text] -= 1
            order.append((anchors[text].pop(0), n))
        elif text in unchanged and unchanged[text]:
            order.append((unchanged[text].pop(0), n))
        else:
            unexplained.append((n, text[:90]))
    check("%s: every line of the revised file is accounted for" % name, not unexplained,
          "%s" % unexplained[:5] if unexplained else "%d lines of text" % len(order))
    missing = [(text[:70], count) for text, count in pool.items() if count > 0]
    check("%s: every line that an entry asks for stands in the revised file once" % name, not missing,
          "%s" % missing[:4] if missing else "%d lines" % len(fixed))
    lost = sorted(i for texts in unchanged.values() for i in texts)
    check("%s: every submitted line that no entry names stands in the revised file" % name, not lost,
          "%s" % lost if lost else "")
    disorder = [(a, n) for (a, n), (b, m) in zip(order, order[1:]) if b < a]
    check("%s: the lines stand in the order of the submitted file" % name, not disorder,
          "%s" % disorder[:5] if disorder else "")
    left = [n for n in range(1, len(rev)) if "[ref" in rev[n]]
    check("%s: no '[ref' left" % name, not left, "%s" % left if left else "")
    return len(rev) - 1


def dashes_and_brackets():
    """Added in the second pass of brief 10A (Part 1, step 3): em dashes and square brackets in the three files.

    A square bracket that is not a citation and does not stand in the submitted file was brought in by an entry:
    it is a placeholder still to be filled, and none may remain. An em dash is not allowed in the manuscript (the
    DOCX builder stops on one); in S1 Text and S2 Text an em dash is reported, and the check is that none was
    brought in by an entry, that is, that each stands with the words around it in the submitted file.
    """
    em_dash = chr(0x2014)
    any_bracket = re.compile(r"\[[^\]\n]*\]")
    for name in ("manuscript_combined.txt", "S1_Text.txt", "S2_Text.txt"):
        sub = (PLOS / name).read_text(encoding="utf-8")
        rev_lines = [None] + (TEXT / name).read_text(encoding="utf-8").split("\n")
        placeholders, kept, dashes, brought = [], {}, [], []
        for n in range(1, len(rev_lines)):
            line = rev_lines[n]
            for found in any_bracket.finditer(line):
                text = found.group(0)
                if BRACKET.fullmatch(text):
                    continue
                if text in sub:
                    kept[text] = kept.get(text, 0) + 1
                else:
                    placeholders.append("line %d: %s" % (n, text))
            at = line.find(em_dash)
            while at >= 0:
                dashes.append(n)
                if line[max(0, at - 12):at + 13] not in sub:
                    brought.append("line %d: ...%s..." % (n, line[max(0, at - 30):at + 31]))
                at = line.find(em_dash, at + 1)
        check("%s: no square bracket that an entry brought in is left (a placeholder)" % name, not placeholders,
              "; ".join(placeholders) if placeholders else
              "brackets that are not citations and stand in the submitted file too: %s"
              % (", ".join("%s x%d" % kv for kv in sorted(kept.items())) or "none"))
        if name == "manuscript_combined.txt":
            check("%s: no em dash" % name, not dashes, "lines %s" % dashes if dashes else "0 found")
        else:
            check("%s: no em dash brought in by an entry" % name, not brought,
                  "; ".join(brought) if brought else
                  "%d in the file, at lines %s, each with the words around it as in the submitted file (which has %d)"
                  % (len(dashes), sorted(set(dashes)), sub.count(em_dash)))


def strings_that_stand_nowhere():
    """Added in the third pass of brief 10A (Part 1, step 4): a string that the main input file says stands nowhere.

    Point 1 of the list 'To confirm when the review copy is built' of the third issue of the main input file names
    a string of the earlier wording and says that it stands nowhere in the revised manuscript, in S1 Text or in
    S2 Text. The string is read from that point (it is not typed here) and counted in the three revised files. An
    issue of the input file that names no such string adds no check.
    """
    main = P.parse_main(REV / "inputs" / "MAIN_TEXT_PROPOSED.md")
    named = []
    for point in main["to_confirm"]:
        named += re.findall(r'the string "([^"]+)" stands nowhere', point["text"])
    for string in named:
        counts = [(name, (TEXT / name).read_text(encoding="utf-8").count(string))
                  for name in ("manuscript_combined.txt", "S1_Text.txt", "S2_Text.txt")]
        check("the string %r, which the main input file says stands nowhere, stands 0 times in the three files"
              % string, all(n == 0 for _, n in counts), "; ".join("%s %d" % item for item in counts))


def main():
    supp = P.parse_supporting(REV / "inputs" / "SUPPORTING_TEXT_PROPOSED.md")
    places = json.loads((TEXT / "apply_supporting_text.entries.json").read_text(encoding="utf-8"))
    rendered = {}
    for name, found in places["reference_places"].items():
        for place in found:
            rendered[place["tag"]] = place["rendered"]
    counts = {"manuscript_combined.txt": manuscript(),
              "S1_Text.txt": supporting("S1_Text.txt", supp["s1_entries"], supp["new_sections"], rendered),
              "S2_Text.txt": supporting("S2_Text.txt", supp["s2_entries"], [], {})}
    dashes_and_brackets()
    strings_that_stand_nowhere()
    log = ["check_revised_texts.log",
           "Engineer brief 10A, Parts 1 and 2, and Part 1 of its second and third passes. Written by "
           "docs/submission/plosone/revision/text/src/check_revised_texts.py: a second reading of the three "
           "revised texts.",
           "Revised files read: " + "; ".join("%s (%d lines)" % item for item in counts.items()), ""]
    for name, ok, detail in results:
        log.append("  %s: %s%s" % ("pass" if ok else "FAIL", name, " (%s)" % detail if detail else ""))
    failed = [r for r in results if not r[1]]
    log.append("")
    log.append("%d checks, %d failed." % (len(results), len(failed)))
    OUT_LOG.write_text("\n".join(log) + "\n", encoding="utf-8")
    print("\n".join(log[2:]))
    return 1 if failed else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except P.InputError as error:
        sys.exit("ERROR: %s" % error)
