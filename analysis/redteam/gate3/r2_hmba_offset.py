"""Gate 3, R2: the HMBA human-arm offset (descriptive; no rule).

Definitions are fixed in IMPLEMENTATION_NOTES.md (R2). HMBA's 50 G4 types, all nuclei of all donors.
  floors, obs/null     read from ../gate2/g4_phylogenetic_validity.json (primary_50, log1p CP10K and log2(CPM+1));
                       the 55-type human-macaque values from ../gate2/prep1_hmba.json alongside
  specificity norm     V3's specnorm per species over its 50 log1p centroids
  detection            per (species, type), the median genes detected per nucleus (prep3_hmba_pass.json)
  displacements        d_hm = c_macaque - c_human, d_hmar = c_marmoset - c_human; raw and centred (each species on
                       its grand centroid over the 50 types); per-type cosine, log1p (primary) and log2
  common component     per pair, m = mean over types of the raw d: f = |m|^2 / mean |d_i|^2, cos(m_hm, m_hmar);
                       macaque-marmoset (A = macaque) as the control
Context printed: the Brownian-motion expectation of the centred cosine from the shared human-to-catarrhine path,
28.82 / sqrt(57.64 x 85.8) = 0.41.

Output: r2_hmba_offset.json.

Usage (repo root):  python analysis/redteam/gate3/r2_hmba_offset.py
"""
import contextlib, importlib.util, io, json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
G2 = HERE.parent / "gate2"
SP = ("human", "macaque", "marmoset")


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()):
        s.loader.exec_module(m)
    return m


v3 = load("v3", HERE.parent / "gate1" / "followup" / "v3_divergence_vs_distinctiveness.py")


def cos_rows(X, Y):
    return np.sum(X * Y, axis=1) / (np.linalg.norm(X, axis=1) * np.linalg.norm(Y, axis=1))


def summ(v):
    v = np.asarray(v, float)
    return {"median": float(np.median(v)), "q1": float(np.percentile(v, 25)), "q3": float(np.percentile(v, 75)),
            "min": float(v.min()), "max": float(v.max())}


def main():
    types = json.load(open(G2 / "prep3_typesets.json"))["HMBA"]["G4"]["min50"]["types"]
    pb = np.load("data/redteam_gate2/hmba/pseudobulk_gate2.npz", allow_pickle=True)
    pbg, nG = [str(x) for x in pb["groups"]], int(pb["nG"])
    gi = np.array([pbg.index(t) for t in types])
    cent = {}
    for space, key in (("log1p_cp10k", "acc_converted"), ("log2_cpm1", "acc_native")):
        cent[space] = {}
        for spn in ("Human", "Macaque", "Marmoset"):
            s_, k_ = np.zeros((len(types), pb[key].shape[1])), np.zeros(len(types))
            for di, dsp in enumerate(pb["donor_species"]):
                if str(dsp) == spn:
                    s_ += pb[key][di * nG + gi]
                    k_ += pb["count"][di * nG + gi]
            cent[space][spn.lower()] = s_ / k_[:, None]
    genes = [str(x) for x in pb["genes_id"]]
    g4 = json.load(open(G2 / "g4_phylogenetic_validity.json"))["hmba"]
    fl = {}
    for space in ("log1p_cp10k", "log2_cpm1"):
        s = g4[f"primary_50__{space}"]
        fl[space] = {"floors_primary": {k: v["primary"]["median"] for k, v in s["floors"].items()},
                     "pairs": {p["pair"]: {"obs_null": p["obs_null"], "floored_excess": p["floored_excess_primary"]} for p in s["pairs"]}}
    a4 = json.load(open(G2 / "prep1_hmba.json"))
    fl["human_macaque_55_types"] = {"log2_cpm1": a4["ii_native_T1"]["ours"]["obs_null_ratio"],
                                    "log1p_cp10k": a4["iii_converted_T1"]["ours"]["obs_null_ratio"]}
    spec = {sp: v3.specnorm(pd.DataFrame(cent["log1p_cp10k"][sp], index=types, columns=genes))[0].values for sp in SP}
    det_all = json.load(open(HERE / "prep3_hmba_pass.json"))["detection_median"]
    det = {sp: np.array([det_all[f"{sp}|{t}"] for t in types]) for sp in SP}
    ddet = det["human"] - 0.5 * (det["macaque"] + det["marmoset"])
    out = {"types": types, "floors_and_obs_null": fl, "specnorm": {sp: dict(zip(types, map(float, spec[sp]))) for sp in SP},
           "detection_median_genes": {sp: dict(zip(types, map(float, det[sp]))) for sp in SP},
           "delta_detection_human_minus_mean_nhp": dict(zip(types, map(float, ddet))), "cosines": {}, "common_component": {},
           "brownian_expectation_centred_cosine": 28.82 / np.sqrt(57.64 * 85.8)}
    for space in ("log1p_cp10k", "log2_cpm1"):
        C = cent[space]
        raw = {"hm": C["macaque"] - C["human"], "hmar": C["marmoset"] - C["human"], "mm": C["marmoset"] - C["macaque"]}
        cen = {sp: C[sp] - C[sp].mean(axis=0) for sp in SP}
        ctr = {"hm": cen["macaque"] - cen["human"], "hmar": cen["marmoset"] - cen["human"]}
        cr, cc = cos_rows(raw["hm"], raw["hmar"]), cos_rows(ctr["hm"], ctr["hmar"])
        out["cosines"][space] = {"raw": dict(zip(types, map(float, cr))), "centred": dict(zip(types, map(float, cc))),
                                 "raw_summary": summ(cr), "centred_summary": summ(cc),
                                 "rho_centred_cos_vs_delta_detection": float(spearmanr(cc, ddet).correlation),
                                 "rho_centred_cos_vs_human_specnorm": float(spearmanr(cc, spec["human"]).correlation)}
        cm = {}
        for k, d in raw.items():
            m = d.mean(axis=0)
            cm[k] = {"fraction_common": float(np.sum(m ** 2) / np.mean(np.sum(d ** 2, axis=1))),
                     "per_type_cos_with_common": summ(cos_rows(d, np.broadcast_to(m, d.shape)))}
        mh, mm_ = raw["hm"].mean(axis=0), raw["hmar"].mean(axis=0)
        cm["cos_common_hm_hmar"] = float(mh @ mm_ / (np.linalg.norm(mh) * np.linalg.norm(mm_)))
        out["common_component"][space] = cm
    json.dump(out, open(HERE / "r2_hmba_offset.json", "w"), indent=1, default=float)
    print(json.dumps({"floors": fl, "cos": {s: {k: out["cosines"][s][k] for k in ("raw_summary", "centred_summary",
                      "rho_centred_cos_vs_delta_detection", "rho_centred_cos_vs_human_specnorm")} for s in out["cosines"]},
                      "common": out["common_component"],
                      "specnorm_median": {sp: float(np.median(spec[sp])) for sp in SP},
                      "detection_median": {sp: float(np.median(det[sp])) for sp in SP}}, indent=1, default=float))


if __name__ == "__main__":
    main()
