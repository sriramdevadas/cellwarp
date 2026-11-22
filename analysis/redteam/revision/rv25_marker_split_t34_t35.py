#!/usr/bin/env python3
"""RV25 (brief 9, second pass; PLAN.md, "Brief 9, amendment 1 (2026-11-22)"): rows T34 and T35 with the marker list
split.

Why. Lookup L9(a): scripts/cellmarker_35type_rerun.py matches a whole cell of the marker list against a gene symbol
(its lines 66 and 68, and 88 and 89 for the markers of one cell type), so only the cells that hold a single symbol
can match. Ruling 3 of amendment 1 has T34 and T35 run again with the list split.

How. The submitted script is run through a mirrored code path: its own source is executed in this process, from the
clone root (it reads its inputs by relative path), twice.

  run "split off"  ONE line differs from the submitted script: line 30, the folder it writes into. As tracked the
                   script writes over two tracked files in output/validation/cellmarker_35type_rerun/; here it
                   writes into data/revision/rv25/split_off/ (untracked), so that those files stay as they are.
  run "split on"   THREE lines differ: line 30 (folder data/revision/rv25/split_on/), and lines 66 and 88, where
                   each gene_symbol value is split by the rule of lookup L9(a) (brackets removed, split on commas,
                   blanks trimmed) before it is matched. Line 66 feeds the two overall tests (T34, T35); line 88
                   is the same join for the markers of one cell type.

Nothing else is changed: the identity set, the backgrounds and the hypergeometric test are the script's own. The
script draws nothing at random.

Gate (amendment 1). With the split switched off the run returns the stored fold and p of both rows exactly (the
tracked result file output/validation/cellmarker_35type_rerun/cellmarker_35type_results.json). If it does not, RV25
stops and the second run is not made.

The per-cell-type part of the script runs because the script is one piece of top-level code. The paper does not
report it and this file does not either: it is left out of the output (the brief: "run it or not as the code path
requires, and do not report it"). For the gate the whole result of the split-off run, that part included, is
compared with the tracked file, and only whether they are equal is stored.

Run from the clone root:
    .venv/bin/python -I -B analysis/redteam/revision/rv25_marker_split_t34_t35.py
Output: rv25_marker_split_t34_t35.json beside this script.
"""
import sys

sys.dont_write_bytecode = True

import contextlib
import datetime
import difflib
import hashlib
import io
import json
import os
import platform
import time
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SCRIPT = REPO / "scripts/cellmarker_35type_rerun.py"
STORED_DIR = REPO / "output/validation/cellmarker_35type_rerun"
STORED = STORED_DIR / "cellmarker_35type_results.json"
STORED_TOP500 = STORED_DIR / "identity_genes_35type_top500.csv"
MARKERS = REPO / "data/validation/cellmarker/cellmarker_human_filtered.csv"
WORK = REPO / "data/revision/rv25"
OUT = HERE / "rv25_marker_split_t34_t35.json"

OLD_DIR = 'OUTPUT_DIR = Path("output/validation/cellmarker_35type_rerun")'                    # line 30
NEW_DIR = 'OUTPUT_DIR = Path("data/revision/rv25/{run}")'
OLD_66 = 'cellmarker_all_genes = set(cellmarker["gene_symbol"].dropna().unique())'           # line 66
NEW_66 = ('cellmarker_all_genes = {e.strip() for v in cellmarker["gene_symbol"].dropna().unique() '
          'for e in v.replace("[", "").replace("]", "").split(",") if e.strip()}')
OLD_88 = '        markers.update(matches["gene_symbol"].dropna().unique())'                   # line 88
NEW_88 = ('        markers.update(e.strip() for v in matches["gene_symbol"].dropna().unique() '
          'for e in v.replace("[", "").replace("]", "").split(",") if e.strip())')
PER_TYPE_KEYS = ("per_cell_type_35type", "per_type_pass")       # left out of what this file stores
CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append({"check": name, "ok": bool(ok), "detail": detail if isinstance(detail, str) else repr(detail)})
    if not ok:
        print(f"CHECK FAILED: {name} | {detail}", file=sys.__stdout__)
    return bool(ok)


def rel(p):
    return str(Path(p).resolve().relative_to(REPO))


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


