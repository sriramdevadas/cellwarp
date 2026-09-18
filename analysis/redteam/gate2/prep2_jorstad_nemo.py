"""Gate 2, data preparation: the five Jorstad MTG species from the NeMO release (ruling 1), 10x only
(ruling 4), in the common 11,292-gene space (ruling 3), as log1p CP10K.

Source: the authors' NeMO publication release, the sole source for all five species (ruling 1;
the CELLxGENE versions are not used):
  https://data.nemoarchive.org/publication_release/Great_Ape_MTG_Analysis/ (raw reads: NeMO dat-net1412)
  <species>_mat.RDS   dgCMatrix, genes x cells, integer UMI counts, species gene symbols as row names
  <species>_meta.RDS  cell metadata; its `sample_id` column is the matrix column name (the cell ID)
  orthologous_genes.RDS   the authors' five-species symbol table (14,260 rows)
downloaded by data/redteam_gate2/nemo/fetch.sh; md5s in data/redteam_gate2/nemo/md5.txt.

Gene space (ruling 3). A candidate is a row of the authors' table whose human symbol is the symbol
of a human gene in the Ensembl 115 five-primate one-to-one set
(orthologs/five_primate_one2one_ens115.csv.gz; human symbols from the human-chimp table). A candidate
is dropped if its symbol is duplicated in any species column of the authors' table. The common space
is the candidates present as a row in all five species' matrices, in the authors' table order. The
Step 0 count, 11,292, is the number of distinct human symbols shared by the two sources; the final
count is recorded here.

Cells: every nucleus in <species>_meta.RDS with tech 10Xv3, 10xv3 or NextGEM (the same set as
Step 0's counts), linked to its matrix column by sample_id. Matrix columns absent from the metadata
(cells the authors removed) are not used, and their number is recorded.

Normalisation, the primary's: CP10K over the common genes, then log1p (scanpy normalize_total +
log1p, as scripts/08 does over its 16,959 orthologs). Written as float32 CSR.

Stages:
  1. Rscript per species: load the matrix once, check its class and that counts are integers, link
     the metadata, and export the candidate rows x 10x cells as int32 CSR arrays, in 10,000-cell
     chunks so peak memory stays near the size of the loaded matrix.
  2. Python: take the common space, normalise, and write data/redteam_gate2/jorstad/<species>.h5ad
     (gitignored). obs carries sample_id, donor, tech, dataset (the dissection proxy), sex,
     cross_species_cluster, subclass, cluster, nCount_RNA, nFeature_RNA and n_counts_common. var
     carries human_symbol and the species symbol.
Output next to this script: prep2_jorstad_nemo.json, holding the release identifiers, md5s, per-species
matrix facts and cell counts, the CELLxGENE cell counts for comparison (from Step 0's
prep0_feasibility.json, recorded only, not used as data), and the gene-space counts.

Usage (repo root):  python analysis/redteam/gate2/prep2_jorstad_nemo.py
"""
import json, subprocess, sys, time
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.sparse as sp

sys.path.insert(0, "src")
import anndata as ad  # noqa: E402
import scanpy as sc  # noqa: E402

HERE = Path(__file__).resolve().parent
NEMO = Path("data/redteam_gate2/nemo")
OUT = Path("data/redteam_gate2/jorstad")
EXPORT = OUT / "export"
SPECIES = ("human", "chimp", "gorilla", "rhesus", "marmoset")
TENX = ("10xv3", "nextgem")
ORTHO = HERE / "orthologs"
NEMO_URL = "https://data.nemoarchive.org/publication_release/Great_Ape_MTG_Analysis/"
CXG_CELLS = {"human": 156285, "rhesus": 89136, "marmoset": 75861}     # prep0_feasibility.json, Step 0

