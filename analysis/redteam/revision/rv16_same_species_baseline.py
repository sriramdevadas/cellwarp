"""Brief 6, RV16: is the ordering of types shared with a same-species baseline?

PLAN.md ("RV16", commit 93820d5) fixes the data, the design and the reading rule. This script computes; it
decides nothing beyond naming the branch of the rule.

Data (gene-space centroids, 16,959 genes, the same columns in the same order in every set)
  Tabula Sapiens            output/phase2/scaled_35types/centroids_human_35.csv            35 types  primary human arm
  Tabula Muris Senis        output/phase2/scaled_35types/centroids_mouse_35.csv            35 types  primary mouse arm
  CellHint                  output/validation/cellhint_replication/centroids_cellhint.csv  22 types  deposited
  pooled human arm (RV9)    analysis/redteam/revision/rv9_hca_centroids_corrected.csv      23 types  corrected, RV9
  Sun2023                   data/centroids/sun2023_15type_centroids.csv                    15 types  deposited
  PanSci                    data/centroids/pansci_16type_centroids.csv                     16 types  deposited
  Mouse Cell Atlas (RV9)    data/revision/rv9/replication/mca_t1a.h5ad, the arm RV9 rebuilt; its centroids are
                            computed here by cellwarp.procrustes.compute_centroids, the call scripts/14 makes
                            (its line 224), and written to data/revision/rv16/mca_centroids_rv9.csv

Imported and called unchanged
  analysis/redteam/gate1/gate1_genespace_concordance.py (test 1b): load_primary, divergences, rho_ci
  analysis/redteam/revision/rv3_precision_vs_shift.py: boot_interval (percentile bootstrap over types, 10,000
    resamples, numpy.random.default_rng(42)), load_v8
  analysis/redteam/gate1/followup/v8_matched_n_reruns.py: fisher (tanh(atanh(rho) -/+ 1.959964 * 1.06/sqrt(n-3)))

Design (PLAN.md)
  1. Cross-species distance per type on the primary pair, five measures: divergences(Tabula Sapiens, Tabula Muris Senis).
  2. Independent same-species distance per type: human, divergences(CellHint, pooled human arm); mouse,
     divergences(Sun2023, PanSci).
  3. Per species and measure: Spearman rho across the types common to the primary 35 and to both atlases,
     between 1 and 2, with the Fisher interval and the bootstrap interval.
  4. Context, no rule: the same against the baselines that share an arm with the primary.

Two ways of taking step 1, both computed
  divergences() standardizes each gene over the centroids it is handed (pearson_dist_genestd) and centres each
  arm on the mean of the types it is handed (pearson_dist_specificity), so for these two measures the per-type
  primary distance depends on the set of types passed in. PLAN.md step 1 reads as one computation on the
  primary pair (35 types), from which step 3 takes the common types; the 1b script itself recomputes the
  primary pair on the matched types of each comparison. Both are computed for every comparison:
    "primary_on_35_types"       step 1 once, on the 35 types; the common types are taken from it
    "primary_on_common_types"   step 1 recomputed on the common types, as 1b does
  The other three measures do not depend on the type set. The reading rule is evaluated under both; if the two
  gave different branches that would be a rule with two answers (brief 6, stop point 4).

Control (an addition): the three cross-atlas blocks of the stored 1b result are rebuilt through the same imported
functions and must equal analysis/redteam/gate1/gate1_genespace_concordance_results.json.

No network. Nothing is written outside this folder and data/revision/rv16/.

Usage (repo root):  /usr/bin/time -l .venv/bin/python -I -B analysis/redteam/revision/rv16_same_species_baseline.py
Output: analysis/redteam/revision/rv16_same_species_baseline.json
"""
import os
import sys

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True

