"""Brief 10A, fourth pass, Part 8, RV27: exact p-values for the six-type pairs of the within-species tissue-pair
control (entry T18 of S13 Table).

PLAN.md (RV27) fixes the data, the gate, the test and the reading rules. This script follows it and decides nothing.

The control (analysis/expanded_negative_controls/expanded_negative_controls.py)
  read data/phase2_scaled/{human,mouse}_scaled.h5ad, the 35-type cells of the primary analysis (log1p of counts
  per 10,000 over the 16,959 shared orthologs, at most 2,000 cells per type), which are git-ignored and not on this
  machine. For every pair of tissues of one species that share at least MIN_SHARED_TYPES types with at least
  MIN_CELLS_PER_TYPE cells in each, it tested the two sets of centroids against each other: PCA of the stacked
  centroids, Procrustes distance, and N_PERMUTATIONS random relabelings of the rows of the second matrix, drawn
  by RandomState(RANDOM_SEED + index of the pair within its species). Its results are in within_species_pairs.csv.

The inputs here
  data/redteam_gate1/ts_primary_cells.h5ad and data/redteam_gate1/tms/tms_primary_cells.h5ad, the cells of the
  primary analysis as Gate 1 rebuilt them. The script first says what each file holds and checks that it has the
  form of the control's input (stop point 8 of the brief if it has not):
    - the matrix is inspected by brief5_common.h5ad_matrix_check (counts or normalized values), and the sum of
      expm1 over every row is taken: a file of log1p of counts per 10,000 gives 10,000 in every row;
    - the genes are compared with the columns of the tracked centroids of the primary analysis
      (output/phase2/scaled_35types/centroids_{human,mouse}_35.csv), and the types with their rows;
    - the mean of each type over its cells is compared with those tracked centroids;
    - the number of cells is compared with that of the RV4 record (rv4_layer2_primary_gate.json), and the largest
      number of cells of a type is taken.
  The files hold the form already, so nothing is normalized here. They are read by two tracked loaders of this
  revision: rv14_layer2_primary_sensitivity.read_obs gives obs of both files in file order (with the paths of
  rv4_layer2_primary_gate.CELLS), and brief5_common.backed_rows gives the rows of X as a csr float32 matrix.

How this script computes
  The functions of the control are imported from its file and not copied, with its constants; its main does not
  run. compute_tissue_centroids and enumerate_tissue_pairs give the pairs; _pca_and_procrustes gives, for each
  pair, the number of types and of components, the distance, the median of the null and their ratio, with the
  seed the control used. The two matrices after the PCA of a pair are not returned by _pca_and_procrustes: they
  are taken from its own call of _permutation_test_silent, which this script wraps by a recorder that keeps a
  copy of the two arguments and passes the call on unchanged. For the pairs with six types the distance of all
  720 orderings of the rows of the second matrix is then computed by _procrustes_distance_silent.

Gate (PLAN.md): the rule of the control returns the 24 stored pairs and no other, each with the stored number of
types and of components; every recomputed distance within a relative 1e-5 of the stored one and every recomputed
ratio within a relative 1e-4. If a pair fails, nothing is enumerated.

Test (PLAN.md): m is 1, for the identity, plus the number of the other 719 orderings whose distance is at or
below the observed distance times (1 + 1e-9); the exact p-value is m/720.

Rounding. The centroids are means of float32 values, so the matrices after the PCA are float32, and the distance
function of the control works in float32 up to its last steps: the distance of one ordering differs by about 1e-7
of itself with the layout of the arrays in memory. The 1e-9 of the plan is smaller than that rounding. The script
therefore computes m three times (as the plan says, on the matrices that the control's call received; with the
distance that the control's own call returned taken as the observed one; and with every matrix laid out afresh)
and records whether the three agree, the largest difference of a distance between layouts, and the relative gap
between the observed distance and the nearest other ordering. It also reads the draws of the stored seed on the
720 distances: by the same rounding a draw of the identity is at or below the observed distance or just above it,
so the stored count of a pair is the number of other draws at or below, with or without the draws of the identity.
None of this is part of the gate or of the reading rules.

Reading rule (a) (PLAN.md): a six-type pair passes when its exact p-value is below 0.01; the pairs with more than
six types keep their stored p-value; the number of pairs that pass, of 24, is reported whatever it is.

Nothing is written but one file. No stored result of the control is changed, and no text, table or figure.

Usage (repo root):  MPLCONFIGDIR=<a writable folder> .venv/bin/python -I -B analysis/redteam/revision/rv27_tissue_pair_exact_p.py
Output: analysis/redteam/revision/rv27_tissue_pair_exact_p.json
Exit status: 0 the gate passed and the pairs were enumerated; 2 stop point 8 (an input or the gate).
"""
import os
import sys

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True

