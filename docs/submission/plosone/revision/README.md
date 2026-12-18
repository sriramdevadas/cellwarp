# The review copy of the revised paper

This folder is the review copy of the revised paper (PLOS ONE, PONE-D-26-42571): the build scripts of
the revision, under `fields/src/`, `figures/src/`, `review/src/`, `tables/src/` and `text/src/`, with their
inputs and the files that they wrote. Since the promotion of December 2026 the canonical files of the paper
are byte copies of files of this folder: `docs/submission/plosone/promote_review_copy.py` makes the copies,
`docs/submission/plosone/promotion_map.csv` pairs them, and `tests/test_promotion_sync.py` checks them. The
scripts stay here as the producers of the revised paper, and the folder is kept as the record of the review.
`SCOPE.md` names every build script with its role, and `reproduce/figure_script_map.md` maps each display
item of the paper to the script that builds it.

The reading copy under `review/`, its DOCX files and its PDF, is the copy that the author read and signed off on
13 December 2026. It is a record and is not built again. On 17 December 2026 seven lines of the three texts were
corrected through the two input files of the text build (`analysis/redteam/revision/PLAN.md`, block "Brief 11,
closing step"). The texts under `text/` and the canonical texts, which are their byte copies, hold the
corrections, and `review/line_map.csv` follows the inputs by its own script. The reading copy holds the text as
it was signed off, before the corrections.

## Build scripts that read a canonical file as the paper as submitted had it

Eight build scripts read, at its canonical path, a file that since the promotion holds the revised bytes,
where the script was written to read the file of the paper as submitted: `fields/src/build_declarations.py`
(`docs/declarations.txt`), `review/src/build_line_map.py` (the three texts under `docs/submission/plosone/`:
`manuscript_combined.txt`, `S1_Text.txt` and `S2_Text.txt`), `tables/src/build_S1.py`
(`docs/supplementary_materials/table_S1.xlsx`), `tables/src/build_S10.py`
(`docs/supplementary_materials/table_S10_markernull.csv`), `tables/src/build_S13.py`
(`docs/supplementary_materials/table_S13_test_inventory.xlsx`), `text/src/apply_main_text.py`
(`manuscript_combined.txt`, and `docs/submission/plosone/build_manuscript_docx.py`, which was then the builder
of the submitted DOCX), `text/src/apply_supporting_text.py` (`S1_Text.txt` and `S2_Text.txt`) and
`text/src/check_revised_texts.py` (the three texts). None of the eight takes an option for that file, so as
they stand they do not find the submitted file at the path that they read. Each is given the submitted file
again from the history, at commit `4b2d14b`: `git show 4b2d14b:<canonical path>` is the file as the paper as
submitted had it. For the seven files of the paper among them, that is the file whose md5
`docs/submission/plosone/promotion_record.csv` gives in its column `md5_of_the_canonical_file_before`.

`review/src/build_manuscript_docx_review.diff` records the difference between the two builders,
`docs/submission/plosone/build_manuscript_docx.py` and `review/src/build_manuscript_docx_review.py`, as it
was before the promotion; it no longer comes out of the two files, because the first of the two paths now
holds the entry point of the revised build.
