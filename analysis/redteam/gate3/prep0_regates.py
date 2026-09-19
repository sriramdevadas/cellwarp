"""Gate 3, data preparation: re-run the faithfulness gates on every local arm before reuse.

Gate 3 reuses, without refetching, the data Gate 1 and Gate 2 rebuilt. Each gate below is re-run from
the files on disk with the Gate 1 or Gate 2 script's own functions, imported unmodified. Nothing is
written back to gate1/ or gate2/, or to their data folders.

  Gate 1 centroid gates  data/redteam_gate1/{ts_primary_cells.h5ad, tms/tms_primary_cells.h5ad}:
                         35 centroids recomputed with compute_centroids and compared with the deposited
                         output/phase2/scaled_35types/centroids_{human,mouse}_35.csv, as
                         gate2/prep0_regate_cells.py does. Expected max |d| ~ 2.4e-7 (tolerance 1e-5);
                         each file's SHA-256 must equal the one Gate 2 recorded.
  A4 (HMBA)              A fresh streaming pass over aligned_log2_20250630.h5ad with
                         gate2/prep1_hmba.py's stream(), then its checks (i)-(iii). Expected: native
                         human-macaque obs/null within 1e-9 of 0.35982847 (the value Gate 2 recorded,
                         and the deposit's), k 37, matched types and counts identical to the vendored
                         JSON. The fresh sums are also compared with the cached
                         data/redteam_gate2/hmba/pseudobulk_gate2.npz, which Gate 3's HMBA analyses read.
  Jorstad (added check)  The five converted NeMO h5ads: G4's human-rhesus obs/null (39 types, log1p
                         CP10K, 10,000 permutations) recomputed with g4_phylogenetic_validity's own
                         jorstad_species() and std_fit(), against the value g4_phylogenetic_validity.json
                         stores (tolerance 1e-9).
The SHA-256 of every cached file Gate 3 reads is recorded, so later scripts can assert the same bytes.

Output: prep0_regates.json next to this script.

Usage (repo root):  python analysis/redteam/gate3/prep0_regates.py
"""
import contextlib, importlib.util, io, json, sys, time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, "src")
import anndata as ad  # noqa: E402
from cellwarp.procrustes import compute_centroids  # noqa: E402

HERE = Path(__file__).resolve().parent
G2 = HERE.parent / "gate2"
OUTJ = HERE / "prep0_regates.json"
A4_TOL = 1e-9


def load(name, path, quiet=True):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()) if quiet else contextlib.nullcontext():
        s.loader.exec_module(m)
    return m


regate = load("regate", G2 / "prep0_regate_cells.py")
p1 = load("prep1_hmba", G2 / "prep1_hmba.py")


def gate1_cells():
    rec = json.load(open(G2 / "prep0_regate_cells.json"))
    out = {}
    for species, (cells, dep_path, _) in regate.CELLS.items():
        t0 = time.time()
        adata = ad.read_h5ad(cells)
        with contextlib.redirect_stdout(io.StringIO()):
            cent = compute_centroids(adata)
        dep = pd.read_csv(dep_path, index_col=0)
        assert list(cent.index) == list(dep.index) and list(cent.columns) == list(dep.columns)
        diff = float(np.abs(cent.values - dep.values).max())
        sha = regate.sha256(cells)
        out[species] = {"cells_file": str(cells), "sha256": sha, "sha256_equals_gate2": sha == rec[species]["sha256"],
                        "n_cells": int(adata.n_obs), "n_types": int(len(dep)), "max_abs_diff": diff,
                        "gate2_recorded_max_abs_diff": rec[species]["max_abs_diff"],
                        "equals_gate2_recorded": diff == rec[species]["max_abs_diff"],
                        "tolerance": regate.GATE_TOL, "passed": bool(diff <= regate.GATE_TOL and sha == rec[species]["sha256"]),
                        "seconds": round(time.time() - t0, 1)}
        print(f"gate1 {species}: max |d| {diff:.4e} (Gate 2 {rec[species]['max_abs_diff']:.4e}), "
              f"sha256 same {sha == rec[species]['sha256']}", flush=True)
    return out


