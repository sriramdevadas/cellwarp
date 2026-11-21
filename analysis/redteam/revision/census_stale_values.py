#!/usr/bin/env python
"""census_stale_values.py: brief 8, closing pass, step 4. Places that still print an old value.

From the census file (census_printed_tests.csv, 544 lines) and the closed table (s13_inventory_closed.json): every line
of a supporting table or a figure script, and every line of the three texts, whose printed value or p differs from the
current value or p of the row it maps to. A list for the later briefs. It changes nothing and runs no analysis.

How a line is compared
----------------------
The census gives, for each line, what is printed and the row or rows it maps to. This script reads numbers out of
the printed text and compares them, at the precision printed, with the row of the closed table:

  value          a labelled value (obs/null, rho, S, r, percentile, a bar's value label), against the row's value;
  p              "p = x", "p < x", "raw p: x", "floor of x", "at the permutation floor", against the row's raw p (a
                 floor printed as its value is the same p; an inequality is compared as an inequality);
  corrected p    "Bonferroni p: x" in S13 Table and the corrected p-values the texts print, against the row's corrected
                 p at the closed family;
  count          "a/b" or a percentage, against the cells of a pass-rate row.

A line is listed for a row when
  (a) a number in it is the row's SUBMITTED value or p (the closed table keeps both for the 64 submitted rows) and the
      current one differs at that precision; or
  (b) the line maps to that row alone, prints a labelled value or a p, and nothing in it agrees with the current one.
      Rule (b) is used for a cell of a table and a label of a figure, and in the texts only for a row that has no
      submitted value in the closed table: in a sentence the numbers near a statement are often those of another row.
      One pair that rule (b) would list was read and set aside (SET_ASIDE below).
For a row of S13 Table the printed value is taken from the closed table's column submitted_value, because the census
line of a row of S13 records its two p cells only.

One more kind is listed and marked as such, because it is the same work for the later briefs although no number of the
row is printed: a statement in words, or a mark of a figure, about a row whose raw p or corrected p has crossed 0.05
since submission.

What is not compared: the cells of sweeps and grids (the closed table has one row for all the cells), sub-tests of
T44, T47 and T48, values the paper itself presents as superseded, lines that are not a test, and anything that is not
a line of the census (a sentence that gives a value with no p and no statement of significance is not in it).

Run:  .venv/bin/python -I -B analysis/redteam/revision/census_stale_values.py
"""
from __future__ import annotations

import sys

sys.dont_write_bytecode = True

import collections
import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
CENSUS_CSV = HERE / "census_printed_tests.csv"
CENSUS_JSON = HERE / "census_printed_tests.json"
FINAL_JSON = HERE / "s13_inventory_final.json"
CLOSED_JSON = HERE / "s13_inventory_closed.json"
OUT = HERE / "census_stale_values.csv"
COLUMNS = ["census_line", "source", "source_file", "where", "row", "what_differs", "printed", "printed_text_of_the_census_line",
           "current_value", "current_raw_p", "current_corrected_p", "submitted_value", "submitted_raw_p", "note"]
NOT_COMPARED = {"not a test": "not a test", "P1 iv": "a sub-test of T44, T47 or T48 (P1 iv)",
                "P1 iii": "a value the paper presents as superseded (P1 iii)"}

SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")
DEC = r"[+-]?\d+\.\d+"
NUM = r"[+-]?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?"
RE_VALUE = [re.compile(p) for p in (
    r"obs/null\s*(?:=\s*|of\s+)?(" + DEC + ")", r"(?:ρ|rho)\s*=\s*(" + DEC + ")", r"\bS\s*=\s*(" + DEC + ")",
    r"\br\s*=\s*(" + DEC + ")", r"(?:median|conservation)\s+percentile\s+(?:of\s+)?(" + DEC + ")",
    r"value label\s+(" + DEC + ")")]
