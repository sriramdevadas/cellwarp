"""Gate 2, G3 same-species half, data preparation: rebuild the CellHint arm (TS vs CellHint).

Reproduces scripts/33_cellhint_replication.py's run_inventory on Census 2025-11-08. Its dataset list,
type mapping, constants and QC come from the script itself (imported, not copied):
  1. Per dataset (9 TS-independent CellHint datasets): obs in soma_joinid order; types mapped with
     map_cellhint_to_ontology; <= 5,000 cells per type drawn by np.random.RandomState(42), over types
     in order of first appearance. Every step is as the script does it.
  2. Raw counts for the selected cells over the Census ortholog features. The script fetched each
     whole dataset in memory (41 GiB peak). Here each dataset's contiguous soma_joinid range is
     streamed, and only the selected cells are kept (IMPLEMENTATION_NOTES.md, G3 addendum). The data
     kept are the same.
  3. The script's QC: >= 200 genes, <= 20% MT- counts, over the fetched features. Then
     normalize_total(1e4) and log1p.
  4. Type sums accumulated into the deposited 16,959-gene order, zero-filled. Centroids are made for
     types with >= 500 mapped cells over all datasets.
Gate: the recomputed centroids against output/validation/cellhint_replication/centroids_cellhint.csv,
max |d| <= 1e-5. On a miss, the arm is reported as rebuilt with its d.

Outputs (gitignored), under data/redteam_gate2/cellhint/:
  - <tissue>.npz, one per dataset: the selected cells' raw counts and obs;
  - cellhint_cells.h5ad: the QC'd, normalized cells in the deposited gene space, with obs our_type,
    tissue_general, dataset tissue and donor_id.
Next to this script: prep4_cellhint.json, holding the selection counts and the gate.

Usage (repo root):
  python analysis/redteam/gate2/prep4_cellhint.py --worker K/N    stream the datasets with index % N == K
  python analysis/redteam/gate2/prep4_cellhint.py --finalize      QC, normalize, centroids, gate
"""
import contextlib, importlib.util, io, json, sys, time
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.sparse as sp

sys.path.insert(0, "src")
import anndata as ad  # noqa: E402
import scanpy as sc  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = Path("data/redteam_gate2/cellhint")
DEP = Path("output/validation/cellhint_replication/centroids_cellhint.csv")
GATE_TOL = 1e-5


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()):
        s.loader.exec_module(m)
    return m


c33 = load("c33", Path("scripts/33_cellhint_replication.py"))


def full_gene_set():
    return list(pd.read_csv(c33.MOUSE_CENTROIDS_PATH, index_col=0, nrows=0).columns)


def stream_dataset(census, tissue, did, vco, var_fid, var_name):
    obs = census["census_data"]["homo_sapiens"].obs.read(
        value_filter=f"dataset_id == '{did}'",
        column_names=["soma_joinid", "cell_type", "tissue_general", "donor_id"]).concat().to_pandas()
    assert np.all(np.diff(obs["soma_joinid"].values) > 0)
    obs["our_type"] = obs["cell_type"].astype(str).map(c33.map_cellhint_to_ontology)
    full_counts = obs["our_type"].value_counts().to_dict()
    mapped = obs[obs["our_type"].notna()].reset_index(drop=True)
    rng = np.random.RandomState(c33.RANDOM_SEED)
    keep = []
    for ct in pd.unique(mapped["our_type"]):
        ix = np.where(mapped["our_type"] == ct)[0]
        keep.extend(rng.choice(ix, c33.MAX_CELLS_PER_TYPE, replace=False) if len(ix) > c33.MAX_CELLS_PER_TYPE else ix)
    keep.sort()
    sel = mapped.loc[keep].reset_index(drop=True)
    kj = sel["soma_joinid"].values.astype(np.int64)
    lo, hi = int(obs["soma_joinid"].min()), int(obs["soma_joinid"].max())
    assert np.all(np.diff(vco) > 0)
    rows, cols, vals = [], [], []
    X = census["census_data"]["homo_sapiens"].ms["RNA"].X["raw"]
    t0 = time.time()
    for tbl in X.read(coords=(slice(lo, hi), vco)).tables():
        o = tbl["soma_dim_0"].to_numpy()
        pos = np.searchsorted(kj, o)
        pos[pos >= len(kj)] = 0
        hit = kj[pos] == o
        if hit.any():
            rows.append(pos[hit])
            cols.append(np.searchsorted(vco, tbl["soma_dim_1"].to_numpy()[hit]))
            vals.append(tbl["soma_data"].to_numpy()[hit].astype(np.float32))
    C = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(len(kj), len(vco)))
    np.savez(OUT / f"{tissue}.npz", data=C.data, indices=C.indices, indptr=C.indptr, shape=np.array(C.shape),
             soma_joinid=kj, our_type=sel["our_type"].astype(str).values, cell_type=sel["cell_type"].astype(str).values,
             tissue_general=sel["tissue_general"].astype(str).values, donor_id=sel["donor_id"].astype(str).values,
             var_joinid=vco, feature_id=var_fid, feature_name=var_name,
             full_counts=json.dumps({k: int(v) for k, v in full_counts.items()}), n_obs_dataset=len(obs))
    print(f"  {tissue}: {len(obs):,} cells streamed, {len(kj):,} selected, nnz {C.nnz:,} [{time.time() - t0:.0f}s]", flush=True)


