#!/usr/bin/env python3
"""
brief10a_pass4_s2fig_check.py -- what the rebuild of S2 Fig changed (brief 10A, fourth pass, Part 5, steps 3 and 4;
stop point 7).

Paper PONE-D-26-42571, major revision, 2026-12-10. It changes no figure. It reads the files of
docs/submission/plosone/revision/figures/ as they are now and as the commit THIRD_BUILD holds them (read from the
repository with git show), and writes one record beside itself, brief10a_pass4_s2fig_check.txt.

What must hold (the brief; if one does not, exit status 1, which is stop point 7):

  1. the files of S2 Fig in figures/out/ differ from the third build, in each format the build writes;
  2. every other file of figures/ is byte-identical to the third build, but for the panel script, the text audit and
     the check report: so every file of another figure of the paper, the sheets of the build checks, the build
     reports and figure_values.json;
  3. out/text_audit.json differs in the text of one text object of S2 Fig and in nothing else, and S2 Fig keeps
     the number of text objects it had (N_TEXT_OBJECTS);
  4. out/check_report.json has all_pass true and no failure, and S2 Fig passes every format requirement it passed
     in the third build; the places where the report differs are listed;
  5. the entries of figure_values.json for panel E of S2 Fig are those of the third build;
  6. in the text layer of the new S2_Fig.pdf the last line of the note is the last line of the note in the text
     audit, and no line that the note lost stands anywhere on the page.

What is measured for step 4 (the note must not touch a violin, a point or the frame), and reported:

  7. the box of the note, found among the vector paths of the PDF as the filled path that holds the first line of
     the note; every other path whose rectangle meets the rectangle of the box, in the third build and now; the
     nearest paths that do not meet it; the room between the box and the edge of the panel's axes. A filled shape
     (a violin, a point, the star) or a solid line (an axis) that meets the box fails the check. A dashed line that
     meets it is listed and does not fail it: the reader of this record decides.
  8. the two files rendered whole at DPI and compared pixel by pixel: the rectangle that holds every pixel that
     differs. It must lie inside the box of the note as the third build drew it.

No word of the panel is typed here: the note of each build is read from that build's text audit.

Usage:  .venv/bin/python -I -B analysis/redteam/revision/brief10a_pass4_s2fig_check.py
"""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import fitz

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
FIGURES = REPO / "docs/submission/plosone/revision/figures"
THIRD_BUILD = "7f52190"
OUT = HERE / "brief10a_pass4_s2fig_check.txt"
S2 = "S2_Fig"                               # the name of the figure in the files of the build
PANEL = ("S2 Fig", "E")                     # the figure and the panel in figure_values.json
PANEL_SCRIPT = "src/negative_control_figure.py"
N_TEXT_OBJECTS = 250                        # the brief, Part 5, step 3: S2 Fig keeps 250 text objects
DPI = 200

sys.dont_write_bytecode = True


