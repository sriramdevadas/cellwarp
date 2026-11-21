#!/usr/bin/env python
"""s13_inventory_ruled.py: brief 8, ruling pass, step 2. The test inventory after the adviser's ruling.

Paper PONE-D-26-42571, revision. Rules: analysis/redteam/revision/PLAN.md, "Brief 8: the test inventory of the revised
paper" (commit 06853f5) with "Brief 8, amendment 1 (2026-11-21): ruling on the nine borderline items" and "Brief 8,
amendment 2 (2026-11-21): RV20" (commit ef58ca8, committed alone before this script existed).

What this script does
---------------------
It imports the row builder of s13_inventory_draft.py (the draft of brief 8, which stays as it is), checks that the
builder returns the committed draft table cell for cell, and applies the ruling:

  1. Every existing number keeps its row. Seven family rows are added after the last number used (T188):
     T189 to T194, the six k = 1 cells of RV14 (A before, A after, B before, B after, C before, C after; ruling 1),
     and T195, correlation linkage at K = 20 (ruling 2). The pass-rate row of RV14 (T174) then covers the six cells
     that remain (k = 3). The two sweep rows keep their cells and counts; T195 is noted as one cell of its sweep.
  2. No row is added for an item ruled outside (rulings 3 to 9).
  3. T82 and T83 take the values of RV20 (rv20_layer1_exclusion_p.json) if its gate passed.
  4. Every corrected p is recomputed with the ruled family size.
  5. Four columns are added: membership_ground, significance_status, headroom, significance_status_at_313.

It runs no analysis: it reads stored results. It writes two files beside itself and nothing else:

    s13_inventory_ruled.csv     one row per inventory entry
    s13_inventory_ruled.json    the same rows, the lists and counts behind RESULTS_brief8_ruling.md, the evidence
                                read for the premises of the rulings, and the checks

Run:  .venv/bin/python -I -B analysis/redteam/revision/s13_inventory_ruled.py
"""
from __future__ import annotations

import sys

sys.dont_write_bytecode = True      # importing the draft script must not leave a __pycache__ beside it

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
OUT_CSV = HERE / "s13_inventory_ruled.csv"
OUT_JSON = HERE / "s13_inventory_ruled.json"
DRAFT_FILES = [REV + "s13_inventory_draft.py", REV + "s13_inventory_draft.csv", REV + "s13_inventory_draft.json"]
RV20 = REV + "rv20_layer1_exclusion_p.json"

K_EXPECTED = 158        # amendment 1: "Expected family: 151 + 6 + 1 = 158"
K_WIDEST = 313          # amendment 1, sensitivity statement: the family under the widest reading of the nine items
ROWS_EXPECTED = {"rows": 190, "family": 158, "pass rate": 15, "descriptive": 17}


def sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


DRAFT_SHA_BEFORE = {rel: sha(rel) for rel in DRAFT_FILES}

# ---------------------------------------------------------------------------------------------------------------
# the row builder of the draft, imported from its file (the draft script writes nothing when imported)
# ---------------------------------------------------------------------------------------------------------------
_spec = importlib.util.spec_from_file_location("s13_inventory_draft", HERE / "s13_inventory_draft.py")
draft = importlib.util.module_from_spec(_spec)
sys.modules["s13_inventory_draft"] = draft
_spec.loader.exec_module(draft)

check = draft.check
jget = draft.jget
NEW_COLUMNS = ["membership_ground", "significance_status", "headroom", "significance_status_at_313"]
COLUMNS = list(draft.COLUMNS) + NEW_COLUMNS
VLAB = {"A": "A (per-cell covariates regressed out)", "B": "B (centred on the donor group)", "C": "C (both)"}
TEXTS = {"manuscript": "docs/submission/plosone/manuscript_combined.txt", "S1 Text": "docs/submission/plosone/S1_Text.txt",
         "S2 Text": "docs/submission/plosone/S2_Text.txt"}


def blank(**kw):
    r = {c: "" for c in draft.COLUMNS}
    r.update(kw)
    return r


# ---------------------------------------------------------------------------------------------------------------
# step 2, item 3: T82 and T83 take the values of RV20
# ---------------------------------------------------------------------------------------------------------------
def apply_rv20(by):
    d = draft.jload(RV20)
    gate = bool(d["gate"]["passed"]) and d["checks_failed"] == 0
    check("RV20: gate passed and none of its checks failed", gate, f"gate {d['gate']['passed']}, failed checks {d['checks_failed']}")
    out = {"gate_passed": gate, "seed": d["seed"], "n_permutations": d["n_permutations"], "code_path": d["code_path"]["how"], "rows": {}}
    if not gate:
        out["applied"] = False
        return out
    n_perm = d["n_permutations"]
    for tid in ("T82", "T83"):
        r, t = by[tid], d["tests"][tid]
        check(f"{tid}: the draft row carries the printed bound and no stored p", r["raw_p_bound"] == "<" and r["raw_p_how"].startswith("NOT STORED"))
        check(f"{tid}: RV20's obs/null is the value of the draft row", abs(t["obs_null"] - float(r["value"])) < 1e-12, f"{t['obs_null']} vs {r['value']}")
        cnt = t["permutations_at_or_below_the_observed_distance"]
        pf = Fraction(cnt + 1, n_perm + 1)
        check(f"{tid}: RV20's p is (count + 1) / (permutations + 1)", t["p_value"] == (cnt + 1) / (n_perm + 1) and t["p_value_as_a_fraction"] == f"{pf.numerator}/{pf.denominator}")
        floor = draft.is_floor(t["p_value"], n_perm)
        head, marker, _ = r["note"].partition(" No tracked file stores this p")
        check(f"{tid}: the sentence of the draft note that RV20 replaces is found", bool(marker))
        before = {k: r[k] for k in ("value", "raw_p", "raw_p_bound", "raw_p_how", "source_file", "source_field")}
        r.update(
            value=t["obs_null"], raw_p=t["p_value"], raw_p_bound="<=" if floor else "",
            raw_p_how=draft.perm_how(t["p_value"], n_perm) + (". Stored by RV20, which repeats the submitted test through its code path "
                                                              "(same inputs and gene lists, seed 42); the submitted run computed this p and did not keep it"),
            source_file=RV20, source_field=f"tests.{tid}.p_value (obs/null: tests.{tid}.obs_null)",
            note=(head + f" RV20 (amendment 2) repeats the test and stores what the submitted run discarded: observed distance "
                  f"{t['observed_distance']:.4f}, null median {t['null_median']:.4f}, {cnt} of {n_perm:,} permuted distances at or below the "
                  f"observed one (the smallest is {t['null_minimum']:.2f}). The stored p is "
                  + ("above 1.0e-4: the revised texts replace 'p < 10^-4' by it." if t["p_value_above_1.0e-4"] else
                     "not above 1.0e-4, so the printed 'p < 10^-4' stands.")
                  + " In the draft of brief 8 this row carried the printed bound."))
        r["_p_exact"] = pf
        out["rows"][tid] = {"obs_null": t["obs_null"], "observed_distance": t["observed_distance"], "null_median": t["null_median"],
                            "permutations_at_or_below_the_observed_distance": cnt, "p_value": t["p_value"],
                            "p_value_as_a_fraction": t["p_value_as_a_fraction"], "p_above_1.0e-4": t["p_value_above_1.0e-4"],
                            "gate": t["gate"], "draft_row_before": before}
    # ---- T83's description, carried from the draft, called the 1,158 excluded genes "further" genes. RV20 stores the
    #      counts: 1,158 is everything excluded, the ribosomal-protein genes of T82 included.
    n82, n83 = d["tests"]["T82"]["genes_excluded"], d["tests"]["T83"]["genes_excluded"]
    old_par = "(1,158 further genes)"
    check("T83: the parenthesis of the draft description that RV20's counts correct is found", by["T83"]["description"].count(old_par) == 1
          and n83 == 1158 and n82 == 68)
    new_par = f"({n83:,} genes in all: the {n82} ribosomal-protein genes of T82 and {n83 - n82:,} further housekeeping genes)"
    out["T83_description"] = {"draft": by["T83"]["description"], "ruled": by["T83"]["description"].replace(old_par, new_par),
                              "genes_excluded": {"T82": n82, "T83": n83, "housekeeping_genes_beyond_the_ribosomal_ones": n83 - n82}}
    by["T83"]["description"] = out["T83_description"]["ruled"]
    draft.PRINTED_BOUND_NO_STORED_P.clear()
    out["applied"] = True
    return out