import contextlib  # noqa: E402
import hashlib  # noqa: E402
import importlib.util  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
import resource  # noqa: E402
import threading  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT_JSON = HERE / "rv16_same_species_baseline.json"
DATA = Path("data/revision/rv16")
G1B_PY = Path("analysis/redteam/gate1/gate1_genespace_concordance.py")
G1B_JSON = Path("analysis/redteam/gate1/gate1_genespace_concordance_results.json")
RV3_PY = HERE / "rv3_precision_vs_shift.py"
MCA_H5AD = Path("data/revision/rv9/replication/mca_t1a.h5ad")
MCA_CSV = DATA / "mca_centroids_rv9.csv"
SETS = {
    "CellHint": "output/validation/cellhint_replication/centroids_cellhint.csv",
    "pooled human arm (RV9)": "analysis/redteam/revision/rv9_hca_centroids_corrected.csv",
    "Sun2023": "data/centroids/sun2023_15type_centroids.csv",
    "PanSci": "data/centroids/pansci_16type_centroids.csv",
}
MEASURES = ["pearson_dist", "spearman_dist", "euclidean", "pearson_dist_genestd", "pearson_dist_specificity"]
RULE_MEASURE = "pearson_dist_genestd"
CONVENTIONS = ("primary_on_35_types", "primary_on_common_types")
MEM_LIMIT = 20 * 1024 ** 3
# step 2 (the rule) and step 4 (context): species, first atlas, second atlas
INDEPENDENT = [("human", "CellHint", "pooled human arm (RV9)"), ("mouse", "Sun2023", "PanSci")]
CONTEXT = [("human", "Tabula Sapiens", "CellHint"), ("human", "Tabula Sapiens", "pooled human arm (RV9)"),
           ("mouse", "Tabula Muris Senis", "Sun2023"), ("mouse", "Tabula Muris Senis", "PanSci"),
           ("mouse", "Tabula Muris Senis", "Mouse Cell Atlas (RV9)")]


def peak_rss_bytes():
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(r) if sys.platform == "darwin" else int(r) * 1024


def start_memory_guard(t_start):
    def watch():
        while True:
            peak = peak_rss_bytes()
            if peak > MEM_LIMIT:
                json.dump({"test": "RV16", "stopped": "resident memory passed 20 GiB", "peak_rss_bytes": peak,
                           "wall_time_sec": round(time.time() - t_start, 1)}, open(OUT_JSON, "w"), indent=1)
                os._exit(3)
            time.sleep(0.2)
    threading.Thread(target=watch, daemon=True).start()


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
    return mod


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while b := f.read(1 << 24):
            h.update(b)
    return h.hexdigest()


def mca_centroids(genes):
    """The Mouse Cell Atlas arm of RV9: centroids of data/revision/rv9/replication/mca_t1a.h5ad, as scripts/14 line 224."""
    import anndata as ad
    from cellwarp.procrustes import compute_centroids
    a = ad.read_h5ad(MCA_H5AD)
    assert list(a.var_names) == list(genes), "Mouse Cell Atlas genes differ from the 16,959 centroid columns"
    with contextlib.redirect_stdout(io.StringIO()):
        cent = compute_centroids(a, "our_cell_type_label")
    cent = cent.astype(np.float64)
    DATA.mkdir(parents=True, exist_ok=True)
    cent.to_csv(MCA_CSV)
    counts = a.obs["our_cell_type_label"].astype(str).value_counts()
    zero = (cent.to_numpy() == 0).all(axis=0)
    info = {"source": str(MCA_H5AD), "source_sha256": sha256(MCA_H5AD), "cells": int(a.n_obs), "genes": int(a.n_vars), "types": int(len(cent)),
            "cells_per_type": {k: int(counts[k]) for k in cent.index},
            "computed_by": "cellwarp.procrustes.compute_centroids(adata, 'our_cell_type_label'), the call of scripts/14_t1a_replication.py line 224",
            "written_to": str(MCA_CSV), "written_sha256": sha256(MCA_CSV),
            "genes_with_zero_in_every_centroid": int(zero.sum()), "genes_with_a_nonzero_centroid_value": int((~zero).sum())}
    return cent, info, ~zero


def stat(x, y, g1b, rv3, v8):
    """Spearman of two per-type vectors with the Fisher interval (V8) and the type bootstrap (RV3)."""
    x, y = np.asarray(x, dtype=np.float64), np.asarray(y, dtype=np.float64)
    r = spearmanr(x, y)
    rho, n = float(r.correlation), int(len(x))
    lo, hi = v8.fisher(rho, n)
    boot = rv3.boot_interval(x, y, np.random.default_rng(rv3.SEED))
    as1b = g1b.rho_ci(x, y, n_boot=rv3.N_BOOT)        # the 1b function with 10,000 resamples, for comparison (rounded to 3 dp, z = 1.96)
    return {"rho": rho, "p": float(r.pvalue), "n": n, "fisher_ci95": [lo, hi], "fisher_se": float(1.06 / np.sqrt(n - 3)),
            "fisher_excludes_zero": bool(lo > 0 or hi < 0), "fisher_entirely_above_zero": bool(lo > 0), "fisher_entirely_below_zero": bool(hi < 0),
            "bootstrap_ci95": boot["ci95_percentile"], "bootstrap_excludes_zero": bool(boot["ci95_percentile"][0] > 0 or boot["ci95_percentile"][1] < 0),
            "bootstrap_n_undefined": boot["n_undefined_resamples"], "bootstrap_fraction_below_zero": boot["fraction_below_zero"],
            "as_1b_rho_ci_10000": as1b}


