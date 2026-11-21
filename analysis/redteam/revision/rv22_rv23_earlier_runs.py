#!/usr/bin/env python3
"""rv22_rv23_earlier_runs.py: a record for RV22 and RV23 (brief 8, closing pass). It computes nothing.

While the lookup of step 5 was being made, copies of the four result files that RV22 and RV23 were run to produce
turned up outside the repository, in two working folders under the home folder (~/scratchpad/w2 and ~/scratchpad/w3),
dated 2 August 2026, beside earlier copies of the four scripts and the census file. Amendment 4 was written on the
understanding that no stored run exists; in the repository none does.

This script only compares files. For each of the four result files it records where the earlier copy is, its size,
date and sha256, and whether the file of this pass is the same: byte for byte, or, where it is not, in every field
other than the run times that the script records. For each of the four scripts it compares the earlier copy with the
tracked one statement by statement (docstrings and comments apart) and lists the statements that differ. It reads the
earlier files where they are and writes only rv22_rv23_earlier_runs.json beside itself.

Run from the clone root:
    .venv/bin/python -I -B analysis/redteam/revision/rv22_rv23_earlier_runs.py
"""
import sys

sys.dont_write_bytecode = True

import ast
import datetime
import difflib
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CC = REPO / "analysis/conserved_contribution"
W2, W3 = Path.home() / "scratchpad/w2", Path.home() / "scratchpad/w3"
RESULTS = {"block2_w3_results.json": (W3, "RV22"), "block1_form_a_results.json": (W2, "RV23"),
           "block3_form_b_results.json": (W2, "RV23"), "item1_retention_results.json": (W2, "RV23")}
SCRIPTS = {"block2_w3_tfcensus.py": W3, "block1_form_a.py": W2, "block3_form_b.py": W2, "item1_retention.py": W2}
CENSUS = "DatabaseExtract_v_1.01.csv"
RUN_TIME_KEYS = {"sec", "wall_sec"}
OUT = HERE / "rv22_rv23_earlier_runs.json"
CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append({"check": name, "ok": bool(ok), "detail": detail if isinstance(detail, str) else repr(detail)})
    if not ok:
        print(f"CHECK FAILED: {name} | {detail}")
    return bool(ok)


def tilde(p):
    p = Path(p)
    try:
        return str(p.resolve().relative_to(REPO))
    except ValueError:
        return "~/" + str(p.resolve().relative_to(Path.home()))


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def when(p):
    return datetime.datetime.fromtimestamp(Path(p).stat().st_mtime).strftime("%Y-%m-%d %H:%M")


def differences(a, b, path=""):
    """Paths at which two parsed JSON documents differ, run-time fields apart."""
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            if k in RUN_TIME_KEYS:
                continue
            if k not in a or k not in b:
                out.append(f"{path}.{k} (in one file only)")
            else:
                out += differences(a[k], b[k], f"{path}.{k}")
        return out
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{path} (lengths {len(a)} and {len(b)})"]
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in differences(x, y, f"{path}[{i}]")]
    return [] if a == b else [f"{path}: {a!r} and {b!r}"]


def run_times(o, path=""):
    if isinstance(o, dict):
        return [(f"{path}.{k}", v) for k, v in o.items() if k in RUN_TIME_KEYS] + \
               [x for k, v in o.items() if k not in RUN_TIME_KEYS for x in run_times(v, f"{path}.{k}")]
    if isinstance(o, list):
        return [x for i, v in enumerate(o) for x in run_times(v, f"{path}[{i}]")]
    return []


def statements(path):
    """The top-level statements of a script, without its docstring: (structure, source text)."""
    src = Path(path).read_text(encoding="utf-8")
    body = ast.parse(src).body
    if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) \
            and isinstance(body[0].value.value, str):
        body = body[1:]
    return [(ast.dump(n), ast.get_source_segment(src, n)) for n in body]


