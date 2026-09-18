"""Gate 2, data preparation: re-run both faithfulness gates on the Gate 1 cells before reuse.

Gate 2 reuses, without refetching, the primary's rebuilt cells from Gate 1:
  human  data/redteam_gate1/ts_primary_cells.h5ad       (../gate1/prep1d_primary_cells.py)
  mouse  data/redteam_gate1/tms/tms_primary_cells.h5ad  (../gate1/followup/prepV2_tms_cells.py)
Both files are gitignored. This recomputes the 35 centroids from each file with the repo's
compute_centroids and compares them with the deposited
output/phase2/scaled_35types/centroids_{human,mouse}_35.csv, the same comparison as each prep
script's stage E. It reads the saved h5ad files and rewrites nothing. Gate 1 recorded max |Δ|
2.38e-7 (human) and 2.37e-7 (mouse) against a tolerance of 1e-5. The SHA-256 of each file is
recorded, so later tests can assert they read the same bytes.

Usage (repo root):  python analysis/redteam/gate2/prep0_regate_cells.py
"""
import contextlib, hashlib, io, json, sys, time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, "src")
import anndata as ad  # noqa: E402
from cellwarp.procrustes import compute_centroids  # noqa: E402

HERE = Path(__file__).resolve().parent
GATE_TOL = 1e-5
CELLS = {
    "human": (Path("data/redteam_gate1/ts_primary_cells.h5ad"),
              Path("output/phase2/scaled_35types/centroids_human_35.csv"),
              HERE.parent / "gate1" / "prep1d_primary_cells.json"),
    "mouse": (Path("data/redteam_gate1/tms/tms_primary_cells.h5ad"),
              Path("output/phase2/scaled_35types/centroids_mouse_35.csv"),
              HERE.parent / "gate1" / "followup" / "prepV2_tms_cells.json"),
}


def sha256(path, block=1 << 24):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(block):
            h.update(chunk)
    return h.hexdigest()


def main():
    out = {}
    for species, (cells, dep_path, g1_json) in CELLS.items():
        t0 = time.time()
        adata = ad.read_h5ad(cells)
        with contextlib.redirect_stdout(io.StringIO()):
            cent = compute_centroids(adata)
        dep = pd.read_csv(dep_path, index_col=0)
        assert list(cent.index) == list(dep.index) and list(cent.columns) == list(dep.columns)
        diff = np.abs(cent.values - dep.values)
        g1 = json.load(open(g1_json))["faithfulness_gate"]["max_abs_diff"]
        out[species] = {
            "cells_file": str(cells), "sha256": sha256(cells), "bytes": cells.stat().st_size,
            "deposited_centroids": str(dep_path),
            "n_cells": int(adata.n_obs), "n_genes": int(adata.n_vars), "n_types": int(len(dep)),
            "n_donors": int(adata.obs["donor_id"].nunique()),
            "max_abs_diff": float(diff.max()),
            "per_type_max_abs_diff": {t: float(d) for t, d in zip(dep.index, diff.max(1))},
            "gate1_recorded_max_abs_diff": g1, "tolerance": GATE_TOL,
            "passed": bool(diff.max() <= GATE_TOL), "seconds": round(time.time() - t0, 1)}
        print(f"{species}: {adata.n_obs:,} cells x {adata.n_vars:,} genes, {len(dep)} types, "
              f"max |d| = {diff.max():.3e} (Gate 1: {g1:.3e}), passed = {diff.max() <= GATE_TOL}", flush=True)
    json.dump(out, open(HERE / "prep0_regate_cells.json", "w"), indent=2)
    assert all(v["passed"] for v in out.values())


if __name__ == "__main__":
    main()
