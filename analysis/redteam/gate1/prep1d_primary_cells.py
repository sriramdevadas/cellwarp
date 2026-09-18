"""Gate 1, test 1d, data preparation: rebuild the primary's exact Tabula Sapiens cell set.

The primary 35-type analysis (scripts/08_scaled_procrustes.py) pulls Tabula Sapiens
from CZ CELLxGENE Census 2025-11-08, keeps <=2,000 cells per type with the repo's
subsample_per_cell_type (seed 42), restricts to the 16,959 shared 1:1 orthologs,
normalises to CP10K over those genes and log1p-transforms. Its cell-level checkpoint
(data/phase2_scaled/human_scaled.h5ad) is gitignored and is not on this machine, and
the script's all-cells pull peaks near 64 GiB (README), more than this machine has.

This rebuilds the same cells without the full pull:
  A. obs only: same Census version, same filter string (build_obs_value_filter over the
     35 inventory types and the Tabula Sapiens dataset_ids), same columns (OBS_COLUMNS),
     read through the same SOMA DataFrame.read call that get_anndata makes, so the rows
     come back in the same order
  B. the repo's own subsample_per_cell_type(max_cells=2000, seed=42) on that table
  C. raw counts for the selected cells only, restricted to the 16,959 orthologs in the
     deposited gene order; fetched one type at a time and checkpointed
  D. sc.pp.normalize_total(target_sum=10_000) over those genes, then sc.pp.log1p,
     exactly as 08_scaled_procrustes.stage1_download does
  E. faithfulness gate: the 35 centroids recomputed from these cells (compute_centroids)
     against the deposited output/phase2/scaled_35types/centroids_human_35.csv

Outputs, gitignored, under data/redteam_gate1/:
  ts_primary_obs_selected.csv   the selected cells (soma_joinid, type, donor, assay, ...)
  ts_primary_cells.h5ad         log1p CP10K, cells x 16,959, obs carries donor_id
  ckpt/                         per-type raw-count checkpoints
and next to this script: prep1d_primary_cells.json (counts, donor table, gate result).

Usage (repo root):  python analysis/redteam/gate1/prep1d_primary_cells.py [--obs-only]
"""
import contextlib, io, json, sys, time
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.sparse as sp

sys.path.insert(0, "src")
import anndata as ad  # noqa: E402
import cellxgene_census  # noqa: E402
import scanpy as sc  # noqa: E402
from cellwarp.data_loader import (HUMAN_COLLECTION, HUMAN_ORGANISM, MAX_CELLS_PER_TYPE,  # noqa: E402
                                  OBS_COLUMNS, build_obs_value_filter,
                                  get_dataset_ids_for_collection, subsample_per_cell_type)
from cellwarp.procrustes import compute_centroids  # noqa: E402

CENSUS_VERSION = "2025-11-08"          # scripts/08_scaled_procrustes.py:_download_from_census
MIN_CELLS_SCALED = 500                 # scripts/08_scaled_procrustes.py
INVENTORY = Path("output/phase2/cell_type_inventory_passing.csv")
DEP_CENTROIDS = Path("output/phase2/scaled_35types/centroids_human_35.csv")
OUT = Path("data/redteam_gate1")
CKPT = OUT / "ckpt"
HERE = Path(__file__).resolve().parent
GATE_TOL = 1e-5                        # max |recomputed - deposited| over 35 x 16,959


def passing_types():
    """Same selection as 08_scaled_procrustes.get_passing_cell_types (min_count >= 500, sorted)."""
    df = pd.read_csv(INVENTORY)
    return sorted(df[df["min_count"] >= MIN_CELLS_SCALED]["cell_type"].tolist())


def stage_a_b(census, types):
    with contextlib.redirect_stdout(io.StringIO()):
        ds = get_dataset_ids_for_collection(census, HUMAN_COLLECTION)
    vf = build_obs_value_filter(types, ds)
    exp = census["census_data"]["homo_sapiens"]
    t0 = time.time()
    # the call tiledbsoma's to_anndata makes for obs (coords=(slice(None),), soma_joinid prepended)
    obs = exp.obs.read(coords=(slice(None),), value_filter=vf,
                       column_names=["soma_joinid", *OBS_COLUMNS]).concat().to_pandas()
    t_obs = time.time() - t0
    jid = obs["soma_joinid"].to_numpy()
    obs.index = obs["soma_joinid"].astype(str).values
    full = ad.AnnData(obs=obs)
    with contextlib.redirect_stdout(io.StringIO()) as buf:
        sub = subsample_per_cell_type(full, MAX_CELLS_PER_TYPE)
    sel = sub.obs.copy()
    info = {"census_version": CENSUS_VERSION, "n_dataset_ids": len(ds),
            "obs_rows_matching_filter": int(len(obs)), "obs_read_seconds": round(t_obs, 1),
            "obs_joinids_monotonic_increasing": bool(np.all(np.diff(jid) > 0)),
            "full_counts_per_type": {k: int(v) for k, v in obs["cell_type"].value_counts().sort_index().items() if v > 0},
            "selected_total": int(len(sel)),
            "selected_counts_per_type": {k: int(v) for k, v in sel["cell_type"].value_counts().sort_index().items() if v > 0},
            "subsample_log": buf.getvalue().strip().splitlines()}
    return sel, info


