"""Brief 11B, RV26: the raw matrix of the basal-ganglia release against the recovered counts (a check of the source).

PLAN.md (RV26 block, committed alone as ed915c4 before any file of a raw matrix was downloaded) fixes the design and
the reading rules (a) to (d). This script changes no result file of the paper, not the recovered counts and no file
of the basal-ganglia repository: it reads them, and it writes only under data/revision/rv26/ and its own JSON.

What it reads from the source was fetched with curl by commands of COMMANDS_brief11b.log: the release file lists
(data/revision/rv26/manifests/<release>/manifest.json, each with the response headers beside it), the listing of
releases/ (manifests/listing_releases.xml), the responses to the four HEAD requests (data/revision/rv26/heads/) and
the raw matrices (data/revision/rv26/*.h5ad). The script makes no network request.

Stages (each leaves a part file under data/revision/rv26/; collect writes rv26_bg_raw_counts_check.json):
  selftest        the comparison code on small made-up files with planted differences (data/revision/rv26/selftest/)
  lists           Step 2 of the brief: every file list held, with its sha256; the entries of the dataset under
                  either name, also cut into data/revision/rv26/manifest_entries/; the adviser's table row by row;
                  the four HEAD responses
  inputs          the two local matrices of Step 0 (the recovered counts of RV5; the matrix analysed, in the
                  basal-ganglia repository): bytes, md5, sha256, layout; for the second, the ETag that S3 would
                  give its bytes, against the ETag of the HEAD response (an addition)
  describe R1|R2  Step 3: md5 against the file list (it stops if they differ); sha256; layout; every stored value
                  read once (smallest, largest, how many are not whole numbers); cell labels and gene identifiers
                  against those of the recovered-counts file
  compare R1|R2   Steps 4 and 5. Rows are matched by cell label and columns by gene identifier. If the raw matrix
                  holds whole numbers, every stored value of every matched nucleus is compared with the recovered
                  count, and positions stored in one matrix and not in the other are counted (rules (a) and (b)).
                  If it does not, its values are compared with ln(1 + CPM) of the recovered counts and with the
                  other transforms that the brief names (rule (c)).
  collect         the JSON, with the rule of the plan block that applied

The matrices are read in blocks of nuclei, as rv5_bg_counts_recovery.py reads them. A block whose rows, columns and
stored positions are the same in both files is compared array against array; any other block goes through a general
path (rows picked by label, columns mapped by gene identifier, positions matched by row and column).

  downloads       what the transfers left on disk: the response headers of each GET request for a raw matrix, the
                  bytes kept from each transfer, and the time from the first response to the last change of the file

When the code was written, in the order of the command log (the transcript of the session gives the times):
  - The comparison code was written while R1 was being downloaded, and its self-test ran (108 checks, kept in
    part_selftest_first_run.json) before any value of R1 had been read.
  - After R1 had been described (float64 values, none of them a whole number) and before it was compared: the count
    of values that are not bit-identical as float64 was added to the statistics of the transforms; after a trial on
    the first 20,000 nuclei, the tables by species and donor were limited to the case in which counts are compared.
  - While R2 was being downloaded, before any value of it had been read: the lists of the genes and of the nuclei
    that are in one file only, the table of the nuclei of the raw file only by the donor that the raw file gives
    them, the table of the nuclei of the counts file only by donor, the self-test of the tables by species and
    donor and of those lists, the stage downloads, and the reading of a column of obs or var that is stored as a
    categorical.
  - After the JSON had been collected: the stage collect prints the path of the JSON with ~ for the home folder
    (what it writes did not change), and this list was completed.

Usage (repo root):  .venv/bin/python analysis/redteam/revision/rv26_bg_raw_counts_check.py <stage> [R1|R2]
RV26_TEST_ROWS=n limits describe and compare to the first n nuclei of the raw matrix and writes part files with
"_test" in their names, which collect does not read. RV26_FORCE=1 runs a stage again whose part file exists.
"""
import hashlib, json, os, re, resource, sys, time
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
import h5py
import numpy as np
import pandas as pd
import scipy.sparse as sp

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
BG = Path.home() / "cellwarp_plans/cellwarp-basal-ganglia"
L1_LOCAL = BG / "analysis/hmba_data/aligned_log2_20250630.h5ad"
LABELS = BG / "analysis/hmba_meta/cell_labels.parquet"
COUNTS = REPO / "data/revision/rv5/aligned_counts_20250630.h5ad"
RV5_JSON = HERE / "rv5_bg_counts_recovery.json"
OUT = REPO / "data/revision/rv26"
OUTJ = HERE / "rv26_bg_raw_counts_check.json"
PLAN_COMMIT = "ed915c4"
BUCKET = "https://allen-brain-cell-atlas.s3.us-west-2.amazonaws.com/"
NAMES = ("HMBA-10xMultiome-BG-Aligned", "HMBA-10xMultiome-BG-Cross-Species")
RAW = {"R1": OUT / "HMBA-10xMultiome-BG-Aligned-raw.h5ad", "R2": OUT / "HMBA-10xMultiome-BG-Cross-Species-raw.h5ad"}

# The table of the brief ("leads to confirm, not facts"): what the adviser read on the web on 2026-12-08.
ADVISER_TABLE = [
    {"row": "L1", "release_list": "20260228", "dataset": NAMES[0], "version": "20250630", "kind": "log2",
     "file": "HMBA-10xMultiome-BG-Aligned-log2.h5ad", "bytes": 15810211358, "checksum": "f59d4120ddd157ba0ca002c553e28d36"},
    {"row": "R1", "release_list": "20260228", "dataset": NAMES[0], "version": "20250630", "kind": "raw",
     "file": "HMBA-10xMultiome-BG-Aligned-raw.h5ad", "bytes": 17163888519, "checksum": "ec00a93eaf5154de3a3517c074a2080d"},
    {"row": "L2", "release_list": "20261201", "dataset": NAMES[1], "version": "20261031", "kind": "log2",
     "file": "HMBA-10xMultiome-BG-Cross-Species-log2.h5ad", "bytes": 15833210094, "checksum": "095b9a64cfbc6c5ed1f5e20130e1d23c"},
    {"row": "R2", "release_list": "20261201", "dataset": NAMES[1], "version": "20261031", "kind": "raw",
     "file": "HMBA-10xMultiome-BG-Cross-Species-raw.h5ad", "bytes": 15393010459, "checksum": "35dbaad0d1e30b096e8f96dcd87e719c"},
]
# Step 0 of the brief: what the two local files must be.
BRIEF_STEP0 = {"recovered_counts_bytes": 14117004666, "analysed_matrix_bytes": 15810211358,
               "analysed_matrix_md5": "f59d4120ddd157ba0ca002c553e28d36"}

FORCE = os.environ.get("RV26_FORCE", "") == "1"
LIMIT = int(os.environ.get("RV26_TEST_ROWS", "0"))
ROWS = 16_384                 # nuclei per block, as in rv5_bg_counts_recovery.py
SPAN = 8                      # a block whose matched rows of the counts file lie within SPAN * ROWS rows is read as one span
HB = 20                       # the table of differences by size counts -HB..HB one by one and the rest in two end bins
N_EXAMPLES = 40
REL_C = 1e-5                  # rule (c): relative error allowed in every stored value
ULP_F32 = 4                   # "to float32 precision": every stored value within this many float32 spacings of the transform
MiB = 1 << 20


def tilde(p):
    return str(p).replace(str(Path.home()), "~")


def maxrss_gib():
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return r / 2**30 if sys.platform == "darwin" else r / 2**20


def part(name, obj=None):
    p = OUT / f"part_{name}.json"
    if obj is None:
        return json.load(open(p)) if p.exists() else None
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump(obj, open(p, "w"), indent=1, default=float)
    return obj


def decode(a):
    return np.array([x.decode() if isinstance(x, bytes) else str(x) for x in a], dtype=object)


def attr(o, k):
    v = o.attrs.get(k)
    if isinstance(v, bytes):
        v = v.decode()
    if hasattr(v, "tolist"):
        v = v.tolist()
    if isinstance(v, list):
        v = [x.decode() if isinstance(x, bytes) else x for x in v]
    return v


