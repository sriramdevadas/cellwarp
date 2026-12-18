# CROSSWALK: Manuscript → Code

This document maps every Methods subsection and every figure and table of the revised
CellWarp manuscript (PLOS ONE, revision of December 2026), together with numerical values
behind its reportable claims, to the code that produces them and the output file that
contains each value.

It was written for the paper as submitted in August 2026 and is brought to the revised
paper in these respects. Section 2 maps every display item of the revised paper to the
script that builds it now. In Sections 1 and 3 every row whose value the revision changed
gives the value of the revised paper and the file that holds it, and names the submitted
value as such. The claims that the revision added have no row of their own in Section 3:
for each of the 219 entries of S13 Table, `analysis/redteam/revision/s13_inventory_closed_v2.csv`
names the source file and the field (columns `source_file` and `source_field`), and
`SCOPE.md` lists the tests of `analysis/redteam/` with their scripts and result files.

This is a reproducibility deposit artifact: a reviewer can use this document to
walk from any specific manuscript claim to the script that generates it and the
persisted output that contains the value.

Three sections:

1. **Methods → code** -- one entry per current Methods subsection (11 total),
   with the primary generating script(s) and output.
2. **Figures and tables → code** -- one entry per current main- and
   supplementary-figure panel and supplementary table, with generating script
   and dependencies.
3. **Numerical claims → code** -- the numerical values behind the reportable
   claims in the manuscript and Supporting Information, with the generating
   script, output file, key or column, and a Status showing how far each is
   established.

Coverage: every Methods subsection; every display item of the revised paper (the 5 main
figures, Table 1, the 5 supporting figures and the 18 supporting tables the manuscript
lists, which is where those counts should be checked); and the numerical claims that the
manuscript and Supporting Information made as submitted, each with the value the revised
paper gives it.

Row and status counts are deliberately not stated here. A count in prose that no
gate reads goes stale the next time a row is added, silently, which is what
happened to the ones this block used to carry. For the number of claims currently
gated, run `reproduce/validate.py`, which reports it.

Verification. `reproduce/validate.py` programmatically asserts its checks
against their persisted output files; most correspond to claim rows in Section
3 (Status = validate.py), and the rest assert values outside Section 3's
current scope -- regression guards retained for the cut SAMap / CellMarker /
L1000 analyses, plus a few with no Section-3 counterpart. Every
remaining Section-3 value carries a Status recording how far it is established:
mapped to its generating script and output file, from which the value is
reproducible, computed arithmetically from other cited values, anchored to a
source publication, or an unpersisted intermediate. None of these is
independently value-re-verified here.

Every output file referenced in this CROSSWALK is present in the deposit repository
at the path shown, with three declared exceptions, each named as absent on the row
that cites it: the two basal-ganglia length files, `gene_lengths.csv` behind the
Status = external rows and `layer2_length_regression*.json`, and
`item2_assay_results.json`, whose producer is tracked but whose output is not.

For automated regression-checking of the load-bearing statistics, run
`python reproduce/validate.py` after a full pipeline execution.

The "Function entry-point(s)" column in Section 1 lists procedural functions
corresponding to manuscript-described steps; helper functions are omitted. The
same column appears in Section 3 only where the value's computing function differs
from the entry in Section 1 for that subsection (most rows therefore leave the
column blank).

---

## 1. Methods → code

For each Methods subsection of the current manuscript
(`docs/submission/plosone/manuscript_combined.txt`, in manuscript order), the
primary generating script(s) and the output where results are persisted. One row
per current subsection.

Subsections are named, not given line numbers. Line numbers were carried here
until they had drifted by five lines for the first six subsections and fifteen
for the last three, silently, because nothing reads them -- the same failure the
row counts above were removed to avoid. A subsection name survives any prose
commit that does not rename it.

Controls the manuscript describes inside a Methods subsection (independent-PCA and
Mantel artifact-ruling controls, bootstrap, leave-one-out cross-validation,
per-gene-standardized CPC1) are folded into that subsection's script list. Content
that survives only in Supporting Information rather than as a standalone Methods
subsection (macaque extension, cross-atlas replications, donor-split and expanded
negative controls, the nine mechanistic nulls, bootstrap-ranking stability,
biological predictors) is not given its own Methods row here; it is indexed in
Section 3. The former SAMap, CellMarker, and L1000 analyses are cut from the
current paper and are omitted.

| Manuscript subsection | Primary script(s) | Function entry-point(s) | Output |
|---|---|---|---|
| Ethics statement | n/a (computational reanalysis of public data; no code) | n/a | n/a |
| Data and cell-type matching | `scripts/02_qc_and_normalize.py` (Census fetch, QC, CP10K normalization, centroids); `scripts/08_cell_type_inventory.py` (35-type Cell-Ontology matching, S5 Table); Ensembl BioMart query (1:1 orthologs, archived CSV); `analysis/mouse_lemur/01_run_pipeline.py` (Tabula Microcebus data) | `02_qc_and_normalize.main`, `procrustes.compute_centroids`; `08_cell_type_inventory.main` | `output/phase2/scaled_35types/centroids_*.csv`; `data/phase1/orthologs_human_mouse.csv`; `output/phase2/cell_type_inventory.csv` |
| The Procrustes framework | `src/cellwarp/procrustes.py` + `scripts/08_scaled_procrustes.py` (joint PCA, superimposition, per-type residuals); `scripts/permutation_1M.py`, `scripts/test_lineage_stratified_permutation.py` (permutation + lineage-stratified nulls); `scripts/07_bootstrap.py`, `scripts/08_loocv.py` (bootstrap, LOOCV robustness); `analysis/independent_pca_sensitivity/run_independent_pca.py`, `analysis/mantel_test/` (artifact-ruling controls, S1 Text §1) | `procrustes.procrustes_align`, `procrustes.pca_reduce_centroids`, `procrustes.permutation_test`, `08_scaled_procrustes.stage4_procrustes` | `output/phase2/scaled_35types/procrustes_results_35.json`; `analysis/permutation_1M/results_1M.json`; `output/validation/lineage_stratified/lineage_stratified_results.json`; `output/phase3/bootstrap/bootstrap_summary.json`, `output/validation/v2_loocv/v2_loocv_results.json`; `analysis/independent_pca_sensitivity/independent_pca_results.json`; `analysis/mantel_test/mantel_results.json` |
| The two-layer decomposition | `scripts/t3b_ellipsoid_alignment.py` (Layer-2 Krzanowski S, CPC1 drivers) + `scripts/layer3_permutation_test.py` (eigenvalue-conservation null); `analysis/sensitivity_analyses/genestd_standardization.py` (per-gene-standardized CPC1, S1 Text §3) | `t3b.compute_covariance_eigen`, `t3b.compute_alignment_scores`, `t3b.perm_test_label_shuffle`, `t3b.eigenvalue_conservation` | `output/mechanistic/ellipsoid_alignment/summary_stats.json`, `permutation_results.json`; `output/layer3_permutation/layer3_permutation_results.json`; `analysis/sensitivity_analyses/genestd_results.json` |
| Primate replication (basal ganglia) | Fig 2C of the revised paper is drawn by the review build, `docs/submission/plosone/revision/figures/src/build_main_figures.py` (`build_fig2`, with its copy of `build_fig2c_bg.py`), from `analysis/redteam/revision/rv6_bg_quoted_numbers.json`, which collects the quoted basal-ganglia numbers on the recovered counts; the two-layer statistics themselves come from the self-contained basal-ganglia deposit declared in the manuscript's Data and code availability subsection, archived at Zenodo (https://doi.org/10.5281/zenodo.25124411; version 1 of that record, https://doi.org/10.5281/zenodo.22073208, holds the results of the paper as submitted). `docs/submission/plosone/figures/build_fig2c_bg.py` drew the panel as submitted from the vendored `docs/submission/plosone/figures/bg_results/` | n/a (vendored result JSONs; the upstream BG deposit -- length-residualization and low-N robustness -- is an external repository) | `docs/submission/plosone/figures/bg_results/layer2_results_{pair}.json`, `layer2_cpc1_drivers_{pair}_W2_schemeB.csv` (since December 2026 the recomputed results of version 2 of that record); `docs/submission/plosone/figures/Fig2_two_layers_bg.{pdf,png}` and `Fig2.tif` (panel C); `docs/submission/plosone/figures/Fig2C_bg_replication.{tiff,pdf,png}` (the panel as submitted) |
| Simulation | `analysis/simulation_study/simulation_study.py` | `generate_centroids`, `calibrate`, `run_power_curve`, `run_ranking_recovery`, `run_null_calibration` | `analysis/simulation_study/simulation_results.json` |
| Analyses added after submission | the scripts of `analysis/redteam/` (its folders `gate1/`, `gate2/`, `gate3/` and `revision/`); `SCOPE.md`, section "`analysis/redteam/` classification (by test)", names the script of each test | n/a (one script for each test) | the result file of each test, which `analysis/redteam/revision/s13_inventory_closed_v2.csv` names in its column `source_file`; S13 Table |
| Statistical analysis | `docs/submission/plosone/revision/tables/src/build_S13.py` builds S13 Table as the public form of the closed inventory `analysis/redteam/revision/s13_inventory_closed_v2.csv`; the family membership and the per-test corrected p-values are carried by that inventory and by S13 Table, not recomputed by a pipeline step. `scripts/table1_formatting.py` was the integrity pass on the table as submitted (64 rows) | `build_S13.main` | `docs/supplementary_materials/table_S13_test_inventory.xlsx`; `pyproject.toml` (Python, seed and library pins named in this subsection) |
| Conserved-contribution and identity-gene analysis | `analysis/conserved_contribution/run_gate.py` (conservation score C, geometry attribution, master-TF enrichment gate); `run_robustness.py` (Hartigan dip, Tau); `highN_tf_pvalues.py` (matched-null empirical p-values); `make_table_s11.py` (S11 Table); `make_figure7.py` (Fig 5) | `run_gate.main`, `gate_lib.build_gene_table`, `run_robustness.main` | `analysis/conserved_contribution/gate_results.json`, `robustness_results.json`, `highN_tf_pvalues.json`, `gene_conservation_core.csv`, `donor_stability/donor_stability_results.json` |
| Data and code availability | n/a (deposit metadata + version-pinned manifest) | n/a | `pyproject.toml`, `requirements.txt`; `data/replication/pan_census_manifest.csv`, `data/replication/tabula_microcebus_metadata.csv`; `docs/supplementary_materials/table_S12_software_environment.csv` |
| Use of generative AI | n/a (no code) | n/a | n/a |

---

## 2. Figures and tables → code

Every display item of the revised CellWarp paper, mapped to the script that builds it now
and to its deposited (canonical) file. Figure and table numbers follow the revised
manuscript (`docs/submission/plosone/manuscript_combined.txt`).
`reproduce/figure_script_map.md` is the authority for how each display item is
produced; this section covers the same ground from the manuscript's side and does
not undertake to track it line for line. Old-to-new renumbering (this paper
descends from a 7-figure PCOMPBIOL draft) is recorded in
`docs/submission/plosone/NUMBER_DIFF.md` and is out of scope here.

### Display items of the revised paper

Since the promotion of December 2026 the deposited file of every display item is a byte copy of
the file that the review build writes under `docs/submission/plosone/revision/`
(`docs/submission/plosone/promotion_map.csv` pairs the two; `tests/test_promotion_sync.py` checks
them). `reproduce/figure_script_map.md` gives, for each item, the review file as well, the copies
that draw the panels, and the four scripts that need the submitted file of their item from the
history.

