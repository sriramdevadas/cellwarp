# Gate 2 — does the benchmark transfer, and is the configuration statistic a measurement?

Branch: cut `redteam-gate2` from `redteam-gate1`. Same ground rules as Gate 1
(no edits to deposited files or the manuscript; one script and one JSON per
test; seeds fixed at 42; `pytest` before and after; results in
`analysis/redteam/gate2/`). Nothing here has been run.

**Purpose.** Gate 1 and its follow-up established, on pooled whole-organism
atlases: the Procrustes residual is not a divergence measure; standard
per-type metrics have a validity/reproducibility trade-off that a plant-and-
recover benchmark on real cells can expose; and the configuration statistic's
within-atlas floor is tissue composition. Gate 2 asks whether any of that
transfers to harmonized single-tissue designs, and whether the configuration
statistic, once floored, behaves like a measurement. These three answers
decide whether a tool is built:

1. Do the benchmark's metric profiles transfer across unrelated designs? (G1)
2. Do the cross-arm concordances in harmonized designs match what the
   profiles predict? (G2)
3. Does the floored configuration statistic order species pairs by divergence
   time, and is it comparable across type counts? (G3–G5)

Every test has a fixed reading rule. Report against it; nothing beyond it.

---

## Step 0 — feasibility check (STOP POINT: report before downloading or running)

Do not download more than 2 GB or run any test before the adviser has seen
this report. Write `analysis/redteam/gate2/FEASIBILITY.md` with:

**A. HMBA basal ganglia.** The manuscript's primate results come from a
separate basal-ganglia deposit (Zenodo 10.5281/zenodo.22073208), vendored here
only as result JSONs under `docs/submission/plosone/figures/bg_results/`.
Locate that repository on this machine (or say it is absent). For each of
human, macaque, marmoset, report whether per-cell counts with donor IDs and
the consensus type labels used for the 52–55 matched types are available
locally or from a public source (CELLxGENE Discover/Census, Allen Brain Cell
Atlas, NeMO), the number of donors per species, and the download size.

**B. Jorstad et al. 2023 MTG.** On CELLxGENE Discover, the collection for
"Comparative transcriptomics reveals human-specific cortical features"
(human, chimpanzee, gorilla, rhesus macaque, marmoset; snRNA-seq 10x). For
each species: dataset ID, cells, donors, and which label columns carry the
cross-species consensus types (subclass and cross-species cluster). Report
whether a mouse dataset with the same consensus labels is available in the
collection; if not, Gate 2 uses the five primates only.

**C. Orthologs.** Ensembl BioMart one-to-one ortholog tables for each species
pair needed (human–chimp, human–gorilla, human–macaque, human–marmoset,
macaque–marmoset, and human–mouse for the primary), with the Ensembl release
used and the number of one-to-one orthologs per pair. Also the size of the
five-primate intersection.

**D. Divergence times.** For G4, a table of pairwise divergence times (Ma)
for every pair among human, chimp, gorilla, macaque, marmoset, mouse, mouse
lemur, from TimeTree (record the values and the access date). Do not run G4
without this table committed.

**E. Compute.** Estimated runtime for G1 on the largest dataset, based on
1d's 124 s for 35 types × 62,708 cells × 20 replicates × 5 levels.

Then pre-register: `analysis/redteam/gate2/PLAN.md` with G1–G5 verbatim,
commit `redteam: pre-specified Gate 2 plan` together with FEASIBILITY.md, and
stop.

---

## G1 — benchmark transfer (release criterion 1)