def a4():
    d, secs = p1.stream()
    rec = json.load(open(G2 / "prep1_hmba.json"))
    out = {"stream_seconds": secs, "cells": int(d["count"].sum())}
    dep = p1.bg.load_pb(str(p1.DEP_PB))
    assert list(dep["donors"]) == list(d["donors"]) and list(dep["groups"]) == list(d["groups"])
    diff = np.abs(d["acc_native"] - dep["acc"])
    out["i_data"] = {"counts_identical": bool(np.array_equal(dep["count"], d["count"])), "max_abs_diff": float(diff.max()),
                     "max_rel_diff": float((diff / np.maximum(np.abs(dep["acc"]), 1.0)).max())}
    t1, mags, counts = p1.run_T1(p1.pb_view(d, "acc_native"))
    dep_t1 = json.load(open(p1.DEP_T1))["T1"]
    vend = json.load(open(p1.VENDORED))
    vend_n = {x["cell_type"]: [x["n_ref"], x["n_tgt"]] for x in vend["per_type_n"]}
    same_types = sorted(vend_n) == sorted(counts)
    cdiff = max(abs(counts[t][j] - vend_n[t][j]) for t in counts for j in (0, 1)) if same_types else None
    g2_on = rec["ii_native_T1"]["ours"]["obs_null_ratio"]
    passed = bool(abs(t1["obs_null_ratio"] - g2_on) <= A4_TOL and abs(t1["obs_null_ratio"] - dep_t1["obs_null_ratio"]) <= A4_TOL
                  and t1["k"] == 37 and same_types and cdiff == 0)
    out["ii_native_T1"] = {"ours": t1, "gate2_recorded": rec["ii_native_T1"]["ours"], "deposit": dep_t1,
                           "abs_diff_obs_null_vs_gate2": abs(t1["obs_null_ratio"] - g2_on),
                           "abs_diff_obs_null_vs_deposit": abs(t1["obs_null_ratio"] - dep_t1["obs_null_ratio"]),
                           "matched_types_identical_to_vendored": same_types, "per_type_count_max_abs_diff_vs_vendored": cdiff,
                           "tolerance": A4_TOL, "passed": passed}
    t1c, _, countsc = p1.run_T1(p1.pb_view(d, "acc_converted"))
    out["iii_converted_T1"] = {"ours": t1c, "gate2_recorded": rec["iii_converted_T1"]["ours"],
                               "abs_diff_obs_null_vs_gate2": abs(t1c["obs_null_ratio"] - rec["iii_converted_T1"]["ours"]["obs_null_ratio"])}
    cached = np.load("data/redteam_gate2/hmba/pseudobulk_gate2.npz", allow_pickle=True)
    out["cached_pseudobulk_gate2"] = {
        "max_abs_diff_native": float(np.abs(cached["acc_native"] - d["acc_native"]).max()),
        "max_abs_diff_converted": float(np.abs(cached["acc_converted"] - d["acc_converted"]).max()),
        "counts_identical": bool(np.array_equal(cached["count"], d["count"])),
        "labels_identical": bool(all(np.array_equal(cached[k], d[k]) for k in ("donors", "groups", "donor_species", "genes_id", "genes_sym")))}
    print(f"A4: native obs/null {t1['obs_null_ratio']!r} (Gate 2 {g2_on!r}; |d| {out['ii_native_T1']['abs_diff_obs_null_vs_gate2']:.2e}), "
          f"k {t1['k']}, passed {passed}; cached sums |d| {out['cached_pseudobulk_gate2']['max_abs_diff_native']:.2e} / "
          f"{out['cached_pseudobulk_gate2']['max_abs_diff_converted']:.2e}", flush=True)
    return out


def jorstad_check():
    g4 = load("g4", G2 / "g4_phylogenetic_validity.py")
    rec = json.load(open(G2 / "g4_phylogenetic_validity.json"))["jorstad"]["primary_39__log1p_cp10k"]
    types = rec["types"]
    stored = {p["pair"]: p for p in rec["pairs"]}["human-rhesus"]
    cent = {}
    for s in ("human", "rhesus"):
        d = g4.jorstad_species(s, types, "log1p_cp10k")
        total = np.vstack([sum(d["td"][(t, x)] for x in d["donors"]) for t in types])
        total_n = np.array([sum(d["tdn"][(t, x)] for x in d["donors"]) for t in types], float)
        cent[s], genes = total / total_n[:, None], d["genes"]
    fit = g4.std_fit(cent["human"], cent["rhesus"], types, genes)
    dd = abs(fit["obs_null"] - stored["obs_null"])
    print(f"Jorstad human-rhesus obs/null {fit['obs_null']!r} (G4 {stored['obs_null']!r}; |d| {dd:.2e})", flush=True)
    return {"pair": "human-rhesus", "n_types": len(types), "space": "log1p_cp10k", "obs_null": fit["obs_null"],
            "g4_stored": stored["obs_null"], "abs_diff": dd, "pca_k": fit["pca_k"], "g4_pca_k": stored["pca_k"],
            "tolerance": A4_TOL, "passed": bool(dd <= A4_TOL and fit["pca_k"] == stored["pca_k"])}


def main():
    t0 = time.time()
    res = {"gate1_centroids": gate1_cells()}
    res["a4_hmba"] = a4()
    res["jorstad_added_check"] = jorstad_check()
    files = ["data/redteam_gate2/hmba/pseudobulk_gate2.npz", "data/redteam_gate2/hmba/strat_halves.npz",
             *[f"data/redteam_gate2/jorstad/{s}.h5ad" for s in ("human", "chimp", "gorilla", "rhesus", "marmoset")]]
    res["sha256"] = {f: regate.sha256(f) for f in files}
    res["all_passed"] = bool(all(v["passed"] for v in res["gate1_centroids"].values()) and res["a4_hmba"]["ii_native_T1"]["passed"]
                             and res["a4_hmba"]["cached_pseudobulk_gate2"]["max_abs_diff_native"] == 0.0
                             and res["a4_hmba"]["cached_pseudobulk_gate2"]["max_abs_diff_converted"] == 0.0
                             and res["a4_hmba"]["cached_pseudobulk_gate2"]["counts_identical"]
                             and res["jorstad_added_check"]["passed"])
    res["runtime_sec"] = round(time.time() - t0, 1)
    json.dump(res, open(OUTJ, "w"), indent=1)
    print(f"all passed: {res['all_passed']}  [{res['runtime_sec']}s]")
    assert res["all_passed"]


if __name__ == "__main__":
    main()
