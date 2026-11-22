"""build_S15.py: S15 Table of the review copy (brief 10A, Part 3; second pass, Part 2), new.

Agreement of per-type rankings between the primary pair and four further atlas pairs, for the Procrustes residual
and five alignment-free measures: 24 rows (6 measures x 4 pairs). No analysis is run. Each correlation is read from
the file that the matching row of the closed inventory (analysis/redteam/revision/s13_inventory_closed_v2.csv)
names; the intervals are read from the same result files; the raw and corrected p-values are those of the closed
inventory row.

Where each cell comes from
  measure, atlas_pair      labels. The six measure names and their order are read from the sentence of the new
                           section 16 of S1 Text in the supporting input file that lists the correlations; the four
                           pair names, 'arm replaced' and the order of the pairs are the rows of Table 1 in the main
                           input file.
  arm_replaced             Table 1 of the main input file (a label of the design, not a result)
  n_types, rho             Procrustes residual: Sun 2023 and PanSci, analysis/redteam/gate1/followup/
                           v8_matched_n_reruns.json (rows.<pair>.n, .matched_n_rho, stored at three decimals);
                           CellHint, analysis/harmonized_replication/sensitivity_analysis.csv (level 0, seed 42);
                           pan-Census, analysis/redteam/revision/rv10_pan_census_rebuild.json
                           (step4_ranking_at_matched_n_as_V8.corrected).
                           Alignment-free measures: Sun 2023, PanSci and CellHint, analysis/redteam/gate1/
                           gate1_genespace_concordance_results.json (cross_atlas.<pair>.metrics.<measure>);
                           pan-Census, rv10_pan_census_rebuild.json (step4_alternative_measures_as_1b.corrected.
                           metrics.<measure>). The gene-standardized correlation is read at full precision from
                           analysis/redteam/revision/rv18_pan_census_adjusted_genestd.json, as its inventory rows do.
  fisher_ci95_*            the Fisher 95% interval stored beside the correlation (for CellHint under the Procrustes
                           residual: v8_matched_n_reruns.json, rows 'CellHint (Level 0, deposited)')
  bootstrap_ci95_*         the percentile bootstrap interval stored beside the correlation. No result file stores
                           one for the four Procrustes-residual correlations: those eight cells hold '-', the dash
                           this table uses for a cell with no value (second pass: amendment 1 of the brief 10A
                           block of PLAN.md, rule 3; the first build left them empty). The caption says which
                           measures have a bootstrap interval.
  raw_p, bonferroni_p      the closed inventory, columns raw_p and corrected_p of the row in s13_entry
  adjusted_rho             gene-standardized measure only: rv18_pan_census_adjusted_genestd.json (gate.pairs.<pair>.
                           adjusted; pan-Census: pan_census.reading_A_v3_covariates_as_they_are.adjusted). Its
                           inventory row is in s13_entry_adjusted. '-' for the other measures.
  s13_entry                the number of the row of S13 Table that holds the same correlation

Correlations and interval ends are written with three decimals. p-values are written as the closed inventory
writes them.

Checks before anything is written (the build stops if one fails): the correlation and n of every row equal the
value and n of its inventory row (at three decimals); the number of types equals the 'Types' cell of Table 1; the
correlation read at full precision equals the three-decimal value stored beside the intervals.

Writes tables/S15_Table.csv and the entries of S15 Table in tables/table_values.json.

Usage (clone root):  .venv/bin/python -I -B docs/submission/plosone/revision/tables/src/build_S15.py
"""
import csv
import re
import sys

sys.dont_write_bytecode = True
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "text" / "src"))
import proposed_inputs as P                                    # the parser of the two input files
from common import REVISION, TABLES, Values, csv_rows, jget, rel

G1 = "analysis/redteam/gate1/gate1_genespace_concordance_results.json"
V8 = "analysis/redteam/gate1/followup/v8_matched_n_reruns.json"
RV10 = "analysis/redteam/revision/rv10_pan_census_rebuild.json"
RV18 = "analysis/redteam/revision/rv18_pan_census_adjusted_genestd.json"
SENS = "analysis/harmonized_replication/sensitivity_analysis.csv"
CLOSED = "analysis/redteam/revision/s13_inventory_closed_v2.csv"
OUT = TABLES / "S15_Table.csv"

COLUMNS = ["measure", "atlas_pair", "arm_replaced", "n_types", "rho", "fisher_ci95_low", "fisher_ci95_high",
           "bootstrap_ci95_low", "bootstrap_ci95_high", "raw_p", "bonferroni_p", "adjusted_rho", "s13_entry",
           "s13_entry_adjusted"]
NA = "-"

