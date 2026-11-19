"""Brief 3, RV2: partition structure of the marker-similarity null under both linkages.

PLAN.md (RV2) fixes the design and the reading rule. Deposited data only; no network.

The machinery is the deposited one, imported and not copied:
  analysis/sensitivity_analyses/markernull.py   blocks_from_labels, permspace_log10, ward_labels, SEED,
                                                N_PERM (100,000), and through it
  scripts/test_lineage_stratified_permutation.stratified_permutation   the within-group label permutation
  cellwarp.procrustes._procrustes_distance      the observed distance in obs/null
null_run() below is markernull.run_null with the null array kept (run_null returns only obs/null and p);
main() asserts that the two give identical numbers before anything is reported.

Linkages
  ward          fcluster(linkage(G, "ward", "euclidean"), K, "maxclust")       (markernull.ward_labels)
  correlation   fcluster(linkage(G, "average", "correlation"), K, "maxclust")   (markernull.py lines 127-130,
                the code behind the deposited "K=15 (correlation linkage)" row)
G is the species-averaged gene-space centroid matrix, 35 x 16,959, as in markernull.py.

Design steps (PLAN.md numbering)
  1. Reproduction gate against docs/supplementary_materials/table_S10_markernull.csv. A failure stops
     the script before the sweep (exit status 1, JSON holds the gate only).
  2. For each linkage and K = 1..20: group sizes, non-singleton groups, types in non-singleton groups,
     log10 of the number of within-group label permutations, obs/null, p (100,000 permutations, seed 42).
  3. Which K the deposited script ran, where those outputs are, which S13 rows cover them.

Each (linkage, K) is an independent run with its own RandomState(42), as in the deposited script, so the
runs are spread over worker processes; the numbers do not depend on the number of workers.

Usage (repo root):  .venv/bin/python analysis/redteam/revision/rv2_partition_structure.py
Output: analysis/redteam/revision/rv2_partition_structure.json
"""
import os
import sys

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")      # no .pyc beside the deposited modules
for _v in ("VECLIB_MAXIMUM_THREADS", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "1")                          # one BLAS thread per worker process
sys.dont_write_bytecode = True

import json  # noqa: E402
import math  # noqa: E402
import multiprocessing  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import scipy  # noqa: E402
from scipy.cluster.hierarchy import fcluster, linkage  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "analysis" / "sensitivity_analyses"))
import markernull as mn  # noqa: E402  (deposited; main() there is not run)

K_RANGE = list(range(1, 21))
LINKAGES = ("ward", "correlation")
ALPHA = 0.05
N_WORKERS = 8
S10 = mn.SUPP / "table_S10_markernull.csv"
S13 = mn.SUPP / "table_S13_test_inventory.xlsx"
DEP_JSON = mn.OUT / "markernull_results.json"
GATE_ROWS = [  # (partition label in the deposited table, linkage, K)
    ("Unrestricted (K=1 anchor)", "ward", 1),
    ("Marker-similarity K=5 (Ward)", "ward", 5),
    ("Marker-similarity K=8 (Ward)", "ward", 8),
    ("Marker-similarity K=10 (Ward)", "ward", 10),
    ("Marker-similarity K=15 (Ward)", "ward", 15),
    ("Marker-similarity K=15 (correlation linkage)", "correlation", 15),
]
_DATA = None


def data():
    """Inputs exactly as markernull.main() loads them."""
    global _DATA
    if _DATA is None:
        saved = np.load(mn.SCALED / "pca_centroids_35.npz", allow_pickle=True)
        cell_types = [str(c) for c in saved["cell_types"]]
        X, Y = saved["human"], saved["mouse"]
        hc = pd.read_csv(mn.SCALED / "centroids_human_35.csv", index_col=0).loc[cell_types].values
        mc = pd.read_csv(mn.SCALED / "centroids_mouse_35.csv", index_col=0).loc[cell_types].values
        _DATA = (cell_types, X, Y, 0.5 * (hc + mc))
    return _DATA


