#!/usr/bin/env python3
"""composite_figS3.py -- copy for the revised figures (engineer brief 9). It draws S3 Fig.

Source:  scripts/composite_figS3.py
Copied from: commit 8bb6415 (the source was last changed in 137ca65, 2026-08-21; sha256 d65c2e6427a8...)
The source is not edited and still writes figures/submission/supplementary/figS3_bootstrap_rankings.pdf.

Changes made in this copy (brief 9, S3 Fig: panel B takes the values of the file of T59; panel A is unchanged)
  1. generate_panel_c() and generate_panel_d() take the axes they draw into and save nothing. The PDF compositing
     of main() (two panel PDFs written to /tmp and placed on a page with PyMuPDF, with the panel letters added as
     separate text) is gone: the two panels are drawn on one page by build_submission_figures.py.
  2. Panel B: the points, rho, p and n are read from
     analysis/redteam/revision/rv13_precision_vs_shift_corrected.json (T59): for each of the 20 included types
     the bootstrap CI width and the mean rank shift with the corrected pan-Census and mouse lemur columns. The
     source recomputed rho from analysis/cross_reference/master_ranking_table.csv, whose mean_rank_shift column
     has the uncorrected values. The category that colours a point is still read from that table.
  3. Text is Arial at 8 points or more (type names and point labels were 5 and 6 points). In panel A the type
     names are tick labels of the y axis and the title is set in three lines. In panel B the point labels are
     placed by adjustText, which the submitted S2 Fig C already uses, because the fixed offset of the source
     was made for 5-point labels; a leader line is drawn from a point to the edge of its label where the label
     stands away from it.
  4. Panel A, content unchanged. The number of bootstrap iterations in its title is counted from
     analysis/bootstrap_rankings/bootstrap_rankings_raw.csv instead of being typed (1000 in the source).
  5. Both keys stand under their axes.

Second pass of brief 9 (2026-11-22; PLAN.md, "Brief 9, amendment 1")
  6. Panel A: the title reads "Bootstrap 95% CI on per-type ranks by Procrustes residual", with its last line
     (n and "full pipeline") as before; the two header labels read "High residual" and "Low residual"; the
     x label reads "Rank by Procrustes residual (1 = largest, 35 = smallest)", the 35 still counted from the file.
  7. Panels A and B: the stability categories of both keys read "Stable, high residual", "Stable,
     intermediate" and "Stable, low residual". The key of panel A lists them in that order, as the key of
     panel B already did (it followed the order of the colour table: high, low, intermediate). Nothing else is
     changed.
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import matplotlib.patches as mpatches
import numpy as np

import revfig_common as rc
from revfig_common import C_BLUE, C_DARKGRAY, C_GRAY, C_ORANGE, C_PURPLE, C_TEAL

sys.path.insert(0, str(rc.ROOT / "src"))
from cellwarp.figure_style import LABEL_EXPAND, SHORT_NAMES          # the submitted names of the 35 types

FIG = "S3 Fig"
F_SUMMARY = "analysis/bootstrap_rankings/bootstrap_summary.csv"
F_RAW = "analysis/bootstrap_rankings/bootstrap_rankings_raw.csv"
F_MASTER = "analysis/cross_reference/master_ranking_table.csv"
F_RV13 = "analysis/redteam/revision/rv13_precision_vs_shift_corrected.json"

RANK_TOP_THIRD = 12
RANK_BOTTOM_THIRD = 24

# Colorblind-safe category colors (no red-green)
CATEGORY_COLORS = {
    "STABLE_FLEXIBLE": C_ORANGE,     # reliably divergent (high residual)
    "STABLE_RIGID": C_TEAL,          # reliably conserved (low residual)
    "STABLE_MIDDLE": C_BLUE,         # stable middle
    "MODERATE": C_PURPLE,            # moderate uncertainty
    "UNSTABLE": C_GRAY,              # unstable
}
CATEGORY_DISPLAY = {
    "STABLE_FLEXIBLE": "Stable, high residual", "STABLE_RIGID": "Stable, low residual",
    "STABLE_MIDDLE": "Stable, intermediate",
    "MODERATE": "Moderate", "UNSTABLE": "Unstable",
}


# the order of the entries of both keys (second pass of brief 9): from high residual to low, as panel B lists them
KEY_ORDER = ("STABLE_FLEXIBLE", "STABLE_MIDDLE", "STABLE_RIGID", "MODERATE", "UNSTABLE")


def short_name(ct):
    """Shortened cell type name for compact display."""
    return SHORT_NAMES.get(ct, ct)


def generate_panel_c(ax):
    """Panel A of S3 Fig: bootstrap forest plot, 95% CIs for the 35 cell types. Content unchanged."""
    summary_df = rc.load_csv(F_SUMMARY)
    for col, what in (("median_rank", "median bootstrap rank of each type (dots)"),
                      ("ci_lower", "lower end of each type's 95% interval (bars)"),
                      ("ci_upper", "upper end of each type's 95% interval (bars)")):
        rc.read_csv_column(FIG, "A", what, F_SUMMARY, col)
    raw = rc.load_csv(F_RAW)
    it_col = [c for c in raw.columns if "iter" in c.lower() or "boot" in c.lower()]
    n_boot = int(raw[it_col[0]].nunique()) if it_col else int(len(raw))
    rc.log_value(FIG, "A", "number of bootstrap iterations (title)", str(n_boot), F_RAW,
                 f"number of distinct values of {it_col[0]}" if it_col else "number of rows", n_boot,
                 kind="csv_nunique" if it_col else "csv_nrows", fmt="int", column=it_col[0] if it_col else None)
    n_types, t_types = rc.read_csv_column(FIG, "A", "number of cell types (x label)", F_SUMMARY, "cell_type", op="count",
                                          fmt="int")
    df = summary_df.sort_values("median_rank").reset_index()
    labels = []
    for idx, row in df.iterrows():
        color = CATEGORY_COLORS.get(row["category"], C_GRAY)
        y = idx
        ax.plot([row["ci_lower"], row["ci_upper"]], [y, y], color=color, linewidth=1.8, solid_capstyle="round", zorder=2)
        ax.plot(row["median_rank"], y, "o", color=color, markersize=4, zorder=3, markeredgecolor="white",
                markeredgewidth=0.3)
        short = short_name(row["cell_type"])
        labels.append(LABEL_EXPAND.get(short, short))
    ax.set_yticks(range(len(df)))
    ax.set_yticklabels(labels, fontsize=rc.FS_TICK)
    ax.tick_params(axis="y", length=0)

    # Reference lines for thirds
    ax.axvline(RANK_TOP_THIRD + 0.5, color=C_GRAY, linestyle=":", alpha=0.5, linewidth=0.6)
    ax.axvline(RANK_BOTTOM_THIRD - 0.5, color=C_GRAY, linestyle=":", alpha=0.5, linewidth=0.6)
    # Zone labels
    ax.text(RANK_TOP_THIRD / 2, len(df) + 0.5, "High residual", ha="center", va="bottom",
            fontsize=rc.FS_TEXT, color=C_ORANGE)
    ax.text((RANK_BOTTOM_THIRD + n_types) / 2, len(df) + 0.5, "Low residual", ha="center", va="bottom",
            fontsize=rc.FS_TEXT, color=C_TEAL)

    ax.set_xlim(0, n_types + 1)
    ax.set_ylim(-1, len(df) + 3.2)
    ax.set_xlabel(f"Rank by Procrustes residual\n(1 = largest, {t_types} = smallest)")
    ax.set_title(f"Bootstrap 95% CI on per-type\nranks by Procrustes residual\n(n = {n_boot}, full pipeline)",
                 fontsize=rc.FS_TITLE, fontweight="bold", linespacing=1.15)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color(C_DARKGRAY)
    ax.tick_params(colors=C_DARKGRAY)

    # Key: only the categories present in this run
    present = set(df["category"].unique())
    handles = [mpatches.Patch(color=CATEGORY_COLORS[l], label=CATEGORY_DISPLAY.get(l, l)) for l in KEY_ORDER
               if l in present]
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.30, -0.105), fontsize=rc.FS_TEXT, ncol=1,
              title="Stability category", frameon=False, handlelength=1.2, labelspacing=0.25)
    return ax


def generate_panel_d(ax):
    """Panel B of S3 Fig: bootstrap CI width against mean cross-atlas rank shift, corrected columns (T59)."""
    from adjustText import adjust_text
    types, x = rc.read_json_table(FIG, "B", "bootstrap CI width of each included type (x of the points)", F_RV13,
                                  ["per_type_mean_rank_shift"], "bootstrap_CI_width", where={"included": True}, row="T59")
    _, yv = rc.read_json_table(FIG, "B", "mean cross-atlas rank shift of each included type, corrected columns (y of "
                               "the points)", F_RV13, ["per_type_mean_rank_shift"], "mean_rank_shift_rv13",
                               where={"included": True}, row="T59")
    rho, t_rho = rc.read_json(FIG, "B", "Spearman rho", F_RV13, ["rv13", "rho"], "minus3", row="T59")
    p, t_p = rc.read_json(FIG, "B", "p of rho (two-sided)", F_RV13, ["rv13", "p"], "p3f", row="T59")
    n, t_n = rc.read_json(FIG, "B", "number of cell types", F_RV13, ["rv13", "n"], "int", row="T59")
    if len(types) != n:
        raise SystemExit("STOP: the included types of the per-type table are not the n of rv13")
    master = rc.load_csv(F_MASTER).set_index("cell_type")
    cats = [master.loc[t, "bootstrap_category"] for t in types]
    rc.log_value(FIG, "B", "stability category of each included type (colour of the points)", "(colour)", F_MASTER,
                 "bootstrap_category of the included types", sorted(set(cats)), kind="csv_categories",
                 column="bootstrap_category", types=types)
    cat_colors = {k: CATEGORY_COLORS[k] for k in ("STABLE_FLEXIBLE", "STABLE_MIDDLE", "STABLE_RIGID")}
    texts = []
    for t, xi, yi, cat in zip(types, x, yv, cats):
        ax.scatter(xi, yi, s=28, c=[cat_colors.get(cat, C_GRAY)], edgecolors="white", linewidths=0.4, zorder=3, alpha=0.9)
        texts.append(ax.text(xi, yi, short_name(t), fontsize=rc.FS_TEXT, color=C_DARKGRAY, zorder=4))
    x_max, y_max = float(x.max()), float(yv.max())
    ax.set_xlim(-0.6, x_max + 1.6)
    ax.set_ylim(-0.5, y_max + 3.0)
    adjust_text(texts, ax=ax, expand=(1.15, 1.45))
    # leader lines drawn here, from a point to the edge of its label, only where the label stands away from it
    rc.leader_lines(ax, texts, list(zip(x, yv)))
    # Statistics in the head room above the points
    ax.text(0.98, 0.985, f"ρ = {t_rho}, {t_p}\nn = {t_n}", transform=ax.transAxes, fontsize=rc.FS_TEXT, ha="right",
            va="top", color=C_DARKGRAY, zorder=10)
    ax.set_xlabel("Bootstrap CI width (within-atlas stability)")
    ax.set_ylabel("Mean cross-atlas rank shift")
    ax.set_title("Bootstrap stability vs cross-atlas consistency", fontsize=rc.FS_TITLE, fontweight="bold")
    present = set(cats)
    handles = [mpatches.Patch(color=cat_colors[k], label=CATEGORY_DISPLAY.get(k, k))
               for k in ("STABLE_FLEXIBLE", "STABLE_MIDDLE", "STABLE_RIGID") if k in present]
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.0, -0.17), fontsize=rc.FS_TEXT, ncol=1,
              title="Stability category", frameon=False, handlelength=1.2, labelspacing=0.25)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["bottom"].set_color(C_DARKGRAY)
    ax.spines["left"].set_color(C_DARKGRAY)
    ax.tick_params(colors=C_DARKGRAY)
    return ax
