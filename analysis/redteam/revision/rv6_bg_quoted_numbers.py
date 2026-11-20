"""Brief 4, RV6: every quoted basal-ganglia number, in log1p CP10K of the recovered counts.

PLAN.md (brief 4 block, commit 11b1ca7): repeat Gate 3's R3 exactly (items 1 to 18), same scripts, same mirror
method, same seeds, same permutation counts, with the RV5 log1p CP10K mirror as input; three columns per item.

Nothing is re-implemented. The R3 driver (analysis/redteam/gate3/r3_transform_policy.py) is imported unchanged
and three of its module variables are pointed at new locations: M1 (the mirror the deposit's scripts run in),
LOGS and ROOT. Its run_log1p() then runs the deposit's own scripts, byte-identical copies, in the same order
and with the same arguments as in Gate 3. Its collector functions build the three columns:
  as_distributed   the deposit's files (~/cellwarp_plans/cellwarp-basal-ganglia, commit bf562d2), computed on
                   the matrix as distributed, which stores log2(1 + [ln(1 + CPM) rescaled to sum 1e6])
  gate3_mirror     data/redteam_gate3/r3/mirror_log1p, Gate 3's rescaling of that matrix (ln(1 + (2^x - 1)/100))
  recovered_counts data/revision/bg_mirror_counts_log1p, log1p CP10K of the integer counts recovered in RV5
One addition: the deposit does not hold the output of block1_w1a.py (the Layer 1 half of item 17; Gate 3 quoted
the paper for that cell). It is computed here on the matrix as distributed, in a second mirror whose data files
are symlinks to the deposit's (r3's build(..., "log2")), together with gate1_layer1.py as a check of the method.

Stages:
  precheck   RV5's gate passed (PLAN.md as amended by amendment 1, commit 4e783e3) and its mirror is present;
             scripts identical to R3's; types the mirror will retain
  run        the R3 sequence in the new mirror (about 1 h 50 min; resumable, a finished step is skipped)
  collect    rv6_bg_quoted_numbers.json and the three-column table (printed as markdown)

Usage (repo root):  .venv/bin/python analysis/redteam/revision/rv6_bg_quoted_numbers.py <stage>
"""
import importlib.util, io, json, os, re, resource, sys, time
from pathlib import Path

sys.dont_write_bytecode = True
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUTJ = HERE / "rv6_bg_quoted_numbers.json"
RV5J = HERE / "rv5_bg_counts_recovery.json"
ROOT = (REPO / "data/revision/rv6").resolve()
NEW = (REPO / "data/revision/bg_mirror_counts_log1p").resolve()
ASD = ROOT / "mirror_as_distributed"
OLD = (REPO / "data/redteam_gate3/r3/mirror_log1p").resolve()
LOGS = ROOT / "logs"


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


r3 = load("r3_transform_policy", REPO / "analysis/redteam/gate3/r3_transform_policy.py")
DEP = r3.DEP
r3.ROOT, r3.M1, r3.LOGS = ROOT, NEW, LOGS          # the only changes: where the unmodified driver runs and logs
BGP, SCH, KS = r3.BGP, r3.SCH, ("k1", "k3", "k5")
FLOOR = 1.0001e-4                                  # R3's test for "p at the floor" (the floor is 1/10001)
LABEL = {"Human_Macaque": "Human-Macaque", "Human_Marmoset": "Human-Marmoset", "Macaque_Marmoset": "Macaque-Marmoset"}


def tilde(p):
    return str(p).replace(str(Path.home()), "~")


def retained_types(root):
    """Types each pair will retain: >= 100 nuclei per species in the mirror's pseudobulk (bg_common.centroids_for)."""
    pb = np.load(root / "analysis/hmba_data/pseudobulk_recon.npz", allow_pickle=True)
    nG, cnt, groups, dsp = int(pb["nG"]), pb["count"], [str(g) for g in pb["groups"]], [str(s) for s in pb["donor_species"]]
    per = {}
    for sp_ in ("Human", "Macaque", "Marmoset"):
        tot = sum(cnt[i * nG:(i + 1) * nG] for i, s in enumerate(dsp) if s == sp_)
        per[sp_] = {g for g, c in zip(groups, tot) if c >= 100}
    return {f"{a}_{b}": sorted(per[a] & per[b]) for a, b in r3.PAIRS}


def deposit_types():
    return {pr: sorted(x["cell_type"] for x in json.load(open(DEP / f"analysis/bg/results/layer2_results_{pr}.json"))["per_type_n"]) for pr in BGP}