def file_hashes(p, etag_parts=None):
    """md5 and sha256 of a file in one pass. With etag_parts = N, also the ETag that S3 gives an object uploaded in N
    parts (the md5 of the joined md5 digests of the parts, then -N), for every part size of a whole number of MiB
    that cuts the file into N parts."""
    size = p.stat().st_size
    sizes = [q for q in range(5, 5121) if -(-size // (q * MiB)) == etag_parts] if etag_parts else []
    h_md5, h_sha = hashlib.md5(), hashlib.sha256()
    st = {q: [hashlib.md5(), 0, []] for q in sizes}
    with open(p, "rb") as f:
        while b := f.read(MiB):
            h_md5.update(b)
            h_sha.update(b)
            for q, s in st.items():
                s[0].update(b)
                s[1] += 1
                if s[1] == q:
                    s[2].append(s[0].digest())
                    s[0], s[1] = hashlib.md5(), 0
    etags = {}
    for q, s in st.items():
        if s[1]:
            s[2].append(s[0].digest())
        etags[f"{q} MiB"] = hashlib.md5(b"".join(s[2])).hexdigest() + f"-{len(s[2])}"
    return {"bytes": size, "md5": h_md5.hexdigest(), "sha256": h_sha.hexdigest(), "etag_by_part_size": etags}


def read_headers(p):
    lines = open(p, encoding="latin-1").read().replace("\r", "").split("\n")
    m = re.match(r"HTTP/\S+ (\d+)", lines[0])
    h = {}
    for ln in lines[1:]:
        if ":" in ln:
            k, v = ln.split(":", 1)
            h[k.strip().lower()] = v.strip()
    return {"status_line": lines[0], "status": int(m.group(1)) if m else None, "headers": h}


# ---------------------------------------------------------------------------------------------- layout of an h5ad
def ds_info(d):
    return {"shape": list(d.shape), "dtype": str(d.dtype), "chunks": list(d.chunks) if d.chunks else None,
            "compression": d.compression, "compression_opts": d.compression_opts, "shuffle": bool(d.shuffle)}


def frame_info(g):
    cols = {}
    for k in g:
        o = g[k]
        if isinstance(o, h5py.Group):
            cols[k] = {"encoding": attr(o, "encoding-type")}
            if "categories" in o:
                cols[k].update({"categories": int(o["categories"].shape[0]), "codes_dtype": str(o["codes"].dtype)})
        else:
            cols[k] = {"encoding": attr(o, "encoding-type"), "dtype": str(o.dtype), "rows": int(o.shape[0])}
    return {"index": attr(g, "_index"), "column_order": attr(g, "column-order"), "columns": cols}


def tree(g, depth=2):
    out = {}
    for k in g:
        o = g[k]
        out[k] = (tree(o, depth - 1) if depth > 0 else "group") if isinstance(o, h5py.Group) else f"{o.dtype} {list(o.shape)}"
    return out


def layout(f):
    x = f["X"]
    if isinstance(x, h5py.Group):
        X = {"encoding": attr(x, "encoding-type"), "encoding_version": attr(x, "encoding-version"),
             "shape": [int(v) for v in x.attrs["shape"]], "datasets": {k: ds_info(x[k]) for k in x},
             "stored_values": int(x["data"].shape[0])}
    else:
        X = {"encoding": attr(x, "encoding-type") or "array", **ds_info(x)}
    return {"root_keys": list(f.keys()), "root_attrs": {k: attr(f, k) for k in f.attrs}, "X": X,
            "layers": list(f["layers"].keys()) if "layers" in f else None, "has_raw": "raw" in f,
            "uns": tree(f["uns"]) if "uns" in f else None, "obs": frame_info(f["obs"]), "var": frame_info(f["var"]),
            **{k: (list(f[k].keys()) if k in f else None) for k in ("obsm", "varm", "obsp", "varp")}}


def index_of(f, grp):
    g = f[grp]
    return decode(g[attr(g, "_index")][:])


def column(f, grp, name):
    """A column of obs or var as an array of strings (a categorical is decoded); None if the file has no such column."""
    if name not in f[grp]:
        return None
    o = f[grp][name]
    if not isinstance(o, h5py.Group):
        return decode(o[:])
    cats, codes = decode(o["categories"][:]), o["codes"][:]
    out = np.full(len(codes), None, dtype=object)
    out[codes >= 0] = cats[codes[codes >= 0]]
    return out


def setcmp(a, b):
    """a: labels of the file looked at; b: labels of the recovered-counts file."""
    ia, ib = pd.Index(a), pd.Index(b)
    both = int(ia.isin(ib).sum())
    return {"in_this_file": len(a), "in_the_recovered_counts_file": len(b), "in_both": both, "only_in_this_file": len(a) - both,
            "only_in_the_recovered_counts_file": int(len(b) - ib.isin(ia).sum()),
            "unique_in_this_file": bool(ia.is_unique), "unique_in_the_recovered_counts_file": bool(ib.is_unique),
            "same_set": bool(both == len(a) == len(b)), "same_order": bool(len(a) == len(b) and np.array_equal(a, b)),
            "first_three_in_this_file": [str(v) for v in a[:3]], "first_three_in_the_recovered_counts_file": [str(v) for v in b[:3]]}


# ---------------------------------------------------------------------------------------------- lists (Step 2)
def find_files(tree_, keys=()):
    """Every file entry (a dict with relative_path and size) under a node of a file list, with the keys that lead to it."""
    out = []
    if isinstance(tree_, dict):
        if "relative_path" in tree_ and "size" in tree_:
            out.append({"keys": list(keys), **{k: tree_.get(k) for k in ("version", "relative_path", "size", "file_hash", "url")}})
        else:
            for k, v in tree_.items():
                out += find_files(v, keys + (k,))
    return out


def lists():
    if part("lists") and not FORCE:
        print("lists: done")
        return
    mdir = OUT / "manifests"
    cut_dir = OUT / "manifest_entries"
    cut_dir.mkdir(parents=True, exist_ok=True)
    xml = (mdir / "listing_releases.xml").read_text()
    folders = re.findall(r"<Prefix>releases/(\d{8})/</Prefix>", xml)
    listing = {"request": BUCKET + "?list-type=2&prefix=releases/&delimiter=/", "file": tilde(mdir / "listing_releases.xml"),
               "sha256": hashlib.sha256((mdir / "listing_releases.xml").read_bytes()).hexdigest(),
               "response": read_headers(mdir / "listing_releases.headers.txt"),
               "is_truncated": re.search(r"<IsTruncated>(.*?)</IsTruncated>", xml).group(1), "key_count": int(re.search(r"<KeyCount>(\d+)</KeyCount>", xml).group(1)),
               "release_folders": folders, "folders_from_20250531_on": [d for d in folders if d >= "20250531"],
               "folders_before_20250531_not_downloaded": [d for d in folders if d < "20250531"]}
    held = sorted(p.parent.name for p in mdir.glob("*/manifest.json"))
    listing["file_lists_held"] = held
    listing["held_equals_folders_from_20250531_on"] = held == listing["folders_from_20250531_on"]
    recs, rows = {}, []
    for d in held:
        p = mdir / d / "manifest.json"
        raw = p.read_bytes()
        j = json.loads(raw)
        resp = read_headers(mdir / d / "manifest.headers.txt")
        md5 = hashlib.md5(raw).hexdigest()
        named = sorted(k for k in j["file_listing"] if re.search(r"(?i)multiome-bg", k))
        rec = {"release": d, "request": f"{BUCKET}releases/{d}/manifest.json", "file": tilde(p), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "md5": md5,
               "response": {"status": resp["status"], **{k: resp["headers"].get(k) for k in ("last-modified", "etag", "content-length", "date")}},
               "etag_equals_md5": resp["headers"].get("etag", "").strip('"') == md5,
               "content_length_equals_bytes": resp["headers"].get("content-length") == str(len(raw)),
               "version_field": j.get("version"), "resource_uri": j.get("resource_uri"),
               "datasets_of_the_basal_ganglia_multiome_named": named, "entries": {}}
        cut = {"release_file_list": f"releases/{d}/manifest.json", "sha256_of_the_file_list": rec["sha256"], "directory_listing": {}, "file_listing": {}}
        for name in NAMES:
            if name not in j["file_listing"] and name not in j.get("directory_listing", {}):
                continue
            cut["directory_listing"][name] = j.get("directory_listing", {}).get(name)
            cut["file_listing"][name] = j["file_listing"].get(name)
            files = find_files(j["file_listing"].get(name, {}))
            mats = {}
            for kind in ("log2", "raw"):
                hit = [f for f in files if f["relative_path"].endswith(f"-{kind}.h5ad")]
                assert len(hit) <= 1, (d, name, kind, hit)
                if hit:
                    assert kind in hit[0]["keys"] and "expression_matrices" in hit[0]["keys"], hit[0]
                    mats[kind] = {"version": hit[0]["version"], "relative_path": hit[0]["relative_path"], "bytes": hit[0]["size"],
                                  "checksum": hit[0]["file_hash"], "url": hit[0]["url"], "keys": " > ".join(hit[0]["keys"])}
                    rows.append({"release_list": d, "dataset": name, "kind": kind, **{k: mats[kind][k] for k in ("version", "relative_path", "bytes", "checksum")}})
            dl = j.get("directory_listing", {}).get(name, {}).get("directories", {})
            rec["entries"][name] = {"matrices": mats, "files_listed": len(files),
                                    "other_files": [{k: f[k] for k in ("version", "relative_path", "size", "file_hash")} for f in files if not f["relative_path"].endswith(".h5ad")],
                                    "directory_listing": {k: {q: v.get(q) for q in ("version", "relative_path", "total_size")} for k, v in dl.items()}}
        json.dump(cut, open(cut_dir / f"{d}_entries.json", "w"), indent=1)
        rec["entries_cut_to"] = tilde(cut_dir / f"{d}_entries.json")
        recs[d] = rec
    # the adviser's table, row by row
    table = []
    for a in ADVISER_TABLE:
        ent = recs.get(a["release_list"], {}).get("entries", {}).get(a["dataset"], {}).get("matrices", {}).get(a["kind"])
        row = {"row": a["row"], "adviser": {k: a[k] for k in ("release_list", "dataset", "version", "file", "bytes", "checksum")}, "in_the_list": ent}
        if ent is None:
            row["verdict"], row["corrections"] = "not in that list", None
        else:
            found = {"version": ent["version"], "file": ent["relative_path"].rsplit("/", 1)[1], "bytes": ent["bytes"], "checksum": ent["checksum"]}
            row["corrections"] = {k: {"adviser": a[k], "list": v} for k, v in found.items() if a[k] != v}
            row["relative_path_is_expression_matrices_name_version_file"] = ent["relative_path"] == f"expression_matrices/{a['dataset']}/{ent['version']}/{found['file']}"
            row["verdict"] = "right" if not row["corrections"] and row["relative_path_is_expression_matrices_name_version_file"] else "corrected"
        table.append(row)
    # versions listed, list by list; the same file under the same version must carry the same bytes and checksum everywhere
    by_file = {}
    for r in rows:
        by_file.setdefault((r["dataset"], r["version"], r["kind"]), set()).add((r["relative_path"], r["bytes"], r["checksum"]))
    listed = [{"release_list": d, **{name: (sorted({m["version"] for m in recs[d]["entries"][name]["matrices"].values()}) if name in recs[d]["entries"] else None) for name in NAMES}} for d in held]
    with_old = [d for d in held if NAMES[0] in recs[d]["entries"]]
    with_new = [d for d in held if NAMES[1] in recs[d]["entries"]]
    # HEAD requests
    heads = {}
    for a in ADVISER_TABLE:
        k = a["row"]
        hp = OUT / "heads" / f"{k}.headers.txt"
        if not hp.exists():
            continue
        r = read_headers(hp)
        req = (OUT / "heads" / f"{k}.request.txt").read_text().strip()
        ent = table[[t["row"] for t in table].index(k)]["in_the_list"]
        heads[k] = {"request_line": req, "status": r["status"], "content_length": int(r["headers"]["content-length"]) if "content-length" in r["headers"] else None,
                    "etag": r["headers"].get("etag", "").strip('"') or None, "last_modified": r["headers"].get("last-modified"),
                    "date_of_the_response": r["headers"].get("date"), "x_amz_version_id": r["headers"].get("x-amz-version-id"),
                    "url_requested_is_the_url_of_the_list": bool(ent and req.endswith(ent["url"])),
                    "content_length_equals_bytes_of_the_list": bool(ent and r["headers"].get("content-length") == str(ent["bytes"]))}
    out = {"listing_of_releases": listing, "file_lists": recs, "matrix_entries": rows, "adviser_table": table,
           "versions_listed": {"by_list": listed, "lists_with_" + NAMES[0]: with_old, "lists_with_" + NAMES[1]: with_new,
                               "lists_with_both_names": sorted(set(with_old) & set(with_new)), "lists_with_neither": [d for d in held if d not in with_old and d not in with_new],
                               "last_list_with_the_first_name": max(with_old) if with_old else None, "first_list_with_the_second_name": min(with_new) if with_new else None,
                               "distinct_files": [{"dataset": k[0], "version": k[1], "kind": k[2], "lists": sorted(r["release_list"] for r in rows if (r["dataset"], r["version"], r["kind"]) == k),
                                                   "relative_path_bytes_checksum": sorted(map(list, v)), "same_in_every_list": len(v) == 1} for k, v in sorted(by_file.items())]},
           "head_requests": heads}
    part("lists", out)
    print(json.dumps({"held": held, "table": [(t["row"], t["verdict"], t["corrections"]) for t in table], "versions": listed,
                      "heads": {k: (v["status"], v["content_length"], v["etag"], v["last_modified"]) for k, v in heads.items()}}, indent=1))


# ---------------------------------------------------------------------------------------------- inputs (Step 0)
def inputs():
    if part("inputs") and not FORCE:
        print("inputs: done")
        return
    t0 = time.time()
    ls = part("lists")
    head = (ls or {}).get("head_requests", {}).get("L1", {})
    nparts = int(head["etag"].rsplit("-", 1)[1]) if head.get("etag") and "-" in head["etag"] else None
    c = file_hashes(COUNTS)
    l1 = file_hashes(L1_LOCAL, nparts)
    with h5py.File(COUNTS, "r") as f:
        c_layout = layout(f)
        c_note = f["uns/rv5_note"][()].decode() if "rv5_note" in f["uns"] else None
        c_min_row = int(np.diff(f["X/indptr"][:]).min())
    with h5py.File(L1_LOCAL, "r") as f:
        l_layout = layout(f)
    rv5 = json.load(open(RV5_JSON))
    out = {"recovered_counts": {"file": tilde(COUNTS), **{k: c[k] for k in ("bytes", "md5", "sha256")},
                                "mtime": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(COUNTS.stat().st_mtime)),
                                "bytes_equal_the_brief": c["bytes"] == BRIEF_STEP0["recovered_counts_bytes"],
                                "bytes_equal_rv5_json": c["bytes"] == rv5["recover"]["counts_file_bytes"],
                                "opens": True, "layout": c_layout, "uns_rv5_note": c_note, "fewest_stored_values_in_a_nucleus": c_min_row},
           "analysed_matrix": {"file": tilde(L1_LOCAL), **{k: l1[k] for k in ("bytes", "md5", "sha256")},
                               "mtime": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(L1_LOCAL.stat().st_mtime)),
                               "mtime_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(L1_LOCAL.stat().st_mtime)),
                               "bytes_equal_the_brief": l1["bytes"] == BRIEF_STEP0["analysed_matrix_bytes"],
                               "md5_equals_the_brief": l1["md5"] == BRIEF_STEP0["analysed_matrix_md5"],
                               "sha256_equals_rv5_json": l1["sha256"] == rv5["provenance"]["sha256"], "md5_equals_rv5_json": l1["md5"] == rv5["provenance"]["md5"],
                               "etag_of_these_bytes_by_part_size": l1["etag_by_part_size"], "etag_of_the_head_response_for_L1": head.get("etag"),
                               "an_etag_of_these_bytes_equals_the_head_response": head.get("etag") in l1["etag_by_part_size"].values() if head.get("etag") else None,
                               "layout": l_layout},
           "brief_step0": BRIEF_STEP0, "seconds": round(time.time() - t0, 1)}
    part("inputs", out)
    print(json.dumps({k: {q: v[q] for q in v if q not in ("layout", "uns_rv5_note")} for k, v in out.items() if isinstance(v, dict) and "file" in v}, indent=1))


