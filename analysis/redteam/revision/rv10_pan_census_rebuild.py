"""RV10: pan-Census from raw counts (PLAN.md, brief 5).

Design (PLAN.md).
1. Download the 15 files of data/replication/pan_census_manifest.csv. For each: size, and by content what X
   holds and whether a raw matrix exists and holds counts.
2. Reproduction. Run the deposited selection and normalization (02_run_replication.py, on X as it comes) for two
   file sets: all 15, and the files at or under the downloader's 5 GB limit. A set reproduces the deposit if it
   gives 41,857 human and 41,226 mouse cells, 22 types, and obs/null within 0.001 of 0.811.
3. Corrected run. The same cells as the reproducing set, with counts taken from the raw matrix wherever X is not
   counts, normalized once. If no set reproduces, use all 15 files and label the result a rebuild, not a
   correction of the same cells. Save the 22 centroids in gene space.
4. From the corrected centroids: obs/null and p; per-type residuals; the ranking correlation with the primary at
   matched n, as V8 computes it; the alternative measures, as 1b computes them, with intervals. State the gene
   space used.

How the deposited script is used (analysis/census_replication/02_run_replication.py, imported, not edited).
  - Its constants (TARGET_TYPES, MOUSE_FILES, HUMAN_FILES, RANDOM_SEED, MAX_CELLS, MIN_CELLS) and its function
    filter_orthologs() (lines 174-249) are used unchanged, as are cellwarp.procrustes.compute_centroids,
    pca_reduce_centroids, procrustes_align, permutation_test and compute_residual_vectors.
  - load_and_filter() (lines 72-103) and process_species() (106-171) are mirrored, because as written they bring
    every matching cell of a file into memory (with its raw matrix) before subsampling, which the two large files
    do not allow under the memory rule. The mirror computes the same masks from obs (88-92), makes the same draws
    from the same generator in the same file and type order (108-145), and then reads only the selected rows from
    the backed file. main() lines 271-311 are mirrored (shared types, ortholog filter, normalize_total(1e4) and
    log1p, centroids, PCA, Procrustes, permutation test with the function's defaults, residuals) and 320-328
    (the deposited ranking correlation with the primary's 35-type residuals).
  - "The files at or under the downloader's 5 GB limit": 02d_download_h5ad.py line 76-79 computes
    size_gb = bytes / 1e9 and skips a file when size_gb > 5. The same test is applied to the downloaded sizes.
    A skipped file is absent from the cache, and 02_run_replication.py lines 114-116 pass over an absent file.
  - Step 4: analysis/redteam/gate1/followup/v8_matched_n_reruns.py (rerun, fisher) and
    analysis/redteam/gate1/gate1_genespace_concordance.py (load_primary, divergences, rho_ci) are imported and
    their functions called.

Stages (repo root):
  P=analysis/redteam/revision/rv10_pan_census_rebuild.py
  .venv/bin/python -I -B $P inspect-all 3     (per file: sha256, size, X and raw.X by content)
  .venv/bin/python -I -B $P select            (the deposited selection for both file sets, from obs)
  .venv/bin/python -I -B $P fetch-all 3       (the selected rows of X and raw.X)
  .venv/bin/python -I -B $P analyze           (reproduction, corrected run, step 4; writes the JSON)
Outputs: rv10_pan_census_rebuild.json, rv10_pan_census_centroids_human_corrected.csv and
rv10_pan_census_centroids_mouse_corrected.csv beside this script.
"""
import sys

sys.dont_write_bytecode = True
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import contextlib
import csv
import io
import json
import os
import time

import numpy as np
import pandas as pd

from brief5_common import (DATA, REV, ROOT, backed_rows, counts_check_array, dump_json, file_sha256_text,
                           h5ad_matrix_check, load_script, log, peak_rss_bytes, run_workers, sha256_file,
                           start_watchdog)

OUT = DATA / "rv10"
H5 = OUT / "h5ad"
PARTS = OUT / "parts"
SEL = OUT / "selection"
ROWS = OUT / "rows"
JSON_PATH = REV / "rv10_pan_census_rebuild.json"
CENT_H = REV / "rv10_pan_census_centroids_human_corrected.csv"
CENT_M = REV / "rv10_pan_census_centroids_mouse_corrected.csv"
DEP_SCRIPT = "analysis/census_replication/02_run_replication.py"
DEP_RESULTS = ROOT / "analysis/census_replication/replication_results.json"
SETS = ("all_15", "at_or_under_5GB")


def dep02():
    return load_script(DEP_SCRIPT, "dep02_pan_census")


def manifest():
    return {r["dataset_id"]: r for r in csv.DictReader(open(ROOT / "data/replication/pan_census_manifest.csv"))}


def registry():
    return {Path(r["path"]).name: r for r in json.load(open(OUT / "downloads.json"))}


def all_files(m):
    return [("mouse", f) for f in m.MOUSE_FILES] + [("human", f) for f in m.HUMAN_FILES]


