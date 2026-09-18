"""Gate 2, Step 0A/0B/0E: the counts behind FEASIBILITY.md. No test runs here.

Reads metadata only; no expression matrix is downloaded:
  HMBA-BG (A)  the local basal-ganglia deposit (default ~/cellwarp_plans/cellwarp-basal-ganglia, or
               $CELLWARP_BG_REPO): the h5ad's HDF5 header and ten rows of X; cell_labels.parquet;
               gene_aligned.csv; the ABC Atlas library table (85 KB). The md5 of the 15.8 GB h5ad is
               checked against the deposit's record with --md5 (about 20 s).
  Jorstad (B)  the CELLxGENE curation API record of collection 4dca242c-...; each dataset's obs
               column names and the category lists of its two consensus label columns, read by HTTP
               range requests (a few MB); the NeMO publication-release listing and its five
               <species>_meta.RDS tables (9 MB), converted to CSV with Rscript.
Downloads are cached under data/redteam_gate2/step0/ (gitignored).

Donor halves. A species with n donors is split into floor(n/2) and ceil(n/2) donors, and every
distinct unordered partition is enumerated. A type "passes" a partition at threshold t if both
halves hold >= t cells of it. For each design this reports:
  - how many types pass in every partition, and in at least one;
  - how many partitions pass for every type in a set;
  - the result of this greedy rule: drop types that pass no partition, then repeatedly drop the
    type failing the most partitions, until >= N partitions pass every remaining type.
Jorstad counts use 10x nuclei only (tech 10Xv3, 10xv3 or NextGEM). HMBA counts use every nucleus,
as the deposit did.

Output: prep0_feasibility.json, next to this script.

Usage (repo root):  python analysis/redteam/gate2/prep0_feasibility.py [--md5]
"""
import hashlib, io, itertools, json, os, re, subprocess, sys
from pathlib import Path

import fsspec
import h5py
import numpy as np
import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
CACHE = Path("data/redteam_gate2/step0")
BG = Path(os.environ.get("CELLWARP_BG_REPO", Path.home() / "cellwarp_plans/cellwarp-basal-ganglia"))
BG_H5AD = BG / "analysis/hmba_data/aligned_log2_20250630.h5ad"
BG_MD5 = "f59d4120ddd157ba0ca002c553e28d36"          # the deposit's README and DEPOSIT_DATA_MANIFEST.md
BG_RESULTS = Path("docs/submission/plosone/figures/bg_results")
ABC = "https://allen-brain-cell-atlas.s3.us-west-2.amazonaws.com"
ABC_LIBRARY = "metadata/HMBA-10xMultiome-BG-Aligned/20250630/library.csv"
CXG_API = "https://api.cellxgene.cziscience.com/curation/v1/collections/4dca242c-d302-4dba-a68f-4c61e7bad553"
NEMO = "https://data.nemoarchive.org/publication_release/Great_Ape_MTG_Analysis/"
NEMO_SPECIES = ("human", "chimp", "gorilla", "rhesus", "marmoset")
TENX = ("10xv3", "nextgem")                        # lower-cased NeMO `tech` values counted as 10x
ORTHO = HERE / "orthologs"


def get(url, path):
    path = Path(path)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        r = requests.get(url, timeout=600)
        r.raise_for_status()
        path.write_bytes(r.content)
    return path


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


def pass_matrix(tab, thr):
    """types x partitions: both halves hold >= thr cells. tab: types x donors counts."""
    parts, M = partitions(list(tab.columns)), tab.values
    ok = np.array([[min(M[t, A].sum(), M[t, B].sum()) >= thr for A, B in parts] for t in range(len(tab))])
    return ok.reshape(len(tab), len(parts)), parts


