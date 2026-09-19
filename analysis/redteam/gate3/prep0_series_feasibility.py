"""Gate 3, Step 0: can any candidate series serve as R1's second multi-species design?

Metadata only. No expression matrix is downloaded: the only reads of a count-matrix file are its first
line (column names), streamed until the first newline, to test whether its cells can be joined to the
public labels. Everything fetched is cached under data/redteam_gate3/step0/ and read from there on reruns.

The rule being checked (PROMPT_gate3.md, Step 0): the series is worth running only if it gives >= 4
distinct divergence times and >= 20 shared types, where a shared type is present at >= 100 cells per
half in every mammal retained. A mammal is retained if it has public per-cell counts carrying the
paper's cross-species labels and donor or sample IDs, and >= 3 donors or samples.

Cells per half. A2's primary floor splits each stratum's cells in two, so a type's guaranteed smaller
half is sum over strata of floor(n_s / 2). The strata are the finest sample unit each deposit gives
(A2 used donor x dissection):
  Hahn (SCP3480)          donor_id x biosample_id (a library: one enrichment of one retina or pool)
  Bakken (CELLxGENE)      donor_id (no library ID is deposited)
  Buyukkahraman (UCSC)    sample (one library of one donor and region)
The 100 threshold is the rule's; 50 (Gate 2's G4 minimum) is reported as context and decides nothing.

Series:
  hahn2023_retina          Hahn et al. 2023, Nature 624:415. GEO GSE237215 (counts, no labels);
                           SCP3480 (the paper's BC and RGC orthotypes, and Tommasini et al. 2026's AC
                           orthotypes, with donor and library IDs); the paper's Supplementary Tables and
                           Source Data (Europe PMC PMC10719112).
  bakken2021_m1            Bakken et al. 2021, Nature 598:111. CELLxGENE collection 367d95c0 (obs read by
                           HTTP range requests).
  krienen2020_striatum     Krienen et al. 2020, Nature 586:262. GEO GSE151761.
  buyukkahraman2026_str    Buyukkahraman et al. 2026, Nat Commun (doi 10.1038/s41467-026-73305-8). Found
                           while searching; not named in the prompt. GEO GSE293075; UCSC Cell Browser
                           mammal-striatum-evo (per-cell labels as the browser's per-field arrays).
  corrigan2025_dev         Corrigan/DeBerardine et al. 2025, Nature (doi 10.1038/s41586-025-09592-w).
                           Found while searching; developing tissue, recorded only.
Divergence times come from prep0_divergence_times.json and ortholog counts from prep0_orthologs.json,
so this script runs after both.

Output: prep0_series_feasibility.json next to this script.

Usage (repo root):  python analysis/redteam/gate3/prep0_series_feasibility.py
"""
import gzip, io, itertools, json, re, time, zipfile, zlib
from pathlib import Path

import fsspec
import h5py
import numpy as np
import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
CACHE = Path("data/redteam_gate3/step0")
OUTJ = HERE / "prep0_series_feasibility.json"
TIMES = json.load(open(HERE / "prep0_divergence_times.json"))["pairs"]
ORTH = json.load(open(HERE / "prep0_orthologs.json"))
RULE_T, CONTEXT_T, MIN_TIMES, MIN_TYPES = 100, 50, 4, 20
GEO_FTP = "https://ftp.ncbi.nlm.nih.gov/geo/series/{s}nnn/{g}/suppl/"
GEO_ACC = "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={a}&targ=self&form=text&view=quick"
SCP = "https://singlecell.broadinstitute.org/single_cell/api/v1"
UCSC = "https://cells.ucsc.edu/mammal-striatum-evo"
CXG = "https://api.cellxgene.cziscience.com/curation/v1/collections/"


# ------------------------------------------------------------------------------------------ fetching
def get(url, path, binary=True, tries=4):
    path = Path(path)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        for k in range(tries):
            try:
                r = requests.get(url, timeout=300)
                r.raise_for_status()
                path.write_bytes(r.content)
                break
            except Exception as e:
                print(f"  {url} attempt {k + 1}: {e}", flush=True)
                time.sleep(5 * (k + 1))
        else:
            raise RuntimeError(f"failed: {url}")
        time.sleep(0.4)
    return path.read_bytes() if binary else path.read_text(errors="replace")