import importlib.util  # noqa: E402
import itertools  # noqa: E402
import json  # noqa: E402
import platform  # noqa: E402
import time  # noqa: E402
from importlib import metadata  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT_JSON = HERE / "rv27_tissue_pair_exact_p.json"
CONTROL_PY = ROOT / "analysis/expanded_negative_controls/expanded_negative_controls.py"
STORED_PAIRS = ROOT / "analysis/expanded_negative_controls/within_species_pairs.csv"
COMMON_PY = HERE / "brief5_common.py"
RV14_PY = HERE / "rv14_layer2_primary_sensitivity.py"
RV4_JSON = HERE / "rv4_layer2_primary_gate.json"
CENTROIDS = {"human": ROOT / "output/phase2/scaled_35types/centroids_human_35.csv",
             "mouse": ROOT / "output/phase2/scaled_35types/centroids_mouse_35.csv"}
SPECIES = ("human", "mouse")
TOL_DISTANCE = 1e-5          # PLAN.md, RV27, gate: relative, on the distance
TOL_RATIO = 1e-4             # PLAN.md, RV27, gate: relative, on the ratio
TIE = 1e-9                   # PLAN.md, RV27, test: at or below the observed distance times (1 + 1e-9)
ALPHA = 0.01                 # PLAN.md, RV27, reading rule (a)
SIX = 6                      # PLAN.md, RV27: the pairs with six types
PER_10K = 10_000.0           # the form of the control's input: counts per 10,000
ROW_SUM_TOL = 1.0            # a row counts as per 10,000 when its sum of expm1 is within 1 of 10,000 (float32 values)
CENTROID_TOL = 1e-5          # the means of the types against the tracked centroids, absolute
MAX_CELLS_PER_TYPE = 2000    # the form of the control's input (brief, Part 8, step 2)

PERMS = list(itertools.permutations(range(SIX)))
PERM_INDEX = {p: i for i, p in enumerate(PERMS)}
assert PERMS[0] == tuple(range(SIX)) and len(PERMS) == 720


def log(msg):
    sys.stderr.write(f"[rv27 {time.strftime('%H:%M:%S')}] {msg}\n")
    sys.stderr.flush()


def load_module(path, name):
    """Import a script as a module: its `if __name__ == "__main__"` block does not run."""
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def rel(path):
    return str(Path(path).resolve().relative_to(ROOT))


def relative_difference(a, b):
    return abs(a - b) / abs(b)


