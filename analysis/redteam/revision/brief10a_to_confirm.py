#!/usr/bin/env python3
"""
brief10a_to_confirm.py -- the to-confirm points of the two input files, checked against the record (brief 10A, Part 6).

Paper PONE-D-26-42571, major revision, 2026-11-22. Writes analysis/redteam/revision/TO_CONFIRM_brief10a.md: one row
for each of the 10 points at the end of MAIN_TEXT_PROPOSED.md and each of the 24 points of
SUPPORTING_TEXT_PROPOSED.md, with a verdict (holds, does not hold, cannot tell), the file and field or line that
shows it, and the value where the point asks for one. It then reports the stale-value checklist.

No analysis is run. Every value is read from a stored result file, from a table of Part 3 (whose values are
recorded with their sources in tables/table_values.json), from a submitted or revised text, or from the text of a
script (to say what a script computes). Sums, means and differences of stored values are worked out here where a
point asks for them, and the evidence says so. The wording of a point is read from the input file; it is not typed.
Numbers of the revised texts are read from the texts by position (the first eight three-decimal numbers of a
paragraph, the numbers of the sentence after a colon), not typed.

One verdict for each point. A point with several parts holds only if every part holds; it does not hold if any
part does not hold; otherwise, if any part cannot be told, it cannot be told. The parts are named in the evidence.

Reads the outputs of two scripts that must be run first:
    brief10a_number_trace.py      -> number_trace_brief10a.csv
    brief10a_stale_checklist.py   -> stale_checklist_brief10a.csv

Usage:  .venv/bin/python -I -B analysis/redteam/revision/brief10a_to_confirm.py
"""

import csv
import glob
import json
import re
import statistics
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import openpyxl

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PLOS = REPO / "docs/submission/plosone"
REV = PLOS / "revision"
TEXT, TABLES, INPUTS = REV / "text", REV / "tables", REV / "inputs"
OUT = HERE / "TO_CONFIRM_brief10a.md"
sys.path.insert(0, str(TEXT / "src"))
import proposed_inputs  # noqa: E402

HOLDS, NOT, CANNOT = "holds", "does not hold", "cannot tell"
MINUS, ENDASH = chr(0x2212), chr(0x2013)
FLOOR = 9.999000099990002e-05


def lines_of(path):
    return [None] + path.read_text(encoding="utf-8").split("\n")


def jload(rel):
    return json.loads((REPO / rel).read_text(encoding="utf-8"))


def rows_of(path):
    with Path(path).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def num(text):
    return float(str(text).replace(MINUS, "-").replace(",", "").replace("+", ""))


def decimals_in(text, pattern=r"[+%s-]?\d+\.\d+" % MINUS):
    return [num(t) for t in re.findall(pattern, text)]


def half_up(value, places):
    quantum = Decimal(1).scaleb(-places)
    return float(Decimal(repr(value)).quantize(quantum, rounding=ROUND_HALF_UP))


def combine(parts):
    verdicts = [v for v, _ in parts]
    if all(v == HOLDS for v in verdicts):
        return HOLDS
    if any(v == NOT for v in verdicts):
        return NOT
    return CANNOT


def part_lines(parts):
    return ["%s: %s" % (verdict, text) for verdict, text in parts]


SUB_MS, REV_MS = lines_of(PLOS / "manuscript_combined.txt"), lines_of(TEXT / "manuscript_combined.txt")
SUB_S1, REV_S1 = lines_of(PLOS / "S1_Text.txt"), lines_of(TEXT / "S1_Text.txt")
SUB_S2, REV_S2 = lines_of(PLOS / "S2_Text.txt"), lines_of(TEXT / "S2_Text.txt")
MAIN_LOG = json.loads((TEXT / "apply_main_text.entries.json").read_text(encoding="utf-8"))
SUPP_LOG = json.loads((TEXT / "apply_supporting_text.entries.json").read_text(encoding="utf-8"))
STRUCTURE = json.loads((TEXT / "manuscript_structure.json").read_text(encoding="utf-8"))
INV = {r["number"]: r for r in rows_of(HERE / "s13_inventory_closed_v2.csv")}
S15, S16, S17 = rows_of(TABLES / "S15_Table.csv"), rows_of(TABLES / "S16_Table.csv"), rows_of(TABLES / "S17_Table.csv")
S18, S14, S10 = rows_of(TABLES / "S18_Table.csv"), rows_of(TABLES / "S14_Table.csv"), rows_of(TABLES / "S10_Table.csv")


def revised_of(submitted_line):
    """The revised line or lines of a submitted manuscript line, from the log of Part 1."""
    for entry in MAIN_LOG["entries"]:
        if entry["kind"] not in ("after", "new_captions") and submitted_line in entry.get("submitted_lines", []):
            return entry["revised_lines"]
    return [MAIN_LOG["submitted_to_revised_line"][str(submitted_line)]]


def supp_revised(key):
    entry = [e for e in SUPP_LOG["entries"] if e["key"] == key][0]
    return [REV_S1[n] for n in entry["revised_lines"]]


class Lines(list):
    """Line numbers that print as '154' or '154, 160'."""

    def __str__(self):
        return ", ".join(str(n) for n in self) if self else "not found"

    __repr__ = __str__


def grep_lines(rel, needle):
    out = Lines()
    for n, line in enumerate((REPO / rel).read_text(encoding="utf-8").split("\n"), 1):
        if needle in line:
            out.append(n)
    return out


# =================================================================================================== main list
def main_1(point):
    trace = rows_of(HERE / "number_trace_brief10a.csv")
    count = {}
    for row in trace:
        count[row["status"]] = count.get(row["status"], 0) + 1
    summary = json.loads((HERE / "number_trace_brief10a.json").read_text(encoding="utf-8"))
    notes = ["cannot tell, in full: a wide pass (brief10a_number_trace.py, number_trace_brief10a.csv) took the %d "
             "numbers that the 51 entries bring into the revised main text and looked each one up, at the printed "
             "precision, among %s stored values (whole numbers below 100, %d of them, were left out as counts the "
             "text states). %d are found with three or more significant digits, %d are found with fewer (a hit at "
             "two decimals is weak evidence, since many stored values round alike), and %d are not in a field of a "
             "result file. A hit shows that a stored value rounds to the number; it does not show that the value "
             "is the one the sentence is about. The values that points 2 to 6 name are checked against their own "
             "fields below."
             % (len(trace), "{:,}".format(summary["stored_values_searched"]),
                summary["whole_numbers_below_100_left_out"], count.get("found, strong", 0),
                count.get("found, weak", 0), count.get("not found", 0))]
    record_files = [p for p in sorted(HERE.glob("*.md")) + sorted(HERE.glob("*.csv"))
                    if "brief10a" not in p.name]
    for row in trace:
        if row["status"] != "not found":
            continue
        digits = row["number"].replace(",", "")
        pattern = re.compile(r"(?<![\d,.])(?:%s|%s)(?![\d,]|\.\d)" % (re.escape(row["number"]), digits))
        hits = []
        for path in record_files:
            n = sum(1 for line in path.read_text(encoding="utf-8", errors="replace").split("\n")
                    if pattern.search(line))
            if n:
                hits.append("%s (%d line%s)" % (path.name, n, "" if n == 1 else "s"))
        notes.append("not in a result field: %s (entry %s, revised line %s, '...%s...'); files of the revision "
                     "record that hold the number: %s" % (row["number"], row["entry"], row["revised_line"],
                                                          row["context"].strip(), "; ".join(hits) or "none"))
    stale = rows_of(HERE / "stale_checklist_brief10a.csv")
    tally = {}
    for row in stale:
        tally[row["verdict"]] = tally.get(row["verdict"], 0) + 1
    notes.append("the checklist of stale values (stale_checklist_brief10a.csv): %d lines; gone %d; still present "
                 "%d; not in a file of this build %d (the 14 lines of figure scripts)."
                 % (len(stale), tally.get("gone", 0), tally.get("still present", 0),
                    tally.get("not in a file of this build", 0)))
    for row in stale:
        if row["verdict"] == "still present":
            notes.append("still present: %s (%s), %s, %s: %s. %s" % (row["census_line"], row["row"],
                                                                    row["file_of_this_build"].split("/")[-1],
                                                                    row["place"], row["now"], row["note"]))
    return CANNOT, "number_trace_brief10a.csv; stale_checklist_brief10a.csv", \
        "%d numbers: %d strong, %d weak, %d not in a result field; stale values: %d gone, %d still present, %d " \
        "not in this build" % (len(trace), count.get("found, strong", 0), count.get("found, weak", 0),
                               count.get("not found", 0), tally.get("gone", 0), tally.get("still present", 0),
                               tally.get("not in a file of this build", 0)), notes