| Display item | Built by (review build) | Deposited (canonical) file |
|---|---|---|
| Fig 1 | `docs/submission/plosone/revision/figures/src/build_main_figures.py` (`build_fig1`) | `docs/submission/plosone/figures/Fig1_configuration_conserved.{pdf,png}`, `docs/submission/plosone/figures/Fig1.tif` |
| Fig 2 | `docs/submission/plosone/revision/figures/src/build_main_figures.py` (`build_fig2`) | `docs/submission/plosone/figures/Fig2_two_layers_bg.{pdf,png}`, `docs/submission/plosone/figures/Fig2.tif` |
| Fig 3 | `docs/submission/plosone/revision/figures/src/build_main_figures.py` (`build_fig3`) | `docs/submission/plosone/figures/Fig3_configuration_robust.{pdf,png}`, `docs/submission/plosone/figures/Fig3.tif` |
| Fig 4 | `docs/submission/plosone/revision/figures/src/build_main_figures.py` (`build_fig4`) | `docs/submission/plosone/figures/Fig4_pertype_not_resolvable.{pdf,png}`, `docs/submission/plosone/figures/Fig4.tif` |
| Fig 5 | `docs/submission/plosone/revision/figures/src/build_main_figures.py` (`build_fig5`) | `docs/submission/plosone/figures/Fig5_conserved_identity_genes.{pdf,png}`, `docs/submission/plosone/figures/Fig5.tif` |
| Table 1 | `docs/submission/plosone/revision/text/src/apply_main_text.py` (part of the manuscript text) | `docs/submission/plosone/manuscript_combined.txt` |
| S1 Fig | `docs/submission/plosone/revision/figures/src/build_submission_figures.py` (`build_s1`) | `figures/submission/supplementary/figS1_pipeline_validation.{pdf,png}` |
| S2 Fig | `docs/submission/plosone/revision/figures/src/build_submission_figures.py` (`build_s2`) | `figures/submission/supplementary/figS2_parameter_protocol_sensitivity.{pdf,png}` |
| S3 Fig | `docs/submission/plosone/revision/figures/src/build_submission_figures.py` (`build_s3`) | `figures/submission/supplementary/figS3_bootstrap_rankings.{pdf,png}` |
| S4 Fig | `docs/submission/plosone/revision/figures/src/build_submission_figures.py` (`build_s4`) | `figures/submission/supplementary/figS4_matched_scale_control.{pdf,png}` |
| S5 Fig | `docs/submission/plosone/revision/figures/src/build_submission_figures.py` (`build_s5`) | `figures/submission/supplementary/figS5_markernull.{pdf,png}` |
| S1 Table | `docs/submission/plosone/revision/tables/src/build_S1.py` | `docs/supplementary_materials/table_S1.xlsx` |
| S2 Table | `docs/submission/plosone/revision/tables/src/copy_tables.py` (byte copy of the table as submitted) | `docs/supplementary_materials/table_S2.xlsx` |
| S3 Table | `docs/submission/plosone/revision/tables/src/copy_tables.py` (byte copy of the table as submitted) | `docs/supplementary_materials/table_S3.csv` |
| S4 Table | `docs/submission/plosone/revision/tables/src/copy_tables.py` (byte copy of the table as submitted) | `docs/supplementary_materials/table_S4.csv` |
| S5 Table | `docs/submission/plosone/revision/tables/src/copy_tables.py` (byte copy of the table as submitted) | `docs/supplementary_materials/table_S5.csv` |
| S6 Table | `docs/submission/plosone/revision/tables/src/copy_tables.py` (byte copy of the table as submitted) | `docs/supplementary_materials/Table_S6_CPC1_driver_genes.xlsx` |
| S7 Table | `docs/submission/plosone/revision/tables/src/copy_tables.py` (byte copy of the table as submitted) | `docs/supplementary_materials/table_S7_layer1_housekeeping_exclusion.csv` |
| S8 Table | `docs/submission/plosone/revision/tables/src/copy_tables.py` (byte copy of the table as submitted) | `docs/supplementary_materials/table_S9_genestd_standardization.csv` |
| S9 Table | `docs/submission/plosone/revision/tables/src/copy_tables.py` (byte copy of the table as submitted) | `docs/supplementary_materials/table_S9_schemeB_CPC1_markers.csv` |
| S10 Table | `docs/submission/plosone/revision/tables/src/build_S10.py` | `docs/supplementary_materials/table_S10_markernull.csv` |
| S11 Table | `docs/submission/plosone/revision/tables/src/copy_tables.py` (byte copy of the table as submitted) | `docs/supplementary_materials/table_S11_gene_conservation.csv` |
| S12 Table | `docs/submission/plosone/revision/tables/src/copy_tables.py` (byte copy of the table as submitted) | `docs/supplementary_materials/table_S12_software_environment.csv` |
| S13 Table | `docs/submission/plosone/revision/tables/src/build_S13.py` | `docs/supplementary_materials/table_S13_test_inventory.xlsx` |
| S14 Table | `docs/submission/plosone/revision/tables/src/build_layer2_dimension_table.py` | `docs/supplementary_materials/table_S14_layer2_dimension.csv` |
| S15 Table | `docs/submission/plosone/revision/tables/src/build_S15.py` | `docs/supplementary_materials/table_S15_ranking_agreement.csv` |
| S16 Table | `docs/submission/plosone/revision/tables/src/build_S16.py` | `docs/supplementary_materials/table_S16_harmonized_concordance.csv` |
| S17 Table | `docs/submission/plosone/revision/tables/src/build_S17.py` | `docs/supplementary_materials/table_S17_pan_census_datasets.csv` |
| S18 Table | `docs/submission/plosone/revision/tables/src/build_S18.py` | `docs/supplementary_materials/table_S18_layer2_adjustments.csv` |

### Main figures

**History (December 2026).** This table maps the panels of the main figures as submitted in August 2026 to the scripts that drew them and to the data behind them. Those scripts no longer build the deposited files, which are those of the review build (table above); `docs/submission/plosone/revision/figures/figure_values.json` names the file that each value of a revised panel is read from.

The five main composites are assembled by
`docs/submission/plosone/figures/build_main_figures.py` (PDF + PNG) into
`docs/submission/plosone/figures/`: Fig 1 → `Fig1_configuration_conserved`,
Fig 2 → `Fig2_two_layers_bg`, Fig 3 → `Fig3_configuration_robust`,
Fig 4 → `Fig4_pertype_not_resolvable`, Fig 5 → `Fig5_conserved_identity_genes`.
The "Generating Script(s)" column names the panel or data producer; the "Output
file" column names the backing data artifact, as elsewhere in this section.

| Display Item | Generating Script(s) | Depends On | Output file |
|---|---|---|---|
| Fig 1A (pipeline schematic) | `scripts/generate_phase2_figures.py` (panel) | None | `figures/panels/fig1a_pipeline_schematic.png` (schematic; no data file) |
| Fig 1B (1M null distribution, obs/null 0.52) | `scripts/generate_phase1_figures.py` (panel) | `scripts/permutation_1M.py` | `analysis/permutation_1M/results_1M.json`, `analysis/permutation_1M/null_distribution_1M.npy` |
| Fig 1C (lineage-stratified null) | `scripts/generate_phase1_figures.py` (panel) | `scripts/test_lineage_stratified_permutation.py` | `output/validation/lineage_stratified/lineage_stratified_results.json` |
| Fig 1D (human-mouse-lemur null, n=15) | built fresh in `docs/submission/plosone/figures/build_main_figures.py` | `analysis/mouse_lemur/` pipeline | `analysis/mouse_lemur/null_distribution.npy`, `analysis/mouse_lemur/procrustes_results.json` (obs value hard-coded in assembler; see Known gaps) |
| Fig 2A (per-type Krzanowski S heatmap, k=1,3,5) | `scripts/generate_phase3_figures.py` (panel) | `scripts/t3b_ellipsoid_alignment.py` | `output/mechanistic/ellipsoid_alignment/35type_alignment_scores.csv` |
| Fig 2B (aggregate S pre vs post rotation) | `scripts/generate_phase3_figures.py` (panel) | `scripts/t3b_ellipsoid_alignment.py` | `output/mechanistic/ellipsoid_alignment/permutation_results.json`, `35type_alignment_scores.csv` |
| Fig 2C (basal-ganglia three-pair Layer-2 replication) | `docs/submission/plosone/figures/build_fig2c_bg.py` | vendored basal-ganglia results | `docs/submission/plosone/figures/bg_results/layer2_results_{pair}.json`, `layer2_cpc1_drivers_{pair}_W2_schemeB.csv` (standalone deposit `Fig2C_bg_replication.tiff`) |
| Fig 3 (replication summary bar chart) | `scripts/generate_phase1_figures.py` (panel) | All replication scripts | All replication JSONs (Sun2023, PanSci, CellHint, Andrews, MCA × HCA, pan-Census) |
| Fig 4A (within-atlas precision, bootstrap CI forest) | built fresh in `docs/submission/plosone/figures/build_main_figures.py` | `analysis/bootstrap_rankings/bootstrap_ranking_analysis.py` | `analysis/bootstrap_rankings/bootstrap_summary.csv` |
| Fig 4B (within-atlas precision vs cross-atlas rank shift; rho = -0.40 in the revised figure, from `analysis/redteam/revision/rv13_precision_vs_shift_corrected.json`, and -0.41 in the figure as submitted) | built fresh in `docs/submission/plosone/figures/build_main_figures.py` | `analysis/cross_reference/cross_reference_analysis.py` | `analysis/cross_reference/master_ranking_table.csv` |
| Fig 4C (simulation recovery ceiling, rho ~ 0.45 at the calibrated signal) | built fresh in `docs/submission/plosone/figures/build_main_figures.py` | `analysis/simulation_study/simulation_study.py` (deposited grid); `analysis/simulation_study/sweep_spread.py` (calibrated curve) | `analysis/simulation_study/simulation_results.json` for the grid medians the panel plots, and `analysis/simulation_study/sweep_spread_results.json` for the calibrated ceiling line (median rho 0.4494 at calibrated signal 3.683). The grid does not evaluate at the calibrated signal -- it brackets it at rho ~ 0.42 (signal 3.0) and ~ 0.43 (signal 5.0), both of which understate the ceiling; Methods says so explicitly |
| Fig 5A (per-gene conservation C distribution; Hartigan dip) | `analysis/conserved_contribution/make_figure7.py` | `analysis/conserved_contribution/run_gate.py`, `make_table_s11.py` | `analysis/conserved_contribution/gate_results.json`, `gene_conservation_core.csv` |
| Fig 5B (C vs expression and Tau specificity) | `analysis/conserved_contribution/make_figure7.py` | `analysis/conserved_contribution/run_gate.py`, `run_robustness.py` | `analysis/conserved_contribution/gate_results.json`, `robustness_results.json` |
| Fig 5C (master-TF conservation enrichment vs matched backgrounds) | `analysis/conserved_contribution/make_figure7.py` | `analysis/conserved_contribution/run_gate.py`, `highN_tf_pvalues.py` | `analysis/conserved_contribution/gate_results.json`, `highN_tf_pvalues.json` |
| Fig 5D (per-gene C donor-split reproducibility) | `analysis/conserved_contribution/make_figure7.py` | (donor-stability run) | `analysis/conserved_contribution/donor_stability/donor_stability_results.json` |

### Supplementary figures

**History (December 2026).** As for the main figures: the scripts of this table built S1 to S5 Fig of the paper as submitted and no longer build the deposited files (table above).

Deposited in `figures/submission/supplementary/`.

| Display Item | Generating Script(s) | Depends On | Output file |
|---|---|---|---|
| S1 Fig A-B (independent PCA) | `scripts/build_submission_figures.py` | `analysis/independent_pca_sensitivity/run_independent_pca.py` | `analysis/independent_pca_sensitivity/independent_pca_results.json` |
| S1 Fig C-F (simulation study) | `scripts/build_submission_figures.py` (composites `figures/supplementary/figS7_simulation_study_polished.pdf`) | `analysis/simulation_study/simulation_figures.py`, `simulation_study.py` | `analysis/simulation_study/simulation_results.json` |
| S2 Fig A-B (PCA k-sensitivity) | `scripts/build_submission_figures.py` | `scripts/17_pca_sensitivity.py`, `scripts/18_pca_sensitivity_v2.py` | `output/validation/pca_sensitivity/pca_sensitivity_results.json` |
| S2 Fig C-D (Smart-seq2 protocol) | `scripts/build_submission_figures.py` | `scripts/14_smartseq2_sensitivity.py` | `output/phase2/sensitivity/smartseq2/sensitivity_results.json` |
| S2 Fig E (expanded negatives) | `scripts/build_submission_figures.py` | `analysis/expanded_negative_controls/expanded_negative_controls.py` | `analysis/within_species_matched/matched_control_results.json` |
| S2 Fig F (replication inventory) | `scripts/56_add_figs2_panel_f.py` | All replication outputs | All replication JSONs (Sun2023, PanSci, CellHint, Andrews, MCA × HCA, pan-Census, HCA × Tabula) |
| S3 Fig A-B (bootstrap rankings) | `scripts/composite_figS3.py` (invoked by `build_submission_figures.py`) | `analysis/bootstrap_rankings/bootstrap_ranking_analysis.py` | `analysis/bootstrap_rankings/bootstrap_summary.csv`, `bootstrap_rankings_raw.csv` |
| S4 Fig (matched-scale 6-type negative control) | `scripts/49_build_figS7_matched_scale.py` (producer retains the old `figS7` stem) | `scripts/09_negative_control_v2.py` | `output/phase2/negative_control_v2/negctrl_v2_results.json` |
| S5 Fig A-B (marker-similarity-stratified null: obs/null against cluster granularity K; per-type residual against marker-distinctness) | `analysis/sensitivity_analyses/markernull.py` (producer writes `figure_S8_markernull.{pdf,png}` to `docs/supplementary_materials/`, not the deposited `figS5_markernull.pdf`; see Known gaps) | (primary centroids; species-averaged gene-space) | `analysis/sensitivity_analyses/markernull_results.json` |

### Supplementary tables

**History (December 2026).** This table maps the supporting tables of the paper as submitted to their producers. S1, S10, S13 and S14 Table are no longer built by the scripts named here but by the review scripts of the table above; the other files are deposited as byte copies of the tables as submitted, so the producers named here still are the producers of their content. The paper as submitted had no S8 Table (the former ortholog-retention table was cut), and this table keeps the numbering of that paper: the two files of its S9 Table row are S8 Table and S9 Table of the revised paper, and S15 to S18 Table, new in the revision, have no row here.