def greedy(tabs, thr, need):
    """tabs: {species: types x donors}; need: {species: partitions required}. Returns kept, dropped, valid."""
    types = list(next(iter(tabs.values())).index)
    ok = {sp: pass_matrix(tabs[sp].loc[types], thr)[0] for sp in tabs}
    dropped = [t for i, t in enumerate(types) if any(not ok[sp][i].any() for sp in tabs)]
    types = [t for t in types if t not in dropped]
    while True:
        ok = {sp: pass_matrix(tabs[sp].loc[types], thr)[0] for sp in tabs}
        valid = {sp: int(ok[sp].all(axis=0).sum()) for sp in tabs}
        short = [sp for sp in tabs if valid[sp] < need[sp]]
        if not short:
            return types, dropped, valid
        score = [sum(int((~ok[sp][i]).sum()) for sp in short) for i in range(len(types))]
        dropped.append(types.pop(int(np.argmax(score))))


def split_summary(tab, thrs=(50, 100, 250)):
    out = {"n_donors": int(tab.shape[1]), "n_partitions": len(partitions(list(tab.columns))), "n_types": int(len(tab))}
    for t in thrs:
        ok, _ = pass_matrix(tab, t)
        out[f"min{t}"] = {"types_pass_every_partition": int(ok.all(axis=1).sum()),
                          "types_pass_some_partition": int(ok.any(axis=1).sum()),
                          "partitions_passing_all_types": int(ok.all(axis=0).sum())}
    return out


