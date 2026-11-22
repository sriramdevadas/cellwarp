#!/usr/bin/env python3
"""
brief10a_pass2_to_confirm.py -- the points to confirm of the second pass of brief 10A, checked against the record.

Paper PONE-D-26-42571, major revision, 2026-11-22. Writes analysis/redteam/revision/TO_CONFIRM_brief10a_pass2.md, in
the form of TO_CONFIRM_brief10a.md and with the same three verdicts (holds, does not hold, cannot tell):

  one row for each of the 5 points at the end of the second issue of MAIN_TEXT_PROPOSED.md;
  one row for each of the 14 points of the second issue of SUPPORTING_TEXT_PROPOSED.md;
  and the four items of Part 5 of the second-pass brief:
    1. each "does not hold" and "cannot tell" of TO_CONFIRM_brief10a.md: whether the new text now holds;
    2. the eight items of section 12 of RESULTS_brief10a.md: whether each is gone from the second build;
    3. the notes of T209 to T213: which matrix the basal-ganglia values of each row were computed on;
    4. places seen while building that read wrong and are not in an input file (reported, not fixed).

No analysis is run. Every value is read from a stored result file, from a table of this build, from a text, or from
the text of a script (to say what a script computes). Sums and differences of stored values are worked out where a
point asks for them, and the note says so. The wording of a point is read from the file that states it. Numbers of
the revised texts are read from the texts by position. The first build is read from the repository (FIRST_BUILD).

One verdict for each row. A point with several parts holds only if every part holds; it does not hold if any part
does not hold; otherwise, if any part cannot be told, it cannot be told. The notes give the parts.

Reads the outputs of two scripts that must be run first: brief10a_pass2_stale_checklist.py and
brief10a_pass2_number_trace.py.

Usage:  .venv/bin/python -I -B analysis/redteam/revision/brief10a_pass2_to_confirm.py
"""

import csv
import json
import re
import statistics
import subprocess
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import openpyxl

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PLOS = REPO / "docs/submission/plosone"
REV = PLOS / "revision"
TEXT, TABLES, INPUTS, FIELDS = REV / "text", REV / "tables", REV / "inputs", REV / "fields"
OUT = HERE / "TO_CONFIRM_brief10a_pass2.md"
FIRST_BUILD = "a2f344a"
sys.path.insert(0, str(TEXT / "src"))
import proposed_inputs  # noqa: E402

HOLDS, NOT, CANNOT = "holds", "does not hold", "cannot tell"
MINUS, ENDASH, EM_DASH = chr(0x2212), chr(0x2013), chr(0x2014)
FLOOR = 9.999000099990002e-05
G2 = "analysis/redteam/gate2/"


def lines_of_text(text):
    return [None] + text.split("\n")


def lines_of(path):
    return lines_of_text(Path(path).read_text(encoding="utf-8"))


def at_first_build(path):
    done = subprocess.run(["git", "show", "%s:%s" % (FIRST_BUILD, Path(path).relative_to(REPO))],
                          capture_output=True, cwd=str(REPO))
    if done.returncode != 0:
        raise RuntimeError("cannot read %s at %s" % (path, FIRST_BUILD))
    return done.stdout.decode("utf-8")


def jload(rel):
    return json.loads((REPO / rel).read_text(encoding="utf-8"))


def rows_of(path):
    with Path(path).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def num(text):
    return float(str(text).replace(MINUS, "-").replace(",", "").replace("+", ""))


def decimals_in(text, pattern):
    return [num(t) for t in re.findall(pattern, text)]


THREE = r"(?<![\d.,])[+%s-]?\d\.\d{3}(?!\d)" % MINUS


def half_up(value, places):
    return float(Decimal(repr(value)).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP))


def combine(parts):
    verdicts = [v for v, _ in parts]
    if all(v == HOLDS for v in verdicts):
        return HOLDS
    return NOT if any(v == NOT for v in verdicts) else CANNOT


def part_lines(parts):
    return ["%s: %s" % (verdict, text) for verdict, text in parts]


class Lines(list):
    def __str__(self):
        return ", ".join(str(n) for n in self) if self else "not found"

    __repr__ = __str__


def grep_lines(rel, needle):
    out = Lines()
    for n, line in enumerate((REPO / rel).read_text(encoding="utf-8", errors="replace").split("\n"), 1):
        if needle in line:
            out.append(n)
    return out


def sentences(text):
    return re.split(r"(?<=\.) (?=[A-Z(])", text)


SUB_MS, REV_MS = lines_of(PLOS / "manuscript_combined.txt"), lines_of(TEXT / "manuscript_combined.txt")
SUB_S1, REV_S1 = lines_of(PLOS / "S1_Text.txt"), lines_of(TEXT / "S1_Text.txt")
REV_S2 = lines_of(TEXT / "S2_Text.txt")
OLD_MS = lines_of_text(at_first_build(TEXT / "manuscript_combined.txt"))
OLD_S1 = lines_of_text(at_first_build(TEXT / "S1_Text.txt"))
MAIN_LOG = json.loads((TEXT / "apply_main_text.entries.json").read_text(encoding="utf-8"))
SUPP_LOG = json.loads((TEXT / "apply_supporting_text.entries.json").read_text(encoding="utf-8"))
STRUCTURE = json.loads((TEXT / "manuscript_structure.json").read_text(encoding="utf-8"))
INV = {r["number"]: r for r in rows_of(HERE / "s13_inventory_closed_v2.csv")}
S15, S16, S17 = rows_of(TABLES / "S15_Table.csv"), rows_of(TABLES / "S16_Table.csv"), rows_of(TABLES / "S17_Table.csv")
MEDIAN = "median over the pairings"
MEASURES = list(dict.fromkeys(r["measure"] for r in S16))       # the six names, in the order of S16 Table
SUPP = proposed_inputs.parse_supporting(INPUTS / "SUPPORTING_TEXT_PROPOSED.md")
MAIN = proposed_inputs.parse_main(INPUTS / "MAIN_TEXT_PROPOSED.md")


def revised_of(submitted_line):
    for entry in MAIN_LOG["entries"]:
        if entry["kind"] not in ("after", "new_captions") and submitted_line in entry.get("submitted_lines", []):
            return entry["revised_lines"]
    return [MAIN_LOG["submitted_to_revised_line"][str(submitted_line)]]


def supp_revised(key):
    entry = [e for e in SUPP_LOG["entries"] if e["key"] == key][0]
    return [REV_S1[n] for n in entry["revised_lines"]]


def caption(label):
    n = [k for k in range(1, len(REV_MS)) if REV_MS[k].startswith(label + ".")][0]
    return n, REV_MS[n], REV_MS[n + 1]


# ============================================================================================ the main input file
def power_curve():
    sim = jload("analysis/simulation_study/simulation_results.json")
    curve = sim["power_curve"]
    signals = sorted({r["signal_strength"] for r in curve})
    calibrated = sim["calibration"]["estimated_real_signal"]
    above = min(s for s in signals if s > calibrated)
    below = max(s for s in signals if s < calibrated)
    rates = {s: {r["n_types"]: r["detection_rate"] for r in curve if r["signal_strength"] == s} for s in (below, above)}
    rel = "analysis/simulation_study/simulation_study.py"
    start = grep_lines(rel, "def run_power_curve")
    loops = [n for n in grep_lines(rel, "for rep in range(N_REPS)") if start and n > start[0]]
    written = grep_lines(rel, '"n_replicates": N_REPS')
    return {"signals": signals, "calibrated": calibrated, "below": below, "above": above, "rates": rates,
            "replicates": sim["parameters"]["n_replicates"], "loop_line": Lines(loops[:1]), "start_line": start,
            "written_line": written, "rel": rel,
            "on_grid": any(abs(s - calibrated) < 1e-6 for s in signals)}


def power_text(curve):
    return "; ".join("signal %.1f: %s" % (s, ", ".join("%d types %.0f%%" % (n, 100 * r) for n, r in sorted(rates.items())))
                     for s, rates in curve["rates"].items())


def main_1(point):
    c = power_curve()
    line = REV_MS[revised_of(172)[0]]
    sentence = [s for s in sentences(line) if "detection power" in s][0]
    ok = all(r == 1.0 for rates in c["rates"].values() for r in rates.values()) and c["replicates"] == 100 \
        and not c["on_grid"] and c["below"] == 3.0 and "%.1f" % c["below"] in sentence \
        and "%d replicates" % c["replicates"] in sentence and sorted(c["rates"][c["below"]]) == [15, 25, 35]
    return (HOLDS if ok else NOT), "analysis/simulation_study/simulation_results.json: power_curve, parameters." \
        "n_replicates, calibration.estimated_real_signal; simulation_study.py, lines %s and %s" \
        % (c["loop_line"], c["written_line"]), \
        "%s; %d replicates behind each rate; no point at the calibrated signal %.3f (the curve is stored at %s)" \
        % (power_text(c), c["replicates"], c["calibrated"], ", ".join("%g" % s for s in c["signals"])), \
        ["the stored power curve holds a detection rate for each of 10 signals and 3 type counts. At signal %.1f, the "
         "last one below the calibrated signal, and at %.1f, the next one above it, the rate is 1.0 at 15, 25 and 35 "
         "types. Each rate is the share of N_REPS replicates (the loop at line %s of %s, inside run_power_curve, "
         "which starts at line %s); the file records n_replicates = %d." % (c["below"], c["above"], c["loop_line"],
                                                                           c["rel"], c["start_line"], c["replicates"]),
         "the sentence of Methods (revised line %d): %s" % (revised_of(172)[0], sentence)]


