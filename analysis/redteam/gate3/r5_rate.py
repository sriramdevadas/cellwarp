"""Gate 3, R5: is the per-type divergence-rate ordering biological? (Jorstad and HMBA; the retina set follows)

Definitions are fixed in IMPLEMENTATION_NOTES.md (R5). Gate 2's functions are reused unmodified: 1b's
divergences, C3's covariates (V3's specnorm of both species and the minimum nucleus count) and V3's rank_resid.

Datasets and pairs (species A the earlier in the listed order):
  jorstad  human, chimp, gorilla, rhesus, marmoset; 10 pairs; the 39 G4 types; full-data centroids and 10x
           counts from prep2_jorstad_cache.npz
  hmba     human, macaque, marmoset; 3 pairs; the 50 G4 types; centroids and all-nuclei counts as C3 builds them
Rate, per metric m (pearson_dist primary, spearman_dist secondary): per pair r = rank_resid(m, covariates),
q = rankdata(r)/n; rate = mean over the dataset's pairs. Fast and slow are the top and bottom floor(n/3) by rate;
a type is named only where both metrics put it in the same third.
R5a: Spearman rho between two pairs' residual vectors over every pair-of-pairs sharing no species (Jorstad 15),
     median; all shared-arm pairings reported as context (HMBA has only these).
R5b: classes from r5b_class_map.csv (excluded types dropped); class rate = mean type rate; MTG-BG rho over the
     shared classes with the exact permutation p (all orderings, two-sided); per tissue, mean non-neuronal minus
     mean neuronal type rate with 10,000 label permutations (seed 42, two-sided).
R5c: human-only predictors (i) class, (ii) specificity norm, (iii) breadth (genes with linear mean CP10K >= 1),
     (iv) abundance; (v) TF conservation, a cross-species quantity on TF genes predicting the rate recomputed on
     non-TF genes. OLS of rank(non-TF rate) on ranks of (ii)-(v) plus class; the all-gene rate as sensitivity.
     R5c uses the types the class map assigns (the covariate needs a class); marginal rho on all types is shown
     alongside.
Rules (PLAN.md, R5): read here for Jorstad and HMBA; R5a and the paper decision wait for the retina set.

Output: r5_rate.json.

Usage (repo root):  python analysis/redteam/gate3/r5_rate.py
"""
import contextlib, importlib.util, io, itertools, json, math
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import rankdata, spearmanr

HERE = Path(__file__).resolve().parent
G2 = HERE.parent / "gate2"
METRICS = ("pearson_dist", "spearman_dist")
SEED, NPERM = 42, 10_000


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()):
        s.loader.exec_module(m)
    return m


c3 = load("c3", G2 / "c3_distinctiveness_control.py")
v3, g1b = c3.v3, c3.g1b


def rho(a, b):
    return float(spearmanr(a, b).correlation)


def fisher(r, n):
    z, se = np.arctanh(r), 1.06 / np.sqrt(n - 3)
    return [float(np.tanh(z - 1.959963984540054 * se)), float(np.tanh(z + 1.959963984540054 * se))]


# ------------------------------------------------------------------------------------------ inputs
def jorstad_inputs():
    c = np.load("data/redteam_gate3/jorstad_cache.npz", allow_pickle=True)
    types, genes = [str(x) for x in c["types"]], [str(x) for x in c["genes"]]
    sp = ("human", "chimp", "gorilla", "rhesus", "marmoset")
    cen = {s: {t: (c[f"{s}_total"][i] / c[f"{s}_n"][i]) for i, t in enumerate(types)} for s in sp}
    cnt = {s: {t: int(c[f"{s}_n"][i]) for i, t in enumerate(types)} for s in sp}
    lin = {t: c["human_lin"][i] for i, t in enumerate(types)}
    return {"species": sp, "types": types, "genes": genes, "cen": cen, "cnt": cnt, "human_lin": lin,
            "human_all_nuclei": int(c["human_all_nuclei"])}


