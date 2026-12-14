#!/usr/bin/env python3
"""Brief 10B, Steps 8.3 and 8.4: the upload set checked.

Reads the folder docs/submission/plosone/upload/ (not tracked), docs/submission/plosone/upload_map.csv,
docs/submission/plosone/upload_manifest.csv, the promoted manuscript and supporting texts, and the text of
docs/submission/plosone/figures/build_submission_tiffs.py, which is read and not run. Runs
docs/submission/plosone/build_upload_set.py --check, which copies nothing. Writes
brief10b_step8_upload_check.txt beside this file.

Step 8.3. For each main figure: pixels, resolution, color mode, compression and bytes, read from the tags of
the TIFF file of the upload folder, beside the journal's limits as the header of build_submission_tiffs.py
states them, and beside the limits of width and height that the same script holds as constants.

Step 8.4. Every item that the promoted manuscript cites (Fig 1 to 5, S1 to S5 Fig, S1 to S18 Table, S1 and
S2 Text) has exactly one file in the set, and the set holds no other file apart from the two DOCX.

Exit status 1 if a figure is outside a limit, if a cited item has no file or more than one, if the folder
holds another file, or if the folder is not the set of the manifest.
"""
import ast
import csv
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).with_name("brief10b_step8_upload_check.txt")
PLOS = "docs/submission/plosone/"
UPLOAD = ROOT / PLOS / "upload"
TIFF_SCRIPT = PLOS + "figures/build_submission_tiffs.py"
TEXTS = {"manuscript": PLOS + "manuscript_combined.txt", "S1 Text": PLOS + "S1_Text.txt", "S2 Text": PLOS + "S2_Text.txt"}
DOCX = ("CellWarp_PLOSONE_manuscript.docx", "CellWarp_PLOSONE_manuscript_tracked_changes.docx")
COMPRESSION = {1: "none", 5: "LZW", 7: "JPEG", 8: "Deflate", 32773: "PackBits"}
PHOTOMETRIC = {0: "white is zero", 1: "black is zero", 2: "RGB", 3: "palette", 5: "CMYK"}
LIMITS_SENTENCE = ("PLOS accepts TIFF or EPS only, at 300 to 600 ppi, RGB (8 bit/channel) or grayscale, "
                   "under 10 MB, and requires the file name to match the in-text citation, so a citation of "
                   "Fig 1 needs a file named Fig1.tif.")


def number(node):
    """The value of a constant of the script that is a number or a product of numbers."""
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
        return number(node.left) * number(node.right)
    raise ValueError(ast.dump(node))


def cited(text):
    """The items that a text cites, by name: supporting items as 'S1 Table', main figures as 'Fig 1'."""
    items = set(re.findall(r"\bS\d+ (?:Fig|Table|Text)\b", text))
    items |= {"Fig " + n for n in re.findall(r"(?<![S\d] )(?<!S\d )(?<!S\d\d )\bFig (\d+)", text)}
    odd = sorted(set(re.findall(r"\bS\d+[^ ,.;)\]]* (?:Figs|Tables|Texts|File|Files|Data|Dataset|Appendix)\b", text))
                 | set(re.findall(r"\bFigs \d+[^.;]{0,20}", text)))
    return items, odd


def order(item):
    kind = ["Fig", "S Fig", "S Table", "S Text"].index("S " + item.split()[-1] if item.startswith("S") else "Fig")
    return kind, int(re.search(r"\d+", item).group())


def file_stem(item):
    return item.replace(" ", "") if item.startswith("Fig ") else item.replace(" ", "_")


