"""RV9: the pooled-Census human arm ("HCA"), MCA x HCA, and the within-human control (PLAN.md, brief 5).

Design (PLAN.md).
1. Human arm: scripts/13_t1a_hca_download.py as written, with soma_joinid requested and passed as obs_coords, at
   census_version 2025-11-08. Gate: every fetched cell carries the requested cell_type. Report cells per type
   beside data/replication/hca_download_stats.json.
2. Mouse arm: scripts/12_t1a_mca_download.py as written, from the GEO file it names. Gate: the parsed matrix is
   counts by the common rule. If not, stop this item and report.
3. The six-type Tabula caches (human_qc, mouse_qc): scripts/01 and scripts/02 as written. Gate: the tracked
   output/phase2/centroids_human.csv and centroids_mouse.csv are reproduced to 1e-5.
4. Recompute scripts/14_t1a_replication.py (MCA x HCA) and scripts/15_hca_centroid_comparison.py (HCA against
   Tabula Sapiens; and the same-types cross-species comparison, whose deposited value 0.317 must be reproduced to
   0.001 as a check on step 3).

How the deposited code is used (no deposited file is edited; every path it writes is redirected to
data/revision/rv9/ by setting the imported module's own path constants).

Step 1, stages hca-select, hca-fetch, hca-collect.
  scripts/13 download_cell_type() (lines 160-319) runs unchanged for each of the 23 types, with the name
  cellxgene_census in the module replaced by brief5_common.CensusByIdProxy (the one change: get_obs also returns
  soma_joinid and the frame is indexed by it, so line 253 `soma_joinids = obs_df.index.values` yields soma_joinid
  values, which line 260 passes as obs_coords). main() lines 339-340, 351-353, 360-383, 398 and 402 are mirrored.
  The script draws its 5,000-cell samples from one generator in type order (line 340, line 247). To fetch the 23
  types in parallel processes without changing any draw, the selection is first replayed in order by the script's
  own function, stopped at its fetch (hca-select: the proxy raises at get_anndata); the generator state before
  each type is recorded. hca-fetch then runs the unchanged function per type from the recorded state, and checks
  that it selects the same cells and leaves the generator in the same state.
  Gene order: the 16,959 genes of the deposited tables (see rv8_andrews_rebuild.py; load_ortholog_gene_order()
  lines 112-134 takes them from data/phase1/human_qc.h5ad, which stage tabula-build rebuilds and compares).

Step 2, stage mca.
  scripts/12 functions run unchanged: load_type_mapping, ensure_cell_assignments, ensure_dge_matrix,
  phase_1a_format_inspection, phase_1b_full_parse, phase_1c_cd4_rescue. load_ortholog_table() lines 134-140 and
  main() lines 698-722 (final filtering) are mirrored. The tar is unpacked here (tarfile, filter="data") before
  ensure_dge_matrix() is called, which then finds the text file and returns it.
  Counts gate: a second pass over the same text file tests every value, and the values of the parsed matrix (the
  kept cells x the ortholog genes the script keeps), with the common rule.

Step 3, stages tabula-select, tabula-fetch, tabula-build.
  scripts/01 calls download_species_data() for all cells of the six types and then subsamples; that pull does not
  fit this machine's memory rule, so the cells are selected first and only those are fetched, as the Gate 1
  rebuild of the 35-type cells did (analysis/redteam/gate1/prep1d_primary_cells.py):
  cellwarp.data_loader.get_dataset_ids_for_collection, discover_cell_type_names, build_obs_value_filter run
  unchanged (scripts/01 lines 110-147, 164-166, 188-190); obs is read with that filter in the order get_anndata
  returns it; subsample_per_cell_type runs unchanged on the obs table (lines 170, 194); the raw counts of the
  selected cells are fetched by soma_joinid, all genes; filter_to_shared_orthologs runs unchanged (line 222).
  scripts/02: cellwarp.qc.run_full_qc_pipeline runs unchanged (lines 77, 94), its plots going to data/revision/rv9/.
  Centroids as scripts/04 line 126/129 (cellwarp.procrustes.compute_centroids).

Step 4, stage compare.
  scripts/14 main() and scripts/15 main() run unchanged, with MCA_PATH, HCA_PATH, TABULA_HUMAN_PATH,
  TABULA_MOUSE_PATH and OUTPUT_DIR of the imported modules pointing into data/revision/rv9/.

Usage (repo root), in this order:
  P="analysis/redteam/revision/rv9_hca_mca_rebuild.py"
  .venv/bin/python -I -B $P hca-select
  .venv/bin/python -I -B $P hca-fetch-all 4
  .venv/bin/python -I -B $P hca-collect
  .venv/bin/python -I -B $P mca
  .venv/bin/python -I -B $P tabula-select
  .venv/bin/python -I -B $P tabula-fetch-all 4
  .venv/bin/python -I -B $P tabula-build
  .venv/bin/python -I -B $P compare
  .venv/bin/python -I -B $P collect
Outputs: rv9_hca_mca_rebuild.json and rv9_hca_centroids_corrected.csv beside this script; cells and logs under
data/revision/rv9/ (git-ignored).
"""
import sys

sys.dont_write_bytecode = True
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import contextlib
import io
import json
import re
import time

import numpy as np
import pandas as pd

from brief5_common import (DATA, REV, ROOT, WORKER_TILEDB_CONFIG, CensusByIdProxy, CountsCheck, dump_json,
                           file_sha256_text, load_script, log, peak_rss_bytes, run_workers, sha256_file,
                           start_watchdog)

OUT = DATA / "rv9"
PARTS = OUT / "parts"
HCA = OUT / "hca"
MCA = OUT / "mca"
TAB = OUT / "tabula"
REPL = OUT / "replication"          # hca_t1a.h5ad and mca_t1a.h5ad, the names scripts/14 and 15 read
PHASE1 = OUT / "phase1"             # human_qc.h5ad and mouse_qc.h5ad
JSON_PATH = REV / "rv9_hca_mca_rebuild.json"
HCA_CENTROIDS = REV / "rv9_hca_centroids_corrected.csv"
DEP13, DEP12, DEP14, DEP15 = ("scripts/13_t1a_hca_download.py", "scripts/12_t1a_mca_download.py",
                              "scripts/14_t1a_replication.py", "scripts/15_hca_centroid_comparison.py")
SPECIES = {"human": "Homo sapiens", "mouse": "Mus musculus"}
MARKERS = ["ALB", "APOA1", "CD79A", "MS4A1", "CD3E", "CD4", "CD8A", "PECAM1", "VWF", "C1QA", "PTPRC"]


def header_genes(path):
    with open(path) as f:
        return f.readline().rstrip("\n").split(",")[1:]


