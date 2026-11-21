#!/usr/bin/env python
"""s13_inventory_draft.py: brief 8, step 1. The test inventory of the revised paper, as a draft table.

Paper PONE-D-26-42571, revision. Rules: analysis/redteam/revision/PLAN.md, block "Brief 8: the test inventory of
the revised paper" (commit 06853f5, committed alone before this script existed).

What this script does
---------------------
It READS stored results and writes two files beside itself:

    s13_inventory_draft.csv     one row per inventory entry
    s13_inventory_draft.json    the same rows, the summary, the checks and the counts behind RESULTS_brief8.md

It runs no analysis. Every raw p in the table is one of:

  (1) a p-value read from a stored result (file and field are given in the row);
  (2) an exact permutation p read from rv19_exact_p_six_landmarks.json (count over 720);
  (3) for a correlation that the stored result reports with an interval and without a p (rule F1): the two-sided p
      of the same correlation, computed by the function the submitted rows T25 to T28 used,
      scipy.stats.spearmanr (see SOURCES_T below for the scripts and lines), applied
        (3a) to the stored per-type vectors, where the result file stores them, or
        (3b) where it does not, to the stored rho and n through the same formula spearmanr applies
             (t = rho * sqrt((n - 2) / ((1 + rho) * (1 - rho))), two-sided p from Student's t with n - 2 degrees of
             freedom). Rows of kind (3b) are marked; the script checks on every row of kind (3a) that the two routes
             give the same p.

It does not edit the S13 file or any other existing file.

Run:  .venv/bin/python -I -B analysis/redteam/revision/s13_inventory_draft.py
"""
from __future__ import annotations

import csv
import datetime
import hashlib
import io
import json
import math
import re
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import scipy
from scipy import stats

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REV = "analysis/redteam/revision/"
S13_XLSX = "docs/supplementary_materials/table_S13_test_inventory.xlsx"
OUT_CSV = HERE / "s13_inventory_draft.csv"
OUT_JSON = HERE / "s13_inventory_draft.json"

ALPHA = 0.05
K_SUBMITTED = 55
GUARD = 400

# ---------------------------------------------------------------------------------------------------------------
# reading helpers
# ---------------------------------------------------------------------------------------------------------------
_JSON = {}
_CSV = {}
FILES_READ = {}


def _note_file(rel):
    if rel not in FILES_READ:
        FILES_READ[rel] = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def jload(rel):
    if rel not in _JSON:
        _note_file(rel)
        _JSON[rel] = json.loads((ROOT / rel).read_text())
    return _JSON[rel]


def jget(rel, path):
    o = jload(rel)
    for p in path:
        o = o[p]
    return o


def cload(rel):
    if rel not in _CSV:
        _note_file(rel)
        with open(ROOT / rel, newline="", encoding="utf-8") as fh:
            _CSV[rel] = list(csv.DictReader(fh))
    return _CSV[rel]


def cget(rel, where, column):
    rows = [r for r in cload(rel) if all(str(r[k]) == str(v) for k, v in where.items())]
    if len(rows) != 1:
        raise KeyError(f"{rel}: {len(rows)} rows match {where}")
    return rows[0][column]


def fld(path):
    """A JSON path written the way the rows cite it."""
    return ".".join(str(p) for p in path)


# ---------------------------------------------------------------------------------------------------------------
# the correlation p of rule F1
# ---------------------------------------------------------------------------------------------------------------
def corr_p_vectors(x, y):
    """The function the submitted rows T25 to T28 used: scipy.stats.spearmanr, two-sided."""
    r = stats.spearmanr(np.asarray(x, float), np.asarray(y, float))
    return float(r[0]), float(r[1])


def corr_p_rho_n(rho, n, df_removed=0):
    """The p spearmanr returns for a given rho and n (its own formula). df_removed is 0 for rule F1; a non-zero
    value is used only for a note on the adjusted correlations (degrees of freedom n - 2 - df_removed)."""
    dof = n - 2 - df_removed
    if abs(rho) >= 1.0:
        return 0.0
    t = rho * math.sqrt(dof / ((rho + 1.0) * (1.0 - rho)))
    return float(2.0 * stats.t.sf(abs(t), dof))


def spearman_lattice(rho3, n, decimals=3):
    """Spearman rho of n untied pairs is 1 - 6 D / (n (n^2 - 1)) for an integer D of the same parity as
    n (n^2 - 1) / 6 ... (D is always even when there are no ties). Returns every such value that rounds to rho3."""
    denom = n * (n * n - 1)
    out = []
    half = 0.5 * 10 ** (-decimals)
    d_lo = int(math.floor((1 - (rho3 + half)) * denom / 6.0)) - 2
    d_hi = int(math.ceil((1 - (rho3 - half)) * denom / 6.0)) + 2
    for d in range(max(0, d_lo), d_hi + 1):
        if d % 2:
            continue
        r = 1 - 6.0 * d / denom
        if round(r, decimals) == round(rho3, decimals):
            out.append(r)
    return sorted(out)


# ---------------------------------------------------------------------------------------------------------------
# rows
# ---------------------------------------------------------------------------------------------------------------
COLUMNS = [
    "number", "block", "category", "description", "class", "status", "label",
    "test_type", "n", "statistic", "value",
    "raw_p", "raw_p_bound", "raw_p_how", "source_file", "source_field",
    "corrected_p", "corrected_p_bound", "raw_p_below_0.05", "corrected_p_below_0.05",
    "largest_family_with_corrected_p_below_0.05",
    "cells", "cells_passing",
    "submitted_value", "submitted_raw_p", "submitted_corrected_p_k55",
    "submitted_raw_p_stored", "submitted_raw_p_reproduced",
    "note",
]

ROWS = []
CHECKS = []          # every internal check, with its outcome
EXTRA = {}           # material for RESULTS_brief8.md that is not a row


def check(name, ok, detail=""):
    CHECKS.append({"check": name, "ok": bool(ok), "detail": detail})
    if not ok:
        print(f"CHECK FAILED: {name}: {detail}", file=sys.stderr)
    return ok


def add(**kw):
    r = {c: "" for c in COLUMNS}
    r.update(kw)
    unknown = set(r) - set(COLUMNS) - {"_p_exact", "_extra"}
    assert not unknown, unknown
    ROWS.append(r)
    return r


def is_floor(p, n_perm):
    return abs(p - 1.0 / (n_perm + 1)) < 1e-15


def perm_how(p, n_perm, extra=""):
    if is_floor(p, n_perm):
        return (f"stored permutation p, at the floor 1/{n_perm + 1:,} of {n_perm:,} permutations "
                f"(no permuted value reaches the observed one): a bound{extra}")
    return f"stored permutation p ({n_perm:,} permutations){extra}"


FLOOR_10K = 1.0 / 10001

# ===============================================================================================================
# Part 2 of the table: the new rows, T70 onward, in the order of the classification (B, C, D, E).
# (Part 1, the 64 submitted rows, is built further down; the rows are numbered and ordered at the end.)
# ===============================================================================================================
NEW = []     # (block, builder output) in classification order


def new(block, **kw):
    kw.setdefault("status", "new")
    kw["block"] = block
    NEW.append(kw)
    return kw


# ---------------------------------------------------------------------------------------------------------------
# C. Basal ganglia (values of RV6: log1p CP10K of the recovered counts)
# ---------------------------------------------------------------------------------------------------------------
RV6 = REV + "rv6_bg_quoted_numbers.json"
PAIR_NAME = {"Human_Macaque": "Human-Macaque", "Human_Marmoset": "Human-Marmoset", "Macaque_Marmoset": "Macaque-Marmoset"}


def build_C():
    s14 = jget(RV6, ["s14_rows", "recovered_counts"])
    check("RV6: 36 S14 cells under the recovered counts", len(s14) == 36, str(len(s14)))
    rep = jget(RV6, ["replication_sentence", "by_column", "recovered_counts", "per_pair"])
    types = {pair: jget(RV6, ["run", "retained_types", pair, "run"]) for pair in PAIR_NAME}
    check("RV6: retained types 55, 52, 52 (the deposit's)",
          [types[p] for p in PAIR_NAME] == [55, 52, 52]
          and all(jget(RV6, ["run", "retained_types", p, "identical"]) for p in PAIR_NAME), str(types))
    for pair in ("Human_Macaque", "Human_Marmoset", "Macaque_Marmoset"):
        cell = [c for c in s14 if c["pair"] == pair and c["scheme"] == "W0_unscaled" and c["k"] == 5 and c["arm"] == "post"]
        pre = [c for c in s14 if c["pair"] == pair and c["scheme"] == "W0_unscaled" and c["k"] == 5 and c["arm"] == "pre"]
        assert len(cell) == 1 and len(pre) == 1
        c, cp = cell[0], pre[0]
        check(f"RV6 {pair}: the S14 cell equals the replication-sentence block",
              c["S"] == rep[pair]["S_post"] and c["p"] == rep[pair]["p_post"] and cp["S"] == rep[pair]["S_pre"])
        n_types = types[pair]
        new("C", category="Two-layer, basal ganglia",
            description=(f"Layer 2 basal-ganglia replication, {PAIR_NAME[pair]}: covariance-axis statistic S after the "
                         f"centroid-optimal rotation, unscaled weighting, k = 5 (the cell the replication rule of RV6 names), "
                         f"log1p CP10K of the recovered counts"),
            **{"class": "family"}, label="",
            test_type="Label permutation", n=n_types, statistic="S (post-rotation)", value=c["S"],
            raw_p=c["p"], raw_p_bound="<=" if is_floor(c["p"], 10000) else "", raw_p_how=perm_how(c["p"], 10000),
            source_file=RV6,
            source_field=f"s14_rows.recovered_counts[pair={pair}, scheme=W0_unscaled, k=5, arm=post].p",
            note=(f"S before rotation {cp['S']:.4f}; null mean after rotation {c['null_mean']:.4f}; retained dimension "
                  f"{c['retained_dim']}. The rotation lowers S ({cp['S']:.3f} to {c['S']:.3f}), the second condition of "
                  f"the replication rule. Performed before submission on the matrix as distributed (the texts' "
                  f"'all p < 1e-4'); the value here is RV6's, recomputed after submission."))
    # --- F3 rows
    npass = sum(1 for c in s14 if c["p"] < ALPHA)
    new("C", category="Two-layer, basal ganglia",
        description=("Layer 2 basal-ganglia grid (S14 Table): 3 pairs x 2 weightings x k = 1, 3, 5 x before and after "
                     "rotation, each against its label-permutation null"),
        **{"class": "pass rate"}, label="", test_type="Label permutation (36 cells)",
        statistic="cells with p < 0.05", cells=len(s14), cells_passing=npass, source_file=RV6,
        source_field="s14_rows.recovered_counts[*].p",
        note=(f"Largest p {max(c['p'] for c in s14):.4g} (the floor 1/10,001 in every cell). Three of the 36 cells are "
              f"the family rows above (unscaled, k = 5, after rotation). p-values uncorrected."))
    mul = jget(RV6, ["mulatta_s14_rows", "recovered_counts"])
    new("C", category="Two-layer, basal ganglia",
        description=("Layer 2 basal ganglia, Macaca mulatta restriction: 2 pairs x 2 weightings x k = 1, 3, 5 x before "
                     "and after rotation"),
        **{"class": "pass rate"}, label="", test_type="Label permutation (24 cells)",
        statistic="cells with p < 0.05", cells=len(mul), cells_passing=sum(1 for c in mul if c["p"] < ALPHA),
        source_file=RV6, source_field="mulatta_s14_rows.recovered_counts[*].p",
        note=f"Largest p {max(c['p'] for c in mul):.4g}. p-values uncorrected.")
    ont = jget(RV6, ["sides", "recovered_counts", "ontology_cells"])
    new("C", category="Two-layer, basal ganglia",
        description=("Layer 2 basal ganglia, ontology restriction (types whose label an independent cell-ontology "
                     "lookup corroborates, strict reading): the 36 cells, each against a null built on the restricted set"),
        **{"class": "pass rate"}, label="", test_type="Label permutation (36 cells)",
        statistic="cells with p < 0.05", cells=len(ont),
        cells_passing=sum(1 for c in ont if c["restricted_p"] < ALPHA),
        source_file=RV6, source_field="sides.recovered_counts.ontology_cells[*].restricted_p",
        note=f"Largest p {max(c['restricted_p'] for c in ont):.4g}. p-values uncorrected.")
    master = list(csv.DictReader(io.StringIO(jget(RV6, ["l2resid_tables_recovered", "master"]))))
    prim = [r for r in master if r["pair"] != "Human-Mouse"]
    logc = [r for r in prim if r["transform"] == "logc"]
    det = jget(RV6, ["sides", "recovered_counts", "l2resid_details"])
    check("RV6 length projection: 27 rows of the log-length variant for the primate pairs",
          len(logc) == det["n_rows_logc_primate"] == 27, f"{len(logc)}")
    lp_pass = sum(1 for r in logc if float(r["p_post_resid"]) < ALPHA)
    all_p = [float(r[c]) for r in prim for c in ("p_pre_resid", "p_post_resid")]
    new("C", category="Two-layer, basal ganglia",
        description=("Layer 2 basal ganglia after projecting out the transcript-length axis: post-rotation S of the "
                     "residualized data, 3 pairs x 3 length parameterizations (transcript, span, joint) x k = 1, 3, 5, "
                     "log-length regression"),
        **{"class": "pass rate"}, label="", test_type="Label permutation (27 cells)",
        statistic="cells with p < 0.05", cells=len(logc), cells_passing=lp_pass, source_file=RV6,
        source_field="l2resid_tables_recovered.master[pair != Human-Mouse, transform = logc].p_post_resid",
        note=(f"The 27 rows RV6's item 13 reads. Largest p {max(float(r['p_post_resid']) for r in logc):.4g}. The stored "
              f"table also holds the pre-rotation p of the same rows and the raw-length variant: {len(prim)} primate rows, "
              f"{len(all_p)} residualized p-values, {sum(1 for p in all_p if p < ALPHA)} below 0.05, largest "
              f"{max(all_p):.4g}. p-values uncorrected."))
    lown = jget(RV6, ["sides", "recovered_counts", "lowN", "pairs"])
    cells = [(pair, w, lown[pair][w]["n_ge_500"]) for pair in lown for w in lown[pair]]
    new("C", category="Two-layer, basal ganglia",
        description=("Layer 2 basal ganglia restricted to well-sampled types (at least 500 cells in both species): "
                     "post-rotation S at k = 5, 3 pairs x 2 weightings"),
        **{"class": "pass rate"}, label="", test_type="Label permutation (6 cells)",
        statistic="cells with p < 0.05", cells=len(cells), cells_passing=sum(1 for _, _, c in cells if c["p_post"] < ALPHA),
        source_file=RV6, source_field="sides.recovered_counts.lowN.pairs.<pair>.<weighting>.n_ge_500.p_post",
        note=(f"Types kept: " + ", ".join(f"{PAIR_NAME[p]} {lown[p]['W0_unscaled']['n_ge_500']['n_types']}" for p in lown)
              + f". Largest p {max(c['p_post'] for _, _, c in cells):.4g}. In all {sum(1 for _, _, c in cells if c['S_post'] < c['S_pre'])} "
              f"of 6 the rotation lowers S. p-values uncorrected."))
    lr = jget(RV6, ["sides", "recovered_counts", "length_regression"])
    tot = {"W0_unscaled": [0, 0], "W2_schemeB": [0, 0]}
    fr = {}
    for pair in lr:
        nt = types[pair]
        for w in ("W0_unscaled", "W2_schemeB"):
            for meas in ("canonical_transcript_length", "genomic_span"):
                f = lr[pair][w][meas]["per_type_frac_p_lt_0p05"]
                npass_ = f * nt
                check(f"RV6 per-type length correlations {pair} {w} {meas}: fraction x types is a whole number",
                      abs(npass_ - round(npass_)) < 1e-9, f"{f} x {nt}")
                tot[w][0] += nt
                tot[w][1] += int(round(npass_))
                fr[(pair, w, meas)] = f
    new("C", category="Two-layer, basal ganglia",
        description=("Per-type correlation of the magnitude of the CPC1 gene loading with gene length in the "
                     "basal-ganglia pairs (S2 Text): one Spearman test per type, canonical transcript length and genomic "
                     "span, unscaled weighting"),
        **{"class": "pass rate"}, label="", test_type="Spearman (one per type, pair and length measure)",
        statistic="per-type tests with p < 0.05", cells=tot["W0_unscaled"][0], cells_passing=tot["W0_unscaled"][1],
        source_file=RV6,
        source_field="sides.recovered_counts.length_regression.<pair>.W0_unscaled.<measure>.per_type_frac_p_lt_0p05 x types per pair",
        note=(f"The result file stores the share of types with p < 0.05 for each pair and measure, not the per-type "
              f"p-values; cells = (55 + 52 + 52) types x 2 measures. Under per-gene standardization (W2) the same count "
              f"is {tot['W2_schemeB'][1]} of {tot['W2_schemeB'][0]}. Pooled rho per pair, unscaled: "
              + "; ".join(f"{PAIR_NAME[p]} {lr[p]['W0_unscaled']['canonical_transcript_length']['pooled_rho']:.3f} (transcript), "
                          f"{lr[p]['W0_unscaled']['genomic_span']['pooled_rho']:.3f} (span)" for p in lr)
              + ". p-values uncorrected."))
    EXTRA["rv6_counts"] = {
        "s14_cells": len(s14), "mulatta_cells": len(mul), "ontology_cells": len(ont),
        "length_projection_primate_rows": len(prim), "length_projection_residualized_p_values": len(all_p),
        "length_projection_base_p_values_repeat_the_unresidualized_cells": True,
        "lowN_cells": len(cells),
        "per_type_length_tests_W0": tot["W0_unscaled"][0], "per_type_length_tests_W2": tot["W2_schemeB"][0],
        "pooled_length_correlations": sum(1 for p in lr for w in ("W0_unscaled", "W2_schemeB") for m in ("canonical_transcript_length", "genomic_span")),
        "layer1_configuration_p_values": 2,
    }


# ---------------------------------------------------------------------------------------------------------------
# D. Marker-similarity null: the two sweeps (RV2)
# ---------------------------------------------------------------------------------------------------------------
RV2 = REV + "rv2_partition_structure.json"


def build_D():
    for key, label, fam in (("ward", "Ward linkage, as deposited", "T67 (K = 15) is its one family member"),
                            ("correlation", "correlation linkage (average linkage on correlation distance)",
                             "the K = 15 row of block B is its one family member")):
        sw = jget(RV2, ["step2_sweep", key])
        check(f"RV2 {key} sweep: 20 runs, K = 1 to 20", [r["K_requested"] for r in sw] == list(range(1, 21)))
        passing = [r["K_requested"] for r in sw if r["p"] < ALPHA]
        failing = [r["K_requested"] for r in sw if not r["p"] < ALPHA]
        new("D", category="Global coherence",
            description=(f"Marker-similarity-stratified null, sweep over the number of groups K = 1 to 20, {label}: "
                         f"obs/null against the within-group label-permutation null at each K"),
            **{"class": "pass rate"},
            label=("post hoc in part: " + ("K = 17 to 20 were added after submission (RV2); K = 1 to 16 are the "
                      "deposited runs" if key == "ward" else "K = 5, 8, 10 and 15 are the deposited runs; the other 16 "
                      "values of K were added after submission (RV2)")),
            test_type="Label permutation, stratified (20 cells; 100,000 permutations each)",
            statistic="cells with p < 0.05", cells=len(sw), cells_passing=len(passing), source_file=RV2,
            source_field=f"step2_sweep.{key}[*].p",
            note=(f"p < 0.05 at K = {passing[0]} to {passing[-1]}; not at K = {', '.join(map(str, failing))}. "
                  f"{fam}. K = 1 is the unrestricted null (the same partition under both linkages; T01 is that test at "
                  f"1,000,000 permutations). p-values uncorrected."))