# ---------------------------------------------------------------------------------------------- describe (Step 3)
def describe(key):
    name = f"describe_{key}" + ("_test" if LIMIT else "")
    if part(name) and not FORCE:
        print(name, "done")
        return
    p = RAW[key]
    ls = part("lists")
    assert ls, "run the lists stage first"
    t0 = time.time()
    row = ls["adviser_table"][[t["row"] for t in ls["adviser_table"]].index(key)]
    ent, head = row["in_the_list"], ls["head_requests"].get(key, {})
    nparts = int(head["etag"].rsplit("-", 1)[1]) if head.get("etag") and "-" in head["etag"] else None
    hs = file_hashes(p, nparts)
    out = {"key": key, "file": tilde(p), **{k: hs[k] for k in ("bytes", "md5", "sha256")},
           "file_list_entry": {"release_list": row["adviser"]["release_list"], **{k: ent[k] for k in ("version", "relative_path", "bytes", "checksum")}},
           "md5_equals_the_checksum_of_the_file_list": hs["md5"] == ent["checksum"], "bytes_equal_the_file_list": hs["bytes"] == ent["bytes"],
           "etag_of_these_bytes_by_part_size": hs["etag_by_part_size"], "etag_of_the_head_response": head.get("etag"),
           "an_etag_of_these_bytes_equals_the_head_response": head.get("etag") in hs["etag_by_part_size"].values() if head.get("etag") else None,
           "seconds_checksums": round(time.time() - t0, 1)}
    if not out["md5_equals_the_checksum_of_the_file_list"]:
        part(name + "_checksum_differs", out)
        raise SystemExit(f"{key}: md5 {hs['md5']} is not the checksum of the file list, {ent['checksum']}: download again from the start (stop point 2 after a second failure)")
    t1 = time.time()
    with h5py.File(p, "r") as f, h5py.File(COUNTS, "r") as fc:
        out["layout"] = lay = layout(f)
        assert lay["X"]["encoding"] in ("csr_matrix", "csc_matrix"), f"X is stored as {lay['X']['encoding']}: this script reads sparse X only"
        labR, labC, genR, genC = index_of(f, "obs"), index_of(fc, "obs"), index_of(f, "var"), index_of(fc, "var")
        out["labels"] = {"cell_labels": setcmp(labR, labC), "gene_identifiers": setcmp(genR, genC)}
        if "gene_symbol" in f["var"] and len(genR) == len(genC) and np.array_equal(genR, genC):
            out["labels"]["gene_symbols_equal_those_of_the_recovered_counts_file"] = bool(np.array_equal(column(f, "var", "gene_symbol"), column(fc, "var", "gene_symbol")))
        d = f["X/data"]
        ip = f["X/indptr"][:]
        n_rows = LIMIT or len(ip) - 1
        nval = int(ip[n_rows]) if lay["X"]["encoding"] == "csr_matrix" else int(d.shape[0])
        st = {"stored_values_read": 0, "smallest": np.inf, "largest": -np.inf, "not_whole_numbers": 0, "stored_zeros": 0, "negative": 0, "not_finite": 0, "sum": 0.0}
        step = 1 << 26
        for lo in range(0, nval, step):
            v = d[lo:min(lo + step, nval)]
            st["stored_values_read"] += int(len(v))
            if v.dtype.kind == "f":
                fin = np.isfinite(v)
                st["not_finite"] += int((~fin).sum())
                st["not_whole_numbers"] += int((v[fin] != np.rint(v[fin])).sum())
            st["smallest"], st["largest"] = min(st["smallest"], float(v.min())), max(st["largest"], float(v.max()))
            st["stored_zeros"] += int((v == 0).sum())
            st["negative"] += int((v < 0).sum())
            st["sum"] += float(v.sum(dtype=np.float64))
            print(f"  describe {key} values {min(lo + step, nval):,}/{nval:,}  {time.time() - t1:.0f}s", flush=True)
        st["holds_whole_numbers"] = bool(st["not_whole_numbers"] == 0 and st["not_finite"] == 0)
        st["dtype"] = str(d.dtype)
        if lay["X"]["encoding"] == "csr_matrix":
            lens = np.diff(ip[:n_rows + 1])
            st["stored_values_per_nucleus"] = {"min": int(lens.min()), "median": float(np.median(lens)), "max": int(lens.max()), "nuclei_with_none": int((lens == 0).sum())}
            # a look at the first nucleus: its first stored values beside the recovered counts at the same genes
            e = int(min(ip[1], 12))
            cols = f["X/indices"][:e]
            pos = pd.Index(labC).get_indexer([labR[0]])[0]
            look = {"cell_label": str(labR[0]), "gene_identifier": [str(genR[c]) for c in cols], "this_file": [float(x) for x in d[:e]]}
            if pos >= 0:
                ipc = fc["X/indptr"][pos:pos + 2]
                row_c = dict(zip(decode(genC[fc["X/indices"][ipc[0]:ipc[1]]]), fc["X/data"][ipc[0]:ipc[1]].tolist()))
                look["recovered_counts_at_the_same_genes"] = [row_c.get(g) for g in look["gene_identifier"]]
                look["recovered_total_count_of_the_nucleus"] = int(sum(row_c.values()))
            st["first_nucleus"] = look
        out["values"] = st
    out["nuclei_read"] = int(n_rows)
    out["seconds"] = round(time.time() - t0, 1)
    part(name, out)
    print(json.dumps({k: v for k, v in out.items() if k != "layout"}, indent=1, default=float))
    print(json.dumps(out["layout"], indent=1)[:6000])


# ---------------------------------------------------------------------------------------------- compare (Steps 4, 5)
def read_rows(f, ip, s, e):
    lo, hi = int(ip[s]), int(ip[e])
    return ip[s:e + 1] - lo, f["X/indices"][lo:hi], f["X/data"][lo:hi]


def rowsum(v, ptr):
    """Sum of v within each row; rows without a stored value give 0 (np.add.reduceat alone does not)."""
    lens = np.diff(ptr)
    nz = lens > 0
    out = np.zeros(len(lens), dtype=np.float64 if v.dtype.kind == "f" else np.int64)
    if nz.any():
        out[nz] = np.add.reduceat(v, ptr[:-1][nz])
    return out