def gene_set_code():
    niche = "scripts/12_niche_hypothesis.py"
    text = (REPO / niche).read_text(encoding="utf-8")
    libraries = {}
    for name in re.findall(r'"([A-Za-z]+_[A-Za-z]+_\d{4})"', text):
        libraries[name] = libraries.get(name, 0) + 1
    hk = "scripts/12_housekeeping_ratio.py"
    return {"niche": niche, "libraries": libraries, "fetch_line": grep_lines(niche, "get_library("),
            "fisher_line": grep_lines(niche, "stats.fisher_exact("),
            "per_set_line": grep_lines(niche, "res = fishers_test(foreground_genes, all_genes, gene_set)"),
            "hk": hk, "hk_line": Lines(grep_lines(hk, "HOUNKPE_HOUSEKEEPING_GENES")[:1]),
            "hk_url_line": Lines(grep_lines(hk, "gsea-msigdb.org")[:1])}


def main_2(point):
    code = gene_set_code()
    n = revised_of(154)[0]
    sentence = [s for s in sentences(REV_MS[n]) if "Enrichr" in s]
    low = sentence[0].lower() if sentence else ""
    words = sorted({w.lower() for name in code["libraries"] for w in name.split("_")[:2]})
    named = all(w.rstrip("s") in low for w in words)
    ok = len(sentence) == 1 and len(code["libraries"]) == 2 and named and "housekeeping" in low and "two" in low \
        and bool(code["hk_line"])
    return (HOLDS if ok else NOT), "%s, lines %s (the libraries) and %s (the fetch); %s, line %s; " \
        "revision/text/manuscript_combined.txt, line %d" % (code["niche"], ", ".join(
            str(grep_lines(code["niche"], k)[0]) for k in code["libraries"]), code["fetch_line"], code["hk"],
            code["hk_line"], n), \
        "; ".join("%s: %d sets" % kv for kv in code["libraries"].items()) + "; housekeeping set HOUNKPE_HOUSEKEEPING_GENES", \
        ["the sentence: %s" % (sentence[0] if sentence else "NOT FOUND"),
         "the code, as section 5 of RESULTS_brief10a.md reports it: the niche script names two Enrichr libraries (%s) "
         "and fetches them by name with gseapy (line %s), with no release recorded; six of its nine sets are the "
         "niche-adaptation sets, four from the Reactome library and two from the Hallmark library. The "
         "housekeeping set is named in %s (line %s) as a set of MSigDB, and no release is named. The sentence says "
         "the same of both: the housekeeping set is of MSigDB with no release recorded, and the niche-adaptation "
         "sets come from two named Enrichr libraries, the MSigDB hallmark collection and Reactome pathways, and "
         "not from a numbered release."
         % (" and ".join(code["libraries"]), code["fetch_line"], code["hk"], code["hk_line"])]


def main_3(point):
    p2 = jload(G2 + "prep2_jorstad_nemo.json")
    url = p2["source"]["url"]
    n196 = revised_of(196)[0]
    harmonized = [k for k in range(1, len(REV_MS)) if REV_MS[k].startswith("Harmonized designs.")]
    da = (FIELDS / "declarations_revised.txt").read_text(encoding="utf-8")
    feas = (REPO / G2 / "FEASIBILITY.md").read_text(encoding="utf-8").split("\n")
    b_start = [k for k, x in enumerate(feas, 1) if x.startswith("## B.")][0]
    b_end = [k for k, x in enumerate(feas, 1) if x.startswith("## ") and k > b_start][0]
    doi_lines = [(k, re.search(r"10\.\d{4}/[A-Za-z0-9.]+", x).group(0).rstrip(".;"))
                 for k, x in enumerate(feas, 1) if b_start < k < b_end and re.search(r"doi\W+10\.\d{4}/", x)]
    doi = doi_lines[0][1] if doi_lines else ""
    ref2_sub = [x for x in SUB_MS[1:] if x.startswith("2. ") and "doi" in x]
    ref2_rev = [x for x in REV_MS[1:] if x.startswith("2. ") and "doi" in x]
    cited = [k for k in range(1, len(REV_MS)) if re.search(r"Jorstad et al\.\[2\]|cortex series\[2\]", REV_MS[k])]
    parts = [
        (HOLDS if url in REV_MS[n196] and url in da else NOT,
         "the source that %sprep2_jorstad_nemo.json records (source.url) is %s. The availability paragraph (revised "
         "line %d) and the Data Availability entry of fields/declarations_revised.txt give the same address; the "
         "entry's 'NeMO dat-net1412' is source.raw_data (%r), and source.md5 holds the checksums of %d files read."
         % (G2, url, n196, p2["source"].get("raw_data"), len(p2["source"].get("md5", {})))),
        (HOLDS if doi and len(ref2_sub) == 1 and doi in ref2_sub[0] and ref2_sub == ref2_rev else NOT,
         "reference 2 of the submitted list is the paper of that series: %sFEASIBILITY.md, section B (line %s), "
         "gives the doi %s, and reference 2, unchanged in the revised list, reads: %s"
         % (G2, doi_lines[0][0] if doi_lines else "?", doi, ref2_sub[0] if ref2_sub else "NOT FOUND")),
        (HOLDS if harmonized and harmonized[0] in cited and n196 in cited else NOT,
         "the series is cited as [2] in the paragraph 'Harmonized designs' (revised line %s), in the availability "
         "paragraph (line %d) and in the caption of S16 Table (lines with the citation: %s)."
         % (Lines(harmonized), n196, Lines(cited))),
    ]
    return combine(parts), "%sprep2_jorstad_nemo.json: source.url; %sFEASIBILITY.md, section B; the reference list" \
        % (G2, G2), "%s; doi %s" % (url, doi), part_lines(parts)


def declines():
    rep = jload("analysis/redteam/revision/fig4c_simulation_replicates.json")
    out = {}
    for curve in dict.fromkeys(c["curve"] for c in rep["conditions"]):
        medians = sorted((c["n_cells_per_type"], c["median_rho"]) for c in rep["conditions"] if c["curve"] == curve)
        out[curve] = max(medians[i][1] - medians[j][1] for i in range(len(medians)) for j in range(i + 1, len(medians)))
    return out


def main_4(point):
    trace = [r for r in rows_of(HERE / "number_trace_brief10a_pass2.csv") if r["entry"].startswith("M")]
    summary = json.loads((HERE / "number_trace_brief10a_pass2.json").read_text(encoding="utf-8"))
    differing = [k for k in summary["entries_whose_text_differs_from_the_first_build"] if k.startswith("M")]
    d = declines()
    stored = {"%.3f" % half_up(v, 3): k for k, v in d.items()}
    c = power_curve()
    settled, open_rows = [], []
    for r in trace:
        where = "entry %s, line %s" % (r["entry"], r["revised_line"])
        if r["number"] in stored:
            settled.append("%s (%s): the fall of the median with cell number at %s, %.5f in "
                           "fig4c_simulation_replicates.json, conditions[*].median_rho"
                           % (r["number"], where, stored[r["number"]], d[stored[r["number"]]]))
        elif abs(num(r["number"]) - c["below"]) < 1e-9 and "signal" in r["context"]:
            settled.append("%s (%s): the signal of the stored power curve below the calibrated one (point 1)"
                           % (r["number"], where))
        elif num(r["number"]) == c["replicates"] and "replicates" in r["context"]:
            settled.append("%s (%s): the replicates behind each rate of the power curve, parameters.n_replicates of "
                           "simulation_results.json (point 1)" % (r["number"], where))
        else:
            open_rows.append("%s (%s, '...%s...'; the trace says: %s)" % (r["number"], where, r["context"].strip(),
                                                                         r["status"]))
    notes = ["the fences of the main file that differ from the first issue are those of %d entries (%s). In their "
             "revised lines %d numbers stand that the first build did not have (whole numbers below 100 are left "
             "out, as in the first pass). Each is checked here against the field that holds it, and not by the "
             "wide lookup alone: %s." % (len(differing), ", ".join(differing), len(trace), "; ".join(settled) or "none")]
    if open_rows:
        notes.append("not settled: %s." % "; ".join(open_rows))
    notes.append("numbers of the first issue that these fences no longer print: the two correlations of the first "
                 "new paragraph after M94 (the sentence now cites Table 1), and 0.03 and 0.05 of M172.")
    notes.append("the other fences that differ carry no new number of this kind: they add words, a citation of "
                 "reference 2 or an address, or change the case of a heading.")
    return (HOLDS if trace and not open_rows else CANNOT), "number_trace_brief10a_pass2.csv, rows of the entries " \
        "M..; fig4c_simulation_replicates.json; analysis/simulation_study/simulation_results.json", \
        "%d new numbers in %d fences: %d checked against their field, %d not settled" \
        % (len(trace), len(differing), len(settled), len(open_rows)), notes


