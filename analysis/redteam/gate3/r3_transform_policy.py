"""Gate 3, R3: every basal-ganglia number the paper quotes, recomputed in log1p CP10K by the deposit's own scripts.

Fixed in IMPLEMENTATION_NOTES.md (R3) before any number was recomputed. The deposit
(~/cellwarp_plans/cellwarp-basal-ganglia, commit bf562d2) is never written to.

Mirrors. Byte-identical copies of the deposit's analysis/bg/*.py (SHA-256 checked) are placed in two trees
under data/redteam_gate3/r3/. The scripts resolve every path relative to their own location, so their
inputs and outputs are the mirror's:
  mirror_log2    analysis/hmba_data/{aligned_log2_20250630.h5ad, pseudobulk_recon.npz, pseudobulk.npz} are
                 symlinks to the deposit's files (the gate).
  mirror_log1p   the same names hold log1p CP10K: the h5ad is a converted copy (X.data =
                 ln(1 + (2^x - 1)/100) value by value, same CSR indices and indptr, same obs and var; LZF
                 compression), and both pseudobulk files hold pseudobulk_gate2.npz's converted sums in the
                 deposit's schema.
  Both           analysis/hmba_meta -> the deposit's (read only); analysis/results/primary_human_macaque_ranking.csv,
                 analysis/bg/results/gene_lengths.csv and l2resid_results_Human_Mouse.json copied.
Stages (run in order; each is resumable):
  mirror    build both trees
  convert   write the converted h5ad
  gate      mirror_log2: layer2_covariance.py + layer2_analyze.py for Human Macaque; the results JSON must
            equal the deposit's to |d| <= 1e-6 and the CPC1 driver tables must be identical
  run       mirror_log1p: the deposit's full sequence (README and run logs), each step logged
  collect   the quoted numbers, deposit (log2) against mirror (log1p) -> r3_transform_policy.json

Usage (repo root):  python analysis/redteam/gate3/r3_transform_policy.py <stage>
"""
import hashlib, io, json, os, shutil, subprocess, sys, time
from pathlib import Path

import h5py
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DEP = Path.home() / "cellwarp_plans/cellwarp-basal-ganglia"
ROOT = Path("data/redteam_gate3/r3").resolve()
M2, M1 = ROOT / "mirror_log2", ROOT / "mirror_log1p"
LOGS = ROOT / "logs"
PY = os.path.abspath(".venv/bin/python")   # not resolve(): the venv interpreter is a symlink
H5 = "analysis/hmba_data/aligned_log2_20250630.h5ad"
LN2 = np.log(2.0)
MULATTA = "Q19.26.010,QM21.26.001,QM21.26.003,QM23.50.001,QM23.50.002,QM23.50.003"   # results_mulatta/l2_restricted.log
PAIRS = [("Human", "Macaque"), ("Human", "Marmoset"), ("Macaque", "Marmoset")]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while b := f.read(1 << 24):
            h.update(b)
    return h.hexdigest()


def stats_name(a, b, suffix=""):
    base = "layer2_stats" if (a, b) == ("Human", "Macaque") and not suffix else f"layer2_stats_{a}_{b}"
    return f"analysis/hmba_data/{base}{suffix}.npz"


# ------------------------------------------------------------------------------------------ mirror
def build(root, mode):
    (root / "analysis/bg/results").mkdir(parents=True, exist_ok=True)
    (root / "analysis/hmba_data").mkdir(parents=True, exist_ok=True)
    (root / "analysis/results").mkdir(parents=True, exist_ok=True)
    rec = {}
    for p in sorted((DEP / "analysis/bg").glob("*.py")):
        dst = root / "analysis/bg" / p.name
        shutil.copy2(p, dst)
        assert sha(dst) == sha(p)
        rec[p.name] = sha(p)
    for rel in ("analysis/bg/results/gene_lengths.csv", "analysis/bg/results/l2resid_results_Human_Mouse.json",
                "analysis/results/primary_human_macaque_ranking.csv"):
        shutil.copy2(DEP / rel, root / rel)
    meta = root / "analysis/hmba_meta"
    if not meta.exists():
        meta.symlink_to(DEP / "analysis/hmba_meta")
    if mode == "log2":
        for rel in (H5, "analysis/hmba_data/pseudobulk_recon.npz", "analysis/hmba_data/pseudobulk.npz"):
            if not (root / rel).exists():
                (root / rel).symlink_to(DEP / rel)
    else:
        pb = np.load("data/redteam_gate2/hmba/pseudobulk_gate2.npz", allow_pickle=True)
        dep = np.load(DEP / "analysis/hmba_data/pseudobulk_recon.npz", allow_pickle=True)
        assert [str(x) for x in dep["donors"]] == [str(x) for x in pb["donors"]]
        assert [str(x) for x in dep["groups"]] == [str(x) for x in pb["groups"]]
        out = {k: dep[k] for k in dep.files}                  # the deposit's schema, key for key
        out["acc"] = pb["acc_converted"].astype(dep["acc"].dtype)
        for name in ("pseudobulk_recon.npz", "pseudobulk.npz"):
            np.savez(root / "analysis/hmba_data" / name, **out)
    return rec


