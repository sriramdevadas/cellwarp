"""brief5_common.py: helpers shared by the brief 5 scripts (rv8 ... rv13). Not a test; it has no JSON.

What is here, so that the six scripts apply one definition of each:
  - the memory rule (a watchdog that ends the run if resident memory passes 20 GiB);
  - the common counts rule of PLAN.md ("a matrix counts as counts if at least 99.99% of its stored
    non-zero values are integers; report the share and the maximum");
  - a download helper that records URL, size and sha256;
  - a loader for deposited scripts (imported as modules, never edited, no bytecode written);
  - a stand-in for the name `cellxgene_census` inside a deposited script, which makes the one change
    PLAN.md orders for RV8 and RV9: soma_joinid is requested in the obs query and is what the script
    passes as obs_coords;
  - readers that inspect an h5ad by content (h5py, in blocks) and take selected rows from a backed file.
"""
import sys

sys.dont_write_bytecode = True

import hashlib
import importlib.util
import json
import os
import resource
import subprocess
import threading
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
REV = Path(__file__).resolve().parent
DATA = ROOT / "data" / "revision"
MEM_LIMIT = 20 * 1024 ** 3
COUNTS_SHARE = 0.9999  # PLAN.md, common rules


# --------------------------------------------------------------------------- memory rule
def peak_rss_bytes():
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(r) if sys.platform == "darwin" else int(r) * 1024


def current_rss_bytes():
    import psutil
    return int(psutil.Process().memory_info().rss)


def start_watchdog(label, stop_json=None):
    """Ends the process (exit status 3) if resident memory passes 20 GiB. Polls every 0.2 s."""
    def loop():
        while True:
            cur = max(current_rss_bytes(), peak_rss_bytes())
            if cur > MEM_LIMIT:
                msg = {"test": label, "stopped": "resident memory passed 20 GiB", "rss_bytes": cur,
                       "time": time.strftime("%Y-%m-%d %H:%M:%S")}
                if stop_json is not None:
                    with open(stop_json, "w") as f:
                        json.dump(msg, f, indent=1)
                sys.stderr.write(f"{label} STOPPED: resident memory {cur / 1024 ** 3:.2f} GiB passed 20 GiB\n")
                sys.stderr.flush()
                os._exit(3)
            time.sleep(0.2)
    t = threading.Thread(target=loop, daemon=True)
    t.start()
    return t


def run_workers(cmds, label, log_dir, poll=0.5):
    """Run several worker processes of one test side by side. The memory rule is applied to their sum: if the
    resident memory of all workers together passes 20 GiB, all are killed and the run stops (exit status 3).
    Returns {"peak_total_rss_bytes", "seconds", "returncodes"}."""
    import psutil
    log_dir = Path(log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    procs, files = [], []
    t0 = time.time()
    for i, cmd in enumerate(cmds):
        fh = open(log_dir / f"{label}_worker{i}.log", "a")
        files.append(fh)
        procs.append(subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT, cwd=str(ROOT)))
    peak = 0
    while any(p.poll() is None for p in procs):
        total = 0
        for p in procs:
            if p.poll() is None:
                try:
                    pp = psutil.Process(p.pid)
                    total += pp.memory_info().rss + sum(c.memory_info().rss for c in pp.children(recursive=True))
                except psutil.Error:
                    pass
        peak = max(peak, total)
        if total > MEM_LIMIT:
            for p in procs:
                if p.poll() is None:
                    p.kill()
            sys.stderr.write(f"{label} STOPPED: workers together reached {total / 1024 ** 3:.2f} GiB (limit 20 GiB)\n")
            sys.exit(3)
        time.sleep(poll)
    for fh in files:
        fh.close()
    return {"peak_total_rss_bytes": int(peak), "seconds": round(time.time() - t0, 1),
            "returncodes": [p.returncode for p in procs], "workers": len(procs)}


# TileDB settings for worker processes that read Census side by side: smaller read buffers and fewer
# threads than the defaults, so several fit in memory. They do not change what is read.
WORKER_TILEDB_CONFIG = {"soma.init_buffer_bytes": 256 * 1024 ** 2, "py.init_buffer_bytes": 256 * 1024 ** 2,
                        "sm.compute_concurrency_level": "2"}


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')} rss {current_rss_bytes() / 1024 ** 3:5.2f} peak {peak_rss_bytes() / 1024 ** 3:5.2f} GiB] {msg}",
          flush=True)


