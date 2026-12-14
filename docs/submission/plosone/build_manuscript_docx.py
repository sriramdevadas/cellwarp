#!/usr/bin/env python3
"""
Build the PLOS ONE manuscript DOCX for upload: the entry point of the revised build.

Since the promotion of the revised paper (engineer brief 10B, Step 6) this file builds
nothing itself. The builder is that of the review copy, which the author signed off:

    docs/submission/plosone/revision/review/src/build_manuscript_docx_review.py

This file makes sure that the builder builds the canonical text, runs it, and names
the output:

  1. docs/submission/plosone/manuscript_combined.txt, the canonical manuscript, must
     have the md5 that reproduce/MANUSCRIPT_MD5 pins for it, the pin that gate 4
     reads. A DOCX for upload cannot be built from an unpinned manuscript.
  2. It must have the bytes of docs/submission/plosone/revision/text/
     manuscript_combined.txt, the text that the builder reads. With 1 and 2 the
     source of the builder is the pinned canonical text.
  3. The builder is run with the interpreter that runs this file and writes
     docs/submission/plosone/upload/CellWarp_PLOSONE_manuscript.docx, or the path
     given with --output. Its checks and its report are its own and are printed as
     they come: among them, the written file is re-opened and must be
     character-identical to the text.
  4. The part word/document.xml of the written file is compared with that of the
     review DOCX that the author signed off, docs/submission/plosone/revision/review/
     CellWarp_PLOSONE_manuscript_revised.docx, and both md5 are printed. If the two
     parts differ, the written file stays where it is and this script ends with
     status 1 (rule 5 of the plan block of brief 10B in
     analysis/redteam/revision/PLAN.md: the DOCX built from the canonical text must
     hold the same document part as the review DOCX).

If check 1 or 2 fails, nothing is built.

The builder of the submitted manuscript stood at this path until commit d50ec46 of
the branch plosone-revision; the last commit that changed it is 4b2d14b (2026-08-25).
It is in the history:

    git show d50ec46:docs/submission/plosone/build_manuscript_docx.py

Usage:  python build_manuscript_docx.py [--output PATH]

Requires python-docx, which the builder imports.

The DOCX is a build artifact, and the folder docs/submission/plosone/upload/ is not
tracked (.gitignore): a DOCX is a zip whose container carries the time of the build,
so the md5 of the file changes from build to build while its parts do not. No gate
reads it.
"""

import argparse
import hashlib
import subprocess
import sys
import zipfile
from pathlib import Path


# --- Paths -------------------------------------------------------------------

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent.parent.parent
SOURCE = HERE / "manuscript_combined.txt"
MD5_PIN = REPO_ROOT / "reproduce" / "MANUSCRIPT_MD5"
MD5_PIN_PATH = "docs/submission/plosone/manuscript_combined.txt"
REVIEW_TEXT = HERE / "revision" / "text" / "manuscript_combined.txt"
BUILDER = HERE / "revision" / "review" / "src" / "build_manuscript_docx_review.py"
REVIEW_DOCX = HERE / "revision" / "review" / "CellWarp_PLOSONE_manuscript_revised.docx"
DEFAULT_OUTPUT = HERE / "upload" / "CellWarp_PLOSONE_manuscript.docx"
DOCUMENT_PART = "word/document.xml"


# --- Failure -----------------------------------------------------------------

class BuildError(Exception):
    """Raised for any violated assumption. Always fatal."""


def require(condition, message):
    """assert, but not stripped by python -O."""
    if not condition:
        raise BuildError(message)


def shown(path):
    """A path as it is printed: from the root of the repository where it lies in it."""
    path = Path(path).resolve()
    return str(path.relative_to(REPO_ROOT)) if path.is_relative_to(REPO_ROOT) else str(path)


# --- The source --------------------------------------------------------------

def read_pinned_md5():
    """The md5 that reproduce/MANUSCRIPT_MD5 holds for the canonical manuscript."""
    require(MD5_PIN.is_file(), "md5 pin file missing: %s" % shown(MD5_PIN))
    matches = []
    for line in MD5_PIN.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1].lstrip("*") == MD5_PIN_PATH:
            matches.append(parts[0])
    require(
        len(matches) == 1,
        "expected exactly one entry for %s in %s, found %d"
        % (MD5_PIN_PATH, shown(MD5_PIN), len(matches)),
    )
    return matches[0]


