#!/usr/bin/env python
"""s13_inventory_closed_v2.py: brief 9, second pass, step 4. The closed inventory with five rows changed.

Paper PONE-D-26-42571, revision. Rules: analysis/redteam/revision/PLAN.md, "Brief 9 (2026-11-22)" (commit 0cac763) and
"Brief 9, amendment 1 (2026-11-22)" (commit f465b79, committed alone before any script of this pass existed).

What this script does
---------------------
It imports s13_inventory_closed.py (which imports the final, ruled and draft scripts; all four stay as they are),
rebuilds the closed table through that script's own functions in the order of its main() (its lines 439 to 477), checks
that the result is the committed closed table cell for cell, and then changes five rows and nothing else:

  1. T217 takes the values of RV24 (rv24_marker_split_t217.json, the run with the marker list split): n, value, raw p.
     T34 and T35 take the fold and p of RV25 (rv25_marker_split_t34_t35.json, the run with the split). Each note keeps
     the submitted values and gives the reason: the submitted join matched whole cells of the marker list. T34 and T35
     are submitted family rows that now take a corrected value, so they are marked as the table marks such rows
     (the draft script's own correct(): status "corrected", block "A"; F5 of the brief 8 block).
  2. T49 and T50 take the value against the residual itself (ruling 5 of brief 9 and ruling 2 of amendment 1; lookup
     L9(b)): the stored value with the opposite sign. The note gives the stored value and its convention. The p stays.

Then every corrected p, status and headroom is computed again by the same functions at the same family, and the last
column (the status under the widest reading) as well. The corrected p is min(1, family size x raw p), so a row's
corrected p depends on that row alone; the script checks that every cell of every other row is unchanged.

It runs no analysis: it reads stored results. It writes s13_inventory_closed_v2.csv and s13_inventory_closed_v2.json
beside itself and nothing else. The closed table of brief 8 stays as it is.

Run:  .venv/bin/python -I -B analysis/redteam/revision/s13_inventory_closed_v2.py
"""
from __future__ import annotations

import sys

sys.dont_write_bytecode = True      # importing the earlier scripts must not leave a __pycache__ beside them

import ast
import csv
import datetime
import hashlib
import importlib.util
import json
from fractions import Fraction
from pathlib import Path

import numpy as np
import scipy
from scipy import stats

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REV = "analysis/redteam/revision/"
OUT_CSV = HERE / "s13_inventory_closed_v2.csv"
OUT_JSON = HERE / "s13_inventory_closed_v2.json"
CLOSED_PY, CLOSED_CSV, CLOSED_JSON = (REV + "s13_inventory_closed" + e for e in (".py", ".csv", ".json"))
RV24 = REV + "rv24_marker_split_t217.json"
RV25 = REV + "rv25_marker_split_t34_t35.json"
T49_FILE = "output/validation/t3e_chromatin/spearman_primary_result.json"
T50_FILE = "output/validation/t3e_enhancer/spearman_primary_result.json"
T49_TABLE = "output/validation/t3e_chromatin/rigidity_conservation_merged.csv"
T50_TABLE = "output/validation/t3e_enhancer/conservation_scores.csv"
RIGIDITY_LINE = ("scripts/t3e_step2_phastcons.py", 481, "df['rigidity_score'] = -df['residual_magnitude']")
K_EXPECTED = 175            # amendment 1: "Each row keeps its number and the family stays 175"
W_EXPECTED = 330            # brief 9, second pass, step 4: "the status under the widest reading, 330"
FIVE = ["T34", "T35", "T49", "T50", "T217"]


def sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


SHA_CLOSED_BEFORE = {rel: sha(rel) for rel in (CLOSED_PY, CLOSED_CSV, CLOSED_JSON)}

_spec = importlib.util.spec_from_file_location("s13_inventory_closed", HERE / "s13_inventory_closed.py")
closed = importlib.util.module_from_spec(_spec)
sys.modules["s13_inventory_closed"] = closed
_spec.loader.exec_module(closed)          # loads the final, ruled and draft scripts as well; none writes anything when imported
final, ruled, draft = closed.final, closed.ruled, closed.draft
check, jget, fmt = draft.check, draft.jget, closed.fmt
SHA_EARLIER_BEFORE = dict(closed.SHA_BEFORE)