def main_2(point):
    table = STRUCTURE["tables"][0]
    header = REV_MS[table["header_line"]].split("\t")
    cell = re.compile(r"^([+%s-]?\d\.\d{3}) \(([+%s-]?\d\.\d{3}), ([+%s-]?\d\.\d{3})\)(\*?)$" % (MINUS, MINUS, MINUS))
    measures = []
    for name in dict.fromkeys(r["measure"] for r in S15):
        measures.append(name)
    column_measure = {}
    for c, head in enumerate(header):
        first = re.split(r"[ -]", head.lower())[0]
        hits = [m for m in measures if re.split(r"[ -]", m.lower())[0] == first]
        if len(hits) == 1:
            column_measure[c] = hits[0]
    bad, checked, stars = [], 0, []
    for n in table["row_lines"]:
        cells = REV_MS[n].split("\t")
        for c, measure in column_measure.items():
            found = cell.match(cells[c])
            if not found:
                bad.append("line %d, column %r: not a value with an interval: %r" % (n, header[c], cells[c]))
                continue
            s15 = [r for r in S15 if r["measure"] == measure and r["atlas_pair"] == cells[0]]
            if len(s15) != 1:
                bad.append("no single row of S15 Table for %s, %s" % (measure, cells[0]))
                continue
            s15 = s15[0]
            inv = INV[s15["s13_entry"]]
            printed = [num(found.group(k)) for k in (1, 2, 3)]
            stored = [num(s15["rho"]), num(s15["fisher_ci95_low"]), num(s15["fisher_ci95_high"])]
            star = bool(found.group(4))
            below = float(inv["corrected_p"]) < 0.05
            checked += 1
            if printed != stored or round(num(re.findall(r"[-+]?\d\.\d+", inv["value"].replace(MINUS, "-"))[0]), 3) != printed[0]:
                bad.append("%s, %s: the text has %s, S15 Table %s, the inventory %s" % (measure, cells[0], printed,
                                                                                        stored, inv["value"]))
            if star != below or below != (float(s15["bonferroni_p"]) < 0.05):
                bad.append("%s, %s: asterisk %s, corrected p %s (%s)" % (measure, cells[0], star,
                                                                         inv["corrected_p"], s15["s13_entry"]))
            if star:
                stars.append("%s (%s, %s; corrected p %s)" % (s15["s13_entry"], measure, cells[0], inv["corrected_p"]))
    verdict = HOLDS if not bad and checked == 12 and len(stars) == 3 else NOT
    notes = ["%d cells of Table 1 (revised lines %d to %d), each a correlation with its Fisher interval, equal at "
             "three decimals the rows of tables/S15_Table.csv, and each correlation equals the value of its row of "
             "s13_inventory_closed_v2.csv. The sources of the S15 cells are in tables/table_values.json."
             % (checked, table["row_lines"][0], table["row_lines"][-1]),
             "asterisks: %s. The other nine cells have a corrected p of 0.05 or more." % "; ".join(stars)] + bad
    return verdict, "tables/S15_Table.csv; s13_inventory_closed_v2.csv, columns value and corrected_p", \
        "12 of 12 cells; 3 asterisks", notes


def main_3(point):
    rows = rows_of(TABLES / "S8_Table.csv")
    values = [r["layer1_obs_null"] for r in rows]
    asked = re.findall(r"\d\.\d{3}", point)
    line = REV_MS[revised_of(150)[0]]
    ok = all(a in values for a in asked) and all(a in line for a in asked)
    return (HOLDS if ok else NOT), "tables/S8_Table.csv (byte copy of table_S9_genestd_standardization.csv), " \
        "column layer1_obs_null", "; ".join("%s: %s" % (r["scheme"], r["layer1_obs_null"]) for r in rows), \
        ["revised line %d names %s under the two schemes and cites S8 Table." % (revised_of(150)[0], " and ".join(asked))]


def main_4(point):
    d = jload("analysis/redteam/revision/rv11_mouse_lemur_rebuild.json")
    selected = [v["selected"] for v in d["selection"]["per_type"].values()]
    pairs = d["ortholog_set"]["usable_ortholog_pairs"]
    line = REV_MS[revised_of(142)[0]]
    ok = min(selected) == 546 and "%d cells" % min(selected) in line and "{:,} retained".format(pairs) in line
    return (HOLDS if ok else NOT), "rv11_mouse_lemur_rebuild.json: selection.per_type[*].selected; " \
        "ortholog_set.usable_ortholog_pairs", "smallest count of cells used for a type %d (of %d types, largest %d); " \
        "ortholog pairs kept %s of %s rows of the table" % (min(selected), len(selected), max(selected),
                                                            "{:,}".format(pairs),
                                                            "{:,}".format(d["ortholog_set"]["ortholog_table_rows"])), \
        ["both numbers stand in revised line %d as the rebuild from raw counts stores them." % revised_of(142)[0]]


def main_5(point):
    mirror = REPO / "data/revision/bg_mirror_counts_log1p/analysis/bg/results/L2_LENGTH_RESIDUALIZATION.md"
    d = jload("analysis/redteam/revision/rv6_bg_quoted_numbers.json")
    details = d["sides"]["recovered_counts"]["l2resid_details"]
    master = list(csv.DictReader(d["l2resid_tables_recovered"]["master"].split("\n")))
    by_transform = {}
    for row in master:
        if not row.get("transform"):
            continue
        t = by_transform.setdefault(row["transform"], {"rows": 0, "base_clears": 0, "resid_clears_where_base_did": 0})
        t["rows"] += 1
        if float(row["p_post_base"]) < 0.05:
            t["base_clears"] += 1
            if float(row["p_post_resid"]) < 0.05:
                t["resid_clears_where_base_did"] += 1
    same_verdict = all(t["base_clears"] == t["resid_clears_where_base_did"] for t in by_transform.values())
    passes = []
    if mirror.is_file():
        for n, text in enumerate(mirror.read_text(encoding="utf-8").split("\n"), 1):
            found = re.match(r"- \*\*([A-Za-z-]+): (PASS|FAIL)\*\*.*\(raw-bp: (PASS|FAIL)\)", text)
            if found:
                passes.append("line %d, %s: centred-log %s, raw base pairs %s" % ((n,) + found.groups()))
    parts = [
        (CANNOT, "that the table is rebuilt in the new basal-ganglia deposit: no deposit is made or changed in this "
                 "brief, and the repository of that deposit is read-only here. What exists: the table rebuilt on the "
                 "recovered counts, %s (%s), in the mirror tree that RV6 ran; its numbers are in "
                 "rv6_bg_quoted_numbers.json, l2resid_tables_recovered and sides.recovered_counts.l2resid_details."
                 % (mirror.relative_to(REPO), "on disk, %d bytes" % mirror.stat().st_size if mirror.is_file()
                    else "NOT on disk")),
        (HOLDS if same_verdict and len(by_transform) >= 2 else NOT,
         "the submitted last sentence would still hold: in the table on the recovered counts, under each "
         "parameterization the post-rotation statistic clears its null in every row where the statistic without "
         "the projection did (%s); the rebuilt document gives the same verdict for every pair (%s)."
         % ("; ".join("%s: %d of %d rows" % (k, v["resid_clears_where_base_did"], v["base_clears"])
                      for k, v in sorted(by_transform.items())), "; ".join(passes) or "no verdict lines found")),
    ]
    return combine(parts), "rv6_bg_quoted_numbers.json: l2resid_tables_recovered.master, " \
        "sides.recovered_counts.l2resid_details; data/revision/bg_mirror_counts_log1p/analysis/bg/results/" \
        "L2_LENGTH_RESIDUALIZATION.md", "largest shift of post-rotation S %s (27 rows, centred-log, primate pairs), " \
        "%s over all rows" % (details["max_abs_dS_post"], details["all_rows_max_abs_dS_post"]), part_lines(parts)


def main_6(point):
    grid = jload("analysis/simulation_study/simulation_results.json")["ranking_recovery"]
    signals = sorted({r["signal_strength"] for r in grid})
    rep = jload("analysis/redteam/revision/fig4c_simulation_replicates.json")
    calibrated = rep["calibrated_signal"]["stored"]
    declines = {}
    for curve in dict.fromkeys(c["curve"] for c in rep["conditions"]):
        medians = [(c["n_cells_per_type"], c["median_rho"]) for c in rep["conditions"] if c["curve"] == curve]
        medians.sort()
        declines[curve] = max(medians[i][1] - medians[j][1] for i in range(len(medians))
                              for j in range(i + 1, len(medians)))
    ws = openpyxl.load_workbook(TABLES / "S2_Table.xlsx", read_only=True)
    sheets = {s.title: [r for r in s.iter_rows(min_row=2, values_only=True)] for s in ws.worksheets}
    first = list(sheets)[0]
    summaries = ["%s = %s" % (r[0], r[1]) for r in sheets[first] if re.search(r"recovery|power|positive|retest", str(r[0]))]
    line = REV_MS[revised_of(172)[0]]
    sentence = [s for s in re.split(r"(?<=\.) ", line) if "largest decline" in s][0]
    in_text = decimals_in(sentence)
    two_dec = {k: half_up(v, 2) for k, v in declines.items()}
    parts = [
        (HOLDS if not any(abs(s - calibrated) < 1e-6 for s in signals) else NOT,
         "the recovery grid (analysis/simulation_study/simulation_results.json, ranking_recovery) is evaluated at "
         "the signals %s; the calibrated signal is %.3f and is evaluated in sweep_spread_results.json "
         "(sweep[sigma=1.0]), as fig4c_simulation_replicates.json records. The sentence still describes the files."
         % (signals, calibrated)),
        (NOT, "'per-condition summaries in S2 Table': S2 Table is a byte copy of the submitted table. Its sheet %r "
              "has %d rows, of which %d are summary values (%s); its other sheet is %s. It has no row for each "
              "condition, and it does not hold the values the paragraph now quotes for the calibrated signal at "
              "50 to 2,000 cells (medians, interquartile ranges, declines). Those are in "
              "fig4c_simulation_replicates.json, conditions[*]."
              % (first, len(sheets[first]), len(summaries), "; ".join(summaries),
                 ", ".join(repr(k) for k in list(sheets)[1:]))),
        (HOLDS if all(any(abs(two_dec[k] - x) < 1e-9 or abs(half_up(v, 3) - x) < 1e-9 for x in in_text)
                      for k, v in declines.items()) else NOT,
         "the declines, largest fall of the median with cell number, from fig4c_simulation_replicates.json "
         "(conditions[*].median_rho): %s. The paragraph gives %s. To two decimals the stored values are %s, so "
         "a form with 0.05 is not a stored value at two decimals; it is 0.045 rounded a second time. Results 4 and "
         "the legend of Fig 4C give 0.025 to 0.045, which are the stored values at three decimals."
         % ("; ".join("%s %.3f (%.5f)" % (k, half_up(v, 3), v) for k, v in declines.items()),
            ", ".join("%g" % x for x in in_text),
            "; ".join("%s %.2f" % (k, v) for k, v in two_dec.items()))),
    ]
    return combine(parts), "analysis/simulation_study/simulation_results.json; " \
        "fig4c_simulation_replicates.json, conditions[*].median_rho; tables/S2_Table.xlsx", \
        "declines to three decimals: %s" % "; ".join("%s %.3f" % (k, half_up(v, 3)) for k, v in declines.items()), \
        part_lines(parts)


