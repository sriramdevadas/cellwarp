"""Gate 1 follow-up, V8: matched-n Procrustes reruns for the projected cross-atlas values.

The primary (deposited TS and TMS 35-type centroids) is re-fitted on each replication's matched
types exactly as the deposited CellHint Level-0 rerun does
(analysis/harmonized_replication/harmonized_replication.py, run_procrustes_pipeline):
pca_reduce_centroids at 0.95 -> procrustes_align -> per-type residual norms. Spearman rho against
the deposited replication residuals (not touched), with the deposit's Fisher CI (SE 1.06/sqrt(n-3)).

Gate: the CellHint Level-0 rerun is reproduced first (primary residuals equal
harmonized_residuals_primary_level0.csv; rho = -0.139). pan-Census is included: only the primary
side is re-fitted, and the pan-Census side is the deposited replication_residuals.csv
(IMPLEMENTATION_NOTES_followup.md, fact 4).

Rule (PLAN.md, V8): no verdict; report projected and matched-n side by side with the shift.

Usage (repo root):  python analysis/redteam/gate1/followup/v8_matched_n_reruns.py
"""
import contextlib, io, json, sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

sys.path.insert(0, "src")
from cellwarp.procrustes import pca_reduce_centroids, procrustes_align  # noqa: E402

HERE = Path(__file__).resolve().parent
H = pd.read_csv("output/phase2/scaled_35types/centroids_human_35.csv", index_col=0)
M = pd.read_csv("output/phase2/scaled_35types/centroids_mouse_35.csv", index_col=0)
Z = 1.959963984540054


def rerun(types):
    shared = sorted(set(H.index) & set(M.index) & set(types))
    with contextlib.redirect_stdout(io.StringIO()):
        hp, mp, pca, ct = pca_reduce_centroids(H.loc[shared], M.loc[shared], variance_threshold=0.95)
        r = procrustes_align(hp, mp)
    return pd.Series(np.linalg.norm(r.aligned_target - r.centered_reference, axis=1), index=ct), int(pca.n_components_)


def fisher(rho, n):
    z, se = np.arctanh(rho), 1.06 / np.sqrt(n - 3)
    return [float(np.tanh(z - Z * se)), float(np.tanh(z + Z * se))]


def main():
    # gate: CellHint Level 0
    ch = pd.read_csv("analysis/harmonized_replication/harmonized_residuals_cellhint_level0.csv").set_index("cell_type")["residual_magnitude"]
    dep_pri = pd.read_csv("analysis/harmonized_replication/harmonized_residuals_primary_level0.csv").set_index("cell_type")["residual_magnitude"]
    pri, k = rerun(ch.index)
    gate_dev = float(np.abs(pri.loc[dep_pri.index] - dep_pri).max())
    gate_rho = float(spearmanr(pri.loc[ch.index], ch).correlation)
    assert gate_dev < 1e-9 and round(gate_rho, 3) == -0.139, (gate_dev, gate_rho)

    reps = {
        "Sun2023": ("output/validation/sun2023_replication_expanded/ranking_comparison.csv", "sun2023_residual",
                    "output/validation/sun2023_replication_expanded/sun2023_expanded.json", "rigidity_ranking.rho"),
        "PanSci": ("output/validation/pansci_replication/ranking_comparison.csv", "pansci_residual",
                   "output/validation/pansci_replication/pansci_replication.json", "rigidity_ranking.rho"),
        "pan-Census": ("analysis/census_replication/replication_residuals.csv", "residual_magnitude",
                       "analysis/census_replication/replication_results.json", "ranking_correlation.spearman_rho"),
    }
    out = {"gate_cellhint_level0": {"max_abs_dev_vs_deposited_primary_level0": gate_dev, "rho": round(gate_rho, 3),
                                    "pca_k": k, "n": int(len(ch)), "ci95": [round(x, 3) for x in fisher(gate_rho, len(ch))]},
           "rows": {}}
    for name, (path, col, jpath, key) in reps.items():
        rep = pd.read_csv(path).set_index("cell_type")[col]
        pri, k = rerun(rep.index)
        rho = float(spearmanr(pri.loc[rep.index], rep).correlation)
        d = json.load(open(jpath))
        for part in key.split("."):
            d = d[part]
        projected = float(d)
        out["rows"][name] = {"n": int(len(rep)), "pca_k": k,
                             "projected_rho": round(projected, 3), "matched_n_rho": round(rho, 3),
                             "shift": round(rho - projected, 3),
                             "matched_n_ci95": [round(x, 3) for x in fisher(rho, len(rep))],
                             "ci_excludes_zero": bool(np.sign(fisher(rho, len(rep))[0]) == np.sign(fisher(rho, len(rep))[1])),
                             "primary_matched_n_residuals": {t: float(v) for t, v in pri.items()}}
    out["rows"]["CellHint (Level 0, deposited)"] = {"n": 15, "projected_rho": -0.386, "matched_n_rho": -0.139,
                                                    "shift": 0.247, "matched_n_ci95": out["gate_cellhint_level0"]["ci95"]}
    with open(HERE / "v8_matched_n_reruns.json", "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps({"gate": out["gate_cellhint_level0"],
                      "rows": {k: {kk: vv for kk, vv in v.items() if kk != "primary_matched_n_residuals"} for k, v in out["rows"].items()}}, indent=1))


if __name__ == "__main__":
    main()
