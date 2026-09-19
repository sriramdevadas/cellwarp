"""Gate 3, Step 0: the R5b class mapping, fixed before any rate is computed.

Built from type names and each atlas's own hierarchy only: no expression value and no per-type divergence
value is read. Every type of every dataset R5 may use is assigned one class, or excluded with a reason.

Classes (7). Non-neuronal: astrocyte, oligodendrocyte, OPC, microglia, vascular. Neuronal: excitatory
neuron, inhibitory neuron. These are the prompt's five non-neuronal classes (with endothelial/vascular
as one class) plus the broadest neuronal split that MTG and basal ganglia share. R5b's pre-specified
contrast is non-neuronal vs neuronal.

Rules:
  MTG (Jorstad; the 57 cross_species_cluster types). Class by the subclass named in the cluster label
    (the label without its trailing "_<k>"):
      Astro -> astrocyte; Oligo -> oligodendrocyte; OPC -> OPC; Micro-PVM -> microglia;
      Endo, VLMC -> vascular; L2/3 IT, L4 IT, L5 IT, L6 IT, L6 IT Car3, L5 ET, L5/6 NP, L6 CT,
      L6b -> excitatory; Lamp5, Lamp5_Lhx6, Sncg, Vip, Pax6, Chandelier, Pvalb, Sst,
      Sst Chodl -> inhibitory.
  Basal ganglia (HMBA; the 61 taxonomy-level-3 groups). Class by the group's own Neighborhood, Class and
    Subclass in CCN20250428 (cluster_to_cluster_annotation_membership.csv):
      Subclass Astrocyte (Astrocyte, ImAstro) -> astrocyte; Subclass Microglia -> microglia;
      Subclass Macrophage (BAM) -> microglia, because MTG's Micro-PVM pools microglia with
      perivascular macrophages; Subclass OPC -> OPC; Subclasses COP and Oligodendrocyte
      -> oligodendrocyte (COP is post-OPC and committed to the oligodendrocyte fate);
      Class Vascular (Endo, Pericyte, SMC, VLMC) -> vascular; Neighborhood Subpallium GABA -> inhibitory;
      Class F M Glut -> excitatory.
      Excluded: Ependymal (no MTG counterpart); Lymphocyte and Monocyte (blood-borne, no MTG
      counterpart); Class M Dopa (midbrain dopaminergic, no MTG counterpart); Neighborhood
      Subpallium GABA-Glut (GPi Shell; the atlas labels it mixed).
  Candidate R1 tissues, mapped now so that whichever series is approved has its mapping fixed:
    Retina (Hahn/Tommasini orthotypes in SCP3480): BC and RGC orthotypes -> excitatory (glutamatergic
      classes); AC orthotypes -> inhibitory, except those whose own label declares another transmitter
      phenotype, excluded as GPi Shell is: oAC2 [VG3] (vesicular glutamate transporter 3) and the two nGnG
      orthotypes (neither GABAergic nor glycinergic). Photoreceptor, horizontal-cell and Muller-glia
      orthotypes have no public per-cell labels and are not mapped. No retinal glia or vascular cells
      are labelled.
    Striatum (Buyukkahraman et al. 2026, the UCSC browser's labels): MOL and COP -> oligodendrocyte;
      Astrocyte, Microglia, OPC -> their classes; every SPN and interneuron type -> inhibitory. No
      vascular class is annotated, and the striatum has no excitatory neurons.
    M1 (Bakken et al. 2021, BICCN_subclass_label in CELLxGENE): the MTG subclass rules, plus Meis2 ->
      inhibitory; Peri, SMC -> vascular; Micro -> microglia.
Every type must fall under exactly one rule; the script asserts it.

Outputs, committed next to this script: r5b_class_map.csv (tissue, dataset, type, class, rule) and
r5b_class_map.json (the class list, the counts per dataset, and the classes each tissue has).

Usage (repo root):  python analysis/redteam/gate3/prep0_class_map.py   (after prep0_series_feasibility.py)
"""
import json, os, re
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
STEP0 = Path("data/redteam_gate3/step0")
CLASSES = ["astrocyte", "oligodendrocyte", "OPC", "microglia", "vascular", "excitatory_neuron", "inhibitory_neuron"]
NON_NEURONAL, NEURONAL = CLASSES[:5], CLASSES[5:]
EXC = {"L2/3 IT", "L4 IT", "L5 IT", "L6 IT", "L6 IT Car3", "L5 ET", "L5/6 NP", "L6 CT", "L6b"}
INH = {"Lamp5", "Lamp5_Lhx6", "Sncg", "Vip", "Pax6", "Chandelier", "Pvalb", "Sst", "Sst Chodl"}
GLIA = {"Astro": "astrocyte", "Oligo": "oligodendrocyte", "OPC": "OPC", "Micro-PVM": "microglia", "Endo": "vascular", "VLMC": "vascular"}


def cortex_class(sub, extra=None):
    table = {**GLIA, **(extra or {})}
    if sub in table:
        return table[sub], f"subclass {sub}"
    if sub in EXC:
        return "excitatory_neuron", f"subclass {sub} (glutamatergic)"
    if sub in INH:
        return "inhibitory_neuron", f"subclass {sub} (GABAergic)"
    raise KeyError(sub)


