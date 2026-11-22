"""build_S18.py: S18 Table of the review copy (brief 10A, Part 3), new.

Layer 2 under three adjustments: the subspace similarity S before and after the centroid-optimal rotation at
k = 1, 3 and 5, with its permutation-null mean and p, unadjusted and under adjustments A, B and C, for the
primary pair and the three primate pairs. No analysis is run: every value is read from a stored result file.

Sources
  primary pair       analysis/redteam/revision/rv14_layer2_primary_sensitivity.json, versions.<A|B|C>:
                     'adjusted' and 'unadjusted_on_the_same_types_and_cells' (label_shuffle_pre and
                     label_shuffle_post at k = 1, 3, 5: observed, null_mean, p)
  primate pairs      analysis/redteam/revision/rv15_layer2_bg_sensitivity.json, pairs.<pair>.versions.<weighting>:
                     'unadjusted_full_type_set' and <A|B|C>.'adjusted' / 'unadjusted_on_the_same_types_and_cells'
                     (layer2.k1, k3, k5: S_pre, S_post, null_mean_pre, null_mean_post, p_pre, p_post)

Rows
  For each pair and weighting, five versions, each at k = 1, 3, 5:
    unadjusted                       all types and all cells (for the primary pair, the run that A is compared with)
    A                                detection rate and library size regressed out
    unadjusted, cells kept under B   the unadjusted statistic on the types and cells that B and C keep
    B                                centred on the donor group
    C                                both
  The primary pair has one weighting (unscaled); the primate pairs have the two weightings of S14 Table.
  15 + 3 x 2 x 15 = 105 rows.

Columns: pair, weighting, version, k, n_types, cells_first_species, cells_second_species, S_pre, null_mean_pre,
p_pre, S_post, null_mean_post, p_post. Values are written as stored, at full precision, as in S14 Table.

Checks before anything is written (the build stops if one fails): the unadjusted statistic stored for B equals
the one stored for C (one run); the rows that are also rows of the closed inventory (T30, T71 to T75, T99 to T101,
T141 to T155, T189 to T194) carry that row's value and raw p; the unadjusted rows of the primate pairs equal the
rows of S14 Table as built here.

Writes tables/S18_Table.csv and the entries of S18 Table in tables/table_values.json.

Usage (clone root):  .venv/bin/python -I -B docs/submission/plosone/revision/tables/src/build_S18.py
"""
import csv
import sys

sys.dont_write_bytecode = True
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import TABLES, Values, csv_rows, jget, rel

RV14 = "analysis/redteam/revision/rv14_layer2_primary_sensitivity.json"
RV15 = "analysis/redteam/revision/rv15_layer2_bg_sensitivity.json"
CLOSED = "analysis/redteam/revision/s13_inventory_closed_v2.csv"
S14 = TABLES / "S14_Table.csv"
OUT = TABLES / "S18_Table.csv"

COLUMNS = ["pair", "weighting", "version", "k", "n_types", "cells_first_species", "cells_second_species",
           "S_pre", "null_mean_pre", "p_pre", "S_post", "null_mean_post", "p_post"]
KS = (1, 3, 5)
PRIMARY = "Human-Mouse (primary)"
PRIMARY_WEIGHTING = "unscaled"
PAIRS = ("Human_Macaque", "Human_Marmoset", "Macaque_Marmoset")
SCHEMES = ("W0_unscaled", "W2_schemeB")
UNADJ = "unadjusted"
UNADJ_KEPT = "unadjusted, types and cells kept under B and C"
# (version label, block of the result file) in the order written
PRIMARY_VERSIONS = [(UNADJ, ["versions", "A", "unadjusted_on_the_same_types_and_cells"]),
                    ("A", ["versions", "A", "adjusted"]),
                    (UNADJ_KEPT, ["versions", "B", "unadjusted_on_the_same_types_and_cells"]),
                    ("B", ["versions", "B", "adjusted"]),
                    ("C", ["versions", "C", "adjusted"])]
BG_VERSIONS = [(UNADJ, ["unadjusted_full_type_set"]),
               ("A", ["A", "adjusted"]),
               (UNADJ_KEPT, ["B", "unadjusted_on_the_same_types_and_cells"]),
               ("B", ["B", "adjusted"]),
               ("C", ["C", "adjusted"])]
