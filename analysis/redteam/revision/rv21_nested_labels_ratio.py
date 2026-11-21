#!/usr/bin/env python
"""rv21_nested_labels_ratio.py: RV21. Layer 1 with nested labels dropped (T80, T81): the ratio to the null median.

Paper PONE-D-26-42571, revision. Rule: analysis/redteam/revision/PLAN.md, "Brief 8, amendment 3 (2026-11-21)", the
paragraph "RV21 (T80, T81)" (commit 0820a45, committed alone before this script existed).

The script of the submitted run, analysis/sensitivity/parent_child/run.py, divides the observed distance by the MEAN
of its null (lines 139 and 140). The paper defines obs/null as the observed distance over the null MEDIAN. The run
stores the null mean and not the null itself, so the median cannot be read from a file: the two runs are repeated.

What this script does
---------------------
For each of the two runs (A: the five parent labels dropped, 30 types; B: the nine child labels dropped, 26 types):

  1. it calls the submitted script's own run_variant(), imported unchanged, and compares what it returns with what the
     submitted run stored (results.json): this is the repetition "through the code path of the submitted run";
  2. run_variant() builds its null inside and returns only its mean, so the same steps are taken once more with the
     submitted script's own functions (procrustes_full, procrustes_distance), its constants and its seed, keeping the
     10,000 permuted distances. The script checks that this second pass gives the observed distance, the null mean
     and the p of the first to the last bit;
  3. it stores the observed distance, the null mean, the null median, both ratios, the number of permuted distances at
     or below the observed one, and the p.

The submitted script is importable: everything it runs is behind `if __name__ == "__main__"`, and run_variant()
writes no file. Nothing is written but rv21_nested_labels_ratio.json beside this file.

Gate (PLAN): the ratio to the null mean equals the printed 0.521 and 0.544 to three decimals and the p of the
repeated run equals the stored one.
Rule (PLAN): the two rows and the revised texts take the ratio to the null median. The p stands.

Run:  .venv/bin/python -I -B analysis/redteam/revision/rv21_nested_labels_ratio.py
"""
from __future__ import annotations

import sys

sys.dont_write_bytecode = True      # importing the submitted script must not leave a __pycache__ beside it

import collections
import contextlib
import datetime
import hashlib
import importlib.util
import io
import json
import warnings
from fractions import Fraction
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
import sklearn
from sklearn.decomposition import PCA

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUT_JSON = HERE / "rv21_nested_labels_ratio.json"
SUBMITTED = "analysis/sensitivity/parent_child/run.py"
STORED = "analysis/sensitivity/parent_child/results.json"
INPUTS = {
    "human centroids": "output/phase2/scaled_35types/centroids_human_35.csv",
    "mouse centroids": "output/phase2/scaled_35types/centroids_mouse_35.csv",
    "primary ranking": "output/phase2/scaled_35types/residuals_ranked.csv",
}
# inventory row, variant name of the submitted run, key of results.json, the ratio as S1 Text line 15 prints it
RUNS = [("T80", "A_drop_parents", "variant_A_drop_parents", "0.521", "the five parent labels dropped"),
        ("T81", "B_drop_children", "variant_B_drop_children", "0.544", "the nine child labels dropped")]

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append({"check": name, "ok": bool(ok), "detail": str(detail)})
    if not ok:
        print(f"CHECK FAILED: {name}: {detail}", file=sys.stderr)
    return bool(ok)


def sha256(rel):
    return hashlib.sha256((REPO / rel).read_bytes()).hexdigest()