For S1-S5 Table the canonical file of the paper as submitted was written or edited in place by the
materializer `scripts/46_synthesis_pass_supplementary_table_edits.py`; both the
content producer and the canonical file are listed. Item names follow the
manuscript's PLOS style, "S1 Table", throughout.

| Display Item | Generating Script(s) | Depends On | Output file |
|---|---|---|---|
| S1 Table (biological predictors + cross-atlas + three-species) | `analysis/biological_predictors/biological_predictors.py`, `analysis/ranking_replication/ranking_replication_analysis.py`; canonical via `scripts/46_synthesis_pass_supplementary_table_edits.py` (`edit_table_s1`) | `scripts/create_table_S1.py` | `analysis/biological_predictors/univariate_correlations.csv`, `analysis/cross_reference/master_ranking_table.csv` → `docs/supplementary_materials/table_S1.xlsx` |
| S2 Table (simulation + bootstrap CIs) | `analysis/simulation_study/simulation_study.py`, `analysis/bootstrap_rankings/bootstrap_ranking_analysis.py`; canonical via `46_synthesis…` (`edit_table_s2`) | `scripts/create_table_S2.py` | `analysis/simulation_study/simulation_results.json`, `analysis/bootstrap_rankings/bootstrap_summary.csv` → `docs/supplementary_materials/table_S2.xlsx` |
| S3 Table (CellHint rank reversal) | `analysis/cellhint_investigation/investigate_rank_reversal.py`; canonical via `46_synthesis…` (`edit_table_s3`) | `scripts/33_cellhint_replication.py` | `analysis/cellhint_investigation/` (rank-reversal artifacts) → `docs/supplementary_materials/table_S3.csv` |
| S4 Table (CellHint harmonization) | `analysis/harmonized_replication/harmonized_replication.py`; canonical via `46_synthesis…` (`edit_table_s4`) | `scripts/33_cellhint_replication.py` | `analysis/harmonized_replication/sensitivity_analysis.csv`, `correlation_results.json` → `docs/supplementary_materials/table_S4.csv` |
| S5 Table (35-type matching) | `scripts/08_cell_type_inventory.py`; canonical via `46_synthesis…` (`edit_table_s5`) | `scripts/02_qc_and_normalize.py` | `output/phase2/cell_type_inventory.csv` → `docs/supplementary_materials/table_S5.csv` |
| S6 Table (CPC1 driver genes) | `scripts/generate_table_S6.py` | `scripts/t3b_ellipsoid_alignment.py` | `output/mechanistic/ellipsoid_alignment/cpc_gene_table.csv`, `cpc_genes.json` → `docs/supplementary_materials/Table_S6_CPC1_driver_genes.xlsx` |
| S7 Table (Layer-1 ribosomal/housekeeping exclusion) | `analysis/sensitivity_analyses/layer1_exclusion.py` | `scripts/08_scaled_procrustes.py` | `analysis/sensitivity_analyses/layer1_exclusion_results.json` + per-variant `layer1_exclusion_ranking_*.csv`; canonical `docs/supplementary_materials/table_S7_layer1_housekeeping_exclusion.csv` has NO scripted writer (see Known gaps) |
| S9 Table (per-gene standardization: Layer-1 + CPC1 Scheme A/B) | `analysis/sensitivity_analyses/genestd_standardization.py` | `scripts/08_scaled_procrustes.py`, `scripts/t3b_ellipsoid_alignment.py` | `analysis/sensitivity_analyses/genestd_results.json` → `docs/supplementary_materials/table_S9_genestd_standardization.csv`, `table_S9_schemeB_CPC1_markers.csv` |
| S10 Table (marker-similarity-stratified null) | `analysis/sensitivity_analyses/markernull.py` | (primary centroids; species-averaged gene-space) | `analysis/sensitivity_analyses/markernull_results.json` → `docs/supplementary_materials/table_S10_markernull.csv` |
| S11 Table (per-gene cross-species conservation score C) | `analysis/conserved_contribution/make_table_s11.py` | `analysis/conserved_contribution/run_gate.py` | `analysis/conserved_contribution/gene_conservation_core.csv` → `docs/supplementary_materials/table_S11_gene_conservation.csv` |
| S12 Table (software environment) | NO IN-REPO PRODUCER; hand-authored, source `requirements.txt` (see Known gaps) | (none) | `docs/supplementary_materials/table_S12_software_environment.csv` |
| S13 Table (inventory of statistical tests and the multiple-comparison family) | `scripts/table1_formatting.py` (integrity pass applied in place; the historical from-scratch builders are not tracked -- see Known gaps) | (none; the inventory is the tracked artifact) | `docs/supplementary_materials/table_S13_test_inventory.xlsx` |
| S14 Table (Layer-2 subspace similarity against retained dimension, primate pairs) | `analysis/layer2_dimension_table/build_layer2_dimension_table.py` | `docs/submission/plosone/figures/bg_results/layer2_results_{pair}.json` | `analysis/layer2_dimension_table/table_S14_summary.json` → `docs/supplementary_materials/table_S14_layer2_dimension.csv` |

### Known gaps

The gaps in how figures and tables are produced are listed once, in the "Known
gaps" section of `reproduce/figure_script_map.md`, which is the authority for that
ground. The "(see Known gaps)" notes in the tables above refer to it.

They used to be restated here as well. The restatement has been removed rather
than resynchronised: it had already drifted from the original by the time anyone
noticed, which is what a second copy eventually does. One list is easier to keep
true than two that promise to agree.

---

## 3. Numerical claims → code

The numerical values behind the reportable claims in the manuscript and both Supporting
Information texts, S1 Text and S2 Text, each mapped to its generating script and persisted
output, and grouped by the location it now occupies in the
current five-figure paper. Subsection headers name that current location; `####`
sub-headers mark rows that spill to a different location than their block's primary
destination. Old-to-new figure/section renumbering history is in
`docs/submission/plosone/NUMBER_DIFF.md`.

**December 2026.** The rows of this section are the claims of the paper as submitted in
August 2026. A row whose value the revision changed gives the value that the revised paper
prints, the script and the file that hold it, and the submitted value, marked as such; a row
whose test the revised paper no longer reports says so. Claims that the revision added have
no row here (see the head of this document).

Status legend:
- **validate.py (<check name>)** -- value asserted by `reproduce/validate.py` (the named check).
- **mapped** -- value present in the deposit and reproducible from the cited output; not one of validate.py's automated checks.
- **computed** -- derived arithmetically from other rows or cited values; not separately persisted.
- **anchor** -- anchored to a source publication, not produced by this pipeline.
- **intermediate** -- an intermediate count in data acquisition, not persisted as a single artifact.
- **external** -- value lives in the self-contained basal-ganglia deposit, archived separately and
  not part of this repository; not checkable from the files here.

### Global cross-species coherence and its controls -- Results: configuration conserved (Fig 1); controls in Methods and S1 Text §1/§7/§9/§11


#### Configuration conserved -- primary coherence and lineage-stratified null (Results §1, Fig 1B/1C)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| matched cell types | 35 | `scripts/02_qc_and_normalize.py` | `output/phase2/scaled_35types/centroids_human_35.csv` | shape[0] |  | mapped |
| shared 1:1 ortholog genes | 16,959 | `src/cellwarp/procrustes.py` | `output/phase2/scaled_35types/centroids_human_35.csv` | shape[1] |  | mapped |
| PCA components | 33 | `scripts/08_scaled_procrustes.py` | `analysis/permutation_1M/results_1M.json` | `n_pca_components` |  | mapped |
| PCA variance retained | 95.2% | `scripts/08_scaled_procrustes.py` | `output/validation/pca_sensitivity/pca_sensitivity_results.json` | `ref.variance_explained` |  | mapped |
| primary obs/null | 0.522 | `scripts/08_scaled_procrustes.py` | `output/phase2/scaled_35types/procrustes_results_35.json` | computed: distance / null_median |  | validate.py (Global coherence obs/null (35 types)) |
| range of central 95% null | 0.507–0.545 | `scripts/permutation_1M.py` | `analysis/permutation_1M/null_distribution_1M.npy` (with `observed_procrustes_distance` from `results_1M.json`) | observed distance / the 97.5th and 2.5th percentiles of the null array = 0.5066 and 0.5446. `results_1M.json`'s `null_distribution_summary` carries the 0.01/0.1/1/5/95/99/99.9 percentiles only, so this range is not readable from it |  | mapped |
| primary p-value | < 10⁻⁶ | `scripts/permutation_1M.py` | `analysis/permutation_1M/results_1M.json` | `p_value` |  | validate.py (Global coherence p-value (1M primary)) |
| permutations | 1,000,000 | `scripts/permutation_1M.py` | `analysis/permutation_1M/results_1M.json` | `n_permutations` |  | mapped |
| lineage-strat obs/null | 0.668 | `scripts/test_lineage_stratified_permutation.py` | `output/validation/lineage_stratified/lineage_stratified_results.json` | `stratified_null.obs_null_ratio` |  | mapped |
| lineage-strat p | 0.0001 | same | same | `stratified_null.p_value` |  | mapped |
| within-lineage null tighter | 21.9% | `scripts/test_lineage_stratified_permutation.py` | `output/validation/lineage_stratified/lineage_stratified_results.json` | `distribution_comparison.pct_tighter` |  | mapped |

#### Macaque extension (→ S1 Text §7)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| macaque divergence | ~25 Mya | (manuscript anchor; ref 15) | n/a | n/a |  | anchor |
| macaque type count | n=12 | `analysis/macaque/reconstruct_macaque_pipeline.py` | `output/macaque_pipeline/reconstruction_qu12_results.json` | `types_included` length |  | mapped |
| macaque obs/null | 0.810 | same | same | `permutation_test.obs_null_ratio_median` |  | mapped |
| macaque p | 0.0043 | same | same | `permutation_test.p_value` |  | mapped |

#### Mouse-lemur replication (→ Results §1, Fig 1D)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| mouse lemur divergence | ~75 Mya | (manuscript anchor; ref 10) | n/a | n/a |  | anchor |
| mouse lemur type count | n=15 | `analysis/mouse_lemur/01_run_pipeline.py` | `analysis/mouse_lemur/procrustes_results.json` | `n_types` |  | mapped |
| mouse lemur obs/null | 0.34 (stored 0.3445; 0.346 as submitted) | `analysis/redteam/revision/rv11_mouse_lemur_rebuild.py` | `analysis/redteam/revision/rv11_mouse_lemur_rebuild.json` | `corrected.obs_null_ratio`; the run as submitted is `analysis/mouse_lemur/procrustes_results.json`, written by `analysis/mouse_lemur/01_run_pipeline.py` (`permutation_test.obs_null_ratio`) |  | validate.py (Mouse lemur: obs/null) |
| mouse lemur p | 9.999 × 10⁻⁵ (printed as p < 10⁻⁴) | same | same | `corrected.p_value` |  | validate.py (Mouse lemur: permutation p below the stated bound) |

#### Bootstrap and leave-one-out cross-validation (→ S1 Text §11)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| bootstrap iterations | 100 | `scripts/07_bootstrap.py` | `output/phase3/bootstrap/bootstrap_summary.json` | `n_bootstrap` |  | mapped |
| bootstrap subsample fraction | 50% | same | same | `subsample_fraction` |  | mapped |
| bootstrap CV | 0.004 | same | same | `distances.cv` |  | mapped |
| bootstrap stability gate | CV=0.2 | same | same | `gate_criterion.threshold` |  | mapped |
| bootstrap fraction sig | 100/100 | same | same | `p_values.fraction_significant_001` |  | mapped |
| LOOCV correct count | 35/35 | `scripts/08_loocv.py` | `output/validation/v2_loocv/v2_loocv_results.json` | `n_correct/n_total` |  | mapped |
| LOOCV mean ratio | 0.4201 | same | same | `mean_ratio` |  | mapped |
| LOOCV improvement | 58% | (computed: 1 − 0.4201 ≈ 0.58) | same | same |  | computed |

#### Independent-PCA sensitivity (→ S1 Text §1)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| indep-PCA obs/null | 0.473 | `analysis/independent_pca_sensitivity/run_independent_pca.py` | `analysis/independent_pca_sensitivity/independent_pca_results.json` | `permutation_test.obs_null_ratio` |  | validate.py (Independent PCA obs/null) |
| indep-PCA p | < 10⁻⁶ | same | same | `permutation_test.p_value` |  | mapped |
| indep-PCA Spearman ρ | 0.915 | same | same | `comparison_to_joint_pca.spearman_rho` |  | mapped |
| indep-PCA dramatic shifts | 2 of 35 | same | same | `comparison_to_joint_pca.n_dramatic_rank_changes` |  | mapped |

