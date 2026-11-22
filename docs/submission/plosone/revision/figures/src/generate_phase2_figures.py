#!/usr/bin/env python3
"""generate_phase2_figures.py -- copy for the revised figures (engineer brief 9).

Source:  scripts/generate_phase2_figures.py
Copied from: commit 8bb6415 (the source was last changed in 19b1a72, 2026-08-09; sha256 bb924d901f5a...)
The source is not edited and still writes the submitted panel figures/panels/fig1a_pipeline_schematic.{pdf,png}.

Changes made in this copy
  1. fig1a_pipeline_schematic() takes the axes it draws into and draws at the size the panel is printed. It no
     longer makes its own figure and no longer saves a panel file (the submitted composite placed the saved PNG and
     scaled it, which is where the small and blurred labels came from).
  2. The last box reads "ranking by residual" in place of "divergence ranking" (brief 9, Fig 1A).
  3. No typed values. The numbers the schematic prints are read from result files when it is drawn:
       35 types            analysis/permutation_1M/results_1M.json, n_cell_types
       2 species           the number of centroid tables output/phase2/scaled_35types/centroids_*_35.csv
       33 components       analysis/permutation_1M/results_1M.json, n_pca_components
       95.2% variance      output/phase2/scaled_35types/procrustes_results_35.json, pca.cumulative_variance_explained
       p < 10^-6           analysis/permutation_1M/results_1M.json, p_value (T01), printed as the bound it is
       1M permutations     analysis/permutation_1M/results_1M.json, n_permutations
     The submitted function had all six typed in.
  4. Text is Arial at 8 points or more (the boxes and step labels were 6 to 6.5 points). The exponent of the p is
     an Arial text object of its own, raised, in place of mathtext; the line that carries it is upright, not italic.
  5. fig6b_mechanistic_nulls() and the __main__ block are removed: the revised figures do not use them.
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import revfig_common as rc
from revfig_common import C_BLUE, C_DARKGRAY, C_GRAY, C_ORANGE

FIG, PANEL = "Fig 1", "A"
P_PRIMARY = "analysis/permutation_1M/results_1M.json"
P_PROCRUSTES_35 = "output/phase2/scaled_35types/procrustes_results_35.json"
CENTROID_DIR = "output/phase2/scaled_35types"


# ===================================================================
# Fig 1A: Pipeline Schematic
# ===================================================================
def fig1a_pipeline_schematic(ax, fontsize=rc.FS_LABEL):
    """Pipeline schematic: species -> centroids -> PCA -> Procrustes -> residuals, drawn into `ax`."""
    fig = ax.figure
    n_types, t_types = rc.read_json(FIG, PANEL, "number of cell types (box 2)", P_PRIMARY, ["n_cell_types"], "int")
    tables = sorted(p.name for p in (rc.ROOT / CENTROID_DIR).glob("centroids_*_35.csv"))
    n_species = len(tables)
    rc.log_value(FIG, PANEL, "number of species (box 2)", str(n_species), CENTROID_DIR,
                 "number of files centroids_*_35.csv", n_species, kind="file_count", fmt="int",
                 pattern="centroids_*_35.csv", files=tables)
    n_pcs, t_pcs = rc.read_json(FIG, PANEL, "number of joint-PCA components (box 3)", P_PRIMARY,
                                ["n_pca_components"], "int")
    var, t_var = rc.read_json(FIG, PANEL, "variance retained by the joint PCA (box 3)", P_PROCRUSTES_35,
                              ["pca", "cumulative_variance_explained"], "pct1")
    p, _ = rc.read_json(FIG, PANEL, "p of the primary permutation test (line under the boxes)", P_PRIMARY,
                        ["p_value"], "p_floor", row="T01")
    n_perm, t_perm = rc.read_json(FIG, PANEL, "number of permutations (line under the boxes)", P_PRIMARY,
                                  ["n_permutations"], "millions")
    if not rc.is_at_floor(p, n_perm):
        raise SystemExit("STOP: the primary p is not at its permutation floor; the schematic prints it as a bound")

    ax.set_xlim(0, 10)
    ax.set_ylim(0.3, 2.3)
    ax.axis("off")

    # Box style
    box_kw = dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor=C_DARKGRAY, linewidth=0.8)
    highlight_kw = dict(boxstyle="round,pad=0.35", facecolor="#E3F2FD", edgecolor=C_BLUE, linewidth=0.8)
    result_kw = dict(boxstyle="round,pad=0.35", facecolor="#FFF3E0", edgecolor=C_ORANGE, linewidth=0.8)

    # Step positions (x-centers)
    steps_x = [0.80, 2.75, 4.78, 6.88, 9.02]
    y_center = 1.28

    boxes = [
        ("Single-cell\natlases\n(Human, Mouse)", box_kw),
        (f"Cell-type\ncentroids\n({t_types} types × {n_species} spp)", box_kw),
        (f"Joint PCA\n({t_pcs} components,\n{t_var} variance)", highlight_kw),
        ("Procrustes\nsuperimposition\n(rotation + scaling)", highlight_kw),
        ("Per-type\nresiduals\n→ ranking by residual", result_kw),
    ]
    texts = []
    for x, (label, kw) in zip(steps_x, boxes):
        texts.append(ax.text(x, y_center, label, ha="center", va="center", fontsize=fontsize, bbox=kw,
                             linespacing=1.15, color="black"))

    # Arrows between steps: endpoints sit at box centres and matplotlib clips them against each box's patch, so
    # arrows meet box edges cleanly regardless of per-box width. Requires a draw pass first.
    fig.canvas.draw()
    arrow_kw = dict(arrowstyle="->", color=C_DARKGRAY, lw=1.2, connectionstyle="arc3,rad=0", shrinkA=2, shrinkB=2)
    for i in range(len(steps_x) - 1):
        ax.annotate("", xy=(steps_x[i + 1], y_center), xytext=(steps_x[i], y_center),
                    arrowprops={**arrow_kw, "patchA": texts[i].get_bbox_patch(),
                                "patchB": texts[i + 1].get_bbox_patch()})

    # Step labels above
    step_labels = ["1. Data", "2. Aggregate", "3. Embed", "4. Align", "5. Quantify"]
    for x, label in zip(steps_x, step_labels):
        ax.text(x, y_center + 0.78, label, ha="center", va="bottom", fontsize=fontsize, color=C_GRAY,
                fontweight="bold")

    # Bottom annotation: the permutation test. The exponent is a raised Arial text object of its own.
    rc.stat_lines(ax, 5.0, 0.52,
                  [["Permutation test: shuffle cell type labels → null distribution → "] + rc.exp_parts(
                      rc.p_floor_exponent(p)) + [f" ({t_perm} permutations)"]],
                  transform=ax.transData, ha="center", va="center", color=C_DARKGRAY, sizes=[rc.FS_EXP_BASE - 1.0])
    return ax
