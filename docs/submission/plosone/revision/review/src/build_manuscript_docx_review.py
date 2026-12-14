#!/usr/bin/env python3
"""
Build the REVIEW COPY of the revised PLOS ONE manuscript as a DOCX (engineer brief 10A, Part 5).

COPY. Source: docs/submission/plosone/build_manuscript_docx.py, copied at commit c355b35 of the branch
plosone-revision (blob c376cec; the same file as at 2eaa517, the tip before brief 10A). The source file,
the submitted text it builds and the md5 pin of that text were not changed by brief 10A. Since the promotion
(brief 10B) the file at that path runs this builder with --output; that DOCX is the file for upload.

Every change made in this copy:

  1. Source and output. The source is docs/submission/plosone/revision/text/manuscript_combined.txt, the
     revised text. The output is docs/submission/plosone/revision/review/
     CellWarp_PLOSONE_manuscript_revised.docx.
  2. The md5 pin (reproduce/MANUSCRIPT_MD5) is not checked: the revised text has no pin. The md5 of the
     source is printed. One check takes the pin's place: the text must be the one that
     docs/submission/plosone/revision/text/manuscript_structure.json describes (that file carries the md5
     of the text it was written with).
  3. The line-number lists of the source (title lines, Results and Methods sub-headings, the one body line
     without a final period) and the nine banner names are not typed here. They are read from the
     structure file. The ten Methods sub-headings of the submitted text stay stated in full, as in the
     source; a sub-heading that the revision adds is named by its line in the structure file.
  4. Hard-coded expected counts are replaced by computed counts that are printed: content lines and their
     split by handler, captions, references, joined characters and words, each superscript code point,
     each literal code point, the ASCII T count and the species names. What was compared with a typed
     number is now compared with a count taken from the source text, or only reported.
  5. The em-dash guard stays: the build fails if the text holds an em dash (U+2014).
  6. Two superscript code points are added to the substitution map, because the revised text uses them:
     U+2078 (8) and U+2079 (9).
  7. Table 1. The block of the text file between the lines "#TABLE-BEGIN" and "#TABLE-END" becomes a
     cell-based Word table, with its title in a paragraph above (bold) and its legend in a paragraph
     below (regular). The header row is bold. A TAB is accepted in the rows of a declared table and
     nowhere else. The written table is read back and compared cell by cell with the source.
  8. The journal's style, as its two samples give it (PLOSOne_formatting_sample_main_body.pdf and
     PLOSOne_formatting_sample_title_authors_affiliations.pdf):
       - level 1 headings bold, 18 pt (the banners are already in sentence case in the text file);
         level 2 headings bold, 16 pt; level 3 headings bold, 14 pt (the style is set; the revised text
         has no level 3 heading, and the report prints the count);
       - the title of every figure, table and supporting caption in bold (the label and the title
         sentence), the legend in regular type; in the source only the label was bold;
       - the title page of the revised text: the affiliation number on the author line and on the
         affiliation line, and the asterisk on the author line, as superscripts. The number is the
         superscript-one character of the text file, which the substitution map already turns into a
         superscript run; the asterisk is named, with its position, in the structure file.
     Double spacing, the page number in the footer and continuous line numbers are as in the source.
     Table cells are double spaced as well.
  9. Words added to NOT_A_GENUS for the revised text: sentence-initial words and names that form a
     binomial-shaped pair. Each pair was read; none is a species name. The guard itself is unchanged.
     Second pass of brief 10A: one more word, "Reactome" (the pair "Reactome pathways", which the
     second issue of the main input file brings into Methods).
     Fourth pass of brief 10A: one more word, "Additional" (the pair "Additional columns", a sentence
     that begins with these words in the legend of S6 Table as the fourth issue of the supporting
     input file gives it; the pair was read and is not a species name).
 10. Second pass of brief 10A: the column widths of Table 1. In the first build each of the six columns
     was 1 in wide and the table was left to the automatic fit, so that the header "Gene-standardized
     correlation" broke inside a word. The widths are now fixed (TABLE_COLUMN_WIDTHS: 0.85, 0.90, 0.70,
     1.10, 1.30 and 1.15 in, together the 6.00 in of the text block) and the table layout is fixed. They
     are chosen so that the widest piece of a cell that cannot break (a word, or the part of a word up to
     a hyphen) takes about four fifths of the room inside its cell in Times New Roman 12 pt; the script
     review/src/check_table_widths.py measures that on the written file. The widths are read back from
     the written file and printed.

Unchanged from the source: the page setup, the fonts, the superscript substitution, the italic species
names, the removal of the package thumbnail, the PAGE field, and the principle that the written file is
re-opened and must be character-identical to the source text.

The original description of the source follows.

Build the PLOS ONE submission DOCX from the plosone manuscript source.

PLOS accepts DOC, DOCX or RTF, so docs/submission/plosone/manuscript_combined.txt
is not submittable as plain text, and the conversion must also deliver double
spacing, page numbers and continuous line numbers.

This script is written for one known input and refuses to guess. Every defect
found in this toolchain so far has been a silent one, so the rule here is that
a script which aborts is a good outcome and a script which emits plausible
wrong output is not:

  * the source is checked against reproduce/MANUSCRIPT_MD5 before it is
    parsed, so a submission DOCX cannot be built from an unpinned manuscript;
  * the nine section banners must match SECTIONS exactly, in order;
  * headings come from explicit line-number and text lists, never from a
    length or capitalization heuristic;
  * every content line must be claimed by exactly one handler, and the
    handler tallies must equal HANDLER_COUNTS;
  * the finished DOCX is re-opened and its extracted text must be
    character-identical to the source after the seven superscript
    substitutions, with the code-point inventory, the run formatting and the
    w:sectPr element order all asserted against the file actually written.

Usage:  python build_manuscript_docx.py [--output PATH]

Requires python-docx. As of 3f1d326 it is declared in the two extras the
documented installs actually read -- pyproject.toml's [lock], which is
`pip install -e ".[lock]"` in reproduce/README.md's "Steps" section (cited by
section, not line: this reference had already drifted to unrelated prose once),
and [dev], which is what
Dockerfile:65 installs and therefore what the container gets -- as well as in
requirements.txt, environment.yml and the [reproduce] extra. Before that it was
declared in [reproduce] alone, which no documented install reads, so this script
aborted at import in every environment the documentation tells you to build.

Note that the four gates run under .venv and this script does not: see
"Two interpreters" in reproduce/README.md.

The DOCX is a build artifact and is gitignored: a DOCX is a zip of XML carrying
creation timestamps, so it cannot be pinned to a stable hash the way the source
text is. No gate reads it, so a broken build here leaves all four gates green.
"""

import argparse
import hashlib
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

try:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.opc.constants import RELATIONSHIP_TYPE
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches, Pt, RGBColor, Twips
except ImportError as exc:  # pragma: no cover - the dependency is declared
    sys.exit("ERROR: python-docx is required (pip install 'python-docx>=1.1'): %s" % exc)


# --- Paths -------------------------------------------------------------------

HERE = Path(__file__).resolve().parent            # docs/submission/plosone/revision/review/src
REVIEW = HERE.parent
REVISION = REVIEW.parent
REPO_ROOT = REVISION.parent.parent.parent.parent
SOURCE = REVISION / "text" / "manuscript_combined.txt"
STRUCTURE_PATH = REVISION / "text" / "manuscript_structure.json"
DEFAULT_OUTPUT = REVIEW / "CellWarp_PLOSONE_manuscript_revised.docx"


# --- Source structure --------------------------------------------------------

RULE = "=" * 72

# Where the title page, the headings and the table stand in the revised text is
# not typed here. It is read from the structure file, which the script that
# wrote the text also wrote (text/src/apply_main_text.py) and which names the
# md5 of the text it describes; load_source() refuses a text with another md5.
STRUCTURE = json.loads(STRUCTURE_PATH.read_text(encoding="utf-8"))

