#!/usr/bin/env python
"""rv20_layer1_exclusion_p.py: RV20. The permutation p-values of T82 and T83, stored.

Paper PONE-D-26-42571, revision. Rule: analysis/redteam/revision/PLAN.md, "Brief 8, amendment 2 (2026-11-21): RV20,
storing the p-values of T82 and T83" (commit ef58ca8, committed alone before this script existed).

T82 and T83 are Layer 1 after excluding ribosomal-protein genes, and after excluding ribosomal plus housekeeping
genes (S7 Table). The submitted texts print "p < 10^-4" for each. The script of the submitted run,
analysis/sensitivity_analyses/layer1_exclusion.py, computes the permutation p and discards it
(line 55: `_, null = permutation_test(Hp, Mp, n_permutations=NPERM, seed=SEED)`).

What this script does
---------------------
It repeats the two tests through the code path of that script and stores, for each: the observed distance, the null
median, obs/null, the number of permutations at or below the observed distance, and the p-value.

The code path is MIRRORED, not imported. layer1_exclusion.py has no function that can be imported without running
it: it is a flat script, and importing it runs all three variants and rewrites four tracked files
(layer1_exclusion_results.json and three ranking tables). Ground rule 2 forbids that. So:

  - the two functions that script takes from the package are imported here unchanged:
    cellwarp.procrustes.procrustes_align and cellwarp.procrustes.permutation_test;
  - the statements of the script around them (inputs, gene lists, the PCA call, the permutation call) are repeated
    below, and the script checks that each of them occurs verbatim in layer1_exclusion.py as it stands;
  - every number the submitted run did store for the two variants (genes excluded and kept, components, cumulative
    variance, distance, scaling, null median, obs/null, the ranking correlation, the two ends of the ranking, and
    the full per-type ranking tables) is compared with what the mirrored path returns.

Only the two variants RV20 names are run. The third variant of that script ("full_sanity", no gene excluded) is not.
Nothing is written but rv20_layer1_exclusion_p.json beside this file.

Gate (PLAN): obs/null equals the values of S7 Table (0.501 and 0.479) to three decimals.
Rule (PLAN): each row takes the stored p; if a stored p is above 1.0e-4 the revised texts replace "p < 10^-4".

Run:  .venv/bin/python -I -B analysis/redteam/revision/rv20_layer1_exclusion_p.py
"""
from __future__ import annotations

import ast
import collections
import contextlib
import csv
import datetime
import hashlib
import io
import json
import re
import sys
import warnings
from fractions import Fraction
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
import sklearn
from scipy.stats import spearmanr
from sklearn.decomposition import PCA

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "src"))
from cellwarp.procrustes import _procrustes_distance, permutation_test, procrustes_align  # noqa: E402

OUT_JSON = HERE / "rv20_layer1_exclusion_p.json"
ORIGINAL = "analysis/sensitivity_analyses/layer1_exclusion.py"
STORED = "analysis/sensitivity_analyses/layer1_exclusion_results.json"
S7 = "docs/supplementary_materials/table_S7_layer1_housekeeping_exclusion.csv"

# ---- constants of the submitted run (layer1_exclusion.py lines 19 and 20) ----
SEED, NPERM = 42, 10000
RIBO_RE = re.compile(r"^(RPL|RPS|Rpl|Rps)\d")

# the two tests of RV20: inventory row, variant name in the submitted run, S7 Table value as the PLAN gives it
TESTS = [("T82", "ribosomal_only", "0.501"), ("T83", "ribosomal_plus_housekeeping", "0.479")]

INPUTS = {
    "human centroids": "output/phase2/scaled_35types/centroids_human_35.csv",
    "mouse centroids": "output/phase2/scaled_35types/centroids_mouse_35.csv",
    "cell-type order": "output/phase2/scaled_35types/pca_centroids_35.npz",
    "ortholog table (gene names)": "data/phase1/orthologs_human_mouse.csv",
    "housekeeping list (parsed from the script that holds it)": "scripts/12_housekeeping_ratio.py",
    "full-space ranking": "output/phase2/scaled_35types/residuals_ranked.csv",
}

