#!/usr/bin/env python3
"""polish_figS7.py -- copy for the revised figures (engineer brief 9). It draws panels C to F of S1 Fig.

Source:  scripts/polish_figS7.py
Copied from: commit 8bb6415 (the source is unchanged since the first commit, 7ff03f8, 2026-06-17; sha256 2a1aae95a9fe...)
The source is not edited and still writes figures/supplementary/figS7_simulation_study_polished.{pdf,png}.

The four panels are unchanged in content (brief 9 changes panel A of S1 Fig only). Changes made in this copy
  1. main() is four functions, one per panel, each drawing into the axes it is given: panel_power() (S1 Fig C),
     panel_recovery() (D), panel_stability() (E), panel_null_calibration() (F). Nothing is saved here. The old
     titles "A.  Detection power" to "D.  Null calibration" lose their letters, which the submitted assembly
     redacted from the finished PDF and replaced; the words of the titles stay.
  2. Text is Arial at 8 points or more (annotations were 6.5 points, and the page was then scaled to 81%). The
     logarithmic x axis of panel E is labelled with plain numbers (100; 1,000) in place of powers of ten. In
     panel C the annotation "real data signal" stands lower, under the key. Axis ranges and keys are the
     source's; in panel D that range leaves the means at signal 0.5 and 1.0 below the axis, as submitted.
  3. Values the source typed that a result file holds are read from it: the obs/null of the real data in panel C
     (REAL_OBS_NULL = 0.522 in the source) from simulation_results.json, calibration.real_obs_null_target; the
     numbers of types and of cells per type in the keys from the entries themselves.
  4. Typed in the source and kept as typed, because no result file of the simulation holds them: "~200
     cells/type" and the line at 200 in panel E; "real replication rho ~ 0.15" and the line at 0.15 in panel E;
     "alpha = 0.05" and "(expected: 5.0%)" in panels C and F. RESULTS_brief9.md lists them.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import revfig_common as rc

FIG = "S1 Fig"
F_SIM = "analysis/simulation_study/simulation_results.json"

# colour-blind-safe palette of the source
C_BLUE = "#3574B0"
C_ORANGE = "#E8820E"
C_TEAL = "#00897B"
C_PURPLE = "#9467bd"
C_GRAY = "#757575"


def _real_signal(panel):
    v, _ = rc.read_json(FIG, panel, "calibrated signal of the real data (dashed vertical line)", F_SIM,
                        ["calibration", "estimated_real_signal"], None)
    return v


def panel_power(ax, panel="C"):
    """Detection rate against signal strength, by number of types."""
    power = rc.resolve(rc.load_json(F_SIM), ["power_curve"])
    n_types = sorted({r["n_types"] for r in power})
    type_colors = dict(zip(n_types, [C_BLUE, C_ORANGE, C_TEAL]))
    for nt in n_types:
        idx, det = rc.read_json_table(FIG, panel, f"detection rate at each signal strength, {nt} types (line)", F_SIM,
                                      ["power_curve"], "detection_rate", where={"n_types": nt})
        sigs = [power[i]["signal_strength"] for i in idx]
        ax.plot(sigs, det, "o-", color=type_colors[nt], markersize=4, linewidth=1.5, label=f"n = {nt} types")
    real_signal = _real_signal(panel)
    _, t_obs = rc.read_json(FIG, panel, "obs/null of the real data that the signal was calibrated to (annotation)",
                            F_SIM, ["calibration", "real_obs_null_target"], "f3")
    ax.axvline(real_signal, color="0.45", ls="--", lw=1, alpha=0.7)
    ann_ha = "left" if real_signal < 5 else "right"
    ann_x = real_signal + (0.3 if ann_ha == "left" else -0.3)
    # below the key, which at 8 points reaches down to the middle of the panel
    ax.annotate(f"real data signal\nobs/null = {t_obs}", xy=(ann_x, 0.24), fontsize=rc.FS_TEXT, color="0.35", ha=ann_ha,
                va="center")
    ax.axhline(0.05, color=C_GRAY, ls=":", lw=0.8, alpha=0.6, label="α = 0.05")
    ax.set_xlabel("Signal strength")
    ax.set_ylabel("Detection rate (p < 0.05)")
    ax.set_xlim(-0.5, 10.5)
    ax.set_ylim(-0.05, 1.08)
    ax.legend(loc="center right", frameon=False, fontsize=rc.FS_TEXT, borderaxespad=0.3)
    ax.set_title("Detection power", fontweight="bold", loc="left")
    return ax


def panel_recovery(ax, panel="D"):
    """Recovery of the planted ranking against signal strength, by cells per type (mean and sd)."""
    recovery = rc.resolve(rc.load_json(F_SIM), ["ranking_recovery"])
    n_cells = sorted({r["n_cells_per_type"] for r in recovery})
    cell_colors = dict(zip(n_cells, [C_ORANGE, C_BLUE, C_TEAL, C_PURPLE]))
    for nc in n_cells:
        idx, rhos = rc.read_json_table(FIG, panel, f"mean recovery at each signal strength, {nc} cells per type (points)",
                                       F_SIM, ["ranking_recovery"], "mean_rho", where={"n_cells_per_type": nc})
        _, stds = rc.read_json_table(FIG, panel, f"sd of the recovery at each signal strength, {nc} cells per type (bars)",
                                     F_SIM, ["ranking_recovery"], "std_rho", where={"n_cells_per_type": nc})
        sigs = [recovery[i]["signal_strength"] for i in idx]
        ax.errorbar(sigs, rhos, yerr=stds, fmt="o-", color=cell_colors[nc], markersize=4, linewidth=1.5, capsize=2,
                    label=f"{nc} cells/type")
    ax.axvline(_real_signal(panel), color="0.45", ls="--", lw=1, alpha=0.7)
    ax.set_xlabel("Signal strength")
    ax.set_ylabel("Spearman ρ (planted vs recovered)")
    ax.set_xlim(-0.5, 10.5)
    # The y range of the source is kept. The means at signal 0.5 and 1.0 are negative (-0.30 to -0.54) and lie
    # below it, as in the submitted panel.
    ax.set_ylim(-0.15, 1.08)
    ax.legend(loc="lower right", bbox_to_anchor=(0.92, 0.02), frameon=False, fontsize=rc.FS_TEXT, labelspacing=0.25)
    ax.set_title("Ranking recovery", fontweight="bold", loc="left")
    return ax


def panel_stability(ax, panel="E"):
    """Test-retest agreement of the ranking against cells per type."""
    _, nc_vals = rc.read_json_table(FIG, panel, "cells per type of each point", F_SIM, ["stability"], "n_cells_per_type")
    _, m_rhos = rc.read_json_table(FIG, panel, "mean test-retest rho (line)", F_SIM, ["stability"], "mean_rho")
    _, ci_lo = rc.read_json_table(FIG, panel, "lower end of the interval (band)", F_SIM, ["stability"], "ci_lower")
    _, ci_hi = rc.read_json_table(FIG, panel, "upper end of the interval (band)", F_SIM, ["stability"], "ci_upper")
    ax.fill_between(nc_vals, ci_lo, ci_hi, alpha=0.20, color=C_BLUE)
    ax.plot(nc_vals, m_rhos, "o-", color=C_BLUE, markersize=5, linewidth=1.5)

    # the two reference lines and their labels are typed in the source and kept as typed
    ax.axvline(200, color="0.45", ls="--", lw=1, alpha=0.7)
    ax.annotate("real sample size\n(~200 cells/type)", xy=(200 * 1.1, 0.5), fontsize=rc.FS_TEXT, color="0.35", ha="left",
                va="center")
    ax.axhline(0.15, color=C_ORANGE, ls=":", lw=1, alpha=0.7)
    ax.annotate("real replication\nρ ≈ 0.15", xy=(max(nc_vals), 0.15), xytext=(0, -3), textcoords="offset points",
                fontsize=rc.FS_TEXT, color=C_ORANGE, ha="right", va="top")
    ax.set_xlabel("Cells per type")
    ax.set_ylabel("Test-retest Spearman ρ")
    ax.set_xscale("log")
    # plain numbers on the logarithmic axis: the default labels (10 with a raised exponent) are mathtext, whose
    # exponent would be smaller than 8 points
    from matplotlib.ticker import FuncFormatter, NullFormatter
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _pos: f"{int(round(v)):,}"))
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_ylim(-0.15, 1.08)
    ax.set_title("Ranking stability", fontweight="bold", loc="left")
    return ax


def panel_null_calibration(ax, panel="F"):
    """Observed p-values under the null against uniform quantiles."""
    p_values = rc.read_json_series(FIG, panel, "the 1,000 p-values under the null (points, sorted)", F_SIM,
                                   ["null_calibration", "p_values"])
    p_sorted = np.sort(p_values)
    n = len(p_sorted)
    expected = (np.arange(1, n + 1) - 0.5) / n
    ax.scatter(expected, p_sorted, s=6, alpha=0.35, color=C_BLUE, edgecolors="none")
    ax.plot([0, 1], [0, 1], "k--", lw=1, label="Ideal (uniform)")
    ax.set_xlabel("Expected quantile (uniform)")
    ax.set_ylabel("Observed p-value")
    ax.set_xlim(-0.03, 1.03)
    ax.set_ylim(-0.03, 1.03)
    ax.set_aspect("equal")
    rej, t_rej = rc.read_json(FIG, panel, "share of null replicates rejected at 0.05 (annotation)", F_SIM,
                              ["null_calibration", "rejection_rate_05"], "pct1")
    ax.annotate(f"α = 0.05 rejection: {t_rej}\n(expected: 5.0%)", xy=(0.05, 0.94), fontsize=rc.FS_TEXT, va="top")
    ax.legend(loc="lower right", fontsize=rc.FS_TEXT, frameon=False)
    ax.set_title("Null calibration", fontweight="bold", loc="left")
    return ax
