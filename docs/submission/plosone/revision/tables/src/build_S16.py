"""build_S16.py: S16 Table of the review copy (brief 10A, Part 3; second pass, Part 2), new.

Concordance of per-type rankings between species pairs in two harmonized, within-protocol atlases. No analysis is
run: every value is read from a stored result file.

Basal ganglia (the recovered counts)   analysis/redteam/revision/rv7_bg_harmonized_concordance.json, block
                                       recovered_counts: the three pairings of species pairs on the 50 common
                                       types (g2_comparisons, c3_comparisons) and the medians over the pairings.
Cortex                                 the stored result that holds this series is
                                       analysis/redteam/gate2/g2_cross_arm_concordance.json (the correlations and
                                       their intervals) with analysis/redteam/gate2/c3_distinctiveness_control.json
                                       (the adjusted values): the designs rhesus_trio, marmoset_trio and
                                       no_shared_arm. These are the two files that row T186 of the closed
                                       inventory names. RV7 read the cortex files again and found them to be
                                       log1p CP10K of counts, and its run returned every number of the two files
                                       (rv7 json, reproduces_gate2), so the cortex values are those stored there.
                                       The fourth design of those files, 'hmba', is the basal ganglia on the
                                       matrix as distributed; it is replaced by the recovered counts and is not
                                       written.

Rows: for each atlas and design, one row per pairing and measure (6 measures), then one row per measure with the
median over the pairings where the design has more than one pairing. 78 rows.

Columns
  atlas                           the two labels that the caption of S16 Table uses in the supporting input file
  design                          the stored name of the design (cortex); for the basal ganglia, the number
                                  of pairings (each shares another species)
  pairing                         the two species pairs compared, as stored; or 'median over the pairings'
  shared_species                  the species that the two pairs share, as stored; '-' where there is none
  n_types                         types common to the pairs
  measure                         the name of the measure as S15 Table writes it, taken from where build_S15.py
                                  holds the six names (measure_labels: read from the sentence of section 16 of
                                  S1 Text in the supporting input file). Second pass of brief 10A: the first build
                                  wrote the stored name here (procrustes_residual, pearson_dist, spearman_dist,
                                  euclidean, pearson_dist_genestd, pearson_dist_specificity). Rows, their order
                                  and every number are as in the first build.
  rho, fisher_ci95_*, bootstrap_ci95_*             Spearman correlation of the two pairs' per-type values
  adjusted_rho, adjusted_fisher_ci95_*, adjusted_bootstrap_ci95_*   after rank-residualization on the two
                                  distinctiveness norms and the smaller cell count
  raw_p, bonferroni_p, adjusted_raw_p, adjusted_bonferroni_p        from the closed inventory, for the rows that
                                  are in the inferential family (basal ganglia; Procrustes residual, raw
                                  correlation and gene-standardized correlation); '-' elsewhere
  s13_entry, s13_entry_adjusted   the numbers of those inventory rows

Correlations and interval ends are written with three decimals; p-values as the closed inventory writes them.

Checks before anything is written (the build stops if one fails): the adjusted block of a pairing names the same
pairs and the same unadjusted correlation as the unadjusted block; each family row's correlation equals the value
of its inventory row; the stored medians equal the medians of the three written pairings (six decimals).

Writes tables/S16_Table.csv and the entries of S16 Table in tables/table_values.json.

Usage (clone root):  .venv/bin/python -I -B docs/submission/plosone/revision/tables/src/build_S16.py
"""
import csv
import re
import statistics
import sys

sys.dont_write_bytecode = True
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "text" / "src"))
import proposed_inputs as P                                    # the parser of the two input files
from build_S15 import measure_labels                           # the names of the six measures, as S15 Table has them
from common import REVISION, TABLES, Values, csv_rows, jget, rel

RV7 = "analysis/redteam/revision/rv7_bg_harmonized_concordance.json"
G2 = "analysis/redteam/gate2/g2_cross_arm_concordance.json"
C3 = "analysis/redteam/gate2/c3_distinctiveness_control.json"
CLOSED = "analysis/redteam/revision/s13_inventory_closed_v2.csv"
OUT = TABLES / "S16_Table.csv"

COLUMNS = ["atlas", "design", "pairing", "shared_species", "n_types", "measure", "rho", "fisher_ci95_low",
           "fisher_ci95_high", "bootstrap_ci95_low", "bootstrap_ci95_high", "adjusted_rho",
           "adjusted_fisher_ci95_low", "adjusted_fisher_ci95_high", "adjusted_bootstrap_ci95_low",
           "adjusted_bootstrap_ci95_high", "raw_p", "bonferroni_p", "adjusted_raw_p", "adjusted_bonferroni_p",
           "s13_entry", "s13_entry_adjusted"]
NA = "-"
MEASURES = ["procrustes_residual", "pearson_dist", "spearman_dist", "euclidean", "pearson_dist_genestd",
            "pearson_dist_specificity"]
