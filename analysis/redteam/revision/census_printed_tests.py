#!/usr/bin/env python
"""census_printed_tests.py: brief 8, census pass, step 2. Every printed p-value and every statement of significance
without a number, with the row it maps to or the census rule that classifies it.

Paper PONE-D-26-42571, revision. Rules: analysis/redteam/revision/PLAN.md, "Brief 8, amendment 3 (2026-11-21): rulings on
item 8 of the ruling pass, and the census" (commit 0820a45): the scope of "prints", the census rules P1 to P5 and the
rulings A to G.

Four sources, as the brief lists them:
  1. the supporting tables as submitted (S1 to S7 and S9 to S14; the paper has no S8 Table), every sheet and file:
     every cell that prints a p, a q or a significance mark. Read here, cell by cell.
  2. the figure panels of Fig 1 to Fig 5 and S1 Fig to S5 Fig: every p, q, "n.s." or significance mark drawn in a
     panel. Located by two delegated read-only passes (producing script, line, and what the rendered file shows);
     this script re-reads every cited source line and every stored value itself.
  3. statements without a number in the manuscript with its captions, S1 Text and S2 Text. Located by a delegated
     read-only pass; this script checks that every quote stands on the line cited.
  4. the printed p-values of the three texts that the ruling pass read (129 matches of its search pattern).

Outcome of a line: "row" (it is the p or the statement of an existing row); "P1 i" to "P1 iv" (no row; noted in the
row named); "P2" (a cell of a sweep or grid: the pass-rate row named, or a new one); "P3" (a magnitude: a descriptive
row); "joins (P4)" (a test of the paper with no row); "borderline (P5)" (both answers given; not applied); "not a
test" (a match of the search pattern that is not the p of a comparison: a definition, a legend key, a title).

It runs no analysis and writes census_printed_tests.csv and census_printed_tests.json beside itself.

Run:  .venv/bin/python -I -B analysis/redteam/revision/census_printed_tests.py
"""
from __future__ import annotations

import sys

sys.dont_write_bytecode = True

import csv
import datetime
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REV = "analysis/redteam/revision/"
OUT_CSV = HERE / "census_printed_tests.csv"
OUT_JSON = HERE / "census_printed_tests.json"
RULED_CSV = REV + "s13_inventory_ruled.csv"
SUPP = "docs/supplementary_materials/"
TEXTS = {"manuscript": "docs/submission/plosone/manuscript_combined.txt", "S1 Text": "docs/submission/plosone/S1_Text.txt",
         "S2 Text": "docs/submission/plosone/S2_Text.txt"}

COLUMNS = ["id", "source", "source_file", "where", "what_is_tested", "printed", "stored_p", "stored_file", "outcome", "row",
           "new_row_key", "borderline_key", "kept_out_key", "kept_out_p_values", "note"]
OUTCOMES = ["row", "P1 i", "P1 ii", "P1 iii", "P1 iv", "P2", "P3", "joins (P4)", "borderline (P5)", "not a test"]

LINES = []
CHECKS = []
FILES_READ = {}
_CACHE = {}


def check(name, ok, detail=""):
    CHECKS.append({"check": name, "ok": bool(ok), "detail": str(detail)})
    if not ok:
        print(f"CHECK FAILED: {name}: {detail}", file=sys.stderr)
    return bool(ok)


def note_file(rel):
    if rel not in FILES_READ:
        FILES_READ[rel] = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def text_lines(rel):
    if rel not in _CACHE:
        note_file(rel)
        _CACHE[rel] = (ROOT / rel).read_text(encoding="utf-8").split("\n")
    return _CACHE[rel]


def csv_rows(rel):
    if rel not in _CACHE:
        note_file(rel)
        with open(ROOT / rel, newline="", encoding="utf-8") as fh:
            _CACHE[rel] = list(csv.DictReader(fh))
    return _CACHE[rel]


def jload(rel):
    if rel not in _CACHE:
        note_file(rel)
        _CACHE[rel] = json.loads((ROOT / rel).read_text())
    return _CACHE[rel]


def jget(rel, path):
    o = jload(rel)
    for p in path:
        o = o[p]
    return o


RULED = {r["number"]: r for r in csv_rows(RULED_CSV)}


def desc(rows):
    """What is tested, from the ruled table: the description of the row or rows."""
    nums = [x.strip() for x in rows.split(",") if x.strip()]
    for n in nums:
        assert n in RULED, n
    if len(nums) == 1:
        return RULED[nums[0]]["description"]
    return "; ".join(f"{n}: {RULED[n]['description']}" for n in nums)[:600]


KEPT_OUT = {}      # key -> number of p-values that R0, P1 or P3 keeps out of the family (each key counted once)


def add(source, source_file, where, printed, outcome, row="", what="", stored_p="", stored_file="", new_row_key="", note="",
        kept_key="", kept_n=1, borderline_key=""):
    """One census line. kept_key names the p-value (or group of p-values) that a P1 or P3 outcome keeps out of the
    family; a key is counted once however many places print it."""
    assert outcome in OUTCOMES, outcome
    if row:
        for n in [x.strip() for x in row.split(",")]:
            assert n in RULED, (n, where)
    if outcome.startswith("P1") or outcome == "P3":
        assert kept_key, (where, outcome)
    else:
        assert not kept_key, (where, outcome)
    first = bool(kept_key) and kept_key not in KEPT_OUT
    if first:
        KEPT_OUT[kept_key] = {"p_values": kept_n, "rule": outcome, "row": row, "first_line": f"C{len(LINES) + 1:03d}"}
    if outcome == "row" and row in RULED and not stored_p:      # the stored p behind the printed value of one row
        r_ = RULED[row]
        stored_p = r_["submitted_raw_p_stored"] or r_["raw_p"]
        stored_file = stored_file or (r_["source_file"] if not r_["submitted_raw_p_stored"] else "")
    if stored_file:
        for f in [x.strip() for x in stored_file.split(";")]:
            if (ROOT / f).is_file():
                note_file(f)
    LINES.append({"id": f"C{len(LINES) + 1:03d}", "source": source, "source_file": source_file, "where": where,
                  "what_is_tested": what or (desc(row) if row else ""), "printed": printed, "stored_p": stored_p,
                  "stored_file": stored_file, "outcome": outcome, "row": row, "new_row_key": new_row_key,
                  "borderline_key": borderline_key, "kept_out_key": kept_key, "kept_out_p_values": (kept_n if first else (0 if kept_key else "")), "note": note})
    return LINES[-1]


def fnum(x):
    return f"{float(x):.6g}"


# ===============================================================================================================
# 1. The supporting tables as submitted
# ===============================================================================================================
TABLES_READ = []


def table_note(name, files, cells, what):
    TABLES_READ.append({"table": name, "files": files, "cells_that_print_a_p_q_or_mark": cells, "what": what})


def tables():
    import openpyxl
    n0 = len(LINES)
    # ---- S1 Table: three sheets
    rel = SUPP + "table_S1.xlsx"
    note_file(rel)
    wb = openpyxl.load_workbook(ROOT / rel, read_only=True, data_only=True)
    check("S1 Table has three sheets", wb.sheetnames == ["Biological Predictors", "Cross-Atlas Ranking", "Three-Species Summary"], str(wb.sheetnames))
    uni_rel = "analysis/biological_predictors/univariate_correlations.csv"
    uni = {r["feature"]: r for r in csv_rows(uni_rel)}
    t47_rel = "output/phase2/diagnostics/expression_level_vs_rigidity/correlations.csv"
    t47 = {r["column"]: r for r in csv_rows(t47_rel)}
    # feature -> (outcome, row, note); the eleven without a row join by ruling E
    known = {"Is progenitor": ("row", "T40", "the row reads this file"),
             "Inter-donor variance": ("row", "T46", "the same value and p as the row, which reads its own result file"),
             "Chromatin conservation": ("row", "T49", "the same |rho| and p as the row; the row prints the opposite sign (it is stored against minus the residual)"),
             "Mean expression level": ("P1 iv", "T47", "one of the 11 sub-tests of T47, on the same per-type column (avg_mean_expr)")}
    feats = list(wb["Biological Predictors"].iter_rows(values_only=True))
    check("S1 Table, predictor sheet: header and 15 features", feats[0][:3] == ("Feature", "Spearman_rho", "p_value") and len(feats) == 16)
    n_join = 0
    for i, f in enumerate(feats[1:], 2):
        name, rho, p, n, mark = f[0], float(f[1]), float(f[2]), f[3], f[4] or ""
        u = uni[name]
        check(f"S1 predictor '{name}': the sheet prints the stored value", abs(float(u["spearman_rho"]) - rho) < 5e-5 and abs(float(u["p_value"]) - p) < 5e-5)
        printed = f"rho = {rho:+.4f}, p = {p:.4f}, n = {n}" + (f"; Notes: '{mark}'" if mark else "")
        if name in known:
            oc, row, nt = known[name]
            if name == "Mean expression level":
                s = t47[u["column"]]
                check("S1 'Mean expression level' is the sub-test of T47 on the same column",
                      abs(float(s["rho"]) - float(u["spearman_rho"])) < 1e-12 and abs(float(s["pval"]) - float(u["p_value"])) < 1e-12)
            add("table", rel, f"sheet 'Biological Predictors', row {i} ({name})", printed, oc, row=row,
                what=f"Spearman correlation of the per-type feature '{name}' with the Procrustes residual (35 types)",
                stored_p=fnum(u["p_value"]), stored_file=uni_rel, note=nt,
                kept_key="sub-tests of T47 beyond the one the row shows" if oc == "P1 iv" else "", kept_n=10)
        else:
            n_join += 1
            add("table", rel, f"sheet 'Biological Predictors', row {i} ({name})", printed, "joins (P4)",
                what=f"Spearman correlation of the per-type feature '{name}' with the Procrustes residual (35 types)",
                stored_p=fnum(u["p_value"]), stored_file=uni_rel, new_row_key=f"ruling E: {name}",
                note="ruling E of amendment 3: joins, one row")
    check("S1 predictor sheet: eleven features join by ruling E", n_join == 11, str(n_join))
    rk = list(wb["Cross-Atlas Ranking"].iter_rows(values_only=True))
    check("S1 Table, sheet 'Cross-Atlas Ranking': ranks only, no p column", "p" not in " ".join(str(c).lower() for c in rk[0]).split("_"))
    ts = list(wb["Three-Species Summary"].iter_rows(values_only=True))
    for i, (r, row) in enumerate(zip(ts[1:], ("T01", "T12", "T13")), 2):
        add("table", rel, f"sheet 'Three-Species Summary', row {i} ({r[0]})", f"obs/null = {r[4]}, p = {r[5]}", "row", row=row,
            stored_p=RULED[row]["submitted_raw_p_stored"], stored_file=RULED[row]["source_file"] if row != "T13" else "analysis/mouse_lemur/procrustes_results.json",
            note="the submitted value; the row now carries the corrected one" if row == "T13" else "")
    table_note("S1 Table", [rel], 18, "sheet 1: 15 correlations with p; sheet 2: ranks, no p; sheet 3: three p-values")

    # ---- S2 Table: two sheets
    rel = SUPP + "table_S2.xlsx"
    note_file(rel)
    wb = openpyxl.load_workbook(ROOT / rel, read_only=True, data_only=True)
    sim = {r[0]: r for r in wb["Simulation Parameters"].iter_rows(values_only=True)}
    add("table", rel, "sheet 'Simulation Parameters', false_positive_rate (alpha=0.05)", f"{sim['false_positive_rate (alpha=0.05)'][1]}", "row", row="T63",
        note="a rejection rate under the null over the simulated null replicates; the descriptive row T63")
    add("table", rel, "sheet 'Simulation Parameters', false_positive_rate (alpha=0.01)", f"{sim['false_positive_rate (alpha=0.01)'][1]}", "row", row="T63",
        what="the same simulated null replicates as T63, read at a second threshold",
        note="the calibration check of the descriptive row T63 at a second threshold (alpha = 0.01): a rejection rate, not a p-value")
    add("table", rel, "sheet 'Simulation Parameters', null_p_value_mean", f"{sim['null_p_value_mean'][1]}", "row", row="T63",
        what="the mean p of the same simulated null replicates as T63 (expected 0.5)",
        note="a summary of the null replicates of the descriptive row T63, not the p of a comparison")
    add("table", rel, "sheet 'Simulation Parameters', detection_power (35 types, signal=3.0)", f"{sim['detection_power (35 types, signal=3.0)'][1]}", "P2",
        what="simulation: share of replicates in which the planted configuration is detected (permutation test per replicate)",
        new_row_key="P2: simulation detection power", note="a pass rate over simulated replicates of one test; no row in the ruled table")
    check("S2 Table, sheet 'Bootstrap Ranking CIs': no p column",
          not any("p" == str(c).lower() or "p_value" in str(c).lower() for c in next(wb["Bootstrap Ranking CIs"].iter_rows(values_only=True))))
    table_note("S2 Table", [rel], 4, "sheet 1: two rejection rates, a mean null p and a detection rate; sheet 2: intervals, no p")

    # ---- S3 Table: one note cell
    rel = SUPP + "table_S3.csv"
    s3 = csv_rows(rel)
    cell = [r for r in s3 if r["Cell Type"].startswith("CellHint unharmonized")]
    check("S3 Table: one note row that prints two p-values", len(cell) == 1 and "p = 0.156" in cell[0]["Annotation Mapping Notes"] and "p = 0.62" in cell[0]["Annotation Mapping Notes"])
    chj = "output/validation/cellhint_replication/cellhint_replication.json"
    orig = jget(chj, ["rigidity_ranking"])
    check("the 'original' CellHint ranking correlation is stored as rho -0.386, p 0.156",
          round(orig["rho"], 3) == -0.386 and round(orig["p_value"], 3) == 0.156, str(orig))
    add("table", rel, "row 'CellHint unharmonized (aggregate)', notes", "Spearman rho = -0.386, p = 0.156, n = 15", "P1 iii", row="T27",
        what="CellHint ranking correlation with the primary ranked on the 35-type fit (the 'original' value)",
        stored_p=fnum(orig["p_value"]), stored_file=chj, kept_key="the 'original' CellHint ranking correlation (rho -0.386)",
        note="ruling C: presented as superseded by T27 ('Analytic artifact ... superseded by the matched 15-type baseline')")
    add("table", rel, "row 'CellHint unharmonized (aggregate)', notes", "(rho = -0.139, p = 0.62) in Table 1 T27", "row", row="T27",
        stored_p=RULED["T27"]["raw_p"], stored_file=RULED["T27"]["source_file"])
    table_note("S3 Table", [rel], 2, "one note cell with two p-values; the other cells are ranks and text")

    # ---- S4 Table: five rows
    rel = SUPP + "table_S4.csv"
    s4 = csv_rows(rel)
    s4map = [("Original", "P1 iii", "T27", "ruling C: the 'original' value, presented as superseded by T27"),
             ("Level 0", "row", "T27", ""), ("Level 1", "row", "T97", ""), ("Level 2", "row", "T98", ""),
             ("Level 3", "P1 ii", "T98", "ruling C: the Level 2 computation under a second label ('identical to Level 2')")]
    check("S4 Table: five rows in the expected order", [r["Harmonization level"].split(" (")[0] for r in s4] == [m[0] for m in s4map])
    sens = csv_rows("analysis/harmonized_replication/sensitivity_analysis.csv")
    for r, (lab, oc, row, nt) in zip(s4, s4map):
        stored, sfile = "", ""
        if lab == "Original":
            stored, sfile = fnum(orig["p_value"]), chj
        elif lab == "Level 3":
            l3 = [x for x in sens if x["level"].startswith("3") and x["seed"] == "42"]
            check("S4 Level 3: one stored row at seed 42 with the printed rho and p", len(l3) == 1 and round(float(l3[0]["rho"]), 3) == -0.042 and round(float(l3[0]["p_value"]), 3) == 0.897)
            stored, sfile = fnum(l3[0]["p_value"]), "analysis/harmonized_replication/sensitivity_analysis.csv"
        else:
            stored, sfile = RULED[row]["raw_p"], RULED[row]["source_file"]
        add("table", rel, f"row '{r['Harmonization level']}'", f"rho = {r['Spearman rho']}, p = {r['p-value']}, n = {r['n_types']}", oc, row=row,
            what=("CellHint ranking correlation, " + r["Harmonization level"]) if oc != "row" else "", stored_p=stored, stored_file=sfile, note=nt,
            kept_key={"Original": "the 'original' CellHint ranking correlation (rho -0.386)", "Level 3": "CellHint Level 3, seed 42 (one of the 81)"}.get(lab, ""))
    table_note("S4 Table", [rel], 5, "five correlations with p")

    # ---- S5, S6, S7: no p
    for name, rel_ in (("S5 Table", SUPP + "table_S5.csv"), ("S7 Table", SUPP + "table_S7_layer1_housekeeping_exclusion.csv")):
        hdr = list(csv_rows(rel_)[0].keys())
        check(f"{name}: no column prints a p or a q", not any(re.search(r"(^|_)(p|q)(_|$)|p_value|pval", h.lower()) for h in hdr), str(hdr))
        table_note(name, [rel_], 0, "columns: " + ", ".join(hdr))
    rel = SUPP + "Table_S6_CPC1_driver_genes.xlsx"
    note_file(rel)
    wb = openpyxl.load_workbook(ROOT / rel, read_only=True, data_only=True)
    hdrs = {ws.title: [str(c) for c in next(ws.iter_rows(values_only=True))] for ws in wb.worksheets}
    check("S6 Table: no sheet has a p or q column", not any(re.search(r"(^|_)(p|q)(_|$)|p_value|pval", h.lower()) for hs in hdrs.values() for h in hs), str(hdrs))
    table_note("S6 Table", [rel], 0, f"{len(hdrs)} sheets, no p or q column")

    # ---- S9 Table: two files
    rel = SUPP + "table_S9_genestd_standardization.csv"
    s9 = csv_rows(rel)
    gs = "analysis/sensitivity_analyses/genestd_results.json"
    check("S9 Table: three rows (primary, A, B) with a p column", len(s9) == 3 and "layer1_p" in s9[0])
    add("table", rel, f"row '{s9[0]['scheme']}'", f"obs/null = {s9[0]['layer1_obs_null']}, p {s9[0]['layer1_p']}", "P1 i", row="T01",
        what="Layer 1 on the primary pair at 100,000 permutations (the base run of the standardization script)",
        stored_p="not stored (the base run stores obs/null only)", stored_file=gs,
        kept_key="T01's test at 100,000 permutations, base run of the standardization script",
        note="the test of T01 at 100,000 permutations in place of 1,000,000; no row")
    for r, row, key in ((s9[1], "T88", "A"), (s9[2], "T89", "B")):
        add("table", rel, f"row '{r['scheme']}'", f"obs/null = {r['layer1_obs_null']}, p {r['layer1_p']}", "row", row=row,
            stored_p=fnum(jget(gs, ["layer1", key, "p_value"])), stored_file=gs)
    rel2 = SUPP + "table_S9_schemeB_CPC1_markers.csv"
    check("S9 Table, second file: two columns, no p", list(csv_rows(rel2)[0].keys()) == ["cell_type", "variantB_CPC1_rank1_driver"])
    table_note("S9 Table", [rel, rel2], 3, "first file: three p-values; second file (CPC1 drivers under Scheme B): no p")

    # ---- S10 Table
    rel = SUPP + "table_S10_markernull.csv"
    s10 = csv_rows(rel)
    mn = "analysis/sensitivity_analyses/markernull_results.json"
    ws_ = jget(mn, ["ward_sweep"])
    lin = jget(mn, ["anchors", "lineage"])
    s10map = {"Unrestricted (K=1 anchor)": ("P1 i", "T01", fnum(ws_["1"]["p_100k"]), "ruling D: T01 at 100,000 permutations in place of 1,000,000; also the K = 1 cell of both sweeps (T108, T109)"),
              "Lineage (5 blocks, anchor)": None,
              "Marker-similarity K=5 (Ward)": ("P2", "T108", fnum(ws_["5"]["p_100k"]), "ruling D: a cell of the Ward sweep"),
              "Marker-similarity K=8 (Ward)": ("P2", "T108", fnum(ws_["8"]["p_100k"]), "ruling D: a cell of the Ward sweep"),
              "Marker-similarity K=10 (Ward)": ("P2", "T108", fnum(ws_["10"]["p_100k"]), "ruling D: a cell of the Ward sweep"),
              "Marker-similarity K=15 (Ward)": ("row", "T67", fnum(ws_["15"]["p_100k"]), ""),
              "Marker-similarity K=15 (correlation linkage)": ("row", "T70", fnum(jget(mn, ["correlation_linkage", "15", "p_100k"])), ""),
              "Monotonicity: residual vs marker-distinctness (Spearman)": ("row", "T68", fnum(jget(mn, ["monotonicity", "spearman_p"])), "")}
    check("S10 Table: the eight rows expected", [r["partition"] for r in s10] == list(s10map))
    for r in s10:
        m = s10map[r["partition"]]
        if m is None:      # the lineage anchor: the test of T02, run again inside the marker-null script
            check("S10 lineage anchor: the marker-null file stores its obs/null at 10,000 permutations and no p", list(lin) == ["obs_null_10k"], str(lin))
            add("table", rel, f"row '{r['partition']}'", f"obs/null = {r['obs_null']}, p {r['p_100k']}", "P1 ii", row="T02",
                what="Lineage-stratified null (five blocks), run again as an anchor of the marker-null script (10,000 permutations)",
                stored_p="not stored (the anchor stores obs/null only)", stored_file=mn,
                kept_key="T02's test repeated as the anchor of the marker-null script",
                note="the computation of T02 printed in a second place (the marker-null script repeats it as an anchor); no row")
            continue
        oc, row, stored, nt = m
        add("table", rel, f"row '{r['partition']}'", f"obs/null = {r['obs_null']}, p = {r['p_100k']}", oc, row=row,
            what=("Marker-similarity-stratified null, " + r["partition"]) if oc != "row" else "", stored_p=stored, stored_file=mn, note=nt,
            kept_key="T01's test at 100,000 permutations, the K = 1 run of the marker-null script" if oc == "P1 i" else "")
    table_note("S10 Table", [rel], 8, "eight p-values")

    # ---- S11, S12: no p
    rel = SUPP + "table_S11_gene_conservation.csv"
    note_file(rel)
    with open(ROOT / rel, newline="", encoding="utf-8") as fh:
        hdr = next(csv.reader(fh))
    check("S11 Table: no column prints a p or a q", not any(re.search(r"(^|_)(p|q)(_|$)|p_value|pval", h.lower()) for h in hdr), str(hdr))
    table_note("S11 Table", [rel], 0, "one row per gene; columns: " + ", ".join(hdr))
    rel = SUPP + "table_S12_software_environment.csv"
    s12 = csv_rows(rel)
    check("S12 Table: software list, no p", list(s12[0].keys()) == ["Package", "Version", "Primary use"])
    table_note("S12 Table", [rel], 0, f"{len(s12)} packages with versions")

    # ---- S13 Table: the submitted inventory itself
    rel = SUPP + "table_S13_test_inventory.xlsx"
    note_file(rel)
    ws = openpyxl.load_workbook(ROOT / rel, read_only=True, data_only=True)["S13 Table"]
    n13, foot = 0, ""
    for r in ws.iter_rows(values_only=True):
        if isinstance(r[0], str) and re.fullmatch(r"T\d\d", r[0]):
            n13 += 1
            raw = "" if r[7] is None else str(r[7])
            bon = "" if r[8] is None else str(r[8])
            add("table", rel, f"row {r[0]}", f"raw p: {raw}; Bonferroni p: {bon}", "row", row=r[0], note="the row itself")
        elif r[0] and r[0] != "ID":
            foot = str(r[0])
    check("S13 Table: 64 rows and a footnote", n13 == 64 and foot.startswith("Bonferroni correction applied"))
    for row, pat, what in (("T44", r"T44: individual Fisher p-values for 6 niche gene sets \(([^)]*)\)", "the six sub-test p-values and 'all q > 0.05 after FDR'"),
                           ("T47", r"T47: 11 expression-level sub-tests, (all \|ρ\| < 0\.21, all p > 0\.2)", "'all |rho| < 0.21, all p > 0.2' over 11 sub-tests"),
                           ("T48", r"T48: best of 27 metric-threshold combinations \(([^)]*)\)", "the best of 27 sub-tests with its FDR q")):
        m = re.search(pat, foot)
        check(f"S13 footnote: the sentence on {row} is found", bool(m))
        add("table", rel, f"footnote, {row}", m.group(1) if m else "", "P1 iv", row=row, what=f"sub-tests of {row}: {what}",
            kept_key=f"sub-tests of {row} beyond the one the row shows", kept_n={"T44": 5, "T47": 10, "T48": 26}[row],
            note="sub-tests of a row that the submitted footnote names as reporting a range or a bound")
    table_note("S13 Table", [rel], 67, "the 64 rows of the submitted inventory and three footnote sentences with p or q")

    # ---- S14 Table: 18 rows, two p columns
    rel = SUPP + "table_S14_layer2_dimension.csv"
    s14 = csv_rows(rel)
    check("S14 Table: 18 rows with p_pre and p_post", len(s14) == 18 and {"p_pre", "p_post"} <= set(s14[0]))
    fam = {"Human-Macaque": "T99", "Human-Marmoset": "T100", "Macaque-Marmoset": "T101"}
    nfam = 0
    for i, r in enumerate(s14, 2):
        for arm in ("pre", "post"):
            is_fam = r["weighting"] == "W0_unscaled" and r["k"] == "5" and arm == "post"
            nfam += is_fam
            add("table", rel, f"row {i} ({r['pair']}, {r['weighting']}, k = {r['k']}), p_{arm}", f"S = {float(r['S_' + arm]):.4f}, p = {fnum(r['p_' + arm])}",
                "row" if is_fam else "P2", row=fam[r["pair"]] if is_fam else "T102",
                what="" if is_fam else f"Layer 2 basal-ganglia grid, {r['pair']}, {r['weighting']}, k = {r['k']}, {arm}-rotation",
                stored_p=fnum(r["p_" + arm]), stored_file=RULED["T102"]["source_file"],
                note=("the family cell (unscaled, k = 5, after rotation); the table prints the value on the matrix as distributed, the row "
                      "carries RV6's") if is_fam else "a cell of the grid (T102)")
    check("S14 Table: three of its 36 p-values are the family cells T99 to T101", nfam == 3)
    table_note("S14 Table", [rel], 36, "18 rows x two p columns")
    return len(LINES) - n0


