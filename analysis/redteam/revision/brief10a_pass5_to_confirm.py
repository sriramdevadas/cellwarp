#!/usr/bin/env python3
"""
brief10a_pass5_to_confirm.py -- the points to confirm of the fifth pass of brief 10A, checked against the record.

Paper PONE-D-26-42571, major revision, 2026-12-13. Writes analysis/redteam/revision/TO_CONFIRM_brief10a_pass5.md, in
the form of the four earlier files and with the same three verdicts (holds, does not hold, cannot tell).

The points are the 19 of Part 8 of the brief of the fifth pass. Their words are read from
brief10a_pass5_points_from_brief.md, which a logged command cut from the brief, and so are the values they name: the
line numbers, the numbers, the quoted words, the names of files and fields, and the numbers of the inventory entries.
None is typed here. The sentences of the paper are read from the texts of this build, the cells of S13 Table from
its workbook, and the passages of the declarations from the declarations file.

No analysis is run and no script that is read is run: scripts are read as text and as syntax trees. Values of
stored result files are counted, sorted, compared and rounded; nothing is recomputed from cells.

The helpers of the script of the fourth pass (brief10a_pass4_to_confirm.py) are used as they are, by import: how a
line is cut into sentences, how the aggregate files that a script reads are found in its syntax tree, how a field of
a JSON file is reached. That script is not changed. Four functions of brief10a_pass5_s1fig_check.py (text_lines,
axes_of, letter_of and kind_of) are used in the same way, to say in which panel of a figure a text of its text
layer stands and what a drawn path of a panel is.

One verdict for each row. A point with several rows holds only if every row holds; it does not hold if any row does
not hold; otherwise, if any row cannot be told, it cannot be told. The notes give the parts. A point that does not
hold is reported here and nothing is changed for it.

What is typed here: addresses (paths of files, names of columns, of fields and of sheets, names of the functions,
classes, constants and variables of the scripts that are read), and, for point 18, a list of British forms to
search for, which is a list of search words and not text of the paper.

Usage:  .venv/bin/python -I -B analysis/redteam/revision/brief10a_pass5_to_confirm.py
"""

import ast
import csv
import io
import re
import subprocess
import sys
import time
import tokenize
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import fitz
import openpyxl
from docx import Document

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import brief10a_pass4_to_confirm as p4  # noqa: E402
import brief10a_pass5_s1fig_check as s1fig  # noqa: E402
from brief10a_pass4_to_confirm import (CANNOT, HOLDS, NOT, TRACKED, aggregates_read, calls, cell, combine,  # noqa: E402
                                       how_read, lines_of_text, listed, load_json, module_constants, parse, rel,
                                       rows_of, sentences)

REPO = HERE.parents[2]
REV = REPO / "docs/submission/plosone/revision"
TEXT, TABLES, FIGURES, FIELDS, REVIEW = REV / "text", REV / "tables", REV / "figures", REV / "fields", REV / "review"
OUT = HERE / "TO_CONFIRM_brief10a_pass5.md"
POINTS = HERE / "brief10a_pass5_points_from_brief.md"
N_POINTS = 19

SUBMITTED_MS = REPO / "docs/submission/plosone/manuscript_combined.txt"
RV26 = HERE / "rv26_bg_raw_counts_check.json"
RV27 = HERE / "rv27_tissue_pair_exact_p.json"
RV14 = HERE / "rv14_layer2_primary_sensitivity.json"
RV10 = HERE / "rv10_pan_census_rebuild.json"
RV13 = HERE / "rv13_precision_vs_shift_corrected.json"
INVENTORY_FILE = HERE / "s13_inventory_closed_v2.csv"
L3B = HERE / "l3b_basal_ganglia_nuclei_per_type.csv"
L5B_CSV, L5B_JSON = HERE / "l5b_pooled_human_sets.csv", HERE / "l5b_pooled_human_sets.json"
CC = REPO / "analysis/conserved_contribution"
PULL = CC / "donor_stability/pull_aggregate.py"
FIG5_BUILD = FIGURES / "src/make_figure7.py"
PANEL_SCRIPT = FIGURES / "src/polish_figS7.py"
PHASE1, PHASE3 = FIGURES / "src/generate_phase1_figures.py", FIGURES / "src/generate_phase3_figures.py"
BUILD_FIGURES = FIGURES / "src/build_submission_figures.py"
FIGURE_STYLE = REPO / "src/cellwarp/figure_style.py"
PRIMARY_SCRIPT = REPO / "scripts/08_scaled_procrustes.py"
GENESTD_SCRIPT = REPO / "analysis/sensitivity_analyses/genestd_standardization.py"
GENESTD = REPO / "analysis/sensitivity_analyses/genestd_results.json"
INDEP_PCA = REPO / "analysis/independent_pca_sensitivity/independent_pca_results.json"
# The per-type residuals of the four replication pairs (point 15): the file of each pair, the column or field of the
# residual, and the column of the pair in the second sheet of S1 Table.
PAIRS = (("Sun 2023", REPO / "output/validation/sun2023_replication_expanded/ranking_comparison.csv", "sun2023_residual",
          "Sun2023_rank"),
         ("CellHint", REPO / "output/validation/cellhint_replication/ranking_comparison.csv", "cellhint_residual",
          "CellHint_rank"),
         ("PanSci", REPO / "output/validation/pansci_replication/ranking_comparison.csv", "pansci_residual", "PanSci_rank"),
         ("pan-Census", RV10, "step3_corrected.per_type_residuals", "PanCensus_rank"))

COMMA = re.compile(r"\d{1,3}(?:,\d{3})+")
EIGHT = re.compile(r"\b\d{8}\b")
ORDINALS = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8,
            "ninth": 9, "tenth": 10}

MS = lines_of_text((TEXT / "manuscript_combined.txt").read_text(encoding="utf-8"))
S1 = lines_of_text((TEXT / "S1_Text.txt").read_text(encoding="utf-8"))
S2 = lines_of_text((TEXT / "S2_Text.txt").read_text(encoding="utf-8"))
DECL = lines_of_text((FIELDS / "declarations_revised.txt").read_text(encoding="utf-8"))

_BOOK = openpyxl.load_workbook(TABLES / "S13_Table.xlsx", read_only=True)
_FIRST = list(_BOOK.worksheets[0].iter_rows(values_only=True))
S13_HEAD = [str(c).replace("\n", " ") for c in _FIRST[0]]
S13_ROWS = {r[0]: dict(zip(S13_HEAD, r)) for r in _FIRST[1:] if r[0]}
S13_SECOND = [str(r[0]) for r in _BOOK.worksheets[1].iter_rows(values_only=True) if r and r[0] is not None]
INVENTORY = {r["number"]: r for r in rows_of(INVENTORY_FILE)}
FIGURE_VALUES = load_json(FIGURES / "figure_values.json")["entries"]


# ------------------------------------------------------------------------------------------------ helpers

def quote(text):
    return "\"%s\"" % text


def commas(number):
    return format(number, ",")


def integers(text):
    """The whole numbers of a passage, a comma of thousands read as part of the number."""
    return [int(x.replace(",", "")) for x in re.findall(r"\d{1,3}(?:,\d{3})+|\d+", text)]


def said(found):
    """Which passages say a thing: each with its sentences quoted, or that it does not say it."""
    return "; ".join("%s: %s" % (name, " / ".join(quote(s) for s in ss) if ss else "does not say it") for name, ss in found)


def where_true(passages, test):
    return [(name, [s for s in sentences(body) if test(s)]) for name, body in passages]


def big_numbers(found):
    return [t for _, ss in found for s in ss for t in COMMA.findall(s) + EIGHT.findall(s)]


def function(tree, name):
    hits = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name]
    if len(hits) != 1:
        raise RuntimeError("the function %s is found %d times" % (name, len(hits)))
    return hits[0]


def text_layer(pdf):
    """The lines of the text layer of the first page of a figure file, as (text, rectangle), and the page."""
    page = fitz.open(str(pdf))[0]
    return s1fig.text_lines(page), page


def panel_of(page, rect):
    """The letter of the panel in whose axes a rectangle of a figure page lies, or None."""
    axes = s1fig.axes_of(page, rect)
    return s1fig.letter_of(page, axes) if axes is not None else None


def drawn(figure, panel=None, **equal):
    return [e for e in FIGURE_VALUES if e["figure"] == figure and (panel is None or e["panel"] == panel)
            and all(e.get(k) == v for k, v in equal.items())]


def legend_parts(line):
    """The parts of a legend by the letter of the panel: {"A": "...", ...}."""
    pieces = re.split(r"(?:^| )\(([A-F])\) ", line)
    return {pieces[i]: pieces[i + 1] for i in range(1, len(pieces) - 1, 2)}


def read_points():
    """The points of the brief, the paragraph before them and the paragraph after them, from the cut file."""
    points, before, tail, current = {}, [], [], None
    for line in POINTS.read_text(encoding="utf-8").split("\n")[2:]:
        found = re.match(r"^(\d+)\. (.*)$", line)
        if found:
            current = int(found.group(1))
            points[current] = found.group(2)
        elif line.strip():
            (tail if current is not None else before).append(line)
    if sorted(points) != list(range(1, N_POINTS + 1)) or len(tail) != 1 or len(before) != 1:
        raise RuntimeError("the cut file does not hold one paragraph, %d points and one paragraph after them" % N_POINTS)
    return points, before[0], tail[0]


def numbers_of(data):
    """Every whole number and every string of digits of a JSON file, with the fields that hold it: {digits: [fields]}."""
    out = {}

    def visit(node, path):
        if isinstance(node, dict):
            for k, v in node.items():
                visit(v, "%s.%s" % (path, k) if path else k)
        elif isinstance(node, list):
            for i, v in enumerate(node):
                visit(v, "%s[%d]" % (path, i))
        elif isinstance(node, bool):
            return
        elif isinstance(node, int):
            out.setdefault(str(node), []).append(path)
        elif isinstance(node, str) and node.isdigit():
            out.setdefault(node, []).append(path)

    visit(data, "")
    return out


def figure_pdf(label):
    """The file of a figure in figures/out/, from its label ("Fig 1", "S2 Fig")."""
    return FIGURES / "out" / ((label.replace(" ", "") if label.startswith("Fig") else label.replace(" ", "_")) + ".pdf")


def lines_with(pdf, text, exact=False):
    """The lines of the text layer of a figure that hold a text: (the line, its rectangle, the letter of its panel)."""
    layer, page = text_layer(pdf)
    return [(t, r, panel_of(page, r)) for t, r in layer if (t == text if exact else text in t)]


def fstring(node, values):
    """The text of a label of a script: an f-string with each field replaced by the text given for its source."""
    if isinstance(node, ast.Constant):
        return node.value
    return "".join(v.value if isinstance(v, ast.Constant) else values[ast.unparse(v.value)] for v in node.values)


def keyed_assignments(tree, key):
    """The assignments to <name>["key"] of a script, alone or in a pair: (line, the name, the value)."""
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                for x in (target.elts if isinstance(target, ast.Tuple) else [target]):
                    if isinstance(x, ast.Subscript) and isinstance(x.slice, ast.Constant) and x.slice.value == key:
                        out.append((node.lineno, ast.unparse(x.value), node.value))
    return sorted(out, key=lambda x: x[0])


def named_assignments(tree, name):
    """The assignments to a plain name, alone or as one of several: (line, the value, its place among the targets)."""
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                for i, x in enumerate(target.elts if isinstance(target, ast.Tuple) else [target]):
                    if isinstance(x, ast.Name) and x.id == name:
                        out.append((node.lineno, node.value, i))
    return sorted(out, key=lambda x: x[0])


def one_assignment(tree, name):
    hits = named_assignments(tree, name)
    if len(hits) != 1:
        raise RuntimeError("the name %s is assigned %d times" % (name, len(hits)))
    return hits[0]


def appended(tree, name):
    """The calls <name>.append(x) of a script: (line, x)."""
    return [(n.lineno, n.args[0]) for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
            and n.func.attr == "append" and isinstance(n.func.value, ast.Name) and n.func.value.id == name and n.args]


def method_calls(node, name):
    """The calls of a method of that name under a node, in the order of the source."""
    return sorted((n for n in ast.walk(node) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                   and n.func.attr == name), key=lambda n: (n.lineno, n.col_offset))


def keyword(call, *names):
    hits = [kw.value for kw in call.keywords if kw.arg in names]
    return hits[0] if hits else None


def source_lines(path, first, last):
    """Lines of a script as "n: text", for a note."""
    lines = Path(path).read_text(encoding="utf-8").split("\n")
    return " / ".join("%d: `%s`" % (n, lines[n - 1].strip()) for n in range(first, last + 1) if lines[n - 1].strip())


def comments_between(path, first, last):
    """The comments of a script between two lines: (line, text)."""
    source = Path(path).read_text(encoding="utf-8")
    return [(tok.start[0], tok.string) for tok in tokenize.generate_tokens(io.StringIO(source).readline)
            if tok.type == tokenize.COMMENT and first <= tok.start[0] <= last]


def rounded(value, decimals):
    """A stored number at so many decimals, a five rounded up (so that the binary form of the number decides nothing)."""
    return str(Decimal(repr(value)).quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP))


# ------------------------------------------------------------------------------------------------ point 1

def point_1(text):
    found = re.match(r"Line (\d+) of the manuscript, line (\d+) of S1 Text and the note of (T\d+), each statement and "
                     r"number against `([^`]+)` and `([^`]+)`: (.*)\.$", text)
    if not found:
        raise RuntimeError("the point is not worded as this check reads it")
    ms_n, s1_n, row_id = int(found.group(1)), int(found.group(2)), found.group(3)
    rv26_path = REPO / found.group(4)
    rv5_path = rv26_path.with_name(found.group(5))
    statements = found.group(6).split("; ")
    versions = re.findall(r"version (\d{8})", found.group(6))
    numbers = COMMA.findall(found.group(6))
    kind = re.search(r"the (\S+) file of version", statements[0])
    labeled = re.search(r"the file (labeled (\w+))", statements[1])
    transform = re.search(r"holds (.+?) and not counts", statements[1])
    if (len(statements) != 4 or len(versions) != 2 or len(numbers) != 3 or not (kind and labeled and transform)
            or rv26_path != RV26):
        raise RuntimeError("the four statements, two versions and three numbers of the point are not found")
    kind, raw_word, transform = kind.group(1), labeled.group(2), transform.group(1)
    a, b = load_json(rv26_path), load_json(rv5_path)
    tracked = rel(rv26_path) in TRACKED and rel(rv5_path) in TRACKED
    passages = [("line %d of the manuscript" % ms_n, MS[ms_n]), ("line %d of S1 Text" % s1_n, S1[s1_n]),
                ("the note of %s" % row_id, S13_ROWS[row_id]["Note"])]

    l1 = [r for r in a["lists"]["adviser_table"] if r["row"] == "L1"][0]["in_the_list"]
    analysed = a["inputs"]["analysed_matrix"]
    r1, r2 = a["describe_R1"], a["describe_R2"]
    rule_c = a["summary"]["R1_under_rule_c"]
    against = rule_c["%s of the recovered counts" % transform]
    cmp2 = a["summary"]["R2_against_the_recovered_counts"]
    stored, differ = cmp2["stored_values"], cmp2["differences"]
    fields_a, fields_b = numbers_of(a), numbers_of(b)
    quoted = {name: [] for name, _ in passages}
    rows = []

    def field_of_number(token):
        """Where the two result files hold a number of a sentence: the first field of each, and how many more."""
        digits = token.replace(",", "")
        parts = ["`%s`, `%s`%s" % (rel(path), fields[digits][0], " and %d other fields" % (len(fields[digits]) - 1)
                                    if len(fields[digits]) > 1 else "")
                 for path, fields in ((rv26_path, fields_a), (rv5_path, fields_b)) if digits in fields]
        return "; ".join(parts)

    def add(statement, facts, shown_by, value, detail, found_sentences):
        for name, ss in found_sentences:
            quoted[name] += [s for s in ss if s not in quoted[name]]
        unknown = [t for t in big_numbers(found_sentences) if not field_of_number(t)]
        stated = [name for name, ss in found_sentences if ss]
        verdict = HOLDS if all(facts) and not unknown and stated and tracked else NOT
        rows.append((statement, verdict, shown_by, value,
                     ["%s: %s Both result files are tracked at the tip: %s. Where the texts say it: %s. Numbers of those "
                      "sentences with a comma of thousands or of eight digits that are not a number of the two result "
                      "files: %s." % (verdict, detail, tracked, said(found_sentences), listed(unknown) if unknown else "none")]))

    # 1. the analyzed matrix is the log2 file of version 20250630
    facts = [l1["version"] == versions[0], l1["relative_path"].endswith("-%s.h5ad" % kind), analysed["md5"] == l1["checksum"],
             analysed["bytes"] == l1["bytes"], a["summary"]["analysed_file_against_L1"]["same_bytes_and_md5_as_the_list"] is True,
             b["provenance"]["sha256"] == analysed["sha256"], b["provenance"]["md5"] == analysed["md5"]]
    add(statements[0], facts,
        "`%s`, `inputs.analysed_matrix`, `lists.adviser_table` (row L1) and `summary.analysed_file_against_L1`; `%s`, `provenance`"
        % (rel(rv26_path), rel(rv5_path)),
        "the entry of the file list: version %s, `%s`; md5 and bytes of the matrix that was analyzed equal those of the entry: %s"
        % (l1["version"], l1["relative_path"], analysed["md5"] == l1["checksum"] and analysed["bytes"] == l1["bytes"]),
        "The matrix that was analyzed has %s bytes and the md5 %s; the file list of the source gives the same for `%s` of "
        "version %s (`same_bytes_and_md5_as_the_list`: %s; lists that carry the entry: %s). The matrix that RV5 recovered the "
        "counts from has the same sha256 and md5 (`provenance` of the RV5 file): %s."
        % (commas(analysed["bytes"]), analysed["md5"], l1["relative_path"], l1["version"],
           a["summary"]["analysed_file_against_L1"]["same_bytes_and_md5_as_the_list"],
           listed(a["summary"]["analysed_file_against_L1"]["lists_that_carry_this_entry"]), facts[5] and facts[6]),
        where_true(passages, lambda s: versions[0] in s and kind in s))

    # 2. the file labeled raw in that version holds ln(1 + CPM) and not counts
    entry = r1["file_list_entry"]
    facts = [entry["version"] == versions[0], entry["relative_path"].endswith("-%s.h5ad" % raw_word),
             r1["values"]["holds_whole_numbers"] is False, r1["values"]["not_whole_numbers"] == r1["values"]["stored_values_read"],
             rule_c["transforms_it_equals_to_float32_precision"] == [transform], against["equal_to_float32_precision"] is True,
             against["values_not_bit_identical_as_float32"] == 0, rule_c["all_nuclei_read"] is True]
    add(statements[1], facts,
        "`%s`, `describe_R1.file_list_entry`, `describe_R1.values` and `summary.R1_under_rule_c`" % rel(rv26_path),
        "`%s`, version %s: whole numbers: %s; equal at float32 precision to %s of the recovered counts in every stored value: %s"
        % (Path(entry["relative_path"]).name, entry["version"], r1["values"]["holds_whole_numbers"], transform,
           against["equal_to_float32_precision"]),
        "The file is `%s` (%s bytes). Of its %s stored values %s are not whole numbers (smallest %.4f, largest %.4f). All "
        "nuclei were read (%s) and %s stored values compared: the values are %s of the recovered counts, bit for bit as "
        "float32 in all but %d (`transforms_it_equals_to_float32_precision`: %s). The rule of the plan that applied: %s (\"%s\")."
        % (entry["relative_path"], commas(r1["bytes"]), commas(r1["values"]["stored_values_read"]),
           commas(r1["values"]["not_whole_numbers"]), r1["values"]["smallest"], r1["values"]["largest"],
           commas(rule_c["nuclei_compared"]), commas(rule_c["stored_values_compared"]), transform,
           against["values_not_bit_identical_as_float32"], listed(rule_c["transforms_it_equals_to_float32_precision"]),
           a["summary"]["rule"]["rule_of_the_plan_block_that_applied"], a["summary"]["rule"]["in_words"]),
        where_true(passages, lambda s: labeled.group(1).lower() in s.lower()))

    # 3. the raw file of version 20261031 holds integer counts for the same nuclei and genes
    entry = r2["file_list_entry"]
    nuclei, genes = cmp2["nuclei"], cmp2["genes"]
    facts = [entry["version"] == versions[1], entry["relative_path"].endswith("-%s.h5ad" % raw_word),
             r2["values"]["holds_whole_numbers"] is True, r2["values"]["not_whole_numbers"] == 0,
             commas(nuclei["in_both"]) == numbers[0], nuclei["in_the_raw_file"] == nuclei["in_both"] == nuclei["in_the_recovered_counts_file"],
             commas(genes["in_both"]) == numbers[1], genes["in_the_raw_file"] == genes["in_both"] == genes["in_the_recovered_counts_file"],
             cmp2["same_nuclei_and_genes"] is True]
    add(statements[2], facts,
        "`%s`, `describe_R2.file_list_entry`, `describe_R2.values` and `summary.R2_against_the_recovered_counts`, `nuclei` and `genes`"
        % rel(rv26_path),
        "`%s`, version %s: whole numbers: %s (stored as %s); nuclei in both files %s, genes in both %s; the same nuclei and genes: %s"
        % (Path(entry["relative_path"]).name, entry["version"], r2["values"]["holds_whole_numbers"], r2["values"]["dtype"],
           commas(nuclei["in_both"]), commas(genes["in_both"]), cmp2["same_nuclei_and_genes"]),
        "The file is `%s` (%s bytes). Its %s stored values are whole numbers, from %g to %g. Nuclei: %s in the raw file, %s in "
        "the file of the recovered counts, %s in both, in the same order: %s. Genes: %s, %s and %s, in the same order: %s."
        % (entry["relative_path"], commas(r2["bytes"]), commas(r2["values"]["stored_values_read"]), r2["values"]["smallest"],
           r2["values"]["largest"], commas(nuclei["in_the_raw_file"]), commas(nuclei["in_the_recovered_counts_file"]),
           commas(nuclei["in_both"]), nuclei["same_order"], commas(genes["in_the_raw_file"]),
           commas(genes["in_the_recovered_counts_file"]), commas(genes["in_both"]), genes["same_order"]),
        where_true(passages, lambda s: versions[1] in s))

    # 4. the recovered counts equal them in every stored value
    facts = [commas(stored["of_the_raw_file_read"]) == numbers[2], stored["positions_stored_in_both_and_compared"] == stored["of_the_raw_file_read"],
             stored["positions_stored_in_the_raw_file_only"] == 0, stored["positions_stored_in_the_recovered_counts_file_only"] == 0,
             differ["positions_whose_values_differ_counting_a_position_not_stored_as_0"] == 0,
             cmp2["equal_in_every_value_nucleus_and_gene"] is True]
    add(statements[3], facts,
        "`%s`, `summary.R2_against_the_recovered_counts`, `stored_values`, `differences` and `equal_in_every_value_nucleus_and_gene`"
        % rel(rv26_path),
        "stored values of the raw file %s; compared %s; that differ %d; equal in every value: %s"
        % (commas(stored["of_the_raw_file_read"]), commas(stored["positions_stored_in_both_and_compared"]),
           differ["positions_whose_values_differ_counting_a_position_not_stored_as_0"], cmp2["equal_in_every_value_nucleus_and_gene"]),
        "The raw file stores %s values and the file of the recovered counts %s; %s positions are stored in both and were "
        "compared, %d in the raw file only and %d in the other only; positions whose values differ: %d (sum of the absolute "
        "differences %g)."
        % (commas(stored["of_the_raw_file_read"]), commas(stored["of_the_recovered_counts_file_read"]),
           commas(stored["positions_stored_in_both_and_compared"]), stored["positions_stored_in_the_raw_file_only"],
           stored["positions_stored_in_the_recovered_counts_file_only"],
           differ["positions_whose_values_differ_counting_a_position_not_stored_as_0"], differ["sum_of_absolute_differences"]),
        where_true(passages, lambda s: versions[1] in s))

    # 5. the recovery itself, which lines 186 and 144 state with the number of nuclei (RV5)
    verify, gate = b["verify"], b["gate_summary"]["amended_gate"]
    facts = [commas(verify["nuclei"]) == numbers[0], verify["values_not_reproduced_bit_for_bit"] == 0,
             verify["nuclei_with_a_value_not_reproduced"] == 0, commas(verify["stored_values"]) == numbers[2],
             gate["passes"] is True, gate["nuclei_dropped"] == 0, gate["i_b"]["values_not_reproduced_on_read_back"] == 0,
             kind + "(1 + " in verify["what"], transform in verify["what"]]
    add("The statement of the same passages on the recovery itself: integer counts recovered exactly for all %s nuclei, "
        "every stored value reproduced" % numbers[0], facts,
        "`%s`, `verify` and `gate_summary.amended_gate`" % rel(rv5_path),
        "nuclei %s; stored values %s; values not reproduced bit for bit %d; nuclei with such a value %d; nuclei dropped %d; the gate passes: %s"
        % (commas(verify["nuclei"]), commas(verify["stored_values"]), verify["values_not_reproduced_bit_for_bit"],
           verify["nuclei_with_a_value_not_reproduced"], gate["nuclei_dropped"], gate["passes"]),
        "RV5 read the counts back in full and applied the forward transform (`verify.what`: \"%s\"). The transform that the "
        "texts describe, %s(1 + v) with v the rescaled %s, is the one that this field names: %s."
        % (verify["what"], kind, transform, facts[7] and facts[8]),
        where_true(passages, lambda s: numbers[0] in s and versions[1] not in s))

    further = ["Rows 1 to 4 are the four statements of the brief, in its words; row 5 is the statement on the recovery, which "
               "the same passages make and which rests on the RV5 file. A row holds when every fact named in its note is "
               "found in the result files, at least one of the three passages says it, and no number of the sentences quoted "
               "differs from the result files."]
    for name, body in passages:
        every = sentences(body)
        places = [every.index(s) for s in quoted[name]]
        between = every[min(places):max(places) + 1] if places else []
        numbers = []
        for s in between:
            numbers += [t for t in COMMA.findall(s) + EIGHT.findall(s) if t not in numbers]
        not_quoted = [s for s in between if s not in quoted[name]]
        further.append("%s, each number: the rows quote %d of its %d sentences (sentences %s to %s); the numbers of those "
                       "sentences and of the %d between them that are written with a comma of thousands or with eight "
                       "digits, each with a field that holds it: %s.%s"
                       % (name[:1].upper() + name[1:], len(quoted[name]), len(every),
                          min(places) + 1 if places else "-", max(places) + 1 if places else "-",
                          len(not_quoted),
                          "; ".join("%s (%s)" % (t, field_of_number(t) or "IN NO FIELD OF THE TWO FILES") for t in numbers) or "none",
                          "".join(" Between them, not quoted by a row: %s." % quote(s) for s in not_quoted)))
    further += [
               "The note of %s ends by saying that the plan, the script and the result file of the comparison are in the code "
               "deposit. Not asked, reported: they are tracked at the tip (`%s`: %s; `%s`: %s; the plan block that the result "
               "file names is \"%s\"); what the deposit holds is not checked here, no deposit being made in this pass."
               % (row_id, a["script"], a["script"] in TRACKED, rel(rv26_path), rel(rv26_path) in TRACKED, a["plan"])]
    return rows, further


