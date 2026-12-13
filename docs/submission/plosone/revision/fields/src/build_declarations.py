"""build_declarations.py: the fields of the submission system for the review copy (brief 10A, Part 4; second
pass, Part 3; fourth pass, Part 3; fifth pass, Part 3).

Writes, in fields/:
  declarations_submitted.txt   a byte copy of docs/declarations.txt (checked);
  declarations_revised.txt     that file with the Data Availability statement changed entry by entry, and a section
                               added at the end that holds the full title, the short title and the abstract as the
                               revised manuscript has them (the submitted file has no such section);
  ABSTRACT.txt                 the revised abstract, with its word count on the first line;
  declarations.diff            a unified diff of the submitted file against the revised one;
  declarations_report.txt      one line per entry of the table: applied, or not applied and why.

No text of a declaration is typed here. The entries of the Data Availability statement, old and new, are read from
fields/src/da_entries_from_brief.md, which holds the table of Part 4 of the brief as the adviser wrote it (a line
that says where it comes from, then the nine lines of the brief from "| Entry | Becomes |" on, copied by a logged
command). The title, the short title and the abstract are read from the revised manuscript,
text/manuscript_combined.txt. The words typed here are the heading and the two lines of explanation of the section
that this script adds for the title, the short title and the abstract; they are not text of the paper.

The Census version of the Andrews entry. The brief asks that the entry give the version that
analysis/redteam/revision/rv8_andrews_rebuild.py opened. That script records it in
analysis/redteam/revision/rv8_andrews_rebuild.json (environment.census_version). If the version in the entry of
the table differs, the recorded version is written in its place and the report says so.

Second pass of brief 10A. Three more rows are applied, after the seven of the first brief: they are read from
fields/src/da_entries_from_brief_pass2.md, which holds the table of Part 3 of the second-pass brief, cut from the
pasted brief by a logged command. The first of them rewrites the entry that the first brief said to leave. Two forms
of row are new and are read here: a new entry "after the entry that begins" quoted words, and a change of quoted
words inside a named entry "as revised", where the words must occur exactly once in that entry. The report names the
table of each row.

Fourth pass of brief 10A (2026-12-10). Two more rows are applied, after the ten of the first two tables: they are
read from fields/src/da_entries_from_brief_pass4.md, which holds the table of Part 3 of the fourth-pass brief, cut
from the brief by a logged command. That table has three cells in a row (Passage, Words, Become), and its form of row
is new: quoted words inside a named passage, which must occur exactly once in that passage, become other quoted
words, and the passage is then wrapped as the file wraps it (lines of at most WIDTH characters). Two ways of naming a
passage are read:
  "The sentence at the end of the Deposits block, added by row N of the first table"
        the lines after the last entry of the Deposits block; they must be the text that row N of the first table
        added there;
  "Section N, the paragraph in parentheses that begins" quoted words
        a run of lines without an empty line between them, in the section whose banner begins "SECTION N", whose
        text begins with the quoted words and with "(" and ends with ")"; it must be found exactly once.
If the passage or the words of a row are not found exactly once, no row of that table is applied: the file is left as
the rows of the first two tables leave it, which is the third build, the report says so, and the script ends with
status 1 (stop point 5 of the fourth-pass brief). For each row the report also says whether wrapping the passage as
it stood gives its lines as they stood, which is the test that the wrapping used here is the file's.
What changed in the code for it: TABLES has a third file; read_table reads a table of two or of three cells and
returns the cells of each row; passage_of and apply_passage_row are new; the loop of main hands a row of three cells
to apply_passage_row and does with a row of two cells what it did; the last line printed counts the tables read; the
script ends with a status. Nothing changes for the rows of the first two tables.

Fifth pass of brief 10A (2026-12-13). Five more rows are applied, after the twelve of the first three tables: they
are read from fields/src/da_entries_from_brief_pass5.md, which holds the table of Part 3 of the fifth-pass brief, cut
from the brief by a logged command. Its rows are of the form of the fourth pass (Passage, Words, Become). Four ways
of naming a passage are new and are read here, beside the two of the fourth pass:
  "The sentence at the end of the Deposits block, as row N of the table of the fourth pass left it"
        the lines after the last entry of the Deposits block; they must be the text that the first table added
        there, with the words of row N of the table of the fourth pass changed as that row says;
  "The entry of the Deposits block that begins" quoted words
  "The entry of the list of data sources that begins" quoted words
        an entry (a line that starts with "- " and the lines after it that start with two blanks) whose text begins
        with the quoted words. In the first form it stands in the Deposits block, the lines from the line "Deposits:"
        to the next empty line. In the second it stands outside that block: the file has no line that names a list
        of data sources, so every entry of the file outside the Deposits block is taken, and the report names the
        line that opens the run of lines in which the entry found stands;
  "Section N, the paragraph that begins" quoted words
        in the section whose banner begins "SECTION N", a run of lines without an empty line between them, or such
        a run without its first line when that line ends with a colon (a heading line that stands directly on its
        paragraph), whose text begins with the quoted words and which holds no entry;
  "Section N, the paragraph under the line" quoted words
        in that section, the run of lines without an empty line between them that follows a line which is exactly
        the quoted words, the empty lines between the two skipped; it must hold no entry.
The stop rule is now kept table by table. If the passage or the words of a row of the table of the fifth pass are not
found exactly once, no row of that table is applied: the file is left as the rows of the first three tables leave it,
which is the fourth build, the report says so, and the script ends with status 1 (stop point 5 of the fifth-pass
brief). The rule of the fourth pass stands for its own table.
The width at which a passage is wrapped. The submitted file is not wrapped at one width: it has lines of 77 and of 78
characters, and two passages of this table, the entry of row 3 and the paragraph of row 4, hold a line of 77. Wrapped
at WIDTH they would each have had a line break moved between words that the row does not change. A passage is
therefore wrapped at the width at which it wraps to its own lines as they stood, the nearest to WIDTH (width_of):
WIDTH itself where that gives them, as it does for both rows of the fourth pass and for rows 1, 2 and 5 of this table;
the width of the widest line of the passage where that line is wider than WIDTH; WIDTH, with a word in the report,
where no width gives them. The report line of a row says which.
What changed in the code for it: TABLES has a fourth file; three patterns, the functions deposits_block, section_of,
holds_entry and width_of, and three branches at the end of passage_of are new; wrap takes a width, WIDTH when none is
given; apply_passage_row wraps at the width that width_of gives and says so in its report line when that is not
WIDTH; in main the rows of a table of three cells are closed, and taken back if one of them was not applied, before
the rows of the next table are read (close_table), where they were closed after the last row of all, and the line of
the stop names the table it speaks of and says "the tables before it" where it said "the other tables". Nothing
changes for the rows of the first three tables: with the fourth file left out, the script writes the files of the
fourth build byte for byte.

How an entry is found. In the declarations file an entry is a line that starts with "- " and the lines after it
that start with two blanks. Its text is those lines joined by single blanks. The table names an entry either in
full or by the words it begins and ends with. An entry must be found exactly once as the table quotes it; if it is
not, it is left as it stands and reported (the brief, Part 4 and stop point 4). A new or rewritten entry is wrapped
as the file wraps its entries: lines of at most WIDTH characters, continuation lines indented by two blanks.

Usage (clone root):  .venv/bin/python -I -B docs/submission/plosone/revision/fields/src/build_declarations.py
"""
import difflib
import json
import re
import shutil
import sys
import textwrap

