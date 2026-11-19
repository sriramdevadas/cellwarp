"""Brief 3, RV1: does the CellHint arm contain Tabula Sapiens cells?

PLAN.md (RV1) fixes the design and the reading rule. This script reports; it reruns no comparison.

What is compared
  CellHint side  The human cells behind the manuscript's CellHint comparison. The manuscript's run
                 (scripts/33_cellhint_replication.py) saved centroids and an inventory, not cells. The
                 Gate 2 rebuild (analysis/redteam/gate2/prep4_cellhint.py) imports that script's dataset
                 list, type map, constants and QC, and reproduces the 22 deposited centroids to 4.4e-16
                 (prep4_cellhint.json), so its cells are the manuscript's cells. Their soma_joinid is the
                 suffix of the obs index of data/redteam_gate2/cellhint/cellhint_cells.h5ad, and the
                 pre-QC selection is in the per-dataset .npz files beside it.
  TS side        Every cell of the Census dataset "Tabula Sapiens - All Cells" (id 53d208b0...), read
                 from Census obs, and the primary human cells (data/redteam_gate1/ts_primary_cells.h5ad).

Design steps (PLAN.md numbering)
  1. Source datasets of the CellHint cells, and the code that implements "TS-independent subset".
  2. Collection test.   3. Donor test.   4. Cell test (soma_joinid).   5. Manuscript run against rebuild.
An addition that is not in PLAN.md is labelled "control" wherever it appears: the same donor test on
the three CellHint datasets the script excludes because they hold Tabula Sapiens cells. It shows whether
donor_id labels would reveal Tabula Sapiens cells inside a CellHint dataset. No rule reads it.

Census reads (census_version 2025-11-08): the datasets table, and obs columns soma_joinid, dataset_id,
donor_id, sex, tissue, assay for the nine CellHint datasets, the Tabula Sapiens dataset and (control)
the three excluded CellHint datasets. Nothing else is downloaded. Seed: none is needed (no sampling).

Usage (repo root):  .venv/bin/python analysis/redteam/revision/rv1_cellhint_ts_overlap.py
Output: analysis/redteam/revision/rv1_cellhint_ts_overlap.json
"""
import contextlib, importlib.util, io, json, re, sys, time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, "src")
import anndata as ad  # noqa: E402
import cellxgene_census  # noqa: E402
import tiledbsoma  # noqa: E402

HERE = Path(__file__).resolve().parent
CENSUS_VERSION = "2025-11-08"
SCRIPT33 = Path("scripts/33_cellhint_replication.py")
PREP4 = Path("analysis/redteam/gate2/prep4_cellhint.py")
INVENTORY = Path("output/validation/cellhint_replication/cellhint_inventory.json")
REPLICATION = Path("output/validation/cellhint_replication/cellhint_replication.json")
PREP4_JSON = Path("analysis/redteam/gate2/prep4_cellhint.json")
CH_DIR = Path("data/redteam_gate2/cellhint")
CH_CELLS = CH_DIR / "cellhint_cells.h5ad"
TS_PRIMARY = Path("data/redteam_gate1/ts_primary_cells.h5ad")
TS_PREFIX = "53d208b0"                       # brief 3; analysis/census_replication/census_datasets_full.csv
OBS_COLS = ["soma_joinid", "dataset_id", "donor_id", "sex", "tissue", "assay"]


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
    return mod


def norm_id(x):
    """Label normalisation for the supplementary match: case-folded, letters and digits only."""
    return re.sub(r"[^0-9a-z]", "", str(x).casefold())


def clean(o):
    """JSON-safe copy: numpy scalars to Python, NaN to None."""
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, (float, np.floating)):
        return None if np.isnan(o) else float(o)
    return o


def quote_lines(path, first, last):
    lines = Path(path).read_text().splitlines()
    return {"file": str(path), "lines": [first, last], "text": lines[first - 1:last]}


def side_summary(df, donor):
    """Cells, tissues, sex and assay of one donor_id in one obs table."""
    d = df[df["donor_id"] == donor]
    return {"cells": int(len(d)),
            "datasets": {k: int(v) for k, v in d["dataset_label"].value_counts().items() if v > 0},
            "tissue": {k: int(v) for k, v in d["tissue"].value_counts().items() if v > 0},
            "sex": {k: int(v) for k, v in d["sex"].value_counts().items() if v > 0},
            "assay": {k: int(v) for k, v in d["assay"].value_counts().items() if v > 0}}