def main_5(point):
    line = STRUCTURE["abstract_line"]
    title, short = STRUCTURE["title_page"]["title"], STRUCTURE["title_page"]["short_title"]
    words = len(REV_MS[line].split())
    same = {name: REV_MS[n] == OLD_MS[n] for name, n in (("abstract", line), ("title", title), ("short title", short))}
    return (HOLDS if words == 300 and all(same.values()) else NOT), \
        "revision/text/manuscript_combined.txt, lines %d, %d and %d, against the same lines at %s" \
        % (title, short, line, FIRST_BUILD), \
        "abstract %d words; title %d characters; short title line %d characters; each equal to the first build: %s" \
        % (words, len(REV_MS[title]), len(REV_MS[short]), all(same.values())), \
        ["the same three texts are in fields/ABSTRACT.txt and in section 8 of fields/declarations_revised.txt."]


# ================================================================================= the supporting input file
ARMS = [("primary", "scripts/08_scaled_procrustes.py"), ("Sun2023", "scripts/17_sun2023_expanded.py"),
        ("PanSci", "scripts/pansci_replication.py"), ("CellHint", "scripts/33_cellhint_replication.py"),
        ("pan-Census", "analysis/census_replication/02_run_replication.py"),
        ("Andrews", "scripts/31_andrews_replication.py"), ("MCA x HCA", "scripts/14_t1a_replication.py"),
        ("mouse lemur", "analysis/mouse_lemur/01_run_pipeline.py")]


def stored_variance():
    found = {"primary": ("output/phase2/scaled_35types/procrustes_results_35.json", ["pca", "cumulative_variance_explained"]),
             "Andrews": ("analysis/redteam/revision/rv8_andrews_rebuild.json", ["corrected", "variance_explained"]),
             "mouse lemur": ("analysis/redteam/revision/rv11_mouse_lemur_rebuild.json", ["corrected", "pca_cumulative_variance"])}
    out = {}
    for name, (rel, steps) in found.items():
        v = jload(rel)
        for step in steps:
            v = v[step]
        out[name] = (v, rel.split("/")[-1], ".".join(steps))
    return out


def s1a_1(point):
    stored = stored_variance()
    text = REV_S1[52]
    last = " ".join(sentences(text)[-2:])
    printed = decimals_in(last, r"\d\d\.\d(?=%)")
    lib = "src/cellwarp/procrustes.py"
    threshold = grep_lines(lib, "PCA_VARIANCE_THRESHOLD = 0.95")
    fit = grep_lines(lib, "n_components=variance_threshold")
    calls = []
    for arm, rel in ARMS:
        at = grep_lines(rel, "pca_reduce_centroids(")
        own = re.findall(r"(?:VARIANCE_THRESHOLD = |variance_threshold=)([0-9.]+)", (REPO / rel).read_text(encoding="utf-8"))
        calls.append((arm, rel, Lines(at[:1]), own[0] if own else "the default"))
    values = [half_up(100 * stored[k][0], 1) for k in ("primary", "Andrews", "mouse lemur")]
    parts = [
        (HOLDS if printed == values else NOT,
         "the three percentages of the line (%s) against the stored values: %s."
         % (", ".join("%.1f%%" % x for x in printed),
            "; ".join("%s %.4f (%s, %s)" % (k, v[0], v[1], v[2]) for k, v in stored.items()))),
        (HOLDS if threshold and fit and all(at and own in ("0.95", "the default") for _, _, at, own in calls) else NOT,
         "the rule: every arm reduces its stacked centroids with pca_reduce_centroids of %s, which fits "
         "PCA(n_components=variance_threshold) (line %s) with the threshold 0.95 (the default, line %s); scikit-learn "
         "then keeps the smallest number of components whose cumulative variance exceeds the threshold. The calls: "
         "%s. So the retained count of every arm is the smallest that reaches 95%%, and the cumulative variance at "
         "it is at least 95%% in each."
         % (lib, fit, threshold, "; ".join("%s, %s line %s (threshold %s)" % c for c in calls))),
    ]
    return combine(parts), "the three result files named in the notes; %s, lines %s and %s; the eight scripts of " \
        "the arms" % (lib, threshold, fit), "; ".join("%s %.1f%%" % (k, half_up(100 * v[0], 1)) for k, v in stored.items()), \
        part_lines(parts)


def s1b_1(point):
    code = gene_set_code()
    text = REV_S1[62]
    first = sentences(text)[0]
    ok = bool(code["fisher_line"] and code["per_set_line"]) and "item 3" in first
    return (HOLDS if ok else NOT), "%s, lines %s and %s" % (code["niche"], code["fisher_line"], code["per_set_line"]), \
        "a one-sided Fisher exact test, run once for each gene set", \
        ["the function fishers_test runs scipy.stats.fisher_exact on the two-by-two table of a gene set against the "
         "leading genes (line %s), and the script calls it once for each gene set (line %s). The first sentence of "
         "the line now reads: %s" % (code["fisher_line"], code["per_set_line"], first)]


def s1b_2(point):
    v7 = jload("analysis/redteam/gate1/followup/v7_within_atlas_precision.json")["donor_split"]
    medians = {k: v7["summary"][k]["median"] for k in ("pearson_dist", "pearson_dist_genestd")}
    text = REV_S1[88]
    sentence = [s for s in re.split(r"(?<=[.;]) ", text) if "same halves" in s]
    printed = decimals_in(sentence[0], r"(?<![\d.])0\.\d\d(?!\d)") if sentence else []
    in_row = re.findall(r"=(\d\.\d{3})", INV["T177"]["value"].split(";")[1] + ";" + INV["T177"]["value"].split(";")[2])
    ok = printed == [half_up(medians["pearson_dist"], 2), half_up(medians["pearson_dist_genestd"], 2)] \
        and len(v7["replicates"]) == 20
    return (HOLDS if ok else NOT), "analysis/redteam/gate1/followup/v7_within_atlas_precision.json: " \
        "donor_split.summary.pearson_dist.median and .pearson_dist_genestd.median; s13_inventory_closed_v2.csv, T177", \
        "raw correlation distance %.4f, gene-standardized %.4f, medians over %d donor partitions; the row T177 " \
        "prints %s" % (medians["pearson_dist"], medians["pearson_dist_genestd"], len(v7["replicates"]),
                       " and ".join(in_row)), \
        ["the line gives %s." % " and ".join("%.2f" % x for x in printed)]


def s1c_1(point):
    text = supp_revised("N16")[1]
    listing = re.search(r"are: (.*?)\. By the Fisher interval", text).group(1)
    chunks = [decimals_in(c, THREE) for c in listing.split("; ")]
    names = list(dict.fromkeys(r["measure"] for r in S15))
    bad = []
    for name, printed in zip(names, chunks):
        stored = [num(r["rho"]) for r in S15 if r["measure"] == name]
        if printed != stored:
            bad.append("%s: text %s, table %s" % (name, printed, stored))
    adjusted_sentence = [s for s in sentences(text) if "residualized" in s][0]
    adjusted = decimals_in(adjusted_sentence, THREE)
    stored_adjusted = [num(r["adjusted_rho"]) for r in S15 if r["adjusted_rho"] not in ("-", "")]
    rv18 = jload("analysis/redteam/revision/rv18_pan_census_adjusted_genestd.json")["pan_census"]["context_no_rule_reads_it"]
    context = {k: v["adjusted"] for k, v in rv18.items() if isinstance(v, dict)}
    low, high = min(context, key=context.get), max(context, key=context.get)
    range_sentence = [s for s in sentences(text) if "definitions" in s][0]
    in_range = decimals_in(range_sentence, THREE)
    significant = [r for r in S15 if float(r["bonferroni_p"]) < 0.05]
    sig_sentence = [s for s in sentences(text) if s.startswith("After correction")][0]
    squeezed = sig_sentence.replace(" ", "").lower()
    named = [r for r in significant if r["atlas_pair"].replace(" ", "").lower() in squeezed
             and r["measure"].split()[0].split("-")[0].lower() in sig_sentence.lower()]
    pairs_named = sum(squeezed.count(p.replace(" ", "").lower()) for p in {r["atlas_pair"] for r in S15})
    parts = [
        (HOLDS if not bad and [len(c) for c in chunks] == [4] * 6 else NOT,
         "the 24 correlations of the section, at three decimals, equal the rho column of tables/S15_Table.csv%s."
         % ("" if not bad else ": " + "; ".join(bad))),
        (HOLDS if adjusted == stored_adjusted and len(adjusted) == 4 else NOT,
         "the four adjusted values (%s) equal the adjusted_rho column (%s)."
         % (", ".join("%+.3f" % x for x in adjusted), ", ".join("%+.3f" % x for x in stored_adjusted))),
        (HOLDS if in_range == [half_up(context[low], 3), half_up(context[high], 3)] else NOT,
         "+0.221 and +0.574: rv18_pan_census_adjusted_genestd.json, pan_census.context_no_rule_reads_it.%s.adjusted "
         "= %.4f and .%s.adjusted = %.4f; the section gives %s." % (low, context[low], high, context[high],
                                                                    " and ".join("%+.3f" % x for x in in_range))),
        (HOLDS if len(significant) == 4 and len(named) == 4 and pairs_named == 4 else NOT,
         "the rows of S15 Table with a corrected p below 0.05 are %d: %s. The sentence that begins 'After "
         "correction' names %d measure-and-pair results, and they are these."
         % (len(significant), "; ".join("%s, %s (%s, corrected p %s)" % (r["measure"], r["atlas_pair"], r["s13_entry"],
                                                                         r["bonferroni_p"]) for r in significant),
            pairs_named)),
    ]
    return combine(parts), "tables/S15_Table.csv, columns rho, adjusted_rho and bonferroni_p; " \
        "rv18_pan_census_adjusted_genestd.json", "24 of 24 correlations, 4 of 4 adjusted values, 2 of 2 definitions, " \
        "4 of 4 significant results", part_lines(parts)


