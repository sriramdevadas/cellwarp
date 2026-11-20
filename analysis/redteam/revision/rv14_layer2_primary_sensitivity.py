"""Brief 6, RV14: Layer 2 on the primary pair, adjusted for library complexity and for donors.

PLAN.md ("Definitions common to RV14 and RV15" and "RV14: primary pair", commit 93820d5) fixes the design,
the gate and the reading rules. This script computes; it decides nothing beyond naming the branch of each rule.

Data
  The Gate 1 cells (data/redteam_gate1/ts_primary_cells.h5ad, data/redteam_gate1/tms/tms_primary_cells.h5ad),
  projected into the deposited 33-D joint PCA space through the RV4 script (rv4_layer2_primary_gate.py:
  load_t3b and project_gate1_cells are imported and called unchanged).
  Per-cell covariates:
    detection rate   stored non-zero values of the cell's row of X over the 16,959 analysed genes, / 16,959
    total count      Census raw_sum by soma_joinid (census_version 2025-11-08); the covariate is its log10
  Donor group: donor by assay. Mouse donor labels are first mapped to the 32 animals or pools of
  LOOKUPS_brief3.md L1 by animal(), mirrored from the command that produced L1 and L3a
  (COMMANDS_brief3.log, command 50, lines 668 to 675).

The three versions, made within each type and species (PLAN.md)
  A  residuals of a least-squares regression, with intercept, of the 33 coordinates on the two covariates
  B  coordinates minus the mean of the cell's donor group; groups with fewer than 50 cells of the type are
     dropped; a type is kept only if both species have at least two such groups
  C  B, then A: the group-centred coordinates of the kept cells are regressed, with intercept, on the two
     covariates of those cells, and the residuals are taken
  For each version the unadjusted statistic is recomputed on the same types and cells.

Statistics
  Every statistic comes from the deposited functions of scripts/t3b_ellipsoid_alignment.py, imported through
  the RV4 script and not copied: compute_covariance_eigen, compute_alignment_scores, perm_test_label_shuffle
  (10,000 permutations, RandomState(42), one stream shared by pre and post), perm_test_random_rotation
  (10,000, RandomState(43)), common_principal_components. The adjusted coordinates are handed to them in place
  of the unadjusted ones. The joint PCA space and the centroid-optimal rotation are the deposited ones in every
  version (the adjustments are made within type and species and leave the centroids alone).
  The permutation null read by the rules is the label shuffle, the null of both the pre- and the post-rotation
  mean S (as in RV4's gate). The random-rotation null of the post-rotation S is reported beside it.

Gate (PLAN.md): the unadjusted statistics on all 35 types equal RV4's (rv4_layer2_primary_gate.json).

Additions that no rule reads (labelled as such in the JSON): the random-rotation p; the share of within-type
variance each adjustment removes; versions A and C with the detection rate taken from Census nnz instead of
the stored non-zeros of X; a variant of C in which the covariates are centred on the donor group as well (the
joint regression on donor group and covariates), beside the registered "B, then A"; and a check of each
version's scatter matrix against the closed form from sums and cross-products that RV15 uses.

Memory rule: a watchdog thread ends the run (exit status 3) if resident memory passes 20 GiB.
Nothing is written outside this folder and data/revision/rv14/.

Usage (repo root):
  .venv/bin/python -I -B analysis/redteam/revision/rv14_layer2_primary_sensitivity.py census    # network: Census obs
  /usr/bin/time -l .venv/bin/python -I -B analysis/redteam/revision/rv14_layer2_primary_sensitivity.py analyze
Output: analysis/redteam/revision/rv14_layer2_primary_sensitivity.json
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
from scipy import stats as sstats  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT_JSON = HERE / "rv14_layer2_primary_sensitivity.json"
RV4_PY = HERE / "rv4_layer2_primary_gate.py"
RV4_JSON = HERE / "rv4_layer2_primary_gate.json"
DATA = Path("data/revision/rv14")
CENSUS_VERSION = "2025-11-08"
ORGANISM = {"human": "homo_sapiens", "mouse": "mus_musculus"}
SPECIES = ("human", "mouse")
CENSUS_COLS = ["soma_joinid", "raw_sum", "nnz", "n_measured_vars", "assay", "donor_id", "cell_type", "dataset_id"]
MIN_GROUP_CELLS = 50          # PLAN.md, version B
MIN_GROUPS = 2                # PLAN.md, version B
ALPHA = 0.05
RIBO_BELOW = 18               # PLAN.md, the ribosomal caveat
MEM_LIMIT = 20 * 1024 ** 3


# --------------------------------------------------------------------------------------------- helpers
def peak_rss_bytes():
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(r) if sys.platform == "darwin" else int(r) * 1024


def start_memory_guard(t_start):
    def watch():
        while True:
            peak = peak_rss_bytes()
            if peak > MEM_LIMIT:
                json.dump({"test": "RV14", "stopped": "resident memory passed 20 GiB", "peak_rss_bytes": peak,
                           "wall_time_sec": round(time.time() - t_start, 1)}, open(OUT_JSON, "w"), indent=1)
                sys.stderr.write(f"RV14 STOPPED: resident memory {peak / 1024 ** 3:.2f} GiB passed 20 GiB\n")
                os._exit(3)
            time.sleep(0.2)
    threading.Thread(target=watch, daemon=True).start()


def log(msg):
    sys.stderr.write(f"[rv14 {time.strftime('%H:%M:%S')}] {msg}\n")
    sys.stderr.flush()


def load_rv4():
    spec = importlib.util.spec_from_file_location("rv4_layer2_primary_gate", RV4_PY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def animal(d):
    """TMS donor_id -> animal key. Mirrored from COMMANDS_brief3.log, command 50, lines 668 to 675:
    10x ids are age-sex-number, Smart-seq2 ids age_number_sex; pooled ids (with '/') are kept as they are."""
    if "/" in d:
        return "pooled:" + d
    m = re.fullmatch(r"(\d+)-([MF])-(\d+)", d)
    if m:
        return f"{m.group(1)}mo-{m.group(2)}-{m.group(3)}"
    m = re.fullmatch(r"(\d+)_(\d+)_([MF])", d)
    if m:
        return f"{m.group(1)}mo-{m.group(3)}-{m.group(2)}"
    return "unparsed:" + d


def read_obs(rv4):
    """obs of the two Gate 1 files in file order, with the stored non-zeros of each row of X."""
    import anndata as ad
    import h5py
    out = {}
    for sp in SPECIES:
        path = rv4.CELLS[sp]
        a = ad.read_h5ad(path, backed="r")
        o = a.obs.copy()
        n_genes = int(a.n_vars)
        a.file.close()
        for c in ("cell_type", "donor_id", "assay", "dataset_id", "tissue_general", "sex"):
            o[c] = o[c].astype(str)
        o["soma_joinid"] = o["soma_joinid"].astype(np.int64)
        with h5py.File(path, "r") as f:
            indptr = f["X/indptr"][:]
            data = f["X/data"]
            zeros, lo = 0, np.inf
            for s in range(0, data.shape[0], 20_000_000):
                blk = data[s:s + 20_000_000]
                zeros += int((blk == 0).sum())
                lo = min(lo, float(blk.min()))
        o["x_nnz"] = np.diff(indptr).astype(np.int64)
        o["unit"] = o["donor_id"].map(animal) if sp == "mouse" else o["donor_id"]
        o["group"] = o["unit"] + " | " + o["assay"]
        out[sp] = {"obs": o.reset_index(drop=True), "n_genes": n_genes, "stored_zeros": zeros, "min_stored_value": lo}
    return out


# ---------------------------------------------------------------------------------------- stage: census
def stage_census():
    """Census obs (raw_sum, nnz) of the primary cells by soma_joinid. The only network use of RV14."""
    import cellxgene_census
    t_start = time.time()
    start_memory_guard(t_start)
    rv4 = load_rv4()
    obs = read_obs(rv4)
    DATA.mkdir(parents=True, exist_ok=True)
    rec = {"census_version": CENSUS_VERSION, "columns": CENSUS_COLS, "cellxgene_census": cellxgene_census.__version__}
    with cellxgene_census.open_soma(census_version=CENSUS_VERSION) as census:
        for sp in SPECIES:
            o = obs[sp]["obs"]
            ids = o["soma_joinid"].to_numpy()
            assert len(np.unique(ids)) == len(ids)
            t0 = time.time()
            tbl = census["census_data"][ORGANISM[sp]].obs.read(coords=(np.sort(ids),), column_names=CENSUS_COLS).concat().to_pandas()
            secs = round(time.time() - t0, 1)
            assert len(tbl) == len(ids) and set(tbl["soma_joinid"]) == set(ids), f"{sp}: Census returned {len(tbl)} of {len(ids)} cells"
            tbl = tbl.set_index("soma_joinid").loc[ids].reset_index()
            for c in ("assay", "donor_id", "cell_type", "dataset_id"):
                tbl[c] = tbl[c].astype(str)
            same = {c: bool((tbl[c].to_numpy() == o[c].to_numpy()).all()) for c in ("assay", "donor_id", "cell_type", "dataset_id")}
            assert all(same.values()), f"{sp}: Census obs disagree with the Gate 1 file: {same}"
            tbl.to_csv(DATA / f"census_obs_{sp}.csv", index=False)
            rec[sp] = {"cells": int(len(tbl)), "seconds": secs, "obs_columns_equal_to_gate1_file": same,
                       "file": str(DATA / f"census_obs_{sp}.csv")}
            log(f"census {sp}: {len(tbl)} cells in {secs} s")
    rec["wall_time_sec"] = round(time.time() - t_start, 1)
    rec["peak_rss_gib"] = round(peak_rss_bytes() / 1024 ** 3, 3)
    json.dump(rec, open(DATA / "census_read.json", "w"), indent=1)
    print(json.dumps(rec, indent=1))


# -------------------------------------------------------------------------------------- stage: analyze
def residualize(Y, Z):
    """Residuals of the least-squares regression of the columns of Y on Z (Z carries the intercept)."""
    beta, _, rank, sv = np.linalg.lstsq(Z, Y, rcond=None)
    return Y - Z @ beta, int(rank), float(sv[0] / sv[-1])


def ss(Y):
    """Total sum of squares about the column means (trace of the scatter matrix)."""
    return float(((Y - Y.mean(axis=0)) ** 2).sum())


def build_versions(cell, obs, types, det_col):
    """The coordinates of each version, per species and type, and what was kept.
    Returns coords[version][species] = {"X_pca", "cell_types"} and a per-type record."""
    per, keep_idx = {}, {}
    tmp = {sp: {} for sp in SPECIES}
    for sp in SPECIES:
        X, ct = cell[sp]["X_pca"], cell[sp]["cell_types"]
        o = obs[sp]["obs"]
        det, logtot, grp = o[det_col].to_numpy(dtype=np.float64), o["log10_total"].to_numpy(), o["group"].to_numpy()
        for t in types:
            idx = np.where(ct == t)[0]
            Y = X[idx]
            Z = np.column_stack([np.ones(len(idx)), det[idx], logtot[idx]])
            g = pd.Series(grp[idx])
            sizes = g.value_counts()
            kept_groups = sorted(sizes.index[sizes >= MIN_GROUP_CELLS])
            mask = g.isin(kept_groups).to_numpy()
            tmp[sp][t] = (idx, Y, Z, g.to_numpy(), mask)
            per.setdefault(t, {})[sp] = {"cells": int(len(idx)), "groups": int(len(sizes)), "groups_ge50": int(len(kept_groups)),
                                         "cells_in_groups_ge50": int(mask.sum()),
                                         "group_sizes_ge50": {k: int(sizes[k]) for k in kept_groups}}
    kept_types = [t for t in types if all(per[t][sp]["groups_ge50"] >= MIN_GROUPS for sp in SPECIES)]
    coords = {v: {sp: {"X": [], "ct": []} for sp in SPECIES} for v in ("A", "B", "C", "U_same_as_B", "C_joint")}

    def rel(a, b):
        return float(np.linalg.norm(a - b) / np.linalg.norm(b))
    for sp in SPECIES:
        for t in types:
            idx, Y, Z, g, mask = tmp[sp][t]
            rec = per[t][sp]
            # A: all cells of the type
            E, rank, cond = residualize(Y, Z)
            tot = ss(Y)
            rec["A"] = {"design_rank": rank, "design_condition": cond, "share_of_within_type_variance_removed": 1.0 - float((E ** 2).sum()) / tot,
                        # closed form from sums and cross-products: Y'Y - Y'Z (Z'Z)^-1 Z'Y
                        "closed_form_rel_diff": rel(Y.T @ Y - (Y.T @ Z) @ np.linalg.solve(Z.T @ Z, Z.T @ Y), E.T @ E)}
            coords["A"][sp]["X"].append(E)
            coords["A"][sp]["ct"].append(np.full(len(idx), t, dtype=object))
            rec["kept_under_B_and_C"] = bool(t in kept_types)
            if t not in kept_types:
                continue
            Yk, Zk, gk = Y[mask], Z[mask], g[mask]
            means = pd.DataFrame(Yk).groupby(gk).transform("mean").to_numpy()
            Yb = Yk - means
            totk = ss(Yk)
            Ec, rank_c, cond_c = residualize(Yb, Zk)
            # closed forms from per-group sums and cross-products (the algebra RV15 streams):
            #   B: sum over groups of Y_g'Y_g - s_g s_g'/n_g;  C: that, minus Yb'Z (Z'Z)^-1 Z'Yb with
            #   Yb'Z = Y'Z - sum over groups of ybar_g (sum of z in g)'
            S_b = np.zeros((Y.shape[1], Y.shape[1]))
            YbZ = Yk.T @ Zk
            for name in np.unique(gk):
                mg = gk == name
                sg = Yk[mg].sum(axis=0)
                S_b += Yk[mg].T @ Yk[mg] - np.outer(sg, sg) / mg.sum()
                YbZ -= np.outer(sg / mg.sum(), Zk[mg].sum(axis=0))
            S_c = S_b - YbZ @ np.linalg.solve(Zk.T @ Zk, YbZ.T)
            rec["B"] = {"share_of_within_type_variance_removed": 1.0 - float((Yb ** 2).sum()) / totk,
                        "closed_form_rel_diff": rel(S_b, Yb.T @ Yb)}
            rec["C"] = {"design_rank": rank_c, "design_condition": cond_c,
                        "share_of_within_type_variance_removed": 1.0 - float((Ec ** 2).sum()) / totk,
                        "share_of_group_centred_variance_removed_by_the_covariates": 1.0 - float((Ec ** 2).sum()) / float((Yb ** 2).sum()),
                        "closed_form_rel_diff": rel(S_c, Ec.T @ Ec)}
            # addition, no rule reads it: the covariates centred on the donor group as well (joint regression)
            Zc = Zk[:, 1:] - pd.DataFrame(Zk[:, 1:]).groupby(gk).transform("mean").to_numpy()
            Ej, rank_j, _ = residualize(Yb, Zc)
            rec["C_joint"] = {"design_rank": rank_j, "share_of_within_type_variance_removed": 1.0 - float((Ej ** 2).sum()) / totk}
            lab = np.full(int(mask.sum()), t, dtype=object)
            for v, arr in (("B", Yb), ("C", Ec), ("U_same_as_B", Yk), ("C_joint", Ej)):
                coords[v][sp]["X"].append(arr)
                coords[v][sp]["ct"].append(lab)
            keep_idx.setdefault(sp, []).append(idx[mask])
    cell_data = {v: {sp: {"X_pca": np.vstack(coords[v][sp]["X"]), "cell_types": np.concatenate(coords[v][sp]["ct"]).astype(str)}
                     for sp in SPECIES} for v in coords}
    kept_cells = {sp: np.sort(np.concatenate(keep_idx[sp])) if keep_idx.get(sp) else np.array([], dtype=int) for sp in SPECIES}
    return cell_data, per, kept_types, kept_cells


def layer2(t3b, rv4, cell_data, R, pca, gene_names, symbol, label, random_rotation=True):
    """Every Layer 2 statistic of PLAN.md from one set of coordinates, by the deposited functions."""
    quiet = io.StringIO()
    with contextlib.redirect_stdout(quiet):
        eigen = t3b.compute_covariance_eigen(cell_data, label)
        align = t3b.compute_alignment_scores(eigen, R, label)
        perm_pre, perm_post = t3b.perm_test_label_shuffle(eigen, R)
        perm_rot = t3b.perm_test_random_rotation(eigen, R) if random_rotation else None
        cpc = t3b.common_principal_components(eigen, pca, gene_names, label)
    cts = sorted(set(ct for sp, ct in eigen.keys() if sp == "human"))

    def block(res):
        return {f"k={k}": {"observed": float(res[k]["observed"]), "null_mean": float(res[k]["null"].mean()),
                           "null_sd": float(res[k]["null"].std()), "p": float(res[k]["p_value"]),
                           "n_null_geq_observed": int(np.sum(res[k]["null"] >= res[k]["observed"])),
                           "exceeds_null_at_0.05": bool(res[k]["p_value"] < ALPHA and res[k]["observed"] > res[k]["null"].mean())}
                for k in t3b.K_VALUES}

    drivers, n_ribo = {}, 0
    for ct in cts:
        ens, loading = cpc[ct]["top5_genes"][0]
        sym = symbol.get(ens, "")
        ribo = bool(rv4.RIBO.match(sym))
        n_ribo += ribo
        drivers[ct] = {"rank1_ensembl_id": ens, "rank1_symbol": sym, "loading": float(loading), "ribosomal": ribo,
                       "top5_ensembl_ids": [g for g, _ in cpc[ct]["top5_genes"]],
                       "top5_symbols": [symbol.get(g, "") for g, _ in cpc[ct]["top5_genes"]],
                       "cpc1_var_frac_human": cpc[ct]["cpc1_var_frac_human"], "cpc1_var_frac_mouse": cpc[ct]["cpc1_var_frac_mouse"]}
    out = {"n_types": len(cts),
           "cells": {sp: int(len(cell_data[sp]["cell_types"])) for sp in SPECIES},
           "mean_S": {f"k={k}": {"pre": float(align[align.k == k]["S_pre"].mean()), "post": float(align[align.k == k]["S_post"].mean())}
                      for k in t3b.K_VALUES},
           "label_shuffle_pre": block(perm_pre), "label_shuffle_post": block(perm_post),
           "random_rotation_post": block(perm_rot) if perm_rot is not None else None,
           "per_type_S": {ct: {f"k={int(r.k)}": {"S_pre": float(r.S_pre), "S_post": float(r.S_post)} for r in g.itertuples()}
                          for ct, g in align.groupby("cell_type")},
           "n_cells_per_type": {ct: {sp: int(eigen[(sp, ct)]["n_cells"]) for sp in SPECIES} for ct in cts},
           "cpc1_rank1_drivers": drivers, "n_ribosomal_rank1": int(n_ribo),
           # descriptive, no rule reads it: ribosomal-protein genes among the five largest |loadings| of CPC1
           "top5_ribosomal_no_rule": {
               "types_with_at_least_3_of_top5_ribosomal": int(sum(sum(bool(rv4.RIBO.match(x)) for x in d["top5_symbols"]) >= 3 for d in drivers.values())),
               "types_with_no_ribosomal_gene_in_top5": int(sum(sum(bool(rv4.RIBO.match(x)) for x in d["top5_symbols"]) == 0 for d in drivers.values())),
               "share_of_top5_genes_that_are_ribosomal": float(np.mean([bool(rv4.RIBO.match(x)) for d in drivers.values() for x in d["top5_symbols"]]))},
           "ribosomal_rank1_symbols": dict(pd.Series([d["rank1_symbol"] for d in drivers.values() if d["ribosomal"]]).value_counts())}
    return out, align


def spearman_block(t3b, a_unadj, a_adj):
    m = a_unadj.merge(a_adj, on=["cell_type", "k"], suffixes=("_u", "_a"), validate="one_to_one")
    out = {}
    for k in t3b.K_VALUES:
        s = m[m.k == k]
        for stage in ("pre", "post"):
            rho, p = sstats.spearmanr(s[f"S_{stage}_u"], s[f"S_{stage}_a"])
            out[f"k={k}_{stage}"] = {"rho": float(rho), "p": float(p), "n": int(len(s))}
    return out


def stage_analyze():
    t_start = time.time()
    start_memory_guard(t_start)
    rv4 = load_rv4()
    t3b = rv4.load_t3b()
    assert t3b.SEED == 42 and t3b.N_PERM == 10_000 and t3b.K_VALUES == [1, 3, 5]
    floor = 1.0 / (t3b.N_PERM + 1)
    quiet = io.StringIO()
    with contextlib.redirect_stdout(quiet):
        pca, cell_types_35, gene_names = t3b.reconstruct_pca()
    proc = json.load(open(t3b.OUTPUT_SCALED / "procrustes_results_35.json"))
    R = np.array(proc["procrustes"]["rotation_matrix"])
    orth = pd.read_csv(rv4.ORTHOLOGS)
    symbol = dict(zip(orth["human_ensembl_id"], orth["human_gene_name"].astype(str)))

    # ---- cells, through the RV4 script -----------------------------------------------------------
    cell, cell_info = rv4.project_gate1_cells(pca, gene_names)
    obs = read_obs(rv4)
    types = sorted(cell_types_35)
    census_rec = json.load(open(DATA / "census_read.json"))
    cov_summary, ranges, alt = {}, [], {}
    for sp in SPECIES:
        o = obs[sp]["obs"]
        assert (o["cell_type"].to_numpy() == cell[sp]["cell_types"]).all(), f"{sp}: obs order differs from the projected cells"
        cz = pd.read_csv(DATA / f"census_obs_{sp}.csv")
        assert (cz["soma_joinid"].to_numpy() == o["soma_joinid"].to_numpy()).all()
        assert obs[sp]["n_genes"] == len(gene_names) == 16959
        o["raw_sum"] = cz["raw_sum"].to_numpy(dtype=np.float64)
        o["census_nnz"] = cz["nnz"].to_numpy(dtype=np.int64)
        o["n_measured_vars"] = cz["n_measured_vars"].to_numpy(dtype=np.int64)
        assert (o["raw_sum"] > 0).all() and (o["x_nnz"] > 0).all()
        o["detection_rate"] = o["x_nnz"] / float(obs[sp]["n_genes"])
        o["log10_total"] = np.log10(o["raw_sum"])
        o["detection_rate_census"] = o["census_nnz"] / o["n_measured_vars"]
        cov_summary[sp] = {
            "cells": int(len(o)), "stored_zeros_in_X": obs[sp]["stored_zeros"], "min_stored_value_of_X": obs[sp]["min_stored_value"],
            "donor_id_values": int(o["donor_id"].nunique()), "animals_or_donors": int(o["unit"].nunique()),
            "donor_by_assay_groups": int(o["group"].nunique()), "unparsed_donor_labels": sorted(o.loc[o["unit"].str.startswith("unparsed:"), "donor_id"].unique()),
            "pooled_donor_labels": sorted(o.loc[o["unit"].str.startswith("pooled:"), "donor_id"].unique()),
            "spearman_detection_vs_log10_total": float(sstats.spearmanr(o["detection_rate"], o["log10_total"]).correlation),
            "spearman_x_nnz_vs_census_nnz": float(sstats.spearmanr(o["x_nnz"], o["census_nnz"]).correlation),
            "median_x_nnz_over_census_nnz": float(np.median(o["x_nnz"] / o["census_nnz"])),
            "n_measured_vars_values": {str(k): int(v) for k, v in o["n_measured_vars"].value_counts().items()}}
        for assay, g in [("all assays", o)] + sorted(o.groupby("assay"), key=lambda kv: -len(kv[1])):
            def q(col):
                v = g[col].to_numpy(dtype=np.float64)
                return {"min": float(v.min()), "p05": float(np.percentile(v, 5)), "median": float(np.median(v)),
                        "p95": float(np.percentile(v, 95)), "max": float(v.max())}
            ranges.append({"species": sp, "assay": assay, "cells": int(len(g)), "types": int(g["cell_type"].nunique()),
                           "groups": int(g["group"].nunique()), "detection_rate": q("detection_rate"), "genes_detected_of_16959": q("x_nnz"),
                           "raw_sum": q("raw_sum"), "log10_raw_sum": q("log10_total"), "census_nnz": q("census_nnz")})
    assert not cov_summary["mouse"]["unparsed_donor_labels"]
    log(f"cells and covariates ready; peak RSS {peak_rss_bytes() / 1024 ** 3:.2f} GiB")

    # ---- gate: the unadjusted statistics on all 35 types against RV4 --------------------------------
    full = {sp: {"X_pca": cell[sp]["X_pca"], "cell_types": cell[sp]["cell_types"]} for sp in SPECIES}
    u_all, a_all = layer2(t3b, rv4, full, R, pca, gene_names, symbol, "35type")
    r4 = json.load(open(RV4_JSON))
    diffs, p_equal, null_diffs = {}, {}, {}
    for k in t3b.K_VALUES:
        for stage in ("pre", "post"):
            diffs[f"mean_S_k={k}_{stage}"] = abs(u_all["mean_S"][f"k={k}"][stage] - r4["step2_mean_S"][f"k={k}_{stage}"]["recomputed"])
        for name in ("label_shuffle_pre", "label_shuffle_post", "random_rotation_post"):
            d4 = r4["step2_permutation_tests"][name]["by_k"][f"k={k}"]
            mine = u_all[name][f"k={k}"]
            p_equal[f"{name}_k={k}"] = bool(mine["p"] == d4["recomputed_p"] and mine["n_null_geq_observed"] == d4["n_null_geq_observed"])
            null_diffs[f"{name}_k={k}"] = abs(mine["null_mean"] - d4["recomputed_null_mean"])
    per_type_diff = max(abs(u_all["per_type_S"][ct][f"k={k}"][col] - r4["step2_per_type_scores"]["scores"][ct][f"k={k}"][col])
                        for ct in types for k in t3b.K_VALUES for col in ("S_pre", "S_post"))
    same_driver = sum(u_all["cpc1_rank1_drivers"][ct]["rank1_ensembl_id"] == r4["step2_cpc1_rank1_drivers"][ct]["rank1_ensembl_id"] for ct in types)
    same_top5 = sum(u_all["cpc1_rank1_drivers"][ct]["top5_ensembl_ids"] == r4["step2_cpc1_rank1_drivers"][ct]["top5_ensembl_ids"] for ct in types)
    max_loading_diff = max(abs(u_all["cpc1_rank1_drivers"][ct]["loading"] - r4["step2_cpc1_rank1_drivers"][ct]["loading"]) for ct in types)
    gate = {"rule": "PLAN.md: the unadjusted statistics on all 35 types equal RV4's",
            "compared_with": str(RV4_JSON.name) + ' ("recomputed" values)',
            "n_types": u_all["n_types"], "mean_S_abs_diff": diffs, "max_abs_diff_mean_S": max(diffs.values()),
            "p_and_null_counts_identical": p_equal, "all_nine_p_identical": bool(all(p_equal.values())),
            "max_abs_diff_null_mean": max(null_diffs.values()),
            "max_abs_diff_per_type_S": per_type_diff, "per_type_S_values_compared": 35 * 3 * 2,
            "types_with_same_rank1_driver": int(same_driver), "types_with_same_top5_in_order": int(same_top5),
            "max_abs_diff_rank1_loading": max_loading_diff,
            "n_ribosomal_rank1": u_all["n_ribosomal_rank1"], "n_ribosomal_rank1_rv4": r4["step3_counts"]["n_ribosomal_rank1"]}
    gate["bitwise_equal"] = bool(gate["max_abs_diff_mean_S"] == 0 and per_type_diff == 0 and gate["max_abs_diff_null_mean"] == 0 and max_loading_diff == 0)
    gate["passed"] = bool(u_all["n_types"] == 35 and gate["max_abs_diff_mean_S"] == 0 and per_type_diff == 0 and gate["all_nine_p_identical"]
                          and gate["max_abs_diff_null_mean"] == 0 and same_driver == 35 and same_top5 == 35
                          and u_all["n_ribosomal_rank1"] == r4["step3_counts"]["n_ribosomal_rank1"] == 25)
    log(f"gate {'PASSED' if gate['passed'] else 'FAILED'}: max |dS| mean {gate['max_abs_diff_mean_S']:.1e}, per type {per_type_diff:.1e}")
    if not gate["passed"]:
        json.dump({"test": "RV14", "gate": gate, "stopped": "the gate failed (PLAN.md: if not, stop)", "unadjusted_all_35_types": u_all},
                  open(OUT_JSON, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
        print("GATE FAILED", json.dumps(gate, indent=1))
        sys.exit(2)

    # ---- the three versions -------------------------------------------------------------------------
    cell_data, per, kept_types, kept_cells = build_versions(cell, obs, types, "detection_rate")
    res, aligns = {}, {}
    for v in ("A", "B", "C", "U_same_as_B"):
        res[v], aligns[v] = layer2(t3b, rv4, cell_data[v], R, pca, gene_names, symbol, f"35type_{v}")
        log(f"version {v}: types {res[v]['n_types']}, cells {res[v]['cells']}, k=5 pre {res[v]['mean_S']['k=5']['pre']:.4f} "
            f"(p {res[v]['label_shuffle_pre']['k=5']['p']:.4g}) post {res[v]['mean_S']['k=5']['post']:.4f} "
            f"(p {res[v]['label_shuffle_post']['k=5']['p']:.4g}), ribosomal {res[v]['n_ribosomal_rank1']}")
    unadj_for = {"A": ("unadjusted, all 35 types and all cells (the gate run)", u_all, a_all),
                 "B": ("unadjusted, the types and cells kept under B", res["U_same_as_B"], aligns["U_same_as_B"]),
                 "C": ("unadjusted, the types and cells kept under C (the same as under B)", res["U_same_as_B"], aligns["U_same_as_B"])}
    versions = {}
    for v in ("A", "B", "C"):
        label, u, au = unadj_for[v]
        versions[v] = {"adjusted": res[v], "unadjusted_on_the_same_types_and_cells": {"what": label, **u},
                       "spearman_unadjusted_vs_adjusted_per_type_S": spearman_block(t3b, au, aligns[v]),
                       "spearman_full_data_unadjusted_vs_adjusted_per_type_S_no_rule": (
                           spearman_block(t3b, a_all[a_all.cell_type.isin(kept_types)], aligns[v]) if v != "A" else None),
                       "types_with_same_rank1_driver_as_unadjusted_same_cells": int(sum(
                           res[v]["cpc1_rank1_drivers"][ct]["rank1_ensembl_id"] == u["cpc1_rank1_drivers"][ct]["rank1_ensembl_id"]
                           for ct in res[v]["cpc1_rank1_drivers"]))}

    def summary(vals):
        a = np.array(vals, dtype=np.float64)
        return {"min": float(a.min()), "median": float(np.median(a)), "max": float(a.max())}
    removed = {v: {sp: summary([per[t][sp][v]["share_of_within_type_variance_removed"] for t in (types if v == "A" else kept_types)])
                   for sp in SPECIES} for v in ("A", "B", "C")}
    kept = {"rule": f"groups (donor by assay) with fewer than {MIN_GROUP_CELLS} cells of the type are dropped; a type is kept only if both species have at least {MIN_GROUPS} such groups",
            "types_kept": len(kept_types), "types_dropped": [t for t in types if t not in kept_types],
            "cells_kept": {sp: int(len(kept_cells[sp])) for sp in SPECIES}, "cells_all": {sp: int(len(cell[sp]["cell_types"])) for sp in SPECIES},
            "cells_dropped": {sp: int(len(cell[sp]["cell_types"]) - len(kept_cells[sp])) for sp in SPECIES},
            "groups_kept_per_type": {sp: summary([per[t][sp]["groups_ge50"] for t in kept_types]) for sp in SPECIES},
            "cells_kept_per_type": {sp: summary([per[t][sp]["cells_in_groups_ge50"] for t in kept_types]) for sp in SPECIES},
            "types_with_exactly_two_groups": {sp: [t for t in kept_types if per[t][sp]["groups_ge50"] == 2] for sp in SPECIES},
            "distinct_groups_among_kept_cells": {sp: int(obs[sp]["obs"].loc[kept_cells[sp], "group"].nunique()) for sp in SPECIES},
            "distinct_animals_or_donors_among_kept_cells": {sp: int(obs[sp]["obs"].loc[kept_cells[sp], "unit"].nunique()) for sp in SPECIES}}

    # ---- additions, no rule reads them ----------------------------------------------------------------
    closed_form = {v: float(max(per[t][sp][v]["closed_form_rel_diff"] for t in (types if v == "A" else kept_types) for sp in SPECIES))
                   for v in ("A", "B", "C")}
    rj, alj = layer2(t3b, rv4, cell_data["C_joint"], R, pca, gene_names, symbol, "35type_C_joint", random_rotation=False)
    c_joint = {"what": "C with the two covariates centred on the donor group as well, i.e. the residuals of the joint regression of the "
                       "coordinates on donor group and the two covariates; the registered C regresses the group-centred coordinates on the uncentred covariates",
               "mean_S": rj["mean_S"], "label_shuffle_pre": rj["label_shuffle_pre"], "label_shuffle_post": rj["label_shuffle_post"],
               "n_ribosomal_rank1": rj["n_ribosomal_rank1"], "n_types": rj["n_types"],
               "share_of_within_type_variance_removed": {sp: {"median": float(np.median([per[t][sp]["C_joint"]["share_of_within_type_variance_removed"] for t in kept_types]))}
                                                         for sp in SPECIES},
               "spearman_registered_C_vs_joint_per_type_S": spearman_block(t3b, aligns["C"], alj),
               "types_with_same_rank1_driver_as_registered_C": int(sum(
                   rj["cpc1_rank1_drivers"][ct]["rank1_ensembl_id"] == res["C"]["cpc1_rank1_drivers"][ct]["rank1_ensembl_id"] for ct in rj["cpc1_rank1_drivers"]))}
    ribo_u = {ct: d["ribosomal"] for ct, d in u_all["cpc1_rank1_drivers"].items()}
    driver_table = {v: {"ribosomal_under_both": int(sum(ribo_u[ct] and d["ribosomal"] for ct, d in res[v]["cpc1_rank1_drivers"].items())),
                        "ribosomal_unadjusted_only": int(sum(ribo_u[ct] and not d["ribosomal"] for ct, d in res[v]["cpc1_rank1_drivers"].items())),
                        "ribosomal_in_this_version_only": int(sum((not ribo_u[ct]) and d["ribosomal"] for ct, d in res[v]["cpc1_rank1_drivers"].items())),
                        "ribosomal_under_neither": int(sum((not ribo_u[ct]) and not d["ribosomal"] for ct, d in res[v]["cpc1_rank1_drivers"].items())),
                        "same_rank1_gene_as_unadjusted_all_cells": int(sum(
                            u_all["cpc1_rank1_drivers"][ct]["rank1_ensembl_id"] == d["rank1_ensembl_id"] for ct, d in res[v]["cpc1_rank1_drivers"].items())),
                        "rank1_symbols": dict(pd.Series([d["rank1_symbol"] for d in res[v]["cpc1_rank1_drivers"].values()]).value_counts())}
                    for v in ("A", "B", "C", "U_same_as_B")}
    driver_table["unadjusted_all_cells"] = {"rank1_symbols": dict(pd.Series([d["rank1_symbol"] for d in u_all["cpc1_rank1_drivers"].values()]).value_counts())}
    for v, r in (("A", res["A"]), ("B", res["B"]), ("C", res["C"]), ("U_same_as_B", res["U_same_as_B"]), ("unadjusted_all_cells", u_all)):
        driver_table[v]["top5_ribosomal"] = r["top5_ribosomal_no_rule"]

    # ---- addition, no rule reads it: A and C with the detection rate from Census nnz -------------------
    cd_alt, _, kt_alt, _ = build_versions(cell, obs, types, "detection_rate_census")
    assert kt_alt == kept_types
    for v in ("A", "C"):
        r, al = layer2(t3b, rv4, cd_alt[v], R, pca, gene_names, symbol, f"35type_{v}_census_nnz", random_rotation=False)
        alt[v] = {"mean_S": r["mean_S"], "label_shuffle_pre": r["label_shuffle_pre"], "label_shuffle_post": r["label_shuffle_post"],
                  "n_ribosomal_rank1": r["n_ribosomal_rank1"],
                  "max_abs_diff_per_type_S_vs_main_version": float(max(
                      abs(r["per_type_S"][ct][kk][c] - res[v]["per_type_S"][ct][kk][c]) for ct in r["per_type_S"] for kk in r["per_type_S"][ct] for c in ("S_pre", "S_post"))),
                  "types_with_same_rank1_driver_as_main_version": int(sum(
                      r["cpc1_rank1_drivers"][ct]["rank1_ensembl_id"] == res[v]["cpc1_rank1_drivers"][ct]["rank1_ensembl_id"] for ct in r["cpc1_rank1_drivers"]))}

    # ---- the reading rules (PLAN.md), named and not interpreted ---------------------------------------
    def holds(v, k):
        a = versions[v]["adjusted"]
        return bool(a["label_shuffle_pre"][f"k={k}"]["exceeds_null_at_0.05"] and a["label_shuffle_post"][f"k={k}"]["exceeds_null_at_0.05"])

    def cell_of(v, k):
        a = versions[v]["adjusted"]
        return {stage: {"S": a["mean_S"][f"k={k}"][stage], "null_mean": a[f"label_shuffle_{stage}"][f"k={k}"]["null_mean"],
                        "p": a[f"label_shuffle_{stage}"][f"k={k}"]["p"], "p_is_floor": bool(a[f"label_shuffle_{stage}"][f"k={k}"]["p"] == floor),
                        "exceeds_null_at_0.05": a[f"label_shuffle_{stage}"][f"k={k}"]["exceeds_null_at_0.05"]} for stage in ("pre", "post")}
    k5 = {v: {**cell_of(v, 5), "holds": holds(v, 5)} for v in ("A", "B", "C")}
    failing = [v for v in ("A", "B", "C") if not k5[v]["holds"]]
    ribo = {"unadjusted": u_all["n_ribosomal_rank1"], "A": res["A"]["n_ribosomal_rank1"], "B": res["B"]["n_ribosomal_rank1"],
            "C": res["C"]["n_ribosomal_rank1"], "unadjusted_on_the_types_and_cells_of_B_and_C": res["U_same_as_B"]["n_ribosomal_rank1"],
            "of_types": {"unadjusted": u_all["n_types"], "A": res["A"]["n_types"], "B": res["B"]["n_types"], "C": res["C"]["n_types"]}}
    ribo_tied = bool(ribo["A"] < RIBO_BELOW or ribo["C"] < RIBO_BELOW)
    k1 = {v: {**cell_of(v, 1), "holds": holds(v, 1)} for v in ("A", "B", "C")}
    k1_all = all(k1[v]["holds"] for v in ("A", "B", "C"))
    rr_disagree = [f"{v} k={k}" for v in ("A", "B", "C") for k in t3b.K_VALUES
                   if (versions[v]["adjusted"]["random_rotation_post"][f"k={k}"]["p"] < ALPHA) != (versions[v]["adjusted"]["label_shuffle_post"][f"k={k}"]["p"] < ALPHA)]
    rules = {
        "orientation_claim": {
            "rule": "stays as written if, under each of A, B and C, mean S at k = 5 exceeds its null at p < 0.05 both before and after rotation",
            "k=5": k5, "versions_under_which_it_fails": failing,
            "branch": "first branch: the claim stays as written" if not failing else
                      "second branch: it fails under " + ", ".join(failing) + "; the abstract and Discussion name the adjustment that removes it and limit the claim to the unadjusted data"},
        "ribosomal_caveat": {
            "rule": f"the text gives the number of types with a ribosomal-protein rank-1 driver for each version; if the number under A or C is below {RIBO_BELOW}, "
                    "the ribosomal dominance is tied to library complexity; otherwise the adjustment does not remove it",
            "counts": ribo, "below_18_under_A_or_C": ribo_tied,
            "branch": "first branch: the text says the ribosomal dominance is tied to library complexity" if ribo_tied else
                      "second branch: the text says the adjustment does not remove it"},
        "k=1": {
            "rule": "reported as found, with its p, for each version; the existing caveat stays unless k = 1 exceeds its null at p < 0.05 before and after rotation under all three versions",
            "k=1": k1, "exceeds_before_and_after_under_all_three": bool(k1_all),
            "branch": "the existing caveat stays" if not k1_all else "k = 1 exceeds its null before and after rotation under all three versions: the condition for keeping the caveat is not met"},
        "spearman": {"rule": "the Spearman correlation across types between unadjusted and adjusted per-type S is reported for each version, without a rule",
                     "by_version": {v: versions[v]["spearman_unadjusted_vs_adjusted_per_type_S"] for v in ("A", "B", "C")}},
        "null_read_by_the_rules": "label shuffle (the permutation null of both the pre- and the post-rotation mean S, as in RV4's gate)",
        "cells_where_the_random_rotation_null_gives_a_different_decision_at_0.05": rr_disagree,
    }

    wall = round(time.time() - t_start, 1)
    out = {
        "test": "RV14", "plan": "analysis/redteam/revision/PLAN.md, 'Definitions common to RV14 and RV15' and 'RV14: primary pair' (commit 93820d5)",
        "script": "analysis/redteam/revision/rv14_layer2_primary_sensitivity.py",
        "inputs": {"cells": {sp: str(rv4.CELLS[sp]) for sp in SPECIES}, "through": "rv4_layer2_primary_gate.py (load_t3b, project_gate1_cells) and scripts/t3b_ellipsoid_alignment.py",
                   "census": census_rec, "seeds": {"label_shuffle": "numpy.random.RandomState(42), 10,000 permutations, one stream for pre and post",
                                                   "random_rotation": "numpy.random.RandomState(43), 10,000 rotations"},
                   "permutation_floor": floor},
        "cells": cell_info,
        "covariates": {"detection_rate": "stored non-zero values of the cell's row of X (16,959 genes) / 16,959; X holds no stored zero",
                       "total_count": "Census raw_sum by soma_joinid, census_version 2025-11-08; the covariate is log10(raw_sum)",
                       "donor_group": "donor by assay; mouse donor_id mapped to animals or pools by animal() (LOOKUPS_brief3.md L1)",
                       "by_species": cov_summary, "ranges_by_species_and_assay": ranges},
        "gate": gate,
        "kept_under_B_and_C": kept,
        "per_type": per,
        "versions": versions,
        "share_of_within_type_variance_removed_no_rule": removed,
        "rank1_driver_changes_no_rule": driver_table,
        "addition_C_with_covariates_centred_on_the_donor_group_no_rule": c_joint,
        "check_closed_form_scatter_max_rel_diff_no_rule": {"what": "largest relative Frobenius difference, over species and types, between each version's scatter matrix "
                                                                   "computed from the adjusted coordinates and the closed form from sums and cross-products", **closed_form},
        "addition_detection_rate_from_census_nnz_no_rule": {"what": "versions A and C with detection rate = Census nnz / n_measured_vars in place of the stored non-zeros of X over 16,959", **alt},
        "reading_rules": rules,
        "resources": {"wall_time_sec": wall, "peak_rss_bytes": peak_rss_bytes(), "peak_rss_gib": round(peak_rss_bytes() / 1024 ** 3, 3), "memory_limit_gib": 20},
    }
    with open(OUT_JSON, "w") as f:
        json.dump(out, f, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))

    print("GATE", "PASSED" if gate["passed"] else "FAILED", json.dumps({k: gate[k] for k in ("max_abs_diff_mean_S", "max_abs_diff_per_type_S", "all_nine_p_identical", "types_with_same_rank1_driver", "n_ribosomal_rank1", "bitwise_equal")}))
    print(f"kept under B and C: {kept['types_kept']} types; cells {kept['cells_kept']} of {kept['cells_all']}")
    for v, (label, u, _) in unadj_for.items():
        for name, r in (("adjusted", res[v]), ("unadjusted, same cells", u)):
            print(f"  {v} {name:<23} " + "  ".join(
                f"k={k} pre {r['mean_S'][f'k={k}']['pre']:.4f} (p {r['label_shuffle_pre'][f'k={k}']['p']:.4g}) post {r['mean_S'][f'k={k}']['post']:.4f} (p {r['label_shuffle_post'][f'k={k}']['p']:.4g})"
                for k in t3b.K_VALUES) + f"  ribosomal {r['n_ribosomal_rank1']}/{r['n_types']}")
    for name in ("orientation_claim", "ribosomal_caveat", "k=1"):
        print(f"  rule {name}: {rules[name]['branch']}")
    print(f"  random-rotation null disagrees with the label shuffle at: {rr_disagree}")
    print(f"  closed-form check, largest relative difference: {closed_form}")
    print(f"  C joint (addition): k=5 pre {rj['mean_S']['k=5']['pre']:.4f} (p {rj['label_shuffle_pre']['k=5']['p']:.4g}) post {rj['mean_S']['k=5']['post']:.4f} "
          f"(p {rj['label_shuffle_post']['k=5']['p']:.4g}) ribosomal {rj['n_ribosomal_rank1']}/{rj['n_types']}")
    for v in ("A", "C"):
        print(f"  {v} with Census nnz (addition): k=5 pre {alt[v]['mean_S']['k=5']['pre']:.4f} post {alt[v]['mean_S']['k=5']['post']:.4f} ribosomal {alt[v]['n_ribosomal_rank1']}")
    print(f"  wall {wall} s, peak RSS {peak_rss_bytes() / 1024 ** 3:.2f} GiB")


if __name__ == "__main__":
    stage = sys.argv[1] if len(sys.argv) > 1 else ""
    if stage == "census":
        stage_census()
    elif stage == "analyze":
        stage_analyze()
    else:
        raise SystemExit("usage: rv14_layer2_primary_sensitivity.py census | analyze")
