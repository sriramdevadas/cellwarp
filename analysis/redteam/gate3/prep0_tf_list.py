"""Gate 3, Step 0: the transcription-factor list for R5c (v), fixed before any rate is computed.

Source: Lambert et al. 2018, "The Human Transcription Factors", Cell 172:650-665, database v1.01
(humantfs.ccbr.utoronto.ca/download/v_1.01/): DatabaseExtract_v_1.01.csv (2,765 candidates with the
curators' "Is TF?" call) and TF_names_v_1.01.txt (the 1,639 accepted TFs). The list is the extract's
rows with "Is TF?" == "Yes"; the script asserts that they are the 1,639 names of TF_names_v_1.01.txt.

Mapping into each dataset's gene space, by a fixed rule (identifiers first, symbols only as a fallback):
  - Resolve each Lambert Ensembl gene ID to its Ensembl 115 human gene name, from Gate 2's raw
    human-mouse BioMart return, which lists every Ensembl 115 human gene. IDs no longer in Ensembl 115
    keep Lambert's HGNC symbol.
  - Jorstad (11,292 genes keyed by human symbol, each the Ensembl 115 name of a gene in the five-primate
    one-to-one set): a gene is a TF if its symbol is the resolved name of a Lambert TF.
  - HMBA (16,630 genes keyed by NCBI Gene ID and human symbol): a gene is a TF if its NCBI Gene ID is a
    Lambert TF's EntrezGene ID; for a TF whose EntrezGene ID is missing, by resolved name.
  - R1 dataset: by human Ensembl gene ID, the key of the Ensembl 115 ortholog tables, once a series is
    approved.
The symbol-only route (HGNC symbol against the dataset's symbols) is also counted, as a check on the rule.

Outputs, committed next to this script:
  r5c_tf_list_lambert2018.csv   the 1,639 TFs: Ensembl ID, HGNC symbol, DBD, EntrezGene ID, resolved Ensembl 115
                                name, and whether the ID is in Ensembl 115
  r5c_tf_genes_by_dataset.json  each dataset's TF genes under the rule, with counts and source hashes

Usage (repo root):  python analysis/redteam/gate3/prep0_tf_list.py
"""
import hashlib, json
from pathlib import Path

import anndata as ad
import numpy as np
import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
CACHE = Path("data/redteam_gate3/step0/tf")
BASE = "http://humantfs.ccbr.utoronto.ca/download/v_1.01/"
FILES = ("DatabaseExtract_v_1.01.csv", "TF_names_v_1.01.txt")


def fetch(name):
    p = CACHE / name
    if not p.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        r = requests.get(BASE + name, timeout=300)
        r.raise_for_status()
        p.write_bytes(r.content)
    return p


def main():
    paths = {n: fetch(n) for n in FILES}
    ext = pd.read_csv(paths["DatabaseExtract_v_1.01.csv"], dtype=str)
    names = [x.strip() for x in paths["TF_names_v_1.01.txt"].read_text().split("\n") if x.strip()]
    tf = ext[ext["Is TF?"] == "Yes"].copy()
    tf["HGNC symbol"] = tf["HGNC symbol"].str.strip()             # the extract writes one symbol as "PHF19 "
    assert len(tf) == len(names) == 1639 and set(tf["HGNC symbol"]) == set(names), (len(tf), len(names))
    raw = pd.read_csv(HERE.parent / "gate2" / "orthologs" / "human_mouse_biomart_raw_ens115.tsv.gz", sep="\t", dtype=str)
    ens = raw.drop_duplicates("Gene stable ID").set_index("Gene stable ID")["Gene name"]
    tf["in_ensembl_115"] = tf["Ensembl ID"].isin(ens.index)
    tf["ens115_gene_name"] = tf["Ensembl ID"].map(ens)
    tf["resolved_name"] = tf["ens115_gene_name"].where(tf["ens115_gene_name"].notna(), tf["HGNC symbol"])
    out = tf[["Ensembl ID", "HGNC symbol", "DBD", "EntrezGene ID", "in_ensembl_115", "ens115_gene_name", "resolved_name"]]
    out = out.rename(columns={"Ensembl ID": "ensembl_id", "HGNC symbol": "hgnc_symbol", "DBD": "dbd", "EntrezGene ID": "entrez_id"})
    out = out.sort_values("ensembl_id").reset_index(drop=True)
    out.to_csv(HERE / "r5c_tf_list_lambert2018.csv", index=False)
    resolved, hgnc = set(out["resolved_name"].dropna()), set(out["hgnc_symbol"])

    # Jorstad
    a = ad.read_h5ad("data/redteam_gate2/jorstad/human.h5ad", backed="r")
    jg = list(a.var_names)
    a.file.close()
    j_tf = sorted(g for g in jg if g in resolved)
    # HMBA
    pb = np.load("data/redteam_gate2/hmba/pseudobulk_gate2.npz", allow_pickle=True)
    hid, hsym = [str(x) for x in pb["genes_id"]], [str(x) for x in pb["genes_sym"]]
    entrez = {f"NCBIGene:{e}" for e in out["entrez_id"].dropna() if e not in ("None", "")}
    no_entrez = set(out.loc[out["entrez_id"].isna() | out["entrez_id"].isin(["None", ""]), "resolved_name"].dropna())
    h_tf = sorted(s for i, s in zip(hid, hsym) if i in entrez or s in no_entrez)
    res = {"source": {"paper": "Lambert et al. 2018, Cell 172:650-665, doi 10.1016/j.cell.2018.01.029", "database": "Human TFs v1.01",
                      "url": BASE, "sha256": {n: hashlib.sha256(p.read_bytes()).hexdigest() for n, p in paths.items()}},
           "n_tfs": int(len(out)), "ensembl_ids_in_ens115": int(out["in_ensembl_115"].sum()),
           "resolved_name_differs_from_hgnc": int((out["resolved_name"] != out["hgnc_symbol"]).sum()),
           "rule": "identifiers first (Ensembl ID resolved to its Ensembl 115 name for symbol-keyed spaces; EntrezGene ID for "
                   "NCBI-keyed spaces), symbols only where the identifier is missing",
           "datasets": {"jorstad": {"space": "11,292 human symbols (Gate 2 ruling 3)", "n_genes": len(jg), "n_tf": len(j_tf),
                                    "n_tf_symbol_only_check": int(sum(g in hgnc for g in jg)), "tf_genes": j_tf},
                        "hmba": {"space": "16,630 consortium-aligned genes (NCBI Gene ID)", "n_genes": len(hid), "n_tf": len(h_tf),
                                 "n_tf_symbol_only_check": int(sum(s in hgnc for s in hsym)), "tf_genes": h_tf},
                        "r1": {"rule": "human Ensembl gene ID in r5c_tf_list_lambert2018.csv, applied once a series is approved"}},
           "list_sha256": hashlib.sha256((HERE / "r5c_tf_list_lambert2018.csv").read_bytes()).hexdigest()}
    json.dump(res, open(HERE / "r5c_tf_genes_by_dataset.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "datasets"}, indent=1))
    print({d: {k: v for k, v in x.items() if k != "tf_genes"} for d, x in res["datasets"].items()})


if __name__ == "__main__":
    main()