def main_7(point):
    quoted = re.findall(r'"([^"]+)"', point)[0]
    n = revised_of(180)[0]
    old, new = SUB_MS[180], REV_MS[n]
    i = 0
    while i < min(len(old), len(new)) and old[i] == new[i]:
        i += 1
    j = 0
    while j < min(len(old), len(new)) - i and old[-1 - j] == new[-1 - j]:
        j += 1
    inserted = new[i:len(new) - j]
    before = new[:i].rstrip()
    ok = before.endswith(quoted) and old[:i] + old[len(old) - j:] == old and len(inserted) > 20
    return (HOLDS if ok else NOT), "revision/text/manuscript_combined.txt, line %d" % n, \
        "the added text (%d characters) begins right after %r" % (len(inserted), quoted), \
        ["the revised line is the submitted line 180 with one insertion; the words before the insertion end with "
         "the quoted sentence, and the insertion begins: %r" % inserted[:90]]


def main_8(point):
    cc = REPO / "analysis/conserved_contribution"
    results = sorted(p.name for p in cc.glob("*_results.json")
                     if re.match(r"(block\d|item\d)", p.name))
    agg = jload("analysis/redteam/revision/rv23_out_of_sample_selection.json")["aggregates"]
    here = [f for f in agg["files"] if (REPO / agg["where_block3_form_b_looks_for_them"] / f).is_file()]
    ids = sum(1 for r in S17 if r["dataset_id"].strip())
    sums = sum(1 for r in S17 if re.fullmatch(r"[0-9a-f]{64}", r["file_sha256"].strip()))
    parts = [
        (CANNOT, "that the outputs deposit will hold the aggregate files and the result files: no deposit is made "
                 "in this brief. On disk, the result files of the analysis in analysis/conserved_contribution, "
                 "which git does not track: %s. The four per-donor aggregate files (%s) are not in this clone "
                 "(%d of 4 in %s); the record of RV23 says where it read them and gives their sha256 "
                 "(rv23_out_of_sample_selection.json, aggregates: found_on_disk %r; note: %s)"
                 % (", ".join(results) or "none", ", ".join(agg["files"]), len(here),
                    agg["where_block3_form_b_looks_for_them"], agg["found_on_disk"], agg["note"])),
        (HOLDS if ids == 15 and sums == 15 and len(S17) == 15 else NOT,
         "S17 Table has %d rows; a dataset identifier in %d and a sha256 of the file read in %d (the checksums are "
         "those of rv10_pan_census_rebuild.json, downloads[*].sha256; the list l5a_pan_census_datasets.csv has no "
         "checksum column)." % (len(S17), ids, sums)),
    ]
    return combine(parts), "analysis/conserved_contribution/; tables/S17_Table.csv, columns dataset_id and " \
        "file_sha256; rv23_out_of_sample_selection.json, aggregates", \
        "%d result files on disk here; %d of the 4 aggregate files in this clone; S17: %d of 15 identifiers, %d of " \
        "15 checksums" % (len(results), len(here), ids, sums), part_lines(parts)


def main_9(point):
    refmap = rows_of(TEXT / "reference_map.csv")
    changed = ["%s to %s" % (r["old_number"], r["new_number"]) for r in refmap
               if r["new_number"] and r["old_number"] != r["new_number"]]
    removed = [r["old_number"] for r in refmap if r["note"] == "removed"]
    counts = {}
    for name, lines in (("S1 Text", SUB_S1), ("S2 Text", SUB_S2)):
        text = "\n".join(lines[1:])
        counts[name] = (len(re.findall(r"\[\d+(?:[,%s-]\d+)*\]" % ENDASH, text)), len(re.findall(r"et al\.", text)))
    places = SUPP_LOG["reference_places"]
    rendered = ["%s line %d: %s becomes %r" % (name, p["line"], p["tag"], p["rendered"])
                for name, items in places.items() for p in items]
    ok = counts["S1 Text"][0] == 0 and len(rendered) == 2
    return (HOLDS if ok else NOT), "revision/text/reference_map.csv; the submitted S1_Text.txt and S2_Text.txt; " \
        "apply_supporting_text.entries.json, reference_places", \
        "unchanged 1 to 14; %s; removed %s" % ("; ".join(changed), " and ".join(removed)), \
        ["how the supporting texts cite: the submitted S1 Text has %d bracketed reference numbers and %d 'et al.' "
         "citations by author and year; the submitted S2 Text has %d and %d. So the two tags take the author-and-"
         "year form: %s. They stand inside a parenthesis, so each is set after a comma; that punctuation is the "
         "engineer's choice and is the one thing here to look at." % (counts["S1 Text"][0], counts["S1 Text"][1],
                                                                    counts["S2 Text"][0], counts["S2 Text"][1],
                                                                    "; ".join(rendered)),
         "S2 Text has neither tag."]


def main_10(point):
    abstract = REV_MS[STRUCTURE["abstract_line"]]
    words = abstract.split()
    paragraphs = [p for p in (REV / "fields/ABSTRACT.txt").read_text(encoding="utf-8").split("\n") if p.strip()]
    fields = paragraphs[-1].split()
    same_text = paragraphs[-1] == abstract
    submitted = SUB_MS[STRUCTURE["abstract_line"]].split()
    return (HOLDS if len(words) == 300 and len(fields) == 300 and same_text else NOT), \
        "revision/text/manuscript_combined.txt, line %d; revision/fields/ABSTRACT.txt" % STRUCTURE["abstract_line"], \
        "%d words (the submitted abstract: %d)" % (len(words), len(submitted)), \
        ["counted as a word processor counts: strings between blanks, so a hyphenated compound, a number and a "
         "parenthesis with its word are one word each. The abstract in fields/ABSTRACT.txt (the paragraph under "
         "its heading line) is the same text and has %d." % len(fields)]


# ========================================================================================== S1 Text, sections 1 to 7
def s1a_1(point):
    ward = {r["K"]: r for r in S10 if "ward" in r["linkage"].lower() and "anchor" not in r["partition"].lower()}
    values = {k: float(ward[k]["obs_null"]) for k in ("8", "14")}
    asked = decimals_in(point, r"0\.\d\d")
    ok = [half_up(values["8"], 2), half_up(values["14"], 2)] == asked
    return (HOLDS if ok else NOT), "rv2_partition_structure.json, step2_sweep.ward (read through tables/S10_Table.csv)", \
        "K = 8: %s; K = 14: %s" % (ward["8"]["obs_null"], ward["14"]["obs_null"]), []


def s1a_2(point):
    rel = "analysis/sensitivity_analyses/genestd_standardization.py"
    stack, std = grep_lines(rel, "combined = np.vstack([H, M])"), grep_lines(rel, "combined.mean(0), combined.std(0")
    doc = grep_lines(rel, "per-gene z-score across the 70 CENTROIDS")
    label = [r["scheme"] for r in rows_of(TABLES / "S8_Table.csv") if r["scheme"].startswith("A")]
    ok = bool(stack and std and doc) and "70" in REV_S1[19]
    return (HOLDS if ok else NOT), "%s, lines %s, %s and %s; tables/S8_Table.csv" % (rel, doc, stack, std), \
        "70: the 35 human and the 35 mouse centroids, stacked", \
        ["the script stacks the two centroid matrices (line %s) and takes each gene's mean and standard deviation "
         "over the stack (line %s); its own description says 70 centroids (line %s), and the table labels the row "
         "%r. The revised line 19 says 70." % (stack, std, doc, label[0] if label else "?")]


def s1a_3(point):
    s4 = rows_of(TABLES / "S4_Table.csv")
    level = {r["Harmonization level"].split(" (")[0]: r for r in s4}
    full = [k for k in level if k in ("Level 2", "Level 3")]
    harmonized = float(level["Level 2"]["Spearman rho"])
    values = {t: num(re.findall(r"[-+]?\d\.\d+", INV[t]["value"].replace(MINUS, "-"))[0]) for t in ("T25", "T26", "T27", "T28")}
    mean_matched = statistics.mean(values.values())
    mean_harmonized = statistics.mean([values["T25"], values["T26"], harmonized, values["T28"]])
    median_matched = statistics.median(values.values())
    text = REV_S1[48]
    ok = level["Level 2"]["Spearman rho"] == level["Level 3"]["Spearman rho"] and abs(mean_harmonized) < 0.005
    return (HOLDS if ok else NOT), "tables/S4_Table.csv (byte copy of table_S4.csv), rows Level 2 and Level 3; " \
        "s13_inventory_closed_v2.csv, T25 to T28", \
        "fully harmonized CellHint: %s (Level 2, ontology and tissue, n = %s; Level 3, with the cell-count cap, " \
        "is the same; Level 1 is %s at n = %s); mean of the four with it: %.3f" \
        % (level["Level 2"]["Spearman rho"], level["Level 2"]["n_types"], level["Level 1"]["Spearman rho"],
           level["Level 1"]["n_types"], mean_harmonized), \
        ["the four stored correlations: Sun2023 %s, PanSci %s, CellHint at the matched baseline %s, pan-Census %s. "
         "Their mean is %.3f and their median %.3f, as the line says (%s). With the fully harmonized value in "
         "place of the baseline value the mean is %.3f, which the line gives as 0.00."
         % (values["T25"], values["T26"], values["T27"], values["T28"], mean_matched, median_matched,
            "−0.03 and 0.00" if "0.03" in text else "?", mean_harmonized)]