# ---------------------------------------------------------------------------------------------------------------
# step 2, item 1: the seven family rows that join by rulings 1 and 2
# ---------------------------------------------------------------------------------------------------------------
def add_ruled_rows(rows, by):
    n = max(int(r["number"][1:]) for r in rows) + 1
    check("the last number used by the draft is T188", n == 189, str(n))
    new = []
    # ---- ruling 1: RV14, k = 1, before and after rotation, under A, B and C
    for v in ("A", "B", "C"):
        a = jget(draft.RV14, ["versions", v, "adjusted"])
        for arm, alabel in (("pre", "before"), ("post", "after")):
            c = a[f"label_shuffle_{arm}"]["k=1"]
            m = c["n_null_geq_observed"] + 1
            check(f"RV14 {v} {arm} k=1: the stored p is (permuted values at or above the observed one + 1) / 10,001",
                  c["p"] == m / 10001, f"{c['p']} vs {m}/10001")
            r = blank(
                number=f"T{n}", block="E", category="Two-layer",
                description=(f"Layer 2 sensitivity on the primary pair (RV14), version {VLAB[v]}: mean S at k = 1 {alabel} the "
                             f"centroid-optimal rotation, against its label-shuffle null"),
                status="new", label="post hoc", test_type="Label permutation", n=a["n_types"],
                statistic=f"S ({arm}-rotation)", value=c["observed"], raw_p=c["p"],
                raw_p_bound="<=" if draft.is_floor(c["p"], 10000) else "",
                raw_p_how=(f"stored permutation p (10,000 permutations): {m:,}/10,001, {c['n_null_geq_observed']:,} permuted values at or "
                           f"above the observed one"),
                source_file=draft.RV14, source_field=f"versions.{v}.adjusted.label_shuffle_{arm}.k=1.p",
                note=(f"Null mean {c['null_mean']:.4f}; cells human / mouse {a['cells']['human']:,} / {a['cells']['mouse']:,}. Joins the family "
                      f"by ruling 1 of amendment 1 (the RV14 rule: 'k = 1. Reported as found, with its p, for each version'). In the draft "
                      f"of brief 8 this cell was one of the twelve cells of the pass-rate row T174."))
            r["class"] = "family"
            r["_p_exact"] = Fraction(m, 10001)
            r["_ruled"] = {"ruling": 1, "version": v, "arm": alabel, "ground": (
                "F2 a, c (ruling 1): the RV14 rule reports k = 1 with its p for each version; the ruling states that the revised text "
                "prints all six")}
            new.append(r)
            n += 1
    # ---- ruling 2: correlation linkage at K = 20
    sw = jget(draft.RV2, ["step2_sweep", "correlation"])
    rec = [x for x in sw if x["K_requested"] == 20]
    assert len(rec) == 1
    rec = rec[0]
    m = rec["n_null_leq_observed"] + 1
    check("RV2 correlation K = 20: the stored p is (permuted distances at or below the observed one + 1) / 100,001",
          abs(rec["p"] - m / (rec["n_perm"] + 1)) < 1e-15 and rec["n_perm"] == 100000, f"{rec['p']} vs {m}/100001")
    failing = sorted(x["K_requested"] for x in sw if not x["p"] < draft.ALPHA)
    wfail = sorted(x["K_requested"] for x in jget(draft.RV2, ["step2_sweep", "ward"]) if not x["p"] < draft.ALPHA)
    check("ruling 2: K = 20 is the first K at which the correlation linkage does not clear its null at p < 0.05",
          failing[0] == 20 and jget(draft.RV2, ["reading_rule_inputs", "correlation", "first_K_with_p_ge_0.05"]) == 20, str(failing))
    check("ruling 2: K = 15 is the first K at which Ward does not clear its null (the submitted row T67)", wfail[0] == 15, str(wfail))
    k19 = [x for x in sw if x["K_requested"] == 19][0]
    check("the K = 20 partition has 35 types", sum(rec["group_sizes"]) == 35)
    r = blank(
        number=f"T{n}", block="E", category="Global coherence",
        description="Marker-similarity-stratified null, correlation-linkage partition at K = 20",
        status="new", label="post hoc", test_type="Label permutation (stratified)", n=sum(rec["group_sizes"]), statistic="obs/null",
        value=rec["obs_null"], raw_p=rec["p"], raw_p_bound="",
        raw_p_how=(f"stored permutation p (100,000 permutations): {m:,}/100,001, {rec['n_null_leq_observed']:,} permuted distances at or below "
                   f"the observed one"),
        source_file=draft.RV2, source_field="step2_sweep.correlation[K_requested=20].p",
        note=(f"One cell of the correlation-linkage sweep (the pass-rate row T109), as T67 is of the Ward sweep: the first K at which "
              f"this linkage does not clear its null at p < 0.05 (K = 1 to 19 do; at K = 19, p = {k19['p']:.4f}). Joins the family by "
              f"ruling 2 of amendment 1. The run was added after submission (RV2); {rec['n_nonsingleton_groups']} of its 20 groups have "
              f"more than one type."))
    r["class"] = "family"
    r["_p_exact"] = Fraction(m, rec["n_perm"] + 1)
    r["_ruled"] = {"ruling": 2, "ground": ("F2 a (ruling 2): the ruling states that the revised text prints its p as the first K at which "
                                           "the correlation linkage no longer clears the null, as the submitted text does for Ward at K = 15 (T67)")}
    new.append(r)
    rows.extend(new)
    for r in new:
        by[r["number"]] = r

    # ---- the pass-rate row of RV14 covers the cells that remain (k = 3)
    t174 = by["T174"]
    check("T174 is the pass-rate row of RV14 with twelve cells in the draft", t174["source_file"] == draft.RV14 and t174["cells"] == 12
          and t174["class"] == "pass rate")
    remain, ctrl, rr = [], [], []
    for v in ("A", "B", "C"):
        a = jget(draft.RV14, ["versions", v, "adjusted"])
        u = jget(draft.RV14, ["versions", v, "unadjusted_on_the_same_types_and_cells"])
        for arm in ("pre", "post"):
            remain.append((v, arm, a[f"label_shuffle_{arm}"]["k=3"]["p"]))
            for k in ("k=1", "k=3", "k=5"):
                ctrl.append(u[f"label_shuffle_{arm}"][k]["p"])
        for k in ("k=1", "k=3", "k=5"):
            rr.append(a["random_rotation_post"][k]["p"])
    failing3 = [f"{v} k=3 {'before' if arm == 'pre' else 'after'} rotation (p = {p:.4f})" for v, arm, p in remain if not p < draft.ALPHA]
    before = {k: t174[k] for k in ("description", "test_type", "cells", "cells_passing", "source_field", "note")}
    t174.update(
        description=("Layer 2 sensitivity on the primary pair (RV14), the other cells: mean S at k = 3, before and after rotation, under "
                     "versions A, B and C, each against its label-shuffle null"),
        test_type=f"Label permutation ({len(remain)} cells)", cells=len(remain),
        cells_passing=sum(1 for *_, p in remain if p < draft.ALPHA),
        source_field="versions.<A|B|C>.adjusted.label_shuffle_<pre|post>.k=3.p",
        note=(("Not below 0.05: " + "; ".join(failing3) + ". " if failing3 else
               f"All {len(remain)} are below 0.05 (largest p {max(p for *_, p in remain):.4g}, the floor 1/10,001). ")
              + "In the draft of brief 8 this row also covered the six cells at k = 1; they are family rows T189 to T194 (ruling 1 of "
              "amendment 1), and the six cells at k = 5 are family rows T141 to T146. The same file also holds, for each version, the "
              f"unadjusted statistic on the same types and cells ({len(ctrl)} label-shuffle p-values, {sum(1 for p in ctrl if p < draft.ALPHA)} "
              f"below 0.05; those of A are the deposited run, those of B and C are one run) and a random-rotation null of the "
              f"post-rotation S ({len(rr)} p-values, {sum(1 for p in rr if p < draft.ALPHA)} below 0.05). p-values uncorrected."))
    check("T174 after the ruling: six cells remain", t174["cells"] == 6, str(t174["cells"]))

    # ---- the two sweep rows keep cells, counts, class and description; one clause of T109's note is brought up to date
    t109 = by["T109"]
    old_clause = "the K = 15 row of block B is its one family member"
    check("T109: the clause of its note that names the sweep's family members is found once", t109["note"].count(old_clause) == 1)
    t109_before = dict(t109)
    new_clause = "Its family members are the K = 15 row of block B (T70) and, by ruling 2 of amendment 1, the K = 20 row (T195)"
    t109["note"] = t109["note"].replace(old_clause, new_clause)
    check("T108 and T109: nothing but that clause of T109's note differs from the draft",
          all(t109[c] == t109_before[c] for c in draft.COLUMNS if c != "note") and t109["cells"] == 20 and by["T108"]["cells"] == 20
          and t109["note"] == t109_before["note"].replace(old_clause, new_clause))
    return {"new_rows": [r["number"] for r in new], "T174_in_the_draft": before,
            "T109_note_clause": {"draft": old_clause, "ruled": new_clause},
            "correlation_first_failing_K": failing[0], "ward_first_failing_K": wfail[0]}


