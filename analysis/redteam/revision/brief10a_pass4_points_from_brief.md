Part 7 of the brief of the fourth pass of brief 10A (ENGINEER_BRIEF_10A_PASS4.md, written by the adviser on 2026-12-09; sha256 of the brief 35828e7387dabbc5a3d2ac1a945e86ea89cc62fdea5d4fc496d6f4dd646d90ee), lines 158 to 173, cut by a logged command (sed -n '158,173p') and not typed. Read by brief10a_pass4_to_confirm.py.

Write `analysis/redteam/revision/TO_CONFIRM_brief10a_pass4.md` in the form of the earlier ones, with the same three verdicts (holds, does not hold, cannot tell), each with the file that shows it. A point that does not hold is reported, never fixed.

1. Line 234, "The four per-donor aggregate files they read": that `analysis/conserved_contribution/block3_form_b.py` and the build of Fig 5 read the four files of cap 10000 that item 2 of `analysis/redteam/revision/DEPOSIT_LOOKUP.md` lists, and no other aggregate file.
2. S13 Table, the 18 new cells: for each of the nine rows, that the file is tracked at the tip and that the field holds the value the row prints, as Part L2 of `analysis/redteam/revision/PROMOTION_LOOKUP.md` found.
3. Caption of S5 Table: that `scripts/08_cell_type_inventory.py` and `scripts/08_scaled_procrustes.py` are tracked at the tip and implement the selection of the 35 types, as Part L3 of `analysis/redteam/revision/PROMOTION_LOOKUP.md` found.
4. S1 Text, line 140, the two added sentences: "the unadjusted count is 20" on the cells that versions B and C retain, and "4 to 7 types" for the single strongest gene, each against the result file of the adjusted versions.
5. S1 Text, line 116, and the part of the S2 Fig legend on panel E, each number against the file that holds it: 24 pairs, 22 human and 2 mouse, on 6 to 12 types; the rule of six shared types with 50 cells each; mean 0.466 and median 0.457; 17 pairs at or below the cross-species ratio, and both mouse pairs above it; 20 pairs with a stored p below 0.01; 50 halves of human cells only, drawn within type, with a median of 0.033; and that the null drawn in the panel is that of the cross-species test. The lookup found each of these; confirm them on `analysis/expanded_negative_controls/within_species_pairs.csv`, `self_comparison_results.csv`, the control script and `analysis/within_species_matched/matched_control_results.json`.
6. Values that no text prints any more. The third build printed them in the lines named, and the cut lists say that a table or a figure holds them. For each, name the file and the cell that holds it at the table's precision, or report that none does:
   - line 72 (Results 2), S at k = 5 under unscaled weighting, before and after rotation, with its null mean: 0.673, 0.496 and 0.278 (Human–Macaque); 0.646, 0.384 and 0.267 (Human–Marmoset); 0.593, 0.427 and 0.283 (Macaque–Marmoset): S14 Table;
   - line 361 (legend of S4 Table): ρ = −0.139, −0.037 and −0.042 with p = 0.621, 0.899 and 0.897: S4 Table;
   - line 373 (legend of S8 Table): 0.5222 and 1.000 of the base run: S8 Table;
   - line 379 (legend of S10 Table): 0.721, 0.807, 0.902, 0.922, 0.932, 0.963 and 0.967: S10 Table;
   - line 391 (legend of S14 Table): the largest margin, 0.427: S14 Table.
7. Any new place seen while building that reads wrong and is not in an input file. Report it; do not fix it.

The points of the earlier lists were confirmed in the earlier builds and are not confirmed again. Run `census_stale_values.csv` over the revised texts and the tables once more and give the three counts beside those of the third build (75, 1 and 14); say for each count that differs which lines account for it.