# =========================================================================== 1. by content
def stage_inspect(k, n):
    import anndata as ad
    import h5py
    start_watchdog(f"RV10 inspect {k}/{n}")
    PARTS.mkdir(parents=True, exist_ok=True)
    m = dep02()
    man, reg = manifest(), registry()
    for j, (species, fname) in enumerate(all_files(m)):
        out_path = PARTS / f"inspect_{fname[:-5]}.json"
        if j % n != k or (out_path.exists() and not os.environ.get("RV10_FORCE")):
            continue
        t0 = time.time()
        rec = reg[fname]
        path = Path(rec["path"])
        sha_ok = bool(sha256_file(path) == rec["sha256"])
        ds = man[fname[:-5]]
        info = {"file": fname, "species": species, "dataset_title": ds["dataset_title"],
                "dataset_version_id": ds["dataset_version_id"], "download": rec, "sha256_verified": sha_ok,
                "bytes": rec["bytes"], "size_GB_as_02d_computes_it": rec["bytes"] / 1e9,
                "above_5GB_limit_of_02d": bool(rec["bytes"] / 1e9 > 5)}
        with h5py.File(path, "r") as f:
            info["top_level_groups"] = sorted(f.keys())
            info["raw_exists"] = bool("raw" in f and "X" in f["raw"])
            info["layers"] = sorted(f["layers"].keys()) if "layers" in f else []
            info["uns_schema_version"] = None
            if "uns" in f and "schema_version" in f["uns"]:
                v = f["uns"]["schema_version"][()]
                info["uns_schema_version"] = v.decode() if isinstance(v, bytes) else str(v)
        info["X"] = h5ad_matrix_check(path, "X", f"X of {fname}")
        info["raw_X"] = h5ad_matrix_check(path, "raw/X", f"raw.X of {fname}") if info["raw_exists"] else None
        a = ad.read_h5ad(path, backed="r")
        info["n_obs"], info["n_vars"] = int(a.n_obs), int(a.n_vars)
        info["manifest_total_cell_count"] = int(ds["dataset_total_cell_count"])
        info["obs_columns_the_script_tests"] = {c: bool(c in a.obs.columns) for c in ("cell_type", "is_primary_data", "disease")}
        info["var_index_head"] = [str(x) for x in a.var_names[:3]]
        info["var_columns"] = [str(c) for c in a.var.columns]
        info["feature_is_filtered_true"] = int(a.var["feature_is_filtered"].astype(bool).sum()) if "feature_is_filtered" in a.var.columns else None
        if info["raw_exists"]:
            info["raw_var_names_equal_var_names_in_order"] = bool(list(a.raw.var_names) == list(a.var_names))
            info["raw_shape"] = [int(x) for x in a.raw.shape]
            # what X holds, against raw, on a sample of cells
            rng = np.random.default_rng(42)
            samp = np.sort(rng.choice(a.n_obs, size=min(1000, a.n_obs), replace=False))
            Xs = backed_rows(a, samp).astype(np.float64).tocsr()
            Rs = backed_rows(a, samp, use_raw=True).astype(np.float64).tocsr()
            tot = np.asarray(Rs.sum(axis=1)).ravel()
            spread, scale, sum_expm1 = [], [], []
            spread_b = {"2": [], "10": []}
            scale_b = {"2": [], "10": []}
            for i in range(Xs.shape[0]):
                xa, xb = Xs.indptr[i], Xs.indptr[i + 1]
                if xb - xa < 2 or tot[i] <= 0:
                    continue
                xr = Xs.data[xa:xb]
                rr = np.asarray(Rs[i, Xs.indices[xa:xb]].todense()).ravel()
                ok = rr > 0
                if ok.sum() < 2:
                    continue
                ratio = np.expm1(np.minimum(xr[ok], 700)) / rr[ok]
                spread.append(float((ratio.max() - ratio.min()) / np.median(ratio)))
                scale.append(float(np.median(ratio) * tot[i]))
                sum_expm1.append(float(np.expm1(np.minimum(xr, 700)).sum()))
                for base in ("2", "10"):                     # the same test for log2(1 + .) and log10(1 + .)
                    rb = (np.power(float(base), np.minimum(xr[ok], 300)) - 1.0) / rr[ok]
                    spread_b[base].append(float((rb.max() - rb.min()) / np.median(rb)))
                    scale_b[base].append(float(np.median(rb) * tot[i]))
            pct = lambda v: [float(x) for x in np.percentile(v, [0, 1, 50, 99, 100])] if len(v) else None
            med = {"e": float(np.median(spread)) if spread else None,
                   "2": float(np.median(spread_b["2"])) if spread_b["2"] else None,
                   "10": float(np.median(spread_b["10"])) if spread_b["10"] else None}
            best = min((k for k in med if med[k] is not None), key=lambda k: med[k], default=None)
            if best is not None and med[best] < 1e-3:
                tgt = np.median(scale if best == "e" else scale_b[best])
                reading = (f"X = log base {best} of (1 + count x a per-cell factor); the factor times the cell's raw total has "
                           f"median {tgt:,.0f}")
            else:
                reading = ("no per-cell scaling of the counts followed by log(1 + .) in base e, 2 or 10 reproduces X: within a "
                           "cell the ratio of the back-transformed X to the count is not one constant")
            info["X_against_raw_on_a_sample"] = {
                "cells_sampled": int(len(samp)), "seed": 42, "cells_compared": len(spread),
                "stored_values_X_and_raw_in_the_sample": [int(Xs.nnz), int(Rs.nnz)],
                "percentiles": "min, 1, 50, 99, max",
                "relative_spread_within_a_cell_of_expm1_x_over_count": pct(spread),
                "implied_target_sum_median_ratio_times_raw_cell_total": pct(scale),
                "relative_spread_within_a_cell_base_2": pct(spread_b["2"]),
                "relative_spread_within_a_cell_base_10": pct(spread_b["10"]),
                "median_relative_spread_by_base": med,
                "sum_of_expm1_x_per_cell": pct(sum_expm1), "raw_cell_total": pct(tot),
                "what_X_holds": reading,
                "how_read": "if the within-cell spread is near 0, X = log(1 + count x a per-cell factor) in that base; the factor "
                            "times the cell's raw total is the target sum the depositor normalized to"}
        info["counts_source_for_the_corrected_run"] = (
            "X" if info["X"]["counts_check"]["is_counts_by_rule"] else
            ("raw.X" if info["raw_X"] and info["raw_X"]["counts_check"]["is_counts_by_rule"] else "none"))
        info["seconds"] = round(time.time() - t0, 1)
        a.file.close()
        dump_json(info, out_path)
        log(f"inspect {fname[:8]} ({species}): X counts {info['X']['counts_check']['is_counts_by_rule']}, "
            f"raw exists {info['raw_exists']}, raw counts "
            f"{None if not info['raw_X'] else info['raw_X']['counts_check']['is_counts_by_rule']}, {info['seconds']} s")


