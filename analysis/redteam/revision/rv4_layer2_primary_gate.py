"""Brief 3, RV4: Layer 2 reproduction on the primary pair (a gate, not a result).

PLAN.md (RV4) fixes the design and the gate. Deposited data and the two Gate 1 cell files; no network.

What the deposited script reads (scripts/t3b_ellipsoid_alignment.py)
  tracked, on this machine:
    output/phase2/scaled_35types/pca_centroids_35.npz      the 35 x 33 joint-PCA centroids
    output/phase2/scaled_35types/centroids_{human,mouse}_35.csv   gene-space centroids (PCA refit, CPC back-projection)
    output/phase2/scaled_35types/procrustes_results_35.json       the 33 x 33 centroid-optimal rotation
    output/phase2/scaled_35types/residuals_ranked.csv             the Layer 1 per-type residuals
  git-ignored, not on this machine:
    data/phase2_scaled/{human,mouse}_scaled.h5ad   the 35-type cells (log1p CP10K, <= 2,000 cells per type)
    data/phase1/{human,mouse}_qc.h5ad              the phase-1 cells of its 6-type run
The 35-type cells are what the Gate 1 rebuilds reproduce: data/redteam_gate1/ts_primary_cells.h5ad and
data/redteam_gate1/tms/tms_primary_cells.h5ad give the deposited centroids to 2.4e-07 (prep1d_primary_cells.json,
prepV2_tms_cells.json). So the 35-type run can be built from the two Gate 1 files and tracked files alone.
The 6-type run cannot: it uses different (phase-1) cells. RV4 is the 35-type run.

How this script computes
  Every statistic is computed by the deposited functions, imported from t3b_ellipsoid_alignment.py and not
  copied: reconstruct_pca, compute_covariance_eigen, compute_alignment_scores, perm_test_label_shuffle
  (10,000 permutations, RandomState(42)), perm_test_random_rotation (10,000, RandomState(43)),
  correlate_with_rigidity, eigenvalue_conservation, common_principal_components.
  Only project_cells is replaced (project_gate1_cells): it reads the Gate 1 files, and applies the same
  expression, (X - pca.mean_) @ pca.components_.T on float32 X, in blocks of rows so that the dense
  cells x 16,959 matrix is never held (the deposited function holds it whole, about 13 GiB per species).
  Nothing is written outside this folder: make_plots and save_outputs are not called.

Memory rule: a watchdog thread ends the run (exit status 3) if resident memory passes 20 GiB.

Gate (PLAN.md): each of the six mean S within 0.001 of its deposited value; each p the same decision at
0.05 and equal to the deposited value where that is the permutation floor; 25 of 35 types with a
ribosomal-protein rank-1 CPC1 driver.

Usage (repo root):  /usr/bin/time -l .venv/bin/python analysis/redteam/revision/rv4_layer2_primary_gate.py
Output: analysis/redteam/revision/rv4_layer2_primary_gate.json
"""
import os
import sys

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True

import contextlib  # noqa: E402
import importlib.util  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402
import resource  # noqa: E402
import threading  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT_JSON = HERE / "rv4_layer2_primary_gate.json"
T3B = Path("scripts/t3b_ellipsoid_alignment.py")
CELLS = {"human": Path("data/redteam_gate1/ts_primary_cells.h5ad"),
         "mouse": Path("data/redteam_gate1/tms/tms_primary_cells.h5ad")}
DEP = Path("output/mechanistic/ellipsoid_alignment")
ORTHOLOGS = Path("data/phase1/orthologs_human_mouse.csv")
MEM_LIMIT = 20 * 1024 ** 3
BLOCK = 4000                                   # rows per projection block
S_TOL = 0.001
ALPHA = 0.05
RIBO = re.compile(r"^(RPL|RPS|Rpl|Rps)\d")     # scripts/generate_table_S6.py is_ribosomal; S6 Table caption


def peak_rss_bytes():
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(r) if sys.platform == "darwin" else int(r) * 1024


