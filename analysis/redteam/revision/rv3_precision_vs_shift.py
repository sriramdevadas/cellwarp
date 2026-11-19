"""Brief 3, RV3: within-atlas precision against cross-atlas rank shift, at matched n.

PLAN.md (RV3) fixes the design and the reading rule. Deposited data plus the V8 refits; no network.

The deposited statistic (analysis/cross_reference/cross_reference_analysis.py, S13 row T59):
  Spearman rho between bootstrap_CI_width and mean_rank_shift over the types present in at least two
  of seven replication columns. That script has no main guard and rewrites its outputs when imported,
  so its definition is mirrored here (deposited_definition) and checked cell by cell against the
  deposited master_ranking_table.csv before anything else is computed.

Design steps (PLAN.md numbering)
  1. Reproduction gate from the deposited table: rho = -0.410, p = 0.073, n = 20 to three decimals.
     A failure stops the script (exit status 1).
  2. Primary recomputation: one substitution. In the four pooled cross-atlas comparisons (Sun2023, PanSci,
     CellHint level 0, pan-Census) both rankings come from the matched-n refits of V8:
       primary side      the primary re-fitted on the comparison's matched types
                         (v8_matched_n_reruns.json, rows.<name>.primary_matched_n_residuals; for CellHint
                         level 0 the deposited harmonized_residuals_primary_level0.csv that V8's gate reproduces)
       replication side  the replication residual table V8 correlates against
     The other three columns (CellHint_harmonized, Macaque, Mouse_lemur), the bootstrap CI widths and the
     inclusion rule stay as deposited. Reported: rho, p, n, the Fisher interval with SE 1.06/sqrt(n-3) as in
     V8, and a percentile bootstrap interval over types (10,000 resamples, seed 42).
  3. Sensitivity (labelled, no rule): the same statistic from the four pooled comparisons only.

The V8 refits are also recomputed here through the V8 script's own rerun() and compared with its JSON.

Usage (repo root):  .venv/bin/python analysis/redteam/revision/rv3_precision_vs_shift.py
Output: analysis/redteam/revision/rv3_precision_vs_shift.json
"""
import os
import sys

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True

import contextlib  # noqa: E402
import importlib.util  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

HERE = Path(__file__).resolve().parent
SEED = 42
N_BOOT = 10_000
MASTER = Path("analysis/cross_reference/master_ranking_table.csv")
V8_JSON = Path("analysis/redteam/gate1/followup/v8_matched_n_reruns.json")
V8_PY = Path("analysis/redteam/gate1/followup/v8_matched_n_reruns.py")
REPL_NAMES = ["Sun2023", "PanSci", "CellHint", "CellHint_harmonized", "Pan_Census", "Macaque", "Mouse_lemur"]   # deposited order
POOLED = ["Sun2023", "PanSci", "CellHint", "Pan_Census"]            # the four pooled cross-atlas comparisons
# replication-side sources: (file, cell-type column, residual column); deposited script lines 62-92
DEP_SOURCES = {
    "Sun2023": ("output/validation/sun2023_replication_expanded/ranking_comparison.csv", "cell_type", "sun2023_residual"),
    "PanSci": ("output/validation/pansci_replication/ranking_comparison.csv", "cell_type", "pansci_residual"),
    "CellHint": ("output/validation/cellhint_replication/ranking_comparison.csv", "cell_type", "cellhint_residual"),
    "CellHint_harmonized": ("analysis/harmonized_replication/harmonized_residuals_cellhint.csv", "cell_type", "residual_magnitude"),
    "Pan_Census": ("analysis/census_replication/ranking_comparison.csv", "cell_type", "replication_residual"),
    "Mouse_lemur": ("analysis/mouse_lemur/per_type_residuals.csv", "cell_type", "residual_magnitude"),
}
MACAQUE_JSON = "output/macaque_pipeline/reconstruction_qu12_results.json"
# matched-n sources, as V8 uses them: (V8 row name, replication file, residual column)
V8_SOURCES = {
    "Sun2023": ("Sun2023", "output/validation/sun2023_replication_expanded/ranking_comparison.csv", "sun2023_residual"),
    "PanSci": ("PanSci", "output/validation/pansci_replication/ranking_comparison.csv", "pansci_residual"),
    "Pan_Census": ("pan-Census", "analysis/census_replication/replication_residuals.csv", "residual_magnitude"),
}
LEVEL0_CELLHINT = "analysis/harmonized_replication/harmonized_residuals_cellhint_level0.csv"
LEVEL0_PRIMARY = "analysis/harmonized_replication/harmonized_residuals_primary_level0.csv"