# ---------------------------------------------------------------------------------------------------------------
# step 2, item 4: every corrected p with the ruled family size (the draft's own arithmetic)
# ---------------------------------------------------------------------------------------------------------------
def recompute(rows):
    for r in rows:
        for c in draft.COLUMNS:
            r.setdefault(c, "")
    fam = [r for r in rows if r["class"] == "family"]
    k = len(fam)
    for r in fam:
        if r["raw_p_bound"] == "<=" and r.get("_p_exact") is None:
            n_perm = int(round(1.0 / float(r["raw_p"]))) - 1
            assert draft.is_floor(float(r["raw_p"]), n_perm), r["number"]
            r["_p_exact"] = Fraction(1, n_perm + 1)
        r["largest_family_with_corrected_p_below_0.05"] = ""
        if r["raw_p"] in ("", None):
            r["corrected_p"] = ""
            r["raw_p_below_0.05"] = "n.a. (no p)"
            r["corrected_p_below_0.05"] = "n.a. (no p)"
            continue
        pf = draft.p_fraction(r)
        bound = r["raw_p_bound"]
        r["corrected_p"] = min(1.0, k * float(r["raw_p"]))
        r["corrected_p_bound"] = bound if k * pf < 1 else ""
        r["raw_p_below_0.05"] = draft.below(pf, bound, 1)
        r["corrected_p_below_0.05"] = draft.below(pf, bound, k)
        if r["corrected_p_below_0.05"] == "yes":
            r["largest_family_with_corrected_p_below_0.05"] = draft.largest_family(pf, bound)
    return k


# ---------------------------------------------------------------------------------------------------------------
# step 2, item 5: the four columns
# ---------------------------------------------------------------------------------------------------------------
def status_at(r, k):
    """significant after correction / significant before correction only / not significant, at family size k."""
    if r["class"] != "family":
        return "outside the family"
    if r["raw_p"] in ("", None):
        return "n.a. (no p)"
    pf, bound = draft.p_fraction(r), r["raw_p_bound"]
    raw, cor = draft.below(pf, bound, 1), draft.below(pf, bound, k)
    if cor == "yes":
        return "significant after correction" + (" (a bound)" if bound else "")
    if raw == "yes":
        if cor == "no":
            return "significant before correction only"
        return "significant before correction; after correction not shown (the raw p is a bound)"
    if raw == "no":
        return "not significant"
    return "not shown (the raw p is a bound)"


def headroom(r):
    """The largest family at which the corrected p stays below 0.05 (0 when the raw p is not below 0.05)."""
    if r["class"] != "family" or r["raw_p"] in ("", None):
        return ""
    pf = draft.p_fraction(r)
    assert pf > 0, r["number"]                        # no family row has a raw p of exactly zero
    return draft.largest_family(pf, r["raw_p_bound"])


