"""Brief 4, RV5: integer counts recovered from the basal-ganglia matrix (a gate).

PLAN.md (brief 4 block, committed alone as 11b1ca7 before this script existed) fixes the design and the gate.

The deposit's matrix (~/cellwarp_plans/cellwarp-basal-ganglia/analysis/hmba_data/aligned_log2_20250630.h5ad,
1,896,133 nuclei x 16,630 genes) stores x = log2(1 + w) with w = S * ln(1 + a * k): k is the integer count, a the
CPM of one count over the 16,630 aligned genes (a = 1e6 / sum of k) and S the constant that makes w sum to 1e6
within the nucleus (LOOKUPS_brief3.md, L3(b)). The basal-ganglia repository is only read; nothing is written to it.

Stages (run in this order; each is resumable and leaves a part file under data/revision/rv5/):
  provenance  size, sha256 and md5 of the h5ad; what the repository records about its source and checksum; what
              files already on disk say about a counts file in the same release. No download.
  recover     one streaming pass. Per nucleus: w = 2^x - 1; the two lowest distinct stored values are taken as
              counts 1 and 2 and give a (the root of ln(1 + 2a) / ln(1 + a) = w2 / w1) and S = w1 / ln(1 + a);
              k = expm1(w / S) / a for every stored value; counts = round(k). Writes the counts file
              (data/revision/rv5/aligned_counts_20250630.h5ad: X integer, same rows, columns and sparsity
              structure; obs gains the per-nucleus total count and genes detected) and per-nucleus statistics.
  verify      added with amendment 1 (below): the counts file is read back in full and the forward transform of
              its integers is compared with every stored value of the deposit's file, bit for bit as float32;
              the column indices of the counts file and of the mirror are compared with the deposit's, chunk
              by chunk.
  gate        the conditions of PLAN.md as amended; distributions; the nuclei that fail; reference checks.
  mirror      log1p CP10K of the counts, built with scanpy's normalize_total(target_sum=10_000) and log1p, the
              calls the primary pipeline makes (scripts/08_scaled_procrustes.py, lines 196 to 199), written in
              the mirror layout of Gate 3's R3 (analysis/redteam/gate3/r3_transform_policy.py: byte-identical
              copies of the deposit's analysis/bg/*.py, the deposit's file names, hmba_meta symlinked), with the
              per-(donor, group) sums in the deposit's pseudobulk schema.
  pbcheck     an addition; no gate reads it. The deposit's own build_pseudobulk.py (a byte-identical copy) is
              run on the mirror's h5ad and its sums are compared with the mirror's.
  collect     rv5_bg_counts_recovery.json

The gate. Condition (i) as registered ("within 0.001 of an integer") gave different answers under two readings:
relative, |k - n| / n <= 0.001, the measure LOOKUPS_brief3.md L3(b) reported ("largest relative deviation from
an integer 2.5e-05"), and absolute, |k - n| <= 0.001. The session stopped there. The adviser replaced condition
(i) by amendment 1 (PLAN.md, committed alone as 4e783e3 after the RV5 numbers were seen and before RV6 or RV7
ran): (i-a) in every nucleus every stored value inverts to less than 0.25 from the nearest integer >= 1;
(i-b) the forward transform of the recovered integer counts reproduces every stored value of the file bit for
bit in float32, over all nuclei. (ii), (iii) and (iv) stand. The provenance, recover, mirror and pbcheck stages
ran before the amendment and were not rerun; the gate stage was rerun after it (RV5_FORCE=1) with the amended
conditions added, and both readings of the original condition (i) are still reported. The verify stage is new.

Usage (repo root):  .venv/bin/python analysis/redteam/revision/rv5_bg_counts_recovery.py <stage>
A dry run on the first RV5_TEST_ROWS nuclei, written under RV5_TEST_DIR, is available through those two
environment variables; it is how the script was tried before the full pass.
"""
import hashlib, json, os, re, resource, shutil, subprocess, sys, time, warnings
from pathlib import Path

sys.dont_write_bytecode = True
import h5py
import numpy as np
import pandas as pd
import scipy.sparse as sp

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
BG = Path.home() / "cellwarp_plans/cellwarp-basal-ganglia"
H5REL = "analysis/hmba_data/aligned_log2_20250630.h5ad"
SRC = BG / H5REL
LABELS = BG / "analysis/hmba_meta/cell_labels.parquet"
META = BG / "analysis/hmba_meta/aligned_cell_metadata_20250630.csv"
DEP_PB = BG / "analysis/hmba_data/pseudobulk_recon.npz"
R3_MIRROR_JSON = REPO / "data/redteam_gate3/r3/mirror.json"
OUTJ = HERE / "rv5_bg_counts_recovery.json"
PY = os.path.abspath(".venv/bin/python")           # not resolve(): the venv interpreter is a symlink

FORCE = os.environ.get("RV5_FORCE", "") == "1"     # recompute a stage whose part file exists (used for the gate after amendment 1)
TOL_IA = 0.25                 # amendment 1, condition (i-a)
LIMIT = int(os.environ.get("RV5_TEST_ROWS", "0"))
if LIMIT:
    ROOT = Path(os.environ["RV5_TEST_DIR"]).resolve()
    OUTJ = ROOT / "rv5_test.json"
else:
    ROOT = (REPO / "data/revision").resolve()
OUT = ROOT / "rv5"
COUNTS = OUT / "aligned_counts_20250630.h5ad"
STATS = OUT / "per_nucleus.npz"
PBSUMS = OUT / "pseudobulk_counts_log1p.npz"
MIRROR = ROOT / "bg_mirror_counts_log1p"
LOGS = OUT / "logs"

ROWS = 16_384                 # nuclei per block of the streaming passes
SEED = 42
TOL_I = 1e-3                  # gate (i)
TOL_II = 1e-3                 # gate (ii): 0.1% of 1,000,000
TOL_IV = 1e-4                 # gate (iv)
FRAC_I = 0.9999
RHO_SPEARMAN = 0.99
A_LO, A_HI = 1e-6, 1e9        # search interval for a; the ratio ln(1+2a)/ln(1+a) falls from 2 to 1 as a grows
RHO_MAX = float(np.log1p(2 * A_LO) / np.log1p(A_LO))
RHO_MIN = float(np.log1p(2 * A_HI) / np.log1p(A_HI))
KBINS = [1, 2, 10, 50, 100, 300, 1000, 10000]      # count bins [1], [2, 10), [10, 50), ... for the deviation table


def tilde(p):
    return str(p).replace(str(Path.home()), "~")


def maxrss_gib(children=False):
    r = resource.getrusage(resource.RUSAGE_CHILDREN if children else resource.RUSAGE_SELF).ru_maxrss
    return r / 2**30 if sys.platform == "darwin" else r / 2**20       # bytes on macOS, KiB on Linux


def part(name, obj=None):
    p = OUT / f"part_{name}.json"
    if obj is None:
        return json.load(open(p)) if p.exists() else None
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump(obj, open(p, "w"), indent=1, default=float)
    return obj


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while b := f.read(1 << 24):
            h.update(b)
    return h.hexdigest()


def decode(a):
    return np.array([x.decode() if isinstance(x, bytes) else str(x) for x in a], dtype=object)


# ---------------------------------------------------------------------------------------------- provenance
def grep(path, pattern):
    out = []
    try:
        for i, line in enumerate(open(path, encoding="utf-8", errors="replace"), 1):
            if re.search(pattern, line):
                out.append({"file": tilde(path), "line": i, "text": line.rstrip("\n")[:400]})
    except (IsADirectoryError, FileNotFoundError):
        pass
    return out


