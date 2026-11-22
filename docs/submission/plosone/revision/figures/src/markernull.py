#!/usr/bin/env python3
"""markernull.py -- copy for the revised figures (engineer brief 9). It draws S5 Fig.

Source:  analysis/sensitivity_analyses/markernull.py
Copied from: commit 8bb6415 (the source was last changed in ea45032, 2026-08-07; sha256 c584aaa202a7...)
The source is not edited. It is an analysis script that also draws its figure; nothing of the analysis is run here.

Changes made in this copy (brief 9, S5 Fig)
  1. Only the figure block of main() is kept (its lines 189 to 224), as two functions that draw into the axes
     they are given: panel_a() and panel_b(). Everything that computes the nulls (the anchors, the Ward sweep,
     the correlation-linkage runs, S10 Table, the result file) is removed. No file is written here.
  2. Panel A shows both clusterings at every K from 1 to 20, read from
     analysis/redteam/revision/rv2_partition_structure.json, step2_sweep.ward and step2_sweep.correlation (T108,
     T109). The source drew the Ward sweep for K = 1 to 16 from the values it had just computed. A point is filled
     when its p is below 0.05 and open when it is not. The dashed vertical line and the note "p>=0.05 at K=15"
     are not drawn: the marks say it for every K of both sweeps. The y label no longer names colours.
  3. Panel A's check, reported by the build: the two K = 15 points against the values of T67 and T70
     (analysis/sensitivity_analyses/markernull_results.json, ward_sweep.15 and correlation_linkage.15) at the
     printed precision (three decimals for obs/null, two significant digits for p).
  4. Panel B, content unchanged. The per-type residual is read from
     output/phase2/scaled_35types/residuals_ranked.csv; the marker-distinctness of a type (mean Euclidean
     distance of its species-averaged centroid to those of the other types) is computed from the two centroid
     tables exactly as the source computes it (its lines 92 to 94, 141 and 142), because no file stores it. The
     rho and p of the title are read from markernull_results.json, monotonicity (T68), and the build stops if the
     points drawn do not return them.
  5. Text is Arial at 8 points or more (the note and the key were 6 and 7 points; the source used DejaVu Sans).
     Panel letters are separate bold letters, as in the other figures; the titles keep their words. The title
     of panel B is set in three lines and its x label in two.

Second pass of brief 9 (2026-11-22; PLAN.md, "Brief 9, amendment 1")
  6. Axis labels start with a capital letter: "Cluster granularity K (marker-similarity groups)" and "Obs/null
     (lower = stronger)" in panel A, "Marker-distinctness (mean dist. to other types)" in panel B. Nothing else
     is changed.
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import pandas as pd
from scipy import stats
from scipy.spatial.distance import pdist, squareform

import revfig_common as rc

FIG = "S5 Fig"
F_RV2 = "analysis/redteam/revision/rv2_partition_structure.json"
F_MARKER = "analysis/sensitivity_analyses/markernull_results.json"
SCALED = "output/phase2/scaled_35types"
C_WARD, C_CORR = "#2c3e8c", "#b8621b"


def panel_a(ax):
    """obs/null against the number of marker-similarity groups K, both clusterings, K = 1 to 20."""
    from matplotlib.lines import Line2D
    report = {}
    series = {}
    for key, name, row in (("ward", "Ward linkage", "T108"), ("correlation", "correlation linkage", "T109")):
        _, ks = rc.read_json_table(FIG, "A", f"{name}: K of each point", F_RV2, ["step2_sweep", key], "K_requested", row=row)
        _, ratio = rc.read_json_table(FIG, "A", f"{name}: obs/null at each K (points and line)", F_RV2,
                                      ["step2_sweep", key], "obs_null", row=row)
        _, pv = rc.read_json_table(FIG, "A", f"{name}: p at each K (filled when below 0.05, open when not)", F_RV2,
                                   ["step2_sweep", key], "p", row=row)
        if list(ks) != list(range(1, 21)):
            raise SystemExit(f"STOP: the {key} sweep of rv2 is not K = 1 to 20")
        series[key] = (ks, ratio, pv)
    for key, color, marker, name in (("ward", C_WARD, "o", "Ward linkage"), ("correlation", C_CORR, "s", "Correlation linkage")):
        ks, ratio, pv = series[key]
        ax.plot(ks, ratio, "-", color=color, lw=1.3, zorder=3)
        sig = pv < 0.05
        ax.scatter(ks[sig], ratio[sig], s=30, marker=marker, facecolors=color, edgecolors=color, linewidths=1.1, zorder=4)
        ax.scatter(ks[~sig], ratio[~sig], s=30, marker=marker, facecolors="white", edgecolors=color, linewidths=1.1, zorder=4)
    ax.axhline(1.0, ls=":", c="gray", lw=0.8)
    k1, t_k1 = rc.read_json(FIG, "A", "obs/null at K = 1, the unrestricted null (key)", F_RV2,
                            ["step2_sweep", "ward", {"K_requested": 1}, "obs_null"], "f3", row="T108")
    ax.scatter([1], [k1], s=95, facecolors="none", edgecolors="green", lw=1.5, zorder=5)
    ax.set_xlabel("Cluster granularity K (marker-similarity groups)")
    ax.set_ylabel("Obs/null (lower = stronger)")
    ax.set_title("Coherence vs marker-similarity-null granularity", loc="left")
    ax.set_xticks(list(range(1, 21)))
    ax.set_ylim(0.45, 1.05)
    handles = [Line2D([0], [0], color=C_WARD, marker="o", ms=5, lw=1.3, label="Ward linkage"),
               Line2D([0], [0], color=C_CORR, marker="s", ms=5, lw=1.3, label="Correlation linkage"),
               Line2D([0], [0], color="#555", marker="o", ms=5, lw=0, mfc="#555", label="filled: p < 0.05"),
               Line2D([0], [0], color="#555", marker="o", ms=5, lw=0, mfc="white", label="open: p ≥ 0.05"),
               Line2D([0], [0], color="green", marker="o", ms=8, lw=0, mfc="none", mew=1.5,
                      label=f"K = 1: unrestricted ({t_k1})")]
    ax.legend(handles=handles, fontsize=rc.FS_TEXT, loc="upper left", bbox_to_anchor=(0.0, -0.20), ncol=3, frameon=False,
              handlelength=1.6, columnspacing=1.2, labelspacing=0.3)

    # the check the brief asks for: the two K = 15 points against T67 and T70, at the printed precision
    for key, stored_path, row in (("ward", ["ward_sweep", "15"], "T67"), ("correlation", ["correlation_linkage", "15"], "T70")):
        ks, ratio, pv = series[key]
        r15, p15 = float(ratio[14]), float(pv[14])
        s_r = rc.resolve(rc.load_json(F_MARKER), stored_path + ["obs_null_100k"])
        s_p = rc.resolve(rc.load_json(F_MARKER), stored_path + ["p_100k"])
        report[row] = {"linkage": key, "rv2_obs_null": r15, "rv2_p": p15, "row_file_obs_null": s_r, "row_file_p": s_p,
                       "obs_null_equal_at_3_decimals": f"{r15:.3f}" == f"{s_r:.3f}",
                       "p_equal_at_2_significant_digits": f"{p15:.2g}" == f"{s_p:.2g}",
                       "equal_exactly": bool(r15 == s_r and p15 == s_p)}
    return report


def panel_b(ax):
    """Per-type residual against marker-distinctness. Content unchanged."""
    F_RES = f"{SCALED}/residuals_ranked.csv"
    saved = np.load(rc.ROOT / SCALED / "pca_centroids_35.npz", allow_pickle=True)
    cell_types = list(saved["cell_types"])
    res = rc.load_csv(F_RES).set_index("cell_type").loc[cell_types]
    resid_mag = res["residual_magnitude"].values
    rc.read_csv_column(FIG, "B", "Procrustes residual of each type (y of the points)", F_RES, "residual_magnitude")
    hc = pd.read_csv(rc.ROOT / SCALED / "centroids_human_35.csv", index_col=0).loc[cell_types].values
    mc = pd.read_csv(rc.ROOT / SCALED / "centroids_mouse_35.csv", index_col=0).loc[cell_types].values
    G_avg = 0.5 * (hc + mc)                                # species-averaged marker profile per type
    D = squareform(pdist(G_avg, metric="euclidean"))
    np.fill_diagonal(D, np.nan)
    distinct = np.nanmean(D, axis=1)
    rho_s, t_rho = rc.read_json(FIG, "B", "Spearman rho of residual with marker-distinctness (title)", F_MARKER,
                                ["monotonicity", "spearman_rho"], "signed3", row="T68")
    p_s, t_p = rc.read_json(FIG, "B", "p of that rho (title)", F_MARKER, ["monotonicity", "spearman_p"], "f2", row="T68")
    n_types, t_n = rc.read_csv_column(FIG, "B", "number of cell types (title)", F_RES, "cell_type", op="count", fmt="int")
    rho, prho = stats.spearmanr(resid_mag, distinct)
    if abs(rho - rho_s) > 1e-9 or abs(prho - p_s) > 1e-9:
        raise SystemExit(f"STOP: the points of S5 Fig B give rho {rho!r}, p {prho!r}; the stored values are {rho_s!r}, {p_s!r}")
    rc.log_value(FIG, "B", "marker-distinctness of each type (x of the points)", "(drawn, not printed)",
                 f"{SCALED}/centroids_human_35.csv; {SCALED}/centroids_mouse_35.csv",
                 "mean Euclidean distance of the species-averaged centroid of a type to those of the other 34 types",
                 rc.array_summary(distinct), kind="computed_from_centroids",
                 note="no file stores these 35 values; they are computed when the panel is drawn exactly as "
                      "analysis/sensitivity_analyses/markernull.py computes them, and with the stored residuals they "
                      "return the stored rho and p to 1e-9")
    ax.scatter(distinct, resid_mag, s=26, c="#34495e", alpha=0.85, edgecolors="white", lw=0.4)
    ax.set_xlabel("Marker-distinctness\n(mean dist. to other types)", linespacing=1.15)
    ax.set_ylabel("Procrustes residual (per type)")
    ax.set_title(f"Per-type residual vs\nmarker-distinctness\nSpearman \u03c1 = {t_rho}, p = {t_p}, n = {t_n}", loc="left",
                 linespacing=1.2)
    return ax