def main():
    out = {
        "what": "A record for RV22 and RV23: the result files and scripts of 2 August 2026 found outside the repository, "
                "compared with the files of this pass. Nothing is computed.",
        "script": tilde(__file__),
        "date": datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z"),
        "where_the_earlier_files_are": [tilde(W2), tilde(W3)],
        "note": "Neither folder is in a repository. Nothing was written there and nothing copied from there.",
    }
    files = {}
    for name, (folder, test) in RESULTS.items():
        earlier, now = folder / name, CC / name
        copy = HERE / ("rv23_" + name) if test == "RV23" else None
        rec = {"test": test, "earlier_file": tilde(earlier), "earlier_file_exists": earlier.exists(),
               "file_of_this_pass": tilde(now)}
        if not (earlier.exists() and now.exists()):
            check(f"{name}: both files are on disk", False, f"{earlier.exists()}, {now.exists()}")
            files[name] = rec
            continue
        a, b = json.loads(earlier.read_text(encoding="utf-8")), json.loads(now.read_text(encoding="utf-8"))
        same_bytes = sha256(earlier) == sha256(now)
        diffs = differences(a, b)
        ta, tb = run_times(a), run_times(b)
        rec.update({
            "earlier_bytes": earlier.stat().st_size, "earlier_modified": when(earlier), "earlier_sha256": sha256(earlier),
            "this_pass_bytes": now.stat().st_size, "this_pass_sha256": sha256(now),
            "identical_byte_for_byte": same_bytes,
            "fields_that_differ_run_times_apart": diffs, "identical_in_every_field_but_run_times": not diffs,
            "run_time_fields": len(tb),
            "run_time_fields_that_differ": sum(1 for (p, x), (q, y) in zip(ta, tb) if x != y) if len(ta) == len(tb) else None,
        })
        if copy is not None:
            rec["copy_in_this_folder"] = tilde(copy)
            rec["copy_is_the_file_of_this_pass"] = sha256(copy) == sha256(now)
            check(f"{name}: the copy in this folder is the file of this pass", rec["copy_is_the_file_of_this_pass"])
        else:
            rv22 = json.loads((HERE / "rv22_tf_census_nulls.json").read_text(encoding="utf-8"))
            rec["held_in_full_in"] = tilde(HERE / "rv22_tf_census_nulls.json") + " (key block2_w3_results)"
            rec["that_copy_equals_the_earlier_file"] = rv22["block2_w3_results"] == a
            check(f"{name}: its content in rv22_tf_census_nulls.json equals the earlier file", rec["that_copy_equals_the_earlier_file"])
        check(f"{name}: the file of this pass equals the earlier file in every field but run times", not diffs, diffs[:5])
        files[name] = rec
    out["result_files"] = files

    scripts = {}
    for name, folder in SCRIPTS.items():
        earlier, tracked = folder / name, CC / name
        rec = {"earlier_copy": tilde(earlier), "earlier_copy_exists": earlier.exists(), "tracked": tilde(tracked)}
        if earlier.exists():
            sa, sb = statements(earlier), statements(tracked)
            sm = difflib.SequenceMatcher(a=[x[0] for x in sa], b=[x[0] for x in sb], autojunk=False)
            changed = []
            for tag, i1, i2, j1, j2 in sm.get_opcodes():
                if tag != "equal":
                    changed.append({"earlier": [s.replace(str(Path.home()), "~")[:400] for _, s in sa[i1:i2]],
                                    "tracked": [s[:400] for _, s in sb[j1:j2]]})
            rec.update({"earlier_modified": when(earlier), "earlier_sha256": sha256(earlier), "tracked_sha256": sha256(tracked),
                        "top_level_statements": [len(sa), len(sb)], "groups_of_statements_that_differ": len(changed),
                        "statements_that_differ": changed})
        scripts[name] = rec
    out["scripts"] = scripts
    out["scripts_note"] = ("Each tracked script says in its header that only its path constants differ from the version that "
                           "produced the printed values. The comparison above is of statements, so docstrings and comments are "
                           "left out; what it lists is every statement that differs.")

    c_earlier, c_gate3 = W3 / CENSUS, REPO / "data/redteam_gate3/step0/tf" / CENSUS
    record = json.loads((REPO / "analysis/redteam/gate3/r5c_tf_genes_by_dataset.json").read_text(encoding="utf-8"))
    out["census_file"] = {
        "earlier_copy": tilde(c_earlier), "earlier_copy_exists": c_earlier.exists(),
        "earlier_modified": when(c_earlier) if c_earlier.exists() else None,
        "earlier_sha256": sha256(c_earlier) if c_earlier.exists() else None,
        "copy_read_by_RV22": tilde(c_gate3), "sha256_of_that_copy": sha256(c_gate3),
        "sha256_in_the_gate_3_record": record["source"]["sha256"][CENSUS],
    }
    if c_earlier.exists():
        check("the census file beside the earlier run is the file RV22 read and the gate 3 record names",
              out["census_file"]["earlier_sha256"] == out["census_file"]["sha256_of_that_copy"] == record["source"]["sha256"][CENSUS])
    out["checks"] = CHECKS
    out["checks_failed"] = sum(1 for c in CHECKS if not c["ok"])
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    for name, r in files.items():
        print(f"{name}: earlier {r.get('earlier_modified')} | byte for byte {r.get('identical_byte_for_byte')} | every field but run "
              f"times {r.get('identical_in_every_field_but_run_times')} | run-time fields that differ {r.get('run_time_fields_that_differ')} "
              f"of {r.get('run_time_fields')}")
    for name, r in scripts.items():
        print(f"{name}: statements {r.get('top_level_statements')} | groups that differ {r.get('groups_of_statements_that_differ')}")
        for g in r.get("statements_that_differ", []):
            print("    earlier:", " || ".join(s.replace(chr(10), " ")[:150] for s in g["earlier"]))
            print("    tracked:", " || ".join(s.replace(chr(10), " ")[:150] for s in g["tracked"]))
    print("census file:", out["census_file"]["earlier_sha256"] == out["census_file"]["sha256_of_that_copy"])
    print(f"wrote {tilde(OUT)} | checks {len(CHECKS)}, failed {out['checks_failed']}")


if __name__ == "__main__":
    main()