# ---------------------------------------------------------------------------------------------------------------
# E. Tests added after submission
# ---------------------------------------------------------------------------------------------------------------
G3 = "analysis/redteam/gate2/g3_composition_matched.json"
ONEB = "analysis/redteam/gate1/gate1_genespace_concordance_results.json"
RV10 = REV + "rv10_pan_census_rebuild.json"
RV18 = REV + "rv18_pan_census_adjusted_genestd.json"
RV16 = REV + "rv16_same_species_baseline.json"
RV17 = REV + "rv17_variance_components_corrected.json"
RV14 = REV + "rv14_layer2_primary_sensitivity.json"
RV15 = REV + "rv15_layer2_bg_sensitivity.json"
RV7 = REV + "rv7_bg_harmonized_concordance.json"

MEASURES = [("pearson_dist", "raw correlation distance (pearson_dist)"),
            ("pearson_dist_genestd", "gene-standardized correlation distance (pearson_dist_genestd)"),
            ("spearman_dist", "rank-correlation distance (spearman_dist)"),
            ("euclidean", "Euclidean distance (euclidean)"),
            ("pearson_dist_specificity", "specificity-centred correlation distance (pearson_dist_specificity)")]
ONE_ARM = [("Sun2023", "Sun2023 (mouse arm replaced)"), ("PanSci", "PanSci (mouse arm replaced)"),
           ("CellHint", "CellHint (human arm replaced)")]
ROUNDING = []     # the rows of kind (3b) whose stored rho is rounded: p over the rounding interval


def rho_p_3b(rho, n, decimals, df_removed=0):
    """p from a stored rho and n; with the p at the two ends of the rounding interval of the stored rho."""
    p = corr_p_rho_n(rho, n, df_removed)
    half = 0.5 * 10 ** (-decimals)
    ends = [corr_p_rho_n(max(-1, min(1, rho + s * half)), n, df_removed) for s in (-1, 1)]
    return p, min(ends), max(ends)


def build_E():
    # ---- G3: composition-matched cross-species value
    g = jget(G3, ["cross_species", "spaces", "log1p_cp10k", "composition_matched"])
    nt = jget(G3, ["cross_species", "n_types"])
    new("E", category="Global coherence",
        description=("Composition-matched cross-species coherence (G3): human-mouse obs/null with each type's tissue "
                     "composition matched between the species, log1p CP10K"),
        **{"class": "family"}, label="post hoc", test_type="Label permutation", n=nt, statistic="obs/null",
        value=g["obs_null"], raw_p=g["p_value"], raw_p_bound="<=" if is_floor(g["p_value"], 10000) else "",
        raw_p_how=perm_how(g["p_value"], 10000), source_file=G3,
        source_field="cross_species.spaces.log1p_cp10k.composition_matched.p_value",
        note=(f"Deposited unmatched value {jget(G3, ['cross_species', 'deposited_obs_null'])}; unweighted on the shared "
              f"tissues {jget(G3, ['cross_species', 'spaces', 'log1p_cp10k', 'unweighted_shared_tissue', 'obs_null']):.3f}. "
              f"The same fit in log2(CPM + 1) ({jget(G3, ['cross_species', 'spaces', 'log2_cpm1', 'composition_matched', 'obs_null']):.3f}) "
              f"and the unweighted fits have p-values of their own in the same file; see RESULTS_brief8.md, Borderline."))

    # ---- 1b / RV10: the 20 cross-atlas correlations of the five alternative measures
    rv18_pc = jget(RV18, ["pan_census"])
    pc_vec_primary = rv18_pc["per_type_pearson_dist_genestd"]["primary_pair_on_the_22_types_and_12816_genes"]
    pc_vec_rep = rv18_pc["per_type_pearson_dist_genestd"]["pan_census_pair"]
    genestd_table = []
    for meas, mlabel in MEASURES:
        for short, key in ONE_ARM + [("pan-Census", None)]:
            if key is not None:
                blk = jget(ONEB, ["cross_atlas", key])
                rho3 = blk["metrics"][meas]["rho"]
                n = blk["metrics"][meas]["n"]
                ci = blk["metrics"][meas]["ci95_fisher"]
                src_file, src_field = ONEB, f"cross_atlas.{key}.metrics.{meas}.rho (three decimals) and .n"
                genes = blk["genes"]
            else:
                blk = jget(RV10, ["step4_alternative_measures_as_1b", "corrected"])
                rho3 = blk["metrics"][meas]["rho"]
                n = blk["metrics"][meas]["n"]
                ci = blk["metrics"][meas]["ci95_fisher"]
                src_file, src_field = RV10, f"step4_alternative_measures_as_1b.corrected.metrics.{meas}.rho (three decimals) and .n"
                genes = blk["genes"]
            note = []
            how = None
            rho_used, p = rho3, None
            if meas == "pearson_dist_genestd" and key is None:
                # kind (3a): per-type vectors stored by RV18
                types = rv18_pc["types"]
                x = [pc_vec_primary[t] for t in types]
                y = [pc_vec_rep[t] for t in types]
                rho_v, p_v = corr_p_vectors(x, y)
                check("pan-Census gene-standardized: rho from the stored vectors rounds to the stored rho",
                      round(rho_v, 3) == rho3 and abs(rho_v - rv18_pc["unadjusted"]["rho"]) < 1e-12, f"{rho_v} vs {rho3}")
                check("kind (3a) = kind (3b) on the pan-Census gene-standardized row",
                      abs(p_v - corr_p_rho_n(rho_v, n)) < 1e-12 * max(1, p_v), f"{p_v} vs {corr_p_rho_n(rho_v, n)}")
                rho_used, p = rho_v, p_v
                lat = spearman_lattice(rho3, n)
                check("pan-Census gene-standardized: the one untied Spearman value that rounds to the stored rho is the one the "
                      "stored vectors give", len(lat) == 1 and abs(lat[0] - rho_v) < 1e-12, f"{lat} vs {rho_v}")
                how = ("recomputed correlation p: scipy.stats.spearmanr on the stored per-type vectors "
                       "(rv18_pan_census_adjusted_genestd.json, pan_census.per_type_pearson_dist_genestd)")
                src_file = REV + "rv18_pan_census_adjusted_genestd.json"
                src_field = "pan_census.per_type_pearson_dist_genestd.{primary_pair_on_the_22_types_and_12816_genes, pan_census_pair}"
            elif meas == "pearson_dist_genestd":
                # full-precision rho stored by RV18's gate (computed there by the 1b function); no per-type vectors
                full = jget(RV18, ["gate", "pairs", short, "raw"])
                check(f"{short} gene-standardized: RV18's full-precision rho rounds to the 1b value",
                      round(full, 3) == rho3 and jget(RV18, ["gate", "pairs", short, "n"]) == n, f"{full} vs {rho3}")
                rho_used, p = full, corr_p_rho_n(full, n)
                lat = spearman_lattice(rho3, n)
                check(f"{short} gene-standardized: the one untied Spearman value that rounds to the stored rho is the full-precision one",
                      len(lat) == 1 and abs(lat[0] - full) < 1e-12, f"{lat} vs {full}")
                how = ("recomputed correlation p from the stored rho (full precision) and n, by the formula of "
                       "scipy.stats.spearmanr; the per-type vectors are not stored")
                src_file = REV + "rv18_pan_census_adjusted_genestd.json"
                src_field = f"gate.pairs.{short}.raw and .n (the 1b value at full precision; 1b stores {rho3})"
            else:
                p, plo, phi = rho_p_3b(rho3, n, 3)
                lat = spearman_lattice(rho3, n)
                how = ("recomputed correlation p from the stored rho (three decimals) and n, by the formula of "
                       "scipy.stats.spearmanr; the per-type vectors are not stored")
                lat_p = [corr_p_rho_n(r, n) for r in lat]
                ROUNDING.append({"measure": meas, "pair": short, "n": n, "rho_stored": rho3, "p_at_stored_rho": p,
                                 "p_over_rounding_interval": [plo, phi],
                                 "untied_spearman_values_that_round_to_it": lat,
                                 "p_at_those_values": lat_p})
                note.append(f"p over the rounding interval of rho: {plo:.4g} to {phi:.4g}")
                if len(lat) == 1:
                    note.append(f"the one untied Spearman value that rounds to {rho3:+.3f} at n = {n} is {lat[0]:+.6f}, p = {lat_p[0]:.4g}")
            r = new("E", category="Cross-atlas",
                    description=(f"Cross-atlas agreement of per-type {mlabel}, {short}: Spearman correlation across the matched "
                                 f"types between the replication pair and the primary pair recomputed on the same types and genes"),
                    **{"class": "family"}, label="post hoc", test_type="Spearman", n=n, statistic="rho", value=rho_used,
                    raw_p=p, raw_p_how=how, source_file=src_file, source_field=src_field,
                    note="; ".join([f"Fisher 95% interval [{ci[0]:+.3f}, {ci[1]:+.3f}] (SE 1.06/sqrt(n - 3))", f"{genes:,} genes"] + note) + ".")
            r["_extra"] = {"measure": meas, "pair": short, "ci_fisher": ci, "ci_excludes_zero": not (ci[0] <= 0 <= ci[1])}
            if meas == "pearson_dist_genestd":
                genestd_table.append(r)
    EXTRA["genestd_rows"] = genestd_table

    # ---- V3 / RV18: adjusted gene-standardized agreement on the four pairs
    adj_rows = []
    for short in ("Sun2023", "PanSci", "CellHint", "pan-Census"):
        if short == "pan-Census":
            b = jget(RV18, ["pan_census", "reading_A_v3_covariates_as_they_are"])
            field = "pan_census.reading_A_v3_covariates_as_they_are.adjusted and .n"
            check("RV18: amendment 2 reports reading A", jget(RV18, ["amendment_2", "reported_reading"]).startswith("A"))
        else:
            b = jget(RV18, ["gate", "pairs", short])
            field = f"gate.pairs.{short}.adjusted and .n (V3's stored value {b['v3_stored']['adjusted']}, reproduced)"
        rho, n, ci = b["adjusted"], b["n"], b["adjusted_ci95"]
        p = corr_p_rho_n(rho, n)
        p_df = corr_p_rho_n(rho, n, df_removed=3)
        r = new("E", category="Cross-atlas",
                description=(f"Cross-atlas agreement of per-type gene-standardized correlation distance after adjustment "
                             f"(V3's adjustment; RV18 reading A for pan-Census), {short}: Spearman correlation of the two "
                             f"per-type vectors after rank-residualizing each on the specificity norm in each species and "
                             f"on the smaller cell count"),
                **{"class": "family"}, label="post hoc", test_type="Spearman of rank residuals", n=n,
                statistic="adjusted rho", value=rho, raw_p=p,
                raw_p_how=("recomputed correlation p from the stored adjusted rho (full precision) and n, by the formula of "
                           "scipy.stats.spearmanr (n - 2 degrees of freedom, as rule F1 words it); the residual vectors are "
                           "not stored"),
                source_file=RV18, source_field=field,
                note=(f"Adjusted 95% interval [{ci[0]:+.3f}, {ci[1]:+.3f}] (SE 1.06/sqrt(n - 6)). For information: with the "
                      f"three covariates counted against the degrees of freedom (n - 5) the same rho gives p = {p_df:.4g}."))
        r["_extra"] = {"pair": short, "ci_fisher": ci, "ci_excludes_zero": not (ci[0] <= 0 <= ci[1]), "p_with_n_minus_5_df": p_df}
        adj_rows.append(r)
    EXTRA["adjusted_rows"] = adj_rows

    # ---- RV16: same-species baseline, gene-standardized, both ways of taking step 1
    for reading, rlabel in (("primary_on_common_types", "primary distance computed on the 14 common types (the reading amendment 1 fixes)"),
                            ("primary_on_35_types", "primary distance computed once on the 35 types (the other reading, reported beside it)")):
        for sp in ("human", "mouse"):
            b = jget(RV16, ["step2_3_independent_same_species_baselines", sp])
            m = b["by_measure"]["pearson_dist_genestd"][reading]
            pt = b["per_type"]
            types = b["types"]
            x = [pt["same_species_distance"]["pearson_dist_genestd"][t] for t in types]
            key = "cross_species_primary_on_common_types" if reading == "primary_on_common_types" else "cross_species_primary_on_35_types"
            y = [pt[key]["pearson_dist_genestd"][t] for t in types]
            rho_v, p_v = corr_p_vectors(x, y)
            check(f"RV16 {sp} {reading}: spearmanr on the stored per-type vectors returns the stored rho and p",
                  abs(rho_v - m["rho"]) < 1e-12 and abs(p_v - m["p"]) < 1e-12, f"{rho_v}, {p_v} vs {m['rho']}, {m['p']}")
            check(f"RV16 {sp} {reading}: kind (3a) = kind (3b)", abs(p_v - corr_p_rho_n(rho_v, m["n"])) < 1e-12)
            pair = " against ".join(b["same_species_pair"])
            ci = m["fisher_ci95"]
            new("E", category="Cross-atlas",
                description=(f"Same-species baseline (RV16), {sp}: Spearman correlation across {m['n']} types between the "
                             f"cross-species gene-standardized distance of the primary pair and the same-species distance "
                             f"{pair}; {rlabel}"),
                **{"class": "family"}, label="post hoc", test_type="Spearman", n=m["n"], statistic="rho", value=m["rho"],
                raw_p=m["p"],
                raw_p_how=("stored p (scipy.stats.spearmanr); the same value is returned by spearmanr on the stored "
                           "per-type vectors"),
                source_file=RV16,
                source_field=f"step2_3_independent_same_species_baselines.{sp}.by_measure.pearson_dist_genestd.{reading}.p",
                note=f"Fisher 95% interval [{ci[0]:+.3f}, {ci[1]:+.3f}] (SE 1.06/sqrt(n - 3)).")

    # ---- RV17: Kendall's W on the complete block; top-set overlap
    nw = jget(RV17, ["new_corrected_pan_census_column"])
    old = jget(RV17, ["old_deposited_columns"])
    c1f = jget(RV17, ["constants_of_1f"])
    w = nw["kendall_w_complete_block"]
    new("E", category="Cross-atlas",
        description=(f"Concordance of the Procrustes-residual ranking across the five human-mouse comparisons (RV17, the "
                     f"statistics of 1f with the corrected pan-Census column): Kendall's W on the complete block of "
                     f"{w['n_types']} types"),
        **{"class": "family"}, label="post hoc", test_type="Permutation (ranks shuffled within comparison)",
        n=f"{w['n_types']} types x {w['m_atlases']} comparisons", statistic="Kendall's W", value=w["W"], raw_p=w["p_perm"],
        raw_p_how="stored permutation p (10,000 permutations)", source_file=RV17,
        source_field="new_corrected_pan_census_column.kendall_w_complete_block.p_perm",
        note=(f"With the deposited pan-Census column (1f as stored): W = {old['kendall_w_complete_block']['W']:.3f}, "
              f"permutation p = {old['kendall_w_complete_block']['p_perm']:.4f}. The same file holds the chi-square p of "
              f"this W ({w['p_chi2']:.4f}) and W over all 17 types with its permutation p "
              f"({nw['kendall_w_all_17_types']['W']:.3f}, p = {nw['kendall_w_all_17_types']['p_perm']:.4f}); see "
              f"RESULTS_brief8.md, Borderline."))
    t = nw["top_set_overlap"]
    new("E", category="Cross-atlas",
        description=("Top-set overlap across the five human-mouse comparisons (RV17): number of types in the top quartile "
                     "of at least three comparisons, against a permutation null"),
        **{"class": "family"}, label="post hoc", test_type="Permutation", n="17 types x 5 comparisons",
        statistic="types in the top set of 3 or more", value=t["observed"], raw_p=t["p_perm"],
        raw_p_how="stored permutation p (10,000 permutations)", source_file=RV17,
        source_field="new_corrected_pan_census_column.top_set_overlap.p_perm",
        note=(f"Null mean {t['null_mean']:.2f}. With the deposited pan-Census column: observed "
              f"{old['top_set_overlap']['observed']}, permutation p = {old['top_set_overlap']['p_perm']:.4f}."))
    EXTRA["rv17_constants"] = c1f

    # ---- RV14: Layer 2 sensitivity on the primary pair, k = 5
    VLAB = {"A": "A (per-cell covariates regressed out)", "B": "B (centred on the donor group)", "C": "C (both)"}
    for v in ("A", "B", "C"):
        a = jget(RV14, ["versions", v, "adjusted"])
        for arm, alabel in (("pre", "before"), ("post", "after")):
            c = a[f"label_shuffle_{arm}"]["k=5"]
            new("E", category="Two-layer",
                description=(f"Layer 2 sensitivity on the primary pair (RV14), version {VLAB[v]}: mean S at k = 5 {alabel} "
                             f"the centroid-optimal rotation, against its label-shuffle null"),
                **{"class": "family"}, label="post hoc", test_type="Label permutation", n=a["n_types"],
                statistic=f"S ({'pre' if arm == 'pre' else 'post'}-rotation)", value=c["observed"], raw_p=c["p"],
                raw_p_bound="<=" if is_floor(c["p"], 10000) else "", raw_p_how=perm_how(c["p"], 10000), source_file=RV14,
                source_field=f"versions.{v}.adjusted.label_shuffle_{arm}.k=5.p",
                note=f"Null mean {c['null_mean']:.4f}; cells human / mouse {a['cells']['human']:,} / {a['cells']['mouse']:,}.")

    # ---- RV15: Layer 2 sensitivity on the basal ganglia, unscaled, k = 5, after rotation
    for pair in ("Human_Macaque", "Human_Marmoset", "Macaque_Marmoset"):
        for v in ("A", "B", "C"):
            c = jget(RV15, ["reading_rule", "by_version", v, "pairs", pair])
            new("E", category="Two-layer, basal ganglia",
                description=(f"Layer 2 sensitivity on the basal ganglia (RV15), {PAIR_NAME[pair]}, version {VLAB[v]}: S after "
                             f"the centroid-optimal rotation, unscaled weighting, k = 5, against its label-permutation null"),
                **{"class": "family"}, label="post hoc", test_type="Label permutation", n=c["types"],
                statistic="S (post-rotation)", value=c["S_post"], raw_p=c["p_post"],
                raw_p_bound="<=" if is_floor(c["p_post"], 10000) else "", raw_p_how=perm_how(c["p_post"], 10000),
                source_file=RV15, source_field=f"reading_rule.by_version.{v}.pairs.{pair}.p_post",
                note=(f"S before rotation {c['S_pre']:.4f}; null mean after rotation {c['null_mean_post']:.4f}; the rotation "
                      f"lowers S: {'yes' if c['post_below_pre'] else 'no'}."))

    # ---- RV7: harmonized-design agreement in the basal ganglia
    RV7_M = [("procrustes_residual", "Procrustes residual"), ("pearson_dist", "raw correlation distance (pearson_dist)"),
             ("pearson_dist_genestd", "gene-standardized correlation distance (pearson_dist_genestd)")]
    g2 = jget(RV7, ["recovered_counts", "g2_comparisons"])
    c3 = jget(RV7, ["recovered_counts", "c3_comparisons"])
    hd_rows = []
    for i, comp in enumerate(g2):
        pa, pb = comp["pairs"]
        check(f"RV7 comparison {i}: G2 and C3 blocks name the same pairs", c3[i]["pairs"] == comp["pairs"])
        types = comp["types"]
        for meas, mlabel in RV7_M:
            # unadjusted
            x = [comp["per_type"][pa][meas][t] for t in types]
            y = [comp["per_type"][pb][meas][t] for t in types]
            rho_v, p_v = corr_p_vectors(x, y)
            st = comp["concordance"][meas]
            check(f"RV7 {pa} vs {pb} {meas}: spearmanr on the stored vectors returns the stored rho",
                  abs(rho_v - st["rho"]) < 1e-12, f"{rho_v} vs {st['rho']}")
            check(f"RV7 {pa} vs {pb} {meas}: kind (3a) = kind (3b)",
                  abs(p_v - corr_p_rho_n(rho_v, comp["n"])) <= 1e-9 * max(p_v, 1e-300), f"{p_v} vs {corr_p_rho_n(rho_v, comp['n'])}")
            ci = st["ci95_fisher"]
            r = new("E", category="Harmonized design",
                    description=(f"Harmonized-design agreement in the basal ganglia (RV7), {pa} against {pb} (shared arm: "
                                 f"{comp['shared_arm']}), {mlabel}, unadjusted: Spearman correlation of the two pairs' per-type "
                                 f"values across the 50 shared types"),
                    **{"class": "family"}, label="post hoc", test_type="Spearman", n=comp["n"], statistic="rho",
                    value=st["rho"], raw_p=p_v,
                    raw_p_how="recomputed correlation p: scipy.stats.spearmanr on the stored per-type vectors",
                    source_file=RV7,
                    source_field=f"recovered_counts.g2_comparisons[{i}].per_type.{{{pa}, {pb}}}.{meas}",
                    note=f"Fisher 95% interval [{ci[0]:+.3f}, {ci[1]:+.3f}] (SE 1.06/sqrt(n - 3)).")
            r["_extra"] = {"pairing": f"{pa} vs {pb}", "measure": meas, "adjusted": False}
            hd_rows.append(r)
            # adjusted
            am = c3[i]["metrics"][meas]
            xr = [am["residuals"][pa][t] for t in types]
            yr = [am["residuals"][pb][t] for t in types]
            rho_a, p_a = corr_p_vectors(xr, yr)
            check(f"RV7 {pa} vs {pb} {meas}: spearmanr on the stored residuals returns the stored adjusted rho",
                  abs(rho_a - am["adjusted"]) < 1e-12, f"{rho_a} vs {am['adjusted']}")
            check(f"RV7 {pa} vs {pb} {meas}, adjusted: kind (3a) = kind (3b)",
                  abs(p_a - corr_p_rho_n(rho_a, c3[i]["n"])) <= 1e-9 * max(p_a, 1e-300), f"{p_a} vs {corr_p_rho_n(rho_a, c3[i]['n'])}")
            cia = am["adjusted_ci95_fisher"]
            p_df = corr_p_rho_n(rho_a, c3[i]["n"], df_removed=3)
            r = new("E", category="Harmonized design",
                    description=(f"Harmonized-design agreement in the basal ganglia (RV7), {pa} against {pb} (shared arm: "
                                 f"{comp['shared_arm']}), {mlabel}, adjusted (C3's rank-residualization on the two specificity "
                                 f"norms and the smaller cell count): Spearman correlation of the residual vectors"),
                    **{"class": "family"}, label="post hoc", test_type="Spearman of rank residuals", n=c3[i]["n"],
                    statistic="adjusted rho", value=am["adjusted"], raw_p=p_a,
                    raw_p_how=("recomputed correlation p: scipy.stats.spearmanr on the stored residual vectors (n - 2 degrees "
                               "of freedom, as rule F1 words it)"),
                    source_file=RV7,
                    source_field=f"recovered_counts.c3_comparisons[{i}].metrics.{meas}.residuals.{{{pa}, {pb}}}",
                    note=(f"Adjusted Fisher 95% interval [{cia[0]:+.3f}, {cia[1]:+.3f}] (SE 1.06/sqrt(n - 6)). For "
                          f"information: with n - 5 degrees of freedom the same rho gives p = {p_df:.4g}."))
            r["_extra"] = {"pairing": f"{pa} vs {pb}", "measure": meas, "adjusted": True, "p_with_n_minus_5_df": p_df}
            hd_rows.append(r)
    EXTRA["harmonized_rows"] = hd_rows

    # ---- F3: the other cells of RV14 and of RV15
    others, ctrl, rr = [], [], []
    for v in ("A", "B", "C"):
        a = jget(RV14, ["versions", v, "adjusted"])
        u = jget(RV14, ["versions", v, "unadjusted_on_the_same_types_and_cells"])
        for arm in ("pre", "post"):
            for k in ("k=1", "k=3"):
                others.append((v, arm, k, a[f"label_shuffle_{arm}"][k]["p"]))
            for k in ("k=1", "k=3", "k=5"):
                ctrl.append((v, arm, k, u[f"label_shuffle_{arm}"][k]["p"]))
        for k in ("k=1", "k=3", "k=5"):
            rr.append((v, k, a["random_rotation_post"][k]["p"]))
    failing = [f"{v} {k} {'before' if arm == 'pre' else 'after'} rotation (p = {p:.4f})" for v, arm, k, p in others if not p < ALPHA]
    new("E", category="Two-layer",
        description=("Layer 2 sensitivity on the primary pair (RV14), the other cells: mean S at k = 1 and k = 3, before and "
                     "after rotation, under versions A, B and C, each against its label-shuffle null"),
        **{"class": "pass rate"}, label="post hoc", test_type="Label permutation (12 cells)",
        statistic="cells with p < 0.05", cells=len(others), cells_passing=sum(1 for *_, p in others if p < ALPHA),
        source_file=RV14, source_field="versions.<A|B|C>.adjusted.label_shuffle_<pre|post>.<k=1|k=3>.p",
        note=("Not below 0.05: " + "; ".join(failing) + ". The same file also holds, for each version, the unadjusted "
              f"statistic on the same types and cells ({len(ctrl)} label-shuffle p-values, {sum(1 for *_, p in ctrl if p < ALPHA)} "
              f"below 0.05; those of A are the deposited run, those of B and C are one run) and a random-rotation null of "
              f"the post-rotation S ({len(rr)} p-values, {sum(1 for *_, p in rr if p < ALPHA)} below 0.05). p-values uncorrected."))
    cells15 = []
    for v in ("A", "B", "C"):
        for c in jget(RV15, ["all_18_cells_per_version_no_rule", v, "cells"]):
            for arm in ("pre", "post"):
                fam = (c["weighting"] == "W0_unscaled" and c["k"] == 5 and arm == "post")
                cells15.append((v, c["pair"], c["weighting"], c["k"], arm, c[f"p_{arm}"], fam))
    check("RV15: 108 cells in the three versions, 9 of them family rows",
          len(cells15) == 108 and sum(1 for c in cells15 if c[6]) == 9, f"{len(cells15)}")
    oth = [c for c in cells15 if not c[6]]
    new("E", category="Two-layer, basal ganglia",
        description=("Layer 2 sensitivity on the basal ganglia (RV15), the other cells: 3 pairs x 2 weightings x k = 1, 3, 5 x "
                     "before and after rotation under versions A, B and C, less the nine family cells"),
        **{"class": "pass rate"}, label="post hoc", test_type="Label permutation (99 cells)",
        statistic="cells with p < 0.05", cells=len(oth), cells_passing=sum(1 for c in oth if c[5] < ALPHA),
        source_file=RV15, source_field="all_18_cells_per_version_no_rule.<A|B|C>.cells[*].{p_pre, p_post}",
        note=(f"Largest p {max(c[5] for c in oth):.4g} (every one of the 108 p-values of the three versions is the floor "
              f"1/10,001). p-values uncorrected."))
    EXTRA["rv14_counts"] = {"adjusted_label_shuffle_p": 18, "adjusted_random_rotation_p": len(rr),
                            "unadjusted_same_cells_label_shuffle_p": len(ctrl)}
    EXTRA["rv15_counts"] = {"adjusted_p": len(cells15)}