def geo_files(gse):
    """File names and exact byte sizes (HEAD) of a GEO series' supplementary folder."""
    cache = CACHE / "geo" / f"{gse}_files.json"
    if cache.exists():
        return json.load(open(cache))
    url = GEO_FTP.format(s=gse[:-3], g=gse)
    html = requests.get(url, timeout=120).text
    names = [m for m in re.findall(r'<a href="([^"?/][^"]*)">', html) if m.startswith(gse)]   # the page also links elsewhere
    out = {n: int(requests.head(url + n, timeout=120, allow_redirects=True).headers["Content-Length"]) for n in names}
    cache.parent.mkdir(parents=True, exist_ok=True)
    json.dump(out, open(cache, "w"), indent=1)
    return out


def geo_soft(acc):
    return get(GEO_ACC.format(a=acc), CACHE / "geo" / f"{acc}.soft", binary=False).replace("\r", "")


def soft_field(txt, key):
    return [ln.split(" = ", 1)[1] for ln in txt.splitlines() if ln.startswith(f"!{key} = ")]


def geo_samples(gse):
    """Title, organism and characteristics of every sample of a series."""
    out = []
    for gsm in soft_field(geo_soft(gse), "Series_sample_id"):
        t = geo_soft(gsm)
        out.append({"gsm": gsm, "title": (soft_field(t, "Sample_title") or [""])[0],
                    "organism": (soft_field(t, "Sample_organism_ch1") or [""])[0],
                    "characteristics": soft_field(t, "Sample_characteristics_ch1")})
    return out


def header_line(url, cache, limit=64 * 2 ** 20):
    """First line of a gzipped text matrix, streamed until the first newline (no body is read)."""
    cache = Path(cache)
    if cache.exists():
        return json.load(open(cache))
    d, buf, got = zlib.decompressobj(16 + zlib.MAX_WBITS), b"", 0
    with requests.get(url, stream=True, timeout=300) as r:
        for chunk in r.iter_content(2 ** 16):
            got += len(chunk)
            buf += d.decompress(chunk)
            if buf.count(b"\n") >= 2 or got > limit:
                break
    lines = buf.split(b"\n")
    rec = {"header": lines[0].decode(errors="replace"), "second_line_start": lines[1][:120].decode(errors="replace"), "bytes_read": got}
    cache.parent.mkdir(parents=True, exist_ok=True)
    json.dump(rec, open(cache, "w"))
    return rec


# ------------------------------------------------------------------------------------------ shared logic
def t_of(a, b):
    k = f"{a}-{b}" if f"{a}-{b}" in TIMES else f"{b}-{a}"
    return float(TIMES[k]["precomputed_age"])


def times_block(species):
    pairs = {f"{a}-{b}": t_of(a, b) for a, b in itertools.combinations(species, 2)}
    return {"pairs_Ma": pairs, "distinct_times": sorted(set(pairs.values())), "n_distinct": len(set(pairs.values()))}


def orth_block(species):
    out = {}
    for a, b in itertools.combinations(species, 2):
        k = f"{a}-{b}" if f"{a}-{b}" in ORTH["pairs"] else f"{b}-{a}"
        out[f"{a}-{b}"] = ORTH["pairs"][k]["one2one"] if k in ORTH["pairs"] else None
    return out


def halves(df, strata):
    """Per (species, type): cells and the guaranteed smaller stratified half."""
    g = df.groupby(["species", "type", *strata]).size().rename("n").reset_index()
    g["h"] = g["n"] // 2
    N = g.groupby(["species", "type"])["n"].sum().unstack(0).fillna(0).astype(int)
    H = g.groupby(["species", "type"])["h"].sum().unstack(0).fillna(0).astype(int)
    return N, H


def shared(H, species, thr):
    ok = (H.reindex(columns=species).fillna(0) >= thr).all(axis=1)
    return sorted(H.index[ok])