def compare(species, name_a, name_b, sets, primary35, g1b, rv3, v8, gene_mask=None):
    """One same-species baseline (atlas a against atlas b) against the cross-species primary distance."""
    H, M = sets["Tabula Sapiens"], sets["Tabula Muris Senis"]
    A, B = sets[name_a], sets[name_b]
    types = sorted(set(H.index) & set(A.index) & set(B.index))
    genes = H.columns if gene_mask is None else H.columns[gene_mask]
    same = g1b.divergences(A.loc[types, genes], B.loc[types, genes])                       # step 2 (or 4)
    pri_common = g1b.divergences(H.loc[types, genes], M.loc[types, genes])                 # step 1 on the common types, as 1b
    if gene_mask is None:
        pri_35 = {m: primary35[m].loc[types].to_numpy() for m in MEASURES}                 # step 1 on the 35 types, subset
    else:
        full = g1b.divergences(H[genes], M[genes])
        pri_35 = {m: pd.Series(full[m], index=H.index).loc[types].to_numpy() for m in MEASURES}
    out = {"species": species, "same_species_pair": [name_a, name_b], "n": len(types), "types": types, "genes": int(len(genes)),
           "types_of_a_in_primary_35": int(len(set(A.index) & set(H.index))), "types_of_b_in_primary_35": int(len(set(B.index) & set(H.index))),
           "shares_an_arm_with_the_primary": bool(name_a in ("Tabula Sapiens", "Tabula Muris Senis")),
           "per_type": {"same_species_distance": {m: dict(zip(types, map(float, same[m]))) for m in MEASURES},
                        "cross_species_primary_on_35_types": {m: dict(zip(types, map(float, pri_35[m]))) for m in MEASURES},
                        "cross_species_primary_on_common_types": {m: dict(zip(types, map(float, pri_common[m]))) for m in MEASURES}},
           "by_measure": {}}
    for m in MEASURES:
        out["by_measure"][m] = {"primary_on_35_types": stat(pri_35[m], same[m], g1b, rv3, v8),
                                "primary_on_common_types": stat(pri_common[m], same[m], g1b, rv3, v8),
                                "max_abs_diff_between_the_two_primary_vectors": float(np.abs(np.asarray(pri_35[m]) - np.asarray(pri_common[m])).max()),
                                "spearman_between_the_two_primary_vectors": float(spearmanr(pri_35[m], pri_common[m]).correlation)}
    return out


def rule_branch(h, m):
    """PLAN.md reading rule on gene-standardized correlation, from the Fisher intervals of step 3."""
    pos = [sp for sp, s in (("human", h), ("mouse", m)) if s["fisher_excludes_zero"] and s["rho"] > 0]
    both_include = (not h["fisher_excludes_zero"]) and (not m["fisher_excludes_zero"])
    if pos:
        return "first", ("first branch: the interval excludes zero with rho > 0 in " + " and ".join(pos) +
                         "; the manuscript says that the reproducible ordering is also seen between two atlases of one species, "
                         "and does not describe it as an ordering by divergence")
    if both_include:
        return "second", ("second branch: both intervals include zero; the manuscript says that no such shared ordering is detected at this "
                          "number of types, gives both intervals, and describes the ordering as reproducible without claiming that it measures divergence")
    return "none", "neither branch applies: an interval excludes zero with rho < 0 and none excludes zero with rho > 0 (stop and ask)"


