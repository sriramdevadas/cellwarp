"""Gate 2, C3 (control for G2): is cross-arm reproducibility distinctiveness?

For every G2 comparison (g2_cross_arm_concordance.json), each pair's per-type divergence vector (G2's
stored values, on the comparison's type set S) is residualized within its pair with V3's rank_resid:
OLS of rank(metric) on the ranks of three covariates, with an intercept. The covariates:
  - the specificity norm of each of the pair's two species (V3's specnorm over the centroids of S:
    per-gene z across S's types, ddof 0, genes with SD 0 excluded);
  - the minimum over the two species of the type's nucleus count (all nuclei used for the centroid;
    10x only for Jorstad).
The adjusted concordance is the Spearman rho of the two residual vectors. Its CIs are a Fisher-z with
SE 1.06/sqrt(n - 6) (V3's convention for three covariates) and a 2,000-resample type bootstrap, seed
42 (1b's rho_ci on the residual vectors). The unadjusted value is G2's.

Rule (PLAN.md, C3; the reading is fixed in IMPLEMENTATION_NOTES.md, Part 2). Per metric; designs are
the median over their three pairings.
  - Adjusted >= 0.7 in both the rhesus trio and HMBA -> "reproducible beyond distinctiveness".
  - Unadjusted - adjusted > 0.3 in a design -> "reproducibility is substantially distinctiveness" in
    that design.
The marmoset trio and the no-shared-arm check are reported without the rule.

Output: c3_distinctiveness_control.json, with the residual vectors and covariates.

Usage (repo root):  python analysis/redteam/gate2/c3_distinctiveness_control.py
"""
import contextlib, importlib.util, io, json, sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

sys.path.insert(0, "src")
import anndata as ad  # noqa: E402

HERE = Path(__file__).resolve().parent
OUTJ = HERE / "c3_distinctiveness_control.json"
G2J = json.load(open(HERE / "g2_cross_arm_concordance.json"))
METRICS = ("procrustes_residual", "pearson_dist", "spearman_dist", "euclidean", "pearson_dist_genestd", "pearson_dist_specificity")
Z = 1.959963984540054


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()):
        s.loader.exec_module(m)
    return m


v3 = load("v3", HERE.parent / "gate1" / "followup" / "v3_divergence_vs_distinctiveness.py")
g1b = v3.g1b


def jorstad_inputs():
    """Per species: centroid per type and 10x nucleus count per type, over every type any G2 comparison uses."""
    need = {}
    for d in ("rhesus_trio", "marmoset_trio", "no_shared_arm"):
        for c in G2J["designs"][d]["comparisons"]:
            for p in c["pairs"]:
                for s in p.split("-"):
                    need.setdefault(s, set()).update(c["types"])
    cen, cnt = {}, {}
    for s, types in need.items():
        a = ad.read_h5ad(f"data/redteam_gate2/jorstad/{s}.h5ad")
        X, ct = a.X.tocsr(), a.obs["cross_species_cluster"].astype(str).values
        genes = list(a.var_names)
        cen[s] = {t: np.asarray(X[np.where(ct == t)[0]].mean(axis=0), dtype=np.float64).ravel() for t in sorted(types)}
        cnt[s] = {t: int((ct == t).sum()) for t in sorted(types)}
        del a, X
    return cen, cnt, genes


def hmba_inputs():
    pb = np.load("data/redteam_gate2/hmba/pseudobulk_gate2.npz", allow_pickle=True)
    pbd, pbg, nG = [str(x) for x in pb["donors"]], [str(x) for x in pb["groups"]], int(pb["nG"])
    acc, count = pb["acc_converted"], pb["count"]
    cen, cnt = {}, {}
    for sp in ("Human", "Macaque", "Marmoset"):
        s, c = np.zeros((len(pbg), acc.shape[1])), np.zeros(len(pbg))
        for di, dsp in enumerate(pb["donor_species"]):
            if dsp == sp:
                s += acc[di * nG:(di + 1) * nG]
                c += count[di * nG:(di + 1) * nG]
        cen[sp.lower()] = {g: s[i] / c[i] for i, g in enumerate(pbg) if c[i] > 0}
        cnt[sp.lower()] = {g: int(c[i]) for i, g in enumerate(pbg) if c[i] > 0}
    return cen, cnt, [str(x) for x in pb["genes_id"]]