# closed-inventory rows that are cells of this table: number -> (pair, weighting, version, k, arm)
INVENTORY = {
    "T71": (PRIMARY, PRIMARY_WEIGHTING, UNADJ, 1, "pre"), "T72": (PRIMARY, PRIMARY_WEIGHTING, UNADJ, 3, "pre"),
    "T73": (PRIMARY, PRIMARY_WEIGHTING, UNADJ, 5, "pre"), "T74": (PRIMARY, PRIMARY_WEIGHTING, UNADJ, 1, "post"),
    "T75": (PRIMARY, PRIMARY_WEIGHTING, UNADJ, 3, "post"), "T30": (PRIMARY, PRIMARY_WEIGHTING, UNADJ, 5, "post"),
    "T141": (PRIMARY, PRIMARY_WEIGHTING, "A", 5, "pre"), "T142": (PRIMARY, PRIMARY_WEIGHTING, "A", 5, "post"),
    "T143": (PRIMARY, PRIMARY_WEIGHTING, "B", 5, "pre"), "T144": (PRIMARY, PRIMARY_WEIGHTING, "B", 5, "post"),
    "T145": (PRIMARY, PRIMARY_WEIGHTING, "C", 5, "pre"), "T146": (PRIMARY, PRIMARY_WEIGHTING, "C", 5, "post"),
    "T189": (PRIMARY, PRIMARY_WEIGHTING, "A", 1, "pre"), "T190": (PRIMARY, PRIMARY_WEIGHTING, "A", 1, "post"),
    "T191": (PRIMARY, PRIMARY_WEIGHTING, "B", 1, "pre"), "T192": (PRIMARY, PRIMARY_WEIGHTING, "B", 1, "post"),
    "T193": (PRIMARY, PRIMARY_WEIGHTING, "C", 1, "pre"), "T194": (PRIMARY, PRIMARY_WEIGHTING, "C", 1, "post"),
    "T99": ("Human-Macaque", "W0_unscaled", UNADJ, 5, "post"),
    "T100": ("Human-Marmoset", "W0_unscaled", UNADJ, 5, "post"),
    "T101": ("Macaque-Marmoset", "W0_unscaled", UNADJ, 5, "post"),
    "T147": ("Human-Macaque", "W0_unscaled", "A", 5, "post"), "T148": ("Human-Macaque", "W0_unscaled", "B", 5, "post"),
    "T149": ("Human-Macaque", "W0_unscaled", "C", 5, "post"),
    "T150": ("Human-Marmoset", "W0_unscaled", "A", 5, "post"),
    "T151": ("Human-Marmoset", "W0_unscaled", "B", 5, "post"),
    "T152": ("Human-Marmoset", "W0_unscaled", "C", 5, "post"),
    "T153": ("Macaque-Marmoset", "W0_unscaled", "A", 5, "post"),
    "T154": ("Macaque-Marmoset", "W0_unscaled", "B", 5, "post"),
    "T155": ("Macaque-Marmoset", "W0_unscaled", "C", 5, "post"),
}


def fail(message):
    sys.exit("build_S18: STOPPED: " + message)


