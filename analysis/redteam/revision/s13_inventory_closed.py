#!/usr/bin/env python
"""s13_inventory_closed.py: brief 8, closing pass, step 3. The closed test inventory.

Paper PONE-D-26-42571, revision. Rules: analysis/redteam/revision/PLAN.md, "Brief 8: the test inventory of the revised
paper" (commit 06853f5), amendments 1 and 2 (ef58ca8), amendment 3 (0820a45) and "Brief 8, amendment 4 (2026-11-21): the
six borderline items, and the results that are not stored" (commit cac0576, committed alone before any script of this
pass existed).

What this script does
---------------------
It imports s13_inventory_final.py (which imports the ruled and draft scripts; all three stay as they are), rebuilds the
final table through that script's own functions in the order of its main(), checks that the result is the committed
final table cell for cell, and applies, in this order:

  1. Rulings B1 to B6 of amendment 4. New rows are numbered on from T220: the row of B1 (T221, family); the pass-rate
     row of B2 (T222); the pass-rate row of B3 and B4 (T223); the pass-rate row of B5 (T224). T218's note names its
     control's pass-rate row. B6 gets no row.
  2. The p-values of RV22 (rv22_tf_census_nulls.json) in T216, T217 and T220, if its gate passed.
  3. Every corrected p, status and headroom at the closed family, with the columns of the final table. The last column
     gives the status under the widest reading, recomputed as amendment 3 defines it, with that number in its name.

It runs no analysis: it reads stored results. It writes s13_inventory_closed.csv and s13_inventory_closed.json beside
itself and nothing else.

Run:  .venv/bin/python -I -B analysis/redteam/revision/s13_inventory_closed.py
"""
from __future__ import annotations

import sys

sys.dont_write_bytecode = True      # importing the earlier scripts must not leave a __pycache__ beside them

import csv
import datetime
import hashlib
import importlib.util
import json
import re
from fractions import Fraction
from pathlib import Path

import numpy as np
import scipy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REV = "analysis/redteam/revision/"
OUT_CSV = HERE / "s13_inventory_closed.csv"
OUT_JSON = HERE / "s13_inventory_closed.json"
FINAL_CSV = REV + "s13_inventory_final.csv"
EARLIER_OF_THE_CENSUS_PASS = [REV + f for f in ("s13_inventory_final.py", "s13_inventory_final.csv", "s13_inventory_final.json",
                                                "census_printed_tests.py", "census_printed_tests.csv", "census_printed_tests.json")]
RV22 = REV + "rv22_tf_census_nulls.json"
RV23 = REV + "rv23_out_of_sample_selection.json"
GATE = "analysis/conserved_contribution/gate_results.json"
DER = "analysis/selection_null/outputs/selection_null_summary_derangement.json"
LAB = "analysis/selection_null/outputs/selection_null_summary_labelshuffle.json"
DER_DRAWS = "analysis/selection_null/outputs/sigma_null_draws_derangement.csv"
DS = "analysis/conserved_contribution/donor_stability/donor_stability_results.json"
DILI = "output/dilirank/dilirank_results.json"
B2W3 = "analysis/conserved_contribution/block2_w3_results.json"
GUARD = 400
K_FINAL = 174
K_EXPECTED = 175            # amendment 4: "Expected family: 174 + 1 = 175"
BLOCK = "amd4"              # the block label of every row added under amendment 4


def sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


SHA_BEFORE = {rel: sha(rel) for rel in EARLIER_OF_THE_CENSUS_PASS}

_spec = importlib.util.spec_from_file_location("s13_inventory_final", HERE / "s13_inventory_final.py")
final = importlib.util.module_from_spec(_spec)
sys.modules["s13_inventory_final"] = final
_spec.loader.exec_module(final)           # loads the ruled and draft scripts as well; none writes anything when imported
ruled, draft = final.ruled, final.draft
check, jget = draft.check, draft.jget
SHA_BEFORE.update(final.SHA_BEFORE)       # the draft and ruled files


def new_row(number, cls, ground, **kw):
    r = ruled.blank(number=number, block=BLOCK, status="new", **kw)
    r["class"] = cls
    r["_ground"] = ground
    return r


def fmt(v, col):
    return ruled.fmt(v, col) if col in ruled.COLUMNS else ("" if v is None else str(v))