# ===============================================================================================================
# 4. The printed p-values of the three texts (the 129 matches of the ruling pass's search pattern)
# ===============================================================================================================
P_PATTERN = re.compile(r"(?<![A-Za-z])[pP]\s*(?:=|<|>|≤|≥|≈|~)\s*[0-9.]+(?:\s*[×x]\s*10\S*|e-?\d+)?|[pP][- ]values?|floor of|at the 10\S* floor|permutation floor")
DEF = ("not a test", "", "a sentence on how p-values are computed or reported; no comparison")
# (file, line) -> one entry per match on the line, in order. An entry is a row list ("T19,T20,T21"), or a tuple
# (outcome, row, note), or a list of such tuples when one printed p covers tests with different outcomes.
TEXT_MAP = {
    ("S1 Text", 7): ["T05"],
    ("S1 Text", 11): ["T02"],
    ("S1 Text", 13): [("row", "T67", "the threshold in 'no longer clears p = 0.05 at K = 15'; the row's p is printed in the manuscript"), "T68"],
    ("S1 Text", 15): ["T80", "T81", ("row", "T80,T81", "'clears its own null at the permutation floor under either resolution'")],
    ("S1 Text", 23): ["T82,T83", "T78,T79"],
    ("S1 Text", 29): [("P2", "T103", "'every permutation p at the 10^-4 floor': the cells of the Macaca mulatta restriction")],
    ("S1 Text", 33): ["T84,T85,T86,T87"],
    ("S1 Text", 39): ["T19", "T91"],
    ("S1 Text", 40): ["T20"], ("S1 Text", 41): ["T21"], ("S1 Text", 42): ["T22"], ("S1 Text", 43): ["T23"], ("S1 Text", 44): ["T24"],
    ("S1 Text", 46): ["T90"],
    ("S1 Text", 58): ["T12", ("row", "T12", "the corrected p of the row"), "T14", "T15"],
    ("S1 Text", 62): ["T52"],
    ("S1 Text", 78): [("row", "T67", "the threshold in 'no longer clears p = 0.05 at fifteen groups'")],
    ("S1 Text", 88): ["T59"],
    ("S1 Text", 94): ["T92"],
    ("S1 Text", 96): ["T93,T94"],
    ("S1 Text", 100): ["T95",
                       [("joins (P4)", "", "ruling A: the filtered pool against the expression-matched null", "ruling A", "",
                         {"what": "Transcription-factor conservation, filtered pool, against the expression-matched null (100,000 draws)",
                          "stored_p": "9.9999e-06 (1/100,001)", "stored_file": "analysis/conserved_contribution/breadth_sensitivity_results.json"}),
                        ("P1 i", "T93", "ruling B: the unfiltered pool against the expression-matched null at 100,000 draws", "",
                         "T93's test at 100,000 draws (one of the 81)", {"stored_p": "9.9999e-06 (1/100,001)", "stored_file": "analysis/conserved_contribution/breadth_sensitivity_results.json",
                          "what": "Transcription-factor conservation, unfiltered pool, expression-matched null, at 100,000 draws"}),
                        ("P1 i", "T94", "ruling B: the unfiltered pool against the joint null at 100,000 draws", "",
                         "T94's test at 100,000 draws (one of the 81)", {"stored_p": "9.9999e-06 (1/100,001)", "stored_file": "analysis/conserved_contribution/breadth_sensitivity_results.json",
                          "what": "Transcription-factor conservation, unfiltered pool, joint null, at 100,000 draws"})]],
    ("S1 Text", 106): [("P2", "T104", "'each at the floor of the 10,000-permutation test': the 36 cells of the ontology restriction")],
    ("manuscript", 22): ["T01", ("row", "T99,T100,T101", "the replication sentence of the abstract; the three cells the RV6 rule names")],
    ("manuscript", 49): ["T01"],
    ("manuscript", 52): ["T01", "T02", "T13"],
    ("manuscript", 54): ["T02", ("row", "T80,T81", "'conserved at the permutation floor on the reduced landmark sets'"), "T80,T81"],
    ("manuscript", 56): ["T13"],
    ("manuscript", 63): ["T31", "T30", "T74", ("row", "T76,T77", "'p = 0.065 pre-rotation and 0.089 post-rotation'")],
    ("manuscript", 66): ["T71", "T73", ("row", "T71,T72,T73,T74,T75,T30", "the legend of Fig 2B: 'with each permutation null and p-value'"),
                         ("P2", "T102", "the legend of Fig 2C: 'all p < 10^-4' over the basal-ganglia grid")],
    ("manuscript", 68): [("P2", "T102", "'each beyond its permutation null (all p < 10^-4; Fig 2C, S14 Table)'"),
                         ("not a test", "", "'Those p-values test each post-rotation statistic against ...': a sentence about the p-values of T102")],
    ("manuscript", 70): [("P2", "T105", "'still clears its null at p < 10^-4': the length-projection cells")],
    ("manuscript", 79): ["T19,T20,T21", "T22"],
    ("manuscript", 82): ["T19,T20,T21", "T22", "T22"],
    ("manuscript", 84): [("not a test", "", "'at six landmarks the permutation floor is unreachable by construction': no p"), "T90", "T12",
                         ("row", "T01,T19,T20,T21", "'The primary and the single-source replications survive that correction at their permutation floors'")],
    ("manuscript", 91): ["T59"], ("manuscript", 94): ["T59"],
    ("manuscript", 108): ["T92", "T93,T94"],
    ("manuscript", 150): ["T82,T83", "T84,T85"],
    ("manuscript", 154): [DEF, "T01", DEF, "T02"],
    ("manuscript", 158): ["T73", "T74", "T30", ("not a test", "", "'k/p = 0.152': p is the retained dimension here, not a p-value")],
    ("manuscript", 160): ["T79"],
    ("manuscript", 164): [("P2", "T102", "'remaining above its null (all p < 10^-4)' in every pair at every k")],
    ("manuscript", 166): [("P2", "T105", "'continues to clear its null at p < 10^-4': the length-projection cells")],
    ("manuscript", 168): [("P2", "T106", "'all p < 10^-4' in the well-sampled-type restriction")],
    ("manuscript", 176): [DEF, DEF],
    ("manuscript", 178): [DEF, DEF, DEF],
    ("manuscript", 190): ["T93"],
    ("manuscript", 262): [("not a test", "", "the title of reference 24"), ("not a test", "", "the title of reference 24")],
    ("manuscript", 295): ["T05", "T06", ("row", "T63", "'P-values uniformly distributed under the null; rejection rates match nominal levels'"), "T05"],
    ("manuscript", 298): ["T60", "T61", "T96", ("row", "T18", "'Twenty of 24 within-species pairs significant (p < 0.01)'"),
                          "T19", "T20", "T21", "T22", "T23", "T24", "T90", "T24",
                          ("not a test", "", "key to the significance marks of the panel: '*** p < 10^-4'"),
                          ("not a test", "", "key to the significance marks of the panel: '** p < 0.01'"),
                          ("not a test", "", "key to the significance marks of the panel: '* p < 0.05'"),
                          ("not a test", "", "key to the significance marks of the panel: 'n.s. p > 0.05'")],
    ("manuscript", 301): ["T59"],
    ("manuscript", 304): ["T17", "T16"],
    ("manuscript", 307): [("P2", "T108", "the legend of S5 Fig: 'beats the null (p < 0.05; K = 1-14)'"), "T68"],
    ("manuscript", 316): ["T58", "T21"],
    ("manuscript", 319): ["T27", "T97", "T98"],
    ("manuscript", 331): [[("row", "T88,T89", "'all p < 10^-5' for Schemes A and B"),
                           ("P1 i", "T01", "'all p < 10^-5' covers the primary (0.522) at 100,000 permutations as well", "",
                            "T01's test at 100,000 permutations, base run of the standardization script")]],
    ("manuscript", 334): [("P2", "T108", "'beats the marker-similarity null (p < 0.05) at every K from 1 through 14'"), "T67", "T70", "T68"],
    ("manuscript", 343): [DEF, DEF, DEF],
    ("manuscript", 346): [("not a test", "", "the caption of S14 Table names its p column")],
    ("S2 Text", 7): ["T69", "T66"],
    ("S2 Text", 13): [("P2", "T107", "'per-type p < 0.05 in every type': the per-type length correlations")],
}