sys.dont_write_bytecode = True
from pathlib import Path

HERE = Path(__file__).resolve().parent          # docs/submission/plosone/revision/fields/src
FIELDS = HERE.parent
REVISION = FIELDS.parent
REPO = REVISION.parents[3]
SUBMITTED = REPO / "docs/declarations.txt"
TABLES = [("the first brief", HERE / "da_entries_from_brief.md"),
          ("the second pass", HERE / "da_entries_from_brief_pass2.md"),
          ("the fourth pass", HERE / "da_entries_from_brief_pass4.md"),
          ("the fifth pass", HERE / "da_entries_from_brief_pass5.md")]
HEADERS = (["Entry", "Becomes"], ["Passage", "Words", "Become"])        # the head rows of the tables of the briefs
MANUSCRIPT = REVISION / "text/manuscript_combined.txt"
RV8 = REPO / "analysis/redteam/revision/rv8_andrews_rebuild.json"
WIDTH = 76

TICK = re.compile(r"`([^`]*)`")
# the forms in which the first cell of a row of the fourth pass names a passage, and the form of the row of the first
# table that the first of them points to
PASSAGE_AFTER_DEPOSITS = re.compile(r"The sentence at the end of the Deposits block, added by row (\d+) of the first table$")
PASSAGE_IN_SECTION = re.compile(r"Section (\d+), the paragraph in parentheses that begins `([^`]*)`$")
ROW_THAT_ADDS_TO_DEPOSITS = "(new sentence, at the end of the Deposits block)"
# the forms that the fifth pass adds: the same lines after a row of a later table changed words in them; an entry named
# by its first words and by where it stands; a paragraph of a section named by its first words or by the line above it
PASSAGE_AFTER_DEPOSITS_AS_LEFT = re.compile(r"The sentence at the end of the Deposits block, as row (\d+) of the table of "
                                            r"(the \w+ pass) left it$")