def best_subsets(H, pool, thr, top=5):
    """Over every subset of `pool` with >= MIN_TIMES distinct times: the most shared types at thr."""
    ok = {s: set(H.index[H[s] >= thr]) for s in pool}
    best = []
    for k in range(3, len(pool) + 1):
        for sub in itertools.combinations(pool, k):
            nt = len({t_of(a, b) for a, b in itertools.combinations(sub, 2)})
            if nt < MIN_TIMES:
                continue
            best.append((len(set.intersection(*[ok[s] for s in sub])), k, nt, sub))
    best.sort(key=lambda x: (-x[0], -x[1]))
    mx = best[0][0] if best else 0
    return {"threshold": thr, "subsets_with_ge4_times": len(best), "max_shared_types": mx,
            "top": [{"shared_types": n, "n_species": k, "n_distinct_times": nt, "species": list(sub)} for n, k, nt, sub in best[:top]],
            "largest_subset_reaching_20": next(({"shared_types": n, "species": list(sub), "n_distinct_times": nt}
                                                for n, k, nt, sub in sorted(best, key=lambda x: -x[1]) if n >= MIN_TYPES), None)}


def verdict(n_times, n_types):
    return {"n_distinct_times": n_times, "shared_types_at_100": n_types,
            "qualifies": bool(n_times >= MIN_TIMES and n_types >= MIN_TYPES)}


# ------------------------------------------------------------------------------------------ Hahn 2023
HAHN_SUBSERIES = {"cow": "GSE237202", "ferret": "GSE237203", "human": "GSE237204", "lizard": "GSE237205", "marmoset": "GSE237206",
                  "opossum": "GSE237207", "deermouse": "GSE237208", "pig": "GSE237209", "rhabdomys": "GSE237210", "sheep": "GSE237211",
                  "squirrel": "GSE237212", "treeshrew": "GSE237213", "zebrafish": "GSE237214"}
HAHN_PREVIOUS = ("GSE81905", "GSE137400", "GSE152842", "GSE148077", "GSE15910", "GSE236005")
SCP_SPECIES = {"Homo sapiens": "human", "Macaca fascicularis": "cynomolgus", "Callithrix jacchus": "marmoset", "Tupaia chinensis": "treeshrew",
               "Mus musculus": "mouse", "Peromyscus maniculatus bairdii": "deermouse", "Rhabdomys pumilio": "rhabdomys",
               "Ictidomys tridecemlineatus": "squirrel", "Mustela putorius furo": "ferret", "Sus scrofa domesticus": "pig",
               "Ovis aries": "sheep", "Bos taurus": "cow", "Monodelphis domestica": "opossum", "Microcebus murinus": "mouse_lemur",
               "Rattus norvegicus": "rat", "Gallus gallus": "chicken", "Anolis sagrei": "lizard"}
HAHN_MAMMALS = ["human", "cynomolgus", "marmoset", "treeshrew", "mouse", "deermouse", "rhabdomys", "squirrel", "ferret", "pig", "sheep",
                "cow", "opossum"]
SUPP_NAME = {"Human": "human", "Cynomolgus macaque": "cynomolgus", "Marmoset": "marmoset", "Tree shrew": "treeshrew",
             "Laboratory mouse": "mouse", "Deer mouse": "deermouse", "Four-striped grass mouse": "rhabdomys",
             "Thirteen-lined ground squirrel": "squirrel", "Ferret": "ferret", "Pig": "pig", "Sheep": "sheep", "Cow": "cow",
             "Opossum": "opossum"}