def deposited_gene_order():
    g = header_genes(ROOT / "output/phase2/centroids_human.csv")
    assert len(g) == 16959 and g == sorted(g)
    assert g == header_genes(ROOT / "output/validation/andrews_replication/centroids_andrews_human.csv")
    return g


def write_h5ad_atomic(adata, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".h5ad.tmp")
    adata.write_h5ad(tmp)
    tmp.rename(path)


# =========================================================================== step 1: HCA
class _StopAtFetch(Exception):
    pass


class _SelectOnlyProxy(CensusByIdProxy):
    """The script's function runs up to its fetch; the ids it would fetch are kept and the call is stopped."""

    def get_anndata(self, **kw):
        self.selected = np.asarray(kw.get("obs_coords"), dtype=np.int64)
        raise _StopAtFetch()


def _parse_filter_log(text):
    def grab(pat):
        m = re.search(pat, text)
        return int(m.group(1).replace(",", "")) if m else None
    return {"census_cells_matching_the_value_filter": grab(r"Total Census cells \(pre-filter\): ([\d,]+)"),
            "after_adult_filter": grab(r"After adult filter \(>=18 years\): ([\d,]+)"),
            "tabula_sapiens_cells_removed": grab(r"After Tabula Sapiens exclusion \(([\d,]+) removed\)"),
            "after_tabula_sapiens_exclusion": grab(r"After Tabula Sapiens exclusion \([\d,]+ removed\): ([\d,]+)"),
            "subsampled_to": grab(r"Subsampled to ([\d,]+) cells")}


def stage_hca_select():
    import cellxgene_census
    HCA.mkdir(parents=True, exist_ok=True)
    start_watchdog("RV9 hca-select")
    m13 = load_script(DEP13, "dep13_hca")
    assert m13.CENSUS_VERSION == "2025-11-08"
    gene_order = deposited_gene_order()
    proxy = _SelectOnlyProxy()
    m13.cellxgene_census = proxy
    rng = np.random.default_rng(m13.RANDOM_SEED)                                   # scripts/13 line 340
    types = {}
    t0 = time.time()
    with cellxgene_census.open_soma(census_version=m13.CENSUS_VERSION) as census:  # line 351
        with contextlib.redirect_stdout(io.StringIO()):
            ts_ids = m13.get_tabula_sapiens_dataset_ids(census)                   # line 353
        for i, ct in enumerate(m13.TARGET_TYPES):                                  # line 360
            before = rng.bit_generator.state
            proxy.selected = None
            buf = io.StringIO()
            tt = time.time()
            try:
                with contextlib.redirect_stdout(buf):
                    m13.download_cell_type(census, ct, ts_ids, gene_order, rng)    # lines 363-365, stopped at the fetch
                status = "the function returned without a fetch"
            except _StopAtFetch:
                status = "selected"
            after = rng.bit_generator.state
            n_sel = 0 if proxy.selected is None else int(len(proxy.selected))
            if proxy.selected is not None:
                np.save(HCA / f"sel_{i:02d}.npy", proxy.selected)
            types[ct] = {"index": i, "status": status, "selected": n_sel,
                         "generator_state_before": before, "generator_state_after": after,
                         "generator_advanced": bool(before != after),
                         "obs_query": proxy.obs_calls[-1], "filters": _parse_filter_log(buf.getvalue()),
                         "seconds": round(time.time() - tt, 1)}
            log(f"hca-select [{i + 1}/23] {ct}: {types[ct]['filters']} -> {n_sel} selected, "
                f"sample drawn: {types[ct]['generator_advanced']}")
    dump_json({"census_version": m13.CENSUS_VERSION, "tabula_sapiens_dataset_ids_excluded": sorted(ts_ids),
               "random_seed": int(m13.RANDOM_SEED), "max_cells_per_type": int(m13.MAX_CELLS_PER_TYPE),
               "uncapped_types": sorted(m13.UNCAPPED_TYPES), "types": types,
               "seconds": round(time.time() - t0, 1)}, HCA / "selection.json")


def stage_hca_fetch(k, n, only=None):
    """Worker: the types with index % n == k, in the script's order; or, with `only`, the listed type indices in
    the order given (used to add workers for types a running worker has not reached; the result per type is the
    same whichever worker fetches it, because each type starts from its recorded generator state)."""
    import cellxgene_census
    start_watchdog(f"RV9 hca-fetch {k}/{n} {only or ''}")
    m13 = load_script(DEP13, "dep13_hca")
    gene_order = deposited_gene_order()
    sel = json.load(open(HCA / "selection.json"))
    todo = list(only) if only is not None else [i for i in range(len(m13.TARGET_TYPES)) if i % n == k]
    with cellxgene_census.open_soma(census_version=m13.CENSUS_VERSION, tiledb_config=WORKER_TILEDB_CONFIG) as census:
        with contextlib.redirect_stdout(io.StringIO()):
            ts_ids = m13.get_tabula_sapiens_dataset_ids(census)
        assert sorted(ts_ids) == sel["tabula_sapiens_dataset_ids_excluded"]
        for i in todo:
            ct = m13.TARGET_TYPES[i]
            path = HCA / f"type_{i:02d}.h5ad"
            s = sel["types"][ct]
            if path.exists() or s["status"] != "selected":
                continue
            proxy = CensusByIdProxy(counts_label=f"Census X['raw'] of the fetched cells, all genes: {ct}")
            m13.cellxgene_census = proxy
            rng = np.random.default_rng(m13.RANDOM_SEED)
            rng.bit_generator.state = s["generator_state_before"]
            t0 = time.time()
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                adata_ct = m13.download_cell_type(census, ct, ts_ids, gene_order, rng)   # unchanged function
            ids = proxy.fetched_joinids[0]
            assert np.array_equal(ids, np.load(HCA / f"sel_{i:02d}.npy")), "selection differs from hca-select"
            assert rng.bit_generator.state == s["generator_state_after"], "generator state differs from hca-select"
            assert adata_ct is not None and adata_ct.n_obs == len(ids)
            np.save(HCA / f"type_{i:02d}_joinids.npy", ids)
            dump_json({"cell_type": ct, "index": i, "cells": int(adata_ct.n_obs),
                       "datasets_among_fetched_cells": int(adata_ct.obs["dataset_id"].nunique()),
                       "obs_query": proxy.obs_calls[-1], "fetch": proxy.anndata_calls[-1],
                       "filters": _parse_filter_log(buf.getvalue()), "counts_check": proxy.counts.result(),
                       "seconds": round(time.time() - t0, 1)}, HCA / f"type_{i:02d}.json")
            write_h5ad_atomic(adata_ct, path)
            log(f"hca-fetch [{i + 1}/23] {ct}: {adata_ct.n_obs} cells in {time.time() - t0:.0f} s")