#### Mantel test (→ Methods: Procrustes framework / S1 Text §1)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| Mantel Pearson r | 0.789 | (Mantel) | `analysis/mantel_test/mantel_results.json` | `pearson_r` |  | mapped |
| Mantel Spearman rho | 0.737 | same | same | `spearman_r` |  | mapped |
| Mantel p (both) | < 0.001 | same | same | `pearson_p`, `spearman_p` |  | mapped |
| Mantel permutations | 10,000 | same | same | `n_permutations` |  | mapped |

#### Within-species and donor-split controls (→ S1 Text §9)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| within-species pairs | 24 | `analysis/expanded_negative_controls/expanded_negative_controls.py` | `analysis/within_species_matched/matched_control_results.json` | `all_pairs_stats.n` |  | mapped |
| within-species mean obs/null | 0.466 | same | same | `all_pairs_stats.mean_obs_null` |  | mapped |
| fraction more coherent | 71% | same | same | `all_pairs_stats.fraction_lower_than_cross_species` |  | mapped |
| random balanced splits | 100 | `analysis/donor_split/...` | `analysis/donor_split/donor_split_shared_pca_results.json` | `n_splits` |  | mapped |
| feasible cell types | 32/35 | same | same | `infeasible_types` length |  | mapped |
| median types per split | 31 | same | same | `within_species.median_n_types` |  | mapped |
| median PCA components | 32 | same | same | `pca_components` (median) |  | mapped |
| self-comparison value | 0.033 | same | same | `reference_values.self_comparison_obs_null` |  | mapped |
| within-species median | 0.375 | same | same | `within_species.median_obs_null_ratio` |  | mapped |
| within-species 95% CI | 0.318–0.423 | same | same | `within_species.ci_95` |  | mapped |
| cross-species median | 0.527 | same | same | `cross_species_matched.median_obs_null_ratio` |  | mapped |
| cross-species 95% CI | 0.485–0.584 | same | same | `cross_species_matched.ci_95` |  | mapped |
| delta median | +0.159 | same | same | `delta.median` |  | mapped |
| delta 95% CI | +0.100–+0.218 | same | same | `delta.ci_95` |  | mapped |
| positive splits | 100/100 | same | same | `delta.pct_positive` |  | mapped |
| indep-PCA delta | +0.157 | `analysis/donor_split/...` | `analysis/donor_split/donor_split_results.json` | `delta.median` (0.15739; `delta.mean` is 0.16021) |  | mapped |

### Conserved identity genes: per-gene conservation score C and master-TF enrichment -- Results §5 (Fig 5); extended in S1 Text §12

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| genes with defined C (of 16,959) | 15,940 | `analysis/conserved_contribution/make_table_s11.py` | `analysis/conserved_contribution/gate_results.json` | `n_valid` |  | mapped |
| C vs procrustes_contribution ρ (non-circularity) | 0.27 | `analysis/conserved_contribution/run_gate.py` | same | `rho_pearson_vs_circular_loading` |  | mapped |
| C vs expression Spearman ρ | 0.22 | same | same | `check2.spearman_C_vs_expr` |  | validate.py (Conserved-contribution: C vs expression Spearman) |
| C vs Tau specificity Spearman ρ | 0.06 | `analysis/conserved_contribution/run_robustness.py` | `analysis/conserved_contribution/robustness_results.json` | `rho_C_tau` |  | validate.py (Conserved-contribution: C vs specificity (Tau) Spearman) |
| Hartigan dip D (broad continuum) | 0.007 (p = 2.8 × 10⁻⁵) | `analysis/conserved_contribution/run_robustness.py` | `robustness_results.json`, `gate_results.json` | `dip_D`, `check1.dip_p` |  | validate.py (Conserved-contribution: Hartigan dip statistic D (broad continuum)) |
| master-TF median C-percentile | 0.94 | `analysis/conserved_contribution/run_gate.py` | `gate_results.json` | `check3a.median_Crank` |  | validate.py (Conserved-contribution: master-TF median C-percentile) |
| expression-matched background percentile | 0.54 | same | same | `check3a.null_median_Crank` |  | mapped |
| joint expr+specificity-matched background percentile | 0.76 | `analysis/conserved_contribution/highN_tf_pvalues.py` | `analysis/conserved_contribution/highN_tf_pvalues.json` | `joint_expr_tau_matched.null_median` |  | mapped |
| master-TF enrichment p vs both backgrounds (10⁶ draws) | < 10⁻⁶ (0 exceedances) | `analysis/conserved_contribution/highN_tf_pvalues.py` | `highN_tf_pvalues.json` | `*.p_empirical`, `*.exceedances` |  | mapped |
| TF fold-enrichment at conserved end (joint-matched) | 1.67 | `analysis/conserved_contribution/run_gate.py` | `gate_results.json` | `check3b.H_tf.fold` |  | mapped |
| CellMarker fold-enrichment (raw) | 1.89 | same | same | `check3b.H_cellmarker.fold` |  | mapped |
| conserved-set obs/null (geometry attribution) | 0.384 | same | same | `secondary.conserved.ratio` |  | validate.py (Conserved-contribution: conserved-set obs/null (geometry attribution)) |
| divergent-set obs/null | 0.709 | same | same | `secondary.divergent.ratio` |  | validate.py (Conserved-contribution: divergent-set obs/null (geometry attribution)) |
| expression-matched-random obs/null | 0.525 ± 0.012 | same | same | `secondary.matched_random_ratio_mean` (`_sd`) |  | validate.py (Conserved-contribution: expr-matched-random obs/null (geometry attribution)) |
| all-genes obs/null anchor | 0.522 | same | same | `secondary.validity_all_genes_ratio` |  | validate.py (Conserved-contribution: all-genes obs/null anchor (geometry attribution)) |
| donor-split cross-half C Spearman (median) | 0.80 | (donor-stability run) | `analysis/conserved_contribution/donor_stability/donor_stability_results.json` | `donor_split_cap10000.cross_half_C_spearman_median` |  | validate.py (Conserved-contribution: donor-split cross-half C Spearman) |
| top-quartile conserved-set Jaccard (donor-sensitivity) | 0.58 | `analysis/conserved_contribution/run_gate.py` | `gate_results.json` | `check4.highcount_jaccard` |  | mapped |
| cross-protocol C Spearman (10x vs Smart-seq2) | 0.59 | (donor-stability run) | `donor_stability/donor_stability_results.json` | `cross_protocol.spearman_C10x_vs_CSS` |  | validate.py (Conserved-contribution: cross-protocol C Spearman) |
| fresh-pull obs/null (Census re-acquisition) | 0.521 | (donor-stability run) | `donor_stability/donor_stability_results.json` | `validity.obs_null_full` |  | validate.py (Conserved-contribution: fresh-pull obs/null) |

#### Selection/derangement circularity control (→ S1 Text §10)

Tests whether selecting genes on the conservation score C manufactures the conserved-gene
geometry. The wrapper imports the published pipeline unmodified and only re-selects its inputs;
per draw it deranges the 35 mouse centroid rows, recomputes C, re-selects the top quartile, and
re-runs the obs/null. Pre-registered PASS conditions are stated in the script and echoed into
each summary under `preregistered_criteria_SURFACED_not_declared`. Six of the values below are
gated by `reproduce/validate.py`, which reads the deposited summaries. The conditions themselves
are stored as booleans and the harness compares numbers, so what is gated is their numeric
backing: the 1st percentile that condition 1 compares against (the real 0.384 it compares is
already gated from `gate_results.json`, above), and the z that condition 2 bounds.

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| real conserved obs/null (reproduced from scratch) | 0.384 | `analysis/selection_null/selection_null.py` | `analysis/selection_null/outputs/selection_null_summary_derangement.json` | `real.conserved_obs_null` | `selection_null.obs_null_ratio` | mapped (same quantity gated from `gate_results.json`) |
| full-space obs/null (reproduced from scratch) | 0.522 | same | same | `real.full_space_obs_null` | same | mapped |
| derangement sigma-null mean (± sd) | 0.991 ± 0.021 | same | same | `sigma_null.mean`, `sigma_null.sd` | `selection_null.make_draws` (mode=derangement) | validate.py (Selection null: derangement sigma-null mean) |
| derangement sigma-null 1st percentile | 0.927 | same | same | `sigma_null.p01` |  | validate.py (Selection null: derangement sigma-null 1st percentile) |
| derangement z | −29.5 | same | same | `real_position.z` |  | validate.py (Selection null: derangement z (real vs sigma-null)) |
| derangement draws at or below real | 0 of 1000 | same | same | `real_position.n_draws_at_or_below_real` |  | validate.py (Selection null: derangement draws at or below real) |
| label-shuffle sigma-null mean (± sd) | 0.983 ± 0.024 | same | `selection_null_summary_labelshuffle.json` | `sigma_null.mean`, `sigma_null.sd` | `make_draws` (mode=labelshuffle) | validate.py (Selection null: label-shuffle sigma-null mean) |
| label-shuffle z | −25.3 | same | same | `real_position.z` |  | validate.py (Selection null: label-shuffle z (real vs sigma-null)) |
| label-shuffle draws at or below real | 0 of 1000 | same | same | `real_position.n_draws_at_or_below_real` |  | mapped |
| conserved quartile size (every draw) | 3,985 of 15,940 valid | same | both summaries | `substrate.n_conserved_quartile`, `sigma_null.n_conserved_per_draw` |  | mapped |
| Q75 of C collapses under derangement | 0.59 → 0.08 | same | `sigma_null_draws_derangement.csv` | `substrate.Q75_real`; per-draw `q75` column |  | mapped (collapsed value is CSV-only; see Known gaps) |
| both pre-registered PASS conditions met | true, both modes | same | both summaries | `preregistered_criteria_SURFACED_not_declared.real_below_1st_percentile`, `.z_le_minus3` |  | mapped (numeric backing gated above) |

### Two-layer decomposition: centroid position and within-type covariance -- Results §2 (Fig 2)


#### Human–mouse two layers (Results §2, Fig 2A/2B)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| Layer 2 S at k=5 | 0.483 | `scripts/t3b_ellipsoid_alignment.py` | `output/mechanistic/ellipsoid_alignment/summary_stats.json` | `35type.mean_alignment.k=5.pre` |  | mapped |
| Layer 2 null mean | 0.375 | same | `output/mechanistic/ellipsoid_alignment/permutation_results.json` | `35type.label_shuffle_pre.k=5.null_mean` |  | mapped |
| Layer 2 p (k=5) | 0.0001 | same | same | `35type.label_shuffle_pre.k=5.p_value` |  | mapped |
| Layer 2 permutations | 10,000 | same | same | configured in `scripts/t3b_ellipsoid_alignment.py`; the count is not written to the results JSON |  | mapped |
| post-rotation S | 0.230 | same | `output/mechanistic/ellipsoid_alignment/summary_stats.json` | `35type.mean_alignment.k=5.post` |  | mapped |
| post-rotation null mean | 0.180 | same | `output/mechanistic/ellipsoid_alignment/permutation_results.json` | `35type.label_shuffle_post.k=5.null_mean` |  | mapped |
| post-rotation p | 0.0001 | same | same | `35type.label_shuffle_post.k=5.p_value` |  | mapped |
| Layer-1 vs Layer-2 ρ | −0.266 | same | `output/mechanistic/ellipsoid_alignment/35type_rigidity_correlation.csv` | `rho` (k=3, metric=pre) |  | mapped |
| Layer-1 vs Layer-2 p | 0.123 | same | same | same |  | mapped |

#### PanSci Layer-2 replication (→ Results §2 / S1 Text §6)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| Layer 2 PanSci pre-rotation S (k=5) | 0.396 | `scripts/t3b_ellipsoid_alignment_pansci.py` | `output/twolayer_pansci_replication/pansci_layer2_summary.json` | `layer2_pre_rotation.k5.S` |  | mapped |
| Layer 2 PanSci pre-rotation null mean | 0.302 | same | same | `layer2_pre_rotation.k5.null_mean` |  | mapped |
| Layer 2 PanSci post-rotation S (k=5) | 0.402 | same | same | `layer2_post_rotation.k5.S` |  | mapped |
| Layer 2 PanSci post-rotation null mean | 0.360 | same | same | `layer2_post_rotation.k5.null_mean` |  | mapped |
| Layer 2 PanSci p (pre & post, k=5) | < 10⁻⁴ | same | same | `layer2_pre_rotation.k5.p`, `layer2_post_rotation.k5.p` |  | mapped |

#### Cross-protocol length bias: why the whole-cell vs single-nucleus pair is uninformative for Layer 2 (S2 Text)