def ground(r, genestd_ids, adjusted_ids):
    """Which of F2 a, b or c puts a family row in the family; F3, F4 or R0 for a row outside it."""
    if "_ruled" in r:
        return r["_ruled"]["ground"]
    num, cls, src = int(r["number"][1:]), r["class"], r["source_file"]
    if num <= 69:                                           # the 64 submitted rows
        if cls == "family":
            g = "F2 b: family row of the submitted table"
            if r["number"] in ("T51", "T52"):
                g += "; stays under F5, relabelled 'performed, not reported'"
            if r["status"] == "corrected":
                g += "; takes a corrected value under F5"
            return g
        if cls == "pass rate":
            return "F3: a pass rate over repeated sub-tests, outside the family in the submitted table (its footnote)"
        if r["number"] == "T62":
            return ("R0: the claim rests on the magnitude of the correlation, so the p that S2 Fig C prints tests a hypothesis the paper "
                    "does not advance (submitted footnote; amendment 1 names this row)")
        return "F4: a descriptive or simulation-diagnostic quantity with no inferential claim (submitted footnote)"
    blk = r["block"]
    if blk == "B":
        i = r["_extra"]["b_index"]
        printed = draft.B_SPEC[i][4]
        if i == 3:
            return ("F2 a: the submitted text calls this cell significant without a number (manuscript line 158); Fig 2B gives each "
                    "cell's p (its legend, manuscript line 66)")
        if i == 6:
            return "F2 a: no p in the prose; Fig 2B gives each cell's p (its legend, manuscript line 66)"
        if i == 21:
            return f"F2 a, c: p reported in the submitted texts ({printed}); the RV19 rule gives the exact p of test (b)"
        return f"F2 a: p reported in the submitted texts ({printed})"
    if blk == "C":
        if cls == "family":
            return ("F2 c, a: the cell the RV6 replication rule names (unscaled weighting, k = 5, after rotation); the submitted texts "
                    "print 'all p < 10^-4' for the grid (S14 Table)")
        return "F3: one row for the cells of a grid or restriction; p-values uncorrected"
    if blk == "D":
        return "F3: one row per sweep; p-values uncorrected"
    assert blk == "E", r["number"]
    if cls == "pass rate":
        return "F3: the other cells of the grid; p-values uncorrected"
    if cls == "descriptive":
        if src == draft.G3:
            return "R0 (ruling 3): the nine other fits of G3 are given as magnitudes; no p is printed for any of them"
        if "S16 Table" in r["description"]:
            return "F4 (classification E): correlations tabulated with intervals that the text does not read against zero"
        return "F4: no null (descriptive)"
    # family rows of block E
    if src == draft.G3:
        return ("F2 a, c: classification E lists it with its p; G3's rule (analysis/redteam/gate2/PLAN.md) reads the "
                "composition-matched cross-species value")
    if id(r) in genestd_ids:
        return ("F2 a, c: interval read against zero (F1); the brief 8 rule for the abstract counts the pairs whose interval excludes "
                "zero and the pairs significant after correction; the RV10 rule counts pairs for every measure")
    if id(r) in adjusted_ids:
        return "F2 a, c: adjusted interval read against zero (F1); the RV18 rule counts the pairs whose adjusted interval excludes zero"
    if r.get("_extra", {}).get("measure") and r.get("_extra", {}).get("pair"):
        return ("F2 a, c: interval read against zero (F1); the RV10 rule says a measure reproduces 'on all four pairs' only if its "
                "interval excludes zero on all four, otherwise the text gives the count")
    if src == draft.RV16:
        return ("F2 a, c: interval read against zero (F1); the RV16 rule reads the Fisher interval of each species, and its amendment 1 "
                "has both readings reported with their intervals")
    if src == draft.RV17:
        return "F2 a: the RV17 rule has the value quoted with its p"
    if src == draft.RV14:
        return "F2 c: the RV14 rule rests the orientation claim on k = 5 before and after rotation under A, B and C"
    if src == draft.RV15:
        return "F2 c: the RV15 rule (unscaled weighting, k = 5, after rotation: the pairs in which the replication holds under A, B and C)"
    if src == draft.RV7:
        return ("F2 a, c: interval read against zero (F1); the brief 8 rule for the harmonized design counts the pairings whose "
                "corrected p is below 0.05")
    raise AssertionError(f"no ground for {r['number']}")


# ---------------------------------------------------------------------------------------------------------------
# step 3, items 7 and 8: T60 and T61; what the record shows for the premises of the rulings
# ---------------------------------------------------------------------------------------------------------------
def t60_t61(by):
    out = {}
    for tid, vec, mag_file in (("T60", draft.t60_vectors, "output/phase2/sensitivity/smartseq2/rigidity_comparison.csv"),
                               ("T61", draft.t61_vectors, "output/phase2/scaled_35types/residuals_ranked.csv")):
        frac, rank, where = vec()
        rho, p = draft.corr_p_vectors(frac, rank)
        r = by[tid]
        check(f"{tid}: the row carries the correlation of the Smart-seq2 fraction with the rank column", rho == r["value"] and p == r["raw_p"])
        table = {x["cell_type"]: (float(x["rank"]), float(x["residual_magnitude"])) for x in draft.cload(mag_file)}
        types = sorted(table)
        check(f"{tid}: the rank column of {mag_file} is the one used", [table[t][0] for t in types] == rank)
        mags = [table[t][1] for t in types]
        order = sorted(types, key=lambda t: table[t][0])
        desc = all(table[a][1] > table[b][1] for a, b in zip(order, order[1:]))
        check(f"{tid}: rank 1 is the largest residual and the magnitude falls strictly as the rank number rises", desc
              and table[order[0]][0] == 1 and table[order[-1]][0] == len(types))
        rho_m, p_m = draft.corr_p_vectors(frac, mags)
        check(f"{tid}: against the residual magnitude the correlation has the opposite sign and the same p",
              abs(rho_m + rho) < 1e-12 and abs(p_m - p) < 1e-12, f"{rho_m} vs {-rho}")
        out[tid] = {"description": r["description"], "submitted_value": r["submitted_value"], "submitted_raw_p": r["submitted_raw_p"],
                    "recomputed_rho_with_rank_position": rho, "recomputed_p": p, "per_type_tables": where,
                    "rho_with_the_residual_magnitude": rho_m, "p_with_the_residual_magnitude": p_m,
                    "rank_1": {"cell_type": order[0], "residual_magnitude": table[order[0]][1]},
                    f"rank_{len(types)}": {"cell_type": order[-1], "residual_magnitude": table[order[-1]][1]},
                    "magnitude_strictly_decreasing_with_rank": desc}
    out["sign"] = ("The submitted values are correlations of the Smart-seq2 fraction with the type's rank position, not with the residual "
                   "itself. Rank position runs from 1 for the largest residual to 35 for the smallest, so against the residual "
                   "magnitude each correlation has the opposite sign and the same p.")
    return out


def lines_of(rel):
    draft._note_file(rel)
    return (ROOT / rel).read_text(encoding="utf-8").split("\n")