RE_P = re.compile(r"(?<![A-Za-z/_-])[pP]\s*(=|<=|>=|<|>|≤|≥)\s*([<>])?\s*(" + NUM + ")")
RE_RAW = re.compile(r"raw p:\s*([<>])?\s*(" + NUM + r")(?![\d./%–-])")
RE_BONF = re.compile(r"Bonferroni p:\s*([<>])?\s*(" + NUM + r")(?![\d./%–-])")
RE_FLOOR = [re.compile(r"floor of\s+(" + NUM + ")"), re.compile(r"at the\s+(" + NUM + r")\s+floor")]
RE_COUNT = re.compile(r"(?<![\d.,])(\d+)\s*/\s*(\d+)(?![\d.,])")
RE_PCT = re.compile(r"(?<![\d.])(\d+(?:\.\d+)?)%")
# Pairs of census line and row that rule (b) would list and that were read and set aside, with the reason.
SET_ASIDE = {
    ("C315", "T72"): "the sentence gives S = 0.483 for k = 5 (the value of T73, which agrees) and no value for k = 3",
}
CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    if not ok:
        print(f"CHECK FAILED: {name}: {detail}")
    return ok


def norm(s):
    """Markers of the census removed; minus signs and powers of ten written plainly; thousands taken out."""
    s = s.replace("[[", "").replace("]]", "").replace("−", "-")
    s = re.sub(r"(\d+(?:\.\d+)?)\s*×\s*10([⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)", lambda m: m.group(1) + "e" + m.group(2).translate(SUP), s)
    s = re.sub(r"(?<![\d.])10([⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)", lambda m: "1e" + m.group(1).translate(SUP), s)
    s = re.sub(r"(?<![\d.])10\^(-?\d+)", r"1e\1", s)
    s = re.sub(r"(?<![\d.])\d{1,3}(?:,\d{3})+(?![\d])", " ", s)
    return s


def same(x, tok):
    """Is the printed token a rounding of the number x? (within half a unit of its last printed place)"""
    t = tok.lstrip("+").lower()
    if t in ("1", "0"):                       # a capped corrected p, or a zero: exact
        return float(x) == float(t)
    if "e" in t:
        mant, ex = t.split("e")
        dec = len(mant.split(".")[1]) if "." in mant else 0
        half = 0.5 * 10 ** (-dec) * 10 ** int(ex)
    else:
        dec = len(t.split(".")[1]) if "." in t else 0
        half = 0.5 * 10 ** (-dec)
    return abs(x - float(t)) <= half * (1 + 1e-9)


def p_holds(p, bound, op, tok):
    """Does the printed statement about p hold for the current p (a float; bound '<=' when it is a floor)?"""
    if op == "at the floor":
        return bound == "<="
    x = float(tok)
    if op in ("=", "floor"):
        return same(p, tok)
    if op == "<":
        return p < x
    if op in ("<=", "≤"):
        return p <= x * (1 + 1e-12)
    if op == ">":
        return p > x and bound != "<="
    if op in (">=", "≥"):
        return p >= x and bound != "<="
    raise ValueError(op)


def tokens(text):
    s = norm(text)
    return {"values": [m.group(1) for rx in RE_VALUE for m in rx.finditer(s)],
            "numbers": re.findall(r"(?<![\d.])" + DEC + r"(?:[eE][+-]?\d+)?", s),
            "p": ([(m.group(2) or m.group(1), m.group(3)) for m in RE_P.finditer(s)]
                  + [(m.group(1) or "=", m.group(2)) for m in RE_RAW.finditer(s)]
                  + [("floor", m.group(1)) for rx in RE_FLOOR for m in rx.finditer(s)]),
            "bonferroni": [(m.group(1) or "=", m.group(2)) for m in RE_BONF.finditer(s)],
            "counts": [(int(m.group(1)), int(m.group(2))) for m in RE_COUNT.finditer(s)],
            "percents": [m.group(1) for m in RE_PCT.finditer(s)]}


def marked_p(text):
    """For a printed p of the texts: the p that the census marked with [[ ]], with the power of ten that follows it."""
    i = text.find("[[")
    if i < 0:
        return None
    s = norm(text[i:])
    found = [(m.start(), (m.group(2) or m.group(1), m.group(3))) for m in RE_P.finditer(s)]
    found += [(m.start(), ("floor", m.group(1))) for rx in RE_FLOOR for m in rx.finditer(s)]
    found = [f for f in found if f[0] == 0]
    if found:
        return found[0][1]
    marked = text[i + 2:text.find("]]", i)]
    return ("at the floor", "") if "floor" in marked else None