def var_coords_for(census, genes):
    var = census["census_data"]["homo_sapiens"].ms["RNA"].var.read(
        column_names=["soma_joinid", "feature_id"]).concat().to_pandas()
    fid2j = dict(zip(var["feature_id"], var["soma_joinid"]))
    missing = [g for g in genes if g not in fid2j]
    assert not missing, f"{len(missing)} deposited genes absent from Census var"
    return np.array([fid2j[g] for g in genes], dtype=np.int64)


def stage_c(census, sel, genes, vcoords):
    CKPT.mkdir(parents=True, exist_ok=True)
    timings = {}
    for ti, t in enumerate(sorted(sel["cell_type"].unique())):
        path = CKPT / f"type_{ti:02d}.npz"
        if path.exists():
            continue
        jids = np.sort(sel.loc[sel["cell_type"] == t, "soma_joinid"].to_numpy().astype(np.int64))
        t0 = time.time()
        a = cellxgene_census.get_anndata(census, HUMAN_ORGANISM, obs_coords=jids, var_coords=vcoords,
                                         obs_column_names=["soma_joinid"], var_column_names=["feature_id"])
        got = a.obs["soma_joinid"].to_numpy()
        col = pd.Index(a.var["feature_id"].to_numpy()).get_indexer(genes)
        assert (col >= 0).all()
        row = pd.Index(got).get_indexer(jids)
        assert (row >= 0).all() and len(got) == len(jids)
        X = sp.csr_matrix(a.X)[row][:, col].astype(np.float32)
        sp.save_npz(path, X)
        np.save(CKPT / f"type_{ti:02d}_joinids.npy", jids)
        timings[t] = round(time.time() - t0, 1)
        print(f"  [{ti + 1:2d}/35] {t}: {len(jids)} cells, {X.nnz:,} nnz, {timings[t]}s", flush=True)
    return timings


def stage_d_e(sel, genes, types):
    parts, jparts = [], []
    for ti, t in enumerate(types):
        parts.append(sp.load_npz(CKPT / f"type_{ti:02d}.npz"))
        jparts.append(np.load(CKPT / f"type_{ti:02d}_joinids.npy"))
    X = sp.vstack(parts).tocsr()
    jids = np.concatenate(jparts)
    obs = sel.set_index("soma_joinid").loc[jids].reset_index()
    obs.index = obs["soma_joinid"].astype(str).values
    adata = ad.AnnData(X=X, obs=obs, var=pd.DataFrame(index=genes))
    sc.pp.normalize_total(adata, target_sum=10_000)
    sc.pp.log1p(adata)
    with contextlib.redirect_stdout(io.StringIO()):
        cent = compute_centroids(adata)
    dep = pd.read_csv(DEP_CENTROIDS, index_col=0)
    assert list(cent.index) == list(dep.index) and list(cent.columns) == list(dep.columns)
    diff = np.abs(cent.values - dep.values)
    gate = {"max_abs_diff": float(diff.max()),
            "per_type_max_abs_diff": {t: float(d) for t, d in zip(dep.index, diff.max(1))},
            "tolerance": GATE_TOL, "passed": bool(diff.max() <= GATE_TOL)}
    adata.write_h5ad(OUT / "ts_primary_cells.h5ad")
    return gate


def main():
    obs_only = "--obs-only" in sys.argv
    OUT.mkdir(parents=True, exist_ok=True)
    types = passing_types()
    genes = list(pd.read_csv(DEP_CENTROIDS, index_col=0, nrows=0).columns)
    assert types == list(pd.read_csv(DEP_CENTROIDS, index_col=0, usecols=[0]).index)
    rpath = HERE / "prep1d_primary_cells.json"
    res = json.load(open(rpath)) if rpath.exists() else {}
    with cellxgene_census.open_soma(census_version=CENSUS_VERSION) as census:
        sel, info = stage_a_b(census, types)
        res["selection"] = info
        sel_path = OUT / "ts_primary_obs_selected.csv"
        if sel_path.exists():   # a rerun must select the same cells
            prev = pd.read_csv(sel_path)
            assert prev["soma_joinid"].tolist() == sel["soma_joinid"].tolist(), "selection changed between runs"
        sel.to_csv(sel_path, index=False)
        dt = sel.groupby(["cell_type", "donor_id"], observed=True).size().rename("n_cells").reset_index()
        dt.to_csv(OUT / "ts_primary_donor_by_type.csv", index=False)
        res["donors"] = {"n_donors": int(sel["donor_id"].nunique()),
                         "per_type_n_donors": {t: int(g["donor_id"].nunique()) for t, g in dt.groupby("cell_type")},
                         "assay_counts": {k: int(v) for k, v in sel["assay"].value_counts().items() if v > 0}}
        json.dump(res, open(rpath, "w"), indent=2)
        print(json.dumps({k: v for k, v in info.items() if k != "subsample_log"}, indent=1)[:4000])
        if obs_only:
            return
        vcoords = var_coords_for(census, genes)
        res["x_fetch_seconds_per_type"] = stage_c(census, sel, genes, vcoords)
    res["faithfulness_gate"] = stage_d_e(sel, genes, types)
    json.dump(res, open(rpath, "w"), indent=2)
    print(json.dumps(res["faithfulness_gate"], indent=1)[:600])


if __name__ == "__main__":
    main()
