#!/usr/bin/env python3
"""Brief 10B, Step 4: gate 1 follows the paper.

Applies the reading of the 232 checks of reproduce/validate.py to the file as it stood
at the tip before Step 4 (commit c1678a3) and writes
analysis/redteam/revision/validate_checks_after_promotion.csv.

Inputs, all tracked:
  brief10b_step4_readings.json   the reading by hand, one entry for each check that the
                                 lookup left without a class and for each check that
                                 is changed or whose reference text is corrected
  promotion_validate_checks.csv  the lookup's table of the 232 checks (its classes)
  the promoted paper             the three texts, the supporting tables named in
                                 docs/submission/plosone/promotion_map.csv, and
                                 revision/figures/figure_values.json for what a figure
                                 draws
  the result files               whatever a check reads, before and after

The script types no value. For a check that changes, the value of the file and field it
reads from now on is held against every place of the revised paper that the reading
names: it has to round to the number printed there, at the digits printed there
(Step 4.7 of the brief). Where it does, the expected value is written as the number that
one of those places prints, the place that the reading names (rule 2 of the plan block:
a value that a tracked result file holds and that the revised paper prints). Where it
does not, the check is left as it was and listed. One check takes the whole number of
the file instead, because the paper prints its complement (check 164).

Since the closing step of brief 10B (2026-12-14) the readings of 18 checks follow the
adviser's rulings on gate 1, the amendment to the plan block of brief 10B. Such a reading
names the point of the amendment (ruling). For a check that is pointed at the file of a
recomputation, the reading gives the expectation in the words of the table of the brief
of the closing step and the value that the field must hold (to.ruled, both taken from
the brief by a pattern and not typed). The script holds the field against that value. An
expectation marked "as now" stands only if it is the one the check has; otherwise the
ruled expected value and tolerance are written. Where the reading also names a place of
the paper (to.as_printed), the ruled value has to be the number printed there, to which
the field rounds, and where it names a figure (to.drawn), the record of the figure has to
name the file and field. A label is changed by to.name. A check that the revised paper
no longer reports and whose file was not superseded keeps file, field and expected
value and gets a sentence in front of its reference text (ref_prefix).

  --report   build everything in memory, print what would be done; write nothing
  --apply    write reproduce/validate.py and the table
  --check    build everything again and compare it with reproduce/validate.py and the
             table on disk; write nothing, exit 1 on any difference

Run from the root of the repository:
  .venv/bin/python -I -B analysis/redteam/revision/brief10b_step4_apply.py --check
"""
import argparse
import ast
import csv
import io
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
BASE_COMMIT = "c1678a3"        # the tip before Step 4: Step 3 of brief 10B
SUBMITTED_COMMIT = "4b2d14b"   # the canonical texts as submitted
VALIDATE = "reproduce/validate.py"
READINGS = HERE / "brief10b_step4_readings.json"
LOOKUP = HERE / "promotion_validate_checks.csv"
TABLE = HERE / "validate_checks_after_promotion.csv"
TEXTS = {
    "MS": "docs/submission/plosone/manuscript_combined.txt",
    "S1": "docs/submission/plosone/S1_Text.txt",
    "S2": "docs/submission/plosone/S2_Text.txt",
}
PROMOTION_MAP = "docs/submission/plosone/promotion_map.csv"
FIGURE_VALUES = "docs/submission/plosone/revision/figures/figure_values.json"

CLASSES = ("stands", "value changed", "superseded", "not settled")
# The closing step of brief 10B: the classes that a ruling gives, and the words in which
# the table of its brief gives an expectation.
RULED_CLASSES = ("value changed", "no longer reported")
RULED = re.compile(r"(?:below (?P<below>\d+(?:\.\d+)?)|(?P<exp>-?\d+(?:\.\d+)?), tolerance (?P<tol>\d+(?:\.\d+)?))(?P<now>, as now)?")

# Part C of the lookup (PROMOTION_LOOKUP.md, the table after line 367): the pointers of
# validate.py into the paper that do not stand as written. Those corrected must be gone
# from the file; those left are named in the readings with the reason.
POINTERS_CORRECTED = [
    "Fig 7A", "Results section 8", "Table 1 T", "S9 Table", "Methods (mouse-lemur extension)",
    "Methods §Mechanistic null tests", "a few hundred to over 100,000 cells each",
    "(95% CI width <= 10)", "sit 0.382 to 0.474 above theirs",
]
# The same part, line 392: the 11 numbers that reference texts quote and that the
# submitted texts print and the revised texts do not.
NUMBERS_NO_LONGER_PRINTED = [
    (68, "0.544"), (113, "0.0035"), (115, "0.0088"), (123, "0.446"), (163, "0.003"),
    (212, "0.382"), (212, "0.474"), (214, "0.382"), (214, "0.474"), (216, "0.382"), (216, "0.474"),
]

NUM = re.compile(r"[+\-−]?\d[\d,]*(?:\.\d+)?(?:[eE][+\-−]?\d+)?")

errors = []      # anything that stops the script from writing


def err(msg):
    errors.append(msg)


def git_show(commit, path):
    r = subprocess.run(["git", "show", f"{commit}:{path}"], cwd=ROOT, capture_output=True)
    if r.returncode != 0:
        sys.exit(f"git show {commit}:{path} failed: {r.stderr.decode('utf-8', 'replace')[:300]}")
    return r.stdout.decode("utf-8")