# --------------------------------------------------------------------------- counts rule
class CountsCheck:
    """PLAN.md: 'a matrix counts as counts if at least 99.99% of its stored non-zero values are integers.
    Report the share and the maximum for every matrix used.' Values are fed in blocks."""

    def __init__(self, what):
        self.what = what
        self.n_stored = 0
        self.n_nonzero = 0
        self.n_noninteger = 0
        self.n_negative = 0
        self.max = None
        self.min_nonzero = None

    def add(self, values):
        v = np.asarray(values).ravel()
        if v.size == 0:
            return
        self.n_stored += int(v.size)
        nz = v[v != 0]
        if nz.size == 0:
            return
        self.n_nonzero += int(nz.size)
        if not np.issubdtype(nz.dtype, np.integer):
            self.n_noninteger += int(np.count_nonzero(nz != np.rint(nz)))
        self.n_negative += int(np.count_nonzero(nz < 0))
        mx, mn = float(nz.max()), float(nz.min())
        self.max = mx if self.max is None else max(self.max, mx)
        self.min_nonzero = mn if self.min_nonzero is None else min(self.min_nonzero, mn)

    def result(self):
        share = None if self.n_nonzero == 0 else 1.0 - self.n_noninteger / self.n_nonzero
        return {"matrix": self.what,
                "stored_values_tested": self.n_stored,
                "stored_nonzero_values": self.n_nonzero,
                "noninteger_nonzero_values": self.n_noninteger,
                "share_integer_of_stored_nonzero": share,
                "maximum": self.max,
                "minimum_nonzero": self.min_nonzero,
                "negative_values": self.n_negative,
                "rule": "counts if share_integer_of_stored_nonzero >= 0.9999 (PLAN.md, common rules)",
                "is_counts_by_rule": bool(share is not None and share >= COUNTS_SHARE)}


def counts_check_array(what, values):
    c = CountsCheck(what)
    c.add(values)
    return c.result()


# --------------------------------------------------------------------------- downloads
def sha256_file(path, block=16 * 1024 * 1024):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(block)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def fetch(url, dest, registry_path, note=None):
    """Download url to dest with curl (resumable, retried) and append a record (URL, size, sha256, headers)
    to the JSON list at registry_path. A file already recorded there with the same URL is not fetched again."""
    dest = Path(dest)
    registry_path = Path(registry_path)
    reg = json.load(open(registry_path)) if registry_path.exists() else []
    for r in reg:
        if r["url"] == url and Path(r["path"]) == dest and dest.exists() and dest.stat().st_size == r["bytes"]:
            return r
    dest.parent.mkdir(parents=True, exist_ok=True)
    head = subprocess.run(["curl", "-sS", "-I", "-L", "-m", "120", url], capture_output=True, text=True).stdout
    hdr = {}
    for line in head.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            if k.strip().lower() in ("content-length", "last-modified", "etag", "content-type"):
                hdr[k.strip().lower()] = v.strip()
    started = time.strftime("%Y-%m-%d %H:%M:%S %Z")
    t0 = time.time()
    part = dest.with_name(dest.name + ".part")
    for attempt in range(1, 21):
        p = subprocess.run(["curl", "-sS", "-L", "--fail", "-C", "-", "--retry", "5", "--retry-delay", "10",
                            "--connect-timeout", "60", "-o", str(part), url], capture_output=True, text=True)
        if p.returncode == 0:
            break
        sys.stderr.write(f"curl attempt {attempt} for {url} exited {p.returncode}: {p.stderr.strip()[:300]}\n")
        time.sleep(15)
    else:
        raise RuntimeError(f"download failed after 20 attempts: {url}")
    part.rename(dest)
    rec = {"url": url, "path": str(dest), "bytes": dest.stat().st_size, "sha256": sha256_file(dest),
           "head_response": hdr, "started": started, "seconds": round(time.time() - t0, 1),
           "finished": time.strftime("%Y-%m-%d %H:%M:%S %Z")}
    if note:
        rec["note"] = note
    if "content-length" in hdr:
        rec["bytes_equal_content_length"] = bool(int(hdr["content-length"]) == rec["bytes"])
    reg = json.load(open(registry_path)) if registry_path.exists() else []
    reg.append(rec)
    tmp = registry_path.with_suffix(".tmp")
    with open(tmp, "w") as f:
        json.dump(reg, f, indent=1)
    tmp.rename(registry_path)
    return rec


