#!/usr/bin/env python3
"""Promotion of the review copy: write each file of the revised paper over its canonical file, as a byte copy.

The revised paper is built under docs/submission/plosone/revision/ (the review copy) by the scripts that lie
there; they are the producers of the revised paper and stay where they are. This script builds nothing. It reads
one map, docs/submission/plosone/promotion_map.csv, and for each row copies the bytes of the source over the
canonical path, so that the canonical names of the repository go on naming the paper.

    promotion_map.csv       review_path, canonical_path, kind, item, source_tracked, place
    promotion_record.csv    review_path, canonical_path, bytes, md5, md5_of_the_canonical_file_before

Usage, from anywhere:

    python docs/submission/plosone/promote_review_copy.py            copy, then write the record
    python docs/submission/plosone/promote_review_copy.py --check    copy nothing; fail if a canonical file
                                                                      differs from its source

What a run does. It first reads every row, and stops before it writes anything if a source is missing. Then, for
each row whose canonical file does not exist yet or has other bytes than the source, it writes the bytes of the
source to the canonical path and reads them back; a copy that does not have the md5 of its source ends the run
with status 1. It then writes promotion_record.csv: one row for each row of the map, with the size and the md5 of
the pair and the md5 that the canonical file had before promotion first replaced it ("new" where there was none).
A second run changes nothing: a canonical file that already has the bytes of its source is left alone, and the md5
"before" of a row is always kept from the record once the record has the row.

What --check does. It copies nothing and writes nothing. For each row the canonical file must have the size and
the md5 of the record. For a row whose source is tracked (source_tracked = yes) the canonical file must also equal
its source byte for byte. For a row whose source is not tracked (the 11 recomputed basal-ganglia results, which lie
in the git-ignored folder data/revision/bg_mirror_counts_log1p/) the canonical file is compared with the md5 of the
record instead, so that the check also runs where that folder is absent; if the source is there and differs from
the record, the check says so and does not fail on it. tests/test_promotion_sync.py runs this check.

A run where a source that is not tracked is absent leaves its canonical file alone, if that file is the file of
the record, and fails otherwise.

Written for revision brief 10B (PONE-D-26-42571). The rule it carries out is rule (1) of the block of that brief in
analysis/redteam/revision/PLAN.md: a canonical file of the paper is replaced only by a byte copy of the file of the
review copy that the author signed off, and the md5 of every pair is recorded.
"""
import argparse
import csv
import hashlib
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent                 # docs/submission/plosone
REPO_ROOT = HERE.parent.parent.parent
MAP_NAME = Path("docs") / "submission" / "plosone" / "promotion_map.csv"
RECORD_NAME = Path("docs") / "submission" / "plosone" / "promotion_record.csv"

MAP_FIELDS = ["review_path", "canonical_path", "kind", "item", "source_tracked", "place"]
RECORD_FIELDS = ["review_path", "canonical_path", "bytes", "md5", "md5_of_the_canonical_file_before"]
NEW = "new"


class PromotionError(Exception):
    """The map, the record or a file is not as the promotion needs it."""


def md5_of(data):
    return hashlib.md5(data).hexdigest()


def inside(root, relative):
    """The path of a row under the root; a row may not name a place outside it."""
    if not relative or relative.startswith("/") or ".." in Path(relative).parts:
        raise PromotionError("not a path inside the repository: %r" % relative)
    return root / relative


def read_map(root):
    path = root / MAP_NAME
    if not path.is_file():
        raise PromotionError("the map is missing: %s" % MAP_NAME)
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != MAP_FIELDS:
            raise PromotionError("%s: columns %s, expected %s" % (MAP_NAME, reader.fieldnames, MAP_FIELDS))
        rows = list(reader)
    if not rows:
        raise PromotionError("%s has no rows" % MAP_NAME)
    for column in ("review_path", "canonical_path"):
        counts = Counter(row[column] for row in rows)
        twice = sorted(name for name, n in counts.items() if n > 1)
        if twice:
            raise PromotionError("%s: %s named more than once: %s" % (MAP_NAME, column, twice))
    sources = {row["review_path"] for row in rows}
    for row in rows:
        inside(root, row["review_path"])
        inside(root, row["canonical_path"])
        if row["source_tracked"] not in ("yes", "no"):
            raise PromotionError("%s: source_tracked is %r for %s" % (MAP_NAME, row["source_tracked"],
                                                                      row["canonical_path"]))
        if row["canonical_path"] in sources:
            raise PromotionError("%s: %s is a canonical path and a source" % (MAP_NAME, row["canonical_path"]))
    return rows


def read_record(root):
    """The record as a dict by canonical path; empty if no record exists yet."""
    path = root / RECORD_NAME
    if not path.is_file():
        return {}
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != RECORD_FIELDS:
            raise PromotionError("%s: columns %s, expected %s" % (RECORD_NAME, reader.fieldnames, RECORD_FIELDS))
        return {row["canonical_path"]: row for row in reader}


