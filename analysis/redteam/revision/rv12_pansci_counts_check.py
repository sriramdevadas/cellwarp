"""RV12: PanSci (PLAN.md, brief 5).

Design (PLAN.md). Download the files scripts/pansci_replication.py reads. If they total more than 30 GB, stop
and report the sizes. Test them for counts by the common rule. Rebuild the 16 centroids by the script as written.
Gate. The matrices are counts, and the tracked data/centroids/pansci_16type_centroids.csv is reproduced to 1e-4.
Reading rule. Gate passed: the PanSci values stand as reported. Gate failed: stop and report; no PanSci value is
recomputed in this brief.

How the deposited script is used (scripts/pansci_replication.py, imported as a module, not edited).
  - main() (lines 227-end) runs unchanged, in a working directory under data/revision/rv12/run/ so that the one
    relative path it writes outside OUTPUT_DIR (line 560, data/centroids/pansci_16type_centroids.csv) lands there
    and not on the tracked file. The module's path constants (lines 74-79) are set to absolute paths: the four
    tracked inputs to the repository's files, OUTPUT_DIR to data/revision/rv12/run/output.
    As the brief notes, the script normalizes over all genes before the ortholog restriction (lines 376-385,
    then 424); that is kept, because main() runs as it is.
  - load_tissue_data() (lines 191-224) is replaced. As written it reads a whole tissue with scipy.io.mmread
    (lung: 2,544,936 nuclei, 1.5 billion stored values), which the memory rule does not allow here. The
    replacement reads the same file as a stream (stage `load`), tests every stored value with the counts rule,
    and keeps in memory only the nuclei main() goes on to select at line 282 (genotype WT, age_group 06_months).
    It returns a matrix of the file's full shape (all nuclei x all genes) in which the other nuclei's rows are
    empty, with the same metadata and gene tables, so main()'s own lines 282-289 select exactly the rows they
    select in the deposited run. Duplicate coordinates, if any, are summed, as scipy's conversion does; the
    stored value type follows the file's MatrixMarket header (integer -> int64, real -> float64), as mmread does.

Stages (repo root):
  .venv/bin/python -I -B analysis/redteam/revision/rv12_pansci_counts_check.py sizes
  .venv/bin/python -I -B analysis/redteam/revision/rv12_pansci_counts_check.py load lung    (then liver, colon)
  .venv/bin/python -I -B analysis/redteam/revision/rv12_pansci_counts_check.py run
Output: rv12_pansci_counts_check.json beside this script.
"""
import sys

sys.dont_write_bytecode = True
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import contextlib
import gzip
import io
import json
import os
import time

import numpy as np
import pandas as pd

from brief5_common import (DATA, REV, ROOT, CountsCheck, dump_json, file_sha256_text, load_script, log,
                           peak_rss_bytes, sha256_file, start_watchdog)

OUT = DATA / "rv12"
CACHE = OUT / "cache"
PARTS = OUT / "parts"
RUN = OUT / "run"
JSON_PATH = REV / "rv12_pansci_counts_check.json"
DEP_SCRIPT = "scripts/pansci_replication.py"
DEP_CENTROIDS = ROOT / "data/centroids/pansci_16type_centroids.csv"
DEP_RESULTS = ROOT / "output/validation/pansci_replication/pansci_replication.json"
GSM = {"lung": "GSM7899265", "liver": "GSM7899274", "colon": "GSM7899311"}
SIZE_LIMIT = 30 * 10 ** 9


def files_for(tissue):
    reg = {Path(r["path"]).name: r for r in json.load(open(OUT / "downloads.json"))}
    return {s: reg[f"{GSM[tissue]}_PanSci_{tissue}_{s}"] for s in ("genecount.mtx.gz", "df_cell.csv.gz", "df_gene.csv.gz")}


