"""Gate 3, R1-T step 3: the class-marker list, extracted verbatim from the authors' species notebooks.

Amendment (PLAN.md, Step 0 amendments): "R1-T step 3 marker list: the class markers used in
shekharlab/RetinaEvolution/Species_Scripts/*_Seurat.Rmd, extracted verbatim and committed with the
notebook paths."

Every Species_Scripts/*_Seurat*.Rmd is fetched (the human notebook is Human_Seurat_v3.Rmd) at a pinned commit of github.com/shekharlab/RetinaEvolution.
Every line that assigns a literal vector to <Class>_markers (`=` or `<-` followed by c("...")) is copied
verbatim, with its line number. Assignments from function calls (FindAllMarkers, readRDS) are recorded as
such and carry no genes.

The gate uses each notebook's first block: the first run of literal <Class>_markers assignments, which
precedes the notebook's cell-class annotation. Later blocks re-define markers for sub-analyses (bipolar,
photoreceptor or horizontal-cell objects) and are recorded but not used. The notebook variables map to the
gate's classes as:
  RGC_markers -> RGC; BC_markers -> bipolar; AC_markers -> amacrine; HC_markers -> horizontal;
  Cone_markers, Rod_markers, PR_markers -> photoreceptor; MG_markers -> Muller glia; Other_markers -> other.
A notebook whose first block has no Other_markers has no "other" class.

Outputs, committed next to this script: r1t_class_markers.json (repository, commit, and per notebook its
path, SHA-256, every block verbatim and the first block's class -> genes map). The notebooks themselves are
cached under data/redteam_gate3/r1t/notebooks/.

Usage (repo root):  python analysis/redteam/gate3/prep1_r1t_markers.py
"""
import hashlib, json, re
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
CACHE = Path("data/redteam_gate3/r1t/notebooks")
REPO = "shekharlab/RetinaEvolution"
CLASS_OF = {"RGC": "RGC", "BC": "bipolar", "AC": "amacrine", "HC": "horizontal", "Cone": "photoreceptor",
            "Rod": "photoreceptor", "PR": "photoreceptor", "MG": "Muller glia", "Other": "other"}
SPECIES_NOTEBOOK = {"human": "Human_Seurat_v3.Rmd", "cynomolgus": "Macaque_Seurat.Rmd", "marmoset": "Marmoset_Seurat.Rmd",
                    "treeshrew": "Tree_Shrew_Seurat.Rmd", "mouse": "Mouse_Seurat.Rmd", "deermouse": "Peromyscous_Seurat.Rmd",
                    "squirrel": "Squirrel_Seurat.Rmd", "ferret": "Ferret_Seurat.Rmd", "pig": "Pig_Seurat.Rmd",
                    "sheep": "Sheep_Seurat.Rmd", "cow": "Cow_Seurat.Rmd", "opossum": "Opossum_Seurat.Rmd",
                    "rhabdomys": "Rhabdomys_Seurat.Rmd"}
ASSIGN = re.compile(r"^\s*(RGC|BC|AC|HC|Cone|Rod|PR|MG|Other)_markers\s*(=|<-)\s*(.*)$")


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    head = requests.get(f"https://api.github.com/repos/{REPO}/commits/HEAD", timeout=60).json()
    sha = head["sha"]
    tree = requests.get(f"https://api.github.com/repos/{REPO}/git/trees/{sha}?recursive=1", timeout=60).json()["tree"]
    # "*_Seurat.Rmd" in the amendment; the human notebook is named Human_Seurat_v3.Rmd, so the match is on "_Seurat"
    books = sorted(t["path"] for t in tree if t["path"].startswith("Species_Scripts/") and "_Seurat" in t["path"]
                   and t["path"].endswith(".Rmd"))
    out = {"repository": f"https://github.com/{REPO}", "commit": sha, "commit_date": head["commit"]["committer"]["date"],
           "class_of_variable": CLASS_OF, "species_notebook": SPECIES_NOTEBOOK, "notebooks": {}}
    for path in books:
        raw = requests.get(f"https://raw.githubusercontent.com/{REPO}/{sha}/{path}", timeout=60)
        raw.raise_for_status()
        (CACHE / Path(path).name).write_bytes(raw.content)
        lines = raw.text.split("\n")
        blocks, cur = [], None
        for i, ln in enumerate(lines, start=1):
            m = ASSIGN.match(ln)
            if not m:
                if cur is not None and ln.strip() and not ln.strip().startswith("#"):
                    blocks.append(cur)
                    cur = None
                continue
            var, rhs = m.group(1), m.group(3).strip()
            literal = rhs.startswith("c(")
            genes = re.findall(r'"([^"]*)"', rhs) if literal else []
            rec = {"line": i, "variable": f"{var}_markers", "verbatim": ln.rstrip("\r"), "literal": literal, "genes": genes}
            if cur is None:
                cur = []
            cur.append(rec)
        if cur is not None:
            blocks.append(cur)
        lit_blocks = [b for b in blocks if any(r["literal"] for r in b)]
        first = lit_blocks[0] if lit_blocks else []
        cls = {}
        for r in first:
            if r["literal"]:
                c = CLASS_OF[r["variable"].split("_")[0]]
                cls.setdefault(c, [])
                cls[c] += [g for g in r["genes"] if g not in cls[c]]
        out["notebooks"][path] = {"sha256": hashlib.sha256(raw.content).hexdigest(), "blocks": blocks,
                                  "first_block_lines": [r["line"] for r in first], "gate_classes": cls}
        print(f"{path}: {len(blocks)} blocks; first block lines {[r['line'] for r in first]}; classes {sorted(cls)}")
    for sp, nb in SPECIES_NOTEBOOK.items():
        assert f"Species_Scripts/{nb}" in out["notebooks"], nb
    json.dump(out, open(HERE / "r1t_class_markers.json", "w"), indent=1)


if __name__ == "__main__":
    main()
