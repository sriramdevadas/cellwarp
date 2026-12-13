#!/usr/bin/env python3
"""
brief10a_pass5_s1fig_check.py -- what the rebuild of S1 Fig changed (brief 10A, fifth pass, Part 5, steps 3 to 5;
stop point 8).

Paper PONE-D-26-42571, major revision, 2026-12-13. It changes no figure. It reads the files of
docs/submission/plosone/revision/figures/ as they are now and as the commit FOURTH_BUILD holds them (read from the
repository with git show), and writes one record beside itself, brief10a_pass5_s1fig_check.txt. Made after
brief10a_pass4_s2fig_check.py, the script of the fourth pass, which stays as it is.

What must hold (the brief; if one does not, exit status 1, which is stop point 8):

  1. the files of S1 Fig in figures/out/ differ from the fourth build, in each format the build writes;
  2. every other file of figures/ is byte-identical to the fourth build, but for the panel script, the text audit and
     the check report: so every file of another figure of the paper (S2 Fig among them), the sheets of the build
     checks, the build reports and figure_values.json;
  3. out/text_audit.json differs in one text object of S1 Fig, the label, and in nothing else, and S1 Fig keeps the
     number of text objects it had; the number is given;
  4. out/check_report.json has all_pass true and no failure, and S1 Fig passes every format requirement it passed
     in the fourth build; the places where the report differs are listed and are all of S1 Fig;
  5. figure_values.json is byte-identical, and no entry of it is drawn as the label;
  6. in the text layer of the new S1_Fig.pdf no line reads a line that the label lost, the first of those lines
     stands nowhere, and the label stands on N_LABEL lines: one of them alone in the axes of panel E, the other in
     the key of another panel (a column of three or more lines of text that begin at the same x in its axes);
  7. step 5 of the brief, measured: in panel E the label stands to the right of the dashed line and inside the axes,
     and meets neither the curve with its band and its points, nor the shaded band across the axes or the text in
     it, nor a line of the frame, nor any other text. Two measures are taken. From the vector paths and the text of
     the PDF: the distance from the rectangle of the label to every path of the panel and to every other line of
     text. From the page rendered at DPI_NEAR: every pixel in a ring of RING points around the rectangle of the
     label is white, and the distance to the first pixel that is not white, looking left, right, up and down;
  8. the two pages rendered whole at DPI and compared pixel by pixel: every pixel that differs lies inside the axes
     of panel E, in the rectangle that holds the label as the fourth build drew it and the label as it is now.

No word of the figure is typed here: the label of each build is read from that build's text audit, and the letter of
a panel from the text layer (the single capital letter nearest to the upper left corner of its axes). The paths of
the panel are told apart by their form (dashed or not, filled or not, opaque or not, one rectangle or a polygon),
not by a colour typed here.

Usage:  .venv/bin/python -I -B analysis/redteam/revision/brief10a_pass5_s1fig_check.py
"""

import ast
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import fitz

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
FIGURES = REPO / "docs/submission/plosone/revision/figures"
FOURTH_BUILD = "c13e86f"
OUT = HERE / "brief10a_pass5_s1fig_check.txt"
S1 = "S1_Fig"                               # the name of the figure in the files of the build
PANEL = ("S1 Fig", "E")                     # the figure and the panel in figure_values.json
PANEL_SCRIPT = "src/polish_figS7.py"
N_LABEL = 2                                 # the brief, Part 5, step 4: the label stands twice in the text layer
DPI = 200
DPI_NEAR = 600
RING = 2.0                                  # points around the rectangle of the label that must be white
SKIN = 0.3                                  # points left out next to the rectangle (the edge of the letters)

sys.dont_write_bytecode = True


def then(rel):
    done = subprocess.run(["git", "show", "%s:%s" % (FOURTH_BUILD, (FIGURES / rel).relative_to(REPO))],
                          capture_output=True, cwd=str(REPO))
    return done.stdout if done.returncode == 0 else None


def md5(data):
    return hashlib.md5(data).hexdigest()


def walk(a, b, path=""):
    """Every place where two JSON values differ, as (path, value then, value now)."""
    if type(a) != type(b):
        yield path, a, b
    elif isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                yield path + "/" + k, a.get(k, "<absent>"), b.get(k, "<absent>")
            else:
                yield from walk(a[k], b[k], path + "/" + k)
    elif isinstance(a, list):
        if len(a) != len(b):
            yield path + " (length)", len(a), len(b)
        for i, (x, y) in enumerate(zip(a, b)):
            yield from walk(x, y, "%s[%d]" % (path, i))
    elif a != b:
        yield path, a, b


