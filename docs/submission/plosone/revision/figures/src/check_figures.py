#!/usr/bin/env python3
"""check_figures.py -- the checks of engineer brief 9 on the revised figures. A new file, not a copy.

Usage (repository root):  .venv/bin/python -I -B docs/submission/plosone/revision/figures/src/check_figures.py
It reads what the two builders wrote and builds nothing but the comparison images. It writes
out/check_report.json, out/compare_Fig1.png to out/compare_Fig5.png and out/contact_sheet.png, and exits with
status 1 if a check fails.

  1. Each TIFF: pixel size, dpi, colour mode, bits per channel, compression, alpha, file size, the size in
     inches and the white margin, each against the format of the journal.
  2. Each figure: smallest and largest text size, from the figure's text objects (out/text_audit.json, written at
     build time) and, independently, from the text of the PDF itself; the fonts embedded in the PDF.
  3. figure_values.json against the result files: every entry is read again from its file and field and compared
     with the value recorded; where the entry gives a format, the text as drawn is formed again from the value.
  4. One image per main figure with the submitted and the revised figure side by side, and one sheet of the five.
  5. Second pass of brief 9: every axis label starts with a capital letter, from the labels each builder recorded
     in out/text_audit.json. A label that begins with a Greek symbol or with a number is listed and does not fail
     the check: neither has a capital form that keeps its meaning.
"""
import csv
import glob
import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
SRC = Path(__file__).resolve().parent
sys.path.insert(0, str(SRC))

import fitz
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import revfig_common as rc

ROOT, OUT = rc.ROOT, rc.OUT
SUBMITTED = ROOT / "docs/submission/plosone/figures"
MAIN = ["Fig1", "Fig2", "Fig3", "Fig4", "Fig5"]
SUPP = ["S1_Fig", "S2_Fig", "S3_Fig", "S4_Fig", "S5_Fig"]
ARIAL_PDF_NAMES = {"ArialMT", "Arial-BoldMT", "Arial-ItalicMT", "Arial-BoldItalicMT"}
FAILS = []


def fail(msg):
    FAILS.append(msg)
    print("FAIL", msg)


# ------------------------------------------------------------------------------------------ 1. the TIFFs
def white_margin_pt(img, dpi):
    """Width of the all-white border on each side, in points."""
    a = np.asarray(img)
    nonwhite = (a < 250).any(axis=2)
    rows, cols = np.where(nonwhite.any(axis=1))[0], np.where(nonwhite.any(axis=0))[0]
    top, bottom = rows[0], a.shape[0] - 1 - rows[-1]
    left, right = cols[0], a.shape[1] - 1 - cols[-1]
    return {k: round(float(v) * 72.0 / dpi, 2) for k, v in (("left", left), ("right", right), ("top", top),
                                                             ("bottom", bottom))}


def check_tiffs():
    out = {}
    for stem in MAIN:
        path = OUT / f"{stem}.tif"
        img = Image.open(path)
        dpi = tuple(float(x) for x in img.info.get("dpi", (0, 0)))
        w, h = img.size
        comp = img.info.get("compression")
        bits = img.tag_v2.get(258)
        samples = img.tag_v2.get(277)
        extra = img.tag_v2.get(338)
        n_frames = getattr(img, "n_frames", 1)
        size = path.stat().st_size
        w_in, h_in = w / dpi[0], h / dpi[1]
        margin = white_margin_pt(img.convert("RGB"), dpi[0])
        req = {
            "TIFF, one page": img.format == "TIFF" and n_frames == 1,
            "RGB, 8 bits per channel": img.mode == "RGB" and tuple(bits) == (8, 8, 8) and samples == 3,
            "LZW compression": comp == "tiff_lzw",
            "no alpha channel": img.mode == "RGB" and not extra,
            "under 10 MB": size < 10 * 1000 * 1000,
            "300 to 600 dpi": dpi[0] == dpi[1] and 300 <= dpi[0] <= 600,
            "width 2.63 to 7.5 in": 2.63 <= w_in <= 7.5 + 1e-6,
            "height at most 8.75 in": h_in <= 8.75 + 1e-6,
            "white margin of about 2 points": all(1.5 <= v <= 3.0 for v in margin.values()),
        }
        out[stem] = {"file": rc.rel(path), "pixels": [w, h], "dpi": list(dpi), "mode": img.mode,
                     "bits_per_sample": list(bits), "samples_per_pixel": samples, "compression": comp,
                     "extra_samples_tag": list(extra) if extra else None, "pages": n_frames, "bytes": size,
                     "megabytes": round(size / 1e6, 3), "width_in": round(w_in, 4), "height_in": round(h_in, 4),
                     "white_margin_pt": margin, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                     "requirements": req, "pass": all(req.values())}
        for k, v in req.items():
            if not v:
                fail(f"{stem}.tif: {k}")
    return out


