"""Shared code of the revised figures (engineer brief 9). A new file, not a copy of a submitted builder.

What it holds
  - the format of the journal: Arial only, every text object between 8 and 12 points at the printed size, panel
    letters bold 12 point, a white margin of 2 points, TIFF as RGB with LZW at 600 dpi (300 if 600 would pass 10 MB);
  - text with a raised exponent ("p < 10" with "-4" above the line) made of ordinary Arial text objects, because
    Arial has no superscript digits and mathtext would embed a second font and set the exponent below 8 points;
  - the reading of result files, with a log of every value a figure draws or prints (figure_values.json);
  - the writers of the PDF, the PNG preview and the TIFF, all three from one bounding box;
  - the audit of the text objects of a figure (font file and size of each).

Nothing here computes a result. Every number a figure shows is read from a file through read_json(), read_csv()
or read_npy(), which record the file and the field.

Second pass of brief 9 (2026-11-22): axis_labels() lists the x and y label of every axes of a figure (a colour
bar is an axes) and whether each starts with a capital letter, a Greek symbol or a number. Both writers store
the list in out/text_audit.json, and check_figures.py reads it. Nothing else is changed here.
"""
import hashlib
import io
import json
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True

import matplotlib

matplotlib.use("Agg")
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.text import Text
from matplotlib.transforms import Bbox

SRC = Path(__file__).resolve().parent
FIGDIR = SRC.parent                       # docs/submission/plosone/revision/figures
ROOT = SRC.parents[5]                     # repository root
OUT = FIGDIR / "out"
VALUES_JSON = FIGDIR / "figure_values.json"
REV = ROOT / "analysis/redteam/revision"
INVENTORY = REV / "s13_inventory_closed.csv"

# ---------------------------------------------------------------------------------------------- format
MAX_WIDTH_IN = 7.5
MIN_WIDTH_IN = 2.63
MAX_HEIGHT_IN = 8.75
MARGIN_PT = 2.0
FULL_WIDTH_IN = MAX_WIDTH_IN - 2 * MARGIN_PT / 72.0      # canvas width whose trimmed page is at most 7.5 in
FS_MIN, FS_MAX = 8.0, 12.0
FS_TICK = 8.0          # tick labels
FS_TEXT = 8.0          # annotations, legends
FS_LABEL = 9.0         # axis labels
FS_TITLE = 9.0         # panel titles
FS_PANEL = 12.0        # panel letters, bold
FS_EXP_BASE = 11.0     # a line that carries a raised exponent
FS_EXP = 8.0           # the exponent itself
EXP_RISE = 0.34        # exponent baseline above the line's baseline, in units of the line's size
TIFF_MAX_BYTES = 10 * 1000 * 1000

ARIAL_FILES = {
    ("normal", "normal"): "Arial.ttf", ("normal", "bold"): "Arial Bold.ttf",
    ("italic", "normal"): "Arial Italic.ttf", ("italic", "bold"): "Arial Bold Italic.ttf",
}

# colours of the submitted builders (figure_style.py and build_main_figures.py), unchanged
C_BLUE, C_ORANGE, C_PURPLE, C_TEAL = "#3574B0", "#E8820E", "#7B2D8E", "#00897B"
C_GRAY, C_LIGHTGRAY, C_DARKGRAY, C_BLACK = "#757575", "#BDBDBD", "#424242", "#212121"


def require_arial():
    """Stop point 5 of the brief: no figure is built if Arial is not installed."""
    found = {}
    for (style, weight), name in ARIAL_FILES.items():
        try:
            path = fm.findfont(fm.FontProperties(family="Arial", style=style, weight=weight),
                               fallback_to_default=False)
        except Exception as e:                                            # pragma: no cover
            raise SystemExit(f"STOP (brief 9, stop point 5): Arial {style}/{weight} is not installed: {e}")
        if Path(path).name != name:
            raise SystemExit(f"STOP (brief 9, stop point 5): Arial {style}/{weight} resolves to {path}")
        found[(style, weight)] = path
    return found