# =========================================================================== 2. the deposited selection, from obs
def stage_select():
    import anndata as ad
    start_watchdog("RV10 select")
    SEL.mkdir(parents=True, exist_ok=True)
    m = dep02()
    reg = registry()
    obs_cache, sizes = {}, {}
    for species, fname in all_files(m):
        a = ad.read_h5ad(reg[fname]["path"], backed="r")
        cols = [c for c in a.obs.columns]
        ct_col = "cell_type" if "cell_type" in cols else None                              # lines 77-83
        if ct_col is None:
            for col in cols:
                if "cell_type" in col.lower():
                    ct_col = col
                    break
        keep = [c for c in (ct_col, "is_primary_data", "disease") if c is not None and c in cols]
        obs_cache[fname] = (a.obs[keep].copy(), ct_col, int(a.n_obs))
        sizes[fname] = reg[fname]["bytes"]
        a.file.close()
    present = {"all_15": {f for _, f in all_files(m)},
               "at_or_under_5GB": {f for _, f in all_files(m) if not sizes[f] / 1e9 > 5}}   # 02d lines 76-79
    summary = {}
    for set_name in SETS:
        summary[set_name] = {"files_present": sorted(present[set_name]),
                             "files_absent": sorted({f for _, f in all_files(m)} - present[set_name])}
        for species, files in (("mouse", m.MOUSE_FILES), ("human", m.HUMAN_FILES)):
            rng = np.random.default_rng(m.RANDOM_SEED)                                      # line 108
            type_cells = {}                                                                 # line 109
            per_file = []
            for order, fname in enumerate(files, 1):                                        # line 112
                rec = {"file": fname, "read_order": order, "bytes": sizes[fname]}
                if fname not in present[set_name]:                                          # lines 114-116
                    rec["status"] = "MISSING (absent from this set)"
                    per_file.append(rec)
                    continue
                obs, ct_col, n_obs = obs_cache[fname]
                if ct_col is None:                                                          # lines 83-85
                    rec["status"] = "no cell_type column"
                    per_file.append(rec)
                    continue
                mask = obs[ct_col].isin(m.TARGET_TYPES).to_numpy()                          # line 88
                if "is_primary_data" in obs.columns:
                    mask = mask & (obs["is_primary_data"] == True).to_numpy()               # lines 89-90
                if "disease" in obs.columns:
                    mask = mask & (obs["disease"] == "normal").to_numpy()                   # lines 91-92
                n_match = int(mask.sum())                                                   # line 94
                rec.update({"cells_in_file": n_obs, "matching_cells": n_match})
                if n_match == 0:                                                            # lines 95-96, 120-122
                    rec["status"] = "0 matching cells"
                    per_file.append(rec)
                    continue
                filt_rows = np.where(mask)[0]                                               # the rows of adata[mask]
                ct_filt = obs[ct_col].astype(str).to_numpy()[filt_rows]
                indices, per_type, draws = [], {}, 0
                for ct in m.TARGET_TYPES:                                                   # line 126
                    ct_idx = np.where(ct_filt == ct)[0]                                     # lines 127-128
                    n_avail = len(ct_idx)
                    if n_avail == 0:
                        continue
                    already = type_cells.get(ct, 0)                                         # line 133
                    needed = min(n_avail, m.MAX_CELLS - already)                            # line 134
                    if needed <= 0:
                        continue
                    if n_avail > needed:
                        sel = rng.choice(ct_idx, size=needed, replace=False)                # line 139
                        sel.sort()                                                          # line 140
                        draws += 1
                    else:
                        sel = ct_idx                                                        # line 142
                    indices.extend(sel.tolist())                                            # line 144
                    type_cells[ct] = already + len(sel)                                     # line 145
                    per_type[ct] = {"available": int(n_avail), "selected": int(len(sel))}
                rows = filt_rows[np.asarray(indices, dtype=np.int64)] if indices else np.zeros(0, dtype=np.int64)
                labels = ct_filt[np.asarray(indices, dtype=np.int64)] if indices else np.zeros(0, dtype=object)
                np.save(SEL / f"{set_name}__{fname[:-5]}__rows.npy", rows)
                np.save(SEL / f"{set_name}__{fname[:-5]}__types.npy", np.asarray(labels, dtype=str))
                rec.update({"status": "selected" if len(rows) else "0 selected", "selected_cells": int(len(rows)),
                            "types_selected": len(per_type), "random_draws": draws, "per_type": per_type})
                per_file.append(rec)
            summary[set_name][species] = {"per_file": per_file, "type_cells": type_cells,
                                          "selected_total": int(sum(type_cells.values()))}
            log(f"select {set_name} {species}: {summary[set_name][species]['selected_total']:,} cells selected")
    for species, files in (("mouse", m.MOUSE_FILES), ("human", m.HUMAN_FILES)):
        same = all(
            np.array_equal(np.load(SEL / f"all_15__{f[:-5]}__rows.npy"), np.load(SEL / f"at_or_under_5GB__{f[:-5]}__rows.npy"))
            if (SEL / f"all_15__{f[:-5]}__rows.npy").exists() and (SEL / f"at_or_under_5GB__{f[:-5]}__rows.npy").exists()
            else (not (SEL / f"all_15__{f[:-5]}__rows.npy").exists() and not (SEL / f"at_or_under_5GB__{f[:-5]}__rows.npy").exists())
            for f in files)
        summary[f"{species}_selection_identical_in_both_sets"] = bool(same)
    dump_json(summary, SEL / "selection.json")


