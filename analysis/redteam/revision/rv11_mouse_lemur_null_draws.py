"""Brief 9, repeat 1: the null draws of RV11's corrected mouse lemur run, for Fig 1D.

Why. Fig 1D of the revision shows the permutation null of the corrected human against mouse lemur run (T13).
RV11 (rv11_mouse_lemur_rebuild.py) stored the observed distance, the null median and the p of that run and not the
10,000 permuted distances; they are not on disk either (data/revision/rv11/out_corrected/ holds the three CSV
files of the deposited step 3 and a log). PLAN.md, "Brief 9", allows the stored run to be repeated through its own
code path and seed, only to store the array, and requires the stored values to be returned exactly.

How. RV11's own script is imported and its main() is run whole, on the file it read (the h5ad under
data/revision/rv11/downloads/, checked against the recorded sha256 by main() itself). Nothing of its computation
is changed. Four names of the imported module are rebound, so that the run writes nothing over RV11's files and
so that the permuted distances can be kept:
  - JSON_PATH and CENTROIDS_PATH point into data/revision/rv11_repeat_brief9/ (untracked), not at RV11's tracked
    result file and centroid table;
  - run_pipeline() is wrapped so that the deposited step 3 writes its CSV files into that folder and not into
    data/revision/rv11/out_*;
  - load_script() is wrapped so that the deposited module's step2_procrustes() hands back what it always
    returns while a copy of its third return value, the array of permuted distances, is kept. main() calls it
    four times (the three treatments of X, then the corrected run); the fourth array is the one stored.
The seed is the deposited script's (RANDOM_SEED = 42, passed by step2_procrustes to permutation_test).

What is checked (all exact, ==).
  1. Every value of the repeated run's "corrected" block equals RV11's stored one, apart from nothing: the block
     holds no time or path that varies. The three reproduction blocks are compared as well.
  2. The repeated centroid table has the sha256 RV11 recorded, which is that of the tracked file.
  3. From the kept array itself: 10,000 draws; its median equals the stored null median; its mean the stored null
     mean; the number of draws at or below the observed distance equals the stored count; (count + 1)/(n + 1)
     equals the stored p; the observed distance over the median equals the stored obs/null.
If any of these fails, the array is not written, the output file holds both sets of values, and Fig 1D is not built.

Usage (repository root):  .venv/bin/python -I -B analysis/redteam/revision/rv11_mouse_lemur_null_draws.py
Outputs beside this script: rv11_mouse_lemur_null_draws.npy (float64, the 10,000 permuted distances in the order
drawn) and rv11_mouse_lemur_null_draws.json (the record of the checks).
"""
import sys

sys.dont_write_bytecode = True
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import hashlib
import json
import time

import numpy as np

import rv11_mouse_lemur_rebuild as rv11

