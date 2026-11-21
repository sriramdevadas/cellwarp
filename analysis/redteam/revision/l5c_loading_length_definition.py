#!/usr/bin/env python3
"""
L5(c): the loading-length correlation of the length-residualization tables (brief 7, lookup; no rule).

The four columns of l2resid_marker_rho.csv (baseline_rho_cpc1_transcript, baseline_rho_cpc1_span,
resid_rho_transcript, resid_rho_span) are produced by analysis/bg/l2resid_analyze.py of the basal-ganglia
deposit (krz_and_cpc, pooled_rho, resid_loads) and written by l2resid_assemble.py. This script recomputes them
through the producer's own functions and adds, beside each, the quantities that show what the projection does and
does not change:
  - the share of the squared norm of the CPC1 gene-space loadings that lies along the removed length direction;
  - the signed correlation of the loadings with that direction before and after the projection (zero after it,
    by construction);
  - the pooled Spearman correlation of |loading| with length when only the eigenvector is recomputed from the
    residualized covariance, without projecting the loading.
It does so for the deposit as distributed and for the mirror RV5 and RV6 built on the recovered counts.

Code used. l2resid_analyze.py and layer2_analyze.py are imported from the mirror tree
(data/revision/bg_mirror_counts_log1p/analysis/bg/), whose copies are byte-identical to the deposit's (checked
here by sha256); nothing is imported from, or written to, the basal-ganglia repository. Its npz and csv files are
read. The loading computation is krz_and_cpc lines 108-112 mirrored (that function returns the correlations only).

Run:  .venv/bin/python -B analysis/redteam/revision/l5c_loading_length_definition.py   (from the repository root)
Output: analysis/redteam/revision/l5c_loading_length_definition.json
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
REV = ROOT / "analysis" / "redteam" / "revision"
MIRROR = ROOT / "data/revision/bg_mirror_counts_log1p"
DEPOSIT = Path.home() / "cellwarp_plans" / "cellwarp-basal-ganglia"
PAIRS = [("Human", "Macaque"), ("Human", "Marmoset"), ("Macaque", "Marmoset")]
TREES = {"deposit_as_distributed": DEPOSIT, "recovered_counts_mirror": MIRROR}


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    t0 = time.time()
    same_code = {f: sha256_file(MIRROR / "analysis/bg" / f) == sha256_file(DEPOSIT / "analysis/bg" / f)
                 for f in ("l2resid_analyze.py", "layer2_analyze.py", "bg_common.py", "l2resid_assemble.py")}
    assert all(same_code.values()), same_code
    sys.path.insert(0, str(MIRROR / "analysis/bg"))
    sys.dont_write_bytecode = True
    import l2resid_analyze as lr          # noqa: E402  (the producer; imports layer2_analyze as la)
    la = lr.la

    def loads_from(covH, covM, nH, nM, W):
        """l2resid_analyze.krz_and_cpc lines 108-111: the CPC1 of the pooled covariance, through the basis."""
        nT = len(covH)
        loads = np.zeros((nT, W.shape[1]))                                   # 108
        for i in range(nT):                                                  # 109
            wc = nH[i] * covH[i] + nM[i] * covM[i]                           # 110
            _, Vc = la.eig_desc(wc)                                          # 111
            loads[i] = Vc[:, 0] @ W                                          # 111
        return loads

    out = {"lookup": "L5(c)", "script": "analysis/redteam/revision/l5c_loading_length_definition.py",
           "date": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
           "producer_code_identical_in_mirror_and_deposit": same_code, "trees": {}}
    for tree_name, root in TREES.items():
        marker = pd.read_csv(root / "analysis/bg/results/l2resid_marker_rho.csv")
        tree = {}
        for ref, tgt in PAIRS:
            stats = root / ("analysis/hmba_data/layer2_stats.npz" if (ref, tgt) == ("Human", "Macaque")
                            else f"analysis/hmba_data/layer2_stats_{ref}_{tgt}.npz")
            d = np.load(stats, allow_pickle=True)
            m = np.load(root / f"analysis/bg/results/l2resid_moments_{ref}_{tgt}.npz", allow_pickle=True)
            nT = len(d["types"])
            W2, nH, nM = d["W2"], d["nH"], d["nM"]
            tx, span = m["tx"], m["span"]
            covH0 = [lr.cov_from(d["szH2"][i], d["szzH2"][i], nH[i]) for i in range(nT)]      # l2resid_analyze 172
            covM0 = [lr.cov_from(d["szM2"][i], d["szzM2"][i], nM[i]) for i in range(nT)]      # 173
            base_loads = loads_from(covH0, covM0, nH, nM, W2)
            n_s, Sz, Szz = m["n"], m["Sz"], m["Szz"]
            rec = {"types": int(nT), "genes": int(W2.shape[1]), "pca_components": int(W2.shape[0]),
                   "genes_with_transcript_length": int(np.isfinite(tx).sum()),
                   "genes_with_span": int(np.isfinite(span).sum()),
                   "type_gene_pairs_in_the_pooled_correlation": {"transcript": int(nT * np.isfinite(tx).sum()),
                                                                 "span": int(nT * np.isfinite(span).sum())},
                   "baseline_rho_cpc1_transcript": lr.pooled_rho(base_loads, tx),
                   "baseline_rho_cpc1_span": lr.pooled_rho(base_loads, span), "by_transform": {}}
            for tr in lr.TRS:
                utx, usp = ((lr.unit(tx, 1, 1), lr.unit(span, 1, 1)) if tr == "logc"
                            else (lr.unit(tx, 0, 0), lr.unit(span, 0, 0)))                    # 205
                Ufull = np.stack([utx, usp], 1)                                               # 206
                A, G2 = m[f"{tr}_A"], m[f"{tr}_G2"]                                           # 207
                Ss, Sss, Szs = m[f"{tr}_Ss"], m[f"{tr}_Sss"], m[f"{tr}_Szs"]                  # 210
                Czz = {sl: [lr.cov_from(Sz[sl][i], Szz[sl][i], n_s[sl][i]) for i in range(nT)] for sl in (0, 1)}   # 211
                rec["by_transform"][tr] = {}
                for vname, cols in lr.VARIANTS.items():
                    covH = [lr.resid_cov(Czz[0][i], Sz[0][i], Ss[0][i], Sss[0][i], Szs[0][i], n_s[0][i], A, G2, cols)
                            for i in range(nT)]                                               # 214-215
                    covM = [lr.resid_cov(Czz[1][i], Sz[1][i], Ss[1][i], Sss[1][i], Szs[1][i], n_s[1][i], A, G2, cols)
                            for i in range(nT)]                                               # 216-217
                    Uc = Ufull[:, cols]
                    G2c = G2[np.ix_(cols, cols)]                                              # 218
                    loads = loads_from(covH, covM, nH, nM, W2)             # CPC1 of the residualized covariance, through W2
                    loads_r = lr.resid_loads(loads, Uc, G2c)               # line 112: (I - P) loads
                    proj = loads - loads_r                                 # the component along the length direction(s)
                    base_proj = base_loads - lr.resid_loads(base_loads, Uc, G2c)
                    v = {"share_of_squared_norm_along_the_removed_direction_baseline_loading":
                             float((base_proj ** 2).sum() / (base_loads ** 2).sum()),
                         "share_of_squared_norm_along_the_removed_direction_loading_of_the_residualized_covariance":
                             float((proj ** 2).sum() / (loads ** 2).sum()),
                         "max_abs_inner_product_of_the_projected_loading_with_the_removed_direction":
                             float(np.max(np.abs(loads_r @ Uc)))}
                    for metric, length, col in (("transcript", tx, 0), ("span", span, 1)):
                        if col not in cols:
                            continue
                        u = Ufull[:, col]
                        ok = np.isfinite(length)
                        tile = np.tile(u[ok], nT)
                        v[metric] = {
                            "resid_rho_as_tabulated": lr.pooled_rho(loads_r, length),
                            "rho_if_only_the_eigenvector_is_recomputed_no_projection_of_the_loading": lr.pooled_rho(loads, length),
                            "baseline_rho": lr.pooled_rho(base_loads, length),
                            "pearson_signed_loading_with_the_direction_baseline": float(np.corrcoef(base_loads[:, ok].ravel(), tile)[0, 1]),
                            "pearson_signed_loading_with_the_direction_after_projection": float(np.corrcoef(loads_r[:, ok].ravel(), tile)[0, 1]),
                            "mean_abs_cosine_of_a_type_loading_with_the_direction_baseline":
                                float(np.mean(np.abs(base_loads @ u) / np.linalg.norm(base_loads, axis=1))),
                        }
                        row = marker[(marker["pair"] == f"{ref}-{tgt}") & (marker["transform"] == tr) & (marker["variant"] == vname)].iloc[0]
                        v[metric]["tabulated_in_l2resid_marker_rho_csv"] = float(row[f"resid_rho_{metric}"])
                        v[metric]["equals_the_table_to_3_decimals"] = bool(round(v[metric]["resid_rho_as_tabulated"], 3) == float(row[f"resid_rho_{metric}"]))
                    rec["by_transform"][tr][vname] = v
            row0 = marker[(marker["pair"] == f"{ref}-{tgt}")].iloc[0]
            rec["baseline_equals_the_table_to_3_decimals"] = bool(
                round(rec["baseline_rho_cpc1_transcript"], 3) == float(row0["baseline_rho_cpc1_transcript"])
                and round(rec["baseline_rho_cpc1_span"], 3) == float(row0["baseline_rho_cpc1_span"]))
            tree[f"{ref}-{tgt}"] = rec
        out["trees"][tree_name] = tree
    out["runtime_seconds"] = round(time.time() - t0, 1)
    with open(REV / "l5c_loading_length_definition.json", "w") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    for tn, tree in out["trees"].items():
        for pr, rec in tree.items():
            L = rec["by_transform"]["logc"]
            print(f"{tn:26s} {pr:17s} base {rec['baseline_rho_cpc1_transcript']:.3f}/{rec['baseline_rho_cpc1_span']:.3f} "
                  f"(table ok {rec['baseline_equals_the_table_to_3_decimals']}) | resid tx {L['transcript']['transcript']['resid_rho_as_tabulated']:.3f} "
                  f"(no-proj {L['transcript']['transcript']['rho_if_only_the_eigenvector_is_recomputed_no_projection_of_the_loading']:.3f}, ok {L['transcript']['transcript']['equals_the_table_to_3_decimals']}) "
                  f"span {L['span']['span']['resid_rho_as_tabulated']:.3f} (no-proj {L['span']['span']['rho_if_only_the_eigenvector_is_recomputed_no_projection_of_the_loading']:.3f}, ok {L['span']['span']['equals_the_table_to_3_decimals']}) | "
                  f"share along tx {L['transcript']['share_of_squared_norm_along_the_removed_direction_baseline_loading']:.4f}, span {L['span']['share_of_squared_norm_along_the_removed_direction_baseline_loading']:.4f} | "
                  f"signed r tx {L['transcript']['transcript']['pearson_signed_loading_with_the_direction_baseline']:+.4f} -> {L['transcript']['transcript']['pearson_signed_loading_with_the_direction_after_projection']:+.1e}")
    print(f"wrote l5c_loading_length_definition.json in {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