# =========================================================================== the selected rows of X and raw.X
def stage_fetch(k, n):
    import anndata as ad
    import scipy.sparse as sp
    start_watchdog(f"RV10 fetch {k}/{n}")
    ROWS.mkdir(parents=True, exist_ok=True)
    m = dep02()
    reg = registry()
    for j, (species, fname) in enumerate(all_files(m)):
        stem = fname[:-5]
        done = ROWS / f"{stem}__done.json"
        if j % n != k or done.exists():
            continue
        rows_sets = [np.load(p) for p in sorted(SEL.glob(f"*__{stem}__rows.npy"))]
        if not rows_sets or sum(len(r) for r in rows_sets) == 0:
            dump_json({"file": fname, "rows": 0}, done)
            continue
        union = np.unique(np.concatenate(rows_sets))
        t0 = time.time()
        a = ad.read_h5ad(reg[fname]["path"], backed="r")
        X = backed_rows(a, union)
        sp.save_npz(ROWS / f"{stem}__X.npz", sp.csr_matrix(X))
        has_raw = a.raw is not None
        if has_raw:
            R = backed_rows(a, union, use_raw=True)
            assert list(a.raw.var_names) == list(a.var_names)
            sp.save_npz(ROWS / f"{stem}__raw.npz", sp.csr_matrix(R))
        np.save(ROWS / f"{stem}__union_rows.npy", union)
        pd.Series(list(a.var_names)).to_csv(ROWS / f"{stem}__var_names.csv", index=False, header=False)
        info = {"file": fname, "rows": int(len(union)), "X_dtype": str(X.dtype), "X_stored_values": int(X.nnz),
                "raw_read": bool(has_raw), "raw_stored_values": int(R.nnz) if has_raw else None,
                "seconds": round(time.time() - t0, 1), "peak_rss_bytes": peak_rss_bytes()}
        a.file.close()
        dump_json(info, done)
        log(f"fetch {stem[:8]} ({species}): {len(union):,} rows, {info['seconds']} s")


def stage_all(stage, n):
    cmds = [[sys.executable, "-I", "-B", str(Path(__file__).resolve()), stage, f"{k}/{n}"] for k in range(n)]
    r = run_workers(cmds, f"rv10_{stage}", OUT / "logs")
    PARTS.mkdir(parents=True, exist_ok=True)
    dump_json(r, PARTS / f"{stage}_workers.json")
    log(f"{stage}: {r}")
    if any(rc != 0 for rc in r["returncodes"]):
        sys.exit(1)


# =========================================================================== 2-4. pipeline
def build_species(m, set_name, species, files, source, counts_source):
    """The merged AnnData the script's process_species() returns, for one set and one species.
    source "X": X as it comes. source "counts": raw.X where X is not counts, X where it is."""
    import anndata as ad
    import scipy.sparse as sp
    adatas, used = [], []
    for fname in files:
        stem = fname[:-5]
        rp = SEL / f"{set_name}__{stem}__rows.npy"
        if not rp.exists():
            continue
        rows = np.load(rp)
        if len(rows) == 0:
            continue
        types = np.load(SEL / f"{set_name}__{stem}__types.npy")
        union = np.load(ROWS / f"{stem}__union_rows.npy")
        which = "X" if (source == "X" or counts_source[fname] == "X") else "raw"
        assert source == "X" or counts_source[fname] in ("X", "raw.X"), (fname, counts_source[fname])
        M = sp.load_npz(ROWS / f"{stem}__{which}.npz").tocsr()
        pos = np.searchsorted(union, rows)
        assert np.array_equal(union[pos], rows)
        var_names = pd.read_csv(ROWS / f"{stem}__var_names.csv", header=None)[0].astype(str).tolist()
        obs = pd.DataFrame({"cell_type": pd.Categorical(types)}, index=[f"{stem[:8]}_{r}" for r in rows])
        sub = ad.AnnData(X=M[pos], obs=obs, var=pd.DataFrame(index=pd.Index(var_names)))   # adata[indices].copy(), line 148
        adatas.append(sub)
        used.append({"file": fname, "cells": int(len(rows)), "matrix": which})
    merged = ad.concat(adatas, join="inner")                                             # line 162
    merged.obs["cell_type"] = merged.obs["cell_type"].astype(str)
    return merged, used


