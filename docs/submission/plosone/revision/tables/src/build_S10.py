"""build_S10.py: S10 Table of the review copy (brief 10A, Part 3), rebuilt.

The marker-similarity-stratified null at every number of groups K from 1 to 20 under both clusterings (Ward
linkage and average linkage on correlation distance), with the two anchor rows and the last row of the submitted
table kept. No analysis is run: every value is read from a stored result file.

Rows, in this order
  1. the K = 1 anchor of the submitted table        analysis/sensitivity_analyses/markernull_results.json
                                                    (ward_sweep.1, the 100,000-permutation run the submitted
                                                    writer used), with the two group counts that file does not
                                                    store taken from the same partition in the sweep of RV2
  2. the lineage anchor of the submitted table      obs/null: markernull_results.json, anchors.lineage (the
                                                    10,000-permutation gate run). That file stores no p for
                                                    its anchor; the anchor repeats the test of S13 row T02,
                                                    and the p and the block sizes are read from that test's
                                                    result file, output/validation/lineage_stratified/
                                                    lineage_stratified_results.json. The three group counts of
                                                    this row are counted from the stored block sizes.
  3. Ward linkage, K = 1 to 20                      analysis/redteam/revision/rv2_partition_structure.json,
  4. correlation linkage, K = 1 to 20               step2_sweep (100,000 permutations each)
  5. the last row of the submitted table            markernull_results.json, monotonicity (a Spearman
                                                    correlation, not a partition; kept because the caption
                                                    still gives it)

Columns
  partition, linkage, K            which row; the labels are those of the submitted table, with K replaced
  obs_null                         three decimals, as the submitted table
  p                                written as the submitted table writes it ('%.1e'; '%.2f' in the last row)
  n_permutations                   permutations behind obs_null and p
  group_sizes                      sizes of the groups, largest first
  n_groups, n_singleton_groups, n_nonsingleton_groups
  n_within_group_relabelings       the number of distinct within-group relabelings, where a file stores it
  log10_n_within_group_relabelings its base-10 logarithm, three decimals

A cell that does not apply to its row holds "-", as in the submitted table. A cell whose value no stored result
holds is left empty and is listed in tables/table_values.json under "empty".

Checks before anything is written (the build stops if one fails): the three kept rows equal the submitted rows in
every cell both have; for the 20 runs that markernull_results.json also holds, obs/null and p as written here
equal those of that file as written; the group sizes of the two files agree; each linkage has K = 1 to 20 once.

Writes tables/S10_Table.csv and the entries of S10 Table in tables/table_values.json.

Usage (clone root):  .venv/bin/python -I -B docs/submission/plosone/revision/tables/src/build_S10.py
"""
import csv
import re
import sys

sys.dont_write_bytecode = True
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import SUPP, TABLES, Values, jget, rel

MN = "analysis/sensitivity_analyses/markernull_results.json"
RV2 = "analysis/redteam/revision/rv2_partition_structure.json"
LIN = "output/validation/lineage_stratified/lineage_stratified_results.json"
SUBMITTED = SUPP / "table_S10_markernull.csv"
OUT = TABLES / "S10_Table.csv"

COLUMNS = ["partition", "linkage", "K", "obs_null", "p", "n_permutations", "group_sizes", "n_groups",
           "n_singleton_groups", "n_nonsingleton_groups", "n_within_group_relabelings",
           "log10_n_within_group_relabelings"]
NA = "-"
KS = range(1, 21)


def fail(message):
    sys.exit("build_S10: STOPPED: " + message)


def sizes_text(sizes):
    return ", ".join(str(s) for s in sorted(sizes, reverse=True))