def main():
    missing = [rel for rel in list(INPUTS.values()) + [SUBMITTED, STORED] if not (REPO / rel).is_file()]
    if missing:
        OUT_JSON.write_text(json.dumps({"what": "RV21 stopped: inputs not on disk", "missing": missing,
                                        "gate": {"passed": False}}, indent=1) + "\n", encoding="utf-8")
        print("RV21 STOPPED: inputs not on disk:", missing)
        return 3
    files = {rel: sha256(rel) for rel in list(INPUTS.values()) + [SUBMITTED, STORED]}

    # ---- the submitted script, imported from its file (its main() is not called)
    spec = importlib.util.spec_from_file_location("parent_child_run", REPO / SUBMITTED)
    sub = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sub)
    src = (REPO / SUBMITTED).read_text(encoding="utf-8").split("\n")
    check("the submitted script divides by the mean of the null (its lines 139 and 140)",
          src[138].strip() == "null_mean = float(null.mean())" and src[139].strip() == "obs_null_ratio = obs_d / null_mean",
          f"{src[138].strip()} | {src[139].strip()}")
    check("the submitted script's constants: seed 42, 10,000 permutations, 95% variance",
          (sub.SEED, sub.N_PERM, sub.PCA_VARIANCE) == (42, 10000, 0.95), f"{sub.SEED}, {sub.N_PERM}, {sub.PCA_VARIANCE}")
    check("no file stores the null of either run (the folder holds results.json, run.py and summary.csv only)",
          sorted(p.name for p in (REPO / SUBMITTED).parent.iterdir() if not p.name.startswith(".")) == ["results.json", "run.py", "summary.csv"],
          str(sorted(p.name for p in (REPO / SUBMITTED).parent.iterdir())))

    # ---- inputs and the two type sets, as the submitted main() builds them (its lines 193 to 218)
    hc = pd.read_csv(sub.PHASE2_DIR / "centroids_human_35.csv", index_col=0)
    mc = pd.read_csv(sub.PHASE2_DIR / "centroids_mouse_35.csv", index_col=0)
    all_types = sorted(hc.index.tolist())
    primary_residuals = pd.read_csv(sub.PHASE2_DIR / "residuals_ranked.csv")
    parents = set(sub.PARENT_CHILD.keys())
    children = set(c for cs in sub.PARENT_CHILD.values() for c in cs)
    drop_A = parents | {sub.BROAD_BROADER["broader_term"]}
    drop_B = children | {sub.BROAD_BROADER["more_specific_term"]}
    types = {"A_drop_parents": [t for t in all_types if t not in drop_A],
             "B_drop_children": [t for t in all_types if t not in drop_B]}
    stored_doc = json.loads((REPO / STORED).read_text())
    check("the stored run used seed 42 and 10,000 permutations",
          stored_doc["metadata"]["seed"] == 42 and stored_doc["metadata"]["n_permutations"] == 10000)

    runs = {}
    gate_all = True
    for row, name, key, printed, what in RUNS:
        st = stored_doc[key]
        keep = types[name]
        check(f"{row}: the type set is the stored one", sorted(keep) == st["cell_types"] and len(keep) == st["n_types"], str(len(keep)))

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            # ---- (1) the submitted function, unchanged
            res = sub.run_variant(name, keep, hc, mc, primary_residuals)
            # ---- (2) the same steps once more (its lines 112 to 141), keeping the null
            cell_types = sorted(keep)
            hc_s = hc.loc[cell_types]
            mc_s = mc.loc[cell_types]
            combined = np.vstack([hc_s.values, mc_s.values])
            pca = PCA(n_components=sub.PCA_VARIANCE, svd_solver="full", random_state=sub.SEED)
            combined_pca = pca.fit_transform(combined)
            H_pca = combined_pca[: len(cell_types)]
            M_pca = combined_pca[len(cell_types):]
            obs_d, R, scaling, M_aligned, H_c = sub.procrustes_full(H_pca, M_pca)
            rng = np.random.RandomState(sub.SEED)
            null = np.zeros(sub.N_PERM)
            n_types = len(cell_types)
            for i in range(sub.N_PERM):
                perm = rng.permutation(n_types)
                null[i] = sub.procrustes_distance(H_pca, M_pca[perm])
            null_mean = float(null.mean())
            p_value = float((np.sum(null <= obs_d) + 1) / (sub.N_PERM + 1))
        warned = collections.Counter(f"{w.category.__name__}: {w.message}" for w in caught)
        finite = bool(np.all(np.isfinite(null)) and np.isfinite(obs_d))
        check(f"{row}: the observed distance and all {sub.N_PERM} permuted distances are finite", finite)

        # ---- the second pass equals the submitted function's own return
        check(f"{row}: the second pass returns the observed distance, the null mean and the p of run_variant() to the last bit",
              obs_d == res["obs_distance"] and null_mean == res["null_mean"] and p_value == res["p_value_permutation"]
              and int(pca.n_components_) == res["n_pca_components"],
              f"{obs_d!r} {null_mean!r} {p_value!r} vs {res['obs_distance']!r} {res['null_mean']!r} {res['p_value_permutation']!r}")

        # ---- the repeated run against the stored run
        cmp_ = {}
        for k in ("obs_distance", "null_mean", "obs_null_ratio", "p_value_permutation", "scaling", "cumulative_variance", "n_pca_components"):
            here, there = res[k], st[k]
            exact = here == there
            rel = 0.0 if exact else abs(here - there) / max(abs(there), 1e-300)
            cmp_[k] = {"repeated": here, "stored_by_the_submitted_run": there, "identical": exact, "relative_difference": rel}
            check(f"{row}: {k} of the repeated run equals the stored value", exact or rel < 1e-9, f"{here!r} vs {there!r}")
        rk_here = [(r["cell_type"], r["rank"]) for r in res["residuals"]]
        rk_there = [(r["cell_type"], r["rank"]) for r in st["residuals"]]
        max_res = max(abs(a["residual_magnitude"] - b["residual_magnitude"]) for a, b in zip(res["residuals"], st["residuals"]))
        check(f"{row}: the per-type ranking of the repeated run is the stored one", rk_here == rk_there and max_res < 1e-9, f"{max_res:.3e}")
        check(f"{row}: the ranking correlation of the repeated run is the stored one",
              abs(res["ranking_spearman_vs_primary_subset"]["rho"] - st["ranking_spearman_vs_primary_subset"]["rho"]) < 1e-12)

        count = int(np.sum(null <= obs_d))
        pf = Fraction(count + 1, sub.N_PERM + 1)
        null_median = float(np.median(null))
        ratio_mean = float(obs_d / null_mean)
        ratio_median = float(obs_d / null_median)
        p_equal = p_value == st["p_value_permutation"]
        three = f"{ratio_mean:.3f}"
        gate = (three == printed) and p_equal
        gate_all = gate_all and gate
        check(f"{row}: gate, the ratio to the null mean is the printed {printed} and the p equals the stored one", gate,
              f"{three}; p {p_value!r} vs {st['p_value_permutation']!r}")
        runs[row] = {
            "row": row, "variant": name, "what": f"Layer 1 with nested labels dropped: {what}", "n_types": n_types,
            "pca_components": int(pca.n_components_),
            "observed_distance": float(obs_d),
            "null_mean": null_mean,
            "null_median": null_median,
            "obs_over_null_mean": ratio_mean,
            "obs_over_null_median": ratio_median,
            "obs_over_null_mean_to_three_decimals": three,
            "obs_over_null_median_to_three_decimals": f"{ratio_median:.3f}",
            "printed_in_S1_Text_line_15": printed,
            "permutations": sub.N_PERM,
            "permutations_at_or_below_the_observed_distance": count,
            "p_value": p_value,
            "p_value_as_a_fraction": f"{pf.numerator}/{pf.denominator}",
            "p_value_stored_by_the_submitted_run": st["p_value_permutation"],
            "p_equals_the_stored_one": p_equal,
            "null_minimum": float(np.min(null)), "null_maximum": float(np.max(null)),
            "null_mean_minus_median": null_mean - null_median,
            "gate": {"printed": printed, "ratio_to_the_null_mean_to_three_decimals": three, "p_equals_the_stored_one": p_equal, "passed": gate},
            "against_the_submitted_run": {"values": cmp_, "stored_numbers_identical": sum(1 for v in cmp_.values() if v["identical"]),
                                          "stored_numbers_compared": len(cmp_),
                                          "largest_relative_difference": max(v["relative_difference"] for v in cmp_.values()),
                                          "ranking_identical": rk_here == rk_there, "largest_residual_difference": max_res},
            "warnings_raised": {"counts": dict(warned), "all_values_finite": finite,
                                "note": "numpy's det raises these floating-point warnings on every call in this environment (see RV20)"},
        }
        print(f"{row} {name}: observed {obs_d:.6f} | null mean {null_mean:.6f}, median {null_median:.6f} | obs/mean {ratio_mean:.6f} "
              f"(printed {printed}) | obs/median {ratio_median:.6f} | at or below observed {count} of {sub.N_PERM} | p {pf.numerator}/{pf.denominator} "
              f"| gate {'passed' if gate else 'FAILED'}")

    bad = [c for c in CHECKS if not c["ok"]]
    doc = {
        "what": ("RV21: Layer 1 with nested labels dropped (T80, T81). The submitted script divides the observed distance by the "
                 "mean of its null; the paper defines obs/null against the null median. Both ratios, for the two submitted runs "
                 "repeated through the submitted script's own functions."),
        "plan": "analysis/redteam/revision/PLAN.md, 'Brief 8, amendment 3 (2026-11-21)', paragraph 'RV21 (T80, T81)' (commit 0820a45)",
        "script": "analysis/redteam/revision/rv21_nested_labels_ratio.py",
        "date": datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z"),
        "environment": {"python": sys.version.split()[0], "numpy": np.__version__, "scipy": scipy.__version__,
                        "scikit-learn": sklearn.__version__, "pandas": pd.__version__},
        "seed": int(sub.SEED), "n_permutations": int(sub.N_PERM),
        "code_path": {
            "how": "imported",
            "what": ("run_variant(), procrustes_full() and procrustes_distance() of the submitted script are imported unchanged. "
                     "run_variant() is called as it is and compared with the stored run; because it does not return its null, its "
                     "steps (lines 112 to 141) are taken a second time with the same functions, constants and seed, keeping the "
                     "null, and the two passes are checked to agree to the last bit."),
            "script_of_the_submitted_run": SUBMITTED,
            "null_stored_by_the_submitted_run": False,
        },
        "inputs": INPUTS,
        "runs": runs,
        "gate": {"rule": ("the ratio to the null mean equals the printed 0.521 and 0.544 to three decimals and, where the run is "
                          "repeated, the p equals the stored one"), "passed": bool(gate_all)},
        "rule": "The two rows and the revised texts take the ratio to the null median. The p stands.",
        "checks": CHECKS, "checks_failed": len(bad),
        "files_read_sha256": files,
    }
    OUT_JSON.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"gate {'passed' if gate_all else 'FAILED'} | checks {len(CHECKS)}, failed {len(bad)} | wrote {OUT_JSON.relative_to(REPO)}")
    if not gate_all:
        print("STOP POINT 3: the RV21 gate failed; T80 and T81 keep the stored ratio")
        return 3
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