# statements of layer1_exclusion.py that this script repeats; each must occur verbatim in that file
MIRRORED = [
    'SEED, NPERM = 42, 10000',
    'RIBO_RE = re.compile(r"^(RPL|RPS|Rpl|Rps)\\d")',
    'hk_src = (REPO / "scripts/12_housekeeping_ratio.py").read_text()',
    'm = re.search(r"HOUNKPE_HK_GENES\\s*=\\s*(\\{.*?\\})", hk_src, re.S)',
    'HK_SYMBOLS = ast.literal_eval(m.group(1))',
    'hc = pd.read_csv(REPO/"output/phase2/scaled_35types/centroids_human_35.csv", index_col=0)',
    'mc = pd.read_csv(REPO/"output/phase2/scaled_35types/centroids_mouse_35.csv", index_col=0)',
    'saved = np.load(REPO/"output/phase2/scaled_35types/pca_centroids_35.npz", allow_pickle=True)',
    'cell_types = [str(c) for c in saved["cell_types"]]',
    'hc = hc.loc[cell_types]; mc = mc.loc[cell_types]',
    'genes = [c for c in hc.columns if c.startswith("ENSG")]',
    'orth = pd.read_csv(REPO/"data/phase1/orthologs_human_mouse.csv")',
    'ribo_mask = orth["human_gene_name"].astype(str).str.match(RIBO_RE) | orth["mouse_gene_name"].astype(str).str.match(RIBO_RE)',
    'ribo_ens = set(orth.loc[ribo_mask, "human_ensembl_id"])',
    'sym2ens = dict(zip(orth["human_gene_name"], orth["human_ensembl_id"]))',
    'hk_ens = set(sym2ens[s] for s in HK_SYMBOLS if s in sym2ens)',
    'full_rank = pd.read_csv(REPO/"output/phase2/scaled_35types/residuals_ranked.csv").set_index("cell_type")["residual_magnitude"]',
    'kept = [g for g in genes if g not in excluded]',
    'H = hc[kept].values; M = mc[kept].values',
    'combined = np.vstack([H, M])',
    'pca = PCA(n_components=0.95, svd_solver="full", random_state=SEED)',
    'Z = pca.fit_transform(combined)',
    'Hp, Mp = Z[:n], Z[n:]',
    'res = procrustes_align(Hp, Mp)',
    '_, null = permutation_test(Hp, Mp, n_permutations=NPERM, seed=SEED)',
    'obs_null = float(res.distance / np.median(null))',
    'resid = np.linalg.norm(res.centered_reference - res.aligned_target, axis=1)',
    'rho, p = spearmanr(rank_s.loc[common].values, full_rank.loc[common].values)',
    '("ribosomal_only", ribo_ens),',
    '("ribosomal_plus_housekeeping", ribo_ens | hk_ens),',
]

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append({"check": name, "ok": bool(ok), "detail": str(detail)})
    if not ok:
        print(f"CHECK FAILED: {name}: {detail}", file=sys.stderr)
    return bool(ok)


def sha256(rel):
    return hashlib.sha256((REPO / rel).read_bytes()).hexdigest()