def worker(k, n):
    import cellxgene_census
    OUT.mkdir(parents=True, exist_ok=True)
    genes = full_gene_set()
    cfg = {"soma.init_buffer_bytes": 512 * 1024 ** 2, "py.init_buffer_bytes": 512 * 1024 ** 2}
    with cellxgene_census.open_soma(census_version="2025-11-08", tiledb_config=cfg) as census:
        var = census["census_data"]["homo_sapiens"].ms["RNA"].var.read(column_names=["soma_joinid", "feature_id", "feature_name"]).concat().to_pandas()
        ov = var[var["feature_id"].isin(set(genes))]
        vco = ov["soma_joinid"].values.astype(np.int64)
        for i, (tissue, did) in enumerate(c33.TS_INDEPENDENT_DATASETS.items()):
            if i % n == k and not (OUT / f"{tissue}.npz").exists():
                stream_dataset(census, tissue, did, vco, ov["feature_id"].values, ov["feature_name"].values)


def finalize():
    genes = full_gene_set()
    gidx = {g: i for i, g in enumerate(genes)}
    sums, counts, full, parts, info = {}, {}, {}, [], {}
    for tissue in c33.TS_INDEPENDENT_DATASETS:
        z = np.load(OUT / f"{tissue}.npz", allow_pickle=True)
        C = sp.csr_matrix((z["data"], z["indices"], z["indptr"]), shape=tuple(z["shape"]))
        a = ad.AnnData(X=C, obs=pd.DataFrame({"our_type": z["our_type"], "cell_type": z["cell_type"], "tissue_general": z["tissue_general"],
                                              "donor_id": z["donor_id"], "dataset_tissue": tissue},
                                             index=[f"{tissue}_{j}" for j in z["soma_joinid"]]),
                       var=pd.DataFrame({"feature_id": z["feature_id"], "feature_name": z["feature_name"]},
                                        index=[str(x) for x in z["feature_id"]]))
        for ct, n_ in json.loads(str(z["full_counts"])).items():
            full[ct] = full.get(ct, 0) + n_
        n_pre = a.n_obs
        with contextlib.redirect_stdout(io.StringIO()):          # the script's QC, normalization
            sc.pp.filter_cells(a, min_genes=200)
            a.var["mt"] = a.var["feature_name"].astype(str).str.startswith("MT-")
            sc.pp.calculate_qc_metrics(a, qc_vars=["mt"], inplace=True)
            a = a[a.obs["pct_counts_mt"] <= 20].copy()
            sc.pp.normalize_total(a, target_sum=1e4)
            sc.pp.log1p(a)
        col = np.array([gidx[f] for f in a.var["feature_id"]])
        for ct in pd.unique(a.obs["our_type"]):
            m = (a.obs["our_type"] == ct).values
            s_ = np.zeros(len(genes))
            s_[col] = np.asarray(a.X[m].sum(axis=0)).ravel()
            sums[ct] = sums.get(ct, 0) + s_
            counts[ct] = counts.get(ct, 0) + int(m.sum())
        Xf = sp.csr_matrix((a.X.data, col[a.X.indices], a.X.indptr), shape=(a.n_obs, len(genes)))
        parts.append(ad.AnnData(X=Xf, obs=a.obs[["our_type", "cell_type", "tissue_general", "donor_id", "dataset_tissue"]].copy(),
                                var=pd.DataFrame(index=genes)))
        info[tissue] = {"selected": int(n_pre), "after_qc": int(a.n_obs), "n_obs_dataset": int(z["n_obs_dataset"])}
    usable = [ct for ct in sorted(full, key=full.get, reverse=True) if full[ct] >= c33.MIN_CELLS]
    cent = pd.DataFrame({ct: sums[ct] / counts[ct] for ct in usable if counts.get(ct, 0) > 0}, index=genes).T
    dep = pd.read_csv(DEP, index_col=0)
    same_types = sorted(cent.index) == sorted(dep.index)
    common = [t for t in dep.index if t in cent.index]
    diff = np.abs(cent.loc[common, dep.columns].values - dep.loc[common].values)
    gate = {"types_identical": same_types, "n_types_rebuilt": int(len(cent)), "n_types_deposited": int(len(dep)),
            "max_abs_diff": float(diff.max()), "per_type_max_abs_diff": dict(zip(common, map(float, diff.max(1)))),
            "tolerance": GATE_TOL, "passed": bool(same_types and diff.max() <= GATE_TOL)}
    cells = ad.concat(parts, join="outer")
    cells.write_h5ad(OUT / "cellhint_cells.h5ad")
    res = {"datasets": info, "full_mapped_counts": full, "computation_counts": counts, "gate": gate}
    json.dump(res, open(HERE / "prep4_cellhint.json", "w"), indent=1)
    print(json.dumps({"gate": {k: v for k, v in gate.items() if k != "per_type_max_abs_diff"}, "datasets": info}, indent=1))


if __name__ == "__main__":
    if "--worker" in sys.argv:
        k, n = map(int, sys.argv[sys.argv.index("--worker") + 1].split("/"))
        worker(k, n)
    elif "--finalize" in sys.argv:
        finalize()