# ---------------------------------------------------------------------------------------------------------------
# E, descriptive rows (F4)
# ---------------------------------------------------------------------------------------------------------------
L2_POST = REV + "l2_postsubmission_tests.csv"
RV1 = REV + "rv1_cellhint_ts_overlap.json"
L5A = REV + "l5a_pan_census_datasets.json"
RV5 = REV + "rv5_bg_counts_recovery.json"
G2 = "analysis/redteam/gate2/g2_cross_arm_concordance.json"
C3 = "analysis/redteam/gate2/c3_distinctiveness_control.json"


def l2row(test_id):
    rows = [r for r in cload(L2_POST) if r["id"] == test_id]
    assert len(rows) == 1, test_id
    return rows[0]


def build_E_descriptive():
    def from_l2(test_id, category, description):
        r = l2row(test_id)
        check(f"{test_id}: its result file exists", (ROOT / r["json"].split(";")[0].strip()).exists(), r["json"])
        new("E", category=category, description=description, **{"class": "descriptive"}, label="post hoc",
            test_type="Descriptive (no null)", statistic=r["statistic"], value=r["value"],
            source_file=r["json"],
            source_field=f"{r['value_source']} (as listed in {L2_POST}, row {test_id})",
            note=f"Stores {r['n_p_values_in_test']} p-values. Corrections rows citing it: {r['corrections_rows'] or 'none'}.")

    from_l2("V6", "Global coherence",
            "Within-atlas floors (V6): obs/null between two halves of one atlas, by the way the halves are drawn")
    from_l2("V7", "Ranking validation",
            "Donor-half stability of the per-type ranking (V7), per measure")
    from_l2("1e", "Simulation",
            "Simulation rerun with every replicate retained (1e): recovery of the planted ranking by cells per type")
    from_l2("1d", "Simulation",
            "Planted orderings on real Tabula Sapiens cells (1d): recovery of the planted ranking, per plant model and measure")
    from_l2("V4", "Simulation",
            "Planted orderings, mechanics (V4): PCA retention of the planted displacement and the full recovery table")

    nw = jget(RV17, ["new_corrected_pan_census_column"])
    old = jget(RV17, ["old_deposited_columns"])
    new("E", category="Cross-atlas",
        description=("Intraclass correlation of cell type in the Procrustes-residual ranking across the five human-mouse "
                     "comparisons (RV17; 1f with the corrected pan-Census column), with its bootstrap interval over types"),
        **{"class": "descriptive"}, label="post hoc", test_type="Descriptive (interval, no null)",
        n="17 types x 5 comparisons", statistic="ICC(type), REML, z scale",
        value=f"{nw['icc_type_z_scale']:.3f} [{nw['icc_ci95'][0]:.3f}, {nw['icc_ci95'][1]:.3f}]", source_file=RV17,
        source_field="new_corrected_pan_census_column.{icc_type_z_scale, icc_ci95}",
        note=(f"Full precision {nw['icc_type_z_scale']:.3e}. With the deposited pan-Census column: "
              f"{old['icc_type_z_scale']:.3f} [{old['icc_ci95'][0]:.3f}, {old['icc_ci95'][1]:.3f}]."))
    lo = nw["leave_one_atlas_out"]
    new("E", category="Cross-atlas",
        description=("Leave-one-comparison-out consensus (RV17): comparisons in which the consensus of the others ranks the "
                     "held-out comparison no better than the median single comparison"),
        **{"class": "descriptive"}, label="post hoc", test_type="Descriptive (count)", n=f"{lo['n_atlases']} comparisons",
        statistic="count", value=f"{lo['n_consensus_le_median']} of {lo['n_atlases']}", source_file=RV17,
        source_field="new_corrected_pan_census_column.leave_one_atlas_out.n_consensus_le_median",
        note=(f"Consensus beats the best single comparison in {lo['n_consensus_beats_best']} of {lo['n_atlases']}. With the "
              f"deposited column: {old['leave_one_atlas_out']['n_consensus_le_median']} of {old['leave_one_atlas_out']['n_atlases']}."))

    ri = jget(RV1, ["reading_rule_inputs"])
    new("E", category="Replication",
        description=("Overlap check (RV1): does the CellHint arm share a dataset, a donor or a cell with the Tabula Sapiens "
                     "dataset?"),
        **{"class": "descriptive"}, label="post hoc", test_type="Descriptive (counts)",
        statistic="shared datasets; shared donor_id; shared soma_joinid",
        value=(f"{int(ri['any_source_dataset_in_tabula_sapiens_collection'])}; {ri['n_shared_donor_id_cells_used_vs_ts_dataset']}; "
               f"{ri['n_shared_soma_joinid_cells_used_vs_ts_dataset']}"),
        source_file=RV1, source_field="reading_rule_inputs",
        note=f"Branch: {ri['branch']}.")
    rr = jget(L5A, ["reading_rule"])
    ov = jget(L5A, ["donor_overlap"])
    ds = jget(L5A, ["datasets"])
    new("E", category="Replication",
        description=("Overlap check (L5a): do the fifteen pan-Census datasets share a collection or a donor with the two "
                     "primary atlases, and are the used cells from normal tissue?"),
        **{"class": "descriptive"}, label="post hoc", test_type="Descriptive (counts)",
        statistic="datasets in a Tabula collection; used donors among the primary donors; share of used cells not normal (human, mouse)",
        value=(f"{0 if rr['none_of_the_15_datasets_in_a_tabula_collection'] else 'some'} of {ds['human'] + ds['mouse']}; "
               f"{len(ov['any_used_donor_among_any_primary_donor_either_species'])}; "
               f"{rr['share_not_normal_per_species']['human']:.3f}, {rr['share_not_normal_per_species']['mouse']:.3f}"),
        source_file=L5A, source_field="reading_rule; donor_overlap",
        note=f"'Share neither original atlas' stays: {rr['share_neither_original_atlas_stays']}.")
    gs = jget(RV5, ["gate_summary", "amended_gate"])
    new("E", category="Two-layer, basal ganglia",
        description=("Counts recovery (RV5): integer counts recovered from the basal-ganglia matrix as distributed, with the "
                     "gate as amended"),
        **{"class": "descriptive"}, label="post hoc", test_type="Descriptive (gate on data recovery)",
        n=f"{jget(RV5, ['gate', 'nuclei']):,} nuclei",
        statistic="nuclei recovered exactly; stored values not reproduced; nuclei dropped",
        value=f"{gs['i_a']['nuclei_passing']:,} of {gs['i_a']['of']:,}; {gs['i_b']['values_not_reproduced_on_read_back']}; {gs['nuclei_dropped']}",
        source_file=RV5, source_field="gate_summary.amended_gate",
        note=f"Gate passes: {gs['passes']}. No manuscript claim is read from RV5.")

    # S16 Table, part 1: the cortex designs (Gate 2 values, which RV7 found to be log1p CP10K of counts)
    g2d = jget(G2, ["designs"])
    c3d = jget(C3, ["designs"])
    n_corr = 0
    parts = []
    for dn, label in (("rhesus_trio", "rhesus trio"), ("marmoset_trio", "marmoset trio"), ("no_shared_arm", "no shared arm")):
        ncomp = len(g2d[dn]["comparisons"])
        check(f"G2/C3 {dn}: the same number of comparisons", ncomp == len(c3d[dn]["comparisons"]))
        n_corr += ncomp * 6 * 2
        if "median_over_pairings" in g2d[dn]:
            m, a = g2d[dn]["median_over_pairings"], c3d[dn]["median_over_pairings"]
            parts.append(f"{label} ({g2d[dn]['n_types']} types, {ncomp} pairings), design median unadjusted / adjusted: "
                         + ", ".join(f"{k} {m[k]:.3f} / {a[k]['adjusted']:.3f}" for k in m))
        else:
            comp = g2d[dn]["comparisons"][0]
            cm = c3d[dn]["comparisons"][0]["metrics"]
            parts.append(f"{label} ({g2d[dn]['n_types']} types, one comparison), unadjusted / adjusted: "
                         + ", ".join(f"{k} {comp['concordance'][k]['rho']:.3f} / {cm[k]['adjusted']:.3f}" for k in comp["concordance"]))
    new("E", category="Harmonized design",
        description=("Harmonized-design agreement in the cortex series (S16 Table; G2 and C3 of Gate 2): Spearman correlation "
                     "of two species pairs' per-type values, six measures, unadjusted and adjusted, tabulated with intervals"),
        **{"class": "descriptive"}, label="post hoc", test_type="Descriptive (correlations tabulated with intervals)",
        statistic="rho per pairing and measure", value="; ".join(parts), source_file=f"{G2}; {C3}",
        source_field="designs.<design>.comparisons[*].concordance / .metrics.<measure>.adjusted; designs.<design>.median_over_pairings",
        note=(f"{n_corr} correlations (7 comparisons x 6 measures x unadjusted and adjusted), none with a stored p. They are "
              f"rule-F1 tests only if the text reads an interval against zero; see RESULTS_brief8.md, Borderline."))
    EXTRA["s16_cortex_correlations"] = n_corr
    # S16 Table, part 2: the other three measures in the basal ganglia (RV7)
    med = jget(RV7, ["side_by_side_design_medians"])
    other = ["spearman_dist", "euclidean", "pearson_dist_specificity"]
    new("E", category="Harmonized design",
        description=("Harmonized-design agreement in the basal ganglia for the other measures (S16 Table; RV7): rank-correlation "
                     "distance, Euclidean distance and specificity-centred correlation distance, three pairings, unadjusted "
                     "and adjusted, tabulated with intervals"),
        **{"class": "descriptive"}, label="post hoc", test_type="Descriptive (correlations tabulated with intervals)", n=50,
        statistic="design median rho, unadjusted / adjusted",
        value="; ".join(f"{k} {med[k]['new_unadjusted']:.3f} / {med[k]['new_adjusted']:.3f}" for k in other), source_file=RV7,
        source_field="recovered_counts.g2_comparisons[*].concordance.<measure>; recovered_counts.c3_comparisons[*].metrics.<measure>.adjusted",
        note=("18 correlations (3 pairings x 3 measures x unadjusted and adjusted); per-type vectors and residuals are stored, "
              "so their rule-F1 p-values can be computed if the text reads them against zero."))
    # G3, the values other than the family row
    ss = jget(G3, ["same_species"])
    cs = jget(G3, ["cross_species", "spaces"])
    vals, ps = [], []
    for key, label in (("ts_vs_cellhint", "Tabula Sapiens against CellHint"), ("tms_vs_sun2023", "Tabula Muris Senis against Sun2023")):
        b = ss[key]
        vals.append(f"{label} ({b['n_types']} types): composition-matched {b['composition_matched']['obs_null']:.3f}, unweighted "
                    f"{b['unweighted_shared_tissue']['obs_null']:.3f}, cross-species on the same types {b['cross_species_on_same_types']['obs_null']:.3f}")
        ps += [b[k]["p_value"] for k in ("composition_matched", "unweighted_shared_tissue", "cross_species_on_same_types")]
    ps += [cs["log1p_cp10k"]["unweighted_shared_tissue"]["p_value"], cs["log2_cpm1"]["composition_matched"]["p_value"],
           cs["log2_cpm1"]["unweighted_shared_tissue"]["p_value"]]
    check("G3: nine p-values beside the family row", len(ps) == 9)
    new("E", category="Global coherence",
        description=("Same-species composition-matched values of G3 (obs/null between two atlases of one species with tissue "
                     "composition matched), and its other fits"),
        **{"class": "descriptive"}, label="post hoc", test_type="Descriptive in the classification (each value has a permutation null)",
        statistic="obs/null", value="; ".join(vals), source_file=G3,
        source_field="same_species.{ts_vs_cellhint, tms_vs_sun2023}.{composition_matched, unweighted_shared_tissue, cross_species_on_same_types}",
        note=(f"The file stores nine permutation p-values beside the family row's (six same-species and matched-type fits; the "
              f"unweighted log1p fit; the two log2 fits): {sum(1 for p in ps if is_floor(p, 10000))} at the floor 1/10,001, "
              f"largest {max(ps):.4g}. Classed descriptive by the classification; see RESULTS_brief8.md, Borderline."))
    EXTRA["g3_other_p"] = ps


# ===============================================================================================================
# Part 1 of the table: the 64 submitted rows, in their order
# ===============================================================================================================
S13_NAMES = ["id", "category", "description", "test_type", "n", "statistic", "value", "raw_p", "bonferroni_p", "status",
             "figure_table"]
NOT_FAMILY_SUBMITTED = {"T03": "pass rate", "T04": "pass rate", "T09": "pass rate", "T10": "pass rate", "T18": "pass rate",
                        "T62": "descriptive", "T63": "descriptive", "T64": "descriptive", "T65": "descriptive"}
PASS_RATE_SUBMITTED = {  # id: (cells, cells passing, the printed text the two numbers are read from)
    "T03": (100, 100, "100/100 sig"), "T04": (35, 35, "35/35 < 1.0"), "T09": (100, 100, "all p < 0.01 (100/100)"),
    "T10": (100, 100, "all p < 0.01 (100/100)"), "T18": (24, 20, "20/24 sig")}