# ------------------------------------------------------------------------------------------- 2. the text
def pdf_text(path):
    doc = fitz.open(path)
    page = doc[0]
    spans = [s for b in page.get_text("dict")["blocks"] if b["type"] == 0 for l in b["lines"] for s in l["spans"]
             if s["text"].strip()]
    fonts = sorted({(f[3], f[2], f[1]) for f in page.get_fonts()})          # (base font, type, file extension)
    sizes = [round(s["size"], 2) for s in spans]
    span_fonts = sorted({s["font"] for s in spans})
    return {"pages": len(doc), "page_in": [round(page.rect.width / 72, 4), round(page.rect.height / 72, 4)],
            "text_spans": len(spans), "smallest_pt": min(sizes), "largest_pt": max(sizes),
            "fonts_of_the_text": span_fonts,
            "fonts_embedded": [{"name": n.split("+")[-1], "type": t, "embedded_as": e} for n, t, e in fonts],
            "images_on_the_page": len(page.get_images(full=True))}


def check_text():
    audit = json.load(open(OUT / "text_audit.json"))
    out = {}
    for stem in MAIN + SUPP:
        a = audit[stem]["text"]
        p = pdf_text(OUT / f"{stem}.pdf")
        emb = {f["name"] for f in p["fonts_embedded"]}
        main = stem in MAIN
        req = {
            "every text object in Arial": a["all_arial"] and set(a["font_files"]) <= set(rc.ARIAL_FILES.values()),
            "only Arial embedded in the PDF, as TrueType": emb <= ARIAL_PDF_NAMES and all(
                f["embedded_as"] == "ttf" for f in p["fonts_embedded"]),
            "no mathtext": not a["mathtext"],
            "smallest text at least 8 points (text objects and PDF)": a["smallest_pt"] >= 8 - 1e-9 and p["smallest_pt"] >= 8 - 0.01,
        }
        if main:
            req["largest text at most 12 points (text objects and PDF)"] = a["largest_pt"] <= 12 + 1e-9 and p["largest_pt"] <= 12.01
            letters = [r for r in audit[stem]["text_objects"] if len(r["text"]) == 1 and r["text"] in "ABCDEF"
                       and r["weight"] in ("bold", "700")]
            expected = {"Fig1": "ABCD", "Fig2": "ABC", "Fig3": "", "Fig4": "ABC", "Fig5": "ABCD"}[stem]
            req["panel letters bold 12 point"] = ("".join(sorted(r["text"] for r in letters)) == expected
                                                   and all(r["size"] == 12.0 for r in letters))
            # the heat map of Fig 2A and its colour bar are drawn from data as images; no other figure has one
            req["no pasted panel image"] = p["images_on_the_page"] == (2 if stem == "Fig2" else 0)
        out[stem] = {"text_objects": a["text_objects"], "smallest_pt_text_objects": a["smallest_pt"],
                     "largest_pt_text_objects": a["largest_pt"], "font_files_text_objects": a["font_files"],
                     "pdf": p, "requirements": req, "pass": all(req.values())}
        for k, v in req.items():
            if not v:
                fail(f"{stem}: {k}")
    return out


