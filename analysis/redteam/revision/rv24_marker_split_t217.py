#!/usr/bin/env python3
"""RV24 (brief 9, second pass; PLAN.md, "Brief 9, amendment 1 (2026-11-22)"): row T217 with the marker list split.

Why. Lookup L9(a) found that the submitted script matches a whole cell of the marker list
(data/validation/cellmarker/cellmarker_human_filtered.csv, column gene_symbol) against a gene symbol. 790 of the
1,101 distinct cell values are lists of symbols, so 256 genes of the gene space entered where 612 are named. Ruling 3
of amendment 1 calls this a defect of the join and has T217 run again with the list split.

How. The submitted script analysis/conserved_contribution/block2_w3_tfcensus.py is run through the mirrored code path
of RV22 (rv22_tf_census_nulls.py): its own source is executed in this process with the path of the census file
changed (the one line RV22 changes). It is run twice:

  run "split off"  the source as RV22 ran it: ONE line differs from the submitted script (line 39, LAMBERT);
  run "split on"   TWO lines differ: line 39 as above, and line 121, where each gene_symbol value is split by the
                   rule of lookup L9(a) (brackets removed, split on commas, blanks trimmed) before it is matched.

Line 121 of the submitted script:   cm_syms = set(cm["gene_symbol"].dropna().astype(str))
Line 121 as run with the split on:  see NEW_SPLIT below (the expression of lookup L9(a), section 4).

Everything else is the script's own in both runs: 50,000 draws, its seeds, its sampler and its null sets. By ruling 3
of brief 9 no null is drawn for each set: the null sets are those the script draws for the 73 master regulators.

Gate (amendment 1). With the split switched off the run returns RV22's stored values for T217 exactly: 232 genes, the
observed median, the null median and the count. If it does not, RV24 stops and the second run is not made.

Beyond the two runs this file computes only:
  (a) a replay of the two null distributions of the marker comparison through the script's own sampler and seeds
      (20240801 expression-matched, 20240802 joint), which returns the 50,000 null medians themselves, so that their
      2.5th and 97.5th percentiles can be stored. The replay must return the script's null median, null mean, null
      sd and count exactly;
  (b) the reading rule of amendment 1 for the sentence on the markers;
  (c) the list of the genes that the split adds, and checksums of what was read and written.

The submitted script writes block2_w3_results.json beside itself (ground rule 4). What each run wrote is copied into
the output of this file. After the second run the file beside the script is put back as it was before this script
started (the file RV22 left, which s13_inventory_closed.py checks by its sha256); it stays untracked.

Run from the clone root:
    .venv/bin/python -I -B analysis/redteam/revision/rv24_marker_split_t217.py
Output: rv24_marker_split_t217.json beside this script.
"""
import sys

sys.dont_write_bytecode = True

import contextlib
import datetime
import difflib
import hashlib
import io
import json
import platform
import time
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CC = REPO / "analysis/conserved_contribution"
BLOCK2 = CC / "block2_w3_tfcensus.py"
HIGHN = CC / "highN_tf_pvalues.py"
CENSUS = REPO / "data/redteam_gate3/step0/tf/DatabaseExtract_v_1.01.csv"
MARKERS = REPO / "data/validation/cellmarker/cellmarker_human_filtered.csv"
WRITTEN = CC / "block2_w3_results.json"
RV22 = HERE / "rv22_tf_census_nulls.json"
OUT = HERE / "rv24_marker_split_t217.json"
TEXTS = {"manuscript": REPO / "docs/submission/plosone/manuscript_combined.txt",
         "S1 Text": REPO / "docs/submission/plosone/S1_Text.txt"}

# the one line RV22 changes (line 39 of the submitted script)
OLD_LINE = 'LAMBERT = W3 / "DatabaseExtract_v_1.01.csv"'
NEW_LINE = 'LAMBERT = REPO / "data/redteam_gate3/step0/tf/DatabaseExtract_v_1.01.csv"'
# the one further line of this pass (line 121 of the submitted script)
OLD_SPLIT = 'cm_syms = set(cm["gene_symbol"].dropna().astype(str))'
NEW_SPLIT = ('cm_syms = {e.strip() for v in cm["gene_symbol"].dropna().astype(str) '
             'for e in v.replace("[", "").replace("]", "").split(",") if e.strip()}')

