#!/usr/bin/env python3
"""
build_markup_docx.py -- the marked-up review copy of the manuscript (engineer brief 10A, Part 5).

Paper PONE-D-26-42571, major revision, 2026-11-22. Reads the submitted and the revised manuscript text and writes
docs/submission/plosone/revision/review/CellWarp_PLOSONE_manuscript_markup.docx: the whole revised paper, with
the words that the revision deletes struck through in red and the words it inserts underlined in blue. It is a
reading aid for the review. It is not the file for upload: that file will be made with Word's own comparison of
the two builds.

Reads
    docs/submission/plosone/manuscript_combined.txt                          the submitted text
    docs/submission/plosone/revision/text/manuscript_combined.txt            the revised text
    docs/submission/plosone/revision/text/apply_main_text.entries.json       the log of Part 1 in machine form:
                                                                             which submitted lines each entry
                                                                             changed and where they stand now
    docs/submission/plosone/revision/text/manuscript_structure.json          banners, headings, table markers
    docs/submission/plosone/revision/text/reference_map.csv                  old and new reference numbers

How paragraphs are aligned
    By the log of Part 1. An entry that replaces or changes text pairs its submitted line or lines with its
    revised line or lines. An entry that inserts text has no submitted side. A submitted line that no entry
    names is paired with the revised line the log maps it to (its text can still differ: reference numbers,
    the banners' case, the phrase rule of the supporting captions). References are paired by the reference
    map; the two removed references stand, struck through, after the list.

    An entry that names several submitted and several revised lines in unequal number (the title page) is
    split into pairs by likeness, in order (align_group below); the pairs are printed when the script runs.

How a pair is marked
    The words of both sides (split at blanks) are compared with difflib.SequenceMatcher. Words on both sides
    are plain; words only on the submitted side are red and struck through; words only on the revised side are
    blue and underlined. Where one submitted paragraph becomes several, the new paragraphs start where they
    start in the revised text. Table 1 is new: it is set as a Word table, all of it marked as inserted.
    One rule keeps a rewritten sentence readable: an unchanged stretch of one or two words that stands between
    two changes, each longer than the stretch, is a chance agreement of small words, and it is shown inside
    the change (once struck through, once underlined). The number of such stretches is printed. Both sides
    still come back exactly, which is checked for every pair.

What the file is not
    It is set plainly: no line numbers, no double spacing, superscripts as the characters of the text file,
    the title and the legend of a caption as two paragraphs. The line of the text file that only marks the
    title page is not printed, as in the manuscript itself.

Checks before the file is written (the build stops if one fails): every line of text of the revised file and
every line of text of the submitted file is in exactly one pair; for every pair the plain and inserted words
give the revised text exactly, and the plain and deleted words give the submitted text exactly. After writing,
the file is opened again and the text of every paragraph is compared with what was built.

No word of the paper is typed here. The first line of the file and the key under it are the two sentences of
explanation that the brief asks for.

Changed in the third pass of brief 10A (2026-11-22), in one place: the column widths of Table 1. Until then the
table was left with equal columns and the automatic fit, so that a word of its header could break inside. It now
takes the six widths of the revised copy (0.85, 0.90, 0.70, 1.10, 1.30 and 1.15 in, together the 6.00 in of the
text block, which this file has too) with the fixed table layout. The widths are not written here a second time:
they are read from the line TABLE_COLUMN_WIDTHS of build_manuscript_docx_review.py (same folder), so that the two
copies cannot come apart; the build stops if they do not add up to the width of the text block of this file, and
the written file is opened again and its widths and layout are compared with them.

Usage:  .venv/bin/python -I -B docs/submission/plosone/revision/review/src/build_markup_docx.py
"""

import ast
import csv
import difflib
import json
import re
import sys
from pathlib import Path

try:
    from docx import Document
    from docx.oxml.ns import qn
    from docx.shared import Pt, RGBColor, Twips
except ImportError as exc:      # pragma: no cover
    sys.exit("ERROR: python-docx is required: %s" % exc)

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
REVISION = REVIEW.parent
PLOS = REVISION.parent
REPO = PLOS.parent.parent.parent
SUBMITTED = PLOS / "manuscript_combined.txt"
REVISED = REVISION / "text" / "manuscript_combined.txt"
ENTRIES = REVISION / "text" / "apply_main_text.entries.json"
STRUCTURE = REVISION / "text" / "manuscript_structure.json"
REFMAP = REVISION / "text" / "reference_map.csv"
OUT = REVIEW / "CellWarp_PLOSONE_manuscript_markup.docx"
BUILDER_COPY = HERE / "build_manuscript_docx_review.py"     # holds the column widths of Table 1 (third pass)