def hmba_inputs():
    cen, cnt, genes_id = c3.hmba_inputs()
    pb = np.load("data/redteam_gate2/hmba/pseudobulk_gate2.npz", allow_pickle=True)
    sym = [str(x) for x in pb["genes_sym"]]
    assert [str(x) for x in pb["genes_id"]] == genes_id
    types = json.load(open(G2 / "prep3_typesets.json"))["HMBA"]["G4"]["min50"]["types"]
    hp = np.load("data/redteam_gate3/hmba_pass.npz", allow_pickle=True)
    assert [str(x) for x in hp["groups"]] == [str(x) for x in pb["groups"]] and [str(x) for x in hp["donors"]] == [str(x) for x in pb["donors"]]
    nG, groups = int(hp["nG"]), [str(x) for x in hp["groups"]]
    hs, hc = np.zeros((nG, hp["lin"].shape[1])), np.zeros(nG)
    for di, dsp in enumerate(pb["donor_species"]):
        if str(dsp) == "Human":
            hs += hp["lin"][di * nG:(di + 1) * nG]
            hc += hp["count"][di * nG:(di + 1) * nG]
    lin = {g: hs[i] / hc[i] for i, g in enumerate(groups) if hc[i] > 0}
    human_all = int(sum(v for k, v in cnt["human"].items()))
    return {"species": ("human", "macaque", "marmoset"), "types": types, "genes": sym, "cen": cen, "cnt": cnt,
            "human_lin": lin, "human_all_nuclei": human_all}


# ------------------------------------------------------------------------------------------ rate
def restrict(cen, mask):
    return {s: {t: v[mask] for t, v in d.items()} for s, d in cen.items()}


def pair_resid(a, b, S, cen, cnt, genes):
    H = pd.DataFrame(np.vstack([cen[a][t] for t in S]), index=S, columns=genes)
    M = pd.DataFrame(np.vstack([cen[b][t] for t in S]), index=S, columns=genes)
    div = {m: np.asarray(v) for m, v in g1b.divergences(H, M).items()}
    X, cov = c3.covariates(f"{a}-{b}", S, cen, cnt, genes)
    return {m: v3.rank_resid(div[m], X) for m in METRICS}, {m: div[m] for m in METRICS}, cov


def rates(D, gene_mask=None):
    S, genes, cen = D["types"], D["genes"], D["cen"]
    if gene_mask is not None:
        cen, genes = restrict(cen, gene_mask), [g for g, k in zip(genes, gene_mask) if k]
    pairs = list(itertools.combinations(D["species"], 2))
    out = {"pairs": {}, "rate": {}}
    for a, b in pairs:
        r, raw, cov = pair_resid(a, b, S, cen, D["cnt"], genes)
        out["pairs"][f"{a}-{b}"] = {"residual": r, "metric": raw, "covariates": cov}
    n = len(S)
    for m in METRICS:
        q = np.mean([rankdata(out["pairs"][p]["residual"][m]) / n for p in out["pairs"]], axis=0)
        out["rate"][m] = q
    return out


def thirds(rate, S):
    n, k = len(S), len(S) // 3
    order = np.argsort(-rate, kind="mergesort")
    return set(S[i] for i in order[:k]), set(S[i] for i in order[-k:])


# ------------------------------------------------------------------------------------------ R5a
def r5a(R, S):
    names = list(R["pairs"])
    res = {"no_shared_arm": [], "shared_arm": []}
    for p, q in itertools.combinations(names, 2):
        shared = set(p.split("-")) & set(q.split("-"))
        rec = {"pairs": [p, q], **{m: rho(R["pairs"][p]["residual"][m], R["pairs"][q]["residual"][m]) for m in METRICS}}
        rec["fisher_ci"] = {m: fisher(rec[m], len(S)) for m in METRICS}
        (res["shared_arm"] if shared else res["no_shared_arm"]).append(rec)
    for k in ("no_shared_arm", "shared_arm"):
        res[f"median_{k}"] = {m: (float(np.median([x[m] for x in res[k]])) if res[k] else None) for m in METRICS}
        res[f"n_{k}"] = len(res[k])
    return res