def texts():
    n0 = len(LINES)
    n_matches = 0
    per_file = {}
    for name, rel in TEXTS.items():
        lines = text_lines(rel)
        for i, ln in enumerate(lines, 1):
            ms = list(P_PATTERN.finditer(ln))
            if not ms:
                continue
            spec = TEXT_MAP.get((name, i))
            if not check(f"{name} line {i}: {len(ms)} matches of the search pattern, each mapped", spec is not None and len(spec) == len(ms),
                         f"{len(ms)} matches, {0 if spec is None else len(spec)} mapped"):
                continue
            for m, entry in zip(ms, spec):
                n_matches += 1
                per_file[name] = per_file.get(name, 0) + 1
                ctx = (ln[max(0, m.start() - 70):m.start()] + "[[" + m.group(0) + "]]" + ln[m.end():m.end() + 30]).strip()
                entries = entry if isinstance(entry, list) else [entry]
                for e in entries:
                    if isinstance(e, str):
                        e = ("row", e, "")
                    oc, row, nt = e[0], e[1], e[2]
                    key = e[3] if len(e) > 3 else ""
                    kept = e[4] if len(e) > 4 else ""
                    extra = e[5] if len(e) > 5 else {}
                    add("text p", rel, f"line {i}", ctx, oc, row=row, new_row_key=key, note=nt, kept_key=kept,
                        what=extra.get("what", ""), stored_p=extra.get("stored_p", ""), stored_file=extra.get("stored_file", ""))
    check("the three texts give the 129 matches the ruling pass read (95, 31 and 3)",
          n_matches == 129 and per_file == {"manuscript": 95, "S1 Text": 31, "S2 Text": 3}, f"{n_matches} {per_file}")
    return len(LINES) - n0, n_matches


