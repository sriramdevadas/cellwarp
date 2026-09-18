"""Gate 1, test 1f: is there any type-level divergence signal left once the atlas is accounted for?

Five human-mouse comparisons, each contributing the per-type residual magnitudes from its own
Procrustes run (so no rank fallback is needed):
  primary     output/phase2/scaled_35types/residuals_ranked.csv                      35 types
  Sun2023     output/validation/sun2023_replication_expanded/ranking_comparison.csv  15 types
  PanSci      output/validation/pansci_replication/ranking_comparison.csv            16 types
  CellHint L0 analysis/harmonized_replication/harmonized_residuals_cellhint_level0.csv 15 types
  pan-Census  analysis/census_replication/replication_residuals.csv                  22 types
Macaque and mouse lemur are excluded (different species pairs). Operational choices are fixed
in IMPLEMENTATION_NOTES.md (1f) and are not repeated here.

Pre-specified reading (PLAN.md, 1f):
  * ICC(type) CI includes 0 and leave-one-out consensus no better than the median single
    atlas -> no type-level divergence signal survives the atlas in current data
  * ICC(type) CI excludes 0, or consensus beats the best single atlas -> poolable signal
  * top-set overlap above null (p < 0.05) while ICC ~ 0 -> report sets, not ranks
Caveats (PLAN.md): the comparisons share arms with the primary, the design is unbalanced, n is
small; the intervals will be wide.

Usage (repo root):  python analysis/redteam/gate1/test1f_atlas_variance.py
"""
import json, warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy.stats import chi2, spearmanr

warnings.filterwarnings("ignore")
SEED, N_BOOT, N_PERM, MIN_COMPARISONS = 42, 2000, 10_000, 3
HERE = Path(__file__).resolve().parent


def load():
    s = {}
    s["primary"] = pd.read_csv("output/phase2/scaled_35types/residuals_ranked.csv").set_index("cell_type")["residual_magnitude"]
    s["Sun2023"] = pd.read_csv("output/validation/sun2023_replication_expanded/ranking_comparison.csv").set_index("cell_type")["sun2023_residual"]
    s["PanSci"] = pd.read_csv("output/validation/pansci_replication/ranking_comparison.csv").set_index("cell_type")["pansci_residual"]
    s["CellHint_L0"] = pd.read_csv("analysis/harmonized_replication/harmonized_residuals_cellhint_level0.csv").set_index("cell_type")["residual_magnitude"]
    s["pan_Census"] = pd.read_csv("analysis/census_replication/replication_residuals.csv").set_index("cell_type")["residual_magnitude"]
    return s


def master_table_check(s):
    """Ranks implied by the magnitudes against the deposited master_ranking_table.csv ranks."""
    m = pd.read_csv("analysis/cross_reference/master_ranking_table.csv").set_index("cell_type")
    cols = {"primary": "primary_rank", "Sun2023": "Sun2023_rank", "PanSci": "PanSci_rank",
            "CellHint_L0": "CellHint_rank", "pan_Census": "Pan_Census_rank"}
    out = {}
    for a, c in cols.items():
        r = s[a].rank(ascending=False, method="first")
        dep = m.loc[r.index, c]
        out[a] = {"n": int(len(r)), "ranks_identical": bool((dep.values == r.values).all())}
    return out


OPTIMIZERS = ("lbfgs", "powell", "nm")


def icc_mixedlm(df):
    """REML fit of z ~ 1 + (1|type) + (1|atlas). statsmodels' default optimizer stops short of the
    REML maximum when a variance component sits at the boundary (0), so the model is fit with a
    gradient and two derivative-free optimizers and the converged fit with the highest REML
    log-likelihood is kept: the REML estimate, independent of which optimizer found it."""
    d = df.copy()
    d["g"] = 1
    md = smf.mixedlm("z ~ 1", d, groups="g", re_formula="0",
                     vc_formula={"type": "0 + C(type)", "atlas": "0 + C(atlas)"})
    fits = []
    for meth in OPTIMIZERS:
        try:
            f = md.fit(reml=True, method=meth, maxiter=5000)
        except Exception:
            continue
        vc = dict(zip(md.exog_vc.names, np.asarray(f.vcomp, dtype=float)))
        fits.append((bool(f.converged), float(f.llf), meth, vc, float(f.scale)))
    if not fits:
        raise RuntimeError("no optimizer returned a fit")
    conv = [x for x in fits if x[0]] or fits
    ok, llf, meth, vc, vr = max(conv, key=lambda x: x[1])
    vt, va = max(vc["type"], 0.0), max(vc["atlas"], 0.0)
    return {"var_type": vt, "var_atlas": va, "var_resid": vr, "icc_type": vt / (vt + vr),
            "converged": ok, "reml_llf": llf, "optimizer": meth,
            "all_optimizers": {m: {"converged": c, "reml_llf": l, "icc_type": v["type"] / (v["type"] + s)}
                               for c, l, m, v, s in fits}}