FIRST_LINE = "Review markup of the changes. Not the file for upload."
KEY_LINE = ("Words deleted from the submitted text are struck through in red; words inserted in the revised "
            "text are underlined in blue. Everything else is as submitted.")
RED = RGBColor(0xC0, 0x00, 0x00)
BLUE = RGBColor(0x00, 0x32, 0xC8)
FONT = "Times New Roman"
BREAK = object()        # a paragraph boundary inside one side of a pair
NUMBERED = re.compile(r"^(\d+)\. (.*)$")


def fail(message):
    sys.exit("build_markup_docx: STOPPED: " + message)


def table_column_widths(n_columns, section):
    """The column widths of a table, in twentieths of a point (third pass of brief 10A): those of the revised
    copy, read from the line of the builder copy that holds them. They must fill the text block of this file."""
    found = re.findall(r"^TABLE_COLUMN_WIDTHS = (\{.*\})$", BUILDER_COPY.read_text(encoding="utf-8"), flags=re.M)
    if len(found) != 1:
        fail("the builder copy does not hold exactly one line TABLE_COLUMN_WIDTHS")
    widths = ast.literal_eval(found[0]).get(n_columns)
    if widths is None:
        fail("the builder copy gives no widths for a table of %d columns" % n_columns)
    text_width = int(round((section.page_width - section.left_margin - section.right_margin) / 635.0))
    if sum(widths) != text_width:
        fail("the column widths add up to %d twentieths of a point, the text block of this file is %d wide"
             % (sum(widths), text_width))
    return tuple(widths)


def read_lines(path):
    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return [None] + lines       # 1-based


def tokens(paragraphs):
    out = []
    for k, paragraph in enumerate(paragraphs):
        if k:
            out.append(BREAK)
        out.extend(paragraph.split(" "))
    return out


ABSORB_UP_TO = 2    # words: an unchanged stretch this short between two longer changes is shown as changed
PAIR_AT = 0.5       # two texts of one entry are shown as one changed paragraph when they are at least this alike


def word_count(token_list):
    return sum(1 for t in token_list if t is not BREAK)


def mark(old_paragraphs, new_paragraphs, counter):
    """The marked paragraphs of one pair: a list of paragraphs, each a list of (word, status)."""
    old, new = tokens(old_paragraphs), tokens(new_paragraphs)
    matcher = difflib.SequenceMatcher(None, old, new, autojunk=False)
    segments = []       # ["same", words] or ["change", deleted words, inserted words], alternating
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            segments.append(["same", new[j1:j2]])
        elif segments and segments[-1][0] == "change":
            segments[-1][1].extend(old[i1:i2])
            segments[-1][2].extend(new[j1:j2])
        else:
            segments.append(["change", old[i1:i2], new[j1:j2]])
    again = True
    while again:
        again = False
        for k in range(1, len(segments) - 1):
            segment, left, right = segments[k], segments[k - 1], segments[k + 1]
            if segment[0] != "same" or left[0] != "change" or right[0] != "change":
                continue
            size = len(segment[1])
            if size > ABSORB_UP_TO or any(t is BREAK for t in segment[1]):
                continue
            if max(word_count(left[1]), word_count(left[2])) > size and \
                    max(word_count(right[1]), word_count(right[2])) > size:
                segments[k - 1:k + 2] = [["change", left[1] + segment[1] + right[1],
                                          left[2] + segment[1] + right[2]]]
                counter["absorbed"] += 1
                again = True
                break
    marked = []
    for segment in segments:
        if segment[0] == "same":
            marked.extend((t, "same") for t in segment[1])
        else:
            marked.extend((t, "deleted") for t in segment[1])
            marked.extend((t, "inserted") for t in segment[2])
    # the two sides must come back exactly
    back_old = [t for t, status in marked if status in ("same", "deleted")]
    back_new = [t for t, status in marked if status in ("same", "inserted")]
    if back_old != old or back_new != new:
        fail("a pair does not give back its two sides")
    paragraphs = [[]]
    for token, status in marked:
        if token is BREAK:
            if status in ("same", "inserted"):
                paragraphs.append([])       # the revised text starts a paragraph here
            continue                        # a boundary only the submitted text had: the words run on
        paragraphs[-1].append((token, status))
    return [p for p in paragraphs if p]


def similarity(a, b):
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