S2 Text substantiates one sentence of Results §2. Its numerical claims are indexed here; the
PanSci Layer-2 statistics it quotes are the rows immediately above and are not repeated. Four
of its values are in the separately archived basal-ganglia deposit rather than in this
repository, and carry Status = external.

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| primary human cells entering the centroids | 62,708 | `analysis/sensitivity_analyses/pseudobulk_centroids.py` | `analysis/sensitivity_analyses/pseudobulk_centroids_results.md` | "Cells: 62,708 human / 59,745 mouse, 0 zero-library cells" |  | mapped |
| primary mouse cells entering the centroids | 59,745 | `scripts/14_smartseq2_sensitivity.py` | `output/phase2/sensitivity/smartseq2/sensitivity_results.json` | `mouse_cells.total` |  | mapped |
| mouse protocol split (10x / Smart-seq2) | 67.0% / 33.0% | same | same | `mouse_cells.10x_only` = 40,019 and `mouse_cells.smartseq2` = 19,726 of 59,745; `mouse_cells.smartseq2_fraction` = 0.33017 |  | mapped |
| human protocol split (10x / Smart-seq2 or -seq3) | 92.9% / 7.1% (93.0% / 7.0% as submitted) | no script: written by a command of revision brief 3 kept in `analysis/redteam/revision/COMMANDS_brief3.log` (`analysis/redteam/revision/LOOKUPS_brief3.md` describes it) | `analysis/redteam/revision/l3a_primary_cells_per_type.csv` | column `assays`, summed over the 35 human rows: 58,280 cells on 10x and 4,428 on Smart-seq2 or Smart-seq3, of 62,708. The split as submitted came from `analysis/census_replication/item2_assay_composition.py`, whose `item2_assay_results.json` is deliberately not tracked (it needs the optional `cellxgene-census` extra and reaches the network) |  | mapped |
| PanSci obs-to-null ratio, pre- then post-rotation | 1.31 → 1.12 | `scripts/t3b_ellipsoid_alignment_pansci.py` | `output/twolayer_pansci_replication/pansci_layer2_summary.json` | computed: `layer2_pre_rotation.k5.S` / `.null_mean` = 1.3132, and `layer2_post_rotation.k5.S` / `.null_mean` = 1.1159 |  | computed |
| PanSci types ribosomal-dominated on rank-1 CPC1 | 0 of 16 | same | same | `cpc1_classification.ribosomal_dominated_count` = 0; the denominator is `per_type_correlation.n` = 16 |  | mapped |
| nuclear rank-1 CPC1 drivers (the seven S2 Text names as examples) | ARHGAP15, DOCK2, MBNL1, DPYD, KCNIP4, CALCRL, SPTBN1 | same | `output/twolayer_pansci_replication/cpc1_drivers_pansci.csv` | `rank1_driver_symbol`; all seven occur, among 12 distinct symbols across the 16 types, so the list is illustrative rather than exhaustive, as "for example" states |  | mapped |
| B cell CPC1 variance fraction, whole-cell vs PanSci | 0.083 vs 0.372 (≈4.5×) | same | same | `cpc1_var_frac_TS` = 0.0829 and `cpc1_var_frac_PanSci` = 0.3718 on the `B cell` row; ratio 4.485 |  | mapped |
| within-species CPC1 variance asymmetry, whole-cell analysis | up to ≈8× | `scripts/generate_table_S6.py` | `docs/supplementary_materials/Table_S6_CPC1_driver_genes.xlsx` | sheet `CPC1_summary`, max of `human_CPC1_var_explained` / `mouse_CPC1_var_explained` over the 35 types = 8.71× (fibroblast, 7.94 vs 69.17) |  | mapped |
| PanSci rank-1 driver median genomic span vs ribosomal-protein genes | 334,401 bp vs 11,898 bp (≈28×) | (basal-ganglia deposit) | `gene_lengths.csv` in that deposit; not tracked here | n/a |  | external |
| the same comparison on canonical transcript length | 4,392 bp vs 994 bp (≈4.4×) | (basal-ganglia deposit) | same | n/a |  | external |
| primate CPC1 loading vs gene length, pooled Spearman ρ | 0.40 to 0.41 (transcript) and 0.56 to 0.58 (genomic span) across the three pairs; ≈0.34 and ≈0.44 as submitted | (basal-ganglia deposit); the quoted values are collected here by `analysis/redteam/revision/rv6_bg_quoted_numbers.py` | `analysis/redteam/revision/rv6_bg_quoted_numbers.json`; the regression itself is `layer2_length_regression*.json` in that deposit, not tracked here | `table`, statement 18a, `recovered_counts.value`: Human–Macaque 0.413 and 0.584, Human–Marmoset 0.399 and 0.564, Macaque–Marmoset 0.408 and 0.563 (to full precision in `sides.recovered_counts.length_regression`, weighting `W0_unscaled`); the paper gives the smallest and the largest of the three for each length (0.3988 and 0.4132; 0.5626 and 0.5841); `as_distributed.value` holds the values as submitted |  | mapped |
| the same correlation under per-gene standardization | between 0.15 and 0.25 across the three pairs and the two length measures (≈0.24 as submitted) | same | same | `table`, statement 18a, `recovered_counts.value`, `standardized_transcript` and `standardized_span`: Human–Macaque 0.189 and 0.255, Human–Marmoset 0.164 and 0.225, Macaque–Marmoset 0.153 and 0.228 (to full precision in `sides.recovered_counts.length_regression`, weighting `W2_schemeB`); the paper gives the smallest and the largest of the six (0.1526 and 0.2547); statement 18c, `recovered_counts.value` = 0.189, is the Human–Macaque value on transcript length (`as_distributed.value` = 0.243) |  | mapped |

The 44-fold length disparity from an earlier internal analysis is not indexed: S2 Text itself
records that it does not reproduce from the tracked table and that no argument depends on it.

#### CPC1 drivers under per-gene standardization (→ S1 Text §3)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| CPC1 ribosomal-dominated types (primary weighting) | 25/35 | `analysis/sensitivity_analyses/genestd_standardization.py` | `analysis/sensitivity_analyses/genestd_results.json` | `cpc1.base.n_ribosomal_dominated` |  | mapped |
| CPC1 ribosomal-dominated types (Scheme B per-gene std) | 1/35 | same | same | `cpc1.B.n_ribosomal_dominated` |  | mapped |
| Layer-1 obs/null under per-gene std (Scheme A / B) | 0.606 / 0.487 | same | same | `layer1.A.obs_null`, `layer1.B.obs_null` |  | mapped |
| per-type ranking ρ vs primary (Scheme A / B) | 0.54 / 0.76 | same | same | `layer1.A.ranking_rho_vs_primary`, `layer1.B.ranking_rho_vs_primary` |  | mapped |

### Primate covariance replication -- basal ganglia, three pairs -- Results §2 (Fig 2C)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| BG Human–Macaque: post-rotation compression (k=5, W2) | 0.682 (< 1, compresses; 0.628 as submitted) | (vendored: basal-ganglia deposit) | `docs/submission/plosone/figures/bg_results/layer2_results_Human_Macaque.json` | `W2_schemeB.layer2.k5.compression_ratio_post_over_pre` |  | validate.py (BG Human-Macaque: post-rotation compression (k=5, W2)) |
| BG Human–Macaque: post-rotation permutation p (k=5, W2) | 9.999 × 10⁻⁵ | (vendored: basal-ganglia deposit) | `docs/submission/plosone/figures/bg_results/layer2_results_Human_Macaque.json` | `W2_schemeB.layer2.k5.p_post` |  | validate.py (BG Human-Macaque: post-rotation permutation p (k=5, W2)) |
| BG Human–Macaque: identity-marker rank-1 drivers (W2) | 11 (of 55; 18 as submitted) | (vendored: basal-ganglia deposit) | `docs/submission/plosone/figures/bg_results/layer2_results_Human_Macaque.json` | `W2_schemeB.rank1_class_counts.canonical identity marker` |  | validate.py (BG Human-Macaque: identity-marker driver count (W2)) |
| BG Human–Macaque: matched cell types | 55 | (vendored: basal-ganglia deposit) | `docs/submission/plosone/figures/bg_results/layer2_results_Human_Macaque.json` | `n_types` |  | validate.py (BG Human-Macaque: n_types) |
| BG Human–Marmoset: post-rotation compression (k=5, W2) | 0.577 (< 1, compresses; 0.594 as submitted) | (vendored: basal-ganglia deposit) | `docs/submission/plosone/figures/bg_results/layer2_results_Human_Marmoset.json` | `W2_schemeB.layer2.k5.compression_ratio_post_over_pre` |  | validate.py (BG Human-Marmoset: post-rotation compression (k=5, W2)) |
| BG Human–Marmoset: post-rotation permutation p (k=5, W2) | 9.999 × 10⁻⁵ | (vendored: basal-ganglia deposit) | `docs/submission/plosone/figures/bg_results/layer2_results_Human_Marmoset.json` | `W2_schemeB.layer2.k5.p_post` |  | validate.py (BG Human-Marmoset: post-rotation permutation p (k=5, W2)) |
| BG Human–Marmoset: identity-marker rank-1 drivers (W2) | 9 (of 52; 7 as submitted) | (vendored: basal-ganglia deposit) | `docs/submission/plosone/figures/bg_results/layer2_results_Human_Marmoset.json` | `W2_schemeB.rank1_class_counts.canonical identity marker` |  | validate.py (BG Human-Marmoset: identity-marker driver count (W2)) |
| BG Human–Marmoset: matched cell types | 52 | (vendored: basal-ganglia deposit) | `docs/submission/plosone/figures/bg_results/layer2_results_Human_Marmoset.json` | `n_types` |  | validate.py (BG Human-Marmoset: n_types) |
| BG Macaque–Marmoset: post-rotation compression (k=5, W2) | 0.690 (< 1, compresses; 0.704 as submitted) | (vendored: basal-ganglia deposit) | `docs/submission/plosone/figures/bg_results/layer2_results_Macaque_Marmoset.json` | `W2_schemeB.layer2.k5.compression_ratio_post_over_pre` |  | validate.py (BG Macaque-Marmoset: post-rotation compression (k=5, W2)) |
| BG Macaque–Marmoset: post-rotation permutation p (k=5, W2) | 9.999 × 10⁻⁵ | (vendored: basal-ganglia deposit) | `docs/submission/plosone/figures/bg_results/layer2_results_Macaque_Marmoset.json` | `W2_schemeB.layer2.k5.p_post` |  | validate.py (BG Macaque-Marmoset: post-rotation permutation p (k=5, W2)) |
| BG Macaque–Marmoset: identity-marker rank-1 drivers (W2) | 8 (of 52; 5 as submitted) | (vendored: basal-ganglia deposit) | `docs/submission/plosone/figures/bg_results/layer2_results_Macaque_Marmoset.json` | `W2_schemeB.rank1_class_counts.canonical identity marker` |  | validate.py (BG Macaque-Marmoset: identity-marker driver count (W2)) |
| BG Macaque–Marmoset: matched cell types | 52 | (vendored: basal-ganglia deposit) | `docs/submission/plosone/figures/bg_results/layer2_results_Macaque_Marmoset.json` | `n_types` |  | validate.py (BG Macaque-Marmoset: n_types) |

### Cross-atlas replications of the configuration -- Results §3 (Fig 3); inventory in S1 Text §6 / S2 Fig(F)