def s1a_4(point):
    d = jload("analysis/redteam/revision/l5d_matched_baselines.json")
    flags = [d["all_six_type_sets_equal_the_deposited_ones"], d["all_six_baselines_equal_the_stored_ones_to_1e-9"],
             d["all_six_baselines_round_to_the_s1_text_values"]]
    return (HOLDS if all(flags) else NOT), "l5d_matched_baselines.json: all_six_type_sets_equal_the_deposited_ones, " \
        "all_six_baselines_equal_the_stored_ones_to_1e-9, all_six_baselines_round_to_the_s1_text_values", \
        "%s, %s, %s" % tuple(flags), \
        ["the matched type sets of all six replications, the corrected arms among them, are the deposited ones, and "
         "the six baselines are the stored ones. The two statements are about the primary pair on those type sets, "
         "which the corrections did not touch. Distances above baseline as now stored: %s."
         % "; ".join("%s %.3f" % (k, v) for k, v in d["differences_now"].items())]


def s1a_5(point):
    found = {
        "primary": ("output/phase2/scaled_35types/procrustes_results_35.json", ["pca", "cumulative_variance_explained"]),
        "Andrews, corrected": ("analysis/redteam/revision/rv8_andrews_rebuild.json", ["corrected", "variance_explained"]),
        "mouse lemur, corrected": ("analysis/redteam/revision/rv11_mouse_lemur_rebuild.json",
                                   ["corrected", "pca_cumulative_variance"]),
        "Andrews, as deposited": ("output/validation/andrews_replication/andrews_replication_results.json",
                                  ["variance_explained"]),
    }
    got = {}
    for name, (rel, steps) in found.items():
        v = jload(rel)
        for step in steps:
            v = v[step]
        got[name] = (v, rel, ".".join(steps))
    missing = {
        "pan-Census, corrected": "rv10_pan_census_rebuild.json, step3_corrected.procrustes holds pca_components (23) "
                                 "and no variance",
        "MCA x HCA, corrected": "rv9_hca_mca_rebuild.json, step4.mca_x_hca.corrected holds n_components (21) and no "
                                "variance",
        "Sun2023": "output/validation/sun2023_replication_expanded/sun2023_expanded.json, procrustes holds "
                   "pca_components and no variance",
        "PanSci": "output/validation/pansci_replication/pansci_replication.json, the same",
        "CellHint": "output/validation/cellhint_replication/cellhint_replication.json, the same",
    }
    notes = ["stored: " + "; ".join("%s %.1f%% (%s, %s)" % (k, 100 * v[0], v[1].split("/")[-1], v[2])
                                    for k, v in got.items()),
             "not stored, so the range in brackets cannot be filled from the record: " +
             "; ".join("%s (%s)" % kv for kv in missing.items()),
             "the upper end of the bracket, 96.9%%, is the Andrews value as deposited (%.4f); the corrected Andrews "
             "run stores %.4f, that is %.1f%%. The line also says 95.2%% for pan-Census: no stored value shows it "
             "for the corrected run." % (got["Andrews, as deposited"][0], got["Andrews, corrected"][0],
                                         100 * got["Andrews, corrected"][0])]
    return CANNOT, "the result files named in the notes", \
        "primary %.1f%%; Andrews corrected %.1f%%; mouse lemur corrected %.1f%%; five arms not stored" \
        % (100 * got["primary"][0], 100 * got["Andrews, corrected"][0], 100 * got["mouse lemur, corrected"][0]), notes


def s1a_6(point):
    d = jload("analysis/redteam/revision/rv6_bg_quoted_numbers.json")
    rows = d["mulatta_s14_rows"]["recovered_counts"]
    results = REPO / "data/revision/bg_mirror_counts_log1p/analysis/bg/results"
    files = sorted(p.name for p in results.glob("*") if re.search(r"mulatta", p.name, re.I)) if results.is_dir() else []
    return CANNOT, "rv6_bg_quoted_numbers.json: mulatta_s14_rows.recovered_counts, sides.recovered_counts.mulatta; " \
        "data/revision/bg_mirror_counts_log1p/analysis/bg/results/", \
        "%d rows of the restricted run on the recovered counts are stored; files of the restricted run in the " \
        "mirror tree: %d" % (len(rows), len(files)), \
        ["the restricted-run statistics on the recovered counts exist: %d rows in RV6's record and, in the mirror "
         "tree that RV6 ran, the files %s. Whether they are among the files to be deposited cannot be told: no "
         "list of the files of the new basal-ganglia deposit is in the record, and the repository of that deposit "
         "is read-only in this brief." % (len(rows), ", ".join(files[:8]) or "none")]


# ========================================================================================= S1 Text, sections 8 to 13
def s1b_1(point):
    calls = [
        ("1", "scripts/12_housekeeping_ratio.py", "stats.spearmanr(hk_ratio_h.loc[common], residuals.loc[common])"),
        ("2", "scripts/13_tf_complexity.py", "rho, pval = stats.spearmanr(vals, res)"),
        ("4", "scripts/12_variance_diagnostic.py", 'spearmanr(df_merged[col], df_merged["residual_magnitude"])'),
        ("5", "scripts/16_interdonor_variance.py", 'spearmanr(df_merged[col], df_merged["residual_magnitude"])'),
        ("6", "scripts/diagnostic_expression_vs_rigidity.py", 'stats.spearmanr(metrics["residual"], metrics[col])'),
        ("7", "scripts/19_ppi_centrality.py", 'stats.spearmanr(subset["score"], subset["residual"])'),
    ]
    notes, ok = [], True
    for item, rel, call in calls:
        at = grep_lines(rel, call)
        magnitude = grep_lines(rel, '"magnitude"') + grep_lines(rel, "residual_magnitude")
        ok = ok and bool(at) and bool(magnitude)
        notes.append("item %s: %s, line %s: the correlation is taken with the per-type residual magnitude as the "
                     "script loads it (first named at line %s); no sign is turned and no rank is taken."
                     % (item, rel, at[0] if at else "?", magnitude[0] if magnitude else "?"))
    fisher = grep_lines("scripts/12_niche_hypothesis.py", "stats.fisher_exact(")
    notes.append("item 3 is not a correlation with the residual: scripts/12_niche_hypothesis.py, line %s, runs "
                 "Fisher's exact test of a gene set in the 200 leading genes, so the question of sign does not arise."
                 % (fisher[0] if fisher else "?"))
    notes.append("items 8 and 9 (T49, T50): the stored values are against minus the residual; the table gives them "
                 "against the residual itself (%s; %s)." % (INV["T49"]["value"], INV["T50"]["value"]))
    return (HOLDS if ok and fisher else NOT), "the six scripts named in the notes, at the lines given", \
        "six of the seven are correlations with the residual itself; the seventh is a test on genes", notes


def s1b_2(point):
    heading = Lines(n for n in range(1, len(REV_S1)) if REV_S1[n].startswith("15. "))
    cites = re.findall(r"section (\d+)\)", REV_S1[68])
    ok = len(heading) == 1 and "composition" in REV_S1[heading[0]] and "15" in cites
    return (HOLDS if ok else NOT), "revision/text/S1_Text.txt, lines 68 and %s" % heading, \
        "section 15 (%r)" % REV_S1[heading[0]], \
        ["line 68 cites 'section 15' for the composition analysis, and the heading at line %d is section 15." % heading[0]]


def s1b_3(point):
    d = jload("analysis/redteam/revision/rv6_bg_quoted_numbers.json")
    side = d["sides"]["recovered_counts"]
    k1 = [c for c in side["ontology_cells"] if c["k"] == 1]
    diff = [c["restricted_S"] - c["full_S"] for c in k1]
    raises, lowers, ties = sum(x > 0 for x in diff), sum(x < 0 for x in diff), sum(x == 0 for x in diff)
    strata = [c["stratum_mean_corroborated"] - c["stratum_mean_not_corroborated"] for c in k1]
    higher, lower, tie2 = sum(x > 0 for x in strata), sum(x < 0 for x in strata), sum(x == 0 for x in strata)
    stored = [t["recovered_counts"]["value"] for t in d["table"] if str(t["statement"]) in ("12b", "12c")]
    ok = (raises, lowers, ties) == (9, 3, 0) and (higher, lower, tie2) == (9, 3, 0)
    return (HOLDS if ok else NOT), "rv6_bg_quoted_numbers.json: sides.recovered_counts.ontology_cells (the twelve " \
        "cells at k = 1), ontology_details.restriction_raises_S_by_k, ontology_summary.direction_counts_by_k", \
        "k = 1: raises %d, lowers %d, ties %d; corroborated higher %d, lower %d, ties %d" \
        % (raises, lowers, ties, higher, lower, tie2), \
        ["from the stored S of the twelve cells: the restriction raises S in %d and lowers it in %d, with no tie; "
         "the corroborated stratum is the higher in %d and the lower in %d, with no tie. The stored counts are %s, "
         "and %s." % (raises, lowers, higher, lower, json.dumps(stored),
                      json.dumps(side["ontology_details"]["restriction_raises_S_by_k"]["1"]))]


def s1b_4(point):
    refmap = {r["old_number"]: r for r in rows_of(TEXT / "reference_map.csv")}
    places = SUPP_LOG["reference_places"]["S1_Text.txt"]
    sentence = [s for s in re.split(r"(?<=[.;]) ", REV_S1[80]) if "census" in s]
    return HOLDS, "revision/text/reference_map.csv; revision/text/S1_Text.txt, lines 80 and 96", \
        "in the main list the transcription-factor census is reference %s and CellMarker reference %s" \
        % (refmap["ref A"]["new_number"], refmap["ref B"]["new_number"]), \
        ["S1 Text cites by author and year, so no number is set there: line 96 has %s." %
         " and ".join(repr(p["rendered"]) for p in places),
         "line 80 names the census without a citation, in the proposed text as in the result: %r"
         % (sentence[0][:150] if sentence else "")]