# ---------------------------------------------------------------------------------------------------------------
# the final table, rebuilt through the final script's own functions in the order of its main() (lines 523 to 576)
# ---------------------------------------------------------------------------------------------------------------
def build_final():
    rows, by, k_ruled, ids, _ = final.build_ruled()
    census = draft.jload(final.CENSUS)
    keys = census["new_rows_in_the_order_of_this_file"]
    features = [x.split(": ", 1)[1] for x in keys if x.startswith("ruling E: ")]
    new = [final.ruling_A(196)]
    new += final.ruling_E(197, features, by)
    new += final.ruling_F(208)
    census_keys = [x for x in keys if not x.startswith("ruling ")]
    new += final.census_rows(214, census_keys)
    rows.extend(new)
    for r in new:
        by[r["number"]] = r
    final.p1_notes(by, census)
    adj = final.adjusted_p(rows)
    final.apply_rv21(by)
    final.signs_t60_t61(by)
    # the two notes that the final script's main() adds in place (its lines 560 to 564), word for word
    by["T108"]["note"] += (" S10 Table prints the p of three of its cells (K = 5, 8 and 10) and S5 Fig colours K = 1 to 16 by p < 0.05; "
                           "they stay cells of this row (ruling D of amendment 3; P2).")
    by["T139"]["note"] += (" Ruling G of amendment 3: the 17-type variant and its p stay outside; as the adviser states, the supporting "
                           "text prints neither that variant nor a range over both.")
    k = ruled.recompute(rows)
    W = final.widest(k, census)
    wcol = f"significance_status_at_{W['widest_reading']}"
    columns = [c for c in ruled.COLUMNS if c != "significance_status_at_313"] + [wcol]
    for r in rows:
        r["membership_ground"] = r.get("_ground") or ruled.ground(r, *ids)
        r["significance_status"] = ruled.status_at(r, k)
        r["headroom"] = ruled.headroom(r)
        r[wcol] = ruled.status_at(r, W["widest_reading"])
    with open(ROOT / FINAL_CSV, newline="", encoding="utf-8") as fh:
        committed = list(csv.DictReader(fh))
    mism = [(r["number"], c) for r, cr in zip(rows, committed) for c in columns if fmt(r[c], c) != cr[c]]
    check("the imported builder reproduces the committed final CSV cell for cell",
          len(rows) == len(committed) == 215 and k == K_FINAL and W["widest_reading"] == 321
          and list(committed[0].keys()) == columns and not mism,
          f"{len(rows) * len(columns)} cells, {len(mism)} differ {mism[:5]}")
    return rows, by, k, ids, census, committed, columns, wcol, adj


def set_aside_inherited_checks():
    """Three checks of the final script say that block2_w3_results.json is not on disk. RV22 has written it since, so
    they no longer apply. They are taken out of the list of checks and replaced by one that says what is there now."""
    aside = [c for c in draft.CHECKS if c["check"].endswith("writes block2_w3_results.json, which is not on disk")]
    for c in aside:
        draft.CHECKS.remove(c)
    rv22 = draft.jload(RV22)
    there = (ROOT / B2W3).exists()
    same = there and sha(B2W3) == rv22["written_by_the_submitted_script"]["sha256"]
    check("three checks of the final script (block2_w3_results.json is not on disk) no longer apply: the file is there, "
          "and it is the one RV22 wrote", len(aside) == 3 and same, f"{len(aside)} set aside; file present {there}")
    return [{"check": c["check"], "ok_now": c["ok"], "detail": c["detail"]} for c in aside]


# ---------------------------------------------------------------------------------------------------------------
# step 1: rulings B1 to B6 of amendment 4
# ---------------------------------------------------------------------------------------------------------------
def where_of(census, key_start):
    key = [k for k in census["borderline_items"] if k.startswith(key_start)][0]
    ls = [x for x in census["lines"] if x["id"] in census["borderline_items"][key]]
    man = sorted({int(x["where"].split()[1]) for x in ls if x["source_file"].endswith("manuscript_combined.txt")})
    s1 = sorted({int(x["where"].split()[1]) for x in ls if x["source_file"].endswith("S1_Text.txt")})
    return key, [x["id"] for x in ls], man, s1


def lines_text(nums, name):
    if not nums:
        return ""
    return f"{name} line{'s' if len(nums) > 1 else ''} " + (", ".join(map(str, nums[:-1])) + " and " + str(nums[-1]) if len(nums) > 1 else str(nums[0]))