def compatibility(side_a, side_b):
    """Machine-checkable part of 'compatible with the same individual': sex and assay. Tissue labels differ
    in granularity between submitters (for example 'rectus abdominis muscle' against 'muscle of abdomen'),
    so tissue is left to be read from the two tissue tables."""
    return {"sex_values_equal": sorted(side_a["sex"]) == sorted(side_b["sex"]),
            "assays_of_first_side_all_present_on_second": set(side_a["assay"]) <= set(side_b["assay"]),
            "tissue_labels_of_first_side_present_on_second": sorted(set(side_a["tissue"]) & set(side_b["tissue"])),
            "tissue_labels_of_first_side_absent_on_second": sorted(set(side_a["tissue"]) - set(side_b["tissue"]))}


def read_obs(census, dataset_id, label):
    t0 = time.time()
    df = census["census_data"]["homo_sapiens"].obs.read(
        value_filter=f"dataset_id == '{dataset_id}'", column_names=OBS_COLS).concat().to_pandas()
    for c in ["dataset_id", "donor_id", "sex", "tissue", "assay"]:
        df[c] = df[c].astype(str)
    df["dataset_label"] = label
    return df, round(time.time() - t0, 1)


def main():
    t_start = time.time()
    c33 = load_module("c33", SCRIPT33)
    src33 = SCRIPT33.read_text().splitlines()

    # ---- step 1a: the code that implements "TS-independent subset" -------------------------------
    used_ids = dict(c33.TS_INDEPENDENT_DATASETS)                 # tissue label -> Census dataset_id (9)
    i_excl = next(i for i, l in enumerate(src33) if l.startswith("# Excluded tissues (contain Tabula Sapiens data)"))
    excluded_ids = {}
    for l in src33[i_excl + 1:i_excl + 6]:
        m = re.match(r"#\s+(\w+):\s+([0-9a-f]{8}-[0-9a-f-]{27})\s*$", l)
        if m:
            excluded_ids[m.group(1)] = m.group(2)
    assert len(used_ids) == 9 and len(excluded_ids) == 3, (len(used_ids), len(excluded_ids))
    prep4_src = PREP4.read_text()
    code = {
        "docstring_tissue_statement": quote_lines(SCRIPT33, 11, 17),
        "dataset_list_and_exclusions": quote_lines(SCRIPT33, 106, 126),
        "ts_donor_list_for_the_scripts_own_check": quote_lines(SCRIPT33, 305, 316),
        "the_scripts_own_donor_check": quote_lines(SCRIPT33, 394, 405),
        "per_dataset_obs_filter": quote_lines(SCRIPT33, 381, 387),
        "label_written_to_the_result_file": quote_lines(SCRIPT33, 818, 823),
        "summary": ("The subset is a hard-coded list of nine Census dataset_id values (TS_INDEPENDENT_DATASETS); "
                    "each dataset is read whole with the filter dataset_id == '<id>'. Three CellHint datasets are "
                    "left out by not being in the list; the comment gives the reason. No filter on donor_id, "
                    "collection or is_primary_data is applied to the cells. The script's own donor check compares "
                    "against the donors in data/phase1/human_qc.h5ad if that file exists; it warns and skips "
                    "otherwise, and only prints and records overlaps, it removes nothing. The strings "
                    "'TS-independent subset' and ts_independent = True in cellhint_replication.json are literals."),
        "human_qc_h5ad_exists_on_this_machine": bool(Path(c33.HUMAN_QC_PATH).exists()),
    }
    inv = json.load(open(INVENTORY))
    rep = json.load(open(REPLICATION))
    p4 = json.load(open(PREP4_JSON))
    matched_types = list(rep["procrustes"]["cell_types"])
    assert matched_types == inv["shared_types"] and len(matched_types) == 15

    # ---- step 5: did the manuscript's run and the Gate 2 rebuild select different datasets? -------
    same_selection = {
        "rebuild_imports_the_scripts_dataset_list": "c33.TS_INDEPENDENT_DATASETS" in prep4_src
                                                     and 'load("c33", Path("scripts/33_cellhint_replication.py"))' in prep4_src,
        "deposited_inventory_tissues_found": inv["tissues_found"],
        "script_list_tissues": list(used_ids),
        "inventory_equals_script_list": inv["tissues_found"] == list(used_ids) == inv["tissues_requested"],
        "inventory_total_cells_per_dataset": {t: inv["tissue_stats"][t]["total_cells"] for t in used_ids},
        "rebuild_total_cells_per_dataset": {t: p4["datasets"][t]["n_obs_dataset"] for t in used_ids},
        "inventory_qc_cells_per_dataset": {t: inv["tissue_stats"][t]["qc_cells"] for t in used_ids},
        "rebuild_qc_cells_per_dataset": {t: p4["datasets"][t]["after_qc"] for t in used_ids},
        "inventory_total_computation_cells": inv["total_computation_cells"],
        "rebuild_centroid_gate": {k: p4["gate"][k] for k in ["types_identical", "n_types_rebuilt", "max_abs_diff", "tolerance", "passed"]},
    }
    same_selection["per_dataset_counts_identical"] = (
        same_selection["inventory_total_cells_per_dataset"] == same_selection["rebuild_total_cells_per_dataset"]
        and same_selection["inventory_qc_cells_per_dataset"] == same_selection["rebuild_qc_cells_per_dataset"])
    same_selection["datasets_differ"] = not (same_selection["rebuild_imports_the_scripts_dataset_list"]
                                             and same_selection["inventory_equals_script_list"]
                                             and same_selection["per_dataset_counts_identical"])

    # ---- the CellHint cells used (on disk) ---------------------------------------------------------
    a = ad.read_h5ad(CH_CELLS, backed="r")
    used = a.obs[["our_type", "donor_id", "dataset_tissue"]].copy()
    a.file.close()
    used["our_type"] = used["our_type"].astype(str)
    used["donor_id"] = used["donor_id"].astype(str)
    used["dataset_tissue"] = used["dataset_tissue"].astype(str)
    used["soma_joinid"] = [int(s.rsplit("_", 1)[1]) for s in used.index]
    assert all(s.rsplit("_", 1)[0] == t for s, t in zip(used.index, used["dataset_tissue"]))
    assert used["soma_joinid"].is_unique and len(used) == inv["total_computation_cells"]
    used["in_matched_15"] = used["our_type"].isin(matched_types)
    selected = []
    for tissue in used_ids:
        z = np.load(CH_DIR / f"{tissue}.npz", allow_pickle=True)
        selected.append(pd.DataFrame({"soma_joinid": z["soma_joinid"].astype(np.int64), "donor_id": z["donor_id"].astype(str),
                                      "our_type": z["our_type"].astype(str), "dataset_tissue": tissue}))
    selected = pd.concat(selected, ignore_index=True)
    assert set(used["soma_joinid"]) <= set(selected["soma_joinid"])

    # ---- the primary human cells (on disk) ---------------------------------------------------------
    b = ad.read_h5ad(TS_PRIMARY, backed="r")
    prim = b.obs[["soma_joinid", "dataset_id", "donor_id", "sex", "tissue", "assay"]].copy()
    b.file.close()
    for c in ["dataset_id", "donor_id", "sex", "tissue", "assay"]:
        prim[c] = prim[c].astype(str)
    prim["soma_joinid"] = prim["soma_joinid"].astype(np.int64)

    # ---- Census ------------------------------------------------------------------------------------
    timings = {}
    with cellxgene_census.open_soma(census_version=CENSUS_VERSION) as census:
        summary = census["census_info"]["summary"].read().concat().to_pandas()
        ds = census["census_info"]["datasets"].read().concat().to_pandas()
        ts_rows = ds[ds["dataset_id"].str.startswith(TS_PREFIX)]
        assert len(ts_rows) == 1
        ts_id = ts_rows["dataset_id"].iloc[0]
        ts_collection_id = ts_rows["collection_id"].iloc[0]
        obs = {}
        for tissue, did in used_ids.items():
            obs[("used", tissue)], timings[f"obs_cellhint_{tissue}"] = read_obs(census, did, f"CellHint {tissue}")
        obs[("ts", "all")], timings["obs_tabula_sapiens_all_cells"] = read_obs(census, ts_id, "Tabula Sapiens - All Cells")
        for tissue, did in excluded_ids.items():
            obs[("excluded", tissue)], timings[f"obs_cellhint_excluded_{tissue}"] = read_obs(census, did, f"CellHint {tissue} (excluded)")

    ch_all = pd.concat([obs[("used", t)] for t in used_ids], ignore_index=True)
    ts_all = obs[("ts", "all")]
    ex_all = pd.concat([obs[("excluded", t)] for t in excluded_ids], ignore_index=True)

    # ---- step 1b: dataset listing ------------------------------------------------------------------
    def ds_row(did):
        r = ds[ds["dataset_id"] == did]
        assert len(r) == 1, did
        r = r.iloc[0]
        return {"dataset_id": did, "dataset_title": r["dataset_title"], "collection_id": r["collection_id"],
                "collection_name": r["collection_name"], "collection_doi": r["collection_doi"],
                "collection_doi_label": r["collection_doi_label"], "dataset_version_id": r["dataset_version_id"],
                "citation": r["citation"], "dataset_total_cell_count": int(r["dataset_total_cell_count"])}

    listing = []
    for tissue, did in used_ids.items():
        row = ds_row(did)
        o = obs[("used", tissue)]
        u = used[used["dataset_tissue"] == tissue]
        row.update({
            "script_label": tissue,
            "cells_in_dataset_census_obs": int(len(o)),
            "donors_in_dataset_census_obs": int(o["donor_id"].nunique()),
            "cells_selected_before_qc": int((selected["dataset_tissue"] == tissue).sum()),
            "cells_used_after_qc": int(len(u)),
            "cells_used_in_the_15_matched_types": int(u["in_matched_15"].sum()),
            "donors_among_cells_used": int(u["donor_id"].nunique()),
            "soma_joinid_range_of_dataset": [int(o["soma_joinid"].min()), int(o["soma_joinid"].max())],
            "soma_joinid_range_is_one_contiguous_block": bool(int(o["soma_joinid"].max()) - int(o["soma_joinid"].min()) + 1 == len(o)),
            "in_tabula_sapiens_collection": bool(row["collection_id"] == ts_collection_id),
        })
        listing.append(row)

    # consistency of the on-disk cells with Census obs
    j = used.merge(ch_all[["soma_joinid", "dataset_id", "donor_id", "sex", "tissue", "assay"]], on="soma_joinid",
                   how="left", suffixes=("", "_census"), validate="one_to_one")
    id_of = {t: d for t, d in used_ids.items()}
    consistency = {
        "used_cells": int(len(used)), "used_cells_found_in_census_obs_of_the_nine": int(j["dataset_id"].notna().sum()),
        "donor_id_on_disk_equals_census": bool((j["donor_id"] == j["donor_id_census"]).all()),
        "dataset_on_disk_equals_census": bool((j["dataset_tissue"].map(id_of) == j["dataset_id"]).all()),
        "primary_cells": int(len(prim)),
        "primary_cells_found_in_ts_all_cells_obs": int(prim["soma_joinid"].isin(ts_all["soma_joinid"]).sum()),
        "primary_cells_dataset_ids": {k: int(v) for k, v in prim["dataset_id"].value_counts().items()},
    }
    assert consistency["used_cells_found_in_census_obs_of_the_nine"] == len(used)
    used_census = j.rename(columns={"dataset_tissue": "tissue_label"})
    used_census = used_census.assign(dataset_label="CellHint " + used_census["tissue_label"])
    used_census = used_census[["soma_joinid", "dataset_label", "our_type", "in_matched_15", "donor_id", "sex", "tissue", "assay"]]

    # ---- step 2: collection test -------------------------------------------------------------------
    ts_coll = ds[ds["collection_id"] == ts_collection_id]
    collection_test = {
        "tabula_sapiens_dataset": ds_row(ts_id),
        "tabula_sapiens_collection_id": ts_collection_id,
        "tabula_sapiens_collection_name": ts_rows["collection_name"].iloc[0],
        "n_datasets_in_tabula_sapiens_collection": int(len(ts_coll)),
        "datasets_in_tabula_sapiens_collection": [
            {"dataset_id": r.dataset_id, "dataset_title": r.dataset_title, "dataset_total_cell_count": int(r.dataset_total_cell_count)}
            for r in ts_coll.sort_values("dataset_title").itertuples()],
        "cellhint_collection_ids_of_the_nine": sorted({r["collection_id"] for r in listing}),
        "cellhint_collection_names_of_the_nine": sorted({r["collection_name"] for r in listing}),
        "cellhint_datasets_in_tabula_sapiens_collection": [r["dataset_id"] for r in listing if r["in_tabula_sapiens_collection"]],
        "n_cellhint_datasets_in_tabula_sapiens_collection": int(sum(r["in_tabula_sapiens_collection"] for r in listing)),
        "any_dataset_id_shared_between_the_nine_and_the_ts_collection": bool(set(used_ids.values()) & set(ts_coll["dataset_id"])),
    }

    # ---- step 3: donor test ------------------------------------------------------------------------
    ts_donors = set(ts_all["donor_id"])
    prim_donors = set(prim["donor_id"])
    ch_sets = {
        "A_cells_used_in_the_15_matched_types": set(used.loc[used["in_matched_15"], "donor_id"]),
        "B_cells_used_after_qc_all_22_types": set(used["donor_id"]),
        "C_cells_selected_before_qc": set(selected["donor_id"]),
        "D_every_cell_of_the_nine_datasets": set(ch_all["donor_id"]),
    }
    n_cells = {"A_cells_used_in_the_15_matched_types": int(used["in_matched_15"].sum()), "B_cells_used_after_qc_all_22_types": int(len(used)),
               "C_cells_selected_before_qc": int(len(selected)), "D_every_cell_of_the_nine_datasets": int(len(ch_all))}
    ts_norm = {}
    for d in ts_donors:
        ts_norm.setdefault(norm_id(d), []).append(d)
    donor_levels = {}
    for name, s in ch_sets.items():
        norm_hits = sorted({d for d in s if norm_id(d) in ts_norm and d not in ts_donors})
        donor_levels[name] = {
            "cellhint_cells": n_cells[name], "cellhint_distinct_donor_id": int(len(s)),
            "shared_with_ts_all_cells_dataset": sorted(s & ts_donors), "n_shared_with_ts_all_cells_dataset": int(len(s & ts_donors)),
            "shared_with_ts_primary_cells": sorted(s & prim_donors), "n_shared_with_ts_primary_cells": int(len(s & prim_donors)),
            "extra_matches_after_label_normalisation": [{"cellhint": d, "tabula_sapiens": ts_norm[norm_id(d)]} for d in norm_hits],
        }
    shared_used = sorted(ch_sets["B_cells_used_after_qc_all_22_types"] & ts_donors)
    shared_any = sorted(ch_sets["D_every_cell_of_the_nine_datasets"] & ts_donors)
    shared_detail = {}
    for d in shared_any:
        shared_detail[d] = {"cellhint_cells_used": side_summary(used_census, d), "cellhint_whole_datasets": side_summary(ch_all, d),
                            "tabula_sapiens_all_cells": side_summary(ts_all, d),
                            "tabula_sapiens_primary_cells": side_summary(prim.assign(dataset_label="primary cells"), d)}
        shared_detail[d]["compatibility_cellhint_vs_ts"] = compatibility(shared_detail[d]["cellhint_whole_datasets"],
                                                                        shared_detail[d]["tabula_sapiens_all_cells"])
    donor_test = {
        "definition": ("exact string equality of donor_id; the PLAN test is the cells used (level B; level A is its subset "
                       "that enters the 15-type comparison) against every cell of the Tabula Sapiens dataset"),
        "tabula_sapiens_all_cells": {"cells": int(len(ts_all)), "distinct_donor_id": int(len(ts_donors)), "donor_ids": sorted(ts_donors),
                                     "sex_by_donor": {d: sorted(set(g)) for d, g in ts_all.groupby("donor_id")["sex"]},
                                     "cells_by_donor": {d: int(n) for d, n in ts_all["donor_id"].value_counts().sort_index().items()},
                                     "assay_counts": {k: int(v) for k, v in ts_all["assay"].value_counts().items()}},
        "tabula_sapiens_primary_cells": {"cells": int(len(prim)), "distinct_donor_id": int(len(prim_donors)), "donor_ids": sorted(prim_donors),
                                         "all_in_ts_all_cells_donors": bool(prim_donors <= ts_donors)},
        "cellhint_levels": donor_levels,
        "cellhint_donor_ids_of_cells_used": sorted(ch_sets["B_cells_used_after_qc_all_22_types"]),
        "cellhint_donor_ids_of_the_nine_datasets": sorted(ch_sets["D_every_cell_of_the_nine_datasets"]),
        "shared_donor_ids_cells_used_vs_ts_dataset": shared_used,
        "shared_donor_ids_whole_nine_datasets_vs_ts_dataset": shared_any,
        "per_shared_id": shared_detail,
    }

    # ---- step 4: cell test -------------------------------------------------------------------------
    ts_j = set(ts_all["soma_joinid"].astype(np.int64))
    cell_test = {
        "soma_joinid_recoverable_for_the_cells_used": True,
        "how_recovered": "suffix of the obs index of cellhint_cells.h5ad (prep4_cellhint.py writes '<tissue>_<soma_joinid>'); checked against Census obs",
        "cells_used": int(len(used)), "ts_all_cells_soma_joinid": int(len(ts_j)),
        "shared_soma_joinid_cells_used_vs_ts_dataset": int(len(set(used["soma_joinid"]) & ts_j)),
        "shared_soma_joinid_selected_before_qc_vs_ts_dataset": int(len(set(selected["soma_joinid"]) & ts_j)),
        "shared_soma_joinid_whole_nine_datasets_vs_ts_dataset": int(len(set(ch_all["soma_joinid"].astype(np.int64)) & ts_j)),
        "shared_soma_joinid_cells_used_vs_primary_cells": int(len(set(used["soma_joinid"]) & set(prim["soma_joinid"]))),
        "ts_all_cells_soma_joinid_range": [int(ts_all["soma_joinid"].min()), int(ts_all["soma_joinid"].max())],
        "ts_range_is_one_contiguous_block": bool(int(ts_all["soma_joinid"].max()) - int(ts_all["soma_joinid"].min()) + 1 == len(ts_all)),
        "limit_of_this_test": ("soma_joinid is the row number of the Census obs table and every row carries one dataset_id, so "
                               "the rows of two different datasets cannot share a soma_joinid. Each dataset read here is one "
                               "contiguous block of soma_joinid. The intersection is therefore empty by construction; it shows "
                               "that no Census row is counted on both sides, not that no biological cell was deposited twice."),
    }

    # ---- control (not in PLAN.md): the three excluded CellHint datasets ------------------------------
    control = {"note": "addition to PLAN.md, read by no rule: the donor test on the three datasets the script excludes", "datasets": {}}
    for tissue, did in excluded_ids.items():
        o = obs[("excluded", tissue)]
        s = set(o["donor_id"])
        hit = sorted(s & ts_donors)
        norm_hits = sorted({d for d in s if norm_id(d) in ts_norm and d not in ts_donors})
        control["datasets"][tissue] = {
            **ds_row(did), "cells": int(len(o)), "distinct_donor_id": int(len(s)), "donor_ids": sorted(s),
            "in_tabula_sapiens_collection": bool(ds_row(did)["collection_id"] == ts_collection_id),
            "shared_with_ts_all_cells_dataset": hit, "n_shared": int(len(hit)),
            "cells_of_shared_donors_in_this_dataset": int(o["donor_id"].isin(hit).sum()),
            "extra_matches_after_label_normalisation": [{"cellhint": d, "tabula_sapiens": ts_norm[norm_id(d)]} for d in norm_hits],
            "per_shared_id": {d: {"cellhint_excluded_dataset": side_summary(o, d), "tabula_sapiens_all_cells": side_summary(ts_all, d)} for d in hit},
        }
        for d, s in control["datasets"][tissue]["per_shared_id"].items():
            s["compatibility_cellhint_vs_ts"] = compatibility(s["cellhint_excluded_dataset"], s["tabula_sapiens_all_cells"])
    control["shared_donor_ids_any_excluded_dataset"] = sorted(set(ex_all["donor_id"]) & ts_donors)
    pairs = [s["compatibility_cellhint_vs_ts"] for v in control["datasets"].values() for s in v["per_shared_id"].values()]
    control["n_donor_dataset_pairs"] = len(pairs)
    control["n_pairs_sex_values_equal"] = int(sum(p["sex_values_equal"] for p in pairs))
    control["n_pairs_cellhint_assays_all_present_in_ts"] = int(sum(p["assays_of_first_side_all_present_on_second"] for p in pairs))

    # ---- reading-rule inputs -------------------------------------------------------------------------
    any_collection = collection_test["n_cellhint_datasets_in_tabula_sapiens_collection"] > 0
    any_cell = cell_test["shared_soma_joinid_cells_used_vs_ts_dataset"] > 0
    rule_inputs = {
        "any_source_dataset_in_tabula_sapiens_collection": bool(any_collection),
        "n_shared_donor_id_cells_used_vs_ts_dataset": int(len(shared_used)),
        "n_shared_donor_id_whole_nine_datasets_vs_ts_dataset": int(len(shared_any)),
        "n_shared_soma_joinid_cells_used_vs_ts_dataset": int(cell_test["shared_soma_joinid_cells_used_vs_ts_dataset"]),
        "branch": ("no dataset in the Tabula Sapiens collection, no shared donor_id, no shared soma_joinid"
                   if not (any_collection or any_cell or shared_used) else
                   "overlap or shared donor_id found: see per_shared_id; compatibility of sex, tissue and assay is read from it"),
    }

    out = {
        "test": "RV1", "plan": "analysis/redteam/revision/PLAN.md, section RV1",
        "census": {"census_version": CENSUS_VERSION, "summary": {r.label: r.value for r in summary.itertuples()},
                   "cellxgene_census": cellxgene_census.__version__, "tiledbsoma": tiledbsoma.__version__,
                   "obs_columns_read": OBS_COLS, "obs_read_seconds": timings},
        "step1_code_that_implements_ts_independent_subset": code,
        "step1_source_datasets": listing,
        "step1_deposited_inventory_field_ts_donor_overlaps": inv["ts_donor_overlaps"],
        "step1_matched_types": matched_types,
        "consistency_of_on_disk_cells_with_census": consistency,
        "step2_collection_test": collection_test,
        "step3_donor_test": donor_test,
        "step4_cell_test": cell_test,
        "step5_manuscript_run_vs_gate2_rebuild": same_selection,
        "control_excluded_datasets": control,
        "reading_rule_inputs": rule_inputs,
        "runtime_sec": round(time.time() - t_start, 1),
    }
    out = clean(out)
    with open(HERE / "rv1_cellhint_ts_overlap.json", "w") as f:
        json.dump(out, f, indent=1, allow_nan=False)

    print(json.dumps({"collection_test": {k: collection_test[k] for k in ["n_datasets_in_tabula_sapiens_collection", "cellhint_collection_ids_of_the_nine",
                                                                         "n_cellhint_datasets_in_tabula_sapiens_collection"]},
                      "donor_test": {"ts_all_cells": [donor_test["tabula_sapiens_all_cells"]["cells"], donor_test["tabula_sapiens_all_cells"]["distinct_donor_id"]],
                                     "levels": {k: {kk: v[kk] for kk in ["cellhint_cells", "cellhint_distinct_donor_id", "n_shared_with_ts_all_cells_dataset",
                                                                        "n_shared_with_ts_primary_cells", "extra_matches_after_label_normalisation"]}
                                                for k, v in donor_levels.items()}},
                      "cell_test": {k: v for k, v in cell_test.items() if k.startswith("shared_")},
                      "control": {t: {k: v[k] for k in ["cells", "distinct_donor_id", "n_shared", "shared_with_ts_all_cells_dataset",
                                                        "cells_of_shared_donors_in_this_dataset"]} for t, v in control["datasets"].items()},
                      "control_pairs": {k: control[k] for k in ["n_donor_dataset_pairs", "n_pairs_sex_values_equal",
                                                                "n_pairs_cellhint_assays_all_present_in_ts"]},
                      "control_tissue_labels": {f"{t}/{d}": {"shared": s["compatibility_cellhint_vs_ts"]["tissue_labels_of_first_side_present_on_second"],
                                                             "cellhint_only": s["compatibility_cellhint_vs_ts"]["tissue_labels_of_first_side_absent_on_second"]}
                                                for t, v in control["datasets"].items() for d, s in v["per_shared_id"].items()},
                      "step5": {k: same_selection[k] for k in ["rebuild_imports_the_scripts_dataset_list", "inventory_equals_script_list",
                                                               "per_dataset_counts_identical", "datasets_differ"]},
                      "consistency": consistency, "rule_inputs": rule_inputs, "runtime_sec": out["runtime_sec"]}, indent=1))


if __name__ == "__main__":
    main()