#### Replication observed-to-null (Results §3, Fig 3)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| Sun2023 type count | n=15 | `scripts/17_sun2023_expanded.py` | `output/validation/sun2023_replication_expanded/sun2023_expanded.json` | `procrustes.n_types` |  | mapped |
| Sun2023 obs/null | 0.554 | same | same | `procrustes.obs_null_ratio` |  | mapped |
| Sun2023 p | 0.0001 | same | same | `procrustes.p_value` |  | mapped |
| PanSci type count | n=16 | `scripts/pansci_replication.py` | `output/validation/pansci_replication/pansci_replication.json` | `procrustes.n_types` |  | mapped |
| PanSci obs/null | 0.552 | same | same | `procrustes.obs_null_ratio` |  | mapped |
| PanSci p | 0.0001 | same | same | `procrustes.p_value` |  | mapped |
| CellHint cells | 2.87M | (CellHint dataset metadata) | (anchor: Xu et al. 2023) | n/a |  | anchor |
| CellHint type count | n=15 | `scripts/33_cellhint_replication.py` | `output/validation/cellhint_replication/cellhint_replication.json` | `procrustes.n_types` |  | mapped |
| CellHint obs/null | 0.448 | same | same | `procrustes.obs_null_ratio` |  | validate.py (CellHint obs/null) |
| CellHint p | 0.0001 | same | same | `procrustes.p_value` |  | validate.py (CellHint p-value) |
| pan-Census type count | n=22 | `analysis/census_replication/02_run_replication.py` | `analysis/census_replication/replication_results.json` | `n_cell_types` |  | mapped |
| pan-Census datasets | 15 | `data/replication/pan_census_manifest.csv` | same CSV | `df.shape[0]` |  | mapped |
| pan-Census obs/null | 0.812 (0.811 as submitted) | `analysis/redteam/revision/rv10_pan_census_rebuild.py` | `analysis/redteam/revision/rv10_pan_census_rebuild.json` | `step3_corrected.permutation_test.obs_null_ratio`; the run as submitted is `analysis/census_replication/replication_results.json`, written by `analysis/census_replication/02_run_replication.py` (`permutation_test.obs_null_ratio`) |  | mapped |
| pan-Census p | 9.999 × 10⁻⁵ (printed as p < 10⁻⁴) | same | same | `step3_corrected.permutation_test.p_value` |  | mapped |
| Andrews obs/null | 0.656 (0.797 as submitted) | `analysis/redteam/revision/rv8_andrews_rebuild.py` | `analysis/redteam/revision/rv8_andrews_rebuild.json` | `corrected.obs_null_ratio`; the run as submitted is `output/validation/andrews_replication/andrews_replication_results.json` (`obs_null_ratio`), written by `scripts/31_andrews_replication.py` |  | mapped |
| Andrews p | 0.022, exact (16 of the 720 relabelings; 0.1159 from sampled permutations as submitted) | `analysis/redteam/revision/rv19_exact_p_six_landmarks.py` | `analysis/redteam/revision/rv19_exact_p_six_landmarks.json` | `tests.a_andrews.exact.exact_p` |  | mapped |
| Andrews n | 6 | same | same | `tests.a_andrews.n_types` |  | mapped |
| MCA × HCA obs/null | 0.733 (1.003 as submitted) | `analysis/redteam/revision/rv9_hca_mca_rebuild.py` | `analysis/redteam/revision/rv9_hca_mca_rebuild.json` | `step4.mca_x_hca.corrected.obs_null_ratio`; the run as submitted is `output/validation/t1a_replication/t1a_results.json` (`t1a_procrustes.obs_null_ratio`), written by `scripts/14_t1a_replication.py` |  | mapped |
| MCA × HCA p | 9.999 × 10⁻⁵ (printed as p < 10⁻⁴; 0.542 as submitted) | same | same | `step4.mca_x_hca.corrected.p_value` |  | mapped |
| MCA × HCA n | 17 | same | same | `step4.mca_x_hca.corrected.n_types` |  | mapped |
| HCA × Tabula obs/null | 0.275 (0.728 as submitted) | `analysis/redteam/revision/rv9_hca_mca_rebuild.py` | `analysis/redteam/revision/rv9_hca_mca_rebuild.json` | `step4.within_human_control_hca_vs_tabula_sapiens.corrected.obs_null_ratio`; the run as submitted is `output/validation/hca_centroid_comparison/hca_centroid_comparison.json` (`comparison_a.obs_null_ratio`), written by `scripts/15_hca_centroid_comparison.py` |  | mapped |
| HCA × Tabula p | 0.0014, exact (1 of the 720 relabelings; 0.003 from sampled permutations as submitted) | `analysis/redteam/revision/rv19_exact_p_six_landmarks.py` | `analysis/redteam/revision/rv19_exact_p_six_landmarks.json` | `tests.b_within_human_control.exact.exact_p` |  | mapped |
| HCA × Tabula n | 6 | same | same | `tests.b_within_human_control.n_types` |  | mapped |
| Andrews scaling | 0.601 in the corrected run (0.229 in the run as submitted; the texts print neither) | `analysis/redteam/revision/rv8_andrews_rebuild.py` | `analysis/redteam/revision/rv8_andrews_rebuild.json` | `corrected.scaling`; as submitted, `scaling` of `output/validation/andrews_replication/andrews_replication_results.json` |  | mapped |
| MCA scaling | 1.142 in the corrected run (0.267 in the run as submitted; the texts print neither) | `analysis/redteam/revision/rv9_hca_mca_rebuild.py` | `analysis/redteam/revision/rv9_hca_mca_rebuild.json` | `step4.mca_x_hca.corrected.scaling`; as submitted, `t1a_procrustes.scaling` of `output/validation/t1a_replication/t1a_results.json` |  | mapped |

#### Per-replication cross-atlas ranking (→ Results §4 / S3 Fig B)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| Sun ranking ρ | +0.19 (+0.15 as submitted) | `analysis/redteam/gate1/followup/v8_matched_n_reruns.py` | `analysis/redteam/gate1/followup/v8_matched_n_reruns.json` | `rows.Sun2023.matched_n_rho` = 0.189, the correlation on the 15 cell types the pair shares; to six decimals in `analysis/redteam/revision/s13_inventory_closed_v2.json`, `rows.24.value`. As submitted: `rigidity_ranking.rho` of `output/validation/sun2023_replication_expanded/sun2023_expanded.json` |  | validate.py (Cross-atlas CI (Sun2023): rho as read from the source artifact) |
| Sun ranking p | 0.50 (0.60 as submitted) | `docs/submission/plosone/revision/tables/src/build_S15.py` (it takes the p-value from the closed inventory) | `docs/supplementary_materials/table_S15_ranking_agreement.csv` | row `Procrustes residual`, `Sun 2023`, column `raw_p`; entry T25 of the closed inventory |  | mapped |
| PanSci ranking ρ | +0.14 (+0.19 as submitted) | `analysis/redteam/gate1/followup/v8_matched_n_reruns.py` | `analysis/redteam/gate1/followup/v8_matched_n_reruns.json` | `rows.PanSci.matched_n_rho` = 0.141, on the 16 cell types the pair shares; to six decimals in `analysis/redteam/revision/s13_inventory_closed_v2.json`, `rows.25.value`. As submitted: `rigidity_ranking.rho` of `output/validation/pansci_replication/pansci_replication.json` |  | validate.py (Cross-atlas CI (PanSci): rho as read from the source artifact) |
| PanSci ranking p | 0.60 (0.47 as submitted) | `docs/submission/plosone/revision/tables/src/build_S15.py` (it takes the p-value from the closed inventory) | `docs/supplementary_materials/table_S15_ranking_agreement.csv` | row `Procrustes residual`, `PanSci`, column `raw_p`; entry T26 of the closed inventory |  | mapped |
| CellHint ranking ρ | −0.39 | `output/validation/cellhint_replication/cellhint_replication.json` | same | `rigidity_ranking.rho` |  | mapped |
| CellHint ranking p | 0.16 | same | same | `rigidity_ranking.p_value` |  | mapped |
| pan-Census ranking ρ | −0.30 (−0.05 as submitted) | `analysis/redteam/revision/rv10_pan_census_rebuild.py` | `analysis/redteam/revision/rv10_pan_census_rebuild.json` | `step4_ranking_at_matched_n_as_V8.corrected.matched_n_rho`; as submitted, `ranking_correlation.spearman_rho` of `analysis/census_replication/replication_results.json` |  | validate.py (Cross-atlas CI (pan-Census): rho as read from the source artifact) |
| CellHint harmonized ρ | −0.04 | `analysis/harmonized_replication/correlation_results.json` | same | `rho` |  | mapped |
| harmonized n | 12 | same | same | `n_types` |  | mapped |

### Macaque extension: matched-n controls and per-type ranking dependence -- S1 Text §7

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| three-way ortholog space | 13,927 genes | `analysis/macaque/reconstruct_macaque_pipeline.py` | `output/macaque_pipeline/reconstruction_qu12_results.json` | `gene_space` |  | mapped |
| three-way fraction | 82.1% | (computed: 13927/16959) | n/a | n/a |  | computed |
| macaque-vs-HM obs/null | 0.810 | same | `output/macaque_pipeline/reconstruction_qu12_results.json` | `permutation_test.obs_null_ratio_median` |  | mapped |
| matched-n HM obs/null | 0.440 | same | `output/macaque_pipeline/human_mouse_12type_control.json` | `control_16959.permutation_test.obs_null_ratio_median` |  | mapped |
| matched-n HM p | 0.0001 | same | same | `control_16959.permutation_test.p_value` |  | mapped |
| no-immune subset n | 7 | same | `output/macaque_pipeline/reconstruction_qu7_D1_results.json` | `n_types_analyzed` |  | mapped |
| no-immune subset obs/null | 0.733 | same | same | `permutation_test.obs_null_ratio_median` |  | mapped |
| no-immune p | 0.013 | same | `output/macaque_pipeline/m1_close_table1_summary.json` | `no_immune_sensitivity_n7_D1.p_value` = 0.0128, which the text and S13 Table print; its `p_value_note` says why it supersedes the 0.0125 of `permutation_test.p_value` in `reconstruction_qu7_D1_results.json`, which this row named |  | mapped |
| matched-n HM 7-type obs/null | 0.485 | same | `output/macaque_pipeline/human_mouse_7type_control.json` | `permutation_test.obs_null_ratio_median` |  | mapped |
| matched-n HM 7-type p | 0.0006 | same | same | `permutation_test.p_value` |  | mapped |
| divergence ranking ρ | 0.147 | same | `output/macaque_pipeline/m1_close_table1_summary.json` | `spearman_ranking_correlation.rho` |  | mapped |
| divergence ranking p | 0.649 | same | same | `spearman_ranking_correlation.p_value` |  | mapped |

#### Mouse-lemur ranking (→ Methods: Data and cell-type matching, which carries the mouse-lemur parameters / Results §1)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| mouse lemur ρ vs primary | 0.318 in the corrected run (p = 0.248); 0.157 (p = 0.576) in the run as submitted; the texts print neither | `analysis/redteam/revision/rv11_mouse_lemur_rebuild.py` | `analysis/redteam/revision/rv11_mouse_lemur_rebuild.json` | `corrected.ranking_vs_primary.rho`; the run as submitted is `analysis/mouse_lemur/ranking_correlation.json` (`vs_primary.rho`), written by `analysis/mouse_lemur/01_run_pipeline.py` |  | mapped |
| mouse lemur p | 0.248 in the corrected run (0.576 in the run as submitted) | same | same | `corrected.ranking_vs_primary.p` |  | mapped |

#### Hepatocyte rank/SSR reversal (S1 Text §7)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| hepatocyte rank HM | 12/12 | same | `output/macaque_pipeline/m1_close_table1_summary.json` | `hepatocyte_rank_reversal.human_mouse_12type` ("12/12 (most rigid, %SSR=2.0%)") |  | mapped |
| hepatocyte SSR HM | 2.0% | same | `output/macaque_pipeline/m1_close_table1_summary.json` | `hepatocyte_rank_reversal.human_mouse_12type`; the underlying 2.0295 is `control_16959.per_type_residuals_ranked[11].pct_ssr` in `human_mouse_12type_control.json`, reachable only once hepatocyte is known to be rank 11 |  | mapped |
| hepatocyte rank macaque | 1/12 | same | `output/macaque_pipeline/m1_close_table1_summary.json` | `human_macaque_12type.hepatocyte_rank_of_n` |  | mapped |
| hepatocyte SSR macaque | 47.3% | same | same | `human_macaque_12type.hepatocyte_pct_ssr` |  | mapped |

### Biological predictors of per-type divergence -- S1 Table (per-type unresolvability = Results §4)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| features tested | 15 | `analysis/biological_predictors/biological_predictors.py` | `analysis/biological_predictors/univariate_correlations.csv` | `df.shape[0]` |  | mapped |
| cell count ρ | 0.052 | `scripts/confound_cellcount_rigidity.py` | `output/cellcount_confound/cellcount_confound_results.json` | `spearman_rho` |  | mapped |
| tissue breadth ρ | −0.13 | `analysis/biological_predictors/biological_predictors.py` | `analysis/biological_predictors/univariate_correlations.csv` | "Tissue breadth" row |  | mapped |
| mean expression ρ | −0.06 | same | same | "Mean expression level" row |  | mapped |
| progenitor ρ | 0.43 | same | same | "Is progenitor" row |  | mapped |
| progenitor p | 0.01 | same | same | same |  | mapped |
| elastic net LOO R² | −0.064 | same | `analysis/biological_predictors/multivariate_model_results.json` | `loo_cv.elastic_net_r2` |  | mapped |
| random forest LOO R² | −0.046 | same | same | `loo_cv.random_forest_r2` (−0.04583) |  | mapped |

### Per-type divergence precise within-atlas, not resolvable across -- Results §4 (Fig 4); simulation in Methods; bootstrap in S3 Fig


#### Simulation power and ranking ceiling (→ Methods: Simulation; Fig 4C)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| sim type counts | n=15,25,35 | `analysis/simulation_study/simulation_study.py` | `analysis/simulation_study/simulation_results.json` | `power_curve` |  | mapped |
| sim detection power | 100% | same | same | `power_curve` (calibrated row) |  | mapped |
| sim FPR at α=0.05 | 4.8% | same | same | `null_calibration.rejection_rate_05` |  | mapped |
| ranking ceiling (at the calibrated signal; the value Fig 4C plots) | ρ ≈ 0.45 | `analysis/simulation_study/sweep_spread.py` | `analysis/simulation_study/sweep_spread_results.json` | `sweep` entry at the deposited spread, `recovery` median_rho = 0.4494 at calibrated signal 3.683 |  | mapped |
| ranking ceiling (deposited grid, which does not evaluate at the calibrated signal) | ρ ≈ 0.42 at signal 3.0, ≈ 0.43 at signal 5.0 | `analysis/simulation_study/simulation_study.py` | `analysis/simulation_study/simulation_results.json` | `ranking_recovery` at 200 cells/type; Methods states both bracket and understate the calibrated ceiling |  | mapped |
| test-retest ρ | 0.994 | same | same | `stability` |  | mapped |
| cross-atlas ranking ρ across the four independent atlas pairs | +0.19, +0.14, −0.14, −0.30; mean −0.03, median 0.00 (as submitted: +0.15, +0.19, −0.05, −0.14; mean +0.04, median +0.05) | (descriptive; the four are Sun2023, PanSci and pan-Census in the per-replication ranking block above, plus CellHint at the matched 15 types, −0.139, in the CellHint-diagnostics block below; Table 1 and S15 Table hold all four. The −0.39 in the per-replication block is `cellhint_replication.json` `rigidity_ranking.rho`, a different quantity that the manuscript does not print) | n/a | n/a |  | computed |