def icc1_anova(df):
    """One-way ANOVA ICC(1) with type as the factor, unbalanced (n0 correction)."""
    g = df.groupby("type")["z"]
    k, N = g.ngroups, len(df)
    ni = g.size().values
    grand = df["z"].mean()
    msb = (ni * (g.mean().values - grand) ** 2).sum() / (k - 1)
    msw = ((df["z"] - g.transform("mean")) ** 2).sum() / (N - k)
    n0 = (N - (ni ** 2).sum() / N) / (k - 1)
    return float((msb - msw) / (msb + (n0 - 1) * msw))


def boot_icc(df, types, rng):
    """Percentile CI over types. Also kept, as a labelled sensitivity: the ICC statsmodels'
    default optimizer (lbfgs) alone returns on the same resamples, and how often its REML
    log-likelihood falls short of the best of the three optimizers."""
    vals, lb_vals, lb_short, failed = [], [], 0, 0
    for _ in range(N_BOOT):
        pick = rng.choice(types, size=len(types), replace=True)
        parts = []
        for j, t in enumerate(pick):
            p = df[df["type"] == t].copy()
            p["type"] = f"{t}#{j}"
            parts.append(p)
        try:
            r = icc_mixedlm(pd.concat(parts, ignore_index=True))
        except Exception:
            failed += 1
            continue
        if np.isfinite(r["icc_type"]):
            vals.append(r["icc_type"])
        else:
            failed += 1
        lb = r["all_optimizers"].get("lbfgs")
        if lb is not None and np.isfinite(lb["icc_type"]):
            lb_vals.append(max(lb["icc_type"], 0.0))
            lb_short += int(lb["reml_llf"] < r["reml_llf"] - 1e-6)
    v, w = np.array(vals), np.array(lb_vals)
    return {"ci95": [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))],
            "median": float(np.median(v)), "n_ok": int(len(v)), "n_failed": int(failed),
            "sensitivity_lbfgs_only": {"ci95": [float(np.percentile(w, 2.5)), float(np.percentile(w, 97.5))],
                                       "median": float(np.median(w)), "n": int(len(w)),
                                       "n_resamples_lbfgs_below_reml_max": int(lb_short)}}


def kendall_w(Z, rng):
    """Z: complete block, types x atlases. Ranks within each atlas."""
    R = Z.rank(axis=0).values
    n, m = R.shape

    def w_of(R):
        S = ((R.sum(1) - R.sum(1).mean()) ** 2).sum()
        return 12 * S / (m ** 2 * (n ** 3 - n))
    w = w_of(R)
    null = np.empty(N_PERM)
    for b in range(N_PERM):
        null[b] = w_of(np.column_stack([rng.permutation(R[:, j]) for j in range(m)]))
    return {"n_types": int(n), "m_atlases": int(m), "types": list(Z.index), "W": float(w),
            "chi2": float(m * (n - 1) * w), "df": int(n - 1),
            "p_chi2": float(chi2.sf(m * (n - 1) * w, n - 1)),
            "p_perm": float((np.sum(null >= w) + 1) / (N_PERM + 1))}


