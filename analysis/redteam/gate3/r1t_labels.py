"""Gate 3, R1-T step 2 inputs: the SCP3480 orthotype labels, rebuilt from the cached public API responses.

Provenance. Retrieved on 2026-09-18 during Step 0 from the Broad Single Cell Portal's public plotting endpoint,
without a login or an account:
  https://singlecell.broadinstitute.org/single_cell/api/v1/studies/SCP3480/clusters/<C>_cluster.txt
      ?annotation_name=<A>&annotation_type=group&annotation_scope=study&subsample=all
for C in {BC, AC, RGC} and A in {orthotype, donor_id, biosample_id, species__ontology_label}. The raw responses
are cached under data/redteam_gate3/step0/scp/ (<C>_cluster__<A>.json). Study SCP3480, "Retinal orthotypes (BC,
AC, RGC)": the BC and RGC orthotypes of Hahn et al. 2023 and the AC orthotypes of Tommasini et al. 2026.

Checks: every response lists the same cells in the same order within a cluster file; 163,991 cells in total (the
study's cell_count); the BC and RGC labels equal the paper's Source Data (Fig3abc, Fig4ab) on every shared cell.

Output (committed): r1t_scp3480_labels.csv.gz (cell, class, orthotype, donor_id, biosample_id, species) and
r1t_labels.json (its md5 and SHA-256, the counts and the checks).

Usage (repo root):  python analysis/redteam/gate3/r1t_labels.py
"""
import gzip, hashlib, io, json, zipfile
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
SCP = Path("data/redteam_gate3/step0/scp")
ANN = ("orthotype", "donor_id", "biosample_id", "species__ontology_label")


def main():
    frames = []
    for cl in ("BC", "AC", "RGC"):
        cols = {}
        for a in ANN:
            d = json.load(open(SCP / f"{cl}_cluster__{a}.json"))["data"]
            cols.setdefault("cell", d["cells"])
            assert d["cells"] == cols["cell"]
            cols[a] = d["annotations"]
        f = pd.DataFrame(cols)
        f.insert(1, "class", cl)
        frames.append(f)
    df = pd.concat(frames, ignore_index=True).astype(str).rename(columns={"species__ontology_label": "species"})
    assert len(df) == 163_991 and df["cell"].is_unique
    z = zipfile.ZipFile(Path("data/redteam_gate3/step0/papers/PMC10719112_supp.zip"))
    chk = {}
    for cl, fn, sheet, col in (("BC", "41586_2023_6638_MOESM9_ESM.xlsx", "Fig3abc", "OrthoType"),
                               ("RGC", "41586_2023_6638_MOESM10_ESM.xlsx", "Fig4ab", "OT")):
        s = pd.read_excel(io.BytesIO(z.read(fn)), sheet_name=sheet, dtype=str)
        s["cell"] = s["Cell"].str.split(";", n=1).str[1]
        mine = df[df["class"] == cl].set_index("cell")["orthotype"]
        common = s["cell"][s["cell"].isin(mine.index)]
        agree = (s.set_index("cell").loc[common, col].values == mine.loc[common].values).mean()
        chk[cl] = {"source_data_cells": int(len(s)), "shared": int(len(common)), "agreement": float(agree)}
        assert agree == 1.0
    out = HERE / "r1t_scp3480_labels.csv.gz"
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as g:
        g.write(df.to_csv(index=False).encode())
    out.write_bytes(buf.getvalue())
    raw = out.read_bytes()
    rec = {"provenance": {"study": "SCP3480", "retrieved": "2026-09-18", "login": False,
                          "endpoint": "https://singlecell.broadinstitute.org/single_cell/api/v1/studies/SCP3480/clusters/<C>_cluster.txt"
                                      "?annotation_name=<A>&annotation_type=group&annotation_scope=study&subsample=all",
                          "sources": {"BC, RGC": "Hahn et al. 2023, Nature 624:415", "AC": "Tommasini et al. 2026, Science Advances"}},
           "md5": hashlib.md5(raw).hexdigest(), "sha256": hashlib.sha256(raw).hexdigest(), "cells": int(len(df)),
           "cells_by_class": df["class"].value_counts().to_dict(), "source_data_check": chk}
    json.dump(rec, open(HERE / "r1t_labels.json", "w"), indent=1)
    print(json.dumps(rec, indent=1))


if __name__ == "__main__":
    main()
