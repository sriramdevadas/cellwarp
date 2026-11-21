#!/usr/bin/env python3
"""
RV17: variance components of the Procrustes-residual ranking, with the corrected columns (PLAN.md, "Brief 7").

Tests 1f (analysis/redteam/gate1/test1f_atlas_variance.py) and V5
(analysis/redteam/gate1/followup/v5_1f_statistics.py) are rerun with the pan-Census column replaced by the
corrected per-type residuals of RV10. Nothing else changes.

Which columns enter. 1f reads five human-mouse comparisons, each with the per-type residual magnitudes of its own
Procrustes run (its load(), lines 36-43): primary (35 types), Sun2023 (15), PanSci (16), CellHint level 0 (15) and
pan-Census (22). Its docstring: "Macaque and mouse lemur are excluded (different species pairs)". V5 computes
nothing from files of its own: it reads 1f's result (its z-table and its statistics). So the same five columns
enter V5, the mouse lemur column enters neither test, and the only column that changes is pan-Census.

The replacement. 1f takes residual magnitudes and derives z-scores and ranks from them itself (lines 156-157), so
the corrected column is RV10's corrected per-type residuals of the pan-Census pair on its 22 types
(rv10_pan_census_rebuild.json, step3_corrected.per_type_residuals); their ranks are RV10's corrected ranks.

Code used
  Imported and called unchanged from test1f_atlas_variance.py: load, master_table_check, icc_mixedlm, icc1_anova,
  boot_icc, kendall_w, and the constants SEED, N_BOOT, N_PERM, MIN_COMPARISONS, OPTIMIZERS.
  Imported and called unchanged from v5_1f_statistics.py: w_incomplete, and the constants SEED, N_PERM.
  Mirrored, because each main() writes its JSON beside the deposited script:
    test1f_atlas_variance.py main(), lines 154-235 (run_1f below; the line numbers are beside each line)
    v5_1f_statistics.py main(), lines 41-75 (run_v5 below), reading the 1f result passed through JSON as the
    script reads it from the file (the z-table is rounded to four decimals there).

Gate (PLAN.md): with the deposited columns the same code returns the stored 1f and V5 values. Every number of
the two stored JSON files is compared with the rerun; the gate passes if every one agrees to 1e-9 and every
non-numeric field is equal. If not, stop.

Run:  .venv/bin/python analysis/redteam/revision/rv17_variance_components_corrected.py   (from the repository root)
Output: analysis/redteam/revision/rv17_variance_components_corrected.json
No network. Nothing outside analysis/redteam/revision/ is written. About 2 x 4,000 bootstrap resamples of a
mixed model with three optimizers each.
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
import statsmodels
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[3]
REV = ROOT / "analysis" / "redteam" / "revision"
G1 = ROOT / "analysis" / "redteam" / "gate1"
JSON_PATH = REV / "rv17_variance_components_corrected.json"
P_1F = G1 / "test1f_atlas_variance.py"
P_V5 = G1 / "followup" / "v5_1f_statistics.py"
J_1F = G1 / "test1f_atlas_variance.json"
J_V5 = G1 / "followup" / "v5_1f_statistics.json"
J_RV10 = REV / "rv10_pan_census_rebuild.json"
J_RV11 = REV / "rv11_mouse_lemur_rebuild.json"
TOL = 1e-9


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


def run_1f(m, s):
    """test1f_atlas_variance.py main(), lines 154-235, with the dict of columns `s` handed in (line 154 is
    `s = load()`). Returns the dict the script writes."""
    atlases = list(s)                                                                             # 155
    z = {a: (v - v.mean()) / v.std(ddof=1) for a, v in s.items()}                                 # 156
    rk = {a: v.rank(ascending=True) / len(v) for a, v in s.items()}                               # 157
    present = pd.DataFrame({a: pd.Series(True, index=v.index) for a, v in s.items()}).fillna(False)   # 158
    counts = present.sum(1)                                                                       # 159
    types = sorted(counts[counts >= m.MIN_COMPARISONS].index)                                     # 160
    long = pd.DataFrame([(t, a, float(z[a][t]), float(rk[a][t])) for t in types for a in atlases if t in z[a].index],
                        columns=["type", "atlas", "z", "rank_over_n"])                            # 161-162
    out = {"seed": m.SEED, "comparisons": {a: {"n_types": int(len(v))} for a, v in s.items()},    # 163
           "master_table_rank_check": m.master_table_check(s),                                    # 164
           "analysis_set": {"min_comparisons": m.MIN_COMPARISONS, "n_types": len(types), "types": types,   # 165
                            "n_observations": int(len(long)),                                     # 166
                            "comparisons_per_type": {t: int(counts[t]) for t in types}},          # 167
           "z_table": {t: {a: round(float(z[a][t]), 4) for a in atlases if t in z[a].index} for t in types}}   # 168

    # 1. ICC(type)
    rng = np.random.default_rng(m.SEED)                                                           # 171
    icc = m.icc_mixedlm(long)                                                                     # 172
    icc["bootstrap_over_types"] = m.boot_icc(long, np.array(types), rng)                          # 173
    icc["icc1_anova_crosscheck"] = m.icc1_anova(long)                                             # 174
    lr = long.rename(columns={"z": "z_orig"}).rename(columns={"rank_over_n": "z"})                # 175
    icc_rank = m.icc_mixedlm(lr)                                                                  # 176
    icc_rank["bootstrap_over_types"] = m.boot_icc(lr, np.array(types), np.random.default_rng(m.SEED))   # 177
    complete = [t for t in types if all(t in z[a].index for a in atlases)]                        # 178
    Zc = pd.DataFrame({a: z[a].loc[complete] for a in atlases})                                   # 179
    out["icc"] = {"z_scale": icc, "rank_over_n_scale_sensitivity": icc_rank,                      # 180
                  "kendall_w_complete_block": m.kendall_w(Zc, np.random.default_rng(m.SEED))}     # 181

    # 2. leave-one-atlas-out consensus
    loao = {}                                                                                     # 184
    for j in atlases:                                                                             # 185
        Tj = [t for t in types if t in z[j].index]                                                # 186
        cons = pd.Series({t: np.mean([z[i][t] for i in atlases if i != j and t in z[i].index]) for t in Tj})   # 187
        rc = float(spearmanr(cons.values, z[j].loc[Tj].values).correlation)                       # 188
        singles = {}                                                                              # 189
        for i in atlases:                                                                         # 190
            if i == j:                                                                            # 191
                continue                                                                          # 192
            S = [t for t in types if t in z[i].index and t in z[j].index]                         # 193
            if len(S) >= 5:                                                                       # 194
                singles[i] = {"n": len(S), "rho": float(spearmanr(z[i].loc[S].values, z[j].loc[S].values).correlation)}   # 195
        rs = np.array([v["rho"] for v in singles.values()])                                       # 196
        loao[j] = {"n_types": len(Tj), "rho_consensus": rc, "single_atlas": singles,              # 197
                   "best_single": float(rs.max()), "median_single": float(np.median(rs)),         # 198
                   "consensus_beats_best": bool(rc > rs.max()), "consensus_le_median": bool(rc <= np.median(rs))}   # 199
    n_beat = sum(v["consensus_beats_best"] for v in loao.values())                                # 200
    n_le = sum(v["consensus_le_median"] for v in loao.values())                                   # 201
    out["leave_one_atlas_out"] = {"per_atlas": loao, "n_consensus_beats_best": n_beat,            # 202
                                  "n_consensus_le_median": n_le, "n_atlases": len(atlases)}       # 203

    # 3. top-set overlap
    k = {a: max(1, round(len([t for t in types if t in z[a].index]) / 4)) for a in atlases}       # 206
    A = {a: [t for t in types if t in z[a].index] for a in atlases}                               # 207
    top = {a: list(z[a].loc[A[a]].sort_values(ascending=False).index[:k[a]]) for a in atlases}    # 208

    def stat(tops):                                                                               # 210
        c = pd.Series(0, index=types)                                                             # 211
        for a in atlases:                                                                         # 212
            c[tops[a]] += 1                                                                       # 213
        return int((c >= 3).sum()), c                                                             # 214
    obs, c_obs = stat(top)                                                                        # 215
    prng = np.random.default_rng(m.SEED)                                                          # 216
    null = np.array([stat({a: list(prng.choice(A[a], size=k[a], replace=False)) for a in atlases})[0]   # 217
                     for _ in range(m.N_PERM)])                                                   # 218
    out["top_set_overlap"] = {"k_per_atlas": k, "top_sets": top, "observed": obs,                 # 219
                              "types_top_in_ge3": sorted(c_obs[c_obs >= 3].index.tolist()),       # 220
                              "top_counts": {t: int(c_obs[t]) for t in types if c_obs[t] > 0},    # 221
                              "null_mean": float(null.mean()), "null_sd": float(null.std()),      # 222
                              "p_perm": float((np.sum(null >= obs) + 1) / (m.N_PERM + 1))}        # 223

    # verdicts in the rule's own terms
    lo, hi = icc["bootstrap_over_types"]["ci95"]                                                  # 226
    ci_includes_0 = lo < 1e-3                                                                     # 227
    majority = len(atlases) // 2 + 1                                                              # 228
    out["verdict"] = {                                                                            # 229
        "icc_ci_includes_0": ci_includes_0, "icc_ci_lower": lo, "icc_ci_upper": hi,               # 230
        "consensus_no_better_than_median": n_le >= majority,                                      # 231
        "consensus_beats_best": n_beat >= majority,                                               # 232
        "rule_no_signal": bool(ci_includes_0 and n_le >= majority),                               # 233
        "rule_poolable": bool((not ci_includes_0) or n_beat >= majority),                         # 234
        "rule_sets_not_ranks": bool(out["top_set_overlap"]["p_perm"] < 0.05 and ci_includes_0)}   # 235
    return out


def as_stored(out):
    """The dict as the script stores and re-reads it: json.dump(out, f, indent=2, default=str), then json.load."""
    return json.loads(json.dumps(out, indent=2, default=str))


def run_v5(m5, f):
    """v5_1f_statistics.py main(), lines 41-75, with the 1f result `f` handed in (line 41 reads it from the
    file). Returns the dict the script writes."""
    from itertools import combinations  # noqa: F401  (w_incomplete, imported, does the pairing)
    types = f["analysis_set"]["types"]                                                            # 42
    zt = f["z_table"]                                                                             # 43
    atlases = sorted({a for v in zt.values() for a in v})                                         # 44
    z = {a: {t: zt[t][a] for t in types if a in zt[t]} for a in atlases}                          # 45
    w17, rbar, npairs = m5.w_incomplete(z, atlases, types)                                        # 46
    rng = np.random.default_rng(m5.SEED)                                                          # 47
    null = np.empty(m5.N_PERM)                                                                    # 48
    for b in range(m5.N_PERM):                                                                    # 49
        zp = {}                                                                                   # 50
        for a in atlases:                                                                         # 51
            ks = list(z[a]); vs = rng.permutation([z[a][k] for k in ks])                          # 52
            zp[a] = dict(zip(ks, vs))                                                             # 53
        null[b] = m5.w_incomplete(zp, atlases, types)[0]                                          # 54
    icc = f["icc"]                                                                                # 55

    def icc_block(d):                                                                             # 57
        bt = d["bootstrap_over_types"]                                                            # 58
        lb = d["all_optimizers"]["lbfgs"]                                                         # 59
        return {"reml_max": {"point": d["icc_type"], "optimizer": d["optimizer"], "ci95": bt["ci95"]},   # 60
                "lbfgs_only": {"point": lb["icc_type"], "converged": lb["converged"],             # 61
                               "ci95": bt["sensitivity_lbfgs_only"]["ci95"],                      # 62
                               "n_resamples_below_reml_max": bt["sensitivity_lbfgs_only"]["n_resamples_lbfgs_below_reml_max"]}}   # 63
    icc_tab = {"z_scores": icc_block(icc["z_scale"]), "rank_over_n": icc_block(icc["rank_over_n_scale_sensitivity"])}   # 64
    upper = {f"{inp}/{est}": v[est]["ci95"][1] for inp, v in icc_tab.items() for est in ("reml_max", "lbfgs_only")}   # 65
    top = f["top_set_overlap"]                                                                    # 66
    out = {"kendall_w": {"complete_block_12_types": f["icc"]["kendall_w_complete_block"],         # 67
                         "all_17_types_incomplete_block": {"W": w17, "mean_pairwise_spearman": rbar,   # 68
                                                           "n_atlas_pairs": npairs,               # 69
                                                           "p_perm": float((np.sum(null >= w17) + 1) / (m5.N_PERM + 1))}},   # 70
           "top_set_overlap": {k: top[k] for k in ("k_per_atlas", "observed", "types_top_in_ge3", "null_mean", "null_sd", "p_perm")},   # 71
           "icc": icc_tab,                                                                        # 72
           "icc_verdict": "ICC ~ 0, upper bound " + ", ".join(f"{v:.3f} ({k})" for k, v in upper.items()),   # 73
           "rule": ("order unstable, membership of the most-divergent set not"                    # 74
                    if top["p_perm"] < 0.05 else "nothing added to the 1f verdict (top-set overlap p = %.2f)" % top["p_perm"])}   # 75
    return out


def compare(stored, rerun, path=""):
    """Every leaf of the stored JSON against the rerun. Returns (numbers compared, largest absolute difference,
    where, list of mismatches of any other kind)."""
    n, worst, where, bad = 0, 0.0, "", []
    if isinstance(stored, dict):
        if not isinstance(rerun, dict) or set(stored) != set(rerun):
            return 0, 0.0, "", [f"{path}: keys differ"]
        for k in stored:
            a = compare(stored[k], rerun[k], f"{path}/{k}")
            n += a[0]
            bad += a[3]
            if a[1] > worst:
                worst, where = a[1], a[2]
    elif isinstance(stored, list):
        if not isinstance(rerun, list) or len(stored) != len(rerun):
            return 0, 0.0, "", [f"{path}: lists differ in length"]
        for i, (x, y) in enumerate(zip(stored, rerun)):
            a = compare(x, y, f"{path}[{i}]")
            n += a[0]
            bad += a[3]
            if a[1] > worst:
                worst, where = a[1], a[2]
    elif isinstance(stored, bool) or isinstance(stored, str) or stored is None:
        if stored != rerun or type(stored) is not type(rerun):
            bad.append(f"{path}: {stored!r} != {rerun!r}")
    else:
        if isinstance(rerun, bool) or not isinstance(rerun, (int, float)):
            bad.append(f"{path}: {stored!r} != {rerun!r}")
        else:
            n, worst, where = 1, abs(float(stored) - float(rerun)), path
    return n, worst, where, bad


def headline(f, v):
    """The quantities the reading rule and the brief name, from a 1f result and its V5 result."""
    zs, rs = f["icc"]["z_scale"], f["icc"]["rank_over_n_scale_sensitivity"]
    kw = f["icc"]["kendall_w_complete_block"]
    lo = f["leave_one_atlas_out"]
    return {
        "icc_type_z_scale": zs["icc_type"], "icc_ci95": zs["bootstrap_over_types"]["ci95"],
        "variance_type_atlas_residual": [zs["var_type"], zs["var_atlas"], zs["var_resid"]],
        "icc_bootstrap_resamples_ok_failed": [zs["bootstrap_over_types"]["n_ok"], zs["bootstrap_over_types"]["n_failed"]],
        "icc_optimizer": zs["optimizer"], "icc_converged": zs["converged"],
        "icc1_anova_crosscheck": zs["icc1_anova_crosscheck"],
        "icc_lbfgs_only_point": zs["all_optimizers"]["lbfgs"]["icc_type"],
        "icc_lbfgs_only_ci95": zs["bootstrap_over_types"]["sensitivity_lbfgs_only"]["ci95"],
        "icc_lbfgs_resamples_below_reml_max": zs["bootstrap_over_types"]["sensitivity_lbfgs_only"]["n_resamples_lbfgs_below_reml_max"],
        "icc_type_rank_over_n_scale": rs["icc_type"], "icc_rank_over_n_ci95": rs["bootstrap_over_types"]["ci95"],
        "kendall_w_complete_block": {"W": kw["W"], "n_types": kw["n_types"], "m_atlases": kw["m_atlases"],
                                     "p_chi2": kw["p_chi2"], "p_perm": kw["p_perm"], "types": kw["types"]},
        "kendall_w_all_17_types": v["kendall_w"]["all_17_types_incomplete_block"],
        "top_set_overlap": {"observed": f["top_set_overlap"]["observed"],
                            "types_top_in_ge3": f["top_set_overlap"]["types_top_in_ge3"],
                            "null_mean": f["top_set_overlap"]["null_mean"], "null_sd": f["top_set_overlap"]["null_sd"],
                            "p_perm": f["top_set_overlap"]["p_perm"], "top_sets": f["top_set_overlap"]["top_sets"]},
        "leave_one_atlas_out": {
            "n_consensus_le_median": lo["n_consensus_le_median"], "n_consensus_beats_best": lo["n_consensus_beats_best"],
            "n_atlases": lo["n_atlases"],
            "per_atlas": {a: {"n_types": r["n_types"], "rho_consensus": r["rho_consensus"], "best_single": r["best_single"],
                              "best_single_atlas": max(r["single_atlas"], key=lambda i: r["single_atlas"][i]["rho"]),
                              "median_single": r["median_single"], "consensus_beats_best": r["consensus_beats_best"],
                              "consensus_le_median": r["consensus_le_median"],
                              "single_atlas": r["single_atlas"]} for a, r in lo["per_atlas"].items()}},
        "verdict_flags_of_1f": f["verdict"], "v5_rule": v["rule"], "v5_icc_verdict": v["icc_verdict"],
        "master_table_rank_check": f["master_table_rank_check"],
    }


def main():
    t0 = time.time()
    os.chdir(ROOT)                                       # both scripts read their inputs by paths relative to the root
    m1f = load_script(P_1F, "gate1_1f")
    m5 = load_script(P_V5, "gate1_v5")
    stored_1f = json.load(open(J_1F))
    stored_v5 = json.load(open(J_V5))
    rv10 = json.load(open(J_RV10))

    # ---- gate: the deposited columns
    s_dep = m1f.load()                                                                            # 1f line 154
    t1 = time.time()
    f_dep = as_stored(run_1f(m1f, s_dep))
    v_dep = as_stored(run_v5(m5, f_dep))
    t_dep = time.time() - t1
    n1, w1, where1, bad1 = compare(stored_1f, f_dep)
    n5, w5, where5, bad5 = compare(stored_v5, v_dep)
    gate = {
        "rule": "with the deposited columns the same code returns the stored 1f and V5 values",
        "tolerance": TOL,
        "test_1f": {"stored": str(J_1F.relative_to(ROOT)), "numbers_compared": n1, "largest_abs_difference": w1,
                    "at": where1, "other_mismatches": bad1},
        "v5": {"stored": str(J_V5.relative_to(ROOT)), "numbers_compared": n5, "largest_abs_difference": w5,
               "at": where5, "other_mismatches": bad5},
        "seconds": round(t_dep, 1),
    }
    gate["passed"] = bool(w1 <= TOL and w5 <= TOL and not bad1 and not bad5)

    columns = {a: {"n_types": int(len(v)), "source": src} for (a, v), src in zip(s_dep.items(), [
        "output/phase2/scaled_35types/residuals_ranked.csv, residual_magnitude",
        "output/validation/sun2023_replication_expanded/ranking_comparison.csv, sun2023_residual",
        "output/validation/pansci_replication/ranking_comparison.csv, pansci_residual",
        "analysis/harmonized_replication/harmonized_residuals_cellhint_level0.csv, residual_magnitude",
        "analysis/census_replication/replication_residuals.csv, residual_magnitude"])}

    out = {
        "test": "RV17",
        "title": "Variance components of the Procrustes-residual ranking, with the corrected columns",
        "script": "analysis/redteam/revision/rv17_variance_components_corrected.py",
        "date": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "environment": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__,
                        "scipy": scipy.__version__, "statsmodels": statsmodels.__version__},
        "imported_scripts_sha256": {str(p.relative_to(ROOT)): sha256_file(p) for p in (P_1F, P_V5)},
        "constants_of_1f": {"SEED": m1f.SEED, "N_BOOT": m1f.N_BOOT, "N_PERM": m1f.N_PERM,
                            "MIN_COMPARISONS": m1f.MIN_COMPARISONS, "OPTIMIZERS": list(m1f.OPTIMIZERS)},
        "columns_that_enter_1f": columns,
        "columns_that_enter_v5": "the same five, through the z-table and the statistics of the 1f result; V5 reads no "
                                 "other file",
        "mouse_lemur_and_macaque": "enter neither test (1f docstring: 'Macaque and mouse lemur are excluded (different "
                                   "species pairs)'); RV11's corrected mouse lemur residuals are therefore not used",
        "gate": gate,
    }
    if not gate["passed"]:
        out["stopped"] = "gate failed; PLAN.md: 'If not, stop.' The corrected column was not run."
        with open(JSON_PATH, "w") as fh:
            json.dump(out, fh, indent=1)
            fh.write("\n")
        print("GATE FAILED", json.dumps(gate, indent=1)[:3000])
        sys.exit(2)

    # ---- the corrected pan-Census column
    cor = rv10["step3_corrected"]["per_type_residuals"]
    dep_col = s_dep["pan_Census"]
    assert set(cor) == set(dep_col.index) and len(cor) == 22
    new_col = pd.Series([float(cor[t]) for t in dep_col.index], index=dep_col.index, name=dep_col.name)
    s_cor = dict(s_dep)
    s_cor["pan_Census"] = new_col
    assert list(s_cor) == list(s_dep)
    for a in s_dep:
        if a != "pan_Census":
            assert s_cor[a] is s_dep[a]
    t1 = time.time()
    f_cor = as_stored(run_1f(m1f, s_cor))
    v_cor = as_stored(run_v5(m5, f_cor))
    t_cor = time.time() - t1

    types17 = f_dep["analysis_set"]["types"]
    assert f_cor["analysis_set"] == f_dep["analysis_set"]
    zd = (dep_col - dep_col.mean()) / dep_col.std(ddof=1)
    zc = (new_col - new_col.mean()) / new_col.std(ddof=1)
    rd = dep_col.rank(ascending=False)
    rc = new_col.rank(ascending=False)
    column_change = {
        "source_deposited": "analysis/census_replication/replication_residuals.csv",
        "source_corrected": "rv10_pan_census_rebuild.json, step3_corrected.per_type_residuals",
        "types": 22, "types_in_the_17_type_analysis_set": int(sum(t in dep_col.index for t in types17)),
        "residuals_changed": int((dep_col.values != new_col.values).sum()),
        "ranks_changed": int((rd.values != rc.values).sum()),
        "spearman_deposited_corrected": float(spearmanr(dep_col.values, new_col.values).correlation),
        "per_type": {t: {"in_analysis_set": bool(t in types17),
                         "residual_deposited": float(dep_col[t]), "residual_corrected": float(new_col[t]),
                         "rank_deposited_1_is_largest": int(rd[t]), "rank_corrected_1_is_largest": int(rc[t]),
                         "z_deposited": float(zd[t]), "z_corrected": float(zc[t])} for t in dep_col.index},
        "other_four_columns_changed": False,
    }

    old, new = headline(f_dep, v_dep), headline(f_cor, v_cor)
    icc_new, (lo_new, hi_new) = new["icc_type_z_scale"], new["icc_ci95"]
    rounds_to_zero = bool(round(icc_new, 2) == 0.0)
    if rounds_to_zero:
        branch = ("first: the intraclass correlation rounds to 0.00, so the sentence 'cell type accounts for none of "
                  "the variance in rank' stays")
    elif icc_new > 0 and hi_new < 0.25:
        branch = ("second: the intraclass correlation is positive and the upper end of its interval is below 0.25, so "
                  "the text says 'little of the variance' and gives the value and interval")
    else:
        branch = "third: the text gives the value and interval with no such phrase"
    out.update({
        "pan_census_column": column_change,
        "old_deposited_columns": old,
        "new_corrected_pan_census_column": new,
        "full_1f_result_corrected": f_cor,
        "full_v5_result_corrected": v_cor,
        "reading_rule": {
            "replaced_values": "the intraclass correlation with its interval, Kendall's W with its p, the top-set "
                               "overlap p, and the count of atlases in which the consensus is no better than the "
                               "median single atlas",
            "icc_rounds_to_0.00": rounds_to_zero, "icc": icc_new, "icc_ci95": [lo_new, hi_new],
            "upper_end_below_0.25": bool(hi_new < 0.25),
            "icc_rank_over_n_scale_rounds_to_0.00": bool(round(new["icc_type_rank_over_n_scale"], 2) == 0.0),
            "branch": branch},
        "runtime_seconds": {"deposited_columns": round(t_dep, 1), "corrected_column": round(t_cor, 1),
                            "total": round(time.time() - t0, 1)},
    })
    with open(JSON_PATH, "w") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")

    print("gate:", json.dumps(gate, indent=1))
    for lab, h in (("OLD", old), ("NEW", new)):
        print(lab, "ICC", h["icc_type_z_scale"], h["icc_ci95"], "| var", h["variance_type_atlas_residual"],
              "| rank-scale ICC", h["icc_type_rank_over_n_scale"], h["icc_rank_over_n_ci95"],
              "| W12", round(h["kendall_w_complete_block"]["W"], 4), "p_chi2", round(h["kendall_w_complete_block"]["p_chi2"], 4),
              "p_perm", round(h["kendall_w_complete_block"]["p_perm"], 4),
              "| W17", round(h["kendall_w_all_17_types"]["W"], 4), "p", round(h["kendall_w_all_17_types"]["p_perm"], 4),
              "| top-set", h["top_set_overlap"]["observed"], h["top_set_overlap"]["types_top_in_ge3"],
              "p", round(h["top_set_overlap"]["p_perm"], 4),
              "| consensus <= median in", h["leave_one_atlas_out"]["n_consensus_le_median"], "of 5; beats best in",
              h["leave_one_atlas_out"]["n_consensus_beats_best"])
    print("branch:", branch)
    print(f"wrote {JSON_PATH.relative_to(ROOT)} in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
