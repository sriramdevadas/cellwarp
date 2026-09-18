"""Gate 2, Step 0C: Ensembl BioMart one-to-one ortholog tables for every species pair Gate 2 needs.

Release pinned to Ensembl 115, served by the archive host sep2025.archive.ensembl.org: the same
release as the repo's human-mouse and human-macaque tables (DATA_SOURCES.md). The live site
serves 116 at the time of writing, so the live host is not used.

Pairs: human-chimp, human-gorilla, human-macaque, human-marmoset, macaque-marmoset, human-mouse.
Each query is the first species' gene dataset with the second species' homolog attributes, the
same form as the repo's human-mouse and human-lemur queries. Each table keeps
orthology_type == "ortholog_one2one". It is then de-duplicated on the first species' ID and then
the second's, as src/cellwarp filter_to_shared_orthologs does. Species: Pan troglodytes, Gorilla
gorilla gorilla, Macaca mulatta, Callithrix jacchus, Mus musculus.

The five-primate intersection is reported two ways:
  human-anchored   human genes with a 1:1 partner in all four other primates
  consistent       those whose macaque and marmoset partners are also each other's 1:1 partner
                   in the macaque-marmoset table

Outputs, next to this script: orthologs/<pair>_one2one_ens115.csv.gz, one per pair, the raw BioMart
return as orthologs/<pair>_biomart_raw_ens115.tsv.gz, and prep0_orthologs.json (host, release,
access date, row counts). The human-mouse table must equal data/phase1/orthologs_human_mouse.csv
(release 115, accessed 2026-03-12) pair for pair; the script asserts it.

Usage (repo root):  python analysis/redteam/gate2/prep0_orthologs.py
"""
import datetime, gzip, io, json, time
from pathlib import Path

import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
OUT = HERE / "orthologs"
HOST = "https://sep2025.archive.ensembl.org/biomart/martservice"
RELEASE = 115
PAIRS = [("hsapiens", "ptroglodytes"), ("hsapiens", "ggorilla"), ("hsapiens", "mmulatta"),
         ("hsapiens", "cjacchus"), ("mmulatta", "cjacchus"), ("hsapiens", "mmusculus")]
GZ = {"method": "gzip", "mtime": 0}   # byte-reproducible gzip
NAMES = {"hsapiens": "human", "ptroglodytes": "chimp", "ggorilla": "gorilla", "mmulatta": "macaque",
         "cjacchus": "marmoset", "mmusculus": "mouse"}

XML = """<?xml version="1.0" encoding="UTF-8"?><!DOCTYPE Query>
<Query virtualSchemaName="default" formatter="TSV" header="1" uniqueRows="1" count="" datasetConfigVersion="0.6">
<Dataset name="{a}_gene_ensembl" interface="default">
<Attribute name="ensembl_gene_id"/><Attribute name="external_gene_name"/>
<Attribute name="{b}_homolog_ensembl_gene"/><Attribute name="{b}_homolog_associated_gene_name"/>
<Attribute name="{b}_homolog_orthology_type"/><Attribute name="{b}_homolog_orthology_confidence"/>
</Dataset></Query>"""


def registry_release():
    r = requests.get(HOST, params={"type": "registry"}, timeout=300)
    r.raise_for_status()
    return [ln.split('displayName="')[1].split('"')[0] for ln in r.text.splitlines() if 'displayName="Ensembl Genes' in ln]


def fetch(a, b, tries=4):
    for k in range(tries):
        try:
            r = requests.get(HOST, params={"query": XML.format(a=a, b=b)}, timeout=1200)
            r.raise_for_status()
            txt = r.text
            if txt.startswith("Query ERROR") or "ERROR" in txt[:200]:
                raise RuntimeError(txt[:500])
            df = pd.read_csv(io.StringIO(txt), sep="\t", dtype=str)
            if len(df) < 1000:
                raise RuntimeError(f"suspiciously short return: {len(df)} rows")
            return df, txt
        except Exception as e:  # BioMart drops long queries intermittently; retry the same query
            print(f"  {a}-{b} attempt {k + 1} failed: {e}", flush=True)
            time.sleep(20 * (k + 1))
    raise RuntimeError(f"{a}-{b}: BioMart query failed {tries} times")


