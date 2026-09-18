"""Gate 2, Step 0D: pairwise divergence times (Ma) from TimeTree, for G4.

Every pair among human, chimpanzee, gorilla, rhesus macaque, marmoset, mouse and mouse lemur
(21 pairs), from TimeTree's public pairwise API (https://timetree.org/api/pairwise/<taxid>/<taxid>),
the service behind the timetree.org pairwise search. Each pair is queried in both orders, and the
two returns must agree. Recorded per pair:
  precomputed_age                          TimeTree's median time (Ma), the value G4 uses
  precomputed_ci_low, precomputed_ci_high  its confidence interval
  all_total                                the number of studies behind it
  adjusted_age                             as returned; 0 means the API gave no adjusted time
Taxa: Homo sapiens 9606, Pan troglodytes 9598, Gorilla gorilla 9593 (Jorstad's western gorilla),
Macaca mulatta 9544 (Jorstad's rhesus; HMBA's macaque arm pools M. mulatta and M. nemestrina,
and the Macaca genus split is far younger than any pair here), Callithrix jacchus 9483,
Mus musculus 10090, Microcebus murinus 30608.

Also recorded, as context and not as a G4 pair: Macaca mulatta vs Macaca nemestrina (9545), the
two species HMBA pools in its macaque arm.

Outputs, next to this script: prep0_divergence_times.json and prep0_divergence_times.csv,
with the access date.

Usage (repo root):  python analysis/redteam/gate2/prep0_divergence_times.py
"""
import csv, datetime, io, itertools, json, time
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
API = "https://timetree.org/api/pairwise/{a}/{b}"
TAXA = {"human": 9606, "chimp": 9598, "gorilla": 9593, "macaque": 9544, "marmoset": 9483,
        "mouse": 10090, "mouse_lemur": 30608}
CONTEXT = {"macaque_mulatta-macaque_nemestrina": (9544, 9545)}
FIELDS = ("precomputed_age", "precomputed_ci_low", "precomputed_ci_high", "adjusted_age", "all_total")


def query(a, b):
    for k in range(4):
        try:
            r = requests.get(API.format(a=a, b=b), timeout=60)
            r.raise_for_status()
            rows = list(csv.DictReader(io.StringIO(r.text)))
            assert len(rows) == 1, r.text[:300]
            return rows[0]
        except Exception as e:
            print(f"  {a}-{b} attempt {k + 1}: {e}", flush=True)
            time.sleep(5 * (k + 1))
    raise RuntimeError(f"TimeTree query {a}-{b} failed")


def main():
    names = list(TAXA)
    out = {"source": "TimeTree pairwise API, https://timetree.org/api/pairwise/<taxid>/<taxid>",
           "accessed": datetime.date.today().isoformat(), "taxa": TAXA, "pairs": {}}
    for x, y in itertools.combinations(names, 2):
        ab, ba = query(TAXA[x], TAXA[y]), query(TAXA[y], TAXA[x])
        vals = {f: float(ab[f]) for f in FIELDS}
        out["pairs"][f"{x}-{y}"] = {**vals, "scientific_names": [ab["scientific_name_a"], ab["scientific_name_b"]],
                                    "symmetric": all(float(ab[f]) == float(ba[f]) for f in FIELDS)}
        print(f"{x:12s} {y:12s} {vals['precomputed_age']:7.2f} Ma  CI [{vals['precomputed_ci_low']}, "
              f"{vals['precomputed_ci_high']}]  n={int(vals['all_total'])}  adjusted={vals['adjusted_age']}", flush=True)
    assert all(p["symmetric"] for p in out["pairs"].values())
    out["context_pairs"] = {}
    for k, (a, b) in CONTEXT.items():
        ab, ba = query(a, b), query(b, a)
        out["context_pairs"][k] = {**{f: float(ab[f]) for f in FIELDS}, "scientific_names": [ab["scientific_name_a"], ab["scientific_name_b"]],
                                   "symmetric": all(float(ab[f]) == float(ba[f]) for f in FIELDS)}
        print(f"context  {k}: {float(ab['precomputed_age']):.2f} Ma  CI [{ab['precomputed_ci_low']}, {ab['precomputed_ci_high']}]", flush=True)
    json.dump(out, open(HERE / "prep0_divergence_times.json", "w"), indent=2)
    with open(HERE / "prep0_divergence_times.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["species_a", "species_b", "median_time_Ma", "ci_low_Ma", "ci_high_Ma", "n_studies",
                    "adjusted_time_Ma_as_returned", "accessed"])
        for k, v in out["pairs"].items():
            a, b = k.split("-")
            w.writerow([a, b, v["precomputed_age"], v["precomputed_ci_low"], v["precomputed_ci_high"],
                        int(v["all_total"]), v["adjusted_age"], out["accessed"]])


if __name__ == "__main__":
    main()