def labels_for(link, K, G):
    if link == "ward":
        return mn.ward_labels(G, K)
    if link == "correlation":
        return fcluster(linkage(G, method="average", metric="correlation"), t=K, criterion="maxclust")
    raise ValueError(link)


def null_run(X, Y, blocks, n_perm):
    """markernull.run_null, keeping the null: same calls, same seed, same obs."""
    p, null = mn.lin.stratified_permutation(X, Y, blocks, n_perm=n_perm, seed=mn.SEED)
    obs = mn._procrustes_distance(X, Y)
    return obs / float(np.median(null)), float(p), float(obs), null


def one_config(args):
    link, K, n_perm = args
    cell_types, X, Y, G = data()
    n = len(cell_types)
    t0 = time.time()
    blocks = mn.blocks_from_labels(labels_for(link, K, G), n)
    ratio, p, obs, null = null_run(X, Y, blocks, n_perm)
    obs_lin = float(mn.lin._procrustes_distance(X, Y))          # the 'observed' inside stratified_permutation
    sizes = sorted((len(b) for b in blocks), reverse=True)
    return {
        "linkage": link, "K_requested": K, "n_groups": len(blocks), "group_sizes": sizes,
        "n_nonsingleton_groups": int(sum(s > 1 for s in sizes)),
        "n_types_in_nonsingleton_groups": int(sum(s for s in sizes if s > 1)),
        "n_singleton_types": int(sum(s == 1 for s in sizes)),
        "log10_n_within_group_permutations": mn.permspace_log10(blocks),
        "n_within_group_permutations": (math.prod(math.factorial(s) for s in sizes)       # exact count where it fits a double
                                        if mn.permspace_log10(blocks) < 15 else None),
        "obs_null": ratio, "p": p, "n_null_leq_observed": int(np.sum(null <= obs_lin)),
        "n_null_equal_to_observed": int(np.sum(null == obs_lin)),
        "significant_at_0.05": bool(p < ALPHA),
        "null_median": float(np.median(null)), "null_mean": float(null.mean()), "null_sd": float(null.std()),
        "null_min": float(null.min()), "null_pct5": float(np.percentile(null, 5)),
        "observed_distance": obs, "n_perm": n_perm, "seed": mn.SEED,
        "groups": [[cell_types[i] for i in b] for b in sorted(blocks, key=lambda b: (-len(b), b[0]))],
        "runtime_sec": round(time.time() - t0, 1),
    }


def run_all(configs):
    ctx = multiprocessing.get_context("spawn")
    with ProcessPoolExecutor(max_workers=N_WORKERS, mp_context=ctx) as ex:
        return list(ex.map(one_config, configs))


def s13_rows():
    import openpyxl
    ws = openpyxl.load_workbook(S13).worksheets[0]
    rows = [r for r in ws.iter_rows(values_only=True) if r[0] and str(r[0]).startswith("T")]
    cols = ["ID", "Category", "Description", "Test Type", "n", "Statistic", "Value", "Raw p", "Bonferroni p (k=55)", "Status", "Figure/Table"]
    return [dict(zip(cols, r[:11])) for r in rows]