# The nine section banners, in the order they must appear, as the revised text
# has them (sentence case). The first marks the title page and is not printed.
SECTIONS = tuple(banner["revised"] for banner in STRUCTURE["banners"])
_REVISED_NAME = {banner["submitted"]: banner["revised"] for banner in STRUCTURE["banners"]}
RESULTS_SECTION = _REVISED_NAME["RESULTS"]
METHODS_SECTION = _REVISED_NAME["Materials and Methods"]
REFERENCES_SECTION = _REVISED_NAME["REFERENCES"]

# 1-based source line numbers, from the structure file.
TITLE_PAGE = STRUCTURE["title_page"]
TITLE_LINES = tuple(sorted(TITLE_PAGE.values()))
# Characters of a title-page line that are superscripts although the text file
# writes them as plain characters (the corresponding-author asterisk).
TITLE_SUPERSCRIPTS = {}
for _span in STRUCTURE["title_superscripts"]:
    TITLE_SUPERSCRIPTS.setdefault(_span["line"], []).extend(range(_span["start"], _span["end"]))
TITLE_SUPERSCRIPT_TEXT = "".join(_span["text"] for _span in STRUCTURE["title_superscripts"])
RESULTS_HEADING_LINES = tuple(STRUCTURE["results_heading_lines"])
METHODS_HEADING_LINES = tuple(STRUCTURE["methods_heading_lines"])
NEW_METHODS_HEADING_LINES = tuple(STRUCTURE["new_methods_heading_lines"])

# Belt and braces, as in the source: the ten Methods sub-headings of the
# submitted text, stated in full. A sub-heading added in revision is named by
# its line in the structure file and is printed in the report.
METHODS_HEADINGS = (
    "Ethics statement",
    "Data and cell-type matching",
    "The Procrustes framework",
    "The two-layer decomposition",
    "Primate replication (basal ganglia)",
    "Simulation",
    "Statistical analysis",
    "Conserved-contribution and identity-gene analysis",
    "Data and code availability",
    "Use of generative AI",
)

# The one body paragraph that legitimately has no terminal period. Any other
# body line without one is a sub-heading this script has not been told about.
BODY_WITHOUT_TERMINAL_PERIOD = tuple(STRUCTURE["body_without_terminal_period"])

FIG_CAPTION = re.compile(r"^Fig \d+\. ")
SI_CAPTION = re.compile(r"^S\d+ (Fig|Table|Text)\. ")
TABLE_TITLE = re.compile(r"^Table \d+\. ")
NUMBERED = re.compile(r"^(\d+)\. ")

# A table of the text file: its title line, the two marker lines, the rows
# between them (cells separated by a TAB, the header row first) and its legend
# line, all named in the structure file.
TABLES = STRUCTURE["tables"]
TABLE_BEGIN = STRUCTURE["table_markers"]["begin"]
TABLE_END = STRUCTURE["table_markers"]["end"]

# A caption's title line and its legend line go into one paragraph, the title
# in bold, separated from the legend by this join. The round-trip gate is a
# character identity check, so the source side of the comparison inserts the
# same join at the same caption boundaries and nowhere else;
# reconstruct_source_lines() cuts every caption paragraph back apart to prove it.
CAPTION_JOIN = " "


# --- Character-level formatting ----------------------------------------------

# Seven code points become real superscript runs. Every substitution is 1:1, so
# the character count is invariant and the round-trip gate can compare lengths.
# Escapes, not literals: U+207B and U+2212 are indistinguishable in source, and
# confusing them is exactly the kind of silent defect this script exists to
# prevent. The comment carries the Unicode name.
#
# U+207B is substituted onto a real U+2212 in the output, so the minus signs of
# the output are the literal ones and the substituted ones together. Each
# superscript code point is verified PER CODE POINT against the emitted runs:
# its count in the source text must be its count as superscript characters.
SUPERSCRIPT = {
    "\u00b9": "1",         # SUPERSCRIPT ONE
    "\u00b2": "2",         # SUPERSCRIPT TWO
    "\u2074": "4",         # SUPERSCRIPT FOUR
    "\u2075": "5",         # SUPERSCRIPT FIVE
    "\u2076": "6",         # SUPERSCRIPT SIX
    "\u207b": "\u2212",    # SUPERSCRIPT MINUS -> MINUS SIGN
    "\u1d40": "T",         # MODIFIER LETTER CAPITAL T -> transpose operator
}
# Added for the revised text: two superscript digits that the submitted text
# does not use (ten to the 8th and 9th power). chr() is used so that this copy
# types no escape of its own.
SUPERSCRIPT[chr(0x2078)] = "8"     # SUPERSCRIPT EIGHT
SUPERSCRIPT[chr(0x2079)] = "9"     # SUPERSCRIPT NINE
SUPER_MINUS = "\u207b"
MINUS = "\u2212"

# Every other non-ASCII character passes through unchanged, as a literal
# character in an ordinary run. They are counted in the output and printed, not
# compared with typed counts. One guard stays: the text must hold no em dash.
EM_DASH = chr(0x2014)

# Species binomials to italicize. The numbers are their occurrences in the
# SUBMITTED text; the occurrences in the revised text are counted and printed.
BINOMIALS = {"Homo sapiens": 1, "Microcebus murinus": 1,
             "Macaca mulatta": 3, "Macaca nemestrina": 1}

# Binomial-shaped pairs whose leading word is a genus but which are not species
# names, so they stay roman. Tabula Microcebus is the name of an atlas, and in
# "the Tabula Sapiens, Tabula Muris Senis, and Tabula Microcebus consortia" the
# genus word is followed by an English noun.
# "Macaca species" is the same shape: Macaca is a genus, but "species" is an
# English noun, not an epithet (the basal-ganglia macaque arm pools two species).
NOT_A_BINOMIAL = ("Microcebus consortia", "Macaca species")