def align_group(sub, rev, old, new):
    """Pair the lines of an entry that names several submitted and several revised lines, in order.

    Returns a list of (submitted lines, revised lines). One submitted line is paired with one revised line, or
    with two or three that follow one another (a paragraph that became several), and the other way round, when
    the texts are alike (ratio of matching characters above PAIR_AT). Of all pairings in order, the one with the
    highest total likeness is taken. A line paired with nothing is shown as deleted or as inserted.
    """
    n, m = len(old), len(new)
    best = {}
    for i in range(n, -1, -1):
        for j in range(m, -1, -1):
            if i == n and j == m:
                best[i, j] = (0.0, None)
                continue
            options = []
            if i < n:
                options.append((best[i + 1, j][0], (1, 0)))
            if j < m:
                options.append((best[i, j + 1][0], (0, 1)))
            for a, b in ((1, 1), (1, 2), (1, 3), (2, 1), (3, 1)):
                if i + a <= n and j + b <= m:
                    gain = similarity(" ".join(sub[k] for k in old[i:i + a]),
                                      " ".join(rev[k] for k in new[j:j + b])) - PAIR_AT
                    if gain > 0:
                        options.append((best[i + a, j + b][0] + gain, (a, b)))
            best[i, j] = max(options)
    out, i, j = [], 0, 0
    while (i, j) != (n, m):
        a, b = best[i, j][1]
        out.append((old[i:i + a], new[j:j + b]))
        i, j = i + a, j + b
    return out


def add_marked(paragraph, words):
    """Write (word, status) pairs as runs; the blank between two words belongs to the first of them."""
    runs = []
    for k, (word, status) in enumerate(words):
        text = word + (" " if k + 1 < len(words) else "")
        if runs and runs[-1][1] == status:
            runs[-1][0] += text
        else:
            runs.append([text, status])
    for text, status in runs:
        run = paragraph.add_run(text)
        if status == "deleted":
            run.font.strike = True
            run.font.color.rgb = RED
        elif status == "inserted":
            run.font.underline = True
            run.font.color.rgb = BLUE
    return paragraph


