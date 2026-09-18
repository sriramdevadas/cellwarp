"""Gate 1 follow-up, V7: "precise within an atlas", per metric, under a donor-half split.

For each of 1d's 20 TS donor partitions (12/12): human centroids from all cells of half A and of
half B, each paired with the deposited mouse 35-type centroids. Per-type divergence for the
Procrustes residual (1d's pipeline, joint PCA re-fit each time), pearson_dist and
pearson_dist_genestd (1b's divergences). Concordance = Spearman between the A-based and B-based
rankings over the 35 types; median and IQR per metric. Repeated with V6(2)'s 20 tissue-stratified
splits. Every per-type vector is kept, per split and half.

Rule (PLAN.md, V7), read on the donor partitions: Procrustes concordance >= 0.90 -> "precise within
an atlas" holds under donor-composition perturbation; < 0.75 -> it holds only under cell resampling
and the claim must be qualified. If an alignment-free metric exceeds the Procrustes value by > 0.15,
the precision gap is method-specific too.

Usage (repo root):  python analysis/redteam/gate1/followup/v7_within_atlas_precision.py
"""
import importlib.util, json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
G1 = HERE.parent
METRICS = ("procrustes_residual", "pearson_dist", "pearson_dist_genestd")


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


t1d = load("t1d", G1 / "test1d_plant_recover.py")
g1b = load("g1b", G1 / "gate1_genespace_concordance.py")
v6 = load("v6", HERE / "v6_within_atlas_floor.py")


def per_type(cH, M, types, genes):
    p = t1d.pipeline(cH, M, types, genes, with_null=False)
    d = g1b.divergences(pd.DataFrame(cH, index=types, columns=genes), pd.DataFrame(M, index=types, columns=genes))
    return {"procrustes_residual": p["resid"], "pearson_dist": np.asarray(d["pearson_dist"]),
            "pearson_dist_genestd": np.asarray(d["pearson_dist_genestd"]), "pca_k": p["k"]}


def run_family(a, o, types, genes, M, masks, label):
    reps = []
    for i, inA in enumerate(masks):
        cA, cB = v6.half_centroids(a, o, types, inA)
        A, B = per_type(cA, M, types, genes), per_type(cB, M, types, genes)
        reps.append({"split": i, "pca_k": [A["pca_k"], B["pca_k"]],
                     "concordance": {m: float(spearmanr(A[m], B[m]).correlation) for m in METRICS},
                     "per_type_A": {m: dict(zip(types, map(float, A[m]))) for m in METRICS},
                     "per_type_B": {m: dict(zip(types, map(float, B[m]))) for m in METRICS}})
    summ = {}
    for m in METRICS:
        v = np.array([r["concordance"][m] for r in reps])
        q1, med, q3 = np.percentile(v, [25, 50, 75])
        summ[m] = {"median": float(med), "q1": float(q1), "q3": float(q3), "min": float(v.min()), "max": float(v.max())}
    return {"family": label, "summary": summ, "replicates": reps}


def main():
    a, o = v6.load_cells()
    types = sorted(np.unique(o["cell_type"]))
    genes = list(a.var_names)
    M = pd.read_csv("output/phase2/scaled_35types/centroids_mouse_35.csv", index_col=0).loc[types, genes].values
    donors = sorted(np.unique(o["donor_id"]))
    Mx = np.array([[np.sum((o["cell_type"] == t) & (o["donor_id"] == d)) for d in donors] for t in types])
    parts, _ = t1d.draw_splits(Mx, donors)
    donor_masks = [np.isin(o["donor_id"], [donors[i] for i in np.where(p)[0]]) for p in parts]
    strat_masks = [v6.tissue_stratified_split(o, types, s) for s in range(v6.N_SPLIT)]
    donor = run_family(a, o, types, genes, M, donor_masks, "1d donor partitions (12/12)")
    strat = run_family(a, o, types, genes, M, strat_masks, "V6(2) tissue-stratified cell-level splits")
    pm = donor["summary"]["procrustes_residual"]["median"]
    verdict = ("holds under donor-composition perturbation" if pm >= 0.90 else
               "holds only under cell resampling; the precision claim must be qualified" if pm < 0.75 else
               "rule silent (0.75 <= Procrustes concordance < 0.90)")
    gap = {m: donor["summary"][m]["median"] - pm for m in ("pearson_dist", "pearson_dist_genestd")}
    out = {"types": types, "donor_split": donor, "tissue_stratified_split": strat, "verdict": verdict,
           "alignment_free_minus_procrustes_median": gap,
           "method_specific_precision_gap": {m: bool(g > 0.15) for m, g in gap.items()}}
    with open(HERE / "v7_within_atlas_precision.json", "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"donor": donor["summary"], "tissue_stratified": strat["summary"], "verdict": verdict,
                      "gap": gap, "method_specific": out["method_specific_precision_gap"]}, indent=1))


if __name__ == "__main__":
    main()