def box(r):
    return "x %.1f to %.1f, y %.1f to %.1f pt" % (r.x0, r.x1, r.y0, r.y1)


def text_lines(page):
    """Every line of the text layer as (its text, its rectangle)."""
    return [("".join(s["text"] for s in line["spans"]).strip(), fitz.Rect(line["bbox"]))
            for block in page.get_text("dict")["blocks"] for line in block.get("lines", [])]


def grounds_of(page):
    """The white, unstroked, filled paths of a page: the page itself and the ground of each axes."""
    return [d for d in page.get_drawings()
            if d.get("fill") and all(c > 0.999 for c in d["fill"]) and not d.get("color")]


def axes_of(page, rect):
    """The ground of the axes in which a rectangle lies: the smallest white ground that holds it, the page apart."""
    inside = [d["rect"] for d in grounds_of(page) if d["rect"].contains(rect) and d["rect"].width < page.rect.width - 1]
    return min(inside, key=lambda r: r.width * r.height) if inside else None


def letter_of(page, axes):
    """The panel letter of an axes: the single capital letter of the text layer nearest to its upper left corner
    among those that stand above its top edge and begin left of its left edge."""
    letters = [(w[4], fitz.Rect(w[:4])) for w in page.get_text("words")
               if len(w[4]) == 1 and w[4].isalpha() and w[4].isupper()]
    near = [(((axes.x0 - r.x0) ** 2 + (axes.y0 - r.y0) ** 2) ** 0.5, t) for t, r in letters
            if r.y0 < axes.y0 and r.x0 < axes.x0]
    return min(near)[1] if near else "?"


def is_dashed(d):
    return bool(d.get("dashes")) and d["dashes"].strip() not in ("[] 0", "")


def kind_of(d, axes):
    """What a path of the panel is, by its form."""
    q, kinds = d["rect"], {i[0] for i in d["items"]}
    fill, stroke = d.get("fill"), d.get("color")
    faint = fill is not None and (d.get("fill_opacity") or 1.0) < 0.999
    black = stroke is not None and all(c < 0.001 for c in stroke)
    if stroke and not fill and is_dashed(d) and q.width < 0.01:
        return "dashed vertical line"
    if faint and kinds == {"re"} and abs(q.width - axes.width) < 0.5:
        return "shaded band across the axes"
    if faint:
        return "band of the curve"
    if stroke and not fill and not is_dashed(d) and not black and len(d["items"]) > 1:
        return "curve"
    if fill and "c" in kinds:
        return "point of the curve"
    if black and len(d["items"]) == 1 and kinds == {"l"}:
        along_left = q.width < 0.01 and abs(q.x0 - axes.x0) < 0.05 and q.height > 0.9 * axes.height
        along_right = q.width < 0.01 and abs(q.x0 - axes.x1) < 0.05 and q.height > 0.9 * axes.height
        along_bottom = q.height < 0.01 and abs(q.y0 - axes.y1) < 0.05 and q.width > 0.9 * axes.width
        along_top = q.height < 0.01 and abs(q.y0 - axes.y0) < 0.05 and q.width > 0.9 * axes.width
        if along_left or along_right or along_bottom or along_top:
            return "line of the frame (%s)" % ("left" if along_left else "right" if along_right
                                               else "bottom" if along_bottom else "top")
        return "tick"
    return "other"


def segments_of(d):
    """The outline of a path as straight pieces (a curve is cut into eight)."""
    out = []
    for item in d["items"]:
        if item[0] == "l":
            out.append((item[1], item[2]))
        elif item[0] == "re":
            r = item[1]
            c = [fitz.Point(r.x0, r.y0), fitz.Point(r.x1, r.y0), fitz.Point(r.x1, r.y1), fitz.Point(r.x0, r.y1)]
            out += [(c[k], c[(k + 1) % 4]) for k in range(4)]
        elif item[0] == "qu":
            q = item[1]
            c = [q.ul, q.ur, q.lr, q.ll]
            out += [(c[k], c[(k + 1) % 4]) for k in range(4)]
        elif item[0] == "c":
            p0, p1, p2, p3 = item[1:5]
            pts = []
            for k in range(9):
                t = k / 8.0
                pts.append(fitz.Point(
                    (1 - t) ** 3 * p0.x + 3 * (1 - t) ** 2 * t * p1.x + 3 * (1 - t) * t ** 2 * p2.x + t ** 3 * p3.x,
                    (1 - t) ** 3 * p0.y + 3 * (1 - t) ** 2 * t * p1.y + 3 * (1 - t) * t ** 2 * p2.y + t ** 3 * p3.y))
            out += [(pts[k], pts[k + 1]) for k in range(8)]
    return out


