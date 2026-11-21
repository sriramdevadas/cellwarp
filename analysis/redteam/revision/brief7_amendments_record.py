#!/usr/bin/env python3
"""
Brief 7, after the ruling: record amendments 1 and 2 of PLAN.md in the two result files.

The adviser ruled on the brief 7 results on 2026-11-20 with two amendments to PLAN.md (commit f937032, PLAN.md
alone) and the instruction that no test is rerun. This script puts the result of each amendment into the JSON of
its test.

  rv19   Amendment 1. Evaluates the gate of RV19 test (b), the within-human control, as amended (conditions 1a,
         1b and 2) from values that rv19_exact_p_six_landmarks.py had already written to
         rv19_exact_p_six_landmarks.json, names the branch of each reading rule for (b), and adds both to that
         file.
  rv18   Amendment 2. Records reading A (V3's covariate table as it is) as the value reported for the pan-Census
         pair, in rv18_pan_census_adjusted_genestd.json.

What it does not do
  It reruns no test. It computes no distance, no relabeling, no permutation and no correlation, and it reads no
  centroid table, no stored array of draws and no cell. Every number it writes is copied from the JSON it adds
  to. Its only operations on those numbers are comparisons (two values equal; an absolute value against the
  tolerance; two counts equal; a p against 0.05) and the formatting of the verdict line.
  It changes no value the test scripts wrote. It adds keys:
    rv19_exact_p_six_landmarks.json          verdicts.b_within_human_control.under_amendment_1
                                             amendment_1 (top level, last)
    rv18_pan_census_adjusted_genestd.json    amendment_2 (top level, last)
  Before it adds anything it checks that the file, reloaded and rewritten with the test scripts' own writer
  (json.dump with indent=1, then a newline), is byte for byte the file on disk, and that the new content with
  the added keys taken out again is that same file. The rewritten file therefore differs from the old one by
  the added keys alone (and the comma before each).
  The two test scripts are not changed. Rerun, each writes its JSON as it stood at the first close of the
  session (test (b) recorded as stopped; the two readings of RV18 side by side); this script then adds the same
  keys again.

How each condition of amendment 1 is read from the JSON
  t = tests.b_within_human_control; d = addition_no_rule_reads_it.tests.b_within_human_control, the same
  computation repeated in double precision (computed by the test script as an addition that no rule read at the
  time; condition 1b now reads two of its values).
  1a  "the enumeration reproduces the stored run exactly: the stored observed distance, and every stored draw
      equal to the enumerated distance of the same relabeling"
        t.gate.stored_observed_distance == t.observed.procrustes_align_distance. The distance scripts/15 stores
        is the one procrustes_align returns, and this is that value in the run that made the enumeration.
        For every stored array of draws that enters the gate (one: RV9's run of scripts/15, 10,000 draws),
        max_abs_difference_to_the_distance_of_the_same_relabeling == 0.
      Copied beside it, not part of the condition: the draws regenerated in the test run against the same
      enumeration, the stored null median against the regenerated one, the stored p against the regenerated one.
  1b  "the same computation repeated in double precision returns the identity relabeling within 1e-9 of its
      observed distance and gives the same count of relabelings at or below the observed one"
        abs(d.identity_relabeling_minus_observed) <= tolerance, and
        d.at_or_below_the_observed_identity_included == t.exact.at_or_below_the_observed_identity_included.
      Both counts are the registered one (PLAN.md, RV19, Method: "the identity included"): the identity, which
      is the observed arrangement, and every other relabeling at or below the observed distance.
  2   unchanged: t.gate.condition_2_passed.
  "Where 1a, 1b and 2 hold, the gate is passed, the exact p is that count over 720, and the reading rules apply
  as written." The two rules that read (b) are applied as the test script applies them to its gated tests
  (rv19_exact_p_six_landmarks.py lines 599-605, 617-618 and 624-626 mirrored; ALPHA is its line 96).
  Amendment 1 "applies to test (b)". Nothing is evaluated for test (c): its branch stays the one named from the
  scripts/04 computation, and its scripts/15 computation stays as computed.

If a condition does not hold, the gate result is recorded as not passed and no branch is named. If a rule gives
two answers, the script stops and writes nothing.

Usage, from the repository root:
  .venv/bin/python analysis/redteam/revision/brief7_amendments_record.py rv19
  .venv/bin/python analysis/redteam/revision/brief7_amendments_record.py rv18
"""