R_EXPORT = r'''
args <- commandArgs(trailingOnly = TRUE)
sp <- args[1]; nemo <- args[2]; out <- args[3]; genefile <- args[4]
suppressMessages(library(Matrix))
m <- readRDS(file.path(nemo, paste0(sp, "_mat.RDS")))
stopifnot(is(m, "dgCMatrix"))
meta <- as.data.frame(readRDS(file.path(nemo, paste0(sp, "_meta.RDS"))))
info <- c(matrix_class = class(m)[1], n_genes_matrix = nrow(m), n_cols_matrix = ncol(m), nnz = length(m@x),
          x_integer = all(m@x == round(m@x)), x_min = min(m@x), x_max = max(m@x), meta_rows = nrow(meta),
          meta_ids_unique = !anyDuplicated(meta$sample_id), colnames_unique = !anyDuplicated(colnames(m)),
          meta_ids_in_matrix = sum(meta$sample_id %in% colnames(m)))
tenx <- tolower(meta$tech) %in% c("10xv3", "nextgem")
ci <- match(meta$sample_id[tenx], colnames(m))
stopifnot(!anyNA(ci))
info <- c(info, n_tenx = sum(tenx))
genes <- readLines(genefile)
gi <- match(genes, rownames(m))
writeLines(as.character(as.integer(!is.na(gi))), file.path(out, "gene_present.txt"))
gi <- gi[!is.na(gi)]
ci_ <- file(file.path(out, "indices.int32"), "wb"); cx <- file(file.path(out, "data.int32"), "wb")
cn <- file(file.path(out, "rownnz.int32"), "wb")
for (s in seq(1, length(ci), by = 10000)) {
  e <- min(s + 9999, length(ci))
  sub <- m[gi, ci[s:e], drop = FALSE]
  stopifnot(all(sub@x == round(sub@x)))
  writeBin(as.integer(sub@i), ci_, size = 4); writeBin(as.integer(sub@x), cx, size = 4)
  writeBin(as.integer(diff(sub@p)), cn, size = 4)
  rm(sub); invisible(gc())
}
close(ci_); close(cx); close(cn)
keep <- intersect(c("sample_id", "donor", "tech", "dataset", "sex", "cross_species_cluster", "subclass", "cluster",
                    "nCount_RNA", "nFeature_RNA"), colnames(meta))
write.csv(meta[tenx, keep], file.path(out, "obs.csv"), row.names = FALSE)
writeLines(paste(names(info), info, sep = "="), file.path(out, "info.txt"))
'''


def candidate_genes():
    subprocess.run(["Rscript", "-e", f'write.csv(readRDS("{NEMO}/orthologous_genes.RDS"), "{EXPORT}/authors_table.csv", row.names=FALSE)'],
                   check=True)
    auth = pd.read_csv(EXPORT / "authors_table.csv", dtype=str)
    five = pd.read_csv(ORTHO / "five_primate_one2one_ens115.csv.gz")
    hc = pd.read_csv(ORTHO / "human_chimp_one2one_ens115.csv.gz")
    five_sym = set(hc.loc[hc["human_ensembl_id"].isin(five["human_ensembl_id"]), "human_gene_name"].dropna())
    cols = [f"{s}_symbol" for s in SPECIES]
    dup = np.zeros(len(auth), bool)
    for c in cols:
        dup |= auth[c].isna().values | auth[c].duplicated(keep=False).values
    cand = auth[~dup & auth["human_symbol"].isin(five_sym)].reset_index(drop=True)
    facts = {"authors_rows": int(len(auth)), "authors_rows_with_duplicated_or_missing_symbol": int(dup.sum()),
             "distinct_human_symbols_in_both_sources": int(len(set(auth["human_symbol"]) & five_sym)),
             "candidates": int(len(cand))}
    return cand, facts


def export_species(s, cand):
    d = EXPORT / s
    d.mkdir(parents=True, exist_ok=True)
    (d / "genes.txt").write_text("\n".join(cand[f"{s}_symbol"]) + "\n")
    if not (d / "info.txt").exists():
        t0 = time.time()
        subprocess.run(["Rscript", "-e", R_EXPORT, s, str(NEMO), str(d), str(d / "genes.txt")], check=True)
        print(f"  {s}: exported in {time.time() - t0:.0f}s", flush=True)
    info = dict(line.split("=", 1) for line in (d / "info.txt").read_text().split("\n") if "=" in line)
    present = np.array([int(x) for x in (d / "gene_present.txt").read_text().split()], bool)
    return info, present


