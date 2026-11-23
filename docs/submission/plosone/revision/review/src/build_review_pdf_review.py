#!/usr/bin/env python3
"""Assemble the review PDF of the REVISED paper: manuscript text (paginated) + the revised figures.

A copy of docs/submission/plosone/build_review_pdf.py, made for engineer brief 10A, third pass, Part 5 (paper
PONE-D-26-42571, major revision, 2026-11-22). The canonical script is not changed, and no PDF it wrote is touched.
As there: no LaTeX/LibreOffice needed, text pages via matplotlib, figures appended with pdfunite. Review-artifact
quality (monospace text, 96 characters to a line, 60 lines to a page); not the typeset submission. No word of the
paper is typed here.

Its output is untracked if the repository's ignore rules say so, and is stale unless you rebuild it here.

Changes against the canonical script, each marked "change N" where it stands:

  1. It reads docs/submission/plosone/revision/text/manuscript_combined.txt, as UTF-8, and, for the two marker
     lines of Table 1 and the character that separates its cells, manuscript_structure.json beside it.
  2. It takes the five revised main figures, docs/submission/plosone/revision/figures/out/Fig1.pdf to Fig5.pdf.
  3. It writes docs/submission/plosone/revision/review/CellWarp_PLOSONE_review_revised.pdf. The temporary PDF of
     the text pages is written beside it and removed at the end, as in the canonical script.
  4. Table 1, which the text of July did not have. In the text file the table stands between two marker lines,
     one row to a line, the cells separated by a tab, under its title and above its legend. It is set as a table:
       - the cells stand in six columns of the script's own monospace grid, each cell wrapped inside its column,
         with rules around the cells drawn by matplotlib, the script's library (lines; not matplotlib's table
         object, which neither wraps a cell nor follows a grid of lines). The two marker lines are not printed;
       - the columns take the proportions of the columns of the table in the review DOCX (the line
         TABLE_COLUMN_WIDTHS of build_manuscript_docx_review.py, same folder), in whole characters that add up to
         the 96 of a line;
       - the title of the table starts a page, so that the table has known room: the title lines and the lines
         of the table are placed one by one from the top of that page, GRID_ADVANCE points apart, and the text
         that follows is set under them as the canonical script sets a page (one block). On every other page
         nothing changes. The page before the table is therefore shorter than 60 lines.
  5. The five revised supporting figures follow the main ones (S1_Fig.pdf to S5_Fig.pdf of the same folder): the
     script's way of adding a figure page needs no more than a path in its list. A figure page carries no label,
     here as in the canonical script; the pages follow the text in the order of the list.
  6. The font of the text is embedded as TrueType (matplotlib's pdf.fonttype 42) and not as Type 3, its default.
     With the default, matplotlib draws every character outside Latin-1 as a shape (the Greek letters, the minus
     sign, the superscripts and the en dash among them), and such a character cannot be read back from the file,
     searched or copied. The font, its size, the baseline of every line and the width of every character are the
     same under both; a trial with the default showed it (IMPLEMENTATION_NOTES_brief10a_pass3.md).

Everything else is the canonical script: the wrap of a paragraph (96 characters, no word broken, no break at a
hyphen), 60 lines to a page, monospace at 7.2 pt on a page of 8.5 by 11 in, every line of the text file printed
as it stands (the banner and rule lines too), no page numbers.

Usage:  .venv/bin/python -I -B docs/submission/plosone/revision/review/src/build_review_pdf_review.py
"""
import ast, json, re, subprocess, textwrap, pathlib, shutil
import matplotlib; matplotlib.use("Agg")
matplotlib.rcParams["pdf.fonttype"] = 42                               # change 6
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.font_manager import FontProperties                     # change 4 (the width of a character)
from matplotlib.lines import Line2D                                    # change 4 (the rules of the table)
from matplotlib.textpath import TextToPath                             # change 4 (the width of a character)

