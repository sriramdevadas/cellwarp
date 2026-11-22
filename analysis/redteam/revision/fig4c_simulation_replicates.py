"""Brief 9, repeat 2: the per-replicate recovery values behind Fig 4C.

Why. Fig 4C of the revision shows, at each number of cells and each of three signal levels, the median over the
100 replicates and the interquartile range. The two result files of the simulation
(analysis/simulation_study/simulation_results.json and sweep_spread_results.json) store the mean, the standard
deviation and the median of each condition and not the 100 values. PLAN.md, "Brief 9", allows the stored run to be
repeated through its own code path and seeds, only to store the array, and requires every median to equal the
stored one exactly.

What is repeated (nothing else is run).
  - The two conditions of the deposited grid that the panel draws: signal 3.0 and signal 5.0, at 50, 200, 500 and
    2,000 cells per type, 100 replicates each. Code path: run_ranking_recovery() of
    analysis/simulation_study/simulation_study.py (its lines 425 to 450), whose loop is
        seed = rep + 30_000 + nc * 100 ;  r = run_single(35, nc, sig, seed) ;  r["ranking_recovery_rho"]
  - The calibrated-signal curve at the deposited planted spread (sigma = 1.0). Code path: the sweep of
    analysis/simulation_study/sweep_spread.py (its lines 109 to 138): RIGIDITY_SPREAD is set to 1.0, calibrate() is
    run in that namespace and returns the calibrated signal, and the same loop with the same seeds follows.
  simulation_study.py is exec'd without its main(), as sweep_spread.py does, and run_single() and calibrate() are
  used unmodified. Every seed is a closed-form function of the replicate and the number of cells.

What is checked. For each of the 12 conditions the median, the mean and the standard deviation of the 100 values
must equal the stored ones exactly (==); the calibrated signal must equal the stored one exactly; for the sweep
the stored standard error must be returned exactly too. If any check fails the output says so and holds both
sets of values; the panel is then not built.

Usage (repository root):  .venv/bin/python -I -B analysis/redteam/revision/fig4c_simulation_replicates.py
Output: fig4c_simulation_replicates.json beside this script. No other file is written.
"""
import sys

sys.dont_write_bytecode = True
import hashlib
import json
import platform
import time
from pathlib import Path

import numpy as np

REV = Path(__file__).resolve().parent
ROOT = REV.parents[2]
SIM = ROOT / "analysis/simulation_study"
SRC = SIM / "simulation_study.py"
GRID_JSON = SIM / "simulation_results.json"
SWEEP_JSON = SIM / "sweep_spread_results.json"
OUT_JSON = REV / "fig4c_simulation_replicates.json"
GRID_SIGNALS = [3.0, 5.0]            # the two deposited-grid conditions Fig 4C draws
SWEEP_SIGMA = 1.0                    # the deposited planted spread, whose calibrated curve Fig 4C draws


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def summary(values):
    """The summaries the two producers store, computed the way they compute them, plus the quartiles."""
    v = np.array(values)
    q25, q75 = (float(x) for x in np.percentile(v, [25, 75]))
    return {"n": int(len(v)), "median_rho": float(np.median(v)), "mean_rho": float(np.mean(v)),
            "std_rho": float(np.std(v)), "q25_rho": q25, "q75_rho": q75,
            "min_rho": float(v.min()), "max_rho": float(v.max())}