PASSAGE_ENTRY = re.compile(r"The entry of (the Deposits block|the list of data sources) that begins `([^`]*)`$")
PASSAGE_PARAGRAPH = re.compile(r"Section (\d+), the paragraph (that begins|under the line) `([^`]*)`$")


def read_table(path):
    """The rows of a table of a brief, each as the list of what its cells say: two cells (an entry and what it
    becomes) in the tables of the first brief and of the second pass, three (a passage, words in it and what they
    become) in the tables of the fourth and of the fifth pass. A row must have as many cells as the head row of its
    table."""
    rows, width = [], None
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|") or set(line) <= set("|- "):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
        if cells in HEADERS:
            width = len(cells)
            continue
        if len(cells) != width:
            sys.exit("build_declarations: a row of the table in %s does not have the %s cells of its head row: %r"
                     % (path.name, width, line[:80]))
        rows.append(cells)
    return rows


def entries_of(lines):
    """Each entry of the file as (first line index, index after its last line, text joined by blanks)."""
    out, i = [], 0
    while i < len(lines):
        if lines[i].startswith("- "):
            j = i + 1
            while j < len(lines) and lines[j].startswith("  ") and lines[j].strip():
                j += 1
            out.append((i, j, " ".join([lines[i]] + [x.strip() for x in lines[i + 1:j]])))
            i = j
        else:
            i += 1
    return out


def wrap(text, width=WIDTH):
    return textwrap.fill(text, width=width, subsequent_indent="  " if text.startswith("- ") else "",
                         break_long_words=False, break_on_hyphens=False).split("\n")


def width_of(text, stood):
    """The width at which a passage wraps to its own lines as they stood, the nearest to WIDTH: WIDTH itself if it
    does; if not, the width of its widest line when that line is wider than WIDTH, or else the largest width below
    WIDTH, down to its widest line, at which it does. None if no width gives the lines as they stood."""
    widest = max(len(x) for x in stood)
    for width in [WIDTH] + ([widest] if widest > WIDTH else list(range(WIDTH - 1, widest - 1, -1))):
        if wrap(text, width) == stood:
            return width
    return None


def find(lines, first_cell):
    """The entries that the first cell of a row names. Returns (how it names them, list of matches)."""
    ticks = TICK.findall(first_cell)
    entries = entries_of(lines)
    if first_cell.startswith("`") and first_cell.endswith("`") and len(ticks) == 1:
        return "in full", [e for e in entries if e[2] == ticks[0]]
    if "begins" in first_cell and "ends" in first_cell and len(ticks) == 2:
        return "by its first and last words", [e for e in entries if e[2].startswith(ticks[0]) and e[2].endswith(ticks[1])]
    if "begins" in first_cell and len(ticks) == 1:
        return "by its first words", [e for e in entries if e[2].startswith(ticks[0])]
    return None, []


def deposits_block(lines):
    """The Deposits block, the lines from the line 'Deposits:' to the next empty line: (index of that line, index
    after the last line of the block, index after the last line of its last entry), or a sentence that says why the
    block is not found."""
    starts = [i for i, x in enumerate(lines) if x == "Deposits:"]
    if len(starts) != 1:
        return "the line 'Deposits:' is found %d times" % len(starts)
    end = starts[0] + 1
    while end < len(lines) and lines[end].strip():
        end += 1
    inside = [e for e in entries_of(lines) if starts[0] < e[0] < end]
    return starts[0], end, (inside[-1][1] if inside else starts[0] + 1)