def scp3480():
    study = json.loads(get(f"{SCP}/site/studies/SCP3480", CACHE / "scp" / "SCP3480_study.json"))
    frames = []
    for cl in ("BC_cluster", "AC_cluster", "RGC_cluster"):
        cols = {}
        for ann in ("orthotype", "donor_id", "biosample_id", "species__ontology_label"):
            url = f"{SCP}/studies/SCP3480/clusters/{cl}.txt?annotation_name={ann}&annotation_type=group&annotation_scope=study&subsample=all"
            d = json.loads(get(url, CACHE / "scp" / f"{cl}__{ann}.json"))["data"]
            cols.setdefault("cell", d["cells"])
            assert d["cells"] == cols["cell"]
            cols[ann] = d["annotations"]
        f = pd.DataFrame(cols)
        f["class"] = cl.split("_")[0]
        frames.append(f)
    df = pd.concat(frames, ignore_index=True).astype(str)
    assert len(df) == study["cell_count"] and df["cell"].is_unique
    df["species"] = df["species__ontology_label"].map(SCP_SPECIES)
    assert df["species"].notna().all()
    df["type"] = df["class"] + ":" + df["orthotype"]
    files = {f["name"]: f.get("upload_file_size") for f in study.get("study_files", [])}
    return df, {"accession": "SCP3480", "name": study["name"], "description": study["description"], "cell_count": study["cell_count"],
                "gene_count": study.get("gene_count"), "files_bytes": files,
                "download_requires_login": True, "note": "file downloads return HTTP 401 without a portal login; the per-cell "
                "annotations are read from the public plotting API"}