def main():
    t_start = time.time()
    cell_types, X, Y, G = data()
    n = len(cell_types)
    N = mn.N_PERM
    floor = 1.0 / (N + 1)

    # null_run is markernull.run_null: identical numbers on two partitions at 2,000 permutations
    equiv = {}
    for link, K in (("ward", 5), ("correlation", 15)):
        blocks = mn.blocks_from_labels(labels_for(link, K, G), n)
        a = mn.run_null(X, Y, blocks, 2000)
        b = null_run(X, Y, blocks, 2000)
        assert a[0] == b[0] and a[1] == b[1], (link, K, a, b[:2])
        equiv[f"{link}_K{K}"] = {"markernull_run_null": [a[0], a[1]], "null_run": [b[0], b[1]], "identical": True}

    # ---- step 1: reproduction gate --------------------------------------------------------------
    dep_tab = pd.read_csv(S10, dtype=str).set_index("partition")
    dep_json = json.load(open(DEP_JSON))
    gate_res = {(r["linkage"], r["K_requested"]): r for r in run_all([(link, K, N) for _, link, K in GATE_ROWS])}
    gate_rows, gate_ok = [], True
    for label, link, K in GATE_ROWS:
        r = gate_res[(link, K)]
        dep_ratio_s, dep_p_s = dep_tab.loc[label, "obs_null"], dep_tab.loc[label, "p_100k"]
        dep_p_tab = float(dep_p_s)
        dj = dep_json["ward_sweep"][str(K)] if link == "ward" else dep_json["correlation_linkage"][str(K)]
        dep_p_full = float(dj["p_100k"])
        is_floor = (dep_p_s == f"{floor:.1e}") and abs(dep_p_full - floor) < 1e-15
        ratio_ok = f"{r['obs_null']:.3f}" == f"{float(dep_ratio_s):.3f}"
        if is_floor:
            tol_tab = tol_full = 0.0
            p_ok = r["p"] == floor
        else:
            tol_tab = 3 * math.sqrt(dep_p_tab * (1 - dep_p_tab) / N)
            tol_full = 3 * math.sqrt(dep_p_full * (1 - dep_p_full) / N)
            p_ok = abs(r["p"] - dep_p_tab) <= tol_tab and abs(r["p"] - dep_p_full) <= tol_full
        gate_ok = gate_ok and ratio_ok and p_ok
        gate_rows.append({
            "deposited_row": label, "linkage": link, "K": K,
            "deposited_obs_null": dep_ratio_s, "recomputed_obs_null": r["obs_null"], "recomputed_obs_null_3dp": f"{r['obs_null']:.3f}",
            "obs_null_equal_to_3dp": ratio_ok,
            "deposited_p_as_printed": dep_p_s, "deposited_p_full_precision_json": dep_p_full, "recomputed_p": r["p"],
            "recomputed_p_as_printed": f"{r['p']:.1e}", "deposited_p_is_permutation_floor": is_floor,
            "tolerance_3se_from_printed_p": tol_tab, "tolerance_3se_from_full_precision_p": tol_full,
            "abs_diff_vs_printed_p": abs(r["p"] - dep_p_tab), "abs_diff_vs_full_precision_p": abs(r["p"] - dep_p_full),
            "p_within_gate": p_ok, "deposited_n_nonsingleton_groups": dep_tab.loc[label, "n_nonsingleton_groups"],
            "recomputed_n_nonsingleton_groups": r["n_nonsingleton_groups"],
        })
    gate = {"rule": "obs/null equal to three decimals; p within 3*sqrt(p(1-p)/100000) of the deposited value, or equal to it where the deposited value is the permutation floor 1/100001",
            "permutation_floor": floor, "rows": gate_rows, "passed": bool(gate_ok)}
    meta = {"seed": mn.SEED, "n_perm": N, "n_types": n, "n_pca_dims": int(X.shape[1]),
            "representation": "species-averaged gene-space centroids (35 x 16,959), output/phase2/scaled_35types",
            "linkage_definitions": {"ward": 'fcluster(linkage(G, method="ward", metric="euclidean"), t=K, criterion="maxclust")',
                                    "correlation": 'fcluster(linkage(G, method="average", metric="correlation"), t=K, criterion="maxclust")'},
            "numpy": np.__version__, "scipy": scipy.__version__, "n_workers": N_WORKERS,
            "null_run_equals_markernull_run_null": equiv}
    if not gate_ok:
        json.dump({"test": "RV2", "meta": meta, "step1_reproduction_gate": gate, "stopped": "gate failed; sweep not run"},
                  open(HERE / "rv2_partition_structure.json", "w"), indent=1)
        print(json.dumps(gate, indent=1))
        sys.exit(1)

    # ---- step 2: full sweep ---------------------------------------------------------------------
    todo = [(link, K, N) for link in LINKAGES for K in K_RANGE if (link, K) not in gate_res]
    res = dict(gate_res)
    res.update({(r["linkage"], r["K_requested"]): r for r in run_all(todo)})
    sweep = {link: [res[(link, K)] for K in K_RANGE] for link in LINKAGES}

    # all deposited (linkage, K) against the deposited JSON at full precision (reported, not gated)
    dep_cmp = []
    for link, key in (("ward", "ward_sweep"), ("correlation", "correlation_linkage")):
        for Ks, d in dep_json[key].items():
            r = res[(link, int(Ks))]
            row = {"linkage": link, "K": int(Ks), "deposited_obs_null_100k": d["obs_null_100k"], "recomputed_obs_null": r["obs_null"],
                   "abs_diff_obs_null": abs(d["obs_null_100k"] - r["obs_null"]), "deposited_p_100k": d["p_100k"], "recomputed_p": r["p"],
                   "abs_diff_p": abs(d["p_100k"] - r["p"])}
            if "sizes" in d:
                row["group_sizes_equal"] = d["sizes"] == r["group_sizes"]
                row["log10_permspace_abs_diff"] = abs(d["log10_permspace"] - r["log10_n_within_group_permutations"])
                row["n_nonsingleton_equal"] = d["n_nonsingleton"] == r["n_nonsingleton_groups"]
            dep_cmp.append(row)
    dep_summary = {"n_configurations": len(dep_cmp), "max_abs_diff_obs_null": max(r["abs_diff_obs_null"] for r in dep_cmp),
                   "max_abs_diff_p": max(r["abs_diff_p"] for r in dep_cmp),
                   "all_group_sizes_equal": all(r.get("group_sizes_equal", True) for r in dep_cmp), "rows": dep_cmp}

    # ---- step 3: what the deposited script ran, where, and the S13 rows -------------------------
    inv = s13_rows()
    by_id = {r["ID"]: r for r in inv}
    marker_rows = [r for r in inv if "arker-similarity" in str(r["Description"]) or "marker-distinctness" in str(r["Description"])]
    tab_rows = list(dep_tab.index)
    step3 = {
        "deposited_script": "analysis/sensitivity_analyses/markernull.py",
        "deposited_ward_K": sorted(int(k) for k in dep_json["ward_sweep"]),
        "deposited_correlation_linkage_K": sorted(int(k) for k in dep_json["correlation_linkage"]),
        "permutations_per_deposited_run": {"gate": dep_json["meta"]["n_perm_gate"], "reported": dep_json["meta"]["n_perm_reported"]},
        "where": {"all runs, 10k and 100k": "analysis/sensitivity_analyses/markernull_results.json (keys ward_sweep, correlation_linkage)",
                  "table rows": "docs/supplementary_materials/table_S10_markernull.csv (S10 Table)",
                  "figure": "docs/supplementary_materials/figure_S8_markernull.pdf = figures/submission/supplementary/figS5_markernull.pdf (S5 Fig A: Ward K = 1..16)"},
        "s10_table_rows": tab_rows,
        "deposited_K_in_s10_table": {"ward": [1, 5, 8, 10, 15], "correlation": [15]},
        "deposited_K_not_in_s10_table": {"ward": [k for k in sorted(int(k) for k in dep_json["ward_sweep"]) if k not in (1, 5, 8, 10, 15)],
                                         "correlation": [k for k in sorted(int(k) for k in dep_json["correlation_linkage"]) if k != 15]},
        "s13_rows_naming_this_analysis": marker_rows,
        "s13_rows_for_the_two_anchor_rows_of_s10": [by_id["T01"], by_id["T02"]],
        "s13_coverage": {"ward K=15": "T67", "monotonicity (not a partition test)": "T68",
                         "K=1 (the unrestricted null; S10 row at 100k permutations)": "T01 is the same test at 1,000,000 permutations; no row for the 100k run",
                         "lineage anchor row of S10": "T02",
                         "ward K=5, 8, 10 (S10 Table)": "no S13 row", "correlation linkage K=15 (S10 Table)": "no S13 row",
                         "ward K=2-4, 6, 7, 9, 11-14, 16 and correlation linkage K=5, 8, 10 (results JSON only)": "no S13 row"},
        "new_in_this_sweep": {"ward": [k for k in K_RANGE if str(k) not in dep_json["ward_sweep"]],
                              "correlation": [k for k in K_RANGE if str(k) not in dep_json["correlation_linkage"]]},
    }

    # ---- reading-rule inputs --------------------------------------------------------------------
    rule = {}
    for link in LINKAGES:
        fails = [r["K_requested"] for r in sweep[link] if not r["significant_at_0.05"]]
        first = res[(link, fails[0])] if fails else None
        rule[link] = {
            "K_with_p_ge_0.05": fails, "K_with_p_lt_0.05": [r["K_requested"] for r in sweep[link] if r["significant_at_0.05"]],
            "first_K_with_p_ge_0.05": fails[0] if fails else None,
            "at_first_failing_K": None if first is None else {k: first[k] for k in [
                "K_requested", "n_groups", "group_sizes", "n_nonsingleton_groups", "n_types_in_nonsingleton_groups",
                "log10_n_within_group_permutations", "n_within_group_permutations", "obs_null", "p"]},
            "significant_at_every_K_1_to_15": all(res[(link, K)]["significant_at_0.05"] for K in range(1, 16)),
            "K_le_15_with_p_ge_0.05": [K for K in range(1, 16) if not res[(link, K)]["significant_at_0.05"]],
            "fails_at_any_K_le_10": any(not res[(link, K)]["significant_at_0.05"] for K in range(1, 11)),
            "K_requested_differs_from_groups_formed": [r["K_requested"] for r in sweep[link] if r["n_groups"] != r["K_requested"]],
        }

    out = {"test": "RV2", "plan": "analysis/redteam/revision/PLAN.md, section RV2", "meta": meta,
           "step1_reproduction_gate": gate, "step2_sweep": sweep, "deposited_runs_at_full_precision": dep_summary,
           "step3_deposited_runs_and_s13": step3, "reading_rule_inputs": rule, "runtime_sec": round(time.time() - t_start, 1)}
    with open(HERE / "rv2_partition_structure.json", "w") as f:
        json.dump(out, f, indent=1, default=str)

    print("GATE", "PASSED" if gate_ok else "FAILED")
    for g in gate_rows:
        print(f"  {g['deposited_row']:<46} dep {g['deposited_obs_null']} / {g['deposited_p_as_printed']}   new {g['recomputed_obs_null']:.6f} / {g['recomputed_p']:.6e}"
              f"   ratio_ok={g['obs_null_equal_to_3dp']} p_ok={g['p_within_gate']}")
    print(f"deposited JSON, {dep_summary['n_configurations']} configurations: max |d obs/null| {dep_summary['max_abs_diff_obs_null']:.2e}, max |d p| {dep_summary['max_abs_diff_p']:.2e}")
    for link in LINKAGES:
        print(f"\n{link}:  K  groups  sizes  nonsingleton  types_in_nonsingleton  log10_perms  obs/null  p")
        for r in sweep[link]:
            print(f"  {r['K_requested']:>2} {r['n_groups']:>3}  {str(r['group_sizes']):<62} {r['n_nonsingleton_groups']:>2} {r['n_types_in_nonsingleton_groups']:>3} "
                  f"{r['log10_n_within_group_permutations']:>7.3f}  {r['obs_null']:.4f}  {r['p']:.6f} {'' if r['significant_at_0.05'] else ' n.s.'}  [id {r['n_null_equal_to_observed']}]")
        print("  rule inputs:", json.dumps({k: v for k, v in rule[link].items() if k != "K_with_p_lt_0.05"}))
    print("runtime_sec", out["runtime_sec"])


if __name__ == "__main__":
    main()
