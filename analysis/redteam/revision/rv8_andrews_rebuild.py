"""RV8: Andrews, rebuilt with the cells selected by id (PLAN.md, brief 5).

Design (PLAN.md). scripts/31_andrews_replication.py as written, with one change: soma_joinid is requested
in the obs query and passed as obs_coords. Everything else as the script (collection, labels, filters,
ortholog order, one normalization, mouse arm centroids_mouse_35.csv, null and seed).
Gate (fixed). Every fetched cell carries the requested cell_type, and the cells per label equal those in
data/replication/andrews_download_stats.json. If the gate fails, stop.
Report. obs/null, p, n; a marker table for the six centroids, as in L4.

How the script is used.
  - scripts/31_andrews_replication.py is imported as a module and not edited. Its own functions run:
    download_andrews_data() (lines 162-305: the 11 label queries, the collection, adult and 10x filters, the
    fetch, the ortholog restriction, the normalization, the re-indexing) and compute_centroids() (308-324).
  - The one change is made outside the script: the name `cellxgene_census` in the module's namespace is
    replaced by brief5_common.CensusByIdProxy. Its get_obs is the script's call with "soma_joinid" added and
    returns the frame indexed by soma_joinid, so the script's unchanged line 233
        soma_joinids = obs_df.index.values
    gives the soma_joinid of the selected cells, which line 239 passes as obs_coords.
  - main() is not called, because it writes under data/replication/ and output/validation/. Its analysis
    steps are mirrored here line for line: lines 345 (mouse centroids), 400 (centroids), 411-438 (shared
    types and genes), 444-456 (PCA at 0.95, Procrustes, 10,000 permutations, seed 42), 459-467 (obs/null on
    the null median; the per-type SSR fraction as the script computes it).
  - Ortholog order. load_ortholog_gene_order() (lines 136-147) reads the gene list from
    data/phase1/human_qc.h5ad when that file exists and from the 17,187-row ortholog table otherwise. The
    deposited centroid table has 16,959 gene columns, so the deposited run took the first branch. That file is
    not on this machine; the gene order used here is the column order of the deposited table
    output/validation/andrews_replication/centroids_andrews_human.csv (16,959 sorted Ensembl ids, identical to
    the columns of the six other tracked centroid tables checked below).

Control (an addition): the mirrored analysis steps are first run on the deposited centroid table and must
give the deposited obs/null and p exactly.

Usage (repo root):
  .venv/bin/python -I -B analysis/redteam/revision/rv8_andrews_rebuild.py
Outputs: rv8_andrews_rebuild.json and rv8_andrews_centroids_corrected.csv beside this script;
the cells under data/revision/rv8/ (git-ignored).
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

from brief5_common import (DATA, REV, ROOT, CensusByIdProxy, dump_json, file_sha256_text, load_script, log,
                           peak_rss_bytes, start_watchdog)

OUT = DATA / "rv8"
JSON_PATH = REV / "rv8_andrews_rebuild.json"
CENTROIDS_PATH = REV / "rv8_andrews_centroids_corrected.csv"
DEP_SCRIPT = "scripts/31_andrews_replication.py"
DEP_CENTROIDS = ROOT / "output/validation/andrews_replication/centroids_andrews_human.csv"
DEP_RESULTS = ROOT / "output/validation/andrews_replication/andrews_replication_results.json"
DEP_STATS = ROOT / "data/replication/andrews_download_stats.json"
MARKERS = ["ALB", "APOA1", "CD79A", "MS4A1", "CD3E", "CD4", "CD8A", "PECAM1", "VWF", "C1QA", "PTPRC"]


def header_genes(path):
    with open(path) as f:
        return f.readline().rstrip("\n").split(",")[1:]


def analysis(m31, andrews_centroids, mouse_centroids_full):
    """scripts/31 main(), lines 411-467, mirrored. Returns a dict of the script's result fields."""
    from cellwarp.procrustes import (compute_residual_vectors, pca_reduce_centroids, permutation_test,
                                     procrustes_align)
    andrews_types = set(andrews_centroids.index)
    mouse_types = set(mouse_centroids_full.index)
    shared_types = sorted(andrews_types & mouse_types)                                   # line 413
    human_cent = andrews_centroids.loc[shared_types]                                     # 431
    mouse_cent = mouse_centroids_full.loc[shared_types]                                  # 432
    shared_genes = sorted(set(human_cent.columns) & set(mouse_cent.columns))             # 435
    human_cent = human_cent[shared_genes]                                                # 437
    mouse_cent = mouse_cent[shared_genes]                                                # 438
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        human_pca, mouse_pca, pca_model, cell_types = pca_reduce_centroids(
            human_cent, mouse_cent, variance_threshold=0.95)                             # 446-448
        result = procrustes_align(human_pca, mouse_pca)                                  # 451
        p_value, null_dist = permutation_test(
            human_pca, mouse_pca, n_permutations=10_000, seed=m31.RANDOM_SEED)           # 454-456
        proper = compute_residual_vectors(result, cell_types)
    obs_distance = result.distance                                                       # 459
    null_mean = np.mean(null_dist)                                                       # 460
    obs_null_ratio = obs_distance / np.median(null_dist)                                 # 461
    residuals = human_pca - result.aligned_target                                        # 464
    per_type_ssr = np.sum(residuals ** 2, axis=1)                                        # 465
    total_ssr = np.sum(per_type_ssr)                                                     # 466
    per_type_frac = per_type_ssr / total_ssr                                             # 467
    return {"n_types": len(shared_types), "types": shared_types, "n_shared_genes": len(shared_genes),
            "n_pca_components": int(pca_model.n_components_),
            "variance_explained": float(np.sum(pca_model.explained_variance_ratio_)),
            "procrustes_distance": float(obs_distance), "scaling": float(result.scaling),
            "p_value": float(p_value), "n_permutations": int(len(null_dist)), "seed": int(m31.RANDOM_SEED),
            "permuted_distances_at_or_below_observed": int(np.sum(null_dist <= obs_distance)),
            "obs_null_ratio": float(obs_null_ratio), "null_mean": float(null_mean),
            "null_median": float(np.median(null_dist)),
            "per_type_ssr_fraction_as_the_script_computes_it":
                {ct: float(per_type_frac[i]) for i, ct in enumerate(cell_types)},
            "per_type_residual_magnitude_aligned_minus_centred_reference":
                {ct: float(np.linalg.norm(proper[ct])) for ct in cell_types}}


