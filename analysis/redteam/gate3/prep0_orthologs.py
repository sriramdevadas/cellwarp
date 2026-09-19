"""Gate 3, Step 0: Ensembl 115 one-to-one ortholog counts for every mammalian pair of every candidate series.

Same release, host, query and filtering as gate2/prep0_orthologs.py, whose registry_release() and fetch()
are imported unmodified: the first species' gene dataset with the second species' homolog attributes,
kept where orthology_type == "ortholog_one2one", then de-duplicated on the first species' ID and then
the second's (filter_to_shared_orthologs). Pairs Gate 2 already fetched (human-chimp, human-rhesus,
human-marmoset, rhesus-marmoset, human-mouse) are read from gate2/orthologs/, not refetched.

Species, with their Ensembl 115 datasets:
  human hsapiens, chimp ptroglodytes, rhesus mmulatta, cynomolgus mfascicularis, marmoset cjacchus,
  treeshrew tbelangeri (tupBel1), mouse mmusculus, deermouse pmbairdii, squirrel itridecemlineatus,
  ferret mpfuro, pig sscrofa, sheep oaries, cow btaurus, opossum mdomestica.
Not in Ensembl 115: Rhabdomys pumilio (Hahn) and Phyllostomus discolor (Buyukkahraman); their pairs have
no Ensembl 115 count.

Series (the species each candidate retains; see prep0_series_feasibility.py):
  hahn2023_retina         human, cynomolgus, marmoset, treeshrew, mouse, deermouse, squirrel, ferret, pig,
                          sheep, cow, opossum (+ Rhabdomys, not in Ensembl)
  bakken2021_m1           human, marmoset, mouse (+ rhesus, glutamatergic neurons only)
  krienen2020_striatum    human, marmoset, ferret, mouse
  buyukkahraman2026_str   human, chimp, rhesus, marmoset, mouse, ferret (+ bat, not in Ensembl)
For each series, the human-anchored intersection is also reported: human genes with a 1:1 partner in
every other retained Ensembl species.

The tables (about 70 pairs) are written to data/redteam_gate3/step0/orthologs/ (gitignored); each table's
SHA-256 and row counts are in prep0_orthologs.json, which is committed.

Usage (repo root):  python analysis/redteam/gate3/prep0_orthologs.py
"""
import contextlib, datetime, gzip, hashlib, importlib.util, io, itertools, json, time
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
G2 = HERE.parent / "gate2"
OUT = Path("data/redteam_gate3/step0/orthologs")
OUTJ = HERE / "prep0_orthologs.json"
GZ = {"method": "gzip", "mtime": 0}


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()):
        s.loader.exec_module(m)
    return m


g2o = load("g2o", G2 / "prep0_orthologs.py")
ORDER = ["human", "chimp", "rhesus", "cynomolgus", "marmoset", "treeshrew", "mouse", "deermouse", "squirrel", "ferret",
         "pig", "sheep", "cow", "opossum"]
DS = {"human": "hsapiens", "chimp": "ptroglodytes", "rhesus": "mmulatta", "cynomolgus": "mfascicularis", "marmoset": "cjacchus",
      "treeshrew": "tbelangeri", "mouse": "mmusculus", "deermouse": "pmbairdii", "squirrel": "itridecemlineatus", "ferret": "mpfuro",
      "pig": "sscrofa", "sheep": "oaries", "cow": "btaurus", "opossum": "mdomestica"}
SERIES = {"hahn2023_retina": ["human", "cynomolgus", "marmoset", "treeshrew", "mouse", "deermouse", "squirrel", "ferret", "pig", "sheep",
                              "cow", "opossum"],
          "bakken2021_m1": ["human", "rhesus", "marmoset", "mouse"],
          "krienen2020_striatum": ["human", "marmoset", "ferret", "mouse"],
          "buyukkahraman2026_striatum": ["human", "chimp", "rhesus", "marmoset", "mouse", "ferret"]}
NOT_IN_ENSEMBL = {"hahn2023_retina": ["Rhabdomys pumilio"], "buyukkahraman2026_striatum": ["Phyllostomus discolor"]}
GATE2 = {("human", "chimp"): "human_chimp", ("human", "rhesus"): "human_macaque", ("human", "marmoset"): "human_marmoset",
         ("rhesus", "marmoset"): "macaque_marmoset", ("human", "mouse"): "human_mouse"}