def main():
    s = load()
    atlases = list(s)
    z = {a: (v - v.mean()) / v.std(ddof=1) for a, v in s.items()}
    rk = {a: v.rank(ascending=True) / len(v) for a, v in s.items()}
    present = pd.DataFrame({a: pd.Series(True, index=v.index) for a, v in s.items()}).fillna(False)
    counts = present.sum(1)
    types = sorted(counts[counts >= MIN_COMPARISONS].index)
    long = pd.DataFrame([(t, a, float(z[a][t]), float(rk[a][t])) for t in types for a in atlases if t in z[a].index],
                        columns=["type", "atlas", "z", "rank_over_n"])
    out = {"seed": SEED, "comparisons": {a: {"n_types": int(len(v))} for a, v in s.items()},
           "master_table_rank_check": master_table_check(s),
           "analysis_set": {"min_comparisons": MIN_COMPARISONS, "n_types": len(types), "types": types,
                            "n_observations": int(len(long)),
                            "comparisons_per_type": {t: int(counts[t]) for t in types}},
           "z_table": {t: {a: round(float(z[a][t]), 4) for a in atlases if t in z[a].index} for t in types}}

    # 1. ICC(type)
    rng = np.random.default_rng(SEED)
    icc = icc_mixedlm(long)
    icc["bootstrap_over_types"] = boot_icc(long, np.array(types), rng)
    icc["icc1_anova_crosscheck"] = icc1_anova(long)
    lr = long.rename(columns={"z": "z_orig"}).rename(columns={"rank_over_n": "z"})
    icc_rank = icc_mixedlm(lr)
    icc_rank["bootstrap_over_types"] = boot_icc(lr, np.array(types), np.random.default_rng(SEED))
    complete = [t for t in types if all(t in z[a].index for a in atlases)]
    Zc = pd.DataFrame({a: z[a].loc[complete] for a in atlases})
    out["icc"] = {"z_scale": icc, "rank_over_n_scale_sensitivity": icc_rank,
                  "kendall_w_complete_block": kendall_w(Zc, np.random.default_rng(SEED))}

    # 2. leave-one-atlas-out consensus
    loao = {}
    for j in atlases:
        Tj = [t for t in types if t in z[j].index]
        cons = pd.Series({t: np.mean([z[i][t] for i in atlases if i != j and t in z[i].index]) for t in Tj})
        rc = float(spearmanr(cons.values, z[j].loc[Tj].values).correlation)
        singles = {}
        for i in atlases:
            if i == j:
                continue
            S = [t for t in types if t in z[i].index and t in z[j].index]
            if len(S) >= 5:
                singles[i] = {"n": len(S), "rho": float(spearmanr(z[i].loc[S].values, z[j].loc[S].values).correlation)}
        rs = np.array([v["rho"] for v in singles.values()])
        loao[j] = {"n_types": len(Tj), "rho_consensus": rc, "single_atlas": singles,
                   "best_single": float(rs.max()), "median_single": float(np.median(rs)),
                   "consensus_beats_best": bool(rc > rs.max()), "consensus_le_median": bool(rc <= np.median(rs))}
    n_beat = sum(v["consensus_beats_best"] for v in loao.values())
    n_le = sum(v["consensus_le_median"] for v in loao.values())
    out["leave_one_atlas_out"] = {"per_atlas": loao, "n_consensus_beats_best": n_beat,
                                  "n_consensus_le_median": n_le, "n_atlases": len(atlases)}

    # 3. top-set overlap
    k = {a: max(1, round(len([t for t in types if t in z[a].index]) / 4)) for a in atlases}
    A = {a: [t for t in types if t in z[a].index] for a in atlases}
    top = {a: list(z[a].loc[A[a]].sort_values(ascending=False).index[:k[a]]) for a in atlases}

    def stat(tops):
        c = pd.Series(0, index=types)
        for a in atlases:
            c[tops[a]] += 1
        return int((c >= 3).sum()), c
    obs, c_obs = stat(top)
    prng = np.random.default_rng(SEED)
    null = np.array([stat({a: list(prng.choice(A[a], size=k[a], replace=False)) for a in atlases})[0]
                     for _ in range(N_PERM)])
    out["top_set_overlap"] = {"k_per_atlas": k, "top_sets": top, "observed": obs,
                              "types_top_in_ge3": sorted(c_obs[c_obs >= 3].index.tolist()),
                              "top_counts": {t: int(c_obs[t]) for t in types if c_obs[t] > 0},
                              "null_mean": float(null.mean()), "null_sd": float(null.std()),
                              "p_perm": float((np.sum(null >= obs) + 1) / (N_PERM + 1))}

    # verdicts in the rule's own terms
    lo, hi = icc["bootstrap_over_types"]["ci95"]
    ci_includes_0 = lo < 1e-3
    majority = len(atlases) // 2 + 1
    out["verdict"] = {
        "icc_ci_includes_0": ci_includes_0, "icc_ci_lower": lo, "icc_ci_upper": hi,
        "consensus_no_better_than_median": n_le >= majority,
        "consensus_beats_best": n_beat >= majority,
        "rule_no_signal": bool(ci_includes_0 and n_le >= majority),
        "rule_poolable": bool((not ci_includes_0) or n_beat >= majority),
        "rule_sets_not_ranks": bool(out["top_set_overlap"]["p_perm"] < 0.05 and ci_includes_0)}
    print(json.dumps({k: out[k] for k in ("analysis_set", "icc", "leave_one_atlas_out", "top_set_overlap", "verdict")}, indent=1, default=str)[:12000])
    with open(HERE / "test1f_atlas_variance.json", "w") as f:
        json.dump(out, f, indent=2, default=str)


if __name__ == "__main__":
    main()