def r5a_reading(v):
    if v is None:
        return "no pairing without a shared arm"
    return ("reproducible (>= 0.7)" if v >= 0.7 else "not reproducible (< 0.5)" if v < 0.5 else "partial (0.5-0.7)")


# ------------------------------------------------------------------------------------------ R5b
def class_rates(rate, S, cmap):
    df = pd.DataFrame({"type": S, "rate": rate, "class": [cmap.get(t, "excluded") for t in S]})
    df = df[df["class"] != "excluded"]
    return df, df.groupby("class")["rate"].mean().to_dict()


def exact_perm_p(x, y):
    obs = rho(x, y)
    perms = [rho(x, list(p)) for p in itertools.permutations(y)]
    return obs, float(np.mean([abs(v) >= abs(obs) - 1e-12 for v in perms])), len(perms)


def contrast(df, non_neuronal):
    lab = df["class"].isin(non_neuronal).values
    r = df["rate"].values
    obs = float(r[lab].mean() - r[~lab].mean())
    rng = np.random.default_rng(SEED)
    null = np.array([(lambda l: r[l].mean() - r[~l].mean())(rng.permutation(lab)) for _ in range(NPERM)])
    return {"non_neuronal_minus_neuronal": obs, "p_two_sided": float((np.abs(null) >= abs(obs) - 1e-12).mean()),
            "n_non_neuronal": int(lab.sum()), "n_neuronal": int((~lab).sum())}


# ------------------------------------------------------------------------------------------ R5c
def zmat(C):
    X = C.values
    sd = X.std(0)
    return X, sd


def tf_conservation(D, tf_mask):
    S, genes, cen = D["types"], D["genes"], D["cen"]
    per_pair = []
    for a, b in itertools.combinations(D["species"], 2):
        A = np.vstack([cen[a][t] for t in S])[:, tf_mask]
        B = np.vstack([cen[b][t] for t in S])[:, tf_mask]
        keep = (A.std(0) > 0) & (B.std(0) > 0)
        ZA = (A[:, keep] - A[:, keep].mean(0)) / A[:, keep].std(0)
        ZB = (B[:, keep] - B[:, keep].mean(0)) / B[:, keep].std(0)
        per_pair.append([float(np.corrcoef(ZA[i], ZB[i])[0, 1]) for i in range(len(S))])
    return np.mean(per_pair, axis=0), int(tf_mask.sum())


def predictors(D, cmap, nonneuronal, tf_mask):
    S = D["types"]
    H = pd.DataFrame(np.vstack([D["cen"]["human"][t] for t in S]), index=S, columns=D["genes"])
    spec, _ = v3.specnorm(H)
    breadth = np.array([int((D["human_lin"][t] >= 1.0).sum()) for t in S])
    abundance = np.array([D["cnt"]["human"][t] / D["human_all_nuclei"] for t in S])
    tfc, n_tf = tf_conservation(D, tf_mask)
    cls = np.array([1.0 if cmap.get(t) in nonneuronal else 0.0 if cmap.get(t, "excluded") != "excluded" else np.nan for t in S])
    return {"class_nonneuronal": cls, "specnorm": spec.values, "breadth": breadth.astype(float), "abundance": abundance,
            "tf_conservation": tfc}, n_tf


