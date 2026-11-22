#!/usr/bin/env python3
"""generate_phase1_figures.py -- copy for the revised figures (engineer brief 9).

Source:  scripts/generate_phase1_figures.py
Copied from: commit 8bb6415 (the source was last changed in 14684e7, 2026-08-11; sha256 091824baf99c...)
The source is not edited and still writes the submitted panels under figures/panels/.

Changes made in this copy
  1. Each function kept takes the axes it draws into and draws at the size the panel is printed. None makes its
     own figure and none saves a panel file. Kept: fig1b_null_distribution (Fig 1B), fig1c_lineage_stratified
     (Fig 1C), fig4d_replication_summary (Fig 3), figs1a_indep_pca_null and figs1b_ranking_scatter (S1 Fig A, B).
     Removed, because the revised figures do not use them: fig2a_rigidity_ranking, fig2b_cellmarker,
     fig2c_cellcount, fig4e_human_control, fig5a_macaque_primary, fig5b_macaque_sensitivity,
     fig5c_hepatocyte_rigidity and the __main__ block.
  2. Text is Arial at 8 points or more (annotations were 5 to 7 points). A p at a permutation floor keeps the
     form "p < 10^k" of _p_bound(); the exponent is a raised Arial text object of its own in place of mathtext.
  3. Every value drawn or printed is read through revfig_common, which logs the file and the field
     (figure_values.json). The values and their files are those the source reads, except where listed below.
  4. Fig 1B, Fig 1C: the white boxes behind the statistics are dropped (a block of several text objects has no
     common box); the blocks sit in the empty part of each panel. In Fig 1C the y range is extended upward to
     make that room (the within-lineage block stands over the orange null, the global block in the upper right
     corner) and the key is one column above the panel. _p_bound() of the source is revfig_common's
     p_floor_exponent(), the same rule.
  5. Fig 3 (fig4d_replication_summary), by the brief:
       - T22, T23 and T24 are read from the files their rows of s13_inventory_closed.csv name
         (rv10_pan_census_rebuild.json, rv19_exact_p_six_landmarks.json, rv9_hca_mca_rebuild.json) in place of the
         deposited result files; T01 and T19 to T21 from the files the source reads, which are the files their
         rows name;
       - the six matched-n baselines are read from analysis/redteam/revision/l5d_matched_baselines.json in place
         of analysis/ranking_replication/block2_matched_n_results.json;
       - the p of a bar is printed as a bound only when it is at the floor of its number of permutations; the
         Andrews p is the exact one (16 of 720 relabelings);
       - a bar is hatched when its row has the status "significant before correction only" (PLAN.md, brief 9).
         Hatching no longer marks a failed replication. The key reads "significant before correction only";
       - the bars are grouped and the groups labelled: primary; mouse arm replaced; human arm replaced; both arms
         replaced. The x labels give the data set; the group label gives which arm it replaces;
       - the source's `success` flag, which chose colour and hatching, is gone: colour follows the group. The
         order of the bars follows the groups (Andrews now stands before pan-Census). The key is above the axes.
  6. S1 Fig A (figs1a_indep_pca_null): the printed obs/null, the p and the number of permutations are read from
     analysis/independent_pca_sensitivity/independent_pca_results.json, the file of T05. The source read the
     obs/null from that file and typed the p ("p < 10^-6") and "n = 1,000,000 iterations".
  7. S1 Fig B (figs1b_ranking_scatter), content unchanged. The rule that decides which points are labelled is the
     source's. Seven of the nine labels stand in a column to the right of the axes with a leader line each,
     because at 8 points the two ends of the diagonal have no room for them; the source set an offset by hand
     for each label at 5 points. The p keeps its form with the exponent as a raised Arial text object.
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import revfig_common as rc
from revfig_common import (C_BLUE, C_DARKGRAY, C_GRAY, C_LIGHTGRAY, C_ORANGE, C_PURPLE, C_TEAL, clean_spine)

BASE = rc.ROOT


# ===================================================================
# Fig 1B: 1M permutation null distribution
# ===================================================================
def fig1b_null_distribution(ax, figure="Fig 1", panel="B"):
    """1M null distribution histogram with the observed distance marked, drawn into `ax`."""
    F = "analysis/permutation_1M/results_1M.json"
    null_dist = rc.read_npy(figure, panel, "null distribution of the primary permutation test (histogram, 120 bins)",
                            "analysis/permutation_1M/null_distribution_1M.npy", row="T01")
    obs_dist, t_obs = rc.read_json(figure, panel, "observed Procrustes distance (vertical line and its label)", F,
                                   ["observed_procrustes_distance"], "f2", row="T01")
    # Truncated to 3 dp, as the source does, to match the manuscript (0.52227 -> 0.522).
    obs_null, t_ratio = rc.read_json(figure, panel, "obs/null of the primary test", F, ["obs_null_ratio"], "trunc3",
                                     row="T01")
    p, _ = rc.read_json(figure, panel, "p of the primary permutation test", F, ["p_value"], "p_floor", row="T01")
    n_perm, t_perm = rc.read_json(figure, panel, "number of permutations", F, ["n_permutations"], "comma", row="T01")
    if not rc.is_at_floor(p, n_perm):
        raise SystemExit("STOP: the primary p is not at its permutation floor")

    ax.hist(null_dist, bins=120, color=C_LIGHTGRAY, edgecolor="white", linewidth=0.3, density=True, alpha=0.9,
            zorder=2)
    ax.axvline(obs_dist, color=C_BLUE, linewidth=1.5, linestyle="-", zorder=5)

    # Observed label inside the plot, near the top of the line, to its right.
    ax.annotate(f"Observed\n({t_obs})", xy=(obs_dist, 0.97), xycoords=ax.get_xaxis_transform(), xytext=(4, 0),
                textcoords="offset points", fontsize=rc.FS_TEXT, color=C_BLUE, ha="left", va="top")
    # Statistics in the empty middle of the panel, between the observed line and the null.
    rc.stat_lines(ax, 0.14, 0.50, [f"obs/null = {t_ratio}", rc.exp_parts(rc.p_floor_exponent(p)),
                                   f"n = {t_perm} perms"], ha="left", va="center")
    ax.set_xlabel("Procrustes distance")
    ax.set_ylabel("Density")
    clean_spine(ax)
    return ax


# ===================================================================
# Fig 1C: Lineage-stratified null distribution
# ===================================================================
def fig1c_lineage_stratified(ax, figure="Fig 1", panel="C"):
    """Lineage-stratified permutation null against the global null, drawn into `ax`."""
    F = "output/validation/lineage_stratified/lineage_stratified_results.json"
    null_global = rc.read_npy(figure, panel, "global null of the 10,000-permutation run (grey histogram, 80 bins)",
                              "output/phase2/scaled_35types/null_distribution_35.npy")
    strat_null = rc.read_npy(figure, panel, "within-lineage null (orange histogram, 80 bins)",
                             "output/validation/lineage_stratified/null_distribution_stratified.npy", row="T02")
    obs, t_obs = rc.read_json(figure, panel, "observed Procrustes distance (vertical line and its label)", F,
                              ["observed_procrustes_distance"], "f2", row="T02")
    s_ratio, t_s_ratio = rc.read_json(figure, panel, "obs/null against the within-lineage null", F,
                                      ["stratified_null", "obs_null_ratio"], "f3", row="T02")
    s_p, _ = rc.read_json(figure, panel, "p against the within-lineage null", F, ["stratified_null", "p_value"],
                          "p_floor", row="T02")
    n_perm, _ = rc.read_json(figure, panel, "number of permutations of the within-lineage test (decides whether the "
                             "p is printed as a bound)", F, ["n_permutations"], None, row="T02")
    # Truncated to 3 dp, as the source does (matching Fig 1B: 0.5222 -> 0.522).
    g_ratio, t_g_ratio = rc.read_json(figure, panel, "obs/null against the global null of the same run", F,
                                      ["global_null", "obs_null_ratio"], "trunc3")
    if not rc.is_at_floor(s_p, n_perm):
        raise SystemExit("STOP: the within-lineage p is not at its permutation floor")

    ax.hist(null_global, bins=80, color=C_LIGHTGRAY, edgecolor="white", linewidth=0.3, density=True, alpha=0.7,
            label="Global null", zorder=2)
    ax.hist(strat_null, bins=80, color=C_ORANGE, edgecolor="white", linewidth=0.3, density=True, alpha=0.5,
            label="Within-lineage null", zorder=3)
    ax.axvline(obs, color=C_BLUE, linewidth=1.5, linestyle="-", zorder=5)
    ax.annotate(f"Observed\n({t_obs})", xy=(obs, 0.97), xycoords=ax.get_xaxis_transform(), xytext=(4, 0),
                textcoords="offset points", fontsize=rc.FS_TEXT, color=C_BLUE, ha="left", va="top")

    # Statistics in the headroom made for them: the within-lineage block over the orange null, the global block
    # in the upper right corner, above the grey one.
    top = ax.get_ylim()[1]
    ax.set_ylim(0, top * 1.85)
    strat_peak = float(np.histogram(strat_null, bins=80, density=True)[0].max())
    rc.stat_lines(ax, float(np.median(strat_null)), strat_peak, ["Within-lineage:", f"obs/null = {t_s_ratio}",
                                                                 rc.exp_parts(rc.p_floor_exponent(s_p))],
                  transform=ax.transData, ha="center", va="bottom", dy_pt=5.0)
    rc.stat_lines(ax, 1.0, 0.985, ["Global:", f"obs/null = {t_g_ratio}"], ha="right", va="top")
    ax.set_xlabel("Procrustes distance")
    ax.set_ylabel("Density")
    # Legend outside the plot, above the panel, so that it covers no data; ordered as the histograms lie.
    handles, labels = ax.get_legend_handles_labels()
    label_to_handle = dict(zip(labels, handles))
    desired_order = ["Within-lineage null", "Global null"]
    ax.legend([label_to_handle[l] for l in desired_order], desired_order, fontsize=rc.FS_TEXT, frameon=False,
              loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=1, handlelength=1.2, labelspacing=0.25,
              handletextpad=0.4, borderaxespad=0.2)
    clean_spine(ax)
    return ax


# ===================================================================
# Fig 4D of the source, Fig 3 of the paper: obs/null across the replications
# ===================================================================
P_PRIMARY = "analysis/permutation_1M/results_1M.json"
P_SUN2023 = "output/validation/sun2023_replication_expanded/sun2023_expanded.json"
P_PANSCI = "output/validation/pansci_replication/pansci_replication.json"
P_CELLHINT = "output/validation/cellhint_replication/cellhint_replication.json"
P_PANCENSUS = "analysis/redteam/revision/rv10_pan_census_rebuild.json"
P_EXACT6 = "analysis/redteam/revision/rv19_exact_p_six_landmarks.json"
P_MCA_HCA = "analysis/redteam/revision/rv9_hca_mca_rebuild.json"
P_BASELINES = "analysis/redteam/revision/l5d_matched_baselines.json"
HATCH_STATUS = "significant before correction only"        # PLAN.md, brief 9: the status that hatches a bar

# (inventory row, x label, group, file, path of obs/null, path of n, path of p, key of its matched-n baseline)
FIG3_BARS = [
    ("T01", "Primary\n(TS×TMS)", "primary", P_PRIMARY,
     ["obs_null_ratio"], ["n_cell_types"], ["p_value"], None),
    ("T19", "Sun2023\n(10x v3)", "mouse arm replaced", P_SUN2023,
     ["procrustes", "obs_null_ratio"], ["procrustes", "n_types"], ["procrustes", "p_value"], "Sun2023"),
    ("T20", "PanSci\n(EasySci)", "mouse arm replaced", P_PANSCI,
     ["procrustes", "obs_null_ratio"], ["procrustes", "n_types"], ["procrustes", "p_value"], "PanSci"),
    ("T21", "CellHint\n(Human)", "human arm replaced", P_CELLHINT,
     ["procrustes", "obs_null_ratio"], ["procrustes", "n_types"], ["procrustes", "p_value"], "CellHint"),
    ("T23", "Andrews\n(liver)", "human arm replaced", P_EXACT6,
     ["tests", "a_andrews", "as_the_script_defines_it", "obs_null_stored"], ["tests", "a_andrews", "n_types"],
     ["tests", "a_andrews", "exact", "exact_p"], "Andrews"),
    ("T22", "pan-Census\n(pooled)", "both arms replaced", P_PANCENSUS,
     ["step3_corrected", "permutation_test", "obs_null_ratio"], ["step3_corrected", "n_cell_types"],
     ["step3_corrected", "permutation_test", "p_value"], "pan-Census"),
    ("T24", "MCA × HCA\n(microwell)", "both arms replaced", P_MCA_HCA,
     ["step4", "mca_x_hca", "corrected", "obs_null_ratio"], ["step4", "mca_x_hca", "corrected", "n_types"],
     ["step4", "mca_x_hca", "corrected", "p_value"], "MCA x HCA"),
]
GROUP_COLORS = {"primary": C_BLUE, "mouse arm replaced": C_ORANGE, "human arm replaced": C_TEAL,
                "both arms replaced": C_PURPLE}


def fig4d_replication_summary(ax, figure="Fig 3", panel="(single panel)"):
    """Seven bars of obs/null with n and p on each, grouped by which arm of the primary pair is replaced."""
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch

    bars_data = []
    for row, label, group, path, k_ratio, k_n, k_p, base_key in FIG3_BARS:
        inv = rc.inventory_row(row)
        name = label.replace("\n", " ")
        ratio, _ = rc.read_json(figure, panel, f"{name}: obs/null (bar height)", path, k_ratio, None, row=row)
        n, t_n = rc.read_json(figure, panel, f"{name}: number of matched cell types", path, k_n, "int", row=row)
        # The inventory row says whether the stored p is a bound (a permutation floor) or a value.
        at_floor = inv["raw_p_bound"] == "<="
        p, t_p = rc.read_json(figure, panel, f"{name}: p", path, k_p, "p_floor" if at_floor else "p2g", row=row,
                              note=("printed as the bound it is: the inventory row gives it as a permutation floor "
                                    f"({inv['raw_p_how']})" if at_floor else f"the exact p ({inv['raw_p_how']})"))
        if abs(float(inv["value"]) - ratio) > 5e-7 or abs(float(inv["raw_p"]) - p) > 5e-7 * max(1.0, p / 1e-6) \
                or str(n) != inv["n"]:
            raise SystemExit(f"STOP: {row} read from {path} differs from its row of s13_inventory_closed.csv: "
                             f"{ratio} {n} {p} against {inv['value']} {inv['n']} {inv['raw_p']}")
        status = inv["significance_status"]
        rc.log_value(figure, panel, f"{name}: status that decides the hatching (hatched: {status == HATCH_STATUS})",
                     "(hatching)" if status == HATCH_STATUS else "(no hatching)", rc.INVENTORY,
                     f"significance_status[number={row}]", status, kind="csv_value", row=row,
                     column="significance_status", where={"number": row})
        base = None
        if base_key is not None:
            base, _ = rc.read_json(figure, panel, f"{name}: matched-n primary baseline (segment across the bar)",
                                   P_BASELINES, ["detail", base_key, "baseline", "obs_null"], None)
        bars_data.append(dict(row=row, label=label, group=group, ratio=ratio, n=n, p=p, at_floor=at_floor,
                              t_n=t_n, t_p=t_p, hatched=(status == HATCH_STATUS), base=base))

    # x positions: a gap between groups
    xs, x, prev = [], 0.0, None
    for b in bars_data:
        if prev is not None:
            x += 1.0 if b["group"] == prev else 1.45
        xs.append(x)
        prev = b["group"]
    width = 0.62
    rects = []
    for xi, b in zip(xs, bars_data):
        color = GROUP_COLORS[b["group"]]
        if b["hatched"]:
            r = ax.bar(xi, b["ratio"], width=width, facecolor="white", edgecolor=color, linewidth=0.9, zorder=3,
                       hatch="////")
        else:
            r = ax.bar(xi, b["ratio"], width=width, color=color, edgecolor="white", linewidth=0.5, zorder=3)
        rects.append(r[0])

    # Matched-n baseline on each replication bar: the primary's own obs/null restricted to that bar's matched
    # types, drawn as a segment across the bar. Six segments across seven bars; the primary is its own baseline.
    for rect, b in zip(rects, bars_data):
        if b["base"] is None:
            continue
        half = rect.get_width() * 0.5
        centre = rect.get_x() + rect.get_width() / 2
        ax.plot([centre - half, centre + half], [b["base"]] * 2, color=C_DARKGRAY, lw=1.6, solid_capstyle="butt",
                zorder=6)

    # n and p above each bar
    for rect, b in zip(rects, bars_data):
        p_line = rc.exp_parts(rc.p_floor_exponent(b["p"])) if b["at_floor"] else b["t_p"]
        # every p line at the size of the lines that carry an exponent, so that the seven labels match
        rc.stat_lines(ax, rect.get_x() + rect.get_width() / 2, rect.get_height(), [f"n = {b['t_n']}", p_line],
                      transform=ax.transData, ha="center", va="bottom", dy_pt=3.0, color=C_DARKGRAY,
                      sizes=[rc.FS_LABEL, rc.FS_EXP_BASE])

    ax.set_xticks(xs)
    ax.set_xticklabels([b["label"] for b in bars_data], fontsize=rc.FS_TICK)
    ax.set_xlim(xs[0] - 0.62, xs[-1] + 0.62)
    ax.set_ylabel("Obs/null ratio")
    ax.set_ylim(0, 1.12)

    # Chance at 1.0
    ax.axhline(1.0, color=C_GRAY, linewidth=0.8, linestyle="--", zorder=1)
    ax.annotate("chance (obs/null = 1)", xy=(0, 1.0), xycoords=ax.get_yaxis_transform(), xytext=(3, 2),
                textcoords="offset points", fontsize=rc.FS_TEXT, color=C_GRAY, ha="left", va="bottom")

    # Group brackets and labels under the x tick labels
    groups = []
    for xi, b in zip(xs, bars_data):
        if groups and groups[-1][0] == b["group"]:
            groups[-1][1].append(xi)
        else:
            groups.append((b["group"], [xi]))
    trans = ax.get_xaxis_transform()
    for name, gx in groups:
        x0, x1 = min(gx) - width / 2, max(gx) + width / 2
        ax.annotate("", xy=(x0, 0), xycoords=trans, xytext=(x1, 0), textcoords=trans,
                    arrowprops=dict(arrowstyle="-", color=GROUP_COLORS[name], lw=1.4, shrinkA=0, shrinkB=0,
                                    relpos=(0, 0)), annotation_clip=False).set_visible(False)
        ax.plot([x0, x1], [-0.205, -0.205], transform=trans, color=GROUP_COLORS[name], lw=1.6, clip_on=False,
                solid_capstyle="butt")
        ax.text((x0 + x1) / 2, -0.225, name, transform=trans, ha="center", va="top", fontsize=rc.FS_TEXT,
                color=GROUP_COLORS[name], fontweight="bold")

    # Key, outside the axes
    handles = [Line2D([0], [0], color=C_DARKGRAY, lw=1.6, label="Matched-n primary baseline"),
               Patch(facecolor="white", edgecolor=C_DARKGRAY, hatch="////", label=HATCH_STATUS)]
    ax.legend(handles=handles, loc="lower right", bbox_to_anchor=(1.0, 1.0), ncol=2, fontsize=rc.FS_TEXT,
              frameon=False, handlelength=1.8, columnspacing=1.6, handletextpad=0.5, borderaxespad=0.2)
    clean_spine(ax)
    return ax


# ===================================================================
# Fig S1A: Independent-PCA null distribution
# ===================================================================
def figs1a_indep_pca_null(ax, figure="S1 Fig", panel="A"):
    """Independent-PCA null distribution (1M permutations), drawn into `ax`. Value and p from the file of T05."""
    F = "analysis/independent_pca_sensitivity/independent_pca_results.json"
    null_dist = rc.read_npy(figure, panel, "null distribution of the independent-PCA test (histogram, 120 bins)",
                            "analysis/independent_pca_sensitivity/null_distribution_independent_pca.npy", row="T05")
    obs, t_obs = rc.read_json(figure, panel, "observed Procrustes distance (line and its label)", F,
                              ["procrustes", "distance"], "f1", row="T05")
    # The row carries the ratio to the null median; the source printed comparison_to_joint_pca...obs_null_ratio
    # under the same name, which is permutation_test.obs_null_ratio when present.
    perm = rc.resolve(rc.load_json(F), ["permutation_test"])
    ratio_path = ["permutation_test", "obs_null_ratio"] if "obs_null_ratio" in perm else None
    if ratio_path is None:
        raise SystemExit("STOP: independent_pca_results.json has no permutation_test.obs_null_ratio")
    ratio, t_ratio = rc.read_json(figure, panel, "obs/null of the independent-PCA test", F, ratio_path, "f3", row="T05")
    p, _ = rc.read_json(figure, panel, "p of the independent-PCA test", F, ["permutation_test", "p_value"], "p_floor",
                        row="T05")
    n_perm, t_perm = rc.read_json(figure, panel, "number of permutations", F, ["permutation_test", "n_permutations"],
                                  "comma", row="T05")
    inv = rc.inventory_row("T05")
    if abs(float(inv["value"]) - ratio) > 5e-7 or not rc.is_at_floor(p, n_perm):
        raise SystemExit("STOP: S1 Fig A does not read the value of T05, or its p is not at the permutation floor")

    ax.hist(null_dist, bins=120, color=C_LIGHTGRAY, edgecolor="white", linewidth=0.3, density=True, alpha=0.9, zorder=2)
    ax.axvline(obs, color=C_ORANGE, linewidth=1.5, zorder=5)
    ax.annotate(f"Observed\n({t_obs})", xy=(obs, 0.97), xycoords=ax.get_xaxis_transform(), xytext=(4, 0),
                textcoords="offset points", fontsize=rc.FS_TEXT, color=C_ORANGE, ha="left", va="top")
    # Statistics in the gap between the observed line and the null distribution
    rc.stat_lines(ax, 0.20, 0.60, ["Independent PCA", f"obs/null = {t_ratio}", rc.exp_parts(rc.p_floor_exponent(p)),
                                   f"n = {t_perm} iterations"], ha="left", va="top")
    ax.set_xlabel("Procrustes distance")
    ax.set_ylabel("Density")
    clean_spine(ax)
    return ax


# ===================================================================
# Fig S1B: Joint vs independent PCA ranking scatter
# ===================================================================
def figs1b_ranking_scatter(ax, figure="S1 Fig", panel="B"):
    """Joint-PCA against independent-PCA rank of each type, drawn into `ax`. Content unchanged."""
    sys.path.insert(0, str(rc.ROOT / "src"))
    from cellwarp.figure_style import LABEL_EXPAND, lineage_color, short_name
    F = "analysis/independent_pca_sensitivity/independent_pca_results.json"
    cell_types, joint_ranks = rc.read_json_table(figure, panel, "joint-PCA rank of each type (x of the points)", F,
                                                 ["residuals"], "joint_rank")
    _, indep_ranks = rc.read_json_table(figure, panel, "independent-PCA rank of each type (y of the points)", F,
                                        ["residuals"], "rank")
    rho, t_rho = rc.read_json(figure, panel, "Spearman rho between the two rankings", F,
                              ["comparison_to_joint_pca", "spearman_rho"], "f3", row="T06")
    p, _ = rc.read_json(figure, panel, "p of that rho", F, ["comparison_to_joint_pca", "spearman_p"], None, row="T06")
    mant, exp = f"{p:.1e}".split("e")
    rc.VALUES[-1]["as_drawn"] = f"p = {float(mant):.1f} x 10^{int(exp)}"
    rc.VALUES[-1]["format"] = "mantissa to one decimal times a power of ten"
    n = len(cell_types)

    colors = [lineage_color(ct) for ct in cell_types]
    ax.scatter(joint_ranks, indep_ranks, c=colors, s=28, edgecolors="white", linewidths=0.3, zorder=3, alpha=0.85)
    ax.plot([0, n + 1], [0, n + 1], color=C_LIGHTGRAY, linewidth=0.8, linestyle="--", zorder=1)

    # Label the extremes (the rule of the source). The source set an offset by hand for each label at 5 points;
    # at 8 points the two clusters at the ends of the diagonal have no room beside their points, so their labels
    # stand in a column to the right of the axes with a leader line each.
    column = {  # cell type: y of the label in data units
        "CD8-positive, alpha-beta T cell": 35.2, "endothelial cell": 32.0, "non-classical monocyte": 27.6,
        "epithelial cell": 11.0, "stromal cell": 8.4, "hematopoietic precursor cell": 4.9,
        "hematopoietic stem cell": 0.6,
    }
    near = {"monocyte": (7, -4, "left", "center"), "basal cell": (-3, 5, "left", "bottom")}
    for ct, jr, ir in zip(cell_types, joint_ranks, indep_ranks):
        if abs(jr - ir) > 8 or jr >= 34 or ir >= 34 or jr <= 2 or ir <= 2:
            label = LABEL_EXPAND.get(short_name(ct), short_name(ct))
            if ct in column:
                words = label.split(" ")
                if len(label) > 18:                       # two lines for the long names
                    label = " ".join(words[:1]) + "\n" + " ".join(words[1:])
                ax.annotate(label, xy=(jr, ir), xytext=(n + 2.2, column[ct]), textcoords="data", fontsize=rc.FS_TEXT,
                            ha="left", va="center", color=C_DARKGRAY, linespacing=1.1, annotation_clip=False,
                            arrowprops=dict(arrowstyle="-", color="gray", lw=0.5, shrinkA=1, shrinkB=3))
            else:
                dx, dy, ha, va = near.get(ct, (4, 4, "left", "bottom"))
                ax.annotate(label, xy=(jr, ir), xytext=(dx, dy), textcoords="offset points", fontsize=rc.FS_TEXT, ha=ha,
                            va=va, color=C_DARKGRAY)
    ax.set_xlabel("Joint-PCA rank")
    ax.set_ylabel("Independent-PCA rank")
    ax.set_xlim(0, n + 1)
    ax.set_ylim(0, n + 1)
    ax.set_aspect("equal")
    rc.stat_lines(ax, 0.04, 0.97, [f"ρ = {t_rho}", [f"p = {float(mant):.1f} × 10", ("sup", f"−{abs(int(exp))}")]],
                  ha="left", va="top")
    clean_spine(ax)
    return ax