def main():
    if not UPLOAD.is_dir():
        sys.exit("the upload folder is not there")
    out = ["Brief 10B, Steps 8.3 and 8.4: the upload set", ""]
    ok = True

    # ---- the folder against the manifest -----------------------------------------------------------------
    names = sorted(p.name for p in UPLOAD.iterdir() if not p.name.startswith("."))
    hidden = sorted(p.name for p in UPLOAD.iterdir() if p.name.startswith("."))
    manifest = list(csv.DictReader(open(ROOT / PLOS / "upload_manifest.csv", newline="", encoding="utf-8")))
    upload_map = list(csv.DictReader(open(ROOT / PLOS / "upload_map.csv", newline="", encoding="utf-8")))
    done = subprocess.run([sys.executable, "-I", "-B", str(ROOT / PLOS / "build_upload_set.py"), "--check"],
                          capture_output=True, text=True)
    last = (done.stdout.strip().splitlines() or [done.stderr.strip()])[0]
    ok &= done.returncode == 0
    out += [f"folder: {PLOS}upload/ (not tracked): {len(names)} files"
            + (f"; {len(hidden)} more whose name begins with a dot, not counted" if hidden else ""),
            f"map: {PLOS}upload_map.csv, {len(upload_map)} rows; manifest: {PLOS}upload_manifest.csv, "
            f"{len(manifest)} rows, {sum(int(m['bytes']) for m in manifest):,} bytes in all",
            f"{PLOS}build_upload_set.py --check: exit status {done.returncode}; {last}",
            ""]

    # ---- Step 8.3 ----------------------------------------------------------------------------------------
    script_text = (ROOT / TIFF_SCRIPT).read_text(encoding="utf-8")
    header = " ".join(ast.get_docstring(ast.parse(script_text)).split())
    stated = LIMITS_SENTENCE in header
    ok &= stated
    constants = {}
    for node in ast.parse(script_text).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") in (
                "DPI", "PLOS_MIN_WIDTH_PX", "PLOS_MAX_WIDTH_PX", "PLOS_MAX_HEIGHT_PX", "PLOS_MAX_BYTES"):
            constants[node.targets[0].id] = number(node.value)
    dpi = constants["DPI"]
    wide = (constants["PLOS_MIN_WIDTH_PX"] / dpi, constants["PLOS_MAX_WIDTH_PX"] / dpi)
    high = constants["PLOS_MAX_HEIGHT_PX"] / dpi
    out += ["Step 8.3: the five main figures of the upload folder, from the tags of each TIFF file",
            f"    the limits as the header of {TIFF_SCRIPT} states them (the sentence is in the header: "
            f"{'yes' if stated else 'NO'}; the script was read, not run):",
            f"    \"{LIMITS_SENTENCE}\"",
            f"    constants of the same script, for the size: {constants['PLOS_MIN_WIDTH_PX']} to "
            f"{constants['PLOS_MAX_WIDTH_PX']} pixels wide and at most {constants['PLOS_MAX_HEIGHT_PX']} high at "
            f"{dpi} ppi, which is {wide[0]:.2f} to {wide[1]:.2f} in wide and at most {high:.2f} in high; "
            f"at most {constants['PLOS_MAX_BYTES']:,} bytes",
            "    figure | file | format | pixels | resolution, ppi | size, in | color mode | compression | "
            "images in the file | bytes | TIFF | 300 to 600 ppi | RGB, 8 bit a channel | under 10 MB | "
            "width and height within the constants"]
    for n in range(1, 6):
        name = f"Fig{n}.tif"
        path = UPLOAD / name
        with Image.open(path) as image:
            tags = image.tag_v2
            fmt, (w, h), mode, frames = image.format, image.size, image.mode, getattr(image, "n_frames", 1)
            xres, yres, unit = float(tags.get(282)), float(tags.get(283)), tags.get(296)
            bits, samples = tuple(tags.get(258)), tags.get(277)
            compression, photometric = tags.get(259), tags.get(262)
        size = path.stat().st_size
        ppi = xres if unit == 2 else xres * 2.54 if unit == 3 else float("nan")
        w_in, h_in = w / ppi, h / ppi
        is_tiff = fmt == "TIFF"
        in_ppi = unit in (2, 3) and xres == yres and 300 <= ppi <= 600
        is_rgb = mode == "RGB" and photometric == 2 and bits == (8, 8, 8) and samples == 3
        under = size < 10 * 1000 * 1000 and size < constants["PLOS_MAX_BYTES"]
        in_size = wide[0] <= w_in <= wide[1] and h_in <= high
        ok &= is_tiff and in_ppi and is_rgb and under and in_size and frames == 1
        out.append(f"    Fig {n} | {name} | {fmt} | {w} x {h} | {ppi:g} | {w_in:.2f} x {h_in:.2f} | "
                   f"{PHOTOMETRIC.get(photometric, photometric)}, {samples} channels of {bits[0]} bit | "
                   f"{COMPRESSION.get(compression, compression)} | {frames} | {size:,} | "
                   + " | ".join("yes" if x else "NO" for x in (is_tiff, in_ppi, is_rgb, under, in_size)))
    out += ["    Under 10 MB is held against 10,000,000 bytes and against the constant of the script, the smaller "
            "and the larger reading of 10 MB.", ""]

    # ---- Step 8.4 ----------------------------------------------------------------------------------------
    main_items, odd = cited((ROOT / TEXTS["manuscript"]).read_text(encoding="utf-8"))
    set_files = [n for n in names if n not in DOCX]
    by_stem = {}
    for n in set_files:
        by_stem.setdefault(Path(n).stem, []).append(n)
    listed = sorted(main_items, key=order)
    expected = ([f"Fig {n}" for n in range(1, 6)] + [f"S{n} Fig" for n in range(1, 6)]
                + [f"S{n} Table" for n in range(1, 19)] + [f"S{n} Text" for n in range(1, 3)])
    exactly_one = [i for i in listed if len(by_stem.get(file_stem(i), [])) == 1]
    not_one = [i for i in listed if len(by_stem.get(file_stem(i), [])) != 1]
    uncited = sorted(n for n in set_files if Path(n).stem not in {file_stem(i) for i in listed})
    docx_there = [n for n in DOCX if n in names]
    map_items = [r["item"] for r in upload_map]
    ok &= listed == expected and not not_one and not uncited and len(docx_there) == 2 and not odd
    ok &= sorted(map_items, key=order) == expected
    out += ["Step 8.4: the items that the promoted manuscript cites, against the files of the set",
            f"    {TEXTS['manuscript']} cites {len(listed)} items: "
            f"{sum(1 for i in listed if i.startswith('Fig '))} main figures, "
            f"{sum(1 for i in listed if i.endswith(' Fig') and i.startswith('S'))} supporting figures, "
            f"{sum(1 for i in listed if i.endswith(' Table'))} supporting tables, "
            f"{sum(1 for i in listed if i.endswith(' Text'))} supporting texts",
            f"    they are Fig 1 to 5, S1 to S5 Fig, S1 to S18 Table and S1 and S2 Text, no more and no fewer: "
            f"{'yes' if listed == expected else 'NO'}",
            f"    citations in a form that the search does not resolve (a plural, a range): {len(odd)}" + (f" {odd}" if odd else ""),
            f"    cited items with exactly one file in the set: {len(exactly_one)} of {len(listed)}"
            + (f"; without one, or with more than one: {not_one}" if not_one else ""),
            f"    files of the set: {len(set_files)}, apart from the two DOCX, which are both there: "
            f"{'yes' if len(docx_there) == 2 else 'NO'}; files that belong to no cited item: {len(uncited)}"
            + (f" {uncited}" if uncited else ""),
            "    item | file"]
    out += [f"    {i} | {', '.join(by_stem.get(file_stem(i), ['(none)']))}" for i in listed]
    for label in ("S1 Text", "S2 Text"):
        items, _ = cited((ROOT / TEXTS[label]).read_text(encoding="utf-8"))
        missing = sorted((i for i in items if len(by_stem.get(file_stem(i), [])) != 1), key=order)
        ok &= not missing
        out.append(f"    {label} cites {len(items)} of these items; each has its file in the set: "
                   f"{'yes' if not missing else 'NO ' + str(missing)}")
    out += ["    Table 1 is a table of the main text and is part of the two DOCX files; it has no file of its own.",
            "    The cover letter and the response to the reviewers are written outside the repository and are "
            "not part of the set.", ""]

    OUT.write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