def section_of(lines, number):
    """The section whose banner begins 'SECTION <number>': (index of the banner line, index of the first line under
    the rule below the banner, index of the rule above the next banner or the length of the file), or a sentence that
    says why the section is not found."""
    rule = [len(x) > 3 and set(x) == {"="} for x in lines]
    banners = [i for i in range(1, len(lines) - 1) if rule[i - 1] and rule[i + 1] and lines[i].startswith("SECTION ")]
    mine = [i for i in banners if lines[i].split()[1] == number]
    if len(mine) != 1:
        return "%d banner lines begin 'SECTION %s'" % (len(mine), number)
    later = [i for i in banners if i > mine[0]]
    return mine[0], mine[0] + 2, (later[0] - 1 if later else len(lines))


def holds_entry(lines, a, b):
    """Whether a line of an entry (it starts with '- ' or with two blanks) stands among lines a to b."""
    return any(x.startswith("- ") or x.startswith("  ") for x in lines[a:b])


def passage_of(lines, cell, rows):
    """The passage that the first cell of a row of the fourth or of the fifth pass names, in the file as it stands now.

    Returns (how the cell names it, the list of (first line index, index after the last line) of every run of lines
    that it names): the passage is found exactly once when the list has one member. Returns (None, why) when the cell
    is not in a form read here, or when what it points to is not there.
    """
    by_row = PASSAGE_AFTER_DEPOSITS.match(cell)
    if by_row:
        starts = [i for i, x in enumerate(lines) if x == "Deposits:"]
        if len(starts) != 1:
            return None, "the line 'Deposits:' is found %d times" % len(starts)
        end = starts[0] + 1
        while end < len(lines) and lines[end].strip():
            end += 1
        inside = [e for e in entries_of(lines) if starts[0] < e[0] < end]
        a = inside[-1][1] if inside else starts[0] + 1
        named = [cells for which, n, cells in rows if which == TABLES[0][0] and n == int(by_row.group(1))]
        added = TICK.findall(named[0][1]) if len(named) == 1 and named[0][0].startswith(ROW_THAT_ADDS_TO_DEPOSITS) else []
        if len(added) != 1:
            return None, ("row %s of the table of %s is not a row that adds one text at the end of the Deposits block"
                          % (by_row.group(1), TABLES[0][0]))
        if " ".join(x.strip() for x in lines[a:end]) != added[0]:
            return None, ("the lines after the last entry of the Deposits block are not the text that row %s of the "
                          "table of %s added" % (by_row.group(1), TABLES[0][0]))
        return ("the %d lines after the last entry of the Deposits block, which are the text that row %s of the table "
                "of %s added" % (end - a, by_row.group(1), TABLES[0][0])), [(a, end)]
    in_section = PASSAGE_IN_SECTION.match(cell)
    if in_section:
        rule = [len(x) > 3 and set(x) == {"="} for x in lines]
        banners = [i for i in range(1, len(lines) - 1) if rule[i - 1] and rule[i + 1] and lines[i].startswith("SECTION ")]
        mine = [i for i in banners if lines[i].split()[1] == in_section.group(1)]
        if len(mine) != 1:
            return None, "%d banner lines begin 'SECTION %s'" % (len(mine), in_section.group(1))
        later = [i for i in banners if i > mine[0]]
        stop = later[0] - 1 if later else len(lines)
        found, i = [], mine[0] + 2
        while i < stop:
            if not lines[i].strip():
                i += 1
                continue
            j = i
            while j < stop and lines[j].strip():
                j += 1
            text = " ".join(x.strip() for x in lines[i:j])
            if text.startswith(in_section.group(2)) and text.startswith("(") and text.endswith(")"):
                found.append((i, j))
            i = j
        return ("a paragraph of section %s (%r), between '(' and ')', that begins %r"
                % (in_section.group(1), lines[mine[0]], in_section.group(2))), found
    as_left = PASSAGE_AFTER_DEPOSITS_AS_LEFT.match(cell)
    if as_left:
        # fifth pass: the lines after the last entry of the Deposits block, after a row of a table of three cells
        # changed words in the text that the first table added there
        block = deposits_block(lines)
        if isinstance(block, str):
            return None, block
        _, end, a = block
        named = [cells for which, n, cells in rows if which == as_left.group(2) and n == int(as_left.group(1))]
        back = PASSAGE_AFTER_DEPOSITS.match(named[0][0]) if len(named) == 1 and len(named[0]) == 3 else None
        if back is None:
            return None, ("row %s of the table of %s is not a row that changes words in the text at the end of the "
                          "Deposits block" % (as_left.group(1), as_left.group(2)))
        first = [cells for which, n, cells in rows if which == TABLES[0][0] and n == int(back.group(1))]
        added = TICK.findall(first[0][1]) if len(first) == 1 and first[0][0].startswith(ROW_THAT_ADDS_TO_DEPOSITS) else []
        was, now = TICK.findall(named[0][1]), TICK.findall(named[0][2])
        if len(added) != 1 or len(was) != 1 or len(now) != 1 or added[0].count(was[0]) != 1:
            return None, ("row %s of the table of %s does not change, once, words of the one text that row %s of the "
                          "table of %s added at the end of the Deposits block"
                          % (as_left.group(1), as_left.group(2), back.group(1), TABLES[0][0]))
        if " ".join(x.strip() for x in lines[a:end]) != added[0].replace(was[0], now[0]):
            return None, ("the lines after the last entry of the Deposits block are not the text that row %s of the "
                          "table of %s added, as row %s of the table of %s left it"
                          % (back.group(1), TABLES[0][0], as_left.group(1), as_left.group(2)))
        return ("the %d lines after the last entry of the Deposits block, which are the text that row %s of the table "
                "of %s added, as row %s of the table of %s left it"
                % (end - a, back.group(1), TABLES[0][0], as_left.group(1), as_left.group(2))), [(a, end)]
    entry = PASSAGE_ENTRY.match(cell)
    if entry:
        # fifth pass: an entry named by its first words, in the Deposits block or outside it
        block = deposits_block(lines)
        if isinstance(block, str):
            return None, block
        start, end, _ = block
        in_block = entry.group(1) == "the Deposits block"
        found = [(e[0], e[1]) for e in entries_of(lines)
                 if e[2].startswith(entry.group(2)) and (start < e[0] < end) == in_block]
        under = ""
        if len(found) == 1 and not in_block:
            k = found[0][0]
            while k > 0 and lines[k - 1].strip():
                k -= 1
            under = ", in the run of lines that the line %r opens" % lines[k]
        return ("an entry %s that begins %r%s" % ("of the Deposits block" if in_block else "outside the Deposits block",
                                                  entry.group(2), under)), found
    paragraph = PASSAGE_PARAGRAPH.match(cell)
    if paragraph:
        # fifth pass: a paragraph of a section, named by its first words or by the line under which it stands
        section = section_of(lines, paragraph.group(1))
        if isinstance(section, str):
            return None, section
        banner, top, stop = section
        found = []
        if paragraph.group(2) == "that begins":
            i = top
            while i < stop:
                if not lines[i].strip():
                    i += 1
                    continue
                j = i
                while j < stop and lines[j].strip():
                    j += 1
                # the run, and the run without a first line that ends with a colon (a heading on its paragraph)
                for a in [i] + ([i + 1] if lines[i].endswith(":") and j - i > 1 else []):
                    if (" ".join(x.strip() for x in lines[a:j]).startswith(paragraph.group(3))
                            and not holds_entry(lines, a, j)):
                        found.append((a, j))
                i = j
            return ("a paragraph of section %s (%r) that begins %r"
                    % (paragraph.group(1), lines[banner], paragraph.group(3))), found
        for head in [i for i in range(top, stop) if lines[i] == paragraph.group(3)]:
            a = head + 1
            while a < stop and not lines[a].strip():
                a += 1
            b = a
            while b < stop and lines[b].strip():
                b += 1
            if b > a and not holds_entry(lines, a, b):
                found.append((a, b))
        return ("the paragraph of section %s (%r) under the line %r"
                % (paragraph.group(1), lines[banner], paragraph.group(3))), found
    return None, "the first cell is not in a form this script reads"


