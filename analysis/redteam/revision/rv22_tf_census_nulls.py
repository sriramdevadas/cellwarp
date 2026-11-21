#!/usr/bin/env python3
"""RV22 (brief 8, closing pass; PLAN.md, "Brief 8, amendment 4"): the three comparisons of the transcription-factor
census that the submitted texts state in words and that no result file stores (rows T216, T217 and T220).

The submitted script analysis/conserved_contribution/block2_w3_tfcensus.py computes them and writes
block2_w3_results.json beside itself. It looks for a third-party census file in its own folder, where the file is
not. Under ground rule 4 of the closing brief the file is read where it is (data/redteam_gate3/step0/tf/, untracked,
fetched for gate 3) through a mirrored code path: the script's own source is executed with ONE line changed, the path
constant LAMBERT. The number of draws (50,000), the seeds and every other line are the script's own.

Beyond that run this file computes only:
  (a) the gate of amendment 4 (1,217 genes; median percentile 0.53 to two decimals);
  (b) a replay of the three null counts through the script's own sampler and seeds, which shows what the null draws
      are matched to;
  (c) checksums of what was read and written.
It changes no method, seed or number of draws. Run from the clone root:
    .venv/bin/python -I -B analysis/redteam/revision/rv22_tf_census_nulls.py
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
import re
import time
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CC = REPO / "analysis/conserved_contribution"
BLOCK2 = CC / "block2_w3_tfcensus.py"
HIGHN = CC / "highN_tf_pvalues.py"
CENSUS = REPO / "data/redteam_gate3/step0/tf/DatabaseExtract_v_1.01.csv"
RECORD = REPO / "analysis/redteam/gate3/r5c_tf_genes_by_dataset.json"
WRITTEN = CC / "block2_w3_results.json"
OUT = HERE / "rv22_tf_census_nulls.json"
TEXTS = {"manuscript": REPO / "docs/submission/plosone/manuscript_combined.txt",
         "S1 Text": REPO / "docs/submission/plosone/S1_Text.txt"}

OLD_LINE = 'LAMBERT = W3 / "DatabaseExtract_v_1.01.csv"'
NEW_LINE = 'LAMBERT = REPO / "data/redteam_gate3/step0/tf/DatabaseExtract_v_1.01.csv"'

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


def find_key(obj, key, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f"{path}.{k}" if path else str(k)
            if k == key:
                yield p, v
            yield from find_key(v, key, p)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from find_key(v, key, f"{path}[{i}]")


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


def main():
    t_start = time.time()
    import numpy
    import pandas
    import scipy

    out = {
        "what": "RV22: the three comparisons of the transcription-factor census (rows T216, T217, T220), from a run of "
                "the submitted script as tracked, with the census file read where it is",
        "script": rel(__file__),
        "plan": "analysis/redteam/revision/PLAN.md, 'Brief 8, amendment 4 (2026-11-21)' (commit cac0576)",
        "date": datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z"),
        "environment": {"python": platform.python_version(), "numpy": numpy.__version__, "pandas": pandas.__version__,
                        "scipy": scipy.__version__, "platform": platform.platform()},
    }

    # ---- 1. the census file and the record that names it (stop point 3) --------------------------------------
    census_sha = sha256(CENSUS)
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    named = list(find_key(record, CENSUS.name))
    check("the gate 3 record names the census file", len(named) >= 1, [p for p, _ in named])
    same_file = any(v == census_sha for _, v in named)
    check("the census file read has the sha256 that the gate 3 record holds", same_file, census_sha)
    out["census_file"] = {
        "read_from": rel(CENSUS), "bytes": CENSUS.stat().st_size, "sha256": census_sha,
        "tracked": False, "note": "data/ is ignored by git; the file was fetched for gate 3 (prep0_tf_list.py)",
        "where_the_submitted_script_looks_for_it": rel(CC / CENSUS.name),
        "present_where_the_script_looks": (CC / CENSUS.name).exists(),
        "record_that_names_it": rel(RECORD), "record_sha256": sha256(RECORD),
        "record_entries": [{"path_in_record": p, "sha256": v} for p, v in named],
    }
    if not same_file:
        out["stopped"] = "stop point 3: the census file on disk is not the one the gate 3 record names. Nothing was run."
        out["gate"] = {"passed": False}
        write_out(out)
        return

    # ---- 2. the mirrored code path: the submitted source with one line changed --------------------------------
    src = BLOCK2.read_text(encoding="utf-8")
    hsrc = HIGHN.read_text(encoding="utf-8")
    check("the line that names the census file occurs once in the submitted script", src.count(OLD_LINE) == 1)
    src_run = src.replace(OLD_LINE, NEW_LINE)
    diff = [l for l in difflib.unified_diff(src.splitlines(), src_run.splitlines(), lineterm="", n=0)
            if not l.startswith(("---", "+++", "@@"))]
    check("the source that is run differs from the submitted script in that one line only",
          diff == ["-" + OLD_LINE, "+" + NEW_LINE], diff)
    check("the submitted script sets 50,000 draws", src.count("N_DRAWS = 50_000") == 1)
    out["code_path"] = {
        "how": "mirrored: the source of the submitted script is executed in this process with one line changed (the "
               "path of the census file); it is not imported, because it reads the census file from its own folder "
               "at the top level and cannot be pointed at another path",
        "submitted_script": rel(BLOCK2), "submitted_script_sha256": sha256(BLOCK2),
        "line_in_the_submitted_script": OLD_LINE, "line_as_run": NEW_LINE,
        "reused_by_the_submitted_script": {rel(HIGHN): sha256(HIGHN), rel(CC / "gate_lib.py"): sha256(CC / "gate_lib.py")},
        "draws": 50000, "seeds": "the script's own: 20240601/20240602 (master regulators), 20240701/20240702 "
                                 "(census), 20240801/20240802 (non-transcription-factor markers)",
    }
    # what the null draws are matched to, read from the two sources
    draws_line = "draws = G.matched_draws(tf_pos, bins, k, rng)"
    check("high_n draws its null sets with G.matched_draws(tf_pos, bins, k, rng)", hsrc.count(draws_line) == 1)
    check("the census script rebinds ns['obs'] for each gene set and never assigns ns['tf_pos']",
          len(re.findall(r'ns\["obs"\] = o\b', src)) == 1 and not re.search(r'ns\[["\']tf_pos["\']\]\s*=(?!=)', src))

    # ---- 3. the run ------------------------------------------------------------------------------------------
    existed_before = WRITTEN.exists()
    g2 = {"__name__": "block2_w3_tfcensus_rv22", "__file__": str(BLOCK2)}
    argv0 = list(sys.argv)
    tee = Tee()
    aborted = None
    t_run = time.time()
    with warnings.catch_warnings(record=True) as wlist:
        warnings.simplefilter("always")
        try:
            with contextlib.redirect_stdout(tee):
                exec(compile(src_run, str(BLOCK2), "exec"), g2)
        except SystemExit as e:
            aborted = str(e)
        finally:
            sys.argv = argv0
    run_sec = round(time.time() - t_run, 1)
    report = tee.buf.getvalue().split("\n")
    wcount = {}
    for w in wlist:
        k = f"{w.category.__name__}: {str(w.message)[:90]}"
        wcount[k] = wcount.get(k, 0) + 1
    out["run"] = {"seconds": run_sec, "aborted": aborted, "warnings": wcount,
                  "result_file_existed_before_the_run": existed_before,
                  "printed_report": report}
    if aborted is not None:
        check("the submitted script ran to its end", False, aborted)
        out["stopped"] = "the submitted script stopped itself: " + aborted
        out["gate"] = {"passed": False}
        write_out(out)
        return
    check("the submitted script ran to its end", True)

    R = g2["R"]
    np = g2["np"]
    written = json.loads(WRITTEN.read_text(encoding="utf-8"))
    check("the file the script wrote beside itself holds the results of this run",
          written == json.loads(json.dumps(R, default=float)))
    out["written_by_the_submitted_script"] = {
        "file": rel(WRITTEN), "sha256": sha256(WRITTEN), "bytes": WRITTEN.stat().st_size,
        "tracked": False, "note": "left where the script put it, untracked (ground rule 4); its whole content is "
                                  "under 'block2_w3_results' below",
    }
    out["block2_w3_results"] = written

    res = R["results"]
    census = res["full TF census (Lambert v_1.01)"]
    markers = res["marker-matched non-TF background"]
    master = res["73 master TFs"]

    # ---- 4. the gate of amendment 4 --------------------------------------------------------------------------
    printed = {}
    for name, path in TEXTS.items():
        lines = path.read_text(encoding="utf-8").split("\n")
        printed[name] = {"lines_with_1,217": [i + 1 for i, l in enumerate(lines) if "1,217" in l],
                         "lines_with_percentile_0.53": [i + 1 for i, l in enumerate(lines)
                                                        if "percentile 0.53" in l or "percentile of 0.53" in l]}
    check("the texts print 1,217 genes and a median percentile of 0.53 for the census",
          printed["manuscript"]["lines_with_1,217"] and (printed["manuscript"]["lines_with_percentile_0.53"]
                                                         or printed["S1 Text"]["lines_with_percentile_0.53"]), printed)
    gate_n = census["n_genes"] == 1217
    gate_med = f"{census['obs_median']:.2f}" == "0.53"
    out["gate"] = {
        "rule": "the run reproduces the two values the texts print for the census: 1,217 genes in the ortholog space "
                "with a defined C, and a median conservation percentile of 0.53 to two decimals",
        "census_genes_in_the_valid_space": census["n_genes"], "printed": "1,217", "genes_agree": gate_n,
        "census_median_percentile": census["obs_median"], "to_two_decimals": f"{census['obs_median']:.2f}",
        "printed_median": "0.53", "median_agrees": gate_med,
        "valid_space_genes": R["n_valid"], "where_printed": printed,
        "passed": bool(gate_n and gate_med),
        "the_script's_own_gate": {"what": "the master regulators' median and the two null medians against the "
                                          "deposited 1,000,000-draw file, tolerance 0.02",
                                  "passed": R["gate"]["passed"],
                                  "observed_median_73": R["obs_median_73TF"],
                                  "null_median_expression_matched": R["gate"]["expr"]["null_median"],
                                  "deposited": R["gate"]["deposited_expr_median"],
                                  "null_median_joint": R["gate"]["joint"]["null_median"],
                                  "deposited_joint": R["gate"]["deposited_joint_median"]},
    }
    check("gate of amendment 4: 1,217 census genes in the valid space", gate_n, census["n_genes"])
    check("gate of amendment 4: census median percentile 0.53 to two decimals", gate_med, census["obs_median"])

    # ---- 5. replay of the three null counts through the script's own sampler ---------------------------------
    G = g2["G"]
    inner = g2["ns"]
    C_rank, ebins, jbins = g2["C_rank"], g2["ebins"], g2["jbins"]
    tf_master = inner["tf_pos"]
    N, CHUNK = g2["N_DRAWS"], inner["CHUNK"]
    check("the positions the sampler matches are the 73 master regulators",
          len(tf_master) == 73 == R["sets"]["master_tf"] and np.array_equal(tf_master, g2["tf_pos"]), len(tf_master))

    def replay(bins, seed, obs):
        """high_n's loop, with the set the draws are matched to written out: the master regulators."""
        rng = np.random.default_rng(seed)
        ge, done, sizes = 0, 0, set()
        while done < N:
            k = min(CHUNK, N - done)
            draws = G.matched_draws(tf_master, bins, k, rng)
            meds = np.fromiter((np.median(C_rank[d]) for d in draws), float, k)
            ge += int(np.count_nonzero(meds >= obs))
            sizes |= {len(d) for d in draws}
            done += k
        return ge, sorted(sizes)

    spec = {
        "T216": dict(gene_set="full TF census (Lambert v_1.01)", arm=census, null="expr", bins=ebins, seed=20240701,
                     what="Full transcription-factor census against the expression-matched null",
                     null_name="expression-matched (20 equal-frequency bins of mean expression)"),
        "T217": dict(gene_set="marker-matched non-TF background", arm=markers, null="joint", bins=jbins, seed=20240802,
                     what="Non-transcription-factor markers (CellMarker genes less the census) against the joint null",
                     null_name="joint expression-and-specificity-matched (10 x 10 bins of mean expression and Tau)"),
        "T220": dict(gene_set="full TF census (Lambert v_1.01)", arm=census, null="joint", bins=jbins, seed=20240702,
                     what="Full transcription-factor census against the joint null",
                     null_name="joint expression-and-specificity-matched (10 x 10 bins of mean expression and Tau)"),
    }
    comparisons = {}
    t_rep = time.time()
    for row, s in spec.items():
        a = s["arm"][s["null"]]
        ge, sizes = replay(s["bins"], s["seed"], s["arm"]["obs_median"])
        check(f"{row}: the replay with draws matched to the 73 master regulators returns the script's count",
              ge == a["exceedances"], f"replay {ge}, script {a['exceedances']}")
        check(f"{row}: every null draw holds 73 genes", sizes == [73], sizes)
        check(f"{row}: the p is (count + 1) / (draws + 1)",
              abs(a["p_empirical"] - (a["exceedances"] + 1) / (a["n_draws"] + 1)) < 1e-15 and a["n_draws"] == N)
        comparisons[row] = {
            "row": row, "comparison": s["what"], "gene_set_in_the_script": s["gene_set"],
            "set_size": s["arm"]["n_genes"],
            "observed_median_percentile": s["arm"]["obs_median"],
            "null": s["null_name"],
            "null_draws_are_matched_to": "the 73 master regulators: each draw holds 73 genes with the master "
                                         "regulators' composition over the bins, not the size or the composition of "
                                         "the set under test (the script's high_n draws for its tf_pos, which the "
                                         "census script does not rebind)",
            "null_draw_sizes_in_the_replay": sizes,
            "null_median": a["null_median"], "null_mean": a["null_mean"], "null_sd": a["null_sd"],
            "n_draws": a["n_draws"], "seed": s["seed"],
            "count_of_null_medians_at_or_above_the_observed": a["exceedances"],
            "count_in_the_replay": ge,
            "p": a["p_empirical"],
            "p_as_a_fraction": f"{a['exceedances'] + 1}/{a['n_draws'] + 1}",
            "p_definition": "(number of null medians at or above the observed median + 1) / (draws + 1): one-sided "
                            "for enrichment, as the script computes it (p_empirical), the form T93 to T95 take",
            "other_p_the_script_stores": {"p_normal_approx": a["p_normal_approx"], "z": a["z"],
                                          "note": "normal-tail p of z = (observed - null mean) / null sd; context, "
                                                  "not the p of the row"},
            "observed_minus_null_median": s["arm"]["obs_median"] - a["null_median"],
        }
    out["replay_seconds"] = round(time.time() - t_rep, 1)

    # ---- 6. what the fixed rule of amendment 4 says about each sentence --------------------------------------
    c216, c217, c220 = comparisons["T216"], comparisons["T217"], comparisons["T220"]
    c216["rule"] = {"sentence": "shows no enrichment against the expression-matched background",
                    "p_is_0.05_or_more": c216["p"] >= 0.05,
                    "outcome": "the sentence stays" if c216["p"] >= 0.05 else
                               "the revised text states the enrichment with its raw and corrected p"}
    c217["rule"] = {"sentence": "sit at the jointly matched null",
                    "p_is_0.05_or_more": c217["p"] >= 0.05,
                    "outcome": "the sentence stays" if c217["p"] >= 0.05 else
                               "the revised text states the enrichment with its raw and corrected p"}
    below = c220["observed_median_percentile"] < c220["null_median"]
    c220["rule"] = {"sentence": "below the jointly matched one",
                    "census_median_below_the_joint_null_median": below,
                    "outcome": ("the sentence stays" if below else "the sentence does not hold")
                               + "; the row carries the script's p either way"}
    out["comparisons"] = comparisons
    out["sets"] = R["sets"]
    out["per_bin_candidate_counts_of_the_script"] = R["bins"]
    out["other_p_values_this_run_stores"] = {
        "note": "empirical p-values of the run that belong to no row: the master regulators against both nulls at "
                "50,000 draws (the tests of T93 and T94 at another number of draws; the script computes them twice "
                "with the same seeds, as its own gate and as a result) and the non-transcription-factor markers "
                "against the expression-matched null. A normal-approximation p is stored beside each of the six.",
        "master_regulators_expression_matched": master["expr"]["p_empirical"],
        "master_regulators_joint": master["joint"]["p_empirical"],
        "gate_equals_result_for_the_master_regulators":
            R["gate"]["expr"]["exceedances"] == master["expr"]["exceedances"]
            and R["gate"]["joint"]["exceedances"] == master["joint"]["exceedances"],
        "markers_expression_matched": {"p": markers["expr"]["p_empirical"], "null_median": markers["expr"]["null_median"],
                                       "observed_median": markers["obs_median"], "set_size": markers["n_genes"]},
        "distinct_empirical_p_values_outside_the_three_rows": 3,
    }
    out["inputs_read_sha256"] = {rel(p): sha256(p) for p in (
        G.SCALED35 / "centroids_human_35.csv", G.SCALED35 / "centroids_mouse_35.csv", G.ORTHOLOGS, G.CELLMARKER_H,
        CC / "highN_tf_pvalues.json", CENSUS)}
    out["total_seconds"] = round(time.time() - t_start, 1)
    write_out(out)

    print(f"gate passed: {out['gate']['passed']} (census genes {census['n_genes']}, median {census['obs_median']:.4f})")
    for row, c in comparisons.items():
        print(f"{row}: set {c['set_size']} genes, observed {c['observed_median_percentile']:.4f}, null median "
              f"{c['null_median']:.4f}, count {c['count_of_null_medians_at_or_above_the_observed']} of {c['n_draws']}, "
              f"p = {c['p_as_a_fraction']} = {c['p']:.4f} | {c['rule']['outcome']}")


if __name__ == "__main__":
    main()