def evidence(rows, by):
    """What the record shows for each premise of amendment 1 that a file in the repository can bear out or not.
    The revised text is not in the repository; premises about it are marked 'not checkable here'."""
    ev = []

    def item(ruling, premise, holds, found, where):
        ev.append({"ruling": ruling, "premise": premise, "borne_out_by_the_record": holds, "found": found, "where": where})

    ms, s1, s2 = lines_of(TEXTS["manuscript"]), lines_of(TEXTS["S1 Text"]), lines_of(TEXTS["S2 Text"])
    plan = lines_of(REV + "PLAN.md")

    # ---- ruling 1
    k1 = [i + 1 for i, ln in enumerate(plan) if ln.startswith("- k = 1. Reported as found, with its p, for each version.")]
    item(1, "The RV14 rule says the k = 1 cells are reported with their p", len(k1) == 1,
         "PLAN.md, RV14 reading rules: '- k = 1. Reported as found, with its p, for each version.'", f"{REV}PLAN.md line {k1}")
    item(1, "The revised text prints all six", "not checkable here", "the revised text is not in the repository", "")
    a_pre = by["T189"]
    item("what the adviser knew", "k = 1 before rotation under A: raw p about 3.0e-4, headroom about 166",
         a_pre["raw_p"] == 3 / 10001 and headroom(a_pre) == 166,
         f"raw p {a_pre['raw_p']:.6g} = 3/10,001; headroom {headroom(a_pre)}", f"{draft.RV14}: {a_pre['source_field']}")
    item("what the adviser knew", "T95: the family could reach 178", headroom(by["T95"]) == 178,
         f"raw p {by['T95']['raw_p']:.6g}; headroom {headroom(by['T95'])}", by["T95"]["source_file"])

    # ---- ruling 2
    l334 = ms[333]
    printed_ward = "K = 15 → 0.963, p = 0.086" in l334
    printed_corr = "even at K = 15 (p = 5.6 × 10⁻⁴)" in l334
    item(2, "The submitted text prints the p of Ward at K = 15 (T67), the first K at which Ward no longer clears the null",
         printed_ward, "'K = 15 → 0.963, p = 0.086'", "manuscript line 334")
    prose_p = []
    for name, lines in (("manuscript", ms), ("S1 Text", s1), ("S2 Text", s2)):
        for i, ln in enumerate(lines, 1):
            # a p printed for a named K: 'K = n', then at most 25 characters with no letter, then 'p = value'
            for mm in re.finditer(r"K\s*=\s*(\d+)[^A-Za-z]{0,25}?p\s*=\s*([0-9.]+(?:\s*×\s*10[⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)?)", ln):
                prose_p.append(f"{name} line {i}: K = {mm.group(1)}, p = {mm.group(2)}")
    item(2, "The prose of the submitted texts prints a p for no cell of either sweep but Ward K = 15 and correlation K = 15",
         printed_ward and printed_corr and all("K = 15" in x for x in prose_p),
         "; ".join(prose_p) + "; the other cells are given as obs/null without a p (K = 5, 8, 10) or as 'p < 0.05 at every K from 1 through 14'",
         "manuscript lines 307 and 334; S1 Text lines 13 and 78")
    s10_rel = "docs/supplementary_materials/table_S10_markernull.csv"
    s10 = draft.cload(s10_rel)
    s10_cells = [f"{x['partition']}: p = {x['p_100k']}" for x in s10 if "Ward" in x["partition"] or "anchor" in x["partition"]
                 or "correlation" in x["partition"]]
    other = [x for x in s10 if re.search(r"K=(1 anchor|5 |8 |10 )", x["partition"] + " ")]
    item(2, "No p is printed for any other cell of either sweep (supporting tables included)", False if other else True,
         "S10 Table as submitted prints p_100k for " + "; ".join(f"{x['partition']} ({x['p_100k']})" for x in other)
         + ". These are cells of the Ward sweep (F3 row T108); S14 Table prints the cells of the basal-ganglia grid in the same way "
           "(F3 row T102)", s10_rel)
    ev[-1]["s10_rows_with_a_p"] = s10_cells

    # ---- ruling 3
    g = draft.jload(draft.G3)
    cs, ss = g["cross_species"]["spaces"], g["same_species"]
    fits = {"cross-species, log1p, composition-matched (the family row T110)": cs["log1p_cp10k"]["composition_matched"],
            "cross-species, log1p, unweighted on the shared tissues": cs["log1p_cp10k"]["unweighted_shared_tissue"],
            "cross-species, log2, composition-matched": cs["log2_cpm1"]["composition_matched"],
            "cross-species, log2, unweighted": cs["log2_cpm1"]["unweighted_shared_tissue"]}
    for key, lab in (("ts_vs_cellhint", "Tabula Sapiens against CellHint"), ("tms_vs_sun2023", "Tabula Muris Senis against Sun2023")):
        for kk, ll in (("composition_matched", "composition-matched"), ("unweighted_shared_tissue", "unweighted"),
                       ("cross_species_on_same_types", "cross-species on the same types")):
            fits[f"{lab}, {ll}"] = ss[key][kk]
    three = {f"{v['obs_null']:.3f}": k for k, v in fits.items()}
    item(3, "0.489, 0.458 and 0.391 are values of G3's nine other fits, beside 0.505",
         all(x in three for x in ("0.489", "0.458", "0.391", "0.505")) and three["0.505"].endswith("(the family row T110)"),
         "; ".join(f"{x}: {three.get(x)}" for x in ("0.505", "0.489", "0.458", "0.391")), draft.G3)
    ev[-1]["the_ten_fits"] = {k: {"obs_null": v["obs_null"], "p": v["p_value"]} for k, v in fits.items()}
    corr_rel = "analysis/redteam/MANUSCRIPT_CORRECTIONS.md"
    corr = lines_of(corr_rel)
    g3_lines = [i + 1 for i, ln in enumerate(corr) if "(G3)" in ln]
    g3_p = [i for i in g3_lines if re.search(r"(0\.458|0\.533|0\.391|0\.381|0\.489)[^|]{0,60}p\s*[=<≤]", corr[i - 1])]
    item(3, "No p is printed for any of the nine (nearest record: the corrections file; the revised text is not in the repository)",
         not g3_p, f"corrections file rows citing G3 (lines {g3_lines}) give 0.505, 0.458 and 0.533 against 0.391 and 0.381 as "
                   f"magnitudes, with no p beside them; row 13 calls the same-species comparison 'now a tested result'", corr_rel)

    # ---- ruling 4
    w_line = [i + 1 for i, ln in enumerate(corr) if "Kendall's W is" in ln]
    w_txt = re.search(r"Kendall's W is [^;]+", corr[w_line[0] - 1]).group(0) if w_line else ""
    rv17 = draft.jload(draft.RV17)
    oldc, newc = rv17["old_deposited_columns"], rv17["new_corrected_pan_census_column"]
    item(4, "The supporting text reports W on the complete block with its p and does not print the 17-type variant",
         "not checkable here", (f"the revised text is not in the repository. The corrections file (line {w_line}) words it as \"{w_txt}\", a "
                                f"range that spans both variants on the deposited columns (complete block {oldc['kendall_w_complete_block']['W']:.3f}, "
                                f"p = {oldc['kendall_w_complete_block']['p_perm']:.3f}; 17 types {oldc['kendall_w_all_17_types']['W']:.3f}, "
                                f"p = {oldc['kendall_w_all_17_types']['p_perm']:.3f}): its 'p ≥ 0.73' is the p of the 17-type variant. With the "
                                f"corrected column: complete block {newc['kendall_w_complete_block']['W']:.3f}, p = "
                                f"{newc['kendall_w_complete_block']['p_perm']:.3f} (T139); 17 types {newc['kendall_w_all_17_types']['W']:.3f}, "
                                f"p = {newc['kendall_w_all_17_types']['p_perm']:.3f}"), corr_rel)

    # ---- ruling 5
    l29 = s1[28]
    mm = re.search(r"Layer 1 is nearly unmoved \(([^)]*)\)", l29)
    item(5, "S1 Text gives the two basal-ganglia Layer 1 ratios as magnitudes and prints no p",
         bool(mm) and "0.360 pooled against 0.361 restricted" in mm.group(1) and not re.search(r"\bp\s*[=<]", mm.group(1)),
         f"'Layer 1 is nearly unmoved ({mm.group(1) if mm else ''})'", "S1 Text line 29")

    # ---- ruling 6
    six = ["V2", "G1", "C1", "G5", "A4", "G4"]
    have = [r["number"] for r in rows if any(re.search(rf"\({t}\)|\b{t}\b", r["description"]) for t in six)]
    item(6, "V2, G1, C1, G5, A4 and G4 are descriptive rows of the draft", not (len(have) == 0),
         ("the draft has no row for any of the six" if not have else f"rows {have}")
         + " (RESULTS_brief8.md, Borderline item 4: 'Not listed'). No row is added (step 2, item 2), so the table has none", REV + "s13_inventory_draft.csv")
    six_p = []
    for i, ln in enumerate(corr, 1):
        cells = [c.strip() for c in ln.split("|")]
        if len(cells) < 8:
            continue                                     # not a row of the corrections table
        tests, wording = cells[-3], cells[-2]
        p_pat = r"(?<![A-Za-z0-9])p\s*(?:[=<≤≥]\s*)?[0-9][0-9.]*"
        if any(re.search(rf"\b{t}\b", tests) for t in six) and re.search(p_pat, wording):
            six_p.append({"line": i, "row": cells[1], "tests_cited": tests,
                          "p_in_the_proposed_wording": [wording[max(0, mm.start() - 40):mm.end()] for mm in re.finditer(p_pat, wording)][:4]})
    item(6, "The text uses their values as magnitudes and prints none of their p-values (nearest record: the corrections file)",
         "not checkable here", ("the revised text is not in the repository. Rows of the corrections file that cite one of the six and "
                                "print a p in their proposed wording: " + (json.dumps(six_p, ensure_ascii=False) if six_p else "none")
                                + ". Where a row is listed, the p-values in it are those of tests 1f and V5 (Kendall's W, top-set "
                                  "overlap), which that row also cites, not of the six"), corr_rel)

    # ---- ruling 7
    l100 = s1[99]
    mm = re.search(r"while the unfiltered joint test and both expression-matched tests returned none and so report that run.s floor of 1\.0 × 10⁻⁵", l100)
    bs_rel = "analysis/conserved_contribution/breadth_sensitivity_results.json"
    bs = draft.jload(bs_rel)["enrichment"]
    three_p = {"unfiltered pool, expression-matched (100,000 draws)": bs["unfiltered"]["expression_matched"]["p_empirical"],
               "unfiltered pool, expression-and-specificity-matched (100,000 draws)": bs["unfiltered"]["joint_expr_tau_matched"]["p_empirical"],
               "filtered pool (genes detected in all 35 types), expression-matched (100,000 draws)": bs["strictest"]["expression_matched"]["p_empirical"]}
    check("ruling 7: the three p-values S1 Text line 100 reports as that run's floor are stored as 1/100,001",
          all(abs(p - 1 / 100001) < 1e-18 for p in three_p.values()), str(three_p))
    item(7, "No text reports any of the 81 p-values stored in block B's result files", not bool(mm),
         ("S1 Text line 100 reports three of them: '" + (mm.group(0) if mm else "") + "'. Stored: " + "; ".join(f"{k}: {v:.6g}" for k, v in three_p.items())
          + ". The first two are the tests of T93 and T94 at 100,000 draws in place of 1,000,000; the third (median percentile "
          + f"{bs['strictest']['obs_median_C_percentile']:.3f} against a matched null of {bs['strictest']['expression_matched']['null_median']:.3f}) "
          + "has no row. RESULTS_brief8.md, Borderline item 6, called all 81 'not reported'; for these three that was wrong"),
         f"S1 Text line 100; {bs_rel}")
    ev[-1]["the_three"] = three_p
    s4_rel = "docs/supplementary_materials/table_S4.csv"
    s4 = draft.cload(s4_rel)
    lvl3 = [x for x in s4 if x["Harmonization level"].startswith("Level 3")]
    item(7, "No supporting table prints any of the 81", not bool(lvl3),
         ("S4 Table prints one: '" + "; ".join(f"{x['Harmonization level']}: rho {x['Spearman rho']}, p {x['p-value']}, n {x['n_types']}" for x in lvl3)
          + "'. The table and manuscript line 319 describe it as identical to Level 2 (T98): the cell-count cap changes nothing"), s4_rel)
    item(7, "(the same ground as T62) one of the 81 is the stored p of T62, which S2 Fig C prints", True,
         "amendment 1, R0, names this case: the claim rests on the magnitude, so that p stays outside", "manuscript line 298")

    # ---- ruling 8
    hits = []
    for name, lines in (("manuscript", ms), ("S1 Text", s1), ("S2 Text", s2)):
        for i, ln in enumerate(lines, 1):
            for mm in re.finditer(r"lemur|MCA", ln):
                win = ln[max(0, mm.start() - 160):mm.end() + 160]
                if re.search(r"ρ|rho|Spearman", win):
                    hits.append(f"{name} line {i}")
    item(8, "No text prints the ranking correlation of MCA x HCA or of the mouse lemur comparison", not hits,
         ("no sentence of the three texts has 'lemur' or 'MCA' within 160 characters of 'ρ', 'rho' or 'Spearman'" if not hits else
          f"to read: {sorted(set(hits))}") + "; S1 Table sheet 2 gives the two comparisons' ranks per type, with no correlation",
         "the three submitted texts; docs/supplementary_materials/table_S1.xlsx")

    # ---- ruling 9
    l58 = s1[57]
    c1 = "A matched-n human–mouse control on the same 12-type subset is stronger (obs/null = 0.440)." in l58
    c2 = "(matched-n human–mouse control 0.485)" in l58
    item(9, "S1 Text gives the two matched-n control ratios of the macaque section as magnitudes", c1 and c2,
         "'A matched-n human–mouse control on the same 12-type subset is stronger (obs/null = 0.440)'; '(matched-n human–mouse control 0.485)'",
         "S1 Text line 58")
    t11 = [f"{name} line {i}" for name, lines in (("manuscript", ms), ("S1 Text", s1), ("S2 Text", s2))
           for i, ln in enumerate(lines, 1) if re.search(r"Wilcoxon|paired t-test|paired t test", ln)]
    item(9, "The two p-values stored beside T11 are printed nowhere", not t11,
         "the words 'Wilcoxon' and 'paired t-test' do not occur in the three texts" if not t11 else str(t11), "the three submitted texts")

    # ---- beside the rulings: p-values printed in a supporting table that have no row
    import openpyxl
    s1t_rel = "docs/supplementary_materials/table_S1.xlsx"
    draft._note_file(s1t_rel)
    ws = openpyxl.load_workbook(ROOT / s1t_rel, read_only=True, data_only=True)["Biological Predictors"]
    feats = [x for x in ws.iter_rows(values_only=True)][1:]
    uni_rel = "analysis/biological_predictors/univariate_correlations.csv"
    uni = {x["feature"]: x for x in draft.cload(uni_rel)}
    fam_rows = [r for r in rows if r["class"] == "family"]
    t47_sub = {x["column"]: x for x in draft.cload("output/phase2/diagnostics/expression_level_vs_rigidity/correlations.csv")}
    check("T47's sub-test table has 11 rows", len(t47_sub) == 11)
    listed = []
    for f in feats:
        name, rho, p = f[0], float(f[1]), float(f[2])
        full_rho, full_p = float(uni[name]["spearman_rho"]), float(uni[name]["p_value"])
        ok_file = abs(full_rho - rho) < 5e-5 and abs(full_p - p) < 5e-5
        match = []
        for r in fam_rows:
            # (1) a submitted row that prints the same |rho| and p; (2) any family row whose stored value and p are the
            # same numbers; (3), below the loop: the sub-test of T47 computed on the same per-type column
            try:
                sv, sp = float(r["submitted_value"]), float(r["submitted_raw_p"])
                a1, _ = draft.agrees(abs(rho), abs(sv))
                a2, _ = draft.agrees(p, sp)
                if a1 and a2:
                    match.append(r["number"])
                    continue
            except ValueError:
                pass
            if isinstance(r["value"], float) and isinstance(r["raw_p"], float) and abs(abs(r["value"]) - abs(full_rho)) < 1e-9 \
                    and abs(r["raw_p"] - full_p) < 1e-9:
                match.append(r["number"])
                continue
        col = uni[name]["column"]
        if col in t47_sub and abs(float(t47_sub[col]["rho"]) - full_rho) < 1e-12 and abs(float(t47_sub[col]["pval"]) - full_p) < 1e-12:
            match.append(f"T47 (its sub-test on the same per-type column, {col})")
        listed.append({"feature": name, "rho": rho, "p": p, "is_the_stored_value_of_univariate_correlations_csv": ok_file,
                       "submitted_row_with_the_same_value_and_p": match})
    no_row = [x for x in listed if not x["submitted_row_with_the_same_value_and_p"]]
    check("S1 Table, predictor sheet: 15 features, each the stored value of univariate_correlations.csv",
          len(listed) == 15 and all(x["is_the_stored_value_of_univariate_correlations_csv"] for x in listed))
    beside = {
        "what": ("Not a premise of a ruling. S1 Table, sheet 'Biological Predictors' (described at manuscript line 310 as 'Spearman "
                 "correlations between 15 biological features and the Procrustes residual'), prints a p for each of 15 features. "
                 "Brief 3's list of tests reported without a row (L2) covered the three texts and S10 Table, not this sheet."),
        "features": listed,
        "how_a_row_is_matched": ("a submitted family row that prints the same |rho| and p; or a family row whose stored value and p "
                                 "are the same numbers; or the sub-test of T47 computed on the same per-type column with the same "
                                 "stored rho and p"),
        "features_with_a_submitted_row": {x["feature"]: x["submitted_row_with_the_same_value_and_p"] for x in listed if x["submitted_row_with_the_same_value_and_p"]},
        "features_with_no_row": [x["feature"] for x in no_row],
        "n_with_no_row": len(no_row),
        "smallest_p_among_them": min(x["p"] for x in no_row) if no_row else None,
        "source": f"{s1t_rel}; {uni_rel}",
    }
    return ev, beside