def provenance():
    if part("provenance"):
        print("provenance: done")
        return
    t0 = time.time()
    h1, h2 = hashlib.sha256(), hashlib.md5()
    with open(SRC, "rb") as f:
        while b := f.read(1 << 24):
            h1.update(b)
            h2.update(b)
    st = SRC.stat()
    readme, manifest = BG / "README.md", BG / "DEPOSIT_DATA_MANIFEST.md"
    rec_md5 = sorted({m for p in (readme, manifest) for m in re.findall(r"md5\s+([0-9a-f]{32})", open(p).read())})
    rec_size = sorted({int(m) for p in (readme, manifest) for m in re.findall(r"(\d{11})\s+bytes", open(p).read())})
    src_pat = r"^(Dataset|Component|Taxonomy|Version|Bucket|Registry|Licence|h5ad|File|Size|md5)\s|^\s+\d{11} bytes, md5|originally retrieved|No acquisition command|not redistributed"
    head = subprocess.run(["git", "--no-optional-locks", "-C", str(BG), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    tracked = subprocess.run(["git", "--no-optional-locks", "-C", str(BG), "ls-files"], capture_output=True, text=True).stdout.split()
    counts_pat = r"(?i)aligned-raw|aligned_raw|raw\.h5ad|raw counts|raw count|counts file|count matri|integer counts"
    text_ext = (".md", ".txt", ".py", ".json", ".csv", ".log", ".sh", ".cff", "")
    searched, hits = [], []
    for rel in tracked:
        p = BG / rel
        if p.suffix in text_ext and p.stat().st_size < 3_000_000:
            searched.append(tilde(p))
            hits += grep(p, counts_pat)
    notes = Path.home() / "cellwarp_plans/cellwarp-bg-working-notes"
    extra = [p for p in sorted(notes.rglob("*")) if p.is_file() and p.suffix in text_ext and p.stat().st_size < 3_000_000] if notes.exists() else []
    extra += sorted((REPO / "analysis/redteam").glob("gate*/FEASIBILITY.md")) + sorted((REPO / "analysis/redteam").glob("gate*/IMPLEMENTATION_NOTES.md"))
    for p in extra:
        searched.append(tilde(p))
        hits += grep(p, r"(?i)aligned-raw|aligned_raw|raw\.h5ad|17\.16 GB")
    with h5py.File(SRC, "r") as f:
        shape = [int(v) for v in f["X"].attrs["shape"]]
        layout = {"X_encoding": str(f["X"].attrs["encoding-type"]), "data_dtype": str(f["X/data"].dtype), "nnz": int(f["X/data"].shape[0]),
                  "layers": list(f["layers"].keys()), "has_raw": "raw" in f, "uns_keys": list(f["uns"].keys())}
    out = {"file": tilde(SRC), "bytes": st.st_size, "mtime": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_mtime)),
           "sha256": h1.hexdigest(), "md5": h2.hexdigest(), "shape": shape, "layout": layout,
           "repository": {"path": tilde(BG), "head": head, "h5ad_tracked_in_git": H5REL in tracked,
                          "recorded_md5": rec_md5, "recorded_bytes": rec_size, "recorded_sha256": None,
                          "md5_matches": rec_md5 == [h2.hexdigest()], "bytes_match": rec_size == [st.st_size],
                          "source_and_checksum_lines": grep(readme, src_pat) + grep(manifest, src_pat)},
           "counts_file_in_same_release": {"pattern": counts_pat, "files_searched": len(searched), "hits": hits},
           "seconds": round(time.time() - t0, 1), "peak_rss_gib": round(maxrss_gib(), 2)}
    part("provenance", out)
    print(json.dumps({k: out[k] for k in ("bytes", "sha256", "md5", "seconds")}, indent=1))
    print("recorded md5", rec_md5, "matches", out["repository"]["md5_matches"], "| bytes", rec_size, out["repository"]["bytes_match"])
    print("counts-file hits:", json.dumps(hits, indent=1)[:3000])


# ---------------------------------------------------------------------------------------------- the inversion
def solve_a(rho):
    """Root in a of ln(1 + 2a) / ln(1 + a) = rho, by bisection on ln a (100 halvings of [ln 1e-6, ln 1e9])."""
    lo, hi = np.full(rho.shape, np.log(A_LO)), np.full(rho.shape, np.log(A_HI))
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        am = np.exp(mid)
        above = np.log1p(2 * am) / np.log1p(am) > rho
        lo, hi = np.where(above, mid, lo), np.where(above, hi, mid)
    return np.exp(0.5 * (lo + hi))


def invert_block(x, ptr):
    """x: float32 stored values of consecutive nuclei; ptr: their row pointers, ptr[0] == 0. Returns counts and statistics."""
    starts, lens = ptr[:-1], np.diff(ptr)
    m = len(lens)
    ri = np.repeat(np.arange(m, dtype=np.int32), lens)
    m1 = np.minimum.reduceat(x, starts)                                              # lowest stored level
    m2 = np.minimum.reduceat(np.where(x > m1[ri], x, np.float32(np.inf)), starts)    # second lowest distinct level
    two = np.isfinite(m2)
    w1 = np.exp2(m1.astype(np.float64)) - 1.0
    w2 = np.exp2(np.where(two, m2, m1).astype(np.float64)) - 1.0
    rho = w2 / w1
    solv = two & (rho > RHO_MIN) & (rho < RHO_MAX)
    a = solve_a(np.where(solv, rho, 1.5))
    S = w1 / np.log1p(a)
    w = np.exp2(x.astype(np.float64)) - 1.0
    k = np.expm1(w / S[ri]) / a[ri]
    bad = ~solv
    if bad.any():                          # no a: the nucleus cannot be inverted by this method; its counts are written as 0
        k[np.repeat(bad, lens)] = 0.0
    cnt = np.rint(k)
    ad = np.abs(k - cnt)
    del k
    st = {"two_levels": two, "solvable": solv, "a": np.where(solv, a, np.nan), "S": np.where(solv, S, np.nan),
          "rho": rho, "x_level1": m1, "x_level2": np.where(two, m2, np.float32(np.nan)),
          "row_sum_w": np.add.reduceat(w, starts),
          "max_abs_dev": np.maximum.reduceat(ad, starts), "max_rel_dev": np.maximum.reduceat(ad / np.maximum(cnt, 1.0), starts),
          "n_abs_dev_gt_tol": np.add.reduceat((ad > TOL_I).astype(np.int64), starts),
          "min_k": np.minimum.reduceat(cnt, starts), "max_k": np.maximum.reduceat(cnt, starts),
          "total": np.add.reduceat(cnt, starts), "n_genes": lens.astype(np.int32)}
    st["a_times_total"] = st["a"] * st["total"]
    # the forward transform of the rounded counts: CPM over the aligned genes, ln(1 + CPM), rescale to 1e6, log2(1 + .)
    a2 = 1e6 / st["total"]
    lg = np.log1p(a2[ri] * cnt)
    S2 = 1e6 / np.add.reduceat(lg, starts)
    xh = np.log2(1.0 + S2[ri] * lg)
    st["fwd_max_err"] = np.maximum.reduceat(np.abs(xh - x), starts)
    st["fwd_n_not_bit_exact"] = np.add.reduceat((xh.astype(np.float32) != x).astype(np.int64), starts)
    del xh, lg
    # the same inversion with a and S taken from the counts themselves (a = 1e6 / total): does any rounding change?
    k2 = np.expm1(w / S2[ri]) / a2[ri]
    c2 = np.rint(k2)
    st["refined_n_rounding_changed"] = np.add.reduceat((c2 != cnt).astype(np.int64), starts)
    st["refined_max_abs_dev"] = np.maximum.reduceat(np.abs(k2 - c2), starts)
    del k2, c2, w
    ci = cnt.astype(np.int64)
    big = ad > TOL_I
    glob = {"n_values": int(len(x)), "n_abs_gt_1e-3": int(big.sum()), "n_abs_gt_1e-2": int((ad > 1e-2).sum()),
            "n_abs_gt_0.1": int((ad > 0.1).sum()), "n_abs_gt_0.25": int((ad > 0.25).sum()),
            "max_abs_dev": float(ad.max()), "k_at_max_abs_dev": int(ci[int(np.argmax(ad))]),
            "smallest_k_with_abs_gt_1e-3": int(ci[big].min()) if big.any() else None,
            "hist": np.bincount(np.minimum(ci, 65535), minlength=65536),
            "hist_abs_gt_1e-3": np.bincount(np.minimum(ci[big], 65535), minlength=65536),
            "min_x": float(x.min())}
    return cnt.astype(np.int32), st, glob


