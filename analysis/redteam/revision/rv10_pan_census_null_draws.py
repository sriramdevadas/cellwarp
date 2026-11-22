"""Brief 9, second pass, the third repeat: the null draws of RV10's corrected pan-Census run, for S2 Fig F.

Why. S2 Fig F of the revision shows the permutation null of each replication. RV10 (rv10_pan_census_rebuild.py)
stored the observed distance, the null median and the p of its corrected run (T22) and not the 10,000 permuted
distances, so the pan-Census panel was built without a histogram (stop point 4 of brief 9). PLAN.md, "Brief 9,
amendment 1 (2026-11-22)", allows the corrected run to be repeated through its own script and seed to store the
draws, on the terms of the two repeats of brief 9: the observed distance, the null median and the p must equal
the stored ones exactly.

How. RV10's own script is imported and its analysis stage, stage_analyze(), is run whole, as repeat 1 of brief 9
ran RV11's main(). It reads what RV10 read: the selected rows of X and raw.X that RV10's fetch stage saved under
data/revision/rv10/rows/, its selection and its per-file inspection (untracked; the downloaded h5ad files are not
opened). Nothing of its computation is changed. Three names of the imported module are rebound so that the run
writes nothing over RV10's tracked files, and two functions are wrapped so that the permuted distances can be kept:
  - JSON_PATH, CENT_H and CENT_M point into data/revision/rv10_repeat_brief9_pass2/ (untracked), not at RV10's
    tracked result file and centroid tables;
  - pipeline() is wrapped only to note which run is in progress (file set and matrix); it returns what it returns;
  - cellwarp.procrustes.permutation_test, which pipeline() imports when it is called, is wrapped so that it hands
    back what it always returns while a copy of its second return value, the array of permuted distances, is kept
    under the name of the run in progress.
stage_analyze() calls pipeline() three times (the two reproduction runs on X as it comes, then the corrected run
on counts); the array of the corrected run is the one stored. The seed is the function's own default
(RANDOM_SEED = 42 of cellwarp.procrustes, 10,000 permutations), which RV10 used.

What is checked (all exact, ==).
  1. The observed distance, the null median and the p of the repeated corrected run against RV10's stored ones
     (the three values amendment 1 names), and every other value of the corrected block, leaf by leaf.
  2. The two repeated centroid tables have the sha256 RV10 recorded, which is that of the tracked files.
  3. Every other value of RV10's result file apart from the date and the block of run times and memory.
  4. From the kept array itself: 10,000 draws; its median, mean and standard deviation equal the stored ones; the
     number of draws at or below the observed distance equals the stored count; (count + 1)/(n + 1) equals the
     stored p; the observed distance over the median equals the stored obs/null.
If any of these fails, the array is not written, the output file holds both sets of values, and the panel of
S2 Fig F stays as it is.

Usage (repository root):  .venv/bin/python -I -B analysis/redteam/revision/rv10_pan_census_null_draws.py
Outputs beside this script: rv10_pan_census_null_draws.npy (float64, the 10,000 permuted distances in the order
drawn) and rv10_pan_census_null_draws.json (the record of the checks).
"""
import sys

sys.dont_write_bytecode = True
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import hashlib
import json
import time

import numpy as np

import rv10_pan_census_rebuild as rv10

REV = Path(__file__).resolve().parent
ROOT = REV.parents[2]
STORED_JSON = REV / "rv10_pan_census_rebuild.json"
STORED_CENT_H = REV / "rv10_pan_census_centroids_human_corrected.csv"
STORED_CENT_M = REV / "rv10_pan_census_centroids_mouse_corrected.csv"
REPEAT_DIR = ROOT / "data" / "revision" / "rv10_repeat_brief9_pass2"
OUT_NPY = REV / "rv10_pan_census_null_draws.npy"
OUT_JSON = REV / "rv10_pan_census_null_draws.json"
VARIES = ("date", "resources")          # the two top-level entries that differ from run to run (clock, time, memory)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(16 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def differences(a, b, path=""):
    """Every leaf at which two JSON-like values differ, as (path, a, b)."""
    out = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append((f"{path}.{k}", a.get(k, "<absent>"), b.get(k, "<absent>")))
            else:
                out += differences(a[k], b[k], f"{path}.{k}")
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            out += differences(x, y, f"{path}[{i}]")
    elif a != b:
        out.append((path, a, b))
    return out


def count_leaves(a):
    if isinstance(a, dict):
        return sum(count_leaves(v) for v in a.values())
    if isinstance(a, list):
        return sum(count_leaves(v) for v in a)
    return 1


