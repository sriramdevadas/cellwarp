"""Gate 2, G3: the composition-matched configuration statistic.

Stage "cross" (TS x TMS; the primary's own cells from Gate 1, local):
  - Shared tissues: the 15 exact Census tissue_general labels shared by the two cell sets.
  - Types: the 29 types with >= 100 cells in T_i in both species (prep3_typesets.json). T_i is the
    set of shared tissues that hold cells of type i in both species.
  - Weighted (composition-matched). p_s(t) is species s's fraction of its type-i cells in T_i, and
    q = (p_h + p_m)/2. Each cell is weighted q(t)/p_s(t), so the centroid is sum_t q(t) mean_{s,t}.
  - Unweighted: the plain mean over the type's cells in the 15 shared tissues.
  - Primary pipeline, 10,000 permutations, human as reference. Reported with the deposited 0.522 and
    the excess over the tissue-matched within-atlas floor, (obs/null - 0.030)/(1 - 0.030).
  - Both transforms (Part 2 amendment): log1p CP10K (primary; the rule reads here) and log2(CPM + 1),
    computed exactly from the stored values as log2(100 (e^y - 1) + 1), with CPM over the 16,959
    genes.
Stage "same" (runs last): TS vs CellHint and TMS vs Sun2023 on shared tissues, with the same
construction. It uses the rebuilt arms (prep4_cellhint.py, prep5_sun2023.py) and the tissue
mapping in IMPLEMENTATION_NOTES.md's G3 addendum.

Rule (PLAN.md, G3):
  - Composition-matched human-mouse obs/null <= 0.30 -> most of the 0.52 is composition and
    protocol; the positive claim is understated. The species excess over the 0.03 floor is reported.
  - >= 0.45 -> composition contributes little; the 0.52 stands, floored.
  - A same-species composition-matched cross-atlas obs/null still above the composition-matched
    cross-species value -> protocol dominates even with composition controlled; the statistic needs
    a within-protocol requirement.

Output: g3_composition_matched.json, with per-type residuals, tissue mixtures and weights.

Usage (repo root):  python analysis/redteam/gate2/g3_composition_matched.py cross|same
"""
import contextlib, io, json, sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, "src")
import anndata as ad  # noqa: E402
from cellwarp.procrustes import pca_reduce_centroids, permutation_test, procrustes_align  # noqa: E402

HERE = Path(__file__).resolve().parent
OUTJ = HERE / "g3_composition_matched.json"
TS3 = json.load(open(HERE / "prep3_typesets.json"))
N_STD, SEED, FLOOR_TM, DEPOSITED = 10_000, 42, 0.030, 0.5222


def fit(cA, cB, types, genes):
    H, M = pd.DataFrame(cA, index=types, columns=genes), pd.DataFrame(cB, index=types, columns=genes)
    with contextlib.redirect_stdout(io.StringIO()):
        hp, mp, pca, ct = pca_reduce_centroids(H, M)
        r = procrustes_align(hp, mp)
        p, null = permutation_test(hp, mp, n_permutations=N_STD, seed=SEED)
    assert ct == list(types)
    on = float(r.distance / np.median(null))
    return {"obs_null": on, "p_value": float(p), "pca_k": int(pca.n_components_), "distance": float(r.distance),
            "null_median": float(np.median(null)), "excess_over_tissue_matched_floor": (on - FLOOR_TM) / (1 - FLOOR_TM),
            "per_type_residual": dict(zip(types, map(float, np.linalg.norm(r.aligned_target - r.centered_reference, axis=1))))}


def to_log2(X):
    Y = X.copy().astype(np.float64)
    Y.data = np.log2(100.0 * np.expm1(Y.data) + 1.0)
    return Y


def mean64(X, idx):
    return np.asarray(X[idx].sum(axis=0, dtype=np.float64)).ravel() / len(idx)


def composition_centroids(Xs, tissue, ctype, types, shared, Ti):
    """Weighted and unweighted centroids for two atlases. Xs, tissue, ctype: dicts keyed 'a', 'b'."""
    W, U, mix = {k: [] for k in Xs}, {k: [] for k in Xs}, {}
    for t in types:
        T = Ti[t]
        p = {}
        for k in Xs:
            m = ctype[k] == t
            c = pd.Series(tissue[k][m & np.isin(tissue[k], T)]).value_counts()
            p[k] = (c / c.sum()).reindex(T).fillna(0.0)
        q = (p["a"] + p["b"]) / 2
        mix[t] = {"T_i": T, "p_a": p["a"].to_dict(), "p_b": p["b"].to_dict(), "q": q.to_dict()}
        for k in Xs:
            m = ctype[k] == t
            W[k].append(sum(q[tt] * mean64(Xs[k], np.where(m & (tissue[k] == tt))[0]) for tt in T))
            U[k].append(mean64(Xs[k], np.where(m & np.isin(tissue[k], shared))[0]))
    return {k: np.vstack(v) for k, v in W.items()}, {k: np.vstack(v) for k, v in U.items()}, mix


