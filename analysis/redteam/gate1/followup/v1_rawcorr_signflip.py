"""Gate 1 follow-up, V1: the raw-correlation sign flip (PanSci, pearson_dist = -0.859 in 1b).

Tabulates 1b's cross-atlas concordances, then tests the protocol-composition explanation for the
PanSci pair: per type and arm, the fraction of the centroid's total expression mass in
(a) mitochondrially encoded genes, (b) ribosomal protein genes, (c) MALAT1 + NEAT1, correlated
(Spearman, 16 types) with the pair's per-type pearson_dist. Definitions are fixed in
IMPLEMENTATION_NOTES_followup.md (V1).

Rule (PLAN.md, V1): |rho| > 0.6 with any fraction -> the raw-correlation ranking for that pair is a
protocol-composition artifact, and raw expression correlation is recorded as protocol-fragile.
Otherwise "unexplained"; both metrics are carried forward.

Usage (repo root):  python analysis/redteam/gate1/followup/v1_rawcorr_signflip.py
"""
import importlib.util, json, re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
G1 = HERE.parent
spec = importlib.util.spec_from_file_location("g1b", G1 / "gate1_genespace_concordance.py")
g1b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g1b)
RIBO_RE = re.compile(r"^(RPL|RPS|Rpl|Rps)\d")   # analysis/sensitivity_analyses/layer1_exclusion.py


def main():
    res = json.load(open(G1 / "gate1_genespace_concordance_results.json"))
    table = {pair: {"matched_n": v["matched_n"],
                    "metrics": {m: {"rho": x["rho"], "ci95_fisher": x["ci95_fisher"], "ci95_bootstrap": x["ci95_bootstrap"]}
                                for m, x in v["metrics"].items()}}
             for pair, v in res["cross_atlas"].items()}

    H, M = g1b.load_primary()
    genes = H.columns.intersection(M.columns)
    R = pd.read_csv("data/centroids/pansci_16type_centroids.csv", index_col=0)
    types = [t for t in R.index if t in H.index]
    g = genes.intersection(R.columns)
    Hs, Ms, Rs = H.loc[types, g], M.loc[types, g], R.loc[types, g]
    rep = g1b.divergences(Hs, Rs)
    pri = g1b.divergences(Hs, Ms)
    check = float(spearmanr(pri["pearson_dist"], rep["pearson_dist"]).correlation)
    assert abs(round(check, 3) - res["cross_atlas"]["PanSci (mouse arm replaced)"]["metrics"]["pearson_dist"]["rho"]) < 1e-9

    orth = pd.read_csv("data/phase1/orthologs_human_mouse.csv")
    sym = orth.drop_duplicates("human_ensembl_id").set_index("human_ensembl_id")["human_gene_name"].astype(str)
    mito = [x for x in g if sym.get(x, "").startswith("MT-")]
    ribo_ens = set(orth.loc[orth["human_gene_name"].astype(str).str.match(RIBO_RE)
                            | orth["mouse_gene_name"].astype(str).str.match(RIBO_RE), "human_ensembl_id"])
    ribo = [x for x in g if x in ribo_ens]
    lnc = [x for x in g if sym.get(x, "") in ("MALAT1", "NEAT1")]
    sets = {"a_mito_encoded": mito, "b_ribosomal_protein": ribo, "c_MALAT1_NEAT1": lnc}

    per_type, rule = {}, {}
    tot_h, tot_r = Hs.sum(1), Rs.sum(1)
    for name, gs in sets.items():
        if not gs:
            rule[name] = {"n_genes_in_space": 0, "rho": None,
                          "note": "no gene of this set is among the 16,959 one-to-one orthologs; fraction absent in both arms"}
            continue
        fh, fr = Hs[gs].sum(1) / tot_h, Rs[gs].sum(1) / tot_r
        diff = fr - fh
        r = spearmanr(rep["pearson_dist"], diff.values)
        rule[name] = {"n_genes_in_space": len(gs), "rho": round(float(r.correlation), 3), "p": float(r.pvalue),
                      "abs_rho_gt_0.6": bool(abs(r.correlation) > 0.6),
                      "fraction_TS_median": float(fh.median()), "fraction_PanSci_median": float(fr.median())}
        for t in types:
            per_type.setdefault(t, {})[name] = {"TS": float(fh[t]), "PanSci": float(fr[t]), "diff": float(diff[t])}
    for t, v in zip(types, rep["pearson_dist"]):
        per_type[t]["pearson_dist_PanSci_pair"] = float(v)
    artifact = any(v.get("abs_rho_gt_0.6") for v in rule.values())
    out = {"table_1b": table, "panSci_pair": {"n_types": len(types), "genes": int(len(g)),
                                                "concordance_check_pearson_dist": round(check, 3),
                                                "correlation_with_arm_difference": rule, "per_type": per_type},
           "verdict": ("protocol-composition artifact; raw expression correlation protocol-fragile"
                       if artifact else "unexplained; both metrics carried forward")}
    with open(HERE / "v1_rawcorr_signflip.json", "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps({"rule": rule, "verdict": out["verdict"], "check": check}, indent=1))


if __name__ == "__main__":
    main()