def note_added_to_T218():
    """The sentence that the closed script's main() adds to the note of T218 (its lines 458 to 462), read from the source
    of that script so that it is word for word."""
    tree = ast.parse((ROOT / CLOSED_PY).read_text(encoding="utf-8"))
    main = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main"][0]
    found = [n for n in ast.walk(main) if isinstance(n, ast.AugAssign) and isinstance(n.op, ast.Add)
             and ast.unparse(n.target) == "by['T218']['note']"]
    ok = len(found) == 1 and isinstance(found[0].value, ast.Constant) and isinstance(found[0].value.value, str)
    check("the sentence the closed script adds to the note of T218 is read from its source (one statement, one string)", ok)
    return found[0].value.value


# ---------------------------------------------------------------------------------------------------------------
# the closed table, rebuilt through the closed script's own functions in the order of its main() (lines 439 to 477)
# ---------------------------------------------------------------------------------------------------------------
def build_closed():
    rows, by, k_final, ids, census, _, columns_final, wcol_final, _ = closed.build_final()
    closed.set_aside_inherited_checks()
    r221, _ = closed.ruling_B1("T221", by, census)
    r222, _ = closed.ruling_B2("T222", census)
    r223, _ = closed.ruling_B3_B4("T223", census)
    r224, b5 = closed.ruling_B5("T224", census)
    b6 = closed.ruling_B6(census)
    new = [r221, r222, r223, r224]
    rows.extend(new)
    for r in new:
        by[r["number"]] = r
    by["T218"]["note"] += note_added_to_T218()
    closed.apply_rv22(by)
    k = ruled.recompute(rows)
    W = closed.widest_closed(k, census, b5, b6)
    wcol = f"significance_status_at_{W['widest_reading']}"
    columns = [c for c in columns_final if c != wcol_final] + [wcol]
    for r in rows:
        r["membership_ground"] = r.get("_ground") or ruled.ground(r, *ids)
        r["significance_status"] = ruled.status_at(r, k)
        r["headroom"] = ruled.headroom(r)
        r[wcol] = ruled.status_at(r, W["widest_reading"])
    with open(ROOT / CLOSED_CSV, newline="", encoding="utf-8") as fh:
        committed = list(csv.DictReader(fh))
    mism = [(r["number"], c) for r, cr in zip(rows, committed) for c in columns if fmt(r[c], c) != cr[c]]
    check("the imported builder reproduces the committed closed CSV cell for cell",
          len(rows) == len(committed) == 219 and k == K_EXPECTED and W["widest_reading"] == W_EXPECTED
          and list(committed[0].keys()) == columns and [r["number"] for r in rows] == [c["number"] for c in committed] and not mism,
          f"{len(rows) * len(columns)} cells, {len(mism)} differ {mism[:5]}")
    return rows, by, k, ids, W, wcol, columns, committed, len(rows) * len(columns), len(mism)


