"""Gate 1 follow-up, V4: mechanics of the plant-and-recover.

Re-runs 1d's replicate loop with 1d's own functions, seeds and draw order, so the random-direction
and identity-axis runs reproduce 1d exactly (gate: per-replicate rho for 1d's three metrics equal
the 1d JSON). It keeps what 1d did not, adding:
1. calibrated scale and achieved obs/null per plant model per cell count;
2. PCA retention, ||W delta_i|| / ||delta_i||, with W the components retained by the joint PCA
   of (A, planted B) at the full level;
3. the full recovery table for Procrustes plus all five 1b metrics, every replicate and per-type
   planted and recovered values;
4. a no-plant control (m_i = 0) at the full level: recovery against the replicate's unapplied m,
   and rho(unplanted residuals, planted random-direction residuals);
5. a direction-change plant at the full level: v_i' = ||v_i|| normalise((1 - a_i) v_i + a_i r_i),
   r_i a random unit vector in the span of the 35 A specificity vectors, a_i = min(1, s m_i / max m),
   s by bisection to obs/null 0.52.
Definitions are fixed in IMPLEMENTATION_NOTES_followup.md (V4).

Rule (PLAN.md, V4): no verdict on the manuscript. If the random-direction PCA retention is
below 0.10, RESULTS.md's 1d verdict is annotated to attribute that result primarily to the PCA step.

Usage (repo root):  python analysis/redteam/gate1/followup/v4_plant_mechanics.py
"""
import contextlib, importlib.util, io, json, sys, time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

sys.path.insert(0, "src")
import anndata as ad  # noqa: E402
from cellwarp.procrustes import pca_reduce_centroids, permutation_test, procrustes_align  # noqa: E402

HERE = Path(__file__).resolve().parent
G1 = HERE.parent
DIV_METRICS = ("pearson_dist", "spearman_dist", "euclidean", "pearson_dist_genestd", "pearson_dist_specificity")
ALL_METRICS = ("procrustes_residual",) + DIV_METRICS


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


t1d = load("t1d", G1 / "test1d_plant_recover.py")
SEED, TARGET, BTOL, NPERM = t1d.SEED, t1d.TARGET, t1d.BISECT_TOL, t1d.N_PERM


def run(cA, cB, types, genes, with_null=True):
    """1d's pipeline, also returning the PCA components and every alignment-free divergence."""
    Hd = pd.DataFrame(cA, index=types, columns=genes)
    Md = pd.DataFrame(cB, index=types, columns=genes)
    with contextlib.redirect_stdout(io.StringIO()):
        hp, mp, pca, ct = pca_reduce_centroids(Hd, Md)
        r = procrustes_align(hp, mp)
        null = permutation_test(hp, mp, n_permutations=NPERM, seed=SEED)[1] if with_null else None
    assert ct == list(types)
    d = t1d.divergences(Hd, Md)
    out = {"procrustes_residual": np.linalg.norm(r.aligned_target - r.centered_reference, axis=1),
           "W": pca.components_, "k": int(pca.n_components_)}
    out.update({mm: np.asarray(d[mm]) for mm in DIV_METRICS})
    if with_null:
        out["obs_null"] = float(r.distance / np.median(null))
    return out


def rho(a, b):
    return float(spearmanr(a, b).correlation)


def recov(p, target):
    return {mm: rho(p[mm], target) for mm in ALL_METRICS}


def vec(x, types):
    return {t: float(v) for t, v in zip(types, x)}


def direction_change_delta(spec, R, m, s):
    a = np.minimum(1.0, s * m / m.max())
    mix = (1 - a)[:, None] * spec + a[:, None] * R
    vnew = np.linalg.norm(spec, axis=1, keepdims=True) * mix / np.linalg.norm(mix, axis=1, keepdims=True)
    return vnew - spec, a


def calibrate_dc(fA, fB, spec, R, m, types, genes):
    trace = []

    def f(s):
        dlt, _ = direction_change_delta(spec, R, m, s)
        v = t1d.pipeline(fA, fB + dlt, types, genes)["obs_null"]
        trace.append((float(s), v))
        return v
    lo, hi = 0.0, float(m.max() / m.min())
    flo, fhi = f(lo), f(hi)
    if flo >= TARGET - BTOL:
        return lo, flo, trace, "unplanted pair already at or above target"
    if fhi < TARGET:
        return hi, fhi, trace, "target not reached with every a_i = 1"
    for _ in range(t1d.MAX_BISECT):
        mid = 0.5 * (lo + hi)
        fm = f(mid)
        if abs(fm - TARGET) <= BTOL:
            return mid, fm, trace, "ok"
        lo, hi = (mid, hi) if fm < TARGET else (lo, mid)
    s_best, v_best = min(trace, key=lambda x: abs(x[1] - TARGET))
    return s_best, v_best, trace, "bisection did not reach tolerance"