class Tee(io.TextIOBase):
    def __init__(self):
        self.buf = io.StringIO()

    def write(self, s):
        sys.__stdout__.write(s)
        self.buf.write(s)
        return len(s)

    def flush(self):
        sys.__stdout__.flush()


def write_out(out):
    out["checks"] = CHECKS
    out["checks_failed"] = sum(1 for c in CHECKS if not c["ok"])
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8")
    print(f"wrote {rel(OUT)} | checks {len(CHECKS)}, failed {out['checks_failed']}")


def without_per_type(result):
    """The script's result with the per-cell-type part left out (not reported)."""
    r = {k: v for k, v in result.items() if k not in PER_TYPE_KEYS}
    r["comparison_with_original"] = {k: v for k, v in result["comparison_with_original"].items() if "per_type" not in k}
    return r


def report_without_per_type(text):
    """The printed report with the lines of the per-cell-type part taken out."""
    kept, skip, dropped = [], None, 0
    for line in text.split("\n"):
        if line.startswith("CellMarker markers per validated type:"):
            skip = "markers"
        elif line.startswith("--- 3b."):
            skip = "3b"
        elif skip == "markers" and not line.startswith("  "):
            skip = None
        elif skip == "3b" and line.startswith("--- 3c."):
            skip = None
        if skip or line.startswith("Per-type pass rate"):
            dropped += 1
            continue
        kept.append(line)
    return kept, dropped


def source_for(split, run):
    src = SCRIPT.read_text(encoding="utf-8")
    lines = src.split("\n")
    for old, n in ((OLD_DIR, 30), (OLD_66, 66), (OLD_88, 88)):
        check(f"line {n} of the submitted script is the line this file changes, and it occurs once",
              src.count(old) == 1 and lines[n - 1] == old, lines[n - 1])
    new_dir = NEW_DIR.format(run=run)
    out = src.replace(OLD_DIR, new_dir)
    want = ["-" + OLD_DIR, "+" + new_dir]
    changed = [{"line": 30, "submitted": OLD_DIR, "as_run": new_dir,
                "why": "the folder the script writes into: an untracked folder, so that the two tracked result files stay as they are"}]
    if split:
        out = out.replace(OLD_66, NEW_66).replace(OLD_88, NEW_88)
        want += ["-" + OLD_66, "+" + NEW_66, "-" + OLD_88, "+" + NEW_88]
        changed += [{"line": 66, "submitted": OLD_66, "as_run": NEW_66,
                     "why": "the marker list of the two overall tests (T34, T35), split by the rule of lookup L9(a)"},
                    {"line": 88, "submitted": OLD_88.strip(), "as_run": NEW_88.strip(),
                     "why": "the same join for the markers of one cell type (the per-type part, not reported)"}]
    diff = [l for l in difflib.unified_diff(src.splitlines(), out.splitlines(), lineterm="", n=0)
            if not l.startswith(("---", "+++", "@@"))]
    check(f"split {'on' if split else 'off'}: the source that is run differs from the submitted script in "
          f"{'three lines' if split else 'one line'} only", diff == want, diff)
    return out, changed


def run_script(split):
    run = "split_on" if split else "split_off"
    label = run.replace("_", " ")
    src_run, changed = source_for(split, run)
    g = {"__name__": "cellmarker_35type_rerun_rv25_" + run, "__file__": str(SCRIPT)}
    tee = Tee()
    failed = None
    cwd = os.getcwd()
    t0 = time.time()
    with warnings.catch_warnings(record=True) as wlist:
        warnings.simplefilter("always")
        try:
            os.chdir(REPO)                       # the script reads its inputs by relative path
            with contextlib.redirect_stdout(tee):
                exec(compile(src_run, str(SCRIPT), "exec"), g)
        except SystemExit as e:
            failed = f"SystemExit: {e}"
        finally:
            os.chdir(cwd)
    wcount = {}
    for w in wlist:
        k = f"{w.category.__name__}: {str(w.message)[:90]}"
        wcount[k] = wcount.get(k, 0) + 1
    kept, dropped = report_without_per_type(tee.buf.getvalue())
    rec = {"lines_that_differ_from_the_submitted_script": changed, "seconds": round(time.time() - t0, 1),
           "stopped_itself": failed, "warnings": wcount,
           "printed_report_without_the_per_type_lines": kept, "per_type_lines_left_out": dropped}
    check(f"{label}: the submitted script ran to its end", failed is None, failed or "")
    if failed is not None:
        return None, rec, None
    wdir = WORK / run
    written = json.loads((wdir / "cellmarker_35type_results.json").read_text(encoding="utf-8"))
    rec["written_by_the_script"] = {
        "folder": rel(wdir), "tracked": False,
        "cellmarker_35type_results.json": sha256(wdir / "cellmarker_35type_results.json"),
        "identity_genes_35type_top500.csv": sha256(wdir / "identity_genes_35type_top500.csv")}
    rec["result_without_the_per_type_part"] = without_per_type(written)
    return g, rec, written