def read_c_rows(fc, ipC, c, G, span):
    """CSR pieces (ptr, indices, data) of the rows c of the counts file, in the order of c, and how they were read."""
    m = len(c)
    if c[-1] - c[0] == m - 1 and np.array_equal(c, np.arange(c[0], c[0] + m)):
        return (*read_rows(fc, ipC, int(c[0]), int(c[0]) + m), "consecutive rows")
    lo_r, hi_r = int(c.min()), int(c.max()) + 1
    if hi_r - lo_r <= span * ROWS:
        ptr, idx, dat = read_rows(fc, ipC, lo_r, hi_r)
        M = sp.csr_matrix((dat, idx, ptr), shape=(hi_r - lo_r, G))[c - lo_r]
        return M.indptr.astype(np.int64), M.indices, M.data, "one span of rows, picked by label"
    order = np.argsort(c, kind="stable")
    cs = c[order]
    cut = np.flatnonzero(np.diff(cs) != 1) + 1
    pieces = [read_rows(fc, ipC, int(cs[a]), int(cs[b - 1]) + 1) for a, b in zip(np.r_[0, cut], np.r_[cut, m])]
    ptr = np.r_[0, np.cumsum(np.concatenate([np.diff(q[0]) for q in pieces]))]
    M = sp.csr_matrix((np.concatenate([q[2] for q in pieces]), np.concatenate([q[1] for q in pieces]), ptr), shape=(m, G))
    inv = np.empty(m, np.int64)
    inv[order] = np.arange(m)
    M = M[inv]
    return M.indptr.astype(np.int64), M.indices, M.data, "scattered rows, read run by run"


def canon(ptr, idx, dat, nrows, ncols, colmap, G, keep_rows=None):
    """A CSR matrix of the rows kept, its columns mapped to the matched genes (others dropped and counted), sorted in rows."""
    M = sp.csr_matrix((dat, idx, np.asarray(ptr, np.int64)), shape=(nrows, ncols))
    if keep_rows is not None and not keep_rows.all():
        M = M[np.flatnonzero(keep_rows)]
    dropped = dropped_nz = 0
    if colmap is not None:
        j = colmap[M.indices]
        keep = j >= 0
        if keep.all():
            M = sp.csr_matrix((M.data, j, M.indptr), shape=(M.shape[0], G))
        else:
            dropped, dropped_nz = int((~keep).sum()), int((M.data[~keep] != 0).sum())
            lens = rowsum(keep.astype(np.int64), M.indptr.astype(np.int64))
            M = sp.csr_matrix((M.data[keep], j[keep], np.r_[0, np.cumsum(lens)]), shape=(M.shape[0], G))
    M.sort_indices()
    return M, dropped, dropped_nz


TRANSFORMS = ("ln(1 + CPM)", "CPM", "log2(1 + CPM)", "log1p of counts per 10,000",
              "S * ln(1 + CPM), S scaling the nucleus to 1e6 (not named by the plan)", "log2(1 + S * ln(1 + CPM)), the forward transform of RV5 (not named by the plan)")


def transform_stats(acc, r, k, a, S):
    """r: stored values of the raw matrix; k: recovered counts at the same positions; a = 1e6 / total count and S, per value."""
    r64 = r.astype(np.float64)
    r32 = r.astype(np.float32)
    cpm = a * k
    for name in TRANSFORMS:
        if name == "ln(1 + CPM)":
            t = np.log1p(cpm)
        elif name == "CPM":
            t = cpm
        elif name == "log2(1 + CPM)":
            t = np.log2(1.0 + cpm)
        elif name == "log1p of counts per 10,000":
            t = np.log1p(cpm / 100.0)
        elif name.startswith("S * ln"):
            t = S * np.log1p(cpm)
        else:
            t = np.log2(1.0 + S * np.log1p(cpm))
        err = np.abs(r64 - t)
        rel = err / np.abs(t)
        t32 = t.astype(np.float32)
        ulp = np.spacing(np.maximum(np.abs(t32), np.abs(r32))).astype(np.float64)
        d32 = np.abs(r32.astype(np.float64) - t32.astype(np.float64))
        q = acc.setdefault(name, {"values": 0, "largest_absolute_error": 0.0, "largest_relative_error": 0.0, "values_with_relative_error_above_1e-5": 0,
                                  "values_with_relative_error_above_1e-6": 0, "values_not_bit_identical_as_float64": 0, "values_not_bit_identical_as_float32": 0,
                                  "values_more_than_1_float32_spacing_away": 0, f"values_more_than_{ULP_F32}_float32_spacings_away": 0})
        q["values"] += int(len(r))
        if len(r):
            q["largest_absolute_error"] = max(q["largest_absolute_error"], float(err.max()))
            q["largest_relative_error"] = max(q["largest_relative_error"], float(rel.max()))
            q["values_with_relative_error_above_1e-5"] += int((rel > REL_C).sum())
            q["values_with_relative_error_above_1e-6"] += int((rel > 1e-6).sum())
            q["values_not_bit_identical_as_float64"] += int((r64 != t).sum())
            q["values_not_bit_identical_as_float32"] += int((r32 != t32).sum())
            q["values_more_than_1_float32_spacing_away"] += int((d32 > ulp).sum())
            q[f"values_more_than_{ULP_F32}_float32_spacings_away"] += int((d32 > ULP_F32 * ulp).sum())
        del t, err, rel, t32, ulp, d32


