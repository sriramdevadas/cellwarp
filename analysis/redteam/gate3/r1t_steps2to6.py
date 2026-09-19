"""Gate 3, R1-T steps 2-6: labels, class gate, within-class classifiers, the Step 0 recount, validation.

Fixed in IMPLEMENTATION_NOTES.md (R1-T, and the AC-label addendum) before any label was used. Species are those
step 1 retained (r1t_step1_genespace.json).

Step 2  Labels: r1t_scp3480_labels.csv.gz (BC and RGC: Hahn et al. 2023, equal to the Source Data; AC: Tommasini
        et al. 2026), joined to the GEO cell names by exact match. Primary type set BC + RGC + AC; sensitivity BC + RGC.
Step 3  Class gate: the species notebook's first marker block (r1t_class_markers.json). GEO counts over all rows,
        CP10K, log1p; each present marker (case-insensitive name, or ID) z-scored across the species' cells (ddof 0,
        SD 0 dropped); class score = mean z of its markers; class = argmax. Check: >= 0.95 of labelled BC cells gate as
        bipolar, of labelled RGC as RGC, of labelled AC as amacrine where AC labels are present ("AC likewise if
        present"). A species failing AC leaves the primary; its BC and RGC checks decide the sensitivity.
Step 4  Per species and class (bipolar, RGC, amacrine): log1p CP10K over the species' recovered 7,219-space genes; PCA
        to 50 (ARPACK on the sparse matrix, random_state 42) fit on the cells gated to that class; multinomial logistic regression (lbfgs, C 1.0,
        max_iter 5,000, random_state 42) on the PC scores; training cells are the labelled cells of that class whose
        orthotype has >= 5 of them; 5-fold StratifiedKFold (shuffle, seed 42), per-orthotype F1 from pooled out-of-fold
        predictions. Admitted: F1 >= 0.90 and >= 30 training cells. The final model predicts every unlabelled cell
        gated to the class; kept if its orthotype is admitted and its probability >= 0.80. Labelled cells keep the
        authors' label (admitted orthotypes only).
Step 5  Recount: cells per (species, admitted orthotype) = labelled + kept; strata = GEO library (cell-name prefix
        before ":"); guaranteed half = sum floor(n/2); a type is present at >= 100. Species need >= 3 donors or samples
        (libraries count as samples). Selection: among species subsets with >= 4 distinct times and >= 20 shared types,
        the most species, then more distinct times, then more shared types, then the sorted species list; it must hold
        >= 2 primates, or R1 is "not run: no qualifying series with primates". Full count tables both ways.
Step 6  Validation: per admitted orthotype and species, Pearson r between the labelled-only and the transferred-only
        centroids (log1p CP10K, recovered space); flagged below 0.95.

Outputs: r1t_steps2to6.json; transferred labels (with probabilities) under data/redteam_gate3/r1t/transfer/.

Usage (repo root):  python analysis/redteam/gate3/r1t_steps2to6.py
"""
import itertools, json, time
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.sparse as sp
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import StratifiedKFold

HERE = Path(__file__).resolve().parent
MAT = Path("data/redteam_gate3/r1t/mat")
TR = Path("data/redteam_gate3/r1t/transfer")
SCP_NAME = {"Homo sapiens": "human", "Callithrix jacchus": "marmoset", "Peromyscus maniculatus bairdii": "deermouse",
            "Ictidomys tridecemlineatus": "squirrel", "Mustela putorius furo": "ferret", "Sus scrofa domesticus": "pig",
            "Ovis aries": "sheep", "Bos taurus": "cow", "Monodelphis domestica": "opossum"}
GATE_OF = {"BC": "bipolar", "RGC": "RGC", "AC": "amacrine"}
PRIMATES = {"human", "marmoset", "cynomolgus"}
SEED = 42


def load_mat(path):
    z = np.load(path, allow_pickle=True)
    return sp.csr_matrix((z["data"], z["indices"], z["indptr"]), shape=tuple(z["shape"])), [str(g) for g in z["genes"]], [str(c) for c in z["cells"]]


def log1p_cp10k(X):
    X = X.astype(np.float64).tocsr()
    tot = np.asarray(X.sum(axis=1)).ravel()
    tot[tot == 0] = 1.0
    X = sp.diags(1e4 / tot) @ X
    X.data = np.log1p(X.data)
    return X.tocsr()