def ruling_B1(number, by, census):
    g = jget(GATE, ["secondary"])
    ratios, cons = g["matched_random_ratios"], g["conserved"]["ratio"]
    cnt = sum(1 for x in ratios if x <= cons)
    mean, sd = g["matched_random_ratio_mean"], g["matched_random_ratio_sd"]
    z = (cons - mean) / sd
    check("ruling B1: 20 stored ratios of expression-matched random sets, none at or below the conserved set's",
          len(ratios) == 20 and cnt == 0, f"{len(ratios)} ratios, {cnt} at or below {cons}")
    check("ruling B1: the stored mean and sd are the 0.525 and 0.012 the texts print, and the conserved set is more than 11 sd below",
          f"{mean:.3f}" == "0.525" and f"{sd:.3f}" == "0.012" and z < -11, f"mean {mean}, sd {sd}, z {z:.2f}")
    check("ruling B1: the conserved set's ratio is the value of T218", abs(cons - float(by["T218"]["value"])) < 1e-12)
    s1 = ruled.lines_of(ruled.TEXTS["S1 Text"])
    man = ruled.lines_of(ruled.TEXTS["manuscript"])
    check("ruling B1, premise: S1 Text line 98 states the contrast as a distance from the random sets",
          "placing it >11 SD below the matched-random mean" in s1[97])
    check("ruling B1, premise: manuscript line 188 reports the restricted configuration as a contrast and not as an absolute effect",
          "it is therefore reported as a contrast (conserved versus divergent, conserved versus matched-random) rather than as an "
          "absolute effect" in man[187])
    check("ruling B1: the sentence that belongs to this row is at manuscript line 105",
          "Restricting the configuration to the top conservation quartile preserves the signal" in man[104])
    key, ids, lm, ls1 = where_of(census, "B1")
    r = new_row(
        number, "family",
        "F2 a (ruling B1 of amendment 4; P4): the submitted texts state the contrast as a distance from the distribution of the "
        "random sets ('>11 SD below the matched-random mean', S1 Text line 98), a comparison with a null",
        category="Gene-level conservation",
        description=("Selection control: obs/null of the configuration on the conserved quartile of genes against 20 "
                     "expression-matched random gene sets of the same size"),
        label="", test_type="Matched random gene sets (20 sets)", n=by["T218"]["n"], statistic="obs/null of the conserved set",
        value=cons, raw_p=(cnt + 1) / (len(ratios) + 1), raw_p_bound="<=",
        raw_p_how=(f"from the 20 stored ratios: {cnt} of {len(ratios)} random sets at or below the conserved set, (count + 1)/(sets + 1), "
                   f"at the floor of {len(ratios)} sets: a bound (ruling B1 of amendment 4). The result file stores no p"),
        source_file=GATE, source_field="secondary.conserved.ratio; secondary.matched_random_ratios",
        note=(f"Printed in the submitted S1 Text (line 98) as 'obs/null = 0.384, far below the divergent set (0.709) and the "
              f"expression-matched-random mean (0.525 ± 0.012), placing it >11 SD below the matched-random mean'; stated at "
              f"{lines_text(lm, 'manuscript')}. Stored: random sets mean {mean:.4f}, sd {sd:.4f}, smallest {min(ratios):.4f}; the "
              f"conserved set is {abs(z):.1f} sd below the mean. Joins by ruling B1 of amendment 4 (P4). The sentence 'Restricting the "
              f"configuration to the top conservation quartile preserves the signal' (manuscript line 105) belongs to this row: the "
              f"paper reports the restricted configuration as a contrast and not as an absolute effect (manuscript line 188), so "
              f"there is no row for the restricted configuration against its own permutation null. With 20 sets the floor is 1/21, "
              f"so its corrected p cannot be shown below 0.05 at any family above 1. T218 is the same value against the derangement "
              f"null."))
    r["_p_exact"] = Fraction(cnt + 1, len(ratios) + 1)
    return r, {"row": number, "class": "family", "census_key": key, "census_lines": ids, "random_sets": len(ratios),
               "at_or_below": cnt, "p_bound": f"{cnt + 1}/{len(ratios) + 1}", "sd_below_the_mean": abs(z)}


def ruling_B2(number, census):
    d = draft.jload(RV23)
    ok = d.get("checks_failed") == 0 and "stopped" not in d
    check("ruling B2: RV23 ran to its end and none of its checks failed", ok, str(d.get("stopped", "")))
    key, ids, lm, ls1 = where_of(census, "B2")
    dirs = d.get("directions_for_the_pass_rate_row_of_B2", {}) if ok else {}
    cells = len(dirs)
    passing = sum(1 for v in dirs.values() if v["selected_set_below_all_random_sets"])
    if ok:
        check("ruling B2: two directions of the first donor split, 100 random sets each",
              cells == 2 and all(v["random_sets"] == 100 and v["split"] == 0 for v in dirs.values()), str(list(dirs)))
        check("ruling B2: a direction in which the selected set is below all 100 sets has the bound 1/101",
              all((v["p_bound"] == "1/101") == v["selected_set_below_all_random_sets"] for v in dirs.values()))
        each = "; ".join(f"{v['direction'].replace('->', ' to ')}: selected set {v['T_out_of_sample_ratio']:.4f}, "
                         f"{v['random_sets_above_the_selected_set']} of {v['random_sets']} random sets above it "
                         f"(mean {v['random_mean']:.4f}, sd {v['random_sd']:.4f}), z = {v['z']:.2f}" for v in dirs.values())
        n40 = d["counts"]["forty_comparisons"]
        note = (f"Printed as 'falls below all one hundred expression-matched random sets drawn on the evaluation half (z = −8.9 and "
                f"−12.4)' (S1 Text line 76) and 'falls below all one hundred expression-matched random sets' (manuscript line 105). "
                f"RV23 (amendment 4) ran the submitted scripts as tracked, and its values are the values of record. {each}. Each "
                f"direction in which the set is below all 100 has the bound p <= 1/101. The random sets are drawn for the first of "
                f"the twenty donor splits only. The comparison with the full gene space in the same run "
                f"({n40['selected_set_outperforms_the_full_gene_space']} of {n40['cases']} cases) sets two arms against each other "
                f"with no null and has no row. p-values uncorrected.")
    else:
        note = ("Printed as 'falls below all one hundred expression-matched random sets' (S1 Text line 76; manuscript line 105). "
                "NO STORED RESULT: RV23 did not finish, so the row has no counts.")
    r = new_row(
        number, "pass rate",
        "F3 (ruling B2 of amendment 4; P2): repeats of one comparison over splits and directions; S1 Text line 76 and manuscript "
        "line 105 say the selected set 'falls below all one hundred' random sets",
        category="Gene-level conservation",
        description=("Out-of-sample selection control: the configuration on the quartile of genes selected on one half of the "
                     "donors, evaluated on the other half, against 100 expression-matched random gene sets drawn on the evaluation "
                     "half; both directions of the first donor split"),
        label="", test_type="Matched random gene sets (2 directions; 100 sets each)",
        statistic="directions in which the selected set falls below all 100 random sets",
        cells=cells if ok else "", cells_passing=passing if ok else "", source_file=RV23,
        source_field="directions_for_the_pass_rate_row_of_B2 (from rv23_block3_form_b_results.json: splits[0], arms T and M)",
        note=note)
    return r, {"row": number, "class": "pass rate", "census_key": key, "census_lines": ids, "cells": cells, "cells_passing": passing,
               "directions": dirs}


