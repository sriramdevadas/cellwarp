"""Gate 2, C2 (control for G6): is the "out of span" component divergence, or noise?

Applies G6's decomposition (g6_real_divergence.decompose, reused unmodified) to the within-species
donor-half displacement, all cells, with half A standing in for the reference species:
  HMBA human     50 types, part 1's 20 G1 partitions (prep3_typesets.json); converted sums from
                 prep1_hmba.py
  Jorstad human  39 types, the 8 distinct G1 partitions (the 20 replicates only repeat them)
  TS human       35 types, 1d's 20 partitions (1d's draw_splits); data/redteam_gate1/ts_primary_cells.h5ad
Each half is centred on its own grand centroid; d_i = c~B_i - c~A_i; v_i = c~A_i; the span comes from
half A.

The cross-species decomposition is recomputed on the same types (IMPLEMENTATION_NOTES.md, Part 2):
  HMBA     human-macaque on the 50 types
  Jorstad  human-rhesus and human-marmoset on the 39 types, pooled
  TS       human-mouse on the 35 types (identical to G6)
G6's own reported medians are shown alongside.

Noise bound. x is the within-species median (c). y = median |d|^2 within / median |d|^2 cross. The
bound is x.y; the ratio cross/within = 1/y is also reported.

Rule (PLAN.md, C2): cross (c) - within (c) >= 0.20 in every dataset -> the G6 statement stands.
Otherwise it is narrowed to "the out-of-span component is dominated by within-species variation", and
the manuscript must not quote the 59-81%.

Output: c2_span_noise_control.json. Per-type fractions are retained for every partition.

Usage (repo root):  python analysis/redteam/gate2/c2_span_noise_control.py
"""
import contextlib, importlib.util, io, json, sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, "src")
import anndata as ad  # noqa: E402

HERE = Path(__file__).resolve().parent
OUTJ = HERE / "c2_span_noise_control.json"
TS3 = json.load(open(HERE / "prep3_typesets.json"))
G6J = json.load(open(HERE / "g6_real_divergence.json"))


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()):
        s.loader.exec_module(m)
    return m


g6 = load("g6", HERE / "g6_real_divergence.py")
t1d = load("t1d", HERE.parent / "gate1" / "test1d_plant_recover.py")


def frac_record(dec):
    return {"fractions": dec["fractions"], "d_norm2": {t: v ** 2 for t, v in dec["displacement_norm"].items()},
            "span_rank": dec["span_rank"]}


def pooled(records):
    vals = {k: [x for r in records for x in r["fractions"][k].values()] for k in "abc"}
    d2 = [x for r in records for x in r["d_norm2"].values()]
    return {"median": {k: float(np.median(v)) for k, v in vals.items()},
            "iqr": {k: [float(np.percentile(v, 25)), float(np.percentile(v, 75))] for k, v in vals.items()},
            "median_d_norm2": float(np.median(d2)), "n_values": len(d2)}


def per_partition_summary(records):
    meds = {k: [float(np.median(list(r["fractions"][k].values()))) for r in records] for k in "abc"}
    return {k: {"median": float(np.median(v)), "min": float(min(v)), "max": float(max(v))} for k, v in meds.items()}


def mean_rows(X, idx):
    return np.asarray(X[idx].mean(axis=0), dtype=np.float64).ravel()


def hmba():
    g = TS3["HMBA"]["G1"]
    types, parts = g["types"], g["partitions"]
    pb = np.load("data/redteam_gate2/hmba/pseudobulk_gate2.npz", allow_pickle=True)
    pbd, pbg, nG = [str(x) for x in pb["donors"]], [str(x) for x in pb["groups"]], int(pb["nG"])
    acc, cnt = pb["acc_converted"], pb["count"]
    gi = np.array([pbg.index(t) for t in types])
    genes = [str(x) for x in pb["genes_id"]]

    def cent(donors):
        s, c = np.zeros((len(types), acc.shape[1])), np.zeros(len(types))
        for d in donors:
            di = pbd.index(d)
            s += acc[di * nG + gi]
            c += cnt[di * nG + gi]
        return s / c[:, None]
    within = []
    for p, (A, B) in enumerate(parts):
        rec = frac_record(g6.decompose(cent(A), cent(B), types, genes))
        rec.update({"partition": p, "donors_A": A})
        within.append(rec)
    hum = [d for d, s in zip(pbd, pb["donor_species"]) if s == "Human"]
    mq = [d for d, s in zip(pbd, pb["donor_species"]) if s == "Macaque"]
    cross = [dict(frac_record(g6.decompose(cent(hum), cent(mq), types, genes)), pair="human-macaque")]
    return types, within, cross, ["hmba"]


