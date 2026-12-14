#!/usr/bin/env python3
"""Brief 10B, Step 7.4: the marked-up DOCX checked on its runs.

Reads, and builds nothing:
    docs/submission/plosone/upload/CellWarp_PLOSONE_manuscript_tracked_changes.docx   the marked-up DOCX
    docs/submission/plosone/upload/CellWarp_PLOSONE_manuscript.docx                   the clean DOCX
    docs/submission/plosone/manuscript_combined.txt at commit 4b2d14b (git show)      the manuscript as submitted
    docs/submission/plosone/revision/review/src/build_manuscript_docx_review.py       the superscript map; the
                                                                                      functions copied
    docs/submission/plosone/revision/review/src/build_markup_docx.py                  the copies
Writes brief10b_step7_markup_check.txt beside this file.

A run of the marked-up file is struck (struck through, red), added (underlined, blue) or unchanged (neither).
The first paragraph, the line that Step 7.2 of the brief gives, is left out of both comparisons.

Comparison 1. The unchanged and the added runs, in order, against the text of the clean DOCX, paragraph by
paragraph and cell by cell. Two things are allowed for, and counted: the marked-up file writes a superscript as
the character of the text file where the clean DOCX has a superscript run (the map SUPERSCRIPT of the builder
is applied to the marked-up side), and it sets the title and the legend of a caption as two paragraphs where
the clean DOCX joins them with one blank.

Comparison 2. The unchanged and the struck runs, in order, against the lines of text of the manuscript as
submitted: every line that is not empty, not a rule line, and not the line between the first two rule lines,
which only marks the title page and is printed in neither DOCX. The marked-up file does not keep the paragraph
boundaries of the submitted text, so the comparison is on the words (split at blanks). It is made three times:
on the whole text; on the text before and after the reference list; and inside the reference list line by
line, since the marked-up file lists the references in the order of the revised list.

Exit status 0 if comparison 1 holds, if comparison 2 holds outside the reference list in order, and if every
submitted reference is given back exactly once; 1 otherwise.
"""
import ast
import hashlib
import subprocess
import sys
import zipfile
from collections import Counter
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.shared import RGBColor
from docx.table import Table
from docx.text.paragraph import Paragraph

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).with_name("brief10b_step7_markup_check.txt")
PLOS = "docs/submission/plosone/"
MARKED = PLOS + "upload/CellWarp_PLOSONE_manuscript_tracked_changes.docx"
CLEAN = PLOS + "upload/CellWarp_PLOSONE_manuscript.docx"
SUBMITTED = PLOS + "manuscript_combined.txt"
SUBMITTED_COMMIT = "4b2d14b"
BUILDER = PLOS + "revision/review/src/build_manuscript_docx_review.py"
MARKUP_BUILDER = PLOS + "revision/review/src/build_markup_docx.py"
NOTE = ("Changes from the submitted manuscript: deleted text is struck through in red; added text is "
        "underlined in blue.")
RED, BLUE = RGBColor(0xC0, 0x00, 0x00), RGBColor(0x00, 0x32, 0xC8)
COPIED = ("LNNUMTYPE_SUCCESSORS", "COLS_SUCCESSORS", "add_page_field", "configure_section")


def md5(data):
    return hashlib.md5(data).hexdigest()


def blocks(document):
    """The paragraphs of the body and of the table cells, in the order of the file: (kind, paragraph)."""
    out = []
    for child in document.element.body.iterchildren():
        if child.tag == qn("w:p"):
            out.append(("paragraph", Paragraph(child, document)))
        elif child.tag == qn("w:tbl"):
            for row in Table(child, document).rows:
                for cell in row.cells:
                    out.extend(("cell", p) for p in cell.paragraphs)
    return out


def status(run):
    strike, underline = bool(run.font.strike), bool(run.font.underline)
    color = run.font.color.rgb if run.font.color is not None and run.font.color.type is not None else None
    if strike and not underline and color == RED:
        return "struck"
    if underline and not strike and color == BLUE:
        return "added"
    if not strike and not underline and color is None:
        return "unchanged"
    return "other"