HERE = pathlib.Path(__file__).resolve().parent
REVISION = HERE.parent.parent
TXT = REVISION/"text"/"manuscript_combined.txt"                        # change 1
STRUCTURE = REVISION/"text"/"manuscript_structure.json"                # change 1
FIGDIR = REVISION/"figures"/"out"                                      # change 2
FIGS = ([FIGDIR/f"Fig{n}.pdf" for n in range(1, 6)]                    # change 2
        + [FIGDIR/f"S{n}_Fig.pdf" for n in range(1, 6)])               # change 5
OUT = REVISION/"review"/"CellWarp_PLOSONE_review_revised.pdf"          # change 3
TEXT_PDF = REVISION/"review"/"_manuscript_text.pdf"                    # change 3
DOCX_BUILDER = HERE/"build_manuscript_docx_review.py"                  # change 4 (the proportions of the columns)

WRAP = 96          # chars per line
LINES_PER_PAGE = 60
FONT = "monospace"; SIZE = 7.2
PAGE_W, PAGE_H = 8.5, 11            # inches, as in the canonical script
X0, Y0 = 0.08, 0.955                # where the canonical script puts the text of a page (fractions of the page)
GRID_ADVANCE = SIZE * 1.2           # change 4: points from one line to the next where lines are placed one by one
GRID_ASCENT = SIZE * 0.76           # change 4: points from the top of such a line to its baseline
RULE_WIDTH = 0.4                    # change 4: points

def wrap(para):
    return textwrap.wrap(para, WRAP, break_long_words=False, break_on_hyphens=False) or [""]

def column_widths(n_columns):
    """change 4: the widths of the columns in characters, in the proportions of the table of the review DOCX."""
    found = re.findall(r"^TABLE_COLUMN_WIDTHS = (\{.*\})$", DOCX_BUILDER.read_text(encoding="utf-8"), flags=re.M)
    if len(found) != 1 or n_columns not in ast.literal_eval(found[0]):
        raise SystemExit(f"no column widths for a table of {n_columns} columns in {DOCX_BUILDER.name}")
    twips = ast.literal_eval(found[0])[n_columns]
    exact = [WRAP * t / sum(twips) for t in twips]
    chars = [int(x) for x in exact]
    for k in sorted(range(n_columns), key=lambda k: exact[k] - chars[k], reverse=True)[:WRAP - sum(chars)]:
        chars[k] += 1
    return chars

def table_block(rows):
    """change 4: the lines of a table on the monospace grid. Returns (lines, rule lines, column bounds): a rule
    stands in the middle of each empty line named in `rule lines`; the bounds are in characters from the left."""
    widths = column_widths(len(rows[0]))
    cells = [[textwrap.wrap(cell, w - 2, break_long_words=False, break_on_hyphens=True) or [""]
              for cell, w in zip(row, widths)] for row in rows]
    for row in cells:
        for cell, w in zip(row, widths):
            if any(len(piece) > w - 2 for piece in cell):
                raise SystemExit(f"a word of a table cell is wider than its column of {w} characters: {cell}")
    lines, rules = [""], [0]
    for row in cells:
        for k in range(max(len(cell) for cell in row)):
            lines.append("".join((" " + (cell[k] if k < len(cell) else "")).ljust(w)
                                 for cell, w in zip(row, widths)).rstrip())
        rules.append(len(lines)); lines.append("")
    bounds = [sum(widths[:k]) for k in range(len(widths) + 1)]
    return lines, rules, bounds

def paginate(txt, markers):
    """A page is a dict: 'grid' (None, or the title and the table that open the page: change 4) and 'lines'."""
    begin, end = markers["begin"], markers["end"]
    separator = {"TAB": "\t"}[markers["cell_separator"]]
    paras = txt.split("\n")
    pages, page = [], {"grid": None, "lines": []}
    def room(pg):
        return LINES_PER_PAGE - len(pg["lines"]) - (len(pg["grid"]["lines"]) if pg["grid"] else 0)
    k = 0
    while k < len(paras):
        para = paras[k]
        if k + 1 < len(paras) and paras[k + 1] == begin:                # change 4: the title of a table
            last = paras.index(end, k + 1)
            title = wrap(para)
            lines, rules, bounds = table_block([row.split(separator) for row in paras[k + 2:last]])
            if page["lines"] or page["grid"]:
                pages.append(page)
            page = {"grid": {"lines": title + lines, "rules": [len(title) + r for r in rules], "bounds": bounds},
                    "lines": []}
            if room(page) < 0:
                raise SystemExit("the table does not fit on one page")
            k = last + 1
            continue
        for line in ([""] if para.strip() == "" else wrap(para)):
            if room(page) == 0:
                pages.append(page); page = {"grid": None, "lines": []}
            page["lines"].append(line)
        k += 1
    if page["lines"] or page["grid"]:
        pages.append(page)
    return pages