def describe_input(species, path, obs, X, common, expected_cells):
    """What one Gate 1 file holds, and whether it has the form of the control's input."""
    import h5py
    import scipy.sparse as sp
    with h5py.File(path, "r") as f:
        groups = sorted(f.keys())
        obs_columns = sorted(k for k in f["obs"].keys() if k != "_index")
        uns = sorted(f["uns"].keys()) if "uns" in f else []
        layers = sorted(f["layers"].keys()) if "layers" in f else []
        var_names = [v.decode() if isinstance(v, bytes) else str(v) for v in f["var/_index"][:]]
        has_raw = "raw" in f
    matrix = common.h5ad_matrix_check(path, "X", f"X of the {species} file")
    sums = np.empty(X.shape[0], dtype=np.float64)
    for s in range(0, X.shape[0], 8000):
        blk = X[s:s + 8000]
        sums[s:s + 8000] = np.asarray(sp.csr_matrix((np.expm1(blk.data.astype(np.float64)), blk.indices, blk.indptr),
                                                    shape=blk.shape).sum(axis=1)).ravel()
    tracked = pd.read_csv(CENTROIDS[species], index_col=0)
    types = obs["cell_type"].to_numpy()
    per_type = pd.Series(types).value_counts()
    same_types = sorted(per_type.index) == sorted(tracked.index.astype(str))
    same_genes = list(var_names) == list(tracked.columns)
    worst, worst_type = 0.0, None
    if same_types and same_genes:
        for ct in tracked.index:
            mean = np.asarray(X[np.flatnonzero(types == ct)].mean(axis=0)).ravel().astype(np.float64)
            d = float(np.max(np.abs(mean - tracked.loc[ct].to_numpy(dtype=np.float64))))
            if d > worst:
                worst, worst_type = d, str(ct)
    info = {
        "file": rel(path), "bytes": int(Path(path).stat().st_size), "sha256": common.sha256_file(path),
        "groups_of_the_file": groups, "layers": layers, "raw": bool(has_raw), "uns": uns,
        "columns_of_obs": obs_columns,
        "X": {"storage": matrix["storage"], "dtype": matrix["dtype"], "shape": matrix["shape"],
              "stored_values": matrix["stored_values"], "counts_check_of_brief5_common": matrix["counts_check"],
              "row_sample_of_brief5_common": matrix.get("row_sample"),
              "sum_of_expm1_over_every_row": {"rows": int(len(sums)), "min": float(sums.min()), "max": float(sums.max()),
                                              "largest_distance_from_10000": float(np.max(np.abs(sums - PER_10K)))}},
        "genes": {"n": len(var_names), "first_five": var_names[:5],
                  "tracked_centroids": rel(CENTROIDS[species]), "columns_of_the_tracked_centroids": int(tracked.shape[1]),
                  "the_same_names_in_the_same_order": bool(same_genes)},
        "cells": {"n": int(X.shape[0]), "n_in_the_rv4_record": int(expected_cells),
                  "types": int(len(per_type)), "types_of_the_tracked_centroids": int(tracked.shape[0]),
                  "the_same_types": bool(same_types), "fewest_cells_of_a_type": int(per_type.min()),
                  "most_cells_of_a_type": int(per_type.max()),
                  "tissues": int(obs["tissue_general"].nunique()), "donors": int(obs["donor_id"].nunique())},
        "means_of_the_types_against_the_tracked_centroids": {"largest_absolute_difference": worst, "in_type": worst_type,
                                                             "tolerance": CENTROID_TOL},
    }
    checks = {
        "values are not counts (brief5_common counts rule)": not bool(matrix["counts_check"]["is_counts_by_rule"]),
        "every row sums to 10,000 after expm1": bool(np.max(np.abs(sums - PER_10K)) <= ROW_SUM_TOL),
        "the genes are the columns of the tracked centroids, in their order": bool(same_genes),
        "the types are those of the tracked centroids": bool(same_types),
        "at most 2,000 cells per type": bool(per_type.max() <= MAX_CELLS_PER_TYPE),
        "obs has tissue_general and cell_type": bool({"tissue_general", "cell_type"} <= set(obs_columns)),
        "the number of cells is that of the RV4 record": bool(X.shape[0] == expected_cells),
        "the means of the types are the tracked centroids": bool(same_types and same_genes and worst <= CENTROID_TOL),
    }
    info["checks"] = checks
    info["has_the_form_of_the_input_of_the_control"] = bool(all(checks.values()))
    return info, var_names


