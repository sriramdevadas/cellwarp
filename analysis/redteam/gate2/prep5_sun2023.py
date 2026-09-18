"""Gate 2, G3 same-species half, data preparation: rebuild the Sun2023 arm (TMS vs Sun2023).

Reproduces scripts/17_sun2023_expanded.py up to the centroids it writes to
data/centroids/sun2023_15type_centroids.csv. Its functions and constants are imported from the
script: load_tissue, qc_filter, annotate_cells, TISSUES, MIN_CELLS, ORTHOLOG_PATH and
TABULA_HUMAN_CENTROIDS_PATH. The script's main() steps are followed in order:
  1. The 8 young-control tissues' Cell Ranger matrices (OMIX002605-03, 06, 14, 19, 31, 32, 44, 73;
     fetched from https://download.cncb.ac.cn/OMIX/OMIX002605/<file>.tar.gz and extracted into
     data/redteam_gate2/sun2023/extracted/), each loaded and QC-filtered, then concatenated
     (join="inner").
  2. Two-pass annotation: Leiden clustering, marker scoring, hepatocyte rescue, CD4/CD8 refinement.
  3. Types with >= MIN_CELLS (200) cells that are also among the primary's 35.
  4. Restriction to mouse genes named in the ortholog table, normalize_total(1e4), log1p, mapping to
     human Ensembl IDs, zero-fill to the 16,959-gene order.
  5. compute_centroids, restricted to the types shared with the primary's human centroids.
Gate: those centroids against data/centroids/sun2023_15type_centroids.csv, max |d| <= 1e-5. On a
miss, the arm is reported as rebuilt with its d.

Output (gitignored): data/redteam_gate2/sun2023/sun2023_cells.h5ad, the normalized cells of the kept
types in the 16,959-gene space, with obs tissue and cell_type. Next to this script:
prep5_sun2023.json, holding the tarball md5s, per-tissue cell counts, type counts and the gate.

Usage (repo root):  python analysis/redteam/gate2/prep5_sun2023.py
"""
import contextlib, importlib.util, io, json, sys
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.sparse as sp

sys.path.insert(0, "src")
import anndata as ad  # noqa: E402
import scanpy as sc  # noqa: E402
from cellwarp.procrustes import compute_centroids  # noqa: E402

HERE = Path(__file__).resolve().parent
BASE = Path("data/redteam_gate2/sun2023")
DEP = Path("data/centroids/sun2023_15type_centroids.csv")
GATE_TOL = 1e-5


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()):
        s.loader.exec_module(m)
    return m


s17 = load("s17", Path("scripts/17_sun2023_expanded.py"))
s17.EXTRACTED_DIR = BASE / "extracted"


def main():
    log = io.StringIO()
    per_tissue = {}
    with contextlib.redirect_stdout(log):
        parts = []
        for d, lab in s17.TISSUES.items():
            a = s17.load_tissue(d, lab)
            n_raw = a.n_obs
            a = s17.qc_filter(a)
            per_tissue[lab] = {"dir": d, "raw": int(n_raw), "after_qc": int(a.n_obs)}
            parts.append(a)
        combined = ad.concat(parts, join="inner")
        combined.obs_names_make_unique()
        combined = s17.annotate_cells(combined)
    tabula = pd.read_csv(s17.TABULA_HUMAN_CENTROIDS_PATH, index_col=0)
    counts = combined.obs["cell_type"].value_counts()
    usable = [ct for ct in tabula.index if counts.get(ct, 0) >= s17.MIN_CELLS]
    combined = combined[combined.obs["cell_type"].isin(usable)].copy()
    ortho = pd.read_csv(s17.ORTHOLOG_PATH)
    mouse_to_human = dict(zip(ortho["mouse_gene_name"], ortho["human_ensembl_id"]))
    shared_mouse = sorted(set(combined.var_names) & set(mouse_to_human))
    combined = combined[:, shared_mouse].copy()
    with contextlib.redirect_stdout(io.StringIO()):
        sc.pp.normalize_total(combined, target_sum=1e4)
        sc.pp.log1p(combined)
    combined.var_names = pd.Index([mouse_to_human[g] for g in combined.var_names])
    combined.var_names_make_unique()
    full = list(tabula.columns)
    pos = {g: i for i, g in enumerate(full)}
    keep_cols = [j for j, g in enumerate(combined.var_names) if g in pos]
    X = sp.csr_matrix(combined.X)[:, keep_cols].tocoo()
    tgt = np.array([pos[combined.var_names[j]] for j in keep_cols])
    Xf = sp.csr_matrix((X.data.astype(np.float32), (X.row, tgt[X.col])), shape=(combined.n_obs, len(full)))
    cells = ad.AnnData(X=Xf, obs=combined.obs[["tissue", "cell_type"]].copy(), var=pd.DataFrame(index=full))
    with contextlib.redirect_stdout(io.StringIO()):
        cent = compute_centroids(cells, "cell_type")
    shared = sorted(set(cent.index) & set(tabula.index))
    cent = cent.loc[shared]
    dep = pd.read_csv(DEP, index_col=0)
    same_types = sorted(cent.index) == sorted(dep.index)
    common = [t for t in dep.index if t in cent.index]
    diff = np.abs(cent.loc[common, dep.columns].values - dep.loc[common].values)
    gate = {"types_identical": same_types, "n_types_rebuilt": int(len(cent)), "n_types_deposited": int(len(dep)),
            "missing_vs_deposited": sorted(set(dep.index) - set(cent.index)), "extra_vs_deposited": sorted(set(cent.index) - set(dep.index)),
            "max_abs_diff": float(diff.max()) if len(common) else None,
            "per_type_max_abs_diff": dict(zip(common, map(float, diff.max(1)))) if len(common) else {},
            "tolerance": GATE_TOL, "passed": bool(same_types and len(common) and diff.max() <= GATE_TOL)}
    cells.write_h5ad(BASE / "sun2023_cells.h5ad")
    md5 = dict(reversed(l.split()) for l in (BASE / "raw" / "md5.txt").read_text().splitlines())
    res = {"source": "OMIX002605, https://download.cncb.ac.cn/OMIX/OMIX002605/", "tarball_md5": md5, "per_tissue": per_tissue,
           "type_counts_all": {k: int(v) for k, v in counts.items()}, "usable_types": usable,
           "cells_kept": int(cells.n_obs), "genes_mapped": len(keep_cols), "gate": gate,
           "pipeline_log_tail": log.getvalue().splitlines()[-40:]}
    json.dump(res, open(HERE / "prep5_sun2023.json", "w"), indent=1)
    print(json.dumps({"per_tissue": per_tissue, "cells_kept": cells.n_obs,
                      "gate": {k: v for k, v in gate.items() if k != "per_type_max_abs_diff"}}, indent=1))


if __name__ == "__main__":
    main()