Run the plant-and-recover exactly as V4 did (three plant models; all six
metrics; 20 replicates; no-plant control; PCA retention; calibration to the
dataset's own cross-species obs/null rather than to 0.52) on:

- **HMBA human basal ganglia**, all matched types (≈ 52–55), donor halves.
- **Jorstad human MTG**, at the consensus-type level shared by the five
  primates (expect ≈ 50–100), donor halves.
- **Tabula Sapiens** (the 1d run) is the reference profile; do not rerun it.

Changes from V4, pre-specified here:
- For every plant model, score recovery against **both** the planted m and
  the realised displacement norm ‖δ_i‖ (centroid shift actually applied).
  Report both; the ‖δ_i‖ version is primary for the direction-change model.
- Calibration target: each dataset's own cross-species obs/null on the same
  types (human–macaque for HMBA; human–macaque for MTG). Report the target
  and the scale found.
- Cells per type: 100, 250, and all cells per half only.
- Report the no-plant null band (2.5th–97.5th percentile of recovery with
  m unapplied) at each dataset's n, since it shrinks with n.

**Rule (fixed).** For each plant model, compute Spearman ρ between the six
metrics' median recoveries in the new dataset and in Tabula Sapiens, and
record whether the sign pattern (which metrics invert under the identity
axis) is identical.
- ρ ≥ 0.7 in every model and identical sign pattern in both new datasets →
  **profiles transfer**; criterion 1 met.
- ρ ≥ 0.7 in every model in one dataset only → **partial transfer**;
  criterion 1 not met, report which dataset and which model breaks.
- Otherwise → **profiles are dataset-specific**; criterion 1 fails.
Also record, without a rule, whether the Procrustes residual stays below 0.4
in every model on every dataset.

## G2 — cross-arm concordance at matched depth (release criterion 1, second half)

Per-type divergence with every metric (six alignment-free metrics plus the
Procrustes residual by the primary pipeline, matched-n fits), for:

- **Jorstad, matched depth:** human–macaque, chimp–macaque, gorilla–macaque
  (three pairs sharing the macaque arm; the same truth up to
  human/chimp/gorilla lineage differences). Also human–marmoset,
  chimp–marmoset, gorilla–marmoset.
- **HMBA:** human–macaque vs human–marmoset (shared human arm), and
  macaque–marmoset.

Concordance = Spearman ρ between pairs sharing an arm, on the shared type
set, with Fisher and type-bootstrap 95% CIs. Also the no-arm-shared check in
Jorstad: human–macaque vs chimp–marmoset. Report matched n for every cell.

**Rule (fixed).** The Gate 1 profiles predict: gene-standardized and
rank-correlation concordance high, Procrustes low.
- Procrustes < 0.5 and (genestd ≥ 0.7 or spearman_dist ≥ 0.7) in the
  matched-depth Jorstad trio and in HMBA → **prediction holds**; the
  Procrustes instability is not a pooled-atlas artefact.
- Procrustes ≥ 0.8 in harmonized designs → **the Procrustes instability was
  a pooled-atlas phenomenon** and the Gate 1 narrowing must itself be
  narrowed to pooled designs; report this prominently, it is the branch that
  partly rehabilitates the residual.
- Alignment-free concordance < 0.5 in the matched-depth trio → fine-grained
  divergence rankings do not resolve even in the best available design;
  report as the strongest negative finding of the programme.
- Mixed → tabulate, no verdict.

## G3 — composition-matched cross-species configuration (positive claim)

Both species' cells for the primary are on the machine
(`data/redteam_gate1/`). Restrict to tissues sampled in both Tabula Sapiens
and Tabula Muris Senis (use the Census `tissue_general` level; report the
shared list). For each of the 35 types, reweight cells so the tissue mixture
is identical in the two species (weight each cell by the ratio of a common
target mixture to its species' own mixture; the common target is the mean of
the two), recompute centroids, joint PCA, Procrustes and obs/null with the
standard 10,000-permutation null. Report alongside: the unweighted
shared-tissue-restricted value, and the deposited 0.522.

Also, for the same-species cross-atlas pairs of V2, the same
shared-tissue composition matching (TS vs CellHint on shared tissues, TMS vs
Sun2023 on shared tissues) so the protocol-dominance comparison is made with
composition controlled.

**Rule (fixed).**
- Composition-matched human–mouse obs/null ≤ 0.30 → most of the reported
  0.52 is composition and protocol; the manuscript's positive claim is
  *understated* (more conserved than reported) and its interpretation of the
  unconserved remainder must change. Report the species excess over the
  tissue-matched within-atlas floor (0.03).
- ≥ 0.45 → composition contributes little to the cross-species value; the
  0.52 stands, floored.
- Same-species composition-matched cross-atlas obs/null still above the
  composition-matched cross-species value → protocol dominates even with
  composition controlled; the statistic needs a within-protocol requirement,
  not a caveat.

## G4 — phylogenetic validity of the floored statistic (release criterion 3)

On Jorstad, fix one type set present in all five primates (report n). For
every species pair (10 pairs), compute obs/null on that set with the standard
null, and the floored excess (obs/null − floor)/(1 − floor) where the floor
is the median donor-half obs/null of each species on the same types (report
per-species floors; use the mean of the two species' floors per pair). Add
human–mouse and human–mouse-lemur from the deposited 12-type and 15-type runs
only if the type sets can be reconciled; otherwise omit and say so. Add the
three HMBA pairs as a second, independent series.

**Rule (fixed).** Spearman ρ between the floored excess and divergence time
(Step 0D) across the Jorstad pairs:
- ≥ 0.8 → the floored statistic tracks divergence time; criterion 3 met.
- 0.5–0.8 → partial; report which pairs break the order.
- < 0.5 → the statistic is a null test, not a measurement; criterion 3 fails.
Report the raw (unfloored) obs/null series alongside, so the floor's
contribution is visible.

## G5 — comparability across type counts

On HMBA human–macaque (the largest matched set), draw 100 random type subsets
at n = 15, 25, 35, 45 and all. For each: obs/null, the donor-half floors, the
floored excess. Report median and IQR per n for both the raw and the floored
statistic.

**Rule (fixed).** Floored excess median varies by < 0.10 across n while raw
obs/null varies by more → the floored statistic is comparable across type
counts and can be reported as one number. Otherwise the tool reports
per-pair significance only, and criterion 3 is downgraded even if G4 passes.

---

## Deliverables and stop points

1. After Step 0: FEASIBILITY.md + PLAN.md committed; **stop and report.**
2. After G1 and G2: `RESULTS_gate2_part1.md`; **stop and report** (these two
   decide the tool; G3–G5 decide what its positive module says).
3. After G3–G5: `RESULTS_gate2.md`, complete, with a final section
   "Release criteria" giving each criterion's verdict in the rule's own
   terms, and a "What this means for the manuscript" section in the
   established one-line-per-claim form.

Per-type vectors retained in every JSON. Commit at each stop point.

## Do not

- Do not compute any human-specific or "which type diverged most" claim on
  the primate data; Gate 2 measures reproducibility and validity, not
  divergence.
- Do not tune thresholds after seeing results; record operational changes
  and continue.
- Do not scaffold a package.

---

## Step 0 amendments

Appended after the Step 0 report (commit `475e827`) and before any test ran. Everything above this
heading is the plan as pre-registered, unedited. The four blocks below are verbatim:

1. A1–A6 and the run order, from the adviser's Step 0 decisions (`PROMPT_gate2_step0_decisions.md`,
   sections "Amendments to the plan" and "Run order").
2. G6 and its consequential edits, from `G6_for_PLAN.md`.
3. A7, the adviser's ruling on how criterion 2 is scored. It supersedes G6's "(a)+(b) ≥ 0.7 →
   jointly primary" clause.

The adviser's approvals (rulings 1–9), and how each ruling and amendment is applied, are in
`IMPLEMENTATION_NOTES.md`.

## Amendments to the plan

**A1. G1 calibration target (fallback).** Target = the dataset's own
cross-species obs/null on the same types (HMBA human–macaque 0.360; Jorstad
human–macaque, to be computed on the 11,292 space). Before bisection,
compute the unplanted donor-half floor. If floor ≥ target − 0.05, the plant
cannot be calibrated to the target; use target = floor + 0.13 (the Tabula
Sapiens excess: 0.52 − 0.39), and label the run "floor-anchored". Report
floor, target and scale for every dataset either way.

**A2. Floors, defined consistently across species.** Macaque and marmoset in
Jorstad have 3 donors; a 1-vs-2 donor split is not a floor. For G4 and G5:
- *primary floor* = median obs/null over 20 cell-level halves stratified by
  donor × dissection (the V6(2) construction), available for every species;
- *sensitivity floor* = median donor-half obs/null, only where a species has
  ≥ 4 donors (Jorstad human; HMBA human and macaque).
The G4 and G5 rules apply to the primary floor. Report both floors per
species and the floored excess under each.

**A3. G4 rule, second condition.** The 10 Jorstad pairs fall at four
divergence times (6.4, 8.6, 28.8, 42.9 Ma), so ρ is bounded at 0.953 and
level overlap is possible even at ρ ≥ 0.8. Criterion 3 is **met** only if
both hold: Spearman ρ(floored excess, time) ≥ 0.8 **and** every pair at
28.8 Ma lies below every pair at 42.9 Ma. ρ ≥ 0.8 with overlap reads as
**partial**. Report the within-level range at 28.8 and 42.9 alongside the
between-level medians; and report the raw obs/null series the same way.
HMBA's three pairs (28.8, 42.9, 42.9) are the second series and must show
human–macaque below both marmoset pairs to count as consistent.

**A4. HMBA faithfulness gate.** The h5ad holds log2(CPM+1). Convert exactly
(CPM = 2^x − 1; CP10K = CPM/100; log1p) and gate it: recompute the vendored
basal-ganglia deposit's obs/null and matched type count for one pair
(Human–Macaque) from the converted data and report max |Δ| against
`docs/submission/plosone/figures/bg_results/`. Do not run G1 on HMBA until
this gate passes at the deposit's own tolerance, or the discrepancy is
explained in writing.

**A5. HMBA macaque arm.** The deposit pools M. mulatta and M. nemestrina.
Keep that pooling for the pair statistic; in donor halves, place both
species in each half where the counts allow, and report which donors went
where.

**A6. G4 mouse and mouse lemur.** Omitted under the plan's own rule (no
shared cortical types). Record it as the limitation it is: the series spans
6–43 Ma only. A mouse arm via label transfer is Gate 3 material, not Gate 2.