# ------------------------------------------------------------------------------------------------ point 2

def declarations_entry(names):
    """The entry of the declarations file that names the dataset: its lines joined, and its first and last line."""
    hits = [i for i in range(1, len(DECL)) if any(n in DECL[i] for n in names)]
    if not hits:
        raise RuntimeError("no line of the declarations file names the dataset")
    start = max(i for i in range(1, hits[0] + 1) if DECL[i].startswith("- "))
    end = start
    while end + 1 < len(DECL) and DECL[end + 1].startswith("  "):
        end += 1
    if hits[-1] > end:
        raise RuntimeError("the names of the dataset stand in more than one entry of the declarations file")
    return " ".join(x.strip() for x in DECL[start:end + 1]), start, end


def point_2(text):
    ms_n = int(re.search(r"Line (\d+) of the manuscript", text).group(1))
    a = load_json(RV26)
    entries = a["lists"]["matrix_entries"]
    names = sorted({e["dataset"] for e in entries})
    kinds = sorted({e["kind"] for e in entries})
    versions_of = {n: sorted({e["version"] for e in entries if e["dataset"] == n}) for n in names}
    lists_of = {n: sorted({e["release_list"] for e in entries if e["dataset"] == n}) for n in names}
    change = a["summary"]["name_change"]
    sentence = [s for s in sentences(MS[ms_n]) if any(n in s for n in names)]
    entry, first, last = declarations_entry(names)
    if len(sentence) != 1 or len(names) != 2:
        raise RuntimeError("line %d names the dataset in %d sentences, and the file lists hold %d names" % (ms_n, len(sentence), len(names)))
    prefix = names[0][:[i for i in range(len(names[0]) + 1) if names[1].startswith(names[0][:i])][-1]]      # what the two names share
    rows, read = [], {}
    for place, body in (("line %d of the manuscript" % ms_n, sentence[0]), ("the entry of the declarations file, lines %d to %d" % (first, last), entry)):
        there = sorted(((body.index(n), n) for n in names if n in body))
        named = [n for _, n in there]
        other = [w.rstrip(".,;)") for w in body.split() if w.startswith(prefix) and w.rstrip(".,;)") not in names]
        vers = EIGHT.findall(body)
        kind_named = [k for k in kinds if re.search(r"\b%s\b" % re.escape(k), body)]
        read[place] = (named, vers, kind_named, other, body)
    for place, (named, vers, kind_named, other, body) in read.items():
        pairs = list(zip(named, vers))
        ok_names = len(named) == 2 and not other and sorted(named) == names
        first_entry = [e for e in entries if len(pairs) == 2 and len(kind_named) == 1
                       and (e["dataset"], e["version"], e["kind"]) == (pairs[0][0], pairs[0][1], kind_named[0])]
        ok_first = bool(first_entry) and all(e["checksum"] == a["inputs"]["analysed_matrix"]["md5"] for e in first_entry)
        ok_second = (len(pairs) == 2 and versions_of[pairs[1][0]][0] == pairs[1][1] and pairs[1][1] not in versions_of[pairs[0][0]]
                     and pairs[1][1] > versions_of[pairs[0][0]][-1]
                     and change.get("first_list_with_%s" % pairs[1][0]) == pairs[1][1]
                     and not set(lists_of[pairs[0][0]]) & set(lists_of[pairs[1][0]]))
        verdict = HOLDS if ok_names else NOT
        rows.append(("%s: the two names of the dataset" % (place[:1].upper() + place[1:]), verdict,
                     "`%s`, `lists.matrix_entries` (%d entries of %d file lists), field `dataset`" % (rel(RV26), len(entries), len(a["lists"]["file_lists"])),
                     "names in the passage: %s; names of the dataset in the file lists: %s" % (listed(named), listed(names)),
                     ["%s: the passage reads %s. It names %s; every other word that begins with %s: %s. The entries of the "
                      "file lists carry %d names of the dataset and no other: %s."
                      % (verdict, quote(body), listed("`%s`" % n for n in named), quote(prefix), listed(other) if other else "none",
                         len(names), listed("`%s`" % n for n in names))]))
        verdict = HOLDS if ok_first and ok_second else NOT
        rows.append(("%s: the two versions" % (place[:1].upper() + place[1:]), verdict,
                     "`%s`, `lists.matrix_entries`, fields `dataset`, `kind` and `version`; `summary.name_change`; `inputs.analysed_matrix.md5`" % rel(RV26),
                     "the passage pairs %s; versions in the file lists: %s"
                     % (listed("%s with %s" % p for p in pairs), "; ".join("%s: %s" % (n, listed(versions_of[n])) for n in names)),
                     ["%s: the names and the eight-digit numbers of the passage, taken in the order in which they stand, give "
                      "%s, and the passage names the kind of matrix %s. The file lists hold an entry of that dataset, kind and "
                      "version, and its checksum is the md5 of the matrix that was analyzed: %s (%d lists carry it). The second "
                      "version is the first, and the only one, under the second name, it is later than every version under the "
                      "first name, and no file list carries both names: %s (`summary.name_change`: the last list with `%s` is "
                      "%s, the first with `%s` is %s)."
                      % (verdict, listed("`%s` with %s" % p for p in pairs), listed(kind_named), ok_first, len(first_entry), ok_second,
                         names[0], change.get("last_list_with_%s" % names[0]), names[1], change.get("first_list_with_%s" % names[1]))]))
    same = read[list(read)[0]][:3] == read[list(read)[1]][:3]
    further = ["The two passages give the same names, the same versions and the same kind of matrix: %s." % same,
               "The file lists, as the result file stores them (`summary.versions_listed`): %s."
               % "; ".join("list %s: %s" % (r["release_list"], listed("%s %s" % (n, listed(r[n])) for n in names if r.get(n)))
                           for r in a["summary"]["versions_listed"])]
    return rows, further


# ------------------------------------------------------------------------------------------------ point 3

def point_3(text):
    head = re.match(r"Line (\d+) and line (\d+) of S1 Text, the legend of (S\d+ Fig) and the note of (T\d+), against `([^`]+)`: "
                    r"(.*?)\. And against the inventory: (.*)\.$", text)
    if not head or REPO / head.group(5) != RV27:
        raise RuntimeError("the point is not worded as this check reads it")
    line_a, line_b, figure, row_id = int(head.group(1)), int(head.group(2)), head.group(3), head.group(4)
    statements = head.group(6).split("; ")
    family_ids = re.findall(r"T\d+", head.group(7).split(", and ")[0])
    outside_id = re.findall(r"T\d+", head.group(7).split(", and ")[1])[0]
    d = load_json(RV27)
    rule, six, pairs = d["reading_rule_a"], d["six_type_pairs"], d["pairs"]
    m = [x["m"] for x in six]
    orderings = sorted({x["orderings"] for x in six})
    legend_line = [n for n in range(1, len(MS)) if MS[n].startswith(figure + ". ")][0] + 1
    passages = [("line %d of S1 Text" % line_a, S1[line_a]), ("line %d of S1 Text" % line_b, S1[line_b]),
                ("the legend of %s (line %d of the manuscript)" % (figure, legend_line), MS[legend_line]),
                ("the note of %s" % row_id, S13_ROWS[row_id]["Note"])]
    six_word = [k for k, v in p4.NUMBER_WORDS.items() if v == d["control"]["constants"]["MIN_SHARED_TYPES"]][0]
    anchors = (str(orderings[0]), "%s types" % six_word, "%s-type" % six_word, "%g" % rule["alpha"])
    found = where_true(passages, lambda s: any(x in s for x in anchors))
    tokens_of = {name: [t for s in ss for t in p4.tokens(s)] for name, ss in found}
    tracked = rel(RV27) in TRACKED
    rows = []

    def printed_by(*numbers):
        return listed([name for name, toks in tokens_of.items() if all(str(x) in toks for x in numbers)]) or "none"

    def add(statement, facts, fields, value, detail, numbers):
        where = printed_by(*numbers)
        verdict = HOLDS if all(facts) and where != "none" and tracked else NOT
        rows.append((statement, verdict, "`%s`, %s" % (rel(RV27), fields), value,
                     ["%s: %s Passages whose sentences on the control print %s: %s." % (verdict, detail, listed(numbers), where)]))

    n_types = [p["recomputed"]["n_types"] for p in pairs]
    brief = integers(statements[0].replace(six_word, str(p4.NUMBER_WORDS[six_word])))
    add(statements[0], [rule["six_type_pairs"] == len(six) == sum(n == min(n_types) for n in n_types) == brief[0],
                        rule["pairs_with_more_than_six_types"] == sum(n > min(n_types) for n in n_types) == brief[2],
                        min(n_types) == brief[1]],
        "`reading_rule_a.six_type_pairs`, `reading_rule_a.pairs_with_more_than_six_types`, `pairs[*].recomputed.n_types`",
        "pairs on %d types: %d; on more: %d; types of a pair: %d to %d" % (min(n_types), rule["six_type_pairs"],
                                                                        rule["pairs_with_more_than_six_types"], min(n_types), max(n_types)),
        "The file holds %d pairs, %d of them on %d types (the list `six_type_pairs` has %d) and %d on more (%d to %d types)."
        % (len(pairs), rule["six_type_pairs"], min(n_types), len(six), rule["pairs_with_more_than_six_types"],
           min(n for n in n_types if n > min(n_types)), max(n_types)),
        (rule["six_type_pairs"], rule["pairs_with_more_than_six_types"]))

    of = [int(x) for x in re.findall(r"(\d+) of %d" % orderings[0], statements[1])]
    exact = all(abs(x["exact_p"] - x["m"] / x["orderings"]) < 1e-12 for x in six)
    add(statements[1], [orderings == [integers(statements[1])[1]], [min(m), max(m)] == of, exact,
                        abs(rule["exact_p_smallest"] - min(m) / orderings[0]) < 1e-12, abs(rule["exact_p_largest"] - max(m) / orderings[0]) < 1e-12],
        "`six_type_pairs[*].m`, `.orderings` and `.exact_p`; `reading_rule_a.exact_p_smallest` and `.exact_p_largest`",
        "m of the %d pairs: %s; orderings %s; smallest %d, largest %d" % (len(six), listed(m), listed(orderings), min(m), max(m)),
        "For each of the %d pairs the file gives the number m of the %d orderings with a distance at or below the observed one, "
        "the identity included, and the exact p is m over %d in every pair: %s. The smallest p is %.4g and the largest %.4g."
        % (len(six), orderings[0], orderings[0], exact, rule["exact_p_smallest"], rule["exact_p_largest"]),
        (min(m), max(m), orderings[0]))

    below = [x["pair_id"] for x in six if x["exact_p"] < rule["alpha"]]
    brief = integers(statements[2])
    add(statements[2], [len(below) == rule["six_type_pairs_that_pass"] == brief[0], len(six) == brief[1], "%g" % rule["alpha"] in statements[2]],
        "`six_type_pairs[*].exact_p` against `reading_rule_a.alpha`; `reading_rule_a.six_type_pairs_that_pass`",
        "exact p below %g: %d of %d (m of those: %s)" % (rule["alpha"], len(below), len(six), listed(sorted(x["m"] for x in six if x["pair_id"] in below))),
        "A pair is below %g when its m is at most %d (%d over %d is %.5f, %d over %d is %.5f)."
        % (rule["alpha"], max(x["m"] for x in six if x["pair_id"] in below), max(x["m"] for x in six if x["pair_id"] in below), orderings[0],
           max(x["exact_p"] for x in six if x["pair_id"] in below), min(x["m"] for x in six if x["pair_id"] not in below), orderings[0],
           min(x["exact_p"] for x in six if x["pair_id"] not in below)),
        (len(below), "%g" % rule["alpha"]))

    stored_below = [p["pair_id"] for p in pairs if p["recomputed"]["n_types"] == min(n_types) and p["stored"]["p_value"] < rule["alpha"]]
    verdicts = {v["pair_id"]: v for v in rule["verdicts"]}
    add(statements[3], [sorted(stored_below) == sorted(below), rule["pairs_whose_verdict_differs_from_the_stored_one"] == [],
                        all(verdicts[x]["passes"] == verdicts[x]["stored_p_below_%g" % rule["alpha"]] for x in verdicts),
                        rule["the_count_is_that_of_the_stored_p_values"] is True],
        "`pairs[*].stored.p_value` against `six_type_pairs[*].exact_p`; `reading_rule_a.verdicts` and `.pairs_whose_verdict_differs_from_the_stored_one`",
        "six-type pairs with a stored p below %g: %d; the same pairs as by the exact p: %s; pairs whose verdict differs: %d"
        % (rule["alpha"], len(stored_below), sorted(stored_below) == sorted(below), len(rule["pairs_whose_verdict_differs_from_the_stored_one"])),
        "The stored p-values are those of %s random relabelings (`control.constants.N_PERMUTATIONS`) in `%s`. The %d pairs: %s."
        % (commas(d["control"]["constants"]["N_PERMUTATIONS"]), d["control"]["stored_results"], len(below), listed(sorted(below))),
        (len(below),))

    brief = integers(statements[4])
    passing = [v["pair_id"] for v in rule["verdicts"] if v["passes"]]
    add(statements[4], [rule["pairs_that_pass"] == len(passing) == brief[0], rule["pairs"] == len(pairs) == brief[1],
                        rule["pairs_with_a_stored_p_below_%g" % rule["alpha"]] == brief[0]],
        "`reading_rule_a.pairs_that_pass`, `.pairs` and `.verdicts`", "pairs that pass: %d of %d (six-type %d, more than six types %d)"
        % (rule["pairs_that_pass"], rule["pairs"], rule["six_type_pairs_that_pass"], rule["pairs_with_more_than_six_types_that_pass"]),
        "By the rule of the result file a six-type pair passes on its exact p and a pair on more types on its stored p, each "
        "below %g: %d and %d. The cell \"Raw p\" of %s in S13 Table reads \"%s\"."
        % (rule["alpha"], rule["six_type_pairs_that_pass"], rule["pairs_with_more_than_six_types_that_pass"], row_id, S13_ROWS[row_id]["Raw p"]),
        (rule["pairs_that_pass"],))

    # the inventory
    shape = {(INVENTORY[t]["class"], INVENTORY[t]["test_type"], INVENTORY[t]["n"]) for t in family_ids}
    like = sorted(t for t, r in INVENTORY.items() if (r["class"], r["test_type"], r["n"]) in shape)
    count_word = [w for w in p4.NUMBER_WORDS if re.search(r"\bare %s\b" % w, head.group(7))]
    ok = len(shape) == 1 and like == sorted(family_ids) and len(count_word) == 1 and p4.NUMBER_WORDS[count_word[0]] == len(like)
    verdict = HOLDS if ok else NOT
    one = sorted(shape)[0]
    rows.append((head.group(7).split(", and ")[0], verdict, "`%s`, columns `class`, `test_type` and `n`" % rel(INVENTORY_FILE),
                 "rows of class \"%s\" with test type \"%s\" and n = %s: %s" % (one[0], one[1], one[2], listed(like)),
                 ["%s: the rows that the brief names have one class, one test type and one n between them: %s. The rows of the "
                  "closed inventory with that class, test type and n are %d: %s. Their raw p: %s."
                  % (verdict, len(shape) == 1, len(like), listed(like),
                     "; ".join("%s %s (%s)" % (t, INVENTORY[t]["raw_p"], INVENTORY[t]["raw_p_how"].split(",")[0]) for t in like))]))
    row = INVENTORY[outside_id]
    ok = row["class"] in head.group(7) and row["significance_status"] in head.group(7) and row["class"] != one[0]
    verdict = HOLDS if ok else NOT
    rows.append((head.group(7).split(", and ")[1], verdict, "`%s`, row %s, columns `class` and `significance_status`" % (rel(INVENTORY_FILE), outside_id),
                 "class \"%s\"; significance status \"%s\"; cells %s, passing %s" % (row["class"], row["significance_status"], row["cells"], row["cells_passing"]),
                 ["%s: the row has the class \"%s\" and the status \"%s\" (membership: \"%s\"). S13 Table shows it with the class "
                  "\"%s\" and \"%s\"." % (verdict, row["class"], row["significance_status"], row["membership_ground"],
                                        S13_ROWS[outside_id]["Class"], S13_ROWS[outside_id]["Significance status"])]))

    # line 148 gives the exact p of the four family rows as well
    family_sentence = [s for s in sentences(S1[line_b]) if len(re.findall(r"\d+ of %d" % orderings[0], s)) == len(family_ids)]
    in_text = sorted(int(x) for s in family_sentence for x in re.findall(r"(\d+) of %d" % orderings[0], s))
    in_inventory = sorted(round(float(INVENTORY[t]["raw_p"]) * orderings[0]) for t in family_ids)
    rounded = [x for s in family_sentence for x in re.findall(r"\d+ of %d \((0\.\d+)\)" % orderings[0], s)]
    two_digits = sorted("%.2g" % (k / orderings[0]) for k in in_inventory)
    verdict = HOLDS if len(family_sentence) == 1 and in_text == in_inventory and sorted(rounded) == two_digits else NOT
    rows.append(("Line %d of S1 Text, the exact p-values of the four comparisons of the family (not listed by the brief; the "
                 "line gives them beside those of the control)" % line_b, verdict,
                 "`%s`, column `raw_p` of %s" % (rel(INVENTORY_FILE), listed(family_ids)),
                 "in the line: %s of %d; raw p of the rows times %d: %s" % (listed(in_text), orderings[0], orderings[0], listed(in_inventory)),
                 ["%s: the sentence reads %s. The decimals in its parentheses are the fractions at two significant digits: %s "
                  "(%s against %s)." % (verdict, quote(family_sentence[0]) if family_sentence else "not found",
                                         sorted(rounded) == two_digits, listed(sorted(rounded)), listed(two_digits))]))

    known = {str(x) for x in (rule["six_type_pairs"], rule["pairs_with_more_than_six_types"], rule["pairs"], rule["pairs_that_pass"],
                               rule["six_type_pairs_that_pass"], orderings[0], min(m), max(m), d["control"]["constants"]["N_PERMUTATIONS"],
                               d["control"]["constants"]["MIN_SHARED_TYPES"], len(family_ids))}
    known |= {"%g" % rule["alpha"], "%.2g" % rule["exact_p_smallest"], "%.2g" % rule["exact_p_largest"]} | {str(x) for x in in_inventory} | set(two_digits)
    further = ["The sentences of the four passages that hold \"%s\", \"%s\", \"%s\" or \"%s\", with their numbers as the text writes "
               "them (a number word turned into digits). A number is marked when it is not one that this point confirms: the "
               "counts and bounds of rows 1 to 5, the exact p-values of row 8 with their fractions, %s relabelings and the rule "
               "of %d shared types." % (anchors + (commas(d["control"]["constants"]["N_PERMUTATIONS"]), d["control"]["constants"]["MIN_SHARED_TYPES"]))]
    for name, ss in found:
        for s in ss:
            toks = p4.tokens(re.sub(r"\(section \d+\)", " ", s))
            other = [t for t in toks if t.replace(",", "") not in known]
            sections = re.findall(r"\(section (\d+)\)", s)
            heads = [(k, [S1[i] for i in range(1, len(S1)) if S1[i].startswith("%s. " % k)]) for k in sections]
            further.append("%s: %s Numbers: %s. Not of this point: %s.%s"
                           % (name[:1].upper() + name[1:], quote(s), listed(toks), listed(other) if other else "none",
                              "".join(" It points to section %s, which S1 Text heads %s." % (k, quote(h[0]) if len(h) == 1 else "(not found once)")
                                      for k, h in heads)))
    further.append("The numbers marked as not of this point belong to statements of the same sentences that earlier passes "
                   "confirmed; they are not confirmed again here.")
    heads = [(n, int(re.match(r"^(\d{1,2})\. ", S1[n]).group(1))) for n in range(1, len(S1)) if re.match(r"^\d{1,2}\. \S", S1[n])]
    section = {n: [k for at, k in heads if at <= n][-1] for n in (line_a, line_b)}
    refs = {n: [int(k) for k in re.findall(r"\(section (\d+)\)", S1[n])] for n in (line_a, line_b)}
    further.append("The two lines of S1 Text point to each other. Line %d stands in section %d and names section %s; line %d stands "
                   "in section %d and names section %s. Each names the section of the other: %s."
                   % (line_a, section[line_a], listed(refs[line_a]) or "none", line_b, section[line_b], listed(refs[line_b]) or "none",
                      section[line_b] in refs[line_a] and section[line_a] in refs[line_b]))
    return rows, further


# ------------------------------------------------------------------------------------------------ point 4

WRITERS = ("savez", "savez_compressed", "save", "to_csv", "dump", "write_text", "write_bytes")


def aggregate_writers():
    """The tracked scripts that hold a call which writes a file whose name the code gives as an aggregate file:
    {script: [(line, the method, the names or templates)]}."""
    out = {}
    for name in sorted(TRACKED):
        path = REPO / name
        if not name.endswith(".py") or not path.is_file():
            continue
        source = path.read_text(encoding="utf-8", errors="replace")
        if "agg_" not in source:
            continue
        try:
            tree = ast.parse(source)
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in WRITERS:
                names = [h for _, t in p4.strings_with_agg(node) for h in p4.AGG_FILE.findall(t)]
                if names:
                    out.setdefault(name, []).append((node.lineno, node.func.attr, names))
    return out


def by_other_ways(path, run_script, run_script_reads_the_four):
    """How a script comes to aggregate files beside the names that its own strings give: the class Agg of another
    file called through a namespace, and another script whose source it runs with lines replaced. Returns the names
    that the calls open, what could not be read, and a sentence for the note."""
    _, tree = parse(path)
    names, problems, parts = {}, [], []
    through = sorted((n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Subscript)
                      and isinstance(n.func.slice, ast.Constant) and n.func.slice.value == "Agg"), key=lambda n: (n.lineno, n.col_offset))
    for call in through:
        inside = [f for f in ast.walk(tree) if isinstance(f, ast.FunctionDef) and f.lineno <= call.lineno <= f.end_lineno]
        files = sorted({s for f in inside for s in p4.strings_in_order(f) if s.endswith(".py")})
        found = sorted(p for f in files for p in CC.rglob(f))
        cls = [(c, p) for p in found for c in p4.classes(parse(p)[1], "Agg")]
        if len(cls) != 1:
            problems.append("line %d: the class Agg behind `%s` is found %d times" % (call.lineno, ast.unparse(call), len(cls)))
            continue
        params, defaults = p4.init_of(cls[0][0])
        values = dict(defaults)
        values.update(zip(params, [ast.literal_eval(a) for a in call.args]))
        opened = [f.format(**values) for _, f in p4.named_files(cls[0][0])[0] if "{" in f]
        for name in opened:
            names.setdefault(name, []).append(call.lineno)
        parts.append("`%s` (line %d) opens %s by the class Agg of `%s` (lines %d to %d there), whose source the script compiles "
                     "without running that file" % (ast.unparse(call), call.lineno, listed("`%s`" % n for n in opened), rel(cls[0][1]),
                                                    cls[0][0].lineno, cls[0][0].end_lineno))
    subs = module_constants(tree).get("SUBS")
    runs = [n for n in tree.body if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str)
            and ".replace(" in n.value.value and "exec(compile(" in n.value.value]
    ran = [n for n in ast.walk(tree) if isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Constant)
           and isinstance(n.value, ast.Name) and n.value.id == "SCRIPT"]
    table = [n.value for n in tree.body if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "SCRIPT"
             and isinstance(n.value, ast.Dict)]
    by_key = {k.value: p4.strings_in_order(v)[-1] for k, v in zip(table[0].keys, table[0].values)} if len(table) == 1 else {}
    started = sorted({by_key.get(n.slice.value) for n in ran if any(
        isinstance(c, ast.Call) and n in list(ast.walk(c)) and any(isinstance(a, ast.Name) and a.id == "SUBS" for a in ast.walk(c))
        for c in ast.walk(tree))})
    if subs is None or len(runs) != 1 or started != [run_script.name]:
        problems.append("the lines that the script replaces in the source it runs, or the script it runs them in, are not found")
    else:
        changes = set()
        for old, new in subs[0]:
            a, b = re.findall(r"\w+", old), re.findall(r"\w+", new)
            changes |= {(x, y) for x, y in zip(a, b) if x != y} if len(a) == len(b) else {("?", "?")}
        if len(changes) != 1:
            problems.append("the replaced lines differ from the lines they replace in more than one name: %s" % sorted(changes))
        elif not run_script_reads_the_four:
            problems.append("the script whose source is run reads other files than the four (the row above)")
        else:
            parts.append("it runs the source of `%s` in a process of its own, by the code of the constant `%s` (lines %d to %d), with "
                         "the %d lines of `SUBS` (line %d) replaced; each differs from the line it replaces in one name only, `%s` for "
                         "`%s`, the folder that holds the aggregates, so that run reads the files that the row above finds for that "
                         "script" % (rel(run_script), runs[0].targets[0].id, runs[0].lineno, runs[0].end_lineno, len(subs[0]), subs[1],
                                     sorted(changes)[0][1], sorted(changes)[0][0]))
    return names, problems, (" Beside its own strings: %s." % "; and ".join(parts)) if parts else ""