def pipeline(m, set_name, source, counts_source, type_cells):
    """main() lines 264-311 and 320-328, mirrored."""
    import scanpy as sc
    from cellwarp.procrustes import (compute_centroids, compute_residual_vectors, pca_reduce_centroids,
                                     permutation_test, procrustes_align)
    from scipy.stats import spearmanr
    primary = pd.read_csv(m.PRIMARY_PATH)                                                # line 257
    plookup = {r["cell_type"]: r["residual_magnitude"] for _, r in primary.iterrows()}   # line 258
    ortho = pd.read_csv(m.ORTHO_PATH)                                                    # line 259
    mouse, used_m = build_species(m, set_name, "mouse", m.MOUSE_FILES, source, counts_source)   # line 264
    human, used_h = build_species(m, set_name, "human", m.HUMAN_FILES, source, counts_source)   # line 268
    m_counts, h_counts = type_cells["mouse"], type_cells["human"]
    assert {k: int(v) for k, v in mouse.obs["cell_type"].value_counts().items()} == {k: v for k, v in m_counts.items() if v}
    assert {k: int(v) for k, v in human.obs["cell_type"].value_counts().items()} == {k: v for k, v in h_counts.items() if v}
    merged_shapes = {"mouse": list(mouse.shape), "human": list(human.shape)}
    shared = sorted(ct for ct in m.TARGET_TYPES
                    if m_counts.get(ct, 0) >= m.MIN_CELLS and h_counts.get(ct, 0) >= m.MIN_CELLS)   # lines 271-272
    mouse = mouse[mouse.obs["cell_type"].isin(shared)].copy()                            # line 274
    human = human[human.obs["cell_type"].isin(shared)].copy()                            # line 275
    per_file_after = {"mouse": {k: int(v) for k, v in mouse.obs_names.str.slice(0, 8).value_counts().items()},
                      "human": {k: int(v) for k, v in human.obs_names.str.slice(0, 8).value_counts().items()}}
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        hf, mf, ngenes = m.filter_orthologs(human, mouse, ortho)                         # line 279 (unchanged function)
    pre_norm = {"human": counts_check_array("human matrix entering normalize_total", hf.X.data),
                "mouse": counts_check_array("mouse matrix entering normalize_total", mf.X.data)}
    h_tot = np.asarray(hf.X.sum(axis=1)).ravel()
    m_tot = np.asarray(mf.X.sum(axis=1)).ravel()
    sc.pp.normalize_total(hf, target_sum=1e4); sc.pp.log1p(hf)                           # line 284
    sc.pp.normalize_total(mf, target_sum=1e4); sc.pp.log1p(mf)                           # line 285
    final_types = sorted(set(hf.obs["cell_type"].unique()) & set(mf.obs["cell_type"].unique()))   # line 287
    with contextlib.redirect_stdout(buf):
        hc = compute_centroids(hf); mc = compute_centroids(mf)                           # line 295
        hp, mp, pca, cell_types = pca_reduce_centroids(hc, mc)                           # line 298
        result = procrustes_align(hp, mp)                                                # line 301
        pval, null = permutation_test(hp, mp)                                            # line 304
        resids = compute_residual_vectors(result, cell_types)                            # line 307
    obs_null = result.distance / np.median(null)                                         # line 309
    rr = {ct: float(np.linalg.norm(resids[ct])) for ct in cell_types}                    # line 310
    sp_types = [ct for ct in cell_types if ct in plookup]                                # line 320
    comp = pd.DataFrame([{"cell_type": ct, "primary_residual": plookup[ct], "replication_residual": rr[ct]} for ct in sp_types])
    rho, rpval = spearmanr(comp["primary_residual"], comp["replication_residual"])       # line 328
    res = {"file_set": set_name, "matrix": source,
           "files_used": {"mouse": used_m, "human": used_h},
           "merged_shape_before_type_filter": merged_shapes,
           "cells_per_file_after_the_shared_type_filter_by_file_prefix": per_file_after,
           "n_cell_types": len(cell_types), "cell_types": cell_types, "shared_types_at_200_in_both": shared,
           "types_dropped_below_200": sorted(set(m.TARGET_TYPES) - set(shared)),
           "n_shared_genes": int(ngenes), "human_cells": int(hf.n_obs), "mouse_cells": int(mf.n_obs),
           "cells_per_type": {ct: [int((hf.obs["cell_type"] == ct).sum()), int((mf.obs["cell_type"] == ct).sum())] for ct in final_types},
           "matrix_entering_normalization": pre_norm,
           "row_total_before_normalization_percentiles_min_25_50_75_max":
               {"human": [float(x) for x in np.percentile(h_tot, [0, 25, 50, 75, 100])],
                "mouse": [float(x) for x in np.percentile(m_tot, [0, 25, 50, 75, 100])]},
           "procrustes": {"distance": float(result.distance), "distance_squared": float(result.distance_squared),
                          "scaling": float(result.scaling), "pca_components": int(pca.n_components_)},
           "permutation_test": {"p_value": float(pval), "n_permutations": int(len(null)),
                                "permuted_distances_at_or_below_observed": int(np.sum(null <= result.distance)),
                                "null_mean": float(np.mean(null)), "null_median": float(np.median(null)),
                                "null_std": float(np.std(null)), "obs_null_ratio": float(obs_null)},
           "ranking_correlation_with_the_35_type_primary_as_the_script_computes_it":
               {"spearman_rho": float(rho), "p_value": float(rpval), "n_types": len(sp_types)},
           "per_type_residuals": rr}
    return res, hc, mc