# ---------------------------------------------------------------- the checks as source
class Source:
    def __init__(self, text):
        self.text = text
        self.lines = text.split("\n")
        self.starts = []
        pos = 0
        for line in self.lines:
            self.starts.append(pos)
            pos += len(line) + 1

    def off(self, lineno, bytecol):
        """Character offset of a position that ast gives as line and UTF-8 byte column."""
        line = self.lines[lineno - 1]
        return self.starts[lineno - 1] + len(line.encode("utf-8")[:bytecol].decode("utf-8"))


def check_nodes(text):
    tree = ast.parse(text)
    node = None
    for n in tree.body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "CHECKS":
            node = n.value
    if node is None:
        sys.exit("no CHECKS list in the source")
    return node.elts


def str_literal(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def wrapped_literal(key, text, indent=8, width=90):
    """A string as adjacent double-quoted literals, in the style of the file."""
    if "\n" in text or "  " in text:
        sys.exit(f"reference text with a line break or a double space: {text[:60]}")
    first = " " * indent + f'"{key}": '
    budget = width - len(first) - 2
    pieces, cur = [], ""
    for word in text.split(" "):
        cand = f"{cur} {word}" if cur else word
        if cur and len(cand) > budget:
            pieces.append(cur + " ")
            cur = word
        else:
            cur = cand
    pieces.append(cur)
    assert "".join(pieces) == text
    return ("\n" + " " * len(first)).join(str_literal(p) for p in pieces)


# ---------------------------------------------------------------- values of result files
_json = {}


def load_json(path):
    if path not in _json:
        with open(ROOT / path, encoding="utf-8") as fh:
            _json[path] = json.load(fh)
    return _json[path]


def resolve(data, key_path):
    value = data
    for part in key_path.split("."):
        if isinstance(value, dict):
            value = value[part]
        elif isinstance(value, list):
            value = value[int(part)]
        else:
            raise KeyError(f"cannot navigate into {type(value).__name__} with '{part}'")
    return value


def value_of(check):
    """(raw value as stored, float as validate.py reads it); the same steps as load_value."""
    data = load_json(check["file"])
    if check.get("compute") == "obs_null":
        v = float(resolve(data, check["key_distance"])) / float(resolve(data, check["key_null_median"]))
        return v, v
    raw = resolve(data, check["key"])
    return raw, float(raw)


def field_of(check):
    if check.get("compute") == "obs_null":
        return f"{check['key_distance']} / {check['key_null_median']} (the first divided by the second)"
    return check["key"]


def condition(check, x):
    if "expected_below" in check:
        return x < check["expected_below"]
    if "expected_in_range" in check:
        low, high = check["expected_in_range"]
        return low <= x <= high
    return abs(x - check["expected"]) <= check["tolerance"]


def expects(check):
    if "expected_below" in check:
        return f"below {check['expected_below']!r}"
    if "expected_in_range" in check:
        low, high = check["expected_in_range"]
        return f"in the range [{low!r}, {high!r}]"
    return f"{check['expected']!r}, tolerance {check['tolerance']!r}"


# ---------------------------------------------------------------- the promoted paper
texts = {k: (ROOT / p).read_text(encoding="utf-8").split("\n") for k, p in TEXTS.items()}
_submitted = {}


def submitted_text(tag):
    if tag not in _submitted:
        _submitted[tag] = git_show(SUBMITTED_COMMIT, TEXTS[tag])
    return _submitted[tag]


def bounded(p):
    pat = re.escape(p)
    if p[:1].isdigit():
        pat = r"(?<![\d.,])" + pat
    if p[-1:].isdigit():
        pat = pat + r"(?!\d)(?!\.\d)(?!,\d)"
    return re.compile(pat)


def lines_with(tag, p, anchor=None):
    rx = bounded(p)
    out = []
    for i, line in enumerate(texts[tag], 1):
        if rx.search(line) and (anchor is None or anchor in line):
            out.append(i)
    return out


def token_of(p, nth=1):
    """The nth number of a printed string, and whether a percent sign follows it."""
    found = list(NUM.finditer(p))
    if len(found) < nth:
        return None, False
    m = found[nth - 1]
    tok = m.group(0).rstrip(",")
    pct = p[m.start() + len(tok):m.start() + len(tok) + 1] == "%"
    return tok, pct


def as_float(tok):
    return float(tok.replace(",", "").replace("−", "-").replace("+", ""))


def fmt_pair(v, tok):
    t = tok.replace(",", "").replace("−", "-").replace("+", "").lower()
    if "e" in t:
        mant = t.split("e")[0]
        nd = len(mant.split(".")[1]) if "." in mant else 0
        return "%.*e" % (nd, v), "%.*e" % (nd, float(t))
    nd = len(t.split(".")[1]) if "." in t else 0
    return "%.*f" % (nd, v), "%.*f" % (nd, float(t))


def rounds_to(v, tok, pct=False):
    a, b = fmt_pair(v, tok)
    if a == b:
        return True
    if pct:
        a, b = fmt_pair(v * 100, tok)
        return a == b
    return False


_tables = {}


def promoted_tables():
    if not _tables:
        with open(ROOT / PROMOTION_MAP, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["kind"] == "table":
                    _tables[r["item"]] = r["canonical_path"]
    return _tables


_sheets = {}


def sheets_of(item):
    """[(sheet title, rows as lists of strings)] of a promoted supporting table."""
    if item not in _sheets:
        path = ROOT / promoted_tables()[item]
        if path.suffix == ".xlsx":
            import openpyxl
            wb = openpyxl.load_workbook(path, data_only=True)
            _sheets[item] = [(ws.title, [["" if c is None else str(c) for c in row]
                                         for row in ws.iter_rows(values_only=True)]) for ws in wb.worksheets]
        else:
            with open(path, newline="", encoding="utf-8") as fh:
                _sheets[item] = [("", list(csv.reader(fh)))]
    return _sheets[item]


def s13_row(test):
    for title, rows in sheets_of("S13 Table"):
        head = rows[0]
        for r in rows[1:]:
            if r and r[0] == test:
                return dict(zip(head, r))
    return None


def all_table_cells():
    cells = set()
    for item in promoted_tables():
        for title, rows in sheets_of(item):
            for r in rows:
                cells.update(r)
    return cells


_fig = []


def figure_entries():
    if not _fig:
        _fig.extend(load_json(FIGURE_VALUES)["entries"])
    return _fig


# ---------------------------------------------------------------- one place of the paper
def place(w, v, check, strict):
    """Resolve one place of a reading. Returns (where, printed, agreement, ok, number).

    ok is True, False, or None where the place holds no number to hold the file against.
    number is the printed number that the value of the file was found to round to, as
    printed, or None where the place was judged in another way.
    strict: the value of the file has to round to the printed number (Step 4.7); else the
    printed number may also meet the check's own condition (a check that stands)."""
    t = w["t"]
    num = w.get("num")

    def judge(tok, pct=False):
        if num == "none":
            return "a statement; no number is held against the file", None, None
        if num == "cond":
            if strict or not ("expected_below" in check or "expected_in_range" in check):
                err(f"check {check['_i']}: 'cond' is for a standing check that gates a bound")
                return "?", False, None
            ok = condition(check, v)
            return (f"a statement that the check gates as a bound: the value of the file is {expects(check)}"
                    if ok else f"THE VALUE OF THE FILE IS NOT {expects(check)}"), ok, None
        if num:
            ok = bool(eval(num, {"__builtins__": {}}, {"v": v, "round": round, "abs": abs, "int": int}))
            return f"{num} is {ok} for the value of the file", ok, None
        if tok is None:
            err(f"check {check['_i']}: the place {w} prints no number and gives no 'num'")
            return "no number", False, None
        if rounds_to(v, tok, pct):
            if w.get("nth", 1) != 1:
                return f"the value of the file rounds to number {w['nth']} of those printed there", True, tok
            return "the value of the file rounds to the printed number", True, tok
        if not strict and condition(check, as_float(tok)):
            return "the printed number meets the condition of the check", True, None
        return "THE VALUE OF THE FILE DOES NOT ROUND TO THE PRINTED NUMBER", False, None

    if t in TEXTS:
        hits = lines_with(t, w["p"], w.get("a"))
        if not hits:
            cand = lines_with(t, w["p"])
            err(f"check {check['_i']}: «{w['p']}» with «{w.get('a')}» stands on no line of {t}"
                f" (the words alone: lines {cand[:8]})")
            return f"{t}: not found", w["p"], "not found", False, None
        tok, pct = token_of(w["p"], w.get("nth", 1))
        how, ok, number = judge(tok, pct)
        return f"{t}:{hits[0]}", w["p"], how, ok, number
    if t == "S13":
        row = s13_row(w["row"])
        if row is None:
            err(f"check {check['_i']}: S13 Table has no row {w['row']}")
            return "S13 Table: no such row", w["p"], "not found", False, None
        col = next((c for c in ("Value", "Raw p", "n") if row.get(c, "") == w["p"]), None)
        if col is None:
            err(f"check {check['_i']}: no cell of row {w['row']} of S13 Table is «{w['p']}»"
                f" (Value {row.get('Value')!r}, Raw p {row.get('Raw p')!r}, n {row.get('n')!r})")
            return f"S13 Table, row {w['row']}", w["p"], "not found", False, None
        how, ok, number = judge(row[col])
        return f"S13 Table, row {w['row']}, column {col}", row[col], how, ok, number
    if t == "TAB":
        found = []
        for title, rows in sheets_of(w["item"]):
            head = rows[0]
            cols = [j for j, h in enumerate(head) if h.startswith(w["col"])]
            if len(cols) != 1:
                continue
            for r in rows[1:]:
                if r and r[0].startswith(w["row"]):
                    found.append((title, head[cols[0]], r[0], r[cols[0]]))
        if len(found) != 1:
            err(f"check {check['_i']}: {w} names {len(found)} cells of {w['item']}")
            return f"{w['item']}: not found", w.get("p", ""), "not found", False, None
        title, colname, rowname, cell = found[0]
        if cell != w["p"]:
            err(f"check {check['_i']}: {w['item']}, row {rowname}, column {colname} holds {cell!r}, not {w['p']!r}")
        how, ok, number = judge(cell)
        sheet = f", sheet {title}" if title else ""
        return f"{w['item']}{sheet}, row {rowname}, column {colname}", cell, how, ok, number
    if t == "S14":
        rows = sheets_of("S14 Table")[0][1]
        body = [dict(zip(rows[0], r)) for r in rows[1:]]
        if w.get("rows"):
            ok = (v == len(body))
            return "S14 Table, the number of rows", str(len(body)), f"the file holds {v:g}", ok, None
        if w.get("min"):
            best = min(body, key=lambda r: float(r[w["col"]]))
            how, ok, number = judge(best[w["col"]])
            return (f"S14 Table, column {w['col']}, the smallest cell (row {best['pair']}, {best['weighting']},"
                    f" k = {best['k']})"), best[w["col"]], how, ok, number
        sel = [r for r in body if r["pair"] == w["pair"] and r["weighting"] == w["w"] and r["k"] == w["k"]]
        if len(sel) != 1:
            err(f"check {check['_i']}: {w} names {len(sel)} rows of S14 Table")
            return "S14 Table: not found", "", "not found", False, None
        how, ok, number = judge(sel[0][w["col"]])
        return (f"S14 Table, row {w['pair']}, {w['w']}, k = {w['k']}, column {w['col']}"), sel[0][w["col"]], how, ok, number
    if t == "FIG":
        es = [e for e in figure_entries() if e["figure"] == w["fig"] and e["panel"] == w["panel"]
              and e["what"].startswith(w["what"])]
        if len(es) != 1:
            err(f"check {check['_i']}: {w} names {len(es)} entries of figure_values.json")
            return f"{w['fig']} {w['panel']}: not found", "", "not found", False, None
        e = es[0]
        return (f"{w['fig']}, panel {w['panel']} ({e['what']}); the figure reads {e['file']}, {e['field']}",
                e["as_drawn"], "drawn by the figure, no digits printed", None, None)
    err(f"check {check['_i']}: unknown kind of place {w}")
    return "?", "", "?", False, None


def lookup_places(row, v, check):
    """The place that the lookup gives for a check it classed as standing: its cell of S13
    Table, read again from the promoted table, and the first line of the revised texts
    that prints the expected value."""
    out = []
    m = re.match(r"S13 Table, cell \w+ \(row (T\d+), column (Value|Raw p|n)\): (.*)$", row["place_in_the_revised_paper"])
    if m:
        test, col, printed = m.groups()
        r13 = s13_row(test)
        if r13 is None or r13.get(col, "") != printed:
            err(f"check {check['_i']}: the lookup's cell (row {test}, column {col}) holds"
                f" {None if r13 is None else r13.get(col)!r} in the promoted S13 Table, not {printed!r}")
        tok, pct = token_of(printed)
        if rounds_to(v, tok):
            how, ok = "the value of the file rounds to the printed number", True
        elif condition(check, as_float(tok)):
            how, ok = "the printed number meets the condition of the check", True
        else:
            how, ok = "the printed number has other digits than the file", False
        out.append((f"S13 Table, row {test}, column {col}", printed, how, ok, None))
    for group in row["lines_of_the_revised_texts_that_print_the_expected_value"].split("; "):
        if ": " not in group or group.endswith(": none"):
            continue
        form, refs = group.split(": ", 1)
        ref = refs.split(",")[0].split(" ")[0]
        tag, line = ref.split(":")
        if not bounded(form).search(texts[tag][int(line) - 1]):
            hits = lines_with(tag, form)
            if not hits:
                continue
            line = hits[0]
        neg = "-" if v < 0 else ""
        ok = rounds_to(abs(v), form)
        out.append((f"{tag}:{line}", neg + form, "the value of the file rounds to the printed number" if ok
                    else "printed at fewer digits than the file agrees to", ok, None))
        if ok:
            break
    return out


# ---------------------------------------------------------------- new expected values
def as_literal(tok):
    """A printed number as a Python literal: the same digits, no separators, an ASCII sign."""
    lit = tok.replace(",", "").replace("−", "-").lstrip("+")
    if not re.fullmatch(r"-?\d+(\.\d+)?(e-?\d+)?", lit):
        sys.exit(f"not a number as printed: {tok!r}")
    return lit


def range_of_printed(tok):
    """The range of the values that round to a number printed as d.ddd..e-nn: the printed
    number less and plus half a unit of its last digit."""
    m = re.fullmatch(r"(\d)\.(\d+)e(-?\d+)", as_literal(tok))
    if not m:
        sys.exit(f"no range is provided for a number printed as {tok!r}")
    lead, frac, exp = m.groups()
    n = int(lead + frac) * 10
    if not (len(str(n - 5)) == len(str(n + 5)) == len(str(n))):
        sys.exit(f"the range of {tok!r} crosses a power of ten")

    def lit(k):
        return f"{str(k)[0]}.{str(k)[1:]}e{int(exp)}"
    return f"[{lit(n - 5)}, {lit(n + 5)}]"


def new_expected(i, spec, places, raw, old):
    """The expected value of a changed check: (as source text, as value), by item of the
    dict. Called only when every place agrees with the value of the file."""
    src = {}
    if "ruled" in spec:
        # the closing step of brief 10B: the expectation that the adviser's ruling gives
        m = RULED.fullmatch(spec["ruled"]["expectation"])
        if spec.get("int") or "form" in spec or (m.group("now") and "as_printed" in spec):
            sys.exit(f"check {i}: a ruled expectation goes with no other rule for the expected value")
        if m.group("now"):
            if spec["ruled"]["expectation"] != expects(old) + ", as now":
                sys.exit(f"check {i}: the expectation is ruled to stay as it is, and the check expects {expects(old)}")
        else:
            if "expected" not in old or m.group("exp") is None:
                sys.exit(f"check {i}: the form of the check would change")
            src["expected"] = m.group("exp")
            if ast.literal_eval(m.group("tol")) != old["tolerance"]:
                src["tolerance"] = m.group("tol")
            if "as_printed" in spec:
                number = places[spec["as_printed"]][4]
                if number is None or as_literal(number) != m.group("exp"):
                    sys.exit(f"check {i}: the ruled expected value is not the number that the place"
                             f" {spec['as_printed']} prints and the file rounds to")
    elif spec.get("int"):
        if "as_printed" in spec or "expected" not in old:
            sys.exit(f"check {i}: 'int' goes with a check of the form expected and tolerance, alone")
        if isinstance(raw, bool) or float(raw) != int(float(raw)):
            sys.exit(f"check {i}: not a whole number: {raw!r}")
        src["expected"] = str(int(float(raw)))
    elif "as_printed" in spec:
        number = places[spec["as_printed"]][4]
        if number is None:
            sys.exit(f"check {i}: the place {spec['as_printed']} gives no printed number that the file rounds to")
        if spec.get("form") == "range":
            if "expected_in_range" not in old:
                sys.exit(f"check {i}: the form of the check would change")
            src["expected_in_range"] = range_of_printed(number)
        else:
            if "expected" not in old:
                sys.exit(f"check {i}: the form of the check would change")
            src["expected"] = as_literal(number)
    else:
        sys.exit(f"check {i}: no rule for the expected value in {spec}")
    return src, {k: ast.literal_eval(s) for k, s in src.items()}


# ---------------------------------------------------------------- build
def build():
    base_text = git_show(BASE_COMMIT, VALIDATE)
    if "\r" in base_text:
        sys.exit("carriage returns in validate.py")
    src = Source(base_text)
    nodes = check_nodes(base_text)
    base = [ast.literal_eval(n) for n in nodes]
    if len(base) != 232:
        sys.exit(f"{len(base)} checks at {BASE_COMMIT}, not 232")
    with open(LOOKUP, newline="", encoding="utf-8") as fh:
        look = {int(r["index"]): r for r in csv.DictReader(fh)}
    readings_file = json.loads(READINGS.read_text(encoding="utf-8"))
    readings = {}
    for r in readings_file["readings"]:
        if r["i"] in readings:
            sys.exit(f"two readings for check {r['i']}")
        readings[r["i"]] = r

    edits = []        # (start, end, new text) on the base text
    after = []        # the dict of every check after the change, None where removed
    rows = []         # the table
    listing = []      # lines for the report

    for i, (node, old) in enumerate(zip(nodes, base), 1):
        lk = look[i]
        if lk["label"] != old["name"]:
            sys.exit(f"check {i}: the lookup's label is not the name of the check")
        rd = readings.get(i)
        lookup_class = lk["class"]
        if lookup_class == "not settled":
            ruling = (rd or {}).get("ruling")
            if rd is None or rd.get("class") not in (RULED_CLASSES if ruling else CLASSES):
                err(f"check {i}: the lookup gives no class and the readings give none")
                rd = dict(rd or {}, **{"class": "not settled"})
            cls = rd["class"]
            by = f"the adviser's ruling (closing step of brief 10B): {ruling}" if ruling else "by hand (Step 4.5)"
        else:
            cls = lookup_class
            if rd is not None and "ruling" in rd:
                err(f"check {i}: a ruling of the closing step on a check that the lookup classes")
            if rd is not None and rd.get("class", cls) != cls:
                err(f"check {i}: the reading gives the class {rd.get('class')!r}, the lookup {cls!r}")
            by = {"stands": "the lookup (Step 4.4)", "value changed": "the lookup (Step 4.1 and 4.2)",
                  "no longer reported": "the lookup (Step 4.3)"}[cls] + ": " + lk["decided_by"]
        rd = rd or {}
        unknown = set(rd) - {"i", "class", "basis", "where", "to", "departs_from_lookup", "ref", "explained",
                             "note", "settle", "inline_comment", "ruling", "ref_prefix"}
        if unknown:
            sys.exit(f"check {i}: the reading has items that the script does not know: {sorted(unknown)}")
        raw_old, v_old = value_of(old)
        spec = rd.get("to")
        departs = rd.get("departs_from_lookup", "")
        new = dict(old)
        item_src = {}
        left_47 = ""
        if spec is not None and cls != "value changed":
            err(f"check {i}: a new file or value for a check of the class {cls!r}")
        if cls == "value changed" and spec is None:
            err(f"check {i}: class 'value changed' without a new file or value")
        if cls == "not settled" and not rd.get("settle"):
            err(f"check {i}: not settled, and the reading does not say what would settle it")
        ruled = m_ruled = None
        if spec is not None:
            if (set(spec) - {"file", "key", "as_printed", "form", "int", "assert", "ruled", "name", "drawn"}
                    or ("file" in spec) != ("key" in spec)):
                sys.exit(f"check {i}: the reading's 'to' is not understood: {spec}")
            for k in ("file", "key"):
                if k in spec:
                    if "compute" in old:
                        sys.exit(f"check {i}: a computed check is pointed elsewhere; not provided for")
                    new[k] = spec[k]
                    item_src[k] = str_literal(spec[k])
            for field, text in spec.get("assert", []):
                held = resolve(load_json(new["file"]), field)
                if str(held) != text:
                    err(f"check {i}: {new['file']}, {field} holds {held!r}, not {text!r}")
            ruled = spec.get("ruled")
            if (ruled is not None) != ("ruling" in rd) or (ruled is None and ("name" in spec or "drawn" in spec)):
                sys.exit(f"check {i}: a ruled expectation goes with a ruling, and a new label or a figure's record with a ruled expectation")
            if ruled is not None:
                m_ruled = RULED.fullmatch(ruled.get("expectation", "")) if set(ruled) == {"expectation", "holds"} else None
                if m_ruled is None or "file" not in spec:
                    sys.exit(f"check {i}: the ruled expectation is not understood, or no file and field go with it: {spec}")
            if "name" in spec:
                new["name"] = spec["name"]
                item_src["name"] = str_literal(spec["name"])
        elif "ruling" in rd and cls != "no longer reported":
            sys.exit(f"check {i}: a ruling without a file and field, on a check that is not classed as no longer reported")
        try:
            raw_new, v_new = value_of(new)
        except (OSError, KeyError, IndexError, TypeError, ValueError):
            if ruled is None:
                raise
            # stop point 1 of the closing step: the field is missing
            sys.exit(f"check {i}: {new['file']} is not there or has no field {new['key']} that holds a number or a"
                     " statement; the brief of the closing step names this file and field")
        if ruled is not None:
            # stop point 1 of the closing step: the field has to hold the value that the table of its brief gives
            if json.dumps(raw_new) != ruled["holds"]:
                err(f"check {i}: {new['file']}, {new['key']} holds {json.dumps(raw_new)}; the brief of the closing step gives {ruled['holds']}")
            if "drawn" in spec:
                # Step 1.2 of the closing step: the record of the figure names this file and field
                w_fig = rd["where"][spec["drawn"]]
                es = [e for e in figure_entries() if e["figure"] == w_fig.get("fig") and e["panel"] == w_fig.get("panel")
                      and e["what"].startswith(w_fig.get("what", "\0"))]
                parts = new["key"].split(".")
                named = (len(es) == 1 and es[0]["file"] == new["file"] and es[0].get("kind") == "json_table"
                         and es[0].get("path") == parts[:-2] and es[0].get("table_field") == parts[-1]
                         and all(resolve(load_json(new["file"]), ".".join(parts[:-1])).get(k) == val
                                 for k, val in (es[0].get("where") or {}).items()))
                if not named:
                    err(f"check {i}: the record of the figure does not name {new['file']}, {new['key']} as the source of what it draws")

        # the places of the revised paper, held against the value of the file that the
        # check reads from now on; a ruled expectation that stays "as now" is held as the
        # expectation of a standing check is
        strict = spec is not None and not (m_ruled is not None and m_ruled.group("now"))
        places = [place(w, v_new, dict(new, _i=i), strict) for w in rd.get("where", [])]
        if not rd.get("where"):
            if cls == "stands" and lookup_class == "stands":
                places = lookup_places(lk, v_new, dict(new, _i=i))
                if not any(p[3] for p in places):
                    err(f"check {i}: no place of the lookup agrees with the file: {places}")
            elif cls not in ("no longer reported", "not settled"):
                err(f"check {i}: no place of the revised paper is named")
        elif cls == "stands" and any(p[3] is False for p in places):
            err(f"check {i}: a place does not agree with the file: {[p for p in places if p[3] is False]}")

        # Step 4.7, and the expected value of a check that changes
        if spec is not None:
            if any(p[3] is False for p in places):
                left_47 = "; ".join(f"{p[0]} prints {p[1]}" for p in places if p[3] is False)
                new, item_src, raw_new, v_new = dict(old), {}, raw_old, v_old
            else:
                s, val = new_expected(i, spec, places, raw_new, old)
                item_src.update(s)
                new.update(val)
                if ruled is not None and expects(new) + (", as now" if m_ruled.group("now") else "") != ruled["expectation"]:
                    err(f"check {i}: the check would expect {expects(new)}; the brief of the closing step gives {ruled['expectation']}")
        if left_47 and "name" in item_src:
            new["name"] = old["name"]
            del item_src["name"]
        if "ref_prefix" in rd:
            # Step 2 of the closing step: a sentence in front of the reference text that the check has
            if "ref" in rd or cls != "no longer reported" or "ruling" not in rd:
                sys.exit(f"check {i}: a sentence in front of the reference text goes with a ruled check that is no longer"
                         " reported, and with no other reference text")
            rd = dict(rd, ref=rd["ref_prefix"] + old["paper_ref"])
        if "ref" in rd and not left_47:
            new["paper_ref"] = rd["ref"]
            item_src["paper_ref"] = wrapped_literal("paper_ref", rd["ref"])
            named_rows = set(re.findall(r"S13 Table (T\d+)", rd["ref"]))
            place_rows = set(re.findall(r"S13 Table, row (T\d+)", " ".join(p[0] for p in places)))
            if not named_rows <= place_rows:
                err(f"check {i}: the reference text names {sorted(named_rows - place_rows)} of S13 Table,"
                    f" the places name {sorted(place_rows)}")
        if not condition(new, v_new):
            err(f"check {i}: the check would not pass: the file holds {raw_new!r}, the check expects {expects(new)}")

        # the 15 checks that the lookup changes (Steps 4.1 and 4.2): the value is the one
        # the lookup gives for the revised paper, and file and field are those it names
        if lookup_class == "value changed" and spec is not None and not left_47:
            if float(lk["value_the_revised_paper_reports"]) != float(new["expected"]):
                err(f"check {i}: the lookup gives {lk['value_the_revised_paper_reports']} for the revised paper,"
                    f" the check would expect {new['expected']!r}")
            if "file" in spec:
                named = spec["file"] in lk["result_file_that_holds_it"] and spec["key"] in lk["field_that_holds_it"]
                if named == bool(departs):
                    err(f"check {i}: file and field {'are' if named else 'are not'} those the lookup names, and the"
                        f" reading {'gives a' if departs else 'gives no'} reason for a departure")
            elif old["key"] != lk["field_that_holds_it"] or departs:
                err(f"check {i}: the field of the check is not the field the lookup names")
        elif departs:
            err(f"check {i}: a departure from the lookup on a check that the lookup does not change")

        # what was done
        moved = (new["file"], field_of(new)) != (old["file"], field_of(old))
        exp_changed = expects(new) != expects(old)
        ref_changed = new["paper_ref"] != old["paper_ref"]
        if left_47:
            done = "left as it was (Step 4.7: the file does not round to the printed value)"
        elif cls == "not settled":
            done = "left as it is (not settled)"
        elif moved and exp_changed:
            done = "pointed elsewhere, expected value changed"
        elif moved:
            done = "pointed elsewhere, expected value as before"
        elif exp_changed:
            done = "expected value changed"
        else:
            done = "unchanged"
        if cls in ("not settled",) and (moved or exp_changed or ref_changed):
            err(f"check {i}: an unsettled check would be changed")

        # the edits of the source
        inline = [n for n in range(node.lineno + 1, node.end_lineno) if src.lines[n - 1].strip().startswith("#")]
        if item_src:
            keys = {k.value: (k, val) for k, val in zip(node.keys, node.values)}
            touched = set(item_src) - {"paper_ref"}
            if inline and touched:
                if "inline_comment" not in rd:
                    sys.exit(f"check {i}: a comment stands inside the check and the reading gives none in its place")
                if inline != list(range(inline[0], inline[-1] + 1)):
                    sys.exit(f"check {i}: the comment lines inside the check are not one block")
                indent = " " * 8
                edits.append((src.starts[inline[0] - 1], src.starts[inline[-1] - 1] + len(src.lines[inline[-1] - 1]),
                              "\n".join(f"{indent}# {c}" for c in rd["inline_comment"])))
            for k, text in item_src.items():
                if k not in keys:
                    sys.exit(f"check {i}: the check has no item {k!r}")
                kn, vn = keys[k]
                edits.append((src.off(kn.lineno, kn.col_offset), src.off(vn.end_lineno, vn.end_col_offset),
                              f'"{k}": {text}'))
        elif "inline_comment" in rd and not left_47:
            sys.exit(f"check {i}: a comment for a check that does not change")
        after.append(new)

        agreement = "; ".join(f"{p[0]}: {p[2]}" for p in places) if places else ""
        note = rd.get("note", "")
        if departs:
            note = (note + " " if note else "") + "Departs from the lookup: " + departs
        if cls == "not settled":
            note = (note + " " if note else "") + "What would settle it: " + rd.get("settle", "")
        if lookup_class != "not settled" and lk["why_or_note"] and not note:
            note = "the lookup: " + lk["why_or_note"]
        rows.append({
            "index": i,
            "label": new["name"],
            "class": cls,
            "classed_by": by,
            "basis": rd.get("basis", ""),
            "what_was_done": done,
            "reference_text_corrected": "yes" if ref_changed else "no",
            "expected_before": expects(old),
            "expected_after": expects(new),
            "file_before": old["file"],
            "field_before": field_of(old),
            "file_after": new["file"],
            "field_after": field_of(new),
            "place_in_the_revised_paper": "; ".join(p[0] for p in places),
            "printed_there": "; ".join(str(p[1]) for p in places),
            "value_the_result_file_holds": repr(raw_new),
            "value_in_the_file_read_before": repr(raw_old) if moved else "",
            "agreement_of_file_and_paper": agreement,
            "the_check_passes": "yes" if condition(new, v_new) else "NO",
            "reference_text_after": new["paper_ref"],
            "note": note,
        })
        if done != "unchanged" or ref_changed:
            listing.append(f"#{i} {new['name']} [{cls}] {done}{'; reference text corrected' if ref_changed else ''}\n"
                           f"      {old['file']} :: {field_of(old)}  expects {expects(old)}  (holds {raw_old!r})\n"
                           f"   -> {new['file']} :: {field_of(new)}  expects {expects(new)}  (holds {raw_new!r})\n"
                           f"      places: {agreement}"
                           + (f"\n      ref was: {old['paper_ref']}\n      ref is:  {new['paper_ref']}" if ref_changed else ""))

    # the new source: the edits from the bottom up, then the comments
    text = base_text
    last = None
    for start, end, new_text in sorted(edits, reverse=True):
        if last is not None and end > last:
            sys.exit("two edits overlap")
        text = text[:start] + new_text + text[end:]
        last = start
    for ce in readings_file["comment_edits"]:
        if text.count(ce["old"]) != 1:
            err(f"a comment to be changed stands {text.count(ce['old'])} times in the file: {ce['old'][:70]!r}")
            continue
        text = text.replace(ce["old"], ce["new"])

    # the result, read again
    got = [ast.literal_eval(n) for n in check_nodes(text)]
    if got != after:
        for k, (a, b) in enumerate(zip(got, after), 1):
            if a != b:
                err(f"check {k}: the rewritten source gives {a}, the reading {b}")
        if len(got) != len(after):
            err(f"{len(got)} checks in the rewritten source, {len(after)} expected")
    for a, b in zip(check_nodes(text), nodes):
        if [k.value for k in a.keys] != [k.value for k in b.keys]:
            err(f"the items of a check changed their order or number near line {a.lineno}")
    tail_old = base_text[base_text.index("\ndef _resolve_key"):]
    if not text.endswith(tail_old):
        err("the code after the list of checks is not as it was")
    for p in POINTERS_CORRECTED:
        if p in text:
            err(f"the pointer {p!r} still stands in the file")
    for i, numb in NUMBERS_NO_LONGER_PRINTED:
        if bounded(numb).search(got[i - 1]["paper_ref"]):
            err(f"check {i}: the reference text still quotes {numb}")

    if re.search(r"0\.382|0\.474", text):
        err("0.382 or 0.474 still stands in the file")
    scan, explained = scan_reference_texts(got, base, readings)
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return text, out.getvalue(), rows, listing, scan, explained


def scan_reference_texts(got, base, readings):
    """What the reference texts quote and the revised paper does not print: numbers with a
    decimal point or a thousands separator, fractions written as N of M or N/M, and
    phrases between quotation marks. For a reference text that this step leaves as it is,
    a number or a fraction is listed where the submitted texts print it and the revised
    paper does not (the lookup counts 11 such numbers); for a reference text that this
    step corrects, whatever it quotes has to be printed by the revised paper, or the
    reading has to name it as explained. A quoted phrase is listed for every reference
    text. Two rules of comparison: a minus sign and a hyphen count as the same, and so do
    a multiplication sign and the letter x; a quoted phrase may begin with a small letter
    where the text begins a sentence with it. Returns (the findings, the forms that the
    readings explain)."""
    def plain(s):
        return s.replace("−", "-").replace("×", "x")
    now = plain("\n".join("\n".join(v) for v in texts.values()))
    sub = plain("\n".join(submitted_text(t) for t in TEXTS))
    cells = plain("\n".join(sorted(all_table_cells())))
    out, explained = [], []
    for i, (c, b) in enumerate(zip(got, base), 1):
        ref = plain(c["paper_ref"])
        changed = c["paper_ref"] != b["paper_ref"]
        allowed = set(readings.get(i, {}).get("explained", []))
        used = set()

        def found(form, line):
            if form in allowed:
                used.add(form)
                explained.append(f"check {i}: {form!r}")
            elif changed:
                err(line)
            else:
                out.append(line)

        for m in re.finditer(r"(?<![\w.])\d[\d,]*\.\d+|(?<![\w.])\d{1,3}(?:,\d{3})+", ref):
            tok = m.group(0)
            rx = bounded(tok)
            in_now, in_sub = bool(rx.search(now) or rx.search(cells)), bool(rx.search(sub))
            if in_sub and not in_now:
                found(tok, f"check {i}: the reference text quotes {tok}, which the submitted texts print and the revised paper does not")
            elif changed and not in_now:
                found(tok, f"check {i}: the corrected reference text quotes {tok}, which the revised paper does not print")
        for m in re.finditer(r"\b(\d+) ?(?:of|/) ?(?:the |those )?(\d+)\b", ref):
            a, bnum = m.groups()
            forms = [f"{a} of {bnum}", f"{a}/{bnum}", f"{a} of the {bnum}", f"{a} of those {bnum}"]
            in_now = any(f in now or f in cells for f in forms)
            in_sub = any(f in sub for f in forms)
            if (in_sub or changed) and not in_now:
                found(m.group(0), f"check {i}: the reference text quotes {m.group(0)!r}, which the revised paper does not print"
                                  f"{' (the submitted texts do)' if in_sub else ''}")
        for m in re.finditer(r"(?<!\w)'([^']{12,}?)'(?!\w)", c["paper_ref"]):
            phrase = plain(m.group(1))
            if phrase not in now and phrase[:1].upper() + phrase[1:] not in now:
                found(m.group(1), f"check {i}: the reference text quotes a phrase that the revised texts do not hold: {m.group(1)!r}")
        if allowed - used:
            err(f"check {i}: the reading explains {sorted(allowed - used)}, which the scan does not find")
    return out, explained


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--report", action="store_true")
    g.add_argument("--apply", action="store_true")
    g.add_argument("--check", action="store_true")
    ap.add_argument("--out-validate", default=str(ROOT / VALIDATE))
    ap.add_argument("--out-table", default=str(TABLE))
    a = ap.parse_args()

    text, table, rows, listing, scan, explained = build()
    from collections import Counter
    if a.report:
        print("\n".join(listing))
        print()
    print("checks:", len(rows))
    print("by class:", dict(Counter(r["class"] for r in rows)))
    print("by who classed them:", dict(Counter(r["classed_by"].split(":")[0] for r in rows)))
    print("by basis, the checks that stand:", dict(Counter(r["basis"] or "(the lookup)" for r in rows if r["class"] == "stands")))
    print("by what was done:", dict(Counter(r["what_was_done"] for r in rows)))
    print("reference texts corrected:", sum(r["reference_text_corrected"] == "yes" for r in rows),
          "| of them on checks otherwise unchanged:",
          sum(r["reference_text_corrected"] == "yes" and r["what_was_done"] == "unchanged" for r in rows))
    print("checks that pass on the files as they are:", sum(r["the_check_passes"] == "yes" for r in rows), "of", len(rows))
    left = [r["index"] for r in rows if r["what_was_done"].startswith("left as it was")]
    print("Step 4.7, checks left as they were because the file does not round to the printed value:", left or "none")
    print("not settled:", [r["index"] for r in rows if r["class"] == "not settled"])
    print("reference texts left as they are that quote what the revised paper does not print:", len(scan))
    for s in scan:
        print("   ", s)
    print("forms of corrected reference texts that the readings explain:", len(explained))
    for s in explained:
        print("   ", s)
    if errors:
        print(f"\n{len(errors)} ERRORS; nothing is written")
        for e in errors:
            print("   ", e)
        sys.exit(1)
    if a.apply:
        Path(a.out_validate).write_text(text, encoding="utf-8")
        Path(a.out_table).write_text(table, encoding="utf-8")
        def shown(p):
            p = Path(p).resolve()
            return str(p.relative_to(ROOT.resolve())) if p.is_relative_to(ROOT.resolve()) else str(p)
        print(f"wrote {shown(a.out_validate)} and {shown(a.out_table)}")
    elif a.check:
        same_v = Path(a.out_validate).read_text(encoding="utf-8") == text
        same_t = Path(a.out_table).exists() and Path(a.out_table).read_text(encoding="utf-8") == table
        print("reproduce/validate.py on disk is the file that the readings give:", same_v)
        print("the table on disk is the table that the readings give:", same_t)
        if not (same_v and same_t):
            sys.exit(1)
        print("CHECK OK")


if __name__ == "__main__":
    main()