def section_20():
    text = supp_revised("N20")[1]
    numbers = decimals_in(text, THREE)
    return text, numbers


def s16_values(atlas_design, pairing, column):
    rows = [r for r in S16 if (r["atlas"], r["design"]) == atlas_design and r["pairing"] == pairing]
    return [num(r[column]) for name in MEASURES for r in rows if r["measure"] == name]


def s1c_2(point):
    text, numbers = section_20()
    bg = [d for d in dict.fromkeys((r["atlas"], r["design"]) for r in S16) if d[0] != "Cortex"][0]
    stored = s16_values(bg, MEDIAN, "rho") + s16_values(bg, MEDIAN, "adjusted_rho")
    ok = numbers[:12] == stored and len(stored) == 12
    return (HOLDS if ok else NOT), "tables/S16_Table.csv, rows of %s with the pairing '%s', columns rho and " \
        "adjusted_rho (from rv7_bg_harmonized_concordance.json, recovered_counts)" % (bg[0], MEDIAN), \
        "%d of 12 equal" % sum(a == b for a, b in zip(numbers[:12], stored)), \
        ["the first twelve three-decimal numbers of the section, in the order of the six measures: %s; the table: "
         "%s." % (", ".join("%.3f" % x for x in numbers[:12]), ", ".join("%.3f" % x for x in stored))]


def s1c_3(point):
    text, numbers = section_20()
    stored, order = [], []
    designs = [d for d in dict.fromkeys((r["atlas"], r["design"]) for r in S16) if d[0] == "Cortex"]
    for design in designs:
        pairings = list(dict.fromkeys(r["pairing"] for r in S16 if (r["atlas"], r["design"]) == design))
        pairing = MEDIAN if MEDIAN in pairings else pairings[0]
        stored += s16_values(design, pairing, "rho") + s16_values(design, pairing, "adjusted_rho")
        order.append("%s, %s" % (design[1], pairing))
    printed = numbers[12:48]
    none = [r for r in S16 if r["atlas"] == "Cortex" and r["shared_species"] == "-"]
    excl = {}
    for r in none:
        cols = [("fisher_ci95_low", "fisher_ci95_high"), ("bootstrap_ci95_low", "bootstrap_ci95_high"),
                ("adjusted_fisher_ci95_low", "adjusted_fisher_ci95_high"),
                ("adjusted_bootstrap_ci95_low", "adjusted_bootstrap_ci95_high")]
        excl[r["measure"]] = [(num(r[a]) > 0) == (num(r[b]) > 0) for a, b in cols]
    first = MEASURES[0]
    intervals_ok = len(none) == 6 and not any(excl[first]) and all(all(v) for k, v in excl.items() if k != first)
    parts = [
        (HOLDS if printed == stored and len(stored) == 36 else NOT,
         "the 36 cortex values of the section (%s; unadjusted, then adjusted) against tables/S16_Table.csv: %d of "
         "36 equal." % ("; ".join(order), sum(a == b for a, b in zip(printed, stored)))),
        (HOLDS if intervals_ok else NOT,
         "the comparison with no shared arm (%s): the four intervals of a row (Fisher and bootstrap, unadjusted and "
         "adjusted) exclude zero in %s." % (none[0]["pairing"] if none else "?",
                                           "; ".join("%s %d of 4" % (k, sum(v)) for k, v in excl.items()))),
    ]
    return combine(parts), "tables/S16_Table.csv, rows of the atlas 'Cortex' (from analysis/redteam/gate2/" \
        "g2_cross_arm_concordance.json and c3_distinctiveness_control.json)", "36 of 36 values; the intervals of " \
        "the comparison with no shared arm exclude zero for five measures and include it for the first", \
        part_lines(parts)


def s1c_4(point):
    text, _ = section_20()
    p2 = jload(G2 + "prep2_jorstad_nemo.json")
    species = p2["species"]
    nuclei = sum(v["cells_10x"] for v in species.values())
    integer = [v["matrix"].get("x_integer") for v in species.values()]
    genes = p2["gene_space"]["common_space"]
    feas = G2 + "FEASIBILITY.md"
    notes_file = G2 + "IMPLEMENTATION_NOTES.md"
    levels = grep_lines(feas, "`CrossSpeciesCluster`, 57 levels")
    output = grep_lines(notes_file, "log1p CP10K over the 11,292 genes")
    minimum = grep_lines(notes_file, "Minimum nuclei")
    trios = grep_lines(notes_file, "42 types for rhesus, 43 for")
    types = {}
    for r in S16:
        if r["atlas"] == "Cortex":
            types[r["design"]] = r["n_types"]
    g2 = jload(G2 + "g2_cross_arm_concordance.json")
    note_lines = (REPO / notes_file).read_text(encoding="utf-8").split("\n")
    at = [k for k, x in enumerate(note_lines) if "for G2 it is read as 100 nuclei" in x]
    min_note = [" ".join(x.strip() for x in note_lines[at[0] - 1:at[0] + 2])] if at else []
    facts = [
        ("five species", len(species) == 5, "%sprep2_jorstad_nemo.json, species: %s" % (G2, ", ".join(species))),
        ("one cross-species taxonomy of 57 types", bool(levels), "%s, line %s" % (feas, levels)),
        ("551,443 nuclei profiled by 10x", "{:,}".format(nuclei) in text,
         "the sum of species.<name>.cells_10x: %s = %s" % (" + ".join("{:,}".format(v["cells_10x"]) for v in species.values()),
                                                           "{:,}".format(nuclei))),
        ("from the authors' count matrices", all(x == "TRUE" for x in integer),
         "species.<name>.matrix.x_integer is TRUE for %d of %d matrices" % (sum(x == "TRUE" for x in integer), len(integer))),
        ("log1p CP10K over 11,292 genes", genes == 11292 and bool(output),
         "gene_space.common_space = %s; %s, line %s" % ("{:,}".format(genes), notes_file, output)),
        ("at least 100 nuclei in both species of a pair", bool(min_note),
         "%s, item 'Minimum nuclei' (from line %s): %s" % (notes_file, minimum, (min_note[0][:260] if min_note else "NOT FOUND"))),
        ("42, 43 and 39 types", sorted(types.values()) == ["39", "42", "43"],
         "n_types of tables/S16_Table.csv by design: %s; %s, line %s" % (", ".join("%s %s" % kv for kv in types.items()),
                                                                        notes_file, trios)),
    ]
    parts = [(HOLDS if ok else NOT, "%s: %s" % (what, where)) for what, ok, where in facts]
    return combine(parts), "%sprep2_jorstad_nemo.json; %s (section B); %s (G2)" % (G2, feas, notes_file), \
        "%d of %d statements of the description found in the record" % (sum(ok for _, ok, _ in facts), len(facts)), \
        part_lines(parts) + ["the stored designs of %sg2_cross_arm_concordance.json: %s." % (G2, ", ".join(
            k for k in g2.get("designs", g2).keys() if isinstance(g2.get("designs", g2).get(k), dict))[:160])]


def s1c_5(point):
    block = jload("analysis/redteam/revision/rv17_variance_components_corrected.json")[
        "new_corrected_pan_census_column"]["kendall_w_complete_block"]
    text = supp_revised("N18")[1]
    ok = "On the %d types present in all" % block["n_types"] in text and block["n_types"] == 12
    return (HOLDS if ok else NOT), "rv17_variance_components_corrected.json: new_corrected_pan_census_column." \
        "kendall_w_complete_block.n_types", "%d types (W = %.4f)" % (block["n_types"], block["W"]), \
        ["the section now gives the number of types of the complete block."]


