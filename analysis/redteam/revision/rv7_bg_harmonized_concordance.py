"""Brief 4, RV7: harmonized-design concordances for the basal-ganglia arms, on the recovered counts.

PLAN.md (brief 4 block, commit 11b1ca7): recompute Gate 2's G2 and C3 for the designs that use the basal-ganglia
atlas, with centroids built from the RV5 log1p CP10K mirror; everything else as registered; Gate 2 values and new
values side by side, per measure, unadjusted and adjusted. Before that, establish by content what transform the
cortex series (Jorstad) values are in. If they are not log1p CP10K of counts they are not recomputed: reported.

Nothing is re-implemented. The Gate 2 scripts are imported and their functions are called:
  g2_cross_arm_concordance.py   comparison(), design_summary(), classify()   (per-type measures, concordances, rule)
  c3_distinctiveness_control.py adjust()                                     (rank residualization, adjusted concordance)
Only the reading of the per-(donor, group) sums is parameterised here (the two Gate 2 scripts hard-code the path
of pseudobulk_gate2.npz), in hmba_inputs(), which repeats their eleven lines.

Steps:
  1. cortex   data/redteam_gate2/jorstad/<species>.h5ad, every 10x nucleus: row sums of expm1(X); whether every
              value is an integer count once multiplied back (expm1(x) * n_counts_common / 1e4); whether the
              recovered counts sum to n_counts_common. These are the checks of LOOKUPS_brief3.md L3(b).
  2. check    an addition, no rule: Gate 2's own basal-ganglia G2 and C3 values, recomputed here from
              pseudobulk_gate2.npz through the same calls, must equal the Gate 2 JSONs.
  3. new      the same calls on data/revision/rv5/pseudobulk_counts_log1p.npz (sums of the RV5 mirror's values).
  4. rules    G2's and C3's rules as registered, with the Gate 2 cortex values and the new basal-ganglia values.

Output: rv7_bg_harmonized_concordance.json (per-type vectors, residuals and covariates retained).
Usage (repo root):  .venv/bin/python analysis/redteam/revision/rv7_bg_harmonized_concordance.py
"""
import contextlib, importlib.util, io, json, os, resource, sys, time
from pathlib import Path

sys.dont_write_bytecode = True
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
import h5py
import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
G2DIR = REPO / "analysis/redteam/gate2"
OUTJ = HERE / "rv7_bg_harmonized_concordance.json"
OLD_PB = REPO / "data/redteam_gate2/hmba/pseudobulk_gate2.npz"
NEW_PB = REPO / "data/revision/rv5/pseudobulk_counts_log1p.npz"
RV5J = HERE / "rv5_bg_counts_recovery.json"
JORSTAD = REPO / "data/redteam_gate2/jorstad"
SPECIES = ("human", "chimp", "gorilla", "rhesus", "marmoset")
PAIRS = ["human-macaque", "human-marmoset", "macaque-marmoset"]
TOL = 1e-3


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()):
        s.loader.exec_module(m)
    return m


sys.path.insert(0, str(REPO / "src"))
g2 = load("g2_cross_arm_concordance", G2DIR / "g2_cross_arm_concordance.py")
c3 = load("c3_distinctiveness_control", G2DIR / "c3_distinctiveness_control.py")
METRICS = g2.METRICS
G2J = json.load(open(G2DIR / "g2_cross_arm_concordance.json"))
C3J = json.load(open(G2DIR / "c3_distinctiveness_control.json"))


