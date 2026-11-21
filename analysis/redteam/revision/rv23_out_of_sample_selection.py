#!/usr/bin/env python3
"""RV23 (brief 8, closing pass; PLAN.md, "Brief 8, amendment 4"): the out-of-sample selection control.

Three submitted scripts of analysis/conserved_contribution/ write three result files that are not on disk and that
hold the numbers of S1 Text line 76 and manuscript line 105:

    block1_form_a.py     -> block1_form_a_results.json      the three mean C values
    block3_form_b.py     -> block3_form_b_results.json      the forty comparisons, the hundred random sets, the z values
    item1_retention.py   -> item1_retention_results.json    the retained share

This file runs them as tracked, each in its own process, with their own seeds, permutations and draws, and copies
what they write beside themselves into this folder under the names the brief gives.

One of them cannot run as it stands in this clone. block3_form_b.py reads four per-donor aggregate files from
analysis/conserved_contribution/donor_stability/, which are not tracked and are not in this clone. A set is on disk
in the other clone (~/cellwarp), in the folder of the same name. It is read there, in place, through a mirrored code
path: the script's own source is executed with TWO lines changed, the two that name the folder of the aggregates.
Nothing is copied from the other clone and nothing is written there.

Before the run the aggregates are checked against the record with the tracked definitions (Agg, Cvec): the two
donor-split columns of S11 Table (C on each half of the first donor split) gene by gene, and three stored values of
the tracked donor_stability_results.json (100 donor splits). If the criterion is not met, nothing is run. The
criterion was changed once, after a first run had stopped on it; the result file says how and why.

No method, seed, number of permutations or number of draws is changed. Run from the clone root:
    .venv/bin/python -I -B analysis/redteam/revision/rv23_out_of_sample_selection.py
"""
import sys

sys.dont_write_bytecode = True

import ast
import datetime
import hashlib
import json
import platform
import shutil
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CC = REPO / "analysis/conserved_contribution"
DONOR = CC / "donor_stability"
OTHER_CLONE_DONOR = Path.home() / "cellwarp/analysis/conserved_contribution/donor_stability"
AGG_FILES = ["agg_human_cap10000.npz", "agg_human_cap10000_groups.csv",
             "agg_mouse_cap10000.npz", "agg_mouse_cap10000_groups.csv"]
SCRIPT = {"block1": CC / "block1_form_a.py", "block3": CC / "block3_form_b.py", "item1": CC / "item1_retention.py"}
WRITTEN = {"block1": CC / "block1_form_a_results.json", "block3": CC / "block3_form_b_results.json",
           "item1": CC / "item1_retention_results.json"}
COPY = {"block1": HERE / "rv23_block1_form_a_results.json", "block3": HERE / "rv23_block3_form_b_results.json",
        "item1": HERE / "rv23_item1_retention_results.json"}
S11 = REPO / "docs/supplementary_materials/table_S11_gene_conservation.csv"
STORED = DONOR / "donor_stability_results.json"
OUT = HERE / "rv23_out_of_sample_selection.json"

# the two lines of block3_form_b.py that name the folder of the aggregates, and what is run in their place
SUBS = [
    ['ns["HERE"] = DONOR',
     'ns["HERE"] = AGG_DIR_RV23'],
    ['genes = list(np.load(DONOR / "agg_human_cap10000.npz", allow_pickle=True)["genes"])',
     'genes = list(np.load(AGG_DIR_RV23 / "agg_human_cap10000.npz", allow_pickle=True)["genes"])'],
]
BOOT = r'''
import json, sys
from pathlib import Path
script, agg, subs = Path(sys.argv[1]), Path(sys.argv[2]), json.loads(sys.argv[3])
src = script.read_text(encoding="utf-8")
for old, new in subs:
    assert src.count(old) == 1, old
    src = src.replace(old, new)
sys.argv = [str(script)]
exec(compile(src, str(script), "exec"), {"__name__": "__main__", "__file__": str(script), "AGG_DIR_RV23": agg})
'''

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append({"check": name, "ok": bool(ok), "detail": detail if isinstance(detail, str) else repr(detail)})
    if not ok:
        print(f"CHECK FAILED: {name} | {detail}", flush=True)
    return bool(ok)


