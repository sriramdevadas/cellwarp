"""Gate 3, R7: is the direction of a type's divergence reproducible across lineages? (Jorstad)

Definitions are fixed in IMPLEMENTATION_NOTES.md (R7), after the adviser's rulings Q5-Q7.

Displacements. Per pair (species A the earlier in human, chimp, gorilla, rhesus, marmoset), G6's centring:
c~ = c - mean over the 39 types, d_i = c~B_i - c~A_i. Subtracting the pair's mean displacement is the identity
(asserted). In-span and out-of-span follow G6's decomposition (the span of species A's centred centroids, SVD,
singular values > 1e-10 x max); G6's decompose, unmodified, is run on each pair and the squared norms computed
here must equal its magnitudes (asserted).
Test: the five branch-disjoint comparisons, unsigned |cos|, against 1,000 type-mismatched and 1,000 class-matched
draws per type (default_rng([42, c, i]); mismatched first). Shares over the 35 types with a class-matched null;
Astro_1, Micro-PVM_1, OPC_2 and Oligo_1 are scored against the mismatched null only.
Reliability: per pair and type, the median over 20 A2 splits of the signed cosine between the displacement built
from half 1 and from half 2 of both species (each half centred on its own grand centroid). A comparison is not
counted if either pair's median reliability is < 0.5. Disattenuated values are reported.
Context: the six shared-stem comparisons with their Brownian expectations, the nine shared-arm ape-monkey
comparisons, and HMBA's shared-arm comparisons.

Output: r7_direction.json.

Usage (repo root):  python analysis/redteam/gate3/r7_direction.py
"""
import contextlib, importlib.util, io, itertools, json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
G2 = HERE.parent / "gate2"
SPECIES = ("human", "chimp", "gorilla", "rhesus", "marmoset")
TEST = [("human-chimp", "gorilla-rhesus"), ("human-chimp", "gorilla-marmoset"), ("human-chimp", "rhesus-marmoset"),
        ("human-gorilla", "rhesus-marmoset"), ("chimp-gorilla", "rhesus-marmoset")]
STEM = [("human-rhesus", "chimp-marmoset", 0.319), ("human-rhesus", "gorilla-marmoset", 0.288),
        ("chimp-rhesus", "human-marmoset", 0.319), ("chimp-rhesus", "gorilla-marmoset", 0.288),
        ("gorilla-rhesus", "human-marmoset", 0.288), ("gorilla-rhesus", "chimp-marmoset", 0.288)]
N_DRAW, N_SPLITS = 1000, 20
SINGLETONS = ("Astro_1", "Micro-PVM_1", "OPC_2", "Oligo_1")


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()):
        s.loader.exec_module(m)
    return m


g6 = load("g6", G2 / "g6_real_divergence.py")


def displacement(CA, CB):
    """G6 centring; d, the in-span and out-of-span parts (span of species A's centred centroids)."""
    At, Bt = CA - CA.mean(axis=0), CB - CB.mean(axis=0)
    d = Bt - At
    d2 = d - d.mean(axis=0)                                  # the ruling's extra subtraction
    assert np.abs(d2 - d).max() <= 1e-10
    U, S, Vt = np.linalg.svd(At, full_matrices=False)
    Q = Vt[S > 1e-10 * S.max()]
    p = (d @ Q.T) @ Q
    return {"full": d, "in": p, "out": d - p}


def cos_rows(X, Y):
    return np.sum(X * Y, axis=1) / (np.linalg.norm(X, axis=1) * np.linalg.norm(Y, axis=1))


def cos_ij(X, Y):
    return (X / np.linalg.norm(X, axis=1)[:, None]) @ (Y / np.linalg.norm(Y, axis=1)[:, None]).T


