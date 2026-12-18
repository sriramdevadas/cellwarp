# SCOPE -- what is in the paper, and what is not

This repository holds more analysis than the PLOS ONE manuscript reports. That is
by design: the paper is a principled subset of a longer research program, and
several dated pre-specifications on disk cover analyses that are **reported
elsewhere or held in reserve, not in this paper**. This file classifies every
`scripts/*.py`, `analysis/*/`, `output/*/`, and preregistration so that the
boundary between reported and unreported work is explicit and auditable. Its
purpose is to make clear that unreported analyses are scoped-out on stated
grounds, not selectively suppressed.

Since December 2026 this file also covers what the revision added: the analyses under
`analysis/redteam/`, classified test by test, and their four plans; `analysis/selection_null/`;
`scripts/check_doc_links.py` and `scripts/run-gates.sh`; and the build scripts of the revised
paper under `docs/submission/plosone/revision/`. Where a statement below describes the paper as
submitted in August 2026 and not the revised paper, it says so.

## Categories

- **PAPER** -- produces a display item, a reported statistic, or is required
  pipeline / build / validation tooling for the PLOS ONE manuscript.
- **BANKED** -- a completed, pre-specified analysis held in reserve. Not reported
  in this paper, but executed and deployable if a reviewer raises the
  corresponding point.
- **OTHER PROJECT** -- belongs to a distinct research line with its own separate
  (future) write-up: cancer geometry, the disease/activation axis, the
  treeness–rigidity line, the aging axis, the evolutionary-ratio (dN/dS) line,
  developmental constraint, and the 100-type ontology expansion.
- **EXPLORATORY** -- scouting, feasibility, and diagnostic scripts that informed
  the paper's design but produce no reported number and make no standalone claim.

---

## Dated pre-specifications on disk (the transparency-critical list)

Ten dated analysis plans are committed with the code. Six are plans of the paper as submitted:
two are reported in the paper; **four are not**, and are listed here so their absence from the
manuscript is on the record rather than inferred. Four are the plans of the analyses added
after submission, those of the three gates of the red-team and that of the revision; the section
on `analysis/redteam/` below says, test by test, what the paper reports of them.

| Preregistration file | Date | In paper? | Category | Disposition |
|---|---|---|---|---|
| `docs/submission/figures_for_review/Supplementary_Preregistration.md` | — | **Yes** | PAPER | The deposited pre-specification of record, mirrored into the review-packet directory from `docs/preregistration_conserved_contribution_2026-06-05.md` by `scripts/build_submission_packet.py`. |
| `docs/preregistration_conserved_contribution_2026-06-05.md` | 2026-06-05 | **Yes** | PAPER | Pre-specifies the conserved-contribution / master-TF analysis (Fig 5, Results §2, §5). |
| `docs/preregistration_aging_axis_2026-03-16.md` | 2026-03-16 | **No** | OTHER PROJECT | Aging-axis project (within-mouse aging as a directional centroid shift). **Not executed** -- no output or script on disk. See "Aging/DILI check" below. |
| `docs/preregistration_dilirank_hepatocyte_2026-03-16.md` | 2026-03-16 | **No** | BANKED | Hepatocyte-rigidity → drug-induced-liver-injury landmark test. **Executed** (`output/dilirank/`), returned a marginal/null result that did not survive the pre-specified covariate-falsification gate; correctly not reported as a positive finding. See below. |
| `docs/preregistration_treeness_anticorrelation_2026-03-16.md` | 2026-03-16 | **No** | OTHER PROJECT | Treeness–rigidity mediation (neighborhood density). Treeness line; panels cut from this paper. |
| `docs/preregistration_treeness_h2_concentration_2026-03-16.md` | 2026-03-16 | **No** | OTHER PROJECT | Treeness–rigidity mediation (gene-program concentration). Post-hoc exploratory; treeness line. |
| `analysis/redteam/PLAN.md` | 2026-09-18 | **Yes** | PAPER | Gate 1 of the red-team of the submitted manuscript (tests 1a to 1f) and its follow-up (V1 to V8), committed before the tests ran; `analysis/redteam/README.md` gives the commits. The tests whose result the paper reports have entries in S13 Table; the others are listed in the section on `analysis/redteam/` below. |
| `analysis/redteam/gate2/PLAN.md` | 2026-09-18 | **Yes** | PAPER | Gate 2 (G1 to G6, C1 to C3 and the gate A4), with its amendments appended. As for Gate 1. |
| `analysis/redteam/gate3/PLAN.md` | 2026-09-18 | **No** | BANKED | Gate 3 (R1 to R7 and R1-T), with its amendments appended. No entry of S13 Table has its source in this gate; its verdicts are listed in the section on `analysis/redteam/` below. |
| `analysis/redteam/revision/PLAN.md` | 2026-11-19 to 2026-12-17 | **Yes** | PAPER | The reading rules of the analyses of the revision (RV1 to RV27), of the test inventory that is S13 Table, of the builds of the revised paper, of the census of the numbers of its texts (brief 12) and of the corrections that followed it (brief 11, closing step). Each block is dated; later blocks and amendments are appended, and nothing is edited in place. |

The manuscript's disclosure sentence (Methods, Statistical analysis)
is written to reflect this: no analysis was registered with an *external* public
registry (e.g. OSF), but dated internal pre-specifications were deposited with the
code, and some of them cover analyses reported elsewhere -- pointing here.

### Aging / DILI check (resolves the §4 gate)

**Question:** do the `aging_axis` or `dilirank_hepatocyte` preregistrations
overlap the nine mechanistic-null tests reported for the per-type divergence
ranking (Results §4; the nine nulls are reported in S1 Text §8), and does the aging plan test
age-as-a-confound-on-the-cross-species-residual?

(The paper as submitted in August 2026 reported ten mechanistic nulls. The revised paper reports
nine: the tenth, drug-target conservation, is no longer reported, and S13 Table keeps its two
entries, T51 and T52, as performed and not reported.)

**Answer -- no further null is needed:**

- **No overlap.** The nine mechanistic nulls each test a biological covariate
  against the human–mouse per-type Procrustes residual (housekeeping ratio, TF
  network complexity, niche gene sets, within-type variance, inter-donor
  variance, expression-level confounds, PPI centrality, promoter phastCons,
  H3K27ac enhancer conservation). Neither
  preregistration is among them or tests a covariate against the residual in that
  form.
