"""RV11: mouse lemur (PLAN.md, brief 5).

Design (PLAN.md).
1. Download the file analysis/mouse_lemur/01_run_pipeline.py names. By content: what X holds, and whether a raw
   matrix exists and holds counts.
2. Reproduction. With the script's own selection, apply each of its three treatments to X in turn. The one that
   gives obs/null within 0.001 of 0.346 is the treatment the deposited run used.
3. Corrected run. Counts (the raw matrix if X is not counts), the script's selection, one normalization over the
   script's ortholog set; obs/null, p, per-type residuals. Save the centroids.
Reading rule. If the deposited treatment was "normalize and log" applied to counts, the deposited value stands
and the text is unchanged. Otherwise the common rules, with the corrected value.

How the deposited script is used (analysis/mouse_lemur/01_run_pipeline.py, imported as a module, not edited).
  - Its functions step2_procrustes() (lines 266-302) and step3_residuals_and_ranking() (305-418) run unchanged;
    the CSV files they write go to data/revision/rv11/ because the module's OUT_DIR is pointed there.
  - step1_data_preparation() (lines 103-263) is mirrored, for two reasons. It reads the whole file into memory
    (X and raw, about 244,081 x 16,400 twice, then copies), which the memory rule does not allow here; and it
    picks one of three treatments from the data and only prints which, where PLAN.md asks for each in turn.
    Mirrored: the 10x 3' v2 filter (117), the type filter (122), the 500-cell gate (126-139), the subsample with
    default_rng(42) in sorted type order (145-157), the ortholog pairs sorted by human id (162-212), the three
    treatments (226-234), the centroids as sparse means (238-250). The selection is computed from obs alone
    (the same row positions the script's chained subsetting produces) and only the selected rows are read from
    the backed file.
  - The script's own choice of treatment (largest value among the first 100 selected cells: above 50, normalize
    and log; above 15, log only; otherwise nothing; lines 217-234) is also evaluated on this file and reported.

Usage (repo root):  .venv/bin/python -I -B analysis/redteam/revision/rv11_mouse_lemur_rebuild.py
Outputs: rv11_mouse_lemur_rebuild.json and rv11_mouse_lemur_centroids_corrected.csv beside this script.
"""
import sys

sys.dont_write_bytecode = True
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import contextlib
import io
import json
import time

import numpy as np
import pandas as pd

from brief5_common import (DATA, REV, ROOT, backed_rows, counts_check_array, dump_json, file_sha256_text,
                           h5ad_matrix_check, load_script, log, peak_rss_bytes, sha256_file, start_watchdog)

OUT = DATA / "rv11"
JSON_PATH = REV / "rv11_mouse_lemur_rebuild.json"
CENTROIDS_PATH = REV / "rv11_mouse_lemur_centroids_corrected.csv"
DEP_SCRIPT = "analysis/mouse_lemur/01_run_pipeline.py"
DEP_RESULTS = ROOT / "analysis/mouse_lemur/procrustes_results.json"
TREATMENTS = ["normalize_total(1e4) then log1p (the script's branch for max > 50)",
              "log1p only (the script's branch for 15 < max <= 50)",
              "nothing (the script's branch for max <= 15)"]


def centroids_of(lemur_filt, final_types, gene_order_human):
    """lines 238-250: sparse mean per type, in sorted type order."""
    import scipy.sparse as sp
    cents = {}
    for ct in sorted(final_types):
        mask = (lemur_filt.obs["cell_type"] == ct).to_numpy()
        if sp.issparse(lemur_filt.X):
            mean_vec = np.asarray(lemur_filt[mask].X.mean(axis=0)).flatten()
        else:
            mean_vec = np.mean(lemur_filt[mask].X, axis=0)
        cents[ct] = mean_vec
    df = pd.DataFrame(cents, index=gene_order_human).T
    df.index.name = "cell_type"
    return df


