"""Brief 6, RV15: Layer 2 on the basal ganglia, on the recovered counts, adjusted for library complexity and donors.

PLAN.md ("Definitions common to RV14 and RV15" and "RV15: basal ganglia, on the recovered counts", commit
93820d5) fixes the design, the gate and the reading rule. This script computes; it decides nothing beyond
naming the branch of the rule.

Data
  data/revision/bg_mirror_counts_log1p/   the RV5 mirror: log1p CP10K of the recovered counts, in the deposit's
                                          layout (its h5ad keeps the deposit's file name, which says log2)
  data/revision/rv5/aligned_counts_20250630.h5ad   the RV5 counts file; obs gives total_count and
                                          n_genes_detected per nucleus
  Covariates: detection rate = n_genes_detected / 16,630; log10(total_count). Donor group: donor_label.
  The three pairs and both weightings (W0 unscaled, W2 standardized), as the deposit.

How it is computed
  The deposit's scripts are the byte-identical copies in the mirror (checked against the basal-ganglia
  repository, which is only read). Two of them are imported, not edited:
    analysis/bg/layer2_covariance.py   build_basis(), bg_common (load_pb, centroids_for, species_of), the paths
                                       and CHUNK. Its main() is NOT called (it would write into the mirror).
                                       main() lines 57 to 163 are mirrored in stage_stream() below, statement
                                       for statement, with one addition inside the pass-2 loop.
    analysis/bg/layer2_analyze.py      analyze_scheme() (S, the 10,000-permutation label-shuffle null with
                                       numpy.random.default_rng(42), CPC1 drivers and their classes),
                                       cov_from, eig_desc, subspace_overlap, classify: called unchanged.
                                       Its lines 104 to 133 are also mirrored in layer2_per_type(), because
                                       analyze_scheme() returns the mean S only and PLAN.md asks for per-type S;
                                       every call asserts that the mirror returns analyze_scheme()'s values.
  Streamed, as RV6: the 21 GB matrix is read in the deposit's 50,000-row chunks, twice (pass 1: per-gene mean
  and sd per species; pass 2: projection and sums). Nothing larger than one chunk is held.

  The addition. Besides the deposit's own per-(species, type) sums n, sum z, sum zz' (kept unchanged, so that
  the gate compares like with like), pass 2 accumulates per (species, type, donor): n, sum z, sum zz',
  sum z c', sum c, sum cc', with c the two covariates (shifted by constants, which the intercept absorbs).
  From these the scatter matrix of each version follows in closed form, per type and species:
    unadjusted   sum zz' - (sum z)(sum z)'/n
    A            sum zz' - Y'Z (Z'Z)^-1 Z'Y,                 Z = [1, c]
    B            sum over kept donors g of  zz'_g - z_g z_g'/n_g
    C            B - Yb'Z (Z'Z)^-1 Z'Yb,                     Yb'Z = [0, sum zc' - sum over g of (z_g/n_g) c_g']
  ("B, then A": the donor-centred coordinates regressed, with intercept, on the covariates.) RV14 checked these
  closed forms against explicit residuals on every type of the primary pair (relative difference below 1e-12);
  here they are checked again on two types per pair whose coordinates are kept for the purpose.
  Each version's scatter matrix S and cell count n are handed to analyze_scheme() as sum z = 0, sum zz' = S,
  so that it forms S/(n - 1) and everything downstream exactly as it does for the unadjusted data. The joint
  PCA basis and the centroid-optimal rotation are the ones fitted on the full type set, in every version.

Gate (PLAN.md): the unadjusted statistics on the full type sets equal RV6's (rv6_bg_quoted_numbers.json).

Memory rule: a watchdog thread ends a run (exit status 3) if resident memory passes 20 GiB.
Nothing is written outside this folder and data/revision/rv15/.

Usage (repo root), one streaming run per pair, then the analysis:
  /usr/bin/time -l .venv/bin/python -I -B analysis/redteam/revision/rv15_layer2_bg_sensitivity.py stream Human Macaque
  /usr/bin/time -l .venv/bin/python -I -B analysis/redteam/revision/rv15_layer2_bg_sensitivity.py stream Human Marmoset
  /usr/bin/time -l .venv/bin/python -I -B analysis/redteam/revision/rv15_layer2_bg_sensitivity.py stream Macaque Marmoset
  /usr/bin/time -l .venv/bin/python -I -B analysis/redteam/revision/rv15_layer2_bg_sensitivity.py analyze
Output: analysis/redteam/revision/rv15_layer2_bg_sensitivity.json
"""
import os
import sys

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True

import contextlib  # noqa: E402
import hashlib  # noqa: E402
import importlib.util  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
import resource  # noqa: E402
import threading  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats as sstats  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT_JSON = HERE / "rv15_layer2_bg_sensitivity.json"
RV6_JSON = HERE / "rv6_bg_quoted_numbers.json"
ROOT = Path.cwd().resolve()
MIRROR = ROOT / "data/revision/bg_mirror_counts_log1p"
BGDIR = MIRROR / "analysis/bg"
COUNTS = ROOT / "data/revision/rv5/aligned_counts_20250630.h5ad"
DEPOSIT = Path.home() / "cellwarp_plans/cellwarp-basal-ganglia"          # read only
DATA = ROOT / "data/revision/rv15"
PAIRS = [("Human", "Macaque"), ("Human", "Marmoset"), ("Macaque", "Marmoset")]
SCHEMES = {"0": "W0_unscaled", "2": "W2_schemeB"}
N_GENES = 16630
MIN_GROUP_CELLS = 50          # PLAN.md, version B
MIN_GROUPS = 2                # PLAN.md, version B
ALPHA = 0.05
EXPECTED_KEPT = {"Human_Macaque": 47, "Human_Marmoset": 46, "Macaque_Marmoset": 47}      # LOOKUPS_brief3.md L3(b)
C_SHIFT = np.array([0.2, 4.0])            # constants subtracted from (detection rate, log10 total count) before summing
N_CHECK_TYPES = 2
MEM_LIMIT = 20 * 1024 ** 3


# --------------------------------------------------------------------------------------------- helpers
def peak_rss_bytes():
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(r) if sys.platform == "darwin" else int(r) * 1024


def start_memory_guard(t_start, tag):
    def watch():
        while True:
            peak = peak_rss_bytes()
            if peak > MEM_LIMIT:
                DATA.mkdir(parents=True, exist_ok=True)
                json.dump({"test": "RV15", "run": tag, "stopped": "resident memory passed 20 GiB", "peak_rss_bytes": peak,
                           "wall_time_sec": round(time.time() - t_start, 1)}, open(DATA / f"STOPPED_{tag}.json", "w"), indent=1)
                sys.stderr.write(f"RV15 {tag} STOPPED: resident memory {peak / 1024 ** 3:.2f} GiB passed 20 GiB\n")
                os._exit(3)
            time.sleep(0.2)
    threading.Thread(target=watch, daemon=True).start()


def log(msg):
    sys.stderr.write(f"[rv15 {time.strftime('%H:%M:%S')}] {msg}\n")
    sys.stderr.flush()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while b := f.read(1 << 24):
            h.update(b)
    return h.hexdigest()


