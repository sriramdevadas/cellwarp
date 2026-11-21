#!/usr/bin/env python
"""s13_inventory_final.py: brief 8, census pass, step 3. The final test inventory.

Paper PONE-D-26-42571, revision. Rules: analysis/redteam/revision/PLAN.md, "Brief 8: the test inventory of the revised
paper" (commit 06853f5), amendments 1 and 2 (commit ef58ca8) and "Brief 8, amendment 3 (2026-11-21): rulings on item 8
of the ruling pass, and the census" (commit 0820a45, committed alone before any script of this pass existed).

What this script does
---------------------
It imports the row builder of s13_inventory_ruled.py (which imports that of s13_inventory_draft.py; both stay as they
are), checks that it returns the committed ruled table cell for cell, and applies, in this order:

  1. Rulings A to G of amendment 3. New rows are numbered on from T195: the row of ruling A (T196), the eleven rows of
     ruling E in the order of the sheet (T197 to T207), the six rows of ruling F in the order V2, G1, C1, G5, A4, G4
     (T208 to T213).
  2. The outcomes of the census (census_printed_tests.json): notes for P1; a pass-rate row for a sweep or grid that
     has none (P2); a descriptive row for a magnitude (P3); a family row for a test with no row (P4). New rows are
     numbered on in the order of the census file. A borderline item (P5) is not applied.
  3. The p of the adjusted rows at n - 5 degrees of freedom (T131 to T134 and the nine adjusted rows of RV7).
  4. The values of RV21 in T80 and T81 (rv21_nested_labels_ratio.json), if its gate passed.
  5. Every corrected p, status and headroom at the final family, with the columns of the ruled table. In place of
     significance_status_at_313 the status under the widest reading, with that number in the column name.
  T60 and T61 are given with the sign they have against the residual itself; T60's note keeps the coincidence with a
  sub-test of T47.

It runs no analysis: it reads stored results. It writes s13_inventory_final.csv and s13_inventory_final.json beside
itself and nothing else.

Run:  .venv/bin/python -I -B analysis/redteam/revision/s13_inventory_final.py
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
OUT_CSV = HERE / "s13_inventory_final.csv"
OUT_JSON = HERE / "s13_inventory_final.json"
EARLIER = [REV + f for f in ("s13_inventory_draft.py", "s13_inventory_draft.csv", "s13_inventory_draft.json",
                             "s13_inventory_ruled.py", "s13_inventory_ruled.csv", "s13_inventory_ruled.json")]
CENSUS = REV + "census_printed_tests.json"
RV21 = REV + "rv21_nested_labels_ratio.json"
BS = "analysis/conserved_contribution/breadth_sensitivity_results.json"
UNI = "analysis/biological_predictors/univariate_correlations.csv"
GUARD = 400
K_RULED = 158
K_BEFORE_CENSUS = 170       # amendment 3: "Expected family before the census adds anything: 158 + 1 + 11 = 170"


def sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


SHA_BEFORE = {rel: sha(rel) for rel in EARLIER}

_spec = importlib.util.spec_from_file_location("s13_inventory_ruled", HERE / "s13_inventory_ruled.py")
ruled = importlib.util.module_from_spec(_spec)
sys.modules["s13_inventory_ruled"] = ruled
_spec.loader.exec_module(ruled)          # loads the draft script as well; neither writes anything when imported
draft = ruled.draft
check, jget = draft.check, draft.jget
BLOCK = "amd3"                             # the block label of every row added under amendment 3


def new_row(number, cls, ground, **kw):
    r = ruled.blank(number=number, block=BLOCK, status="new", **kw)
    r["class"] = cls
    r["_ground"] = ground
    return r


# ---------------------------------------------------------------------------------------------------------------
# the ruled table, rebuilt through the ruled script's own functions in the order of its main()
# ---------------------------------------------------------------------------------------------------------------
def build_ruled():
    rows, k_draft = draft.assemble()
    by = {r["number"]: r for r in rows}
    ruled.apply_rv20(by)
    ruled.add_ruled_rows(rows, by)
    k = ruled.recompute(rows)
    g_ids = {id(r) for r in draft.EXTRA["genestd_rows"]}
    a_ids = {id(r) for r in draft.EXTRA["adjusted_rows"]}
    for r in rows:
        r["membership_ground"] = ruled.ground(r, g_ids, a_ids)
        r["significance_status"] = ruled.status_at(r, k)
        r["headroom"] = ruled.headroom(r)
        r["significance_status_at_313"] = ruled.status_at(r, ruled.K_WIDEST)
    with open(ROOT / EARLIER[4], newline="", encoding="utf-8") as fh:
        committed = list(csv.DictReader(fh))
    mism = [(r["number"], c) for r, cr in zip(rows, committed) for c in ruled.COLUMNS if ruled.fmt(r[c], c) != cr[c]]
    check("the imported builder reproduces the committed ruled CSV cell for cell",
          len(rows) == len(committed) == 190 and k == K_RULED and list(committed[0].keys()) == ruled.COLUMNS and not mism,
          f"{len(rows) * len(ruled.COLUMNS)} cells, {len(mism)} differ {mism[:5]}")
    return rows, by, k, (g_ids, a_ids), committed


# ---------------------------------------------------------------------------------------------------------------
# step 1: rulings A to G
# ---------------------------------------------------------------------------------------------------------------
def ruling_A(n):
    b = jget(BS, ["enrichment", "strictest"])
    em = b["expression_matched"]
    check("ruling A: the stored p is (exceedances + 1) / (draws + 1), at the floor of 100,000 draws",
          em["exceedances"] == 0 and b["n_draws"] == 100000 and abs(em["p_empirical"] - 1 / 100001) < 1e-18, str(em["p_empirical"]))
    s1 = ruled.lines_of(ruled.TEXTS["S1 Text"])[99]
    printed = re.search(r"while the unfiltered joint test and both expression-matched tests returned none and so report that run.s floor of 1\.0 × 10⁻⁵", s1)
    check("ruling A: S1 Text line 100 reports the floor of that run for both expression-matched tests", bool(printed))
    r = new_row(
        f"T{n}", "family",
        "F2 a (ruling A; P4): the submitted S1 Text prints its p (line 100: the floor of the 100,000-draw run)",
        category="Gene-level conservation",
        description=("Transcription-factor conservation in the filtered gene pool (genes detected in all 35 types in both species), "
                     "expression-matched null (100,000 draws)"),
        label="", test_type="Matched-null draws", n=b["n_tfs"],
        statistic="median conservation percentile of the filtered transcription-factor set", value=b["obs_median_C_percentile"],
        raw_p=em["p_empirical"], raw_p_bound="<=",
        raw_p_how=(f"stored empirical p of {b['n_draws']:,} matched draws ({em['exceedances']} draws at or above the observed value; "
                   f"(count + 1)/(draws + 1)): at the floor, a bound"),
        source_file=BS, source_field="enrichment.strictest.expression_matched.p_empirical",
        note=(f"Printed in the submitted texts as: 'both expression-matched tests returned none and so report that run's floor of "
              f"1.0 × 10⁻⁵' (S1 Text line 100), with the medians 0.921 against 0.505. Stored null median {em['null_median']:.4f}; "
              f"{b['n_tfs']} of the 73 regulators are in the filtered pool of {b['n_genes']:,} genes. Joins by ruling A of amendment 3 "
              f"(P4). T95 is the same pool against the joint null. One of the 81 stored p-values of brief 8's Borderline item 6."))
    r["_p_exact"] = Fraction(1, b["n_draws"] + 1)
    return r


def ruling_E(n, features, by):
    uni = {x["feature"]: x for x in draft.cload(UNI)}
    t40 = by["T40"]
    out = []
    for f in features:
        u = uni[f]
        rho, p, nn = float(u["spearman_rho"]), float(u["p_value"]), int(u["n"])
        check(f"ruling E, {f}: the stored p is the p spearmanr gives for the stored rho and n", abs(p - draft.corr_p_rho_n(rho, nn)) < 1e-9 * max(p, 1e-300))
        r = new_row(
            f"T{n}", "family",
            f"F2 a (ruling E; P4): the submitted S1 Table prints its p (sheet 'Biological Predictors', feature '{f}')",
            category=t40["category"],
            description=f"Per-type feature against the Procrustes residual: {f} (S1 Table, sheet 'Biological Predictors')",
            label="", test_type=t40["test_type"], n=nn, statistic=t40["statistic"], value=rho, raw_p=p,
            raw_p_how="stored p (scipy.stats.spearmanr, two-sided)", source_file=UNI, source_field=f"row[feature={f}].p_value",
            note=(f"Printed in the submitted S1 Table as rho = {rho:+.4f}, p = {p:.4f}, n = {nn}. The per-type column is '{u['column']}'; "
                  f"the script and result file are those of T40 (analysis/biological_predictors/biological_predictors.py). Joins by "
                  f"ruling E of amendment 3 (P4)."))
        out.append(r)
        n += 1
    return out


def ruling_F(n):
    """V2, G1, C1, G5, A4, G4: one row each outside the family. F4 where no p is stored; F3 where the stored p-values
    are the cells of a grid; R0 otherwise."""
    out = []

    def lk(i):
        return draft.l2row(i)

    def row(number, test, cls, ground, description, statistic, value, source, field, note, **kw):
        r = new_row(number, cls, ground, category="Post-submission test cited by the corrections file", description=description,
                    label="post hoc", statistic=statistic, value=value, source_file=source, source_field=field, note=note, **kw)
        r["_ruling_F"] = test
        out.append(r)

    spec = [("V2", ["V2"]), ("G1", ["G1"]), ("C1", ["C1a", "C1b"]), ("G5", ["G5"]), ("A4", ["A4"]), ("G4", ["G4"])]
    for test, ids in spec:
        ls = [lk(i) for i in ids]
        n_p = sum(int(x["n_p_values_in_test"]) for x in ls)
        cited = sorted({c for x in ls for c in x["corrections_rows"].split(";") if c}, key=int)
        for x in ls:
            check(f"ruling F, {test}: its result file exists", (ROOT / x["json"].split(";")[0].strip()).exists(), x["json"])
        check(f"ruling F, {test}: cited by the corrections file for a verdict (rows 1 to 27 or 29)",
              any(int(c) <= 27 or int(c) == 29 for c in cited), str(cited))
        value = "; ".join(x["value"] for x in ls) if len(ls) == 1 else "; ".join(f"{x['id']}: {x['value']}" for x in ls)
        stat = ls[0]["statistic"] if len(ls) == 1 else "; ".join(f"{x['id']}: {x['statistic']}" for x in ls)
        desc_ = {"V2": "Arm perturbation (V2): how different each replacement arm is from the arm it replaced, against a sham-replacement ceiling",
                 "G1": "Benchmark transfer (G1): do the plant-and-recover metric profiles transfer from Tabula Sapiens to two other datasets",
                 "C1": "Displacement confirmation (C1; one run read under the rules C1a and C1b)",
                 "G5": "Type-count comparability (G5): the floored statistic on random type subsets of the basal-ganglia human-macaque pair",
                 "A4": "Faithfulness gate (A4): the basal-ganglia human-macaque obs/null recomputed from the deposit's file",
                 "G4": "Phylogenetic validity (G4): the floored configuration statistic against divergence time across primate pairs"}[test]
        base = f"Cited by the corrections file for a verdict ({'row' if len(cited) == 1 else 'rows'} {', '.join(cited)}). "
        if test == "G4":
            g4 = draft.jload(ls[0]["json"])
            ps = [p["p_value"] for series in ("jorstad", "hmba") for blk in g4[series].values()
                  if isinstance(blk, dict) and "pairs" in blk for p in blk["pairs"]]
            check("ruling F, G4: 52 stored p-values, one per pair fit (10 pairs x 4 series and 3 pairs x 4 series)", len(ps) == 52 == n_p)
            row(f"T{n}", test, "pass rate",
                "F3 (ruling F): cited by the corrections file for a verdict; its stored p-values are the cells of a grid (pair by series)",
                desc_ + ": the configuration test of each pair fit (10 Jorstad pairs and 3 basal-ganglia pairs, each in 4 series: two "
                        "type sets by two transforms)",
                "cells with p < 0.05", "", ls[0]["json"], "jorstad.<series>.pairs[*].p_value; hmba.<series>.pairs[*].p_value",
                base + f"Largest p {max(ps):.4g} (every one is the floor 1/10,001). The rule's own statistic, the rank correlation of the "
                       f"floored excess with divergence time across the ten Jorstad pairs ({ls[0]['value'].split(';')[0]}), has no "
                       f"stored p. p-values uncorrected.",
                test_type=f"Label permutation ({len(ps)} cells)", cells=len(ps), cells_passing=sum(1 for p in ps if p < draft.ALPHA))
        elif n_p == 0:
            row(f"T{n}", test, "descriptive", "F4 (ruling F): cited by the corrections file for a verdict; no p is stored",
                desc_, stat, value, "; ".join(x["json"] for x in ls), "; ".join(x["value_source"] for x in ls),
                base + "Stores no p-value.", test_type="Descriptive (no null)")
        else:
            own = {"A4": "its stored p-values (two of its own, in two normalizations, and the deposit's, read for comparison)",
                   "G1": "its two stored p-values (the calibration targets of the two datasets)"}[test]
            row(f"T{n}", test, "descriptive",
                f"R0 (ruling F): cited by the corrections file for a verdict; {own} are printed nowhere and no rule names them",
                desc_, stat, value, ls[0]["json"], ls[0]["value_source"],
                base + f"Stores {n_p} p-values, all in the result file only: {ls[0]['all_p_values']}.",
                test_type="Descriptive (the stored p-values are not those of its rule)")
        n += 1
    return out


# ---------------------------------------------------------------------------------------------------------------
# step 2: the rows that the census adds (P2, P3, P4), by the key of the census file. Each builder reads its values.
# ---------------------------------------------------------------------------------------------------------------
CENSUS_ROWS = {}        # key -> builder(number) -> row
SIM = "analysis/simulation_study/simulation_results.json"
PCAK = "output/phase2/diagnostics/pca_sensitivity/pca_sensitivity_results.json"


def _row_sim_power(number):
    d = draft.jload(SIM)
    par, pc = d["parameters"], d["power_curve"]
    cell = [e for e in pc if e["signal_strength"] == 3.0]
    check("simulation: three stored cells at signal 3.0 (15, 25 and 35 types), each over 100 replicates",
          [e["n_types"] for e in cell] == [15, 25, 35] and par["n_replicates"] == 100 and len(pc) == 30)
    reps = par["n_replicates"] * len(cell)
    passing = sum(e["detection_rate"] * par["n_replicates"] for e in cell)
    check("simulation: the detection rate times the replicates is a whole number", abs(passing - round(passing)) < 1e-9)
    at_null = [e["detection_rate"] for e in pc if e["signal_strength"] == 0]
    return new_row(
        number, "pass rate",
        "F3 (census, P2): a pass rate over simulated replicates of one test; S2 Table prints it and S1 Fig draws the curve",
        category="Simulation",
        description=("Simulation study, detection of the planted configuration: replicates in which the permutation test rejects at "
                     "0.05, at signal strength 3.0 with 15, 25 and 35 types"),
        label="", test_type=f"Label permutation ({reps} simulated replicates; {par['n_permutations']:,} permutations each)",
        statistic="replicates with p < 0.05", cells=reps, cells_passing=int(round(passing)), source_file=SIM,
        source_field="power_curve[signal_strength=3.0, n_types=15|25|35].detection_rate x parameters.n_replicates",
        note=(f"Printed in S2 Table as 'detection_power (35 types, signal=3.0): 100%', stated at manuscript lines 39, 172 and 295 ('100% "
              f"at the calibrated signal across n = 15, 25, 35') and drawn in S1 Fig C. Three of the {len(pc)} settings of the stored power "
              f"curve (10 signal strengths x 15, 25 and 35 types), each a detection rate over {par['n_replicates']} replicates; the "
              f"calibrated signal is 3.68 and the grid has 3.0 and 5.0. At signal 0 the rate is "
              f"{', '.join(f'{x:.2f}' for x in at_null)}. The descriptive rows T63 to T65 are the other quantities of the same study. "
              f"p-values uncorrected."))


def _row_pca_sweep(number):
    d = draft.jload(PCAK)
    ks = ["10", "20", "33", "50"]
    check("PCA sweep: four stored cutoffs, baseline 33", all(k in d for k in ks) and d["baseline_k"] == 33)
    ps = [d[k]["p_value"] for k in ks]
    check("PCA sweep: every stored p is the floor of 10,000 permutations", all(draft.is_floor(p, 10000) for p in ps), str(ps))
    return new_row(
        number, "pass rate",
        "F3 (census, P2): a sweep over the number of retained components of one test; the submitted S2 Fig legend calls it significant across the range",
        category="Global coherence",
        description=("Layer 1 on the primary pair across the number of retained joint-PCA components (10, 20, 33, 50), each against its "
                     "label-permutation null"),
        label="", test_type=f"Label permutation ({len(ks)} cells; 10,000 permutations each)", statistic="cells with p < 0.05",
        cells=len(ks), cells_passing=sum(1 for p in ps if p < draft.ALPHA), source_file=PCAK, source_field="<10|20|33|50>.p_value",
        note=(f"Stated without a number at manuscript line 298 (S2 Fig B: 'The coherence signal is significant across the full range "
              f"tested'). Stored p {max(ps):.4g} at every cutoff, the floor of 10,000 permutations (1/10,001). The cell at "
              f"33 components is the primary's own (the test of T01 at 10,000 permutations). The ranking correlations with the 33-component "
              f"ranking that the same file stores ({', '.join(format(d[k]['spearman_rho_vs_baseline'], '.3f') for k in ks if k != '33')}) "
              f"are printed as magnitudes. p-values uncorrected."))


DS = "analysis/conserved_contribution/donor_stability/donor_stability_results.json"


def _row_tf_halves(number):
    d = jget(DS, ["donor_split_cap10000"])
    halves = 2 * d["n_split"]
    passing = d["frac_halves_BOTH"] * halves
    check("donor splits: 100 splits, 200 halves, and the share recovered times 200 is a whole number",
          d["n_split"] == 100 and abs(passing - round(passing)) < 1e-9, f"{d['n_split']}, {passing}")
    src = ruled.lines_of("analysis/conserved_contribution/donor_stability/run_donor_stability.py")
    crit = [ln.strip() for ln in src if ln.strip().startswith("frac_halves_BOTH=")]
    check("donor splits: a half counts as recovered when the median percentile is above 0.75 and the overlap test has p < 0.05",
          crit[:1] == ["frac_halves_BOTH=float(((hr.median_tf_pct > 0.75) & (hr.tf_p < 0.05)).mean()),"], str(crit))
    return new_row(
        number, "pass rate",
        "F3 (census, P2): a pass rate over per-split repeats of one test; Fig 5D and S1 Text line 98 print it",
        category="Gene-level conservation",
        description=("Master-regulator enrichment across donor splits: halves (two per split, 100 splits) in which the regulators' "
                     "median conservation percentile is above 0.75 and their overlap test against matched draws has p < 0.05"),
        label="", test_type=f"Matched-null draws ({halves} halves)", statistic="halves recovered", cells=halves,
        cells_passing=int(round(passing)), source_file=DS, source_field="donor_split_cap10000.frac_halves_BOTH x 2 x n_split",
        note=(f"Printed as 'master TFs recovered in 200/200 halves' (Fig 5D, title) and 'the master-TF enrichment recovers in all 200 "
              f"halves' (S1 Text line 98). The file stores shares over the halves, not each half's p: overlap test below 0.05 in "
              f"{d['frac_halves_tf_enrich_sig']:.2f} of the halves; the CellMarker overlap test below 0.05 in "
              f"{d['frac_halves_cm_enrich_sig']:.2f} (not printed). p-values uncorrected."))


DER = "analysis/selection_null/outputs/selection_null_summary_derangement.json"
BLOCK2 = "analysis/conserved_contribution/block2_w3_tfcensus.py"


def _row_derangement(number):
    d = draft.jload(DER)
    cnt, nd = d["real_position"]["n_draws_at_or_below_real"], d["n_draws"]
    check("derangement null: 1,000 draws, none at or below the real value, and no field of the summary stores a p",
          nd == 1000 and cnt == 0 and not any("p_value" in k or k == "p" for k in d["real_position"]), str(d["real_position"]))
    s1 = ruled.lines_of(ruled.TEXTS["S1 Text"])[73]
    check("derangement null: S1 Text line 74 prints the count", "0 of 1,000 draws at or below the real value" in s1)
    r = new_row(
        number, "family",
        "F2 a (census, P4): the submitted S1 Text says the real value sits far below this null and prints the count (line 74); manuscript line 188 says the null 'confirms'",
        category="Gene-level conservation",
        description=("Selection control: obs/null of the configuration on the conserved quartile of genes against the "
                     "correspondence-derangement null (per draw the 35 mouse centroid rows are deranged, C recomputed, the top quartile "
                     "re-selected and the pipeline re-run; 1,000 draws)"),
        label="", test_type="Derangement null (1,000 draws)", n=d["substrate"]["types"], statistic="obs/null of the conserved set",
        value=d["real"]["conserved_obs_null"], raw_p=(cnt + 1) / (nd + 1), raw_p_bound="<=",
        raw_p_how=(f"from the stored count: {cnt} of {nd:,} draws at or below the real value, by the paper's convention (count + 1)/(draws + 1), "
                   f"at the floor of {nd:,} draws: a bound. The result file stores the count and an empirical percentile of "
                   f"{d['real_position']['empirical_percentile']}, not this p"),
        source_file=DER, source_field="real_position.n_draws_at_or_below_real; n_draws",
        note=(f"Printed in the submitted S1 Text (line 74) as 'derangement 0.991 ± 0.021, 1st percentile 0.927, z = −29.5, 0 of 1,000 draws "
              f"at or below the real value'. Stored: null mean {d['sigma_null']['mean']:.4f}, sd {d['sigma_null']['sd']:.4f}, z "
              f"{d['real_position']['z']:.2f}. Pre-specified with acceptance thresholds (real value below the 1st percentile of the null). "
              f"Joins by the census (P4). With 1,000 draws the floor is 1/1,001, so its corrected p cannot be shown below 0.05 at any "
              f"family above 50. The label-shuffle cross-check and the full gene space against the same null are borderline items B3 and B4."))
    r["_p_exact"] = Fraction(cnt + 1, nd + 1)
    return r


def _row_no_stored_result(number, key, description, statistic, value, n, printed):
    out = [x for x in (ROOT / "analysis/conserved_contribution").rglob("block2_w3_results.json")]
    src = ruled.lines_of(BLOCK2)
    check(f"{key}: the script that computes it writes block2_w3_results.json, which is not on disk",
          any('"block2_w3_results.json"' in ln for ln in src) and not out, str(out))
    return new_row(
        number, "family",
        f"F2 a (census, P4): the submitted texts state the outcome of this comparison without a number ({printed})",
        category="Gene-level conservation", description=description, label="", test_type="Matched-null draws", n=n, statistic=statistic,
        value=value, raw_p="",
        raw_p_how=("NO STORED RESULT: analysis/conserved_contribution/block2_w3_tfcensus.py writes block2_w3_results.json, which is neither "
                   "tracked nor on disk, and it reads a third-party census file that is not tracked"),
        source_file=BLOCK2, source_field="(no result file)",
        note=(f"Stated in the submitted texts as: {printed}. No p and no draw count is printed, and none is stored. Joins by the census "
              f"(P4); the row is listed with that fact. It has no corrected p and no status until the result exists."))


CENSUS_ROWS["P4: conserved set against the derangement null"] = _row_derangement
CENSUS_ROWS["P4: transcription-factor census against the expression-matched null"] = lambda number: _row_no_stored_result(
    number, "TF census, expression-matched",
    "Full human transcription-factor census (1,217 genes in the ortholog space) against the expression-matched null: median conservation percentile",
    "median conservation percentile of the census", "0.53 (as printed; not stored)", "1,217 genes (as printed)",
    "'shows no enrichment against the expression-matched background (median percentile 0.53)' (manuscript lines 105, 190; S1 Text lines 80, 96: 'indistinguishable from the expression-matched null')")
CENSUS_ROWS["P4: transcription-factor census against the joint null"] = lambda number: _row_no_stored_result(
    number, "TF census, joint",
    "Full human transcription-factor census (1,217 genes in the ortholog space) against the expression-and-specificity-matched null: median conservation percentile",
    "median conservation percentile of the census", "0.53 (as printed; not stored)", "1,217 genes (as printed)",
    "'median conservation percentile 0.53, indistinguishable from the expression-matched null and below the jointly matched one' (S1 Text line 96)")
CENSUS_ROWS["P4: non-transcription-factor markers against the joint null"] = lambda number: _row_no_stored_result(
    number, "non-TF markers, joint",
    "Canonical non-transcription-factor markers of the 35 types (CellMarker genes less the census) against the expression-and-specificity-matched null",
    "median conservation percentile of the marker set", "not printed; not stored", "not printed",
    "'canonical non-transcription-factor markers of the same types sit at the jointly matched null' (manuscript lines 105, 190; S1 Text lines 80, 96)")
CENSUS_ROWS["P2: simulation detection power"] = _row_sim_power
CENSUS_ROWS["P2: PCA-component sweep"] = _row_pca_sweep
CENSUS_ROWS["P2: master-regulator recovery across donor-split halves"] = _row_tf_halves


def census_rows(n, keys):
    out = []
    for key in keys:
        check(f"census row '{key}': a builder exists", key in CENSUS_ROWS)
        if key not in CENSUS_ROWS:
            continue
        r = CENSUS_ROWS[key](f"T{n}")
        r["_census_key"] = key
        out.append(r)
        n += 1
    return out


def p1_notes(by, census):
    """One sentence in the row a P1 item belongs to, for every p-value that P1 keeps out."""
    applied = []
    for key, info in census["p_values_kept_out_by_P1_or_P3"].items():
        if not info["rule"].startswith("P1"):
            continue
        lines = [x for x in census["lines"] if x["kept_out_key"] == key]
        places = "; ".join(sorted({f"{Path(x['source_file']).name}, {x['where']}" for x in lines}))[:400]
        for num in [x.strip() for x in info["row"].split(",")]:
            r = by[num]
            r["note"] = (r["note"] + f" Printed with no row of its own ({info['rule']} of amendment 3): {key} ({places}).").strip()
            applied.append({"row": num, "rule": info["rule"], "key": key, "p_values": info["p_values"]})
    return applied


# ---------------------------------------------------------------------------------------------------------------
# steps 3 and 4, and the signs of T60 and T61
# ---------------------------------------------------------------------------------------------------------------
def adjusted_p(rows):
    changed = []
    for r in rows:
        e = r.get("_extra") if isinstance(r.get("_extra"), dict) else {}
        if "p_with_n_minus_5_df" not in e:
            continue
        p5 = e["p_with_n_minus_5_df"]
        check(f"{r['number']}: the n - 5 p is the two-sided t p of the stored adjusted rho",
              abs(p5 - draft.corr_p_rho_n(float(r["value"]), int(r["n"]), df_removed=3)) < 1e-15)
        old = r["raw_p"]
        head, marker, _ = r["note"].partition(" For information: with")
        check(f"{r['number']}: the sentence of the note that gave the n - 5 p for information is found", bool(marker))
        r["raw_p"] = p5
        r["raw_p_how"] = ("two-sided t p of the stored adjusted rho with n - 5 degrees of freedom (amendment 3: a correlation of rank "
                          "residuals after three covariates)")
        r["note"] = head + (f" The p of scipy.stats.spearmanr on the same residuals (n - 2 degrees of freedom), which the ruled "
                            f"table carried, is {old:.4g}.")
        r.pop("_p_exact", None)
        changed.append({"number": r["number"], "adjusted_rho": r["value"], "n": r["n"], "p_n_minus_5": p5, "p_n_minus_2_spearmanr": old})
    return changed


def apply_rv21(by):
    d = draft.jload(RV21)
    gate = bool(d["gate"]["passed"]) and d["checks_failed"] == 0
    check("RV21: gate passed and none of its checks failed", gate)
    out = {"gate_passed": gate, "rows": {}}
    if not gate:
        return out
    for tid in ("T80", "T81"):
        r, t = by[tid], d["runs"][tid]
        check(f"{tid}: the ruled row carries the ratio to the null mean", abs(float(r["value"]) - t["obs_over_null_mean"]) < 1e-12 and "null mean" in r["statistic"])
        check(f"{tid}: RV21's p is the p of the row", t["p_value"] == r["raw_p"])
        head, marker, _ = r["note"].partition(" The stored ratio divides by the mean of the null")
        check(f"{tid}: the sentence of the note on the null mean is found", bool(marker))
        out["rows"][tid] = {"value_in_the_ruled_table": r["value"], "obs_over_null_mean": t["obs_over_null_mean"], "obs_over_null_median": t["obs_over_null_median"],
                            "observed_distance": t["observed_distance"], "null_mean": t["null_mean"], "null_median": t["null_median"],
                            "p_value": t["p_value"], "p_value_as_a_fraction": t["p_value_as_a_fraction"], "gate": t["gate"]}
        r.update(value=t["obs_over_null_median"], statistic="obs/null",
                 source_file=RV21, source_field=f"runs.{tid}.obs_over_null_median (p: runs.{tid}.p_value, as stored by the submitted run)",
                 note=head + (f" RV21 (amendment 3): the submitted script divides the observed distance ({t['observed_distance']:.4f}) by the "
                              f"mean of its null ({t['null_mean']:.4f}), which gives the printed {t['obs_over_null_mean']:.3f}; against the "
                              f"null median ({t['null_median']:.4f}), as the paper defines obs/null, the ratio is "
                              f"{t['obs_over_null_median']:.4f}. The row takes the ratio to the median. The p stands."))
    return out


def signs_t60_t61(by):
    out = {}
    for tid in ("T60", "T61"):
        r = by[tid]
        old = float(r["value"])
        r["value"] = -old
        r["note"] = (r["note"] + f" The value is given against the residual itself (amendment 3): {-old:+.3f}. The submitted table prints "
                     f"{old:+.3f}, the correlation with rank position, which runs from 1 for the largest residual to 35 for the "
                     f"smallest. The p is the same.").strip()
        out[tid] = {"submitted_sign": old, "value": -old, "raw_p": r["raw_p"]}
    t47 = {x["column"]: x for x in draft.cload("output/phase2/diagnostics/expression_level_vs_rigidity/correlations.csv")}
    m = t47["m_mean_expr"]
    check("T60 has the rho and p of T47's sub-test on mouse mean expression", abs(float(m["rho"]) - by["T60"]["value"]) < 1e-15 and abs(float(m["pval"]) - by["T60"]["raw_p"]) < 1e-15)
    by["T60"]["note"] += (" By coincidence the rho and the p equal, to the last digit, those of one sub-test of T47 (mouse mean expression "
                          "against the residual); the two per-type vectors differ (their own rank correlation is 0.519), and two rank "
                          "correlations without ties at n = 35 can coincide: both have a sum of squared rank differences of 6,842.")
    return out


# ---------------------------------------------------------------------------------------------------------------
# the widest reading (amendment 3, sensitivity statement)
# ---------------------------------------------------------------------------------------------------------------
def widest(k, census):
    """The final family plus every stored or printed p-value that R0, P1 or P3 keeps out, among the nine items of
    brief 8 and the items of this census. Sweep and grid cells (F3, P2) and quantities with no p (F4) are not counted."""
    kept = census["p_values_kept_out_by_P1_or_P3"]
    of_81 = sum(v["p_values"] for key, v in kept.items() if "(one of the 81)" in key)
    g3 = len(draft.EXTRA["g3_other_p"])
    items = [
        ("R0", "G3: the nine other fits (ruling 3 of amendment 1)", g3),
        ("R0", "Kendall's W over all 17 types (ruling 4 of amendment 1; ruling G)", 1),
        ("R0", "G1: the two calibration targets (ruling F)", 2),
        ("R0", "A4: the two fits of the faithfulness gate (ruling F)", 2),
        ("R0", "Layer 1 on the basal ganglia, pooled and restricted (ruling 5 of amendment 1)", 2),
        ("R0", f"the 81 stored p-values of block B's result files, less the one that joins by ruling A and the {of_81} that the "
               f"census places under P1 or P3 (ruling 7 of amendment 1)", 81 - 1 - of_81),
        ("R0", "the ranking correlations of MCA x HCA and of the mouse lemur comparison (ruling 8 of amendment 1)", 2),
        ("R0", "the two matched-n controls of the macaque section and the two p-values stored beside T11 (ruling 9 of amendment 1)", 4),
    ]
    for key, v in kept.items():
        items.append((v["rule"], f"census: {key}" + (f" (noted in {v['row']})" if v["row"] else ""), v["p_values"]))
    added = sum(x[2] for x in items)
    not_counted = [("F3 (ruling F)", "G4: its 52 stored p-values are the cells of a grid", 52)]
    return {"final_family": k, "added": added, "widest_reading": k + added,
            "items": [{"kept_out_by": a, "what": b, "p_values": c} for a, b, c in items],
            "not_counted": [{"kept_out_by": a, "what": b, "p_values": c} for a, b, c in not_counted],
            "definition": ("the final family plus every stored or printed p-value that R0, P1 or P3 keeps out, among the nine items of "
                           "brief 8 and the items of the census; cells of sweeps and grids (F3, P2) and quantities with no p (F4) are "
                           "not counted")}


# ---------------------------------------------------------------------------------------------------------------
# output helpers
# ---------------------------------------------------------------------------------------------------------------
def brief_row(r, k):
    return {"number": r["number"], "description": r["description"], "n": r["n"], "statistic": r["statistic"], "value": r["value"],
            "raw_p": r["raw_p"], "raw_p_bound": r["raw_p_bound"], "raw_p_as_a_fraction": ruled.frac_text(r),
            "k_times_raw_p_before_the_cap": (k * float(r["raw_p"])) if r["raw_p"] not in ("", None) else "",
            "corrected_p": r["corrected_p"], "corrected_p_bound": r["corrected_p_bound"],
            "significance_status": r["significance_status"], "headroom": r["headroom"], "membership_ground": r["membership_ground"]}


def main():
    rows, by, k_ruled, ids, committed = build_ruled()
    ruled_status = {r["number"]: r["significance_status"] for r in rows}
    ruled_class = {r["number"]: r["class"] for r in rows}
    census = draft.jload(CENSUS)
    check("the census file has no failed check", census["checks_failed"] == 0)

    # ---- step 1: rulings A to G
    keys = census["new_rows_in_the_order_of_this_file"]
    features = [x.split(": ", 1)[1] for x in keys if x.startswith("ruling E: ")]
    check("ruling E: eleven features, in the order of the sheet", len(features) == 11, str(features))
    check("ruling A is an item of the census", "ruling A" in keys)
    new = [ruling_A(196)]
    new += ruling_E(197, features, by)
    new += ruling_F(208)
    check("rulings A, E and F give T196 to T213", [r["number"] for r in new] == [f"T{i}" for i in range(196, 214)])
    # ---- step 2: the census
    census_keys = [x for x in keys if not x.startswith("ruling ")]
    crow = census_rows(214, census_keys)
    new += crow
    rows.extend(new)
    for r in new:
        by[r["number"]] = r
    fam_before_census = sum(1 for r in rows if r["class"] == "family" and r.get("_census_key") is None)
    check("the family before the census adds anything is 170", fam_before_census == K_BEFORE_CENSUS, str(fam_before_census))
    p1 = p1_notes(by, census)
    extra_if_it_joins = {"B1": 1, "B2": 2, "B3": 1, "B4": 1, "B5": 2, "B6": 1}
    borderline = []
    for key, line_ids in census["borderline_items"].items():
        ls = [x for x in census["lines"] if x["id"] in line_ids]
        borderline.append({"key": key, "census_lines": line_ids, "where": sorted({f"{Path(x['source_file']).name}, {x['where']}" for x in ls}),
                           "both_answers": ls[0]["note"], "rows_added_if_it_joins": extra_if_it_joins[key.split(":")[0]]})
    check("six borderline items, B1 to B6", sorted(b["key"].split(":")[0] for b in borderline) == ["B1", "B2", "B3", "B4", "B5", "B6"])
    # ---- steps 3 and 4, and the two signs
    adj = adjusted_p(rows)
    check("thirteen adjusted rows take the n - 5 p (T131 to T134 and nine rows of RV7)", len(adj) == 13, str([a["number"] for a in adj]))
    rv21 = apply_rv21(by)
    signs = signs_t60_t61(by)
    by["T108"]["note"] += (" S10 Table prints the p of three of its cells (K = 5, 8 and 10) and S5 Fig colours K = 1 to 16 by p < 0.05; "
                           "they stay cells of this row (ruling D of amendment 3; P2).")
    # ---- ruling G: nothing changes; the row says so
    by["T139"]["note"] += (" Ruling G of amendment 3: the 17-type variant and its p stay outside; as the adviser states, the supporting "
                           "text prints neither that variant nor a range over both.")

    # ---- step 5: every corrected p, status and headroom at the final family
    k = ruled.recompute(rows)
    over_guard = k > GUARD
    W = widest(k, census)
    wcol = f"significance_status_at_{W['widest_reading']}"
    columns = [c for c in ruled.COLUMNS if c != "significance_status_at_313"] + [wcol]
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
    sides = [(a["number"], a["p_n_minus_5"] < 0.05, a["p_n_minus_2_spearmanr"] < 0.05, k * a["p_n_minus_5"] < 0.05, k * a["p_n_minus_2_spearmanr"] < 0.05) for a in adj]
    check("adjusted rows: no row changes side of 0.05 between the n - 2 and the n - 5 p, before or after correction",
          all(x[1] == x[2] and x[3] == x[4] for x in sides), str([x for x in sides if not (x[1] == x[2] and x[3] == x[4])]))
    differs_ruled = [r for r in fam if r["number"] in ruled_status and ruled_class[r["number"]] == "family"
                     and ruled_status[r["number"]] != r["significance_status"]]
    differs_w = [r for r in fam if r["significance_status"] != r[wcol]]
    floor10k = [r for r in fam if r["raw_p_bound"] == "<=" and r.get("_p_exact") == Fraction(1, 10001)]

    def at(nums):
        return [brief_row(by[n], k) for n in nums]
    item3 = {"T12": at(["T12"]), "T16_T17_T90": at(["T16", "T17", "T90"]), "T23": at(["T23"]), "T70": at(["T70"]), "T195": at(["T195"]),
             "T95": at(["T95"]), "T189_to_T194": at([f"T{i}" for i in range(189, 195)]), "row_of_ruling_A": at(["T196"]),
             "T115_to_T118": at([f"T{i}" for i in range(115, 119)]),
             "T131_to_T134": [{**brief_row(by[a["number"]], k), "p_n_minus_2_spearmanr": a["p_n_minus_2_spearmanr"],
                               "corrected_p_at_n_minus_2": min(1.0, k * a["p_n_minus_2_spearmanr"])} for a in adj if a["number"] in ("T131", "T132", "T133", "T134")],
             "T137": at(["T137"]),
             "a_row_at_the_10000_permutation_floor": {"raw_p": "1/10001", "corrected_p_bound": float(Fraction(k, 10001)),
                                                      "corrected_p_as_a_fraction": f"{k}/10001", "n_rows": len(floor10k),
                                                      "rows": [r["number"] for r in floor10k], "headroom": 500,
                                                      "at_the_widest_reading": float(Fraction(W["widest_reading"], 10001))}}
    rules = draft.reading_rules(rows, k)
    changes = []
    cmap = {c["number"]: c for c in committed}
    for r in rows:
        c = cmap.get(r["number"])
        if c is None:
            changes.append({"number": r["number"], "change": "new row", "class": r["class"], "description": r["description"]})
            continue
        diff = [col for col in ruled.COLUMNS if col not in ("corrected_p", "corrected_p_bound", "corrected_p_below_0.05", "headroom",
                                                             "largest_family_with_corrected_p_below_0.05", "significance_status",
                                                             "significance_status_at_313")
                and ruled.fmt(r[col], col) != c[col]]
        if diff:
            changes.append({"number": r["number"], "change": "columns " + ", ".join(diff)})
    sha_after = {rel: sha(rel) for rel in EARLIER}
    check("the draft and ruled files of the earlier passes are unchanged by this run", sha_after == SHA_BEFORE)
    bad = [c for c in draft.CHECKS if not c["ok"]]

    def fmt(v, col):
        return ruled.fmt(v, col) if col in ruled.COLUMNS else ("" if v is None else str(v))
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
        "what": ("The final test inventory of the revised paper (brief 8, census pass, step 3): the ruled table with the rulings A to G "
                 "of amendment 3, the outcomes of the census, the adjusted p at n - 5 degrees of freedom and the values of RV21. Not the "
                 "S13 file: a table for the adviser. The draft and ruled files stay as they are."),
        "script": REV + "s13_inventory_final.py",
        "plan": "analysis/redteam/revision/PLAN.md: brief 8 block (06853f5), amendments 1 and 2 (ef58ca8), amendment 3 (0820a45)",
        "date": datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z"),
        "environment": {"python": sys.version.split()[0], "numpy": np.__version__, "scipy": scipy.__version__},
        "family_size": k, "family_size_in_the_ruled_table": k_ruled, "family_size_before_the_census": fam_before_census,
        "guard": {"limit": GUARD, "exceeded": over_guard},
        "widest_reading": W,
        "corrected_p": "min(1, family size x raw p); a raw p at a permutation floor is a bound (raw_p_bound '<=')",
        "columns": columns,
        "rows": [clean(r) for r in rows],
        "counts": {**counts, "family_by_significance_status": {"significant after correction": len(sig),
                                                                "of which at a bound": sum(1 for r in sig if r["raw_p_bound"]),
                                                                "significant before correction only": len(before_only),
                                                                "significant before correction; after correction not shown (the raw p is a bound)": [r["number"] for r in unshown],
                                                                "not significant": len(notsig), "no p": [r["number"] for r in nop]},
                   "by_block": {b: sum(1 for r in rows if (r["block"] or "submitted, unchanged") == b) for b in
                                sorted({(r["block"] or "submitted, unchanged") for r in rows})}},
        "applied": {"rulings": {"A": "T196", "E": [f"T{i}" for i in range(197, 208)], "F": {r["_ruling_F"]: {"row": r["number"], "class": r["class"]} for r in new if "_ruling_F" in r},
                                "B_C_D": "notes in the rows named (see p1_notes)", "G": "no change; noted in T139"},
                    "census_rows": [{"number": r["number"], "key": r["_census_key"], "class": r["class"], "description": r["description"]} for r in crow],
                    "p1_notes": p1, "borderline_not_applied": borderline,
                    "adjusted_rows_at_n_minus_5": adj, "RV21": rv21, "signs_of_T60_T61": signs},
        "changes_against_the_ruled_table": changes,
        "item_3_values": item3,
        "item_4_corrected_p_below_0.05": [r["number"] for r in sig],
        "item_4_significant_before_correction_only": [r["number"] for r in before_only],
        "item_4_before_correction_with_a_bound_not_shown_after": [brief_row(r, k) for r in unshown],
        "item_4_not_significant": [r["number"] for r in notsig],
        "item_4_no_p": [r["number"] for r in nop],
        "item_4_status_differs_from_the_ruled_table_at_158": [{**brief_row(r, k), "status_in_the_ruled_table": ruled_status[r["number"]]} for r in differs_ruled],
        "item_5_reading_rules": rules,
        "item_6_status_differs_at_the_widest_reading": [{**brief_row(r, k), "status_at_the_widest_reading": r[wcol],
                                                          "corrected_p_at_the_widest_reading": min(1.0, W["widest_reading"] * float(r["raw_p"]))} for r in differs_w],
        "earlier_files_sha256": {"before": SHA_BEFORE, "after": sha_after},
        "checks": draft.CHECKS, "checks_failed": len(bad),
        "files_read_sha256": draft.FILES_READ,
    }
    OUT_JSON.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"rows {len(rows)} | family {k} (ruled {k_ruled}; before the census {fam_before_census}) | by class {counts}")
    print(f"corrected p below 0.05: {len(sig)} | before correction only: {len(before_only)} | bound not shown after correction: "
          f"{[r['number'] for r in unshown]} | not significant: {len(notsig)} | no p: {[r['number'] for r in nop]}")
    print(f"status differs from the ruled table: {[r['number'] for r in differs_ruled]}")
    print(f"widest reading {W['widest_reading']} (family + {W['added']}); status differs there: {[r['number'] for r in differs_w]}")
    for b in borderline:
        b["family_if_it_joins"] = k + b["rows_added_if_it_joins"]
    doc["applied"]["borderline_not_applied"] = borderline
    doc["family_if_every_borderline_item_joined"] = k + sum(b["rows_added_if_it_joins"] for b in borderline)
    OUT_JSON.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"census rows: {[(r['number'], r['_census_key']) for r in crow]} | borderline, not applied: {len(borderline)} "
          f"(family if all joined: {doc['family_if_every_borderline_item_joined']})")
    print(f"checks {len(draft.CHECKS)}, failed {len(bad)}")
    if over_guard:
        print(f"STOP POINT 2: the family {k} exceeds {GUARD}")
        return 2
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
