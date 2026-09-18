"""Gate 2, G4: does the floored configuration statistic order species pairs by divergence time?

Series (type sets from prep3_typesets.json):
  Jorstad  10 pairs of the five primates; primary set 39 types; sensitivity series 31 types
           (>= 100 per primary-floor half)
  HMBA     human-macaque, human-marmoset, macaque-marmoset; primary set 50 types; sensitivity series
           45 types
Each series runs in two transforms (Part 2 amendment):
  log1p CP10K    the primary space; A3 applies here
  log2(CPM+1)    HMBA: the h5ad's native values (CPM over its 16,630 genes). Jorstad: computed from the
                 NeMO counts (prep2's export), with CPM over the 11,292 genes.
Pair obs/null: the primary pipeline, 10,000 permutations. The reference is the species that comes
first in (human, chimp, gorilla, rhesus, marmoset) or (human, macaque, marmoset).

Floors (A2):
  primary      Median obs/null over 20 stratified cell-level halves. V6's tissue_stratified_split is
               used unmodified, with its stratum key set to donor x dissection (Jorstad `dataset`;
               HMBA library region). 1d's pipeline, 1,000 permutations, on the series' types.
  sensitivity  Median donor-half obs/null over the valid partitions in prep3 (>= 50 per half; A5 for
               HMBA macaque), for species with >= 4 donors. Where none is valid: "not computable".
Floored excess: (obs/null - f)/(1 - f), with f the mean of the pair's two species floors.

Rule (PLAN.md G4, with A3). On the Jorstad log1p CP10K primary series, Spearman rho(floored excess,
TimeTree median time):
  - rho >= 0.8, and every 28.8 Ma pair below every 42.9 Ma pair -> met;
  - rho >= 0.8 with overlap -> partial;
  - 0.5 <= rho < 0.8 -> partial; the pairs that break the order are reported;
  - rho < 0.5 -> "the statistic is a null test, not a measurement; criterion 3 fails".
The HMBA series is "consistent" if human-macaque is below both marmoset pairs. The raw obs/null
series and the log2 series are reported the same way, along with whether the ordering of the time
levels matches between transforms. A6: human-mouse and human-mouse-lemur are omitted, so the series
spans 6-43 Ma.

HMBA's stratified-half sums (log1p CP10K and log2) come from one streaming pass. It covers the G4 and
G5 types (human and macaque 55, marmoset 50) and is saved to data/redteam_gate2/hmba/strat_halves.npz
for G5.

Output: g4_phylogenetic_validity.json, with every floor per seed or partition and each pair fit's
per-type residuals.

Usage (repo root):  python analysis/redteam/gate2/g4_phylogenetic_validity.py
"""
import contextlib, importlib.util, io, itertools, json, sys, time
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
OUTJ = HERE / "g4_phylogenetic_validity.json"
TS3 = json.load(open(HERE / "prep3_typesets.json"))
BG = Path.home() / "cellwarp_plans/cellwarp-basal-ganglia"
H5AD = BG / "analysis/hmba_data/aligned_log2_20250630.h5ad"
STRAT_NPZ = Path("data/redteam_gate2/hmba/strat_halves.npz")
JSP = ("human", "chimp", "gorilla", "rhesus", "marmoset")
HSP = ("human", "macaque", "marmoset")
SPACES = ("log1p_cp10k", "log2_cpm1")
N_SEEDS, N_STD, SEED = 20, 10_000, 42


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()):
        s.loader.exec_module(m)
    return m


t1d = load("t1d", HERE.parent / "gate1" / "test1d_plant_recover.py")
v6 = load("v6", HERE.parent / "gate1" / "followup" / "v6_within_atlas_floor.py")


