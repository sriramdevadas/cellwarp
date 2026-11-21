#!/usr/bin/env python3
"""
L5(a): do the fifteen pan-Census datasets share anything with the two primary atlases? (PLAN.md, "Brief 7")

For each of the fifteen files of data/replication/pan_census_manifest.csv this lookup gives: dataset title and
id; collection name, id and DOI; species; cells in the file; cells used in the corrected RV10 run; the donor
identifiers and the disease values of the used cells; and the filters the deposited script applies when it
chooses cells. It then tests the two conditions of the reading rule: whether any of the fifteen datasets belongs
to the Tabula Sapiens or Tabula Muris Senis collection, and whether any donor identifier of the used cells occurs
among the donors of the primary cells.

Sources
  - data/replication/pan_census_manifest.csv (tracked).
  - The fifteen h5ad files RV10 downloaded (data/revision/rv10/h5ad/): obs tables only; no expression is read.
  - The rows RV10 selected with the deposited selection (data/revision/rv10/selection/all_15__<id>__rows.npy and
    __types.npy; rv10_pan_census_rebuild.py, stage_select, a line-by-line mirror of
    analysis/census_replication/02_run_replication.py lines 72-156). The used cells are the selected rows whose
    type is one of the 22 types of the run (the cells of "pancreatic acinar cell" are dropped by the script's
    200-cell filter, line 271-275).
  - Census 2025-11-08 (network): the datasets table, and donor_id of every cell of the datasets of the two
    Tabula collections (obs only).
  - CELLxGENE Discover collection records (network, fetched with curl into data/revision/l5/curation/; the
    command is in COMMANDS_brief7.log): the 15 collections of the manifest and the two Tabula collections.
  - The primary cells: analysis/redteam/revision/l3a_primary_cells_by_type_donor.csv (tracked; brief 3, L3a),
    checked here against the obs tables of the Gate 1 rebuild (data/redteam_gate1/).

Run:  .venv/bin/python analysis/redteam/revision/l5a_pan_census_datasets.py   (from the repository root)
Output (all under analysis/redteam/revision/):
  l5a_pan_census_datasets.csv   one row per dataset (the table the brief asks for)
  l5a_pan_census_donors.csv     one row per dataset, donor and disease value among the used cells
  l5a_pan_census_datasets.json  the checks and the reading rule's inputs
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
REV = ROOT / "analysis" / "redteam" / "revision"
H5AD = ROOT / "data/revision/rv10/h5ad"
SEL = ROOT / "data/revision/rv10/selection"
CUR = ROOT / "data/revision/l5/curation"
WORK = ROOT / "data/revision/l5"
MANIFEST = ROOT / "data/replication/pan_census_manifest.csv"
J_RV10 = REV / "rv10_pan_census_rebuild.json"
L3A = REV / "l3a_primary_cells_by_type_donor.csv"
DEP02 = ROOT / "analysis/census_replication/02_run_replication.py"
CENSUS_VERSION = "2025-11-08"
TS_COLLECTION = "e5f58829-1a66-40b5-a624-9046778e74f5"
TMS_COLLECTION = "0b9d8a04-bb9d-44da-aa27-705bb65b54eb"
CONTEXT_COLS = ["development_stage", "tissue", "tissue_type", "assay", "sex"]


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def counts_str(series, limit=None):
    vc = series.astype(str).value_counts()
    items = [f"{k} ({v:,})" for k, v in vc.items()]
    if limit is not None and len(items) > limit:
        items = items[:limit] + [f"... {len(vc) - limit} more"]
    return "; ".join(items)


def main():
    t0 = time.time()
    import anndata as ad
    import cellxgene_census

    spec = importlib.util.spec_from_file_location("dep02", DEP02)
    dep02 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dep02)                       # constants only are used: file lists, target types, limits
    manifest = pd.read_csv(MANIFEST).set_index("dataset_id")
    rv10 = json.load(open(J_RV10))
    final_types = rv10["step3_corrected"]["cell_types"]
    used_per_file = rv10["step3_corrected"]["cells_per_file_after_the_shared_type_filter_by_file_prefix"]
    step1 = {r["file"][:-5]: r for r in rv10["step1_files_by_content"]}
    assert len(final_types) == 22 and len(manifest) == 15

    # ---- the used cells of each file (obs only)
    rows_out, donors_long, used_obs = [], [], {}
    for species, files in (("mouse", dep02.MOUSE_FILES), ("human", dep02.HUMAN_FILES)):
        for order, fname in enumerate(files, 1):
            ds = fname[:-5]
            a = ad.read_h5ad(H5AD / fname, backed="r")
            obs = a.obs
            n_obs = int(a.n_obs)
            uns_title = str(a.uns.get("title", ""))
            uns_organism = str(a.uns.get("organism", "")) if "organism" in a.uns else ""
            mask = obs["cell_type"].isin(dep02.TARGET_TYPES).to_numpy()                      # 02 line 88
            mask &= (obs["is_primary_data"] == True).to_numpy()                              # noqa: E712  line 90
            mask &= (obs["disease"] == "normal").to_numpy()                                  # line 92
            sel_rows = np.load(SEL / f"all_15__{ds}__rows.npy")
            sel_types = np.load(SEL / f"all_15__{ds}__types.npy")
            keep = np.isin(sel_types, final_types)
            rows = sel_rows[keep]
            have = [c for c in CONTEXT_COLS if c in obs.columns]
            u = obs.iloc[rows][["cell_type", "is_primary_data", "disease", "donor_id"] + have].copy()
            for c in CONTEXT_COLS:
                if c not in u.columns:
                    u[c] = "not recorded in the file"
            for c in u.columns:
                if c != "is_primary_data":
                    u[c] = u[c].astype(str)
            # checks against RV10 and against the script's filters
            assert len(u) == used_per_file[species][ds[:8]], (ds, len(u))
            assert (u["cell_type"].to_numpy() == sel_types[keep]).all()
            assert mask[sel_rows].all()
            file_disease = obs["disease"].astype(str).value_counts()
            file_primary = obs["is_primary_data"].astype(bool)
            m = manifest.loc[ds]
            assert m["species"] == {"mouse": "Mus musculus", "human": "Homo sapiens"}[species]
            donor_counts = u["donor_id"].value_counts()
            rows_out.append({
                "read_order": f"{species} {order}", "species": m["species"],
                "dataset_id": ds, "dataset_title": m["dataset_title"], "dataset_version_id": m["dataset_version_id"],
                "collection_id": m["collection_id"], "collection_name": m["collection_name"],
                "collection_doi": m["collection_doi"],
                "cells_in_file": n_obs, "cells_in_manifest": int(m["dataset_total_cell_count"]),
                "cells_passing_the_script_filters": int(mask.sum()),
                "cells_selected": int(len(sel_rows)),
                "cells_used_in_corrected_run": int(len(u)),
                "types_used": int(u["cell_type"].nunique()),
                "types_used_with_cells": counts_str(u["cell_type"]),
                "donors_among_used_cells": int(u["donor_id"].nunique()),
                "donor_ids_of_used_cells": "; ".join(sorted(donor_counts.index)),
                "disease_values_of_used_cells": counts_str(u["disease"]),
                "used_cells_not_normal": int((u["disease"] != "normal").sum()),
                "development_stage_of_used_cells": counts_str(u["development_stage"]),
                "tissue_of_used_cells": counts_str(u["tissue"]),
                "tissue_type_of_used_cells": counts_str(u["tissue_type"]),
                "assay_of_used_cells": counts_str(u["assay"]),
                "sex_of_used_cells": counts_str(u["sex"]),
                "disease_values_in_the_whole_file": "; ".join(f"{k} ({v:,})" for k, v in file_disease.items()),
                "cells_of_the_file_not_primary_data": int((~file_primary).sum()),
                "h5ad_title": uns_title, "h5ad_organism": uns_organism,
                "h5ad_title_equals_manifest_title": bool(uns_title == m["dataset_title"]),
            })
            g = u.groupby(["donor_id", "disease"], observed=True).size().reset_index(name="used_cells")
            for _, r in g.iterrows():
                donors_long.append({"read_order": f"{species} {order}", "species": m["species"], "dataset_id": ds,
                                    "dataset_title": m["dataset_title"], "donor_id": r["donor_id"],
                                    "disease": r["disease"], "used_cells": int(r["used_cells"])})
            used_obs[ds] = u.assign(dataset_id=ds, species=species)
            a.file.close()
            print(f"{species} {order} {ds[:8]}: {n_obs:,} cells in file, {int(mask.sum()):,} pass the filters, "
                  f"{len(sel_rows):,} selected, {len(u):,} used, {u['donor_id'].nunique()} donors", flush=True)
    table = pd.DataFrame(rows_out)
    donors = pd.DataFrame(donors_long)
    allu = pd.concat(used_obs.values(), ignore_index=True)
    assert int((allu["species"] == "human").sum()) == rv10["step3_corrected"]["human_cells"] == 41857
    assert int((allu["species"] == "mouse").sum()) == rv10["step3_corrected"]["mouse_cells"] == 41226

    # ---- Census 2025-11-08: the datasets table, and the donors of the two Tabula collections
    with cellxgene_census.open_soma(census_version=CENSUS_VERSION) as census:
        dtab = census["census_info"]["datasets"].read().concat().to_pandas()
        tab_ds = {"Tabula Sapiens": dtab[dtab["collection_id"] == TS_COLLECTION],
                  "Tabula Muris Senis": dtab[dtab["collection_id"] == TMS_COLLECTION]}
        tabula_donors = {}
        for name, organism in (("Tabula Sapiens", "Homo sapiens"), ("Tabula Muris Senis", "Mus musculus")):
            ids = tab_ds[name]["dataset_id"].tolist()
            flt = "dataset_id in [" + ", ".join(f"'{i}'" for i in ids) + "]"
            o = cellxgene_census.get_obs(census, organism, value_filter=flt, column_names=["donor_id", "dataset_id"])
            tabula_donors[name] = {"datasets": len(ids), "cells_in_census": int(len(o)),
                                   "donor_ids": sorted(o["donor_id"].astype(str).unique().tolist())}
            print(f"Census: {name}: {len(ids)} datasets, {len(o):,} obs rows, {len(tabula_donors[name]['donor_ids'])} donor ids",
                  flush=True)
    dtab.to_csv(WORK / "census_2025-11-08_datasets_table.csv", index=False)
    d15 = dtab.set_index("dataset_id").reindex(manifest.index)
    census_check = {
        "all_15_in_the_datasets_table": bool(d15["collection_id"].notna().all()),
        "collection_id_equals_manifest": bool((d15["collection_id"] == manifest["collection_id"]).all()),
        "collection_name_equals_manifest": bool((d15["collection_name"] == manifest["collection_name"]).all()),
        "collection_doi_equals_manifest": bool((d15["collection_doi"] == manifest["collection_doi"]).all()),
        "dataset_title_equals_manifest": bool((d15["dataset_title"] == manifest["dataset_title"]).all()),
        "dataset_version_id_equals_manifest": bool((d15["dataset_version_id"] == manifest["dataset_version_id"]).all()),
        "dataset_total_cell_count_equals_manifest": bool((d15["dataset_total_cell_count"] == manifest["dataset_total_cell_count"]).all()),
        "tabula_sapiens_collection": {"collection_id": TS_COLLECTION, "datasets": int(len(tab_ds["Tabula Sapiens"])),
                                      "collection_names": sorted(tab_ds["Tabula Sapiens"]["collection_name"].unique().tolist())},
        "tabula_muris_senis_collection": {"collection_id": TMS_COLLECTION, "datasets": int(len(tab_ds["Tabula Muris Senis"])),
                                          "collection_names": sorted(tab_ds["Tabula Muris Senis"]["collection_name"].unique().tolist())},
        "datasets_of_the_15_in_a_tabula_collection": sorted(
            set(manifest.index) & (set(tab_ds["Tabula Sapiens"]["dataset_id"]) | set(tab_ds["Tabula Muris Senis"]["dataset_id"]))),
        "collections_of_the_15_that_are_a_tabula_collection": sorted(
            set(manifest["collection_id"]) & {TS_COLLECTION, TMS_COLLECTION}),
        "collections_in_the_table_whose_name_contains_tabula": sorted(
            dtab.loc[dtab["collection_name"].str.contains("tabula", case=False, na=False), "collection_name"].unique().tolist()),
    }

    # ---- Discover collection records (as fetched today)
    discover = {}
    for cid in list(dict.fromkeys(manifest["collection_id"])) + [TS_COLLECTION, TMS_COLLECTION]:
        rec = json.load(open(CUR / f"collection_{cid}.json"))
        discover[cid] = {"name": rec.get("name"), "doi": rec.get("doi"), "visibility": rec.get("visibility"),
                         "revised_at": rec.get("revised_at"), "published_at": rec.get("published_at"),
                         "consortia": rec.get("consortia"),
                         "dataset_ids": [d.get("dataset_id") for d in rec.get("datasets", [])],
                         "dataset_titles": {d.get("dataset_id"): d.get("title") for d in rec.get("datasets", [])},
                         "citation": (rec.get("publisher_metadata") or {}).get("journal"),
                         "record_sha256": sha256_file(CUR / f"collection_{cid}.json")}
    tabula_ids_now = set(discover[TS_COLLECTION]["dataset_ids"]) | set(discover[TMS_COLLECTION]["dataset_ids"])
    discover_check = {
        "records": 17,
        "name_equals_manifest": {cid: bool(discover[cid]["name"] == nm)
                                 for cid, nm in zip(manifest["collection_id"], manifest["collection_name"])},
        "doi_equals_manifest": {cid: bool(str(discover[cid]["doi"]) == str(doi))
                                for cid, doi in zip(manifest["collection_id"], manifest["collection_doi"])},
        "each_of_the_15_datasets_is_listed_in_its_collection_today": {
            ds: bool(ds in discover[cid]["dataset_ids"]) for ds, cid in zip(manifest.index, manifest["collection_id"])},
        "datasets_per_collection_today": {cid: len(discover[cid]["dataset_ids"]) for cid in discover},
        "datasets_of_the_15_listed_in_a_tabula_collection_today": sorted(set(manifest.index) & tabula_ids_now),
        "tabula_sapiens": {k: discover[TS_COLLECTION][k] for k in ("name", "doi", "consortia", "revised_at")},
        "tabula_muris_senis": {k: discover[TMS_COLLECTION][k] for k in ("name", "doi", "consortia", "revised_at")},
        "doi_today_where_it_differs_from_the_manifest": {
            cid: {"manifest": str(doi), "discover_today": str(discover[cid]["doi"])}
            for cid, doi in zip(manifest["collection_id"], manifest["collection_doi"]) if str(discover[cid]["doi"]) != str(doi)},
    }

    # ---- donors of the primary cells
    l3a = pd.read_csv(L3A)
    prim = {sp: sorted(l3a.loc[l3a["species"] == sp, "donor_id"].astype(str).unique().tolist()) for sp in ("human", "mouse")}
    gate1 = {}
    for sp, p in (("human", ROOT / "data/redteam_gate1/ts_primary_obs_selected.csv"),
                  ("mouse", ROOT / "data/redteam_gate1/tms/tms_primary_obs_selected.csv")):
        if p.exists():
            o = pd.read_csv(p, usecols=["donor_id"])
            gate1[sp] = {"cells": int(len(o)), "donors": sorted(o["donor_id"].astype(str).unique().tolist())}
    primary_check = {sp: {"donors_in_l3a": len(prim[sp]),
                          "gate1_obs_table_on_disk": bool(sp in gate1),
                          "gate1_cells": gate1.get(sp, {}).get("cells"),
                          "same_donor_set_as_the_gate1_obs_table": (prim[sp] == gate1[sp]["donors"]) if sp in gate1 else None}
                     for sp in ("human", "mouse")}

    used_donors = {sp: sorted(allu.loc[allu["species"] == sp, "donor_id"].unique().tolist()) for sp in ("human", "mouse")}
    overlap = {
        "human_used_donors_among_primary_human_donors": sorted(set(used_donors["human"]) & set(prim["human"])),
        "mouse_used_donors_among_primary_mouse_donors": sorted(set(used_donors["mouse"]) & set(prim["mouse"])),
        "any_used_donor_among_any_primary_donor_either_species": sorted(
            (set(used_donors["human"]) | set(used_donors["mouse"])) & (set(prim["human"]) | set(prim["mouse"]))),
        "human_used_donors_among_all_tabula_sapiens_donors_in_census": sorted(
            set(used_donors["human"]) & set(tabula_donors["Tabula Sapiens"]["donor_ids"])),
        "mouse_used_donors_among_all_tabula_muris_senis_donors_in_census": sorted(
            set(used_donors["mouse"]) & set(tabula_donors["Tabula Muris Senis"]["donor_ids"])),
        "any_used_donor_among_any_tabula_donor_in_census_either_species": sorted(
            (set(used_donors["human"]) | set(used_donors["mouse"]))
            & (set(tabula_donors["Tabula Sapiens"]["donor_ids"]) | set(tabula_donors["Tabula Muris Senis"]["donor_ids"]))),
        "primary_donors_all_among_the_tabula_donors_in_census": {
            "human": bool(set(prim["human"]) <= set(tabula_donors["Tabula Sapiens"]["donor_ids"])),
            "mouse": bool(set(prim["mouse"]) <= set(tabula_donors["Tabula Muris Senis"]["donor_ids"]))},
    }
    table["in_tabula_sapiens_or_tabula_muris_senis_collection"] = [
        "yes" if (cid in (TS_COLLECTION, TMS_COLLECTION) or ds in tabula_ids_now
                  or ds in census_check["datasets_of_the_15_in_a_tabula_collection"]) else "no"
        for ds, cid in zip(table["dataset_id"], table["collection_id"])]
    shared_all = set(overlap["any_used_donor_among_any_primary_donor_either_species"])
    table["donor_ids_shared_with_the_primary_cells"] = [
        "; ".join(sorted(set(s.split("; ")) & shared_all)) or "none" for s in table["donor_ids_of_used_cells"]]
    filters = ("cell_type among the script's 23 target types; is_primary_data == True; disease == 'normal'; then at "
               "most 2,000 cells per type and species, taken file by file in the script's order (a random draw, "
               "seed 42, when a file offers more than is still needed); types with fewer than 200 cells in either "
               "species are dropped (pancreatic acinar cell). No filter on development stage, tissue, assay or sex.")
    table["filters_applied_by_the_deposited_script"] = filters
    table["collection_doi_in_discover_today"] = [str(discover[cid]["doi"]) for cid in table["collection_id"]]

    disease = {}
    for sp in ("human", "mouse"):
        s = allu.loc[allu["species"] == sp, "disease"]
        disease[sp] = {"used_cells": int(len(s)), "values": {k: int(v) for k, v in s.value_counts().items()},
                       "not_normal": int((s != "normal").sum()), "share_not_normal": float((s != "normal").mean())}
    context = {sp: {c: {k: int(v) for k, v in allu.loc[allu["species"] == sp, c].value_counts().items()}
                    for c in CONTEXT_COLS} for sp in ("human", "mouse")}
    prenatal_words = ("embryonic", "fetal", "post-fertilization", "Carnegie", "Theiler", "organogenesis", "prenatal",
                      "gastrula", "blastula", "neurula")
    stage_groups = {}
    for sp in ("human", "mouse"):
        st = allu.loc[allu["species"] == sp, "development_stage"]
        pre = st.str.contains("|".join(prenatal_words), case=False, regex=True)
        stage_groups[sp] = {"used_cells": int(len(st)), "prenatal_by_the_stage_label": int(pre.sum()),
                            "share": float(pre.mean()),
                            "labels_counted_as_prenatal": sorted(st[pre].unique().tolist()),
                            "labels_not_counted_as_prenatal": sorted(st[~pre].unique().tolist())}

    no_dataset = (not census_check["datasets_of_the_15_in_a_tabula_collection"]
                  and not census_check["collections_of_the_15_that_are_a_tabula_collection"]
                  and not discover_check["datasets_of_the_15_listed_in_a_tabula_collection_today"])
    no_donor = not overlap["any_used_donor_among_any_primary_donor_either_species"]
    any_disease = any(d["not_normal"] > 0 for d in disease.values())
    out = {
        "lookup": "L5(a)",
        "script": "analysis/redteam/revision/l5a_pan_census_datasets.py",
        "date": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "census_version": CENSUS_VERSION,
        "deposited_script": {"path": "analysis/census_replication/02_run_replication.py", "sha256": sha256_file(DEP02),
                             "filters": filters, "target_types": len(dep02.TARGET_TYPES),
                             "max_cells_per_type": dep02.MAX_CELLS, "min_cells_per_type": dep02.MIN_CELLS},
        "used_cells": {"human": int((allu["species"] == "human").sum()), "mouse": int((allu["species"] == "mouse").sum()),
                       "types": 22, "equal_to_rv10": True},
        "datasets": {"human": int((table["species"] == "Homo sapiens").sum()), "mouse": int((table["species"] == "Mus musculus").sum()),
                     "distinct_collections": int(table["collection_id"].nunique())},
        "donors_among_used_cells": {
            sp: {"distinct_donor_id_values": len(used_donors[sp]),
                 "dataset_donor_pairs": int(allu.loc[allu["species"] == sp, ["dataset_id", "donor_id"]].drop_duplicates().shape[0]),
                 "donor_ids": used_donors[sp]} for sp in ("human", "mouse")},
        "donors_of_the_primary_cells": {"human": prim["human"], "mouse": prim["mouse"], "check": primary_check},
        "donors_of_the_tabula_collections_in_census": tabula_donors,
        "census_datasets_table_check": census_check,
        "discover_collection_records_check": discover_check,
        "donor_overlap": overlap,
        "disease_of_used_cells": disease,
        "context_of_used_cells_no_rule_reads_it": context,
        "development_stage_of_used_cells_no_rule_reads_it": stage_groups,
        "reading_rule": {
            "none_of_the_15_datasets_in_a_tabula_collection": bool(no_dataset),
            "no_used_donor_among_the_donors_of_the_primary_cells": bool(no_donor),
            "share_neither_original_atlas_stays": bool(no_dataset and no_donor),
            "used_cells_include_a_disease_value_other_than_normal": bool(any_disease),
            "share_not_normal_per_species": {sp: disease[sp]["share_not_normal"] for sp in disease},
        },
        "runtime_seconds": round(time.time() - t0, 1),
    }
    cols = ["read_order", "species", "dataset_id", "dataset_title", "dataset_version_id", "collection_id",
            "collection_name", "collection_doi", "collection_doi_in_discover_today", "cells_in_file", "cells_in_manifest",
            "cells_passing_the_script_filters", "cells_selected", "cells_used_in_corrected_run", "types_used",
            "types_used_with_cells", "donors_among_used_cells", "donor_ids_of_used_cells",
            "disease_values_of_used_cells", "used_cells_not_normal", "development_stage_of_used_cells",
            "tissue_of_used_cells", "tissue_type_of_used_cells", "assay_of_used_cells", "sex_of_used_cells",
            "disease_values_in_the_whole_file",
            "cells_of_the_file_not_primary_data", "in_tabula_sapiens_or_tabula_muris_senis_collection",
            "donor_ids_shared_with_the_primary_cells", "filters_applied_by_the_deposited_script"]
    table[cols].to_csv(REV / "l5a_pan_census_datasets.csv", index=False)
    donors.to_csv(REV / "l5a_pan_census_donors.csv", index=False)
    out["h5ad_titles_equal_manifest_titles"] = bool(table["h5ad_title_equals_manifest_title"].all())
    with open(REV / "l5a_pan_census_datasets.json", "w") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print(json.dumps({k: out[k] for k in ("used_cells", "datasets", "census_datasets_table_check",
                                          "donor_overlap", "disease_of_used_cells", "reading_rule",
                                          "development_stage_of_used_cells_no_rule_reads_it")}, indent=1)[:7000])
    print(json.dumps(discover_check, indent=1)[:2500])
    print({sp: (out["donors_among_used_cells"][sp]["distinct_donor_id_values"], out["donors_among_used_cells"][sp]["dataset_donor_pairs"]) for sp in ("human", "mouse")})
    print("primary check", primary_check)
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    sys.exit(main())
