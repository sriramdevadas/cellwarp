"""Gate 1 follow-up, V2: is the arm replacement a real perturbation?

For each one-arm pair (Sun 2023 and PanSci replace the mouse arm; CellHint replaces the human arm):
1. per type, the gene-standardized Pearson r between the original-arm and replacement-arm centroids
   (1 - pearson_dist_genestd from 1b's divergences(), standardized across the stacked matched
   centroids); median and range;
2. the repo's Procrustes obs/null for original arm vs replacement arm on the matched types
   (pca_reduce_centroids -> procrustes_align -> permutation_test, 10,000 permutations, seed 42);
3. a sham replacement: the replaced arm's own donors split in half, half A as the "original" arm and
   half B as the "replacement", with concordance computed exactly as 1b does for
   pearson_dist_genestd and, matched-n, for the Procrustes residual; 10 splits, median reported.
   Mouse-arm pairs split TMS donors (21/22 of 43, >= 100 cells per matched type per half, one RNG
   seeded 42); the human-arm pair splits TS donors with 1d's first 10 partitions.
Cells: data/redteam_gate1/{ts_primary_cells.h5ad, tms/tms_primary_cells.h5ad} (both gated).

Rule (PLAN.md, V2): real genestd concordance within 0.10 of its sham ceiling and obs/null(2) > 0.3
-> the genestd reproducibility is non-trivial. obs/null(2) < 0.15 or median per-type r > 0.98 ->
1b said little about atlas heterogeneity. Procrustes numbers are context, without a rule.

Usage (repo root):  python analysis/redteam/gate1/followup/v2_arm_perturbation.py
"""
import contextlib, importlib.util, io, json, sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

sys.path.insert(0, "src")
import anndata as ad  # noqa: E402
from cellwarp.procrustes import pca_reduce_centroids, permutation_test, procrustes_align  # noqa: E402

HERE = Path(__file__).resolve().parent
G1 = HERE.parent
SEED, N_SHAM, MIN_HALF, N_PERM = 42, 10, 100, 10_000


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


g1b = load("g1b", G1 / "gate1_genespace_concordance.py")
t1d = load("t1d", G1 / "test1d_plant_recover.py")


def residuals(A, B):
    with contextlib.redirect_stdout(io.StringIO()):
        ap, bp, pca, ct = pca_reduce_centroids(A, B)
        r = procrustes_align(ap, bp)
    return pd.Series(np.linalg.norm(r.aligned_target - r.centered_reference, axis=1), index=ct)


def obs_null(A, B):
    with contextlib.redirect_stdout(io.StringIO()):
        ap, bp, pca, ct = pca_reduce_centroids(A, B)
        r = procrustes_align(ap, bp)
        null = permutation_test(ap, bp, n_permutations=N_PERM, seed=SEED)[1]
    return float(r.distance / np.median(null)), int(pca.n_components_)


def centroids(adata, rows_by_type, genes):
    X = adata.X
    return pd.DataFrame(np.vstack([np.asarray(X[r].mean(axis=0), dtype=np.float64).ravel() for r in rows_by_type.values()]),
                        index=list(rows_by_type), columns=genes)