def jorstad():
    g = TS3["Jorstad"]["G1"]
    types, parts = g["types"], g["partitions_in_draw_order"]
    cen = {}
    for s in ("human", "rhesus", "marmoset"):
        a = ad.read_h5ad(f"data/redteam_gate2/jorstad/{s}.h5ad")
        X, ct, dn = a.X.tocsr(), a.obs["cross_species_cluster"].astype(str).values, a.obs["donor"].astype(str).values
        genes = list(a.var_names)
        if s == "human":
            halves = []
            for A, B in parts:
                inA = np.isin(dn, A)
                halves.append((np.vstack([mean_rows(X, np.where((ct == t) & inA)[0]) for t in types]),
                               np.vstack([mean_rows(X, np.where((ct == t) & ~inA)[0]) for t in types]), A))
        cen[s] = np.vstack([mean_rows(X, np.where(ct == t)[0]) for t in types])
        del a, X
    within = []
    for p, (cA, cB, A) in enumerate(halves):
        rec = frac_record(g6.decompose(cA, cB, types, genes))
        rec.update({"partition": p, "donors_A": A})
        within.append(rec)
    cross = [dict(frac_record(g6.decompose(cen["human"], cen[o], types, genes)), pair=f"human-{o}") for o in ("rhesus", "marmoset")]
    return types, within, cross, ["jorstad"]


def ts():
    a = ad.read_h5ad(t1d.CELLS)
    X = a.X.tocsr()
    types = sorted(a.obs["cell_type"].astype(str).unique())
    genes = list(a.var_names)
    ct, dn = a.obs["cell_type"].astype(str).values, a.obs["donor_id"].astype(str).values
    donors = sorted(np.unique(dn))
    M = np.array([[np.sum((ct == t) & (dn == d)) for d in donors] for t in types])
    splits, _ = t1d.draw_splits(M, donors)
    within = []
    for p, sA in enumerate(splits):
        inA = np.isin(dn, [donors[i] for i in np.where(sA)[0]])
        cA = np.vstack([mean_rows(X, np.where((ct == t) & inA)[0]) for t in types])
        cB = np.vstack([mean_rows(X, np.where((ct == t) & ~inA)[0]) for t in types])
        rec = frac_record(g6.decompose(cA, cB, types, genes))
        rec.update({"partition": p, "donors_A": [donors[i] for i in np.where(sA)[0]]})
        within.append(rec)
    H = pd.read_csv("output/phase2/scaled_35types/centroids_human_35.csv", index_col=0)
    Mm = pd.read_csv("output/phase2/scaled_35types/centroids_mouse_35.csv", index_col=0)
    assert list(H.index) == types and list(H.columns) == genes
    cross = [dict(frac_record(g6.decompose(H.values, Mm.values, types, genes)), pair="human-mouse")]
    return types, within, cross, ["ts"]


def main():
    res = {"datasets": {}}
    g6med = {ds: G6J["datasets"][ds]["median_fraction"] for ds in ("hmba", "jorstad", "ts")}
    for name, fn in (("hmba", hmba), ("jorstad", jorstad), ("ts", ts)):
        types, within, cross, _ = fn()
        w, c = pooled(within), pooled(cross)
        x, y = w["median"]["c"], w["median_d_norm2"] / c["median_d_norm2"]
        diff = c["median"]["c"] - w["median"]["c"]
        diff_g6 = g6med[name]["c"] - w["median"]["c"]
        res["datasets"][name] = {
            "n_types": len(types), "types": types, "n_partitions": len(within),
            "within": {"pooled": w, "per_partition_medians": per_partition_summary(within), "per_partition": within},
            "cross_matched_types": {"pooled": c, "pairs": cross},
            "cross_g6_reported_median": g6med[name],
            "c_cross_minus_within_matched": diff, "c_cross_minus_within_vs_g6_reported": diff_g6,
            "noise_bound": {"x_within_median_c": x, "y_within_over_cross_median_d_norm2": y, "bound_x_times_y": x * y,
                            "ratio_cross_over_within_median_d_norm2": 1 / y}}
        print(f"{name}: within (a,b,c) = {[round(w['median'][k], 3) for k in 'abc']}, cross matched = "
              f"{[round(c['median'][k], 3) for k in 'abc']}, diff(c) = {diff:+.3f} (vs G6 reported {diff_g6:+.3f}); "
              f"cross/within |d|^2 = {1 / y:.2f}, bound x.y = {x * y:.3f}", flush=True)
    stands = all(res["datasets"][d]["c_cross_minus_within_matched"] >= 0.20 for d in res["datasets"])
    stands_g6 = all(res["datasets"][d]["c_cross_minus_within_vs_g6_reported"] >= 0.20 for d in res["datasets"])
    res["rule"] = {"reading_matched_types": ("G6 statement stands: most real divergence lies outside the identity span" if stands else
                                             "narrowed: the out-of-span component is dominated by within-species variation; "
                                             "the manuscript must not quote the 59-81%"),
                   "holds_matched_types": stands, "holds_vs_g6_reported": stands_g6,
                   "differences_matched": {d: res["datasets"][d]["c_cross_minus_within_matched"] for d in res["datasets"]},
                   "differences_vs_g6_reported": {d: res["datasets"][d]["c_cross_minus_within_vs_g6_reported"] for d in res["datasets"]}}
    json.dump(res, open(OUTJ, "w"), indent=1)
    print(json.dumps(res["rule"], indent=1))


if __name__ == "__main__":
    main()
