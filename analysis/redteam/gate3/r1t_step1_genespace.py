"""Gate 3, R1-T step 1: species, gene space and recovery (IMPLEMENTATION_NOTES.md, R1-T).

Species: the 12 Ensembl 115 mammals. Ten have processed per-cell counts in GEO GSE237215's subseries (human,
marmoset, tree shrew, deer mouse, squirrel, ferret, pig, sheep, cow, opossum). The cynomolgus and mouse originals
have none on GEO (GSE118480, GSE137400: raw reads only; GSE81905: aligned BAMs only); their processed matrices are
on Single Cell Portal studies that need an account, which the rulings exclude. They are recorded as dropped.

Gene space: the 7,219 human genes one-to-one in every other Hahn Ensembl species with pairwise agreement, rebuilt
from the cached Ensembl 115 tables by prep0_orthologs.py's own one2one() and intersection rule.
Bridge: a GEO row maps to a species Ensembl 115 gene if it equals that gene's stable ID; otherwise by gene name
(case-insensitive; a name shared by two genes of the species is dropped); the gene maps to its human one-to-one
partner. Rows mapping to the same human gene are summed. Recovery = share of the 7,219 found; retained if >= 0.85.

The GEO CSVs (genes x cells) are converted once to sparse cells x genes matrices under data/redteam_gate3/r1t/mat/.

Outputs: r1t_step1_genespace.json and r1t_genespace_7219.csv (the human Ensembl IDs), next to this script.

Usage (repo root):  python analysis/redteam/gate3/r1t_step1_genespace.py
"""
import contextlib, gzip, importlib.util, io, itertools, json, time
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.sparse as sp

HERE = Path(__file__).resolve().parent
GEO = Path("data/redteam_gate3/r1t/geo")
MAT = Path("data/redteam_gate3/r1t/mat")
FILES = {"human": ["GSE237204_Human_count_mat_1.csv.gz", "GSE237204_Human_count_mat_2.csv.gz", "GSE237204_Human_count_mat_3.csv.gz",
                   "GSE237204_Human_count_mat_4.csv.gz"],
         "marmoset": ["GSE237206_Marmoset_count_mat.csv.gz"], "treeshrew": ["GSE237213_Tree_shrew_count_mat.csv.gz"],
         "deermouse": ["GSE237208_Peromyscus_count_mat.csv.gz"], "squirrel": ["GSE237212_Squirrel_count_mat.csv.gz"],
         "ferret": ["GSE237203_Ferret_count_mat.csv.gz"], "pig": ["GSE237209_Pig_count_mat.csv.gz"],
         "sheep": ["GSE237211_Sheep_count_mat.csv.gz"], "cow": ["GSE237202_Cow_count_mat.csv.gz"],
         "opossum": ["GSE237207_Opossum_count_mat.csv.gz"]}
DROPPED = {"cynomolgus": "GEO GSE118480 holds raw reads only; the processed matrix is on SCP212 (account needed)",
           "mouse": "GEO GSE137400 (RGC) holds raw reads only and GSE81905 (BC) aligned BAMs only; processed matrices are on "
                    "SCP509 and SCP3 (account needed)"}


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()):
        s.loader.exec_module(m)
    return m


po = load("po", HERE / "prep0_orthologs.py")


def csv_to_sparse(files, out):
    """genes x cells CSVs -> cells x genes CSR (int32), gene and cell names; cached."""
    if out.exists():
        z = np.load(out, allow_pickle=True)
        return sp.csr_matrix((z["data"], z["indices"], z["indptr"]), shape=tuple(z["shape"])), list(z["genes"]), list(z["cells"])
    blocks, genes, cells = [], None, []
    for fn in files:
        with gzip.open(GEO / fn, "rt") as fh:
            header = fh.readline().rstrip("\n").split(",")
        cols = [c.strip('"') for c in header[1:]]
        rows, parts = [], []
        for ch in pd.read_csv(GEO / fn, index_col=0, chunksize=500, dtype={c: np.int32 for c in cols}):
            rows += [str(x).strip('"') for x in ch.index]
            parts.append(sp.csr_matrix(ch.values))
        M = sp.vstack(parts).T.tocsr()                 # cells x genes
        if genes is None:
            genes = rows
        assert rows == genes, "the parts of a species' matrix differ in gene order"
        blocks.append(M)
        cells += cols
    X = sp.vstack(blocks).tocsr()
    X.sort_indices()
    MAT.mkdir(parents=True, exist_ok=True)
    np.savez(out, data=X.data, indices=X.indices, indptr=X.indptr, shape=np.array(X.shape), genes=np.array(genes, dtype=object),
             cells=np.array(cells, dtype=object))
    return X, genes, cells


