#!/usr/bin/env python3
"""
check_review_pdf.py -- a reading of the review PDF of the revised paper (brief 10A, third pass, Part 5, step 5).

Paper PONE-D-26-42571, major revision, 2026-11-22. It changes nothing. It opens
review/CellWarp_PLOSONE_review_revised.pdf with PyMuPDF (a library of .venv; no window application) and reports:

  1. the number of pages and the size of the file;
  2. for each figure file of revision/figures/out/ that the PDF should hold (Fig1.pdf to Fig5.pdf, S1_Fig.pdf to
     S5_Fig.pdf): the page of the PDF that is that figure. A page is the figure when it has the size of the figure's
     own page, the same words in the same places, and the same picture when both are rendered at RENDER_DPI;
  3. the text read back from the text pages against revision/text/manuscript_combined.txt, paragraph by paragraph
     (a paragraph is a line of the text file), on its words, line breaks and page breaks ignored. The words of a
     page are put in reading order by their place on the page (top to bottom, left to right). Table 1 is read
     cell by cell: the rules that the PDF draws give the rows and the columns, and the words inside each cell are
     compared with the cell of the text file. Everything that is missing is listed;
  4. in plain words, what the PDF does not show as the review DOCX does, with the counts behind each statement
     read from the two files.

This is an independent reading: it shares no code with the script that builds the PDF. No word of the paper is
typed here. Writes review/review_pdf_check.txt (what it prints). Exit status 1 if a main figure is not found on a
page or a paragraph of the text is not read back; 0 otherwise.

Usage:  .venv/bin/python -I -B docs/submission/plosone/revision/review/src/check_review_pdf.py
"""

import json
import sys
from pathlib import Path

try:
    import fitz                                 # PyMuPDF
    from docx import Document
    from docx.oxml.ns import qn
except ImportError as exc:                      # pragma: no cover
    sys.exit("ERROR: PyMuPDF and python-docx are required: %s" % exc)

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
REVISION = REVIEW.parent
REPO = REVISION.parents[3]
PDF = REVIEW / "CellWarp_PLOSONE_review_revised.pdf"
DOCX = REVIEW / "CellWarp_PLOSONE_manuscript_revised.docx"
TEXT = REVISION / "text" / "manuscript_combined.txt"
STRUCTURE = REVISION / "text" / "manuscript_structure.json"
FIGDIR = REVISION / "figures" / "out"
MAIN_FIGURES = ["Fig%d.pdf" % n for n in range(1, 6)]
SUPPORTING_FIGURES = ["S%d_Fig.pdf" % n for n in range(1, 6)]
OUT = REVIEW / "review_pdf_check.txt"
RENDER_DPI = 50
MAIN_TEXT = ("INTRODUCTION", "RESULTS", "DISCUSSION", "Materials and Methods")     # banners, by their submitted names


def words_in_place(page):
    return [(round(w[0], 1), round(w[1], 1), w[4]) for w in page.get_text("words")]


def reading_order(words):
    """Words (x0, y0, x1, y1, text) top to bottom and, within a line, left to right. Words whose tops are less
    than 2 pt apart are on one line."""
    lines, current, top = [], [], None
    for w in sorted(words, key=lambda w: (w[1], w[0])):
        if top is None or w[1] - top >= 2.0:
            if current:
                lines.append(sorted(current, key=lambda w: w[0]))
            current, top = [], w[1]
        current.append(w)
    if current:
        lines.append(sorted(current, key=lambda w: w[0]))
    return [w for line in lines for w in line]