# ===============================================================================================================
# 2 and 3 are appended below (FIGURE_ITEMS and STATEMENTS), from the delegated passes, re-read here
# ===============================================================================================================
# The 51 items of the two figure passes. 'source_line' is the line of the producing script that draws the mark; the
# script below re-reads it. 'printed' is what the rendered, deposited figure shows, as the pass transcribed it.
FIGURE_ITEMS = [{'figure': 'Fig 1',
  'panel': 'A',
  'script': 'scripts/generate_phase2_figures.py',
  'line': 120,
  'source_line': "'p < 10$^{-6}$ (1M permutations)',",
  'printed': 'Permutation test: shuffle cell type labels → null distribution → p < 10⁻⁶ (1M permutations)',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T01'},
 {'figure': 'Fig 1',
  'panel': 'B',
  'script': 'scripts/generate_phase1_figures.py',
  'line': 108,
  'source_line': "f'obs/null = {obs_null_3dp:.3f}\\n{p_str}\\nn = 1,000,000 perms',",
  'printed': 'obs/null = 0.522 / p < 10⁻⁶ / n = 1,000,000 perms',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T01'},
 {'figure': 'Fig 1',
  'panel': 'C',
  'script': 'scripts/generate_phase1_figures.py',
  'line': 168,
  'source_line': 'f\'{_p_bound(strat["p_value"])}\\n\\n\'',
  'printed': 'Within-lineage: / obs/null = 0.668 / p < 10⁻⁴ /  / Global: / obs/null = 0.522',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T02'},
 {'figure': 'Fig 1',
  'panel': 'D',
  'script': 'docs/submission/plosone/figures/build_main_figures.py',
  'line': 74,
  'source_line': 'axD.text(0.97,0.95,f"obs/null {_lemp[\'obs_null_ratio\']:.2f}\\np < 10$^{{{_pexp}}}$\\nn = '
                 '{_lem[\'n_types\']}",transform=axD.transAxes,ha="right",va="top",fontsize=7)',
  'printed': 'obs/null 0.35 / p < 10⁻⁴ / n = 15',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T13',
  'note': "the submitted value's p; the row now carries the corrected value"},
 {'figure': 'Fig 2',
  'panel': 'B',
  'script': 'scripts/generate_phase3_figures.py',
  'line': 193,
  'source_line': "ax.text(i + off, v + 0.045, p_label(d['p_value']),",
  'printed': "p = 0.221 (above the bar's value label 0.129)",
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T71'},
 {'figure': 'Fig 2',
  'panel': 'B',
  'script': 'scripts/generate_phase3_figures.py',
  'line': 193,
  'source_line': "ax.text(i + off, v + 0.045, p_label(d['p_value']),",
  'printed': "p = 0.765 (above the bar's value label 0.026)",
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T74'},
 {'figure': 'Fig 2',
  'panel': 'B',
  'script': 'scripts/generate_phase3_figures.py',
  'line': 193,
  'source_line': "ax.text(i + off, v + 0.045, p_label(d['p_value']),",
  'printed': "p < 10⁻⁴ (above the bar's value label 0.385)",
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T72'},
 {'figure': 'Fig 2',
  'panel': 'B',
  'script': 'scripts/generate_phase3_figures.py',
  'line': 193,
  'source_line': "ax.text(i + off, v + 0.045, p_label(d['p_value']),",
  'printed': "p < 10⁻⁴ (above the bar's value label 0.167)",
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T75'},
 {'figure': 'Fig 2',
  'panel': 'B',
  'script': 'scripts/generate_phase3_figures.py',
  'line': 193,
  'source_line': "ax.text(i + off, v + 0.045, p_label(d['p_value']),",
  'printed': "p < 10⁻⁴ (above the bar's value label 0.483)",
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T73'},
 {'figure': 'Fig 2',
  'panel': 'B',
  'script': 'scripts/generate_phase3_figures.py',
  'line': 193,
  'source_line': "ax.text(i + off, v + 0.045, p_label(d['p_value']),",
  'printed': "p < 10⁻⁴ (above the bar's value label 0.230)",
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T30'},
 {'figure': 'Fig 2',
  'panel': 'C',
  'script': 'docs/submission/plosone/figures/build_fig2c_bg.py',
  'line': 83,
  'source_line': '"each above its null (all p < 10$^{-4}$). S14 Table gives every k.",',
  'printed': 'All three primate pairs, both weightings, at k = 5: post-rotation below pre-rotation, each above its null (all p < 10⁻⁴). S14 Table '
             'gives every k.',
  'seen_in_render': 'yes',
  'outcome': 'P2',
  'row': 'T102',
  'note': "a typed 'all p < 10^-4' over the cells drawn (three pairs, both weightings, k = 5); three of them are T99 to T101"},
 {'figure': 'Fig 3',
  'panel': '(single panel)',
  'script': 'scripts/generate_phase1_figures.py',
  'line': 559,
  'source_line': "f'n={n}\\n{_fmt_p(p)}', ha='center', va='bottom',",
  'printed': 'n=35 / p < 10⁻⁶',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T01'},
 {'figure': 'Fig 3',
  'panel': '(single panel)',
  'script': 'scripts/generate_phase1_figures.py',
  'line': 559,
  'source_line': "f'n={n}\\n{_fmt_p(p)}', ha='center', va='bottom',",
  'printed': 'n=15 / p < 10⁻⁴',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T19'},
 {'figure': 'Fig 3',
  'panel': '(single panel)',
  'script': 'scripts/generate_phase1_figures.py',
  'line': 559,
  'source_line': "f'n={n}\\n{_fmt_p(p)}', ha='center', va='bottom',",
  'printed': 'n=16 / p < 10⁻⁴',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T20'},
 {'figure': 'Fig 3',
  'panel': '(single panel)',
  'script': 'scripts/generate_phase1_figures.py',
  'line': 559,
  'source_line': "f'n={n}\\n{_fmt_p(p)}', ha='center', va='bottom',",
  'printed': 'n=15 / p < 10⁻⁴',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T21'},
 {'figure': 'Fig 3',
  'panel': '(single panel)',
  'script': 'scripts/generate_phase1_figures.py',
  'line': 559,
  'source_line': "f'n={n}\\n{_fmt_p(p)}', ha='center', va='bottom',",
  'printed': 'n=22 / p < 10⁻⁴',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T22'},
 {'figure': 'Fig 3',
  'panel': '(single panel)',
  'script': 'scripts/generate_phase1_figures.py',
  'line': 559,
  'source_line': "f'n={n}\\n{_fmt_p(p)}', ha='center', va='bottom',",
  'printed': 'n=6 / p = 0.12',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T23',
  'note': "the submitted value's p; the row now carries the corrected value"},
 {'figure': 'Fig 3',
  'panel': '(single panel)',
  'script': 'scripts/generate_phase1_figures.py',
  'line': 559,
  'source_line': "f'n={n}\\n{_fmt_p(p)}', ha='center', va='bottom',",
  'printed': 'n=17 / p = 0.54',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T24',
  'note': "the submitted value's p; the row now carries the corrected value"},
 {'figure': 'Fig 3',
  'panel': '(single panel)',
  'script': 'scripts/generate_phase1_figures.py',
  'line': 532,
  'source_line': "hatch='///')",
  'printed': 'Andrews (liver) and MCA × HCA (microwell) are light-grey bars with dark diagonal hatching and a dark outline; Primary, Sun2023, '
             'PanSci, CellHint and pan-Census are solid blue, orange, purple, teal and',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T23,T24',
  'note': 'hatched grey bars for the two comparisons the submitted text calls non-replications; chosen by a typed flag, not computed from the p'},
 {'figure': 'Fig 3',
  'panel': '(single panel)',
  'script': 'scripts/generate_phase1_figures.py',
  'line': 566,
  'source_line': 'lbl.set_color(c)',
  'printed': "tick label in the bar's colour for flag True (blue, orange, purple, teal, grey); default colour for flag False",
  'seen_in_render': 'no',
  'outcome': 'not a test',
  'what': "No test is evaluated on this line. The x tick label of each bar whose flag `ok` is True is set to that bar's colour (lines 564-566); the "
          'labels of the two False bars are left at the default. Same hard-coded flag as F3-8.',
  'note': 'tick-label colour by the same typed flag: in the script, not visible in the rendered figure'},
 {'figure': 'Fig 5',
  'panel': 'C',
  'script': 'analysis/conserved_contribution/make_figure7.py',
  'line': 278,
  'source_line': 'f"$p < 10^{{{_exp}}}$ {_vs}",',
  'printed': '73 master TFs vs matched backgrounds · p < 10⁻⁶ vs both',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T93,T94'},
 {'figure': 'Fig 5',
  'panel': 'D',
  'script': 'analysis/conserved_contribution/make_figure7.py',
  'line': 299,
  'source_line': 'f"{int(frac_both*200)}/200 halves", fontsize=7, pad=4)',
  'printed': 'donor-split median = 0.80 · master TFs recovered in 200/200 halves',
  'seen_in_render': 'yes',
  'outcome': 'P2',
  'new_row_key': 'P2: master-regulator recovery across donor-split halves',
  'what': "Title text 'master TFs recovered in N/200 halves'. frac_both (line 184) is the stored donor_split_cap10000.frac_halves_BOTH and the title "
          'prints int(frac_both*200). The producer of that value, analysis/conserved_contribution/donor_stability/run_donor_stability',
  'note': 'a count over 200 donor-split halves, each counted when its median percentile is above 0.75 and its overlap test has p < 0.05'},
 {'figure': 'Fig 5',
  'panel': 'D',
  'script': 'analysis/conserved_contribution/make_figure7.py',
  'line': 290,
  'source_line': 'label=f"shuffle null (95th = {null95:.3f})")',
  'printed': 'shuffle null (95th = 0.015)',
  'seen_in_render': 'yes',
  'outcome': 'not a test',
  'what': 'No test result is drawn. A grey dotted vertical line at null95 (line 289) and this legend entry give the 95th percentile of a shuffle '
          'null for the cross-half Spearman agreement of C; the blue histogram is the 100 donor-split values. The producer run_donor_stab',
  'note': 'the 95th percentile of a shuffle null drawn as a reference line; no p and no statement of significance'},
 {'figure': 'S1 Fig',
  'panel': 'A',
  'script': 'scripts/generate_phase1_figures.py',
  'line': 895,
  'source_line': "r'$p < 10^{-6}$' + '\\nn = 1,000,000 iterations',",
  'printed': 'Independent PCA / obs/null = 0.473 / p < 10⁻⁶ / n = 1,000,000 iterations  (four centred lines in a rounded box; p italic, −6 '
             'superscript)',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T05'},
 {'figure': 'S1 Fig',
  'panel': 'B',
  'script': 'scripts/generate_phase1_figures.py',
  'line': 979,
  'source_line': "_p_str = rf'$p = {float(_mantissa):.1f} \\times 10^{{{int(_exp)}}}$'",
  'printed': 'ρ = 0.915 / p = 1.4 × 10⁻¹⁴  (two left-aligned lines in a rounded box, upper left; p italic, −14 superscript)',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T06'},
 {'figure': 'S1 Fig',
  'panel': 'C',
  'script': 'scripts/polish_figS7.py',
  'line': 109,
  'source_line': 'ax.set_ylabel("Detection rate (p < 0.05)")',
  'printed': 'Detection rate (p < 0.05)  (rotated y-axis label; also in the text layer)',
  'seen_in_render': 'yes',
  'outcome': 'P2',
  'new_row_key': 'P2: simulation detection power',
  'what': 'Each plotted point is the fraction of 100 simulated replicates whose permutation p is < 0.05 (simulation_study.py line 406). Per '
          'replicate: permutation test of the Procrustes distance between two simulated centroid sets, 1,000 permutations, p = (count(null <= ',
  'note': 'the y axis of the power curve: detection rates over simulated replicates'},
 {'figure': 'S1 Fig',
  'panel': 'C',
  'script': 'scripts/polish_figS7.py',
  'line': 107,
  'source_line': 'label="α = 0.05")                       # was red → gray',
  'printed': 'α = 0.05  (fourth legend entry, dotted grey line sample; a dotted grey horizontal line is drawn at y = 0.05; also in the text layer)',
  'seen_in_render': 'yes',
  'outcome': 'not a test',
  'what': 'No test of its own: a reference line at detection rate 0.05, the threshold used for the per-replicate permutation p in this panel.',
  'note': 'the significance level drawn as a reference line'},
 {'figure': 'S1 Fig',
  'panel': 'F',
  'script': 'scripts/polish_figS7.py',
  'line': 174,
  'source_line': 'ax.scatter(expected, p_sorted, s=6, alpha=0.35, color=C_BLUE,',
  'printed': "blue points lying along the dashed diagonal from (0, 0) to (1, 1); legend 'Ideal (uniform)'",
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T63',
  'note': 'the 1,000 simulated null p-values drawn as points'},
 {'figure': 'S1 Fig',
  'panel': 'F',
  'script': 'scripts/polish_figS7.py',
  'line': 178,
  'source_line': 'ax.set_ylabel("Observed p-value")',
  'printed': 'Observed p-value  (rotated y-axis label; also in the text layer)',
  'seen_in_render': 'yes',
  'outcome': 'not a test',
  'what': 'Label of the axis that carries the 1,000 null-simulation permutation p-values (see the item on line 174).',
  'note': 'an axis label naming the plotted quantity'},
 {'figure': 'S1 Fig',
  'panel': 'F',
  'script': 'scripts/polish_figS7.py',
  'line': 185,
  'source_line': 'f"α = 0.05 rejection: {rej:.1%}\\n(expected: 5.0%)",',
  'printed': 'α = 0.05 rejection: 4.8% / (expected: 5.0%)  (two lines, upper left of panel F; also in the text layer)',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T63'},
 {'figure': 'S2 Fig',
  'panel': 'C',
  'script': 'scripts/generate_phase3_figures.py',
  'line': 960,
  'source_line': "_p_str = rf'$p = {float(_mantissa):.2f} \\times 10^{{{int(_exp)}}}$'",
  'printed': 'ρ = 0.754 / p = 1.75 × 10⁻⁷  (two left-aligned lines in a rounded box, upper left; p italic, −7 superscript)',
  'seen_in_render': 'yes',
  'outcome': 'P3',
  'row': 'T62',
  'kept_key': 'the stored p of T62 (one of the 81)',
  'stored_locator': ['output/phase2/sensitivity/smartseq2/sensitivity_results.json', ['rigidity_comparison', 'spearman_p_magnitudes']],
  'note': 'the p of the full-against-10x-only ranking correlation; the row is outside the family on the ground that the claim rests on the magnitude '
          '(R0)'},
 {'figure': 'S2 Fig',
  'panel': 'D',
  'script': 'scripts/generate_phase3_figures.py',
  'line': 998,
  'source_line': "ax2.text(0.03, 0.97, f'ρ = {ss2_rho:.3f}\\np = {ss2_p:.3f}',",
  'printed': 'ρ = 0.137 / p = 0.433  (two left-aligned lines in a rounded box, upper left; p upright)',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T96'},
 {'figure': 'S2 Fig',
  'panel': 'E',
  'script': 'analysis/expanded_negative_controls/negative_control_figure.py',
  'line': 99,
  'source_line': 'ax.scatter([i], data, color=colors[cat], s=200, zorder=5, marker="*",',
  'printed': "one red five-pointed star with a black outline above the tick 'Cross-species / (primary) / n=1', at y ≈ 0.52, on the dotted red "
             'horizontal line',
  'seen_in_render': 'yes',
  'outcome': 'not a test',
  'what': "No test and no p-value in the code that draws it: the marker shape is chosen by category (line 98, category 'Cross-species (primary)'). "
          'The point is the cross-species Procrustes distance divided by the median of its permutation null (35 types).',
  'note': 'a star-shaped data marker for the cross-species point; no test in the code that draws it'},
 {'figure': 'S2 Fig',
  'panel': 'F (Sun et al. 2023, n = 15)',
  'script': 'scripts/56_add_figs2_panel_f.py',
  'line': 171,
  'source_line': 'ann = f"obs/null = {ds[\'obs_null\']:.3f}\\n{format_p(ds[\'p\'])} {pmark}"',
  'printed': 'obs/null = 0.554 / p < 10⁻⁴ ***  (two left-aligned lines in a rounded box, upper left of the mini panel; teal frame, grey histogram; '
             'also in the text layer)',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T19'},
 {'figure': 'S2 Fig',
  'panel': 'F (PanSci, n = 16)',
  'script': 'scripts/56_add_figs2_panel_f.py',
  'line': 171,
  'source_line': 'ann = f"obs/null = {ds[\'obs_null\']:.3f}\\n{format_p(ds[\'p\'])} {pmark}"',
  'printed': 'obs/null = 0.552 / p < 10⁻⁴ ***  (two left-aligned lines in a rounded box, upper left of the mini panel; teal frame, grey histogram; '
             'also in the text layer)',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T20'},
 {'figure': 'S2 Fig',
  'panel': 'F (CellHint, n = 15)',
  'script': 'scripts/56_add_figs2_panel_f.py',
  'line': 171,
  'source_line': 'ann = f"obs/null = {ds[\'obs_null\']:.3f}\\n{format_p(ds[\'p\'])} {pmark}"',
  'printed': 'obs/null = 0.448 / p < 10⁻⁴ ***  (two left-aligned lines in a rounded box, upper left of the mini panel; teal frame, grey histogram; '
             'also in the text layer)',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T21'},
 {'figure': 'S2 Fig',
  'panel': 'F (pan-Census, n = 22)',
  'script': 'scripts/56_add_figs2_panel_f.py',
  'line': 171,
  'source_line': 'ann = f"obs/null = {ds[\'obs_null\']:.3f}\\n{format_p(ds[\'p\'])} {pmark}"',
  'printed': 'obs/null = 0.811 / p < 10⁻⁴ ***  (two left-aligned lines in a rounded box, upper left of the mini panel; teal frame, grey histogram; '
             'also in the text layer)',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T22'},
 {'figure': 'S2 Fig',
  'panel': 'F (Andrews et al., n = 6)',
  'script': 'scripts/56_add_figs2_panel_f.py',
  'line': 171,
  'source_line': 'ann = f"obs/null = {ds[\'obs_null\']:.3f}\\n{format_p(ds[\'p\'])} {pmark}"',
  'printed': 'obs/null = 0.797 / p = 0.116 n.s.  (two left-aligned lines in a rounded box, upper left of the mini panel; burnt-orange frame, amber '
             'histogram; also in the text layer)',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T23',
  'note': "the submitted value's p; the row now carries the corrected value"},
 {'figure': 'S2 Fig',
  'panel': 'F (MCA × HCA, n = 17)',
  'script': 'scripts/56_add_figs2_panel_f.py',
  'line': 171,
  'source_line': 'ann = f"obs/null = {ds[\'obs_null\']:.3f}\\n{format_p(ds[\'p\'])} {pmark}"',
  'printed': 'obs/null = 1.003 / p = 0.542 n.s.  (two left-aligned lines in a rounded box, upper left of the mini panel; burnt-orange frame, amber '
             'histogram; also in the text layer)',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T24',
  'note': "the submitted value's p; the row now carries the corrected value"},
 {'figure': 'S2 Fig',
  'panel': 'F (HCA × Tabula Sapiens, within-human diagnostic, n = 6)',
  'script': 'scripts/56_add_figs2_panel_f.py',
  'line': 171,
  'source_line': 'ann = f"obs/null = {ds[\'obs_null\']:.3f}\\n{format_p(ds[\'p\'])} {pmark}"',
  'printed': 'obs/null = 0.728 / p = 0.0030 **  (two left-aligned lines in a rounded box, upper left of the mini panel; dashed slate frame, light '
             'grey histogram; also in the text layer)',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T90',
  'note': "the submitted value's p; the row now carries the corrected value"},
 {'figure': 'S2 Fig',
  'panel': 'F (all mini panels and legend strip)',
  'script': 'scripts/56_add_figs2_panel_f.py',
  'line': 233,
  'source_line': 'edge_colors = {"success": COLOR_SUCCESS, "failure": COLOR_FAILURE}',
  'printed': 'Success (replicates) / Failure (does not replicate) / Within-human diagnostic  (legend strip above the mini panels; teal frames on Sun '
             'et al. 2023, PanSci, CellHint, pan-Census; burnt-orange frames an',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T19,T20,T21,T22,T23,T24,T90',
  'note': 'frame and histogram colour by a typed success or failure type'},
 {'figure': 'S3 Fig',
  'panel': 'A',
  'script': 'scripts/composite_figS3.py',
  'line': 93,
  'source_line': 'color = CATEGORY_COLORS.get(row["category"], C_GRAY)',
  'printed': 'Stability category / Stable divergent / Stable conserved / Stable intermediate  (legend below panel A; 12 orange, 8 teal and 15 blue '
             'rows by eye match the stored counts; also in the text layer)',
  'seen_in_render': 'yes',
  'outcome': 'not a test',
  'what': "No p-value. The category is read from the stored table; it was assigned from each type's 2.5-97.5 percentile interval of its rank over "
          '1,000 bootstrap iterations (analysis/bootstrap_rankings/bootstrap_ranking_analysis.py lines 264-306: upper <= 12 STABLE_FLEXI',
  'note': 'colours by a stability category derived from bootstrap rank intervals; no p'},
 {'figure': 'S3 Fig',
  'panel': 'B',
  'script': 'scripts/composite_figS3.py',
  'line': 234,
  'source_line': 'f"ρ = {rho:.3f}, p = {p_val:.3f}\\nn = {len(valid)}",',
  'printed': 'ρ = -0.410, p = 0.073 / n = 20  (two right-aligned lines in a rounded box, upper right; also in the text layer)',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T59',
  'note': "the submitted value's p; the row now carries the corrected value"},
 {'figure': 'S3 Fig',
  'panel': 'B',
  'script': 'scripts/composite_figS3.py',
  'line': 210,
  'source_line': 'color = cat_colors.get(row["bootstrap_category"], C_GRAY)',
  'printed': 'Stability category / Stable divergent / Stable intermediate / Stable conserved  (legend, lower right of panel B; orange, blue and teal '
             'points; also in the text layer)',
  'seen_in_render': 'yes',
  'outcome': 'not a test',
  'what': 'No p-value. Category read from the stored table (column bootstrap_category), assigned as in panel A from the 2.5-97.5 percentile rank '
          'interval over 1,000 bootstrap iterations; 20 plotted types.',
  'note': 'colours by the same stability category; no p'},
 {'figure': 'S4 Fig',
  'panel': 'single panel (Human × Mouse (6-type matched scale))',
  'script': 'scripts/49_build_figS7_matched_scale.py',
  'line': 137,
  'source_line': 'ax.annotate(f"obs/null = {hm_obs:.3f}\\n$p = {hm_p:.4f}$",',
  'printed': 'obs/null = 0.317 / p = 0.0035  (blue; first line bold, second line with italic p; right of the blue diamond; also in the text layer; '
             'same in the deposited PNG)',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T17',
  'note': 'the submitted p of 10,000 draws; the row now carries the exact p'},
 {'figure': 'S4 Fig',
  'panel': 'single panel (Human × Human (6-type within-species))',
  'script': 'scripts/49_build_figS7_matched_scale.py',
  'line': 141,
  'source_line': 'ax.annotate(f"obs/null = {hh_obs:.3f}\\n$p = {hh_p:.4f}$",',
  'printed': 'obs/null = 0.607 / p = 0.0088  (orange; first line bold, second line with italic p; right of the orange diamond; also in the text '
             'layer; same in the deposited PNG)',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T16',
  'note': 'the submitted p of 10,000 draws; the row now carries the exact p'},
 {'figure': 'S5 Fig',
  'panel': 'A',
  'script': 'analysis/sensitivity_analyses/markernull.py',
  'line': 200,
  'source_line': 'ax1.scatter([K], [r], s=26, c=("#2c3e8c" if p < 0.05 else "#c0392b"), zorder=4)',
  'printed': '14 dark-blue points at K = 1 to 14 and 2 red points at K = 15 and K = 16, joined by a dark-blue line',
  'seen_in_render': 'yes',
  'outcome': 'P2',
  'row': 'T108',
  'note': 'point colour by p < 0.05 at K = 1 to 16 of the Ward sweep'},
 {'figure': 'S5 Fig',
  'panel': 'A',
  'script': 'analysis/sensitivity_analyses/markernull.py',
  'line': 205,
  'source_line': 'ax1.text(crossover - 0.4, 0.56, f"p≥0.05 at K={crossover}", fontsize=7, color="#c0392b", va="bottom")',
  'printed': "p≥0.05 at K=15  (small red text right of the dashed red vertical line, at y ≈ 0.56; it runs past the right edge of panel A's axes)",
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T67'},
 {'figure': 'S5 Fig',
  'panel': 'A',
  'script': 'analysis/sensitivity_analyses/markernull.py',
  'line': 204,
  'source_line': 'ax1.axvline(crossover - 0.5, ls="--", c="#c0392b", lw=1.0)',
  'printed': 'dashed red vertical line between the ticks 14 and 15, full height of panel A',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T67',
  'note': 'a dashed line half a step before the first K with p >= 0.05'},
 {'figure': 'S5 Fig',
  'panel': 'A',
  'script': 'analysis/sensitivity_analyses/markernull.py',
  'line': 207,
  'source_line': 'ax1.set_ylabel("obs/null (lower = stronger; blue p<0.05, red n.s.)")',
  'printed': 'obs/null (lower = stronger; blue p<0.05, red n.s.)  (rotated y-axis label of panel A; also in the text layer)',
  'seen_in_render': 'yes',
  'outcome': 'not a test',
  'what': "Key to the point colours (see the item on line 200): line 200 compares each K's 100,000-permutation p with 0.05 directly; no adjustment "
          'step appears in the script.',
  'note': 'an axis label that states the colour key'},
 {'figure': 'S5 Fig',
  'panel': 'B',
  'script': 'analysis/sensitivity_analyses/markernull.py',
  'line': 214,
  'source_line': 'ax2.set_title(f"B  Per-type residual vs marker-distinctness\\nSpearman ρ={rho:+.3f}, p={prho:.2f}, n=35", fontsize=9, loc="left")',
  'printed': 'B  Per-type residual vs marker-distinctness / Spearman ρ=-0.136, p=0.44, n=35  (two-line title, left-aligned above panel B)',
  'seen_in_render': 'yes',
  'outcome': 'row',
  'row': 'T68'}]

FIGURES = [{'figure': 'Fig 1',
  'rendered_file': 'docs/submission/plosone/figures/Fig1_configuration_conserved.png',
  'producing_script_read': True,
  'rendered_file_read': True,
  'items': 4},
 {'figure': 'Fig 2',
  'rendered_file': 'docs/submission/plosone/figures/Fig2_two_layers_bg.png',
  'producing_script_read': True,
  'rendered_file_read': True,
  'items': 7},
 {'figure': 'Fig 3',
  'rendered_file': 'docs/submission/plosone/figures/Fig3_configuration_robust.png',
  'producing_script_read': True,
  'rendered_file_read': True,
  'items': 9},
 {'figure': 'Fig 4',
  'rendered_file': 'docs/submission/plosone/figures/Fig4_pertype_not_resolvable.png',
  'producing_script_read': True,
  'rendered_file_read': True,
  'items': 0},
 {'figure': 'Fig 5',
  'rendered_file': 'docs/submission/plosone/figures/Fig5_conserved_identity_genes.png',
  'producing_script_read': True,
  'rendered_file_read': True,
  'items': 3},
 {'figure': 'S1 Fig',
  'rendered_file': 'figures/submission/supplementary/figS1_pipeline_validation.pdf',
  'producing_script_read': True,
  'rendered_file_read': True,
  'items': 7},
 {'figure': 'S2 Fig',
  'rendered_file': 'figures/submission/supplementary/figS2_parameter_protocol_sensitivity.pdf',
  'producing_script_read': True,
  'rendered_file_read': True,
  'items': 11},
 {'figure': 'S3 Fig',
  'rendered_file': 'figures/submission/supplementary/figS3_bootstrap_rankings.pdf',
  'producing_script_read': True,
  'rendered_file_read': True,
  'items': 3},
 {'figure': 'S4 Fig',
  'rendered_file': 'figures/submission/supplementary/figS4_matched_scale_control.pdf (also read: '
                   'figures/submission/supplementary/figS4_matched_scale_control.png)',
  'producing_script_read': True,
  'rendered_file_read': True,
  'items': 2},
 {'figure': 'S5 Fig',
  'rendered_file': 'figures/submission/supplementary/figS5_markernull.pdf (also read: docs/supplementary_materials/figure_S8_markernull.png)',
  'producing_script_read': True,
  'rendered_file_read': True,
  'items': 5}]
# The 218 statements of the statements pass. 'quote' is a verbatim part of the line cited; the script below checks it.
# The row named for a statement that has one is the pass's reading of the ruled table; the outcome of the 37 statements
# without a row is assigned here (see IMPLEMENTATION_NOTES_brief8_census.md).
STATEMENTS = [{'file': 'manuscript',
  'line': 22,
  'quote': 'the overall arrangement is conserved and reproducible',
  'outcome': 'row',
  'row': 'T01,T19,T20,T21,T22',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 22,
  'quote': 'the per-type ranking is not recoverable from the atlases now available',
  'outcome': 'row',
  'row': 'T25,T26,T27,T28',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 22,
  'quote': 'a smaller residual persists against nulls permuting labels only within marker-similarity groups',
  'outcome': 'P2',
  'row': 'T108',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 22,
  'quote': 'themselves enriched for canonical identity transcription factors',
  'outcome': 'row',
  'row': 'T93,T94',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 22,
  'quote': 'correctly matched types agree more closely than mismatched types, before and after the centroid-optimal rotation',
  'outcome': 'row',
  'row': 'T71,T72,T73',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 22,
  'quote': 'correctly matched types agree more closely than mismatched types, before and after the centroid-optimal rotation',
  'outcome': 'row',
  'row': 'T74,T75,T30',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 22,
  'quote': 'The decomposition replicates across three primate pairs from a harmonized basal-ganglia atlas (p < 10⁻⁴)',
  'outcome': 'row',
  'row': 'T99,T100,T101,T102',
  'note': 'said to be: pass rate (3 of 3 primate pairs)'},
 {'file': 'manuscript',
  'line': 22,
  'quote': 'precise within an atlas but not demonstrably correlated across atlases at achievable precision',
  'outcome': 'row',
  'row': 'T25,T26,T27,T28',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 35,
  'quote': 'The conserved arrangement is reproducible.',
  'outcome': 'row',
  'row': 'T19,T20,T21,T22',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 35,
  'quote': 'The per-type divergence ranking that the same framework yields, though widely reported[2,3], is not recoverable from current data',
  'outcome': 'row',
  'row': 'T25,T26,T27,T28',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 39,
  'quote': 'we find the configuration conserved across the primate–rodent divergence',
  'outcome': 'row',
  'row': 'T01',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 39,
  'quote': 'we find the configuration conserved across the primate–rodent divergence and independently within primates',
  'outcome': 'row',
  'row': 'T13',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 39,
  'quote': 'the second layer (the orientation of within-type covariance) conserved as well',
  'outcome': 'row',
  'row': 'T71,T72,T73,T74,T75,T30',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 39,
  'quote': 'the second layer (the orientation of within-type covariance) conserved as well and replicating in an independent primate atlas',
  'outcome': 'row',
  'row': 'T99,T100,T101,T102',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 39,
  'quote': 'is precise within any single atlas and near-uncorrelated across atlases',
  'outcome': 'row',
  'row': 'T25,T26,T27,T28',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 39,
  'quote': 'a simulation with measured detection power and false-positive rate (100% and 4.8% against a nominal 5%)',
  'outcome': 'P2',
  'what': 'simulation: share of replicates in which the global coherence test detects the planted signal (detection power, 100%)',
  'new_row_key': 'P2: simulation detection power',
  'note': 'said to be: pass rate (100% of simulated replicates; no count in the sentence)'},
 {'file': 'manuscript',
  'line': 39,
  'quote': 'a simulation with measured detection power and false-positive rate (100% and 4.8% against a nominal 5%)',
  'outcome': 'row',
  'row': 'T63',
  'note': 'said to be: pass rate (4.8% of null replicates at a nominal 5%; no count in the se'},
 {'file': 'manuscript',
  'line': 47,
  'quote': '1. The configuration of cell types is conserved across species',
  'outcome': 'row',
  'row': 'T01',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 49,
  'quote': 'the arrangement of cell-type centroids in transcriptomic space is conserved far beyond chance',
  'outcome': 'row',
  'row': 'T01',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 51,
  'quote': 'The cell-type configuration is conserved across two mammalian orders',
  'outcome': 'row',
  'row': 'T01',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 51,
  'quote': 'The cell-type configuration is conserved across two mammalian orders and within primates',
  'outcome': 'row',
  'row': 'T13',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 52,
  'quote': 'The human–mouse configuration is conserved well beyond chance.',
  'outcome': 'row',
  'row': 'T01',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 54,
  'quote': 'when each species is embedded independently and the configurations aligned without any joint basis, conservation is at least as strong '
           '(S1 Fig)',
  'outcome': 'row',
  'row': 'T05',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 54,
  'quote': 'erodes the signal as those groups are made finer (obs/null 0.52 unrestricted, 0.72 at five groups, 0.90 at ten, and not significant at '
           'fifteen',
  'outcome': 'P2',
  'row': 'T108',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 54,
  'quote': 'erodes the signal as those groups are made finer (obs/null 0.52 unrestricted, 0.72 at five groups, 0.90 at ten, and not significant at '
           'fifteen',
  'outcome': 'P2',
  'row': 'T108',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 54,
  'quote': 'erodes the signal as those groups are made finer (obs/null 0.52 unrestricted, 0.72 at five groups, 0.90 at ten, and not significant at '
           'fifteen',
  'outcome': 'row',
  'row': 'T67,T108',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 54,
  'quote': 'A residual therefore persists well beyond lineage membership',
  'outcome': 'row',
  'row': 'T02,T108',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 54,
  'quote': 'leaves the configuration conserved at the permutation floor on the reduced landmark sets (obs/null 0.52 at 30 types and 0.54 at 26; each '
           'p < 10⁻⁴',
  'outcome': 'row',
  'row': 'T80',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 54,
  'quote': 'leaves the configuration conserved at the permutation floor on the reduced landmark sets (obs/null 0.52 at 30 types and 0.54 at 26; each '
           'p < 10⁻⁴',
  'outcome': 'row',
  'row': 'T81',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 56,
  'quote': 'The conservation is not confined to a single atlas pair',
  'outcome': 'row',
  'row': 'T13',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 56,
  'quote': 'it holds across the primate–rodent divergence (~90 Myr, two mammalian orders), the deepest split tested',
  'outcome': 'row',
  'row': 'T01',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 56,
  'quote': 'it holds across the primate–rodent divergence (~90 Myr, two mammalian orders), the deepest split tested, and extends to a shallower '
           'split within primates',
  'outcome': 'row',
  'row': 'T13',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 61,
  'quote': 'Covariance orientation is conserved as well',
  'outcome': 'row',
  'row': 'T71,T72,T73,T74,T75,T30',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 61,
  'quote': 'the decomposition replicates on an independent primate atlas',
  'outcome': 'row',
  'row': 'T99,T100,T101,T102',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 63,
  'quote': 'Covariance orientation is conserved as well, though this analysis cannot separate it from position',
  'outcome': 'row',
  'row': 'T71,T72,T73,T74,T75,T30',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 63,
  'quote': 'Across species these orientations agree above chance',
  'outcome': 'row',
  'row': 'T71,T72,T73',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 63,
  'quote': 'the re-measured agreement would fall to what random cell-type matching gives. It does not.',
  'outcome': 'row',
  'row': 'T74,T75,T30',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 63,
  'quote': 'The agreement is significant at k = 3 and k = 5 but not at k = 1',
  'outcome': 'row',
  'row': 'T72,T75',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 63,
  'quote': 'The agreement is significant at k = 3 and k = 5 but not at k = 1',
  'outcome': 'row',
  'row': 'T73,T30',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 63,
  'quote': 'The agreement is significant at k = 3 and k = 5 but not at k = 1, where the post-rotation value sits slightly below its own null (0.026 '
           'against 0.030; p = 0.77)',
  'outcome': 'row',
  'row': 'T71,T74',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 63,
  'quote': 'correctly matched types share covariance orientation more than mismatched types do, in the unrotated comparison and in the rotated one',
  'outcome': 'row',
  'row': 'T71,T72,T73',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 63,
  'quote': 'correctly matched types share covariance orientation more than mismatched types do, in the unrotated comparison and in the rotated one',
  'outcome': 'row',
  'row': 'T74,T75,T30',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 65,
  'quote': 'Fig 2. Both geometric layers are conserved',
  'outcome': 'row',
  'row': 'T01,T71,T72,T73,T74,T75,T30',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 65,
  'quote': 'the two-layer decomposition replicates on an independent primate atlas',
  'outcome': 'row',
  'row': 'T99,T100,T101,T102',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 66,
  'quote': '(C) The decomposition replicates on three same-protocol primate pairs from a harmonized 10x basal-ganglia atlas',
  'outcome': 'row',
  'row': 'T99,T100,T101,T102',
  'note': 'said to be: pass rate (3 of 3 pairs)'},
 {'file': 'manuscript',
  'line': 66,
  'quote': 'in every pair, at every k, the centroid-optimal rotation compresses the covariance axis while it stays above its permutation null (all p '
           '< 10⁻⁴',
  'outcome': 'row',
  'row': 'T99,T100,T101,T102',
  'note': 'said to be: pass rate (every pair, every k, both weightings; no count printed)'},
 {'file': 'manuscript',
  'line': 68,
  'quote': 'The two-layer structure replicates in all three',
  'outcome': 'row',
  'row': 'T99,T100,T101,T102',
  'note': 'said to be: pass rate (3 of 3 pairs)'},
 {'file': 'manuscript',
  'line': 68,
  'quote': 'the centroid-optimal rotation compresses the covariance agreement at every subspace dimension tested, each beyond its permutation null '
           '(all p < 10⁻⁴',
  'outcome': 'row',
  'row': 'T99,T100,T101,T102',
  'note': 'said to be: pass rate (every subspace dimension, three pairs; no count printed)'},
 {'file': 'manuscript',
  'line': 68,
  'quote': 'reproduces the compression at every subspace dimension under both weightings, with every permutation p at its floor',
  'outcome': 'P2',
  'row': 'T103',
  'note': 'said to be: pass rate (every permutation p at its floor; no count printed)'},
 {'file': 'manuscript',
  'line': 68,
  'quote': 'they reproduce the human–mouse finding in a second consortium, protocol, and tissue',
  'outcome': 'row',
  'row': 'T99,T100,T101,T102',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 70,
  'quote': 'leaves the compression essentially unchanged in every pair: post-rotation S shifts by at most 0.06 in absolute terms, and mostly by 0.02 '
           'or less, and still clears its null at p < 10⁻⁴',
  'outcome': 'P2',
  'row': 'T105',
  'note': 'said to be: pass rate (every pair; no count printed)'},
 {'file': 'manuscript',
  'line': 74,
  'quote': 'The geometry is conserved at both levels',
  'outcome': 'row',
  'row': 'T01,T71,T72,T73,T74,T75,T30',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 74,
  'quote': 'The geometry is conserved at both levels and reproduces on an independent atlas',
  'outcome': 'row',
  'row': 'T99,T100,T101,T102',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 77,
  'quote': 'The configuration result replicates across atlases and divergence times',
  'outcome': 'row',
  'row': 'T19,T20,T21,T22,T13',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 79,
  'quote': 'it recurs across independently constructed atlases',
  'outcome': 'row',
  'row': 'T19,T20,T21,T22',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 79,
  'quote': 'Three single-source cross-species replications are each significantly conserved (obs/null 0.45–0.55, each p < 10⁻⁴; Fig 3): a second '
           'mouse atlas, a single-nucleus atlas built on an assay independent of both original datasets, and a human harmonized meta-atlas',
  'outcome': 'row',
  'row': 'T19',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 79,
  'quote': 'Three single-source cross-species replications are each significantly conserved (obs/null 0.45–0.55, each p < 10⁻⁴; Fig 3): a second '
           'mouse atlas, a single-nucleus atlas built on an assay independent of both original datasets, and a human harmonized meta-atlas',
  'outcome': 'row',
  'row': 'T20',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 79,
  'quote': 'Three single-source cross-species replications are each significantly conserved (obs/null 0.45–0.55, each p < 10⁻⁴; Fig 3): a second '
           'mouse atlas, a single-nucleus atlas built on an assay independent of both original datasets, and a human harmonized meta-atlas',
  'outcome': 'row',
  'row': 'T21',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 81,
  'quote': 'The conserved configuration is robust across independent atlases',
  'outcome': 'row',
  'row': 'T19,T20,T21,T22',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 82,
  'quote': 'Three single-source replications (a second mouse atlas, Sun 2023; a single-nucleus atlas, PanSci; a human meta-atlas, CellHint) recur '
           'near the primary (obs/null 0.45–0.55, each p < 10⁻⁴)',
  'outcome': 'row',
  'row': 'T19',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 82,
  'quote': 'Three single-source replications (a second mouse atlas, Sun 2023; a single-nucleus atlas, PanSci; a human meta-atlas, CellHint) recur '
           'near the primary (obs/null 0.45–0.55, each p < 10⁻⁴)',
  'outcome': 'row',
  'row': 'T20',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 82,
  'quote': 'Three single-source replications (a second mouse atlas, Sun 2023; a single-nucleus atlas, PanSci; a human meta-atlas, CellHint) recur '
           'near the primary (obs/null 0.45–0.55, each p < 10⁻⁴)',
  'outcome': 'row',
  'row': 'T21',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 82,
  'quote': 'Two datasets do not reach significance (hatched bars) for identifiable technical reasons rather than biology: an underpowered six-type '
           'liver atlas (Andrews)',
  'outcome': 'row',
  'row': 'T23',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 82,
  'quote': 'Two datasets do not reach significance (hatched bars) for identifiable technical reasons rather than biology: an underpowered six-type '
           'liver atlas (Andrews) and a low-sensitivity microwell atlas (MCA',
  'outcome': 'row',
  'row': 'T24',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 84,
  'quote': 'Two attempts do not reach significance, and in both the cause is technical and identifiable rather than biological',
  'outcome': 'row',
  'row': 'T23,T24',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 84,
  'quote': 'still clear their null (obs/null 0.728, p = 0.003) where MCA × HCA does not (S2 Fig)',
  'outcome': 'row',
  'row': 'T24',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 84,
  'quote': 'The primary and the single-source replications survive that correction at their permutation floors.',
  'outcome': 'row',
  'row': 'T01',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 84,
  'quote': 'The primary and the single-source replications survive that correction at their permutation floors.',
  'outcome': 'row',
  'row': 'T19,T20,T21',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 86,
  'quote': 'The configuration, then, recurs across independent atlases',
  'outcome': 'row',
  'row': 'T19,T20,T21,T22',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 86,
  'quote': 'recurs across independent atlases, and where it does not, the failure is localizable',
  'outcome': 'row',
  'row': 'T23,T24',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 86,
  'quote': 'the ranking of which cell types have diverged most, all the more striking, because it shares none of this robustness',
  'outcome': 'row',
  'row': 'T25,T26,T27,T28',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 89,
  'quote': 'Per-type divergence rankings are precise within an atlas but not resolvable across atlases',
  'outcome': 'row',
  'row': 'T25,T26,T27,T28',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 91,
  'quote': 'every one of the 35 types holds a stable rank, with a median 95% confidence interval of three ranks',
  'outcome': 'not a test',
  'what': 'within-atlas bootstrap of the per-type ranking: types whose rank is stable; median 95% confidence interval of three ranks',
  'note': 'a classification by the width of a bootstrap interval (stable if the 95% interval is at most 10 ranks); no null and no p'},
 {'file': 'manuscript',
  'line': 91,
  'quote': 'no single pre-specified factor we tested explains it (network centrality, sequence conservation, expression-level confounds, and others; '
           'S1 Text)',
  'outcome': 'row',
  'row': 'T42,T43,T44,T45,T46,T47,T48,T49,T50,T51',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 91,
  'quote': 'Across atlases, that structure does not survive.',
  'outcome': 'row',
  'row': 'T25,T26,T27,T28',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 91,
  'quote': 'The ranking is essentially uncorrelated between independent atlas pairs (Spearman ρ = +0.15, +0.19, −0.05, and −0.14; mean +0.04, median '
           '+0.05',
  'outcome': 'row',
  'row': 'T25',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 91,
  'quote': 'The ranking is essentially uncorrelated between independent atlas pairs (Spearman ρ = +0.15, +0.19, −0.05, and −0.14; mean +0.04, median '
           '+0.05',
  'outcome': 'row',
  'row': 'T26',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 91,
  'quote': 'The ranking is essentially uncorrelated between independent atlas pairs (Spearman ρ = +0.15, +0.19, −0.05, and −0.14; mean +0.04, median '
           '+0.05',
  'outcome': 'row',
  'row': 'T28',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 91,
  'quote': 'The ranking is essentially uncorrelated between independent atlas pairs (Spearman ρ = +0.15, +0.19, −0.05, and −0.14; mean +0.04, median '
           '+0.05',
  'outcome': 'row',
  'row': 'T27',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 93,
  'quote': 'Per-type divergence rankings are precise within an atlas but not resolvable across atlases',
  'outcome': 'row',
  'row': 'T25,T26,T27,T28',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 94,
  'quote': 'each of the 35 cell types holds a stable divergence rank (median 95% confidence interval = 3 ranks; all 35 stable)',
  'outcome': 'not a test',
  'what': 'within-atlas bootstrap of the per-type ranking: types with a stable rank; median 95% confidence interval = 3 ranks',
  'note': 'a classification by the width of a bootstrap interval (stable if the 95% interval is at most 10 ranks); no null and no p'},
 {'file': 'manuscript',
  'line': 94,
  'quote': '(B) Across atlases the ranking does not reproduce: the same types re-order between independent atlas pairs (cross-atlas Spearman ρ: mean '
           '+0.04, range −0.14 to +0.19, four pairs)',
  'outcome': 'row',
  'row': 'T25,T26,T27,T28',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 96,
  'quote': 'the observed agreement is unresolved in either direction: at fifteen to twenty-two matched types the 95% confidence interval on each of '
           'the four cross-atlas correlations contains zero and extends past +0.20',
  'outcome': 'row',
  'row': 'T25,T26,T27,T28',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 96,
  'quote': 'At that precision the observed agreement is equally consistent with zero',
  'outcome': 'row',
  'row': 'T25,T26,T27,T28',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 100,
  'quote': 'across 100 donor splits the cross-species value exceeded the within-species value in every split (median difference +0.159, 95% CI '
           '+0.100 to +0.218',
  'outcome': 'row',
  'row': 'T11',
  'note': 'said to be: pass rate (100 of 100 donor splits)'},
 {'file': 'manuscript',
  'line': 100,
  'quote': 'neither value clears Bonferroni correction over the inferential family (0.484 and 0.193)',
  'outcome': 'row',
  'row': 'T16',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 100,
  'quote': 'neither value clears Bonferroni correction over the inferential family (0.484 and 0.193)',
  'outcome': 'row',
  'row': 'T17',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 105,
  'quote': 'Restricting the configuration to the top conservation quartile preserves the signal.',
  'outcome': 'borderline (P5)',
  'what': 'configuration test restricted to the top conservation quartile of genes; no statistic in the sentence',
  'borderline_key': 'B1: the conserved-quartile configuration against expression-matched random gene sets',
  'note': 'P4: a test with no row (obs/null 0.384 against 20 matched-random sets, mean 0.525, sd 0.012; 0 of 20 at or below; no p stored): +1. Or a '
          "magnitude: the paper reports it 'as a contrast (conserved versus divergent, conserved versus matched-random) rather than as an absolute "
          "effect' (manuscript line 188), on the ground of T62: outside, +0"},
 {'file': 'manuscript',
  'line': 105,
  'quote': 'the selected set outperforms the full unselected gene space in every one of forty split-and-direction combinations',
  'outcome': 'not a test',
  'what': 'out-of-sample selection: top-quartile set selected on one donor half, evaluated on the other, against the full unselected gene space',
  'note': 'a comparison between two arms of the same split (selected set against the full gene space); no null and no p'},
 {'file': 'manuscript',
  'line': 105,
  'quote': 'falls below all one hundred expression-matched random sets',
  'outcome': 'borderline (P5)',
  'what': 'out-of-sample selected set against one hundred expression-matched random gene sets (lower is more conserved)',
  'borderline_key': 'B2: the out-of-sample selected set against 100 expression-matched random sets',
  'note': 'P2: per-direction repeats of one comparison (two z values, -8.9 and -12.4): a pass-rate row, +0. Or P4: two tests with no row: +2. No '
          'result is stored: block3_form_b.py writes block3_form_b_results.json, which is neither tracked nor on disk'},
 {'file': 'manuscript',
  'line': 105,
  'quote': 'these conserved genes are enriched for canonical master and identity transcription factors, above backgrounds matched for both '
           'expression level and cell-type specificity (median conservation percentile 0.94, versus 0.54 for an expression-matched and 0.76 for a '
           'jointly matched background',
  'outcome': 'row',
  'row': 'T93',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 105,
  'quote': 'these conserved genes are enriched for canonical master and identity transcription factors, above backgrounds matched for both '
           'expression level and cell-type specificity (median conservation percentile 0.94, versus 0.54 for an expression-matched and 0.76 for a '
           'jointly matched background',
  'outcome': 'row',
  'row': 'T94',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 105,
  'quote': 'a full human transcription-factor census shows no enrichment against the same expression-matched background',
  'outcome': 'joins (P4)',
  'what': 'full human transcription-factor census against the expression-matched background; no statistic in the sentence',
  'new_row_key': 'P4: transcription-factor census against the expression-matched null',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 105,
  'quote': 'canonical non-transcription-factor markers of the same types sit at the jointly matched null',
  'outcome': 'joins (P4)',
  'what': 'canonical non-transcription-factor markers against the jointly matched null; no statistic in the sentence',
  'new_row_key': 'P4: non-transcription-factor markers against the joint null',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 108,
  'quote': 'have far higher C than backgrounds matched for expression level (median 0.94 versus 0.54) and for expression and specificity jointly '
           '(versus 0.76), exceeding both null medians in every one of 10⁶ draws (p < 10⁻⁶)',
  'outcome': 'row',
  'row': 'T93',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 108,
  'quote': 'have far higher C than backgrounds matched for expression level (median 0.94 versus 0.54) and for expression and specificity jointly '
           '(versus 0.76), exceeding both null medians in every one of 10⁶ draws (p < 10⁻⁶)',
  'outcome': 'row',
  'row': 'T94',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 108,
  'quote': 'the enrichment recovers in every half of 100 donor splits',
  'outcome': 'P2',
  'what': 'transcription-factor enrichment recomputed in each half of 100 donor splits',
  'new_row_key': 'P2: master-regulator recovery across donor-split halves',
  'note': 'said to be: pass rate (every half of 100 donor splits, that is 200 of 200)'},
 {'file': 'manuscript',
  'line': 108,
  'quote': 'Restricting the configuration analysis to the top-C quartile preserves the conserved signal',
  'outcome': 'borderline (P5)',
  'what': 'configuration test restricted to the top-C quartile of genes; no statistic',
  'borderline_key': 'B1: the conserved-quartile configuration against expression-matched random gene sets',
  'note': 'P4: a test with no row (obs/null 0.384 against 20 matched-random sets, mean 0.525, sd 0.012; 0 of 20 at or below; no p stored): +1. Or a '
          "magnitude: the paper reports it 'as a contrast (conserved versus divergent, conserved versus matched-random) rather than as an absolute "
          "effect' (manuscript line 188), on the ground of T62: outside, +0"},
 {'file': 'manuscript',
  'line': 110,
  'quote': 'The configuration of cell types is conserved across two mammalian orders',
  'outcome': 'row',
  'row': 'T01',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 110,
  'quote': 'replicates at the level of within-type covariance across primate atlases',
  'outcome': 'row',
  'row': 'T99,T100,T101,T102',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 110,
  'quote': 'is precise within an atlas but not recoverable across atlases',
  'outcome': 'row',
  'row': 'T25,T26,T27,T28',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 118,
  'quote': 'whether the arrangement of cell types is conserved, and whether the shape of variation around each type is conserved. Both are',
  'outcome': 'row',
  'row': 'T01,T71,T72,T73,T74,T75,T30',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 118,
  'quote': 'correctly matched types agree more than mismatched types do, both before and after that alignment',
  'outcome': 'row',
  'row': 'T71,T72,T73',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 118,
  'quote': 'correctly matched types agree more than mismatched types do, both before and after that alignment',
  'outcome': 'row',
  'row': 'T74,T75,T30',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 118,
  'quote': 'That the covariance result reproduces across three primate pairs from a single harmonized atlas',
  'outcome': 'row',
  'row': 'T99,T100,T101,T102',
  'note': 'said to be: pass rate (3 of 3 primate pairs)'},
 {'file': 'manuscript',
  'line': 120,
  'quote': 'We find it precise within any single atlas but not reproducible across atlases',
  'outcome': 'row',
  'row': 'T25,T26,T27,T28',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 120,
  'quote': 'the four cross-atlas rank correlations have confidence intervals that contain zero and extend past +0.20',
  'outcome': 'row',
  'row': 'T25,T26,T27,T28',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 122,
  'quote': 'the covariance-layer replication is demonstrated across primates',
  'outcome': 'row',
  'row': 'T99,T100,T101,T102',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 122,
  'quote': 'the primate–rodent split at which the configuration is conserved',
  'outcome': 'row',
  'row': 'T01',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 124,
  'quote': 'which are enriched for master and identity transcription factors',
  'outcome': 'row',
  'row': 'T93,T94',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 126,
  'quote': 'conserved cell-type geometry is real, replicable, and identity-bearing',
  'outcome': 'row',
  'row': 'T19,T20,T21,T22,T99,T100,T101,T102',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 126,
  'quote': 'the per-type divergence structure the same method produces is not yet resolvable in available data',
  'outcome': 'row',
  'row': 'T25,T26,T27,T28',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 150,
  'quote': 'excluding ribosomal-protein genes, or the broader set of housekeeping genes, leaves it as strong or stronger (obs/null 0.501 and 0.479, '
           'versus 0.522; each p < 10⁻⁴',
  'outcome': 'row',
  'row': 'T82',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 150,
  'quote': 'excluding ribosomal-protein genes, or the broader set of housekeeping genes, leaves it as strong or stronger (obs/null 0.501 and 0.479, '
           'versus 0.522; each p < 10⁻⁴',
  'outcome': 'row',
  'row': 'T83',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 150,
  'quote': 'per-gene standardization that equalizes all gene variances, the most stringent removal of high-mean dominance, leaves it conserved '
           '(0.606 under Scheme A and 0.487 under Scheme B',
  'outcome': 'row',
  'row': 'T88',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 150,
  'quote': 'per-gene standardization that equalizes all gene variances, the most stringent removal of high-mean dominance, leaves it conserved '
           '(0.606 under Scheme A and 0.487 under Scheme B',
  'outcome': 'row',
  'row': 'T89',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 150,
  'quote': 'leaves the configuration clearly conserved under both an equal-cell-weighted and a library-size-weighted aggregation (obs/null 0.49 and '
           '0.62; each p < 10⁻⁴',
  'outcome': 'row',
  'row': 'T84',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 150,
  'quote': 'leaves the configuration clearly conserved under both an equal-cell-weighted and a library-size-weighted aggregation (obs/null 0.49 and '
           '0.62; each p < 10⁻⁴',
  'outcome': 'row',
  'row': 'T85',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 154,
  'quote': 'leave-one-out cross-validation with PCA and rotation refit per fold (35/35 held-out types predicted better than random pairing)',
  'outcome': 'P2',
  'row': 'T04',
  'note': 'said to be: pass rate (35 of 35 held-out types)'},
 {'file': 'manuscript',
  'line': 154,
  'quote': 'None reached significance; the full set is reported in S1 Text.',
  'outcome': 'row',
  'row': 'T42,T43,T44,T45,T46,T47,T48,T49,T50,T51',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 158,
  'quote': 'Layer 2 was significant at k = 5 (S = 0.483 vs null 0.375; p < 10⁻⁴) and k = 3, but not k = 1',
  'outcome': 'row',
  'row': 'T72',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 158,
  'quote': 'but not k = 1, where the observed value sits at 0.129 against a null of 0.119 before rotation and 0.026 against 0.030 after it, the '
           'post-rotation point estimate falling just below its null (p = 0.77)',
  'outcome': 'row',
  'row': 'T71,T74',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 158,
  'quote': 'the label-shuffle null sits modestly above chance and the observed value modestly above the null',
  'outcome': 'row',
  'row': 'T30',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 164,
  'quote': 'In every pair, at every k, the centroid-optimal alignment compressed the covariance axis while remaining above its null (all p < 10⁻⁴)',
  'outcome': 'row',
  'row': 'T99,T100,T101,T102',
  'note': 'said to be: pass rate (every pair, every k; no count printed)'},
 {'file': 'manuscript',
  'line': 164,
  'quote': 'reproduces the compression at every k under both weightings with every p at its floor',
  'outcome': 'P2',
  'row': 'T103',
  'note': 'said to be: pass rate (every p at its floor; no count printed)'},
 {'file': 'manuscript',
  'line': 164,
  'quote': 'leaves the covariance agreement above a permutation null built on the restricted subset at every subspace dimension in every pair',
  'outcome': 'P2',
  'row': 'T104',
  'note': 'said to be: pass rate (every subspace dimension in every pair; no count printed)'},
 {'file': 'manuscript',
  'line': 166,
  'quote': 'Across all three primate pairs and the primary human–mouse pair, and all three length variants, the post-rotation compression is '
           'essentially unchanged: post-rotation S shifts by at most 0.06 (mostly ≤ 0.02) and continues to clear its null at p < 10⁻⁴ wherever the '
           'un-residualized statistic did',
  'outcome': 'P2',
  'row': 'T105',
  'note': 'said to be: pass rate (wherever the un-residualized statistic cleared its null; no'},
 {'file': 'manuscript',
  'line': 166,
  'quote': 'Both parameterizations reach the same verdict, so the conclusion does not depend on the length parameterization',
  'outcome': 'P2',
  'row': 'T105',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 168,
  'quote': 'restricting the aggregate to those types leaves the compression and its significance unchanged in all three pairs and both weightings '
           '(post-rotation still below pre-rotation at k = 5, all p < 10⁻⁴',
  'outcome': 'P2',
  'row': 'T106',
  'note': 'said to be: pass rate (3 of 3 pairs under both weightings, that is 6 cells)'},
 {'file': 'manuscript',
  'line': 172,
  'quote': 'Global detection power was 100% at the calibrated signal across n = 15, 25, 35',
  'outcome': 'P2',
  'what': 'simulation: share of replicates in which the global test detects the planted signal, at n = 15, 25, 35 cell types',
  'new_row_key': 'P2: simulation detection power',
  'note': 'said to be: pass rate (100% of simulated replicates; no count in the sentence)'},
 {'file': 'manuscript',
  'line': 172,
  'quote': 'with a well-calibrated null (false-positive rate 4.8% at α = 0.05)',
  'outcome': 'row',
  'row': 'T63',
  'note': 'said to be: pass rate (4.8% of null replicates; no count in the sentence)'},
 {'file': 'manuscript',
  'line': 172,
  'quote': 'the small decline across that range is within the spread across replicates at the calibrated signal',
  'outcome': 'row',
  'row': 'T178',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 186,
  'quote': 'the master-regulator enrichment holds under it on a smaller set of factors',
  'outcome': 'row',
  'row': 'T95',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 188,
  'quote': 'the conserved set is far more coherent than the divergent set (observed-to-null 0.38 versus 0.71), and more coherent than '
           'expression-matched random gene sets of the same size (0.53)',
  'outcome': 'borderline (P5)',
  'what': 'configuration on the conserved gene set (observed-to-null 0.38) against expression-matched random gene sets of the same size (0.53)',
  'borderline_key': 'B1: the conserved-quartile configuration against expression-matched random gene sets',
  'note': 'P4: a test with no row (obs/null 0.384 against 20 matched-random sets, mean 0.525, sd 0.012; 0 of 20 at or below; no p stored): +1. Or a '
          "magnitude: the paper reports it 'as a contrast (conserved versus divergent, conserved versus matched-random) rather than as an absolute "
          "effect' (manuscript line 188), on the ground of T62: outside, +0"},
 {'file': 'manuscript',
  'line': 188,
  'quote': 'a derangement null that breaks the gene-to-geometry correspondence while preserving both marginal distributions confirms the association '
           'is not an artifact of the selection',
  'outcome': 'joins (P4)',
  'what': 'conserved-set configuration against a derangement null (gene-to-geometry correspondence broken, marginals kept); no statistic in the '
          'sentence',
  'new_row_key': 'P4: conserved set against the derangement null',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 190,
  'quote': 'the most-conserved genes are enriched for the transcription factors that define cell identity',
  'outcome': 'row',
  'row': 'T93,T94',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 190,
  'quote': 'A post-hoc robustness check, matching the null jointly on expression and cell-type specificity (a 10-by-10-bin match, not part of the '
           'pre-specified plan), gives the same conclusion against a higher bar (null median 0.76)',
  'outcome': 'row',
  'row': 'T94',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 190,
  'quote': 'a full human transcription-factor census of 1,217 genes in the ortholog space shows no enrichment against the expression-matched '
           'background (median percentile 0.53)',
  'outcome': 'joins (P4)',
  'what': 'full human transcription-factor census (1,217 genes) against the expression-matched background: median percentile 0.53',
  'new_row_key': 'P4: transcription-factor census against the expression-matched null',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 190,
  'quote': 'canonical non-transcription-factor markers sit at the jointly matched null',
  'outcome': 'joins (P4)',
  'what': 'canonical non-transcription-factor markers against the jointly matched null; no statistic',
  'new_row_key': 'P4: non-transcription-factor markers against the joint null',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 192,
  'quote': 'the transcription-factor enrichment recovers in all 200 half-datasets',
  'outcome': 'P2',
  'what': 'transcription-factor enrichment recomputed in each of 200 half-datasets (100 donor splits)',
  'new_row_key': 'P2: master-regulator recovery across donor-split halves',
  'note': 'said to be: pass rate (200 of 200 half-datasets)'},
 {'file': 'manuscript',
  'line': 196,
  'quote': 'supporting one exploratory and non-significant test reported in S1 Text',
  'outcome': 'row',
  'row': 'T51',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 295,
  'quote': 'the global coherence test achieves 100% detection power across type counts 15–35 with well-calibrated false positive rate (4.8% at alpha '
           '= 0.05',
  'outcome': 'P2',
  'what': 'simulation: share of replicates in which the global coherence test detects the planted signal, type counts 15–35',
  'new_row_key': 'P2: simulation detection power',
  'note': 'said to be: pass rate (100% of simulated replicates; no count in the sentence)'},
 {'file': 'manuscript',
  'line': 295,
  'quote': 'the global coherence test achieves 100% detection power across type counts 15–35 with well-calibrated false positive rate (4.8% at alpha '
           '= 0.05',
  'outcome': 'row',
  'row': 'T63',
  'note': 'said to be: pass rate (4.8% of null replicates; no count in the sentence)'},
 {'file': 'manuscript',
  'line': 295,
  'quote': 'P-values uniformly distributed under the null; rejection rates match nominal levels.',
  'outcome': 'row',
  'row': 'T63',
  'note': "said to be: pass rate (rejection rates 'match nominal levels'; no number in the se"},
 {'file': 'manuscript',
  'line': 298,
  'quote': 'The coherence signal is significant across the full range tested.',
  'outcome': 'P2',
  'what': 'configuration test (observed-to-null ratio) at each number of retained PCA components, k = 10 to k = 50',
  'new_row_key': 'P2: PCA-component sweep',
  'note': 'said to be: pass rate (every tested k from 10 to 50; no count printed)'},
 {'file': 'manuscript',
  'line': 298,
  'quote': 'Twenty of 24 within-species pairs significant (p < 0.01)',
  'outcome': 'P2',
  'row': 'T18',
  'note': 'said to be: pass rate (20 of 24 pairs)'},
 {'file': 'manuscript',
  'line': 298,
  'quote': 'That comparison clears its null where MCA × HCA does not (p = 0.542)',
  'outcome': 'row',
  'row': 'T90',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 298,
  'quote': 'Replication inventory (F): 6 attempts (4 successes, 2 failures) plus 1 within-human diagnostic',
  'outcome': 'row',
  'row': 'T19,T20,T21,T22,T23,T24',
  'note': 'said to be: pass rate (4 of 6 attempts)'},
 {'file': 'manuscript',
  'line': 301,
  'quote': 'All 35 types stable (CI width ≤ 10); five types CI width = 0',
  'outcome': 'not a test',
  'what': 'bootstrap ranking (1,000 iterations): types whose 95% CI width is at most 10 ranks',
  'note': 'a classification by the width of a bootstrap interval (stable if the 95% interval is at most 10 ranks); no null and no p'},
 {'file': 'manuscript',
  'line': 307,
  'quote': 'points are blue where the observed configuration beats the null (p < 0.05; K = 1–14)',
  'outcome': 'P2',
  'row': 'T108',
  'note': 'said to be: pass rate (K = 1 to 14, that is 14 values of K)'},
 {'file': 'manuscript',
  'line': 307,
  'quote': 'points are blue where the observed configuration beats the null (p < 0.05; K = 1–14) and red where it does not (K ≥ 15)',
  'outcome': 'row',
  'row': 'T67,T108',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 319,
  'quote': 'After harmonization, the correlation is near zero',
  'outcome': 'row',
  'row': 'T27,T97,T98',
  'note': 'said to be: not significant'},
 {'file': 'manuscript',
  'line': 331,
  'quote': 'Layer-1 coherence survives both (obs/null 0.522 → 0.606 [A] / 0.487 [B]; all p < 10⁻⁵',
  'outcome': 'row',
  'row': 'T88',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 331,
  'quote': 'Layer-1 coherence survives both (obs/null 0.522 → 0.606 [A] / 0.487 [B]; all p < 10⁻⁵',
  'outcome': 'row',
  'row': 'T89',
  'note': 'said to be: significant'},
 {'file': 'manuscript',
  'line': 334,
  'quote': 'The observed configuration beats the marker-similarity null (p < 0.05) at every K from 1 through 14',
  'outcome': 'P2',
  'row': 'T108',
  'note': 'said to be: pass rate (every K from 1 through 14, that is 14 values of K)'},
 {'file': 'manuscript',
  'line': 334,
  'quote': 'losing significance only at K ≥ 15 (K = 15 → 0.963, p = 0.086)',
  'outcome': 'row',
  'row': 'T67,T108',
  'note': 'said to be: not significant'},
 {'file': 'S1 Text',
  'line': 13,
  'quote': 'The observed configuration outperforms this finer null through K = 14',
  'outcome': 'P2',
  'row': 'T108',
  'note': 'said to be: pass rate (through K = 14; no count printed)'},
 {'file': 'S1 Text',
  'line': 13,
  'quote': 'outperforms this finer null through K = 14 and no longer clears p = 0.05 at K = 15',
  'outcome': 'row',
  'row': 'T67,T108',
  'note': 'said to be: not significant'},
 {'file': 'S1 Text',
  'line': 13,
  'quote': 'attributable to coarse marker structure, with a residual that persists to K = 14',
  'outcome': 'P2',
  'row': 'T108',
  'note': 'said to be: significant'},
 {'file': 'S1 Text',
  'line': 15,
  'quote': 'the configuration clears its own null at the permutation floor under either resolution of the nesting',
  'outcome': 'row',
  'row': 'T80,T81',
  'note': 'said to be: significant'},
 {'file': 'S1 Text',
  'line': 19,
  'quote': 'The configuration result is robust to per-gene normalization.',
  'outcome': 'row',
  'row': 'T88,T89',
  'note': 'said to be: significant'},
 {'file': 'S1 Text',
  'line': 19,
  'quote': 'Under Scheme A (z-scoring each gene across the 35 centroids) and Scheme B (scanpy-style scaling across cells), the configuration stays '
           'coherent (obs/null 0.522 -> 0.606 / 0.487)',
  'outcome': 'row',
  'row': 'T88',
  'note': 'said to be: significant'},
 {'file': 'S1 Text',
  'line': 19,
  'quote': 'Under Scheme A (z-scoring each gene across the 35 centroids) and Scheme B (scanpy-style scaling across cells), the configuration stays '
           'coherent (obs/null 0.522 -> 0.606 / 0.487)',
  'outcome': 'row',
  'row': 'T89',
  'note': 'said to be: significant'},
 {'file': 'S1 Text',
  'line': 23,
  'quote': 'Layer 1: excluding the ribosomal set leaves the configuration essentially unchanged (obs/null 0.522 -> 0.501 with ribosomal-only '
           'exclusion; -> 0.479 with an additional MSigDB housekeeping set of 1,158 genes; both p < 10⁻⁴',
  'outcome': 'row',
  'row': 'T82',
  'note': 'said to be: significant'},
 {'file': 'S1 Text',
  'line': 23,
  'quote': 'Layer 1: excluding the ribosomal set leaves the configuration essentially unchanged (obs/null 0.522 -> 0.501 with ribosomal-only '
           'exclusion; -> 0.479 with an additional MSigDB housekeeping set of 1,158 genes; both p < 10⁻⁴',
  'outcome': 'row',
  'row': 'T83',
  'note': 'said to be: significant'},
 {'file': 'S1 Text',
  'line': 23,
  'quote': 'Layer 2: after ribosomal exclusion, pre-rotation S = 0.446 (null 0.329) and post-rotation S = 0.234 (null 0.180), both p < 10⁻⁴, so the '
           'covariance statistic persists',
  'outcome': 'row',
  'row': 'T78',
  'note': 'said to be: significant'},
 {'file': 'S1 Text',
  'line': 23,
  'quote': 'Layer 2: after ribosomal exclusion, pre-rotation S = 0.446 (null 0.329) and post-rotation S = 0.234 (null 0.180), both p < 10⁻⁴, so the '
           'covariance statistic persists',
  'outcome': 'row',
  'row': 'T79',
  'note': 'said to be: significant'},
 {'file': 'S1 Text',
  'line': 25,
  'quote': 'The Layer-1 conclusion does not change under any of these definitions — the deposited 68-gene exclusion already leaves obs/null = 0.501, '
           'and the broader housekeeping exclusion (1,158 genes) leaves 0.479',
  'outcome': 'row',
  'row': 'T82',
  'note': 'said to be: significant'},
 {'file': 'S1 Text',
  'line': 25,
  'quote': 'The Layer-1 conclusion does not change under any of these definitions — the deposited 68-gene exclusion already leaves obs/null = 0.501, '
           'and the broader housekeeping exclusion (1,158 genes) leaves 0.479',
  'outcome': 'row',
  'row': 'T83',
  'note': 'said to be: significant'},
 {'file': 'S1 Text',
  'line': 25,
  'quote': 'The Layer-1 conclusion is invariant across all of these definitions',
  'outcome': 'row',
  'row': 'T82,T83',
  'note': 'said to be: significant'},
 {'file': 'S1 Text',
  'line': 29,
  'quote': 'reproduces the result: post-rotation subspace similarity remains below pre-rotation and above its permutation null at k = 1, 3 and 5 '
           'under both weightings in both pairs, with every permutation p at the 10⁻⁴ floor',
  'outcome': 'P2',
  'row': 'T103',
  'note': 'said to be: pass rate (k = 1, 3 and 5 under both weightings in both pairs, that is'},
 {'file': 'S1 Text',
  'line': 33,
  'quote': 'The configuration remains conserved under both: global obs/null 0.487 (equal-weighted) and 0.620 (library-size-weighted), with '
           'lineage-stratified obs/null 0.650 and 0.799 respectively (each p < 10⁻⁴',
  'outcome': 'row',
  'row': 'T84,T86',
  'note': 'said to be: significant'},
 {'file': 'S1 Text',
  'line': 33,
  'quote': 'The configuration remains conserved under both: global obs/null 0.487 (equal-weighted) and 0.620 (library-size-weighted), with '
           'lineage-stratified obs/null 0.650 and 0.799 respectively (each p < 10⁻⁴',
  'outcome': 'row',
  'row': 'T85,T87',
  'note': 'said to be: significant'},
 {'file': 'S1 Text',
  'line': 46,
  'quote': 'That comparison clears its null where MCA x HCA does not',
  'outcome': 'row',
  'row': 'T90',
  'note': 'said to be: significant'},
 {'file': 'S1 Text',
  'line': 46,
  'quote': 'That comparison clears its null where MCA x HCA does not',
  'outcome': 'row',
  'row': 'T24',
  'note': 'said to be: not significant'},
 {'file': 'S1 Text',
  'line': 48,
  'quote': 'The per-type divergence ranking does not replicate across atlases in any tested case (cross-atlas Spearman ρ = +0.15 Sun2023; +0.19 '
           'PanSci; −0.05 pan-Census; −0.14 CellHint at matched 15-type baseline',
  'outcome': 'row',
  'row': 'T25',
  'note': 'said to be: not significant'},
 {'file': 'S1 Text',
  'line': 48,
  'quote': 'The per-type divergence ranking does not replicate across atlases in any tested case (cross-atlas Spearman ρ = +0.15 Sun2023; +0.19 '
           'PanSci; −0.05 pan-Census; −0.14 CellHint at matched 15-type baseline',
  'outcome': 'row',
  'row': 'T26',
  'note': 'said to be: not significant'},
 {'file': 'S1 Text',
  'line': 48,
  'quote': 'The per-type divergence ranking does not replicate across atlases in any tested case (cross-atlas Spearman ρ = +0.15 Sun2023; +0.19 '
           'PanSci; −0.05 pan-Census; −0.14 CellHint at matched 15-type baseline',
  'outcome': 'row',
  'row': 'T28',
  'note': 'said to be: not significant'},
 {'file': 'S1 Text',
  'line': 48,
  'quote': 'The per-type divergence ranking does not replicate across atlases in any tested case (cross-atlas Spearman ρ = +0.15 Sun2023; +0.19 '
           'PanSci; −0.05 pan-Census; −0.14 CellHint at matched 15-type baseline',
  'outcome': 'row',
  'row': 'T27,T97,T98',
  'note': 'said to be: not significant'},
 {'file': 'S1 Text',
  'line': 62,
  'quote': 'were tested against the 35-type per-type residual; none reached significance',
  'outcome': 'row',
  'row': 'T42,T43,T44,T45,T46,T47,T48,T49,T50,T51',
  'note': 'said to be: not significant'},
 {'file': 'S1 Text',
  'line': 62,
  'quote': '(1) Housekeeping-gene ratio, ρ = 0.167, NS.',
  'outcome': 'row',
  'row': 'T42',
  'note': 'said to be: not significant'},
 {'file': 'S1 Text',
  'line': 62,
  'quote': '(2) TF network complexity (DoRothEA), ρ = −0.229, NS.',
  'outcome': 'row',
  'row': 'T43',
  'note': 'said to be: not significant'},
 {'file': 'S1 Text',
  'line': 62,
  'quote': '(3) Niche-adaptation gene sets (MSigDB), 0/6 significant after FDR.',
  'outcome': 'row',
  'row': 'T44',
  'note': 'said to be: pass rate (0 of 6 significant after FDR)'},
 {'file': 'S1 Text',
  'line': 62,
  'quote': '(4) Within-type expression variance, ρ = −0.038, NS.',
  'outcome': 'row',
  'row': 'T45',
  'note': 'said to be: not significant'},
 {'file': 'S1 Text',
  'line': 62,
  'quote': '(5) Inter-donor variance, ρ = −0.127, NS.',
  'outcome': 'row',
  'row': 'T46',
  'note': 'said to be: not significant'},
 {'file': 'S1 Text',
  'line': 62,
  'quote': '(6) Expression-level confounds, all |ρ| < 0.21, NS (11 sub-tests).',
  'outcome': 'row',
  'row': 'T47',
  'note': 'said to be: not significant'},
 {'file': 'S1 Text',
  'line': 62,
  'quote': '(7) PPI network centrality (STRING v12), best ρ = 0.291, 0/27 metrics significant after FDR.',
  'outcome': 'row',
  'row': 'T48',
  'note': 'said to be: pass rate (0 of 27 metrics significant after FDR)'},
 {'file': 'S1 Text',
  'line': 62,
  'quote': '(8) Promoter phastCons conservation (UCSC 20-way), ρ = −0.058, NS.',
  'outcome': 'row',
  'row': 'T49',
  'note': 'said to be: not significant'},
 {'file': 'S1 Text',
  'line': 62,
  'quote': '(9) H3K27ac enhancer conservation (ENCODE), ρ = −0.429, n = 6, NS.',
  'outcome': 'row',
  'row': 'T50',
  'note': 'said to be: not significant'},
 {'file': 'S1 Text',
  'line': 62,
  'quote': '(10) Drug-target conservation (ChEMBL/DrugBank), ρ = −0.176, n = 34, NS.',
  'outcome': 'row',
  'row': 'T51',
  'note': 'said to be: not significant'},
 {'file': 'S1 Text',
  'line': 64,
  'quote': 'a hepatocyte-rigidity/drug-induced-liver-injury landmark test (executed; null under its own pre-specified covariate-falsification gate)',
  'outcome': 'borderline (P5)',
  'what': 'hepatocyte-rigidity / drug-induced-liver-injury landmark test; no statistic',
  'borderline_key': 'B6: the hepatocyte-rigidity / drug-induced-liver-injury landmark test',
  'note': 'P4: a named test said to be null: joins as performed, not reported, like T51 and T52 (its first test, Mann-Whitney, has a stored p of '
          "0.054; the result file stores 12 p-values over two arms and four tests): +1. Or outside: S1 Text calls it 'preregistered but unreported' "
          "and 'catalogued in SCOPE.md rather than reported here', and SCOPE.md lists it as banked: +0"},
 {'file': 'S1 Text',
  'line': 68,
  'quote': 'Cross-species exceeded within-species in 100/100 splits (median delta = +0.159, 95% CI +0.100–+0.218)',
  'outcome': 'row',
  'row': 'T11',
  'note': 'said to be: pass rate (100 of 100 splits)'},
 {'file': 'S1 Text',
  'line': 74,
  'quote': 'The real value sits far below it (derangement 0.991 ± 0.021, 1st percentile 0.927, z = −29.5, 0 of 1,000 draws at or below the real '
           'value; label-shuffle cross-check 0.983 ± 0.024, z = −25.3)',
  'outcome': 'joins (P4)',
  'what': 'conserved-quartile configuration (real value) against the correspondence-derangement null: 0.991 ± 0.021, z = −29.5, 0 of 1,000 draws at '
          'or below the real value',
  'new_row_key': 'P4: conserved set against the derangement null',
  'note': 'said to be: significant'},
 {'file': 'S1 Text',
  'line': 74,
  'quote': 'The real value sits far below it (derangement 0.991 ± 0.021, 1st percentile 0.927, z = −29.5, 0 of 1,000 draws at or below the real '
           'value; label-shuffle cross-check 0.983 ± 0.024, z = −25.3)',
  'outcome': 'borderline (P5)',
  'what': 'conserved-quartile configuration (real value) against the label-shuffle cross-check: 0.983 ± 0.024, z = −25.3',
  'borderline_key': 'B3: the conserved set against the label-shuffle cross-check of the derangement null',
  'note': 'P4: a second null for the same value, its own test (z = -25.3; stored: 0 of 1,000 draws at or below): +1. Or P2: a second cell of the '
          'derangement control (the same statistic under a second way of drawing the null), outside the family: +0'},
 {'file': 'S1 Text',
  'line': 74,
  'quote': 'any gene set evaluated under the true correspondence clears it: the full unselected 16,959-gene space also passes, at 0.522 and z = '
           '−22.8',
  'outcome': 'borderline (P5)',
  'what': 'full unselected 16,959-gene space (obs/null 0.522) against the derangement null: z = −22.8',
  'borderline_key': 'B4: the full gene space against the derangement null',
  'note': "P4: a named comparison said to clear its null ('also passes, at 0.522 and z = -22.8'; no stored p; the smallest of the 1,000 stored draws "
          'is 0.885): +1. Or P2: a second cell of the derangement control (the same null, another gene set), which the paragraph cites to say the '
          'control is uninformative: +0'},
 {'file': 'S1 Text',
  'line': 76,
  'quote': 'the out-of-sample selected set outperforms the full unselected gene space in all forty comparisons (margin median 0.121, minimum 0.092)',
  'outcome': 'not a test',
  'what': 'out-of-sample selected set against the full unselected gene space, twenty donor splits in both directions: margin median 0.121, minimum '
          '0.092',
  'note': 'a comparison between two arms of the same split (selected set against the full gene space); no null and no p'},
 {'file': 'S1 Text',
  'line': 76,
  'quote': 'falls below all one hundred expression-matched random sets drawn on the evaluation half (z = −8.9 and −12.4)',
  'outcome': 'borderline (P5)',
  'what': 'out-of-sample selected set against one hundred expression-matched random sets drawn on the evaluation half: z = −8.9 and −12.4',
  'borderline_key': 'B2: the out-of-sample selected set against 100 expression-matched random sets',
  'note': 'P2: per-direction repeats of one comparison (two z values, -8.9 and -12.4): a pass-rate row, +0. Or P4: two tests with no row: +2. No '
          'result is stored: block3_form_b.py writes block3_form_b_results.json, which is neither tracked nor on disk'},
 {'file': 'S1 Text',
  'line': 78,
  'quote': 'the signal erodes monotonically as those groups are made finer and no longer clears p = 0.05 at fifteen groups',
  'outcome': 'row',
  'row': 'T67,T108',
  'note': 'said to be: not significant'},
 {'file': 'S1 Text',
  'line': 78,
  'quote': 'attributable to coarse marker structure, with a residual persisting to fourteen',
  'outcome': 'P2',
  'row': 'T108',
  'note': 'said to be: significant'},
 {'file': 'S1 Text',
  'line': 80,
  'quote': 'A full human transcription-factor census shows no enrichment against the expression-matched background',
  'outcome': 'joins (P4)',
  'what': 'full human transcription-factor census against the expression-matched background; no statistic in the sentence',
  'new_row_key': 'P4: transcription-factor census against the expression-matched null',
  'note': 'said to be: not significant'},
 {'file': 'S1 Text',
  'line': 80,
  'quote': 'canonical non-transcription-factor markers of the same types sit at the jointly matched null',
  'outcome': 'joins (P4)',
  'what': 'canonical non-transcription-factor markers against the jointly matched null; no statistic in the sentence',
  'new_row_key': 'P4: non-transcription-factor markers against the joint null',
  'note': 'said to be: not significant'},
 {'file': 'S1 Text',
  'line': 86,
  'quote': '100/100 iterations significant at α = 0.01',
  'outcome': 'P2',
  'row': 'T03',
  'note': 'said to be: pass rate (100 of 100 iterations)'},
 {'file': 'S1 Text',
  'line': 88,
  'quote': 'All 35 types classified stable (95% CI width ≤ 10; median width 3, maximum 7)',
  'outcome': 'not a test',
  'what': 'bootstrap ranking stability (1,000 iterations): types whose 95% CI width is at most 10',
  'note': 'a classification by the width of a bootstrap interval (stable if the 95% interval is at most 10 ranks); no null and no p'},
 {'file': 'S1 Text',
  'line': 90,
  'quote': 'All 35 types predicted better than chance (35/35 ratios < 1.0; mean 0.4201)',
  'outcome': 'P2',
  'row': 'T04',
  'note': 'said to be: pass rate (35 of 35 types)'},
 {'file': 'S1 Text',
  'line': 96,
  'quote': 'has median conservation percentile 0.53, indistinguishable from the expression-matched null',
  'outcome': 'joins (P4)',
  'what': 'full human transcription-factor census (1,217 genes) against the expression-matched null: median conservation percentile 0.53',
  'new_row_key': 'P4: transcription-factor census against the expression-matched null',
  'note': 'said to be: not significant'},
 {'file': 'S1 Text',
  'line': 96,
  'quote': 'has median conservation percentile 0.53, indistinguishable from the expression-matched null and below the jointly matched one',
  'outcome': 'joins (P4)',
  'what': "full human transcription-factor census (1,217 genes) against the jointly matched null: median conservation percentile 0.53, 'below the "
          "jointly matched one'",
  'new_row_key': 'P4: transcription-factor census against the joint null',
  'note': 'said to be: not significant'},
 {'file': 'S1 Text',
  'line': 96,
  'quote': 'canonical non-transcription-factor markers of these cell types sit at the jointly matched null',
  'outcome': 'joins (P4)',
  'what': 'canonical non-transcription-factor markers against the jointly matched null; no statistic',
  'new_row_key': 'P4: non-transcription-factor markers against the joint null',
  'note': 'said to be: not significant'},
 {'file': 'S1 Text',
  'line': 98,
  'quote': 'The conserved set gives obs/null = 0.384, far below the divergent set (0.709) and the expression-matched-random mean (0.525 ± 0.012), '
           'placing it >11 SD below the matched-random mean',
  'outcome': 'borderline (P5)',
  'what': 'configuration on the conserved-C quartile (obs/null = 0.384) against 20 expression-matched random sets (mean 0.525 ± 0.012; more than 11 '
          'SD below)',
  'borderline_key': 'B1: the conserved-quartile configuration against expression-matched random gene sets',
  'note': 'P4: a test with no row (obs/null 0.384 against 20 matched-random sets, mean 0.525, sd 0.012; 0 of 20 at or below; no p stored): +1. Or a '
          "magnitude: the paper reports it 'as a contrast (conserved versus divergent, conserved versus matched-random) rather than as an absolute "
          "effect' (manuscript line 188), on the ground of T62: outside, +0"},
 {'file': 'S1 Text',
  'line': 98,
  'quote': 'the interpretable contrasts (conserved vs divergent; conserved vs expression-matched-random) both favor the conserved set',
  'outcome': 'borderline (P5)',
  'what': 'two contrasts: conserved against divergent set, and conserved set against expression-matched random sets; no statistic in this sentence',
  'borderline_key': 'B1: the conserved-quartile configuration against expression-matched random gene sets',
  'note': 'P4: a test with no row (obs/null 0.384 against 20 matched-random sets, mean 0.525, sd 0.012; 0 of 20 at or below; no p stored): +1. Or a '
          "magnitude: the paper reports it 'as a contrast (conserved versus divergent, conserved versus matched-random) rather than as an absolute "
          "effect' (manuscript line 188), on the ground of T62: outside, +0"},
 {'file': 'S1 Text',
  'line': 98,
  'quote': 'the master-TF enrichment recovers in all 200 halves',
  'outcome': 'P2',
  'what': 'master-TF enrichment recomputed in each of the 200 donor-split halves',
  'new_row_key': 'P2: master-regulator recovery across donor-split halves',
  'note': 'said to be: pass rate (200 of 200 halves)'},
 {'file': 'S1 Text',
  'line': 98,
  'quote': 'the master-TF enrichment recovers in all 200 halves and in each protocol (10x and Smart-seq2 percentiles both 0.91)',
  'outcome': 'borderline (P5)',
  'what': 'master-TF enrichment recomputed within each protocol (10x; Smart-seq2): percentiles both 0.91',
  'borderline_key': 'B5: the master-regulator enrichment within each protocol (10x only; Smart-seq2 only)',
  'note': 'P2: the same test repeated on two subsets of the cells, with the 200 halves: a pass-rate row, +0. Or P4: two tests with no row (stored '
          'overlap p 0.004 and 0.001, two of the 81): +2'},
 {'file': 'S1 Text',
  'line': 98,
  'quote': 'the master-TF result itself is protocol-invariant',
  'outcome': 'borderline (P5)',
  'what': 'master-TF enrichment across protocols (10x, Smart-seq2); no statistic in this clause',
  'borderline_key': 'B5: the master-regulator enrichment within each protocol (10x only; Smart-seq2 only)',
  'note': 'P2: the same test repeated on two subsets of the cells, with the 200 halves: a pass-rate row, +0. Or P4: two tests with no row (stored '
          'overlap p 0.004 and 0.001, two of the 81): +2'},
 {'file': 'S1 Text',
  'line': 100,
  'quote': 'leaves the master-regulator enrichment in place: median conservation percentile 0.921 against matched nulls of 0.505 '
           '(expression-matched) and 0.715 (joint expression-and-specificity-matched)',
  'outcome': 'joins (P4)',
  'what': 'master regulators in the 8,435 orthologs detected in all 35 types, against the expression-matched null: median conservation percentile '
          '0.921 against 0.505',
  'new_row_key': 'ruling A',
  'note': 'said to be: significant'},
 {'file': 'S1 Text',
  'line': 100,
  'quote': 'leaves the master-regulator enrichment in place: median conservation percentile 0.921 against matched nulls of 0.505 '
           '(expression-matched) and 0.715 (joint expression-and-specificity-matched)',
  'outcome': 'row',
  'row': 'T95',
  'note': 'said to be: significant'},
 {'file': 'S1 Text',
  'line': 106,
  'quote': 'the covariance statistic remains above a permutation null constructed on the restricted subset in all 36 cells — three pairs, two '
           'weightings, k ∈ {1, 3, 5}, pre- and post-rotation — each at the floor of the 10,000-permutation test',
  'outcome': 'P2',
  'row': 'T104',
  'note': 'said to be: pass rate (36 of 36 cells)'},
 {'file': 'S1 Text',
  'line': 108,
  'quote': 'in the primary human–mouse pair the k = 1 statistic does not clear its null at all',
  'outcome': 'row',
  'row': 'T71,T74',
  'note': 'said to be: not significant'},
 {'file': 'S2 Text',
  'line': 7,
  'quote': 'The Krzanowski statistic clears its null but the axis is not shared.',
  'outcome': 'row',
  'row': 'T69,T66',
  'note': 'said to be: significant'},
 {'file': 'S2 Text',
  'line': 13,
  'quote': 'the magnitude of the CPC1 gene loading correlates with gene length (pooled Spearman ρ ≈ 0.34 for canonical transcript length and ≈ 0.44 '
           'for genomic span, with per-type p < 0.05 in every type)',
  'outcome': 'P2',
  'row': 'T107',
  'note': 'said to be: pass rate (every type; no count printed)'}]


def figures():
    n0 = len(LINES)
    for it in FIGURE_ITEMS:
        src = text_lines(it["script"])
        ok = src[it["line"] - 1].strip() == it["source_line"].strip()
        check(f"{it['figure']} {it['panel']}: the cited line of {it['script']} ({it['line']}) is as recorded", ok, src[it["line"] - 1].strip()[:120])
        sp, sf = "", ""
        if "stored_locator" in it:
            sf, path = it["stored_locator"]
            sp = fnum(jget(sf, path))
        seen = {"yes": "Seen in the rendered file.", "no": "In the script; not visible in the rendered file."}.get(it["seen_in_render"], "Rendered file not checked.")
        add("figure", it["script"], f"{it['figure']}, panel {it['panel']} (line {it['line']})", it["printed"], it["outcome"], row=it.get("row", ""),
            what=it.get("what", ""), stored_p=sp, stored_file=sf, new_row_key=it.get("new_row_key", ""), kept_key=it.get("kept_key", ""),
            note=(it.get("note", "") + ". " if it.get("note") else "") + seen)
    return len(LINES) - n0


def statements():
    n0 = len(LINES)
    for st in STATEMENTS:
        rel = TEXTS[st["file"]]
        ln = text_lines(rel)[st["line"] - 1]
        check(f"{st['file']} line {st['line']}: the quoted statement stands on that line", st["quote"] in ln, st["quote"][:80])
        assert (st["outcome"] == "borderline (P5)") == bool(st.get("borderline_key")), st
        add("statement", rel, f"line {st['line']}", st["quote"], st["outcome"], row=st.get("row", ""), what=st.get("what", ""),
            stored_p=st.get("stored_p", ""), stored_file=st.get("stored_file", ""), new_row_key=st.get("new_row_key", ""), note=st.get("note", ""),
            borderline_key=st.get("borderline_key", ""))
    return len(LINES) - n0


KEYWORDS = re.compile(r"significan|n\.s\.|clear(s|ed|ing)? (its|their|the|that|correction|p\b|a |multiple)|beats?\b|outperform|exceed(s|ed|ing)? (its|their|the|both)"
                      r"|above its|above their|beyond its|survive|does not reach|do not reach|did not reach|indistinguishable|at the .{0,30}null\b"
                      r"|sits? (at|slightly|just)|non-replication|not replicate|replicates?\b|recover(s|ed)? in|detected\b|falls? (just )?below its")


def coverage():
    """An independent look: every line of the three texts with a word of significance should carry a statement or a
    printed p. Lines that carry neither are listed, to be read."""
    covered = {(x["source_file"], x["where"]) for x in LINES if x["source"] in ("statement", "text p")}
    hits, bare = 0, []
    for name, rel in TEXTS.items():
        for i, ln in enumerate(text_lines(rel), 1):
            sents = [t.strip() for t in re.split(r"(?<=[.;])\s+", ln) if KEYWORDS.search(t)]
            if not sents:
                continue
            hits += 1
            if (rel, f"line {i}") not in covered:
                bare.append({"file": name, "line": i, "sentences": [t[:300] for t in sents]})
    return {"lines_with_a_word_of_significance": hits, "of_which_carry_a_statement_or_a_printed_p": hits - len(bare), "lines_that_carry_neither": bare}


def main():
    n_tab = tables()
    n_fig = figures()
    n_st = statements()
    n_txt, n_matches = texts()
    by_outcome = {o: sum(1 for x in LINES if x["outcome"] == o) for o in OUTCOMES}
    by_source = {}
    for x in LINES:
        d = by_source.setdefault(x["source"], {o: 0 for o in OUTCOMES})
        d[x["outcome"]] += 1
    new_keys = []
    for x in LINES:
        if x["new_row_key"] and x["new_row_key"] not in new_keys:
            new_keys.append(x["new_row_key"])
    check("every line that maps to a row, a P1 note or an existing pass-rate row names it; every other line names a new row or is not a test",
          all(x["row"] or x["new_row_key"] or x["outcome"] in ("not a test", "borderline (P5)") for x in LINES))
    bad = [c for c in CHECKS if not c["ok"]]
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(COLUMNS)
        for x in LINES:
            w.writerow([x[c] for c in COLUMNS])
    doc = {
        "what": ("Census of printed p-values and of statements of significance without a number (brief 8, census pass, step 2). "
                 "One line per printed p, q or significance mark and per statement, with its outcome under the census rules of amendment 3."),
        "script": REV + "census_printed_tests.py",
        "plan": "analysis/redteam/revision/PLAN.md, 'Brief 8, amendment 3 (2026-11-21)' (commit 0820a45)",
        "date": datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z"),
        "columns": COLUMNS, "outcomes": OUTCOMES,
        "lines": LINES,
        "counts": {"lines": len(LINES), "by_source": {"tables": n_tab, "figure panels": n_fig, "statements without a number": n_st,
                                                      "printed p-values of the three texts": n_txt},
                   "matches_of_the_search_pattern_in_the_three_texts": n_matches,
                   "by_outcome": by_outcome, "by_source_and_outcome": by_source},
        "new_rows_in_the_order_of_this_file": new_keys,
        "p_values_kept_out_by_P1_or_P3": KEPT_OUT,
        "p_values_kept_out_by_P1_or_P3_total": sum(v["p_values"] for v in KEPT_OUT.values()),
        "borderline_items": {k: [x["id"] for x in LINES if x["borderline_key"] == k] for k in dict.fromkeys(x["borderline_key"] for x in LINES if x["borderline_key"])},
        "coverage_of_the_three_texts": coverage(),
        "tables_read": TABLES_READ,
        "figures_read": FIGURES,
        "checks": CHECKS, "checks_failed": len(bad),
        "files_read_sha256": FILES_READ,
    }
    OUT_JSON.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"lines {len(LINES)}: tables {n_tab}, figures {n_fig}, statements {n_st}, text p {n_txt} ({n_matches} matches)")
    print("by outcome:", by_outcome)
    print("new rows:", new_keys)
    print(f"checks {len(CHECKS)}, failed {len(bad)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
