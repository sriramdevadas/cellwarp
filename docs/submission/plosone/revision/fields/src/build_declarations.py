"""build_declarations.py: the fields of the submission system for the review copy (brief 10A, Part 4; second
pass, Part 3).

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
          ("the second pass", HERE / "da_entries_from_brief_pass2.md")]
MANUSCRIPT = REVISION / "text/manuscript_combined.txt"
RV8 = REPO / "analysis/redteam/revision/rv8_andrews_rebuild.json"
WIDTH = 76

TICK = re.compile(r"`([^`]*)`")


def read_table(path):
    """The rows of a table of the brief as (what the first cell says, what the second cell says)."""
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|") or set(line) <= set("|- "):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
        if len(cells) != 2:
            sys.exit("build_declarations: a row of the table does not have two cells: %r" % line[:80])
        if cells == ["Entry", "Becomes"]:
            continue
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


def main():
    raw = SUBMITTED.read_bytes()
    shutil.copyfile(SUBMITTED, FIELDS / "declarations_submitted.txt")
    if (FIELDS / "declarations_submitted.txt").read_bytes() != raw:
        sys.exit("build_declarations: the copy of the submitted file differs from it")
    text = raw.decode("utf-8")
    lines = text.split("\n")
    report = []

    rows = [(which, n, first, second) for which, path in TABLES
            for n, (first, second) in enumerate(read_table(path), 1)]
    opened = json.loads(RV8.read_text(encoding="utf-8"))["environment"]["census_version"]
    for which, n, first, second in rows:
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
    print("rows of the two tables: %d (%s); applied %d; left as the first brief says %d; NOT APPLIED %d"
          % (len(rows), ", ".join("%s %d" % (which, sum(1 for r in rows if r[0] == which)) for which, _ in TABLES),
             sum(r.startswith("applied") for r in report), sum(r.startswith("left") for r in report),
             sum(r.startswith("NOT APPLIED") for r in report)))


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
    main()
