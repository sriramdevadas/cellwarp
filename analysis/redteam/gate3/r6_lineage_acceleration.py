"""Gate 3, R6: lineage-specific acceleration per type, replicated across outgroups (Jorstad).

Definitions are fixed in IMPLEMENTATION_NOTES.md (R6), after the adviser's rulings Q1-Q4. Gate 2's functions are
reused unmodified: 1b's divergences, C3's covariates (V3's specnorm of both species and the minimum count), V3's
rank_resid, 1b's rho_ci and G4's jorstad_species (for the donor sums of the donor-half sensitivity).

  D_i(X,O)       rank_resid of the metric between ape X and outgroup O (X is species A), covariates on the same
                 centroids and counts; pearson_dist is the rule's metric, spearman_dist is reported
  acc_X,i(O)     D_i(X,O) - mean over the other two apes Y of D_i(Y,O); its mean over types is identically 0
  split version  for s = 0..19 (A2's stratified halves from prep2_jorstad_cache.npz): every D(., rhesus) term uses
                 half 1 of all three apes, every D(., marmoset) term half 2; outgroups use all their nuclei
Statistics 1-4 and the rule reading follow IMPLEMENTATION_NOTES.md.

Output: r6_lineage_acceleration.json.

Usage (repo root):  python analysis/redteam/gate3/r6_lineage_acceleration.py
"""
import contextlib, importlib.util, io, json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
G2 = HERE.parent / "gate2"
APES, OUTS = ("human", "chimp", "gorilla"), ("rhesus", "marmoset")
METRICS = ("pearson_dist", "spearman_dist")
N_SPLITS, NBOOT, SEED = 20, 2000, 42


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()):
        s.loader.exec_module(m)
    return m


c3 = load("c3", G2 / "c3_distinctiveness_control.py")
g4 = load("g4", G2 / "g4_phylogenetic_validity.py")
v3, g1b = c3.v3, c3.g1b


def rho(a, b):
    return float(spearmanr(a, b).correlation)


def fisher(r, n):
    z, se = np.arctanh(r), 1.06 / np.sqrt(n - 3)
    return [float(np.tanh(z - 1.959963984540054 * se)), float(np.tanh(z + 1.959963984540054 * se))]


def D_pair(x, o, S, cen, cnt, genes):
    """(adjusted, raw) per-type divergence for ape x (species A) against outgroup o."""
    H = pd.DataFrame(np.vstack([cen[x][t] for t in S]), index=S, columns=genes)
    M = pd.DataFrame(np.vstack([cen[o][t] for t in S]), index=S, columns=genes)
    div = {m: np.asarray(v) for m, v in g1b.divergences(H, M).items()}
    X, _ = c3.covariates(f"{x}-{o}", S, cen, cnt, genes)
    return {m: v3.rank_resid(div[m], X) for m in METRICS}, {m: div[m] for m in METRICS}


def acc_from(Ds, o, m):
    """{ape: vector} for outgroup o and metric m, from Ds[(ape, o)][m]."""
    return {x: Ds[(x, o)][m] - 0.5 * sum(Ds[(y, o)][m] for y in APES if y != x) for x in APES}


def version(c, S, which, s=None, donor_sets=None, td=None):
    """cen, cnt dicts for all five species. which: full | half1 | half2 | donors."""
    cen, cnt = {}, {}
    for sp in APES + OUTS:
        tot, n = c[f"{sp}_total"], c[f"{sp}_n"]
        if sp in OUTS or which == "full":
            v, k = tot / n[:, None], n
        elif which in ("half1", "half2"):
            A, An = c[f"{sp}_A"][:, s, :], c[f"{sp}_An"][:, s]
            v, k = (A / An[:, None], An) if which == "half1" else ((tot - A) / (n - An)[:, None], n - An)
        else:
            don = donor_sets[sp]
            ssum = np.vstack([sum(td[sp]["td"][(t, d)] for d in don) for t in S])
            k = np.array([sum(td[sp]["tdn"][(t, d)] for d in don) for t in S], float)
            v = ssum / k[:, None]
        cen[sp] = {t: v[i] for i, t in enumerate(S)}
        cnt[sp] = {t: int(k[i]) for i, t in enumerate(S)}
    return cen, cnt