def point_to_rect(p, r):
    return (max(r.x0 - p.x, 0, p.x - r.x1) ** 2 + max(r.y0 - p.y, 0, p.y - r.y1) ** 2) ** 0.5


def point_to_segment(p, a, b):
    dx, dy = b.x - a.x, b.y - a.y
    if dx == 0 and dy == 0:
        return ((p.x - a.x) ** 2 + (p.y - a.y) ** 2) ** 0.5
    t = max(0.0, min(1.0, ((p.x - a.x) * dx + (p.y - a.y) * dy) / (dx * dx + dy * dy)))
    return ((p.x - a.x - t * dx) ** 2 + (p.y - a.y - t * dy) ** 2) ** 0.5


def crosses(a, b, c, d):
    """Whether the straight pieces a-b and c-d cross."""
    def side(p, q, r):
        v = (q.x - p.x) * (r.y - p.y) - (q.y - p.y) * (r.x - p.x)
        return (v > 0) - (v < 0)
    return side(a, b, c) != side(a, b, d) and side(c, d, a) != side(c, d, b)


def inside_polygon(p, segs):
    """Whether a point lies inside the outline that the straight pieces close (even-odd rule)."""
    n = 0
    for a, b in segs:
        if (a.y > p.y) != (b.y > p.y) and p.x < a.x + (p.y - a.y) * (b.x - a.x) / (b.y - a.y):
            n += 1
    return n % 2 == 1