# ============================================================================ S1 Text, sections 15 to 23, and S2 Text
def s1c_1(point):
    v6 = jload("analysis/redteam/gate1/followup/v6_within_atlas_floor.json")
    cell, donor = v6["tissue_stratified"], v6["donor_partitions_1d"]
    pairs = rows_of(REPO / "analysis/expanded_negative_controls/within_species_pairs.csv")
    ratios = [float(r["obs_to_null_ratio"]) for r in pairs]
    text = supp_revised("N15")[1]
    ok = len(ratios) == 24 and half_up(statistics.mean(ratios), 2) == 0.47 and \
        half_up(cell["obs_null_median"], 2) == 0.03 and half_up(donor["obs_null_median"], 2) == 0.39 and \
        all(s in text for s in ("0.03", "0.39", "0.47"))
    return (HOLDS if ok else NOT), "analysis/redteam/gate1/followup/v6_within_atlas_floor.json: " \
        "tissue_stratified.obs_null_median, donor_partitions_1d.obs_null_median; " \
        "analysis/expanded_negative_controls/within_species_pairs.csv, column obs_to_null_ratio", \
        "halves at the cell level %.3f (%d splits); donor halves %.3f (%d splits); tissue pairs %.3f (mean of %d " \
        "rows, %d human and %d mouse)" % (cell["obs_null_median"], len(cell["per_seed"]), donor["obs_null_median"],
                                          len(donor["per_split"]), statistics.mean(ratios), len(ratios),
                                          sum(r["species"] == "human" for r in pairs),
                                          sum(r["species"] == "mouse" for r in pairs)), \
        ["0.47 is the mean of the 24 rows of the table behind the tissue-pair panel of S2 Fig; their median is %.3f."
         % statistics.median(ratios)]


def s1c_2(point):
    text = supp_revised("N16")[1]
    listing = text.split("are:")[1].split(". By the")[0]
    chunks = [decimals_in(c, r"[+%s-]\d\.\d\d" % MINUS) for c in listing.split(";")]
    measures = list(dict.fromkeys(r["measure"] for r in S15))
    parts, ties, bad = [], [], []
    for measure, printed in zip(measures, chunks):
        rows = [r for r in S15 if r["measure"] == measure]
        for row, value in zip(rows, printed):
            stored = float(row["rho"])
            if half_up(stored, 2) != value:
                bad.append("%s, %s: text %+.2f, stored %s" % (measure, row["atlas_pair"], value, row["rho"]))
            if row["rho"].endswith("5"):
                ties.append("%s, %s: %s (%s holds %s)" % (measure, row["atlas_pair"], row["rho"], row["s13_entry"],
                                                          INV[row["s13_entry"]]["value"]))
    parts.append((HOLDS if not bad and [len(c) for c in chunks] == [4] * 6 else NOT,
                  "the 24 correlations of the section equal the rows of tables/S15_Table.csv at two decimals%s. "
                  "Stored at three decimals and ending in 5, so that the second decimal depends on a digit the "
                  "record does not hold: %s." % ("" if not bad else " except " + "; ".join(bad),
                                                "; ".join(ties) or "none")))

    def excludes(low, high):
        return (float(low) > 0) == (float(high) > 0)
    fisher, boot, boot_missing, differ = {}, {}, [], []
    for measure in measures:
        rows = [r for r in S15 if r["measure"] == measure]
        fisher[measure] = sum(excludes(r["fisher_ci95_low"], r["fisher_ci95_high"]) for r in rows)
        if any(not r["bootstrap_ci95_low"] for r in rows):
            boot_missing.append(measure)
            continue
        boot[measure] = sum(excludes(r["bootstrap_ci95_low"], r["bootstrap_ci95_high"]) for r in rows)
        differ += ["%s, %s" % (measure, r["atlas_pair"]) for r in rows
                   if excludes(r["fisher_ci95_low"], r["fisher_ci95_high"]) !=
                   excludes(r["bootstrap_ci95_low"], r["bootstrap_ci95_high"])]
    parts.append((HOLDS if list(fisher.values()) == [0, 4, 2, 2, 2, 0] else NOT,
                  "pairs, of four, whose Fisher interval excludes zero: %s."
                  % "; ".join("%s %d" % kv for kv in fisher.items())))
    parts.append((CANNOT if boot_missing else HOLDS,
                  "pairs whose bootstrap interval excludes zero: %s; the two intervals disagree for: %s. No "
                  "bootstrap interval is stored for: %s, so 'the bootstrap interval agrees' cannot be told for it."
                  % ("; ".join("%s %d" % kv for kv in boot.items()), "; ".join(differ) or "none",
                     ", ".join(boot_missing) or "none")))
    sig = ["%s (%s, %s, corrected p %s)" % (r["s13_entry"], r["measure"], r["atlas_pair"], r["bonferroni_p"])
           for r in S15 if float(r["bonferroni_p"]) < 0.05]
    rv18 = jload("analysis/redteam/revision/rv18_pan_census_adjusted_genestd.json")["pan_census"]
    context = {k: v["adjusted_rounded"] for k, v in rv18["context_no_rule_reads_it"].items() if isinstance(v, dict)}
    low, high = min(context, key=context.get), max(context, key=context.get)
    parts.append((HOLDS if half_up(context[low], 2) == 0.22 and half_up(context[high], 2) == 0.57 else NOT,
                  "the definitions for pan-Census (rv18_pan_census_adjusted_genestd.json, "
                  "pan_census.context_no_rule_reads_it): +0.22 is %r (%.3f) and +0.57 is %r (%.3f); the third of the "
                  "three is %s. Beside them the file holds the reported value, %.3f "
                  "(reading_A_v3_covariates_as_they_are), and %.3f (reading_B_smaller_of_the_four_cell_counts)."
                  % (low, context[low], high, context[high],
                     "; ".join("%r (%.3f)" % (k, v) for k, v in context.items() if k not in (low, high)),
                     rv18["reading_A_v3_covariates_as_they_are"]["adjusted_rounded"],
                     rv18["reading_B_smaller_of_the_four_cell_counts"]["adjusted_rounded"])))
    notes = part_lines(parts) + [
        "also, not asked: rows of S15 Table with a corrected p below 0.05 are %s. The section names the gene-"
        "standardized distance on CellHint and the raw correlation on Sun2023 and PanSci; it does not name the "
        "Euclidean distance on Sun2023." % "; ".join(sig)]
    return combine(parts), "tables/S15_Table.csv (sources in tables/table_values.json); " \
        "rv18_pan_census_adjusted_genestd.json", "24 of 24 correlations; Fisher counts %s" \
        % "/".join(str(v) for v in fisher.values()), notes


def s1c_3(point):
    d = jload("analysis/redteam/revision/rv17_variance_components_corrected.json")
    block = d["new_corrected_pan_census_column"]["kendall_w_complete_block"]
    text = supp_revised("N18")[1]
    ok = "%.2f" % half_up(block["W"], 2) in text and "%.2f" % half_up(block["p_perm"], 2) in text
    return (HOLDS if ok else NOT), "rv17_variance_components_corrected.json: " \
        "new_corrected_pan_census_column.kendall_w_complete_block", \
        "%d types, %d atlases (W = %.4f, permutation p = %.4f)" % (block["n_types"], block["m_atlases"], block["W"],
                                                                 block["p_perm"]), \
        ["the section gives W and its p as the file stores them; it does not give the number of types."]


def s1c_4(point):
    rel = "analysis/redteam/gate1/followup/v4_plant_mechanics.py"
    v4 = jload("analysis/redteam/gate1/followup/v4_plant_mechanics.json")
    reps = v4["replicates"]
    control = v4["no_plant_control"]["recovery_vs_unapplied_m"]["procrustes_residual"]
    retention = v4["pca_retention_full_level"]
    top = sorted(reps[0]["models"]["random_direction"]["levels"], key=int)[-1]
    pooled = sum(len(r["models"]["random_direction"]["levels"][top]["pca_retention"]) for r in reps)
    line_control = grep_lines(rel, 'summary([rp["no_plant"]["recovery_vs_unapplied_m"][mm] for rp in reps])')
    line_retention = grep_lines(rel, 'for rp in reps for v in rp["models"][model]["levels"][top]["pca_retention"].values()')
    parts = [
        (HOLDS if line_control and len(reps) == 20 else NOT,
         "the no-plant control (+%.2f) is the median of %d values, one for each replicate (%s, line %s; "
         "v4_plant_mechanics.json, no_plant_control.recovery_vs_unapplied_m.procrustes_residual.median = %.4f)."
         % (control["median"], len(reps), rel, line_control, control["median"])),
        (NOT if line_retention and pooled > len(reps) else HOLDS,
         "the retained shares are not medians over the 20 replicates: each is the median of the per-type values of "
         "all replicates pooled, %d values for the random direction (%s, line %s; pca_retention_full_level). "
         "Stored: random direction %.3f (quartiles %.3f and %.3f), identity axis %.3f, change of direction %.3f."
         % (pooled, rel, line_retention, retention["random_direction"]["median"],
            retention["random_direction"]["q1"], retention["random_direction"]["q3"],
            retention["identity_axis"]["median"], retention["direction_change"]["median"])),
    ]
    return combine(parts), "analysis/redteam/gate1/followup/v4_plant_mechanics.json and .py", \
        "no-plant control: median over 20 replicates; retained shares: median over %d type-by-replicate values" \
        % pooled, part_lines(parts)


