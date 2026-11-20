"""RV13: RV3 again, with the corrected columns (PLAN.md, brief 5).

Design (PLAN.md). RV3's primary recomputation exactly as registered, with the pan-Census residuals of RV10 and
the mouse lemur residuals of RV11 in place of the deposited ones (at matched n where RV3 used matched n). Run
only if RV10 or RV11 changed a residual.
Reading rule. RV3's rule as registered, applied to this value, which then replaces RV3's.

How it is computed. rv3_precision_vs_shift.py is imported and its functions are called unchanged:
deposited_definition(), ranks_and_shifts(), assemble(), statistic(), rule_branch(), load_v8().
  - Control: RV3's primary recomputation is first rebuilt through those functions from the deposited columns and
    must give RV3's stored value (rho -0.33221, n 20).
  - Pan_Census column. RV3 used matched n here: the primary re-fitted on the comparison's matched types (the V8
    refit) against the replication's residuals. The replication residuals are now RV10's corrected ones
    (rv10_pan_census_rebuild.json, step3_corrected.per_type_residuals); the primary side is the V8 refit on the
    types of the corrected run, recomputed through the V8 script's rerun().
  - Mouse_lemur column. RV3 left this column as deposited: the primary's 35-type residuals re-ranked among the
    shared types (no refit). It is built the same way, with RV11's corrected residuals
    (rv11_mouse_lemur_rebuild.json, corrected.per_type_residuals) on the replication side.
  - Sun2023, PanSci and CellHint level 0 at matched n, CellHint_harmonized and Macaque as deposited, the bootstrap
    CI widths and the inclusion rule (present in at least two of the seven columns): as in RV3.

Usage (repo root):  .venv/bin/python -I -B analysis/redteam/revision/rv13_precision_vs_shift_corrected.py
Output: rv13_precision_vs_shift_corrected.json beside this script.
"""
import sys

sys.dont_write_bytecode = True
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import json
import time

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from brief5_common import REV, ROOT, dump_json, file_sha256_text, load_script

JSON_PATH = REV / "rv13_precision_vs_shift_corrected.json"


