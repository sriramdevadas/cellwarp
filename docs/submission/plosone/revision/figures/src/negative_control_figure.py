"""negative_control_figure.py -- copy for the revised figures (engineer brief 9). It draws panel E of S2 Fig.

Source:  analysis/expanded_negative_controls/negative_control_figure.py
Copied from: commit 8bb6415 (the source is unchanged since the first commit, 7ff03f8, 2026-06-17; sha256 2fc83cb09d41...)
The source is not edited and still writes figures/supplementary/negative_control_distributions.{pdf,png}.

The panel is unchanged in content (brief 9). Changes made in this copy
  1. main() is draw(ax): it draws into the axes it is given and saves nothing (the submitted assembly placed the
     saved PDF on the page and scaled it).
  2. Text is Arial at 8 points or more. The tick labels are upright under their violins instead of rotated by
     30 degrees; the title is 9 point bold and the y label 9 point (12 and 11 point in the source, before the
     page was scaled down).
  3. seaborn is no longer imported: its one use, despine(), is replaced by hiding the two spines.
  4. Everything drawn is read through revfig_common (figure_values.json): the two tables of
     analysis/expanded_negative_controls/, the primary result file and its null draws, as in the source. The
     random sample of 500 null ratios and the jitter use the source's generator and seed (RandomState(42)), in
     the source's order of calls.
  5. Fourth pass of brief 10A (2026-12-10, Part 5; item s of amendment 3 of the brief 10A block of PLAN.md): the
     last lines of the note in the panel. The source prints "(see Methods," and, on a line of its own,
     " Expanded negative controls)"; this copy prints "(see S1 Text)". No version of the PLOS ONE manuscript, of
     S1 Text or of S2 Text has held that heading (Part C of TISSUE_PAIR_LOOKUP.md of 9 December), and the control
     is now described in S1 Text, section 15. Nothing else of the call changes: the two lines above it, the
     position, the size and the box of the note are those of the source, and no value of the panel changes.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import revfig_common as rc

FIG, PANEL = "S2 Fig", "E"
F_WITHIN = "analysis/expanded_negative_controls/within_species_pairs.csv"
F_SELF = "analysis/expanded_negative_controls/self_comparison_results.csv"
CROSS_SPECIES_RESULTS = "output/phase2/scaled_35types/procrustes_results_35.json"
CROSS_SPECIES_NULL = "output/phase2/scaled_35types/null_distribution_35.npy"


def draw(ax):
    within = rc.read_csv_column(FIG, PANEL, "obs/null of each within-species tissue pair (violin and points)", F_WITHIN,
                                "obs_to_null_ratio")
    selfc = rc.read_csv_column(FIG, PANEL, "obs/null of each self-comparison (violin and points)", F_SELF,
                               "obs_to_null_ratio")
    xsp_distance, _ = rc.read_json(FIG, PANEL, "cross-species observed distance (numerator of the star)",
                                   CROSS_SPECIES_RESULTS, ["procrustes", "distance"], None)
    xsp_null_median, _ = rc.read_json(FIG, PANEL, "median of the cross-species null (denominator of the star and of "
                                      "the null violin)", CROSS_SPECIES_RESULTS,
                                      ["permutation_test", "null_distribution_summary", "median"], None)
    xsp_ratio = xsp_distance / xsp_null_median
    xsp_null = rc.read_npy(FIG, PANEL, "cross-species null draws (violin of 500 sampled ratios)", CROSS_SPECIES_NULL,
                           drawn="(drawn as a violin)")

    rng = np.random.RandomState(42)
    colors = {
        "Permutation\nnull": "#bdbdbd",
        "Within-species\ntissue pairs": "#fc8d62",
        "Cross-species\n(primary)": "#e41a1c",
        "Self-comparison\n(random split)": "#66c2a5",
    }
    cat_order = list(colors)
    null_median = float(np.median(xsp_null))
    null_ratios = xsp_null / null_median
    null_sample = rng.choice(null_ratios, size=500, replace=False)
    datasets = {
        "Permutation\nnull": null_sample,
        "Within-species\ntissue pairs": within,
        "Cross-species\n(primary)": np.array([xsp_ratio]),
        "Self-comparison\n(random split)": selfc,
    }
    for i, cat in enumerate(cat_order):
        data = datasets[cat]
        if len(data) > 5:
            parts = ax.violinplot(data, positions=[i], showmedians=True, showextrema=False, widths=0.6)
            for pc in parts["bodies"]:
                pc.set_facecolor(colors[cat])
                pc.set_alpha(0.6)
            parts["cmedians"].set_color("black")
            parts["cmedians"].set_linewidth(1.5)
        jitter = rng.uniform(-0.25, 0.25, size=len(data))
        if cat == "Permutation\nnull":
            ax.scatter([i], [np.median(data)], color="black", s=30, zorder=5, marker="D")
        elif cat == "Cross-species\n(primary)":
            ax.scatter([i], data, color=colors[cat], s=200, zorder=5, marker="*", edgecolors="black", linewidths=0.8)
        else:
            ax.scatter(i + jitter, data, color=colors[cat], s=50, alpha=0.75, zorder=4, edgecolors="white",
                       linewidths=0.4)
    ax.axhline(y=1.0, color="gray", linestyle="--", linewidth=0.8, alpha=0.5)
    ax.text(3.55, 1.0, "random", fontsize=rc.FS_TEXT, color="gray", va="center")
    ax.axhline(y=xsp_ratio, color="#e41a1c", linestyle=":", linewidth=0.8, alpha=0.5)
    ax.set_ylabel("Procrustes distance / null median\n(lower = more coherent)")
    ax.set_title("Within-species negative control: coherence hierarchy", fontweight="bold")

    n_as_strong = int(np.sum(within <= xsp_ratio))
    frac = n_as_strong / len(within) * 100
    rc.log_value(FIG, PANEL, "within-species pairs at or below the cross-species ratio (annotation)",
                 f"{n_as_strong}/{len(within)} pairs ({frac:.0f}%)", F_WITHIN,
                 "number of rows whose obs_to_null_ratio is at or below procrustes.distance / "
                 "null_distribution_summary.median of procrustes_results_35.json", n_as_strong, kind="csv_count_le_ratio",
                 column="obs_to_null_ratio", ratio_file=CROSS_SPECIES_RESULTS,
                 numerator=["procrustes", "distance"],
                 denominator=["permutation_test", "null_distribution_summary", "median"], total=int(len(within)))
    ax.text(0.98, 0.97, f"Within-species: {n_as_strong}/{len(within)} pairs ({frac:.0f}%)\nmore coherent than "
            "cross-species\n(see S1 Text)", transform=ax.transAxes, fontsize=rc.FS_TEXT,
            va="top", ha="right", bbox=dict(boxstyle="round,pad=0.3", facecolor="lightyellow", alpha=0.8))
    ax.set_xticks(range(len(cat_order)))
    ax.set_xticklabels([f"{cat}\nn={len(datasets[cat])}" for cat in cat_order], fontsize=rc.FS_TICK)
    ax.set_xlim(-0.5, len(cat_order) - 0.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    return ax