def read_s13():
    import openpyxl
    _note_file(S13_XLSX)
    ws = openpyxl.load_workbook(ROOT / S13_XLSX)["S13 Table"]
    out, footnote = [], None
    for i, r in enumerate(ws.iter_rows(values_only=True)):
        if i == 0 or r[0] is None:
            continue
        if isinstance(r[0], str) and len(r[0]) == 3 and r[0][0] == "T" and r[0][1:].isdigit():
            out.append(dict(zip(S13_NAMES, r[:len(S13_NAMES)])))
        else:
            footnote = str(r[0])
    return out, footnote


def printed(v):
    """A cell of the submitted table as text."""
    if v is None:
        return ""
    if isinstance(v, float):
        return repr(v)
    return str(v)


def agrees(stored, cell):
    """Does a stored number round to the value printed in the submitted table? Returns (True/False/None, how)."""
    if stored is None:
        return None, "no stored number"
    if isinstance(cell, (int, float)):
        s = repr(float(cell))
        if "e" in s:
            mant = s.split("e")[0].replace("-", "").replace(".", "")
            sig = len(mant.rstrip("0")) or 1
            sig = max(sig, len(mant) if "." in s.split("e")[0] else 1)
            ok = float(f"{stored:.{sig - 1}e}") == float(cell)
            return ok, f"{sig} significant digits"
        d = len(s.split(".")[1]) if "." in s else 0
        ok = abs(stored - float(cell)) <= 0.5 * 10 ** (-d) * (1 + 1e-9)
        return ok, f"{d} decimals"
    t = str(cell).strip()
    if t.startswith("<"):
        bound = float(t[1:].strip())
        return stored < bound, f"below the printed bound {bound:g}"
    try:
        return agrees(stored, float(t))
    except ValueError:
        return None, "printed as text"


def locate(src, which):
    """Read one stored number through a locator of SOURCES_T / SOURCES_B."""
    loc = src.get(which)
    if loc is None:
        return None
    if isinstance(loc, (int, float)):
        return loc
    f = loc.get("file", src["file"])
    if "path" in loc:
        v = jget(f, loc["path"])
    elif "where" in loc:
        v = cget(f, loc["where"], loc["column"])
    elif "row_index" in loc:
        v = cload(f)[loc["row_index"]][loc["column"]]
    elif "line" in loc:
        _note_file(f)
        line = (ROOT / f).read_text(encoding="utf-8").split("\n")[loc["line"] - 1]
        v = re.search(loc["regex"], line).group(1)
    else:
        raise ValueError(loc)
    if isinstance(v, str):
        v = float(v)
    return v


def loc_text(src, which):
    loc = src.get(which)
    if loc is None or isinstance(loc, (int, float)):
        return ""
    if "path" in loc:
        return fld(loc["path"])
    if "where" in loc:
        return "row[" + ", ".join(f"{k}={v}" for k, v in loc["where"].items()) + f"].{loc['column']}"
    if "line" in loc:
        return f"line {loc['line']}"
    return f"row {loc['row_index']}.{loc['column']}"


def t60_vectors():
    """T60: Smart-seq2 fraction of the mouse cells per type against the residual rank (two deposited per-type tables)."""
    a, b = "output/phase2/sensitivity/smartseq2/protocol_breakdown.csv", "output/phase2/sensitivity/smartseq2/rigidity_comparison.csv"
    fr = {r["cell_type"]: float(r["fraction_smartseq2"]) for r in cload(a)}
    rk = {r["cell_type"]: float(r["rank"]) for r in cload(b)}
    types = sorted(fr)
    assert types == sorted(rk) and len(types) == 35
    return [fr[t] for t in types], [rk[t] for t in types], f"{a}: fraction_smartseq2; {b}: rank"


def t61_vectors():
    """T61: Smart-seq2 fraction of the human cells per type (brief 3 lookup L3a) against the residual rank."""
    a, b = REV + "l3a_primary_cells_per_type.csv", "output/phase2/scaled_35types/residuals_ranked.csv"
    fr = {}
    for r in cload(a):
        if r["species"] != "human":
            continue
        ss2 = 0
        for part in r["assays"].split(";"):
            name, cnt = part.strip().rsplit("=", 1)
            if name.strip() == "Smart-seq2":
                ss2 = int(cnt)
        fr[r["cell_type"]] = ss2 / int(r["cells"])
    rk = {r["cell_type"]: float(r["rank"]) for r in cload(b)}
    types = sorted(fr)
    assert types == sorted(rk) and len(types) == 35
    return [fr[t] for t in types], [rk[t] for t in types], f"{a}: Smart-seq2 cells / cells, human rows; {b}: rank"


VECTORS = {"t60": t60_vectors, "t61": t61_vectors}


def subtests(src):
    """The sub-test p-values of T44, T47 and T48, checked against what the submitted footnote prints."""
    sp = src["subtests"]
    if sp["kind"] == "csv":
        rows = [r for r in cload(src["file"]) if all(r[k] == v for k, v in sp["where"].items())]
        ps = [float(r[sp["p_column"]]) for r in rows]
        st = [float(r[sp["stat_column"]]) for r in rows] if "stat_column" in sp else []
    else:
        rows = jget(src["file"], sp["path"])
        ps = [float(r[sp["p_key"]]) for r in rows]
        st = [float(r[sp["stat_key"]]) for r in rows]
    ok = len(ps) == sp["expect_n"]
    if "printed_sorted" in sp:
        ok = ok and [round(x, 3) for x in sorted(ps)] == sp["printed_sorted"]
    if "all_p_above" in sp:
        ok = ok and min(ps) > sp["all_p_above"] and max(abs(x) for x in st) < sp["all_abs_stat_below"]
    if "best_index" in sp:
        b = rows[sp["best_index"]]
        ok = (ok and min(ps) == float(b[sp["p_key"]]) and round(float(b[sp["p_key"]]), 3) == sp["best_p_printed"]
              and round(float(b[sp["q_key"]]), 3) == sp["best_q_printed"] and round(float(b[sp["stat_key"]]), 3) == sp["best_stat_printed"])
    return ps, ok


SUBMITTED = []
STOP3 = []           # stop point 3: submitted family rows whose stored raw p differs from the table's
NOT_LOCATED = []
NO_SCALAR = []          # submitted family rows whose value no tracked file stores as a number


def build_submitted():
    rows, footnote = read_s13()
    check("S13: 64 rows", len(rows) == 64, str(len(rows)))
    fam_printed = [r for r in rows if printed(r["bonferroni_p"]) != "—"]
    check("S13: 55 rows carry a corrected p (no em-dash)", len(fam_printed) == 55, str(len(fam_printed)))
    check("S13: the nine rows with an em-dash are the nine the footnote names",
          sorted(r["id"] for r in rows if printed(r["bonferroni_p"]) == "—") == sorted(NOT_FAMILY_SUBMITTED))
    EXTRA["s13_footnote"] = footnote
    for r in rows:
        tid = r["id"]
        cls = NOT_FAMILY_SUBMITTED.get(tid, "family")
        row = dict(number=tid, block="", category=r["category"], description=r["description"], status="unchanged",
                   label="", test_type=r["test_type"], n=printed(r["n"]), statistic=printed(r["statistic"]),
                   value=r["value"] if isinstance(r["value"], (int, float)) else printed(r["value"]),
                   submitted_value=printed(r["value"]), submitted_raw_p=printed(r["raw_p"]),
                   submitted_corrected_p_k55=printed(r["bonferroni_p"]),
                   note=f"Status in the submitted table: {r['status']}; shown in: {printed(r['figure_table'])}.")
        row["class"] = cls
        if cls == "pass rate":
            cells, npass, text = PASS_RATE_SUBMITTED[tid]
            check(f"{tid}: the pass rate is read from the printed text", printed(r["raw_p"]) == text, printed(r["raw_p"]))
            row.update(cells=cells, cells_passing=npass)
        elif cls == "family":
            src = SOURCES_T.get(tid)
            p_cell = r["raw_p"]
            if src is None:
                # no stored result located: the printed value is carried
                NOT_LOCATED.append(tid)
                if isinstance(p_cell, (int, float)):
                    row.update(raw_p=float(p_cell), raw_p_how="as printed in the submitted table (stored result not located)")
                    row["_p_exact"] = Fraction(repr(float(p_cell)))
                elif str(p_cell).strip().startswith("<"):
                    b = float(str(p_cell).strip()[1:])
                    row.update(raw_p=b, raw_p_bound="<", raw_p_how="bound as printed in the submitted table (stored result not located)")
                    row["_p_exact"] = Fraction(str(p_cell).strip()[1:].strip())
                row["submitted_raw_p_reproduced"] = "stored result not located"
            elif "subtests" in src:
                ps_all, ok = subtests(src)
                check(f"{tid}: the sub-test p-values are the ones the submitted footnote describes", ok, str(sorted(ps_all))[:200])
                row.update(source_file=src["file"], source_field=f"{len(ps_all)} sub-test p-values", raw_p_how=src["how"],
                           raw_p=min(ps_all), submitted_raw_p_stored=min(ps_all),
                           submitted_raw_p_reproduced=("yes" if ok else "NO") + f" (all {len(ps_all)} sub-test p-values)")
                if not ok:
                    STOP3.append({"row": tid, "stored_raw_p": sorted(ps_all), "printed_raw_p": printed(p_cell), "source": src["file"],
                                  "field": "sub-tests"})
                row["note"] += " " + src["note"]
                row["_extra"] = {"sub_test_p_values": sorted(ps_all)}
            elif "vectors" in src:
                x, y, where = VECTORS[src["vectors"]]()
                rho, pv = corr_p_vectors(x, y)
                ok_s, _ = agrees(rho, r["value"])
                ok_p, how_p = agrees(pv, p_cell)
                check(f"{tid}: the correlation recomputed from the per-type tables rounds to the printed value and p", ok_s and ok_p,
                      f"{rho}, {pv}")
                row.update(source_file=src["file"], source_field=where, raw_p_how=src["how"], value=rho, raw_p=pv,
                           submitted_raw_p_stored="",
                           submitted_raw_p_reproduced=f"no stored number; recomputed from per-type tables: {'yes' if ok_p else 'NO'} ({how_p})")
                NO_SCALAR.append({"row": tid, "recomputed_value": rho, "recomputed_raw_p": pv, "printed_value": printed(r["value"]),
                                  "printed_raw_p": printed(p_cell), "per_type_tables": where})
                row["note"] += " " + src["note"]
            else:
                ps = locate(src, "p")
                ss = locate(src, "stat")
                row.update(source_file=src["file"], source_field=loc_text(src, "p") or loc_text(src, "stat"),
                           raw_p_how=src["how"])
                if ss is not None:
                    ok_s, how_s = agrees(ss, r["value"])
                    check(f"{tid}: the stored statistic rounds to the printed value", ok_s is not False,
                          f"stored {ss!r}, printed {printed(r['value'])} ({how_s})")
                    if ok_s:
                        row["value"] = ss
                if ps is not None:
                    row["submitted_raw_p_stored"] = ps
                    ok_p, how_p = agrees(ps, p_cell)
                    if src.get("p_printed_as"):
                        ok_p, how_p = src["p_printed_as"](ps), "special form of the printed p"
                    row["submitted_raw_p_reproduced"] = {True: "yes", False: "NO", None: "printed as text"}[ok_p] + f" ({how_p})"
                    if ok_p is False:
                        STOP3.append({"row": tid, "stored_raw_p": ps, "printed_raw_p": printed(p_cell), "source": src["file"],
                                      "field": loc_text(src, "p")})
                    row["raw_p"] = ps
                    n_perm = src.get("n_perm")
                    if n_perm and is_floor(ps, n_perm):
                        row["raw_p_bound"] = "<="
                        row["_p_exact"] = Fraction(1, n_perm + 1)
                        row["raw_p_how"] = src["how"].replace("stored ", "stored ", 1) + (
                            f", at the floor 1/{n_perm + 1:,} (no permuted value reaches the observed one): a bound")
                else:
                    row["submitted_raw_p_reproduced"] = "no single p (see note)"
                if src.get("raw_p_override") is not None:
                    row["raw_p"], row["raw_p_bound"] = src["raw_p_override"]
                if src.get("note"):
                    row["note"] += " " + src["note"]
        SUBMITTED.append(row)
    by = {r["number"]: r for r in SUBMITTED}
    return by


# ---------------------------------------------------------------------------------------------------------------
# A. Submitted family rows that take corrected values (F5)
# ---------------------------------------------------------------------------------------------------------------
RV8 = REV + "rv8_andrews_rebuild.json"
RV9 = REV + "rv9_hca_mca_rebuild.json"
RV11 = REV + "rv11_mouse_lemur_rebuild.json"
RV13 = REV + "rv13_precision_vs_shift_corrected.json"
RV19 = REV + "rv19_exact_p_six_landmarks.json"
V8 = "analysis/redteam/gate1/followup/v8_matched_n_reruns.json"


def correct(by, tid, **kw):
    r = by[tid]
    r["status"] = "corrected"
    r["block"] = "A"
    note = kw.pop("note", "")
    r["raw_p_bound"] = ""          # the bound and the exact fraction of the submitted value do not carry over
    r.pop("_p_exact", None)
    r.update(kw)
    r["note"] = (r["note"] + " " + note).strip()
    return r


def exact_row(test_key):
    t = jget(RV19, ["tests", test_key])
    e = t["exact"]
    cnt = e["at_or_below_the_observed_identity_included"]
    check(f"RV19 {test_key}: exact p = count / 720", abs(e["exact_p"] - cnt / 720) < 1e-15 and e["relabelings"] == 720)
    return t, cnt


def build_A(by):
    # T13: mouse lemur, corrected (RV11)
    c = jget(RV11, ["corrected"])
    d = jget(RV11, ["deposited"])
    correct(by, "T13", n=c["n_types"], value=c["obs_null_ratio"], raw_p=c["p_value"],
            raw_p_bound="<=" if is_floor(c["p_value"], c["n_permutations"]) else "",
            raw_p_how=perm_how(c["p_value"], c["n_permutations"]), source_file=RV11, source_field="corrected.p_value",
            _p_exact=Fraction(1, c["n_permutations"] + 1),
            note=(f"Corrected by RV11 (counts from raw.X, normalized once): obs/null {c['obs_null_ratio']:.5f}; the deposited run "
                  f"read a matrix that is not counts."))
    # T16: the S4 Fig control of scripts/09 (0.607), exact p of RV19 (d)
    t, cnt = exact_row("d_s4_control")
    check("RV19 (d): gate passed", jget(RV19, ["verdicts", "d_s4_control", "gate_passed"]) is True)
    correct(by, "T16", value=t["as_the_script_defines_it"]["obs_null_stored"], raw_p=cnt / 720,
            raw_p_how=f"exact p: {cnt} of the 720 relabelings of six landmarks at or below the observed distance, the identity included (RV19 d)",
            source_file=RV19, source_field="tests.d_s4_control.exact.exact_p", _p_exact=Fraction(cnt, 720),
            note=(f"obs/null is unchanged (kept as the deposited script defines it; {t['exact']['null_median_of_the_720']:.4f} is the "
                  f"exact null median). Only the p changes: the stored p of 10,000 random draws is replaced by the exact p."))
    # T17: Tabula Sapiens against Tabula Muris Senis on the same six types (0.317), exact p of RV19 (c)
    t, cnt = exact_row("c_scripts09")
    check("RV19 (c, scripts/04 as read by scripts/09): gate passed", jget(RV19, ["verdicts", "c_scripts09", "gate_passed"]) is True)
    correct(by, "T17", value=t["as_the_script_defines_it"]["obs_null_stored"], raw_p=cnt / 720,
            raw_p_how=f"exact p: {cnt} of the 720 relabelings of six landmarks at or below the observed distance, the identity included (RV19 c)",
            source_file=RV19, source_field="tests.c_scripts09.exact.exact_p", _p_exact=Fraction(cnt, 720),
            note="obs/null is unchanged (kept as the deposited script defines it). Only the p changes: the exact p replaces the stored p of 10,000 random draws.")
    # T22: pan-Census, corrected (RV10)
    s3 = jget(RV10, ["step3_corrected"])
    pt = s3["permutation_test"]
    correct(by, "T22", n=s3["n_cell_types"], value=pt["obs_null_ratio"], raw_p=pt["p_value"],
            raw_p_bound="<=" if is_floor(pt["p_value"], pt["n_permutations"]) else "",
            raw_p_how=perm_how(pt["p_value"], pt["n_permutations"]), source_file=RV10,
            source_field="step3_corrected.permutation_test.p_value", _p_exact=Fraction(1, pt["n_permutations"] + 1),
            note=(f"Corrected by RV10 (the same cells, counts taken from the raw matrix, normalized once): obs/null "
                  f"{pt['obs_null_ratio']:.5f} (deposited {jget(RV10, ['deposited', 'obs_null_ratio']):.5f})."))
    # T23: Andrews, corrected (RV8), exact p of RV19 (a)
    c = jget(RV8, ["corrected"])
    t, cnt = exact_row("a_andrews")
    check("RV19 (a): gate passed", jget(RV19, ["verdicts", "a_andrews", "gate_passed"]) is True)
    check("RV19 (a) reads RV8's corrected value", t["as_the_script_defines_it"]["obs_null_stored"] == c["obs_null_ratio"])
    correct(by, "T23", description="Andrews liver replication on six types (corrected: cells selected by id)", n=c["n_types"],
            value=c["obs_null_ratio"], raw_p=cnt / 720,
            raw_p_how=f"exact p: {cnt} of the 720 relabelings of six landmarks at or below the observed distance, the identity included (RV19 a)",
            source_file=RV19, source_field="tests.a_andrews.exact.exact_p", _p_exact=Fraction(cnt, 720),
            note=(f"Described in the submitted table as 'Andrews liver non-replication'. Corrected by RV8 (cells selected by id): "
                  f"obs/null {c['obs_null_ratio']:.5f}; the stored p of RV8's 10,000 draws is {c['p_value']:.4f} "
                  f"({c['permuted_distances_at_or_below_observed']} draws at or below the observed distance); the exact p replaces it."))
    # T24: MCA x HCA, corrected (RV9)
    c = jget(RV9, ["step4", "mca_x_hca", "corrected"])
    correct(by, "T24", description="MCA × HCA replication (17 types) (corrected: human cells selected by id)", n=c["n_types"],
            value=c["obs_null_ratio"], raw_p=c["p_value"], raw_p_bound="<=" if is_floor(c["p_value"], 10000) else "",
            raw_p_how=perm_how(c["p_value"], 10000), source_file=RV9, source_field="step4.mca_x_hca.corrected.p_value",
            _p_exact=Fraction(1, 10001),
            note=(f"Described in the submitted table as 'MCA × HCA non-replication (17 types)'. Corrected by RV9: obs/null "
                  f"{c['obs_null_ratio']:.5f}. The same block stores the script's own ranking correlation with the 35-type primary "
                  f"(rho = {c['ranking_rho']:.3f}, p = {c['ranking_p']:.3f}), which has no row; see RESULTS_brief8.md, Borderline."))
    # T25, T26: ranking correlations at matched n (V8): per-type vectors stored
    for tid, key, repfile, col in (("T25", "Sun2023", "output/validation/sun2023_replication_expanded/ranking_comparison.csv", "sun2023_residual"),
                                   ("T26", "PanSci", "output/validation/pansci_replication/ranking_comparison.csv", "pansci_residual")):
        b = jget(V8, ["rows", key])
        rep = {r["cell_type"]: float(r[col]) for r in cload(repfile)}
        types = list(rep)                       # V8: pri.loc[rep.index], rep
        check(f"{tid}: the matched types are the replication's types", sorted(types) == sorted(b["primary_matched_n_residuals"]) and len(types) == b["n"])
        rho, p = corr_p_vectors([b["primary_matched_n_residuals"][t] for t in types], [rep[t] for t in types])
        check(f"{tid}: spearmanr on the stored vectors returns V8's stored matched-n rho", round(rho, 3) == b["matched_n_rho"], f"{rho} vs {b['matched_n_rho']}")
        check(f"{tid}: kind (3a) = kind (3b)", abs(p - corr_p_rho_n(rho, b["n"])) < 1e-12)
        ci = b["matched_n_ci95"]
        correct(by, tid, n=b["n"], value=rho, raw_p=p,
                raw_p_how="recomputed correlation p: scipy.stats.spearmanr on the stored per-type vectors",
                source_file=f"{V8}; {repfile}", source_field=f"rows.{key}.primary_matched_n_residuals; column {col}",
                note=(f"Matched-n value of V8 (the primary re-fitted on the {b['n']} matched types): rho {rho:+.4f}, Fisher 95% interval "
                      f"[{ci[0]:+.3f}, {ci[1]:+.3f}]. The submitted value ({b['projected_rho']:+.3f}) ranked the primary by projection "
                      f"from the 35-type fit."))
    by["T27"]["note"] += " Already at matched n (the deposited level-0 rerun, which V8 reproduces); unchanged."
    # T28: pan-Census ranking correlation at matched n, corrected residuals (RV10)
    b = jget(RV10, ["step4_ranking_at_matched_n_as_V8", "corrected"])
    rep = s3["per_type_residuals"]
    types = sorted(rep)
    check("T28: the 22 types of the two vectors agree", types == sorted(b["primary_matched_n_residuals"]) and len(types) == b["n"])
    rho, p = corr_p_vectors([b["primary_matched_n_residuals"][t] for t in types], [rep[t] for t in types])
    check("T28: spearmanr on the stored vectors returns the stored matched-n rho", abs(rho - b["matched_n_rho"]) < 1e-12, f"{rho} vs {b['matched_n_rho']}")
    check("T28: kind (3a) = kind (3b)", abs(p - corr_p_rho_n(rho, b["n"])) < 1e-12)
    ci = b["matched_n_ci95_fisher"]
    correct(by, "T28", n=b["n"], value=rho, raw_p=p,
            raw_p_how="recomputed correlation p: scipy.stats.spearmanr on the stored per-type vectors",
            source_file=RV10,
            source_field="step4_ranking_at_matched_n_as_V8.corrected.primary_matched_n_residuals; step3_corrected.per_type_residuals",
            note=(f"Corrected matched-n value of RV10: rho {rho:+.4f}, Fisher 95% interval [{ci[0]:+.3f}, {ci[1]:+.3f}]. The submitted "
                  f"value ranked the primary by projection and used the deposited pan-Census residuals."))
    # T59: RV13
    b = jget(RV13, ["rv13"])
    check("T59: RV13's stored p is the p spearmanr gives for its rho and n", abs(b["p"] - corr_p_rho_n(b["rho"], b["n"])) < 1e-12)
    ci = b["fisher_ci95"]
    correct(by, "T59", n=b["n"], value=b["rho"], raw_p=b["p"], raw_p_how="stored p (scipy.stats.spearmanr, two-sided)",
            source_file=RV13, source_field="rv13.p",
            note=(f"RV13 (RV3's matched-n definition with the corrected pan-Census and mouse lemur columns): rho {b['rho']:+.4f}, "
                  f"Fisher 95% interval [{ci[0]:+.3f}, {ci[1]:+.3f}]."))
    by["T67"]["note"] += " One cell of the Ward sweep (the Ward pass-rate row of block D); unchanged."
    for tid in ("T51", "T52"):
        by[tid]["label"] = "performed, not reported"
        by[tid]["status"] = "unchanged (relabelled)"
        by[tid]["note"] += " Stays in the family (F5), relabelled 'performed, not reported'."