# --------------------------------------------------------------------------- deposited scripts as modules
def load_script(relpath, name):
    """Import a deposited script as a module (its `if __name__ == "__main__"` block does not run)."""
    path = ROOT / relpath
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def file_sha256_text(relpath):
    return hashlib.sha256((ROOT / relpath).read_bytes()).hexdigest()


class CensusByIdProxy:
    """Stands in for the module `cellxgene_census` inside a deposited script (set as that script's global name).

    The one change of PLAN.md (RV8, RV9): `get_obs` is the script's own call with "soma_joinid" added to
    the requested columns, and the frame it returns is indexed by soma_joinid. The script's unchanged line
        soma_joinids = obs_df.index.values
    therefore yields the soma_joinid of the cells it selected, and those are what it passes as obs_coords.
    Everything else is passed through to the real library. `get_anndata` additionally asks for soma_joinid,
    checks that the cells returned are exactly the cells requested, in order, and removes the column again
    before handing the AnnData to the script, so the script sees the columns it asked for."""

    def __init__(self, counts_label=None):
        import cellxgene_census as real
        self._real = real
        self.obs_calls = []
        self.anndata_calls = []
        self.fetched_joinids = []
        # every stored value of every matrix handed to the script goes through the counts rule,
        # before the script normalizes it
        self.counts = CountsCheck(counts_label) if counts_label else None

    def __getattr__(self, name):
        return getattr(self._real, name)

    def get_obs(self, census, organism, **kw):
        # every argument of the script's call is passed through as given; only column_names gains soma_joinid
        value_filter = kw.get("value_filter")
        column_names = kw.get("column_names")
        cols = list(column_names) if column_names is not None else None
        if cols is not None and "soma_joinid" not in cols:
            cols = cols + ["soma_joinid"]
        kw2 = dict(kw)
        kw2["column_names"] = cols
        df = self._real.get_obs(census, organism, **kw2)
        pos = np.arange(len(df), dtype=np.int64)
        jid = df["soma_joinid"].to_numpy(dtype=np.int64)
        self.obs_calls.append({"value_filter": value_filter, "rows": int(len(df)),
                               "default_index_is_0_to_n_minus_1": bool(np.array_equal(df.index.to_numpy(), pos)),
                               "rows_where_row_position_equals_soma_joinid": int(np.count_nonzero(pos == jid)),
                               "soma_joinid_min": int(jid.min()) if len(jid) else None,
                               "soma_joinid_max": int(jid.max()) if len(jid) else None,
                               "soma_joinid_ascending": bool(np.all(np.diff(jid) > 0)) if len(jid) > 1 else True})
        df = df.set_index("soma_joinid", drop=True)
        if column_names is not None:
            df = df[[c for c in column_names if c != "soma_joinid"]]
        return df

    def get_anndata(self, **kw):
        requested = np.asarray(kw.get("obs_coords"), dtype=np.int64)
        cols = list(kw.get("obs_column_names") or [])
        kw2 = dict(kw)
        kw2["obs_column_names"] = cols + ([] if "soma_joinid" in cols else ["soma_joinid"])
        t0 = time.time()
        adata = self._real.get_anndata(**kw2)
        got = adata.obs["soma_joinid"].to_numpy(dtype=np.int64)
        same = bool(np.array_equal(requested, got))
        if not same:
            raise RuntimeError("get_anndata did not return exactly the requested soma_joinids in order: "
                               f"requested {len(requested)}, got {len(got)}")
        if "soma_joinid" not in cols:
            del adata.obs["soma_joinid"]
        if self.counts is not None:
            import scipy.sparse as sp
            self.counts.add(adata.X.data if sp.issparse(adata.X) else adata.X)
        self.anndata_calls.append({"requested": int(len(requested)), "returned": int(adata.n_obs),
                                   "returned_ids_equal_requested_in_order": same,
                                   "soma_joinid_min": int(got.min()), "soma_joinid_max": int(got.max()),
                                   "X_name": kw.get("X_name", "raw (the library default; the script passes none)"),
                                   "seconds": round(time.time() - t0, 1)})
        self.fetched_joinids.append(got)
        return adata