def run_pipeline(m, human_centroids, lemur_centroids, final_types, out_dir):
    """The script's step 2 and step 3, unchanged, writing into out_dir."""
    out_dir.mkdir(parents=True, exist_ok=True)
    m.OUT_DIR = out_dir
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        result, p_value, null_dist, pca_model, pca_types, pca_info = m.step2_procrustes(
            human_centroids, lemur_centroids, final_types)
        residuals, resid_mags, top_genes, ranking_results = m.step3_residuals_and_ranking(
            result, pca_types, pca_model, human_centroids)
    (out_dir / "stdout.log").write_text(buf.getvalue())
    return {"obs_null_ratio": float(result.distance / np.median(null_dist)), "p_value": float(p_value),
            "permuted_distances_at_or_below_observed": int(np.sum(null_dist <= result.distance)),
            "n_permutations": int(len(null_dist)), "n_types": len(pca_types), "cell_types": list(pca_types),
            "distance": float(result.distance), "scaling": float(result.scaling),
            "null_median": float(np.median(null_dist)), "null_mean": float(np.mean(null_dist)),
            "pca_components": int(pca_info["n_components"]), "pca_cumulative_variance": float(pca_info["cumulative_variance"]),
            "per_type_residuals": {ct: float(resid_mags[ct]) for ct in pca_types},
            "ranking_vs_primary": ranking_results["vs_primary"]}


