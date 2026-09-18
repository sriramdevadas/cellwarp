"""Gate 2, G1: does the benchmark's metric profile transfer to harmonized single-tissue designs?

Runs V4's plant-and-recover on two new datasets, reusing 1d's and V4's functions unmodified (imported
from ../gate1/, not rewritten):
  hmba      HMBA human basal ganglia: 50 types, 10 donors split 5/5, 20 distinct partitions
  jorstad   Jorstad human MTG (10x): 39 consensus types, 5 donors split 2 vs 3, the 8 valid
            partitions cycled over 20 replicates (ruling 7)
Tabula Sapiens is the reference profile. It is read from ../gate1/followup/v4_plant_mechanics.json
and not rerun.

Per replicate, in V4's draw order:
  - rng = default_rng([42, r]): z, then m = exp(z)/mean, then unit u (types x genes), then a
    permutation of each (type, half)'s cells.
  - Levels 100 and 250 take the first n cells; "all" takes every cell of the half.
  - Calibration is at all cells, to the dataset's target: 1d's calibrate for random direction and
    identity axis, V4's calibrate_dc for direction change. The scale is then held fixed.
  - Random direction and identity axis are evaluated at 100, 250 and all. Direction change and the
    no-plant control are evaluated at all cells only.
  - Every call is V4's run: the joint PCA and Procrustes, obs/null at 1,000 permutations, and the
    five alignment-free metrics.
  - Recovery is Spearman(metric, m) and Spearman(metric, ||delta_i||) for every model and level.
    For direction change it is also scored against a_i.

Target (A1; IMPLEMENTATION_NOTES.md):
  - It is the dataset's human-macaque obs/null on the same types, using all nuclei, at 10,000
    permutations.
  - The floor is the median over replicates of the unplanted all-cells donor-half obs/null,
    computed before any bisection.
  - If floor >= target - 0.05, the target becomes floor + 0.13, labelled "floor-anchored".
  - The target is passed to the reused functions by setting t1d.TARGET and v4.TARGET, the module
    constants they read.

Data:
  - hmba: log1p CP10K converted from log2(CPM + 1) (A4). All-cells centroids come from
    prep1_hmba.py's per-(donor, group) sums. The 100- and 250-cell subsample sums come from one
    streaming pass over the h5ad, since the human nuclei do not fit in memory. Wherever a half holds
    <= 250 cells of a type, that half's level-250 centroid must equal its all-cells centroid; this is
    checked.
  - jorstad: data/redteam_gate2/jorstad/human.h5ad (11,292 genes), held in memory. The target
    compares it with rhesus.h5ad.

Rule (PLAN.md, G1):
  - For each plant model, take the six metrics' median recoveries at all cells. Score against m for
    random direction and identity axis, and against ||delta_i|| for direction change.
  - Spearman rho of that vector against TS's. The sign pattern is the set of metrics with a negative
    identity-axis median; it is compared with TS's.
  - rho >= 0.7 in every model and an identical sign pattern, in both datasets: "profiles transfer".
  - rho >= 0.7 in every model in one dataset only: "partial transfer".
  - Otherwise: "profiles are dataset-specific".

Output: g1_benchmark_transfer.json. Each run updates its own dataset's entry, then re-evaluates the
rule once both datasets are present.

Usage (repo root):  python analysis/redteam/gate2/g1_benchmark_transfer.py --dataset hmba|jorstad
"""
import argparse, contextlib, importlib.util, io, json, sys, time
from pathlib import Path

import h5py
import numpy as np
import pandas as pd
import scipy.sparse as sp
from scipy.stats import spearmanr

sys.path.insert(0, "src")
import anndata as ad  # noqa: E402
from cellwarp.procrustes import pca_reduce_centroids, permutation_test, procrustes_align  # noqa: E402

HERE = Path(__file__).resolve().parent
FU = HERE.parent / "gate1" / "followup"


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()):
        s.loader.exec_module(m)
    return m