def main():
    with SUBMITTED.open(newline="", encoding="utf-8") as fh:
        submitted = list(csv.DictReader(fh))
    labels = [r["partition"] for r in submitted]
    k1_label, lineage_label, last_label = labels[0], labels[1], labels[-1]
    patterns = {}
    for label in labels[2:-1]:
        found = re.fullmatch(r"(.*K=)(\d+)( \((.*)\))", label)
        if not found:
            fail("a row label of the submitted table has an unexpected form: %r" % label)
        patterns[found.group(4)] = (found.group(1), found.group(3))
    if len(patterns) != 2:
        fail("the submitted table does not name two clusterings: %r" % sorted(patterns))
    # the stored key of each linkage -> the submitted label pattern that names it
    link_pattern = {}
    for stored in ("ward", "correlation"):
        hits = [name for name in patterns if name.lower().startswith(stored)]
        if len(hits) != 1:
            fail("no single submitted label for the linkage %r" % stored)
        link_pattern[stored] = patterns[hits[0]]

    values = Values("S10 Table")
    rows = []

    def put(row, label, column, value, source, field, **more):
        row[column] = value
        values.add("", label, column, value, source, field, **more)

    # ---- 1. the K = 1 anchor ------------------------------------------------------------------------------------
    row = {c: NA for c in COLUMNS}
    row["partition"] = k1_label
    sub = submitted[0]
    v, f = jget(MN, ["ward_sweep", "1", "obs_null_100k"])
    put(row, k1_label, "obs_null", round(v, 3), MN, f, source_value=v, rule="rounded to 3 decimals")
    v, f = jget(MN, ["ward_sweep", "1", "p_100k"])
    put(row, k1_label, "p", "%.1e" % v, MN, f, source_value=v, rule="written '%.1e', as the submitted table")
    v, f = jget(MN, ["meta", "n_perm_reported"])
    put(row, k1_label, "n_permutations", v, MN, f)
    sizes, f = jget(MN, ["ward_sweep", "1", "sizes"])
    put(row, k1_label, "group_sizes", sizes_text(sizes), MN, f)
    v, f = jget(MN, ["ward_sweep", "1", "n_nonsingleton"])
    put(row, k1_label, "n_nonsingleton_groups", v, MN, f)
    v, f = jget(MN, ["ward_sweep", "1", "log10_permspace"])
    put(row, k1_label, "log10_n_within_group_relabelings", round(v, 3), MN, f, source_value=v,
        rule="rounded to 3 decimals")
    sel = ["step2_sweep", "ward", {"K_requested": 1}]
    if jget(RV2, sel + ["group_sizes"])[0] != sizes:
        fail("the K = 1 partition of the two result files differs")
    row["K"] = jget(RV2, sel + ["K_requested"])[0]
    v, f = jget(RV2, sel + ["n_groups"])
    put(row, k1_label, "n_groups", v, RV2, f, rule="the same partition in the sweep of RV2")
    v, f = jget(RV2, sel + ["n_singleton_types"])
    put(row, k1_label, "n_singleton_groups", v, RV2, f, rule="the same partition in the sweep of RV2")
    v, f = jget(RV2, sel + ["n_within_group_permutations"])
    if v is None:
        row["n_within_group_relabelings"] = ""
        values.add_empty("", k1_label, "n_within_group_relabelings",
                         "%s stores no exact number for this partition (%s is null); the log10 column is filled"
                         % (RV2, f))
    else:
        put(row, k1_label, "n_within_group_relabelings", v, RV2, f)
    for column, name in (("obs_null", "obs_null"), ("p", "p_100k"),
                         ("n_nonsingleton_groups", "n_nonsingleton_groups")):
        if str(row[column]) != sub[name]:
            fail("the K = 1 anchor differs from the submitted row in %s: %r against %r"
                 % (column, row[column], sub[name]))
    rows.append(row)

    # ---- 2. the lineage anchor -----------------------------------------------------------------------------------
    row = {c: NA for c in COLUMNS}
    row["partition"] = lineage_label
    sub = submitted[1]
    v, f = jget(MN, ["anchors", "lineage", "obs_null_10k"])
    put(row, lineage_label, "obs_null", round(v, 3), MN, f, source_value=v, rule="rounded to 3 decimals")
    v, f = jget(LIN, ["stratified_null", "p_value"])
    put(row, lineage_label, "p", "%.1e" % v, LIN, f, source_value=v,
        rule="written '%.1e'; the p of the same test as S13 row T02 stores it: the marker-null result file "
             "stores no p for its anchor. The submitted table printed '<1e-4'")
    v, f = jget(LIN, ["n_permutations"])
    put(row, lineage_label, "n_permutations", v, LIN, f)
    if jget(MN, ["meta", "n_perm_gate"])[0] != v:
        fail("the lineage anchor and the test of T02 use different numbers of permutations")
    blocks, f = jget(LIN, ["lineage_blocks"])
    block_sizes = [b["n_types"] for b in blocks.values()]
    put(row, lineage_label, "group_sizes", sizes_text(block_sizes), LIN, f + ".<block>.n_types")
    counted = "counted from the stored block sizes (%s)" % sizes_text(block_sizes)
    put(row, lineage_label, "n_groups", len(block_sizes), LIN, f + ".<block>.n_types", rule=counted)
    put(row, lineage_label, "n_singleton_groups", sum(1 for s in block_sizes if s == 1), LIN,
        f + ".<block>.n_types", rule=counted)
    put(row, lineage_label, "n_nonsingleton_groups", sum(1 for s in block_sizes if s > 1), LIN,
        f + ".<block>.n_types", rule=counted)
    for column in ("n_within_group_relabelings", "log10_n_within_group_relabelings"):
        row[column] = ""
        values.add_empty("", lineage_label, column, "no stored result holds it for the lineage partition")
    if str(row["obs_null"]) != sub["obs_null"] or str(row["n_nonsingleton_groups"]) != sub["n_nonsingleton_groups"]:
        fail("the lineage anchor differs from the submitted row")
    rows.append(row)

    # ---- 3 and 4. the two sweeps ----------------------------------------------------------------------------------
    deposited = {"ward": "ward_sweep", "correlation": "correlation_linkage"}
    compared = 0
    for link in ("ward", "correlation"):
        seen = [r["K_requested"] for r in jget(RV2, ["step2_sweep", link])[0]]
        if seen != list(KS):
            fail("the %s sweep does not hold K = 1 to 20 once each, in order" % link)
        head, tail = link_pattern[link]
        for k in KS:
            sel = ["step2_sweep", link, {"K_requested": k}]
            label = "%s%d%s" % (head, k, tail)
            row = {c: NA for c in COLUMNS}
            row["partition"] = label
            row["linkage"] = jget(RV2, sel + ["linkage"])[0]
            row["K"] = k
            v, f = jget(RV2, sel + ["obs_null"])
            put(row, label, "obs_null", round(v, 3), RV2, f, source_value=v, rule="rounded to 3 decimals")
            obs = v
            v, f = jget(RV2, sel + ["p"])
            put(row, label, "p", "%.1e" % v, RV2, f, source_value=v, rule="written '%.1e', as the submitted table")
            p = v
            v, f = jget(RV2, sel + ["n_perm"])
            put(row, label, "n_permutations", v, RV2, f)
            sizes, f = jget(RV2, sel + ["group_sizes"])
            put(row, label, "group_sizes", sizes_text(sizes), RV2, f)
            v, f = jget(RV2, sel + ["n_groups"])
            put(row, label, "n_groups", v, RV2, f)
            if v != len(sizes) or v != k:
                fail("%s: the number of groups is not K" % label)
            v, f = jget(RV2, sel + ["n_singleton_types"])
            put(row, label, "n_singleton_groups", v, RV2, f)
            v, f = jget(RV2, sel + ["n_nonsingleton_groups"])
            put(row, label, "n_nonsingleton_groups", v, RV2, f)
            v, f = jget(RV2, sel + ["n_within_group_permutations"])
            if v is None:
                row["n_within_group_relabelings"] = ""
                values.add_empty("", label, "n_within_group_relabelings",
                                 "%s stores no exact number for this partition (%s is null: the script keeps "
                                 "the exact number only where its log10 is below 15); the log10 column is filled"
                                 % (RV2, f))
            else:
                put(row, label, "n_within_group_relabelings", v, RV2, f)
            v, f = jget(RV2, sel + ["log10_n_within_group_permutations"])
            put(row, label, "log10_n_within_group_relabelings", round(v, 3), RV2, f, source_value=v,
                rule="rounded to 3 decimals")
            # the runs that the deposited result file also holds
            try:
                dep_obs = jget(MN, [deposited[link], str(k), "obs_null_100k"])[0]
                dep_p = jget(MN, [deposited[link], str(k), "p_100k"])[0]
            except KeyError:
                dep_obs = None
            if dep_obs is not None:
                if round(dep_obs, 3) != round(obs, 3) or "%.1e" % dep_p != "%.1e" % p:
                    fail("%s: the deposited run and the sweep of RV2 differ as written" % label)
                compared += 1
                if link == "ward":
                    if jget(MN, ["ward_sweep", str(k), "sizes"])[0] != sizes:
                        fail("%s: the group sizes of the two result files differ" % label)
            rows.append(row)
    # the submitted sweep rows are still what the table says
    by_label = {r["partition"]: r for r in rows}
    for sub in submitted[2:-1]:
        row = by_label.get(sub["partition"])
        if row is None:
            fail("the submitted row %r has no row in the rebuilt table" % sub["partition"])
        if str(row["obs_null"]) != sub["obs_null"] or row["p"] != sub["p_100k"]:
            fail("the rebuilt row %r differs from the submitted one: %s %s against %s %s"
                 % (sub["partition"], row["obs_null"], row["p"], sub["obs_null"], sub["p_100k"]))
        if sub["n_nonsingleton_groups"] != NA and str(row["n_nonsingleton_groups"]) != sub["n_nonsingleton_groups"]:
            fail("the rebuilt row %r differs from the submitted one in n_nonsingleton_groups" % sub["partition"])

    # ---- 5. the last row of the submitted table -------------------------------------------------------------------
    row = {c: NA for c in COLUMNS}
    row["partition"] = last_label
    sub = submitted[-1]
    v, f = jget(MN, ["monotonicity", "spearman_rho"])
    put(row, last_label, "obs_null", round(v, 3), MN, f, source_value=v,
        rule="rounded to 3 decimals; a Spearman correlation, in the column the submitted table puts it in")
    v, f = jget(MN, ["monotonicity", "spearman_p"])
    put(row, last_label, "p", "%.2f" % v, MN, f, source_value=v, rule="written '%.2f', as the submitted table")
    if str(row["obs_null"]) != sub["obs_null"] or row["p"] != sub["p_100k"]:
        fail("the last row differs from the submitted one")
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
    print("rows: %d (2 anchors, %d Ward, %d correlation linkage, 1 correlation row); columns: %d"
          % (len(rows), len(KS), len(KS), len(COLUMNS)))
    print("checks: the three kept rows and the %d submitted sweep rows equal the submitted table as written; "
          "%d runs equal the deposited result file as written" % (len(submitted) - 3, compared))
    print("values recorded: %d; cells left empty and listed: %d" % (n_values, n_empty))
    for r in rows:
        print("  %-46s %-12s %-3s %-7s %-8s %-7s %-28s %s" % (r["partition"][:46], r["linkage"], r["K"], r["obs_null"],
                                                                r["p"], r["n_permutations"],
                                                                r["n_within_group_relabelings"],
                                                                r["log10_n_within_group_relabelings"]))
    print("wrote", rel(OUT))


if __name__ == "__main__":
    main()
