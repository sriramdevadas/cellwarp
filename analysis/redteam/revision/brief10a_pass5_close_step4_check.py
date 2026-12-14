#!/usr/bin/env python3
"""
brief10a_pass5_close_step4_check.py -- closing step of the fifth pass of brief 10A, Step 4: the review copies and
the review PDF of docs/submission/plosone/revision/review/, as rebuilt from the text of Step 3, against those of the
fifth build (commit FIFTH_BUILD).

Paper PONE-D-26-42571, major revision, 2026-12-13. The script changes nothing but its own record,
brief10a_pass5_close_step4_check.txt. It builds nothing and starts no window application: the DOCX files are read
with python-docx and as zip packages, the PDF with PyMuPDF. The files of the fifth build are read from the
repository with git show.

What the brief of the closing step expects (Step 4): each DOCX differs from the fifth build in the one number of the
legend of S2 Fig and in nothing else of its text; the PDF has 38 pages, and its ten figure pages are those of the
fifth build pixel for pixel; no word is added to NOT_A_GENUS.

Parts of the record:

  1. The files of review/ against the fifth build.
  2. The clean DOCX: the parts of the package that differ; its paragraphs and table cells, with the runs of each
     and their formatting; the paragraphs that differ, and in them the characters.
  3. The marked-up DOCX: the same; and for every paragraph its two readings, the submitted one (the runs that are
     not underlined as new) and the revised one (the runs that are not struck through as gone).
  4. line_map.csv: the cells that differ, by column.
  5. The review PDF: pages; the ten figure pages, pixel by pixel at DPI; the text pages, by their words and their
     pixels.
  6. The scripts of review/src/ and the list NOT_A_GENUS of the builder copy.

No string of manuscript text is typed here: the number that differs is read from the two builds of the text file.

Exit status: 0 when everything that the brief expects holds; 1 when a part does not; 2 when a part of this script
could not be made.

Usage:  .venv/bin/python -I -B analysis/redteam/revision/brief10a_pass5_close_step4_check.py
"""

import ast
import csv
import hashlib
import io
import re
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
REV = "docs/submission/plosone/revision"
REVIEW = REV + "/review"
TEXT = REV + "/text/manuscript_combined.txt"
CLEAN = "CellWarp_PLOSONE_manuscript_revised.docx"
MARKUP = "CellWarp_PLOSONE_manuscript_markup.docx"
PDF = "CellWarp_PLOSONE_review_revised.pdf"
LINE_MAP = "line_map.csv"
BUILDER = "src/build_manuscript_docx_review.py"
FIFTH_BUILD = "fff6f32"
OUT = HERE / "brief10a_pass5_close_step4_check.txt"
EXPECTED_PAGES = 38         # Step 4 of the brief of the closing step
FIGURE_PAGES = 10
DPI = 150

sys.dont_write_bytecode = True


def git(*args):
    done = subprocess.run(["git", *args], capture_output=True, cwd=str(REPO))
    if done.returncode != 0:
        raise RuntimeError("git %s: %s" % (" ".join(args), done.stderr.decode("utf-8", "replace").strip()))
    return done.stdout


def fifth(path):
    return git("show", "%s:%s" % (FIFTH_BUILD, path))


def md5(data):
    return hashlib.md5(data).hexdigest()


def blocks_of(data):
    """The paragraphs of a DOCX in the order of its body, those of the cells of a table in their place: for each
    its style, its text and its runs with their formatting."""
    from docx import Document
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    doc = Document(io.BytesIO(data))
    out = []

    def add(p, where):
        runs = [(r.text, bool(r.bold), bool(r.italic), bool(r.font.underline), bool(r.font.strike),
                 bool(r.font.superscript), bool(r.font.subscript), str(r.font.color.rgb), str(r.font.size),
                 str(r.font.name)) for r in p.runs]
        out.append({"where": where, "style": p.style.name if p.style is not None else "", "text": p.text, "runs": runs})

    for child in doc.element.body.iterchildren():
        tag = child.tag.rsplit("}", 1)[1]
        if tag == "p":
            add(Paragraph(child, doc), "body")
        elif tag == "tbl":
            table = Table(child, doc)
            for i, row in enumerate(table.rows):
                for j, cell in enumerate(row.cells):
                    for p in cell.paragraphs:
                        add(p, "table, row %d, column %d" % (i + 1, j + 1))
    return out