# ---------------------------------------------------------------------------------------------------------------
# output
# ---------------------------------------------------------------------------------------------------------------
def fmt(v, col):
    if col in draft.COLUMNS:
        return draft.fmt(v, col)
    return "" if v is None else str(v)


def frac_text(r):
    """The exact raw p as a fraction; an exact p over the 720 relabelings of six landmarks is written over 720."""
    f = r.get("_p_exact")
    if f is None:
        return ""
    if 720 % f.denominator == 0:
        return f"{f.numerator * (720 // f.denominator)}/720"
    return f"{f.numerator}/{f.denominator}"


def brief_row(r, k):
    """One family row as RESULTS_brief8_ruling.md needs it."""
    return {"number": r["number"], "description": r["description"], "n": r["n"], "statistic": r["statistic"], "value": r["value"],
            "raw_p": r["raw_p"], "raw_p_bound": r["raw_p_bound"], "raw_p_as_a_fraction": frac_text(r),
            "k_times_raw_p_before_the_cap": (k * float(r["raw_p"])) if r["raw_p"] not in ("", None) else "",
            "corrected_p": r["corrected_p"], "corrected_p_bound": r["corrected_p_bound"],
            "significance_status": r["significance_status"], "headroom": r["headroom"],
            "significance_status_at_313": r["significance_status_at_313"], "membership_ground": r["membership_ground"]}