def apply_passage_row(lines, label, cells, rows, report):
    """A row of the fourth or of the fifth pass: quoted words, found exactly once in the passage that the first cell
    names, become other quoted words, and the passage is wrapped again. Changes lines in place; returns whether it was
    applied."""
    passage, words, become = cells
    old_words, new_words = TICK.findall(words), TICK.findall(become)
    if len(old_words) != 1 or words != "`%s`" % old_words[0] or len(new_words) != 1 or become != "`%s`" % new_words[0]:
        report.append("NOT APPLIED  %s: the second or the third cell is not one quoted text" % label)
        return False
    how, hits = passage_of(lines, passage, rows)
    if how is None:
        report.append("NOT APPLIED  %s: %s" % (label, hits))
        return False
    if len(hits) != 1:
        report.append("NOT APPLIED  %s: the passage is found %d times, not once" % (label, len(hits)))
        return False
    a, b = hits[0]
    old = " ".join(x.strip() for x in lines[a:b])
    if old.count(old_words[0]) != 1:
        report.append("NOT APPLIED  %s: the words occur %d times in the passage, not once"
                      % (label, old.count(old_words[0])))
        return False
    width = width_of(old, lines[a:b])
    if width == WIDTH:
        as_it_stood = "True"
    elif width is None:
        as_it_stood = "False at every width tried, and it is wrapped at %d" % WIDTH
    else:
        as_it_stood = ("False at %d and True at %d, %s, at which it is wrapped"
                       % (WIDTH, width, "the width of its widest line" if width > WIDTH
                          else "the largest width below that at which it does"))
    block = wrap(old.replace(old_words[0], new_words[0]), width or WIDTH)
    lines[a:b] = block
    report.append("applied      %s: the passage is %s, found once (lines %d to %d of the file as the rows before leave "
                  "it); the words occur once in it; %d lines became %d; wrapping the passage as it stood gives its lines "
                  "as they stood: %s" % (label, how, a + 1, b, b - a, len(block), as_it_stood))
    return True


