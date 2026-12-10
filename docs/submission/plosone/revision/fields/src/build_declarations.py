"""build_declarations.py: the fields of the submission system for the review copy (brief 10A, Part 4; second
pass, Part 3; fourth pass, Part 3).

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
          ("the fourth pass", HERE / "da_entries_from_brief_pass4.md")]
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


def read_table(path):
    """The rows of a table of a brief, each as the list of what its cells say: two cells (an entry and what it
    becomes) in the tables of the first brief and of the second pass, three (a passage, words in it and what they
    become) in the table of the fourth pass. A row must have as many cells as the head row of its table."""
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


def wrap(text):
    return textwrap.fill(text, width=WIDTH, subsequent_indent="  " if text.startswith("- ") else "",
                         break_long_words=False, break_on_hyphens=False).split("\n")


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


def passage_of(lines, cell, rows):
    """The passage that the first cell of a row of the fourth pass names, in the file as it stands now.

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
    return None, "the first cell is not in a form this script reads"


def apply_passage_row(lines, label, cells, rows, report):
    """A row of the fourth pass: quoted words, found exactly once in the passage that the first cell names, become
    other quoted words, and the passage is wrapped again. Changes lines in place; returns whether it was applied."""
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
    as_it_stood = wrap(old) == lines[a:b]
    block = wrap(old.replace(old_words[0], new_words[0]))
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
    before_passages, passage_reports = None, []      # fourth pass: the file before its rows, and their report lines
    for which, n, cells in rows:
        if len(cells) == 3:
            # fourth pass: words inside a named passage (these rows come last, after those of the first two tables)
            if before_passages is None:
                before_passages = list(lines)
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

    # ---- fourth pass: if a row of its table was not applied, none is (stop point 5 of the fourth-pass brief) ----
    stopped = any(r.startswith("NOT APPLIED") for r in passage_reports)
    if stopped:
        lines[:] = before_passages
        passage_reports = [r.replace("applied     ", "TAKEN BACK  ", 1) if r.startswith("applied") else r
                           for r in passage_reports]
        passage_reports.append("STOP POINT 5 a row of the table of %s was not found exactly once: no row of that table "
                               "is applied, and the file is left as the rows of the other tables leave it"
                               % TABLES[-1][0])
    report.extend(passage_reports)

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
