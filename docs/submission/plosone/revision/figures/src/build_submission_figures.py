#!/usr/bin/env python3
"""build_submission_figures.py -- copy for the revised figures (engineer brief 9). It builds S1 Fig to S5 Fig.

Source:  scripts/build_submission_figures.py
Copied from: commit 8bb6415 (the source was last changed in 137ca65, 2026-08-21; sha256 2b307bce5049...)
The source is not edited and still writes figures/submission/supplementary/figS1 to figS3.

Usage (repository root):
    .venv/bin/python -I -B docs/submission/plosone/revision/figures/src/build_submission_figures.py [S1 S2 S3 S4 S5]
Writes out/S1_Fig.pdf to out/S5_Fig.pdf with a .png preview of each, the entries of the figures built in
figure_values.json, and out/text_audit.json.

Changes made in this copy
  1. The source assembled finished panel files with PyMuPDF: for S2 Fig it scaled panel PNGs and a panel PDF onto
     a page and added the letters as separate text, and for S1 Fig it placed two finished PDFs, one of them scaled
     to 81%, after redacting its old letters. That left text between 4 and 7 points on the page. Here every
     panel is drawn on the page at the size it is printed, by the copied producing function:
       S1 Fig A, B   generate_phase1_figures.figs1a_indep_pca_null, figs1b_ranking_scatter   (copies in this folder)
       S1 Fig C-F    polish_figS7 (the four panels of the simulation figure)
       S2 Fig A, B   generate_phase3_figures.figs3_pca_sensitivity
       S2 Fig C, D   generate_phase3_figures.figs7_smartseq2
       S2 Fig E      negative_control_figure
       S2 Fig F      56_add_figs2_panel_f
       S3 Fig A, B   composite_figS3
       S4 Fig        49_build_figS7_matched_scale (the source did not build S4 Fig)
       S5 Fig A, B   markernull (the source did not build S5 Fig)
     The three stages of S2 Fig (panel E's PDF, the A to E page, the appended panel F) are one page drawn at once,
     so the order in which they must be run no longer exists.
  2. Text is Arial at 8 points or more on every page; panel letters are bold 12 point. A page is at most 7.5 in
     wide; S2 Fig is taller than a journal page, which the brief allows for supporting figures.
  3. The changes of content are those of the brief and are listed in the header of each copied producing module:
     S1 Fig A (value and p from the file of T05), S2 Fig F (values, p and marks from the files of T19 to T24 and
     T90), S3 Fig B (the file of T59), S4 Fig (exact p of T16 and T17), S5 Fig A (both sweeps at K = 1 to 20).
  4. The VERIFICATION block of the source, which looked for panel letters in the assembled PDFs, is replaced by
     the text audit of revfig_common and by check_figures.py.

Second pass of brief 9 (2026-11-22; PLAN.md, "Brief 9, amendment 1")
  5. S2 Fig: the key of the lineages that colour the points of panels C and D stands under the two panels (its
     handles come from generate_phase3_figures.figs7_smartseq2), and the page is 0.25 in taller to hold it. The
     other changes of the second pass are in the copied modules and are listed in their headers: S1 Fig D and E
     (polish_figS7), S2 Fig C and D (generate_phase3_figures), S2 Fig F (56_add_figs2_panel_f), S3 Fig A and B
     (composite_figS3), and the axis labels of S4 Fig and S5 Fig (49_build_figS7_matched_scale, markernull).
"""
import importlib.util
import sys
from pathlib import Path

sys.dont_write_bytecode = True
SRC = Path(__file__).resolve().parent
sys.path.insert(0, str(SRC))

import matplotlib.pyplot as plt

import revfig_common as rc
from revfig_common import FULL_WIDTH_IN, panel_letter

rc.apply_style()
AUDIT = {}
REPORTS = {}