## G6 — what does real divergence look like? (grounds the plant taxonomy; run with G1)

On Jorstad (human vs macaque, human vs marmoset) and HMBA (human vs macaque),
in the shared one-to-one ortholog space, log1p CP10K centroids per matched
type, each species centred on its own grand centroid. For type i, the real
displacement is d_i = c^B_i − c^A_i. Decompose it into:
(a) the component along the type's own specificity axis v_i = c^A_i − ḡ^A
    (amplitude);
(b) the component within the span of all species-A specificity vectors,
    orthogonal to v_i (direction change);
(c) the remainder, orthogonal to that span (out-of-subspace).
Report per type the squared-norm fractions of (a), (b), (c); their medians
and IQRs per dataset; and, for each component, the Spearman ρ between its
per-type magnitude and each metric's per-type divergence on the same pair.

**Rule (fixed).** No verdict on the criteria; G6 decides which plant model
is primary for the recommendation. If median (a) + (b) ≥ 0.7, the
identity-axis and direction-change models are primary and random direction
is secondary; if median (c) ≥ 0.5, the reverse. **Criterion 2 then reads:
the recommended metric must recover the primary model at ≥ 0.7 in G1**, not
merely some model. Report the fractions for the Tabula Sapiens × Muris Senis
primary as well, so the pooled-atlas benchmark is graded by the same rule.

