"""make_figure7.py -- copy for the revised figures (engineer brief 9). It draws Fig 5 of the paper.

Source:  analysis/conserved_contribution/make_figure7.py
Copied from: commit 8bb6415 (the source was last changed in 2a9842a, 2026-08-11; sha256 6d32c3689b13...)
The source is not edited and still writes figures/main/fig7_conserved_contribution.{pdf,png}.

Content of the four panels is unchanged (brief 9). Changes made in this copy
  1. The module-level script is two functions: compute(), which reads the data, and draw(), which draws into
     the five axes it is given at the size the figure is printed. Nothing is saved here; build_main_figures.py
     writes the files.
  2. Text is Arial at 8 points or more (titles, keys and annotations were 6 to 7 points). Mathtext is gone, so
     that Arial is the only font: C, n, D, rho and p are upright, and the exponent of the p in the title of
     panel C is a raised Arial text object of its own. The x label of panel D, which carried two subscripts
     (C_A, C_B), reads "Cross-half agreement of C (Spearman rho between donor halves A and B)".
  3. The keys of panels C and D stand under the axes instead of over the histograms, and the head room that
     was added for them is removed. The title of panel C is set in two lines, the second being the bound of
     the p. The definition of C under the figure is two lines.
  4. No typed values, and no value printed that was computed here. Every printed number is read from the
     result file that stores it (figure_values.json lists each). Where the source printed a number it had just
     recomputed, this copy prints the stored one and stops if the recomputed one differs from it:
        median percentile of the 73 master regulators     highN_tf_pvalues.json, expression_matched.obs_median (exact)
        medians of the two matched nulls                  highN_tf_pvalues.json, null_median of each arm: the run of
                                                          1,000,000 draws, the file rows T93 and T94 name (the 1,000
                                                          draws of each histogram agree with them at the two decimals
                                                          printed: 0.5412 against 0.5400, 0.7611 against 0.7611)
        donor-split median                                donor_stability_results.json, donor_split_cap10000.cross_half_C_spearman_median (to 1e-6: summation order)
        number of valid orthologs; of regulators          gate_results.json, n_valid; highN_tf_pvalues.json,
                                                          n_testable_tfs                                   (exact)
     The 35 in the definition of C is read from analysis/permutation_1M/results_1M.json; the 200 halves and the
     100 splits from donor_stability_results.json (n_split).
  5. C and mean expression are read from analysis/conserved_contribution/gene_conservation_core.csv, the table
     run_gate.py writes from gate_lib.build_gene_table(), instead of being recomputed from the centroids; the
     specificity of panel B is read from docs/supplementary_materials/table_S11_gene_conservation.csv (column
     tau), which equals the source's own computation to 1.1e-16. The joint bins of panel C still use the
     specificity computed as the source computes it, so that its seeded draws are the source's.
  6. What is still computed when the figure is drawn, as in the source, because no result file stores it:
     the 1,000 + 1,000 matched-null medians behind the two histograms of panel C (frozen sampler, seeds 42 and
     123); the 100 donor-split values behind the histogram of panel D (seeds 100 to 199); the decile means of
     panel B; the bin counts of panel A. Each printed number that summarises one of them is the stored one.
  7. Panel D needs the per-donor aggregates agg_{human,mouse}_cap10000.npz and their _groups.csv, which git
     ignores. They are read from analysis/conserved_contribution/donor_stability/ of this clone if they are
     there, otherwise in place from the same folder of the other clone (~/cellwarp), read-only. The check of the
     ceiling against the cell-split aggregates is kept and, as in the source, is skipped when those are absent.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import pandas as pd
from scipy import stats

import revfig_common as rc

ROOT = rc.ROOT
CC = ROOT / "analysis/conserved_contribution"
sys.path.insert(0, str(CC))                    # gate_lib
import gate_lib as G  # noqa: E402

FIG = "Fig 5"
F_CORE = "analysis/conserved_contribution/gene_conservation_core.csv"
F_S11 = "docs/supplementary_materials/table_S11_gene_conservation.csv"
F_GATE = "analysis/conserved_contribution/gate_results.json"
F_ROB = "analysis/conserved_contribution/robustness_results.json"
F_DON = "analysis/conserved_contribution/donor_stability/donor_stability_results.json"
F_HIGHN = "analysis/conserved_contribution/highN_tf_pvalues.json"
F_PRIMARY = "analysis/permutation_1M/results_1M.json"
AGG_NAMES = ["agg_human_cap10000.npz", "agg_human_cap10000_groups.csv", "agg_mouse_cap10000.npz",
             "agg_mouse_cap10000_groups.csv"]
AGG_DIRS = [CC / "donor_stability", Path.home() / "cellwarp/analysis/conserved_contribution/donor_stability"]


def aggregate_dir():
    for d in AGG_DIRS:
        if all((d / n).is_file() for n in AGG_NAMES):
            return d
    return None


def compute():
    """Everything the four panels draw. Printed values are read from result files; see the header."""
    D = {}
    # ---- the gene table (stored), and the specificity (stored)
    core = rc.load_csv(F_CORE)
    valid = core.dropna(subset=["C_pearson"]).reset_index(drop=True)
    C = valid["C_pearson"].values
    me = valid["mean_expression"].values
    n = len(valid)
    s11 = rc.load_csv(F_S11).set_index("gene_id").loc[valid["gene_id"]]
    tau_stored = s11["tau"].values
    rc.log_value(FIG, "A, B, C", "conservation score C of the valid orthologs (histogram of A, y of both plots of B, "
                 "percentile ranks of C)", "(drawn, not printed)", F_CORE, "C_pearson, rows where it is defined",
                 rc.array_summary(C), kind="csv_column", column="C_pearson", where=None, dropna=True)
    rc.log_value(FIG, "B", "mean expression of the valid orthologs (x of the left plot)", "(drawn, not printed)",
                 F_CORE, "mean_expression, rows where C_pearson is defined", rc.array_summary(me), kind="csv_column",
                 column="mean_expression", where=None, dropna_on="C_pearson")
    rc.log_value(FIG, "B", "specificity Tau of the valid orthologs (x of the right plot)", "(drawn, not printed)",
                 F_S11, "tau, the genes with a defined C in the order of gene_conservation_core.csv",
                 rc.array_summary(tau_stored), kind="csv_column", column="tau", where=None,
                 order_of=F_CORE, dropna_on="C_pearson")

    # the source's own specificity, from the centroids: used for the joint bins only, and compared with S11
    h_cent, _ = G.load_centroids()
    Hc = h_cent[valid["gene_id"]].values
    Tau = np.array([np.sum(1 - Hc[:, j] / Hc[:, j].max()) / (Hc.shape[0] - 1) if Hc[:, j].max() > 0 else np.nan
                    for j in range(n)])
    if float(np.nanmax(np.abs(Tau - tau_stored))) > 1e-12:
        raise SystemExit("STOP: the tau column of S11 Table is not the specificity the source computes")

    n_valid, D["t_n"] = rc.read_json(FIG, "A", "number of valid orthologs (title)", F_GATE, ["n_valid"], "comma")
    if n_valid != n:
        raise SystemExit("STOP: the number of genes with a defined C is not gate_results.json n_valid")
    D["q75"], D["t_q75"] = rc.read_json(FIG, "A", "upper quartile of C (dashed line and label)", F_GATE,
                                        ["thresholds", "q75"], "f2")
    D["q25"], D["t_q25"] = rc.read_json(FIG, "A", "lower quartile of C (dashed line and label)", F_GATE,
                                        ["thresholds", "q25"], "f2")
    _, D["t_dip"] = rc.read_json(FIG, "A", "Hartigan dip statistic D (title)", F_ROB, ["dip_D"], "f3", row="T92")
    _, D["t_rho_expr"] = rc.read_json(FIG, "B", "Spearman rho of C with mean expression (title)", F_GATE,
                                      ["check2", "spearman_C_vs_expr"], "f2")
    _, D["t_rho_tau"] = rc.read_json(FIG, "B", "Spearman rho of C with specificity (title)", F_ROB, ["rho_C_tau"], "f2")

    # ---- C percentile rank and master-regulator positions
    C_rank = stats.rankdata(C) / n
    sym2pos = {s: i for i, s in enumerate(valid["symbol"].values)}
    tf_pos = np.array(sorted({sym2pos[s] for s in G.POSITIVE_CONTROL_TFS if s in sym2pos}))
    tf_obs_median = float(np.median(C_rank[tf_pos]))
    n_tf, D["t_n_tf"] = rc.read_json(FIG, "C", "number of master regulators in the gene space (title)", F_HIGHN,
                                     ["n_testable_tfs"], "int", row="T93")
    tf_stored, D["t_tf"] = rc.read_json(FIG, "C", "median C percentile of the master regulators (orange line, its "
                                        "label and the key)", F_HIGHN, ["expression_matched", "obs_median"], "f2",
                                        row="T93")
    if n_tf != len(tf_pos) or tf_obs_median != tf_stored:
        raise SystemExit(f"STOP: the regulators' median percentile recomputed here ({tf_obs_median!r}, "
                         f"{len(tf_pos)} genes) is not the stored one ({tf_stored!r}, {n_tf})")

    # ---- C: matched-null median-percentile distributions (regenerated, seeded, as in the source)
    bins = G.expr_bins(me, n_bins=20)

    def jbin(v, k):
        r = stats.rankdata(v, method="ordinal")
        return np.minimum((r - 1) * k // len(r), k - 1)

    jbins = jbin(me, 10) * 10 + jbin(np.nan_to_num(Tau, nan=np.nanmedian(Tau)), 10)
    rng = np.random.default_rng(42)
    null_e = np.array([np.median(C_rank[d]) for d in G.matched_draws(tf_pos, bins, 1000, rng)])
    rng = np.random.default_rng(123)
    null_j = np.array([np.median(C_rank[d]) for d in G.matched_draws(tf_pos, jbins, 1000, rng)])
    # The medians printed in the key are those of the file the rows T93 and T94 name (the run of 1,000,000 draws).
    # The two histograms are 1,000 draws each, regenerated as the source regenerates them; the build stops if
    # the median of either differs from the printed one at the two decimals printed.
    e_stored, D["t_null_e"] = rc.read_json(FIG, "C", "median of the expression-matched null (key)", F_HIGHN,
                                           ["expression_matched", "null_median"], "f2", row="T93")
    j_stored, D["t_null_j"] = rc.read_json(FIG, "C", "median of the null matched on expression and specificity (key)",
                                           F_HIGHN, ["joint_expr_tau_matched", "null_median"], "f2", row="T94")
    for name, arr, seed, stored, t in (("expression-matched", null_e, 42, e_stored, D["t_null_e"]),
                                       ("expression- and specificity-matched", null_j, 123, j_stored, D["t_null_j"])):
        if f"{float(np.median(arr)):.2f}" != t:
            raise SystemExit(f"STOP: the {name} null median regenerated here ({float(np.median(arr))!r}) differs from "
                             f"the stored one ({stored!r}) at the two decimals printed")
        rc.log_value(FIG, "C", f"the 1,000 {name} null medians (histogram)", "(drawn as a histogram)", F_HIGHN,
                     "the draws are in no file; their median is compared with null_median of the 1,000,000-draw run",
                     rc.array_summary(arr), kind="regenerated",
                     note=f"regenerated when the figure is drawn by gate_lib.matched_draws with numpy default_rng({seed}), "
                          "as analysis/conserved_contribution/make_figure7.py does; their median equals the printed "
                          "one at the two decimals printed",
                     median_minus_stored=float(np.median(arr)) - stored)
    # the bound in the title, from the high-N re-run
    arms = [("expression_matched", "T93"), ("joint_expr_tau_matched", "T94")]
    floors, ps = [], []
    for key, row in arms:
        nd, _ = rc.read_json(FIG, "C", f"number of draws of the high-N run, {key} (sets the bound in the title)",
                             F_HIGHN, [key, "n_draws"], None, row=row)
        pe, _ = rc.read_json(FIG, "C", f"empirical p of the high-N run, {key} (title)", F_HIGHN, [key, "p_empirical"],
                             "p_floor", row=row)
        floors.append(1.0 / (nd + 1)); ps.append(pe)
    floor = max(floors)                                    # the tightest bound both runs can support
    exp = math.ceil(math.log10(floor))
    if 10.0 ** exp <= floor:
        exp += 1
    clear = sum(1 for p in ps if p < 10.0 ** exp)
    D["p_exp"], D["vs"] = exp, ("vs both" if clear == len(ps) else f"vs {clear} of {len(ps)}")
    rc.log_derived(FIG, "C", "bound of the p in the title and the number of nulls that clear it",
                   f"p < 10^{exp} {D['vs']}", f"{clear} of the {len(ps)} empirical p-values are below 10^{exp}, the "
                   "power of ten just above the floor 1/(n_draws + 1)",
                   [(F_HIGHN, f"{k}.p_empirical", [k, "p_empirical"]) for k, _ in arms])

    # ---- D: donor-split cross-half C (recomputed from the aggregates, as in the source), ceiling (stored)
    n_split, D["t_n_split"] = rc.read_json(FIG, "D", "number of donor splits (key)", F_DON,
                                           ["donor_split_cap10000", "n_split"], "int")
    cross_stored, D["t_cross"] = rc.read_json(FIG, "D", "median cross-half agreement over the donor splits (line, its "
                                              "label, key and title)", F_DON,
                                              ["donor_split_cap10000", "cross_half_C_spearman_median"], "f2")
    D["ceil"], D["t_ceil"] = rc.read_json(FIG, "D", "cell-sampling ceiling (dashed line and key)", F_DON,
                                          ["ceiling_cellsplit_spearman_median"], "f2")
    D["null95"], D["t_null95"] = rc.read_json(FIG, "D", "95th percentile of the shuffle null (dotted line and key)",
                                              F_DON, ["null_shuffle_spearman_95"], "f3")
    frac_both, _ = rc.read_json(FIG, "D", "share of halves in which the master regulators are recovered (title: "
                                "halves recovered of 2 x the number of splits)", F_DON,
                                ["donor_split_cap10000", "frac_halves_BOTH"], None,
                                drawn=None)
    D["t_halves"] = f"{int(frac_both * 2 * n_split)}/{2 * n_split}"
    rc.VALUES[-1]["as_drawn"] = D["t_halves"]
    rc.VALUES[-1]["format"] = "int(value x 2 x n_split) / (2 x n_split)"

    agg = aggregate_dir()
    D["agg_dir"] = None if agg is None else str(agg)
    cross = None
    if agg is not None:
        genes = list(np.load(agg / "agg_human_cap10000.npz", allow_pickle=True)["genes"])
        core_d = pd.read_csv(ROOT / F_CORE).set_index("gene_id").loc[genes].reset_index()
        valid_d = core_d["C_pearson"].notna().values
        NG = len(genes)

        def Cvec(H, M):
            ok = ~(np.isnan(H).any(1) | np.isnan(M).any(1))
            H, M = H[ok], M[ok]
            Hcc = H - H.mean(0); Mcc = M - M.mean(0)
            den = np.sqrt((Hcc ** 2).sum(0) * (Mcc ** 2).sum(0))
            with np.errstate(invalid="ignore", divide="ignore"):
                r = np.where(den == 0, np.nan, (Hcc * Mcc).sum(0) / den)
            return r

        class Agg:
            def __init__(s, tag, cap=10000):
                d = np.load(agg / f"agg_{tag}_cap{cap}.npz", allow_pickle=True); s.g = d["gsums"]
                gg = pd.read_csv(agg / f"agg_{tag}_cap{cap}_groups.csv")
                s.t = gg.type_idx.values; s.dn = gg.donor.astype(str).values
                s.c = gg["count"].values.astype(float)

            def donors(s):
                return np.unique(s.dn)

            def cen(s, ds):
                sel = np.isin(s.dn, np.array(list(ds))); H = np.full((35, NG), np.nan)
                for t in range(35):
                    m = sel & (s.t == t); cc = s.c[m].sum()
                    if cc > 0:
                        H[t] = s.g[m].sum(0) / cc
                return H

        Hh, Mm = Agg("human"), Agg("mouse")
        hd, md = Hh.donors(), Mm.donors()
        cross = []
        for s in range(n_split):
            rs = np.random.default_rng(100 + s)
            hp = rs.permutation(hd); mp = rs.permutation(md)
            CA = Cvec(Hh.cen(set(hp[:len(hp) // 2])), Mm.cen(set(mp[:len(mp) // 2])))
            CB = Cvec(Hh.cen(set(hp[len(hp) // 2:])), Mm.cen(set(mp[len(mp) // 2:])))
            m = valid_d & ~np.isnan(CA) & ~np.isnan(CB)
            cross.append(stats.spearmanr(CA[m], CB[m])[0])
        cross = np.array(cross)
        diff = abs(float(np.median(cross)) - cross_stored)
        if diff > 1e-6:
            raise SystemExit(f"STOP: the donor-split median recomputed from the aggregates differs from the stored "
                             f"one by {diff:.3e}")
        where = ("this clone" if agg == AGG_DIRS[0] else "the other clone (~/cellwarp), read in place")
        rc.log_value(FIG, "D", f"the {n_split} donor-split cross-half correlations (histogram)", "(drawn as a histogram)",
                     F_DON, "donor_split_cap10000.cross_half_C_spearman_median is the median of these values; the "
                     "values themselves are in no file", rc.array_summary(cross), kind="regenerated",
                     note=f"recomputed when the figure is drawn from the per-donor aggregates (git-ignored; found in {where}) "
                          f"with numpy default_rng(100 + split), as analysis/conserved_contribution/make_figure7.py does; "
                          f"their median differs from the stored value by {diff:.1e}",
                     aggregates={n: rc.hashlib.sha256((agg / n).read_bytes()).hexdigest() for n in AGG_NAMES},
                     median_minus_stored=float(np.median(cross)) - cross_stored)
    n_types, D["t_types"] = rc.read_json(FIG, "(line under the panels)", "number of matched cell types in the "
                                         "definition of C", F_PRIMARY, ["n_cell_types"], "int")
    D.update(C=C, me=me, tau=tau_stored, C_rank=C_rank, tf_pos=tf_pos, null_e=null_e, null_j=null_j, cross=cross,
             tf=tf_stored, cross_med=cross_stored, n_split=n_split)
    return D


def draw(axA, axBe, axBt, axC, axD, D):
    """Draw the four panels of Fig 5 into the axes given."""
    from revfig_common import C_BLUE, C_DARKGRAY, C_GRAY, C_LIGHTGRAY, C_ORANGE, C_PURPLE, C_TEAL, clean_spine
    fig = axA.figure
    for ax in (axA, axBe, axBt, axC, axD):
        clean_spine(ax)
    C, me, tau = D["C"], D["me"], D["tau"]
    q75, q25 = D["q75"], D["q25"]

    # ---- A: distribution of C --------------------------------------------------
    counts, edges = np.histogram(C, bins=60)
    centers = 0.5 * (edges[:-1] + edges[1:])
    wdt = edges[1] - edges[0]
    col = np.where(centers >= q75, C_TEAL, np.where(centers <= q25, C_LIGHTGRAY, C_BLUE))
    axA.bar(centers, counts, width=wdt, color=col, linewidth=0)
    axA.axvline(q75, color=C_DARKGRAY, ls="--", lw=0.8)
    axA.axvline(q25, color=C_DARKGRAY, ls="--", lw=0.8)
    ymax = counts.max()
    axA.set_ylim(0, ymax * 1.42)                       # head room for the two labels above the bars
    axA.text(q75 + 0.02, ymax * 1.40, f"conserved\n(Q75={D['t_q75']})", fontsize=rc.FS_TEXT, color=C_TEAL, va="top",
             ha="left", linespacing=1.15)
    axA.text(q25 - 0.02, ymax * 1.40, f"divergent\n(Q25={D['t_q25']})", fontsize=rc.FS_TEXT, color=C_GRAY, va="top",
             ha="right", linespacing=1.15)
    axA.set_xlabel("Conservation score C")
    axA.set_ylabel("Orthologs")
    axA.set_xlim(-0.6, 1.02)
    axA.set_title(f"n = {D['t_n']} valid orthologs\nbroad continuum (dip D = {D['t_dip']})", fontsize=rc.FS_TEXT,
                  loc="center", pad=5, linespacing=1.15)

    # ---- B: independence controls (C vs expression; C vs Tau) ------------------
    def decile_means(x, y, k=10):
        dec = pd.qcut(pd.Series(x).rank(method="first"), k, labels=False)
        xs = [float(np.mean(x[dec == d])) for d in range(k)]
        ys = [float(np.mean(y[dec == d])) for d in range(k)]
        return np.array(xs), np.array(ys)

    axBe.hexbin(me, C, gridsize=40, cmap="Blues", mincnt=1, bins="log", linewidths=0)
    dx, dy = decile_means(me, C)
    axBe.plot(dx, dy, "o-", color=C_ORANGE, ms=3, lw=1.2, label="decile mean")
    axBe.set_xlabel("Mean expression (log1p)")
    axBe.set_ylabel("Conservation score C")
    axBe.set_title(f"vs expression\nSpearman ρ = {D['t_rho_expr']}", fontsize=rc.FS_TEXT, pad=5, linespacing=1.15)
    axBe.legend(loc="lower right", fontsize=rc.FS_TEXT, frameon=False, handlelength=1.4, borderaxespad=0.2)

    axBt.hexbin(tau, C, gridsize=40, cmap="Purples", mincnt=1, bins="log", linewidths=0)
    tx, ty = decile_means(tau, C)
    axBt.plot(tx, ty, "o-", color=C_PURPLE, ms=3, lw=1.2, label="decile mean")
    axBt.set_xlabel("Specificity (Tau)")
    axBt.set_title(f"vs specificity\nSpearman ρ = {D['t_rho_tau']}", fontsize=rc.FS_TEXT, pad=5, linespacing=1.15)
    axBt.set_ylim(axBe.get_ylim())
    axBt.legend(loc="lower right", fontsize=rc.FS_TEXT, frameon=False, handlelength=1.4, borderaxespad=0.2)

    # ---- C: master-regulator percentiles vs matched backgrounds ----------------------
    axC.hist(D["null_e"], bins=40, density=True, color=C_GRAY, alpha=0.55,
             label=f"expr-matched null (med {D['t_null_e']})")
    axC.hist(D["null_j"], bins=40, density=True, color=C_TEAL, alpha=0.55,
             label=f"expr+Tau-matched null (med {D['t_null_j']})")
    axC.axvline(D["tf"], color=C_ORANGE, lw=2.0, label=f"master TFs (median {D['t_tf']})")
    top = axC.get_ylim()[1]
    axC.set_ylim(-0.06 * top, 1.16 * top)             # bottom room for the rug; top room for the value
    # rug of the individual master-regulator percentiles
    axC.plot(D["C_rank"][D["tf_pos"]], np.full(len(D["tf_pos"]), -0.035 * top), "|", color=C_ORANGE, ms=6, mew=0.9,
             clip_on=False)
    # value annotation at the observed master-regulator median line
    axC.text(D["tf"] - 0.015, 1.13 * top, D["t_tf"], color=C_ORANGE, fontsize=rc.FS_TEXT, fontweight="bold",
             ha="right", va="top")
    axC.set_xlim(0, 1)
    axC.set_xlabel("C percentile rank")
    axC.set_ylabel("Density (matched-null medians)")
    # the title in two lines, so that the line with the exponent can be set at its own size
    rc.stat_lines(axC, 0.5, 1.0, [f"{D['t_n_tf']} master TFs vs matched backgrounds",
                                  rc.exp_parts(D["p_exp"]) + [f" {D['vs']}"]], ha="center", va="bottom", dy_pt=5.0,
                  color="black", sizes=[rc.FS_TEXT, rc.FS_EXP_BASE - 1.0])
    axC.legend(loc="upper left", bbox_to_anchor=(0.0, -0.24), fontsize=rc.FS_TEXT, frameon=False, handlelength=1.4,
               labelspacing=0.25, borderaxespad=0.0)

    # ---- D: donor-split reproducibility of per-gene C -------------------------
    if D["cross"] is not None:
        axD.hist(D["cross"], bins=18, color=C_BLUE, alpha=0.85, label=f"donor-split (n={D['t_n_split']})")
    axD.axvline(D["cross_med"], color=C_DARKGRAY, lw=1.8, label=f"donor-split median = {D['t_cross']}")
    axD.axvline(D["ceil"], color=C_TEAL, ls="--", lw=1.4, label=f"cell-sampling ceiling = {D['t_ceil']}")
    axD.axvline(D["null95"], color=C_GRAY, ls=":", lw=1.4, label=f"shuffle null (95th = {D['t_null95']})")
    top_d = axD.get_ylim()[1]
    axD.set_ylim(0, 1.16 * top_d)                     # head room for the median annotation
    axD.text(D["cross_med"] - 0.012, 1.13 * top_d, D["t_cross"], color=C_DARKGRAY, fontsize=rc.FS_TEXT,
             fontweight="bold", ha="right", va="top")
    axD.set_xlim(0, 1)
    axD.set_xlabel("Cross-half agreement of C\n(Spearman ρ between donor halves A and B)", linespacing=1.15)
    axD.set_ylabel("Donor splits")
    axD.set_title(f"donor-split median = {D['t_cross']} · master TFs recovered in\n{D['t_halves']} halves",
                  fontsize=rc.FS_TEXT, pad=5, linespacing=1.15)
    axD.legend(loc="upper left", bbox_to_anchor=(0.0, -0.33), fontsize=rc.FS_TEXT, frameon=False, handlelength=1.4,
               labelspacing=0.25, borderaxespad=0.0, ncol=1)

    # figure-wide definition of the core quantity
    fig.text(0.5, 0.012,
             f"C = per-gene Pearson correlation of the expression profile across the {D['t_types']} matched cell-type "
             "centroids,\nhuman vs mouse (computed independently of the Procrustes axes).",
             ha="center", va="bottom", fontsize=rc.FS_TEXT, style="italic", color=C_DARKGRAY, linespacing=1.2)