def stage_sizes():
    """The sizes GEO lists for the nine files, before and after download; the 30 GB stop point."""
    PARTS.mkdir(parents=True, exist_ok=True)
    listed = {}
    for line in open(OUT / "meta" / "geo_GSE247719_filelist.txt"):
        f = line.rstrip("\n").split("\t")
        if f[0] == "File":
            listed[f[1]] = int(f[3])
    need = {f"{GSM[t]}_PanSci_{t}_{s}": None for t in GSM for s in ("genecount.mtx.gz", "df_cell.csv.gz", "df_gene.csv.gz")}
    for k in need:
        need[k] = listed[k]
    total = sum(need.values())
    part = {"files_the_script_reads": need, "total_bytes_listed_by_geo": total, "limit_bytes": SIZE_LIMIT,
            "over_limit": bool(total > SIZE_LIMIT),
            "source_of_sizes": "GEO GSE247719 suppl/filelist.txt (data/revision/rv12/meta/geo_GSE247719_filelist.txt)"}
    dump_json(part, PARTS / "sizes.json")
    log(f"sizes: {total:,} bytes listed for the nine files; over 30 GB: {part['over_limit']}")
    if part["over_limit"]:
        sys.exit(2)


def stage_load(tissue):
    import pyarrow as pa
    import pyarrow.csv as pacsv
    import scipy.sparse as sp
    start_watchdog(f"RV12 load {tissue}", OUT / f"rv12_stopped_{tissue}.json")
    CACHE.mkdir(parents=True, exist_ok=True)
    PARTS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    recs = files_for(tissue)
    for r in recs.values():
        assert sha256_file(r["path"]) == r["sha256"], r["path"]
    log(f"{tissue}: sha256 of the three files verified ({time.time() - t0:.0f} s)")
    with gzip.open(recs["df_cell.csv.gz"]["path"], "rt") as f:                       # as lines 210-211
        meta = pd.read_csv(f)
    with gzip.open(recs["df_gene.csv.gz"]["path"], "rt") as f:                       # as lines 214-215
        genes = pd.read_csv(f)
    mask_wt6m = ((meta["genotype"] == "WT") & (meta["age_group"] == "06_months")).to_numpy()   # main() line 282
    indices = np.where(mask_wt6m)[0]                                                 # line 287
    newpos = np.full(len(meta), -1, dtype=np.int32)
    newpos[indices] = np.arange(len(indices), dtype=np.int32)

    # ---- header of the MatrixMarket file
    mtx_path = recs["genecount.mtx.gz"]["path"]
    header_lines, first_data = [], []
    with gzip.open(mtx_path, "rt") as f:
        banner = f.readline().rstrip("\n")
        header_lines.append(banner)
        while True:
            line = f.readline()
            if line.startswith("%"):
                header_lines.append(line.rstrip("\n"))
                continue
            size_line = line.rstrip("\n")
            header_lines.append(size_line)
            break
        for _ in range(5):
            first_data.append(f.readline().rstrip("\n"))
    b = banner.split()
    assert b[0] == "%%MatrixMarket" and b[1] == "matrix" and b[2] == "coordinate" and b[4] == "general", banner
    field = b[3]
    assert field in ("integer", "real"), banner
    n_rows, n_cols, n_entries = (int(x) for x in size_line.split())
    assert n_rows == len(genes) and n_cols == len(meta), (n_rows, n_cols, len(genes), len(meta))   # as lines 219-222
    assert all(len(l.split(" ")) == 3 for l in first_data), first_data
    log(f"{tissue}: {banner!r}; {n_rows:,} genes x {n_cols:,} nuclei, {n_entries:,} entries; "
        f"{len(indices):,} nuclei are WT 06_months")

    # ---- stream every entry
    whole = CountsCheck(f"{tissue}_genecount.mtx.gz, every stored value (all nuclei, all genes)")
    used = CountsCheck(f"{tissue}_genecount.mtx.gz, the stored values of the WT 06_months nuclei (the rows main() selects)")
    gi_parts, cj_parts, v_parts = [], [], []
    seen = 0
    stream = pa.CompressedInputStream(pa.OSFile(str(mtx_path)), "gzip")
    reader = pacsv.open_csv(
        stream,
        read_options=pacsv.ReadOptions(skip_rows=len(header_lines), autogenerate_column_names=True, block_size=1 << 27),
        parse_options=pacsv.ParseOptions(delimiter=" "),
        convert_options=pacsv.ConvertOptions(column_types={"f0": pa.int32(), "f1": pa.int32(), "f2": pa.float64()}))
    max_i = max_j = 0
    for batch in reader:
        i = batch.column(0).to_numpy(zero_copy_only=False)
        j = batch.column(1).to_numpy(zero_copy_only=False)
        v = batch.column(2).to_numpy(zero_copy_only=False)
        seen += len(v)
        whole.add(v)
        max_i, max_j = max(max_i, int(i.max())), max(max_j, int(j.max()))
        pos = newpos[j - 1]
        keep = pos >= 0
        if keep.any():
            vk = v[keep]
            used.add(vk)
            gi_parts.append((i[keep] - 1).astype(np.int32))
            cj_parts.append(pos[keep])
            v_parts.append(vk.astype(np.int64) if field == "integer" else vk)
        if seen % (1 << 28) < len(v):
            log(f"{tissue}: {seen:,} of {n_entries:,} entries read")
    assert seen == n_entries, (seen, n_entries)
    assert max_i <= n_rows and max_j <= n_cols
    gi, cj, vv = np.concatenate(gi_parts), np.concatenate(cj_parts), np.concatenate(v_parts)
    del gi_parts, cj_parts, v_parts
    n_kept_entries = int(len(vv))
    M = sp.coo_matrix((vv, (cj, gi)), shape=(len(indices), n_rows)).tocsr()          # cells x genes; duplicates summed
    del gi, cj, vv
    M.sort_indices()
    np.save(CACHE / f"{tissue}_data.npy", M.data)
    np.save(CACHE / f"{tissue}_indices.npy", M.indices)
    np.save(CACHE / f"{tissue}_indptr.npy", M.indptr)
    part = {"tissue": tissue, "files": recs, "matrixmarket_banner": banner, "matrixmarket_size_line": size_line,
            "genes_rows": n_rows, "nuclei_columns": n_cols, "entries": n_entries,
            "nuclei_WT_06_months": int(len(indices)),
            "genotype_counts": {k: int(v) for k, v in meta["genotype"].value_counts().items()},
            "age_group_counts": {k: int(v) for k, v in meta["age_group"].value_counts().items()},
            "entries_of_WT_06_months_nuclei": n_kept_entries,
            "stored_values_after_summing_duplicate_coordinates": int(M.nnz),
            "duplicate_coordinates_among_kept_entries": int(n_kept_entries - M.nnz),
            "counts_check_whole_matrix": whole.result(), "counts_check_rows_used": used.result(),
            "cache_dtype": str(M.data.dtype), "seconds": round(time.time() - t0, 1), "peak_rss_bytes": peak_rss_bytes()}
    dump_json(part, PARTS / f"load_{tissue}.json")
    log(f"{tissue}: counts by rule, whole matrix {part['counts_check_whole_matrix']['is_counts_by_rule']} "
        f"(share {part['counts_check_whole_matrix']['share_integer_of_stored_nonzero']}, max {part['counts_check_whole_matrix']['maximum']}); "
        f"rows used {part['counts_check_rows_used']['is_counts_by_rule']}; {M.nnz:,} stored values kept")