def point_4(text):
    ms_n = int(re.search(r"Line (\d+) of the manuscript", text).group(1))
    scripts = [REPO / s for s in re.findall(r"`([^`]+\.py)`", text)]
    if len(scripts) != 3 or scripts[2] != PULL:
        raise RuntimeError("the point does not name two scripts of the check and the script that pulls the aggregates")
    sizes, total, item_line, confirmed_line, build_place, _ = p4.four_of_the_lookup()
    wanted = set(sizes)
    sentence = [s for s in sentences(MS[ms_n]) if "aggregate" in s]
    rows, got_by = [], {}
    for label, path in (("`%s` reads the four files of cap 10000 and no other aggregate file" % rel(scripts[0]), scripts[0]),
                        ("`%s` reads the four files of cap 10000 and no other aggregate file" % rel(scripts[1]), scripts[1]),
                        ("The build of Fig 5, `%s`, reads the four files of cap 10000 and no other aggregate file" % rel(FIG5_BUILD), FIG5_BUILD)):
        read = aggregates_read(path)
        got = set(read["names"])
        more = ""
        if path == scripts[1]:                   # this script runs the first one and calls a class through a namespace
            names, problems, more = by_other_ways(path, scripts[0], got_by[scripts[0]] == wanted)
            got |= set(names)
            read["problems"] += problems
        got_by[path] = got
        verdict = HOLDS if got == wanted and not read["problems"] and rel(path) in TRACKED else NOT if got != wanted else CANNOT
        rows.append((label, verdict, "`%s`, read as a syntax tree; `%s`, line %d (the four files)" % (rel(path), rel(p4.DEPOSIT_LOOKUP), confirmed_line),
                     "aggregate files read: %d (%s); of the four: %d; any other: %s"
                     % (len(got), listed(sorted(got)), len(got & wanted), listed(sorted(got - wanted)) if got - wanted else "none"),
                     ["%s: tracked at the tip: %s. %s.%s%s" % (verdict, rel(path) in TRACKED, how_read(read)[:1].upper() + how_read(read)[1:],
                                                                 more, "".join(" Could not be read as a constant: %s." % p for p in read["problems"]))]))

    _, tree = parse(PULL)
    constants = module_constants(tree)
    writer = function(tree, "combine")
    templates = sorted({h for node in ast.walk(writer) if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                        and node.func.attr in WRITERS for _, t in p4.strings_with_agg(node) for h in p4.AGG_FILE.findall(t)})
    tags = [ast.literal_eval(c.args[0]) for c in calls(tree, "combine")]
    caps = constants["CAPS"][0]
    loops = [n for n in ast.walk(writer) if isinstance(n, ast.For) and ast.unparse(n.iter) == "CAPS"]
    written = sorted({t.format(tag=tag, cap=cap) for t in templates for tag in tags for cap in caps})
    others = sorted(set(written) - wanted)
    other_caps = sorted({cap for cap in caps for f in others if "cap%d" % cap in f})
    split_pair = [f for f in others if "cap" not in f]
    network = sorted({ast.unparse(n.func) for n in ast.walk(tree) if isinstance(n, ast.Call) and "census" in ast.unparse(n.func)})
    writers = aggregate_writers()
    ok = (rel(PULL) in TRACKED and wanted <= set(written) and len(split_pair) == 2 and len(other_caps) == len(caps) - 1
          and len(loops) == 1 and list(writers) == [rel(PULL)])
    verdict = HOLDS if ok else NOT if rel(PULL) not in TRACKED or not others else CANNOT
    rows.append(("`%s` is tracked at the tip and is the script that writes the aggregate files of the other caps and the "
                 "cell-split pair" % rel(PULL), verdict, "`%s`, read as a syntax tree and not run (function `combine`, lines %d to %d; "
                 "`CAPS`, line %d)" % (rel(PULL), writer.lineno, writer.end_lineno, constants["CAPS"][1]),
                 "tracked: %s; files it writes: %d; of them the four: %d; of the other caps (%s): %d; the cell-split pair: %d; "
                 "other tracked scripts that write an aggregate file: %d"
                 % (rel(PULL) in TRACKED, len(written), len(wanted & set(written)), listed(other_caps), len(others) - len(split_pair),
                    len(split_pair), len([w for w in writers if w != rel(PULL)])),
                 ["%s: the function `combine` writes files by %d templates (%s), once for each cap of `CAPS = %r` (the loop of line "
                  "%s) where the template names a cap, and it is called for %s. That gives %d files: the four that the two checks "
                  "and the build of Fig 5 read, and %d more, %s. The script takes its cells from the network (it calls %s), so "
                  "it was read and not run. Tracked scripts with a call that writes a file under an aggregate name: %s."
                  % (verdict, len(templates), listed("`%s`" % t for t in templates), caps, listed(n.lineno for n in loops),
                     listed("`%s`" % t for t in tags), len(written), len(others), listed("`%s`" % f for f in others),
                     listed("`%s`" % x for x in network) if network else "no census function",
                     "; ".join("`%s` (%s)" % (w, listed("line %d, `%s`" % (n, how) for n, how, _ in hits)) for w, hits in writers.items()) or "none")]))
    further = ["The sentence of line %d: %s" % (ms_n, " / ".join(quote(s) for s in sentence) if sentence else "not found"),
               "The four files are those that `%s` lists (line %d): %s; %s B together. Point 1 of the fourth pass "
               "(`TO_CONFIRM_brief10a_pass4.md`) found them for the first script and for the build of Fig 5; the second script "
               "is new to this point." % (rel(p4.DEPOSIT_LOOKUP), confirmed_line, listed("`%s`" % n for n in sorted(sizes)), commas(total)),
               "Not asked, reported. The four files are themselves written by the same script, with the others; \"the other "
               "aggregates are written by the deposited code\" is so far true of every aggregate file. Whether the deposit holds "
               "the script is not checked here."]
    return rows, further


# ------------------------------------------------------------------------------------------------ point 5

def point_5(text):
    number = int(re.search(r"Line (\d+) of S1 Text", text).group(1))
    phrase = re.search(r"\"([^\"]+)\"", text).group(1)
    triple = [int(x) for x in re.search(r"\((\d+), (\d+) and (\d+)\)", text).groups()]
    data = load_json(REPO / "analysis/redteam/revision" / re.search(r"`([^`]+\.json)`", text).group(1))
    changes = data["rank1_driver_changes_no_rule"]
    versions = ("A", "B", "C")
    same = [changes[v]["same_rank1_gene_as_unadjusted_all_cells"] for v in versions]
    low, high, total = integers(phrase)
    kept = data["kept_under_B_and_C"]
    tracked = rel(RV14) in TRACKED
    sentence = [s for s in sentences(S1[number]) if phrase in s]
    rows = []
    ok = len(sentence) == 1 and S1[number].count(phrase) == 1 and same == triple and (min(same), max(same)) == (low, high) and tracked
    verdict = HOLDS if ok else NOT
    rows.append((quote(phrase), verdict, "`%s`, fields `rank1_driver_changes_no_rule.A`, `.B` and `.C`, `same_rank1_gene_as_unadjusted_all_cells`" % rel(RV14),
                 "printed %d to %d; stored %s; the brief gives %s" % (low, high, listed(same), listed(triple)),
                 ["%s: the words stand once in line %d, in the sentence %s. The number of types whose strongest gene under a version "
                  "is that of the unadjusted run on all cells is %s: %d to %d. The result file is tracked at the tip: %s."
                  % (verdict, number, quote(sentence[0]) if sentence else "(not found)",
                     listed("%d under %s" % (n, v) for n, v in zip(same, versions)), min(same), max(same), tracked)]))
    ok = kept["types_kept"] == total and tracked
    verdict = HOLDS if ok else NOT
    rows.append(("Versions B and C keep %d types" % total, verdict, "`%s`, field `kept_under_B_and_C.types_kept`" % rel(RV14),
                 "types kept under B and C: %d; the phrase names %d" % (kept["types_kept"], total),
                 ["%s: versions B and C drop cells and no type: they keep %d types and %s human and %s mouse cells of %s and %s."
                  % (verdict, kept["types_kept"], commas(kept["cells_kept"]["human"]), commas(kept["cells_kept"]["mouse"]),
                     commas(kept["cells_all"]["human"]), commas(kept["cells_all"]["mouse"]))]))
    return rows, []


# ------------------------------------------------------------------------------------------------ point 6

TABLE_FILE = re.compile(r"^tables/S\d+_Table\.(?:xlsx|csv)$")
THE_TEXTS = ("text/manuscript_combined.txt", "text/S1_Text.txt", "text/S2_Text.txt", "fields/declarations_revised.txt")
REVIEW_COPIES = ("review/CellWarp_PLOSONE_manuscript_revised.docx", "review/CellWarp_PLOSONE_review_revised.pdf")
MARKUP_COPY = "review/CellWarp_PLOSONE_manuscript_markup.docx"
NO_TEXT = (".png", ".npy", ".npz", ".gz", ".zip", ".jpg", ".jpeg", ".tif", ".tiff", ".pyc")


def paragraphs_of(path):
    doc = Document(str(path))
    return list(doc.paragraphs) + [p for t in doc.tables for row in t.rows for c in row.cells for p in c.paragraphs]


def text_of(path):
    """The text of a file by its kind, blanks and line breaks taken out (a DOI holds none); None for a file with no
    text to search (an image, an array)."""
    suffix = path.suffix.lower()
    if suffix in NO_TEXT:
        return None
    if suffix == ".xlsx":
        book = openpyxl.load_workbook(path, read_only=True)
        text = "\n".join(str(c) for ws in book.worksheets for row in ws.iter_rows(values_only=True) for c in row if c is not None)
    elif suffix == ".docx":
        text = "\n".join(p.text for p in paragraphs_of(path))
    elif suffix == ".pdf":
        text = "\n".join(page.get_text() for page in fitz.open(str(path)))
    else:
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            return None
    return re.sub(r"\s+", "", text)


def kind_of_text(name):
    """What a file of the revision folder is for point 6: a revised text of one of four kinds, or a record (None)."""
    if name in THE_TEXTS:
        return "the three texts and the declarations file"
    if name == "fields/ABSTRACT.txt":
        return "the abstract as a field"
    if TABLE_FILE.match(name):
        return "the tables"
    if name in REVIEW_COPIES:
        return "the review copies of the revised text"
    if name.startswith("figures/out/") and name.endswith(".pdf"):
        return "the figures"
    return None


def point_6(text):
    dois = re.findall(r"`(10\.\d+/zenodo\.\d+)`", text)
    ms_n = int(re.search(r"line (\d+) of the manuscript", text).group(1))
    not_checked = [s for s in sentences(text) if "network" in s]
    if len(dois) != 2 or len(not_checked) != 1:
        raise RuntimeError("the point does not name two DOIs and say what is not checked")
    new, old = dois
    counts, unread = {}, []
    for path in sorted(p for p in REV.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store"):
        body = text_of(path)
        if body is None:
            unread.append(path.suffix.lower())
            continue
        name = path.relative_to(REV).as_posix()
        counts[name] = (body.count(new), body.count(old))
    in_ms = [n for n in range(1, len(MS)) if new in MS[n]]
    in_decl = [n for n in range(1, len(DECL)) if new in DECL[n]]
    old_ms = [n for n in range(1, len(MS)) if old in MS[n]]
    old_decl = [n for n in range(1, len(DECL)) if old in DECL[n]]
    rows = []
    ok = in_ms == [ms_n] and MS[ms_n].count(new) == 1 and counts[THE_TEXTS[0]][0] == 1
    verdict = HOLDS if ok else NOT
    sentence = [s for s in sentences(MS[ms_n]) if new in s]
    rows.append(("`%s` stands once in line %d of the manuscript" % (new, ms_n), verdict, "`%s`, line %d" % (rel(TEXT / "manuscript_combined.txt"), ms_n),
                 "times in line %d: %d; lines of the manuscript that hold it: %s" % (ms_n, MS[ms_n].count(new), listed(in_ms) or "none"),
                 ["%s: the sentence reads %s" % (verdict, " / ".join(quote(s) for s in sentence) or "(not found)")]))
    ok = len(in_decl) == 1 and counts[THE_TEXTS[3]][0] == 1
    verdict = HOLDS if ok else NOT
    rows.append(("`%s` stands once in the declarations file" % new, verdict, "`%s`%s" % (rel(FIELDS / "declarations_revised.txt"),
                                                                                       ", line %s" % listed(in_decl) if in_decl else ""),
                 "times in the file: %d; lines that hold it: %s" % (counts[THE_TEXTS[3]][0], listed(in_decl) or "none"),
                 ["%s: the line reads %s. It stands in the section headed %s."
                  % (verdict, " / ".join(quote(DECL[n].strip()) for n in in_decl) or "(not found)",
                     " / ".join(quote([DECL[i] for i in range(1, n) if DECL[i].startswith("SECTION ")][-1]) for n in in_decl) or "-")]))
    ok = not old_ms and not old_decl and counts[THE_TEXTS[0]][1] == 0 and counts[THE_TEXTS[3]][1] == 0
    verdict = HOLDS if ok else NOT
    rows.append(("`%s` stands in neither" % old, verdict, "the same two files, every line",
                 "times in the manuscript: %d; in the declarations file: %d" % (counts[THE_TEXTS[0]][1], counts[THE_TEXTS[3]][1]),
                 ["%s: lines of the manuscript that hold it: %s; lines of the declarations file: %s."
                  % (verdict, listed(old_ms) or "none", listed(old_decl) or "none")]))
    groups = {}
    for name, (n_new, n_old) in counts.items():
        kind = kind_of_text(name)
        if kind:
            groups.setdefault(kind, []).append((name, n_new, n_old))
    others = [(name, n_new, n_old) for kind, files in groups.items() for name, n_new, n_old in files
              if name not in (THE_TEXTS[0], THE_TEXTS[3])]
    with_old = [(name, n_old) for name, _, n_old in others if n_old]
    verdict = HOLDS if not with_old and len(groups) == 5 else NOT
    rows.append(("`%s` stands in no other revised text" % old, verdict,
                 "the %d other files of `%s` that hold revised text: %s" % (len(others), rel(REV), "; ".join(
                     "%s (%d)" % (kind, len([f for f in files if f[0] not in (THE_TEXTS[0], THE_TEXTS[3])])) for kind, files in groups.items())),
                 "files that hold it: %s" % (listed("`%s` (%d)" % x for x in with_old) or "none"),
                 ["%s: searched as text with the blanks and line breaks taken out, so that a DOI broken over two lines of a page "
                  "would be found: S1 Text, S2 Text, the abstract as a field, the %d tables (every cell of every sheet), the revised "
                  "DOCX and the review PDF, and the text layers of the %d figure files. The new DOI in those files: %s."
                  % (verdict, len(groups.get("the tables", [])), len(groups.get("the figures", [])),
                     listed("`%s` (%d)" % (name, n_new) for name, n_new, _ in others if n_new) or "in none")]))

    records = [(name, n_new, n_old) for name, (n_new, n_old) in counts.items() if kind_of_text(name) is None and (n_new or n_old)]
    struck = []
    for p in paragraphs_of(REVIEW / Path(MARKUP_COPY).name):
        for run in p.runs:
            if old.split(".")[-1] in run.text or new.split(".")[-1] in run.text:
                struck.append(("the old one" if old.split(".")[-1] in run.text else "the new one",
                               "struck through" if run.font.strike else "underlined" if run.font.underline else "plain"))
    found = subprocess.run(["git", "grep", "-l", "-F", "-e", old, "-e", new, "HEAD", "--"], cwd=REPO, capture_output=True, text=True)
    elsewhere = sorted(x.split(":", 1)[1] for x in found.stdout.split("\n") if x and not x.split(":", 1)[1].startswith(rel(REV) + "/"))
    holds_old = [x for x in elsewhere if old in (REPO / x).read_text(encoding="utf-8", errors="replace")]
    holds_new = [x for x in elsewhere if new in (REPO / x).read_text(encoding="utf-8", errors="replace")]
    further = ["The brief: %s Nothing was sent to or read from the network in this pass." % quote(not_checked[0]),
               "The files of `%s` that were searched: %d; files with no text to search (%s): %d. A file counts as revised text when "
               "it is one of the three texts, the declarations file, the abstract as a field, a table (`tables/S<n>_Table`), the "
               "revised DOCX, the review PDF or a figure file of `figures/out/`. Every other file is a record of the build."
               % (rel(REV), len(counts), listed(sorted(set(unread))), len(unread)),
               "Records of the build that hold either DOI (times the new one, times the old one): %s. These are the input files "
               "(which give the old DOI as the text to be replaced), the submitted declarations, the diffs and the comparisons "
               "with earlier builds, and the markup copy, which shows the submitted words struck through."
               % "; ".join("`%s` (%d, %d)" % x for x in records),
               "In the markup copy, the runs that hold the digits of either DOI: %s."
               % (listed(sorted("%s, %s" % x for x in set(struck))) or "none"),
               "Not asked, reported. Tracked files outside `%s` that hold the old DOI: %d (%s); that hold the new DOI: %d%s. They "
               "are submitted, deposited or canonical files, or records of earlier briefs; none is a revised text and none is "
               "touched by this pass."
               % (rel(REV), len(holds_old), listed("`%s`" % x for x in holds_old[:14]) + (" and %d more" % (len(holds_old) - 14) if len(holds_old) > 14 else ""),
                  len(holds_new), " (%s)" % listed("`%s`" % x for x in holds_new[:8]) if holds_new else "")]
    return rows, further


# ------------------------------------------------------------------------------------------------ point 7

def point_7(text):
    found = re.match(r"The legend of (Fig \d+) \(line (\d+)\): \"([\d.]+)\" against `([^`]+)`, `([^`]+)`, at (\w+) decimals, "
                     r"and against what panel ([A-F]) prints\.$", text)
    if not found:
        raise RuntimeError("the point is not worded as this check reads it")
    figure, number, printed, path, field, word, panel = found.groups()
    number = int(number)
    value = p4.field_of(load_json(REPO / path), field)
    decimals = len(printed.split(".")[1])
    part = legend_parts(MS[number]).get(panel, "")
    sentence = [s for s in sentences(MS[number]) if printed in s]
    rows = []
    ok = (MS[number].count(printed) == 1 and printed in part and decimals == p4.NUMBER_WORDS[word] and rounded(value, decimals) == printed
          and "%.*f" % (decimals, value) == printed and path in TRACKED)
    verdict = HOLDS if ok else NOT
    rows.append(("%s in the legend of %s against the stored distance at %s decimals" % (quote(printed), figure, word), verdict,
                 "`%s`, field `%s`" % (path, field), "printed %s; stored %r, at %d decimals %s" % (printed, value, decimals, rounded(value, decimals)),
                 ["%s: the number stands %d time in line %d, in the part of the legend on panel %s: %s. The sentence: %s. The result "
                  "file is tracked at the tip: %s."
                  % (verdict, MS[number].count(printed), number, panel, printed in part, " / ".join(quote(s) for s in sentence), path in TRACKED)]))
    entries = [e for e in drawn(figure, panel) if e["as_drawn"] == printed]
    lines = lines_with(figure_pdf(figure), printed)
    ok = (len(entries) == 1 and entries[0]["file"] == path and entries[0]["field"] == field and len(lines) == 1 and lines[0][2] == panel)
    verdict = HOLDS if ok else NOT
    rows.append(("What panel %s prints" % panel, verdict,
                 "`%s`, page 1, the text layer; `%s`, the entry of %s, panel %s, drawn as %s"
                 % (rel(figure_pdf(figure)), rel(FIGURES / "figure_values.json"), figure, panel, printed),
                 "lines of the figure that hold %s: %s" % (printed, listed("%s in panel %s" % (quote(t), letter) for t, _, letter in lines) or "none"),
                 ["%s: the record of the figure build has %d entry of panel %s drawn as %s: %s, read from `%s`, field `%s`, the value "
                  "%s in the format %s. The text layer of the figure file holds the number on %d line, which stands inside the axes "
                  "of panel %s (the panel letter nearest to the upper left corner of the axes)."
                  % (verdict, len(entries), panel, printed, quote(entries[0]["what"]) if entries else "-", entries[0]["file"] if entries else "-",
                     entries[0]["field"] if entries else "-", entries[0]["value_read"] if entries else "-", entries[0]["format"] if entries else "-",
                     len(lines), listed(letter or "none" for _, _, letter in lines) or "-")]))
    return rows, []


# ------------------------------------------------------------------------------------------------ point 8

STYLES = {"dashed": "--", "dotted": ":"}        # how matplotlib writes the two line styles that the brief names


def vertical_lines(tree, axes):
    """The calls <axes>.axvline(x, ..., ls=...) of a script: (line, the source of x, the style, the label)."""
    out = []
    for call in method_calls(tree, "axvline"):
        if ast.unparse(call.func.value) == axes and call.args:
            style = keyword(call, "ls", "linestyle")
            out.append((call.lineno, ast.unparse(call.args[0]), ast.literal_eval(style) if style is not None else "-",
                        keyword(call, "label")))
    return out


def point_8(text):
    number = int(re.search(r"\(line (\d+)\)", text).group(1))
    fields = re.findall(r"`([a-z_0-9]+)` \(([\d.]+)\)", text)
    json_path = re.search(r"of `([^`]+\.json)`", text).group(1)
    phrases = re.findall(r"\"([^\"]+)\"", text)
    panel = re.search(r"of panel ([A-F])", text).group(1)
    styles = [re.search(r"the (\w+) line of panel", text).group(1), re.search(r"and the (\w+) line `", text).group(1)]
    if len(fields) != 2 or len(phrases) != 2 or FIG5_BUILD.name not in rel(FIG5_BUILD):
        raise RuntimeError("the point does not name two fields with their values and two phrases")
    stored = load_json(REPO / json_path)
    _, tree = parse(FIG5_BUILD)
    constants = module_constants(tree)
    legend = [s for s in full_sentences(MS[number]) if all(p in s for p in phrases)]
    rows, labels = [], []
    for (field, printed), style, phrase in zip(fields, styles, phrases):
        lines = [v for v in vertical_lines(tree, "ax" + panel) if v[2] == STYLES[style]]
        how, text_of_label, in_figure, entries = "-", "-", [], []
        ok = len(lines) == 1
        if ok:
            line_no, x, _, label = lines[0]
            key = ast.literal_eval(ast.parse(x, mode="eval").body.slice)
            reads = keyed_assignments(tree, key)
            ok = len(reads) == 1 and isinstance(reads[0][2], ast.Call) and ast.unparse(reads[0][2].func).endswith("read_json")
        if ok:
            call = reads[0][2]
            read_path, read_format = ast.literal_eval(call.args[4]), ast.literal_eval(call.args[5])
            read_file = constants[ast.unparse(call.args[3])][0]
            digits = int(re.fullmatch(r"f(\d)", read_format).group(1))
            as_drawn = "%.*f" % (digits, stored[field])
            text_of_label = fstring(label, {ast.unparse(v.value): as_drawn for v in label.values if not isinstance(v, ast.Constant)})
            in_figure = lines_with(figure_pdf("Fig 5"), text_of_label, exact=True)
            entries = [e for e in drawn("Fig 5", panel) if e["field"] == field]
            how = ("line %d of the script draws `%s` on the axes of panel %s with the style %r; `%s` is read in line %d from `%s`, "
                   "field `%s`, in the format %s" % (line_no, x, panel, STYLES[style], x, reads[0][0], read_file, ".".join(read_path), read_format))
            ok = (read_path == [field] and read_file == json_path and as_drawn == printed and rounded(stored[field], digits) == printed
                  and ast.literal_eval(call.args[1]) == panel and len(in_figure) == 1 and len(entries) == 1
                  and entries[0]["as_drawn"] == printed and len(legend) == 1 and "%s (%s" % (phrase, printed) in legend[0]
                  and json_path in TRACKED)
            labels.append(text_of_label)
        verdict = HOLDS if ok else NOT
        rows.append(("The %s line of panel %s is `%s` (%s)" % (style, panel, field, printed), verdict,
                     "`%s`, read as a syntax tree; `%s`, field `%s`; `%s`, page 1" % (rel(FIG5_BUILD), json_path, field, rel(figure_pdf("Fig 5"))),
                     "stored %r; drawn as %s; the key of the figure reads %s" % (stored[field], printed, quote(text_of_label)),
                     ["%s: %s. The stored value is %r, which is %s in that format. The record of the figure build has %d entry for "
                      "the field, drawn as %s. The key of the panel holds the line %s %d time in the text layer of the figure file. "
                      "The legend gives the number with the words %s: %s."
                      % (verdict, how[:1].upper() + how[1:], stored[field], printed, len(entries),
                         listed(quote(e["as_drawn"]) for e in entries) or "-", quote(text_of_label), len(in_figure), quote(phrase),
                         bool(legend) and "%s (%s" % (phrase, printed) in legend[0])]))

    # the script that wrote the two values
    folder = (REPO / json_path).parent
    writers = [p for p in sorted(folder.glob("*.py")) if rel(p) in TRACKED and all(keyed_assignments(parse(p)[1], f) for f, _ in fields)]
    if len(writers) != 1:
        raise RuntimeError("the two fields are assigned in %d tracked scripts of %s" % (len(writers), rel(folder)))
    writer = writers[0]
    _, wtree = parse(writer)
    dumps = [c for c in method_calls(wtree, "dump") if Path(json_path).name in strings_of(c)]
    _, ptree = parse(PULL)

    # the ceiling
    line_c, holder, value = keyed_assignments(wtree, fields[0][0])[0]
    lists = [x for x in p4_names(value) if appended(wtree, x)]
    pushes = appended(wtree, lists[0]) if len(lists) == 1 else []
    vectors = [s.value.id for s in ast.walk(pushes[0][1]) if isinstance(s, ast.Subscript) and isinstance(s.value, ast.Name)] if len(pushes) == 1 else []
    halves, files_read, made = {}, set(), []
    for v in vectors:
        hits = [h for h in named_assignments(wtree, v) if h[0] < pushes[0][0]]
        if hits:
            made.append((v, hits[-1][0], ast.unparse(hits[-1][1])))
            halves[v] = sorted(set(strings_of(hits[-1][1])))
            for name in sorted(set(p4_names(hits[-1][1]))):
                for _, loaded, _ in named_assignments(wtree, name):
                    files_read |= {s for s in strings_of(loaded) if p4.AGG_FILE.fullmatch(s)}
    letters = [sorted({k[-1] for k in keys}) for keys in halves.values()]
    stems = [sorted({k[:-1] for k in keys}) for keys in halves.values()]
    combine_fn = function(ptree, "combine")
    saved = {}
    for call in method_calls(combine_fn, "savez_compressed") + method_calls(combine_fn, "savez"):
        for _, t in p4.strings_with_agg(call):
            for name in p4.AGG_FILE.findall(t):
                saved[name] = sorted(kw.arg for kw in call.keywords)
    templates = {name.format(tag=tag): keys for name, keys in saved.items() if "{cap}" not in name
                 for tag in [ast.literal_eval(c.args[0]) for c in calls(ptree, "combine")]}
    loops = [n for n in ast.walk(ptree) if isinstance(n, ast.For) and method_calls(n, "shuffle")
             and any(isinstance(s, ast.Assign) and "== %s" % ast.unparse(n.target) in ast.unparse(s.value) for s in n.body)]
    body = [ast.unparse(s) for s in loops[0].body] if len(loops) == 1 else []
    cut = re.findall(r"^(\w+)\.append\((\w+)\[(:\w+|\w+:)\]\)$", "\n".join(body), re.M)
    half_size = [s for s in body if re.fullmatch(r"\w+ = len\(\w+\) // 2", s)]
    filled = {}
    for node in ast.walk(ptree):
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Subscript):
            target = ast.unparse(node.targets[0].value)
            for half, rows_name, _ in cut:
                if re.search(r"[\[(]%s[\])]" % half, ast.unparse(node.value)) and target in sum(halves.values(), []):
                    filled[target] = (node.lineno, half)
    one_list_each = len({(k[-1], half) for k, (_, half) in filled.items()}) == 2
    rounds_c = sorted({loop_text(n.iter, wtree) for n in ast.walk(wtree) if isinstance(n, ast.For) and pushes
                       and n.lineno <= pushes[0][0] <= n.end_lineno})
    ok = (len(lists) == 1 and len(pushes) == 1 and len(vectors) == 2 and len(halves) == 2 and all(len(x) == 1 for x in letters)
          and one_list_each
          and letters[0] != letters[1] and stems[0] == stems[1] and len(files_read) == 2 and files_read <= set(templates)
          and all("cap" not in f for f in files_read)
          and all(set(sum(halves.values(), [])) <= set(templates[f]) for f in files_read)
          and len(loops) == 1 and len(cut) == 2 and len({c[0] for c in cut}) == 2 and len({c[1] for c in cut}) == 1
          and {c[2][0] == ":" for c in cut} == {True, False} and len(half_size) == 1
          and len(filled) == 4 and len(dumps) == 1 and rel(writer) in TRACKED and rel(PULL) in TRACKED
          and len(legend) == 1 and phrases[0] in legend[0])
    verdict = HOLDS if ok else NOT if (len(loops) == 1 and len(vectors) == 2) else CANNOT
    donor_loop = "`%s`" % ast.unparse(loops[0].iter) if loops else "-"
    rows.append(("What the ceiling is: whether it is the agreement of C between the two halves of a split of cells, not of donors", verdict,
                 "`%s`, lines %d to %d, and `%s`, lines %d to %d, both read as syntax trees and not run"
                 % (rel(writer), min(m[1] for m in made) if made else 0, line_c, rel(PULL), loops[0].lineno if loops else 0,
                    loops[0].end_lineno if loops else 0),
                 "halves read: %s; files: %s; each donor's cells are shuffled and cut in two: %s"
                 % ("; ".join("%s from %s" % (v, listed(k)) for v, k in halves.items()), listed(sorted(files_read)), len(cut) == 2 and len(half_size) == 1),
                 ["%s: the script that writes `%s` is `%s` (line %s: `%s`). The value is the median of the list `%s` (line %d: `%s`), "
                  "to which each round of the loop %s adds the Spearman correlation of two vectors of C (line %d: `%s`). %s. The two "
                  "files are the cell-split pair that `%s` writes (function `combine`), with the arrays %s."
                  % (verdict, Path(json_path).name, rel(writer), listed(d.lineno for d in dumps), ast.unparse(dumps[0]) if dumps else "-",
                     lists[0] if lists else "-", line_c, source_lines(writer, line_c, line_c).split(": ", 1)[-1].strip("`"),
                     listed(rounds_c) or "-",
                     pushes[0][0] if pushes else 0, ast.unparse(pushes[0][1]) if pushes else "-",
                     "; ".join("`%s` is computed in line %d from the arrays %s of the human and of the mouse file"
                               % (v, n, listed("`%s`" % k for k in halves[v])) for v, n, _ in made),
                     rel(PULL), listed("`%s`" % k for k in sorted(set(sum(halves.values(), []))))),
                  "How the two halves are made, in `%s`: for each type and each of the rounds, the loop %s (lines %d to %d) takes the "
                  "cells of one donor, shuffles them and puts the first half in one list and the rest in the other: %s. The sums of "
                  "the two lists become the two halves (%s). Every donor therefore has cells in both halves: the two halves differ in "
                  "their cells and not in their donors. The script says the same in its own words: %s."
                  % (rel(PULL), donor_loop, loops[0].lineno if loops else 0, loops[0].end_lineno if loops else 0,
                     source_lines(PULL, loops[0].lineno, loops[0].end_lineno) if loops else "-",
                     "; ".join("`%s` from the cells of `%s`, line %d" % (k, half, n) for k, (n, half) in sorted(filled.items())),
                     " / ".join("line %d, `%s`" % c for c in comments_between(writer, min(m[1] for m in made) - 12 if made else 1, line_c)
                                if "====" in c[1]) or "-")]))

    # the null
    line_n, _, value = keyed_assignments(wtree, fields[1][0])[0]
    percent = [n.value for n in ast.walk(value) if isinstance(n, ast.Constant) and isinstance(n.value, int)]
    lists = [x for x in p4_names(value) if appended(wtree, x)]
    pushes = appended(wtree, lists[0]) if len(lists) == 1 else []
    subs = [(s.value.id, ast.unparse(s.slice)) for s in ast.walk(pushes[0][1])
            if isinstance(s, ast.Subscript) and isinstance(s.value, ast.Name)] if len(pushes) == 1 else []
    by_order = [(v, i) for v, i in subs if named_assignments(wtree, i) and method_calls(
        [h for h in named_assignments(wtree, i) if h[0] < pushes[0][0]][-1][1], "permutation")]
    by_mask = [(v, i) for v, i in subs if (v, i) not in by_order]
    order = [h for h in named_assignments(wtree, by_order[0][1]) if h[0] < pushes[0][0]][-1] if len(by_order) == 1 else None
    draws = sorted({loop_text(n.iter, wtree) for n in ast.walk(wtree) if isinstance(n, ast.For) and pushes
                    and n.lineno <= pushes[0][0] <= n.end_lineno})
    made = [(v, [h for h in named_assignments(wtree, v) if h[0] < pushes[0][0]][-1]) for v, _ in subs] if pushes else []
    c_function = sorted({ast.unparse(h[1].func) for _, h in made if isinstance(h[1], ast.Call)})
    per_gene = function(wtree, c_function[0]) if len(c_function) == 1 else None
    over = sorted({ast.unparse(c.args[0]) for c in method_calls(per_gene, "sum") if c.args}) if per_gene is not None else []
    shape = sorted({ast.unparse(c.args[0]) for c in method_calls(combine_fn, "zeros") if c.args and isinstance(c.args[0], ast.Tuple)
                    and len(c.args[0].elts) == 3})
    ok = (len(lists) == 1 and len(pushes) == 1 and len(subs) == 2 and len(by_order) == 1 and len(by_mask) == 1 and order is not None
          and "where(%s)" % by_mask[0][1] in ast.unparse(order[1]) and len(c_function) == 1 and over == ["0"] and len(shape) == 1
          and len(percent) == 1 and "%dth percentile" % percent[0] in (legend[0] if legend else "") and len(legend) == 1
          and phrases[1] in legend[0])
    verdict = HOLDS if ok else NOT if len(subs) == 2 else CANNOT
    rows.append(("What the null is: whether it shuffles genes", verdict,
                 "`%s`, lines %d to %d, read as a syntax tree and not run" % (rel(writer), min(h[0] for _, h in made) if made else 0, line_n),
                 "one vector of C is read in the order of the genes and the other in a random order of the same genes: %s; draws: %s; "
                 "percentile: %s" % (len(by_order) == 1 and len(by_mask) == 1, listed(draws) or "-", listed(percent) or "-"),
                 ["%s: the value is the %sth percentile of the list `%s` (line %d: `%s`). Each draw of the loop %s adds the Spearman "
                  "correlation `%s` (line %d): `%s` is taken at the positions `%s` and `%s` at `%s`, and `%s` is set in line %s as "
                  "`%s`, a random order of those same positions. The two vectors are C of the two halves of one split of the donors "
                  "(%s). A position is a gene: `%s` sums over axis %s of its two matrices, whose rows are the types and whose "
                  "columns are the genes (`%s` in `%s`), and so returns one value for each gene. The draw therefore pairs the C of "
                  "each gene in one half with the C of another gene in the other half. The script names it: %s."
                  % (verdict, listed(percent), lists[0] if lists else "-", line_n, source_lines(writer, line_n, line_n).split(": ", 1)[-1].strip("`"),
                     listed(draws), ast.unparse(pushes[0][1]) if pushes else "-", pushes[0][0] if pushes else 0,
                     by_mask[0][0] if by_mask else "-", by_mask[0][1] if by_mask else "-", by_order[0][0] if by_order else "-",
                     by_order[0][1] if by_order else "-", by_order[0][1] if by_order else "-", order[0] if order else "-",
                     ast.unparse(order[1]) if order else "-",
                     "; ".join("`%s`, line %d: `%s`" % (v, h[0], ast.unparse(h[1])) for v, h in made),
                     c_function[0] if c_function else "-", listed(over), listed(shape), rel(PULL),
                     " / ".join("line %d, `%s`" % c for c in comments_between(writer, line_c, line_n) if "====" in c[1]) or "-")]))

    ok = (len(legend) == 1 and legend[0].index(styles[0]) < legend[0].index(phrases[0]) < legend[0].index(styles[1]) < legend[0].index(phrases[1])
          if len(legend) == 1 and all(x in legend[0] for x in styles + phrases) else False)
    verdict = HOLDS if ok and all(r[1] == HOLDS for r in rows) else NOT if not ok or NOT in [r[1] for r in rows] else CANNOT
    rows.append(("%s and %s describe what the script computes" % (quote(phrases[0]), quote(phrases[1])), verdict,
                 "`%s`, line %d; rows 3 and 4" % (rel(TEXT / "manuscript_combined.txt"), number),
                 "the legend names the %s line with the first and the %s line with the second: %s" % (styles[0], styles[1], ok),
                 ["%s: the sentence of the legend reads %s. By rows 3 and 4 the first value is the agreement of C between two halves "
                  "that hold the same donors and different cells, a limit set by the sampling of cells alone, and the second is taken "
                  "from draws in which the genes of one half are shuffled." % (verdict, " / ".join(quote(s) for s in legend) or "(not found)")]))
    further = ["The key of the figure itself reads %s. The script's word for the null is its own; the legend says %s."
               % (listed(quote(x) for x in labels), quote(phrases[1])),
               "The ceiling is the median over the loop %s, and the null is taken over the loop %s on one split of the donors; "
               "neither number is printed in the legend, and neither is asked." % (listed(rounds_c), listed(draws))]
    return rows, further