def gap_to_path(r, d):
    """The distance from a rectangle to a path: 0 when a piece of its outline crosses or lies in the rectangle, or
    when the path is filled and the rectangle lies inside it; the half of the stroke's width is taken off."""
    segs = segments_of(d)
    corners = [fitz.Point(r.x0, r.y0), fitz.Point(r.x1, r.y0), fitz.Point(r.x1, r.y1), fitz.Point(r.x0, r.y1)]
    edges = [(corners[k], corners[(k + 1) % 4]) for k in range(4)]
    best = None
    for a, b in segs:
        if any(crosses(a, b, c, e) for c, e in edges) or r.contains(a) or r.contains(b):
            return 0.0
        g = min([point_to_rect(a, r), point_to_rect(b, r)] + [point_to_segment(c, a, b) for c in corners])
        best = g if best is None else min(best, g)
    if d.get("fill") and inside_polygon(fitz.Point((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2), segs):
        return 0.0
    half = (d.get("width") or 0.0) / 2 if d.get("color") else 0.0
    return max(0.0, (best if best is not None else 0.0) - half)


def gap_rects(a, b):
    return (max(b.x0 - a.x1, a.x0 - b.x1, 0) ** 2 + max(b.y0 - a.y1, a.y0 - b.y1, 0) ** 2) ** 0.5


def first_ink(pix, axis, start, stop, lo, hi):
    """The first column (axis "x") or row (axis "y") of a pixmap, walking from start towards stop (stop left out),
    that holds a pixel which is not white among the rows or columns lo to hi (hi left out); None if there is none."""
    w, n, s = pix.width, pix.n, pix.samples
    for k in range(start, stop, 1 if stop > start else -1):
        for j in range(lo, hi):
            x, y = (k, j) if axis == "x" else (j, k)
            if s[(y * w + x) * n:(y * w + x) * n + 3] != b"\xff\xff\xff":
                return k
    return None


def main():
    lines, problems = [], []

    def say(text=""):
        lines.append(text)

    say("brief10a_pass5_s1fig_check.py: the files of docs/submission/plosone/revision/figures/ against the fourth build (%s)"
        % FOURTH_BUILD)
    say()

    # ---- 1 and 2: every file of the folder
    listing = subprocess.run(["git", "ls-tree", "-r", "--name-only", FOURTH_BUILD, str(FIGURES.relative_to(REPO)) + "/"],
                             capture_output=True, text=True, cwd=str(REPO)).stdout.split("\n")
    was = sorted(str(Path(x).relative_to(FIGURES.relative_to(REPO))) for x in listing if x)
    now = sorted(str(p.relative_to(FIGURES)) for p in FIGURES.rglob("*") if p.is_file())
    if was != now:
        problems.append("the files of figures/ are not those of the fourth build: gone %s, new %s"
                        % (sorted(set(was) - set(now)), sorted(set(now) - set(was))))
    differ = [rel for rel in now if rel in was and then(rel) != (FIGURES / rel).read_bytes()]
    s1_files = sorted(rel for rel in now if rel.startswith("out/%s." % S1))
    reports = {"out/text_audit.json", "out/check_report.json"}
    expected = sorted(set(s1_files) | reports | {PANEL_SCRIPT})
    say("1, 2. FILES. files of figures/ in the fourth build %d, now %d, the same names: %s" % (len(was), len(now), was == now))
    say("   files that differ from the fourth build: %d" % len(differ))
    for rel in differ:
        say("      %-34s md5 %s -> %s; %d -> %d bytes"
            % (rel, md5(then(rel)), md5((FIGURES / rel).read_bytes()), len(then(rel)), (FIGURES / rel).stat().st_size))
    say("   the files of S1 Fig in out/ (the formats the build writes for a supporting figure): %s; each differs: %s"
        % (", ".join(s1_files), all(rel in differ for rel in s1_files)))
    if not s1_files or not all(rel in differ for rel in s1_files):
        problems.append("a file of S1 Fig is byte-identical to the fourth build")
    if sorted(differ) != expected:
        problems.append("the files that differ (%s) are not the files of S1 Fig, the two reports and the panel script (%s)"
                        % (differ, expected))
    others = [rel for rel in now if rel.startswith("out/") and rel not in s1_files and rel not in reports]
    figure_files = [rel for rel in others if Path(rel).suffix in (".pdf", ".png", ".tif")
                    and not Path(rel).name.startswith(("compare_", "contact_"))]
    sheets = [rel for rel in others if Path(rel).name.startswith(("compare_", "contact_"))]
    rest = [rel for rel in others if rel not in figure_files and rel not in sheets]
    say("   files of out/ that belong to another figure of the paper: %d (%s); byte-identical to the fourth build: %d"
        % (len(figure_files), ", ".join(sorted({Path(rel).stem for rel in figure_files})),
           sum(rel not in differ for rel in figure_files)))
    for rel in figure_files:
        say("      %-18s md5 in the fourth build %s, now %s" % (Path(rel).name, md5(then(rel)), md5((FIGURES / rel).read_bytes())))
    # which figures the sheets show: the lists that the function writing them reads, from the text of check_figures.py
    tree = ast.parse((FIGURES / "src/check_figures.py").read_text(encoding="utf-8"))
    lists = {t.id: [e.value for e in n.value.elts] for n in tree.body if isinstance(n, ast.Assign)
             and isinstance(n.value, ast.List) for t in n.targets if isinstance(t, ast.Name)}
    writers = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
               and any(isinstance(x, ast.Constant) and isinstance(x.value, str) and "contact_sheet" in x.value
                       for x in ast.walk(n))]
    read = sorted({x.id for f in writers for x in ast.walk(f) if isinstance(x, ast.Name) and x.id in lists})
    shown = sorted({stem for name in read for stem in lists[name]})
    say("   sheets of the build checks: %d (%s); byte-identical: %d, though check_figures.py writes them again at each "
        "run. The function of check_figures.py that writes them (%s) reads the list%s %s (%s): S1 Fig is on none of "
        "them: %s. So no sheet changes because it shows S1 Fig."
        % (len(sheets), ", ".join(Path(rel).name for rel in sheets), sum(rel not in differ for rel in sheets),
           ", ".join(f.name for f in writers), "" if len(read) == 1 else "s", ", ".join(read), ", ".join(shown),
           S1 not in shown))
    if S1 in shown or not writers:
        problems.append("a sheet of the build checks shows S1 Fig, or the function that writes the sheets is not found")
    say("   other files of out/: %s; byte-identical: %d of %d" % (", ".join(Path(rel).name for rel in rest),
                                                                    sum(rel not in differ for rel in rest), len(rest)))
    say("   figure_values.json byte-identical: %s; scripts of src/: %d, of which %d differ (%s)"
        % ("figure_values.json" not in differ, sum(rel.startswith("src/") for rel in now),
           sum(rel.startswith("src/") for rel in differ), ", ".join(rel for rel in differ if rel.startswith("src/"))))
    say()

    # ---- 3: the text audit
    audit_then = json.loads(then("out/text_audit.json"))
    audit_now = json.loads((FIGURES / "out/text_audit.json").read_text(encoding="utf-8"))
    places = list(walk(audit_then, audit_now))
    n_then, n_now = len(audit_then[S1]["text_objects"]), len(audit_now[S1]["text_objects"])
    say("3. TEXT AUDIT. places where out/text_audit.json differs from the fourth build: %d" % len(places))
    for path, a, b in places:
        say("      %s" % path)
        say("         fourth build: %r" % (a,))
        say("         now:          %r" % (b,))
    say("   text objects of S1 Fig: fourth build %d, now %d" % (n_then, n_now))
    one_text = len(places) == 1 and places[0][0].startswith("/%s/text_objects[" % S1) and places[0][0].endswith("]/text")
    if not one_text or n_then != n_now:
        problems.append("the text audit differs in more than the text of one text object of S1 Fig, or the count of its "
                        "text objects changed")
    label_then = places[0][1].split("\n") if one_text else []
    label_now = places[0][2].split("\n") if one_text else []
    lost = [x for x in label_then if x not in label_now]
    say("   the label: fourth build %d lines %r, now %d line%s %r; lines that it lost: %r"
        % (len(label_then), label_then, len(label_now), "" if len(label_now) == 1 else "s", label_now, lost))
    if one_text:
        index = int(places[0][0].split("[")[1].split("]")[0])
        a, b = audit_then[S1]["text_objects"][index], audit_now[S1]["text_objects"][index]
        say("   the other fields of that text object (%s) are those of the fourth build: %s (%s)"
            % (", ".join(k for k in sorted(b) if k != "text"), {k: v for k, v in a.items() if k != "text"}
               == {k: v for k, v in b.items() if k != "text"},
               "; ".join("%s %r" % (k, b[k]) for k in sorted(b) if k != "text")))
    if len(label_now) != 1:
        problems.append("the label is not one line now")
    say()

    # ---- 4: the check report
    report_then = json.loads(then("out/check_report.json"))
    report_now = json.loads((FIGURES / "out/check_report.json").read_text(encoding="utf-8"))
    places = list(walk(report_then, report_now))
    say("4. CHECK REPORT. all_pass: %s; failures: %r; places where out/check_report.json differs from the fourth build: %d"
        % (report_now["all_pass"], report_now["failures"], len(places)))
    for path, a, b in places:
        say("      %-36s fourth build %r, now %r" % (path, a, b))
    req_then, req_now = report_then["2_text"][S1]["requirements"], report_now["2_text"][S1]["requirements"]
    say("   format requirements of S1 Fig: %d (%s), the same as in the fourth build: %s; all met: %s; S1 Fig passes: %s "
        "(fourth build: %s)"
        % (len(req_now), "; ".join(req_now), req_then == req_now, all(req_now.values()),
           report_now["2_text"][S1]["pass"], report_then["2_text"][S1]["pass"]))
    if (report_now["all_pass"] is not True or report_now["failures"] or req_then != req_now
            or not all(req_now.values()) or not report_now["2_text"][S1]["pass"]):
        problems.append("the check report does not pass, or S1 Fig does not pass a format requirement it passed")
    if any(not path.startswith(("/2_text/%s/" % S1, "/supporting_pdfs/%s/" % S1)) for path, a, b in places):
        problems.append("the check report differs in a place that is not of S1 Fig")
    say()

    # ---- 5: the values
    values_now = json.loads((FIGURES / "figure_values.json").read_text(encoding="utf-8"))
    mine = [e for e in values_now["entries"] if (e.get("figure"), e.get("panel")) == PANEL]
    drawn_as = [e for e in values_now["entries"] if e.get("as_drawn") in label_now + label_then]
    say("5. VALUES. figure_values.json is byte-identical to the fourth build: %s (md5 %s); entries %d; for panel %s of %s: "
        "%d; entries of the whole file whose drawn text is the label or a line that it lost: %d"
        % ("figure_values.json" not in differ, md5((FIGURES / "figure_values.json").read_bytes()),
           len(values_now["entries"]), PANEL[1], PANEL[0], len(mine), len(drawn_as)))
    for e in mine:
        say("      %s; as drawn: %s (%s, %s)" % (e["what"], e["as_drawn"], e["file"], e["field"]))
    if "figure_values.json" in differ or drawn_as or not mine:
        problems.append("figure_values.json differs from the fourth build, or an entry of it is drawn as the label")
    say()

    # ---- 6: the text layer of the new PDF
    pdf_then = fitz.open(stream=then("out/%s.pdf" % S1), filetype="pdf")
    pdf_now = fitz.open(str(FIGURES / "out" / ("%s.pdf" % S1)))
    page_then, page_now = pdf_then[0], pdf_now[0]
    tl_then, tl_now = text_lines(page_then), text_lines(page_now)
    flat = lambda page: " ".join(page.get_text().split())
    say("6. TEXT LAYER of out/%s.pdf. pages: %d (fourth build %d); page %.1f x %.1f pt (fourth build %.1f x %.1f); lines "
        "of text %d (fourth build %d); words %d (fourth build %d)"
        % (S1, len(pdf_now), len(pdf_then), page_now.rect.width, page_now.rect.height, page_then.rect.width,
           page_then.rect.height, len(tl_now), len(tl_then), len(page_now.get_text("words")),
           len(page_then.get_text("words"))))
    for x in lost:
        say("   line that the label lost %r: lines of the text layer that read it: %d now (fourth build %d); times its "
            "words stand anywhere in the text layer: %d now (fourth build %d)"
            % (x, sum(t == x for t, _ in tl_now), sum(t == x for t, _ in tl_then), flat(page_now).count(x),
               flat(page_then).count(x)))
    label = label_now[0] if label_now else ""
    hits_now = [r for t, r in tl_now if t == label]
    hits_then = [r for t, r in tl_then if t == label]
    say("   the label %r: lines of the text layer that read it: %d now (fourth build %d; the brief: %d now)"
        % (label, len(hits_now), len(hits_then), N_LABEL))
    where = []
    for r in hits_now:
        axes = axes_of(page_now, r)
        letter = letter_of(page_now, axes) if axes is not None else "?"
        # the lines of text of the same axes that begin at the same x: a key is a column of such lines
        column = [t for t, q in tl_now if axes is not None and axes.contains(q) and abs(q.x0 - r.x0) < 0.1]
        where.append((letter, r, column))
        say("      at %s: in the axes of panel %s (%s); lines of text of those axes that begin at the same x, to 0.1 pt: "
            "%d (%s): %s"
            % (box(r), letter, box(axes) if axes is not None else "no axes found", len(column), "; ".join(column),
               "it stands alone" if len(column) == 1 else "it is one line of a column of lines, the key of the panel"))
    in_panel = [w for w in where if w[0] == PANEL[1]]
    elsewhere = [w for w in where if w[0] != PANEL[1]]
    if (any(sum(t == x for t, _ in tl_now) for x in lost) or (lost and flat(page_now).count(lost[0]))
            or len(hits_now) != N_LABEL or len(in_panel) != 1 or len(in_panel[0][2]) != 1
            or len(elsewhere) != 1 or len(elsewhere[0][2]) < 3):
        problems.append("the text layer holds a line that the label lost, or the label does not stand once alone in "
                        "panel %s and once in the key of another panel" % PANEL[1])
    say()

    # ---- 7: the label in panel E, against everything else drawn there
    say("7. THE LABEL IN PANEL %s (vector paths and text of the PDF; then the page rendered at %d dpi)" % (PANEL[1], DPI_NEAR))
    geometry_ok = False
    old_rects = [r for t, r in tl_then if t in label_then and axes_of(page_then, r) is not None
                 and letter_of(page_then, axes_of(page_then, r)) == PANEL[1]]
    if len(in_panel) == 1:
        L = in_panel[0][1]
        axes = axes_of(page_now, L)
        say("   the label: %s (%.1f x %.1f pt). The ground of the axes of panel %s: %s. The label lies inside it: %s; it is "
            "%.1f pt from its left edge, %.1f pt from its right edge, %.1f pt below its top and %.1f pt above its bottom."
            % (box(L), L.width, L.height, PANEL[1], box(axes), axes.contains(L), L.x0 - axes.x0, axes.x1 - L.x1,
               L.y0 - axes.y0, axes.y1 - L.y1))
        if old_rects:
            say("   in the fourth build the label stood on %d lines: %s." % (len(old_rects), "; ".join(box(r) for r in old_rects)))
        paths = [d for d in page_now.get_drawings()
                 if d not in grounds_of(page_now) and gap_rects(d["rect"], axes) == 0]
        groups = {}
        for d in paths:
            groups.setdefault(kind_of(d, axes), []).append(d)
        order = ["dashed vertical line", "curve", "band of the curve", "point of the curve", "shaded band across the axes",
                 "line of the frame (left)", "line of the frame (bottom)", "line of the frame (right)",
                 "line of the frame (top)", "tick", "other"]
        say("   paths that lie in or on the axes of the panel, the white ground apart: %d" % len(paths))
        nearest = {}
        for name in order:
            if name not in groups:
                continue
            gaps = sorted((gap_to_path(L, d), k) for k, d in enumerate(groups[name]))
            g, k = gaps[0]
            d = groups[name][k]
            nearest[name] = g
            say("      %-28s %2d; the nearest to the label: %s%s%s; distance from the rectangle of the label %.1f pt"
                % (name + ":", len(groups[name]), box(d["rect"]),
                   ", dashes %s" % d["dashes"].strip() if is_dashed(d) else "",
                   ", opacity of the fill %.2f" % d["fill_opacity"] if d.get("fill") and (d.get("fill_opacity") or 1) < 0.999 else "",
                   g))
        dashed = groups.get("dashed vertical line", [])
        right_of = len(dashed) == 1 and L.x0 > dashed[0]["rect"].x1 + (dashed[0].get("width") or 0) / 2
        if len(dashed) == 1:
            say("   the dashed line stands at x %.1f pt, from the top to the bottom of the axes (y %.1f to %.1f pt); the label "
                "begins %.1f pt to the right of its middle, %.1f pt from its edge: to the right of the dashed line: %s"
                % (dashed[0]["rect"].x0, dashed[0]["rect"].y0, dashed[0]["rect"].y1, L.x0 - dashed[0]["rect"].x0,
                   L.x0 - dashed[0]["rect"].x0 - (dashed[0].get("width") or 0) / 2, right_of))
        bands = groups.get("shaded band across the axes", [])
        in_band = [(t, r) for t, r in tl_now if bands and any(b["rect"].contains(r) for b in bands)]
        for t, r in in_band:
            say("   text inside the shaded band: %r at %s; distance from the rectangle of the label %.1f pt"
                % (t, box(r), gap_rects(L, r)))
        other_text = sorted((gap_rects(L, r), t, r) for t, r in tl_now if r != L)
        say("   the nearest other lines of text on the page: %s"
            % "; ".join("%r at %.1f pt" % (t, g) for g, t, r in other_text[:3]))
        vector_ok = (axes.contains(L) and right_of and "other" not in groups and bool(bands) and bool(in_band)
                     and all(g > 0 for g in nearest.values()) and other_text[0][0] > 0
                     and {"curve", "band of the curve", "point of the curve"} <= set(groups))
        say("   by the paths and the text: the label is inside the axes and to the right of the dashed line, and meets no "
            "path of the panel and no other text: %s (the least distance to a path is %.1f pt, to the %s)"
            % (vector_ok, min(nearest.values()), min(nearest, key=nearest.get)))

        # the page rendered: a ring around the label, and the first ink in each direction
        k = DPI_NEAR / 72.0
        clip = fitz.Rect(axes.x0 - 2, axes.y0 - 2, axes.x1 + 2, axes.y1 + 2)
        pix = page_now.get_pixmap(dpi=DPI_NEAR, clip=clip, alpha=False)
        px = lambda x: int(round((x - clip.x0) * k))
        py = lambda y: int(round((y - clip.y0) * k))
        ix0, ix1, iy0, iy1 = px(L.x0 - SKIN), px(L.x1 + SKIN), py(L.y0 - SKIN), py(L.y1 + SKIN)
        ox0, ox1, oy0, oy1 = px(L.x0 - RING), px(L.x1 + RING), py(L.y0 - RING), py(L.y1 + RING)
        w, n, s = pix.width, pix.n, pix.samples
        ring = ink = 0
        for y in range(oy0, oy1):
            for x in range(ox0, ox1):
                if ix0 <= x < ix1 and iy0 <= y < iy1:
                    continue
                ring += 1
                ink += s[(y * w + x) * n:(y * w + x) * n + 3] != b"\xff\xff\xff"
        say("   rendered at %d dpi (the axes with 2 pt around them, %d x %d pixels): pixels in the ring from %.1f to %.1f pt "
            "around the rectangle of the label: %d; of them not white: %d" % (DPI_NEAR, pix.width, pix.height, SKIN, RING, ring, ink))
        # the first column or row with ink in each direction, walking from the rectangle of the label (its skin left
        # out) to the edge of the ground of the axes; the distance is from the rectangle to the near side of the pixel
        left = first_ink(pix, "x", ix0 - 1, px(axes.x0) - 1, iy0, iy1)
        right = first_ink(pix, "x", ix1, px(axes.x1) + 1, iy0, iy1)
        up = first_ink(pix, "y", iy0 - 1, py(axes.y0) - 1, ix0, ix1)
        down = first_ink(pix, "y", iy1, py(axes.y1) + 1, ix0, ix1)
        told = []
        for name, hit, far, distance in (
                ("to the left", left, L.x0 - axes.x0, lambda c: L.x0 - ((c + 1) / k + clip.x0)),
                ("to the right", right, axes.x1 - L.x1, lambda c: (c / k + clip.x0) - L.x1),
                ("above", up, L.y0 - axes.y0, lambda c: L.y0 - ((c + 1) / k + clip.y0)),
                ("below", down, axes.y1 - L.y1, lambda c: (c / k + clip.y0) - L.y1)):
            if hit is None:
                told.append("%s none up to the edge of the axes, %.1f pt away" % (name, far))
            else:
                told.append("%s at %.1f pt" % (name, distance(hit)))
        say("   the first pixel that is not white, looking from the rectangle of the label over its whole height (left, "
            "right) or width (above, below): " + "; ".join(told) + ".")
        geometry_ok = vector_ok and ink == 0
        if not geometry_ok:
            problems.append("the label is not inside the axes and to the right of the dashed line, or it meets another "
                            "thing drawn in the panel")
    else:
        problems.append("the label is not found once in panel %s" % PANEL[1])
    say()

    # ---- 8: the two pages, pixel by pixel
    a, b = page_then.get_pixmap(dpi=DPI, alpha=False), page_now.get_pixmap(dpi=DPI, alpha=False)
    say("8. THE TWO PAGES RENDERED at %d dpi: %d x %d pixels (fourth build %d x %d)" % (DPI, b.width, b.height, a.width, a.height))
    if (a.width, a.height, a.n) != (b.width, b.height, b.n):
        problems.append("the two pages do not render to the same size")
    else:
        w, h, n = a.width, a.height, a.n
        sa, sb = a.samples, b.samples
        rows = [y for y in range(h) if sa[y * w * n:(y + 1) * w * n] != sb[y * w * n:(y + 1) * w * n]]
        cols, count = set(), 0
        for y in rows:
            ra, rb = sa[y * w * n:(y + 1) * w * n], sb[y * w * n:(y + 1) * w * n]
            here = [x for x in range(w) if ra[x * n:(x + 1) * n] != rb[x * n:(x + 1) * n]]
            cols.update(here)
            count += len(here)
        k = 72.0 / DPI
        if rows and len(in_panel) == 1 and old_rects:
            x0, x1, y0, y1 = min(cols) * k, (max(cols) + 1) * k, min(rows) * k, (max(rows) + 1) * k
            say("   pixels that differ: %d of %d, in %d of %d rows; every one of them lies in x %.1f to %.1f, y %.1f to %.1f pt"
                % (count, w * h, len(rows), h, x0, x1, y0, y1))
            axes = axes_of(page_now, in_panel[0][1])
            inside_axes = x0 >= axes.x0 and x1 <= axes.x1 and y0 >= axes.y0 and y1 <= axes.y1
            u = fitz.Rect(in_panel[0][1])
            for r in old_rects:
                u |= r
            inside_labels = x0 >= u.x0 - k and x1 <= u.x1 + k and y0 >= u.y0 - k and y1 <= u.y1 + k
            say("   that rectangle lies inside the axes of panel %s (%s): %s; and inside the rectangle that holds the label of "
                "the fourth build and the label now (%s), to within one pixel (%.2f pt): %s. So no pixel outside panel %s "
                "differs from the fourth build: %s"
                % (PANEL[1], box(axes), inside_axes, box(u), k, inside_labels, PANEL[1], inside_axes))
            if not inside_axes or not inside_labels:
                problems.append("a pixel outside the two labels of panel %s differs between the two pages" % PANEL[1])
        elif not rows:
            say("   no pixel differs")
            problems.append("the two pages render alike: the label was not changed")
        else:
            problems.append("the pixels that differ cannot be placed: the label of one of the builds is not found")
    say()

    say("RESULT: %s" % ("every expected thing holds; nothing else of figures/ changed"
                        if not problems else "STOP POINT 8: %d thing(s) do not hold" % len(problems)))
    for p in problems:
        say("   " + p)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print("wrote %s (%d lines)" % (OUT.relative_to(REPO), len(lines)))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