def main():
    c = np.load("data/redteam_gate3/jorstad_cache.npz", allow_pickle=True)
    S, genes = [str(x) for x in c["types"]], [str(x) for x in c["genes"]]
    n = len(S)
    det = {sp: c[f"{sp}_det"] for sp in APES}
    ddet = {x: det[x] - 0.5 * sum(det[y] for y in APES if y != x) for x in APES}
    res = {"types": S, "n_types": n, "delta_detection": {x: dict(zip(S, map(float, ddet[x]))) for x in APES}}
    # ---------------- full data
    cen, cnt = version(c, S, "full")
    Dfull, Rfull = {}, {}
    for x in APES:
        for o in OUTS:
            Dfull[(x, o)], Rfull[(x, o)] = D_pair(x, o, S, cen, cnt, genes)
    full = {m: {o: acc_from(Dfull, o, m) for o in OUTS} for m in METRICS}
    raw = {m: {o: acc_from(Rfull, o, m) for o in OUTS} for m in METRICS}
    # ---------------- split data
    split = {m: {x: {"rhesus": [], "marmoset": []} for x in APES} for m in METRICS}
    for s in range(N_SPLITS):
        c1, n1 = version(c, S, "half1", s)
        c2, n2 = version(c, S, "half2", s)
        Ds = {}
        for x in APES:
            Ds[(x, "rhesus")], _ = D_pair(x, "rhesus", S, c1, n1, genes)
            Ds[(x, "marmoset")], _ = D_pair(x, "marmoset", S, c2, n2, genes)
        for m in METRICS:
            ar, am = acc_from(Ds, "rhesus", m), acc_from(Ds, "marmoset", m)
            for x in APES:
                split[m][x]["rhesus"].append(ar[x])
                split[m][x]["marmoset"].append(am[x])
        print(f"  split {s} done", flush=True)
    # ---------------- donor halves (sensitivity)
    parts = json.load(open(G2 / "prep3_typesets.json"))["Jorstad"]["G4"]["min50"]["sensitivity_floor_partitions"]
    valid = {x: parts[x]["valid"] for x in APES}
    td = {x: g4.jorstad_species(x, S, "log1p_cp10k") for x in APES}
    nk = max(len(v) for v in valid.values())
    donor_rho = {m: {x: [] for x in APES} for m in METRICS}
    combos = []
    for k in range(nk):
        pick = {x: valid[x][k % len(valid[x])] for x in APES}
        combos.append({x: pick[x] for x in APES})
        c1, n1 = version(c, S, "donors", donor_sets={x: pick[x][0] for x in APES}, td=td)
        c2, n2 = version(c, S, "donors", donor_sets={x: pick[x][1] for x in APES}, td=td)
        Ds = {}
        for x in APES:
            Ds[(x, "rhesus")], _ = D_pair(x, "rhesus", S, c1, n1, genes)
            Ds[(x, "marmoset")], _ = D_pair(x, "marmoset", S, c2, n2, genes)
        for m in METRICS:
            ar, am = acc_from(Ds, "rhesus", m), acc_from(Ds, "marmoset", m)
            for x in APES:
                donor_rho[m][x].append(rho(ar[x], am[x]))
    # ---------------- statistics
    rng_boot = np.random.default_rng(SEED)
    boot_idx = [rng_boot.integers(0, n, n) for _ in range(NBOOT)]
    out = {}
    for m in METRICS:
        st = {"per_lineage": {}}
        for x in APES:
            rh, ma = np.array(split[m][x]["rhesus"]), np.array(split[m][x]["marmoset"])
            rhos = np.array([rho(rh[s], ma[s]) for s in range(N_SPLITS)])
            med = float(np.median(rhos))
            s_med = int(np.argmin(np.abs(rhos - med)))
            fr, fm = full[m]["rhesus"][x], full[m]["marmoset"][x]
            covs = np.array([np.cov(rh[s], ma[s], ddof=1)[0, 1] for s in range(N_SPLITS)])
            # detection
            acc_avg_split = (rh + ma) / 2
            rho_det_split = np.array([rho(acc_avg_split[s], ddet[x]) for s in range(N_SPLITS)])
            rawavg = (raw[m]["rhesus"][x] + raw[m]["marmoset"][x]) / 2
            fullavg = (fr + fm) / 2
            st["per_lineage"][x] = {
                "split_rho": rhos.tolist(), "split_median_rho": med, "split_p5": float(np.percentile(rhos, 5)),
                "median_split_index": s_med, "median_split_rho": float(rhos[s_med]),
                "median_split_ci_fisher": fisher(float(rhos[s_med]), n),
                "median_split_ci_bootstrap": g1b.rho_ci(rh[s_med], ma[s_med])["ci95_bootstrap"],
                "full_rho": rho(fr, fm), "full_ci_fisher": fisher(rho(fr, fm), n),
                "full_ci_bootstrap": g1b.rho_ci(fr, fm)["ci95_bootstrap"],
                "donor_half_rhos": donor_rho[m][x], "donor_half_median_rho": float(np.median(donor_rho[m][x])),
                "cov_split": covs.tolist(), "cov_median": float(np.median(covs)),
                "var_full": {"rhesus": float(np.var(fr, ddof=1)), "marmoset": float(np.var(fm, ddof=1)), "average": float(np.var(fullavg, ddof=1))},
                "rho_acc_detection": {"split_adjusted_median": float(np.median(rho_det_split)), "split_adjusted_all": rho_det_split.tolist(),
                                      "full_adjusted": rho(fullavg, ddet[x]), "full_unadjusted": rho(rawavg, ddet[x])},
                "offset_unadjusted": {}, "acc_full_adjusted": {o: dict(zip(S, map(float, full[m][o][x]))) for o in OUTS},
                "acc_full_unadjusted": {o: dict(zip(S, map(float, raw[m][o][x]))) for o in OUTS},
                "acc_split_median_avg": dict(zip(S, map(float, np.median(acc_avg_split, axis=0))))}
            for o in OUTS:
                v = raw[m][o][x]
                bm = [float(v[i].mean()) for i in boot_idx]
                A = np.column_stack([np.ones(n), ddet[x]])
                coef, *_ = np.linalg.lstsq(A, v, rcond=None)
                st["per_lineage"][x]["offset_unadjusted"][o] = {"mean": float(v.mean()), "ci_bootstrap": [float(np.percentile(bm, 2.5)), float(np.percentile(bm, 97.5))],
                                                                "ols_intercept_at_zero_delta_detection": float(coef[0]), "ols_slope_on_delta_detection": float(coef[1])}
            # sensitivity: rho after residualising acc on delta detection (split, median)
            rr = []
            for s in range(N_SPLITS):
                def resid(y):
                    A = np.column_stack([np.ones(n), ddet[x]])
                    b, *_ = np.linalg.lstsq(A, y, rcond=None)
                    return y - A @ b
                rr.append(rho(resid(rh[s]), resid(ma[s])))
            st["per_lineage"][x]["split_median_rho_after_detection_residualised"] = float(np.median(rr))
        # heterogeneity F (covariance-based) with bootstrap
        F = {}
        covmed = {x: st["per_lineage"][x]["cov_median"] for x in APES}
        for y in ("chimp", "gorilla"):
            if covmed["human"] <= 0 or covmed[y] <= 0:
                F[f"human/{y}"] = {"F": None, "note": "not detectable (a covariance <= 0)"}
                continue
            fb, excl = [], 0
            rh_h, ma_h = np.array(split[m]["human"]["rhesus"]), np.array(split[m]["human"]["marmoset"])
            rh_y, ma_y = np.array(split[m][y]["rhesus"]), np.array(split[m][y]["marmoset"])
            for idx in boot_idx:
                ch = np.median([np.cov(rh_h[s][idx], ma_h[s][idx], ddof=1)[0, 1] for s in range(N_SPLITS)])
                cy = np.median([np.cov(rh_y[s][idx], ma_y[s][idx], ddof=1)[0, 1] for s in range(N_SPLITS)])
                if ch > 0 and cy > 0:
                    fb.append(ch / cy)
                else:
                    excl += 1
            F[f"human/{y}"] = {"F": covmed["human"] / covmed[y], "ci_bootstrap": [float(np.percentile(fb, 2.5)), float(np.percentile(fb, 97.5))],
                               "fraction_resamples_excluded": excl / NBOOT}
        st["heterogeneity_F"] = F
        # named types (full-data adjusted acc averaged over outgroups)
        named = {}
        for x in APES:
            avg = (full[m]["rhesus"][x] + full[m]["marmoset"][x]) / 2
            order = np.argsort(-avg, kind="mergesort")
            named[x] = {"top_sixth": [S[i] for i in order[:n // 6]], "bottom_sixth": [S[i] for i in order[-(n // 6):]]}
        st["named"] = named
        out[m] = st
    # two-metric agreement for named types
    agree = {x: {"top": sorted(set(out["pearson_dist"]["named"][x]["top_sixth"]) & set(out["spearman_dist"]["named"][x]["top_sixth"])),
                 "bottom": sorted(set(out["pearson_dist"]["named"][x]["bottom_sixth"]) & set(out["spearman_dist"]["named"][x]["bottom_sixth"]))}
             for x in APES}
    # rule (pearson_dist)
    P = out["pearson_dist"]["per_lineage"]
    h = P["human"]
    rd = h["rho_acc_detection"]["split_adjusted_median"]
    general = all(P[y]["split_median_rho"] >= 0.6 and P[y]["split_p5"] > 0 for y in ("chimp", "gorilla"))
    Fs = out["pearson_dist"]["heterogeneity_F"]
    sim_het = all(Fs[k]["F"] is not None and Fs[k]["ci_bootstrap"][0] <= 1 <= Fs[k]["ci_bootstrap"][1] for k in Fs)
    if h["split_median_rho"] >= 0.6 and h["split_p5"] > 0:
        if abs(rd) >= 0.4:
            verdict = "reproducible but tracks detection; no biological claim"
        elif general and sim_het:
            verdict = "lineage-specific accelerations are general across apes, not human-specific"
        else:
            verdict = "type-specific human acceleration is reproducible"
    elif h["split_median_rho"] >= 0.4:
        verdict = "partial; replication needed on a second tissue"
    else:
        verdict = "lineage-specific acceleration per type is not resolvable at this n"
    res.update({"metrics": out, "named_two_metric_agreement": agree, "donor_half_combinations": combos,
                "rule_inputs": {"human_split_median_rho": h["split_median_rho"], "human_split_p5": h["split_p5"],
                                "rho_acc_human_delta_detection": rd, "chimp_gorilla_reproduce": general,
                                "similar_heterogeneity": sim_het},
                "verdict": verdict})
    json.dump(res, open(HERE / "r6_lineage_acceleration.json", "w"), indent=1, default=float)
    for m in METRICS:
        print(m, {x: (round(out[m]["per_lineage"][x]["split_median_rho"], 3), round(out[m]["per_lineage"][x]["split_p5"], 3),
                      round(out[m]["per_lineage"][x]["full_rho"], 3), round(out[m]["per_lineage"][x]["cov_median"], 3))
                  for x in APES}, out[m]["heterogeneity_F"])
    print(json.dumps(res["rule_inputs"], indent=1), "\nVERDICT:", verdict)


if __name__ == "__main__":
    main()
