#!/usr/bin/env python3
"""build_main_figures.py -- copy for the revised figures (engineer brief 9).

Source:  docs/submission/plosone/figures/build_main_figures.py
Copied from: commit 8bb6415 (the source was last changed in 458a9ca, 2026-08-13; sha256 f51c6070bbe1...)
The source is not edited and still writes the five submitted composites beside itself.

Usage (repository root):
    .venv/bin/python -I -B docs/submission/plosone/revision/figures/src/build_main_figures.py [1 2 3 4 5]
Writes out/FigN.tif (RGB, LZW, 600 dpi), out/FigN.pdf (fonts embedded as TrueType), out/FigN.png (150 dpi),
the entries of the figures built in figure_values.json, and out/text_audit.json.

Changes made in this copy
  1. Every panel is drawn into the composite at the size it is printed, by the copied producing function, from
     the data that function reads. place(), which pasted a pre-rendered panel PNG and scaled it, is gone, and with
     it the gridspec and the hand-set positions that existed to fit pasted images. Axes are placed in inches.
       Fig 1A  generate_phase2_figures.fig1a_pipeline_schematic     (copy in this folder)
       Fig 1B  generate_phase1_figures.fig1b_null_distribution      (copy)
       Fig 1C  generate_phase1_figures.fig1c_lineage_stratified     (copy)
       Fig 1D  fig1d_mouse_lemur() below (the block of the source, made a function)
       Fig 2A  generate_phase3_figures.fig3a_ellipsoid_heatmap      (copy)
       Fig 2B  generate_phase3_figures.fig3b_pre_post               (copy)
       Fig 2C  build_fig2c_bg.fig2c_bg_replication                  (copy)
       Fig 3   generate_phase1_figures.fig4d_replication_summary    (copy)
       Fig 4   fig4a_forest(), fig4b_precision_vs_shift(), fig4c_recovery() below (the blocks of the source)
       Fig 5   make_figure7.build()                                 (copy); the source copied make_figure7's files
  2. Format of the journal: one page per figure at most 7.5 in wide and 8.75 in high with a white margin of
     2 points; Arial only; every text object between 8 and 12 points; panel letters bold 12 point; TIFF written
     directly from the figure as RGB with LZW at 600 dpi (the source wrote PDF and PNG at 300 dpi, and
     build_submission_tiffs.py rasterised the PDF). The writers are in revfig_common.
  3. No typed values: every value drawn or printed is read through revfig_common, which logs the file and the
     field in figure_values.json.
  4. Fig 1D shows the corrected run (T13): the observed distance, obs/null, p, n and the null median from
     analysis/redteam/revision/rv11_mouse_lemur_rebuild.json, and the histogram of that run's 10,000 null draws
     from rv11_mouse_lemur_null_draws.npy (stored by the repeat of brief 9). The source read the deposited run
     (analysis/mouse_lemur/procrustes_results.json and null_distribution.npy). The divergence time in the title
     still comes from the deposited file, which is the only file that holds it. The null median is marked by a
     dashed line and printed, which the submitted panel did not do (the brief lists it among the panel's values).
  5. Fig 4A: the x axis is labelled "Rank by Procrustes residual" in place of "divergence rank
     (1 = most divergent)" (brief 9).
  6. Fig 4B: the points, rho, its interval, p and n are read from
     analysis/redteam/revision/rv13_precision_vs_shift_corrected.json (T59). The source recomputed rho from
     analysis/cross_reference/master_ranking_table.csv with the uncorrected columns and printed no interval and
     no p. The dashed least-squares line of the source is not drawn: its two coefficients are in no result file.
  7. Fig 4C: at each number of cells and each of the three signal levels the point is the median over the 100
     replicates and a bar shows the interquartile range, both read from
     analysis/redteam/revision/fig4c_simulation_replicates.json (stored by the repeat of brief 9, whose medians
     equal the two deposited files exactly). The three curves are offset sideways by a few percent so that the
     bars do not hide one another. The ceiling line is read from sweep_spread_results.json as in the source;
     its label ("ceiling rho ~ 0.45") is an entry of the key, which stands in the empty lower part of the panel,
     because the bars now fill the place where the source wrote it.
  8. Fig 5 is built here by the copied make_figure7 module instead of being copied as a finished file.
  9. Layout. Fig 2: the heat map (A) is tall enough for 35 names at 8 points, B stands beside it with its key
     under the axes, and C runs across the page under both with its key and the label over the grid under the
     axes. Fig 4B: head room is added above the points for the statistics, because the corrected values put a
     point in the corner where the source printed rho.

Changes of the second pass of brief 9 (2026-11-22; PLAN.md, "Brief 9, amendment 1")
 10. Fig 1D: the label of the observed line reads "Observed" with the value in brackets on the line below, the
     form panels B and C use, and the value is printed to two decimals as there (21.35; it read "observed" over
     21.3). The value is read from the same file and field as before. "Null median" has its capital.
 11. Axis labels start with a capital letter: "Permutations" (Fig 1D); "Cell type (ranked)" (Fig 4A);
     "Within-atlas 95% CI width" and "Cross-atlas mean rank shift" (Fig 4B); "Cells sampled per type" and
     "Recovery rho (true vs estimated)" (Fig 4C). No other wording is changed.
 12. Fig 5: the italic definition of C under the panels is removed (the copy of make_figure7 in this folder).
     Fig 2 and Fig 3 are not changed.
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import matplotlib.pyplot as plt
import numpy as np

import revfig_common as rc
from revfig_common import C_DARKGRAY, FULL_WIDTH_IN, panel_letter

rc.apply_style()
BLUE, ORANGE, RED, GREY = "#4a7fb5", "#e08214", "#c0392b", "#555555"      # the source's palette
ROOT = rc.ROOT
AUDIT = {}


def axes_in(fig, left, bottom, width, height):
    """Axes placed in inches from the lower left corner of the canvas."""
    w, h = fig.get_size_inches()
    return fig.add_axes([left / w, bottom / h, width / w, height / h])


# ---------- FIG 1 : configuration conserved ----------
def fig1d_mouse_lemur(ax, figure="Fig 1", panel="D"):
    """Human against mouse lemur, the corrected run (T13)."""
    F = "analysis/redteam/revision/rv11_mouse_lemur_rebuild.json"
    DEP = "analysis/mouse_lemur/procrustes_results.json"
    null = rc.read_npy(figure, panel, "null draws of the corrected run (histogram, 40 bins)",
                       "analysis/redteam/revision/rv11_mouse_lemur_null_draws.npy", row="T13",
                       note="stored by rv11_mouse_lemur_null_draws.py (brief 9, repeat 1)")
    obs, t_obs = rc.read_json(figure, panel, "observed Procrustes distance (red line and its label)", F,
                              ["corrected", "distance"], "f2", row="T13")
    ratio, t_ratio = rc.read_json(figure, panel, "obs/null", F, ["corrected", "obs_null_ratio"], "f2", row="T13")
    p, _ = rc.read_json(figure, panel, "p of the permutation test", F, ["corrected", "p_value"], "p_floor", row="T13")
    n_perm, _ = rc.read_json(figure, panel, "number of permutations (decides whether the p is printed as a bound)",
                             F, ["corrected", "n_permutations"], None, row="T13")
    n_types, t_n = rc.read_json(figure, panel, "number of matched cell types", F, ["corrected", "n_types"], "int",
                                row="T13")
    med, t_med = rc.read_json(figure, panel, "median of the null (dashed line and its label)", F,
                              ["corrected", "null_median"], "f1", row="T13")
    mya, t_mya = rc.read_json(figure, panel, "divergence time in the title, in million years", DEP,
                              ["divergence_mya"], "int",
                              note="the deposited file; the corrected result file does not hold the divergence time")
    if not rc.is_at_floor(p, n_perm):
        raise SystemExit("STOP: the mouse lemur p is not at its permutation floor")
    if float(np.median(null)) != med or len(null) != n_perm:
        raise SystemExit("STOP: the stored null draws are not those of the corrected result file")

    cnt, _, _ = ax.hist(null, bins=40, color="#9bb8d3", edgecolor="white", linewidth=0.3)
    ax.axvline(obs, color=RED, lw=1.6)
    ax.axvline(med, color=C_DARKGRAY, lw=0.9, ls=(0, (4, 2)))
    # Cap the bars at 62% of the axis and round to a whole tick, so the headroom follows the data.
    ax.set_ylim(0, np.ceil(cnt.max() / 0.62 / 100) * 100)
    ax.annotate(f"Observed\n({t_obs})", xy=(obs, 0.97), xycoords=ax.get_xaxis_transform(), xytext=(4, 0),
                textcoords="offset points", fontsize=rc.FS_TEXT, color=RED, ha="left", va="top")
    ax.annotate(f"Null median\n{t_med}", xy=(med, 0.97), xycoords=ax.get_xaxis_transform(), xytext=(-4, 0),
                textcoords="offset points", fontsize=rc.FS_TEXT, color=C_DARKGRAY, ha="right", va="top")
    rc.stat_lines(ax, 0.16, 0.56, [f"obs/null {t_ratio}", rc.exp_parts(rc.p_floor_exponent(p)), f"n = {t_n}"],
                  ha="left", va="top", color="black")
    ax.set_title(f"Human–mouse lemur (~{t_mya} Mya)")
    ax.set_xlabel("Procrustes distance")
    ax.set_ylabel("Permutations")
    ax.spines[["top", "right"]].set_visible(False)
    return ax


def build_fig1():
    import generate_phase1_figures as g1
    import generate_phase2_figures as g2
    W, H = FULL_WIDTH_IN, 4.60
    fig = plt.figure(figsize=(W, H))
    axA = axes_in(fig, 0.30, 3.12, W - 0.36, 1.30)
    g2.fig1a_pipeline_schematic(axA)
    panel_letter(axA, "A", dx_pt=-20, dy_pt=-2)
    pw, ph, bottom = 1.83, 1.92, 0.47
    lefts = [0.62, 3.10, 5.56]
    axB = axes_in(fig, lefts[0], bottom, pw, ph)
    g1.fig1b_null_distribution(axB)
    panel_letter(axB, "B", dx_pt=-43, dy_pt=8)
    axC = axes_in(fig, lefts[1], bottom, pw, ph)
    g1.fig1c_lineage_stratified(axC)
    panel_letter(axC, "C", dx_pt=-43, dy_pt=8)
    axD = axes_in(fig, lefts[2], bottom, pw, ph)
    fig1d_mouse_lemur(axD)
    panel_letter(axD, "D", dx_pt=-43, dy_pt=8)
    rc.save_main_figure(fig, "Fig1", audit_json=AUDIT)
    plt.close(fig)


# ---------- FIG 2 : two layers + primate replication ----------
def build_fig2():
    import build_fig2c_bg as g2c
    import generate_phase3_figures as g3
    W, H = FULL_WIDTH_IN, 8.16
    fig = plt.figure(figsize=(W, H))
    # A: heat map of the 35 types, one row every 0.118 in, so that the 8-point names do not touch
    axA = axes_in(fig, 2.02, 3.92, 0.96, 4.13)
    caxA = axes_in(fig, 3.10, 4.69, 0.11, 2.60)
    g3.fig3a_ellipsoid_heatmap(axA, caxA)
    panel_letter(axA, "A", dx_pt=-140, dy_pt=2)
    # B: before against after rotation; its key under the axes
    axB = axes_in(fig, 4.56, 4.92, 2.82, 3.13)
    g3.fig3b_pre_post(axB)
    panel_letter(axB, "B", dx_pt=-40, dy_pt=2)
    hB, lB = axB.get_legend_handles_labels()
    order = [lB.index(n) for n in ("Pre-rotation", "Post-rotation", "Label-shuffle null (mean)")]
    axB.legend([hB[i] for i in order], [lB[i] for i in order], loc="upper left", bbox_to_anchor=(0.0, -0.10),
               ncol=1, fontsize=rc.FS_TEXT, frameon=False, handlelength=1.4, labelspacing=0.3, borderaxespad=0.0)
    # C: the three primate pairs, two weightings; key and the label over the grid under the axes
    axC1 = axes_in(fig, 0.62, 1.00, 3.30, 2.05)
    axC2 = axes_in(fig, 4.08, 1.00, 3.30, 2.05)
    handles, label = g2c.fig2c_bg_replication([axC1, axC2])
    panel_letter(axC1, "C", dx_pt=-40, dy_pt=8)
    leg = fig.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.62 / W, 0.10 / H), ncol=3,
                     fontsize=rc.FS_TEXT, frameon=False, handlelength=1.2, columnspacing=1.6, handletextpad=0.5,
                     borderaxespad=0.0)
    if label is not None:
        rc.stat_lines(axC2, 1.0, 0.0, [label], ha="right", va="bottom", dy_pt=-58.0, color="#333333")
    rc.save_main_figure(fig, "Fig2", audit_json=AUDIT)
    plt.close(fig)


# ---------- FIG 3 : configuration robust ----------
def build_fig3():
    import generate_phase1_figures as g1
    W, H = FULL_WIDTH_IN, 3.75
    fig = plt.figure(figsize=(W, H))
    ax = axes_in(fig, 0.62, 0.92, W - 0.70, 2.42)
    g1.fig4d_replication_summary(ax)
    rc.save_main_figure(fig, "Fig3", audit_json=AUDIT)
    plt.close(fig)


# ---------- FIG 4 : per-type not resolvable (all three panels drawn here) ----------
def fig4a_forest(ax, figure="Fig 4", panel="A"):
    """Bootstrap CI per type, sorted by the rank of the Procrustes residual."""
    F = "analysis/bootstrap_rankings/bootstrap_summary.csv"
    bs2 = rc.load_csv(F).sort_values("original_rank")
    rc.read_csv_column(figure, panel, "rank of each type by Procrustes residual (dots)", F, "original_rank")
    rc.read_csv_column(figure, panel, "lower end of each type's bootstrap 95% interval of the rank (bars)", F, "ci_lower")
    rc.read_csv_column(figure, panel, "upper end of each type's bootstrap 95% interval of the rank (bars)", F, "ci_upper")
    y = np.arange(len(bs2))
    ax.hlines(y, bs2["ci_lower"], bs2["ci_upper"], color=BLUE, lw=1.5)
    ax.plot(bs2["original_rank"], y, "o", ms=2.8, color="#26456e")
    ax.set_ylim(-1, len(bs2))
    ax.invert_yaxis()
    ax.set_xlabel("Rank by Procrustes residual")
    ax.set_ylabel("Cell type (ranked)")
    # Both claims are derived from the file rather than restated. The second is a universal, so it is computed
    # as a predicate over the category column: if any type were not classified STABLE the annotation would
    # report the count instead. "Stable" is the classification bootstrap_ranking_analysis writes.
    med, t_med = rc.read_csv_column(figure, panel, "median width of the bootstrap 95% intervals", F, "ci_width",
                                    op="median", fmt="g")
    total, t_total = rc.read_csv_column(figure, panel, "number of cell types", F, "cell_type", op="count", fmt="int")
    stable, t_stable = rc.read_csv_count_prefix(figure, panel, "number of types whose category is STABLE_*", F,
                                                "category", "STABLE")
    stability = f"all {t_total} types stable" if stable == total else f"{t_stable} of {t_total} types stable"
    ax.text(0.98, 0.98, f"median 95% CI width\n= {t_med} ranks\n{stability}", transform=ax.transAxes, ha="right",
            va="top", fontsize=rc.FS_TEXT, linespacing=1.2)
    ax.set_yticks([])
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("Within-atlas precision")
    return ax


def fig4b_precision_vs_shift(ax, figure="Fig 4", panel="B"):
    """Within-atlas precision against cross-atlas rank shift, with the corrected columns (T59)."""
    F = "analysis/redteam/revision/rv13_precision_vs_shift_corrected.json"
    types, x = rc.read_json_table(figure, panel, "bootstrap CI width of each included type (x of the points)", F,
                                  ["per_type_mean_rank_shift"], "bootstrap_CI_width", where={"included": True},
                                  row="T59")
    types2, yv = rc.read_json_table(figure, panel, "mean cross-atlas rank shift of each included type, corrected "
                                    "columns (y of the points)", F, ["per_type_mean_rank_shift"],
                                    "mean_rank_shift_rv13", where={"included": True}, row="T59")
    rho, t_rho = rc.read_json(figure, panel, "Spearman rho", F, ["rv13", "rho"], "minus2", row="T59")
    lo, t_lo = rc.read_json(figure, panel, "lower end of the 95% interval of rho (Fisher)", F,
                            ["rv13", "fisher_ci95", 0], "signed2", row="T59")
    hi, t_hi = rc.read_json(figure, panel, "upper end of the 95% interval of rho (Fisher)", F,
                            ["rv13", "fisher_ci95", 1], "signed2", row="T59")
    p, t_p = rc.read_json(figure, panel, "p of rho (two-sided)", F, ["rv13", "p"], "p3f", row="T59")
    n, t_n = rc.read_json(figure, panel, "number of cell types", F, ["rv13", "n"], "int", row="T59")
    stored_types = rc.resolve(rc.load_json(F), ["rv13", "types"])
    if types != types2 or len(types) != n or sorted(types) != sorted(stored_types):
        raise SystemExit("STOP: the included types of the per-type table are not the types of rv13")
    ax.scatter(x, yv, s=20, color=ORANGE, edgecolor="white", linewidth=0.4, zorder=3)
    # The corrected values put a point in the upper right corner, where the source printed rho. Head room is
    # added above the largest shift and the statistics go there, clear of every point.
    span = float(yv.max() - yv.min())
    ax.set_ylim(float(yv.min()) - 0.07 * span, float(yv.max()) + 0.42 * span)
    ax.text(0.98, 0.985, f"Spearman \u03c1 = {t_rho}\n95% CI [{t_lo}, {t_hi}]\n{t_p}, n = {t_n}",
            transform=ax.transAxes, ha="right", va="top", fontsize=rc.FS_TEXT, linespacing=1.2)
    ax.set_xlabel("Within-atlas 95% CI width")
    ax.set_ylabel("Cross-atlas mean rank shift")
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("Precision vs reproducibility")
    return ax


def fig4c_recovery(ax, figure="Fig 4", panel="C"):
    """Recovery of the planted ranking against cells per type: median and interquartile range of 100 replicates."""
    F = "analysis/redteam/revision/fig4c_simulation_replicates.json"
    SW = "analysis/simulation_study/sweep_spread_results.json"
    doc = rc.load_json(F)
    if not doc["every_check_equal_exactly"]:
        raise SystemExit("STOP: the simulation repeat did not return its stored values; Fig 4C is not built")
    n_rep, t_rep = rc.read_json(figure, panel, "replicates per condition (key)", F, ["replicates_per_condition"], "int")
    cells = rc.resolve(doc, ["n_cells_per_type"])
    cal_sig, t_cal = rc.read_json(figure, panel, "calibrated signal (key)", SW, [{"sigma": 1.0}, "calibrated_signal"],
                                  "f2", note="field: sweep[sigma=1.0].calibrated_signal") if False else \
        rc.read_json(figure, panel, "calibrated signal (key)", SW, ["sweep", {"sigma": 1.0}, "calibrated_signal"], "f2")
    ceiling, t_ceil = rc.read_json(figure, panel, "median recovery at the calibrated signal and 200 cells (dotted "
                                   "line and its label)", SW, ["sweep", {"sigma": 1.0}, "recovery", {"n_cells": 200},
                                                              "median_rho"], "f2")
    curves = [("signal 3.0", "#9bb8d3", 0.925, "o"), ("signal 5.0", GREY, 1.0, "s"),
              ("calibrated signal", BLUE, 1.08, "o")]
    for curve, col, shift, marker in curves:
        xs, med, q25, q75 = [], [], [], []
        for nc in cells:
            sel = {"curve": curve, "n_cells_per_type": nc}
            m, _ = rc.read_json(figure, panel, f"{curve}, {nc} cells: median over the replicates (point)", F,
                                ["conditions", sel, "median_rho"], None)
            a, _ = rc.read_json(figure, panel, f"{curve}, {nc} cells: lower quartile (bar)", F,
                                ["conditions", sel, "q25_rho"], None)
            b, _ = rc.read_json(figure, panel, f"{curve}, {nc} cells: upper quartile (bar)", F,
                                ["conditions", sel, "q75_rho"], None)
            xs.append(nc * shift); med.append(m); q25.append(a); q75.append(b)
        med, q25, q75 = np.array(med), np.array(q25), np.array(q75)
        if curve == "calibrated signal":
            label = f"calibrated signal {t_cal}"
            if rc.resolve(doc, ["conditions", {"curve": curve, "n_cells_per_type": cells[0]}, "signal_strength"]) != cal_sig:
                raise SystemExit("STOP: the calibrated signal of the replicates is not the stored one")
        else:
            sig, t_sig = rc.read_json(figure, panel, f"{curve}: signal level (key)", F,
                                      ["conditions", {"curve": curve, "n_cells_per_type": cells[0]},
                                       "signal_strength"], "f1")
            label = f"signal {t_sig}"
        ax.errorbar(xs, med, yerr=[med - q25, q75 - med], fmt=marker + "-", color=col, ms=4, lw=1.3, elinewidth=1.0,
                    capsize=2.0, capthick=0.9, label=label, zorder=3 if curve == "calibrated signal" else 2)
    # The ceiling is named in the key: the interquartile bars now fill the space where the source wrote it.
    ax.axhline(ceiling, color=RED, lw=1.1, ls=":", label=f"ceiling \u03c1 \u2248 {t_ceil}")
    ax.set_xscale("log")
    ax.set_xticks(cells)
    ax.set_xticklabels([str(c) for c in cells])
    ax.minorticks_off()
    ax.set_xlim(cells[0] * 0.72, cells[-1] * 1.38)
    ax.set_ylim(0, 0.75)
    ax.set_xlabel("Cells sampled per type")
    ax.set_ylabel("Recovery \u03c1 (true vs estimated)")
    leg = ax.legend(loc="lower left", bbox_to_anchor=(0.0, 0.0), fontsize=rc.FS_TEXT, frameon=False, handlelength=1.6,
                    labelspacing=0.25, borderaxespad=0.3, title=f"median and IQR of {t_rep} replicates")
    leg._legend_box.align = "left"
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("Recovery does not rise with sampling")
    return ax


def build_fig4():
    W, H = FULL_WIDTH_IN, 3.22
    fig = plt.figure(figsize=(W, H))
    pw, ph, bottom = 1.98, 2.28, 0.50
    lefts = [0.34, 2.86, 5.40]
    a = axes_in(fig, lefts[0], bottom, pw, ph)
    fig4a_forest(a)
    panel_letter(a, "A", dx_pt=-22, dy_pt=8)
    b = axes_in(fig, lefts[1], bottom, pw, ph)
    fig4b_precision_vs_shift(b)
    panel_letter(b, "B", dx_pt=-34, dy_pt=8)
    c = axes_in(fig, lefts[2], bottom, pw, ph)
    fig4c_recovery(c)
    panel_letter(c, "C", dx_pt=-40, dy_pt=8)
    rc.save_main_figure(fig, "Fig4", audit_json=AUDIT)
    plt.close(fig)


# ---------- FIG 5 : conserved identity genes ----------
def build_fig5():
    import make_figure7 as m7
    D = m7.compute()
    W, H = FULL_WIDTH_IN, 6.75
    fig = plt.figure(figsize=(W, H))
    top_b, top_h = 4.42, 1.72
    axA = axes_in(fig, 0.62, top_b, 1.78, top_h)
    axBe = axes_in(fig, 3.12, top_b, 1.76, top_h)
    axBt = axes_in(fig, 5.46, top_b, 1.88, top_h)
    axC = axes_in(fig, 0.62, 1.68, 2.98, 1.80)
    axD = axes_in(fig, 4.36, 1.68, 2.98, 1.80)
    m7.draw(axA, axBe, axBt, axC, axD, D)
    panel_letter(axA, "A", dx_pt=-42, dy_pt=22)
    panel_letter(axBe, "B", dx_pt=-42, dy_pt=22)
    panel_letter(axC, "C", dx_pt=-42, dy_pt=22)
    panel_letter(axD, "D", dx_pt=-38, dy_pt=22)
    rc.save_main_figure(fig, "Fig5", audit_json=AUDIT)
    plt.close(fig)
    if D["cross"] is None:
        print("STOP POINT 4 (brief 9): the per-donor aggregates are not on disk; the histogram of Fig 5D is not drawn")


BUILDERS = {"1": ("Fig 1", build_fig1), "2": ("Fig 2", build_fig2), "3": ("Fig 3", build_fig3),
            "4": ("Fig 4", build_fig4), "5": ("Fig 5", build_fig5)}


def main(argv):
    which = [a for a in argv if a in BUILDERS] or sorted(BUILDERS)
    built = []
    for k in which:
        name, fn = BUILDERS[k]
        fn()
        built.append(name)
    n = rc.write_values(built)
    rc.write_audit(AUDIT)
    print(f"figure_values.json: {n} entries; built {', '.join(built)}")


if __name__ == "__main__":
    main(sys.argv[1:])