def then(rel):
    done = subprocess.run(["git", "show", "%s:%s" % (THIRD_BUILD, (FIGURES / rel).relative_to(REPO))],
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


def describe(d):
    q = d["rect"]
    stroke = d.get("color") and tuple(round(c, 2) for c in d["color"])
    fill = d.get("fill") and tuple(round(c, 2) for c in d["fill"])
    dashes = d.get("dashes")
    dashed = bool(dashes) and dashes.strip() not in ("[] 0", "")
    return ("x %.1f to %.1f, y %.1f to %.1f pt; stroke %s%s; fill %s"
            % (q.x0, q.x1, q.y0, q.y1, stroke, ", dashed %s" % dashes if dashed else "", fill)), dashed, fill, stroke


def note_geometry(page, first_line):
    """The box of the note and what meets it, from the vector paths of a page."""
    hits = page.search_for(first_line)
    draws = page.get_drawings()
    boxes = [d for d in draws if d.get("fill") and len(hits) == 1 and d["rect"].contains(hits[0])
             and d["rect"].width < 0.5 * page.rect.width and d["rect"].height < 0.1 * page.rect.height]
    if len(boxes) != 1:
        return None
    box = boxes[0]
    r = box["rect"]
    meet, apart, grounds = [], [], []
    for d in draws:
        if d is box:
            continue
        q = d["rect"]
        gap = (max(q.x0 - r.x1, r.x0 - q.x1, 0) ** 2 + max(q.y0 - r.y1, r.y0 - q.y1, 0) ** 2) ** 0.5
        white = d.get("fill") and all(c > 0.999 for c in d["fill"]) and not d.get("color")
        if gap == 0 and white and q.contains(r):
            grounds.append(d)               # a white ground that holds the whole box: the page, the panel's axes
        elif gap == 0:
            meet.append(d)
        else:
            apart.append((gap, d))
    apart.sort(key=lambda t: t[0])
    axes = min(grounds, key=lambda d: d["rect"].width * d["rect"].height) if grounds else None
    words = [w[4] for w in page.get_text("words") if fitz.Rect(w[:4]).intersects(r)]
    return {"box": box, "rect": r, "meet": meet, "apart": apart, "grounds": grounds, "axes": axes, "words": words,
            "paths": len(draws)}


def main():
    lines, problems = [], []

    def say(text=""):
        lines.append(text)

    say("brief10a_pass4_s2fig_check.py: the files of docs/submission/plosone/revision/figures/ against the third build (%s)"
        % THIRD_BUILD)
    say()

    # ---- 1 and 2: every file of the folder
    listing = subprocess.run(["git", "ls-tree", "-r", "--name-only", THIRD_BUILD, str(FIGURES.relative_to(REPO)) + "/"],
                             capture_output=True, text=True, cwd=str(REPO)).stdout.split("\n")
    was = sorted(str(Path(x).relative_to(FIGURES.relative_to(REPO))) for x in listing if x)
    now = sorted(str(p.relative_to(FIGURES)) for p in FIGURES.rglob("*") if p.is_file())
    if was != now:
        problems.append("the files of figures/ are not those of the third build: gone %s, new %s"
                        % (sorted(set(was) - set(now)), sorted(set(now) - set(was))))
    differ = [rel for rel in now if rel in was and then(rel) != (FIGURES / rel).read_bytes()]
    s2_files = sorted(rel for rel in now if rel.startswith("out/%s." % S2))
    reports = {"out/text_audit.json", "out/check_report.json"}
    expected = sorted(set(s2_files) | reports | {PANEL_SCRIPT})
    say("1, 2. FILES. files of figures/ in the third build %d, now %d, the same names: %s" % (len(was), len(now), was == now))
    say("   files that differ from the third build: %d" % len(differ))
    for rel in differ:
        say("      %-34s md5 %s -> %s; %d -> %d bytes"
            % (rel, md5(then(rel)), md5((FIGURES / rel).read_bytes()), len(then(rel)), (FIGURES / rel).stat().st_size))
    say("   the files of S2 Fig in out/ (the formats the build writes for a supporting figure): %s; each differs: %s"
        % (", ".join(s2_files), all(rel in differ for rel in s2_files)))
    if not s2_files or not all(rel in differ for rel in s2_files):
        problems.append("a file of S2 Fig is byte-identical to the third build")
    if sorted(differ) != expected:
        problems.append("the files that differ (%s) are not the files of S2 Fig, the two reports and the panel script (%s)"
                        % (differ, expected))
    others = [rel for rel in now if rel.startswith("out/") and rel not in s2_files and rel not in reports]
    figure_files = [rel for rel in others if Path(rel).suffix in (".pdf", ".png", ".tif") and not Path(rel).name.startswith(("compare_", "contact_"))]
    sheets = [rel for rel in others if Path(rel).name.startswith(("compare_", "contact_"))]
    rest = [rel for rel in others if rel not in figure_files and rel not in sheets]
    say("   files of out/ that belong to another figure of the paper: %d (%s); byte-identical to the third build: %d"
        % (len(figure_files), ", ".join(sorted({Path(rel).stem for rel in figure_files})),
           sum(rel not in differ for rel in figure_files)))
    say("   sheets of the build checks: %d (%s); byte-identical: %d. None shows S2 Fig: each compares or lists main figures."
        % (len(sheets), ", ".join(Path(rel).name for rel in sheets), sum(rel not in differ for rel in sheets)))
    say("   other files of out/: %s; byte-identical: %d of %d" % (", ".join(Path(rel).name for rel in rest),
                                                                    sum(rel not in differ for rel in rest), len(rest)))
    say("   figure_values.json byte-identical: %s; scripts of src/: %d, of which %d differ (%s)"
        % ("figure_values.json" not in differ, sum(rel.startswith("src/") for rel in now),
           sum(rel.startswith("src/") for rel in differ), ", ".join(rel for rel in differ if rel.startswith("src/"))))
    say()

    # ---- 3: the text audit
    audit_then, audit_now = json.loads(then("out/text_audit.json")), json.loads((FIGURES / "out/text_audit.json").read_text(encoding="utf-8"))
    places = list(walk(audit_then, audit_now))
    n_then, n_now = len(audit_then[S2]["text_objects"]), len(audit_now[S2]["text_objects"])
    say("3. TEXT AUDIT. places where out/text_audit.json differs from the third build: %d" % len(places))
    for path, a, b in places:
        say("      %s" % path)
        say("         third build: %r" % (a,))
        say("         now:         %r" % (b,))
    say("   text objects of S2 Fig: third build %d, now %d (the brief: %d)" % (n_then, n_now, N_TEXT_OBJECTS))
    one_text = len(places) == 1 and places[0][0].startswith("/%s/text_objects[" % S2) and places[0][0].endswith("]/text")
    if not one_text or n_then != n_now or n_now != N_TEXT_OBJECTS:
        problems.append("the text audit differs in more than the text of one text object of S2 Fig, or the count of its "
                        "text objects is not %d" % N_TEXT_OBJECTS)
    note_then = places[0][1].split("\n") if one_text else []
    note_now = places[0][2].split("\n") if one_text else []
    kept = [x for x in note_then if x in note_now]
    lost = [x for x in note_then if x not in note_now]
    gained = [x for x in note_now if x not in note_then]
    say("   lines of the note: third build %d, now %d; lines kept, in the same order: %d (%s); lines lost: %r; lines new: %r"
        % (len(note_then), len(note_now), len(kept), note_now[:len(kept)] == kept == note_then[:len(kept)], lost, gained))
    say()

    # ---- 4: the check report
    report_then, report_now = json.loads(then("out/check_report.json")), json.loads((FIGURES / "out/check_report.json").read_text(encoding="utf-8"))
    places = list(walk(report_then, report_now))
    say("4. CHECK REPORT. all_pass: %s; failures: %r; places where out/check_report.json differs from the third build: %d"
        % (report_now["all_pass"], report_now["failures"], len(places)))
    for path, a, b in places:
        say("      %-36s third build %r, now %r" % (path, a, b))
    req_then, req_now = report_then["2_text"][S2]["requirements"], report_now["2_text"][S2]["requirements"]
    say("   format requirements of S2 Fig: %d, the same as in the third build: %s; all met: %s; S2 Fig passes: %s (third build: %s)"
        % (len(req_now), req_then == req_now,
           all((r.get("pass") if isinstance(r, dict) else r) for r in (req_now.values() if isinstance(req_now, dict) else req_now)),
           report_now["2_text"][S2]["pass"], report_then["2_text"][S2]["pass"]))
    if report_now["all_pass"] is not True or report_now["failures"] or req_then != req_now or not report_now["2_text"][S2]["pass"]:
        problems.append("the check report does not pass, or S2 Fig does not pass a format requirement it passed")
    if any(not path.startswith(("/2_text/%s/" % S2, "/supporting_pdfs/%s/" % S2)) for path, a, b in places):
        problems.append("the check report differs in a place that is not of S2 Fig")
    say()

    # ---- 5: the values of the panel
    values_then, values_now = json.loads(then("figure_values.json")), json.loads((FIGURES / "figure_values.json").read_text(encoding="utf-8"))
    mine = lambda v: [e for e in v["entries"] if (e.get("figure"), e.get("panel")) == PANEL]
    say("5. VALUES. entries of figure_values.json: third build %d, now %d; for panel %s of %s: %d and %d; the same: %s"
        % (len(values_then["entries"]), len(values_now["entries"]), PANEL[1], PANEL[0], len(mine(values_then)),
           len(mine(values_now)), mine(values_then) == mine(values_now)))
    for e in mine(values_now):
        value = e.get("value_read")
        shown = ("%d values, median %r" % (value["n"], value["median"])) if isinstance(value, dict) else repr(value)
        say("      %s: %s; as drawn: %s (%s)" % (e["what"], shown, e["as_drawn"], e["file"]))
    if mine(values_then) != mine(values_now) or not mine(values_now):
        problems.append("an entry of figure_values.json for the panel differs from the third build")
    say()

    # ---- 6: the text layer of the new PDF
    pdf_then = fitz.open(stream=then("out/%s.pdf" % S2), filetype="pdf")
    pdf_now = fitz.open(str(FIGURES / "out" / ("%s.pdf" % S2)))
    page_then, page_now = pdf_then[0], pdf_now[0]
    layer_then, layer_now = page_then.get_text(), page_now.get_text()
    flat = lambda s: " ".join(s.split())
    say("6. TEXT LAYER of out/%s.pdf. pages: %d (third build %d); page %.1f x %.1f pt (third build %.1f x %.1f); words %d "
        "(third build %d)" % (S2, len(pdf_now), len(pdf_then), page_now.rect.width, page_now.rect.height,
                              page_then.rect.width, page_then.rect.height, len(page_now.get_text("words")),
                              len(page_then.get_text("words"))))
    for x in note_now:
        say("   line of the note now %r: stands %d times in the text layer" % (x, flat(layer_now).count(flat(x))))
    for x in lost:
        say("   line the note lost %r: stands %d times in the text layer now (third build: %d)"
            % (x, flat(layer_now).count(flat(x)), flat(layer_then).count(flat(x))))
    order = [flat(layer_now).find(flat(x)) for x in note_now]
    say("   the lines of the note stand in the text layer in their order, the last of them %r: %s"
        % (note_now[-1] if note_now else "", bool(order) and order == sorted(order) and -1 not in order))
    if (not note_now or any(flat(layer_now).count(flat(x)) != 1 for x in note_now[-1:])
            or any(flat(layer_now).count(flat(x)) for x in lost) or order != sorted(order) or -1 in order):
        problems.append("the text layer does not hold the note as the text audit has it, or still holds a line it lost")
    say()

    # ---- 7: the box of the note and what meets it
    say("7. THE NOTE AND THE OTHER THINGS DRAWN (vector paths of the PDF; a path meets the box when their rectangles overlap or touch)")
    geo = {}
    for name, page, note in (("third build", page_then, note_then), ("now", page_now, note_now)):
        g = note_geometry(page, note[0]) if note else None
        geo[name] = g
        if g is None:
            say("   %s: the box of the note is not found" % name)
            problems.append("the box of the note is not found in the PDF (%s)" % name)
            continue
        r = g["rect"]
        say("   %s: paths on the page %d; the box of the note: x %.1f to %.1f, y %.1f to %.1f pt (%.1f x %.1f pt); words inside: %s"
            % (name, g["paths"], r.x0, r.x1, r.y0, r.y1, r.width, r.height, " ".join(g["words"])))
        if g["axes"] is not None:
            a = g["axes"]["rect"]
            say("      the white ground of the panel's axes: x %.1f to %.1f, y %.1f to %.1f pt; the box lies inside it, %.1f pt "
                "below its top, %.1f pt from its right edge, %.1f pt from its left edge and %.1f pt above its bottom"
                % (a.x0, a.x1, a.y0, a.y1, r.y0 - a.y0, a.x1 - r.x1, r.x0 - a.x0, a.y1 - r.y1))
        say("      other paths that meet the box, the white grounds apart: %d" % len(g["meet"]))
        for d in g["meet"]:
            text, dashed, fill, stroke = describe(d)
            say("         %s: %s" % ("a dashed line" if dashed and not fill else "a filled shape" if fill else "a solid line", text))
        say("      the nearest paths that do not meet it:")
        for gap, d in g["apart"][:5]:
            say("         %.1f pt away: %s" % (gap, describe(d)[0]))
    if geo["now"] is not None:
        shapes = [d for d in geo["now"]["meet"] if describe(d)[2]]
        solid = [d for d in geo["now"]["meet"] if not describe(d)[2] and not describe(d)[1]]
        dashed = [d for d in geo["now"]["meet"] if not describe(d)[2] and describe(d)[1]]
        say("   now: filled shapes (a violin, a point, the star) that meet the box: %d; solid lines (an axis) that meet it: %d; "
            "dashed lines that meet it: %d" % (len(shapes), len(solid), len(dashed)))
        if shapes or solid:
            problems.append("a filled shape or a solid line meets the box of the note")
        if geo["third build"] is not None:
            same = [describe(d)[0] for d in geo["now"]["meet"]] == [describe(d)[0] for d in geo["third build"]["meet"]]
            say("   the paths that meet the box now are those that met it in the third build, at the same places: %s" % same)
            say("   the box now against the box of the third build: same left, right and top edge: %s; its bottom edge is %.1f pt "
                "higher" % (all(abs(a - b) < 0.05 for a, b in zip((geo["now"]["rect"].x0, geo["now"]["rect"].x1, geo["now"]["rect"].y0),
                                                                    (geo["third build"]["rect"].x0, geo["third build"]["rect"].x1,
                                                                     geo["third build"]["rect"].y0))),
                            geo["third build"]["rect"].y1 - geo["now"]["rect"].y1))
    say()

    # ---- 8: the two pages, pixel by pixel
    a, b = page_then.get_pixmap(dpi=DPI), page_now.get_pixmap(dpi=DPI)
    say("8. THE TWO PAGES RENDERED at %d dpi: %d x %d pixels (third build %d x %d)" % (DPI, b.width, b.height, a.width, a.height))
    if (a.width, a.height, a.n) != (b.width, b.height, b.n):
        problems.append("the two pages do not render to the same size")
    else:
        w, h, n = a.width, a.height, a.n
        sa, sb = a.samples, b.samples
        rows = [y for y in range(h) if sa[y * w * n:(y + 1) * w * n] != sb[y * w * n:(y + 1) * w * n]]
        cols = set()
        for y in rows:
            ra, rb = sa[y * w * n:(y + 1) * w * n], sb[y * w * n:(y + 1) * w * n]
            cols.update(x for x in range(w) if ra[x * n:(x + 1) * n] != rb[x * n:(x + 1) * n])
        k = 72.0 / DPI
        if rows:
            x0, x1, y0, y1 = min(cols) * k, (max(cols) + 1) * k, min(rows) * k, (max(rows) + 1) * k
            say("   rows of pixels with a pixel that differs: %d of %d; every pixel that differs lies in x %.1f to %.1f, y %.1f to "
                "%.1f pt" % (len(rows), h, x0, x1, y0, y1))
            if geo["third build"] is not None:
                r = geo["third build"]["rect"]
                inside = x0 >= r.x0 - k and x1 <= r.x1 + k and y0 >= r.y0 - k and y1 <= r.y1 + k
                say("   that rectangle lies inside the box of the note as the third build drew it (x %.1f to %.1f, y %.1f to %.1f pt), "
                    "to within one pixel (%.2f pt): %s" % (r.x0, r.x1, r.y0, r.y1, k, inside))
                if not inside:
                    problems.append("a pixel outside the box of the note differs between the two pages")
        else:
            say("   no pixel differs")
            problems.append("the two pages render alike: the note was not changed")
    say()

    say("RESULT: %s" % ("every expected thing holds; nothing else of figures/ changed"
                        if not problems else "STOP POINT 7: %d thing(s) do not hold" % len(problems)))
    for p in problems:
        say("   " + p)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print("wrote %s (%d lines)" % (OUT.relative_to(REPO), len(lines)))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