# ------------------------------------------------------------------------------------------ A
def hmba(do_md5):
    out = {"repo": str(BG)}
    head = subprocess.run(["git", "-C", str(BG), "log", "-1", "--format=%H %s"], capture_output=True, text=True)
    out["repo_head"] = head.stdout.strip()
    out["h5ad"] = {"path": str(BG_H5AD), "bytes": BG_H5AD.stat().st_size, "md5_recorded": BG_MD5}
    if do_md5:
        h = hashlib.md5()
        with open(BG_H5AD, "rb") as f:
            while chunk := f.read(1 << 24):
                h.update(chunk)
        out["h5ad"]["md5_local"] = h.hexdigest()
        out["h5ad"]["md5_matches"] = h.hexdigest() == BG_MD5
    with h5py.File(BG_H5AD, "r") as f:
        X = f["X"]
        out["h5ad"].update({"shape": [int(v) for v in X.attrs["shape"]], "encoding": X.attrs["encoding-type"],
                            "dtype": str(X["data"].dtype), "nnz": int(X["data"].shape[0]),
                            "layers": list(f["layers"].keys()), "has_raw": "raw" in f,
                            "obs_columns": list(f["obs"].attrs["column-order"]),
                            "n_donor_labels": int(f["obs"]["donor_label"]["categories"].shape[0])})
        ip = X["indptr"]
        rows = list(range(5)) + sorted(np.random.default_rng(42).integers(0, ip.shape[0] - 1, 5).tolist())
        chk = []
        for r in rows:
            x = X["data"][ip[r]:ip[r + 1]].astype(np.float64)
            cpm = 2.0 ** x - 1.0                                     # X = log2(CPM + 1)
            unit = cpm / cpm.min()                                   # integer if CPM were count / total * 1e6
            chk.append({"row": int(r), "sum_cpm": float(cpm.sum()), "max_dev_from_integer_units": float(np.abs(unit - np.round(unit)).max())})
        out["h5ad"]["row_checks"] = chk
        out["h5ad"]["rows_are_cpm_over_aligned_genes"] = bool(all(abs(c["sum_cpm"] - 1e6) < 1.0 for c in chk))
        out["h5ad"]["values_are_integer_count_multiples"] = bool(all(c["max_dev_from_integer_units"] < 0.01 for c in chk))
    cl = pd.read_parquet(BG / "analysis/hmba_meta/cell_labels.parquet")
    out["species"] = {sp: {"nuclei": int(len(g)), "donors": int(g["donor_label"].nunique()), "groups": int(g["group"].nunique())}
                      for sp, g in cl.groupby("species")}
    donors = pd.read_csv(BG / "analysis/hmba_meta/donor_aligned.csv")
    out["donors"] = donors.groupby("species_genus").apply(
        lambda g: g.groupby("species_scientific_name")["donor_label"].apply(sorted).to_dict(), include_groups=False).to_dict()
    sets = {p: [x["cell_type"] for x in json.load(open(BG_RESULTS / f"layer2_results_{p}.json"))["per_type_n"]]
            for p in ("Human_Macaque", "Human_Marmoset", "Macaque_Marmoset")}
    out["matched_types"] = {p: len(v) for p, v in sets.items()}
    out["matched_types"]["in_all_three_pairs"] = len(set.intersection(*map(set, sets.values())))
    hm = sets["Human_Macaque"]
    tabs = {sp: pd.crosstab(cl.loc[cl.species == sp, "group"], cl.loc[cl.species == sp, "donor_label"]).reindex(hm).fillna(0).astype(int)
            for sp in ("Human", "Macaque", "Marmoset")}
    out["donor_halves_on_human_macaque_55"] = {sp: split_summary(t) for sp, t in tabs.items()}
    g1 = {}
    for thr in (100, 50):
        kept, dropped, valid = greedy({"Human": tabs["Human"]}, thr, {"Human": 20})
        g1[f"min{thr}"] = {"types": len(kept), "dropped": dropped, "valid_partitions": valid["Human"], "of": 126}
    out["G1_human_greedy_to_20_partitions"] = g1
    g5 = {}
    for thr in (50, 100):
        kept, dropped, valid = greedy({"Human": tabs["Human"], "Macaque": tabs["Macaque"]}, thr, {"Human": 20, "Macaque": 10})
        g5[f"min{thr}"] = {"types": len(kept), "dropped": dropped, "valid_partitions": valid,
                           "of": {"Human": 126, "Macaque": 35}}
    out["G5_fixed_set_human20_macaque10"] = g5
    shared3 = sorted(set.intersection(*map(set, sets.values())))
    t3 = {sp: pd.crosstab(cl.loc[cl.species == sp, "group"], cl.loc[cl.species == sp, "donor_label"]).reindex(shared3).fillna(0).astype(int)
          for sp in ("Human", "Macaque", "Marmoset")}
    g4 = {}
    for thr in (25, 50, 100):
        ok = {sp: pass_matrix(t, thr)[0] for sp, t in t3.items()}
        g4[f"min{thr}"] = {"types_pass_every_partition_every_species": int(np.all([ok[sp].all(axis=1) for sp in ok], axis=0).sum()),
                           "types_pass_some_partition_every_species": int(np.all([ok[sp].any(axis=1) for sp in ok], axis=0).sum())}
    out["G4_fixed_set_from_50_shared"] = g4
    lib = pd.read_csv(get(f"{ABC}/{ABC_LIBRARY}", CACHE / "hmba_library_20250630.csv"))
    lib["species"] = lib["donor_label"].str[0].map({"H": "Human", "Q": "Macaque", "C": "Marmoset"})
    out["regions"] = {sp: {"n_region_labels": int(g["region_of_interest_label"].nunique()),
                           "regions_per_donor": {d: sorted(x["region_of_interest_label"].unique()) for d, x in g.groupby("donor_label")}}
                      for sp, g in lib.groupby("species")}
    ga = pd.read_csv(BG / "analysis/hmba_meta/gene_aligned.csv")
    sym = set(ga["gene_symbol"].astype(str))
    ov = {}
    for pair in ("human_macaque", "human_marmoset"):
        o = pd.read_csv(ORTHO / f"{pair}_one2one_ens115.csv.gz")
        ov[pair] = len(sym & set(o["human_gene_name"].dropna()))
    out["aligned_genes"] = {"n": int(len(ga)), "id_type": ga["gene_identifier"].str.split(":").str[0].unique().tolist(),
                            "human_symbol_in_ens115_one2one": ov}
    return out