def loop_text(node, tree):
    """What a loop runs over, with the value of a module constant that it names: `range(K)` (`K` = 20)."""
    constants = module_constants(tree)
    named = ["`%s` = %r" % (n.id, constants[n.id][0]) for n in ast.walk(node) if isinstance(n, ast.Name) and n.id in constants]
    return "`%s`%s" % (ast.unparse(node), " (%s)" % ", ".join(named) if named else "")


def full_sentences(line):
    """A line cut after its full stops only, so that a semicolon inside parentheses does not end a sentence."""
    return re.split(r"(?<=\.) (?=[A-Z(])", line)


def strings_of(node):
    return [n.value for n in ast.walk(node) if isinstance(n, ast.Constant) and isinstance(n.value, str)]


def p4_names(node):
    return [n.id for n in ast.walk(node) if isinstance(n, ast.Name)]


# ------------------------------------------------------------------------------------------------ point 9

def panel_function(tree, letter):
    """The function of a panel script that draws a panel: the one whose argument `panel` has that letter as default."""
    hits = [n for n in tree.body if isinstance(n, ast.FunctionDef) and "panel" in [a.arg for a in n.args.args]
            and any(isinstance(d, ast.Constant) and d.value == letter for d in n.args.defaults)]
    if len(hits) != 1:
        raise RuntimeError("the function of panel %s is found %d times" % (letter, len(hits)))
    return hits[0]


def panel_tables(tree):
    """The lists [("A", module.function), ...] of the script that puts the figures together: {function: letter}."""
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.List) and node.elts and all(
                isinstance(e, ast.Tuple) and len(e.elts) == 2 and isinstance(e.elts[0], ast.Constant)
                and isinstance(e.elts[1], ast.Attribute) for e in node.elts):
            out.append({e.elts[1].attr: e.elts[0].value for e in node.elts})
    return out


def read_of(func, name):
    """The call rc.read_json_table(...) that a name of a panel function is assigned from: (table, column, the key of
    its `where`), or None."""
    hits = [h for h in named_assignments(func, name) if isinstance(h[1], ast.Call) and ast.unparse(h[1].func).endswith("read_json_table")]
    if len(hits) != 1:
        return None
    call, where = hits[0][1], keyword(hits[0][1], "where")
    return (".".join(ast.literal_eval(call.args[4])), ast.literal_eval(call.args[5]),
            [k.value for k in where.keys] if isinstance(where, ast.Dict) else [])


def short(source, width):
    """A call as the script writes it, cut after `width` characters where it is longer, with a mark that it is cut."""
    return source if len(source) <= width else source[:width] + " ...)"


def inside(axes, rect, slack=0.5):
    return axes.x0 - slack <= rect.x0 and rect.x1 <= axes.x1 + slack and axes.y0 - slack <= rect.y0 and rect.y1 <= axes.y1 + slack


def marks_of(page, axes, kind):
    return [d for d in page.get_drawings() if inside(axes, d["rect"]) and s1fig.kind_of(d, axes) == kind]


def axes_with(pdf, label, letter):
    """The axes of a panel of a figure file, found from a line of its text layer that stands in it."""
    layer, page = text_layer(pdf)
    hits = [r for t, r in layer if t == label and panel_of(page, r) == letter]
    if len(hits) != 1:
        raise RuntimeError("the line %r stands %d times in panel %s of %s" % (label, len(hits), letter, rel(pdf)))
    return page, s1fig.axes_of(page, hits[0])