- **Aging does not test the named confound.** The aging plan tests (a) whether
  mouse somatic cells show a directional centroid shift with age (a *within-mouse*
  aging axis), and (b, exploratory) whether that aging displacement vector
  *aligns in direction* with the cross-species transform ("does a cell age in the
  direction it evolved"). Neither is the confound the manuscript names -- whether
  *age-composition differences between the human (adult) and mouse (aged) atlases
  reorder the per-type cross-species residual*. That compositional confound is
  disclosed in the manuscript as acknowledged-but-untested (Methods, atlas
  description; Discussion, per-type bounds); the aging plan would not resolve it
  even if run.
- **Aging was not executed.** Only the plan is committed; there is no aging output
  or script. There is therefore no result to fold into §4.
- **DILI was executed and is null under its own gate.** Test 1 (Mann-Whitney)
  p ≈ 0.054 (both arms, not significant at α = 0.05); Test 2 (Fisher upper-tail)
  p ≈ 0.076 full / 0.020 CYP450-excluded; Test 3 (dip) not significant; Test 4
  (covariate-falsification partial correlation) p ≈ 0.087 / 0.102 -- **fails** the
  pre-specified requirement that the partial correlation remain significant,
  triggering the plan's Hard Abort 3. Per its own reporting commitment it is a
  banked negative/marginal result, not reported as a finding. (Its Step-1
  sensitivity gate -- L1000-landmark preservation of the ranking, ρ = 0.852 -- is
  checked by `reproduce/validate.py` and so is retained as validation tooling,
  but its result is not reported anywhere in the manuscript body or SI; the
  toxicity claim is not reported either.)

Conclusion: §4's nine-null framing stands; aging, DILI, and the two treeness plans
are scoped out here rather than in the manuscript body.

---

## `scripts/` classification

### PAPER -- pipeline, analysis, figures, tables, validation, build

The roles in this table are those the scripts had for the paper as submitted in August 2026.
The figures and tables of the revised paper are built by the scripts under
`docs/submission/plosone/revision/`, classified in their own section below; several of those
are copies of scripts named here. `reproduce/figure_script_map.md` maps each display item of
the revised paper to the script that builds it.

| Script | Role |
|---|---|
| `00_verify_env.py`, `01_download_data.py`, `02_qc_and_normalize.py` | Environment / data acquisition / QC + normalization pipeline |
| `04_procrustes_analysis.py`, `04b_procrustes_sensitivity.py`, `04c_negative_control.py` | Core Procrustes analysis + sensitivity + early negative control |
| `08_scaled_procrustes.py` | Scaled Procrustes, 35 types (per-type ranking; Fig 4-family) |
| `permutation_1M.py` | 1M-permutation headline null (Fig 1B) |
| `permutation_1M_independent_pca.py` | Independent-PCA 1M null (Fig S1A) |
| `test_lineage_stratified_permutation.py` | Lineage-stratified null (Fig 1C) |
| `07_bootstrap.py` | Configuration bootstrap stability (Methods; S1 Text §11, text-only -- no figure) |
| `08_loocv.py` | Leave-one-out CV (Methods; S1 Text §11, text-only -- no figure) |
| `09_mantel_test.py` | Mantel pairwise-distance conservation |
| `09_negative_control_v2.py`, `test_35type_human_control.py`, `49_build_figS7_matched_scale.py`, `polish_figS7.py` | Human-vs-human negative controls / matched-scale (S4 Fig, Fig 3-family) |
| `16_sun2023_replication.py`, `pansci_replication.py`, `pansci_metadata_gate.py`, `33_cellhint_replication.py`, `14_t1a_replication.py`, `13_replication_inventory.py` | Direct replications (Fig 3A–C, replication inventory) |
| `12_t1a_mca_download.py`, `13_t1a_hca_download.py`, `31_andrews_replication.py`, `15_hca_centroid_comparison.py` | Replication data acquisition + Andrews / MCA×HCA non-replications + within-human diagnostic (Fig S2F, §"config robust") |
| `56_add_figs2_panel_f.py`, `patch_figs2_panel_f_values.py` | Replication-inventory panel (Fig S2F) |
| `14_smartseq2_sensitivity.py` | Smart-seq2 protocol sensitivity (Fig S2C–D) |
| `17_pca_sensitivity.py`, `18_pca_sensitivity_v2.py` | PCA-dimension sensitivity (Fig S2A–B) |
| `t3b_ellipsoid_alignment.py`, `layer3_permutation_test.py`, `test_layer1_layer2_correlation.py` | Two-layer decomposition (Fig 2-family: heatmap, compression, null, scatter) |
| `t3b_ellipsoid_alignment_pansci.py` | Layer-2 PanSci cross-protocol test |
| `generate_table_S6.py` | CPC1 driver genes (Table S6) |
| `12_housekeeping_ratio.py`, `13_tf_complexity.py`, `12_niche_hypothesis.py`, `12_variance_diagnostic.py`, `16_interdonor_variance.py`, `19_ppi_centrality.py`, `t3e_step2_phastcons.py`, `t3e_step2_compute.py`, `t3e_step3b_enhancer.py`, `diagnostic_expression_vs_rigidity.py` | The mechanistic-null tests + expression diagnostic (S1 Text §8: nine nulls in the revised paper; the tenth of the paper as submitted, drug-target conservation, has no script, see `t3g/` under `output/`) |
| `16_ribosomal_confound_test.py` | Ribosomal-contribution sensitivity (also cited by evolutionary-ratio line) |
| `35_l1000_random_baseline.py` | L1000 landmark-preservation; validation tooling gated by `reproduce/validate.py`, not reported in the manuscript |
| `confound_cellcount_rigidity.py` | Cell-count confound (Fig 4-family / old Fig 6B) |
| `34_samap_35types.py`, `03_samap_validation.py` | SAMap-vs-residual check: `34_samap_35types` is validation tooling gated by `reproduce/validate.py` (its figure, old Fig S5, is cut from the current paper; result not reported); `03_samap_validation` is its superseded 6-type predecessor |
| `cellmarker_35type_rerun.py`, `cellmarker_background_validated.py`, `hpa_35type_validation.py`, `52_overlay_figS6_pvalues.py`, `54_rebuild_figS6_matplotlib.py` | `cellmarker_35type_rerun` is validation tooling gated by `reproduce/validate.py` (its figure, old Fig S6, is cut from the current paper; result not reported); the rest -- CellMarker background variant, HPA identity check, and the cut-Fig-S6 rebuild scripts -- are not gated and not reported |
| `fetch_macaque_orthologs.py`, `nhp_ortholog_assessment.py`, `47_rerun_macaque_permutations_save_null.py`, `48_build_fig6_K12.py` | Macaque extension (S1 Text §7) |
| `41_donor_split_analysis.py`, `42_donor_split_shared_pca.py`, `43_generate_fig2e_donor_split.py` | Donor-split within-species control (Fig 3-family) |
| `08_cell_type_inventory.py` | 35-type matching inventory (Table S5) |
| `create_table_S1.py`, `create_table_S2.py`, `46_synthesis_pass_supplementary_table_edits.py`, `task_a_fix_s2_labels.py` | Table S1 / S2 build and supplementary-table edits |
| `table1_formatting.py` | **COPY-EDIT WARNING: the S13 footnote prose in this file is load-bearing and cannot be reworded on its own.** Two migration guards key on footnote sentences -- line 213 on a 48-word sentence, line 230 on `carrying an em-dash in the Bonferroni` -- so rewording either in the workbook, or in the literal here, silently stops that block from firing: the script reports success, the workbook bytes do not move, `TABLE_1_LOCK_MD5` still matches and all four gates stay green while the edit has not landed. This has now happened or been caught three times (D61, D68, D69). Any copy-edit touching cell A66 must re-key the affected guard in the same commit and re-derive the lock. The D68/D69 block no longer uses a prose sentinel and is safe to reword; lines 213 and 230 are not. Edits S13 Table (`docs/supplementary_materials/table_S13_test_inventory.xlsx`) in place and idempotently. Not a builder: S13 has no from-scratch producer in the tree, so this pass is what makes the tracked artifact reproducible from tracked code. Its lock is `TABLE_1_LOCK_MD5`, named for the table's former number. **All of this describes the S13 Table as submitted in August 2026.** The S13 Table of the revised paper is built by `docs/submission/plosone/revision/tables/src/build_S13.py` and `apply_s13_public_changes.py` from the closed inventory `analysis/redteam/revision/s13_inventory_closed_v2.csv` and was copied to the same path by the promotion of December 2026; since then `TABLE_1_LOCK_MD5` holds the md5 of that table, and this script is not part of its build |
| `test_hvg_robustness.py` | HVG-only robustness check |
| `generate_phase1_figures.py`, `generate_phase2_figures.py`, `generate_phase3_figures.py`, `composite_figS3.py`, `57_build_main_composites.py`, `build_submission_figures.py` | Figure generation / composition |
| `v1_procrustes_validation.py`, `v2_loocv_validation.py`, `v3_cellmarker_validation.py`, `verify_procrustes_vs_scipy.py` | Independent re-implementations used as reproduce cross-checks |
| `citation_audit.py`, `citation_renumber.py`, `fix_citations.py`, `convert_manuscript_to_docx.py`, `build_manuscript_pdf.py`, `assemble_supplementary_pdf.py`, `build_submission_packet.py`, `build_krt_docx.py`, `scripts/office/` (`validate.py`, `soffice.py`) | Manuscript / packet / PDF build tooling. Six entries are Cell-Systems-era, retired but retained, and none produces a tracked artifact: `build_krt_docx.py` (key-resources-table builder); `assemble_supplementary_pdf.py` (combined-SI-PDF assembler); `citation_audit.py` and `citation_renumber.py` (superscript-citation audit and renumbering, which the PLOS ONE bracketed style does not use -- the audit already parsed zero citations before the parent manuscript was retired and exited 0 while doing so); `convert_manuscript_to_docx.py` and `build_manuscript_pdf.py` (the parent render chain, parent -> .docx -> .pdf). All six read `docs/submission/manuscript_combined.txt` or its render, both retired from the repository; the live PLOS ONE DOCX is built by `docs/submission/plosone/build_manuscript_docx.py` instead. Since December 2026 that script builds the manuscript of the revision, by running the builder of the review copy (`docs/submission/plosone/revision/review/src/build_manuscript_docx_review.py`); the submitted DOCX was built by the script as it stood at `4b2d14b` |
| `06_go_enrichment.py` | GO enrichment of Procrustes residuals; TIER 1 core-pipeline step, invoked unguarded at `reproduce/run_all.sh:73`, writing the 15 tracked files in `output/phase3/go_enrichment/` via `src/cellwarp/enrichment.py` helpers (the GO panels themselves are not in the paper) |
| `12_progenitor_deep_dive.py` | Sole producer of `output/phase2/progenitor_analysis/progenitor_specificity_scores.csv`, read by `12_niche_hypothesis.py` (mechanistic null 3, S1 Text §8); not invoked by `reproduce/run_all.sh`, so the tracked CSV is the deposited copy of that input |
| `check_doc_links.py` | Checks that every internal anchor link of `README.md` and `reproduce/README.md` points to a heading of the same file; run by the workflow `.github/workflows/readme-install.yml`, not by a gate |
| `run-gates.sh` | The four gates, defined once: `reproduce/validate.py`, the tests, `build_submission_packet.py --verify` and the check of `reproduce/MANUSCRIPT_MD5`. `sh scripts/run-gates.sh all` runs the four and fails if any fails; the two workflows and the Dockerfile call it |
| `build_deposit_archives.py` | Builds the two deposit archives from a commit by the rules of `DEPOSIT_MANIFEST.md`: the code archive, every tracked file of the commit, and the outputs archive, the selection of the manifest. It reads the committed blobs and not the work tree, writes a listing of every tracked file with its bytes and sha256, and reads each archive back. Written for the release of December 2026; no gate runs it |

### OTHER PROJECT

| Script | Line |
|---|---|
| `10_cancer_download.py`, `11_cancer_procrustes.py`, `12_cancer_scaled.py`, `18_cancer_cnv_diagnostic.py`, `identity_vs_state_analysis.py` | Cancer geometry / identity-vs-state axis |
| `13_covid_procrustes.py`, `disease_inventory_covid.py`, `disease_inventory_lupus.py` | Disease / activation-state axis (COVID, lupus) |
| `20_liang_wagner_treeness.py`, `21_treeness_mediation.py`, `22_treeness_h2_concentration.py` | Treeness–rigidity line (panels cut) |
| `08_developmental_constraint.py`, `08b_developmental_followup.py` | Developmental-constraint line |
| `16_dnds_vs_expression.py`, `50_evolutionary_ratio_analysis.py` | Evolutionary-ratio (dN/dS) line |

### BANKED

| Script | Held-in-reserve analysis |
|---|---|
| `23_sensitivity_gate_l1000.py`, `24_dilirank_analysis.py` | DILI landmark preregistration (Step 1 gate + Steps 2–5). The Step-1 fractal-geometry ρ is checked by `reproduce/validate.py` but not reported in the manuscript; the toxicity claim is banked (null under its own gate). |
| `v7_tost_equivalence.py` | TOST equivalence for the SAMap-vs-residual correlation; deployable if a reviewer asks whether the null correlation is a true null. |

### EXPLORATORY -- scouting, feasibility, diagnostics (no reported number)

| Script | Note |
|---|---|
| `t1a_mca_feasibility.py`, `17_sun2023_expanded.py`, `18_sun2023_issue092_diagnosis.py` | Atlas feasibility / verification checks |
| `phase3_extract_catalogs.R` | MSigDB catalog extraction for the phase3 GSEA step; the `.gmt` catalogs it writes are not redistributed (see `DATA_SOURCES.md`) |

---

## `analysis/` classification

| Directory | Category | Role |
|---|---|---|
| `conserved_contribution/` | PAPER | Master-TF / conserved-contribution (Fig 5, §2, §5, Table S11). **The pipeline imposes no detection-breadth criterion on the genes entering C:** `gate_lib.per_gene_corr` filters on `np.std > 0` per species alone, so a gene detected in three of the 35 centroids and absent from thirty-two is admitted, and `biological_predictors.py:268`'s `frac_expressing > 0.10` is a per-cell rate needing raw matrices that are not deposited. `breadth_sensitivity.py` supplies a criterion (centroid > 0, the most generous reading) **for sensitivity analysis only -- it is not the pipeline's and does not filter any deposited result**; it re-runs the Fig 5C enrichment on genes detected in all 35 types in both species, asserting its unfiltered row against `check3a.median_Crank` before computing any filtered row. Gated by `reproduce/validate.py`, not in `run_all.sh`. Includes four out-of-sample controls behind S1 Text's answer to the selection-circularity objection: `block1_form_a.py` (C retention across donor halves), `block3_form_b.py` (the same split tested on the geometry rather than on C), `item1_retention.py` (the paired retention ratio formed per case), and `block2_w3_tfcensus.py` (master-TF enrichment repeated against a full TF census). `block2_w3_tfcensus.py` reads one input that is not deposited, a census of human transcription factors, and its header says so. The input of `block3_form_b.py`, a per-donor aggregate of cap 10000, is tracked since December 2026 and enters the outputs record with its version 3, as do the result files of the four controls; the header of that script still says that its input is not tracked, and `DEPOSIT_MANIFEST.md` lists the statement |
| `independent_pca_sensitivity/` | PAPER | Independent-PCA sensitivity (Fig S1A–B) |
| `simulation_study/` | PAPER | Plant-and-recover simulation (Fig 4-family, §"simulation", Table S2). Includes `sweep_spread.py`, which evaluates rank recovery at the calibrated signal -- absent from the deposited `RECOVERY_SIGNALS` grid -- and sweeps the planted spread with re-calibration at each point; gated by `reproduce/validate.py`. Also includes `paired_signal.py` and `paired_spread.py`, which report the same recovery per replicate rather than pooled, so the signal and spread points are paired across the same drawn configurations |
| `bootstrap_rankings/` | PAPER | Bootstrap ranking CIs (Fig S3, Table S2) |
| `permutation_1M/` | PAPER | 1M headline null (Fig 1B) |
| `mantel_test/` | PAPER | Mantel test |
| `donor_split/` | PAPER | Donor-split control (Fig 3-family) |
| `expanded_negative_controls/` | PAPER | Within-species tissue-pair controls (Fig S2E) |
| `within_species_matched/` | PAPER | Matched-scale human-vs-human control (S4 Fig) |
| `census_replication/` | PAPER | Pan-Census replication (Fig S2F). Includes `item2_assay_composition.py`, which settles the assay composition of the primary human atlas that the deposited mouse-only protocol breakdown cannot; it requires the optional Census extra and the network |
| `cellhint_investigation/`, `harmonized_replication/`, `ranking_replication/` | PAPER | Cross-atlas ranking / harmonization (Tables S1, S3, S4; Fig S4). `ranking_replication/` also holds `block2_matched_n.py`, which builds the matched-n primary baseline each replication is read against -- the six segments Fig 3 draws, and the six values S1 Text §6 states. **Its output `block2_matched_n_results.json` is now tracked**, having previously existed nowhere: the producer was deposited without it, so those six numbers had no machine-readable source and Fig 3 had nothing to join to. The panel joins on the source JSON path each bar was read from, not on the label (the two label sets differ in three separate ways), and raises unless every path resolves to exactly one entry. **Cost, measured: 6,009 pipeline calls at 10,000 permutations each, 4,136 s** -- the sweep is seven n values, not thirteen, because every bar's `n_inter` except 35 already appears in the literal set `{6, 12, 15, 16, 17, 22, 35}` it is unioned with. The artifact records both seeds and what each governs, the n values swept, the draws at each, the call total and the wall time, so the price of a re-run is in the file. Twelve `validate.py` checks pin the six baselines and the six deficits, the second set because S1 Text §6's grouping sentence is a claim about the deficits that gating the baselines alone would not hold; `task2_residual_mechanism.py`, which tests whether the replicated types are the more conserved ones -- the mechanism Results asserts but does not quantify; and `cross_atlas_ci.py`, which puts a Bonett–Wright Fisher-z interval on each of the four cross-atlas correlations, reading them from the four separate artifacts that hold them (no upstream producer holds all four). It uses `SE = 1.06/√(n−3)`, the Spearman constant, deliberately unlike the Pearson `1/√(n−3)` in `generate_phase2_figures.py`, `t3e_step2_compute.py` and `t3e_step3b_enhancer.py`; gated by `reproduce/validate.py`, not invoked by `run_all.sh` |
| `biological_predictors/` | PAPER | Biological-predictor correlates (Table S1, §4) |
| `sensitivity_analyses/` | PAPER | Ribosomal/housekeeping exclusion, per-gene standardization, marker-null (Tables S7/S9/S10 in the numbering of the paper as submitted; the revised paper divides S9 into S8 Table, per-gene standardization, and S9 Table, the rank-1 drivers; S5 Fig) |
| `sensitivity/layer2_no_ribosomal/` | PAPER | Layer 2 under ribosomal-protein exclusion (S1 Text §4; Results §2; Methods), gated by `reproduce/validate.py` |
| `sensitivity/parent_child/` | PAPER | Parent-and-child landmark sensitivity (S1 Text §2; Results §1), gated by `reproduce/validate.py` |
| `sensitivity/mt_cellcycle/`, `sensitivity/mt_cellcycle_bilateral/` | BANKED | MT / cell-cycle sensitivity; completed but not referenced by the manuscript or `reproduce/validate.py` |
| `macaque/` | PAPER | Macaque extension (underpowered 12-type human–macaque comparison, S1 Text §7) |
| `matched_three_species/` | BANKED | Three-way ortholog intersection; NO-GO per its own `intersection_report.md` (8 types < 10-type threshold) |
| `mouse_lemur/` | PAPER | Mouse-lemur extension (§1) |
| `gene_conservation/` | PAPER | Gene-conservation-score construction (S1 Text supplementary methods) |
| `validation/` (i.e. `analysis/validation/`) | EXPLORATORY | HPA 35-type identity check (sole content `hpa/`); not read by `reproduce/validate.py` and not reported in the manuscript |
| `evolutionary_ratio/` | OTHER PROJECT | Evolutionary-ratio (dN/dS) line |
| `macaque_atlas_research/`, `third_species/` | EXPLORATORY | Macaque / third-species atlas surveys and feasibility reports |
| `cross_reference/` | PAPER | Builds `master_ranking_table.csv`, the source behind Table S1 and behind Fig 4B of the paper as submitted in August 2026 (CI-width vs cross-atlas rank-shift, ρ = −0.41). The revised Fig 4B reads the corrected values of `analysis/redteam/revision/rv13_precision_vs_shift_corrected.json`: ρ = −0.40 (p = 0.080, n = 20; S13 Table, T59) |
| `reported_parameters/` | PAPER | Parameters and summary statistics the submitted texts state but `reproduce/validate.py` could not otherwise read: values living in a CSV column (its `.csv` branch is unreachable), in a Python literal inside a producer, or in a per-type list that must be reduced before it is a number. No new result -- every field is read or reduced from a tracked file with its source recorded beside it. Gated by `reproduce/validate.py`, not in `run_all.sh` |
| `layer2_dimension_table/` | PAPER | Builds S14 Table (`docs/supplementary_materials/table_S14_layer2_dimension.csv`) and the summary JSON that gates it: the primate Layer-2 statistic against retained joint-PCA dimension, per pair, weighting and k, with the chance level k/p and the observed-minus-null margin. Reads the vendored `docs/submission/plosone/figures/bg_results/` files and regenerates none of them; every S and null is asserted against the source before the table is written, and the summary is built by reading the written CSV back off disk so the gate checks the file a reader receives. Gated by `reproduce/validate.py`, not in `run_all.sh` |
| `worked_example/` | PAPER | The one cell type Results §4 carries through all three layers (hepatocyte): its Layer-1 residual and rank, within-atlas CI width, Layer-2 S at k = 5 either side of the rotation, and its rank in each cross-atlas replication, extracted from the four per-type CSVs into a JSON because none of the four can be gated directly. Declares which replication columns are variants of one comparison and which arm of the primary each holds fixed, deriving every count from that table; asserts four cross-file identities over all 35 types (shared `cell_type` set, `rank == original_rank == primary_rank`, `ci_width == bootstrap_CI_width`, and the two S column means against the deposited `summary_stats.json` aggregate) and writes nothing if any fails. Gated by `reproduce/validate.py`, not in `run_all.sh` |
| `selection_null/` | PAPER | The selection control of S1 Text: the configuration on the conserved quartile of genes against a null that deranges the gene correspondence, and against a label-shuffle null (S13 Table, T218 and T223). `selection_null.py` imports the published code and only re-selects its inputs; `repro_baseline.py` reproduces the published baseline first. Its result files are under `outputs/` |
| `redteam/` | by test | The analyses added after submission, classified test by test in the section that follows this table |

---

## `analysis/redteam/` classification (by test)

`analysis/redteam/` holds the analyses added after submission. Its first part is a red-team of the submitted
manuscript, run in gates on 2026-09-18 and 2026-09-19 (`analysis/redteam/README.md` is its record). Its second
part, `revision/`, holds the analyses of the revision, from 2026-11-19. The unit here is the test and not the
folder, because one folder holds tests whose result the revised paper reports beside tests whose result it does
not. The rule is the one that the plan of the revision fixed for the test inventory
(`analysis/redteam/revision/PLAN.md`, Brief 8, rule F6): "A post-submission test that the corrections file does
not cite for a verdict on a manuscript claim (rows 1 to 27 and 29) and whose result the revised paper does not
report is not part of this study and is not listed; SCOPE.md lists it as held in reserve." The corrections file
is `analysis/redteam/MANUSCRIPT_CORRECTIONS.md`. "Held in reserve" is the category BANKED of this file.

The folder holds 137 script files at the release of December 2026: 17 of Gate 1 and its follow-up, 19 of Gate 2,
18 of Gate 3 and 83 of the revision. Each stands in exactly one of the four lists below. Paths in the lists are
relative to `analysis/redteam/` unless they begin with another folder.

### PAPER -- tests with an entry in S13 Table

125 of the 219 entries of S13 Table have their source file in this folder.

| Test | Script | Result file | Entries of S13 Table |
|---|---|---|---|
| 1b | `gate1/gate1_genespace_concordance.py` | `gate1_genespace_concordance_results.json` | T111 to T113, T119 to T121, T123 to T125, T127 to T129 |
| 1d | `gate1/test1d_plant_recover.py` | `test1d_plant_recover.json` | T179 |
| 1e | `gate1/test1e_simulation_rerun.py` | `test1e_simulation_rerun.json` | T178 |
| V2 | `gate1/followup/v2_arm_perturbation.py` | `v2_arm_perturbation.json` | T208 |
| V4 | `gate1/followup/v4_plant_mechanics.py` | `v4_plant_mechanics.json` | T180 |
| V6 | `gate1/followup/v6_within_atlas_floor.py` | `v6_within_atlas_floor.json` | T176 |
| V7 | `gate1/followup/v7_within_atlas_precision.py` | `v7_within_atlas_precision.json` | T177 |
| V8 | `gate1/followup/v8_matched_n_reruns.py` | `v8_matched_n_reruns.json` | T25, T26 |
| G1 | `gate2/g1_benchmark_transfer.py` | `g1_benchmark_transfer.json` | T209 |
| G2 | `gate2/g2_cross_arm_concordance.py` | `g2_cross_arm_concordance.json` | T186 |
| G3 | `gate2/g3_composition_matched.py` | `g3_composition_matched.json` | T110, T188 |
| G4 | `gate2/g4_phylogenetic_validity.py` | `g4_phylogenetic_validity.json` | T213 |
| G5 | `gate2/g5_type_count_comparability.py` | `g5_type_count_comparability.json` | T211 |
| C1 | `gate2/c1_displacement_confirmation.py` | `c1_displacement_confirmation.json` | T210 |
| C3 | `gate2/c3_distinctiveness_control.py` | `c3_distinctiveness_control.json` | T186 |
| A4 | `gate2/prep1_hmba.py` | `prep1_hmba.json` | T212 |
| RV1 | `revision/rv1_cellhint_ts_overlap.py` | `rv1_cellhint_ts_overlap.json` | T183 |
| RV2 | `revision/rv2_partition_structure.py` | `rv2_partition_structure.json` | T108, T109, T195 |
| RV5 | `revision/rv5_bg_counts_recovery.py` | `rv5_bg_counts_recovery.json` | T185 |
| RV6 | `revision/rv6_bg_quoted_numbers.py` | `rv6_bg_quoted_numbers.json` | T99 to T107 |
| RV7 | `revision/rv7_bg_harmonized_concordance.py` | `rv7_bg_harmonized_concordance.json` | T156 to T173, T187 |
| RV9 | `revision/rv9_hca_mca_rebuild.py` | `rv9_hca_mca_rebuild.json` | T24 |
| RV10 | `revision/rv10_pan_census_rebuild.py` | `rv10_pan_census_rebuild.json` | T22, T28, T114, T122, T126, T130 |
| RV11 | `revision/rv11_mouse_lemur_rebuild.py` | `rv11_mouse_lemur_rebuild.json` | T13 |
| RV13 | `revision/rv13_precision_vs_shift_corrected.py` | `rv13_precision_vs_shift_corrected.json` | T59 |
| RV14 | `revision/rv14_layer2_primary_sensitivity.py` | `rv14_layer2_primary_sensitivity.json` | T141 to T146, T174, T189 to T194 |
| RV15 | `revision/rv15_layer2_bg_sensitivity.py` | `rv15_layer2_bg_sensitivity.json` | T147 to T155, T175 |
| RV16 | `revision/rv16_same_species_baseline.py` | `rv16_same_species_baseline.json` | T135 to T138 |
| RV17 | `revision/rv17_variance_components_corrected.py` | `rv17_variance_components_corrected.json` | T139, T140, T181, T182 |
| RV18 | `revision/rv18_pan_census_adjusted_genestd.py` | `rv18_pan_census_adjusted_genestd.json` | T115 to T118, T131 to T134 |
| RV19 | `revision/rv19_exact_p_six_landmarks.py` | `rv19_exact_p_six_landmarks.json` | T16, T17, T23, T90 |
| RV20 | `revision/rv20_layer1_exclusion_p.py` | `rv20_layer1_exclusion_p.json` | T82, T83 |
| RV21 | `revision/rv21_nested_labels_ratio.py` | `rv21_nested_labels_ratio.json` | T80, T81 |
| RV22 | `revision/rv22_tf_census_nulls.py` | `rv22_tf_census_nulls.json` | T216, T220 |
| RV23 | `revision/rv23_out_of_sample_selection.py` | `rv23_out_of_sample_selection.json` | T222 |
| RV24 | `revision/rv24_marker_split_t217.py` | `rv24_marker_split_t217.json` | T217 |
| RV25 | `revision/rv25_marker_split_t34_t35.py` | `rv25_marker_split_t34_t35.json` | T34, T35 |
| L5(a) | `revision/l5a_pan_census_datasets.py` | `l5a_pan_census_datasets.json` | T184 |
| L3(a) | no script: the file was written by a logged command of the revision (`DEPOSIT_MANIFEST.md`, "Deposited artifacts with no producing script") | `l3a_primary_cells_per_type.csv` (in `revision/`) | T61 |

### PAPER -- no entry of their own

The paper reports the result from the file of a later test, or the script is a gate, a check or an input of a
figure.

| Test | Script | Result file | Why it has no entry |
|---|---|---|---|
| 1c | `gate1/test1c_procrustes_baseline.py` | `test1c_procrustes_baseline.json` | It reads and tabulates the deposited cross-atlas concordances; "Nothing is recomputed" (its header). The corrections file cites it (rows 1, 3 and 4). For these comparisons the paper reports the matched-n values of V8 (T25, T26) and the corrected pan-Census value of RV10 (T28) |
| 1f, V5 | `gate1/test1f_atlas_variance.py`, `gate1/followup/v5_1f_statistics.py` | `test1f_atlas_variance.json`, `v5_1f_statistics.json` | The variance components of the ranking across atlases. The corrections file cites both (rows 1 and 6). The paper reports them with the corrected columns, from RV17 (T139, T140, T181, T182) |
| V3 | `gate1/followup/v3_divergence_vs_distinctiveness.py` | `v3_divergence_vs_distinctiveness.json` | Divergence against distinctiveness on the primary pair. The corrections file cites it (rows 1, 2 and 6). The adjusted agreement that the paper reports has its entries from RV18 (the plan, Brief 8, classification E) |
| R3 | `gate3/r3_transform_policy.py` | `r3_transform_policy.json` | Every basal-ganglia number that the submitted paper quotes, recomputed in log1p CP10K. The corrections file cites it (rows 12 and 16 to 27). The paper reports these numbers recomputed on the recovered counts, from RV6 (T99 to T107) |
| RV3 | `revision/rv3_precision_vs_shift.py` | `rv3_precision_vs_shift.json` | Within-atlas precision against cross-atlas rank shift at matched n. RV13 is "RV3 again, with the corrected columns" (the plan), and the paper reports RV13 (T59) |
| RV4 | `revision/rv4_layer2_primary_gate.py` | `rv4_layer2_primary_gate.json` | The Layer 2 computation reproduced on the primary pair from the rebuilt cells: "a gate, not a result" (the plan); "No manuscript claim is read from RV4" (`revision/RESULTS_brief3.md`) |
| RV8 | `revision/rv8_andrews_rebuild.py` | `rv8_andrews_rebuild.json` | The Andrews replication rebuilt with the cells selected by id. Entry T23 takes its value; the entry cites the result file of RV19, which holds the exact p and reads the files of RV8 |
| RV12 | `revision/rv12_pansci_counts_check.py` | `rv12_pansci_counts_check.json` | A gate on the PanSci matrices: they are counts and the tracked centroids are reproduced, so "the PanSci values stand as reported" (`revision/RESULTS_brief5.md`). Entry T20 is unchanged |
| RV26 | `revision/rv26_bg_raw_counts_check.py` | `rv26_bg_raw_counts_check.json` | A check with no null: the raw file of a later version of the basal-ganglia atlas against the recovered counts. The paper reports its outcome (Materials and methods; S1 Text) |
| RV27 | `revision/rv27_tissue_pair_exact_p.py` | `rv27_tissue_pair_exact_p.json` | Exact p-values for the 11 six-type pairs of the within-species tissue-pair control. Entry T18, a pass rate outside the family, takes the count of pairs that pass (the plan, block of 2026-12-10, rules a and b) |
| L5(d) | `revision/l5d_matched_baselines.py` | `l5d_matched_baselines.json`, `.csv` | A lookup with no rule: the matched-n baselines of the six replications with the corrected values. Read by the figure build (`docs/submission/plosone/revision/figures/src/generate_phase1_figures.py`) and by `reproduce/validate.py` |
| inputs of figures | `revision/fig4c_simulation_replicates.py`, `revision/rv10_pan_census_null_draws.py`, `revision/rv11_mouse_lemur_null_draws.py` | `fig4c_simulation_replicates.json`; `rv10_pan_census_null_draws.npy`, `.json`; `rv11_mouse_lemur_null_draws.npy`, `.json` | No test: the per-replicate values behind Fig 4C and the null draws of the corrected pan-Census and mouse lemur runs, written for the figure builds (`build_main_figures.py` and `56_add_figs2_panel_f.py` under `docs/submission/plosone/revision/figures/src/`) |

### BANKED -- held in reserve under rule F6

These tests ran, or were prepared and not run, and the paper reports none of them: the corrections file cites
none for a verdict on a claim of the manuscript, no entry of S13 Table has its source in their result files, and
no text of the paper names one of those files. The verdicts are quoted from `README.md` (Gates 1 and 2) and from
`gate3/RESULTS_gate3.md`, "Verdicts" (Gate 3). Gate 3 asked whether there is a second, biological result; its
recorded decision is "the material stays as the reproducibility record and the first paper's revision".

| Test | Script | Result file | What it is, and its verdict |
|---|---|---|---|
| 1a | `gate1/gate1_typeset_dependence.py` | `gate1_typeset_dependence_results.json` | Type-set dependence of the rankings. The record of the programme reads it as "inconclusive alone" (`README.md`) |
| V1 | `gate1/followup/v1_rawcorr_signflip.py` | `v1_rawcorr_signflip.json` | The sign flip of raw correlation on the PanSci pair: "Raw correlation is protocol-fragile (V1)" (`README.md`) |
| G6, C2 | `gate2/g6_real_divergence.py`, `gate2/c2_span_noise_control.py` | `g6_real_divergence.json`, `c2_span_noise_control.json` | The decomposition of cross-species displacement against the identity span (G6, descriptive, with no rule) and its control on donor halves; C2's verdict is "the out-of-span component is dominated by within-species variation". The corrections file lists both among the new results and cites them for no verdict |
| R1, R1-T | `gate3/prep1_r1t_markers.py`, `gate3/r1t_labels.py`, `gate3/r1t_step1_genespace.py`, `gate3/r1t_steps2to6.py` | `r1t_labels.json`, `r1t_step1_genespace.json`, `r1t_steps2to6.json`; the labels `r1t_scp3480_labels.csv.gz` (`DATA_SOURCES.md`) | The retina series. R1-T: "not run: no subset reaches ≥ 4 distinct times and ≥ 20 shared types"; R1: "not run" |
| R2 | `gate3/r2_hmba_offset.py` | `r2_hmba_offset.json` | The offset of the human arm in the basal ganglia: "Descriptive, with no rule". The corrections file names it in row 28 only, an addition that tests no claim |
| R4 | `gate3/r4_two_clocks.py` | `r4_two_clocks.json` | Two clocks, or one: "indeterminate" |
| R5 | `gate3/r5_rate.py` | `r5_rate.json` | Is the per-type ordering by rate biological: R5a "partial"; R5b conserved across the one pair of tissues by its threshold, with an exact permutation p of 0.10; R5c "no predictor" |
| R6 | `gate3/r6_lineage_acceleration.py` | `r6_lineage_acceleration.json` | "lineage-specific acceleration per type is not resolvable at this n" |
| R7 | `gate3/r7_direction.py` | `r7_direction.json` | "directions are not reproducible across lineages" |

### Data preparation, helpers, builders and records (no test of their own)

| Category | What | Scripts |
|---|---|---|
| PAPER | Gate 1 and its follow-up: the rebuild of the cells of the primary pair and the input checks of 1b | `gate1/prep1d_primary_cells.py`, `gate1/followup/prepV2_tms_cells.py`, `gate1/test1b_input_checks.py` |
| PAPER | Gate 2: the feasibility counts, the ortholog tables, the divergence times, the re-run of the faithfulness gates, the cortex series from the archive, the type sets and donor partitions, and the rebuilds of the CellHint and Sun 2023 arms | `gate2/prep0_feasibility.py`, `gate2/prep0_orthologs.py`, `gate2/prep0_divergence_times.py`, `gate2/prep0_regate_cells.py`, `gate2/prep2_fetch_nemo.sh`, `gate2/prep2_jorstad_nemo.py`, `gate2/prep3_typesets.py`, `gate2/prep4_cellhint.py`, `gate2/prep5_sun2023.py` |
| BANKED | Gate 3: data preparation of the tests of that gate (the class mapping, the divergence times, the ortholog counts, the re-run of the faithfulness gates, the feasibility of the candidate series, the transcription-factor list, the cache of the cortex series and the pass over the basal-ganglia matrix). Some tests of the revision read a file of this gate; RV22, for one, reads `gate3/r5c_tf_genes_by_dataset.json` | `gate3/prep0_class_map.py`, `gate3/prep0_divergence_times.py`, `gate3/prep0_orthologs.py`, `gate3/prep0_regates.py`, `gate3/prep0_series_feasibility.py`, `gate3/prep0_tf_list.py`, `gate3/prep2_jorstad_cache.py`, `gate3/prep3_hmba_pass.py` |
| PAPER | Revision: the five stages of the test inventory behind S13 Table (draft, ruled, final, closed, closed with five entries changed) and the two censuses, of the printed tests and of the places that still printed an old value | `revision/s13_inventory_draft.py`, `revision/s13_inventory_ruled.py`, `revision/s13_inventory_final.py`, `revision/s13_inventory_closed.py`, `revision/s13_inventory_closed_v2.py`, `revision/census_printed_tests.py`, `revision/census_stale_values.py` |
| PAPER | Revision: helpers shared by RV8 to RV13 and the downloads that their brief allowed | `revision/brief5_common.py`, `revision/brief5_downloads.py` |
| PAPER | Revision: two records that compute nothing, of the amendments to RV18 and RV19 and of earlier runs of RV22 and RV23 | `revision/brief7_amendments_record.py`, `revision/rv22_rv23_earlier_runs.py` |
| PAPER | Revision: the number traces, checklists, checks and assemblers of results of the builds of the review copy (brief 10A, `brief10a_*.py`) and of its promotion (brief 10B, `brief10b_*.py`) | 27 scripts `revision/brief10a_*.py` and 9 scripts `revision/brief10b_*.py` |
| PAPER | Revision: the census of the numbers of the texts (brief 12). It lists every number written in digits in the manuscript outside its reference list, in S1 Text, in S2 Text and in the declarations, and reads each number that its rule asks for against the stored value that its table of sources (`revision/brief12_numbers_sources.csv`) names; it computes nothing from data. Made again on 17 December 2026, on the corrected texts | `revision/brief12_numbers_census.py` |
| EXPLORATORY | Revision: two lookups with no rule (the two pooled human sets, L5(b); the definition of the loading-length correlation, L5(c); `revision/LOOKUPS_brief7.md`), whose result files no text of the paper and no entry of S13 Table names, and a helper that checked the citations of a lookup draft | `revision/l5b_pooled_human_sets.py`, `revision/l5c_loading_length_definition.py`, `revision/l4_check_draft_citations.py` |

---

## `output/` classification

| Directory | Category | Role |
|---|---|---|
| `phase1_qc/`, `phase2/`, `phase3/`, `figures/`, `supplementary/`, `validation/` | PAPER | Core pipeline outputs, figures, and validation (this `validation/` is `output/validation/`, read by `reproduce/validate.py`) |
| `paper_audit/` | EXPLORATORY | Internal numbers audit (`master_numbers.csv`); not consumed by any tool and not reported |
| `phase1_samap/` | PAPER | SAMap-vs-residual check output; gated by `reproduce/validate.py` (its figure, old Fig S5, is cut from the current paper; not reported) |
| `mechanistic/` | PAPER | Mechanistic nulls + ellipsoid alignment (Fig 4-family) |
| `layer3_permutation/`, `twolayer_pansci_replication/` | PAPER | Two-layer decomposition + PanSci cross-protocol |
| `cellcount_confound/` | PAPER | Cell-count confound |
| `landmark_sensitivity/` | PAPER | L1000 landmark-preservation check; validation tooling gated by `reproduce/validate.py`, not reported in the manuscript |
| `macaque_pipeline/` | PAPER | Macaque extension |
| `t3g/` | PAPER | Drug-target-conservation test, mechanistic Null 10 of the paper as submitted in August 2026. The revised paper no longer reports it; S13 Table keeps its two entries (T51, T52) as performed and not reported. No tracked script writes `primary_correlation_results.json` (`DEPOSIT_MANIFEST.md`) |
| `disease_replication/` | OTHER PROJECT | Disease / COVID axis |
| `cancer/` | OTHER PROJECT | Cancer geometry |
| `liang_wagner/` | OTHER PROJECT | Treeness line |
| `ontology_design/` | OTHER PROJECT | 100-type ontology expansion (future work) |
| `dilirank/` | BANKED | DILI landmark test (null under its own gate) |

---

## Build scripts of the revised paper (`docs/submission/plosone/revision/`)

All PAPER. 47 of these 48 scripts built the review copy of the revised paper, which was promoted to the canonical paths
in December 2026; `docs/submission/plosone/promotion_map.csv` pairs each canonical file with its review file, and
`reproduce/figure_script_map.md` maps each display item to its script. The other one,
`text/src/compare_texts_with_sixth_build.py`, was written on 17 December 2026, when the scripts of the text build ran
again and seven lines of the three texts were corrected through the two input files. The reading copy under `review/`,
its DOCX files and its PDF, was not built again: it holds the text as the author signed it off on 13 December 2026,
before those corrections. Paths are relative to the folder named in the heading; a name without a folder is in the
folder of the name before it. The README of that folder names the eight scripts that read a canonical file as the paper
as submitted had it, and says where the submitted file is.

| Scripts | Role |
|---|---|
| `figures/src/build_main_figures.py` | Builds Fig 1 to Fig 5 of the revised paper. A copy of `docs/submission/plosone/figures/build_main_figures.py`, changed for the revised figures; it loads copies named in the third row |
| `figures/src/build_submission_figures.py` | Builds S1 Fig to S5 Fig of the revised paper. A copy of `scripts/build_submission_figures.py`; it loads copies named in the third row |
| `figures/src/generate_phase1_figures.py`, `generate_phase2_figures.py`, `generate_phase3_figures.py`, `build_fig2c_bg.py`, `make_figure7.py`, `composite_figS3.py`, `polish_figS7.py`, `negative_control_figure.py`, `56_add_figs2_panel_f.py`, `49_build_figS7_matched_scale.py`, `markernull.py` | Copies of the builders of the submitted figures, changed for the revised figures and loaded by the two scripts above. In the order of the names: panels of Fig 1, Fig 3 and S1 Fig; of Fig 1; of Fig 2 and S2 Fig; Fig 2C; Fig 5; S3 Fig; panels C to F of S1 Fig; panel E of S2 Fig; panel F of S2 Fig; S4 Fig; S5 Fig |
| `figures/src/revfig_common.py`, `check_figures.py` | New for the revision, not copies: the code shared by the figure builds (the format of the journal, the writing of the files) and the checks of the built figures |
| `tables/src/build_S1.py`, `build_S10.py`, `build_S13.py`, `build_S15.py`, `build_S16.py`, `build_S17.py`, `build_S18.py`, `build_layer2_dimension_table.py` | Build S1, S10, S13, S15, S16, S17 and S18 Table of the revised paper and, the last, S14 Table |
| `tables/src/copy_tables.py` | Copies the ten supporting tables whose content the revision does not change (S2 to S9, S11 and S12 Table), byte for byte, under the names of the journal (`tables/byte_copies.csv`) |
| `tables/src/apply_s13_public_changes.py`, `s13_public_check.py`, `s13_compare_numeric.py` | The public wording of S13 Table and two checks of it, of the wording and of every numeric cell against the closed inventory |
| `tables/src/common.py` | Paths, readers and the record of values shared by the table scripts |
| `tables/src/compare_with_first_build.py`, `compare_with_second_build.py`, `compare_with_third_build.py`, `compare_with_fourth_build.py` | Compare the tables of each pass of the build with those of the pass before |
| `text/src/apply_main_text.py`, `apply_supporting_text.py`, `proposed_inputs.py` | Build the revised manuscript text, S1 Text and S2 Text from the submitted texts and the two input files; the parsers of the input files |
| `text/src/check_revised_texts.py` | A second reading of the three revised texts; it changes no text |
| `text/src/compare_texts_with_second_build.py`, `compare_texts_with_third_build.py`, `compare_texts_with_fourth_build.py`, `compare_texts_with_fifth_build.py`, `compare_texts_with_sixth_build.py` | Compare the three texts of each pass with those of the pass before; the last, written on 17 December 2026, compares the corrected texts with those of the build before the corrections |
| `fields/src/build_declarations.py` | Builds the fields of the submission system, the revised declarations among them |
| `review/src/build_manuscript_docx_review.py`, `build_markup_docx.py`, `build_review_pdf_review.py` | The DOCX of the review copy, the marked-up copy of the manuscript, and the review PDF |
| `review/src/build_line_map.py`, `check_review_pdf.py`, `check_table_widths.py` | Where every entry of the input files stands in the texts; a reading of the review PDF; a check of the cells of Table 1 |

---

## Support a reader cannot reproduce -- three known instances

**All three pass all four gates.** None is a wrong number; each is a place where a green
board does not mean a reader could have produced the thing it certifies. In the first
two the evidence behind a deposited artifact cannot be regenerated from this
repository; in the third a second producer would regenerate a deposited artifact
differently and nothing compares the two. Recorded here because this is the file someone
scoping a reproduction reads first. None is fixed in the commit that recorded it.

**State in December 2026.** The instances below were recorded for the files of the paper as
submitted in August 2026. Since the promotion of the revised paper the deposited figures are
built by the scripts under `docs/submission/plosone/revision/figures/src/` and copied to their
canonical paths by `docs/submission/plosone/promote_review_copy.py`, and
`tests/test_promotion_sync.py` checks that copy. Instances 1 and 3 therefore describe producers
that no longer build the deposited files; they are kept as history. Instance 2 has changed: the
aggregate file that the script reads is tracked since December 2026.

**Was four.** The fourth was Fig 5D drawing a live recompute of a value it also had
deposited, and it is closed: `make_figure7.py` now READS
`donor_stability_results.json`'s `ceiling_cellsplit_spearman_median` (0.9433716176241689)
for the level the panel draws, keeps the twenty-split recompute as a check that aborts
above a 1e-6 disagreement, skips that check when the gitignored cell-split aggregates are
absent so the panel builds from the deposit alone, and `reproduce/validate.py` now gates
the key. Measured margin between recompute and deposit: 0.0e+00. The 100-value donor-split
histogram beside it is a recompute from `agg_*_cap10000.npz`. Those four aggregate files were
git-ignored until December 2026, which made 7D as a whole not reproducible from tracked data.
They are tracked now and enter the outputs record with its version 3 (`DEPOSIT_MANIFEST.md`), so
every input of the panel is a tracked file. The cell-split aggregates that the check reads are
still git-ignored.

1. **`figS5_markernull.pdf` -- a hand-copied hop that `--verify` cannot see.**
   `analysis/sensitivity_analyses/markernull.py` writes its figure to
   `docs/supplementary_materials/figure_S8_markernull.{pdf,png}`, the old stem and
   directory, not to the deposited `figures/submission/supplementary/figS5_markernull.pdf`.
   The copy between them is made by hand. `build_submission_packet.py --verify` checks
   the deposited file against its packet **mirror** (`Figure_S5.pdf`) and never against
   what the producer actually wrote, so a producer re-run that is not hand-copied
   forward leaves the deposited S5 Fig stale with all four gates green.
   `figure_S8_markernull` appears zero times in the packet script and zero times in the
   packet test.

2. **`block3_form_b.py` -- the strongest circularity control; its input is tracked since
   December 2026.** It is the out-of-sample test of geometric circularity behind S1 Text's
   answer to the selection objection: select genes on C in donor half A, evaluate the obs/null
   geometry on half-B centroids. It reads
   `analysis/conserved_contribution/donor_stability/agg_human_cap10000.npz`, which
   `analysis/conserved_contribution/.gitignore` excluded until December 2026; as recorded here
   in August 2026, the control was for that reason not re-runnable from this repository. The
   file is tracked now, with the three other files of that cap, and so is the result file
   `block3_form_b_results.json`. The script's own docstring still says "NOT TRACKED"
   (`DEPOSIT_MANIFEST.md` lists the statement). No `validate.py` check reads its output, nor
   those of the other three out-of-sample controls (`block1_form_a.py`, `item1_retention.py`,
   `block2_w3_tfcensus.py`).

3. **A second compositor reads the same panel PNGs, and nothing compares the two.**
   The deposited main figures are assembled by
   `docs/submission/plosone/figures/build_main_figures.py`, but
   `scripts/57_build_main_composites.py` is a second compositor over the same inputs:
   all six panels the deposited path reads from `figures/panels/` --
   `fig1a_pipeline_schematic`, `fig1b_null_1M`, `fig1c_lineage_stratified`,
   `fig3a_ellipsoid_heatmap`, `fig3b_pre_post` and `fig4d_replication_summary` -- are
   embedded by `57_build_main_composites.py` as well, into five composites carrying the
   earlier seven-figure numbering (`figures/main/fig1_global_coherence`,
   `fig2_two_layer`, `fig3_replication`, `fig5_rigidity_ranking`, `fig6_l1000_nulls`).
   So a panel edit silently changes what the second compositor would produce; its five
   tracked PDFs in `figures/main/` go stale with all four gates green; nothing compares
   the two compositors' renderings of the same panel, and nothing records which of them
   is current. Neither is invoked by `reproduce/run_all.sh`. Running the wrong one also
   adds two untracked files, since `figure_style.save_figure` writes a PNG beside each
   PDF and `fig2_two_layer.png` and `fig5_rigidity_ranking.png` are not tracked.

*Every statistic checked by `reproduce/validate.py` resolves either to a PAPER artifact above
or to the vendored basal-ganglia inputs in `docs/submission/plosone/figures/bg_results/`, which
sit outside the trees classified here. BANKED, OTHER PROJECT, and EXPLORATORY items make no
claim in the PLOS ONE manuscript; they are catalogued here so the reported set is legible as a
principled subset rather than a selection.*
