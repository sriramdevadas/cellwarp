"""Gate 2, A4: the HMBA faithfulness gate, and the per-(donor, group) sums the later tests use.

One streaming pass over the deposit's aligned_log2_20250630.h5ad (1,896,133 nuclei x 16,630 aligned
genes; X = log2(CPM + 1)). It sums each (donor, group) in two spaces:
  native     the stored log2(CPM + 1) values, exactly as the deposit's build_pseudobulk.py sums them;
  converted  log1p CP10K, i.e. y = ln(1 + (2^x - 1)/100) value by value (A4); zeros stay zero.
Labels come from cell_labels.parquet (group = taxonomy level 3). Its alignment to the h5ad rows is
asserted as build_pseudobulk.py asserts it.

The gate (A4; IMPLEMENTATION_NOTES.md):
  (i)   Data. The native sums against the deposit's pseudobulk_recon.npz (stored float32): max |d|
        and max relative |d|; per-(donor, group) counts must be identical.
  (ii)  Deposit statistic. The deposit's gate1_layer1.run_T1 for human-macaque, recomputed from the
        native sums with the deposit's own centroids_for (bg_common.py, min 100 nuclei per group per
        species):
          - the matched types and each one's counts, against the vendored
            docs/submission/plosone/figures/bg_results/layer2_results_Human_Macaque.json;
          - k, against its W0_unscaled.k;
          - obs/null, distance, null median and p (10,000 permutations, seed 42), against the
            deposit's analysis/bg/results/gate1_recon_results.json;
          - the per-type residual magnitudes, against gate1_recon_ranking.csv (max |d| only).
        Passes at the deposit's own tolerance (gate1_layer1.py: |obs/null - 0.360| < 0.01 and
        k == 37), with the matched types and counts identical.
  (iii) Converted space. The same statistic, reported and not gated: log1p(CPM/100) and
        log2(CPM + 1) are different transforms, and centroids average after the transform.
Output: data/redteam_gate2/hmba/pseudobulk_gate2.npz (gitignored), plus prep1_hmba.json next to this
script.

Usage (repo root):  python analysis/redteam/gate2/prep1_hmba.py
"""
import contextlib, importlib.util, io, json, sys, time
from pathlib import Path

import h5py
import numpy as np
import pandas as pd
import scipy.sparse as sp

sys.path.insert(0, "src")
from cellwarp.procrustes import (compute_residual_vectors, pca_reduce_centroids, permutation_test,  # noqa: E402
                                 procrustes_align)

HERE = Path(__file__).resolve().parent
BG = Path.home() / "cellwarp_plans/cellwarp-basal-ganglia"
H5AD = BG / "analysis/hmba_data/aligned_log2_20250630.h5ad"
LABELS = BG / "analysis/hmba_meta/cell_labels.parquet"
DEP_PB = BG / "analysis/hmba_data/pseudobulk_recon.npz"
DEP_T1 = BG / "analysis/bg/results/gate1_recon_results.json"
DEP_RANK = BG / "analysis/bg/results/gate1_recon_ranking.csv"
VENDORED = Path("docs/submission/plosone/figures/bg_results/layer2_results_Human_Macaque.json")
OUT = Path("data/redteam_gate2/hmba")
CHUNK = 50_000
LN2 = np.log(2.0)


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


bg = load("bg_common", BG / "analysis/bg/bg_common.py")