# ------------------------------------------------------------------------- 3. the values against the files
def summary_equal(a, b):
    return (a["n"] == b["n"] and a["sha256_of_float64_bytes"] == b["sha256_of_float64_bytes"]
            and a["minimum"] == b["minimum"] and a["maximum"] == b["maximum"] and a["median"] == b["median"])


def reread(e):
    """The value of an entry, read again from its file. Returns (value, how) or raises."""
    kind = e["kind"]
    if kind == "json":
        return rc.resolve(rc.load_json(e["file"]), e["path"]), "json"
    if kind == "json_series":
        return rc.array_summary([float(v) for v in rc.resolve(rc.load_json(e["file"]), e["path"])]), "series"
    if kind == "json_table":
        node = rc.resolve(rc.load_json(e["file"]), e["path"])
        items = list(node.values()) if isinstance(node, dict) else list(node)
        keep = [r for r in items if all(r.get(a) == b for a, b in (e.get("where") or {}).items())]
        return rc.array_summary([float(r[e["table_field"]]) for r in keep]), "series"
    if kind in ("csv_value", "csv_column", "csv_column_op", "csv_count_prefix", "csv_nunique", "csv_nrows",
                "csv_categories", "csv_count_le_ratio"):
        import pandas as pd
        df = pd.read_csv(ROOT / e["file"])
        if kind == "csv_value":
            m = np.ones(len(df), dtype=bool)
            for k, v in e["where"].items():
                m &= (df[k] == v).to_numpy()
            assert m.sum() == 1
            v = df.loc[m, e["column"]].iloc[0]
            return (v.item() if hasattr(v, "item") else v), "csv"
        if kind == "csv_count_prefix":
            return int(df[e["column"]].astype(str).str.startswith(e["prefix"]).sum()), "csv"
        if kind == "csv_nunique":
            return int(df[e["column"]].nunique()), "csv"
        if kind == "csv_nrows":
            return int(len(df)), "csv"
        if kind == "csv_categories":
            d2 = df.set_index("cell_type")
            return sorted({d2.loc[t, e["column"]] for t in e["types"]}), "csv"
        if kind == "csv_count_le_ratio":
            doc = rc.load_json(e["ratio_file"])
            ratio = rc.resolve(doc, e["numerator"]) / rc.resolve(doc, e["denominator"])
            return int((df[e["column"]] <= ratio).sum()), "csv"
        m = np.ones(len(df), dtype=bool)
        for k, v in (e.get("where") or {}).items():
            m &= (df[k] == v).to_numpy()
        sub = df.loc[m]
        if e.get("order_of"):                                     # the rows of another table, in its order
            other = pd.read_csv(ROOT / e["order_of"]).dropna(subset=[e["dropna_on"]])
            col = sub.set_index("gene_id").loc[other["gene_id"], e["column"]]
        elif e.get("dropna_on"):
            col = sub.dropna(subset=[e["dropna_on"]])[e["column"]]
        elif e.get("dropna"):
            col = sub[e["column"]].dropna()
        else:
            col = sub[e["column"]]
        if kind == "csv_column":
            return rc.array_summary(col.to_numpy()), "series"
        op = {"median": lambda c: float(np.median(c)), "count": lambda c: int(len(c)), "min": lambda c: float(c.min()),
              "max": lambda c: float(c.max())}[e["op"]]
        return op(col.to_numpy()), "csv"
    if kind == "npy":
        return rc.array_summary(np.load(ROOT / e["file"])), "series"
    if kind == "file_count":
        return len(sorted((ROOT / e["file"]).glob(e["pattern"]))), "files"
    if kind == "ratio":
        doc = rc.load_json(e["file"])
        return rc.resolve(doc, e["numerator"]) / rc.resolve(doc, e["denominator"]), "json"
    if kind == "derived":
        vals = []
        for i in e["inputs"]:
            v = rc.resolve(rc.load_json(i["file"]), i["path"])
            vals += [float(x) for x in v] if isinstance(v, list) else [float(v)]
        drawn = e["as_drawn"]
        if "p < 10^" in drawn:
            k = int(drawn.split("10^")[1].split()[0])
            n_below = sum(v < 10.0 ** k for v in vals)
            ok = n_below == len(vals) if ("all" in drawn or "both" in drawn) else True
            return {"statement": e["value_read"]["statement"], "true": bool(ok)}, "derived"
        raise ValueError("derived entry of unknown form")
    if kind == "computed_from_centroids":
        import pandas as pd
        from scipy.spatial.distance import pdist, squareform
        scaled = ROOT / "output/phase2/scaled_35types"
        cts = list(np.load(scaled / "pca_centroids_35.npz", allow_pickle=True)["cell_types"])
        hc = pd.read_csv(scaled / "centroids_human_35.csv", index_col=0).loc[cts].values
        mc = pd.read_csv(scaled / "centroids_mouse_35.csv", index_col=0).loc[cts].values
        D = squareform(pdist(0.5 * (hc + mc), metric="euclidean"))
        np.fill_diagonal(D, np.nan)
        return rc.array_summary(np.nanmean(D, axis=1)), "series"
    if kind == "regenerated":
        return None, "regenerated"
    raise ValueError(f"unknown kind {kind}")