#### Bootstrap ranking stability (→ Results §4 / S3 Fig A)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| bootstrap iterations | 1,000 | `analysis/bootstrap_rankings/bootstrap_ranking_analysis.py` | `analysis/bootstrap_rankings/bootstrap_summary.csv` | (configured) |  | mapped |
| all stable (CI ≤ 10) | 35/35 | same | same | `(df.ci_width <= 10).all()` |  | mapped |
| median CI width | 3 | same | same | `df.ci_width.median()` |  | mapped |
| max CI width | 7 | same | same | `df.ci_width.max()` |  | mapped |
| CI=0 type count | 5 | same | same | `(df.ci_width == 0).sum()` |  | mapped |

#### Within- vs cross-atlas inversion (→ Results §4, Fig 4B / S3 Fig B)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| CI-width vs cross-atlas rank-shift ρ (reported in Fig 4B / S3 Fig B) | −0.40 (95% CI −0.73 to +0.08, p = 0.080, n = 20); −0.410 (p = 0.073) as submitted | `analysis/redteam/revision/rv13_precision_vs_shift_corrected.py` | `analysis/redteam/revision/rv13_precision_vs_shift_corrected.json` | `rv13.rho` = −0.4006, `rv13.fisher_ci95`, `rv13.p` = 0.0801. As submitted: `analysis/cross_reference/convergent_types_summary.md`, "Spearman ρ (CI width vs mean rank shift)" = −0.410 and "Spearman p-value" = 0.0727, written by `analysis/cross_reference/cross_reference_analysis.py` |  | mapped |
| CI vs cross-atlas p | 0.080 (0.073 as submitted) | same | same | `rv13.p` |  | mapped |
| n in ≥2 replications | 20 | same | same | `rv13.n` |  | mapped |

### Nine mechanistic null tests for the per-type ranking -- summary claims (S1 Text §8)


#### Mechanistic nulls (S1 Text §8)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| tests run | 9 (10 as submitted; the drug-target test, Row 10 of the table below, is no longer reported) | (this section: per-test table below) | (see per-test mechanistic-null table below) | n/a |  | computed |
| n=35 (most tests) | 35 | various mechanistic-null scripts | various | various |  | computed |
| power at ρ≈0.30 | ~37% | n/a -- analytic approximation, not a deposited computation | n/a | Stated in `docs/submission/plosone/manuscript_combined.txt:95` and `S1_Text.txt:62`, both hedged ("roughly", "~"), as the power of a Spearman correlation at n = 35, α = 0.05 two-sided. No artifact holds it. `simulation_results.json`'s `power_curve` is **not** this quantity: it is the detection rate of the global coherence permutation test against signal strength, and at the signal where recovery reaches ρ ≈ 0.30 it reads 1.0 |  | computed |
| TF complexity ρ | −0.229 | `scripts/13_tf_complexity.py` | `output/phase2/mechanistic/tf_complexity/tf_complexity_vs_residual.csv` | aggregated |  | mapped |
| PPI best ρ | 0.291 | `scripts/19_ppi_centrality.py` | `output/mechanistic/ppi_centrality/ppi_centrality_results.json` | `correlation_results[*].spearman_rho` (max) |  | mapped |
| enhancer ρ | +0.429 against the Procrustes residual (−0.429 as submitted, against the rigidity score, which is minus the residual) | `scripts/t3e_step3b_enhancer.py` | `output/validation/t3e_enhancer/t3e_step3b_summary.md` | "Spearman ρ"; the stored value is −0.429 (`spearman_rho` of `output/validation/t3e_enhancer/spearman_primary_result.json`), the correlation with the rigidity score |  | mapped |
| enhancer n | 6 | same | same | "n (cell types)" |  | mapped |

#### CellHint replication diagnostics (→ S1 Text §6 / S3–S4 Table)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| CellHint matched 15-type ρ | −0.139 | `analysis/harmonized_replication/harmonized_replication.py` | `analysis/harmonized_replication/sensitivity_analysis.csv` | `0_unharmonized` row |  | mapped |
| CellHint matched p | 0.62 | same | same | same row |  | mapped |
| CellHint harmonized ρ | −0.04 | same | `analysis/harmonized_replication/correlation_results.json` | `rho` |  | mapped |
| CellHint harmonized n | 12 | same | same | `n_types` |  | mapped |

### Primary-pipeline parameters and counts -- Methods


#### Data, gene-space and pipeline parameters (Methods)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| Tabula Sapiens cells | 1,136,218, the Census dataset 'Tabula Sapiens - All Cells' (483,152 as submitted, from the Tabula Sapiens paper) | `analysis/census_replication/01_explore_census.py` | `analysis/census_replication/census_datasets_full.csv` | `dataset_total_cell_count` of the row whose `dataset_title` is 'Tabula Sapiens - All Cells' |  | mapped |
| Tabula Sapiens donors | 24 | (Tabula Sapiens v1.0 paper) | n/a | n/a |  | anchor |
| Tabula Muris Senis cells | 356,213, two Census datasets (~350,000 as submitted, from the Tabula Muris Senis paper) | `analysis/census_replication/01_explore_census.py` | `analysis/census_replication/census_datasets_full.csv` | sum of `dataset_total_cell_count` over the rows 'All - A single-cell transcriptomic atlas characterizes ageing tissues in the mouse - 10x' (245,389) and 'All - A single-cell transcriptomic atlas characterizes ageing tissues in the mouse - Smart-seq2' (110,824) |  | computed |
| unique CL labels in TS | 180 | (data acquisition pipeline) | n/a | n/a |  | intermediate |
| unique CL labels in TMS | 151 | (data acquisition pipeline) | n/a | n/a |  | intermediate |
| shared CL labels | 66 | (data acquisition pipeline) | n/a | n/a |  | intermediate |
| reaching ≥200 cells | 45 | (data acquisition pipeline) | n/a | n/a |  | intermediate |
| meeting ≥500 cells | 35 | `scripts/02_qc_and_normalize.py` | `output/phase2/scaled_35types/centroids_human_35.csv` | shape[0] |  | mapped |
| 10x-only ranking ρ | 0.754 | `scripts/14_smartseq2_sensitivity.py` | `output/phase2/sensitivity/smartseq2/sensitivity_results.json` | `rigidity_comparison.spearman_rho_ranks` | `14_smartseq2_sensitivity.main` | mapped |
| progenitor full p | 0.0099 | (biological_predictors progenitor sub-analysis) | (multiple sources) | n/a |  | computed |
| progenitor 10x-only p | 0.119 | same | same | n/a |  | computed |
| mouse SS2 fraction ρ (S2 Fig panel C: SS2 fraction against the per-type Procrustes residual) | +0.042 against the residual (−0.042 as submitted, against the divergence rank, where rank 1 is the largest residual) | `scripts/14_smartseq2_sensitivity.py` | `output/phase2/sensitivity/smartseq2/protocol_breakdown.csv` joined to `rigidity_comparison.csv` on `cell_type` | Spearman(`fraction_smartseq2`, `rank`) = −0.0417, p = 0.8118, n = 35; against the residual the sign turns, +0.0417, which the revised legend prints (entry T60 of the closed inventory). Not persisted as a scalar. Do **not** read `sensitivity_results.json` `rigidity_comparison.ss2_fraction_vs_rank_change_rho` for this: that key is +0.137 (p = 0.4325), the different S2 Fig panel D statistic, SS2 fraction against absolute rank change | `14_smartseq2_sensitivity.main` | mapped |
| total 1:1 orthologs | 17,187 | (BioMart query) | `data/phase1/orthologs_human_mouse.csv` | shape[0] |  | mapped |
| operating gene space | 16,959 | `scripts/02_qc_and_normalize.py` | `output/phase2/scaled_35types/centroids_human_35.csv` | shape[1] |  | mapped |
| gene-set sensitivity range | 0.496–0.511 | `scripts/test_hvg_robustness.py` | `output/validation/hvg_robustness/hvg_robustness.json` | `hvg_results.{2000,3000,5000}.obs_null_ratio` (median denominator) |  | mapped |
| gene-set ranking ρ | ≥ 0.957 | `scripts/test_hvg_robustness.py` | `output/validation/hvg_robustness/hvg_robustness.json` | `hvg_results.{2000,3000,5000}.ranking_rho_vs_full` |  | mapped |

#### Cap, verification and negative-control parameters (Methods / S1 Text §9 / S1 Text §6)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| per-type cell cap | 2,000 | `src/cellwarp/data_loader.py` | (configured constant) | `MAX_CELLS_PER_TYPE` at `src/cellwarp/data_loader.py:65`. Note `src/cellwarp/cancer_loader.py:48` defines a same-named constant at 3,000 for the cancer loader, which is not this pipeline |  | mapped |
| min cell count per type | 516 (myeloid leukocyte mouse) | data acquisition | n/a | n/a |  | intermediate |
| scipy verification max-Δ | 7.3 × 10⁻¹¹ | `scripts/verify_procrustes_vs_scipy.py` | (verification log) | n/a |  | computed |
| within-species v2 cells (second human arm, after the 2,000-per-type cap) | 11,640 | `scripts/09_negative_control_v2.py` | `output/phase2/negative_control_v2/source_datasets.json` | Σ over the six types of min(per-type count in the **selected** source datasets, `MAX_CELLS_PER_TYPE` = 2,000): five types cap at 2,000 and macrophage is under it at 1,640. `cell_availability.json` is the candidate pool the set-cover chooses from, not the chosen datasets, and sums to 12,000 |  | mapped |
| v2 within-species obs/null | 0.607 | same | `output/phase2/negative_control_v2/negctrl_v2_results.json` | (within-species comparison) |  | mapped |
| v2 cross-species obs/null | 0.317 | same | `output/phase2/negative_control_v2/comparison_3way.csv` | row `Human vs Mouse`, `obs_to_null_ratio` (0.3165582196086514). NOT in `negctrl_v2_results.json`, which this row previously named: that file holds the within-species arm only (distance 24.0087 / null median 39.5763 = 0.607) and the string 0.317 does not occur in it. The same computation appears as `comparison_b` in `output/validation/hca_centroid_comparison/hca_centroid_comparison.json` and as the primary in `output/phase2/procrustes_results.json`, all three carrying distance 12.4273 |  | mapped |
| v2 within-species p | 0.0083, exact (6 of the 720 relabelings; 0.0088 from sampled permutations as submitted) | `analysis/redteam/revision/rv19_exact_p_six_landmarks.py` | `analysis/redteam/revision/rv19_exact_p_six_landmarks.json` | `tests.d_s4_control.exact.exact_p`; as submitted, `permutation_test.p_value` of `output/phase2/negative_control_v2/negctrl_v2_results.json` |  | validate.py (Matched-scale: human-human 6-type permutation p) |
| Sun2023 lung-restricted obs/null | 0.490 | `scripts/18_sun2023_issue092_diagnosis.py` | `output/validation/sun2023_issue092_diagnosis/issue092_diagnosis.json` | `task_3_revised_procrustes.obs_null_ratio` | `18_sun2023_issue092_diagnosis.main` | mapped |
| Sun2023 lung-restricted p | 0.0001 | same | same | `task_3_revised_procrustes.p_value` | `18_sun2023_issue092_diagnosis.main` | mapped |

#### Two-layer eigenvalue statistics (→ Results §2 / Methods)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| sorted-eigenvalue mean r | 0.953 | `scripts/layer3_permutation_test.py` | `output/layer3_permutation/layer3_permutation_results.json` | `observed_mean_r` |  | mapped |
| eigenvalue p | 0.866 | same | same | `empirical_p` |  | mapped |
| eigenvalue permutations | 10,000 | same | same | `n_permutations` |  | mapped |
| eigenval-divergence ρ | 0.395 | `scripts/t3b_ellipsoid_alignment.py` | `output/mechanistic/ellipsoid_alignment/summary_stats.json` | `35type.eigenval_vs_rigidity.rho` |  | validate.py (Ellipsoid eigenval-residual rho (35 types)) |
| eigenval-divergence p | 0.019 | same | same | `35type.eigenval_vs_rigidity.p` |  | validate.py (Ellipsoid eigenval-residual p-value (35 types)) |