def point_9(text):
    number = int(re.search(r"\(line (\d+)\)", text).group(1))
    figure = re.search(r"The legend of (S\d+ Fig)", text).group(1)
    sim_path = re.search(r"`([^`]+\.json)`", text).group(1)
    items = dict(re.findall(r"\(([a-d])\) (.*?)(?=; \([a-d]\) |\.$)", text))
    a = re.match(r"panel ([A-F]) draws the ([a-z ]+) against ([a-z ]+) for ([\d, and]+) types, and panel ([A-F]) the ([a-z ]+) against "
                 r"([a-z ]+) for ([\d, and]+) cells per type, each with a dashed line at `([^`]+)` \(([\d.]+)\)$", items.get("a", ""))
    b = re.match(r"the series of panel ([A-F]) has a point at (\d+) cells per type, and its mean test-retest \S+ rounds to ([\d.]+)$",
                 items.get("b", ""))
    c = re.match(r"the primary analysis keeps a type with at least ([\d,]+) cells per species and caps it at ([\d,]+) per type and species",
                 items.get("c", ""))
    d = re.match(r"the points of panel ([A-F]) take their colors from the same function as the points of panels ([A-F]) and ([A-F]) of "
                 r"(S\d+ Fig), and the key of (S\d+ Fig) names the (\w+) lineages that the legend of (S\d+ Fig) names$", items.get("d", ""))
    if not (a and b and c and d):
        raise RuntimeError("the four parts of the point are not worded as this check reads them")
    sim = load_json(REPO / sim_path)
    _, tree = parse(PANEL_SCRIPT)
    constants = module_constants(tree)
    pdf = figure_pdf(figure)
    parts = legend_parts(MS[number])
    tables = [t for t in panel_tables(parse(BUILD_FIGURES)[1]) if panel_function(tree, a.group(1)).name in t]
    rows = []

    # (a) panels C and D
    signal_field, signal_printed = a.group(9), a.group(10)
    signal = p4.field_of(sim, signal_field)
    geometry = {}
    for letter, y_words, x_words, numbers, unit in ((a.group(1), a.group(2), a.group(3), a.group(4), "types"),
                                                    (a.group(5), a.group(6), a.group(7), a.group(8), "cells per type")):
        wanted = integers(numbers)
        func = panel_function(tree, letter)
        drawn_by = [c for c in method_calls(func, "plot") + method_calls(func, "errorbar")
                    if len(c.args) >= 2 and all(isinstance(x, ast.Name) for x in c.args[:2])]
        ok, detail = len(drawn_by) == 1 and len(tables) == 1 and tables[0].get(func.name) == letter, "-"
        table = column = key = x_key = None
        labels, in_panel, at = [], [], []
        if ok:
            call = drawn_by[0]
            y = read_of(func, call.args[1].id)
            x_made = named_assignments(func, call.args[0].id)
            ok = y is not None and len(x_made) == 1 and len(y[2]) == 1
        if ok:
            table, column, (key,) = y
            x_key = strings_of(x_made[0][1])
            groups = sorted({r[key] for r in sim[table]})
            label = keyword(call, "label")
            loop_name = [v for v in label.values if not isinstance(v, ast.Constant)]
            labels = [fstring(label, {ast.unparse(loop_name[0].value): str(g)}) for g in groups]
            in_panel = [x for lab in labels for x in lines_with(pdf, lab, exact=True) if x[2] == letter]
            page, axes = axes_with(pdf, labels[0], letter)
            limits = [ast.literal_eval(x) for x in method_calls(func, "set_xlim")[0].args]
            at = [limits[0] + (x - axes.x0) / axes.width * (limits[1] - limits[0])
                  for x in sorted(m["rect"].x0 for m in marks_of(page, axes, "dashed vertical line"))]
            dashed = [v for v in vertical_lines(func, "ax") if v[2] == STYLES["dashed"]]
            to_signal = [v for v in dashed if "_real_signal(" in v[1]
                         or any("_real_signal(" in ast.unparse(h[1]) for h in named_assignments(func, v[1]))]
            reader = function(tree, "_real_signal")
            read_field = [".".join(ast.literal_eval(r.args[4])) for r in method_calls(reader, "read_json")]
            geometry[letter] = (len(dashed), len(to_signal), read_field, at, limits)
            words_ok = (y_words.replace(" ", "_") == column or y_words in table) and x_key == [x_words.replace(" ", "_")]
            ok = (groups == wanted and words_ok and constants["F_SIM"][0] == sim_path
                  and len(in_panel) == len(groups) and all(str(g) in p4.tokens(parts.get(letter, "")) for g in groups)
                  and sim_path in TRACKED)
            detail = ("the function `%s` of the panel script (lines %d to %d; the builder gives it panel %s) reads the table `%s` of "
                      "the result file, its column `%s` for each value of `%s`, and draws it against `%s` (line %d: `%s`)"
                      % (func.name, func.lineno, func.end_lineno, tables[0].get(func.name), table, column, key, listed(x_key),
                         call.lineno, short(ast.unparse(call), 90)))
        verdict = HOLDS if ok else NOT
        rows.append(("(a) Panel %s draws the %s against %s for %s %s" % (letter, y_words, x_words, numbers, unit), verdict,
                     "`%s`, function `%s`, read as a syntax tree; `%s`, table `%s`; `%s`, page 1"
                     % (rel(PANEL_SCRIPT), func.name, sim_path, table, rel(pdf)),
                     "values of `%s` in the table: %s; lines of the key in panel %s: %s"
                     % (key, listed(sorted({r[key] for r in sim[table]})) if table else "-", letter, listed(quote(x[0]) for x in in_panel) or "none"),
                     ["%s: %s. The legend of panel %s reads %s" % (verdict, detail[:1].upper() + detail[1:], letter, quote(parts.get(letter, "")))]))
    facts = [geometry.get(x) is not None and geometry[x][0] == 1 and geometry[x][1] == 1 and geometry[x][2] == [signal_field]
             and len(geometry[x][3]) == 1 and abs(geometry[x][3][0] - signal) < 0.02 for x in (a.group(1), a.group(5))]
    said = [s for s in sentences(MS[number]) if signal_printed in s]
    ok = all(facts) and rounded(signal, len(signal_printed.split(".")[1])) == signal_printed and len(said) == 1
    verdict = HOLDS if ok else NOT
    rows.append(("(a) Each with a dashed line at `%s` (%s)" % (signal_field, signal_printed), verdict,
                 "`%s`, functions of panels %s and %s and `_real_signal`; `%s`, field `%s`; `%s`, page 1, the paths of the two panels"
                 % (rel(PANEL_SCRIPT), a.group(1), a.group(5), sim_path, signal_field, rel(pdf)),
                 "stored %r, %s at two decimals; the dashed vertical line of panel %s stands at %s on its axis and that of panel %s at %s"
                 % (signal, rounded(signal, 2), a.group(1), listed("%.2f" % x for x in geometry[a.group(1)][3]) if a.group(1) in geometry else "-",
                    a.group(5), listed("%.2f" % x for x in geometry[a.group(5)][3]) if a.group(5) in geometry else "-"),
                 ["%s: each of the two functions draws one dashed vertical line, at the value that `_real_signal` reads from the "
                  "field `%s`: %s. In the figure file each of the two panels holds one dashed vertical line; its place between the "
                  "left and the right edge of the axes, read on the limits that the function sets (%s), is the value above within "
                  "0.02: %s. The legend gives the value in the sentence %s and says of panel %s: %s"
                  % (verdict, signal_field, all(g[0] == 1 and g[1] == 1 and g[2] == [signal_field] for g in geometry.values()),
                     listed(sorted({"%g to %g" % tuple(g[4]) for g in geometry.values()})), all(facts),
                     " / ".join(quote(s) for s in said) or "(not found)", a.group(1),
                     " / ".join(quote(s) for s in sentences(parts.get(a.group(1), "")) if "dashed" in s) or "(nothing on the dashed line)")]))

    # (b) panel E
    letter, at_cells, printed = b.group(1), int(b.group(2)), b.group(3)
    func = panel_function(tree, letter)
    call = [c for c in method_calls(func, "plot") if len(c.args) >= 3 and all(isinstance(x, ast.Name) for x in c.args[:2])]
    x, y = (read_of(func, call[0].args[0].id), read_of(func, call[0].args[1].id)) if len(call) == 1 else (None, None)
    ok = x is not None and y is not None and x[0] == y[0]
    there, mean, on_line, n_points = [], None, [], 0
    if ok:
        there = [r for r in sim[x[0]] if r[x[1]] == at_cells]
        mean = there[0][y[1]] if len(there) == 1 else None
        label = [c for c in method_calls(func, "annotate") if c.args and isinstance(c.args[0], ast.Constant)]
        page, axes = axes_with(pdf, label[0].args[0].value, letter)
        line_x = [m["rect"].x0 for m in marks_of(page, axes, "dashed vertical line")]
        points = [m["rect"] for m in marks_of(page, axes, "point of the curve")]
        n_points = len(points)
        on_line = [p for p in points if len(line_x) == 1 and abs((p.x0 + p.x1) / 2 - line_x[0]) < 0.5]
        typed_line = [v for v in vertical_lines(func, "ax") if v[2] == STYLES["dashed"]]
        said = [s for s in sentences(parts.get(letter, "")) if printed in s]
        ok = (mean is not None and rounded(mean, len(printed.split(".")[1])) == printed and "o" in ast.literal_eval(call[0].args[2])
              and n_points == len(sim[x[0]]) and len(on_line) == 1 and len(typed_line) == 1 and typed_line[0][1] == str(at_cells)
              and len(said) == 1 and str(at_cells) in p4.tokens(said[0]))
    verdict = HOLDS if ok else NOT
    rows.append(("(b) The series of panel %s has a point at %d cells per type, and its mean test-retest correlation rounds to %s"
                 % (letter, at_cells, printed), verdict,
                 "`%s`, table `%s`, columns `%s` and `%s`; `%s`, function `%s`; `%s`, page 1"
                 % (sim_path, x[0] if x else "-", x[1] if x else "-", y[1] if y else "-", rel(PANEL_SCRIPT), func.name, rel(pdf)),
                 "rows of the table at %d cells per type: %d; its `%s`: %r, %s at three decimals; points of the curve in the panel: %d; "
                 "on the dashed line: %d" % (at_cells, len(there), y[1] if y else "-", mean, rounded(mean, 3) if mean is not None else "-",
                                             n_points, len(on_line)),
                 ["%s: the function draws `%s` against `%s` of the table `%s` as a line with a point at each row (line %s: `%s`), and "
                  "the table has %d rows, at %s cells per type. In the figure file the panel holds %d points of the curve, and one of "
                  "them stands on the dashed vertical line that the function draws at %s (within half a point): %s. The legend: %s"
                  % (verdict, y[1] if y else "-", x[1] if x else "-", x[0] if x else "-", listed(c.lineno for c in call),
                     short(ast.unparse(call[0]), 90) if call else "-", len(sim[x[0]]) if x else 0,
                     listed(r[x[1]] for r in sim[x[0]]) if x else "-", n_points, at_cells, len(on_line) == 1,
                     " / ".join(quote(s) for s in sentences(parts.get(letter, "")) if printed in s) or "(not found)")]))

    # (c) the two constants of the primary script
    least, most = int(c.group(1).replace(",", "")), int(c.group(2).replace(",", ""))
    _, ptree = parse(PRIMARY_SCRIPT)
    pconst = module_constants(ptree)
    own = sorted(k for k, (v, _) in pconst.items() if v == least and not isinstance(v, bool))
    imported = {x.name: n.module for n in ast.walk(ptree) if isinstance(n, ast.ImportFrom) and n.module for x in n.names}
    loader = REPO / "src" / (imported.get("MAX_CELLS_PER_TYPE", "").replace(".", "/") + ".py")
    lconst = module_constants(parse(loader)[1]) if loader.is_file() else {}
    keep = function(ptree, "get_passing_cell_types")
    tests = [n for n in ast.walk(keep) if isinstance(n, ast.Compare)]
    kept_by = [(n.lineno, ast.unparse(n)) for n in tests if isinstance(n.ops[0], ast.GtE) and "min_cells" in ast.unparse(n)]
    defaults = [ast.unparse(x) for x in keep.args.defaults]
    called = [ast.unparse(x) for x in calls(ptree, "get_passing_cell_types")]
    capped = [(x.lineno, ast.unparse(x)) for x in calls(ptree, "subsample_per_cell_type")]
    inventory_path = REPO / pconst["INVENTORY_PATH"][0]
    inventory = rows_of(inventory_path) if inventory_path.is_file() else []
    passing = [r for r in inventory if float(r["min_count"]) >= least]
    smaller = all(float(r["min_count"]) == min(float(r["human_count"]), float(r["mouse_count"])) for r in inventory) if inventory else False
    said = [s for s in sentences(parts.get(b.group(1), "")) if c.group(1) in s and c.group(2) in s]
    ok = (own == ["MIN_CELLS_SCALED"] and "MIN_CELLS_SCALED" in defaults and len(kept_by) == 1
          and any("MIN_CELLS_SCALED" in x for x in called) and lconst.get("MAX_CELLS_PER_TYPE", (None,))[0] == most
          and len(capped) == 2 and all("MAX_CELLS_PER_TYPE" in x for _, x in capped) and len({x for _, x in capped}) == 2
          and smaller and len(said) == 1 and rel(PRIMARY_SCRIPT) in TRACKED and rel(loader) in TRACKED)
    verdict = HOLDS if ok else NOT
    rows.append(("(c) The primary analysis keeps a type with at least %s cells per species and caps it at %s per type and species"
                 % (c.group(1), c.group(2)), verdict,
                 "`%s`: the constant `MIN_CELLS_SCALED` (line %s) and the constant `MAX_CELLS_PER_TYPE`, which it takes from `%s` (line "
                 "%s there)" % (rel(PRIMARY_SCRIPT), pconst.get("MIN_CELLS_SCALED", ("", "-"))[1], rel(loader),
                                lconst.get("MAX_CELLS_PER_TYPE", ("", "-"))[1]),
                 "`MIN_CELLS_SCALED` = %r; `MAX_CELLS_PER_TYPE` = %r" % (pconst.get("MIN_CELLS_SCALED", ("-",))[0],
                                                                       lconst.get("MAX_CELLS_PER_TYPE", ("-",))[0]),
                 ["%s: the script is `%s`, which writes to `%s`. `MIN_CELLS_SCALED` is the only constant of the script with the "
                  "value %d: %s. It is the default and the argument of `get_passing_cell_types` (%s), which keeps the rows of the "
                  "inventory `%s` that meet `%s` (line %s). In that file (on disk, tracked at the tip: %s) `min_count` is the smaller "
                  "of the human and the mouse count "
                  "in every one of its %d rows: %s; %d rows have at least %d, and the smallest of them has %s. `MAX_CELLS_PER_TYPE` "
                  "is passed to `subsample_per_cell_type` once for each species: %s. The legend says: %s"
                  % (verdict, rel(PRIMARY_SCRIPT), pconst.get("OUTPUT_DIR", ("-",))[0], least, own == ["MIN_CELLS_SCALED"],
                     listed("`%s`" % x for x in called), pconst["INVENTORY_PATH"][0], listed(x for _, x in kept_by),
                     listed(n for n, _ in kept_by), rel(inventory_path) in TRACKED, len(inventory), smaller, len(passing), least,
                     commas(int(min(float(r["min_count"]) for r in passing))) if passing else "-",
                     listed("line %d, `%s`" % x for x in capped), " / ".join(quote(s) for s in said) or "(not found)")]))

    # (d) the colors of panel B and the key of S2 Fig
    names_word, other = d.group(6), d.group(4)
    f1 = function(parse(PHASE1)[1], [k for k, v in tables[0].items() if v == d.group(1)][0])
    builder_tree = parse(BUILD_FIGURES)[1]
    by_axes = [(c.func.attr, [ast.unparse(x) for x in c.args]) for c in ast.walk(builder_tree) if isinstance(c, ast.Call)
               and isinstance(c.func, ast.Attribute) and [ast.unparse(x) for x in c.args] == ["ax" + d.group(2), "ax" + d.group(3)]]
    f3 = function(parse(PHASE3)[1], by_axes[0][0]) if len(by_axes) == 1 else None
    colored = {}
    for name, func in (("panel %s of %s" % (d.group(1), figure), f1), ("panels %s and %s of %s" % (d.group(2), d.group(3), other), f3)):
        if func is None:
            continue
        taken = {x.name: n.module for n in ast.walk(func) if isinstance(n, ast.ImportFrom) for x in n.names}
        scatters = method_calls(func, "scatter")
        found = []
        for s in scatters:
            color = keyword(s, "c")
            made = named_assignments(func, color.id) if isinstance(color, ast.Name) else []
            for line, value, _ in made:
                if isinstance(value, ast.ListComp) and isinstance(value.elt, ast.Call) and isinstance(value.elt.func, ast.Name):
                    found.append((s.lineno, value.elt.func.id, taken.get(value.elt.func.id), line, ast.unparse(value)))
        colored[name] = (func.name, len(scatters), found)
    functions = {(f[1], f[2]) for _, _, found in colored.values() for f in found}
    ok = (len(colored) == 2 and len(functions) == 1 and all(n == len(found) and n >= 1 for _, n, found in colored.values())
          and len(colored["panels %s and %s of %s" % (d.group(2), d.group(3), other)][2]) == 2)
    verdict = HOLDS if ok else NOT
    rows.append(("(d) The points of panel %s take their colors from the same function as the points of panels %s and %s of %s"
                 % (d.group(1), d.group(2), d.group(3), other), verdict,
                 "`%s`, function `%s`; `%s`, function `%s`; `%s`, which gives the two functions their panels"
                 % (rel(PHASE1), f1.name, rel(PHASE3), f3.name if f3 else "-", rel(BUILD_FIGURES)),
                 "the function that gives the colors: %s" % (listed("`%s` of `%s`" % f for f in sorted(functions)) or "none"),
                 ["%s: %s." % (verdict, "; ".join(
                     "the points of %s are drawn by `%s`, in %d call%s of `scatter`, with the colors of %s" % (
                         name, fn, n, "" if n == 1 else "s",
                         listed("`%s` (line %d, for the call of line %d)" % (f[4], f[3], f[0]) for f in found))
                     for name, (fn, n, found) in colored.items()))]))
    style_tree = parse(FIGURE_STYLE)[1]
    style = module_constants(style_tree)
    lineages = list(style["LINEAGE_COLORS"][0])
    in_legend = re.search(r"lineage \(([^)]+)\)", parts.get(d.group(1), ""))
    named = in_legend.group(1).split(", ") if in_legend else []
    layer, page2 = text_layer(figure_pdf(other))
    by_height = {}
    for t, r in layer:
        if t in named:
            by_height.setdefault(round(r.y0), []).append((r.x0, t))
    keys = [[t for _, t in sorted(v)] for v in by_height.values() if sorted(t for _, t in v) == sorted(named)]
    points_of_b = list(load_json(INDEP_PCA)["residuals"])
    without = sorted(t for t in points_of_b if t not in style["LINEAGE_MAP"][0])
    present = sorted({style["LINEAGE_MAP"][0][t] for t in points_of_b if t in style["LINEAGE_MAP"][0]}, key=lineages.index)
    ok = (len(named) == p4.NUMBER_WORDS[names_word] and len(keys) == 1 and keys[0] == named and named == lineages and not without)
    verdict = HOLDS if ok else NOT
    rows.append(("(d) The key of %s names the %s lineages that the legend of %s names" % (other, names_word, figure), verdict,
                 "`%s`, page 1, the text layer; `%s`, line %d; `%s`, `LINEAGE_COLORS` (line %d)"
                 % (rel(figure_pdf(other)), rel(TEXT / "manuscript_combined.txt"), number, rel(FIGURE_STYLE), style["LINEAGE_COLORS"][1]),
                 "the legend names %s; one row of the figure file holds, from left to right, %s"
                 % (listed(named) or "none", listed(keys[0]) if keys else "no such row"),
                 ["%s: the legend of %s, panel %s, reads %s. In the text layer of `%s` the names stand on one row, in the order of the "
                  "legend: %s; `LINEAGE_COLORS` holds the same names in the same order: %s. The legend of %s says of panel %s: %s."
                  % (verdict, figure, d.group(1), " / ".join(quote(s) for s in sentences(parts.get(d.group(1), "")) if "lineage" in s),
                     rel(figure_pdf(other)), bool(keys) and keys[0] == named, named == lineages, other, d.group(2),
                     " / ".join(quote(s) for s in sentences(legend_parts(MS[[n for n in range(1, len(MS)) if MS[n].startswith(other + ". ")][0] + 1])
                                                            .get(d.group(2), "")) if "lineage" in s) or "(nothing on lineage)"),
                  "the function `lineage_color` (line %d of `%s`) looks a type up in `LINEAGE_MAP` and gives a type that is not there "
                  "the color of the first lineage. The %d types of panel %s (`%s`, `residuals`) that are not in `LINEAGE_MAP`: %s. "
                  "Their lineages: %s."
                  % (function(style_tree, "lineage_color").lineno, rel(FIGURE_STYLE), len(points_of_b), d.group(1), rel(INDEP_PCA),
                     listed(without) or "none",
                     listed("%s %d" % (x, sum(1 for t in points_of_b if style["LINEAGE_MAP"][0].get(t) == x)) for x in present))]))
    if without:
        SEEN.append(("Panel %s of %s: types that have no lineage in the map of colors" % (d.group(1), figure),
                     "`%s`, `LINEAGE_MAP`; `%s`" % (rel(FIGURE_STYLE), rel(INDEP_PCA)),
                     "%s: drawn in the color of the first lineage, which the key does not say" % listed(without)))
    return rows, []


# ------------------------------------------------------------------------------------------------ point 10

def point_10(text):
    found = re.match(r"The legend of (S\d+ Fig), panel ([A-F]) \(line (\d+)\): the panel draws the Spearman \S+ between the ranking at "
                     r"each tested k and the ranking at k = (\d+), and ([\d.]+) and ([\d.]+) are the smallest and the largest of them, "
                     r"the run at k = (\d+) apart \(`([^`]+)`\)\.$", text)
    if not found:
        raise RuntimeError("the point is not worded as this check reads it")
    figure, letter, number, ref_k, low, high, apart, path = found.groups()
    number, ref_k = int(number), int(ref_k)
    data = load_json(REPO / path)
    runs = {k: v for k, v in data.items() if isinstance(v, dict) and "n_components" in v}
    part = legend_parts(MS[number]).get(letter, "")
    builder = [t for t in ast.walk(parse(BUILD_FIGURES)[1]) if isinstance(t, ast.Call) and isinstance(t.func, ast.Attribute)
               and [ast.unparse(x) for x in t.args] == ["ax" + letter, "ax" + chr(ord(letter) + 1)]]
    func = function(parse(PHASE3)[1], builder[0].func.attr) if len(builder) == 1 else None
    rows = []

    # what the panel draws
    reads = [c for c in method_calls(func, "read_json") if isinstance(c.args[4], ast.List) and len(c.args[4].elts) == 2
             and isinstance(c.args[4].elts[0], ast.Name) and ast.literal_eval(c.args[1]) == letter] if func else []
    field = sorted({ast.literal_eval(c.args[4].elts[1]) for c in reads})
    plots = [c for c in method_calls(func, "plot") if ast.unparse(c.func.value) == "ax"] if func else []
    left_out = [(h[0], ast.unparse(h[1])) for name in ([x.id for x in plots[0].args[:2] if isinstance(x, ast.Name)] if len(plots) == 1 else [])
                for h in named_assignments(func, name)]
    writers = sorted(x for x in TRACKED if x.startswith("scripts/") and x.endswith(".py") and len(field) == 1
                     and any(isinstance(n, ast.Dict) and any(isinstance(k, ast.Constant) and k.value == field[0] for k in n.keys)
                             for n in ast.walk(parse(REPO / x)[1])))
    how = []
    if len(writers) == 1:
        wtree = parse(REPO / writers[0])[1]
        made = [c for c in ast.walk(wtree) if isinstance(c, ast.Call) and ast.unparse(c.func).endswith("spearmanr")]
        for c in made:
            names = [x.id for x in c.args if isinstance(x, ast.Name)]
            how.append((c.lineno, ast.unparse(c), [(n, h[0], ast.unparse(h[1])) for n in names for h in named_assignments(wtree, n)]))
    labels = [fstring(n, {ast.unparse(v.value): str(data["reference_k"]) for v in n.values if not isinstance(v, ast.Constant)})
              for name in ("text", "set_ylabel", "set_title") for c in method_calls(func, name) if ast.unparse(c.func.value) == "ax"
              for n in c.args if isinstance(n, ast.JoinedStr)] if func else []
    # where the labels stand: inside the axes of the panel, or beside its vertical axis (the label of that axis)
    in_panel, the_axes = [], None
    for lab in labels:
        for _, rect, where in lines_with(figure_pdf(figure), lab, exact=True):
            if where == letter:
                the_axes = axes_with(figure_pdf(figure), lab, letter)[1]
    for lab in labels:
        for _, rect, where in lines_with(figure_pdf(figure), lab, exact=True):
            beside = (the_axes is not None and rect.x1 <= the_axes.x0 and the_axes.x0 - rect.x1 < 45
                      and rect.y0 >= the_axes.y0 - 2 and rect.y1 <= the_axes.y1 + 2)
            in_panel.append((lab, "inside the axes" if where == letter else "beside the vertical axis, as its label" if beside
                             else "elsewhere"))
    tested = {int(v["n_components"]): v[field[0]] for k, v in runs.items() if len(field) == 1}
    ok = (func is not None and len(field) == 1 and len(plots) == 1 and data["reference_k"] == ref_k == int(apart)
          and any("!= ref_k" in x for _, x in left_out) and len(how) == 1 and len(how[0][2]) == 2
          and all("rank(" in x for _, _, x in how[0][2]) and len(in_panel) == len(labels) >= 2
          and all(where != "elsewhere" for _, where in in_panel)
          and all(str(k) in p4.tokens(part) for k in (min(tested), max(tested), ref_k)) and path in TRACKED)
    verdict = HOLDS if ok else NOT
    rows.append(("The panel draws the Spearman correlation between the ranking at each tested k and the ranking at k = %d" % ref_k, verdict,
                 "`%s`, function `%s`, read as a syntax tree; `%s`, field `%s` of each run and `reference_k`; `%s`, which wrote the field"
                 % (rel(PHASE3), func.name if func else "-", path, listed(field), listed(writers) or "-"),
                 "runs of the file, by k: %s; `reference_k`: %s; lines of panel %s: %s"
                 % (listed("%d (run `%s`)" % (k, name) for k, name in sorted((int(v["n_components"]), k) for k, v in runs.items())),
                    data["reference_k"], letter, listed("%s (%s)" % (quote(lab), where) for lab, where in in_panel)),
                 ["%s: the function reads the field `%s` of each run for panel %s (line %s) and draws it against the number of "
                  "components, the run of the reference left out (%s). The field is written by `%s` as the Spearman correlation "
                  "`%s` (line %s) of two rankings: %s. The legend of the panel reads %s"
                  % (verdict, listed(field), letter, listed(sorted({c.lineno for c in reads})),
                     "; ".join("line %d: `%s`" % x for x in left_out), listed(writers) or "-",
                     how[0][1] if how else "-", how[0][0] if how else "-",
                     "; ".join("`%s`, line %d: `%s`" % x for x in (how[0][2] if how else [])),
                     " / ".join(quote(s) for s in sentences(part)[:1]))]))

    # the smallest and the largest
    others = {k: v for k, v in tested.items() if k != ref_k}
    range_sentence = [s for s in sentences(part) if low in s or high in s]
    for word, printed, value, k in (("smallest", low, min(others.values()), min(others, key=others.get)),
                                    ("largest", high, max(others.values()), max(others, key=others.get))):
        digits = len(printed.split(".")[1])
        at = rounded(value, digits)
        ok = at == printed and "%.*f" % (digits, value) == printed and printed in part and len(others) == len(tested) - 1
        verdict = HOLDS if ok else NOT
        step = Decimal(1).scaleb(-digits) / 2
        rows.append(("%s is the %s of them, the run at k = %d apart" % (printed, word, ref_k), verdict,
                     "`%s`, field `%s.%s`" % (path, [name for name, v in runs.items() if int(v["n_components"]) == k and name != "ref"][0], field[0]),
                     "printed %s; the %s stored value, at k = %d: %r, which is %s at %d decimals"
                     % (printed, word, k, value, at, digits),
                     ["%s: the values of the runs other than the reference are %s. The printed %s would be the rounding of a value "
                      "from %s up to, not including, %s; the stored value is %r."
                      % (verdict, listed("%r at k = %d" % (v, kk) for kk, v in sorted(others.items())), printed,
                         Decimal(printed) - step, Decimal(printed) + step, value)]))
    stored_low = rounded(min(others.values()), 3)
    searched = sorted({low, high, stored_low})

    def stands(number, line):
        return re.search(r"(?<![\d.])%s(?!\d)" % re.escape(number), str(line)) is not None

    places = []
    for name, lines in (("the manuscript", MS), ("S1 Text", S1), ("S2 Text", S2), ("the declarations file", DECL)):
        places += ["%s, line %d (%s)" % (name, n, listed(x for x in searched if stands(x, lines[n])))
                   for n in range(1, len(lines)) if any(stands(x, lines[n]) for x in searched)]
    cells = ["row %s, column %s (%s; the source of that row is `%s`, another file)" % (r, col, quote(str(v)), row["Source file"])
             if Path(path).name not in str(row["Source file"]) else "row %s, column %s (%s)" % (r, col, quote(str(v)))
             for r, row in S13_ROWS.items() for col, v in row.items() if any(stands(x, v) for x in searched)]
    submitted = lines_of_text(SUBMITTED_MS.read_text(encoding="utf-8"))
    before = [n for n in range(1, len(submitted)) if stands(low, submitted[n]) and stands(high, submitted[n])]
    inventory = [(t, r) for t, r in INVENTORY.items() if Path(path).name in r["source_file"]]
    further = ["The sentence of the legend: %s" % (" / ".join(quote(s) for s in range_sentence) or "(not found)"),
               "Where the revised texts print %s as a number of its own: %s. Cells of the first sheet of S13 Table that hold one of "
               "them: %s." % (listed(searched), "; ".join(places) or "nowhere", "; ".join(cells) or "none"),
               "The submitted manuscript prints the same range in its legend (`%s`, line %s): the number is not new in the revision. The "
               "criterion that the result file records is \"%s\"; the stored value meets its part on the correlation, and so would "
               "the printed one."
               % (rel(SUBMITTED_MS), listed(before) or "none", data.get("criterion", "-")),
               "Rows of the closed inventory whose source is a file of this name: %s. No row of the inventory holds the correlation "
               "of the rankings: %s."
               % ("; ".join("%s (%s; class %s; `%s`, field `%s`)" % (t, quote(r["description"]), r["class"], r["source_file"], r["source_field"])
                            for t, r in inventory) or "none",
                  not any(field[0] in r["source_field"] for _, r in INVENTORY.items()) if len(field) == 1 else "-")]

    # where the printed number can come from: the summary table of the same folder gives the value at four decimals
    k_low, k_high = min(others, key=others.get), max(others, key=others.get)
    for table in sorted((REPO / path).parent.glob("*.csv")):
        body = rows_of(table)
        column = [c for c in body[0] if c.startswith("rho_vs")] if body else []
        if not column or "components" not in body[0]:
            continue
        given = {int(r["components"]): r[column[0]] for r in body if float(r[column[0]]) != 1.0}
        if k_low not in given or k_high not in given:
            continue
        again = {k: str(Decimal(given[k]).quantize(Decimal(1).scaleb(-len(low.split(".")[1])), rounding=ROUND_HALF_UP))
                 for k in (k_low, k_high)}
        further.append("Where the printed %s can come from. `%s` (tracked at the tip: %s), the summary table that the same script "
                       "writes beside the result file, gives the correlations in its column `%s` at %d decimals: %s at k = %d and %s "
                       "at k = %d. Rounded once more to %d decimals these are %s and %s, the two numbers that the legend prints: %s. "
                       "The stored value at k = %d is %r, which is %s at %d decimals and %s at %d: the printed %s is the rounding of a "
                       "rounded number and not of the stored one. The largest value is %s either way."
                       % (low, rel(table), rel(table) in TRACKED, column[0], len(given[k_low].split(".")[1]), given[k_low], k_low,
                          given[k_high], k_high, len(low.split(".")[1]), again[k_low], again[k_high],
                          (again[k_low], again[k_high]) == (low, high), k_low, others[k_low],
                          rounded(others[k_low], len(given[k_low].split(".")[1])), len(given[k_low].split(".")[1]),
                          rounded(others[k_low], len(low.split(".")[1])), len(low.split(".")[1]), low, again[k_high]))
    same_name = sorted(x for x in TRACKED if x.endswith("/" + Path(path).name) and x != path)
    for x in same_name:
        stored = load_json(REPO / x)
        by_k = {int(v["n_components"]): [v[f] for f in v if f.startswith("spearman_rho_vs")] for v in stored.values()
                if isinstance(v, dict) and "n_components" in v}
        further.append("The other tracked result file of that name, `%s`, stores the same correlation for each k that both files "
                       "hold (its field %s): %s."
                       % (x, listed(sorted({"`%s`" % f for v in stored.values() if isinstance(v, dict) for f in v
                                            if f.startswith("spearman_rho_vs")})),
                          all(by_k.get(k) == [v] for k, v in tested.items() if k in by_k)))
    return rows, further


# ------------------------------------------------------------------------------------------------ point 11