def hahn():
    out = {"paper": "Hahn et al. 2023, Nature 624:415-424, doi 10.1038/s41586-023-06638-9"}
    # GEO
    sup = geo_soft("GSE237215")
    out["geo"] = {"superseries": "GSE237215", "superseries_samples": len(soft_field(sup, "Series_sample_id")),
                  "subseries": {}, "previously_published_series_named_in_paper": {}}
    for sp, g in HAHN_SUBSERIES.items():
        t = geo_soft(g)
        out["geo"]["subseries"][sp] = {"gse": g, "title": soft_field(t, "Series_title")[0], "samples": len(soft_field(t, "Series_sample_id")),
                                       "files_bytes": geo_files(g)}
    for g in HAHN_PREVIOUS:
        t = geo_soft(g)
        out["geo"]["previously_published_series_named_in_paper"][g] = (soft_field(t, "Series_title") or ["(no such series)"])[0]
    out["geo"]["per_cell_labels_in_geo"] = False
    out["geo"]["count_matrix_total_bytes_mammals"] = int(sum(b for sp, r in out["geo"]["subseries"].items()
                                                             if sp in HAHN_MAMMALS for b in r["files_bytes"].values()))
    # labels
    df, scp = scp3480()
    out["scp3480"] = scp
    # paper's supplementary tables and Source Data
    z = get("https://www.ebi.ac.uk/europepmc/webservices/rest/PMC10719112/supplementaryFiles", CACHE / "papers" / "PMC10719112_supp.zip")
    zf = zipfile.ZipFile(io.BytesIO(z))
    x = lambda n, **k: pd.read_excel(io.BytesIO(zf.read(n)), **k)                      # noqa: E731
    st1 = x("41586_2023_6638_MOESM3_ESM.xlsx")
    st1 = st1[st1["Common Name"].isin(SUPP_NAME)].set_index("Common Name")
    full = {SUPP_NAME[k]: {c: int(v[c]) for c in ("RGC", "BP", "AC", "HC", "PR", "MG", "Total Annotated")} for k, v in st1.iterrows()}
    refs = x("41586_2023_6638_MOESM7_ESM.xlsx")
    refs = {SUPP_NAME.get(r["Common Name"], r["Common Name"]): f'{r["Reference Genome Assembly"]} ({r["Source"]})' for _, r in refs.iterrows()}
    src = {}
    for cls, fn, sheet, col in (("BC", "41586_2023_6638_MOESM9_ESM.xlsx", "Fig3abc", "OrthoType"),
                                ("RGC", "41586_2023_6638_MOESM10_ESM.xlsx", "Fig4ab", "OT")):
        s = x(fn, sheet_name=sheet, dtype=str)
        s["cell"] = s["Cell"].str.split(";", n=1).str[1]
        mine = df[df["class"] == cls].set_index("cell")["orthotype"]
        common = s["cell"][s["cell"].isin(mine.index)]
        src[cls] = {"source_data_cells": int(len(s)), "scp_cells": int(len(mine)), "shared": int(len(common)),
                    "label_agreement_on_shared": float((s.set_index("cell").loc[common, col].values == mine.loc[common].values).mean()),
                    "source_only_by_species": s.loc[~s["cell"].isin(mine.index), "species"].value_counts().to_dict()}
    out["paper_tables"] = {"supp_table_1_annotated_cells_per_class": full, "supp_table_5_reference_genomes": refs,
                           "source_data_vs_scp3480": src,
                           "downsampling_stated_in_methods": "within each species, each cluster downsampled to no more than 200 cells "
                                                             "before integration; the resulting clusters were called orthotypes"}
    # per species
    mam = df[df["species"].isin(HAHN_MAMMALS + ["mouse_lemur", "rat"])]
    per = {}
    for sp, g in mam.groupby("species"):
        per[sp] = {"donors": int(g["donor_id"].nunique()), "biosamples": int(g["biosample_id"].nunique()),
                   "labelled_cells_by_class": g["class"].value_counts().to_dict(), "labelled_cells": int(len(g)),
                   "full_annotated_cells_supp_t1": full.get(sp), "reference_genome": refs.get(sp),
                   "ge3_donors_or_samples": bool(g["donor_id"].nunique() >= 3 or g["biosample_id"].nunique() >= 3),
                   "hahn_species": sp in HAHN_MAMMALS, "in_ensembl_115": sp not in ("rhabdomys",)}
    out["per_species"] = per
    # can GEO counts be joined to the labels?
    join = {}
    for sp in HAHN_MAMMALS:
        if sp not in HAHN_SUBSERIES:
            join[sp] = {"note": "previously published data; not in a Hahn subseries"}
            continue
        g = HAHN_SUBSERIES[sp]
        cols, first = set(), None
        for fn in sorted(n for n in out["geo"]["subseries"][sp]["files_bytes"] if n.endswith(".csv.gz")):
            h = header_line(GEO_FTP.format(s=g[:-3], g=g) + fn, CACHE / "geo" / "headers" / f"{fn}.json")
            cols |= {c.strip('"') for c in h["header"].split(",")[1:]}
            first = first or h["second_line_start"].split(",")[0]
        lab = mam.loc[mam["species"] == sp, "cell"]
        join[sp] = {"geo_matrix_cells": len(cols), "labelled_cells": int(len(lab)), "labelled_cells_found_in_geo": int(lab.isin(cols).sum()),
                    "fraction_found": float(lab.isin(cols).mean()), "first_gene_id": first}
    out["geo_join"] = join
    # halves and shared types
    N, H = halves(mam, ["donor_id", "biosample_id"])
    hahn_types = [t for t in H.index if t.startswith(("BC:", "RGC:"))]
    retained = [s for s in HAHN_MAMMALS if per[s]["ge3_donors_or_samples"]]
    ens = [s for s in retained if per[s]["in_ensembl_115"]]
    res = {}
    for lab, types in (("hahn_bc_rgc", hahn_types), ("with_tommasini_ac", list(H.index))):
        Ht = H.loc[types]
        blk = {"n_types_labelled": len(types)}
        for nm, sps in (("retained_13", retained), ("retained_in_ensembl_12", ens)):
            blk[nm] = {"species": sps, **{f"shared_at_{t}": shared(Ht, sps, t) for t in (RULE_T, CONTEXT_T)},
                       "species_passing_per_type_at_100": {t: int((Ht.loc[t, sps] >= RULE_T).sum()) for t in types}}
        blk["best_subsets"] = {str(t): best_subsets(Ht[retained], retained, t) for t in (RULE_T, CONTEXT_T)}
        blk["best_subsets_ensembl_only"] = {str(t): best_subsets(Ht[ens], ens, t) for t in (RULE_T, CONTEXT_T)}
        res[lab] = blk
    out["shared_types"] = res
    out["cells_per_type"] = {"n": N.loc[:, [c for c in N.columns if c in HAHN_MAMMALS]].to_dict(),
                             "guaranteed_half": H.loc[:, [c for c in H.columns if c in HAHN_MAMMALS]].to_dict()}
    out["times"] = times_block(retained)
    out["orthologs_ens115"] = orth_block(ens)
    out["orthologs_ens115_intersection"] = ORTH["series_intersections"]["hahn2023_retina"]
    out["verdict"] = verdict(out["times"]["n_distinct"], len(res["hahn_bc_rgc"]["retained_13"][f"shared_at_{RULE_T}"]))
    return out


