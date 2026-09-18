"""Gate 1, test 1c: the deposited Procrustes cross-atlas concordances, read and tabulated.

Nothing is recomputed. For each deposited comparison this reads the stored Spearman rho and
matched n, copies the 95% CI where one is deposited (analysis/ranking_replication/
cross_atlas_ci_results.json), and records which kind of primary residual the comparison used:
  projected  = the 35-type primary fit's residuals, restricted to the matched types
  matched-n  = the primary pipeline re-fit on the matched types only
The kind is read off the data: a primary column equal to residuals_ranked.csv on the matched
types (to within 1e-3, far below the residuals' 5-17 range) is projected. Four files carry the
35-type vector from a numerically distinct run (max |diff| ~7e-6, identical ranks). A read-back
check confirms that the Spearman rho of each file's two residual columns equals the stored rho;
it checks the deposit against itself and re-runs no pipeline.

Usage (repo root):  python analysis/redteam/gate1/test1c_procrustes_baseline.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

PRIMARY = pd.read_csv("output/phase2/scaled_35types/residuals_ranked.csv").set_index("cell_type")["residual_magnitude"]
CI = json.load(open("analysis/ranking_replication/cross_atlas_ci_results.json"))["pairs"]


def get(d, dotted):
    for k in dotted.split("."):
        d = d[k]
    return d


def csv_pair(path, rep_col, pri_col):
    df = pd.read_csv(path).set_index("cell_type")
    return df[rep_col], df[pri_col]


def level0():
    pri = pd.read_csv("analysis/harmonized_replication/harmonized_residuals_primary_level0.csv").set_index("cell_type")["residual_magnitude"]
    rep = pd.read_csv("analysis/harmonized_replication/harmonized_residuals_cellhint_level0.csv").set_index("cell_type")["residual_magnitude"]
    return rep, pri.loc[rep.index]


ROWS = [
    # label, arms replaced, stored-rho source, stored-rho key, stored-n key, residual pair, CI key
    ("Sun2023", "mouse", "output/validation/sun2023_replication_expanded/sun2023_expanded.json",
     "rigidity_ranking.rho", "rigidity_ranking.n_matched_types",
     lambda: csv_pair("output/validation/sun2023_replication_expanded/ranking_comparison.csv", "sun2023_residual", "primary_residual"), "sun2023"),
    ("PanSci", "mouse", "output/validation/pansci_replication/pansci_replication.json",
     "rigidity_ranking.rho", "rigidity_ranking.n_matched_types",
     lambda: csv_pair("output/validation/pansci_replication/ranking_comparison.csv", "pansci_residual", "primary_residual"), "pansci"),
    ("CellHint", "human", "output/validation/cellhint_replication/cellhint_replication.json",
     "rigidity_ranking.rho", "rigidity_ranking.n_matched",
     lambda: csv_pair("output/validation/cellhint_replication/ranking_comparison.csv", "cellhint_residual", "primary_residual"), None),
    ("CellHint Level 0", "human", "analysis/harmonized_replication/sensitivity_analysis.csv",
     "0_unharmonized", None, level0, "cellhint"),
    ("pan-Census", "both", "analysis/census_replication/replication_results.json",
     "ranking_correlation.spearman_rho", "ranking_correlation.n_types",
     lambda: csv_pair("analysis/census_replication/ranking_comparison.csv", "replication_residual", "primary_residual"), "pan_census"),
    ("MCA x HCA (t1a)", "both", "output/validation/t1a_replication/t1a_results.json",
     "ranking_comparison.rho", "ranking_comparison.n_matched",
     lambda: csv_pair("output/validation/t1a_replication/ranking_comparison.csv", "t1a_residual", "tabula_residual"), None),
]


def main():
    out = {"rows": [], "notes": []}
    for label, arms, src, rho_key, n_key, pair, ci_key in ROWS:
        if src.endswith(".csv"):
            sa = pd.read_csv(src)
            r = sa[sa["level"] == rho_key].iloc[0]
            stored_rho, stored_n = float(r["rho"]), int(r["n_types"])
        else:
            d = json.load(open(src))
            stored_rho, stored_n = float(get(d, rho_key)), int(get(d, n_key))
        rep, pri = pair()
        dev = float(np.abs(pri.values - PRIMARY.loc[pri.index].values).max())
        kind = "projected" if dev < 1e-3 else "matched-n rerun"
        same_ranks = float(spearmanr(pri.values, PRIMARY.loc[pri.index].values).correlation)
        readback = float(spearmanr(rep.loc[pri.index].values, pri.values).correlation)
        ci = CI.get(ci_key) if ci_key else None
        out["rows"].append({
            "comparison": label, "arms_replaced": arms, "source": src,
            "matched_n": stored_n, "rho": round(stored_rho, 3), "rho_full": stored_rho,
            "primary_residual_kind": kind,
            "max_abs_dev_primary_column_vs_35type_fit": dev,
            "rho_primary_column_vs_35type_fit": round(same_ranks, 6),
            "readback_rho_from_residual_columns": round(readback, 6),
            "readback_matches_stored": abs(readback - stored_rho) < 1e-9,
            "ci95": [round(ci["ci_lower"], 3), round(ci["ci_upper"], 3)] if ci else None,
            "ci_source": f"cross_atlas_ci_results.json:{ci_key} (Fisher z, SE 1.06/sqrt(n-3))" if ci else "not deposited",
        })
    h = json.load(open("analysis/harmonized_replication/correlation_results.json"))
    out["notes"].append({"comparison": "CellHint fully harmonized (Level 2/3; the plan asks for Level 0)",
                         "matched_n": h["n_types"], "rho": round(h["rho"], 3),
                         "source": "analysis/harmonized_replication/correlation_results.json"})
    out["notes"].append("cross_atlas_ci_results.json labels its 'cellhint' entry 'CellHint (matched 15-type baseline)' "
                        "and reads it from sensitivity_analysis.csv level 0_unharmonized, i.e. the Level 0 row.")
    print(json.dumps(out, indent=2))
    with open(Path(__file__).resolve().parent / "test1c_procrustes_baseline.json", "w") as f:
        json.dump(out, f, indent=2)


if __name__ == "__main__":
    main()