def rel(p):
    p = Path(p)
    try:
        return str(p.resolve().relative_to(REPO))
    except ValueError:
        return "~/" + str(p.resolve().relative_to(Path.home()))


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def write_out(out):
    out["checks"] = CHECKS
    out["checks_failed"] = sum(1 for c in CHECKS if not c["ok"])
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8")
    print(f"wrote {rel(OUT)} | checks {len(CHECKS)}, failed {out['checks_failed']}", flush=True)


def run(cmd, label):
    """One submitted script in its own process; its printed report is shown as it comes and kept."""
    t0 = time.time()
    lines = []
    p = subprocess.Popen(cmd, cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in p.stdout:
        lines.append(line.rstrip("\n"))
        print(f"[{label}] {line}", end="", flush=True)
    rc = p.wait()
    return {"exit_code": rc, "seconds": round(time.time() - t0, 1), "printed_report": lines}


def identity_of_the_aggregates(agg_dir):
    """The aggregates on disk against the record: three stored values of donor_stability_results.json (100 donor
    splits, lines 169 to 194 of run_donor_stability.py) and the two donor-split columns of S11 Table (split 0).
    Agg and Cvec are the tracked definitions, extracted from run_donor_stability.py as block3_form_b.py extracts them."""
    import numpy as np
    import pandas as pd
    from scipy import stats

    src = (DONOR / "run_donor_stability.py").read_text(encoding="utf-8")
    ns = dict(np=np, pd=pd, stats=stats)
    found = []
    for node in ast.parse(src).body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in {"Agg", "Cvec"}:
            exec(compile(ast.Module(body=[node], type_ignores=[]), str(DONOR / "run_donor_stability.py"), "exec"), ns)
            found.append(node.name)
    check("Agg and Cvec are taken from the tracked run_donor_stability.py", sorted(found) == ["Agg", "Cvec"], found)
    ns["HERE"] = agg_dir
    core = pd.read_csv(CC / "gene_conservation_core.csv")
    genes = list(np.load(agg_dir / "agg_human_cap10000.npz", allow_pickle=True)["genes"])
    core = core.set_index("gene_id").loc[genes].reset_index()
    ns["NG"] = len(genes)
    mean_expr = core["mean_expression"].values.astype(float)
    valid = core["C_pearson"].notna().values & np.isfinite(mean_expr)
    H, M = ns["Agg"]("human", 10000), ns["Agg"]("mouse", 10000)
    Cvec = ns["Cvec"]
    hd, md = H.all_donors(), M.all_donors()

    def cons(C):
        v = valid & ~np.isnan(C)
        idx = np.where(v)[0]
        Cv = C[idx]
        return set(idx[Cv >= np.quantile(Cv, 0.75)].tolist())

    cross, jacc, first, n_genes, with_ties = [], [], None, [], 0
    for s in range(100):
        rs = np.random.default_rng(100 + s)
        hp, mp = rs.permutation(hd), rs.permutation(md)
        hA, hB = set(hp[:len(hp) // 2]), set(hp[len(hp) // 2:])
        mA, mB = set(mp[:len(mp) // 2]), set(mp[len(mp) // 2:])
        CA, _ = Cvec(H.centroid(hA), M.centroid(mA))
        CB, _ = Cvec(H.centroid(hB), M.centroid(mB))
        m = ~np.isnan(CA) & ~np.isnan(CB) & valid
        cross.append(stats.spearmanr(CA[m], CB[m])[0])
        n_genes.append(int(m.sum()))
        with_ties += int(len(np.unique(CA[m])) < m.sum() or len(np.unique(CB[m])) < m.sum())
        a, b = cons(CA), cons(CB)
        jacc.append(len(a & b) / len(a | b))
        if s == 0:
            first = (CA.copy(), CB.copy(), m.copy())
    stored = json.loads(STORED.read_text(encoding="utf-8"))["donor_split_cap10000"]
    got = {"cross_half_C_spearman_median": float(np.median(cross)),
           "cross_half_C_spearman_p2_5": float(np.percentile(cross, 2.5)),
           "conserved_jaccard_median": float(np.median(jacc))}
    three = {k: {"stored": stored[k], "from_these_aggregates": v, "difference": v - stored[k]} for k, v in got.items()}
    first_criterion = all(abs(x["difference"]) < 1e-9 for x in three.values())

    # the two donor-split columns of S11 Table: C on each half of split 0, gene by gene
    s11 = pd.read_csv(S11).set_index("gene_id")
    cols, refs = {}, []
    for col, C in (("donor_split_C_A", first[0]), ("donor_split_C_B", first[1])):
        ref = s11[col].reindex(genes).values.astype(float)
        refs.append(ref)
        both = ~np.isnan(ref) & ~np.isnan(C)
        cols[col] = {"genes_in_the_aggregate": len(genes), "genes_with_a_value_in_S11": int((~np.isnan(ref)).sum()),
                     "genes_with_a_value_here": int((~np.isnan(C)).sum()),
                     "same_genes_without_a_value": bool(np.array_equal(np.isnan(ref), np.isnan(C))),
                     "genes_compared": int(both.sum()),
                     "genes_identical_to_the_last_bit": int((ref[both] == C[both]).sum()),
                     "genes_that_differ": int((ref[both] != C[both]).sum()),
                     "largest_absolute_difference": float(np.max(np.abs(ref[both] - C[both]))) if both.any() else None}
    m0 = first[2]
    rho_s11 = float(stats.spearmanr(refs[0][m0], refs[1][m0])[0])
    rho_here = float(stats.spearmanr(first[0][m0], first[1][m0])[0])
    n_typ = int(np.median(n_genes))
    per_swap = 12 / n_typ ** 2

    # the criterion
    s11_ok = all(c["same_genes_without_a_value"] and c["genes_compared"] > 15000 and c["largest_absolute_difference"] <= 1e-12
                 for c in cols.values())
    jacc_ok = abs(three["conserved_jaccard_median"]["difference"]) <= 1e-12
    corr_ok = all(abs(three[k]["difference"]) <= 1e-6 for k in ("cross_half_C_spearman_median", "cross_half_C_spearman_p2_5"))
    check("split 0 of these aggregates returns the two donor-split columns of S11 Table, gene by gene, within 1e-12", s11_ok, cols)
    check("the aggregates return the stored Jaccard median of the conserved sets over 100 donor splits", jacc_ok,
          three["conserved_jaccard_median"])
    check("the aggregates return the two stored cross-half rank correlations within 1e-6", corr_ok,
          {k: three[k]["difference"] for k in ("cross_half_C_spearman_median", "cross_half_C_spearman_p2_5")})
    same = s11_ok and jacc_ok and corr_ok
    return {"what": "identity of the aggregates read from the other clone: recomputed with the tracked Agg and Cvec",
            "human_donors": int(len(hd)), "mouse_donors": int(len(md)), "genes": len(genes),
            "valid_genes": int(valid.sum()),
            "criterion": "(i) the two donor-split columns of S11 Table (C on each half of split 0) are returned gene by gene "
                         "within 1e-12, with the same genes without a value; (ii) the stored Jaccard median over 100 donor "
                         "splits is returned within 1e-12; (iii) the two stored cross-half rank correlations are returned "
                         "within 1e-6",
            "criterion_met": bool(same),
            "first_criterion": {
                "rule": "each of the three stored values within 1e-9",
                "met": bool(first_criterion),
                "note": "This was the criterion of the first run of this script (16:33 on 2026-11-21). It failed on the two "
                        "rank correlations, by 4e-8 and 1e-7, and the script stopped as it was written, with nothing run. "
                        "A diagnostic (command log) showed why: C is returned for every gene within one unit in the last "
                        "place (see the S11 columns), and a rank correlation over about 15,900 genes moves by up to "
                        "12/n^2, about 5e-8, when a last-place difference swaps two adjacent ranks. The criterion above "
                        "replaced it before the second run. The replacement was made after the failure was seen.",
            },
            "three_stored_values": three, "stored_file": rel(STORED),
            "S11_donor_split_columns": cols,
            "split_0_rank_correlation": {"from_the_S11_columns": rho_s11, "from_these_aggregates": rho_here,
                                         "difference": rho_here - rho_s11, "genes": int(m0.sum())},
            "rank_correlation_change_per_swap_of_adjacent_ranks_at_most": per_swap,
            "genes_per_split_median": n_typ,
            "splits_with_exactly_tied_C_values": with_ties}, bool(same)


def number(name, where, printed, value, decimals, percent=False, note=""):
    """One printed number against the value of this run, at the printed precision."""
    v = value * 100 if percent else value
    shown = f"{v:.{decimals}f}"
    p = float(printed)
    return {"number": name, "where_printed": where, "printed": printed + ("%" if percent else ""),
            "this_run": value, "this_run_at_the_printed_precision": shown + ("%" if percent else ""),
            "agrees_at_the_printed_precision": shown == printed,
            "relative_difference_from_the_printed_value": abs(v - p) / abs(p),
            "differs_by_more_than_a_tenth": abs(v - p) > 0.1 * abs(p), "note": note}


def main():
    t_start = time.time()
    import numpy
    import pandas
    import scipy

    out = {
        "what": "RV23: the out-of-sample selection control, from runs of the three submitted scripts as tracked",
        "script": rel(__file__),
        "plan": "analysis/redteam/revision/PLAN.md, 'Brief 8, amendment 4 (2026-11-21)' (commit cac0576)",
        "date": datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z"),
        "environment": {"python": platform.python_version(), "numpy": numpy.__version__, "pandas": pandas.__version__,
                        "scipy": scipy.__version__, "platform": platform.platform()},
        "gate": "none: amendment 4 sets no gate for RV23 (no stored run to reproduce); the printed numbers are the "
                "comparison",
    }

    # ---- 1. the inputs --------------------------------------------------------------------------------------
    here_ok = all((DONOR / f).exists() for f in AGG_FILES)
    other_ok = all((OTHER_CLONE_DONOR / f).exists() for f in AGG_FILES)
    agg_dir = DONOR if here_ok else OTHER_CLONE_DONOR
    out["aggregates"] = {
        "files": AGG_FILES,
        "where_block3_form_b_looks_for_them": rel(DONOR), "present_there": here_ok,
        "found_on_disk": rel(OTHER_CLONE_DONOR) if other_ok else None,
        "read_from": rel(agg_dir) if (here_ok or other_ok) else None,
        "note": "not tracked (the script's header: 'not deposited in this repository'). Read in place from the other "
                "clone; no git command was run there, nothing was copied from it and nothing written to it.",
    }
    if not (here_ok or other_ok):
        check("the per-donor aggregates of block3_form_b.py are on disk", False, AGG_FILES)
        out["stopped"] = ("stop point 4: an input of RV23 is not on disk: the per-donor aggregates " + ", ".join(AGG_FILES)
                          + ". Nothing was run.")
        write_out(out)
        return
    out["aggregates"]["sha256"] = {f: sha256(agg_dir / f) for f in AGG_FILES}
    out["aggregates"]["bytes"] = {f: (agg_dir / f).stat().st_size for f in AGG_FILES}
    out["aggregates"]["modified"] = {f: datetime.datetime.fromtimestamp((agg_dir / f).stat().st_mtime).strftime("%Y-%m-%d %H:%M")
                                     for f in AGG_FILES}
    t0 = time.time()
    ident, same = identity_of_the_aggregates(agg_dir)
    ident["seconds"] = round(time.time() - t0, 1)
    out["aggregates"]["identity"] = ident
    if not same:
        out["stopped"] = ("the aggregates found on disk do not meet the identity criterion, so they are not shown to be "
                          "the input of the submitted run. Nothing was run (no other input is substituted).")
        write_out(out)
        return

    existed = {k: p.exists() for k, p in WRITTEN.items()}
    out["result_files_existed_before_the_run"] = existed

    # ---- 2. the three runs ----------------------------------------------------------------------------------
    py = [sys.executable, "-I", "-B", "-u"]
    runs = {}
    runs["block1"] = run(py + [str(SCRIPT["block1"])], "block1")
    src3 = SCRIPT["block3"].read_text(encoding="utf-8")
    for old, _ in SUBS:
        check(f"block3_form_b.py holds this line once: {old[:60]}", src3.count(old) == 1)
    if here_ok:
        runs["block3"] = run(py + [str(SCRIPT["block3"])], "block3")
        how3 = "as tracked, unchanged (the aggregates are where the script looks for them)"
    else:
        runs["block3"] = run(py + ["-c", BOOT, str(SCRIPT["block3"]), str(agg_dir), json.dumps(SUBS)], "block3")
        how3 = ("mirrored: the script's own source executed with two lines changed, the two that name the folder of the "
                "aggregates; every other line, the seeds, the 2,000 permutations and the 100 matched draws are the script's")
    runs["item1"] = run(py + [str(SCRIPT["item1"])], "item1") if runs["block3"]["exit_code"] == 0 else \
        {"exit_code": None, "seconds": 0, "printed_report": ["not run: block3_form_b.py did not finish"]}
    for k, r in runs.items():
        check(f"{SCRIPT[k].name} ran to its end", r["exit_code"] == 0, r["printed_report"][-3:])
    out["code_path"] = {
        "block1_form_a.py": "as tracked, unchanged, in its own process",
        "block3_form_b.py": how3,
        "item1_retention.py": "as tracked, unchanged, in its own process (it reads the file block3_form_b.py wrote)",
        "lines_changed_in_block3_form_b": [{"submitted": a, "as_run": b} for a, b in SUBS] if not here_ok else [],
        "AGG_DIR_RV23": rel(agg_dir),
        "bootstrap_that_runs_the_changed_source": BOOT.strip().split("\n") if not here_ok else [],
        "scripts_sha256": {rel(p): sha256(p) for p in list(SCRIPT.values()) + [
            DONOR / "run_donor_stability.py", CC / "run_gate.py", CC / "gate_lib.py", REPO / "src/cellwarp/procrustes.py"]},
    }
    out["runs"] = {k: {"script": rel(SCRIPT[k]), "exit_code": r["exit_code"], "seconds": r["seconds"],
                       "printed_report": r["printed_report"]} for k, r in runs.items()}
    if any(r["exit_code"] != 0 for r in runs.values()):
        out["stopped"] = "a submitted script did not run to its end; see 'runs'"
        write_out(out)
        return

    # ---- 3. copies of what the scripts wrote ----------------------------------------------------------------
    files = {}
    for k in ("block1", "block3", "item1"):
        shutil.copyfile(WRITTEN[k], COPY[k])
        files[k] = {"written_by_the_script": rel(WRITTEN[k]), "copy": rel(COPY[k]),
                    "sha256": sha256(WRITTEN[k]), "bytes": WRITTEN[k].stat().st_size,
                    "copy_identical": sha256(WRITTEN[k]) == sha256(COPY[k]),
                    "existed_before_the_run": existed[k], "tracked": False}
        check(f"the copy of {WRITTEN[k].name} is identical to what the script wrote", files[k]["copy_identical"])
    out["result_files"] = files

    # ---- 4. the numbers -------------------------------------------------------------------------------------
    np = numpy
    d1 = json.loads(WRITTEN["block1"].read_text(encoding="utf-8"))
    d3 = json.loads(WRITTEN["block3"].read_text(encoding="utf-8"))
    di = json.loads(WRITTEN["item1"].read_text(encoding="utf-8"))

    def arm(rec, prefix):
        return rec[[x for x in rec if x.startswith(prefix)][0]]

    cases = []
    for rec in d3["splits"]:
        for key, tag in (("select_A_eval_B", "A->B"), ("select_B_eval_A", "B->A")):
            T, I, F = arm(rec[key], "T ")["ratio"], arm(rec[key], "I ")["ratio"], arm(rec[key], "F ")["ratio"]
            cases.append({"split": rec["split"], "direction": tag, "T_out_of_sample": T, "I_in_sample": I,
                          "F_full_gene_space": F, "margin_F_minus_T": F - T, "T_below_F": T < F})
    margins = np.array([c["margin_F_minus_T"] for c in cases])
    n_cases, n_out = len(cases), sum(c["T_below_F"] for c in cases)
    check("twenty splits in both directions: forty cases", n_cases == 40 and len(d3["splits"]) == 20, n_cases)
    check("item1_retention.py formed its ratios from the same forty cases",
          di["n_cases"] == 40 and all(abs(a["T"] - b["T_out_of_sample"]) < 1e-15 for a, b in zip(di["cases"], cases)))

    directions = {}
    for rec in d3["splits"]:
        for key, tag in (("select_A_eval_B", "A->B"), ("select_B_eval_A", "B->A")):
            ms = [x for x in rec[key] if x.startswith("M ")]
            if not ms:
                continue
            M = rec[key][ms[0]]
            T = arm(rec[key], "T ")["ratio"]
            r = np.array(M["ratios"])
            at_or_below = int((r <= T).sum())
            directions[f"split {rec['split']}, {tag}"] = {
                "split": rec["split"], "direction": tag, "random_sets": int(len(r)),
                "T_out_of_sample_ratio": T, "random_mean": M["mean"], "random_sd": M["sd"],
                "random_min": M["min"], "random_max": M["max"],
                "random_sets_above_the_selected_set": int((r > T).sum()),
                "random_sets_at_or_below_the_selected_set": at_or_below,
                "selected_set_below_all_random_sets": bool(T < r.min()),
                "z": (T - M["mean"]) / M["sd"],
                "p_bound": f"{at_or_below + 1}/{len(r) + 1}", "p_bound_value": (at_or_below + 1) / (len(r) + 1),
            }
    check("the random sets are drawn for split 0 only, in both directions, one hundred each",
          sorted(directions) == ["split 0, A->B", "split 0, B->A"] and all(v["random_sets"] == 100 for v in directions.values()),
          sorted(directions))
    zs = sorted(v["z"] for v in directions.values())

    ab = d1["select_A_eval_B"]
    gain = (ab["mean_out_of_sample"] - ab["mean_all"]) / (ab["mean_in_sample"] - ab["mean_all"])
    L76, L105 = "S1 Text line 76", "manuscript line 105; S1 Text line 76"
    numbers = [
        number("margin over the full gene space, median (F - T over the forty cases)", L76, "0.121", float(np.median(margins)), 3),
        number("margin over the full gene space, minimum", L76, "0.092", float(margins.min()), 3),
        number("z against the hundred random sets, the larger of the two", L76, "-8.9", zs[1], 1,
               note="the text gives the two z values without naming the direction; they are compared in order of size"),
        number("z against the hundred random sets, the smaller of the two", L76, "-12.4", zs[0], 1),
        number("retained share of the advantage, median", L105, "90", di["retention"]["median"], 0, percent=True),
        number("retained share, lower quartile", L76, "79", di["retention"]["iqr"][0], 0, percent=True),
        number("retained share, upper quartile", L76, "99", di["retention"]["iqr"][1], 0, percent=True),
        number("mean C on the other half of genes selected on one half", L76, "0.663", ab["mean_out_of_sample"], 3,
               note="select on half A, evaluate on half B (the direction the script's header names)"),
        number("mean C of genes selected on the evaluation half", L76, "0.730", ab["mean_in_sample"], 3),
        number("mean C of all genes", L76, "0.318", ab["mean_all"], 3),
    ]
    extra = [
        number("share of the apparent gain that survives, (0.663 - 0.318) / (0.730 - 0.318)", L76, "84", gain, 0, percent=True,
               note="printed as 'roughly 84%'; not in the list of amendment 4, given because the same script prints it"),
    ]
    counts = {
        "forty_comparisons": {"printed": "all forty (S1 Text line 76); every one of forty (manuscript line 105)",
                              "cases": n_cases, "selected_set_outperforms_the_full_gene_space": n_out,
                              "as_printed": n_out == 40 and n_cases == 40},
        "hundred_random_sets": {"printed": "falls below all one hundred (both lines)",
                                "per_direction": {k: f"{v['random_sets_above_the_selected_set']} of {v['random_sets']}"
                                                  for k, v in directions.items()},
                                "as_printed": all(v["selected_set_below_all_random_sets"] and v["random_sets"] == 100
                                                  for v in directions.values())},
    }
    differ = [n["number"] for n in numbers + extra if not n["agrees_at_the_printed_precision"]]
    tenth = [n["number"] for n in numbers + extra if n["differs_by_more_than_a_tenth"]]
    out["numbers_of_amendment_4"] = numbers
    out["further_printed_numbers_of_the_same_scripts"] = extra
    out["counts"] = counts
    out["directions_for_the_pass_rate_row_of_B2"] = directions
    out["cases"] = cases
    out["retention"] = di["retention"]
    out["block1_select_A_eval_B"] = ab
    out["block1_select_B_eval_A"] = d1["select_B_eval_A"]
    out["summary"] = {
        "numbers_that_differ_at_the_printed_precision": differ,
        "numbers_that_differ_by_more_than_a_tenth": tenth,
        "forty_of_forty": counts["forty_comparisons"]["as_printed"],
        "hundred_of_hundred_in_both_directions": counts["hundred_random_sets"]["as_printed"],
        "stop_point_5_reached": bool(tenth) or not counts["forty_comparisons"]["as_printed"]
                                or not counts["hundred_random_sets"]["as_printed"],
        "rule": "the values of this run are the values of record; where a value equals the printed one at the printed "
                "precision the text stands, where it differs the revised text takes the value of this run; 'in every "
                "one of forty' and 'below all one hundred' stay only if the counts are 40 of 40 and 100 of 100",
    }
    out["run_time_seconds"] = {k: r["seconds"] for k, r in runs.items()}
    out["block3_wall_sec_as_the_script_records_it"] = d3.get("wall_sec")
    out["inputs_read"] = {
        "block1_form_a.py": {rel(S11): {"sha256": sha256(S11), "tracked": True}},
        "block3_form_b.py": {
            **{rel(p): {"sha256": sha256(p), "tracked": True} for p in (
                CC / "gene_conservation_core.csv", DONOR / "run_donor_stability.py", CC / "run_gate.py", CC / "gate_lib.py",
                REPO / "src/cellwarp/procrustes.py")},
            **{rel(agg_dir / f): {"sha256": out["aggregates"]["sha256"][f], "tracked": False} for f in AGG_FILES}},
        "item1_retention.py": {rel(WRITTEN["block3"]): {"sha256": files["block3"]["sha256"], "tracked": False}},
    }
    out["total_seconds"] = round(time.time() - t_start, 1)
    write_out(out)

    print(f"forty comparisons: {n_out} of {n_cases}; margins median {np.median(margins):.4f}, minimum {margins.min():.4f}")
    for k, v in directions.items():
        print(f"{k}: selected set {v['T_out_of_sample_ratio']:.4f}; {v['random_sets_above_the_selected_set']} of "
              f"{v['random_sets']} random sets above it; z = {v['z']:.2f}")
    for n in numbers + extra:
        print(f"{'  ' if n['agrees_at_the_printed_precision'] else '* '}{n['number']}: printed {n['printed']}, "
              f"this run {n['this_run_at_the_printed_precision']} ({n['this_run']:.6f})")
    print("differ at the printed precision:", differ or "none", "| by more than a tenth:", tenth or "none")


if __name__ == "__main__":
    main()