def parts_that_differ(a, b):
    za, zb = zipfile.ZipFile(io.BytesIO(a)), zipfile.ZipFile(io.BytesIO(b))
    na, nb = za.namelist(), zb.namelist()
    return na, nb, [n for n in na if n in nb and za.read(n) != zb.read(n)], za, zb


def places(x, y):
    """The places at which two strings of the same length differ; None when the lengths differ."""
    return [k for k in range(len(x)) if x[k] != y[k]] if len(x) == len(y) else None


def number_around(line, place):
    """The run of digits and full stops of a line that holds a place (counted from 0)."""
    start, end = place, place + 1
    while start > 0 and (line[start - 1].isdigit() or line[start - 1] == "."):
        start -= 1
    while end < len(line) and (line[end].isdigit() or line[end] == "."):
        end += 1
    return line[start:end].rstrip(".")


def xml_paragraphs(xml):
    """The XML of the main part of a DOCX, cut before every paragraph."""
    return re.split(r"(?=<w:p[ >])", xml)


def main():
    import fitz
    w = []
    w.append("Closing step of the fifth pass of brief 10A, Step 4: the review copies and the review PDF of %s/ against "
             "the fifth build" % REVIEW)
    w.append("Written by analysis/redteam/revision/brief10a_pass5_close_step4_check.py. The fifth build is commit %s; "
             "its files are read from the repository. Nothing is built here." % FIFTH_BUILD)
    w.append("")

    # ---- the number that differs, from the two builds of the text file -------------------------------------
    t_old, t_new = fifth(TEXT).decode("utf-8").split("\n"), (REPO / TEXT).read_text(encoding="utf-8").split("\n")
    t_lines = [k for k in range(max(len(t_old), len(t_new))) if t_old[k:k + 1] != t_new[k:k + 1]]
    if len(t_lines) != 1 or len(t_old) != len(t_new):
        raise RuntimeError("the text file does not differ from the fifth build in one line")
    line = t_lines[0]
    t_places = places(t_old[line], t_new[line])
    if not t_places or len(t_places) != 1:
        raise RuntimeError("line %d of the text file does not differ in one character" % (line + 1))
    was, now = number_around(t_old[line], t_places[0]), number_around(t_new[line], t_places[0])
    title = t_new[line - 1]
    w.append("The text of Step 3: %s differs from the fifth build in line %d alone, in one character; the number that "
             "holds it reads %s in the fifth build and %s now. The line is the legend of the caption whose title is "
             "line %d, which begins '%s'."
             % (TEXT.rsplit("/", 1)[1], line + 1, was, now, line, title.split(". ")[0] + "."))
    w.append("")

    # ---- 1. the files of review/ ---------------------------------------------------------------------------
    w.append("1. The files of %s/ against the fifth build" % REVIEW)
    listing = [x for x in git("ls-tree", "-r", "--name-only", FIFTH_BUILD, REVIEW + "/").decode("utf-8").split("\n") if x]
    on_disk = sorted(str(p.relative_to(REPO)) for p in (REPO / REVIEW).rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    differ = [x for x in listing if not (REPO / x).is_file() or (REPO / x).read_bytes() != fifth(x)]
    w.append("   Files of the folder in the fifth build: %d; on disk now: %d, the same names: %s. Files that differ from "
             "the fifth build: %d." % (len(listing), len(on_disk), sorted(listing) == on_disk, len(differ)))
    for x in differ:
        a, b = fifth(x), (REPO / x).read_bytes()
        w.append("      %-48s md5 %s -> %s; %d -> %d bytes" % (x[len(REVIEW) + 1:], md5(a), md5(b), len(a), len(b)))
    same = [x[len(REVIEW) + 1:] for x in listing if x not in differ]
    w.append("   Byte-identical to the fifth build: %d (%s)." % (len(same), ", ".join(same)))
    expected_files = sorted(REVIEW + "/" + n for n in (CLEAN, MARKUP, PDF, LINE_MAP, "build_manuscript_docx_review.report.txt"))
    files_hold = sorted(differ) == expected_files
    w.append("   The files that differ are the two DOCX files, the PDF, the line map and the report of the builder, and no "
             "other: %s." % files_hold)
    report_old = fifth(REVIEW + "/build_manuscript_docx_review.report.txt").decode("utf-8").split("\n")
    report_new = (REPO / REVIEW / "build_manuscript_docx_review.report.txt").read_text(encoding="utf-8").split("\n")
    report_lines = [k + 1 for k in range(max(len(report_old), len(report_new))) if report_old[k:k + 1] != report_new[k:k + 1]]
    report_holds = len(report_lines) == 1 and "md5 of the source" in report_new[report_lines[0] - 1]
    w.append("   The report of the builder differs in line%s %s of its %d lines: the line with the md5 of the source and no "
             "other: %s. Its counts are those of the fifth build (%s)."
             % ("" if len(report_lines) == 1 else "s", ", ".join(map(str, report_lines)), len(report_new) - 1, report_holds,
                "; ".join(" ".join(x.split()) for x in report_new if re.match(r"\s+(paragraphs, all|joined characters|joined words|character-identical)", x))))
    w.append("")

    # ---- 2 and 3. the two DOCX files -----------------------------------------------------------------------
    docx_holds = {}
    for number, name, marked in ((2, CLEAN, False), (3, MARKUP, True)):
        a, b = fifth(REVIEW + "/" + name), (REPO / REVIEW / name).read_bytes()
        w.append("%d. %s" % (number, name))
        na, nb, parts, za, zb = parts_that_differ(a, b)
        w.append("   Parts of the package: %d in the fifth build, %d now, the same names: %s. Parts whose bytes differ: %d%s."
                 % (len(na), len(nb), na == nb, len(parts), (" (" + ", ".join(parts) + ")") if parts else ""))
        xa, xb = za.read("word/document.xml").decode("utf-8"), zb.read("word/document.xml").decode("utf-8")
        pa, pb = xml_paragraphs(xa), xml_paragraphs(xb)
        xml_differ = [k for k in range(min(len(pa), len(pb))) if pa[k] != pb[k]]
        w.append("   word/document.xml: %d characters in the fifth build, %d now; cut before every paragraph it has %d "
                 "pieces in the fifth build and %d now; pieces that differ: %d."
                 % (len(xa), len(xb), len(pa), len(pb), len(xml_differ) + abs(len(pa) - len(pb))))
        ba, bb = blocks_of(a), blocks_of(b)
        text_differ = [k for k in range(min(len(ba), len(bb))) if ba[k]["text"] != bb[k]["text"]]
        any_differ = [k for k in range(min(len(ba), len(bb))) if ba[k] != bb[k]]
        w.append("   Paragraphs, those of the cells of Table 1 in their place: %d in the fifth build, %d now. Paragraphs "
                 "whose text differs: %d. Paragraphs of which anything differs (style, text, the cut into runs, or the "
                 "formatting of a run: bold, italic, underline, strike, superscript, subscript, color, size, font): %d."
                 % (len(ba), len(bb), len(text_differ), len(any_differ)))
        holds = len(ba) == len(bb) and len(any_differ) == 1 and text_differ == any_differ and parts == ["word/document.xml"] \
            and len(xml_differ) == 1 and len(pa) == len(pb) and na == nb
        for k in any_differ[:5]:
            x, y = ba[k], bb[k]
            w.append("      paragraph %d (%s; style '%s'): %d characters in the fifth build, %d now; %d runs in the fifth "
                     "build, %d now."
                     % (k + 1, y["where"], y["style"], len(x["text"]), len(y["text"]), len(x["runs"]), len(y["runs"])))
            if not marked:
                where = places(x["text"], y["text"])
                one = where is not None and len(where) == 1
                runs_differ = [i for i in range(min(len(x["runs"]), len(y["runs"]))) if x["runs"][i] != y["runs"][i]]
                run_one = (len(x["runs"]) == len(y["runs"]) and len(runs_differ) == 1
                           and x["runs"][runs_differ[0]][1:] == y["runs"][runs_differ[0]][1:])
                w.append("         characters of its text that differ: %s%s. Runs that differ: %d; that run differs in its "
                         "text alone, its formatting being the same: %s."
                         % (len(where) if where is not None else "the lengths differ",
                            (" (character %d: the number that holds it reads %s in the fifth build and %s now)"
                             % (where[0] + 1, number_around(x["text"], where[0]), number_around(y["text"], where[0]))) if one else "",
                            len(runs_differ), run_one))
                is_text = y["text"] == title + " " + t_new[line] and x["text"] == t_old[line - 1] + " " + t_old[line]
                w.append("         the paragraph is line %d of the text file (the title of the caption), a blank and line %d "
                         "(its legend), in the fifth build and now: %s." % (line, line + 1, is_text))
                holds = holds and one and run_one and is_text \
                    and (number_around(x["text"], where[0]), number_around(y["text"], where[0])) == (was, now)
            else:
                def reading(block, leave_out):
                    return "".join(r[0] for r in block["runs"] if not r[leave_out])
                sub_x, sub_y = reading(x, 3), reading(y, 3)          # without the underlined runs
                rev_x, rev_y = reading(x, 4), reading(y, 4)          # without the struck runs
                where = places(rev_x, rev_y)
                one = where is not None and len(where) == 1
                w.append("         its submitted reading (the runs that are not underlined) is the same in both builds: %s "
                         "(%d characters). Its revised reading (the runs that are not struck through): %d characters in "
                         "the fifth build, %d now; characters that differ: %s%s."
                         % (sub_x == sub_y, len(sub_y), len(rev_x), len(rev_y),
                            len(where) if where is not None else "the lengths differ",
                            (" (the number that holds it reads %s in the fifth build and %s now)"
                             % (number_around(rev_x, where[0]), number_around(rev_y, where[0]))) if one else ""))
                is_legend = rev_y == t_new[line] and rev_x == t_old[line]
                before_it = bb[k - 1]["text"] == title if k else False
                w.append("         its revised reading is line %d of the text file (the legend), in the fifth build and now: "
                         "%s; the paragraph before it is line %d (the title of the caption): %s."
                         % (line + 1, is_legend, line, before_it))
                gone = [r for r in x["runs"] if r not in y["runs"]]
                new = [r for r in y["runs"] if r not in x["runs"]]

                def mark(r):
                    return "struck through" if r[4] else "underlined" if r[3] else "not marked"
                w.append("         runs of the fifth build that are not runs now: %d (%s); runs now that the fifth build did "
                         "not have: %d (%s). The text of the runs that are gone, joined, is the text of the new runs that "
                         "are not underlined, joined: %s; the new run that is underlined is the new run that is struck "
                         "through with the one character changed: %s."
                         % (len(gone), "; ".join("'%s', %s" % (r[0], mark(r)) for r in gone[:3]),
                            len(new), "; ".join("'%s', %s" % (r[0], mark(r)) for r in new[:6]),
                            "".join(r[0] for r in gone) == "".join(r[0] for r in new if not r[3]),
                            [r[0].replace(now, was) for r in new if r[3]] == [r[0] for r in new if r[4]]))
                holds = holds and sub_x == sub_y and one and is_legend and before_it \
                    and (number_around(rev_x, where[0]), number_around(rev_y, where[0])) == (was, now) \
                    and "".join(r[0] for r in gone) == "".join(r[0] for r in new if not r[3]) \
                    and [r[0].replace(now, was) for r in new if r[3]] == [r[0] for r in new if r[4]] \
                    and len([r for r in new if r[3]]) == 1
        if marked:
            def reading_all(blocks, leave_out):
                return ["".join(r[0] for r in blk["runs"] if not r[leave_out]) for blk in blocks]
            sub_same = reading_all(ba, 3) == reading_all(bb, 3)
            rev = [k for k, (x, y) in enumerate(zip(reading_all(ba, 4), reading_all(bb, 4))) if x != y]
            w.append("   Over all paragraphs: the submitted reading is the same in both builds: %s; paragraphs whose revised "
                     "reading differs: %d. Runs struck through: %d in the fifth build, %d now; runs underlined: %d and %d."
                     % (sub_same, len(rev), sum(r[4] for blk in ba for r in blk["runs"]), sum(r[4] for blk in bb for r in blk["runs"]),
                        sum(r[3] for blk in ba for r in blk["runs"]), sum(r[3] for blk in bb for r in blk["runs"])))
            holds = holds and sub_same and rev == any_differ
        docx_holds[name] = holds
        w.append("   So %s differs from the fifth build in the one number of the legend of that caption and in nothing "
                 "else of its text or its formatting: %s." % (name, holds))
        w.append("")

    # ---- 4. the line map -----------------------------------------------------------------------------------
    w.append("4. %s" % LINE_MAP)
    old_rows = list(csv.DictReader(io.StringIO(fifth(REVIEW + "/" + LINE_MAP).decode("utf-8"), newline="")))
    new_rows = list(csv.DictReader((REPO / REVIEW / LINE_MAP).open(newline="", encoding="utf-8")))
    columns = list(new_rows[0].keys())
    cells = [(k, c) for k in range(min(len(old_rows), len(new_rows))) for c in columns if old_rows[k].get(c) != new_rows[k].get(c)]
    by_column = {c: [k for k, cc in cells if cc == c] for c in columns}
    steps = sorted({int(new_rows[k]["input_line"]) - int(old_rows[k]["input_line"]) for k in by_column["input_line"]})
    files = sorted({new_rows[k]["input_file"] for k in by_column["input_line"]})
    all_supp = [k for k, r in enumerate(new_rows) if r["input_file"] != "MAIN_TEXT_PROPOSED.md"]
    map_holds = (len(old_rows) == len(new_rows) and list(old_rows[0].keys()) == columns
                 and all(not v for c, v in by_column.items() if c != "input_line")
                 and by_column["input_line"] == all_supp and len(steps) == 1)
    w.append("   Rows: %d in the fifth build, %d now; the same %d columns: %s. Cells that differ: %d, by column: %s."
             % (len(old_rows), len(new_rows), len(columns), list(old_rows[0].keys()) == columns, len(cells),
                "; ".join("%s %d" % (c, len(v)) for c, v in by_column.items() if v) or "none"))
    w.append("   The cells that differ are the line in the input file of the %d rows of %s, each %s than in the fifth "
             "build (the head of the sixth issue is that much shorter); they are all the rows of that file: %s. No "
             "other cell differs, the lines of the revised and of the submitted text among them: %s."
             % (len(by_column["input_line"]), " and ".join(files),
                " or ".join("%d lower" % -s if s < 0 else "%d higher" % s for s in steps),
                by_column["input_line"] == all_supp, map_holds))
    w.append("")

    # ---- 5. the review PDF ---------------------------------------------------------------------------------
    w.append("5. %s" % PDF)
    old_pdf, new_pdf = fifth(REVIEW + "/" + PDF), (REPO / REVIEW / PDF).read_bytes()
    old, new = fitz.open(stream=old_pdf, filetype="pdf"), fitz.open(stream=new_pdf, filetype="pdf")
    w.append("   Pages: %d in the fifth build, %d now (the brief: %d). Bytes: %d and %d. md5: %s and %s."
             % (len(old), len(new), EXPECTED_PAGES, len(old_pdf), len(new_pdf), md5(old_pdf), md5(new_pdf)))
    first_figure = len(new) - FIGURE_PAGES
    scale = 72.0 / DPI
    pixel_pages, word_pages, figure_same = [], [], []
    for n in range(min(len(old), len(new))):
        a, b = old[n].get_pixmap(dpi=DPI, alpha=False), new[n].get_pixmap(dpi=DPI, alpha=False)
        same_size = (a.width, a.height) == (b.width, b.height)
        same_pixels = same_size and a.samples == b.samples
        wa, wb = [x[4] for x in old[n].get_text("words")], [x[4] for x in new[n].get_text("words")]
        if n >= first_figure:
            figure_same.append(same_pixels and wa == wb)
        if wa != wb:
            word_pages.append((n, wa, wb))
        if not same_pixels:
            box = None
            if same_size:
                width, height, c = a.width, a.height, a.n
                rows = [y for y in range(height) if a.samples[y * width * c:(y + 1) * width * c] != b.samples[y * width * c:(y + 1) * width * c]]
                cols = set()
                for y in rows:
                    ra, rb = a.samples[y * width * c:(y + 1) * width * c], b.samples[y * width * c:(y + 1) * width * c]
                    cols.update(x for x in range(width) if ra[x * c:(x + 1) * c] != rb[x * c:(x + 1) * c])
                count = sum(1 for y in rows for x in cols
                            if a.samples[(y * width + x) * c:(y * width + x + 1) * c] != b.samples[(y * width + x) * c:(y * width + x + 1) * c])
                box = (min(cols) * scale, (max(cols) + 1) * scale, min(rows) * scale, (max(rows) + 1) * scale, count, width * height)
            pixel_pages.append((n, box))
    w.append("   The ten figure pages, pages %d to %d: rendered at %d dpi, pages whose every pixel is that of the fifth "
             "build, and whose words are too: %d of %d."
             % (first_figure + 1, len(new), DPI, sum(figure_same), len(figure_same)))
    w.append("   The text pages, pages 1 to %d: pages whose words differ from the fifth build: %d%s; pages with a pixel that "
             "differs at %d dpi: %d%s."
             % (first_figure, len([p for p in word_pages if p[0] < first_figure]),
                (" (page %s)" % ", ".join(str(p[0] + 1) for p in word_pages)) if word_pages else "", DPI,
                len([p for p in pixel_pages if p[0] < first_figure]),
                (" (page %s)" % ", ".join(str(p[0] + 1) for p in pixel_pages)) if pixel_pages else ""))
    words_hold = True
    for n, wa, wb in word_pages:
        pairs = [(x, y) for x, y in zip(wa, wb) if x != y] if len(wa) == len(wb) else None
        words_hold = words_hold and pairs is not None and len(pairs) == 1 \
            and was in pairs[0][0] and now in pairs[0][1] and pairs[0][0].replace(was, now) == pairs[0][1]
        w.append("      page %d: %d words in the fifth build, %d now; words that differ: %s%s."
                 % (n + 1, len(wa), len(wb), len(pairs) if pairs is not None else "the counts differ",
                    "".join(" ('%s' in the fifth build, '%s' now)" % p for p in (pairs or [])[:4])))
    for n, box in pixel_pages:
        if box:
            words_near = [x[4] for x in new[n].get_text("words")
                          if x[0] < box[1] and x[2] > box[0] and x[1] < box[3] and x[3] > box[2]]
            w.append("      page %d: %d of %d pixels differ, all of them in x %.1f to %.1f, y %.1f to %.1f pt (%.1f x %.1f pt); "
                     "the words of the page that touch that rectangle: %s."
                     % (n + 1, box[4], box[5], box[0], box[1], box[2], box[3], box[1] - box[0], box[3] - box[2],
                        ", ".join("'%s'" % x for x in words_near) or "none"))
            words_hold = words_hold and len(words_near) == 1 and now in words_near[0]
        else:
            w.append("      page %d: the size of the page differs" % (n + 1))
            words_hold = False
    pdf_holds = (len(new) == EXPECTED_PAGES and len(old) == len(new) and all(figure_same) and len(figure_same) == FIGURE_PAGES
                 and len(word_pages) == 1 and [p[0] for p in pixel_pages] == [p[0] for p in word_pages] and words_hold)
    check = (REPO / REVIEW / "review_pdf_check.txt").read_text(encoding="utf-8")
    w.append("   review_pdf_check.txt, written again by the unchanged check, is byte-identical to the fifth build: %s; its "
             "last line: '%s'." % ((REVIEW + "/review_pdf_check.txt") not in differ, check.rstrip("\n").split("\n")[-1]))
    w.append("   So the PDF has %d pages, its ten figure pages are those of the fifth build pixel for pixel, and its text "
             "pages differ in the one number on one page and in nothing else: %s." % (len(new), pdf_holds))
    w.append("")

    # ---- 6. the scripts and NOT_A_GENUS --------------------------------------------------------------------
    w.append("6. The scripts of %s/src/, and the list NOT_A_GENUS" % REVIEW)
    scripts = [x for x in listing if x.startswith(REVIEW + "/src/")]
    scripts_same = [x for x in scripts if x not in differ]

    def genus_words(source):
        words = []
        for node in ast.parse(source).body:
            target = node.targets[0] if isinstance(node, ast.Assign) else node.target if isinstance(node, ast.AugAssign) else None
            if isinstance(target, ast.Name) and target.id == "NOT_A_GENUS":
                words += [c.value for c in ast.walk(node.value) if isinstance(c, ast.Constant) and isinstance(c.value, str)]
        return words
    g_old = genus_words(fifth(REVIEW + "/" + BUILDER).decode("utf-8"))
    g_new = genus_words((REPO / REVIEW / BUILDER).read_text(encoding="utf-8"))
    genus_holds = g_old == g_new and len(scripts_same) == len(scripts)
    w.append("   Files of src/: %d; byte-identical to the fifth build: %d. NOT_A_GENUS of %s: %d words in the fifth build, "
             "%d now, the same words: %s. So no word is added to NOT_A_GENUS, and no script of review/src/ is changed: %s."
             % (len(scripts), len(scripts_same), BUILDER, len(g_old), len(g_new), g_old == g_new, genus_holds))
    w.append("")

    # ---- the result ---------------------------------------------------------------------------------------
    w.append("Result")
    shown = [
        ("of the files of review/ the two DOCX files, the PDF, the line map and the report of the builder differ from the "
         "fifth build, and no other", files_hold and report_holds),
        ("%s differs in the one number of the legend and in nothing else of its text or formatting" % CLEAN, docx_holds[CLEAN]),
        ("%s differs in the one number of the legend and in nothing else of its text or formatting" % MARKUP, docx_holds[MARKUP]),
        ("%s differs in the line of each entry of the supporting input file and in no other cell" % LINE_MAP, map_holds),
        ("the PDF has %d pages, its ten figure pages are those of the fifth build pixel for pixel, and its text differs in "
         "the one number" % EXPECTED_PAGES, pdf_holds),
        ("no word is added to NOT_A_GENUS and no script of review/src/ is changed", genus_holds),
    ]
    w.extend("   %s: %s." % row for row in shown)
    all_hold = all(v for _, v in shown)
    w.append("   RESULT: %s" % ("every one of these holds: the review copies are those of the fifth build with the one number "
                                "of the legend of %s changed, %s to %s." % (title.split(". ")[0], was, now) if all_hold
                                else "NOT every one of these holds."))
    OUT.write_text("\n".join(w) + "\n", encoding="utf-8")
    print("\n".join(w))
    print("wrote %s (%d lines)" % (OUT.relative_to(REPO), len(w)))
    return 0 if all_hold else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:                  # a part of this script could not be made
        print("the check did not run: %s: %s" % (type(error).__name__, error))
        sys.exit(2)