def compare_core(pR, pC, mode, limit=0, force_general=False, span=SPAN, block=ROWS, labels=None, progress=""):
    """mode "counts": the stored values of R against the counts of C. mode "transform": against transforms of the counts."""
    assert mode in ("counts", "transform")
    t0 = time.time()
    with h5py.File(pR, "r") as fr, h5py.File(pC, "r") as fc:
        assert attr(fr["X"], "encoding-type") == "csr_matrix" and attr(fc["X"], "encoding-type") == "csr_matrix", "X is not stored as CSR in both files"
        (nR, GR), (nC, GC) = ((int(v) for v in f["X"].attrs["shape"]) for f in (fr, fc))
        labR, labC, genR, genC = index_of(fr, "obs"), index_of(fc, "obs"), index_of(fr, "var"), index_of(fc, "var")
        iR, iC, gR, gC = (pd.Index(v) for v in (labR, labC, genR, genC))
        assert iR.is_unique and iC.is_unique and gR.is_unique and gC.is_unique, "a cell label or a gene identifier occurs twice"
        assert len(labR) == nR and len(labC) == nC and len(genR) == GR and len(genC) == GC
        rowC = iC.get_indexer(iR)                         # row of the counts file for each row of R; -1: none
        colC = gC.get_indexer(gR)                         # column of the counts file for each column of R; -1: none
        c_row_in_R = iR.get_indexer(iC) >= 0
        c_col_in_R = gR.get_indexer(gC) >= 0
        common = np.flatnonzero(c_col_in_R)               # the matched genes, in the order of the counts file
        Gm = len(common)
        mapC = np.full(GC, -1, np.int64)
        mapC[common] = np.arange(Gm)
        mapR = np.where(colC >= 0, mapC[np.maximum(colC, 0)], -1)
        same_genes = bool(GR == GC and np.array_equal(colC, np.arange(GR)))
        symC, symR = column(fc, "var", "gene_symbol"), column(fr, "var", "gene_symbol")
        one_file_only = {"genes_in_the_raw_file_only_first_200": [{"gene_identifier": str(genR[i]), "gene_symbol": None if symR is None else str(symR[i])} for i in np.flatnonzero(colC < 0)[:200]],
                         "genes_in_the_recovered_counts_file_only_first_200": [{"gene_identifier": str(genC[i]), "gene_symbol": None if symC is None else str(symC[i])} for i in np.flatnonzero(~c_col_in_R)[:200]],
                         "nuclei_in_the_raw_file_only_first_20": [str(v) for v in labR[rowC < 0][:20]],
                         "nuclei_in_the_recovered_counts_file_only_first_20": [str(v) for v in labC[~c_row_in_R][:20]]}
        ipR, ipC = fr["X/indptr"][:].astype(np.int64), fc["X/indptr"][:].astype(np.int64)
        n = min(limit, nR) if limit else nR
        acc = Counter()
        how_read = Counter()
        row_ndiff = np.zeros(n, np.int64)                 # per row of R: positions whose values differ (a position not stored counts as 0)
        row_sumR, row_sumC = np.zeros(n), np.zeros(n)     # per matched row of R: sum over the matched genes, in each file
        gene_ndiff = np.zeros(Gm, np.int64)
        hist = np.zeros(2 * HB + 3, np.int64)             # raw minus recovered: below -HB, -HB..HB, above HB
        big = {"abs": 0.0}
        examples, tstats = [], {}
        sum_abs = sum_signed = 0.0

        def note_differences(d, rows_g, cols):
            nonlocal sum_abs, sum_signed
            if not len(d):
                return
            row_ndiff[:] += np.bincount(rows_g, minlength=n)
            gene_ndiff[:] += np.bincount(cols, minlength=Gm)
            hist[:] += np.bincount((np.clip(np.rint(d), -HB - 1, HB + 1) + HB + 1).astype(np.int64), minlength=2 * HB + 3)
            sum_abs += float(np.abs(d).sum())
            sum_signed += float(d.sum())
            j = int(np.argmax(np.abs(d)))
            if abs(d[j]) > big["abs"]:
                big.update({"abs": float(abs(d[j])), "raw_minus_recovered": float(d[j]), "cell_label": str(labR[rows_g[j]]), "gene_identifier": str(genC[common[cols[j]]])})

        for s in range(0, n, block):
            e = min(s + block, n)
            m = e - s
            ptrR, idxR, datR = read_rows(fr, ipR, s, e)
            c = rowC[s:e]
            has = c >= 0
            acc["blocks"] += 1
            acc["rows_of_R_read"] += m
            acc["rows_of_R_without_a_row_in_the_counts_file"] += int((~has).sum())
            if not has.any():
                acc["stored_values_of_R_in_rows_without_a_match"] += len(datR)
                continue
            grow = s + np.flatnonzero(has)                # rows of R, numbered over the whole file, that have a match
            ptrC, idxC, datC, how = read_c_rows(fc, ipC, c[has], GC, span)
            how_read[how] += 1
            cf = datC.astype(np.float64)
            totC = rowsum(cf, ptrC)                       # total count of each matched nucleus over all genes of the counts file
            fast = bool(not force_general and same_genes and has.all() and len(datR) == len(datC) and np.array_equal(ptrR, ptrC) and np.array_equal(idxR, idxC))
            if mode == "transform":
                with np.errstate(divide="ignore", invalid="ignore"):
                    a_row = 1e6 / totC
                    lens_c = np.diff(ptrC)
                    S_row = 1e6 / rowsum(np.log1p(np.repeat(a_row, lens_c) * cf), ptrC)
            if fast:
                acc["blocks_array_against_array"] += 1
                acc["positions_stored_in_both"] += len(datR)
                lens = np.diff(ptrR)
                rf = datR.astype(np.float64)
                row_sumR[s:e], row_sumC[s:e] = rowsum(rf, ptrR), totC
                if mode == "counts":
                    neq = rf != cf
                    nd = int(neq.sum())
                    acc["positions_stored_in_both_with_different_values"] += nd
                    if nd:
                        w = np.flatnonzero(neq)
                        rows_l = np.repeat(np.arange(m, dtype=np.int64), lens)[w]
                        cols = np.asarray(idxR[w], dtype=np.int64)
                        note_differences(rf[w] - cf[w], s + rows_l, cols)
                        for t in range(min(len(w), N_EXAMPLES - len(examples))):
                            examples.append({"cell_label": str(labR[s + rows_l[t]]), "gene_identifier": str(genC[cols[t]]), "raw": float(rf[w[t]]), "recovered": float(cf[w[t]])})
                else:
                    ri = np.repeat(np.arange(m, dtype=np.int64), lens)
                    with np.errstate(divide="ignore", invalid="ignore"):
                        transform_stats(tstats, datR, cf, a_row[ri], S_row[ri])
            else:
                acc["blocks_general_path"] += 1
                nh = int(has.sum())
                A, dA, dAnz = canon(ptrR, idxR, datR, m, GR, None if same_genes else mapR, Gm, keep_rows=has)
                B, dB, dBnz = canon(ptrC, idxC, datC, nh, GC, None if same_genes else mapC, Gm)
                acc["stored_values_of_R_in_rows_without_a_match"] += int(np.diff(ptrR)[~has].sum())
                acc["stored_values_of_R_in_genes_without_a_match"] += dA
                acc["nonzero_values_of_R_in_genes_without_a_match"] += dAnz
                acc["stored_values_of_the_counts_file_in_genes_without_a_match"] += dB
                rA = np.repeat(np.arange(nh, dtype=np.int64), np.diff(A.indptr))
                rB = np.repeat(np.arange(nh, dtype=np.int64), np.diff(B.indptr))
                kA, kB = rA * Gm + A.indices, rB * Gm + B.indices
                assert (len(kA) < 2 or np.all(np.diff(kA) > 0)) and (len(kB) < 2 or np.all(np.diff(kB) > 0)), "a position is stored twice in a row"
                pos = np.searchsorted(kB, kA)
                hit = np.zeros(len(kA), bool)
                inb = pos < len(kB)
                hit[inb] = kB[pos[inb]] == kA[inb]
                ib = pos[hit]
                only_b = np.ones(len(kB), bool)
                only_b[ib] = False
                a_both, b_both = A.data[hit].astype(np.float64), B.data[ib].astype(np.float64)
                a_only, b_only = A.data[~hit].astype(np.float64), B.data[only_b].astype(np.float64)
                acc["positions_stored_in_both"] += int(hit.sum())
                acc["positions_stored_in_R_only"] += int((~hit).sum())
                acc["positions_stored_in_R_only_holding_a_nonzero_value"] += int((a_only != 0).sum())
                acc["positions_stored_in_the_counts_file_only"] += int(only_b.sum())
                acc["positions_stored_in_the_counts_file_only_holding_a_nonzero_count"] += int((b_only != 0).sum())
                row_sumR[grow], row_sumC[grow] = rowsum(A.data.astype(np.float64), A.indptr.astype(np.int64)), rowsum(B.data.astype(np.float64), B.indptr.astype(np.int64))
                if mode == "counts":
                    neq = a_both != b_both
                    acc["positions_stored_in_both_with_different_values"] += int(neq.sum())
                    d = np.concatenate([a_both[neq] - b_both[neq], a_only[a_only != 0], -b_only[b_only != 0]])
                    rows_l = np.concatenate([rA[hit][neq], rA[~hit][a_only != 0], rB[only_b][b_only != 0]])
                    cols = np.concatenate([A.indices[hit][neq], A.indices[~hit][a_only != 0], B.indices[only_b][b_only != 0]]).astype(np.int64)
                    raw_v = np.concatenate([a_both[neq], a_only[a_only != 0], np.full(int((b_only != 0).sum()), np.nan)])
                    rec_v = np.concatenate([b_both[neq], np.full(int((a_only != 0).sum()), np.nan), b_only[b_only != 0]])
                    note_differences(d, grow[rows_l], cols)
                    for t in range(min(len(d), N_EXAMPLES - len(examples))):
                        examples.append({"cell_label": str(labR[grow[rows_l[t]]]), "gene_identifier": str(genC[common[cols[t]]]),
                                         "raw": None if np.isnan(raw_v[t]) else float(raw_v[t]), "recovered": None if np.isnan(rec_v[t]) else float(rec_v[t])})
                else:
                    rb = rB[ib]
                    with np.errstate(divide="ignore", invalid="ignore"):
                        transform_stats(tstats, A.data[hit], b_both, a_row[rb], S_row[rb])
                del A, B, kA, kB
            acc["stored_values_of_R_read"] += len(datR)
            acc["stored_values_of_the_counts_file_read"] += len(datC)
            if (s // block) % 8 == 0:
                print(f"  compare{progress} {e:,}/{n:,}  {time.time() - t0:.0f}s  differing positions {int(row_ndiff.sum())}  rss {maxrss_gib():.1f} GiB", flush=True)

        matched = rowC[:n] >= 0
        out = {"mode": mode, "raw_file": tilde(pR), "counts_file": tilde(pC), "rows_of_the_raw_file_read": int(n), "all_rows_read": bool(n == nR),
               "nuclei": {"in_the_raw_file": nR, "in_the_recovered_counts_file": nC, "in_both": int((rowC >= 0).sum()), "in_the_raw_file_only": int((rowC < 0).sum()),
                          "in_the_recovered_counts_file_only": int((~c_row_in_R).sum()), "same_order": bool(nR == nC and np.array_equal(rowC, np.arange(nR)))},
               "genes": {"in_the_raw_file": GR, "in_the_recovered_counts_file": GC, "in_both": Gm, "in_the_raw_file_only": int((colC < 0).sum()),
                         "in_the_recovered_counts_file_only": int((~c_col_in_R).sum()), "same_order": same_genes},
               "in_one_file_only": one_file_only,
               "blocks": {"nuclei_per_block": block, "blocks": acc["blocks"], "compared_array_against_array": acc["blocks_array_against_array"],
                          "compared_by_the_general_path": acc["blocks_general_path"], "how_the_counts_file_was_read": dict(how_read)},
               "matched_nuclei_compared": int(matched.sum()),
               "stored_values": {"of_the_raw_file_read": acc["stored_values_of_R_read"], "of_the_recovered_counts_file_read": acc["stored_values_of_the_counts_file_read"],
                                 "positions_stored_in_both_and_compared": acc["positions_stored_in_both"],
                                 "positions_stored_in_the_raw_file_only": acc["positions_stored_in_R_only"],
                                 "of_those_holding_a_nonzero_value": acc["positions_stored_in_R_only_holding_a_nonzero_value"],
                                 "positions_stored_in_the_recovered_counts_file_only": acc["positions_stored_in_the_counts_file_only"],
                                 "of_those_holding_a_nonzero_count": acc["positions_stored_in_the_counts_file_only_holding_a_nonzero_count"],
                                 "of_the_raw_file_in_nuclei_without_a_match": acc["stored_values_of_R_in_rows_without_a_match"],
                                 "of_the_raw_file_in_genes_without_a_match": acc["stored_values_of_R_in_genes_without_a_match"],
                                 "of_those_nonzero": acc["nonzero_values_of_R_in_genes_without_a_match"],
                                 "of_the_recovered_counts_file_in_genes_without_a_match": acc["stored_values_of_the_counts_file_in_genes_without_a_match"]},
               "sum_over_the_matched_nuclei_and_genes": {"raw_file": float(row_sumR.sum()), "recovered_counts_file": float(row_sumC.sum()),
                                                         "nuclei_whose_two_sums_differ": int((row_sumR != row_sumC).sum())}}
        if mode == "counts":
            nd = int(row_ndiff.sum())
            out["differences"] = {"positions_stored_in_both_whose_values_differ": acc["positions_stored_in_both_with_different_values"],
                                  "positions_whose_values_differ_counting_a_position_not_stored_as_0": nd,
                                  "nuclei_with_any_difference": int((row_ndiff > 0).sum()), "genes_with_any_difference": int((gene_ndiff > 0).sum()),
                                  "largest_difference": big if nd else None, "sum_of_absolute_differences": sum_abs, "sum_of_raw_minus_recovered": sum_signed}
            out["equal_in_every_value_of_the_matched_part"] = bool(nd == 0)
            out["same_nuclei_and_genes"] = bool(out["nuclei"]["in_the_raw_file_only"] == 0 and out["nuclei"]["in_the_recovered_counts_file_only"] == 0
                                                and out["genes"]["in_the_raw_file_only"] == 0 and out["genes"]["in_the_recovered_counts_file_only"] == 0)
            out["equal_in_every_value_nucleus_and_gene"] = bool(nd == 0 and out["same_nuclei_and_genes"] and n == nR)
            if nd:                                           # the breakdown that rule (b) names: by number, size, species, donor and gene
                out["differences"]["by_size_raw_minus_recovered"] = {**{f"below -{HB}": int(hist[0])}, **{str(v): int(hist[v + HB + 1]) for v in range(-HB, HB + 1) if hist[v + HB + 1]},
                                                                      **{f"above {HB}": int(hist[-1])}}
                order = np.argsort(-gene_ndiff, kind="stable")[:25]
                out["differences"]["by_gene_25_with_most"] = [{"gene_identifier": str(genC[common[g]]), "gene_symbol": None if symC is None else str(symC[common[g]]),
                                                               "positions_that_differ": int(gene_ndiff[g])} for g in order if gene_ndiff[g]]
                out["differences"]["genes_by_number_of_differing_positions"] = {"1": int((gene_ndiff == 1).sum()), "2 to 9": int(((gene_ndiff >= 2) & (gene_ndiff < 10)).sum()),
                                                                                "10 to 99": int(((gene_ndiff >= 10) & (gene_ndiff < 100)).sum()), "100 or more": int((gene_ndiff >= 100).sum())}
                out["differences"]["nuclei_by_number_of_differing_positions"] = {"1": int((row_ndiff == 1).sum()), "2 to 9": int(((row_ndiff >= 2) & (row_ndiff < 10)).sum()),
                                                                                 "10 to 99": int(((row_ndiff >= 10) & (row_ndiff < 100)).sum()), "100 or more": int((row_ndiff >= 100).sum())}
                out["differences"]["examples_first_found"] = examples
        else:
            out["transforms_of_the_recovered_counts"] = tstats
            for name, q in tstats.items():
                q["equal_to_a_relative_error_of_1e-5_in_every_value"] = bool(q["values"] > 0 and q["values_with_relative_error_above_1e-5"] == 0)
                q["equal_to_float32_precision"] = bool(q["values"] > 0 and q[f"values_more_than_{ULP_F32}_float32_spacings_away"] == 0)
            out["float32_precision_means"] = f"every stored value within {ULP_F32} float32 spacings of the transform computed in float64 and cast to float32"
            out["same_positions_stored"] = bool(acc["positions_stored_in_R_only"] == 0 and acc["positions_stored_in_the_counts_file_only"] == 0)
        # by species and donor (labels of the basal-ganglia repository, by cell label); differences are counted in mode "counts" only
        if labels is not None and mode == "counts":
            lab = labels.set_index("cell_label").reindex(labR[:n])
            df = pd.DataFrame({"species": lab["species"].astype(object).values, "donor": lab["donor_label"].astype(object).values, "matched": matched,
                               "ndiff": row_ndiff, "any": row_ndiff > 0, "sumR": row_sumR, "sumC": row_sumC}).fillna({"species": "not in cell_labels.parquet", "donor": "not in cell_labels.parquet"})
            for col in ("species", "donor"):
                keys = ["species", "donor"] if col == "donor" else ["species"]
                g = df.groupby(keys, sort=True)
                out[f"by_{col}"] = [{**dict(zip(keys, k if isinstance(k, tuple) else (k,))), "nuclei_of_the_raw_file": int(len(d)), "nuclei_compared": int(d["matched"].sum()),
                                     "nuclei_with_any_difference": int(d["any"].sum()), "positions_that_differ": int(d["ndiff"].sum()),
                                     "sum_raw": float(d["sumR"].sum()), "sum_recovered": float(d["sumC"].sum())} for k, d in g]
            only_c = labels.set_index("cell_label").reindex(labC[~c_row_in_R])
            out["nuclei_in_the_recovered_counts_file_only_by_species"] = {str(k): int(v) for k, v in only_c["species"].astype(object).value_counts().items()}
            tab = Counter(zip(only_c["species"].astype(object).fillna("not in cell_labels.parquet"), only_c["donor_label"].astype(object).fillna("not in cell_labels.parquet")))
            out["nuclei_in_the_recovered_counts_file_only_by_donor"] = [{"species": str(k[0]), "donor": str(k[1]), "nuclei": int(v)} for k, v in sorted(tab.items())]
            # the nuclei of the raw file only have no row in cell_labels.parquet: their donor is the one the raw file gives them,
            # and the species is that of the donor in cell_labels.parquet
            donR = column(fr, "obs", "donor_label")
            sp_of_donor = labels.drop_duplicates("donor_label").set_index("donor_label")["species"].astype(object).to_dict()
            out["donors_with_more_than_one_species_in_cell_labels"] = int((labels.groupby("donor_label", observed=True)["species"].nunique() > 1).sum())
            if donR is None:
                out["nuclei_in_the_raw_file_only_by_donor_of_the_raw_file"] = None if (rowC < 0).any() else []
            else:
                tab = Counter((str(sp_of_donor.get(d, "donor not in cell_labels.parquet")), str(d)) for d in donR[rowC < 0])
                out["nuclei_in_the_raw_file_only_by_donor_of_the_raw_file"] = [{"species_of_the_donor_in_cell_labels": k[0], "donor_label_in_the_raw_file": k[1], "nuclei": int(v)} for k, v in sorted(tab.items())]
                # the donor that the raw file gives a matched nucleus against the donor of cell_labels.parquet
                lab_don = labels.set_index("cell_label")["donor_label"].astype(object).reindex(labR[rowC >= 0]).values
                out["matched_nuclei_whose_donor_in_the_raw_file_is_not_the_donor_in_cell_labels"] = int((donR[rowC >= 0] != lab_don).sum())
        out["seconds"] = round(time.time() - t0, 1)
        out["peak_rss_gib"] = round(maxrss_gib(), 2)
    return out


def compare(key):
    name = f"compare_{key}" + ("_test" if LIMIT else "")
    if part(name) and not FORCE:
        print(name, "done")
        return
    d = part(f"describe_{key}")
    assert d and d["md5_equals_the_checksum_of_the_file_list"], "describe the file first"
    mode = "counts" if d["values"]["holds_whole_numbers"] else "transform"
    labels = pd.read_parquet(LABELS, columns=["cell_label", "donor_label", "species"])
    out = compare_core(RAW[key], COUNTS, mode, limit=LIMIT, labels=labels, progress=f" {key}")
    out["key"] = key
    out["mode_chosen_because"] = f"describe_{key}: values that are not whole numbers = {d['values']['not_whole_numbers']}"
    part(name, out)
    print(json.dumps({k: v for k, v in out.items() if k not in ("by_donor",)}, indent=1, default=float))


# ---------------------------------------------------------------------------------------------- selftest
def write_h5ad(p, ptr, idx, dat, labels, genes, donors=None):
    with h5py.File(p, "w") as f:
        f.attrs["encoding-type"], f.attrs["encoding-version"] = "anndata", "0.1.0"
        x = f.create_group("X")
        x.attrs["encoding-type"], x.attrs["encoding-version"], x.attrs["shape"] = "csr_matrix", "0.1.0", np.array([len(ptr) - 1, len(genes)])
        x.create_dataset("data", data=dat, chunks=(20_000,), compression="gzip")
        x.create_dataset("indices", data=idx, chunks=(20_000,), compression="gzip")
        x.create_dataset("indptr", data=np.asarray(ptr, np.int64))
        for grp, name, vals in (("obs", "cell_label", labels), ("var", "gene_identifier", genes)):
            g = f.create_group(grp)
            g.attrs["_index"], g.attrs["encoding-type"], g.attrs["encoding-version"] = name, "dataframe", "0.2.0"
            g.attrs["column-order"] = np.array([], dtype=h5py.string_dtype())
            g.create_dataset(name, data=np.array(list(vals), dtype=object), dtype=h5py.string_dtype())
        if donors is not None:                                # a categorical column of obs, as anndata stores one
            cats, codes = np.unique(np.array([str(d) for d in donors], dtype=object), return_inverse=True)
            c = f["obs"].create_group("donor_label")
            c.attrs["encoding-type"], c.attrs["encoding-version"], c.attrs["ordered"] = "categorical", "0.2.0", False
            c.create_dataset("categories", data=np.array(list(cats), dtype=object), dtype=h5py.string_dtype())
            c.create_dataset("codes", data=codes.astype(np.int16))
            f["obs"].attrs["column-order"] = np.array(["donor_label"], dtype=h5py.string_dtype())
        for k in ("layers", "obsm", "obsp", "uns", "varm", "varp"):
            f.create_group(k)


def selftest():
    """Made-up files with planted differences: the first 3,000 nuclei of the counts file, and a changed copy of them."""
    t0 = time.time()
    T = OUT / "selftest"
    T.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(26)
    ns = 3000
    with h5py.File(COUNTS, "r") as fc:
        G = int(fc["X"].attrs["shape"][1])
        ip = fc["X/indptr"][:ns + 1].astype(np.int64)
        ptr, idx, dat = read_rows(fc, ip, 0, ns)
        lab, gen = index_of(fc, "obs")[:ns], index_of(fc, "var")
    write_h5ad(T / "C.h5ad", ptr, idx, dat, lab, gen)
    r = np.repeat(np.arange(ns, dtype=np.int64), np.diff(ptr))
    c = idx.astype(np.int64)
    v = dat.astype(np.int64)
    stored = set((r * G + c).tolist())
    rm_rows = rng.choice(ns, 7, replace=False)
    rm_genes = rng.choice(np.unique(c), 3, replace=False)
    in_rm_row, in_rm_gene = np.isin(r, rm_rows), np.isin(c, rm_genes)
    exp_c_unmatched_genes = int((in_rm_gene & ~in_rm_row).sum())
    keep = ~in_rm_row & ~in_rm_gene
    r, c, v = r[keep], c[keep], v[keep]
    pick = rng.choice(len(v), 14 + 4, replace=False)
    ch, drop = pick[:14], pick[14:]
    delta = np.array([1, 1, 2, 3, 5, 7, 25, 100, 1, 2, 1, -1, -1, -1])
    delta[11:] = np.where(v[ch[11:]] >= 2, -1, 4)            # a count of 1 cannot go down to 0 and stay a stored value
    v = v.copy()
    v[ch] += delta
    diff_rows, diff_cols, diff_vals = list(r[ch]), list(c[ch]), list(delta)
    diff_rows += list(r[drop]); diff_cols += list(c[drop]); diff_vals += list(-v[drop])
    keep2 = np.ones(len(v), bool)
    keep2[drop] = False
    r, c, v = r[keep2], c[keep2], v[keep2]
    ok_rows = np.setdiff1d(np.arange(ns), rm_rows)
    ok_genes = np.setdiff1d(np.arange(G), rm_genes)
    new = []
    while len(new) < 15:
        rr, cc = int(rng.choice(ok_rows)), int(rng.choice(ok_genes))
        if rr * G + cc not in stored and (rr, cc) not in new:
            new.append((rr, cc))
    new_v = np.array([1, 2, 3, 4, 5, 6] + [0] * 9)
    r = np.r_[r, [q[0] for q in new]]; c = np.r_[c, [q[1] for q in new]]; v = np.r_[v, new_v]
    diff_rows += [q[0] for q in new[:6]]; diff_cols += [q[1] for q in new[:6]]; diff_vals += list(new_v[:6])
    # five new nuclei and two new genes
    for i in range(5):
        cc = rng.choice(ok_genes, 30, replace=False)
        r = np.r_[r, np.full(30, ns + i)]; c = np.r_[c, cc]; v = np.r_[v, rng.integers(1, 9, 30)]
    rr = rng.choice(ok_rows, 13, replace=False)
    r = np.r_[r, rr]; c = np.r_[c, np.where(np.arange(13) % 2 == 0, G, G + 1)]; v = np.r_[v, rng.integers(1, 9, 13)]
    labR_all = np.r_[lab, [f"MADE-UP-NUCLEUS-{i}" for i in range(5)]]
    genR_all = np.r_[gen, ["MADE-UP:GENE-0", "MADE-UP:GENE-1"]]
    rows_kept = np.r_[ok_rows, np.arange(ns, ns + 5)]
    cols_kept = np.r_[ok_genes, [G, G + 1]]
    row_perm, col_perm = rng.permutation(rows_kept), rng.permutation(cols_kept)       # the order of rows and of columns in the made-up raw file
    new_row = np.full(ns + 5, -1, np.int64); new_row[row_perm] = np.arange(len(row_perm))
    new_col = np.full(G + 2, -1, np.int64); new_col[col_perm] = np.arange(len(col_perm))
    R = sp.coo_matrix((v.astype(np.float32), (new_row[r], new_col[c])), shape=(len(row_perm), len(col_perm)))
    assert R.nnz == len(v)
    Rc = sp.csr_matrix((R.data, (R.row, R.col)), shape=R.shape)       # explicit zeros are kept; indices within a row are then shuffled
    assert Rc.nnz == len(v), "the made-up matrix lost stored zeros"
    idx2, dat2 = Rc.indices.copy(), Rc.data.copy()
    for i in range(Rc.shape[0]):
        a, b = Rc.indptr[i], Rc.indptr[i + 1]
        q = rng.permutation(b - a)
        idx2[a:b], dat2[a:b] = idx2[a:b][q], dat2[a:b][q]
    # a donor for every nucleus of the made-up raw file: that of cell_labels.parquet, but another donor for three matched
    # nuclei; of the five made-up nuclei, three get a donor that cell_labels.parquet knows and two a made-up donor
    labels = pd.read_parquet(LABELS, columns=["cell_label", "donor_label", "species"])
    lab_ix = labels.set_index("cell_label")
    sp_lab, don_lab = (lab_ix[k].astype(object).reindex(lab).values for k in ("species", "donor_label"))
    assert not pd.isna(don_lab).any(), "a nucleus of the self-test has no row in cell_labels.parquet"
    d_known, sp_known = str(don_lab[ok_rows[0]]), str(sp_lab[ok_rows[0]])
    don_all = np.array([str(d) for d in don_lab] + [d_known] * 3 + ["MADE-UP-DONOR"] * 2, dtype=object)
    all_donors = sorted({str(d) for d in labels["donor_label"].astype(object)})
    for i in rng.choice(ok_rows, 3, replace=False):
        don_all[i] = next(d for d in all_donors if d != don_all[i])
    write_h5ad(T / "R_counts.h5ad", Rc.indptr, idx2, dat2, labR_all[row_perm], genR_all[col_perm], donors=don_all[row_perm])
    exp = {"nuclei": {"in_the_raw_file": ns - 7 + 5, "in_the_recovered_counts_file": ns, "in_both": ns - 7, "in_the_raw_file_only": 5, "in_the_recovered_counts_file_only": 7, "same_order": False},
           "genes": {"in_the_raw_file": G - 3 + 2, "in_the_recovered_counts_file": G, "in_both": G - 3, "in_the_raw_file_only": 2, "in_the_recovered_counts_file_only": 3, "same_order": False}}
    exp_sv = {"positions_stored_in_both_and_compared": int(keep.sum()) - 4, "positions_stored_in_the_raw_file_only": 15, "of_those_holding_a_nonzero_value": 6,
              "positions_stored_in_the_recovered_counts_file_only": 4, "of_those_holding_a_nonzero_count": 4, "of_the_raw_file_in_nuclei_without_a_match": 150,
              "of_the_raw_file_in_genes_without_a_match": 13, "of_those_nonzero": 13, "of_the_recovered_counts_file_in_genes_without_a_match": exp_c_unmatched_genes}
    exp_d = {"positions_stored_in_both_whose_values_differ": 14, "positions_whose_values_differ_counting_a_position_not_stored_as_0": 24,
             "nuclei_with_any_difference": len(set(diff_rows)), "genes_with_any_difference": len(set(diff_cols)),
             "sum_of_absolute_differences": float(np.abs(diff_vals).sum()), "sum_of_raw_minus_recovered": float(np.sum(diff_vals))}
    checks, results = [], {}

    def check(what, got, want):
        checks.append({"check": what, "got": got, "expected": want, "ok": bool(got == want)})

    for tag, kw in (("one span", {}), ("scattered rows", {"span": 0}), ("blocks of 512", {"block": 512}), ("blocks of 512, scattered", {"block": 512, "span": 0})):
        o = compare_core(T / "R_counts.h5ad", T / "C.h5ad", "counts", progress=" selftest", **kw)
        results[tag] = o
        for k in exp:
            check(f"{tag}: {k}", o[k], exp[k])
        for k, w in exp_sv.items():
            check(f"{tag}: stored values, {k}", o["stored_values"][k], w)
        for k, w in exp_d.items():
            check(f"{tag}: differences, {k}", o["differences"][k], w)
        check(f"{tag}: largest difference", o["differences"]["largest_difference"]["abs"], float(np.abs(diff_vals).max()))
        check(f"{tag}: differences by size", {k: w for k, w in o["differences"]["by_size_raw_minus_recovered"].items() if w},
              {(f"above {HB}" if k > HB else f"below -{HB}" if k < -HB else str(k)): w for k, w in sorted(Counter(int(np.clip(x, -HB - 1, HB + 1)) for x in diff_vals).items())})
        check(f"{tag}: equal in every value, nucleus and gene", o["equal_in_every_value_nucleus_and_gene"], False)
    # the tables by species and donor, and the lists of what is in one file only
    o = compare_core(T / "R_counts.h5ad", T / "C.h5ad", "counts", labels=labels, progress=" selftest")
    results["one span, with the tables by species and donor"] = o
    n_sp = Counter(str(sp_lab[i]) for i in ok_rows)
    got = {q["species"]: q for q in o["by_species"]}
    check("tables: nuclei of the raw file by species", {k: q["nuclei_of_the_raw_file"] for k, q in got.items()}, {**n_sp, "not in cell_labels.parquet": 5})
    check("tables: nuclei compared by species", {k: q["nuclei_compared"] for k, q in got.items()}, {**n_sp, "not in cell_labels.parquet": 0})
    check("tables: positions that differ by species", {k: q["positions_that_differ"] for k, q in got.items() if q["positions_that_differ"]}, dict(Counter(str(sp_lab[i]) for i in diff_rows)))
    check("tables: nuclei with any difference, all species", sum(q["nuclei_with_any_difference"] for q in got.values()), len(set(diff_rows)))
    check("tables: positions that differ by donor", {f"{q['species']} | {q['donor']}": q["positions_that_differ"] for q in o["by_donor"] if q["positions_that_differ"]},
          dict(Counter(f"{sp_lab[i]} | {don_lab[i]}" for i in diff_rows)))
    check("tables: nuclei of the raw file, all donors", sum(q["nuclei_of_the_raw_file"] for q in o["by_donor"]), ns - 7 + 5)
    check("tables: nuclei of the counts file only by species", o["nuclei_in_the_recovered_counts_file_only_by_species"], dict(Counter(str(sp_lab[i]) for i in rm_rows)))
    check("tables: nuclei of the counts file only by donor", {f"{q['species']} | {q['donor']}": q["nuclei"] for q in o["nuclei_in_the_recovered_counts_file_only_by_donor"]},
          dict(Counter(f"{sp_lab[i]} | {don_lab[i]}" for i in rm_rows)))
    check("tables: nuclei of the raw file only by the donor of the raw file",
          {f"{q['species_of_the_donor_in_cell_labels']} | {q['donor_label_in_the_raw_file']}": q["nuclei"] for q in o["nuclei_in_the_raw_file_only_by_donor_of_the_raw_file"]},
          {f"{sp_known} | {d_known}": 3, "donor not in cell_labels.parquet | MADE-UP-DONOR": 2})
    check("tables: matched nuclei whose donor in the raw file is not that of cell_labels.parquet", o["matched_nuclei_whose_donor_in_the_raw_file_is_not_the_donor_in_cell_labels"], 3)
    check("tables: donors with more than one species in cell_labels.parquet", o["donors_with_more_than_one_species_in_cell_labels"], 0)
    one = o["in_one_file_only"]
    check("lists: genes of the raw file only", sorted(q["gene_identifier"] for q in one["genes_in_the_raw_file_only_first_200"]), ["MADE-UP:GENE-0", "MADE-UP:GENE-1"])
    check("lists: genes of the counts file only", sorted(q["gene_identifier"] for q in one["genes_in_the_recovered_counts_file_only_first_200"]), sorted(str(gen[g]) for g in rm_genes))
    check("lists: nuclei of the raw file only", sorted(one["nuclei_in_the_raw_file_only_first_20"]), sorted(f"MADE-UP-NUCLEUS-{i}" for i in range(5)))
    check("lists: nuclei of the counts file only", sorted(one["nuclei_in_the_recovered_counts_file_only_first_20"]), sorted(str(lab[i]) for i in rm_rows))
    check("tables: the comparison itself is that of the run without tables", (o["differences"], o["stored_values"]), (results["one span"]["differences"], results["one span"]["stored_values"]))
    # the same matrix in another dtype: array against array, and the general path forced
    write_h5ad(T / "R_same.h5ad", ptr, idx, dat.astype(np.float32), lab, gen)
    for tag, kw in (("same matrix, array against array", {}), ("same matrix, general path", {"force_general": True}), ("same matrix, blocks of 700", {"block": 700})):
        o = compare_core(T / "R_same.h5ad", T / "C.h5ad", "counts", progress=" selftest", **kw)
        results[tag] = o
        check(f"{tag}: equal in every value, nucleus and gene", o["equal_in_every_value_nucleus_and_gene"], True)
        check(f"{tag}: positions compared", o["stored_values"]["positions_stored_in_both_and_compared"], int(len(dat)))
        check(f"{tag}: path", (o["blocks"]["compared_array_against_array"] > 0, o["blocks"]["compared_by_the_general_path"] > 0), (not kw.get("force_general"), bool(kw.get("force_general"))))
        check(f"{tag}: sums", o["sum_over_the_matched_nuclei_and_genes"]["raw_file"], float(dat.sum()))
    # transforms: a made-up raw file that holds float32(ln(1 + CPM)), and one that holds float32(log2(1 + CPM))
    k = dat.astype(np.float64)
    tot = np.repeat(rowsum(k, ptr), np.diff(ptr))
    for tname, vals in (("ln(1 + CPM)", np.log1p(1e6 * k / tot)), ("log2(1 + CPM)", np.log2(1.0 + 1e6 * k / tot))):
        fn = T / ("R_ln1p_cpm.h5ad" if tname.startswith("ln") else "R_log2_cpm.h5ad")
        write_h5ad(fn, ptr, idx, vals.astype(np.float32), lab, gen)
        for tag, kw in ((f"{tname}, array against array", {}), (f"{tname}, general path", {"force_general": True})):
            o = compare_core(fn, T / "C.h5ad", "transform", progress=" selftest", **kw)
            results[tag] = o
            ts = o["transforms_of_the_recovered_counts"]
            check(f"{tag}: bit-identical to its own transform", ts[tname]["values_not_bit_identical_as_float32"], 0)
            check(f"{tag}: values compared", ts[tname]["values"], int(len(dat)))
            check(f"{tag}: transforms it equals to float32 precision", [n_ for n_ in TRANSFORMS if ts[n_]["equal_to_float32_precision"]], [tname])
            check(f"{tag}: transforms within 1e-5", [n_ for n_ in TRANSFORMS if ts[n_]["equal_to_a_relative_error_of_1e-5_in_every_value"]], [tname])
    bad = [q for q in checks if not q["ok"]]
    out = {"files": tilde(T), "nuclei_taken_from_the_counts_file": ns, "planted": {"nuclei_removed": 7, "nuclei_added": 5, "genes_removed": 3, "genes_added": 2, "values_changed": 14,
                                                                                    "positions_dropped": 4, "positions_added_nonzero": 6, "positions_added_as_stored_zeros": 9,
                                                                                    "rows_and_columns_reordered": True, "indices_unsorted_within_rows": True},
           "checks": len(checks), "failed": len(bad), "failures": bad, "seconds": round(time.time() - t0, 1)}
    part("selftest", out)
    part("selftest_results", results)
    print(json.dumps(out, indent=1, default=float))
    if bad:
        raise SystemExit("selftest failed")


# ---------------------------------------------------------------------------------------------- downloads
def downloads():
    """What the transfers of the raw matrices left on disk. The commands of the log wrote the response headers of each
    GET request beside the HEAD responses (heads/<key>.get*.headers.txt); the time a transfer ended is on disk only
    for the last one, as the time of last change of the matrix (curl was not asked to set the time of the source)."""
    from email.utils import parsedate_to_datetime
    ls = part("lists") or {}
    out = {}
    for key, p in RAW.items():
        hs = []
        for q in (OUT / "heads").glob(f"{key}.get*.headers.txt"):
            assert sum(ln.startswith("HTTP/") for ln in open(q, encoding="latin-1")) == 1, f"{q.name} holds more than one response"
            hs.append((q, read_headers(q)))
        if not hs or not p.exists():
            continue
        hs.sort(key=lambda t: parsedate_to_datetime(t[1]["headers"]["date"]))
        size, mt = p.stat().st_size, p.stat().st_mtime
        trs = []
        for q, r in hs:
            h = r["headers"]
            cr = re.match(r"bytes (\d+)-(\d+)/(\d+)", h.get("content-range", ""))
            trs.append({"headers_file": tilde(q), "status": r["status"], "date_of_the_response": h.get("date"), "content_length": int(h["content-length"]),
                        "content_range": h.get("content-range"), "first_byte": int(cr.group(1)) if cr else 0, "etag": h.get("etag", "").strip('"'),
                        "last_modified": h.get("last-modified"), "x_amz_version_id": h.get("x-amz-version-id")})
        for i, t in enumerate(trs):
            t["bytes_kept_from_this_transfer"] = (trs[i + 1]["first_byte"] if i + 1 < len(trs) else size) - t["first_byte"]
            t["the_response_offers_the_bytes_to_the_end_of_the_file"] = bool(t["first_byte"] + t["content_length"] == size)
        t_first, t_last = (parsedate_to_datetime(trs[i]["date_of_the_response"]).timestamp() for i in (0, -1))
        head = ls.get("head_requests", {}).get(key, {})
        out[key] = {"file": tilde(p), "bytes": size, "last_change_of_the_file_local": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(mt)),
                    "last_change_of_the_file_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(mt)), "transfers": trs, "number_of_transfers": len(trs),
                    "bytes_kept_sum_to_the_size": bool(sum(t["bytes_kept_from_this_transfer"] for t in trs) == size),
                    "seconds_from_the_first_response_to_the_last_change_of_the_file": int(round(mt - t_first)),
                    "seconds_of_the_last_transfer": int(round(mt - t_last)),
                    "megabytes_per_second_of_the_last_transfer": round(trs[-1]["bytes_kept_from_this_transfer"] / 1e6 / max(mt - t_last, 1e-9), 1),
                    "one_etag_and_one_version_id_in_every_response": bool(len({(t["etag"], t["x_amz_version_id"], t["last_modified"]) for t in trs}) == 1),
                    "etag_equals_that_of_the_head_response": bool(head.get("etag") and all(t["etag"] == head["etag"] for t in trs))}
    part("downloads", out)
    print(json.dumps(out, indent=1))