# --------------------------------------------------------------------------- h5ad by content
def _h5_sparse_info(g):
    enc = g.attrs.get("encoding-type", None)
    if isinstance(enc, bytes):
        enc = enc.decode()
    return enc


def h5ad_matrix_check(h5path, group_path, what, block=40_000_000, row_sample=2000, seed=42):
    """Inspect one matrix of an h5ad by content: storage, shape, every stored value through the counts rule,
    and for a random sample of rows the sums that tell a normalized matrix from counts.
    Returns None if the group does not exist."""
    import h5py
    with h5py.File(h5path, "r") as f:
        if group_path not in f:
            return None
        g = f[group_path]
        cc = CountsCheck(what)
        out = {"matrix": what, "h5_path": group_path}
        if isinstance(g, h5py.Group):
            enc = _h5_sparse_info(g)
            shape = [int(x) for x in g.attrs["shape"]]
            data = g["data"]
            out.update({"storage": enc, "shape": shape, "dtype": str(data.dtype), "stored_values": int(data.shape[0])})
            n = data.shape[0]
            for s in range(0, n, block):
                cc.add(data[s:min(n, s + block)])
            # row sample (csr only): sums of x and of expm1(x)
            if enc == "csr_matrix" and shape[0] > 0:
                rng = np.random.default_rng(seed)
                rows = np.sort(rng.choice(shape[0], size=min(row_sample, shape[0]), replace=False))
                indptr = g["indptr"]
                sums, sums_expm1, nnz = [], [], []
                for r in rows:
                    a, b = int(indptr[r]), int(indptr[r + 1])
                    x = np.asarray(data[a:b], dtype=np.float64)
                    sums.append(float(x.sum()))
                    sums_expm1.append(float(np.expm1(np.minimum(x, 700.0)).sum()))
                    nnz.append(b - a)
                q = lambda a: [float(v) for v in np.percentile(a, [0, 1, 25, 50, 75, 99, 100])] if len(a) else None
                out["row_sample"] = {"rows_sampled": int(len(rows)), "seed": seed,
                                     "percentiles": "min, 1, 25, 50, 75, 99, max",
                                     "row_sum_of_x": q(sums), "row_sum_of_expm1_x": q(sums_expm1),
                                     "stored_values_per_row": q(nnz)}
        else:
            shape = [int(x) for x in g.shape]
            out.update({"storage": "dense array", "shape": shape, "dtype": str(g.dtype),
                        "stored_values": int(np.prod(shape))})
            step = max(1, block // max(1, shape[1]))
            for s in range(0, shape[0], step):
                cc.add(g[s:min(shape[0], s + step)])
        out["counts_check"] = cc.result()
        return out


def backed_rows(adata_backed, rows, use_raw=False, block=4000):
    """Selected rows of X (or raw.X) of a backed AnnData as an in-memory csr float32 matrix, in the order given.
    The rows are read in ascending order in blocks and then put back in the requested order."""
    import scipy.sparse as sp
    rows = np.asarray(rows, dtype=np.int64)
    order = np.argsort(rows, kind="stable")
    srt = rows[order]
    src = adata_backed.raw.X if use_raw else adata_backed.X
    parts = []
    for s in range(0, len(srt), block):
        m = src[srt[s:s + block]]
        parts.append(sp.csr_matrix(m) if not sp.issparse(m) else m.tocsr())
    M = sp.vstack(parts, format="csr") if parts else sp.csr_matrix((0, adata_backed.n_vars), dtype=np.float32)
    inv = np.empty_like(order)
    inv[order] = np.arange(len(order))
    return M[inv]


def dump_json(obj, path):
    def default(o):
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, np.bool_):
            return bool(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        if isinstance(o, Path):
            return str(o)
        raise TypeError(type(o))
    tmp = Path(str(path) + ".tmp")
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=1, default=default)
        f.write("\n")
    tmp.rename(path)