# ---------------------------------------------------------------------------------------------------------------
# Where the stored result of each submitted family row lives. Located by a read-only pass over the tracked files
# (IMPLEMENTATION_NOTES_brief8.md); every locator is evaluated below and compared with the printed table.
# 'how' says what kind of p the producing script stored; 'script' is the producer (path:lines).
# ---------------------------------------------------------------------------------------------------------------
SOURCES_T = {
    "T01": {"file": "analysis/permutation_1M/results_1M.json", "stat": {"path": ["obs_null_ratio"]}, "p": {"path": ["p_value"]}, "n_perm": 1000000, "how": "stored permutation p (1,000,000 permutations)", "script": "scripts/permutation_1M.py:131-137", "note": 'The 1,000,000-permutation run. A 10,000-permutation run of the same test is stored as well (obs/null 0.52220).'},
    "T02": {"file": "output/validation/lineage_stratified/lineage_stratified_results.json", "stat": {"path": ["stratified_null", "obs_null_ratio"]}, "p": {"path": ["stratified_null", "p_value"]}, "n_perm": 10000, "how": "stored permutation p (10,000 permutations)", "script": "scripts/test_lineage_stratified_permutation.py:185-196"},
    "T05": {"file": "analysis/independent_pca_sensitivity/independent_pca_results.json", "stat": {"path": ["permutation_test", "obs_null_ratio"]}, "p": {"path": ["permutation_test", "p_value"]}, "n_perm": 1000000, "how": "stored permutation p (1,000,000 permutations)", "script": "scripts/permutation_1M_independent_pca.py:111-117"},
    "T06": {"file": "analysis/independent_pca_sensitivity/independent_pca_results.json", "stat": {"path": ["comparison_to_joint_pca", "spearman_rho"]}, "p": {"path": ["comparison_to_joint_pca", "spearman_p"]}, "how": "stored p (scipy.stats.spearmanr, two-sided)", "script": "analysis/independent_pca_sensitivity/run_independent_pca.py:435"},
    "T07": {"file": "analysis/mantel_test/mantel_results.json", "stat": {"path": ["pearson_r"]}, "p": {"path": ["pearson_p"]}, "n_perm": 10000, "how": "stored Mantel permutation p (10,000 permutations)", "script": "scripts/09_mantel_test.py:27-87", "note": "The submitted table prints this raw p as '< 0.001' and its corrected p as '< 0.055'. The stored p is the floor of the 10,000 permutations, 1/10,001, the value other rows print as 0.0001."},
    "T08": {"file": "analysis/mantel_test/mantel_results.json", "stat": {"path": ["spearman_r"]}, "p": {"path": ["spearman_p"]}, "n_perm": 10000, "how": "stored Mantel permutation p (10,000 permutations)", "script": "scripts/09_mantel_test.py:27-87", "note": "The submitted table prints this raw p as '< 0.001' and its corrected p as '< 0.055'. The stored p is the floor of the 10,000 permutations, 1/10,001, the value other rows print as 0.0001."},
    "T11": {"file": "analysis/donor_split/donor_split_shared_pca_results.json", "stat": {"path": ["delta", "median"]}, "how": "no p-value (see note)", "script": "scripts/42_donor_split_shared_pca.py:398", "note": 'No p in the submitted table (a resampling interval). Stored: median delta 0.15884, 2.5th to 97.5th percentile [0.10032, 0.21801], positive in 100 of 100 splits. The same file also stores a paired t-test p and a Wilcoxon p of the delta over the 100 splits (4.7e-68, 3.9e-18), which the paper does not use.'},
    "T12": {"file": "output/macaque_pipeline/reconstruction_qu12_results.json", "stat": {"path": ["permutation_test", "obs_null_ratio_median"]}, "p": {"path": ["permutation_test", "p_value"]}, "n_perm": 10000, "how": "stored permutation p (10,000 permutations)", "script": "analysis/macaque/reconstruct_qu12_and_hm_control.py:140-147"},
    "T13": {"file": "analysis/mouse_lemur/procrustes_results.json", "stat": {"path": ["permutation_test", "obs_null_ratio"]}, "p": {"path": ["permutation_test", "p_value"]}, "n_perm": 10000, "how": "stored permutation p (10,000 permutations)", "script": "analysis/mouse_lemur/01_run_pipeline.py:290-294"},
    "T14": {"file": "output/macaque_pipeline/m1_close_table1_summary.json", "stat": {"file": "output/macaque_pipeline/reconstruction_qu7_D1_results.json", "path": ["permutation_test", "obs_null_ratio_median"]}, "p": {"path": ["no_immune_sensitivity_n7_D1", "p_value"]}, "n_perm": 10000, "how": "stored permutation p (10,000 permutations)", "script": "analysis/macaque/reconstruct_qu_pipeline.py:246-250", "note": "Two stored values exist for this p: 0.012799 (128/10,001) in m1_close_table1_summary.json, which its own note calls canonical and which the printed 0.013 reproduces, and 0.012499 (125/10,001) in the producer's results file reconstruction_qu7_D1_results.json, which that note says it supersedes. The first is used."},
    "T15": {"file": "output/macaque_pipeline/m1_close_table1_summary.json", "stat": {"path": ["spearman_ranking_correlation", "rho"]}, "p": {"path": ["spearman_ranking_correlation", "p_value"]}, "how": "stored p (scipy.stats.spearmanr, two-sided)", "script": "analysis/macaque/m1_close_summary.py:64"},
    "T16": {"file": "output/phase2/negative_control_v2/negctrl_v2_results.json", "stat": {"file": "output/phase2/negative_control_v2/comparison_3way.csv", "where": {"comparison": "Human vs Human v2 (adult-only)"}, "column": "obs_to_null_ratio"}, "p": {"path": ["permutation_test", "p_value"]}, "n_perm": 10000, "how": "stored permutation p (10,000 permutations)", "script": "scripts/09_negative_control_v2.py:531"},
    "T17": {"file": "output/phase2/procrustes_results.json", "stat": {"file": "output/phase2/negative_control_v2/comparison_3way.csv", "where": {"comparison": "Human vs Mouse"}, "column": "obs_to_null_ratio"}, "p": {"path": ["permutation_test", "p_value"]}, "n_perm": 10000, "how": "stored permutation p (10,000 permutations)", "script": "scripts/04_procrustes_analysis.py:174"},
    "T19": {"file": "output/validation/sun2023_replication_expanded/sun2023_expanded.json", "stat": {"path": ["procrustes", "obs_null_ratio"]}, "p": {"path": ["procrustes", "p_value"]}, "n_perm": 10000, "how": "stored permutation p (10,000 permutations)", "script": "scripts/17_sun2023_expanded.py:564-566"},
    "T20": {"file": "output/validation/pansci_replication/pansci_replication.json", "stat": {"path": ["procrustes", "obs_null_ratio"]}, "p": {"path": ["procrustes", "p_value"]}, "n_perm": 10000, "how": "stored permutation p (10,000 permutations)", "script": "scripts/pansci_replication.py:581"},
    "T21": {"file": "output/validation/cellhint_replication/cellhint_replication.json", "stat": {"path": ["procrustes", "obs_null_ratio"]}, "p": {"path": ["procrustes", "p_value"]}, "n_perm": 10000, "how": "stored permutation p (10,000 permutations)", "script": "scripts/33_cellhint_replication.py:744-746"},
    "T22": {"file": "analysis/census_replication/replication_results.json", "stat": {"path": ["permutation_test", "obs_null_ratio"]}, "p": {"path": ["permutation_test", "p_value"]}, "n_perm": 10000, "how": "stored permutation p (10,000 permutations)", "script": "analysis/census_replication/02_run_replication.py:304"},
    "T23": {"file": "output/validation/andrews_replication/andrews_replication_results.json", "stat": {"path": ["obs_null_ratio"]}, "p": {"path": ["p_value"]}, "n_perm": 10000, "how": "stored permutation p (10,000 permutations)", "script": "scripts/31_andrews_replication.py:454-456"},
    "T24": {"file": "output/validation/t1a_replication/t1a_results.json", "stat": {"path": ["t1a_procrustes", "obs_null_ratio"]}, "p": {"path": ["t1a_procrustes", "p_value"]}, "n_perm": 10000, "how": "stored permutation p (10,000 permutations)", "script": "scripts/14_t1a_replication.py:248-252"},
    "T25": {"file": "output/validation/sun2023_replication_expanded/sun2023_expanded.json", "stat": {"path": ["rigidity_ranking", "rho"]}, "p": {"path": ["rigidity_ranking", "p_value"]}, "how": "stored p (scipy.stats.spearmanr, two-sided)", "script": "scripts/17_sun2023_expanded.py:601"},
    "T26": {"file": "output/validation/pansci_replication/pansci_replication.json", "stat": {"path": ["rigidity_ranking", "rho"]}, "p": {"path": ["rigidity_ranking", "p_value"]}, "how": "stored p (scipy.stats.spearmanr, two-sided)", "script": "scripts/pansci_replication.py:620"},
    "T27": {"file": "analysis/harmonized_replication/sensitivity_analysis.csv", "stat": {"where": {"level": "0_unharmonized"}, "column": "rho"}, "p": {"where": {"level": "0_unharmonized"}, "column": "p_value"}, "how": "stored p (scipy.stats.spearmanr, two-sided)", "script": "analysis/harmonized_replication/harmonized_replication.py:489"},
    "T28": {"file": "analysis/census_replication/replication_results.json", "stat": {"path": ["ranking_correlation", "spearman_rho"]}, "p": {"path": ["ranking_correlation", "p_value"]}, "how": "stored p (scipy.stats.spearmanr, two-sided)", "script": "analysis/census_replication/02_run_replication.py:328", "note": "The stored p of the submitted value is 0.81647, which rounds to 0.816; the submitted table prints 0.817 (stop point 3). The producer's own summary, analysis/census_replication/census_replication_summary.md, prints 0.816."},
    "T30": {"file": "output/mechanistic/ellipsoid_alignment/permutation_results.json", "stat": {"path": ["35type", "label_shuffle_post", "k=5", "observed"]}, "p": {"path": ["35type", "label_shuffle_post", "k=5", "p_value"]}, "n_perm": 10000, "how": "stored permutation p (10,000 permutations)", "script": "scripts/t3b_ellipsoid_alignment.py:286-347"},
    "T31": {"file": "output/mechanistic/ellipsoid_alignment/35type_rigidity_correlation.csv", "stat": {"where": {"k": "3", "metric": "pre"}, "column": "rho"}, "p": {"where": {"k": "3", "metric": "pre"}, "column": "p"}, "how": "stored p (scipy.stats.spearmanr, two-sided)", "script": "scripts/t3b_ellipsoid_alignment.py:436"},
    "T32": {"file": "output/layer3_permutation/layer3_permutation_results.json", "stat": {"path": ["observed_mean_r"]}, "p": {"path": ["empirical_p"]}, "n_perm": 10000, "how": "stored permutation p (10,000 permutations)", "script": "scripts/layer3_permutation_test.py:61-67"},
    "T33": {"file": "output/mechanistic/ellipsoid_alignment/summary_stats.json", "stat": {"path": ["35type", "eigenval_vs_rigidity", "rho"]}, "p": {"path": ["35type", "eigenval_vs_rigidity", "p"]}, "how": "stored p (scipy.stats.spearmanr, two-sided)", "script": "scripts/t3b_ellipsoid_alignment.py:530-532"},
    "T34": {'file': 'output/validation/cellmarker_35type_rerun/cellmarker_35type_results.json', 'stat': {'path': ['global_enrichment', 'enrichment']}, 'p': {'path': ['global_enrichment', 'p_value']}, 'how': 'stored p (hypergeometric, scipy.stats.hypergeom.sf)', 'script': 'scripts/cellmarker_35type_rerun.py:146-156'},
    "T35": {'file': 'output/validation/cellmarker_35type_rerun/cellmarker_35type_results.json', 'stat': {'path': ['expression_matched', 'enrichment']}, 'p': {'path': ['expression_matched', 'p_value']}, 'how': 'stored p (hypergeometric, scipy.stats.hypergeom.sf, expression-matched background)', 'script': 'scripts/cellmarker_35type_rerun.py:202-225', 'note': 'The stored fold is 3.325, written at three decimals; the unrounded 3.3247 (output/validation/v3_cellmarker/v3_background_validated.json, background.fold) rounds to the printed 3.32.'},
    "T36": {'file': 'output/cellcount_confound/cellcount_confound_results.json', 'stat': {'path': ['spearman_rho']}, 'p': {'path': ['spearman_p']}, 'how': 'stored p (scipy.stats.spearmanr, two-sided)', 'script': 'scripts/confound_cellcount_rigidity.py:166', 'note': 'Stored at four decimals; the result file has no tracked writer.'},
    "T37": {'file': 'output/cellcount_confound/cellcount_confound_results.json', 'stat': {'path': ['partial_rho']}, 'p': {'path': ['partial_p']}, 'how': 'stored p (partial Spearman correlation, lineage as covariate)', 'script': 'scripts/confound_cellcount_rigidity.py:53-91', 'note': 'Stored at four decimals; the result file has no tracked writer.'},
    "T38": {'file': 'output/landmark_sensitivity/sensitivity_gate_result.json', 'stat': {'path': ['spearman_rho']}, 'p': {'path': ['spearman_p_value']}, 'how': 'stored p (scipy.stats.spearmanr, two-sided)', 'script': 'scripts/23_sensitivity_gate_l1000.py:168-171', 'note': 'Stored at three significant figures.'},
    "T39": {'file': 'output/figures/l1000_random_baseline_results.json', 'p': {'path': ['primary', 'empirical_p_value']}, 'how': 'stored empirical p (31 of 1,000 random gene subsets with rho at or above the observed one; count / n, as the script computes it)', 'script': 'scripts/35_l1000_random_baseline.py:190'},
    "T40": {'file': 'analysis/biological_predictors/univariate_correlations.csv', 'stat': {'where': {'feature': 'Is progenitor'}, 'column': 'spearman_rho'}, 'p': {'where': {'feature': 'Is progenitor'}, 'column': 'p_value'}, 'how': 'stored p (scipy.stats.spearmanr, two-sided)', 'script': 'analysis/biological_predictors/biological_predictors.py:539'},
    "T41": {'file': 'output/phase2/sensitivity/smartseq2/sensitivity_results.json', 'p': {'path': ['progenitor_analysis', 'tenx_only', 'mannwhitney_p']}, 'how': "stored p (one-sided Mann-Whitney U, scipy.stats.mannwhitneyu, alternative='greater')", 'script': 'scripts/14_smartseq2_sensitivity.py:389-391'},
    "T42": {'file': 'output/phase2/mechanistic/housekeeping/hk_ratio_results.json', 'stat': {'path': ['human_correlation', 'spearman_rho']}, 'p': {'path': ['human_correlation', 'p_value']}, 'how': 'stored p (scipy.stats.spearmanr, two-sided)', 'script': 'scripts/12_housekeeping_ratio.py:399'},
    "T43": {'file': 'output/phase2/mechanistic/tf_complexity/tf_complexity_results.json', 'stat': {'path': ['human_correlations', 'n_active_tfs', 'spearman_rho']}, 'p': {'path': ['human_correlations', 'n_active_tfs', 'p_value']}, 'how': 'stored p (scipy.stats.spearmanr, two-sided)', 'script': 'scripts/13_tf_complexity.py:164'},
    "T44": {'file': 'output/phase2/progenitor_analysis/niche_hypothesis/fisher_progenitor_divergence.csv', 'subtests': {'kind': 'csv', 'where': {'category': 'niche'}, 'p_column': 'p_value', 'expect_n': 6, 'printed_sorted': [0.045, 0.069, 0.112, 0.761, 1.0, 1.0]}, 'how': "stored p-values of six sub-tests (one-sided Fisher's exact test, one per niche gene set); the smallest is shown", 'script': 'scripts/12_niche_hypothesis.py:131', 'note': 'In the family by judgement (submitted footnote): six sub-test p-values, 0.0449 to 1.0, all with q > 0.05. The stored q-values are Benjamini-Hochberg over the nine gene sets of the file. The tests are on genes (200 foreground genes), not on the 35 types the n column prints.'},
    "T45": {'file': 'output/phase2/variance_diagnostic/diagnostic_results.json', 'stat': {'path': ['spearman_rho_mean']}, 'p': {'path': ['spearman_p_mean']}, 'how': 'stored p (scipy.stats.spearmanr, two-sided)', 'script': 'scripts/12_variance_diagnostic.py:123'},
    "T46": {'file': 'output/phase2/diagnostics/interdonor_variance/diagnostic_results.json', 'stat': {'path': ['spearman_rho_mean']}, 'p': {'path': ['spearman_p_mean']}, 'how': 'stored p (scipy.stats.spearmanr, two-sided)', 'script': 'scripts/16_interdonor_variance.py:186'},
    "T47": {'file': 'output/phase2/diagnostics/expression_level_vs_rigidity/correlations.csv', 'subtests': {'kind': 'csv', 'where': {}, 'p_column': 'pval', 'stat_column': 'rho', 'expect_n': 11, 'all_p_above': 0.2, 'all_abs_stat_below': 0.21}, 'how': 'stored p-values of 11 sub-tests (scipy.stats.spearmanr, two-sided); the smallest is shown', 'script': 'scripts/diagnostic_expression_vs_rigidity.py:130', 'note': 'In the family by judgement (submitted footnote): 11 sub-tests, every |rho| below 0.21 and every p above 0.2.'},
    "T48": {'file': 'output/mechanistic/ppi_centrality/ppi_centrality_results.json', 'subtests': {'kind': 'json', 'path': ['correlation_results'], 'p_key': 'p_value', 'stat_key': 'spearman_rho', 'q_key': 'fdr_q', 'expect_n': 27, 'best_index': 0, 'best_p_printed': 0.09, 'best_q_printed': 0.756, 'best_stat_printed': 0.291}, 'how': 'stored p-values of 27 sub-tests (scipy.stats.spearmanr, two-sided); the best (smallest) is shown', 'script': 'scripts/19_ppi_centrality.py:425', 'note': 'In the family by judgement (submitted footnote): the best of 27 metric-threshold combinations; its FDR q is 0.756.'},
    "T49": {'file': 'output/validation/t3e_chromatin/spearman_primary_result.json', 'stat': {'path': ['rho']}, 'p': {'path': ['p_value']}, 'how': 'stored p (scipy.stats.spearmanr, two-sided)', 'script': 'scripts/t3e_step2_compute.py:230'},
    "T50": {'file': 'output/validation/t3e_enhancer/spearman_primary_result.json', 'stat': {'path': ['spearman_rho']}, 'p': {'path': ['p_value']}, 'how': 'stored p (scipy.stats.spearmanr, two-sided)', 'script': 'scripts/t3e_step3b_enhancer.py:551'},
    "T51": {'file': 'output/t3g/primary_correlation_results.json', 'stat': {'path': ['primary_correlation', 'rho']}, 'p': {'path': ['primary_correlation', 'p_value']}, 'how': 'stored p (Spearman; the producing script is not tracked: scipy.stats.spearmanr on the tracked per-type table reproduces it)', 'script': 'not tracked (output/t3g/)', 'note': 'n = 34 because one type (granulocyte) has no drug target among its 50 leading genes.'},
    "T52": {'file': 'output/t3g/primary_correlation_results.json', 'stat': {'path': ['density_correlation', 'rho']}, 'p': {'path': ['density_correlation', 'p_value']}, 'how': 'stored p (Spearman; the producing script is not tracked: scipy.stats.spearmanr on the tracked per-type table reproduces it)', 'script': 'not tracked (output/t3g/)'},
    "T53": {'file': 'output/phase1_samap/samap_35types/samap_rigidity_correlation.json', 'stat': {'path': ['spearman_rho']}, 'p': {'path': ['spearman_p']}, 'how': 'stored p (scipy.stats.spearmanr, two-sided)', 'script': 'scripts/34_samap_35types.py:356'},
    "T58": {'file': 'analysis/cellhint_investigation/systematic_factors.csv', 'stat': {'where': {'factor': 'CellHint tissue count'}, 'column': 'rho'}, 'p': {'where': {'factor': 'CellHint tissue count'}, 'column': 'p_value'}, 'how': 'stored p (scipy.stats.spearmanr, two-sided)', 'script': 'analysis/cellhint_investigation/investigate_rank_reversal.py:311'},
    "T59": {'file': 'analysis/cross_reference/convergent_types_summary.md', 'stat': {'line': 14, 'regex': '\\*\\*(-?[0-9.]+)\\*\\*'}, 'p': {'line': 15, 'regex': 'Spearman p-value \\| ([0-9.eE+-]+) \\|'}, 'how': 'stored p (scipy.stats.spearmanr, two-sided)', 'script': 'analysis/cross_reference/cross_reference_analysis.py:341', 'note': 'The deposit stores this row as rounded text (-0.410, 0.0727); rv3_precision_vs_shift.json holds the same value at full precision (-0.40984, 0.07271).'},
    "T60": {'file': 'output/phase2/sensitivity/smartseq2/protocol_breakdown.csv; output/phase2/sensitivity/smartseq2/rigidity_comparison.csv', 'vectors': 't60', 'how': 'recomputed correlation p: scipy.stats.spearmanr on stored per-type vectors (no file stores this correlation as a number)', 'script': 'none (no tracked code computes this correlation)', 'note': 'No tracked file stores this correlation; CROSSWALK.md says so as well. The printed value is reproduced from two deposited per-type tables as the correlation of the Smart-seq2 fraction with the residual RANK (rank 1 = largest residual); against the residual magnitude itself the sign is the opposite.'},
    "T61": {'file': 'analysis/redteam/revision/l3a_primary_cells_per_type.csv; output/phase2/scaled_35types/residuals_ranked.csv', 'vectors': 't61', 'how': 'recomputed correlation p: scipy.stats.spearmanr on stored per-type vectors (no file stores this correlation as a number)', 'script': 'none (no tracked code computes this correlation)', 'note': 'No tracked file of the deposit stores this correlation or a human per-type Smart-seq2 fraction. The printed value is reproduced only from the post-submission lookup l3a_primary_cells_per_type.csv (Smart-seq2 cells only; Smart-seq3 counted as not Smart-seq2), as the correlation with the residual RANK; against the residual magnitude the sign is the opposite.'},
    "T66": {'file': 'output/twolayer_pansci_replication/pansci_layer2_summary.json', 'stat': {'path': ['layer2_post_rotation', 'k5', 'S']}, 'p': {'path': ['layer2_post_rotation', 'k5', 'p']}, 'n_perm': 10000, 'how': 'stored permutation p (10,000 permutations)', 'script': 'scripts/t3b_ellipsoid_alignment.py:286-347', 'note': 'PanSci Layer 2.'},
    "T67": {'file': 'analysis/sensitivity_analyses/markernull_results.json', 'stat': {'path': ['ward_sweep', '15', 'obs_null_100k']}, 'p': {'path': ['ward_sweep', '15', 'p_100k']}, 'n_perm': 100000, 'how': 'stored permutation p (100,000 permutations)', 'script': 'analysis/sensitivity_analyses/markernull.py:72-75'},
    "T68": {'file': 'analysis/sensitivity_analyses/markernull_results.json', 'stat': {'path': ['monotonicity', 'spearman_rho']}, 'p': {'path': ['monotonicity', 'spearman_p']}, 'how': 'stored p (scipy.stats.spearmanr, two-sided)', 'script': 'analysis/sensitivity_analyses/markernull.py:143'},
    "T69": {'file': 'output/twolayer_pansci_replication/pansci_layer2_summary.json', 'stat': {'path': ['layer2_pre_rotation', 'k5', 'S']}, 'p': {'path': ['layer2_pre_rotation', 'k5', 'p']}, 'n_perm': 10000, 'how': 'stored permutation p (10,000 permutations)', 'script': 'scripts/t3b_ellipsoid_alignment.py:286-347', 'note': 'PanSci Layer 2.'},
}