# ------------------------------------------------------------------------------------------ Bakken 2021
def h5_col(obs, name):
    o = obs[name]
    if isinstance(o, h5py.Group):
        cats = np.array([v.decode() if isinstance(v, bytes) else v for v in o["categories"][:]], dtype=object)
        return cats[o["codes"][:]]
    return np.array([v.decode() if isinstance(v, bytes) else v for v in o[:]], dtype=object)


def bakken():
    out = {"paper": "Bakken et al. 2021, Nature 598:111-119, doi 10.1038/s41586-021-03465-8",
           "cellxgene_collection": "367d95c0-0eb0-4dae-8276-9407239421ee", "datasets": []}
    c = json.loads(get(CXG + out["cellxgene_collection"], CACHE / "cxg" / "bakken_collection.json"))
    name = {"Homo sapiens": "human", "Callithrix jacchus": "marmoset", "Mus musculus": "mouse", "Macaca mulatta": "rhesus"}
    frames = []
    for d in c["datasets"]:
        url = [a["url"] for a in d["assets"] if a["filetype"] == "H5AD"][0]
        cache = CACHE / "cxg" / f"bakken_{d['dataset_id']}_obs.csv.gz"
        if not cache.exists():
            with fsspec.filesystem("http").open(url, "rb", cache_type="blockcache", block_size=2 ** 20) as fo, h5py.File(fo, "r") as f:
                obs = f["obs"]
                pd.DataFrame({k: h5_col(obs, k) for k in ("donor_id", "BICCN_subclass_label", "BICCN_cluster_label", "cell_type")}).to_csv(cache, index=False)
        o = pd.read_csv(cache, dtype=str)
        sp = name[d["organism"][0]["label"]]
        o["species"] = sp
        frames.append(o)
        out["datasets"].append({"dataset_id": d["dataset_id"], "title": d["title"], "species": sp, "cells": d["cell_count"],
                                "donors": sorted(o["donor_id"].unique()), "assays": [a["label"] for a in d["assay"]],
                                "h5ad_bytes": [a["filesize"] for a in d["assets"] if a["filetype"] == "H5AD"][0],
                                "subclasses": int(o["BICCN_subclass_label"].nunique()), "clusters": int(o["BICCN_cluster_label"].nunique()),
                                "max_cells_per_cluster": int(o["BICCN_cluster_label"].value_counts().max())})
    df = pd.concat(frames, ignore_index=True)
    df["type"] = df["BICCN_subclass_label"]
    out["label_note"] = ("obs holds species-specific BICCN clusters and BICCN subclasses; the named cross-species consensus "
                         "clusters are not in the deposit, so the subclass is used as the cross-species level")
    out["per_species"] = {sp: {"donors": int(g["donor_id"].nunique()), "cells": int(len(g)), "subclasses": int(g["type"].nunique()),
                               "ge3_donors_or_samples": bool(g["donor_id"].nunique() >= 3)} for sp, g in df.groupby("species")}
    N, H = halves(df, ["donor_id"])
    retained = [s for s in ("human", "marmoset", "mouse", "rhesus") if out["per_species"][s]["ge3_donors_or_samples"]]
    three = ["human", "marmoset", "mouse"]
    out["shared_types"] = {"all_three_full_species": {f"shared_at_{t}": shared(H, three, t) for t in (RULE_T, CONTEXT_T)},
                           "retained_ge3_donors": {"species": retained, **{f"shared_at_{t}": shared(H, retained, t) for t in (RULE_T, CONTEXT_T)}}}
    out["cells_per_type"] = {"n": N.to_dict(), "guaranteed_half": H.to_dict()}
    out["times"] = {"human_marmoset_mouse": times_block(three), "with_rhesus": times_block(three + ["rhesus"])}
    out["orthologs_ens115"] = orth_block(three + ["rhesus"])
    out["verdict"] = verdict(out["times"]["with_rhesus"]["n_distinct"], len(out["shared_types"]["all_three_full_species"][f"shared_at_{RULE_T}"]))
    out["verdict"]["note"] = "at most 3 distinct times whatever the types: human-marmoset 42.9, *-mouse 87.2, and 28.8 only with rhesus neurons"
    return out