import io
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAN = HERE / "PLAN.md"
PLAN_COMMIT = "f937032"     # "Revision plan: brief 7, amendments 1 and 2"; PLAN.md alone
THIS = "analysis/redteam/revision/brief7_amendments_record.py"
RV19_JSON = HERE / "rv19_exact_p_six_landmarks.json"
RV18_JSON = HERE / "rv18_pan_census_adjusted_genestd.json"
ALPHA = 0.05                # rv19_exact_p_six_landmarks.py line 96
NOTHING_RERUN = ("Added after the adviser's ruling on the brief 7 results. No test was rerun and nothing was "
                 "recomputed: every number in this block is copied from this file, and no value outside the "
                 "added keys was changed.")


def stop(message):
    sys.exit("STOP: " + message + " Nothing was written.")


def dumps(obj):
    """The writer of the two test scripts: json.dump(out, f, indent=1), then a newline."""
    buf = io.StringIO()
    json.dump(obj, buf, indent=1)
    buf.write("\n")
    return buf.getvalue().encode("ascii")


def load_checked(path):
    raw = path.read_bytes()
    obj = json.loads(raw.decode("ascii"))
    if dumps(obj) != raw:
        stop(f"{path.name} reloaded and rewritten is not the file on disk.")
    return obj, raw


def amendment_lines(number, test):
    """The amendment as it stands in PLAN.md: from its dated first line to the next blank line or the end."""
    lines = PLAN.read_text(encoding="utf-8").split("\n")
    head = f"2026-11-20. Brief 7, amendment {number} ({test})."
    starts = [i for i, line in enumerate(lines) if line.startswith(head)]
    if len(starts) != 1:
        stop(f"PLAN.md has {len(starts)} lines starting '{head}'; one is expected.")
    out = []
    for line in lines[starts[0]:]:
        if line == "":
            break
        out.append(line)
    return out


def write_checked(path, obj, raw, added):
    """Write obj; first check that obj without the added keys is the file as it was."""
    check = json.loads(dumps(obj).decode("ascii"))
    for keys in added:
        node = check
        for k in keys[:-1]:
            node = node[k]
        del node[keys[-1]]
    if dumps(check) != raw:
        stop(f"the new content of {path.name} without the added keys is not the file on disk.")
    new = dumps(obj)
    path.write_bytes(new)
    return len(raw), len(new)


def joined(names):
    if not names:
        return "none"
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def in_words(n):
    return {1: "one", 2: "two", 3: "three", 4: "four", 5: "five"}.get(n, str(n))