def load_v8():
    spec = importlib.util.spec_from_file_location("v8", V8_PY)
    mod = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
    return mod


def ranks_and_shifts(primary_resid, repl_resid):
    """cross_reference_analysis.compute_ranks_and_shifts: both sides ranked among the shared types,
    rank 1 = largest residual, Series.rank(ascending=False).astype(int), shift = |difference|."""
    shared = [ct for ct in repl_resid if ct in primary_resid]
    df = pd.DataFrame({"cell_type": shared, "primary_residual": [primary_resid[ct] for ct in shared],
                       "repl_residual": [repl_resid[ct] for ct in shared]})
    df["primary_subset_rank"] = df["primary_residual"].rank(ascending=False).astype(int)
    df["repl_rank"] = df["repl_residual"].rank(ascending=False).astype(int)
    df["rank_shift"] = (df["primary_subset_rank"] - df["repl_rank"]).abs()
    return df.set_index("cell_type")


def deposited_definition():
    """Every replication column as the deposited script builds it (primary side = the 35-type fit,
    output/phase2/scaled_35types/residuals_ranked.csv, re-ranked within each replication's shared types)."""
    prim = pd.read_csv("output/phase2/scaled_35types/residuals_ranked.csv")
    primary_resid = dict(zip(prim["cell_type"], prim["residual_magnitude"]))
    primary_rank = dict(zip(prim["cell_type"], prim["rank"].astype(int)))
    repl = {}
    for name, (path, ct, col) in DEP_SOURCES.items():
        d = pd.read_csv(path)
        repl[name] = dict(zip(d[ct], d[col]))
    q = json.load(open(MACAQUE_JSON))
    repl["Macaque"] = {r["type"]: r["magnitude"] for r in q["per_type_residuals_ranked"]}
    cols = {name: ranks_and_shifts(primary_resid, repl[name]) for name in REPL_NAMES}
    return primary_resid, primary_rank, cols


def assemble(cols, all_types, names):
    """mean_rank_shift over the columns in `names` in which a type is present (deposited STEP 4)."""
    rows = []
    for ct in all_types:
        shifts = [int(cols[nm].loc[ct, "rank_shift"]) for nm in names if ct in cols[nm].index]
        rows.append({"cell_type": ct, "n_replications_present": len(shifts),
                     "mean_rank_shift": float(np.mean(shifts)) if shifts else np.nan,
                     **{f"{nm}_rank_shift": (int(cols[nm].loc[ct, "rank_shift"]) if ct in cols[nm].index else None) for nm in names}})
    return pd.DataFrame(rows).set_index("cell_type")


def fisher(rho, n, v8):
    lo, hi = v8.fisher(rho, n)                      # tanh(atanh(rho) -/+ 1.959963984540054 * 1.06/sqrt(n-3))
    return [lo, hi]


def boot_interval(x, y, rng):
    n = len(x)
    out = np.empty(N_BOOT)
    for b in range(N_BOOT):
        i = rng.integers(0, n, n)
        out[b] = spearmanr(x[i], y[i]).correlation if (np.ptp(x[i]) > 0 and np.ptp(y[i]) > 0) else np.nan
    ok = out[~np.isnan(out)]
    return {"ci95_percentile": [float(np.percentile(ok, 2.5)), float(np.percentile(ok, 97.5))],
            "n_resamples": N_BOOT, "n_undefined_resamples": int(np.isnan(out).sum()), "median": float(np.median(ok)),
            "fraction_below_zero": float((ok < 0).mean()), "seed": SEED, "generator": "numpy.random.default_rng(42)"}