SET_NAME = "marker-matched non-TF background"      # the script's name for the set of T217
SEEDS = {"expr": 20240801, "joint": 20240802}      # the script's own: seed and seed + 1 of its third gene set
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
    """Writes the submitted script's printed report to the terminal and keeps it."""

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


def source_for(split):
    """The source that is run, and the lines in which it differs from the submitted script."""
    src = BLOCK2.read_text(encoding="utf-8")
    lines = src.split("\n")
    check("the line that names the census file occurs once in the submitted script, on line 39",
          src.count(OLD_LINE) == 1 and lines[38] == OLD_LINE, lines[38])
    check("the line that reads the gene_symbol column occurs once in the submitted script, on line 121",
          src.count(OLD_SPLIT) == 1 and lines[120] == OLD_SPLIT, lines[120])
    run = src.replace(OLD_LINE, NEW_LINE)
    want = ["-" + OLD_LINE, "+" + NEW_LINE]
    if split:
        run = run.replace(OLD_SPLIT, NEW_SPLIT)
        want += ["-" + OLD_SPLIT, "+" + NEW_SPLIT]
    diff = [l for l in difflib.unified_diff(src.splitlines(), run.splitlines(), lineterm="", n=0)
            if not l.startswith(("---", "+++", "@@"))]
    check(f"split {'on' if split else 'off'}: the source that is run differs from the submitted script in "
          f"{'two lines' if split else 'one line'} only", diff == want, diff)
    changed = [{"line": 39, "submitted": OLD_LINE, "as_run": NEW_LINE,
                "why": "the path of the census file, read where it is (the change RV22 makes)"}]
    if split:
        changed.append({"line": 121, "submitted": OLD_SPLIT, "as_run": NEW_SPLIT,
                        "why": "each gene_symbol value is split by the rule of lookup L9(a) before it is matched"})
    return run, changed


def run_script(split):
    """One run of the submitted source. Returns the namespace of the run and a record of it."""
    label = "split on" if split else "split off"
    src_run, changed = source_for(split)
    g2 = {"__name__": "block2_w3_tfcensus_rv24_" + ("on" if split else "off"), "__file__": str(BLOCK2)}
    argv0 = list(sys.argv)
    tee = Tee()
    aborted = None
    t0 = time.time()
    with warnings.catch_warnings(record=True) as wlist:
        warnings.simplefilter("always")
        try:
            with contextlib.redirect_stdout(tee):
                exec(compile(src_run, str(BLOCK2), "exec"), g2)
        except SystemExit as e:
            aborted = str(e)
        finally:
            sys.argv = argv0
    wcount = {}
    for w in wlist:
        k = f"{w.category.__name__}: {str(w.message)[:90]}"
        wcount[k] = wcount.get(k, 0) + 1
    rec = {"lines_that_differ_from_the_submitted_script": changed, "seconds": round(time.time() - t0, 1),
           "aborted": aborted, "warnings": wcount, "printed_report": tee.buf.getvalue().split("\n")}
    check(f"{label}: the submitted script ran to its end", aborted is None, aborted or "")
    if aborted is not None:
        return None, rec
    written = json.loads(WRITTEN.read_text(encoding="utf-8"))
    check(f"{label}: the file the script wrote beside itself holds the results of this run",
          written == json.loads(json.dumps(g2["R"], default=float)))
    rec["written_by_the_submitted_script"] = {"file": rel(WRITTEN), "sha256": sha256(WRITTEN),
                                              "bytes": WRITTEN.stat().st_size}
    rec["block2_w3_results"] = written
    return g2, rec