def stage_fetch_all(stage, n):
    cmds = [[sys.executable, "-I", "-B", str(Path(__file__).resolve()), stage, f"{k}/{n}"] for k in range(n)]
    r = run_workers(cmds, f"rv9_{stage}", OUT / "logs")
    PARTS.mkdir(parents=True, exist_ok=True)
    dump_json(r, PARTS / f"{stage}_workers.json")
    log(f"{stage}: {r}")
    if any(rc != 0 for rc in r["returncodes"]):
        sys.exit(1)


def stage_hca_fetch_extra(lists):
    """Further workers beside a running hca-fetch-all, each given type indices a running worker has not reached."""
    cmds = [[sys.executable, "-I", "-B", str(Path(__file__).resolve()), "hca-fetch-list", l] for l in lists]
    r = run_workers(cmds, "rv9_hca-fetch-extra", OUT / "logs")
    r["type_index_lists"] = lists
    PARTS.mkdir(parents=True, exist_ok=True)
    dump_json(r, PARTS / "hca-fetch-extra_workers.json")
    log(f"hca-fetch-extra: {r}")
    if any(rc != 0 for rc in r["returncodes"]):
        sys.exit(1)


def stage_hca_monitor():
    """Applies the memory rule to all hca-fetch workers together (the two launchers each watch only their own):
    sums their resident memory every second, ends them all if the sum passes 20 GiB, records the peak."""
    import psutil
    from brief5_common import MEM_LIMIT
    PARTS.mkdir(parents=True, exist_ok=True)
    t0, peak, peak_n, samples = time.time(), 0, 0, 0
    while True:
        procs = []
        for p in psutil.process_iter(["pid", "cmdline"]):
            cl = p.info.get("cmdline") or []
            if any("rv9_hca_mca_rebuild.py" in c for c in cl) and ("hca-fetch" in cl or "hca-fetch-list" in cl):
                procs.append(p)
        if not procs:
            break
        total = 0
        for p in procs:
            try:
                total += p.memory_info().rss
            except psutil.Error:
                pass
        samples += 1
        if total > peak:
            peak, peak_n = total, len(procs)
        if total > MEM_LIMIT:
            for p in procs:
                try:
                    p.kill()
                except psutil.Error:
                    pass
            dump_json({"stopped": "hca-fetch workers together passed 20 GiB", "total_rss_bytes": total}, PARTS / "hca-fetch-combined.json")
            sys.exit(3)
        time.sleep(1.0)
    dump_json({"watched_from": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t0)), "seconds": round(time.time() - t0, 1),
               "samples": samples, "peak_total_rss_bytes_all_hca_fetch_workers": int(peak), "workers_at_peak": peak_n,
               "limit_bytes": MEM_LIMIT}, PARTS / "hca-fetch-combined.json")
    log(f"hca-monitor: peak of all workers together {peak / 1024 ** 3:.2f} GiB ({peak_n} workers)")


def stage_hca_collect():
    import anndata as ad
    from cellwarp.procrustes import compute_centroids
    start_watchdog("RV9 hca-collect")
    PARTS.mkdir(parents=True, exist_ok=True)
    m13 = load_script(DEP13, "dep13_hca")
    gene_order = deposited_gene_order()
    sel = json.load(open(HCA / "selection.json"))
    dep = json.load(open(ROOT / "data/replication/hca_download_stats.json"))
    all_adatas, download_stats, per_type, joinids = [], {}, {}, []
    cc_total = {"stored_nonzero_values": 0, "noninteger_nonzero_values": 0, "maximum": 0.0, "negative_values": 0}
    for i, ct in enumerate(m13.TARGET_TYPES):
        s = sel["types"][ct]
        d = dep["per_type"].get(ct, {})
        if s["status"] != "selected":
            download_stats[ct] = {"n_cells": 0, "n_datasets": 0, "status": "ABSENT"}       # lines 379-383
            per_type[ct] = {"cells_fetched": 0, "cells_in_hca_download_stats": d.get("n_cells")}
            continue
        a = ad.read_h5ad(HCA / f"type_{i:02d}.h5ad")
        rec = json.load(open(HCA / f"type_{i:02d}.json"))
        ids = np.load(HCA / f"type_{i:02d}_joinids.npy")
        assert a.n_obs == len(ids) == s["selected"]
        all_adatas.append(a)
        joinids.append(ids)
        download_stats[ct] = {"n_cells": int(a.n_obs), "n_datasets": int(a.obs["dataset_id"].nunique()),   # 369-377
                              "status": "PASS" if a.n_obs >= m13.MIN_CELLS_GATE else "BORDERLINE"}
        actual = a.obs["cell_type"].astype(str)
        n_ok = int((actual == ct).sum())
        cc = rec["counts_check"]
        for key in ("stored_nonzero_values", "noninteger_nonzero_values", "negative_values"):
            cc_total[key] += cc[key]
        cc_total["maximum"] = max(cc_total["maximum"], cc["maximum"])
        per_type[ct] = {"cells_fetched": int(a.n_obs), "fetched_cells_with_the_requested_cell_type": n_ok,
                        "all_carry_the_requested_cell_type": bool(n_ok == a.n_obs),
                        "cells_in_hca_download_stats": d.get("n_cells"),
                        "equal_to_hca_download_stats": bool(d.get("n_cells") == a.n_obs),
                        "datasets_among_fetched_cells": int(a.obs["dataset_id"].nunique()),
                        "datasets_in_hca_download_stats": d.get("n_datasets"),
                        "donors_among_fetched_cells": int(a.obs["donor_id"].nunique()),
                        "tissue_general_top5": {k: int(v) for k, v in a.obs["tissue_general"].astype(str).value_counts().head(5).items()},
                        "assay_top5": {k: int(v) for k, v in a.obs["assay"].astype(str).value_counts().head(5).items()},
                        "is_primary_data_all_true": bool(a.obs["is_primary_data"].astype(bool).all()),
                        "any_tabula_sapiens_dataset": bool(a.obs["dataset_id"].astype(str).isin(sel["tabula_sapiens_dataset_ids_excluded"]).any()),
                        "sample_drawn": s["generator_advanced"], "filters": s["filters"],
                        "obs_query": rec["obs_query"], "fetch": rec["fetch"],
                        "counts_check": {k: cc[k] for k in ("stored_nonzero_values", "noninteger_nonzero_values",
                                                            "share_integer_of_stored_nonzero", "maximum", "is_counts_by_rule")}}
    combined = ad.concat(all_adatas, join="outer")                                          # line 398
    assert list(combined.var_names) == gene_order, "Gene order mismatch in combined data"   # line 402
    ids_all = np.concatenate(joinids)
    gate_ok = all(v.get("all_carry_the_requested_cell_type", False) for v in per_type.values() if v["cells_fetched"])
    share = 1.0 - cc_total["noninteger_nonzero_values"] / cc_total["stored_nonzero_values"]
    part = {"gate_every_fetched_cell_carries_the_requested_cell_type": bool(gate_ok),
            "total_cells": int(combined.n_obs), "total_cells_in_hca_download_stats": dep["total_cells"],
            "n_types": len(all_adatas), "n_types_in_hca_download_stats": dep["n_types"],
            "cells_per_type_equal_hca_download_stats_in_all_types": bool(all(v.get("equal_to_hca_download_stats") for v in per_type.values())),
            "census_version_of_this_run": sel["census_version"], "census_version_in_hca_download_stats": dep["census_version"],
            "tabula_sapiens_datasets_excluded": len(sel["tabula_sapiens_dataset_ids_excluded"]),
            "tabula_sapiens_excluded_in_hca_download_stats": dep["tabula_sapiens_excluded"],
            "unique_soma_joinids": int(len(np.unique(ids_all))), "cells_fetched_under_two_labels": int(len(ids_all) - len(np.unique(ids_all))),
            "counts_check_all_types": {"matrix": "Census X['raw'] of the fetched cells, all genes, 23 types",
                                       **cc_total, "share_integer_of_stored_nonzero": share,
                                       "is_counts_by_rule": bool(share >= 0.9999)},
            "per_type": per_type, "download_stats_as_the_script_writes_them": download_stats}
    if not gate_ok:
        part["stopped"] = "gate failed: a fetched cell does not carry the requested cell_type"
        dump_json(part, PARTS / "hca.json")
        log("RV9 step 1 GATE FAILED")
        sys.exit(2)
    with contextlib.redirect_stdout(io.StringIO()):
        cent = compute_centroids(combined, "our_cell_type_label")
    cent.to_csv(HCA_CENTROIDS)
    part["centroids"] = {"path": "analysis/redteam/revision/rv9_hca_centroids_corrected.csv", "shape": list(cent.shape),
                         "sha256": sha256_file(HCA_CENTROIDS)}
    o = pd.read_csv(ROOT / "data/phase1/orthologs_human_mouse.csv")
    sym = dict(zip(o["human_gene_name"], o["human_ensembl_id"]))
    six = ["B cell", "CD4-positive, alpha-beta T cell", "CD8-positive, alpha-beta T cell", "endothelial cell",
           "hepatocyte", "macrophage"]
    part["marker_table_six_types"] = {"genes": {g: sym[g] for g in MARKERS},
                                      "corrected_hca_centroids": {ct: {g: round(float(cent.loc[ct, sym[g]]), 4) for g in MARKERS} for ct in six}}
    save = combined.copy()
    save.obs["soma_joinid"] = ids_all
    save.obs_names = [f"{t}|{j}" for t, j in zip(save.obs["our_cell_type_label"].astype(str), ids_all)]
    write_h5ad_atomic(save, REPL / "hca_t1a.h5ad")
    dump_json(part, PARTS / "hca.json")
    log(f"hca-collect: {combined.n_obs:,} cells, {len(all_adatas)} types, gate {gate_ok}")