def main():
    values = Values("S18 Table")
    rows = []

    def add_row(pair, weighting, version, k, cells, get):
        name = "%s, %s, %s, k = %d" % (pair, weighting, version, k)
        row = {"pair": pair, "weighting": weighting, "version": version, "k": k}
        for column, (source, steps) in cells.items():
            v, f = jget(source, steps)
            row[column] = v
            values.add("", name, column, v, source, f)
        for column, (source, steps) in get.items():
            v, f = jget(source, steps)
            row[column] = v
            values.add("", name, column, v, source, f)
        rows.append(row)

    # ---- primary pair -------------------------------------------------------------------------------------------
    if jget(RV14, ["versions", "B", "unadjusted_on_the_same_types_and_cells", "label_shuffle_pre"])[0] != \
            jget(RV14, ["versions", "C", "unadjusted_on_the_same_types_and_cells", "label_shuffle_pre"])[0] or \
            jget(RV14, ["versions", "B", "unadjusted_on_the_same_types_and_cells", "label_shuffle_post"])[0] != \
            jget(RV14, ["versions", "C", "unadjusted_on_the_same_types_and_cells", "label_shuffle_post"])[0]:
        fail("primary pair: the unadjusted statistic stored for B is not the one stored for C")
    species = list(jget(RV14, ["versions", "A", "adjusted", "cells"])[0])
    for version, block in PRIMARY_VERSIONS:
        for k in KS:
            cells = {"n_types": (RV14, block + ["n_types"]),
                     "cells_first_species": (RV14, block + ["cells", species[0]]),
                     "cells_second_species": (RV14, block + ["cells", species[1]])}
            get = {}
            for arm in ("pre", "post"):
                base = block + ["label_shuffle_" + arm, "k=%d" % k]
                get["S_" + arm] = (RV14, base + ["observed"])
                get["null_mean_" + arm] = (RV14, base + ["null_mean"])
                get["p_" + arm] = (RV14, base + ["p"])
            add_row(PRIMARY, PRIMARY_WEIGHTING, version, k, cells, get)

    # ---- primate pairs --------------------------------------------------------------------------------------------
    for pair in PAIRS:
        for scheme in SCHEMES:
            root = ["pairs", pair, "versions", scheme]
            for k in KS:
                b = jget(RV15, root + ["B", "unadjusted_on_the_same_types_and_cells", "layer2", "k%d" % k])[0]
                c = jget(RV15, root + ["C", "unadjusted_on_the_same_types_and_cells", "layer2", "k%d" % k])[0]
                if b != c:
                    fail("%s %s k=%d: the unadjusted statistic stored for B is not the one stored for C"
                         % (pair, scheme, k))
            for version, block in BG_VERSIONS:
                if jget(RV15, root + block + ["scheme"])[0] != scheme:
                    fail("%s %s %s: the block names another weighting" % (pair, scheme, version))
                side = list(jget(RV15, root + block + ["cells"])[0])
                for k in KS:
                    cells = {"n_types": (RV15, root + block + ["n_types"]),
                             "cells_first_species": (RV15, root + block + ["cells", side[0]]),
                             "cells_second_species": (RV15, root + block + ["cells", side[1]])}
                    base = root + block + ["layer2", "k%d" % k]
                    get = {}
                    for arm in ("pre", "post"):
                        get["S_" + arm] = (RV15, base + ["S_" + arm])
                        get["null_mean_" + arm] = (RV15, base + ["null_mean_" + arm])
                        get["p_" + arm] = (RV15, base + ["p_" + arm])
                    add_row(pair.replace("_", "-"), scheme, version, k, cells, get)

    # ---- checks ---------------------------------------------------------------------------------------------------
    index = {(r["pair"], r["weighting"], r["version"], r["k"]): r for r in rows}
    closed = {r["number"]: r for r in csv_rows(CLOSED)}
    for number, (pair, weighting, version, k, arm) in INVENTORY.items():
        row = index[(pair, weighting, version, k)]
        want = closed[number]
        if abs(float(want["value"]) - row["S_" + arm]) > 5e-7 * max(1.0, abs(row["S_" + arm])):
            fail("inventory row %s: value %s, this table %s" % (number, want["value"], row["S_" + arm]))
        if abs(float(want["raw_p"]) - row["p_" + arm]) > 5e-6 * max(abs(row["p_" + arm]), 1e-12) + 1e-12:
            fail("inventory row %s: raw p %s, this table %s" % (number, want["raw_p"], row["p_" + arm]))
    with S14.open(newline="", encoding="utf-8") as fh:
        s14 = list(csv.DictReader(fh))
    compared = 0
    for s in s14:
        row = index[(s["pair"], s["weighting"], UNADJ, int(s["k"]))]
        for column in ("S_pre", "null_mean_pre", "p_pre", "S_post", "null_mean_post", "p_post"):
            if str(row[column]) != s[column]:
                fail("%s %s k=%s %s: S14 Table has %s, this table %s"
                     % (s["pair"], s["weighting"], s["k"], column, s[column], row[column]))
            compared += 1

    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    with OUT.open(newline="", encoding="utf-8") as fh:
        back = list(csv.DictReader(fh))
    if len(back) != len(rows) or any(b[c] != str(r[c]) for b, r in zip(back, rows) for c in COLUMNS):
        fail("the written file does not read back as built")
    n_values, n_empty = values.save()
    print("rows: %d; columns: %d" % (len(rows), len(COLUMNS)))
    print("checks: %d inventory rows carry the same value and raw p; %d cells of the unadjusted primate rows equal "
          "S14 Table as built" % (len(INVENTORY), compared))
    print("values recorded: %d; cells left empty and listed: %d" % (n_values, n_empty))
    for r in rows:
        if r["k"] == 5 and r["weighting"] in (PRIMARY_WEIGHTING, "W0_unscaled"):
            print("  %-22s %-12s %-46s k=%d n=%2d  S %.3f -> %.3f  null %.3f / %.3f  p %.3g / %.3g" % (
                r["pair"], r["weighting"], r["version"], r["k"], r["n_types"], r["S_pre"], r["S_post"],
                r["null_mean_pre"], r["null_mean_post"], r["p_pre"], r["p_post"]))
    print("wrote", rel(OUT))


if __name__ == "__main__":
    main()