def check_values():
    doc = json.load(open(rc.VALUES_JSON))
    entries = doc["entries"]
    inv = {r["number"]: r for r in csv.DictReader(open(rc.INVENTORY, newline=""))}
    per_fig, problems, not_in_a_file, row_file_other = {}, [], [], []
    n_found = n_equal = n_format = n_format_ok = 0
    for e in entries:
        fig = e["figure"]
        st = per_fig.setdefault(fig, {"entries": 0, "found_and_equal": 0, "regenerated_when_drawn": 0})
        st["entries"] += 1
        try:
            value, how = reread(e)
        except Exception as ex:                                           # not found
            problems.append({"figure": fig, "panel": e["panel"], "what": e["what"], "problem": f"not found: {ex!r}"})
            continue
        if how == "regenerated":
            st["regenerated_when_drawn"] += 1
            not_in_a_file.append({"figure": fig, "panel": e["panel"], "what": e["what"], "note": e.get("note")})
            continue
        n_found += 1
        rec = e["value_read"]
        equal = summary_equal(value, rec) if how == "series" else (value == rec)
        if equal:
            n_equal += 1
            st["found_and_equal"] += 1
        else:
            problems.append({"figure": fig, "panel": e["panel"], "what": e["what"], "problem": "differs",
                             "in_file": value, "recorded": rec})
        fmt = e.get("format")
        if fmt in rc.FORMATS and how in ("json", "csv", "files"):
            n_format += 1
            if rc.FORMATS[fmt](value) == e["as_drawn"]:
                n_format_ok += 1
            else:
                problems.append({"figure": fig, "panel": e["panel"], "what": e["what"],
                                 "problem": f"as drawn {e['as_drawn']!r} is not format {fmt} of {value!r}"})
        row = e.get("inventory_row")
        if row and e["kind"] in ("json", "ratio"):
            named = [f.strip() for f in inv[row]["source_file"].split(";")]
            if e["file"] not in named:
                row_file_other.append({"figure": fig, "panel": e["panel"], "what": e["what"], "row": row,
                                       "file_read": e["file"], "file_the_row_names": inv[row]["source_file"]})
    for p in problems:
        fail(f"figure_values.json: {p['figure']} {p['panel']}: {p['what']}: {p['problem']}")
    return {"entries": len(entries), "read_again_from_a_file": n_found, "equal": n_equal,
            "with_a_format": n_format, "as_drawn_formed_again": n_format_ok,
            "regenerated_when_drawn_no_file_holds_them": not_in_a_file,
            "scalar_entries_with_a_row_read_from_a_file_the_row_does_not_name": row_file_other,
            "per_figure": per_fig, "problems": problems,
            "pass": not problems and n_found == n_equal and n_format == n_format_ok}


