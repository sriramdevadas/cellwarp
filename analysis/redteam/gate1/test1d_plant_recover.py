"""Gate 1, test 1d: semi-parametric plant-and-recover on real cells.

The deposited simulation plants log-normal per-type shifts in a 500-gene Gaussian world. Here the
noise is real: the primary's own Tabula Sapiens cells (62,708 cells, 35 types, 24 donors; rebuilt
and gated by prep1d_primary_cells.py) are split by donor into halves A and B, a known per-type
divergence is planted in B, and the primary pipeline is run on A vs planted B.

Every operational choice is fixed in IMPLEMENTATION_NOTES.md (1d); in brief:
  split     12 of 24 donors per half, uniform, rejection-sampled until every type has >= 100
            cells in each half; 20 distinct partitions from one RNG seeded 42
  plant     m = exp(RIGIDITY_SPREAD * z), z ~ N(0,1), m /= mean(m)   (the deposited toy's draw)
            random direction  delta_i = s * m_i * u_i,  u_i a random unit vector over genes
            identity axis     delta_i = s * m_i * (cA_i - mean_k cA_k), A's own centroids
            added after log1p CP10K to every B cell of type i (identity-checked at the centroid)
  pipeline  centroids -> pca_reduce_centroids (95%) -> procrustes_align(A, planted B)
            -> per-type residual; obs/null = distance / median(permutation_test(..., 1000, 42))
  calibrate per replicate and plant model, on all cells of each half (the nominal 2,000 level),
            s by doubling then bisection to obs/null = 0.52 (+/- 0.002); s then held fixed
  levels    100, 250, 500, 1,000, 2,000 cells per type per half, nested subsamples
  recovery  Spearman(residual, m); also pearson_dist and pearson_dist_genestd from 1b's
            divergences() on the same centroids

Pre-specified reading (PLAN.md, 1d): median recovery at 2,000 cells >= 0.80 -> the toy ceiling
is a property of the toy model; <= 0.55 -> the ceiling replicates on real data; in between ->
partial, no verdict. A rise of > 0.10 from 100 to 2,000 cells -> "more cells do not help" needs
revision. Alignment-free metrics better than Procrustes by > 0.15 in median -> method-specific
ceiling. Caveat (PLAN.md): a planted shift is one model of divergence; two are run so the
conclusion does not rest on one.

Usage (repo root):  python analysis/redteam/gate1/test1d_plant_recover.py
"""
import contextlib, importlib.util, io, json, sys, time, warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

warnings.filterwarnings("ignore")
sys.path.insert(0, "src")
import anndata as ad  # noqa: E402
from cellwarp.procrustes import pca_reduce_centroids, permutation_test, procrustes_align  # noqa: E402

HERE = Path(__file__).resolve().parent
CELLS = Path("data/redteam_gate1/ts_primary_cells.h5ad")
SEED, N_REP, N_HALF_DONORS, MIN_HALF = 42, 20, 12, 100
LEVELS = [100, 250, 500, 1000, 2000]
TARGET, WINDOW, BISECT_TOL, N_PERM = 0.52, 0.02, 0.002, 1000
S0, S_MAX, MAX_BISECT = 0.01, 1e4, 40
MODELS = ("random_direction", "identity_axis")


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


divergences = load_module("g1b", HERE / "gate1_genespace_concordance.py").divergences
_sim_ns = {"__name__": "_sim_defs", "__file__": str(Path("analysis/simulation_study/simulation_study.py").resolve())}
exec(compile(Path("analysis/simulation_study/simulation_study.py").read_text(), "simulation_study.py", "exec"), _sim_ns)
SPREAD = float(_sim_ns["RIGIDITY_SPREAD"])


def rho(a, b):
    return float(spearmanr(a, b).correlation)


def pipeline(cA, cB, types, genes, with_null=True):
    """The primary pipeline on two centroid matrices (types x genes); A is the reference."""
    H = pd.DataFrame(cA, index=types, columns=genes)
    M = pd.DataFrame(cB, index=types, columns=genes)
    with contextlib.redirect_stdout(io.StringIO()):
        hp, mp, pca, ct = pca_reduce_centroids(H, M)
        r = procrustes_align(hp, mp)
        null = permutation_test(hp, mp, n_permutations=N_PERM, seed=SEED)[1] if with_null else None
    assert ct == list(types)
    resid = np.linalg.norm(r.aligned_target - r.centered_reference, axis=1)
    out = {"resid": resid, "distance": float(r.distance), "k": int(pca.n_components_)}
    if with_null:
        out["obs_null"] = float(r.distance / np.median(null))
    return out