# ---------------------------------------------------------------------------------------------------------------
# B. Tests the submitted texts report without a row (L2 of brief 3). Family, one row each.
# Where each stored result lives: located by a read-only pass over the tracked files (IMPLEMENTATION_NOTES_brief8.md);
# every locator is evaluated here.
# ---------------------------------------------------------------------------------------------------------------
SOURCES_B = [
    {'key': '01 MARKERNULL-CORR-K15', 'file': 'analysis/sensitivity_analyses/markernull_results.json', 'stat': {'path': ['correlation_linkage', '15', 'obs_null_100k']}, 'p': {'path': ['correlation_linkage', '15', 'p_100k']}, 'n': {'path': ['ward_sweep', '1', 'sizes', 0]}, 'n_perm': 100000, 'n_value': 35, 'script': 'analysis/sensitivity_analyses/markernull.py lines 125-134 (correlation-linkage loop; N_PERM = 100_000 at line '},
    {'key': '02 L2-PRIMARY-PRE-K1', 'file': 'output/mechanistic/ellipsoid_alignment/permutation_results.json', 'stat': {'path': ['35type', 'label_shuffle_pre', 'k=1', 'observed']}, 'null': {'path': ['35type', 'label_shuffle_pre', 'k=1', 'null_mean']}, 'p': {'path': ['35type', 'label_shuffle_pre', 'k=1', 'p_value']}, 'n': {'file': 'output/mechanistic/ellipsoid_alignment/summary_stats.json', 'path': ['35type', 'n_types']}, 'n_perm': 10000, 'n_value': 35, 'script': 'scripts/t3b_ellipsoid_alignment.py lines 286-347 (perm_test_label_shuffle; p at 333-334 pre-rotation and 341-3'},
    {'key': '03 L2-PRIMARY-PRE-K3', 'file': 'output/mechanistic/ellipsoid_alignment/permutation_results.json', 'stat': {'path': ['35type', 'label_shuffle_pre', 'k=3', 'observed']}, 'null': {'path': ['35type', 'label_shuffle_pre', 'k=3', 'null_mean']}, 'p': {'path': ['35type', 'label_shuffle_pre', 'k=3', 'p_value']}, 'n': {'file': 'output/mechanistic/ellipsoid_alignment/summary_stats.json', 'path': ['35type', 'n_types']}, 'n_perm': 10000, 'n_value': 35, 'script': 'scripts/t3b_ellipsoid_alignment.py lines 286-347 (perm_test_label_shuffle; p at 333-334 pre-rotation and 341-3'},
    {'key': '04 L2-PRIMARY-PRE-K5', 'file': 'output/mechanistic/ellipsoid_alignment/permutation_results.json', 'stat': {'path': ['35type', 'label_shuffle_pre', 'k=5', 'observed']}, 'null': {'path': ['35type', 'label_shuffle_pre', 'k=5', 'null_mean']}, 'p': {'path': ['35type', 'label_shuffle_pre', 'k=5', 'p_value']}, 'n': {'file': 'output/mechanistic/ellipsoid_alignment/summary_stats.json', 'path': ['35type', 'n_types']}, 'n_perm': 10000, 'n_value': 35, 'script': 'scripts/t3b_ellipsoid_alignment.py lines 286-347 (perm_test_label_shuffle; p at 333-334 pre-rotation and 341-3'},
    {'key': '05 L2-PRIMARY-POST-K1', 'file': 'output/mechanistic/ellipsoid_alignment/permutation_results.json', 'stat': {'path': ['35type', 'label_shuffle_post', 'k=1', 'observed']}, 'null': {'path': ['35type', 'label_shuffle_post', 'k=1', 'null_mean']}, 'p': {'path': ['35type', 'label_shuffle_post', 'k=1', 'p_value']}, 'n': {'file': 'output/mechanistic/ellipsoid_alignment/summary_stats.json', 'path': ['35type', 'n_types']}, 'n_perm': 10000, 'n_value': 35, 'script': 'scripts/t3b_ellipsoid_alignment.py lines 286-347 (perm_test_label_shuffle; p at 333-334 pre-rotation and 341-3'},
    {'key': '06 L2-PRIMARY-POST-K3', 'file': 'output/mechanistic/ellipsoid_alignment/permutation_results.json', 'stat': {'path': ['35type', 'label_shuffle_post', 'k=3', 'observed']}, 'null': {'path': ['35type', 'label_shuffle_post', 'k=3', 'null_mean']}, 'p': {'path': ['35type', 'label_shuffle_post', 'k=3', 'p_value']}, 'n': {'file': 'output/mechanistic/ellipsoid_alignment/summary_stats.json', 'path': ['35type', 'n_types']}, 'n_perm': 10000, 'n_value': 35, 'script': 'scripts/t3b_ellipsoid_alignment.py lines 286-347 (perm_test_label_shuffle; p at 333-334 pre-rotation and 341-3'},
    {'key': '07 L2-RIBOEXCL k=1 pre', 'file': 'analysis/sensitivity/layer2_no_ribosomal/results.json', 'stat': {'path': ['krzanowski_pre_rotation', '1', 'observed_S']}, 'null': {'path': ['krzanowski_pre_rotation', '1', 'null_mean']}, 'p': {'path': ['krzanowski_pre_rotation', '1', 'p_value']}, 'n': {'path': ['cpc1_drivers']}, 'n_perm': 10000, 'n_value': 35, 'script': 'analysis/sensitivity/layer2_no_ribosomal/run.py lines 154-196 (null loop 165-177, p at 183-184); N_PERM = 10_0'},
    {'key': '08 L2-RIBOEXCL k=1 post', 'file': 'analysis/sensitivity/layer2_no_ribosomal/results.json', 'stat': {'path': ['krzanowski_post_rotation', '1', 'observed_S']}, 'null': {'path': ['krzanowski_post_rotation', '1', 'null_mean']}, 'p': {'path': ['krzanowski_post_rotation', '1', 'p_value']}, 'n': {'path': ['cpc1_drivers']}, 'n_perm': 10000, 'n_value': 35, 'script': 'analysis/sensitivity/layer2_no_ribosomal/run.py lines 154-196 (null loop 165-177, p at 183-184); N_PERM = 10_0'},
    {'key': '09 L2-RIBOEXCL k=5 pre', 'file': 'analysis/sensitivity/layer2_no_ribosomal/results.json', 'stat': {'path': ['krzanowski_pre_rotation', '5', 'observed_S']}, 'null': {'path': ['krzanowski_pre_rotation', '5', 'null_mean']}, 'p': {'path': ['krzanowski_pre_rotation', '5', 'p_value']}, 'n': {'path': ['cpc1_drivers']}, 'n_perm': 10000, 'n_value': 35, 'script': 'analysis/sensitivity/layer2_no_ribosomal/run.py lines 154-196 (null loop 165-177, p at 183-184); N_PERM = 10_0'},
    {'key': '10 L2-RIBOEXCL k=5 post', 'file': 'analysis/sensitivity/layer2_no_ribosomal/results.json', 'stat': {'path': ['krzanowski_post_rotation', '5', 'observed_S']}, 'null': {'path': ['krzanowski_post_rotation', '5', 'null_mean']}, 'p': {'path': ['krzanowski_post_rotation', '5', 'p_value']}, 'n': {'path': ['cpc1_drivers']}, 'n_perm': 10000, 'n_value': 35, 'script': 'analysis/sensitivity/layer2_no_ribosomal/run.py lines 154-196 (null loop 165-177, p at 183-184); N_PERM = 10_0'},
    {'key': '11 L1-NESTING 30 types (parents dropped)', 'file': 'analysis/sensitivity/parent_child/results.json', 'stat': {'path': ['variant_A_drop_parents', 'obs_null_ratio']}, 'null': {'path': ['variant_A_drop_parents', 'null_mean']}, 'p': {'path': ['variant_A_drop_parents', 'p_value_permutation']}, 'n': {'path': ['variant_A_drop_parents', 'n_types']}, 'n_perm': 10000, 'n_value': 30, 'script': 'analysis/sensitivity/parent_child/run.py lines 105-185 (run_variant; null loop 130-138, ratio at 139-140, p at'},
    {'key': '12 L1-NESTING 26 types (children dropped)', 'file': 'analysis/sensitivity/parent_child/results.json', 'stat': {'path': ['variant_B_drop_children', 'obs_null_ratio']}, 'null': {'path': ['variant_B_drop_children', 'null_mean']}, 'p': {'path': ['variant_B_drop_children', 'p_value_permutation']}, 'n': {'path': ['variant_B_drop_children', 'n_types']}, 'n_perm': 10000, 'n_value': 26, 'script': 'analysis/sensitivity/parent_child/run.py lines 105-185 (run_variant; null loop 130-138, ratio at 139-140, p at'},
    {'key': '13 L1-EXCLUSION ribosomal only', 'file': 'analysis/sensitivity_analyses/layer1_exclusion_results.json', 'stat': {'path': ['variants', 1, 'obs_null_ratio']}, 'null': {'path': ['variants', 1, 'null_median']}, 'n': {'file': 'analysis/sensitivity_analyses/layer1_exclusion_ranking_ribosomal_only.csv', 'column': 'rank_flexible_to_rigid', 'row_index': 34}, 'n_perm': 10000, 'n_value': 35, 'script': 'analysis/sensitivity_analyses/layer1_exclusion.py lines 46-73 (run_variant: permutation_test call with the p d'},
    {'key': '14 L1-EXCLUSION ribosomal plus housekeeping', 'file': 'analysis/sensitivity_analyses/layer1_exclusion_results.json', 'stat': {'path': ['variants', 2, 'obs_null_ratio']}, 'null': {'path': ['variants', 2, 'null_median']}, 'n': {'file': 'analysis/sensitivity_analyses/layer1_exclusion_ranking_ribosomal_plus_housekeeping.csv', 'column': 'rank_flexible_to_rigid', 'row_index': 34}, 'n_perm': 10000, 'n_value': 35, 'script': 'analysis/sensitivity_analyses/layer1_exclusion.py lines 46-73 (run_variant: permutation_test call with the p d'},
    {'key': '15 L1-PSEUDOBULK equal-cell-weighted, global null', 'file': 'analysis/sensitivity_analyses/pseudobulk_centroids_results.json', 'stat': {'path': ['flavors', 2, 'obs_null_ratio']}, 'null': {'path': ['flavors', 2, 'global_null_median']}, 'p': {'path': ['flavors', 2, 'p_value']}, 'n': {'path': ['provenance', 'human', 'cells_per_type']}, 'count': {'file': 'analysis/sensitivity_analyses/pseudobulk_centroids_results.md', 'line': 32, 'regex': '^- \\*\\*p-values are at the permutation floor\\.\\*\\* (\\d+) of 10,000 permutations reached the observed distance for every flavor and for both nulls'}, 'n_perm': 10000, 'n_value': 35, 'script': 'analysis/sensitivity_analyses/pseudobulk_centroids.py lines 191-234 (run_flavor; global null and ratio at 202-'},
    {'key': '16 L1-PSEUDOBULK library-size-weighted, global null', 'file': 'analysis/sensitivity_analyses/pseudobulk_centroids_results.json', 'stat': {'path': ['flavors', 3, 'obs_null_ratio']}, 'null': {'path': ['flavors', 3, 'global_null_median']}, 'p': {'path': ['flavors', 3, 'p_value']}, 'n': {'path': ['provenance', 'human', 'cells_per_type']}, 'count': {'file': 'analysis/sensitivity_analyses/pseudobulk_centroids_results.md', 'line': 32, 'regex': '^- \\*\\*p-values are at the permutation floor\\.\\*\\* (\\d+) of 10,000 permutations reached the observed distance for every flavor and for both nulls'}, 'n_perm': 10000, 'n_value': 35, 'script': 'analysis/sensitivity_analyses/pseudobulk_centroids.py lines 191-234 (run_flavor; global null and ratio at 202-'},
    {'key': '17 L1-PSEUDOBULK equal-cell-weighted, lineage-stratified null', 'file': 'analysis/sensitivity_analyses/pseudobulk_centroids_results.json', 'stat': {'path': ['flavors', 2, 'lineage_obs_null_ratio']}, 'null': {'path': ['flavors', 2, 'lineage_null_median']}, 'p': {'path': ['flavors', 2, 'lineage_p_value']}, 'n': {'path': ['provenance', 'human', 'cells_per_type']}, 'count': {'file': 'analysis/sensitivity_analyses/pseudobulk_centroids_results.md', 'line': 32, 'regex': '^- \\*\\*p-values are at the permutation floor\\.\\*\\* (\\d+) of 10,000 permutations reached the observed distance for every flavor and for both nulls'}, 'n_perm': 10000, 'n_value': 35, 'script': 'analysis/sensitivity_analyses/pseudobulk_centroids.py lines 205-206 (lineage-stratified null and ratio, inside'},
    {'key': '18 L1-PSEUDOBULK library-size-weighted, lineage-stratified null', 'file': 'analysis/sensitivity_analyses/pseudobulk_centroids_results.json', 'stat': {'path': ['flavors', 3, 'lineage_obs_null_ratio']}, 'null': {'path': ['flavors', 3, 'lineage_null_median']}, 'p': {'path': ['flavors', 3, 'lineage_p_value']}, 'n': {'path': ['provenance', 'human', 'cells_per_type']}, 'count': {'file': 'analysis/sensitivity_analyses/pseudobulk_centroids_results.md', 'line': 32, 'regex': '^- \\*\\*p-values are at the permutation floor\\.\\*\\* (\\d+) of 10,000 permutations reached the observed distance for every flavor and for both nulls'}, 'n_perm': 10000, 'n_value': 35, 'script': 'analysis/sensitivity_analyses/pseudobulk_centroids.py lines 205-206 (lineage-stratified null and ratio, inside'},
    {'key': '19 L1-GENESTD Scheme A', 'file': 'analysis/sensitivity_analyses/genestd_results.json', 'stat': {'path': ['layer1', 'A', 'obs_null']}, 'p': {'path': ['layer1', 'A', 'p_value']}, 'n': {'path': ['per_type_resid', 'A']}, 'n_perm': 100000, 'n_value': 35, 'script': 'analysis/sensitivity_analyses/genestd_standardization.py lines 78-88 (layer1: null from permutation_test, p at'},
    {'key': '20 L1-GENESTD Scheme B', 'file': 'analysis/sensitivity_analyses/genestd_results.json', 'stat': {'path': ['layer1', 'B', 'obs_null']}, 'p': {'path': ['layer1', 'B', 'p_value']}, 'n': {'path': ['per_type_resid', 'B']}, 'n_perm': 100000, 'n_value': 35, 'script': 'analysis/sensitivity_analyses/genestd_standardization.py lines 78-88 (layer1: null from permutation_test, p at'},
    {'key': '21 HCA-TS-CONTROL', 'file': 'output/validation/hca_centroid_comparison/hca_centroid_comparison.json', 'stat': {'path': ['comparison_a', 'obs_null_ratio']}, 'null': {'path': ['comparison_a', 'null_median']}, 'p': {'path': ['comparison_a', 'p_value']}, 'n': {'path': ['comparison_a', 'n_types']}, 'n_perm': 10000, 'n_value': 6, 'script': 'scripts/15_hca_centroid_comparison.py lines 158-170 (PCA 159-161, permutation_test call at 168, ratio at 170);'},
    {'key': '22 SUN-TISSUE-MATCHED', 'file': 'output/validation/sun2023_issue092_diagnosis/issue092_diagnosis.json', 'stat': {'path': ['task_3_revised_procrustes', 'obs_null_ratio']}, 'p': {'path': ['task_3_revised_procrustes', 'p_value']}, 'n': {'path': ['task_3_revised_procrustes', 'n_matched_types']}, 'n_perm': 10000, 'n_value': 14, 'script': 'scripts/18_sun2023_issue092_diagnosis.py lines 273-297 (lung-only endothelial centroid substituted, PCA refit,'},
    {'key': '23 DIP', 'file': 'analysis/conserved_contribution/robustness_results.json', 'stat': {'path': ['dip_D']}, 'p': {'path': ['dip_p']}, 'n': {'file': 'analysis/conserved_contribution/gate_results.json', 'path': ['n_valid']}, 'n_value': 15940, 'script': 'analysis/conserved_contribution/run_robustness.py line 48 (stored at line 101); the same call at analysis/cons'},
    {'key': '24 TF-MATCHED-NULL expression-matched', 'file': 'analysis/conserved_contribution/highN_tf_pvalues.json', 'stat': {'path': ['expression_matched', 'obs_median']}, 'null': {'path': ['expression_matched', 'null_median']}, 'p': {'path': ['expression_matched', 'p_empirical']}, 'n': {'path': ['n_testable_tfs']}, 'count': {'path': ['expression_matched', 'exceedances']}, 'n_perm': 1000000, 'n_value': 73, 'script': 'analysis/conserved_contribution/highN_tf_pvalues.py lines 67-92 (high_n: exceedance count at line 77, p at lin'},
    {'key': '25 TF-MATCHED-NULL expression-and-specificity-matched', 'file': 'analysis/conserved_contribution/highN_tf_pvalues.json', 'stat': {'path': ['joint_expr_tau_matched', 'obs_median']}, 'null': {'path': ['joint_expr_tau_matched', 'null_median']}, 'p': {'path': ['joint_expr_tau_matched', 'p_empirical']}, 'n': {'path': ['n_testable_tfs']}, 'count': {'path': ['joint_expr_tau_matched', 'exceedances']}, 'n_perm': 1000000, 'n_value': 73, 'script': 'analysis/conserved_contribution/highN_tf_pvalues.py lines 67-92 (high_n: exceedance count at line 77, p at lin'},
    {'key': '26 TF-FILTERED-JOINT', 'file': 'analysis/conserved_contribution/breadth_sensitivity_results.json', 'stat': {'path': ['enrichment', 'strictest', 'obs_median_C_percentile']}, 'null': {'path': ['enrichment', 'strictest', 'joint_expr_tau_matched', 'null_median']}, 'p': {'path': ['enrichment', 'strictest', 'joint_expr_tau_matched', 'p_empirical']}, 'n': {'path': ['enrichment', 'strictest', 'n_tfs']}, 'count': {'path': ['enrichment', 'strictest', 'joint_expr_tau_matched', 'exceedances']}, 'n_perm': 100000, 'n_value': 24, 'script': 'analysis/conserved_contribution/breadth_sensitivity.py lines 108-151 (enrichment: count at line 137, p at line'},
    {'key': '27 PROTOCOL-RANKCHANGE', 'file': 'output/phase2/sensitivity/smartseq2/sensitivity_results.json', 'stat': {'path': ['rigidity_comparison', 'ss2_fraction_vs_rank_change_rho']}, 'p': {'path': ['rigidity_comparison', 'ss2_fraction_vs_rank_change_p']}, 'n': {'path': ['procrustes_10x_only', 'n_cell_types']}, 'n_value': 35, 'script': 'scripts/14_smartseq2_sensitivity.py lines 433-450 (rank change 433-437, spearmanr at 448-450); written to the '},
    {'key': '28 CELLHINT-LEVEL1', 'file': 'analysis/harmonized_replication/sensitivity_analysis.csv', 'stat': {'where': {'level': '1_ontology_only', 'seed': '42'}, 'column': 'rho'}, 'p': {'where': {'level': '1_ontology_only', 'seed': '42'}, 'column': 'p_value'}, 'n': {'where': {'level': '1_ontology_only', 'seed': '42'}, 'column': 'n_types'}, 'n_value': 14, 'script': 'analysis/harmonized_replication/harmonized_replication.py lines 480-512 (correlate_rankings: spearmanr at line'},
    {'key': '29 CELLHINT-LEVEL2', 'file': 'analysis/harmonized_replication/sensitivity_analysis.csv', 'stat': {'where': {'level': '2_ontology_tissue', 'seed': '42'}, 'column': 'rho'}, 'p': {'where': {'level': '2_ontology_tissue', 'seed': '42'}, 'column': 'p_value'}, 'n': {'where': {'level': '2_ontology_tissue', 'seed': '42'}, 'column': 'n_types'}, 'n_value': 12, 'script': 'analysis/harmonized_replication/harmonized_replication.py lines 480-512 (correlate_rankings: spearmanr at line'},
]