def main():
    import anndata as ad
    import scanpy as sc
    import scipy
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    start_watchdog("RV11", OUT / "rv11_stopped.json")
    rec = json.load(open(OUT / "downloads.json"))[0]
    h5 = Path(rec["path"])
    assert sha256_file(h5) == rec["sha256"]
    versions = json.load(open(OUT / "meta" / "discover_dataset_versions_a392ab34.json"))
    meta = pd.read_csv(ROOT / "data/replication/tabula_microcebus_metadata.csv").iloc[0].to_dict()
    dep = json.load(open(DEP_RESULTS))
    m = load_script(DEP_SCRIPT, "dep_mouse_lemur")

    # ---- 1. by content
    log("content check of X and raw/X (every stored value)")
    x_check = h5ad_matrix_check(h5, "X", "X of the mouse lemur file, all cells and genes")
    raw_check = h5ad_matrix_check(h5, "raw/X", "raw.X of the mouse lemur file, all cells and genes")
    log(f"X counts by rule: {x_check['counts_check']['is_counts_by_rule']}; raw.X: "
        f"{None if raw_check is None else raw_check['counts_check']['is_counts_by_rule']}")

    lemur_b = ad.read_h5ad(h5, backed="r")
    obs = lemur_b.obs
    var_names = lemur_b.var_names
    raw_same_var = bool(lemur_b.raw is not None and list(lemur_b.raw.var_names) == list(var_names))

    # relation between X and raw.X on a sample of cells (what X holds)
    rng_s = np.random.default_rng(42)
    samp = np.sort(rng_s.choice(lemur_b.n_obs, size=2000, replace=False))
    Xs = backed_rows(lemur_b, samp).astype(np.float64)
    Rs = backed_rows(lemur_b, samp, use_raw=True).astype(np.float64)
    tot = np.asarray(Rs.sum(axis=1)).ravel()
    same_pattern = bool((Xs != 0).multiply(Rs != 0).nnz == Xs.nnz == Rs.nnz)
    recon = Rs.multiply(1e4 / tot[:, None]).tocsr()
    recon.data = np.log1p(recon.data)
    dev = abs(recon - Xs)
    per_cell_scale, per_cell_spread = [], []
    for i in range(Xs.shape[0]):                       # implied scale: expm1(x) / count, per cell
        a, b = Xs.indptr[i], Xs.indptr[i + 1]
        if b > a:
            xr = Xs.data[a:b]
            rr = Rs[i].toarray().ravel()[Xs.indices[a:b]]
            ratio = np.expm1(xr) / rr
            per_cell_scale.append(float(np.median(ratio) * tot[i]))
            per_cell_spread.append(float((ratio.max() - ratio.min()) / np.median(ratio)))
    x_relation = {"cells_sampled": int(len(samp)), "seed": 42,
                  "same_nonzero_pattern_as_raw": same_pattern,
                  "within_a_cell_expm1_x_over_count_is_one_constant_largest_relative_spread_over_cells":
                      float(max(per_cell_spread)),
                  "reading": "X = log1p(count x a per-cell factor): within each sampled cell expm1(X)/raw is constant to the "
                             "spread given (float32 storage); the factor times the cell's raw total over the file's 16,400 "
                             "genes is the 'implied target sum' below, which is not 10,000",
                  "max_abs_difference_between_X_and_log1p_of_1e4_times_raw_over_cell_total": float(dev.max()),
                  "implied_target_sum_expm1_x_over_count_times_cell_total_percentiles_min_1_50_99_max":
                      [float(v) for v in np.percentile(per_cell_scale, [0, 1, 50, 99, 100])],
                  "raw_cell_total_percentiles_min_1_50_99_max": [float(v) for v in np.percentile(tot, [0, 1, 50, 99, 100])]}
    log(f"X against log1p(1e4 * raw / total): max abs difference {x_relation['max_abs_difference_between_X_and_log1p_of_1e4_times_raw_over_cell_total']:.3g}")

    # ---- the script's selection, from obs (lines 114-158 mirrored)
    assay = obs["assay"].astype(str).to_numpy()
    cell_type = obs["cell_type"].astype(str).to_numpy()
    idx1 = np.where(assay == "10x 3' v2")[0]                                              # line 117
    idx2 = idx1[np.isin(cell_type[idx1], m.PASSING_TYPES)]                                # line 122
    ct_counts = pd.Series(cell_type[idx2]).value_counts()                                 # line 126
    final_types = [ct for ct in sorted(m.PASSING_TYPES) if ct_counts.get(ct, 0) >= m.MIN_CELLS_PER_TYPE]   # 129-134
    idx3 = idx2[np.isin(cell_type[idx2], final_types)] if len(final_types) < len(m.PASSING_TYPES) else idx2  # 136-139
    rng = np.random.default_rng(m.RANDOM_SEED)                                            # line 145
    indices, subsample_log = [], {}
    ct3 = cell_type[idx3]
    for ct in sorted(final_types):                                                        # line 147
        ct_idx = np.where(ct3 == ct)[0]                                                   # line 148
        if len(ct_idx) > m.MAX_CELLS_PER_TYPE:                                            # line 149
            selected = rng.choice(ct_idx, size=m.MAX_CELLS_PER_TYPE, replace=False)       # line 150
            selected.sort()                                                               # line 151
            indices.extend(selected.tolist())                                             # line 152
            subsample_log[ct] = {"available": int(len(ct_idx)), "selected": int(m.MAX_CELLS_PER_TYPE)}
        else:
            indices.extend(ct_idx.tolist())                                               # line 155
            subsample_log[ct] = {"available": int(len(ct_idx)), "selected": int(len(ct_idx))}
    rows = idx3[np.asarray(indices, dtype=np.int64)]                                      # line 157, as file rows
    sel_obs = obs.iloc[rows].copy()
    selection = {"cells_in_file": int(lemur_b.n_obs), "genes_in_file": int(lemur_b.n_vars),
                 "assay_counts": {k: int(v) for k, v in pd.Series(assay).value_counts().items()},
                 "cells_10x_3prime_v2": int(len(idx1)), "cells_after_type_filter": int(len(idx2)),
                 "final_types": final_types, "types_dropped_below_500": sorted(set(m.PASSING_TYPES) - set(final_types)),
                 "cells_selected": int(len(rows)), "per_type": subsample_log,
                 "donors_among_selected": int(sel_obs["donor_id"].nunique()),
                 "deposited_cell_counts": pd.read_csv(ROOT / "analysis/mouse_lemur/centroid_cell_counts.csv")
                     .set_index("cell_type")["lemur_cells"].astype(int).to_dict()}
    selection["same_cells_per_type_as_deposited_centroid_cell_counts"] = bool(
        {k: v["selected"] for k, v in subsample_log.items()} == selection["deposited_cell_counts"])
    log(f"selection: {len(rows):,} cells, {len(final_types)} types; same counts as deposit: "
        f"{selection['same_cells_per_type_as_deposited_centroid_cell_counts']}")

    # ---- orthologs (lines 162-212 mirrored)
    orthologs = pd.read_csv(m.LEMUR_ORTHOLOGS)                                            # line 162
    lemur_to_human = dict(zip(orthologs["lemur_ensembl_id"], orthologs["human_ensembl_id"]))   # 165-168
    human_centroids_full = pd.read_csv(m.HUMAN_CENTROIDS_PATH, index_col=0)               # line 172
    human_centroids = human_centroids_full.loc[human_centroids_full.index.isin(final_types)].copy()   # 177-179
    human_gene_ids = set(human_centroids.columns)                                         # 182
    lemur_gene_ids = set(var_names)                                                       # 183
    usable_lemur_ids, usable_human_ids = [], []
    for lid in lemur_gene_ids:                                                            # 188-192
        hid = lemur_to_human.get(lid)
        if hid and hid in human_gene_ids:
            usable_lemur_ids.append(lid)
            usable_human_ids.append(hid)
    pairs = sorted(zip(usable_human_ids, usable_lemur_ids), key=lambda x: x[0])           # 199
    gene_order_human = [p[0] for p in pairs]                                              # 200
    gene_order_lemur = [p[1] for p in pairs]                                              # 201
    human_centroids = human_centroids[gene_order_human]                                   # 204
    n_shared_genes = len(gene_order_human)
    gene_info = {"ortholog_table_rows": int(len(orthologs)), "lemur_genes_in_file": int(len(lemur_gene_ids)),
                 "usable_ortholog_pairs": n_shared_genes, "deposited_gene_space": int(dep["gene_space"]),
                 "equal_to_deposited_gene_space": bool(n_shared_genes == dep["gene_space"]),
                 "human_ids_unique": bool(len(set(gene_order_human)) == n_shared_genes),
                 "lemur_ids_unique": bool(len(set(gene_order_lemur)) == n_shared_genes),
                 "note": "the pairs are sorted by human id; with unique human ids the order does not depend on set iteration"}
    assert gene_info["human_ids_unique"] and gene_info["lemur_ids_unique"]
    col = pd.Index(var_names).get_indexer(gene_order_lemur)
    assert (col >= 0).all()

    def build(use_raw):
        X = backed_rows(lemur_b, rows, use_raw=use_raw)[:, col].tocsr()                   # 157 and 207
        o = sel_obs[["cell_type", "assay", "donor_id", "tissue"]].copy()
        o["cell_type"] = o["cell_type"].astype(str)
        v = pd.DataFrame({"original_lemur_id": gene_order_lemur}, index=pd.Index(gene_order_human))   # 208-209
        return ad.AnnData(X=X, obs=o, var=v)

    lemur_X = build(False)
    lemur_raw = build(True) if lemur_b.raw is not None else None
    sel_counts = {"X_selected_cells_ortholog_genes": counts_check_array(
        "X, the selected cells x the script's ortholog genes", lemur_X.X.data)}
    if lemur_raw is not None:
        sel_counts["raw_selected_cells_ortholog_genes"] = counts_check_array(
            "raw.X, the selected cells x the script's ortholog genes", lemur_raw.X.data)

    # ---- the script's own choice on this file (lines 217-234)
    sample = lemur_X.X[:100].toarray()                                                    # 218
    max_val, mean_val = float(sample.max()), float(sample.mean())                         # 222-223
    own_choice = TREATMENTS[0] if max_val > 50 else (TREATMENTS[1] if max_val > 15 else TREATMENTS[2])   # 226-234
    script_choice = {"largest_value_in_first_100_selected_cells": max_val, "mean_of_those_cells": mean_val,
                     "branch_the_script_takes_on_this_file": own_choice}
    log(f"script's own check on X: max {max_val:.3f} -> {own_choice}")

    # ---- 2. reproduction: each treatment applied to X
    reproduction = {}
    for name, key in zip(TREATMENTS, ("normalize_log", "log_only", "none")):
        a = lemur_X.copy()
        if key == "normalize_log":
            sc.pp.normalize_total(a, target_sum=1e4)                                      # 228
            sc.pp.log1p(a)                                                                # 229
        elif key == "log_only":
            sc.pp.log1p(a)                                                                # 232
        cent = centroids_of(a, final_types, gene_order_human)
        r = run_pipeline(m, human_centroids, cent, final_types, OUT / f"out_X_{key}")
        r["abs_difference_from_deposited_obs_null"] = abs(r["obs_null_ratio"] - dep["permutation_test"]["obs_null_ratio"])
        r["within_0.001_of_deposited"] = bool(r["abs_difference_from_deposited_obs_null"] <= 0.001)
        r["max_abs_difference_of_per_type_residuals_from_deposited"] = float(max(
            abs(r["per_type_residuals"][ct] - dep["residuals"][ct]["magnitude"]) for ct in dep["residuals"]))
        reproduction[name] = r
        log(f"X with [{name}]: obs/null {r['obs_null_ratio']:.4f} (deposited {dep['permutation_test']['obs_null_ratio']:.4f})")
    matches = [k for k, v in reproduction.items() if v["within_0.001_of_deposited"]]

    out = {"test": "RV11", "title": "mouse lemur", "script": "analysis/redteam/revision/rv11_mouse_lemur_rebuild.py",
           "date": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
           "deposited_script": {"path": DEP_SCRIPT, "sha256": file_sha256_text(DEP_SCRIPT),
                                "functions_run_unchanged": ["step2_procrustes (lines 266-302)",
                                                            "step3_residuals_and_ranking (305-418)"],
                                "lines_mirrored": "117, 122, 126-139, 145-157, 162-212, 217-234, 238-250"},
           "environment": {"python": sys.version.split()[0], "numpy": np.__version__, "pandas": pd.__version__,
                           "scipy": scipy.__version__, "anndata": ad.__version__, "scanpy": sc.__version__},
           "download": {"record": rec,
                        "which_file": "analysis/mouse_lemur/01_run_pipeline.py line 78 names data/mouse_lemur/"
                                      "tabula_microcebus_LCA_complete.h5ad; data/replication/tabula_microcebus_metadata.csv "
                                      "gives the Discover dataset and the download date",
                        "tracked_metadata": {k: (v if not isinstance(v, (np.integer, np.floating)) else v.item()) for k, v in meta.items()},
                        "discover_versions_of_the_dataset": [
                            {"dataset_version_id": v["dataset_version_id"], "published_at": v["published_at"],
                             "cell_count": v["cell_count"], "schema_version": v["schema_version"],
                             "raw_data_location_per_record": v.get("raw_data_location"),
                             "h5ad_bytes": [a["filesize"] for a in v["assets"] if a["filetype"] == "H5AD"][0]}
                            for v in versions],
                        "version_fetched": Path(rec["path"]).stem,
                        "why": "the version published 2025-11-11 was the current one on the deposited download date "
                               "2026-04-05; the other version was published 2026-06-11. Its size, 1,655,525,193 bytes "
                               "(1.54 GiB), is the 1.54 GB that analysis/mouse_lemur/feasibility_check.md records."},
           "content": {"X": x_check, "raw_X": raw_check, "raw_exists": raw_check is not None,
                       "raw_var_names_equal_var_names_in_order": raw_same_var,
                       "X_against_raw_on_a_sample": x_relation},
           "selection": selection, "ortholog_set": gene_info,
           "counts_check_matrices_used": sel_counts,
           "script_own_treatment_check": script_choice,
           "reproduction_each_treatment_applied_to_X": reproduction,
           "deposited": {"obs_null_ratio": dep["permutation_test"]["obs_null_ratio"], "p_value": dep["permutation_test"]["p_value"],
                         "n_types": dep["n_types"], "gene_space": dep["gene_space"],
                         "per_type_residuals": {k: v["magnitude"] for k, v in dep["residuals"].items()},
                         "ranking_vs_primary": dep["ranking_correlation"]["vs_primary"],
                         "source": "analysis/mouse_lemur/procrustes_results.json"},
           "treatments_within_0.001_of_deposited": matches}

    if len(matches) != 1:
        out["stopped"] = (f"{len(matches)} of the three treatments give obs/null within 0.001 of the deposited value; "
                          "PLAN.md expects exactly one. Nothing further was computed.")
        dump_json(out, JSON_PATH)
        log(out["stopped"])
        sys.exit(2)
    deposited_treatment = matches[0]
    x_is_counts = bool(x_check["counts_check"]["is_counts_by_rule"])
    stands = bool(deposited_treatment == TREATMENTS[0] and x_is_counts)
    out["deposited_treatment"] = {"treatment": deposited_treatment, "X_is_counts_by_rule": x_is_counts,
                                  "same_as_the_branch_the_script_takes_on_this_file": bool(deposited_treatment == own_choice),
                                  "is_normalize_and_log_applied_to_counts": stands}

    # ---- 3. corrected run: counts, the script's selection, one normalization over the script's ortholog set
    if x_is_counts:
        counts_src, a = "X (it is counts by the rule)", lemur_X.copy()
    else:
        assert lemur_raw is not None and raw_check["counts_check"]["is_counts_by_rule"], "no counts matrix in the file"
        assert raw_same_var
        counts_src, a = "raw.X (X is not counts by the rule; raw.X is)", lemur_raw.copy()
    totals = np.asarray(a.X.sum(axis=1)).ravel()
    sc.pp.normalize_total(a, target_sum=1e4)
    sc.pp.log1p(a)
    cent = centroids_of(a, final_types, gene_order_human)
    cent.to_csv(CENTROIDS_PATH)
    corr = run_pipeline(m, human_centroids, cent, final_types, OUT / "out_corrected")
    corr.update({"counts_taken_from": counts_src,
                 "normalization": "scanpy normalize_total(target_sum=1e4) over the script's ortholog genes, then log1p, once",
                 "genes": n_shared_genes, "cells": int(a.n_obs),
                 "count_total_over_ortholog_genes_per_cell_percentiles_min_25_50_75_max":
                     [float(v) for v in np.percentile(totals, [0, 25, 50, 75, 100])],
                 "replicates_p_below_0.05": bool(corr["p_value"] < 0.05),
                 "per_type_residual_differences_from_deposited": {
                     ct: float(corr["per_type_residuals"][ct] - dep["residuals"][ct]["magnitude"]) for ct in dep["residuals"]},
                 "any_residual_changed": bool(any(abs(corr["per_type_residuals"][ct] - dep["residuals"][ct]["magnitude"]) > 1e-9
                                                  for ct in dep["residuals"])),
                 "centroid_table": {"path": "analysis/redteam/revision/rv11_mouse_lemur_centroids_corrected.csv",
                                    "shape": list(cent.shape), "sha256": sha256_file(CENTROIDS_PATH)}})
    dep_rank = pd.Series({k: v["magnitude"] for k, v in dep["residuals"].items()}).rank(ascending=False)
    new_rank = pd.Series(corr["per_type_residuals"]).rank(ascending=False)
    corr["per_type_rank_deposited_and_corrected_rank1_largest"] = {
        ct: [int(dep_rank[ct]), int(new_rank[ct])] for ct in dep_rank.index}
    out["corrected"] = corr
    out["reading_rule"] = ("PLAN.md RV11: if the deposited treatment was 'normalize and log' applied to counts, the deposited "
                           "value stands and the text is unchanged; otherwise the common rules, with the corrected value")
    if stands:
        out["verdict"] = "first branch: the deposited treatment was normalize-and-log applied to counts; the deposited value stands"
    else:
        out["verdict"] = ("second branch: the deposited treatment was not normalize-and-log applied to counts; the common rules "
                          "apply to the corrected value, which " +
                          ("replicates (p < 0.05)" if corr["replicates_p_below_0.05"] else "does not replicate (p >= 0.05)"))
    out["resources"] = {"wall_seconds": round(time.time() - t0, 1), "peak_rss_bytes": peak_rss_bytes(),
                        "memory_limit_bytes": 20 * 1024 ** 3}
    dump_json(out, JSON_PATH)
    log(f"RV11: deposited treatment = {deposited_treatment}; corrected obs/null {corr['obs_null_ratio']:.4f}, "
        f"p {corr['p_value']:.5f}; deposited {dep['permutation_test']['obs_null_ratio']:.4f}")


if __name__ == "__main__":
    main()