# =========================================================================== step 2: MCA
def stage_mca():
    import tarfile
    start_watchdog("RV9 mca")
    PARTS.mkdir(parents=True, exist_ok=True)
    reg = {Path(r["path"]).name: r for r in json.load(open(OUT / "downloads.json"))}
    tar_rec = reg["GSE108097_MCA_Figure2_BatchRemoved_dge.txt.tar.gz"]
    ca_rec = reg["MCA_CellAssignments.csv"]
    for r in (tar_rec, ca_rec):
        assert sha256_file(r["path"]) == r["sha256"], r["path"]
    m12 = load_script(DEP12, "dep12_mca")
    # every path the script writes or reads beside the repository's tracked files goes to data/revision/rv9/mca
    m12.DATA_DIR = MCA
    m12.RAW_DIR = MCA / "raw_downloads"
    m12.CHECKPOINT_DIR = MCA / "mca_checkpoints"
    m12.OUTPUT_PATH = REPL / "mca_t1a.h5ad"
    m12.GEO_DGE_TAR = Path(tar_rec["path"])
    m12.GEO_DGE_TXT = m12.RAW_DIR / "Figure2-batch-removed.txt"
    m12.MCA_CELL_ASSIGNMENTS = Path(ca_rec["path"])
    m12.MCA_CELL_ASSIGNMENTS_TMP = MCA / "not_used" / "MCA_CellAssignments.csv"
    for d in (m12.RAW_DIR, m12.CHECKPOINT_DIR, REPL):
        d.mkdir(parents=True, exist_ok=True)
    members = None
    if not m12.GEO_DGE_TXT.exists():
        with tarfile.open(m12.GEO_DGE_TAR, "r:gz") as tar:
            members = [{"name": m.name, "size": m.size, "is_file": m.isfile()} for m in tar.getmembers()]
            tar.extractall(path=m12.RAW_DIR, filter="data")
    assert m12.GEO_DGE_TXT.exists(), members
    txt_info = {"path": str(m12.GEO_DGE_TXT), "bytes": m12.GEO_DGE_TXT.stat().st_size,
                "sha256": sha256_file(m12.GEO_DGE_TXT), "tar_members": members}
    log(f"mca: text file {txt_info['bytes']:,} bytes")

    gene_order = deposited_gene_order()
    orthologs = pd.read_csv(m12.ORTHOLOG_PATH)                                              # scripts/12 line 134
    mouse_sym_to_human = dict(zip(orthologs["mouse_gene_name"], orthologs["human_ensembl_id"]))   # 138-140
    logbuf = io.StringIO()
    t0 = time.time()
    with contextlib.redirect_stdout(logbuf):
        type_mapping = m12.load_type_mapping()                                              # main() line 668
        cell_assignments = m12.ensure_cell_assignments()                                    # 669
        dge_path = m12.ensure_dge_matrix()                                                  # 675
        format_ok = m12.phase_1a_format_inspection(dge_path, cell_assignments, type_mapping,
                                                   mouse_sym_to_human, gene_order)          # 678-680
    assert format_ok, logbuf.getvalue()[-2000:]
    log(f"mca: phase 1A passed ({time.time() - t0:.0f} s); phase 1B parse starts")
    with contextlib.redirect_stdout(logbuf):
        adata = m12.phase_1b_full_parse(dge_path, cell_assignments, type_mapping,
                                        mouse_sym_to_human, gene_order)                     # 686-688
    kept_cells = list(adata.obs_names)
    parsed_counts_by_type = {k: int(v) for k, v in adata.obs["our_cell_type_label"].value_counts().items()}
    log(f"mca: phase 1B done, {adata.n_obs:,} cells ({time.time() - t0:.0f} s)")

    # ---- counts gate: every value of the file, and the parsed matrix (kept cells x the genes the script keeps)
    gene_order_set = set(gene_order)
    valid_mouse_genes = {mg for mg in mouse_sym_to_human if mouse_sym_to_human.get(mg) in gene_order_set}   # 372-380
    whole = CountsCheck("every value of Figure2-batch-removed.txt (all genes x all cells)")
    sub = CountsCheck("the parsed matrix: the cells scripts/12 keeps x the ortholog genes it keeps, before normalization")
    totals_sub = None
    with open(dge_path) as f:
        cell_names = [h.strip('"') for h in f.readline().strip().split("\t")]              # as lines 386-388
        pos = {c: j for j, c in enumerate(cell_names)}
        keep = np.array([pos[c] for c in kept_cells], dtype=np.int64)
        totals_sub = np.zeros(len(keep), dtype=np.float64)
        n_lines = n_valid = 0
        for line in f:
            gene, rest = line.rstrip("\n").split("\t", 1)
            gene = gene.strip('"')
            v = np.fromstring(rest, sep="\t", dtype=np.float64)
            if v.size != len(cell_names):
                v = np.array([float(x) for x in rest.split("\t")], dtype=np.float64)
            assert v.size == len(cell_names), (gene, v.size, len(cell_names))
            whole.add(v)
            n_lines += 1
            if gene in valid_mouse_genes:
                sv = v[keep]
                sub.add(sv)
                totals_sub += sv
                n_valid += 1
    counts = {"whole_file": whole.result(), "parsed_matrix": sub.result(), "gene_rows_in_file": n_lines,
              "cells_in_file": len(cell_names), "gene_rows_kept": n_valid, "cells_kept": len(keep),
              "per_cell_total_of_parsed_matrix_percentiles_min_25_50_75_max":
                  [float(x) for x in np.percentile(totals_sub, [0, 25, 50, 75, 100])]}
    gate_ok = counts["parsed_matrix"]["is_counts_by_rule"]
    log(f"mca: counts gate {gate_ok}: parsed matrix share integer {counts['parsed_matrix']['share_integer_of_stored_nonzero']}, "
        f"max {counts['parsed_matrix']['maximum']}; whole file share {counts['whole_file']['share_integer_of_stored_nonzero']}")
    part = {"downloads": [tar_rec, ca_rec], "text_file": txt_info, "counts_gate": counts, "gate_passed": bool(gate_ok),
            "type_mapping_entries": len(type_mapping), "cell_assignment_rows": int(len(cell_assignments)),
            "cells_parsed_by_phase_1b": int(adata.n_obs), "cells_parsed_by_type": parsed_counts_by_type}
    if not gate_ok:
        part["stopped"] = "gate failed: the parsed matrix is not counts by the common rule. PLAN.md: stop this item and report."
        dump_json(part, PARTS / "mca.json")
        (MCA / "script12_stdout.log").write_text(logbuf.getvalue())
        sys.exit(2)

    with contextlib.redirect_stdout(logbuf):
        adata, rescue_stats = m12.phase_1c_cd4_rescue(adata, mouse_sym_to_human, gene_order)   # main() line 691
    # ---- final filtering, main() lines 698-722 mirrored
    final_target = m12.TARGET_TYPES.copy()                                                  # 698
    cd4_count = int((adata.obs["our_cell_type_label"] == "CD4-positive, alpha-beta T cell").sum())   # 701-703
    if cd4_count < m12.MIN_CELLS_GATE:                                                      # 704
        if "CD4-positive, alpha-beta T cell" in final_target:                               # 706
            final_target.remove("CD4-positive, alpha-beta T cell")                          # 707
    types_to_remove = []                                                                    # 710
    for ct in final_target:                                                                 # 711
        n = int((adata.obs["our_cell_type_label"] == ct).sum())                             # 712
        if n < m12.MIN_CELLS_GATE:                                                          # 713
            types_to_remove.append(ct)                                                      # 715
    for ct in types_to_remove:                                                              # 717
        final_target.remove(ct)                                                             # 718
    final_mask = adata.obs["our_cell_type_label"].isin(final_target)                        # 721
    final_adata = adata[final_mask].copy()                                                  # 722
    write_h5ad_atomic(final_adata, m12.OUTPUT_PATH)                                         # 736-738
    excluded_types = types_to_remove + (["CD4-positive, alpha-beta T cell"] if cd4_count < m12.MIN_CELLS_GATE else [])
    dep = json.load(open(ROOT / "data/replication/mca_download_stats.json"))
    per_type_counts = {ct: int((final_adata.obs["our_cell_type_label"] == ct).sum()) for ct in final_target}
    part.update({"rescue_stats": rescue_stats, "final_n_cells": int(final_adata.n_obs),
                 "final_n_genes": int(final_adata.n_vars), "final_types": final_target,
                 "excluded_types": excluded_types, "per_type_counts": per_type_counts,
                 "deposited_mca_download_stats": dep,
                 "same_as_deposited_stats": {"final_n_cells": bool(dep["final_n_cells"] == final_adata.n_obs),
                                             "final_types": bool(dep["final_types"] == final_target),
                                             "per_type_counts": bool(dep["per_type_counts"] == per_type_counts),
                                             "rescue_stats": bool(dep["rescue_stats"] == rescue_stats),
                                             "excluded_types": bool(sorted(dep["excluded_types"]) == sorted(excluded_types))},
                 "seconds": round(time.time() - t0, 1), "peak_rss_bytes": peak_rss_bytes()})
    (MCA / "script12_stdout.log").write_text(logbuf.getvalue())
    dump_json(part, PARTS / "mca.json")
    log(f"mca: {final_adata.n_obs:,} cells, {len(final_target)} types; same as deposited stats: {part['same_as_deposited_stats']}")