# The stored key of each measure, in the order of the sentence of section 16 (the Procrustes residual first), and
# the inventory rows of its four pairs in the order of Table 1 (Sun 2023, PanSci, CellHint, pan-Census).
MEASURES = [
    ("procrustes_residual", ["T25", "T26", "T27", "T28"]),
    ("pearson_dist_genestd", ["T115", "T116", "T117", "T118"]),
    ("pearson_dist", ["T111", "T112", "T113", "T114"]),
    ("spearman_dist", ["T119", "T120", "T121", "T122"]),
    ("euclidean", ["T123", "T124", "T125", "T126"]),
    ("pearson_dist_specificity", ["T127", "T128", "T129", "T130"]),
]
ADJUSTED_ROWS = ["T131", "T132", "T133", "T134"]
# The key under which each result file holds each pair, in the order of Table 1.
G1_KEYS = ["Sun2023 (mouse arm replaced)", "PanSci (mouse arm replaced)", "CellHint (human arm replaced)", None]
V8_KEYS = ["Sun2023", "PanSci", "CellHint (Level 0, deposited)", None]
RV18_KEYS = ["Sun2023", "PanSci", "CellHint", None]


def fail(message):
    sys.exit("build_S15: STOPPED: " + message)


def f3(value):
    return "%.3f" % value


def measure_labels(supp):
    """The names of the six measures as the paper writes them: {stored key: name}, in the order of MEASURES.

    They are read from the sentence of section 16 of S1 Text in the supporting input file that lists the
    correlations. build_S16.py takes the names from this function (second pass of brief 10A), so that the two
    tables name a measure alike.
    """
    section = [s for s in supp["new_sections"] if "Alternative per-type measures" in s["title"]]
    if len(section) != 1:
        fail("the section of S1 Text on the alternative measures was not found once")
    sentence = re.search(r"are: (.*?)\. By the Fisher interval", section[0]["paragraph"])
    if not sentence:
        fail("the sentence that lists the correlations was not found in section %d" % section[0]["number"])
    labels = []
    for part in sentence.group(1).split("; "):
        found = re.match(r"^(.*?) [+%s]" % chr(0x2212), part)
        if not found:
            fail("a part of the sentence has an unexpected form: %r" % part)
        labels.append(found.group(1))
    if len(labels) != len(MEASURES):
        fail("the sentence names %d measures, this script holds %d" % (len(labels), len(MEASURES)))
    return dict(zip([key for key, _ in MEASURES], labels))