def ruling_B3_B4(number, census):
    der, lab = draft.jload(DER), draft.jload(LAB)
    draws = [float(x["ratio"]) for x in draft.cload(DER_DRAWS)]
    cons, full = der["real"]["conserved_obs_null"], der["real"]["full_space_obs_null"]
    b3_cnt, b3_n = lab["real_position"]["n_draws_at_or_below_real"], lab["n_draws"]
    b4_cnt, b4_n = sum(1 for x in draws if x <= full), len(draws)
    b4_z = (full - der["sigma_null"]["mean"]) / der["sigma_null"]["sd"]
    check("rulings B3 and B4: the label-shuffle summary has 1,000 draws for the same conserved value, none at or below it",
          b3_n == 1000 and b3_cnt == 0 and lab["mode"] == "labelshuffle" and abs(lab["real"]["conserved_obs_null"] - cons) < 1e-15)
    check("rulings B3 and B4: the stored derangement draws are the 1,000 of the summary (same smallest value and mean)",
          b4_n == 1000 and abs(min(draws) - der["sigma_null"]["min"]) < 1e-12 and abs(float(np.mean(draws)) - der["sigma_null"]["mean"]) < 1e-12)
    check("rulings B3 and B4: no derangement draw is at or below the full gene space's value", b4_cnt == 0, f"{b4_cnt} of {b4_n}; full {full}")
    s1 = ruled.lines_of(ruled.TEXTS["S1 Text"])[73]
    check("rulings B3 and B4: S1 Text line 74 prints both cells",
          "label-shuffle cross-check 0.983 ± 0.024, z = −25.3" in s1 and "also passes, at 0.522 and z = −22.8" in s1)
    check("rulings B3 and B4: the stored z values round to the printed ones",
          f"{lab['real_position']['z']:.1f}" == "-25.3" and f"{b4_z:.1f}" == "-22.8", f"{lab['real_position']['z']}, {b4_z}")
    k3, ids3, _, _ = where_of(census, "B3")
    k4, ids4, _, _ = where_of(census, "B4")
    cells = [{"cell": "B3: the conserved set against the label-shuffle cross-check of the null", "draws": b3_n,
              "draws_at_or_below_the_real_value": b3_cnt, "p_bound": f"{b3_cnt + 1}/{b3_n + 1}", "z": lab["real_position"]["z"],
              "passes": (b3_cnt + 1) / (b3_n + 1) < draft.ALPHA},
             {"cell": "B4: the full gene space against the derangement null", "draws": b4_n,
              "draws_at_or_below_the_real_value": b4_cnt, "p_bound": f"{b4_cnt + 1}/{b4_n + 1}", "z": b4_z,
              "passes": (b4_cnt + 1) / (b4_n + 1) < draft.ALPHA}]
    r = new_row(
        number, "pass rate",
        "F3 (rulings B3 and B4 of amendment 4; P2): the remaining cells of the derangement control, whose pre-specified cell is "
        "the family row T218",
        category="Gene-level conservation",
        description=("Selection control, the two other cells of the derangement control: the conserved set against the label-shuffle "
                     "cross-check of the null, and the full gene space against the derangement null (1,000 draws each)"),
        label="", test_type="Derangement null (2 cells; 1,000 draws each)", statistic="cells with p < 0.05",
        cells=len(cells), cells_passing=sum(1 for c in cells if c["passes"]), source_file=f"{DER}; {LAB}; {DER_DRAWS}",
        source_field="labelshuffle: real_position.n_draws_at_or_below_real; derangement: real.full_space_obs_null against the ratio column of the draws",
        note=(f"Printed in S1 Text line 74: 'label-shuffle cross-check 0.983 ± 0.024, z = −25.3' and 'the full unselected gene space "
              f"also passes, at 0.522 and z = −22.8'. Stored: label-shuffle, {b3_cnt} of {b3_n:,} draws at or below the conserved set's "
              f"{cons:.4f} (z {lab['real_position']['z']:.2f}); full gene space {full:.4f} against the derangement draws, {b4_cnt} of "
              f"{b4_n:,} at or below (smallest draw {min(draws):.4f}; z {b4_z:.2f} from the stored mean and sd). Each cell has the bound "
              f"p <= 1/1,001; neither stores a p. T218, the conserved set against the derangement null, is the control's family "
              f"member, as T67 is for the Ward sweep. p-values uncorrected."))
    return r, {"row": number, "class": "pass rate", "census_keys": [k3, k4], "census_lines": ids3 + ids4, "cells": cells}


