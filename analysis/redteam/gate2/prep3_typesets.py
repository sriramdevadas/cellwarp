"""Gate 2, data preparation: every test's type set and donor partitions, fixed before any test runs.

It reads cell metadata only: labels, donors, dissections and tissues. No expression value is
read. The tests load prep3_typesets.json and do not re-derive these sets. The rules applied are in
IMPLEMENTATION_NOTES.md.

Rulings applied:
  - Ruling 6: a type enters a test only if it meets the test's threshold in every species the test
    uses.
  - Ruling 5 and A2 set the thresholds:
      G1   >= 100 nuclei per type in each donor half;
      G2 and G6   >= 100 nuclei per type per species (per-type centroids);
      G4 and G5   >= 50 per half of the primary floor's halves (see below);
      G3   >= 100 per type per species after its tissue restriction.
  - The G4 sensitivity set uses >= 100 per primary half and runs if it keeps >= 15 types.

Primary-floor halves (A2; V6(2)'s construction). Cells are split within each (type, donor,
dissection) stratum: floor(n/2) go to one half, the rest to the other, and a coin places the odd
cell. So the smaller half is guaranteed at least sum over strata of floor(n_s/2), and that sum is
what the threshold is tested on. The dissection is:
  - HMBA: the library's region_of_interest_label (ABC library table, release 20250630);
  - Jorstad: NeMO `dataset` (human: AIBS_L5, AIBS_nonL5, Sten; single-valued in the other four).

Donor partitions: every distinct floor(n/2) : ceil(n/2) split.
  - G1 HMBA: 1d's draw_splits with 5 of 10 donors per half, on the 50 G1 types.
  - G1 Jorstad: 1d's RNG loop run until every valid distinct partition has been drawn (ruling 7).
    Replicate r uses partition r mod 8.
  - G4 sensitivity floors (A2): every valid partition, for species with >= 4 donors. For the HMBA
    macaque arm, only partitions with one M. nemestrina donor in each half (A5), where any is valid.

Output: prep3_typesets.json, next to this script.

Usage (repo root):  python analysis/redteam/gate2/prep3_typesets.py
"""
import contextlib, importlib.util, io, itertools, json, sys
from pathlib import Path

import h5py
import numpy as np
import pandas as pd

sys.path.insert(0, "src")
import anndata as ad  # noqa: E402

HERE = Path(__file__).resolve().parent
BG = Path.home() / "cellwarp_plans/cellwarp-basal-ganglia"
H5AD = BG / "analysis/hmba_data/aligned_log2_20250630.h5ad"
LABELS = BG / "analysis/hmba_meta/cell_labels.parquet"
DONORS = BG / "analysis/hmba_meta/donor_aligned.csv"
LIBRARY = Path("data/redteam_gate2/step0/hmba_library_20250630.csv")   # prep0_feasibility.py's cached copy
BG_RESULTS = Path("docs/submission/plosone/figures/bg_results")
JOR = Path("data/redteam_gate2/jorstad")
JOR_SPECIES = ("human", "chimp", "gorilla", "rhesus", "marmoset")
TS = Path("data/redteam_gate1/ts_primary_cells.h5ad")
TMS = Path("data/redteam_gate1/tms/tms_primary_cells.h5ad")
SEED = 42
HMBA_G1_DROP = ["AMY-SLEA-BNST D1 GABA", "SN-VTR CALB1 Dopa", "SN-VTR GAD2 Dopa", "STR Cholinergic GABA", "SN SOX6 Dopa"]


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()):
        s.loader.exec_module(m)
    return m


t1d = load("t1d", HERE.parent / "gate1" / "test1d_plant_recover.py")


def partitions(donors):
    n, k = len(donors), len(donors) // 2
    seen, out = set(), []
    for A in itertools.combinations(range(n), k):
        B = tuple(i for i in range(n) if i not in A)
        key = frozenset([A, B])
        if key not in seen:
            seen.add(key)
            out.append((list(A), list(B)))
    return out


def valid_partitions(tab, thr, constraint=None):
    """Partitions (as donor-name lists) in which every type in tab has >= thr cells per half."""
    donors, M = list(tab.columns), tab.values
    out = []
    for A, B in partitions(donors):
        if (M[:, A].sum(1) >= thr).all() and (M[:, B].sum(1) >= thr).all():
            pa, pb = [donors[i] for i in A], [donors[i] for i in B]
            if constraint is None or constraint(pa, pb):
                out.append([pa, pb])
    return out


