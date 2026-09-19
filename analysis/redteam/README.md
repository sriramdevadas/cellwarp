# Red-team of the cellwarp manuscript: programme record

This directory is a pre-registered red-team, an adversarial audit, of the manuscript *Conserved geometry of
cell-type identity across mammals, and a resolution limit on per-type divergence*. It was submitted to PLOS ONE as
`PONE-D-26-42571`. The work ran in four gates on 2026-09-18 and 2026-09-19.

**How every gate worked.**
- **Pre-registration.** The tests and their reading rules were written into a plan and committed before any test
  ran. Every later amendment was appended verbatim and committed before the tests it governs.
- **One script and one JSON per test.** Seeds are fixed at 42. The repository's 195 unit tests passed before and
  after every gate.
- **Reporting.** Results were committed afterwards, each against its fixed rule and in the rule's own words.
- **No edits** to the manuscript or to any deposited file.
- **No reopening.** A later gate never reopens an earlier gate's verdict.
- **Rulings before running.** Where a rule did not cover a case, a ruling was obtained and recorded before running.
- **Branches.** Each gate has its own branch, cut from the one before: `redteam-gate1` from `main` at `adc9e09`,
  then `redteam-gate2`, then `redteam-gate3`.

**Datasets.**
- **Human–mouse primary pair (TS × TMS):** Tabula Sapiens and Tabula Muris Senis, 35 matched cell types.
- **One-arm replication atlases:** Sun2023, PanSci and CellHint. Each replaces one species' atlas; the manuscript
  also uses the pan-Census pool.
- **HMBA:** the Human and Mammalian Brain Atlas basal ganglia (human, macaque, marmoset).
- **Jorstad et al. 2023:** middle temporal gyrus, five primates.
- **Hahn et al. 2023:** retina.

**The index.** Dates are the commit dates (−0400).

| gate | pre-registration | results | tests | verdicts |
|---|---|---|---|---|
| **Gate 1**: is the per-type ranking's cross-atlas instability real, and whose is it? | `a00f887`, 2026-09-18 13:30 | `2b16c5d`, 2026-09-18 | 6 (1a–1f) | The instability is specific to the Procrustes residual: gene-standardized correlation replicates on all three one-arm pairs (1b).<br>"The ranking" is metric-defined (ρ 0.16 with expression correlation, 1b), and no type-level signal survives the atlas for the residual (ICC 0.000 [0, 0.112], 1f).<br>The simulated ρ ≈ 0.45 plateau reproduces and is flat within noise (1e). On real cells the ceiling replicates for Procrustes but is method-specific (1d); 1a is inconclusive alone. |
| **Gate 1 follow-up**: what explains Gate 1? | `79084d3`, 2026-09-18 15:39 | `b3f67d9`, 2026-09-18 | 8 (V1–V8) | Raw correlation is protocol-fragile (V1). Gene-standardized reproducibility survives adjustment for distinctiveness (0.67, V3), and the residual tracks no type property.<br>Within-atlas precision holds only under cell resampling (donor halves 0.73, V7). The within-atlas floor, 0.39, is tissue composition: 0.03 when tissue-matched (V6).<br>At matched n the cross-atlas values are +0.19, +0.14, −0.14 and −0.29, all spanning zero (V8); ICC ≈ 0 (V5). V4 is descriptive. |
| **Gate 2**: do the metric profiles transfer to harmonized designs, and is the configuration statistic a measurement? | `475e827`, 2026-09-18 16:51. Amendments: `e55a3dc`; part 2 `68594c4`; G3 addendum `61e7ef2` | `731585d` (part 1); `b8a3ccb`, 2026-09-18 | 9 (G1–G6, C1–C3) + the A4 gate | Profiles are "dataset-specific" as pre-specified (G1) but transfer under displacement-matched calibration (C1a). Criterion 2 is met only under C1b. G2 is "mixed", and three alignment-free metrics are "reproducible beyond distinctiveness" (C3).<br>The floored configuration statistic tracks divergence time in Jorstad (ρ 0.934, G4) but not in HMBA, and is not comparable across type counts (G5).<br>Composition-matched, human–mouse is 0.505: "the 0.52 stands, floored", but protocol dominates same-species pairs (G3). "The out-of-span component is dominated by within-species variation" (C2). |
| **Gate 3**: is there a biological result, a per-type rate or a clock? | `fc3c129`, 2026-09-18 20:41. Amendments `b1ef4da`; AC-label ruling `32f0218` (2026-09-19) | `62e12fe` (part 1, 2026-09-19); final in the close-out commit ("redteam: Gate 3 close-out", which adds this file) | 8 (R1–R7, R1-T; R2 is descriptive, R3 a recorded policy) | No retina series qualifies (R1-T), so R1 is "not run" and R4 is "indeterminate".<br>Rate: R5a "partial" (0.665), R5b conserved at ρ 0.77 (p 0.10), R5c "no predictor". R6 is "not resolvable at this n" and R7 "not reproducible across lineages".<br>Paper decision: "the material stays as the reproducibility record and the first paper's revision". R3 restates the basal-ganglia numbers in log1p CP10K. R2 reads the HMBA human offset as a uniform shift, most plausibly technical. |