# =========================================================================== step 3: Tabula six-type caches
def _organism_key(organism):
    return organism.lower().replace(" ", "_")


def stage_tabula_select():
    import anndata as ad
    import cellxgene_census
    from cellwarp import data_loader as dl
    start_watchdog("RV9 tabula-select")
    TAB.mkdir(parents=True, exist_ok=True)
    info = {"census_version": "2025-11-08"}
    with cellxgene_census.open_soma(census_version="2025-11-08") as census:                 # scripts/01 line 107
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            human_dataset_ids = dl.get_dataset_ids_for_collection(census, dl.HUMAN_COLLECTION)   # 110-112
            mouse_dataset_ids = dl.get_dataset_ids_for_collection(census, dl.MOUSE_COLLECTION)   # 114-116
            human_ct_map = dl.discover_cell_type_names(census, dl.HUMAN_ORGANISM, human_dataset_ids, dl.CELL_TYPE_MAP)  # 120-122
            mouse_ct_map = dl.discover_cell_type_names(census, dl.MOUSE_ORGANISM, mouse_dataset_ids, dl.CELL_TYPE_MAP)  # 124-126
        shared_project_names = sorted(set(human_ct_map.keys()) & set(mouse_ct_map.keys()))  # 129-131
        human_cell_names = [human_ct_map[p] for p in shared_project_names]                  # 146
        mouse_cell_names = [mouse_ct_map[p] for p in shared_project_names]                  # 147
        info.update({"shared_project_names": shared_project_names, "discover_log": buf.getvalue().splitlines()})
        for sp, organism, names, ds in (("human", dl.HUMAN_ORGANISM, human_cell_names, human_dataset_ids),
                                        ("mouse", dl.MOUSE_ORGANISM, mouse_cell_names, mouse_dataset_ids)):
            vf = dl.build_obs_value_filter(names, ds)                                       # 164-166 / 188-190
            exp = census["census_data"][_organism_key(organism)]
            t0 = time.time()
            # the read tiledbsoma's to_anndata makes for obs: all coordinates, the value filter, the requested
            # columns; the rows come back in the order get_anndata(obs_value_filter=...) returns them
            obs = exp.obs.read(coords=(slice(None),), value_filter=vf,
                               column_names=["soma_joinid", *dl.OBS_COLUMNS]).concat().to_pandas()
            jid = obs["soma_joinid"].to_numpy()
            obs.index = obs["soma_joinid"].astype(str).values
            full = ad.AnnData(obs=obs)
            sbuf = io.StringIO()
            with contextlib.redirect_stdout(sbuf):
                sub = dl.subsample_per_cell_type(full)                                      # 170 / 194
            sel = sub.obs.copy()
            sel.to_csv(TAB / f"{sp}_selected_obs.csv", index=False)
            var = exp.ms["RNA"].var.read(column_names=["soma_joinid", "feature_id", "feature_name"]).concat().to_pandas()
            var.to_csv(TAB / f"{sp}_census_var.csv", index=False)
            info[sp] = {"organism": organism, "collection_dataset_ids": len(ds), "value_filter_characters": len(vf),
                        "cell_type_names": names, "obs_rows_matching_filter": int(len(obs)),
                        "obs_joinids_ascending": bool(np.all(np.diff(jid) > 0)),
                        "cells_per_type_matching": {k: int(v) for k, v in obs["cell_type"].astype(str).value_counts().sort_index().items()},
                        "selected_total": int(len(sel)),
                        "selected_per_type": {k: int(v) for k, v in sel["cell_type"].astype(str).value_counts().sort_index().items()},
                        "subsample_log": sbuf.getvalue().strip().splitlines(), "census_var_rows": int(len(var)),
                        "obs_read_seconds": round(time.time() - t0, 1)}
            log(f"tabula-select {sp}: {len(obs):,} cells match, {len(sel):,} selected")
    dump_json(info, TAB / "selection.json")


