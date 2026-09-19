"""Gate 3, Step 0: pairwise divergence times (Ma) from TimeTree for every species of every candidate series.

gate2/prep0_divergence_times.py's query() is imported unmodified: TimeTree's public pairwise API
(https://timetree.org/api/pairwise/<taxid>/<taxid>), each pair queried in both orders, the two returns
required to agree. Recorded per pair: precomputed_age (TimeTree's median time, the value used), its CI,
adjusted_age as returned, and the number of studies.

Taxa (NCBI taxonomy IDs, species level where the data are a subspecies or breed):
  human 9606, chimpanzee 9598, rhesus macaque 9544, cynomolgus macaque 9541, marmoset 9483,
  mouse lemur 30608, tree shrew 37347 (Tupaia belangeri; Hahn's animals are T. b. chinensis),
  mouse 10090, rat 10116, deer mouse 10042 (Peromyscus maniculatus; Hahn's are P. m. bairdii),
  Rhabdomys pumilio 121573, 13-lined ground squirrel 43179, ferret 9669 (Mustela putorius furo),
  pig 9823, sheep 9940, cow 9913, opossum 13616, pale spear-nosed bat 89673.
Mouse lemur and rat enter only through the Tommasini et al. amacrine orthotypes in SCP3480; they are
listed for completeness.

Outputs, next to this script: prep0_divergence_times.json and .csv, with the access date.

Usage (repo root):  python analysis/redteam/gate3/prep0_divergence_times.py
"""
import contextlib, csv, datetime, importlib.util, io, itertools, json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()):
        s.loader.exec_module(m)
    return m


g2t = load("g2t", HERE.parent / "gate2" / "prep0_divergence_times.py")
TAXA = {"human": 9606, "chimp": 9598, "rhesus": 9544, "cynomolgus": 9541, "marmoset": 9483, "mouse_lemur": 30608,
        "treeshrew": 37347, "mouse": 10090, "rat": 10116, "deermouse": 10042, "rhabdomys": 121573, "squirrel": 43179,
        "ferret": 9669, "pig": 9823, "sheep": 9940, "cow": 9913, "opossum": 13616, "bat": 89673}


def main():
    out = {"source": "TimeTree pairwise API, https://timetree.org/api/pairwise/<taxid>/<taxid> (query() from gate2)",
           "accessed": datetime.date.today().isoformat(), "taxa": TAXA, "pairs": {}}
    rows = []
    for x, y in itertools.combinations(TAXA, 2):
        ab, ba = g2t.query(TAXA[x], TAXA[y]), g2t.query(TAXA[y], TAXA[x])
        vals = {f: float(ab[f]) for f in g2t.FIELDS}
        sym = all(float(ab[f]) == float(ba[f]) for f in g2t.FIELDS)
        out["pairs"][f"{x}-{y}"] = {**vals, "scientific_names": [ab["scientific_name_a"], ab["scientific_name_b"]], "symmetric": sym}
        rows.append({"species_a": x, "species_b": y, "median_time_Ma": vals["precomputed_age"], "ci_low": vals["precomputed_ci_low"],
                     "ci_high": vals["precomputed_ci_high"], "n_studies": int(vals["all_total"]), "symmetric": sym})
        print(f"{x:12s} {y:12s} {vals['precomputed_age']:7.2f} Ma  [{vals['precomputed_ci_low']}, {vals['precomputed_ci_high']}]  "
              f"n={int(vals['all_total'])}  sym={sym}", flush=True)
    assert all(p["symmetric"] for p in out["pairs"].values())
    json.dump(out, open(HERE / "prep0_divergence_times.json", "w"), indent=1)
    with open(HERE / "prep0_divergence_times.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
