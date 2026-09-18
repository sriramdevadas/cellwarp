"""Gate 1 follow-up, V6: what is the within-atlas floor made of?

1d's unplanted A-vs-B obs/null (TS donor halves, 12/12) is 0.391 at all cells. Tested here:
1. For 1d's 20 donor partitions: per type, the tissue composition of half A and half B (Census
   `tissue`, 74 levels; `tissue_general` also reported) and their L1 distance; median over types
   and splits. The unplanted obs/null is recomputed for each partition (reproducing 1d) so its PCA
   k can be reported.
2. Tissue-stratified split, 20 seeds: within each (type, tissue) stratum, cells are split 50/50 at
   the cell level (a coin places an odd cell), ignoring donor; unplanted obs/null on all cells with
   1d's pipeline (1,000 permutations).
3. Donor split chosen for tissue balance: the best of 200 random 12/12 donor assignments (seed 42;
   eligible only if every type has >= 100 cells per half, as in 1d) by summed per-type L1.

Rule (PLAN.md, V6): (2) <= 0.20 while the donor split stays ~0.39 -> the floor is composition;
(2) >= 0.30 -> not composition, recorded as unexplained with the PCA k of each run. The excess
(0.52 - floor) / (1 - floor) is reported for each floor.

Usage (repo root):  python analysis/redteam/gate1/followup/v6_within_atlas_floor.py
"""
import importlib.util, json
from pathlib import Path

import numpy as np
import pandas as pd

import anndata as ad

HERE = Path(__file__).resolve().parent
G1 = HERE.parent
SEED, N_SPLIT, N_ASSIGN, MIN_HALF, OBS = 42, 20, 200, 100, 0.52


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


t1d = load("t1d", G1 / "test1d_plant_recover.py")


def load_cells():
    a = ad.read_h5ad("data/redteam_gate1/ts_primary_cells.h5ad")
    a.X = a.X.tocsr()
    obs = a.obs
    return a, {c: obs[c].astype(str).values for c in ("cell_type", "donor_id", "tissue", "tissue_general")}


def tissue_stratified_split(o, types, seed):
    """Boolean mask (True = half A): 50/50 within each (type, tissue) stratum, ignoring donor.
    Strata are visited in sorted order so the draw sequence is fixed by the seed."""
    rng = np.random.default_rng([SEED, seed, 6])
    inA = np.zeros(len(o["cell_type"]), bool)
    strata = pd.DataFrame({"t": o["cell_type"], "s": o["tissue"]}).groupby(["t", "s"]).indices
    for _, idx in sorted(strata.items()):
        n = len(idx)
        nA = n // 2 + (int(rng.integers(0, 2)) if n % 2 else 0)
        inA[idx[rng.permutation(n)[:nA]]] = True
    return inA


def half_centroids(a, o, types, inA):
    X = a.X
    cA = np.vstack([np.asarray(X[np.where((o["cell_type"] == t) & inA)[0]].mean(0), dtype=np.float64).ravel() for t in types])
    cB = np.vstack([np.asarray(X[np.where((o["cell_type"] == t) & ~inA)[0]].mean(0), dtype=np.float64).ravel() for t in types])
    return cA, cB


def composition_l1(o, types, inA, field):
    out = {}
    for t in types:
        m = o["cell_type"] == t
        a = pd.Series(o[field][m & inA]).value_counts(normalize=True)
        b = pd.Series(o[field][m & ~inA]).value_counts(normalize=True)
        out[t] = float(a.subtract(b, fill_value=0).abs().sum())
    return out


def floor_run(a, o, types, genes, inA):
    cA, cB = half_centroids(a, o, types, inA)
    p = t1d.pipeline(cA, cB, types, genes)
    return p["obs_null"], p["k"]


def excess(f):
    return (OBS - f) / (1 - f)