def main():
    rv3 = load_script("analysis/redteam/revision/rv3_precision_vs_shift.py", "rv3_precision_vs_shift")
    rv3_json = json.load(open(REV / "rv3_precision_vs_shift.json"))
    rv10 = json.load(open(REV / "rv10_pan_census_rebuild.json"))
    rv11 = json.load(open(REV / "rv11_mouse_lemur_rebuild.json"))
    assert "stopped" not in rv10 and "stopped" not in rv11
    changed = {"RV10_pan_census_any_residual_changed": bool(rv10["step3_corrected"]["any_residual_changed"]),
               "RV11_mouse_lemur_any_residual_changed": bool(rv11["corrected"]["any_residual_changed"])}
    out = {"test": "RV13", "title": "RV3 again, with the corrected columns",
           "script": "analysis/redteam/revision/rv13_precision_vs_shift_corrected.py",
           "date": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
           "imports": {p: file_sha256_text(p) for p in ("analysis/redteam/revision/rv3_precision_vs_shift.py",
                                                         "analysis/redteam/gate1/followup/v8_matched_n_reruns.py")},
           "run_condition": {**changed, "runs": bool(any(changed.values()))}}
    if not any(changed.values()):
        out["not_run"] = "neither RV10 nor RV11 changed a residual; PLAN.md: run only if one did. RV3's value stands."
        dump_json(out, JSON_PATH)
        print(out["not_run"])
        return

    v8 = rv3.load_v8()
    master = pd.read_csv(ROOT / rv3.MASTER).set_index("cell_type")
    all_types = sorted(master.index)
    ci_width = master["bootstrap_CI_width"]
    primary_resid, primary_rank, dep_cols = rv3.deposited_definition()
    dep = rv3.assemble(dep_cols, all_types, rv3.REPL_NAMES)
    v8json = json.load(open(ROOT / rv3.V8_JSON))

    def matched_cols(pan_census_resid=None, lemur_resid=None):
        """RV3 step 2, rebuilt through RV3's functions; the two arguments replace the replication residuals."""
        cols = dict(dep_cols)
        info = {}
        for nm in rv3.POOLED:
            if nm == "CellHint":
                rep = pd.read_csv(ROOT / rv3.LEVEL0_CELLHINT).set_index("cell_type")["residual_magnitude"]
                pri = pd.read_csv(ROOT / rv3.LEVEL0_PRIMARY).set_index("cell_type")["residual_magnitude"]
            else:
                row, path, col = rv3.V8_SOURCES[nm]
                if nm == "Pan_Census" and pan_census_resid is not None:
                    rep = pd.Series(pan_census_resid, dtype=float)
                    pri, k = v8.rerun(rep.index)                       # the V8 refit on the corrected run's types
                    info["Pan_Census"] = {"types": int(len(rep)), "pca_k_of_the_primary_refit": k,
                                          "matched_n_rho": float(spearmanr(pri.loc[rep.index], rep).correlation)}
                else:
                    rep = pd.read_csv(ROOT / path).set_index("cell_type")[col]
                    pri = pd.Series(v8json["rows"][row]["primary_matched_n_residuals"])
            cols[nm] = rv3.ranks_and_shifts(pri.to_dict(), rep.to_dict())
        if lemur_resid is not None:
            cols["Mouse_lemur"] = rv3.ranks_and_shifts(primary_resid, dict(lemur_resid))   # as deposited: no refit
            info["Mouse_lemur"] = {"types": int(len(cols["Mouse_lemur"]))}
        return cols, info

    # ---- control: RV3's own value through these functions
    ctrl_cols, _ = matched_cols()
    ctrl = rv3.assemble(ctrl_cols, all_types, rv3.REPL_NAMES)
    include_ctrl = (ctrl["n_replications_present"] >= 2).to_dict()
    ctrl_stat = rv3.statistic(ci_width, ctrl["mean_rank_shift"], include_ctrl, v8, "control: RV3 primary recomputation")
    stored = rv3_json["step2_primary_recomputation"]
    control = {"rho": ctrl_stat["rho"], "p": ctrl_stat["p"], "n": ctrl_stat["n"], "rv3_stored_rho": stored["rho"],
               "rv3_stored_p": stored["p"], "rv3_stored_n": stored["n"],
               "reproduces_rv3": bool(abs(ctrl_stat["rho"] - stored["rho"]) < 1e-12 and ctrl_stat["n"] == stored["n"])}
    assert control["reproduces_rv3"], control
    out["control_rv3_value_reproduced"] = control

    # ---- RV13
    pc_new = rv10["step3_corrected"]["per_type_residuals"]
    lm_new = rv11["corrected"]["per_type_residuals"]
    new_cols, info = matched_cols(pan_census_resid=pc_new, lemur_resid=lm_new)
    new = rv3.assemble(new_cols, all_types, rv3.REPL_NAMES)
    include = (new["n_replications_present"] >= 2).to_dict()
    presence_same = bool((new["n_replications_present"] == dep["n_replications_present"]).all())
    stat = rv3.statistic(ci_width, new["mean_rank_shift"], include, v8,
                         "RV13: RV3's primary recomputation with the corrected pan-Census and mouse lemur columns")
    branch, branch_text = rv3.rule_branch(stat["rho"], stat["fisher_ci95"])

    # one substitution at a time, for the record (no rule reads these)
    only_pc, _ = matched_cols(pan_census_resid=pc_new)
    only_lm, _ = matched_cols(lemur_resid=lm_new)
    s_pc = rv3.statistic(ci_width, rv3.assemble(only_pc, all_types, rv3.REPL_NAMES)["mean_rank_shift"],
                         (rv3.assemble(only_pc, all_types, rv3.REPL_NAMES)["n_replications_present"] >= 2).to_dict(), v8,
                         "only the pan-Census column corrected")
    s_lm = rv3.statistic(ci_width, rv3.assemble(only_lm, all_types, rv3.REPL_NAMES)["mean_rank_shift"],
                         (rv3.assemble(only_lm, all_types, rv3.REPL_NAMES)["n_replications_present"] >= 2).to_dict(), v8,
                         "only the mouse lemur column corrected")

    def col_table(name):
        old, nw = ctrl_cols[name], new_cols[name]
        types = sorted(set(old.index) | set(nw.index))
        return {t: {"replication_residual_rv3": float(old.loc[t, "repl_residual"]) if t in old.index else None,
                    "replication_residual_corrected": float(nw.loc[t, "repl_residual"]) if t in nw.index else None,
                    "primary_rank_rv3": int(old.loc[t, "primary_subset_rank"]) if t in old.index else None,
                    "primary_rank_here": int(nw.loc[t, "primary_subset_rank"]) if t in nw.index else None,
                    "replication_rank_rv3": int(old.loc[t, "repl_rank"]) if t in old.index else None,
                    "replication_rank_corrected": int(nw.loc[t, "repl_rank"]) if t in nw.index else None,
                    "rank_shift_rv3": int(old.loc[t, "rank_shift"]) if t in old.index else None,
                    "rank_shift_corrected": int(nw.loc[t, "rank_shift"]) if t in nw.index else None} for t in types}

    out.update({
        "columns_replaced": {
            "Pan_Census": {"source": "rv10_pan_census_rebuild.json step3_corrected.per_type_residuals",
                           "primary_side": "V8 refit on the corrected run's types (matched n, as RV3)", **info["Pan_Census"],
                           "same_types_as_the_deposited_column": bool(sorted(new_cols["Pan_Census"].index) == sorted(dep_cols["Pan_Census"].index)),
                           "types_whose_rank_shift_changed": int(sum(1 for v in col_table("Pan_Census").values()
                                                                     if v["rank_shift_rv3"] != v["rank_shift_corrected"])),
                           "per_type": col_table("Pan_Census")},
            "Mouse_lemur": {"source": "rv11_mouse_lemur_rebuild.json corrected.per_type_residuals",
                            "primary_side": "the 35-type primary residuals re-ranked among the shared types (as deposited, as RV3)",
                            **info["Mouse_lemur"],
                            "same_types_as_the_deposited_column": bool(sorted(new_cols["Mouse_lemur"].index) == sorted(dep_cols["Mouse_lemur"].index)),
                            "types_whose_rank_shift_changed": int(sum(1 for v in col_table("Mouse_lemur").values()
                                                                      if v["rank_shift_rv3"] != v["rank_shift_corrected"])),
                            "per_type": col_table("Mouse_lemur")}},
        "columns_unchanged_from_rv3": [n for n in rv3.REPL_NAMES if n not in ("Pan_Census", "Mouse_lemur")],
        "inclusion": {"rule": "present in at least two of the seven columns", "n_types_included": int(sum(include.values())),
                      "presence_counts_same_as_deposited": presence_same},
        "rv3": {"rho": stored["rho"], "p": stored["p"], "n": stored["n"], "fisher_ci95": stored["fisher_ci95"],
                "bootstrap_ci95": stored["bootstrap_over_types"]["ci95_percentile"],
                "branch": rv3_json["reading_rule"]["branch"]},
        "deposited_statistic": {"rho": rv3_json["step1_reproduction_gate"]["rho"], "p": rv3_json["step1_reproduction_gate"]["p"],
                                "n": rv3_json["step1_reproduction_gate"]["n"]},
        "rv13": stat,
        "one_substitution_at_a_time_no_rule": {"only_pan_census": {k: s_pc[k] for k in ("rho", "p", "n", "fisher_ci95")},
                                               "only_mouse_lemur": {k: s_lm[k] for k in ("rho", "p", "n", "fisher_ci95")}},
        "per_type_mean_rank_shift": {t: {"bootstrap_CI_width": float(ci_width[t]), "included": bool(include[t]),
                                         "mean_rank_shift_rv3": None if np.isnan(ctrl.loc[t, "mean_rank_shift"]) else float(ctrl.loc[t, "mean_rank_shift"]),
                                         "mean_rank_shift_rv13": None if np.isnan(new.loc[t, "mean_rank_shift"]) else float(new.loc[t, "mean_rank_shift"])}
                                     for t in all_types},
        "reading_rule": {"rule": "RV3's rule as registered (PLAN.md, RV3), applied to the Fisher interval of this value, which "
                                 "then replaces RV3's", "rho": stat["rho"], "fisher_ci95": stat["fisher_ci95"],
                         "branch": branch, "branch_condition": branch_text}})
    dump_json(out, JSON_PATH)
    b = stat["bootstrap_over_types"]
    print(f"control (RV3): rho {ctrl_stat['rho']:+.5f} n {ctrl_stat['n']}")
    print(f"RV13: rho {stat['rho']:+.5f}  p {stat['p']:.5f}  n {stat['n']}  Fisher [{stat['fisher_ci95'][0]:+.3f}, {stat['fisher_ci95'][1]:+.3f}]"
          f"  bootstrap [{b['ci95_percentile'][0]:+.3f}, {b['ci95_percentile'][1]:+.3f}]  branch {branch}: {branch_text}")
    print("only pan-Census:", {k: s_pc[k] for k in ("rho", "p", "n")}, " only lemur:", {k: s_lm[k] for k in ("rho", "p", "n")})


if __name__ == "__main__":
    main()