REV = Path(__file__).resolve().parent
ROOT = REV.parents[2]
STORED_JSON = REV / "rv11_mouse_lemur_rebuild.json"
STORED_CENTROIDS = REV / "rv11_mouse_lemur_centroids_corrected.csv"
REPEAT_DIR = ROOT / "data" / "revision" / "rv11_repeat_brief9"
OUT_NPY = REV / "rv11_mouse_lemur_null_draws.npy"
OUT_JSON = REV / "rv11_mouse_lemur_null_draws.json"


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
    stored_before = sha256(STORED_JSON), sha256(STORED_CENTROIDS)
    stored = json.load(open(STORED_JSON))
    REPEAT_DIR.mkdir(parents=True, exist_ok=True)

    kept = []
    original_load_script = rv11.load_script
    original_run_pipeline = rv11.run_pipeline

    def load_script_keeping_the_draws(relpath, name):
        m = original_load_script(relpath, name)
        step2 = m.step2_procrustes

        def step2_procrustes(*args, **kwargs):
            ret = step2(*args, **kwargs)
            kept.append(np.array(ret[2], dtype=np.float64, copy=True))     # null_dist, as returned
            return ret

        m.step2_procrustes = step2_procrustes
        return m

    def run_pipeline_into_the_repeat_folder(m, human_centroids, lemur_centroids, final_types, out_dir):
        return original_run_pipeline(m, human_centroids, lemur_centroids, final_types, REPEAT_DIR / Path(out_dir).name)

    rv11.load_script = load_script_keeping_the_draws
    rv11.run_pipeline = run_pipeline_into_the_repeat_folder
    rv11.JSON_PATH = REPEAT_DIR / "rv11_mouse_lemur_rebuild.repeat.json"
    rv11.CENTROIDS_PATH = REPEAT_DIR / "rv11_mouse_lemur_centroids_corrected.repeat.csv"

    exit_code = 0
    try:
        rv11.main()
    except SystemExit as e:                                   # main() exits with 2 when its own reading fails
        exit_code = int(e.code or 0)
    repeat = json.load(open(rv11.JSON_PATH))

    checks = []

    def check(name, got, want):
        ok = bool(got == want)
        checks.append({"check": name, "repeated": got, "stored": want, "equal_exactly": ok})
        return ok

    check("RV11 main() ended normally (exit status 0)", exit_code, 0)
    check("step2_procrustes was called four times (three treatments of X, then the corrected run)", len(kept), 4)

    # 1. the corrected block, and the three reproduction blocks, leaf by leaf
    corr_s, corr_r = stored["corrected"], repeat.get("corrected", {})
    corr_s_cmp = {k: v for k, v in corr_s.items() if k != "centroid_table"}
    corr_r_cmp = {k: v for k, v in corr_r.items() if k != "centroid_table"}
    d_corr = differences(corr_r_cmp, corr_s_cmp)
    check("corrected block: number of leaves that differ (centroid_table compared separately)", len(d_corr), 0)
    d_repr = differences(repeat["reproduction_each_treatment_applied_to_X"],
                         stored["reproduction_each_treatment_applied_to_X"])
    check("three reproduction blocks: number of leaves that differ", len(d_repr), 0)
    for key in ("distance", "null_median", "null_mean", "p_value", "obs_null_ratio",
                "permuted_distances_at_or_below_observed", "n_permutations", "n_types", "scaling",
                "pca_components", "pca_cumulative_variance"):
        check(f"corrected.{key}", corr_r.get(key), corr_s[key])

    # 2. the centroid table
    sha_repeat_centroids = sha256(rv11.CENTROIDS_PATH)
    check("sha256 of the repeated corrected centroid table against the one RV11 recorded",
          sha_repeat_centroids, corr_s["centroid_table"]["sha256"])
    check("sha256 of the repeated corrected centroid table against the tracked file",
          sha_repeat_centroids, stored_before[1])

    # 3. the kept array itself
    draws = kept[-1] if kept else np.array([])
    n = int(draws.size)
    obs = corr_s["distance"]
    count = int(np.sum(draws <= obs)) if n else None
    check("draws: number", n, corr_s["n_permutations"])
    check("draws: median equals the stored null median", float(np.median(draws)) if n else None, corr_s["null_median"])
    check("draws: mean equals the stored null mean", float(np.mean(draws)) if n else None, corr_s["null_mean"])
    check("draws: number at or below the observed distance", count,
          corr_s["permuted_distances_at_or_below_observed"])
    check("draws: (count + 1) / (n + 1) equals the stored p", float((count + 1) / (n + 1)) if n else None,
          corr_s["p_value"])
    check("draws: observed distance / median equals the stored obs/null",
          float(obs / np.median(draws)) if n else None, corr_s["obs_null_ratio"])

    # RV11's tracked files were not touched
    stored_after = sha256(STORED_JSON), sha256(STORED_CENTROIDS)
    check("RV11's tracked result file and centroid table are byte for byte as before the run",
          list(stored_after), list(stored_before))

    all_ok = all(c["equal_exactly"] for c in checks)
    record = {
        "what": "Brief 9, repeat 1: the null draws of RV11's corrected mouse lemur run (T13), for Fig 1D",
        "script": "analysis/redteam/revision/rv11_mouse_lemur_null_draws.py",
        "date": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "rule": "PLAN.md, 'Brief 9 (2026-11-22)', Figures: the stored run is repeated through its own code path and "
                "seed, only to store the array; the repeat must return its stored values exactly, otherwise the panel "
                "is not built and the difference is reported",
        "code_path": {"script_run_whole": "analysis/redteam/revision/rv11_mouse_lemur_rebuild.py, main()",
                      "sha256_of_that_script": sha256(REV / "rv11_mouse_lemur_rebuild.py"),
                      "names_rebound": ["JSON_PATH", "CENTROIDS_PATH", "run_pipeline (output folder only)",
                                        "load_script (keeps the third return value of step2_procrustes)"],
                      "deposited_script": stored["deposited_script"]["path"],
                      "sha256_of_the_deposited_script_in_this_run": repeat["deposited_script"]["sha256"],
                      "sha256_of_the_deposited_script_recorded_by_RV11": stored["deposited_script"]["sha256"],
                      "seed": "RANDOM_SEED = 42 of the deposited script, 10,000 permutations",
                      "input_file": repeat["download"]["record"]["path"].replace(str(ROOT) + "/", ""),
                      "input_sha256": repeat["download"]["record"]["sha256"]},
        "environment_now": repeat.get("environment"), "environment_of_RV11": stored.get("environment"),
        "stored_values": {"file": "analysis/redteam/revision/rv11_mouse_lemur_rebuild.json",
                          "corrected.distance": corr_s["distance"], "corrected.null_median": corr_s["null_median"],
                          "corrected.p_value": corr_s["p_value"], "corrected.obs_null_ratio": corr_s["obs_null_ratio"],
                          "corrected.n_types": corr_s["n_types"]},
        "corrected_block_leaves_compared": count_leaves(corr_s_cmp),
        "corrected_block_differences": [{"field": p, "repeated": a, "stored": b} for p, a, b in d_corr],
        "reproduction_blocks_leaves_compared": count_leaves(stored["reproduction_each_treatment_applied_to_X"]),
        "reproduction_blocks_differences": [{"field": p, "repeated": a, "stored": b} for p, a, b in d_repr],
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
        record["verdict"] = "every stored value is returned exactly; the draws are stored and Fig 1D may be built"
    else:
        record["verdict"] = "a stored value is NOT returned exactly; the draws are not stored and Fig 1D is not to be built"
    OUT_JSON.write_text(json.dumps(record, indent=1) + "\n")
    print(f"\nrepeat 1: {record['n_checks_equal_exactly']} of {record['n_checks']} checks equal exactly; {record['verdict']}")
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