def main():
    t_start = time.time()
    os.chdir(ROOT)
    import anndata as ad
    common = load_module(COMMON_PY, "brief5_common")
    rv14 = load_module(RV14_PY, "rv14_layer2_primary_sensitivity")
    rv4 = rv14.load_rv4()
    ctl = load_module(CONTROL_PY, "expanded_negative_controls")
    assert (ctl.MIN_SHARED_TYPES, ctl.PCA_VARIANCE_THRESHOLD, ctl.RANDOM_SEED) == (SIX, 0.95, 42), "constants of the control"
    stored = pd.read_csv(STORED_PAIRS, float_precision="round_trip")
    stored_by_id = {r["pair_id"]: r for r in stored.to_dict("records")}
    n_perm = ctl.N_PERMUTATIONS

    def count_of(p):
        """The count of draws at or below the observed distance behind a p-value of the control, (count + 1) / (draws + 1)."""
        return int(round(p * (n_perm + 1))) - 1

    def identity_draws(n, seed):
        """How often the draws of the control's test, RandomState(seed).permutation(n), give the identity."""
        rng, same = np.random.RandomState(seed), np.arange(n)
        return sum(1 for _ in range(n_perm) if np.array_equal(rng.permutation(n), same))
    expected_cells = {sp: json.load(open(RV4_JSON))["cells"][sp]["cells"] for sp in SPECIES}

    out = {
        "test": "RV27",
        "plan": "analysis/redteam/revision/PLAN.md, block RV27 (commit 'Revision plan: RV27 reading rules')",
        "what": "exact p-values for the six-type pairs of the within-species tissue-pair control (entry T18)",
        "control": {"script": rel(CONTROL_PY), "sha256": common.sha256_file(CONTROL_PY),
                    "functions_imported_unchanged": ["compute_tissue_centroids", "enumerate_tissue_pairs",
                                                     "_pca_and_procrustes", "_procrustes_distance_silent",
                                                     "_permutation_test_silent (called by _pca_and_procrustes; wrapped "
                                                     "here by a recorder that copies its two matrices and passes the "
                                                     "call on unchanged)"],
                    "main_run": False,
                    "constants": {k: getattr(ctl, k) for k in ("MIN_SHARED_TYPES", "MIN_CELLS_PER_TYPE", "N_PERMUTATIONS",
                                                               "PCA_VARIANCE_THRESHOLD", "RANDOM_SEED")},
                    "stored_results": rel(STORED_PAIRS), "stored_results_sha256": common.sha256_file(STORED_PAIRS),
                    "stored_pairs": int(len(stored))},
        "loaders": {"obs": "rv14_layer2_primary_sensitivity.read_obs (analysis/redteam/revision/"
                           "rv14_layer2_primary_sensitivity.py), with the paths of rv4_layer2_primary_gate.CELLS",
                    "X": "brief5_common.backed_rows (analysis/redteam/revision/brief5_common.py) on the file opened "
                         "by anndata.read_h5ad(path, backed='r'), all rows in file order",
                    "normalization_applied_here": "none: the files already hold log1p of counts per 10,000",
                    "matrix_inspected_by": "brief5_common.h5ad_matrix_check"},
        "inputs": {},
    }

    # ------------------------------------------------------------------------------------------------- the recorder
    original_test = ctl._permutation_test_silent
    captured = {}

    def recorder(X, Y, n_permutations=ctl.N_PERMUTATIONS, seed=ctl.RANDOM_SEED):
        captured.update({"X": np.array(X, copy=True), "Y": np.array(Y, copy=True), "seed": int(seed),
                         "n_permutations": int(n_permutations)})
        return original_test(X, Y, n_permutations=n_permutations, seed=seed)
    ctl._permutation_test_silent = recorder

    # ------------------------------------------------------------------------------------- the inputs and the gate
    obs_all = rv14.read_obs(rv4)
    rows, matrices, inputs_ok = [], {}, True
    for sp in SPECIES:
        path = Path(rv4.CELLS[sp])
        backed = ad.read_h5ad(path, backed="r")
        X = common.backed_rows(backed, np.arange(backed.n_obs))
        backed.file.close()
        obs = obs_all[sp]["obs"]
        info, var_names = describe_input(sp, path, obs, X, common, expected_cells[sp])
        info["read_obs_of_rv14"] = {"n_genes": obs_all[sp]["n_genes"], "stored_zeros": obs_all[sp]["stored_zeros"],
                                    "min_stored_value": obs_all[sp]["min_stored_value"]}
        out["inputs"][sp] = info
        log(f"{sp}: {X.shape[0]} cells x {X.shape[1]} genes; form of the control's input: "
            f"{info['has_the_form_of_the_input_of_the_control']}")
        if not info["has_the_form_of_the_input_of_the_control"]:
            inputs_ok = False
            continue
        frame = obs[["tissue_general", "cell_type"]].copy()
        frame.index = frame.index.astype(str)
        adata = ad.AnnData(X=X, obs=frame, var=pd.DataFrame(index=pd.Index(var_names)))
        t0 = time.time()
        tissue_centroids = ctl.compute_tissue_centroids(adata, min_cells=ctl.MIN_CELLS_PER_TYPE)
        pairs = ctl.enumerate_tissue_pairs(tissue_centroids, min_shared=ctl.MIN_SHARED_TYPES)
        out["inputs"][sp]["tissues_with_a_centroid"] = {t: int(len(df)) for t, df in sorted(tissue_centroids.items())}
        log(f"{sp}: {len(tissue_centroids)} tissues with a centroid, {len(pairs)} pairs ({time.time() - t0:.1f} s)")
        for idx, (t1, t2, shared) in enumerate(pairs):
            captured.clear()
            result = ctl._pca_and_procrustes(tissue_centroids[t1].loc[shared], tissue_centroids[t2].loc[shared],
                                             n_permutations=ctl.N_PERMUTATIONS, seed=ctl.RANDOM_SEED + idx)
            pair_id = f"{sp}_{t1}_vs_{t2}"
            assert captured["seed"] == ctl.RANDOM_SEED + idx and captured["X"].shape[0] == result["n_types"]
            assert result["cell_types"] == sorted(shared)
            matrices[pair_id] = (captured["X"], captured["Y"], captured["seed"])
            s = stored_by_id.get(pair_id)
            row = {"pair_id": pair_id, "species": sp, "tissue_a": t1, "tissue_b": t2,
                   "index_within_species": idx, "seed": int(ctl.RANDOM_SEED + idx),
                   "shared_types": list(result["cell_types"]),
                   "recomputed": {"n_types": int(result["n_types"]), "n_pca": int(result["n_pca"]),
                                  "distance": float(result["distance"]), "null_median": float(result["null_median"]),
                                  "obs_to_null_ratio": float(result["obs_to_null_ratio"]), "p_value": float(result["p_value"]),
                                  "count_of_draws_at_or_below_the_observed": count_of(result["p_value"])},
                   "dtype_of_the_matrices_after_the_pca": str(captured["X"].dtype),
                   "identity_drawn_among_the_draws_of_the_seed": identity_draws(result["n_types"], ctl.RANDOM_SEED + idx),
                   "in_the_stored_file": s is not None}
            if s is not None:
                row["stored"] = {"n_types": int(s["n_types"]), "n_pca": int(s["n_pca"]), "distance": float(s["distance"]),
                                 "null_median": float(s["null_median"]), "obs_to_null_ratio": float(s["obs_to_null_ratio"]),
                                 "p_value": float(s["p_value"]), "significant_001": bool(s["significant_001"]),
                                 "count_of_draws_at_or_below_the_observed": count_of(s["p_value"])}
                row["relative_difference_distance"] = relative_difference(result["distance"], s["distance"])
                row["relative_difference_ratio"] = relative_difference(result["obs_to_null_ratio"], s["obs_to_null_ratio"])
                row["gate"] = {"n_types": int(result["n_types"]) == int(s["n_types"]),
                               "n_pca": int(result["n_pca"]) == int(s["n_pca"]),
                               "distance": bool(row["relative_difference_distance"] <= TOL_DISTANCE),
                               "ratio": bool(row["relative_difference_ratio"] <= TOL_RATIO)}
                row["passes_the_gate"] = bool(all(row["gate"].values()))
                # not part of the gate: the count behind the p-value of this run against the stored one
                difference = row["recomputed"]["count_of_draws_at_or_below_the_observed"] - row["stored"]["count_of_draws_at_or_below_the_observed"]
                row["recomputed_count_minus_stored_count"] = difference
                row["counts"] = ("equal" if difference == 0 else
                                 "differ by the identity draws" if abs(difference) == row["identity_drawn_among_the_draws_of_the_seed"]
                                 else "differ otherwise")
            else:
                row["passes_the_gate"] = False
            rows.append(row)
        del adata, X

    if not inputs_ok:
        out["stopped"] = "stop point 8: an input is not what step 2 of Part 8 names; nothing was enumerated"
        out["wall_time_sec"] = round(time.time() - t_start, 1)
        common.dump_json(out, OUT_JSON)
        log(out["stopped"])
        return 2

    recomputed_ids, stored_ids = [r["pair_id"] for r in rows], list(stored["pair_id"])
    gate = {
        "tolerance_distance_relative": TOL_DISTANCE, "tolerance_ratio_relative": TOL_RATIO,
        "pairs_returned_by_the_rule_of_the_control": len(recomputed_ids), "pairs_stored": len(stored_ids),
        "returned_and_not_stored": sorted(set(recomputed_ids) - set(stored_ids)),
        "stored_and_not_returned": sorted(set(stored_ids) - set(recomputed_ids)),
        "in_the_order_of_the_stored_file": recomputed_ids == stored_ids,
        "pairs_with_the_stored_number_of_types": sum(1 for r in rows if r.get("gate", {}).get("n_types")),
        "pairs_with_the_stored_number_of_components": sum(1 for r in rows if r.get("gate", {}).get("n_pca")),
        "pairs_with_the_distance_within_tolerance": sum(1 for r in rows if r.get("gate", {}).get("distance")),
        "pairs_with_the_ratio_within_tolerance": sum(1 for r in rows if r.get("gate", {}).get("ratio")),
        "largest_relative_difference_distance": max((r.get("relative_difference_distance", np.inf) for r in rows), default=None),
        "largest_relative_difference_ratio": max((r.get("relative_difference_ratio", np.inf) for r in rows), default=None),
        "not_part_of_the_gate": {
            "what": "the count of draws at or below the observed distance behind the p-value of this run, against the "
                    "stored one. The matrices after the PCA are float32, so the distance of one ordering differs by "
                    "about 1e-7 of itself with the layout of the arrays in memory; a draw of the identity is then at or "
                    "below the observed distance, or just above it, by that rounding",
            "dtype_of_the_matrices_after_the_pca": sorted({r["dtype_of_the_matrices_after_the_pca"] for r in rows}),
            "pairs_with_equal_counts": sum(1 for r in rows if r.get("counts") == "equal"),
            "pairs_whose_counts_differ_by_the_identity_draws": sum(1 for r in rows if r.get("counts") == "differ by the identity draws"),
            "pairs_whose_counts_differ_otherwise": [r["pair_id"] for r in rows if r.get("counts") == "differ otherwise"]},
    }
    gate["passed"] = bool(set(recomputed_ids) == set(stored_ids) and len(recomputed_ids) == len(stored_ids)
                          and all(r["passes_the_gate"] for r in rows))
    out["gate"] = gate
    out["pairs"] = rows
    log(f"gate: {'passed' if gate['passed'] else 'FAILED'}; largest relative difference: distance "
        f"{gate['largest_relative_difference_distance']:.3g}, ratio {gate['largest_relative_difference_ratio']:.3g}")
    if not gate["passed"]:
        out["stopped"] = ("stop point 8: the gate failed; nothing was enumerated. PLAN.md: the paper states that the 11 "
                          "pairs were tested by random relabelings and that their p-values are approximate")
        out["wall_time_sec"] = round(time.time() - t_start, 1)
        common.dump_json(out, OUT_JSON)
        log(out["stopped"])
        return 2

    # ----------------------------------------------------------------------------------------------------- the test
    exact = []
    for r in rows:
        if r["recomputed"]["n_types"] != SIX:
            continue
        X, Y, seed = matrices[r["pair_id"]]
        d720 = np.array([ctl._procrustes_distance_silent(X, Y[np.array(p)]) for p in PERMS])
        observed, others = float(d720[0]), d720[1:]
        at_or_below = int(np.sum(others <= observed * (1 + TIE)))
        strictly_below = int(np.sum(others < observed * (1 - TIE)))
        m = 1 + at_or_below
        # the same count with the distance that the control's own call returned as the observed one, and with every
        # matrix laid out afresh in memory: the rounding of float32 must not move an ordering across the observed distance
        gate_distance = r["recomputed"]["distance"]
        m_gate = 1 + int(np.sum(others <= gate_distance * (1 + TIE)))
        Xc, Yc = np.ascontiguousarray(X), np.ascontiguousarray(Y)
        d720_c = np.array([ctl._procrustes_distance_silent(Xc, np.ascontiguousarray(Yc[np.array(p)])) for p in PERMS])
        m_contiguous = 1 + int(np.sum(d720_c[1:] <= float(d720_c[0]) * (1 + TIE)))
        noise = max(abs(observed - gate_distance), abs(float(d720_c[0]) - observed), float(np.max(np.abs(d720_c - d720)))) / observed
        gap = float(np.min(np.abs(others - observed)) / observed)
        rng = np.random.RandomState(seed)
        draws = np.array([PERM_INDEX[tuple(int(v) for v in rng.permutation(SIX))] for _ in range(n_perm)])
        identity_drawn = int(np.sum(draws == 0))
        assert identity_drawn == r["identity_drawn_among_the_draws_of_the_seed"]
        others_drawn_at_or_below = int(np.sum((d720[draws] <= observed * (1 + TIE)) & (draws != 0)))
        stored_p, stored_count = r["stored"]["p_value"], r["stored"]["count_of_draws_at_or_below_the_observed"]
        here_count = r["recomputed"]["count_of_draws_at_or_below_the_observed"]

        def read_count(count):
            return ("the other draws at or below, and the draws of the identity" if count == others_drawn_at_or_below + identity_drawn
                    else "the other draws at or below, without the draws of the identity" if count == others_drawn_at_or_below
                    else "neither")
        exact.append({
            "pair_id": r["pair_id"], "species": r["species"], "tissue_a": r["tissue_a"], "tissue_b": r["tissue_b"],
            "shared_types": r["shared_types"], "n_pca": r["recomputed"]["n_pca"], "seed": seed,
            "observed_distance": observed,
            "orderings": len(PERMS),
            "other_orderings_at_or_below_the_observed_distance": at_or_below,
            "of_them_within_1e-9_of_it": at_or_below - strictly_below,
            "m": m, "exact_p": m / len(PERMS),
            "smallest_distance_among_the_other_719": float(others.min()),
            "smallest_other_distance_as_a_multiple_of_the_observed": float(others.min() / observed),
            "median_of_the_720_distances": float(np.median(d720)),
            "rounding": {
                "what": "float32 matrices: the distance of one ordering differs with the layout of the arrays in memory",
                "distance_returned_by_the_call_of_the_control": gate_distance,
                "largest_relative_difference_of_a_distance_between_layouts": noise,
                "nearest_other_ordering_to_the_observed_distance_relative": gap,
                "m_with_the_distance_returned_by_the_control_as_observed": m_gate,
                "m_with_every_matrix_contiguous": m_contiguous,
                "m_is_the_same_in_the_three_computations": bool(m == m_gate == m_contiguous)},
            "stored_p": stored_p,
            "stored_count_of_draws_at_or_below_the_observed": stored_count,
            "draws_of_the_stored_seed_read_on_the_720_distances": {
                "draws": int(n_perm), "identity_drawn": identity_drawn,
                "other_draws_at_or_below_the_observed": others_drawn_at_or_below,
                "the_stored_count_is": read_count(stored_count),
                "count_of_the_call_of_the_control_in_this_run": here_count,
                "the_count_of_this_run_is": read_count(here_count),
                "median_of_the_draws_minus_the_null_median_of_this_run": float(np.median(d720[draws]) - r["recomputed"]["null_median"])},
            "passes_under_rule_a": bool(m / len(PERMS) < ALPHA),
            "stored_p_below_0.01": bool(stored_p < ALPHA),
            "stored_p_below_1_over_720": bool(stored_p < 1 / len(PERMS)),
        })
        assert exact[-1]["passes_under_rule_a"] == (m <= 7), "rule (a): below 0.01 is m of 7 or less"
    out["six_type_pairs"] = exact
    out["six_type_pairs_summary"] = {
        "pairs": len(exact), "m": [e["m"] for e in exact],
        "m_is_the_same_in_the_three_computations_for_every_pair": bool(all(e["rounding"]["m_is_the_same_in_the_three_computations"] for e in exact)),
        "largest_relative_difference_of_a_distance_between_layouts": max(e["rounding"]["largest_relative_difference_of_a_distance_between_layouts"] for e in exact),
        "smallest_relative_gap_between_the_observed_distance_and_another_ordering": min(e["rounding"]["nearest_other_ordering_to_the_observed_distance_relative"] for e in exact),
        "pairs_with_an_ordering_within_1e-9": sum(1 for e in exact if e["of_them_within_1e-9_of_it"]),
        "stored_counts_explained_by_the_720_distances": sum(1 for e in exact if e["draws_of_the_stored_seed_read_on_the_720_distances"]["the_stored_count_is"] != "neither"),
        "stored_counts_with_the_draws_of_the_identity": sum(1 for e in exact if e["draws_of_the_stored_seed_read_on_the_720_distances"]["the_stored_count_is"].endswith("and the draws of the identity")),
        "stored_counts_without_the_draws_of_the_identity": sum(1 for e in exact if e["draws_of_the_stored_seed_read_on_the_720_distances"]["the_stored_count_is"].endswith("without the draws of the identity")),
        "pairs_with_a_stored_p_below_1_over_720": [e["pair_id"] for e in exact if e["stored_p_below_1_over_720"]],
    }

    # ---------------------------------------------------------------------------------------------- reading rule (a)
    exact_by_id = {e["pair_id"]: e for e in exact}
    verdicts = []
    for r in rows:
        six = r["pair_id"] in exact_by_id
        passes = exact_by_id[r["pair_id"]]["passes_under_rule_a"] if six else bool(r["stored"]["p_value"] < ALPHA)
        verdicts.append({"pair_id": r["pair_id"], "n_types": r["recomputed"]["n_types"],
                         "p_used": exact_by_id[r["pair_id"]]["exact_p"] if six else r["stored"]["p_value"],
                         "which_p": "exact, m/720" if six else "stored, 10,000 random relabelings",
                         "passes": passes, "stored_p_below_0.01": bool(r["stored"]["p_value"] < ALPHA)})
    out["reading_rule_a"] = {
        "alpha": ALPHA, "pairs": len(verdicts), "six_type_pairs": len(exact),
        "pairs_with_more_than_six_types": len(verdicts) - len(exact),
        "pairs_that_pass": sum(1 for v in verdicts if v["passes"]),
        "six_type_pairs_that_pass": sum(1 for v in verdicts if v["passes"] and v["n_types"] == SIX),
        "pairs_with_more_than_six_types_that_pass": sum(1 for v in verdicts if v["passes"] and v["n_types"] != SIX),
        "pairs_with_a_stored_p_below_0.01": sum(1 for v in verdicts if v["stored_p_below_0.01"]),
        "pairs_whose_verdict_differs_from_the_stored_one": [v["pair_id"] for v in verdicts if v["passes"] != v["stored_p_below_0.01"]],
        "exact_p_smallest": min(e["exact_p"] for e in exact) if exact else None,
        "exact_p_largest": max(e["exact_p"] for e in exact) if exact else None,
        "verdicts": verdicts,
    }
    out["reading_rule_a"]["the_count_is_that_of_the_stored_p_values"] = bool(
        out["reading_rule_a"]["pairs_that_pass"] == out["reading_rule_a"]["pairs_with_a_stored_p_below_0.01"])
    out["not_changed"] = ("reading rules (b), (c) and (d): entry T18 stays outside the inferential family; the stored "
                          "ratios, their mean and the count of pairs at or below the cross-species value are not "
                          "replaced; no stored result file of the control is changed")
    out["environment"] = {"python": platform.python_version(), "platform": platform.platform(),
                          **{p: metadata.version(p) for p in ("numpy", "scipy", "scikit-learn", "pandas", "anndata", "h5py")}}
    out["wall_time_sec"] = round(time.time() - t_start, 1)
    common.dump_json(out, OUT_JSON)
    log(f"six-type pairs: {len(exact)}; pairs that pass under rule (a): {out['reading_rule_a']['pairs_that_pass']} of "
        f"{len(verdicts)}; wrote {rel(OUT_JSON)} ({out['wall_time_sec']} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