def check_source():
    """Return the md5 of the canonical manuscript, refusing unless checks 1 and 2 hold."""
    require(SOURCE.is_file(), "manuscript source missing: %s" % shown(SOURCE))
    raw = SOURCE.read_bytes()
    digest = hashlib.md5(raw).hexdigest()
    pinned = read_pinned_md5()
    require(
        digest == pinned,
        "manuscript md5 mismatch: %s is %s but %s pins %s. Refusing to build a "
        "DOCX for upload from an unpinned manuscript."
        % (SOURCE.name, digest, MD5_PIN.name, pinned),
    )
    require(REVIEW_TEXT.is_file(), "the text that the builder reads is missing: %s" % shown(REVIEW_TEXT))
    require(
        REVIEW_TEXT.read_bytes() == raw,
        "%s does not have the bytes of %s, the text that the builder reads (md5 %s). "
        "Refusing to build: the DOCX would not be that of the canonical text. "
        "docs/submission/plosone/promote_review_copy.py --check names every canonical "
        "file that differs from its source."
        % (shown(SOURCE), shown(REVIEW_TEXT), hashlib.md5(REVIEW_TEXT.read_bytes()).hexdigest()),
    )
    return digest


# --- The document part -------------------------------------------------------

def document_part(path):
    """The bytes of word/document.xml of a DOCX."""
    with zipfile.ZipFile(path) as package:
        return package.read(DOCUMENT_PART)


# --- Entry point -------------------------------------------------------------

def parse_args(argv):
    parser = argparse.ArgumentParser(
        description="Build the PLOS ONE manuscript DOCX for upload from manuscript_combined.txt.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT,
                        help="where to write the DOCX (default: %(default)s)")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    output = args.output.resolve()
    try:
        digest = check_source()
        require(BUILDER.is_file(), "the builder is missing: %s" % shown(BUILDER))
        require(REVIEW_DOCX.is_file(), "the review DOCX is missing: %s" % shown(REVIEW_DOCX))
        require(output != REVIEW_DOCX.resolve(),
                "the output is the review DOCX that the author signed off, %s; "
                "this script does not write over it" % shown(REVIEW_DOCX))
    except BuildError as error:
        sys.exit("ERROR: %s" % error)

    print("ENTRY POINT  %s" % shown(__file__))
    print("  canonical manuscript                %s" % shown(SOURCE))
    print("  md5 matches %-24s %s" % (MD5_PIN.name, digest))
    print("  bytes equal to the builder's text   %s" % shown(REVIEW_TEXT))
    print("  builder                             %s" % shown(BUILDER))
    print()
    sys.stdout.flush()

    # the builder runs as it ran for the review copy, with the flags of this interpreter
    flags = (["-I"] if sys.flags.isolated else []) + (["-B"] if sys.flags.dont_write_bytecode else [])
    done = subprocess.run([sys.executable] + flags + [str(BUILDER), "--output", str(output)])
    if done.returncode != 0:
        sys.exit("ERROR: the builder ended with status %d; its message is above" % done.returncode)

    built, signed = document_part(output), document_part(REVIEW_DOCX)
    print()
    print("DOCUMENT PART  %s" % DOCUMENT_PART)
    print("  of the written file                 %d bytes, md5 %s"
          % (len(built), hashlib.md5(built).hexdigest()))
    print("  of the review DOCX signed off       %d bytes, md5 %s"
          % (len(signed), hashlib.md5(signed).hexdigest()))
    if built != signed:
        sys.exit("ERROR: the document part of %s differs from that of %s. The written file "
                 "is left where it is; it is not the DOCX that the author signed off."
                 % (shown(output), shown(REVIEW_DOCX)))
    print("  equal                               yes")
    print()
    print("WRITTEN  %s  (%d bytes, md5 %s)"
          % (shown(output), output.stat().st_size, hashlib.md5(output.read_bytes()).hexdigest()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