def main():
    a, o = load_cells()
    types = sorted(np.unique(o["cell_type"]))
    genes = list(a.var_names)
    donors = sorted(np.unique(o["donor_id"]))
    Mx = np.array([[np.sum((o["cell_type"] == t) & (o["donor_id"] == d)) for d in donors] for t in types])
    parts, _ = t1d.draw_splits(Mx, donors)
    d1 = json.load(open(G1 / "test1d_plant_recover.json"))["replicates"]

    # (1) donor partitions: composition L1 and the reproduced floor
    donor = []
    for r, part in enumerate(parts):
        inA = np.isin(o["donor_id"], [donors[i] for i in np.where(part)[0]])
        l1 = composition_l1(o, types, inA, "tissue")
        l1g = composition_l1(o, types, inA, "tissue_general")
        on, k = floor_run(a, o, types, genes, inA)
        donor.append({"split": r, "obs_null": on, "pca_k": k, "obs_null_1d_json": d1[r]["unplanted_obs_null"]["2000"],
                      "l1_tissue": l1, "l1_tissue_general": l1g, "sum_l1_tissue": float(sum(l1.values()))})
    all_l1 = [v for d in donor for v in d["l1_tissue"].values()]
    all_l1g = [v for d in donor for v in d["l1_tissue_general"].values()]

    # (2) tissue-stratified cell-level splits
    strat = []
    for s in range(N_SPLIT):
        inA = tissue_stratified_split(o, types, s)
        on, k = floor_run(a, o, types, genes, inA)
        strat.append({"seed": s, "obs_null": on, "pca_k": k,
                      "median_l1_tissue": float(np.median(list(composition_l1(o, types, inA, "tissue").values())))})

    # (3) best-of-200 donor assignment by summed tissue L1
    rng = np.random.default_rng(SEED)
    best, n_eligible = None, 0
    tot = Mx.sum(1)
    for _ in range(N_ASSIGN):
        part = np.zeros(len(donors), bool)
        part[rng.permutation(len(donors))[:len(donors) // 2]] = True
        nA = Mx[:, part].sum(1)
        if not ((nA >= MIN_HALF).all() and ((tot - nA) >= MIN_HALF).all()):
            continue
        n_eligible += 1
        inA = np.isin(o["donor_id"], [donors[i] for i in np.where(part)[0]])
        s1 = sum(composition_l1(o, types, inA, "tissue").values())
        if best is None or s1 < best[0]:
            best = (s1, part.copy())
    inA = np.isin(o["donor_id"], [donors[i] for i in np.where(best[1])[0]])
    on3, k3 = floor_run(a, o, types, genes, inA)

    f1 = float(np.median([d["obs_null"] for d in donor]))
    f2 = float(np.median([d["obs_null"] for d in strat]))
    rule = ("floor is composition" if f2 <= 0.20 else
            "floor is not composition; unexplained" if f2 >= 0.30 else "rule silent (0.20 < tissue-stratified floor < 0.30)")
    out = {"donor_partitions_1d": {"obs_null_median": f1, "obs_null_range": [min(d["obs_null"] for d in donor), max(d["obs_null"] for d in donor)],
                                   "reproduces_1d_json_max_abs_diff": float(max(abs(d["obs_null"] - d["obs_null_1d_json"]) for d in donor)),
                                   "pca_k": [d["pca_k"] for d in donor],
                                   "l1_tissue_median": float(np.median(all_l1)), "l1_tissue_iqr": [float(np.percentile(all_l1, 25)), float(np.percentile(all_l1, 75))],
                                   "l1_tissue_general_median": float(np.median(all_l1g)),
                                   "sum_l1_tissue_median": float(np.median([d["sum_l1_tissue"] for d in donor])),
                                   "per_split": donor},
           "tissue_stratified": {"obs_null_median": f2, "obs_null_range": [min(d["obs_null"] for d in strat), max(d["obs_null"] for d in strat)],
                                 "pca_k": [d["pca_k"] for d in strat], "per_seed": strat},
           "donor_by_tissue_best_of_200": {"obs_null": on3, "pca_k": k3, "sum_l1_tissue": float(best[0]),
                                           "n_eligible_of_200": n_eligible,
                                           "donors_A": [donors[i] for i in np.where(best[1])[0]]},
           "excess": {"donor_1d": excess(f1), "tissue_stratified": excess(f2), "donor_by_tissue": excess(on3)},
           "verdict": rule}
    with open(HERE / "v6_within_atlas_floor.json", "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk not in ("per_split", "per_seed")} if isinstance(v, dict) else v
                      for k, v in out.items()}, indent=1)[:5000])


if __name__ == "__main__":
    main()