def main():
    # ------------------------------------------------------------------------------------------------------
    # inputs on disk? (PLAN: "if the inputs are not on disk, stop RV20 and report")
    # ------------------------------------------------------------------------------------------------------
    missing = [rel for rel in list(INPUTS.values()) + [ORIGINAL, STORED, S7] if not (REPO / rel).is_file()]
    if missing:
        doc = {"what": "RV20 stopped: inputs not on disk", "missing": missing, "gate": {"passed": False}}
        OUT_JSON.write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8")
        print("RV20 STOPPED: inputs not on disk:", missing)
        return 3
    files = {rel: sha256(rel) for rel in list(INPUTS.values()) + [ORIGINAL, STORED, S7, "src/cellwarp/procrustes.py"]}

    # ------------------------------------------------------------------------------------------------------
    # the mirrored statements occur verbatim in the script of the submitted run
    # ------------------------------------------------------------------------------------------------------
    original_src = (REPO / ORIGINAL).read_text(encoding="utf-8")
    original_lines = [ln.strip() for ln in original_src.split("\n")]
    mirrored = {}
    for stmt in MIRRORED:
        found = [i + 1 for i, ln in enumerate(original_lines) if ln == stmt or ln.startswith(stmt)]
        mirrored[stmt] = found
        check(f"mirrored statement occurs in {ORIGINAL}: {stmt[:70]}", len(found) == 1, f"lines {found}")
    check("line 55 of the submitted script discards the p",
          original_lines[54] == "_, null = permutation_test(Hp, Mp, n_permutations=NPERM, seed=SEED)", original_lines[54])

    # ------------------------------------------------------------------------------------------------------
    # the code path of layer1_exclusion.py, lines 22 to 44, repeated
    # ------------------------------------------------------------------------------------------------------
    hk_src = (REPO / "scripts/12_housekeeping_ratio.py").read_text()
    m = re.search(r"HOUNKPE_HK_GENES\s*=\s*(\{.*?\})", hk_src, re.S)
    HK_SYMBOLS = ast.literal_eval(m.group(1))

    hc = pd.read_csv(REPO / "output/phase2/scaled_35types/centroids_human_35.csv", index_col=0)
    mc = pd.read_csv(REPO / "output/phase2/scaled_35types/centroids_mouse_35.csv", index_col=0)
    saved = np.load(REPO / "output/phase2/scaled_35types/pca_centroids_35.npz", allow_pickle=True)
    cell_types = [str(c) for c in saved["cell_types"]]
    hc = hc.loc[cell_types]; mc = mc.loc[cell_types]
    genes = [c for c in hc.columns if c.startswith("ENSG")]

    orth = pd.read_csv(REPO / "data/phase1/orthologs_human_mouse.csv")
    ribo_mask = orth["human_gene_name"].astype(str).str.match(RIBO_RE) | orth["mouse_gene_name"].astype(str).str.match(RIBO_RE)
    ribo_ens = set(orth.loc[ribo_mask, "human_ensembl_id"])
    sym2ens = dict(zip(orth["human_gene_name"], orth["human_ensembl_id"]))
    hk_ens = set(sym2ens[s] for s in HK_SYMBOLS if s in sym2ens)

    full_rank = pd.read_csv(REPO / "output/phase2/scaled_35types/residuals_ranked.csv").set_index("cell_type")["residual_magnitude"]

    variants = {"ribosomal_only": ribo_ens, "ribosomal_plus_housekeeping": ribo_ens | hk_ens}
    print(f"cell types {len(cell_types)} | genes {len(genes)} | housekeeping symbols {len(HK_SYMBOLS)} | "
          f"ribosomal in space {len(ribo_ens & set(genes))} | housekeeping in space {len(hk_ens & set(genes))}")

    stored_doc = json.loads((REPO / STORED).read_text())
    check("the stored run used seed 42 and 10,000 permutations",
          stored_doc["seed"] == SEED and stored_doc["n_permutations"] == NPERM, f"{stored_doc['seed']}, {stored_doc['n_permutations']}")
    stored = {v["variant"]: v for v in stored_doc["variants"]}
    with open(REPO / S7, newline="", encoding="utf-8") as fh:
        s7 = {r["variant"]: r for r in csv.DictReader(fh)}

    tests = {}
    gate_all = True
    for row, name, plan_value in TESTS:
        excluded = variants[name]
        # ---- layer1_exclusion.py, run_variant, lines 47 to 61, repeated; the p is kept ----
        kept = [g for g in genes if g not in excluded]
        H = hc[kept].values; M = mc[kept].values
        combined = np.vstack([H, M])
        pca = PCA(n_components=0.95, svd_solver="full", random_state=SEED)
        Z = pca.fit_transform(combined)
        n = len(cell_types)
        Hp, Mp = Z[:n], Z[n:]
        buf = io.StringIO()
        # the two functions print their own report, and numpy raises floating-point warnings inside det on this
        # machine; both are kept and stored below instead of being left on the screen
        with contextlib.redirect_stdout(buf), warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            res = procrustes_align(Hp, Mp)
            p_value, null = permutation_test(Hp, Mp, n_permutations=NPERM, seed=SEED)
            observed_inside = float(_procrustes_distance(Hp, Mp))      # the 'observed' permutation_test compares with
        warned = collections.Counter(f"{w.category.__name__}: {w.message} ({Path(w.filename).name}:{w.lineno})" for w in caught)
        k_dim = Hp.shape[1]
        finite = bool(np.all(np.isfinite(null)) and np.isfinite(res.distance) and np.isfinite(res.scaling))
        orthogonal = bool(np.allclose(res.rotation @ res.rotation.T, np.eye(k_dim), atol=1e-9))
        check(f"{row}: the observed distance, the scaling and all {NPERM} permuted distances are finite", finite)
        check(f"{row}: the fitted rotation is orthogonal (R R^T = I within 1e-9)", orthogonal)
        obs_null = float(res.distance / np.median(null))
        resid = np.linalg.norm(res.centered_reference - res.aligned_target, axis=1)
        rank_s = pd.Series(resid, index=cell_types)
        common = [c for c in cell_types if c in full_rank.index]
        rho, rho_p = spearmanr(rank_s.loc[common].values, full_rank.loc[common].values)
        ranking = rank_s.sort_values(ascending=False)
        # ---- end of the repeated statements ----

        printed = [ln.strip() for ln in buf.getvalue().split("\n") if ln.strip()]
        # the count, three ways: as permutation_test printed it; from its p; counted again from its null
        line = [ln for ln in printed if ln.startswith("Permuted distances")]
        mcount = re.search(r":\s*(\d+)\s*/\s*([\d,]+)\s*$", line[0]) if len(line) == 1 else None
        count_printed = int(mcount.group(1)) if mcount else None
        count_from_p = Fraction(p_value).limit_denominator(10 ** 9) * (NPERM + 1) - 1
        count_again = int(np.sum(null <= observed_inside))
        count_vs_align = int(np.sum(null <= float(res.distance)))      # against the distance procrustes_align returns
        check(f"{row}: the three counts agree", count_printed == count_again == int(count_from_p) and count_from_p.denominator == 1,
              f"printed {count_printed}, from p {count_from_p}, counted {count_again}")
        check(f"{row}: the count is the same against the distance procrustes_align returns", count_vs_align == count_again,
              f"{count_vs_align} vs {count_again}; the two distances differ by {abs(observed_inside - float(res.distance)):.3e}")
        check(f"{row}: p = (count + 1) / (permutations + 1)", p_value == (count_again + 1) / (NPERM + 1), repr(p_value))
        check(f"{row}: {NPERM} permuted distances returned", null.shape == (NPERM,), str(null.shape))

        # ---- against what the submitted run stored ----
        st = stored[name]
        diffs = {
            "n_excluded": [len(set(excluded) & set(genes)), st["n_excluded"]],
            "n_kept": [len(kept), st["n_kept"]],
            "pca_components": [int(pca.n_components_), st["pca_components"]],
            "pca_cumvar": [float(pca.explained_variance_ratio_.sum()), st["pca_cumvar"]],
            "procrustes_distance": [float(res.distance), st["procrustes_distance"]],
            "scaling_s": [float(res.scaling), st["scaling_s"]],
            "null_median": [float(np.median(null)), st["null_median"]],
            "obs_null_ratio": [obs_null, st["obs_null_ratio"]],
            "ranking_rho_vs_fullspace": [float(rho), st["ranking_rho_vs_fullspace"]],
            "ranking_rho_p": [float(rho_p), st["ranking_rho_p"]],
        }
        cmp_ = {}
        for k, (here, there) in diffs.items():
            exact = here == there
            rel = 0.0 if exact else abs(here - there) / max(abs(there), 1e-300)
            cmp_[k] = {"here": here, "stored_by_the_submitted_run": there, "identical": exact, "relative_difference": rel}
            check(f"{row}: {k} equals the stored value", exact or rel < 1e-9, f"{here!r} vs {there!r}")
        top5_flex, top5_rigid = list(ranking.index[:5]), list(ranking.index[-5:][::-1])
        check(f"{row}: the five largest and five smallest residuals are the stored ones, in order",
              top5_flex == st["top5_flexible"] and top5_rigid == st["top5_rigid"])
        rk_file = f"analysis/sensitivity_analyses/layer1_exclusion_ranking_{name}.csv"
        files[rk_file] = sha256(rk_file)
        rk = pd.read_csv(REPO / rk_file)
        same_order = list(rk["cell_type"]) == list(ranking.index)
        max_rk = float(np.max(np.abs(rk["residual_magnitude"].values - ranking.values))) if same_order else float("nan")
        check(f"{row}: the per-type ranking table of the submitted run is reproduced (order and magnitudes)",
              same_order and max_rk < 1e-9, f"same order {same_order}; largest absolute difference {max_rk:.3e}")
        all_identical = all(v["identical"] for v in cmp_.values())
        max_rel = max(v["relative_difference"] for v in cmp_.values())

        # ---- gate ----
        s7_value = float(s7[name]["obs_null_ratio"])
        three = f"{obs_null:.3f}"
        gate = (three == plan_value) and (three == f"{s7_value:.3f}")
        gate_all = gate_all and gate
        check(f"{row}: gate, obs/null to three decimals equals S7 Table", gate, f"{three} vs PLAN {plan_value}, S7 {s7_value}")

        floor = Fraction(1, NPERM + 1)
        pf = Fraction(count_again + 1, NPERM + 1)
        tests[row] = {
            "row": row,
            "variant": name,
            "test": {"T82": "Layer 1 after excluding ribosomal-protein genes",
                     "T83": "Layer 1 after excluding ribosomal-protein and housekeeping genes"}[row],
            "genes_excluded": len(set(excluded) & set(genes)),
            "genes_kept": len(kept),
            "n_types": n,
            "pca_components": int(pca.n_components_),
            "pca_cumulative_variance": float(pca.explained_variance_ratio_.sum()),
            "observed_distance": float(res.distance),
            "null_median": float(np.median(null)),
            "obs_null": obs_null,
            "permutations": NPERM,
            "permutations_at_or_below_the_observed_distance": count_again,
            "p_value": float(p_value),
            "p_value_as_a_fraction": f"{pf.numerator}/{pf.denominator}",
            "p_value_is_the_floor_of_the_permutations": pf == floor,
            "p_value_above_1.0e-4": bool(pf > Fraction(1, 10000)),
            "null_minimum": float(np.min(null)),
            "null_minimum_over_observed": float(np.min(null) / res.distance),
            "null_maximum": float(np.max(null)),
            "observed_distance_inside_permutation_test": observed_inside,
            "count_as_permutation_test_printed_it": count_printed,
            "printed_by_the_two_functions": printed,
            "warnings_raised_inside_the_two_functions": {
                "counts": dict(warned),
                "all_values_finite": finite,
                "rotation_orthogonal": orthogonal,
                "det_calls_inside_the_block": 2 + (NPERM + 1) + 1,
                "note": ("numpy's det raises these floating-point warnings on every call in this environment (numpy built "
                         "on Apple Accelerate): two calls in procrustes_align, one per permutation and one for the observed "
                         "distance in permutation_test, and one more for this script's own copy of the observed distance. "
                         "The values it returns are finite; see IMPLEMENTATION_NOTES_brief8_ruling.md."),
            },
            "ranking_rho_vs_fullspace": float(rho),
            "gate": {"S7_Table_value": s7_value, "PLAN_value": plan_value, "obs_null_to_three_decimals": three, "passed": gate},
            "against_the_submitted_run": {"every_stored_number_identical": all_identical,
                                          "stored_numbers_identical": sum(1 for v in cmp_.values() if v["identical"]),
                                          "stored_numbers_compared": len(cmp_),
                                          "largest_relative_difference": max_rel, "values": cmp_,
                                          "top5_flexible_identical": top5_flex == st["top5_flexible"],
                                          "top5_rigid_identical": top5_rigid == st["top5_rigid"],
                                          "ranking_table": {"file": rk_file, "same_order": same_order,
                                                            "largest_absolute_difference": max_rk}},
        }
        print(f"{row} {name}: observed {res.distance:.6f} | null median {np.median(null):.6f} | obs/null {obs_null:.6f} "
              f"| at or below observed {count_again} of {NPERM} | p {p_value:.6g} ({pf.numerator}/{pf.denominator}) "
              f"| gate {'passed' if gate else 'FAILED'} | the submitted run's 10 stored numbers: "
              f"{sum(1 for v in cmp_.values() if v['identical'])} identical, largest relative difference {max_rel:.1e}")

    bad = [c for c in CHECKS if not c["ok"]]
    doc = {
        "what": ("RV20: the permutation p-values of T82 and T83 (Layer 1 after gene exclusion, S7 Table), which the "
                 "submitted run computed and did not store. Two submitted tests repeated; nothing else."),
        "plan": "analysis/redteam/revision/PLAN.md, 'Brief 8, amendment 2 (2026-11-21): RV20' (commit ef58ca8)",
        "script": "analysis/redteam/revision/rv20_layer1_exclusion_p.py",
        "date": datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z"),
        "environment": {"python": sys.version.split()[0], "numpy": np.__version__, "scipy": scipy.__version__,
                        "scikit-learn": sklearn.__version__, "pandas": pd.__version__},
        "seed": SEED,
        "n_permutations": NPERM,
        "code_path": {
            "how": "mirrored",
            "why": ("analysis/sensitivity_analyses/layer1_exclusion.py is a flat script: importing it runs its three variants "
                    "and rewrites four tracked files, and its run_variant() discards the p. Its statements are repeated in "
                    "this script; the two package functions it calls are imported unchanged."),
            "script_of_the_submitted_run": ORIGINAL,
            "functions_imported_unchanged": ["cellwarp.procrustes.procrustes_align", "cellwarp.procrustes.permutation_test"],
            "statements_repeated_and_the_line_of_the_submitted_script_where_each_occurs": mirrored,
            "p_value_definition": "(permutations at or below the observed distance + 1) / (permutations + 1), as permutation_test returns it",
            "variants_run": [name for _, name, _ in TESTS],
            "variant_of_the_submitted_script_not_run": "full_sanity (no gene excluded): not one of the two tests RV20 names",
        },
        "inputs": INPUTS,
        "tests": tests,
        "gate": {"rule": "obs/null equals the values of S7 Table (0.501 and 0.479) to three decimals",
                 "passed": bool(gate_all)},
        "rule": {"text": ("Each row takes the stored p. If a stored p is above 1.0e-4, the revised texts replace "
                          "'p < 10^-4' for that test by the stored value."),
                 "rows_with_a_stored_p_above_1.0e-4": [r for r, t in tests.items() if t["p_value_above_1.0e-4"]]},
        "checks": CHECKS,
        "checks_failed": len(bad),
        "files_read_sha256": files,
    }
    OUT_JSON.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"gate {'passed' if gate_all else 'FAILED'} | checks {len(CHECKS)}, failed {len(bad)} | wrote {OUT_JSON.relative_to(REPO)}")
    if not gate_all:
        print("STOP POINT 4: the RV20 gate failed; the two rows keep the printed bound")
        return 3
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