def rows(g, written):
    """T34 and T35 as the run computed them: unrounded from the run's own variables, and as the script stores them."""
    top, bg, uni = g["top500_symbols"], g["cellmarker_in_bg"], g["universe"]
    t34 = {"row": "T34", "test": "the 500-gene identity set against all marker genes, 16,959-gene background (step 3a)",
           "marker_genes_in_the_background": len(bg), "background_genes": int(g["n_genes"]),
           "identity_set_symbols_tested": len(top), "overlap": int(g["k_global"]),
           "expected_overlap": float(g["exp_global"]), "fold": float(g["enr_global"]), "p": float(g["p_global"]),
           "as_the_script_stores_them": {"fold": written["global_enrichment"]["enrichment"],
                                         "p": written["global_enrichment"]["p_value"],
                                         "overlap": written["global_enrichment"]["observed"],
                                         "expected_overlap": written["global_enrichment"]["expected"],
                                         "marker_genes_in_the_background": written["human_primary_35type"]["n_cellmarker_genes"]},
           "source_fields": "global_enrichment.enrichment; global_enrichment.p_value (aliases of human_primary_35type)"}
    in_uni = g["cellmarker_in_universe"]
    t35 = {"row": "T35", "test": "the same against the expression-matched background (step 3c)",
           "marker_genes_in_the_background": len(in_uni), "background_genes": int(g["universe_size"]),
           "identity_set_symbols_tested": len(top & uni), "overlap": int(g["k_matched"]),
           "expected_overlap": float(g["exp_matched"]), "fold": float(g["enr_matched"]), "p": float(g["p_matched"]),
           "as_the_script_stores_them": {"fold": written["expression_matched"]["enrichment"],
                                         "p": written["expression_matched"]["p_value"],
                                         "overlap": written["expression_matched"]["observed"],
                                         "expected_overlap": written["human_expression_matched_35type"]["expected_overlap"],
                                         "marker_genes_in_the_background": written["human_expression_matched_35type"]["n_cellmarker_in_universe"],
                                         "background_genes": written["human_expression_matched_35type"]["universe_size"]},
           "source_fields": "expression_matched.enrichment; expression_matched.p_value (aliases of human_expression_matched_35type)"}
    for t in (t34, t35):
        s = t["as_the_script_stores_them"]
        check(f"{t['row']}: the stored fold is the run's fold at three decimals, and the stored p, overlap and marker "
              f"count are the run's", s["fold"] == round(t["fold"], 3) and s["p"] == t["p"] and s["overlap"] == t["overlap"]
              and s["marker_genes_in_the_background"] == t["marker_genes_in_the_background"])
        check(f"{t['row']}: fold = overlap / expected, expected = tested x markers / background",
              abs(t["expected_overlap"] - t["identity_set_symbols_tested"] * t["marker_genes_in_the_background"] / t["background_genes"]) < 1e-12
              and abs(t["fold"] - t["overlap"] / t["expected_overlap"]) < 1e-12)
    return {"T34": t34, "T35": t35,
            "distinct_entries_of_the_gene_symbol_column_as_matched": len(g["cellmarker_all_genes"])}