def strat_min_half(df, type_col, donor_col, diss_col):
    """Per type: the guaranteed smaller primary-floor half, sum over (donor, dissection) strata of floor(n/2)."""
    n = df.groupby([type_col, donor_col, diss_col], observed=True).size()
    return (n // 2).groupby(level=0).sum()


def draw_all_valid(M, donors, n_half, min_half):
    """1d's draw_splits loop (same RNG, same draw), run until every valid distinct partition is drawn."""
    tot = M.sum(1)
    n_valid = 0
    for A, B in partitions(donors):
        a = np.zeros(len(donors), bool)
        a[A] = True
        if (M[:, a].sum(1) >= min_half).all() and (M[:, ~a].sum(1) >= min_half).all():
            n_valid += 1
    rng = np.random.default_rng(SEED)
    splits, seen, tries = [], set(), 0
    while len(splits) < n_valid:
        tries += 1
        a = np.zeros(len(donors), bool)
        a[rng.permutation(len(donors))[:n_half]] = True
        key = frozenset([tuple(np.where(a)[0]), tuple(np.where(~a)[0])])
        if key in seen:
            continue
        nA = M[:, a].sum(1)
        if (nA >= min_half).all() and ((tot - nA) >= min_half).all():
            seen.add(key)
            splits.append(a)
    return splits, tries, n_valid


def as_names(splits, donors):
    return [[[donors[i] for i in np.where(a)[0]], [donors[i] for i in np.where(~a)[0]]] for a in splits]


# ------------------------------------------------------------------------------------------ HMBA
def hmba():
    cl = pd.read_parquet(LABELS)
    with h5py.File(H5AD, "r") as f:
        def cat(col):
            g = f["obs"][col]
            cats = np.array([x.decode() if isinstance(x, bytes) else x for x in g["categories"][:]], dtype=object)
            return cats[g["codes"][:]]
        hlab = pd.Series(cat("cell_barcode")).astype(str).values + "-" + pd.Series(cat("barcoded_cell_sample_label")).astype(str).values
        lib = cat("library_label")
    assert np.array_equal(hlab, cl["cell_label"].values), "cell_labels.parquet is not aligned to the h5ad rows"
    libt = pd.read_csv(LIBRARY)
    region = pd.Series(lib).map(dict(zip(libt["library_label"], libt["region_of_interest_label"])))
    assert region.notna().all(), "library without a region"
    cl = cl.assign(region=region.values)
    nemestrina = set(pd.read_csv(DONORS).query("species_scientific_name == 'Macaca nemestrina'")["donor_label"])
    sets = {p: [x["cell_type"] for x in json.load(open(BG_RESULTS / f"layer2_results_{p}.json"))["per_type_n"]]
            for p in ("Human_Macaque", "Human_Marmoset", "Macaque_Marmoset")}
    shared3 = sorted(set.intersection(*map(set, sets.values())))
    sp = {s: cl[cl["species"] == s] for s in ("Human", "Macaque", "Marmoset")}
    tab = {s: pd.crosstab(d["group"], d["donor_label"]) for s, d in sp.items()}
    mh = {s: strat_min_half(d, "group", "donor_label", "region") for s, d in sp.items()}
    out = {"cells": int(len(cl)), "region_labels": {s: int(d["region"].nunique()) for s, d in sp.items()},
           "matched_sets": sets, "shared_by_three_pairs": shared3}
    # G1: human donor halves on the 55 H-M types minus the five the greedy rule drops
    g1_types = sorted(t for t in sets["Human_Macaque"] if t not in HMBA_G1_DROP)
    M = tab["Human"].reindex(g1_types).fillna(0).astype(int)
    donors = sorted(M.columns)
    M = M[donors]
    t1d.N_HALF_DONORS, t1d.MIN_HALF = 5, 100
    splits, tries = t1d.draw_splits(M.values, donors)
    out["G1"] = {"types": g1_types, "n_types": len(g1_types), "dropped": HMBA_G1_DROP, "donors": donors,
                 "min_per_half": 100, "valid_partitions": len(valid_partitions(M, 100)), "draw_attempts": tries,
                 "partitions": as_names(splits, donors)}
    for thr in (50, 100):   # of the 55, types that some 5/5 partition can split at thr per half
        ok = [t for t in sets["Human_Macaque"] if len(valid_partitions(tab["Human"].reindex([t]).fillna(0).astype(int), thr)) > 0]
        out["G1"][f"types_splittable_at_{thr}_per_half"] = len(ok)
    # G2 and G6: the deposited matched sets (>= 100 nuclei in both species)
    out["G2"] = {"pairs": {p: len(v) for p, v in sets.items()}, "common_set": shared3, "n_common": len(shared3)}
    out["G6"] = {"types": sets["Human_Macaque"], "n_types": len(sets["Human_Macaque"])}
    # G4: from the 50 shared types, >= thr per primary half in all three species
    g4 = {}
    for thr in (50, 100):
        keep = [t for t in shared3 if all(mh[s].get(t, 0) >= thr for s in mh)]
        g4[f"min{thr}"] = {"types": keep, "n_types": len(keep)}
    for key, rec in g4.items():
        rec["sensitivity_floor_partitions"] = {}
        for s in ("Human", "Macaque", "Marmoset"):
            t = tab[s].reindex(rec["types"]).fillna(0).astype(int)
            t = t[sorted(t.columns)]
            con = (lambda a, b: len(nemestrina & set(a)) == 1 and len(nemestrina & set(b)) == 1) if s == "Macaque" else None
            parts = valid_partitions(t, 50, con)
            note = "one M. nemestrina donor per half (A5)" if s == "Macaque" else ""
            if s == "Macaque" and not parts:
                parts, note = valid_partitions(t, 50), "no valid partition with one M. nemestrina per half; unconstrained"
            rec["sensitivity_floor_partitions"][s] = {"n_donors": int(t.shape[1]), "n_partitions_total": len(partitions(list(t.columns))),
                                                      "valid": parts, "n_valid": len(parts), "note": note}
    out["G4"] = g4
    # G5: from the 55 H-M types, >= 50 per primary half in human and macaque
    g5 = {}
    for thr in (50, 100):
        keep = [t for t in sets["Human_Macaque"] if all(mh[s].get(t, 0) >= thr for s in ("Human", "Macaque"))]
        g5[f"min{thr}"] = {"types": keep, "n_types": len(keep)}
    out["G5"] = g5
    out["nemestrina_donors"] = sorted(nemestrina)
    return out


# ------------------------------------------------------------------------------------------ Jorstad
def jorstad():
    obs = {}
    for s in JOR_SPECIES:
        a = ad.read_h5ad(JOR / f"{s}.h5ad", backed="r")
        obs[s] = a.obs[["donor", "dataset", "cross_species_cluster"]].copy()
        a.file.close()
    tabs = {s: pd.crosstab(o["cross_species_cluster"], o["donor"]) for s, o in obs.items()}
    tot = pd.DataFrame({s: tabs[s].sum(axis=1) for s in JOR_SPECIES}).fillna(0).astype(int)
    all57 = sorted(tot.index)
    mh = {s: strat_min_half(o, "cross_species_cluster", "donor", "dataset") for s, o in obs.items()}
    out = {"n_consensus_types": len(all57), "dissection_levels": {s: sorted(o["dataset"].unique()) for s, o in obs.items()}}
    # G1: types with >= 100 10x nuclei in all five; human donor halves
    g1_types = sorted(tot.index[tot.min(axis=1) >= 100])
    M = tabs["human"].reindex(g1_types).fillna(0).astype(int)
    donors = sorted(M.columns)
    M = M[donors]
    splits, tries, n_valid = draw_all_valid(M.values, donors, len(donors) // 2, 100)
    parts = as_names(splits, donors)
    out["G1"] = {"types": g1_types, "n_types": len(g1_types), "donors": donors, "min_per_half": 100,
                 "n_partitions_total": len(partitions(donors)), "valid_partitions": n_valid, "draw_attempts": tries,
                 "partitions_in_draw_order": parts,
                 "replicate_partition": [r % n_valid for r in range(20)],
                 "types_at_50_in_all_five": int((tot.min(axis=1) >= 50).sum())}
    # G2 and G6: per pair >= 100 in both species
    pairs = [("human", "rhesus"), ("chimp", "rhesus"), ("gorilla", "rhesus"), ("human", "marmoset"),
             ("chimp", "marmoset"), ("gorilla", "marmoset")]
    pset = {f"{a}-{b}": sorted(tot.index[(tot[a] >= 100) & (tot[b] >= 100)]) for a, b in pairs}
    trio_r = sorted(set(pset["human-rhesus"]) & set(pset["chimp-rhesus"]) & set(pset["gorilla-rhesus"]))
    trio_m = sorted(set(pset["human-marmoset"]) & set(pset["chimp-marmoset"]) & set(pset["gorilla-marmoset"]))
    noarm = sorted(set(pset["human-rhesus"]) & set(pset["chimp-marmoset"]))
    out["G2"] = {"pair_sets": pset, "n_pair": {k: len(v) for k, v in pset.items()},
                 "rhesus_trio_common": trio_r, "marmoset_trio_common": trio_m, "no_arm_shared_common": noarm,
                 "n_rhesus_trio": len(trio_r), "n_marmoset_trio": len(trio_m), "n_no_arm_shared": len(noarm),
                 "n_pair_at_50": {f"{a}-{b}": int(((tot[a] >= 50) & (tot[b] >= 50)).sum()) for a, b in pairs}}
    out["G6"] = {"human-rhesus": pset["human-rhesus"], "human-marmoset": pset["human-marmoset"]}
    # G4: from the 57, >= thr per primary half in all five species
    g4 = {}
    for thr in (50, 100):
        keep = [t for t in all57 if all(mh[s].get(t, 0) >= thr for s in JOR_SPECIES)]
        rec = {"types": keep, "n_types": len(keep), "sensitivity_floor_partitions": {}}
        for s in JOR_SPECIES:
            t = tabs[s].reindex(keep).fillna(0).astype(int)
            t = t[sorted(t.columns)]
            if t.shape[1] >= 4:
                parts = valid_partitions(t, 50)
                rec["sensitivity_floor_partitions"][s] = {"n_donors": int(t.shape[1]), "n_partitions_total": len(partitions(list(t.columns))),
                                                          "valid": parts, "n_valid": len(parts)}
            else:
                rec["sensitivity_floor_partitions"][s] = {"n_donors": int(t.shape[1]), "note": "fewer than 4 donors: no sensitivity floor (A2)"}
        g4[f"min{thr}"] = rec
    out["G4"] = g4
    return out


# ------------------------------------------------------------------------------------------ TS x TMS (G3)
def g3_cross_species():
    o = {}
    for name, p in (("human", TS), ("mouse", TMS)):
        a = ad.read_h5ad(p, backed="r")
        o[name] = a.obs[["cell_type", "tissue_general"]].astype(str)
        a.file.close()
    shared = sorted(set(o["human"]["tissue_general"]) & set(o["mouse"]["tissue_general"]))
    types = sorted(set(o["human"]["cell_type"]) & set(o["mouse"]["cell_type"]))
    rec = {}
    for t in types:
        ch = o["human"][(o["human"]["cell_type"] == t) & o["human"]["tissue_general"].isin(shared)]["tissue_general"].value_counts()
        cm = o["mouse"][(o["mouse"]["cell_type"] == t) & o["mouse"]["tissue_general"].isin(shared)]["tissue_general"].value_counts()
        Ti = sorted(set(ch.index) & set(cm.index))
        rec[t] = {"T_i": Ti, "cells_in_shared_tissues": [int(ch.sum()), int(cm.sum())],
                  "cells_in_T_i": [int(ch.reindex(Ti).sum()), int(cm.reindex(Ti).sum())]}
    keep = [t for t in types if min(rec[t]["cells_in_T_i"]) >= 100]
    return {"shared_tissue_general": shared, "n_shared": len(shared),
            "tissue_general_only_in": {"human": sorted(set(o["human"]["tissue_general"]) - set(shared)),
                                       "mouse": sorted(set(o["mouse"]["tissue_general"]) - set(shared))},
            "per_type": rec, "types": keep, "n_types": len(keep),
            "n_types_at_50": len([t for t in types if min(rec[t]["cells_in_T_i"]) >= 50])}


def main():
    res = {"HMBA": hmba(), "Jorstad": jorstad(), "G3_TS_TMS": g3_cross_species()}
    json.dump(res, open(HERE / "prep3_typesets.json", "w"), indent=1)
    h, j, g = res["HMBA"], res["Jorstad"], res["G3_TS_TMS"]
    print(json.dumps({
        "HMBA": {"G1": {k: h["G1"][k] for k in ("n_types", "valid_partitions", "draw_attempts")},
                 "G4": {k: {"n_types": v["n_types"], "valid": {s: x["n_valid"] for s, x in v["sensitivity_floor_partitions"].items()}}
                        for k, v in h["G4"].items()},
                 "G5": {k: v["n_types"] for k, v in h["G5"].items()}},
        "Jorstad": {"G1": {k: j["G1"][k] for k in ("n_types", "valid_partitions", "draw_attempts", "replicate_partition")},
                    "G2": {k: j["G2"][k] for k in ("n_pair", "n_rhesus_trio", "n_marmoset_trio", "n_no_arm_shared")},
                    "G4": {k: {"n_types": v["n_types"], "valid": {s: x.get("n_valid") for s, x in v["sensitivity_floor_partitions"].items()}}
                           for k, v in j["G4"].items()}},
        "G3": {k: g[k] for k in ("n_shared", "n_types", "n_types_at_50", "tissue_general_only_in")}}, indent=1))


if __name__ == "__main__":
    main()
