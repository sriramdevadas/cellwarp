# Supplementary Materials Manifest

**Target journal:** PLOS ONE
**Updated:** 2026-12-14

Authoritative legends and "related to" cross-references for every supplementary
figure and table are in the Supporting Information section of the current
manuscript (`docs/submission/plosone/manuscript_combined.txt`). This file is a
directory manifest only; legends and figure references are not duplicated here,
so nothing in it re-stales when the main figures are renumbered.

## Supplementary items
- 5 supporting figures: S1-S5 Fig, deposited in `figures/submission/supplementary/`
  (`figS1`-`figS5`), each as a `.pdf` and a `.png`.
- 18 supporting tables: S1-S18 Table, one file each, all in this directory. The two
  files that were the S9 Table of the paper as submitted keep their names and are now
  S8 Table (`table_S9_genestd_standardization.csv`) and S9 Table
  (`table_S9_schemeB_CPC1_markers.csv`). S15 to S18 Table are new in the revision
  (`table_S15_ranking_agreement.csv`, `table_S16_harmonized_concordance.csv`,
  `table_S17_pan_census_datasets.csv`, `table_S18_layer2_adjustments.csv`).
  Since December 2026 each of these files, figures and tables alike, is a byte copy of
  the file that the review build writes under `docs/submission/plosone/revision/`.
  `docs/submission/plosone/promotion_map.csv` pairs them, and
  `reproduce/figure_script_map.md` names the script that builds each.
  S14 Table
  (`table_S14_layer2_dimension.csv`) is the primate Layer-2 statistic against
  retained dimension; it is built by the review copy of
  `analysis/layer2_dimension_table/build_layer2_dimension_table.py` and, like
  S13 and S15 to S18 Table, has no submission-packet materialization rule.
  S13 Table is the inventory of statistical tests and the multiple-comparison
  family (`table_S13_test_inventory.xlsx`), 219 entries in the revised paper. It moved
  here from `docs/submission/figures_for_review/`, the retired packet's output directory,
  where it had been the only item not designated by this manifest. It is built by
  `docs/submission/plosone/revision/tables/src/build_S13.py` from the closed inventory
  `analysis/redteam/revision/s13_inventory_closed_v2.csv`; the table as submitted (64 rows)
  had no from-scratch producer, and `scripts/table1_formatting.py` applied its edits in
  place. `tests/test_submission_packet_consistency.py::test_table_1_lock_md5` pins it.

## Files in `docs/supplementary_materials/`
- `table_S*.csv` and `table_S*.xlsx`: per-table data exports (CSV or XLSX per
  table); each table's legend is in the manuscript Supporting Information.
- `figure_S8_markernull.pdf` / `.png`: legacy file, not a current SI item. The PDF is
  byte-identical to the S5 Fig of the paper as submitted, under its old "S8" name; the
  deposited `figures/submission/supplementary/figS5_markernull.pdf` is now the file of
  the review build. See Legacy artifacts.
- `supplementary_legends.md`: retired stub; authoritative legends are in the manuscript.
- `MANIFEST.md`: this file.

No combined Supporting Information PDF is built or deposited; Supporting
Information travels as the separate PLOS-named items listed above, and
`scripts/assemble_supplementary_pdf.py` is retired.

## Legacy artifacts (tracked, not current SI items)
- `table_S8_marker_ortholog_retention.csv`: the table that had the number S8 until it was
  cut. The paper as submitted had no S8 Table; the S8 Table of the revised paper is another
  file, `table_S9_genestd_standardization.csv`.
- `figure_S8_markernull.pdf` / `.png`: what `analysis/sensitivity_analyses/markernull.py`, the
  producer of the paper as submitted, writes, under the old "S8" stem and in this directory.
  It was the source of the S5 Fig as submitted. Since December 2026 the deposited S5 Fig, a
  `.pdf` with a `.png` beside it, is written by the review build.

They are tracked for different reasons, and only one of them is enforced.
`table_S8_marker_ortholog_retention.csv` is pinned: it appears once in
`scripts/build_submission_packet.py` and once in
`tests/test_submission_packet_consistency.py`, which still carry the old 7-figure packet.
`figure_S8_markernull` is pinned by neither -- it occurs zero times in both files. It was
the hand-copied source of the S5 Fig as submitted, a hop that nothing enforced. Since December
2026 the deposited `figures/submission/supplementary/figS5_markernull.pdf` is a byte copy of the
file of the review build, and `tests/test_promotion_sync.py` checks it. 144,507 bytes are tracked on the pair
(24,130 PDF + 120,377 PNG). See `reproduce/figure_script_map.md` under "Known gaps" and
SCOPE.md, which both state this.