def load(filename, name):
    """A copied module whose file name starts with a digit cannot be imported by name."""
    spec = importlib.util.spec_from_file_location(name, SRC / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def axes_in(fig, left, bottom, width, height):
    w, h = fig.get_size_inches()
    return fig.add_axes([left / w, bottom / h, width / w, height / h])


# ---------- S1 Fig: pipeline validation (independent PCA; simulation study) ----------
def build_s1():
    import generate_phase1_figures as g1
    import polish_figS7 as sim
    W, H = FULL_WIDTH_IN, 8.90
    fig = plt.figure(figsize=(W, H))
    pw, ph = 2.85, 2.15
    lefts, bottoms = [0.66, 4.46], [6.30, 3.40, 0.50]
    panels = [("A", g1.figs1a_indep_pca_null), ("B", g1.figs1b_ranking_scatter), ("C", sim.panel_power),
              ("D", sim.panel_recovery), ("E", sim.panel_stability), ("F", sim.panel_null_calibration)]
    for i, (letter, fn) in enumerate(panels):
        if letter == "B":        # a square, left of centre: its labels stand in a column to its right
            ax = axes_in(fig, 4.30, bottoms[0], ph, ph)
        else:
            ax = axes_in(fig, lefts[i % 2], bottoms[i // 2], pw, ph)
        fn(ax)
        panel_letter(ax, letter, dx_pt=-44, dy_pt=16)
    rc.save_supporting_figure(fig, "S1_Fig", audit_json=AUDIT)
    plt.close(fig)


# ---------- S2 Fig: parameter, protocol and negative-control sensitivity ----------
def build_s2():
    import generate_phase3_figures as g3
    import negative_control_figure as ncf
    pf = load("56_add_figs2_panel_f.py", "add_figs2_panel_f")
    W, H = FULL_WIDTH_IN, 16.80
    fig = plt.figure(figsize=(W, H))
    # A, B: PCA sensitivity
    axA = axes_in(fig, 0.66, 14.70, 2.85, 1.75)
    axB = axes_in(fig, 4.46, 14.70, 2.85, 1.75)
    g3.figs3_pca_sensitivity(axA, axB)
    panel_letter(axA, "A", dx_pt=-44, dy_pt=8)
    panel_letter(axB, "B", dx_pt=-44, dy_pt=8)
    # C, D: protocol sensitivity
    axC = axes_in(fig, 0.66, 11.45, 2.85, 2.45)
    axD = axes_in(fig, 4.46, 11.45, 2.85, 2.45)
    _, _, lineage_handles = g3.figs7_smartseq2(axC, axD)
    # second pass of brief 9: the key of the lineages that colour the points of C and D, under the two panels
    leg = fig.legend(handles=lineage_handles, title="Lineage", loc="center", bbox_to_anchor=(0.5, 10.80 / H),
                     ncol=len(lineage_handles), fontsize=rc.FS_TEXT, frameon=False, handlelength=1.0,
                     handletextpad=0.3, columnspacing=1.6, borderaxespad=0.0)
    leg.get_title().set_fontsize(rc.FS_TEXT)
    panel_letter(axC, "C", dx_pt=-44, dy_pt=8)
    panel_letter(axD, "D", dx_pt=-44, dy_pt=8)
    # E: within-species negative controls
    axE = axes_in(fig, 1.05, 7.35, 5.60, 2.85)
    ncf.draw(axE)
    panel_letter(axE, "E", dx_pt=-72, dy_pt=14)
    # F: the replications, one small panel each, and the paired within-human diagnostic
    mw, mh = 1.78, 1.32
    mlefts, mrows = [0.66, 3.14, 5.60], [4.55, 2.50]
    axes = [axes_in(fig, mlefts[c], mrows[r], mw, mh) for r in range(2) for c in range(3)]
    ax_diag = axes_in(fig, mlefts[2], 0.45, mw, mh)
    leg_ax = axes_in(fig, 0.95, 6.28, 6.3, 0.16)
    REPORTS["S2 Fig F, panels without a histogram"] = pf.draw(fig, axes, ax_diag, leg_ax)
    panel_letter(axes[0], "F", dx_pt=-44, dy_pt=30)
    rc.save_supporting_figure(fig, "S2_Fig", audit_json=AUDIT)
    plt.close(fig)


# ---------- S3 Fig: bootstrap stability of the per-type rankings ----------
def build_s3():
    import composite_figS3 as s3
    W, H = FULL_WIDTH_IN, 7.55
    fig = plt.figure(figsize=(W, H))
    axA = axes_in(fig, 2.12, 1.52, 1.72, 5.40)
    s3.generate_panel_c(axA)
    panel_letter(axA, "A", dx_pt=-150, dy_pt=22)
    axB = axes_in(fig, 4.56, 2.42, 2.80, 4.50)
    s3.generate_panel_d(axB)
    panel_letter(axB, "B", dx_pt=-40, dy_pt=22)
    rc.save_supporting_figure(fig, "S3_Fig", audit_json=AUDIT)
    plt.close(fig)


# ---------- S4 Fig: matched-scale six-type control ----------
def build_s4():
    s4 = load("49_build_figS7_matched_scale.py", "build_figS7_matched_scale")
    fig = plt.figure(figsize=(5.2, 4.3))
    ax = axes_in(fig, 0.62, 0.62, 4.45, 3.55)
    s4.draw(ax)
    rc.save_supporting_figure(fig, "S4_Fig", audit_json=AUDIT)
    plt.close(fig)


# ---------- S5 Fig: marker-similarity-stratified null ----------
def build_s5():
    import markernull as s5
    W, H = FULL_WIDTH_IN, 4.30
    fig = plt.figure(figsize=(W, H))
    axA = axes_in(fig, 0.62, 1.30, 3.78, 2.45)
    REPORTS["S5 Fig A, K = 15 against T67 and T70"] = s5.panel_a(axA)
    panel_letter(axA, "A", dx_pt=-42, dy_pt=20)
    axB = axes_in(fig, 5.02, 1.30, 2.30, 2.45)
    s5.panel_b(axB)
    panel_letter(axB, "B", dx_pt=-40, dy_pt=20)
    rc.save_supporting_figure(fig, "S5_Fig", audit_json=AUDIT)
    plt.close(fig)


BUILDERS = {"S1": ("S1 Fig", build_s1), "S2": ("S2 Fig", build_s2), "S3": ("S3 Fig", build_s3),
            "S4": ("S4 Fig", build_s4), "S5": ("S5 Fig", build_s5)}


def main(argv):
    import json
    which = [a for a in argv if a in BUILDERS] or sorted(BUILDERS)
    built = []
    for k in which:
        name, fn = BUILDERS[k]
        fn()
        built.append(name)
    n = rc.write_values(built)
    rc.write_audit(AUDIT)
    if REPORTS:
        path = rc.OUT / "build_reports.json"
        old = json.load(open(path)) if path.exists() else {}
        old.update(REPORTS)
        path.write_text(json.dumps(old, indent=1) + "\n")
        for k, v in REPORTS.items():
            print(k, json.dumps(v))
    print(f"figure_values.json: {n} entries; built {', '.join(built)}")


if __name__ == "__main__":
    main(sys.argv[1:])