# ------------------------------------------------------------------------------------------------ precheck
def precheck():
    rv5 = json.load(open(RV5J))
    g = rv5["gate_summary"]
    if not (g.get("amended_gate") and g["amended_gate"]["passes"]):
        raise SystemExit("RV5's gate (PLAN.md as amended, amendment 1) has not passed: RV6 does not run")
    out = {"rv5_gate": g, "rv5_nuclei_dropped": rv5["mirror"]["nuclei_dropped"], "mirror": tilde(NEW),
           "mirror_h5ad_sha256": rv5["mirror"]["h5ad_sha256"],
           "scripts_identical_to_r3": rv5["mirror"]["tree"]["identical_to_the_scripts_gate3_r3_ran"]}
    scripts = {p.name: r3.sha(p) for p in sorted((NEW / "analysis/bg").glob("*.py"))}
    dep = {p.name: r3.sha(p) for p in sorted((DEP / "analysis/bg").glob("*.py"))}
    recorded = json.load(open(REPO / "data/redteam_gate3/r3/mirror.json"))["script_sha256"]
    out["scripts"] = {"n": len(scripts), "identical_to_deposit": scripts == dep, "identical_to_r3_record": scripts == recorded,
                      "r3_driver_sha256": r3.sha(REPO / "analysis/redteam/gate3/r3_transform_policy.py")}
    want, have = deposit_types(), retained_types(NEW)
    out["retained_types"] = {pr: {"deposit": len(want[pr]), "mirror": len(have[pr]), "identical": want[pr] == have[pr]} for pr in BGP}
    # the matrix as distributed, for the cell of item 17 that the deposit does not hold
    rec = r3.build(ASD, "log2")
    out["as_distributed_mirror"] = {"path": tilde(ASD), "scripts_identical_to_r3_record": rec == recorded,
                                    "data": "symlinks to the deposit's h5ad and pseudobulk files"}
    json.dump(out, open(ROOT / "precheck.json", "w"), indent=1)
    print(json.dumps(out, indent=1))
    if not (out["scripts"]["identical_to_deposit"] and out["scripts"]["identical_to_r3_record"]):
        raise SystemExit("scripts differ from the deposit's or from the ones R3 ran: stop")
    if not all(v["identical"] for v in out["retained_types"].values()):
        raise SystemExit("stop point 3: the mirror would retain different types from the deposit's")