def cross():
    g = TS3["G3_TS_TMS"]
    types, shared = g["types"], g["shared_tissue_general"]
    Ti = {t: g["per_type"][t]["T_i"] for t in types}
    ad_ = {k: ad.read_h5ad(p) for k, p in (("a", "data/redteam_gate1/ts_primary_cells.h5ad"),
                                            ("b", "data/redteam_gate1/tms/tms_primary_cells.h5ad"))}
    genes = list(ad_["a"].var_names)
    assert genes == list(ad_["b"].var_names)
    tissue = {k: a.obs["tissue_general"].astype(str).values for k, a in ad_.items()}
    ctype = {k: a.obs["cell_type"].astype(str).values for k, a in ad_.items()}
    out = {"shared_tissue_general": shared, "n_types": len(types), "types": types, "deposited_obs_null": DEPOSITED,
           "tissue_matched_within_atlas_floor": FLOOR_TM, "spaces": {}}
    for space in ("log1p_cp10k", "log2_cpm1"):
        Xs = {k: (a.X.tocsr() if space == "log1p_cp10k" else to_log2(a.X.tocsr())) for k, a in ad_.items()}
        Wc, Uc, mix = composition_centroids(Xs, tissue, ctype, types, shared, Ti)
        out["spaces"][space] = {"composition_matched": fit(Wc["a"], Wc["b"], types, genes),
                                "unweighted_shared_tissue": fit(Uc["a"], Uc["b"], types, genes)}
        out["mixtures"] = mix
        print(space, {k: round(v["obs_null"], 4) for k, v in out["spaces"][space].items()}, flush=True)
    cm = out["spaces"]["log1p_cp10k"]["composition_matched"]["obs_null"]
    out["cross_rule"] = {"composition_matched_obs_null_log1p": cm,
                         "reading": ("most of the reported 0.52 is composition and protocol; the positive claim is understated"
                                     if cm <= 0.30 else "composition contributes little; the 0.52 stands, floored" if cm >= 0.45
                                     else "between 0.30 and 0.45: no branch of the rule applies"),
                         "species_excess_over_0.03_floor": (cm - FLOOR_TM) / (1 - FLOOR_TM)}
    return out


SUN_TO_TMS = {"liver": "liver", "spleen": "spleen", "bone_marrow": "bone marrow", "lung": "lung", "kidney": "kidney",
              "aorta": "vasculature"}                       # G3 addendum; blood and intestine stay unmatched


def same_pair(A, B, tA, tB, cA, cB, types_all, genes, label):
    """Composition-matched (and unweighted, shared-tissue) obs/null between two atlases of one species."""
    shared = sorted(set(tA) & set(tB))
    Ti, keep = {}, []
    for t in types_all:
        T = sorted(set(tA[cA == t]) & set(tB[cB == t]) & set(shared))
        na = int(np.isin(tA[cA == t], T).sum()) if T else 0
        nb = int(np.isin(tB[cB == t], T).sum()) if T else 0
        Ti[t] = {"T_i": T, "cells": [na, nb]}
        if T and min(na, nb) >= 100:
            keep.append(t)
    Wc, Uc, mix = composition_centroids({"a": A, "b": B}, {"a": tA, "b": tB}, {"a": cA, "b": cB}, keep, shared,
                                        {t: Ti[t]["T_i"] for t in keep})
    return {"pair": label, "shared_tissues": shared, "types_considered": types_all, "types": keep, "n_types": len(keep),
            "per_type_tissues": Ti, "mixtures": mix,
            "composition_matched": fit(Wc["a"], Wc["b"], keep, genes),
            "unweighted_shared_tissue": fit(Uc["a"], Uc["b"], keep, genes)}


