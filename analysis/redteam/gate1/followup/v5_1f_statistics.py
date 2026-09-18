"""Gate 1 follow-up, V5: the 1f statistics, stated as V5 asks.

Everything except one quantity is read from ../test1f_atlas_variance.json (computed in Gate 1):
Kendall's W on the 12-type complete block, the top-set overlap, and the ICC under both
optimizers (REML maximum over three optimizers; statsmodels' default L-BFGS alone) with z-scores
and with rank/n as input. Added here: W over all 17 1f analysis types, an incomplete block,
as (1 + (m - 1) * mean pairwise Spearman) / m with a within-atlas permutation p (10,000, seed 42).

Rule (PLAN.md, V5): top-set overlap p < 0.05 with ICC ~ 0 -> order unstable, membership of the
most-divergent set not; otherwise nothing is added to the 1f verdict. The ICC verdict is stated as
"ICC ~ 0, upper bound X".

Usage (repo root):  python analysis/redteam/gate1/followup/v5_1f_statistics.py
"""
import json
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
G1 = HERE.parent
SEED, N_PERM = 42, 10_000


def w_incomplete(z, atlases, types):
    """(1 + (m-1) rbar)/m, rbar = mean pairwise Spearman over atlas pairs on shared types."""
    rs = []
    for a, b in combinations(atlases, 2):
        S = [t for t in types if t in z[a] and t in z[b]]
        if len(S) >= 3:
            rs.append(spearmanr([z[a][t] for t in S], [z[b][t] for t in S]).correlation)
    m = len(atlases)
    rbar = float(np.mean(rs))
    return (1 + (m - 1) * rbar) / m, rbar, len(rs)


def main():
    f = json.load(open(G1 / "test1f_atlas_variance.json"))
    types = f["analysis_set"]["types"]
    zt = f["z_table"]                                  # type -> atlas -> z
    atlases = sorted({a for v in zt.values() for a in v})
    z = {a: {t: zt[t][a] for t in types if a in zt[t]} for a in atlases}
    w17, rbar, npairs = w_incomplete(z, atlases, types)
    rng = np.random.default_rng(SEED)
    null = np.empty(N_PERM)
    for b in range(N_PERM):
        zp = {}
        for a in atlases:
            ks = list(z[a]); vs = rng.permutation([z[a][k] for k in ks])
            zp[a] = dict(zip(ks, vs))
        null[b] = w_incomplete(zp, atlases, types)[0]
    icc = f["icc"]

    def icc_block(d):
        bt = d["bootstrap_over_types"]
        lb = d["all_optimizers"]["lbfgs"]
        return {"reml_max": {"point": d["icc_type"], "optimizer": d["optimizer"], "ci95": bt["ci95"]},
                "lbfgs_only": {"point": lb["icc_type"], "converged": lb["converged"],
                               "ci95": bt["sensitivity_lbfgs_only"]["ci95"],
                               "n_resamples_below_reml_max": bt["sensitivity_lbfgs_only"]["n_resamples_lbfgs_below_reml_max"]}}
    icc_tab = {"z_scores": icc_block(icc["z_scale"]), "rank_over_n": icc_block(icc["rank_over_n_scale_sensitivity"])}
    upper = {f"{inp}/{est}": v[est]["ci95"][1] for inp, v in icc_tab.items() for est in ("reml_max", "lbfgs_only")}
    top = f["top_set_overlap"]
    out = {"kendall_w": {"complete_block_12_types": f["icc"]["kendall_w_complete_block"],
                         "all_17_types_incomplete_block": {"W": w17, "mean_pairwise_spearman": rbar,
                                                           "n_atlas_pairs": npairs,
                                                           "p_perm": float((np.sum(null >= w17) + 1) / (N_PERM + 1))}},
           "top_set_overlap": {k: top[k] for k in ("k_per_atlas", "observed", "types_top_in_ge3", "null_mean", "null_sd", "p_perm")},
           "icc": icc_tab,
           "icc_verdict": "ICC ~ 0, upper bound " + ", ".join(f"{v:.3f} ({k})" for k, v in upper.items()),
           "rule": ("order unstable, membership of the most-divergent set not"
                    if top["p_perm"] < 0.05 else "nothing added to the 1f verdict (top-set overlap p = %.2f)" % top["p_perm"])}
    with open(HERE / "v5_1f_statistics.json", "w") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps({k: out[k] for k in ("kendall_w", "top_set_overlap", "icc_verdict", "rule")}, indent=1, default=str)[:3000])


if __name__ == "__main__":
    main()