# ----------------------------------------------------------------------------------------------------------------
# Amendment 1: the gate of RV19 test (b)
# ----------------------------------------------------------------------------------------------------------------
def record_rv19():
    j, raw = load_checked(RV19_JSON)
    key = "b_within_human_control"
    if "amendment_1" in j or "under_amendment_1" in j["verdicts"][key]:
        sys.exit("amendment 1 is already recorded in rv19_exact_p_six_landmarks.json; nothing written")
    t = j["tests"][key]
    d = j["addition_no_rule_reads_it"]["tests"][key]
    g = t["gate"]
    tol = j["tolerance"]
    if g["passed"] or j["verdicts"][key]["gate_passed"]:
        stop("test (b) is not recorded as stopped at the gate as registered.")

    # ---- 1a
    stored = g["stored_observed_distance"]
    here = t["observed"]["procrustes_align_distance"]
    gating = g["stored_arrays_that_enter_the_gate"]
    arrays = [a for a in g["condition_2_stored_arrays_of_draws"] if a["run"] in gating]
    if not arrays or len(arrays) != len(gating) or not all(a["exists"] for a in arrays):
        stop("a stored array of draws that enters the gate of (b) is not in the JSON.")
    same = "max_abs_difference_to_the_distance_of_the_same_relabeling"
    c1a_distance = bool(stored == here)
    c1a_draws = bool(all(a[same] == 0.0 for a in arrays))
    c1a = bool(c1a_distance and c1a_draws)

    # ---- 1b
    diff = d["identity_relabeling_minus_observed"]
    count_single = t["exact"]["at_or_below_the_observed_identity_included"]
    count_double = d["at_or_below_the_observed_identity_included"]
    c1b_identity = bool(abs(diff) <= tol)
    c1b_count = bool(count_single == count_double)
    c1b = bool(c1b_identity and c1b_count)

    # ---- 2, unchanged
    c2 = bool(g["condition_2_passed"])

    passed = bool(c1a and c1b and c2)
    how = t["how_the_stored_p_counted_the_identity_draws"]
    block = {
        "what": "The gate of test (b), the within-human control, under amendment 1 to PLAN.md, evaluated from "
                "values already in this file, with the branch of each reading rule for (b). " + NOTHING_RERUN,
        "recorded_by": THIS + " rv19",
        "recorded": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "plan": f"analysis/redteam/revision/PLAN.md, 'Brief 7, amendment 1 (RV19)', commit {PLAN_COMMIT}",
        "amendment_as_in_PLAN_md": amendment_lines(1, "RV19"),
        "applies_to": "tests." + key,
        "gate_as_registered": {
            "condition_1_abs_difference": g["condition_1_abs_difference"],
            "condition_1_passed": g["condition_1_passed"],
            "condition_2_passed": g["condition_2_passed"],
            "passed": g["passed"],
            "copied_from": f"tests.{key}.gate",
        },
        "condition_1a": {
            "stored_observed_distance": stored,
            "stored_in": g["stored_in"],
            "observed_distance_of_this_run": here,
            "copied_from": f"tests.{key}.gate.stored_observed_distance and tests.{key}.observed."
                           "procrustes_align_distance (scripts/15 stores the distance procrustes_align returns)",
            "the_stored_observed_distance_is_reproduced_exactly": c1a_distance,
            "stored_draws": [{
                "run": a["run"], "path": a["path"], "sha256": a["sha256"], "n": a["n"],
                same: a[same],
                "every_stored_draw_equals_the_enumerated_distance_of_the_same_relabeling": bool(a[same] == 0.0),
            } for a in arrays],
            "copied_beside_it_not_part_of_the_condition": {
                "regenerated_draws_" + same: g["condition_2_draws_regenerated_here"][same],
                "stored_null_median_minus_regenerated_abs": g["supporting_check_stored_null_median"]["abs_difference"],
                "stored_p": how["stored_p"],
                "regenerated_p": how["regenerated_here"]["p"],
                "stored_count_at_or_below_observed": how["stored_count_at_or_below_observed"],
                "regenerated_count_at_or_below_observed": how["regenerated_here"]["count_at_or_below_observed"],
            },
            "passed": c1a,
        },
        "condition_1b": {
            "identity_relabeling_minus_observed_in_double_precision": diff,
            "copied_from": f"addition_no_rule_reads_it.tests.{key} (computed by the test script as an addition "
                           "that no rule read at the time; amendment 1 reads these two values of it)",
            "tolerance": tol,
            "identity_within_tolerance_of_the_observed": c1b_identity,
            "relabelings_at_or_below_the_observed_identity_included": {
                "single_precision": count_single, "double_precision": count_double},
            "how_counted": "as PLAN.md registers the exact p: the identity, which is the observed arrangement, "
                           "and every other relabeling at or below the observed distance",
            "gap_to_the_nearest_other_relabeling": {
                "single_precision": t["exact"]["gap_to_the_nearest_non_identity_relabeling"],
                "double_precision": d["gap_to_the_nearest_non_identity_relabeling"]},
            "same_count": c1b_count,
            "passed": c1b,
        },
        "condition_2_unchanged": {
            "regenerated_draws_max_abs_difference_to_the_nearest_of_the_720":
                g["condition_2_draws_regenerated_here"]["max_abs_difference_to_the_nearest_of_the_720"],
            "stored_draws_max_abs_difference_to_the_nearest_of_the_720": {
                a["run"]: a["max_abs_difference_to_the_nearest_of_the_720"] for a in arrays},
            "copied_from": f"tests.{key}.gate",
            "passed": c2,
        },
        "gate_passed": passed,
    }

    verdict = {
        "note": "The three fields above record the gate as registered, at which this test stopped. Amendment 1 to "
                "PLAN.md replaces condition 1 for this computation; its evaluation is the block amendment_1 at the "
                "end of this file.",
        "gate_passed": passed,
    }
    if not passed:
        failed = [name for name, ok in (("1a", c1a), ("1b", c1b), ("2", c2)) if not ok]
        verdict["stopped"] = (f"gate not met under amendment 1 (condition {joined(failed)}); no branch of a reading "
                              "rule is named for this computation.")
        verdict["computed_exact_p"] = t["exact"]["exact_p_as_fraction"]
        verdict["verdict_line"] = (
            f"RV19 (b), within-human control: gate not met under amendment 1 (PLAN.md, commit {PLAN_COMMIT}): "
            f"condition {joined(failed)} does not hold. The test stays stopped and no branch is named. Computed: "
            f"{t['exact']['exact_p_as_fraction']}. Nothing was rerun.")
    else:
        exact_p = t["exact"]["exact_p"]
        if exact_p != count_single / 720 or t["exact"]["exact_p_as_fraction"] != f"{count_single}/720":
            stop("the stored exact p of (b) is not its stored count over 720.")
        # rv19_exact_p_six_landmarks.py lines 599-605 (branch_obs_null), 617-618 and 624-626
        rr = t["reading_rule_obs_null"]
        if not rr["the_two_readings_of_the_rule_agree"]:
            stop("the first reading rule gives two answers for (b): 'changes in the second decimal' reads "
                 "differently by rounding and by digit.")
        changes = rr["second_decimal_changes_when_rounded_to_two_decimals"]
        if changes:
            branch_obs_null = ("the exact null median changes obs/null in the second decimal: the manuscript gives "
                               "the exact value and says so")
            line_obs_null = (f"the exact null median changes obs/null in the second decimal "
                             f"({rr['stored']['rounded_to_two_decimals']} to "
                             f"{rr['against_the_exact_median']['rounded_to_two_decimals']}), so the manuscript "
                             "gives the exact value and says so")
        else:
            branch_obs_null = ("obs/null is kept as the deposited scripts define it (the exact null median does not "
                               "change its second decimal)")
            line_obs_null = (f"obs/null stays as the deposited script defines it "
                             f"({rr['stored']['rounded_to_three_decimals']}; second decimal unchanged)")
        below = exact_p < ALPHA
        verdict["exact_p"] = exact_p
        verdict["exact_p_as_fraction"] = t["exact"]["exact_p_as_fraction"]
        verdict["rule_exact_p_and_obs_null"] = "the manuscript reports the exact p; " + branch_obs_null
        verdict["rule_clears_its_null"] = ("exact p below 0.05: said to clear its null, and the exact p is given"
                                           if below else "exact p not below 0.05: not said to clear its null; the "
                                                         "exact p is given")
        line_null = ("exact p below 0.05, so the control is said to clear its null, and the exact p is given"
                     if below else
                     "exact p not below 0.05, so the control is not said to clear its null; the exact p is given")
        n_draws = sum(a["n"] for a in arrays)
        verdict["verdict_line"] = (
            f"RV19 (b), within-human control: gate passed under amendment 1 (PLAN.md, commit {PLAN_COMMIT}): "
            f"1a, RV9's stored run of scripts/15 is reproduced exactly (the stored observed distance, and every one "
            f"of its {n_draws:,} draws equal to the enumerated distance of the same relabeling); "
            f"1b, in double precision the identity relabeling is within {abs(diff):.1e} of the observed distance "
            f"and the count is the same, {count_double}; condition 2 is met. "
            f"Exact p = {count_single}/720 = {exact_p:.4f}. "
            f"First rule: the exact p is reported and {line_obs_null}. "
            f"Third rule: {line_null}. "
            f"As registered the gate was not met (condition 1, by {g['condition_1_abs_difference']:.1e}) and the "
            "test had stopped; nothing was rerun.")
        block["exact_p"] = exact_p
        block["exact_p_as_fraction"] = t["exact"]["exact_p_as_fraction"]
    block["verdict"] = f"verdicts.{key}.under_amendment_1"
    block["test_c"] = ("Amendment 1 applies to test (b). For test (c) the branch stays the one named from the "
                       "scripts/04 computation (verdicts.c_scripts09), which passes the gate as registered; the "
                       "scripts/15 computation (verdicts.c_scripts15) stays as computed. Nothing was evaluated or "
                       "changed for (c).")

    j["verdicts"][key]["under_amendment_1"] = verdict
    j["amendment_1"] = block
    before, after = write_checked(RV19_JSON, j, raw, [("verdicts", key, "under_amendment_1"), ("amendment_1",)])

    print("RV19 (b), gate under amendment 1")
    print(f"  1a  stored observed distance {stored!r}; this run {here!r}; equal: {c1a_distance}")
    for a in arrays:
        print(f"      stored draws, {a['run']} (n = {a['n']}): largest difference from the enumerated distance of "
              f"the same relabeling {a[same]!r}")
    print(f"      -> {c1a}")
    print(f"  1b  double precision: identity minus observed {diff!r} (tolerance {tol!r}): {c1b_identity}")
    print(f"      count at or below the observed, identity included: single {count_single}, double {count_double}: "
          f"{c1b_count}")
    print(f"      -> {c1b}")
    print(f"  2   unchanged -> {c2}")
    print(f"  gate passed: {passed}")
    print("  " + verdict["verdict_line"])
    print(f"  {RV19_JSON.name}: {before:,} -> {after:,} bytes; keys added: verdicts.{key}.under_amendment_1, "
          "amendment_1")