# ---------------------------------------------------------------------------------------------------------------
# change 1: T217 (RV24), T34 and T35 (RV25)
# ---------------------------------------------------------------------------------------------------------------
def change_T217(by):
    d = draft.jload(RV24)
    ok = bool(d["gate"]["passed"]) and d["checks_failed"] == 0 and "stopped" not in d
    check("RV24: gate passed and none of its checks failed", ok)
    if not ok:
        return {"applied": False}
    t, on, off = d["T217"], d["run_split_on"]["values"], d["run_split_off"]["values"]
    j, rule = on["joint_null"], d["reading_rule"]["split_on"]
    r = by["T217"]
    check("T217: the closed table holds the values of the submitted join, which RV24 returned with the split off",
          r["n"] == t["submitted_join"]["n"] == 232 and r["value"] == t["submitted_join"]["value"] and r["raw_p"] == t["submitted_join"]["raw_p"],
          f"{r['n']}, {r['value']}, {r['raw_p']}")
    cnt, nd = t["count"], t["draws"]
    check("T217: RV24's p is (count + 1)/(draws + 1) at 50,000 draws, and the values are those of the run with the split on",
          t["raw_p"] == (cnt + 1) / (nd + 1) == j["p"] and nd == 50000 and t["n"] == on["set_size_once_the_census_genes_are_removed"]
          and t["value"] == on["median_conservation_percentile_of_the_set"] and cnt == j["count_of_null_medians_at_or_above_the_observed"])
    lo, hi = rule["percentile_2.5"], rule["percentile_97.5"]
    check("T217: the set's median lies between the 2.5th and 97.5th percentiles of the joint-null medians (reading rule of amendment 1)",
          lo <= t["value"] <= hi and rule["the_set's_median_lies"] == "between the two percentiles", f"{lo}, {t['value']}, {hi}")
    old = {"n": r["n"], "value": r["value"], "raw_p": r["raw_p"]}
    r.update(
        n=t["n"], value=t["value"], raw_p=t["raw_p"], raw_p_bound="",
        raw_p_how=(f"(count + 1)/(draws + 1) from the run of RV24 with the marker list split: {cnt:,} of {nd:,} null medians at or above "
                   f"the observed median; one-sided for enrichment, the p the submitted script computes (p_empirical)"),
        source_file=RV24, source_field="T217.raw_p (run_split_on.values.joint_null.p; both runs of the submitted script are in the same file)",
        note=r["note"] + (
            f" Brief 9, amendment 1 (RV24): the values above are those of the submitted join, which matched whole cells of the marker "
            f"list, so that {off['marker_genes_with_a_defined_C']} of the {on['marker_genes_with_a_defined_C']} marker genes with a defined "
            f"C entered ({off['set_size_once_the_census_genes_are_removed']} of {on['set_size_once_the_census_genes_are_removed']} once "
            f"the census genes are removed). With each cell split (brackets removed, split on commas, blanks trimmed) the set has "
            f"{t['n']} genes and a median of {t['value']:.4f}; the joint-null median is {j['median_of_the_null_medians']:.4f} and the "
            f"2.5th and 97.5th percentiles of the {nd:,} null medians are {lo:.4f} and {hi:.4f}; p = {cnt + 1:,}/{nd + 1:,}. The row "
            f"takes these values; with the split off RV24 returned the submitted ones exactly (its gate). Reading rule of amendment 1: "
            f"the set's median lies between the two percentiles, so the sentence stays, and the text gives the two medians."))
    r["_p_exact"] = Fraction(cnt + 1, nd + 1)
    return {"applied": True, "closed": old, "v2": {"n": r["n"], "value": r["value"], "raw_p": r["raw_p"]},
            "p_as_a_fraction": f"{cnt + 1}/{nd + 1}", "reading_rule": rule["outcome"]}


def change_T34_T35(by):
    d = draft.jload(RV25)
    ok = bool(d["gate"]["passed"]) and d["checks_failed"] == 0 and "stopped" not in d
    check("RV25: gate passed and none of its checks failed", ok)
    if not ok:
        return {"applied": False}
    out = {"applied": True}
    what = {"T34": "the background", "T35": "the expression-matched background"}
    for tid in ("T34", "T35"):
        b, a = d["before_and_after_the_split"][tid]["split_off"], d["before_and_after_the_split"][tid]["split_on"]
        sb, sa = b["as_the_script_stores_them"], a["as_the_script_stores_them"]
        r = by[tid]
        check(f"{tid}: the closed table holds the stored fold and p of the submitted run, which RV25 returned with the split off",
              r["value"] == sb["fold"] and r["raw_p"] == sb["p"] == b["p"] and r["status"] == "unchanged" and r["block"] == "",
              f"{r['value']}, {r['raw_p']}")
        old = {"value": r["value"], "raw_p": r["raw_p"], "status": r["status"], "block": r["block"]}
        draft.correct(
            by, tid, value=sa["fold"], raw_p=a["p"],
            raw_p_how=("hypergeometric p (scipy.stats.hypergeom.sf" + (", expression-matched background" if tid == "T35" else "")
                       + ") of the run of RV25, the submitted script with the marker list split"),
            source_file=RV25, source_field=f"before_and_after_the_split.{tid}.split_on (as_the_script_stores_them.fold; p)",
            note=(f"Brief 9, amendment 1 (RV25): the values above are those of the submitted join, which matched whole cells of the "
                  f"marker list, so that {b['marker_genes_in_the_background']} marker genes entered {what[tid]} of "
                  f"{b['background_genes']:,} genes where the list names {a['marker_genes_in_the_background']}. Submitted: overlap "
                  f"{b['overlap']} of {b['identity_set_symbols_tested']} (expected {b['expected_overlap']:.2f}), fold {sb['fold']}, "
                  f"p = {b['p']:.3g}. With each cell split (brackets removed, split on commas, blanks trimmed): "
                  f"{a['marker_genes_in_the_background']} marker genes, overlap {a['overlap']} of {a['identity_set_symbols_tested']} "
                  f"(expected {a['expected_overlap']:.2f}), fold {sa['fold']} (unrounded {a['fold']:.4f}), p = {a['p']:.3g}. The row "
                  f"takes these values; with the split off RV25 returned the submitted ones exactly (its gate). No sentence of the "
                  f"paper depends on this row (amendment 1)."))
        out[tid] = {"closed": old, "v2": {"value": r["value"], "raw_p": r["raw_p"], "status": r["status"], "block": r["block"]}}
    return out


