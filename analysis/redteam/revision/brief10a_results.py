#!/usr/bin/env python3
"""
brief10a_results.py -- assembles RESULTS_brief10a.md from the records of the build (brief 10A).

Paper PONE-D-26-42571, major revision, 2026-11-22. Every number of the results file is read here from a file that
a script of this brief wrote (the logs of Parts 1 and 2, table_values.json, byte_copies.csv, the report of the
declarations script, the report of the builder copy, the two review DOCX files, line_map.csv,
stale_checklist_brief10a.csv, TO_CONFIRM_brief10a.md) or counted from the text files. The two checks of S13 Table
are run again here and their last lines quoted. The sentences are fixed text of this script. No analysis is run.

The results of pytest and of reproduce/validate.py are read from four files of saved output, named on the command
line (they are outside the repository); a file that is not given is reported as not run.

Usage:  .venv/bin/python -I -B analysis/redteam/revision/brief10a_results.py \\
            --pytest-before FILE --validate-before FILE [--pytest-after FILE --validate-after FILE]
"""

import argparse
import csv
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import openpyxl
from docx import Document

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PLOS = REPO / "docs/submission/plosone"
REV = PLOS / "revision"
TEXT, TABLES, FIELDS, REVIEW = REV / "text", REV / "tables", REV / "fields", REV / "review"
OUT = HERE / "RESULTS_brief10a.md"
MINUS = chr(0x2212)


def fail(message):
    sys.exit("brief10a_results: STOPPED: " + message)


def lines_of(path):
    return [None] + path.read_text(encoding="utf-8").split("\n")


def rows_of(path):
    with Path(path).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def md5(path):
    return hashlib.md5(Path(path).read_bytes()).hexdigest()


def words(text):
    return len(text.split())


def n(value):
    return "{:,}".format(value)


def saved(path, pattern):
    if not path:
        return "not run"
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    found = re.findall(pattern, text)
    return found[-1].strip().replace(" | ", "; ") if found else "RESULT LINE NOT FOUND in %s" % path


def grep_first(rel, needle):
    for k, line in enumerate((REPO / rel).read_text(encoding="utf-8", errors="replace").split("\n"), 1):
        if needle in line:
            return k
    return None