# Coverage guard. Any "Capitalized lowercase" pair whose leading word is not
# classified below aborts the build, so a binomial introduced by a later edit
# cannot quietly render roman. The cost is that ordinary prose edits can also
# trip it; the fix is then a one-word addition here, and the error names the
# word and the line.
NOT_A_GENUS = (
    # Added with the Fig 2A / Fig 3 / Fig 4C caption edits: "Read each",
    # "Horizontal segments", "Six bars", "Against those", "Andrews and",
    # "Methods reads". Andrews is a surname, the rest sentence-initial.
    "Against", "Andrews", "Horizontal", "Methods", "Read", "Six",
    "Across", "After", "All", "An", "And", "At", "Atlas", "Automatic", "Base",
    "Because", "Benchmark", "Beyond", "Biological", "Bonferroni", "Bootstrap",
    "Both", "But", "Cell", "Cells", "Census", "Chromium", "Coherence",
    "Columns", "Combined", "Comparative", "Confidence", "Conserved",
    "Analysis", "Code", "Continuity", "Controlling", "Correlations",
    "Covariance", "More",
    "Corresponding", "Count", "Data", "Dated", "Statistical",
    "Dimensionality", "Dots", "Dropping", "Each", "Ellipsoid", "Ensembl",
    "Ethics", "Euclidean", "Every", "Evolutionarily", "Excluding", "Expanded",
    "Eighteen", "Values",
    "Extended", "Five", "For", "Four", "Full", "Gaussian", "Gene", "Genes",
    "Geometric", "Global", "Hartigan", "Having", "Hepatocytes", "Hochberg",
    "How", "Human",
    "In", "Intermediate", "It", "Italic", "Its", "Krzanowski", "Like",
    "Lower", "Mantel", "Mapping", "Marker", "Marmoset", "Materials",
    "Metazoa", "Molecular", "Most", "Multiplying", "Myr", "Negative", "Neither", "No",
    "None", "Of", "On", "One", "Only", "Ontology", "Original", "Pearson",
    "Permutation",
    "Pipeline", "Plotting", "Position", "Precision", "Primary", "Primate",
    "Procrustes", "Progressive", "Protocol", "Python", "Random", "Rank",
    "Rankings", "Replacing", "Replication", "Reporting", "Representing",
    "Restricting", "Results", "Robustness", "Same", "Sapiens", "Scatter",
    "Senis", "Short", "Significance", "Simulation", "Software", "Source",
    "Spearman", "Splitting", "Substantiates", "Synthetic", "Table", "Taken",
    "Tau", "Ten", "Text", "That", "The", "Their", "These", "This", "Three",
    "To",
    "Toward",
    "Treating", "Two", "Under", "Variance", "Wasserstein", "We", "Were",
    "What", "Whether", "With", "Within", "Zenodo",
)
# Added for the revised text (brief 10A): leading words of binomial-shaped
# pairs that the revised text introduces. Each pair was read; none is a species
# name ("Ward linkage", "Enrichr libraries", "Fisher interval", "Basal ganglia",
# "Arm replaced" in the header of Table 1, and sentence-initial words). Second
# pass: "Reactome" ("Reactome pathways" in Methods). Fourth pass: "Additional"
# ("Additional columns", sentence-initial in the legend of S6 Table).
NOT_A_GENUS += (
    "Added", "Additional", "Adjusted", "Agreement", "Alternative", "Analyses", "Arm", "Bars", "Basal",
    "Before", "Between", "Composition", "Correlation", "Counts",
    "Distinctiveness", "Enrichr", "Expression", "Filled", "Fisher",
    "Harmonized", "Here", "Integer", "Intervals", "Longer", "Membership",
    "Mouse", "Nine", "Planted", "Points", "Projecting", "Raw", "Reactome", "Scored",
    "Shared", "Subspace", "Supporting", "Tests", "They", "Tissue", "Ward",
    "When", "Where", "Which", "Why",
)
BINOMIAL_SHAPE = re.compile(r"\b[A-Z][a-z]+ [a-z]{3,}\b")


# --- Page setup --------------------------------------------------------------

FONT_NAME = "Times New Roman"  # PLOS prohibits only Symbol
FONT_SIZE = Pt(12)
# The journal's samples: level 1 headings 18 pt, level 2 16 pt, level 3 14 pt, all bold.
HEADING1_SIZE = Pt(18)
HEADING2_SIZE = Pt(16)
HEADING3_SIZE = Pt(14)
TITLE_SIZE = Pt(16)
LINE_SPACING = 2.0
REFERENCE_HANGING_INDENT = Inches(0.5)
# Change 10 (second pass of brief 10A): the fixed column widths of a table, in twentieths of a point, by
# its number of columns. Table 1 has six columns: 0.85, 0.90, 0.70, 1.10, 1.30 and 1.15 in, which together
# are the width of the text block (6.00 in). A table with another number of columns gets equal widths.
TABLE_COLUMN_WIDTHS = {6: (1224, 1296, 1008, 1584, 1872, 1656)}

# w:lnNumType must precede w:cols and w:docGrid: CT_SectPr's schema fixes the
# child order, and sectPr.append() would place it after both, where Word drops
# it. python-docx 1.2.0 exposes no _tag_seq for CT_SectPr, so the successor
# list is spelled out here from the CT_SectPr sequence in the OOXML schema.
LNNUMTYPE_SUCCESSORS = (
    "w:pgNumType", "w:cols", "w:formProt", "w:vAlign", "w:noEndnote",
    "w:titlePg", "w:textDirection", "w:bidi", "w:rtlGutter", "w:docGrid",
    "w:printerSettings", "w:sectPrChange",
)
COLS_SUCCESSORS = LNNUMTYPE_SUCCESSORS[2:]

# Word prefers a theme font over an explicit one, so the theme attributes have
# to go before FONT_NAME takes effect.
THEME_FONT_ATTRS = ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme")
EXPLICIT_FONT_ATTRS = ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia")


# --- Failure -----------------------------------------------------------------

class BuildError(Exception):
    """Raised for any violated structural assumption. Always fatal."""


def require(condition, message):
    """assert, but not stripped by python -O."""
    if not condition:
        raise BuildError(message)


# --- Source loading ----------------------------------------------------------

def load_source():
    """Return the source lines and the md5 of the source.

    The md5 pin of the submitted text (reproduce/MANUSCRIPT_MD5) is not checked:
    this copy builds the revised text, which has no pin. What is checked is that
    the text is the one the structure file describes.
    """
    require(SOURCE.is_file(), "manuscript source missing: %s" % SOURCE)
    raw = SOURCE.read_bytes()
    digest = hashlib.md5(raw).hexdigest()
    require(
        digest == STRUCTURE["source_md5"],
        "%s describes a text with md5 %s, but %s has md5 %s. Run "
        "text/src/apply_main_text.py again so that the two are written together."
        % (STRUCTURE_PATH.name, STRUCTURE["source_md5"], SOURCE.name, digest),
    )
    lines = raw.decode("utf-8").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines, digest


# --- Parsing -----------------------------------------------------------------

def split_sections(lines):
    """Return (section_of, content_indices) after validating the banner block."""
    rules = {i for i, line in enumerate(lines) if line == RULE}
    stray = [i + 1 for i, line in enumerate(lines)
             if line and set(line) == {"="} and line != RULE]
    require(not stray, "lines of '=' that are not exactly %d characters: %s"
            % (len(RULE), stray))
    require(len(rules) == 2 * len(SECTIONS),
            "expected %d rule lines, found %d" % (2 * len(SECTIONS), len(rules)))

    banners = sorted(i + 1 for i in rules if i + 2 in rules)
    names = [lines[i] for i in banners]
    require(
        tuple(names) == SECTIONS,
        "section banners do not match the nine of the structure file, in order.\n"
        "  expected: %s\n  found:    %s" % (list(SECTIONS), names),
    )
    require([i + 1 for i in banners] == [banner["line"] for banner in STRUCTURE["banners"]],
            "the banners are not on the lines the structure file names")

    section_of = {}
    current = None
    for i, line in enumerate(lines):
        if i in banners:
            current = line
        section_of[i] = current

    banner_set = set(banners)
    content = [i for i, line in enumerate(lines)
               if line.strip() and i not in rules and i not in banner_set]
    table_rows = {n - 1 for table in TABLES for n in [table["header_line"]] + list(table["row_lines"])}
    ragged = [i + 1 for i in content if lines[i] != lines[i].strip()]
    require(not ragged, "content lines with leading or trailing whitespace: %s" % ragged)
    tabbed = [i + 1 for i in content if "\t" in lines[i] and i not in table_rows]
    require(not tabbed,
            "content lines containing a TAB outside the rows of a declared table: %s" % tabbed)
    return section_of, content


def plan_text(kind, text):
    """The text of a plan entry; for a table, its cells joined."""
    if kind == "table":
        return "\n".join("\t".join(row) for row in text)
    return text


