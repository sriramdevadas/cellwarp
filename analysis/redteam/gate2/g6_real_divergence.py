"""Gate 2, G6: what does real divergence look like? This grounds G1's plant models; A7 scores criterion 2.

Pairs (human is species A in each), all nuclei of all donors, log1p CP10K centroids per matched type:
  Jorstad   human-rhesus (46 types) and human-marmoset (47): 10x nuclei, 11,292 genes
  HMBA      human-macaque (55): the deposit's matched set, 16,630 aligned genes, converted (A4)
  TS x TMS  human-mouse (35): the deposited centroids_{human,mouse}_35.csv, 16,959 genes
Type sets come from prep3_typesets.json.

Decomposition (PLAN.md, G6):
  - Centre each species on its grand centroid, the unweighted mean over the pair's types:
    c~_i = c_i - g.
  - The real displacement is d_i = c~B_i - c~A_i. Type i's specificity axis is v_i = c~A_i.
  - Q is an orthonormal basis of span{v_j}, from an SVD keeping singular values > 1e-10 x max (V4's
    rule).
  - (a) a_i = (d_i . v_i / |v_i|^2) v_i                     amplitude          -> identity-axis model
    (b) b_i = Q Q^T d_i - a_i                               direction change   -> direction-change model
    (c) c_i = d_i - Q Q^T d_i                               out of the span    -> random-direction model
  - Fractions are |.|^2 / |d_i|^2 and sum to 1.
Reported:
  - per-type fractions and magnitudes;
  - medians and IQRs per dataset (Jorstad pools its two pairs) and per pair;
  - per pair, Spearman rho of each component's magnitude against each of the six metrics' per-type
    divergence (Procrustes by the primary pipeline on that pair; the five alignment-free metrics from
    1b's divergences).

Designation (A7, which supersedes G6's "(a)+(b) >= 0.7 -> jointly primary"). Per dataset, the primary
model is the component with the largest median fraction and the secondary is the second-largest.
G6's two threshold clauses are reported as values only.

Criterion 2 (A7), stage "criterion2", reads g1_benchmark_transfer.json:
  - It is met if spearman_dist recovers the primary model at >= 0.7 and the secondary at >= 0.5, in
    both HMBA and Jorstad, each against its own designation.
  - Recovery is the median at all cells: scored against m for the identity axis, against
    ||delta_i|| for direction change and random direction.
  - All six metrics are scored. TS is graded and does not enter the verdict.
  - A non-candidate that passes when spearman_dist fails is recorded as post-hoc.

Output: g6_real_divergence.json.

Usage (repo root):  python analysis/redteam/gate2/g6_real_divergence.py              decomposition
                    python analysis/redteam/gate2/g6_real_divergence.py criterion2   criterion 2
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
OUTJ = HERE / "g6_real_divergence.json"
TYPESETS = json.load(open(HERE / "prep3_typesets.json"))
COMP_MODEL = {"a": "identity_axis", "b": "direction_change", "c": "random_direction"}
METRICS = ("procrustes_residual", "pearson_dist", "spearman_dist", "euclidean", "pearson_dist_genestd", "pearson_dist_specificity")
C2_SCORING = {"identity_axis": "m", "direction_change": "planted_norm", "random_direction": "planted_norm"}
CAND_PRIMARY, CAND_SECONDARY = "spearman_dist", "pearson_dist_genestd"


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()):
        s.loader.exec_module(m)
    return m


g1b = load("g1b", HERE.parent / "gate1" / "gate1_genespace_concordance.py")


def rho(a, b):
    return float(spearmanr(a, b).correlation)


def summ(v):
    v = np.asarray(v, float)
    q1, med, q3 = np.percentile(v, [25, 50, 75])
    return {"median": float(med), "q1": float(q1), "q3": float(q3), "min": float(v.min()), "max": float(v.max()), "n": int(len(v))}


def metrics(A, B, types, genes):
    H, M = pd.DataFrame(A, index=types, columns=genes), pd.DataFrame(B, index=types, columns=genes)
    with contextlib.redirect_stdout(io.StringIO()):
        hp, mp, pca, ct = pca_reduce_centroids(H, M)
        r = procrustes_align(hp, mp)
    assert ct == list(types)
    out = {"procrustes_residual": np.linalg.norm(r.aligned_target - r.centered_reference, axis=1)}
    out.update({k: np.asarray(v) for k, v in g1b.divergences(H, M).items()})
    return out, int(pca.n_components_)


def decompose(A, B, types, genes):
    At, Bt = A - A.mean(axis=0), B - B.mean(axis=0)
    d, V = Bt - At, At
    U, S, Vt = np.linalg.svd(V, full_matrices=False)
    Q = Vt[S > 1e-10 * S.max()]                             # rows: orthonormal basis of span{v_j}
    a = (np.sum(d * V, axis=1) / np.sum(V * V, axis=1))[:, None] * V
    p = (d @ Q.T) @ Q
    b, c = p - a, d - p
    dn2 = np.sum(d * d, axis=1)
    frac = {k: np.sum(x * x, axis=1) / dn2 for k, x in (("a", a), ("b", b), ("c", c))}
    assert np.allclose(frac["a"] + frac["b"] + frac["c"], 1.0, atol=1e-8)
    mag = {k: np.linalg.norm(x, axis=1) for k, x in (("a", a), ("b", b), ("c", c))}
    met, k = metrics(A, B, types, genes)
    corr = {comp: {mm: rho(mag[comp], met[mm]) for mm in METRICS} for comp in "abc"}
    return {"types": list(types), "n_types": len(types), "n_genes": len(genes), "span_rank": int(Q.shape[0]), "pca_k": k,
            "fractions": {kk: dict(zip(types, map(float, v))) for kk, v in frac.items()},
            "magnitudes": {kk: dict(zip(types, map(float, v))) for kk, v in mag.items()},
            "displacement_norm": dict(zip(types, map(float, np.sqrt(dn2)))),
            "metric_per_type": {mm: dict(zip(types, map(float, v))) for mm, v in met.items()},
            "rho_component_magnitude_vs_metric": corr,
            "summary": {kk: summ(v) for kk, v in frac.items()}, "summary_a_plus_b": summ(frac["a"] + frac["b"])}


def designate(fr):
    """fr: {'a': [...], 'b': [...], 'c': [...]} per-type fractions of one dataset."""
    med = {k: float(np.median(v)) for k, v in fr.items()}
    order = sorted(med, key=med.get, reverse=True)
    ab = np.asarray(fr["a"]) + np.asarray(fr["b"])
    return {"median_fraction": med, "ranked_components": order,
            "primary_model": COMP_MODEL[order[0]], "secondary_model": COMP_MODEL[order[1]],
            "g6_clause_values": {"median_a_plus_b": float(np.median(ab)), "median_a_plus_b_ge_0.7": bool(np.median(ab) >= 0.7),
                                 "median_c": med["c"], "median_c_ge_0.5": bool(med["c"] >= 0.5),
                                 "note": "reported only; A7 designates by the largest median fraction"}}


def jorstad_centroids(species, types_by_species):
    out = {}
    for s in species:
        a = ad.read_h5ad(f"data/redteam_gate2/jorstad/{s}.h5ad")
        X, ct = a.X.tocsr(), a.obs["cross_species_cluster"].astype(str).values
        out[s] = {t: np.asarray(X[np.where(ct == t)[0]].mean(axis=0), dtype=np.float64).ravel() for t in types_by_species[s]}
        genes = list(a.var_names)
        del a, X
    return out, genes


def decomposition_stage():
    res = {"pairs": {}, "datasets": {}}
    # Jorstad
    j = TYPESETS["Jorstad"]["G6"]
    need = {"human": sorted(set(j["human-rhesus"]) | set(j["human-marmoset"])), "rhesus": j["human-rhesus"], "marmoset": j["human-marmoset"]}
    cen, genes = jorstad_centroids(("human", "rhesus", "marmoset"), need)
    for other in ("rhesus", "marmoset"):
        types = j[f"human-{other}"]
        A = np.vstack([cen["human"][t] for t in types])
        B = np.vstack([cen[other][t] for t in types])
        res["pairs"][f"jorstad_human-{other}"] = decompose(A, B, types, genes)
    # HMBA
    types = TYPESETS["HMBA"]["G6"]["types"]
    pb = np.load("data/redteam_gate2/hmba/pseudobulk_gate2.npz", allow_pickle=True)
    pbd, pbg, nG = [str(x) for x in pb["donors"]], [str(x) for x in pb["groups"]], int(pb["nG"])
    acc, cnt = pb["acc_converted"], pb["count"]
    gi = np.array([pbg.index(t) for t in types])

    def cent(species):
        s, c = np.zeros((len(types), acc.shape[1])), np.zeros(len(types))
        for di, sp in enumerate(pb["donor_species"]):
            if sp == species:
                s += acc[di * nG + gi]
                c += cnt[di * nG + gi]
        return s / c[:, None]
    res["pairs"]["hmba_human-macaque"] = decompose(cent("Human"), cent("Macaque"), types, [str(x) for x in pb["genes_id"]])
    # TS x TMS
    H = pd.read_csv("output/phase2/scaled_35types/centroids_human_35.csv", index_col=0)
    M = pd.read_csv("output/phase2/scaled_35types/centroids_mouse_35.csv", index_col=0)
    assert list(H.index) == list(M.index) and list(H.columns) == list(M.columns)
    res["pairs"]["ts_human-mouse"] = decompose(H.values, M.values, list(H.index), list(H.columns))
    for ds, prs in (("jorstad", ("jorstad_human-rhesus", "jorstad_human-marmoset")), ("hmba", ("hmba_human-macaque",)),
                    ("ts", ("ts_human-mouse",))):
        fr = {k: [x for p in prs for x in res["pairs"][p]["fractions"][k].values()] for k in "abc"}
        res["datasets"][ds] = {"pairs": list(prs), "n_type_pair_values": len(fr["a"]),
                               "summary": {k: summ(v) for k, v in fr.items()}, **designate(fr),
                               "per_pair_designation": {p: designate({k: list(res["pairs"][p]["fractions"][k].values()) for k in "abc"})
                                                        for p in prs}}
        per = {p: res["datasets"][ds]["per_pair_designation"][p]["primary_model"] for p in prs}
        res["datasets"][ds]["per_pair_agrees_with_pooled"] = bool(all(v == res["datasets"][ds]["primary_model"] for v in per.values()))
    return res


def criterion2_stage(res):
    g1 = json.load(open(HERE / "g1_benchmark_transfer.json"))
    inputs = g1["criterion2_inputs"]
    assert inputs["scoring"] == C2_SCORING
    table = {}
    for ds in ("hmba", "jorstad", "ts"):
        des = res["datasets"][ds]
        prim, sec = des["primary_model"], des["secondary_model"]
        rows = {}
        for mm in METRICS:
            rp, rs = inputs[ds][prim][mm], inputs[ds][sec][mm]
            rows[mm] = {"primary_model_recovery": rp, "secondary_model_recovery": rs,
                        "passes": bool(rp >= 0.7 and rs >= 0.5)}
        table[ds] = {"primary_model": prim, "secondary_model": sec, "metrics": rows}
    new = ("hmba", "jorstad")
    met = all(table[d]["metrics"][CAND_PRIMARY]["passes"] for d in new)
    passing_all_new = [mm for mm in METRICS if all(table[d]["metrics"][mm]["passes"] for d in new)]
    if met:
        verdict = "criterion 2 met (spearman_dist, the pre-named primary candidate)"
        if not table["ts"]["metrics"][CAND_PRIMARY]["passes"]:
            verdict += "; TS fails where both new datasets pass: the recommendation is scoped to harmonized single-tissue designs"
    else:
        post = [mm for mm in passing_all_new if mm != CAND_PRIMARY]
        verdict = "criterion 2 not met as pre-specified" + (f"; post-hoc candidate(s): {', '.join(post)}" if post else "")
    res["criterion2"] = {"scoring": C2_SCORING, "candidates": {"primary": CAND_PRIMARY, "secondary": CAND_SECONDARY},
                         "thresholds": {"primary_model": 0.7, "secondary_model": 0.5}, "table": table,
                         "metrics_passing_in_both_new_datasets": passing_all_new, "verdict": verdict,
                         "alternative_scoring": {ds: {model: {mm: g1["datasets"][ds]["recovery_table"][model]["all"]
                                                              ["planted_norm" if C2_SCORING[model] == "m" else "m"][mm]["median"] for mm in METRICS}
                                                      for model in C2_SCORING} for ds in new},
                         "alternative_scoring_ts": {model: {mm: g1["ts_reference"]["profile"][model]["planted_norm" if C2_SCORING[model] == "m" else "m"][mm]
                                                            for mm in METRICS} for model in C2_SCORING}}
    return res


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "criterion2":
        res = criterion2_stage(json.load(open(OUTJ)))
    else:
        res = decomposition_stage()
    json.dump(res, open(OUTJ, "w"), indent=1)
    print(json.dumps({ds: {k: v[k] for k in ("median_fraction", "primary_model", "secondary_model", "g6_clause_values", "per_pair_agrees_with_pooled")}
                      for ds, v in res["datasets"].items()}, indent=1))
    if "criterion2" in res:
        print(json.dumps({"verdict": res["criterion2"]["verdict"],
                          "table": {d: {"primary": t["primary_model"], "secondary": t["secondary_model"],
                                        "spearman_dist": t["metrics"]["spearman_dist"], "genestd": t["metrics"]["pearson_dist_genestd"]}
                                    for d, t in res["criterion2"]["table"].items()}}, indent=1))


if __name__ == "__main__":
    main()