#### Primary distance, LOOCV, bootstrap, cell-count (Methods)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| nearest null distance | 98.88 | `scripts/permutation_1M.py` | `analysis/permutation_1M/results_1M.json` | `null_distribution_summary.min` |  | mapped |
| observed distance | 61.15 | same | same | `observed_procrustes_distance` |  | mapped |
| replication 4× α=0.05 | 6.25 × 10⁻⁶ | (computed: 0.05⁴) | n/a | n/a |  | computed |
| best-predicted type | CD8+ T cell | `scripts/08_loocv.py` | `output/validation/v2_loocv/v2_loocv_results.json` | `best_type` |  | mapped |
| best ratio | 0.226 | same | same | `min_ratio` |  | mapped |
| hardest type | hematopoietic stem cell | same | same | `worst_type` |  | mapped |
| hardest ratio | 0.796 | same | same | `max_ratio` |  | mapped |
| bootstrap mean distance | 61.18 | `scripts/07_bootstrap.py` | `output/phase3/bootstrap/bootstrap_summary.json` | `distances.mean` |  | mapped |
| bootstrap distance std | 0.24 | same | same | `distances.std` |  | mapped |
| cell-count ρ | 0.052 | `scripts/confound_cellcount_rigidity.py` | `output/cellcount_confound/cellcount_confound_results.json` | `spearman_rho` |  | mapped |
| cell-count p | 0.768 | same | same | `spearman_p` |  | mapped |
| partial ρ | 0.061 | same | same | `partial_rho` |  | mapped |
| partial p | 0.732 | same | same | `partial_p` |  | mapped |

### Nine mechanistic null tests -- per-test table (S1 Text §8)

| Manuscript row | Test | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|---|
| Row 1 | Housekeeping ρ | 0.167 | `scripts/12_housekeeping_ratio.py` | `output/phase2/mechanistic/housekeeping/hk_ratio_results.json` | `human_correlation.spearman_rho` |  | validate.py (Housekeeping ratio vs residual Spearman rho (human)) |
| Row 2 | TF complexity ρ | −0.229 | `scripts/13_tf_complexity.py` | `output/phase2/mechanistic/tf_complexity/tf_complexity_vs_residual.csv` | aggregated |  | mapped |
| Row 3 | Niche adaptation | 0/6 sig after FDR | `scripts/12_niche_hypothesis.py` | `output/phase2/progenitor_analysis/niche_hypothesis/niche_hypothesis_results.json` | `progenitor_divergence.n_niche_sets_significant_q05` (=0) of `n_niche_sets_tested` (=6) |  | mapped |
| Row 4 | Within-type variance ρ | −0.038 | `scripts/12_variance_diagnostic.py` | `output/phase2/variance_diagnostic/diagnostic_results.json` | `spearman_rho_mean` |  | mapped |
| Row 5 | Inter-donor variance ρ | −0.127 | `scripts/16_interdonor_variance.py` | `analysis/biological_predictors/univariate_correlations.csv` | "Inter-donor variance" row |  | mapped |
| Row 6 | Expression-level all ρ < 0.21 | max abs ρ = 0.209 | `scripts/diagnostic_expression_vs_rigidity.py` | `output/phase2/diagnostics/expression_level_vs_rigidity/correlations.csv` | max(abs(rho)) |  | mapped |
| Row 7 | PPI best ρ | 0.291 | `scripts/19_ppi_centrality.py` | `output/mechanistic/ppi_centrality/ppi_centrality_results.json` | `correlation_results[*].spearman_rho` (best by abs) |  | mapped |
| Row 7 | PPI 0/27 sig after FDR | 0/27 | same | same | `n_significant_fdr / len(correlation_results)` |  | mapped |
| Row 8 | phastCons ρ | +0.058 against the Procrustes residual (−0.058 as submitted, against the rigidity score, which is minus the residual) | `scripts/t3e_step2_compute.py` | `output/validation/t3e_chromatin/t3e_step2_summary.md` | "Spearman ρ" (placental_20way primary, Option A, ±2kb); the stored value is −0.058 (`rho` of `output/validation/t3e_chromatin/spearman_primary_result.json`), the correlation with the rigidity score |  | mapped |
| Row 8 | phastCons n | 35 | same | same | "n (cell types)" |  | mapped |
| Row 9 | enhancer ρ | +0.429 against the Procrustes residual (−0.429 as submitted, against the rigidity score, which is minus the residual) | `scripts/t3e_step3b_enhancer.py` | `output/validation/t3e_enhancer/t3e_step3b_summary.md` | "Spearman ρ"; the stored value is −0.429 (`spearman_rho` of `output/validation/t3e_enhancer/spearman_primary_result.json`) |  | mapped |
| Row 9 | enhancer n | 6 | same | same | "n (cell types)" |  | mapped |
| Row 10 of the paper as submitted; the test was performed and the revised paper no longer reports it | drug target ρ | −0.176 | (output canonical) | `output/t3g/primary_correlation_results.json` | `primary_correlation.rho` |  | mapped |
| Row 10 of the paper as submitted | drug target n | 34 | (output canonical) | same | `primary_correlation.n` |  | mapped |

### Replication and macaque parameters -- Methods (macaque → S1 Text §7)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| replication permutations | 10,000 | (replication scripts) | replication JSONs | `permutation_test.n_permutations` |  | mapped |
| hepatocyte SSR macaque (full) | 47.3% | `analysis/macaque/reconstruct_macaque_pipeline.py` | `output/macaque_pipeline/m1_close_table1_summary.json` | `human_macaque_12type.hepatocyte_pct_ssr` |  | mapped |
| hepatocyte SSR HM (full) | 2.0% | same | `output/macaque_pipeline/m1_close_table1_summary.json` | `hepatocyte_rank_reversal.human_mouse_12type` (see the S1 Text §7 block above) |  | mapped |

### Mouse-lemur pipeline parameters -- Methods (result → Results §1, Fig 1D)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| lemur passing types | 15 | `analysis/mouse_lemur/01_run_pipeline.py` | `analysis/mouse_lemur/procrustes_results.json` | `n_types` |  | mapped |
| lemur cell range (cells realized per centroid, post-QC and post-cap) | 546–2,000 | same | `analysis/mouse_lemur/centroid_cell_counts.csv` | `lemur_cells` column: min 546 (mesenchymal stem cell), max 2,000, ten of fifteen types at the cap. This is not raw availability: `lemur_cell_type_counts.csv` holds raw atlas totals, against which the ≥500 inclusion gate is applied and the fifteen passing types run 802–58,814 |  | mapped |
| lemur 1:1 ortholog count | 13,796 | same | `analysis/mouse_lemur/procrustes_results.json` | `gene_space` |  | mapped |
| lemur PCA components | 16 (15 as submitted) | `analysis/redteam/revision/rv11_mouse_lemur_rebuild.py` | `analysis/redteam/revision/rv11_mouse_lemur_rebuild.json` | `corrected.pca_components`; the run as submitted is `analysis/mouse_lemur/procrustes_results.json`, written by `analysis/mouse_lemur/01_run_pipeline.py` (`pca.n_components`) |  | validate.py (Mouse-lemur: retained PCA components) |
| lemur cumulative variance | 95.8% (95.5% as submitted) | same | same | `corrected.pca_cumulative_variance` |  | mapped |
| lemur obs/null | 0.34 (stored 0.3445; 0.346 as submitted) | same | same | `corrected.obs_null_ratio` |  | validate.py (Mouse lemur: obs/null) |
| lemur permutations | 10,000 | same | same | `corrected.n_permutations` |  | mapped |
| lemur ranking ρ | 0.318 in the corrected run (p = 0.248); 0.157 (p = 0.576) in the run as submitted; the texts print neither | same | same | `corrected.ranking_vs_primary.rho`; as submitted, `vs_primary.rho` of `analysis/mouse_lemur/ranking_correlation.json` |  | mapped |

### Pan-Census replication parameters -- Methods names the 15-dataset manifest; the composition detail is S1 Text §6 (result → Results §3)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| pan-Census datasets | 15 | `analysis/census_replication/02_run_replication.py` | `data/replication/pan_census_manifest.csv` | row count |  | mapped |
| pan-Census collections | 15 | same | same CSV | `df.collection_id.nunique()` |  | mapped |
| pan-Census mouse datasets | 9 | same | same | `df.species.value_counts()` |  | mapped |
| pan-Census human datasets | 6 | same | same | `df.species.value_counts()` |  | mapped |
| pan-Census shared types | 22 | same | `analysis/census_replication/replication_results.json` | `n_cell_types` |  | mapped |
| pan-Census obs/null | 0.812 (0.811 as submitted) | `analysis/redteam/revision/rv10_pan_census_rebuild.py` | `analysis/redteam/revision/rv10_pan_census_rebuild.json` | `step3_corrected.permutation_test.obs_null_ratio`; the run as submitted is `analysis/census_replication/replication_results.json`, written by `analysis/census_replication/02_run_replication.py` (`permutation_test.obs_null_ratio`) |  | mapped |
| pan-Census p | 9.999 × 10⁻⁵ (printed as p < 10⁻⁴) | same | same | `step3_corrected.permutation_test.p_value` |  | mapped |

### Software environment and reproducibility -- Methods / S12 Table (S1 Text §14)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| Python | 3.12.12 | n/a | `.python-version`; `environment.yml` | the exact interpreter is pinned in `.python-version:1` and `environment.yml:16`. `pyproject.toml`'s `requires-python` states the accepted range, `>=3.12,<3.13`, not the version used |  | mapped |
| RANDOM_SEED | 42 | (entry-point convention) | various | per-script `RANDOM_SEED` |  | mapped |
| numpy | 2.4.3 | n/a | `pyproject.toml` | `[lock]` |  | mapped |
| scipy | 1.17.1 | n/a | same | same |  | mapped |
| pandas | 2.3.3 | n/a | same | same |  | mapped |
| scanpy | 1.12 | n/a | same | same |  | mapped |
| anndata | 0.12.10 | n/a | same | same |  | mapped |
| scikit-learn | 1.8.0 | n/a | same | same |  | mapped |
| statsmodels | 0.14.6 | n/a | same | same |  | mapped |
| cellxgene-census | 1.17.0 | n/a | same | same |  | mapped |
| samap | 1.0.14 | n/a | same | same |  | mapped |
| Census version | 2025-11-08 | (pinned) | `analysis/census_replication/02_run_replication.py` | `census_version` |  | mapped |
| Tabula Microcebus collection_id | a137437b-… | n/a | `data/replication/tabula_microcebus_metadata.csv` | `collection_id` |  | mapped |
| Tabula Microcebus dataset_id | a392ab34-… | n/a | same | `dataset_id` |  | mapped |
| Tabula Microcebus download date | 2026-04-05 | n/a | same | `download_date` |  | mapped |
| BioMart release | 115 | n/a | n/a | recorded in `DATA_SOURCES.md` ("Ortholog tables") and in the Methods, not in the CSV: `data/phase1/orthologs_human_mouse.csv` carries no release in its header |  | mapped |

### Sensitivity-analysis rows -- Layer-1 exclusion (S7 Table / S1 Text §4) and donor-split delta (S1 Text §9)


#### Layer-1 ribosomal / housekeeping exclusion (→ S7 Table / S1 Text §4)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| Layer-1 ribosomal-excluded obs/null | 0.501 | `analysis/sensitivity_analyses/layer1_exclusion.py` | `analysis/sensitivity_analyses/layer1_exclusion_results.json` | `variants.1.obs_null_ratio` |  | validate.py (Layer-1 ribosomal-excluded obs/null) |
| Layer-1 ribosomal+housekeeping obs/null | 0.479 | same | same | `variants.2.obs_null_ratio` |  | validate.py (Layer-1 ribosomal+housekeeping-excluded obs/null) |

#### Donor-split delta (→ S1 Text §9)

| Claim (excerpt) | Value | Script | Output file | Output key | Function entry-point | Status |
|---|---|---|---|---|---|---|
| Donor-split delta (cross-species − within-species), reported as the median of per-split deltas | +0.159 | (donor-split) | `analysis/donor_split/donor_split_shared_pca_results.json` | `delta.median`; the aggregate arms cross = 0.527 / within = 0.375 (`donor_split_comparison.json` `shared_pca`) are arm medians, distinct from the reported +0.159 delta; the manuscript reports neither 1.41× nor the 0.152 arm-difference |  | mapped |

---

## Notes for reviewers

- Some output files are gitignored at the directory level (e.g., `data/`,
  `output/`) but are tracked individually; see `git ls-files data/ output/`
  to enumerate the tracked set.
- This CROSSWALK is generated and maintained as a single Markdown document.
  Future updates land in this file directly.
- The deposit also includes two dataset-level manifest CSVs that travel
  with the analysis code (see README §"Deposit Artifacts"):
  `data/replication/pan_census_manifest.csv` (15 CELLxGENE Census datasets)
  and `data/replication/tabula_microcebus_metadata.csv` (Tabula Microcebus
  deposit anchors). Both are referenced from this CROSSWALK in the
  pan-Census and mouse-lemur sections respectively.
