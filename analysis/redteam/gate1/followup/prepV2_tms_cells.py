"""Gate 1 follow-up, V2 data preparation: rebuild the primary's exact Tabula Muris Senis cell set.

V2's sham replacement splits TMS donors in half, so it needs the primary's mouse cells with
donor IDs. They are not on this machine. This is the mouse counterpart of
../prep1d_primary_cells.py, with the same method:
  A. obs only: Census 2025-11-08, the primary's filter (build_obs_value_filter over the 35
     inventory types and the Tabula Muris Senis dataset_ids), OBS_COLUMNS, read with the same
     SOMA DataFrame.read call get_anndata makes, so rows come back in the same order
  B. the repo's subsample_per_cell_type(max_cells=2000, seed=42) on that table
  C. raw counts for the selected cells over the 16,959 orthologs, mouse IDs mapped to the
     deposited human-ID gene order exactly as filter_to_shared_orthologs does (1:1 table,
     de-duplicated on the human then the mouse ID); fetched per type and checkpointed
  D. normalize_total(1e4) over those genes, then log1p
  E. gate: the 35 recomputed centroids against output/phase2/scaled_35types/centroids_mouse_35.csv

Outputs, gitignored, under data/redteam_gate1/tms/; next to this script:
prepV2_tms_cells.json (selection counts, donor table, gate result).

Usage (repo root):
  python analysis/redteam/gate1/followup/prepV2_tms_cells.py --obs-only
  python analysis/redteam/gate1/followup/prepV2_tms_cells.py --worker K/N
  python analysis/redteam/gate1/followup/prepV2_tms_cells.py --finalize
"""
import contextlib, io, json, os, sys, time
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.sparse as sp

sys.path.insert(0, "src")
import anndata as ad  # noqa: E402
import cellxgene_census  # noqa: E402
import scanpy as sc  # noqa: E402
from cellwarp.data_loader import (MAX_CELLS_PER_TYPE, MOUSE_COLLECTION, MOUSE_ORGANISM,  # noqa: E402
                                  OBS_COLUMNS, build_obs_value_filter,
                                  get_dataset_ids_for_collection, subsample_per_cell_type)
from cellwarp.procrustes import compute_centroids  # noqa: E402

CENSUS_VERSION = "2025-11-08"
MIN_CELLS_SCALED = 500
INVENTORY = Path("output/phase2/cell_type_inventory_passing.csv")
DEP_CENTROIDS = Path("output/phase2/scaled_35types/centroids_mouse_35.csv")
ORTHOLOGS = Path("data/phase1/orthologs_human_mouse.csv")
OUT = Path("data/redteam_gate1/tms")
CKPT = OUT / "ckpt"
HERE = Path(__file__).resolve().parent
GATE_TOL = 1e-5
TILEDB_CFG = {"soma.init_buffer_bytes": 256 * 1024 ** 2, "py.init_buffer_bytes": 256 * 1024 ** 2,
              "sm.compute_concurrency_level": "2"}


def passing_types():
    df = pd.read_csv(INVENTORY)
    return sorted(df[df["min_count"] >= MIN_CELLS_SCALED]["cell_type"].tolist())


def mouse_ids_for(genes, census):
    """Deposited human-ID gene order -> mouse feature IDs, as filter_to_shared_orthologs maps them."""
    o = pd.read_csv(ORTHOLOGS)
    var = census["census_data"]["mus_musculus"].ms["RNA"].var.read(
        column_names=["soma_joinid", "feature_id"]).concat().to_pandas()
    shared = o[o["human_ensembl_id"].isin(genes) & o["mouse_ensembl_id"].isin(set(var["feature_id"]))]
    shared = shared.drop_duplicates(subset=["human_ensembl_id"]).drop_duplicates(subset=["mouse_ensembl_id"])
    h2m = dict(zip(shared["human_ensembl_id"], shared["mouse_ensembl_id"]))
    missing = [g for g in genes if g not in h2m]
    assert not missing, f"{len(missing)} deposited genes have no mouse partner in Census var"
    fid2j = dict(zip(var["feature_id"], var["soma_joinid"]))
    mids = [h2m[g] for g in genes]
    return mids, np.array([fid2j[m] for m in mids], dtype=np.int64)


def stage_a_b(census, types):
    with contextlib.redirect_stdout(io.StringIO()):
        ds = get_dataset_ids_for_collection(census, MOUSE_COLLECTION)
    vf = build_obs_value_filter(types, ds)
    t0 = time.time()
    obs = census["census_data"]["mus_musculus"].obs.read(
        coords=(slice(None),), value_filter=vf, column_names=["soma_joinid", *OBS_COLUMNS]).concat().to_pandas()
    t_obs = time.time() - t0
    jid = obs["soma_joinid"].to_numpy()
    obs.index = obs["soma_joinid"].astype(str).values
    with contextlib.redirect_stdout(io.StringIO()) as buf:
        sub = subsample_per_cell_type(ad.AnnData(obs=obs), MAX_CELLS_PER_TYPE)
    sel = sub.obs.copy()
    return sel, {"census_version": CENSUS_VERSION, "n_dataset_ids": len(ds),
                 "obs_rows_matching_filter": int(len(obs)), "obs_read_seconds": round(t_obs, 1),
                 "obs_joinids_monotonic_increasing": bool(np.all(np.diff(jid) > 0)),
                 "selected_total": int(len(sel)),
                 "selected_counts_per_type": {k: int(v) for k, v in sel["cell_type"].value_counts().sort_index().items() if v > 0},
                 "subsample_log": buf.getvalue().strip().splitlines()}


