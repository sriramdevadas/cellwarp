"""L4 helper (session data, not a tracked script): check every file:line citation and quoted snippet of the subagent's
draft against the file it cites. A snippet is 'exact' when its whitespace-normalised text is in the cited line(s),
'near' when it is within 6 lines of them, 'file' when it is elsewhere in the file, 'missing' otherwise."""
import csv, json, re, sys
from pathlib import Path
REPO = Path("/Users/raxraja/cellwarpnext/cellwarp")
DRAFT = Path(sys.argv[1])
OUT = Path(sys.argv[2])
CIT = re.compile(r"(?P<path>(?:~|\.venv|[A-Za-z0-9_])[A-Za-z0-9_./~-]*\.(?:py|md|txt|json|csv|sh|cff|yml|toml|R|r|log|gitignore))?:(?P<l1>\d+)(?:\s*-\s*(?P<l2>\d+))?")
SNIP = re.compile(r"`([^`]+)`|\"([^\"]{4,})\"")
norm = lambda s: re.sub(r"\s+", " ", s).strip()
loose = lambda s: re.sub(r"\s+", "", s)
cache = {}
def lines_of(p):
    if p not in cache:
        cache[p] = p.read_text(encoding="utf-8", errors="replace").split("\n") if p.exists() and p.stat().st_size < 8_000_000 else None
    return cache[p]
import subprocess
TRACKED = subprocess.run(["git", "-C", str(REPO), "ls-files"], capture_output=True, text=True).stdout.split("\n")
BYNAME = {}
for t in TRACKED:
    BYNAME.setdefault(t.rsplit("/", 1)[-1], []).append(t)
def resolve(name):
    """All candidate files for a cited name: the path itself, or every tracked file with that basename."""
    if name.startswith("~"):
        return [Path(name.replace("~", str(Path.home()), 1))]
    if (REPO / name).exists():
        return [REPO / name]
    return [REPO / t for t in BYNAME.get(name.rsplit("/", 1)[-1], [])] or [REPO / name]
rows = list(csv.DictReader(open(DRAFT)))
perrow = {}
report, tot = [], {"exact": 0, "near": 0, "file": 0, "missing": 0, "unresolved_file": 0, "citations": 0, "line_out_of_range": 0}
for i, r in enumerate(rows):
    seen = []                                       # files named so far in this row, most recent last
    for field in ("script", "source", "acquisition_code", "matrix_read", "intermediate_files", "normalization_code", "integer_check_in_code", "what_docs_say", "cells_on_disk", "concern", "notes"):
        txt = r[field]
        ms = list(CIT.finditer(txt))
        for j, m in enumerate(ms):
            if m.group("path"):
                for c in resolve(m.group("path")):
                    if c in seen:
                        seen.remove(c)
                    seen.append(c)
                cands = resolve(m.group("path"))
            else:
                cands = list(reversed(seen))        # a bare ":N" refers to a file named earlier; try the most recent first
            if not cands:
                continue
            tot["citations"] += 1
            seg = txt[m.end(): ms[j + 1].start() if j + 1 < len(ms) else len(txt)]
            l1 = int(m.group("l1")); l2 = int(m.group("l2") or l1)
            pieces = [loose(x) for sm in SNIP.finditer(seg) for x in re.split(r"\s*(?:\.\.\.|…)\s*", sm.group(1) or sm.group(2)) if len(loose(x)) >= 6]
            raw = [norm(x) for sm in SNIP.finditer(seg) for x in re.split(r"\s*(?:\.\.\.|…)\s*", sm.group(1) or sm.group(2)) if len(loose(x)) >= 6]
            best = None
            for cur in cands:
                L = lines_of(cur)
                if L is None:
                    res = ("unresolved_file", cur, []); 
                elif l2 > len(L):
                    res = ("line_out_of_range", cur, [])
                else:
                    exact = loose(" ".join(L[l1 - 1:l2])); near = loose(" ".join(L[max(0, l1 - 7):l2 + 6])); whole = loose(" ".join(L))
                    sts = ["exact" if p in exact else "near" if p in near else "file" if p in whole else "missing" for p in pieces]
                    res = ("ok" if all(x == "exact" for x in sts) else "partial", cur, sts)
                if best is None or (res[0] == "ok" and best[0] != "ok") or (best[0] in ("unresolved_file", "line_out_of_range") and res[0] == "partial"):
                    best = res
                if res[0] == "ok":
                    break
            st0, cur, sts = best
            rel = str(cur.relative_to(REPO)) if str(cur).startswith(str(REPO)) else str(cur)
            if st0 in ("unresolved_file", "line_out_of_range"):
                tot[st0] += 1
                report.append({"row": i, "dataset": r["dataset"], "field": field, "cite": f"{rel}:{l1}" + (f"-{l2}" if l2 != l1 else ""), "status": st0, "n_snippets": len(pieces)})
                continue
            for stx, piece in zip(sts, raw):
                tot[stx] += 1
                perrow.setdefault(i, {"exact": 0, "near": 0, "file": 0, "missing": 0})[stx] += 1
                if stx != "exact":
                    L = lines_of(cur); where = None; p = loose(piece)
                    for k in range(len(L)):
                        if p[:30] in loose(" ".join(L[k:k + 12])) and p[:12] in loose(L[k]):
                            where = k + 1; break
                    report.append({"row": i, "dataset": r["dataset"], "field": field, "cite": f"{rel}:{l1}" + (f"-{l2}" if l2 != l1 else ""), "status": stx, "found_at_line": where, "snippet": piece[:170]})
json.dump({"totals": tot, "per_row": {str(k): v for k, v in sorted(perrow.items())}, "not_exact": report}, open(OUT, "w"), indent=1)
print(json.dumps(tot))
for x in report:
    print(x)
