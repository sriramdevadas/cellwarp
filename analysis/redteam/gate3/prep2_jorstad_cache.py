"""Gate 3: the Jorstad inputs shared by R4-R7 and R5's Jorstad arm, built once with Gate 2's own functions.

For each of the five species, on the 39 G4 types (10x nuclei, log1p CP10K, 11,292 genes):
  total[t], n[t]        float64 sums and counts over all nuclei: g4_phylogenetic_validity.jorstad_species's
                        per-(type, donor) sums, summed over the sorted donors (G4's own construction)
  A[t, s], An[t, s]     half-1 sums and counts for s = 0..19: A2's stratified cell-level split, exactly G4's
                        (v6.tissue_stratified_split, strata donor x NeMO dataset, default_rng([42, s, 6]))
  det[t]                the median over the type's nuclei of stored non-zero entries per nucleus (genes
                        detected); the script asserts that no stored value is 0
  lin[t] (human only)   mean CP10K per gene (expm1 of the stored log1p values), for R5c's breadth
The type list is G4's (prep3_typesets.json, Jorstad G4 min50), so the halves are G4's halves.
Check: the full-data human-rhesus obs/null computed from these sums with G4's std_fit equals G4's stored
value.

Outputs: data/redteam_gate3/jorstad_cache.npz (gitignored) and prep2_jorstad_cache.json (counts, the check,
the SHA-256 of the cache).

Usage (repo root):  python analysis/redteam/gate3/prep2_jorstad_cache.py
"""
import contextlib, hashlib, importlib.util, io, json, sys, time
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
import anndata as ad  # noqa: E402

HERE = Path(__file__).resolve().parent
G2 = HERE.parent / "gate2"
OUT = Path("data/redteam_gate3/jorstad_cache.npz")
SPECIES = ("human", "chimp", "gorilla", "rhesus", "marmoset")


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()):
        s.loader.exec_module(m)
    return m


g4 = load("g4", G2 / "g4_phylogenetic_validity.py")


def main():
    t0 = time.time()
    types = json.load(open(G2 / "prep3_typesets.json"))["Jorstad"]["G4"]["min50"]["types"]
    out, rec = {"types": np.array(types, dtype=object)}, {"types": types, "species": {}}
    for s in SPECIES:
        d = g4.jorstad_species(s, types, "log1p_cp10k")
        total = np.vstack([sum(d["td"][(t, x)] for x in d["donors"]) for t in types])
        n = np.array([sum(d["tdn"][(t, x)] for x in d["donors"]) for t in types], float)
        a = ad.read_h5ad(f"data/redteam_gate2/jorstad/{s}.h5ad")
        X = a.X.tocsr()
        assert (X.data != 0).all(), "a stored zero would miscount detection"
        ct = a.obs["cross_species_cluster"].astype(str).values
        nnz = np.diff(X.indptr)
        det = np.array([float(np.median(nnz[ct == t])) for t in types])
        out.update({f"{s}_total": total, f"{s}_n": n, f"{s}_A": d["A"], f"{s}_An": d["An"], f"{s}_det": det})
        if s == "human":
            lin = np.vstack([np.asarray(X[np.where(ct == t)[0]].expm1().mean(axis=0)).ravel() for t in types])
            out["human_lin"] = lin
            out["human_all_nuclei"] = np.int64(X.shape[0])
            out["genes"] = np.array(d["genes"], dtype=object)
        rec["species"][s] = {"nuclei_in_types": int(n.sum()), "donors": d["donors"], "all_nuclei": int(X.shape[0])}
        del a, X
        print(f"  {s} done [{time.time() - t0:.0f}s]", flush=True)
    np.savez(OUT, **out)
    fit = g4.std_fit(out["human_total"] / out["human_n"][:, None], out["rhesus_total"] / out["rhesus_n"][:, None],
                     types, list(out["genes"]))
    stored = {p["pair"]: p for p in json.load(open(G2 / "g4_phylogenetic_validity.json"))["jorstad"]["primary_39__log1p_cp10k"]["pairs"]}
    rec["check_human_rhesus_obs_null"] = {"here": fit["obs_null"], "g4": stored["human-rhesus"]["obs_null"],
                                          "abs_diff": abs(fit["obs_null"] - stored["human-rhesus"]["obs_null"])}
    assert rec["check_human_rhesus_obs_null"]["abs_diff"] <= 1e-9
    h = hashlib.sha256()
    with open(OUT, "rb") as f:
        while b := f.read(1 << 24):
            h.update(b)
    rec["cache_sha256"] = h.hexdigest()
    rec["runtime_sec"] = round(time.time() - t0, 1)
    json.dump(rec, open(HERE / "prep2_jorstad_cache.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in rec.items() if k != "types"}, indent=1)[:2000])


if __name__ == "__main__":
    main()