# ------------------------------------------------------------------------------------------ convert
def convert():
    src, dst = DEP / H5, M1 / H5
    tmp = dst.with_suffix(".h5ad.partial")
    if dst.exists():
        print("converted h5ad exists")
        return
    t0 = time.time()
    with h5py.File(src, "r") as fs, h5py.File(tmp, "w") as fd:
        for k, v in fs.attrs.items():
            fd.attrs[k] = v
        for key in fs:
            if key != "X":
                fs.copy(fs[key], fd, name=key)
        gx = fd.create_group("X")
        for k, v in fs["X"].attrs.items():
            gx.attrs[k] = v
        fs.copy(fs["X/indices"], gx, name="indices")
        fs.copy(fs["X/indptr"], gx, name="indptr")
        n = fs["X/data"].shape[0]
        d = gx.create_dataset("data", shape=(n,), dtype=np.float32, chunks=(20_000,), compression="lzf")
        step = 50_000_000
        for a in range(0, n, step):
            b = min(a + step, n)
            x = fs["X/data"][a:b].astype(np.float64)
            d[a:b] = np.log1p(np.expm1(x * LN2) / 100.0).astype(np.float32)
            if (a // step) % 10 == 0:
                print(f"  convert {b:,}/{n:,}  {time.time() - t0:.0f}s", flush=True)
    tmp.rename(dst)
    print(f"converted in {time.time() - t0:.0f}s")


# ------------------------------------------------------------------------------------------ running
def run(root, args, tag, env=None):
    LOGS.mkdir(parents=True, exist_ok=True)
    log = LOGS / f"{root.name}__{tag}.log"
    if log.exists() and "STEP-OK" in log.read_text():
        print(f"skip {tag} (done)")
        return
    e = dict(os.environ, OMP_NUM_THREADS="4", **(env or {}))
    t0 = time.time()
    with open(log, "w") as f:
        f.write(f"$ cd {root} && {' '.join(args)}  env={env}\n")
        f.flush()
        r = subprocess.run([PY, *args], cwd=root, env=e, stdout=f, stderr=subprocess.STDOUT)
        f.write(f"\nexit {r.returncode} after {time.time() - t0:.0f}s\n")
        if r.returncode == 0:
            f.write("STEP-OK\n")
    print(f"{tag}: exit {r.returncode} [{time.time() - t0:.0f}s]", flush=True)
    if r.returncode != 0:
        raise SystemExit(f"{tag} failed; see {log}")


def leaves(x, prefix=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, f"{prefix}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f"{prefix}[{i}]")
    else:
        yield prefix, x


def gate():
    run(M2, ["analysis/bg/layer2_covariance.py", "Human", "Macaque"], "cov_Human_Macaque")
    run(M2, ["analysis/bg/layer2_analyze.py", stats_name("Human", "Macaque")], "analyze_Human_Macaque")
    mine = json.load(open(M2 / "analysis/bg/results/layer2_results_Human_Macaque.json"))
    dep = json.load(open(DEP / "analysis/bg/results/layer2_results_Human_Macaque.json"))
    a, b = dict(leaves(mine)), dict(leaves(dep))
    num = [k for k in b if isinstance(b[k], (int, float)) and not isinstance(b[k], bool)]
    diffs = {k: abs(float(a[k]) - float(b[k])) for k in num if k in a}
    missing = sorted(set(b) - set(a))
    other = [k for k in b if k not in num and k in a and a[k] != b[k]]
    csv_same = {f.name: sha(f) == sha(DEP / "analysis/bg/results" / f.name)
                for f in (M2 / "analysis/bg/results").glob("layer2_cpc1_drivers_Human_Macaque_*.csv")}
    res = {"max_abs_diff": max(diffs.values()), "n_numeric": len(diffs), "missing_keys": missing,
           "non_numeric_mismatches": other[:20], "cpc1_driver_tables_identical": csv_same,
           "passed": bool(max(diffs.values()) <= 1e-6 and not missing and not other and csv_same and all(csv_same.values()))}
    json.dump(res, open(ROOT / "gate_log2_Human_Macaque.json", "w"), indent=1)
    print(json.dumps(res, indent=1))
    if not res["passed"]:
        raise SystemExit("R3 gate failed: the log2 mirror does not reproduce the deposit")


def run_log1p():
    run(M1, ["analysis/bg/gate1_layer1.py", "analysis/hmba_data/pseudobulk_recon.npz"], "gate1_layer1")
    run(M1, ["analysis/bg/block1_w1a.py"], "block1_w1a")
    for a, b in PAIRS:
        run(M1, ["analysis/bg/layer2_covariance.py", a, b], f"cov_{a}_{b}")
        run(M1, ["analysis/bg/layer2_analyze.py", stats_name(a, b)], f"analyze_{a}_{b}")
    for a, b in (("Human", "Macaque"), ("Macaque", "Marmoset")):
        out = f"analysis/hmba_data/layer2_stats_{a}_{b}_mulatta.npz"
        run(M1, ["analysis/bg/layer2_covariance_donorsubset.py", a, b], f"cov_mulatta_{a}_{b}",
            env={"BG_RESTRICT_SPECIES": "Macaque", "BG_RESTRICT_DONORS": MULATTA, "BG_OUT": out})
        run(M1, ["analysis/bg/layer2_analyze_donorsubset.py", out], f"analyze_mulatta_{a}_{b}")
    run(M1, ["analysis/bg/layer2_lowN_robustness.py"], "lowN")
    for a, b in PAIRS:
        run(M1, ["analysis/bg/layer2_length_regression.py", f"analysis/hmba_data/layer2_cpc1_loadings_{a}_{b}.npz"],
            f"lenreg_{a}_{b}")
    for a, b in PAIRS:
        run(M1, ["analysis/bg/l2resid_stream.py", a, b], f"l2resid_stream_{a}_{b}")
        run(M1, ["analysis/bg/l2resid_analyze.py", a, b], f"l2resid_analyze_{a}_{b}")
    run(M1, ["analysis/bg/l2resid_assemble.py"], "l2resid_assemble")
    run(M1, ["analysis/bg/ontology_restriction.py"], "ontology_restriction")


# ------------------------------------------------------------------------------------------ collect
BGP = ["Human_Macaque", "Human_Marmoset", "Macaque_Marmoset"]
SCH = ["W0_unscaled", "W2_schemeB"]


def _j(root, rel):
    f = root / rel
    return json.load(open(f)) if f.exists() else None


def layer2_block(root, sub="results", pairs=BGP):
    out = {}
    for pr in pairs:
        j = _j(root, f"analysis/bg/{sub}/layer2_results_{pr}.json")
        if j is None:
            continue
        ns = [int(x["n_ref"]) for x in j["per_type_n"]] + [int(x["n_tgt"]) for x in j["per_type_n"]] if "n_ref" in j["per_type_n"][0] else None
        rec = {"n_types": j["n_types"], "per_type_n_min": min(ns) if ns else None, "per_type_n_max": max(ns) if ns else None}
        for sc in SCH:
            w = j[sc]
            rec[sc] = {"k_retained": w["k"], "rank1_class_counts": w["rank1_class_counts"],
                       "layer2": {kk: w["layer2"][kk] for kk in ("k1", "k3", "k5")}}
        out[pr] = rec
    return out


def s14(block):
    rows, margins = [], {}
    for pr, rec in block.items():
        for sc in SCH:
            p_ret = rec[sc]["k_retained"]
            for kk in ("k1", "k3", "k5"):
                L = rec[sc]["layer2"][kk]
                k = int(kk[1:])
                for arm in ("pre", "post"):
                    m = L[f"S_{arm}"] - L[f"null_mean_{arm}"]
                    margins.setdefault((pr, sc, arm), {})[k] = m
                    rows.append({"pair": pr, "scheme": sc, "k": k, "retained_dim": p_ret, "chance_k_over_p": k / p_ret, "arm": arm,
                                 "S": L[f"S_{arm}"], "null_mean": L[f"null_mean_{arm}"], "margin": m, "p": L[f"p_{arm}"]})
    k1_smallest = sum(1 for v in margins.values() if v[1] == min(v.values()))
    k1 = {f"{a}|{b}|{c}": v[1] for (a, b, c), v in margins.items()}
    allm = [r["margin"] for r in rows]
    return {"rows": rows, "k1_smallest_margin_in_n_of_12": k1_smallest, "smallest_k1_margin": min(k1.items(), key=lambda kv: kv[1]),
            "largest_margin": max(allm), "all_p_at_floor": bool(all(r["p"] <= 1.0001e-4 for r in rows)),
            "compression_every_cell": bool(all(rec[sc]["layer2"][kk]["S_post"] < rec[sc]["layer2"][kk]["S_pre"]
                                               for rec in block.values() for sc in SCH for kk in ("k1", "k3", "k5")))}


def marker_fraction(block, sc):
    return {pr: {"marker": int(sum(v for kk, v in rec[sc]["rank1_class_counts"].items() if kk != "other")),
                 "n_types": rec["n_types"], "counts": rec[sc]["rank1_class_counts"]} for pr, rec in block.items()}


def mulatta(root, pooled):
    mb = layer2_block(root, "results_mulatta", ["Human_Macaque", "Macaque_Marmoset"])
    # "compression marginally stronger under restriction in eleven of twelve comparisons" (S1 Text): compression is
    # read as the drop S_pre - S_post, the definition that reproduces the deposit's quoted 11 of 12; a lower S_post
    # gives the same counts in both transforms and is recorded alongside; the post/pre ratio is recorded too
    stronger, lower_post, ratio, total = 0, 0, 0, 0
    for pr, rec in mb.items():
        for sc in SCH:
            for kk in ("k1", "k3", "k5"):
                a, b = rec[sc]["layer2"][kk], pooled[pr][sc]["layer2"][kk]
                stronger += int((a["S_pre"] - a["S_post"]) > (b["S_pre"] - b["S_post"]))
                lower_post += int(a["S_post"] < b["S_post"])
                ratio += int(a["S_post"] / a["S_pre"] < b["S_post"] / b["S_pre"])
                total += 1
    return {"block": mb, "stronger_under_restriction": f"{stronger} of {total}",
            "alternatives": {"lower_S_post": f"{lower_post} of {total}", "lower_post_over_pre_ratio": f"{ratio} of {total}"}, "s14": s14(mb),
            "w2_marker": marker_fraction(mb, "W2_schemeB"),
            "k_retained_change": {pr: {sc: mb[pr][sc]["k_retained"] - pooled[pr][sc]["k_retained"] for sc in SCH} for pr in mb}}


def ontology_details(cells):
    """S1 Text section 13's numbers from ontology_restriction_results.json's cells (strict reading)."""
    c = [x for x in cells if x["reading"] == "strict"]
    narrower = sorted(x["restricted_margin"] - x["full_margin"] for x in c if not x["restricted_margin_wider_than_full"])
    by_k = {}
    for k in (1, 3, 5):
        ck = [x for x in c if x["k"] == k]
        by_k[k] = {"restriction_raises_S": sum(x["restricted_S"] > x["full_S"] for x in ck), "n": len(ck)}
    ref = {(x["pair"], x["scheme"]): x["full_margin"] for x in c if x["k"] == 5 and x["arm"] == "pre"}
    shift = {k: max(abs(x["restricted_S"] - x["full_S"]) / ref[(x["pair"], x["scheme"])] for x in c if x["k"] == k) for k in (1, 3, 5)}
    return {"n_cells": len(c), "above_own_null": sum(x["restricted_above_own_null"] for x in c),
            "margin_wider": sum(x["restricted_margin_wider_than_full"] for x in c), "narrowing_exceptions": narrower,
            "restriction_raises_S_by_k": by_k, "largest_shift_in_k5_pre_margins": {"k>=3": max(shift[3], shift[5]), "k=1": shift[1]}}


def l2resid_details(master_csv, marker_csv):
    m = pd.read_csv(io.StringIO(master_csv))
    m = m[m["pair"] != "Human-Mouse"]
    lc = m[m["transform"] == "logc"]
    base_floor = lc["p_post_base"] <= 1.0001e-4
    mk = pd.read_csv(io.StringIO(marker_csv))
    mk = mk[(mk["pair"] != "Human-Mouse") & (mk["transform"] == "logc")]
    base = pd.concat([mk["baseline_rho_cpc1_transcript"], mk["baseline_rho_cpc1_span"]]).dropna()
    res = pd.concat([mk["resid_rho_transcript"], mk["resid_rho_span"]]).dropna()
    return {"n_rows_logc_primate": int(len(lc)), "max_abs_dS_post": float(lc["dS_post"].abs().max()),
            "share_abs_dS_post_le_0.02": float((lc["dS_post"].abs() <= 0.02).mean()),
            "resid_clears_null_where_base_did": bool((lc.loc[base_floor, "p_post_resid"] <= 1.0001e-4).all()),
            "all_rows_max_abs_dS_post": float(m["dS_post"].abs().max()),
            "loading_length_rho_base_range": [float(base.min()), float(base.max())],
            "loading_length_rho_resid_range": [float(res.min()), float(res.max())]}


def collect():
    out = {"deposit": str(DEP), "note": "deposit values are log2(CPM + 1); mirror_log1p values are log1p CP10K"}
    for side, root in (("deposit_log2", DEP), ("recomputed_log1p", M1)):
        b = layer2_block(root)
        rec = {"layer2": b, "s14": s14(b), "w0_marker": marker_fraction(b, "W0_unscaled"), "w2_marker": marker_fraction(b, "W2_schemeB"),
               "mulatta": mulatta(root, b)}
        rec["lowN"] = _j(root, "analysis/bg/results/layer2_lowN_robustness.json")
        rec["length_regression"] = {pr: _j(root, f"analysis/bg/results/layer2_length_regression_{pr}.json") for pr in BGP}
        rec["l2resid_master"] = (root / "analysis/bg/results/l2resid_master_table.csv").read_text() if (root / "analysis/bg/results/l2resid_master_table.csv").exists() else None
        rec["l2resid_marker_rho"] = (root / "analysis/bg/results/l2resid_marker_rho.csv").read_text() if (root / "analysis/bg/results/l2resid_marker_rho.csv").exists() else None
        onto = _j(root, "analysis/bg/results/ontology_restriction_results.json")
        rec["ontology_summary"] = onto["summary"] if onto else None
        rec["ontology_cells"] = onto["cells"] if onto else None
        rec["ontology_details"] = ontology_details(onto["cells"]) if onto else None
        rec["l2resid_details"] = (l2resid_details(rec["l2resid_master"], rec["l2resid_marker_rho"])
                                  if rec["l2resid_master"] and rec["l2resid_marker_rho"] else None)
        rec["layer1"] = _j(root, "analysis/bg/results/gate1_recon_results.json")
        rec["layer1_restricted"] = _j(root, "analysis/bg/results/block1_w1a_results.json")
        out[side] = rec
    json.dump(out, open(HERE / "r3_transform_policy.json", "w"), indent=1, default=str)
    d, r = out["deposit_log2"], out["recomputed_log1p"]
    print(json.dumps({"s14": {k: (d["s14"][k], r["s14"][k]) for k in ("k1_smallest_margin_in_n_of_12", "smallest_k1_margin", "largest_margin",
                                                                      "all_p_at_floor", "compression_every_cell")},
                      "w2_marker": (d["w2_marker"], r["w2_marker"]), "w0_marker": (d["w0_marker"], r["w0_marker"]),
                      "mulatta": (d["mulatta"]["stronger_under_restriction"], r["mulatta"]["stronger_under_restriction"]),
                      "onto": (d["ontology_summary"], r["ontology_summary"])}, indent=1, default=str)[:6000])


def main():
    stage = sys.argv[1]
    if stage == "mirror":
        rec = {"log2": build(M2, "log2"), "log1p": build(M1, "log1p")}
        json.dump({"deposit": str(DEP), "script_sha256": rec["log2"]}, open(ROOT / "mirror.json", "w"), indent=1)
        print(f"mirrors built; {len(rec['log2'])} scripts copied byte-identical")
    elif stage == "convert":
        convert()
    elif stage == "gate":
        gate()
    elif stage == "run":
        run_log1p()
    elif stage == "collect":
        collect()
    else:
        raise SystemExit(f"unknown stage {stage}")


if __name__ == "__main__":
    main()