def stage_run():
    import matplotlib
    matplotlib.use("Agg")
    import scipy
    import scipy.sparse as sp
    start_watchdog("RV12 run", OUT / "rv12_stopped_run.json")
    t0 = time.time()
    sizes = json.load(open(PARTS / "sizes.json"))
    loads = {t: json.load(open(PARTS / f"load_{t}.json")) for t in GSM}
    downloaded_total = sum(r["bytes"] for t in GSM for r in loads[t]["files"].values())
    counts_ok = all(loads[t]["counts_check_whole_matrix"]["is_counts_by_rule"]
                    and loads[t]["counts_check_rows_used"]["is_counts_by_rule"] for t in GSM)
    dep = json.load(open(DEP_RESULTS))
    out = {"test": "RV12", "title": "PanSci: counts check and rebuild of the 16 centroids",
           "script": "analysis/redteam/revision/rv12_pansci_counts_check.py", "date": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
           "deposited_script": {"path": DEP_SCRIPT, "sha256": file_sha256_text(DEP_SCRIPT),
                                "run_unchanged": "main() (lines 227 to the end)",
                                "replaced": "load_tissue_data() (lines 191-224), see the docstring of this script",
                                "line_mirrored_in_the_loader": "282 (WT and 06_months), to decide which rows are held in memory"},
           "sizes": {**sizes, "total_bytes_downloaded": downloaded_total,
                     "downloaded_sizes_equal_geo_listing": bool(all(
                         r["bytes"] == sizes["files_the_script_reads"][Path(r["path"]).name]
                         for t in GSM for r in loads[t]["files"].values()))},
           "downloads": [r for t in GSM for r in loads[t]["files"].values()],
           "per_tissue": loads,
           "gate_condition_1_matrices_are_counts": bool(counts_ok)}
    if not counts_ok:
        out["gate_passed"] = False
        out["stopped"] = "gate failed: a matrix is not counts by the common rule. No centroid was rebuilt."
        dump_json(out, JSON_PATH)
        sys.exit(2)

    m = load_script(DEP_SCRIPT, "dep_pansci")
    m.ORTHOLOG_PATH = ROOT / "data/phase1/orthologs_human_mouse.csv"
    m.TABULA_CENTROIDS_PATH = ROOT / "output/phase2/scaled_35types/centroids_human_35.csv"
    m.PRIMARY_RESULTS_PATH = ROOT / "output/phase2/scaled_35types/procrustes_results_35.json"
    m.RESIDUALS_RANKED_PATH = ROOT / "output/phase2/scaled_35types/residuals_ranked.csv"
    m.OUTPUT_DIR = RUN / "output"
    m.PANSCI_DIR = OUT / "downloads"

    def load_tissue_data(tissue):
        recs = files_for(tissue)
        with gzip.open(recs["df_cell.csv.gz"]["path"], "rt") as f:
            meta = pd.read_csv(f)
        with gzip.open(recs["df_gene.csv.gz"]["path"], "rt") as f:
            genes = pd.read_csv(f)
        data = np.load(CACHE / f"{tissue}_data.npy")
        idx = np.load(CACHE / f"{tissue}_indices.npy")
        iptr = np.load(CACHE / f"{tissue}_indptr.npy")
        sel = np.where(((meta["genotype"] == "WT") & (meta["age_group"] == "06_months")).to_numpy())[0]
        assert len(sel) == len(iptr) - 1
        per_row = np.zeros(len(meta), dtype=np.int64)
        per_row[sel] = np.diff(iptr)
        full_indptr = np.concatenate([[0], np.cumsum(per_row)]).astype(iptr.dtype)
        mtx = sp.csr_matrix((data, idx, full_indptr), shape=(len(meta), len(genes)))
        print(f"  [rv12 loader] {tissue}: full shape {mtx.shape}, rows populated {len(sel):,}, stored values {mtx.nnz:,}")
        assert mtx.shape[0] == len(meta) and mtx.shape[1] == len(genes)                  # as lines 219-222
        return mtx, meta, genes

    m.load_tissue_data = load_tissue_data
    RUN.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    cwd = os.getcwd()
    os.chdir(RUN)
    try:
        with contextlib.redirect_stdout(buf):
            m.main()
    finally:
        os.chdir(cwd)
        (OUT / "script_stdout.log").write_text(buf.getvalue())
    log(f"run: main() finished ({time.time() - t0:.0f} s)")
    new_path = RUN / "data" / "centroids" / "pansci_16type_centroids.csv"
    new = pd.read_csv(new_path, index_col=0)
    old = pd.read_csv(DEP_CENTROIDS, index_col=0)
    same_axes = bool(list(new.index) == list(old.index) and list(new.columns) == list(old.columns))
    diff = np.abs(new.values - old.values) if same_axes else None
    res = json.load(open(RUN / "output" / "pansci_replication.json"))
    cent_gate = {"deposited_table": "data/centroids/pansci_16type_centroids.csv", "rebuilt_table": str(new_path),
                 "rebuilt_sha256": sha256_file(new_path), "deposited_sha256": sha256_file(DEP_CENTROIDS),
                 "shape": list(new.shape), "same_types_and_genes_in_order": same_axes,
                 "max_abs_difference": None if diff is None else float(diff.max()),
                 "per_type_max_abs_difference": None if diff is None else {t: float(d) for t, d in zip(old.index, diff.max(1))},
                 "tolerance": 1e-4, "passed": bool(same_axes and diff.max() <= 1e-4)}
    out["gate_condition_2_centroids_reproduced_to_1e-4"] = cent_gate
    out["gate_passed"] = bool(counts_ok and cent_gate["passed"])
    out["values_from_this_run_beside_the_deposited_ones"] = {
        "obs_null_ratio": [res["procrustes"]["obs_null_ratio"], dep["procrustes"]["obs_null_ratio"]],
        "p_value": [res["procrustes"]["p_value"], dep["procrustes"]["p_value"]],
        "n_types": [res["procrustes"]["n_types"], dep["procrustes"]["n_types"]],
        "ranking_rho": [res["rigidity_ranking"]["rho"], dep["rigidity_ranking"]["rho"]],
        "median_genes_per_cell": [res["dataset"]["median_genes_per_cell"], dep["dataset"]["median_genes_per_cell"]],
        "cell_count_audit_equal": bool(res["cell_count_audit"] == dep["cell_count_audit"]),
        "max_abs_difference_of_per_type_residuals": float(max(
            abs(res["procrustes"]["per_type_residuals"][k]["magnitude"] - v["magnitude"])
            for k, v in dep["procrustes"]["per_type_residuals"].items())),
        "order": "[this run, deposited]"}
    out["reading_rule"] = ("PLAN.md RV12: gate passed, the PanSci values stand as reported; gate failed, stop and report, "
                           "no PanSci value is recomputed in this brief")
    out["verdict"] = ("gate passed: the PanSci values stand as reported" if out["gate_passed"]
                      else "gate failed: stop and report; no PanSci value is recomputed in this brief")
    out["environment"] = {"python": sys.version.split()[0], "numpy": np.__version__, "pandas": pd.__version__,
                          "scipy": scipy.__version__}
    out["resources"] = {"run_stage_wall_seconds": round(time.time() - t0, 1), "run_stage_peak_rss_bytes": peak_rss_bytes(),
                        "load_stage_peak_rss_bytes": {t: loads[t]["peak_rss_bytes"] for t in GSM},
                        "load_stage_seconds": {t: loads[t]["seconds"] for t in GSM}, "memory_limit_bytes": 20 * 1024 ** 3}
    dump_json(out, JSON_PATH)
    log(f"RV12: counts {counts_ok}; centroids max abs difference {cent_gate['max_abs_difference']}; gate {out['gate_passed']}")


if __name__ == "__main__":
    stage = sys.argv[1]
    if stage == "sizes":
        stage_sizes()
    elif stage == "load":
        stage_load(sys.argv[2])
    elif stage == "run":
        stage_run()
    else:
        raise SystemExit(f"unknown stage {stage}")