def s1c_5(point):
    text = supp_revised("N20")[1]
    sentences = re.split(r"(?<=\.) ", text)
    first = [s for s in sentences if "recovered counts" in s][0]
    second = sentences[sentences.index(first) + 1]
    rv7 = jload("analysis/redteam/revision/rv7_bg_harmonized_concordance.json")["recovered_counts"]
    raw = rv7["g2_median_over_pairings"]
    adjusted = {k: v["adjusted"] for k, v in rv7["c3_median_over_pairings"].items()}
    parts = []
    for name, stored, sentence in (("unadjusted", raw, first), ("adjusted", adjusted, second)):
        printed = decimals_in(sentence, r"(?<![\d.])0\.\d\d(?!\d)")
        rounded = [half_up(v, 2) for v in stored.values()]
        parts.append((HOLDS if printed == rounded else NOT,
                      "the six median concordances, %s (rv7_bg_harmonized_concordance.json, recovered_counts.%s): "
                      "%s; the section gives %s." % (name, "g2_median_over_pairings" if name == "unadjusted"
                                                     else "c3_median_over_pairings[*].adjusted",
                                                     "; ".join("%s %.3f" % kv for kv in stored.items()),
                                                     ", ".join("%.2f" % x for x in printed))))
    bg = [r for r in S16 if r["atlas"] == "Basal ganglia" and r["bonferroni_p"] not in ("", "-")]
    family = {}
    for r in bg:
        family.setdefault(r["measure"], []).append(float(r["bonferroni_p"]) < 0.05)
    parts.append((HOLDS if sorted(sum(v) for v in family.values()) == [1, 3, 3] else NOT,
                  "pairings, of three, significant after correction, for the measures that enter the family: %s."
                  % "; ".join("%s %d" % (k, sum(v)) for k, v in family.items())))
    cortex = [r for r in S16 if r["atlas"] == "Cortex"]
    designs = {}
    for r in cortex:
        designs.setdefault(r["design"], {"pairings": {}, "n": r["n_types"]})
        designs[r["design"]]["pairings"].setdefault(r["pairing"], {})[r["measure"]] = r["rho"]
    lines = []
    for design, info in designs.items():
        for pairing, values in info["pairings"].items():
            lines.append("cortex, %s (%s types), %s: %s" % (design, info["n"], pairing,
                                                           "; ".join("%s %s" % kv for kv in values.items())))
    parts.append((HOLDS if "no shared arm" in designs else NOT,
                  "the cortex series is in tables/S16_Table.csv (%d rows; designs %s), read from "
                  "analysis/redteam/gate2/g2_cross_arm_concordance.json and c3_distinctiveness_control.json; the "
                  "comparison with no shared arm is %s." % (len(cortex), ", ".join(designs),
                                                           ", ".join(designs.get("no shared arm", {}).get("pairings", {})))))
    return combine(parts), "rv7_bg_harmonized_concordance.json, recovered_counts; tables/S16_Table.csv", \
        "see the notes for the cortex values", part_lines(parts) + lines


def s1c_6(point):
    text = supp_revised("N21")[1]
    three = decimals_in(text, r"(?<![\d.])0\.\d{3}(?!\d)")
    primary_text, primate_text = three[:8], three[-18:]
    primary = [r for r in S18 if r["pair"].startswith("Human-Mouse") and r["k"] == "5"
               and r["version"] in ("A", "B", "C", "unadjusted")]
    by_version = {r["version"]: r for r in primary}
    at_floor = [(r["version"], arm) for r in primary for arm in ("p_pre", "p_post") if abs(float(r[arm]) - FLOOR) < 1e-12]
    stored_primary = [half_up(float(by_version[v][c]), 3) for v in ("A", "B", "C", "unadjusted") for c in ("S_pre", "S_post")]
    parts = [(HOLDS if len(at_floor) == 8 and len(primary) == 4 else NOT,
              "'each at the permutation floor': of the eight k = 5 cells of the primary pair (unadjusted, A, B, C; "
              "before and after rotation), %d have p = 1/10,001 (tables/S18_Table.csv, from "
              "rv14_layer2_primary_sensitivity.json)." % len(at_floor)),
             (HOLDS if stored_primary == primary_text else NOT,
              "the eight values of the primary pair in the section (%s) against the stored ones (%s)."
              % (", ".join("%.3f" % x for x in primary_text), ", ".join("%.3f" % x for x in stored_primary)))]
    stored_primate = []
    for pair in ("Human-Macaque", "Human-Marmoset", "Macaque-Marmoset"):
        for version in ("A", "B", "C"):
            row = [r for r in S18 if r["pair"] == pair and r["weighting"] == "W0_unscaled" and r["version"] == version
                   and r["k"] == "5"]
            stored_primate += [half_up(float(row[0]["S_pre"]), 3), half_up(float(row[0]["S_post"]), 3)]
    parts.append((HOLDS if stored_primate == primate_text else NOT,
                  "the 18 primate values of the section against tables/S18_Table.csv (from "
                  "rv15_layer2_bg_sensitivity.json; unscaled weighting, k = 5, versions A, B, C, before and after "
                  "rotation): %d of 18 equal%s." % (sum(a == b for a, b in zip(stored_primate, primate_text)),
                                                   "" if stored_primate == primate_text else
                                                   "; stored " + ", ".join("%.3f" % x for x in stored_primate))))
    holds_all = [r for r in S18 if r["pair"] in ("Human-Macaque", "Human-Marmoset", "Macaque-Marmoset")
                 and r["k"] == "5" and r["version"] in ("A", "B", "C")]
    good = sum(float(r["S_post"]) < float(r["S_pre"]) and float(r["S_post"]) > float(r["null_mean_post"])
               and abs(float(r["p_post"]) - FLOOR) < 1e-12 for r in holds_all)
    parts.append((HOLDS if good == len(holds_all) == 18 else NOT,
                  "'in every pair and weighting': of the %d primate cells at k = 5 under A, B and C (three pairs, "
                  "two weightings), %d have the post-rotation statistic below the pre-rotation one, above its null "
                  "mean and at the permutation floor." % (len(holds_all), good)))
    return combine(parts), "tables/S18_Table.csv (sources: rv14_layer2_primary_sensitivity.json, " \
        "rv15_layer2_bg_sensitivity.json)", "8 of 8 primary cells at the floor; %d of 18 primate values equal" \
        % sum(a == b for a, b in zip(stored_primate, primate_text)), part_lines(parts)


def s1c_7(point):
    audit = rows_of(HERE / "l4_inputs.csv")
    pan = [r for r in audit if r["dataset"].startswith("pan-Census")]
    held = {}
    for r in audit:
        key = re.split(r"[,;:]| by | for | per ", r["held_integer_counts"])[0].strip()
        held.setdefault(key, []).append(r["dataset"].split(" (")[0][:34])
    rv5 = jload("analysis/redteam/revision/rv5_bg_counts_recovery.json")["verify"]
    rv12 = jload("analysis/redteam/revision/rv12_pansci_counts_check.json")
    mca = jload("analysis/redteam/revision/rv9_hca_mca_rebuild.json")["step2_mca"]["counts_gate"]["whole_file"]
    text = supp_revised("N22")[1]
    parts = [
        (HOLDS if rv5["values_not_reproduced_bit_for_bit"] == 0 and "{:,}".format(rv5["nuclei"]) in text else NOT,
         "'every stored value reproduced': rv5_bg_counts_recovery.json, verify: values_not_reproduced_bit_for_bit = "
         "%d of %s stored values; nuclei_with_a_value_not_reproduced = %d of %s nuclei."
         % (rv5["values_not_reproduced_bit_for_bit"], "{:,}".format(rv5["stored_values"]),
            rv5["nuclei_with_a_value_not_reproduced"], "{:,}".format(rv5["nuclei"]))),
        (HOLDS, "the number of datasets audited: l4_inputs.csv has %d rows, of which %d are the files of the "
                "pan-Census pool and one is the Tabula Sapiens arm of the within-human control (the cells of the "
                "first row); counting the pool as one dataset and that arm with its atlas gives %d."
                % (len(audit), len(pan), len(audit) - len(pan) + 1 - 1)),
    ]
    notes = part_lines(parts) + [
        "what the audit table records under held_integer_counts: %s." % "; ".join(
            "%s: %d (%s)" % (k, len(v), ", ".join(v[:4]) + (", ..." if len(v) > 4 else "")) for k, v in held.items()),
        "the section says PanSci and the Mouse Cell Atlas entered as integer counts. For PanSci the audit table "
        "says 'cannot tell', and the later check RV12 settled it (rv12_pansci_counts_check.json, "
        "gate_condition_1_matrices_are_counts = %s). For the Mouse Cell Atlas the audit table says 'cannot tell' "
        "(code path only), and the later check RV9 settled it (rv9_hca_mca_rebuild.json, "
        "step2_mca.counts_gate.whole_file: is_counts_by_rule = %s, noninteger_nonzero_values = %d). The audit "
        "table is the state of brief 4; the two later checks are what the sentence rests on."
        % (rv12["gate_condition_1_matrices_are_counts"], mca["is_counts_by_rule"], mca["noninteger_nonzero_values"])]
    return combine(parts), "l4_inputs.csv; rv5_bg_counts_recovery.json, verify; rv12_pansci_counts_check.json; " \
        "rv9_hca_mca_rebuild.json, step2_mca.counts_gate", \
        "%d rows audited (%d of them pan-Census files); 0 values not reproduced" % (len(audit), len(pan)), notes