def class_gate(sp_name, X, genes, markers):
    tot = np.asarray(X.sum(axis=1)).ravel().astype(np.float64)
    tot[tot == 0] = 1.0
    lower = {}
    for i, g in enumerate(genes):
        lower.setdefault(g.lower(), []).append(i)
    scores, present = {}, {}
    for cls, gl in markers.items():
        cols = []
        for m in gl:
            idx = lower.get(m.lower(), [])
            if len(idx) == 1:
                cols.append((m, idx[0]))
        zs = []
        for m, j in cols:
            v = np.log1p(X[:, j].toarray().ravel() * 1e4 / tot)
            sd = v.std()
            if sd > 0:
                zs.append((v - v.mean()) / sd)
        present[cls] = [m for m, _ in cols]
        if zs:
            scores[cls] = np.mean(zs, axis=0)
    names = list(scores)
    S = np.column_stack([scores[c] for c in names])
    return np.array(names, dtype=object)[S.argmax(axis=1)], present


def main():
    t0 = time.time()
    step1 = json.load(open(HERE / "r1t_step1_genespace.json"))
    species = [s for s, r in step1["species"].items() if r["retained"]]
    markers_all = json.load(open(HERE / "r1t_class_markers.json"))
    labels = pd.read_csv(HERE / "r1t_scp3480_labels.csv.gz", dtype=str)
    labels = labels[labels["species"].isin(SCP_NAME)].assign(sp=lambda d: d["species"].map(SCP_NAME))
    times = json.load(open(HERE / "prep0_divergence_times.json"))["pairs"]
    TR.mkdir(parents=True, exist_ok=True)
    res = {"species_from_step1": species, "per_species": {}}
    counts = {}                                              # (species, class:orthotype) -> {library: n}
    for s in species:
        X, genes, cells = load_mat(MAT / f"{s}.npz")
        Y, sgenes, cells2 = load_mat(MAT / f"{s}_space.npz")
        assert cells == cells2
        cidx = pd.Series(np.arange(len(cells)), index=cells)
        lab = labels[labels["sp"] == s]
        found = lab[lab["cell"].isin(cidx.index)].copy()
        found["row"] = cidx.loc[found["cell"]].values
        rec = {"cells": len(cells), "labelled_in_scp3480": int(len(lab)), "labelled_found_in_geo": int(len(found)),
               "found_per_orthotype": found.groupby(["class", "orthotype"]).size().rename(lambda x: x).to_dict()}
        rec["found_per_orthotype"] = {f"{k[0]}:{k[1]}": int(v) for k, v in rec["found_per_orthotype"].items()}
        # ---- step 3
        nb = markers_all["species_notebook"][s]
        mk = markers_all["notebooks"][f"Species_Scripts/{nb}"]["gate_classes"]
        gate, present = class_gate(s, X, genes, mk)
        chk = {}
        for c, g in GATE_OF.items():
            rows = found.loc[found["class"] == c, "row"].values
            chk[c] = {"labelled": int(len(rows)), "fraction_gated_as": float((gate[rows] == g).mean()) if len(rows) else None}
        rec["gate"] = {"markers_present": present, "check": chk, "gated_counts": pd.Series(gate).value_counts().to_dict()}
        ok = {c: (chk[c]["fraction_gated_as"] is not None and chk[c]["fraction_gated_as"] >= 0.95) for c in GATE_OF}
        rec["gate"]["passes"] = ok
        # the AC check applies "if present" (the adviser's R1-T step 3): with no AC-labelled cell in a species' GEO
        # matrix there is nothing to check, and no AC orthotype can be trained there
        ac_present = chk["AC"]["labelled"] > 0
        rec["gate"]["ac_labels_present"] = ac_present
        rec["in_primary"] = bool(ok["BC"] and ok["RGC"] and (ok["AC"] if ac_present else True))
        rec["in_sensitivity"] = bool(ok["BC"] and ok["RGC"])
        # ---- step 4
        L = log1p_cp10k(Y)
        lib = np.array([c.split(":")[0] for c in cells], dtype=object)
        labelled_rows = set(found["row"].values)
        rec["classifiers"] = {}
        kept_rows = []
        for c, g in GATE_OF.items():
            gated = np.where(gate == g)[0]
            tr = found[found["class"] == c]
            vc = tr["orthotype"].value_counts()
            tr = tr[tr["orthotype"].isin(vc.index[vc >= 5])]
            if len(gated) < 60 or tr["orthotype"].nunique() < 2:
                rec["classifiers"][c] = {"note": "too few gated or labelled cells", "gated": int(len(gated)), "training_cells": int(len(tr))}
                continue
            fit_rows = np.union1d(gated, tr["row"].values)
            # ARPACK on the sparse matrix: the same components as a full PCA up to sign, without densifying
            pca = PCA(n_components=50, svd_solver="arpack", random_state=SEED).fit(L[fit_rows])
            Ztr = pca.transform(L[tr["row"].values])
            y = tr["orthotype"].values
            oof = np.empty(len(y), dtype=object)
            for trn, tst in StratifiedKFold(5, shuffle=True, random_state=SEED).split(Ztr, y):
                m = LogisticRegression(C=1.0, max_iter=5000, random_state=SEED).fit(Ztr[trn], y[trn])
                oof[tst] = m.predict(Ztr[tst])
            ots = sorted(set(y))
            f1 = dict(zip(ots, f1_score(y, oof, labels=ots, average=None)))
            ntr = pd.Series(y).value_counts().to_dict()
            admitted = [o for o in ots if f1[o] >= 0.90 and ntr[o] >= 30]
            final = LogisticRegression(C=1.0, max_iter=5000, random_state=SEED).fit(Ztr, y)
            unl = np.array([r for r in gated if r not in labelled_rows])
            pred = pd.DataFrame({"row": unl, "cell": [cells[r] for r in unl]})
            if len(unl):
                P = np.vstack([final.predict_proba(pca.transform(L[unl[i:i + 20000]])) for i in range(0, len(unl), 20000)])
                pred["orthotype"] = final.classes_[P.argmax(axis=1)]
                pred["prob"] = P.max(axis=1)
            pred["class"] = c
            pred["kept_0.80"] = pred.get("prob", pd.Series(dtype=float)).ge(0.80) & pred.get("orthotype", pd.Series(dtype=object)).isin(admitted)
            pred["kept_0.95"] = pred.get("prob", pd.Series(dtype=float)).ge(0.95) & pred.get("orthotype", pd.Series(dtype=object)).isin(admitted)
            pred.to_csv(TR / f"{s}_{c}.csv.gz", index=False)
            kept = pred[pred["kept_0.80"]]
            kept_rows.append(kept[["row", "orthotype", "class"]])
            rec["classifiers"][c] = {"gated": int(len(gated)), "training_cells": int(len(y)), "orthotypes_trained": len(ots),
                                     "f1": {o: float(v) for o, v in f1.items()}, "n_train": {o: int(v) for o, v in ntr.items()},
                                     "admitted": admitted, "unlabelled_predicted": int(len(unl)),
                                     "kept_fraction_per_orthotype": {o: float((pred.loc[pred.get("orthotype") == o, "kept_0.80"]).mean())
                                                                     for o in admitted if (pred.get("orthotype") == o).any()},
                                     "kept": int(len(kept))}
            # ---- step 6: validation per admitted orthotype
            val = {}
            for o in admitted:
                lr = tr.loc[tr["orthotype"] == o, "row"].values
                tr_rows = kept.loc[kept["orthotype"] == o, "row"].values
                if len(lr) and len(tr_rows):
                    a = np.asarray(L[lr].mean(axis=0)).ravel()
                    b = np.asarray(L[tr_rows].mean(axis=0)).ravel()
                    val[o] = {"r": float(np.corrcoef(a, b)[0, 1]), "n_labelled": int(len(lr)), "n_transferred": int(len(tr_rows))}
            rec["classifiers"][c]["validation"] = val
            rec["classifiers"][c]["validation_below_0.95"] = [o for o, v in val.items() if v["r"] < 0.95]
            # counts: labelled (admitted) + kept
            for o in admitted:
                rows = np.concatenate([tr.loc[tr["orthotype"] == o, "row"].values, kept.loc[kept["orthotype"] == o, "row"].values]).astype(int)
                counts[(s, f"{c}:{o}")] = pd.Series(lib[rows]).value_counts().to_dict()
            print(f"  {s} {c}: trained {len(y)} cells / {len(ots)} orthotypes; admitted {len(admitted)}; kept {len(kept)}  [{time.time() - t0:.0f}s]", flush=True)
        rec["libraries"] = int(len(set(lib)))
        rec["ge3_samples"] = bool(len(set(lib)) >= 3)
        res["per_species"][s] = rec
    # ---- step 5: recount
    def half(dct):
        return int(sum(v // 2 for v in dct.values()))
    H = {k: half(v) for k, v in counts.items()}
    tab = pd.Series(H).unstack(0).fillna(0).astype(int) if H else pd.DataFrame()
    res["count_table_guaranteed_half"] = tab.to_dict()
    res["count_table_cells"] = pd.Series({k: int(sum(v.values())) for k, v in counts.items()}).unstack(0).fillna(0).astype(int).to_dict()

    def t_of(a, b):
        k = f"{a}-{b}" if f"{a}-{b}" in times else f"{b}-{a}"
        return float(times[k]["precomputed_age"])

    sel = {}
    for name, key, classes in (("primary", "in_primary", ("BC", "RGC", "AC")), ("sensitivity", "in_sensitivity", ("BC", "RGC"))):
        pool = [s for s in species if res["per_species"][s][key] and res["per_species"][s]["ge3_samples"]]
        T = tab.loc[[i for i in tab.index if i.split(":")[0] in classes], [c for c in tab.columns if c in pool]] if len(tab) else tab
        cands = []
        for k in range(3, len(pool) + 1):
            for sub in itertools.combinations(pool, k):
                nt = len({t_of(a, b) for a, b in itertools.combinations(sub, 2)})
                if nt < 4:
                    continue
                shared = [i for i in T.index if all(T.loc[i, s_] >= 100 for s_ in sub)]
                if len(shared) >= 20:
                    cands.append((len(sub), nt, len(shared), tuple(sorted(sub)), shared))
        cands.sort(key=lambda x: (-x[0], -x[1], -x[2], x[3]))
        best = cands[0] if cands else None
        prim_ok = best is not None and len(PRIMATES & set(best[3])) >= 2
        sel[name] = {"pool": pool, "n_qualifying_subsets": len(cands),
                     "selected": ({"species": list(best[3]), "n_distinct_times": best[1], "n_shared_types": best[2], "shared_types": best[4]}
                                  if best else None),
                     "has_two_primates": prim_ok,
                     "reading": ("qualifies" if prim_ok else "not run: no qualifying series with primates" if best else
                                 "not run: no subset reaches >= 4 distinct times and >= 20 shared types"),
                     "best_with_two_primates": next(({"species": list(c[3]), "n_distinct_times": c[1], "n_shared_types": c[2]}
                                                     for c in cands if len(PRIMATES & set(c[3])) >= 2), None)}
        # context: the most shared types among subsets with >= 4 times, whatever the count
        mx = []
        for k in range(3, len(pool) + 1):
            for sub in itertools.combinations(pool, k):
                if len({t_of(a, b) for a, b in itertools.combinations(sub, 2)}) >= 4:
                    mx.append((sum(all(T.loc[i, s_] >= 100 for s_ in sub) for i in T.index), sub))
        mx.sort(key=lambda x: -x[0])
        sel[name]["max_shared_any_subset"] = [{"n_shared": m[0], "species": list(m[1])} for m in mx[:5]]
    res["selection"] = sel
    res["disagreement_primary_vs_sensitivity"] = sel["primary"]["reading"] != sel["sensitivity"]["reading"]
    res["runtime_sec"] = round(time.time() - t0, 1)
    json.dump(res, open(HERE / "r1t_steps2to6.json", "w"), indent=1, default=str)
    for s, r in res["per_species"].items():
        print(s, "found", r["labelled_found_in_geo"], "gate", {c: (round(v["fraction_gated_as"], 3) if v["fraction_gated_as"] is not None else None)
                                                            for c, v in r["gate"]["check"].items()}, "primary", r["in_primary"], "sens", r["in_sensitivity"],
              "libraries", r["libraries"])
    print(json.dumps(sel, indent=1, default=str)[:4000])


if __name__ == "__main__":
    main()