def r5c(D, rate_all, rate_nontf, cmap, nonneuronal, tf_mask):
    P, n_tf = predictors(D, cmap, nonneuronal, tf_mask)
    S = np.array(D["types"])
    keep = ~np.isnan(P["class_nonneuronal"])
    out = {"n_tf_genes": n_tf, "n_types_all": int(len(S)), "n_types_mapped": int(keep.sum()), "marginal": {}, "regression": {},
           "predictors": {k: dict(zip(S, map(float, v))) for k, v in P.items()}}
    for m in METRICS:
        y_all, y_non = rate_all[m], rate_nontf[m]
        marg = {}
        for k in ("class_nonneuronal", "specnorm", "breadth", "abundance"):
            marg[k] = {"rho_mapped": rho(P[k][keep], y_all[keep]),
                       "rho_all_types": (rho(P[k], y_all) if k != "class_nonneuronal" else None)}
        marg["tf_conservation"] = {"rho_mapped": rho(P["tf_conservation"][keep], y_non[keep]),
                                   "rho_all_types": rho(P["tf_conservation"], y_non), "outcome": "non-TF rate"}
        out["marginal"][m] = marg
        reg = {}
        for outcome, y in (("non_tf_rate", y_non), ("all_gene_rate_sensitivity", y_all)):
            Xd = pd.DataFrame({k: rankdata(P[k][keep]) for k in ("specnorm", "breadth", "abundance", "tf_conservation")})
            Xd["class_nonneuronal"] = P["class_nonneuronal"][keep]
            fit = sm.OLS(rankdata(y[keep]), sm.add_constant(Xd)).fit()
            reg[outcome] = {k: {"coef": float(fit.params[k]), "p": float(fit.pvalues[k])} for k in Xd.columns}
            reg[outcome]["r2"] = float(fit.rsquared)
        out["regression"][m] = reg
    return out


