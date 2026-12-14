#!/usr/bin/env python3
"""Build the two deposit archives of this repository from a commit, by the rules of DEPOSIT_MANIFEST.md.

    python scripts/build_deposit_archives.py COMMIT OUT_DIR [--list-only] [--without-redteam-exclusion]

COMMIT is any name of a commit; OUT_DIR is a folder outside the repository (it is made if it is not there).
Everything is read from the committed blobs of COMMIT. The work tree is not read, so uncommitted changes and
untracked files never enter a listing or an archive.

The two selections, as the manifest states them:

  CODE     every tracked file of the commit (the list that `git ls-files` gives at that commit).
  OUTPUTS  all tracked files under output/ except the .gitkeep placeholders; all files under figures/; and the
           data-type result files under analysis/ (.csv, .json, .npy, .png, .tsv, .npz), except the ortholog
           reference table and except everything under analysis/redteam/.

What a run writes into OUT_DIR, <c> being the first seven characters of the commit:

  deposit_listing_<c>.csv   one row for each tracked file: path, bytes, sha256, in_code, in_outputs
  cellwarp-code-<c>.zip     git archive --format=zip -9 --prefix=cellwarp-code-<c>/ COMMIT
  cellwarp-data-<c>.zip     the same command, with the prefix cellwarp-data-<c>/ and the paths of the
                            OUTPUTS selection

Each archive is then read back: its list of paths without the prefix must equal the selection, every entry
must have the bytes and the sha256 of its row in the listing, the checksums that the archive stores for its
entries must hold, every folder entry must be a folder of a file of the selection, and the comment of the
archive must be the commit. For each archive the run prints its entries (git archive writes one for each
file and one for each folder), bytes, md5 and sha256. The status is 0 only if every check holds. An archive
that is already in OUT_DIR is not written over: the run stops.

--list-only writes the listing, prints the counts and builds no archive. --without-redteam-exclusion applies
the OUTPUTS rule as it stood before version 3 of the outputs record, without the exclusion of
analysis/redteam/; with --list-only it repeats the count of a published version at its commit (717 files at
5e77414, version 2), which is how the rule is checked before it is used.

An archive depends on the commit and on the version of git that writes it: the entries carry the time of the
commit, so a second run with the same git gives the same bytes.
"""
import argparse
import csv
import hashlib
import subprocess
import sys
import zipfile
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_SUFFIXES = (".csv", ".json", ".npy", ".png", ".tsv", ".npz")
ORTHOLOG_TABLE = "analysis/mouse_lemur/biomart_mouse_lemur_human_orthologs.csv"
REDTEAM = "analysis/redteam/"
PLACEHOLDER = ".gitkeep"


class DepositError(Exception):
    """The commit, the folder or an archive is not as the build needs it."""


def git(*args, binary=False):
    done = subprocess.run(("git",) + args, cwd=REPO_ROOT, capture_output=True)
    if done.returncode != 0:
        raise DepositError("git %s: %s" % (" ".join(args[:3]), done.stderr.decode("utf-8", "replace").strip()))
    return done.stdout if binary else done.stdout.decode("utf-8")


def in_outputs(path, redteam_exclusion=True):
    """The OUTPUTS rule of the manifest for one tracked path."""
    if path.rsplit("/", 1)[-1] == PLACEHOLDER:
        return False
    if path.startswith("output/") or path.startswith("figures/"):
        return True
    if path.startswith("analysis/"):
        if path == ORTHOLOG_TABLE:
            return False
        if redteam_exclusion and path.startswith(REDTEAM):
            return False
        return path.endswith(DATA_SUFFIXES)
    return False


def tracked_files(commit):
    """(path, blob id) of every tracked file of the commit, in the order of git."""
    out = []
    for entry in git("ls-tree", "-r", "-z", "--full-tree", commit).split("\0"):
        if not entry:
            continue
        meta, path = entry.split("\t", 1)
        mode, kind, blob = meta.split()
        if kind != "blob":
            raise DepositError("%s is a %s, not a file (mode %s)" % (path, kind, mode))
        out.append((path, blob))
    if not out:
        raise DepositError("the commit holds no file")
    return out


def blob_facts(commit, files):
    """bytes and sha256 of every file, read from the blobs in one pass."""
    feed = "".join("%s\n" % blob for _, blob in files).encode()
    done = subprocess.run(("git", "cat-file", "--batch"), cwd=REPO_ROOT, input=feed, capture_output=True)
    if done.returncode != 0:
        raise DepositError("git cat-file: %s" % done.stderr.decode("utf-8", "replace").strip())
    data, pos, facts = done.stdout, 0, {}
    for path, blob in files:
        end = data.index(b"\n", pos)
        name, kind, size = data[pos:end].decode().split()
        if name != blob or kind != "blob":
            raise DepositError("unexpected answer of git cat-file for %s" % path)
        size = int(size)
        content = data[end + 1:end + 1 + size]
        facts[path] = (size, hashlib.sha256(content).hexdigest())
        pos = end + 1 + size + 1
    return facts


def write_listing(path, files, facts, selection):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["path", "bytes", "sha256", "in_code", "in_outputs"])
        for name, _ in sorted(files):
            writer.writerow([name, facts[name][0], facts[name][1], "yes", "yes" if name in selection else "no"])


def file_sums(path):
    md5, sha = hashlib.md5(), hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            md5.update(block)
            sha.update(block)
    return md5.hexdigest(), sha.hexdigest()