def ruling_B5(number, census):
    cp = jget(DS, ["cross_protocol"])
    ps = {"10x only": cp["tf_p_10x"], "Smart-seq2 only": cp["tf_p_SS"]}
    pct = {"10x only": cp["tf_pct_10x"], "Smart-seq2 only": cp["tf_pct_SS"]}
    check("ruling B5: two stored p-values, 4/1,001 and 1/1,001, and percentiles that round to the printed 0.91",
          abs(ps["10x only"] - 4 / 1001) < 1e-15 and abs(ps["Smart-seq2 only"] - 1 / 1001) < 1e-15
          and all(f"{v:.2f}" == "0.91" for v in pct.values()), f"{ps}, {pct}")
    s1 = ruled.lines_of(ruled.TEXTS["S1 Text"])[97]
    check("ruling B5: S1 Text line 98 states the enrichment in each protocol",
          "the master-TF enrichment recovers in all 200 halves and in each protocol (10x and Smart-seq2 percentiles both 0.91)" in s1)
    key, ids, _, _ = where_of(census, "B5")
    cells = [{"cell": k, "p": v, "median_percentile": pct[k], "passes": v < draft.ALPHA} for k, v in ps.items()]
    r = new_row(
        number, "pass rate",
        "F3 (ruling B5 of amendment 4; P2): the same test on two subsets of the cells; S1 Text line 98 says the enrichment recovers "
        "in each protocol",
        category="Gene-level conservation",
        description=("Master-regulator enrichment within each protocol (10x only; Smart-seq2 only): the overlap test against matched "
                     "draws on C computed from the cells of one protocol"),
        label="", test_type="Matched-null draws (2 cells; 1,000 draws each)", statistic="cells with p < 0.05",
        cells=len(cells), cells_passing=sum(1 for c in cells if c["passes"]), source_file=DS,
        source_field="cross_protocol.tf_p_10x; cross_protocol.tf_p_SS",
        note=(f"Stated in S1 Text line 98: 'the master-TF enrichment recovers in all 200 halves and in each protocol (10x and "
              f"Smart-seq2 percentiles both 0.91)'. Stored: overlap test p {ps['10x only']:.4f} (10x only; 4/1,001) and "
              f"{ps['Smart-seq2 only']:.4f} (Smart-seq2 only; 1/1,001), with median percentiles {pct['10x only']:.3f} and "
              f"{pct['Smart-seq2 only']:.3f}; {cp['n_types_10x']} and {cp['n_types_SS']} types have cells of the protocol. The two "
              f"p-values are two of the 81 stored p-values of brief 8's Borderline item 6 (its 16 'other transcription-factor draws "
              f"and overlap tests'). T215 is the same test over the 200 donor-split halves. p-values uncorrected."))
    return r, {"row": number, "class": "pass rate", "census_key": key, "census_lines": ids, "cells": cells}


def ruling_B6(census):
    d = draft.jload(DILI)
    ps = [(f"step5_results.{arm}.{k}", v) for arm in ("A", "B") for k, v in d["step5_results"][arm].items()
          if re.fullmatch(r"test\d+_p(_\w+)?", k)]
    key, ids, _, s1l = where_of(census, "B6")
    s1 = ruled.lines_of(ruled.TEXTS["S1 Text"])[63]
    scope = ruled.lines_of("SCOPE.md")
    check("ruling B6, premise: S1 Text line 64 places the test in SCOPE.md as preregistered and unreported",
          "preregistered but unreported" in s1 and "SCOPE.md" in s1
          and "a hepatocyte-rigidity/drug-induced-liver-injury landmark test (executed; null under its own pre-specified "
              "covariate-falsification gate)" in s1)
    check("ruling B6, premise: SCOPE.md lists the test", any("DILI" in ln or "liver-injury" in ln.lower() for ln in scope))
    check("ruling B6: the result file stores ten p-values, five in each of its two arms", len(ps) == 10, str([p for p, _ in ps]))
    line = [x for x in census["lines"] if x["id"] in ids][0]
    return {"row": None, "ruling": "OUTSIDE, no row", "census_key": key, "census_lines": ids, "where": f"S1 Text line {s1l[0]}",
            "ground": "S1 Text places it in SCOPE.md as preregistered and unreported; it tests no claim of this paper (the ground "
                      "of T62); decision D6 holds tests of other questions in reserve, as F6 does for tests run after submission",
            "the_census_line_keeps_its_ground": line["note"],
            "result_file": DILI, "stored_p_values": [{"field": p, "p": v} for p, v in ps], "n_stored_p_values": len(ps),
            "note": "The census note of this line says the file stores 12 p-values. It stores 10: tests 1 to 3 and the two forms "
                    "of test 4, in each of two arms. The census file is a file of the earlier pass and is not changed."}