def stage_tabula_fetch(k, n):
    import cellxgene_census
    import scipy.sparse as sp_
    start_watchdog(f"RV9 tabula-fetch {k}/{n}")
    CH = 500
    jobs = []
    for sp in ("human", "mouse"):
        sel = pd.read_csv(TAB / f"{sp}_selected_obs.csv")
        jids = np.sort(sel["soma_joinid"].to_numpy(dtype=np.int64))
        for c, s in enumerate(range(0, len(jids), CH)):
            jobs.append((sp, c, jids[s:s + CH]))
    with cellxgene_census.open_soma(census_version="2025-11-08", tiledb_config=WORKER_TILEDB_CONFIG) as census:
        for j, (sp, c, ids) in enumerate(jobs):
            path = TAB / f"{sp}_chunk_{c:03d}.npz"
            if j % n != k or path.exists():
                continue
            t0 = time.time()
            a = cellxgene_census.get_anndata(census, SPECIES[sp], obs_coords=ids, obs_column_names=["soma_joinid"],
                                             var_column_names=["soma_joinid", "feature_id"])
            got = a.obs["soma_joinid"].to_numpy(dtype=np.int64)
            assert np.array_equal(got, ids)
            var = pd.read_csv(TAB / f"{sp}_census_var.csv")
            assert a.var["feature_id"].tolist() == var["feature_id"].tolist()
            np.save(TAB / f"{sp}_chunk_{c:03d}_joinids.npy", ids)
            tmp = TAB / f"{sp}_chunk_{c:03d}.partial.npz"
            sp_.save_npz(tmp, sp_.csr_matrix(a.X))
            tmp.rename(path)
            log(f"tabula-fetch {sp} chunk {c}: {len(ids)} cells, {a.X.nnz:,} values, {time.time() - t0:.0f} s")