def main():
    main_in = P.parse_main(REVISION / "inputs" / "MAIN_TEXT_PROPOSED.md")
    supp = P.parse_supporting(REVISION / "inputs" / "SUPPORTING_TEXT_PROPOSED.md")
    table1 = [e["table"] for e in main_in["entries"] if e["kind"] == "after" and "table" in e][0]
    pairs = [{"label": r[0], "arm": r[1], "types": int(r[2])} for r in table1["rows"]]
    if len(pairs) != 4:
        fail("Table 1 of the main input file does not hold four pairs")
    names = measure_labels(supp)
    labels = [names[key] for key, _ in MEASURES]

    closed = {r["number"]: r for r in csv_rows(CLOSED)}
    sens = [r for r in csv_rows(SENS) if r["level"] == "0_unharmonized" and r["seed"] == "42"]
    if len(sens) != 1:
        fail("sensitivity_analysis.csv does not hold one level-0 row with seed 42")

    values = Values("S15 Table")
    rows = []
    no_bootstrap = []
    for (key, numbers), label in zip(MEASURES, labels):
        for position, (pair, number) in enumerate(zip(pairs, numbers)):
            name = "%s, %s" % (label, pair["label"])
            row = {c: NA for c in COLUMNS}
            row.update(measure=label, atlas_pair=pair["label"], arm_replaced=pair["arm"], s13_entry=number)

            def put(column, value, source, field, **more):
                row[column] = value
                values.add("", name, column, value, source, field, **more)

            boot = None
            if key == "procrustes_residual":
                if position in (0, 1):
                    sel = ["rows", V8_KEYS[position]]
                    rho, rho_field = jget(V8, sel + ["matched_n_rho"])
                    n, n_field = jget(V8, sel + ["n"])
                    ci, ci_field = jget(V8, sel + ["matched_n_ci95"])
                    source, n_source, ci_source = V8, V8, V8
                elif position == 2:
                    rho, rho_field = float(sens[0]["rho"]), "row[level=0_unharmonized, seed=42].rho"
                    n, n_field = int(sens[0]["n_types"]), "row[level=0_unharmonized, seed=42].n_types"
                    ci, ci_field = jget(V8, ["rows", V8_KEYS[position], "matched_n_ci95"])
                    source, n_source, ci_source = SENS, SENS, V8
                else:
                    sel = ["step4_ranking_at_matched_n_as_V8", "corrected"]
                    rho, rho_field = jget(RV10, sel + ["matched_n_rho"])
                    n, n_field = jget(RV10, sel + ["n"])
                    ci, ci_field = jget(RV10, sel + ["matched_n_ci95_fisher"])
                    source, n_source, ci_source = RV10, RV10, RV10
            else:
                if position < 3:
                    sel = ["cross_atlas", G1_KEYS[position], "metrics", key]
                    block_source = G1
                else:
                    sel = ["step4_alternative_measures_as_1b", "corrected", "metrics", key]
                    block_source = RV10
                stored3, stored3_field = jget(block_source, sel + ["rho"])
                n, n_field = jget(block_source, sel + ["n"])
                ci, ci_field = jget(block_source, sel + ["ci95_fisher"])
                boot, boot_field = jget(block_source, sel + ["ci95_bootstrap"])
                n_source = ci_source = block_source
                if key == "pearson_dist_genestd":
                    if position < 3:
                        rho, rho_field = jget(RV18, ["gate", "pairs", RV18_KEYS[position], "raw"])
                    else:
                        rho, rho_field = jget(RV18, ["pan_census", "unadjusted", "rho"])
                    source = RV18
                    if f3(rho) != f3(stored3):
                        fail("%s: %s at full precision does not round to the %s stored beside the intervals"
                             % (name, rho, stored3))
                else:
                    rho, rho_field, source = stored3, stored3_field, block_source

            put("n_types", n, n_source, n_field)
            put("rho", f3(rho), source, rho_field, source_value=rho, rule="written with three decimals")
            put("fisher_ci95_low", f3(ci[0]), ci_source, ci_field + "[0]", source_value=ci[0],
                rule="written with three decimals")
            put("fisher_ci95_high", f3(ci[1]), ci_source, ci_field + "[1]", source_value=ci[1],
                rule="written with three decimals")
            if boot is None:
                # no result file stores a bootstrap interval for the correlation of the ranking by Procrustes
                # residual: the two cells keep the dash of a cell with no value (rule 3 of the amendment)
                no_bootstrap.append(name)
                for column in ("bootstrap_ci95_low", "bootstrap_ci95_high"):
                    row[column] = NA
            else:
                put("bootstrap_ci95_low", f3(boot[0]), block_source, boot_field + "[0]", source_value=boot[0],
                    rule="written with three decimals")
                put("bootstrap_ci95_high", f3(boot[1]), block_source, boot_field + "[1]", source_value=boot[1],
                    rule="written with three decimals")

            inventory = closed[number]
            if f3(float(inventory["value"])) != f3(rho):
                fail("%s: the correlation %s is not the value %s of inventory row %s"
                     % (name, f3(rho), inventory["value"], number))
            if int(inventory["n"]) != n or n != pair["types"]:
                fail("%s: n = %s; inventory row %s has %s and Table 1 has %s"
                     % (name, n, number, inventory["n"], pair["types"]))
            put("raw_p", inventory["raw_p"], CLOSED, "row[number=%s].raw_p" % number)
            put("bonferroni_p", inventory["corrected_p"], CLOSED, "row[number=%s].corrected_p" % number)

            if key == "pearson_dist_genestd":
                adjusted_number = ADJUSTED_ROWS[position]
                if position < 3:
                    adj, adj_field = jget(RV18, ["gate", "pairs", RV18_KEYS[position], "adjusted"])
                else:
                    adj, adj_field = jget(RV18, ["pan_census", "reading_A_v3_covariates_as_they_are", "adjusted"])
                if f3(float(closed[adjusted_number]["value"])) != f3(adj):
                    fail("%s: the adjusted value %s is not the value of inventory row %s"
                         % (name, f3(adj), adjusted_number))
                put("adjusted_rho", f3(adj), RV18, adj_field, source_value=adj, rule="written with three decimals")
                row["s13_entry_adjusted"] = adjusted_number
            rows.append(row)

    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    with OUT.open(newline="", encoding="utf-8") as fh:
        back = list(csv.DictReader(fh))
    if len(back) != len(rows) or any(b[c] != str(r[c]) for b, r in zip(back, rows) for c in COLUMNS):
        fail("the written file does not read back as built")
    n_values, n_empty = values.save()
    print("rows: %d (%d measures x %d pairs); columns: %d" % (len(rows), len(MEASURES), len(pairs), len(COLUMNS)))
    print("checks: every correlation and n equals its inventory row; n equals the 'Types' cell of Table 1")
    print("values recorded: %d; cells left empty and listed: %d" % (n_values, n_empty))
    print("rows with no stored bootstrap interval, whose two cells hold %r: %d (%s)"
          % (NA, len(no_bootstrap), "; ".join(no_bootstrap)))
    if any(r[c] == "" for r in rows for c in COLUMNS):
        fail("a cell is empty")
    for r in rows:
        print("  %-40s %-11s %-6s %2s  %7s [%7s, %7s]  boot [%7s, %7s]  p %-12s corr %-12s adj %-6s %s %s" % (
            r["measure"], r["atlas_pair"], r["arm_replaced"], r["n_types"], r["rho"], r["fisher_ci95_low"],
            r["fisher_ci95_high"], r["bootstrap_ci95_low"], r["bootstrap_ci95_high"], r["raw_p"], r["bonferroni_p"],
            r["adjusted_rho"], r["s13_entry"], r["s13_entry_adjusted"]))
    print("wrote", rel(OUT))


if __name__ == "__main__":
    main()
