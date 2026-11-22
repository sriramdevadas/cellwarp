#!/usr/bin/env python3
"""build_fig2c_bg.py -- copy for the revised figures (engineer brief 9).

Source:  docs/submission/plosone/figures/build_fig2c_bg.py
Copied from: commit 8bb6415 (the source was last changed in 2a9842a, 2026-08-11; sha256 7e858afdff6c...)
The source is not edited and still writes Fig2C_bg_replication.{pdf,png,tiff} beside itself.

Changes made in this copy
  1. The module-level drawing is a function, fig2c_bg_replication(), that takes the two axes it draws into and
     draws at the size the panel is printed. It makes no figure of its own and saves no file (the submitted
     composite placed the saved PNG and scaled it).
  2. The values are those on the recovered counts (brief 9): for each pair and each weighting, S at k = 5 before
     and after rotation and the two null means are read from
     analysis/redteam/revision/rv6_bg_quoted_numbers.json, s14_rows.recovered_counts (rows T99 to T101; grid T102).
     The source read the vendored bg_results/layer2_results_{pair}.json, which hold the values on the matrix as
     distributed. The bg_results files are not touched.
  3. The marker fractions (italic n/N above the standardized bars) and the two-line footnote are not drawn, and
     marker_fraction() and the reading of the driver CSV files are removed (brief 9: nothing else is written
     inside the plot area).
  4. The label "all p < 10^-4" is computed over all 36 cells of the grid (3 pairs x 2 weightings x k = 1, 3, 5
     x before and after rotation) when the panel is drawn. If any p is 1e-4 or more the label is not printed and
     the build reports it (PLAN.md, brief 9; stop point 3). It stands outside the axes, with the key.
  5. The key sits outside the axes, under the two plots (it was inside the right-hand plot).
  6. Text is Arial at 8 points or more (bar labels, key and tick labels were 6 to 7.5 points); the names of the
     pairs under the bars are set in two lines and are no longer rotated. The exponent is a raised Arial text
     object of its own in place of mathtext.
  7. Kept from the source's design: the value above each bar (two decimals), the arrow from the bar before to
     the bar after rotation, the open diamonds at the null means, the colours and the y range.
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from matplotlib.lines import Line2D
from matplotlib.patches import Patch

import revfig_common as rc

F_RV6 = "analysis/redteam/revision/rv6_bg_quoted_numbers.json"
PAIRS = [("Human_Macaque", "Human–Macaque"), ("Human_Marmoset", "Human–Marmoset"),
         ("Macaque_Marmoset", "Macaque–Marmoset")]
SCHEMES = [("W0_unscaled", "Unscaled"), ("W2_schemeB", "Per-gene standardized")]
FAMILY_ROWS = {"Human_Macaque": "T99", "Human_Marmoset": "T100", "Macaque_Marmoset": "T101"}
PRE, POST = "#4a7fb5", "#e08214"   # CVD-validated pair of the source
K = 5


def load(figure, panel, pair, plabel, scheme, sname):
    """S and null mean before and after rotation at k = 5, on the recovered counts."""
    out = {}
    for arm, word in (("pre", "before"), ("post", "after")):
        sel = {"pair": pair, "scheme": scheme, "k": K, "arm": arm}
        row = FAMILY_ROWS[pair] if (scheme == "W0_unscaled" and arm == "post") else "T102"
        s, t_s = rc.read_json(figure, panel, f"{plabel}, {sname}: S {word} rotation at k = {K} (bar and its label)",
                              F_RV6, ["s14_rows", "recovered_counts", sel, "S"], "f2", row=row)
        nm, _ = rc.read_json(figure, panel, f"{plabel}, {sname}: null mean {word} rotation at k = {K} (diamond)",
                             F_RV6, ["s14_rows", "recovered_counts", sel, "null_mean"], None, row=row)
        out[arm] = (s, t_s, nm)
    return out


def fig2c_bg_replication(axes, figure="Fig 2", panel="C"):
    """Basal-ganglia three-pair Layer-2 replication on the recovered counts, drawn into the two `axes`.

    Returns (legend handles, segments of the 'all p' label or None)."""
    x = range(len(PAIRS))
    w = 0.34
    for ax, (skey, sname) in zip(axes, SCHEMES):
        for i, (pkey, plabel) in enumerate(PAIRS):
            d = load(figure, panel, pkey, plabel, skey, sname)
            (s_pre, t_pre, n_pre), (s_post, t_post, n_post) = d["pre"], d["post"]
            ax.bar(i - w / 2, s_pre, w, color=PRE, edgecolor="white", linewidth=0.5, zorder=3)
            ax.bar(i + w / 2, s_post, w, color=POST, edgecolor="white", linewidth=0.5, zorder=3)
            # permutation-null markers (open diamonds)
            ax.plot(i - w / 2, n_pre, marker="D", ms=4.5, mfc="white", mec="#444", mew=0.9, zorder=4)
            ax.plot(i + w / 2, n_post, marker="D", ms=4.5, mfc="white", mec="#444", mew=0.9, zorder=4)
            # direct value labels
            ax.annotate(t_pre, xy=(i - w / 2, s_pre), xytext=(0, 2), textcoords="offset points", ha="center",
                        va="bottom", fontsize=rc.FS_TEXT, color="#222")
            ax.annotate(t_post, xy=(i + w / 2, s_post), xytext=(0, 2), textcoords="offset points", ha="center",
                        va="bottom", fontsize=rc.FS_TEXT, color="#222")
            # compression arrow, from above the label of the bar before to above the label of the bar after
            ax.annotate("", xy=(i + w / 2, s_post), xytext=(i - w / 2, s_pre), xycoords="data", textcoords="data",
                        arrowprops=dict(arrowstyle="->", color="#666", lw=0.8, shrinkA=13, shrinkB=13,
                                        connectionstyle="arc3,rad=-0.25"))
        ax.set_xticks(list(x))
        # two lines per pair: at 8 points the three names side by side would touch
        ax.set_xticklabels([p[1].replace("\u2013", "\u2013\n") for p in PAIRS], fontsize=rc.FS_TICK)
        ax.set_xlim(-0.6, len(PAIRS) - 0.4)
        ax.set_title(sname, pad=5)
        ax.set_ylim(0, 0.92)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel(f"Krzanowski subspace similarity  S (k = {K})")
    axes[1].tick_params(labelleft=False)

    # the label over all 36 cells of the grid
    path = ["s14_rows", "recovered_counts", "*", "p"]
    ps = rc.read_json_series(figure, panel, "p of every cell of the grid (3 pairs x 2 weightings x k = 1, 3, 5 x "
                             "before and after rotation)", F_RV6, path, row="T102")
    if len(ps) != 36:
        raise SystemExit(f"STOP: the grid has {len(ps)} cells, not 36")
    k_exp = rc.p_floor_exponent(float(ps.max()))
    all_below = bool((ps < 10.0 ** k_exp).all()) and k_exp <= -4
    label = None
    if all_below:
        rc.log_derived(figure, panel, "label over all 36 cells of the grid", f"all p < 10^{k_exp}",
                       f"every one of the 36 p-values is below 10^{k_exp} (largest {float(ps.max()):.6g})",
                       [(F_RV6, rc.field_text(path), path)], row="T102")
        label = ["all "] + rc.exp_parts(k_exp)
    else:
        print(f"STOP POINT 3 (brief 9): not every p of the Fig 2C grid is below 1e-4 (largest {ps.max():.6g}); "
              "the label is not printed")
    handles = [Patch(fc=PRE, label="Pre-rotation S"), Patch(fc=POST, label="Post-rotation S (centroid-optimal)"),
               Line2D([0], [0], marker="D", mfc="white", mec="#444", ms=4.5, mew=0.9, ls="none",
                      label="Permutation null (mean)")]
    return handles, label