def stage_tabula_build():
    import anndata as ad
    import scipy.sparse as sp_
    from cellwarp import data_loader as dl
    from cellwarp.procrustes import compute_centroids
    from cellwarp.qc import run_full_qc_pipeline
    start_watchdog("RV9 tabula-build")
    PARTS.mkdir(parents=True, exist_ok=True)
    selinfo = json.load(open(TAB / "selection.json"))
    raw, counts = {}, {}
    for sp in ("human", "mouse"):
        sel = pd.read_csv(TAB / f"{sp}_selected_obs.csv")
        var = pd.read_csv(TAB / f"{sp}_census_var.csv")
        chunks = sorted(TAB.glob(f"{sp}_chunk_[0-9][0-9][0-9].npz"))
        X = sp_.vstack([sp_.load_npz(c) for c in chunks]).tocsr()
        ids = np.concatenate([np.load(str(c).replace(".npz", "_joinids.npy")) for c in chunks])
        assert len(ids) == len(sel) and len(np.unique(ids)) == len(ids)
        order = pd.Index(ids).get_indexer(sel["soma_joinid"].to_numpy(dtype=np.int64))
        assert (order >= 0).all()
        X = X[order]                                    # the row order subsample_per_cell_type returns
        cc = CountsCheck(f"Census X['raw'] of the selected {sp} Tabula cells, all genes")
        cc.add(X.data)
        counts[sp] = cc.result()
        obs = sel[dl.OBS_COLUMNS].copy()
        obs.index = sel["soma_joinid"].astype(str).values
        v = var[["feature_id", "feature_name"]].copy()
        v.index = var["soma_joinid"].astype(str).values
        raw[sp] = ad.AnnData(X=X, obs=obs, var=v)
        raw[sp].obs["soma_joinid"] = sel["soma_joinid"].to_numpy(dtype=np.int64)
        log(f"tabula-build {sp}: {raw[sp].shape}, counts rule {counts[sp]['is_counts_by_rule']}")
    orthologs = pd.read_csv(ROOT / "data/phase1/orthologs_human_mouse.csv")                 # scripts/01 line 81 (cache)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        human_aligned, mouse_aligned = dl.filter_to_shared_orthologs(raw["human"], raw["mouse"], orthologs)   # 222-224
        summary = dl.print_download_summary(human_aligned, mouse_aligned)                   # 235
    gene_order = deposited_gene_order()
    part = {"selection": {k: v for k, v in selinfo.items() if k != "discover_log"},
            "counts_check": counts,
            "aligned": {"human_shape": list(human_aligned.shape), "mouse_shape": list(mouse_aligned.shape),
                        "var_names_equal_the_16959_deposited_genes_in_order":
                            bool(list(human_aligned.var_names) == gene_order and list(mouse_aligned.var_names) == gene_order),
                        "gate_cells_pass": bool(summary["gate_cells_pass"]), "gate_genes_pass": bool(summary["gate_genes_pass"])}}
    del raw
    qc_dir = OUT / "phase1_qc"
    qc_dir.mkdir(parents=True, exist_ok=True)
    PHASE1.mkdir(parents=True, exist_ok=True)
    gates = {}
    for sp, aligned, label, dep_path in (("human", human_aligned, "Human", "output/phase2/centroids_human.csv"),
                                        ("mouse", mouse_aligned, "Mouse", "output/phase2/centroids_mouse.csv")):
        n_before = aligned.n_obs
        with contextlib.redirect_stdout(buf):
            qc = run_full_qc_pipeline(aligned, label, qc_dir)                               # scripts/02 lines 77 / 94
        write_h5ad_atomic(qc, PHASE1 / f"{sp}_qc.h5ad")                                     # lines 78 / 95
        with contextlib.redirect_stdout(buf):
            cent = compute_centroids(qc, "cell_type")                                       # scripts/04 lines 126 / 129
        dep = pd.read_csv(ROOT / dep_path, index_col=0, dtype={g: np.float32 for g in gene_order})
        same_axes = bool(list(cent.index) == list(dep.index) and list(cent.columns) == list(dep.columns))
        diff = np.abs(cent.values.astype(np.float64) - dep.values.astype(np.float64)) if same_axes else None
        gates[sp] = {"deposited_table": dep_path, "cells_before_qc": int(n_before), "cells_after_qc": int(qc.n_obs),
                     "cells_per_type_after_qc": {k: int(v) for k, v in qc.obs["cell_type"].astype(str).value_counts().sort_index().items()},
                     "same_types_and_genes_in_order": same_axes,
                     "max_abs_difference": None if diff is None else float(diff.max()),
                     "per_type_max_abs_difference": None if diff is None else {t: float(d) for t, d in zip(dep.index, diff.max(1))},
                     "tolerance": 1e-5, "passed": bool(same_axes and diff.max() <= 1e-5)}
        cent.to_csv(TAB / f"centroids_{sp}_rebuilt.csv")
        log(f"tabula-build {sp}: {qc.n_obs:,} cells after QC; centroid gate {gates[sp]['passed']} "
            f"(max abs difference {gates[sp]['max_abs_difference']})")
    part["centroid_gate"] = gates
    part["gate_passed"] = bool(gates["human"]["passed"] and gates["mouse"]["passed"])
    part["peak_rss_bytes"] = peak_rss_bytes()
    (TAB / "scripts01_02_stdout.log").write_text(buf.getvalue())
    dump_json(part, PARTS / "tabula.json")
    if not part["gate_passed"]:
        sys.exit(2)


# =========================================================================== step 4: scripts/14 and scripts/15
def stage_compare():
    import matplotlib
    matplotlib.use("Agg")
    start_watchdog("RV9 compare")
    for name in ("hca", "mca", "tabula"):
        p = json.load(open(PARTS / f"{name}.json"))
        assert "stopped" not in p and p.get("gate_passed", p.get("gate_every_fetched_cell_carries_the_requested_cell_type")), name
    out14, out15 = OUT / "out_script14", OUT / "out_script15"
    m14 = load_script(DEP14, "dep14_t1a")
    m14.MCA_PATH = REPL / "mca_t1a.h5ad"
    m14.HCA_PATH = REPL / "hca_t1a.h5ad"
    m14.OUTPUT_DIR = out14
    buf = io.StringIO()
    t0 = time.time()
    with contextlib.redirect_stdout(buf):
        m14.main()
    (OUT / "script14_stdout.log").write_text(buf.getvalue())
    log(f"compare: scripts/14 main() done ({time.time() - t0:.0f} s)")
    m15 = load_script(DEP15, "dep15_hca_cmp")
    m15.HCA_PATH = REPL / "hca_t1a.h5ad"
    m15.TABULA_HUMAN_PATH = PHASE1 / "human_qc.h5ad"
    m15.TABULA_MOUSE_PATH = PHASE1 / "mouse_qc.h5ad"
    m15.OUTPUT_DIR = out15
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        m15.main()
    (OUT / "script15_stdout.log").write_text(buf.getvalue())
    log(f"compare: scripts/15 main() done ({time.time() - t0:.0f} s)")
    r14 = json.load(open(out14 / "t1a_results.json"))
    r15 = json.load(open(out15 / "hca_centroid_comparison.json"))
    null14 = np.load(out14 / "null_distribution.npy")
    part = {"script14": {"t1a_procrustes": r14["t1a_procrustes"], "ranking_comparison": r14["ranking_comparison"],
                         "t1b_obs_null_comparison": r14["t1b_obs_null_comparison"],
                         "per_type_residuals": r14["per_type_residuals"],
                         "original_6_in_replication": r14["original_6_in_replication"],
                         "null_median": float(np.median(null14)), "null_mean": float(np.mean(null14)),
                         "n_permutations": int(len(null14)),
                         "note": "the cd4_rescue block of scripts/14's own JSON is read by that script from the tracked "
                                 "data/replication/mca_download_stats.json; this run's rescue counts are in step 2"},
            "script15": {"comparison_a": r15["comparison_a"], "comparison_b": r15["comparison_b"],
                         "interpretation_written_by_the_script": r15["interpretation"]},
            "seconds": round(time.time() - t0, 1), "peak_rss_bytes": peak_rss_bytes()}
    dump_json(part, PARTS / "compare.json")
    print(json.dumps({"mca_x_hca": r14["t1a_procrustes"],
                      "a": {k: r15["comparison_a"][k] for k in ("n_types", "p_value", "obs_null_ratio")},
                      "b": {k: r15["comparison_b"][k] for k in ("n_types", "p_value", "obs_null_ratio")}}, indent=1))


