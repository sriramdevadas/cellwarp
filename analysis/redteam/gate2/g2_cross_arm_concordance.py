"""Gate 2, G2: cross-arm concordance at matched phylogenetic depth.

For each comparison of two species pairs, the six metrics (V4's five alignment-free metrics and the
Procrustes residual; ruling 8) are computed on the comparison's shared type set S:
  - Procrustes is re-fit on S by the primary pipeline (matched n).
  - The alignment-free metrics come from 1b's divergences on S (the gene-standardized one depends
    on the set).
  - Concordance is Spearman rho over S, with a Fisher-z CI (SE 1.06/sqrt(n-3)) and a 2,000-resample
    type bootstrap CI, seed 42 (1b's rho_ci).
  - The first-named species of each pair is the reference.

Designs (types from prep3_typesets.json; >= 100 nuclei per type per species, rulings 5 and 6):
  Jorstad rhesus trio     human-rhesus, chimp-rhesus, gorilla-rhesus; S = their 42 common types; 3 pairings
  Jorstad marmoset trio   human-marmoset, chimp-marmoset, gorilla-marmoset; S = 43 types; 3 pairings
  no-shared-arm check     human-rhesus vs chimp-marmoset; S = 39 types
  HMBA                    human-macaque, human-marmoset, macaque-marmoset; S = the 50 types the
                          three pairs share; 3 pairings (each pair of pairs shares one arm)
Jorstad uses 10x nuclei and the 11,292 genes. HMBA uses the converted per-(donor, group) sums from
prep1_hmba.py (all donors; the macaque arm is the genus pool).

Rule (PLAN.md, G2; operational reading fixed in IMPLEMENTATION_NOTES.md). Each design is summarised
per metric by the median of its three pairings.
  - "Prediction holds": Procrustes < 0.5 and (genestd >= 0.7 or spearman_dist >= 0.7), in the
    rhesus trio and in HMBA.
  - "Pooled-atlas phenomenon": Procrustes >= 0.8 in both.
  - "Strongest negative finding": genestd and spearman_dist both < 0.5 in the rhesus trio.
  - Otherwise mixed: tabulate, no verdict.
  - The marmoset trio is classified the same way and reported.

Output: g2_cross_arm_concordance.json. Per-type vectors are retained; no per-type ranking claim is
made (PLAN.md, "Do not").

Usage (repo root):  python analysis/redteam/gate2/g2_cross_arm_concordance.py
"""
import contextlib, importlib.util, io, json, sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

sys.path.insert(0, "src")
import anndata as ad  # noqa: E402
from cellwarp.procrustes import pca_reduce_centroids, procrustes_align  # noqa: E402

HERE = Path(__file__).resolve().parent
OUTJ = HERE / "g2_cross_arm_concordance.json"
TS = json.load(open(HERE / "prep3_typesets.json"))
METRICS = ("procrustes_residual", "pearson_dist", "spearman_dist", "euclidean", "pearson_dist_genestd", "pearson_dist_specificity")


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()):
        s.loader.exec_module(m)
    return m


g1b = load("g1b", HERE.parent / "gate1" / "gate1_genespace_concordance.py")


def per_type(A, B, types, genes):
    H, M = pd.DataFrame(A, index=types, columns=genes), pd.DataFrame(B, index=types, columns=genes)
    with contextlib.redirect_stdout(io.StringIO()):
        hp, mp, pca, ct = pca_reduce_centroids(H, M)
        r = procrustes_align(hp, mp)
    assert ct == list(types)
    out = {"procrustes_residual": np.linalg.norm(r.aligned_target - r.centered_reference, axis=1)}
    out.update({k: np.asarray(v) for k, v in g1b.divergences(H, M).items()})
    return out, int(pca.n_components_)


def concord(v1, v2):
    r = float(spearmanr(v1, v2).correlation)
    ci = g1b.rho_ci(np.asarray(v1), np.asarray(v2))
    return {"rho": r, "n": ci["n"], "ci95_fisher": ci["ci95_fisher"], "ci95_bootstrap": ci["ci95_bootstrap"]}


def jorstad_centroids():
    need = {}
    for pair, types in TS["Jorstad"]["G2"]["pair_sets"].items():
        for s in pair.split("-"):
            need.setdefault(s, set()).update(types)
    cen = {}
    for s, types in need.items():
        a = ad.read_h5ad(f"data/redteam_gate2/jorstad/{s}.h5ad")
        X, ct = a.X.tocsr(), a.obs["cross_species_cluster"].astype(str).values
        cen[s] = {t: np.asarray(X[np.where(ct == t)[0]].mean(axis=0), dtype=np.float64).ravel() for t in sorted(types)}
        genes = list(a.var_names)
        del a, X
    return cen, genes


def hmba_centroids():
    pb = np.load("data/redteam_gate2/hmba/pseudobulk_gate2.npz", allow_pickle=True)
    pbd, pbg, nG = [str(x) for x in pb["donors"]], [str(x) for x in pb["groups"]], int(pb["nG"])
    acc, cnt = pb["acc_converted"], pb["count"]
    cen = {}
    for sp in ("Human", "Macaque", "Marmoset"):
        s, c = np.zeros((len(pbg), acc.shape[1])), np.zeros(len(pbg))
        for di, dsp in enumerate(pb["donor_species"]):
            if dsp == sp:
                s += acc[di * nG:(di + 1) * nG]
                c += cnt[di * nG:(di + 1) * nG]
        cen[sp.lower()] = {g: s[i] / c[i] for i, g in enumerate(pbg) if c[i] > 0}
    return cen, [str(x) for x in pb["genes_id"]]