def jorstad():
    m = pd.read_csv("data/redteam_gate2/step0/nemo_human_meta.csv", usecols=["cross_species_cluster"])
    rows = []
    for t in sorted(m["cross_species_cluster"].dropna().unique()):
        cls, rule = cortex_class(re.sub(r"_\d+$", "", t))
        rows.append(("MTG", "jorstad", t, cls, rule))
    assert len(rows) == 57
    return rows


def hmba():
    bg = Path(os.path.expanduser("~/cellwarp_plans/cellwarp-basal-ganglia/analysis/hmba_meta/"))
    mem = pd.read_csv(bg / "cluster_to_cluster_annotation_membership.csv")
    w = mem.pivot_table(index="cluster_alias", columns="cluster_annotation_term_set_name", values="cluster_annotation_term_name", aggfunc="first")
    g = w[["Neighborhood", "Class", "Subclass", "Group"]].drop_duplicates()
    assert g["Group"].is_unique and len(g) == 61
    rows = []
    for _, r in g.sort_values("Group").iterrows():
        n, c, s, grp = r["Neighborhood"], r["Class"], r["Subclass"], r["Group"]
        path = f"{n} / {c} / {s}"
        if s == "Astrocyte":
            cls = "astrocyte"
        elif s in ("Microglia", "Macrophage"):
            cls = "microglia"
        elif s == "OPC":
            cls = "OPC"
        elif s in ("COP", "Oligodendrocyte"):
            cls = "oligodendrocyte"
        elif c == "Vascular":
            cls = "vascular"
        elif n == "Subpallium GABA":
            cls = "inhibitory_neuron"
        elif c == "F M Glut":
            cls = "excitatory_neuron"
        elif s == "Ependymal" or s in ("Lymphocyte", "Monocyte") or c == "M Dopa" or n == "Subpallium GABA-Glut":
            cls = "excluded"
        else:
            raise KeyError(path)
        rows.append(("basal_ganglia", "hmba", grp, cls, path))
    return rows


def retina():
    df = pd.read_csv(STEP0 / "scp" / "SCP3480_cells.csv.gz", dtype=str) if (STEP0 / "scp" / "SCP3480_cells.csv.gz").exists() else None
    if df is None:
        import json as _j
        frames = []
        for cl in ("BC_cluster", "AC_cluster", "RGC_cluster"):
            d = _j.load(open(STEP0 / "scp" / f"{cl}__orthotype.json"))["data"]
            frames.append(pd.DataFrame({"orthotype": d["annotations"], "class": cl.split("_")[0]}))
        df = pd.concat(frames)
    rows = []
    for (cl, ot) in sorted(set(zip(df["class"], df["orthotype"].astype(str)))):
        t = f"{cl}:{ot}"
        if cl in ("BC", "RGC"):
            rows.append(("retina", "hahn2023", t, "excitatory_neuron", f"{cl} orthotype (glutamatergic class)"))
        elif "[VG3]" in ot or "nGnG" in ot:
            rows.append(("retina", "hahn2023", t, "excluded", "AC orthotype whose label declares a non-GABA/glycine phenotype"))
        else:
            rows.append(("retina", "hahn2023", t, "inhibitory_neuron", "AC orthotype (GABAergic or glycinergic class)"))
    return rows


def striatum():
    feas = json.load(open(HERE / "prep0_series_feasibility.json"))["buyukkahraman2026_striatum"]
    types = sorted(feas["cells_per_type"]["n"]["human"].keys())
    glia = {"MOL": "oligodendrocyte", "COP": "oligodendrocyte", "Astrocyte": "astrocyte", "Microglia": "microglia", "OPC": "OPC"}
    rows = []
    for t in types:
        if t in glia:
            rows.append(("striatum", "buyukkahraman2026", t, glia[t], f"{t}"))
        else:
            rows.append(("striatum", "buyukkahraman2026", t, "inhibitory_neuron", "SPN or striatal interneuron (GABAergic)"))
    return rows


def m1():
    feas = json.load(open(HERE / "prep0_series_feasibility.json"))["bakken2021_m1"]
    subs = sorted({t for sp in feas["cells_per_type"]["n"].values() for t in sp})
    extra = {"Meis2": "inhibitory_neuron", "Peri": "vascular", "SMC": "vascular", "Micro": "microglia"}
    rows = []
    for s in subs:
        cls, rule = cortex_class(s, extra)
        rows.append(("M1", "bakken2021", s, cls, rule))
    return rows


def main():
    rows = jorstad() + hmba() + retina() + striatum() + m1()
    df = pd.DataFrame(rows, columns=["tissue", "dataset", "type", "class", "rule"])
    assert df["class"].isin(CLASSES + ["excluded"]).all() and not df.duplicated(["dataset", "type"]).any()
    df.to_csv(HERE / "r5b_class_map.csv", index=False)
    summ = {d: {"types": int(len(g)), "by_class": g["class"].value_counts().reindex(CLASSES + ["excluded"]).fillna(0).astype(int).to_dict(),
                "classes_present": [c for c in CLASSES if (g["class"] == c).any()]} for d, g in df.groupby("dataset")}
    res = {"classes": CLASSES, "non_neuronal": NON_NEURONAL, "neuronal": NEURONAL, "datasets": summ,
           "built_from": "type names and each atlas's hierarchy only; no expression or divergence value was read",
           "note": "R5b's analysis tissues are MTG, basal ganglia and the approved R1 tissue; the candidate-tissue rows are "
                   "fixed now so that no mapping is chosen after a rate is seen"}
    json.dump(res, open(HERE / "r5b_class_map.json", "w"), indent=1)
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