def point_11(text):
    found = re.match(r"The legend of (S\d+ Fig) \(line (\d+)\): ([\d.]+) and ([\d.]+) are the two values that the figure draws \(entries "
                     r"(T\d+) and (T\d+)\); ([\d.]+) is the value of the within-human panel of (S\d+ Fig) ([A-F]) \(entry (T\d+)\), whose "
                     r"human arm is the set pooled across (\d+) datasets; and the human set of (S\d+ Fig) takes each type from a single "
                     r"dataset, (\w+) datasets in all\.$", text)
    if not found:
        raise RuntimeError("the point is not worded as this check reads it")
    figure, number, v1, v2, t1, t2, v3, other, letter, t3, pooled, _, word = found.groups()
    number, pooled = int(number), int(pooled)
    legend = MS[number]
    lookup, table = load_json(L5B_JSON), rows_of(L5B_CSV)
    rows = []
    for printed, row_id in ((v1, t1), (v2, t2)):
        entries = [e for e in drawn(figure) if e["as_drawn"] == printed]
        lines = lines_with(figure_pdf(figure), printed)
        inv = INVENTORY[row_id]
        ok = (len(entries) == 1 and len(lines) == 1 and rounded(float(inv["value"]), 3) == printed
              and p4.printed_agrees(inv["value"], float(entries[0]["value_read"])) and legend.count(printed) == 1
              and entries[0]["file"] in inv["source_file"])
        verdict = HOLDS if ok else NOT
        rows.append(("%s is one of the two values that %s draws (entry %s)" % (printed, figure, row_id), verdict,
                     "`%s`, page 1; `%s`, the entry drawn as %s; `%s`, row %s"
                     % (rel(figure_pdf(figure)), rel(FIGURES / "figure_values.json"), printed, rel(INVENTORY_FILE), row_id),
                     "the figure prints %s; the record of the build read %s; the inventory has %s"
                     % (listed(quote(x[0]) for x in lines) or "nothing", entries[0]["value_read"] if entries else "-", inv["value"]),
                     ["%s: the entry of the record is %s, read from `%s`, field `%s`. The row of the inventory is %s, with its source "
                      "in `%s`. The number stands %d time in the legend."
                      % (verdict, quote(entries[0]["what"]) if entries else "-", entries[0]["file"] if entries else "-",
                         entries[0]["field"] if entries else "-", quote(inv["description"]), inv["source_file"], legend.count(printed))]))
    both = sorted(x[0] for x in lines_with(figure_pdf(figure), "obs/null = "))
    entries = [e for e in drawn(other, letter) if e["as_drawn"] == v3]
    lines = lines_with(figure_pdf(other), v3)
    inv = INVENTORY[t3]
    ok = (len(entries) == 1 and len(lines) == 1 and rounded(float(inv["value"]), 3) == v3
          and p4.printed_agrees(inv["value"], float(entries[0]["value_read"])) and legend.count(v3) == 1
          and "%s %s" % (other, letter) in legend)
    verdict = HOLDS if ok else NOT
    rows.append(("%s is the value of the within-human panel of %s %s (entry %s)" % (v3, other, letter, t3), verdict,
                 "`%s`, page 1; `%s`, the entry of %s, panel %s, drawn as %s; `%s`, row %s"
                 % (rel(figure_pdf(other)), rel(FIGURES / "figure_values.json"), other, letter, v3, rel(INVENTORY_FILE), t3),
                 "the figure prints %s; the record of the build read %s; the inventory has %s"
                 % (listed(quote(x[0]) for x in lines) or "nothing", entries[0]["value_read"] if entries else "-", inv["value"]),
                 ["%s: the entry of the record is %s, read from `%s`, field `%s`. The row of the inventory is %s. The legend names "
                  "the panel beside the number: %s."
                  % (verdict, quote(entries[0]["what"]) if entries else "-", entries[0]["file"] if entries else "-",
                     entries[0]["field"] if entries else "-", quote(inv["description"]), "%s %s" % (other, letter) in legend)]))
    overlap = lookup["overlap"]
    set2 = lookup["set2_scripts13_as_rebuilt_by_rv9"]
    ok = overlap["datasets_set2_six_types"] == pooled and str(pooled) in p4.tokens(legend) and rel(L5B_JSON) in TRACKED
    verdict = HOLDS if ok else NOT
    rows.append(("The human arm of that panel is the set pooled across %d datasets" % pooled, verdict,
                 "`%s`, fields `overlap.datasets_set2_six_types` and `set2_scripts13_as_rebuilt_by_rv9`" % rel(L5B_JSON),
                 "datasets of the pooled set on the six types: %s" % overlap["datasets_set2_six_types"],
                 ["%s: the lookup (%s, script `%s`) counts the datasets of the pooled human set on the six shared types (%s). How the "
                  "set is drawn: %s. Datasets of each type in the table of the lookup (`%s`, column `set2_datasets`): %s; a dataset "
                  "can give more than one type, and the %d is the number of different datasets."
                  % (verdict, lookup["lookup"], lookup["script"], listed(lookup["six_shared_types"]), quote(set2["selection_rule"]),
                     rel(L5B_CSV), listed("%s %s" % (r["cell_type"], r["set2_datasets"]) for r in table), overlap["datasets_set2_six_types"])]))
    set1 = lookup["set1_scripts09"]
    ids = sorted({x for r in table for x in r["set1_dataset_ids"].split(";") if x})
    single = [r["set1_datasets"] for r in table]
    ok = (set(single) == {"1"} and overlap["datasets_set1"] == p4.NUMBER_WORDS[word] == len(ids)
          and word in legend and len(table) == len(lookup["six_shared_types"]))
    verdict = HOLDS if ok else NOT
    rows.append(("The human set of %s takes each type from a single dataset, %s datasets in all" % (figure, word), verdict,
                 "`%s`, column `set1_datasets` and `set1_dataset_ids`; `%s`, field `overlap.datasets_set1`" % (rel(L5B_CSV), rel(L5B_JSON)),
                 "datasets of each of the %d types: %s; different datasets: %d; `overlap.datasets_set1`: %s"
                 % (len(table), listed(single), len(ids), overlap["datasets_set1"]),
                 ["%s: how the set is drawn: %s. The legend says: %s"
                  % (verdict, quote(set1["selection_rule"]),
                     " / ".join(quote(s) for s in full_sentences(legend) if word in s or str(pooled) in s))]))
    further = ["The lines of %s that begin with the ratio: %s. Its two values are %s and %s and no other."
               % (figure, listed(quote(x) for x in both), v1, v2),
               "Which comparison each row is, by the inventory: %s."
               % "; ".join("%s, %s" % (t, quote(INVENTORY[t]["description"])) for t in (t1, t2, t3))]
    return rows, further


# ------------------------------------------------------------------------------------------------ point 12

def point_12(text):
    found = re.match(r"Methods, line (\d+): Scheme A standardizes each gene across the (\d+) stacked centroids of the two species, and "
                     r"Scheme B across the cells of each species, against `([^`]+)`\.$", text)
    if not found:
        raise RuntimeError("the point is not worded as this check reads it")
    number, stacked, path = int(found.group(1)), int(found.group(2)), found.group(3)
    _, tree = parse(REPO / path)
    results = load_json(GENESTD)
    public = rows_of(TABLES / "S8_Table.csv")
    schemes = sorted(set(re.findall(r"Scheme [A-Z]", text)))
    sentence = [s for s in full_sentences(MS[number]) if len(schemes) == 2 and all(x in s for x in schemes)]
    n_types = len(results["per_type_resid"]["A"])
    rows = []

    line_a, value_a, _ = one_assignment(tree, "combinedA")
    used = [n for n in p4_names(value_a) if n != "combined"]
    stack = one_assignment(tree, "combined")
    moments = [(n, one_assignment(tree, n)) for n in used]
    chain = []
    for n, (line, value, place) in moments:
        chain.append((n, line, ast.unparse(value.elts[place]) if isinstance(value, ast.Tuple) else ast.unparse(value)))
    base = [(n, one_assignment(tree, n)) for n in sorted({x for _, _, src in chain for x in re.findall(r"\b[a-z]+_[a-z]\b", src)} - set(used))]
    for n, (line, value, place) in base:
        chain.append((n, line, ast.unparse(value.elts[place]) if isinstance(value, ast.Tuple) else ast.unparse(value)))
    over_stack = [src for _, _, src in chain if re.fullmatch(r"combined\.(mean|std)\(0(, ddof=0)?\)", src)]
    ok = (ast.unparse(stack[1]) == "np.vstack([H, M])" and len(over_stack) == 2 and 2 * n_types == stacked
          and str(stacked) in p4.tokens(sentence[0] if sentence else "") and len(sentence) == 1 and path in TRACKED
          and any(str(stacked) in r["scheme"] and r["scheme"].startswith("A") for r in public))
    verdict = HOLDS if ok else NOT
    rows.append(("Scheme A standardizes each gene across the %d stacked centroids of the two species" % stacked, verdict,
                 "`%s`, lines %d to %d, read as a syntax tree; `%s`, `per_type_resid.A` (the number of types)"
                 % (path, min([stack[0]] + [c[1] for c in chain]), line_a, rel(GENESTD)),
                 "`combinedA = %s`; `combined = %s`; types: %d, so %d rows in the stack"
                 % (ast.unparse(value_a), ast.unparse(stack[1]), n_types, 2 * n_types),
                 ["%s: line %d sets `combinedA = %s`, with %s. `combined` is the human centroids stacked on the mouse centroids (line "
                  "%d: `%s`), one row for each type and species, and the mean and the standard deviation are taken over its rows "
                  "(axis 0), gene by gene. The result file has %d types, so the stack has %d rows. S8 Table names the scheme %s."
                  % (verdict, line_a, ast.unparse(value_a), "; ".join("`%s = %s` (line %d)" % (n, src, line) for n, line, src in chain),
                     stack[0], ast.unparse(stack[1]), n_types, 2 * n_types,
                     listed(quote(r["scheme"]) for r in public if r["scheme"].startswith("A")))]))

    line_b, value_b, _ = one_assignment(tree, "combinedB")
    used = sorted(set(p4_names(value_b)) - {"np", "H", "M"})
    chain = []
    for n in used:
        line, value, place = one_assignment(tree, n)
        chain.append((n, line, ast.unparse(value.elts[place]) if isinstance(value, ast.Tuple) else ast.unparse(value)))
    sources = sorted({x for _, _, src in chain for x in re.findall(r"\b(?:mu|sd)[A-Z]\b", src)} - set(used))
    readers = []
    for n in sources:
        line, value, place = one_assignment(tree, n)
        readers.append((n, line, ast.unparse(value), strings_of(value)))
    helper = sorted({ast.unparse(one_assignment(tree, n)[1].func) for n in sources})
    over_cells = function(tree, helper[0]) if len(helper) == 1 else None
    body = [ast.unparse(s) for s in ast.walk(over_cells) if isinstance(s, (ast.Assign, ast.AugAssign, ast.Return))] if over_cells else []
    files = sorted({s for _, _, _, strings in readers for s in strings if s.endswith(".h5ad")})
    ok = (re.fullmatch(r"np\.vstack\(\[\(H - mu(\w)\) / sd\1_s, \(M - mu(\w)\) / sd\2_s\]\)", ast.unparse(value_b)) is not None
          and len(files) == 2 and len(helper) == 1 and any(".sum(0)" in s for s in body) and any(s.startswith("mean = s / n") for s in body)
          and len(sentence) == 1 and any(r["scheme"].startswith("B") and "cells" in r["scheme"] for r in public))
    verdict = HOLDS if ok else NOT
    rows.append(("Scheme B standardizes each gene across the cells of each species", verdict,
                 "`%s`, lines %d to %d and the function `%s`, read as a syntax tree" % (path, min(r[1] for r in readers) if readers else 0,
                                                                                    line_b, helper[0] if helper else "-"),
                 "`combinedB = %s`; the means and standard deviations are read from %s" % (ast.unparse(value_b), listed("`%s`" % f for f in files)),
                 ["%s: line %d sets `combinedB = %s`: the human centroids are standardized with the mean and the standard deviation of "
                  "the human file and the mouse centroids with those of the mouse file (%s). The function `%s` (lines %s) reads a "
                  "file of cells in blocks of rows and returns, for each gene, the mean and the standard deviation over all its rows, "
                  "the cells (%s). S8 Table names the scheme %s."
                  % (verdict, line_b, ast.unparse(value_b), "; ".join("`%s`, line %d: `%s`" % (n, line, src) for n, line, src, _ in readers),
                     helper[0] if helper else "-", "%d to %d" % (over_cells.lineno, over_cells.end_lineno) if over_cells else "-",
                     "; ".join("`%s`" % s for s in body if s.startswith(("n, G", "s +=", "mean =", "return"))),
                     listed(quote(r["scheme"]) for r in public if r["scheme"].startswith("B")))]))
    layer1 = results["layer1"]
    further = ["The sentence of line %d: %s" % (number, " / ".join(quote(s) for s in sentence) or "(not found)"),
               "The two ratios of that sentence, not asked: `layer1.A.obs_null` is %r and `layer1.B.obs_null` %r in `%s`, which are %s "
               "and %s at three decimals; the sentence prints both: %s."
               % (layer1["A"]["obs_null"], layer1["B"]["obs_null"], rel(GENESTD), rounded(layer1["A"]["obs_null"], 3),
                  rounded(layer1["B"]["obs_null"], 3),
                  bool(sentence) and all(rounded(layer1[x]["obs_null"], 3) in sentence[0] for x in ("A", "B")))]
    return rows, further


# ------------------------------------------------------------------------------------------------ point 13

def table_csv(label):
    return TABLES / (label.replace(" ", "_") + ".csv")


def legend_of_table(label):
    """The heading of a supporting table in the manuscript and the line of its legend under it: (line, heading, legend)."""
    hits = [n for n in range(1, len(MS)) if MS[n].startswith(label + ". ")]
    if len(hits) != 1:
        raise RuntimeError("the heading of %s is found %d times" % (label, len(hits)))
    return hits[0], MS[hits[0]], MS[hits[0] + 1]


def point_13(text):
    found = re.match(r"Methods, line (\d+): (S\d+ Table) holds the number of ([a-z-]+) types under each scheme, (\d+) of (\d+) "
                     r"under (Scheme [A-Z]), and (S\d+ Table) the rank-1 driver genes under (Scheme [A-Z])\. Say how many rows "
                     r"(S\d+ Table) has\.$", text)
    if not found:
        raise RuntimeError("the point is not worded as this check reads it")
    number, t_counts, phrase, one, of, scheme, t_genes, scheme_genes, t_rows = found.groups()
    number, one, of = int(number), int(one), int(of)
    letter = scheme.split()[-1]
    results = load_json(GENESTD)
    counts, genes = rows_of(table_csv(t_counts)), rows_of(table_csv(t_genes))
    column = [c for c in counts[0] if phrase.replace("-", "_") in c]
    stored = results["cpc1"]
    pairs = [(r["scheme"], r["scheme"].split(":")[0] if r["scheme"].split(":")[0] in stored else "base", r[column[0]] if column else None)
             for r in counts]
    key_genes = [k for k in results if k.startswith("variant%s" % scheme_genes.split()[-1]) and "rank1" in k]
    stored_genes = results[key_genes[0]] if len(key_genes) == 1 else {}
    n_types = len(stored_genes)
    sentence = [s for s in full_sentences(MS[number]) if t_counts in s and t_genes in s]
    n8, head8, legend8 = legend_of_table(t_counts)
    n9, head9, legend9 = legend_of_table(t_genes)
    _, tree = parse(GENESTD_SCRIPT)
    counted = sorted({n.value.lineno for n in ast.walk(tree) if isinstance(n, ast.keyword) and n.arg == "n_" + phrase.replace("-", "_")})
    classed = sorted({n.lineno for n in ast.walk(tree) if isinstance(n, ast.Constant) and n.value == phrase})
    tests = sorted({c.func.id for n in ast.walk(tree) if isinstance(n, ast.IfExp) and any(
        isinstance(x, ast.Constant) and x.value == phrase for x in ast.walk(n)) for c in ast.walk(n.test)
        if isinstance(c, ast.Call) and isinstance(c.func, ast.Name)})
    test_lines = [(function(tree, t).lineno, function(tree, t).end_lineno) for t in tests]
    not_specific = sorted(set(stored_genes) - set(stored[letter].get("specific_types", [])))
    rows = []

    ok = (len(column) == 1 and sorted(k for _, k, _ in pairs) == sorted(stored)
          and all(int(v) == stored[k]["n_" + phrase.replace("-", "_")] for _, k, v in pairs)
          and column[0].endswith("_%d" % of) and n_types == of and phrase in legend8 and rel(GENESTD) in TRACKED)
    verdict = HOLDS if ok else NOT
    rows.append(("%s holds the number of %s types under each scheme" % (t_counts, phrase), verdict,
                 "`%s`, column `%s`; `%s`, fields `cpc1.<run>.n_%s`"
                 % (rel(table_csv(t_counts)), listed(column), rel(GENESTD), phrase.replace("-", "_")),
                 "; ".join("%s: %s in the table, %s stored (`cpc1.%s`)" % (quote(name), v, stored[k]["n_" + phrase.replace("-", "_")], k)
                           for name, k, v in pairs),
                 ["%s: the table has %d rows, one for the run without standardization and one for each scheme, and its column `%s` "
                  "holds the three counts that the result file stores; the column names the %d types, and the result file has %d. "
                  "The legend of %s (line %d) says that the table gives it: %s. In the script that wrote the result file, `%s`, a "
                  "type is counted when its rank-1 gene meets the test `%s` (%s): %s."
                  % (verdict, len(counts), listed(column), of, n_types, t_counts, n8 + 1,
                     " / ".join(quote(s) for s in full_sentences(legend8) if phrase in s) or "(not found)", rel(GENESTD_SCRIPT),
                     listed(tests), listed("lines %d to %d" % x for x in test_lines),
                     " / ".join(source_lines(GENESTD_SCRIPT, n, n) for n in sorted(set(classed + counted))))]))

    b = [v for _, k, v in pairs if k == letter]
    ok = (len(b) == 1 and int(b[0]) == one == stored[letter]["n_" + phrase.replace("-", "_")] and n_types == of
          and len(sentence) == 1 and "%d of %d" % (one, of) in sentence[0] and scheme in sentence[0])
    verdict = HOLDS if ok else NOT
    rows.append(("%d of %d under %s" % (one, of, scheme), verdict,
                 "`%s`, the row of scheme %s; `%s`, field `cpc1.%s.n_%s`; `%s`, line %d"
                 % (rel(table_csv(t_counts)), letter, rel(GENESTD), letter, phrase.replace("-", "_"),
                    rel(TEXT / "manuscript_combined.txt"), number),
                 "the table: %s; stored: %s; types: %d" % (listed(b), stored[letter]["n_" + phrase.replace("-", "_")], n_types),
                 ["%s: the sentence of line %d reads %s The one type: the result file lists the %d types of scheme %s that are not "
                  "counted (`cpc1.%s.specific_types`), and the type that is left of the %d is %s, whose stored rank-1 gene is %s."
                  % (verdict, number, " / ".join(quote(s) for s in sentence) or "(not found)", len(stored[letter].get("specific_types", [])),
                     letter, letter, n_types, listed(not_specific), listed(stored_genes[t] for t in not_specific))]))

    type_col, gene_col = list(genes[0])[:2]
    same = [r for r in genes if stored_genes.get(r[type_col]) == r[gene_col]]
    ok = len(same) == len(genes) > 0 and len(key_genes) == 1 and scheme_genes in head9 and "rank1" in gene_col.lower()
    verdict = HOLDS if ok else NOT
    rows.append(("%s holds the rank-1 driver genes under %s" % (t_genes, scheme_genes), verdict,
                 "`%s`, columns `%s` and `%s`; `%s`, field `%s`" % (rel(table_csv(t_genes)), type_col, gene_col, rel(GENESTD), listed(key_genes)),
                 "rows of the table whose gene is the stored rank-1 gene of that type: %d of %d" % (len(same), len(genes)),
                 ["%s: the rows are %s. The heading of the table (line %d) reads %s"
                  % (verdict, listed("%s %s" % (r[type_col], r[gene_col]) for r in genes), n9, quote(head9))]))

    in_words = re.findall(r"\b(%s)\b" % "|".join(p4.NUMBER_WORDS), legend9)
    ok = [p4.NUMBER_WORDS[w] for w in in_words] == [len(genes)] and all(r[gene_col] in legend9 for r in genes)
    verdict = HOLDS if ok else NOT
    rows.append(("How many rows %s has: %d" % (t_rows, len(genes)), verdict,
                 "`%s`; `%s`, line %d (the legend of the table)" % (rel(table_csv(t_genes)), rel(TEXT / "manuscript_combined.txt"), n9 + 1),
                 "rows: %d; the number of cell types that the legend gives in words: %s" % (len(genes), listed(in_words)),
                 ["%s: %s has %d rows under its header. Its legend reads %s Every gene of the table stands in the legend: %s. The "
                  "result file stores the rank-1 gene of each of its %d types; the table shows %d of them."
                  % (verdict, t_rows, len(genes), quote(legend9), all(r[gene_col] in legend9 for r in genes), n_types, len(genes))]))
    return rows, []


# ------------------------------------------------------------------------------------------------ point 14

def point_14(text):
    found = re.match(r"Methods, line (\d+): ([\d,]+) and ([\d,]+) are the smallest and the largest number of cells of a matched type over "
                     r"the (\w+) pairs, the numbers that line (\d+) gives\.$", text)
    if not found:
        raise RuntimeError("the point is not worded as this check reads it")
    number, low, high, word, other = found.groups()
    number, other = int(number), int(other)
    low_n, high_n = int(low.replace(",", "")), int(high.replace(",", ""))
    table = rows_of(L3B)
    lookup = HERE / "LOOKUPS_brief3.md"
    lookup_lines = lookup.read_text(encoding="utf-8").split("\n")
    heads = [i for i, l in enumerate(lookup_lines) if l.startswith("|") and re.search(r"at least (\d+) nuclei in both", l)]
    if len(heads) != 1:
        raise RuntimeError("the table of the lookup that gives the rule is found %d times" % len(heads))
    threshold = int(re.search(r"at least (\d+) nuclei in both", lookup_lines[heads[0]]).group(1))
    recorded = {}
    for l in lookup_lines[heads[0] + 2:]:
        if not l.startswith("|"):
            break
        cells = [c.strip() for c in l.strip("|").split("|")]
        recorded[cells[0]] = int(cells[1])
    species = sorted({r["species"] for r in table})
    count = {s: {r["group"]: int(r["nuclei"]) for r in table if r["species"] == s} for s in species}
    per_pair = {}
    for i, a in enumerate(species):
        for b in species[i + 1:]:
            matched = sorted(g for g in count[a] if g in count[b] and count[a][g] >= threshold and count[b][g] >= threshold)
            values = [(count[s][g], s, g) for g in matched for s in (a, b)]
            per_pair["%s × %s" % (a, b)] = (len(matched), min(values), max(values),
                                            sum(1 for g in matched if count[a][g] > threshold and count[b][g] > threshold))
    least, most = min(v[1] for v in per_pair.values()), max(v[2] for v in per_pair.values())
    n_matched = sorted(v[0] for v in per_pair.values())
    shown = "`%s`, columns `species`, `group` and `nuclei`; `%s`, line %d (the rule and the number of types of each pair)" \
            % (rel(L3B), rel(lookup), heads[0] + 1)
    by_pair = "; ".join("%s: %d matched types, from %s (%s, %s) to %s (%s, %s)"
                        % (name, v[0], commas(v[1][0]), v[1][1], v[1][2], commas(v[2][0]), v[2][1], v[2][2]) for name, v in per_pair.items())
    base = (len(per_pair) == p4.NUMBER_WORDS[word] and recorded == {k: v[0] for k, v in per_pair.items()} and rel(L3B) in TRACKED)
    rows = []
    for printed, value, which in ((low, least, "smallest"), (high, most, "largest")):
        ok = base and value[0] == int(printed.replace(",", "")) and printed.replace(",", "") in p4.tokens(MS[number])
        verdict = HOLDS if ok else NOT
        rows.append(("%s is the %s number of cells of a matched type over the %s pairs" % (printed, which, word), verdict, shown,
                     "the %s count of a matched type in a pair: %s (%s, %s)" % (which, commas(value[0]), value[1], value[2]),
                     ["%s: a type is matched in a pair when it has at least %d nuclei in both species, the rule of the deposit as "
                      "the lookup records it (%s). By that rule: %s. The numbers of matched types are those of the lookup: %s. "
                      "The table counts nuclei, and the two lines of the manuscript call them cells."
                      % (verdict, threshold, quote(lookup_lines[heads[0]].strip("| ").split("|")[0].strip()), by_pair,
                         recorded == {k: v[0] for k, v in per_pair.items()})
                      if not rows else "%s: by the rule and the table of row 1." % verdict]))
    passage = [s for s in sentences(MS[other]) if low in s and high in s]
    here = [s for s in sentences(MS[number]) if low in s and high in s]
    both = all(x.replace(",", "") in p4.tokens(MS[n]) for x in (low, high) for n in (number, other))
    types = all(str(x) in p4.tokens(s) for x in (n_matched[0], n_matched[-1]) for s in passage + here)
    ok = both and len(passage) == 1 and len(here) == 1 and types and "%d-cell" % threshold in MS[other]
    verdict = HOLDS if ok else NOT
    others = [(name, v) for name, v in per_pair.items() if v[1][0] != least[0] or v[2][0] != most[0]]
    rows.append(("They are the numbers that line %d gives" % other, verdict,
                 "`%s`, lines %d and %d" % (rel(TEXT / "manuscript_combined.txt"), other, number),
                 "both numbers stand in both lines: %s; both lines give %d to %d matched types: %s" % (both, n_matched[0], n_matched[-1], types),
                 ["%s: line %d reads %s Line %d reads %s Line %d names the threshold of %d: %s. A matched type with exactly %d nuclei "
                  "in a species, which \"above\" would leave out: %s."
                  % (verdict, other, " / ".join(quote(s) for s in passage) or "(not found)", number,
                     " / ".join(quote(s) for s in here) or "(not found)", other, threshold, "%d-cell" % threshold in MS[other], threshold,
                     "none" if all(v[0] == v[3] for v in per_pair.values()) else listed(name for name, v in per_pair.items() if v[0] != v[3])),
                  "the other range that line %d gives: %s."
                  % (other, "; ".join("%s runs from %s to %s in the table, and line %d holds both numbers: %s"
                                      % (name, commas(v[1][0]), commas(v[2][0]), other,
                                         all(str(x) in p4.tokens(MS[other]) for x in (v[1][0], v[2][0]))) for name, v in others)
                     or "none; every pair has the same smallest and largest count")]))
    return rows, []