MEDIAN_LABEL = "median over the pairings"
CORTEX_DESIGNS = ["rhesus_trio", "marmoset_trio", "no_shared_arm"]
# Inventory rows of the basal-ganglia pairings, in the stored order of the pairings: unadjusted, adjusted.
FAMILY = {
    0: {"procrustes_residual": ("T156", "T157"), "pearson_dist": ("T158", "T159"),
        "pearson_dist_genestd": ("T160", "T161")},
    1: {"procrustes_residual": ("T162", "T163"), "pearson_dist": ("T164", "T165"),
        "pearson_dist_genestd": ("T166", "T167")},
    2: {"procrustes_residual": ("T168", "T169"), "pearson_dist": ("T170", "T171"),
        "pearson_dist_genestd": ("T172", "T173")},
}


def fail(message):
    sys.exit("build_S16: STOPPED: " + message)


def f3(value):
    return "%.3f" % value


def main():
    supp = P.parse_supporting(REVISION / "inputs" / "SUPPORTING_TEXT_PROPOSED.md")
    caption = [p for e in supp["caption_entries"] if e["action"] == "new_captions" for p in e["paragraphs"]
               if p.startswith("S16 Table.")]
    if len(caption) != 1:
        fail("the caption of S16 Table was not found once in the supporting input file")
    # the second issue of the caption sets a parenthesis between the second label and its colon
    atlas_labels = re.findall(r"(?:^|\. )([A-Z][a-z]+(?: [a-z]+)?)(?: \([^)]*\))?: ", caption[0])
    if len(atlas_labels) != 2:
        fail("the caption of S16 Table does not name two atlases before a colon: %r" % atlas_labels)
    bg_label, cortex_label = atlas_labels
    labels = measure_labels(supp)
    if sorted(labels) != sorted(MEASURES):
        fail("build_S15.py does not hold a name for each of the six measures: %r" % sorted(labels))
    closed = {r["number"]: r for r in csv_rows(CLOSED)}

    values = Values("S16 Table")
    rows = []

    def pairing_rows(atlas, design, source_g2, sel_g2, source_c3, sel_c3, shared, index, family):
        pairs, _ = jget(source_g2, sel_g2 + ["pairs"])
        if jget(source_c3, sel_c3 + ["pairs"])[0] != pairs:
            fail("%s, %s, pairing %d: the adjusted block names other pairs" % (atlas, design, index))
        pairing = " vs ".join(pairs)
        written = {}
        for measure in MEASURES:
            name = "%s, %s, %s, %s" % (atlas, design, pairing, labels[measure])
            row = {c: NA for c in COLUMNS}
            row.update(atlas=atlas, design=design, pairing=pairing, shared_species=shared or NA,
                       measure=labels[measure])

            def put(column, value, source, field, **more):
                row[column] = value
                values.add("", name, column, value, source, field, **more)

            base = sel_g2 + ["concordance", measure]
            rho, rho_field = jget(source_g2, base + ["rho"])
            n, n_field = jget(source_g2, base + ["n"])
            put("n_types", n, source_g2, n_field)
            put("rho", f3(rho), source_g2, rho_field, source_value=rho, rule="written with three decimals")
            for column, key in (("fisher_ci95", "ci95_fisher"), ("bootstrap_ci95", "ci95_bootstrap")):
                ci, ci_field = jget(source_g2, base + [key])
                put(column + "_low", f3(ci[0]), source_g2, ci_field + "[0]", source_value=ci[0],
                    rule="written with three decimals")
                put(column + "_high", f3(ci[1]), source_g2, ci_field + "[1]", source_value=ci[1],
                    rule="written with three decimals")
            adj_base = sel_c3 + ["metrics", measure]
            if abs(jget(source_c3, adj_base + ["unadjusted"])[0] - rho) > 1e-12:
                fail("%s: the adjusted block holds another unadjusted correlation" % name)
            adj, adj_field = jget(source_c3, adj_base + ["adjusted"])
            put("adjusted_rho", f3(adj), source_c3, adj_field, source_value=adj, rule="written with three decimals")
            for column, key in (("adjusted_fisher_ci95", "adjusted_ci95_fisher"),
                                ("adjusted_bootstrap_ci95", "adjusted_ci95_bootstrap")):
                ci, ci_field = jget(source_c3, adj_base + [key])
                put(column + "_low", f3(ci[0]), source_c3, ci_field + "[0]", source_value=ci[0],
                    rule="written with three decimals")
                put(column + "_high", f3(ci[1]), source_c3, ci_field + "[1]", source_value=ci[1],
                    rule="written with three decimals")
            if family and measure in family:
                number, adjusted_number = family[measure]
                for num, value in ((number, rho), (adjusted_number, adj)):
                    if abs(float(closed[num]["value"]) - value) > 5e-7:
                        fail("%s: %s is not the value %s of inventory row %s"
                             % (name, value, closed[num]["value"], num))
                    if int(closed[num]["n"]) != n:
                        fail("%s: n differs from inventory row %s" % (name, num))
                put("raw_p", closed[number]["raw_p"], CLOSED, "row[number=%s].raw_p" % number)
                put("bonferroni_p", closed[number]["corrected_p"], CLOSED, "row[number=%s].corrected_p" % number)
                put("adjusted_raw_p", closed[adjusted_number]["raw_p"], CLOSED,
                    "row[number=%s].raw_p" % adjusted_number)
                put("adjusted_bonferroni_p", closed[adjusted_number]["corrected_p"], CLOSED,
                    "row[number=%s].corrected_p" % adjusted_number)
                row["s13_entry"], row["s13_entry_adjusted"] = number, adjusted_number
            rows.append(row)
            written[measure] = (rho, adj, n)
        return written

    def median_rows(atlas, design, shared, per_pairing, source_g2, sel_g2, source_c3, sel_c3):
        for measure in MEASURES:
            name = "%s, %s, %s, %s" % (atlas, design, MEDIAN_LABEL, labels[measure])
            row = {c: NA for c in COLUMNS}
            row.update(atlas=atlas, design=design, pairing=MEDIAN_LABEL, shared_species=shared or NA,
                       measure=labels[measure])
            med, med_field = jget(source_g2, sel_g2 + [measure])
            adj, adj_field = jget(source_c3, sel_c3 + [measure, "adjusted"])
            if abs(jget(source_c3, sel_c3 + [measure, "unadjusted"])[0] - med) > 1e-12:
                fail("%s: the two files store different unadjusted medians" % name)
            if round(statistics.median(w[measure][0] for w in per_pairing), 6) != round(med, 6) or \
                    round(statistics.median(w[measure][1] for w in per_pairing), 6) != round(adj, 6):
                fail("%s: the stored median is not the median of the pairings written" % name)
            ns = {w[measure][2] for w in per_pairing}
            row["n_types"] = ns.pop() if len(ns) == 1 else NA
            row["rho"] = f3(med)
            values.add("", name, "rho", f3(med), source_g2, med_field, source_value=med,
                       rule="written with three decimals")
            row["adjusted_rho"] = f3(adj)
            values.add("", name, "adjusted_rho", f3(adj), source_c3, adj_field, source_value=adj,
                       rule="written with three decimals")
            rows.append(row)

    # ---- basal ganglia, on the recovered counts ---------------------------------------------------------------
    n_bg = len(jget(RV7, ["recovered_counts", "g2_comparisons"])[0])
    bg_design = "%d pairings" % n_bg
    per = []
    for i in range(n_bg):
        shared, _ = jget(RV7, ["recovered_counts", "g2_comparisons", i, "shared_arm"])
        per.append(pairing_rows(bg_label, bg_design, RV7, ["recovered_counts", "g2_comparisons", i],
                                RV7, ["recovered_counts", "c3_comparisons", i], shared, i, FAMILY[i]))
    median_rows(bg_label, bg_design, None, per, RV7, ["recovered_counts", "g2_median_over_pairings"],
                RV7, ["recovered_counts", "c3_median_over_pairings"])
    if jget(RV7, ["reproduces_gate2", "passed"])[0] is not True or \
            jget(RV7, ["cortex_is_log1p_cp10k_of_counts"])[0] is not True:
        fail("RV7 does not record that the cortex files are counts-based and that its run returned Gate 2")

    # ---- cortex -----------------------------------------------------------------------------------------------
    for design in CORTEX_DESIGNS:
        label = design.replace("_", " ")
        comparisons = jget(G2, ["designs", design, "comparisons"])[0]
        try:
            shared = jget(G2, ["designs", design, "shared_arm"])[0]
        except KeyError:
            shared = None
        per = []
        for i in range(len(comparisons)):
            per.append(pairing_rows(cortex_label, label, G2, ["designs", design, "comparisons", i],
                                    C3, ["designs", design, "comparisons", i], shared, i, None))
        if len(comparisons) > 1:
            median_rows(cortex_label, label, shared, per, G2, ["designs", design, "median_over_pairings"],
                        C3, ["designs", design, "median_over_pairings"])

    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    with OUT.open(newline="", encoding="utf-8") as fh:
        back = list(csv.DictReader(fh))
    if len(back) != len(rows) or any(b[c] != str(r[c]) for b, r in zip(back, rows) for c in COLUMNS):
        fail("the written file does not read back as built")
    n_values, n_empty = values.save()
    print("rows: %d; columns: %d; atlas labels read from the caption: %r, %r"
          % (len(rows), len(COLUMNS), bg_label, cortex_label))
    print("values recorded: %d; cells left empty and listed: %d" % (n_values, n_empty))
    for r in rows:
        if r["pairing"] == MEDIAN_LABEL or r["measure"] in (labels["procrustes_residual"],
                                                            labels["pearson_dist_genestd"]):
            print("  %-13s %-22s %-34s %-9s %2s %-24s %7s adj %7s  p %-11s %-11s %s %s" % (
                r["atlas"], r["design"], r["pairing"], r["shared_species"], r["n_types"], r["measure"], r["rho"],
                r["adjusted_rho"], r["raw_p"], r["bonferroni_p"], r["s13_entry"], r["s13_entry_adjusted"]))
    print("wrote", rel(OUT))


if __name__ == "__main__":
    main()
