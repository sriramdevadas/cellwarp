"""Gate 1 follow-up, V3: does a reproducible ranking measure divergence or distinctiveness?

Per type on the primary pair (35 types):
- cells in the human arm, the mouse arm, and the minimum (primary selections, <= 2,000 per type);
- specificity norm ||z|| after per-gene standardization across the 35 same-species centroids;
- within-species nearest-neighbour Euclidean distance in gene space;
- detection rate (fraction of the 16,959 genes with a non-zero centroid) per arm.
These are correlated (Spearman) with 1b's per-type divergences (pearson_dist, pearson_dist_genestd,
pearson_dist_specificity, euclidean) and the deposited Procrustes residual. Partial correlations of
each metric with genestd remove specificity norm (human, mouse) and min cell count, on ranks.
Then 1b's cross-atlas genestd concordance is recomputed after rank-residualizing both sides on the
same three covariates within each pair's matched types. Definitions: IMPLEMENTATION_NOTES_followup.md.

Rule (PLAN.md, V3): if genestd has |rho| > 0.6 with specificity norm or cell count in the primary
and its adjusted concordance drops below 0.4 -> "reproducible but confounded"; if the adjusted
concordance stays above 0.5 -> "reproducible and not explained by distinctiveness or cell count".

Usage (repo root):  python analysis/redteam/gate1/followup/v3_divergence_vs_distinctiveness.py
"""
import importlib.util, json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr

HERE = Path(__file__).resolve().parent
G1 = HERE.parent
spec = importlib.util.spec_from_file_location("g1b", G1 / "gate1_genespace_concordance.py")
g1b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g1b)
COVS = ["specnorm_h", "specnorm_m", "cells_min"]
Z = 1.959963984540054


def specnorm(C):
    X = C.values
    sd = X.std(0)
    keep = sd > 0
    Zs = (X[:, keep] - X[:, keep].mean(0)) / sd[keep]
    return pd.Series(np.linalg.norm(Zs, axis=1), index=C.index), int(keep.sum())


def nn_dist(C):
    X = C.values
    D = np.sqrt(((X[:, None, :] - X[None, :, :]) ** 2).sum(-1))
    np.fill_diagonal(D, np.inf)
    return pd.Series(D.min(1), index=C.index)


def rank_resid(y, X):
    """OLS residual of rank(y) on ranks of the columns of X (with intercept)."""
    ry = rankdata(y)
    A = np.column_stack([np.ones(len(ry))] + [rankdata(X[:, j]) for j in range(X.shape[1])])
    beta, *_ = np.linalg.lstsq(A, ry, rcond=None)
    return ry - A @ beta