# ------------------------------------------------------------------------------------------ Krienen 2020
def krienen():
    out = {"paper": "Krienen et al. 2020, Nature 586:262-269, doi 10.1038/s41586-020-2781-z", "geo": "GSE151761"}
    t = geo_soft("GSE151761")
    out["geo_summary"] = soft_field(t, "Series_summary")[0]
    out["files_bytes"] = geo_files("GSE151761")
    samples = geo_samples("GSE151761")
    rows = []
    for s in samples:
        ch = {c.split(": ", 1)[0]: c.split(": ", 1)[1] for c in s["characteristics"] if ": " in c}
        rows.append({"organism": s["organism"], "tissue": ch.get("tissue", ""), "platform": ch.get("platform", ""), "title": s["title"]})
    sm = pd.DataFrame(rows)
    sm["striatum"] = sm["tissue"].str.contains("Striatum")
    out["samples_by_species_and_region"] = {f"{o} | {'striatum' if st else 'other'}": int(n) for (o, st), n in sm.groupby(["organism", "striatum"]).size().items()}
    out["striatal_samples"] = sm[sm["striatum"]].to_dict("records")
    h = header_line(GEO_FTP.format(s="GSE151", g="GSE151761") + "GSE151761_ferret.str.int.raw.dge.txt.gz",
                    CACHE / "geo" / "headers" / "GSE151761_ferret.str.int.raw.dge.txt.gz.json")
    out["dge_format"] = {"first_line": h["header"][:80], "second_line_start": h["second_line_start"][:80]}
    out["per_cell_labels_public"] = False
    out["labels_note"] = ("GEO holds MatrixMarket DGEs (genes and cell barcodes) with no cluster labels; the lab's interneuron browser "
                          "(interneuron.mccarrolllab.org) did not respond; the striatal cells reappear, re-annotated, in "
                          "Buyukkahraman et al. 2026")
    out["species_with_striatum"] = ["human", "marmoset", "ferret", "mouse"]
    out["prompt_species_not_in_paper"] = {"rhesus": "cortex (PFC, V1) only in this paper", "pig": "not profiled in this paper; pig "
                                          "striatum appears only in Corrigan et al. 2025, developing tissue"}
    out["times"] = times_block(out["species_with_striatum"])
    out["orthologs_ens115"] = orth_block(out["species_with_striatum"])
    out["verdict"] = {"n_distinct_times": out["times"]["n_distinct"], "shared_types_at_100": None, "qualifies": False,
                      "note": "3 distinct times, and no public per-cell labels"}
    return out


# ------------------------------------------------------------------------------------------ Buyukkahraman 2026
def ucsc_field(sub, name):
    meta = json.loads(get(f"{UCSC}/{sub}/dataset.json", CACHE / "ucsc" / f"striatum_{sub}.json"))
    f = {m["name"]: m for m in meta["metaFields"]}[name]
    arr = np.frombuffer(gzip.decompress(get(f"{UCSC}/{sub}/metaFields/{name}.bin.gz", CACHE / "ucsc" / f"{sub}_{name}.bin.gz")), dtype=np.uint8)
    vals = [v[0] for v in f["valCounts"]]
    assert len(vals) < 256 and len(arr) == meta["sampleCount"]
    assert all(int(c) == int(v[1]) for c, v in zip(np.bincount(arr, minlength=len(vals)), f["valCounts"]))
    return np.array(vals, dtype=object)[arr]


