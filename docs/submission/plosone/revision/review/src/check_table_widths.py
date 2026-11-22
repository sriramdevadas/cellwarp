#!/usr/bin/env python3
"""
check_table_widths.py -- does a cell of Table 1 have to break inside a word? (brief 10A, second pass, Part 4)

Reads review/CellWarp_PLOSONE_manuscript_revised.docx as written and, for every cell of every table, measures the
pieces of its text that a word processor cannot break: a word, or the part of a word up to and including a hyphen
(a line may break after a hyphen and at a blank). Each piece is measured in Times New Roman at the size of the
document's body text, bold where the run is bold, with the font files of this machine, and compared with the room
inside the cell: the width the file gives the cell, less the left and right cell margins of the table style.

A piece wider than that room would have to break inside a word. The script lists every cell, gives for each column
its widest piece and the room, and ends with status 1 if a piece does not fit.

What this is and is not. It is arithmetic on font metrics, the same a word processor does when it sets a line; it
does not render the page. Another program, or a machine without Times New Roman, may set the text in a font with
other widths. The last line therefore says how much wider than Times New Roman a font could be before a piece
stops fitting.

Writes review/table1_widths_check.txt (what it prints).

Usage:  .venv/bin/python -I -B docs/submission/plosone/revision/review/src/check_table_widths.py
"""

import re
import sys
import zipfile
from pathlib import Path

try:
    import fitz                                 # PyMuPDF, used here only to read the widths of glyphs
    from docx import Document
except ImportError as exc:                      # pragma: no cover
    sys.exit("ERROR: PyMuPDF and python-docx are required: %s" % exc)

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
DOCX = REVIEW / "CellWarp_PLOSONE_manuscript_revised.docx"
OUT = REVIEW / "table1_widths_check.txt"
FONTS = {False: Path("/System/Library/Fonts/Supplemental/Times New Roman.ttf"),
         True: Path("/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf")}


def pieces(text):
    """The parts of a text that cannot break: split at blanks, and after every hyphen inside a word."""
    return [p for word in text.split(" ") for p in re.split(r"(?<=-)", word) if p]


def main():
    lines = []

    def say(text=""):
        lines.append(text)
        print(text)

    for bold, path in FONTS.items():
        if not path.is_file():
            sys.exit("check_table_widths: the font file %s is not on this machine; nothing was measured" % path)
    fonts = {bold: fitz.Font(fontfile=str(path)) for bold, path in FONTS.items()}
    document = Document(str(DOCX))
    styles = zipfile.ZipFile(DOCX).read("word/styles.xml").decode("utf-8")
    size = document.styles["Normal"].font.size.pt
    say("file: review/%s; body text %s %g pt; fonts measured: %s"
        % (DOCX.name, document.styles["Normal"].font.name, size, ", ".join(p.name for p in FONTS.values())))
    worst_overall = 0.0
    for k, table in enumerate(document.tables, 1):
        style = table.style.style_id
        block = re.search(r'<w:style [^>]*w:styleId="%s".*?</w:style>' % re.escape(style), styles, re.S)
        margins = re.search(r'<w:tblCellMar>.*?<w:left w:w="(\d+)".*?<w:right w:w="(\d+)".*?</w:tblCellMar>',
                            block.group(0) if block else "", re.S)
        if not margins:
            sys.exit("check_table_widths: the cell margins of the table style %r were not found" % style)
        left, right = int(margins.group(1)) / 20.0, int(margins.group(2)) / 20.0
        n_columns = len(table.columns)
        say()
        say("table %d: %d rows, %d columns; table style %r, cell margins %.1f pt left and %.1f pt right; "
            "layout fixed: %s" % (k, len(table.rows), n_columns, style, left, right, table.autofit is False))
        widest = [(0.0, "")] * n_columns
        room = [0.0] * n_columns
        too_wide = []
        for r, row in enumerate(table.rows):
            for c in range(n_columns):
                cell = table.cell(r, c)
                room[c] = cell.width.pt - left - right
                for paragraph in cell.paragraphs:
                    bold = any(run.bold for run in paragraph.runs)
                    for piece in pieces(paragraph.text):
                        width = fonts[bold].text_length(piece, fontsize=size)
                        if width > widest[c][0]:
                            widest[c] = (width, "%r, row %d%s" % (piece, r + 1, ", bold" if bold else ""))
                        if width > room[c]:
                            too_wide.append("row %d, column %d: %r is %.1f pt wide, the room is %.1f pt"
                                            % (r + 1, c + 1, piece, width, room[c]))
        say("  column  width (in)  room (pt)  widest piece that cannot break (pt)            piece / room")
        for c in range(n_columns):
            say("  %-7d %-11.2f %-10.1f %-48s %.2f" % (c + 1, table.columns[c].width.inches, room[c],
                                                       "%.1f  %s" % widest[c], widest[c][0] / room[c]))
            worst_overall = max(worst_overall, widest[c][0] / room[c])
        say("  header row: %s" % " | ".join(table.cell(0, c).text for c in range(n_columns)))
        header_pieces = [(piece, fonts[True].text_length(piece, fontsize=size), room[c])
                         for c in range(n_columns) for piece in pieces(table.cell(0, c).text)]
        say("  pieces of the header row that do not fit in their cell: %d of %d"
            % (sum(1 for _, width, space in header_pieces if width > space), len(header_pieces)))
        say("  pieces of any row that do not fit in their cell: %d" % len(too_wide))
        for line in too_wide:
            say("    " + line)
        if too_wide:
            OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
            return 1
    say()
    say("No cell has to break inside a word in Times New Roman. The tightest piece takes %.2f of its room, so a "
        "font up to %.0f%% wider than Times New Roman would still fit." % (worst_overall, (1 / worst_overall - 1) * 100))
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