PER = ("two_levels", "solvable", "a", "S", "rho", "x_level1", "x_level2", "row_sum_w", "max_abs_dev", "max_rel_dev",
       "n_abs_dev_gt_tol", "min_k", "max_k", "total", "n_genes", "a_times_total", "fwd_max_err", "fwd_n_not_bit_exact",
       "refined_n_rounding_changed", "refined_max_abs_dev")


def add_obs_column(g, name, arr):
    ds = g.create_dataset(name, data=arr)
    ds.attrs["encoding-type"] = "array"
    ds.attrs["encoding-version"] = "0.2.0"
    order = [str(o.decode() if isinstance(o, bytes) else o) for o in g.attrs["column-order"]]
    g.attrs["column-order"] = np.array(order + [name], dtype=h5py.string_dtype())


def recover():
    if COUNTS.exists() and STATS.exists() and part("recover"):
        print("recover: done")
        return
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = COUNTS.with_suffix(".h5ad.partial")
    t0 = time.time()
    with h5py.File(SRC, "r") as fs, h5py.File(tmp, "w") as fd:
        ip = fs["X/indptr"][:]
        n_all, G = (int(v) for v in fs["X"].attrs["shape"])
        n = LIMIT or n_all
        nnz = int(ip[n])
        assert np.diff(ip[:n + 1]).min() >= 1, "a nucleus with no stored value"
        for k_, v_ in fs.attrs.items():
            fd.attrs[k_] = v_
        for key in fs:
            if key != "X":
                fs.copy(fs[key], fd, name=key)
        gx = fd.create_group("X")
        for k_, v_ in fs["X"].attrs.items():
            gx.attrs[k_] = v_
        if LIMIT:
            gx.attrs["shape"] = np.array([n, G])
            gx.create_dataset("indices", data=fs["X/indices"][:nnz])
            gx.create_dataset("indptr", data=ip[:n + 1])
        else:
            fs.copy(fs["X/indices"], gx, name="indices")
            fs.copy(fs["X/indptr"], gx, name="indptr")
        print(f"skeleton copied {time.time() - t0:.0f}s", flush=True)
        d = gx.create_dataset("data", shape=(nnz,), dtype=np.int32, chunks=(65_536,), compression="gzip", compression_opts=4, shuffle=True)
        per = {}
        g = {"n_values": 0, "n_abs_gt_1e-3": 0, "n_abs_gt_1e-2": 0, "n_abs_gt_0.1": 0, "n_abs_gt_0.25": 0, "max_abs_dev": 0.0,
             "k_at_max_abs_dev": None, "smallest_k_with_abs_gt_1e-3": None, "min_x": np.inf,
             "hist": np.zeros(65536, np.int64), "hist_abs_gt_1e-3": np.zeros(65536, np.int64)}
        for s in range(0, n, ROWS):
            e = min(s + ROWS, n)
            lo, hi = int(ip[s]), int(ip[e])
            with np.errstate(all="ignore"):
                cnt, st, gl = invert_block(fs["X/data"][lo:hi], ip[s:e + 1] - lo)
            d[lo:hi] = cnt
            for key in PER:
                if key not in per:
                    per[key] = np.empty(n, dtype=st[key].dtype)
                per[key][s:e] = st[key]
            for key in ("n_values", "n_abs_gt_1e-3", "n_abs_gt_1e-2", "n_abs_gt_0.1", "n_abs_gt_0.25"):
                g[key] += gl[key]
            g["hist"] += gl["hist"]
            g["hist_abs_gt_1e-3"] += gl["hist_abs_gt_1e-3"]
            g["min_x"] = min(g["min_x"], gl["min_x"])
            if gl["max_abs_dev"] > g["max_abs_dev"]:
                g["max_abs_dev"], g["k_at_max_abs_dev"] = gl["max_abs_dev"], gl["k_at_max_abs_dev"]
            if gl["smallest_k_with_abs_gt_1e-3"] is not None:
                g["smallest_k_with_abs_gt_1e-3"] = min(x for x in (g["smallest_k_with_abs_gt_1e-3"], gl["smallest_k_with_abs_gt_1e-3"]) if x is not None)
            if (s // ROWS) % 8 == 0:
                print(f"  recover {e:,}/{n:,}  {time.time() - t0:.0f}s  rss {maxrss_gib():.1f} GiB", flush=True)
        if not LIMIT:
            ob = fd["obs"]
            add_obs_column(ob, "total_count", per["total"].astype(np.int64))
            add_obs_column(ob, "n_genes_detected", per["n_genes"].astype(np.int32))
            add_obs_column(ob, "cpm_of_one_count", per["a"])
            add_obs_column(ob, "a_times_total_count", per["a_times_total"])
            add_obs_column(ob, "max_abs_dev_from_integer", per["max_abs_dev"])
            add_obs_column(ob, "max_rel_dev_from_integer", per["max_rel_dev"])
            note = fd["uns"].create_dataset("rv5_note", data=(
                "Integer counts over the 16,630 aligned genes, recovered from aligned_log2_20250630.h5ad (HMBA-BG, release "
                "20250630) by analysis/redteam/revision/rv5_bg_counts_recovery.py (PONE-D-26-42571 revision, brief 4, RV5). "
                "The source stores log2(1 + S*ln(1 + a*k)); k is written here. obs: total_count = sum of k, n_genes_detected "
                "= stored non-zeros, cpm_of_one_count = a (from the two lowest levels)."), dtype=h5py.string_dtype())
            note.attrs["encoding-type"] = "string"
            note.attrs["encoding-version"] = "0.2.0"
    tmp.rename(COUNTS)
    np.savez(STATS, **per)
    hist, hbig = g.pop("hist"), g.pop("hist_abs_gt_1e-3")
    edges = KBINS + [65536]
    g["by_count_bin"] = [{"k_from": edges[i], "k_below": edges[i + 1], "values": int(hist[edges[i]:edges[i + 1]].sum()),
                          "values_abs_dev_gt_1e-3": int(hbig[edges[i]:edges[i + 1]].sum())} for i in range(len(KBINS))]
    g["values_at_or_above_65535"] = int(hist[65535])
    g["sum_of_counts_hist"] = int((hist * np.arange(65536)).sum())
    g["share_of_values_by_count"] = {str(k_): float(hist[k_] / hist.sum()) for k_ in (1, 2, 3, 4, 5)}
    out = {"nuclei": int(n), "genes": int(G), "stored_values": int(nnz), "rows_per_block": ROWS, "global": g,
           "counts_file": tilde(COUNTS), "counts_file_bytes": COUNTS.stat().st_size, "counts_dtype": "int32",
           "seconds": round(time.time() - t0, 1), "peak_rss_gib": round(maxrss_gib(), 2)}
    part("recover", out)
    print(json.dumps(out, indent=1))


# ---------------------------------------------------------------------------------------------- verify
def raw_chunks_differ(d1, d2):
    """Number of stored chunks whose raw (compressed) bytes differ between two datasets of identical layout."""
    assert d1.shape == d2.shape and d1.dtype == d2.dtype and d1.chunks == d2.chunks, "dataset layouts differ"
    step, bad, n = d1.chunks[0], 0, 0
    for off in range(0, d1.shape[0], step):
        f1, b1 = d1.id.read_direct_chunk((off,))
        f2, b2 = d2.id.read_direct_chunk((off,))
        bad += int(f1 != f2 or b1 != b2)
        n += 1
    return bad, n


def verify():
    """Amendment 1, condition (i-b), from the files as written: forward transform of the counts file against the deposit's values."""
    if part("verify") and not FORCE:
        print("verify: done")
        return
    t0 = time.time()
    out = {"what": "the counts file read back in full; forward transform (CPM over the 16,630 genes, ln(1 + CPM), rescaled to sum 1e6, "
                   "log2(1 + .), float64, cast to float32) compared with the deposit's stored float32 values by bit pattern"}
    with h5py.File(SRC, "r") as fs, h5py.File(COUNTS, "r") as fc:
        ip = fs["X/indptr"][:]
        n = LIMIT or len(ip) - 1
        ipc = fc["X/indptr"][:]
        out["indptr_identical_to_deposit"] = bool(np.array_equal(ip[:n + 1], ipc))
        tot_obs = fc["obs/total_count"][:] if "total_count" in fc["obs"] else None
        ng_obs = fc["obs/n_genes_detected"][:] if "n_genes_detected" in fc["obs"] else None
        mism, nval, maxerr, min_count, max_count, bad_tot, bad_ng, nuc_mism = 0, 0, 0.0, np.inf, 0, 0, 0, 0
        for s in range(0, n, ROWS):
            e = min(s + ROWS, n)
            lo, hi = int(ip[s]), int(ip[e])
            ptr = ip[s:e + 1] - lo
            starts, lens = ptr[:-1], np.diff(ptr)
            x = fs["X/data"][lo:hi]
            ci = fc["X/data"][lo:hi]
            c = ci.astype(np.float64)
            tot = np.add.reduceat(c, starts)
            ri = np.repeat(np.arange(e - s, dtype=np.int32), lens)
            lg = np.log1p((1e6 / tot)[ri] * c)
            xh = np.log2(1.0 + (1e6 / np.add.reduceat(lg, starts))[ri] * lg)
            neq = xh.astype(np.float32).view(np.uint32) != x.view(np.uint32)
            mism += int(neq.sum())
            nuc_mism += int((np.add.reduceat(neq.astype(np.int64), starts) > 0).sum())
            nval += len(x)
            maxerr = max(maxerr, float(np.abs(xh - x).max()))
            min_count, max_count = min(min_count, int(ci.min())), max(max_count, int(ci.max()))
            if tot_obs is not None:
                bad_tot += int((tot != tot_obs[s:e]).sum())
                bad_ng += int((lens != ng_obs[s:e]).sum())
            if (s // ROWS) % 8 == 0:
                print(f"  verify {e:,}/{n:,}  {time.time() - t0:.0f}s  mismatches {mism}", flush=True)
        out.update({"nuclei": int(n), "stored_values": nval, "values_not_reproduced_bit_for_bit": mism, "nuclei_with_a_value_not_reproduced": nuc_mism,
                    "max_abs_err_before_the_float32_cast": maxerr, "smallest_count": min_count, "largest_count": max_count,
                    "nuclei_whose_obs_total_count_differs_from_the_row_sum": bad_tot, "nuclei_whose_obs_n_genes_detected_differs_from_the_stored_nonzeros": bad_ng,
                    "seconds_data_pass": round(time.time() - t0, 1)})
        if not LIMIT:
            t1 = time.time()
            bad, nch = raw_chunks_differ(fs["X/indices"], fc["X/indices"])
            out["indices_counts_file_vs_deposit"] = {"chunks": nch, "chunks_whose_raw_bytes_differ": bad}
            mh = MIRROR / H5REL
            if mh.exists():
                with h5py.File(mh, "r") as fm:
                    bad, nch = raw_chunks_differ(fs["X/indices"], fm["X/indices"])
                    out["indices_mirror_vs_deposit"] = {"chunks": nch, "chunks_whose_raw_bytes_differ": bad}
                    out["indptr_mirror_identical_to_deposit"] = bool(np.array_equal(ip, fm["X/indptr"][:]))
            out["seconds_index_comparison"] = round(time.time() - t1, 1)
    out["seconds"] = round(time.time() - t0, 1)
    out["peak_rss_gib"] = round(maxrss_gib(), 2)
    part("verify", out)
    print(json.dumps(out, indent=1))


# ---------------------------------------------------------------------------------------------- gate
def qtab(v):
    if len(v) == 0:
        return {"n": 0}
    q = np.percentile(v, [0, 1, 5, 25, 50, 75, 95, 99, 100])
    return {"n": int(len(v)), "min": float(q[0]), "p1": float(q[1]), "p5": float(q[2]), "p25": float(q[3]), "median": float(q[4]),
            "p75": float(q[5]), "p95": float(q[6]), "p99": float(q[7]), "max": float(q[8]), "mean": float(np.mean(v))}


def reference_counts(x):
    """The inversion as LOOKUPS_brief3.md L3(b) ran it (COMMANDS_brief3.log, entries 58 and 70): one nucleus, brentq."""
    from scipy.optimize import brentq
    v = np.exp2(x.astype(np.float64)) - 1.0
    lv = np.unique(np.round(v, 6))
    a = brentq(lambda a_: np.log1p(2 * a_) / np.log1p(a_) - lv[1] / lv[0], 1e-6, 1e9)
    k = np.expm1(v * np.log1p(a) / lv[0]) / a
    return np.round(k), a


def gate():
    if part("gate") and not FORCE:
        print("gate: done")
        return
    from scipy.stats import spearmanr, pearsonr
    t0 = time.time()
    st = dict(np.load(STATS))
    n = len(st["total"])
    cl = pd.read_parquet(LABELS).iloc[:n]
    with h5py.File(SRC, "r") as f:
        lab = decode(f["obs/cell_label"][:n])
    assert np.array_equal(lab, cl["cell_label"].values), "cell_labels.parquet is not aligned to the h5ad rows"
    species, group, donor = (cl[c].astype(str).values for c in ("species", "group", "donor_label"))
    meta = pd.read_csv(META, usecols=["cell_label", "umi_count", "feature_matrix_label", "dataset_label"])
    positional = bool(len(meta) >= n and np.array_equal(meta["cell_label"].values[:n], lab))
    if not positional:
        meta = meta.set_index("cell_label").reindex(lab).reset_index()
    umi = meta["umi_count"].values[:n].astype(float)
    out = {"nuclei": n, "metadata_rows_aligned_by": "position (cell_label equal row for row)" if positional else "cell_label (reindexed)",
           "metadata_feature_matrix_label": sorted(map(str, meta["feature_matrix_label"].dropna().unique())),
           "metadata_dataset_label": sorted(map(str, meta["dataset_label"].dropna().unique()))}

    # nuclei with fewer than two distinct levels, or whose two lowest levels give no a
    two, solv = st["two_levels"], st["solvable"]
    out["fewer_than_two_levels"] = {"nuclei": int((~two).sum()), "two_levels_but_no_root_for_a": int((two & ~solv).sum()),
                                    "treatment": "a cannot be solved from two levels, so the nucleus fails (i) by definition; its "
                                                 "counts are written as 0 in the counts file and it is not in the mirror",
                                    "by_species": pd.Series(species[~solv]).value_counts().to_dict()}
    base = solv & (st["min_k"] >= 1)
    ok_ii = np.abs(st["a_times_total"] - 1e6) <= TOL_II * 1e6
    readings = {"relative": base & (st["max_rel_dev"] <= TOL_I), "absolute": base & (st["max_abs_dev"] <= TOL_I)}
    gi = {}
    for name, ok_i in readings.items():
        both = ok_i & ok_ii
        fail = ~both
        gi[name] = {"definition": "|k - n| / n <= 0.001 for every stored value, n = round(k) >= 1" if name == "relative"
                    else "|k - n| <= 0.001 for every stored value, n = round(k) >= 1",
                    "nuclei_passing_i": int(ok_i.sum()), "fraction_passing_i": float(ok_i.mean()), "i_holds": bool(ok_i.mean() >= FRAC_I),
                    "of_those_failing_ii": int((ok_i & ~ok_ii).sum()), "nuclei_passing_i_and_ii": int(both.sum()),
                    "fraction_passing_i_and_ii": float(both.mean()),
                    "a_times_total_range_in_those_nuclei": [float(st["a_times_total"][ok_i].min()), float(st["a_times_total"][ok_i].max())] if ok_i.any() else None,
                    "ii_holds": bool((ok_i & ~ok_ii).sum() == 0 and ok_i.any()),
                    "nuclei_failing_i_or_ii": int(fail.sum()),
                    "failing_by_species": {s: int(v) for s, v in pd.Series(species[fail]).value_counts().items()},
                    "failing_by_species_and_type": {f"{a}|{b}": int(v) for (a, b), v in pd.Series(1, index=pd.MultiIndex.from_arrays([species[fail], group[fail]])).groupby(level=[0, 1]).sum().items()}}
    out["i_ii"] = gi
    out["deviation"] = {"max_rel_dev_per_nucleus": qtab(st["max_rel_dev"][solv]), "max_abs_dev_per_nucleus": qtab(st["max_abs_dev"][solv]),
                        "nuclei_max_abs_dev_le": {str(t): int((st["max_abs_dev"][solv] <= t).sum()) for t in (1e-3, 1e-2, 0.1, 0.25, 0.49)},
                        "min_k_overall": float(st["min_k"][solv].min()), "max_k_overall": float(st["max_k"][solv].max()),
                        "max_k_per_nucleus": qtab(st["max_k"][solv]),
                        "nuclei_with_max_k_ge_50": int((st["max_k"][solv] >= 50).sum()),
                        "row_sum_of_w": [float(st["row_sum_w"].min()), float(st["row_sum_w"].max())],
                        "refined_a_values_whose_rounding_changes": int(st["refined_n_rounding_changed"][solv].sum()),
                        "refined_a_max_abs_dev_per_nucleus": qtab(st["refined_max_abs_dev"][solv]),
                        "a": qtab(st["a"][solv]), "rho": qtab(st["rho"][solv])}
    out["forward_all_nuclei"] = {"max_abs_err": float(np.nanmax(st["fwd_max_err"][solv])), "nuclei_with_err_gt_1e-4": int((st["fwd_max_err"][solv] > TOL_IV).sum()),
                                 "stored_values_not_reproduced_bit_for_bit_as_float32": int(st["fwd_n_not_bit_exact"][solv].sum()),
                                 "nuclei_with_any_value_not_bit_exact": int((st["fwd_n_not_bit_exact"][solv] > 0).sum()),
                                 "float32_spacing_at_x_in_8_16": float(np.spacing(np.float32(8.0)))}

    # (iii) recovered total against the metadata umi_count
    g3 = {}
    for sp_ in ("Human", "Macaque", "Marmoset"):
        m = (species == sp_) & solv
        have = m & np.isfinite(umi)
        rec = {"nuclei": int(m.sum()), "nuclei_with_umi_count": int(have.sum())}
        if have.sum() > 2:
            rec["spearman"] = float(spearmanr(st["total"][have], umi[have]).correlation)
            rec["pearson"] = float(pearsonr(st["total"][have], umi[have])[0])
            ratio = st["total"][have] / umi[have]
            rec["total_over_umi_count"] = {"median": float(np.median(ratio)), "p5": float(np.percentile(ratio, 5)), "p95": float(np.percentile(ratio, 95)),
                                           "max": float(ratio.max()), "nuclei_with_total_above_umi_count": int((ratio > 1).sum())}
        g3[sp_] = rec
    out["iii"] = {"by_species": g3, "threshold": RHO_SPEARMAN,
                  "holds": bool(all(g3[s].get("spearman", -1) >= RHO_SPEARMAN for s in ("Human", "Macaque")))}

    # (iv) forward transform on a random sample of 10,000 nuclei (seed 42), read back from the two files
    rng = np.random.default_rng(SEED)
    idx = np.sort(rng.choice(n, min(10_000, n), replace=False))
    errs, notbit, nvals = np.empty(len(idx)), 0, 0
    with h5py.File(SRC, "r") as fs, h5py.File(COUNTS, "r") as fc:
        ip = fs["X/indptr"][:n + 1]
        assert np.array_equal(ip, fc["X/indptr"][:])
        for j, i in enumerate(idx):
            x = fs["X/data"][ip[i]:ip[i + 1]]
            c = fc["X/data"][ip[i]:ip[i + 1]].astype(np.float64)
            lg = np.log1p(1e6 / c.sum() * c) if c.sum() > 0 else np.full(len(c), np.nan)
            xh = np.log2(1.0 + 1e6 * lg / lg.sum())
            errs[j] = np.abs(xh - x).max()
            notbit += int((xh.astype(np.float32) != x).sum())
            nvals += len(x)
        # the vectorized inversion against the L3(b) reference implementation, on 200 nuclei per species of that sample
        ref = {"nuclei": 0, "values": 0, "values_with_a_different_count": 0, "max_rel_diff_in_a": 0.0}
        for sp_ in ("Human", "Macaque", "Marmoset"):
            for i in idx[species[idx] == sp_][:200]:
                if not solv[i]:
                    continue
                kk, a_ref = reference_counts(fs["X/data"][ip[i]:ip[i + 1]])
                c = fc["X/data"][ip[i]:ip[i + 1]]
                ref["nuclei"] += 1
                ref["values"] += len(c)
                ref["values_with_a_different_count"] += int((kk != c).sum())
                ref["max_rel_diff_in_a"] = max(ref["max_rel_diff_in_a"], abs(a_ref - st["a"][i]) / a_ref)
    out["iv"] = {"sample": len(idx), "seed": SEED, "sample_by_species": pd.Series(species[idx]).value_counts().to_dict(),
                 "values": nvals, "max_abs_err": float(np.nanmax(errs)), "nuclei_with_err_gt_tol": int((~(errs <= TOL_IV)).sum()),
                 "values_not_bit_exact": notbit, "tolerance": TOL_IV, "holds": bool(np.all(errs <= TOL_IV)),
                 "note": "forward transform: CPM over the 16,630 genes, ln(1 + CPM), rescaled to sum 1e6, log2(1 + .), in float64, "
                         "from the counts read back from the counts file, against the float32 values stored in the deposit's file"}
    out["reference_implementation_check"] = ref

    for name in readings:
        gi[name]["gate_passes"] = bool(gi[name]["i_holds"] and gi[name]["ii_holds"] and out["iii"]["holds"] and out["iv"]["holds"])

    # the gate as amended (PLAN.md, amendment 1): (i) is replaced by (i-a) and (i-b); (ii), (iii), (iv) stand
    ver = part("verify")
    ok_ia = solv & (st["min_k"] >= 1) & (st["max_abs_dev"] < TOL_IA)
    ok_ib = solv & (st["fwd_n_not_bit_exact"] == 0)
    those = ok_ia & ok_ib
    fail = ~(those & ok_ii)
    jmax = int(np.nanargmax(np.where(solv, st["max_abs_dev"], -1.0)))
    am = {"i_a": {"definition": "in every nucleus, every stored value inverts to a number less than 0.25 from the nearest integer >= 1",
                  "nuclei_passing": int(ok_ia.sum()), "of": n, "largest_deviation": float(st["max_abs_dev"][jmax]),
                  "largest_count_in_the_nucleus_with_the_largest_deviation": float(st["max_k"][jmax]),
                  "smallest_recovered_integer": float(st["min_k"][solv].min()), "margin_to_0.25": float(TOL_IA - st["max_abs_dev"][jmax]),
                  "holds": bool(ok_ia.all())},
          "i_b": {"definition": "the forward transform of the recovered integer counts reproduces every stored value of the file bit for bit in float32, over all nuclei",
                  "during_recovery": {"stored_values": int(st["n_genes"].sum()), "values_not_reproduced": int(st["fwd_n_not_bit_exact"].sum()),
                                      "nuclei_with_a_value_not_reproduced": int((st["fwd_n_not_bit_exact"] > 0).sum())},
                  "read_back_from_the_counts_file": None if ver is None else {k: ver[k] for k in ("nuclei", "stored_values", "values_not_reproduced_bit_for_bit",
                                                                                               "nuclei_with_a_value_not_reproduced", "max_abs_err_before_the_float32_cast")},
                  "holds": bool(ok_ib.all() and ver is not None and ver["values_not_reproduced_bit_for_bit"] == 0 and ver["stored_values"] == int(st["n_genes"].sum()))},
          "ii": {"definition": "in those nuclei a x (sum of k) is within 0.1% of 1,000,000", "nuclei": int(those.sum()), "failing": int((those & ~ok_ii).sum()),
                 "a_times_total_range": [float(st["a_times_total"][those].min()), float(st["a_times_total"][those].max())] if those.any() else None,
                 "largest_relative_distance_from_1e6": float(np.abs(st["a_times_total"][those] / 1e6 - 1).max()) if those.any() else None,
                 "holds": bool(those.any() and (those & ~ok_ii).sum() == 0)},
          "iii": {"spearman": {s: g3[s].get("spearman") for s in ("Human", "Macaque")}, "holds": out["iii"]["holds"]},
          "iv": {"max_abs_err": out["iv"]["max_abs_err"], "sample": out["iv"]["sample"], "holds": out["iv"]["holds"]},
          "nuclei_failing_i_a_i_b_or_ii": int(fail.sum()),
          "failing_by_species_and_type": {f"{a}|{b}": int(v) for (a, b), v in pd.Series(1, index=pd.MultiIndex.from_arrays([species[fail], group[fail]])).groupby(level=[0, 1]).sum().items()}}
    am["passes"] = bool(am["i_a"]["holds"] and am["i_b"]["holds"] and am["ii"]["holds"] and am["iii"]["holds"] and am["iv"]["holds"])
    out["amended_gate"] = am
    # why the absolute reading of the registered condition (i) fails: pass rates by the nucleus's largest count, with a
    # from the two lowest levels (the registered method) and with a taken from the counts themselves (a = 1e6 / total)
    ref_ok = solv & (st["refined_max_abs_dev"] <= TOL_I)
    a_med = float(np.median(st["a"][solv]))
    ks = np.arange(1, 6001, dtype=np.float64)
    half_step = 0.5 * np.spacing(np.float32(8.0)) * np.log(2.0) * ks * np.log1p(a_med * ks) * (1 + a_med * ks) / (a_med * ks)
    out["registered_i_absolute_reading_detail"] = {
        "by_largest_count_in_the_nucleus": [{"largest_count_from": lo, "below": hi, "nuclei": int(m.sum()),
                                             "pass_with_a_from_the_two_lowest_levels": int((st["max_abs_dev"][m] <= TOL_I).sum()),
                                             "pass_with_a_from_the_counts": int((st["refined_max_abs_dev"][m] <= TOL_I).sum())}
                                            for lo, hi in ((1, 42), (42, 100), (100, 300), (300, 1000), (1000, 10**9))
                                            for m in [solv & (st["max_k"] >= lo) & (st["max_k"] < hi)]],
        "with_a_from_the_counts": {"nuclei_passing": int(ref_ok.sum()), "fraction": float(ref_ok.mean()), "largest_deviation": float(st["refined_max_abs_dev"][solv].max())},
        "float32": {"spacing_of_stored_values_for_x_in_8_to_16": float(np.spacing(np.float32(8.0))), "median_a": a_med,
                    "x_of_one_count_min_median_max": [float(st["x_level1"].min()), float(np.median(st["x_level1"])), float(st["x_level1"].max())],
                    "count_at_which_half_a_spacing_moves_the_inverted_value_by_0.001_at_the_median_a": int(ks[np.argmax(half_step >= TOL_I)]),
                    "note": "half a spacing dx of the stored x moves the inverted count by dx * ln2 * ln(1 + a*k) * (1 + a*k) / a"}}
    # distributions
    dist = {}
    for sp_ in ("Human", "Macaque", "Marmoset"):
        m = (species == sp_) & solv
        dist[sp_] = {"total_count": qtab(st["total"][m]), "genes_detected": qtab(st["n_genes"][m])}
    dist["all"] = {"total_count": qtab(st["total"][solv]), "genes_detected": qtab(st["n_genes"][solv])}
    out["distribution_by_species"] = dist
    df = pd.DataFrame({"species": species, "group": group, "total": st["total"], "genes": st["n_genes"]})
    out["per_species_and_type"] = [{"species": a, "type": b, "nuclei": int(len(d)), "median_total_count": float(d["total"].median()),
                                    "median_genes_detected": float(d["genes"].median())} for (a, b), d in df.groupby(["species", "group"])]
    out["donors_by_species"] = {s: int(pd.Series(donor[species == s]).nunique()) for s in ("Human", "Macaque", "Marmoset")}
    if not LIMIT:
        import anndata as ad
        A = ad.read_h5ad(COUNTS, backed="r")
        blk = A.X[:1000]
        out["counts_file_opens_with_anndata"] = {"shape": list(A.shape), "obs_columns": list(A.obs.columns), "X_dtype": str(blk.dtype),
                                                 "first_1000_rows_sum_equals_obs_total": bool(np.array_equal(np.asarray(blk.sum(1)).ravel(), A.obs["total_count"].values[:1000]))}
        A.file.close()
    out["seconds"] = round(time.time() - t0, 1)
    out["peak_rss_gib"] = round(maxrss_gib(), 2)
    part("gate", out)
    show = {k: out[k] for k in ("amended_gate", "fewer_than_two_levels", "iii", "iv", "forward_all_nuclei", "reference_implementation_check")}
    show["i_ii"] = {r: {k: v for k, v in d.items() if k != "failing_by_species_and_type"} for r, d in gi.items()}
    show["deviation"] = out["deviation"]
    print(json.dumps(show, indent=1, default=float))


# ---------------------------------------------------------------------------------------------- mirror
def build_tree():
    """The R3 mirror layout (r3_transform_policy.build): byte-identical scripts, three copied inputs, hmba_meta symlinked."""
    (MIRROR / "analysis/bg/results").mkdir(parents=True, exist_ok=True)
    (MIRROR / "analysis/hmba_data").mkdir(parents=True, exist_ok=True)
    (MIRROR / "analysis/results").mkdir(parents=True, exist_ok=True)
    r3 = json.load(open(R3_MIRROR_JSON))["script_sha256"]
    rec = {}
    for p in sorted((BG / "analysis/bg").glob("*.py")):
        dst = MIRROR / "analysis/bg" / p.name
        shutil.copy2(p, dst)
        assert sha256(dst) == sha256(p)
        rec[p.name] = sha256(p)
    for rel in ("analysis/bg/results/gene_lengths.csv", "analysis/bg/results/l2resid_results_Human_Mouse.json",
                "analysis/results/primary_human_macaque_ranking.csv"):
        shutil.copy2(BG / rel, MIRROR / rel)
    meta = MIRROR / "analysis/hmba_meta"
    if not meta.exists():
        meta.symlink_to(BG / "analysis/hmba_meta")
    return {"scripts": rec, "n_scripts": len(rec), "identical_to_the_scripts_gate3_r3_ran": rec == r3}


def mirror():
    if (MIRROR / H5REL).exists() and PBSUMS.exists() and part("mirror"):
        print("mirror: done")
        return
    import anndata as ad
    import scanpy as sc
    gt = part("gate")
    # The mirror was built before amendment 1, when this test read the relative reading of condition (i) (no nucleus
    # failed). Under the amended gate no nucleus fails either, so the mirror is the same; a rebuild would read this.
    if gt.get("amended_gate", {}).get("nuclei_failing_i_a_i_b_or_ii", gt["i_ii"]["relative"]["nuclei_failing_i_or_ii"]) != 0:
        raise SystemExit("nuclei fail (i) or (ii): the mirror must drop them; not implemented, stop")
    t0 = time.time()
    tree = build_tree()
    dst = MIRROR / H5REL
    tmp = dst.with_suffix(".h5ad.partial")
    cl = pd.read_parquet(LABELS)
    dep = np.load(DEP_PB, allow_pickle=True)
    donors, groups = np.array(sorted(cl["donor_label"].astype(str).unique())), np.array(sorted(cl["group"].astype(str).unique()))
    assert [str(x) for x in dep["donors"]] == list(donors) and [str(x) for x in dep["groups"]] == list(groups)
    nD, nG = len(donors), len(groups)
    codes = (cl["donor_label"].astype(str).map({d: i for i, d in enumerate(donors)}).values.astype(np.int64) * nG
             + cl["group"].astype(str).map({g: i for i, g in enumerate(groups)}).values.astype(np.int64))
    chk = {"max_abs_diff_vs_float64_reference": 0.0, "expm1_row_sum_min": np.inf, "expm1_row_sum_max": -np.inf, "value_min": np.inf, "value_max": -np.inf}
    with h5py.File(SRC, "r") as fs, h5py.File(COUNTS, "r") as fc, h5py.File(tmp, "w") as fd:
        ip = fc["X/indptr"][:]
        n, G = (int(v) for v in fc["X"].attrs["shape"])
        nnz = int(ip[n])
        for k_, v_ in fs.attrs.items():
            fd.attrs[k_] = v_
        for key in fs:                                    # obs, var and the empty groups exactly as in the deposit's file
            if key != "X":
                fs.copy(fs[key], fd, name=key)
        gx = fd.create_group("X")
        for k_, v_ in fs["X"].attrs.items():
            gx.attrs[k_] = v_
        if LIMIT:
            gx.attrs["shape"] = np.array([n, G])
            gx.create_dataset("indices", data=fs["X/indices"][:nnz])
            gx.create_dataset("indptr", data=ip)
        else:
            fs.copy(fs["X/indices"], gx, name="indices")
            fs.copy(fs["X/indptr"], gx, name="indptr")
        d = gx.create_dataset("data", shape=(nnz,), dtype=np.float32, chunks=(20_000,), compression="lzf")   # as R3's converted copy
        acc = np.zeros((nD * nG, G))
        count = np.bincount(codes[:n], minlength=nD * nG).astype(np.int64)
        for s in range(0, n, ROWS):
            e = min(s + ROWS, n)
            lo, hi = int(ip[s]), int(ip[e])
            ptr = ip[s:e + 1] - lo
            c = fc["X/data"][lo:hi]
            idx = fc["X/indices"][lo:hi]
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                A = ad.AnnData(sp.csr_matrix((c.astype(np.float32), idx, ptr), shape=(e - s, G)))
                sc.pp.normalize_total(A, target_sum=10_000)          # the primary pipeline's two calls
                sc.pp.log1p(A)
            X = A.X
            assert sp.issparse(X) and X.dtype == np.float32 and X.nnz == hi - lo and np.array_equal(X.indptr, ptr) and np.array_equal(X.indices, idx)
            y = X.data
            d[lo:hi] = y
            lens = np.diff(ptr)
            tot = np.add.reduceat(c.astype(np.float64), ptr[:-1])
            ref = np.log1p(1e4 * c / np.repeat(tot, lens))
            chk["max_abs_diff_vs_float64_reference"] = max(chk["max_abs_diff_vs_float64_reference"], float(np.abs(y - ref).max()))
            rs = np.add.reduceat(np.expm1(y.astype(np.float64)), ptr[:-1])
            chk["expm1_row_sum_min"], chk["expm1_row_sum_max"] = min(chk["expm1_row_sum_min"], float(rs.min())), max(chk["expm1_row_sum_max"], float(rs.max()))
            chk["value_min"], chk["value_max"] = min(chk["value_min"], float(y.min())), max(chk["value_max"], float(y.max()))
            oh = sp.csr_matrix((np.ones(e - s), (codes[s:e], np.arange(e - s))), shape=(nD * nG, e - s))
            P = (oh @ sp.csr_matrix((y.astype(np.float64), idx, ptr), shape=(e - s, G))).tocsr()
            rows = np.unique(P.nonzero()[0])
            acc[rows] += P[rows].toarray()
            if (s // ROWS) % 8 == 0:
                print(f"  mirror {e:,}/{n:,}  {time.time() - t0:.0f}s  rss {maxrss_gib():.1f} GiB", flush=True)
        uns_log1p = "log1p" in fd["uns"]
    tmp.rename(dst)
    np.savez(PBSUMS, acc_log1p_cp10k=acc, count=count, donors=donors, groups=groups, donor_species=dep["donor_species"],
             genes_id=dep["genes_id"], genes_sym=dep["genes_sym"], nD=np.int64(nD), nG=np.int64(nG))
    pb = {k: dep[k] for k in dep.files}                    # the deposit's schema, key for key (as r3_transform_policy.build)
    if not LIMIT:
        assert np.array_equal(dep["count"], count), "per-(donor, group) nucleus counts differ from the deposit's"
    pb["acc"] = acc.astype(dep["acc"].dtype)
    pb["count"] = count.astype(dep["count"].dtype)
    for name in ("pseudobulk_recon.npz", "pseudobulk.npz"):
        np.savez(MIRROR / "analysis/hmba_data" / name, **pb)
    out = {"mirror": tilde(MIRROR), "tree": tree, "h5ad": tilde(dst), "h5ad_bytes": dst.stat().st_size, "h5ad_sha256": sha256(dst),
           "file_name_note": "the deposit's file name (aligned_log2_...) is kept so the unmodified scripts find it; the content is log1p CP10K of the recovered counts",
           "built_with": "scanpy.pp.normalize_total(target_sum=10_000) then scanpy.pp.log1p, on float32 counts, block by block",
           "scanpy": __import__("importlib.metadata").metadata.version("scanpy"), "nuclei": n, "nuclei_dropped": 0, "stored_values": nnz,
           "checks": chk, "uns_has_log1p_key": bool(uns_log1p),
           "pseudobulk_sums": {"file": tilde(PBSUMS), "sha256": sha256(PBSUMS), "donors": int(nD), "groups": int(nG),
                               "counts_identical_to_deposit": bool(np.array_equal(dep["count"], count)) if not LIMIT else None,
                               "mirror_files": ["analysis/hmba_data/pseudobulk_recon.npz", "analysis/hmba_data/pseudobulk.npz"],
                               "acc_dtype_in_mirror": str(dep["acc"].dtype)},
           "seconds": round(time.time() - t0, 1), "peak_rss_gib": round(maxrss_gib(), 2)}
    part("mirror", out)
    print(json.dumps({k: v for k, v in out.items() if k != "tree"}, indent=1))
    print("scripts identical to the ones R3 ran:", tree["identical_to_the_scripts_gate3_r3_ran"], tree["n_scripts"])


# ---------------------------------------------------------------------------------------------- pbcheck
def pbcheck():
    if part("pbcheck"):
        print("pbcheck: done")
        return
    t0 = time.time()
    root = OUT / "pbcheck"
    (root / "analysis/bg").mkdir(parents=True, exist_ok=True)
    (root / "analysis/hmba_data").mkdir(parents=True, exist_ok=True)
    src = BG / "analysis/bg/build_pseudobulk.py"
    shutil.copy2(src, root / "analysis/bg/build_pseudobulk.py")
    assert sha256(root / "analysis/bg/build_pseudobulk.py") == sha256(src)
    for link, target in ((root / H5REL, MIRROR / H5REL), (root / "analysis/hmba_meta", BG / "analysis/hmba_meta")):
        if not link.exists():
            link.symlink_to(target)
    LOGS.mkdir(parents=True, exist_ok=True)
    log = LOGS / "pbcheck__build_pseudobulk.log"
    with open(log, "w") as f:
        f.write(f"$ cd {root} && {PY} analysis/bg/build_pseudobulk.py\n")
        f.flush()
        r = subprocess.run([PY, "analysis/bg/build_pseudobulk.py"], cwd=root, env=dict(os.environ, OMP_NUM_THREADS="4", PYTHONDONTWRITEBYTECODE="1"),
                           stdout=f, stderr=subprocess.STDOUT)
        f.write(f"\nexit {r.returncode} after {time.time() - t0:.0f}s\n")
    if r.returncode != 0:
        raise SystemExit(f"build_pseudobulk.py failed in the check tree; see {log}")
    a = np.load(root / "analysis/hmba_data/pseudobulk_recon.npz", allow_pickle=True)
    b = np.load(MIRROR / "analysis/hmba_data/pseudobulk_recon.npz", allow_pickle=True)
    c = np.load(PBSUMS, allow_pickle=True)
    diff = np.abs(a["acc"].astype(np.float64) - b["acc"].astype(np.float64))
    diff64 = np.abs(a["acc"].astype(np.float64) - c["acc_log1p_cp10k"])
    out = {"script": "analysis/bg/build_pseudobulk.py (byte-identical copy of the deposit's)", "script_sha256": sha256(src), "log": tilde(log),
           "donors_groups_identical": bool([str(x) for x in a["donors"]] == [str(x) for x in b["donors"]] and [str(x) for x in a["groups"]] == [str(x) for x in b["groups"]]),
           "counts_identical": bool(np.array_equal(a["count"], b["count"])), "nuclei_counted": int(a["count"].sum()),
           "acc_identical_as_float32": bool(np.array_equal(a["acc"], b["acc"])),
           "acc_max_abs_diff_vs_mirror_float32": float(diff.max()),
           "acc_max_rel_diff_vs_mirror_float32": float((diff / np.maximum(np.abs(b["acc"]), 1.0)).max()),
           "acc_max_rel_diff_vs_rv5_float64_sums": float((diff64 / np.maximum(np.abs(c["acc_log1p_cp10k"]), 1.0)).max()),
           "seconds": round(time.time() - t0, 1), "child_peak_rss_gib": round(maxrss_gib(children=True), 2)}
    part("pbcheck", out)
    print(json.dumps(out, indent=1))


# ---------------------------------------------------------------------------------------------- collect
def collect():
    parts = {k: part(k) for k in ("provenance", "recover", "verify", "gate", "mirror", "pbcheck")}
    missing = [k for k, v in parts.items() if v is None]
    out = {"test": "RV5: integer counts recovered from the basal-ganglia matrix (a gate)",
           "plan": "analysis/redteam/revision/PLAN.md, brief 4 block (commit 11b1ca7) and amendment 1 to RV5 (commit 4e783e3)",
           "script": "analysis/redteam/revision/rv5_bg_counts_recovery.py", "seed": SEED, "stages_missing": missing,
           "stage_order_as_run": ["provenance", "recover", "gate (original conditions)", "mirror", "pbcheck", "collect",
                                  "-- amendment 1 committed (4e783e3) --", "verify", "gate (rerun, amended conditions added)", "collect"],
           "tolerances": {"i_as_registered": TOL_I, "i_fraction_of_nuclei_as_registered": FRAC_I, "i_a_amended": TOL_IA, "ii_relative": TOL_II,
                          "iii_spearman": RHO_SPEARMAN, "iv": TOL_IV},
           **parts}
    if parts["gate"]:
        g = parts["gate"]
        am = g.get("amended_gate")
        out["gate_summary"] = {
            "amended_gate": None if am is None else {
                "i_a": {k: am["i_a"][k] for k in ("nuclei_passing", "of", "largest_deviation", "holds")},
                "i_b": {"values_not_reproduced_during_recovery": am["i_b"]["during_recovery"]["values_not_reproduced"],
                        "values_not_reproduced_on_read_back": None if am["i_b"]["read_back_from_the_counts_file"] is None
                        else am["i_b"]["read_back_from_the_counts_file"]["values_not_reproduced_bit_for_bit"],
                        "stored_values": am["i_b"]["during_recovery"]["stored_values"], "holds": am["i_b"]["holds"]},
                "ii": {k: am["ii"][k] for k in ("failing", "a_times_total_range", "holds")},
                "iii": am["iii"], "iv": am["iv"], "nuclei_dropped": am["nuclei_failing_i_a_i_b_or_ii"], "passes": am["passes"]},
            "i_relative_reading": {k: g["i_ii"]["relative"][k] for k in ("nuclei_passing_i", "fraction_passing_i", "i_holds")},
            "i_absolute_reading": {k: g["i_ii"]["absolute"][k] for k in ("nuclei_passing_i", "fraction_passing_i", "i_holds")},
            "ii_relative_reading": {k: g["i_ii"]["relative"][k] for k in ("of_those_failing_ii", "a_times_total_range_in_those_nuclei", "ii_holds")},
            "ii_absolute_reading": {k: g["i_ii"]["absolute"][k] for k in ("of_those_failing_ii", "a_times_total_range_in_those_nuclei", "ii_holds")},
            "iii": {s: g["iii"]["by_species"][s].get("spearman") for s in ("Human", "Macaque")}, "iii_holds": g["iii"]["holds"],
            "iv_max_abs_err": g["iv"]["max_abs_err"], "iv_holds": g["iv"]["holds"],
            "gate_passes_relative_reading": g["i_ii"]["relative"]["gate_passes"], "gate_passes_absolute_reading": g["i_ii"]["absolute"]["gate_passes"]}
    json.dump(out, open(OUTJ, "w"), indent=1, default=float)
    print("wrote", OUTJ, "| missing stages:", missing)
    if "gate_summary" in out:
        print(json.dumps(out["gate_summary"], indent=1))


if __name__ == "__main__":
    stage = sys.argv[1] if len(sys.argv) > 1 else ""
    fn = {"provenance": provenance, "recover": recover, "verify": verify, "gate": gate, "mirror": mirror, "pbcheck": pbcheck,
          "collect": collect}.get(stage)
    if fn is None:
        raise SystemExit(__doc__)
    fn()