def start_memory_guard(t_start):
    def watch():
        while True:
            peak = peak_rss_bytes()
            if peak > MEM_LIMIT:
                json.dump({"test": "RV4", "stopped": "resident memory passed 20 GiB", "peak_rss_bytes": peak,
                           "wall_time_sec": round(time.time() - t_start, 1)}, open(OUT_JSON, "w"), indent=1)
                sys.stderr.write(f"RV4 STOPPED: resident memory {peak / 1024 ** 3:.2f} GiB passed 20 GiB\n")
                os._exit(3)
            time.sleep(0.2)
    threading.Thread(target=watch, daemon=True).start()


def load_t3b():
    spec = importlib.util.spec_from_file_location("t3b", T3B)
    mod = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
    return mod


def log(msg):
    sys.stderr.write(f"[rv4 {time.strftime('%H:%M:%S')}] {msg}\n")
    sys.stderr.flush()


def project_gate1_cells(pca, gene_names):
    """t3b.project_cells for the 35-type scale, from the Gate 1 files, in row blocks."""
    import anndata as ad
    out, info = {}, {}
    for species, path in CELLS.items():
        t0 = time.time()
        a = ad.read_h5ad(path)
        assert set(gene_names).issubset(set(a.var_names)), f"Gene mismatch for {species}"
        same_order = list(a.var_names) == list(gene_names)
        X = a.X if same_order else a[:, gene_names].X
        X = X.tocsr()
        n = X.shape[0]
        X_pca = np.empty((n, pca.components_.shape[0]), dtype=np.float64)
        for s in range(0, n, BLOCK):
            Xb = np.asarray(X[s:s + BLOCK].toarray(), dtype=np.float32)
            X_pca[s:s + BLOCK] = (Xb - pca.mean_) @ pca.components_.T          # the deposited expression
        # the block size does not matter: first 1,000 cells, in one block against blocks of 250
        m = min(1000, n)
        one = (np.asarray(X[:m].toarray(), dtype=np.float32) - pca.mean_) @ pca.components_.T
        four = np.vstack([(np.asarray(X[s:s + 250].toarray(), dtype=np.float32) - pca.mean_) @ pca.components_.T for s in range(0, m, 250)])
        ct = a.obs["cell_type"].astype(str).to_numpy()
        out[species] = {"X_pca": X_pca, "cell_types": ct}
        info[species] = {"file": str(path), "cells": int(n), "genes": int(X.shape[1]), "x_dtype": str(X.dtype),
                         "gene_order_equals_centroid_columns": bool(same_order), "types": int(len(np.unique(ct))),
                         "donors": int(a.obs["donor_id"].nunique()), "min_cells_per_type": int(pd.Series(ct).value_counts().min()),
                         "max_cells_per_type": int(pd.Series(ct).value_counts().max()),
                         "block_size_check_max_abs_diff": float(np.abs(one - four).max()),
                         "seconds": round(time.time() - t0, 1)}
        del a, X
        log(f"projected {species}: {n} cells, {info[species]['seconds']} s, peak RSS {peak_rss_bytes() / 1024 ** 3:.2f} GiB")
    return out, info