def covariates(pair, S, cen, cnt, genes):
    a, b = pair.split("-")
    sa, _ = v3.specnorm(pd.DataFrame(np.vstack([cen[a][t] for t in S]), index=S, columns=genes))
    sb, _ = v3.specnorm(pd.DataFrame(np.vstack([cen[b][t] for t in S]), index=S, columns=genes))
    cmin = np.array([min(cnt[a][t], cnt[b][t]) for t in S], float)
    return np.column_stack([sa.values, sb.values, cmin]), {"specnorm_" + a: dict(zip(S, map(float, sa.values))),
                                                          "specnorm_" + b: dict(zip(S, map(float, sb.values))),
                                                          "cells_min": dict(zip(S, map(float, cmin)))}


def adjust(comp, cen, cnt, genes):
    S = comp["types"]
    p1, p2 = comp["pairs"]
    X1, cov1 = covariates(p1, S, cen, cnt, genes)
    X2, cov2 = covariates(p2, S, cen, cnt, genes)
    out = {"pairs": [p1, p2], "n": len(S), "covariates": {p1: cov1, p2: cov2}, "metrics": {}}
    for mm in METRICS:
        v1 = np.array([comp["per_type"][p1][mm][t] for t in S])
        v2 = np.array([comp["per_type"][p2][mm][t] for t in S])
        r1, r2 = v3.rank_resid(v1, X1), v3.rank_resid(v2, X2)
        adj = float(spearmanr(r1, r2).correlation)
        z, se = np.arctanh(adj), 1.06 / np.sqrt(len(S) - 6)
        boot = g1b.rho_ci(r1, r2)["ci95_bootstrap"]
        out["metrics"][mm] = {"unadjusted": comp["concordance"][mm]["rho"], "adjusted": adj,
                              "adjusted_ci95_fisher": [float(np.tanh(z - Z * se)), float(np.tanh(z + Z * se))],
                              "adjusted_ci95_bootstrap": boot,
                              "residuals": {p1: dict(zip(S, map(float, r1))), p2: dict(zip(S, map(float, r2)))}}
    return out


def main():
    jc, jn, jg = jorstad_inputs()
    hc, hn, hg = hmba_inputs()
    res = {"designs": {}}
    for d, des in G2J["designs"].items():
        cen, cnt, genes = (hc, hn, hg) if d == "hmba" else (jc, jn, jg)
        comps = [adjust(c, cen, cnt, genes) for c in des["comparisons"]]
        rec = {"comparisons": comps}
        if len(comps) == 3:
            rec["median_over_pairings"] = {mm: {"unadjusted": float(np.median([c["metrics"][mm]["unadjusted"] for c in comps])),
                                                "adjusted": float(np.median([c["metrics"][mm]["adjusted"] for c in comps]))}
                                           for mm in METRICS}
        res["designs"][d] = rec
    rule = {}
    for mm in METRICS:
        rt, hm = res["designs"]["rhesus_trio"]["median_over_pairings"][mm], res["designs"]["hmba"]["median_over_pairings"][mm]
        beyond = rt["adjusted"] >= 0.7 and hm["adjusted"] >= 0.7
        drops = {d: v["unadjusted"] - v["adjusted"] for d, v in (("rhesus_trio", rt), ("hmba", hm))}
        substantial = [d for d, v in drops.items() if v > 0.3]
        reading = ("reproducible beyond distinctiveness" if beyond else
                   f"reproducibility is substantially distinctiveness (in {', '.join(substantial)})" if substantial else
                   "neither branch")
        rule[mm] = {"adjusted_rhesus_trio": rt["adjusted"], "adjusted_hmba": hm["adjusted"], "drop": drops, "reading": reading}
    res["rule"] = rule
    json.dump(res, open(OUTJ, "w"), indent=1)
    for d, rec in res["designs"].items():
        if "median_over_pairings" in rec:
            print(d, {mm: (round(v["unadjusted"], 3), round(v["adjusted"], 3)) for mm, v in rec["median_over_pairings"].items()})
        else:
            c = rec["comparisons"][0]
            print(d, {mm: (round(v["unadjusted"], 3), round(v["adjusted"], 3)) for mm, v in c["metrics"].items()})
    print(json.dumps({mm: v["reading"] for mm, v in rule.items()}, indent=1))


if __name__ == "__main__":
    main()