def std_fit(cA, cB, types, genes):
    H, M = pd.DataFrame(cA, index=types, columns=genes), pd.DataFrame(cB, index=types, columns=genes)
    with contextlib.redirect_stdout(io.StringIO()):
        hp, mp, pca, ct = pca_reduce_centroids(H, M)
        r = procrustes_align(hp, mp)
        p, null = permutation_test(hp, mp, n_permutations=N_STD, seed=SEED)
    assert ct == list(types)
    return {"obs_null": float(r.distance / np.median(null)), "distance": float(r.distance), "null_median": float(np.median(null)),
            "p_value": float(p), "pca_k": int(pca.n_components_),
            "per_type_residual": dict(zip(types, map(float, np.linalg.norm(r.aligned_target - r.centered_reference, axis=1))))}


def floor_on(cA, cB, types, genes):
    p = t1d.pipeline(cA, cB, types, genes)
    return float(p["obs_null"]), int(p["k"])


def sum64(X, idx):
    return np.asarray(X[idx].sum(axis=0, dtype=np.float64)).ravel()


# ------------------------------------------------------------------------------------------ HMBA
def hmba_pass():
    """Stratified-half A sums per (species, type, seed) in both spaces; B = total - A."""
    if STRAT_NPZ.exists():
        return dict(np.load(STRAT_NPZ, allow_pickle=True))
    h = TS3["HMBA"]
    tsets = {"human": h["matched_sets"]["Human_Macaque"], "macaque": h["matched_sets"]["Human_Macaque"],
             "marmoset": h["G4"]["min50"]["types"]}
    cl = pd.read_parquet(BG / "analysis/hmba_meta/cell_labels.parquet", columns=["species", "donor_label", "group"])
    with h5py.File(H5AD, "r") as f:
        g = f["obs"]["library_label"]
        cats = np.array([x.decode() if isinstance(x, bytes) else x for x in g["categories"][:]], dtype=object)
        lib = cats[g["codes"][:]]
    libt = pd.read_csv("data/redteam_gate2/step0/hmba_library_20250630.csv")
    region = pd.Series(lib).map(dict(zip(libt["library_label"], libt["region_of_interest_label"]))).values
    sp_arr, dn, grp = cl["species"].str.lower().values, cl["donor_label"].astype(str).values, cl["group"].astype(str).values
    rows, tix, W = {}, {}, {}
    for s, types in tsets.items():
        idx = np.where((sp_arr == s) & np.isin(grp, types))[0]
        o = {"cell_type": grp[idx], "tissue": np.char.add(np.char.add(dn[idx].astype(str), "|"), region[idx].astype(str))}
        masks = np.column_stack([v6.tissue_stratified_split(o, types, s_) for s_ in range(N_SEEDS)])
        rows[s], tix[s], W[s] = idx, np.array([types.index(x) for x in grp[idx]]), masks.astype(np.float64)
    G = 16630
    acc = {(s, sp_): np.zeros((len(tsets[s]), N_SEEDS, G)) for s in tsets for sp_ in SPACES}
    cnt = {s: np.zeros((len(tsets[s]), N_SEEDS)) for s in tsets}
    for s in tsets:
        for ti in range(len(tsets[s])):
            cnt[s][ti] = W[s][tix[s] == ti].sum(axis=0)
    t0 = time.time()
    with h5py.File(H5AD, "r") as f:
        X = f["X"]
        ip = X["indptr"][:]
        n = len(ip) - 1
        for s0 in range(0, n, 50_000):
            e = min(s0 + 50_000, n)
            a, b = ip[s0], ip[e]
            nat = X["data"][a:b].astype(np.float64)
            idx_ = X["indices"][a:b]
            ptr = ip[s0:e + 1] - a
            mats = {"log2_cpm1": sp.csr_matrix((nat, idx_, ptr), shape=(e - s0, G)),
                    "log1p_cp10k": sp.csr_matrix((np.log1p(np.expm1(nat * np.log(2.0)) / 100.0), idx_, ptr), shape=(e - s0, G))}
            for s in tsets:
                lo, hi = np.searchsorted(rows[s], [s0, e])
                if lo == hi:
                    continue
                loc, ts_, ws = rows[s][lo:hi] - s0, tix[s][lo:hi], W[s][lo:hi]
                for ti in np.unique(ts_):
                    sel = ts_ == ti
                    for sp_ in SPACES:
                        acc[(s, sp_)][ti] += (mats[sp_][loc[sel]].T @ ws[sel]).T
            if (s0 // 50_000) % 8 == 0:
                print(f"    hmba strat pass {e:,}/{n:,} {time.time() - t0:.0f}s", flush=True)
    out = {f"A_{s}_{sp_}": acc[(s, sp_)] for s in tsets for sp_ in SPACES}
    out.update({f"cnt_{s}": cnt[s] for s in tsets})
    out.update({f"types_{s}": np.array(tsets[s], dtype=object) for s in tsets})
    np.savez(STRAT_NPZ, **out)
    return dict(np.load(STRAT_NPZ, allow_pickle=True))


def hmba_inputs():
    pb = np.load("data/redteam_gate2/hmba/pseudobulk_gate2.npz", allow_pickle=True)
    pbd, pbg, nG = [str(x) for x in pb["donors"]], [str(x) for x in pb["groups"]], int(pb["nG"])
    accs = {"log1p_cp10k": pb["acc_converted"], "log2_cpm1": pb["acc_native"]}
    cnt = pb["count"]
    sp_of = {d: str(s).lower() for d, s in zip(pbd, pb["donor_species"])}
    genes = [str(x) for x in pb["genes_id"]]

    def donor_sum(space, donors, types):
        gi = np.array([pbg.index(t) for t in types])
        s, c = np.zeros((len(types), accs[space].shape[1])), np.zeros(len(types))
        for d in donors:
            di = pbd.index(d)
            s += accs[space][di * nG + gi]
            c += cnt[di * nG + gi]
        return s, c
    return genes, donor_sum, {s: [d for d in pbd if sp_of[d] == s] for s in HSP}


# ------------------------------------------------------------------------------------------ Jorstad
def jorstad_species(s, types, space):
    """Per-(type, donor) float64 sums and counts, and stratified-half A sums per (type, seed)."""
    if space == "log1p_cp10k":
        a = ad.read_h5ad(f"data/redteam_gate2/jorstad/{s}.h5ad")
        X, obs, genes = a.X.tocsr(), a.obs, list(a.var_names)
    else:
        d = Path("data/redteam_gate2/jorstad/export") / s
        nnz_row = np.fromfile(d / "rownnz.int32", dtype=np.int32)
        indptr = np.concatenate([[0], np.cumsum(nnz_row, dtype=np.int64)])
        present = np.array([int(x) for x in (d / "gene_present.txt").read_text().split()], bool)
        C = sp.csr_matrix((np.fromfile(d / "data.int32", dtype=np.int32).astype(np.float64),
                           np.fromfile(d / "indices.int32", dtype=np.int32), indptr), shape=(len(nnz_row), int(present.sum())))
        a = ad.read_h5ad(f"data/redteam_gate2/jorstad/{s}.h5ad", backed="r")
        obs, genes = a.obs.copy(), list(a.var_names)
        a.file.close()
        assert present.all() and C.shape[1] == len(genes)           # every candidate is in the common space
        lib = np.asarray(C.sum(axis=1)).ravel()
        C.data *= np.repeat(1e6 / lib, np.diff(C.indptr))       # CPM over the 11,292 genes, in place
        np.log2(1.0 + C.data, out=C.data)
        X = C
    ct, dn, ds = obs["cross_species_cluster"].astype(str).values, obs["donor"].astype(str).values, obs["dataset"].astype(str).values
    donors = sorted(np.unique(dn))
    idx = np.where(np.isin(ct, types))[0]
    o = {"cell_type": ct[idx], "tissue": np.char.add(np.char.add(dn[idx].astype(str), "|"), ds[idx].astype(str))}
    masks = np.column_stack([v6.tissue_stratified_split(o, types, s_) for s_ in range(N_SEEDS)])
    td = {(t, d): sum64(X, np.where((ct == t) & (dn == d))[0]) for t in types for d in donors}
    tdn = {(t, d): int(((ct == t) & (dn == d)).sum()) for t in types for d in donors}
    A, An = np.zeros((len(types), N_SEEDS, len(genes))), np.zeros((len(types), N_SEEDS))
    for ti, t in enumerate(types):
        sel = ct[idx] == t
        rows_t = idx[sel]
        for s_ in range(N_SEEDS):
            A[ti, s_] = sum64(X, rows_t[masks[sel, s_]])
            An[ti, s_] = masks[sel, s_].sum()
    del X
    return {"genes": genes, "donors": donors, "td": td, "tdn": tdn, "A": A, "An": An}


# ------------------------------------------------------------------------------------------ series logic
def floors(types, genes, total, total_n, A, An, part_cent, parts, prim_types):
    """Primary floor over 20 seeds (types indexed within prim_types), and the sensitivity floor over parts."""
    ti = [prim_types.index(t) for t in types]
    prim = []
    for s_ in range(N_SEEDS):
        cA = A[ti, s_] / An[ti, s_][:, None]
        cB = (total - A[ti, s_]) / (total_n - An[ti, s_])[:, None]
        prim.append(floor_on(cA, cB, types, genes))
    sens = [dict(zip(("obs_null", "pca_k"), floor_on(*part_cent(pa, pb_), types, genes)), donors_A=pa, donors_B=pb_) for pa, pb_ in parts] if parts else []
    return {"primary": {"median": float(np.median([x[0] for x in prim])), "per_seed": [x[0] for x in prim], "pca_k": [x[1] for x in prim]},
            "sensitivity": ({"median": float(np.median([x["obs_null"] for x in sens])), "n_partitions": len(sens), "per_partition": sens}
                            if sens else {"median": None, "n_partitions": 0, "note": "not computable"})}


def excess(on, f):
    return None if f is None else (on - f) / (1 - f)


def order_reading(pairs, times, key):
    """A3 reading on a 10-pair Jorstad series."""
    vals = np.array([p[key] for p in pairs])
    t = np.array([times[p["pair"]] for p in pairs])
    r = float(spearmanr(vals, t).correlation)
    lv = {tt: sorted(float(v) for v, x in zip(vals, t) if x == tt) for tt in sorted(set(t))}
    sep = max(lv[28.82]) < min(lv[42.9])
    disc = [(pairs[i]["pair"], pairs[j]["pair"]) for i in range(len(pairs)) for j in range(len(pairs))
            if t[i] < t[j] and vals[i] > vals[j]]
    if r >= 0.8 and sep:
        reading = "met: the floored statistic tracks divergence time; criterion 3 met"
    elif r >= 0.8:
        reading = "partial (rho >= 0.8 with overlap between 28.8 and 42.9 Ma)"
    elif r >= 0.5:
        reading = "partial; the pairs that break the order are listed"
    else:
        reading = "the statistic is a null test, not a measurement; criterion 3 fails"
    med = {str(tt): float(np.median(v)) for tt, v in lv.items()}
    return {"rho_vs_time": r, "separation_28.8_below_42.9": bool(sep), "reading": reading,
            "within_level_range": {str(tt): [min(v), max(v)] for tt, v in lv.items()}, "between_level_median": med,
            "level_order_by_median": [k for k, _ in sorted(med.items(), key=lambda kv: kv[1])], "discordant_pairs": disc}


def run_series(name, pairs, types, genes, sp_data, times, space):
    """sp_data[s] -> dict(total, total_n, A, An, prim_types, part_cent, parts)."""
    fl = {s: floors(types, genes, d["total"], d["total_n"], d["A"], d["An"], d["part_cent"], d["parts"], d["prim_types"])
          for s, d in sp_data.items()}
    out = []
    for a, b in pairs:
        fit = std_fit(sp_data[a]["cent"], sp_data[b]["cent"], types, genes)
        fp = (fl[a]["primary"]["median"] + fl[b]["primary"]["median"]) / 2
        fs = ((fl[a]["sensitivity"]["median"] + fl[b]["sensitivity"]["median"]) / 2
              if fl[a]["sensitivity"]["median"] is not None and fl[b]["sensitivity"]["median"] is not None else None)
        out.append({"pair": f"{a}-{b}", "time_Ma": times[f"{a}-{b}"], **{k: fit[k] for k in ("obs_null", "distance", "null_median", "p_value", "pca_k")},
                    "floor_primary": fp, "floored_excess_primary": excess(fit["obs_null"], fp),
                    "floor_sensitivity": fs, "floored_excess_sensitivity": excess(fit["obs_null"], fs),
                    "per_type_residual": fit["per_type_residual"]})
    return {"series": name, "space": space, "n_types": len(types), "types": types, "floors": fl, "pairs": out}


def times_table():
    t = pd.read_csv(HERE / "prep0_divergence_times.csv")
    name = {"chimp": "chimp", "gorilla": "gorilla", "macaque": "rhesus", "marmoset": "marmoset", "human": "human"}
    out = {}
    for _, r in t.iterrows():
        a, b = r["species_a"], r["species_b"]
        if a in name and b in name:
            out[f"{name[a]}-{name[b]}"] = float(r["median_time_Ma"])
            out[f"{name[b]}-{name[a]}"] = float(r["median_time_Ma"])
            if "macaque" in (a, b):          # HMBA naming
                x, y = ("macaque" if a == "macaque" else name[a]), ("macaque" if b == "macaque" else name[b])
                out[f"{x}-{y}"] = out[f"{y}-{x}"] = float(r["median_time_Ma"])
    return out


def main():
    t0 = time.time()
    times = times_table()
    res = {"times_source": "prep0_divergence_times.csv (TimeTree, accessed 2026-09-18)", "jorstad": {}, "hmba": {},
           "a6": "human-mouse and human-mouse-lemur omitted (no shared cortical types); the series spans 6-43 Ma only"}
    # ---------------- Jorstad
    jp = list(itertools.combinations(JSP, 2))
    g4j = TS3["Jorstad"]["G4"]
    union = g4j["min50"]["types"]
    for space in SPACES:
        data = {s: jorstad_species(s, union, space) for s in JSP}
        genes = data["human"]["genes"]
        for series, key in (("primary_39", "min50"), ("sensitivity_31", "min100")):
            types = g4j[key]["types"]
            spd = {}
            for s in JSP:
                d = data[s]
                total = np.vstack([sum(d["td"][(t, x)] for x in d["donors"]) for t in types])
                total_n = np.array([sum(d["tdn"][(t, x)] for x in d["donors"]) for t in types], float)

                def part_cent(pa, pb_, d=d, types=types):
                    return tuple(np.vstack([sum(d["td"][(t, x)] for x in side) / sum(d["tdn"][(t, x)] for x in side) for t in types])
                                 for side in (pa, pb_))
                sens = g4j[key]["sensitivity_floor_partitions"][s].get("valid", [])
                spd[s] = {"cent": total / total_n[:, None], "total": total, "total_n": total_n, "A": d["A"], "An": d["An"],
                          "prim_types": union, "part_cent": part_cent, "parts": sens}
            res["jorstad"][f"{series}__{space}"] = run_series(series, jp, types, genes, spd, times, space)
            print(f"  jorstad {series} {space} done [{time.time() - t0:.0f}s]", flush=True)
        del data
    # ---------------- HMBA
    strat = hmba_pass()
    genes, donor_sum, donors_of = hmba_inputs()
    hp = [("human", "macaque"), ("human", "marmoset"), ("macaque", "marmoset")]
    g4h = TS3["HMBA"]["G4"]
    for space in SPACES:
        for series, key in (("primary_50", "min50"), ("sensitivity_45", "min100")):
            types = g4h[key]["types"]
            spd = {}
            for s in HSP:
                total, total_n = donor_sum(space, donors_of[s], types)
                prim_types = [str(x) for x in strat[f"types_{s}"]]
                ti = [prim_types.index(t) for t in types]
                A_full, An_full = strat[f"A_{s}_{space}"], strat[f"cnt_{s}"]

                def part_cent(pa, pb_, space=space, types=types):
                    return tuple(x / c[:, None] for x, c in (donor_sum(space, pa, types), donor_sum(space, pb_, types)))
                parts = g4h[key]["sensitivity_floor_partitions"][s.capitalize()].get("valid", [])
                spd[s] = {"cent": total / total_n[:, None], "total": total, "total_n": total_n,
                          "A": A_full, "An": An_full, "prim_types": prim_types, "part_cent": part_cent, "parts": parts}
            res["hmba"][f"{series}__{space}"] = run_series(series, hp, types, genes, spd, times, space)
            print(f"  hmba {series} {space} done [{time.time() - t0:.0f}s]", flush=True)
    # ---------------- readings
    readings = {}
    for key, s in res["jorstad"].items():
        readings[f"jorstad {key}"] = {"floored_primary": order_reading(s["pairs"], times, "floored_excess_primary"),
                                      "raw_obs_null": order_reading(s["pairs"], times, "obs_null")}
        if all(p["floored_excess_sensitivity"] is not None for p in s["pairs"]):
            readings[f"jorstad {key}"]["floored_sensitivity"] = order_reading(s["pairs"], times, "floored_excess_sensitivity")
        else:
            readings[f"jorstad {key}"]["floored_sensitivity_pairs"] = {p["pair"]: p["floored_excess_sensitivity"] for p in s["pairs"]}
    for key, s in res["hmba"].items():
        v = {p["pair"]: p for p in s["pairs"]}
        hm = v["human-macaque"]
        entry = {}
        for k in ("floored_excess_primary", "obs_null", "floored_excess_sensitivity"):
            if hm[k] is None or any(v[x][k] is None for x in ("human-marmoset", "macaque-marmoset")):
                entry[k] = "not computable"
                continue
            entry[k] = {"values": {x: v[x][k] for x in v},
                        "consistent": bool(hm[k] < v["human-marmoset"][k] and hm[k] < v["macaque-marmoset"][k])}
        readings[f"hmba {key}"] = entry
    prim = readings["jorstad primary_39__log1p_cp10k"]["floored_primary"]
    l2 = readings["jorstad primary_39__log2_cpm1"]["floored_primary"]
    a = [p["floored_excess_primary"] for p in res["jorstad"]["primary_39__log1p_cp10k"]["pairs"]]
    b = [p["floored_excess_primary"] for p in res["jorstad"]["primary_39__log2_cpm1"]["pairs"]]
    res["verdict"] = {"rule_series": "jorstad primary_39, log1p CP10K, primary floor", "rho": prim["rho_vs_time"],
                      "separation": prim["separation_28.8_below_42.9"], "reading": prim["reading"],
                      "hmba_consistent_log1p": readings["hmba primary_50__log1p_cp10k"]["floored_excess_primary"],
                      "transform_comparison": {"level_order_log1p": prim["level_order_by_median"], "level_order_log2": l2["level_order_by_median"],
                                               "same_level_order": prim["level_order_by_median"] == l2["level_order_by_median"],
                                               "rho_pairs_between_transforms": float(spearmanr(a, b).correlation)}}
    res["readings"] = readings
    res["runtime_sec"] = round(time.time() - t0, 1)
    json.dump(res, open(OUTJ, "w"), indent=1)
    print(json.dumps(res["verdict"], indent=1))


if __name__ == "__main__":
    main()