def main():
    rows, k_draft = draft.assemble()
    n_draft_checks = len(draft.CHECKS)             # the checks the draft's own builders made while building the rows
    check("the imported builder returns the draft: 183 rows, family 151", len(rows) == 183 and k_draft == 151, f"{len(rows)}, {k_draft}")
    # ---- the builder returns the committed draft table cell for cell
    with open(ROOT / DRAFT_FILES[1], newline="", encoding="utf-8") as fh:
        committed = list(csv.DictReader(fh))
    mism = [(r["number"], c) for r, cr in zip(rows, committed) for c in draft.COLUMNS if draft.fmt(r[c], c) != cr[c]]
    check("the imported builder reproduces the committed draft CSV cell for cell",
          len(committed) == len(rows) and list(committed[0].keys()) == draft.COLUMNS and not mism,
          f"{len(rows) * len(draft.COLUMNS)} cells, {len(mism)} differ {mism[:5]}")
    by = {r["number"]: r for r in rows}

    rv20 = apply_rv20(by)
    ruled = add_ruled_rows(rows, by)
    k = recompute(rows)

    # ---- stop point 3 of the ruling pass: the family after the rulings
    counts = {"rows": len(rows), **{c: sum(1 for r in rows if r["class"] == c) for c in ("family", "pass rate", "descriptive")}}
    family_as_expected = check("the family after the rulings is 158", k == K_EXPECTED, f"{k}")
    check("190 entries: 158 family, 15 pass rate, 17 descriptive", counts == ROWS_EXPECTED, str(counts))
    check("numbers are T01 to T195 as the draft has them, with T189 to T195 added",
          [r["number"] for r in rows][:183] == [c["number"] for c in committed] and [r["number"] for r in rows][183:] == [f"T{i}" for i in range(189, 196)])

    # ---- the four columns
    genestd_ids = {id(r) for r in draft.EXTRA["genestd_rows"]}
    adjusted_ids = {id(r) for r in draft.EXTRA["adjusted_rows"]}
    for r in rows:
        r["membership_ground"] = ground(r, genestd_ids, adjusted_ids)
        r["significance_status"] = status_at(r, k)
        r["headroom"] = headroom(r)
        r["significance_status_at_313"] = status_at(r, K_WIDEST)
    fam = [r for r in rows if r["class"] == "family"]
    codes = {}
    for r in rows:
        code = r["membership_ground"].split(":")[0].split(" (")[0]
        codes[code] = codes.get(code, 0) + 1
    check("every family row has an F2 ground and every other row F3, F4 or R0",
          all(r["membership_ground"].startswith("F2 ") for r in fam)
          and all(r["membership_ground"].startswith(("F3", "F4", "R0")) for r in rows if r["class"] != "family"), str(codes))
    check("55 rows on ground F2 b", sum(1 for r in fam if r["membership_ground"].startswith("F2 b")) == 55)
    check("headroom equals the draft's largest-family column wherever that column is filled",
          all(r["headroom"] == r["largest_family_with_corrected_p_below_0.05"] for r in fam if r["largest_family_with_corrected_p_below_0.05"] != ""))
    check("a row is 'significant after correction' exactly when its headroom is at least the family size",
          all((r["significance_status"].startswith("significant after correction")) == (r["headroom"] != "" and r["headroom"] >= k)
              for r in fam if r["raw_p"] not in ("", None)))

    # ---- the lists of RESULTS_brief8_ruling.md
    summary = draft.summarize(rows, k)
    rules = draft.reading_rules(rows, k)
    texts = draft.text_changes(rows, k)
    sig = [r for r in fam if r["significance_status"].startswith("significant after correction")]
    before_only = [r for r in fam if r["significance_status"] == "significant before correction only"]
    notsig = [r for r in fam if r["significance_status"] == "not significant"]
    other = [r for r in fam if r not in sig and r not in before_only and r not in notsig]
    check("every family row is significant after correction, before correction only, not significant, or has no p",
          [r["number"] for r in other] == ["T11"], str([r["number"] for r in other]))
    differs = [r for r in fam if r["significance_status"] != r["significance_status_at_313"]]
    check("status differs between the ruled family and 313 for T95 and the k = 1 cell before rotation under A, and for no other row",
          [r["number"] for r in differs] == ["T95", "T189"], str([r["number"] for r in differs]))
    floor10k = [r for r in fam if r["raw_p_bound"] == "<=" and r.get("_p_exact") == Fraction(1, 10001)]
    item2 = {
        "T12": brief_row(by["T12"], k), "T16": brief_row(by["T16"], k), "T17": brief_row(by["T17"], k), "T90": brief_row(by["T90"], k),
        "T23": brief_row(by["T23"], k), "T70": brief_row(by["T70"], k), "K_20_row": brief_row(by["T195"], k), "T95": brief_row(by["T95"], k),
        "RV14_k1_rows": [brief_row(by[f"T{i}"], k) for i in range(189, 195)],
        "gene_standardized_rows": [brief_row(r, k) for r in draft.EXTRA["genestd_rows"]],
        "adjusted_rows": [brief_row(r, k) for r in draft.EXTRA["adjusted_rows"]],
        "RV16_rows": [brief_row(r, k) for r in fam if r["source_file"] == draft.RV16],
        "a_row_at_the_10000_permutation_floor": {
            "raw_p": "1/10001", "corrected_p_bound": float(Fraction(k, 10001)), "corrected_p_as_a_fraction": f"{k}/10001",
            "rows_at_this_floor": [r["number"] for r in floor10k], "n_rows": len(floor10k), "headroom": 500,
            "at_313": float(Fraction(K_WIDEST, 10001))},
    }
    t6 = t60_t61(by)
    ev, beside = evidence(rows, by)

    # ---- the sizes that follow from what the record shows beside the ruled 158 (facts for item 8; no row is added)
    printed_no_row = {
        "S1 Text line 100, filtered pool against the expression-matched null (a test with no row)": 1,
        "S1 Text line 100, the tests of T93 and T94 again at 100,000 draws": 2,
        "S4 Table, CellHint Level 3 (identical to Level 2, T98)": 1,
        "S10 Table, Ward K = 5, 8 and 10 (cells of the sweep row T108)": 3,
        "S10 Table, the K = 1 anchor at 100,000 permutations (the test of T01)": 1,
        "S1 Table, predictor sheet: features with no row": beside["n_with_no_row"],
    }

    def what_if(extra):
        kk = k + extra
        return {"family": kk, "T95_corrected_p": kk * float(by["T95"]["raw_p"]), "T95_below_0.05": status_at(by["T95"], kk).startswith("significant after"),
                "T189_corrected_p": kk * float(by["T189"]["raw_p"]), "T189_below_0.05": status_at(by["T189"], kk).startswith("significant after"),
                "floor_rows_corrected_p_bound": kk / 10001}
    sizes = {"ruled": what_if(0),
             "with the one test of S1 Text line 100 that has no row": what_if(1),
             "with the four printed p-values that ruling 7 covers (S1 Text line 100: 3; S4 Table: 1)": what_if(4),
             "with those four and the four cells S10 Table prints": what_if(8),
             f"with the {beside['n_with_no_row']} features of S1 Table's predictor sheet that have no row": what_if(beside["n_with_no_row"]),
             "with all of the above": what_if(8 + beside["n_with_no_row"])}

    bad = [c for c in draft.CHECKS if not c["ok"]]
    sha_after = {rel: sha(rel) for rel in DRAFT_FILES}
    check("the three draft files of brief 8 are unchanged by this run", sha_after == DRAFT_SHA_BEFORE)
    bad = [c for c in draft.CHECKS if not c["ok"]]

    # ---- write
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(COLUMNS)
        for r in rows:
            w.writerow([fmt(r[c], c) for c in COLUMNS])

    def clean(r):
        d = {c: r[c] for c in COLUMNS}
        if r.get("_p_exact") is not None:
            d["raw_p_as_a_fraction"] = frac_text(r)
        return d
    doc = {
        "what": ("The test inventory of the revised paper after the adviser's ruling on the nine borderline items (brief 8, ruling "
                 "pass, step 2). Not the S13 file: a table for the adviser. The draft of brief 8 stays as it is."),
        "script": REV + "s13_inventory_ruled.py",
        "plan": ("analysis/redteam/revision/PLAN.md: 'Brief 8: the test inventory of the revised paper' (commit 06853f5); 'Brief 8, "
                 "amendment 1' and 'Brief 8, amendment 2' (commit ef58ca8)"),
        "date": datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z"),
        "environment": {"python": sys.version.split()[0], "numpy": np.__version__, "scipy": scipy.__version__},
        "family_size": k,
        "family_size_expected_by_amendment_1": K_EXPECTED,
        "family_size_in_the_draft": k_draft,
        "family_size_widest_reading": K_WIDEST,
        "stop_point_3_family_is_not_158": not family_as_expected,
        "corrected_p": "min(1, family size x raw p); a raw p at a permutation floor is a bound (raw_p_bound '<=')",
        "columns": COLUMNS,
        "columns_added": {
            "membership_ground": "which of F2 a, b or c puts a family row in the family; F3, F4 or R0 for a row outside it; the basis follows the colon",
            "significance_status": ("at the ruled family size: significant after correction; significant before correction only; not significant. "
                                    "'(a bound)' where the raw p is a permutation floor"),
            "headroom": "the largest family at which the corrected p stays below 0.05 (0 when the raw p is not below 0.05)",
            "significance_status_at_313": "the same status at a family of 313, the widest reading of the nine items",
            "note": "the draft's own column 'status' (new, corrected, unchanged) keeps its name and meaning",
        },
        "rows": [clean(r) for r in rows],
        "counts": {**counts, "by_status_column": summary["counts_by_status"], "family_by_block": summary["family_by_block"],
                   "by_ground": codes,
                   "family_by_significance_status": {"significant after correction": len(sig), "of which at a bound": sum(1 for r in sig if r["raw_p_bound"]),
                                                     "significant before correction only": len(before_only), "not significant": len(notsig),
                                                     "no p (T11)": len(other)}},
        "applied": {"ruling_1_and_2": ruled, "RV20": rv20,
                    "rulings_3_to_9": "no row is added and no row changes: an item ruled outside keeps whatever row the draft gives it"},
        "item_2_values_the_text_prints": item2,
        "item_3_corrected_p_below_0.05": [r["number"] for r in sig],
        "item_3_significant_before_correction_only": [r["number"] for r in before_only],
        "item_3_detail": {"corrected_p_below_0.05": [brief_row(r, k) for r in sig],
                          "significant_before_correction_only": [brief_row(r, k) for r in before_only]},
        "item_4_reading_rules": rules,
        "item_5_status_differs_between_the_ruled_family_and_313": [
            {**brief_row(r, k), "corrected_p_at_313": min(1.0, K_WIDEST * float(r["raw_p"]))} for r in differs],
        "item_6_RV20": rv20,
        "item_7_T60_T61": t6,
        "item_8_premises": ev,
        "item_8_beside_the_rulings": beside,
        "item_8_printed_p_values_without_a_row": printed_no_row,
        "item_8_family_sizes_if_they_joined": sizes,
        "corrected_p_printed_in_the_submitted_texts": texts,
        "summary_as_the_draft_script_computes_it": summary,
        "draft_files_sha256": {"before": DRAFT_SHA_BEFORE, "after": sha_after},
        "checks": draft.CHECKS,
        "checks_of_the_draft_builder": n_draft_checks,
        "checks_failed": len(bad),
        "files_read_sha256": draft.FILES_READ,
    }
    OUT_JSON.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"rows {len(rows)} | family size {k} (expected {K_EXPECTED}; draft {k_draft}) | by class {counts}")
    print(f"corrected p below 0.05: {len(sig)} rows | significant before correction only: {len(before_only)} | not significant: {len(notsig)}")
    print(f"status differs between {k} and {K_WIDEST}: {[r['number'] for r in differs]}")
    print(f"RV20 applied: {rv20.get('applied')} | grounds {codes}")
    print(f"premises not borne out by the record: {[(e['ruling'], e['premise'][:60]) for e in ev if e['borne_out_by_the_record'] is False]}")
    print(f"checks {len(draft.CHECKS)} ({n_draft_checks} of the draft builder), failed {len(bad)}")
    if not family_as_expected:
        print(f"STOP POINT 3: the family after the rulings is {k}, not {K_EXPECTED}")
        return 4
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