def main():
    H, M = g1b.load_primary()
    genes = H.columns.intersection(M.columns)
    H, M = H[genes], M[genes]
    types = list(H.index)
    ch = json.load(open(G1 / "prep1d_primary_cells.json"))["selection"]["selected_counts_per_type"]
    cm = json.load(open(HERE / "prepV2_tms_cells.json"))["selection"]["selected_counts_per_type"]
    sh, ngh = specnorm(H)
    sm, ngm = specnorm(M)
    cov = pd.DataFrame({"cells_h": [ch[t] for t in types], "cells_m": [cm[t] for t in types],
                        "specnorm_h": sh.values, "specnorm_m": sm.values,
                        "nn_h": nn_dist(H).values, "nn_m": nn_dist(M).values,
                        "detect_h": (H.values > 0).mean(1), "detect_m": (M.values > 0).mean(1)}, index=types)
    cov["cells_min"] = cov[["cells_h", "cells_m"]].min(1)
    div = g1b.divergences(H, M)
    proc = pd.read_csv("output/phase2/scaled_35types/residuals_ranked.csv").set_index("cell_type").loc[types, "residual_magnitude"]
    mets = {"pearson_dist": div["pearson_dist"], "pearson_dist_genestd": div["pearson_dist_genestd"],
            "pearson_dist_specificity": div["pearson_dist_specificity"], "euclidean": div["euclidean"],
            "procrustes_residual": proc.values}
    matrix = {m: {c: round(float(spearmanr(v, cov[c]).correlation), 3) for c in cov.columns} for m, v in mets.items()}
    among = {f"{a}~{b}": round(float(spearmanr(mets[a], mets[b]).correlation), 3)
             for i, a in enumerate(mets) for b in list(mets)[i + 1:]}
    Xc = cov[COVS].values
    partial = {}
    for m, v in mets.items():
        if m == "pearson_dist_genestd":
            continue
        partial[m] = round(float(np.corrcoef(rank_resid(v, Xc), rank_resid(mets["pearson_dist_genestd"], Xc))[0, 1]), 3)

    arms = {"Sun2023": ("mouse", "data/centroids/sun2023_15type_centroids.csv"),
            "PanSci": ("mouse", "data/centroids/pansci_16type_centroids.csv"),
            "CellHint": ("human", "output/validation/cellhint_replication/centroids_cellhint.csv")}
    g1 = json.load(open(G1 / "gate1_genespace_concordance_results.json"))["cross_atlas"]
    adjusted = {}
    for (name, (side, path)), key in zip(arms.items(), g1):
        R = pd.read_csv(path, index_col=0)
        tt = [t for t in R.index if t in H.index]
        g = genes.intersection(R.columns)
        Hs, Ms, Rs = H.loc[tt, g], M.loc[tt, g], R.loc[tt, g]
        rep = g1b.divergences(Hs, Rs) if side == "mouse" else g1b.divergences(Rs, Ms)
        pri = g1b.divergences(Hs, Ms)
        raw = float(spearmanr(pri["pearson_dist_genestd"], rep["pearson_dist_genestd"]).correlation)
        assert round(raw, 3) == g1[key]["metrics"]["pearson_dist_genestd"]["rho"]
        X = cov.loc[tt, COVS].values
        a = float(spearmanr(rank_resid(pri["pearson_dist_genestd"], X), rank_resid(rep["pearson_dist_genestd"], X)).correlation)
        n = len(tt)
        z, se = np.arctanh(a), 1.06 / np.sqrt(n - 3 - len(COVS))
        adjusted[name] = {"n": n, "raw": round(raw, 3), "adjusted": round(a, 3),
                          "adjusted_ci95": [round(float(np.tanh(z - Z * se)), 3), round(float(np.tanh(z + Z * se)), 3)]}
    med_adj = float(np.median([v["adjusted"] for v in adjusted.values()]))
    condA = max(abs(matrix["pearson_dist_genestd"][c]) for c in ("specnorm_h", "specnorm_m", "cells_h", "cells_m", "cells_min"))
    verdict = ("reproducible but confounded" if (condA > 0.6 and med_adj < 0.4) else
               "reproducible and not explained by distinctiveness or cell count" if med_adj > 0.5 else
               "rule silent (neither condition met)")
    out = {"covariates": {c: {t: float(v) for t, v in cov[c].items()} for c in cov.columns},
           "specnorm_genes_used": {"human": ngh, "mouse": ngm},
           "spearman_matrix_metric_x_covariate": matrix, "spearman_among_metrics": among,
           "partial_with_genestd_given_specnorm_h_m_and_cells_min": partial,
           "adjusted_cross_atlas_genestd": adjusted, "median_adjusted": med_adj,
           "condition_A_max_abs_rho_genestd_vs_specnorm_or_cells": condA, "verdict": verdict}
    with open(HERE / "v3_divergence_vs_distinctiveness.json", "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps({k: out[k] for k in ("spearman_matrix_metric_x_covariate", "partial_with_genestd_given_specnorm_h_m_and_cells_min",
                                          "adjusted_cross_atlas_genestd", "median_adjusted",
                                          "condition_A_max_abs_rho_genestd_vs_specnorm_or_cells", "verdict")}, indent=1))


if __name__ == "__main__":
    main()