def statistic(ci_width, mean_shift, include, v8, label):
    """Spearman over the included types, with the Fisher and bootstrap intervals."""
    types = [t for t in ci_width.index if include[t]]
    x = ci_width.loc[types].to_numpy(float)
    y = mean_shift.loc[types].to_numpy(float)
    r = spearmanr(x, y)
    rho, p, n = float(r.correlation), float(r.pvalue), len(types)
    ci = fisher(rho, n, v8)
    return {"label": label, "rho": rho, "p": p, "n": n, "rho_3dp": f"{rho:.3f}", "p_3dp": f"{p:.3f}",
            "fisher_ci95": ci, "fisher_se": 1.06 / np.sqrt(n - 3), "fisher_ci_excludes_zero": bool(ci[0] > 0 or ci[1] < 0),
            "bootstrap_over_types": boot_interval(x, y, np.random.default_rng(SEED)), "types": types}


def rule_branch(rho, ci):
    excl = ci[0] > 0 or ci[1] < 0
    if excl and rho < 0:
        return 1, "interval excludes zero and rho < 0"
    if (not excl) and rho <= -0.30:
        return 2, "interval includes zero and rho <= -0.30"
    if (not excl) and rho > -0.30:
        return 3, "interval includes zero and rho > -0.30"
    if excl and rho > 0:
        return 4, "interval excludes zero and rho > 0"
    return None, "no branch (rho = 0 with an interval excluding zero cannot occur)"


