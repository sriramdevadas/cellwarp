#!/usr/bin/env python3
"""
S14 Table of the review copy (brief 10A, Part 3): the primate Layer-2 statistic against retained dimension, per
pair, weighting and subspace dimension k, on the recovered counts.

COPY. Source: analysis/layer2_dimension_table/build_layer2_dimension_table.py, copied at commit 3f6c748 of the
branch plosone-revision (blob 7874b13; the file was last changed in 515c314, 2026-08-11, and is the same file at
2eaa517, the tip before brief 10A). The source file is not changed. Every change made in this copy:

  1. Input. The source reads the three vendored basal-ganglia result files under
     docs/submission/plosone/figures/bg_results/. This copy reads the stored rows of RV6,
     analysis/redteam/revision/rv6_bg_quoted_numbers.json, field s14_rows.recovered_counts: one stored row for
     each pair, weighting, k and rotation arm (36 rows), computed on the recovered counts.
  2. Output. tables/S14_Table.csv in place of docs/supplementary_materials/table_S14_layer2_dimension.csv.
  3. The summary file table_S14_summary.json is not written. The source writes it beside itself, where
     reproduce/validate.py reads it; that file belongs to the submitted table and stays as it is.
  4. chance_level_k_over_p is the stored chance_k_over_p rounded to four decimals (the source computed
     round(k / p, 4) from the retained dimension; the stored value is k / p unrounded). margin_pre and
     margin_post are the stored margins (the source computed S minus the null mean); each is checked against
     S minus the null mean of the same stored row.
  5. A gate before anything is written: the rows that the same JSON stores for the data as distributed
     (s14_rows.as_distributed), put through this code, must give the submitted table cell for cell. This shows
     that the stored rows have the layout of the submitted table before the recovered ones take its place.
  6. The reproduce-before-writing loop of the source compared each row with the vendored file it had just been
     read from. Here the written CSV is read back and every cell is compared with the stored row.
  7. Every value written is recorded in tables/table_values.json with its file and field.

Unchanged from the source: the eighteen rows (three pairs x two weightings x k in {1, 3, 5}) in the same order,
the thirteen columns with the same names in the same order, and the way a row is written.

Usage (clone root):  .venv/bin/python -I -B docs/submission/plosone/revision/tables/src/build_layer2_dimension_table.py
"""
from __future__ import annotations

import csv
import sys

sys.dont_write_bytecode = True
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import SUPP, TABLES, Values, jget, rel

RV6 = "analysis/redteam/revision/rv6_bg_quoted_numbers.json"
SUBMITTED = SUPP / "table_S14_layer2_dimension.csv"
OUT = TABLES / "S14_Table.csv"

PAIRS = ("Human_Macaque", "Human_Marmoset", "Macaque_Marmoset")
SCHEMES = ("W0_unscaled", "W2_schemeB")
KS = (1, 3, 5)

COLUMNS = [
    "pair", "weighting", "k",
    "retained_dimension_p", "chance_level_k_over_p",
    "S_pre", "null_mean_pre", "margin_pre", "p_pre",
    "S_post", "null_mean_post", "margin_post", "p_post",
]