# ------------------------------------------------------------------------------------------ B
def jorstad():
    out = {}
    coll = requests.get(CXG_API, timeout=120).json()
    out["cellxgene"] = {"collection_id": coll["collection_id"], "collection_version_id": coll["collection_version_id"],
                        "name": coll["name"], "doi": coll["doi"], "revised_at": coll["revised_at"],
                        "links": [x["link_url"] for x in coll["links"]], "datasets": []}
    for d in coll["datasets"]:
        url = [a["url"] for a in d["assets"] if a["filetype"] == "H5AD"][0]
        rec = {"dataset_id": d["dataset_id"], "dataset_version_id": d["dataset_version_id"], "title": d["title"],
               "organism": [o["label"] for o in d["organism"]], "cells": d["cell_count"], "donors": sorted(d["donor_id"]),
               "n_donors": len(d["donor_id"]), "assays": [a["label"] for a in d["assay"]], "h5ad_bytes": [a["filesize"] for a in d["assets"] if a["filetype"] == "H5AD"][0],
               "raw_data_location": d.get("raw_data_location"), "features": d["feature_count"], "schema": d["schema_version"]}
        with fsspec.filesystem("http").open(url, "rb", cache_type="blockcache", block_size=2 ** 20) as fo, h5py.File(fo, "r") as f:
            obs = f["obs"]
            rec["obs_columns"] = list(obs.attrs["column-order"])
            rec["label_levels"] = {c: int(obs[c]["categories"].shape[0]) for c in ("Neighborhood", "Subclass", "CrossSpeciesCluster", "Cluster")
                                   if c in obs and isinstance(obs[c], h5py.Group)}
        out["cellxgene"]["datasets"].append(rec)
    out["cellxgene"]["organisms"] = sorted({o for r in out["cellxgene"]["datasets"] for o in r["organism"]})
    listing = requests.get(NEMO, timeout=120).text
    files = {m[0]: m[2] for m in re.findall(r'href="([^"?/][^"]*)">[^<]*</a>(?:</td><td[^>]*>)?\s*'
                                             r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2})\s*(?:</td><td[^>]*>)?\s*([0-9.]+[KMG]?)', listing)}
    assert files, "NeMO listing not parsed"
    exact = {f: int(requests.head(NEMO + f, timeout=120, allow_redirects=True).headers["Content-Length"])
             for f in files if f.endswith("_mat.RDS")}              # HEAD only: sizes, no download
    out["nemo"] = {"url": NEMO, "files_listed": files, "mat_rds_bytes": exact, "mat_rds_total_bytes": sum(exact.values())}
    meta = {}
    for sp in NEMO_SPECIES:
        rds = get(f"{NEMO}{sp}_meta.RDS", CACHE / f"nemo_{sp}_meta.RDS")
        csv = CACHE / f"nemo_{sp}_meta.csv"
        if not csv.exists():
            cols = 'c("donor","tech","dataset","cross_species_cluster","subclass","cluster")'
            subprocess.run(["Rscript", "-e", f'm <- as.data.frame(readRDS("{rds}")); write.csv(m[, {cols}], "{csv}", row.names=FALSE)'], check=True)
        meta[sp] = pd.read_csv(csv, low_memory=False)
    orth = get(f"{NEMO}orthologous_genes.RDS", CACHE / "nemo_orthologous_genes.RDS")
    ocsv = CACHE / "nemo_orthologous_genes.csv"
    if not ocsv.exists():
        subprocess.run(["Rscript", "-e", f'write.csv(readRDS("{orth}"), "{ocsv}", row.names=FALSE)'], check=True)
    ogenes = pd.read_csv(ocsv)
    per = {}
    for sp, m in meta.items():
        tenx = m[m["tech"].str.lower().isin(TENX)]
        per[sp] = {"cells": int(len(m)), "donors": int(m["donor"].nunique()), "cells_10x": int(len(tenx)),
                   "donors_10x": int(tenx["donor"].nunique()),
                   "tech_by_donor": {d: g["tech"].value_counts().to_dict() for d, g in m.groupby("donor")},
                   "levels": {c: int(m[c].nunique()) for c in ("subclass", "cross_species_cluster", "cluster")}}
        if sp == "human":
            per[sp]["dataset_by_donor_10x"] = {d: g["dataset"].value_counts().to_dict() for d, g in tenx.groupby("donor")}
    out["nemo"]["species"] = per
    tabs = {sp: pd.crosstab(m.loc[m["tech"].str.lower().isin(TENX), "cross_species_cluster"],
                            m.loc[m["tech"].str.lower().isin(TENX), "donor"]) for sp, m in meta.items()}
    csc = sorted(set.intersection(*[set(t.index) for t in tabs.values()]))
    tot = pd.DataFrame({sp: tabs[sp].sum(axis=1).reindex(csc).fillna(0) for sp in NEMO_SPECIES})
    out["consensus_types"] = {"cross_species_cluster_in_all_five": len(csc),
                              "with_10x_total_ge": {str(t): int((tot.min(axis=1) >= t).sum()) for t in (50, 100, 250, 500)}}
    shared100 = list(tot.index[tot.min(axis=1) >= 100])
    out["donor_halves_10x_on_all_57"] = {sp: split_summary(tabs[sp].reindex(csc).fillna(0).astype(int)) for sp in NEMO_SPECIES}
    out["G1_human_10x_on_types_ge100_in_all_five"] = {"types": len(shared100), **split_summary(tabs["human"].reindex(shared100).fillna(0).astype(int), (50, 100))}
    g4 = {}
    for thr in (25, 50, 100):
        ok = {sp: pass_matrix(tabs[sp].reindex(shared100).fillna(0).astype(int), thr)[0] for sp in NEMO_SPECIES}
        every = [t for i, t in enumerate(shared100) if all(ok[sp][i].all() for sp in NEMO_SPECIES)]
        some = [t for i, t in enumerate(shared100) if all(ok[sp][i].any() for sp in NEMO_SPECIES)]
        g4[f"min{thr}"] = {"types_pass_every_partition_every_species": len(every), "types_pass_some_partition_every_species": len(some)}
    out["G4_fixed_set_from_types_ge100_in_all_five"] = g4
    pairs = [("human", "rhesus"), ("chimp", "rhesus"), ("gorilla", "rhesus"), ("human", "marmoset"), ("chimp", "marmoset"),
             ("gorilla", "marmoset"), ("rhesus", "marmoset")]
    out["G2_pairs_types_ge100_both"] = {f"{a}-{b}": int(((tot[a] >= 100) & (tot[b] >= 100)).sum()) for a, b in pairs}
    out["G2_trio_types_ge100"] = {"rhesus_arm": int((tot[["human", "chimp", "gorilla", "rhesus"]].min(axis=1) >= 100).sum()),
                                  "marmoset_arm": int((tot[["human", "chimp", "gorilla", "marmoset"]].min(axis=1) >= 100).sum())}
    out["authors_ortholog_table"] = {"rows": int(len(ogenes)), "columns": list(ogenes.columns),
                                     "rows_same_symbol_all_five": int((ogenes.nunique(axis=1) == 1).sum())}
    five = pd.read_csv(ORTHO / "five_primate_one2one_ens115.csv.gz")
    hc = pd.read_csv(ORTHO / "human_chimp_one2one_ens115.csv.gz")
    five_sym = set(hc.loc[hc["human_ensembl_id"].isin(five["human_ensembl_id"]), "human_gene_name"].dropna())
    out["authors_ortholog_table"]["human_symbol_in_ens115_five_primate"] = len(set(ogenes["human_symbol"]) & five_sym)
    return out


def main():
    res = {"A_hmba": hmba("--md5" in sys.argv), "B_jorstad": jorstad()}
    json.dump(res, open(HERE / "prep0_feasibility.json", "w"), indent=1, default=str)
    a, b = res["A_hmba"], res["B_jorstad"]
    print(json.dumps({"hmba_species": a["species"], "hmba_matched": a["matched_types"], "G1_hmba": a["G1_human_greedy_to_20_partitions"],
                      "G5": a["G5_fixed_set_human20_macaque10"], "cxg_organisms": b["cellxgene"]["organisms"],
                      "consensus": b["consensus_types"], "G1_mtg": b["G1_human_10x_on_types_ge100_in_all_five"],
                      "G4": b["G4_fixed_set_from_types_ge100_in_all_five"], "G2": b["G2_pairs_types_ge100_both"]}, indent=1, default=str))


if __name__ == "__main__":
    main()