def stage_c(census, sel, mids, vcoords, worker):
    CKPT.mkdir(parents=True, exist_ok=True)
    k, n = worker
    for ti, t in enumerate(sorted(sel["cell_type"].unique())):
        path = CKPT / f"type_{ti:02d}.npz"
        if ti % n != k or path.exists():
            continue
        jids = np.sort(sel.loc[sel["cell_type"] == t, "soma_joinid"].to_numpy().astype(np.int64))
        t0 = time.time()
        a = cellxgene_census.get_anndata(census, MOUSE_ORGANISM, obs_coords=jids, var_coords=vcoords,
                                         obs_column_names=["soma_joinid"], var_column_names=["feature_id"])
        col = pd.Index(a.var["feature_id"].to_numpy()).get_indexer(mids)
        row = pd.Index(a.obs["soma_joinid"].to_numpy()).get_indexer(jids)
        assert (col >= 0).all() and (row >= 0).all() and a.n_obs == len(jids)
        X = sp.csr_matrix(a.X)[row][:, col].astype(np.float32)
        np.save(CKPT / f"type_{ti:02d}_joinids.npy", jids)
        tmp = CKPT / f"type_{ti:02d}.partial.npz"
        sp.save_npz(tmp, X)
        os.replace(tmp, path)
        print(f"  [{ti + 1:2d}/35] {t}: {len(jids)} cells, {X.nnz:,} nnz, {time.time() - t0:.1f}s", flush=True)


def stage_d_e(sel, genes, types):
    X = sp.vstack([sp.load_npz(CKPT / f"type_{ti:02d}.npz") for ti in range(len(types))]).tocsr()
    jids = np.concatenate([np.load(CKPT / f"type_{ti:02d}_joinids.npy") for ti in range(len(types))])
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
    adata.write_h5ad(OUT / "tms_primary_cells.h5ad")
    return {"max_abs_diff": float(diff.max()),
            "per_type_max_abs_diff": {t: float(d) for t, d in zip(dep.index, diff.max(1))},
            "tolerance": GATE_TOL, "passed": bool(diff.max() <= GATE_TOL)}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    types = passing_types()
    genes = list(pd.read_csv(DEP_CENTROIDS, index_col=0, nrows=0).columns)
    assert types == list(pd.read_csv(DEP_CENTROIDS, index_col=0, usecols=[0]).index)
    rpath = HERE / "prepV2_tms_cells.json"
    res = json.load(open(rpath)) if rpath.exists() else {}
    sel_path = OUT / "tms_primary_obs_selected.csv"
    if "--finalize" in sys.argv:
        sel = pd.read_csv(sel_path)
        res["faithfulness_gate"] = stage_d_e(sel, genes, types)
        json.dump(res, open(rpath, "w"), indent=2)
        print(json.dumps({k: v for k, v in res["faithfulness_gate"].items() if k != "per_type_max_abs_diff"}))
        return
    with cellxgene_census.open_soma(census_version=CENSUS_VERSION, tiledb_config=TILEDB_CFG) as census:
        if "--worker" in sys.argv:
            k, n = map(int, sys.argv[sys.argv.index("--worker") + 1].split("/"))
            mids, vcoords = mouse_ids_for(genes, census)
            stage_c(census, pd.read_csv(sel_path), mids, vcoords, (k, n))
            return
        sel, info = stage_a_b(census, types)
        if sel_path.exists():
            assert pd.read_csv(sel_path)["soma_joinid"].tolist() == sel["soma_joinid"].tolist()
        sel.to_csv(sel_path, index=False)
        dt = sel.groupby(["cell_type", "donor_id"], observed=True).size().rename("n_cells").reset_index()
        dt.to_csv(OUT / "tms_primary_donor_by_type.csv", index=False)
        res["selection"] = info
        res["donors"] = {"n_donors": int(sel["donor_id"].nunique()),
                         "per_type_n_donors": {t: int(g["donor_id"].nunique()) for t, g in dt.groupby("cell_type")},
                         "assay_counts": {k: int(v) for k, v in sel["assay"].value_counts().items() if v > 0}}
        json.dump(res, open(rpath, "w"), indent=2)
        print(json.dumps({k: v for k, v in info.items() if k != "subsample_log"}, indent=1)[:3000])


if __name__ == "__main__":
    main()