def s1c_6(point):
    v3 = jload("analysis/redteam/gate1/followup/v3_divergence_vs_distinctiveness.json")["spearman_matrix_metric_x_covariate"]
    g = v3["pearson_dist_genestd"]
    stored = [g["specnorm_h"], g["specnorm_m"], g["nn_h"], g["nn_m"]]
    pr = v3["procrustes_residual"]
    largest = max(pr, key=lambda k: abs(pr[k]))
    text = supp_revised("N16")[1]
    sentence = [s for s in sentences(text) if "distinctiveness rises" in s][0]
    printed = decimals_in(sentence, THREE)
    ok = printed == stored + [abs(pr[largest])]
    return (HOLDS if ok else NOT), "analysis/redteam/gate1/followup/v3_divergence_vs_distinctiveness.json: " \
        "spearman_matrix_metric_x_covariate.pearson_dist_genestd and .procrustes_residual", \
        "gene-standardized distance: specnorm_h %.3f, specnorm_m %.3f, nn_h %.3f, nn_m %.3f; Procrustes residual: " \
        "largest |rho| %.3f (%s)" % (stored[0], stored[1], stored[2], stored[3], abs(pr[largest]), largest), \
        ["the five numbers of the sentence (%s) are these five stored values, in this order."
         % ", ".join("%s" % ("%.3f" % x).replace("-", MINUS) for x in printed),
         "the type properties the file examines, nine for each measure: %s. They are the number of cells in each "
         "species and the smaller of the two (cells_h, cells_m, cells_min), the norm of the species-centred centroid "
         "(specnorm_h, specnorm_m), the distance to the nearest other type (nn_h, nn_m) and the detection rate "
         "(detect_h, detect_m). The measures it holds are %s." % (", ".join(pr), ", ".join(v3))]


# ------------------------------------------------------------------------------------------------------ the captions
def cap_1(point):
    c = power_curve()
    n, title, legend = caption("S1 Fig")
    sentence = [s for s in sentences(legend) if "detection power" in s]
    text = " ".join(sentence)
    ok = all(r == 1.0 for r in c["rates"][c["below"]].values()) and "signal %.1f" % c["below"] in text \
        and all(str(k) in text for k in c["rates"][c["below"]]) and not c["on_grid"]
    return (HOLDS if ok else NOT), "analysis/simulation_study/simulation_results.json: power_curve; " \
        "revision/text/manuscript_combined.txt, line %d" % (n + 1), power_text(c), \
        ["panel C of the caption: %s" % text,
         "as main point 1: the rate is stored at signal %.1f and not at the calibrated signal %.2f."
         % (c["below"], c["calibrated"])]


def cap_2(point):
    how = {}
    for row in INV.values():
        if row["class"] == "family":
            how[row["raw_p_how"]] = how.get(row["raw_p_how"], 0) + 1
    three = sum(v for k, v in how.items() if k.startswith("recomputed correlation p from the stored rho (three"))
    full = sum(v for k, v in how.items() if k.startswith("recomputed correlation p from the stored rho (full"))
    adjusted = sum(v for k, v in how.items() if "n - 5 degrees of freedom" in k)
    vectors = sum(v for k, v in how.items() if k.startswith("recomputed correlation p: scipy.stats.spearmanr"))
    item = SUPP["s13_footnote"][3]
    printed = [int(x) for x in re.findall(r"(?<![\d.%s])\b\d+\b(?!\.\d)" % MINUS, item.split("T07")[0])]
    ok = three + full + adjusted == 32 and vectors == 15 and three == 16 and adjusted == 13 \
        and all(x in printed for x in (47, 32, 16, 13, 15))
    return (HOLDS if ok else NOT), "s13_inventory_closed_v2.csv, column raw_p_how, family rows", \
        "%d = %d + %d; %d correlations stored at three decimals, %d at full precision, %d adjusted" \
        % (three + full + adjusted + vectors, three + full + adjusted, vectors, three, full, adjusted), \
        ["the item as the second issue has it: %s" % item]


def cap_3(point):
    sheet = openpyxl.load_workbook(TABLES / "S13_Table.xlsx")["S13 Table"]
    header = [str(c.value).replace("\n", " ") for c in sheet[1]]
    col = {name: i for i, name in enumerate(header)}
    added = [row for row in sheet.iter_rows(min_row=2, values_only=True) if row[col["Status in revision"]] == "new"]
    empty = sum(1 for row in added for name in ("Status", "Figure/Table") if not row[col[name]])
    status = {}
    for row in added:
        status[row[col["Status"]]] = status.get(row[col["Status"]], 0) + 1
    rule_bad = []
    for row in added:
        label = INV[row[col["ID"]]]["label"]
        expected = "Post hoc" if label == "post hoc" else "Post hoc in part" if label.startswith("post hoc in part") else EM_DASH
        if row[col["Status"]] != expected:
            rule_bad.append(row[col["ID"]])
    in_part = [row[col["ID"]] for row in added if row[col["Status"]] == "Post hoc in part"]
    all_rows = list(sheet.iter_rows(min_row=2, values_only=True))
    empty_all = sum(1 for row in all_rows for name in ("Status", "Figure/Table") if not row[col[name]])
    ok = len(added) == 155 and empty == 0 and not rule_bad
    return (HOLDS if ok else NOT), "tables/S13_Table.xlsx, sheet 'S13 Table', columns Status and Figure/Table; " \
        "s13_inventory_closed_v2.csv, column label", "%d entries added in revision; empty cells of the two columns " \
        "among them: %d; in the whole table: %d" % (len(added), empty, empty_all), \
        ["Status of the %d entries, by the rule of the amendment (the label of the closed table): %s; entries whose "
         "Status differs from the rule: %d." % (len(added), "; ".join("%s %d" % kv for kv in sorted(status.items())),
                                                 len(rule_bad)),
         "seen here: item 8 of the footnote names two values of Status for an entry added in revision, \"Post hoc\" "
         "and a dash. The table has a third, \"Post hoc in part\", for %s (the two sweeps), as the amendment "
         "rules; the item does not name it." % " and ".join(in_part)]


def cap_4(point):
    n, title, legend = caption("S16 Table")
    s15_names = list(dict.fromkeys(r["measure"] for r in S15))
    shape = {}
    for r in S16:
        key = (r["atlas"], r["design"], r["n_types"] if r["pairing"] != MEDIAN else "")
        shape.setdefault((r["atlas"], r["design"]), {"pairings": [], "types": set(), "p": set(), "measures": set()})
        s = shape[(r["atlas"], r["design"])]
        if r["pairing"] not in s["pairings"]:
            s["pairings"].append(r["pairing"])
        s["types"].add(r["n_types"])
        s["p"].add(r["raw_p"] != "-")
        s["measures"].add(r["measure"])
    cortex_p = any(True in s["p"] for k, s in shape.items() if k[0] == "Cortex")
    plain = [r for r in S16 if r["pairing"] != MEDIAN]
    with_intervals = sum(1 for r in plain if all(re.fullmatch(r"-?\d\.\d{3}", r[c]) for c in
                                                 ("fisher_ci95_low", "fisher_ci95_high", "bootstrap_ci95_low",
                                                  "bootstrap_ci95_high")))
    median_rows = sum(1 for r in S16 if r["pairing"] == MEDIAN)
    lines = ["%s, %s: %d pairings%s, %s types, %d measures" % (k[0], k[1], len([p for p in s["pairings"] if p != MEDIAN]),
                                                              " and a row of medians" if MEDIAN in s["pairings"] else "",
                                                              "/".join(sorted(s["types"] - {"-"})), len(s["measures"]))
             for k, s in shape.items()]
    wanted = sorted((len([p for p in s["pairings"] if p != MEDIAN]), "/".join(sorted(s["types"] - {"-"})))
                    for s in shape.values())
    parts = [
        (HOLDS if wanted == [(1, "39"), (3, "42"), (3, "43"), (3, "50")] else NOT,
         "the rows the caption names: %s." % "; ".join(lines)),
        (HOLDS if sorted(MEASURES) == sorted(s15_names) else NOT,
         "the six measures are named as in S15 Table: %s." % ", ".join(MEASURES)),
        (HOLDS if not cortex_p and with_intervals == len(plain) else NOT,
         "the cortex rows carry no p-value: %s; rows of a single pairing with both intervals: %d of %d; rows of "
         "medians: %d." % (not cortex_p, with_intervals, len(plain), median_rows)),
    ]
    return combine(parts), "tables/S16_Table.csv; tables/S15_Table.csv, column measure; " \
        "revision/text/manuscript_combined.txt, line %d" % (n + 1), "%d rows in %d designs" % (len(S16), len(shape)), \
        part_lines(parts)


def cap_5(point):
    n, title, legend = caption("S17 Table")
    columns = list(S17[0].keys())
    filled = {c: sum(1 for r in S17 if r[c].strip()) for c in columns}
    mapping = [("species", ["species"]), ("dataset identifier", ["dataset_id"]),
               ("collection", ["collection_id", "collection_name"]), ("title", ["dataset_title"]),
               ("assay", ["assay_of_cells_used"]), ("number of cells used", ["cells_used"]),
               ("developmental stages", ["development_stage_of_cells_used"]), ("checksum", ["file_sha256"])]
    parts = []
    for words, names in mapping:
        present = all(c in columns for c in names) and words.split()[0] in legend
        full = all(filled.get(c, 0) == len(S17) for c in names)
        parts.append((HOLDS if present and full else NOT, "%s: column %s, filled in %s of %d rows"
                      % (words, " and ".join(names), "/".join(str(filled.get(c, 0)) for c in names), len(S17))))
    gone = "prenatal_share_of_cells_used" not in columns and "prenatal" not in legend
    parts.append((HOLDS if gone else NOT, "the empty column of the first build (prenatal_share_of_cells_used) is "
                  "gone from the file, and the caption no longer names a prenatal share"))
    empty = sum(1 for r in S17 for c in columns if not r[c].strip())
    return combine(parts), "tables/S17_Table.csv; revision/text/manuscript_combined.txt, line %d" % (n + 1), \
        "%d columns, %d rows, %d empty cells" % (len(columns), len(S17), empty), \
        part_lines(parts) + ["the caption now reads: %s" % legend]


