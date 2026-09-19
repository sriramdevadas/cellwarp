"""Gate 3: one pass over the HMBA h5ad for R2's detection rate and R5c's breadth.

Reads the deposit's aligned_log2_20250630.h5ad (X = log2(CPM + 1) over the 16,630 aligned genes), with the
labels of cell_labels.parquet (row alignment asserted as prep1_hmba.py asserts it). Computes:
  nnz per nucleus         stored non-zero entries of the nucleus's row (genes detected); read from indptr, after
                          checking that no stored value is 0
  lin sums                per (donor, group), the sum of linear CP10K = (2^x - 1)/100, value by value
Per (species, group): the median nnz over nuclei (R2's detection rate) and the nucleus count.

Output: data/redteam_gate3/hmba_pass.npz (gitignored) and prep3_hmba_pass.json (counts, checks, SHA-256).

Usage (repo root):  python analysis/redteam/gate3/prep3_hmba_pass.py
"""
import hashlib, json, time
from pathlib import Path

import h5py
import numpy as np
import pandas as pd
import scipy.sparse as sp

HERE = Path(__file__).resolve().parent
BG = Path.home() / "cellwarp_plans/cellwarp-basal-ganglia"
H5AD = BG / "analysis/hmba_data/aligned_log2_20250630.h5ad"
OUT = Path("data/redteam_gate3/hmba_pass.npz")
CHUNK = 50_000


def main():
    t0 = time.time()
    cl = pd.read_parquet(BG / "analysis/hmba_meta/cell_labels.parquet")
    with h5py.File(H5AD, "r") as f:
        def cat(col):
            g = f["obs"][col]
            cats = np.array([x.decode() if isinstance(x, bytes) else x for x in g["categories"][:]], dtype=object)
            return cats[g["codes"][:]]
        hlab = pd.Series(cat("cell_barcode")).astype(str).values + "-" + pd.Series(cat("barcoded_cell_sample_label")).astype(str).values
        assert np.array_equal(hlab, cl["cell_label"].values), "cell_labels.parquet is not aligned to the h5ad rows"
        donors = np.array(sorted(cl["donor_label"].astype(str).unique()))
        groups = np.array(sorted(cl["group"].astype(str).unique()))
        nD, nG, G = len(donors), len(groups), f["var"]["gene_identifier"].shape[0]
        codes = (cl["donor_label"].astype(str).map({d: i for i, d in enumerate(donors)}).values.astype(np.int64) * nG
                 + cl["group"].astype(str).map({g: i for i, g in enumerate(groups)}).values.astype(np.int64))
        X = f["X"]
        ip = X["indptr"][:]
        n = len(ip) - 1
        nnz = np.diff(ip).astype(np.int64)
        lin = np.zeros((nD * nG, G))
        zeros = 0
        for s in range(0, n, CHUNK):
            e = min(s + CHUNK, n)
            a, b = ip[s], ip[e]
            data = X["data"][a:b].astype(np.float64)
            zeros += int((data == 0).sum())
            idx = X["indices"][a:b]
            ptr = ip[s:e + 1] - a
            oh = sp.csr_matrix((np.ones(e - s), (codes[s:e], np.arange(e - s))), shape=(nD * nG, e - s))
            P = (oh @ sp.csr_matrix((np.expm1(data * np.log(2.0)) / 100.0, idx, ptr), shape=(e - s, G))).tocsr()
            rows = np.unique(P.nonzero()[0])
            lin[rows] += P[rows].toarray()
            if (s // CHUNK) % 5 == 0:
                print(f"  {e:,}/{n:,}  {time.time() - t0:.0f}s", flush=True)
    assert zeros == 0, f"{zeros} stored zeros would miscount detection"
    species = cl["species"].astype(str).str.lower().values
    grp = cl["group"].astype(str).values
    det, ncell = {}, {}
    for (s_, g_), idx in pd.Series(np.arange(n)).groupby([species, grp]).groups.items():
        det[f"{s_}|{g_}"] = float(np.median(nnz[np.asarray(idx)]))
        ncell[f"{s_}|{g_}"] = int(len(idx))
    count = np.bincount(codes, minlength=nD * nG)
    np.savez(OUT, lin=lin, count=count, donors=donors, groups=groups, nG=np.int64(nG),
             det_keys=np.array(list(det), dtype=object), det_vals=np.array(list(det.values())),
             donor_species=np.array([cl.loc[cl["donor_label"].astype(str) == d, "species"].iloc[0] for d in donors], dtype=object))
    h = hashlib.sha256()
    with open(OUT, "rb") as fh:
        while blk := fh.read(1 << 24):
            h.update(blk)
    rec = {"nuclei": int(n), "stored_zeros": zeros, "detection_median": det, "nuclei_per_species_group": ncell,
           "sha256": h.hexdigest(), "runtime_sec": round(time.time() - t0, 1)}
    json.dump(rec, open(HERE / "prep3_hmba_pass.json", "w"), indent=1)
    print(f"done [{rec['runtime_sec']}s]")


if __name__ == "__main__":
    main()