**Faithfulness gates.** Before its tests used any rebuilt data, each gate checked that the data reproduce the
deposited results. There are two such checks:
- **The Gate 1 rebuild.** The primary pair's cells were rebuilt from CELLxGENE Census 2025-11-08 (62,708 human and
  59,745 mouse cells). Their 35-type centroids must match the deposited centroids within 1e-5.
- **A4 (HMBA).** The basal-ganglia deposit's human–macaque obs/null is 0.3598284652 (55 types, k = 37). It must be
  reproduced from the deposit's h5ad.

| gate | Gate 1 rebuild: max \|Δ\| vs deposited centroids | A4: human–macaque obs/null (vs the deposit) |
|---|---|---|
| Gate 1 | human 2.38e-7 (1d) | not yet defined |
| Gate 1 follow-up | human 2.38e-7, mouse 2.37e-7 (V2) | not yet defined |
| Gate 2 | human 2.38e-7, mouse 2.37e-7 | 0.3598284651 (\|Δ\| 7.7e-11) |
| Gate 3 | human 2.38e-7, mouse 2.37e-7; files byte-identical to Gate 2 | 0.3598284651 (\|Δ\| 7.7e-11; 0 vs Gate 2) |

The centroid gate ran at every gate; A4 has run at every gate since it was defined. Test-specific gates are in
each results file.

**Where things are.**
- **Plans.**
  - `PLAN.md`: Gate 1 and its follow-up.
  - `gate2/PLAN.md` and `gate3/PLAN.md`: each with its amendments appended verbatim.
  - Each gate's `IMPLEMENTATION_NOTES.md` records its operational choices and rulings.
  - `FEASIBILITY.md` (Gates 2 and 3) holds the data audit.
- **Results.**
  - `gate1/RESULTS.md` and `gate1/followup/RESULTS_followup.md`;
  - `gate2/RESULTS_gate2_part1.md` and `gate2/RESULTS_gate2.md`;
  - `gate3/RESULTS_gate3_part1.md` and `gate3/RESULTS_gate3.md`.
  - Every number is in the JSON beside its script.
- **`MANUSCRIPT_CORRECTIONS.md`.** Every manuscript claim a gate decided, with its verdict and corrected statement,
  and the new results the tests support.
- **Data** are not in git. They sit under `data/redteam_gate{1,2,3}/`, and their sources, sizes and checksums are
  in the prep JSONs and `FEASIBILITY.md`. The Python environment is in `gate1/env.txt` and was unchanged
  throughout.

**Open, not started.** If the retina authors provide full per-cell labels, a Gate 4 limited to R1 and R4 may be
pre-registered (`gate3/RESULTS_gate3.md`). R4 has no standalone paper trigger, and any rule for it must be
committed before the labels are examined. The request to the authors is drafted and has not been sent.