## Consequential edits to PLAN.md (also under Step 0 amendments)

- Pre-registration scope: G1–G6, not G1–G5.
- Second stop point: after G1, G2 **and G6**, `RESULTS_gate2_part1.md`; stop
  and report.
- Purpose paragraph: add "G6 grounds the benchmark's plant models in real
  divergence and sharpens criterion 2; it runs alongside G1."
- Data: G6 needs no download beyond G1/G2's; on HMBA it runs in the same
  pass as G1 (after the A4 gate); on Jorstad it runs on the 11,292-gene
  space once NeMO is in.

A7 (criterion 2 scoring). Candidates pre-named: primary spearman_dist, secondary pearson_dist_genestd. All six metrics are scored and reported; the verdict is the primary candidate's. Primary model = the single G6 component with the largest median fraction; secondary model = the second-largest. Criterion 2 is met if the primary candidate recovers the primary model at ≥ 0.7 and the secondary model at ≥ 0.5, in both HMBA and Jorstad, each against its own G6 primary. Recovery = median over replicates at all cells, scored against m for identity-axis and against ‖δ_i‖ for direction-change and random-direction; the alternative scoring is reported alongside. TS is reported under the same rule and does not enter the verdict. A passing non-candidate is recorded as post-hoc and not recommended until confirmed on a dataset it was not selected on. This supersedes the "(a)+(b) ≥ 0.7 → jointly primary" clause in G6.

## Run order (after the amendments commit)

G6 with G1 on HMBA first (A4 gate, then G1 at ~15 min); G1 on Jorstad human
once NeMO is in; G2 (both trios plus the no-shared-arm check); **stop and
report** (`RESULTS_gate2_part1.md`). Then G4, G5, G3 cross-species half; G3
same-species half last; final report with the "Release criteria" section.

---

## Part 2 amendments

Appended after part 1 (commit `731585d`) and before anything in part 2 ran. Everything above this
heading, the part-1 verdicts included, is unedited. The block below is the adviser's part-2 prompt
(`PROMPT_gate2_part2.md`), verbatim. It pre-registers C1–C3, and the second transform for G4 and G3.
The operational choices it leaves open are fixed in `IMPLEMENTATION_NOTES.md`, "Part 2 addendum".

# Gate 2, part 2 — confirmation run, two controls, then G4, G5, G3

Branch `redteam-gate2`, same ground rules. Pre-register C1–C3 below by
appending them to `PLAN.md` under "Part 2 amendments" and committing
(`redteam: pre-specified Gate 2 part 2`) before running anything. The part-1
verdicts stand as recorded; nothing here replaces them. The final report
shows each criterion under the original rule and under the confirmation
rule, side by side.

Run order: C2 and C3 (controls; minutes), C1 (confirmation; minutes), then
G4, G5, G3 cross-species half, G3 same-species half. Stop only at the end.

---

## C1 — confirmation: direction change calibrated to displacement (G1 and A7 revisited)