def main():
    t0 = time.time()
    import cellwarp.procrustes as cwp

    tracked = (STORED_JSON, STORED_CENT_H, STORED_CENT_M)
    stored_before = [sha256(p) for p in tracked]
    stored = json.load(open(STORED_JSON))
    REPEAT_DIR.mkdir(parents=True, exist_ok=True)

    kept, calls, in_progress = {}, [], []
    original_pipeline = rv10.pipeline
    original_permutation_test = cwp.permutation_test

    def pipeline_noting_the_run(m, set_name, source, counts_source, type_cells):
        in_progress.append((set_name, source))
        try:
            return original_pipeline(m, set_name, source, counts_source, type_cells)
        finally:
            in_progress.pop()

    def permutation_test_keeping_the_draws(*args, **kwargs):
        ret = original_permutation_test(*args, **kwargs)
        label = in_progress[-1] if in_progress else ("outside pipeline()", "")
        calls.append({"run": list(label), "arguments_beyond_the_two_matrices": len(args) - 2 + len(kwargs),
                      "p_returned": float(ret[0]), "draws": int(len(ret[1]))})
        kept[label] = np.array(ret[1], dtype=np.float64, copy=True)          # the null distribution, as returned
        return ret

    rv10.pipeline = pipeline_noting_the_run
    cwp.permutation_test = permutation_test_keeping_the_draws
    rv10.JSON_PATH = REPEAT_DIR / "rv10_pan_census_rebuild.repeat.json"
    rv10.CENT_H = REPEAT_DIR / "rv10_pan_census_centroids_human_corrected.repeat.csv"
    rv10.CENT_M = REPEAT_DIR / "rv10_pan_census_centroids_mouse_corrected.repeat.csv"

    exit_code = 0
    try:
        rv10.stage_analyze()
    except SystemExit as e:                                   # stage_analyze() exits with 2 at its own stop points
        exit_code = int(e.code or 0)
    finally:
        rv10.pipeline = original_pipeline
        cwp.permutation_test = original_permutation_test
    repeat = json.load(open(rv10.JSON_PATH))

    checks = []

    def check(name, got, want):
        ok = bool(got == want)
        checks.append({"check": name, "repeated": got, "stored": want, "equal_exactly": ok})
        return ok

    check("RV10 stage_analyze() ended normally (exit status 0)", exit_code, 0)
    check("the permutation test was called three times, all from pipeline(), with its defaults (no argument beyond "
          "the two matrices)", [(c["run"], c["arguments_beyond_the_two_matrices"]) for c in calls],
          [(["all_15", "X"], 0), (["at_or_under_5GB", "X"], 0), (["all_15", "counts"], 0)])

    corr_s, corr_r = stored["step3_corrected"], repeat.get("step3_corrected", {})
    ps, pr = corr_s["permutation_test"], corr_r.get("permutation_test", {})
    check("the corrected run is the run on counts of the set that reproduces the deposit",
          [corr_r.get("file_set"), corr_r.get("matrix")], [corr_s["file_set"], corr_s["matrix"]])

    # 1. the three values amendment 1 names, then the whole corrected block
    check("corrected run: observed distance", corr_r.get("procrustes", {}).get("distance"), corr_s["procrustes"]["distance"])
    check("corrected run: null median", pr.get("null_median"), ps["null_median"])
    check("corrected run: p", pr.get("p_value"), ps["p_value"])
    for key in ("null_mean", "null_std", "obs_null_ratio", "permuted_distances_at_or_below_observed", "n_permutations"):
        check(f"corrected run: permutation_test.{key}", pr.get(key), ps[key])
    for key in ("n_cell_types", "n_shared_genes", "human_cells", "mouse_cells"):
        check(f"corrected run: {key}", corr_r.get(key), corr_s[key])
    d_corr = differences(corr_r, corr_s)
    check("corrected block: number of leaves that differ", len(d_corr), 0)

    # 2. the centroid tables
    sha_h, sha_m = sha256(rv10.CENT_H), sha256(rv10.CENT_M)
    check("sha256 of the repeated human centroid table against the one RV10 recorded", sha_h, corr_s["centroid_tables"]["human"]["sha256"])
    check("sha256 of the repeated mouse centroid table against the one RV10 recorded", sha_m, corr_s["centroid_tables"]["mouse"]["sha256"])
    check("sha256 of the two repeated centroid tables against the tracked files", [sha_h, sha_m], stored_before[1:])

    # 3. the rest of the result file
    rest_s = {k: v for k, v in stored.items() if k not in VARIES}
    rest_r = {k: v for k, v in repeat.items() if k not in VARIES}
    d_rest = differences(rest_r, rest_s)
    check("whole result file apart from the date and the run times: number of leaves that differ", len(d_rest), 0)

    # 4. the kept array itself
    draws = kept.get(("all_15", "counts"), np.array([]))
    n = int(draws.size)
    obs = corr_s["procrustes"]["distance"]
    count = int(np.sum(draws <= obs)) if n else None
    check("draws: number", n, ps["n_permutations"])
    check("draws: median equals the stored null median", float(np.median(draws)) if n else None, ps["null_median"])
    check("draws: mean equals the stored null mean", float(np.mean(draws)) if n else None, ps["null_mean"])
    check("draws: standard deviation equals the stored one", float(np.std(draws)) if n else None, ps["null_std"])
    check("draws: number at or below the observed distance", count, ps["permuted_distances_at_or_below_observed"])
    check("draws: (count + 1) / (n + 1) equals the stored p", float((count + 1) / (n + 1)) if n else None, ps["p_value"])
    check("draws: observed distance / median equals the stored obs/null", float(obs / np.median(draws)) if n else None,
          ps["obs_null_ratio"])
    check("the p returned by the permutation test of the corrected run equals the stored p",
          [c["p_returned"] for c in calls if c["run"] == ["all_15", "counts"]], [ps["p_value"]])

    # RV10's tracked files were not touched
    check("RV10's tracked result file and two centroid tables are byte for byte as before the run",
          [sha256(p) for p in tracked], stored_before)

    all_ok = all(c["equal_exactly"] for c in checks)
    record = {
        "what": "Brief 9, second pass, the third repeat: the null draws of RV10's corrected pan-Census run (T22), for S2 Fig F",
        "script": "analysis/redteam/revision/rv10_pan_census_null_draws.py",
        "date": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "rule": "PLAN.md, 'Brief 9, amendment 1 (2026-11-22)', a third repeat: the corrected pan-Census run may be repeated "
                "through its own script and seed to store its null draws for S2 Fig F, on the terms of the two repeats of "
                "brief 9: the observed distance, the null median and the p must equal the stored ones exactly",
        "code_path": {"script_run": "analysis/redteam/revision/rv10_pan_census_rebuild.py, stage_analyze(), whole",
                      "sha256_of_that_script": sha256(REV / "rv10_pan_census_rebuild.py"),
                      "names_rebound": ["JSON_PATH", "CENT_H", "CENT_M (the three output paths)",
                                        "pipeline (notes which run is in progress)",
                                        "cellwarp.procrustes.permutation_test (keeps its second return value)"],
                      "deposited_script": stored["deposited_script"]["path"],
                      "sha256_of_the_deposited_script_in_this_run": repeat["deposited_script"]["sha256"],
                      "sha256_of_the_deposited_script_recorded_by_RV10": stored["deposited_script"]["sha256"],
                      "seed": "RANDOM_SEED = 42 of cellwarp.procrustes (the default of permutation_test), 10,000 permutations",
                      "inputs": "data/revision/rv10/rows/ (the selected rows of X and raw.X), data/revision/rv10/selection/ "
                                "and data/revision/rv10/parts/, written by RV10's own stages; untracked"},
        "environment_now": repeat.get("environment"), "environment_of_RV10": stored.get("environment"),
        "stored_values": {"file": "analysis/redteam/revision/rv10_pan_census_rebuild.json",
                          "step3_corrected.procrustes.distance": corr_s["procrustes"]["distance"],
                          "step3_corrected.permutation_test.null_median": ps["null_median"],
                          "step3_corrected.permutation_test.p_value": ps["p_value"],
                          "step3_corrected.permutation_test.obs_null_ratio": ps["obs_null_ratio"],
                          "step3_corrected.n_cell_types": corr_s["n_cell_types"]},
        "permutation_test_calls": calls,
        "corrected_block_leaves_compared": count_leaves(corr_s),
        "corrected_block_differences": [{"field": p, "repeated": a, "stored": b} for p, a, b in d_corr],
        "whole_file_leaves_compared": count_leaves(rest_s), "entries_not_compared": list(VARIES),
        "whole_file_differences": [{"field": p, "repeated": a, "stored": b} for p, a, b in d_rest[:50]],
        "checks": checks, "n_checks": len(checks),
        "n_checks_equal_exactly": int(sum(c["equal_exactly"] for c in checks)),
        "all_checks_equal_exactly": bool(all_ok),
        "repeat_working_folder_untracked": str(REPEAT_DIR.relative_to(ROOT)),
        "wall_seconds": round(time.time() - t0, 1),
    }
    if all_ok:
        np.save(OUT_NPY, draws)
        back = np.load(OUT_NPY)
        assert back.dtype == np.float64 and np.array_equal(back, draws)
        record["null_draws"] = {"file": str(OUT_NPY.relative_to(ROOT)), "sha256": sha256(OUT_NPY),
                                "dtype": "float64", "n": n, "order": "as drawn",
                                "minimum": float(draws.min()), "maximum": float(draws.max()),
                                "median": float(np.median(draws)), "mean": float(np.mean(draws)),
                                "observed_distance": obs, "draws_at_or_below_observed": count}
        record["verdict"] = "every stored value is returned exactly; the draws are stored and the panel may be built"
    else:
        record["verdict"] = "a stored value is NOT returned exactly; the draws are not stored and the panel stays as it is"
    OUT_JSON.write_text(json.dumps(record, indent=1) + "\n")
    print(f"\nthird repeat: {record['n_checks_equal_exactly']} of {record['n_checks']} checks equal exactly; {record['verdict']}")
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
