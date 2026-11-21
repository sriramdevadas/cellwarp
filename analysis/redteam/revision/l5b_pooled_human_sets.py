#!/usr/bin/env python3
"""
L5(b): the two pooled human sets drawn from the Census outside Tabula Sapiens (brief 7, lookup; no rule).

Set 1, scripts/09_negative_control_v2.py: the second human arm of the S4 Fig control (11,640 cells).
Set 2, scripts/13_t1a_hca_download.py: the pooled human arm ("HCA") that RV9 rebuilt with the cells selected by
       id (114,260 cells in 23 types; 40,358 in the six types the two sets share).

For the six shared types this lookup gives, for each set, the datasets, donors and cells per type, and the overlap
between the two sets in datasets and in cells (soma_joinid). Obs queries only: no expression value is read.

How each set is obtained
  Set 1 is not on this machine (data/phase2/human2_negctrl_v2.h5ad was never deposited), so its selection is
  replayed from Census 2025-11-08 obs:
    - the dataset selection by the deposited function itself, find_adult_covering_datasets (scripts/09 lines
      86-234), imported and called unchanged (it makes obs queries only), and checked against the deposited
      output/phase2/negative_control_v2/source_datasets.json and cell_availability.json;
    - the cells by a mirror of download_adult_only_atlas lines 281-361 with get_obs in place of get_anndata (the
      same value filter, soma_joinid added to the columns), the adult filter of lines 317-320 and the subsample
      of lines 346-361 (numpy default_rng(42), types in sorted order, at most 2,000 per type).
    The replay of the random draw assumes that get_anndata returned the cells in the order get_obs returns them
    (ascending soma_joinid). RV8 and RV9 found that order in every fetch they checked. The overlap is therefore
    also given against every cell that was eligible for the draw, which does not depend on that assumption.
  Set 2 is on disk: the obs table of data/revision/rv9/replication/hca_t1a.h5ad (RV9; soma_joinid, cell type,
  dataset and donor of each fetched cell). Only obs is read.

Run:  .venv/bin/python analysis/redteam/revision/l5b_pooled_human_sets.py   (from the repository root)
Output: analysis/redteam/revision/l5b_pooled_human_sets.json and l5b_pooled_human_sets.csv
Network: Census 2025-11-08 obs and datasets tables.
"""
from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import os
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
REV = ROOT / "analysis" / "redteam" / "revision"
WORK = ROOT / "data/revision/l5"
S09 = ROOT / "scripts/09_negative_control_v2.py"
HCA = ROOT / "data/revision/rv9/replication/hca_t1a.h5ad"
DEP_SOURCES = ROOT / "output/phase2/negative_control_v2/source_datasets.json"
DEP_AVAIL = ROOT / "output/phase2/negative_control_v2/cell_availability.json"
J_RV9 = REV / "rv9_hca_mca_rebuild.json"
CENSUS_VERSION = "2025-11-08"


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def per_type(df, types, titles):
    out = {}
    for ct in types:
        d = df[df["cell_type"] == ct]
        vc = d["dataset_id"].value_counts()
        out[ct] = {"cells": int(len(d)), "datasets": int(d["dataset_id"].nunique()),
                   "donors": int(d[["dataset_id", "donor_id"]].drop_duplicates().shape[0]),
                   "distinct_donor_id_values": int(d["donor_id"].nunique()),
                   "cells_per_dataset": {k: {"cells": int(v), "collection": titles.get(k, {}).get("collection_name"),
                                             "title": titles.get(k, {}).get("dataset_title")} for k, v in vc.items()}}
    return out


