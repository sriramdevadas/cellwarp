#!/usr/bin/env python3
"""
RV19: exact permutation p for the tests on six landmarks (PLAN.md, block "Brief 7").

Six landmarks have 720 relabelings. For each test this script computes the Procrustes distance of every one of
the 720 relabelings of the arm the deposited script permutes, exactly as that script computes one permuted
distance, and from them the exact p, the exact null median and obs/null against it.

Tests
  a   Andrews against Tabula Muris Senis, corrected (RV8); scripts/31_andrews_replication.py
  b   the within-human control, pooled human arm against Tabula Sapiens, corrected (RV9);
      scripts/15_hca_centroid_comparison.py, comparison A
  c   Tabula Sapiens against Tabula Muris Senis on the same six types (the 0.317 value), computed twice:
      c_scripts09  as scripts/09_negative_control_v2.py has it. That script does not compute the value: lines
                   583-609 read output/phase2/procrustes_results.json, which scripts/04_procrustes_analysis.py
                   wrote. The computation mirrored is therefore scripts/04.
      c_scripts15  as scripts/15_hca_centroid_comparison.py computes it (comparison B)
  d   the S4 Fig control of scripts/09_negative_control_v2.py (Tabula Sapiens against the second human atlas,
      the 0.607 value)

Deposited code used
  Imported and called unchanged from src/cellwarp/procrustes.py: pca_reduce_centroids (lines 143-216),
  procrustes_align (224-360), permutation_test (410-491) and _procrustes_distance (368-407), the function
  permutation_test calls for the observed distance (line 459) and for each permuted distance (line 465).
  Mirrored, with the line numbers beside each mirrored line:
    scripts/31 main(): 345, 411-413, 431-438, 446-448, 451, 454-456, 461 (as RV8 mirrored them)
    scripts/15 main(): 107, 159-161, 165, 168, 170 (comparison A); 185-187, 190, 193, 195 (comparison B)
    scripts/04 main(): 114-115 (the checkpoint branch: tables read with pandas' default dtype), 143-145, 164, 174
    scripts/09 main(): 432-434, 476-489 (no gene is missing, so nothing is restricted), 511-513, 522, 531, 638
    src/cellwarp/procrustes.py compute_centroids(), lines 118-134, and the same lines of scripts/31
    (308-324): only the construction of the centroid frame (sorted types, one float32 vector per type,
    pd.DataFrame(centroids, index=gene_ids).T). The vectors are taken from a centroid table instead of from
    cells. No cell is read.

Why the frame construction is mirrored. Where a deposited script computes centroids from cells they are float32
and the frame is C-ordered; a table read from CSV is Fortran-ordered. numpy.vstack keeps Fortran order when every
input has it, and the column means that PCA subtracts are then summed in a different order. In single precision
that moves the distance in the sixth significant digit. Built as compute_centroids builds it, the frame gives the
stored distances of RV8 and RV9 (the gate reports the differences).

The relabelings. permutation_test draws numpy.random.RandomState(seed).permutation(n) 10,000 times (lines 456,
464) and permutes the rows of its second argument (line 465). The 720 relabelings are
itertools.permutations(range(6)); the first is the identity. Each distance is
_procrustes_distance(X, Y[np.array(perm)]), the call of line 465.

Exact p (PLAN.md): (number of relabelings with a distance at or below the observed one, the identity included)
/ 720. The identity relabeling is the observed arrangement and is counted as such; a non-identity relabeling
counts if its distance is at or below the observed distance of line 459 plus the gate tolerance, 1e-9. The JSON
gives the gap between the observed distance and the nearest non-identity relabeling, so that the count can be
seen not to depend on the tolerance.

Gate (PLAN.md): the identity relabeling returns the stored observed distance to 1e-9, and every distance among
the script's 10,000 draws occurs among the 720 to 1e-9. Condition 2 is evaluated on the draws regenerated here by
the deposited function and on every stored array of draws of the run on record (the deposit's, or RV9's own run
of scripts/15 under data/revision/rv9/out_script15/). A test whose gate fails is stopped: its numbers are kept
in the JSON and no branch of a reading rule is named for it.

An addition that no rule reads (marked as such in the JSON): for the two computations that scripts/15 makes in
single precision, the same computation with the same centroid values held as float64.

Run:  .venv/bin/python analysis/redteam/revision/rv19_exact_p_six_landmarks.py
Output: analysis/redteam/revision/rv19_exact_p_six_landmarks.json
No network. Nothing outside analysis/redteam/revision/ is written.
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import itertools
import json
import platform
import sys
import time
from decimal import ROUND_FLOOR, ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
REV = ROOT / "analysis" / "redteam" / "revision"
JSON_PATH = REV / "rv19_exact_p_six_landmarks.json"

sys.path.insert(0, str(ROOT / "src"))
from cellwarp.procrustes import (  # noqa: E402
    RANDOM_SEED,
    _procrustes_distance,
    pca_reduce_centroids,
    permutation_test,
    procrustes_align,
)

TOL = 1e-9
N_PERMUTATIONS = 10_000
ALPHA = 0.05

T_ANDREWS = REV / "rv8_andrews_centroids_corrected.csv"
T_HCA = REV / "rv9_hca_centroids_corrected.csv"
T_TS6 = ROOT / "output/phase2/centroids_human.csv"
T_TMS6 = ROOT / "output/phase2/centroids_mouse.csv"
T_TMS35 = ROOT / "output/phase2/scaled_35types/centroids_mouse_35.csv"
T_H2 = ROOT / "output/phase2/negative_control_v2/centroids_human2_v2.csv"

J_RV8 = REV / "rv8_andrews_rebuild.json"
J_RV9 = REV / "rv9_hca_mca_rebuild.json"
J_S15 = ROOT / "output/validation/hca_centroid_comparison/hca_centroid_comparison.json"
J_S04 = ROOT / "output/phase2/procrustes_results.json"
J_S09 = ROOT / "output/phase2/negative_control_v2/negctrl_v2_results.json"
C_S09 = ROOT / "output/phase2/negative_control_v2/comparison_3way.csv"

N_S04 = ROOT / "output/phase2/null_distribution.npy"
N_S09 = ROOT / "output/phase2/negative_control_v2/null_distribution_negctrl_v2.npy"
N_S15B_DEP = ROOT / "output/validation/hca_centroid_comparison/null_b_tabula_hvm.npy"
N_S15A_RV9 = ROOT / "data/revision/rv9/out_script15/null_a_hca_vs_tabula.npy"
N_S15B_RV9 = ROOT / "data/revision/rv9/out_script15/null_b_tabula_hvm.npy"


def rel(p):
    return str(Path(p).resolve().relative_to(ROOT))


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def quiet(func, *args, **kwargs):
    """The deposited functions print on every call; their output is discarded, not edited."""
    with contextlib.redirect_stdout(io.StringIO()):
        return func(*args, **kwargs)


def header_genes(path):
    with open(path) as f:
        return f.readline().rstrip("\n").split(",")[1:]


def read_float32(path):
    """A centroid table written from a float32 frame (shortest float32 form), read back as float32: the values the
    script held in memory. RV8 and RV9 read their tables the same way."""
    genes = header_genes(path)
    return pd.read_csv(path, index_col=0, dtype={g: np.float32 for g in genes})


def read_default(path):
    """pd.read_csv(path, index_col=0): float64, as scripts/04 line 114-115, scripts/09 line 432 and scripts/31
    line 345 read their tables."""
    return pd.read_csv(path, index_col=0)


def frame_as_compute_centroids(table, types, dtype=np.float32):
    """Mirror of src/cellwarp/procrustes.py lines 118-134 (and scripts/31 lines 308-324): the centroid frame as
    compute_centroids builds it, with each type's mean vector taken from a centroid table instead of from cells."""
    cell_types = sorted(types)                                              # line 118
    gene_ids = table.columns.tolist()                                       # line 119
    centroids = {}                                                          # line 121
    for ct in cell_types:                                                   # line 122
        centroids[ct] = table.loc[ct].to_numpy(dtype=dtype).copy()         # lines 125-126 (the vector, from the table)
    df = pd.DataFrame(centroids, index=gene_ids).T                          # line 133
    df.index.name = "cell_type"                                             # line 134
    return df