def stage_analyze():
    import scipy
    from scipy.stats import spearmanr
    start_watchdog("RV10 analyze", OUT / "rv10_stopped.json")
    t0 = time.time()
    m = dep02()
    dep = json.load(open(DEP_RESULTS))
    selection = json.load(open(SEL / "selection.json"))
    inspect = {f: json.load(open(PARTS / f"inspect_{f[:-5]}.json")) for _, f in all_files(m)}
    counts_source = {f: v["counts_source_for_the_corrected_run"] for f, v in inspect.items()}

    files_table = []
    for species, f in all_files(m):
        v = inspect[f]
        files_table.append({
            "species": species, "file": f, "dataset_title": v["dataset_title"], "bytes": v["bytes"],
            "above_5GB_limit_of_02d": v["above_5GB_limit_of_02d"], "cells": v["n_obs"], "genes": v["n_vars"],
            "X_storage": v["X"]["storage"], "X_dtype": v["X"]["dtype"],
            "X_share_integer": v["X"]["counts_check"]["share_integer_of_stored_nonzero"],
            "X_maximum": v["X"]["counts_check"]["maximum"], "X_is_counts": v["X"]["counts_check"]["is_counts_by_rule"],
            "raw_exists": v["raw_exists"],
            "raw_share_integer": v["raw_X"]["counts_check"]["share_integer_of_stored_nonzero"] if v["raw_X"] else None,
            "raw_maximum": v["raw_X"]["counts_check"]["maximum"] if v["raw_X"] else None,
            "raw_is_counts": v["raw_X"]["counts_check"]["is_counts_by_rule"] if v["raw_X"] else None,
            "what_X_holds": ("counts" if v["X"]["counts_check"]["is_counts_by_rule"]
                             else (v.get("X_against_raw_on_a_sample") or {}).get("what_X_holds", "not counts; no raw matrix to compare with")),
            "features_filtered_in_X": v.get("feature_is_filtered_true"),
            "counts_source_for_the_corrected_run": v["counts_source_for_the_corrected_run"]})

    # ---- 2. reproduction, both sets, X as it comes
    repro = {}
    cents_X = {}
    for s in SETS:
        tc = {sp: selection[s][sp]["type_cells"] for sp in ("mouse", "human")}
        r, hc, mc = pipeline(m, s, "X", counts_source, tc)
        r["criteria"] = {"human_cells_41857": bool(r["human_cells"] == 41857), "mouse_cells_41226": bool(r["mouse_cells"] == 41226),
                         "types_22": bool(r["n_cell_types"] == 22),
                         "obs_null_within_0.001_of_0.811": bool(abs(r["permutation_test"]["obs_null_ratio"] - dep["permutation_test"]["obs_null_ratio"]) <= 0.001),
                         "abs_difference_obs_null_from_deposited": abs(r["permutation_test"]["obs_null_ratio"] - dep["permutation_test"]["obs_null_ratio"]),
                         "same_cell_types_as_deposited": bool(r["cell_types"] == dep["cell_types"]),
                         "n_shared_genes_equal_deposited_12816": bool(r["n_shared_genes"] == dep["n_shared_genes"]),
                         "max_abs_difference_of_per_type_residuals_from_deposited": float(max(
                             abs(r["per_type_residuals"].get(k, np.nan) - v) for k, v in dep["per_type_residuals"].items()))
                             if set(r["per_type_residuals"]) == set(dep["per_type_residuals"]) else None}
        c = r["criteria"]
        r["reproduces_the_deposit"] = bool(c["human_cells_41857"] and c["mouse_cells_41226"] and c["types_22"]
                                           and c["obs_null_within_0.001_of_0.811"])
        repro[s] = r
        cents_X[s] = (hc, mc)
        log(f"reproduction {s}: human {r['human_cells']:,}, mouse {r['mouse_cells']:,}, {r['n_cell_types']} types, "
            f"obs/null {r['permutation_test']['obs_null_ratio']:.4f} -> reproduces: {r['reproduces_the_deposit']}")
    reproducing = [s for s in SETS if repro[s]["reproduces_the_deposit"]]

    out = {"test": "RV10", "title": "pan-Census from raw counts", "script": "analysis/redteam/revision/rv10_pan_census_rebuild.py",
           "date": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
           "deposited_script": {"path": DEP_SCRIPT, "sha256": file_sha256_text(DEP_SCRIPT),
                                "used_unchanged": "constants; filter_orthologs (lines 174-249)",
                                "mirrored": "load_and_filter 72-103, process_species 106-171, main 257-311 and 320-328"},
           "environment": {"python": sys.version.split()[0], "numpy": np.__version__, "pandas": pd.__version__, "scipy": scipy.__version__},
           "downloads": [inspect[f]["download"] for _, f in all_files(m)],
           "step1_files_by_content": files_table,
           "step1_detail_per_file": {f: {k: v for k, v in inspect[f].items() if k != "download"} for _, f in all_files(m)},
           "file_sets": {s: {"files_present": selection[s]["files_present"], "files_absent": selection[s]["files_absent"]} for s in SETS},
           "selection": {s: {sp: selection[s][sp] for sp in ("mouse", "human")} for s in SETS},
           "mouse_selection_identical_in_both_sets": selection["mouse_selection_identical_in_both_sets"],
           "human_selection_identical_in_both_sets": selection["human_selection_identical_in_both_sets"],
           "deposited": {"human_cells": dep["human_cells"], "mouse_cells": dep["mouse_cells"], "n_cell_types": dep["n_cell_types"],
                         "n_shared_genes": dep["n_shared_genes"], "obs_null_ratio": dep["permutation_test"]["obs_null_ratio"],
                         "p_value": dep["permutation_test"]["p_value"], "ranking_rho": dep["ranking_correlation"]["spearman_rho"],
                         "per_type_residuals": dep["per_type_residuals"], "source": "analysis/census_replication/replication_results.json"},
           "step2_reproduction": repro, "sets_that_reproduce_the_deposit": reproducing}
    if len(reproducing) > 1:
        out["stopped"] = "both file sets meet the reproduction criteria; PLAN.md does not say which is 'the reproducing set'"
        dump_json(out, JSON_PATH)
        sys.exit(2)
    if any(counts_source[f] == "none" for s in ([reproducing[0]] if reproducing else ["all_15"]) for f in selection[s]["files_present"]):
        out["stopped"] = "a file of the set has no matrix that is counts by the rule; the corrected run cannot take counts for it"
        dump_json(out, JSON_PATH)
        sys.exit(2)

    # ---- 3. corrected run
    use_set = reproducing[0] if reproducing else "all_15"
    label = ("a correction of the same cells (the set that reproduces the deposit)" if reproducing
             else "a rebuild from all 15 files, not a correction of the same cells (no set reproduces the deposit)")
    tc = {sp: selection[use_set][sp]["type_cells"] for sp in ("mouse", "human")}
    corr, hc, mc = pipeline(m, use_set, "counts", counts_source, tc)
    corr["label"] = label
    corr["replicates_p_below_0.05"] = bool(corr["permutation_test"]["p_value"] < 0.05)
    hc.to_csv(CENT_H)
    mc.to_csv(CENT_M)
    corr["centroid_tables"] = {"human": {"path": "analysis/redteam/revision/rv10_pan_census_centroids_human_corrected.csv",
                                         "shape": list(hc.shape), "sha256": sha256_file(CENT_H)},
                               "mouse": {"path": "analysis/redteam/revision/rv10_pan_census_centroids_mouse_corrected.csv",
                                         "shape": list(mc.shape), "sha256": sha256_file(CENT_M)},
                               "gene_space": f"{hc.shape[1]:,} shared 1:1 orthologs, human Ensembl ids, the script's filter_orthologs()"}
    same_types = bool(corr["cell_types"] == dep["cell_types"])
    corr["per_type_residual_differences_from_deposited"] = (
        {ct: corr["per_type_residuals"][ct] - dep["per_type_residuals"][ct] for ct in dep["per_type_residuals"]} if same_types else None)
    corr["any_residual_changed"] = bool((not same_types) or any(abs(v) > 1e-9 for v in corr["per_type_residual_differences_from_deposited"].values()))
    out["step3_corrected"] = corr
    log(f"corrected ({use_set}): obs/null {corr['permutation_test']['obs_null_ratio']:.4f}, p {corr['permutation_test']['p_value']:.5f}, "
        f"{corr['n_cell_types']} types, {corr['n_shared_genes']:,} genes")

    # ---- 4a. ranking correlation with the primary at matched n, as V8 computes it
    v8 = load_script("analysis/redteam/gate1/followup/v8_matched_n_reruns.py", "v8_matched_n")
    v8_json = json.load(open(ROOT / "analysis/redteam/gate1/followup/v8_matched_n_reruns.json"))["rows"]["pan-Census"]

    def matched_n(residuals):
        rep = pd.Series(residuals)
        pri, k = v8.rerun(rep.index)
        rho = float(spearmanr(pri.loc[rep.index], rep).correlation)
        ci = v8.fisher(rho, len(rep))
        return {"n": int(len(rep)), "pca_k_of_the_primary_refit": k, "matched_n_rho": rho, "matched_n_ci95_fisher": ci,
                "ci_includes_zero": bool(ci[0] <= 0 <= ci[1]),
                "primary_matched_n_residuals": {t: float(v) for t, v in pri.items()}}
    mn_dep = matched_n(dep["per_type_residuals"])
    mn_cor = matched_n(corr["per_type_residuals"])
    out["step4_ranking_at_matched_n_as_V8"] = {
        "deposited_residuals_through_this_script": {k: v for k, v in mn_dep.items() if k != "primary_matched_n_residuals"},
        "V8_stored": {"matched_n_rho": v8_json["matched_n_rho"], "matched_n_ci95": v8_json["matched_n_ci95"], "n": v8_json["n"]},
        "V8_value_reproduced": bool(round(mn_dep["matched_n_rho"], 3) == v8_json["matched_n_rho"]),
        "corrected": mn_cor,
        "projected_rho_as_the_deposited_script_computes_it":
            {"deposited": dep["ranking_correlation"]["spearman_rho"],
             "corrected": corr["ranking_correlation_with_the_35_type_primary_as_the_script_computes_it"]["spearman_rho"]}}

    # ---- 4b. alternative measures, as 1b computes them
    g1b = load_script("analysis/redteam/gate1/gate1_genespace_concordance.py", "gate1_1b")
    H, M = g1b.load_primary()
    genes35 = H.columns.intersection(M.columns)
    g1_json = json.load(open(ROOT / "analysis/redteam/gate1/gate1_genespace_concordance_results.json"))

    def alt(hcent, mcent):
        types = [t for t in hcent.index if t in H.index]
        g = genes35.intersection(hcent.columns).intersection(mcent.columns)
        rep = g1b.divergences(hcent.loc[types, g], mcent.loc[types, g])          # both arms replaced
        pri = g1b.divergences(H.loc[types, g], M.loc[types, g])                  # the primary on the same types and genes
        return {"matched_n": len(types), "genes": int(len(g)), "metrics": {k: g1b.rho_ci(pri[k], rep[k]) for k in pri}}
    alt_cor = alt(hc, mc)
    alt_rep = {s: alt(*cents_X[s]) for s in SETS}
    other = g1_json["cross_atlas"]
    counts = {}
    for metric in alt_cor["metrics"]:
        rows = {name: v["metrics"][metric] for name, v in other.items()}
        rows["pan-Census (both arms replaced), corrected"] = alt_cor["metrics"][metric]
        ex_f = {n: bool(not (r["ci95_fisher"][0] <= 0 <= r["ci95_fisher"][1])) for n, r in rows.items()}
        ex_b = {n: bool(not (r["ci95_bootstrap"][0] <= 0 <= r["ci95_bootstrap"][1])) for n, r in rows.items()}
        ab_f = {n: bool(r["ci95_fisher"][0] > 0) for n, r in rows.items()}
        ab_b = {n: bool(r["ci95_bootstrap"][0] > 0) for n, r in rows.items()}
        counts[metric] = {"rho_by_pair": {n: r["rho"] for n, r in rows.items()},
                          "fisher_interval_excludes_zero": ex_f, "pairs_fisher_excludes_zero": int(sum(ex_f.values())),
                          "bootstrap_interval_excludes_zero": ex_b, "pairs_bootstrap_excludes_zero": int(sum(ex_b.values())),
                          "pairs_fisher_interval_entirely_above_zero": int(sum(ab_f.values())),
                          "pairs_bootstrap_interval_entirely_above_zero": int(sum(ab_b.values())),
                          "fisher_and_bootstrap_agree_on_exclusion_for_pan_census":
                              bool(ex_f["pan-Census (both arms replaced), corrected"] == ex_b["pan-Census (both arms replaced), corrected"])}
    out["step4_alternative_measures_as_1b"] = {
        "gene_space": f"{alt_cor['genes']:,} genes: the 16,959 genes of the primary centroid tables that are among the "
                      f"{hc.shape[1]:,} shared orthologs of the corrected pan-Census centroids",
        "pair": "pan-Census replaces both arms: the replication pair is pan-Census human against pan-Census mouse; the primary "
                "pair is Tabula Sapiens against Tabula Muris Senis on the same 22 types and the same genes",
        "corrected": alt_cor,
        "context_X_as_it_comes": alt_rep,
        "the_three_one_arm_pairs_from_gate1": other,
        "four_pair_counts_per_measure": counts}

    # ---- reading rules
    p = corr["permutation_test"]["p_value"]
    out["reading_rules"] = {
        "replication": {"rule": "PLAN.md common rules", "p_value": p,
                        "branch": "replicates (p < 0.05)" if p < 0.05 else "does not replicate (p >= 0.05): a non-replication"},
        "ranking_correlation": {"rule": "the corrected matched-n rho and its interval replace the pan-Census value; the statement "
                                        "that every cross-atlas interval includes zero stays only if this interval does",
                                "rho": mn_cor["matched_n_rho"], "ci95": mn_cor["matched_n_ci95_fisher"],
                                "branch": "the interval includes zero: the statement stays" if mn_cor["ci_includes_zero"]
                                else "the interval excludes zero: the text names pan-Census as the exception"},
        "alternative_measures": {"rule": "the pan-Census column is filled with these values; a measure is said to reproduce 'on all "
                                         "four pairs' only if its interval excludes zero on all four; otherwise the text gives the count",
                                 "per_measure": {k: {"fisher": f"{v['pairs_fisher_excludes_zero']} of 4",
                                                     "bootstrap": f"{v['pairs_bootstrap_excludes_zero']} of 4"} for k, v in counts.items()}}}
    out["resources"] = {"analyze_wall_seconds": round(time.time() - t0, 1), "analyze_peak_rss_bytes": peak_rss_bytes(),
                        "worker_runs": {s: json.load(open(PARTS / f"{s}_workers.json")) for s in ("inspect", "fetch")
                                        if (PARTS / f"{s}_workers.json").exists()},
                        "memory_limit_bytes": 20 * 1024 ** 3}
    dump_json(out, JSON_PATH)
    log(f"RV10 done: reproducing set {reproducing}; corrected obs/null {corr['permutation_test']['obs_null_ratio']:.4f}; "
        f"matched-n rho {mn_cor['matched_n_rho']:.3f} {mn_cor['matched_n_ci95_fisher']}")


if __name__ == "__main__":
    stage = sys.argv[1]
    if stage in ("inspect", "fetch"):
        k, n = sys.argv[2].split("/")
        (stage_inspect if stage == "inspect" else stage_fetch)(int(k), int(n))
    elif stage == "inspect-all":
        stage_all("inspect", int(sys.argv[2]))
    elif stage == "fetch-all":
        stage_all("fetch", int(sys.argv[2]))
    elif stage == "select":
        stage_select()
    elif stage == "analyze":
        stage_analyze()
    else:
        raise SystemExit(f"unknown stage {stage}")