v4 = load("v4", FU / "v4_plant_mechanics.py")
t1d = v4.t1d
SEED, N_REP, N_STD_PERM = 42, 20, 10_000
LEVELS = ("100", "250", "all")
MODELS = ("random_direction", "identity_axis")
DC = "direction_change"
METRICS = v4.ALL_METRICS
RULE_SCORING = {"random_direction": "m", "identity_axis": "m", "direction_change": "planted_norm"}
C2_SCORING = {"random_direction": "planted_norm", "identity_axis": "m", "direction_change": "planted_norm"}
N_BAND_DRAWS = 50
OUTJ = HERE / "g1_benchmark_transfer.json"
TYPESETS = json.load(open(HERE / "prep3_typesets.json"))
BG = Path.home() / "cellwarp_plans/cellwarp-basal-ganglia"


def quiet():
    return contextlib.redirect_stdout(io.StringIO())


def rho(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if np.ptp(a) == 0 or np.ptp(b) == 0:
        return float("nan")
    return float(spearmanr(a, b).correlation)


def recov(p, target):
    return {mm: rho(p[mm], target) for mm in METRICS}


def vec(x, types):
    return {t: float(v) for t, v in zip(types, x)}


def summ(v):
    v = np.asarray([x for x in v if np.isfinite(x)], float)
    if not len(v):
        return {"median": float("nan"), "n": 0}
    q1, med, q3 = np.percentile(v, [25, 50, 75])
    return {"median": float(med), "q1": float(q1), "q3": float(q3), "min": float(v.min()), "max": float(v.max()), "n": int(len(v))}


def std_obs_null(cA, cB, types, genes):
    H, M = pd.DataFrame(cA, index=types, columns=genes), pd.DataFrame(cB, index=types, columns=genes)
    with quiet():
        hp, mp, pca, ct = pca_reduce_centroids(H, M)
        r = procrustes_align(hp, mp)
        p, null = permutation_test(hp, mp, n_permutations=N_STD_PERM, seed=SEED)
    assert ct == list(types)
    return {"obs_null": float(r.distance / np.median(null)), "distance": float(r.distance),
            "null_median": float(np.median(null)), "p_value": float(p), "pca_k": int(pca.n_components_)}


def draw(r, types, n_genes, rows, dn, Aset):
    """V4's draw sequence for replicate r (m, u, per-(type, half) cell order)."""
    rng = np.random.default_rng([SEED, r])
    z = rng.standard_normal(len(types))
    m = np.exp(t1d.SPREAD * z)
    m /= m.mean()
    u = rng.standard_normal((len(types), n_genes))
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    order = {}
    for t in types:
        inA = np.isin(dn[rows[t]], list(Aset))
        for half, mask in (("A", inA), ("B", ~inA)):
            idx = rows[t][mask]
            order[(t, half)] = idx[rng.permutation(len(idx))]
    return m, u, order


# ------------------------------------------------------------------------------------------ data
def hmba_data():
    g = TYPESETS["HMBA"]["G1"]
    types, donors, parts = g["types"], g["donors"], g["partitions"]
    pb = np.load("data/redteam_gate2/hmba/pseudobulk_gate2.npz", allow_pickle=True)
    genes = [str(x) for x in pb["genes_id"]]
    pbd, pbg, nG = [str(x) for x in pb["donors"]], [str(x) for x in pb["groups"]], int(pb["nG"])
    acc, cnt = pb["acc_converted"], pb["count"]
    gi = [pbg.index(t) for t in types]

    def dsum(dlist):
        s = np.zeros((len(types), len(genes)))
        c = np.zeros(len(types))
        for d in dlist:
            di = pbd.index(d)
            s += acc[di * nG + np.array(gi)]
            c += cnt[di * nG + np.array(gi)]
        return s, c
    mq = [d for d, s in zip(pbd, pb["donor_species"]) if s == "Macaque"]
    sh, ch = dsum(donors)
    sm, cm = dsum(mq)
    cl = pd.read_parquet(BG / "analysis/hmba_meta/cell_labels.parquet", columns=["donor_label", "species", "group"])
    dn = cl["donor_label"].astype(str).values
    hum = (cl["species"] == "Human").values
    grp = cl["group"].astype(str).values
    rows = {t: np.where(hum & (grp == t))[0] for t in types}
    for t, c in zip(types, ch):
        assert len(rows[t]) == c
    return {"types": types, "genes": genes, "donors": donors, "partitions": parts, "rep_partition": list(range(N_REP)),
            "rows": rows, "dn": dn, "target_pair": (sh / ch[:, None], sm / cm[:, None]), "target_species": "macaque (8 donors, genus pool)",
            "full_sums": lambda dl: dsum(dl), "stream": True}


def jorstad_data():
    g = TYPESETS["Jorstad"]["G1"]
    types, donors = g["types"], g["donors"]
    a = ad.read_h5ad("data/redteam_gate2/jorstad/human.h5ad")
    X = a.X.tocsr()
    genes = list(a.var_names)
    ct = a.obs["cross_species_cluster"].astype(str).values
    dn = a.obs["donor"].astype(str).values
    rows = {t: np.where(ct == t)[0] for t in types}
    b = ad.read_h5ad("data/redteam_gate2/jorstad/rhesus.h5ad")
    assert list(b.var_names) == genes
    bct = b.obs["cross_species_cluster"].astype(str).values
    Xb = b.X.tocsr()
    rh = np.vstack([np.asarray(Xb[np.where(bct == t)[0]].mean(axis=0), dtype=np.float64).ravel() for t in types])
    hu = np.vstack([np.asarray(X[rows[t]].mean(axis=0), dtype=np.float64).ravel() for t in types])
    del b, Xb
    return {"types": types, "genes": genes, "donors": donors, "partitions": g["partitions_in_draw_order"],
            "rep_partition": g["replicate_partition"], "rows": rows, "dn": dn, "X": X, "target_pair": (hu, rh),
            "target_species": "rhesus (3 donors)", "stream": False}


def hmba_subsample_sums(draws, types, n_genes):
    """One pass over the h5ad: sums of converted rows for every (replicate, level 100/250, half, type) selection."""
    T = len(types)
    rows_l, tid_l = [], []
    for r, (_, _, order) in enumerate(draws):
        for ti, t in enumerate(types):
            for hi, half in enumerate("AB"):
                o = order[(t, half)]
                for li, n in enumerate((100, 250)):
                    sel = o[:n]
                    rows_l.append(sel)
                    tid_l.append(np.full(len(sel), ((r * 2 + li) * 2 + hi) * T + ti))
    rows_a, tid_a = np.concatenate(rows_l), np.concatenate(tid_l)
    srt = np.argsort(rows_a, kind="stable")
    rows_a, tid_a = rows_a[srt], tid_a[srt]
    n_t = N_REP * 2 * 2 * T
    acc = np.zeros((n_t, n_genes))
    cnt = np.bincount(tid_a, minlength=n_t)
    t0 = time.time()
    with h5py.File(BG / "analysis/hmba_data/aligned_log2_20250630.h5ad", "r") as f:
        X = f["X"]
        ip = X["indptr"][:]
        n = len(ip) - 1
        for s in range(0, n, 50_000):
            e = min(s + 50_000, n)
            lo, hi = np.searchsorted(rows_a, [s, e])
            if lo == hi:
                continue
            a, b = ip[s], ip[e]
            vals = np.log1p(np.expm1(X["data"][a:b].astype(np.float64) * np.log(2.0)) / 100.0)
            Xc = sp.csr_matrix((vals, X["indices"][a:b], ip[s:e + 1] - a), shape=(e - s, n_genes))
            A = sp.csr_matrix((np.ones(hi - lo), (tid_a[lo:hi], rows_a[lo:hi] - s)), shape=(n_t, e - s))
            P = (A @ Xc).tocsr()
            rr = np.unique(P.nonzero()[0])
            acc[rr] += P[rr].toarray()
            if (s // 50_000) % 8 == 0:
                print(f"    stream {e:,}/{n:,} {time.time() - t0:.0f}s", flush=True)
    return acc, cnt


# ------------------------------------------------------------------------------------------ run
def run_dataset(name):
    t0 = time.time()
    D = hmba_data() if name == "hmba" else jorstad_data()
    types, genes, donors = D["types"], D["genes"], D["donors"]
    T, G = len(types), len(genes)
    parts = [D["partitions"][p] for p in D["rep_partition"]]
    draws = []
    for r in range(N_REP):
        Aset = set(parts[r][0])
        assert set(parts[r][0]) | set(parts[r][1]) == set(donors)
        draws.append(draw(r, types, G, D["rows"], D["dn"], Aset))
    print(f"[{name}] drew {N_REP} replicates [{time.time() - t0:.0f}s]", flush=True)

    # centroids per replicate and level
    cents, eff, consistency = [], [], 0.0
    if D["stream"]:
        acc, cnt = hmba_subsample_sums(draws, types, G)
        print(f"[{name}] subsample pass done [{time.time() - t0:.0f}s]", flush=True)
    for r in range(N_REP):
        _, _, order = draws[r]
        c, e = {}, {}
        for half, dl in (("A", parts[r][0]), ("B", parts[r][1])):
            if D["stream"]:
                s_all, c_all = D["full_sums"](dl)
                c.setdefault("all", {})[half] = s_all / c_all[:, None]
                for li, L in enumerate(("100", "250")):
                    ids = [((r * 2 + li) * 2 + "AB".index(half)) * T + ti for ti in range(T)]
                    c.setdefault(L, {})[half] = acc[ids] / cnt[ids][:, None]
                    e.setdefault(L, {})[half] = [int(x) for x in cnt[ids]]
                e.setdefault("all", {})[half] = [int(x) for x in c_all]
            else:
                X = D["X"]
                for L in LEVELS:
                    n = None if L == "all" else int(L)
                    sel = [order[(t, half)][:n] for t in types]
                    c.setdefault(L, {})[half] = np.vstack([np.asarray(X[ix].mean(axis=0), dtype=np.float64).ravel() for ix in sel])
                    e.setdefault(L, {})[half] = [int(len(ix)) for ix in sel]
        if D["stream"]:   # a half with <= 250 cells of a type: level-250 centroid == all-cells centroid
            for half in "AB":
                small = [ti for ti, t in enumerate(types) if len(order[(t, half)]) <= 250]
                if small:
                    consistency = max(consistency, float(np.abs(c["250"][half][small] - c["all"][half][small]).max()))
        cents.append(c)
        eff.append(e)
    if D["stream"]:
        assert consistency < 1e-9, consistency

    # target and floor (A1), before any bisection
    target_info = std_obs_null(*D["target_pair"], types, genes)
    target_info["pair"] = f"human vs {D['target_species']}"
    p0s = [v4.run(cents[r]["all"]["A"], cents[r]["all"]["B"], types, genes) for r in range(N_REP)]
    floor = float(np.median([p["obs_null"] for p in p0s]))
    own = target_info["obs_null"]
    anchored = floor >= own - 0.05
    target = floor + 0.13 if anchored else own
    t1d.TARGET = v4.TARGET = target
    calib = {"own_target": own, "floor_unplanted_donor_half": floor, "floor_per_replicate": [p["obs_null"] for p in p0s],
             "label": "floor-anchored" if anchored else "own target", "target_used": target}
    print(f"[{name}] target {own:.4f}, floor {floor:.4f} -> {calib['label']}, target used {target:.4f} [{time.time() - t0:.0f}s]", flush=True)

    reps = []
    for r in range(N_REP):
        m, u, order = draws[r]
        c = cents[r]
        full = c["all"]
        spec = full["A"] - full["A"].mean(axis=0)
        unit = {"random_direction": m[:, None] * u, "identity_axis": m[:, None] * spec}
        rec = {"replicate": r, "partition": int(D["rep_partition"][r]), "donors_A": parts[r][0], "donors_B": parts[r][1],
               "m": vec(m, types), "cells_per_type": {L: {h: vec(eff[r][L][h], types) for h in "AB"} for L in LEVELS}, "models": {}}
        p0 = p0s[r]
        band = np.random.default_rng([SEED, r, 7])
        extra = [recov(p0, np.exp(band.standard_normal(T))) for _ in range(N_BAND_DRAWS)]
        rec["no_plant"] = {"obs_null": p0["obs_null"], "pca_k": p0["k"], "recovery_vs_unapplied_m": recov(p0, m),
                           "band_draws": {mm: [x[mm] for x in extra] for mm in METRICS},
                           "unplanted_obs_null_by_level": {L: v4.run(c[L]["A"], c[L]["B"], types, genes)["obs_null"] if L != "all" else p0["obs_null"] for L in LEVELS},
                           "per_type": {mm: vec(p0[mm], types) for mm in METRICS}}
        for model in MODELS:
            s, v, trace, status = t1d.calibrate(full["A"], full["B"], unit[model], types, genes)
            delta = s * unit[model]
            dnorm = np.linalg.norm(delta, axis=1)
            lv = {}
            for L in LEVELS:
                p = v4.run(c[L]["A"], c[L]["B"] + delta, types, genes)
                lv[L] = {"obs_null": p["obs_null"], "in_window": bool(abs(p["obs_null"] - target) <= t1d.WINDOW), "pca_k": p["k"],
                         "recovery": recov(p, m), "recovery_vs_planted_norm": recov(p, dnorm),
                         "per_type": {mm: vec(p[mm], types) for mm in METRICS}}
                if L == "all":
                    lv[L]["pca_retention"] = vec(np.linalg.norm(p["W"] @ delta.T, axis=0) / np.where(dnorm > 0, dnorm, np.nan), types)
                    if model == "random_direction":
                        rec["no_plant"]["rho_unplanted_vs_planted_random_residuals"] = rho(p0["procrustes_residual"], p["procrustes_residual"])
            rec["models"][model] = {"scale": float(s), "obs_null_at_scale": float(v), "calibration_status": status,
                                    "calibration_steps": len(trace), "planted_norm": vec(dnorm, types), "levels": lv}
        U, S, Vt = np.linalg.svd(spec, full_matrices=False)
        basis = Vt[S > 1e-10 * S.max()]
        Zs = np.random.default_rng([SEED, r, 3]).standard_normal((T, basis.shape[0]))
        Rr = (Zs @ basis) / np.linalg.norm(Zs, axis=1, keepdims=True)
        s, v, trace, status = v4.calibrate_dc(full["A"], full["B"], spec, Rr, m, types, genes)
        delta, avec = v4.direction_change_delta(spec, Rr, m, s)
        dnorm = np.linalg.norm(delta, axis=1)
        p = v4.run(full["A"], full["B"] + delta, types, genes)
        rec["models"][DC] = {"scale": float(s), "obs_null_at_scale": float(v), "calibration_status": status, "calibration_steps": len(trace),
                             "span_rank": int(basis.shape[0]), "a": vec(avec, types), "planted_norm": vec(dnorm, types),
                             "levels": {"all": {"obs_null": p["obs_null"], "in_window": bool(abs(p["obs_null"] - target) <= t1d.WINDOW),
                                                "pca_k": p["k"], "recovery": recov(p, m), "recovery_vs_planted_norm": recov(p, dnorm),
                                                "recovery_vs_a": recov(p, avec),
                                                "pca_retention": vec(np.linalg.norm(p["W"] @ delta.T, axis=0) / np.where(dnorm > 0, dnorm, np.nan), types),
                                                "per_type": {mm: vec(p[mm], types) for mm in METRICS}}}}
        reps.append(rec)
        print(f"  [{name}] rep {r:2d} part {rec['partition']} rand s={rec['models']['random_direction']['scale']:.3g} "
              f"id s={rec['models']['identity_axis']['scale']:.3g} dc s={s:.3g} "
              f"[{time.time() - t0:.0f}s]", flush=True)
    return summarize(name, D, reps, target_info, calib, consistency, time.time() - t0)


def summarize(name, D, reps, target_info, calib, consistency, secs):
    types = D["types"]
    table = {}
    for model in MODELS + (DC,):
        levels = LEVELS if model != DC else ("all",)
        table[model] = {L: {sc: {mm: summ([rp["models"][model]["levels"][L][key][mm] for rp in reps]) for mm in METRICS}
                             for sc, key in (("m", "recovery"), ("planted_norm", "recovery_vs_planted_norm"))}
                        for L in levels}
    by_part = {}
    for pidx in sorted(set(rp["partition"] for rp in reps)):
        rs = [rp for rp in reps if rp["partition"] == pidx]
        by_part[str(pidx)] = {"replicates": [rp["replicate"] for rp in rs], "donors_A": rs[0]["donors_A"],
                              "recovery_all_median": {model: {sc: {mm: float(np.median([rp["models"][model]["levels"]["all"][key][mm] for rp in rs]))
                                                                   for mm in METRICS}
                                                              for sc, key in (("m", "recovery"), ("planted_norm", "recovery_vs_planted_norm"))}
                                                      for model in MODELS + (DC,)}}
    npl = {mm: [rp["no_plant"]["recovery_vs_unapplied_m"][mm] for rp in reps] for mm in METRICS}
    bands = {mm: {"from_20_replicates": [float(np.percentile(npl[mm], 2.5)), float(np.percentile(npl[mm], 97.5))],
                  "from_1000_draws": [float(np.percentile(sum((rp["no_plant"]["band_draws"][mm] for rp in reps), []), 2.5)),
                                      float(np.percentile(sum((rp["no_plant"]["band_draws"][mm] for rp in reps), []), 97.5))]}
             for mm in METRICS}
    calib["scale"] = {model: summ([rp["models"][model]["scale"] for rp in reps]) for model in MODELS + (DC,)}
    calib["scale_per_replicate"] = {model: [rp["models"][model]["scale"] for rp in reps] for model in MODELS + (DC,)}
    calib["status"] = {model: sorted({rp["models"][model]["calibration_status"] for rp in reps}) for model in MODELS + (DC,)}
    calib["obs_null_at_scale"] = {model: summ([rp["models"][model]["obs_null_at_scale"] for rp in reps]) for model in MODELS + (DC,)}
    calib["obs_null_by_level"] = {model: {L: summ([rp["models"][model]["levels"][L]["obs_null"] for rp in reps])
                                          for L in (LEVELS if model != DC else ("all",))} for model in MODELS + (DC,)}
    ret = {model: summ([x for rp in reps for x in rp["models"][model]["levels"]["all"]["pca_retention"].values()]) for model in MODELS + (DC,)}
    eff = {L: {h: summ([x for rp in reps for x in rp["cells_per_type"][L][h].values()]) for h in "AB"} for L in LEVELS}
    return {"dataset": name, "types": types, "n_types": len(types), "n_genes": len(D["genes"]), "donors": D["donors"],
            "partitions": D["partitions"], "target": target_info, "calibration": calib,
            "recovery_table": table, "per_partition": by_part if name == "jorstad" else None,
            "no_plant": {"obs_null": summ([rp["no_plant"]["obs_null"] for rp in reps]),
                         "unplanted_obs_null_by_level": {L: summ([rp["no_plant"]["unplanted_obs_null_by_level"][L] for rp in reps]) for L in LEVELS},
                         "recovery_vs_unapplied_m": {mm: summ(npl[mm]) for mm in METRICS}, "null_band_2.5_97.5": bands,
                         "rho_unplanted_vs_planted_random_residuals": summ([rp["no_plant"]["rho_unplanted_vs_planted_random_residuals"] for rp in reps])},
            "pca_retention_all_cells": ret, "effective_cells_per_type_per_half": eff,
            "level250_vs_all_consistency_max_abs_diff": consistency if D["stream"] else None,
            "replicates": reps, "runtime_sec": round(secs, 1)}


# ------------------------------------------------------------------------------------------ rule
def ts_profile():
    v = json.load(open(FU / "v4_plant_mechanics.json"))
    reps, types = v["replicates"], v["types"]
    prof = {}
    for model in MODELS + (DC,):
        lv = [rp["models"][model]["levels"]["2000"] for rp in reps]
        pn = [rp["models"][model]["planted_norm"] for rp in reps]
        prof[model] = {"m": {mm: float(np.median([x["recovery"][mm] for x in lv])) for mm in METRICS},
                       "planted_norm": {mm: float(np.median([rho([x["per_type"][mm][t] for t in types], [p[t] for t in types])
                                                             for x, p in zip(lv, pn)])) for mm in METRICS}}
        if model == DC:   # V4 stored it directly; must agree with the recomputation
            stored = {mm: float(np.median([x["recovery_vs_planted_norm"][mm] for x in lv])) for mm in METRICS}
            assert all(abs(stored[mm] - prof[model]["planted_norm"][mm]) < 1e-12 for mm in METRICS)
    return prof


def profile(ds):
    t = ds["recovery_table"]
    return {model: {sc: {mm: t[model]["all"][sc][mm]["median"] for mm in METRICS} for sc in ("m", "planted_norm")}
            for model in MODELS + (DC,)}


def evaluate(out):
    ts = ts_profile()
    out["ts_reference"] = {"source": "../gate1/followup/v4_plant_mechanics.json, level 2000 (all cells per half)", "profile": ts}
    ts_sign = sorted(mm for mm in METRICS if ts["identity_axis"]["m"][mm] < 0)
    res = {"ts_identity_inverting_metrics": ts_sign, "datasets": {}}
    for name, ds in out["datasets"].items():
        pr = profile(ds)
        rhos = {model: rho([pr[model][RULE_SCORING[model]][mm] for mm in METRICS], [ts[model][RULE_SCORING[model]][mm] for mm in METRICS])
                for model in MODELS + (DC,)}
        sign = sorted(mm for mm in METRICS if pr["identity_axis"]["m"][mm] < 0)
        res["datasets"][name] = {"rho_vs_ts": rhos, "all_models_ge_0.7": bool(all(r >= 0.7 for r in rhos.values())),
                                 "models_below_0.7": [k for k, r in rhos.items() if not r >= 0.7],
                                 "identity_inverting_metrics": sign, "sign_pattern_identical": sign == ts_sign,
                                 "procrustes_median_all_cells": {model: pr[model][RULE_SCORING[model]]["procrustes_residual"] for model in pr}}
    if set(res["datasets"]) == {"hmba", "jorstad"}:
        d = res["datasets"]
        ok = [n for n in d if d[n]["all_models_ge_0.7"]]
        if len(ok) == 2 and all(d[n]["sign_pattern_identical"] for n in d):
            v = "profiles transfer; criterion 1 met"
        elif len(ok) == 1:
            bad = [n for n in d if n not in ok][0]
            v = f"partial transfer; criterion 1 not met ({bad} breaks in {d[bad]['models_below_0.7']})"
        else:
            v = "profiles are dataset-specific; criterion 1 fails"
            if len(ok) == 2:
                v += " (rho >= 0.7 in every model in both datasets, but the sign pattern differs; the rule's 'otherwise' branch)"
        res["verdict"] = v
        allp = {**{n: d[n]["procrustes_median_all_cells"] for n in d}, "ts": {m: ts[m][RULE_SCORING[m]]["procrustes_residual"] for m in ts}}
        res["procrustes_below_0.4_everywhere"] = {"values": allp, "holds": bool(all(v < 0.4 for x in allp.values() for v in x.values()))}
    out["rule"] = res
    out["criterion2_inputs"] = {
        "scoring": C2_SCORING,
        "ts": {model: {mm: ts[model][C2_SCORING[model]][mm] for mm in METRICS} for model in ts},
        **{n: {model: {mm: profile(ds)[model][C2_SCORING[model]][mm] for mm in METRICS} for model in MODELS + (DC,)}
           for n, ds in out["datasets"].items()}}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", choices=("hmba", "jorstad"), required=True)
    name = ap.parse_args().dataset
    result = run_dataset(name)
    # read the JSON only now, so a run of the other dataset that finished meanwhile is kept
    out = json.load(open(OUTJ)) if OUTJ.exists() else {"config": {
        "seed": SEED, "n_replicates": N_REP, "levels": LEVELS, "models": MODELS + (DC,), "metrics": METRICS,
        "n_perm_calibration_and_evaluation": t1d.N_PERM, "n_perm_target": N_STD_PERM, "bisect_tol": t1d.BISECT_TOL,
        "window": t1d.WINDOW, "rule_scoring": RULE_SCORING, "a1": "floor >= target - 0.05 -> target = floor + 0.13"}, "datasets": {}}
    out["datasets"][name] = result
    out = evaluate(out)
    with open(OUTJ, "w") as f:
        json.dump(out, f)
    print(json.dumps({"target": out["datasets"][name]["target"], "calibration": {k: out["datasets"][name]["calibration"][k]
                      for k in ("own_target", "floor_unplanted_donor_half", "label", "target_used", "status")},
                      "rule": out["rule"]}, indent=1, default=str)[:6000])


if __name__ == "__main__":
    main()