def replay(g2, which):
    """high_n's loop for one null of the marker comparison, keeping the 50,000 null medians. The draws are matched to
    the 73 master regulators, as in the script (its sampler is called with its tf_pos, which the script never
    rebinds); the generator and the chunks are the script's."""
    np = g2["np"]
    G, inner, C_rank = g2["G"], g2["ns"], g2["C_rank"]
    bins = g2["ebins"] if which == "expr" else g2["jbins"]
    tf_master, N, CHUNK = inner["tf_pos"], g2["N_DRAWS"], inner["CHUNK"]
    rng = np.random.default_rng(SEEDS[which])
    meds, sizes, done = [], set(), 0
    while done < N:
        k = min(CHUNK, N - done)
        draws = G.matched_draws(tf_master, bins, k, rng)
        meds.append(np.fromiter((np.median(C_rank[d]) for d in draws), float, k))
        sizes |= {len(d) for d in draws}
        done += k
    return np.concatenate(meds), sorted(sizes)


def describe(g2, rec, nulls):
    """Everything amendment 1 lists for one run, read from the run's own namespace and result."""
    np = g2["np"]
    R, valid = g2["R"], g2["valid"]
    arm = R["results"][SET_NAME]
    census = set(g2["census_pos"].tolist())
    all_pos, nontf = set(g2["cm_all_pos"]), g2["cm_nontf_pos"]
    symbols = valid["symbol"].values
    check("the set of the comparison is the marker genes with a defined C less the census genes",
          sorted(all_pos - census) == nontf.tolist() and arm["n_genes"] == len(nontf) == R["sets"]["marker_nontf"]
          and R["sets"]["cellmarker_in_space"] == len(all_pos))
    obs = arm["obs_median"]
    check("the observed median is the median conservation percentile of the set",
          obs == float(np.median(g2["C_rank"][nontf])))
    d = {
        "distinct_entries_of_the_gene_symbol_column_as_matched": len(g2["cm_syms"]),
        "marker_genes_with_a_defined_C": len(all_pos),
        "of_which_census_genes": len(all_pos & census),
        "set_size_once_the_census_genes_are_removed": int(len(nontf)),
        "median_conservation_percentile_of_the_set": obs,
        "gene_space_with_a_defined_C": int(R["n_valid"]),
        "census_genes_in_the_gene_space": int(R["sets"]["tf_census"]),
    }
    for which, name in (("joint", "joint_null"), ("expr", "expression_matched_null")):
        a = arm[which]
        meds, sizes = nulls[which]
        ge = int(np.count_nonzero(meds >= obs))
        lo, hi = (float(x) for x in np.percentile(meds, [2.5, 97.5]))
        check(f"{which}: the replay returns the script's count, null median, null mean and null sd exactly",
              ge == a["exceedances"] and float(np.median(meds)) == a["null_median"]
              and float(meds.mean()) == a["null_mean"] and float(meds.std()) == a["null_sd"],
              f"count {ge} / {a['exceedances']}; median {float(np.median(meds))!r} / {a['null_median']!r}")
        check(f"{which}: 50,000 null medians, every null draw holds 73 genes",
              len(meds) == a["n_draws"] == 50000 and sizes == [73], f"{len(meds)}, {sizes}")
        check(f"{which}: the script's p is (count + 1) / (draws + 1)",
              a["p_empirical"] == (a["exceedances"] + 1) / (a["n_draws"] + 1))
        d[name] = {
            "null": ("joint expression-and-specificity-matched (10 x 10 bins of mean expression and Tau)" if which == "joint"
                     else "expression-matched (20 equal-frequency bins of mean expression)"),
            "seed": SEEDS[which], "n_draws": a["n_draws"],
            "null_draws_are_matched_to": "the 73 master regulators (73 genes in each draw); ruling 3 of brief 9",
            "median_of_the_null_medians": a["null_median"],
            "percentile_2.5_of_the_null_medians": lo, "percentile_97.5_of_the_null_medians": hi,
            "percentiles_how": "numpy.percentile of the 50,000 null medians of the replay (linear interpolation)",
            "null_mean": a["null_mean"], "null_sd": a["null_sd"],
            "count_of_null_medians_at_or_above_the_observed": a["exceedances"],
            "count_of_null_medians_below_the_observed": int(np.count_nonzero(meds < obs)),
            "p": a["p_empirical"], "p_as_a_fraction": f"{a['exceedances'] + 1}/{a['n_draws'] + 1}",
            "p_definition": "(number of null medians at or above the observed median + 1) / (draws + 1): one-sided for "
                            "enrichment, the p the submitted script computes (p_empirical)",
            "observed_minus_the_median_of_the_null_medians": obs - a["null_median"],
            "other_p_the_script_stores": {"p_normal_approx": a["p_normal_approx"], "z": a["z"]},
        }
    rec["values"] = d
    return {int(p): str(symbols[p]) for p in all_pos}, {int(p) for p in nontf.tolist()}