def main():
    sub = read_lines(SUBMITTED)
    rev = read_lines(REVISED)
    log = json.loads(ENTRIES.read_text(encoding="utf-8"))
    structure = json.loads(STRUCTURE.read_text(encoding="utf-8"))
    rule = structure["rule_line_text"]
    begin, end = structure["table_markers"]["begin"], structure["table_markers"]["end"]
    banners = {b["line"]: b for b in structure["banners"]}
    headings = set(structure["results_heading_lines"]) | set(structure["methods_heading_lines"])
    by_submitted_name = {b["submitted"]: b["line"] for b in structure["banners"]}
    ref_banner, si_banner = by_submitted_name["REFERENCES"], max(banners)

    def is_text(lines, n):
        return bool(lines[n]) and lines[n] != rule

    pairs = []          # {'old': [submitted lines], 'new': [revised lines], 'what': str}
    groups_aligned = []
    title_marker = structure["banners"][0]["line"]      # marks the title page; not text of the paper
    named_old = set()
    for entry in log["entries"]:
        kind = entry["kind"]
        old = [n for n in entry.get("submitted_lines", []) if is_text(sub, n)]
        new = entry.get("revised_lines", [])
        if kind in ("unchanged", "none"):
            continue
        if kind in ("after", "new_captions"):
            pairs.append({"old": [], "new": new, "what": entry["key"]})
            continue
        if len(old) <= 1 and len(new) <= 1:
            pairs.append({"old": old, "new": new, "what": entry["key"]})
        elif len(old) == len(new) and kind != "titlepage":
            # the n-th submitted line of the entry became its n-th revised line
            for a, b in zip(old, new):
                pairs.append({"old": [a], "new": [b], "what": entry["key"]})
        else:
            group = align_group(sub, rev, old, new)
            groups_aligned.append((entry["key"], group))
            for index, (a, b) in enumerate(group):
                pair = {"old": a, "new": b, "what": entry["key"]}
                if not b:       # a deleted line stands before the next revised line of its entry
                    later = [x[1][0] for x in group[index + 1:] if x[1]]
                    earlier = [x[1][-1] for x in group[:index] if x[1]]
                    pair["after"] = (later[0] - 0.5) if later else (earlier[-1] + 0.5)
                pairs.append(pair)
        named_old.update(old)

    # the reference list, by the reference map
    new_to_old = {}
    with REFMAP.open(newline="", encoding="utf-8") as fh:
        refmap = list(csv.DictReader(fh))
    for row in refmap:
        if row["new_number"]:
            new_to_old[int(row["new_number"])] = row["old_number"]
    sub_ref_line = {}
    sub_ref_banner = [n for n in range(1, len(sub)) if sub[n] == "REFERENCES" and sub[n - 1] == rule][0]
    sub_si_banner = [n for n in range(1, len(sub)) if sub[n - 1] == rule and sub[n + 1] == rule][-1]
    for n in range(sub_ref_banner + 2, sub_si_banner - 1):
        found = NUMBERED.match(sub[n]) if is_text(sub, n) else None
        if found:
            sub_ref_line[found.group(1)] = n
    last_ref = None
    for n in range(ref_banner + 2, si_banner - 1):
        if not is_text(rev, n):
            continue
        number = int(NUMBERED.match(rev[n]).group(1))
        old_number = new_to_old[number]
        if old_number in sub_ref_line:
            pairs.append({"old": [sub_ref_line[old_number]], "new": [n], "what": "reference"})
            named_old.add(sub_ref_line[old_number])
        else:
            pairs.append({"old": [], "new": [n], "what": "reference (new)"})
        last_ref = n
    removed = [row["old_number"] for row in refmap if row["note"] == "removed"]
    for k, old_number in enumerate(removed, 1):
        pairs.append({"old": [sub_ref_line[old_number]], "new": [], "what": "reference (removed)",
                      "after": last_ref + k / 100.0})
        named_old.add(sub_ref_line[old_number])

    # every other submitted line of text, with the revised line the log maps it to
    for key, new_line in log["submitted_to_revised_line"].items():
        n = int(key)
        if is_text(sub, n) and n not in named_old and not (sub_ref_banner < n < sub_si_banner - 1):
            pairs.append({"old": [n], "new": [new_line], "what": "no entry"})
            named_old.add(n)

    # ---- coverage -------------------------------------------------------------------------------------------
    all_new = [n for p in pairs for n in p["new"]]
    all_old = [n for p in pairs for n in p["old"]]
    want_new = [n for n in range(1, len(rev)) if is_text(rev, n)]
    want_old = [n for n in range(1, len(sub)) if is_text(sub, n)]
    if sorted(all_new) != want_new:
        fail("the pairs do not hold every revised line of text exactly once: %s"
             % sorted(set(want_new) ^ set(all_new))[:12])
    if sorted(all_old) != want_old:
        fail("the pairs do not hold every submitted line of text exactly once: %s"
             % sorted(set(want_old) ^ set(all_old))[:12])
    pairs.sort(key=lambda p: p["new"][0] if p["new"] else p["after"])

    # ---- the document ---------------------------------------------------------------------------------------
    document = Document()
    for name in ("Normal", "Heading 1", "Heading 2"):
        style = document.styles[name]
        style.font.name = FONT
        style.font.color.rgb = RGBColor(0, 0, 0)
        fonts = style.element.get_or_add_rPr().get_or_add_rFonts()
        for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
            if fonts.get(qn(attr)) is not None:
                del fonts.attrib[qn(attr)]
        for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            fonts.set(qn(attr), FONT)
    document.styles["Normal"].font.size = Pt(11)
    document.styles["Heading 1"].font.size = Pt(16)
    document.styles["Heading 2"].font.size = Pt(13)
    first = document.add_paragraph()
    first.add_run(FIRST_LINE).bold = True
    document.add_paragraph().add_run(KEY_LINE).italic = True

    built = [FIRST_LINE, KEY_LINE]      # the text of every paragraph, to compare after writing
    table_widths = []                   # the column widths given to each table, to compare after writing
    stats = {"paragraphs_unchanged": 0, "paragraphs_changed": 0, "paragraphs_inserted": 0,
             "paragraphs_deleted": 0, "words_deleted": 0, "words_inserted": 0, "words_same": 0,
             "tables": 0, "absorbed": 0, "marker_lines_not_printed": 0}
    k = 0
    while k < len(pairs):
        pair = pairs[k]
        k += 1
        new_lines = pair["new"]
        if new_lines == [title_marker]:
            if [sub[n] for n in pair["old"]] != [rev[title_marker]]:
                fail("the line that marks the title page is not the same in the two texts")
            stats["marker_lines_not_printed"] += 1
            continue
        # Table 1: the block between the two markers, set as a table
        if not pair["old"] and any(rev[n] == begin for n in new_lines):
            b = [n for n in new_lines if rev[n] == begin][0]
            e = [n for n in new_lines if rev[n] == end][0]
            before = [n for n in new_lines if n < b]
            rows = [rev[n].split("\t") for n in range(b + 1, e)]
            after = [n for n in new_lines if n > e]
            for n in before:
                add_marked(document.add_paragraph(), [(w, "inserted") for w in rev[n].split(" ")])
                built.append(rev[n])
            table = document.add_table(rows=len(rows), cols=len(rows[0]))
            table.style = "Table Grid"
            widths = table_column_widths(len(rows[0]), document.sections[0])
            table.autofit = False
            table_width = table._tbl.tblPr.find(qn("w:tblW"))
            table_width.set(qn("w:type"), "dxa")
            table_width.set(qn("w:w"), str(sum(widths)))
            for c, width in enumerate(widths):
                table.columns[c].width = Twips(width)
            for r, row in enumerate(rows):
                for c, cell in enumerate(row):
                    table.cell(r, c).width = Twips(widths[c])
                    add_marked(table.cell(r, c).paragraphs[0], [(w, "inserted") for w in cell.split(" ")])
                    stats["words_inserted"] += len(cell.split(" "))
            stats["tables"] += 1
            table_widths.append(widths)
            for n in after:
                add_marked(document.add_paragraph(), [(w, "inserted") for w in rev[n].split(" ")])
                built.append(rev[n])
            stats["paragraphs_inserted"] += len(before) + len(after)
            stats["words_inserted"] += sum(len(rev[n].split(" ")) for n in before + after)
            continue
        old_paragraphs = [sub[n] for n in pair["old"]]
        new_paragraphs = [rev[n] for n in new_lines]
        marked = mark(old_paragraphs, new_paragraphs, stats)
        statuses = {status for paragraph in marked for _, status in paragraph}
        if statuses == {"same"}:
            stats["paragraphs_unchanged"] += len(marked)
        elif statuses == {"inserted"}:
            stats["paragraphs_inserted"] += len(marked)
        elif statuses == {"deleted"}:
            stats["paragraphs_deleted"] += len(marked)
        else:
            stats["paragraphs_changed"] += len(marked)
        for status in ("same", "deleted", "inserted"):
            stats["words_" + status] += sum(1 for p in marked for _, s in p if s == status)
        first_new = new_lines[0] if new_lines else None
        for index, paragraph_words in enumerate(marked):
            style = None
            if index == 0 and first_new in banners:
                style = "Heading 1"
            elif index == 0 and first_new in headings:
                style = "Heading 2"
            paragraph = document.add_paragraph(style=style) if style else document.add_paragraph()
            add_marked(paragraph, paragraph_words)
            built.append(" ".join(word for word, _ in paragraph_words))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    document.save(str(OUT))

    # ---- read back ------------------------------------------------------------------------------------------
    back = Document(str(OUT))
    texts = [p.text for p in back.paragraphs]
    if texts != built:
        fail("the written file does not read back as built (%d paragraphs against %d)" % (len(texts), len(built)))
    if len(back.tables) != len(table_widths):
        fail("the written file has %d tables, %d were built" % (len(back.tables), len(table_widths)))
    for table, widths in zip(back.tables, table_widths):
        for row in table.rows:
            if tuple(int(round(cell.width.pt * 20)) for cell in row.cells) != widths:
                fail("a row of a table of the written file does not have the column widths that were set")
        if table.autofit is not False:
            fail("a table of the written file does not have the fixed layout")
        print("table column widths (in): %s; together %.2f; fixed layout"
              % (", ".join("%.2f" % (w / 1440.0) for w in widths), sum(widths) / 1440.0))
    struck = sum(1 for p in back.paragraphs for r in p.runs if r.font.strike)
    underlined = sum(1 for p in back.paragraphs for r in p.runs if r.font.underline)
    print("pairs: %d (every revised line of text, %d, and every submitted line of text, %d, in exactly one)"
          % (len(pairs), len(want_new), len(want_old)))
    print("paragraphs written: %d (first line and key included); unchanged %d, changed %d, inserted %d, "
          "deleted %d; tables %d" % (len(texts), stats["paragraphs_unchanged"], stats["paragraphs_changed"],
                                    stats["paragraphs_inserted"], stats["paragraphs_deleted"], stats["tables"]))
    print("words: same %d, deleted %d, inserted %d; unchanged stretches of at most %d words shown inside a "
          "change: %d; marker lines not printed: %d"
          % (stats["words_same"], stats["words_deleted"], stats["words_inserted"], ABSORB_UP_TO,
             stats["absorbed"], stats["marker_lines_not_printed"]))
    for key, group in groups_aligned:
        print("entry %s, lines paired by likeness (submitted -> revised): %s"
              % (key, "; ".join("%s -> %s" % (a or "none", b or "none") for a, b in group)))
    print("runs struck through: %d; runs underlined: %d (table cells apart)" % (struck, underlined))
    print("first line: %r" % texts[0])
    print("wrote %s (%d bytes)" % (OUT.relative_to(REPO), OUT.stat().st_size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
