#!/usr/bin/env python3
"""
brief10a_pass5_stale_checklist.py -- the checklist of stale values over the fifth build (brief 10A, fifth pass).

Runs brief10a_stale_checklist.py as it is on the files of the fifth build and writes the result under its own
name, analysis/redteam/revision/stale_checklist_brief10a_pass5.csv, so that the records of the earlier passes
(stale_checklist_brief10a.csv, stale_checklist_brief10a_pass2.csv, stale_checklist_brief10a_pass3.csv,
stale_checklist_brief10a_pass4.csv) stay as committed. The rules are those in the header of that script; nothing
of them is changed here.

Usage:  .venv/bin/python -I -B analysis/redteam/revision/brief10a_pass5_stale_checklist.py
"""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import brief10a_stale_checklist as first  # noqa: E402

if __name__ == "__main__":
    first.OUT = HERE / "stale_checklist_brief10a_pass5.csv"
    sys.exit(first.main())