# ------------------------------------------------------------------------------------------------ 1. cortex
def cortex_check():
    out = {}
    for s in SPECIES:
        t0 = time.time()
        with h5py.File(JORSTAD / f"{s}.h5ad", "r") as f:
            ip = f["X/indptr"][:].astype(np.int64)
            n = len(ip) - 1
            N = f["obs/n_counts_common"][:].astype(np.float64)
            rec = {"file": f"data/redteam_gate2/jorstad/{s}.h5ad", "nuclei": int(n), "genes": int(f["X"].attrs["shape"][1]), "stored_values": int(ip[-1]),
                   "X_dtype": str(f["X/data"].dtype), "layers": list(f["layers"].keys()), "has_raw": "raw" in f,
                   "uns_log1p": "log1p" in f["uns"], "stored_zeros": 0}
            rs_lo, rs_hi, mabs, mrel, n_int, n_min1, n_sum, empty, n_nonint_N = np.inf, -np.inf, 0.0, 0.0, 0, 0, 0, 0, int((N != np.rint(N)).sum())
            kmax = 0.0
            for a in range(0, n, 20_000):
                b = min(a + 20_000, n)
                lo, hi = int(ip[a]), int(ip[b])
                x = f["X/data"][lo:hi].astype(np.float64)
                ptr = ip[a:b + 1] - lo
                lens = np.diff(ptr)
                nz = lens > 0
                empty += int((~nz).sum())
                if not nz.any():
                    continue
                starts, ln, Nr = ptr[:-1][nz], lens[nz], N[a:b][nz]
                rec["stored_zeros"] += int((x == 0).sum())
                u = np.expm1(x)                               # CP10K if X is log1p CP10K
                rs = np.add.reduceat(u, starts)
                rs_lo, rs_hi = min(rs_lo, float(rs.min())), max(rs_hi, float(rs.max()))
                k = u * np.repeat(Nr, ln) / 1e4               # the count, if X = ln(1 + 1e4 * count / n_counts_common)
                kk = np.rint(k)
                ad = np.abs(k - kk)
                rd = ad / np.maximum(kk, 1.0)
                mabs, mrel = max(mabs, float(ad.max())), max(mrel, float(rd.max()))
                row_rel, row_min = np.maximum.reduceat(rd, starts), np.minimum.reduceat(kk, starts)
                n_int += int(((row_rel <= TOL) & (row_min >= 1)).sum())
                n_min1 += int((row_min == 1).sum())
                n_sum += int((np.abs(np.add.reduceat(kk, starts) - Nr) < 0.5).sum())
                kmax = max(kmax, float(kk.max()))
            nn = n - empty
            rec.update({"nuclei_without_stored_values": empty, "expm1_row_sum_range": [rs_lo, rs_hi],
                        "nuclei_where_every_value_is_an_integer_count": n_int, "fraction": n_int / nn,
                        "max_relative_deviation_from_an_integer": mrel, "max_absolute_deviation_from_an_integer": mabs,
                        "nuclei_whose_recovered_counts_sum_to_n_counts_common": n_sum, "nuclei_whose_smallest_count_is_1": n_min1,
                        "n_counts_common_non_integer": n_nonint_N, "largest_count": kmax,
                        "is_log1p_cp10k_of_counts": bool(n_int == nn and n_sum == nn and abs(rs_lo - 1e4) < 0.05 and abs(rs_hi - 1e4) < 0.05),
                        "seconds": round(time.time() - t0, 1)})
        out[s] = rec
        print(s, json.dumps({k: v for k, v in rec.items() if k not in ("file",)}), flush=True)
    return out


# ------------------------------------------------------------------------------------------------ 2, 3. G2 and C3
def hmba_inputs(path, key):
    """Per species: centroid and nucleus count per group, from per-(donor, group) sums (as g2.hmba_centroids / c3.hmba_inputs)."""
    pb = np.load(path, allow_pickle=True)
    pbg, nG = [str(x) for x in pb["groups"]], int(pb["nG"])
    acc, count = pb[key], pb["count"]
    cen, cnt = {}, {}
    for sp in ("Human", "Macaque", "Marmoset"):
        s, c = np.zeros((len(pbg), acc.shape[1])), np.zeros(len(pbg))
        for di, dsp in enumerate(pb["donor_species"]):
            if dsp == sp:
                s += acc[di * nG:(di + 1) * nG]
                c += count[di * nG:(di + 1) * nG]
        cen[sp.lower()] = {g: s[i] / c[i] for i, g in enumerate(pbg) if c[i] > 0}
        cnt[sp.lower()] = {g: int(c[i]) for i, g in enumerate(pbg) if c[i] > 0}
    return cen, cnt, [str(x) for x in pb["genes_id"]]


def design(path, key):
    cen, cnt, genes = hmba_inputs(path, key)
    S = g2.TS["HMBA"]["G2"]["common_set"]
    comps = [g2.comparison(cen, genes, p1, p2, S) for p1, p2 in ((PAIRS[0], PAIRS[1]), (PAIRS[0], PAIRS[2]), (PAIRS[1], PAIRS[2]))]
    for c, arm in zip(comps, ("human", "macaque", "marmoset")):
        c["shared_arm"] = arm
    adj = [c3.adjust(c, cen, cnt, genes) for c in comps]
    med_g2 = g2.design_summary(comps)
    med_c3 = {mm: {"unadjusted": float(np.median([c["metrics"][mm]["unadjusted"] for c in adj])),
                   "adjusted": float(np.median([c["metrics"][mm]["adjusted"] for c in adj]))} for mm in METRICS}
    return {"n_types": len(S), "g2_comparisons": comps, "g2_median_over_pairings": med_g2, "c3_comparisons": adj, "c3_median_over_pairings": med_c3,
            "nuclei_per_species": {sp: int(sum(v.values())) for sp, v in cnt.items()}}