def stream():
    cl = pd.read_parquet(LABELS)
    with h5py.File(H5AD, "r") as f:
        def cat(col):
            g = f["obs"][col]
            cats = np.array([x.decode() if isinstance(x, bytes) else x for x in g["categories"][:]], dtype=object)
            return cats[g["codes"][:]]
        hlab = pd.Series(cat("cell_barcode")).astype(str).values + "-" + pd.Series(cat("barcoded_cell_sample_label")).astype(str).values
        assert np.array_equal(hlab, cl["cell_label"].values), "cell_labels.parquet is not aligned to the h5ad rows"
        genes_id = np.array([x.decode() for x in f["var"]["gene_identifier"][:]])
        genes_sym = np.array([x.decode() for x in f["var"]["gene_symbol"][:]])
        donors = np.array(sorted(cl["donor_label"].astype(str).unique()))
        groups = np.array(sorted(cl["group"].astype(str).unique()))
        nD, nG, G = len(donors), len(groups), len(genes_id)
        codes = (cl["donor_label"].astype(str).map({d: i for i, d in enumerate(donors)}).values.astype(np.int64) * nG
                 + cl["group"].astype(str).map({g: i for i, g in enumerate(groups)}).values.astype(np.int64))
        acc_n = np.zeros((nD * nG, G))
        acc_c = np.zeros((nD * nG, G))
        count = np.bincount(codes, minlength=nD * nG).astype(np.int64)
        X = f["X"]
        ip = X["indptr"][:]
        n = len(ip) - 1
        t0 = time.time()
        for s in range(0, n, CHUNK):
            e = min(s + CHUNK, n)
            a, b = ip[s], ip[e]
            data = X["data"][a:b].astype(np.float64)
            idx = X["indices"][a:b]
            ptr = ip[s:e + 1] - a
            oh = sp.csr_matrix((np.ones(e - s), (codes[s:e], np.arange(e - s))), shape=(nD * nG, e - s))
            for acc, vals in ((acc_n, data), (acc_c, np.log1p(np.expm1(data * LN2) / 100.0))):
                P = (oh @ sp.csr_matrix((vals, idx, ptr), shape=(e - s, G))).tocsr()
                rows = np.unique(P.nonzero()[0])
                acc[rows] += P[rows].toarray()
            if (s // CHUNK) % 5 == 0:
                print(f"  {e:,}/{n:,}  {time.time() - t0:5.0f}s", flush=True)
    return dict(acc_native=acc_n, acc_converted=acc_c, count=count, donors=donors, groups=groups,
                donor_species=np.array([bg.species_of(d) for d in donors]), genes_id=genes_id, genes_sym=genes_sym,
                nD=np.int64(nD), nG=np.int64(nG)), round(time.time() - t0, 1)


def run_T1(pb_like):
    """gate1_layer1.run_T1, on a pseudobulk dict with the deposit's schema."""
    hc, hn = bg.centroids_for(pb_like, "Human", min_cells=100)
    mc, mn = bg.centroids_for(pb_like, "Macaque", min_cells=100)
    shared = sorted(set(hc.index) & set(mc.index))
    with contextlib.redirect_stdout(io.StringIO()):
        h_pca, m_pca, pca, cts = pca_reduce_centroids(hc.loc[shared], mc.loc[shared], 0.95)
        res = procrustes_align(h_pca, m_pca)
        p, null = permutation_test(h_pca, m_pca, n_permutations=10000, seed=42)
        resid = compute_residual_vectors(res, cts)
    k = int(h_pca.shape[1])
    return ({"n": len(cts), "k": k, "variance_retained": float(np.cumsum(pca.explained_variance_ratio_)[k - 1]),
             "obs_distance": float(res.distance), "null_median": float(np.median(null)),
             "obs_null_ratio": float(res.distance / np.median(null)), "p_value": float(p)},
            {ct: float(np.linalg.norm(v)) for ct, v in resid.items()},
            {t: [int(hn[t]), int(mn[t])] for t in shared})


def pb_view(d, key):
    return dict(acc=d[key], count=d["count"], donors=d["donors"], groups=d["groups"], donor_species=d["donor_species"],
                genes_id=d["genes_id"], genes_sym=d["genes_sym"], nD=int(d["nD"]), nG=int(d["nG"]))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    d, secs = stream()
    np.savez(OUT / "pseudobulk_gate2.npz", **d)
    out = {"stream_seconds": secs, "cells": int(d["count"].sum())}
    # (i) data-level against the deposit's pseudobulk_recon.npz
    dep = bg.load_pb(str(DEP_PB))
    assert list(dep["donors"]) == list(d["donors"]) and list(dep["groups"]) == list(d["groups"])
    diff = np.abs(d["acc_native"] - dep["acc"])
    out["i_data"] = {"counts_identical": bool(np.array_equal(dep["count"], d["count"])),
                     "max_abs_diff": float(diff.max()),
                     "max_rel_diff": float((diff / np.maximum(np.abs(dep["acc"]), 1.0)).max()),
                     "note": "deposit acc stored as float32; ours float64"}
    # (ii) deposit statistic, native space
    t1, mags, counts = run_T1(pb_view(d, "acc_native"))
    dep_t1 = json.load(open(DEP_T1))["T1"]
    dep_rank = pd.read_csv(DEP_RANK).set_index("cell_type")["residual_mag"]
    vend = json.load(open(VENDORED))
    vend_n = {x["cell_type"]: [x["n_ref"], x["n_tgt"]] for x in vend["per_type_n"]}
    same_types = sorted(vend_n) == sorted(counts)
    cdiff = max(abs(counts[t][j] - vend_n[t][j]) for t in counts for j in (0, 1)) if same_types else None
    mdiff = float(max(abs(mags[t] - dep_rank[t]) for t in mags)) if sorted(mags) == sorted(dep_rank.index) else None
    passed = bool(abs(t1["obs_null_ratio"] - 0.360) < 0.01 and t1["k"] == 37 and same_types and cdiff == 0)
    out["ii_native_T1"] = {"ours": t1, "deposit": dep_t1,
                           "abs_diff": {k: abs(t1[k] - dep_t1[k]) for k in ("obs_distance", "null_median", "obs_null_ratio", "p_value")},
                           "k_vendored_W0": vend["W0_unscaled"]["k"], "n_types_vendored": vend["n_types"],
                           "matched_types_identical_to_vendored": same_types, "per_type_count_max_abs_diff_vs_vendored": cdiff,
                           "residual_magnitude_max_abs_diff_vs_deposit": mdiff,
                           "deposit_tolerance": "|obs/null - 0.360| < 0.01 and k == 37 (gate1_layer1.py)", "passed": passed}
    # (iii) converted space, reported
    t1c, magsc, countsc = run_T1(pb_view(d, "acc_converted"))
    out["iii_converted_T1"] = {"ours": t1c, "matched_types_identical": sorted(countsc) == sorted(counts),
                               "per_type_residual_magnitudes": magsc}
    out["ii_native_T1"]["per_type_residual_magnitudes"] = mags
    out["ii_native_T1"]["per_type_counts"] = counts
    json.dump(out, open(HERE / "prep1_hmba.json", "w"), indent=1)
    print(json.dumps({"i": out["i_data"], "ii": {k: out["ii_native_T1"][k] for k in ("abs_diff", "matched_types_identical_to_vendored",
                     "per_type_count_max_abs_diff_vs_vendored", "residual_magnitude_max_abs_diff_vs_deposit", "passed")},
                      "ii_ours": t1, "iii": t1c}, indent=1))
    assert passed, "A4 gate failed"


if __name__ == "__main__":
    main()
