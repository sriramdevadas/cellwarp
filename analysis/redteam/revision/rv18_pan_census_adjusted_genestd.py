#!/usr/bin/env python3
"""
RV18: gene-standardized agreement on the pan-Census pair after adjustment (PLAN.md, block "Brief 7").

V3 (analysis/redteam/gate1/followup/v3_divergence_vs_distinctiveness.py) recomputed the cross-atlas concordance
of pearson_dist_genestd for Sun2023, PanSci and CellHint after rank-residualizing both per-type vectors on three
covariates. This script applies the same adjustment to the fourth pair, pan-Census (corrected centroids of RV10),
after showing that the function used here returns V3's three stored values.

Deposited red-team code used
  Imported and called unchanged:
    analysis/redteam/gate1/gate1_genespace_concordance.py: load_primary, divergences (the 1b measures)
    analysis/redteam/gate1/followup/v3_divergence_vs_distinctiveness.py: specnorm, rank_resid, COVS, Z
  Mirrored from v3_divergence_vs_distinctiveness.py main(), with the line numbers beside each mirrored line:
    60-72   the covariate table of the primary pair (35 types)
    88-107  the adjusted concordance of one pair (here the function adjusted_concordance and the loop that
            calls it for the three one-arm pairs)
  Mirrored from rv10_pan_census_rebuild.py lines 568-571: the types and genes of the pan-Census pair and of the
  primary pair recomputed on them.

Gate (PLAN.md): the same function returns V3's three stored adjusted values (0.668, 0.038, 0.761). If not, stop.

The covariates of the pan-Census pair. PLAN.md says "V3's adjustment, unchanged: both per-type vectors
rank-residualized on the specificity norm in each species and on the smaller cell count", and lists as data
"cells per type from RV10 and from the primary". V3 took all three covariates from the primary arms and
restricted them to the matched types (IMPLEMENTATION_NOTES_followup.md, V3); it used no cell count of a
replication arm. Two readings of the cell-count covariate follow, and both are computed, fixed here before any
value was seen:
  A  V3's covariate table as it is: specificity norm of the primary human and mouse arms (35 types), and the
     smaller of the two primary cell counts. RV10's cell counts are not used.
  B  the same two specificity norms, and the smaller of the four cell counts of the type: pan-Census human,
     pan-Census mouse (RV10), primary human, primary mouse.
The JSON also holds three variants that depart from V3's adjustment, marked as context; no rule reads them.

Run:  .venv/bin/python analysis/redteam/revision/rv18_pan_census_adjusted_genestd.py   (from the repository root)
Output: analysis/redteam/revision/rv18_pan_census_adjusted_genestd.json
No network. Nothing outside analysis/redteam/revision/ is written.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import platform
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
from scipy.stats import rankdata, spearmanr

ROOT = Path(__file__).resolve().parents[3]
REV = ROOT / "analysis" / "redteam" / "revision"
G1 = ROOT / "analysis" / "redteam" / "gate1"
JSON_PATH = REV / "rv18_pan_census_adjusted_genestd.json"

P_1B = G1 / "gate1_genespace_concordance.py"
P_V3 = G1 / "followup" / "v3_divergence_vs_distinctiveness.py"
J_V3 = G1 / "followup" / "v3_divergence_vs_distinctiveness.json"
J_1B = G1 / "gate1_genespace_concordance_results.json"
J_RV10 = REV / "rv10_pan_census_rebuild.json"
T_PC_H = REV / "rv10_pan_census_centroids_human_corrected.csv"
T_PC_M = REV / "rv10_pan_census_centroids_mouse_corrected.csv"
J_CELLS_H = G1 / "prep1d_primary_cells.json"
J_CELLS_M = G1 / "followup" / "prepV2_tms_cells.json"

V3_STORED_ADJUSTED = {"Sun2023": 0.668, "PanSci": 0.038, "CellHint": 0.761}     # PLAN.md, RV18, Gate


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_script(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def adjusted_concordance(v3, pri_vec, rep_vec, X):
    """v3_divergence_vs_distinctiveness.py lines 103-107, as a function: the Spearman correlation of the two
    rank residuals, and the Fisher interval with SE 1.06/sqrt(n - 3 - number of covariates)."""
    a = float(spearmanr(v3.rank_resid(pri_vec, X), v3.rank_resid(rep_vec, X)).correlation)        # line 103
    n = len(pri_vec)                                                                               # line 104
    z, se = np.arctanh(a), 1.06 / np.sqrt(n - 3 - X.shape[1])                                      # line 105
    lo, hi = float(np.tanh(z - v3.Z * se)), float(np.tanh(z + v3.Z * se))                          # line 107
    return {"n": int(n), "adjusted": a, "adjusted_ci95": [lo, hi], "se": float(se),
            "adjusted_rounded": round(a, 3), "adjusted_ci95_rounded": [round(lo, 3), round(hi, 3)],
            "interval_excludes_zero": bool(not (lo <= 0.0 <= hi))}


def main():
    t0 = time.time()
    os.chdir(ROOT)                      # the two imported scripts read their inputs by paths relative to the root
    g1b = load_script(P_1B, "gate1_1b")
    v3 = load_script(P_V3, "gate1_v3")
    assert v3.COVS == ["specnorm_h", "specnorm_m", "cells_min"]

    # ---- the covariate table of the primary pair: v3 main() lines 60-72
    H, M = g1b.load_primary()                                                                      # line 60
    genes = H.columns.intersection(M.columns)                                                      # line 61
    H, M = H[genes], M[genes]                                                                      # line 62
    types = list(H.index)                                                                          # line 63
    ch = json.load(open(J_CELLS_H))["selection"]["selected_counts_per_type"]                       # line 64
    cm = json.load(open(J_CELLS_M))["selection"]["selected_counts_per_type"]                       # line 65
    sh, ngh = v3.specnorm(H)                                                                       # line 66
    sm, ngm = v3.specnorm(M)                                                                       # line 67
    cov = pd.DataFrame({"cells_h": [ch[t] for t in types], "cells_m": [cm[t] for t in types],     # lines 68-71,
                        "specnorm_h": sh.values, "specnorm_m": sm.values}, index=types)           # the four columns used
    cov["cells_min"] = cov[["cells_h", "cells_m"]].min(1)                                          # line 72

    v3_json = json.load(open(J_V3))
    cov_check = {c: float(max(abs(cov.loc[t, c] - v3_json["covariates"][c][t]) for t in types))
                 for c in ("cells_h", "cells_m", "specnorm_h", "specnorm_m", "cells_min")}

    # ---- gate: the three one-arm pairs through the same function (v3 main() lines 88-107)
    arms = {"Sun2023": ("mouse", "data/centroids/sun2023_15type_centroids.csv"),                   # lines 88-90
            "PanSci": ("mouse", "data/centroids/pansci_16type_centroids.csv"),
            "CellHint": ("human", "output/validation/cellhint_replication/centroids_cellhint.csv")}
    g1 = json.load(open(J_1B))["cross_atlas"]                                                      # line 91
    gate_rows, vectors = {}, {}
    for (name, (side, path)), key in zip(arms.items(), g1):                                        # line 93
        R = pd.read_csv(path, index_col=0)                                                         # line 94
        tt = [t for t in R.index if t in H.index]                                                  # line 95
        g = genes.intersection(R.columns)                                                          # line 96
        Hs, Ms, Rs = H.loc[tt, g], M.loc[tt, g], R.loc[tt, g]                                      # line 97
        rep = g1b.divergences(Hs, Rs) if side == "mouse" else g1b.divergences(Rs, Ms)              # line 98
        pri = g1b.divergences(Hs, Ms)                                                              # line 99
        raw = float(spearmanr(pri["pearson_dist_genestd"], rep["pearson_dist_genestd"]).correlation)   # line 100
        X = cov.loc[tt, v3.COVS].values                                                            # line 102
        r = adjusted_concordance(v3, pri["pearson_dist_genestd"], rep["pearson_dist_genestd"], X)  # lines 103-107
        stored = v3_json["adjusted_cross_atlas_genestd"][name]
        r.update({"raw": raw, "raw_rounded": round(raw, 3), "genes": int(len(g)), "arm_replaced": side,
                  "one_b_stored_raw": g1[key]["metrics"]["pearson_dist_genestd"]["rho"],
                  "v3_stored": stored, "plan_value": V3_STORED_ADJUSTED[name],
                  "equals_v3_stored": bool(r["n"] == stored["n"] and round(raw, 3) == stored["raw"]
                                           and r["adjusted_rounded"] == stored["adjusted"]
                                           and r["adjusted_ci95_rounded"] == stored["adjusted_ci95"]),
                  "equals_plan_value": bool(r["adjusted_rounded"] == V3_STORED_ADJUSTED[name])})
        gate_rows[name] = r
        vectors[name] = {"types": tt, "primary_pair": [float(v) for v in pri["pearson_dist_genestd"]],
                         "replication_pair": [float(v) for v in rep["pearson_dist_genestd"]],
                         "covariates": {c: [float(v) for v in cov.loc[tt, c]] for c in v3.COVS}}
    gate = {"rule": "the same function returns V3's three stored adjusted values (0.668, 0.038, 0.761)",
            "covariate_table_max_abs_difference_from_v3_json": cov_check,
            "covariate_table_equals_v3": bool(max(cov_check.values()) == 0.0),
            "pairs": gate_rows,
            "passed": bool(all(r["equals_v3_stored"] and r["equals_plan_value"] for r in gate_rows.values()))}

    out = {
        "test": "RV18",
        "title": "Gene-standardized agreement on the pan-Census pair after adjustment",
        "script": "analysis/redteam/revision/rv18_pan_census_adjusted_genestd.py",
        "date": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "environment": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__,
                        "scipy": scipy.__version__},
        "imported_scripts_sha256": {str(p.relative_to(ROOT)): sha256_file(p) for p in (P_1B, P_V3)},
        "inputs_sha256": {str(p.relative_to(ROOT)): sha256_file(p) for p in (
            T_PC_H, T_PC_M, J_RV10, J_V3, J_1B, J_CELLS_H, J_CELLS_M,
            ROOT / "output/phase2/scaled_35types/centroids_human_35.csv",
            ROOT / "output/phase2/scaled_35types/centroids_mouse_35.csv")},
        "specnorm_genes_used": {"human": int(ngh), "mouse": int(ngm), "of": int(len(genes))},
        "gate": gate,
    }
    if not gate["passed"]:
        out["stopped"] = "gate failed; PLAN.md: 'If not, stop.' The pan-Census pair was not computed."
        with open(JSON_PATH, "w") as f:
            json.dump(out, f, indent=1)
            f.write("\n")
        print("GATE FAILED", json.dumps(gate_rows, indent=1))
        sys.exit(2)

    # ---- the pan-Census pair (rv10_pan_census_rebuild.py lines 568-571)
    hc = pd.read_csv(T_PC_H, index_col=0)
    mc = pd.read_csv(T_PC_M, index_col=0)
    tt = [t for t in hc.index if t in H.index]                                                     # rv10 line 568
    g = genes.intersection(hc.columns).intersection(mc.columns)                                    # rv10 line 569
    rep = g1b.divergences(hc.loc[tt, g], mc.loc[tt, g])                                            # rv10 line 570
    pri = g1b.divergences(H.loc[tt, g], M.loc[tt, g])                                              # rv10 line 571
    pv, rv = pri["pearson_dist_genestd"], rep["pearson_dist_genestd"]
    raw = float(spearmanr(pv, rv).correlation)
    n = len(tt)
    rv10 = json.load(open(J_RV10))
    stored_raw = rv10["step4_alternative_measures_as_1b"]["corrected"]["metrics"]["pearson_dist_genestd"]
    z, se3 = np.arctanh(raw), 1.06 / np.sqrt(n - 3)
    raw_ci = [float(np.tanh(z - 1.96 * se3)), float(np.tanh(z + 1.96 * se3))]                      # 1b's rho_ci (1.96)

    pc_cells = rv10["step3_corrected"]["cells_per_type"]                                           # [human, mouse]
    tab = cov.loc[tt, ["specnorm_h", "specnorm_m", "cells_h", "cells_m", "cells_min"]].copy()
    tab = tab.rename(columns={"cells_h": "cells_primary_human", "cells_m": "cells_primary_mouse",
                              "cells_min": "cells_min_reading_A"})
    tab["cells_pan_census_human"] = [int(pc_cells[t][0]) for t in tt]
    tab["cells_pan_census_mouse"] = [int(pc_cells[t][1]) for t in tt]
    tab["cells_min_reading_B"] = tab[["cells_primary_human", "cells_primary_mouse",
                                      "cells_pan_census_human", "cells_pan_census_mouse"]].min(1)
    tab["cells_min_pan_census_only"] = tab[["cells_pan_census_human", "cells_pan_census_mouse"]].min(1)

    X_A = tab[["specnorm_h", "specnorm_m", "cells_min_reading_A"]].values
    X_B = tab[["specnorm_h", "specnorm_m", "cells_min_reading_B"]].values
    assert np.array_equal(X_A, cov.loc[tt, v3.COVS].values)                                        # reading A is v3 line 102
    res_A = adjusted_concordance(v3, pv, rv, X_A)
    res_B = adjusted_concordance(v3, pv, rv, X_B)

    # ---- context, no reading of the rule produces these
    sh22, ng22h = v3.specnorm(H.loc[tt, g])
    sm22, ng22m = v3.specnorm(M.loc[tt, g])
    sph, ngph = v3.specnorm(hc.loc[tt, g])
    spm, ngpm = v3.specnorm(mc.loc[tt, g])
    tab["specnorm_h_primary_on_the_22_types_and_12816_genes"] = sh22.values
    tab["specnorm_m_primary_on_the_22_types_and_12816_genes"] = sm22.values
    tab["specnorm_h_pan_census"] = sph.values
    tab["specnorm_m_pan_census"] = spm.values
    context = {
        "cell_count_from_the_pan_census_arms_only": adjusted_concordance(
            v3, pv, rv, tab[["specnorm_h", "specnorm_m", "cells_min_pan_census_only"]].values),
        "specificity_norms_of_the_primary_arms_recomputed_on_the_22_types_and_12816_genes_cell_count_A": adjusted_concordance(
            v3, pv, rv, tab[["specnorm_h_primary_on_the_22_types_and_12816_genes",
                             "specnorm_m_primary_on_the_22_types_and_12816_genes", "cells_min_reading_A"]].values),
        "specificity_norms_of_the_pan_census_arms_cell_count_B": adjusted_concordance(
            v3, pv, rv, tab[["specnorm_h_pan_census", "specnorm_m_pan_census", "cells_min_reading_B"]].values),
        "note": "These three depart from V3's adjustment: V3 took its specificity norms from the primary arms over "
                "their 35 types and all genes, and its cell count from the primary arms. They show how far the "
                "adjusted value moves with the definition of the covariates. No rule reads them.",
    }

    def with_covariates(vec):
        return {c: float(spearmanr(vec, tab[c]).correlation) for c in tab.columns}

    ranks = pd.DataFrame({c: rankdata(tab[c]) for c in ("cells_min_reading_A", "cells_min_reading_B")}, index=tt)
    pan = {
        "types": tt, "n": n, "genes": int(len(g)),
        "unadjusted": {"rho": raw, "ci95_fisher_as_1b_SE_1.06_over_sqrt_n_minus_3": raw_ci,
                       "rv10_stored": stored_raw,
                       "equals_rv10_stored": bool(round(raw, 3) == stored_raw["rho"]
                                                  and [round(v, 3) for v in raw_ci] == stored_raw["ci95_fisher"])},
        "reading_A_v3_covariates_as_they_are": res_A,
        "reading_B_smaller_of_the_four_cell_counts": res_B,
        "readings_agree_on_the_value_to_three_decimals": bool(res_A["adjusted_rounded"] == res_B["adjusted_rounded"]
                                                              and res_A["adjusted_ci95_rounded"] == res_B["adjusted_ci95_rounded"]),
        "readings_agree_on_whether_the_interval_excludes_zero": bool(res_A["interval_excludes_zero"] == res_B["interval_excludes_zero"]),
        "types_whose_cell_count_covariate_differs_between_A_and_B": [
            t for t in tt if tab.loc[t, "cells_min_reading_A"] != tab.loc[t, "cells_min_reading_B"]],
        "rank_of_each_type_on_the_cell_count_covariate": {c: {t: float(ranks.loc[t, c]) for t in tt} for c in ranks.columns},
        "fisher_threshold_abs_rho_for_an_interval_that_excludes_zero": float(np.tanh(v3.Z * 1.06 / np.sqrt(n - 6))),
        "covariates_for_the_22_types": {c: {t: float(tab.loc[t, c]) for t in tt} for c in tab.columns},
        "per_type_pearson_dist_genestd": {"primary_pair_on_the_22_types_and_12816_genes": {t: float(v) for t, v in zip(tt, pv)},
                                          "pan_census_pair": {t: float(v) for t, v in zip(tt, rv)}},
        "spearman_of_each_vector_with_each_covariate": {"primary_pair": with_covariates(pv), "pan_census_pair": with_covariates(rv)},
        "specnorm_genes_used_context": {"primary_human_22": int(ng22h), "primary_mouse_22": int(ng22m),
                                        "pan_census_human": int(ngph), "pan_census_mouse": int(ngpm)},
        "context_no_rule_reads_it": context,
    }
    out["pan_census"] = pan

    # ---- the four pairs and the count k
    def row(name, r, raw_value, raw_interval):
        return {"pair": name, "n": r["n"], "unadjusted": raw_value, "unadjusted_ci95_fisher": raw_interval,
                "adjusted": r["adjusted"], "adjusted_ci95": r["adjusted_ci95"],
                "adjusted_rounded": r["adjusted_rounded"], "adjusted_ci95_rounded": r["adjusted_ci95_rounded"],
                "interval_excludes_zero": r["interval_excludes_zero"]}
    one_arm = [row(nm, gate_rows[nm], gate_rows[nm]["raw"], g1[key]["metrics"]["pearson_dist_genestd"]["ci95_fisher"])
               for nm, key in zip(arms, g1)]
    k3 = int(sum(r["interval_excludes_zero"] for r in one_arm))
    out["four_pairs"] = {
        "three_one_arm_pairs": one_arm,
        "pan_census_reading_A": row("pan-Census", res_A, raw, raw_ci),
        "pan_census_reading_B": row("pan-Census", res_B, raw, raw_ci),
        "k_reading_A": k3 + int(res_A["interval_excludes_zero"]),
        "k_reading_B": k3 + int(res_B["interval_excludes_zero"]),
    }
    same_value = pan["readings_agree_on_the_value_to_three_decimals"]
    same_k = out["four_pairs"]["k_reading_A"] == out["four_pairs"]["k_reading_B"]
    out["reading_rule"] = {
        "rule": "the manuscript gives the adjusted value and interval for each of the four pairs and says that the "
                "agreement holds after adjustment 'on k of the four pairs', where a pair counts if its adjusted "
                "interval excludes zero",
        "the_two_readings_give_the_same_k": bool(same_k),
        "the_two_readings_give_the_same_value_and_interval": bool(same_value),
    }
    out["runtime_seconds"] = round(time.time() - t0, 1)
    with open(JSON_PATH, "w") as f:
        json.dump(out, f, indent=1)
        f.write("\n")

    # ---- console summary
    print("covariate table equals V3's:", gate["covariate_table_equals_v3"], cov_check)
    for nm, r in gate_rows.items():
        print(f"gate {nm}: n={r['n']} raw={r['raw_rounded']} adjusted={r['adjusted_rounded']} {r['adjusted_ci95_rounded']} "
              f"| V3 stored {r['v3_stored']} | equal {r['equals_v3_stored']}")
    print("gate passed:", gate["passed"])
    print(f"pan-Census: n={n}, genes={len(g)}, raw={raw:.6f} {[round(v, 3) for v in raw_ci]} (RV10 stored {stored_raw['rho']})")
    for lab, r in (("A", res_A), ("B", res_B)):
        print(f"  reading {lab}: adjusted={r['adjusted']:.6f} CI {[round(v, 4) for v in r['adjusted_ci95']]} excludes zero: {r['interval_excludes_zero']}")
    for lab, r in context.items():
        if isinstance(r, dict):
            print(f"  context {lab}: adjusted={r['adjusted']:.4f} CI {[round(v, 3) for v in r['adjusted_ci95']]} excludes zero: {r['interval_excludes_zero']}")
    print("k:", out["four_pairs"]["k_reading_A"], out["four_pairs"]["k_reading_B"])
    print(tab[["specnorm_h", "specnorm_m", "cells_primary_human", "cells_primary_mouse", "cells_pan_census_human",
               "cells_pan_census_mouse", "cells_min_reading_A", "cells_min_reading_B"]].round(2).to_string())
    print(f"wrote {JSON_PATH.relative_to(ROOT)} in {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
