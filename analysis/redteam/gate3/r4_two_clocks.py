"""Gate 3, R4: two clocks, or one? (Jorstad; the retina set follows if R1 runs)

Per pair of the 10 Jorstad pairs (39 types, full-data centroids from prep2_jorstad_cache.npz; species A the
earlier in (human, chimp, gorilla, rhesus, marmoset)):
  Clock A        median over types of 1b's spearman_dist between the two centroids (pearson_dist and euclidean
                 medians alongside); 1b's divergences, unmodified
  Clock B        G4's stored primary floored excess (g4_phylogenetic_validity.json, primary_39__log1p_cp10k)
  Components     G6's decompose, unmodified, species A giving the span: median over types of |a_i + b_i|^2
                 (in span) and of |c_i|^2 (out of span); their ratio
Statistics: Spearman rho against TimeTree time (G4's times table; ties kept, ceiling 0.953), rho(A, B), B/A
per pair with its rho against time and its min-max within the 28.82 and 42.9 Ma levels, rho(in/out, time).

Rule (PLAN.md, R4). rho(A, B) >= 0.9 and |rho(B/A, time)| < 0.5 -> "one clock". rho(A, B) < 0.8, or
|rho(B/A, time)| >= 0.8, or |rho(in/out, time)| >= 0.8, replicated in direction on the R1 dataset -> "two
clocks". Anything else, or no second dataset -> "indeterminate". The Jorstad reading is recorded here; the
verdict waits for the retina set (IMPLEMENTATION_NOTES.md, R4).

Output: r4_two_clocks.json.

Usage (repo root):  python analysis/redteam/gate3/r4_two_clocks.py
"""
import contextlib, importlib.util, io, itertools, json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
G2 = HERE.parent / "gate2"
SPECIES = ("human", "chimp", "gorilla", "rhesus", "marmoset")


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()):
        s.loader.exec_module(m)
    return m


g4 = load("g4", G2 / "g4_phylogenetic_validity.py")
g6 = load("g6", G2 / "g6_real_divergence.py")


def rho(a, b):
    return float(spearmanr(a, b).correlation)


def main():
    c = np.load("data/redteam_gate3/jorstad_cache.npz", allow_pickle=True)
    types, genes = [str(x) for x in c["types"]], [str(x) for x in c["genes"]]
    cent = {s: c[f"{s}_total"] / c[f"{s}_n"][:, None] for s in SPECIES}
    times = g4.times_table()
    g4j = {p["pair"]: p for p in json.load(open(G2 / "g4_phylogenetic_validity.json"))["jorstad"]["primary_39__log1p_cp10k"]["pairs"]}
    pairs = []
    for a, b in itertools.combinations(SPECIES, 2):
        k = f"{a}-{b}"
        H, M = pd.DataFrame(cent[a], index=types, columns=genes), pd.DataFrame(cent[b], index=types, columns=genes)
        div = {m: np.asarray(v) for m, v in g6.g1b.divergences(H, M).items()}
        dec = g6.decompose(cent[a], cent[b], types, genes)
        mag = {x: np.array([dec["magnitudes"][x][t] for t in types]) for x in "abc"}
        inspan, outspan = mag["a"] ** 2 + mag["b"] ** 2, mag["c"] ** 2
        rec = {"pair": k, "time_Ma": times[k],
               "clock_A_spearman_dist": float(np.median(div["spearman_dist"])),
               "clock_A_pearson_dist": float(np.median(div["pearson_dist"])),
               "clock_A_euclidean": float(np.median(div["euclidean"])),
               "clock_B_floored_excess": g4j[k]["floored_excess_primary"],
               "median_in_span_sq": float(np.median(inspan)), "median_out_span_sq": float(np.median(outspan)),
               "per_type": {"spearman_dist": dict(zip(types, map(float, div["spearman_dist"]))),
                            "pearson_dist": dict(zip(types, map(float, div["pearson_dist"]))),
                            "euclidean": dict(zip(types, map(float, div["euclidean"]))),
                            "in_span_sq": dict(zip(types, map(float, inspan))), "out_span_sq": dict(zip(types, map(float, outspan)))}}
        rec["in_out_ratio"] = rec["median_in_span_sq"] / rec["median_out_span_sq"]
        rec["B_over_A"] = rec["clock_B_floored_excess"] / rec["clock_A_spearman_dist"]
        pairs.append(rec)
        print(f"  {k}: A {rec['clock_A_spearman_dist']:.4f}  B {rec['clock_B_floored_excess']:.4f}  in/out {rec['in_out_ratio']:.3f}", flush=True)
    t = np.array([p["time_Ma"] for p in pairs])
    col = lambda key: np.array([p[key] for p in pairs])      # noqa: E731
    vs_time = {key: rho(col(key), t) for key in ("clock_A_spearman_dist", "clock_A_pearson_dist", "clock_A_euclidean",
                                                  "clock_B_floored_excess", "median_in_span_sq", "median_out_span_sq",
                                                  "in_out_ratio", "B_over_A")}
    rAB = rho(col("clock_A_spearman_dist"), col("clock_B_floored_excess"))
    rAB_alt = {m: rho(col(f"clock_A_{m}"), col("clock_B_floored_excess")) for m in ("pearson_dist", "euclidean")}
    ba = col("B_over_A")
    levels = {str(lv): [float(ba[t == lv].min()), float(ba[t == lv].max())] for lv in (28.82, 42.9)}
    one = rAB >= 0.9 and abs(vs_time["B_over_A"]) < 0.5
    two_trig = {"rho_AB_below_0.8": rAB < 0.8, "abs_rho_BA_time_ge_0.8": abs(vs_time["B_over_A"]) >= 0.8,
                "abs_rho_inout_time_ge_0.8": abs(vs_time["in_out_ratio"]) >= 0.8}
    reading = ("one-clock condition met" if one else
               "two-clock condition met on Jorstad (needs replication in direction on the R1 dataset)" if any(two_trig.values()) else
               "neither condition met")
    res = {"types": types, "n_types": len(types), "pairs": pairs,
           "rho_vs_time": vs_time, "rho_A_B": rAB, "rho_A_B_alternative_A": rAB_alt,
           "B_over_A_range_within_levels": levels, "two_clock_triggers": two_trig,
           "direction_of_triggers": {"rho_AB": rAB, "rho_BA_time": vs_time["B_over_A"], "rho_inout_time": vs_time["in_out_ratio"]},
           "jorstad_reading": reading,
           "verdict_now": "indeterminate pending the retina set (no second dataset yet)",
           "note": "times from gate2/prep0_divergence_times.csv (TimeTree medians); 4 distinct times, ceiling 0.953"}
    json.dump(res, open(HERE / "r4_two_clocks.json", "w"), indent=1)
    print(json.dumps({k: res[k] for k in ("rho_vs_time", "rho_A_B", "rho_A_B_alternative_A", "B_over_A_range_within_levels",
                                          "two_clock_triggers", "jorstad_reading")}, indent=1))


if __name__ == "__main__":
    main()