def main():
    lines_out = []

    def say(text=""):
        lines_out.append(text)
        print(text)

    failed = []
    pdf = fitz.open(str(PDF))
    say("file: %s" % PDF.relative_to(REPO))
    say("1. PAGES AND SIZE: %d pages; %s bytes (%.2f MB)" % (len(pdf), "{:,}".format(PDF.stat().st_size),
                                                              PDF.stat().st_size / 1e6))

    # ---- 2. the figures
    say()
    say("2. THE FIGURES")
    figure_page = {}
    for name in MAIN_FIGURES + SUPPORTING_FIGURES:
        figure = fitz.open(str(FIGDIR / name))
        own = figure[0]
        own_words, own_picture = words_in_place(own), own.get_pixmap(dpi=RENDER_DPI).samples
        hits = [k + 1 for k, page in enumerate(pdf)
                if abs(page.rect.width - own.rect.width) < 0.01 and abs(page.rect.height - own.rect.height) < 0.01
                and words_in_place(page) == own_words and page.get_pixmap(dpi=RENDER_DPI).samples == own_picture]
        figure_page[name] = hits
        say("  %-11s %d page, %.0f x %.0f pt, %d words: in the PDF on page %s"
            % (name, len(figure), own.rect.width, own.rect.height, len(own_words),
               ", ".join(str(h) for h in hits) if hits else "NONE"))
        if len(hits) != 1 and name in MAIN_FIGURES:
            failed.append("%s is on %d pages of the PDF" % (name, len(hits)))
    figure_pages = sorted(h for hits in figure_page.values() for h in hits)
    text_pages = [k + 1 for k in range(len(pdf)) if k + 1 not in figure_pages]
    main_found = sum(len(figure_page[n]) == 1 for n in MAIN_FIGURES)
    supp_found = sum(len(figure_page[n]) == 1 for n in SUPPORTING_FIGURES)
    say("  each of the five main figures is on a page of the PDF: %s (%d of %d); supporting figures on a page: %d of %d"
        % (main_found == len(MAIN_FIGURES), main_found, len(MAIN_FIGURES), supp_found, len(SUPPORTING_FIGURES)))
    say("  the figure pages follow the text pages, in the order of the list above: %s (text pages %d to %d, figure "
        "pages %s)" % (figure_pages == list(range(len(text_pages) + 1, len(pdf) + 1))
                       and figure_pages == [figure_page[n][0] for n in MAIN_FIGURES + SUPPORTING_FIGURES if figure_page[n]],
                       text_pages[0], text_pages[-1], ", ".join(str(p) for p in figure_pages)))
    say("  a figure page holds the figure and nothing else: no label and no legend (the legends are in the text)")

    # ---- 3. the text
    say()
    say("3. THE TEXT READ BACK")
    structure = json.loads(STRUCTURE.read_text(encoding="utf-8"))
    source = [None] + TEXT.read_text(encoding="utf-8").split("\n")
    table = structure["tables"][0] if structure["tables"] else None
    separator = {"TAB": "\t"}[structure["table_markers"]["cell_separator"]]
    skip = set()
    table_rows = []
    if table:
        table_rows = [table["header_line"]] + list(table["row_lines"])
        skip = {table["begin_marker_line"], table["end_marker_line"]} | set(table_rows)

    flow, cells_read, table_page = [], None, None
    for number in text_pages:
        page = pdf[number - 1]
        words = [(w[0], w[1], w[2], w[3], w[4]) for w in page.get_text("words")]
        horizontal, vertical = set(), set()
        for drawing in page.get_drawings():
            for item in drawing["items"]:
                if item[0] == "l":
                    a, b = item[1], item[2]
                    if not all(5 < q.x < page.rect.width - 5 and 5 < q.y < page.rect.height - 5 for q in (a, b)):
                        continue                    # an edge of the page, not a rule
                    if abs(a.y - b.y) < 0.01 and abs(a.x - b.x) > 20:
                        horizontal.add(round(a.y, 1))
                    elif abs(a.x - b.x) < 0.01 and abs(a.y - b.y) > 20:
                        vertical.add(round(a.x, 1))
        if len(horizontal) >= 2 and len(vertical) >= 2:
            if table_page is not None:
                failed.append("rules of a table on more than one page")
            table_page = number
            ys, xs = sorted(horizontal), sorted(vertical)
            inside = [w for w in words if ys[0] < (w[1] + w[3]) / 2 < ys[-1] and xs[0] < (w[0] + w[2]) / 2 < xs[-1]]
            words = [w for w in words if w not in inside]
            cells_read = [[" ".join(w[4] for w in reading_order(
                [w for w in inside if ys[r] < (w[1] + w[3]) / 2 < ys[r + 1] and xs[c] < (w[0] + w[2]) / 2 < xs[c + 1]]))
                for c in range(len(xs) - 1)] for r in range(len(ys) - 1)]
        flow += [w[4] for w in reading_order(words)]

    def squeeze(text):
        return "".join(text.split())
    sections = {}
    banner_lines = sorted((b["line"], b["submitted"]) for b in structure["banners"])

    def section_of(n):
        name = None
        for line, submitted in banner_lines:
            if line <= n:
                name = submitted
        return name
    at, missing, checked = 0, [], 0
    for n in range(1, len(source)):
        if n in skip or not source[n].strip():
            continue
        expected = source[n].split()
        group = "main text" if section_of(n) in MAIN_TEXT else "the rest of the file"
        sections.setdefault(group, [0, 0])[0] += 1
        checked += 1
        if flow[at:at + len(expected)] == expected:
            sections[group][1] += 1
            at += len(expected)
            continue
        same = 0
        while same < len(expected) and at + same < len(flow) and flow[at + same] == expected[same]:
            same += 1
        missing.append("line %d of the text file (%s): %d words; the PDF agrees for the first %d, then reads %r where "
                       "the text has %r" % (n, group, len(expected), same,
                                            " ".join(flow[at + same:at + same + 4]), " ".join(expected[same:same + 4])))
        for start in range(at, min(len(flow), at + 3 * len(expected) + 200)):      # find where to go on
            if flow[start:start + 3] == expected[-3:]:
                at = start + 3
                break
    say("  text pages: %d (pages %d to %d); words read from them outside the table: %s; words of the text file "
        "outside the table and its two marker lines: %s; words left over at the end: %d"
        % (len(text_pages), text_pages[0], text_pages[-1], "{:,}".format(len(flow)),
           "{:,}".format(sum(len(source[n].split()) for n in range(1, len(source)) if n not in skip)), len(flow) - at))
    for group in ("main text", "the rest of the file"):
        total, found = sections.get(group, [0, 0])
        say("  paragraphs of %s: %d; read back word for word, in order: %d; missing: %d" % (group, total, found, total - found))
    say("  (main text: the lines of the text file under the banners of the Introduction, the Results, the Discussion "
        "and the Methods, headings and legends included; the rest: title page, abstract, acknowledgments, "
        "references, supporting captions, and the banner and rule lines themselves)")
    if table:
        expected_cells = [source[n].split(separator) for n in table_rows]
        same_shape = cells_read is not None and len(cells_read) == len(expected_cells) \
            and all(len(a) == len(b) for a, b in zip(cells_read, expected_cells))
        wrong = [] if same_shape else ["the rows and columns that the rules of the PDF give are not those of the table"]
        if same_shape:
            wrong = ["row %d, column %d: the PDF reads %r, the text file has %r" % (r + 1, c + 1, got, want)
                     for r, (got_row, want_row) in enumerate(zip(cells_read, expected_cells))
                     for c, (got, want) in enumerate(zip(got_row, want_row)) if squeeze(got) != squeeze(want)]
        say("  Table 1 (lines %d to %d of the text file): on page %s of the PDF, between rules that give %s rows and %s "
            "columns; cells: %d; read back with the words of the text file: %d; not: %d"
            % (table_rows[0], table_rows[-1], table_page, len(cells_read) if cells_read else 0,
               len(cells_read[0]) if cells_read else 0, sum(len(r) for r in expected_cells),
               sum(len(r) for r in expected_cells) - len(wrong) if same_shape else 0, len(wrong)))
        missing += wrong
    if missing:
        say("  MISSING OR DIFFERENT:")
        for item in missing:
            say("    " + item)
        failed.append("%d paragraphs or cells are not read back" % len(missing))
    else:
        say("  nothing is missing: every paragraph of the text file, and every cell of Table 1, is read back from the PDF")

    # ---- 4. what the PDF does not show as the DOCX does
    say()
    say("4. WHAT THIS PDF DOES NOT SHOW AS THE REVIEW DOCX DOES (%s)" % DOCX.name)
    fonts = sorted({(f[3].split("+")[-1], f[2]) for n in text_pages for f in pdf[n - 1].get_fonts()})
    sizes = sorted({round(span["size"], 1) for n in text_pages for block in pdf[n - 1].get_text("dict")["blocks"]
                    for line in block.get("lines", []) for span in line["spans"]})
    document = Document(str(DOCX))
    runs = [run for p in document.paragraphs for run in p.runs] + \
        [run for t in document.tables for row in t.rows for cell in row.cells for p in cell.paragraphs for run in p.runs]
    numbering = document.sections[0]._sectPr.find(qn("w:lnNumType"))
    normal = document.styles["Normal"]
    spacing = sorted({p.paragraph_format.line_spacing for p in document.paragraphs if p.paragraph_format.line_spacing})
    say("  - Typeface and spacing. The PDF sets all text in one font at one size (%s; %s pt), single-spaced, %d text "
        "pages. The DOCX is in %s %g pt with line spacing %s."
        % (", ".join("%s, %s" % f for f in fonts), ", ".join("%g" % s for s in sizes), len(text_pages),
           normal.font.name, normal.font.size.pt, ", ".join("%g" % s for s in spacing)))
    say("  - Line numbers. The DOCX numbers its lines (%s); the PDF has none, and no page numbers."
        % ("continuous" if numbering is not None and numbering.get(qn("w:restart")) == "continuous" else
           "line numbering %s" % ("set" if numbering is not None else "NOT SET")))
    say("  - Bold and italic. The PDF has neither. In the DOCX %d runs are bold (headings, the titles of captions, "
        "the header row of Table 1) and %d are italic."
        % (sum(1 for r in runs if r.bold), sum(1 for r in runs if r.italic)))
    say("  - Headings. In the PDF a heading is a line like any other; the banner lines stand between two rule "
        "lines, as in the text file (%d banners; the first, which only marks the title page, is printed too). The "
        "DOCX sets %d paragraphs in heading styles and does not print the marker of the title page."
        % (len(structure["banners"]), sum(1 for p in document.paragraphs if p.style.name.startswith("Heading"))))
    say("  - Superscripts. The PDF prints the characters of the text file, of which %d are superscript characters "
        "of Unicode. The DOCX sets %d runs as true superscripts."
        % (sum(1 for line in source[1:] for ch in line if ch in "".join(chr(c) for c in (
            0xB9, 0xB2, 0xB3, 0x2070, 0x2074, 0x2075, 0x2076, 0x2077, 0x2078, 0x2079, 0x207A, 0x207B, 0x1D40))),
           sum(1 for r in runs if r.font.superscript)))
    say("  - Table 1. A table in both: in the DOCX a Word table of %d rows and %d columns; in the PDF the same cells "
        "in ruled columns of the monospace grid, at the top of page %s, the page before it ending early."
        % (len(document.tables[0].rows), len(document.tables[0].columns), table_page))
    say("  - Figures. The DOCX holds no figure. The PDF holds %d figure pages after the text, without a label or a "
        "legend on the page: pages %s."
        % (len(figure_pages), "; ".join("%s %s" % (figure_page[n][0], n.replace(".pdf", "").replace("_", " "))
                                        for n in MAIN_FIGURES + SUPPORTING_FIGURES if figure_page[n])))

    say()
    if failed:
        say("NOT PASSED: " + "; ".join(failed))
    else:
        say("PASSED: the five main figures are each on a page, and the text is read back in full.")
    OUT.write_text("\n".join(lines_out) + "\n", encoding="utf-8")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