def layout(a):
    return {"dtype": str(a.dtype), "c_contiguous": bool(a.flags["C_CONTIGUOUS"]),
            "f_contiguous": bool(a.flags["F_CONTIGUOUS"])}


def two_decimals(x):
    d = Decimal(repr(float(x)))
    return {"rounded_to_two_decimals": str(d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
            "first_two_decimals": str(d.quantize(Decimal("0.01"), rounding=ROUND_FLOOR)),
            "rounded_to_three_decimals": str(d.quantize(Decimal("0.001"), rounding=ROUND_HALF_UP))}


# ----------------------------------------------------------------------------------------------------------------
# The relabelings
# ----------------------------------------------------------------------------------------------------------------
PERMS = list(itertools.permutations(range(6)))
IDENTITY = tuple(range(6))
PERM_INDEX = {p: i for i, p in enumerate(PERMS)}
assert PERMS[0] == IDENTITY and len(PERMS) == 720


def script_draw_sequence(n, seed):
    """The relabelings permutation_test draws, in order (lines 456 and 464)."""
    rng = np.random.RandomState(seed)
    return [tuple(int(v) for v in rng.permutation(n)) for _ in range(N_PERMUTATIONS)]


DRAWS = script_draw_sequence(6, RANDOM_SEED)
DRAW_IDX = np.array([PERM_INDEX[d] for d in DRAWS])
IDENTITY_DRAWS = np.flatnonzero(DRAW_IDX == 0)
TIMES_DRAWN = np.bincount(DRAW_IDX, minlength=720)


def nearest_of_720(values, d720):
    """For each value, the absolute difference to the nearest of the 720 distances."""
    s = np.sort(d720)
    pos = np.clip(np.searchsorted(s, values), 1, len(s) - 1)
    return np.minimum(np.abs(values - s[pos - 1]), np.abs(values - s[pos]))


def analyse(human_frame, mouse_frame, variance_threshold, seed):
    """PCA, alignment, the script's permutation test, and the 720 relabelings of the second argument."""
    X, Y, pca_model, cell_types = quiet(pca_reduce_centroids, human_frame, mouse_frame,
                                        variance_threshold=variance_threshold)
    result = quiet(procrustes_align, X, Y)
    p_here, null_here = quiet(permutation_test, X, Y, n_permutations=N_PERMUTATIONS, seed=seed)
    observed = float(_procrustes_distance(X, Y))                             # procrustes.py line 459
    d720 = np.array([float(_procrustes_distance(X, Y[np.array(p)])) for p in PERMS])   # line 465, every relabeling
    contiguous = float(_procrustes_distance(np.ascontiguousarray(X), np.ascontiguousarray(Y)))
    return {"X": X, "Y": Y, "pca": pca_model, "types": cell_types, "result": result, "p_here": float(p_here),
            "null_here": null_here, "observed": observed, "d720": d720, "contiguous": contiguous}


def summarise(a, stored, saved_arrays, human_frame, mouse_frame):
    X, Y, d720, observed, result = a["X"], a["Y"], a["d720"], a["observed"], a["result"]
    null_here = a["null_here"]
    n = X.shape[0]
    non_identity = d720[1:]
    at_or_below_non_identity = int(np.sum(non_identity <= observed + TOL))
    strictly_below_non_identity = int(np.sum(non_identity < observed - TOL))
    within_tol_non_identity = int(np.sum(np.abs(non_identity - observed) <= TOL))
    gap = float(np.min(np.abs(non_identity - observed)))
    noise = max(abs(float(d720[0]) - observed), abs(a["contiguous"] - observed), abs(float(result.distance) - observed))
    count = 1 + at_or_below_non_identity
    median720 = float(np.median(d720))
    median_10k_here = float(np.median(null_here))

    # ---- gate
    cond1_diff = abs(float(d720[0]) - stored["distance"])
    regenerated_same = float(np.max(np.abs(null_here - d720[DRAW_IDX])))
    regenerated_nearest = float(np.max(nearest_of_720(null_here, d720)))
    arrays = []
    for label, path in saved_arrays:
        entry = {"run": label, "path": rel(path), "exists": bool(Path(path).exists())}
        if entry["exists"]:
            sn = np.load(path)
            entry.update({
                "sha256": sha256_file(path), "n": int(sn.size),
                "max_abs_difference_to_the_nearest_of_the_720": float(np.max(nearest_of_720(sn, d720))),
                "max_abs_difference_to_the_distance_of_the_same_relabeling": float(np.max(np.abs(sn - d720[DRAW_IDX]))),
                "every_draw_among_the_720_to_1e-9": bool(np.max(nearest_of_720(sn, d720)) <= TOL),
                "median": float(np.median(sn)), "minimum": float(np.min(sn)),
                "distinct_values_at_1e-9": int(len(np.unique(np.round(sn, 9)))),
                "identity_draws_minus_this_array's_own_run_observed_distance":
                    sorted({float(v) for v in (sn[IDENTITY_DRAWS] - stored["array_run_distance"].get(label, np.nan))}),
                "entries_at_or_below_that_distance": int(np.sum(sn <= stored["array_run_distance"].get(label, np.nan))),
            })
        arrays.append(entry)
    cond2_regenerated = bool(regenerated_nearest <= TOL)
    gating_arrays = [e for e in arrays if e["exists"] and e["run"] in stored["gating_arrays"]]
    cond2_arrays = all(e["every_draw_among_the_720_to_1e-9"] for e in gating_arrays)
    gate = {
        "tolerance": TOL,
        "stored_observed_distance": stored["distance"], "stored_in": stored["distance_source"],
        "identity_relabeling": float(d720[0]),
        "condition_1_abs_difference": cond1_diff, "condition_1_passed": bool(cond1_diff <= TOL),
        "condition_2_draws_regenerated_here": {
            "max_abs_difference_to_the_nearest_of_the_720": regenerated_nearest,
            "max_abs_difference_to_the_distance_of_the_same_relabeling": regenerated_same,
            "passed": cond2_regenerated},
        "condition_2_stored_arrays_of_draws": arrays,
        "stored_arrays_that_enter_the_gate": stored["gating_arrays"],
        "condition_2_passed": bool(cond2_regenerated and cond2_arrays),
    }
    gate["passed"] = bool(gate["condition_1_passed"] and gate["condition_2_passed"])
    if "other_stored_distances" in stored:
        gate["other_stored_distances"] = [
            {**o, "abs_difference_from_the_identity_relabeling": abs(float(d720[0]) - o["distance"]),
             "within_1e-9": bool(abs(float(d720[0]) - o["distance"]) <= TOL)}
            for o in stored["other_stored_distances"]]
    if "stored_null_median" in stored:
        gate["supporting_check_stored_null_median"] = {
            "stored": stored["stored_null_median"], "regenerated_here": median_10k_here,
            "abs_difference": abs(stored["stored_null_median"] - median_10k_here)}
    if "stored_null_mean" in stored:
        gate["supporting_check_stored_null_mean"] = {
            "stored": stored["stored_null_mean"], "regenerated_here": float(np.mean(null_here)),
            "abs_difference": abs(stored["stored_null_mean"] - float(np.mean(null_here)))}

    # ---- how the stored p counted the identity draws
    draws_below = int(np.sum(d720[DRAW_IDX][DRAW_IDX != 0] < observed - TOL))
    stored_n_leq = int(round(stored["p"] * (N_PERMUTATIONS + 1))) - 1
    n_leq_here = int(round(a["p_here"] * (N_PERMUTATIONS + 1))) - 1
    ties = {
        "stored_p": stored["p"], "stored_p_source": stored["p_source"],
        "stored_count_at_or_below_observed": stored_n_leq,
        "formula": "(count + 1) / (10,000 + 1), count = number of draws with distance <= observed in floating "
                   "point (procrustes.py lines 468-469)",
        "draws_of_a_relabeling_strictly_below_the_observed": draws_below,
        "identity_draws_in_the_sequence": int(len(IDENTITY_DRAWS)),
        "identity_draws_counted_in_the_stored_p": stored_n_leq - draws_below,
        "regenerated_here": {"p": a["p_here"], "count_at_or_below_observed": n_leq_here,
                             "identity_draws_counted": n_leq_here - draws_below,
                             "identity_draw_minus_observed": float(d720[0]) - observed},
    }

    # ---- obs/null
    obs_null_script_here = float(result.distance) / median_10k_here
    obs_null_exact = float(result.distance) / median720
    a2, b2 = two_decimals(stored["obs_null"]), two_decimals(obs_null_exact)
    changes_rounded = a2["rounded_to_two_decimals"] != b2["rounded_to_two_decimals"]
    changes_digit = a2["first_two_decimals"] != b2["first_two_decimals"]

    out = {
        "types": list(a["types"]), "n_types": int(n),
        "n_genes": int(human_frame.shape[1]),
        "frames": {"reference_X": layout(human_frame.values), "target_Y_the_arm_permuted": layout(mouse_frame.values)},
        "pca": {"n_components": int(a["pca"].n_components_),
                "variance_explained": float(np.sum(a["pca"].explained_variance_ratio_)),
                "coordinates": layout(X)},
        "observed": {
            "procrustes_align_distance": float(result.distance),
            "permutation_test_observed_line_459": observed,
            "identity_relabeling_line_465": float(d720[0]),
            "identity_relabeling_minus_observed": float(d720[0]) - observed,
            "same_call_on_contiguous_copies_of_X_and_Y": a["contiguous"],
            "contiguous_copies_minus_observed": a["contiguous"] - observed,
            "scaling": float(result.scaling),
        },
        "gate": gate,
        "exact": {
            "relabelings": 720,
            "at_or_below_the_observed_identity_included": count,
            "non_identity_relabelings_strictly_below": strictly_below_non_identity,
            "non_identity_relabelings_within_1e-9_of_the_observed": within_tol_non_identity,
            "gap_to_the_nearest_non_identity_relabeling": gap,
            "largest_floating_point_difference_between_ways_of_computing_the_observed": noise,
            "count_does_not_depend_on_the_tolerance": bool(gap > 1000 * max(noise, TOL)),
            "exact_p": count / 720,
            "exact_p_as_fraction": f"{count}/720",
            "null_median_of_the_720": median720,
            "null_minimum": float(np.min(d720)), "null_maximum": float(np.max(d720)),
            "distinct_distances_at_1e-9": int(len(np.unique(np.round(d720, 9)))),
            "obs_null_against_the_exact_median": obs_null_exact,
            "the_relabelings_at_or_below_the_observed": [
                {"relabeling_of_Y_rows": list(PERMS[i]), "distance": float(d720[i]),
                 "times_drawn_in_the_script's_10,000": int(TIMES_DRAWN[i])}
                for i in np.argsort(d720, kind="stable") if (i == 0 or d720[i] <= observed + TOL)],
        },
        "as_the_script_defines_it": {
            "obs_null_stored": stored["obs_null"], "obs_null_stored_in": stored["obs_null_source"],
            "obs_null_regenerated_here": obs_null_script_here,
            "null_median_of_the_10,000_draws_regenerated_here": median_10k_here,
        },
        "how_the_stored_p_counted_the_identity_draws": ties,
        "reading_rule_obs_null": {
            "stored": dict(value=stored["obs_null"], **a2),
            "against_the_exact_median": dict(value=obs_null_exact, **b2),
            "abs_difference": abs(stored["obs_null"] - obs_null_exact),
            "second_decimal_changes_when_rounded_to_two_decimals": bool(changes_rounded),
            "second_decimal_digit_changes": bool(changes_digit),
            "the_two_readings_of_the_rule_agree": bool(changes_rounded == changes_digit),
            "third_decimal_as_printed_changes": bool(a2["rounded_to_three_decimals"] != b2["rounded_to_three_decimals"]),
        },
        "distances_of_the_720_relabelings_in_itertools_order": [float(v) for v in d720],
    }
    return out


def table_info(path, read_as):
    return {"path": rel(path), "sha256": sha256_file(path), "read_as": read_as}


def main():
    t0 = time.time()
    import scipy
    import sklearn

    rv8 = json.load(open(J_RV8))
    rv9 = json.load(open(J_RV9))
    s15 = json.load(open(J_S15))
    s04 = json.load(open(J_S04))
    s09 = json.load(open(J_S09))
    c09 = pd.read_csv(C_S09).set_index("comparison")

    genes = header_genes(T_TS6)
    for t in (T_TMS6, T_TMS35, T_ANDREWS, T_HCA, T_H2):
        assert header_genes(t) == genes, f"gene columns differ: {t}"
    assert len(genes) == 16959 and genes == sorted(genes)

    tests = {}

    # ---- a. Andrews, corrected (scripts/31 as RV8 mirrored it)
    andrews_table = read_float32(T_ANDREWS)
    andrews_centroids = frame_as_compute_centroids(andrews_table, andrews_table.index)       # scripts/31 line 400
    mouse_centroids_full = read_default(T_TMS35)                                             # line 345
    shared_types = sorted(set(andrews_centroids.index) & set(mouse_centroids_full.index))    # lines 411-413
    human_cent = andrews_centroids.loc[shared_types]                                         # 431
    mouse_cent = mouse_centroids_full.loc[shared_types]                                      # 432
    shared_genes = sorted(set(human_cent.columns) & set(mouse_cent.columns))                 # 435
    human_cent = human_cent[shared_genes]                                                    # 437
    mouse_cent = mouse_cent[shared_genes]                                                    # 438
    a = analyse(human_cent, mouse_cent, 0.95, 42)                                            # 446-448, 451, 454-456
    cor = rv8["corrected"]
    tests["a_andrews"] = dict(
        label="Andrews against Tabula Muris Senis, corrected (RV8)",
        deposited_script="scripts/31_andrews_replication.py",
        reference_X="Andrews human centroids, corrected (float32 in memory)",
        target_Y_the_arm_permuted="Tabula Muris Senis, 35-type table restricted to the six types (float64)",
        inputs=[table_info(T_ANDREWS, "float32, frame built as compute_centroids builds it"),
                table_info(T_TMS35, "pandas default (float64)")],
        **summarise(a, {"distance": cor["procrustes_distance"],
                        "distance_source": "rv8_andrews_rebuild.json, corrected.procrustes_distance",
                        "p": cor["p_value"], "p_source": "rv8_andrews_rebuild.json, corrected.p_value",
                        "obs_null": cor["obs_null_ratio"],
                        "obs_null_source": "rv8_andrews_rebuild.json, corrected.obs_null_ratio",
                        "stored_null_median": cor["null_median"], "stored_null_mean": cor["null_mean"],
                        "gating_arrays": [], "array_run_distance": {}},
                    [], human_cent, mouse_cent))
    tests["a_andrews"]["gate"]["note"] = ("RV8 saved no array of its draws; condition 2 rests on the draws "
                                          "regenerated here, whose median and mean equal RV8's stored ones")

    # ---- b. within-human control, corrected (scripts/15 comparison A)
    hca_table = read_float32(T_HCA)
    ts6_table32 = read_float32(T_TS6)
    tms6_table32 = read_float32(T_TMS6)
    shared_all = sorted(set(hca_table.index) & set(ts6_table32.index) & set(tms6_table32.index))   # scripts/15 line 107
    hca_centroids = frame_as_compute_centroids(hca_table, shared_all)                        # lines 127, 142
    tabula_h_centroids = frame_as_compute_centroids(ts6_table32, shared_all)                 # lines 128, 145
    tabula_m_centroids = frame_as_compute_centroids(tms6_table32, shared_all)                # lines 129, 148
    b = analyse(hca_centroids, tabula_h_centroids, 0.95, RANDOM_SEED)                        # 159-161, 165, 168
    w = rv9["step4"]["within_human_control_hca_vs_tabula_sapiens"]["corrected"]
    tests["b_within_human_control"] = dict(
        label="Within-human control: pooled human arm against Tabula Sapiens, corrected (RV9)",
        deposited_script="scripts/15_hca_centroid_comparison.py, comparison A",
        reference_X="pooled human arm (HCA), corrected centroids (float32)",
        target_Y_the_arm_permuted="Tabula Sapiens six-type centroids (float32)",
        inputs=[table_info(T_HCA, "float32, frame built as compute_centroids builds it"),
                table_info(T_TS6, "float32, frame built as compute_centroids builds it")],
        **summarise(b, {"distance": w["distance"],
                        "distance_source": "rv9_hca_mca_rebuild.json, step4.within_human_control_hca_vs_tabula_sapiens.corrected.distance",
                        "p": w["p_value"], "p_source": "rv9_hca_mca_rebuild.json, same block, p_value",
                        "obs_null": w["obs_null_ratio"],
                        "obs_null_source": "rv9_hca_mca_rebuild.json, same block, obs_null_ratio",
                        "stored_null_median": w["null_median"],
                        "gating_arrays": ["RV9 run of scripts/15"],
                        "array_run_distance": {"RV9 run of scripts/15": w["distance"]}},
                    [("RV9 run of scripts/15", N_S15A_RV9)], hca_centroids, tabula_h_centroids))

    # ---- c. Tabula Sapiens against Tabula Muris Senis, six types, as scripts/09 has it (computed by scripts/04)
    human_centroids = read_default(T_TS6)                                                    # scripts/04 lines 114
    mouse_centroids = read_default(T_TMS6)                                                   # 115
    c04 = analyse(human_centroids, mouse_centroids, 0.95, RANDOM_SEED)                       # 143-145, 164, 174
    hvm_ratio_as_scripts09 = (s04["procrustes"]["distance"]
                              / s04["permutation_test"]["null_distribution_summary"]["median"])   # scripts/09 603-606
    assert abs(hvm_ratio_as_scripts09 - float(c09.loc["Human vs Mouse", "obs_to_null_ratio"])) < 1e-15
    tests["c_scripts09"] = dict(
        label="Tabula Sapiens against Tabula Muris Senis on the same six types, as scripts/09 has it",
        deposited_script="scripts/09_negative_control_v2.py lines 583-609 read output/phase2/procrustes_results.json; "
                         "the computation is scripts/04_procrustes_analysis.py (checkpoint branch, tables as float64)",
        reference_X="Tabula Sapiens six-type table (float64)",
        target_Y_the_arm_permuted="Tabula Muris Senis six-type table (float64)",
        inputs=[table_info(T_TS6, "pandas default (float64)"), table_info(T_TMS6, "pandas default (float64)")],
        **summarise(c04, {"distance": s04["procrustes"]["distance"],
                          "distance_source": "output/phase2/procrustes_results.json, procrustes.distance",
                          "p": s04["permutation_test"]["p_value"],
                          "p_source": "output/phase2/procrustes_results.json, permutation_test.p_value (the 0.0035 "
                                      "the S4 Fig caption prints)",
                          "obs_null": hvm_ratio_as_scripts09,
                          "obs_null_source": "output/phase2/negative_control_v2/comparison_3way.csv, row 'Human vs "
                                             "Mouse' (distance / stored null median, scripts/09 lines 603-606)",
                          "stored_null_median": s04["permutation_test"]["null_distribution_summary"]["median"],
                          "stored_null_mean": s04["permutation_test"]["null_distribution_summary"]["mean"],
                          "gating_arrays": ["deposited run of scripts/04"],
                          "array_run_distance": {"deposited run of scripts/04": s04["procrustes"]["distance"]}},
                      [("deposited run of scripts/04", N_S04)], human_centroids, mouse_centroids))

    # ---- c. the same, as scripts/15 computes it (comparison B)
    c15 = analyse(tabula_h_centroids, tabula_m_centroids, 0.95, RANDOM_SEED)                 # scripts/15 185-187, 190, 193
    r9 = rv9["step4"]["same_types_cross_species_tabula"]
    dep_b = s15["comparison_b"]
    tests["c_scripts15"] = dict(
        label="Tabula Sapiens against Tabula Muris Senis on the same six types, as scripts/15 computes it",
        deposited_script="scripts/15_hca_centroid_comparison.py, comparison B",
        reference_X="Tabula Sapiens six-type centroids (float32)",
        target_Y_the_arm_permuted="Tabula Muris Senis six-type centroids (float32)",
        inputs=[table_info(T_TS6, "float32, frame built as compute_centroids builds it"),
                table_info(T_TMS6, "float32, frame built as compute_centroids builds it")],
        **summarise(c15, {"distance": r9["distance"],
                          "distance_source": "rv9_hca_mca_rebuild.json, step4.same_types_cross_species_tabula.distance "
                                             "(RV9's run of scripts/15 on this machine)",
                          "other_stored_distances": [
                              {"distance": dep_b["distance"],
                               "source": "output/validation/hca_centroid_comparison/hca_centroid_comparison.json, "
                                         "comparison_b.distance (the deposited run of scripts/15)"}],
                          "p": r9["p_value"],
                          "p_source": "rv9_hca_mca_rebuild.json, same block (0.0023; the deposited run stored the "
                                      "same p)",
                          "obs_null": r9["obs_null_ratio"],
                          "obs_null_source": "rv9_hca_mca_rebuild.json, same block, obs_null_ratio",
                          "gating_arrays": ["RV9 run of scripts/15", "deposited run of scripts/15"],
                          "array_run_distance": {"RV9 run of scripts/15": r9["distance"],
                                                 "deposited run of scripts/15": dep_b["distance"]}},
                      [("RV9 run of scripts/15", N_S15B_RV9), ("deposited run of scripts/15", N_S15B_DEP)],
                      tabula_h_centroids, tabula_m_centroids))
    tests["c_scripts15"]["deposited_run"] = {
        "distance": dep_b["distance"], "p": dep_b["p_value"], "obs_null": dep_b["obs_null_ratio"],
        "null_median": dep_b["null_median"],
        "count_at_or_below_observed": int(round(dep_b["p_value"] * (N_PERMUTATIONS + 1))) - 1}

    # ---- d. the S4 Fig control of scripts/09
    ts_centroids = read_default(T_TS6)                                                       # scripts/09 lines 432-434
    h2_table = read_float32(T_H2)
    h2_centroids = frame_as_compute_centroids(h2_table, h2_table.index)                      # line 500
    assert set(h2_centroids.columns) == set(ts_centroids.columns)                            # lines 476-489: nothing missing
    assert list(h2_centroids.columns) == list(ts_centroids.columns)
    d = analyse(ts_centroids, h2_centroids, 0.95, RANDOM_SEED)                               # 511-513, 522, 531
    tests["d_s4_control"] = dict(
        label="S4 Fig control: Tabula Sapiens against the second human atlas of scripts/09",
        deposited_script="scripts/09_negative_control_v2.py",
        reference_X="Tabula Sapiens six-type table (float64)",
        target_Y_the_arm_permuted="second human atlas, six types (float32 in memory)",
        inputs=[table_info(T_TS6, "pandas default (float64)"),
                table_info(T_H2, "float32, frame built as compute_centroids builds it")],
        **summarise(d, {"distance": s09["procrustes"]["distance"],
                        "distance_source": "output/phase2/negative_control_v2/negctrl_v2_results.json, procrustes.distance",
                        "p": s09["permutation_test"]["p_value"],
                        "p_source": "negctrl_v2_results.json, permutation_test.p_value (the 0.0088 the S4 Fig caption prints)",
                        "obs_null": float(c09.loc["Human vs Human v2 (adult-only)", "obs_to_null_ratio"]),
                        "obs_null_source": "comparison_3way.csv, row 'Human vs Human v2 (adult-only)' (scripts/09 lines 637-639)",
                        "stored_null_median": s09["permutation_test"]["null_distribution_summary"]["median"],
                        "stored_null_mean": s09["permutation_test"]["null_distribution_summary"]["mean"],
                        "gating_arrays": ["deposited run of scripts/09"],
                        "array_run_distance": {"deposited run of scripts/09": s09["procrustes"]["distance"]}},
                    [("deposited run of scripts/09", N_S09)], ts_centroids, h2_centroids))

    # ---- addition, no rule reads it: the two single-precision computations with the same values held as float64
    addition = {"what": "The two computations scripts/15 makes in single precision, repeated with the same centroid "
                        "values held as float64 (an exact widening of each float32 value) and the same functions. "
                        "An addition outside PLAN.md; no rule reads it.",
                "tests": {}}
    for key, (hf, mf, single) in {
            "b_within_human_control": (hca_centroids, tabula_h_centroids, b),
            "c_scripts15": (tabula_h_centroids, tabula_m_centroids, c15)}.items():
        h64 = frame_as_compute_centroids(hf, hf.index, dtype=np.float64)
        m64 = frame_as_compute_centroids(mf, mf.index, dtype=np.float64)
        assert np.array_equal(h64.values, hf.values.astype(np.float64))
        r = analyse(h64, m64, 0.95, RANDOM_SEED)
        non_id = r["d720"][1:]
        cnt = 1 + int(np.sum(non_id <= r["observed"] + TOL))
        addition["tests"][key] = {
            "pca_components": int(r["pca"].n_components_), "coordinates": layout(r["X"]),
            "procrustes_align_distance": float(r["result"].distance),
            "single_precision_distance": float(single["result"].distance),
            "double_minus_single": float(r["result"].distance) - float(single["result"].distance),
            "identity_relabeling_minus_observed": float(r["d720"][0]) - r["observed"],
            "at_or_below_the_observed_identity_included": cnt, "exact_p": cnt / 720,
            "exact_p_as_fraction": f"{cnt}/720",
            "gap_to_the_nearest_non_identity_relabeling": float(np.min(np.abs(non_id - r["observed"]))),
            "null_median_of_the_720": float(np.median(r["d720"])),
            "obs_null_against_the_exact_median": float(r["result"].distance) / float(np.median(r["d720"])),
            "obs_null_with_the_10,000_draws": float(r["result"].distance) / float(np.median(r["null_here"])),
            "script_p_with_the_10,000_draws": r["p_here"],
            "max_abs_difference_single_minus_double_over_the_720": float(np.max(np.abs(single["d720"] - r["d720"]))),
            "same_ordering_of_the_720_as_single_precision": bool(
                np.array_equal(np.argsort(single["d720"], kind="stable"), np.argsort(r["d720"], kind="stable"))),
        }

    # ---- second addition, no rule reads it: the same computations with the float32 frames taken straight from
    # pd.read_csv (Fortran-ordered) instead of built as compute_centroids builds them (C-ordered). Only the memory
    # layout of the input differs; it shows how far the last digits, and with them the counting of the identity
    # draws, depend on it.
    layout_addition = {
        "what": "Each computation that holds a float32 frame, repeated with that frame taken straight from "
                "pd.read_csv (Fortran-ordered) instead of built as compute_centroids builds it (C-ordered). The "
                "values are the same; only the memory layout differs. An addition outside PLAN.md; no rule reads it.",
        "tests": {}}
    straight = {
        "a_andrews": (andrews_table.loc[shared_types][shared_genes], mouse_cent, a),
        "b_within_human_control": (hca_table.loc[shared_all], ts6_table32.loc[shared_all], b),
        "c_scripts15": (ts6_table32.loc[shared_all], tms6_table32.loc[shared_all], c15),
        "d_s4_control": (ts_centroids, h2_table, d),
    }
    for key, (hf, mf, ref) in straight.items():
        r = analyse(hf, mf, 0.95, RANDOM_SEED)
        non_id = r["d720"][1:]
        cnt = 1 + int(np.sum(non_id <= r["observed"] + TOL))
        n_leq = int(round(r["p_here"] * (N_PERMUTATIONS + 1))) - 1
        below = int(np.sum(r["d720"][DRAW_IDX][DRAW_IDX != 0] < r["observed"] - TOL))
        layout_addition["tests"][key] = {
            "frames": {"reference_X": layout(hf.values), "target_Y": layout(mf.values)},
            "procrustes_align_distance": float(r["result"].distance),
            "difference_from_the_computation_of_record": float(r["result"].distance) - float(ref["result"].distance),
            "identity_relabeling_minus_observed": float(r["d720"][0]) - r["observed"],
            "script_count_at_or_below_observed": n_leq, "script_p": r["p_here"],
            "identity_draws_counted": n_leq - below,
            "computation_of_record_script_count": int(round(ref["p_here"] * (N_PERMUTATIONS + 1))) - 1,
            "at_or_below_the_observed_identity_included": cnt, "exact_p_as_fraction": f"{cnt}/720",
        }

    # ---- reading rules
    def branch_obs_null(t):
        rr = t["reading_rule_obs_null"]
        if not rr["the_two_readings_of_the_rule_agree"]:
            return "TWO ANSWERS: 'changes in the second decimal' reads differently by rounding and by digit"
        if rr["second_decimal_changes_when_rounded_to_two_decimals"]:
            return "the exact null median changes obs/null in the second decimal: the manuscript gives the exact value and says so"
        return "obs/null is kept as the deposited scripts define it (the exact null median does not change its second decimal)"

    verdicts = {}
    for key, t in tests.items():
        v = {"gate_passed": t["gate"]["passed"]}
        if not t["gate"]["passed"]:
            v["stopped"] = ("gate not met; PLAN.md: 'If not, stop that test.' The numbers are kept; no branch of a "
                            "reading rule is named for this computation.")
            v["computed_exact_p"] = t["exact"]["exact_p_as_fraction"]
        else:
            v["exact_p"] = t["exact"]["exact_p"]
            v["exact_p_as_fraction"] = t["exact"]["exact_p_as_fraction"]
            v["rule_exact_p_and_obs_null"] = "the manuscript reports the exact p; " + branch_obs_null(t)
            below = t["exact"]["exact_p"] < ALPHA
            if key == "a_andrews":
                v["rule_andrews"] = ("exact p below 0.05: 'significant before correction only' stays" if below else
                                     "exact p not below 0.05: Andrews is described as not significant, in Results 3, "
                                     "in Fig 3 and in its legend")
            else:
                v["rule_clears_its_null"] = ("exact p below 0.05: said to clear its null, and the exact p is given"
                                             if below else "exact p not below 0.05: not said to clear its null; the "
                                                           "exact p is given")
        verdicts[key] = v

    out = {
        "test": "RV19",
        "title": "Exact permutation p for the tests on six landmarks",
        "script": "analysis/redteam/revision/rv19_exact_p_six_landmarks.py",
        "date": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "environment": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__,
                        "scipy": scipy.__version__, "scikit_learn": sklearn.__version__,
                        "blas_lapack": "Accelerate (numpy.show_config)", "machine": platform.machine()},
        "deposited_module": {"path": "src/cellwarp/procrustes.py",
                             "sha256": sha256_file(ROOT / "src/cellwarp/procrustes.py"),
                             "imported_unchanged": ["pca_reduce_centroids", "procrustes_align", "permutation_test",
                                                    "_procrustes_distance"]},
        "deposited_scripts_sha256": {p: sha256_file(ROOT / p) for p in [
            "scripts/31_andrews_replication.py", "scripts/15_hca_centroid_comparison.py",
            "scripts/04_procrustes_analysis.py", "scripts/09_negative_control_v2.py"]},
        "gene_columns": {"n": len(genes), "sorted": True, "identical_in_all_six_tables": True},
        "the_scripts_draws": {
            "generator": "numpy.random.RandomState(42).permutation(6), 10,000 times; the same sequence in all four "
                         "scripts (same function, same seed, same n)",
            "can_return_the_identity": True,
            "identity_draws": int(len(IDENTITY_DRAWS)),
            "positions_of_the_identity_draws": [int(i) for i in IDENTITY_DRAWS],
            "distinct_relabelings_drawn": int(np.sum(TIMES_DRAWN > 0)),
            "times_a_relabeling_is_drawn_min_median_max": [int(TIMES_DRAWN.min()), float(np.median(TIMES_DRAWN)),
                                                           int(TIMES_DRAWN.max())],
        },
        "tolerance": TOL,
        "tests": tests,
        "addition_no_rule_reads_it": addition,
        "addition_memory_layout_no_rule_reads_it": layout_addition,
        "verdicts": verdicts,
        "runtime_seconds": round(time.time() - t0, 1),
    }
    with open(JSON_PATH, "w") as f:
        json.dump(out, f, indent=1)
        f.write("\n")

    # ---- console summary
    print(f"identity draws among the 10,000: {len(IDENTITY_DRAWS)}")
    for key, t in tests.items():
        g, e, s = t["gate"], t["exact"], t["how_the_stored_p_counted_the_identity_draws"]
        print(f"\n{key}: k={t['pca']['n_components']} {t['pca']['coordinates']['dtype']}")
        print(f"  gate: cond1 |identity - stored| = {g['condition_1_abs_difference']:.3e} -> {g['condition_1_passed']}; "
              f"cond2 -> {g['condition_2_passed']}; passed = {g['passed']}")
        for arr in g["condition_2_stored_arrays_of_draws"]:
            if arr["exists"]:
                print(f"    stored draws ({arr['run']}): max diff to nearest of 720 = "
                      f"{arr['max_abs_difference_to_the_nearest_of_the_720']:.3e}; identity draws - observed = "
                      f"{arr[chr(105) + 'dentity_draws_minus_this_array' + chr(39) + 's_own_run_observed_distance']}")
            else:
                print(f"    stored draws ({arr['run']}): file not on disk")
        print(f"  exact: {e['exact_p_as_fraction']} = {e['exact_p']:.6f}; gap to nearest non-identity = "
              f"{e['gap_to_the_nearest_non_identity_relabeling']:.4f}; median720 = {e['null_median_of_the_720']:.6f}; "
              f"obs/null exact = {e['obs_null_against_the_exact_median']:.6f}; stored obs/null = "
              f"{t['as_the_script_defines_it']['obs_null_stored']:.6f}")
        print(f"  stored p = {s['stored_p']:.6f} (count {s['stored_count_at_or_below_observed']} = "
              f"{s['draws_of_a_relabeling_strictly_below_the_observed']} draws below + "
              f"{s['identity_draws_counted_in_the_stored_p']} of {s['identity_draws_in_the_sequence']} identity draws); "
              f"regenerated here count {s['regenerated_here']['count_at_or_below_observed']}")
        print(f"  verdict: {json.dumps(verdicts[key])}")
    for key, t in addition["tests"].items():
        print(f"\naddition (float64) {key}: {t['exact_p_as_fraction']}; identity - observed = "
              f"{t['identity_relabeling_minus_observed']:.3e}; obs/null exact = {t['obs_null_against_the_exact_median']:.6f}")
    for key, t in layout_addition["tests"].items():
        print(f"addition (layout) {key}: distance differs by {t['difference_from_the_computation_of_record']:.3e}; "
              f"script count {t['script_count_at_or_below_observed']} (of record "
              f"{t['computation_of_record_script_count']}), identity draws counted {t['identity_draws_counted']}; "
              f"exact {t['exact_p_as_fraction']}")
    print(f"\nwrote {rel(JSON_PATH)} in {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