def build_rows(column, values=None):
    """The eighteen rows from one column of s14_rows ('as_distributed' or 'recovered_counts')."""
    rows = []
    for pair in PAIRS:
        for scheme in SCHEMES:
            for k in KS:
                arm = {}
                for name in ("pre", "post"):
                    sel = {"pair": pair, "scheme": scheme, "k": k, "arm": name}
                    arm[name] = {key: jget(RV6, ["s14_rows", column, sel, key])
                                 for key in ("retained_dim", "chance_k_over_p", "S", "null_mean", "margin", "p")}
                    s, mean, margin = (arm[name][key][0] for key in ("S", "null_mean", "margin"))
                    if margin != s - mean:
                        raise SystemExit(f"{pair} {scheme} k={k} {name}: the stored margin is not S minus the null mean")
                for key in ("retained_dim", "chance_k_over_p"):
                    if arm["pre"][key][0] != arm["post"][key][0]:
                        raise SystemExit(f"{pair} {scheme} k={k}: {key} differs between the two arms")
                p_dim = int(arm["pre"]["retained_dim"][0])
                if arm["pre"]["chance_k_over_p"][0] != k / p_dim:
                    raise SystemExit(f"{pair} {scheme} k={k}: the stored chance level is not k / p")
                row = {
                    "pair": pair.replace("_", "-"),
                    "weighting": scheme,
                    "k": k,
                    "retained_dimension_p": p_dim,
                    "chance_level_k_over_p": round(arm["pre"]["chance_k_over_p"][0], 4),
                    "S_pre": arm["pre"]["S"][0],
                    "null_mean_pre": arm["pre"]["null_mean"][0],
                    "margin_pre": arm["pre"]["margin"][0],
                    "p_pre": arm["pre"]["p"][0],
                    "S_post": arm["post"]["S"][0],
                    "null_mean_post": arm["post"]["null_mean"][0],
                    "margin_post": arm["post"]["margin"][0],
                    "p_post": arm["post"]["p"][0],
                }
                rows.append(row)
                if values is not None:
                    label = "%d (%s, %s, k = %d)" % (len(rows) + 1, row["pair"], scheme, k)
                    values.add("", label, "retained_dimension_p", row["retained_dimension_p"], RV6,
                               arm["pre"]["retained_dim"][1])
                    values.add("", label, "chance_level_k_over_p", row["chance_level_k_over_p"], RV6,
                               arm["pre"]["chance_k_over_p"][1], source_value=arm["pre"]["chance_k_over_p"][0],
                               rule="rounded to 4 decimals, as in the submitted table")
                    for name in ("pre", "post"):
                        for col, key in (("S", "S"), ("null_mean", "null_mean"), ("margin", "margin"), ("p", "p")):
                            values.add("", label, "%s_%s" % (col, name), row["%s_%s" % (col, name)], RV6,
                                       arm[name][key][1])
    if len(rows) != 18:
        raise SystemExit(f"expected 18 rows, built {len(rows)}")
    return rows


def write_csv(path, rows):
    with path.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    with SUBMITTED.open(newline="") as fh:
        submitted = list(csv.DictReader(fh))
    if list(submitted[0]) != COLUMNS or len(submitted) != 18:
        raise SystemExit("the submitted table does not have the eighteen rows and thirteen columns expected")

    # Gate (change 5): the rows stored for the data as distributed give the submitted table cell for cell.
    gate_rows = build_rows("as_distributed")
    gate = [{c: str(r[c]) for c in COLUMNS} for r in gate_rows]
    differing = [(i + 2, c) for i, (a, b) in enumerate(zip(gate, submitted)) for c in COLUMNS if a[c] != b[c]]
    if differing:
        raise SystemExit(f"gate failed: {len(differing)} cells of the as-distributed rows differ from the "
                         f"submitted table, first {differing[:5]}; nothing written")
    print(f"gate: the as-distributed rows of {RV6} give the submitted table, "
          f"{len(gate) * len(COLUMNS)} cells of {len(gate) * len(COLUMNS)} equal as written")

    values = Values("S14 Table")
    rows = build_rows("recovered_counts", values)
    for r, s in zip(rows, submitted):
        if (r["pair"], r["weighting"], str(r["k"])) != (s["pair"], s["weighting"], s["k"]):
            raise SystemExit("the rows are not in the order of the submitted table")
    write_csv(OUT, rows)

    # Read the written file back (change 6): header, row keys and every value against the stored rows.
    with OUT.open(newline="") as fh:
        back = list(csv.DictReader(fh))
    if [c for c in back[0]] != COLUMNS:
        raise SystemExit(f"CSV header round-trip mismatch: {list(back[0])}")
    compared = 0
    for b, r in zip(back, rows):
        for c in COLUMNS:
            if b[c] != str(r[c]):
                raise SystemExit(f"read back: {r['pair']} {r['weighting']} k={r['k']} {c} differs from the stored row")
            compared += 1
    n_changed = sum(1 for b, s in zip(back, submitted) for c in COLUMNS if b[c] != s[c])
    n_values, _ = values.save()

    print(f"read back: {compared} cells equal to the stored rows; {n_values} values recorded "
          f"(the three key columns of each row are not values)")
    print(f"cells that differ from the submitted table: {n_changed} of {len(back) * len(COLUMNS)}")
    print(f"{'pair':<18}{'weighting':<13}{'k':>2}{'p':>4}{'k/p':>8}"
          f"{'S_pre':>9}{'S_post':>9}{'margin_pre':>12}{'margin_post':>13}{'p_post':>11}")
    for r in rows:
        print(f"{r['pair']:<18}{r['weighting']:<13}{r['k']:>2}{r['retained_dimension_p']:>4}"
              f"{r['chance_level_k_over_p']:>8.4f}{r['S_pre']:>9.4f}{r['S_post']:>9.4f}"
              f"{r['margin_pre']:>12.6f}{r['margin_post']:>13.6f}{r['p_post']:>11.3g}")
    print(f"wrote {rel(OUT)}")


if __name__ == "__main__":
    main()