def buyukkahraman():
    out = {"paper": "Buyukkahraman et al. 2026, Nat Commun, doi 10.1038/s41467-026-73305-8", "geo": "GSE293075",
           "ucsc": "https://cells.ucsc.edu/?ds=mammal-striatum-evo", "not_named_in_prompt": True}
    out["geo_summary"] = soft_field(geo_soft("GSE293075"), "Series_summary")[0]
    out["files_bytes"] = geo_files("GSE293075")
    name = {"Human": "human", "Chimpanzee": "chimp", "Chimp": "chimp", "Macaque": "rhesus", "Marmoset": "marmoset", "Mouse": "mouse",
            "Ferret": "ferret", "Bat": "bat"}
    fin = pd.DataFrame({"species": ucsc_field("final", "Species"), "sample": ucsc_field("final", "Sample"),
                        "type": ucsc_field("final", "detailed_annot")})
    spn = pd.DataFrame({"species": ucsc_field("spn", "Species"), "sample": ucsc_field("spn", "origident"),
                        "type": ucsc_field("spn", "newannot")})
    df = pd.concat([fin[~fin["type"].isin(["D1 SPN", "D2 SPN", "eSPN"])], spn], ignore_index=True)
    df["species"] = df["species"].map(name)
    assert df["species"].notna().all()
    out["label_note"] = ("types are the browser's detailed_annot for non-SPN cells (glia and 12 interneuron types) and the SPN "
                         "sub-dataset's newannot for SPNs (D1/D2 matrix, D1/D2 striosome, eSPN); GEO's metadata carry only 6-7 "
                         "coarse classes; no vascular class is annotated")
    out["per_species"] = {sp: {"samples": int(g["sample"].nunique()), "cells": int(len(g)), "types": int(g["type"].nunique())}
                          for sp, g in df.groupby("species")}
    N, H = halves(df, ["sample"])
    sps = ["human", "chimp", "rhesus", "marmoset", "mouse", "ferret", "bat"]
    out["shared_types"] = {"all_7": {f"shared_at_{t}": shared(H, sps, t) for t in (RULE_T, CONTEXT_T)},
                           "without_bat_6": {f"shared_at_{t}": shared(H, sps[:-1], t) for t in (RULE_T, CONTEXT_T)},
                           "best_subsets": {str(t): best_subsets(H[sps], sps, t) for t in (RULE_T, CONTEXT_T)}}
    out["cells_per_type"] = {"n": N.to_dict(), "guaranteed_half": H.to_dict()}
    out["times"] = times_block(sps)
    out["orthologs_ens115"] = orth_block(sps[:-1])
    out["verdict"] = verdict(out["times"]["n_distinct"], len(out["shared_types"]["all_7"][f"shared_at_{RULE_T}"]))
    return out


def corrigan():
    t = geo_soft("GSE269902")
    return {"paper": "Corrigan/DeBerardine et al. 2025, Nature, doi 10.1038/s41586-025-09592-w", "geo": "GSE269902",
            "not_named_in_prompt": True, "geo_summary": soft_field(t, "Series_summary")[0],
            "overall_design": soft_field(t, "Series_overall_design")[0], "files_bytes": geo_files("GSE269902"),
            "verdict": {"qualifies": False, "note": "developing brain (ferret, pig, rat, rabbit, mouse, opossum, sugar glider); the "
                        "adult arms are borrowed (marmoset from HMBA, human and mouse from the ABC atlas); not an adult design"}}


def main():
    t0 = time.time()
    res = {"rule": {"min_distinct_times": MIN_TIMES, "min_shared_types": MIN_TYPES, "cells_per_half": RULE_T,
                    "context_cells_per_half": CONTEXT_T},
           "hahn2023_retina": hahn(), "bakken2021_m1": bakken(), "krienen2020_striatum": krienen(),
           "buyukkahraman2026_striatum": buyukkahraman(), "corrigan2025_developing": corrigan()}
    res["summary"] = {k: v["verdict"] for k, v in res.items() if isinstance(v, dict) and "verdict" in v}
    res["runtime_sec"] = round(time.time() - t0, 1)
    json.dump(res, open(OUTJ, "w"), indent=1, default=str)
    print(json.dumps(res["summary"], indent=1))


if __name__ == "__main__":
    main()