def reading_rule(v):
    j = v["joint_null"]
    obs, lo, hi = v["median_conservation_percentile_of_the_set"], j["percentile_2.5_of_the_null_medians"], j["percentile_97.5_of_the_null_medians"]
    if lo <= obs <= hi:
        where, outcome = "between the two percentiles", "'sit at the jointly matched background' stays"
    elif obs < lo:
        where, outcome = "below the 2.5th percentile", "the text says 'lie below'"
    else:
        where, outcome = "above the 97.5th percentile", ("the text says 'lie above', and the sentence of S1 Text line 80 on "
                                                         "annotation markers is reworded to say by how much")
    return {"rule": "amendment 1, reading rule of RV24: the text gives the two medians; 'sit at the jointly matched "
                    "background' stays if the set's median lies between the 2.5th and 97.5th percentiles of the "
                    "joint-null medians; below that range the text says 'lie below'; above it 'lie above', and the "
                    "sentence of S1 Text line 80 on annotation markers is reworded to say by how much",
            "the_two_medians": {"the_set": obs, "the_joint_null": j["median_of_the_null_medians"]},
            "percentile_2.5": lo, "percentile_97.5": hi, "the_set's_median_lies": where, "outcome": outcome,
            "by_how_much": {"set_median_minus_joint_null_median": j["observed_minus_the_median_of_the_null_medians"]}}