def same():
    ts = ad.read_h5ad("data/redteam_gate1/ts_primary_cells.h5ad")
    tms = ad.read_h5ad("data/redteam_gate1/tms/tms_primary_cells.h5ad")
    genes = list(ts.var_names)
    ch = ad.read_h5ad("data/redteam_gate2/cellhint/cellhint_cells.h5ad")
    sun = ad.read_h5ad("data/redteam_gate2/sun2023/sun2023_cells.h5ad")
    assert list(ch.var_names) == genes and list(sun.var_names) == genes
    ch_types = json.load(open("output/validation/cellhint_replication/cellhint_replication.json"))["procrustes"]["cell_types"]
    sun_types = list(pd.read_csv("data/centroids/sun2023_15type_centroids.csv", index_col=0, usecols=[0]).index)
    sun_tissue = np.array([SUN_TO_TMS.get(x, f"unmatched:{x}") for x in sun.obs["tissue"].astype(str)])
    res = {"tissue_mapping_sun2023_to_tms": SUN_TO_TMS,
           "gates": {"cellhint": json.load(open(HERE / "prep4_cellhint.json"))["gate"],
                     "sun2023": json.load(open(HERE / "prep5_sun2023.json"))["gate"]}}
    res["ts_vs_cellhint"] = same_pair(ts.X.tocsr(), ch.X.tocsr(), ts.obs["tissue_general"].astype(str).values,
                                      ch.obs["tissue_general"].astype(str).values, ts.obs["cell_type"].astype(str).values,
                                      ch.obs["our_type"].astype(str).values, ch_types, genes, "TS vs CellHint")
    res["tms_vs_sun2023"] = same_pair(tms.X.tocsr(), sun.X.tocsr(), tms.obs["tissue_general"].astype(str).values, sun_tissue,
                                      tms.obs["cell_type"].astype(str).values, sun.obs["cell_type"].astype(str).values,
                                      sun_types, genes, "TMS vs Sun2023")
    # cross-species (TS x TMS) composition-matched value on each same-species pair's types (matched n)
    g = TS3["G3_TS_TMS"]
    tissue = {"a": ts.obs["tissue_general"].astype(str).values, "b": tms.obs["tissue_general"].astype(str).values}
    ctype = {"a": ts.obs["cell_type"].astype(str).values, "b": tms.obs["cell_type"].astype(str).values}
    cross29 = json.load(open(OUTJ))["cross_species"]["spaces"]["log1p_cp10k"]["composition_matched"]["obs_null"]
    for key in ("ts_vs_cellhint", "tms_vs_sun2023"):
        tt = [t for t in res[key]["types"] if t in g["types"]]
        Wc, _, _ = composition_centroids({"a": ts.X.tocsr(), "b": tms.X.tocsr()}, tissue, ctype, tt, g["shared_tissue_general"],
                                         {t: g["per_type"][t]["T_i"] for t in tt})
        cm = fit(Wc["a"], Wc["b"], tt, genes)
        same_v = res[key]["composition_matched"]["obs_null"]
        res[key]["cross_species_on_same_types"] = {"types": tt, "n_types": len(tt), **cm}
        res[key]["rule"] = {"same_species_composition_matched": same_v, "cross_species_matched_types": cm["obs_null"],
                            "cross_species_29_types": cross29,
                            "protocol_dominates_matched_types": bool(same_v > cm["obs_null"]),
                            "protocol_dominates_vs_29_types": bool(same_v > cross29)}
    dom = [k for k in ("ts_vs_cellhint", "tms_vs_sun2023") if res[k]["rule"]["protocol_dominates_matched_types"]]
    res["reading"] = ("protocol dominates even with composition controlled; the statistic needs a within-protocol requirement, "
                      f"not a caveat ({', '.join(dom)})" if dom else
                      "no same-species composition-matched value exceeds the composition-matched cross-species value")
    return res


def main():
    stage = sys.argv[1] if len(sys.argv) > 1 else "cross"
    res = json.load(open(OUTJ)) if OUTJ.exists() else {}
    if stage == "cross":
        res["cross_species"] = cross()
        json.dump(res, open(OUTJ, "w"), indent=1)
        print(json.dumps(res["cross_species"]["cross_rule"], indent=1))
    else:
        res["same_species"] = same()
        json.dump(res, open(OUTJ, "w"), indent=1)
        s = res["same_species"]
        print(json.dumps({k: {kk: s[k][kk] for kk in ("n_types", "rule")} for k in ("ts_vs_cellhint", "tms_vs_sun2023")}, indent=1))
        print(s["reading"])


if __name__ == "__main__":
    main()