def main():
    t0 = time.time()
    os.chdir(ROOT)
    WORK.mkdir(parents=True, exist_ok=True)
    import anndata as ad
    import cellxgene_census

    spec = importlib.util.spec_from_file_location("dep09", S09)
    m09 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m09)
    six = list(m09.CELL_TYPES)

    with cellxgene_census.open_soma(census_version=CENSUS_VERSION) as census:
        datasets_df = census["census_info"]["datasets"].read().concat().to_pandas()              # scripts/09 lines 253-255
        ts_mask = datasets_df["collection_name"].str.contains(m09.TS_COLLECTION_PATTERN, case=False, na=False)   # 256-258
        ts_dataset_ids = set(datasets_df[ts_mask]["dataset_id"].tolist())                        # 259
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            selected_ds, counts, source_info, cell_totals = m09.find_adult_covering_datasets(   # 263-267, unchanged
                census, datasets_df, ts_dataset_ids)
        (WORK / "l5b_scripts09_set_cover_stdout.log").write_text(buf.getvalue())
        names_str = ", ".join(f"'{ct}'" for ct in m09.CELL_TYPES)                                # 281
        ds_str = ", ".join(f"'{d}'" for d in selected_ds)                                        # 282
        obs_filter = (f"cell_type in [{names_str}] "                                             # 283-288
                      f"and dataset_id in [{ds_str}] "
                      f"and is_primary_data == True "
                      f"and disease == 'normal'")
        obs = cellxgene_census.get_obs(                                                          # 292-307, obs only
            census, "Homo sapiens", value_filter=obs_filter,
            column_names=["soma_joinid", "cell_type", "tissue", "assay", "dataset_id", "donor_id",
                          "is_primary_data", "disease", "development_stage"])
    ascending = bool(np.all(np.diff(obs["soma_joinid"].to_numpy()) > 0))
    for c in ("cell_type", "tissue", "assay", "dataset_id", "donor_id", "disease", "development_stage"):
        obs[c] = obs[c].astype(str)
    n_before = len(obs)
    adult_mask = obs["development_stage"].str.contains("adult", case=False, na=False)             # 317-319
    elig = obs[adult_mask].reset_index(drop=True)                                                # 320
    rng = np.random.default_rng(m09.RANDOM_SEED)                                                 # 346
    keep_indices = []                                                                            # 347
    for ct in sorted(elig["cell_type"].unique()):                                                # 348
        ct_idx = np.where(elig["cell_type"] == ct)[0]                                            # 349
        if len(ct_idx) > m09.MAX_CELLS_PER_TYPE:                                                 # 350
            selected = rng.choice(ct_idx, size=m09.MAX_CELLS_PER_TYPE, replace=False)            # 351-353
            selected.sort()                                                                      # 354
            keep_indices.extend(selected.tolist())                                               # 355
        else:
            keep_indices.extend(ct_idx.tolist())                                                 # 358
    set1 = elig.iloc[keep_indices].reset_index(drop=True)                                        # 361
    np.save(WORK / "l5b_scripts09_replayed_soma_joinids.npy", set1["soma_joinid"].to_numpy())
    np.save(WORK / "l5b_scripts09_eligible_soma_joinids.npy", elig["soma_joinid"].to_numpy())

    titles = datasets_df.set_index("dataset_id")[["collection_id", "collection_name", "dataset_title"]].to_dict("index")
    dep_sources = json.load(open(DEP_SOURCES))
    dep_avail = json.load(open(DEP_AVAIL))
    replay_check = {
        "tabula_sapiens_datasets_excluded": len(ts_dataset_ids),
        "datasets_selected_by_the_set_cover": selected_ds,
        "deposited_source_datasets": list(dep_sources),
        "same_datasets_in_the_same_order": bool(selected_ds == list(dep_sources)),
        "types_covered_and_cell_counts_equal_the_deposit": bool(
            all(source_info[d]["types_covered"] == dep_sources[d]["types_covered"]
                and source_info[d]["cell_counts"] == dep_sources[d]["cell_counts"]
                and source_info[d]["collection"] == dep_sources[d]["collection"] for d in dep_sources)
            if selected_ds == list(dep_sources) else False),
        "adult_cells_available_per_type": {k: int(v) for k, v in cell_totals.items()},
        "deposited_cell_availability": dep_avail,
        "cell_availability_equals_the_deposit": bool({k: int(v) for k, v in cell_totals.items()} == dep_avail),
        "obs_rows_of_the_download_filter": int(n_before), "rows_after_the_adult_filter": int(len(elig)),
        "obs_rows_in_ascending_soma_joinid": ascending,
        "cells_selected": int(len(set1)), "paper_value": 11640,
        "cells_selected_equal_the_paper_value": bool(len(set1) == 11640),
        "cells_per_type_selected": {k: int(v) for k, v in set1["cell_type"].value_counts().sort_index().items()},
        "eligible_cells_per_type": {k: int(v) for k, v in elig["cell_type"].value_counts().sort_index().items()},
        "development_stage_of_selected_cells": {k: int(v) for k, v in set1["development_stage"].value_counts().items()},
        "set_cover_stdout": "data/revision/l5/l5b_scripts09_set_cover_stdout.log",
    }

    # ---- set 2: RV9's rebuilt pooled human arm (obs only)
    a = ad.read_h5ad(HCA, backed="r")
    o2 = a.obs.copy()
    a.file.close()
    label_col = "our_cell_type_label"
    if "soma_joinid" in o2.columns:
        jid = o2["soma_joinid"].to_numpy(dtype=np.int64)
    else:
        jid = np.array([int(s.rsplit("|", 1)[1]) for s in o2.index], dtype=np.int64)
    set2_all = pd.DataFrame({"soma_joinid": jid, "cell_type": o2[label_col].astype(str).to_numpy(),
                             "census_cell_type": o2["cell_type"].astype(str).to_numpy(),
                             "dataset_id": o2["dataset_id"].astype(str).to_numpy(),
                             "donor_id": o2["donor_id"].astype(str).to_numpy(),
                             "development_stage": o2["development_stage"].astype(str).to_numpy(),
                             "tissue": o2["tissue"].astype(str).to_numpy(), "assay": o2["assay"].astype(str).to_numpy()})
    set2 = set2_all[set2_all["cell_type"].isin(six)].reset_index(drop=True)
    rv9 = json.load(open(J_RV9))
    set2_check = {
        "obs_rows": int(len(set2_all)), "types": int(set2_all["cell_type"].nunique()),
        "label_equals_census_cell_type_for_every_cell": bool((set2_all["cell_type"] == set2_all["census_cell_type"]).all()),
        "soma_joinids_distinct": bool(set2_all["soma_joinid"].is_unique),
        "cells_in_the_six_shared_types": int(len(set2)),
        "any_tabula_sapiens_dataset": bool(set2_all["dataset_id"].isin(ts_dataset_ids).any()),
        "hca_obs_columns": list(o2.columns),
    }

    # ---- overlap
    j1, j2, je = set(set1["soma_joinid"]), set(set2["soma_joinid"]), set(elig["soma_joinid"])
    d1, d2 = set(set1["dataset_id"]), set(set2["dataset_id"])
    overlap = {
        "datasets_set1": len(d1), "datasets_set2_six_types": len(d2),
        "datasets_in_both": sorted(d1 & d2),
        "datasets_in_both_detail": {d: {"collection": titles[d]["collection_name"], "title": titles[d]["dataset_title"],
                                        "set1_cells": int((set1["dataset_id"] == d).sum()),
                                        "set2_cells": int((set2["dataset_id"] == d).sum()),
                                        "set1_types": sorted(set1.loc[set1["dataset_id"] == d, "cell_type"].unique()),
                                        "set2_types": sorted(set2.loc[set2["dataset_id"] == d, "cell_type"].unique())}
                                    for d in sorted(d1 & d2)},
        "cells_set1": len(j1), "cells_set2_six_types": len(j2),
        "cells_in_both_soma_joinid": len(j1 & j2),
        "cells_in_both_per_type": {ct: int(len(set(set1.loc[set1["cell_type"] == ct, "soma_joinid"])
                                               & set(set2.loc[set2["cell_type"] == ct, "soma_joinid"]))) for ct in six},
        "cells_of_set2_among_all_cells_eligible_for_set1": len(j2 & je),
        "cells_of_set2_among_all_cells_eligible_for_set1_per_type": {
            ct: int(len(set(set2.loc[set2["cell_type"] == ct, "soma_joinid"])
                        & set(elig.loc[elig["cell_type"] == ct, "soma_joinid"]))) for ct in six},
        "set2_cells_all_23_types_also_in_set1": int(len(set(set2_all["soma_joinid"]) & j1)),
        "donor_pairs_in_both": int(len(set(map(tuple, set1[["dataset_id", "donor_id"]].drop_duplicates().to_numpy()))
                                       & set(map(tuple, set2[["dataset_id", "donor_id"]].drop_duplicates().to_numpy())))),
        "set1_cells_in_set2_datasets": int(set1["dataset_id"].isin(d2).sum()),
        "set2_cells_in_set1_datasets": int(set2["dataset_id"].isin(d1).sum()),
    }
    coll = lambda df: {k: int(v) for k, v in df["dataset_id"].map(lambda d: titles[d]["collection_name"]).value_counts().items()}  # noqa: E731
    out = {
        "lookup": "L5(b)", "script": "analysis/redteam/revision/l5b_pooled_human_sets.py",
        "date": time.strftime("%Y-%m-%d %H:%M:%S %Z"), "census_version": CENSUS_VERSION,
        "six_shared_types": six,
        "set1_scripts09": {
            "selection_rule": "non-Tabula-Sapiens Census cells that are primary data, disease 'normal' and whose "
                              "development stage label contains 'adult'; a greedy set cover picks the fewest datasets "
                              "that give each of the six types at least 50 such cells; from those datasets at most "
                              "2,000 cells per type are drawn at random (seed 42)",
            "replay_check": replay_check, "per_type": per_type(set1, six, titles),
            "datasets": len(d1), "donors_dataset_donor_pairs": int(set1[["dataset_id", "donor_id"]].drop_duplicates().shape[0]),
            "cells": int(len(set1)), "cells_per_collection": coll(set1),
            "assay": {k: int(v) for k, v in set1["assay"].value_counts().items()},
            "tissue": {k: int(v) for k, v in set1["tissue"].value_counts().items()}},
        "set2_scripts13_as_rebuilt_by_rv9": {
            "selection_rule": "for each of 23 types, non-Tabula-Sapiens Census cells that are primary data, disease "
                              "'normal' and adult (an age of 18 years or more, or a stage label containing 'adult', and "
                              "no fetal, embryonic, newborn, infant, neonatal, child or Carnegie label); 5,000 drawn at "
                              "random per type (one generator, seed 42, types in the script's order), every hepatocyte kept",
            "check": set2_check, "per_type": per_type(set2, six, titles),
            "datasets_six_types": len(d2),
            "donors_dataset_donor_pairs_six_types": int(set2[["dataset_id", "donor_id"]].drop_duplicates().shape[0]),
            "cells_six_types": int(len(set2)), "cells_per_collection_six_types_top10": dict(list(coll(set2).items())[:10]),
            "rv9_stored_datasets_and_donors_per_type": None},
        "overlap": overlap,
        "andrews_collection_note": {
            "collection_id": "0c8a364b-97b5-4cc8-a593-23c38c6f0ac5",
            "set1_cells_from_it": int(set1["dataset_id"].map(lambda d: titles[d]["collection_id"]).eq("0c8a364b-97b5-4cc8-a593-23c38c6f0ac5").sum()),
            "set2_six_type_cells_from_it": int(set2["dataset_id"].map(lambda d: titles[d]["collection_id"]).eq("0c8a364b-97b5-4cc8-a593-23c38c6f0ac5").sum()),
            "set1_per_type": {ct: int(((set1["cell_type"] == ct) & set1["dataset_id"].map(lambda d: titles[d]["collection_id"]).eq("0c8a364b-97b5-4cc8-a593-23c38c6f0ac5")).sum()) for ct in six},
            "set2_per_type": {ct: int(((set2["cell_type"] == ct) & set2["dataset_id"].map(lambda d: titles[d]["collection_id"]).eq("0c8a364b-97b5-4cc8-a593-23c38c6f0ac5")).sum()) for ct in six}},
        "inputs_sha256": {"scripts/09_negative_control_v2.py": sha256_file(S09),
                          "output/phase2/negative_control_v2/source_datasets.json": sha256_file(DEP_SOURCES)},
        "runtime_seconds": round(time.time() - t0, 1),
    }
    # RV9's own per-type counts for set 2, where its JSON holds them
    try:
        s1 = rv9["step1_hca"]
        out["set2_scripts13_as_rebuilt_by_rv9"]["rv9_stored_datasets_and_donors_per_type"] = {
            k: v for k, v in s1.items() if k in ("per_type", "fetched_cells", "types")} or list(s1)[:40]
    except Exception as e:  # the JSON layout is only read for a cross-check
        out["set2_scripts13_as_rebuilt_by_rv9"]["rv9_stored_datasets_and_donors_per_type"] = f"not read: {e}"

    rows = []
    for ct in six:
        a1, a2 = out["set1_scripts09"]["per_type"][ct], out["set2_scripts13_as_rebuilt_by_rv9"]["per_type"][ct]
        s1d = set(set1.loc[set1["cell_type"] == ct, "dataset_id"]); s2d = set(set2.loc[set2["cell_type"] == ct, "dataset_id"])
        rows.append({"cell_type": ct, "set1_scripts09_cells": a1["cells"], "set1_datasets": a1["datasets"],
                     "set1_donors": a1["donors"], "set2_scripts13_cells": a2["cells"], "set2_datasets": a2["datasets"],
                     "set2_donors": a2["donors"], "datasets_in_both_for_this_type": len(s1d & s2d),
                     "cells_in_both_soma_joinid": overlap["cells_in_both_per_type"][ct],
                     "set2_cells_among_all_cells_eligible_for_set1": overlap["cells_of_set2_among_all_cells_eligible_for_set1_per_type"][ct],
                     "set1_dataset_ids": "; ".join(sorted(s1d))})
    pd.DataFrame(rows).to_csv(REV / "l5b_pooled_human_sets.csv", index=False)
    with open(REV / "l5b_pooled_human_sets.json", "w") as f:
        json.dump(out, f, indent=1, default=str)
        f.write("\n")
    print(json.dumps(replay_check, indent=1)[:3500])
    print(json.dumps(set2_check, indent=1)[:1200])
    print(pd.DataFrame(rows).drop(columns=["set1_dataset_ids"]).to_string())
    print(json.dumps(overlap, indent=1)[:3000])
    print(json.dumps(out["andrews_collection_note"], indent=1))
    print("set1 per collection:", out["set1_scripts09"]["cells_per_collection"])
    print("set2 per collection top10:", out["set2_scripts13_as_rebuilt_by_rv9"]["cells_per_collection_six_types_top10"])
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