def main():
    OUT.mkdir(exist_ok=True)
    genes_label = registry_release()
    assert any(f"Ensembl Genes {RELEASE}" == g for g in genes_label), genes_label
    res = {"host": HOST, "ensembl_release": RELEASE, "registry_display_names": genes_label,
           "accessed": datetime.date.today().isoformat(), "pairs": {}}
    one = {}
    for a, b in PAIRS:
        t0 = time.time()
        df, txt = fetch(a, b)
        tag = f"{NAMES[a]}_{NAMES[b]}"
        with gzip.GzipFile(OUT / f"{tag}_biomart_raw_ens{RELEASE}.tsv.gz", "wb", mtime=0) as g:
            g.write(txt.encode())
        df.columns = [f"{NAMES[a]}_ensembl_id", f"{NAMES[a]}_gene_name", f"{NAMES[b]}_ensembl_id",
                      f"{NAMES[b]}_gene_name", "orthology_type", "orthology_confidence"]
        o = df[df["orthology_type"] == "ortholog_one2one"].dropna(subset=[f"{NAMES[b]}_ensembl_id"])
        n_one2one_rows = len(o)
        o = o.drop_duplicates(subset=[f"{NAMES[a]}_ensembl_id"]).drop_duplicates(subset=[f"{NAMES[b]}_ensembl_id"])
        o = o.sort_values(f"{NAMES[a]}_ensembl_id").reset_index(drop=True)
        o.to_csv(OUT / f"{tag}_one2one_ens{RELEASE}.csv.gz", index=False, compression=GZ)
        one[(a, b)] = o
        res["pairs"][tag] = {"query_dataset": f"{a}_gene_ensembl", "homolog_prefix": b,
                             "raw_rows": int(len(df)), "one2one_rows": int(n_one2one_rows),
                             "one2one_after_dedup": int(len(o)),
                             "high_confidence_one2one": int((o["orthology_confidence"] == "1").sum()),
                             "seconds": round(time.time() - t0, 1)}
        print(f"{tag}: raw {len(df):,}, one2one {n_one2one_rows:,}, after de-dup {len(o):,} "
              f"[{time.time() - t0:.0f}s]", flush=True)
    # five-primate intersection
    h = {NAMES[b]: one[("hsapiens", b)].set_index("human_ensembl_id")[f"{NAMES[b]}_ensembl_id"]
         for b in ("ptroglodytes", "ggorilla", "mmulatta", "cjacchus")}
    anchored = set.intersection(*[set(s.index) for s in h.values()])
    mm = one[("mmulatta", "cjacchus")]
    mm_pairs = set(zip(mm["macaque_ensembl_id"], mm["marmoset_ensembl_id"]))
    consistent = {g for g in anchored if (h["macaque"][g], h["marmoset"][g]) in mm_pairs}
    five = pd.DataFrame({"human_ensembl_id": sorted(anchored)})
    for sp, s in h.items():
        five[f"{sp}_ensembl_id"] = five["human_ensembl_id"].map(s)
    five["macaque_marmoset_consistent"] = five["human_ensembl_id"].isin(consistent)
    five.to_csv(OUT / f"five_primate_one2one_ens{RELEASE}.csv.gz", index=False, compression=GZ)
    res["five_primate_intersection"] = {"human_anchored": len(anchored), "consistent_with_macaque_marmoset": len(consistent)}
    hm_mouse = set(one[("hsapiens", "mmusculus")]["human_ensembl_id"])
    res["five_primate_and_mouse"] = {"human_anchored": len(anchored & hm_mouse), "consistent": len(consistent & hm_mouse)}
    repo = pd.read_csv("data/phase1/orthologs_human_mouse.csv")
    got = one[("hsapiens", "mmusculus")]
    same = set(zip(repo["human_ensembl_id"], repo["mouse_ensembl_id"])) == set(zip(got["human_ensembl_id"], got["mouse_ensembl_id"]))
    res["human_mouse_equals_repo_table"] = bool(same)
    assert same, "release-115 human-mouse 1:1 table differs from data/phase1/orthologs_human_mouse.csv"
    json.dump(res, open(HERE / "prep0_orthologs.json", "w"), indent=2)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