# ---------------------------------------------------------------------------------------------------------------
# step 2: the p-values of RV22 in T216, T217 and T220
# ---------------------------------------------------------------------------------------------------------------
def apply_rv22(by):
    d = draft.jload(RV22)
    gate = bool(d["gate"]["passed"]) and d["checks_failed"] == 0 and "stopped" not in d
    check("RV22: gate passed and none of its checks failed", gate)
    out = {"gate_passed": gate, "rows": {}}
    if not gate:
        return out
    rule = {"T216": "the p is 0.05 or more, so the sentence 'shows no enrichment against the expression-matched background' stays",
            "T217": "the p is 0.05 or more, so the sentence 'sit at the jointly matched null' stays",
            "T220": "the census median is below the median of the joint null, so 'below the jointly matched one' stays; the row "
                    "carries the script's p"}
    for tid in ("T216", "T217", "T220"):
        c, r = d["comparisons"][tid], by[tid]
        check(f"{tid}: the final table lists it without a p", r["raw_p"] in ("", None) and r["class"] == "family")
        cnt, nd = c["count_of_null_medians_at_or_above_the_observed"], c["n_draws"]
        check(f"{tid}: RV22's p is (count + 1)/(draws + 1) and every null draw holds 73 genes",
              abs(c["p"] - (cnt + 1) / (nd + 1)) < 1e-15 and c["null_draw_sizes_in_the_replay"] == [73] and c["count_in_the_replay"] == cnt)
        ok_rule = (c["rule"].get("p_is_0.05_or_more", c["rule"].get("census_median_below_the_joint_null_median")) is True)
        check(f"{tid}: the rule of amendment 4 leaves the sentence as it is", ok_rule, str(c["rule"]))
        head, marker, _ = r["note"].partition(" No p and no draw count is printed")
        check(f"{tid}: the sentence of the note on the missing result is found", bool(marker))
        r.update(
            n=c["set_size"], value=c["observed_median_percentile"], raw_p=c["p"], raw_p_bound="",
            test_type="Matched-null draws (50,000; null sets drawn for the 73 master regulators)",
            raw_p_how=(f"(count + 1)/(draws + 1) from the run of RV22: {cnt:,} of {nd:,} null medians at or above the observed "
                       f"median; one-sided for enrichment, the p the submitted script computes (p_empirical)"),
            source_file=RV22, source_field=f"comparisons.{tid}.p (the submitted script's block2_w3_results.json, in full, is in the same file)",
            note=head + (f" No p is printed. RV22 (amendment 4) ran the submitted script as tracked (50,000 draws, its own seeds), "
                         f"reading the census file where it is; its gate passed ({d['gate']['census_genes_in_the_valid_space']:,} "
                         f"genes; census median {d['gate']['census_median_percentile']:.4f}). Observed median "
                         f"{c['observed_median_percentile']:.4f} over {c['set_size']:,} genes; null median {c['null_median']:.4f}; "
                         f"p = {cnt + 1:,}/{nd + 1:,}. The null sets are those of the master-regulator test: each draw holds 73 genes "
                         f"with the master regulators' composition over the bins, not {c['set_size']:,} genes with this set's (the "
                         f"script does not rebind the set that its sampler matches). Rule of amendment 4: {rule[tid]}. Joins by the "
                         f"census (P4)."))
        r["_p_exact"] = Fraction(cnt + 1, nd + 1)
        out["rows"][tid] = {"set_size": c["set_size"], "observed_median": c["observed_median_percentile"],
                            "null_median": c["null_median"], "count": cnt, "draws": nd, "p": c["p"],
                            "p_as_a_fraction": f"{cnt + 1}/{nd + 1}", "rule": c["rule"]}
    return out


# ---------------------------------------------------------------------------------------------------------------
# the widest reading, recomputed as amendment 3 defines it
# ---------------------------------------------------------------------------------------------------------------
def widest_closed(k, census, b5, b6):
    W = final.widest(k, census)          # the items of the final table, at the closed family
    items = W["items"]
    the81 = [x for x in items if x["what"].startswith("the 81 stored p-values of block B")]
    check("widest reading: the item of the 81 stored p-values is found and stood at 76", len(the81) == 1 and the81[0]["p_values"] == 76)
    n_b5 = len(b5["cells"])
    the81[0]["p_values"] -= n_b5
    the81[0]["what"] += f"; less the {n_b5} that ruling B5 of amendment 4 makes cells of the pass-rate row {b5['row']}"
    items.append({"kept_out_by": "R0 (ruling B6 of amendment 4)",
                  "what": "the liver-injury landmark test, an item of the census kept outside on the ground of T62: the p-values its "
                          "result file stores (five in each of two arms)", "p_values": b6["n_stored_p_values"]})
    added = sum(x["p_values"] for x in items)
    rv22, rv23 = draft.jload(RV22), draft.jload(RV23)
    not_counted = W["not_counted"] + [
        {"kept_out_by": "F3, P2 (rulings B2 to B5)", "what": "the cells of the three new pass-rate rows: two directions (bounds, no "
                                                             "stored p), two cells of the derangement control (bounds, no stored p), "
                                                             "two stored p-values of the protocol subsets", "p_values": 6},
        {"kept_out_by": "outside the statement (stored by RV22, not among the nine items of brief 8 or the items of the census)",
         "what": "the three other empirical p-values of the RV22 run: the master regulators against both nulls at 50,000 draws, and "
                 "the non-transcription-factor markers against the expression-matched null",
         "p_values": rv22.get("other_p_values_this_run_stores", {}).get("distinct_empirical_p_values_outside_the_three_rows", 0)},
        {"kept_out_by": "outside the statement (stored by RV23)",
         "what": "the p of the rank correlation between the two halves of the first donor split, which block1_form_a.py stores",
         "p_values": 1 if "stopped" not in rv23 else 0},
    ]
    return {"closed_family": k, "added": added, "widest_reading": k + added, "items": items, "not_counted": not_counted,
            "definition": W["definition"],
            "with_one_p_for_B6_instead_of_all_ten": k + added - b6["n_stored_p_values"] + 1,
            "without_B6": k + added - b6["n_stored_p_values"],
            "with_the_stored_p_values_of_RV22_and_RV23_as_well": k + added + not_counted[-2]["p_values"] + not_counted[-1]["p_values"]}