def main():
    v8 = load_v8()
    master = pd.read_csv(MASTER).set_index("cell_type")
    all_types = sorted(master.index)

    # ---- step 1: reproduction gate, from the deposited table alone -----------------------------
    valid = master[master["n_replications_present"] >= 2].dropna(subset=["bootstrap_CI_width", "mean_rank_shift"])
    g = spearmanr(valid["bootstrap_CI_width"], valid["mean_rank_shift"])
    gate = {"rho": float(g.correlation), "p": float(g.pvalue), "n": int(len(valid)),
            "rho_3dp": f"{g.correlation:.3f}", "p_3dp": f"{g.pvalue:.3f}",
            "expected": {"rho": "-0.410", "p": "0.073", "n": 20}}
    gate["passed"] = bool(gate["rho_3dp"] == "-0.410" and gate["p_3dp"] == "0.073" and gate["n"] == 20)
    if not gate["passed"]:
        json.dump({"test": "RV3", "step1_reproduction_gate": gate, "stopped": "gate failed"},
                  open(HERE / "rv3_precision_vs_shift.json", "w"), indent=1)
        print(json.dumps(gate, indent=1))
        sys.exit(1)

    # the mirrored definition against the deposited table, cell by cell
    primary_resid, primary_rank, dep_cols = deposited_definition()
    dep = assemble(dep_cols, all_types, REPL_NAMES)
    check = {"primary_rank_equal": bool(all(primary_rank[t] == int(master.loc[t, "primary_rank"]) for t in all_types)),
             "n_replications_present_equal": bool((dep["n_replications_present"] == master.loc[dep.index, "n_replications_present"]).all()),
             "max_abs_diff_mean_rank_shift": float(np.nanmax(np.abs(dep["mean_rank_shift"] - master.loc[dep.index, "mean_rank_shift"]))),
             "nan_pattern_equal": bool((dep["mean_rank_shift"].isna() == master.loc[dep.index, "mean_rank_shift"].isna()).all()),
             "replication_rank_columns_equal": {}}
    for nm in REPL_NAMES:
        col = master[f"{nm}_rank"]
        mine = pd.Series({t: (float(dep_cols[nm].loc[t, "repl_rank"]) if t in dep_cols[nm].index else np.nan) for t in all_types})
        check["replication_rank_columns_equal"][nm] = bool(((col.loc[all_types] == mine) | (col.loc[all_types].isna() & mine.isna())).all())
    check["all_equal"] = bool(check["primary_rank_equal"] and check["n_replications_present_equal"] and check["nan_pattern_equal"]
                              and check["max_abs_diff_mean_rank_shift"] < 1e-12 and all(check["replication_rank_columns_equal"].values()))
    assert check["all_equal"], check

    ci_width = master["bootstrap_CI_width"]
    include20 = (dep["n_replications_present"] >= 2).to_dict()
    deposited_stat = statistic(ci_width, dep["mean_rank_shift"], include20, v8, "deposited definition (projected primary ranks)")
    assert deposited_stat["rho_3dp"] == gate["rho_3dp"] and deposited_stat["n"] == 20

    definition = {
        "statistic": "Spearman rho between bootstrap_CI_width and mean_rank_shift (scipy.stats.spearmanr, two-sided p)",
        "bootstrap_CI_width": "ci_width of analysis/bootstrap_rankings/bootstrap_summary.csv (column bootstrap_CI_width of the master table)",
        "replication_columns_entering_mean_rank_shift": REPL_NAMES,
        "replication_side_sources": {**{k: {"file": v[0], "column": v[2]} for k, v in DEP_SOURCES.items()},
                                     "Macaque": {"file": MACAQUE_JSON, "column": "per_type_residuals_ranked[].magnitude"}},
        "types_per_column": {nm: int(len(dep_cols[nm])) for nm in REPL_NAMES},
        "primary_rank_as_deposited": ("for every one of the seven columns: the residual of the 35-type primary fit "
                                      "(output/phase2/scaled_35types/residuals_ranked.csv, residual_magnitude), re-ranked among the types "
                                      "that column shares with the primary; rank 1 = largest residual; Series.rank(ascending=False).astype(int). "
                                      "The primary is not re-fitted on the shared types."),
        "replication_rank": "the replication's residuals ranked the same way among the same shared types",
        "rank_shift": "|primary subset rank - replication rank| per type and column",
        "mean_rank_shift": "mean of rank_shift over the columns in which the type is present",
        "inclusion_rule": "n_replications_present >= 2 (types present in at least two of the seven columns): 20 of 35 types",
        "types_by_n_replications_present": {str(k): int(v) for k, v in dep["n_replications_present"].value_counts().sort_index().items()},
        "note_on_CellHint_columns": ("CellHint (15 types) uses output/validation/cellhint_replication/ranking_comparison.csv; its residuals are "
                                     "identical to harmonized_residuals_cellhint_level0.csv (the level-0, unharmonized run). "
                                     "CellHint_harmonized (12 types) is the harmonized, restricted set and is not one of the four pooled comparisons."),
        "mirror_checked_against_master_table": check,
    }

    # ---- step 2: primary recomputation ----------------------------------------------------------
    v8json = json.load(open(V8_JSON))
    new_cols = dict(dep_cols)
    matched, v8_check = {}, {}
    for nm in POOLED:
        if nm == "CellHint":
            rep = pd.read_csv(LEVEL0_CELLHINT).set_index("cell_type")["residual_magnitude"]
            pri = pd.read_csv(LEVEL0_PRIMARY).set_index("cell_type")["residual_magnitude"]
            src = {"primary_matched_n": LEVEL0_PRIMARY, "replication": LEVEL0_CELLHINT, "v8_row": "CellHint (Level 0, deposited)"}
            rho_v8 = v8json["rows"]["CellHint (Level 0, deposited)"]["matched_n_rho"]
        else:
            row, path, col = V8_SOURCES[nm]
            rep = pd.read_csv(path).set_index("cell_type")[col]
            pri = pd.Series(v8json["rows"][row]["primary_matched_n_residuals"])
            src = {"primary_matched_n": f"{V8_JSON} rows.{row}.primary_matched_n_residuals", "replication": f"{path}:{col}", "v8_row": row}
            rho_v8 = v8json["rows"][row]["matched_n_rho"]
        assert sorted(pri.index) == sorted(rep.index) == sorted(dep_cols[nm].index), nm
        refit, k = v8.rerun(rep.index)                                   # the V8 refit, recomputed
        tab = ranks_and_shifts(pri.to_dict(), rep.to_dict())
        new_cols[nm] = tab
        rho_here = float(spearmanr(pri.loc[rep.index], rep).correlation)
        v8_check[nm] = {"max_abs_diff_refit_here_vs_source": float(np.abs(refit.loc[pri.index] - pri).max()), "pca_k": k,
                        "matched_n_rho_recomputed": round(rho_here, 3), "matched_n_rho_in_v8_json": rho_v8,
                        "replication_residuals_equal_to_deposited_column": bool(
                            np.allclose(rep.loc[dep_cols[nm].index].to_numpy(float), dep_cols[nm]["repl_residual"].to_numpy(float), rtol=0, atol=0))}
        assert v8_check[nm]["max_abs_diff_refit_here_vs_source"] < 1e-9 and round(rho_here, 3) == rho_v8, (nm, v8_check[nm])
        old = dep_cols[nm]
        matched[nm] = {"sources": src, "n_types": int(len(tab)), "per_type": {
            t: {"primary_matched_n_residual": float(tab.loc[t, "primary_residual"]), "primary_matched_n_rank": int(tab.loc[t, "primary_subset_rank"]),
                "replication_residual": float(tab.loc[t, "repl_residual"]), "replication_rank": int(tab.loc[t, "repl_rank"]),
                "rank_shift_matched_n": int(tab.loc[t, "rank_shift"]),
                "primary_projected_rank_deposited": int(old.loc[t, "primary_subset_rank"]), "replication_rank_deposited": int(old.loc[t, "repl_rank"]),
                "rank_shift_deposited": int(old.loc[t, "rank_shift"])} for t in sorted(tab.index)},
            "replication_ranks_unchanged": bool((tab["repl_rank"].loc[old.index] == old["repl_rank"]).all()),
            "n_types_whose_primary_rank_changed": int((tab["primary_subset_rank"].loc[old.index] != old["primary_subset_rank"]).sum()),
            "n_types_whose_shift_changed": int((tab["rank_shift"].loc[old.index] != old["rank_shift"]).sum())}
    new = assemble(new_cols, all_types, REPL_NAMES)
    assert (new["n_replications_present"] == dep["n_replications_present"]).all()
    primary_stat = statistic(ci_width, new["mean_rank_shift"], include20, v8,
                             "primary recomputation: matched-n ranks in the four pooled comparisons, three columns as deposited")
    branch, branch_text = rule_branch(primary_stat["rho"], primary_stat["fisher_ci95"])

    # ---- step 3: sensitivity, four pooled comparisons only (no rule) -----------------------------
    new4 = assemble(new_cols, all_types, POOLED)
    dep4 = assemble(dep_cols, all_types, POOLED)
    inc_a = (new4["n_replications_present"] >= 2).to_dict()                               # inclusion rule re-applied to the four
    inc_b = {t: bool(include20[t] and new4.loc[t, "n_replications_present"] >= 1) for t in all_types}   # the deposited 20, where any of the four exists
    sensitivity = {
        "note": "labelled sensitivity, no rule: mean rank shift over the four pooled comparisons only",
        "A_matched_n__inclusion_rule_reapplied_to_the_four": statistic(ci_width, new4["mean_rank_shift"], inc_a, v8,
            "four pooled comparisons, matched-n ranks, types present in at least two of the four"),
        "B_matched_n__the_deposited_20_types_with_at_least_one_of_the_four": statistic(ci_width, new4["mean_rank_shift"], inc_b, v8,
            "four pooled comparisons, matched-n ranks, the deposited 20 types that have at least one of the four"),
        "context_deposited_ranks__inclusion_rule_reapplied_to_the_four": statistic(ci_width, dep4["mean_rank_shift"], inc_a, v8,
            "four pooled comparisons, deposited (projected) ranks, types present in at least two of the four"),
        "context_deposited_ranks__the_deposited_20_types_with_at_least_one_of_the_four": statistic(ci_width, dep4["mean_rank_shift"], inc_b, v8,
            "four pooled comparisons, deposited (projected) ranks, the deposited 20 types that have at least one of the four"),
    }

    per_type = {t: {"bootstrap_CI_width": float(ci_width[t]), "n_replications_present": int(dep.loc[t, "n_replications_present"]),
                    "included": bool(include20[t]),
                    "mean_rank_shift_deposited": None if np.isnan(dep.loc[t, "mean_rank_shift"]) else float(dep.loc[t, "mean_rank_shift"]),
                    "mean_rank_shift_matched_n": None if np.isnan(new.loc[t, "mean_rank_shift"]) else float(new.loc[t, "mean_rank_shift"]),
                    "n_of_the_four_pooled_present": int(new4.loc[t, "n_replications_present"]),
                    "mean_rank_shift_four_pooled_matched_n": None if np.isnan(new4.loc[t, "mean_rank_shift"]) else float(new4.loc[t, "mean_rank_shift"]),
                    "rank_shifts_deposited": {nm: (None if dep.loc[t, f"{nm}_rank_shift"] is None or pd.isna(dep.loc[t, f"{nm}_rank_shift"]) else int(dep.loc[t, f"{nm}_rank_shift"])) for nm in REPL_NAMES},
                    "rank_shifts_matched_n": {nm: (None if new.loc[t, f"{nm}_rank_shift"] is None or pd.isna(new.loc[t, f"{nm}_rank_shift"]) else int(new.loc[t, f"{nm}_rank_shift"])) for nm in REPL_NAMES}}
                for t in sorted(all_types, key=lambda t: primary_rank[t])}

    out = {
        "test": "RV3", "plan": "analysis/redteam/revision/PLAN.md, section RV3",
        "step1_reproduction_gate": gate,
        "step1_definition": definition,
        "deposited_statistic_with_intervals": deposited_stat,
        "step2_v8_refits_recomputed": v8_check,
        "step2_matched_n_ranks_used": matched,
        "step2_columns_left_as_deposited": [nm for nm in REPL_NAMES if nm not in POOLED],
        "step2_primary_recomputation": primary_stat,
        "reading_rule": {"applied_to": "Fisher interval of the primary recomputation", "rho": primary_stat["rho"],
                         "fisher_ci95": primary_stat["fisher_ci95"], "branch": branch, "branch_condition": branch_text},
        "step3_sensitivity_four_pooled_only": sensitivity,
        "per_type": per_type,
    }
    with open(HERE / "rv3_precision_vs_shift.json", "w") as f:
        json.dump(out, f, indent=1)

    def line(s):
        b = s["bootstrap_over_types"]
        return (f"rho {s['rho']:+.4f}  p {s['p']:.4f}  n {s['n']}  Fisher [{s['fisher_ci95'][0]:+.3f}, {s['fisher_ci95'][1]:+.3f}]"
                f"  bootstrap [{b['ci95_percentile'][0]:+.3f}, {b['ci95_percentile'][1]:+.3f}] (undefined {b['n_undefined_resamples']})")
    print("GATE", gate)
    print("mirror vs master table:", {k: v for k, v in check.items() if k != "replication_rank_columns_equal"}, check["replication_rank_columns_equal"])
    print("V8 refits:", json.dumps(v8_check))
    for nm in POOLED:
        m = matched[nm]
        print(f"  {nm}: n {m['n_types']}, replication ranks unchanged {m['replication_ranks_unchanged']}, primary rank changed for {m['n_types_whose_primary_rank_changed']}, shift changed for {m['n_types_whose_shift_changed']}")
    print("deposited :", line(deposited_stat))
    print("PRIMARY   :", line(primary_stat))
    print("rule branch", branch, "-", branch_text)
    for k, s in sensitivity.items():
        if k != "note":
            print(f"{k}: {line(s)}")


if __name__ == "__main__":
    main()