# index in SOURCES_B (1-based) -> category, test type, statistic, description, what the submitted texts print, note
B_SPEC = {
    1: ("Global coherence", "Label permutation (stratified)", "obs/null",
        "Marker-similarity-stratified null, correlation-linkage partition at K = 15",
        "p = 5.6e-4 (manuscript line 334; S10 Table)",
        "One cell of the correlation-linkage sweep (the pass-rate row of block D)."),
    2: ("Two-layer", "Label permutation", "S (pre-rotation)",
        "Layer 2 on the primary pair: mean S before the centroid-optimal rotation, k = 1, against its label-shuffle null",
        "p = 0.22 (manuscript line 66)", ""),
    3: ("Two-layer", "Label permutation", "S (pre-rotation)",
        "Layer 2 on the primary pair: mean S before the centroid-optimal rotation, k = 3, against its label-shuffle null",
        "called significant, no p printed (manuscript line 158)", ""),
    4: ("Two-layer", "Label permutation", "S (pre-rotation)",
        "Layer 2 on the primary pair: mean S before the centroid-optimal rotation, k = 5, against its label-shuffle null",
        "p < 1e-4 (manuscript lines 66, 158)", ""),
    5: ("Two-layer", "Label permutation", "S (post-rotation)",
        "Layer 2 on the primary pair: mean S after the centroid-optimal rotation, k = 1, against its label-shuffle null",
        "p = 0.77 (manuscript lines 63, 158)", ""),
    6: ("Two-layer", "Label permutation", "S (post-rotation)",
        "Layer 2 on the primary pair: mean S after the centroid-optimal rotation, k = 3, against its label-shuffle null",
        "no p printed for this cell (Fig 2B shows it)", ""),
    7: ("Two-layer", "Label permutation", "S (pre-rotation)",
        "Layer 2 on the primary pair after excluding ribosomal-protein genes: mean S before rotation, k = 1",
        "p = 0.065 (manuscript line 63)", ""),
    8: ("Two-layer", "Label permutation", "S (post-rotation)",
        "Layer 2 on the primary pair after excluding ribosomal-protein genes: mean S after rotation, k = 1",
        "0.089 (manuscript line 63)", ""),
    9: ("Two-layer", "Label permutation", "S (pre-rotation)",
        "Layer 2 on the primary pair after excluding ribosomal-protein genes: mean S before rotation, k = 5",
        "S = 0.446 (null 0.329), p < 1e-4 (S1 Text line 23)", ""),
    10: ("Two-layer", "Label permutation", "S (post-rotation)",
         "Layer 2 on the primary pair after excluding ribosomal-protein genes: mean S after rotation, k = 5",
         "S = 0.234 (null 0.180), p < 1e-4 (manuscript line 160; S1 Text line 23)", ""),
    11: ("Global coherence", "Label permutation", "obs/null (ratio to the null mean)",
         "Layer 1 with nested labels dropped: the five parent labels dropped, 30 types",
         "obs/null 0.521, p < 1e-4 (manuscript line 54; S1 Text line 15)",
         "The stored ratio divides by the mean of the null, not by its median as the primary and the other Layer 1 variants do; the null median is not stored."),
    12: ("Global coherence", "Label permutation", "obs/null (ratio to the null mean)",
         "Layer 1 with nested labels dropped: the nine child labels dropped, 26 types",
         "obs/null 0.544, p < 1e-4 (manuscript line 54; S1 Text line 15)",
         "The stored ratio divides by the mean of the null, not by its median; the null median is not stored."),
    13: ("Global coherence", "Label permutation", "obs/null",
         "Layer 1 after excluding ribosomal-protein genes (68 genes)",
         "obs/null 0.501, p < 1e-4 (manuscript line 150; S1 Text line 23; S7 Table)", ""),
    14: ("Global coherence", "Label permutation", "obs/null",
         "Layer 1 after excluding ribosomal-protein and housekeeping genes (1,158 further genes)",
         "obs/null 0.479, p < 1e-4 (manuscript line 150; S1 Text line 23; S7 Table)", ""),
    15: ("Global coherence", "Label permutation", "obs/null",
         "Layer 1 with pseudobulk centroids, equal-cell-weighted, global null",
         "obs/null 0.487 (0.49), p < 1e-4 (manuscript line 150; S1 Text line 33)", ""),
    16: ("Global coherence", "Label permutation", "obs/null",
         "Layer 1 with pseudobulk centroids, library-size-weighted, global null",
         "obs/null 0.620 (0.62), p < 1e-4 (manuscript line 150; S1 Text line 33)", ""),
    17: ("Global coherence", "Label permutation (stratified)", "obs/null",
         "Layer 1 with pseudobulk centroids, equal-cell-weighted, lineage-stratified null",
         "obs/null 0.650, p < 1e-4 (S1 Text line 33)", ""),
    18: ("Global coherence", "Label permutation (stratified)", "obs/null",
         "Layer 1 with pseudobulk centroids, library-size-weighted, lineage-stratified null",
         "obs/null 0.799, p < 1e-4 (S1 Text line 33)", ""),
    19: ("Global coherence", "Label permutation", "obs/null",
         "Layer 1 under per-gene standardization, Scheme A (each gene standardized across the stacked centroids)",
         "obs/null 0.606, p < 1e-5 (manuscript line 331; S9 Table)", ""),
    20: ("Global coherence", "Label permutation", "obs/null",
         "Layer 1 under per-gene standardization, Scheme B (each gene standardized across cells within species)",
         "obs/null 0.487, p < 1e-5 (manuscript line 331; S9 Table)", ""),
    21: ("Negative controls", "Label permutation", "obs/null",
         "Within-human control of scripts/15: the pooled human arm against Tabula Sapiens on six types (corrected: human cells selected by id)",
         "obs/null 0.728, p = 0.003 (manuscript lines 84, 298; S1 Text line 46)", ""),
    22: ("Replication", "Label permutation", "obs/null",
         "Sun 2023 replication, tissue-matched variant (lung endothelial cells from lung only)",
         "obs/null 0.490, p < 1e-4 (S1 Text line 39)",
         "This run has 14 types (no 'T cell'), against the 15 of T19 beside which it is printed."),
    23: ("Gene-level conservation", "Hartigan dip test", "dip statistic D",
         "Hartigan dip test of unimodality of the per-gene conservation score C",
         "D = 0.007, p = 2.8e-5 (manuscript line 108; S1 Text line 94)", ""),
    24: ("Gene-level conservation", "Matched-null draws", "median conservation percentile of the transcription-factor set",
         "Transcription-factor conservation against an expression-matched null (1,000,000 draws)",
         "median percentile 0.94 against 0.54, p < 1e-6 (manuscript lines 108, 190; S1 Text line 96)", ""),
    25: ("Gene-level conservation", "Matched-null draws", "median conservation percentile of the transcription-factor set",
         "Transcription-factor conservation against an expression-and-specificity-matched null (1,000,000 draws)",
         "median percentile 0.94 against 0.76, p < 1e-6 (manuscript line 108; S1 Text line 96)", ""),
    26: ("Gene-level conservation", "Matched-null draws", "median conservation percentile of the filtered transcription-factor set",
         "Transcription-factor conservation in the filtered gene pool (genes detected in all 35 types in both species), "
         "expression-and-specificity-matched null (100,000 draws)",
         "27 exceedances, p = 2.8e-4 (S1 Text line 100)", ""),
    27: ("Protocol sensitivity", "Spearman", "rho",
         "Protocol confound check: |rank change| between the full and the 10x-only per-type rankings against the per-type Smart-seq2 fraction",
         "rho = 0.137, p = 0.433 (manuscript line 298; S2 Fig D)", ""),
    28: ("Replication", "Spearman", "rho",
         "CellHint ranking correlation at harmonization level 1 ('T cell' excluded)",
         "rho = -0.037, p = 0.899, n = 14 (manuscript line 319; S4 Table)", ""),
    29: ("Replication", "Spearman", "rho",
         "CellHint ranking correlation at harmonization level 2 (shared tissues)",
         "rho = -0.042, p = 0.897, n = 12 (manuscript line 319; S4 Table)", ""),
}
B_SPEARMAN = {27, 28, 29}
B_NO_P = {13, 14}
PRINTED_BOUND_NO_STORED_P = []


def build_B():
    assert len(SOURCES_B) == 29 and sorted(B_SPEC) == list(range(1, 30))
    for i, src in enumerate(SOURCES_B, 1):
        cat, ttype, stat_name, desc, printed_as, extra = B_SPEC[i]
        assert src["key"].startswith(f"{i:02d} "), src["key"]
        val = locate(src, "stat")
        null = locate(src, "null")
        n = src.get("n_value", "")
        n_perm = src.get("n_perm")
        note = [f"Printed in the submitted texts as: {printed_as}."]
        if null is not None and 2 <= i <= 10:
            note.append(f"Stored null mean of S {null:.4f}.")
        if null is not None and i in (24, 25, 26):
            note.append(f"Stored null median {null:.4f}.")
        if extra:
            note.append(extra)
        kw = dict(category=cat, description=desc, label="", test_type=ttype, n=n, statistic=stat_name, value=val,
                  source_file=src["file"])
        kw["class"] = "family"
        if i == 21:
            # the corrected value (RV9) and the exact p (RV19 b) replace the deposited ones
            dep_p = locate(src, "p")
            c = jget(RV9, ["step4", "within_human_control_hca_vs_tabula_sapiens", "corrected"])
            t, cnt = exact_row("b_within_human_control")
            check("RV19 (b): gate passed under amendment 1",
                  jget(RV19, ["amendment_1", "gate_passed"]) is True and jget(RV19, ["amendment_1", "exact_p_as_fraction"]) == "1/720")
            check("RV19 (b) reads RV9's corrected value", t["as_the_script_defines_it"]["obs_null_stored"] == c["obs_null_ratio"])
            kw.update(value=c["obs_null_ratio"], n=c["n_types"], raw_p=cnt / 720, _p_exact=Fraction(cnt, 720),
                      raw_p_how=(f"exact p: {cnt} of the 720 relabelings of six landmarks at or below the observed distance, the "
                                 f"identity included (RV19 b; gate passed under amendment 1)"),
                      source_file=RV19, source_field="tests.b_within_human_control.exact.exact_p; amendment_1.exact_p",
                      submitted_value=f"{val:.3f}", submitted_raw_p=f"{dep_p:.4f}", submitted_raw_p_stored=dep_p,
                      submitted_raw_p_reproduced="yes (the deposited 0.003; no row in the submitted table)")
            note.append(f"Corrected by RV9: obs/null {c['obs_null_ratio']:.5f} (deposited {val:.5f}, stored p {dep_p:.4f} in "
                        f"{src['file']}); RV9's stored p of 10,000 draws is the floor, and the exact p replaces it.")
        elif i in B_NO_P:
            # no p is stored anywhere for these two; the bound is the one the submitted texts print
            kw.update(raw_p=1e-4, raw_p_bound="<", _p_exact=Fraction(1, 10000),
                      raw_p_how=("NOT STORED: the bound the submitted texts print (p < 1e-4). The producing script computes the "
                                 "permutation p and discards it; no tracked file holds it"),
                      source_field=loc_text(src, "stat") + " (statistic only; no p field)")
            note.append("No tracked file stores this p: analysis/sensitivity_analyses/layer1_exclusion.py keeps obs/null and the null "
                        "median and discards the p of its 10,000 permutations. The row carries the printed bound; it cannot be checked "
                        "without a rerun.")
            PRINTED_BOUND_NO_STORED_P.append(i)
        else:
            p = locate(src, "p")
            kw.update(raw_p=p, source_field=loc_text(src, "p"))
            if n_perm and i not in B_SPEARMAN and i != 23:
                floor = is_floor(p, n_perm)
                kw["raw_p_bound"] = "<=" if floor else ""
                if floor:
                    kw["_p_exact"] = Fraction(1, n_perm + 1)
                if i in (24, 25, 26):
                    cnt = locate(src, "count")
                    kw["raw_p_how"] = (f"stored empirical p of {n_perm:,} matched draws ({int(cnt)} draws at or above the observed "
                                       f"value; (count + 1)/(draws + 1))" + (": at the floor, a bound" if floor else ""))
                    check(f"B{i:02d}: the stored p is (count + 1)/(draws + 1)", abs(p - (cnt + 1) / (n_perm + 1)) < 1e-15)
                else:
                    kw["raw_p_how"] = perm_how(p, n_perm)
            elif i == 23:
                kw["raw_p_how"] = "stored p (Hartigan dip test, diptest package, tabulated critical values)"
            else:
                kw["raw_p_how"] = "stored p (scipy.stats.spearmanr, two-sided)"
                check(f"B{i:02d}: the stored p is the p spearmanr gives for the stored rho and n",
                      abs(p - corr_p_rho_n(val, int(n))) < 1e-9, f"{p} vs {corr_p_rho_n(val, int(n))}")
        kw["note"] = " ".join(note)
        r = new("B", **kw)
        r["_extra"] = {"b_index": i, "key": src["key"]}



