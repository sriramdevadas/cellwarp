#!/usr/bin/env python3
"""Brief 10B, Step 5: the four gates, run and recorded.

Runs `sh scripts/run-gates.sh all` from the root of the repository and writes
brief10b_step5_gates.txt beside this file: the commit, the tracked files that differ
from it, the exit status of the run, and for each gate the lines of its output that
count. It changes nothing else and exits with 1 if a gate does not pass. The time
that pytest prints is left out, so that a second run on the same tree writes the
same bytes.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).with_name("brief10b_step5_gates.txt")
GATES = {
    "1": "reproduce/validate.py",
    "2": "pytest -q",
    "3": "scripts/build_submission_packet.py --verify",
    "4": "md5sum -c reproduce/MANUSCRIPT_MD5",
}


def run(cmd):
    return subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)


def main():
    tip = run(["git", "log", "-1", "--format=%h"]).stdout.strip()
    status = run(["git", "status", "--porcelain"]).stdout.splitlines()
    changed = [line for line in status if not line.startswith("??")]
    r = run(["sh", "scripts/run-gates.sh", "all"])

    # the output of each gate: the lines between its heading and the next heading
    part, name = {}, None
    for line in r.stdout.splitlines():
        m = re.match(r"### GATE ([1-4]): ", line)
        if m:
            name = m.group(1)
            part[name] = []
        elif line.startswith("### GATE SUMMARY"):
            name = "summary"
            part[name] = []
        elif name is not None:
            part[name].append(line)
    if sorted(part) != ["1", "2", "3", "4", "summary"]:
        sys.exit(f"the output of the gates is not understood: parts {sorted(part)}")

    g1 = [line.strip() for line in part["1"] if re.search(r"\d+/\d+ passed \| \d+ failed \| \d+ errors", line)]
    marked = sum(line.startswith("  + PASS") for line in part["1"])
    g2 = [re.sub(r" in [0-9.]+s.*$", "", line.strip("= ")) for line in part["2"]
          if re.search(r"\b(passed|failed|error|errors)\b.* in [0-9.]+s", line)]
    g3 = [line.strip() for line in part["3"] if line.startswith("VERIFY")]
    g4 = [line.strip() for line in part["4"] if re.search(r": (OK|FAILED)$", line)]
    if not (len(g1) == 1 and len(g2) == 1 and len(g3) == 1 and g4):
        sys.exit(f"the output of the gates is not understood: {g1} {g2} {g3} {g4}")
    codes = dict(re.findall(r"###   gate ([1-4]) .*: (\d+)$", "\n".join(part["summary"]), flags=re.M))
    if sorted(codes) != ["1", "2", "3", "4"]:
        sys.exit(f"the summary of the gates is not understood: {part['summary']}")

    out = ["Brief 10B, Step 5: the four gates (sh scripts/run-gates.sh all)",
           f"commit: {tip}",
           "tracked files that differ from the commit: " + (", ".join(c[3:] for c in changed) or "none"),
           f"exit status of the run: {r.returncode}",
           f"gate 1, {GATES['1']}: exit status {codes['1']}; {g1[0]}; lines that mark a passed check: "
           f"{marked}",
           f"gate 2, {GATES['2']}: exit status {codes['2']}; {g2[0]}",
           f"gate 3, {GATES['3']}: exit status {codes['3']}; {g3[0]}",
           f"gate 4, {GATES['4']}: exit status {codes['4']}; {sum(x.endswith(': OK') for x in g4)} of {len(g4)} OK"]
    out += [f"    {x}" for x in g4]
    out += [line for line in part["summary"] if line.startswith("### RESULT") or line.startswith("!!!")]
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))
    passed = r.returncode == 0 and all(v == "0" for v in codes.values())
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