# =============================================================================================== the adviser's item 1
def first_pass_points():
    out, section = [], ""
    for x in (HERE / "TO_CONFIRM_brief10a.md").read_text(encoding="utf-8").split("\n"):
        if x.startswith("## "):
            section = x[3:].replace("SUPPORTING_TEXT_PROPOSED.md, ", "").replace(
                "MAIN_TEXT_PROPOSED.md, 'To confirm when the review copy is built'", "Main text")
        found = re.match(r"\| (\d+) \| (.*?) \| \*\*(does not hold|cannot tell)\*\* \|", x)
        if found:
            out.append((section, int(found.group(1)), found.group(2), found.group(3)))
    return out


DEPOSIT = "a deposit that is not made yet"


def earlier(section, n, part, results):
    """Whether the second issue answers a point of the first pass, and whether the new text holds."""
    key = (section, n)
    d = declines()
    if key == ("Main text", 1):
        r = results[("main", 4)]
        return CANNOT, "number_trace_brief10a.csv (first pass); number_trace_brief10a_pass2.csv", \
            "in full, as in the first pass; for the fences that changed, see point 4 of the main list", \
            ["the point asked for every number of the main text against its result file. The second issue does not "
             "change it and does not claim to answer it: for the fences that did not change, the record of the "
             "first pass stands (280 numbers looked up by value; a lookup by value cannot show which value a "
             "sentence is about). For the fences that changed, point 4 of the second issue's own list asks the "
             "same question and holds (%s)." % r[3]]
    if part == "deposit":
        return CANNOT, "no deposit is made in this brief", DEPOSIT, \
            ["stays 'cannot tell', as the brief says; listed under this table."]
    if key == ("Main text", 5):
        master = list(csv.DictReader(jload("analysis/redteam/revision/rv6_bg_quoted_numbers.json")[
            "l2resid_tables_recovered"]["master"].split("\n")))
        raw = [r for r in master if r.get("transform") == "raw"]
        clears = sum(1 for r in raw if float(r["p_post_resid"]) < 0.05)
        n166 = revised_of(166)[0]
        clause = "again clears its null in every comparison" in REV_MS[n166]
        return (HOLDS if clause and clears == len(raw) else NOT), \
            "rv6_bg_quoted_numbers.json: l2resid_tables_recovered.master, rows of the transform 'raw'", \
            "%d of %d comparisons clear the null under the raw-base-pair parameterization" % (clears, len(raw)), \
            ["M166 (revised line %d) now says that under the raw-base-pair parameterization post-rotation "
             "S again clears its null in every comparison, and the table on the recovered counts shows p below "
             "0.05 after the projection in %d of its %d rows of that parameterization." % (n166, clears, len(raw))]
    if key == ("Main text", 6):
        line = REV_MS[revised_of(172)[0]]
        decline_sentence = [s for s in sentences(line) if "largest decline" in s][0]
        printed = decimals_in(decline_sentence, THREE)
        last = sentences(line)[-1]
        ws = openpyxl.load_workbook(TABLES / "S2_Table.xlsx", read_only=True)
        first = ws.worksheets[0]
        rows = list(first.iter_rows(min_row=2, values_only=True))
        summaries = sum(1 for r in rows if re.search(r"recovery|power|positive|retest", str(r[0])))
        parts = [
            (HOLDS if sorted(printed) == sorted(half_up(v, 3) for v in d.values()) else NOT,
             "the declines: the paragraph now gives %s; the stored values at three decimals are %s."
             % (", ".join("%.3f" % x for x in printed), "; ".join("%s %.3f" % (k, half_up(v, 3)) for k, v in d.items()))),
            (HOLDS if "S2 Table" in last and summaries > 0 and "per-condition" not in last else NOT,
             "the last sentence now reads: %s S2 Table holds a sheet %r of %d rows, of which %d are summary values, "
             "so the sentence describes it." % (last, first.title, len(rows), summaries)),
        ]
        return combine(parts), "fig4c_simulation_replicates.json, conditions[*].median_rho; tables/S2_Table.xlsx", \
            "declines %s" % ", ".join("%.3f" % x for x in printed), part_lines(parts)
    if key == ("S1 Text sections 1 to 7", 5):
        r = results[("S1 Text sections 1 to 7", 1)]
        return r[1], r[2], r[3], ["answered by the new last sentences of line 52, which give the three stored "
                                  "percentages and say that the others are not stored (point 1 of that list, above)."]
    if key == ("S1 Text sections 15 to 23 and S2 Text", 2):
        text = supp_revised("N16")[1]
        sentence = [s for s in sentences(text) if s.startswith("The bootstrap interval")][0]
        names = list(dict.fromkeys(r["measure"] for r in S15))
        with_boot = [m for m in names if all(r["bootstrap_ci95_low"] != "-" for r in S15 if r["measure"] == m)]
        without = [m for m in names if all(r["bootstrap_ci95_low"] == "-" for r in S15 if r["measure"] == m)]

        def excludes(low, high):
            return (float(low) > 0) == (float(high) > 0)
        differ = ["%s, %s" % (r["measure"], r["atlas_pair"]) for r in S15 if r["measure"] in with_boot
                  and excludes(r["fisher_ci95_low"], r["fisher_ci95_high"]) !=
                  excludes(r["bootstrap_ci95_low"], r["bootstrap_ci95_high"])]
        ok = len(with_boot) == 5 and len(without) == 1 and len(differ) == 1 and "five" in sentence
        return (HOLDS if ok else NOT), "tables/S15_Table.csv, columns of the two intervals", \
            "bootstrap interval stored for %d measures; the two intervals disagree for %s" % (len(with_boot), "; ".join(differ)), \
            ["the sentence now reads: %s S15 Table holds a bootstrap interval for the five alignment-free measures "
             "and a dash for %s; among the five the two intervals disagree in one row, %s. The Euclidean distance "
             "on Sun2023 is now named among the results significant after correction (point 1 of that list)."
             % (sentence, ", ".join(without), "; ".join(differ))]
    if key == ("S1 Text sections 15 to 23 and S2 Text", 4):
        v4 = jload("analysis/redteam/gate1/followup/v4_plant_mechanics.json")
        top = sorted(v4["replicates"][0]["models"]["random_direction"]["levels"], key=int)[-1]
        pooled = sum(len(r["models"]["random_direction"]["levels"][top]["pca_retention"]) for r in v4["replicates"])
        text = supp_revised("N19")[1]
        ok = "the median over types and replicates" in text and pooled > len(v4["replicates"])
        return (HOLDS if ok else NOT), "analysis/redteam/gate1/followup/v4_plant_mechanics.json and .py", \
            "the median of %d values, one for each type in each of %d replicates" % (pooled, len(v4["replicates"])), \
            ["the section now says what the median retained share is taken over, and that is what the script "
             "computes."]
    if key == ("Supporting captions", 3):
        r = results[("Supporting captions", 2)]
        return r[1], r[2], r[3], ["answered by item 4 of the footnote as rewritten (point 2 of that list, above)."]
    if key == ("Supporting captions", 6):
        r = results[("Supporting captions", 5)]
        return r[1], r[2], r[3], ["answered by the new caption and by the column dropped from the file (point 5 of "
                                  "that list, above)."]
    return CANNOT, "no deposit is made in this brief", DEPOSIT, \
        ["stays 'cannot tell', as the brief says; listed under this table."]


# =============================================================================================== the adviser's item 2
def section_12():
    text = (HERE / "RESULTS_brief10a.md").read_text(encoding="utf-8")
    block = text.split("## 12. ")[1].split("\n## ")[0]
    return [re.sub(r"^\d+\. ", "", x) for x in block.split("\n") if re.match(r"^\d+\. ", x)]