# ------------------------------------------------------------------------------------------------ point 15

def point_15(text):
    found = re.match(r"Results, line (\d+): in the files of the (\w+) replication pairs rank 1 is the (\w+) residual, and (\w+) are "
                     r"(.*), so that (.*) say the same\.$", text)
    if not found:
        raise RuntimeError("the point is not worded as this check reads it")
    number, top = int(found.group(1)), found.group(3)
    type_name = found.group(4).rstrip("s")                  # the key of the type in the files
    claims = {}
    for word, n, names in re.findall(r"(\w+) of (\d+) in (.+?)(?=,? (?:and )?\w+ of \d+ in |$)", found.group(5)):
        rank = ORDINALS[word] if word in ORDINALS else int(re.match(r"\d+", word).group(0))
        for name in names.split(" and in "):
            claims[name] = (rank, int(n))
    phrases = re.findall(r"\"([^\"]+)\"", found.group(6))
    directions = sorted({p.split("-")[-1].split()[-1] for p in phrases}, key=lambda d: d != top)      # the direction of rank 1 first
    if len(directions) != 2 or directions[0] != top:
        raise RuntimeError("the phrases of the point do not name the two directions as this check reads them")
    sentence = [s for s in full_sentences(MS[number]) if all(p in s for p in phrases)]
    said, said_as, turned = {}, {}, []
    if len(sentence) == 1:
        pattern = (r"(the (?:(\w+)-)?(%s))(?: \w+)? of (\d+)(?: \w+)? in (.+?)(?=,? (?:and )?the (?:\w+-)?(?:%s)|\.?$)"
                   % ("|".join(directions), "|".join(directions)))
        for phrase, word, direction, n, names in re.findall(pattern, sentence[0]):
            k = ORDINALS[word] if word else 1
            if direction != top:
                turned.append("%s of %s is the %s from the %s" % (phrase, n, ordinal(int(n) - k + 1), top))
            for name in names.split(" and in "):
                said[name] = (k if direction == top else int(n) - k + 1, int(n))
                said_as[name] = phrase
    book = openpyxl.load_workbook(TABLES / "S1_Table.xlsx", read_only=True)
    sheet_title = book.worksheets[1].title
    sheet = list(book.worksheets[1].iter_rows(values_only=True))
    by_type = {r[0]: dict(zip(sheet[0], r)) for r in sheet[1:] if r[0]}
    rv13 = load_json(RV13)
    rows = []
    for label, path, field, column in PAIRS:
        if path.suffix == ".csv":
            data = rows_of(path)
            residual, header = {r["cell_type"]: float(r[field]) for r in data}, list(data[0])
        else:
            residual, header = {k: float(v) for k, v in p4.field_of(load_json(path), field).items()}, []
        order = sorted(residual, key=lambda t: -residual[t])
        rank = {t: i + 1 for i, t in enumerate(order)}
        ties = len(set(residual.values())) != len(residual)
        in_table = {t: by_type[t][column] for t in by_type if isinstance(by_type[t][column], (int, float))}
        agree = [t for t in in_table if rank.get(t) == in_table[t]]
        own_rank = [c for c in header if "rank" in c.lower() and c.lower().startswith(field.split("_")[0])]
        in_file = all(int(float(r[own_rank[0]])) == rank[r["cell_type"]] for r in data) if own_rank else None
        ok = (claims.get(label) == (rank[type_name], len(residual)) and said.get(label) == claims.get(label)
              and in_table.get(type_name) == rank[type_name] and len(agree) == len(in_table) > 0 and not ties
              and in_file is not False and rel(path) in TRACKED)
        verdict = HOLDS if ok else NOT
        more = ""
        if path == RV10:
            per_type = p4.field_of(rv13, "columns_replaced.Pan_Census.per_type")
            ranks13 = {t: v["replication_rank_corrected"] for t, v in per_type.items() if "replication_rank_corrected" in v}
            more = (" The ranks that `%s` stores for this pair (`columns_replaced.Pan_Census.per_type`, `replication_rank_corrected`) "
                    "are the same for %d of its %d types, the %s at %s."
                    % (rel(RV13), sum(1 for t in ranks13 if rank.get(t) == ranks13[t]), len(ranks13), type_name, ranks13.get(type_name)))
        rows.append(("%s are %s of %d in %s" % (found.group(4)[:1].upper() + found.group(4)[1:],
                                                 "rank %d" % claims[label][0] if label in claims else "-", claims.get(label, (0, 0))[1], label),
                     verdict,
                     "`%s`, %s; `%s`, sheet '%s', column `%s`"
                     % (rel(path), "column `%s`" % field if header else "field `%s`" % field, rel(TABLES / "S1_Table.xlsx"),
                        sheet_title, column),
                     "types: %d; the %s has the residual %s, the %s when the residuals are sorted from the largest; the table has %s"
                     % (len(residual), type_name, "%.6g" % residual[type_name], ordinal(rank[type_name]), in_table.get(type_name)),
                     ["%s: the file is tracked at the tip: %s%s. No two types have the same residual: %s. The largest residuals are "
                      "those of %s and the smallest that of %s. The column of the pair in the second sheet of S1 Table gives a rank to "
                      "%d of the %d types, and for %d of them it is the place of the type when the residuals are sorted from the "
                      "largest, so rank 1 is the largest residual%s. The sentence says %s for this pair, which is rank %s of %s.%s"
                      % (verdict, rel(path) in TRACKED, "; its columns: %s" % listed("`%s`" % c for c in header) if header else "",
                         not ties, listed("%s (%.4g)" % (t, residual[t]) for t in order[:2]), "%s (%.4g)" % (order[-1], residual[order[-1]]),
                         len(in_table), len(residual), len(agree),
                         "" if in_file is None else "; the file's own column `%s` says the same for every type: %s" % (own_rank[0], in_file),
                         quote(said_as.get(label, "(nothing)")), said.get(label, ("-", "-"))[0], said.get(label, ("-", "-"))[1], more)]))
    same = len(said) == len(claims) == len(PAIRS) == p4.NUMBER_WORDS[found.group(2)] and all(said.get(n) == claims[n] for n in claims)
    verdict = HOLDS if same else NOT
    rows.append(("%s say the same" % found.group(6), verdict,
                 "`%s`, line %d; the rows above" % (rel(TEXT / "manuscript_combined.txt"), number),
                 "; ".join("%s: %s of %d, rank %d" % (name, quote(said_as.get(name, "-")), said.get(name, (0, 0))[1], said.get(name, (0, 0))[0])
                           for name in claims),
                 ["%s: the sentence reads %s A phrase with \"%s\" counts from the %s residual, which is rank 1, and one with \"%s\" "
                  "from the other end: %s. Each phrase gives the rank and the number of types that the point gives for its pair: %s."
                  % (verdict, " / ".join(quote(s) for s in sentence) or "(not found)", directions[0], top, directions[-1],
                     "; ".join(turned) or "no phrase counts from that end", same)]))
    return rows, []