def number_of(s):
    """A plain number out of a cell of the closed table ('0.797', '-0.042', '< 1e-6'); None for anything else."""
    if isinstance(s, (int, float)):
        return ("=", repr(float(s)))
    m = re.fullmatch(r"\s*([<>])?\s*(" + NUM + r")\s*", norm(str(s)))
    return ((m.group(1) or "="), m.group(2)) if m else None


def show(op, tok):
    return "at the permutation floor" if op == "at the floor" else f"{'floor of' if op == 'floor' else op} {tok}"


def main():
    lines = list(csv.DictReader(open(CENSUS_CSV, newline="", encoding="utf-8")))
    census = json.loads(CENSUS_JSON.read_text(encoding="utf-8"))
    final = json.loads(FINAL_JSON.read_text(encoding="utf-8"))
    closed = json.loads(CLOSED_JSON.read_text(encoding="utf-8"))
    by = {r["number"]: r for r in closed["rows"]}
    check("the census has 544 lines and the closed table 219 rows", len(lines) == 544 and len(by) == 219, f"{len(lines)}, {len(by)}")

    # ---- the row or rows of a line
    keymap = {"ruling A": ["T196"]}
    feats = [k for k in census["new_rows_in_the_order_of_this_file"] if k.startswith("ruling E: ")]
    keymap.update({k: [n] for k, n in zip(feats, final["applied"]["rulings"]["E"])})
    keymap.update({x["key"]: [x["number"]] for x in final["applied"]["census_rows"]})
    rul = closed["applied"]["rulings"]
    bmap = {"B1": [rul["B1"]["row"]], "B2": [rul["B2"]["row"]], "B3": [rul["B3_B4"]["row"]], "B4": [rul["B3_B4"]["row"]],
            "B5": [rul["B5"]["row"]], "B6": []}
    check("every new-row key and borderline key of the census has its row",
          all(x["new_row_key"] in keymap for x in lines if x["new_row_key"])
          and all(x["borderline_key"].split(":")[0] in bmap for x in lines if x["borderline_key"]))

    def rows_of(x):
        if x["row"]:
            return [r.strip() for r in x["row"].split(",")]
        if x["new_row_key"]:
            return keymap[x["new_row_key"]]
        if x["borderline_key"]:
            return bmap[x["borderline_key"].split(":")[0]]
        return []

    def crossed(r):
        """Has the row's raw p, or its corrected p, crossed 0.05 since submission? (submitted rows only)"""
        out = []
        for name, sub, cur in (("raw p", number_of(r["submitted_raw_p"]), r["raw_p"]),
                               ("corrected p", number_of(r["submitted_corrected_p_k55"]), r["corrected_p"])):
            if sub and cur != "" and sub[0] in ("=", "<"):
                was = float(sub[1]) < 0.05 or (sub[0] == "<" and float(sub[1]) <= 0.05)
                if was != (float(cur) < 0.05):
                    out.append(name)
        return out

    out, compared, skipped, set_aside = [], 0, collections.Counter(), []
    for x in lines:
        oc = x["outcome"]
        if oc in NOT_COMPARED:
            skipped[NOT_COMPARED[oc]] += 1
            continue
        nums = rows_of(x)
        if not nums:
            skipped["no row (ruling B6)"] += 1
            continue
        t = tokens(x["printed"])
        is_s13 = x["source"] == "table" and "S13" in x["source_file"] and x["where"].startswith("row T")
        single = len(nums) == 1
        structured = x["source"] in ("table", "figure")       # one cell or one panel label: the numbers are the row's own
        for num in nums:
            r = by[num]
            cell = r["class"] == "pass rate"
            if oc == "P2" and not cell:
                skipped["a cell of a sweep or grid whose row here is not the pass-rate row"] += 1
                continue
            compared += 1
            kinds, printed = [], []
            cur_v = r["value"] if isinstance(r["value"], float) else None
            cur_p = float(r["raw_p"]) if r["raw_p"] != "" else None
            cur_c = float(r["corrected_p"]) if r["corrected_p"] != "" else None
            sub_v, sub_p, sub_c = number_of(r["submitted_value"]), number_of(r["submitted_raw_p"]), number_of(r["submitted_corrected_p_k55"])

            # ---- value
            if is_s13:
                if cur_v is not None and sub_v and not same(cur_v, sub_v[1]):
                    kinds.append("value (sign only)" if same(-cur_v, sub_v[1]) else "value")
                    printed.append(f"value {r['submitted_value']} (the value cell of S13, as the closed table records it)")
            elif cur_v is not None and not cell:
                old = [v for v in t["numbers"] if sub_v and same(float(sub_v[1]), v) and not same(cur_v, v)]
                rule_b = single and (structured or not sub_v) and t["values"] and not any(same(cur_v, v) for v in t["numbers"])
                shown = sorted(set(old)) if old else (sorted(set(t["values"])) if rule_b else [])
                if shown:
                    sign = all(same(-cur_v, v) for v in shown)
                    kinds.append("value (sign only)" if sign else "value")
                    printed.append("value " + ", ".join(shown))

            # ---- raw p and corrected p
            ptoks = [marked_p(x["printed"])] if x["source"] == "text p" else list(t["p"])
            raw_toks, corr_toks = [], list(t["bonferroni"])
            is_sub_c = (lambda v: bool(sub_c and sub_p and sub_c[0] == "=" and float(sub_c[1]) < 1 and "." in v
                                       and same(float(sub_c[1]), v) and not same(float(sub_p[1]), v)))
            for tok in [p for p in ptoks if p]:
                if tok[0] == "=" and tok[1] and float(tok[1]) == 0.05:
                    continue                           # "clears p = 0.05": the level, not the p of a test
                if tok[0] == "=" and is_sub_c(tok[1]):
                    corr_toks.append(tok)              # the texts print this row's corrected p (family of 55)
                else:
                    raw_toks.append(tok)
            if x["source"] != "text p" and not is_s13:    # a corrected p given without "p =", as in "(0.484 and 0.193)"
                corr_toks += [("=", v) for v in t["numbers"] if is_sub_c(v) and ("=", v) not in corr_toks]
            if cur_p is not None and oc != "P1 i" and not cell:
                bound = r["raw_p_bound"]
                bad = [tk for tk in raw_toks if not p_holds(cur_p, bound, *tk)]
                good = [tk for tk in raw_toks if p_holds(cur_p, bound, *tk)]
                old = [tk for tk in bad if sub_p and ((tk[0] in ("=", "floor") and sub_p[0] == "=" and same(float(sub_p[1]), tk[1]))
                                                      or (tk[0] == sub_p[0] == "<" and float(tk[1]) == float(sub_p[1])))]
                if old:
                    kinds.append("p")
                    printed.append("p " + ", ".join(show(*tk) for tk in old))
                elif single and (structured or not sub_p) and bad and not good:
                    kinds.append("p")
                    printed.append("p " + ", ".join(show(*tk) for tk in bad))
            if cur_c is not None and corr_toks and not cell:
                cb = "<=" if (r["raw_p_bound"] and cur_c < 1) else ""
                bad = [tk for tk in corr_toks if not p_holds(cur_c, cb, *tk)]
                if bad:
                    kinds.append("corrected p")
                    printed.append("corrected p " + ", ".join(show(*tk) for tk in bad) + " (at the submitted family of 55)")

            # does the line print a number of this row at all (its submitted or its current value or p)?
            is_own_number = any((sub_v and same(float(sub_v[1]), v)) or (cur_v is not None and same(cur_v, v)) for v in t["numbers"]) \
                or any(tk[1] and ((sub_p and sub_p[0] == "=" and same(float(sub_p[1]), tk[1])) or (cur_p is not None and tk[0] == "=" and same(cur_p, tk[1])))
                       for tk in raw_toks)

            # ---- counts of a pass-rate row
            if cell and single and r["cells"] != "" and oc in ("row", "P2", "borderline (P5)"):
                want = (int(r["cells_passing"]), int(r["cells"]))
                over_same = [c for c in t["counts"] if c[1] == want[1]]
                if over_same and want not in over_same:
                    kinds.append("count")
                    printed.append("count " + ", ".join(f"{a}/{b}" for a, b in over_same))

            # ---- a statement in words about a row that has crossed 0.05 since submission
            if not kinds and x["source"] in ("statement", "figure") and not is_own_number:
                cr = crossed(r)
                if cr:
                    kinds.append(("statement in words" if x["source"] == "statement" else "mark of a figure, no number")
                                 + "; the row's " + " and ".join(cr) + (" have" if len(cr) > 1 else " has")
                                 + " crossed 0.05 since submission")
                    printed.append("(no number of this row)")

            if kinds and (x["id"], num) in SET_ASIDE:
                set_aside.append((x["id"], num, "; ".join(kinds), "; ".join(printed), SET_ASIDE[(x["id"], num)]))
                kinds = []
            if kinds:
                out.append({
                    "census_line": x["id"], "source": x["source"], "source_file": x["source_file"], "where": x["where"], "row": num,
                    "what_differs": "; ".join(kinds), "printed": "; ".join(printed),
                    "printed_text_of_the_census_line": x["printed"][:300],
                    "current_value": "" if r["value"] == "" else (f"{cur_v:.5g}" if cur_v is not None else str(r["value"])),
                    "current_raw_p": "" if cur_p is None else (("<= " if r["raw_p_bound"] else "") + f"{cur_p:.4g}"),
                    "current_corrected_p": "" if cur_c is None else (("<= " if r["corrected_p_bound"] else "") + f"{cur_c:.4g}"),
                    "submitted_value": r["submitted_value"], "submitted_raw_p": r["submitted_raw_p"],
                    "note": f"{r['class']}; {r['significance_status']}; row status '{r['status']}'"
                            + (f"; the line maps to {len(nums)} rows" if not single else "")
                            + (f"; census outcome {oc}" if oc != "row" else "")})

    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(out)

    # ---- summary
    def group(o):
        return "words" if o["what_differs"].startswith(("statement in words", "mark of a figure")) else "number"
    print(f"set aside after reading: {set_aside}")
    check("every pair set aside by hand was met", len(set_aside) == len(SET_ASIDE), str(set_aside))
    print(f"census lines {len(lines)} | line-and-row pairs compared {compared} | not compared: {dict(skipped)}")
    print(f"rows of census_stale_values.csv: {len(out)} (one per census line and row) | distinct census lines "
          f"{len({o['census_line'] for o in out})} | distinct rows of the table {len({o['row'] for o in out})}")
    for g in ("number", "words"):
        sel = [o for o in out if group(o) == g]
        print(f"  {g}: {len(sel)} rows of the file, {len({o['census_line'] for o in sel})} census lines | by source (rows of the file) "
              f"{dict(collections.Counter(o['source'] for o in sel))} | by source (census lines) "
              f"{dict(collections.Counter(s for _, s in {(o['census_line'], o['source']) for o in sel}))}")
    kinds = collections.Counter(k for o in out if group(o) == "number" for k in o["what_differs"].split("; "))
    print(f"  what differs (number): {dict(kinds)}")
    print(f"  rows of the table: {', '.join(sorted({o['row'] for o in out}, key=lambda s: int(s[1:])))}")
    # every census line of a corrected row is either listed or prints nothing that differs
    changed = [n for n, r in by.items() if r["status"].startswith("corrected")]
    listed = {(o["census_line"], o["row"]) for o in out}
    rest = [(x["id"], n, x["source"], x["outcome"], x["printed"][:120]) for x in lines for n in rows_of(x)
            if n in changed and (x["id"], n) not in listed and x["outcome"] not in NOT_COMPARED]
    print(f"lines of the ten corrected rows ({', '.join(changed)}) that are not listed: {len(rest)}")
    for row in rest:
        print("   ", row)
    bad = [c for c in CHECKS if not c[1]]
    print(f"checks {len(CHECKS)}, failed {len(bad)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
