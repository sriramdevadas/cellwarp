#!/usr/bin/env python3
"""generate_phase3_figures.py -- copy for the revised figures (engineer brief 9).

Source:  scripts/generate_phase3_figures.py
Copied from: commit 8bb6415 (the source was last changed in d59af8d, 2026-08-08; sha256 bbf799c606ac...)
The source is not edited and still writes the submitted panels under figures/panels/.

Changes made in this copy
  1. Each function kept takes the axes it draws into and draws at the size the panel is printed. None makes its
     own figure and none saves a panel file. Kept: fig3a_ellipsoid_heatmap (Fig 2A), fig3b_pre_post (Fig 2B),
     figs3_pca_sensitivity (S2 Fig A, B) and figs7_smartseq2 (S2 Fig C, D). Removed, because the revised figures
     do not use them: fig1d_bootstrap, fig1e_loocv, fig3c_layer_nulls, fig3d_layer_scatter, fig4a_sun2023_null,
     fig4b_pansci_null, fig4c_cellhint_null, fig6a_l1000, fig7a_treeness, fig7b_density, figs2_cellhint,
     figs4_samap, figs5_disease, figs6_dili and the __main__ block.
  2. Text is Arial at 8 points or more (tick labels and bar labels were 4.6 to 7 points). A p at a permutation
     floor keeps the form "p < 10^-4"; the exponent is a raised Arial text object of its own in place of mathtext.
  3. Every value drawn or printed is read through revfig_common, which logs the file and the field
     (figure_values.json). The files are those the source reads.
  4. Fig 2A: the colour bar is drawn in axes given by the caller, so that the heat map keeps the size it is
     printed at. Content unchanged: S before rotation for the 35 types at k = 1, 3, 5, sorted by k = 5.
  5. Fig 2B: whether a p is printed as a bound follows the inventory row of that bar (T71 to T75 and T30), which
     records it as a permutation floor or as a value; the source tested p <= 1e-4. The label above the bar
     before rotation ends at that bar's right edge and the label above the bar after rotation starts at that
     bar's left edge, so that at 8 points and more the two do not run into each other. The key is placed by the
     caller outside the axes.
  6. S2 Fig A, B (figs3_pca_sensitivity), content unchanged. The number of components of the reference run in
     "k=33 baseline" and in the y label is read from the result file (reference_k) instead of being typed.
  7. S2 Fig C, D (figs7_smartseq2), content unchanged. The labels of panel C are placed by hand (an offset in
     points for each of the 18 labelled types) in place of adjustText, which at 8 points left labels on points
     and leader lines through words; the rule that decides which points are labelled is the source's. The p
     of panel C keeps its form (mantissa times a power of ten) with the exponent as a raised Arial text object.
     The note "Colors as in Fig. 3A" is kept as the submitted panels print it, without its white box, at the
     top right of each panel. The fallback panel of the source for a missing protocol table is removed.

Second pass of brief 9 (2026-11-22; PLAN.md, "Brief 9, amendment 1")
  8. S2 Fig C, D: the note "Colors as in Fig. 3A" is removed from both panels. The colours stand for the lineage
     of a cell type, and the builder names the groups: lineage_color() of src/cellwarp/figure_style.py reads
     LINEAGE_MAP (type to lineage) and LINEAGE_COLORS (Immune, Epithelial, Stromal, Endothelial, Metabolic). A key
     of the lineages present is therefore added: figs7_smartseq2() returns its handles and
     build_submission_figures.py places it under the two panels. The build stops if a plotted type has no lineage
     in LINEAGE_MAP. Item 7 above describes the note as it was.
  9. Two axis labels are left as they are, because the rule of the second pass (axis labels start with a capital
     letter) has nothing to capitalise in them without changing a symbol, a name or the wording: the y label of
     S2 Fig A, "rho vs k=33 ranking", which begins with the symbol rho, and the y label of S2 Fig C, "10x-only
     ranking", which begins with the name of the protocol. RESULTS_brief9_pass2.md reports both.
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import revfig_common as rc
from revfig_common import C_BLUE, C_DARKGRAY, C_ORANGE, clean_spine

sys.path.insert(0, str(rc.ROOT / "src"))
from cellwarp.figure_style import LABEL_EXPAND, short_name          # the submitted names of the 35 types

BASE = rc.ROOT


# ===================================================================
# Fig 3A of the source, Fig 2A of the paper: ellipsoid alignment heatmap (35 types)
# ===================================================================
def fig3a_ellipsoid_heatmap(ax, cax, figure="Fig 2", panel="A"):
    """Heatmap of cross-species ellipsoid alignment scores, drawn into `ax`, colour bar into `cax`."""
    F = "output/mechanistic/ellipsoid_alignment/35type_alignment_scores.csv"
    df = rc.load_csv(F)
    rc.read_csv_column(figure, panel, "S before rotation, 35 types at k = 1, 3, 5 (the cells of the heat map)", F,
                       "S_pre")
    rc.read_csv_column(figure, panel, "the values of k (column labels)", F, "k")

    # Pivot: rows = cell types, columns = k values, values = S_pre
    df_pre = df[["cell_type", "k", "S_pre"]].pivot(index="cell_type", columns="k", values="S_pre")
    df_pre = df_pre.sort_values(by=5, ascending=False) if 5 in df_pre.columns else df_pre

    im = ax.imshow(df_pre.values, aspect="auto", cmap="YlOrBr", vmin=0, vmax=1, interpolation="nearest")
    ax.set_xticks(range(len(df_pre.columns)))
    ax.set_xticklabels([f"k={c}" for c in df_pre.columns], fontsize=rc.FS_TICK)
    ax.set_yticks(range(len(df_pre.index)))
    ax.set_yticklabels([LABEL_EXPAND.get(short_name(ct), short_name(ct)) for ct in df_pre.index],
                       fontsize=rc.FS_TICK)
    ax.set_xlabel("Principal components")
    ax.tick_params(length=2)
    for s in ("top", "right"):
        ax.spines[s].set_visible(True)

    cbar = ax.figure.colorbar(im, cax=cax)
    cbar.set_label("Krzanowski subspace similarity (S)", fontsize=rc.FS_LABEL)
    cbar.ax.tick_params(labelsize=rc.FS_TICK, length=2)
    cbar.outline.set_linewidth(0.6)
    return ax


# ===================================================================
# Fig 3B of the source, Fig 2B of the paper: before against after rotation
# ===================================================================
FIG2B_ROWS = {("label_shuffle_pre", "k=1"): "T71", ("label_shuffle_pre", "k=3"): "T72",
              ("label_shuffle_pre", "k=5"): "T73", ("label_shuffle_post", "k=1"): "T74",
              ("label_shuffle_post", "k=3"): "T75", ("label_shuffle_post", "k=5"): "T30"}


def fig3b_pre_post(ax, figure="Fig 2", panel="B"):
    """Bar chart comparing ellipsoid alignment before and after the centroid-optimal rotation."""
    # Reads permutation_results.json, not summary_stats.json: only this file carries the null and the p-value.
    F = "output/mechanistic/ellipsoid_alignment/permutation_results.json"
    ks = ["k=1", "k=3", "k=5"]
    x = np.arange(len(ks))
    w = 0.30
    arms = [("label_shuffle_pre", -w / 2, C_BLUE, "Pre-rotation", "before"),
            ("label_shuffle_post", w / 2, C_ORANGE, "Post-rotation", "after")]
    for arm, off, color, label, word in arms:
        for i, k in enumerate(ks):
            row = FIG2B_ROWS[(arm, k)]
            inv = rc.inventory_row(row)
            base = ["35type", arm, k]
            v, t_v = rc.read_json(figure, panel, f"mean S {word} rotation, {k} (bar and its label)", F,
                                  base + ["observed"], "f3", row=row)
            nm, _ = rc.read_json(figure, panel, f"mean of the label-shuffle null {word} rotation, {k} (segment)", F,
                                 base + ["null_mean"], None, row=row)
            at_floor = inv["raw_p_bound"] == "<="
            p, t_p = rc.read_json(figure, panel, f"p {word} rotation, {k}", F, base + ["p_value"],
                                  "p_floor" if at_floor else "p3f", row=row,
                                  note=("printed as the bound it is: the inventory row gives it as a permutation "
                                        "floor" if at_floor else None))
            if abs(float(inv["value"]) - v) > 5e-7 or abs(float(inv["raw_p"]) - p) > 5e-7:
                raise SystemExit(f"STOP: {row} read from {F} differs from its row of s13_inventory_closed.csv")
            ax.bar(i + off, v, w, color=color, edgecolor="white", linewidth=0.3, label=label if i == 0 else None,
                   zorder=3)
            # The permutation null on every bar, and the p-value above it. Without both, a reader reads
            # bar-above-marker as success: at k=1 the post-rotation bar sits below its null.
            ax.plot([i + off - w * 0.5, i + off + w * 0.5], [nm] * 2, color=C_DARKGRAY, lw=1.4, zorder=5,
                    solid_capstyle="butt", label="Label-shuffle null (mean)" if (i == 0 and off < 0) else None)
            p_line = rc.exp_parts(rc.p_floor_exponent(p)) if at_floor else t_p
            if off < 0:      # ends at the right edge of the bar before rotation
                rc.stat_lines(ax, i + off + w / 2, v, [t_v, p_line], transform=ax.transData, ha="right", va="bottom",
                              dy_pt=2.5, color=C_DARKGRAY)
            else:            # starts at the left edge of the bar after rotation
                rc.stat_lines(ax, i + off - w / 2, v, [t_v, p_line], transform=ax.transData, ha="left", va="bottom",
                              dy_pt=2.5, color=C_DARKGRAY)
    ax.set_xticks(x)
    ax.set_xticklabels(ks, fontsize=rc.FS_TICK)
    ax.set_xlim(-0.72, len(ks) - 1 + 0.72)
    ax.set_ylabel("Krzanowski subspace similarity (S)")
    ax.set_ylim(0, 0.6)
    clean_spine(ax)
    return ax


# ===================================================================
# Fig S3A/B of the source, S2 Fig A and B of the paper: PCA sensitivity. Content unchanged.
# ===================================================================
def figs3_pca_sensitivity(ax, ax2, figure="S2 Fig"):
    """PCA sensitivity (k = 10 to 50): ranking agreement with the reference (ax) and obs/null (ax2)."""
    F = "output/validation/pca_sensitivity/pca_sensitivity_results.json"
    data = rc.load_json(F)
    keys = [k for k, v in data.items() if isinstance(v, dict) and "n_components" in v]
    ks, obs_nulls, rhos = [], [], []
    for key in keys:
        k, _ = rc.read_json(figure, "A, B", f"number of components of the run '{key}'", F, [key, "n_components"], None)
        o, _ = rc.read_json(figure, "B", f"obs/null of the run '{key}' (point)", F, [key, "obs_null_ratio"], None)
        r, _ = rc.read_json(figure, "A", f"rho against the reference ranking, run '{key}' (point; the reference "
                            "run itself is not drawn)", F, [key, "spearman_rho_vs_reference"], None)
        ks.append(k); obs_nulls.append(o); rhos.append(r)
    ref_k, t_ref = rc.read_json(figure, "A", "number of components of the reference run (labels)", F, ["reference_k"],
                                "int") if "reference_k" in data else rc.read_json(
        figure, "A", "number of components of the reference run (labels)", F, ["ref", "n_components"], "int")
    sort_idx = np.argsort(ks, kind="stable")
    ks = [ks[i] for i in sort_idx]
    obs_nulls = [obs_nulls[i] for i in sort_idx]
    rhos = [rhos[i] for i in sort_idx]

    # A: ranking agreement with the reference. The reference's own point (rho = 1 by construction) is left out.
    ks_nonref = [k for k in ks if k != ref_k]
    rhos_nonref = [r for k, r in zip(ks, rhos) if k != ref_k]
    ax.plot(ks_nonref, rhos_nonref, "o-", color=C_BLUE, markersize=4, linewidth=1, zorder=3)
    ax.axhline(1.0, color=rc.C_LIGHTGRAY, linewidth=0.5, linestyle="--", zorder=1)
    ax.text(0.97, 0.96, f"k={t_ref} baseline", transform=ax.transAxes, fontsize=rc.FS_TEXT, color=C_DARKGRAY, ha="right",
            va="top")
    ax.set_xlabel("PCA components (k)")
    ax.set_ylabel(f"ρ vs k={t_ref} ranking")
    ax.set_ylim(0.7, 1.05)
    clean_spine(ax)

    # B: obs/null against k. The line at 1.0 marks "no signal".
    ax2.plot(ks, obs_nulls, "s-", color=C_ORANGE, markersize=4, linewidth=1, zorder=3)
    ax2.axhline(1.0, color=rc.C_LIGHTGRAY, linewidth=0.5, linestyle="--", zorder=1)
    ax2.set_xlabel("PCA components (k)")
    ax2.set_ylabel("Obs/null ratio")
    ax2.set_ylim(0, 1.1)
    clean_spine(ax2)
    return ax, ax2


# ===================================================================
# Fig S7A/B of the source, S2 Fig C and D of the paper: protocol sensitivity. Content unchanged.
# ===================================================================
def figs7_smartseq2(ax, ax2, figure="S2 Fig"):
    """Protocol sensitivity: full against 10x-only ranking (ax), Smart-seq2 fraction against rank change (ax2)."""
    from cellwarp.figure_style import lineage_color
    F_CMP = "output/phase2/sensitivity/smartseq2/rigidity_comparison.csv"
    F_JSON = "output/phase2/sensitivity/smartseq2/sensitivity_results.json"
    F_PROTO = "output/phase2/sensitivity/smartseq2/protocol_breakdown.csv"
    df = rc.load_csv(F_CMP)
    rc.read_csv_column(figure, "C", "rank of each type in the full analysis (x of the points)", F_CMP, "rank")
    rc.read_csv_column(figure, "C", "rank of each type with 10x cells only (y of the points)", F_CMP, "rank_10x")

    colors = [lineage_color(ct) for ct in df["cell_type"]]
    ax.scatter(df["rank"], df["rank_10x"], c=colors, s=28, edgecolors="white", linewidths=0.3, zorder=3, alpha=0.85)
    max_r = max(df["rank"].max(), df["rank_10x"].max()) + 1
    ax.plot([0, max_r], [0, max_r], color=rc.C_LIGHTGRAY, linewidth=0.8, linestyle="--", zorder=1)
    # Label the points whose rank changes by more than 2 (the rule of the source). The source let adjustText place
    # 5-point labels; at 8 points that left labels on points and leader lines through words, so each label has
    # a place set by hand: an offset in points from its point, or a place in data units with a leader line.
    place = {
        "Stromal cell": dict(text="Stromal\ncell", off=(-3, 6), ha="left", va="bottom"),
        "HSC": dict(off=(-5, 0), ha="right", va="center"),
        "T cell": dict(off=(-5, 0), ha="right", va="center"),
        "Neutrophil": dict(off=(-5, 2), ha="right", va="center"),
        "MSC (adipose)": dict(off=(-5, 0), ha="right", va="center"),
        "Plasma cell": dict(off=(2, -5), ha="left", va="top"),
        "CD4+ T cell": dict(off=(-4, 5), ha="right", va="bottom"),
        "B cell": dict(off=(-5, 1), ha="right", va="center"),
        "Luminal epi. (mammary)": dict(off=(5, -1), ha="left", va="center"),
        "Goblet cell (LI)": dict(off=(5, -5), ha="left", va="center"),
        "Enterocyte (LI)": dict(off=(5, 0), ha="left", va="center"),
        "Monocyte": dict(off=(-4, 5), ha="right", va="bottom"),
        "NKT cell": dict(off=(-5, 2), ha="right", va="center"),
        "Adventitial cell": dict(off=(5, 0), ha="left", va="center"),
        "Granulocyte": dict(off=(5, 0), ha="left", va="center"),
        "Fibroblast": dict(off=(0, 5), ha="center", va="bottom"),
        "Hepatocyte": dict(off=(-5, 3), ha="right", va="center"),
        "NC monocyte": dict(data=(36.4, 25.2), ha="right", va="center"),
    }
    for _, row in df.iterrows():
        if abs(row["rank"] - row["rank_10x"]) > 2:
            name = short_name(row["cell_type"])
            pl = place.get(name, dict(off=(4, 4), ha="left", va="bottom"))
            if "data" in pl:
                ax.annotate(pl.get("text", name), xy=(row["rank"], row["rank_10x"]), xytext=pl["data"], textcoords="data",
                            fontsize=rc.FS_TEXT, color=C_DARKGRAY, ha=pl["ha"], va=pl["va"],
                            arrowprops=dict(arrowstyle="-", color="gray", lw=0.5, shrinkA=1, shrinkB=3,
                                            relpos=(0.75, 1.0)))
            else:
                ax.annotate(pl.get("text", name), xy=(row["rank"], row["rank_10x"]), xytext=pl["off"],
                            textcoords="offset points", fontsize=rc.FS_TEXT, color=C_DARKGRAY, ha=pl["ha"], va=pl["va"],
                            linespacing=1.05)
    ax.set_xlim(-1, max_r + 1)
    ax.set_ylim(-1, max_r + 6)
    rho_mag, t_rho = rc.read_json(figure, "C", "Spearman rho between the two rankings", F_JSON,
                                  ["rigidity_comparison", "spearman_rho_magnitudes"], "f3")
    p_mag, _ = rc.read_json(figure, "C", "p of that rho", F_JSON, ["rigidity_comparison", "spearman_p_magnitudes"], None)
    mant, exp = f"{p_mag:.2e}".split("e")
    rc.VALUES[-1]["as_drawn"] = f"p = {float(mant):.2f} x 10^{int(exp)}"
    rc.VALUES[-1]["format"] = "mantissa to two decimals times a power of ten"
    rc.stat_lines(ax, 0.04, 0.975, [f"ρ = {t_rho}", [f"p = {float(mant):.2f} × 10",
                                                      ("sup", f"−{abs(int(exp))}")]], ha="left", va="top")
    ax.set_xlabel("Full ranking")
    ax.set_ylabel("10x-only ranking")
    clean_spine(ax)

    # D: Smart-seq2 fraction against the absolute rank change
    proto = rc.load_csv(F_PROTO)
    rc.read_csv_column(figure, "D", "Smart-seq2 fraction of each type (x of the points, as a percentage)", F_PROTO,
                       "fraction_smartseq2")
    merged = df.merge(proto[["cell_type", "fraction_smartseq2"]].rename(columns={"fraction_smartseq2": "smartseq2_fraction"}),
                      on="cell_type", how="inner")
    merged["rank_change"] = abs(merged["rank"] - merged["rank_10x"])
    colors2 = [lineage_color(ct) for ct in merged["cell_type"]]
    ax2.scatter(merged["smartseq2_fraction"] * 100, merged["rank_change"], c=colors2, s=28, edgecolors="white",
                linewidths=0.3, zorder=3)
    ss2_rho, t_ss2 = rc.read_json(figure, "D", "Spearman rho of the Smart-seq2 fraction with the rank change", F_JSON,
                                  ["rigidity_comparison", "ss2_fraction_vs_rank_change_rho"], "f3", row="T96")
    ss2_p, t_ss2_p = rc.read_json(figure, "D", "p of that rho", F_JSON,
                                  ["rigidity_comparison", "ss2_fraction_vs_rank_change_p"], "p3f", row="T96")
    ax2.set_ylim(top=merged["rank_change"].max() * 1.22)
    ax2.text(0.04, 0.975, f"ρ = {t_ss2}\n{t_ss2_p}", transform=ax2.transAxes, fontsize=rc.FS_TEXT, ha="left", va="top",
             color=C_DARKGRAY, linespacing=1.2)
    ax2.set_xlabel("Smart-seq2 fraction (%)")
    ax2.set_ylabel("|Rank change|")
    clean_spine(ax2)

    # Second pass of brief 9: the key of the colours, in place of the note "Colors as in Fig. 3A". The groups are
    # named in src/cellwarp/figure_style.py: lineage_color() looks a type up in LINEAGE_MAP and its lineage in
    # LINEAGE_COLORS. The handles are returned; build_submission_figures.py places the key under the two panels.
    from cellwarp.figure_style import LINEAGE_COLORS, LINEAGE_MAP
    from matplotlib.lines import Line2D
    plotted = list(df["cell_type"]) + list(merged["cell_type"])
    missing = sorted({ct for ct in plotted if ct not in LINEAGE_MAP})
    if missing:
        raise SystemExit(f"STOP: no lineage in LINEAGE_MAP for {missing}; the key of S2 Fig C, D would not be true")
    present = {LINEAGE_MAP[ct] for ct in plotted}
    handles = [Line2D([], [], marker="o", linestyle="", markersize=5.5, markerfacecolor=c, markeredgecolor="white",
                      markeredgewidth=0.3, label=name) for name, c in LINEAGE_COLORS.items() if name in present]
    return ax, ax2, handles
