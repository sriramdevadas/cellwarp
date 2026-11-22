"""49_build_figS7_matched_scale.py -- copy for the revised figures (engineer brief 9). It draws S4 Fig.

Source:  scripts/49_build_figS7_matched_scale.py
Copied from: commit 8bb6415 (the source was last changed in 4c173c5, 2026-08-09; sha256 e0eb039efc5f...)
The source is not edited and still writes figures/submission/supplementary/figS4_matched_scale_control.{pdf,png}.

Changes made in this copy (brief 9, S4 Fig: the two values and their exact p, and no other change)
  1. main() is draw(ax): it draws into the axes it is given and saves nothing.
  2. The two obs/null values and the two p-values are read from
     analysis/redteam/revision/rv19_exact_p_six_landmarks.json (T17: tests.c_scripts09; T16: tests.d_s4_control).
     The obs/null values are the stored ones the rows carry (as the deposited script defines them); the p is the
     exact one over the 720 relabelings (2/720 and 6/720) in place of the stored p of 10,000 random draws
     (0.0035 and 0.0088). The source read both from the two deposited result files.
  3. The two violins are unchanged: each is the deposited array of 10,000 null draws divided by its median, and
     load_arm() still stops if that median is not the one in the deposited result file. A further check stops the
     build if the obs/null read from rv19 is not the deposited distance over that median.
  4. Text is Arial at 8 points or more (the annotations were 7 and 7.5 points); the p is upright, not mathtext
     italic. The fold difference is still the ratio of the two obs/null values, computed when drawn. The label
     of the dashed line is set in two lines to the right of the second violin.
  5. The legend labels of the two scatter calls, which the source never displayed, are dropped.

Second pass of brief 9 (2026-11-22; PLAN.md, "Brief 9, amendment 1")
  6. The y label starts with a capital letter: "Obs/null ratio". Nothing else is changed.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import revfig_common as rc

FIG = "S4 Fig"
RESULTS_HM = "output/phase2/procrustes_results.json"
NULL_HM = "output/phase2/null_distribution.npy"
RESULTS_HH = "output/phase2/negative_control_v2/negctrl_v2_results.json"
NULL_HH = "output/phase2/negative_control_v2/null_distribution_negctrl_v2.npy"
F_EXACT = "analysis/redteam/revision/rv19_exact_p_six_landmarks.json"

C_BLUE = "#1f77b4"
C_ORANGE = "#ff7f0e"
C_GRAY = "#7f7f7f"


def load_arm(results, null_path, name):
    """Read one arm's observed distance and null median, and the null draws the violin shows.

    The violin is drawn from the .npy, so the median that normalizes it must be the median of that array; that
    is checked rather than assumed (as in the source)."""
    dist, _ = rc.read_json(FIG, "(single panel)", f"{name}: observed distance of the deposited run (checks the "
                           "obs/null read from the exact-p file)", results, ["procrustes", "distance"], None)
    med, _ = rc.read_json(FIG, "(single panel)", f"{name}: median of the deposited null (normalizes the violin)",
                          results, ["permutation_test", "null_distribution_summary", "median"], None)
    null = rc.read_npy(FIG, "(single panel)", f"{name}: the 10,000 null draws of the deposited run (violin, "
                       "divided by their median)", null_path, drawn="(drawn as a violin)")
    if float(np.median(null)) != med:
        raise SystemExit(f"{results}: null_distribution_summary.median is {med!r}, but the median of {null_path} is "
                         f"{float(np.median(null))!r}. The violin and the ratio it is centred on come from different "
                         "data.")
    return dist, med, null


def draw(ax):
    hm_dist, hm_med, hm_null = load_arm(RESULTS_HM, NULL_HM, "Human x Mouse")
    hh_dist, hh_med, hh_null = load_arm(RESULTS_HH, NULL_HH, "Human x Human")
    hm_obs, t_hm = rc.read_json(FIG, "(single panel)", "Human x Mouse, six types: obs/null (diamond and label)", F_EXACT,
                                ["tests", "c_scripts09", "as_the_script_defines_it", "obs_null_stored"], "f3", row="T17")
    hm_p, t_hm_p = rc.read_json(FIG, "(single panel)", "Human x Mouse, six types: exact p (2 of 720 relabelings)",
                                F_EXACT, ["tests", "c_scripts09", "exact", "exact_p"], "p4f", row="T17")
    hh_obs, t_hh = rc.read_json(FIG, "(single panel)", "Human x Human, six types: obs/null (diamond and label)", F_EXACT,
                                ["tests", "d_s4_control", "as_the_script_defines_it", "obs_null_stored"], "f3", row="T16")
    hh_p, t_hh_p = rc.read_json(FIG, "(single panel)", "Human x Human, six types: exact p (6 of 720 relabelings)",
                                F_EXACT, ["tests", "d_s4_control", "exact", "exact_p"], "p4f", row="T16")
    if abs(hm_obs - hm_dist / hm_med) > 1e-12 or abs(hh_obs - hh_dist / hh_med) > 1e-12:
        raise SystemExit("STOP: an obs/null of rv19 is not the deposited distance over the deposited null median")
    hm_norm = hm_null / hm_med
    hh_norm = hh_null / hh_med
    fold = hh_obs / hm_obs
    rc.log_value(FIG, "(single panel)", "fold difference between the two obs/null values (label between the diamonds, "
                 "followed by '-fold')", f"{fold:.2f}", F_EXACT, "tests.d_s4_control.as_the_script_defines_it.obs_null_stored / "
                 "tests.c_scripts09.as_the_script_defines_it.obs_null_stored", fold, kind="ratio", fmt="f2",
                 numerator=["tests", "d_s4_control", "as_the_script_defines_it", "obs_null_stored"],
                 denominator=["tests", "c_scripts09", "as_the_script_defines_it", "obs_null_stored"])

    parts = ax.violinplot([hm_norm, hh_norm], positions=[0, 1], widths=0.6, showmeans=False, showextrema=False,
                          showmedians=False)
    for pc, c in zip(parts["bodies"], [C_BLUE, C_ORANGE]):
        pc.set_facecolor(c)
        pc.set_edgecolor(c)
        pc.set_alpha(0.25)

    ax.scatter([0], [hm_obs], marker="D", s=55, color=C_BLUE, edgecolor="white", linewidth=0.8, zorder=10)
    ax.scatter([1], [hh_obs], marker="D", s=55, color=C_ORANGE, edgecolor="white", linewidth=0.8, zorder=10)

    ax.axhline(1.0, color=C_GRAY, linestyle="--", linewidth=0.8, zorder=1)
    ax.text(1.88, 1.005, "permutation null\n(obs/null = 1.0)", color=C_GRAY, fontsize=rc.FS_TEXT, ha="right",
            va="bottom", linespacing=1.15)

    ax.annotate(f"obs/null = {t_hm}\n{t_hm_p}", xy=(0, hm_obs), xytext=(0 + 0.30, hm_obs - 0.04), ha="left", va="top",
                fontsize=rc.FS_TEXT, color=C_BLUE, fontweight="bold",
                arrowprops=dict(arrowstyle="-", color=C_BLUE, lw=0.5))
    ax.annotate(f"obs/null = {t_hh}\n{t_hh_p}", xy=(1, hh_obs), xytext=(1 + 0.30, hh_obs + 0.04), ha="left",
                va="bottom", fontsize=rc.FS_TEXT, color=C_ORANGE, fontweight="bold",
                arrowprops=dict(arrowstyle="-", color=C_ORANGE, lw=0.5))

    ax.annotate(f"{fold:.2f}-fold", xy=(0.5, (hm_obs + hh_obs) / 2), ha="center", va="center", fontsize=rc.FS_TEXT,
                color="black", fontweight="bold", bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="black", lw=0.5))
    ax.plot([0.05, 0.95], [hm_obs, hh_obs], color="black", linewidth=0.6, zorder=3)

    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Human × Mouse\n(6-type matched scale)", "Human × Human\n(6-type within-species)"],
                       fontsize=rc.FS_TICK)
    ax.set_xlim(-0.6, 1.9)
    ax.set_ylim(0, 1.1)
    ax.set_ylabel("Obs/null ratio")
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)

    ax.text(0.5, 0.03, "Protocol-confounded (different atlases);\nsee S1 Text for the protocol-controlled donor-split "
            "result", transform=ax.transAxes, ha="center", va="bottom", fontsize=rc.FS_TEXT, color=C_GRAY, style="italic")
    return ax