def load_species(s, present, common):
    d = EXPORT / s
    nnz_row = np.fromfile(d / "rownnz.int32", dtype=np.int32)
    indptr = np.concatenate([[0], np.cumsum(nnz_row, dtype=np.int64)])
    X = sp.csr_matrix((np.fromfile(d / "data.int32", dtype=np.int32).astype(np.float32),
                       np.fromfile(d / "indices.int32", dtype=np.int32), indptr), shape=(len(nnz_row), int(present.sum())))
    # columns of X are the present candidates in candidate order; keep the common ones
    pos = np.cumsum(present) - 1
    X = X[:, pos[common]].tocsr()
    obs = pd.read_csv(d / "obs.csv", dtype={"sample_id": str, "donor": str})
    obs.index = obs["sample_id"].values
    assert len(obs) == X.shape[0]
    return X, obs


def main():
    t0 = time.time()
    EXPORT.mkdir(parents=True, exist_ok=True)
    cand, gfacts = candidate_genes()
    infos, pres = {}, {}
    for s in SPECIES:
        infos[s], pres[s] = export_species(s, cand)
    common = np.logical_and.reduce([pres[s] for s in SPECIES])
    gfacts.update({"present_per_species": {s: int(pres[s].sum()) for s in SPECIES}, "common_space": int(common.sum())})
    var_base = cand.loc[common].reset_index(drop=True)
    md5 = dict(reversed(line.split()) for line in (NEMO / "md5.txt").read_text().splitlines())
    headers = {}
    for f in sorted(NEMO.glob("*.headers")):
        h = {k.strip().lower(): v.strip() for k, v in (ln.split(":", 1) for ln in f.read_text().splitlines() if ":" in ln)}
        headers[f.name[:-8]] = {k: h.get(k) for k in ("last-modified", "etag", "content-length")}
    res = {"source": {"url": NEMO_URL, "raw_data": "NeMO dat-net1412", "md5": md5, "http": headers},
           "gene_space": gfacts, "species": {}}
    for s in SPECIES:
        X, obs = load_species(s, pres[s], common)
        a = ad.AnnData(X=X, obs=obs, var=pd.DataFrame({"human_symbol": var_base["human_symbol"].values,
                                                       f"{s}_symbol": var_base[f"{s}_symbol"].values},
                                                      index=var_base["human_symbol"].values))
        a.obs["n_counts_common"] = np.asarray(X.sum(axis=1)).ravel()
        zero = int((a.obs["n_counts_common"] == 0).sum())
        sc.pp.normalize_total(a, target_sum=10_000)
        sc.pp.log1p(a)
        a.X = a.X.astype(np.float32)
        a.write_h5ad(OUT / f"{s}.h5ad")
        info = infos[s]
        res["species"][s] = {
            "matrix": {k: info[k] for k in ("matrix_class", "n_genes_matrix", "n_cols_matrix", "nnz", "x_integer", "x_min", "x_max")},
            "meta_rows": int(info["meta_rows"]), "meta_ids_unique": info["meta_ids_unique"] == "TRUE",
            "meta_ids_in_matrix": int(info["meta_ids_in_matrix"]),
            "matrix_columns_not_in_meta": int(info["n_cols_matrix"]) - int(info["meta_ids_in_matrix"]),
            "cells_10x": int(a.n_obs), "donors_10x": int(obs["donor"].nunique()),
            "cells_10x_by_donor": obs["donor"].value_counts().sort_index().to_dict(),
            "cells_with_zero_counts_in_common_space": zero,
            "median_counts_in_common_space": float(np.median(a.obs["n_counts_common"])),
            "cellxgene_cells": CXG_CELLS.get(s), "nemo_meta_minus_cellxgene": (int(info["meta_rows"]) - CXG_CELLS[s]) if s in CXG_CELLS else None}
        print(f"{s}: {a.n_obs:,} 10x cells x {a.n_vars:,} genes; meta {info['meta_rows']}, matrix cols {info['n_cols_matrix']}", flush=True)
        del a, X
    res["runtime_sec"] = round(time.time() - t0, 1)
    json.dump(res, open(HERE / "prep2_jorstad_nemo.json", "w"), indent=2)
    print(json.dumps({"gene_space": res["gene_space"]}, indent=1))


if __name__ == "__main__":
    main()