def genespace():
    sps = po.SERIES["hahn2023_retina"]
    others = [s for s in sps if s != "human"]
    tabs = {}
    for a, b in itertools.combinations(sps, 2):
        a, b = sorted((a, b), key=po.ORDER.index)
        tabs[(a, b)], _ = po.one2one(a, b)
    maps = {s: tabs[("human", s)].set_index("human_ensembl_id")[f"{s}_ensembl_id"] for s in others}
    anchored = set.intersection(*[set(m.index) for m in maps.values()])
    keep = set(anchored)
    for x, y in itertools.combinations(others, 2):
        a, b = sorted((x, y), key=po.ORDER.index)
        ok = set(zip(tabs[(a, b)][f"{a}_ensembl_id"], tabs[(a, b)][f"{b}_ensembl_id"]))
        keep = {g for g in keep if (maps[a][g], maps[b][g]) in ok}
    return sorted(keep)


def name_tables():
    """Per species: Ensembl ID -> human ID and unique lower-case name -> human ID, from the human-species tables."""
    out = {}
    for s in ("marmoset", "treeshrew", "deermouse", "squirrel", "ferret", "pig", "sheep", "cow", "opossum"):
        if ("human", s) in po.GATE2:
            t = pd.read_csv(po.G2 / "orthologs" / f"{po.GATE2[('human', s)]}_one2one_ens115.csv.gz", dtype=str)
            t = t.rename(columns={f"{po.G2NAME[s]}_ensembl_id": f"{s}_ensembl_id", f"{po.G2NAME[s]}_gene_name": f"{s}_gene_name"})
        else:
            t = pd.read_csv(po.OUT / f"human_{s}_one2one_ens115.csv.gz", dtype=str)
        id2h = dict(zip(t[f"{s}_ensembl_id"], t["human_ensembl_id"]))
        nm = t[[f"{s}_gene_name", "human_ensembl_id"]].dropna()
        nm = nm.assign(key=nm[f"{s}_gene_name"].str.lower())
        dup = nm["key"].duplicated(keep=False)
        out[s] = {"id": id2h, "name": dict(zip(nm.loc[~dup, "key"], nm.loc[~dup, "human_ensembl_id"])), "n_dup_names": int(dup.sum())}
    t = pd.read_csv(po.G2 / "orthologs" / "human_mouse_one2one_ens115.csv.gz", dtype=str)   # human IDs and names
    raw = pd.read_csv(po.G2 / "orthologs" / "human_mouse_biomart_raw_ens115.tsv.gz", sep="\t", dtype=str)
    hn = raw[["Gene stable ID", "Gene name"]].dropna().drop_duplicates()
    hn = hn.assign(key=hn["Gene name"].str.lower())
    dup = hn["key"].duplicated(keep=False)
    out["human"] = {"id": {g: g for g in raw["Gene stable ID"].unique()}, "name": dict(zip(hn.loc[~dup, "key"], hn.loc[~dup, "Gene stable ID"])),
                    "n_dup_names": int(dup.sum())}
    return out


def main():
    t0 = time.time()
    space = genespace()
    assert len(space) == json.load(open(HERE / "prep0_orthologs.json"))["series_intersections"]["hahn2023_retina"]["all_pairs_consistent"]
    pd.DataFrame({"human_ensembl_id": space}).to_csv(HERE / "r1t_genespace_7219.csv", index=False)
    S = set(space)
    nt = name_tables()
    res = {"n_genespace": len(space), "dropped_species": DROPPED, "species": {}}
    for s, files in FILES.items():
        X, genes, cells = csv_to_sparse(files, MAT / f"{s}.npz")
        by_id = by_name = 0
        mapping = {}
        for i, g in enumerate(genes):
            h = nt[s]["id"].get(g)
            if h is not None:
                by_id += 1
            else:
                h = nt[s]["name"].get(g.lower())
                by_name += h is not None
            if h is not None and h in S:
                mapping.setdefault(h, []).append(i)
        rec = {"cells": int(X.shape[0]), "geo_rows": len(genes), "rows_mapped_by_id": by_id, "rows_mapped_by_name": by_name,
               "genespace_recovered": len(mapping), "recovery": len(mapping) / len(space), "rows_merged": int(sum(len(v) - 1 for v in mapping.values())),
               "retained": bool(len(mapping) / len(space) >= 0.85), "names_dropped_as_ambiguous": nt[s]["n_dup_names"], "files": files}
        res["species"][s] = rec
        # save the species' matrix in the recovered 7,219 space (summed rows), for steps 3-6
        order = [h for h in space if h in mapping]
        cols = []
        for h in order:
            idx = mapping[h]
            cols.append(X[:, idx].sum(axis=1) if len(idx) > 1 else X[:, idx[0]])
        Y = sp.csr_matrix(sp.hstack([sp.csr_matrix(c) for c in cols]))
        np.savez(MAT / f"{s}_space.npz", data=Y.data, indices=Y.indices, indptr=Y.indptr, shape=np.array(Y.shape),
                 genes=np.array(order, dtype=object), cells=np.array(cells, dtype=object))
        print(f"{s:10s} cells {X.shape[0]:>7,}  rows {len(genes):>6,}  recovered {len(mapping):>5,} ({rec['recovery']:.3f})  "
              f"retained {rec['retained']}  [{time.time() - t0:.0f}s]", flush=True)
    res["runtime_sec"] = round(time.time() - t0, 1)
    json.dump(res, open(HERE / "r1t_step1_genespace.json", "w"), indent=1)


if __name__ == "__main__":
    main()