def comparison(cen, genes, p1, p2, S):
    out = {"pairs": [p1, p2], "types": list(S), "n": len(S), "per_type": {}, "pca_k": {}}
    vecs = {}
    for p in (p1, p2):
        a, b = p.split("-")
        A = np.vstack([cen[a][t] for t in S])
        B = np.vstack([cen[b][t] for t in S])
        vecs[p], out["pca_k"][p] = per_type(A, B, S, genes)
        out["per_type"][p] = {mm: dict(zip(S, map(float, vecs[p][mm]))) for mm in METRICS}
    out["concordance"] = {mm: concord(vecs[p1][mm], vecs[p2][mm]) for mm in METRICS}
    return out


def design_summary(comps):
    return {mm: float(np.median([c["concordance"][mm]["rho"] for c in comps])) for mm in METRICS}


def classify(trio, hmba=None):
    """The G2 branches, from design medians. hmba=None classifies a trio on its own (the trio clauses only)."""
    pred = trio["procrustes_residual"] < 0.5 and (trio["pearson_dist_genestd"] >= 0.7 or trio["spearman_dist"] >= 0.7)
    pooled = trio["procrustes_residual"] >= 0.8
    neg = trio["pearson_dist_genestd"] < 0.5 and trio["spearman_dist"] < 0.5
    if hmba is not None:
        pred = pred and hmba["procrustes_residual"] < 0.5 and (hmba["pearson_dist_genestd"] >= 0.7 or hmba["spearman_dist"] >= 0.7)
        pooled = pooled and hmba["procrustes_residual"] >= 0.8
    hits = [name for name, v in (("prediction holds; the Procrustes instability is not a pooled-atlas artefact", pred),
                                 ("the Procrustes instability was a pooled-atlas phenomenon", pooled),
                                 ("fine-grained divergence rankings do not resolve even in the best available design "
                                  "(strongest negative finding)", neg)) if v]
    return {"prediction_holds": bool(pred), "pooled_atlas_phenomenon": bool(pooled), "strongest_negative": bool(neg),
            "reading": hits if hits else ["mixed; tabulate, no verdict"]}


def main():
    j = TS["Jorstad"]["G2"]
    cen, genes = jorstad_centroids()
    res = {"designs": {}}
    trios = {"rhesus_trio": (["human-rhesus", "chimp-rhesus", "gorilla-rhesus"], j["rhesus_trio_common"]),
             "marmoset_trio": (["human-marmoset", "chimp-marmoset", "gorilla-marmoset"], j["marmoset_trio_common"])}
    for name, (pairs, S) in trios.items():
        comps = [comparison(cen, genes, p1, p2, S) for p1, p2 in ((pairs[0], pairs[1]), (pairs[0], pairs[2]), (pairs[1], pairs[2]))]
        res["designs"][name] = {"dataset": "jorstad", "shared_arm": name.split("_")[0], "n_types": len(S), "comparisons": comps,
                                "median_over_pairings": design_summary(comps)}
    res["designs"]["no_shared_arm"] = {"dataset": "jorstad", "n_types": len(j["no_arm_shared_common"]),
                                       "comparisons": [comparison(cen, genes, "human-rhesus", "chimp-marmoset", j["no_arm_shared_common"])]}
    del cen
    hcen, hgenes = hmba_centroids()
    S = TS["HMBA"]["G2"]["common_set"]
    pairs = ["human-macaque", "human-marmoset", "macaque-marmoset"]
    comps = [comparison(hcen, hgenes, p1, p2, S) for p1, p2 in ((pairs[0], pairs[1]), (pairs[0], pairs[2]), (pairs[1], pairs[2]))]
    for c, arm in zip(comps, ("human", "macaque", "marmoset")):
        c["shared_arm"] = arm
    res["designs"]["hmba"] = {"dataset": "hmba", "n_types": len(S), "comparisons": comps, "median_over_pairings": design_summary(comps)}
    rt, mt, hm = (res["designs"][k]["median_over_pairings"] for k in ("rhesus_trio", "marmoset_trio", "hmba"))
    res["rule"] = {"verdict_design": "rhesus trio and HMBA", "reading": classify(rt, hm),
                   "rhesus_trio_alone": classify(rt), "marmoset_trio_alone": classify(mt),
                   "marmoset_trio_with_hmba": classify(mt, hm)}
    json.dump(res, open(OUTJ, "w"), indent=1)
    show = {k: {mm: round(v, 3) for mm, v in d["median_over_pairings"].items()} for k, d in res["designs"].items() if "median_over_pairings" in d}
    show["no_shared_arm"] = {mm: round(res["designs"]["no_shared_arm"]["comparisons"][0]["concordance"][mm]["rho"], 3) for mm in METRICS}
    print(json.dumps({"design_medians": show, "rule": res["rule"]}, indent=1))


if __name__ == "__main__":
    main()