def ordinal(n):
    return "%d%s" % (n, "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))


# ------------------------------------------------------------------------------------------------ point 16

def point_16(text):
    found = re.match(r"Methods, line (\d+), against item (\d+) of the footnote of (S\d+ Table) and the closed inventory: (T\d+) has no "
                     r"p-value; (T\d+(?:, T\d+)* and T\d+) each stand for a set of ([a-z-]+); no other family row is of either kind\.$", text)
    if not found:
        raise RuntimeError("the point is not worded as this check reads it")
    number, item, table, no_p, sets, kind = found.groups()
    number, item = int(number), int(item)
    set_ids = re.findall(r"T\d+", sets)
    one = kind.rstrip("s")
    clauses = text.split(": ", 1)[1].rstrip(".").split("; ")     # the three statements of the point, in its words
    footnote = [s for s in S13_SECOND if s.startswith("%d. " % item)]
    if len(footnote) != 1:
        raise RuntimeError("item %d of the footnote is found %d times" % (item, len(footnote)))
    family = [t for t, r in INVENTORY.items() if r["class"] == "family"]
    without = [t for t in family if not INVENTORY[t]["raw_p"].strip()]
    as_sets = [t for t in family if one in INVENTORY[t]["raw_p_how"] or one in INVENTORY[t]["source_field"]]
    note_only = [t for t in family if one in INVENTORY[t]["note"] and t not in as_sets]
    public_family = [t for t, r in S13_ROWS.items() if r["Class"] == "family"]
    public_without = [t for t in public_family if not re.search(r"\d", str(S13_ROWS[t]["Raw p"]))]
    shown = "`%s`, columns `class`, `raw_p`, `raw_p_how` and `source_field`; `%s`, both sheets" % (rel(INVENTORY_FILE), rel(TABLES / "S13_Table.xlsx"))
    rows = []

    row = INVENTORY[no_p]
    ok = (no_p in without and row["class"] == "family" and no_p in public_without and clauses[0] in footnote[0])
    verdict = HOLDS if ok else NOT
    rows.append((clauses[0], verdict, shown,
                 "the inventory: class %s, `raw_p` %s, `raw_p_how` %s; the table: Raw p %s"
                 % (row["class"], quote(row["raw_p"]) if row["raw_p"] else "empty", quote(row["raw_p_how"]), quote(S13_ROWS[no_p]["Raw p"])),
                 ["%s: the row is %s, with the value %s. Its note in the table: %s The footnote says it in the words of the point: %s."
                  % (verdict, quote(row["description"]), quote(row["value"]), quote(S13_ROWS[no_p]["Note"]), clauses[0] in footnote[0])]))

    counts = {t: re.search(r"of (\w+) %ss" % re.escape(one), INVENTORY[t]["raw_p_how"]) for t in set_ids}
    ok = all(t in as_sets and INVENTORY[t]["class"] == "family" and counts[t] for t in set_ids) and clauses[1] in footnote[0]
    verdict = HOLDS if ok else NOT
    rows.append((clauses[1], verdict, shown,
                 "; ".join("%s: %s %ss" % (t, counts[t].group(1) if counts[t] else "?", one) for t in set_ids),
                 ["%s: %s. The footnote says it in the words of the point: %s."
                  % (verdict, "; ".join("%s (%s): `raw_p_how` %s; its note in the table: %s"
                                        % (t, quote(INVENTORY[t]["description"]), quote(INVENTORY[t]["raw_p_how"]), quote(S13_ROWS[t]["Note"]))
                                        for t in set_ids), clauses[1] in footnote[0])]))

    ok = without == [no_p] and sorted(as_sets) == sorted(set_ids) and public_without == [no_p] and len(family) == len(public_family)
    verdict = HOLDS if ok else NOT
    pass_rate = [t for t, r in INVENTORY.items() if r["class"] == "pass rate"]
    rows.append((clauses[2][:1].upper() + clauses[2][1:], verdict, shown,
                 "family rows: %d; with no p-value: %s; that stand for a set of %s: %s"
                 % (len(family), listed(without), kind, listed(as_sets)),
                 ["%s: of the %d family rows of the inventory, `raw_p` is empty in %s and in no other; `raw_p_how` or `source_field` "
                  "holds \"%s\" in %s and in no other. In the table, the family rows whose cell Raw p holds no digit: %s."
                  % (verdict, len(family), listed(without), one, listed(as_sets), listed(public_without)),
                  "the word \"%s\" stands in the note of the inventory for %s as well: %s"
                  % (one, listed(note_only) or "no other family row",
                     "; ".join("%s (%s): %s Its `raw_p_how` is %s: one p-value for one hypothesis."
                               % (t, quote(INVENTORY[t]["description"]),
                                  " / ".join(quote(s) for s in full_sentences(INVENTORY[t]["note"]) if one in s),
                                  quote(INVENTORY[t]["raw_p_how"])) for t in note_only) or "nothing to add"),
                  "rows that count the cells of a sweep or of repeated %s are of the class \"pass rate\" (%d rows), outside the family."
                  % (kind, len(pass_rate))]))

    numbers = dict(p4.NUMBER_WORDS, one=1)
    sentence = [s for s in full_sentences(MS[number]) if kind in s and clauses[0].split(" ", 1)[1] in s]
    in_words = [numbers[w.lower()] for w in re.findall(r"[A-Za-z]+", sentence[0]) if w.lower() in numbers] if len(sentence) == 1 else []
    named = sorted(set(re.findall(r"T\d+", footnote[0])), key=lambda t: int(t[1:]))
    after = [s for s in full_sentences(MS[number]) if table in s and "footnote" in s]
    ok = (in_words == [len(set_ids) + 1, 1, len(set_ids)] and named == sorted([no_p] + set_ids, key=lambda t: int(t[1:]))
          and bool(after))
    verdict = HOLDS if ok else NOT
    rows.append(("Line %d and item %d of the footnote give the same rows" % (number, item), verdict,
                 "`%s`, line %d; `%s`, second sheet, item %d" % (rel(TEXT / "manuscript_combined.txt"), number, rel(TABLES / "S13_Table.xlsx"), item),
                 "the numbers of the sentence, in words: %s; the rows that the item names: %s" % (listed(in_words), listed(named)),
                 ["%s: the sentence of line %d reads %s The item reads %s"
                  % (verdict, number, " / ".join(quote(s) for s in sentence + [s for s in after if s not in sentence]) or "(not found)",
                     quote(footnote[0]))]))
    return rows, []


# ------------------------------------------------------------------------------------------------ point 17

UNIVARIATE = REPO / "analysis/biological_predictors/univariate_correlations.csv"
BIOPRED = REPO / "analysis/biological_predictors/biological_predictors.py"


def shared_words(a, b):
    """The words that two names share: a word of one that begins a word of the other, three letters or more, a final
    s left off (so that "seq" meets "sequence")."""
    wa = {w.lower().rstrip("s") for w in re.findall(r"[A-Za-z0-9]+", a)}
    wb = {w.lower().rstrip("s") for w in re.findall(r"[A-Za-z0-9]+", b)}
    return sorted({min(x, y, key=len) for x in wa for y in wb if min(len(x), len(y)) >= 3 and (x.startswith(y) or y.startswith(x))})


def point_17(text):
    found = re.match(r"Results, line (\d+): sheet (\d+) of (S\d+ Table) holds the correlations of single factors with the Procrustes "
                     r"residual that the sentence sums up\.$", text)
    if not found:
        raise RuntimeError("the point is not worded as this check reads it")
    number, sheet_n, table = int(found.group(1)), int(found.group(2)), found.group(3)
    sentence = [s for s in full_sentences(MS[number]) if table in s]
    if len(sentence) != 1:
        raise RuntimeError("line %d has %d sentences that cite %s" % (number, len(sentence), table))
    par = re.search(r"\(([^()]*); %s[^()]*\)" % re.escape(table), sentence[0])
    named = [x for x in par.group(1).split(", ") if not x.startswith("and ")] if par else []
    rest = [x for x in par.group(1).split(", ") if x.startswith("and ")] if par else []
    book = openpyxl.load_workbook(TABLES / (table.replace(" ", "_") + ".xlsx"), read_only=True)
    ws = book.worksheets[sheet_n - 1]
    sheet = [r for r in ws.iter_rows(values_only=True) if r and r[0] is not None]
    head, body = [str(c) for c in sheet[0]], sheet[1:]
    source = {r["feature"]: r for r in rows_of(UNIVARIATE)}
    agree = [r for r in body if r[0] in source and abs(float(r[1]) - float(source[r[0]]["spearman_rho"])) <= 0.00005 + 1e-12
             and abs(float(r[2]) - float(source[r[0]]["p_value"])) <= 0.00005 + 1e-12 and int(r[3]) == int(source[r[0]]["n"])]
    _, tree = parse(BIOPRED)
    uni, load = function(tree, "run_univariate"), function(tree, "load_residuals")
    corr = [c for c in ast.walk(uni) if isinstance(c, ast.Call) and ast.unparse(c.func).endswith("spearmanr")]
    y = named_assignments(uni, "y")
    renamed = [(k.value, v.value) for d in ast.walk(load) if isinstance(d, ast.Dict) for k, v in zip(d.keys, d.values)
               if isinstance(k, ast.Constant) and isinstance(v, ast.Constant)]
    res_path = strings_of(one_assignment(tree, "RESIDUALS_CSV")[1])
    written = [c for c in method_calls(tree, "to_csv") if UNIVARIATE.name in strings_of(c)]
    primary_out = module_constants(parse(PRIMARY_SCRIPT)[1])["OUTPUT_DIR"][0]
    n1, head1, legend1 = legend_of_table(table)
    of_sheet = re.search(r"Sheet %d: ([^.]*\.)" % sheet_n, legend1)
    ns = sorted({int(r[3]) for r in body})
    by_script = (len(corr) == 1 and len(y) == 1 and len(renamed) == 1 and ast.unparse(y[0][1]).endswith("['%s']" % renamed[0][1])
                 and "y" in [n.id for a in corr[0].args for n in ast.walk(a) if isinstance(n, ast.Name)]
                 and len(res_path) == 1 and Path(res_path[0]).parent == Path(primary_out) and len(written) == 1)
    rows = []
    ok = (len(agree) == len(body) == len(source) > 0 and by_script and of_sheet is not None
          and [str(len(body))] + [str(n) for n in ns] == p4.tokens(of_sheet.group(1)) and rel(UNIVARIATE) in TRACKED)
    verdict = HOLDS if ok else NOT
    rows.append(("Sheet %d of %s holds correlations of single factors with the Procrustes residual" % (sheet_n, table), verdict,
                 "`%s`, sheet '%s'; `%s`; `%s`, functions `%s` and `%s`, read as a syntax tree"
                 % (rel(TABLES / (table.replace(" ", "_") + ".xlsx")), ws.title, rel(UNIVARIATE), rel(BIOPRED), uni.name, load.name),
                 "rows of the sheet: %d; rows whose correlation, p-value and n are those of the result file at four decimals: %d; n in "
                 "every row: %s" % (len(body), len(agree), listed(ns)),
                 ["%s: the sheet has the columns %s and one row for each of %d features: %s. The result file is written by `%s` "
                  "(line %s), whose function `%s` computes `%s` (line %s) for each feature, with `y = %s` (line %s); `%s` reads the "
                  "column `%s` of `%s`, a file of the folder to which the primary script `%s` writes, and names it `%s`. The legend "
                  "of %s (line %d) says of the sheet: %s"
                  % (verdict, listed("`%s`" % c for c in head), len(body), listed("%s (%s)" % (r[0], r[1]) for r in body), rel(BIOPRED),
                     listed(c.lineno for c in written), uni.name, ast.unparse(corr[0]) if corr else "-",
                     listed(c.lineno for c in corr), ast.unparse(y[0][1]) if y else "-", listed(h[0] for h in y), load.name,
                     renamed[0][0] if renamed else "-", listed(res_path), rel(PRIMARY_SCRIPT), renamed[0][1] if renamed else "-",
                     table, n1 + 1, quote("Sheet %d: %s" % (sheet_n, of_sheet.group(1))) if of_sheet else "(not found)")]))

    features = [str(r[0]) for r in body]
    rho = {str(r[0]): r[1] for r in body}
    list_lines = [n for n in range(1, len(S1)) if len(re.findall(r" \(\d\) ", S1[n])) >= 5]
    items = []
    if len(list_lines) == 1:
        pieces = re.split(r" \((\d)\) ", S1[list_lines[0]])
        items = [(int(pieces[i]), re.split(r", | \(|\. ", pieces[i + 1])[0]) for i in range(1, len(pieces) - 1, 2)]
    nulls = {int(m.group(1)): t for t, r in INVENTORY.items() for m in [re.match(r"Null (\d+):", r["description"])] if m}
    found_for, parts, nearest = {}, [], {}
    for factor in named:
        in_sheet = [(f, shared_words(factor, f)) for f in features if shared_words(factor, f)]
        in_s1 = sorted(((n, name, shared_words(factor, name)) for n, name in items if shared_words(factor, name)),
                       key=lambda x: (-len(x[2]), x[0]))
        found_for[factor] = in_sheet
        nearest[factor] = nulls.get(in_s1[0][0]) if in_s1 else None
        parts.append("\"%s\": rows of the sheet that share a word with it: %s; items of the list of S1 Text (line %s) that do: %s"
                     % (factor, listed("%s (ρ %s; the word %s)" % (f, rho[f], listed(w)) for f, w in in_sheet) or "none",
                        listed(list_lines),
                        listed("(%d) %s%s" % (n, name, ", which is %s of the inventory, with its values in `%s` (tracked at the tip: %s)"
                                              % (nulls[n], INVENTORY[nulls[n]]["source_file"],
                                                 all(x.strip() in TRACKED for x in INVENTORY[nulls[n]]["source_file"].split(";")))
                                              if n in nulls else "")
                               for n, name, _ in in_s1) or "none"))
    missing = [f for f in named if not found_for[f]]
    # the rows of the inventory that name the sheet in one of their cells, grouped by the columns that do
    naming = {}
    for t, r in INVENTORY.items():
        columns = tuple(c for c, v in r.items() if ws.title in str(v))
        if columns:
            naming.setdefault(columns, []).append(t)
    named_rows = [t for group in naming.values() for t in group]
    ok = bool(named) and not missing
    verdict = HOLDS if ok else NOT
    rows.append(("Every factor that the sentence names has a row in the sheet", verdict,
                 "`%s`, line %d; `%s`, sheet '%s', column `%s`; `%s`, line %s"
                 % (rel(TEXT / "manuscript_combined.txt"), number, rel(TABLES / (table.replace(" ", "_") + ".xlsx")), ws.title, head[0],
                    rel(TEXT / "S1_Text.txt"), listed(list_lines)),
                 "factors that the sentence names: %s; with no row in the sheet: %s" % (listed(quote(f) for f in named), listed(quote(f) for f in missing)),
                 ["%s: the sentence reads %s It names %d factors%s and cites %s and S1 Text together. A row of the sheet is taken to "
                  "be the row of a factor when the two names share a word. %s."
                  % (verdict, quote(sentence[0]), len(named), " and adds %s" % listed(quote(x) for x in rest) if rest else "", table,
                     ". ".join(p[:1].upper() + p[1:] for p in parts)),
                  "what follows for the point: sheet %d holds correlations of single factors with the residual (row 1), and of the "
                  "%d factors that the sentence names it holds a row for %d. %s"
                  % (sheet_n, len(named), len(named) - len(missing),
                     "For %s the correlation is in S1 Text and in the file that the inventory names, and not in the sheet. If the "
                     "sentence is read as summing up what its two sources hold together, nothing is missing from them; if it is "
                     "read as the point words it, with sheet %d holding the correlations that the sentence sums up, the sheet "
                     "does not hold that one. Reported, not changed." % (listed(quote(f) for f in missing), sheet_n) if missing
                     else "Nothing is missing."),
                  "the closed inventory agrees. Its rows that name the sheet '%s' in a cell: %s (%d rows). %s"
                  % (ws.title, "; ".join("%s (in %s)" % (listed(group), listed("`%s`" % c for c in columns))
                                         for columns, group in naming.items()) or "none", len(named_rows),
                     " ".join("The row of the item of S1 Text that is nearest to %s, %s (%s), is not one of them: %s."
                              % (quote(f), nearest[f], quote(INVENTORY[nearest[f]]["description"]), nearest[f] not in named_rows)
                              for f in missing if nearest.get(f)))]))
    return rows, []


# ------------------------------------------------------------------------------------------------ point 18

# British forms to search for. These are search words, not text of the paper. A hit is a whole word of a searched
# place, compared without regard to capitals.
# (a) a word that holds one of these is a hit ("discoloured", "neighbourhood", "haematopoietic")
B_HOLDS = ("colour favour behaviour neighbour honour labour tumour humour vapour rumour flavour harbour vigour rigour odour armour "
           "endeavour saviour parlour savour splendour valour candour clamour demeanour fervour rancour succour ardour "
           "haem aemi oesophag oestr foet paediatr orthopaed gynaec aetiolog diarrhoea faec coeliac oedema anaesth caesarean caecum "
           "caecal palaeo encyclopaed mediaeval dyspnoea apnoea homoeo manoeuvr "
           "artefact sulph grey ageing judgement acknowledgement catalogu analogue homologue orthologue paralogue aluminium "
           "sceptic").split()
# (b) a word that ends with one of these, alone or with s or d, is a hit ("kilometres", "centred")
B_ENDS = "centre fibre litre metre theatre calibre sombre spectre lustre sabre mitre sceptre goitre titre meagre".split()
# (c) these words themselves
B_WORDS = ("centring labelled labelling labeller modelled modelling modeller signalled signalling travelled travelling traveller "
           "cancelled cancelling channelled channelling levelled levelling fuelled fuelling totalled totalling equalled equalling "
           "counselled counselling counsellor dialled dialling tunnelled tunnelling pencilled initialled initialling panelled "
           "panelling marvelled marvellous jewellery jeweller quarrelled quarrelling bevelled funnelled funnelling parcelled "
           "shovelled swivelled unravelled unravelling rivalled spiralled spiralling trialled trialling pedalled medallist woollen "
           "tranquillity focussed focussing biassed enrol enrols enrolment fulfil fulfils fulfilment instalment skilful wilful "
           "distil instil appal enthral defence offence licence pretence practise practised practising programme programmes "
           "whilst amongst learnt spelt dreamt orientated orientate disorientated speciality mould moulds moulded moult smoulder "
           "cosy storey tyre kerb draught draughts pyjamas aeroplane maths cheque chequered plough ploughed gaol anticlockwise "
           "fortnight enquiry enquiries enquire connexion sizeable organiser organisers stabiliser stabilisers fertiliser "
           "fertilisers equaliser normaliser tokeniser optimiser optimisers visualiser synthesiser digitiser randomiser").split()
# (d) a word in -ise, -ised, -ises, -ising, -isation(s) or -isable, or in -yse, -ysed or -ysing, unless it is one of the
#     words below, which American usage spells so as well, alone or after one of the prefixes
B_AMERICAN = set(("rise arise raise promise surprise comprise compromise advertise exercise advise revise supervise devise disguise "
                  "praise appraise cruise bruise poise equipoise noise merchandise franchise enfranchise disenfranchise enterprise "
                  "chastise improvise televise despise excise incise apprise braise liaise premise demise reprise surmise prise wise "
                  "precise imprecise concise expertise paradise treatise turquoise tortoise porpoise anise mortise valise chemise "
                  "cerise marquise malaise mayonnaise polonaise sunrise uprise moonrise guise vise circumcise exorcise fundraise "
                  "denise louise elise eloise heloise annelise").split())
B_PREFIXES = ("un", "re", "non", "mis", "over", "under", "pre", "semi", "self", "well", "ill", "dis", "de", "co", "sub", "out", "up")
B_NOT = set("crises irises ibises pelvises penises trellises metropolises epidermises clitorises disable advisable inadvisable "
            "revisable excisable haemophilus faecalis faecium faecalibacterium".split())
# forms in -wards, which American usage accepts beside the forms without s: listed apart and not counted
B_WARDS = re.compile(r"(?:to|after|back|for|up|down|on|out|in|side|home|sky|east|west|north|south|rear|sea|land)wards")


def british_kind(word, brief_forms):
    """Which kind of British form a word is, or None: "of the brief", "holds", "ends", "word", "ending"."""
    w = word.lower()
    if w in B_NOT:
        return None
    if any(f in w for f in brief_forms):
        return "of the brief"
    if any(s in w for s in B_HOLDS):
        return "holds"
    if re.fullmatch(r"[a-z]*(?:%s)(?:s|d)?" % "|".join(B_ENDS), w):
        return "ends"
    if w in B_WORDS:
        return "word"
    ending = re.fullmatch(r"([a-z]+)is(?:e|ed|es|ing|ation|ations|able)", w)
    if ending:
        base = ending.group(1) + "ise"
        bases = [base] + [base[len(p):] for p in B_PREFIXES if base.startswith(p)]
        return None if any(b in B_AMERICAN or b.endswith("wise") for b in bases) else "ending"
    if re.fullmatch(r"[a-z]{3,}ys(?:e|ed|ing)", w):
        return "ending"
    return None


def british_in(passage, brief_forms):
    """The British forms of a passage: (the word as written, its kind, where it starts), and its -wards forms."""
    hits = [(m.group(0), british_kind(m.group(0), brief_forms), m.start()) for m in re.finditer(r"[A-Za-z]+", passage)]
    hits = [h for h in hits if h[1]] + [(m.group(0), "word", m.start()) for m in re.finditer(r"\bper cent\b", passage)]
    wards = [m.group(0) for m in re.finditer(r"[A-Za-z]+", passage) if B_WARDS.fullmatch(m.group(0).lower())]
    return hits, wards


def around(passage, start, word, width=45):
    cut = passage[max(0, start - width):start + len(word) + width]
    return ("... " if start > width else "") + " ".join(cut.split()) + (" ..." if start + len(word) + width < len(passage) else "")


def point_18(text):
    brief_forms = re.search(r"replaces \(([^)]*)\)", text).group(1).split(", ")
    expected = re.search(r"\"(\w+)\" in the title of reference (\d+)", text)
    section = int(re.search(r"Section (\d+) of the declarations", text).group(1))
    if not brief_forms or not expected:
        raise RuntimeError("the point is not worded as this check reads it")
    heads = {int(re.match(r"SECTION (\d+)\b", DECL[n]).group(1)): n for n in range(1, len(DECL)) if re.match(r"SECTION (\d+)\b", DECL[n])}
    first, last = heads[section], min(n for k, n in heads.items() if n > heads[section])
    refs = [n for n in range(1, len(MS)) if MS[n].strip() == "References"]
    ref_of = {}                                    # the line of each entry of the reference list -> its number
    for n in range(refs[0] + 1 if len(refs) == 1 else len(MS), len(MS)):
        entry = re.match(r"(\d+)\. ", MS[n])
        if entry and int(entry.group(1)) == len(ref_of) + 1:
            ref_of[n] = len(ref_of) + 1

    places = {}                                    # the group of places -> [(the place, the passage)]
    places["the manuscript"] = [("the manuscript, line %d%s" % (n, " (reference %d)" % ref_of[n] if n in ref_of else ""), MS[n])
                                for n in range(1, len(MS))]
    places["S1 Text"] = [("S1 Text, line %d" % n, S1[n]) for n in range(1, len(S1))]
    places["S2 Text"] = [("S2 Text, line %d" % n, S2[n]) for n in range(1, len(S2))]
    places["S13 Table, the first sheet"] = (
        [("S13 Table, first sheet, the header, column %d" % (i + 1), h) for i, h in enumerate(S13_HEAD)]
        + [("S13 Table, first sheet, row %s, column %s" % (t, col), v) for t, row in S13_ROWS.items() for col, v in row.items()
           if isinstance(v, str)])
    places["S13 Table, the second sheet"] = [("S13 Table, second sheet, paragraph %d" % (i + 1), s) for i, s in enumerate(S13_SECOND)]
    places["Section %d of the declarations" % section] = [("the declarations, Section %d, line %d" % (section, n), DECL[n])
                                                         for n in range(first, last)]
    hits, wards, words, left_out = [], {}, {}, {}
    for group, passages in places.items():
        words[group] = sum(len(re.findall(r"[A-Za-z]+", p)) for _, p in passages)
        for place, passage in passages:
            found, w = british_in(passage, brief_forms)
            hits += [(place, word, kind, around(passage, start, word)) for word, kind, start in found]
            for x in w:
                wards.setdefault(x.lower(), []).append(place)
            for m in re.finditer(r"[A-Za-z]+", passage):
                low = m.group(0).lower()
                if re.fullmatch(r"[a-z]+is(?:e|ed|es|ing|ation|ations|able)", low) and british_kind(low, brief_forms) is None:
                    left_out[low] = left_out.get(low, 0) + 1
    of_brief = [h for h in hits if h[2] == "of the brief"]
    others = [h for h in hits if h[2] != "of the brief"]
    rows = []
    verdict = HOLDS if not of_brief else NOT
    rows.append(("None of the %d forms that this pass replaces stands in the three revised texts, in the public wording of S13 Table "
                 "(both sheets) or in Section %d of the declarations" % (len(brief_forms), section), verdict,
                 "; ".join("`%s`" % rel(p) for p in (TEXT / "manuscript_combined.txt", TEXT / "S1_Text.txt", TEXT / "S2_Text.txt",
                                                     TABLES / "S13_Table.xlsx", FIELDS / "declarations_revised.txt")),
                 "hits: %d%s" % (len(of_brief), "".join("; %s: %s (%s)" % (p, quote(w), c) for p, w, _, c in of_brief)),
                 ["%s: the forms are %s. A word of a searched place is a hit when it holds one of them, capitals apart, so that a "
                  "plural or a word with a prefix is found as well. Words searched: %s. Section %d of the declarations is lines %d "
                  "to %d of the file."
                  % (verdict, listed(brief_forms), "; ".join("%s %s" % (g, commas(n)) for g, n in words.items()), section, first, last - 1)]))
    as_expected = [h for h in others if h[1].lower() == expected.group(1) and "(reference %s)" % expected.group(2) in h[0]]
    ok = len(others) == len(as_expected) == 1
    verdict = HOLDS if ok else NOT
    rows.append(("No other British form stands there, but \"%s\" in the title of reference %s" % expected.groups(), verdict,
                 "the same files",
                 "hits: %d%s" % (len(others), "".join("; %s: %s" % (p, quote(w)) for p, w, _, _ in others)),
                 ["%s: every hit with its place: %s. The one that the adviser expects, quoted as published: %s."
                  % (verdict, "; ".join("%s, %s, in %s" % (p, quote(w), quote(c)) for p, w, _, c in others) or "none",
                     listed("%s (%s)" % (quote(h[1]), h[0]) for h in as_expected) or "not found"),
                  "what was searched for beside the forms of the brief: a word that holds one of %d forms (the forms in -our, the "
                  "forms with ae and oe, and others); a word that ends in one of %d forms in -re, alone or with s or d; %d words "
                  "that are searched for as they stand (doubled consonants, forms in -ence, -ogue and -t, and others) and \"per "
                  "cent\" in two words; and every word in -ise, -ised, -ises, -ising, -isation or -isable, or in -yse, -ysed or "
                  "-ysing, that American usage does not spell so as well. The lists are in the script, under \"point 18\"."
                  % (len(B_HOLDS), len(B_ENDS), len(B_WORDS)),
                  "words of the searched places with one of those endings that American usage spells so as well, left out: %s."
                  % (listed("%s (%d)" % x for x in sorted(left_out.items())) or "none"),
                  "forms in -wards, which American usage accepts beside the forms without s, listed apart and not counted: %s."
                  % ("; ".join("\"%s\" %d times (%s)" % (w, len(p), listed(sorted(set(x.split(" (")[0] for x in p))[:12])
                                                         + (" and more" if len(set(p)) > 12 else ""))
                               for w, p in sorted(wards.items())) or "none")]))

    # outside the places that the point names: the other sections of the declarations, the other tables, the figures
    outside = []
    for n in range(1, len(DECL)):
        if not first <= n < last:
            found, _ = british_in(DECL[n], brief_forms)
            sec = max((k for k, at in heads.items() if at <= n), default=None)
            outside += [("the declarations, %s, line %d" % ("Section %d (%s)" % (sec, DECL[heads[sec]].strip()) if sec else "before Section 1", n),
                         word, around(DECL[n], start, word), rel(FIELDS / "declarations_revised.txt")) for word, _, start in found]
    titles = []                                    # hits in a cell that holds a title as its source gives it
    for path in sorted(TABLES.glob("S*_Table.*")):
        if path.name.startswith("S13_") or path.suffix not in (".xlsx", ".csv"):
            continue
        if path.suffix == ".xlsx":
            cells = []
            for ws in openpyxl.load_workbook(path, read_only=True).worksheets:
                grid = list(ws.iter_rows(values_only=True))
                cells += [("sheet '%s', row %d" % (ws.title, i + 1), str(grid[0][j]) if grid and j < len(grid[0]) else "", c)
                          for i, row in enumerate(grid) for j, c in enumerate(row) if isinstance(c, str)]
        else:
            with path.open(newline="", encoding="utf-8") as fh:
                grid = list(csv.reader(fh))
            cells = [("row %d" % (i + 1), grid[0][j] if j < len(grid[0]) else "", c) for i, row in enumerate(grid) for j, c in enumerate(row)]
        for where, column, value in cells:
            found, _ = british_in(value, brief_forms)
            is_title = any(x in column.lower() for x in ("title", "collection_name"))
            (titles if is_title else outside).extend(
                ("%s, %s, column `%s`" % (path.name, where, column), word, around(value, start, word), rel(path)) for word, _, start in found)
    for pdf in sorted((FIGURES / "out").glob("*.pdf")):
        for line, _ in text_layer(pdf)[0]:
            found, _ = british_in(line, brief_forms)
            outside += [("the text layer of %s" % pdf.name, word, line, rel(pdf)) for word, _, start in found]
    submitted_decl = " ".join((FIELDS / "declarations_submitted.txt").read_text(encoding="utf-8").split())
    for place, word, context, file in outside:
        as_submitted = (" The words stand so in the submitted declarations as well: %s." % (context.strip(". ") in submitted_decl)
                        if file.endswith("declarations_revised.txt") else "")
        SEEN.append(("A British form outside the places that point 18 names: %s, in %s" % (quote(word), quote(context)),
                     "`%s`: %s" % (file, place),
                     "point 18 has the three texts, S13 Table and Section %d of the declarations searched; this stands elsewhere in "
                     "a file of the build and no input file of this pass changes it.%s Left as it is; reported." % (section, as_submitted)))
    n_tables = len([p for p in TABLES.glob("S*_Table.*") if not p.name.startswith("S13_") and p.suffix in (".xlsx", ".csv")])
    further = ["Not asked, reported. The same search over the other sections of the declarations file, the %d other tables of "
               "`tables/` (every text cell) and the text layers of the %d figure files: %s."
               % (n_tables, len(list((FIGURES / "out").glob("*.pdf"))),
                  "; ".join("%s: %s, in %s" % (place, quote(word), quote(context)) for place, word, context, _ in outside)
                  or "no hit") + (" Listed under point %d." % N_POINTS if outside else ""),
               "In the cells of those tables that hold a title as its source gives it (a column whose name holds `title` or "
               "`collection_name`): %s. Like the title of reference %s, these are quoted as published, and they are not listed under "
               "point %d." % ("; ".join("%s: %s, in %s" % (place, quote(word), quote(context)) for place, word, context, _ in titles)
                              or "no hit", expected.group(2), N_POINTS)]
    return rows, further



# ------------------------------------------------------------------------------------------------ point 19

SEEN = []          # (the place, where, what was seen): filled by the checks above when a thing belongs to point 19


def places_seen():
    """The places seen while building. What each rests on is read again here or in the check that found it; a place
    is not written if a file no longer shows it."""
    places = list(SEEN)

    # the comment over the label of panel E of S1 Fig, in the script that Part 5 changed
    _, tree = parse(PANEL_SCRIPT)
    func = [n for n in tree.body if isinstance(n, ast.FunctionDef) and "panel" in [a.arg for a in n.args.args]
            and any(isinstance(d, ast.Constant) and d.value == s1fig.PANEL[1] for d in n.args.defaults)]
    notes = [c for c in method_calls(func[0], "annotate") if c.args and isinstance(c.args[0], ast.Constant)] if len(func) == 1 else []
    lines = [c for c in method_calls(func[0], "axvline") if c.args and isinstance(c.args[0], ast.Constant)] if len(func) == 1 else []
    if len(notes) == 1 and len(lines) == 1:
        above = comments_between(PANEL_SCRIPT, lines[0].lineno - 3, lines[0].lineno - 1)
        header = ast.get_docstring(tree, clean=False) or ""
        said = [" ".join(s.split()) for s in re.split(r"(?<=\.)\s+(?=[A-Z])", header) if "comment over the line" in " ".join(s.split())]
        if above and said:
            places.append(("The comment over the label of panel E of S1 Fig in the script that draws the panel: %s"
                           % " / ".join(quote(c[1].lstrip("# ")) for c in above),
                           "`%s`, line %s, over the call of line %d (`%s`)"
                           % (rel(PANEL_SCRIPT), listed(c[0] for c in above), notes[0].lineno, ast.unparse(notes[0].args[0])),
                           "the comment says that the label is kept as the source typed it; since Part 5 the label is the one that "
                           "the brief gives. The brief has the label changed in the place where the script types it and the header "
                           "of the script say so, and the header does: %s It is a comment of a build script, not text of the paper, "
                           "and no file of the figure depends on it. Left as it is; reported."
                           % " ".join(quote(s) for s in said)))
    return places


# ------------------------------------------------------------------------------------------------ the file

def main(argv):
    points, intro, tail = read_points()
    checks = {n: globals().get("point_%d" % n) for n in range(1, N_POINTS)}
    show = int(argv[argv.index("--show") + 1]) if "--show" in argv else None
    if show is not None:                                   # one point printed, nothing written: for reading a check
        rows, further = checks[show](points[show])
        for k, (text, verdict, shown_by, value, notes) in enumerate(rows, 1):
            print("ROW %d [%s] %s\n   shown by: %s\n   value: %s" % (k, verdict, text, shown_by, value))
            for note in notes:
                print("   note: %s" % note)
        for f in further:
            print("FURTHER: %s" % f)
        for place in SEEN:
            print("SEEN: %s | %s | %s" % place)
        return 0
    results, failed = {}, []
    for n, check in checks.items():
        try:
            if check is None:
                raise RuntimeError("no check is written for this point")
            results[n] = check(points[n])
        except Exception as error:      # a check that cannot run is reported, never passed over
            results[n] = ([("THE CHECK DID NOT RUN", CANNOT, "", "", ["%s: %s" % (type(error).__name__, error)])], [])
            failed.append("point %d" % n)
    try:
        places = places_seen()
    except Exception as error:
        places = [("THE LIST COULD NOT BE MADE", "", "%s: %s" % (type(error).__name__, error))]
        failed.append("point %d" % N_POINTS)

    out = ["# TO_CONFIRM_brief10a_pass5.md", "",
           "Paper PONE-D-26-42571, major revision. Brief 10A, fifth pass, Part 8, %s. Written by "
           "`analysis/redteam/revision/brief10a_pass5_to_confirm.py`; nothing here is typed by hand. The points are the "
           "%d of Part 8 of the brief, in its words, which are read from `%s` (cut from the brief by a logged command). "
           "The points of the earlier lists were confirmed in the earlier builds and are not confirmed again, as the brief "
           "says." % (time.strftime("%Y-%m-%d"), N_POINTS, rel(POINTS)), "",
           "> %s" % intro, "",
           "No analysis was run and no script that was read was run. Each value is read from a text, a table or a figure "
           "file of this build, from a tracked result file, or from a tracked script, read as text and as a syntax tree. "
           "Nothing in the texts, the tables or the figures was changed for a point.", "",
           "One verdict for each row: holds, does not hold, or cannot tell. A point with several rows holds only if every "
           "row holds; it does not hold if any row does not hold; otherwise it cannot be told. The notes under each table "
           "give the parts. \"Tracked at the tip\" is tracked in the last commit of `plosone-revision` when this file was "
           "written.", "",
           "| | rows | holds | does not hold | cannot tell | the point |", "|---|---|---|---|---|---|"]
    verdict_of, every = {}, []
    for n in sorted(results):
        verdicts = [r[1] for r in results[n][0]]
        verdict_of[n] = combine(verdicts)
        every += verdicts
        out.append("| point %d | %d | %d | %d | %d | **%s** |" % (n, len(verdicts), verdicts.count(HOLDS), verdicts.count(NOT),
                                                                  verdicts.count(CANNOT), verdict_of[n]))
    of_points = list(verdict_of.values())
    out.append("| the %d points with a verdict | | %d | %d | %d | |" % (len(of_points), of_points.count(HOLDS), of_points.count(NOT),
                                                                        of_points.count(CANNOT)))
    out.append("| all rows with a verdict | %d | %d | %d | %d | |" % (len(every), every.count(HOLDS), every.count(NOT),
                                                                      every.count(CANNOT)))
    out.append("| point %d: places seen while building, reported | %d | | | | |" % (N_POINTS, len(places)))
    not_holding = [(n, k, row) for n in sorted(results) for k, row in enumerate(results[n][0], 1) if row[1] != HOLDS]
    out.extend(["", "Rows that do not hold or cannot be told, each reported and not changed: %s. And the %d places of point %d."
                % ("; ".join("point %d, row %d (%s): %s" % (n, k, row[1], cell(row[0])) for n, k, row in not_holding) or "none",
                   len(places), N_POINTS)])

    for n in sorted(results):
        rows, further = results[n]
        out.extend(["", "## Point %d: %s" % (n, verdict_of[n]), "", "> %d. %s" % (n, points[n])])
        out.extend(["", "| n | the part | verdict | the file and field or line that shows it | value |", "|---|---|---|---|---|"])
        for k, (text, verdict, shown_by, value, notes) in enumerate(rows, 1):
            out.append("| %d | %s | **%s** | %s | %s |" % (k, cell(text), verdict, cell(shown_by), cell(value)))
        out.extend(["", "Notes."])
        for k, (text, verdict, shown_by, value, notes) in enumerate(rows, 1):
            for j, note in enumerate(notes):
                out.append("- %s%s" % ("Row %d. " % k if j == 0 else "Row %d, further. " % k, note[:1].upper() + note[1:]))
        out.extend("- %s" % f for f in further)

    out.extend(["", "## Point %d: places seen while building" % N_POINTS, "", "> %d. %s" % (N_POINTS, points[N_POINTS]), "",
                "| n | the place | where | what was seen |", "|---|---|---|---|"])
    for k, (place, where, what) in enumerate(places, 1):
        out.append("| %d | %s | %s | %s |" % (k, cell(place), cell(where), cell(what[:1].upper() + what[1:])))
    if not places:
        out.append("| | none | | |")
    out.extend(["", "Things seen in sentences that do come from an input file are under the points they belong to, each "
                    "reported and not changed: %s."
                % ("; ".join("point %d, row %d" % (n, k) for n, k, _ in not_holding) or "none")])

    stale = rows_of(HERE / "stale_checklist_brief10a_pass5.csv")
    fourth = rows_of(HERE / "stale_checklist_brief10a_pass4.csv")
    names = ("gone", "still present", "not in a file of this build")
    count = lambda rows: [sum(1 for r in rows if r["verdict"] == name) for name in names]      # noqa: E731
    of_brief = [int(x) for x in re.search(r"\((\d+), (\d+) and (\d+)\)", tail).groups()]
    key = lambda r: (r["census_line"], r["row"])                                               # noqa: E731
    then = {key(r): r for r in fourth}
    same_lines = [key(r) for r in stale] == [key(r) for r in fourth] and len(then) == len(fourth)
    moved = [(then[key(r)], r) for r in stale if key(r) in then and then[key(r)] != r]
    changed_verdict = [b for a, b in moved if a["verdict"] != b["verdict"]]
    out.extend(["", "## The checklist of stale values, run once more", "",
                "> %s" % tail, "",
                "`census_stale_values.csv` over the revised texts and the tables of the fifth build "
                "(`brief10a_pass5_stale_checklist.py`, which runs the script of the first pass unchanged; "
                "`stale_checklist_brief10a_pass5.csv`).", "",
                "| | gone | still present | not in a file of this build |", "|---|---|---|---|",
                "| the fourth build, as the brief gives it | %d | %d | %d |" % tuple(of_brief),
                "| the fourth build, counted in `stale_checklist_brief10a_pass4.csv` | %d | %d | %d |" % tuple(count(fourth)),
                "| this build | %d | %d | %d |" % tuple(count(stale)), "",
                "- No count differs: %s. The record has the same %d lines as that of the fourth build, paired by census line "
                "and row: %s. The verdict of every line is that of the fourth build: %s."
                % (count(stale) == count(fourth) == of_brief, len(stale), same_lines, not changed_verdict)])
    for name, a, b in zip(names, count(fourth), count(stale)):
        if a != b:
            lines = [r for r in stale if key(r) in then and (r["verdict"] == name) != (then[key(r)]["verdict"] == name)]
            out.append("- The count of \"%s\" was %d and is %d. The lines that account for it: %s."
                       % (name, a, b, "; ".join("%s (%s), %s then and %s now" % (r["census_line"], r["row"], then[key(r)]["verdict"], r["verdict"])
                                                for r in lines)))
    by_cells = {}
    for a, b in moved:
        by_cells.setdefault(tuple(k for k in b if a[k] != b[k]), []).append((a, b))
    for cells_that_differ, pairs in by_cells.items():
        out.append("- %d lines of the record differ from the fourth build in the cell %s and in nothing else, the verdict the same "
                   "in both builds: %s." % (len(pairs), listed("`%s`" % c for c in cells_that_differ),
                                            "; ".join("%s (%s): %s" % (b["census_line"], b["row"], ", ".join(
                                                "\"%s\" then, \"%s\" now" % (a[c][:120] or "(empty)", b[c][:120] or "(empty)")
                                                for c in cells_that_differ)) for a, b in pairs)))
    for row in stale:
        if row["verdict"] == "still present":
            out.append("- Still present, as in the fourth build: %s (%s), %s, %s: the printed %s; %s. %s"
                       % (row["census_line"], row["row"], row["file_of_this_build"], row["place"], row["printed"],
                          row["now"], row["note"][:1].upper() + row["note"][1:].rstrip(".") + "."))
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")

    print("points with a verdict: %d; holds %d; does not hold %d; cannot tell %d" % (len(of_points), of_points.count(HOLDS),
                                                                                    of_points.count(NOT), of_points.count(CANNOT)))
    print("rows with a verdict: %d; holds %d; does not hold %d; cannot tell %d; places reported under point %d: %d"
          % (len(every), every.count(HOLDS), every.count(NOT), every.count(CANNOT), N_POINTS, len(places)))
    for n in sorted(results):
        for k, (text, verdict, shown_by, value, notes) in enumerate(results[n][0], 1):
            print("%-13s point %2d row %2d  %s" % (verdict, n, k, value[:150]))
    print("stale checklist: %s; the fourth build %s; the brief %s" % (count(stale), count(fourth), of_brief))
    if failed:
        print("CHECKS THAT DID NOT RUN: %s" % "; ".join(failed))
        for n in sorted(results):
            for row in results[n][0]:
                if row[0] == "THE CHECK DID NOT RUN":
                    print("   point %d: %s" % (n, row[4]))
    print("wrote %s (%d lines)" % (rel(OUT), len(out)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