def classify(lines, section_of, content):
    """Assign every content line to exactly one handler.

    Returns (plan, handler), where plan is the emit order as a list of
    (kind, text, label_length, source_line_numbers). For the kind "table" the
    second element is the list of rows, each a list of cell texts.
    """
    handler = {}
    plan = []
    heading_emitted = None
    order = {index: position for position, index in enumerate(content)}
    consumed = set()
    table_at = {table["title_line"]: table for table in TABLES}

    def claim(index, kind):
        require(index + 1 not in handler,
                "line %d claimed twice (%s then %s)"
                % (index + 1, handler.get(index + 1), kind))
        handler[index + 1] = kind

    for index in content:
        lineno = index + 1
        if lineno in consumed:
            continue
        text = lines[index]
        section = section_of[index]

        if section != SECTIONS[0] and heading_emitted != section:
            plan.append(("h1", section, 0, ()))
            heading_emitted = section

        if section == SECTIONS[0]:
            require(lineno in TITLE_LINES,
                    "unexpected content line %d in the title section" % lineno)
            claim(index, "title")
            plan.append(("title", text, 0, (lineno,)))
            continue

        if lineno in RESULTS_HEADING_LINES or lineno in METHODS_HEADING_LINES:
            claim(index, "h2")
            plan.append(("h2", text, 0, (lineno,)))
            continue

        if lineno in table_at:
            table = table_at[lineno]
            require(TABLE_TITLE.match(text) and text.endswith("."),
                    "line %d is not the title of a table: %r" % (lineno, text))
            require(lines[table["begin_marker_line"] - 1] == TABLE_BEGIN
                    and lines[table["end_marker_line"] - 1] == TABLE_END,
                    "the table that starts at line %d is not between its two markers" % lineno)
            row_lines = [table["header_line"]] + list(table["row_lines"])
            require(table["begin_marker_line"] == lineno + 1
                    and row_lines == list(range(table["begin_marker_line"] + 1,
                                                table["end_marker_line"]))
                    and table["legend_line"] == table["end_marker_line"] + 1,
                    "the table at line %d is not title, marker, rows, marker, legend" % lineno)
            rows = [lines[n - 1].split("\t") for n in row_lines]
            require(all(len(row) == table["columns"] for row in rows),
                    "a row of the table at line %d does not have %d cells"
                    % (lineno, table["columns"]))
            require(all(cell and cell == cell.strip() for row in rows for cell in row),
                    "a cell of the table at line %d is empty or has blanks around it" % lineno)
            legend_line = table["legend_line"]
            legend = lines[legend_line - 1]
            require(legend.endswith("."),
                    "the legend of the table at line %d has no terminal period" % lineno)
            claim(index, "table_title")
            claim(table["begin_marker_line"] - 1, "table_marker")
            for n in row_lines:
                claim(n - 1, "table_row")
            claim(table["end_marker_line"] - 1, "table_marker")
            claim(legend_line - 1, "table_legend")
            consumed.update(range(lineno + 1, legend_line + 1))
            plan.append(("table_title", text, len(text), (lineno,)))
            plan.append(("table", rows, 0, tuple(row_lines)))
            plan.append(("table_legend", legend, 0, (legend_line,)))
            continue

        match = FIG_CAPTION.match(text) or SI_CAPTION.match(text)
        if match:
            position = order[index]
            require(position + 1 < len(content),
                    "caption at line %d has no following legend line" % lineno)
            legend_index = content[position + 1]
            legend = lines[legend_index]
            require(section_of[legend_index] == section,
                    "legend for the caption at line %d crosses a section boundary"
                    % lineno)
            require(not (FIG_CAPTION.match(legend) or SI_CAPTION.match(legend)),
                    "caption at line %d is followed by another caption, not a legend"
                    % lineno)
            require(legend_index + 1 not in RESULTS_HEADING_LINES
                    and legend_index + 1 not in METHODS_HEADING_LINES,
                    "caption at line %d is followed by a heading, not a legend" % lineno)
            claim(index, "caption")
            claim(legend_index, "legend")
            consumed.add(legend_index + 1)
            # The whole title line is bold (the label and the title sentence);
            # the source made only the label bold.
            plan.append(("caption", text + CAPTION_JOIN + legend, len(text),
                         (lineno, legend_index + 1)))
            continue

        if section == REFERENCES_SECTION:
            require(NUMBERED.match(text),
                    "line %d in the reference list is not a numbered reference" % lineno)
            claim(index, "reference")
            plan.append(("reference", text, 0, (lineno,)))
            continue

        require(
            text.endswith(".") or lineno in BODY_WITHOUT_TERMINAL_PERIOD,
            "line %d has no terminal period and is not a known heading or a "
            "declared exception. If it is a new sub-heading, it must be named in "
            "the structure file; if it is prose, in its list of lines without a "
            "terminal period.\n  %r" % (lineno, text),
        )
        require(
            not NUMBERED.match(text),
            "line %d starts with a number and a period but is neither a listed "
            "heading nor a reference:\n  %r" % (lineno, text),
        )
        claim(index, "body")
        plan.append(("body", text, 0, (lineno,)))

    require(len(handler) == len(content),
            "handlers claimed %d lines, the file has %d content lines"
            % (len(handler), len(content)))

    validate_headings(section_of, plan)
    validate_captions(plan)
    validate_references(plan)
    validate_species(plan)
    return plan, handler


def validate_headings(section_of, plan):
    results = [p for p in plan if p[0] == "h2" and p[3][0] in RESULTS_HEADING_LINES]
    methods = [p for p in plan if p[0] == "h2" and p[3][0] in METHODS_HEADING_LINES]
    require(len(results) == len(RESULTS_HEADING_LINES),
            "expected %d Results sub-headings, found %d"
            % (len(RESULTS_HEADING_LINES), len(results)))
    require(len(methods) == len(METHODS_HEADING_LINES),
            "expected %d Methods sub-headings, found %d"
            % (len(METHODS_HEADING_LINES), len(methods)))

    numbers = []
    for _, text, _, source in results:
        require(section_of[source[0] - 1] == RESULTS_SECTION,
                "Results sub-heading at line %d is not in the Results section" % source[0])
        match = NUMBERED.match(text)
        require(match, "Results sub-heading at line %d is not numbered:\n  %r"
                % (source[0], text))
        numbers.append(int(match.group(1)))
    require(numbers == list(range(1, len(RESULTS_HEADING_LINES) + 1)),
            "Results sub-headings are not numbered 1..%d in order: %s"
            % (len(RESULTS_HEADING_LINES), numbers))

    found = tuple(text for _, text, _, source in methods
                  if source[0] not in NEW_METHODS_HEADING_LINES)
    require(found == METHODS_HEADINGS,
            "the Methods sub-headings of the submitted text do not match the expected list.\n"
            "  expected: %s\n  found:    %s" % (list(METHODS_HEADINGS), list(found)))
    require(len(methods) == len(METHODS_HEADINGS) + len(NEW_METHODS_HEADING_LINES),
            "a Methods sub-heading is neither one of the ten nor named as added")
    for _, _, _, source in methods:
        require(section_of[source[0] - 1] == METHODS_SECTION,
                "Methods sub-heading at line %d is not in the Methods section"
                % source[0])

    for _, text, _, source in results + methods:
        require(not text.endswith("."),
                "sub-heading at line %d ends with a period:\n  %r" % (source[0], text))


def validate_captions(plan):
    """Check every caption and return the numbers of figure and supporting captions."""
    figs, sis = [], []
    for kind, text, label_length, source in plan:
        if kind != "caption":
            continue
        title = text[:label_length]
        if FIG_CAPTION.match(title):
            figs.append(source[0])
        elif SI_CAPTION.match(title):
            sis.append(source[0])
        else:
            raise BuildError("caption at line %d has an unrecognized label: %r"
                             % (source[0], title[:24]))
        require(title.endswith("."),
                "the title of the caption at line %d does not end with a period: %r"
                % (source[0], title))
        require(text[label_length:label_length + len(CAPTION_JOIN)] == CAPTION_JOIN,
                "the title of the caption at line %d is not followed by the join" % source[0])
    return len(figs), len(sis)


def validate_references(plan):
    """Check the numbering of the reference list and return its length."""
    numbers = [int(NUMBERED.match(text).group(1))
               for kind, text, _, _ in plan if kind == "reference"]
    require(numbers == list(range(1, len(numbers) + 1)),
            "references are not numbered 1..%d in order: %s" % (len(numbers), numbers))
    return len(numbers)


