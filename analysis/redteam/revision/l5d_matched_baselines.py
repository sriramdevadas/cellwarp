#!/usr/bin/env python3
"""
L5(d): matched-n primary baselines for the six replications, with the corrected values (brief 7, lookup; no rule).

The deposited analysis/ranking_replication/block2_matched_n.py restricts the tracked primary centroids to each
replication's matched type set, runs the published pipeline on them and stores the primary's obs/null at that n
(block2_matched_n_results.json; the S1 Text values 0.436, 0.445, 0.430, 0.429, 0.323, 0.543). That script runs at
import (6,009 pipeline calls) and writes its JSON beside itself, so it is not imported. Mirrored here, with the
line numbers beside each line: the loading of the primary centroids (lines 72-78) and run() (lines 82-92).

For each replication the matched type set is taken from the run whose value the revised text reports: the
deposited result file where the value stands (Sun2023, PanSci, CellHint), and the corrected run of RV10 (pan-
Census), RV8 (Andrews) and RV9 (MCA x HCA). Each set is compared with the set the deposited script used (the
"intersection" stored in block2_matched_n_results.json), and the baseline recomputed here with the stored one.

Run:  .venv/bin/python analysis/redteam/revision/l5d_matched_baselines.py   (from the repository root)
Output: analysis/redteam/revision/l5d_matched_baselines.csv and l5d_matched_baselines.json
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
REV = ROOT / "analysis" / "redteam" / "revision"
sys.path.insert(0, str(ROOT / "src"))
from cellwarp.procrustes import pca_reduce_centroids, permutation_test, procrustes_align  # noqa: E402

NPERM, SEED = 10_000, 42                                                     # block2 line 62
S1_TEXT = {"Sun2023": 0.436, "PanSci": 0.445, "CellHint": 0.430, "pan-Census": 0.429, "Andrews": 0.323,
           "MCA x HCA": 0.543}                                               # S1 Text, line 50


def main():
    t0 = time.time()
    hc = pd.read_csv(ROOT / "output/phase2/scaled_35types/centroids_human_35.csv", index_col=0)   # block2 line 72
    mc = pd.read_csv(ROOT / "output/phase2/scaled_35types/centroids_mouse_35.csv", index_col=0)   # 73
    saved = np.load(ROOT / "output/phase2/scaled_35types/pca_centroids_35.npz", allow_pickle=True)   # 74
    CT35 = [str(c) for c in saved["cell_types"]]                                                  # 75
    hc, mc = hc.loc[CT35], mc.loc[CT35]                                                           # 76
    genes = [c for c in hc.columns if c.startswith("ENSG")]                                       # 77
    hc, mc = hc[genes], mc[genes]                                                                 # 78

    def run(types):
        """block2_matched_n.py run(), lines 82-92."""
        ts = sorted(types)                                                                        # 84
        with contextlib.redirect_stdout(io.StringIO()):                                           # 85
            h, m, pca, cts = pca_reduce_centroids(hc.loc[ts], mc.loc[ts], 0.95)                   # 86
            res = procrustes_align(h, m)                                                          # 87
            p, null = permutation_test(h, m, n_permutations=NPERM, seed=SEED)                     # 88
        k = int(h.shape[1])                                                                       # 89
        nm = float(np.median(null))                                                               # 90
        return dict(n=len(ts), k=k, obs=float(res.distance), null_median=nm,                      # 91
                    obs_null=float(res.distance / nm), p=float(p))                                # 92

    block2 = json.load(open(ROOT / "analysis/ranking_replication/block2_matched_n_results.json"))
    stored = {b["label"]: b for b in block2["bars"]}
    j = lambda p: json.load(open(ROOT / p))                                                       # noqa: E731
    sun = j("output/validation/sun2023_replication_expanded/sun2023_expanded.json")
    pan = j("output/validation/pansci_replication/pansci_replication.json")
    cel = j("output/validation/cellhint_replication/cellhint_replication.json")
    rv10 = j("analysis/redteam/revision/rv10_pan_census_rebuild.json")
    rv8 = j("analysis/redteam/revision/rv8_andrews_rebuild.json")
    rv9 = j("analysis/redteam/revision/rv9_hca_mca_rebuild.json")
    mca = rv9["step4"]["mca_x_hca"]["corrected"]
    reps = [
        ("Sun2023", "Sun2023 (10x v3)", list(sun["procrustes"]["cell_types"]), float(sun["procrustes"]["obs_null_ratio"]),
         float(sun["procrustes"]["p_value"]), "as deposited (sun2023_expanded.json); not recomputed in the revision"),
        ("PanSci", "PanSci (EasySci)", list(pan["procrustes"]["cell_types"]), float(pan["procrustes"]["obs_null_ratio"]),
         float(pan["procrustes"]["p_value"]), "as deposited (pansci_replication.json); RV12: the values stand"),
        ("CellHint", "CellHint (Human)", list(cel["procrustes"]["cell_types"]), float(cel["procrustes"]["obs_null_ratio"]),
         float(cel["procrustes"]["p_value"]), "as deposited (cellhint_replication.json); not recomputed in the revision"),
        ("pan-Census", "pan-Census (pooled)", list(rv10["step3_corrected"]["cell_types"]),
         float(rv10["step3_corrected"]["permutation_test"]["obs_null_ratio"]),
         float(rv10["step3_corrected"]["permutation_test"]["p_value"]), "corrected (RV10)"),
        ("Andrews", "Andrews (liver)", list(rv8["corrected"]["types"]), float(rv8["corrected"]["obs_null_ratio"]),
         float(rv8["corrected"]["p_value"]), "corrected (RV8); exact p 16/720 = 0.0222 (RV19)"),
        ("MCA x HCA", "MCAxHCA", sorted(mca["per_type_residuals"].keys()), float(mca["obs_null_ratio"]),
         float(mca["p_value"]), "corrected (RV9)"),
    ]
    rows, detail = [], {}
    for name, label, types, rep_on, rep_p, source in reps:
        b = stored[label]
        types = [str(t) for t in types]
        inter = sorted(set(types) & set(CT35))                                                    # block2 line 147
        r = run(inter)                                                                            # block2 line 176
        same_set = bool(inter == b["intersection"])
        base_diff = abs(r["obs_null"] - b["matched_n_primary"]["obs_null"])
        rows.append({
            "replication": name, "matched_types": len(inter),
            "matched_type_set_equals_the_one_the_deposited_script_used": same_set,
            "types_of_the_replication_not_among_the_primary_35": "; ".join(sorted(set(types) - set(CT35))) or "none",
            "pca_components_of_the_baseline": r["k"],
            "primary_baseline_obs_null": round(r["obs_null"], 6),
            "primary_baseline_obs_null_stored": round(b["matched_n_primary"]["obs_null"], 6),
            "baseline_abs_difference_from_stored": base_diff,
            "s1_text_value": S1_TEXT[name],
            "baseline_rounds_to_the_s1_text_value": bool(round(r["obs_null"], 3) == S1_TEXT[name]),
            "primary_baseline_p_10000_draws": r["p"],
            "replication_obs_null_deposited": round(b["dep_obs_null"], 6),
            "replication_obs_null_reported_now": round(rep_on, 6),
            "replication_p_reported_now_10000_draws": rep_p,
            "source_of_the_reported_value": source,
            "difference_deposited": round(b["dep_obs_null"] - b["matched_n_primary"]["obs_null"], 6),
            "difference_now": round(rep_on - r["obs_null"], 6),
            "matched_type_list": "; ".join(inter),
        })
        detail[name] = {"types": inter, "baseline": r, "stored_baseline": b["matched_n_primary"],
                        "stored_deficit": b["deficit"], "replication_types_all": types}
    table = pd.DataFrame(rows)
    table.to_csv(REV / "l5d_matched_baselines.csv", index=False)
    now = table.set_index("replication")["difference_now"]
    dep = table.set_index("replication")["difference_deposited"]
    out = {"lookup": "L5(d)", "script": "analysis/redteam/revision/l5d_matched_baselines.py",
           "date": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
           "primary_centroids": {"types": len(CT35), "genes": len(genes)},
           "all_six_type_sets_equal_the_deposited_ones": bool(table["matched_type_set_equals_the_one_the_deposited_script_used"].all()),
           "all_six_baselines_equal_the_stored_ones_to_1e-9": bool((table["baseline_abs_difference_from_stored"] <= 1e-9).all()),
           "all_six_baselines_round_to_the_s1_text_values": bool(table["baseline_rounds_to_the_s1_text_value"].all()),
           "largest_baseline_difference_from_stored": float(table["baseline_abs_difference_from_stored"].max()),
           "differences_deposited": {k: float(v) for k, v in dep.items()},
           "differences_now": {k: float(v) for k, v in now.items()},
           "single_source_range_now": [float(now[["Sun2023", "PanSci", "CellHint"]].min()), float(now[["Sun2023", "PanSci", "CellHint"]].max())],
           "other_three_range_now": [float(now[["pan-Census", "Andrews", "MCA x HCA"]].min()), float(now[["pan-Census", "Andrews", "MCA x HCA"]].max())],
           "other_three_range_deposited": [float(dep[["pan-Census", "Andrews", "MCA x HCA"]].min()), float(dep[["pan-Census", "Andrews", "MCA x HCA"]].max())],
           "detail": detail, "runtime_seconds": round(time.time() - t0, 1)}
    with open(REV / "l5d_matched_baselines.json", "w") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    pd.set_option("display.width", 250)
    print(table[["replication", "matched_types", "matched_type_set_equals_the_one_the_deposited_script_used",
                 "pca_components_of_the_baseline", "primary_baseline_obs_null", "primary_baseline_obs_null_stored",
                 "s1_text_value", "replication_obs_null_deposited", "replication_obs_null_reported_now",
                 "difference_deposited", "difference_now"]].to_string())
    print({k: out[k] for k in ("all_six_type_sets_equal_the_deposited_ones", "all_six_baselines_equal_the_stored_ones_to_1e-9",
                               "all_six_baselines_round_to_the_s1_text_values", "largest_baseline_difference_from_stored",
                               "single_source_range_now", "other_three_range_now", "other_three_range_deposited")})
    print(table[["replication", "types_of_the_replication_not_among_the_primary_35", "primary_baseline_p_10000_draws"]].to_string())


if __name__ == "__main__":
    main()