def main():
    t_start = time.time()
    import numpy
    import pandas
    import scipy

    rv22 = json.loads(RV22.read_text(encoding="utf-8"))
    before = WRITTEN.read_bytes() if WRITTEN.exists() else None
    sha_before = hashlib.sha256(before).hexdigest() if before is not None else None
    out = {
        "what": "RV24: row T217 (the non-transcription-factor markers against the joint null) with the marker list "
                "split, from two runs of the submitted script through the mirrored code path of RV22",
        "script": rel(__file__),
        "plan": "analysis/redteam/revision/PLAN.md, 'Brief 9, amendment 1 (2026-11-22)' (commit f465b79)",
        "date": datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z"),
        "environment": {"python": platform.python_version(), "numpy": numpy.__version__, "pandas": pandas.__version__,
                        "scipy": scipy.__version__, "platform": platform.platform()},
        "code_path": {
            "how": "mirrored, as in RV22: the source of the submitted script is executed in this process, not imported",
            "submitted_script": rel(BLOCK2), "submitted_script_sha256": sha256(BLOCK2),
            "sha256_recorded_by_RV22": rv22["code_path"]["submitted_script_sha256"],
            "reused_by_the_submitted_script": {rel(HIGHN): sha256(HIGHN), rel(CC / "gate_lib.py"): sha256(CC / "gate_lib.py")},
            "split_rule": "lookup L9(a), section 4: brackets removed, the value split on commas, blanks trimmed",
            "draws": 50000, "seeds": "the script's own: 20240801 (expression-matched) and 20240802 (joint) for this set",
        },
        "file_beside_the_script_before_this_run": {"file": rel(WRITTEN), "present": before is not None, "sha256": sha_before,
                                                   "sha256_recorded_by_RV22": rv22["written_by_the_submitted_script"]["sha256"]},
    }
    check("the submitted script is the file RV22 ran (same sha256)",
          out["code_path"]["submitted_script_sha256"] == rv22["code_path"]["submitted_script_sha256"])
    check("the two scripts it reuses are the files RV22 recorded",
          out["code_path"]["reused_by_the_submitted_script"] == rv22["code_path"]["reused_by_the_submitted_script"])
    check("the census file read has the sha256 RV22 recorded", sha256(CENSUS) == rv22["census_file"]["sha256"])
    check("the file beside the script is the one RV22 left", sha_before == rv22["written_by_the_submitted_script"]["sha256"])

    # ---- 1. the gate: split off ------------------------------------------------------------------------------
    g_off, rec_off = run_script(split=False)
    out["run_split_off"] = rec_off
    s217 = rv22["comparisons"]["T217"]
    if g_off is not None:
        arm = g_off["R"]["results"][SET_NAME]
        gate = {
            "rule": "amendment 1: with the split switched off the run returns RV22's stored values for T217 exactly: "
                    "232 genes, the observed median, the null median and the count",
            "genes": {"this_run": arm["n_genes"], "RV22": s217["set_size"], "equal": arm["n_genes"] == s217["set_size"] == 232},
            "observed_median": {"this_run": arm["obs_median"], "RV22": s217["observed_median_percentile"],
                                "equal": arm["obs_median"] == s217["observed_median_percentile"]},
            "null_median": {"this_run": arm["joint"]["null_median"], "RV22": s217["null_median"],
                            "equal": arm["joint"]["null_median"] == s217["null_median"]},
            "count": {"this_run": arm["joint"]["exceedances"], "RV22": s217["count_of_null_medians_at_or_above_the_observed"],
                      "equal": arm["joint"]["exceedances"] == s217["count_of_null_medians_at_or_above_the_observed"]},
            "p": {"this_run": arm["joint"]["p_empirical"], "RV22": s217["p"], "equal": arm["joint"]["p_empirical"] == s217["p"]},
            "the_whole_result_of_the_run_equals_the_one_RV22_stored": rec_off["block2_w3_results"] == rv22["block2_w3_results"],
            "the_file_written_has_the_sha256_RV22_recorded":
                rec_off["written_by_the_submitted_script"]["sha256"] == rv22["written_by_the_submitted_script"]["sha256"],
        }
        gate["passed"] = bool(gate["genes"]["equal"] and gate["observed_median"]["equal"] and gate["null_median"]["equal"]
                              and gate["count"]["equal"])
    else:
        gate = {"passed": False, "why": "the run with the split off did not end"}
    out["gate"] = gate
    check("gate of amendment 1: with the split off, RV22's 232 genes, observed median, null median and count are "
          "returned exactly", gate["passed"], json.dumps({k: v for k, v in gate.items() if isinstance(v, dict)}))
    if not gate["passed"]:
        out["stopped"] = "stop point 2: the gate of RV24 failed. The run with the split on was not made."
        if before is not None:
            WRITTEN.write_bytes(before)
        write_out(out)
        return 2
    check("with the split off, the whole result of the run equals the one RV22 stored, and the file written has the "
          "sha256 RV22 recorded", gate["the_whole_result_of_the_run_equals_the_one_RV22_stored"]
          and gate["the_file_written_has_the_sha256_RV22_recorded"])

    # ---- 2. the corrected run: split on ----------------------------------------------------------------------
    g_on, rec_on = run_script(split=True)
    out["run_split_on"] = rec_on
    if before is not None:                      # the file beside the script, as it was before this script started
        WRITTEN.write_bytes(before)
    out["file_beside_the_script_after_this_run"] = {
        "file": rel(WRITTEN), "sha256": sha256(WRITTEN) if WRITTEN.exists() else None, "tracked": False,
        "note": "put back as it was before this script started (the file RV22 left); what each of the two runs wrote "
                "is under run_split_off and run_split_on"}
    check("the file beside the script is byte for byte as before this script started",
          out["file_beside_the_script_after_this_run"]["sha256"] == sha_before)
    if g_on is None:
        out["stopped"] = "the run with the split on did not end: " + str(rec_on["aborted"])
        write_out(out)
        return 1

    # ---- 3. the null medians themselves (replay), and what amendment 1 lists ---------------------------------
    np = g_on["np"]
    t_rep = time.time()
    nulls = {w: replay(g_on, w) for w in ("joint", "expr")}
    nulls_off = {w: replay(g_off, w) for w in ("joint", "expr")}
    out["replay_seconds"] = round(time.time() - t_rep, 1)
    check("the null medians are the same 50,000 values in both runs (the null sets do not depend on the set under test)",
          all(np.array_equal(nulls[w][0], nulls_off[w][0]) for w in nulls))
    sym_off, set_off = describe(g_off, rec_off, nulls_off)
    sym_on, set_on = describe(g_on, rec_on, nulls)
    check("the two runs share the gene space, the census and the master regulators",
          g_off["R"]["n_valid"] == g_on["R"]["n_valid"] and np.array_equal(g_off["census_pos"], g_on["census_pos"])
          and np.array_equal(g_off["ns"]["tf_pos"], g_on["ns"]["tf_pos"]) and np.array_equal(g_off["C_rank"], g_on["C_rank"]))
    for name in ("full TF census (Lambert v_1.01)", "73 master TFs"):
        check(f"the split leaves the script's other gene set untouched: {name}",
              rec_off["block2_w3_results"]["results"][name] == rec_on["block2_w3_results"]["results"][name])
    check("the script's own gate (the master regulators against the deposited file) is the same in both runs",
          rec_off["block2_w3_results"]["gate"] == rec_on["block2_w3_results"]["gate"] and rec_on["block2_w3_results"]["gate"]["passed"])
    v_off, v_on = rec_off["values"], rec_on["values"]

    # ---- 4. the genes the split adds -------------------------------------------------------------------------
    C_rank, census = g_on["C_rank"], set(g_on["census_pos"].tolist())
    added_all = sorted(set(sym_on) - set(sym_off), key=lambda p: sym_on[p])
    lost_all = sorted(set(sym_off) - set(sym_on))
    added_set = sorted(set_on - set_off, key=lambda p: sym_on[p])
    lost_set = sorted(set_off - set_on)
    check("the split loses no gene of the exact match", not lost_all and not lost_set, f"{lost_all} {lost_set}")
    out["genes_added_by_the_split"] = {
        "marker_genes_with_a_defined_C": {"split_off": len(sym_off), "split_on": len(sym_on), "added": len(added_all),
                                          "lost": len(lost_all)},
        "of_which_census_genes": {"split_off": v_off["of_which_census_genes"], "split_on": v_on["of_which_census_genes"],
                                  "added": sum(1 for p in added_all if p in census)},
        "the_set_of_T217": {"split_off": len(set_off), "split_on": len(set_on), "added": len(added_set), "lost": len(lost_set)},
        "median_conservation_percentile": {
            "the_set_before_the_split": v_off["median_conservation_percentile_of_the_set"],
            "the_genes_added_to_the_set": float(np.median(C_rank[added_set])) if added_set else None,
            "the_set_after_the_split": v_on["median_conservation_percentile_of_the_set"]},
        "added_to_the_set_of_T217": [sym_on[p] for p in added_set],
        "added_and_census_genes_so_not_in_the_set": [sym_on[p] for p in added_all if p in census],
        "note": "symbols as the gene table names them; a gene is 'added' when the split matches it and the whole-cell "
                "match does not",
    }

    # ---- 5. side by side, and the reading rule ---------------------------------------------------------------
    def side(path):
        a, b = v_off, v_on
        for k in path:
            a, b = a[k], b[k]
        return {"split_off": a, "split_on": b}
    out["side_by_side"] = {
        "distinct_entries_of_the_gene_symbol_column_as_matched": side(["distinct_entries_of_the_gene_symbol_column_as_matched"]),
        "marker_genes_with_a_defined_C": side(["marker_genes_with_a_defined_C"]),
        "of_which_census_genes": side(["of_which_census_genes"]),
        "set_size_once_the_census_genes_are_removed": side(["set_size_once_the_census_genes_are_removed"]),
        "median_conservation_percentile_of_the_set": side(["median_conservation_percentile_of_the_set"]),
        **{f"{n}: {k}": side([n, k]) for n in ("joint_null", "expression_matched_null")
           for k in ("median_of_the_null_medians", "percentile_2.5_of_the_null_medians", "percentile_97.5_of_the_null_medians",
                     "count_of_null_medians_at_or_above_the_observed", "p", "p_as_a_fraction")},
    }
    lines = {name: p.read_text(encoding="utf-8").split("\n") for name, p in TEXTS.items()}
    where = {name: [i + 1 for i, l in enumerate(ls) if "sit at the jointly matched null" in l] for name, ls in lines.items()}
    as_ruling = {name: [i + 1 for i, l in enumerate(ls) if "sit at the jointly matched background" in l.lower()]
                 for name, ls in lines.items()}
    check("the submitted texts state the comparison in four places (manuscript lines 105 and 190; S1 Text lines 80 and 96)",
          where == {"manuscript": [105, 190], "S1 Text": [80, 96]}, where)
    s80 = "so it is not a general property of annotation markers either"
    check("S1 Text line 80 holds the sentence on annotation markers", s80 in lines["S1 Text"][79])
    out["reading_rule"] = {
        "split_on": reading_rule(v_on),
        "split_off_for_comparison": reading_rule(v_off),
        "the_sentence_in_the_submitted_texts": {
            "wording": "canonical non-transcription-factor markers [of the same types] sit at the jointly matched null",
            "lines": where,
            "lines_with_the_wording_of_the_ruling_('sit at the jointly matched background')": as_ruling,
            "S1_Text_line_80_on_annotation_markers": s80},
    }
    j = v_on["joint_null"]
    out["T217"] = {
        "rule": "amendment 1: T217 takes the values of this run and the script's p, and its note keeps the submitted ones",
        "n": v_on["set_size_once_the_census_genes_are_removed"],
        "value": v_on["median_conservation_percentile_of_the_set"],
        "null_median": j["median_of_the_null_medians"],
        "count": j["count_of_null_medians_at_or_above_the_observed"], "draws": j["n_draws"],
        "raw_p": j["p"], "raw_p_as_a_fraction": j["p_as_a_fraction"],
        "submitted_join": {"n": v_off["set_size_once_the_census_genes_are_removed"],
                           "value": v_off["median_conservation_percentile_of_the_set"],
                           "count": v_off["joint_null"]["count_of_null_medians_at_or_above_the_observed"],
                           "raw_p": v_off["joint_null"]["p"], "raw_p_as_a_fraction": v_off["joint_null"]["p_as_a_fraction"]},
    }
    out["inputs_read_sha256"] = {rel(p): sha256(p) for p in (
        g_on["G"].SCALED35 / "centroids_human_35.csv", g_on["G"].SCALED35 / "centroids_mouse_35.csv", g_on["G"].ORTHOLOGS,
        MARKERS, CC / "highN_tf_pvalues.json", CENSUS, RV22)}
    check("the marker list read is the file of lookup L9(a)", g_on["G"].CELLMARKER_H.resolve() == MARKERS.resolve())
    out["total_seconds"] = round(time.time() - t_start, 1)
    write_out(out)

    print(f"gate passed: {gate['passed']}")
    for label, v in (("split off", v_off), ("split on", v_on)):
        jj, ee = v["joint_null"], v["expression_matched_null"]
        print(f"{label}: {v['marker_genes_with_a_defined_C']} marker genes with a defined C, {v['of_which_census_genes']} census, "
              f"set {v['set_size_once_the_census_genes_are_removed']}, median {v['median_conservation_percentile_of_the_set']:.4f} | "
              f"joint null median {jj['median_of_the_null_medians']:.4f} [{jj['percentile_2.5_of_the_null_medians']:.4f}, "
              f"{jj['percentile_97.5_of_the_null_medians']:.4f}], count {jj['count_of_null_medians_at_or_above_the_observed']}, "
              f"p {jj['p_as_a_fraction']} = {jj['p']:.6f} | expression-matched null median {ee['median_of_the_null_medians']:.4f} "
              f"[{ee['percentile_2.5_of_the_null_medians']:.4f}, {ee['percentile_97.5_of_the_null_medians']:.4f}], count "
              f"{ee['count_of_null_medians_at_or_above_the_observed']}, p {ee['p_as_a_fraction']} = {ee['p']:.3g}")
    print("reading rule, split on:", out["reading_rule"]["split_on"]["the_set's_median_lies"], "->", out["reading_rule"]["split_on"]["outcome"])
    return 1 if out["checks_failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