def marker_table(tables):
    o = pd.read_csv(ROOT / "data/phase1/orthologs_human_mouse.csv")
    sym = dict(zip(o["human_gene_name"], o["human_ensembl_id"]))
    out = {"genes": {g: sym[g] for g in MARKERS}, "values_are": "centroid value, log1p of counts per 10,000",
           "tables": {}}
    for name, df in tables.items():
        out["tables"][name] = {ct: {g: round(float(df.loc[ct, sym[g]]), 4) for g in MARKERS} for ct in df.index}
    return out


def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    start_watchdog("RV8", OUT / "rv8_stopped.json")
    import anndata as ad
    import cellxgene_census
    import scipy
    import tiledbsoma

    m31 = load_script(DEP_SCRIPT, "dep31_andrews")
    dep_stats = json.load(open(DEP_STATS))
    dep_res = json.load(open(DEP_RESULTS))

    # ---- ortholog order (see the docstring)
    gene_order = header_genes(DEP_CENTROIDS)
    same_cols = {p: header_genes(ROOT / p) == gene_order for p in [
        "output/phase2/centroids_human.csv", "output/phase2/centroids_mouse.csv",
        "output/phase2/scaled_35types/centroids_human_35.csv", "output/phase2/scaled_35types/centroids_mouse_35.csv",
        "output/validation/cellhint_replication/centroids_cellhint.csv"]}
    orth = pd.read_csv(m31.ORTHOLOG_PATH)
    gene_info = {"n_genes": len(gene_order), "is_sorted": gene_order == sorted(gene_order),
                 "source": "columns of output/validation/andrews_replication/centroids_andrews_human.csv",
                 "identical_to_the_columns_of": same_cols,
                 "ortholog_table_rows": int(len(orth)),
                 "all_in_ortholog_table": bool(set(gene_order) <= set(orth["human_ensembl_id"])),
                 "data/phase1/human_qc.h5ad_exists_here": bool(m31.PRIMARY_HUMAN_QC.exists()),
                 "branch_of_load_ortholog_gene_order_the_deposited_run_took":
                     "first (genes of data/phase1/human_qc.h5ad): the deposited table has 16,959 columns, the "
                     "ortholog table 17,187 rows"}
    assert gene_info["n_genes"] == 16959 and gene_info["is_sorted"] and all(same_cols.values())

    mouse_centroids_full = pd.read_csv(m31.MOUSE_CENTROIDS_PATH, index_col=0)            # line 345

    # ---- control: the mirrored analysis on the deposited centroids must give the deposited numbers
    # The deposited run held its human centroids as float32 (compute_centroids on a float32 matrix) and wrote them
    # to the CSV in shortest float32 form; they are read back as float32 so that the control sees the same values.
    # (Read as float64 the same table gives obs/null 1.0e-09 away from the deposit.)
    dep_cent = pd.read_csv(DEP_CENTROIDS, index_col=0, dtype={g: np.float32 for g in gene_order})
    ctrl = analysis(m31, dep_cent, mouse_centroids_full)
    control = {"obs_null_ratio": ctrl["obs_null_ratio"], "p_value": ctrl["p_value"],
               "deposited_obs_null_ratio": dep_res["obs_null_ratio"], "deposited_p_value": dep_res["p_value"],
               "abs_diff_obs_null": abs(ctrl["obs_null_ratio"] - dep_res["obs_null_ratio"]),
               "abs_diff_p": abs(ctrl["p_value"] - dep_res["p_value"]),
               "abs_diff_distance": abs(ctrl["procrustes_distance"] - dep_res["procrustes_distance"]),
               "max_abs_diff_per_type_ssr_fraction": max(
                   abs(ctrl["per_type_ssr_fraction_as_the_script_computes_it"][k] - v)
                   for k, v in dep_res["per_type_ssr_fraction"].items())}
    control["reproduces_deposit"] = bool(control["abs_diff_obs_null"] < 1e-12 and control["abs_diff_p"] < 1e-12)
    log(f"control on deposited centroids: obs/null {ctrl['obs_null_ratio']:.6f}, p {ctrl['p_value']:.6f}, "
        f"reproduces deposit: {control['reproduces_deposit']}")
    assert control["reproduces_deposit"], control

    # ---- the script's download, with the one change
    cells_path = OUT / "andrews_t1a_by_id.h5ad"
    part_path = OUT / "rv8_fetch_part.json"
    if cells_path.exists() and part_path.exists():
        log(f"reading the cells fetched earlier: {cells_path}")
        combined = ad.read_h5ad(cells_path)
        part = json.load(open(part_path))
    else:
        proxy = CensusByIdProxy(counts_label="Census X['raw'] of the fetched cells, all genes, the 11 labels together")
        m31.cellxgene_census = proxy
        log(f"opening Census {m31.CENSUS_VERSION}")
        tf = time.time()
        with cellxgene_census.open_soma(census_version=m31.CENSUS_VERSION) as census:
            combined, download_stats = m31.download_andrews_data(census, gene_order)
            schema = {k: str(v) for k, v in dict(census["census_info"]["summary"].read().concat().to_pandas()
                                                  .set_index("label")["value"]).items()}
            with contextlib.redirect_stdout(io.StringIO()):
                coll_ids = sorted(m31.get_collection_dataset_ids(census))
        joinids = np.concatenate(proxy.fetched_joinids)
        assert len(joinids) == combined.n_obs
        part = {"download_stats": download_stats, "obs_queries": proxy.obs_calls,
                "anndata_calls": proxy.anndata_calls, "counts_check": proxy.counts.result(),
                "census_summary": schema, "fetch_seconds": round(time.time() - tf, 1),
                "collection_dataset_ids": coll_ids,
                "labels_queried_in_order": list(m31.LABEL_MAPPINGS.keys()),
                "labels_in_fetch_order": list(download_stats.keys())}
        save = combined.copy()
        save.obs["soma_joinid"] = joinids
        save.obs_names = [f"{l}|{j}" for l, j in zip(save.obs["original_cell_type"].astype(str), joinids)]
        tmp = cells_path.with_suffix(".h5ad.tmp")
        save.write_h5ad(tmp)
        tmp.rename(cells_path)
        np.save(OUT / "andrews_soma_joinids_in_row_order.npy", joinids)
        dump_json(part, part_path)
        log(f"fetched {combined.n_obs:,} cells in {part['fetch_seconds']} s; saved {cells_path.name}")
        del save

    obs = combined.obs
    requested = obs["original_cell_type"].astype(str)
    actual = obs["cell_type"].astype(str)

    # ---- gate
    per_label = {}
    for label in part["labels_in_fetch_order"]:
        m = (requested == label).to_numpy()
        n = int(m.sum())
        n_ok = int((actual[m] == label).sum())
        dep = dep_stats.get(label, {})
        per_label[label] = {"mapped_to": m31.LABEL_MAPPINGS[label], "cells_fetched": n,
                            "fetched_cells_with_the_requested_cell_type": n_ok,
                            "cells_in_andrews_download_stats": dep.get("n_cells"),
                            "equal_to_download_stats": bool(dep.get("n_cells") == n),
                            "donors_among_selected_cells": part["download_stats"][label]["n_donors"],
                            "donors_in_andrews_download_stats": dep.get("n_donors"),
                            "donors_among_fetched_cells": int(obs.loc[m, "donor_id"].nunique())}
    cond1 = bool((actual == requested).all())
    cond2 = bool(set(per_label) == set(dep_stats) and all(v["equal_to_download_stats"] for v in per_label.values()))
    gate = {"condition_1_every_fetched_cell_carries_the_requested_cell_type": cond1,
            "fetched_cells": int(len(obs)), "fetched_cells_with_the_requested_cell_type": int((actual == requested).sum()),
            "condition_2_cells_per_label_equal_andrews_download_stats": cond2,
            "labels_fetched": len(per_label), "labels_in_download_stats": len(dep_stats),
            "per_label": per_label, "passed": bool(cond1 and cond2)}
    log(f"gate: condition 1 {cond1}, condition 2 {cond2}")

    coll = set(part["collection_dataset_ids"])
    context = {"datasets_of_the_andrews_collection": sorted(coll),
               "every_fetched_cell_is_from_the_andrews_collection": bool(obs["dataset_id"].astype(str).isin(coll).all()),
               "is_primary_data_all_true": bool(obs["is_primary_data"].astype(bool).all()),
               "disease_values": sorted(obs["disease"].astype(str).unique().tolist()),
               "assay_counts": {k: int(v) for k, v in obs["assay"].astype(str).value_counts().items()},
               "tissue_counts": {k: int(v) for k, v in obs["tissue"].astype(str).value_counts().items()},
               "tissue_general_counts": {k: int(v) for k, v in obs["tissue_general"].astype(str).value_counts().items()},
               "dataset_id_counts": {k: int(v) for k, v in obs["dataset_id"].astype(str).value_counts().items()},
               "donors": int(obs["donor_id"].nunique()),
               "sex_counts": {k: int(v) for k, v in obs["sex"].astype(str).value_counts().items()},
               "development_stage_min_max_age": None}
    age = obs["development_stage"].astype(str).str.extract(r"(\d+)-year-old", expand=False).dropna().astype(int)
    if len(age):
        context["development_stage_min_max_age"] = [int(age.min()), int(age.max())]

    out = {"test": "RV8", "title": "Andrews, rebuilt with the cells selected by id",
           "script": "analysis/redteam/revision/rv8_andrews_rebuild.py",
           "date": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
           "deposited_script": {"path": DEP_SCRIPT, "sha256": file_sha256_text(DEP_SCRIPT),
                                "functions_run_unchanged": ["download_andrews_data (lines 162-305)",
                                                            "get_collection_dataset_ids (150-159)",
                                                            "compute_centroids (308-324)"],
                                "lines_of_main_mirrored": "345, 400, 411-438, 444-456, 459-467"},
           "the_one_change": "get_obs is called with soma_joinid added to column_names and its result is indexed by "
                             "soma_joinid, so line 233 (soma_joinids = obs_df.index.values) yields soma_joinid values "
                             "and line 239 passes them as obs_coords. Made by replacing the name cellxgene_census in "
                             "the imported module with brief5_common.CensusByIdProxy; the script file is unchanged.",
           "environment": {"python": sys.version.split()[0], "cellxgene_census": cellxgene_census.__version__,
                           "tiledbsoma": tiledbsoma.__version__, "numpy": np.__version__, "pandas": pd.__version__,
                           "scipy": scipy.__version__, "anndata": ad.__version__,
                           "census_version": m31.CENSUS_VERSION, "census_summary": part["census_summary"]},
           "network": {"source": f"CELLxGENE Census API, census_version {m31.CENSUS_VERSION}: obs and datasets "
                                 "tables, and X['raw'] for the selected cells (no file download; no URL, size or "
                                 "sha256 applies)"},
           "ortholog_order": gene_info,
           "collection_id": m31.COLLECTION_ID,
           "obs_queries_in_label_order": [dict(label=l, **q) for l, q in zip(part["labels_queried_in_order"], part["obs_queries"])],
           "fetches_in_label_order": [dict(label=l, **q) for l, q in zip(part["labels_in_fetch_order"], part["anndata_calls"])],
           "gate": gate,
           "counts_check": part["counts_check"],
           "fetched_cells_context": context,
           "control_mirrored_analysis_on_deposited_centroids": control,
           "deposited": {"obs_null_ratio": dep_res["obs_null_ratio"], "p_value": dep_res["p_value"],
                         "n_types": dep_res["n_types"], "n_pca_components": dep_res["n_pca_components"],
                         "procrustes_distance": dep_res["procrustes_distance"], "scaling": dep_res["scaling"],
                         "null_median": dep_res["null_median"],
                         "per_type_ssr_fraction": dep_res["per_type_ssr_fraction"],
                         "source": "output/validation/andrews_replication/andrews_replication_results.json"}}

    if not gate["passed"]:
        out["stopped"] = "gate failed; PLAN.md: 'If the gate fails, stop.' No centroid or statistic was computed."
        dump_json(out, JSON_PATH)
        log("GATE FAILED: stopped")
        sys.exit(2)

    # ---- centroids (the script's function), then the mirrored analysis
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        andrews_centroids = m31.compute_centroids(combined)                              # line 400
    andrews_centroids.to_csv(CENTROIDS_PATH)
    res = analysis(m31, andrews_centroids, mouse_centroids_full)
    cells = {}
    for ct in res["types"]:
        m = (obs["cell_type_mapped"] == ct).to_numpy()
        cells[ct] = {"cells": int(m.sum()), "donors": int(obs.loc[m, "donor_id"].nunique())}
    res["cells_and_donors_per_type"] = cells
    res["cells_total"] = int(combined.n_obs)
    res["replicates_p_below_0.05"] = bool(res["p_value"] < 0.05)
    out["corrected"] = res

    ts35 = pd.read_csv(ROOT / "output/phase2/scaled_35types/centroids_human_35.csv", index_col=0)
    out["marker_table"] = marker_table({
        "corrected (this run)": andrews_centroids,
        "deposited (output/validation/andrews_replication/centroids_andrews_human.csv)": dep_cent,
        "Tabula Sapiens, same six types (output/phase2/scaled_35types/centroids_human_35.csv)": ts35.loc[andrews_centroids.index]})
    out["centroid_table"] = {"path": "analysis/redteam/revision/rv8_andrews_centroids_corrected.csv",
                             "shape": list(andrews_centroids.shape),
                             "sha256": file_sha256_text("analysis/redteam/revision/rv8_andrews_centroids_corrected.csv"),
                             "max_abs_difference_from_deposited_table": float(np.abs(
                                 andrews_centroids.loc[dep_cent.index, dep_cent.columns].values - dep_cent.values).max())}
    out["reading_rule"] = "PLAN.md, 'Rules common to RV8 to RV12'"
    out["verdict"] = ("replicates (p < 0.05 against the deposited script's permutation null)" if res["replicates_p_below_0.05"]
                      else "does not replicate (p >= 0.05 against the deposited script's permutation null): "
                           "reported as a non-replication")
    out["resources"] = {"wall_seconds_this_invocation": round(time.time() - t0, 1),
                        "fetch_seconds": part["fetch_seconds"],
                        "peak_rss_bytes_this_invocation": peak_rss_bytes(), "memory_limit_bytes": 20 * 1024 ** 3}
    dump_json(out, JSON_PATH)
    log(f"RV8 corrected: obs/null {res['obs_null_ratio']:.4f}, p {res['p_value']:.4f}, n {res['n_types']} types, "
        f"{res['cells_total']:,} cells; deposited {dep_res['obs_null_ratio']:.4f}, p {dep_res['p_value']:.4f}")
    print(json.dumps({k: out[k] for k in ("gate", "corrected", "counts_check", "marker_table")}, indent=1)[:6000])


if __name__ == "__main__":
    main()