# ----------------------------------------------------------------------------------------------------------------
# Amendment 2: the value reported for the pan-Census pair in RV18
# ----------------------------------------------------------------------------------------------------------------
def signed(x):
    return f"{x:+.3f}"


def interval(pair):
    return f"[{pair[0]:+.3f}, {pair[1]:+.3f}]"


def record_rv18():
    j, raw = load_checked(RV18_JSON)
    if "amendment_2" in j:
        sys.exit("amendment 2 is already recorded in rv18_pan_census_adjusted_genestd.json; nothing written")
    gate = j["gate"]
    if not (gate["passed"] and gate["covariate_table_equals_v3"]):
        stop("the RV18 gate is not recorded as passed with V3's covariate table.")
    fp = j["four_pairs"]
    a, b = fp["pan_census_reading_A"], fp["pan_census_reading_B"]
    pa = j["pan_census"]["reading_A_v3_covariates_as_they_are"]
    pb = j["pan_census"]["reading_B_smaller_of_the_four_cell_counts"]
    fields = ("n", "adjusted", "adjusted_ci95", "adjusted_rounded", "adjusted_ci95_rounded", "interval_excludes_zero")
    if any(a[f] != pa[f] for f in fields) or any(b[f] != pb[f] for f in fields):
        stop("the two places of the JSON that hold a reading of the pan-Census pair differ.")
    counting = [p["pair"] for p in fp["three_one_arm_pairs"] if p["interval_excludes_zero"]]
    if a["interval_excludes_zero"]:
        counting.append(a["pair"])
    k = len(counting)
    if k != fp["k_reading_A"]:
        stop("the count of pairs whose adjusted interval excludes zero is not the stored k of reading A.")
    k_b = fp["k_reading_B"]
    gate_values = [gate["pairs"][name]["adjusted_rounded"] for name in ("Sun2023", "PanSci", "CellHint")]
    variants = j["pan_census"]["context_no_rule_reads_it"]
    variant_names = [name for name, v in variants.items() if isinstance(v, dict)]

    verdict_line = (
        f"RV18: gate passed (the same function returns V3's {gate_values[0]:.3f}, {gate_values[1]:.3f} and "
        f"{gate_values[2]:.3f} with their intervals; the covariate table equals V3's). "
        f"The value reported for the pan-Census pair is reading A, V3's covariate table as it is, fixed by "
        f"amendment 2 (PLAN.md, commit {PLAN_COMMIT}): adjusted {signed(a['adjusted'])} "
        f"{interval(a['adjusted_ci95'])}, n = {a['n']} (unadjusted {signed(a['unadjusted'])} "
        f"{interval(a['unadjusted_ci95_fisher'])}). "
        f"The interval {'excludes' if a['interval_excludes_zero'] else 'includes'} zero. "
        f"Branch: the agreement holds after adjustment on {k} of the four pairs ({joined(counting)}). "
        f"Reading B ({signed(b['adjusted'])} {interval(b['adjusted_ci95'])}) and the "
        f"{in_words(len(variant_names))} variants stay in the results and are not reported as the adjusted value; "
        + (f"k is {k} under either reading. " if k == k_b else f"k would be {k_b} under reading B. ")
        + "No other wording follows from this test.")

    reported = dict(a)
    reported["copied_from"] = "four_pairs.pan_census_reading_A"
    j["amendment_2"] = {
        "what": "Amendment 2 to PLAN.md fixes which of the two adjusted values is reported for the pan-Census "
                "pair: reading A, V3's covariate table as it is. " + NOTHING_RERUN,
        "recorded_by": THIS + " rv18",
        "recorded": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "plan": f"analysis/redteam/revision/PLAN.md, 'Brief 7, amendment 2 (RV18)', commit {PLAN_COMMIT}",
        "amendment_as_in_PLAN_md": amendment_lines(2, "RV18"),
        "reported_reading": "A: V3's covariate table as it is",
        "reported_for_the_pan_census_pair": reported,
        "not_reported_as_the_adjusted_value": {
            "reading_B_the_smaller_of_the_four_cell_counts": {
                "adjusted_rounded": b["adjusted_rounded"], "adjusted_ci95_rounded": b["adjusted_ci95_rounded"],
                "where": "four_pairs.pan_census_reading_B; pan_census.reading_B_smaller_of_the_four_cell_counts"},
            "the_variants": {
                "adjusted_rounded": {name: variants[name]["adjusted_rounded"] for name in variant_names},
                "where": "pan_census.context_no_rule_reads_it"},
        },
        "k": k,
        "pairs_whose_adjusted_interval_excludes_zero": counting,
        "k_under_reading_B": k_b,
        "the_choice_of_reading_changes_the_branch": bool(k != k_b),
        "branch": f"the agreement holds after adjustment on {k} of the four pairs",
        "verdict_line": verdict_line,
    }
    before, after = write_checked(RV18_JSON, j, raw, [("amendment_2",)])

    print("RV18, amendment 2")
    print(f"  reported for the pan-Census pair: reading A, adjusted {signed(a['adjusted'])} "
          f"{interval(a['adjusted_ci95'])}, n = {a['n']}; interval excludes zero: {a['interval_excludes_zero']}")
    print(f"  k = {k} ({joined(counting)}); k under reading B = {k_b}")
    print("  " + verdict_line)
    print(f"  {RV18_JSON.name}: {before:,} -> {after:,} bytes; key added: amendment_2")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("rv19", "rv18"):
        sys.exit(__doc__)
    {"rv19": record_rv19, "rv18": record_rv18}[sys.argv[1]]()
