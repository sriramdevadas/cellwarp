"""
The canonical files of the paper must be the files of the review copy they were copied from.

Since revision brief 10B the paper's canonical files (texts, tables, figures, fields and the vendored
basal-ganglia results) are byte copies of files that are built elsewhere:
docs/submission/plosone/promotion_map.csv names each source and its canonical path, and
docs/submission/plosone/promote_review_copy.py makes the copies and records them in
docs/submission/plosone/promotion_record.csv.

A copy can drift from its source in two ways: someone edits the canonical file, or someone rebuilds the
review copy and does not promote it. Neither is visible to the other gates, which compare the canonical files
with their mirrors and with pinned md5, not with their sources. This test runs the script's own check, which
copies nothing and fails if any canonical file differs from its source. For the 11 rows whose source is not
tracked (the recomputed basal-ganglia results under the git-ignored data/revision/) the check compares the
canonical file with the md5 of the record instead, so it runs the same way where that folder is absent.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "docs/submission/plosone/promote_review_copy.py"


def test_canonical_files_are_their_sources() -> None:
    assert SCRIPT.is_file(), f"missing: {SCRIPT}"
    # -B: the script is run, not imported, and leaves no bytecode beside itself.
    run = subprocess.run(
        [sys.executable, "-B", str(SCRIPT), "--check"],
        cwd=REPO_ROOT, capture_output=True, text=True,
    )
    assert run.returncode == 0, (
        "a canonical file differs from its source. The findings of "
        "docs/submission/plosone/promote_review_copy.py --check follow; a run without "
        "--check writes the sources over the canonical files again.\n"
        + run.stdout + run.stderr
    )
    assert "CHECK OK" in run.stdout, run.stdout + run.stderr