# ------------------------------------------------------------------------------- 4. the comparison images
def _font(size):
    return ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", size)


def compare_images():
    made = []
    height = 1000
    for i, stem in enumerate(MAIN, start=1):
        old = Image.open(SUBMITTED / f"{stem}.tif").convert("RGB")
        new = Image.open(OUT / f"{stem}.tif").convert("RGB")
        tiles = []
        for img, label in ((old, f"submitted Fig {i} ({old.size[0]} x {old.size[1]} px at 300 dpi)"),
                           (new, f"revised Fig {i} ({new.size[0]} x {new.size[1]} px at 600 dpi)")):
            # both at the same number of pixels per printed inch, so that the two are compared at printed size
            dpi = float(img.info.get("dpi", (300, 300))[0])
            scale = 150.0 / dpi
            im = img.resize((max(1, round(img.size[0] * scale)), max(1, round(img.size[1] * scale))), Image.LANCZOS)
            tile = Image.new("RGB", (im.size[0] + 20, im.size[1] + 50), "white")
            tile.paste(im, (10, 40))
            ImageDraw.Draw(tile).text((10, 10), label, fill=(60, 60, 60), font=_font(20))
            tiles.append(tile)
        W = sum(t.size[0] for t in tiles) + 20
        H = max(t.size[1] for t in tiles)
        sheet = Image.new("RGB", (W, H), "white")
        x = 0
        for t in tiles:
            sheet.paste(t, (x, 0))
            x += t.size[0] + 20
        path = OUT / f"compare_{stem}.png"
        sheet.save(path)
        made.append({"file": rc.rel(path), "pixels": list(sheet.size), "scale": "150 pixels per printed inch, both"})
    # contact sheet: the five revised figures at 75 pixels per printed inch
    ims = []
    for i, stem in enumerate(MAIN, start=1):
        img = Image.open(OUT / f"{stem}.tif").convert("RGB")
        scale = 75.0 / float(img.info["dpi"][0])
        ims.append((f"Fig {i}", img.resize((round(img.size[0] * scale), round(img.size[1] * scale)), Image.LANCZOS)))
    col_w = max(im.size[0] for _, im in ims) + 30
    left = ims[:3]
    right = ims[3:]
    h_left = sum(im.size[1] + 50 for _, im in left)
    h_right = sum(im.size[1] + 50 for _, im in right)
    sheet = Image.new("RGB", (2 * col_w + 10, max(h_left, h_right) + 20), "white")
    d = ImageDraw.Draw(sheet)
    for col, group in ((0, left), (1, right)):
        y = 10
        for label, im in group:
            d.text((col * col_w + 15, y), label, fill=(60, 60, 60), font=_font(22))
            sheet.paste(im, (col * col_w + 15, y + 32))
            y += im.size[1] + 50
    path = OUT / "contact_sheet.png"
    sheet.save(path)
    made.append({"file": rc.rel(path), "pixels": list(sheet.size), "scale": "75 pixels per printed inch"})
    return made