def load_module(name, path, argv):
    """Import one of the deposit's scripts (the mirror's copy) without running its main()."""
    old = sys.argv
    sys.argv = argv
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        with contextlib.redirect_stdout(io.StringIO()):
            spec.loader.exec_module(mod)
    finally:
        sys.argv = old
    return mod


def scripts_identical():
    out = {}
    for name in ("layer2_covariance.py", "layer2_analyze.py", "bg_common.py"):
        a, b = sha256(BGDIR / name), sha256(DEPOSIT / "analysis/bg" / name)
        out[name] = {"sha256": a, "identical_to_the_deposit": bool(a == b)}
    assert all(v["identical_to_the_deposit"] for v in out.values()), out
    return out


def stats_path(ref, tgt):
    return DATA / f"stats_{ref}_{tgt}.npz"


# --------------------------------------------------------------------------------------- stage: stream
def stage_stream(ref, tgt):
    import anndata as ad
    import h5py
    import scipy.sparse as sp
    t_start = time.time()
    tag = f"{ref}_{tgt}"
    start_memory_guard(t_start, f"stream_{tag}")
    DATA.mkdir(parents=True, exist_ok=True)
    ident = scripts_identical()
    lc = load_module("layer2_covariance", BGDIR / "layer2_covariance.py", [str(BGDIR / "layer2_covariance.py"), ref, tgt])
    bg = lc.bg
    assert lc.PAIR == (ref, tgt) and lc.CHUNK == 50_000 and lc.H5 == MIRROR / "analysis/hmba_data/aligned_log2_20250630.h5ad"
    CHUNK = lc.CHUNK
    with h5py.File(lc.H5, "r") as f:                                # added: stored non-zeros per nucleus of the mirror
        nnz_rows = np.diff(f["X/indptr"][:])

    # ===== mirrored: layer2_covariance.py main(), lines 57 to 82 (centroids, labels, cells used) =====
    log(f"pair: {ref} (ref) x {tgt} (target)")
    pb = bg.load_pb(str(lc.PB))
    Hc, _ = bg.centroids_for(pb, ref, min_cells=100)
    Mc, _ = bg.centroids_for(pb, tgt, min_cells=100)
    types = sorted(set(Hc.index) & set(Mc.index))
    nT = len(types)
    t_idx = {t: i for i, t in enumerate(types)}
    A = ad.read_h5ad(lc.H5, backed="r")
    n = A.n_obs
    G = A.n_vars
    genes_id = np.array([str(x) for x in A.var_names])
    genes_sym = np.array([str(x) for x in A.var["gene_symbol"].astype(str)])
    cl = pd.read_parquet(lc.PARQUET)
    hlab = (A.obs["cell_barcode"].astype(str) + "-" + A.obs["barcoded_cell_sample_label"].astype(str)).values
    assert np.array_equal(hlab, cl["cell_label"].values), "label misalignment"
    sp_arr = cl["donor_label"].astype(str).map(bg.species_of).values
    grp_arr = cl["group"].astype(str).values
    sp_code = np.where(sp_arr == ref, 0, np.where(sp_arr == tgt, 1, -1)).astype(np.int64)
    tcode = np.array([t_idx.get(g, -1) for g in grp_arr], dtype=np.int64)
    use = (sp_code >= 0) & (tcode >= 0)
    log(f"types (shared, >=100 both): {nT}; cells used: {int(use.sum()):,}")

    # ===== added: donors and the two covariates of every nucleus =====
    donor = cl["donor_label"].astype(str).values
    donors = [sorted(set(donor[sp_code == spi])) for spi in (0, 1)]
    dcode = np.full(n, -1, dtype=np.int64)
    for spi in (0, 1):
        lut = {d: i for i, d in enumerate(donors[spi])}
        m = sp_code == spi
        dcode[m] = np.array([lut[d] for d in donor[m]], dtype=np.int64)
    C = ad.read_h5ad(COUNTS, backed="r")
    assert C.n_obs == n and C.n_vars == G == N_GENES
    assert np.array_equal(C.obs["cell_barcode"].astype(str).values, A.obs["cell_barcode"].astype(str).values), "counts file rows differ from the mirror's"
    assert np.array_equal(C.obs["barcoded_cell_sample_label"].astype(str).values, A.obs["barcoded_cell_sample_label"].astype(str).values)
    total = C.obs["total_count"].to_numpy(dtype=np.float64)
    ngen = C.obs["n_genes_detected"].to_numpy(dtype=np.int64)
    C.file.close()
    assert np.array_equal(nnz_rows, ngen), "n_genes_detected differs from the stored non-zeros of the mirror"
    assert (total > 0).all() and (ngen > 0).all()
    det = ngen / float(N_GENES)
    logtot = np.log10(total)
    cov_raw = np.column_stack([det, logtot])
    cov = cov_raw - C_SHIFT
    cov_summary = {}
    for spn in ("Human", "Macaque", "Marmoset"):
        m = sp_arr == spn
        cov_summary[spn] = {"nuclei": int(m.sum()),
                            "detection_rate": {"min": float(det[m].min()), "median": float(np.median(det[m])), "max": float(det[m].max())},
                            "total_count": {"min": float(total[m].min()), "median": float(np.median(total[m])), "max": float(total[m].max())},
                            "log10_total_count": {"min": float(logtot[m].min()), "median": float(np.median(logtot[m])), "max": float(logtot[m].max())},
                            "spearman_detection_vs_log10_total": float(sstats.spearmanr(det[m], logtot[m]).correlation)}
    # cells per (species, type, donor) are known from the labels alone: the types B and C will keep, and two
    # of them (the smallest) whose coordinates are kept to check the closed forms
    n_lab = [np.zeros((len(donors[spi]), nT), dtype=np.int64) for spi in (0, 1)]
    for spi in (0, 1):
        m = use & (sp_code == spi)
        np.add.at(n_lab[spi], (dcode[m], tcode[m]), 1)
    kept_lab = [t for t in range(nT) if all((n_lab[spi][:, t] >= MIN_GROUP_CELLS).sum() >= MIN_GROUPS for spi in (0, 1))]
    check_types = sorted(kept_lab, key=lambda t: n_lab[0][:, t].sum() + n_lab[1][:, t].sum())[:N_CHECK_TYPES]
    log(f"donors: {len(donors[0])} + {len(donors[1])}; types with >= {MIN_GROUPS} donors of >= {MIN_GROUP_CELLS} in both: {len(kept_lab)}; "
        f"check types: {[types[t] for t in check_types]}")

    # ===== mirrored: lines 84 to 108, pass 1 (per-species mu, sd over all that species' cells) =====
    sumx = np.zeros((2, G)); sumx2 = np.zeros((2, G)); nsp = np.zeros(2, dtype=np.int64)
    t0 = time.time()
    for s in range(0, n, CHUNK):
        e = min(s + CHUNK, n)
        Xc = A.X[s:e]
        if not sp.issparse(Xc):
            Xc = sp.csr_matrix(Xc)
        sc = sp_code[s:e]
        for spi in (0, 1):
            m = sc == spi
            if not m.any():
                continue
            Xs = Xc[m]
            sumx[spi] += np.asarray(Xs.sum(0)).ravel()
            sumx2[spi] += np.asarray(Xs.multiply(Xs).sum(0)).ravel()
            nsp[spi] += int(m.sum())
        if (s // CHUNK) % 8 == 0:
            log(f"  pass1 {e:,}/{n:,} {time.time() - t0:.0f}s")
    mu = sumx / nsp[:, None]
    var = (sumx2 - sumx**2 / nsp[:, None]) / (nsp[:, None] - 1)
    sd = np.sqrt(np.maximum(var, 0.0))
    sd[sd == 0] = 1.0
    mu_H, sd_H, mu_M, sd_M = mu[0], sd[0], mu[1], sd[1]
    t_pass1 = time.time() - t0
    log(f"pass1 done {t_pass1:.0f}s; cells/species={nsp.tolist()}")

    # ===== mirrored: lines 110 to 126, the two bases and the projection operators =====
    with contextlib.redirect_stdout(io.StringIO()):
        W0, mean0, R0, cts0 = lc.build_basis(Hc.loc[types], Mc.loc[types])
        assert cts0 == types
        k0 = W0.shape[0]
        Hz = pd.DataFrame((Hc.loc[types].values - mu_H) / sd_H, index=types)
        Mz = pd.DataFrame((Mc.loc[types].values - mu_M) / sd_M, index=types)
        W2, mean2, R2, _ = lc.build_basis(Hz, Mz)
    k2 = W2.shape[0]
    log(f"bases: W0 k={k0}, W2 k={k2}")
    W0T = W0.T
    c0 = mean0 @ W0.T
    Ws2_H = (W2 / sd_H[None, :]).T
    Ws2_M = (W2 / sd_M[None, :]).T
    c2_H = (mu_H / sd_H + mean2) @ W2.T
    c2_M = (mu_M / sd_M + mean2) @ W2.T

    # ===== mirrored: lines 128 to 163, pass 2 (per-(species,type) sums, both schemes), with the addition =====
    nH = np.zeros(nT, dtype=np.int64); nM = np.zeros(nT, dtype=np.int64)
    szH0 = np.zeros((nT, k0)); szM0 = np.zeros((nT, k0))
    szzH0 = np.zeros((nT, k0, k0)); szzM0 = np.zeros((nT, k0, k0))
    szH2 = np.zeros((nT, k2)); szM2 = np.zeros((nT, k2))
    szzH2 = np.zeros((nT, k2, k2)); szzM2 = np.zeros((nT, k2, k2))
    # added: per (species, donor, type)
    D = []
    for spi in (0, 1):
        nd = len(donors[spi])
        D.append({"n": np.zeros((nd, nT), dtype=np.int64), "sc": np.zeros((nd, nT, 2)), "scc": np.zeros((nd, nT, 2, 2)),
                  "sz0": np.zeros((nd, nT, k0)), "szz0": np.zeros((nd, nT, k0, k0)), "szc0": np.zeros((nd, nT, k0, 2)),
                  "sz2": np.zeros((nd, nT, k2)), "szz2": np.zeros((nd, nT, k2, k2)), "szc2": np.zeros((nd, nT, k2, 2))})
    keep = {t: {"z0": [], "z2": [], "cov_raw": [], "donor": [], "species": []} for t in check_types}
    t0 = time.time()
    for s in range(0, n, CHUNK):
        e = min(s + CHUNK, n)
        um = use[s:e]
        if not um.any():
            continue
        Xc = A.X[s:e]
        if not sp.issparse(Xc):
            Xc = sp.csr_matrix(Xc)
        Xc = Xc[um]
        sc = sp_code[s:e][um]
        tc = tcode[s:e][um]
        dc = dcode[s:e][um]                                         # added
        cv = cov[s:e][um]                                           # added
        cvr = cov_raw[s:e][um]                                      # added
        z0 = np.asarray(Xc @ W0T) - c0
        z2 = np.empty((Xc.shape[0], k2))
        hmask = sc == 0
        if hmask.any():
            z2[hmask] = np.asarray(Xc[hmask] @ Ws2_H) - c2_H
        if (~hmask).any():
            z2[~hmask] = np.asarray(Xc[~hmask] @ Ws2_M) - c2_M
        for spi, (szA, szzA, szB, szzB, nA) in ((0, (szH0, szzH0, szH2, szzH2, nH)),
                                                (1, (szM0, szzM0, szM2, szzM2, nM))):
            for t in np.unique(tc[sc == spi]):
                rows = (sc == spi) & (tc == t)
                za = z0[rows]; zb = z2[rows]
                szA[t] += za.sum(0); szzA[t] += za.T @ za
                szB[t] += zb.sum(0); szzB[t] += zb.T @ zb
                nA[t] += rows.sum()
                # ----- added: the same sums per donor, and the cross-products with the covariates -----
                dr = dc[rows]; cr = cv[rows]
                acc = D[spi]
                for g in np.unique(dr):
                    mg = dr == g
                    a, b, c = za[mg], zb[mg], cr[mg]
                    acc["n"][g, t] += int(mg.sum())
                    acc["sc"][g, t] += c.sum(0); acc["scc"][g, t] += c.T @ c
                    acc["sz0"][g, t] += a.sum(0); acc["szz0"][g, t] += a.T @ a; acc["szc0"][g, t] += a.T @ c
                    acc["sz2"][g, t] += b.sum(0); acc["szz2"][g, t] += b.T @ b; acc["szc2"][g, t] += b.T @ c
                if t in keep:
                    keep[t]["z0"].append(za); keep[t]["z2"].append(zb); keep[t]["cov_raw"].append(cvr[rows])
                    keep[t]["donor"].append(dr); keep[t]["species"].append(np.full(int(rows.sum()), spi))
        if (s // CHUNK) % 8 == 0:
            log(f"  pass2 {e:,}/{n:,} {time.time() - t0:.0f}s")
    t_pass2 = time.time() - t0
    log(f"pass2 done {t_pass2:.0f}s")
    assert all(np.array_equal(D[spi]["n"], n_lab[spi]) for spi in (0, 1))
    assert np.array_equal(D[0]["n"].sum(0), nH) and np.array_equal(D[1]["n"].sum(0), nM)

    out = dict(ref=np.array(ref), tgt=np.array(tgt), types=np.array(types), genes_id=genes_id, genes_sym=genes_sym,
               W0=W0, mean0=mean0, R0=R0, k0=np.int64(k0), W2=W2, mean2=mean2, R2=R2, k2=np.int64(k2),
               mu_H=mu_H, sd_H=sd_H, mu_M=mu_M, sd_M=sd_M, nH=nH, nM=nM,
               szH0=szH0, szM0=szM0, szzH0=szzH0, szzM0=szzM0, szH2=szH2, szM2=szM2, szzH2=szzH2, szzM2=szzM2,
               donors_ref=np.array(donors[0]), donors_tgt=np.array(donors[1]), c_shift=C_SHIFT,
               check_types=np.array(check_types, dtype=np.int64))
    for spi, lab in ((0, "ref"), (1, "tgt")):
        for key, arr in D[spi].items():
            out[f"d_{lab}_{key}"] = arr
    for t in check_types:
        for key in ("z0", "z2", "cov_raw"):
            out[f"check_{t}_{key}"] = np.vstack(keep[t][key])
        for key in ("donor", "species"):
            out[f"check_{t}_{key}"] = np.concatenate(keep[t][key])
    np.savez(stats_path(ref, tgt), **out)
    wall = round(time.time() - t_start, 1)
    rec = {"pair": [ref, tgt], "n_types": nT, "cells_used": int(use.sum()), "cells_per_species": {ref: int(nH.sum()), tgt: int(nM.sum())},
           "donors": {ref: donors[0], tgt: donors[1]}, "k0": int(k0), "k2": int(k2), "scripts": ident,
           "covariates_by_species_all_nuclei": cov_summary, "check_types": [types[t] for t in check_types],
           "seconds": {"pass1": round(t_pass1, 1), "pass2": round(t_pass2, 1), "wall": wall},
           "peak_rss_bytes": peak_rss_bytes(), "peak_rss_gib": round(peak_rss_bytes() / 1024 ** 3, 3),
           "output": str(stats_path(ref, tgt).relative_to(ROOT))}
    json.dump(rec, open(DATA / f"stream_{tag}.json", "w"), indent=1)
    print(json.dumps({k: rec[k] for k in ("pair", "n_types", "cells_used", "k0", "k2", "seconds", "peak_rss_gib", "check_types")}))


# -------------------------------------------------------------------------------------- stage: analyze
def sym(M):
    return (M + M.T) / 2.0


def version_scatters(n_g, sz_g, szz_g, szc_g, sc_g, scc_g):
    """Closed-form scatter matrices from the per-donor sums of the donors passed in (leading axis = donor)."""
    N = float(n_g.sum())
    SZ, SZZ, SZC, SC, SCC = sz_g.sum(0), szz_g.sum(0), szc_g.sum(0), sc_g.sum(0), scc_g.sum(0)
    k = SZ.shape[0]
    U = SZZ - np.outer(SZ, SZ) / N                                   # unadjusted, about the type mean
    ZtZ = np.empty((3, 3))
    ZtZ[0, 0] = N; ZtZ[0, 1:] = SC; ZtZ[1:, 0] = SC; ZtZ[1:, 1:] = SCC
    YtZ = np.column_stack([SZ, SZC])                                 # (k, 3)
    A = SZZ - YtZ @ np.linalg.solve(ZtZ, YtZ.T)                      # residuals on [1, c]
    ybar = sz_g / n_g[:, None]
    B = SZZ - np.einsum("gi,gj->ij", sz_g, ybar)                     # donor-centred
    YbZ = np.column_stack([np.zeros(k), SZC - np.einsum("gi,gj->ij", ybar, sc_g)])
    Cm = B - YbZ @ np.linalg.solve(ZtZ, YbZ.T)                       # B, then A
    return N, sym(U), sym(A), sym(B), sym(Cm), float(np.linalg.cond(ZtZ))


def explicit_scatters(z, cov_raw, donor):
    """The same four matrices from the coordinates themselves (check types only)."""
    def resid(Y, Z):
        beta = np.linalg.lstsq(Z, Y, rcond=None)[0]
        return Y - Z @ beta
    Yc = z - z.mean(0)
    Z = np.column_stack([np.ones(len(z)), cov_raw])
    E = resid(z, Z)
    sizes = pd.Series(donor).value_counts()
    kept = sizes.index[sizes >= MIN_GROUP_CELLS]
    m = np.isin(donor, kept)
    zk, Zk, dk = z[m], Z[m], donor[m]
    Yb = zk - pd.DataFrame(zk).groupby(dk).transform("mean").to_numpy()
    Ec = resid(Yb, Zk)
    Uk = zk - zk.mean(0)
    return {"U_all": Yc.T @ Yc, "A": E.T @ E, "B": Yb.T @ Yb, "C": Ec.T @ Ec, "U_kept": Uk.T @ Uk, "n_all": len(z), "n_kept": int(m.sum())}


def layer2_per_type(la, covH, covM, R):
    """Mirror of layer2_analyze.analyze_scheme lines 104 to 133, keeping the per-type diagonal and the null sd."""
    nT = len(covH)
    VH, VM, VMrot = [], [], []
    for i in range(nT):
        _, vH = la.eig_desc(covH[i])
        _, vM = la.eig_desc(covM[i])
        VH.append(vH); VM.append(vM); VMrot.append(R @ vM)
    out = {}
    rng = np.random.default_rng(la.SEED)
    for kk in la.KS:
        Spre = np.array([[la.subspace_overlap(VH[i], VM[j], kk) / kk for j in range(nT)] for i in range(nT)])
        Spost = np.array([[la.subspace_overlap(VH[i], VMrot[j], kk) / kk for j in range(nT)] for i in range(nT)])
        obs_pre = float(np.mean(np.diag(Spre)))
        obs_post = float(np.mean(np.diag(Spost)))
        rows = np.arange(nT)
        null_pre = np.empty(la.N_PERM); null_post = np.empty(la.N_PERM)
        for p in range(la.N_PERM):
            perm = rng.permutation(nT)
            null_pre[p] = Spre[rows, perm].mean()
            null_post[p] = Spost[rows, perm].mean()
        out[f"k{kk}"] = dict(
            S_pre=obs_pre, S_post=obs_post,
            null_mean_pre=float(null_pre.mean()), null_mean_post=float(null_post.mean()),
            p_pre=float((np.sum(null_pre >= obs_pre) + 1) / (la.N_PERM + 1)),
            p_post=float((np.sum(null_post >= obs_post) + 1) / (la.N_PERM + 1)),
            compression_ratio_post_over_pre=float(obs_post / obs_pre),
            null_sd_pre=float(null_pre.std()), null_sd_post=float(null_post.std()),
            n_null_geq_pre=int(np.sum(null_pre >= obs_pre)), n_null_geq_post=int(np.sum(null_post >= obs_post)),
            per_type_pre=np.diag(Spre).copy(), per_type_post=np.diag(Spost).copy())
    return out


def run(la, base, tag, idx, nH, nM, SH, SM, as_sums=None):
    """Every Layer 2 statistic for one set of per-type scatter matrices, through the deposit's analyze_scheme().
    idx: indices of the types used. as_sums: (szH, szzH, szM, szzM) to pass the deposit's own sums unchanged (gate)."""
    types = [str(t) for t in base["types"][idx]]
    k = int(base[f"k{tag}"])
    if as_sums is None:
        zH = np.zeros((len(idx), k)); zM = np.zeros((len(idx), k))
        szzH, szzM = np.stack(SH), np.stack(SM)
    else:
        zH, szzH, zM, szzM = as_sums
    d = {"types": np.array(types), "nH": np.asarray(nH), "nM": np.asarray(nM), f"W{tag}": base[f"W{tag}"], f"R{tag}": base[f"R{tag}"],
         f"k{tag}": base[f"k{tag}"], f"szH{tag}": zH, f"szM{tag}": zM, f"szzH{tag}": szzH, f"szzM{tag}": szzM, "genes_sym": base["genes_sym"]}
    with contextlib.redirect_stdout(io.StringIO()):
        summ, cpc, _, _ = la.analyze_scheme(d, tag)
    covH = [la.cov_from(zH[i], szzH[i], d["nH"][i]) for i in range(len(idx))]
    covM = [la.cov_from(zM[i], szzM[i], d["nM"][i]) for i in range(len(idx))]
    mine = layer2_per_type(la, covH, covM, base[f"R{tag}"])
    for kk in la.KS:                                    # the mirror returns exactly what the deposit's function returns
        for key, val in summ["layer2"][f"k{kk}"].items():
            assert mine[f"k{kk}"][key] == val, (tag, kk, key, mine[f"k{kk}"][key], val)
    layer2 = {}
    for kk in la.KS:
        m = mine[f"k{kk}"]
        layer2[f"k{kk}"] = {key: m[key] for key in m if not key.startswith("per_type")}
        layer2[f"k{kk}"]["post_exceeds_null_at_0.05"] = bool(m["p_post"] < ALPHA and m["S_post"] > m["null_mean_post"])
        layer2[f"k{kk}"]["pre_exceeds_null_at_0.05"] = bool(m["p_pre"] < ALPHA and m["S_pre"] > m["null_mean_pre"])
        layer2[f"k{kk}"]["post_below_pre"] = bool(m["S_post"] < m["S_pre"])
    per_type = {t: {f"k{kk}": {"S_pre": float(mine[f"k{kk}"]["per_type_pre"][i]), "S_post": float(mine[f"k{kk}"]["per_type_post"][i])} for kk in la.KS}
                for i, t in enumerate(types)}
    counts = {c: int(v) for c, v in summ["rank1_class_counts"].items()}
    return {"scheme": summ["scheme"], "k_retained": summ["k"], "n_types": len(types),
            "cells": {"ref": int(np.sum(nH)), "tgt": int(np.sum(nM))}, "layer2": layer2,
            "rank1_class_counts": counts, "n_ribosomal_rank1": counts.get("ribosomal", 0),
            "n_marker_rank1": counts.get("canonical identity marker", 0),
            "cpc1_drivers": cpc.to_dict(orient="records"), "per_type_S": per_type}


def spearman_per_type(la, u, a):
    out = {}
    types = list(a["per_type_S"])
    for kk in la.KS:
        for stage in ("pre", "post"):
            x = [u["per_type_S"][t][f"k{kk}"][f"S_{stage}"] for t in types]
            y = [a["per_type_S"][t][f"k{kk}"][f"S_{stage}"] for t in types]
            r = sstats.spearmanr(x, y)
            out[f"k{kk}_{stage}"] = {"rho": float(r.correlation), "p": float(r.pvalue), "n": len(types)}
    return out


def stage_analyze():
    t_start = time.time()
    start_memory_guard(t_start, "analyze")
    ident = scripts_identical()
    la = load_module("layer2_analyze", BGDIR / "layer2_analyze.py", [str(BGDIR / "layer2_analyze.py")])
    assert la.KS == (1, 3, 5) and la.N_PERM == 10_000 and la.SEED == 42
    floor = 1.0 / (la.N_PERM + 1)
    rv6 = json.load(open(RV6_JSON))
    rv6_l2 = rv6["sides"]["recovered_counts"]["layer2"]
    rv6_pt = rv6["per_type_recovered"]

    pairs_out, gate_rows, streams = {}, {}, {}
    for ref, tgt in PAIRS:
        pt = f"{ref}_{tgt}"
        base = np.load(stats_path(ref, tgt), allow_pickle=True)
        streams[pt] = json.load(open(DATA / f"stream_{pt}.json"))
        types = [str(t) for t in base["types"]]
        nT = len(types)
        all_idx = np.arange(nT)
        nH, nM = base["nH"], base["nM"]
        Dn = {"ref": base["d_ref_n"], "tgt": base["d_tgt_n"]}
        donors = {"ref": [str(x) for x in base["donors_ref"]], "tgt": [str(x) for x in base["donors_tgt"]]}

        # ---- the stream against RV6's own stream: the saved sums and bases, array by array -------------
        rv6_npz = MIRROR / ("analysis/hmba_data/layer2_stats.npz" if (ref, tgt) == ("Human", "Macaque") else f"analysis/hmba_data/layer2_stats_{ref}_{tgt}.npz")
        prev = np.load(rv6_npz, allow_pickle=True)
        arr_keys = ["W0", "mean0", "R0", "W2", "mean2", "R2", "mu_H", "sd_H", "mu_M", "sd_M", "nH", "nM",
                    "szH0", "szM0", "szzH0", "szzM0", "szH2", "szM2", "szzH2", "szzM2"]
        npz_diff = {k: float(np.abs(base[k].astype(np.float64) - prev[k].astype(np.float64)).max()) for k in arr_keys}
        npz_same = bool([str(t) for t in prev["types"]] == types and int(prev["k0"]) == int(base["k0"]) and int(prev["k2"]) == int(base["k2"]))

        # ---- gate: the unadjusted statistics on the full type set, from the deposit's own sums ----------
        gate_pair, u_all = {}, {}
        for tag, scheme in SCHEMES.items():
            u = run(la, base, tag, all_idx, nH, nM, None, None,
                    as_sums=(base[f"szH{tag}"], base[f"szzH{tag}"], base[f"szM{tag}"], base[f"szzM{tag}"]))
            u_all[scheme] = u
            want = rv6_l2[pt][scheme]
            diffs, p_same = {}, {}
            for kk in la.KS:
                for key in ("S_pre", "S_post", "null_mean_pre", "null_mean_post"):
                    diffs[f"k{kk}_{key}"] = abs(u["layer2"][f"k{kk}"][key] - want["layer2"][f"k{kk}"][key])
                for key in ("p_pre", "p_post"):
                    p_same[f"k{kk}_{key}"] = bool(u["layer2"][f"k{kk}"][key] == want["layer2"][f"k{kk}"][key])
            drv = {r["cell_type"]: r for r in rv6_pt[pt]["cpc1_drivers"][scheme]}
            mine_drv = {r["cell_type"]: r for r in u["cpc1_drivers"]}
            same_r1 = sum(mine_drv[t]["rank1_driver"] == drv[t]["rank1_driver"] for t in types)
            same_top20 = sum(mine_drv[t]["top20"] == drv[t]["top20"] for t in types)
            same_n = sum(mine_drv[t]["nH"] == drv[t]["nH"] and mine_drv[t]["nM"] == drv[t]["nM"] for t in types)
            var_diff = max(max(abs(mine_drv[t]["cpc1_var_frac_H"] - drv[t]["cpc1_var_frac_H"]), abs(mine_drv[t]["cpc1_var_frac_M"] - drv[t]["cpc1_var_frac_M"])) for t in types)
            # RV6's JSON holds the driver table as pandas read it back from the CSV the deposit's script wrote, with the default
            # float parser, which is not exact to the last bit. The same table read exactly:
            tab = pd.read_csv(BGDIR / "results" / f"layer2_cpc1_drivers_{pt}_{scheme}.csv", float_precision="round_trip").set_index("cell_type")
            var_diff_exact = max(max(abs(mine_drv[t]["cpc1_var_frac_H"] - float(tab.loc[t, "cpc1_var_frac_H"])),
                                     abs(mine_drv[t]["cpc1_var_frac_M"] - float(tab.loc[t, "cpc1_var_frac_M"]))) for t in types)
            tab_same = sum(mine_drv[t]["rank1_driver"] == tab.loc[t, "rank1_driver"] and mine_drv[t]["top20"] == tab.loc[t, "top20"] for t in types)
            g = {"max_abs_diff_S_and_null_means": max(diffs.values()), "values_compared": len(diffs), "all_p_identical": bool(all(p_same.values())),
                 "k_retained": u["k_retained"], "k_retained_rv6": want["k_retained"], "n_types": u["n_types"], "n_types_rv6": rv6_l2[pt]["n_types"],
                 "rank1_class_counts": u["rank1_class_counts"], "rank1_class_counts_rv6": want["rank1_class_counts"],
                 "types_with_same_rank1_driver": int(same_r1), "types_with_same_top20_in_order": int(same_top20), "types_with_same_n": int(same_n),
                 "not_in_the_gate_cpc1_variance_fractions": {
                     "why": "not among the statistics PLAN.md lists; RV6's JSON holds them as read back from the deposit's CSV by pandas' default float parser",
                     "max_abs_diff_vs_rv6_json": float(var_diff),
                     "max_abs_diff_vs_rv6_driver_table_read_with_round_trip_precision": float(var_diff_exact),
                     "types_with_same_rank1_driver_and_top20_in_that_table": int(tab_same)}}
            # the gate: PLAN.md's statistics that RV6 stored (mean S, its null and p; the rank-1 driver of each type), exactly equal,
            # with the retained dimension, the nuclei per type, the 20 leading genes and the driver classes
            g["passed"] = bool(g["max_abs_diff_S_and_null_means"] == 0 and g["all_p_identical"] and u["k_retained"] == want["k_retained"]
                               and u["n_types"] == rv6_l2[pt]["n_types"] and u["rank1_class_counts"] == want["rank1_class_counts"]
                               and same_r1 == nT and same_top20 == nT and same_n == nT)
            gate_pair[scheme] = g
        gate_rows[pt] = {"by_weighting": gate_pair, "passed": bool(all(g["passed"] for g in gate_pair.values())),
                         "stream_arrays_against_rv6_npz": {"file": str(rv6_npz.relative_to(ROOT)), "types_and_dimensions_equal": npz_same,
                                                           "max_abs_diff_by_array": npz_diff, "max_abs_diff": max(npz_diff.values())}}

        # ---- which types and cells B and C keep ----------------------------------------------------------
        ge50 = {s: Dn[s] >= MIN_GROUP_CELLS for s in ("ref", "tgt")}
        n_groups = {s: ge50[s].sum(0) for s in ("ref", "tgt")}
        kept_idx = np.array([t for t in range(nT) if n_groups["ref"][t] >= MIN_GROUPS and n_groups["tgt"][t] >= MIN_GROUPS], dtype=np.int64)
        dropped = [{"type": types[t], "donors_ge50": {ref: int(n_groups["ref"][t]), tgt: int(n_groups["tgt"][t])},
                    "nuclei": {ref: int(nH[t]), tgt: int(nM[t])}} for t in range(nT) if t not in set(kept_idx.tolist())]
        cells_kept = {s: np.array([int(Dn[s][ge50[s][:, t], t].sum()) for t in kept_idx]) for s in ("ref", "tgt")}
        kept = {"types_kept": int(len(kept_idx)), "types_expected_L3b": EXPECTED_KEPT[pt], "types_all": nT, "types_dropped": dropped,
                "nuclei_kept": {ref: int(cells_kept["ref"].sum()), tgt: int(cells_kept["tgt"].sum())},
                "nuclei_all_types": {ref: int(nH.sum()), tgt: int(nM.sum())},
                "nuclei_of_kept_types_before_dropping_small_donors": {ref: int(nH[kept_idx].sum()), tgt: int(nM[kept_idx].sum())},
                "donors_ge50_per_kept_type": {sp: {"min": int(n_groups[s][kept_idx].min()), "median": float(np.median(n_groups[s][kept_idx])), "max": int(n_groups[s][kept_idx].max())}
                                              for s, sp in (("ref", ref), ("tgt", tgt))},
                "nuclei_kept_per_type": {sp: {"min": int(cells_kept[s].min()), "median": float(np.median(cells_kept[s])), "max": int(cells_kept[s].max())}
                                         for s, sp in (("ref", ref), ("tgt", tgt))},
                "donors": {ref: donors["ref"], tgt: donors["tgt"]}}

        # ---- closed-form scatter matrices of every version -------------------------------------------------
        versions = {}
        diag = {"per_donor_sums_vs_the_deposit_style_sums_max_rel_diff": 0.0, "max_condition_of_ZtZ": 0.0}
        removed = {scheme: {v: {s: [] for s in ("ref", "tgt")} for v in ("A", "B", "C")} for scheme in SCHEMES.values()}
        for tag, scheme in SCHEMES.items():
            S = {v: {"ref": [], "tgt": []} for v in ("U_all", "A", "B", "C", "U_same_as_B")}
            N = {v: {"ref": [], "tgt": []} for v in ("all", "kept")}
            for s, lab in (("ref", "H"), ("tgt", "M")):
                dn = Dn[s]
                dsz, dszz, dszc = base[f"d_{s}_sz{tag}"], base[f"d_{s}_szz{tag}"], base[f"d_{s}_szc{tag}"]
                dsc, dscc = base[f"d_{s}_sc"], base[f"d_{s}_scc"]
                for t in range(nT):
                    present = dn[:, t] > 0
                    n_all, U, A_, _, _, cond = version_scatters(dn[present, t], dsz[present, t], dszz[present, t], dszc[present, t], dsc[present, t], dscc[present, t])
                    diag["max_condition_of_ZtZ"] = max(diag["max_condition_of_ZtZ"], cond)
                    dep = base[f"szz{lab}{tag}"][t] - np.outer(base[f"sz{lab}{tag}"][t], base[f"sz{lab}{tag}"][t]) / float(base[f"n{lab}"][t])
                    diag["per_donor_sums_vs_the_deposit_style_sums_max_rel_diff"] = max(
                        diag["per_donor_sums_vs_the_deposit_style_sums_max_rel_diff"], float(np.linalg.norm(U - dep) / np.linalg.norm(dep)))
                    S["U_all"][s].append(U); S["A"][s].append(A_); N["all"][s].append(n_all)
                    removed[scheme]["A"][s].append(1.0 - np.trace(A_) / np.trace(U))
                    if t in set(kept_idx.tolist()):
                        g = ge50[s][:, t]
                        n_k, Uk, _, B_, C_, cond = version_scatters(dn[g, t], dsz[g, t], dszz[g, t], dszc[g, t], dsc[g, t], dscc[g, t])
                        diag["max_condition_of_ZtZ"] = max(diag["max_condition_of_ZtZ"], cond)
                        S["U_same_as_B"][s].append(Uk); S["B"][s].append(B_); S["C"][s].append(C_); N["kept"][s].append(n_k)
                        removed[scheme]["B"][s].append(1.0 - np.trace(B_) / np.trace(Uk)); removed[scheme]["C"][s].append(1.0 - np.trace(C_) / np.trace(Uk))
            res = {
                "A": run(la, base, tag, all_idx, N["all"]["ref"], N["all"]["tgt"], S["A"]["ref"], S["A"]["tgt"]),
                "B": run(la, base, tag, kept_idx, N["kept"]["ref"], N["kept"]["tgt"], S["B"]["ref"], S["B"]["tgt"]),
                "C": run(la, base, tag, kept_idx, N["kept"]["ref"], N["kept"]["tgt"], S["C"]["ref"], S["C"]["tgt"]),
                "U_same_as_B": run(la, base, tag, kept_idx, N["kept"]["ref"], N["kept"]["tgt"], S["U_same_as_B"]["ref"], S["U_same_as_B"]["tgt"]),
                # the unadjusted run again, from the per-donor sums instead of the deposit's (a check on the addition)
                "U_all_from_per_donor_sums": run(la, base, tag, all_idx, N["all"]["ref"], N["all"]["tgt"], S["U_all"]["ref"], S["U_all"]["tgt"]),
            }
            ua = u_all[scheme]
            chk = res.pop("U_all_from_per_donor_sums")
            diag[f"unadjusted_from_per_donor_sums_max_abs_diff_S_{scheme}"] = float(max(
                abs(chk["layer2"][f"k{kk}"][key] - ua["layer2"][f"k{kk}"][key]) for kk in la.KS for key in ("S_pre", "S_post")))
            diag[f"unadjusted_from_per_donor_sums_same_rank1_drivers_{scheme}"] = int(sum(
                a["rank1_driver"] == b["rank1_driver"] for a, b in zip(chk["cpc1_drivers"], ua["cpc1_drivers"])))
            versions[scheme] = {
                "unadjusted_full_type_set": ua,
                "A": {"adjusted": res["A"], "unadjusted_on_the_same_types_and_cells": "the unadjusted run on the full type set (all nuclei)",
                      "spearman_unadjusted_vs_adjusted_per_type_S_no_rule": spearman_per_type(la, ua, res["A"])},
                "B": {"adjusted": res["B"], "unadjusted_on_the_same_types_and_cells": res["U_same_as_B"],
                      "spearman_unadjusted_vs_adjusted_per_type_S_no_rule": spearman_per_type(la, res["U_same_as_B"], res["B"])},
                "C": {"adjusted": res["C"], "unadjusted_on_the_same_types_and_cells": res["U_same_as_B"],
                      "spearman_unadjusted_vs_adjusted_per_type_S_no_rule": spearman_per_type(la, res["U_same_as_B"], res["C"])},
            }
            log(f"{pt} {scheme}: " + "; ".join(
                f"{v} k5 {r['layer2']['k5']['S_pre']:.4f}->{r['layer2']['k5']['S_post']:.4f} (null {r['layer2']['k5']['null_mean_post']:.4f}, p {r['layer2']['k5']['p_post']:.2g})"
                for v, r in (("U", ua), ("A", res["A"]), ("B", res["B"]), ("C", res["C"]), ("U_B", res["U_same_as_B"]))))
        removed_summary = {scheme: {v: {sp: {"min": float(np.min(removed[scheme][v][s])), "median": float(np.median(removed[scheme][v][s])),
                                             "max": float(np.max(removed[scheme][v][s]))} for s, sp in (("ref", ref), ("tgt", tgt))}
                                    for v in ("A", "B", "C")} for scheme in SCHEMES.values()}

        # ---- check of the closed forms on the coordinates kept for two types ---------------------------------
        checks = []
        for t in [int(x) for x in base["check_types"]]:
            spc, dnr, cvr = base[f"check_{t}_species"], base[f"check_{t}_donor"], base[f"check_{t}_cov_raw"]
            for tag in SCHEMES:
                z = base[f"check_{t}_z{tag}"]
                for si, s in ((0, "ref"), (1, "tgt")):
                    m = spc == si
                    ex = explicit_scatters(z[m], cvr[m], dnr[m])
                    dn = Dn[s]
                    present = dn[:, t] > 0
                    g = ge50[s][:, t]
                    args = lambda sel: (dn[sel, t], base[f"d_{s}_sz{tag}"][sel, t], base[f"d_{s}_szz{tag}"][sel, t], base[f"d_{s}_szc{tag}"][sel, t], base[f"d_{s}_sc"][sel, t], base[f"d_{s}_scc"][sel, t])  # noqa: E731
                    n_all, U, A_, _, _, _ = version_scatters(*args(present))
                    n_k, Uk, _, B_, C_, _ = version_scatters(*args(g))
                    rel = lambda a, b: float(np.linalg.norm(a - b) / np.linalg.norm(b))  # noqa: E731
                    checks.append({"type": types[t], "species": ref if s == "ref" else tgt, "weighting": SCHEMES[tag], "nuclei": ex["n_all"], "nuclei_kept": ex["n_kept"],
                                   "counts_equal": bool(ex["n_all"] == n_all and ex["n_kept"] == n_k),
                                   "rel_diff": {"unadjusted": rel(U, ex["U_all"]), "A": rel(A_, ex["A"]), "B": rel(B_, ex["B"]), "C": rel(C_, ex["C"]),
                                                "unadjusted_kept": rel(Uk, ex["U_kept"])}})
        diag["closed_form_check_on_kept_coordinates"] = {"max_rel_diff": float(max(max(c["rel_diff"].values()) for c in checks)),
                                                         "all_counts_equal": bool(all(c["counts_equal"] for c in checks)), "rows": checks}

        pairs_out[pt] = {"pair": [ref, tgt], "n_types": nT, "types": types, "kept_under_B_and_C": kept, "versions": versions,
                         "share_of_within_type_variance_removed_no_rule": removed_summary, "checks_no_rule": diag,
                         "per_type_nuclei": [{"cell_type": t, "n_ref": int(nH[i]), "n_tgt": int(nM[i]),
                                              "donors_ge50_ref": int(n_groups["ref"][i]), "donors_ge50_tgt": int(n_groups["tgt"][i])} for i, t in enumerate(types)],
                         "stream": streams[pt]}

    gate = {"rule": "PLAN.md: the unadjusted statistics on the full type sets equal RV6's",
            "compared_with": "rv6_bg_quoted_numbers.json: sides.recovered_counts.layer2 (mean S, null means, p, retained dimension, driver classes) and "
                             "per_type_recovered (rank-1 driver, the 20 leading genes, nuclei per type). RV6 stored no per-type S; the sums they come "
                             "from are compared array by array with the ones RV6's run saved (stream_arrays_against_rv6_npz)",
            "by_pair": gate_rows, "passed": bool(all(g["passed"] for g in gate_rows.values()))}
    if not gate["passed"]:
        json.dump({"test": "RV15", "gate": gate, "stopped": "the gate failed (PLAN.md: if not, stop)"}, open(OUT_JSON, "w"), indent=1,
                  default=lambda o: o.item() if hasattr(o, "item") else str(o))
        print("GATE FAILED", json.dumps({p: {s: {k: g[k] for k in ("max_abs_diff_S_and_null_means", "all_p_identical", "types_with_same_rank1_driver", "passed")}
                                             for s, g in r["by_weighting"].items()} for p, r in gate_rows.items()}, indent=1))
        sys.exit(2)

    # ---- the reading rule (PLAN.md): unscaled weighting, k = 5 -------------------------------------------
    rule = {"rule": "a pair holds under a version if, under the unscaled weighting at k = 5, the post-rotation statistic exceeds its permutation null "
                    "at p < 0.05 and the rotation lowers the statistic",
            "by_version": {}}
    for v in ("A", "B", "C"):
        per = {}
        for pt, po in pairs_out.items():
            L = po["versions"]["W0_unscaled"][v]["adjusted"]["layer2"]["k5"]
            per[pt] = {"S_pre": L["S_pre"], "S_post": L["S_post"], "null_mean_post": L["null_mean_post"], "p_post": L["p_post"], "p_post_is_floor": bool(L["p_post"] == floor),
                       "null_mean_pre": L["null_mean_pre"], "p_pre": L["p_pre"],
                       "post_exceeds_null_at_0.05": L["post_exceeds_null_at_0.05"], "post_below_pre": L["post_below_pre"],
                       "holds": bool(L["post_exceeds_null_at_0.05"] and L["post_below_pre"]),
                       "types": po["versions"]["W0_unscaled"][v]["adjusted"]["n_types"]}
        holding = [p for p, r in per.items() if r["holds"]]
        rule["by_version"][v] = {"pairs": per, "pairs_holding": len(holding), "of": len(per), "pairs_not_holding": [p for p in per if p not in holding]}
    fewer = [v for v in ("A", "C") if rule["by_version"][v]["pairs_holding"] < 2]
    rule["abstract"] = {"holds_in_fewer_than_two_pairs_under_A_or_under_C": bool(fewer), "versions": fewer,
                        "branch": ("the replication sentence in the abstract is unchanged by this test" if not fewer else
                                   "the abstract adds that the replication does not survive " + " and ".join(fewer))}
    rule["statement"] = {v: f"{rule['by_version'][v]['pairs_holding']} of {rule['by_version'][v]['of']}" + ("" if not rule["by_version"][v]["pairs_not_holding"] else
                                                                               " (not: " + ", ".join(rule["by_version"][v]["pairs_not_holding"]) + ")")
                         for v in ("A", "B", "C")}
    # the same reading on the other 15 cells per version (standardized weighting; k = 1, 3), for the record
    grid = {}
    for v in ("A", "B", "C"):
        cells = []
        for pt, po in pairs_out.items():
            for scheme in SCHEMES.values():
                for kk in la.KS:
                    L = po["versions"][scheme][v]["adjusted"]["layer2"][f"k{kk}"]
                    cells.append({"pair": pt, "weighting": scheme, "k": kk, "S_pre": L["S_pre"], "S_post": L["S_post"], "null_mean_post": L["null_mean_post"],
                                  "p_pre": L["p_pre"], "p_post": L["p_post"], "holds": bool(L["post_exceeds_null_at_0.05"] and L["post_below_pre"])})
        grid[v] = {"cells_holding": int(sum(c["holds"] for c in cells)), "of": len(cells), "largest_p_post": float(max(c["p_post"] for c in cells)),
                   "largest_p_pre": float(max(c["p_pre"] for c in cells)), "cells_not_holding": [c for c in cells if not c["holds"]], "cells": cells}

    wall = round(time.time() - t_start, 1)
    out = {
        "test": "RV15", "plan": "analysis/redteam/revision/PLAN.md, 'Definitions common to RV14 and RV15' and 'RV15: basal ganglia, on the recovered counts' (commit 93820d5)",
        "script": "analysis/redteam/revision/rv15_layer2_bg_sensitivity.py",
        "inputs": {"mirror": str(MIRROR.relative_to(ROOT)), "counts_file": str(COUNTS.relative_to(ROOT)), "scripts": ident,
                   "seed": "numpy.random.default_rng(42), 10,000 label permutations per k, one stream per weighting (layer2_analyze.analyze_scheme)",
                   "permutation_floor": floor,
                   "covariates": "detection rate = n_genes_detected / 16,630; log10(total_count); both from obs of the RV5 counts file",
                   "donor_group": "donor_label (cell_labels.parquet)"},
        "gate": gate, "pairs": pairs_out, "reading_rule": rule, "all_18_cells_per_version_no_rule": grid,
        "runs": {**{pt: {"wall_time_sec": streams[pt]["seconds"]["wall"], "pass1_sec": streams[pt]["seconds"]["pass1"], "pass2_sec": streams[pt]["seconds"]["pass2"],
                         "peak_rss_gib": streams[pt]["peak_rss_gib"]} for pt in streams},
                 "analyze": {"wall_time_sec": wall, "peak_rss_gib": round(peak_rss_bytes() / 1024 ** 3, 3)}, "memory_limit_gib": 20},
    }
    with open(OUT_JSON, "w") as f:
        json.dump(out, f, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))

    print("GATE", "PASSED" if gate["passed"] else "FAILED")
    for pt, r in gate_rows.items():
        print(f"  {pt}: stream arrays vs RV6's npz, max |d| {r['stream_arrays_against_rv6_npz']['max_abs_diff']:.3g}; " + "; ".join(
            f"{s} max |dS| {g['max_abs_diff_S_and_null_means']:.3g}, p identical {g['all_p_identical']}, drivers {g['types_with_same_rank1_driver']}/{g['n_types']}"
            for s, g in r["by_weighting"].items()))
    for pt, po in pairs_out.items():
        k = po["kept_under_B_and_C"]
        print(f"  {pt}: kept {k['types_kept']} of {k['types_all']} types (L3b expects {k['types_expected_L3b']}); nuclei kept {k['nuclei_kept']}; "
              f"closed-form check {po['checks_no_rule']['closed_form_check_on_kept_coordinates']['max_rel_diff']:.2g}; "
              f"per-donor sums vs deposit sums {po['checks_no_rule']['per_donor_sums_vs_the_deposit_style_sums_max_rel_diff']:.2g}")
        for scheme in SCHEMES.values():
            vv = po["versions"][scheme]
            for name, r in (("unadjusted", vv["unadjusted_full_type_set"]), ("A", vv["A"]["adjusted"]), ("B", vv["B"]["adjusted"]), ("C", vv["C"]["adjusted"]),
                            ("unadj. kept", vv["B"]["unadjusted_on_the_same_types_and_cells"])):
                L = r["layer2"]["k5"]
                print(f"    {scheme:<12} {name:<12} types {r['n_types']}  k5 pre {L['S_pre']:.4f} (null {L['null_mean_pre']:.4f}, p {L['p_pre']:.3g})  "
                      f"post {L['S_post']:.4f} (null {L['null_mean_post']:.4f}, p {L['p_post']:.3g})  classes {r['rank1_class_counts']}")
    for v in ("A", "B", "C"):
        print(f"  rule, version {v}: holds in {rule['statement'][v]}; all 18 cells: {grid[v]['cells_holding']} of {grid[v]['of']}, largest p post {grid[v]['largest_p_post']:.3g}")
    print("  abstract:", rule["abstract"]["branch"])
    print(f"  analyze wall {wall} s, peak RSS {peak_rss_bytes() / 1024 ** 3:.2f} GiB")


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) == 3 and args[0] == "stream" and (args[1], args[2]) in PAIRS:
        stage_stream(args[1], args[2])
    elif args == ["analyze"]:
        stage_analyze()
    else:
        raise SystemExit("usage: rv15_layer2_bg_sensitivity.py stream <Ref> <Tgt> | analyze")