def mouse_splits(obs, tt):
    """10 distinct random TMS donor halves (21/22) with >= MIN_HALF cells of every matched type per half."""
    donors = sorted(obs["donor_id"].astype(str).unique())
    Mx = np.array([[np.sum((obs["cell_type"].values == t) & (obs["donor_id"].values == d)) for d in donors] for t in tt])
    rng = np.random.default_rng(SEED)
    out, seen, tries = [], set(), 0
    while len(out) < N_SHAM:
        tries += 1
        a = np.zeros(len(donors), bool)
        a[rng.permutation(len(donors))[:len(donors) // 2 + rng.integers(0, 2)]] = True
        key = frozenset([tuple(np.where(a)[0]), tuple(np.where(~a)[0])])
        if key in seen:
            continue
        nA = Mx[:, a].sum(1)
        if (nA >= MIN_HALF).all() and ((Mx.sum(1) - nA) >= MIN_HALF).all():
            seen.add(key)
            out.append({donors[i] for i in np.where(a)[0]})
    return out, tries


def main():
    H = pd.read_csv("output/phase2/scaled_35types/centroids_human_35.csv", index_col=0)
    M = pd.read_csv("output/phase2/scaled_35types/centroids_mouse_35.csv", index_col=0)
    genes = list(H.columns)
    gate_h = json.load(open(G1 / "prep1d_primary_cells.json"))["faithfulness_gate"]
    gate_m = json.load(open(HERE / "prepV2_tms_cells.json"))["faithfulness_gate"]
    hc = ad.read_h5ad("data/redteam_gate1/ts_primary_cells.h5ad")
    mc = ad.read_h5ad("data/redteam_gate1/tms/tms_primary_cells.h5ad")
    assert list(hc.var_names) == genes and list(mc.var_names) == genes
    for a in (hc, mc):
        a.X = a.X.tocsr()
    g1 = json.load(open(G1 / "gate1_genespace_concordance_results.json"))["cross_atlas"]
    v8 = json.load(open(HERE / "v8_matched_n_reruns.json"))["rows"]
    pairs = {"Sun2023": ("mouse", "data/centroids/sun2023_15type_centroids.csv", "Sun2023 (mouse arm replaced)", "Sun2023"),
             "PanSci": ("mouse", "data/centroids/pansci_16type_centroids.csv", "PanSci (mouse arm replaced)", "PanSci"),
             "CellHint": ("human", "output/validation/cellhint_replication/centroids_cellhint.csv",
                          "CellHint (human arm replaced)", "CellHint (Level 0, deposited)")}
    # 1d's first 10 TS partitions, for the human-arm sham
    hobs = hc.obs
    ct_h, dn_h = hobs["cell_type"].astype(str).values, hobs["donor_id"].astype(str).values
    h_types = sorted(np.unique(ct_h)); h_donors = sorted(np.unique(dn_h))
    Mh = np.array([[np.sum((ct_h == t) & (dn_h == d)) for d in h_donors] for t in h_types])
    h_parts, _ = t1d.draw_splits(Mh, h_donors)
    out = {"cells_gates": {"human": gate_h["max_abs_diff"], "mouse": gate_m["max_abs_diff"],
                           "both_passed": bool(gate_h["passed"] and gate_m["passed"])}, "pairs": {}}
    for name, (side, path, g1key, v8key) in pairs.items():
        R = pd.read_csv(path, index_col=0)
        tt = [t for t in R.index if t in H.index]
        orig = (M if side == "mouse" else H).loc[tt, genes]
        repl = R.loc[tt, genes]
        r_type = 1 - g1b.divergences(orig, repl)["pearson_dist_genestd"]
        on, k = obs_null(orig, repl)
        sham = {"genestd": [], "procrustes": [], "splits": []}
        if side == "mouse":
            mobs = mc.obs
            splits, tries = mouse_splits(mobs, tt)
            for A in splits:
                inA = mobs["donor_id"].astype(str).isin(A).values
                rowsA = {t: np.where((mobs["cell_type"].astype(str).values == t) & inA)[0] for t in tt}
                rowsB = {t: np.where((mobs["cell_type"].astype(str).values == t) & ~inA)[0] for t in tt}
                MA, MB = centroids(mc, rowsA, genes), centroids(mc, rowsB, genes)
                dA = g1b.divergences(H.loc[tt], MA)["pearson_dist_genestd"]
                dB = g1b.divergences(H.loc[tt], MB)["pearson_dist_genestd"]
                sham["genestd"].append(float(spearmanr(dA, dB).correlation))
                rA, rB = residuals(H.loc[tt], MA), residuals(H.loc[tt], MB)
                sham["procrustes"].append(float(spearmanr(rA.loc[tt], rB.loc[tt]).correlation))
                sham["splits"].append({"donors_A": sorted(A), "cells_A": [int(len(rowsA[t])) for t in tt],
                                       "cells_B": [int(len(rowsB[t])) for t in tt]})
        else:
            tries = None
            for a in h_parts[:N_SHAM]:
                A = {h_donors[i] for i in np.where(a)[0]}
                inA = np.isin(dn_h, list(A))
                rowsA = {t: np.where((ct_h == t) & inA)[0] for t in tt}
                rowsB = {t: np.where((ct_h == t) & ~inA)[0] for t in tt}
                HA, HB = centroids(hc, rowsA, genes), centroids(hc, rowsB, genes)
                dA = g1b.divergences(HA, M.loc[tt])["pearson_dist_genestd"]
                dB = g1b.divergences(HB, M.loc[tt])["pearson_dist_genestd"]
                sham["genestd"].append(float(spearmanr(dA, dB).correlation))
                rA, rB = residuals(HA, M.loc[tt]), residuals(HB, M.loc[tt])
                sham["procrustes"].append(float(spearmanr(rA.loc[tt], rB.loc[tt]).correlation))
                sham["splits"].append({"donors_A": sorted(A), "cells_A": [int(len(rowsA[t])) for t in tt],
                                       "cells_B": [int(len(rowsB[t])) for t in tt]})
        real = g1[g1key]["metrics"]["pearson_dist_genestd"]["rho"]
        sg = float(np.median(sham["genestd"]))
        within = abs(real - sg) <= 0.10
        near_identical = bool(on < 0.15 or float(np.median(r_type)) > 0.98)
        verdict = ("genestd reproducibility non-trivial" if (within and on > 0.3) else
                   "1b said little about atlas heterogeneity" if near_identical else "rule silent")
        out["pairs"][name] = {
            "arm_replaced": side, "n": len(tt),
            "per_type_genestd_r": {"median": float(np.median(r_type)), "min": float(r_type.min()), "max": float(r_type.max()),
                                   "values": {t: float(v) for t, v in zip(tt, r_type)}},
            "orig_vs_repl_obs_null": on, "orig_vs_repl_pca_k": k,
            "sham": {"genestd_median": sg, "genestd_range": [min(sham["genestd"]), max(sham["genestd"])],
                     "procrustes_median": float(np.median(sham["procrustes"])),
                     "procrustes_range": [min(sham["procrustes"]), max(sham["procrustes"])],
                     "values": {k2: v for k2, v in sham.items() if k2 != "splits"}, "splits": sham["splits"],
                     "split_draws": tries},
            "real_genestd": real, "real_minus_sham_genestd": real - sg, "within_0.10": bool(within),
            "real_procrustes_projected": {"Sun2023": 0.146, "PanSci": 0.194, "CellHint": -0.386}[name],
            "real_procrustes_matched_n": v8[v8key]["matched_n_rho"], "verdict": verdict}
    with open(HERE / "v2_arm_perturbation.json", "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps({"gates": out["cells_gates"],
                      "pairs": {k: {kk: vv for kk, vv in v.items() if kk not in ("sham",)} | {"sham": {kk: vv for kk, vv in v["sham"].items() if kk in ("genestd_median", "genestd_range", "procrustes_median", "procrustes_range", "split_draws")}}
                                for k, v in out["pairs"].items()}}, indent=1, default=str)[:6000])


if __name__ == "__main__":
    main()