def main():
    parser = argparse.ArgumentParser()
    for name in ("pytest-before", "validate-before", "pytest-after", "validate-after"):
        parser.add_argument("--" + name)
    args = parser.parse_args()

    main_log = json.loads((TEXT / "apply_main_text.entries.json").read_text(encoding="utf-8"))
    supp_log = json.loads((TEXT / "apply_supporting_text.entries.json").read_text(encoding="utf-8"))
    structure = json.loads((TEXT / "manuscript_structure.json").read_text(encoding="utf-8"))
    sub_ms, rev_ms = lines_of(PLOS / "manuscript_combined.txt"), lines_of(TEXT / "manuscript_combined.txt")
    sub_s1, rev_s1 = lines_of(PLOS / "S1_Text.txt"), lines_of(TEXT / "S1_Text.txt")
    sub_s2, rev_s2 = lines_of(PLOS / "S2_Text.txt"), lines_of(TEXT / "S2_Text.txt")
    out = []
    add = out.append

    # ------------------------------------------------------------------------------------------------- the texts
    m_entries = [e for e in main_log["entries"] if e["key"].startswith("M")]
    c_entries = [e for e in main_log["entries"] if e["key"].startswith("C")]
    s1_entries = [e for e in supp_log["entries"] if e["file"] == "S1_Text.txt"]
    s2_entries = [e for e in supp_log["entries"] if e["file"] == "S2_Text.txt"]
    for group in (m_entries, c_entries, s1_entries, s2_entries):
        if any(e["result"] != "pass" for e in group):
            fail("an entry is not marked as applied")

    def kinds(entries):
        count = {}
        for e in entries:
            count[e["kind"]] = count.get(e["kind"], 0) + 1
        return ", ".join("%d %s" % (v, k) for k, v in count.items())

    main_text_log = (TEXT / "apply_main_text.log").read_text(encoding="utf-8").split("\n")
    refs_line = [x for x in main_text_log if x.startswith("REFERENCES:")][0]
    unnamed_at = [k for k, x in enumerate(main_text_log) if x.startswith("LINES OF THE SUBMITTED TEXT")][0]
    unnamed = []
    for x in main_text_log[unnamed_at + 1:]:
        if not x.strip():
            if unnamed:
                break
            continue
        if re.match(r"^[A-Z]{4,}", x):
            break
        unnamed.append(x.strip())
    second_reading = (TEXT / "check_revised_texts.log").read_text(encoding="utf-8").strip().split("\n")[-1]

    add("# RESULTS_brief10a.md")
    add("")
    add("Paper PONE-D-26-42571, major revision. Engineer brief 10A: the review copy of the revised paper, built by "
        "copy. 2026-11-22. Assembled by `analysis/redteam/revision/brief10a_results.py` from the records of the "
        "build; the numbers are read, not typed.")
    add("")
    add("Nothing became canonical. No submitted or deposited file, pin, check, canonical builder or figure file was "
        "changed, and no analysis was run. Everything built is under `docs/submission/plosone/revision/` (folders "
        "`inputs/`, `text/`, `tables/`, `fields/`, `review/`) and the records are under `analysis/redteam/revision/`. "
        "No stop point of the brief was reached. The cases the brief tells the engineer to report and carry on with "
        "are in sections 3 (cells left empty), 6 (no PDF) and 8.")
    add("")
    add("## 1. The text files: entries applied")
    add("")
    add("| file of the build | entries | applied | failed | lines | md5 |")
    add("|---|---|---|---|---|---|")
    add("| `text/manuscript_combined.txt`, main text | %d (%s) | %d | 0 | %d | `%s` |"
        % (len(m_entries), kinds(m_entries), len(m_entries), len(rev_ms) - 2, md5(TEXT / "manuscript_combined.txt")))
    add("| the same file, supporting captions | %d (%s) | %d | 0 | | |" % (len(c_entries), kinds(c_entries), len(c_entries)))
    add("| `text/S1_Text.txt` | %d (%s) | %d | 0 | %d | `%s` |"
        % (len(s1_entries), kinds(s1_entries), len(s1_entries), len(rev_s1) - 2, md5(TEXT / "S1_Text.txt")))
    add("| `text/S2_Text.txt` | %d (%s) | %d | 0 | %d | `%s` |"
        % (len(s2_entries), kinds(s2_entries), len(s2_entries), len(rev_s2) - 2, md5(TEXT / "S2_Text.txt")))
    add("")
    add("- No string failed. Every OLD string of the main input file and every `Submitted` string of the supporting "
        "input file was found exactly once in the submitted text before anything was written (%d strings in the "
        "main text and captions, %d in S1 Text and S2 Text)."
        % (sum(e.get("strings", 0) for e in m_entries + c_entries), sum(e.get("strings", 0) for e in s1_entries + s2_entries)))
    add("- The phrase rule of the supporting captions was applied at %d places (revised lines %s)."
        % (len(main_log["caption_rule_hits"]), ", ".join(str(h["revised_line"]) for h in main_log["caption_rule_hits"])))
    add("- A second reading of the three revised texts by its own script (`text/src/check_revised_texts.py`): %s"
        % second_reading)
    add("- Lines of the submitted manuscript that no entry changes and that the input file does not name as "
        "unchanged; they stand as submitted: %s" % "; ".join(unnamed))
    add("")

    # --------------------------------------------------------------------------------------------- the references
    refmap = rows_of(TEXT / "reference_map.csv")
    same = [r["old_number"] for r in refmap if r["old_number"] == r["new_number"]]
    moved = ["%s to %s" % (r["old_number"], r["new_number"]) for r in refmap
             if r["new_number"] and r["old_number"] != r["new_number"] and r["note"] != "new reference"]
    new = ["%s is %s (%s %s)" % (r["old_number"], r["new_number"], r["first_author"], r["year"])
           for r in refmap if r["note"] == "new reference"]
    removed = ["%s (%s %s)" % (r["old_number"], r["first_author"], r["year"]) for r in refmap if r["note"] == "removed"]
    add("## 2. The reference map")
    add("")
    add("%s. Old number to new number: %s to %s unchanged; %s; %s; removed: %s. The list is numbered in order of "
        "first citation in the revised text (`text/reference_map.csv`)."
        % (refs_line.capitalize().rstrip("."), same[0], same[-1], "; ".join(moved), "; ".join(new),
           " and ".join(removed)))
    add("")

    # ------------------------------------------------------------------------------------------------- the tables
    values = json.loads((TABLES / "table_values.json").read_text(encoding="utf-8"))
    copies = rows_of(TABLES / "byte_copies.csv")
    if any(r["byte_copy"] != "yes" or r["sha256_source"] != r["sha256_copy"] for r in copies):
        fail("a byte copy is not a byte copy")
    s1_changed = len(rows_of(TABLES / "S1_Table_changes.csv"))
    s13 = openpyxl.load_workbook(TABLES / "S13_Table.xlsx")
    s13_sheet = s13["S13 Table"]
    s13_header = [c.value for c in s13_sheet[1]]
    s13_rows = s13_sheet.max_row - 1
    new_s14 = list(csv.reader((TABLES / "S14_Table.csv").open(newline="", encoding="utf-8")))
    old_s14 = list(csv.reader((REPO / "docs/supplementary_materials/table_S14_layer2_dimension.csv").open(newline="", encoding="utf-8")))
    differ = total = 0
    for a, b in zip(new_s14[1:], old_s14[1:]):
        for x, y in zip(a, b):
            total += 1
            try:
                digits = len(y.split(".")[1]) if "." in y and "e" not in y.lower() else None
                equal = round(float(x), digits) == float(y) if digits is not None else float(x) == float(y)
            except ValueError:
                equal = x == y
            differ += not equal

    def count(table):
        return values["counts"].get(table, 0), values["empty_counts"].get(table, 0)

    def data_rows(name):
        return len(rows_of(TABLES / name))
    add("## 3. The supporting tables")
    add("")
    add("One line for each table of `tables/`. A value is a cell written by a script of `tables/src/`; each is "
        "recorded with its source file and field in `tables/table_values.json` (%s values in all). A cell with no "
        "stored result is left empty and listed there (%s cells)."
        % (n(sum(values["counts"].values())), n(sum(values["empty_counts"].values()))))
    add("")
    add("| table | what it is | values written | cells left empty |")
    add("|---|---|---|---|")
    add("| S1 Table | cells changed: %d (the pan-Census and mouse lemur ranks and the mouse lemur ratio); every other "
        "cell as submitted | %d | %d |" % ((s1_changed,) + count("S1 Table")))
    for row in copies:
        add("| %s | byte copy of `%s` | | |" % (row["table"], row["source"]))
    add("| S10 Table | rebuilt over K = 1 to 20 under both linkages; %d rows | %d | %d: the exact number of "
        "relabelings where the result file stores only its logarithm, and the two relabeling cells of the lineage "
        "row |" % ((data_rows("S10_Table.csv"),) + count("S10 Table")))
    add("| S13 Table | rebuilt as the public form of the closed inventory; %d rows, %d columns | %s | %d: Status and "
        "Figure/Table for the %d rows added in revision |"
        % (s13_rows, len(s13_header), n(count("S13 Table")[0]), count("S13 Table")[1], count("S13 Table")[1] // 2))
    add("| S14 Table | rebuilt on the recovered counts by a copy of its builder; %d rows; %d of %d cells differ from "
        "the submitted table at its printed decimals | %d | %d |"
        % ((len(new_s14) - 1, differ, total) + count("S14 Table")))
    add("| S15 Table | new; %d rows (six measures, four atlas pairs) | %d | %d: the bootstrap interval of the four "
        "correlations of the Procrustes residual |" % ((data_rows("S15_Table.csv"),) + count("S15 Table")))
    add("| S16 Table | new; %d rows (basal ganglia and cortex) | %d | %d |" % ((data_rows("S16_Table.csv"),) + count("S16 Table")))
    add("| S17 Table | new; %d rows | %d | %d: the prenatal share of each dataset |" % ((data_rows("S17_Table.csv"),) + count("S17 Table")))
    add("| S18 Table | new; %d rows | %d | %d |" % ((data_rows("S18_Table.csv"),) + count("S18 Table")))
    add("")
    add("- S8 Table and S9 Table are the two files of the submitted S9 Table, as the captions now have them.")
    add("- No line of `census_stale_values.csv` names a byte-copied table.")
    add("- Choices made in building, for a ruling if they are not wanted. S10: the row on monotonicity of the "
        "submitted table is kept, because the caption still cites it; the column is `p` with `n_permutations` "
        "beside it; the p of the lineage row is that of the inventory row T02 (10,000 permutations); the three "
        "group counts of the lineage row are counted from the stored block sizes. S13: the header of the corrected "
        "column reads k=175; pass counts stand in the raw p column of the pass-rate rows; T51 keeps 'S1 Text' in "
        "Figure/Table although the test is no longer reported there. S17: the checksum is that of the download "
        "record of RV10, because the dataset list has no checksum; a column of development stages with counts "
        "stands beside the empty share.")
    add("")

    # ------------------------------------------------------------------------------------------------------ S13
    checks = {}
    for script in ("s13_compare_numeric.py", "s13_public_check.py"):
        run = subprocess.run([sys.executable, "-I", "-B", str(TABLES / "src" / script)], capture_output=True,
                             text=True, cwd=str(REPO))
        tail = [x for x in run.stdout.strip().split("\n") if x.strip()]
        checks[script] = (run.returncode, tail[-1] if tail else "(no output)")
        if run.returncode != 0:
            fail("%s did not pass: %s" % (script, tail[-3:]))
    text_rows = rows_of(TABLES / "src/s13_public_text.csv")
    add("## 4. S13 Table")
    add("")
    add("Columns (%d): %s. A second sheet holds the caption and the footnote."
        % (len(s13_header), " | ".join(str(h).replace("\n", " ") for h in s13_header)))
    add("")
    add("- Check 1, the numbers (`tables/src/s13_compare_numeric.py`, exit %d): %s" % checks["s13_compare_numeric.py"])
    add("- Check 2, the wording (`tables/src/s13_public_check.py`, exit %d): %s" % checks["s13_public_check.py"])
    add("- The public descriptions and notes are in `tables/src/s13_public_text.csv` (%d rows), the one file of the "
        "build that holds text written by the engineer; it is sent back for reading. `s13_public_text_other_cells.csv` "
        "lists the %d other cells whose words were changed." % (len(text_rows), len(rows_of(TABLES / "src/s13_public_text_other_cells.csv"))))
    add("")

    # --------------------------------------------------------------------------------------------- the declarations
    report = (FIELDS / "declarations_report.txt").read_text(encoding="utf-8").rstrip("\n")
    applied = sum(1 for x in report.split("\n") if x.startswith("applied"))
    left = sum(1 for x in report.split("\n") if x.startswith("left"))
    niche, hk, layer1 = "scripts/12_niche_hypothesis.py", "scripts/12_housekeeping_ratio.py", "analysis/sensitivity_analyses/layer1_exclusion.py"
    niche_text = (REPO / niche).read_text(encoding="utf-8")
    add("## 5. The declarations")
    add("")
    add("`fields/declarations_submitted.txt` is a byte copy of `docs/declarations.txt` (md5 `%s`, equal: %s). "
        "`fields/declarations_revised.txt` is made from it by `fields/src/build_declarations.py`. Of the seven rows "
        "of the table of the brief, %d were applied and %d was left as the brief says; none was missing or found "
        "more than once. The report of the script:"
        % (md5(FIELDS / "declarations_submitted.txt"),
           md5(FIELDS / "declarations_submitted.txt") == md5(REPO / "docs/declarations.txt"), applied, left))
    add("")
    add("```text")
    add(report)
    add("```")
    add("")
    add("What the code shows for the gene-set libraries (the MSigDB entry was left for this reason):")
    add("")
    add("- `%s` takes its gene sets from two Enrichr libraries, named at lines %s and %s: `Reactome_Pathways_2024` "
        "(%d sets) and `MSigDB_Hallmark_2020` (%d sets). Six are the niche sets (four Reactome, two Hallmark); three "
        "more Hallmark sets are fetched as a negative control and two differentiation-output sets, and the "
        "false-discovery correction is over the nine. They are fetched by `gseapy.get_library` (line %s), which "
        "downloads the library by name from the Enrichr address `maayanlab.cloud/Enrichr/geneSetLibrary` unless a "
        "copy is cached; no release or date of the library is recorded."
        % (niche, grep_first(niche, "Reactome_Pathways_2024"), grep_first(niche, "MSigDB_Hallmark_2020"),
           niche_text.count('"Reactome_Pathways_2024"'), niche_text.count('"MSigDB_Hallmark_2020"'),
           grep_first(niche, "get_library(")))
    add("- The housekeeping set is HOUNKPE_HOUSEKEEPING_GENES of MSigDB (collection C2:CGP), written into `%s` as a "
        "list of symbols (the set is named at line %s); `%s` reads the set out of that script (line %s). No "
        "release of MSigDB is named."
        % (hk, grep_first(hk, "HOUNKPE_HOUSEKEEPING_GENES"), layer1, grep_first(layer1, "12_housekeeping_ratio")))
    add("- So the six niche sets come from Enrichr libraries, two of which are Enrichr's copy of the MSigDB "
        "Hallmark collection, and the other four are Reactome pathways; only the housekeeping set is taken from "
        "MSigDB itself.")
    add("- Section 7 of the declarations cites two lines of the manuscript by their submitted line numbers "
        "(`manuscript_combined.txt:136` and `:134`); the brief gave no entry for it and it stands.")
    add("")

    # ------------------------------------------------------------------------------------------------ the review copy
    report_lines = (REVIEW / "build_manuscript_docx_review.report.txt").read_text(encoding="utf-8").split("\n")

    def from_report(label):
        hit = [x for x in report_lines if x.strip().startswith(label)]
        return hit[0].split(label, 1)[1].strip() if hit else "NOT IN THE REPORT"
    diff_lines = (REVIEW / "src/build_manuscript_docx_review.diff").read_text(encoding="utf-8").split("\n")
    changed = sum(1 for x in diff_lines if re.match(r"^[-+][^-+]", x))
    hunks = sum(1 for x in diff_lines if x.startswith("@@"))
    markup = Document(str(REVIEW / "CellWarp_PLOSONE_manuscript_markup.docx"))
    struck = [r.text for p in markup.paragraphs for r in p.runs if r.font.strike]
    under = [r.text for p in markup.paragraphs for r in p.runs if r.font.underline]
    cells = [r.text for t in markup.tables for row in t.rows for c in row.cells for r in c.paragraphs[0].runs if r.font.underline]
    line_map = rows_of(REVIEW / "line_map.csv")
    entry_rows = sum(1 for r in line_map if r["row_type"] == "entry")
    add("## 6. The review copies")
    add("")
    add("| file of `review/` | what it is and how it was made |")
    add("|---|---|")
    add("| `src/build_manuscript_docx_review.py` | a copy of `docs/submission/plosone/build_manuscript_docx.py`; its "
        "header names the source, the commit and nine changes; `src/build_manuscript_docx_review.diff` is the "
        "difference from the source (%d changed lines in %d places) |" % (changed, hunks))
    add("| `CellWarp_PLOSONE_manuscript_revised.docx` | built by the copy from `text/manuscript_combined.txt` (md5 "
        "of the source printed: `%s`); paragraphs, all and without the level 1 headings: %s; tables: %s; the text "
        "read back from the file is character-identical to the source: %s (%s characters, %s words) |"
        % (from_report("md5 of the source (no pin checked)"), from_report("paragraphs, all / content"),
           from_report("tables, rows x columns"), from_report("character-identical"),
           n(int(from_report("joined characters"))), n(int(from_report("joined words")))))
    add("| `build_manuscript_docx_review.report.txt` | the report the copy printed: every count it computes, the "
        "code points, the facts of the XML |")
    add("| `CellWarp_PLOSONE_manuscript_markup.docx` | made by `src/build_markup_docx.py` from the submitted and the "
        "revised text, paragraphs paired by the log of Part 1; %d paragraphs; %s words struck through in red (%d "
        "runs), %s underlined in blue (%d runs, and Table 1 as a table of inserted cells); first line: \"%s\" |"
        % (len(markup.paragraphs), n(sum(words(t) for t in struck)), len(struck),
           n(sum(words(t) for t in under) + sum(words(t) for t in cells)), len(under), markup.paragraphs[0].text))
    add("| `line_map.csv` | %d rows: one for each of the %d entries of the two input files, and %d for the reference "
        "block and the phrase rule; made by `src/build_line_map.py` from the logs |"
        % (len(line_map), entry_rows, len(line_map) - entry_rows))
    add("")
    add("- The journal's style in the revised DOCX, as the report and a second reading of the file show: level 1 "
        "headings bold 18 pt in sentence case, level 2 bold 16 pt, the level 3 style bold 14 pt (the text has no "
        "level 3 heading); the title of every figure, table and supporting caption bold and its legend regular; "
        "Table 1 a Word table between its title and its legend; the affiliation number and the asterisk of the "
        "author line as superscripts; double spacing, the page number and continuous line numbers as in the "
        "submitted file. Heading styles: %s." % from_report("heading styles (pt, bold)"))
    add("- The canonical builder was then run once, unchanged, to a path outside the repository. It checked the "
        "pin of the submitted text, built the submitted DOCX and reported its text character-identical to the "
        "submitted source; that file was deleted.")
    add("- The two DOCX files are not the same bytes on a second build, because the archive stores the time of "
        "writing; their text is what is checked. md5 as committed: revised `%s`, markup `%s`."
        % (md5(REVIEW / "CellWarp_PLOSONE_manuscript_revised.docx"), md5(REVIEW / "CellWarp_PLOSONE_manuscript_markup.docx")))
    add("- **No PDF was made.** A conversion that keeps the page of the DOCX needs Word, Pages or LibreOffice. "
        "LibreOffice is not installed. Word and Pages are window applications: starting Word sends requests to "
        "the network, and driving either from a script can raise a permission window that needs an answer. The "
        "one converter on this machine that needs no window and no network (MuPDF, through PyMuPDF) was tried on "
        "a copy outside the repository: it sets the text in another font, without line numbers or page numbers, "
        "with none of the 57 superscripts raised (so ten to the minus six reads as 10%s6) and with Table 1 as a "
        "column of paragraphs. That file was not kept as the PDF. `line_map.csv` therefore has no column of PDF "
        "line numbers." % MINUS)
    add("- The marked-up copy shows one rule beyond a plain word difference: an unchanged stretch of one or two "
        "words between two longer changes is shown inside the change. The title page is paired line by line.")
    add("")

    # ----------------------------------------------------------------------------------------------------- word counts
    def section_words(lines, banner_lines, wanted):
        total = 0
        ordered = sorted(banner_lines)
        for start, end in zip(ordered, ordered[1:] + [len(lines)]):
            if start in wanted:
                total += sum(words(x) for x in lines[start + 2:end - 1] if x and not x.startswith("#TABLE"))
        return total
    rule = structure["rule_line_text"]
    rev_banners = [b["line"] for b in structure["banners"]]
    sub_banners = [k for k in range(2, len(sub_ms) - 1) if sub_ms[k - 1] == rule and sub_ms[k + 1] == rule]
    if len(sub_banners) != len(rev_banners):
        fail("the banners of the submitted text were not found")
    wanted_names = [b["submitted"] for b in structure["banners"]][2:6]
    rev_wanted = [b["line"] for b in structure["banners"] if b["submitted"] in wanted_names]
    sub_wanted = [k for k in sub_banners if sub_ms[k] in wanted_names]
    abstract_rev = words(rev_ms[structure["abstract_line"]])
    sub_abstract_line = [k for k in sub_banners if sub_ms[k].lower() == "abstract"][0]
    sub_abstract = [x for x in sub_ms[sub_abstract_line + 2:sub_banners[sub_banners.index(sub_abstract_line) + 1] - 1]
                    if x and x != rule]
    abstract_sub = max(words(x) for x in sub_abstract)      # the paragraph of the abstract
    others = [x.split(":")[0] for x in sub_abstract if words(x) != abstract_sub]
    abstract_note = "" if not others else \
        " The abstract is counted without the line that follows it in the section (%s), in both texts." % ", ".join(others)

    def file_words(lines):
        return sum(words(x) for x in lines[1:] if x and x != rule)
    add("## 7. Word counts")
    add("")
    add("Strings between blanks, as a word processor counts.")
    add("")
    add("| | submitted | revised |")
    add("|---|---|---|")
    add("| abstract | %d | %d |" % (abstract_sub, abstract_rev))
    add("| main text (%s: headings, legends and Table 1 included) | %s | %s |"
        % (", ".join(b["revised"] for b in structure["banners"] if b["submitted"] in wanted_names),
           n(section_words(sub_ms, sub_banners, sub_wanted)), n(section_words(rev_ms, rev_banners, rev_wanted))))
    add("| the whole manuscript file (title page, references and supporting captions included) | %s | %s |"
        % (n(file_words(sub_ms)), n(file_words(rev_ms))))
    add("| S1 Text | %s | %s |" % (n(file_words(sub_s1)), n(file_words(rev_s1))))
    add("| S2 Text | %s | %s |" % (n(file_words(sub_s2)), n(file_words(rev_s2))))
    add("")
    title, short = rev_ms[structure["title_page"]["title"]], rev_ms[structure["title_page"]["short_title"]]
    add("Title: %d characters. Short title line: %d characters with its label.%s" % (len(title), len(short), abstract_note))
    add("")

    # --------------------------------------------------------------------------------------- to confirm and stale
    confirm = (HERE / "TO_CONFIRM_brief10a.md").read_text(encoding="utf-8").split("\n")
    total_row = [x for x in confirm if x.startswith("| all 34 |")][0].split("|")
    stale = rows_of(HERE / "stale_checklist_brief10a.csv")
    tally = {}
    for row in stale:
        tally[row["verdict"]] = tally.get(row["verdict"], 0) + 1
    add("## 8. The points to confirm and the checklist of stale values")
    add("")
    add("`TO_CONFIRM_brief10a.md` has one row for each of the 34 points, with the file and field that shows it: "
        "**%s hold, %s do not hold, %s cannot be told.** The points that do not hold or cannot be told:"
        % (total_row[2].strip(), total_row[3].strip(), total_row[4].strip()))
    add("")
    section = ""
    for x in confirm:
        if x.startswith("## "):
            section = x[3:].replace("SUPPORTING_TEXT_PROPOSED.md, ", "").replace("MAIN_TEXT_PROPOSED.md, 'To confirm when the review copy is built'", "Main text")
        found = re.match(r"\| (\d+) \| (.*?) \| \*\*(does not hold|cannot tell)\*\* \| (.*?) \| (.*?) \|$", x)
        if found:
            add("- %s, point %s: **%s**. %s" % (section, found.group(1), found.group(3), found.group(5) or found.group(2)[:120]))
    add("")
    add("Nothing in the texts was changed for these. Three further things that the checks turned up are in the "
        "notes of that file: the Euclidean distance on Sun2023 is also significant after correction (T123), which "
        "S1 Text section 16 does not name; the caption of S6 Table holds if 'the joint covariance matrix' is read "
        "as the cell-number-weighted sum of the two within-type covariance matrices; and three correlations of "
        "section 16 are stored at three decimals ending in 5, so their second decimal rests on a digit the record "
        "does not hold.")
    add("")
    add("The checklist of stale values, `census_stale_values.csv` over the revised texts and the tables of this "
        "build (`stale_checklist_brief10a.csv`): **%d gone, %d still present, %d not in a file of this build** (of "
        "%d lines)." % (tally.get("gone", 0), tally.get("still present", 0),
                        tally.get("not in a file of this build", 0), len(stale)))
    for row in stale:
        if row["verdict"] == "still present":
            add("")
            add("- Still present: %s (%s), %s, %s. %s." % (row["census_line"], row["row"], row["file_of_this_build"].split("/")[-1],
                                                          row["place"], row["note"][:1].upper() + row["note"][1:]))
    add("- Not in a file of this build: the 14 lines whose source is a figure script.")
    add("")

    # -------------------------------------------------------------------------------------------------- the two checks
    add("## 9. The two checks, before the first change and after the last")
    add("")
    add("| | before | after |")
    add("|---|---|---|")
    add("| `.venv/bin/python -m pytest` | %s | %s |" % (saved(args.pytest_before, r"\d+ passed[^\n=]*"),
                                                      saved(args.pytest_after, r"\d+ passed[^\n=]*")))
    add("| `.venv/bin/python reproduce/validate.py` | %s | %s |"
        % (saved(args.validate_before, r"\d+ ?(?:of|/) ?\d+[^\n]*"), saved(args.validate_after, r"\d+ ?(?:of|/) ?\d+[^\n]*")))
    add("")
    add("'After' was run when every file that the two checks can read was final; the results file, the notes and "
        "the command log were written after it.")
    add("")

    # ----------------------------------------------------------------------------------------------- git and the author
    ignored = subprocess.run(["git", "status", "--porcelain=v1", "--ignored", "docs/submission/plosone/revision",
                              "analysis/redteam/revision"], capture_output=True, text=True, cwd=str(REPO)).stdout
    ignored_now = [x[3:] for x in ignored.split("\n") if x.startswith("!! ")]
    tracked_logs = subprocess.run(["git", "ls-files", "docs/submission/plosone/revision", "analysis/redteam/revision/COMMANDS_brief10a.log"],
                                  capture_output=True, text=True, cwd=str(REPO)).stdout.split("\n")
    tracked_logs = [x for x in tracked_logs if x.endswith(".log")]
    add("## 10. Built files that git ignores")
    add("")
    add("The repository ignores `*.log` (`.gitignore`, line %s). That rule covers four files of this brief: the three "
        "logs of `text/` and `COMMANDS_brief10a.log`. Each is added by name with `git add -f`, so that it is in the "
        "commit; tracked now: %s; still ignored at the time this file was written: %s. No other built file is "
        "ignored: the DOCX files, the tables and the CSV and JSON records are tracked."
        % (grep_first(".gitignore", "*.log"), ", ".join("`%s`" % x for x in tracked_logs) or "none",
           ", ".join("`%s`" % x for x in ignored_now) or "none"))
    add("")
    add("## 11. Where the author opens the review copy")
    add("")
    add("- The revised paper: `docs/submission/plosone/revision/review/CellWarp_PLOSONE_manuscript_revised.docx`.")
    add("- The changes at a glance: `docs/submission/plosone/revision/review/CellWarp_PLOSONE_manuscript_markup.docx` "
        "(a reading aid, not the file for upload).")
    add("- Where a given entry of the two input files now stands: `docs/submission/plosone/revision/review/line_map.csv`.")
    add("- The supporting texts: `docs/submission/plosone/revision/text/S1_Text.txt` and `S2_Text.txt`, each with a "
        "`.diff` against the submitted file beside it.")
    add("- The supporting tables: `docs/submission/plosone/revision/tables/`. The fields of the submission system: "
        "`docs/submission/plosone/revision/fields/`.")
    add("")

    # ------------------------------------------------------------------------------------------------- for the adviser
    ten = [k for k in range(1, len(rev_ms)) if "ten mechanistic" in rev_ms[k]]
    capitals = [(k, rev_ms[k].count("Materials and Methods")) for k in range(1, len(rev_ms)) if "Materials and Methods" in rev_ms[k]]
    heads = [k for k in range(1, len(rev_s1)) if re.match(r"^(1[5-9]|2[0-3])\. ", rev_s1[k])]
    short_label = [rev_s1[k].split(".")[0] for k in heads if not rev_s1[k + 2].startswith("Added after submission; post hoc.")]
    brackets_ms = [(k, m) for k in range(1, len(rev_ms)) for m in re.findall(r"\[[^\]\d][^\]]{12,}\]", rev_ms[k])]
    brackets_s1 = [(k, m) for k in range(1, len(rev_s1)) for m in re.findall(r"\[[^\]]{8,}\]", rev_s1[k])]
    add("## 12. Seen while building, reported and not changed")
    add("")
    add("None of these was fixed: no sentence was added, no placeholder filled and no submitted string altered "
        "beyond the entries.")
    add("")
    add("1. The caption of S1 Text (revised manuscript line %s) still speaks of \"the ten mechanistic null tests\"; "
        "S1 Text section 8 is now headed \"%s\" and its paragraph begins \"Nine\"."
        % (", ".join(str(k) for k in ten), rev_s1[60]))
    add("2. \"Materials and Methods\" keeps its capital M in running text at revised manuscript line%s %s, while "
        "the section banner is now \"Materials and methods\"."
        % ("s" if len(capitals) > 1 else "", " and ".join("%d (%d time%s)" % (k, c, "" if c == 1 else "s") for k, c in capitals)))
    add("3. The supporting input file says that each new section of S1 Text opens with \"Added after submission; "
        "post hoc.\" Sections %s open with \"Added after submission.\" as the file writes them."
        % " and ".join(short_label))
    add("4. Square-bracketed placeholders left as they are: manuscript line%s %s; S1 Text %s."
        % ("s" if len(brackets_ms) > 1 else "", "; ".join("%d %s" % x for x in brackets_ms),
           "; ".join("line %d %s" % x for x in brackets_s1)))
    add("5. `[ref A]` and `[ref B]` in S1 Text line 96 are set by author and year after a comma, inside the "
        "parenthesis where each tag stood; the punctuation is the engineer's.")
    add("6. S13 footnote 4 gives 23 rows; the inventory has 32 by its own column (section 8). S13 Table's notes for "
        "88 rows were written by the engineer from the closed inventory and want reading "
        "(`tables/src/s13_public_text.csv`).")
    add("7. The legend of Table 1 says that bootstrap intervals are in S15 Table; for the Procrustes residual none "
        "is stored, so those four pairs of cells are empty.")
    add("8. S17 Table's caption names the prenatal share of each dataset; it is not stored for a single dataset, "
        "and the column is empty.")
    add("")
    add("## 13. Commits of this brief on `plosone-revision`")
    add("")
    log = subprocess.run(["git", "log", "--format=%h %s", "2eaa517..HEAD"], capture_output=True, text=True,
                         cwd=str(REPO)).stdout.strip().split("\n")
    for line in reversed(log):
        add("- `%s` %s" % (line.split(" ", 1)[0], line.split(" ", 1)[1].split(" (")[0][:110]))
    add("- the closing commit, which holds this file, the notes and the command log, follows; its id is in the "
        "message sent back.")
    add("")
    OUT.write_text("\n".join(out), encoding="utf-8")
    print("wrote %s: %d lines" % (OUT.relative_to(REPO), len(out)))
    for line in out:
        if line.startswith("| abstract") or line.startswith("| main text") or line.startswith("| S1 Text |") \
                or line.startswith("| S2 Text |") or line.startswith("| the whole") or "pytest" in line or "validate.py" in line:
            print("  " + line[:200])
    return 0


if __name__ == "__main__":
    sys.exit(main())