# ------------------------------------------------------------------------------------------------ run
def run():
    t0 = time.time()
    ROOT.mkdir(parents=True, exist_ok=True)
    r3.run(ASD, ["analysis/bg/gate1_layer1.py", "analysis/hmba_data/pseudobulk_recon.npz"], "gate1_layer1")
    r3.run(ASD, ["analysis/bg/block1_w1a.py"], "block1_w1a")
    r3.run_log1p()                                  # the R3 sequence, unchanged, in the new mirror
    steps = {}
    for f in sorted(LOGS.glob("*.log")):
        txt = f.read_text()
        m = re.search(r"exit (\d+) after (\d+)s", txt)
        steps[f.stem] = {"exit": int(m.group(1)) if m else None, "seconds": int(m.group(2)) if m else None, "ok": "STEP-OK" in txt}
    have, want = {}, deposit_types()
    for pr in BGP:
        j = json.load(open(NEW / f"analysis/bg/results/layer2_results_{pr}.json"))
        have[pr] = sorted(x["cell_type"] for x in j["per_type_n"])
    out = {"steps": steps, "all_ok": all(s["ok"] for s in steps.values()), "n_steps": len(steps),
           "retained_types": {pr: {"deposit": len(want[pr]), "run": len(have[pr]), "identical": want[pr] == have[pr]} for pr in BGP},
           "wall_seconds_this_invocation": round(time.time() - t0, 1),
           "sum_of_step_seconds": int(sum(s["seconds"] or 0 for s in steps.values())),
           "peak_rss_gib_largest_child": round(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / (2**30 if sys.platform == "darwin" else 2**20), 2),
           "omp_num_threads": "4 (set by the R3 driver)"}
    json.dump(out, open(ROOT / "run.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "steps"}, indent=1))
    if not all(v["identical"] for v in out["retained_types"].values()):
        raise SystemExit("stop point 3: retained types differ from the deposit's")


# ------------------------------------------------------------------------------------------------ collect
def side(root, layer1_restricted_root=None):
    """One column, with r3_transform_policy.collect's own functions (collect() itself writes Gate 3's JSON, so it is not called)."""
    b = r3.layer2_block(root)
    rec = {"layer2": b, "s14": r3.s14(b), "w0_marker": r3.marker_fraction(b, "W0_unscaled"), "w2_marker": r3.marker_fraction(b, "W2_schemeB"),
           "mulatta": r3.mulatta(root, b), "lowN": r3._j(root, "analysis/bg/results/layer2_lowN_robustness.json"),
           "length_regression": {pr: r3._j(root, f"analysis/bg/results/layer2_length_regression_{pr}.json") for pr in BGP}}
    rec["l2resid_master"] = (root / "analysis/bg/results/l2resid_master_table.csv").read_text()
    rec["l2resid_marker_rho"] = (root / "analysis/bg/results/l2resid_marker_rho.csv").read_text()
    onto = r3._j(root, "analysis/bg/results/ontology_restriction_results.json")
    rec["ontology_summary"], rec["ontology_cells"], rec["ontology_strata"] = onto["summary"], onto["cells"], onto["strata"]
    rec["ontology_details"] = r3.ontology_details(onto["cells"])
    rec["l2resid_details"] = r3.l2resid_details(rec["l2resid_master"], rec["l2resid_marker_rho"])
    rec["layer1"] = r3._j(root, "analysis/bg/results/gate1_recon_results.json")
    rec["layer1_restricted"] = r3._j(layer1_restricted_root or root, "analysis/bg/results/block1_w1a_results.json")
    return rec


def r_(x, n=3):
    return None if x is None else round(float(x), n)


def items(rec):
    """Every statement of R3's items 1 to 18: the value, and whether the statement holds as the paper words it."""
    b, rows = rec["layer2"], rec["s14"]["rows"]
    post, cells = [r for r in rows if r["arm"] == "post"], rows
    L = lambda pr, sc, kk: b[pr][sc]["layer2"][kk]
    trip = [(pr, sc, kk) for pr in BGP for sc in SCH for kk in KS]
    comp = [L(*t)["S_post"] < L(*t)["S_pre"] for t in trip]
    st = {}

    def put(key, item, quoted, value, holds, kind):
        st[key] = {"item": item, "quoted": quoted, "value": value, "holds": None if holds is None else bool(holds), "kind": kind}

    # item 1: the replication sentence, by PLAN.md's rule (unscaled, k = 5: p_post < 0.05 and post below pre)
    rep = {pr: {"S_pre": L(pr, "W0_unscaled", "k5")["S_pre"], "S_post": L(pr, "W0_unscaled", "k5")["S_post"],
                "null_mean_post": L(pr, "W0_unscaled", "k5")["null_mean_post"], "p_post": L(pr, "W0_unscaled", "k5")["p_post"]} for pr in BGP}
    for pr, v in rep.items():
        v["replicates"] = bool(v["p_post"] < 0.05 and v["S_post"] < v["S_pre"])
    n_rep = sum(v["replicates"] for v in rep.values())
    put("1", 1, "the decomposition replicates across three primate pairs / in all three", {"pairs_replicating": n_rep, "of": 3, "per_pair": rep,
        "not_replicating": [LABEL[pr] for pr, v in rep.items() if not v["replicates"]]}, n_rep == 3, "universal")
    # item 2 (invariant)
    nt = [b[pr]["n_types"] for pr in BGP]
    put("2", 2, "52 to 55 matched cell types", nt, nt == [55, 52, 52], "invariant")
    # item 3 (invariant)
    lo, hi = min(b[pr]["per_type_n_min"] for pr in BGP), max(b[pr]["per_type_n_max"] for pr in BGP)
    mm = [b["Macaque_Marmoset"]["per_type_n_min"], b["Macaque_Marmoset"]["per_type_n_max"]]
    put("3", 3, "per-type counts 108 to 145,491; macaque-marmoset 110 to 83,269", {"all_pairs": [lo, hi], "Macaque_Marmoset": mm},
        [lo, hi] == [108, 145491] and mm == [110, 83269], "invariant")
    # item 4: 18 post-rotation tests, 36 cells
    put("4a", 4, "in every pair, at every k, the rotation compresses the covariance axis (post below pre)",
        {"compressed": int(sum(comp)), "of": 18, "not_compressed": [f"{LABEL[t[0]]}|{t[1]}|{t[2]}" for t, c in zip(trip, comp) if not c]}, all(comp), "universal")
    above = [r["S"] > r["null_mean"] and r["p"] < 0.05 for r in post]
    put("4b", 4, "each post-rotation statistic beyond its permutation null",
        {"post_tests_above_null_p_lt_0.05": int(sum(above)), "of": 18, "post_tests_p_at_floor": int(sum(r["p"] <= FLOOR for r in post)),
         "largest_p_post": max(r["p"] for r in post), "failing": [f"{LABEL[r['pair']]}|{r['scheme']}|k{r['k']}" for r, a in zip(post, above) if not a]},
        all(above), "universal")
    put("4c", 4, "all p < 10^-4 (36 cells: 3 pairs x 2 weightings x 3 k x pre and post)",
        {"cells_p_lt_1e-4": int(sum(r["p"] < 1e-4 for r in cells)), "of": 36, "cells_p_lt_0.05": int(sum(r["p"] < 0.05 for r in cells)),
         "largest_p": max(r["p"] for r in cells), "largest_p_pre": max(r["p"] for r in cells if r["arm"] == "pre"),
         "not_below_1e-4": [f"{LABEL[r['pair']]}|{r['scheme']}|k{r['k']}|{r['arm']} p={r['p']:.4g}" for r in cells if not r["p"] < 1e-4]},
        all(r["p"] < 1e-4 for r in cells), "universal")
    # item 5 (invariant)
    part = (rec["layer1_restricted"] or {}).get("partition")
    put("5", 5, "six M. mulatta donors (382,079 nuclei), two M. nemestrina donors (166,202 nuclei, 30.3%)",
        None if part is None else {"mulatta_donors": len(part["mulatta"]), "n_mulatta": part["n_mulatta"], "nemestrina_donors": len(part["nemestrina"]),
                                   "n_nemestrina": part["n_nemestrina"], "frac_nemestrina": r_(part["frac_nemestrina"], 4)},
        None if part is None else (len(part["mulatta"]), part["n_mulatta"], len(part["nemestrina"]), part["n_nemestrina"]) == (6, 382079, 2, 166202), "invariant")
    # item 6: M. mulatta restriction
    mu = rec["mulatta"]
    mb, mrows = mu["block"], mu["s14"]["rows"]
    mtrip = [(pr, sc, kk) for pr in mb for sc in SCH for kk in KS]
    mcomp = [mb[pr][sc]["layer2"][kk]["S_post"] < mb[pr][sc]["layer2"][kk]["S_pre"] for pr, sc, kk in mtrip]
    mabove = [r["S"] > r["null_mean"] and r["p"] < 0.05 for r in mrows if r["arm"] == "post"]
    put("6a", 6, "the restriction reproduces the compression at every k under both weightings, post above its null",
        {"compressed": int(sum(mcomp)), "of": 12, "post_above_null_p_lt_0.05": int(sum(mabove))}, all(mcomp) and all(mabove), "universal")
    put("6b", 6, "every permutation p at its floor (24 cells: 2 pairs x 2 weightings x 3 k x pre and post)",
        {"cells_p_at_floor": int(sum(r["p"] <= FLOOR for r in mrows)), "of": 24, "largest_p": max(r["p"] for r in mrows)},
        all(r["p"] <= FLOOR for r in mrows), "universal")
    n_str = int(mu["stronger_under_restriction"].split()[0])
    put("6c", 6, "compression marginally stronger under restriction in eleven of twelve comparisons",
        {"stronger": n_str, "of": 12, "alternative_definitions": mu["alternatives"]}, n_str == 11, "count")
    # items 7, 8: canonical-marker rank-1 drivers
    w0 = [[rec["w0_marker"][pr]["marker"], rec["w0_marker"][pr]["n_types"]] for pr in BGP]
    put("7", 7, "under unscaled weighting the rank-1 CPC1 driver was never a canonical identity marker (fractions 0)", w0,
        all(v[0] == 0 for v in w0), "universal")
    w2 = [[rec["w2_marker"][pr]["marker"], rec["w2_marker"][pr]["n_types"]] for pr in BGP]
    put("8a", 8, "standardized: 18 of 55, 7 of 52, 5 of 52", w2, w2 == [[18, 55], [7, 52], [5, 52]], "value")
    put("8b", 8, "a minority in every pair", w2, all(2 * v[0] < v[1] for v in w2), "universal")
    # item 9
    mw2 = [[mu["w2_marker"][pr]["marker"], mu["w2_marker"][pr]["n_types"]] for pr in mu["w2_marker"]]
    put("9a", 9, "restriction raises these fractions to 25 of 54 and 8 of 51", mw2, mw2 == [[25, 54], [8, 51]], "value")
    pooled = {pr: rec["w2_marker"][pr]["marker"] / rec["w2_marker"][pr]["n_types"] for pr in mu["w2_marker"]}
    rises = [mu["w2_marker"][pr]["marker"] / mu["w2_marker"][pr]["n_types"] > pooled[pr] for pr in mu["w2_marker"]]
    put("9b", 9, "the fractions rise under restriction (in each of the two pairs)", {"rises": int(sum(rises)), "of": 2,
        "pooled": {pr: r_(v, 4) for pr, v in pooled.items()}, "restricted": {pr: r_(mu["w2_marker"][pr]["marker"] / mu["w2_marker"][pr]["n_types"], 4) for pr in mu["w2_marker"]}},
        all(rises), "universal")
    kc = mu["k_retained_change"]
    put("9c", 9, "the retained subspace dimension under standardization falls by one in each pair",
        {pr: kc[pr] for pr in kc}, all(kc[pr]["W2_schemeB"] == -1 for pr in kc), "universal")
    mn = [mb[pr]["n_types"] for pr in mb]
    put("9d", 9, "one type falls below the 100-cell threshold, leaving 54 and 51 matched types", mn, mn == [54, 51], "invariant")
    # item 10 (invariant)
    stt = rec["ontology_strata"]
    put("10", 10, "every name resolves (55/55, 52/52, 52/52); strict 24, 20, 20; permissive 50, 48, 48",
        {"resolve": [bool(stt[pr]["all_names_resolve_in_cluster_annotation_term"]) for pr in BGP], "n_types": [stt[pr]["n_types"] for pr in BGP],
         "strict": [stt[pr]["strict_corroborated"] for pr in BGP], "permissive": [stt[pr]["permissive_corroborated"] for pr in BGP]},
        all(stt[pr]["all_names_resolve_in_cluster_annotation_term"] for pr in BGP) and [stt[pr]["strict_corroborated"] for pr in BGP] == [24, 20, 20]
        and [stt[pr]["permissive_corroborated"] for pr in BGP] == [50, 48, 48], "invariant")
    # items 11, 12: strict ontology restriction
    oc = [c for c in rec["ontology_cells"] if c["reading"] == "strict"]
    od, osum = rec["ontology_details"], rec["ontology_summary"]
    put("11a", 11, "above a permutation null built on the restricted subset in all 36 cells, each at the floor",
        {"above_own_null": od["above_own_null"], "of": od["n_cells"], "restricted_p_at_floor": int(sum(c["restricted_p"] <= FLOOR for c in oc)),
         "largest_restricted_p": max(c["restricted_p"] for c in oc)}, od["above_own_null"] == 36 and all(c["restricted_p"] <= FLOOR for c in oc), "universal")
    put("11b", 11, "in 34 of those 36 the margin is wider under restriction; the two exceptions narrow by 0.003 and 0.004",
        {"margin_wider": od["margin_wider"], "of": od["n_cells"], "narrowing_exceptions": [r_(x, 4) for x in od["narrowing_exceptions"]]},
        od["margin_wider"] == 34, "count")
    rk = od["restriction_raises_S_by_k"]
    g = lambda d, k: d[k] if k in d else d[str(k)]
    low1 = int(sum(c["restricted_S"] < c["full_S"] for c in oc if c["k"] == 1))
    put("12a", 12, "at k = 5 the restriction raises S in 11 of 12", {"raises": g(rk, 5)["restriction_raises_S"], "of": 12}, g(rk, 5)["restriction_raises_S"] == 11, "count")
    put("12b", 12, "at k = 1 it lowers S in 11 of 12", {"lowers": low1, "of": 12}, low1 == 11, "count")
    dc = osum["direction_counts_by_k"]
    put("12c", 12, "non-corroborated types carry higher S at k = 1 in 11 of 12", {"non_corroborated_higher": g(dc, 1)["non_corroborated_higher"], "of": 12},
        g(dc, 1)["non_corroborated_higher"] == 11, "count")
    put("12d", 12, "corroborated types carry higher S at k = 5 in 11 of 12", {"corroborated_higher": g(dc, 5)["corroborated_higher"], "of": 12},
        g(dc, 5)["corroborated_higher"] == 11, "count")
    sh = od["largest_shift_in_k5_pre_margins"]
    put("12e", 12, "largest shift 0.16 of a margin at k >= 3 and 0.25 at k = 1", {"k>=3": r_(sh["k>=3"], 3), "k=1": r_(sh["k=1"], 3)},
        r_(sh["k>=3"], 2) == 0.16 and r_(sh["k=1"], 2) == 0.25, "value")
    # item 13: length residualization
    ld = rec["l2resid_details"]
    put("13a", 13, "post-rotation S shifts by at most 0.06 (mostly <= 0.02)", {"max_abs_dS_post": ld["max_abs_dS_post"],
        "share_le_0.02": r_(ld["share_abs_dS_post_le_0.02"], 3), "rows": ld["n_rows_logc_primate"]},
        r_(ld["max_abs_dS_post"], 2) <= 0.06 and ld["share_abs_dS_post_le_0.02"] > 0.5, "universal")
    put("13b", 13, "continues to clear its null at p < 10^-4 wherever the un-residualized statistic did", bool(ld["resid_clears_null_where_base_did"]),
        ld["resid_clears_null_where_base_did"], "universal")
    mk = pd.read_csv(io.StringIO(rec["l2resid_marker_rho"]))
    mk = mk[(mk["pair"] != "Human-Mouse") & (mk["transform"] == "logc")]
    cmp_ = [(float(r[f"baseline_rho_cpc1_{m}"]), float(r[f"resid_rho_{m}"])) for _, r in mk.iterrows() for m in ("transcript", "span") if pd.notna(r[f"resid_rho_{m}"])]
    fell = int(sum(rs < bs for bs, rs in cmp_))
    put("13c", 13, "the loading-length correlation collapses from about 0.24-0.33 to about 0.05-0.11, confirming the direction was removed",
        {"baseline_range": ld["loading_length_rho_base_range"], "residualized_range": ld["loading_length_rho_resid_range"],
         "comparisons_where_it_falls": fell, "of": len(cmp_)},
        fell == len(cmp_) and ld["loading_length_rho_resid_range"][1] < ld["loading_length_rho_base_range"][0], "universal")
    # items 14, 15: low-n robustness
    ln = rec["lowN"]["pairs"]
    n500 = [ln[pr]["W0_unscaled"]["n_ge_500"]["n_types"] for pr in BGP]
    put("14", 14, "42/55, 37/52, 39/52 types have >= 500 cells in both species", n500, n500 == [42, 37, 39], "invariant")
    lw = [(pr, sc, ln[pr][sc]["n_ge_500"]) for pr in BGP for sc in SCH]
    okl = [v["S_post"] < v["S_pre"] and v["p_post"] < 1e-4 for _, _, v in lw]
    put("15", 15, "restricting to those types leaves the compression and its significance unchanged in all three pairs and both weightings (k = 5: post below pre, all p < 10^-4)",
        {"holding": int(sum(okl)), "of": 6, "largest_p_post": max(v["p_post"] for _, _, v in lw)}, all(okl), "universal")
    # item 16: S14 Table
    s = rec["s14"]
    put("16a", 16, "k = 1 carries the smallest margin in all twelve pair, weighting and rotation-arm combinations",
        {"k1_smallest": s["k1_smallest_margin_in_n_of_12"], "of": 12}, s["k1_smallest_margin_in_n_of_12"] == 12, "universal")
    put("16b", 16, "the smallest of them 0.014 (Human-Marmoset, unscaled, post-rotation) against a largest of 0.316",
        {"smallest_k1_margin": r_(s["smallest_k1_margin"][1], 4), "cell": s["smallest_k1_margin"][0], "largest_margin": r_(s["largest_margin"], 4)},
        s["smallest_k1_margin"][0] == "Human_Marmoset|W0_unscaled|post" and r_(s["smallest_k1_margin"][1], 3) == 0.014 and r_(s["largest_margin"], 3) == 0.316, "value")
    put("16c", 16, "retained joint-PCA dimension p (S14 Table)", {sc: [b[pr][sc]["k_retained"] for pr in BGP] for sc in SCH},
        {sc: [b[pr][sc]["k_retained"] for pr in BGP] for sc in SCH} == {"W0_unscaled": [37, 40, 39], "W2_schemeB": [48, 49, 47]}, "value")
    # item 17: Layer 1
    l1, l1r = rec["layer1"], rec["layer1_restricted"]
    v17 = {"obs_null_pooled": r_(l1["T1"]["obs_null_ratio"], 4), "k_pooled": l1["T1"]["k"], "top_type_pooled": l1["top_type"], "p_pooled": l1["T1"]["p_value"]}
    if l1r:
        v17.update({"obs_null_restricted": r_(l1r["restricted_T1"]["obs_null_ratio"], 4), "k_restricted": l1r["restricted_T1"]["k"],
                    "top_type_restricted": l1r["restricted_top_type"], "ranking_spearman": r_(l1r["rho_restricted_vs_unrestricted"], 4),
                    "n_types_restricted": l1r["restricted_T1"]["n"]})
    raw_r = l1r["restricted_T1"]["obs_null_ratio"] if l1r else None
    raw_rho = l1r["rho_restricted_vs_unrestricted"] if l1r else None
    put("17a", 17, "Layer 1 obs/null 0.360 pooled against 0.361 restricted", {k: v17.get(k) for k in ("obs_null_pooled", "obs_null_restricted")},
        r_(l1["T1"]["obs_null_ratio"], 3) == 0.360 and r_(raw_r, 3) == 0.361, "value")
    put("17b", 17, "the retained dimension unchanged at 37", {k: v17.get(k) for k in ("k_pooled", "k_restricted")},
        v17["k_pooled"] == 37 and v17.get("k_restricted") == 37, "value")
    put("17b2", 17, "the retained dimension unchanged (under restriction)", {k: v17.get(k) for k in ("k_pooled", "k_restricted")},
        v17["k_pooled"] == v17.get("k_restricted"), "universal")
    put("17c", 17, "the same type most divergent", {k: v17.get(k) for k in ("top_type_pooled", "top_type_restricted")},
        v17["top_type_pooled"] == v17.get("top_type_restricted"), "universal")
    put("17d", 17, "ranking Spearman 0.883", v17.get("ranking_spearman"), r_(raw_rho, 3) == 0.883, "value")
    # item 18: CPC1 loading against gene length
    lr = rec["length_regression"]
    v18 = {pr: {"transcript": r_(lr[pr]["W0_unscaled"]["canonical_transcript_length"]["pooled_rho"], 3), "span": r_(lr[pr]["W0_unscaled"]["genomic_span"]["pooled_rho"], 3),
                "standardized_transcript": r_(lr[pr]["W2_schemeB"]["canonical_transcript_length"]["pooled_rho"], 3),
                "standardized_span": r_(lr[pr]["W2_schemeB"]["genomic_span"]["pooled_rho"], 3)} for pr in BGP}
    hm, hraw = v18["Human_Macaque"], lr["Human_Macaque"]
    put("18a", 18, "pooled Spearman rho about 0.34 (canonical transcript length) and about 0.44 (genomic span)", v18,
        r_(hraw["W0_unscaled"]["canonical_transcript_length"]["pooled_rho"], 2) == 0.34 and r_(hraw["W0_unscaled"]["genomic_span"]["pooled_rho"], 2) == 0.44, "value")
    fr = [lr[pr]["W0_unscaled"][m]["per_type_frac_p_lt_0p05"] for pr in BGP for m in ("canonical_transcript_length", "genomic_span")]
    put("18b", 18, "per-type p < 0.05 in every type", {"pair_by_measure_with_every_type_p_lt_0.05": int(sum(f == 1.0 for f in fr)), "of": 6, "smallest_fraction": min(fr)},
        all(f == 1.0 for f in fr), "universal")
    put("18c", 18, "attenuating to rho about 0.24 under per-gene standardization", hm["standardized_transcript"],
        r_(hraw["W2_schemeB"]["canonical_transcript_length"]["pooled_rho"], 2) == 0.24, "value")
    return st


COLS = ("as_distributed", "gate3_mirror", "recovered_counts")
HEAD = {"as_distributed": "matrix as distributed", "gate3_mirror": "Gate 3 mirror", "recovered_counts": "recovered counts, log1p CP10K"}


def fmt(key, v):
    """A short text for one cell of the table."""
    if v is None:
        return "not available"
    f3 = lambda x: f"{x:.3f}"
    if key == "1":
        s = f"{v['pairs_replicating']} of 3 pairs; " + "; ".join(f"{LABEL[pr]} S {f3(d['S_pre'])} to {f3(d['S_post'])}, null {f3(d['null_mean_post'])}, p {d['p_post']:.1e}" for pr, d in v["per_pair"].items())
        return s
    if key == "2":
        return "/".join(map(str, v))
    if key == "3":
        return f"{v['all_pairs'][0]:,} to {v['all_pairs'][1]:,}; {v['Macaque_Marmoset'][0]:,} to {v['Macaque_Marmoset'][1]:,}"
    if key == "4a":
        return f"{v['compressed']} of 18" + (f" (not: {', '.join(v['not_compressed'])})" if v["not_compressed"] else "")
    if key == "4b":
        return f"{v['post_tests_above_null_p_lt_0.05']} of 18 above null at p < 0.05; {v['post_tests_p_at_floor']} of 18 at the floor; largest p {v['largest_p_post']:.1e}"
    if key == "4c":
        return f"{v['cells_p_lt_1e-4']} of 36 with p < 1e-4; {v['cells_p_lt_0.05']} of 36 with p < 0.05; largest p {v['largest_p']:.1e}"
    if key == "5":
        return f"{v['mulatta_donors']} donors, {v['n_mulatta']:,}; {v['nemestrina_donors']} donors, {v['n_nemestrina']:,} ({100 * v['frac_nemestrina']:.1f}%)"
    if key == "6a":
        return f"{v['compressed']} of 12 compressed; {v['post_above_null_p_lt_0.05']} of 12 above null"
    if key == "6b":
        return f"{v['cells_p_at_floor']} of 24 at the floor; largest p {v['largest_p']:.1e}"
    if key == "6c":
        return f"{v['stronger']} of 12"
    if key in ("7", "8a", "8b", "9a"):
        return ", ".join(f"{a}/{n}" for a, n in v)
    if key == "9b":
        return f"rises in {v['rises']} of 2"
    if key == "9c":
        return "; ".join(f"{LABEL[pr]} W2 {d['W2_schemeB']:+d}, W0 {d['W0_unscaled']:+d}" for pr, d in v.items())
    if key == "9d":
        return " and ".join(map(str, v))
    if key == "10":
        return f"{sum(v['resolve'])} of 3 pairs resolve fully; strict {'/'.join(map(str, v['strict']))}; permissive {'/'.join(map(str, v['permissive']))}"
    if key == "11a":
        return f"{v['above_own_null']} of 36 above; {v['restricted_p_at_floor']} of 36 at the floor"
    if key == "11b":
        return f"{v['margin_wider']} of 36; exceptions " + (", ".join(f"{x:+.3f}" for x in v["narrowing_exceptions"]) or "none")
    if key in ("12a", "12b", "12c", "12d"):
        return f"{[x for k_, x in v.items() if k_ != 'of'][0]} of 12"
    if key == "12e":
        return f"{v['k>=3']:.2f} (k >= 3); {v['k=1']:.2f} (k = 1)"
    if key == "13a":
        return f"max {v['max_abs_dS_post']:.3f}; {100 * v['share_le_0.02']:.0f}% <= 0.02"
    if key == "13b":
        return "clears" if v else "does not clear everywhere"
    if key == "13c":
        return f"{v['baseline_range'][0]:.3f}-{v['baseline_range'][1]:.3f} to {v['residualized_range'][0]:.3f}-{v['residualized_range'][1]:.3f}; falls in {v['comparisons_where_it_falls']} of {v['of']}"
    if key == "14":
        return ", ".join(map(str, v))
    if key == "15":
        return f"{v['holding']} of 6; largest p {v['largest_p_post']:.1e}"
    if key == "16a":
        return f"{v['k1_smallest']} of 12"
    if key == "16b":
        return f"{v['smallest_k1_margin']:.4f} ({v['cell'].replace('|', ', ')}); largest {v['largest_margin']:.3f}"
    if key == "16c":
        return "W0 " + "/".join(map(str, v["W0_unscaled"])) + "; W2 " + "/".join(map(str, v["W2_schemeB"]))
    if key == "17a":
        return f"{v['obs_null_pooled']:.3f} pooled; " + (f"{v['obs_null_restricted']:.3f} restricted" if v["obs_null_restricted"] is not None else "restricted not available")
    if key in ("17b", "17b2"):
        return f"{v['k_pooled']} pooled; {v['k_restricted']} restricted"
    if key == "17c":
        return f"{v['top_type_pooled']}; {v['top_type_restricted']}"
    if key == "17d":
        return f"{v:.3f}"
    if key == "18a":
        return "; ".join(f"{LABEL[pr]} {d['transcript']:.3f}, {d['span']:.3f}" for pr, d in v.items())
    if key == "18b":
        return f"{v['pair_by_measure_with_every_type_p_lt_0.05']} of 6 pair-by-measure sets have every type at p < 0.05"
    if key == "18c":
        return f"{v:.3f}"
    return json.dumps(v)


def collect():
    run_rec = json.load(open(ROOT / "run.json"))
    pre = json.load(open(ROOT / "precheck.json"))
    sides = {"as_distributed": side(DEP, ASD), "gate3_mirror": side(OLD), "recovered_counts": side(NEW)}
    # the collector against Gate 3's own JSON, for the two columns Gate 3 computed
    g3 = json.load(open(REPO / "analysis/redteam/gate3/r3_transform_policy.json"))
    same = {}
    for col, key in (("as_distributed", "deposit_log2"), ("gate3_mirror", "recomputed_log1p")):
        keys = [k for k in g3[key] if k in sides[col] and not (col == "as_distributed" and k == "layer1_restricted")]
        same[col] = {k: json.loads(json.dumps(sides[col][k], default=str)) == g3[key][k] for k in keys}
    # the as-distributed mirror against the deposit (method check on Layer 1)
    a, d = json.load(open(ASD / "analysis/bg/results/gate1_recon_results.json")), json.load(open(DEP / "analysis/bg/results/gate1_recon_results.json"))
    l1chk = {"max_abs_diff_T1": max(abs(a["T1"][k] - d["T1"][k]) for k in d["T1"]), "top_type_equal": a["top_type"] == d["top_type"],
             "ranking_spearman_vs_primary": a["ranking_spearman_vs_primary"]}
    its = {c: items(sides[c]) for c in COLS}
    table = []
    for key in its["recovered_counts"]:
        row = {"statement": key, "item": its["recovered_counts"][key]["item"], "quoted": its["recovered_counts"][key]["quoted"], "kind": its["recovered_counts"][key]["kind"]}
        for c in COLS:
            row[c] = {"value": its[c][key]["value"], "holds_as_worded": its[c][key]["holds"], "text": fmt(key, its[c][key]["value"])}
        h = {c: row[c]["holds_as_worded"] for c in COLS}
        row["verdict_differs_recovered_vs_as_distributed"] = bool(h["recovered_counts"] != h["as_distributed"])
        row["verdict_differs_recovered_vs_gate3_mirror"] = bool(h["recovered_counts"] != h["gate3_mirror"])
        row["verdict_differs_gate3_mirror_vs_as_distributed"] = bool(h["gate3_mirror"] != h["as_distributed"])
        table.append(row)
    rep = {c: its[c]["1"]["value"] for c in COLS}
    n_rep = rep["recovered_counts"]["pairs_replicating"]
    branch = ("all three pairs replicate: the sentence stays" if n_rep == 3 else
              f"exactly two replicate: the sentence says two of three and names the third ({', '.join(rep['recovered_counts']['not_replicating'])})" if n_rep == 2 else
              "fewer than two replicate: the sentence is removed from the abstract and the Results report what was found")
    rc = sides["recovered_counts"]
    post_rows = [r for r in rc["s14"]["rows"] if r["arm"] == "post"]
    restated = {"post_rotation_tests": {"n": 18, "compressed_post_below_pre": its["recovered_counts"]["4a"]["value"]["compressed"],
                                        "above_null_p_lt_0.05": its["recovered_counts"]["4b"]["value"]["post_tests_above_null_p_lt_0.05"],
                                        "p_at_floor": its["recovered_counts"]["4b"]["value"]["post_tests_p_at_floor"],
                                        "largest_p": max(r["p"] for r in post_rows),
                                        "by_weighting": {sc: {"compressed": int(sum(rc["layer2"][pr][sc]["layer2"][kk]["S_post"] < rc["layer2"][pr][sc]["layer2"][kk]["S_pre"] for pr in BGP for kk in KS)),
                                                              "above_null_p_lt_0.05": int(sum(r["S"] > r["null_mean"] and r["p"] < 0.05 for r in post_rows if r["scheme"] == sc)),
                                                              "largest_p": max(r["p"] for r in post_rows if r["scheme"] == sc), "of": 9} for sc in SCH},
                                        "by_k": {kk: {"compressed": int(sum(rc["layer2"][pr][sc]["layer2"][kk]["S_post"] < rc["layer2"][pr][sc]["layer2"][kk]["S_pre"] for pr in BGP for sc in SCH)),
                                                      "above_null_p_lt_0.05": int(sum(r["S"] > r["null_mean"] and r["p"] < 0.05 for r in post_rows if f"k{r['k']}" == kk)),
                                                      "largest_p": max(r["p"] for r in post_rows if f"k{r['k']}" == kk), "of": 6} for kk in KS}},
                "cells": {"n": 36, **{k: v for k, v in its["recovered_counts"]["4c"]["value"].items() if k != "of"}}}
    changed_items = sorted({r["item"] for r in table if r["verdict_differs_recovered_vs_as_distributed"]})
    per_type = {}
    for pr in BGP:
        j = json.load(open(NEW / f"analysis/bg/results/layer2_results_{pr}.json"))
        drv = {}
        for sc in SCH:
            df = pd.read_csv(NEW / f"analysis/bg/results/layer2_cpc1_drivers_{pr}_{sc}.csv")
            drv[sc] = df.to_dict(orient="records")
        per_type[pr] = {"per_type_n": j["per_type_n"], "cpc1_drivers": drv}
    rank = pd.read_csv(NEW / "analysis/bg/results/gate1_recon_ranking.csv").to_dict(orient="records")
    out = {"test": "RV6: every quoted basal-ganglia number, in log1p CP10K of the recovered counts",
           "plan": "analysis/redteam/revision/PLAN.md, brief 4 block (commit 11b1ca7)", "script": "analysis/redteam/revision/rv6_bg_quoted_numbers.py",
           "columns": {"as_distributed": tilde(DEP) + " (deposit, commit bf562d2; item 17's restricted Layer 1 from " + tilde(ASD) + ")",
                       "gate3_mirror": tilde(OLD), "recovered_counts": tilde(NEW)},
           "precheck": pre, "run": run_rec, "collector_equals_gate3_json": same, "as_distributed_layer1_check": l1chk,
           "replication_sentence": {"rule": "unscaled weighting, k = 5: p_post < 0.05 and S_post < S_pre, per pair", "by_column": rep, "branch": branch},
           "restated_counts_recovered": restated, "items_whose_verdict_differs_recovered_vs_as_distributed": changed_items,
           "statements_whose_verdict_differs_recovered_vs_as_distributed": [r["statement"] for r in table if r["verdict_differs_recovered_vs_as_distributed"]],
           "statements_whose_verdict_differs_recovered_vs_gate3_mirror": [r["statement"] for r in table if r["verdict_differs_recovered_vs_gate3_mirror"]],
           "table": table, "s14_rows": {c: sides[c]["s14"]["rows"] for c in COLS},
           "mulatta_s14_rows": {c: sides[c]["mulatta"]["s14"]["rows"] for c in COLS},
           "sides": {c: {k: v for k, v in sides[c].items() if k not in ("l2resid_master", "l2resid_marker_rho")} for c in COLS},
           "l2resid_tables_recovered": {"master": rc["l2resid_master"], "marker_rho": rc["l2resid_marker_rho"]},
           "per_type_recovered": per_type, "layer1_ranking_recovered": rank}
    json.dump(out, open(OUTJ, "w"), indent=1, default=str)
    print("collector equals Gate 3's JSON:", {c: all(v.values()) for c, v in same.items()}, "| differing keys:", {c: [k for k, ok in v.items() if not ok] for c, v in same.items()})
    print("as-distributed Layer 1 check:", l1chk)
    print("\nreplication sentence:", branch)
    print("items whose verdict differs (recovered vs as distributed):", changed_items)
    print("\n| # | statement | quoted in the paper | " + " | ".join(HEAD[c] for c in COLS) + " |\n|---|---|---|---|---|---|")
    for r in table:
        cells_ = []
        for c in COLS:
            t = r[c]["text"] + ("" if r[c]["holds_as_worded"] is None else (" [holds]" if r[c]["holds_as_worded"] else " [does not hold]"))
            if c != "as_distributed" and r[c]["holds_as_worded"] != r["as_distributed"]["holds_as_worded"]:
                t = "**" + t + "** (changed)"
            cells_.append(t)
        print(f"| {r['item']} | {r['statement']} | {r['quoted']} | " + " | ".join(cells_) + " |")


if __name__ == "__main__":
    stage = sys.argv[1] if len(sys.argv) > 1 else ""
    fn = {"precheck": precheck, "run": run, "collect": collect}.get(stage)
    if fn is None:
        raise SystemExit(__doc__)
    ROOT.mkdir(parents=True, exist_ok=True)
    fn()