def main():
    rows, by, k_final, ids, census, committed, columns_final, wcol_final, adj = build_final()
    aside = set_aside_inherited_checks()
    final_status = {c["number"]: c["significance_status"] for c in committed}
    final_class = {c["number"]: c["class"] for c in committed}
    cmap = {c["number"]: c for c in committed}

    # ---- step 1: rulings B1 to B6
    r221, b1 = ruling_B1("T221", by, census)
    r222, b2 = ruling_B2("T222", census)
    r223, b34 = ruling_B3_B4("T223", census)
    r224, b5 = ruling_B5("T224", census)
    b6 = ruling_B6(census)
    new = [r221, r222, r223, r224]
    check("six borderline items in the census, B1 to B6", sorted(k.split(":")[0] for k in census["borderline_items"]) == ["B1", "B2", "B3", "B4", "B5", "B6"])
    rows.extend(new)
    for r in new:
        by[r["number"]] = r
    check("T218 is the family row of the derangement control and the conserved set's value", by["T218"]["class"] == "family"
          and "derangement null" in by["T218"]["description"])
    by["T218"]["note"] += (" Rulings B3 and B4 of amendment 4: the two other cells of this control (the label-shuffle cross-check; the "
                           "full gene space against the same null) are the pass-rate row T223, and this row is the control's family "
                           "member, as T67 is for the Ward sweep. It keeps its bound; the revised text says that the control has "
                           "1,000 draws and gives the corrected bound, and attaches no claim to it. T221 is the same value against "
                           "the expression-matched random sets.")
    # ---- step 2: the p-values of RV22
    rv22 = apply_rv22(by)

    # ---- step 3: every corrected p, status and headroom at the closed family
    k = ruled.recompute(rows)
    over_guard = k > GUARD
    check("the closed family is 175, as amendment 4 expects (174 + 1)", k == K_EXPECTED, str(k))
    W = widest_closed(k, census, b5, b6)
    wcol = f"significance_status_at_{W['widest_reading']}"
    columns = [c for c in columns_final if c != wcol_final] + [wcol]
    for r in rows:
        r["membership_ground"] = r.get("_ground") or ruled.ground(r, *ids)
        r["significance_status"] = ruled.status_at(r, k)
        r["headroom"] = ruled.headroom(r)
        r[wcol] = ruled.status_at(r, W["widest_reading"])
    fam = [r for r in rows if r["class"] == "family"]
    counts = {"rows": len(rows), **{c: sum(1 for r in rows if r["class"] == c) for c in ("family", "pass rate", "descriptive")}}
    check("every family row has an F2 ground and every other row F3, F4 or R0",
          all(r["membership_ground"].startswith("F2 ") for r in fam)
          and all(r["membership_ground"].startswith(("F3", "F4", "R0")) for r in rows if r["class"] != "family"))
    sig = [r for r in fam if r["significance_status"].startswith("significant after correction")]
    before_only = [r for r in fam if r["significance_status"] == "significant before correction only"]
    notsig = [r for r in fam if r["significance_status"] == "not significant"]
    nop = [r for r in fam if r["raw_p"] in ("", None)]
    unshown = [r for r in fam if r["significance_status"].startswith("significant before correction; after correction not shown")]
    check("every family row is significant after correction, before correction only (or with a bound that cannot be shown below 0.05 "
          "after correction), not significant, or has no p",
          len(sig) + len(before_only) + len(unshown) + len(notsig) + len(nop) == len(fam))
    differs_final = [r for r in fam if r["number"] in final_status and final_class[r["number"]] == "family"
                     and final_status[r["number"]] != r["significance_status"]]
    differs_final_with_a_p = [r for r in differs_final if cmap[r["number"]]["raw_p"] != ""]
    check("no row that had a p in the final table changes status at the closed family (the adviser expects none)",
          not differs_final_with_a_p, str([r["number"] for r in differs_final_with_a_p]))
    differs_w = [r for r in fam if r["significance_status"] != r[wcol]]
    floor10k = [r for r in fam if r["raw_p_bound"] == "<=" and r.get("_p_exact") == Fraction(1, 10001)]

    def at(nums):
        return [final.brief_row(by[n], k) for n in nums]
    item4 = {"T12": at(["T12"]), "T16_T17_T90": at(["T16", "T17", "T90"]), "T23": at(["T23"]), "T70": at(["T70"]), "T195": at(["T195"]),
             "T95": at(["T95"]), "T189": at(["T189"]), "T196": at(["T196"]), "row_of_B1": at(["T221"]), "T218": at(["T218"]),
             "T115_to_T118": at([f"T{i}" for i in range(115, 119)]),
             "T131_to_T134": [{**final.brief_row(by[a["number"]], k), "p_n_minus_2_spearmanr": a["p_n_minus_2_spearmanr"],
                               "corrected_p_at_n_minus_2": min(1.0, k * a["p_n_minus_2_spearmanr"])}
                              for a in adj if a["number"] in ("T131", "T132", "T133", "T134")],
             "T137": at(["T137"]),
             "T216_T217_T220": at(["T216", "T217", "T220"]),
             "a_row_at_the_10000_permutation_floor": {"raw_p": "1/10001", "corrected_p_bound": float(Fraction(k, 10001)),
                                                      "corrected_p_as_a_fraction": f"{k}/10001", "n_rows": len(floor10k),
                                                      "rows": [r["number"] for r in floor10k], "headroom": 500,
                                                      "at_the_widest_reading": float(Fraction(W["widest_reading"], 10001))}}
    rules = draft.reading_rules(rows, k)
    changes = []
    skip = ("corrected_p", "corrected_p_bound", "corrected_p_below_0.05", "headroom", "largest_family_with_corrected_p_below_0.05",
            "significance_status", wcol_final, wcol)
    for r in rows:
        c = cmap.get(r["number"])
        if c is None:
            changes.append({"number": r["number"], "change": "new row", "class": r["class"], "description": r["description"]})
            continue
        diff = [col for col in columns_final if col not in skip and fmt(r[col], col) != c[col]]
        if diff:
            changes.append({"number": r["number"], "change": "columns " + ", ".join(diff)})
    check("against the final table: four new rows, and T216, T217, T218 and T220 changed",
          [c["number"] for c in changes] == ["T216", "T217", "T218", "T220", "T221", "T222", "T223", "T224"], str([c["number"] for c in changes]))
    sha_after = {rel: sha(rel) for rel in SHA_BEFORE}
    check("the files of the earlier passes (draft, ruled, final, census) are unchanged by this run", sha_after == SHA_BEFORE)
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
    doc = {
        "what": ("The closed test inventory of the revised paper (brief 8, closing pass, step 3): the final table with the rulings B1 "
                 "to B6 of amendment 4 and the p-values of RV22. Not the S13 file: a table for the adviser. The draft, ruled and "
                 "final files stay as they are."),
        "script": REV + "s13_inventory_closed.py",
        "plan": "analysis/redteam/revision/PLAN.md: brief 8 block (06853f5), amendments 1 and 2 (ef58ca8), amendment 3 (0820a45), "
                "amendment 4 (cac0576)",
        "date": datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z"),
        "environment": {"python": sys.version.split()[0], "numpy": np.__version__, "scipy": scipy.__version__},
        "family_size": k, "family_size_in_the_final_table": k_final, "family_size_expected_by_amendment_4": K_EXPECTED,
        "guard": {"limit": GUARD, "exceeded": over_guard},
        "widest_reading": W,
        "corrected_p": "min(1, family size x raw p); a raw p at a floor is a bound (raw_p_bound '<=')",
        "columns": columns,
        "rows": [clean(r) for r in rows],
        "counts": {**counts, "family_by_significance_status": {
            "significant after correction": len(sig), "of which at a bound": sum(1 for r in sig if r["raw_p_bound"]),
            "significant before correction only": len(before_only),
            "significant before correction; after correction not shown (the raw p is a bound)": [r["number"] for r in unshown],
            "not significant": len(notsig), "no p": [r["number"] for r in nop]},
            "by_block": {b: sum(1 for r in rows if (r["block"] or "submitted, unchanged") == b) for b in
                         sorted({(r["block"] or "submitted, unchanged") for r in rows})}},
        "applied": {"rulings": {"B1": b1, "B2": b2, "B3_B4": b34, "B5": b5, "B6": b6}, "RV22": rv22,
                    "T218": "note extended: its control's pass-rate row is T223; it keeps its bound"},
        "changes_against_the_final_table": changes,
        "item_4_values": item4,
        "item_5_corrected_p_below_0.05": [r["number"] for r in sig],
        "item_5_significant_before_correction_only": [r["number"] for r in before_only],
        "item_5_before_correction_with_a_bound_not_shown_after": [final.brief_row(r, k) for r in unshown],
        "item_5_not_significant": [r["number"] for r in notsig],
        "item_5_no_p": [r["number"] for r in nop],
        "item_5_status_differs_from_the_final_table_at_174": [{**final.brief_row(r, k), "status_in_the_final_table": final_status[r["number"]],
                                                                "had_a_p_in_the_final_table": cmap[r["number"]]["raw_p"] != ""}
                                                               for r in differs_final],
        "item_5_rows_with_a_p_whose_status_differs": [r["number"] for r in differs_final_with_a_p],
        "reading_rules": rules,
        "item_6_status_differs_at_the_widest_reading": [{**final.brief_row(r, k), "status_at_the_widest_reading": r[wcol],
                                                          "corrected_p_at_the_widest_reading": min(1.0, W["widest_reading"] * float(r["raw_p"]))}
                                                         for r in differs_w],
        "checks_of_the_final_script_set_aside": aside,
        "earlier_files_sha256": {"before": SHA_BEFORE, "after": sha_after},
        "checks": draft.CHECKS, "checks_failed": len(bad),
        "files_read_sha256": draft.FILES_READ,
    }
    OUT_JSON.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"rows {len(rows)} | family {k} (final {k_final}; expected {K_EXPECTED}) | by class {counts}")
    print(f"corrected p below 0.05: {len(sig)} | before correction only: {len(before_only)} | bound not shown after correction: "
          f"{[r['number'] for r in unshown]} | not significant: {len(notsig)} | no p: {[r['number'] for r in nop]}")
    print(f"status differs from the final table: {[(r['number'], final_status[r['number']], r['significance_status']) for r in differs_final]}")
    print(f"widest reading {W['widest_reading']} (family + {W['added']}); status differs there: {[r['number'] for r in differs_w]}")
    print(f"new rows: {[(r['number'], r['class']) for r in new]} | B6: no row; {b6['n_stored_p_values']} stored p-values")
    print(f"checks {len(draft.CHECKS)}, failed {len(bad)} | checks of the final script set aside: {len(aside)}")
    if over_guard:
        print(f"STOP POINT 2: the family {k} exceeds {GUARD}")
        return 2
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