# ------------------------------------------------------------------------------------------ main
def main():
    cm = pd.read_csv(HERE / "r5b_class_map.csv")
    cmj = dict(zip(cm.loc[cm.dataset == "jorstad", "type"], cm.loc[cm.dataset == "jorstad", "class"]))
    cmh = dict(zip(cm.loc[cm.dataset == "hmba", "type"], cm.loc[cm.dataset == "hmba", "class"]))
    cmeta = json.load(open(HERE / "r5b_class_map.json"))
    nonneuronal = set(cmeta["non_neuronal"])
    tfj = json.load(open(HERE / "r5c_tf_genes_by_dataset.json"))["datasets"]
    res = {"datasets": {}}
    for name, D, cmap, tfl in (("jorstad", jorstad_inputs(), cmj, set(tfj["jorstad"]["tf_genes"])),
                               ("hmba", hmba_inputs(), cmh, set(tfj["hmba"]["tf_genes"]))):
        S = D["types"]
        tf_mask = np.array([g in tfl for g in D["genes"]])
        R = rates(D)
        Rn = rates(D, gene_mask=~tf_mask)
        rec = {"n_types": len(S), "types": S, "pairs": list(R["pairs"]), "rate": {m: dict(zip(S, map(float, R["rate"][m]))) for m in METRICS},
               "rate_non_tf": {m: dict(zip(S, map(float, Rn["rate"][m]))) for m in METRICS},
               "per_pair": {p: {"residual": {m: dict(zip(S, map(float, v["residual"][m]))) for m in METRICS},
                                "metric": {m: dict(zip(S, map(float, v["metric"][m]))) for m in METRICS},
                                "covariates": v["covariates"]} for p, v in R["pairs"].items()}}
        th = {m: thirds(R["rate"][m], S) for m in METRICS}
        rec["fast_slow"] = {"per_metric": {m: {"top_third": sorted(th[m][0]), "bottom_third": sorted(th[m][1])} for m in METRICS},
                            "fast_two_metric": sorted(th["pearson_dist"][0] & th["spearman_dist"][0]),
                            "slow_two_metric": sorted(th["pearson_dist"][1] & th["spearman_dist"][1]),
                            "third_size": len(S) // 3}
        rec["r5a"] = r5a(R, S)
        rec["r5a"]["reading_pearson_dist"] = r5a_reading(rec["r5a"]["median_no_shared_arm"]["pearson_dist"])
        rec["r5b"] = {}
        for m in METRICS:
            df, cr = class_rates(R["rate"][m], S, cmap)
            rec["r5b"][m] = {"class_rate": cr, "n_types_per_class": df["class"].value_counts().to_dict(),
                             "contrast": contrast(df, nonneuronal)}
        rec["r5c"] = r5c(D, R["rate"], Rn["rate"], cmap, nonneuronal, tf_mask)
        res["datasets"][name] = rec
        print(f"{name}: R5a median no-shared {rec['r5a']['median_no_shared_arm']}  shared {rec['r5a']['median_shared_arm']}", flush=True)
    # R5b across tissues (MTG = jorstad, BG = hmba)
    res["r5b_tissue_pairs"] = {}
    for m in METRICS:
        a, b = res["datasets"]["jorstad"]["r5b"][m]["class_rate"], res["datasets"]["hmba"]["r5b"][m]["class_rate"]
        shared = sorted(set(a) & set(b))
        obs, p, nperm = exact_perm_p([a[c] for c in shared], [b[c] for c in shared])
        res["r5b_tissue_pairs"][m] = {"MTG-BG": {"classes": shared, "rho": obs, "exact_permutation_p": p, "n_permutations": nperm}}
    # readings (rules; R5a and the paper decision wait for the retina set)
    j, h = res["datasets"]["jorstad"], res["datasets"]["hmba"]
    tb = res["r5b_tissue_pairs"]["pearson_dist"]["MTG-BG"]
    cj, ch = j["r5b"]["pearson_dist"]["contrast"], h["r5b"]["pearson_dist"]["contrast"]
    preds = ("class_nonneuronal", "specnorm", "breadth", "abundance", "tf_conservation")
    r5c_read = {}
    for k in preds:
        rs = [res["datasets"][d]["r5c"]["marginal"]["pearson_dist"][k]["rho_mapped"] for d in ("jorstad", "hmba")]
        same = all(np.sign(x) == np.sign(rs[0]) for x in rs)
        big = all(abs(x) >= 0.5 for x in rs)
        if k == "class_nonneuronal":
            surv = None
        else:
            surv = all((np.sign(res["datasets"][d]["r5c"]["regression"]["pearson_dist"]["non_tf_rate"][k]["coef"])
                        == np.sign(res["datasets"][d]["r5c"]["marginal"]["pearson_dist"][k]["rho_mapped"]))
                       and res["datasets"][d]["r5c"]["regression"]["pearson_dist"]["non_tf_rate"][k]["p"] < 0.05
                       for d in ("jorstad", "hmba"))
        r5c_read[k] = {"rho": dict(zip(("jorstad", "hmba"), rs)), "abs_ge_0.5_all": big, "same_sign": same,
                       "survives_class": surv, "identified": bool(big and same and surv)}
    res["readings_jorstad_hmba"] = {
        "r5a_jorstad": j["r5a"]["reading_pearson_dist"] + " (the rule also needs the R1 dataset)",
        "r5b_ordering": ("conserved (rho >= 0.7)" if tb["rho"] >= 0.7 else "not conserved (rho < 0.7)") + " between MTG and BG",
        "r5b_contrast": {"jorstad": cj, "hmba": ch,
                         "same_direction": bool(np.sign(cj["non_neuronal_minus_neuronal"]) == np.sign(ch["non_neuronal_minus_neuronal"])),
                         "p_below_0.05_both": bool(cj["p_two_sided"] < 0.05 and ch["p_two_sided"] < 0.05)},
        "r5c": r5c_read, "r5c_predictor_identified": [k for k, v in r5c_read.items() if v["identified"]]}
    json.dump(res, open(HERE / "r5_rate.json", "w"), indent=1, default=float)
    print(json.dumps(res["readings_jorstad_hmba"], indent=1, default=float)[:4000])
    print(json.dumps(res["r5b_tissue_pairs"], indent=1))


if __name__ == "__main__":
    main()
