"""Gate 2, G5: is the floored statistic comparable across type counts?

HMBA human-macaque, log1p CP10K, on the 55 types (all >= 50 per primary-floor half in both species;
prep3_typesets.json). Subsets: 100 random subsets each at n = 15, 25, 35 and 45, drawn in that order
from one default_rng(42) (without replacement within a subset), plus the full 55.

Per subset:
  obs/null   the primary pipeline, 10,000 permutations
  primary floors   human and macaque; 20 stratified cell-level halves each (A2); the half sums come
                   from G4's HMBA pass (data/redteam_gate2/hmba/strat_halves.npz); 1,000 permutations;
                   the pair floor is the mean of the two
  sensitivity floors   human: up to the first 20 partitions valid at >= 50 per half on the subset's
                       types, in the order of 1d's RNG draw loop (seed 42). Macaque: every valid
                       A5-constrained partition. "not computable" where none is valid.
  floored excess   (obs/null - f)/(1 - f)

Rule (PLAN.md, G5). Spread = max - min of the five per-n medians. If the floored excess spread is
< 0.10 while raw obs/null spreads more -> the floored statistic is comparable across type counts.
Otherwise the tool reports per-pair significance only, and criterion 3 is downgraded even if G4
passes.

Subsets run in parallel worker processes, each with one BLAS thread. Every subset is seeded, so the
result does not depend on the scheduling.

Output: g5_type_count_comparability.json, with every subset's types and values.

Usage (repo root):  python analysis/redteam/gate2/g5_type_count_comparability.py [n_workers]
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import contextlib, importlib.util, io, itertools, json, sys, time  # noqa: E402
from multiprocessing import get_context  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, "src")
from cellwarp.procrustes import pca_reduce_centroids, permutation_test, procrustes_align  # noqa: E402

HERE = Path(__file__).resolve().parent
OUTJ = HERE / "g5_type_count_comparability.json"
LEVELS, N_SUB, N_SEEDS, N_STD, SEED, N_SENS = (15, 25, 35, 45), 100, 20, 10_000, 42, 20
_D = {}


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()):
        s.loader.exec_module(m)
    return m


def init():
    ts3 = json.load(open(HERE / "prep3_typesets.json"))["HMBA"]
    strat = np.load("data/redteam_gate2/hmba/strat_halves.npz", allow_pickle=True)
    pb = np.load("data/redteam_gate2/hmba/pseudobulk_gate2.npz", allow_pickle=True)
    pbd, pbg, nG = [str(x) for x in pb["donors"]], [str(x) for x in pb["groups"]], int(pb["nG"])
    types = ts3["G5"]["min50"]["types"]
    _D.update(types=types, genes=[str(x) for x in pb["genes_id"]], pbd=pbd, pbg=pbg, nG=nG,
              acc=pb["acc_converted"], cnt=pb["count"], nem=set(ts3["nemestrina_donors"]),
              donors={s: [d for d, sp in zip(pbd, pb["donor_species"]) if str(sp).lower() == s] for s in ("human", "macaque")},
              t1d=load("t1d", HERE.parent / "gate1" / "test1d_plant_recover.py"))
    for s in ("human", "macaque"):
        st = [str(x) for x in strat[f"types_{s}"]]
        ix = [st.index(t) for t in types]
        _D[f"A_{s}"], _D[f"An_{s}"] = strat[f"A_{s}_log1p_cp10k"][ix], strat[f"cnt_{s}"][ix]


def donor_sum(donors, ti):
    acc, cnt, nG = _D["acc"], _D["cnt"], _D["nG"]
    gi = np.array([_D["pbg"].index(_D["types"][i]) for i in ti])
    s, c = np.zeros((len(ti), acc.shape[1])), np.zeros(len(ti))
    for d in donors:
        di = _D["pbd"].index(d)
        s += acc[di * nG + gi]
        c += cnt[di * nG + gi]
    return s, c


def partitions(donors):
    n, k = len(donors), len(donors) // 2
    seen, out = set(), []
    for A in itertools.combinations(range(n), k):
        B = tuple(i for i in range(n) if i not in A)
        key = frozenset([A, B])
        if key not in seen:
            seen.add(key)
            out.append(([donors[i] for i in A], [donors[i] for i in B]))
    return out


def sens_partitions(species, ti):
    donors = sorted(_D["donors"][species])
    cnts = {d: donor_sum([d], ti)[1] for d in donors}

    def valid(A, B):
        return (sum(cnts[d] for d in A) >= 50).all() and (sum(cnts[d] for d in B) >= 50).all()
    if species == "macaque":   # A5: one M. nemestrina donor in each half
        return [(A, B) for A, B in partitions(donors) if len(_D["nem"] & set(A)) == 1 and len(_D["nem"] & set(B)) == 1 and valid(A, B)]
    all_valid = {frozenset([tuple(A), tuple(B)]) for A, B in partitions(donors) if valid(A, B)}
    rng = np.random.default_rng(SEED)
    out, seen = [], set()
    while len(out) < min(N_SENS, len(all_valid)):          # 1d's draw loop
        a = np.zeros(len(donors), bool)
        a[rng.permutation(len(donors))[:len(donors) // 2]] = True
        A, B = [donors[i] for i in np.where(a)[0]], [donors[i] for i in np.where(~a)[0]]
        key = frozenset([tuple(A), tuple(B)])
        if key in seen or key not in all_valid:
            continue
        seen.add(key)
        out.append((A, B))
    return out


def one(job):
    level, k, ti = job
    t1d, types, genes = _D["t1d"], [_D["types"][i] for i in ti], _D["genes"]
    tot = {s: donor_sum(_D["donors"][s], ti) for s in ("human", "macaque")}
    cen = {s: tot[s][0] / tot[s][1][:, None] for s in tot}
    H, M = pd.DataFrame(cen["human"], index=types, columns=genes), pd.DataFrame(cen["macaque"], index=types, columns=genes)
    with contextlib.redirect_stdout(io.StringIO()):
        hp, mp, pca, ct = pca_reduce_centroids(H, M)
        r = procrustes_align(hp, mp)
        p, null = permutation_test(hp, mp, n_permutations=N_STD, seed=SEED)
    on = float(r.distance / np.median(null))
    prim, sens = {}, {}
    for s in ("human", "macaque"):
        A, An = _D[f"A_{s}"][ti], _D[f"An_{s}"][ti]
        vals = []
        for sd in range(N_SEEDS):
            cA = A[:, sd] / An[:, sd][:, None]
            cB = (tot[s][0] - A[:, sd]) / (tot[s][1] - An[:, sd])[:, None]
            vals.append(float(t1d.pipeline(cA, cB, types, genes)["obs_null"]))
        prim[s] = float(np.median(vals))
        parts = sens_partitions(s, ti)
        sv = []
        for Ad, Bd in parts:
            (sa, ca), (sb, cb) = donor_sum(Ad, ti), donor_sum(Bd, ti)
            sv.append(float(t1d.pipeline(sa / ca[:, None], sb / cb[:, None], types, genes)["obs_null"]))
        sens[s] = {"median": float(np.median(sv)) if sv else None, "n_partitions": len(sv)}
    fp = (prim["human"] + prim["macaque"]) / 2
    fs = (sens["human"]["median"] + sens["macaque"]["median"]) / 2 if all(sens[s]["median"] is not None for s in sens) else None
    return {"n": level, "subset": k, "types": types, "obs_null": on, "pca_k": int(pca.n_components_),
            "floor_primary": prim, "floor_pair_primary": fp, "floored_excess_primary": (on - fp) / (1 - fp),
            "floor_sensitivity": sens, "floored_excess_sensitivity": None if fs is None else (on - fs) / (1 - fs)}


def summ(v):
    v = np.asarray([x for x in v if x is not None], float)
    if not len(v):
        return {"median": None, "n": 0}
    q1, med, q3 = np.percentile(v, [25, 50, 75])
    return {"median": float(med), "q1": float(q1), "q3": float(q3), "iqr": float(q3 - q1), "n": int(len(v))}


def main():
    t0 = time.time()
    nw = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    types = json.load(open(HERE / "prep3_typesets.json"))["HMBA"]["G5"]["min50"]["types"]
    rng = np.random.default_rng(SEED)
    jobs = [(n, k, sorted(rng.choice(len(types), n, replace=False).tolist())) for n in LEVELS for k in range(N_SUB)]
    jobs.append(("all", 0, list(range(len(types)))))
    with get_context("spawn").Pool(nw, initializer=init) as pool:
        results = []
        for i, r in enumerate(pool.imap(one, jobs, chunksize=2)):
            results.append(r)
            if i % 40 == 0:
                print(f"  {i + 1}/{len(jobs)} subsets [{time.time() - t0:.0f}s]", flush=True)
    per_n = {}
    for lv in [*LEVELS, "all"]:
        rs = [r for r in results if r["n"] == lv]
        per_n[str(lv)] = {"raw_obs_null": summ([r["obs_null"] for r in rs]),
                          "floored_excess_primary": summ([r["floored_excess_primary"] for r in rs]),
                          "floor_pair_primary": summ([r["floor_pair_primary"] for r in rs]),
                          "floored_excess_sensitivity": summ([r["floored_excess_sensitivity"] for r in rs]),
                          "sensitivity_computable": int(sum(r["floored_excess_sensitivity"] is not None for r in rs)), "n_subsets": len(rs)}
    meds = {k: [per_n[str(lv)][k]["median"] for lv in [*LEVELS, "all"]] for k in ("raw_obs_null", "floored_excess_primary")}
    spread = {k: float(max(v) - min(v)) for k, v in meds.items()}
    comparable = spread["floored_excess_primary"] < 0.10 and spread["raw_obs_null"] > spread["floored_excess_primary"]
    out = {"n_types_full": len(types), "levels": [*LEVELS, "all"], "per_n": per_n, "spread_of_medians": spread,
           "verdict": ("the floored statistic is comparable across type counts and can be reported as one number" if comparable else
                       "the tool reports per-pair significance only; criterion 3 is downgraded even if G4 passes"),
           "subsets": results, "runtime_sec": round(time.time() - t0, 1)}
    json.dump(out, open(OUTJ, "w"), indent=1)
    print(json.dumps({"per_n": {k: {kk: (v[kk]["median"], v[kk].get("iqr")) for kk in ("raw_obs_null", "floored_excess_primary")}
                                for k, v in per_n.items()}, "spread": spread, "verdict": out["verdict"]}, indent=1))


if __name__ == "__main__":
    main()