def apply_style():
    require_arial()
    matplotlib.rcParams.update({
        "font.family": "Arial", "font.sans-serif": ["Arial"], "font.size": FS_TEXT,
        "axes.labelsize": FS_LABEL, "axes.titlesize": FS_TITLE, "xtick.labelsize": FS_TICK,
        "ytick.labelsize": FS_TICK, "legend.fontsize": FS_TEXT, "legend.title_fontsize": FS_TEXT,
        "figure.titlesize": FS_TITLE, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "xtick.major.size": 3, "ytick.major.size": 3, "xtick.minor.size": 1.5, "ytick.minor.size": 1.5,
        "axes.spines.top": False, "axes.spines.right": False, "lines.linewidth": 1.0, "patch.linewidth": 0.5,
        "hatch.linewidth": 0.6, "axes.unicode_minus": True, "pdf.fonttype": 42, "ps.fonttype": 42,
        "figure.dpi": 100, "savefig.dpi": 600, "figure.facecolor": "white", "savefig.facecolor": "white",
        "axes.facecolor": "white", "legend.frameon": False, "axes.titlepad": 4.0, "axes.labelpad": 3.0,
    })


def clean_spine(ax):
    """figure_style.clean_spine, unchanged."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(C_DARKGRAY)
    ax.spines["bottom"].set_color(C_DARKGRAY)
    ax.tick_params(colors=C_DARKGRAY)


def panel_letter(ax, letter, dx_pt=-30.0, dy_pt=6.0):
    """Bold 12-point panel letter, placed from the upper left corner of the axes in points."""
    return ax.annotate(letter, xy=(0, 1), xycoords="axes fraction", xytext=(dx_pt, dy_pt),
                       textcoords="offset points", fontsize=FS_PANEL, fontweight="bold", ha="left", va="bottom",
                       color="black", annotation_clip=False)


# ------------------------------------------------------------------------------- text with a raised exponent
_MEASURE = {}


def _text_width_pt(s, size, weight="normal", style="normal"):
    """Width of a string in points, from the font itself (independent of any figure)."""
    key = (s, size, weight, style)
    if key not in _MEASURE:
        from matplotlib.textpath import TextPath
        prop = fm.FontProperties(family="Arial", size=size, weight=weight, style=style)
        # advance width, so that trailing and leading blanks count
        tp_all = TextPath((0, 0), "|" + s + "|", prop=prop)
        tp_bar = TextPath((0, 0), "||", prop=prop)
        _MEASURE[key] = float(tp_all.get_extents().width - tp_bar.get_extents().width)
    return _MEASURE[key]


def exp_parts(p_exponent):
    """Segments for 'p < 10^k': the exponent is its own text object."""
    return ["p < 10", ("sup", f"−{abs(int(p_exponent))}" if p_exponent < 0 else f"{int(p_exponent)}")]


def stat_lines(ax, x, y, lines, *, transform=None, ha="left", va="top", size=FS_TEXT, color=C_DARKGRAY,
               weight="normal", style="normal", leading=1.22, zorder=10, sizes=None, colors=None, dx_pt=0.0,
               dy_pt=0.0):
    """Draw a block of lines. A line is a string or a list of segments; a segment is a string or ("sup", string).

    A line with a raised segment is set at FS_EXP_BASE with the raised part at FS_EXP, unless `sizes` gives its
    size. dx_pt and dy_pt shift the whole block, in points. Every segment is an ordinary Arial text object placed in points from the anchor, so the block does not
    depend on mathtext and every glyph is at least 8 points. Returns the list of text objects.
    """
    transform = ax.transAxes if transform is None else transform
    norm = []
    for i, line in enumerate(lines):
        segs = [line] if isinstance(line, str) else list(line)
        has_sup = any(isinstance(s, tuple) for s in segs)
        lsize = (sizes[i] if sizes is not None and sizes[i] is not None else (FS_EXP_BASE if has_sup else size))
        lcol = colors[i] if colors is not None and colors[i] is not None else color
        norm.append((segs, lsize, lcol))
    # vertical layout in points: baselines measured downward from the top of the block
    ASC, DESC = 0.74, 0.22                     # Arial: top of 'l' and bottom of 'p', in units of the size
    tops, y_cursor = [], 0.0
    for i, (segs, lsize, _) in enumerate(norm):
        has_sup = any(isinstance(s, tuple) for s in segs)
        asc = lsize * ASC + (max(0.0, EXP_RISE * lsize + FS_EXP * ASC - lsize * ASC) if has_sup else 0.0)
        if i == 0:
            base = asc
        else:
            prev = norm[i - 1][1]
            base = y_cursor + max(leading * max(prev, lsize) * 0.92, prev * DESC + asc + 1.0)
        tops.append(base)
        y_cursor = base
    height = y_cursor + norm[-1][1] * DESC
    if va == "top":
        shift = 0.0
    elif va == "bottom":
        shift = height
    elif va == "center":
        shift = height / 2.0
    else:
        raise ValueError(va)
    artists = []
    for (segs, lsize, lcol), base in zip(norm, tops):
        widths = []
        for s in segs:
            if isinstance(s, tuple):
                widths.append(_text_width_pt(s[1], FS_EXP, weight, style) + 0.4)
            else:
                widths.append(_text_width_pt(s, lsize, weight, style))
        total = sum(widths)
        x0 = {"left": 0.0, "center": -total / 2.0, "right": -total}[ha]
        for s, w in zip(segs, widths):
            if isinstance(s, tuple):
                txt, fsz, dy, dx = s[1], FS_EXP, EXP_RISE * lsize, 0.4
            else:
                txt, fsz, dy, dx = s, lsize, 0.0, 0.0
            a = ax.annotate(txt, xy=(x, y), xycoords=transform, xytext=(x0 + dx + dx_pt, shift - base + dy + dy_pt),
                            textcoords="offset points", ha="left", va="baseline", fontsize=fsz, color=lcol,
                            fontweight=weight, fontstyle=style, zorder=zorder, annotation_clip=False)
            artists.append(a)
            x0 += w
    return artists


def leader_lines(ax, texts, points, min_pt=7.0, color="gray", lw=0.5):
    """A straight line from each point to the nearest edge of its label, drawn only when the label stands more
    than `min_pt` points away from its point. The line ends at the edge of the label and never crosses its text."""
    fig = ax.figure
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    inv = ax.transData.inverted()
    scale = 72.0 / fig.dpi
    for t, (px, py) in zip(texts, points):
        bb = t.get_window_extent(renderer)
        dx, dy = ax.transData.transform((px, py))
        nx = min(max(dx, bb.x0), bb.x1)
        ny = min(max(dy, bb.y0), bb.y1)
        dist_pt = float(np.hypot(nx - dx, ny - dy)) * scale
        if dist_pt > min_pt:
            ex, ey = inv.transform((nx, ny))
            ax.annotate("", xy=(px, py), xytext=(ex, ey), textcoords="data",
                        arrowprops=dict(arrowstyle="-", color=color, lw=lw, shrinkA=1.0, shrinkB=3.5))


# ------------------------------------------------------------------------------------- p-values as printed
def p_floor_exponent(p):
    """The power of ten a permutation p at its floor is strictly below (9.999e-05 -> -4; 9.99999e-07 -> -6).

    The rule of scripts/generate_phase1_figures._p_bound, unchanged."""
    exp = math.ceil(math.log10(p))
    if 10.0 ** exp <= p:
        exp += 1
    return exp


def is_at_floor(p, n_permutations):
    """True when p is the smallest value a permutation test of that size can give, (0 + 1)/(n + 1)."""
    return bool(abs(p - 1.0 / (n_permutations + 1)) < 1e-15)


def p_segments(p, n_permutations=None, digits=2):
    """Segments and the plain string of a p as the figures print it.

    At a permutation floor: 'p < 10^k' with k from the value. Otherwise 'p = ' and the value to `digits`
    significant digits."""
    if n_permutations is not None and is_at_floor(p, n_permutations):
        k = p_floor_exponent(p)
        return exp_parts(k), f"p < 10^{k}"
    s = f"p = {p:.{digits}g}"
    return [s], s


# ----------------------------------------------------------------------------- reading files, with a log
_JSON_CACHE, _CSV_CACHE = {}, {}
VALUES = []                 # every value a figure draws or prints
_INVENTORY = None


def rel(path):
    return str(Path(path).resolve().relative_to(ROOT)) if Path(path).is_absolute() else str(path)


def load_json(relpath):
    relpath = rel(relpath)
    if relpath not in _JSON_CACHE:
        with open(ROOT / relpath) as f:
            _JSON_CACHE[relpath] = json.load(f)
    return _JSON_CACHE[relpath]


def resolve(obj, path):
    """Walk a JSON value. A step is a key, a list index, a dict of field=value that picks the one matching element
    of a list, or "*" for every element of a list or every value of a dict (in stored order)."""
    cur = [obj]
    multi = False
    for step in path:
        nxt = []
        for c in cur:
            if step == "*":
                multi = True
                nxt.extend(c.values() if isinstance(c, dict) else c)
            elif isinstance(step, dict):
                hits = [e for e in c if all(e.get(k) == v for k, v in step.items())]
                if len(hits) != 1:
                    raise KeyError(f"{step} matches {len(hits)} elements, expected one")
                nxt.append(hits[0])
            else:
                nxt.append(c[step])
        cur = nxt
    return cur if multi else cur[0]


def field_text(path):
    out = ""
    for step in path:
        if isinstance(step, dict):
            out += "[" + ", ".join(f"{k}={v}" for k, v in step.items()) + "]"
        elif isinstance(step, int):
            out += f"[{step}]"
        elif step == "*":
            out += "[*]"
        else:
            out += ("." if out else "") + str(step)
    return out


def inventory_row(number):
    global _INVENTORY
    if _INVENTORY is None:
        import csv
        with open(INVENTORY, newline="") as f:
            _INVENTORY = {r["number"]: r for r in csv.DictReader(f)}
    return _INVENTORY[number]


def array_summary(a):
    a = np.ascontiguousarray(np.asarray(a, dtype=np.float64))
    return {"n": int(a.size), "sha256_of_float64_bytes": hashlib.sha256(a.tobytes()).hexdigest(),
            "minimum": float(a.min()), "maximum": float(a.max()), "median": float(np.median(a))}


def log_value(figure, panel, what, drawn, file, field, value, *, kind="json", path=None, fmt=None, row=None,
              note=None, **extra):
    """One entry of figure_values.json."""
    e = {"figure": figure, "panel": panel, "what": what, "as_drawn": drawn, "file": rel(file), "field": field,
         "value_read": value, "kind": kind}
    if path is not None:
        e["path"] = path
    if fmt is not None:
        e["format"] = fmt
    if row is not None:
        e["inventory_row"] = row
        r = inventory_row(row)
        e["inventory_source_file"] = r["source_file"]
        e["inventory_source_field"] = r["source_field"]
    if note is not None:
        e["note"] = note
    e.update(extra)
    VALUES.append(e)
    return e


FORMATS = {
    "f1": lambda v: f"{v:.1f}", "f2": lambda v: f"{v:.2f}", "f3": lambda v: f"{v:.3f}", "f4": lambda v: f"{v:.4f}",
    "int": lambda v: f"{int(v)}", "comma": lambda v: f"{int(v):,}", "g": lambda v: f"{v:g}",
    "pct0": lambda v: f"{100 * v:.0f}%", "pct1": lambda v: f"{100 * v:.1f}%",
    "signed2": lambda v: f"{v:+.2f}".replace("-", "−"), "signed3": lambda v: f"{v:+.3f}".replace("-", "−"),
    "minus2": lambda v: f"{v:.2f}".replace("-", "−"), "minus3": lambda v: f"{v:.3f}".replace("-", "−"),
    "trunc3": lambda v: f"{int(v * 1000) / 1000:.3f}",
    "p2g": lambda v: f"p = {v:.2g}", "p4f": lambda v: f"p = {v:.4f}", "p3f": lambda v: f"p = {v:.3f}",
    "p2f": lambda v: f"p = {v:.2f}",
    "p_floor": lambda v: f"p < 10^{p_floor_exponent(v)}",
    "str": lambda v: str(v),
    "millions": lambda v: f"{int(v) // 1_000_000}M" if int(v) % 1_000_000 == 0 else f"{int(v):,}",
}


def read_json(figure, panel, what, file, path, fmt=None, *, row=None, note=None, drawn=None):
    """Read one value from a JSON result file and log it. Returns (value, text as drawn)."""
    value = resolve(load_json(file), path)
    text = drawn if drawn is not None else (FORMATS[fmt](value) if fmt else "(drawn, not printed)")
    log_value(figure, panel, what, text, file, field_text(path), value, kind="json", path=path, fmt=fmt, row=row,
              note=note)
    return value, text


def read_json_series(figure, panel, what, file, path, *, row=None, note=None, drawn="(drawn, not printed)"):
    """Read a list of numbers from a JSON result file (a path with "*", or a stored list) and log its summary."""
    values = resolve(load_json(file), path)
    values = [float(v) for v in values]
    log_value(figure, panel, what, drawn, file, field_text(path), array_summary(values), kind="json_series",
              path=path, row=row, note=note)
    return np.array(values, dtype=float)


def read_json_table(figure, panel, what, file, path, field, *, where=None, row=None, note=None,
                    drawn="(drawn, not printed)"):
    """One field of every record under `path` (a dict of records or a list of records), optionally only the
    records that match `where`. Returns (keys or indices, values) in stored order and logs the summary."""
    node = resolve(load_json(file), path)
    items = list(node.items()) if isinstance(node, dict) else list(enumerate(node))
    keep = [(k, r) for k, r in items if all(r.get(a) == b for a, b in (where or {}).items())]
    keys = [k for k, _ in keep]
    values = np.array([float(r[field]) for _, r in keep], dtype=float)
    wtxt = f" where {', '.join(f'{a}={b}' for a, b in where.items())}" if where else ""
    log_value(figure, panel, what, drawn, file, f"{field_text(path)}[*].{field}{wtxt}", array_summary(values),
              kind="json_table", path=path, row=row, note=note, table_field=field, where=where)
    return keys, values


def read_csv_count_prefix(figure, panel, what, file, column, prefix, fmt="int", *, note=None, drawn=None):
    """The number of rows of a CSV file whose `column` starts with `prefix`."""
    df = load_csv(file)
    value = int(df[column].astype(str).str.startswith(prefix).sum())
    text = drawn if drawn is not None else FORMATS[fmt](value)
    log_value(figure, panel, what, text, file, f"number of rows whose {column} starts with {prefix!r}", value,
              kind="csv_count_prefix", fmt=fmt, note=note, column=column, prefix=prefix)
    return value, text


def load_csv(relpath, **kw):
    import pandas as pd
    key = (rel(relpath), tuple(sorted(kw.items())))
    if key not in _CSV_CACHE:
        _CSV_CACHE[key] = pd.read_csv(ROOT / rel(relpath), **kw)
    return _CSV_CACHE[key]


def read_csv_value(figure, panel, what, file, column, where, fmt=None, *, row=None, note=None, drawn=None):
    """One cell of a CSV file: the row that matches `where` (column -> value), the named column."""
    df = load_csv(file)
    m = np.ones(len(df), dtype=bool)
    for k, v in where.items():
        m &= (df[k] == v).to_numpy()
    if m.sum() != 1:
        raise KeyError(f"{file}: {where} matches {int(m.sum())} rows, expected one")
    value = df.loc[m, column].iloc[0]
    value = value.item() if hasattr(value, "item") else value
    text = drawn if drawn is not None else (FORMATS[fmt](value) if fmt else "(drawn, not printed)")
    log_value(figure, panel, what, text, file, f"{column}[{', '.join(f'{k}={v}' for k, v in where.items())}]", value,
              kind="csv_value", fmt=fmt, row=row, note=note, column=column, where=where)
    return value, text


def read_csv_column(figure, panel, what, file, column, *, where=None, row=None, note=None,
                    drawn="(drawn, not printed)", op=None, fmt=None):
    """A column of a CSV file (optionally the rows that match `where`), logged by its summary; with `op`
    ('median', 'count', 'min', 'max') the logged and returned value is that summary of the column."""
    df = load_csv(file)
    m = np.ones(len(df), dtype=bool)
    for k, v in (where or {}).items():
        m &= (df[k] == v).to_numpy()
    col = df.loc[m, column]
    wtxt = f"[{', '.join(f'{k}={v}' for k, v in (where or {}).items())}]" if where else ""
    if op is None:
        log_value(figure, panel, what, drawn, file, f"{column}{wtxt} (the column)", array_summary(col.to_numpy()),
                  kind="csv_column", row=row, note=note, column=column, where=where)
        return col.to_numpy()
    value = {"median": lambda c: float(np.median(c)), "count": lambda c: int(len(c)), "min": lambda c: float(c.min()),
             "max": lambda c: float(c.max())}[op](col.to_numpy())
    text = drawn if drawn != "(drawn, not printed)" else (FORMATS[fmt](value) if fmt else drawn)
    log_value(figure, panel, what, text, file, f"{op} of {column}{wtxt}", value, kind="csv_column_op", fmt=fmt,
              row=row, note=note, column=column, where=where, op=op)
    return value, text


def read_npy(figure, panel, what, file, *, row=None, note=None, drawn="(drawn as a histogram)"):
    a = np.load(ROOT / rel(file))
    log_value(figure, panel, what, drawn, file, "(the whole array)", array_summary(a), kind="npy", row=row, note=note)
    return a


def log_derived(figure, panel, what, drawn, statement, inputs, *, note=None, row=None):
    """A label that states something about several values: `statement` is the test applied, `inputs` the list of
    (file, field text, path) whose values it was computed from. The builder has already checked that it is true."""
    log_value(figure, panel, what, drawn, inputs[0][0], "; ".join(i[1] for i in inputs),
              {"statement": statement, "true": True}, kind="derived", row=row, note=note,
              inputs=[{"file": rel(i[0]), "field": i[1], "path": i[2]} for i in inputs])


def write_values(figures_built):
    """figure_values.json: the entries of the figures built in this run replace the earlier ones of those figures."""
    old = []
    if VALUES_JSON.exists():
        old = [e for e in json.load(open(VALUES_JSON))["entries"] if e["figure"] not in figures_built]
    entries = old + VALUES
    order = {name: i for i, name in enumerate(
        ["Fig 1", "Fig 2", "Fig 3", "Fig 4", "Fig 5", "S1 Fig", "S2 Fig", "S3 Fig", "S4 Fig", "S5 Fig"])}
    entries.sort(key=lambda e: order.get(e["figure"], 99))          # stable: keeps the order of drawing
    doc = {
        "what": "Every value that a revised figure draws or prints, with the file and the field it was read from "
                "when the figure was built (engineer brief 9).",
        "how_to_read": {
            "as_drawn": "the text printed in the figure; '(drawn, not printed)' for a height, a position or a series; "
                        "an exponent is written 10^-4 here and is raised in the figure",
            "file, field": "the result file and the field; 'path' is the same field in a form a script can follow "
                           "(a key, a list index, a dict that picks the one matching element, or '*' for all)",
            "value_read": "the value in the file; for a series or an array, its number, extremes, median and the "
                          "sha256 of its values as float64",
            "format": "how as_drawn follows from value_read (see FORMATS in src/revfig_common.py)",
            "inventory_row": "the row of s13_inventory_closed.csv, with the file and field that row names",
        },
        "checked_by": "docs/submission/plosone/revision/figures/src/check_figures.py",
        "n_entries": len(entries), "entries": entries,
    }
    VALUES_JSON.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    return len(entries)


# ------------------------------------------------------------------------------------------ text audit
def audit_text(fig):
    """Every visible, non-empty text object of the figure: its string, size, weight, style and font file."""
    rows = []
    for t in fig.findobj(Text):
        s = t.get_text()
        if not s or not s.strip() or not t.get_visible():
            continue
        # a text object inside an invisible parent (a hidden axis, a hidden legend) is not drawn
        parent, hidden = t, False
        while parent is not None:
            if hasattr(parent, "get_visible") and not parent.get_visible():
                hidden = True
                break
            parent = getattr(parent, "axes", None) if not isinstance(parent, matplotlib.axes.Axes) else None
        if hidden:
            continue
        fp = t.get_fontproperties()
        path = fm.findfont(fp, fallback_to_default=False)
        rows.append({"text": s, "size": float(t.get_fontsize()), "weight": str(fp.get_weight()),
                     "style": str(fp.get_style()), "font_file": Path(path).name, "mathtext": "$" in s})
    return rows


def audit_summary(rows):
    sizes = [r["size"] for r in rows]
    bad_font = [r for r in rows if r["font_file"] not in ARIAL_FILES.values()]
    bad_size = [r for r in rows if not (FS_MIN - 1e-9 <= r["size"] <= FS_MAX + 1e-9)]
    return {"text_objects": len(rows), "smallest_pt": min(sizes), "largest_pt": max(sizes),
            "font_files": sorted({r["font_file"] for r in rows}),
            "not_arial": [r["text"] for r in bad_font], "outside_8_to_12": [(r["text"], r["size"]) for r in bad_size],
            "mathtext": [r["text"] for r in rows if r["mathtext"]],
            "all_arial": not bad_font, "all_8_to_12": not bad_size}


def axis_labels(fig):
    """The x and y label of every visible axes of the figure (a colour bar is an axes), and whether each starts with
    a capital letter: the first letter or digit of the label is tested (a leading sign such as "|" is passed over).
    A label that starts with a Greek symbol (the quantity rho) or with a number (the name "10x") is listed apart:
    neither has a capital form that keeps its meaning."""
    rows = []
    for ax in fig.get_axes():
        if not ax.get_visible():
            continue
        for which, axis in (("x", ax.xaxis), ("y", ax.yaxis)):
            lab = axis.get_label()
            s = lab.get_text()
            if not s or not s.strip() or not lab.get_visible() or not axis.get_visible():
                continue
            first = next((ch for ch in s if ch.isalnum()), "")
            number = first.isdigit()
            symbol = bool(first) and "\u0370" <= first <= "\u03ff"
            rows.append({"axis": which, "label": s, "first_letter_or_digit": first,
                         "starts_with_a_capital": bool(first) and first.isupper() and not symbol and not number,
                         "starts_with_a_symbol": symbol, "starts_with_a_number": number})
    return rows


# ----------------------------------------------------------------------------------------------- writers
def page_bbox(fig, margin_pt=MARGIN_PT):
    """The bounding box of everything drawn, in inches, with the white margin added.

    matplotlib's tight box is measured from text metrics and legend boxes and can leave several points of white
    on a side. The ink itself is found on a 300 dpi rendering of a slightly larger box, and the margin is added
    to that, so that the white border is the 2 points asked for (to a third of a point)."""
    from PIL import Image
    fig.canvas.draw()
    tight = fig.get_tightbbox(fig.canvas.get_renderer())
    pad = 8.0 / 72.0
    box0 = Bbox.from_extents(tight.x0 - pad, tight.y0 - pad, tight.x1 + pad, tight.y1 + pad)
    dpi = 300
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, bbox_inches=box0)
    buf.seek(0)
    rgba = Image.open(buf).convert("RGBA")
    rgb = np.asarray(Image.alpha_composite(Image.new("RGBA", rgba.size, (255, 255, 255, 255)), rgba).convert("RGB"))
    ink = (rgb < 250).any(axis=2)
    rows, cols = np.where(ink.any(axis=1))[0], np.where(ink.any(axis=0))[0]
    sx, sy = box0.width / rgb.shape[1], box0.height / rgb.shape[0]
    x0, x1 = box0.x0 + cols[0] * sx, box0.x0 + (cols[-1] + 1) * sx
    y1, y0 = box0.y1 - rows[0] * sy, box0.y1 - (rows[-1] + 1) * sy
    m = margin_pt / 72.0
    return Bbox.from_extents(x0 - m, y0 - m, x1 + m, y1 + m)


def save_main_figure(fig, stem, *, audit_json=None):
    """Write out/<stem>.pdf, .png (150 dpi) and .tif (RGB, LZW, 600 dpi; 300 if 600 passes 10 MB)."""
    from PIL import Image
    OUT.mkdir(parents=True, exist_ok=True)
    box = page_bbox(fig)
    w_in, h_in = box.width, box.height
    import os
    if os.environ.get("REVFIG_PREVIEW_DIR"):            # a look at the page before the checks, while laying out
        fig.savefig(Path(os.environ["REVFIG_PREVIEW_DIR"]) / f"{stem}_preview.png", dpi=110, bbox_inches=box)
    if not (MIN_WIDTH_IN <= w_in <= MAX_WIDTH_IN + 1e-6) or h_in > MAX_HEIGHT_IN + 1e-6:
        raise SystemExit(f"STOP (brief 9, stop point 5): {stem} is {w_in:.3f} x {h_in:.3f} in; the limits are "
                         f"{MIN_WIDTH_IN} to {MAX_WIDTH_IN} in wide and at most {MAX_HEIGHT_IN} in high")
    rows = audit_text(fig)
    summ = audit_summary(rows)
    if not (summ["all_arial"] and summ["all_8_to_12"]) or summ["mathtext"]:
        raise SystemExit(f"STOP (brief 9, stop point 5): {stem} has text outside the format: {summ}")
    meta = {"CreationDate": None}
    fig.savefig(OUT / f"{stem}.pdf", bbox_inches=box, metadata=meta)
    fig.savefig(OUT / f"{stem}.png", dpi=150, bbox_inches=box, metadata={"Software": None})
    info = None
    for dpi in (600, 300):
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=dpi, bbox_inches=box)
        buf.seek(0)
        rgba = Image.open(buf).convert("RGBA")
        white = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        rgb = Image.alpha_composite(white, rgba).convert("RGB")
        path = OUT / f"{stem}.tif"
        rgb.save(path, format="TIFF", compression="tiff_lzw", dpi=(dpi, dpi))
        size = path.stat().st_size
        info = {"dpi": dpi, "pixels": list(rgb.size), "bytes": size}
        if size < TIFF_MAX_BYTES:
            break
    result = {"figure": stem, "width_in": round(w_in, 4), "height_in": round(h_in, 4), "tiff": info, "text": summ,
              "axis_labels": axis_labels(fig), "text_objects": rows}
    if audit_json is not None:
        audit_json[stem] = result
    print(f"wrote {stem}: {w_in:.3f} x {h_in:.3f} in; TIFF {info['pixels'][0]} x {info['pixels'][1]} px at "
          f"{info['dpi']} dpi, {info['bytes']:,} bytes; text {summ['smallest_pt']:g} to {summ['largest_pt']:g} pt, "
          f"{summ['text_objects']} objects")
    return result


def save_supporting_figure(fig, stem, *, audit_json=None):
    """Write out/<stem>.pdf and a .png preview. Text must be Arial and at least 8 points."""
    OUT.mkdir(parents=True, exist_ok=True)
    box = page_bbox(fig)
    rows = audit_text(fig)
    summ = audit_summary(rows)
    too_small = [(r["text"], r["size"]) for r in rows if r["size"] < FS_MIN - 1e-9]
    if not summ["all_arial"] or too_small or summ["mathtext"]:
        raise SystemExit(f"STOP: {stem} has text outside the format: not Arial {summ['not_arial']}; under 8 pt "
                         f"{too_small}; mathtext {summ['mathtext']}")
    fig.savefig(OUT / f"{stem}.pdf", bbox_inches=box, metadata={"CreationDate": None})
    fig.savefig(OUT / f"{stem}.png", dpi=150, bbox_inches=box, metadata={"Software": None})
    result = {"figure": stem, "width_in": round(box.width, 4), "height_in": round(box.height, 4), "text": summ,
              "axis_labels": axis_labels(fig), "text_objects": rows}
    if audit_json is not None:
        audit_json[stem] = result
    print(f"wrote {stem}: {box.width:.3f} x {box.height:.3f} in; text {summ['smallest_pt']:g} to "
          f"{summ['largest_pt']:g} pt, {summ['text_objects']} objects")
    return result


def write_audit(audit, name="text_audit.json"):
    """out/text_audit.json: the entries of the figures built in this run replace the earlier ones."""
    path = OUT / name
    old = json.load(open(path)) if path.exists() else {}
    old.update(audit)
    path.write_text(json.dumps(old, indent=1, ensure_ascii=False) + "\n")