# ---------------------------------------------------------------------------------------------- collect
RULES = {
    "a": "R1 holds whole numbers, has the same nuclei and genes, and equals the recovered counts in every value",
    "b": "R1 holds whole numbers and differs in a value, a nucleus or a gene",
    "c": "R1 does not hold whole numbers",
    "d": "R1 is no longer served",
}


def rule_for(d, c):
    """Rules (a) and (b) for one raw matrix, from its describe and compare parts; None while a part is missing."""
    if d is None:
        return None
    if not d["values"]["holds_whole_numbers"]:
        return "not whole numbers"
    if c is None or c["mode"] != "counts" or not c["all_rows_read"]:
        return None
    return "a" if c["equal_in_every_value_nucleus_and_gene"] else "b"


def collect():
    names = ["selftest_first_run", "selftest", "lists", "inputs", "downloads", "describe_R1", "compare_R1", "describe_R2", "compare_R2"]
    parts = {k: part(k) for k in names}
    ls, inp = parts["lists"], parts["inputs"]
    summary = {}
    if ls and inp:
        l1 = [t for t in ls["adviser_table"] if t["row"] == "L1"][0]["in_the_list"]
        am = inp["analysed_matrix"]
        summary["analysed_file_against_L1"] = {
            "bytes_local": am["bytes"], "bytes_in_the_list": l1["bytes"], "md5_local": am["md5"], "checksum_in_the_list": l1["checksum"],
            "same_bytes_and_md5_as_the_list": bool(am["bytes"] == l1["bytes"] and am["md5"] == l1["checksum"]),
            "etag_of_the_local_bytes_equals_the_etag_served_for_L1": am["an_etag_of_these_bytes_equals_the_head_response"],
            "lists_that_carry_this_entry": [f for f in ls["versions_listed"]["distinct_files"] if f["dataset"] == NAMES[0] and f["version"] == l1["version"] and f["kind"] == "log2"][0]["lists"]}
        summary["versions_listed"] = ls["versions_listed"]["by_list"]
        summary["name_change"] = {"last_list_with_" + NAMES[0]: ls["versions_listed"]["last_list_with_the_first_name"],
                                  "first_list_with_" + NAMES[1]: ls["versions_listed"]["first_list_with_the_second_name"]}
        summary["version_20250630_served"] = {k: {"status": ls["head_requests"][k]["status"], "date_of_the_response": ls["head_requests"][k]["date_of_the_response"]} for k in ("L1", "R1") if k in ls["head_requests"]}
        r1_status = ls["head_requests"].get("R1", {}).get("status")
        first = "d" if r1_status != 200 else rule_for(parts["describe_R1"], parts["compare_R1"])
        if first == "not whole numbers":
            first = "c"
        second = rule_for(parts["describe_R2"], parts["compare_R2"]) if first in ("c", "d") else "not needed"
        words2 = {"a": RULES["a"].replace("R1", "R2"), "b": RULES["b"].replace("R1", "R2"), "not needed": "not needed", None: None,
                  "not whole numbers": "R2 does not hold whole numbers: neither rule (a) nor rule (b) can be applied to it"}[second]
        summary["rule"] = {"rule_of_the_plan_block_that_applied": first, "in_words": RULES.get(first), "R2_under_rules_a_and_b": second, "R2_in_words": words2}
        c1, c2 = parts["compare_R1"], parts["compare_R2"]
        if first == "c" and c1 and c1["mode"] == "transform":
            ts = c1["transforms_of_the_recovered_counts"]
            q = ts["ln(1 + CPM)"]
            summary["R1_under_rule_c"] = {
                "all_nuclei_read": c1["all_rows_read"], "nuclei_compared": c1["matched_nuclei_compared"], "genes_in_both_files": c1["genes"]["in_both"],
                "stored_values_compared": q["values"], "same_positions_stored_in_both_files": c1["same_positions_stored"],
                "ln(1 + CPM) of the recovered counts": {k: q[k] for k in ("largest_absolute_error", "largest_relative_error", "values_with_relative_error_above_1e-5",
                                                                           "equal_to_a_relative_error_of_1e-5_in_every_value", "values_not_bit_identical_as_float64",
                                                                           "values_not_bit_identical_as_float32", "equal_to_float32_precision")},
                "transforms_it_equals_to_a_relative_error_of_1e-5": [n for n in TRANSFORMS if ts[n]["equal_to_a_relative_error_of_1e-5_in_every_value"]],
                "transforms_it_equals_to_float32_precision": [n for n in TRANSFORMS if ts[n]["equal_to_float32_precision"]]}
        if second in ("a", "b") and c2:
            summary["R2_against_the_recovered_counts"] = {
                "nuclei": c2["nuclei"], "genes": c2["genes"], "matched_nuclei_compared": c2["matched_nuclei_compared"], "stored_values": c2["stored_values"],
                "differences": {k: v for k, v in c2["differences"].items() if not isinstance(v, (list, dict)) or k == "largest_difference"},
                **{k: c2[k] for k in ("equal_in_every_value_of_the_matched_part", "same_nuclei_and_genes", "equal_in_every_value_nucleus_and_gene")}}
    out = {"test": "RV26: the raw matrix of the basal-ganglia release against the recovered counts (a check of the source)",
           "plan": f"analysis/redteam/revision/PLAN.md, RV26 block (commit {PLAN_COMMIT})", "script": "analysis/redteam/revision/rv26_bg_raw_counts_check.py",
           "stages_missing": [k for k in names if parts[k] is None and not (k.endswith("R2") and summary.get("rule", {}).get("R2_under_rules_a_and_b") == "not needed")],
           "summary": summary, **parts}
    json.dump(out, open(OUTJ, "w"), indent=1, default=float)
    print("wrote", tilde(OUTJ), "| stages missing:", out["stages_missing"])
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    stage = sys.argv[1] if len(sys.argv) > 1 else ""
    key = sys.argv[2] if len(sys.argv) > 2 else None
    if stage in ("describe", "compare") and key in RAW:
        {"describe": describe, "compare": compare}[stage](key)
    elif stage in ("selftest", "lists", "inputs", "downloads", "collect"):
        {"selftest": selftest, "lists": lists, "inputs": inputs, "downloads": downloads, "collect": collect}[stage]()
    else:
        raise SystemExit(__doc__)