Part 1's direction-change plant, calibrated to a configuration target,
produced gene-space displacements too small for any metric to see in HMBA
and Jorstad (Euclidean 0.05–0.14, all metrics inside the null band). The
confirmation calibrates that model to a displacement target instead.

Rerun the direction-change model only, in HMBA, Jorstad and TS, 20
replicates, all-cells level, with the per-type rotation amount a_i scaled
by bisection so that the **median realised ‖δ_i‖ equals the median realised
‖δ_i‖ of the same replicate's random-direction plant** (both models at equal
displacement). Report the achieved obs/null for context (not a target).
Score against ‖δ_i‖ (primary) and m; all six metrics; no-plant band as
before.

**Rule C1a (G1 confirmation, fixed).** Recompute G1's transfer table with
the direction-change row replaced by C1's values. If ρ ≥ 0.7 in all three
models in both new datasets with the sign pattern unchanged → "criterion 1
met under displacement-matched calibration; failed under configuration-
target calibration". Otherwise "criterion 1 failed under both".

**Rule C1b (criterion 2 confirmation, fixed).** A7 unchanged except that the
secondary-model threshold (≥ 0.5) applies only when the secondary
component's G6 median fraction is ≥ 0.20; below that the secondary recovery
is reported but does not enter the verdict. Under this rule HMBA's secondary
(direction change, 0.110) is informational and Jorstad's (identity axis,
0.229) still counts. Apply to the pre-named candidate `spearman_dist` with
C1's direction-change values; report all six metrics. Verdict phrased
"criterion 2 met / not met under C1b; not met as pre-specified in A7".

## C2 — control for G6: is "out of span" divergence or noise?

Apply G6's decomposition to the **within-species donor-half displacement**
(centroid_B − centroid_A across the 20 part-1 partitions, half A defining
the span), in HMBA human, Jorstad human and TS human, at the all-cells
level. Report the median fractions (a), (b), (c) and compare with the
cross-species fractions. Also report the ratio of median ‖d_i‖² cross-species
to within-species, so the noise share of the cross-species out-of-span
component can be bounded: if within-species (c) is x of a displacement that
is y% of the cross-species one, the noise contribution to the cross-species
(c) is at most x·y.

**Rule (fixed).** If the cross-species out-of-span fraction exceeds the
within-species one by ≥ 0.20 in every dataset, the G6 statement stands
("most real divergence lies outside the identity span"); otherwise it is
narrowed to "the out-of-span component is dominated by within-species
variation" and the manuscript must not quote the 59–81%.

## C3 — control for G2: is cross-arm reproducibility distinctiveness?

For every G2 comparison, residualise each metric's per-type divergence on
the type's specificity norm and minimum cell count (V3's rank-based linear
adjustment, within each pair), then recompute the cross-arm concordance.
Report adjusted next to unadjusted for all six metrics, with CIs.

**Rule (fixed).** For each metric: adjusted concordance ≥ 0.7 in the rhesus
trio and HMBA → "reproducible beyond distinctiveness"; a drop of > 0.3 from
unadjusted → "reproducibility is substantially distinctiveness". Expected
from G6: the displacement metrics hold, gene-standardized drops; report
whichever way it goes.

## G4, G5, G3 — as pre-registered, with one addition

Run exactly as in PLAN.md with the Step 0 amendments (A2 floors, A3
second condition). Addition, pre-registered here: **G4 runs in both
transforms** for the HMBA series (log1p CP10K and log2(CPM+1)) and for the
Jorstad series (log1p CP10K and log2(CPM+1) computed from the NeMO counts),
because part 1 showed the statistic changes from 0.36 to 0.23 with the
transform. The A3 rule applies to the log1p CP10K series (the manuscript's
primary space); the log2 series is reported alongside, and the report states
whether the ordering across divergence times is the same in both.

G3's cross-species half additionally reports the composition-matched
human–mouse value in both transforms.

---

## Deliverables

`RESULTS_gate2.md`, complete, with:
- C1–C3 against their rules;
- G4, G5, G3 against theirs;
- a "Release criteria" section with a three-column table: criterion,
  verdict under the pre-specified rule, verdict under the confirmation rule
  (C1a/C1b), each in the rule's own words;
- the "What this means for the manuscript" section, one line per claim,
  now including the HMBA transform comparison and G2's answer to the
  submitted paper's cross-atlas claim.

Per-type vectors retained in every JSON. Send back RESULTS_gate2.md and the
G2, G6, C1–C3 and G4 JSONs.

## Do not

- Do not delete or edit part-1 verdicts; the confirmation is additive.
- Do not tune C1's calibration after seeing recovery.
- Do not scaffold a package.