def main():
    raw = SUBMITTED.read_bytes()
    shutil.copyfile(SUBMITTED, FIELDS / "declarations_submitted.txt")
    if (FIELDS / "declarations_submitted.txt").read_bytes() != raw:
        sys.exit("build_declarations: the copy of the submitted file differs from it")
    text = raw.decode("utf-8")
    lines = text.split("\n")
    report = []

    rows = [(which, n, cells) for which, path in TABLES for n, cells in enumerate(read_table(path), 1)]
    opened = json.loads(RV8.read_text(encoding="utf-8"))["environment"]["census_version"]
    # fourth and fifth pass: the table of three cells whose rows are being read, the file before its first row, the
    # report lines of its rows, and the tables of which a row was not applied
    open_table, before_passages, passage_reports, stopped = None, None, [], []

    def close_table():
        """The rows of a table of three cells are read to the end: if one of them was not applied, none is (stop
        point 5 of the brief of its pass), and the lines are again what they were before its first row."""
        nonlocal open_table, before_passages, passage_reports
        if open_table is None:
            return
        if any(r.startswith("NOT APPLIED") for r in passage_reports):
            lines[:] = before_passages
            passage_reports = [r.replace("applied     ", "TAKEN BACK  ", 1) if r.startswith("applied") else r
                               for r in passage_reports]
            passage_reports.append("STOP POINT 5 a row of the table of %s was not found exactly once: no row of that "
                                   "table is applied, and the file is left as the rows of the tables before it leave it"
                                   % open_table)
            stopped.append(open_table)
        report.extend(passage_reports)
        open_table, before_passages, passage_reports = None, None, []

    for which, n, cells in rows:
        if which != open_table:
            close_table()
        if len(cells) == 3:
            # fourth and fifth pass: words inside a named passage (these tables come after those of two cells)
            if open_table is None:
                open_table, before_passages = which, list(lines)
            passage = cells[0]
            label = "row %d of the table of %s (%s)" % (n, which, passage if len(passage) < 90 else passage[:87] + "...")
            apply_passage_row(lines, label, cells, rows, passage_reports)
            continue
        first, second = cells
        new = TICK.findall(second)
        if "Andrews" in first and len(new) == 1:
            stated = re.findall(r"version (\d{4}-\d{2}-\d{2})", new[0])
            if stated == [opened]:
                report.append("checked      the Census version of the Andrews entry (%s) is the version that "
                              "rv8_andrews_rebuild.py opened, as its result file records it" % opened)
            elif len(stated) == 1:
                new = [new[0].replace(stated[0], opened)]
                second = "`%s`" % new[0]
                report.append("CHANGED      the Andrews entry of the table gives Census version %s; the script "
                              "opened %s, which is written in its place" % (stated[0], opened))
            else:
                report.append("NOT CHECKED  the Andrews entry of the table does not name one Census version")
        label = "row %d of the table of %s (%s)" % (n, which, first if len(first) < 90 else first[:87] + "...")
        after_words = re.match(r"\(new entry, after the entry that begins `([^`]*)`\)$", first)
        if after_words:
            # second pass: the entry, as the file stands now, that begins with the quoted words
            named = [e for e in entries_of(lines) if e[2].startswith(after_words.group(1))]
            if len(named) != 1 or len(new) != 1 or second != "`%s`" % new[0]:
                report.append("NOT APPLIED  %s: %d entries begin %r; the entry is not inserted"
                              % (label, len(named), after_words.group(1)))
                continue
            block = wrap(new[0])
            lines[named[0][1]:named[0][1]] = block
            report.append("applied      %s: one entry of %d lines inserted after the entry that begins %r"
                          % (label, len(block), after_words.group(1)))
            continue
        inside = re.match(r"In the (\S+) entry as revised, the words `([^`]*)`$", first)
        if inside:
            # second pass: quoted words inside the entry, as the file stands now, that begins with the named word
            named = [e for e in entries_of(lines) if e[2].startswith("- " + inside.group(1))]
            if len(named) != 1 or len(new) != 1 or second != "`%s`" % new[0]:
                report.append("NOT APPLIED  %s: %d entries begin '- %s'; the entry is left as it stands"
                              % (label, len(named), inside.group(1)))
                continue
            a, b, old = named[0]
            if old.count(inside.group(2)) != 1:
                report.append("NOT APPLIED  %s: the words occur %d times in the entry, not once; the entry is left "
                              "as it stands" % (label, old.count(inside.group(2))))
                continue
            block = wrap(old.replace(inside.group(2), new[0]))
            lines[a:b] = block
            report.append("applied      %s: the words found once in the entry that begins '- %s'; %d lines became %d"
                          % (label, inside.group(1), b - a, len(block)))
            continue
        after = re.match(r"\(new entry, after the (\S+) entry\)$", first)
        if after:
            # the entry, as the file stands now, that begins with the word the cell names
            named = [e for e in entries_of(lines) if e[2].startswith("- " + after.group(1))]
            if len(named) != 1 or len(new) != 1:
                report.append("NOT APPLIED  %s: %d entries begin '- %s'" % (label, len(named), after.group(1)))
                continue
            block = wrap(new[0])
            lines[named[0][1]:named[0][1]] = block
            report.append("applied      %s: one entry of %d lines inserted after the entry that begins '- %s'"
                          % (label, len(block), after.group(1)))
            continue
        if first.startswith("(new sentence, at the end of the Deposits block)"):
            starts = [i for i, x in enumerate(lines) if x == "Deposits:"]
            if len(starts) != 1 or len(new) != 1:
                report.append("NOT APPLIED  %s: the line 'Deposits:' is found %d times" % (label, len(starts)))
                continue
            end = starts[0] + 1
            while end < len(lines) and lines[end].strip():
                end += 1
            block = wrap(new[0])
            lines[end:end] = block
            report.append("applied      %s: %d lines added after the last entry of the Deposits block" % (label, len(block)))
            continue
        how, hits = find(lines, first)
        if how is None:
            report.append("NOT APPLIED  %s: the first cell is not in a form this script reads" % label)
            continue
        if len(hits) != 1:
            report.append("NOT APPLIED  %s: named %s, found %d times; the entry is left as it stands" % (label, how, len(hits)))
            continue
        a, b, old = hits[0]
        if second.startswith("Do not rewrite it."):
            report.append("left         %s: found once (lines %d to %d of the submitted file); the brief says not to "
                          "rewrite it" % (label, a + 1, b))
            continue
        if second == "Removed.":
            block = []
        elif new and (second == "`%s`" % new[0] or second.startswith("Two entries:")):
            block = [x for entry in new for x in wrap(entry)]
        else:
            report.append("NOT APPLIED  %s: the second cell is not in a form this script reads" % label)
            continue
        lines[a:b] = block
        report.append("applied      %s: named %s, found once; %d lines became %d (%s)"
                      % (label, how, b - a, len(block),
                         "removed" if not block else "%d entr%s" % (len(new), "y" if len(new) == 1 else "ies")))

    # ---- the last table of three cells: if a row of it was not applied, none is (stop point 5 of its brief) ----
    close_table()

    # ---- title, short title and abstract, from the revised manuscript --------------------------------------
    fields = read_title_fields()
    words = len(fields["abstract"].split())
    section = ["", "=" * 64, "SECTION 8 — TITLE, SHORT TITLE AND ABSTRACT (as the revised manuscript has them)", "=" * 64, "",
               "(Read by script from docs/submission/plosone/revision/text/manuscript_combined.txt. The submitted",
               "declarations file has no such section. Each field is on one unwrapped line.)", "",
               "Full title", "", fields["title"], "", "Short title", "", fields["short_title"], "",
               "Abstract (%d words)" % words, "", fields["abstract"], ""]
    while lines and lines[-1] == "":
        lines.pop()
    lines.extend(section)
    revised = "\n".join(lines)
    (FIELDS / "declarations_revised.txt").write_text(revised, encoding="utf-8")
    (FIELDS / "ABSTRACT.txt").write_text("Abstract of the revised manuscript: %d words (counted as blank-separated "
                                         "words).\n\n%s\n" % (words, fields["abstract"]), encoding="utf-8")
    diff = difflib.unified_diff(text.splitlines(keepends=True), revised.splitlines(keepends=True),
                                "docs/declarations.txt (submitted)", "fields/declarations_revised.txt", n=2)
    (FIELDS / "declarations.diff").write_text("".join(diff), encoding="utf-8")
    report.append("added        section 8 at the end: full title (%d characters), short title (%d characters) and "
                  "abstract (%d words), read from the revised manuscript" % (len(fields["title"]),
                                                                               len(fields["short_title"]), words))
    (FIELDS / "declarations_report.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))
    print("rows of the %d tables: %d (%s); applied %d; left as the first brief says %d; NOT APPLIED %d"
          % (len(TABLES), len(rows),
             ", ".join("%s %d" % (which, sum(1 for r in rows if r[0] == which)) for which, _ in TABLES),
             sum(r.startswith("applied") for r in report), sum(r.startswith("left") for r in report),
             sum(r.startswith("NOT APPLIED") for r in report)))
    return 1 if stopped else 0


def read_title_fields():
    """The full title, the short title and the abstract of the revised manuscript.

    The title section and the abstract are found by the banner lines of the text file (a line of the section's
    name between two lines of '='). The full title is the first line of the title section, the short title the
    line that begins "Short title:", and the abstract every paragraph of the abstract section, joined by a blank,
    without the line of keywords (the line that begins "Keywords:"), which is a field of its own.
    """
    src = MANUSCRIPT.read_text(encoding="utf-8").split("\n")
    rule = "=" * 72
    banners = [i for i in range(1, len(src) - 1) if src[i - 1] == rule and src[i + 1] == rule]
    names = [src[i] for i in banners]

    def body(name):
        hits = [k for k, x in enumerate(names) if x.lower() == name]
        if len(hits) != 1:
            sys.exit("build_declarations: the banner %r is found %d times in the revised manuscript" % (name, len(hits)))
        k = hits[0]
        end = banners[k + 1] - 1 if k + 1 < len(banners) else len(src)
        return [x for x in src[banners[k] + 2:end] if x.strip()]

    title_lines = body("title")
    short = [x for x in title_lines if x.startswith("Short title:")]
    if len(short) != 1:
        sys.exit("build_declarations: %d lines of the title section begin 'Short title:'" % len(short))
    abstract = [x for x in body("abstract") if not x.startswith("Keywords:")]
    return {"title": title_lines[0], "short_title": short[0][len("Short title:"):].strip(),
            "abstract": " ".join(abstract)}


if __name__ == "__main__":
    sys.exit(main())