def main():
    t_start = time.time()
    start_memory_guard(t_start)
    t3b = load_t3b()
    assert t3b.SEED == 42 and t3b.N_PERM == 10_000 and t3b.K_VALUES == [1, 3, 5]
    floor = 1.0 / (t3b.N_PERM + 1)
    quiet = io.StringIO()

    with contextlib.redirect_stdout(quiet):
        pca, cell_types_35, gene_names = t3b.reconstruct_pca()
    saved = np.load(t3b.OUTPUT_SCALED / "pca_centroids_35.npz", allow_pickle=True)
    hc = pd.read_csv(t3b.OUTPUT_SCALED / "centroids_human_35.csv", index_col=0).loc[cell_types_35]
    mc = pd.read_csv(t3b.OUTPUT_SCALED / "centroids_mouse_35.csv", index_col=0).loc[cell_types_35]
    comb = pca.transform(np.vstack([hc.values, mc.values]))
    pca_info = {"n_components": int(pca.n_components_), "explained_variance": float(pca.explained_variance_ratio_.sum()),
                "max_abs_err_vs_saved_human": float(np.abs(comb[:35] - saved["human"]).max()),
                "max_abs_err_vs_saved_mouse": float(np.abs(comb[35:] - saved["mouse"]).max())}
    proc = json.load(open(t3b.OUTPUT_SCALED / "procrustes_results_35.json"))
    R = np.array(proc["procrustes"]["rotation_matrix"])
    residuals_df = pd.read_csv(t3b.OUTPUT_SCALED / "residuals_ranked.csv")
    log(f"PCA refit and rotation loaded; R {R.shape}, det {np.linalg.det(R):+.4f}")

    cell_data, cell_info = project_gate1_cells(pca, gene_names)
    # centroids of the projected cells against the deposited PCA centroids (cells are the pipeline's cells)
    for species, key in (("human", "human"), ("mouse", "mouse")):
        d = cell_data[species]
        cen = np.vstack([d["X_pca"][d["cell_types"] == ct].mean(axis=0) for ct in cell_types_35])
        cell_info[species]["max_abs_diff_projected_centroids_vs_saved_pca_centroids"] = float(np.abs(cen - saved[key]).max())
    assert sorted(np.unique(cell_data["human"]["cell_types"])) == sorted(np.unique(cell_data["mouse"]["cell_types"])) == sorted(cell_types_35)

    with contextlib.redirect_stdout(quiet):
        t0 = time.time()
        eigen = t3b.compute_covariance_eigen(cell_data, "35type")
        align = t3b.compute_alignment_scores(eigen, R, "35type")
        cts_present = sorted(set(ct for sp, ct in eigen.keys() if sp == "human"))
        res_filtered = residuals_df[residuals_df.cell_type.isin(cts_present)].copy()
        t_eig = time.time() - t0
        t0 = time.time()
        perm_pre, perm_post = t3b.perm_test_label_shuffle(eigen, R)
        t_shuffle = time.time() - t0
        t0 = time.time()
        perm_rot = t3b.perm_test_random_rotation(eigen, R)
        t_rot = time.time() - t0
        rig = t3b.correlate_with_rigidity(align, res_filtered, "35type")
        eigval_df, ev_rho, ev_p = t3b.eigenvalue_conservation(eigen, res_filtered, "35type")
        cpc = t3b.common_principal_components(eigen, pca, gene_names, "35type")
    log(f"statistics done: eigen {t_eig:.1f} s, label shuffle {t_shuffle:.1f} s, random rotation {t_rot:.1f} s")

    # ---- step 3: comparison with the deposited values --------------------------------------------
    dep_sum = json.load(open(DEP / "summary_stats.json"))["35type"]
    dep_perm = json.load(open(DEP / "permutation_results.json"))["35type"]
    dep_scores = pd.read_csv(DEP / "35type_alignment_scores.csv")
    dep_cpc = pd.read_csv(DEP / "cpc_gene_table.csv")
    dep_cpc = dep_cpc[dep_cpc["scale"] == "35type"]
    dep_rig = pd.read_csv(DEP / "35type_rigidity_correlation.csv")
    orth = pd.read_csv(ORTHOLOGS)
    symbol = dict(zip(orth["human_ensembl_id"], orth["human_gene_name"].astype(str)))

    mean_s, s_ok = {}, True
    for k in t3b.K_VALUES:
        sub = align[align.k == k]
        for stage, col in (("pre", "S_pre"), ("post", "S_post")):
            new, dep = float(sub[col].mean()), float(dep_sum["mean_alignment"][f"k={k}"][stage])
            ok = abs(new - dep) <= S_TOL
            s_ok = s_ok and ok
            mean_s[f"k={k}_{stage}"] = {"recomputed": new, "deposited": dep, "abs_diff": abs(new - dep), "within_0.001": bool(ok)}

    def p_block(test, res, gated):
        rows, ok_all = {}, True
        for k in t3b.K_VALUES:
            d = dep_perm[test][f"k={k}"]
            new_p, dep_p = float(res[k]["p_value"]), float(d["p_value"])
            dep_floor = abs(dep_p - floor) < 1e-15
            same_decision = (new_p < ALPHA) == (dep_p < ALPHA)
            floor_ok = (new_p == floor) if dep_floor else True
            ok = bool(same_decision and floor_ok)
            ok_all = ok_all and ok
            rows[f"k={k}"] = {"recomputed_p": new_p, "deposited_p": dep_p, "deposited_p_is_floor": bool(dep_floor),
                              "recomputed_p_is_floor": bool(new_p == floor), "same_decision_at_0.05": bool(same_decision),
                              "equal_where_deposited_is_floor": bool(floor_ok), "abs_diff_p": abs(new_p - dep_p), "passes": ok,
                              "recomputed_observed": float(res[k]["observed"]), "deposited_observed": float(d["observed"]),
                              "recomputed_null_mean": float(res[k]["null"].mean()), "deposited_null_mean": float(d["null_mean"]),
                              "recomputed_null_sd": float(res[k]["null"].std()), "deposited_null_sd": float(d["null_std"]),
                              "n_null_geq_observed": int(np.sum(res[k]["null"] >= res[k]["observed"]))}
        return {"enters_gate": gated, "all_pass": bool(ok_all), "by_k": rows}

    perms = {"label_shuffle_pre": p_block("label_shuffle_pre", perm_pre, True),
             "label_shuffle_post": p_block("label_shuffle_post", perm_post, True),
             "random_rotation_post": p_block("random_rotation", perm_rot, False)}
    p_ok = perms["label_shuffle_pre"]["all_pass"] and perms["label_shuffle_post"]["all_pass"]

    m = align.merge(dep_scores, on=["cell_type", "k"], suffixes=("", "_dep"), how="outer", validate="one_to_one")
    assert len(m) == 105 and not m.isna().any().any()
    m["d_pre"], m["d_post"] = (m["S_pre"] - m["S_pre_dep"]).abs(), (m["S_post"] - m["S_post_dep"]).abs()
    i_pre, i_post = m["d_pre"].idxmax(), m["d_post"].idxmax()
    per_type = {"largest_abs_diff_S_pre": {"value": float(m.loc[i_pre, "d_pre"]), "cell_type": m.loc[i_pre, "cell_type"], "k": int(m.loc[i_pre, "k"])},
                "largest_abs_diff_S_post": {"value": float(m.loc[i_post, "d_post"]), "cell_type": m.loc[i_post, "cell_type"], "k": int(m.loc[i_post, "k"])},
                "largest_abs_diff_S_any": float(max(m["d_pre"].max(), m["d_post"].max())),
                "scores": {ct: {f"k={int(r.k)}": {"S_pre": float(r.S_pre), "S_post": float(r.S_post), "S_pre_deposited": float(r.S_pre_dep),
                                                 "S_post_deposited": float(r.S_post_dep)} for r in g.itertuples()}
                           for ct, g in m.groupby("cell_type")}}

    dep_rank1 = dep_cpc[dep_cpc["cpc1_rank"] == 1].set_index("cell_type")
    drivers, n_ribo, n_same, n_ribo_dep = {}, 0, 0, 0
    for ct in cts_present:
        ens, loading = cpc[ct]["top5_genes"][0]
        sym = symbol.get(ens, "")
        dep_ens, dep_sym = dep_rank1.loc[ct, "ensembl_id"], str(dep_rank1.loc[ct, "gene_symbol"])
        ribo = bool(RIBO.match(sym))
        n_ribo += ribo
        n_same += ens == dep_ens
        n_ribo_dep += bool(RIBO.match(symbol.get(dep_ens, "")))
        drivers[ct] = {"rank1_ensembl_id": ens, "rank1_symbol": sym, "loading": float(loading), "ribosomal": ribo,
                       "deposited_rank1_ensembl_id": dep_ens, "deposited_rank1_symbol": dep_sym,
                       "deposited_loading": float(dep_rank1.loc[ct, "loading"]), "same_as_deposited": bool(ens == dep_ens),
                       "top5_ensembl_ids": [g for g, _ in cpc[ct]["top5_genes"]],
                       "top5_same_set_as_deposited": bool(set(g for g, _ in cpc[ct]["top5_genes"]) == set(dep_cpc[dep_cpc["cell_type"] == ct]["ensembl_id"])),
                       "cpc1_var_frac_human": cpc[ct]["cpc1_var_frac_human"], "cpc1_var_frac_mouse": cpc[ct]["cpc1_var_frac_mouse"],
                       "deposited_cpc1_var_frac_human": float(dep_rank1.loc[ct, "cpc1_var_human"]),
                       "deposited_cpc1_var_frac_mouse": float(dep_rank1.loc[ct, "cpc1_var_mouse"])}
    ribo_ok = n_ribo == 25

    rig_cmp = []
    for r in rig.itertuples():
        d = dep_rig[(dep_rig.k == r.k) & (dep_rig.metric == r.metric)].iloc[0]
        rig_cmp.append({"k": int(r.k), "metric": r.metric, "rho": float(r.rho), "p": float(r.p), "deposited_rho": float(d.rho), "deposited_p": float(d.p),
                        "abs_diff_rho": abs(float(r.rho) - float(d.rho)), "is_T31": bool(r.k == 3 and r.metric == "pre")})
    t31 = next(x for x in rig_cmp if x["is_T31"])

    gate = {"mean_S_within_0.001": bool(s_ok), "p_same_decision_and_floor": bool(p_ok), "ribosomal_rank1_25_of_35": bool(ribo_ok),
            "n_ribosomal_rank1": int(n_ribo), "passed": bool(s_ok and p_ok and ribo_ok),
            "p_values_in_gate": "the six label-shuffle p (pre and post, k = 1, 3, 5): the script's permutation null for each of the six mean S",
            "random_rotation_p_also_pass": bool(perms["random_rotation_post"]["all_pass"])}
    wall = round(time.time() - t_start, 1)
    out = {
        "test": "RV4", "plan": "analysis/redteam/revision/PLAN.md, section RV4",
        "step1_script_read": {
            "script": str(T3B), "seed": t3b.SEED, "n_perm": t3b.N_PERM, "k_values": t3b.K_VALUES,
            "seeds_by_test": {"label_shuffle_pre_and_post": "numpy.random.RandomState(42), one permutation stream shared by pre and post",
                              "random_rotation": "numpy.random.RandomState(43)", "PCA": "svd_solver='full' (deterministic)"},
            "inputs_tracked": ["output/phase2/scaled_35types/pca_centroids_35.npz", "output/phase2/scaled_35types/centroids_human_35.csv",
                               "output/phase2/scaled_35types/centroids_mouse_35.csv", "output/phase2/scaled_35types/procrustes_results_35.json",
                               "output/phase2/scaled_35types/residuals_ranked.csv"],
            "inputs_not_on_this_machine": {"35type": ["data/phase2_scaled/human_scaled.h5ad", "data/phase2_scaled/mouse_scaled.h5ad"],
                                           "6type": ["data/phase1/human_qc.h5ad", "data/phase1/mouse_qc.h5ad"]},
            "outputs_of_the_deposited_script": "output/mechanistic/ellipsoid_alignment/: {6type,35type}_alignment_scores.csv, _eigenvalue_conservation.csv, "
                                               "_rigidity_correlation.csv, permutation_results.json, cpc_genes.json, summary_stats.json, ten PNG plots",
            "statistics": ["within-type covariance in the 33-D joint PCA space and its eigenvectors, per species and type",
                           "Krzanowski S(k)/k at k = 1, 3, 5 per type, before and after rotating the mouse eigenvectors by the Procrustes R",
                           "label-shuffle permutation p for the mean S, pre and post (p = (#null >= obs + 1)/(N + 1))",
                           "random-rotation p for the mean post-rotation S", "Spearman of per-type S against the Layer 1 residual, with BH q",
                           "eigenvalue-profile conservation and its Spearman against the residual",
                           "CPC1 = leading eigenvector of n_h*cov_h + n_m*cov_m, back-projected to genes; top 5 by |loading|"],
            "can_the_35type_inputs_be_built_from_the_two_gate1_files": True,
            "why": "human_scaled.h5ad and mouse_scaled.h5ad are the 35-type cells (<= 2,000 per type, log1p CP10K over the 16,959 orthologs); the Gate 1 "
                   "files are rebuilds of exactly those cells (centroid gates 2.4e-07) with the same gene ids and order; everything else is tracked",
            "can_the_6type_inputs_be_built_from_the_two_gate1_files": False,
            "why_not_6type": "the 6-type run reads the phase-1 cells (data/phase1/*_qc.h5ad), a different cell selection that the Gate 1 files do not contain",
        },
        "pca_refit": pca_info, "cells": cell_info,
        "step2_mean_S": mean_s, "step2_permutation_tests": perms,
        "step2_per_type_scores": per_type, "step2_cpc1_rank1_drivers": drivers,
        "step3_counts": {"n_types": len(cts_present), "n_ribosomal_rank1": int(n_ribo), "n_ribosomal_rank1_deposited_same_classifier": int(n_ribo_dep),
                         "n_types_same_rank1_driver_as_deposited": int(n_same),
                         "n_types_same_top5_set_as_deposited": int(sum(d["top5_same_set_as_deposited"] for d in drivers.values())),
                         "ribosomal_rule": RIBO.pattern + " on the human symbol of data/phase1/orthologs_human_mouse.csv (generate_table_S6.is_ribosomal)"},
        "not_gated": {"largest_per_type_abs_diff_S": per_type["largest_abs_diff_S_any"], "n_types_same_rank1_driver": int(n_same),
                      "T31_spearman_S_pre_k3_vs_layer1_residual": t31, "all_rigidity_correlations": rig_cmp,
                      "eigenvalue_conservation_vs_residual": {"rho": float(ev_rho), "p": float(ev_p),
                                                              "deposited_rho": dep_sum["eigenval_vs_rigidity"]["rho"], "deposited_p": dep_sum["eigenval_vs_rigidity"]["p"]}},
        "gate": gate,
        "resources": {"wall_time_sec": wall, "peak_rss_bytes": peak_rss_bytes(), "peak_rss_gib": round(peak_rss_bytes() / 1024 ** 3, 3),
                      "memory_limit_gib": 20, "seconds": {"covariance_eigen_alignment": round(t_eig, 1), "label_shuffle_10000": round(t_shuffle, 1),
                                                           "random_rotation_10000": round(t_rot, 1)},
                      "measured_by": "resource.getrusage(RUSAGE_SELF).ru_maxrss inside the script; /usr/bin/time -l figures are in RESULTS_brief3.md"},
    }
    with open(OUT_JSON, "w") as f:
        json.dump(out, f, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))

    print("GATE", "PASSED" if gate["passed"] else "FAILED", json.dumps(gate))
    for k, v in mean_s.items():
        print(f"  mean S {k:<9} new {v['recomputed']:.6f}  dep {v['deposited']:.6f}  |d| {v['abs_diff']:.2e}  ok={v['within_0.001']}")
    for name, blk in perms.items():
        for k, v in blk["by_k"].items():
            print(f"  p {name:<21} {k}  new {v['recomputed_p']:.6f}  dep {v['deposited_p']:.6f}  floor(dep)={v['deposited_p_is_floor']}  passes={v['passes']}")
    print(f"  ribosomal rank-1: {n_ribo} of {len(cts_present)} (deposited, same classifier: {n_ribo_dep}); same rank-1 driver: {n_same}; same top-5 set: {out['step3_counts']['n_types_same_top5_set_as_deposited']}")
    print(f"  largest per-type |dS|: pre {per_type['largest_abs_diff_S_pre']}, post {per_type['largest_abs_diff_S_post']}")
    print(f"  T31: rho {t31['rho']:+.4f} p {t31['p']:.4f}  (deposited {t31['deposited_rho']:+.4f}, {t31['deposited_p']:.4f})")
    print("  cells:", json.dumps(cell_info))
    print("  pca:", json.dumps(pca_info))
    print(f"  wall {wall} s, peak RSS {peak_rss_bytes() / 1024 ** 3:.2f} GiB")
    if not gate["passed"]:
        sys.exit(2)


if __name__ == "__main__":
    main()