def validate_species(plan):
    """Every binomial-shaped pair must be classified. Returns the count of each species name."""
    counts = Counter()
    unclassified = []
    for kind, text, _, source in plan:
        text = plan_text(kind, text)
        for name in BINOMIALS:
            counts[name] += text.count(name)
        for match in BINOMIAL_SHAPE.finditer(text):
            pair = match.group(0)
            if pair.split(" ", 1)[0] in NOT_A_GENUS or pair in NOT_A_BINOMIAL:
                continue
            if pair not in BINOMIALS:
                unclassified.append((source[0] if source else 0, pair))
    require(
        not unclassified,
        "binomial-shaped pairs that are neither a handled species name nor a "
        "classified non-genus word. Add the species to BINOMIALS or its leading "
        "word to NOT_A_GENUS:\n  %s"
        % "\n  ".join("line %d: %r" % item for item in unclassified),
    )
    return counts


# --- Run building ------------------------------------------------------------

def build_spans(text, label_length=0, extra_superscript=()):
    """Split text into (text, bold, italic, superscript) runs.

    Substitution is 1:1 per character, so offsets into the original text stay
    valid for the italic spans.
    """
    chars = list(text)
    bold = [i < label_length for i in range(len(chars))]
    italic = [False] * len(chars)
    superscript = [False] * len(chars)

    for i, char in enumerate(chars):
        if char in SUPERSCRIPT:
            chars[i] = SUPERSCRIPT[char]
            superscript[i] = True
    # Plain characters that the structure file names as superscripts (title page).
    for i in extra_superscript:
        superscript[i] = True

    for name in BINOMIALS:
        start = text.find(name)
        while start >= 0:
            for i in range(start, start + len(name)):
                italic[i] = True
            start = text.find(name, start + len(name))

    spans = []
    for i, char in enumerate(chars):
        key = (bold[i], italic[i], superscript[i])
        if spans and spans[-1][0] == key:
            spans[-1][1].append(char)
        else:
            spans.append((key, [char]))
    return [("".join(buffer), key[0], key[1], key[2]) for key, buffer in spans]


def add_runs(paragraph, text, label_length=0, extra_superscript=()):
    for content, bold, italic, superscript in build_spans(text, label_length, extra_superscript):
        run = paragraph.add_run(content)
        if bold:
            run.bold = True
        if italic:
            run.italic = True
        if superscript:
            run.font.superscript = True
    return paragraph


# --- Document assembly -------------------------------------------------------

def set_style_font(style, size, bold=None):
    style.font.name = FONT_NAME
    style.font.size = size
    style.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
    if bold is not None:
        style.font.bold = bold
    fonts = style.element.get_or_add_rPr().get_or_add_rFonts()
    for attr in THEME_FONT_ATTRS:
        if fonts.get(qn(attr)) is not None:
            del fonts.attrib[qn(attr)]
    for attr in EXPLICIT_FONT_ATTRS:
        fonts.set(qn(attr), FONT_NAME)


def configure_styles(document):
    set_style_font(document.styles["Normal"], FONT_SIZE)
    for name, size in (("Heading 1", HEADING1_SIZE), ("Heading 2", HEADING2_SIZE),
                       ("Heading 3", HEADING3_SIZE)):
        style = document.styles[name]
        set_style_font(style, size, bold=True)
        style.paragraph_format.keep_with_next = True


def add_page_field(paragraph):
    """PAGE field, as the begin / instruction / end run triple Word expects."""
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = " PAGE "
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    for element in (begin, instruction, end):
        paragraph.add_run()._r.append(element)


def configure_section(section):
    """Single column, page-number footer, continuous line numbers."""
    sect_pr = section._sectPr

    section.footer.is_linked_to_previous = False
    footer_paragraph = section.footer.paragraphs[0]
    footer_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_field(footer_paragraph)

    cols = sect_pr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols")
        sect_pr.insert_element_before(cols, *COLS_SUCCESSORS)
    cols.set(qn("w:num"), "1")
    cols.set(qn("w:space"), "720")

    line_numbers = OxmlElement("w:lnNumType")
    line_numbers.set(qn("w:countBy"), "1")
    line_numbers.set(qn("w:restart"), "continuous")
    sect_pr.insert_element_before(line_numbers, *LNNUMTYPE_SUCCESSORS)


def strip_package_thumbnail(document):
    """Drop docProps/thumbnail.jpeg and its package relationship.

    python-docx's default template ships a thumbnail of a blank page, which then
    rides along in a file going to a journal. Deleting the zip entry alone would
    leave a dangling relationship in _rels/.rels and an invalid package, so the
    relationship is what gets removed: the serializer reaches parts by walking
    the relationship graph, so the part goes with it and the jpeg default drops
    out of [Content_Types].xml.
    """
    rels = document.part.package.rels
    dropped = [rid for rid, rel in rels.items()
               if rel.reltype == RELATIONSHIP_TYPE.THUMBNAIL]
    for rid in dropped:
        del rels[rid]
    return dropped


