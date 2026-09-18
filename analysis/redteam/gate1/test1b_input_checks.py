"""Gate 1, test 1b: the three input checks the plan requires before 1b's output is trusted.

  1. whether the mouse centroid columns are ENSMUSG or ENSG, and the shared gene count
  2. that the primary's 35 row labels match output/phase2/scaled_35types/residuals_ranked.csv
  3. the matched type counts against each replication arm (expected 15 / 16 / 15)

Run for both the file pair the pre-registered script named and the 35-type pair it was
corrected to (IMPLEMENTATION_NOTES.md, fact 1). Writes test1b_input_checks.json next to itself.

Usage (repo root):  python analysis/redteam/gate1/test1b_input_checks.py
"""
import json
from pathlib import Path

import pandas as pd

PAIRS = {"pre-registered (verbatim)": ("output/phase2/centroids_human.csv", "output/phase2/centroids_mouse.csv"),
         "corrected (35-type)": ("output/phase2/scaled_35types/centroids_human_35.csv",
                                 "output/phase2/scaled_35types/centroids_mouse_35.csv")}
ARMS = {"Sun2023": ("data/centroids/sun2023_15type_centroids.csv", 15),
        "PanSci": ("data/centroids/pansci_16type_centroids.csv", 16),
        "CellHint": ("output/validation/cellhint_replication/centroids_cellhint.csv", 15)}


def main():
    dep = pd.read_csv("output/phase2/scaled_35types/residuals_ranked.csv")
    out = {}
    for label, (hp, mp) in PAIRS.items():
        H, M = pd.read_csv(hp, index_col=0), pd.read_csv(mp, index_col=0)
        prefixes = sorted({c[:7] for c in M.columns})
        genes = H.columns.intersection(M.columns)
        arms = {}
        for name, (path, expected) in ARMS.items():
            R = pd.read_csv(path, index_col=0)
            n = sum(t in H.index for t in R.index)
            arms[name] = {"arm_rows": int(len(R)), "matched_n": int(n), "expected": expected, "ok": n == expected}
        out[label] = {
            "files": [hp, mp], "shape_human": list(H.shape), "shape_mouse": list(M.shape),
            "check1_mouse_column_id_prefixes": prefixes,
            "check1_mouse_columns_are": "ENSMUSG" if prefixes == ["ENSMUSG"] else ("ENSG" if all(p.startswith("ENSG") for p in prefixes) else "mixed"),
            "check1_shared_genes": int(len(genes)),
            "check2_row_labels_match_residuals_ranked": sorted(H.index) == sorted(dep["cell_type"]),
            "check2_n_rows": int(len(H)),
            "check3_matched_type_counts": arms,
            "all_checks_pass": (sorted(H.index) == sorted(dep["cell_type"])) and all(a["ok"] for a in arms.values()),
        }
    print(json.dumps(out, indent=2))
    with open(Path(__file__).resolve().parent / "test1b_input_checks.json", "w") as f:
        json.dump(out, f, indent=2)


if __name__ == "__main__":
    main()