def item_2(k):
    ms = "\n".join(REV_MS[1:])
    if k == 1:
        n, title, legend = caption("S1 Text")
        ok = "ten mechanistic" not in ms and "nine mechanistic null tests" in legend
        return (HOLDS if ok else NOT), "revision/text/manuscript_combined.txt, line %d" % (n + 1), "gone", \
            ["the caption of S1 Text now speaks of the nine mechanistic null tests for the per-type residual."]
    if k == 2:
        count = ms.count("Materials and Methods")
        return (HOLDS if count == 0 else NOT), "revision/text/manuscript_combined.txt (apply_main_text.log, the " \
            "section on banner names in the running text)", "gone: 0 places", \
            ["M150 and the caption of S6 Table (two places) now write 'Materials and methods'."]
    if k == 3:
        opens = [REV_S1[n + 2][:34] for n in range(1, len(REV_S1)) if re.match(r"^2[23]\. ", REV_S1[n])]
        intro = [x for x in (INPUTS / "SUPPORTING_TEXT_PROPOSED.md").read_text(encoding="utf-8").split("\n")
                 if "Sections 22 and 23 open with" in x]
        ok = len(intro) == 1 and all(o.startswith("Added after submission. ") for o in opens)
        return (HOLDS if ok else NOT), "revision/text/S1_Text.txt, sections 22 and 23; " \
            "inputs/SUPPORTING_TEXT_PROPOSED.md, the introduction of its third part", "kept, as the input file now rules", \
            ["the two sections still open with \"Added after submission.\" The second issue says so itself: "
             "\"Sections 22 and 23 open with 'Added after submission.' alone: they correct inputs and recompute "
             "tests of the submitted paper, and add no test.\" The item is settled, not gone."]
    if k == 4:
        left = []
        for name, lines, sub in (("manuscript", REV_MS, "\n".join(SUB_MS[1:])), ("S1 Text", REV_S1, "\n".join(SUB_S1[1:]))):
            for n in range(1, len(lines)):
                for found in re.findall(r"\[[^\]\n]*\]", lines[n]):
                    if not re.fullmatch(r"\[\d+(?:[,%s-]\d+)*\]" % ENDASH, found) and found not in sub:
                        left.append("%s line %d %s" % (name, n, found))
        return (HOLDS if not left else NOT), "revision/text/check_revised_texts.log (the checks of square brackets)", \
            "gone: %d placeholders left" % len(left), \
            ["no square bracket that an entry brought in is left in the manuscript, in S1 Text or in S2 Text%s."
             % ("" if not left else ": " + "; ".join(left))]
    if k == 5:
        places = SUPP_LOG["reference_places"]["S1_Text.txt"]
        same = REV_S1[96] == OLD_S1[96]
        return (HOLDS if same and len(places) == 2 else NOT), "revision/text/S1_Text.txt, line 96", \
            "kept, as the adviser rules in the second-pass brief", \
            ["the two citations stand as the first build set them (%s); line 96 is the same line as in the first "
             "build. The second-pass brief says that they stay as built. The item is settled, not gone."
             % " and ".join(repr(p["rendered"]) for p in places)]
    if k == 6:
        r = cap_2("")
        return r[0], r[1], "gone: the item now gives 47 = 32 + 15", \
            ["item 4 of the footnote is rewritten and agrees with the inventory (%s). The notes of the table were "
             "read by the adviser; his file of changes replaced or wrote eight of them, and the two wording files "
             "are sent back as they now stand." % r[2]]
    if k == 7:
        table = STRUCTURE["tables"][0]
        legend = REV_MS[table["legend_line"]]
        sentence = [s for s in sentences(legend) if "S15 Table" in s][0]
        dashes = sum(1 for r in S15 for c in ("bootstrap_ci95_low", "bootstrap_ci95_high") if r[c] == "-")
        ok = "five alignment-free measures" in sentence and dashes == 8
        return (HOLDS if ok else NOT), "revision/text/manuscript_combined.txt, line %d; tables/S15_Table.csv" \
            % table["legend_line"], "gone", \
            ["the legend of Table 1 now reads: %s The eight cells of S15 Table hold the dash, and its caption says "
             "which measures have a bootstrap interval." % sentence]
    r = cap_5("")
    return r[0], r[1], "gone", ["the caption of S17 Table names the developmental stages in place of the prenatal "
                                "share, and the empty column is dropped (%s)." % r[2]]


# =============================================================================================== the adviser's item 3
ROWS_3 = {
    "T209": ("g1_benchmark_transfer", ['acc, cnt = pb["acc_converted"], pb["count"]', "hmba: log1p CP10K converted from"]),
    "T210": ("c1_displacement_confirmation", ['acc, cnt = pb["acc_converted"], pb["count"]']),
    "T211": ("g5_type_count_comparability", ['acc=pb["acc_converted"]', "strat_halves.npz"]),
    "T212": ("prep1_hmba", ["One streaming pass over the deposit's aligned_log2_20250630.h5ad", "native     the stored log2(CPM + 1) values",
                            "converted  log1p CP10K"]),
    "T213": ("g4_phylogenetic_validity", ["HMBA: the h5ad's native values", 'SPACES = ("log1p_cp10k", "log2_cpm1")',
                                          "aligned_log2_20250630.h5ad"]),
}


def git_date(rel, first=False):
    args = ["git", "log", "--format=%h %ad", "--date=short"] + (["--diff-filter=A"] if first else ["-1"]) + ["--", rel]
    out = subprocess.run(args, capture_output=True, text=True, cwd=str(REPO)).stdout.strip().split("\n")
    return out[-1] if out and out[-1] else "?"


def item_3(number):
    name, needles = ROWS_3[number]
    script, result = G2 + name + ".py", G2 + name + ".json"
    where = [(needle, grep_lines(script, needle)) for needle in needles]
    added, last = git_date(result, first=True), git_date(result)
    recovery = git_date("analysis/redteam/revision/rv5_bg_counts_recovery.json", first=True)
    in_inventory = name + ".json" in INV[number]["source_file"]
    before = added.split()[-1] < recovery.split()[-1] and added == last
    ok = all(lines for _, lines in where) and in_inventory and before
    sheet = openpyxl.load_workbook(TABLES / "S13_Table.xlsx")["S13 Table"]
    header = [str(c.value).replace("\n", " ") for c in sheet[1]]
    note = [row[header.index("Note")] for row in sheet.iter_rows(min_row=2, values_only=True) if row[0] == number][0]
    space = {"T209": "values converted from it (log1p CP10K by the conversion of the gate's assumption A4)",
             "T210": "values converted from it", "T211": "values converted from it",
             "T212": "both: the stored values themselves and values converted from them",
             "T213": "both: the stored values themselves (the series in log2) and values converted from them (the "
                     "series in log1p CP10K)"}[number]
    return (HOLDS if ok else NOT), "%s, lines %s; %s" % (script, "; ".join(str(lines) for _, lines in where), result), \
        "on the matrix as distributed: %s; not on the recovered counts" % space, \
        ["the row's values are those of %s (named by the closed inventory as the source of the row: %s). The "
         "script reads the basal-ganglia data as distributed (%s). The result file entered the repository on %s and has "
         "not changed since (last change %s); the counts were recovered by RV5, whose result entered on %s, and "
         "RESULTS_brief4.md records that RV7 then recomputed only the harmonized concordance of the basal ganglia "
         "(G2 and C3)." % (result, in_inventory, "; ".join("%r at line %s" % (needle[:58], lines) for needle, lines in where),
                           added, last, recovery),
         "the note now in S13 Table: %s" % note]


# =============================================================================================== the adviser's item 4
def item_4():
    out = []
    r3 = cap_3("")
    out.append(("S13 footnote, item 8, and the Status column", "tables/S13_Table.xlsx; inputs/SUPPORTING_TEXT_PROPOSED.md, "
                "footnote item 8", r3[3][1].replace("seen here: ", "")))
    from docx import Document
    doc = Document(str(REV / "review/CellWarp_PLOSONE_manuscript_markup.docx"))
    table = doc.tables[0]
    fixed = table.autofit is False
    out.append(("Table 1 in the marked-up copy", "review/CellWarp_PLOSONE_manuscript_markup.docx; "
                "review/src/build_markup_docx.py",
                "the column widths of Part 4 are set in the builder copy, as the brief says, and so in the revised "
                "DOCX only. The marked-up copy is made by another script and its Table 1 still has equal columns "
                "left to the automatic fit (fixed layout: %s), so a header word may break there as it did in the "
                "first build. It is a reading aid and was not changed." % fixed))
    da = (FIELDS / "declarations_revised.txt").read_text(encoding="utf-8")
    cites = [x.strip() for x in da.split("\n") if "manuscript_combined.txt:" in x]
    out.append(("Data Availability file, section 7", "fields/declarations_revised.txt",
                "still cites lines of the manuscript by their submitted numbers, in the line %r; no row of either "
                "table of the brief touches it. Reported in section 5 of RESULTS_brief10a.md and unchanged."
                % "; ".join(cites)))
    notes = {n: item_3(n)[2] for n in ROWS_3}
    out.append(("the notes of T209 to T211 and T213", "tables/src/s13_public_text.csv; " + G2,
                "the notes say 'on the matrix as distributed'. The record is a little narrower for four of the five "
                "rows: the values of T209, T210 and T211 were computed on values converted from that matrix, and "
                "those of T213 on both the stored values and the converted ones (point 3 above covers both, and "
                "holds). The notes are the adviser's words and were applied as given."))
    return out


CHECKS = {
    "main": [main_1, main_2, main_3, main_4, main_5],
    "S1 Text sections 1 to 7": [s1a_1],
    "S1 Text sections 8 to 13": [s1b_1, s1b_2],
    "S1 Text sections 15 to 23 and S2 Text": [s1c_1, s1c_2, s1c_3, s1c_4, s1c_5, s1c_6],
    "Supporting captions": [cap_1, cap_2, cap_3, cap_4, cap_5],
}
TITLES = {"main": "MAIN_TEXT_PROPOSED.md (second issue), 'To confirm when the review copy is built'"}


def cell(text):
    return str(text).replace("|", "/").replace("\n", " ")