# ---------------------------------------------------------------------------------------------------------------
# change 2: T49 and T50 against the residual itself
# ---------------------------------------------------------------------------------------------------------------
def change_T49_T50(by):
    path, n, text = RIGIDITY_LINE
    line = (ROOT / path).read_text(encoding="utf-8").split("\n")[n - 1]
    check("the scripts define the rigidity score as minus the residual (scripts/t3e_step2_phastcons.py, line 481)", text in line, line)
    t49 = draft.cload(T49_TABLE)
    x, res, rig = ([float(r[c]) for r in t49] for c in ("mean_phastCons", "residual_magnitude", "rigidity_score"))
    check("T49: in the stored per-type table the rigidity score is minus the residual for all 35 types",
          len(t49) == 35 and all(a == -b for a, b in zip(rig, res)))
    t50 = draft.cload(T50_TABLE)
    y, rig6 = ([float(r[c]) for r in t50] for c in ("mean_jaccard", "rigidity_score"))
    spec = {
        "T49": dict(file=T49_FILE, field="rho", vec=(x, rig, res), printed="−0.058", decimals=6,
                    how="the correlation of mean promoter phastCons with the 'rigidity score'",
                    s1_table="S1 Table prints 0.0583, the sign against the residual itself."),
        "T50": dict(file=T50_FILE, field="spearman_rho", vec=(y, rig6, [-v for v in rig6]), printed="−0.429", decimals=None,
                    how="the correlation of mean enhancer conservation with the same 'rigidity score'",
                    s1_table="S1 Table has no row for this test."),
    }
    out = {}
    for tid, s in spec.items():
        r = by[tid]
        stored, p = jget(s["file"], [s["field"]]), jget(s["file"], ["p_value"])
        check(f"{tid}: the closed table holds the stored value and p ({s['file']})", r["value"] == stored and r["raw_p"] == p and stored < 0,
              f"{r['value']}, {stored}")
        a, against_score, against_residual = s["vec"]
        rs, rr = stats.spearmanr(a, against_score), stats.spearmanr(a, against_residual)
        same = (lambda u, v: round(u, s["decimals"]) == v) if s["decimals"] else (lambda u, v: abs(u - v) < 1e-12)
        check(f"{tid}: recomputed from the stored per-type table, the correlation with the rigidity score is the stored value and "
              f"the correlation with the residual itself is its opposite, with the same p",
              same(float(rs.statistic), stored) and same(float(rr.statistic), -stored) and abs(float(rr.statistic) + float(rs.statistic)) < 1e-12
              and abs(float(rr.pvalue) - float(rs.pvalue)) < 1e-12 and same(float(rr.pvalue), p),
              f"{rs.statistic!r}, {rr.statistic!r}, {rr.pvalue!r}")
        old = {"value": r["value"], "raw_p": r["raw_p"]}
        r["value"] = -stored
        r["note"] = (r["note"] + f" The value is given against the residual itself (ruling 5 of brief 9 and ruling 2 of its amendment 1; "
                     f"lookup L9(b)): {-stored:+.3f}. The stored value is {stored:+.6f} ({s['file']}, {s['field']}): {s['how']}, which "
                     f"the scripts define as minus the residual (scripts/t3e_step2_phastcons.py, line 481). The submitted table and "
                     f"S1 Text (line 62) print {s['printed']}. {s['s1_table']} The p is the same.").strip()
        out[tid] = {"closed": old, "v2": {"value": r["value"], "raw_p": r["raw_p"]}, "stored_value": stored,
                    "recomputed_against_the_residual_itself": float(rr.statistic), "recomputed_p": float(rr.pvalue)}
    return out