def draw_splits(M, donors):
    """20 distinct 12/12 donor partitions with >= MIN_HALF cells of every type in each half."""
    rng = np.random.default_rng(SEED)
    tot = M.sum(1)
    splits, seen, tries = [], set(), 0
    while len(splits) < N_REP:
        tries += 1
        a = np.zeros(len(donors), bool)
        a[rng.permutation(len(donors))[:N_HALF_DONORS]] = True
        key = frozenset([tuple(np.where(a)[0]), tuple(np.where(~a)[0])])
        if key in seen:
            continue
        nA = M[:, a].sum(1)
        if (nA >= MIN_HALF).all() and ((tot - nA) >= MIN_HALF).all():
            seen.add(key)
            splits.append(a)
    return splits, tries


def calibrate(cA, cB, delta, types, genes):
    """Scale s so that obs/null of (A, B + s*delta) is 0.52; returns s and the trace."""
    trace = []

    def f(s):
        v = pipeline(cA, cB + s * delta, types, genes)["obs_null"]
        trace.append((float(s), v))
        return v
    f0 = f(0.0)
    if f0 >= TARGET - BISECT_TOL:
        return 0.0, f0, trace, "unplanted pair already at or above target"
    lo, flo, hi = 0.0, f0, S0
    fhi = f(hi)
    while fhi < TARGET and hi < S_MAX:
        lo, flo, hi = hi, fhi, hi * 2
        fhi = f(hi)
    if fhi < TARGET:
        s_best, v_best = max(trace, key=lambda x: x[1])
        return s_best, v_best, trace, "target not reached by s_max"
    for _ in range(MAX_BISECT):
        mid = 0.5 * (lo + hi)
        fm = f(mid)
        if abs(fm - TARGET) <= BISECT_TOL:
            return mid, fm, trace, "ok"
        lo, hi = (mid, hi) if fm < TARGET else (lo, mid)
    s_best, v_best = min(trace, key=lambda x: abs(x[1] - TARGET))
    return s_best, v_best, trace, "bisection did not reach tolerance"


def summary(v):
    v = np.asarray(v, float)
    q1, med, q3 = np.percentile(v, [25, 50, 75])
    return {"median": float(med), "q1": float(q1), "q3": float(q3), "iqr": float(q3 - q1), "n": int(len(v))}


