#!/usr/bin/env python3
"""Brief 10B, Step 1, item 1: the sources of the 11 vendored basal-ganglia files.

Reads only. Writes one record beside itself, brief10b_step1_bg_check.txt, and prints it.

The 11 files of docs/submission/plosone/figures/bg_results/ are replaced by their recomputed counterparts in
data/revision/bg_mirror_counts_log1p/ (rows of docs/submission/plosone/promotion_map.csv whose source is marked as
not tracked). Before they are copied, each source is checked

  (a) against the sha256 list of the safety copy, ~/Downloads/revision_bg_recomputed_results.sha256.txt, written by
      the 10B lookup (Step 0b), and
  (b) because the basal-ganglia repository is no longer at bf562d2, against the file of the same path in that
      repository, which must have the same bytes; its commit is recorded.

The basal-ganglia repository is only read: git is run there with --no-optional-locks and with the verbs log, status
and ls-files, and the 11 files are opened for reading. Exit status 0: every source is the file of the safety copy
and the file of the repository. Exit status 1: stop.
"""
import csv
import hashlib
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
MAP = ROOT / "docs" / "submission" / "plosone" / "promotion_map.csv"
OUT = HERE / "brief10b_step1_bg_check.txt"
MIRROR = "data/revision/bg_mirror_counts_log1p/"
SAFETY = Path.home() / "Downloads" / "revision_bg_recomputed_results.sha256.txt"
BG_REPO = Path.home() / "cellwarp_plans" / "cellwarp-basal-ganglia"
COMMIT_OF_THE_LOOKUPS = "bf562d2"


def tilde(path):
    return str(path).replace(str(Path.home()), "~")


def bg_git(*args):
    out = subprocess.run(["git", "--no-optional-locks", "-C", str(BG_REPO)] + list(args), capture_output=True,
                         text=True, check=True)
    return out.stdout


def main():
    lines = []
    failures = []

    def say(text=""):
        lines.append(text)

    with open(MAP, newline="", encoding="utf-8") as handle:
        rows = [row for row in csv.DictReader(handle) if row["source_tracked"] == "no"]
    safety = {}
    for line in SAFETY.read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or not line.strip():
            continue
        digest, name = line.split("  ", 1)
        safety[name] = digest
    head = bg_git("log", "-1", "--format=%h %ad %s", "--date=iso").strip()
    commit = head.split()[0]
    status = bg_git("status", "--porcelain", "--branch").splitlines()
    dirty = [s for s in status if not s.startswith("##")]
    inner = [row["review_path"][len(MIRROR):] for row in rows]
    tracked_there = set(bg_git("ls-files", "--", *inner).split("\n"))

    say("Brief 10B, Step 1, item 1: the sources of the vendored basal-ganglia files.")
    say("Written by analysis/redteam/revision/brief10b_step1_bg_check.py.")
    say()
    say("Rows of promotion_map.csv whose source is not tracked: %d." % len(rows))
    say("The safety list: %s, %d sums (the archive and its members)." % (tilde(SAFETY), len(safety)))
    say("The basal-ganglia repository: %s" % tilde(BG_REPO))
    say("  commit %s" % head)
    say("  branch line of git status: %s; lines of changes: %d" % (status[0] if status else "(none)", len(dirty)))
    say("  it is %s the commit of the lookups (%s)." % ("at" if commit == COMMIT_OF_THE_LOOKUPS else "no longer at",
                                                       COMMIT_OF_THE_LOOKUPS))
    say()
    say("For each vendored file: the source in the mirror (under %s), its bytes and md5, whether its sha256 is the"
        % MIRROR)
    say("one of the safety list, whether the file of the same path in the basal-ganglia repository is tracked there")
    say("and has the same bytes, and whether the vendored file as it stands now already has those bytes.")
    say()
    equal_now = 0
    for row, name in zip(rows, inner):
        source = ROOT / row["review_path"]
        data = source.read_bytes()
        sha = hashlib.sha256(data).hexdigest()
        in_list = safety.get(name)
        ok_list = in_list == sha
        if not ok_list:
            failures.append("%s: sha256 %s, the safety list gives %s" % (name, sha, in_list))
        there = BG_REPO / name
        ok_tracked = name in tracked_there
        ok_repo = there.is_file() and there.read_bytes() == data
        if not ok_tracked:
            failures.append("%s: not tracked in the basal-ganglia repository" % name)
        if not ok_repo:
            failures.append("%s: the file of the basal-ganglia repository does not have the bytes of the mirror"
                            % name)
        canonical = ROOT / row["canonical_path"]
        same_now = canonical.read_bytes() == data
        equal_now += same_now
        say("  %s" % row["canonical_path"].rsplit("/", 1)[1])
        say("    source %-62s %7d bytes  md5 %s" % (name, len(data), hashlib.md5(data).hexdigest()))
        say("    sha256 %s  safety list: %s; repository: %s, %s; vendored file now: %s"
            % (sha, "equal" if ok_list else "NOT EQUAL", "tracked" if ok_tracked else "NOT TRACKED",
               "same bytes" if ok_repo else "OTHER BYTES", "same bytes" if same_now else "other bytes"))
    say()
    say("Vendored files that already have the bytes of their source: %d of %d." % (equal_now, len(rows)))
    if dirty:
        failures.append("the basal-ganglia repository has %d lines of changes in git status" % len(dirty))
    if failures:
        say("RESULT: the sources do NOT hold (%d findings):" % len(failures))
        for failure in failures:
            say("  - " + failure)
    else:
        say("RESULT: each of the %d sources has the sha256 of the safety list and the bytes of the file of the same"
            % len(rows))
        say("path in the basal-ganglia repository at %s, where all %d are tracked and the tree is clean." % (
            commit, len(rows)))
    text = "\n".join(lines) + "\n"
    OUT.write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