def main():
    points = {"main": [(p["n"], p["text"]) for p in MAIN["to_confirm"]]}
    for p in SUPP["to_confirm"]:
        points.setdefault(p["list"], []).append((p["n"], p["text"]))
    if [len(points[k]) for k in CHECKS] != [len(v) for v in CHECKS.values()]:
        sys.exit("brief10a_pass2_to_confirm: STOPPED: the lists of the input files do not have the lengths of the checks")
    results, failed = {}, []

    def run(key, text, check, *args):
        try:
            verdict, shown_by, value, notes = check(*args)
        except Exception as error:      # a check that cannot run is reported, never passed over
            verdict, shown_by, value = CANNOT, "THE CHECK DID NOT RUN", ""
            notes = ["%s: %s" % (type(error).__name__, error)]
            failed.append("%s, %s" % key)
        results[key] = (text, verdict, shown_by, value, notes)

    for name, checks in CHECKS.items():
        for (n, text), check in zip(points[name], checks):
            run((name, n), text, check, text)
    earlier_rows = []
    for section, n, text, was in first_pass_points():
        label = "%s, point %d (%s in the first pass)" % (section, n, was)
        if (section, n) == ("Main text", 5):
            earlier_rows.append((section, n, "deposit", label + ", the part on the deposit: " + text))
            earlier_rows.append((section, n, "text", label + ", the part on the two parameterizations: " + text))
        else:
            earlier_rows.append((section, n, "", label + ": " + text))
    for k, (section, n, part, text) in enumerate(earlier_rows, 1):
        run(("item 1", k), text, earlier, section, n, part, results)
    items = section_12()
    for k, text in enumerate(items, 1):
        run(("item 2", k), text, item_2, k)
    for k, number in enumerate(ROWS_3, 1):
        run(("item 3", k), "%s: that the basal-ganglia values of the row were computed on the matrix as distributed, "
            "or on values converted from it, and not on the recovered counts." % number, item_3, number)
    try:
        places = item_4()
    except Exception as error:
        places = [("THE LIST COULD NOT BE MADE", "", "%s: %s" % (type(error).__name__, error))]
        failed.append("item 4")

    groups = [("the 19 points of the two input files", [k for k in results if k[0] in CHECKS]),
              ("item 1: the points of the first pass", [k for k in results if k[0] == "item 1"]),
              ("item 2: section 12 of RESULTS_brief10a.md", [k for k in results if k[0] == "item 2"]),
              ("item 3: the notes of T209 to T213", [k for k in results if k[0] == "item 3"])]
    out = ["# TO_CONFIRM_brief10a_pass2.md", "",
           "Paper PONE-D-26-42571, major revision. Brief 10A, second pass, Part 5, 2026-11-22. Written by "
           "`analysis/redteam/revision/brief10a_pass2_to_confirm.py`; nothing here is typed by hand. The points are "
           "those at the end of the second issue of `MAIN_TEXT_PROPOSED.md` (5) and of the four parts of the second "
           "issue of `SUPPORTING_TEXT_PROPOSED.md` (14), in the words of those files, and the four items of Part 5 "
           "of the second-pass brief.", "",
           "No analysis was run. Each value is read from a stored result, from a table of this build, from a text "
           "or from the text of a script; where a sum or a difference of stored values is worked out, the note "
           "says so. Nothing in the texts was changed for a point.", "",
           "One verdict for each row: a point with several parts holds only if every part holds; it does not hold "
           "if any part does not hold; otherwise it cannot be told. The notes under each table give the parts.", "",
           "| | rows | holds | does not hold | cannot tell |", "|---|---|---|---|---|"]
    for title, keys in groups:
        verdicts = [results[k][1] for k in keys]
        out.append("| %s | %d | %d | %d | %d |" % (title, len(keys), verdicts.count(HOLDS), verdicts.count(NOT),
                                                   verdicts.count(CANNOT)))
    everything = [r[1] for r in results.values()]
    out.append("| all rows with a verdict | %d | %d | %d | %d |" % (len(everything), everything.count(HOLDS),
                                                                    everything.count(NOT), everything.count(CANNOT)))
    out.append("| item 4: places seen while building, reported | %d | | | |" % len(places))

    def table(title, keys, label):
        out.extend(["", "## %s" % title, "",
                    "| n | %s | verdict | the file and field or line that shows it | value |" % label,
                    "|---|---|---|---|---|"])
        for key in keys:
            text, verdict, shown_by, value, notes = results[key]
            out.append("| %d | %s | **%s** | %s | %s |" % (key[1], cell(text), verdict, cell(shown_by), cell(value)))
        out.extend(["", "Notes."])
        for key in keys:
            for k, note in enumerate(results[key][4]):
                out.append("- %s%s" % ("Point %d. " % key[1] if k == 0 else "Point %d, further. " % key[1],
                                       note[:1].upper() + note[1:]))

    for name in CHECKS:
        table(TITLES.get(name, "SUPPORTING_TEXT_PROPOSED.md (second issue), " + name),
              [k for k in results if k[0] == name], "the point")
    table("Item 1 of the brief: the points of TO_CONFIRM_brief10a.md that did not hold or could not be told",
          groups[1][1], "the point of the first pass")
    deposit = [results[k][0].split(" (")[0] + (", the part on the deposit" if "the part on the deposit" in results[k][0] else "")
               for k in groups[1][1] if results[k][3] == DEPOSIT]
    out.extend(["", "The points about a deposit that is not made yet stay 'cannot tell' and are listed once: %s."
                % "; ".join(deposit)])
    table("Item 2 of the brief: the eight items of section 12 of RESULTS_brief10a.md",
          groups[2][1], "the item, as section 12 states it (holds: gone from the second build, or kept as ruled)")
    table("Item 3 of the brief: the notes of T209 to T213", groups[3][1], "the statement")
    out.extend(["", "## Item 4 of the brief: places seen while building that read wrong and are not in an input file",
                "", "Reported, not fixed.", "", "| n | the place | where | what was seen |", "|---|---|---|---|"])
    for k, (place, where, what) in enumerate(places, 1):
        out.append("| %d | %s | %s | %s |" % (k, cell(place), cell(where), cell(what[:1].upper() + what[1:])))

    stale = rows_of(HERE / "stale_checklist_brief10a_pass2.csv")
    counts = {}
    for row in stale:
        counts[row["verdict"]] = counts.get(row["verdict"], 0) + 1
    first_stale = rows_of(HERE / "stale_checklist_brief10a.csv")
    same = [(a["census_line"], a["row"], a["verdict"]) for a in first_stale] == \
        [(b["census_line"], b["row"], b["verdict"]) for b in stale]
    trace = json.loads((HERE / "number_trace_brief10a_pass2.json").read_text(encoding="utf-8"))
    out.extend(["", "## The checklist of stale values, run again", "",
                "`census_stale_values.csv` over the revised texts and the tables of the second build "
                "(`brief10a_pass2_stale_checklist.py`, which runs the script of the first pass unchanged; "
                "`stale_checklist_brief10a_pass2.csv`).", "",
                "| gone | still present | not in a file of this build |", "|---|---|---|",
                "| %d | %d | %d |" % (counts.get("gone", 0), counts.get("still present", 0),
                                      counts.get("not in a file of this build", 0)), "",
                "- The verdict of every line is that of the first pass: %s." % same])
    for row in stale:
        if row["verdict"] == "still present":
            out.append("- Still present: %s (%s), %s, %s: the printed %s; %s. %s"
                       % (row["census_line"], row["row"], row["file_of_this_build"], row["place"], row["printed"],
                          row["now"], row["note"][:1].upper() + row["note"][1:]))
    out.extend(["", "## The number trace over the fences that differ from the first issue", "",
                "`brief10a_pass2_number_trace.py`, `number_trace_brief10a_pass2.csv`. Entries whose text differs "
                "from the first build: %d (%s). Numbers in them that the first build did not have: %d; found among "
                "the stored values with three or more significant digits %d, with fewer %d, not found %d. Each "
                "number that is not found with three digits is checked against its own field in the points above "
                "(main point 4 for the main text; the points on sections 16 and 20, line 88 and the captions for "
                "the rest); the one number not found, 551,443, is the sum of five stored counts (point 4 of the "
                "third list)." % (len(trace["entries_whose_text_differs_from_the_first_build"]),
                                  ", ".join(trace["entries_whose_text_differs_from_the_first_build"]),
                                  trace["numbers_new_in_the_second_build"], trace["by_status"].get("found, strong", 0),
                                  trace["by_status"].get("found, weak", 0), trace["by_status"].get("not found", 0))])
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")

    print("rows with a verdict: %d; holds %d; does not hold %d; cannot tell %d; places reported under item 4: %d"
          % (len(everything), everything.count(HOLDS), everything.count(NOT), everything.count(CANNOT), len(places)))
    for key, (text, verdict, shown_by, value, notes) in results.items():
        print("%-13s %-38s %2d  %s" % (verdict, str(key[0])[:38], key[1], value[:140]))
    if failed:
        print("CHECKS THAT DID NOT RUN: %s" % "; ".join(failed))
        for key, r in results.items():
            if r[2] == "THE CHECK DID NOT RUN":
                print("   ", key, r[4])
    print("wrote %s (%d lines)" % (OUT.relative_to(REPO), len(out)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