build_B()
build_C()
build_D()
build_E()
build_E_descriptive()


# ===============================================================================================================
# Assembly: numbering, family size, corrected p, summary
# ===============================================================================================================
def p_fraction(r):
    if r.get("_p_exact") is not None:
        return r["_p_exact"]
    return Fraction(float(r["raw_p"]))


def largest_family(pf, bound):
    """Largest family size k for which k x p is below 0.05 (for a strict printed bound: at most 0.05)."""
    q = Fraction(1, 20) / pf
    k = q.numerator // q.denominator
    if bound != "<" and q.denominator == 1:
        k -= 1
    return int(k)


def below(pf, bound, k):
    """Is k x p below 0.05? 'yes', 'no', or 'not shown' when the raw p is a bound whose k-fold is not below 0.05."""
    kp = k * pf
    if bound == "<":
        return "yes" if kp <= Fraction(1, 20) else "not shown (raw p is a bound)"
    if kp < Fraction(1, 20):
        return "yes"
    return "not shown (raw p is a bound)" if bound == "<=" else "no"


def submitted_significance(cell):
    """Was the row significant after correction in the submitted table (k = 55), as printed there?"""
    t = printed(cell).strip()
    if t in ("", "—") or not any(ch.isdigit() for ch in t):
        return "n.a."
    if t.startswith("<"):
        return "yes" if float(t[1:]) <= ALPHA else "not shown (printed as a bound)"
    try:
        return "yes" if float(t) < ALPHA else "no"
    except ValueError:
        return "n.a."


def assemble():
    by = build_submitted()
    build_A(by)
    rows = list(SUBMITTED)
    n = 70
    for r in NEW:            # numbered in place, so that the blocks kept in EXTRA see the numbers
        for c in COLUMNS:
            r.setdefault(c, "")
        r["number"] = f"T{n}"
        n += 1
        rows.append(r)
    for r in rows:
        for c in COLUMNS:
            r.setdefault(c, "")
    fam = [r for r in rows if r["class"] == "family"]
    k = len(fam)
    for r in fam:
        if r["raw_p_bound"] == "<=" and r.get("_p_exact") is None:
            n_perm = int(round(1.0 / float(r["raw_p"]))) - 1
            assert is_floor(float(r["raw_p"]), n_perm), r["number"]
            r["_p_exact"] = Fraction(1, n_perm + 1)
        if r["raw_p"] in ("", None):
            r["corrected_p"] = ""
            r["raw_p_below_0.05"] = "n.a. (no p)"
            r["corrected_p_below_0.05"] = "n.a. (no p)"
            continue
        pf = p_fraction(r)
        bound = r["raw_p_bound"]
        r["corrected_p"] = min(1.0, k * float(r["raw_p"]))
        r["corrected_p_bound"] = bound if k * pf < 1 else ""
        r["raw_p_below_0.05"] = below(pf, bound, 1)
        r["corrected_p_below_0.05"] = below(pf, bound, k)
        if r["corrected_p_below_0.05"] == "yes":
            r["largest_family_with_corrected_p_below_0.05"] = largest_family(pf, bound)
    return rows, k


# ---------------------------------------------------------------------------------------------------------------
# the material of RESULTS_brief8.md
# ---------------------------------------------------------------------------------------------------------------
def summarize(rows, k):
    fam = [r for r in rows if r["class"] == "family"]
    out = {"family_size": k, "family_size_submitted": K_SUBMITTED, "rows": len(rows),
           "counts_by_class": {c: sum(1 for r in rows if r["class"] == c) for c in ("family", "pass rate", "descriptive")},
           "counts_by_status": {}, "family_by_block": {}}
    for r in rows:
        out["counts_by_status"][r["status"]] = out["counts_by_status"].get(r["status"], 0) + 1
    for r in fam:
        b = r["block"] or "submitted, unchanged"
        out["family_by_block"][b] = out["family_by_block"].get(b, 0) + 1
    out["guard"] = {"limit": GUARD, "family_size": k, "exceeded": k > GUARD}
    sig = [r for r in fam if r["corrected_p_below_0.05"] == "yes"]
    out["corrected_below_0.05"] = [
        {"number": r["number"], "description": r["description"], "raw_p": r["raw_p"], "raw_p_bound": r["raw_p_bound"],
         "corrected_p": r["corrected_p"], "largest_family": r["largest_family_with_corrected_p_below_0.05"],
         "status": r["status"], "label": r["label"]} for r in sig]
    out["smallest_headroom"] = min(r["largest_family_with_corrected_p_below_0.05"] for r in sig)
    # status changes against the submitted table
    changes = []
    for r in fam:
        if not r["submitted_corrected_p_k55"]:
            continue
        was = submitted_significance(r["submitted_corrected_p_k55"])
        now = r["corrected_p_below_0.05"]
        if was != now and not (was == "n.a." and now.startswith("n.a.")):
            changes.append({"number": r["number"], "description": r["description"], "status": r["status"],
                            "submitted_raw_p": r["submitted_raw_p"], "submitted_corrected_p_k55": r["submitted_corrected_p_k55"],
                            "significant_after_correction_submitted": was, "raw_p": r["raw_p"], "raw_p_bound": r["raw_p_bound"],
                            "corrected_p": r["corrected_p"], "significant_after_correction_now": now})
    out["status_changes_submitted_rows"] = changes
    out["new_family_rows_significant_before_correction_only"] = [
        {"number": r["number"], "description": r["description"], "raw_p": r["raw_p"], "corrected_p": r["corrected_p"],
         "label": r["label"]}
        for r in fam if r["status"] == "new" and r["raw_p_below_0.05"] == "yes" and r["corrected_p_below_0.05"] != "yes"]
    out["submitted_family_rows_significant_before_correction_only"] = [
        {"number": r["number"], "description": r["description"], "raw_p": r["raw_p"], "raw_p_bound": r["raw_p_bound"],
         "corrected_p": r["corrected_p"], "status": r["status"], "corrected_p_below_0.05": r["corrected_p_below_0.05"]}
        for r in fam if r["status"] != "new" and r["raw_p_below_0.05"] == "yes" and r["corrected_p_below_0.05"] != "yes"]
    return out


def reading_rules(rows, k):
    by_num = {id(r): r for r in rows}
    gs = []
    for r in EXTRA["genestd_rows"]:
        gs.append({"pair": r["_extra"]["pair"], "number": r["number"], "rho": r["value"], "n": r["n"],
                   "fisher_interval": r["_extra"]["ci_fisher"], "interval_excludes_zero": r["_extra"]["ci_excludes_zero"],
                   "raw_p": r["raw_p"], "corrected_p": r["corrected_p"], "significant_after_correction": r["corrected_p_below_0.05"] == "yes"})
    n_excl = sum(1 for g in gs if g["interval_excludes_zero"])
    n_sig = sum(1 for g in gs if g["significant_after_correction"])
    rhos = [g["rho"] for g in gs]
    adj = []
    for r in EXTRA["adjusted_rows"]:
        adj.append({"pair": r["_extra"]["pair"], "number": r["number"], "adjusted_rho": r["value"], "n": r["n"],
                    "interval": r["_extra"]["ci_fisher"], "interval_excludes_zero": r["_extra"]["ci_excludes_zero"],
                    "raw_p": r["raw_p"], "raw_p_with_n_minus_5_df": r["_extra"]["p_with_n_minus_5_df"],
                    "corrected_p": r["corrected_p"], "significant_after_correction": r["corrected_p_below_0.05"] == "yes"})
    hd = {}
    for r in EXTRA["harmonized_rows"]:
        e = r["_extra"]
        key = (e["measure"], "adjusted" if e["adjusted"] else "unadjusted")
        hd.setdefault(key, []).append({"pairing": e["pairing"], "number": r["number"], "rho": r["value"], "raw_p": r["raw_p"],
                                       "corrected_p": r["corrected_p"],
                                       "significant_after_correction": r["corrected_p_below_0.05"] == "yes"})
    hd_out = [{"measure": m, "version": v, "pairings_with_corrected_p_below_0.05": sum(1 for x in lst if x["significant_after_correction"]),
               "of": len(lst), "pairings": lst} for (m, v), lst in hd.items()]
    return {
        "gene_standardized_four_pairs": {
            "pairs": gs, "pairs_whose_interval_excludes_zero": n_excl, "pairs_significant_after_correction": n_sig, "of": len(gs),
            "rho_range": [min(rhos), max(rhos)],
            "abstract_branch": ("all four significant after correction: the abstract keeps 'are correlated across all four pairs'"
                                if n_sig == len(gs) else
                                "not all four significant after correction: the abstract describes the agreement by its range of "
                                "rho, and Results 4 gives both counts")},
        "gene_standardized_adjusted": {"pairs": adj,
                                       "pairs_whose_interval_excludes_zero": sum(1 for a in adj if a["interval_excludes_zero"]),
                                       "pairs_significant_after_correction": sum(1 for a in adj if a["significant_after_correction"])},
        "harmonized_design": hd_out}


def text_changes(rows, k):
    by = {r["number"]: r for r in rows}

    def cp(tid):
        r = by[tid]
        return {"row": tid, "submitted_raw_p": r["submitted_raw_p"], "submitted_corrected_p_k55": r["submitted_corrected_p_k55"],
                "raw_p": r["raw_p"], "raw_p_how": r["raw_p_how"], "corrected_p": r["corrected_p"],
                "k_times_raw_p_before_the_cap": k * float(r["raw_p"]), "corrected_p_below_0.05": r["corrected_p_below_0.05"]}
    return {
        "manuscript_source_line_84_pdf_lines_288_289": {"printed": "raw p = 0.0043 becomes 0.2365 corrected (human-macaque, 12 types)", **cp("T12")},
        "manuscript_source_line_100_pdf_lines_379_380": {"printed": "(0.484 and 0.193): the within-human control 0.607 and the six-type cross-species value 0.317",
                                                         "first": cp("T16"), "second": cp("T17")},
        "S1_Text_line_58": {"printed": "Bonferroni p = 0.2365 across the k = 55 inferential family", **cp("T12")},
    }


def upper_bound(rows, k):
    """The family size if every single p-value of every listed post-submission test were a family member."""
    rc = EXTRA["rv6_counts"]
    fam_new = [r for r in rows if r["class"] == "family" and r["status"] == "new"]

    def nfam(pred):
        return sum(1 for r in fam_new if pred(r))
    items = []

    def item(test, total, in_family, how):
        items.append({"test": test, "p_values": total, "of_which_family_rows": in_family, "added_to_the_family": total - in_family, "how_counted": how})
    item("RV2, marker-similarity null, both sweeps", 40, 2,
         "40 runs with one permutation p each (K = 1 is the same partition under both linkages); family rows: T67 and the "
         "correlation-linkage K = 15 row of block B")
    item("RV6, basal-ganglia grid (S14 Table)", rc["s14_cells"], 3, "36 cells; 3 are the family rows of block C")
    item("RV6, Macaca mulatta restriction", rc["mulatta_cells"], 0, "24 cells")
    item("RV6, ontology restriction", rc["ontology_cells"], 0, "36 cells (strict reading)")
    item("RV6, length projection", rc["length_projection_residualized_p_values"], 0,
         f"{rc['length_projection_primate_rows']} rows of the three primate pairs (log-length and raw-length variants) x the "
         f"residualized p before and after rotation; the base p of each row repeats a cell of the grid and is not counted")
    item("RV6, well-sampled-type restriction", rc["lowN_cells"], 0, "6 cells (post-rotation p; no pre-rotation p is stored)")
    item("RV6, per-type length correlations", rc["per_type_length_tests_W0"] + rc["per_type_length_tests_W2"], 0,
         "one Spearman test per type, pair and length measure, under both weightings: (55 + 52 + 52) x 2 x 2; the per-type "
         "p-values are not stored one by one, only the share below 0.05")
    item("RV6, pooled length correlations", rc["pooled_length_correlations"], 0, "3 pairs x 2 measures x 2 weightings, each with a stored pooled p")
    item("RV6, Layer 1 configuration test (Human-Macaque, pooled and restricted)", rc["layer1_configuration_p_values"], 0, "2 stored permutation p-values")
    item("RV7, harmonized-design agreement in the basal ganglia", 36, nfam(lambda r: r["source_file"] == RV7),
         "3 pairings x 6 measures x unadjusted and adjusted, each a correlation with an interval (rule F1)")
    item("G2 and C3 of Gate 2, cortex designs (S16 Table)", EXTRA["s16_cortex_correlations"], 0,
         "7 comparisons x 6 measures x unadjusted and adjusted, each a correlation with an interval (rule F1); no p is stored")
    item("1b and RV10, alternative measures", 30, 20,
         "20 cross-atlas correlations (family); 10 more for context in RV10 (X as it comes, two file sets x 5 measures)")
    item("V3 and RV18, adjusted gene-standardized agreement", 8, 4,
         "4 family rows; reading B of the pan-Census covariate and three variants of the adjustment (RV18, no rule)")
    rv16_total = 0
    for blk in list(jget(RV16, ["step2_3_independent_same_species_baselines"]).values()) + \
            list(jget(RV16, ["step4_context_baselines_sharing_an_arm"]).values()) + \
            [jget(RV16, ["step4_context_mouse_cell_atlas_on_its_nonzero_genes_no_rule"])]:
        for meas, m in blk["by_measure"].items():
            same = m["max_abs_diff_between_the_two_primary_vectors"] == 0.0
            rv16_total += 1 if same else 2
    item("RV16, same-species baselines", rv16_total, nfam(lambda r: r["source_file"] == RV16),
         "stored Spearman p-values of the two independent baselines, the five context baselines and the Mouse Cell Atlas "
         "variant, five measures each; a measure that does not depend on the way step 1 is taken is counted once")
    item("RV17, variance components", 4, 2,
         "Kendall's W on the complete block (permutation p: family; chi-square p), W over all 17 types (permutation p), top-set "
         "overlap (permutation p: family)")
    c14 = EXTRA["rv14_counts"]
    item("RV14, Layer 2 sensitivity on the primary pair",
         c14["adjusted_label_shuffle_p"] + c14["adjusted_random_rotation_p"] + 9 + 18, 6,
         "adjusted: 18 label-shuffle p (6 family) and 9 random-rotation p; unadjusted on the cells kept under B and C: 6 + 3 "
         "(one run); two variants run as checks: 18. The unadjusted run on all cells is the deposited one and is not counted here")
    item("RV15, Layer 2 sensitivity on the basal ganglia", EXTRA["rv15_counts"]["adjusted_p"] + 36, 9,
         "108 p-values of the three versions (9 family) and 36 of the unadjusted statistic on the types and nuclei kept under B and C")
    item("G3, composition-matched fits", 10, 1, "ten permutation p-values, one per fit; the log1p composition-matched cross-species fit is the family row")
    item("RV13 and RV3, precision against rank shift", 7, 1,
         "RV13's value (T59, corrected); its two one-substitution values; RV3's four sensitivity and context values. RV3's "
         "primary value is superseded by RV13 and is not counted")
    item("RV9, RV10, RV11: the scripts' own ranking correlations with the primary", 3, 0,
         "MCA x HCA, pan-Census (as the deposited script computes it) and mouse lemur, each with a stored p on the corrected data")
    item("RV8, RV9, RV10, RV11, RV19, V8: the corrected values themselves", 0, 0,
         "they replace submitted family rows one for one (T13, T16, T17, T22 to T26, T28) or are the within-human control of block B; "
         "no row is added")
    item("V6, V7, 1e, 1d, V4, RV1, L5(a), RV5", 0, 0, "no p-value stored (descriptive rows)")
    added = sum(i["added_to_the_family"] for i in items)
    per_type = rc["per_type_length_tests_W0"] + rc["per_type_length_tests_W2"]
    return {"family_size": k, "added": added, "upper_bound": k + added,
            "upper_bound_without_the_per_type_length_tests": k + added - per_type, "items": items,
            "definition": ("family size + every further p-value that the stored result of a listed post-submission test holds "
                           "for the normalization and reading the paper reports, plus one for every correlation it reports with an "
                           "interval (rule F1). Reproductions of deposited values, superseded columns and the other two columns of "
                           "RV6 are not counted.")}


# ---------------------------------------------------------------------------------------------------------------
# output
# ---------------------------------------------------------------------------------------------------------------
def fmt(v, col):
    if v is None or v == "":
        return ""
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, float):
        if col in ("raw_p", "corrected_p", "submitted_raw_p_stored"):
            return f"{v:.6g}"
        return f"{v:.6g}"
    return str(v)


def write_outputs(rows, k, summary, rules, texts, ub):
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(COLUMNS)
        for r in rows:
            w.writerow([fmt(r[c], c) for c in COLUMNS])

    def clean(r):
        d = {c: r[c] for c in COLUMNS}
        if r.get("_p_exact") is not None:
            d["raw_p_as_a_fraction"] = f"{r['_p_exact'].numerator}/{r['_p_exact'].denominator}"
        return d
    doc = {
        "what": "Draft of the test inventory of the revised paper (brief 8, step 1). Not the S13 file: a draft for the adviser.",
        "script": REV + "s13_inventory_draft.py",
        "plan": "analysis/redteam/revision/PLAN.md, 'Brief 8: the test inventory of the revised paper' (commit 06853f5)",
        "date": datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z"),
        "environment": {"python": sys.version.split()[0], "numpy": np.__version__, "scipy": scipy.__version__},
        "correlation_p_function": "scipy.stats.spearmanr (two-sided), the function behind the submitted rows T25 to T28",
        "family_size": k,
        "corrected_p": "min(1, family size x raw p); a raw p at a permutation floor is a bound (raw_p_bound '<=')",
        "columns": COLUMNS,
        "rows": [clean(r) for r in rows],
        "summary": summary,
        "reading_rules": rules,
        "corrected_p_printed_in_the_submitted_texts": texts,
        "upper_bound": ub,
        "kind_3b_rows_with_a_rounded_rho": ROUNDING,
        "stop_point_3_submitted_family_rows_whose_stored_raw_p_differs": STOP3,
        "block_B_rows_with_no_stored_p_carrying_the_printed_bound": PRINTED_BOUND_NO_STORED_P,
        "submitted_family_rows_with_no_stored_result_located": NOT_LOCATED,
        "submitted_family_rows_with_no_stored_number_recomputed_from_per_type_tables": NO_SCALAR,
        "checks": CHECKS,
        "files_read_sha256": FILES_READ,
    }
    OUT_JSON.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    rows, k = assemble()
    summary = summarize(rows, k)
    rules = reading_rules(rows, k)
    texts = text_changes(rows, k)
    ub = upper_bound(rows, k)
    write_outputs(rows, k, summary, rules, texts, ub)
    bad = [c for c in CHECKS if not c["ok"]]
    print(f"rows {len(rows)} | family size {k} | by class {summary['counts_by_class']} | by status {summary['counts_by_status']}")
    print(f"family by block {summary['family_by_block']}")
    print(f"checks {len(CHECKS)}, failed {len(bad)} | stop point 3 rows {len(STOP3)} | not located {NOT_LOCATED}")
    print(f"corrected p below 0.05: {len(summary['corrected_below_0.05'])} rows; smallest headroom {summary['smallest_headroom']}")
    print(f"upper bound {ub['upper_bound']} (without the per-type length tests {ub['upper_bound_without_the_per_type_length_tests']})")
    if k > GUARD:
        print(f"STOP POINT 2: the family size {k} exceeds {GUARD}")
        sys.exit(2)
    sys.exit(1 if bad else 0)