def main():
    t0 = time.time()
    gate = json.load(open(HERE / "prep1d_primary_cells.json")).get("faithfulness_gate", {})
    adata = ad.read_h5ad(CELLS)
    X = adata.X.tocsr()
    types = sorted(adata.obs["cell_type"].astype(str).unique())
    genes = list(adata.var_names)
    ct = adata.obs["cell_type"].astype(str).values
    dn = adata.obs["donor_id"].astype(str).values
    donors = sorted(np.unique(dn))
    M = np.array([[np.sum((ct == t) & (dn == d)) for d in donors] for t in types])
    rows = {t: np.where(ct == t)[0] for t in types}
    splits, tries = draw_splits(M, donors)

    def centroid(idx):
        return np.asarray(X[idx].mean(axis=0), dtype=np.float64).ravel()

    reps, identity_check = [], None
    for r, a in enumerate(splits):
        rng = np.random.default_rng([SEED, r])
        Aset = {donors[i] for i in np.where(a)[0]}
        z = rng.standard_normal(len(types))
        m = np.exp(SPREAD * z)
        m /= m.mean()
        u = rng.standard_normal((len(types), len(genes)))
        u /= np.linalg.norm(u, axis=1, keepdims=True)
        # nested subsample order per type and half
        order = {}
        for t in types:
            inA = np.isin(dn[rows[t]], list(Aset))
            for half, mask in (("A", inA), ("B", ~inA)):
                idx = rows[t][mask]
                order[(t, half)] = idx[rng.permutation(len(idx))]
        cent = {n: {h: np.vstack([centroid(order[(t, h)][:n]) for t in types]) for h in "AB"} for n in LEVELS}
        full = {h: np.vstack([centroid(order[(t, h)]) for t in types]) for h in "AB"}
        assert np.allclose(full["A"], cent[2000]["A"]) and np.allclose(full["B"], cent[2000]["B"])
        spec = full["A"] - full["A"].mean(axis=0)
        unit = {"random_direction": m[:, None] * u, "identity_axis": m[:, None] * spec}

        rec = {"replicate": r, "donors_A": sorted(Aset), "donors_B": sorted(set(donors) - Aset),
               "cells_per_half_full": {t: [int(len(order[(t, 'A')])), int(len(order[(t, 'B')]))] for t in types},
               "m": [float(x) for x in m], "models": {}}
        rec["unplanted_obs_null"] = {str(n): pipeline(cent[n]["A"], cent[n]["B"], types, genes)["obs_null"] for n in LEVELS}
        for model in MODELS:
            s, v, trace, status = calibrate(full["A"], full["B"], unit[model], types, genes)
            delta = s * unit[model]
            if identity_check is None:   # planting at the centroid == planting every cell (mean is linear)
                i0 = 0
                dense = X[order[(types[i0], "B")]].toarray().astype(np.float64) + delta[i0]
                identity_check = float(np.abs(dense.mean(axis=0) - (full["B"][i0] + delta[i0])).max())
                assert identity_check < 1e-4
            lv = {}
            for n in LEVELS:
                cA, cB = cent[n]["A"], cent[n]["B"] + delta
                p = pipeline(cA, cB, types, genes)
                d = divergences(pd.DataFrame(cA, index=types, columns=genes), pd.DataFrame(cB, index=types, columns=genes))
                lv[str(n)] = {"rho_procrustes": rho(p["resid"], m),
                              "rho_pearson_dist": rho(d["pearson_dist"], m),
                              "rho_pearson_dist_genestd": rho(d["pearson_dist_genestd"], m),
                              "rho_procrustes_vs_planted_norm": rho(p["resid"], np.linalg.norm(delta, axis=1)),
                              "obs_null": p["obs_null"], "pca_k": p["k"],
                              "cells_per_type_A": [int(min(n, len(order[(t, 'A')]))) for t in types],
                              "cells_per_type_B": [int(min(n, len(order[(t, 'B')]))) for t in types]}
            rec["models"][model] = {"scale": s, "obs_null_at_scale": v, "calibration_status": status,
                                    "in_window": bool(abs(v - TARGET) <= WINDOW),
                                    "calibration_trace": trace, "levels": lv}
        reps.append(rec)
        print(f"  rep {r:2d}: " + "  ".join(
            f"{mdl[:4]} s={rec['models'][mdl]['scale']:.4g} on={rec['models'][mdl]['obs_null_at_scale']:.3f} "
            f"rho2000={rec['models'][mdl]['levels']['2000']['rho_procrustes']:+.3f}" for mdl in MODELS)
            + f"  [{time.time() - t0:.0f}s]", flush=True)

    # summaries and readings
    metrics = ("rho_procrustes", "rho_pearson_dist", "rho_pearson_dist_genestd", "rho_procrustes_vs_planted_norm", "obs_null")
    summ, readings = {}, {}
    for model in MODELS:
        summ[model] = {str(n): {k: summary([rp["models"][model]["levels"][str(n)][k] for rp in reps]) for k in metrics}
                       for n in LEVELS}
        summ[model]["scale"] = summary([rp["models"][model]["scale"] for rp in reps])
        summ[model]["obs_null_at_scale"] = summary([rp["models"][model]["obs_null_at_scale"] for rp in reps])
        summ[model]["n_in_window"] = int(sum(rp["models"][model]["in_window"] for rp in reps))
        med = {n: summ[model][str(n)]["rho_procrustes"]["median"] for n in LEVELS}
        m2000 = med[2000]
        readings[model] = {
            "median_recovery_2000": m2000,
            "ceiling_rule": ("toy ceiling is a property of the toy model" if m2000 >= 0.80 else
                             "ceiling replicates on real data" if m2000 <= 0.55 else "partial; no verdict"),
            "rise_100_to_2000": med[2000] - med[100],
            "more_cells_rule_triggered": bool(med[2000] - med[100] > 0.10),
            "alignment_free_minus_procrustes": {
                af: {str(n): summ[model][str(n)][af]["median"] - med[n] for n in LEVELS}
                for af in ("rho_pearson_dist", "rho_pearson_dist_genestd")},
            "method_specific_ceiling_at_2000": {
                af: bool(summ[model]["2000"][af]["median"] - m2000 > 0.15)
                for af in ("rho_pearson_dist", "rho_pearson_dist_genestd")}}
    eff = {str(n): {h: summary([c for rp in reps for c in rp["models"][MODELS[0]]["levels"][str(n)][f"cells_per_type_{h}"]])
                    for h in "AB"} for n in LEVELS}
    out = {"config": {"seed": SEED, "n_replicates": N_REP, "levels": LEVELS, "min_cells_per_half": MIN_HALF,
                      "donors_per_half": N_HALF_DONORS, "rigidity_spread": SPREAD, "target_obs_null": TARGET,
                      "window": WINDOW, "bisect_tol": BISECT_TOL, "n_permutations": N_PERM,
                      "obs_null_definition": "procrustes distance / median of label-permutation null"},
           "data": {"cells": int(adata.n_obs), "types": types, "n_types": len(types), "genes": len(genes),
                    "donors": donors, "faithfulness_gate": gate},
           "split": {"attempts": tries, "types_dropped": []},
           "centroid_vs_cell_level_plant_max_abs_diff": identity_check,
           "effective_cells_per_type_per_half": eff,
           "summary": summ, "readings": readings, "replicates": reps,
           "runtime_sec": round(time.time() - t0, 1)}
    with open(HERE / "test1d_plant_recover.json", "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"readings": readings, "scale": {k: summ[k]["scale"] for k in MODELS},
                      "n_in_window": {k: summ[k]["n_in_window"] for k in MODELS}}, indent=1))


if __name__ == "__main__":
    main()