def render_text_pdf(pages):
    prop = FontProperties(family=FONT, size=SIZE)
    measure = TextToPath()                                              # change 4: the advance of one character, in points
    char_w = (measure.get_text_width_height_descent("M" * 110, prop, False)[0]
              - measure.get_text_width_height_descent("M" * 10, prop, False)[0]) / 100.0
    with PdfPages(TEXT_PDF) as pdf:
        for pg in pages:
            fig = plt.figure(figsize=(PAGE_W, PAGE_H)); fig.patch.set_facecolor("white")
            top = Y0
            if pg["grid"]:                                              # change 4
                grid = pg["grid"]
                def x(chars): return X0 + chars * char_w / (PAGE_W * 72)
                def y(line): return Y0 - (line + 0.5) * GRID_ADVANCE / (PAGE_H * 72)
                for k, line in enumerate(grid["lines"]):
                    if line:
                        fig.text(X0, Y0 - (k * GRID_ADVANCE + GRID_ASCENT) / (PAGE_H * 72), line, family=FONT,
                                 fontsize=SIZE, va="baseline", ha="left")
                for line in grid["rules"]:
                    fig.add_artist(Line2D([x(grid["bounds"][0]), x(grid["bounds"][-1])], [y(line), y(line)],
                                          transform=fig.transFigure, color="black", linewidth=RULE_WIDTH))
                for chars in grid["bounds"]:
                    fig.add_artist(Line2D([x(chars), x(chars)], [y(grid["rules"][0]), y(grid["rules"][-1])],
                                          transform=fig.transFigure, color="black", linewidth=RULE_WIDTH))
                top = Y0 - len(grid["lines"]) * GRID_ADVANCE / (PAGE_H * 72)
            fig.text(X0, top, "\n".join(pg["lines"]), family=FONT, fontsize=SIZE, va="top", ha="left")
            pdf.savefig(fig); plt.close(fig)

def main():
    markers = json.loads(STRUCTURE.read_text(encoding="utf-8"))["table_markers"]        # change 1
    pages = paginate(TXT.read_text(encoding="utf-8"), markers)                          # change 1
    render_text_pdf(pages)
    print(f"text pages: {len(pages)}")
    for n, pg in enumerate(pages, 1):                                                   # change 4
        if pg["grid"]:
            print(f"a table opens text page {n}: {len(pg['grid']['lines'])} lines for its title and its rows, "
                  f"columns of {[b - a for a, b in zip(pg['grid']['bounds'], pg['grid']['bounds'][1:])]} characters; "
                  f"the page before it holds {len(pages[n - 2]['lines']) if n > 1 else 0} lines")
    parts = [str(TEXT_PDF)] + [str(f) for f in FIGS if f.exists()]
    missing = [f.name for f in FIGS if not f.exists()]
    if missing: print("WARNING missing figure PDFs:", missing)
    if shutil.which("pdfunite"):
        subprocess.run(["pdfunite"] + parts + [str(OUT)], check=True)
    else:
        subprocess.run(["gs","-dBATCH","-dNOPAUSE","-q","-sDEVICE=pdfwrite",
                        f"-sOutputFile={OUT}"] + parts, check=True)
    TEXT_PDF.unlink(missing_ok=True)
    print("figure pages, in this order after the text:", ", ".join(f.name for f in FIGS if f.exists()))   # change 5
    print("wrote", OUT, "(", len(parts), "parts: text +", len(parts)-1, "figures )")

if __name__ == "__main__":
    main()
