"""Gate 2, C1: the direction-change plant calibrated to displacement (G1 and A7 revisited).

Reruns V4's direction-change model only, at all cells, over 20 replicates, in:
  HMBA human     part 1's draws (prep3 partitions, m from default_rng([42, r]), R from default_rng([42, r, 3]))
  Jorstad human  the same, with the 8 partitions cycled
  TS human       V4's draws (1d's draw_splits partitions), from data/redteam_gate1/ts_primary_cells.h5ad
Centroids are rebuilt exactly as part 1 and V4 built them: all cells of a half, averaged in the
permuted order of the draw sequence, since float32 sums depend on the order.
The only change is the calibration target. a_i(s) = min(1, s m_i / max m) is set by bisection on s so
that the median realised ||delta_i|| equals the median realised ||delta_i|| of the same replicate's
random-direction plant: part 1's stored planted_norm, or V4's for TS. The tolerance is 1e-3 relative,
with at most 60 steps.

Evaluation is one V4 run of A vs B + delta. It gives the six metrics' recovery, scored against
||delta_i|| (primary), against m and against a_i, plus the achieved obs/null (context), PCA retention
and scale.

Gate: part 1's configuration-calibrated direction change, recomputed at its stored scale, must
reproduce the stored per-type Procrustes residuals to max |d| <= 1e-9; each replicate's m must match
the stored m. The no-plant bands are part 1's (HMBA, Jorstad). For TS they are computed from V4's
stored unplanted per-type values, without a rerun.

Rules (PLAN.md, C1):
  C1a  G1's transfer table with the direction-change row replaced by C1's values (dataset and TS,
       scored against ||delta_i||). If rho >= 0.7 in all three models in both new datasets, with the
       sign pattern unchanged -> "criterion 1 met under displacement-matched calibration; failed under
       configuration-target calibration". Otherwise -> "criterion 1 failed under both".
  C1b  A7, except that the secondary threshold (>= 0.5) counts only if the secondary component's G6
       median fraction is >= 0.20. Read on spearman_dist; all six metrics reported.

Output: c1_displacement_confirmation.json, with per-type values for every replicate.

Usage (repo root):  python analysis/redteam/gate2/c1_displacement_confirmation.py
"""
import contextlib, importlib.util, io, json, sys, time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

sys.path.insert(0, "src")
import anndata as ad  # noqa: E402

HERE = Path(__file__).resolve().parent
FU = HERE.parent / "gate1" / "followup"
OUTJ = HERE / "c1_displacement_confirmation.json"
TS3 = json.load(open(HERE / "prep3_typesets.json"))
G1J = json.load(open(HERE / "g1_benchmark_transfer.json"))
G6J = json.load(open(HERE / "g6_real_divergence.json"))
V4J = json.load(open(FU / "v4_plant_mechanics.json"))
SEED, N_REP, REL_TOL, MAX_STEPS, N_BAND = 42, 20, 1e-3, 60, 50
METRICS = ("procrustes_residual", "pearson_dist", "spearman_dist", "euclidean", "pearson_dist_genestd", "pearson_dist_specificity")
COMP_MODEL = {"a": "identity_axis", "b": "direction_change", "c": "random_direction"}


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()):
        s.loader.exec_module(m)
    return m


v4 = load("v4", FU / "v4_plant_mechanics.py")
t1d = v4.t1d
g1 = load("g1", HERE / "g1_benchmark_transfer.py")      # its draw(): part 1's (and V4's) draw sequence