def main():
    c = np.load("data/redteam_gate3/jorstad_cache.npz", allow_pickle=True)
    S, genes = [str(x) for x in c["types"]], [str(x) for x in c["genes"]]
    n = len(S)
    cm = pd.read_csv(HERE / "r5b_class_map.csv")
    cls = dict(zip(cm.loc[cm.dataset == "jorstad", "type"], cm.loc[cm.dataset == "jorstad", "class"]))
    cent = {s: c[f"{s}_total"] / c[f"{s}_n"][:, None] for s in SPECIES}
    pairs = [f"{a}-{b}" for a, b in itertools.combinations(SPECIES, 2)]
    disp = {}
    for p in pairs:
        a, b = p.split("-")
        disp[p] = displacement(cent[a], cent[b])
        dec = g6.decompose(cent[a], cent[b], S, genes)          # G6's own decomposition, as a check
        ins = np.array([dec["magnitudes"]["a"][t] ** 2 + dec["magnitudes"]["b"][t] ** 2 for t in S])
        outs = np.array([dec["magnitudes"]["c"][t] ** 2 for t in S])
        assert np.allclose(np.sum(disp[p]["in"] ** 2, axis=1), ins, rtol=1e-8)
        assert np.allclose(np.sum(disp[p]["out"] ** 2, axis=1), outs, rtol=1e-8)
    # ---------------- reliability (full space; in/out reported)
    rel = {p: {sp: [] for sp in ("full", "in", "out")} for p in pairs}
    for s in range(N_SPLITS):
        h1 = {sp: c[f"{sp}_A"][:, s, :] / c[f"{sp}_An"][:, s][:, None] for sp in SPECIES}
        h2 = {sp: (c[f"{sp}_total"] - c[f"{sp}_A"][:, s, :]) / (c[f"{sp}_n"] - c[f"{sp}_An"][:, s])[:, None] for sp in SPECIES}
        for p in pairs:
            a, b = p.split("-")
            d1, d2 = displacement(h1[a], h1[b]), displacement(h2[a], h2[b])
            for sp in ("full", "in", "out"):
                rel[p][sp].append(cos_rows(d1[sp], d2[sp]))
    rel_type = {p: {sp: np.median(np.array(rel[p][sp]), axis=0) for sp in rel[p]} for p in pairs}
    rel_pair = {p: {sp: float(np.median(rel_type[p][sp])) for sp in rel_type[p]} for p in pairs}
    # ---------------- test comparisons
    nonsingle = [i for i, t in enumerate(S) if t not in SINGLETONS]
    res = {"types": S, "n_types": n, "reliability_pair_median": rel_pair,
           "reliability_per_type": {p: {sp: dict(zip(S, map(float, v))) for sp, v in d.items()} for p, d in rel_type.items()},
           "comparisons": {}}
    for ci, (p1, p2) in enumerate(TEST):
        rec = {"pairs": [p1, p2], "spaces": {}}
        for sp in ("full", "in", "out"):
            X, Y = disp[p1][sp], disp[p2][sp]
            M = np.abs(cos_ij(X, Y))
            obs = np.diag(M).copy()
            q_mis, q_cls = np.full(n, np.nan), np.full(n, np.nan)
            for i in range(n):
                rng = np.random.default_rng([42, ci, i])
                others = [j for j in range(n) if j != i]
                jm = rng.choice(others, size=N_DRAW, replace=True)
                q_mis[i] = np.percentile(M[i, jm], 95)
                same = [j for j in others if cls[S[j]] == cls[S[i]]]
                if same:
                    jc = rng.choice(same, size=N_DRAW, replace=True)
                    q_cls[i] = np.percentile(M[i, jc], 95)
            ns = np.array(nonsingle)
            r1 = rel_type[p1]["full"] if sp == "full" else rel_type[p1][sp]
            r2 = rel_type[p2]["full"] if sp == "full" else rel_type[p2][sp]
            both = (r1 > 0) & (r2 > 0)
            rec["spaces"][sp] = {
                "abs_cos": dict(zip(S, map(float, obs))), "median_abs_cos": float(np.median(obs)),
                "null95_mismatched": dict(zip(S, map(float, q_mis))), "null95_class_matched": {S[i]: float(q_cls[i]) for i in ns},
                "share_exceeding_class_null_35": float(np.mean(obs[ns] > q_cls[ns])),
                "share_exceeding_mismatched_null_35": float(np.mean(obs[ns] > q_mis[ns])),
                "singletons_vs_mismatched": {S[i]: bool(obs[i] > q_mis[i]) for i in range(n) if S[i] in SINGLETONS},
                "disattenuated_median": float(np.median(obs) / np.sqrt(rel_pair[p1][sp] * rel_pair[p2][sp]))
                if rel_pair[p1][sp] > 0 and rel_pair[p2][sp] > 0 else None,
                "disattenuated_per_type": {S[i]: float(obs[i] / np.sqrt(r1[i] * r2[i])) for i in range(n) if both[i]}}
        rec["reliability"] = {p1: rel_pair[p1]["full"], p2: rel_pair[p2]["full"]}
        rec["counted"] = bool(rel_pair[p1]["full"] >= 0.5 and rel_pair[p2]["full"] >= 0.5)
        res["comparisons"][f"{p1} vs {p2}"] = rec
    # ---------------- verdict
    def verdict(sp):
        counted = [k for k, v in res["comparisons"].items() if v["counted"]]
        if len(counted) < 4:
            return "underpowered at current reliability", counted
        cls_pass = [k for k in counted if res["comparisons"][k]["spaces"][sp]["share_exceeding_class_null_35"] >= 0.80]
        mis_pass = [k for k in counted if res["comparisons"][k]["spaces"][sp]["share_exceeding_mismatched_null_35"] > 0.50]
        if len(cls_pass) >= 4:
            return "divergence directions are type-specific and lineage-independent", counted
        if len(mis_pass) >= 4:
            return "directions are class-specific, not type-specific", counted
        return "directions are not reproducible across lineages", counted
    res["verdict"] = {sp: dict(zip(("reading", "counted_comparisons"), verdict(sp))) for sp in ("full", "in", "out")}
    # ---------------- context: shared stem (signed and |cos|), shared arm
    ctx = {}
    for p1, p2, bm in STEM:
        X, Y = disp[p1]["full"], disp[p2]["full"]
        cs = cos_rows(X, Y)
        ctx[f"{p1} vs {p2}"] = {"brownian_expectation": bm, "median_signed_cos": float(np.median(cs)), "median_abs_cos": float(np.median(np.abs(cs))),
                                "signed_cos": dict(zip(S, map(float, cs)))}
    res["context_shared_stem"] = ctx
    apemon = [p for p in pairs if p.split("-")[0] in ("human", "chimp", "gorilla") and p.split("-")[1] in ("rhesus", "marmoset")]
    arm = {}
    for p1, p2 in itertools.combinations(apemon, 2):
        if set(p1.split("-")) & set(p2.split("-")):
            cs = cos_rows(disp[p1]["full"], disp[p2]["full"])
            arm[f"{p1} vs {p2}"] = {"median_signed_cos": float(np.median(cs)), "signed_cos": dict(zip(S, map(float, cs)))}
    res["context_shared_arm"] = arm
    # HMBA shared-arm context (50 G4 types, all nuclei, log1p CP10K)
    pb = np.load("data/redteam_gate2/hmba/pseudobulk_gate2.npz", allow_pickle=True)
    pbd, pbg, nG = [str(x) for x in pb["donors"]], [str(x) for x in pb["groups"]], int(pb["nG"])
    ht = json.load(open(G2 / "prep3_typesets.json"))["HMBA"]["G4"]["min50"]["types"]
    gi = np.array([pbg.index(t) for t in ht])
    hc = {}
    for spn in ("Human", "Macaque", "Marmoset"):
        s_, k_ = np.zeros((len(ht), pb["acc_converted"].shape[1])), np.zeros(len(ht))
        for di, dsp in enumerate(pb["donor_species"]):
            if str(dsp) == spn:
                s_ += pb["acc_converted"][di * nG + gi]
                k_ += pb["count"][di * nG + gi]
        hc[spn.lower()] = s_ / k_[:, None]
    hd = {p: displacement(hc[p.split("-")[0]], hc[p.split("-")[1]])["full"] for p in ("human-macaque", "human-marmoset", "macaque-marmoset")}
    res["context_hmba_shared_arm"] = {f"{a} vs {b}": float(np.median(cos_rows(hd[a], hd[b])))
                                      for a, b in itertools.combinations(hd, 2)}
    json.dump(res, open(HERE / "r7_direction.json", "w"), indent=1, default=float)
    print("reliability (full):", {p: round(v["full"], 3) for p, v in rel_pair.items()})
    for k, v in res["comparisons"].items():
        print(k, "counted" if v["counted"] else "NOT counted", {sp: (round(v["spaces"][sp]["median_abs_cos"], 3),
              round(v["spaces"][sp]["share_exceeding_class_null_35"], 3), round(v["spaces"][sp]["share_exceeding_mismatched_null_35"], 3))
              for sp in ("full", "in", "out")})
    print(json.dumps(res["verdict"], indent=1))
    print({k: (v["brownian_expectation"], round(v["median_signed_cos"], 3)) for k, v in ctx.items()})


if __name__ == "__main__":
    main()