G2NAME = {"human": "human", "chimp": "chimp", "rhesus": "macaque", "marmoset": "marmoset", "mouse": "mouse"}


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def pairs_needed():
    need = set()
    for sp in SERIES.values():
        for a, b in itertools.combinations(sp, 2):
            need.add(tuple(sorted((a, b), key=ORDER.index)))
    return sorted(need, key=lambda p: (ORDER.index(p[0]), ORDER.index(p[1])))


def one2one(a, b):
    """(table with columns a_id, b_id, confidence; record)."""
    ca, cb = f"{a}_ensembl_id", f"{b}_ensembl_id"
    if (a, b) in GATE2:
        f = G2 / "orthologs" / f"{GATE2[(a, b)]}_one2one_ens115.csv.gz"
        o = pd.read_csv(f, dtype=str)
        o = o.rename(columns={f"{G2NAME[a]}_ensembl_id": ca, f"{G2NAME[b]}_ensembl_id": cb})
        return o[[ca, cb, "orthology_confidence"]], {"source": f"gate2/orthologs/{f.name}", "sha256": sha256(f)}
    tab = OUT / f"{a}_{b}_one2one_ens{g2o.RELEASE}.csv.gz"
    raw = OUT / f"{a}_{b}_biomart_raw_ens{g2o.RELEASE}.tsv.gz"
    t0 = time.time()
    if not tab.exists():
        df, txt = g2o.fetch(DS[a], DS[b])
        with gzip.GzipFile(raw, "wb", mtime=0) as g:
            g.write(txt.encode())
        df.columns = [ca, f"{a}_gene_name", cb, f"{b}_gene_name", "orthology_type", "orthology_confidence"]
        o = df[df["orthology_type"] == "ortholog_one2one"].dropna(subset=[cb])
        n_rows = len(o)
        o = o.drop_duplicates(subset=[ca]).drop_duplicates(subset=[cb]).sort_values(ca).reset_index(drop=True)
        o.to_csv(tab, index=False, compression=GZ)
        extra = {"raw_rows": int(len(df)), "one2one_rows": int(n_rows)}
    else:
        extra = {}
    o = pd.read_csv(tab, dtype=str)
    return o[[ca, cb, "orthology_confidence"]], {"source": str(tab), "sha256": sha256(tab), "raw_sha256": sha256(raw) if raw.exists() else None,
                                                  "query_dataset": f"{DS[a]}_gene_ensembl", "homolog_prefix": DS[b],
                                                  "seconds": round(time.time() - t0, 1), **extra}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    labels = g2o.registry_release()
    assert any(f"Ensembl Genes {g2o.RELEASE}" == g for g in labels), labels
    res = {"host": g2o.HOST, "ensembl_release": g2o.RELEASE, "accessed": datetime.date.today().isoformat(),
           "datasets": {k: f"{v}_gene_ensembl" for k, v in DS.items()}, "not_in_ensembl_115": NOT_IN_ENSEMBL,
           "series": SERIES, "pairs": {}}
    tabs = {}
    for a, b in pairs_needed():
        o, rec = one2one(a, b)
        tabs[(a, b)] = o
        res["pairs"][f"{a}-{b}"] = {"one2one": int(len(o)), "high_confidence_one2one": int((o["orthology_confidence"] == "1").sum()), **rec}
        print(f"{a}-{b}: {len(o):,} one-to-one ({rec.get('seconds', 0)}s)", flush=True)
        json.dump(res, open(OUTJ, "w"), indent=1)
    inter = {}
    for name, sps in SERIES.items():
        others = [s for s in sps if s != "human"]
        sets = [set(tabs[("human", s)]["human_ensembl_id"]) for s in others]
        anchored = set.intersection(*sets)
        maps = {s: tabs[("human", s)].set_index("human_ensembl_id")[f"{s}_ensembl_id"] for s in others}
        consistent = set(anchored)
        for x, y in itertools.combinations(others, 2):          # every non-human pair must agree
            a, b = sorted((x, y), key=ORDER.index)
            ok = set(zip(tabs[(a, b)][f"{a}_ensembl_id"], tabs[(a, b)][f"{b}_ensembl_id"]))
            consistent = {g for g in consistent if (maps[a][g], maps[b][g]) in ok}
        inter[name] = {"species": sps, "human_anchored": len(anchored), "all_pairs_consistent": len(consistent)}
    res["series_intersections"] = inter
    json.dump(res, open(OUTJ, "w"), indent=1)
    print(json.dumps(inter, indent=1))


if __name__ == "__main__":
    main()