# ------------------------------------------------------------------------------------- 5. the axis labels
def check_axis_labels():
    """Every axis label of the ten figures starts with a capital letter (second pass of brief 9)."""
    audit = json.load(open(OUT / "text_audit.json"))
    per_fig, lower, symbols, numbers, n = {}, [], [], [], 0
    for stem in MAIN + SUPP:
        labels = audit[stem].get("axis_labels")
        if labels is None:
            fail(f"{stem}: no axis labels recorded in text_audit.json; build the figure again")
            continue
        low = [l["label"] for l in labels if not l["starts_with_a_capital"] and not l["starts_with_a_symbol"]
               and not l["starts_with_a_number"]]
        sym = [l["label"] for l in labels if l["starts_with_a_symbol"]]
        num = [l["label"] for l in labels if l["starts_with_a_number"]]
        per_fig[stem] = {"axis_labels": len(labels),
                         "start_with_a_capital": sum(1 for l in labels if l["starts_with_a_capital"]),
                         "start_with_a_symbol": sym, "start_with_a_number": num,
                         "start_with_a_lower_case_letter": low,
                         "labels": [l["label"] for l in labels]}
        n += len(labels)
        lower += [[stem, l] for l in low]
        symbols += [[stem, l] for l in sym]
        numbers += [[stem, l] for l in num]
        for l in low:
            fail(f"{stem}: the axis label {l!r} does not start with a capital letter")
    return {"axis_labels": n, "start_with_a_capital": n - len(lower) - len(symbols) - len(numbers),
            "start_with_a_lower_case_letter": lower, "start_with_a_symbol": symbols, "start_with_a_number": numbers,
            "per_figure": per_fig, "pass": not lower}


def main():
    report = {"what": "Checks of engineer brief 9 on the revised figures",
              "script": "docs/submission/plosone/revision/figures/src/check_figures.py"}
    report["1_tiff"] = check_tiffs()
    report["2_text"] = check_text()
    report["3_values"] = check_values()
    report["4_images"] = compare_images()
    report["5_axis_labels"] = check_axis_labels()
    for stem in SUPP:
        p = OUT / f"{stem}.pdf"
        report.setdefault("supporting_pdfs", {})[stem] = {"bytes": p.stat().st_size,
                                                          "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
    report["failures"] = FAILS
    report["all_pass"] = not FAILS
    (OUT / "check_report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n")
    print("\nfigure   inches           pixels        dpi  MB     text pt (objects)  text pt (PDF)  format")
    for stem in MAIN:
        t, x = report["1_tiff"][stem], report["2_text"][stem]
        print(f"{stem:8s} {t['width_in']:.3f} x {t['height_in']:.3f}  {t['pixels'][0]} x {t['pixels'][1]}  "
              f"{int(t['dpi'][0])}  {t['megabytes']:.2f}   {x['smallest_pt_text_objects']:g} to "
              f"{x['largest_pt_text_objects']:g}            {x['pdf']['smallest_pt']:g} to {x['pdf']['largest_pt']:g}"
              f"       {'pass' if t['pass'] and x['pass'] else 'FAIL'}")
    for stem in SUPP:
        x = report["2_text"][stem]
        print(f"{stem:8s} {x['pdf']['page_in'][0]:.3f} x {x['pdf']['page_in'][1]:.3f}  text "
              f"{x['smallest_pt_text_objects']:g} to {x['largest_pt_text_objects']:g} pt (objects), "
              f"{x['pdf']['smallest_pt']:g} to {x['pdf']['largest_pt']:g} pt (PDF); fonts "
              f"{sorted({f['name'] for f in x['pdf']['fonts_embedded']})}  {'pass' if x['pass'] else 'FAIL'}")
    v = report["3_values"]
    print(f"figure_values.json: {v['entries']} entries; {v['read_again_from_a_file']} read again from a file, "
          f"{v['equal']} equal; {v['as_drawn_formed_again']} of {v['with_a_format']} drawn texts formed again; "
          f"{len(v['regenerated_when_drawn_no_file_holds_them'])} arrays regenerated when drawn; "
          f"{len(v['problems'])} problems")
    a = report["5_axis_labels"]
    print(f"axis labels: {a['axis_labels']}; {a['start_with_a_capital']} start with a capital; start with a lower-case "
          f"letter: {a['start_with_a_lower_case_letter']}; with a symbol: {a['start_with_a_symbol']}; with a number: "
          f"{a['start_with_a_number']}")
    print(f"images: {len(report['4_images'])} written; failures: {len(FAILS)}")
    sys.exit(0 if not FAILS else 1)


if __name__ == "__main__":
    main()