def main():
    t0 = time.time()
    grid = json.load(open(GRID_JSON))
    sweep = json.load(open(SWEEP_JSON))

    ns = {"__name__": "_sim_defs", "__file__": str(SRC)}
    exec(compile(SRC.read_text(), str(SRC), "exec"), ns)          # main() is guarded, so nothing runs
    n_reps, n_cells_list = ns["N_REPS"], list(ns["RECOVERY_N_CELLS"])
    assert n_reps == 100 and n_cells_list == [50, 200, 500, 2000] == sweep["recovery_n_cells"]
    assert ns["RIGIDITY_SPREAD"] == 1.0 and sweep["n_reps"] == n_reps

    checks, conditions = [], []

    def check(name, got, stored):
        ok = bool(got == stored)
        checks.append({"check": name, "repeated": got, "stored": stored, "equal_exactly": ok})
        return ok

    # ---- the deposited grid at signal 3.0 and 5.0 (run_ranking_recovery's loop)
    stored_grid = {(e["signal_strength"], e["n_cells_per_type"]): e for e in grid["ranking_recovery"]}
    for sig in GRID_SIGNALS:
        for nc in n_cells_list:
            rhos = []
            for rep in range(n_reps):
                seed = rep + 30_000 + nc * 100
                rhos.append(ns["run_single"](35, nc, sig, seed)["ranking_recovery_rho"])
            s = summary(rhos)
            st = stored_grid[(sig, nc)]
            tag = f"grid signal {sig}, {nc} cells"
            ok = [check(f"{tag}: median", s["median_rho"], st["median_rho"]),
                  check(f"{tag}: mean", s["mean_rho"], st["mean_rho"]),
                  check(f"{tag}: sd", s["std_rho"], st["std_rho"])]
            conditions.append({"curve": f"signal {sig}", "signal_strength": sig, "n_cells_per_type": nc,
                               "stored_in": "analysis/simulation_study/simulation_results.json",
                               "stored_field": f"ranking_recovery[signal_strength={sig}, n_cells_per_type={nc}]",
                               "seeds": f"rep + 30000 + {nc} * 100, rep = 0..{n_reps - 1}",
                               **s, "all_stored_summaries_returned_exactly": bool(all(ok)),
                               "ranking_recovery_rho_per_replicate": [float(x) for x in rhos]})
            print(f"  signal {sig:4.1f}  n_cells {nc:5d}  median {s['median_rho']:+.6f}  stored {st['median_rho']:+.6f}  "
                  f"equal {ok[0]}", flush=True)

    # ---- the calibrated signal at the deposited spread (sweep_spread.py's loop)
    stored_point = [p for p in sweep["sweep"] if p["sigma"] == SWEEP_SIGMA]
    assert len(stored_point) == 1
    stored_point = stored_point[0]
    ns["RIGIDITY_SPREAD"] = SWEEP_SIGMA
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):                          # calibrate() prints its table
        real_signal, cal = ns["calibrate"]()
    real_signal = float(real_signal)
    sig_ok = check("calibrated signal at sigma 1.0", real_signal, stored_point["calibrated_signal"])
    cal_ok = check("calibration table at sigma 1.0 (11 signals: mean and sd of obs/null)",
                   {str(k): v for k, v in cal.items()}, stored_point["calibration"])
    stored_rec = {r["n_cells"]: r for r in stored_point["recovery"]}
    for nc in n_cells_list:
        rhos = []
        for rep in range(n_reps):
            seed = rep + 30_000 + nc * 100
            rhos.append(ns["run_single"](35, nc, real_signal, seed)["ranking_recovery_rho"])
        s = summary(rhos)
        se = float(np.array(rhos).std() / np.sqrt(len(rhos)))
        st = stored_rec[nc]
        tag = f"calibrated signal, {nc} cells"
        ok = [check(f"{tag}: median", s["median_rho"], st["median_rho"]),
              check(f"{tag}: mean", s["mean_rho"], st["mean_rho"]),
              check(f"{tag}: sd", s["std_rho"], st["std_rho"]),
              check(f"{tag}: se", se, st["se"])]
        conditions.append({"curve": "calibrated signal", "signal_strength": real_signal, "n_cells_per_type": nc,
                           "stored_in": "analysis/simulation_study/sweep_spread_results.json",
                           "stored_field": f"sweep[sigma={SWEEP_SIGMA}].recovery[n_cells={nc}]",
                           "seeds": f"rep + 30000 + {nc} * 100, rep = 0..{n_reps - 1}",
                           **s, "se": se, "all_stored_summaries_returned_exactly": bool(all(ok)),
                           "ranking_recovery_rho_per_replicate": [float(x) for x in rhos]})
        print(f"  calibrated    n_cells {nc:5d}  median {s['median_rho']:+.6f}  stored {st['median_rho']:+.6f}  "
              f"equal {ok[0]}", flush=True)

    medians_ok = all(c["equal_exactly"] for c in checks if c["check"].endswith(": median"))
    all_ok = all(c["equal_exactly"] for c in checks)
    import scipy
    import sklearn
    out = {
        "what": "Brief 9, repeat 2: per-replicate ranking-recovery values behind Fig 4C",
        "script": "analysis/redteam/revision/fig4c_simulation_replicates.py",
        "date": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "rule": "PLAN.md, 'Brief 9 (2026-11-22)', Figures: the stored run is repeated through its own code path and "
                "seed, only to store the array; every median must equal the stored one exactly, otherwise the panel "
                "is not built and the difference is reported",
        "code_paths": {
            "definitions": "analysis/simulation_study/simulation_study.py, exec'd without its main(); run_single() and "
                           "calibrate() unmodified",
            "grid": "run_ranking_recovery(), lines 425-450: seed = rep + 30_000 + nc * 100; run_single(35, nc, sig, seed)",
            "calibrated_curve": "analysis/simulation_study/sweep_spread.py, lines 109-138, at sigma = 1.0: calibrate(), then "
                                "the same loop and seeds",
            "sha256": {"analysis/simulation_study/simulation_study.py": sha256(SRC),
                       "analysis/simulation_study/sweep_spread.py": sha256(SIM / "sweep_spread.py"),
                       "analysis/simulation_study/simulation_results.json": sha256(GRID_JSON),
                       "analysis/simulation_study/sweep_spread_results.json": sha256(SWEEP_JSON)}},
        "environment": {"python": sys.version.split()[0], "numpy": np.__version__, "scipy": scipy.__version__,
                        "scikit-learn": sklearn.__version__, "platform": platform.platform()},
        "replicates_per_condition": n_reps, "n_types": 35, "n_cells_per_type": n_cells_list,
        "quartiles": "numpy.percentile(values, [25, 75]), linear interpolation (the default)",
        "calibrated_signal": {"repeated": real_signal, "stored": stored_point["calibrated_signal"],
                              "equal_exactly": sig_ok, "calibration_table_equal_exactly": cal_ok},
        "checks": checks,
        "n_checks": len(checks), "n_checks_equal_exactly": int(sum(c["equal_exactly"] for c in checks)),
        "every_median_equals_the_stored_one_exactly": bool(medians_ok),
        "every_check_equal_exactly": bool(all_ok),
        "verdict": ("every stored value is returned exactly; the replicates are stored and Fig 4C may be built"
                    if all_ok else
                    "a stored value is NOT returned exactly; Fig 4C is not to be built from these values"),
        "conditions": conditions,
        "wall_seconds": round(time.time() - t0, 1),
    }
    OUT_JSON.write_text(json.dumps(out, indent=1) + "\n")
    print(f"wrote {OUT_JSON.relative_to(ROOT)}: {out['n_checks_equal_exactly']} of {out['n_checks']} checks equal exactly; "
          f"medians {medians_ok}; {out['wall_seconds']} s")
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