def write_record(root, rows):
    with open(root / RECORD_NAME, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=RECORD_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def promote(root):
    """Copy every source over its canonical path and write the record. Returns the exit status."""
    rows = read_map(root)
    old = read_record(root)
    # First every row is read and its action decided; nothing is written until all rows are known to be in order.
    plan = []
    for row in rows:
        source = inside(root, row["review_path"])
        canonical = inside(root, row["canonical_path"])
        known = old.get(row["canonical_path"])
        if known is not None and known["review_path"] != row["review_path"]:
            known = None                       # the row has another source than the record: a new pair
        before = canonical.read_bytes() if canonical.is_file() else None
        if not source.is_file():
            if row["source_tracked"] == "no" and known and before is not None and md5_of(before) == known["md5"]:
                plan.append((row, None, dict(known),
                             "left alone (the source is not here; the canonical file is the file of the record)"))
                continue
            raise PromotionError("the source is missing: %s (nothing was written)" % row["review_path"])
        data = source.read_bytes()
        if before is None:
            action = "written (new file)"
        elif before == data:
            action = "already equal to its source"
        else:
            action = "replaced (other bytes)"
        if known is not None:
            before_md5 = known["md5_of_the_canonical_file_before"]      # kept from the first run
        else:
            before_md5 = NEW if before is None else md5_of(before)
        entry = {"review_path": row["review_path"], "canonical_path": row["canonical_path"],
                 "bytes": str(len(data)), "md5": md5_of(data), "md5_of_the_canonical_file_before": before_md5}
        plan.append((row, data, entry, action))
    record = []
    done = Counter()
    by_kind = {}
    for row, data, entry, action in plan:
        if data is not None:
            canonical = inside(root, row["canonical_path"])
            if action != "already equal to its source":
                canonical.parent.mkdir(parents=True, exist_ok=True)
                canonical.write_bytes(data)
            back = canonical.read_bytes()
            if md5_of(back) != entry["md5"] or len(back) != len(data):
                raise PromotionError("the copy does not have the md5 of its source: %s is %s, %s is %s"
                                     % (row["canonical_path"], md5_of(back), row["review_path"], entry["md5"]))
        record.append(entry)
        done[action] += 1
        by_kind.setdefault(row["kind"], Counter())[action] += 1
    write_record(root, record)
    print("PROMOTION: %d rows of %s" % (len(rows), MAP_NAME))
    for action, n in sorted(done.items()):
        print("  %-44s %3d" % (action, n))
    print("  by kind:")
    for kind in sorted(by_kind):
        print("    %-32s %s" % (kind, "; ".join("%s %d" % (a, n) for a, n in sorted(by_kind[kind].items()))))
    print("  record written: %s, %d rows" % (RECORD_NAME, len(record)))
    return 0


def check(root):
    """Copy nothing. Returns 0 if every canonical file is its source (or the file of the record), else 1."""
    rows = read_map(root)
    record = read_record(root)
    problems = []
    notes = []
    by_source = by_record = 0
    if not record:
        problems.append("the record is missing or empty: %s" % RECORD_NAME)
    extra = sorted(set(record) - {row["canonical_path"] for row in rows})
    for name in extra:
        problems.append("the record has a row that the map does not have: %s" % name)
    for row in rows:
        name = row["canonical_path"]
        canonical = inside(root, name)
        source = inside(root, row["review_path"])
        known = record.get(name)
        if not canonical.is_file():
            problems.append("the canonical file is missing: %s" % name)
            continue
        data = canonical.read_bytes()
        digest = md5_of(data)
        if known is None:
            if record:
                problems.append("the record has no row for %s" % name)
        elif known["review_path"] != row["review_path"]:
            problems.append("%s: the record names the source %s, the map %s" % (name, known["review_path"],
                                                                                row["review_path"]))
        elif known["md5"] != digest or known["bytes"] != str(len(data)):
            problems.append("%s: md5 %s and %d bytes, the record gives %s and %s bytes"
                            % (name, digest, len(data), known["md5"], known["bytes"]))
        if row["source_tracked"] == "yes":
            if not source.is_file():
                problems.append("the source is missing: %s" % row["review_path"])
            elif source.read_bytes() != data:
                problems.append("%s differs from its source %s (md5 %s against %s)"
                                % (name, row["review_path"], digest, md5_of(source.read_bytes())))
            else:
                by_source += 1
        else:
            by_record += 1
            if source.is_file() and source.read_bytes() != data:
                notes.append("%s: the source %s is here and has other bytes than the canonical file; the record "
                             "decides for a source that is not tracked" % (name, row["review_path"]))
    for note in notes:
        print("NOTE: " + note)
    if problems:
        print("CHECK FAILED: %d findings in %d rows of %s" % (len(problems), len(rows), MAP_NAME))
        for problem in problems:
            print("  - " + problem)
        return 1
    print("CHECK OK: %d of %d canonical files are their sources (%d equal to the tracked source byte for byte and "
          "to the record; %d, whose source is not tracked, equal to the md5 of the record)"
          % (by_source + by_record, len(rows), by_source, by_record))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Copy the review copy over the canonical files, or check the copies.")
    parser.add_argument("--check", action="store_true",
                        help="copy nothing; fail if a canonical file differs from its source")
    parser.add_argument("--root", type=Path, default=REPO_ROOT,
                        help="the root of the repository (default: the repository that holds this script)")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        return check(root) if args.check else promote(root)
    except PromotionError as error:
        print("ERROR: %s" % error)
        return 1


if __name__ == "__main__":
    sys.exit(main())
