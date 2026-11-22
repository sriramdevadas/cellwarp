#!/usr/bin/env python3
"""56_add_figs2_panel_f.py -- copy for the revised figures (engineer brief 9). It draws panel F of S2 Fig.

Source:  scripts/56_add_figs2_panel_f.py
Copied from: commit 8bb6415 (the source was last changed in fb25fab, 2026-08-08; sha256 c8dd17e345c3...)
The source is not edited and still appends its panel to figures/submission/supplementary/figS2_....pdf.

Changes made in this copy (brief 9, S2 Fig F: every value, p and mark from the file its row names)
  1. build_panel_f_pdf() and assemble_combined_pdf() are replaced by draw(axes, ...): the seven small panels are
     drawn into axes given by build_submission_figures.py, on the page of S2 Fig, at the size they are printed.
     Nothing is written to /tmp and no PDF is rewritten.
  2. No typed values. The source carried obs, obs/null, p and n of all seven panels as literals in DATASETS and
     DIAGNOSTIC. Here each is read from the file its row of s13_inventory_closed.csv names:
        Sun 2023 (T19), PanSci (T20), CellHint (T21)   the deposited result files, procrustes.*
        pan-Census (T22)       analysis/redteam/revision/rv10_pan_census_rebuild.json, step3_corrected
        Andrews (T23)          analysis/redteam/revision/rv19_exact_p_six_landmarks.json, tests.a_andrews
        MCA x HCA (T24)        analysis/redteam/revision/rv9_hca_mca_rebuild.json, step4.mca_x_hca.corrected
        HCA x Tabula Sapiens (T90)  rv19_exact_p_six_landmarks.json, tests.b_within_human_control
     and the build stops if a value read differs from its row.
  3. The histogram of each panel is the null of the run its row carries:
        T19, T20, T21   the deposited arrays of 10,000 draws, as in the source;
        T23, T90        the distances of all 720 relabelings of six landmarks, stored in rv19 (the exact null
                        that the exact p is computed from), in place of 10,000 random draws of the deposited runs;
        T24             the 10,000 draws RV9's run of the deposited script left in its working folder
                        (data/revision/rv9/out_script14/null_distribution.npy, which git ignores), used only if
                        its median is the null median RV9 stored; otherwise no histogram;
        T22             no histogram: RV10 stored the null median and not the draws, and they are not on disk.
                        The panel shows the observed distance and the null median as lines and says so.
  4. Marks. The stars follow from the p read (the source's rule: *** p <= 0.0001, ** p <= 0.01, * p <= 0.05,
     n.s. otherwise). The orange frame and amber histogram, which meant "failure (does not replicate)", now mark
     a panel whose row has the status "significant before correction only" (PLAN.md, brief 9, the rule of the
     hatching of Fig 3). The key says so; "Success" and "Failure" are gone from it. The within-human
     diagnostic keeps its dashed frame and lighter histogram; the colour of its frame follows its row (T90) by
     the same rule, where the source drew it in slate.
  5. A p at a permutation floor is printed as the bound it is, with the exponent as a raised Arial text object;
     an exact p is printed to two significant digits.
  6. Text is Arial at 8 points or more (tick labels were 6 points, labels and annotations 7).

Second pass of brief 9 (2026-11-22; PLAN.md, "Brief 9, amendment 1")
  7. pan-Census (T22) has its histogram: the 10,000 draws of the corrected run, stored by the third repeat
     (analysis/redteam/revision/rv10_pan_census_null_draws.npy). MCA x HCA (T24) reads the tracked copy of RV9's
     draws (analysis/redteam/revision/rv9_mca_hca_null_draws.npy), which is byte for byte the working file it read
     before. For both the build stops if the median of the draws is not the null median the result file stores.
     The branch that drew a panel without a histogram is removed, and with it the dashed line and the printed
     value of the null median in the pan-Census panel. Item 3 above describes T22 and T24 as they were.
  8. The stars after the p-values are removed from all seven panels (sig_marker() is gone); the frame carries the
     status. Item 4 above describes the stars as they were.
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import revfig_common as rc

FIG, PANEL = "S2 Fig", "F"
HATCH_STATUS = "significant before correction only"
F_EXACT6 = "analysis/redteam/revision/rv19_exact_p_six_landmarks.json"
F_RV10 = "analysis/redteam/revision/rv10_pan_census_rebuild.json"
F_RV9 = "analysis/redteam/revision/rv9_hca_mca_rebuild.json"
RV9_DRAWS = "analysis/redteam/revision/rv9_mca_hca_null_draws.npy"          # second pass: the tracked copy
RV10_DRAWS = "analysis/redteam/revision/rv10_pan_census_null_draws.npy"     # second pass: the third repeat

# Colours of the source (no red-green pair)
COLOR_DEFAULT = "#2C7A7B"   # muted teal: the frame of a panel with no mark
COLOR_MARKED = "#C05621"    # burnt orange: significant before correction only
COLOR_DIAG = "#4A5568"      # slate: the connector and label of the diagnostic
COLOR_OBS = "#1A202C"
COLOR_HIST = "#A0AEC0"
COLOR_HIST_M = "#FBD38D"
COLOR_HIST_D = "#CBD5E0"


def _proc(path_json, npy):
    return dict(file=path_json, obs=["procrustes", "distance"], ratio=["procrustes", "obs_null_ratio"],
                p=["procrustes", "p_value"], n=["procrustes", "n_types"], null=("npy", npy))


DATASETS = [
    dict(key="sun", title="Sun et al. 2023", row="T19",
         **_proc("output/validation/sun2023_replication_expanded/sun2023_expanded.json",
                 "output/validation/sun2023_replication_expanded/null_distribution.npy")),
    dict(key="pansci", title="PanSci", row="T20",
         **_proc("output/validation/pansci_replication/pansci_replication.json",
                 "output/validation/pansci_replication/null_distribution.npy")),
    dict(key="cellhint", title="CellHint", row="T21",
         **_proc("output/validation/cellhint_replication/cellhint_replication.json",
                 "output/validation/cellhint_replication/null_distribution.npy")),
    dict(key="pancensus", title="pan-Census", row="T22", file=F_RV10,
         obs=["step3_corrected", "procrustes", "distance"],
         ratio=["step3_corrected", "permutation_test", "obs_null_ratio"],
         p=["step3_corrected", "permutation_test", "p_value"], n=["step3_corrected", "n_cell_types"],
         null=("checked_npy", RV10_DRAWS, ["step3_corrected", "permutation_test", "null_median"],
               "stored by rv10_pan_census_null_draws.py (brief 9, second pass, the third repeat)")),
    dict(key="andrews", title="Andrews et al.", row="T23", file=F_EXACT6,
         obs=["tests", "a_andrews", "observed", "procrustes_align_distance"],
         ratio=["tests", "a_andrews", "as_the_script_defines_it", "obs_null_stored"],
         p=["tests", "a_andrews", "exact", "exact_p"], n=["tests", "a_andrews", "n_types"],
         null=("json", ["tests", "a_andrews", "distances_of_the_720_relabelings_in_itertools_order"])),
    dict(key="mca_hca", title="MCA × HCA", row="T24", file=F_RV9,
         obs=["step4", "mca_x_hca", "corrected", "distance"], ratio=["step4", "mca_x_hca", "corrected", "obs_null_ratio"],
         p=["step4", "mca_x_hca", "corrected", "p_value"], n=["step4", "mca_x_hca", "corrected", "n_types"],
         null=("checked_npy", RV9_DRAWS, ["step4", "mca_x_hca", "corrected", "null_median"],
               "a tracked copy, byte for byte, of the draws that RV9's run of the deposited script left in its "
               "working folder (rv9_mca_hca_null_draws.json)")),
]
DIAGNOSTIC = dict(key="hca_ts", title="HCA × Tabula Sapiens", subtitle="(within-human diagnostic)", row="T90",
                  file=F_EXACT6, obs=["tests", "b_within_human_control", "observed", "procrustes_align_distance"],
                  ratio=["tests", "b_within_human_control", "as_the_script_defines_it", "obs_null_stored"],
                  p=["tests", "b_within_human_control", "exact", "exact_p"], n=["tests", "b_within_human_control", "n_types"],
                  null=("json", ["tests", "b_within_human_control", "distances_of_the_720_relabelings_in_itertools_order"]))
NOTES = {}


def plot_mini_panel(ax, ds, is_diagnostic=False):
    row = ds["row"]
    inv = rc.inventory_row(row)
    name = ds["title"]
    obs, _ = rc.read_json(FIG, PANEL, f"{name}: observed Procrustes distance (line)", ds["file"], ds["obs"], None, row=row)
    ratio, t_ratio = rc.read_json(FIG, PANEL, f"{name}: obs/null", ds["file"], ds["ratio"], "f3", row=row)
    at_floor = inv["raw_p_bound"] == "<="
    p, t_p = rc.read_json(FIG, PANEL, f"{name}: p", ds["file"], ds["p"], "p_floor" if at_floor else "p2g", row=row,
                          note=("printed as the bound it is: the inventory row gives it as a permutation floor"
                                if at_floor else f"{inv['raw_p_how']}"))
    n, t_n = rc.read_json(FIG, PANEL, f"{name}: number of matched cell types (title)", ds["file"], ds["n"], "int", row=row)
    if abs(float(inv["value"]) - ratio) > 5e-7 or abs(float(inv["raw_p"]) - p) > 5e-7 or str(n) != inv["n"]:
        raise SystemExit(f"STOP: {row} read from {ds['file']} differs from its row of s13_inventory_closed.csv")
    status = inv["significance_status"]
    marked = status == HATCH_STATUS
    rc.log_value(FIG, PANEL, f"{name}: status that decides the frame (orange frame: {marked})",
                 "(orange frame)" if marked else "(teal frame)", rc.INVENTORY, f"significance_status[number={row}]",
                 status, kind="csv_value", row=row, column="significance_status", where={"number": row})
    edge = COLOR_MARKED if marked else COLOR_DEFAULT
    hist_color = COLOR_HIST_D if is_diagnostic else (COLOR_HIST_M if marked else COLOR_HIST)

    kind = ds["null"][0]
    null = None
    if kind == "npy":
        null = rc.read_npy(FIG, PANEL, f"{name}: the null draws of the deposited run (histogram, 40 bins)", ds["null"][1], row=row)
    elif kind == "json":
        null = rc.read_json_series(FIG, PANEL, f"{name}: the distances of all 720 relabelings (histogram, 40 bins)",
                                   ds["file"], ds["null"][1], row=row, drawn="(drawn as a histogram)")
    elif kind == "checked_npy":
        # the 10,000 draws of a corrected run, in a tracked file; drawn only if they are the draws of the result file
        stored_med, _ = rc.read_json(FIG, PANEL, f"{name}: stored median of the null (checks the draws)", ds["file"],
                                     ds["null"][2], None, row=row, drawn="(not drawn; it checks the draws)")
        null = rc.read_npy(FIG, PANEL, f"{name}: the 10,000 null draws of the corrected run (histogram, 40 bins)",
                           ds["null"][1], row=row, note=ds["null"][3])
        if float(np.median(null)) != stored_med or len(null) != 10000:
            raise SystemExit(f"STOP: the stored null draws of {name} are not those of its result file")
    else:
        raise SystemExit(f"STOP: no null is given for {name}")

    counts, _e, _p = ax.hist(null, bins=40, density=True, color=hist_color, edgecolor="#4A5568", linewidth=0.4, alpha=0.85)
    # head room: the lower half holds the histogram, the upper half the annotation
    ax.set_ylim(0, float(counts.max()) * 2.05)
    ax.axvline(obs, color=COLOR_OBS, linewidth=1.4, linestyle="-")

    title = f"{name} (n = {t_n})"
    if is_diagnostic:
        title = f"{name}\n{ds['subtitle']} (n = {t_n})"
    ax.set_title(title, fontsize=rc.FS_TEXT, pad=3, fontweight="normal" if is_diagnostic else "bold", linespacing=1.15)
    p_line = rc.exp_parts(rc.p_floor_exponent(p)) if at_floor else t_p
    # in the head room, to the right of the observed line and clear of it
    lo, hi = ax.get_xlim()
    x_ann = (obs - lo) / (hi - lo) + 0.045
    rc.stat_lines(ax, x_ann, 0.955, [f"obs/null = {t_ratio}", p_line], ha="left", va="top", color="black",
                  sizes=[rc.FS_TEXT, rc.FS_EXP_BASE - 1.0 if at_floor else rc.FS_TEXT])
    ax.set_xlabel("Procrustes distance", fontsize=rc.FS_TEXT, labelpad=1.5)
    ax.set_ylabel("Density", fontsize=rc.FS_TEXT, labelpad=1.5)
    ax.tick_params(axis="both", labelsize=rc.FS_TICK, length=2.5, pad=1.5)
    # frame: colour by status, dashed for the diagnostic
    for spine_name in ("top", "right", "bottom", "left"):
        ax.spines[spine_name].set_visible(True)
        ax.spines[spine_name].set_edgecolor(edge)
        ax.spines[spine_name].set_linewidth(1.4 if is_diagnostic else 1.6)
        if is_diagnostic:
            ax.spines[spine_name].set_linestyle("--")
    return marked


def draw(fig, axes, ax_diag, leg_ax):
    """Seven small panels: `axes` are the six of the replications in the order of DATASETS, `ax_diag` the paired
    within-human diagnostic under MCA x HCA, `leg_ax` the strip for the key."""
    from matplotlib.patches import ConnectionPatch
    for ax, ds in zip(axes, DATASETS):
        plot_mini_panel(ax, ds)
    plot_mini_panel(ax_diag, DIAGNOSTIC, is_diagnostic=True)

    # Connector from MCA x HCA to the diagnostic under it
    fig.canvas.draw()
    mca_pos = axes[5].get_position()
    diag_pos = ax_diag.get_position()
    conn_x = (mca_pos.x0 + mca_pos.x1) / 2
    fig.add_artist(ConnectionPatch(xyA=(conn_x, mca_pos.y0 - 0.33 / fig.get_size_inches()[1]), xyB=(conn_x, diag_pos.y1 + 0.36 / fig.get_size_inches()[1]),
                                   coordsA="figure fraction", coordsB="figure fraction", arrowstyle="->", linestyle="--",
                                   linewidth=0.8, color=COLOR_DIAG, mutation_scale=8))
    fig.text(conn_x + 0.012, (mca_pos.y0 - 0.33 / fig.get_size_inches()[1] + diag_pos.y1 + 0.36 / fig.get_size_inches()[1]) / 2,
             "paired", ha="left", va="center", fontsize=rc.FS_TEXT, style="italic", color=COLOR_DIAG)

    # Key strip: what the frames mean
    leg_ax.axis("off")
    specs = [(HATCH_STATUS, COLOR_MARKED, "-"), ("Within-human diagnostic (dashed frame)", COLOR_DIAG, "--")]
    x_anchor = 0.0
    for label, color, ls in specs:
        leg_ax.plot([x_anchor + 0.005, x_anchor + 0.05], [0.5, 0.5], color=color, linewidth=1.6, linestyle=ls,
                    transform=leg_ax.transAxes, clip_on=False)
        leg_ax.text(x_anchor + 0.06, 0.5, label, transform=leg_ax.transAxes, fontsize=rc.FS_TEXT, va="center", ha="left")
        x_anchor += 0.45
    return dict(NOTES)
