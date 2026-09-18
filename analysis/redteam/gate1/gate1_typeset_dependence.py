"""Gate 1, test 1a: type-set dependence of per-type divergence rankings.

Runs on the deposited 35-type joint-PCA centroids
(output/phase2/scaled_35types/pca_centroids_35.npz) with the repo's own
procrustes_align, so the faithfulness gate (distance 61.15, rho = 1 vs the
deposited ranking) is checked first.

Pre-specified reading (fixed before running):
  * median Procrustes subset-refit rho >= 0.9 at k = 15-20  -> type-set
    dependence cannot account for the observed cross-atlas rho ~ 0
  * median <= 0.6                                          -> a large share of
    the cross-atlas instability may be internal to the method
  * in between                                             -> inconclusive on
    its own; the gene-space version with the local Class-D centroids decides
Caveat: the PCA basis is held fixed (the real replications refit PCA per
pair), so every number here is a LOWER bound on the method's own dependence.

Usage:  python gate1_typeset_dependence.py  (run from the cellwarp repo root)
"""
import contextlib, io, json, sys, warnings
import numpy as np, pandas as pd
from scipy.stats import spearmanr

warnings.filterwarnings("ignore")
sys.path.insert(0, "src")
from cellwarp.procrustes import procrustes_align  # noqa: E402

SEED, N_SUBSETS, KS = 42, 500, [15, 20, 25, 30]


def proc_resid(X, Y):
    with contextlib.redirect_stdout(io.StringIO()):  # module prints per call
        r = procrustes_align(X, Y)
    return np.linalg.norm(r.centered_reference - r.aligned_target, axis=1), r.distance


def trans_resid(X, Y):  # translation-only: per-species centering, no rotation/scale
    return np.linalg.norm((X - X.mean(0)) - (Y - Y.mean(0)), axis=1)


def corr_resid(X, Y):  # per-type correlation distance on centered coordinates
    Xc, Yc = X - X.mean(0), Y - Y.mean(0)
    return np.array([1 - np.corrcoef(Xc[i], Yc[i])[0, 1] for i in range(len(X))])


METRICS = {"procrustes": lambda X, Y: proc_resid(X, Y)[0],
           "translation_only": trans_resid, "corr_dist": corr_resid}


def main():
    d = np.load("output/phase2/scaled_35types/pca_centroids_35.npz", allow_pickle=True)
    H, M, types = d["human"], d["mouse"], list(d["cell_types"])
    n = len(types)
    out = {"seed": SEED, "n_types": n, "n_subsets": N_SUBSETS}

    # faithfulness gate
    rp, dist = proc_resid(H, M)
    dep = pd.read_csv("output/phase2/scaled_35types/residuals_ranked.csv")
    dep_vec = dep.set_index("cell_type").loc[types, "residual_magnitude"].values
    out["faithfulness"] = {"distance": round(float(dist), 4), "paper": 61.15,
                           "rho_vs_deposited": round(float(spearmanr(rp, dep_vec).correlation), 6),
                           "max_abs_diff": float(np.abs(rp - dep_vec).max())}

    full = {k: f(H, M) for k, f in METRICS.items()}
    out["within_atlas_metric_agreement_rho"] = {
        f"{a}~{b}": round(float(spearmanr(full[a], full[b]).correlation), 3)
        for a, b in [("procrustes", "translation_only"), ("procrustes", "corr_dist"),
                     ("translation_only", "corr_dist")]}

    # random subsets: subset-refit ranking vs full-set ranking restricted to subset
    rng = np.random.default_rng(SEED)
    out["subset_refit"] = {}
    for k in KS:
        rows = {m: [] for m in METRICS}
        for _ in range(N_SUBSETS):
            idx = np.sort(rng.choice(n, k, replace=False))
            for m, f in METRICS.items():
                rows[m].append(spearmanr(full[m][idx], f(H[idx], M[idx])).correlation)
        out["subset_refit"][k] = {m: {"median": round(float(np.median(v)), 3),
                                      "p05": round(float(np.percentile(v, 5)), 3),
                                      "p95": round(float(np.percentile(v, 95)), 3)}
                                  for m, v in rows.items()}

    # exact matched type sets of the deposited replications
    sets = {"Sun2023": "data/centroids/sun2023_15type_centroids.csv",
            "PanSci": "data/centroids/pansci_16type_centroids.csv",
            "CellHint": "output/validation/cellhint_replication/centroids_cellhint.csv"}
    out["replication_type_sets"] = {}
    for name, path in sets.items():
        lst = list(pd.read_csv(path, index_col=0).index)
        idx = np.array([types.index(t) for t in lst if t in types])
        out["replication_type_sets"][name] = {
            "matched_n": int(len(idx)),
            **{m: round(float(spearmanr(full[m][idx], f(H[idx], M[idx])).correlation), 3)
               for m, f in METRICS.items()}}

    # leave-one-out (Procrustes only)
    loo = []
    for i in range(n):
        idx = np.array([j for j in range(n) if j != i])
        loo.append((types[i], float(spearmanr(full["procrustes"][idx],
                                              proc_resid(H[idx], M[idx])[0]).correlation)))
    loo.sort(key=lambda x: x[1])
    out["leave_one_out_procrustes"] = {"median_rho": round(float(np.median([r for _, r in loo])), 3),
                                       "min_rho": round(loo[0][1], 3),
                                       "most_influential_types": [(t, round(r, 3)) for t, r in loo[:5]]}

    print(json.dumps(out, indent=2))
    with open("gate1_typeset_dependence_results.json", "w") as f:
        json.dump(out, f, indent=2)


if __name__ == "__main__":
    main()