def rho(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float("nan") if np.ptp(a) == 0 or np.ptp(b) == 0 else float(spearmanr(a, b).correlation)


def recov(p, target):
    return {mm: rho(p[mm], target) for mm in METRICS}


def summ(v):
    v = np.asarray([x for x in v if np.isfinite(x)], float)
    q1, med, q3 = np.percentile(v, [25, 50, 75])
    return {"median": float(med), "q1": float(q1), "q3": float(q3), "min": float(v.min()), "max": float(v.max()), "n": int(len(v))}


def m_of(r, T):
    z = np.random.default_rng([SEED, r]).standard_normal(T)
    m = np.exp(t1d.SPREAD * z)
    return m / m.mean()


def dc_basis(spec, r, T):
    U, S, Vt = np.linalg.svd(spec, full_matrices=False)
    basis = Vt[S > 1e-10 * S.max()]
    Zs = np.random.default_rng([SEED, r, 3]).standard_normal((T, basis.shape[0]))
    return (Zs @ basis) / np.linalg.norm(Zs, axis=1, keepdims=True), int(basis.shape[0])


def calibrate_displacement(spec, R, m, target):
    """Bisection on s so that median_i ||delta_i(s)|| == target (relative tolerance REL_TOL)."""
    f = lambda s: float(np.median(np.linalg.norm(v4.direction_change_delta(spec, R, m, s)[0], axis=1)))
    lo, hi = 0.0, float(m.max() / m.min())
    fhi = f(hi)
    trace = [(hi, fhi)]
    if fhi < target:
        return hi, fhi, trace, "target not reached with every a_i = 1"
    for _ in range(MAX_STEPS):
        mid = 0.5 * (lo + hi)
        fm = f(mid)
        trace.append((mid, fm))
        if abs(fm - target) / target <= REL_TOL:
            return mid, fm, trace, "ok"
        lo, hi = (mid, hi) if fm < target else (lo, mid)
    s, v = min(trace, key=lambda x: abs(x[1] - target))
    return s, v, trace, "bisection did not reach tolerance"


# ------------------------------------------------------------------------------------------ inputs
def hmba_inputs():
    g = TS3["HMBA"]["G1"]
    types, parts = g["types"], g["partitions"]
    pb = np.load("data/redteam_gate2/hmba/pseudobulk_gate2.npz", allow_pickle=True)
    pbd, pbg, nG = [str(x) for x in pb["donors"]], [str(x) for x in pb["groups"]], int(pb["nG"])
    acc, cnt = pb["acc_converted"], pb["count"]
    gi = np.array([pbg.index(t) for t in types])

    def cent(donors):
        s, c = np.zeros((len(types), acc.shape[1])), np.zeros(len(types))
        for d in donors:
            di = pbd.index(d)
            s += acc[di * nG + gi]
            c += cnt[di * nG + gi]
        return s / c[:, None]
    fulls = [(cent(parts[r][0]), cent(parts[r][1])) for r in range(N_REP)]
    stored = G1J["datasets"]["hmba"]["replicates"]
    return types, [str(x) for x in pb["genes_id"]], fulls, stored


def jorstad_inputs():
    g = TS3["Jorstad"]["G1"]
    types, parts, rp = g["types"], g["partitions_in_draw_order"], g["replicate_partition"]
    a = ad.read_h5ad("data/redteam_gate2/jorstad/human.h5ad")
    X, ct, dn = a.X.tocsr(), a.obs["cross_species_cluster"].astype(str).values, a.obs["donor"].astype(str).values
    genes = list(a.var_names)
    rows = {t: np.where(ct == t)[0] for t in types}
    # all cells of each half, averaged in part 1's permuted order (float32 sums depend on the order)
    fulls = []
    for r in range(N_REP):
        _, _, order = g1.draw(r, types, len(genes), rows, dn, set(parts[rp[r]][0]))
        fulls.append(tuple(np.vstack([np.asarray(X[order[(t, h)]].mean(axis=0), dtype=np.float64).ravel() for t in types]) for h in "AB"))
    return types, genes, fulls, G1J["datasets"]["jorstad"]["replicates"]


def ts_inputs():
    a = ad.read_h5ad(t1d.CELLS)
    X = a.X.tocsr()
    types = sorted(a.obs["cell_type"].astype(str).unique())
    genes = list(a.var_names)
    ct, dn = a.obs["cell_type"].astype(str).values, a.obs["donor_id"].astype(str).values
    donors = sorted(np.unique(dn))
    M = np.array([[np.sum((ct == t) & (dn == d)) for d in donors] for t in types])
    splits, _ = t1d.draw_splits(M, donors)
    d1 = json.load(open(HERE.parent / "gate1" / "test1d_plant_recover.json"))["replicates"]
    rows = {t: np.where(ct == t)[0] for t in types}
    fulls = []
    for r, sA in enumerate(splits):
        A = [donors[i] for i in np.where(sA)[0]]
        assert A == d1[r]["donors_A"], "TS partitions differ from 1d's"
        # V4's full level: the first min(2000, n) cells of the permuted order, i.e. all of them (<= 2,000 per type)
        _, _, order = g1.draw(r, types, len(genes), rows, dn, set(A))
        fulls.append(tuple(np.vstack([np.asarray(X[order[(t, h)][:2000]].mean(axis=0), dtype=np.float64).ravel() for t in types]) for h in "AB"))
    # V4's stored replicates, in the same key layout as part 1's (per-type dicts, level key "2000")
    return types, genes, fulls, V4J["replicates"]


# ------------------------------------------------------------------------------------------ run
def run_dataset(name, types, genes, fulls, stored, level_key):
    T = len(types)
    reps, gate_dev, m_dev = [], 0.0, 0.0
    for r in range(N_REP):
        fA, fB = fulls[r]
        m = m_of(r, T)
        m_dev = max(m_dev, float(np.abs(m - np.array([stored[r]["m"][t] if isinstance(stored[r]["m"], dict) else stored[r]["m"][i]
                                                      for i, t in enumerate(types)])).max()))
        spec = fA - fA.mean(axis=0)
        R, rank = dc_basis(spec, r, T)
        dc_old = stored[r]["models"]["direction_change"]
        # gate: part 1's (V4's) configuration-calibrated direction change, at its stored scale
        d_old, _ = v4.direction_change_delta(spec, R, m, dc_old["scale"])
        p_old = v4.run(fA, fB + d_old, types, genes)
        ref = dc_old["levels"][level_key]["per_type"]["procrustes_residual"]
        gate_dev = max(gate_dev, float(np.abs(p_old["procrustes_residual"] - np.array([ref[t] for t in types])).max()))
        # C1: displacement-matched calibration
        target = float(np.median(list(stored[r]["models"]["random_direction"]["planted_norm"].values())))
        s, achieved, trace, status = calibrate_displacement(spec, R, m, target)
        delta, avec = v4.direction_change_delta(spec, R, m, s)
        dnorm = np.linalg.norm(delta, axis=1)
        p = v4.run(fA, fB + delta, types, genes)
        reps.append({"replicate": r, "scale": float(s), "target_median_norm": target, "achieved_median_norm": achieved,
                     "status": status, "steps": len(trace), "span_rank": rank,
                     "configuration_calibrated": {"scale": dc_old["scale"], "median_norm": float(np.median(np.linalg.norm(d_old, axis=1)))},
                     "obs_null": p["obs_null"], "pca_k": p["k"],
                     "recovery_vs_planted_norm": recov(p, dnorm), "recovery_vs_m": recov(p, m), "recovery_vs_a": recov(p, avec),
                     "pca_retention": {t: float(v) for t, v in zip(types, np.linalg.norm(p["W"] @ delta.T, axis=0) / dnorm)},
                     "planted_norm": {t: float(v) for t, v in zip(types, dnorm)}, "a": {t: float(v) for t, v in zip(types, avec)},
                     "per_type": {mm: {t: float(v) for t, v in zip(types, p[mm])} for mm in METRICS}})
        print(f"  [{name}] rep {r:2d} target |d| {target:.3f} (config {reps[-1]['configuration_calibrated']['median_norm']:.3f}) "
              f"s={s:.3g} {status} obs/null {p['obs_null']:.3f}  gate {gate_dev:.1e}", flush=True)
    assert gate_dev <= 1e-9, (name, gate_dev)
    assert m_dev <= 1e-12, (name, m_dev)
    return {"n_types": T, "types": types, "gate_max_abs_diff_vs_stored_config_calibrated": gate_dev, "m_max_abs_diff": m_dev,
            "status": sorted({x["status"] for x in reps}),
            "scale": summ([x["scale"] for x in reps]), "target_median_norm": summ([x["target_median_norm"] for x in reps]),
            "configuration_calibrated_median_norm": summ([x["configuration_calibrated"]["median_norm"] for x in reps]),
            "obs_null": summ([x["obs_null"] for x in reps]),
            "pca_retention": summ([v for x in reps for v in x["pca_retention"].values()]),
            "recovery": {sc: {mm: summ([x[key][mm] for x in reps]) for mm in METRICS}
                         for sc, key in (("planted_norm", "recovery_vs_planted_norm"), ("m", "recovery_vs_m"), ("a", "recovery_vs_a"))},
            "replicates": reps}


def ts_bands():
    reps, types = V4J["replicates"], V4J["types"]
    b20 = {mm: [rp["no_plant"]["recovery_vs_unapplied_m"][mm] for rp in reps] for mm in METRICS}
    draws = {mm: [] for mm in METRICS}
    for r, rp in enumerate(reps):
        g = np.random.default_rng([SEED, r, 7])
        vecs = {mm: [rp["no_plant"]["per_type"][mm][t] for t in types] for mm in METRICS}
        for _ in range(N_BAND):
            z = g.standard_normal(len(types))
            for mm in METRICS:
                draws[mm].append(rho(vecs[mm], np.exp(z)))
    return {mm: {"from_20_replicates": [float(np.percentile(b20[mm], 2.5)), float(np.percentile(b20[mm], 97.5))],
                 "from_1000_draws": [float(np.percentile(draws[mm], 2.5)), float(np.percentile(draws[mm], 97.5))]} for mm in METRICS}


def main():
    t0 = time.time()
    res = {"config": {"seed": SEED, "n_replicates": N_REP, "relative_tolerance": REL_TOL, "max_steps": MAX_STEPS,
                      "target": "median realised ||delta_i|| of the same replicate's random-direction plant"}, "datasets": {}}
    for name, fn, lk in (("hmba", hmba_inputs, "all"), ("jorstad", jorstad_inputs, "all"), ("ts", ts_inputs, "2000")):
        types, genes, fulls, stored = fn()
        res["datasets"][name] = run_dataset(name, types, genes, fulls, stored, lk)
    res["no_plant_bands"] = {"hmba": G1J["datasets"]["hmba"]["no_plant"]["null_band_2.5_97.5"],
                             "jorstad": G1J["datasets"]["jorstad"]["no_plant"]["null_band_2.5_97.5"], "ts": ts_bands()}
    # C1a
    ts_prof = G1J["ts_reference"]["profile"]
    rule = G1J["rule"]
    tab = {}
    for ds in ("hmba", "jorstad"):
        prof = {"random_direction": {mm: G1J["datasets"][ds]["recovery_table"]["random_direction"]["all"]["m"][mm]["median"] for mm in METRICS},
                "identity_axis": {mm: G1J["datasets"][ds]["recovery_table"]["identity_axis"]["all"]["m"][mm]["median"] for mm in METRICS},
                "direction_change": {mm: res["datasets"][ds]["recovery"]["planted_norm"][mm]["median"] for mm in METRICS}}
        tsp = {"random_direction": ts_prof["random_direction"]["m"], "identity_axis": ts_prof["identity_axis"]["m"],
               "direction_change": {mm: res["datasets"]["ts"]["recovery"]["planted_norm"][mm]["median"] for mm in METRICS}}
        rhos = {model: rho([prof[model][mm] for mm in METRICS], [tsp[model][mm] for mm in METRICS]) for model in prof}
        tab[ds] = {"rho_vs_ts": rhos, "part1_direction_change_rho": rule["datasets"][ds]["rho_vs_ts"]["direction_change"],
                   "all_ge_0.7": bool(all(v >= 0.7 for v in rhos.values())),
                   "sign_pattern_identical_part1": rule["datasets"][ds]["sign_pattern_identical"],
                   "direction_change_profile": prof["direction_change"]}
    met = all(tab[d]["all_ge_0.7"] and tab[d]["sign_pattern_identical_part1"] for d in tab)
    res["C1a"] = {"table": tab, "ts_direction_change_profile": {mm: res["datasets"]["ts"]["recovery"]["planted_norm"][mm]["median"] for mm in METRICS},
                  "verdict": ("criterion 1 met under displacement-matched calibration; failed under configuration-target calibration"
                              if met else "criterion 1 failed under both")}
    # C1b
    c1b = {}
    for ds in ("hmba", "jorstad", "ts"):
        des = G6J["datasets"][ds]
        prim, sec = des["primary_model"], des["secondary_model"]
        sec_comp = des["ranked_components"][1]
        sec_frac = des["median_fraction"][sec_comp]
        counts = sec_frac >= 0.20

        def value(model, mm):
            if model == "direction_change":
                return res["datasets"][ds]["recovery"]["planted_norm"][mm]["median"]
            if ds == "ts":
                return ts_prof[model]["planted_norm" if model == "random_direction" else "m"][mm]
            sc = "planted_norm" if model == "random_direction" else "m"
            return G1J["datasets"][ds]["recovery_table"][model]["all"][sc][mm]["median"]
        rows = {}
        for mm in METRICS:
            rp_, rs_ = value(prim, mm), value(sec, mm)
            rows[mm] = {"primary_recovery": rp_, "secondary_recovery": rs_,
                        "passes": bool(rp_ >= 0.7 and (rs_ >= 0.5 if counts else True))}
        c1b[ds] = {"primary_model": prim, "secondary_model": sec, "secondary_median_fraction": sec_frac,
                   "secondary_counts": bool(counts), "metrics": rows}
    ok = all(c1b[d]["metrics"]["spearman_dist"]["passes"] for d in ("hmba", "jorstad"))
    res["C1b"] = {"table": c1b, "verdict": ("criterion 2 met under C1b" if ok else "criterion 2 not met under C1b")
                  + "; not met as pre-specified in A7",
                  "metrics_passing_in_both_new_datasets": [mm for mm in METRICS if all(c1b[d]["metrics"][mm]["passes"] for d in ("hmba", "jorstad"))]}
    res["runtime_sec"] = round(time.time() - t0, 1)
    json.dump(res, open(OUTJ, "w"), indent=1)
    for ds, d in res["datasets"].items():
        print(ds, "scale", round(d["scale"]["median"], 3), "obs/null", round(d["obs_null"]["median"], 3), "status", d["status"],
              "rec(|d|)", {mm: round(v["median"], 3) for mm, v in d["recovery"]["planted_norm"].items()})
    print(json.dumps({"C1a": {k: res["C1a"][k] for k in ("verdict",)}, "C1a_rhos": {d: v["rho_vs_ts"] for d, v in tab.items()},
                      "C1b": res["C1b"]["verdict"], "C1b_passing": res["C1b"]["metrics_passing_in_both_new_datasets"]}, indent=1))


if __name__ == "__main__":
    main()