def main():
    t_start = time.time()
    import numpy
    import pandas
    import scipy

    stored = json.loads(STORED.read_text(encoding="utf-8"))
    sha_stored = {rel(STORED): sha256(STORED), rel(STORED_TOP500): sha256(STORED_TOP500)}
    out = {
        "what": "RV25: rows T34 and T35 (the 500-gene identity set against the marker list) with the marker list split, "
                "from two runs of the submitted script through a mirrored code path",
        "script": rel(__file__),
        "plan": "analysis/redteam/revision/PLAN.md, 'Brief 9, amendment 1 (2026-11-22)' (commit f465b79)",
        "date": datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z"),
        "environment": {"python": platform.python_version(), "numpy": numpy.__version__, "pandas": pandas.__version__,
                        "scipy": scipy.__version__, "platform": platform.platform()},
        "code_path": {
            "how": "mirrored: the source of the submitted script is executed in this process from the clone root; it is "
                   "top-level code that writes over two tracked files, so it is not run as it stands",
            "submitted_script": rel(SCRIPT), "submitted_script_sha256": sha256(SCRIPT),
            "split_rule": "lookup L9(a), section 4: brackets removed, the value split on commas, blanks trimmed",
            "random_draws": "none: the script has no random step"},
        "stored_result_file": {"file": rel(STORED), "sha256_before": sha_stored},
        "per_type_part": "runs with the rest of the script; not reported in the paper and left out of this file",
    }

    # ---- 1. the gate: split off ------------------------------------------------------------------------------
    g_off, rec_off, w_off = run_script(split=False)
    out["run_split_off"] = rec_off
    if g_off is not None:
        gate = {
            "rule": "amendment 1: with the split switched off the run returns the stored fold and p of both rows exactly",
            "T34_fold": {"this_run": w_off["global_enrichment"]["enrichment"], "stored": stored["global_enrichment"]["enrichment"]},
            "T34_p": {"this_run": w_off["global_enrichment"]["p_value"], "stored": stored["global_enrichment"]["p_value"]},
            "T35_fold": {"this_run": w_off["expression_matched"]["enrichment"], "stored": stored["expression_matched"]["enrichment"]},
            "T35_p": {"this_run": w_off["expression_matched"]["p_value"], "stored": stored["expression_matched"]["p_value"]},
        }
        for k in ("T34_fold", "T34_p", "T35_fold", "T35_p"):
            gate[k]["equal"] = gate[k]["this_run"] == gate[k]["stored"]
        gate["passed"] = all(gate[k]["equal"] for k in ("T34_fold", "T34_p", "T35_fold", "T35_p"))
        gate["the_whole_result_of_the_run_equals_the_tracked_result_file"] = w_off == stored
        gate["the_two_files_written_have_the_sha256_of_the_tracked_files"] = (
            rec_off["written_by_the_script"]["cellmarker_35type_results.json"] == sha_stored[rel(STORED)]
            and rec_off["written_by_the_script"]["identity_genes_35type_top500.csv"] == sha_stored[rel(STORED_TOP500)])
    else:
        gate = {"passed": False, "why": "the run with the split off did not end"}
    out["gate"] = gate
    check("gate of amendment 1: with the split off, the stored fold and p of T34 and of T35 are returned exactly",
          gate["passed"], json.dumps({k: v for k, v in gate.items() if isinstance(v, dict)}))
    if not gate["passed"]:
        out["stopped"] = "stop point 2: the gate of RV25 failed. The run with the split on was not made."
        write_out(out)
        return 2
    check("with the split off, the whole result of the run equals the tracked result file, and both files written "
          "have the sha256 of the tracked files", gate["the_whole_result_of_the_run_equals_the_tracked_result_file"]
          and gate["the_two_files_written_have_the_sha256_of_the_tracked_files"])

    # ---- 2. the corrected run: split on ----------------------------------------------------------------------
    g_on, rec_on, w_on = run_script(split=True)
    out["run_split_on"] = rec_on
    sha_after = {rel(STORED): sha256(STORED), rel(STORED_TOP500): sha256(STORED_TOP500)}
    out["stored_result_file"]["sha256_after"] = sha_after
    check("the two tracked result files are byte for byte as before the runs", sha_after == sha_stored)
    if g_on is None:
        out["stopped"] = "the run with the split on did not end: " + str(rec_on["stopped_itself"])
        write_out(out)
        return 1

    before, after = rows(g_off, w_off), rows(g_on, w_on)
    check("the identity set and the backgrounds are the same in both runs (the split changes the marker list only)",
          g_off["top500_symbols"] == g_on["top500_symbols"] and g_off["universe"] == g_on["universe"]
          and g_off["n_genes"] == g_on["n_genes"]
          and rec_off["written_by_the_script"]["identity_genes_35type_top500.csv"] == rec_on["written_by_the_script"]["identity_genes_35type_top500.csv"])
    check("the split loses no marker gene of the exact match", g_off["cellmarker_in_bg"] <= g_on["cellmarker_in_bg"],
          sorted(g_off["cellmarker_in_bg"] - g_on["cellmarker_in_bg"]))
    added_bg = sorted(g_on["cellmarker_in_bg"] - g_off["cellmarker_in_bg"])
    out["before_and_after_the_split"] = {
        "distinct_entries_of_the_gene_symbol_column_as_matched": {
            "split_off": before["distinct_entries_of_the_gene_symbol_column_as_matched"],
            "split_on": after["distinct_entries_of_the_gene_symbol_column_as_matched"]},
        "T34": {"split_off": before["T34"], "split_on": after["T34"]},
        "T35": {"split_off": before["T35"], "split_on": after["T35"]},
    }
    out["marker_genes_added_by_the_split"] = {
        "in_the_16,959_gene_background": {"split_off": len(g_off["cellmarker_in_bg"]), "split_on": len(g_on["cellmarker_in_bg"]),
                                          "added": len(added_bg)},
        "in_the_expression_matched_background": {"split_off": len(g_off["cellmarker_in_universe"]),
                                                 "split_on": len(g_on["cellmarker_in_universe"]),
                                                 "added": len(g_on["cellmarker_in_universe"] - g_off["cellmarker_in_universe"])},
        "of_the_overlap_of_T34": {"split_off": int(g_off["k_global"]), "split_on": int(g_on["k_global"]),
                                  "added": sorted((g_on["top500_symbols"] & g_on["cellmarker_in_bg"])
                                                  - (g_off["top500_symbols"] & g_off["cellmarker_in_bg"]))},
        "added_to_the_16,959_gene_background": added_bg,
    }
    out["rule"] = ("amendment 1: the two rows take the fold and p of this run (split on), and their notes keep the "
                   "submitted ones; no sentence of the paper depends on either; a change of status after correction is "
                   "reported")
    K = 175
    out["status_at_the_family_of_175"] = {
        t: {"split_off": {"raw_p": before[t]["p"], "corrected_p": min(1.0, K * before[t]["p"]),
                          "below_0.05_after_correction": K * before[t]["p"] < 0.05},
            "split_on": {"raw_p": after[t]["p"], "corrected_p": min(1.0, K * after[t]["p"]),
                         "below_0.05_after_correction": K * after[t]["p"] < 0.05}}
        for t in ("T34", "T35")}
    out["status_after_correction_changes"] = [
        t for t, v in out["status_at_the_family_of_175"].items()
        if v["split_off"]["below_0.05_after_correction"] != v["split_on"]["below_0.05_after_correction"]]
    out["inputs_read_sha256"] = {rel(p): sha256(p) for p in (
        REPO / "output/phase2/scaled_35types/centroids_human_35.csv", REPO / "data/phase1/orthologs_human_mouse.csv",
        MARKERS, REPO / "output/phase2/centroids_human.csv")}
    out["total_seconds"] = round(time.time() - t_start, 1)
    write_out(out)

    print(f"gate passed: {gate['passed']}")
    for label, b in (("split off", before), ("split on", after)):
        for t in ("T34", "T35"):
            r = b[t]
            print(f"{label} {t}: {r['marker_genes_in_the_background']} marker genes in a background of {r['background_genes']:,}; "
                  f"overlap {r['overlap']} of {r['identity_set_symbols_tested']}; expected {r['expected_overlap']:.3f}; "
                  f"fold {r['fold']:.4f} (stored {r['as_the_script_stores_them']['fold']}); p {r['p']:.6g}")
    print("status after correction changes for:", out["status_after_correction_changes"] or "neither row")
    return 1 if out["checks_failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