# =========================================================================== collect
def stage_collect():
    import anndata
    import cellxgene_census
    import scipy
    import tiledbsoma
    P = {n: json.load(open(PARTS / f"{n}.json")) for n in ("hca", "mca", "tabula", "compare") if (PARTS / f"{n}.json").exists()}
    workers = {n: json.load(open(PARTS / f"{n}_workers.json")) for n in ("hca-fetch", "hca-fetch-extra", "tabula-fetch")
               if (PARTS / f"{n}_workers.json").exists()}
    if (PARTS / "hca-fetch-combined.json").exists():
        workers["hca-fetch, all workers together (monitor)"] = json.load(open(PARTS / "hca-fetch-combined.json"))
    dep14 = json.load(open(ROOT / "output/validation/t1a_replication/t1a_results.json"))
    dep15 = json.load(open(ROOT / "output/validation/hca_centroid_comparison/hca_centroid_comparison.json"))
    out = {"test": "RV9", "title": "the pooled-Census human arm (HCA), MCA x HCA, and the within-human control",
           "script": "analysis/redteam/revision/rv9_hca_mca_rebuild.py", "date": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
           "deposited_scripts": {p: file_sha256_text(p) for p in (DEP13, DEP12, DEP14, DEP15, "scripts/01_download_data.py",
                                                                  "scripts/02_qc_and_normalize.py", "src/cellwarp/data_loader.py",
                                                                  "src/cellwarp/qc.py", "src/cellwarp/procrustes.py")},
           "environment": {"python": sys.version.split()[0], "cellxgene_census": cellxgene_census.__version__,
                           "tiledbsoma": tiledbsoma.__version__, "numpy": np.__version__, "pandas": pd.__version__,
                           "scipy": scipy.__version__, "anndata": anndata.__version__, "census_version": "2025-11-08"},
           "network": {"census": "CELLxGENE Census API, census_version 2025-11-08: obs, var and datasets tables, and X['raw'] "
                                 "for the selected cells (steps 1 and 3)",
                       "files": P.get("mca", {}).get("downloads")},
           "worker_runs": workers,
           "step1_hca": P.get("hca"), "step2_mca": P.get("mca"), "step3_tabula": P.get("tabula")}
    stopped = [n for n, p in P.items() if "stopped" in p]
    if "compare" in P and not stopped:
        c = P["compare"]
        a, b, t = c["script15"]["comparison_a"], c["script15"]["comparison_b"], c["script14"]["t1a_procrustes"]
        dep_b = dep15["comparison_b"]["obs_null_ratio"]
        check_b = {"deposited": dep_b, "here": b["obs_null_ratio"], "abs_difference": abs(b["obs_null_ratio"] - dep_b),
                   "tolerance": 0.001, "passed": bool(abs(b["obs_null_ratio"] - dep_b) <= 0.001),
                   "deposited_p": dep15["comparison_b"]["p_value"], "p_here": b["p_value"]}
        out["step4"] = {
            "check_on_step3_same_types_cross_species_comparison": check_b,
            "mca_x_hca": {"deposited": {"obs_null_ratio": dep14["t1a_procrustes"]["obs_null_ratio"],
                                        "p_value": dep14["t1a_procrustes"]["p_value"], "n_types": dep14["t1a_procrustes"]["n_types"],
                                        "n_components": dep14["t1a_procrustes"]["n_components"],
                                        "ranking_rho": dep14["ranking_comparison"]["rho"]},
                          "corrected": {"obs_null_ratio": t["obs_null_ratio"], "p_value": t["p_value"], "n_types": t["n_types"],
                                        "n_components": t["n_components"], "distance": t["distance"], "scaling": t["scaling"],
                                        "null_median": c["script14"]["null_median"],
                                        "ranking_rho": c["script14"]["ranking_comparison"]["rho"],
                                        "ranking_p": c["script14"]["ranking_comparison"]["p_value"],
                                        "per_type_residuals": c["script14"]["per_type_residuals"],
                                        "original_6_in_replication": c["script14"]["original_6_in_replication"]},
                          "replicates_p_below_0.05": bool(t["p_value"] < 0.05)},
            "within_human_control_hca_vs_tabula_sapiens": {
                "deposited": {k: dep15["comparison_a"][k] for k in ("obs_null_ratio", "p_value", "n_types", "pca_components", "distance")},
                "corrected": {k: a[k] for k in ("obs_null_ratio", "p_value", "n_types", "cell_types", "pca_components", "distance",
                                                "scaling", "null_median", "per_type_residuals")},
                "replicates_p_below_0.05": bool(a["p_value"] < 0.05)},
            "same_types_cross_species_tabula": {k: b[k] for k in ("obs_null_ratio", "p_value", "n_types", "pca_components", "distance")},
            "scripts15_own_verdict": c["script15"]["interpretation_written_by_the_script"]}
        m, w = out["step4"]["mca_x_hca"]["replicates_p_below_0.05"], out["step4"]["within_human_control_hca_vs_tabula_sapiens"]["replicates_p_below_0.05"]
        out["reading_rule"] = "PLAN.md, 'Rules common to RV8 to RV12', for MCA x HCA and for the within-human control separately"
        out["verdict"] = {"mca_x_hca": "replicates (p < 0.05)" if m else "does not replicate (p >= 0.05): a non-replication",
                          "within_human_control": "replicates (p < 0.05)" if w else "does not replicate (p >= 0.05): a non-replication",
                          "contrast_within_human_clears_its_null_where_mca_x_hca_does_not": bool(w and not m)}
    if stopped:
        out["stopped"] = {n: P[n]["stopped"] for n in stopped}
    dump_json(out, JSON_PATH)
    log(f"collect: wrote {JSON_PATH.name}; stopped: {stopped}")


if __name__ == "__main__":
    stage = sys.argv[1]
    if stage == "hca-select":
        stage_hca_select()
    elif stage == "hca-fetch":
        k, n = sys.argv[2].split("/")
        stage_hca_fetch(int(k), int(n))
    elif stage == "hca-fetch-list":
        stage_hca_fetch(0, 1, only=[int(x) for x in sys.argv[2].split(",")])
    elif stage == "hca-fetch-extra":
        stage_hca_fetch_extra(sys.argv[2:])
    elif stage == "hca-monitor":
        stage_hca_monitor()
    elif stage == "hca-fetch-all":
        stage_fetch_all("hca-fetch", int(sys.argv[2]))
    elif stage == "hca-collect":
        stage_hca_collect()
    elif stage == "mca":
        stage_mca()
    elif stage == "tabula-select":
        stage_tabula_select()
    elif stage == "tabula-fetch":
        k, n = sys.argv[2].split("/")
        stage_tabula_fetch(int(k), int(n))
    elif stage == "tabula-fetch-all":
        stage_fetch_all("tabula-fetch", int(sys.argv[2]))
    elif stage == "tabula-build":
        stage_tabula_build()
    elif stage == "compare":
        stage_compare()
    elif stage == "collect":
        stage_collect()
    else:
        raise SystemExit(f"unknown stage {stage}")