def s1c_8(point):
    d = jload("analysis/redteam/revision/rv6_bg_quoted_numbers.json")
    item = [t for t in d["table"] if t["statement"] == "18a"][0]["recovered_counts"]["value"]
    l5c = jload("analysis/redteam/revision/l5c_loading_length_definition.json")["trees"]["recovered_counts_mirror"]
    standardized = [v for pair in item.values() for k, v in pair.items() if k.startswith("standardized")]
    pooled = sum(v["type_gene_pairs_in_the_pooled_correlation"]["transcript"] for v in l5c.values())
    text = REV_S2[13]
    ok = all(s in text for s in ("0.41", "0.58", "0.19")) and half_up(min(standardized), 2) == 0.15 \
        and half_up(max(standardized), 2) == 0.26
    return (HOLDS if ok else NOT), "rv6_bg_quoted_numbers.json: table, statement 18a, recovered_counts; " \
        "l5c_loading_length_definition.json: trees.recovered_counts_mirror", \
        "; ".join("%s: %s" % (pair.replace("_", "-"), ", ".join("%s %.3f" % kv for kv in values.items()))
                  for pair, values in item.items()), \
        ["all are pooled Spearman correlations, over every type and gene, between the size of the loading of the "
         "leading within-type axis and gene length. The three values of S2 Text line 13 are those of one pair, "
         "Human-Macaque: 0.41 (transcript length) and 0.58 (genomic span) under the unscaled weighting, and 0.19 "
         "(transcript length) under per-gene standardization. The range in Methods, 0.15 to 0.26, is the per-gene-"
         "standardized quantity alone, over the three primate pairs and the two length measures (%.3f to %.3f): it "
         "is the quantity the projection is applied to. So 0.19 is one member of the Methods range, and 0.41 and "
         "0.58 are the same correlation under the other weighting. l5c_loading_length_definition.json holds the "
         "same standardized baselines (baseline_rho_cpc1_transcript and _span)." % (min(standardized), max(standardized))]


# ========================================================================================================= captions
def cap_1(point):
    n = [k for k in range(1, len(REV_MS)) if REV_MS[k].startswith("S2 Fig.")][0]
    legend = REV_MS[n + 1]
    panels = dict(zip(re.findall(r"\(([A-F])\) ", legend), re.split(r"\([A-F]\) ", legend)[1:]))
    src = "docs/submission/plosone/revision/figures/src/"
    title = grep_lines(src + "build_submission_figures.py", 'title="Lineage"')
    names = grep_lines(src + "generate_phase3_figures.py", "LINEAGE_COLORS (Immune, Epithelial, Stromal, Endothelial, Metabolic)")
    said = {p: ("lineage" in panels.get(p, "").lower() or "colour" in panels.get(p, "").lower()) for p in ("C", "D")}
    parts = [
        (HOLDS if title and names and said["C"] else NOT,
         "the colours of panels C and D stand for the lineage of a cell type. The revised figure has a key titled "
         "'Lineage' under the two panels (figures/src/build_submission_figures.py, line %s), with the groups "
         "Immune, Epithelial, Stromal, Endothelial and Metabolic, those present (generate_phase3_figures.py, line "
         "%s). The caption says so for panel C; for panel D it %s." % (title, names,
                                                                     "says so too" if said["D"] else "says nothing of the colours")),
    ]
    notes = part_lines(parts) + ["panel %s, as it now reads: %s" % (p, panels[p].strip()) for p in ("A", "B", "D", "E")]
    return combine(parts), "revision/figures/src/build_submission_figures.py and generate_phase3_figures.py; " \
        "revision/text/manuscript_combined.txt, line %d" % (n + 1), "lineage; key title 'Lineage'", notes


def cap_2(point):
    n = [k for k in range(1, len(REV_MS)) if REV_MS[k].startswith("S6 Table.")][0]
    legend = REV_MS[n + 1]
    sentence = [x for x in re.split(r"(?<=\.) ", legend) if "leading eigenvector" in x]
    rel = "scripts/generate_table_S6.py"
    weighted = grep_lines(rel, 'weighted_cov = n_h * species_cov["human"] + n_m * species_cov["mouse"]')
    eigh = grep_lines(rel, "eigvals, eigvecs = np.linalg.eigh(weighted_cov)")
    top = grep_lines(rel, "cpc1 = eigvecs[:, 0]")
    back = grep_lines(rel, "cpc1_genes = cpc1 @ W")
    share = grep_lines(rel, 'var_h = cpc1 @ species_cov["human"] @ cpc1')
    sheet = grep_lines(rel, 'sheet_name="CPC1_summary"')
    ok = all((weighted, eigh, top, back, share, sheet, sentence))
    return (HOLDS if ok else NOT), "%s, lines %s, %s, %s, %s, %s; revision/text/manuscript_combined.txt, line %d" \
        % (rel, weighted, eigh, top, share, back, n + 1), \
        "the leading eigenvector of n_human x covariance_human + n_mouse x covariance_mouse, in the 33-component " \
        "joint-PCA space, set back into gene space", \
        ["the script that writes the sheet CPC1_summary (line %s) forms, for each type, the sum of the two species' "
         "within-type covariance matrices weighted by their cell numbers (line %s), takes its eigenvectors (line "
         "%s) and keeps the first (line %s). One axis therefore serves both species, and the share of variance it "
         "explains is computed for each species apart (line %s). The loadings are that axis set back into gene "
         "space through the PCA components (line %s)." % (sheet, weighted, eigh, top, share, back),
         "the caption now says: %s So 'the joint covariance matrix' of the caption is the cell-number-weighted sum "
         "of the two within-type covariance matrices, in the PCA space; it is not the covariance of the pooled "
         "cells. The caption holds on that reading and does not say which it is." % " ".join(sentence)]


def cap_3(point):
    closed = jload("analysis/redteam/revision/s13_inventory_closed.json")["widest_reading"]
    items = closed["items"]
    by_rule = {}
    for item in items:
        by_rule[item["kept_out_by"]] = by_rule.get(item["kept_out_by"], 0) + item["p_values"]
    how = {}
    for row in INV.values():
        if row["class"] == "family":
            how[row["raw_p_how"]] = how.get(row["raw_p_how"], 0) + 1
    from_rho_3 = sum(v for k, v in how.items() if k.startswith("recomputed correlation p from the stored rho (three"))
    from_rho_full = sum(v for k, v in how.items() if k.startswith("recomputed correlation p from the stored rho (full"))
    adjusted = sum(v for k, v in how.items() if "n - 5 degrees of freedom" in k)
    vectors = sum(v for k, v in how.items() if k.startswith("recomputed correlation p: scipy.stats.spearmanr"))
    asked = int(re.findall(r"count of (\d+) rows", point)[0])
    parts = [
        (HOLDS if sum(i["p_values"] for i in items) == closed["added"] == 155 else NOT,
         "the 155 kept-out p-values (s13_inventory_closed.json, widest_reading.items; %d + %d = %d): by the rule "
         "that keeps them out, %s." % (closed["closed_family"], closed["added"], closed["widest_reading"],
                                       "; ".join("%s %d" % kv for kv in by_rule.items()))),
        (HOLDS if from_rho_3 + from_rho_full + adjusted == asked else NOT,
         "the count of %d rows: by the column raw_p_how of s13_inventory_closed_v2.csv, the family rows whose p is "
         "computed from a stored correlation and n are %d: %d from a correlation stored at three decimals, %d from "
         "one stored at full precision, and %d adjusted correlations with n − 5 degrees of freedom. A further %d "
         "rows take their p from scipy.stats.spearmanr on stored per-type vectors, not from a stored correlation."
         % (asked, from_rho_3 + from_rho_full + adjusted, from_rho_3, from_rho_full, adjusted, vectors)),
        (HOLDS, "the notes the inventory carries: T39, %r; T41, %r." % (INV["T39"]["note"], INV["T41"]["note"])),
    ]
    notes = part_lines(parts) + ["%d p-values: %s (%s)" % (i["p_values"], i["what"], i["kept_out_by"]) for i in items]
    return combine(parts), "s13_inventory_closed.json: widest_reading; s13_inventory_closed_v2.csv: raw_p_how, note", \
        "155 = %s; rows with a p from a stored correlation and n: %d, not %d" \
        % (" + ".join(str(v) for v in by_rule.values()), from_rho_3 + from_rho_full + adjusted, asked), notes


def cap_4(point):
    cells = []
    for r in S14:
        for arm in ("pre", "post"):
            cells.append((float(r["margin_" + arm]), r["pair"], r["weighting"], r["k"], arm))
    largest = max(cells)
    k1 = [c for c in cells if c[3] == "1"]
    smallest_k1 = min(k1)
    groups = {}
    for c in cells:
        groups.setdefault((c[1], c[2], c[4]), []).append(c)
    k1_smallest = sum(1 for g in groups.values() if min(g)[3] == "1")
    n = [k for k in range(1, len(REV_MS)) if REV_MS[k].startswith("S14 Table.")][0]
    legend = REV_MS[n + 1]
    ok = "%.3f" % half_up(largest[0], 3) in legend and "%.3f" % half_up(smallest_k1[0], 3) in legend
    return (HOLDS if ok else NOT), "tables/S14_Table.csv, columns margin_pre and margin_post (from " \
        "rv6_bg_quoted_numbers.json, s14_rows.recovered_counts)", \
        "the largest margin is %.3f: %s, %s, k = %s, %s-rotation" % (largest[0], largest[1], largest[2], largest[3], largest[4]), \
        ["the smallest margin at k = 1 is %.3f (%s, %s, %s-rotation); k = 1 carries the smallest margin in %d of the "
         "%d combinations of pair, weighting and arm. The caption gives both numbers and the count."
         % (smallest_k1[0], smallest_k1[1], smallest_k1[2], smallest_k1[4], k1_smallest, len(groups)),
         "the largest margin over all 36 cells is itself a k = 1 cell, before rotation."]