def side(runs, keep):
    """The text of the runs of one side. The builder gives every word but the last of a paragraph a blank
    after it, so a side that does not end with the last run of the paragraph ends with one blank too many."""
    kept = [k for k, (text, st) in enumerate(runs) if st in keep]
    text = "".join(runs[k][0] for k in kept)
    if kept and kept[-1] != len(runs) - 1 and text.endswith(" "):
        text = text[:-1]
    return text


def top_level(path):
    text = (ROOT / path).read_text(encoding="utf-8")
    found = {}
    for node in ast.parse(text).body:
        name = node.name if isinstance(node, ast.FunctionDef) else (
            getattr(node.targets[0], "id", None) if isinstance(node, ast.Assign) else None)
        if name is not None and name not in found:
            found[name] = ast.get_source_segment(text, node)
    return text, found


def superscript_map(text):
    """SUPERSCRIPT of the review builder: its dict, and the items added to it by subscript."""
    out = None
    for node in ast.parse(text).body:
        if not isinstance(node, ast.Assign):
            continue
        target = node.targets[0]
        if isinstance(target, ast.Name) and target.id == "SUPERSCRIPT":
            out = ast.literal_eval(node.value)
        elif isinstance(target, ast.Subscript) and getattr(target.value, "id", None) == "SUPERSCRIPT":
            key = target.slice
            if not (isinstance(key, ast.Call) and getattr(key.func, "id", None) == "chr" and len(key.args) == 1):
                sys.exit("an item of SUPERSCRIPT is not understood")
            out[chr(ast.literal_eval(key.args[0]))] = ast.literal_eval(node.value)
    if not out:
        sys.exit("SUPERSCRIPT not found in the review builder")
    return out


def style_facts(document):
    facts = {name: (document.styles[name].font.size.pt, document.styles[name].font.bold)
             for name in ("Normal", "Heading 1", "Heading 2", "Heading 3")}
    all_blocks = blocks(document)
    double = sum(1 for _, p in all_blocks if p.paragraph_format.line_spacing == 2.0)
    sect = document.sections[0]._sectPr
    children = [child.tag.rpartition("}")[2] for child in sect]
    numbering = sect.find(qn("w:lnNumType"))
    footer = document.sections[0].footer._element
    return {
        "sections": len(document.sections),
        "sizes": "text %g pt; headings %s pt, bold: %s" % (
            facts["Normal"][0], ", ".join("%g" % facts[n][0] for n in ("Heading 1", "Heading 2", "Heading 3")),
            ", ".join("yes" if facts[n][1] else "no" for n in ("Heading 1", "Heading 2", "Heading 3"))),
        "double": "%d of %d paragraphs double spaced (%d of them in table cells)"
                  % (double, len(all_blocks), sum(1 for kind, _ in all_blocks if kind == "cell")),
        "all_double": double == len(all_blocks),
        "numbering": "none" if numbering is None else "w:lnNumType countBy %s, restart %s, child %d of w:sectPr (%s)" % (
            numbering.get(qn("w:countBy")), numbering.get(qn("w:restart")), children.index("lnNumType") + 1,
            " ".join(children)),
        "footer": "a PAGE field in the footer" if (
            [e.get(qn("w:fldCharType")) for e in footer.iter(qn("w:fldChar"))] == ["begin", "end"]
            and [e.text for e in footer.iter(qn("w:instrText"))] == [" PAGE "]) else "no PAGE field in the footer",
    }


def longest_rising(numbers):
    best = []
    for k, n in enumerate(numbers):
        best.append(1 + max([best[j] for j in range(k) if numbers[j] < n], default=0))
    return max(best, default=0)


