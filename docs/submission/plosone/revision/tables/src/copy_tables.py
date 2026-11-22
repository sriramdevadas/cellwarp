"""copy_tables.py: the supporting tables whose content does not change (brief 10A, Part 3).

Each is a byte copy of its submitted file in docs/supplementary_materials/ under the journal's name, with the file
type the table has now. S8 Table and S9 Table are the two files of the submitted S9 Table. Before a file is copied,
census_stale_values.csv is searched for a line that names it: such a line is reported and the table is copied
unchanged all the same (the brief: "do not change the table: report the line").

Writes tables/byte_copies.csv: one row per table with the source, the size and the sha256 of both files, and the
lines of census_stale_values.csv that name the source (none expected).

Usage (clone root):  .venv/bin/python -I -B docs/submission/plosone/revision/tables/src/copy_tables.py
"""
import csv
import shutil
import sys

sys.dont_write_bytecode = True
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import REPO, RV, SUPP, TABLES, csv_rows, rel, sha256

# table -> (submitted file in docs/supplementary_materials/, name in tables/)
COPIES = [
    ("S2 Table", "table_S2.xlsx", "S2_Table.xlsx"),
    ("S3 Table", "table_S3.csv", "S3_Table.csv"),
    ("S4 Table", "table_S4.csv", "S4_Table.csv"),
    ("S5 Table", "table_S5.csv", "S5_Table.csv"),
    ("S6 Table", "Table_S6_CPC1_driver_genes.xlsx", "S6_Table.xlsx"),
    ("S7 Table", "table_S7_layer1_housekeeping_exclusion.csv", "S7_Table.csv"),
    ("S8 Table", "table_S9_genestd_standardization.csv", "S8_Table.csv"),
    ("S9 Table", "table_S9_schemeB_CPC1_markers.csv", "S9_Table.csv"),
    ("S11 Table", "table_S11_gene_conservation.csv", "S11_Table.csv"),
    ("S12 Table", "table_S12_software_environment.csv", "S12_Table.csv"),
]


def main():
    stale = csv_rows(rel(RV / "census_stale_values.csv"))
    rows, failures = [], []
    for table, source_name, target_name in COPIES:
        source = SUPP / source_name
        target = TABLES / target_name
        if not source.is_file():
            failures.append("%s: %s is missing" % (table, source_name))
            continue
        named = [s["census_line"] for s in stale if Path(s["source_file"]).name == source_name]
        shutil.copyfile(source, target)
        a, b = sha256(source), sha256(target)
        if a != b or source.stat().st_size != target.stat().st_size:
            failures.append("%s: the copy differs from its source" % table)
        rows.append({"table": table, "file": target_name, "source": rel(source), "bytes": target.stat().st_size,
                     "sha256_source": a, "sha256_copy": b, "byte_copy": "yes" if a == b else "NO",
                     "lines_of_census_stale_values_that_name_the_source": "; ".join(named) if named else "none"})
        print("%-10s %-14s <- %-48s %9d bytes  %s  stale lines: %s"
              % (table, target_name, source_name, target.stat().st_size, "equal" if a == b else "DIFFERENT",
                 ", ".join(named) if named else "none"))
    with open(TABLES / "byte_copies.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print("%d tables copied; %d with a line in census_stale_values.csv"
          % (len(rows), sum(1 for r in rows if r["lines_of_census_stale_values_that_name_the_source"] != "none")))
    if failures:
        sys.exit("FAILED: " + "; ".join(failures))


if __name__ == "__main__":
    main()