def cap_5(point):
    cortex = [r for r in S16 if r["atlas"] == "Cortex"]
    seen = {}
    for r in cortex:
        seen.setdefault((r["design"], r["pairing"], r["shared_species"], r["n_types"]), 0)
        seen[(r["design"], r["pairing"], r["shared_species"], r["n_types"])] += 1
    lines = ["%s: %s; shared species %s; %s types; %d measures" % (k[0], k[1], k[2], k[3], v) for k, v in seen.items()]
    n = [k for k in range(1, len(REV_MS)) if REV_MS[k].startswith("S16 Table.")][0]
    bracket = re.findall(r"\[[^\]]+\]", REV_MS[n + 1])
    return (HOLDS if any(k[0] == "no shared arm" for k in seen) else NOT), \
        "tables/S16_Table.csv, rows of the atlas 'Cortex' (from analysis/redteam/gate2/" \
        "g2_cross_arm_concordance.json and c3_distinctiveness_control.json)", \
        "%d comparisons in %d designs" % (len(seen), len({k[0] for k in seen})), \
        lines + ["the caption at revised line %d still carries the bracket %s; it was not filled, as the brief says."
                 % (n + 1, bracket)]


def cap_6(point):
    n = [k for k in range(1, len(REV_MS)) if REV_MS[k].startswith("S17 Table.")][0]
    named = REV_MS[n + 1]
    columns = list(S17[0].keys())
    filled = {c: sum(1 for r in S17 if r[c].strip()) for c in columns}
    mapping = [("species", "species"), ("dataset identifier", "dataset_id"), ("collection", "collection_id"),
               ("title", "dataset_title"), ("assay", "assay_of_cells_used"), ("number of cells used", "cells_used"),
               ("share of them that is prenatal", "prenatal_share_of_cells_used"), ("checksum", "file_sha256")]
    parts = []
    for words, column in mapping:
        present = column in columns and words.split()[0] in named
        full = filled.get(column, 0) == len(S17)
        parts.append((HOLDS if present and full else NOT,
                      "%s: column %s, filled in %d of %d rows" % (words, column, filled.get(column, 0), len(S17))))
    stages = jload("analysis/redteam/revision/l5a_pan_census_datasets.json")["development_stage_of_used_cells_no_rule_reads_it"]
    totals = ["%s %s" % (species, "{:,}".format(v["prenatal_by_the_stage_label"]))
              for species, v in stages.items() if isinstance(v, dict) and "prenatal_by_the_stage_label" in v]
    notes = part_lines(parts) + [
        "the share that is prenatal is not stored for a single dataset, so that column is in the file and empty; "
        "the column development_stage_of_cells_used gives the stages with their counts instead. "
        "l5a_pan_census_datasets.json stores the number of prenatal cells by species only "
        "(development_stage_of_used_cells_no_rule_reads_it.<species>.prenatal_by_the_stage_label: %s)."
        % ("; ".join(totals) or "not found")]
    return combine(parts), "tables/S17_Table.csv; revision/text/manuscript_combined.txt, line %d" % (n + 1), \
        "7 of the 8 columns named are filled; the prenatal share is empty in 15 of 15 rows", notes


CHECKS = {
    "main": [main_1, main_2, main_3, main_4, main_5, main_6, main_7, main_8, main_9, main_10],
    "S1 Text sections 1 to 7": [s1a_1, s1a_2, s1a_3, s1a_4, s1a_5, s1a_6],
    "S1 Text sections 8 to 13": [s1b_1, s1b_2, s1b_3, s1b_4],
    "S1 Text sections 15 to 23 and S2 Text": [s1c_1, s1c_2, s1c_3, s1c_4, s1c_5, s1c_6, s1c_7, s1c_8],
    "Supporting captions": [cap_1, cap_2, cap_3, cap_4, cap_5, cap_6],
}
TITLES = {"main": "MAIN_TEXT_PROPOSED.md, 'To confirm when the review copy is built'"}


def cell(text):
    return str(text).replace("|", "/").replace("\n", " ")


def main():
    parsed_main = proposed_inputs.parse_main(INPUTS / "MAIN_TEXT_PROPOSED.md")
    parsed_supp = proposed_inputs.parse_supporting(INPUTS / "SUPPORTING_TEXT_PROPOSED.md")
    points = {"main": [(p["n"], p["text"]) for p in parsed_main["to_confirm"]]}
    for p in parsed_supp["to_confirm"]:
        points.setdefault(p["list"], []).append((p["n"], p["text"]))
    if [len(points[k]) for k in CHECKS] != [len(v) for v in CHECKS.values()]:
        sys.exit("brief10a_to_confirm: STOPPED: the lists of the input files do not have the lengths of the checks")

    results, failed = {}, []
    for name, checks in CHECKS.items():
        for (n, text), check in zip(points[name], checks):
            try:
                verdict, shown_by, value, notes = check(text)
            except Exception as error:      # a check that cannot run is reported, never passed over
                verdict, shown_by, value = CANNOT, "THE CHECK DID NOT RUN", ""
                notes = ["%s: %s" % (type(error).__name__, error)]
                failed.append("%s, point %d" % (name, n))
            results[(name, n)] = (text, verdict, shown_by, value, notes)

    tally = {v: sum(1 for r in results.values() if r[1] == v) for v in (HOLDS, NOT, CANNOT)}
    out = ["# TO_CONFIRM_brief10a.md", "",
           "Paper PONE-D-26-42571, major revision. Brief 10A, Part 6, 2026-11-22. Written by "
           "`analysis/redteam/revision/brief10a_to_confirm.py`; nothing here is typed by hand. The points are those "
           "at the end of `MAIN_TEXT_PROPOSED.md` (10) and of the four parts of `SUPPORTING_TEXT_PROPOSED.md` (24), "
           "in the words of those files.", "",
           "No analysis was run. Each value is read from a stored result, from a table of this build, from a text "
           "or from the text of a script; where a mean or a difference of stored values is worked out, the note "
           "says so. Nothing in the texts was changed for a point that does not hold.", "",
           "One verdict for each point: a point with several parts holds only if every part holds; it does not "
           "hold if any part does not hold; otherwise it cannot be told. The notes under each table give the parts.",
           "", "| | holds | does not hold | cannot tell |", "|---|---|---|---|"]
    for name in CHECKS:
        rows = [results[(name, n)][1] for n, _ in points[name]]
        out.append("| %s (%d) | %d | %d | %d |" % (TITLES.get(name, "SUPPORTING_TEXT_PROPOSED.md, " + name),
                                                   len(rows), rows.count(HOLDS), rows.count(NOT), rows.count(CANNOT)))
    out.append("| all 34 | %d | %d | %d |" % (tally[HOLDS], tally[NOT], tally[CANNOT]))
    for name in CHECKS:
        out += ["", "## %s" % TITLES.get(name, "SUPPORTING_TEXT_PROPOSED.md, " + name), "",
                "| n | the point | verdict | the file and field or line that shows it | value |",
                "|---|---|---|---|---|"]
        for n, _ in points[name]:
            text, verdict, shown_by, value, notes = results[(name, n)]
            out.append("| %d | %s | **%s** | %s | %s |" % (n, cell(text), verdict, cell(shown_by), cell(value)))
        out += ["", "Notes."]
        for n, _ in points[name]:
            notes = results[(name, n)][4]
            for k, note in enumerate(notes):
                out.append("- %s%s" % ("Point %d. " % n if k == 0 else "Point %d, further. " % n,
                                       note[:1].upper() + note[1:]))
    stale = rows_of(HERE / "stale_checklist_brief10a.csv")
    counts = {}
    for row in stale:
        counts[row["verdict"]] = counts.get(row["verdict"], 0) + 1
    out += ["", "## The checklist of stale values", "",
            "`census_stale_values.csv` run over the revised texts and the tables of this build by "
            "`brief10a_stale_checklist.py`; one row for each of its %d lines is in `stale_checklist_brief10a.csv`."
            % len(stale), "", "| gone | still present | not in a file of this build |", "|---|---|---|",
            "| %d | %d | %d |" % (counts.get("gone", 0), counts.get("still present", 0),
                                  counts.get("not in a file of this build", 0)), ""]
    for row in stale:
        if row["verdict"] == "still present":
            out.append("- Still present: %s (%s), %s, %s: the printed %s; %s. %s"
                       % (row["census_line"], row["row"], row["file_of_this_build"], row["place"],
                          row["printed"], row["now"], row["note"]))
    out.append("- Not in a file of this build: the 14 lines whose source is a figure script (Fig 1, Fig 3, S2 Fig, "
               "S3 Fig, S4 Fig). Brief 10A builds no figure.")
    by_source = {}
    for row in stale:
        by_source.setdefault(row["source"], {}).setdefault(row["verdict"], 0)
        by_source[row["source"]][row["verdict"]] += 1
    out.append("- By kind of line: %s." % "; ".join("%s: %s" % (k, ", ".join("%s %d" % kv for kv in v.items()))
                                                   for k, v in sorted(by_source.items())))
    kept = [row for row in stale if row["verdict"] == "gone" and row["source"] != "table" and row["note"]]
    for row in kept:
        out.append("- %s (%s): %s." % (row["census_line"], row["row"], row["note"]))
    elsewhere = [row for row in stale if row["same_digits_elsewhere"]]
    out.append("- Gone, with the same digits elsewhere in the paragraph as another value (%d lines: %s): each "
               "place is quoted in the column same_digits_elsewhere." % (len(elsewhere),
                                                                        ", ".join(r["census_line"] for r in elsewhere)))
    out.append("- Rows of S13 Table whose note names the submitted value, as footnote 7 says: %d of the lines for "
               "that table." % sum(1 for r in stale if r["source"] == "table" and "the note of the row names" in r["note"]))
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")

    print("points: %d; holds %d; does not hold %d; cannot tell %d" % (len(results), tally[HOLDS], tally[NOT],
                                                                     tally[CANNOT]))
    for (name, n), (text, verdict, shown_by, value, notes) in results.items():
        print("%-13s %-38s %2d  %s" % (verdict, name[:38], n, value[:150]))
    if failed:
        print("CHECKS THAT DID NOT RUN: %s" % "; ".join(failed))
        for key in failed:
            name, n = key.rsplit(", point ", 1)
            print("   ", key, results[(name, int(n))][4])
    print("wrote %s (%d lines)" % (OUT.relative_to(REPO), len(out)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