def summary(v):
    v = np.asarray(v, float)
    q1, med, q3 = np.percentile(v, [25, 50, 75])
    return {"median": float(med), "q1": float(q1), "q3": float(q3), "iqr": float(q3 - q1),
            "min": float(v.min()), "max": float(v.max())}


def main():
    t0 = time.time()
    d1 = json.load(open(G1 / "test1d_plant_recover.json"))
    adata = ad.read_h5ad(t1d.CELLS)
    X = adata.X.tocsr()
    types = sorted(adata.obs["cell_type"].astype(str).unique())
    genes = list(adata.var_names)
    ct = adata.obs["cell_type"].astype(str).values
    dn = adata.obs["donor_id"].astype(str).values
    donors = sorted(np.unique(dn))
    Mx = np.array([[np.sum((ct == t) & (dn == d)) for d in donors] for t in types])
    rows = {t: np.where(ct == t)[0] for t in types}
    splits, _ = t1d.draw_splits(Mx, donors)

    def centroid(idx):
        return np.asarray(X[idx].mean(axis=0), dtype=np.float64).ravel()

    reps, gate_dev = [], 0.0
    for r, a in enumerate(splits):
        # ---- identical to 1d's draw sequence ----
        rng = np.random.default_rng([SEED, r])
        Aset = {donors[i] for i in np.where(a)[0]}
        z = rng.standard_normal(len(types))
        m = np.exp(t1d.SPREAD * z)
        m /= m.mean()
        u = rng.standard_normal((len(types), len(genes)))
        u /= np.linalg.norm(u, axis=1, keepdims=True)
        order = {}
        for t in types:
            inA = np.isin(dn[rows[t]], list(Aset))
            for half, mask in (("A", inA), ("B", ~inA)):
                idx = rows[t][mask]
                order[(t, half)] = idx[rng.permutation(len(idx))]
        cent = {n: {h: np.vstack([centroid(order[(t, h)][:n]) for t in types]) for h in "AB"} for n in t1d.LEVELS}
        full = cent[t1d.LEVELS[-1]]
        spec = full["A"] - full["A"].mean(axis=0)
        unit = {"random_direction": m[:, None] * u, "identity_axis": m[:, None] * spec}
        rec = {"replicate": r, "m": vec(m, types), "models": {}}

        # ---- no-plant control (full level) ----
        p0 = run(full["A"], full["B"], types, genes)
        rec["no_plant"] = {"obs_null": p0["obs_null"], "pca_k": p0["k"], "recovery_vs_unapplied_m": recov(p0, m),
                           "per_type": {mm: vec(p0[mm], types) for mm in ALL_METRICS}}

        # ---- 1d's two plant models, all levels ----
        for model in t1d.MODELS:
            s, v, trace, status = t1d.calibrate(full["A"], full["B"], unit[model], types, genes)
            delta = s * unit[model]
            dnorm = np.linalg.norm(delta, axis=1)
            lv = {}
            for n in t1d.LEVELS:
                p = run(cent[n]["A"], cent[n]["B"] + delta, types, genes)
                lv[str(n)] = {"obs_null": p["obs_null"], "in_window": bool(abs(p["obs_null"] - TARGET) <= t1d.WINDOW),
                              "pca_k": p["k"], "recovery": recov(p, m),
                              "per_type": {mm: vec(p[mm], types) for mm in ALL_METRICS}}
                ref = d1["replicates"][r]["models"][model]["levels"][str(n)]
                for mm, key in (("procrustes_residual", "rho_procrustes"), ("pearson_dist", "rho_pearson_dist"),
                                ("pearson_dist_genestd", "rho_pearson_dist_genestd")):
                    gate_dev = max(gate_dev, abs(lv[str(n)]["recovery"][mm] - ref[key]))
                if n == t1d.LEVELS[-1]:
                    ret = np.linalg.norm(p["W"] @ delta.T, axis=0) / dnorm
                    lv[str(n)]["pca_retention"] = vec(ret, types)
                    if model == "random_direction":
                        rec["no_plant"]["rho_unplanted_vs_planted_random_residuals"] = rho(p0["procrustes_residual"], p["procrustes_residual"])
            rec["models"][model] = {"scale": s, "obs_null_at_scale": v, "calibration_status": status,
                                    "planted_norm": vec(dnorm, types), "levels": lv}

        # ---- direction-change plant (full level only) ----
        U, S, Vt = np.linalg.svd(spec, full_matrices=False)
        basis = Vt[S > 1e-10 * S.max()]
        Zs = np.random.default_rng([SEED, r, 3]).standard_normal((len(types), basis.shape[0]))
        Rr = (Zs @ basis) / np.linalg.norm(Zs, axis=1, keepdims=True)
        s, v, trace, status = calibrate_dc(full["A"], full["B"], spec, Rr, m, types, genes)
        delta, avec = direction_change_delta(spec, Rr, m, s)
        dnorm = np.linalg.norm(delta, axis=1)
        p = run(full["A"], full["B"] + delta, types, genes)
        rec["models"]["direction_change"] = {
            "scale": s, "obs_null_at_scale": v, "calibration_status": status, "span_rank": int(basis.shape[0]),
            "a": vec(avec, types), "planted_norm": vec(dnorm, types),
            "levels": {str(t1d.LEVELS[-1]): {"obs_null": p["obs_null"], "pca_k": p["k"], "recovery": recov(p, m),
                                             "recovery_vs_a": recov(p, avec), "recovery_vs_planted_norm": recov(p, dnorm),
                                             "pca_retention": vec(np.linalg.norm(p["W"] @ delta.T, axis=0) / dnorm, types),
                                             "per_type": {mm: vec(p[mm], types) for mm in ALL_METRICS}}}}
        reps.append(rec)
        print(f"  rep {r:2d} [{time.time() - t0:.0f}s]  gate_dev so far {gate_dev:.2e}  "
              f"dc s={s:.3g} on={v:.3f} status={status}", flush=True)

    assert gate_dev < 1e-12, gate_dev
    top = str(t1d.LEVELS[-1])
    table = {}
    for model in ("random_direction", "identity_axis", "direction_change"):
        levels = [str(n) for n in t1d.LEVELS] if model != "direction_change" else [top]
        table[model] = {n: {mm: summary([rp["models"][model]["levels"][n]["recovery"][mm] for rp in reps]) for mm in ALL_METRICS}
                        for n in levels}
    retention = {model: summary([v for rp in reps for v in rp["models"][model]["levels"][top]["pca_retention"].values()])
                 for model in ("random_direction", "identity_axis", "direction_change")}
    calib = {model: {"scale": summary([rp["models"][model]["scale"] for rp in reps]),
                     "status": sorted({rp["models"][model]["calibration_status"] for rp in reps}),
                     "obs_null_by_level": {n: summary([rp["models"][model]["levels"][n]["obs_null"] for rp in reps])
                                           for n in rp_levels},
                     "all_in_0.52pm0.02": bool(all(abs(rp["models"][model]["levels"][n]["obs_null"] - TARGET) <= t1d.WINDOW
                                                   for rp in reps for n in rp_levels))}
             for model, rp_levels in (("random_direction", [str(n) for n in t1d.LEVELS]),
                                      ("identity_axis", [str(n) for n in t1d.LEVELS]), ("direction_change", [top]))}
    noplant = {"recovery_vs_unapplied_m": {mm: summary([rp["no_plant"]["recovery_vs_unapplied_m"][mm] for rp in reps]) for mm in ALL_METRICS},
               "rho_unplanted_vs_planted_random_residuals": summary([rp["no_plant"]["rho_unplanted_vs_planted_random_residuals"] for rp in reps]),
               "obs_null": summary([rp["no_plant"]["obs_null"] for rp in reps])}
    annotate = bool(retention["random_direction"]["median"] < 0.10)
    out = {"gate_vs_1d_max_abs_diff": gate_dev, "calibration": calib, "pca_retention_full_level": retention,
           "recovery_table": table, "no_plant_control": noplant,
           "rule": ("annotate RESULTS.md 1d: random-direction result attributed primarily to the PCA step"
                    if annotate else "no annotation (random-direction PCA retention >= 0.10)"),
           "replicates": reps, "types": types, "runtime_sec": round(time.time() - t0, 1)}
    with open(HERE / "v4_plant_mechanics.json", "w") as f:
        json.dump(out, f)
    print(json.dumps({k: out[k] for k in ("gate_vs_1d_max_abs_diff", "pca_retention_full_level", "no_plant_control", "rule")}, indent=1)[:4000])


if __name__ == "__main__":
    main()