def main():
    t_start = time.time()
    start_memory_guard(t_start)
    g1b = load("gate1_1b", G1B_PY)
    rv3 = load("rv3_precision_vs_shift", RV3_PY)
    v8 = rv3.load_v8()
    assert rv3.N_BOOT == 10_000 and rv3.SEED == 42

    H, M = g1b.load_primary()
    assert list(H.index) == list(M.index) and list(H.columns) == list(M.columns) and H.shape == (35, 16959)
    sets = {"Tabula Sapiens": H, "Tabula Muris Senis": M}
    files = {"Tabula Sapiens": "output/phase2/scaled_35types/centroids_human_35.csv", "Tabula Muris Senis": "output/phase2/scaled_35types/centroids_mouse_35.csv", **SETS}
    for name, path in SETS.items():
        d = pd.read_csv(path, index_col=0)
        assert list(d.columns) == list(H.columns), f"{name}: gene columns differ from the primary's"
        sets[name] = d
    mca, mca_info, mca_nonzero = mca_centroids(H.columns)
    sets["Mouse Cell Atlas (RV9)"] = mca
    inventory = {name: {"file": files.get(name, str(MCA_H5AD)), "sha256": sha256(files[name]) if name in files else mca_info["source_sha256"],
                        "types": int(len(d)), "genes": int(d.shape[1]), "types_in_primary_35": int(len(set(d.index) & set(H.index))),
                        "types_not_in_primary_35": sorted(set(d.index) - set(H.index))} for name, d in sets.items()}

    # ---- control: the stored 1b cross-atlas blocks, through the same imported functions -----------------
    stored = json.load(open(G1B_JSON))["cross_atlas"]
    arms = {"Sun2023 (mouse arm replaced)": ("mouse", "Sun2023"), "PanSci (mouse arm replaced)": ("mouse", "PanSci"),
            "CellHint (human arm replaced)": ("human", "CellHint")}
    control = {}
    for key, (side, name) in arms.items():
        Rr = sets[name]
        types = [t for t in Rr.index if t in H.index]                                       # 1b's order
        Hs, Ms, Rs = H.loc[types], M.loc[types], Rr.loc[types]
        rep = g1b.divergences(Hs, Rs) if side == "mouse" else g1b.divergences(Rs, Ms)
        pri = g1b.divergences(Hs, Ms)
        mine = {m: g1b.rho_ci(pri[m], rep[m]) for m in MEASURES}
        control[key] = {"n": len(types), "equal_to_stored": bool(mine == stored[key]["metrics"] and len(types) == stored[key]["matched_n"]),
                        "rho": {m: mine[m]["rho"] for m in MEASURES}}
    control_ok = all(c["equal_to_stored"] for c in control.values())
    assert control_ok, "the stored 1b cross-atlas values are not reproduced"

    # ---- step 1: the primary pair on its 35 types --------------------------------------------------------
    p35 = g1b.divergences(H, M)
    primary35 = {m: pd.Series(p35[m], index=H.index) for m in MEASURES}

    # ---- steps 2 and 3 (the rule), and step 4 (context) ---------------------------------------------------
    independent = {sp: compare(sp, a, b, sets, primary35, g1b, rv3, v8) for sp, a, b in INDEPENDENT}
    context = {f"{a} vs {b}": compare(sp, a, b, sets, primary35, g1b, rv3, v8) for sp, a, b in CONTEXT}
    # the Mouse Cell Atlas arm holds zero for the genes it does not measure: the same context pair on the other genes
    mca_measured = compare("mouse", "Tabula Muris Senis", "Mouse Cell Atlas (RV9)", sets, primary35, g1b, rv3, v8, gene_mask=mca_nonzero)

    rule = {"measure": RULE_MEASURE, "interval": "Fisher interval of step 3 (SE 1.06/sqrt(n - 3))", "by_convention": {}}
    for conv in CONVENTIONS:
        h = independent["human"]["by_measure"][RULE_MEASURE][conv]
        m = independent["mouse"]["by_measure"][RULE_MEASURE][conv]
        code, text = rule_branch(h, m)
        rule["by_convention"][conv] = {"human": {k: h[k] for k in ("rho", "n", "fisher_ci95", "fisher_excludes_zero", "bootstrap_ci95", "p")},
                                       "mouse": {k: m[k] for k in ("rho", "n", "fisher_ci95", "fisher_excludes_zero", "bootstrap_ci95", "p")},
                                       "branch_code": code, "branch": text}
    codes = {rule["by_convention"][c]["branch_code"] for c in CONVENTIONS}
    rule["same_branch_under_both_ways_of_taking_step_1"] = bool(len(codes) == 1)
    rule["branch"] = rule["by_convention"][CONVENTIONS[0]]["branch"] if len(codes) == 1 else "the two ways of taking step 1 give different branches (stop and ask)"
    stop = None
    if len(codes) != 1 or "none" in codes:
        stop = ("brief 6, stop point 4: the reading rule gives two answers. PLAN.md does not say over which types the primary pair's "
                "gene-standardized distance of step 1 is computed; taken once on the 35 types the rule gives one branch, recomputed on "
                "the common types (as the 1b script does) it gives the other. No branch is named; the adviser rules.")

    out = {
        "test": "RV16", "plan": "analysis/redteam/revision/PLAN.md, 'RV16: is the ordering of types shared with a same-species baseline?' (commit 93820d5)",
        "script": "analysis/redteam/revision/rv16_same_species_baseline.py",
        "imports": {str(G1B_PY): sha256(G1B_PY), str(RV3_PY.relative_to(Path.cwd()) if RV3_PY.is_absolute() else RV3_PY): sha256(RV3_PY),
                    "analysis/redteam/gate1/followup/v8_matched_n_reruns.py": sha256("analysis/redteam/gate1/followup/v8_matched_n_reruns.py")},
        "measures": MEASURES, "bootstrap": {"resamples": rv3.N_BOOT, "seed": rv3.SEED, "generator": "numpy.random.default_rng(42), a fresh generator per statistic", "function": "rv3_precision_vs_shift.boot_interval"},
        "fisher": "v8_matched_n_reruns.fisher: tanh(atanh(rho) -/+ 1.959963984540054 * 1.06/sqrt(n - 3))",
        "type_order": "alphabetical (sorted)", "centroid_sets": inventory, "mouse_cell_atlas_centroids": mca_info,
        "control_1b_cross_atlas_reproduced": {"all_equal_to_stored": bool(control_ok), "blocks": control},
        "two_ways_of_taking_step_1": {
            "primary_on_35_types": "divergences(Tabula Sapiens, Tabula Muris Senis) once on the 35 types; the common types are taken from that vector",
            "primary_on_common_types": "divergences() of the primary pair recomputed on the common types of the comparison, as the 1b script does",
            "measures_that_differ": ["pearson_dist_genestd", "pearson_dist_specificity"]},
        "step1_primary_cross_species_distance_35_types": {m: {t: float(primary35[m][t]) for t in H.index} for m in MEASURES},
        "step2_3_independent_same_species_baselines": independent,
        "step4_context_baselines_sharing_an_arm": context,
        "step4_context_mouse_cell_atlas_on_its_nonzero_genes_no_rule": mca_measured,
        "reading_rule": rule,
        "stopped": stop,
        "resources": {"wall_time_sec": round(time.time() - t_start, 1), "peak_rss_gib": round(peak_rss_bytes() / 1024 ** 3, 3), "memory_limit_gib": 20},
    }
    with open(OUT_JSON, "w") as f:
        json.dump(out, f, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))

    print("control (1b cross-atlas blocks reproduced):", control_ok, {k: v["n"] for k, v in control.items()})
    for sp in ("human", "mouse"):
        c = independent[sp]
        print(f"{sp}: {c['same_species_pair'][0]} vs {c['same_species_pair'][1]}, n = {c['n']}: {c['types']}")
        for m in MEASURES:
            for conv in CONVENTIONS:
                s = c["by_measure"][m][conv]
                print(f"   {m:<26} {conv:<24} rho {s['rho']:+.3f}  Fisher [{s['fisher_ci95'][0]:+.3f}, {s['fisher_ci95'][1]:+.3f}]  boot [{s['bootstrap_ci95'][0]:+.3f}, {s['bootstrap_ci95'][1]:+.3f}]  p {s['p']:.3g}")
    for key, c in list(context.items()) + [("Tabula Muris Senis vs Mouse Cell Atlas (RV9), non-zero genes", mca_measured)]:
        print(f"context {key}, n = {c['n']}, genes {c['genes']}")
        for m in MEASURES:
            s, s2 = c["by_measure"][m]["primary_on_35_types"], c["by_measure"][m]["primary_on_common_types"]
            print(f"   {m:<26} on 35: rho {s['rho']:+.3f} [{s['fisher_ci95'][0]:+.3f}, {s['fisher_ci95'][1]:+.3f}]   on common: rho {s2['rho']:+.3f} [{s2['fisher_ci95'][0]:+.3f}, {s2['fisher_ci95'][1]:+.3f}]")
    for conv in CONVENTIONS:
        print(f"rule ({conv}): {rule['by_convention'][conv]['branch']}")
    print("same branch under both ways of taking step 1:", rule["same_branch_under_both_ways_of_taking_step_1"])
    if stop:
        print("STOPPED:", stop)
    print(f"wall {out['resources']['wall_time_sec']} s, peak RSS {out['resources']['peak_rss_gib']} GiB")


if __name__ == "__main__":
    main()
