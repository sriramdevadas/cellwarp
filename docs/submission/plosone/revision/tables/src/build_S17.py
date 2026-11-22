"""build_S17.py: S17 Table of the review copy (brief 10A, Part 3), new.

The fifteen datasets of the pan-Census replication, one row each, in the order of the stored list. No analysis is
run: every value is read from a stored result file.

Columns, as the caption of S17 Table in the supporting input file names them
  species, dataset_id, collection_id, collection_name, collection_doi, dataset_title
                               analysis/redteam/revision/l5a_pan_census_datasets.csv, columns of the same names
  dataset_version_id           the same file: the version of the dataset whose file was read
  assay_of_cells_used          the same file, column assay_of_used_cells (assays with the number of cells used)
  cells_used                   the same file, column cells_used_in_corrected_run
  prenatal_share_of_cells_used LEFT EMPTY AND LISTED. No result file stores this share for a dataset. The lookup
                               stores the share for each species (l5a_pan_census_datasets.json,
                               development_stage_of_used_cells_no_rule_reads_it) and, for each dataset, the
                               development stages of the cells used with their counts (the csv, column
                               development_stage_of_used_cells), which is written here as stored in the column
                               development_stage_of_cells_used so that the reader has what the share rests on.
  file_sha256                  analysis/redteam/revision/rv10_pan_census_rebuild.json, downloads[...].sha256: the
                               checksum of the file that the corrected run read (the dataset list itself holds no
                               checksum). file_bytes is the size stored beside it.

Checks before anything is written (the build stops if one fails): fifteen rows, six of one species and nine of the
other, as the lookup's own counts say; each dataset has exactly one download record, whose file is named by the
dataset identifier and whose note names the dataset version; each download's checksum was verified by the run
that read it; the cells used sum to the totals the lookup stores for each species.

Writes tables/S17_Table.csv and the entries of S17 Table in tables/table_values.json.

Usage (clone root):  .venv/bin/python -I -B docs/submission/plosone/revision/tables/src/build_S17.py
"""
import csv
import sys

sys.dont_write_bytecode = True
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import TABLES, Values, csv_rows, jget, rel

L5A = "analysis/redteam/revision/l5a_pan_census_datasets.csv"
L5A_JSON = "analysis/redteam/revision/l5a_pan_census_datasets.json"
RV10 = "analysis/redteam/revision/rv10_pan_census_rebuild.json"
OUT = TABLES / "S17_Table.csv"

# column of the table -> column of the stored list
FROM_LIST = [
    ("species", "species"),
    ("dataset_id", "dataset_id"),
    ("dataset_version_id", "dataset_version_id"),
    ("dataset_title", "dataset_title"),
    ("collection_id", "collection_id"),
    ("collection_name", "collection_name"),
    ("collection_doi", "collection_doi"),
    ("assay_of_cells_used", "assay_of_used_cells"),
    ("cells_used", "cells_used_in_corrected_run"),
    ("development_stage_of_cells_used", "development_stage_of_used_cells"),
]
COLUMNS = [c for c, _ in FROM_LIST[:9]] + ["prenatal_share_of_cells_used", "development_stage_of_cells_used",
                                          "file_sha256", "file_bytes"]


def fail(message):
    sys.exit("build_S17: STOPPED: " + message)


def main():
    listed = csv_rows(L5A)
    n_by_species = {}
    for r in listed:
        n_by_species[r["species"]] = n_by_species.get(r["species"], 0) + 1
    stored_counts = jget(L5A_JSON, ["datasets"])[0]
    if len(listed) != stored_counts["human"] + stored_counts["mouse"] or \
            sorted(n_by_species.values()) != sorted([stored_counts["human"], stored_counts["mouse"]]):
        fail("the stored list does not hold the numbers of datasets that the lookup counts: %r against %r"
             % (n_by_species, stored_counts))
    downloads = jget(RV10, ["downloads"])[0]
    details = jget(RV10, ["step1_detail_per_file"])[0]

    values = Values("S17 Table")
    rows = []
    used = {}
    for index, r in enumerate(listed, 2):
        name = "%d (%s)" % (index, r["dataset_id"])
        row = {}
        for column, source_column in FROM_LIST:
            row[column] = r[source_column]
            values.add("", name, column, r[source_column], L5A,
                       "row[dataset_id=%s].%s" % (r["dataset_id"], source_column))
        row["prenatal_share_of_cells_used"] = ""
        values.add_empty("", name, "prenatal_share_of_cells_used",
                         "no result file stores the prenatal share of the cells used for a single dataset; "
                         "l5a_pan_census_datasets.json stores it for each species, and the list stores the "
                         "development stages of the cells used with their counts (written in the next column)")
        file_name = r["dataset_id"] + ".h5ad"
        hits = [k for k, d in enumerate(downloads) if d["path"].endswith("/" + file_name)]
        if len(hits) != 1:
            fail("%s: %d download records name the file %s" % (r["dataset_id"], len(hits), file_name))
        k = hits[0]
        if r["dataset_version_id"] not in downloads[k]["note"] or r["dataset_version_id"] not in downloads[k]["url"]:
            fail("%s: the download record does not name the dataset version %s"
                 % (r["dataset_id"], r["dataset_version_id"]))
        if details[file_name].get("sha256_verified") is not True or \
                details[file_name]["dataset_version_id"] != r["dataset_version_id"]:
            fail("%s: the run that read the file did not record its checksum as verified" % r["dataset_id"])
        sha, sha_field = jget(RV10, ["downloads", k, "sha256"])
        size, size_field = jget(RV10, ["downloads", k, "bytes"])
        row["file_sha256"] = sha
        values.add("", name, "file_sha256", sha, RV10, sha_field, selected_by="path ends with /" + file_name)
        row["file_bytes"] = size
        values.add("", name, "file_bytes", size, RV10, size_field, selected_by="path ends with /" + file_name)
        used[r["species"]] = used.get(r["species"], 0) + int(r["cells_used_in_corrected_run"])
        rows.append(row)

    totals = jget(L5A_JSON, ["used_cells"])[0]
    if sorted(used.values()) != sorted([totals["human"], totals["mouse"]]):
        fail("the cells used do not sum to the lookup's totals: %r against %r" % (used, totals))

    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    with OUT.open(newline="", encoding="utf-8") as fh:
        back = list(csv.DictReader(fh))
    if len(back) != len(rows) or any(b[c] != str(r[c]) for b, r in zip(back, rows) for c in COLUMNS):
        fail("the written file does not read back as built")
    n_values, n_empty = values.save()
    print("rows: %d (%s); columns: %d" % (len(rows), ", ".join("%d %s" % (v, k) for k, v in n_by_species.items()),
                                          len(COLUMNS)))
    print("checks: one verified download record per dataset; cells used per species %r equal the lookup's totals"
          % used)
    print("values recorded: %d; cells left empty and listed: %d" % (n_values, n_empty))
    for r in rows:
        print("  %-13s %s  %-44s %6s cells  sha256 %s..." % (r["species"], r["dataset_id"], r["dataset_title"][:44],
                                                             r["cells_used"], r["file_sha256"][:16]))
    print("wrote", rel(OUT))


if __name__ == "__main__":
    main()
