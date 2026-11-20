"""brief5_downloads.py: fetch the files brief 5 allows, and nothing else. Not a test; it has no result.

Each file goes to its own folder under data/revision/<item>/downloads/ and gets one record (URL, bytes,
sha256, the server's content-length, last-modified and etag, start and end time) in
data/revision/<item>/downloads.json. The test that uses a file copies its record into its own JSON after
checking the sha256 again.

Usage (repo root):  .venv/bin/python -I -B analysis/redteam/revision/brief5_downloads.py rv9|rv11|rv12|rv10

Where each URL comes from:
  rv9   scripts/12_t1a_mca_download.py line 70-73 (GEO_DGE_URL); the cell-assignment table it reads is
        "MCA_CellAssignments.csv" of FigShare dataset 5435866 (its error message, lines 207-212); the file's
        download URL is the one the FigShare record of that dataset lists
        (data/revision/rv9/meta/figshare_article_5435866.json).
  rv11  analysis/mouse_lemur/01_run_pipeline.py line 78 names data/mouse_lemur/tabula_microcebus_LCA_complete.h5ad;
        data/replication/tabula_microcebus_metadata.csv gives the Discover dataset (a392ab34-...) and the download
        date 2026-04-05. Discover lists two versions of that dataset
        (data/revision/rv11/meta/discover_dataset_versions_a392ab34.json): 49f31029-..., published 2025-11-11,
        and ada2175b-..., published 2026-06-11. The file fetched is the version that was current on 2026-04-05.
  rv12  scripts/pansci_replication.py lines 196-198 read <tissue>_genecount.mtx.gz, <tissue>_df_cell.csv.gz and
        <tissue>_df_gene.csv.gz for lung, liver and colon (line 87); the GEO series GSE247719 holds them as the
        supplementary files of samples GSM7899265, GSM7899274 and GSM7899311
        (data/revision/rv12/meta/geo_GSE247719_filelist.txt).
  rv10  data/replication/pan_census_manifest.csv; the URL is taken from the citation field exactly as
        analysis/census_replication/02d_download_h5ad.py does (lines 55-58), and the file is saved under the
        name 02d gives it, <dataset_id>.h5ad.
"""
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))

import csv
import json
import re

from brief5_common import DATA, ROOT, fetch, log

LEMUR_VERSION_AT_DOWNLOAD_DATE = "49f31029-ba87-4a53-a92f-acd7fdc2336a"

PANSCI = {"lung": "GSM7899265", "liver": "GSM7899274", "colon": "GSM7899311"}


def rv9():
    d = DATA / "rv9"
    reg = d / "downloads.json"
    fetch("https://ftp.ncbi.nlm.nih.gov/geo/series/GSE108nnn/GSE108097/suppl/"
          "GSE108097_MCA_Figure2_BatchRemoved_dge.txt.tar.gz",
          d / "downloads" / "geo" / "GSE108097_MCA_Figure2_BatchRemoved_dge.txt.tar.gz", reg,
          note="GEO_DGE_URL of scripts/12_t1a_mca_download.py")
    art = json.load(open(d / "meta" / "figshare_article_5435866.json"))
    f = [x for x in art["files"] if x["name"] == "MCA_CellAssignments.csv"]
    assert len(f) == 1, f
    r = fetch(f[0]["download_url"], d / "downloads" / "figshare" / "MCA_CellAssignments.csv", reg,
              note=f"FigShare dataset 5435866 ({art['doi']}), file MCA_CellAssignments.csv; "
                   f"md5 in the FigShare record {f[0]['computed_md5']}, size in the record {f[0]['size']}")
    assert r["bytes"] == f[0]["size"], (r["bytes"], f[0]["size"])


def rv11():
    d = DATA / "rv11"
    fetch(f"https://datasets.cellxgene.cziscience.com/{LEMUR_VERSION_AT_DOWNLOAD_DATE}.h5ad",
          d / "downloads" / f"{LEMUR_VERSION_AT_DOWNLOAD_DATE}.h5ad", d / "downloads.json",
          note="Tabula Microcebus 'LCA complete', Discover dataset a392ab34-9016-4f48-b45d-5b3a9cfa39fe, "
               "the dataset version current on the deposited download date 2026-04-05")


def rv12():
    d = DATA / "rv12"
    reg = d / "downloads.json"
    for tissue, gsm in PANSCI.items():
        for suffix in ("df_gene.csv.gz", "df_cell.csv.gz", "genecount.mtx.gz"):
            name = f"{gsm}_PanSci_{tissue}_{suffix}"
            fetch(f"https://ftp.ncbi.nlm.nih.gov/geo/samples/{gsm[:7]}nnn/{gsm}/suppl/{name}",
                  d / "downloads" / name, reg, note=f"GEO GSE247719, sample {gsm}; read by "
                  f"scripts/pansci_replication.py as {tissue}_{suffix}")
            log(f"rv12 {name} done")


def rv10(only=None):
    d = DATA / "rv10"
    reg = d / "downloads.json"
    rows = list(csv.DictReader(open(ROOT / "data" / "replication" / "pan_census_manifest.csv")))
    assert len(rows) == 15
    rows.sort(key=lambda r: int(r["dataset_total_cell_count"]))
    for r in rows:
        if only and r["dataset_id"] not in only:
            continue
        urls = re.findall(r"https://datasets\.cellxgene\.cziscience\.com/[^\s]+\.h5ad", r["citation"])
        url = urls[0] if urls else f"https://datasets.cellxgene.cziscience.com/{r['dataset_version_id']}.h5ad"
        assert r["dataset_version_id"] in url, (url, r["dataset_version_id"])
        fetch(url, d / "h5ad" / f"{r['dataset_id']}.h5ad", reg,
              note=f"{r['species']}; {r['dataset_title']}; dataset_version_id {r['dataset_version_id']} "
                   f"(pan_census_manifest.csv)")
        log(f"rv10 {r['dataset_id']} done")


if __name__ == "__main__":
    what = sys.argv[1]
    {"rv9": rv9, "rv11": rv11, "rv12": rv12, "rv10": rv10}[what]()
    log(f"{what} downloads complete")