def leaves(x, prefix=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, f"{prefix}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f"{prefix}[{i}]")
    else:
        yield prefix, x


def max_diff(mine, theirs):
    a, b = dict(leaves(mine)), dict(leaves(theirs))
    num = [k for k in b if isinstance(b[k], (int, float)) and not isinstance(b[k], bool)]
    d = [abs(float(a[k]) - float(b[k])) for k in num if k in a]
    return {"n_numeric": len(d), "max_abs_diff": max(d) if d else None, "missing_keys": sorted(set(b) - set(a))[:10],
            "non_numeric_mismatches": [k for k in b if k not in num and k in a and a[k] != b[k]][:10]}


def c3_rule(hm):
    rule = {}
    for mm in METRICS:
        rt = C3J["designs"]["rhesus_trio"]["median_over_pairings"][mm]
        beyond = rt["adjusted"] >= 0.7 and hm[mm]["adjusted"] >= 0.7
        drops = {d: v["unadjusted"] - v["adjusted"] for d, v in (("rhesus_trio", rt), ("hmba", hm[mm]))}
        substantial = [d for d, v in drops.items() if v > 0.3]
        reading = ("reproducible beyond distinctiveness" if beyond else
                   f"reproducibility is substantially distinctiveness (in {', '.join(substantial)})" if substantial else "neither branch")
        rule[mm] = {"adjusted_rhesus_trio": rt["adjusted"], "adjusted_hmba": hm[mm]["adjusted"], "drop": drops, "reading": reading}
    return rule


def main():
    t0 = time.time()
    rv5 = json.load(open(RV5J))
    if not (rv5["gate_summary"].get("amended_gate") and rv5["gate_summary"]["amended_gate"]["passes"]):
        raise SystemExit("RV5's gate (PLAN.md as amended, amendment 1) has not passed: RV7 does not run")
    out = {"test": "RV7: harmonized-design concordances for the basal-ganglia arms, on the recovered counts",
           "plan": "analysis/redteam/revision/PLAN.md, brief 4 block (commit 11b1ca7)", "script": "analysis/redteam/revision/rv7_bg_harmonized_concordance.py",
           "rv5_gate": rv5["gate_summary"], "inputs": {"gate2_sums": "data/redteam_gate2/hmba/pseudobulk_gate2.npz [acc_converted]",
                                                       "new_sums": "data/revision/rv5/pseudobulk_counts_log1p.npz [acc_log1p_cp10k]",
                                                       "new_sums_sha256": rv5["mirror"]["pseudobulk_sums"]["sha256"]}}
    out["cortex_transform"] = cortex_check()
    out["cortex_is_log1p_cp10k_of_counts"] = bool(all(v["is_log1p_cp10k_of_counts"] for v in out["cortex_transform"].values()))
    # 2. this script's code path against Gate 2's own values
    old = design(OLD_PB, "acc_converted")
    g2_old, c3_old = G2J["designs"]["hmba"], C3J["designs"]["hmba"]
    out["reproduces_gate2"] = {"g2": max_diff({"comparisons": old["g2_comparisons"], "median_over_pairings": old["g2_median_over_pairings"]},
                                              {"comparisons": g2_old["comparisons"], "median_over_pairings": g2_old["median_over_pairings"]}),
                               "c3": max_diff({"comparisons": old["c3_comparisons"], "median_over_pairings": old["c3_median_over_pairings"]},
                                              {"comparisons": c3_old["comparisons"], "median_over_pairings": c3_old["median_over_pairings"]})}
    ok = all(v["max_abs_diff"] is not None and v["max_abs_diff"] <= 1e-9 and not v["missing_keys"] and not v["non_numeric_mismatches"] for v in out["reproduces_gate2"].values())
    out["reproduces_gate2"]["passed"] = bool(ok)
    print("reproduces Gate 2:", json.dumps(out["reproduces_gate2"]), flush=True)
    if not ok:
        json.dump(out, open(OUTJ, "w"), indent=1, default=float)
        raise SystemExit("this script's path does not reproduce Gate 2's basal-ganglia G2/C3 values: stop")
    # 3. the recovered counts
    new = design(NEW_PB, "acc_log1p_cp10k")
    out["gate2"] = {"g2_median_over_pairings": g2_old["median_over_pairings"], "c3_median_over_pairings": c3_old["median_over_pairings"],
                    "g2_comparisons": [{"pairs": c["pairs"], "shared_arm": c.get("shared_arm"), "pca_k": c["pca_k"], "concordance": c["concordance"]} for c in g2_old["comparisons"]],
                    "c3_comparisons": [{"pairs": c["pairs"], "metrics": {mm: {k: v for k, v in c["metrics"][mm].items() if k != "residuals"} for mm in METRICS}} for c in c3_old["comparisons"]],
                    "g2_rule": G2J["rule"], "c3_rule": C3J["rule"]}
    out["recovered_counts"] = new
    # 4. the rules as registered: the cortex (Jorstad) half is Gate 2's, the basal-ganglia half is new
    rt, mt = G2J["designs"]["rhesus_trio"]["median_over_pairings"], G2J["designs"]["marmoset_trio"]["median_over_pairings"]
    out["g2_rule"] = {"verdict_design": "rhesus trio (Gate 2 values) and HMBA (recovered counts)", "reading": g2.classify(rt, new["g2_median_over_pairings"]),
                      "marmoset_trio_with_hmba": g2.classify(mt, new["g2_median_over_pairings"]),
                      "inputs": {"rhesus_trio": rt, "hmba": new["g2_median_over_pairings"]}}
    out["c3_rule"] = c3_rule(new["c3_median_over_pairings"])
    out["side_by_side_design_medians"] = {mm: {"gate2_unadjusted": c3_old["median_over_pairings"][mm]["unadjusted"], "new_unadjusted": new["c3_median_over_pairings"][mm]["unadjusted"],
                                               "gate2_adjusted": c3_old["median_over_pairings"][mm]["adjusted"], "new_adjusted": new["c3_median_over_pairings"][mm]["adjusted"],
                                               "gate2_c3_reading": C3J["rule"][mm]["reading"], "new_c3_reading": out["c3_rule"][mm]["reading"]} for mm in METRICS}
    out["seconds"] = round(time.time() - t0, 1)
    out["peak_rss_gib"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (2**30 if sys.platform == "darwin" else 2**20), 2)
    json.dump(out, open(OUTJ, "w"), indent=1, default=float)
    print("\n| measure | Gate 2 unadjusted | new unadjusted | Gate 2 adjusted | new adjusted | C3 reading, Gate 2 | C3 reading, new |\n|---|---|---|---|---|---|---|")
    for mm, v in out["side_by_side_design_medians"].items():
        print(f"| {mm} | {v['gate2_unadjusted']:.3f} | {v['new_unadjusted']:.3f} | {v['gate2_adjusted']:.3f} | {v['new_adjusted']:.3f} | {v['gate2_c3_reading']} | {v['new_c3_reading']} |")
    print("\nper pairing (rho unadjusted, Gate 2 -> new; adjusted, Gate 2 -> new):")
    for co, cn, ao, an in zip(g2_old["comparisons"], new["g2_comparisons"], c3_old["comparisons"], new["c3_comparisons"]):
        print(" ", cn["pairs"], "shared arm", cn["shared_arm"], "| PCA k", co["pca_k"], "->", cn["pca_k"])
        for mm in METRICS:
            f_, b_ = cn["concordance"][mm]["ci95_fisher"], cn["concordance"][mm]["ci95_bootstrap"]
            print(f"    {mm:26s} {co['concordance'][mm]['rho']:.3f} -> {cn['concordance'][mm]['rho']:.3f} [Fisher {f_[0]:.3f}, {f_[1]:.3f}; bootstrap {b_[0]:.3f}, {b_[1]:.3f}]"
                  f" | adjusted {ao['metrics'][mm]['adjusted']:.3f} -> {an['metrics'][mm]['adjusted']:.3f}")
    print("\nG2 rule:", json.dumps(out["g2_rule"]["reading"]), "| Gate 2:", json.dumps(G2J["rule"]["reading"]))
    print("cortex is log1p CP10K of counts:", out["cortex_is_log1p_cp10k_of_counts"])


if __name__ == "__main__":
    main()
