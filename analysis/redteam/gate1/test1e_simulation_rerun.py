"""Gate 1, test 1e: the deposited simulation's signal x cells recovery grid, rerun with every
replicate kept.

The manuscript's own code is used unmodified: analysis/simulation_study/simulation_study.py is
exec'd in a namespace (its main() is __name__-guarded), as its sibling scripts sweep_spread.py
and paired_signal.py do, and its run_single() is called with the deposited seeding
(seed = rep + 30_000 + n_cells * 100). Grid: the deposited RECOVERY_SIGNALS plus the calibrated
signal (3.683416443528231, the value calibrate() returns and sweep_spread_results.json records),
x the deposited RECOVERY_N_CELLS, n_types = 35.

Replicates: the deposited grid used N_REPS = 100 per condition, not fewer
(IMPLEMENTATION_NOTES.md, fact 4). Reps 0-99 are run; the pre-specified 20-replicate design is
reps 0-19. Both are summarised; every replicate value is kept.

Pre-specified reading (PLAN.md, 1e): if the decline with cells is smaller than the replicate
IQR at every signal level, the "plateau" is a flat line within noise; if recovery at 3.68 differs
from the manuscript's stated 0.45 by more than the IQR, report the discrepancy.

Usage (repo root):  python analysis/redteam/gate1/test1e_simulation_rerun.py
"""
import json, time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SIM = Path("analysis/simulation_study")
SRC = SIM / "simulation_study.py"
ns = {"__name__": "_sim_defs", "__file__": str(SRC.resolve())}
exec(compile(SRC.read_text(), str(SRC), "exec"), ns)

CAL_SIGNAL = 3.683416443528231
SIGNALS = list(ns["RECOVERY_SIGNALS"]) + [CAL_SIGNAL]
N_CELLS = list(ns["RECOVERY_N_CELLS"])
N_REPS_DEPOSITED = ns["N_REPS"]
REPORT = {"3.0": 3.0, "3.68": CAL_SIGNAL, "5.0": 5.0}
MANUSCRIPT_CEILING = 0.45


def summ(a):
    q1, med, q3 = np.percentile(a, [25, 50, 75])
    return {"n": int(len(a)), "median": float(med), "q1": float(q1), "q3": float(q3), "iqr": float(q3 - q1),
            "mean": float(np.mean(a)), "sd": float(np.std(a))}


def row_reading(rows):
    """rows: n_cells -> summary. Largest decline in median from a smaller to a larger cell count."""
    meds = [rows[str(n)]["median"] for n in N_CELLS]
    iqrs = [rows[str(n)]["iqr"] for n in N_CELLS]
    best, pair = 0.0, None
    for a in range(len(N_CELLS)):
        for b in range(a + 1, len(N_CELLS)):
            if meds[a] - meds[b] > best:
                best, pair = meds[a] - meds[b], (N_CELLS[a], N_CELLS[b])
    return {"medians": dict(zip(map(str, N_CELLS), meds)), "iqrs": dict(zip(map(str, N_CELLS), iqrs)),
            "largest_decline": best, "decline_between": pair, "min_iqr": min(iqrs),
            "decline_exceeds_min_iqr": bool(best > min(iqrs)),
            "decline_below_iqr_at_every_cell_count": bool(all(best < q for q in iqrs))}


def main():
    t0 = time.time()
    grid = {}
    for sig in SIGNALS:
        key = "3.68" if sig == CAL_SIGNAL else str(sig)
        grid[key] = {"signal": sig, "cells": {}}
        for nc in N_CELLS:
            rhos = [float(ns["run_single"](35, nc, sig, rep + 30_000 + nc * 100)["ranking_recovery_rho"])
                    for rep in range(N_REPS_DEPOSITED)]
            a = np.array(rhos)
            grid[key]["cells"][str(nc)] = {"rhos": rhos, "first20": summ(a[:20]), "all100": summ(a)}
            print(f"  signal {key:>5}  n={nc:5d}  median20 {np.median(a[:20]):+.4f}  "
                  f"median100 {np.median(a):+.4f}  mean100 {a.mean():+.4f}", flush=True)

    # faithfulness: deposited means (7 signals) and the deposited 3.68 medians (sweep_spread sigma=1.0)
    dep = json.load(open(SIM / "simulation_results.json"))["ranking_recovery"]
    diffs = [abs(grid[str(r["signal_strength"])]["cells"][str(r["n_cells_per_type"])]["all100"]["mean"] - r["mean_rho"])
             for r in dep]
    sw = [x for x in json.load(open(SIM / "sweep_spread_results.json"))["sweep"] if x["sigma"] == 1.0][0]
    sw_diffs = [abs(grid["3.68"]["cells"][str(r["n_cells"])]["all100"]["median"] - r["median_rho"]) for r in sw["recovery"]]
    faith = {"deposited_means_7_signals_max_abs_diff": float(max(diffs)), "n_conditions": len(diffs),
             "sweep_spread_sigma1_signal": sw["calibrated_signal"],
             "sweep_spread_sigma1_medians_max_abs_diff": float(max(sw_diffs))}

    readings = {}
    for design in ("first20", "all100"):
        readings[design] = {}
        for lab in REPORT:
            rows = {str(nc): grid[lab]["cells"][str(nc)][design] for nc in N_CELLS}
            r = row_reading(rows)
            if lab == "3.68":
                r["vs_manuscript_0.45"] = {str(nc): {"median": rows[str(nc)]["median"],
                                                     "abs_diff": abs(rows[str(nc)]["median"] - MANUSCRIPT_CEILING),
                                                     "iqr": rows[str(nc)]["iqr"],
                                                     "diff_exceeds_iqr": bool(abs(rows[str(nc)]["median"] - MANUSCRIPT_CEILING) > rows[str(nc)]["iqr"])}
                                           for nc in N_CELLS}
            readings[design][lab] = r
        readings[design]["rule_flat_within_noise_all_three_rows"] = all(
            readings[design][lab]["decline_below_iqr_at_every_cell_count"] for lab in REPORT)
        readings[design]["rule_3.68_differs_from_0.45_by_more_than_iqr_at_any_n"] = any(
            v["diff_exceeds_iqr"] for v in readings[design]["3.68"]["vs_manuscript_0.45"].values())

    out = {"deposited": {"N_REPS": N_REPS_DEPOSITED, "RECOVERY_SIGNALS": ns["RECOVERY_SIGNALS"],
                         "RECOVERY_N_CELLS": N_CELLS, "RIGIDITY_SPREAD": ns["RIGIDITY_SPREAD"],
                         "N_PERMS": ns["N_PERMS"], "calibrated_signal": CAL_SIGNAL},
           "seeding": "seed = rep + 30_000 + n_cells * 100 (simulation_study.run_ranking_recovery)",
           "faithfulness": faith, "readings": readings, "grid": grid,
           "runtime_sec": round(time.time() - t0, 1)}
    with open(HERE / "test1e_simulation_rerun.json", "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"faithfulness": faith, "readings": readings}, indent=1))


if __name__ == "__main__":
    main()