def main():
    for path in (MARKED, CLEAN):
        if not (ROOT / path).is_file():
            sys.exit(f"{path} is not there; build it first")
    out = ["Brief 10B, Step 7.4: the marked-up DOCX checked on its runs", ""]
    ok = True

    # ---- the three inputs --------------------------------------------------------------------------------
    marked_doc, clean_doc = Document(str(ROOT / MARKED)), Document(str(ROOT / CLEAN))
    done = subprocess.run(["git", "-C", str(ROOT), "show", f"{SUBMITTED_COMMIT}:{SUBMITTED}"], capture_output=True)
    if done.returncode != 0:
        sys.exit("git show failed: " + done.stderr.decode("utf-8", "replace"))
    submitted_raw = done.stdout
    builder_text, builder_top = top_level(BUILDER)
    _, markup_top = top_level(MARKUP_BUILDER)
    supers = superscript_map(builder_text)
    with zipfile.ZipFile(ROOT / MARKED) as z:
        marked_part = z.read("word/document.xml")
        marked_names = z.namelist()
    with zipfile.ZipFile(ROOT / CLEAN) as z:
        clean_part = z.read("word/document.xml")
    out += [f"marked-up DOCX: {MARKED} (not tracked); {len(marked_names)} parts; word/document.xml "
            f"{len(marked_part):,} bytes, md5 {md5(marked_part)}",
            f"clean DOCX: {CLEAN} (not tracked); word/document.xml {len(clean_part):,} bytes, md5 {md5(clean_part)}",
            f"manuscript as submitted: {SUBMITTED} at commit {SUBMITTED_COMMIT}, {len(submitted_raw):,} bytes, "
            f"md5 {md5(submitted_raw)}",
            ""]

    # ---- the runs ----------------------------------------------------------------------------------------
    marked = blocks(marked_doc)
    first_kind, first = marked[0]
    note_ok = first_kind == "paragraph" and first.text == NOTE
    note_plain = all(status(r) == "unchanged" for r in first.runs)
    ok &= note_ok and note_plain
    out += [f"first paragraph: the line of Step 7.2, word for word: {'yes' if note_ok else 'NO'}; "
            f"neither struck nor underlined: {'yes' if note_plain else 'NO'}; it is left out below"]
    body = marked[1:]
    runs_of = [[(r.text, status(r)) for r in p.runs] for _, p in body]
    count = Counter(st for runs in runs_of for _, st in runs)
    words = Counter()
    for runs in runs_of:
        for text, st in runs:
            words[st] += len(text.split())
    ok &= count["other"] == 0
    out += [f"paragraphs after it: {sum(1 for kind, _ in body if kind == 'paragraph')} of the body and "
            f"{sum(1 for kind, _ in body if kind == 'cell')} of table cells",
            f"runs: {count['unchanged']} unchanged, {count['struck']} struck through and red, {count['added']} "
            f"underlined and blue, {count['other']} of any other kind",
            f"words: {words['unchanged']} unchanged, {words['struck']} struck, {words['added']} added",
            ""]

    # ---- comparison 1 ------------------------------------------------------------------------------------
    def written(text):
        for source, target in supers.items():
            text = text.replace(source, target)
        return text

    revised = [(kind, side(runs, ("unchanged", "added"))) for (kind, _), runs in zip(body, runs_of)]
    only_struck = sum(1 for (_, text), runs in zip(revised, runs_of) if text == "" and runs)
    revised = [(kind, text) for kind, text in revised if text != ""]
    super_chars = Counter(c for _, text in revised for c in text if c in supers)
    clean = [(kind, p.text) for kind, p in blocks(clean_doc)]
    one, joined, cells, j, first_bad = 0, 0, 0, 0, None
    for i, (kind, text) in enumerate(clean):
        if j < len(revised) and revised[j][0] == kind and written(revised[j][1]) == text:
            one += kind == "paragraph"
            cells += kind == "cell"
            j += 1
        elif (kind == "paragraph" and j + 1 < len(revised) and revised[j][0] == revised[j + 1][0] == "paragraph"
              and written(revised[j][1]) + " " + written(revised[j + 1][1]) == text):
            joined += 1
            j += 2
        else:
            first_bad = (i, text[:80], revised[j][1][:80] if j < len(revised) else "(nothing left)")
            break
    equal_1 = first_bad is None and j == len(revised)
    ok &= equal_1
    out += ["Comparison 1: the unchanged and the added runs, in order, against the text of the clean DOCX",
            f"    clean DOCX: {sum(1 for k, _ in clean if k == 'paragraph')} paragraphs and "
            f"{sum(1 for k, _ in clean if k == 'cell')} table cells, {sum(len(t) for _, t in clean):,} characters",
            f"    marked-up DOCX, unchanged and added runs: {sum(1 for k, _ in revised if k == 'paragraph')} "
            f"paragraphs and {sum(1 for k, _ in revised if k == 'cell')} table cells with text, "
            f"{sum(len(t) for _, t in revised):,} characters; {only_struck} paragraphs hold struck runs only",
            f"    paragraphs of the clean DOCX equal to one paragraph of the marked-up DOCX, character for "
            f"character: {one}",
            f"    paragraphs of the clean DOCX equal to two paragraphs joined by one blank, the title and the "
            f"legend of a caption: {joined}",
            f"    table cells equal, character for character: {cells}; Table 1 counts as added: "
            f"{'yes' if all(st == 'added' for (kind, _), runs in zip(body, runs_of) if kind == 'cell' for _, st in runs) else 'NO'}",
            f"    superscript characters of the text file that the clean DOCX writes as superscript runs: "
            f"{sum(super_chars.values())} in {len(super_chars)} code points "
            f"({', '.join('U+%04X x%d' % (ord(c), n) for c, n in sorted(super_chars.items()))})",
            f"    RESULT: {'EQUAL' if equal_1 else 'NOT EQUAL'}"
            + ("" if equal_1 else f"; first difference at block {first_bad[0] + 1} of the clean DOCX: "
               f"{first_bad[1]!r} against {first_bad[2]!r}" if first_bad else "; text is left over in the marked-up DOCX"),
            ""]

    # ---- comparison 2 ------------------------------------------------------------------------------------
    lines = submitted_raw.decode("utf-8").split("\n")
    is_rule = [len(line) >= 10 and set(line) == {"="} for line in lines]
    banner = [k for k in range(1, len(lines) - 1) if is_rule[k - 1] and is_rule[k + 1] and lines[k]]
    text_lines = [k for k, line in enumerate(lines) if line and not is_rule[k] and k != banner[0]]
    ref_banner = [k for k in banner if lines[k] == "REFERENCES"]
    if len(ref_banner) != 1:
        sys.exit("the banner REFERENCES was not found exactly once in the submitted text")
    next_banner = min(k for k in banner if k > ref_banner[0])
    ref_lines = [k for k in text_lines if ref_banner[0] < k < next_banner]
    before = [k for k in text_lines if k <= ref_banner[0]]
    after = [k for k in text_lines if k >= next_banner]

    submitted_side = [(kind, p, side(runs, ("unchanged", "struck"))) for (kind, p), runs in zip(body, runs_of)]
    headings = [k for k, (kind, p, text) in enumerate(submitted_side) if kind == "paragraph" and p.style.name == "Heading 1"]
    ref_heading = [k for k in headings if submitted_side[k][2] == "REFERENCES"]
    if len(ref_heading) != 1:
        sys.exit("the heading of the reference list was not found exactly once in the marked-up DOCX")
    next_heading = min(k for k in headings if k > ref_heading[0])
    m_before = [t for _, _, t in submitted_side[:ref_heading[0] + 1] if t]
    m_refs = [t for _, _, t in submitted_side[ref_heading[0] + 1:next_heading] if t]
    m_after = [t for _, _, t in submitted_side[next_heading:] if t]

    def stream(texts):
        return [w for t in texts for w in t.split(" ")]

    whole_m, whole_s = stream(m_before + m_refs + m_after), stream(lines[k] for k in text_lines)
    equal_whole = whole_m == whole_s
    prefix = next((k for k, (a, b) in enumerate(zip(whole_m, whole_s)) if a != b), min(len(whole_m), len(whole_s)))
    eq_before = stream(m_before) == stream(lines[k] for k in before)
    eq_after = stream(m_after) == stream(lines[k] for k in after)
    by_text = Counter(lines[k] for k in ref_lines)
    given = Counter(m_refs)
    refs_once = given == by_text and all(n == 1 for n in by_text.values())
    number = {lines[k]: int(lines[k].split(". ")[0]) for k in ref_lines}
    order = [number[t] for t in m_refs if t in number]
    rising = longest_rising(order)
    ok &= eq_before and eq_after and refs_once
    first_line_off = None
    if not equal_whole:
        seen = 0
        for k in text_lines:
            n = len(lines[k].split(" "))
            if seen + n > prefix:
                first_line_off = k + 1
                break
            seen += n
    out += ["Comparison 2: the unchanged and the struck runs, in order, against the manuscript as submitted",
            f"    manuscript as submitted: {len(lines) - (lines[-1] == '')} lines, of them {len(text_lines)} lines of "
            f"text ({len(before)} up to the heading of the reference list, {len(ref_lines)} references, "
            f"{len(after)} from the next heading on), {len(whole_s):,} words",
            f"    marked-up DOCX, unchanged and struck runs: {len(whole_m):,} words; as many of each word as the "
            f"submitted text has: {'yes' if Counter(whole_m) == Counter(whole_s) else 'NO'}",
            f"    the whole text, in order: {'EQUAL' if equal_whole else 'NOT EQUAL'}"
            + ("" if equal_whole else f"; the first {prefix:,} words agree, and the first difference falls in "
               f"line {first_line_off} of the submitted text, which is in the reference list: "
               f"{'yes' if first_line_off and ref_banner[0] < first_line_off - 1 < next_banner else 'NO'}"),
            f"    the text up to the heading of the reference list, in order: {'EQUAL' if eq_before else 'NOT EQUAL'} "
            f"({len(stream(m_before)):,} words)",
            f"    the text from the next heading on, in order: {'EQUAL' if eq_after else 'NOT EQUAL'} "
            f"({len(stream(m_after)):,} words)",
            f"    the reference list: {len(m_refs)} paragraphs with unchanged or struck text; each of the "
            f"{len(ref_lines)} submitted references given back exactly, once: {'yes' if refs_once else 'NO'}",
            f"    their submitted numbers in the order of the marked-up DOCX: {' '.join(str(n) for n in order)}",
            f"    {rising} of them stand in rising order; {len(order) - rising} would have to be moved to give the "
            f"order of the submitted list. The marked-up DOCX lists the references in the order of the revised "
            f"list, and the references that the revision removes after it.",
            f"    RESULT: {'EQUAL in order outside the reference list; inside it every submitted reference is there once, in the order of the revised list' if (eq_before and eq_after and refs_once) else 'NOT EQUAL'}",
            ""]

    # ---- the page style ----------------------------------------------------------------------------------
    fm, fc = style_facts(marked_doc), style_facts(clean_doc)
    out += ["The page style, read from the two files (Step 7.1)",
            f"    marked-up DOCX: {fm['sizes']}; {fm['double']}; {fm['numbering']}; {fm['footer']}; sections: {fm['sections']}",
            f"    clean DOCX:     {fc['sizes']}; {fc['double']}; {fc['numbering']}; {fc['footer']}; sections: {fc['sections']}",
            f"    the same sizes, every paragraph double spaced, the same line numbering and footer in both: "
            f"{'yes' if (fm['sizes'] == fc['sizes'] and fm['all_double'] and fc['all_double'] and fm['numbering'] == fc['numbering'] and fm['footer'] == fc['footer']) else 'NO'}"]
    ok &= fm["sizes"] == fc["sizes"] and fm["all_double"] and fm["numbering"] == fc["numbering"] and fm["footer"] == fc["footer"]
    same_copy = [name for name in COPIED if builder_top.get(name) is not None and builder_top.get(name) == markup_top.get(name)]
    ok &= len(same_copy) == len(COPIED)
    out += [f"    copied from the review builder and the same text in both scripts: {len(same_copy)} of {len(COPIED)} "
            f"({', '.join(COPIED)})",
            "    The number of lines that Word numbers is fixed only when the file is laid out on pages. Nothing "
            "here lays it out, and no window application was started, so that number was not read.",
            ""]

    OUT.write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