def main():
    rows, by, k, ids, W, wcol, columns, committed, n_cells, n_mism = build_closed()
    cmap = {c["number"]: c for c in committed}
    closed_cells = {r["number"]: {c: fmt(r[c], c) for c in columns} for r in rows}
    brief_before = {t: final.brief_row(by[t], k) for t in FIVE}

    # ---- the five rows
    applied = {"T217": change_T217(by), **{k_: v for k_, v in change_T34_T35(by).items() if k_ != "applied"}, **change_T49_T50(by)}

    # ---- every corrected p, status and headroom again, by the same functions at the same family
    k2 = ruled.recompute(rows)
    check("the family stays 175 (amendment 1)", k2 == k == K_EXPECTED, str(k2))
    check("the widest reading stays 330 (no row joins or leaves; the p-values this pass stores beside its rows are not counted, "
          "as those of RV22 are not)", W["widest_reading"] == W_EXPECTED, str(W["widest_reading"]))
    for r in rows:
        r["membership_ground"] = r.get("_ground") or ruled.ground(r, *ids)
        r["significance_status"] = ruled.status_at(r, k2)
        r["headroom"] = ruled.headroom(r)
        r[wcol] = ruled.status_at(r, W["widest_reading"])

    # ---- what changed, cell by cell, against the committed closed table
    changes = {}
    for r in rows:
        diff = {c: {"closed": cmap[r["number"]][c], "v2": fmt(r[c], c)} for c in columns if fmt(r[c], c) != cmap[r["number"]][c]}
        if diff:
            changes[r["number"]] = diff
    check("five rows differ from the closed table, and no cell of any other row", sorted(changes) == sorted(FIVE), str(sorted(changes)))
    check("the rebuilt closed cells were not disturbed outside the five rows",
          all(closed_cells[n] == {c: fmt(by[n][c], c) for c in columns} for n in closed_cells if n not in FIVE))
    derived = ("corrected_p", "corrected_p_bound", "raw_p_below_0.05", "corrected_p_below_0.05",
               "largest_family_with_corrected_p_below_0.05", "significance_status", "headroom", wcol)
    check("T49 and T50 change in value and note only", all(sorted(changes[t]) == ["note", "value"] for t in ("T49", "T50")),
          str({t: sorted(changes[t]) for t in ("T49", "T50")}))
    check("T217 changes in n, value, raw p, how the p is read, source and note; its corrected p and status are computed again and are the same",
          sorted(changes["T217"]) == sorted(["n", "value", "raw_p", "raw_p_how", "source_file", "source_field", "note"]), str(sorted(changes["T217"])))
    expected_34 = sorted(["value", "raw_p", "raw_p_how", "source_file", "source_field", "note", "status", "block", "membership_ground",
                          "corrected_p", "largest_family_with_corrected_p_below_0.05", "headroom"])
    check("T34 and T35 change in value, raw p, how the p is read, source, note, corrected p and headroom, and in the three columns "
          "that mark a corrected row (status, block, membership ground)", all(sorted(changes[t]) == expected_34 for t in ("T34", "T35")),
          str({t: sorted(changes[t]) for t in ("T34", "T35")}))
    sig_differs = [n for n in changes if "significance_status" in changes[n]]
    wide_differs = [n for n in changes if wcol in changes[n]]
    status_col = [n for n in changes if "status" in changes[n]]
    fam = [r for r in rows if r["class"] == "family"]
    by_status = {}
    for r in fam:
        by_status[r["significance_status"]] = by_status.get(r["significance_status"], 0) + 1
    by_status_closed = {}
    for c in committed:
        if c["class"] == "family":
            by_status_closed[c["significance_status"]] = by_status_closed.get(c["significance_status"], 0) + 1
    check("the counts of family rows by significance status are those of the closed table", by_status == by_status_closed, str(by_status))
    sha_after = {rel: sha(rel) for rel in SHA_CLOSED_BEFORE}
    earlier_after = {rel: sha(rel) for rel in SHA_EARLIER_BEFORE}
    check("the closed table (script, CSV, JSON) and the files of the earlier passes are unchanged by this run",
          sha_after == SHA_CLOSED_BEFORE and earlier_after == SHA_EARLIER_BEFORE)
    bad = [c for c in draft.CHECKS if not c["ok"]]

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(columns)
        for r in rows:
            w.writerow([fmt(r[c], c) for c in columns])

    def clean(r):
        d = {c: r[c] for c in columns}
        if r.get("_p_exact") is not None:
            d["raw_p_as_a_fraction"] = ruled.frac_text(r)
        return d
    rv24, rv25 = draft.jload(RV24), draft.jload(RV25)
    doc = {
        "what": ("The closed test inventory with five rows changed (brief 9, second pass, step 4): T217, T34 and T35 with the marker "
                 "list split (RV24, RV25), and T49 and T50 against the residual itself. Not the S13 file: a table for the adviser. The "
                 "closed table of brief 8 and the files of the earlier passes stay as they are."),
        "script": REV + "s13_inventory_closed_v2.py",
        "plan": "analysis/redteam/revision/PLAN.md: 'Brief 9 (2026-11-22)' (0cac763), ruling 5; 'Brief 9, amendment 1 (2026-11-22)' "
                "(f465b79), rulings 2 and 3, RV24, RV25",
        "date": datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z"),
        "environment": {"python": sys.version.split()[0], "numpy": np.__version__, "scipy": scipy.__version__},
        "family_size": k2, "widest_reading": W["widest_reading"],
        "corrected_p": "min(1, family size x raw p); a raw p at a floor is a bound (raw_p_bound '<=')",
        "the_closed_table": {"file": CLOSED_CSV, "sha256": SHA_CLOSED_BEFORE[CLOSED_CSV], "rows": len(committed), "cells_compared": n_cells,
                             "cells_that_differ_when_rebuilt": n_mism,
                             "how_rebuilt": "through the functions of s13_inventory_closed.py in the order of its main() (lines 439 to 477)"},
        "columns": columns,
        "rows": [clean(r) for r in rows],
        "rows_changed": sorted(changes, key=lambda n: int(n[1:])),
        "changes_against_the_closed_table": {n: changes[n] for n in sorted(changes, key=lambda n: int(n[1:]))},
        "the_five_rows": {t: {"closed": brief_before[t], "v2": final.brief_row(by[t], k2),
                              "status_at_the_widest_reading": {"closed": cmap[t][wcol], "v2": by[t][wcol]}} for t in FIVE},
        "applied": applied,
        "rows_whose_significance_status_differs_from_the_closed_table": sig_differs,
        "rows_whose_status_at_the_widest_reading_differs_from_the_closed_table": wide_differs,
        "rows_whose_status_column_differs_from_the_closed_table": {n: changes[n]["status"] for n in status_col},
        "family_rows_by_significance_status": by_status,
        "p_values_this_pass_stores_that_belong_to_no_row": {
            "note": "not counted in the widest reading, as the corresponding p-values of RV22 are not (the closed table lists those under "
                    "'not counted')",
            "RV24": {"the markers against the expression-matched null, with the split": rv24["run_split_on"]["values"]["expression_matched_null"]["p"],
                     "the same with the split off (the value RV22 stores)": rv24["run_split_off"]["values"]["expression_matched_null"]["p"]},
            "RV25": "the per-cell-type tests of the submitted script, which the mirrored run computes and this pass does not report or store"},
        "sources": {"RV24": RV24, "RV25": RV25, "T49": T49_FILE, "T50": T50_FILE, "lookup": REV + "LOOKUPS_brief9.md, L9(b)"},
        "closed_files_sha256": {"before": SHA_CLOSED_BEFORE, "after": sha_after},
        "earlier_files_sha256_unchanged": earlier_after == SHA_EARLIER_BEFORE,
        "checks": draft.CHECKS, "checks_failed": len(bad),
        "files_read_sha256": draft.FILES_READ,
    }
    OUT_JSON.write_text(json.dumps(doc, indent=1, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    print(f"rows {len(rows)} | family {k2} | widest reading {W['widest_reading']} | closed table rebuilt: {n_cells} cells, {n_mism} differ")
    for t in FIVE:
        b, a = brief_before[t], final.brief_row(by[t], k2)
        print(f"{t}: value {fmt(b['value'], 'value')} -> {fmt(a['value'], 'value')} | raw p {fmt(b['raw_p'], 'raw_p')} -> {fmt(a['raw_p'], 'raw_p')} | "
              f"corrected p {fmt(b['corrected_p'], 'corrected_p')} -> {fmt(a['corrected_p'], 'corrected_p')} | {b['significance_status']} -> "
              f"{a['significance_status']} | headroom {b['headroom']} -> {a['headroom']} | at {W['widest_reading']}: {cmap[t][wcol]} -> {by[t][wcol]}")
    print(f"rows changed: {sorted(changes, key=lambda n: int(n[1:]))} | significance status differs: {sig_differs} | status column differs: {status_col}")
    print(f"checks {len(draft.CHECKS)}, failed {len(bad)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