def read_back(archive, prefix, expected, facts, commit):
    """Compare an archive with its selection. Returns the numbers of file entries and of folder entries."""
    problems = []
    with zipfile.ZipFile(archive) as z:
        names = [n for n in z.namelist() if not n.endswith("/")]
        folders = [n for n in z.namelist() if n.endswith("/")]
        parents = {prefix}
        for rel in expected:
            parts = rel.split("/")[:-1]
            for i in range(1, len(parts) + 1):
                parents.add(prefix + "/".join(parts[:i]) + "/")
        stray = sorted(set(folders) - parents)
        if stray:
            problems.append("%d folder entries hold no file of the selection, the first %s" % (len(stray), stray[0]))
        if z.comment.decode("ascii", "replace") != commit:
            problems.append("the comment of the archive is not the commit")
        outside = [n for n in z.namelist() if not n.startswith(prefix)]
        if outside:
            problems.append("%d entries outside %s, the first %s" % (len(outside), prefix, outside[0]))
        stripped = [n[len(prefix):] for n in names if n.startswith(prefix)]
        if len(set(stripped)) != len(stripped):
            problems.append("a path stands twice in the archive")
        missing = sorted(set(expected) - set(stripped))
        extra = sorted(set(stripped) - set(expected))
        if missing:
            problems.append("%d paths of the selection are not in the archive, the first %s" % (len(missing), missing[0]))
        if extra:
            problems.append("%d paths of the archive are not in the selection, the first %s" % (len(extra), extra[0]))
        bad = z.testzip()
        if bad is not None:
            problems.append("the stored checksum of %s does not hold" % bad)
        for name in names:
            rel = name[len(prefix):]
            if rel not in facts:
                continue
            content = z.read(name)
            if len(content) != facts[rel][0] or hashlib.sha256(content).hexdigest() != facts[rel][1]:
                problems.append("%s: other bytes than the blob of the commit" % rel)
    if problems:
        raise DepositError("%s: %s" % (archive.name, "; ".join(problems)))
    return len(names), len(folders)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build the code archive and the outputs archive from a commit.")
    parser.add_argument("commit", help="the commit to build from")
    parser.add_argument("out_dir", type=Path, help="a folder outside the repository")
    parser.add_argument("--list-only", action="store_true", help="write the listing and print the counts; build no archive")
    parser.add_argument("--without-redteam-exclusion", action="store_true",
                        help="the OUTPUTS rule as it stood before version 3 of the outputs record")
    args = parser.parse_args(argv)
    try:
        if args.without_redteam_exclusion and not args.list_only:
            raise DepositError("an archive is built by the rule as it stands; --without-redteam-exclusion goes with --list-only")
        found = subprocess.run(("git", "rev-parse", "--verify", "--quiet", args.commit + "^{commit}"), cwd=REPO_ROOT,
                               capture_output=True, text=True)
        if found.returncode != 0:
            raise DepositError("not a commit of this repository: %s" % args.commit)
        full = found.stdout.strip()
        short = full[:7]
        out_dir = args.out_dir.resolve()
        if out_dir == REPO_ROOT or REPO_ROOT in out_dir.parents:
            raise DepositError("the folder for the archives lies inside the repository: %s" % args.out_dir)
        if ".gitattributes" in {p.rsplit("/", 1)[-1] for p, _ in tracked_files(full)}:
            raise DepositError("the commit holds a .gitattributes file; git archive may then leave files out")
        files = tracked_files(full)
        facts = blob_facts(full, files)
        code = [p for p, _ in files]
        outputs = [p for p in code if in_outputs(p, not args.without_redteam_exclusion)]
        out_dir.mkdir(parents=True, exist_ok=True)
        listing = out_dir / ("deposit_listing_%s.csv" % short)
        write_listing(listing, files, facts, set(outputs))
        tops = Counter(p.split("/", 1)[0] for p in outputs)
        print("commit            %s" % full)
        print("CODE selection    %d files, %d bytes" % (len(code), sum(facts[p][0] for p in code)))
        print("OUTPUTS selection %d files, %d bytes (output/ %d, figures/ %d, analysis/ %d)%s"
              % (len(outputs), sum(facts[p][0] for p in outputs), tops["output"], tops["figures"], tops["analysis"],
                 "; without the exclusion of analysis/redteam/" if args.without_redteam_exclusion else ""))
        print("listing           %s, %d rows" % (listing.name, len(files)))
        if args.list_only:
            return 0
        built = []
        plan = (("CODE", "cellwarp-code-%s" % short, code), ("OUTPUTS", "cellwarp-data-%s" % short, outputs))
        for _, name, _ in plan:
            if (out_dir / (name + ".zip")).exists():
                raise DepositError("%s.zip is already in %s; it is not written over" % (name, args.out_dir))
        for label, name, selection in plan:
            archive = out_dir / (name + ".zip")
            command = ["--literal-pathspecs", "archive", "--format=zip", "-9", "--prefix=%s/" % name, "-o", str(archive), full]
            if label == "OUTPUTS":
                command += ["--"] + selection
            git(*command)
            n_files, n_folders = read_back(archive, name + "/", selection, facts, full)
            md5, sha = file_sums(archive)
            built.append((label, archive, n_files, n_folders, md5, sha))
        for label, archive, n_files, n_folders, md5, sha in built:
            print("%-8s %s: %d entries (%d files and %d folders), %d bytes, md5 %s, sha256 %s; read back: the paths "
                  "are the selection, every entry has the bytes of its blob, the stored checksums hold, the comment "
                  "is the commit"
                  % (label, archive.name, n_files + n_folders, n_files, n_folders, archive.stat().st_size, md5, sha))
        return 0
    except DepositError as error:
        print("ERROR: %s" % error)
        return 1


if __name__ == "__main__":
    sys.exit(main())