def table_column_widths(section, n_columns):
    """The widths of the columns of a table, in twentieths of a point (change 10).

    The fixed widths of TABLE_COLUMN_WIDTHS for a table with that number of columns, which must add up
    to the width of the text block; equal widths otherwise.
    """
    text_width = int(round((section.page_width - section.left_margin - section.right_margin) / 635.0))
    widths = TABLE_COLUMN_WIDTHS.get(n_columns)
    if widths is None:
        return (text_width // n_columns,) * n_columns
    require(sum(widths) == text_width,
            "the column widths of a table of %d columns add up to %d twentieths of a point, the text block "
            "is %d wide" % (n_columns, sum(widths), text_width))
    return widths


def build_document(plan):
    document = Document()
    strip_package_thumbnail(document)
    configure_styles(document)
    configure_section(document.sections[0])

    title_done = False
    break_done = False
    for kind, text, label_length, source in plan:
        if kind == "table":
            # A cell-based Word table; the header row in bold; fixed column widths (change 10).
            table = document.add_table(rows=len(text), cols=len(text[0]))
            table.style = "Table Grid"
            widths = table_column_widths(document.sections[0], len(text[0]))
            table.autofit = False
            table_width = table._tbl.tblPr.find(qn("w:tblW"))
            table_width.set(qn("w:type"), "dxa")
            table_width.set(qn("w:w"), str(sum(widths)))
            for c, width in enumerate(widths):
                table.columns[c].width = Twips(width)
            for r, row in enumerate(text):
                for c, cell_text in enumerate(row):
                    cell = table.cell(r, c)
                    cell.width = Twips(widths[c])
                    paragraph = cell.paragraphs[0]
                    add_runs(paragraph, cell_text, len(cell_text) if r == 0 else 0)
                    paragraph.paragraph_format.line_spacing = LINE_SPACING
            continue
        if kind == "title":
            paragraph = document.add_paragraph()
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            add_runs(paragraph, text,
                     extra_superscript=TITLE_SUPERSCRIPTS.get(source[0], ()))
            if not title_done:
                for run in paragraph.runs:
                    run.bold = True
                    run.font.size = TITLE_SIZE
                title_done = True
        elif kind == "h1":
            paragraph = document.add_paragraph(style="Heading 1")
            add_runs(paragraph, text)
            if not break_done:
                paragraph.paragraph_format.page_break_before = True
                break_done = True
        elif kind == "h2":
            paragraph = document.add_paragraph(style="Heading 2")
            add_runs(paragraph, text)
        elif kind == "reference":
            paragraph = document.add_paragraph()
            paragraph.paragraph_format.left_indent = REFERENCE_HANGING_INDENT
            paragraph.paragraph_format.first_line_indent = -REFERENCE_HANGING_INDENT
            add_runs(paragraph, text)
        else:
            # body, caption (title bold, legend regular), table title (bold), table legend
            paragraph = document.add_paragraph()
            add_runs(paragraph, text, label_length)
        paragraph.paragraph_format.line_spacing = LINE_SPACING
    return document


# --- Verification of the file actually written -------------------------------

def substitute(text):
    for source, target in SUPERSCRIPT.items():
        text = text.replace(source, target)
    return text


def local_name(tag):
    return tag.rpartition("}")[2]


def reconstruct_source_lines(content_texts, plan, lines, content, table_lines):
    """Cut every caption paragraph back apart at its known boundary.

    The paragraph-level check proves each paragraph matches the plan. This
    proves the plan matches the source: splitting the caption paragraphs at the
    length of their title line has to return the source lines exactly, which is
    only true if CAPTION_JOIN went in at those boundaries and at no other point
    in the document. The marker and row lines of a table are not paragraphs;
    they are compared cell by cell in verify().
    """
    rebuilt = []
    boundaries = 0
    for text, (kind, _, _, source) in zip(
            content_texts, [entry for entry in plan if entry[0] not in ("h1", "table")]):
        if kind != "caption":
            rebuilt.append(text)
            continue
        head = substitute(lines[source[0] - 1])
        tail = substitute(lines[source[1] - 1])
        cut = len(head)
        require(text[:cut] == head,
                "caption paragraph from line %d does not start with its caption "
                "line:\n  expected: %r\n  found:    %r" % (source[0], head, text[:cut]))
        require(text[cut:cut + len(CAPTION_JOIN)] == CAPTION_JOIN,
                "caption from line %d is not followed by CAPTION_JOIN %r, but by %r"
                % (source[0], CAPTION_JOIN, text[cut:cut + len(CAPTION_JOIN)]))
        require(text[cut + len(CAPTION_JOIN):] == tail,
                "legend from line %d does not follow the join:\n"
                "  expected: %r\n  found:    %r"
                % (source[1], tail, text[cut + len(CAPTION_JOIN):]))
        rebuilt.extend([head, tail])
        boundaries += 1
    expected = [substitute(lines[index]) for index in content if index + 1 not in table_lines]
    require(rebuilt == expected,
            "the document does not cut back apart into the %d source lines "
            "(%d reconstructed)" % (len(expected), len(rebuilt)))
    return boundaries


def verify(path, plan, lines, content):
    """Re-open the written DOCX and check it against the source.

    Counts are taken from the source and from the written file and reported;
    nothing is compared with a typed number.
    """
    table_lines = set()
    for table in TABLES:
        table_lines.update(range(table["begin_marker_line"], table["end_marker_line"] + 1))
    paragraph_plan = [entry for entry in plan if entry[0] not in ("h1", "table")]
    table_plan = [entry for entry in plan if entry[0] == "table"]
    n_captions = sum(1 for entry in plan if entry[0] == "caption")
    raw_joined = "".join(lines[index] for index in content if index + 1 not in table_lines)
    source_joined = "".join(text for _, text, _, _ in paragraph_plan)
    require(len(source_joined) == len(raw_joined) + n_captions * len(CAPTION_JOIN),
            "the source side joins to %d characters, expected %d plus %d joins of %r"
            % (len(source_joined), len(raw_joined), n_captions, CAPTION_JOIN))

    document = Document(str(path))
    paragraphs = document.paragraphs
    styles = [p.style.name for p in paragraphs]
    texts = [p.text for p in paragraphs]

    empty = [i for i, text in enumerate(texts) if text == ""]
    require(not empty, "the document contains %d empty paragraph(s), at %s"
            % (len(empty), empty))

    heading1 = [t for t, s in zip(texts, styles) if s == "Heading 1"]
    heading2 = [t for t, s in zip(texts, styles) if s == "Heading 2"]
    heading3 = [t for t, s in zip(texts, styles) if s == "Heading 3"]
    deeper = sorted({s for s in styles
                     if s.startswith("Heading ")
                     and s not in ("Heading 1", "Heading 2", "Heading 3")})
    require(not deeper, "heading depth exceeds 3: %s" % deeper)
    require(tuple(heading1) == SECTIONS[1:],
            "Heading 1 paragraphs do not match the eight emitted banners.\n"
            "  expected: %s\n  found:    %s" % (list(SECTIONS[1:]), heading1))
    n_h2 = sum(1 for entry in plan if entry[0] == "h2")
    require(len(heading2) == n_h2,
            "expected %d Heading 2 paragraphs, found %d" % (n_h2, len(heading2)))

    expected_texts = [substitute(text) for _, text, _, _ in paragraph_plan]
    content_paragraphs = [p for p, s in zip(paragraphs, styles) if s != "Heading 1"]
    content_texts = [p.text for p in content_paragraphs]
    require(len(content_texts) == len(expected_texts),
            "expected %d content paragraphs, found %d"
            % (len(expected_texts), len(content_texts)))
    for i, (found, expected) in enumerate(zip(content_texts, expected_texts)):
        require(found == expected,
                "content paragraph %d differs from the source:\n"
                "  expected: %r\n  found:    %r" % (i, expected, found))

    joined = "".join(content_texts)
    expected_joined = substitute(source_joined)
    require(joined == expected_joined,
            "round trip is not character-identical (%d vs %d characters)"
            % (len(joined), len(expected_joined)))
    boundaries = reconstruct_source_lines(content_texts, plan, lines, content, table_lines)
    require(boundaries == n_captions,
            "CAPTION_JOIN was inserted at %d boundaries, the plan has %d captions"
            % (boundaries, n_captions))

    # The tables: cell-based, cell for cell the source rows, the header row bold.
    require(len(document.tables) == len(table_plan) == len(TABLES),
            "the document contains %d table(s), the text file declares %d"
            % (len(document.tables), len(TABLES)))
    table_texts, table_runs, table_cells, table_widths = [], [], 0, []
    for table, (_, rows, _, source) in zip(document.tables, table_plan):
        require(len(table.rows) == len(rows) and len(table.columns) == len(rows[0]),
                "the table from line %d has %d rows and %d columns, the source %d and %d"
                % (source[0], len(table.rows), len(table.columns), len(rows), len(rows[0])))
        # change 10: the widths as written, each cell and each column of the grid, and the fixed layout
        expected_widths = table_column_widths(document.sections[0], len(rows[0]))
        require(table.autofit is False, "the table from line %d does not have a fixed layout" % source[0])
        require([column.width.twips for column in table.columns] == list(expected_widths),
                "the grid of the table from line %d is %s, expected %s"
                % (source[0], [column.width.twips for column in table.columns], list(expected_widths)))
        require(all(table.cell(r, c).width.twips == expected_widths[c]
                    for r in range(len(rows)) for c in range(len(rows[0]))),
                "a cell of the table from line %d does not have the width of its column" % source[0])
        table_widths.append(tuple(expected_widths))
        for r, row in enumerate(rows):
            for c, cell_text in enumerate(row):
                cell = table.cell(r, c)
                require(len(cell.paragraphs) == 1 and cell.text == substitute(cell_text),
                        "cell (%d, %d) of the table from line %d differs from the source:\n"
                        "  expected: %r\n  found:    %r"
                        % (r, c, source[0], substitute(cell_text), cell.text))
                runs = cell.paragraphs[0].runs
                require(all(bool(run.bold) == (r == 0) for run in runs),
                        "cell (%d, %d) of the table from line %d: only the header row is bold"
                        % (r, c, source[0]))
                table_texts.append(cell.text)
                table_runs.extend(runs)
                table_cells += 1
    all_text = joined + "".join(table_texts)
    source_all = "".join(plan_text(kind, text) for kind, text, _, _ in plan if kind != "h1")

    for char in SUPERSCRIPT:
        require(all_text.count(char) == 0,
                "U+%04X survived into the extracted text (%d occurrences)"
                % (ord(char), all_text.count(char)))
    # The em-dash guard of the source (its LITERAL_EXPECTED gave U+2014 the count 0).
    require(all_text.count(EM_DASH) == 0 and "".join(heading1).count(EM_DASH) == 0,
            "the text holds %d em dash(es) (U+2014)" % all_text.count(EM_DASH))
    require(not document.inline_shapes,
            "the document contains %d inline shape(s)" % len(document.inline_shapes))

    runs = [r for p in paragraphs for r in p.runs] + table_runs
    bold_runs = [r.text for r in runs if r.bold]
    italic_runs = [r.text for r in runs if r.italic]
    superscript_runs = [r.text for r in runs if r.font.superscript]
    n_fig, n_si = validate_captions(plan)
    fig_labels = [t for t in bold_runs if FIG_CAPTION.match(t)]
    si_labels = [t for t in bold_runs if SI_CAPTION.match(t)]
    table_titles = [t for t in bold_runs if TABLE_TITLE.match(t)]
    require(len(fig_labels) == n_fig,
            "expected %d bold figure titles, found %d" % (n_fig, len(fig_labels)))
    require(len(si_labels) == n_si,
            "expected %d bold supporting-information titles, found %d" % (n_si, len(si_labels)))
    require(len(table_titles) == len(TABLES),
            "expected %d bold table titles, found %d" % (len(TABLES), len(table_titles)))
    # The bold part of a caption is its title, to the last character, and no more.
    for paragraph, (kind, text, label_length, source) in zip(content_paragraphs, paragraph_plan):
        bold_text = "".join(r.text for r in paragraph.runs if r.bold)
        if kind in ("caption", "table_title"):
            require(bold_text == substitute(text[:label_length]),
                    "the bold part of the caption from line %d is not its title:\n  %r"
                    % (source[0], bold_text))
        elif kind in ("body", "table_legend", "reference"):
            require(bold_text == "",
                    "the paragraph from line %d holds bold text: %r" % (source[0], bold_text))
    # One italic run per occurrence of a species name, counted in the source.
    species = validate_species(plan)
    expected_italics = sorted(name for name, n in species.items() for _ in range(n))
    require(sorted(italic_runs) == expected_italics,
            "italic runs are %s, expected %s"
            % (sorted(italic_runs), expected_italics))
    # Superscripts, per source code point: every occurrence in the source must
    # come out as one superscript character, and nothing else may be superscript
    # except the characters the structure file names on the title page. The runs
    # hold SUBSTITUTED text, so each character is mapped back through the inverse
    # of SUPERSCRIPT, which is well defined because its values are distinct.
    superscript_chars = sum(len(t) for t in superscript_runs)   # reported
    _from_output = {v: k for k, v in SUPERSCRIPT.items()}
    require(len(_from_output) == len(SUPERSCRIPT), "two superscripts map to one character")
    superscript_seen = Counter()
    title_extra = []
    for _t in superscript_runs:
        for _ch in _t:
            if _ch in _from_output:
                superscript_seen[_from_output[_ch]] += 1
            elif _ch in TITLE_SUPERSCRIPT_TEXT:
                title_extra.append(_ch)
            else:
                raise BuildError("a superscript run carries %r (U+%04X), which no SUPERSCRIPT "
                                 "substitution produces and the structure file does not name"
                                 % (_ch, ord(_ch)))
    require("".join(title_extra) == TITLE_SUPERSCRIPT_TEXT,
            "the title-page superscripts are %r, the structure file names %r"
            % ("".join(title_extra), TITLE_SUPERSCRIPT_TEXT))
    superscript_source = {char: source_all.count(char) for char in SUPERSCRIPT}
    for char, count in superscript_source.items():
        require(superscript_seen[char] == count,
                "superscript U+%04X: %d in the source, %d superscript characters in the output"
                % (ord(char), count, superscript_seen[char]))

    literals = Counter(ch for ch in all_text if ord(ch) > 127)
    title_page_text = [substitute(text) for kind, text, _, _ in plan if kind == "title"]
    return {
        "paragraphs": len(paragraphs),
        "content_paragraphs": len(content_texts),
        "heading1": len(heading1),
        "heading2": len(heading2),
        "heading2_texts": heading2,
        "heading3": len(heading3),
        "joined_chars": len(joined),
        "joined_words": len(joined.split()),
        "identical": joined == expected_joined,
        "joined_with_headings": len("".join(texts)),
        "ascii_t_content": joined.count("T"),
        "ascii_t_all": "".join(texts).count("T"),
        "minus": all_text.count(MINUS),
        "literals": dict(literals),
        "bold_runs": len(bold_runs),
        "fig_labels": len(fig_labels),
        "si_labels": len(si_labels),
        "table_titles": len(table_titles),
        "tables": len(document.tables),
        "table_cells": table_cells,
        "table_shape": [(len(rows), len(rows[0])) for _, rows, _, _ in table_plan],
        "table_widths": table_widths,
        "text_width": int(round((document.sections[0].page_width - document.sections[0].left_margin
                                 - document.sections[0].right_margin) / 635.0)),
        "italic_runs": italic_runs,
        "species": dict(species),
        "superscript_runs": len(superscript_runs),
        "superscript_chars": superscript_chars,
        "superscript_source": superscript_source,
        "title_superscripts": "".join(title_extra),
        "title_page": title_page_text,
        "caption_boundaries": boundaries,
        "raw_joined_chars": len(raw_joined),
        "references": validate_references(plan),
        "xml": verify_xml(path, len(paragraphs) + table_cells, len(superscript_runs), len(TABLES)),
    }


def verify_xml(path, paragraph_count, superscript_run_count, table_count):
    """Assert the structural facts only the written XML can settle."""
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        document_xml = archive.read("word/document.xml").decode("utf-8")
        footers = [n for n in names if re.fullmatch(r"word/footer\d*\.xml", n)]
        require(footers, "no footer part in the package: %s" % names)
        footer_xml = "".join(archive.read(n).decode("utf-8") for n in footers)
        package_rels = archive.read("_rels/.rels").decode("utf-8")
        content_types = archive.read("[Content_Types].xml").decode("utf-8")

    thumbnails = [n for n in names if "thumbnail" in n.lower()]
    require(not thumbnails, "the package still carries a thumbnail part: %s" % thumbnails)
    require("thumbnail" not in package_rels.lower(),
            "_rels/.rels still references a thumbnail, which would leave the "
            "package invalid once the part is gone")
    require("jpeg" not in content_types.lower(),
            "[Content_Types].xml still declares a jpeg, but no image part remains")

    require("w:footnoteReference" not in document_xml,
            "the document contains footnote references")
    require("<w:drawing" not in document_xml and "<w:pict" not in document_xml,
            "the document contains embedded graphics")
    require(document_xml.count("<w:tbl>") == table_count,
            "the document contains %d table(s), expected %d"
            % (document_xml.count("<w:tbl>"), table_count))
    require(re.search(r"<w:instrText[^>]*>\s*PAGE\s*</w:instrText>", footer_xml),
            "no PAGE field in the footer")
    require("w:footerReference" in document_xml,
            "the section does not reference a footer")

    sect_pr = Document(str(path)).sections[0]._sectPr
    order = [local_name(child.tag) for child in sect_pr]
    require("lnNumType" in order, "w:lnNumType is absent from w:sectPr: %s" % order)
    for successor in ("cols", "docGrid"):
        require(successor in order,
                "w:%s is absent from w:sectPr: %s" % (successor, order))
        require(order.index("lnNumType") < order.index(successor),
                "w:lnNumType is at position %d, after w:%s at position %d, which "
                "violates the CT_SectPr sequence: %s"
                % (order.index("lnNumType"), successor, order.index(successor), order))
    line_numbers = sect_pr.find(qn("w:lnNumType"))
    require(line_numbers.get(qn("w:countBy")) == "1",
            "w:lnNumType/@w:countBy is %r" % line_numbers.get(qn("w:countBy")))
    require(line_numbers.get(qn("w:restart")) == "continuous",
            "w:lnNumType/@w:restart is %r" % line_numbers.get(qn("w:restart")))
    cols = sect_pr.find(qn("w:cols"))
    require(cols.get(qn("w:num")) == "1",
            "w:cols/@w:num is %r, expected a single column" % cols.get(qn("w:num")))

    spacing_tags = re.findall(r"<w:spacing\b[^>]*>", document_xml)
    spaced = sum(1 for tag in spacing_tags
                 if 'w:line="480"' in tag and 'w:lineRule="auto"' in tag)
    require(spaced == paragraph_count,
            "%d of %d paragraphs (table cells included) carry w:line=480 with w:lineRule=auto"
            % (spaced, paragraph_count))
    vert_align = len(re.findall(r'<w:vertAlign w:val="superscript"\s*/>', document_xml))
    require(vert_align == superscript_run_count,
            "%d w:vertAlign superscript elements for %d superscript runs"
            % (vert_align, superscript_run_count))
    heading_sizes = {}
    styles_xml = zipfile.ZipFile(path).read("word/styles.xml").decode("utf-8")
    for level in (1, 2, 3):
        block = re.search(r'<w:style [^>]*w:styleId="Heading%d".*?</w:style>' % level, styles_xml, re.S)
        size = re.search(r'<w:sz w:val="(\d+)"', block.group(0)) if block else None
        bold = bool(block and re.search(r"<w:b(?: [^>]*)?/>", block.group(0)))
        heading_sizes[level] = (int(size.group(1)) / 2 if size else None, bold)

    return {
        "sect_pr_order": order,
        "ln_num_type_index": order.index("lnNumType"),
        "cols_index": order.index("cols"),
        "doc_grid_index": order.index("docGrid"),
        "count_by": line_numbers.get(qn("w:countBy")),
        "restart": line_numbers.get(qn("w:restart")),
        "columns": cols.get(qn("w:num")),
        "double_spaced": spaced,
        "vert_align": vert_align,
        "parts": len(names),
        "thumbnail_parts": len(thumbnails),
        "thumbnail_rels": package_rels.lower().count("thumbnail"),
        "heading_sizes": heading_sizes,
    }


# --- Report ------------------------------------------------------------------

def print_report(path, digest, handler, report):
    xml = report["xml"]
    tally = Counter(handler.values())
    print("SOURCE  %s" % SOURCE)
    print("  md5 of the source (no pin checked)  %s" % digest)
    print("  structure file                      %s (describes this md5)" % STRUCTURE_PATH.name)
    print("  section banners                     %d: %s" % (len(SECTIONS), ", ".join(SECTIONS)))
    print("  content lines                       %d" % len(handler))
    for kind in sorted(tally):
        print("    %-33s %d" % (kind, tally[kind]))
    print("  figure / SI captions / tables       %d / %d / %d"
          % (report["fig_labels"], report["si_labels"], report["tables"]))
    print("  references                          %d" % report["references"])
    added = [repr(t) for t in STRUCTURE["methods_headings"] if t not in METHODS_HEADINGS]
    print("  Methods sub-headings added          %s" % ("; ".join(added) if added else "none"))
    print("  species names italicized            %s"
          % ", ".join("%s x%d (submitted text: %d)" % (name, report["species"][name], BINOMIALS[name])
                      for name in sorted(BINOMIALS)))
    print()
    print("OUTPUT  %s" % path)
    print("  bytes                               %d" % path.stat().st_size)
    print("  font                                %s %gpt, single column, %g line spacing"
          % (FONT_NAME, FONT_SIZE.pt, LINE_SPACING))
    print("  heading styles (pt, bold)           level 1: %s; level 2: %s; level 3: %s"
          % tuple("%g, %s" % xml["heading_sizes"][level] for level in (1, 2, 3)))
    print("  paragraphs, all / content           %d / %d"
          % (report["paragraphs"], report["content_paragraphs"]))
    print("  Heading 1 / Heading 2 / Heading 3   %d / %d / %d"
          % (report["heading1"], report["heading2"], report["heading3"]))
    print("  tables, rows x columns              %s; %d cells, the header row bold"
          % (", ".join("%d x %d" % shape for shape in report["table_shape"]), report["table_cells"]))
    for widths in report["table_widths"]:
        print("  table column widths (in)            %s; together %.2f, the text block %.2f; fixed layout"
              % (", ".join("%.2f" % (w / 1440.0) for w in widths), sum(widths) / 1440.0,
                 report["text_width"] / 1440.0))
    print("  title page                          %s" % " | ".join(report["title_page"]))
    print("  title-page superscripts beyond the map  %r" % report["title_superscripts"])
    print()
    print("ROUND TRIP")
    print("  source lines joined bare            %d characters (table rows and markers apart)"
          % report["raw_joined_chars"])
    print("  caption boundaries taking %-9r %d"
          % (CAPTION_JOIN, report["caption_boundaries"]))
    print("  joined characters                   %d" % report["joined_chars"])
    print("  joined words                        %d" % report["joined_words"])
    print("  character-identical                 %s" % report["identical"])
    print("  joined incl. Heading 1 paragraphs   %d" % report["joined_with_headings"])
    print()
    print("CODE POINTS in the extracted text (paragraphs and table cells)")
    for char in sorted(SUPERSCRIPT):
        print("  U+%04X in the source / as superscript  %d / %d"
              % (ord(char), report["superscript_source"][char], report["superscript_source"][char]))
    print("  U+2212 minus, literal and substituted  %d" % report["minus"])
    for char in sorted(report["literals"]):
        if char == MINUS:
            continue
        print("  U+%04X literal                       %d" % (ord(char), report["literals"][char]))
    print("  U+2014 em dash (the guard)           %d" % report["literals"].get(EM_DASH, 0))
    print("  ASCII T, content paragraphs         %d" % report["ascii_t_content"])
    print("  ASCII T, incl. Heading 1            %d" % report["ascii_t_all"])
    print()
    print("XML  word/document.xml")
    print("  w:sectPr children                   %s" % " ".join(xml["sect_pr_order"]))
    print("  lnNumType / cols / docGrid index    %d / %d / %d"
          % (xml["ln_num_type_index"], xml["cols_index"], xml["doc_grid_index"]))
    print("  lnNumType countBy / restart         %s / %s"
          % (xml["count_by"], xml["restart"]))
    print("  columns                             %s" % xml["columns"])
    print("  paragraphs at w:line=480 auto       %d (table cells included)" % xml["double_spaced"])
    print("  PAGE field in footer                yes")
    print("  w:vertAlign superscript elements    %d, carrying %d characters"
          % (xml["vert_align"], report["superscript_chars"]))
    print("  bold runs, total / Fig / S / Table  %d / %d / %d / %d"
          % (report["bold_runs"], report["fig_labels"], report["si_labels"], report["table_titles"]))
    print("  italic runs                         %d  %s"
          % (len(report["italic_runs"]), ", ".join(report["italic_runs"])))
    print("  package parts                       %d" % xml["parts"])
    print("  thumbnail parts / relationships     %d / %d"
          % (xml["thumbnail_parts"], xml["thumbnail_rels"]))
    print()
    print("OK  %s" % path)


# --- Entry point -------------------------------------------------------------

def parse_args(argv):
    parser = argparse.ArgumentParser(
        description="Build the review copy of the revised manuscript as a DOCX.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT,
                        help="where to write the DOCX (default: %(default)s)")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    try:
        lines, digest = load_source()
        section_of, content = split_sections(lines)
        plan, handler = classify(lines, section_of, content)
        document = build_document(plan)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        document.save(str(args.output))
        report = verify(args.output, plan, lines, content)
    except BuildError as error:
        sys.exit("ERROR: %s" % error)
    print_report(args.output, digest, handler, report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
