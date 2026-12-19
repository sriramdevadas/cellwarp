# DEPOSIT_MANIFEST

Status: CURRENT-STATE manifest. It records what each Zenodo record holds now, and carries its earlier history in labelled sections rather than in place of it.

**There are three records. They are not at the same version, and nothing should be read as though they were.**

- **CODE is at version 4**: **10.5281/zenodo.25196279**, built from the release commit `62ce95f` (`cellwarp-code-62ce95f.zip`) and published on 2026-12-19. Superseded but permanently resolvable: v3 `10.5281/zenodo.22104908` (98e67a7, 1,097 files, 2026-08-26), v2 `10.5281/zenodo.22083132` (5e77414, 1,094 files, 2026-08-24) and v1 `10.5281/zenodo.20735612` (4fca942, 1,100 files, 2026-06-17). Every prior citation of any of them keeps working.
- **DATA is at version 3**: **10.5281/zenodo.25196340**, built from the release commit `62ce95f` (`cellwarp-data-62ce95f.zip`), which is the commit of CODE version 4, and published on 2026-12-19. Superseded but permanently resolvable: v2 `10.5281/zenodo.22083465` (5e77414, 717 files, 2026-08-24). v1 `10.5281/zenodo.20735640` remains published and remains the deposit for the earlier PLOS Computational Biology submission.
- **The basal-ganglia record is at version 2**: **10.5281/zenodo.25124411**, built from that record's own repository at its commit `30fca3c` (`cellwarp-basal-ganglia-30fca3c.zip`) and published on 2026-12-19. v1 `10.5281/zenodo.22073208` (bf562d2, 2026-08-24) remains published and holds the results on the matrix as distributed.

The three versions of December 2026 were published on 2026-12-19. The release commit, the values of the three archives and that day were entered in this file by a later commit, after publication; the copy of this file inside the archives of that release was written before publication and does not hold them.

The paper cites the CONCEPT DOIs 10.5281/zenodo.20735611 and 10.5281/zenodo.20735639 for CODE and DATA, which resolve to the newest version of each record, which is why publishing a new version of either requires no change to its text. For the basal-ganglia record it cites the DOI of version 2, 10.5281/zenodo.25124411: Zenodo shows a DOI for all versions of that record, 10.5281/zenodo.22073207, but on 14 December 2026, with one version published, DataCite did not resolve it (`analysis/redteam/revision/brief11_part0_as_found.json`); DataCite registered it on 2026-12-19, when version 2 was published. Counts below that are labelled with a version are that version's; derive any new version's counts at build time.

## Purpose

Persist the Class-O / Class-D / Class-R deposit scheme so the Zenodo upload is a checklist rather than a re-derivation. This document is the single source of truth for what goes in each Zenodo record, what is deliberately dropped, and how dropped material is regenerated. It reflects the as-built archives: the CODE record is the full tracked repository snapshot; the DATA record is the curated original-output selection; the basal-ganglia record is built from its own repository, whose `README.md` and `DEPOSIT_DATA_MANIFEST.md` are the authority for its contents and are summarised here.

Three Zenodo records: CODE at version 4, DATA at version 3, the basal-ganglia record at version 2. Published records are permanent, so each deposit is a new version of the same record rather than a fresh one; that preserves the concept DOIs the paper cites. The CODE-to-DATA and DATA-to-CODE cross-links are set with the concept DOIs; they were carried through the v3 upload and stood on the newest version of both records on 14 December 2026.

## CODE record

- DOI (cite this): **concept 10.5281/zenodo.20735611** - always resolves to the newest version.
- Current version: **v4 10.5281/zenodo.25196279** (built from the release commit named in the archive's file name, `cellwarp-code-<commit>.zip`; December 2026).
- Superseded versions: v3 10.5281/zenodo.22104908 (commit 98e67a7, published 2026-08-26), v2 10.5281/zenodo.22083132 (commit 5e77414, published 2026-08-24) and v1 10.5281/zenodo.20735612 (commit 4fca942, published 2026-06-17). All three are still live and findable; v1 carries the superseded PLOS Computational Biology paper title. Named here as history - do not quote any of them as the record's DOI.
- Upload type: Software
- License: MIT
- Upload mode: MANUAL (not a GitHub-linked release). Zenodo only auto-applies .zenodo.json on GitHub-linked releases, so .zenodo.json will NOT auto-populate this manual upload - enter the fields manually, using .zenodo.json as the reference content.
- Cross-links, as they stand on v2 and v3, read at DataCite on 14 December 2026: `References -> 10.5281/zenodo.20735639` (the DATA **concept** DOI) and `IsSupplementTo -> https://github.com/sriramdevadas/cellwarp`; neither version carries `IsIdenticalTo`. Cross-links point at concept DOIs, not version DOIs, so they keep resolving to the newest version of the other record. v4 is entered with the same two.

Contents:
- The full git-tracked repository snapshot: every tracked file at the release commit (`git ls-files`). The count is derived at build time and stands in the table of versions; it was 1,100 at v1, 1,094 at v2 and 1,097 at v3, and it is 1,742 at v4. This includes src/, scripts/, analysis/, reproduce/, docs/, tests/, output/, figures/, assets/, .github/ and tracked data/ (two of the three BioMart ortholog tables, the retained CellMarker derived subset cellmarker_human_filtered.csv, the centroid inputs, the two tables under data/ucsc/, the replication manifests and download logs), plus all root config and metadata files (CITATION.cff, .zenodo.json, DATA_SOURCES.md, LICENSE, LICENSE-DATA.md with its list of files, this manifest, etc.). The third ortholog table is analysis/mouse_lemur/biomart_mouse_lemur_human_orthologs.csv.
- Since v4 the snapshot holds analysis/redteam/: the plans, scripts and result files of the analyses added after submission, which the paper places in the code deposit (Data and code availability, last sentence), with the records of the revision. These files are in this record only; the DATA rule excludes the folder.
- The CODE record is a superset of the DATA record; the DATA record re-publishes the original outputs as a standalone CC0 dataset.
- The MIT licence of this record covers the code. LICENSE-DATA.md says how the result files computed from the basal-ganglia atlas and from the primate cortex series are offered, and which tables in the snapshot are third-party material that stays under the terms of its source.

Metadata (manual entry; reference .zenodo.json for full content):
- Creators: Sriram Devadas; ORCID 0009-0002-9180-1390; affiliation Independent Researcher, Acton, MA, USA.
- Affiliation is "Independent Researcher". This work was conducted independently, without institutional funding, resources or involvement, and that affiliation should be used in every deposit and metadata record. As published, read on 14 December 2026: the three versions of the CODE record carry no affiliation for the creator, the two versions of the DATA record carry "Independent Researcher", and version 1 of the basal-ganglia record carries "Independent Researcher, Acton, MA, USA". No published version of any of the three records carries keywords, although `.zenodo.json` lists six (`analysis/redteam/revision/brief11_part0_as_found.json`).
- Title (FINAL): "CellWarp: analysis code for the cross-species transcriptomic-geometry study"
- Description: the `description` field of `.zenodo.json`. Take the description from there and
  nothing else - in particular **do not take the title from `.zenodo.json`**, whose `title`
  field is `"CellWarp"`, the software name, not a deposit title. That is the instruction this
  line used to carry, and following it literally would title v2 `CellWarp`, with nothing in the
  repository to compare the published title against.
- Why the title changes between versions: v1 carries the superseded PLOS Computational Biology
  paper title, which appears nowhere in this repository - it was typed at the upload form. The
  FINAL title above contains no paper title at all, so it cannot go stale again if the
  manuscript title moves in review, and it reuses the phrasing already used in the DATA record's
  description below. The link to the article is a related identifier set at acceptance, when
  there is an article DOI to point at; it does not belong in the title.

## DATA record

- DOI (cite this): **concept 10.5281/zenodo.20735639** - always resolves to the newest version.
- Current version: **v3 10.5281/zenodo.25196340** (built from the release commit named in the archive's file name, `cellwarp-data-<commit>.zip`, which is the commit of CODE v4; December 2026).
- Superseded versions: v2 10.5281/zenodo.22083465 (commit 5e77414, published 2026-08-24) and v1 10.5281/zenodo.20735640 (commit 4fca942, published 2026-06-17). Both are still live and findable; v1 carries the superseded PLOS Computational Biology paper title. Named here as history - do not quote either as the record's DOI.
- Upload type: Dataset
- License: CC0 1.0 Universal (public domain dedication)
- Upload mode: MANUAL. No CC0 metadata scaffold exists in the repo, so the full metadata is captured here.
- Cross-links, as they stand on v2, read at DataCite on 14 December 2026: `References -> 10.5281/zenodo.20735611` (the CODE **concept** DOI) and `IsSupplementTo -> https://github.com/sriramdevadas/cellwarp`; it carries no `IsIdenticalTo`. Cross-links point at concept DOIs, not version DOIs, so they keep resolving to the newest version of the other record. v3 is entered with the same two.

Metadata (manual entry at upload):
- Title (FINAL): "CellWarp: original analysis outputs (Class-O)"
- Upload type: Dataset
- License: CC0 1.0 Universal
- Creators: Sriram Devadas; ORCID 0009-0002-9180-1390; affiliation Independent Researcher, Acton, MA, USA. As published on versions 1 and 2, the affiliation reads "Independent Researcher".
- Description (FINAL), to be typed as it stands here: Original analysis outputs from the CellWarp cross-species transcriptomic-geometry study. Contains computed outputs only: all tracked files under output/, all figures under figures/, and the data-type result files under analysis/ (.csv/.json/.npy/.png/.tsv/.npz). Raw third-party atlases (Class-R) and derived intermediates (Class-D centroids) are not included and are regenerable -- see the dropped-classes regeneration map in DEPOSIT_MANIFEST.md and DATA_SOURCES.md. The code that produced these outputs, plus the input reference tables, is deposited separately under DOI 10.5281/zenodo.20735611 (MIT). Since version 3 it also holds the four per-donor aggregate files that the out-of-sample check and the build of Fig 5 of the paper read; the other per-donor aggregates are written by the code in the code record. The result files of the analyses added after submission are in the code record.
- The description up to "(MIT)." is that of the published version 2, character for character; the last two sentences are new with version 3.

Contents (Class-O original analysis outputs). The rule, since version 3:

> all tracked files under output/ except the .gitkeep placeholders; all files under figures/; and the data-type result files under analysis/ (.csv, .json, .npy, .png, .tsv, .npz), except the ortholog reference table and except everything under analysis/redteam/, which holds the analyses added after submission and is in the code record

- output/ : all tracked files except the empty .gitkeep placeholders, which are dropped from the deposit (5 at v1 and at v2). Further files under output/ are gitignored scratch/large artifacts and are intentionally excluded.
- figures/ : all tracked files (main and supplementary figure PDFs and PNGs).
- analysis/ : the data-type result files (.csv/.json/.npy/.png/.tsv/.npz), EXCLUDING analysis/mouse_lemur/biomart_mouse_lemur_human_orthologs.csv (the ortholog reference table, a BioMart table that travels with the CODE record) and, since version 3, EXCLUDING everything under analysis/redteam/. analysis/ code (.py/.R/.md) is not in the DATA record. One other table from BioMart passes the data-type filter and is in the selection, as it was in v1 and v2: analysis/gene_conservation/biomart_homology.csv; LICENSE-DATA.files.csv lists the table, and Ensembl places no restriction on the use of its data.
- Since version 3 the selection holds eight files that the paper places in the outputs deposit (Data and code availability) and that were tracked in December 2026: the four result files of the conserved-contribution analyses that are run outside the reproduction script, `analysis/conserved_contribution/block1_form_a_results.json`, `block2_w3_results.json`, `block3_form_b_results.json` and `item1_retention_results.json`, and the four per-donor aggregate files of the next paragraph.
- EXCLUDED from DATA: everything under data/ (input reference tables and the 2 Class-D centroid files in data/centroids/); since version 3 everything under analysis/redteam/; the .gitkeep placeholders wherever they occur; and, under analysis/ only, the code files (.py/.R/.md) that the data-type filter of the analysis/ bullet already drops. This last exclusion is scoped to analysis/ and does NOT reach output/. An earlier version of this line claimed .md was dropped everywhere, which contradicted both the bullet above it and step 1 of the snapshot procedure, and is settled against the published v1 archive rather than by preference: cellwarp-data-4fca942.zip contains 20 output/*.md files, its output/ entry count is 491 = 496 tracked minus 5 .gitkeep, and 491 + 165 + 105 = 761, the archive's own total. 'All output/ minus the .gitkeep placeholders' is therefore the operative rule.
- Counts. As built, v1 held 761 files (output/ 491, figures/ 165, analysis/ 105), v2 held 717 (435, 162, 120) and v3 holds 729 (435, 166, 128); the table of versions has all three.

The per-donor aggregates. `analysis/conserved_contribution/donor_stability/pull_aggregate.py` writes 14 aggregate files into its own folder from CZ CELLxGENE Census release 2025-11-08: for each of the two species, human and mouse, one cell-split file, `agg_<species>_cs.npz`, and, for each of the caps 500, 2000 and 10000, the file `agg_<species>_cap<cap>.npz` with its `agg_<species>_cap<cap>_groups.csv`.
- **Deposited**, in the DATA record since version 3: the four files of cap 10000, `agg_human_cap10000.npz`, `agg_human_cap10000_groups.csv`, `agg_mouse_cap10000.npz` and `agg_mouse_cap10000_groups.csv` (54,770,068 bytes together). They are what the out-of-sample check (`analysis/conserved_contribution/block3_form_b.py`) and the build of Fig 5 read.
- **Not deposited**, and git-ignored: the other ten. They are the cell-split pair, `agg_human_cs.npz` and `agg_mouse_cs.npz`, and, for each species and each of the caps 500 and 2000, the `.npz` file and its `_groups.csv`.
- The script that writes all 14 is in the CODE record. This is what the paper means by "the other aggregates are written by the deposited code" (Data and code availability). The header of the script gives no command; the script takes no argument.

## Basal-ganglia record

The self-contained deposit of the primate replication of Fig 2. It is built from its own repository, which has no remote, and not from this one. That repository's `README.md` and `DEPOSIT_DATA_MANIFEST.md` are the authority for what the record holds; this section summarises them.

- DOI of the current version (the paper cites this): **v2 10.5281/zenodo.25124411** (commit 30fca3c of that repository, published 2026-12-19; `cellwarp-basal-ganglia-30fca3c.zip`, 104,348,656 bytes, md5 `d614123474899f53d48e1c1fe00b0fce`).
- Superseded version: v1 10.5281/zenodo.22073208 (commit bf562d2, published 2026-08-24; `cellwarp-basal-ganglia-bf562d2.zip`, 94,440,461 bytes, md5 `ab2f678defe0e5b61d086ea3e5e9083e`). Still live and findable.
- DOI for all versions: Zenodo shows 10.5281/zenodo.22073207 on the record. DataCite did not resolve it on 14 December 2026, when one version was published. It registered the DOI on 2026-12-19, when version 2 was published, and holds it as findable (read on 2026-12-19; `analysis/redteam/revision/RESULTS_brief11_close.md`, addendum "Parts 8 and 9"). The paper cites the DOI of version 2.
- Upload type: Dataset
- License: CC BY-NC 4.0 for the record as a whole, following the source atlas; the Python sources under `analysis/bg/` and `recomputation/` are additionally offered under MIT (that record's `LICENSE`).
- Title: "CellWarp: basal-ganglia primate replication of the two-layer decomposition". It carries no paper title and does not change with version 2.
- Cross-links, as they stand on v1, read at DataCite on 14 December 2026: `IsDerivedFrom -> 10.64898/2025.12.15.694496` (the preprint of the atlas), `References -> 10.5281/zenodo.20735612` (CODE v1, the version that its pin names) and `IsSupplementedBy -> https://github.com/sriramdevadas/cellwarp`. v2 is entered with the same three.

What the versions hold:
- **Version 2** holds the analysis code and the derived data it runs on: the scripts of the basal-ganglia pipeline under `analysis/bg/`; eight statistic archives (`.npz`, 107,499,504 bytes together, each listed with its bytes and md5 in `DEPOSIT_DATA_MANIFEST.md`), from which the commands of the README regenerate the twenty-six Layer-2 result files byte for byte with no download; the result files under `analysis/bg/results/`, `analysis/bg/results_mulatta/` and `analysis/results/`; the metadata tables and the label table under `analysis/hmba_meta/`; and `recomputation/`, the record of how version 2 was computed. For it the integer counts were recovered exactly from the matrix of the atlas and normalized as in the primary analysis of the paper (counts per 10,000, log1p), and the statistics and results were recomputed from them with the scripts of version 1; the few files that were not recomputed are named in that record's README under "Known limits". The revised paper reports these values.
- **Version 1** computed every statistic on the matrix as distributed, which holds log2(1 + v), and holds those results.
- The source atlas is not redistributed in either version: `aligned_log2_20250630.h5ad` of the dataset HMBA-10xMultiome-BG-Aligned, version 20250630 (15,810,211,358 bytes, md5 `f59d4120ddd157ba0ca002c553e28d36`), shared by its source under CC BY-NC 4.0. DATA_SOURCES.md has the entry.
- CellWarp is not vendored there. The record installs the method from the tag `pcompbiol-submission-2026-06`, which is commit 4fca942 and CODE v1 (10.5281/zenodo.20735612); the tag was on the remote on 14 December 2026.
- Eleven result files of version 2 are also carried in this repository as byte copies, under `docs/submission/plosone/figures/bg_results/` (see "Deposited artifacts with no producing script"). The adjusted analyses of the revision that read this atlas are in the CODE record, under `analysis/redteam/revision/`, and are offered there under CC BY-NC 4.0 (`LICENSE-DATA.md`).

## Dropped classes + regeneration map

Class-R (raw third-party) - NOT deposited:
- Gitignored .h5ad atlas files under data/ and analysis/ (including the 100G+ and 37G atlases).
- Regenerate by re-download from the source accessions below.

Class-D (derived intermediates) - NOT deposited in the DATA record:
- The 2 tracked centroid files under data/centroids/ (pansci_16type_centroids.csv, sun2023_15type_centroids.csv) ship in the CODE record only; additional centroid intermediates are gitignored.
- Five corrected centroid tables of the revision are tracked under analysis/redteam/revision/ (rv8_andrews_centroids_corrected.csv, rv9_hca_centroids_corrected.csv, rv10_pan_census_centroids_human_corrected.csv, rv10_pan_census_centroids_mouse_corrected.csv and rv11_mouse_lemur_centroids_corrected.csv; 14,524,515 bytes together). Like everything under analysis/redteam/ they ship in the CODE record only.
- The per-donor aggregates of analysis/conserved_contribution/donor_stability/ are intermediates of this class. Four of the 14 are in the DATA record since version 3 and the other ten are not deposited (see "DATA record").
- Regenerate by re-running the released pipeline against the re-downloaded raw inputs.

Removed third-party material (referenced by accession, not redistributed):
- d53 removals: ChEMBL target/mechanism tables, tms_facs metadata, raw CellMarker human/mouse tables, Mouse Cell Atlas (MCA) cell assignments, and MSigDB .gmt catalogs - removed from the tree. Where a release or accession was recorded, DATA_SOURCES.md carries it: CellMarker, MCA and MSigDB each have one. ChEMBL and DrugBank do not: DATA_SOURCES.md records that no release, version, accession or download date was captured, so that input is not reconstructible from the deposit. The test that this input served is no longer reported in the paper; S13 Table keeps its two rows (T51, T52) as performed and not reported. (The small derived subset data/validation/cellmarker/cellmarker_human_filtered.csv is retained in the CODE record; see DATA_SOURCES.md.)
- d58 removals: macaque whole-body atlas QC tables (NHPCA, Han et al. 2022, CNGB CNP0001469) - examined during NHP feasibility scouting, never used by any analysis; removed from the tree and referenced by accession in DATA_SOURCES.md. Also removed: data/phase1/orthologs_human_zebrafish.csv, an unused BioMart orphan (regenerable from Ensembl BioMart).

Per-source regeneration (accessions from DATA_SOURCES.md):
- Sun et al.:        OMIX002605 / CRA007207
- PanSci:            GSE247719
- Macaque (analysis): GSE196792 (Qu et al. 2022) plus RIRA
- Macaque (scouting QC tables, not used): CNP0001469 (NHPCA, Han et al. 2022)
- Mouse lemur:       DOI 10.1038/s41586-025-09113-9 (Tabula Microcebus)
- DILI:              GSE92742
- Mouse Cell Atlas:  GSE108097 (Han et al. 2018)
- Basal-ganglia atlas (human, macaque, marmoset): Allen Brain Cell Atlas, https://brain-map.org/consortia/hmba; the log2 matrix of dataset HMBA-10xMultiome-BG-Aligned, version 20250630
- Primate cortex series (Jorstad et al. 2023): the authors' release at the Neuroscience Multi-omic Archive, https://data.nemoarchive.org/publication_release/Great_Ape_MTG_Analysis/
- Human transcription-factor census: Human TFs v1.01 (Lambert et al. 2018), http://humantfs.ccbr.utoronto.ca/download/v_1.01/, file DatabaseExtract_v_1.01.csv
- CellMarker, first release (Zhang et al. 2019): http://xteam.xbio.top/CellMarker/, file Human_cell_markers.txt, downloaded 2026-03-16
- Enrichr gene-set libraries: MSigDB_Hallmark_2020 and Reactome_Pathways_2024 (https://maayanlab.cloud/Enrichr/), fetched by name with gseapy; no release date was recorded
- Ortholog tables: Ensembl BioMart. Human-mouse and human-macaque are pinned to release 115 (accessed 2026-03-12 / 2026-03-15; see DATA_SOURCES.md). Human-mouse lemur is a live pybiomart query (generator analysis/mouse_lemur/00_feasibility_check.py), release NOT pinned, commit-dated 2026-04-05; archived CSV is canonical (see DATA_SOURCES.md note).

## Deposited artifacts with no producing script

The paper says that a third class of intermediate files "consists of deposited artifacts with no producing script in the repository, listed in the deposit manifest" (Data and code availability). This is the list. The rule: a file of the paper (a figure, a table, or a file that one of its texts names, the column "Source file" of S13 Table and the data availability statement included) that no tracked script writes. Scripts, documents and configuration files that a text names are written by hand by their nature and are not listed. One line each: the file, and where its content comes from.

Every figure of the paper (Fig 1 to 5, S1 to S5 Fig) and every supporting table other than the two below is written by a tracked script; `reproduce/figure_script_map.md` names it, and `docs/submission/plosone/promotion_map.csv` names, for each file of the paper, the file of the review build that it is a byte copy of.

Tables of the paper:
- `docs/supplementary_materials/table_S7_layer1_housekeeping_exclusion.csv` (S7 Table). No script writes it. Its values are those of `analysis/sensitivity_analyses/layer1_exclusion_results.json`, which `analysis/sensitivity_analyses/layer1_exclusion.py` writes; the table was put together from that file by hand. The revision did not change it.
- `docs/supplementary_materials/table_S12_software_environment.csv` (S12 Table). Written by hand; its source is `requirements.txt`. The revision did not change it.

Result files that S13 Table names in its column "Source file":
- `output/cellcount_confound/cellcount_confound_results.json` (T36, T37). No tracked script writes it. `scripts/confound_cellcount_rigidity.py` computes the two correlations from `output/phase2/scaled_35types/residuals_ranked.csv` and two per-cell files that are not deposited, prints them, and writes no file.
- `output/t3g/primary_correlation_results.json` (T51, T52, both listed as performed and not reported). No tracked script writes it or the two files beside it. The drug-target tables it was computed from were removed from the tree and cannot be reconstructed (DATA_SOURCES.md, "ChEMBL / DrugBank").
- `analysis/redteam/revision/l3a_primary_cells_per_type.csv` (T61). Written by a command of revision brief 3 that is kept in `analysis/redteam/revision/COMMANDS_brief3.log` and in no script file; `analysis/redteam/revision/LOOKUPS_brief3.md` describes it.

Reference tables that the data availability statement names:
- `data/validation/cellmarker/cellmarker_human_filtered.csv`. The subset of the first release of CellMarker that the paper uses (2,218 entries). No tracked script writes it; the criteria are in Materials and methods and in DATA_SOURCES.md, and the raw database is not redistributed.
- `data/replication/pan_census_manifest.csv` (15 datasets). No script writes it. `tests/test_pan_census_manifest.py` holds it to the lists of datasets in `analysis/census_replication/02_run_replication.py`.
- `data/replication/tabula_microcebus_metadata.csv` (one row). No script writes it; `tests/test_tabula_microcebus_metadata.py` checks it against the manuscript and the feasibility document.

Results of the basal-ganglia record that this repository carries:
- The 11 files of `docs/submission/plosone/figures/bg_results/` (five `layer2_cpc1_drivers_*_W2_schemeB.csv`, five `layer2_results_*.json` and `ontology_restriction_results.json`), which the builds of Fig 2C and of S14 Table and `reproduce/validate.py` read. No script of this repository writes them. They are written by the scripts of the basal-ganglia record (10.5281/zenodo.25124411), and each is a byte copy of the file of that record's `analysis/bg/results/` or `analysis/bg/results_mulatta/` that `docs/submission/plosone/promotion_map.csv` names. They are offered under CC BY-NC 4.0 (`LICENSE-DATA.md`).
- The files that the texts name and that are in the basal-ganglia record and not in this repository (`L2_LENGTH_RESIDUALIZATION.md`, `gene_lengths.csv`, `layer2_length_regression_*.json`, `layer2_lowN_robustness.json`) are covered by that record's README, which lists under "Known limits" its own three files without a producer: `analysis/hmba_meta/cell_labels.parquet`, `analysis/bg/results/gene_lengths.csv` and `analysis/results/primary_human_macaque_ranking.csv`.

### Statements in deposited files that the tracking of December 2026 made untrue

In December 2026 the four per-donor aggregate files of cap 10000 and the four result files of the conserved-contribution analyses were tracked (see "DATA record"). The files below were written when they were not, and say so. No deposited script or result file was edited for the release, so each statement stays where it is; what holds now is given beside it.

- `analysis/conserved_contribution/block3_form_b.py`, lines 16 to 18: "NOT TRACKED: reads a capped per-donor aggregate (agg_human_cap10000.npz) that is not deposited in this repository." The four files of cap 10000 are tracked and are in the DATA record.
- `analysis/conserved_contribution/item1_retention.py`, lines 16 and 17: says of `block3_form_b_results.json` "That file is not deposited". It is tracked and is in the DATA record.
- `analysis/conserved_contribution/make_figure7.py`, lines 14 to 23 and 137 to 144: call the aggregates of cap 10000 gitignored and panel D (7D in the numbering of the script, Fig 5D of the paper) "not reproducible from tracked data alone". The four files are tracked. The two cell-split aggregates that the script also names are still ignored; the panel reads the stored level and not those two files.
- `analysis/conserved_contribution/make_table_s11.py`, lines 14 to 19, 100 to 102 and 112 to 115 (the last is the text of an error message): call the aggregates gitignored or untracked and say that a fresh clone does not carry them. A fresh clone carries the four files of cap 10000.
- `docs/submission/plosone/revision/figures/src/make_figure7.py`, lines 40 to 42 and 271: say that git ignores the aggregates and that they may be read in another clone; line 271 writes the words "git-ignored" into the note of the 100 donor-split values in the record of the figure builds. Git no longer ignores the four files, and the build reads them in this repository.
- `docs/submission/plosone/revision/figures/figure_values.json`, line 3512, and `docs/submission/plosone/revision/figures/out/check_report.json`, line 710: the note of that entry reads "git-ignored; found in the other clone (~/cellwarp), read in place". It records where the build of the review copy read the files, which are now tracked here.
- The dated records of the revision under `analysis/redteam/revision/` (results, notes, lookups, the inventories of S13 Table and the scripts that write them) state these eight files as they found them: untracked, git-ignored, not on disk, or read in another clone. Among them are `rv23_out_of_sample_selection.py`, the note of `rv22_tf_census_nulls.json` on `block2_w3_results.json`, `deposit_untracked_needed.csv`, `deposit_statements.csv` and `DEPOSIT_LOOKUP.md`. Each is a record of its date and stays as written.

## Authoritative regeneration sources

Primary (canonical): DATA_SOURCES.md (repo root).

Corroborating:
- analysis/census_replication/census_datasets_full.csv   (1,845 rows)
- data/replication/pan_census_manifest.csv               (15 rows)
- data/replication/tabula_microcebus_metadata.csv        (1 row)
- docs/submission/manuscript_combined.txt                (in the v1 CODE archive; since
  retired from the repository. Retrievable via `git show`. Its Tabula Microcebus deposit
  anchors are carried by DATA_SOURCES.md, which is the primary source above.)

## Snapshot procedure -- executed for v2, for CODE v3 and for the release of December 2026, and the template for the next one

**This procedure has been run three times.** v2 of both records was built and published on 2026-08-24 from commit 5e77414; **CODE v3 alone** was built and published on 2026-08-26 from commit `98e67a7`; CODE v4 and DATA v3 were built in December 2026 from one release commit by `scripts/build_deposit_archives.py` (see "The release of December 2026" at the end of this section). The steps below are the record of what was done, in past tense where they describe it and generic where they are the template for a next version.

### Why CODE went to v3 and DATA did not

**The records are asymmetric by measurement, not by oversight.** Between `5e77414` and `98e67a7`
exactly one file under `output/`, `figures/` or `analysis/` changed:
`analysis/biological_predictors/biological_predictors.py`, a one-line change to a `print` statement.
It is a `.py` under `analysis/`, which the DATA selection rule excludes.

Re-running that rule at both commits:

```
at 5e77414 (v2 as built)   717 files      <- reproduces the published v2 count exactly
at 98e67a7 (v3 CODE)       717 files
file-list differences        0
files whose BYTES changed    0
```

The 717 at `5e77414` is the check that makes the second row trustworthy: the rule was validated
against a published archive before being used to answer the question at the newer commit. A DATA v3
would have been byte-identical to DATA v2, so it was not cut. **A reader must not infer that the two
records move together, because from 2026-08-26 they do not.**

### What v3 changed, and why the archive looks different

CODE v3 exists because every reader-path repair between dispatches 76 and 84 landed after `5e77414`,
so the published archive told a reviewer to run a command that fails on a stock image. Fourteen files
differ from v2 and **no pipeline script is among them** except the `print` statement above; the
manuscript differs by one line, with `reproduce/MANUSCRIPT_MD5` moved to match, so Gate 4 stays
internally consistent inside the archive.

Two deliberate divergences from the v1 and v2 archives, recorded here so neither is later read as a
packaging error:

- **v3 unpacks into a single directory**, `cellwarp-code-98e67a7/`, built with
  `git archive --prefix=`. v1 and v2 carry no wrapper and scatter their contents into whatever
  directory they are opened in. Nothing keys on the layout: `reproduce/validate.py:19` and
  `scripts/build_submission_packet.py:58` both resolve from `Path(__file__).resolve().parent.parent`
  rather than from the working directory.
- **v3 is smaller than v2 while carrying three more files** -- 101,528,695 bytes against
  101,906,462. That is `-9` compression, not truncation. **The entry count is the identity check;
  the byte count is not.**

Route C -- a reviewer arriving from the concept DOI and running the gates -- was measured against the
v3 archive in a clean container before it was uploaded: 232/232, 195 passed, 30/30 pairs, 3 of 3.

As built, the versions side by side:

```
                     v1                        v2                        v3  (CODE only)                   release of December 2026
  commit             4fca942                   5e77414                   98e67a7                           62ce95f
  published          2026-06-17                2026-08-24                2026-08-26                        2026-12-19
  CODE entries       1,100 (git ls-tree -r)    1,094 (git ls-files)      1,097 (git ls-files)              1,742 (git ls-files)
  CODE version DOI   10.5281/zenodo.20735612   10.5281/zenodo.22083132   10.5281/zenodo.22104908           10.5281/zenodo.25196279
  CODE wrapper dir   none                      none                      cellwarp-code-98e67a7/            cellwarp-code-62ce95f/
  CODE zip bytes     not recorded              101,906,462               101,528,695                       188,378,470
  CODE zip md5       not recorded              2db39f94...               98efed5492ace31e776670f74f1a66bd  a09d4d4d40ba21620cee42ca07846b48
  DATA entries         761                       717                     not re-deposited                  729
    output/            491 (496 tracked - 5)     435 (440 tracked - 5)     "                               435 (440 tracked - 5)
    figures/           165                       162                       "                               166
    analysis/          105                       120                       "                               128
  DATA version DOI   10.5281/zenodo.20735640   10.5281/zenodo.22083465   stays at v2                       10.5281/zenodo.25196340
```

Every count in that table was derived at build time, not copied from this file, and each archive was named for the release commit: `cellwarp-code-5e77414.zip` (md5 `2db39f94...`, 1,094 entries), `cellwarp-data-5e77414.zip` (md5 `6a1c646b...`, 717 entries) and `cellwarp-code-98e67a7.zip` (md5 `98efed5492ace31e776670f74f1a66bd`, sha256 `d9e23f41...`, 1,097 entries). v1 and v2 carry no wrapper directory; v3 does. The three archives of the release of December 2026, each with the wrapper directory into which it unpacks: `cellwarp-code-62ce95f.zip` (`cellwarp-code-62ce95f/`, 188,378,470 bytes, md5 `a09d4d4d40ba21620cee42ca07846b48`, sha256 `88e242a7f26bd5a286945a297d42151d220e10df6ccba530dc725a267c967653`, 1,742 files), `cellwarp-data-62ce95f.zip` (`cellwarp-data-62ce95f/`, 137,806,064 bytes, md5 `8335733a59e91dfdab46089d0ff6c8b7`, sha256 `89ce29a14b42522c4cd3b44eef4e32b490be2c9855275762a52223a23c36edad`, 729 files) and, for the basal-ganglia record, `cellwarp-basal-ganglia-30fca3c.zip` (`cellwarp-basal-ganglia-30fca3c/`, 104,348,656 bytes, md5 `d614123474899f53d48e1c1fe00b0fce`, sha256 `e29a5c0ed3ee5561527e4c60497fbfb920d39a9f1420c3fe58b743c6df5e9d04`, 113 files). These are counts of files; a zip that `git archive` writes also holds one entry for each folder, so a tool that counts the entries of the zip gives 1,916, 850 and 123. **Derive any new counts the same way rather than reading any column above.**

Steps:
1. CODE archive: a zip of exactly `git ls-files` at the release commit. **v3 was built with**
   `git archive --format=zip -9 --prefix=cellwarp-code-<commit>/ -o cellwarp-code-<commit>.zip HEAD`.
   That is not an approximation of `git ls-files`: there is no `.gitattributes`, so `git archive` and
   `git ls-files` were verified to yield the same 1,097 paths with zero differences before the build,
   and the zip's path list with the prefix stripped `diff`s clean against `git ls-files`. v4 was built with the same command by `scripts/build_deposit_archives.py`, which names the release commit in the place of `HEAD`. DATA archive: the selection above - all tracked files under output/ except the .gitkeep placeholders; all files under figures/; and the data-type result files under analysis/ (.csv, .json, .npy, .png, .tsv, .npz), except the ortholog reference table and except everything under analysis/redteam/, which holds the analyses added after submission and is in the code record. Record both counts at build time; the table above is the v1 and v2 record, not a target to copy.
   - `docs/submission/plosone/coverletter.txt` stays out of the CODE archive: a cover letter is
     correspondence with the editor, not part of the public archived record. Building the archive
     from `git ls-files` drops it, and it is also ignored - `.gitignore:196` is `cover*letter*.txt`,
     which does match that filename (`git check-ignore -v` names that rule), so the file never
     appears in `git status` and a bare `git add -A` will not stage it. Do not `git add -f` it.
2. Upload each set as a NEW VERSION of its existing record, identified by its **concept** DOI (CODE 20735611, DATA 20735639) rather than by any version DOI, so the concept DOIs resolve to the new version. The basal-ganglia record had no all-versions DOI that resolved until its version 2 was published (DataCite registered 10.5281/zenodo.22073207 on 2026-12-19); its new version was made on the record of version 1, 10.5281/zenodo.22073208. Naming a version DOI here would name whichever version was current when the line was written, which is how this document previously came to point at v1.
3. Enter metadata manually (CODE: from .zenodo.json; DATA: from this manifest) and set the CODE-to-DATA / DATA-to-CODE related-identifier cross-links. **`.zenodo.json` is a partial source and following this step literally loses information twice.** Take the `description` from it and nothing else:
   - its `title` is `"CellWarp"`, the software name, not a deposit title -- the deposit title is the FINAL one recorded above;
   - it carries **only one** of the two related identifiers (`isSupplementTo` -> the GitHub URL) and **not** `references` -> `10.5281/zenodo.20735639`, so entering metadata from that file alone silently drops the CODE-to-DATA cross-link.
   At the v3 upload both survived, verified at DataCite after publication: `IsSupplementTo`, `References`, three `HasVersion` entries, no `IsIdenticalTo`, `version` `98e67a7`.
4. Publish both new versions **at submission, not at acceptance** -- decided, and done on
   2026-08-24. This reversed the earlier
   instruction, and the reason is that v1 does not describe this paper. Measured at the
   submission tree: 113 of Gate 1's 232 checks read artifacts that do not exist at 4fca942
   (15 distinct files); v1's own `reproduce/validate.py` defines 30 checks against this paper's
   232; and `docs/submission/plosone/` is 39 tracked files here and 0 at 4fca942. A reviewer
   following the concept DOI during review would land on an archive that cannot substantiate
   the submitted text. Version 1 of each record stays published and remains the deposit for the
   earlier PLOS Computational Biology submission.

### The release of December 2026: CODE v4 and DATA v3

Both archives were built from one release commit by `scripts/build_deposit_archives.py`. The script reads the committed blobs of the commit it is given and not the work tree. It writes a listing of every tracked file of that commit with its bytes, its sha256 and whether each selection takes it (`deposit_listing_<commit>.csv`); it builds the CODE archive with the command of step 1 and the DATA archive with the same command, the prefix `cellwarp-data-<commit>/` and the paths of the DATA selection; and it reads each archive back: the list of paths without the prefix is the selection, every entry has the bytes and the sha256 of its blob, and the checksums that the archive stores for its entries hold.

The rule was checked against the published versions before it was used, as it was for v3. With the option that leaves out the exclusion of `analysis/redteam/`, the script gives at `5e77414` the 717 files of DATA v2 (output/ 435, figures/ 162, analysis/ 120) and at `4fca942` the 761 files of DATA v1 (491, 165, 105). Its CODE selection is 1,094 files at `5e77414`, 1,097 at `98e67a7` and 1,100 at `4fca942`, the counts of the three published versions. Run at `98e67a7`, it builds the CODE archive of v3 again with the bytes of the published file (101,528,695 bytes, md5 `98efed5492ace31e776670f74f1a66bd`); that was with git 2.50.1, and the bytes of an archive depend on the version of git that writes it.

Both archives unpack into one folder, `cellwarp-code-<commit>/` and `cellwarp-data-<commit>/`. The DATA archives of v1 and v2 had no wrapper.

A commit cannot hold its own name, and both archives were built from one commit, `62ce95f`, which holds this file without these values. The commit, the names of the two archives, their entries, bytes and checksums, and the day of publication were therefore entered in the table of versions above by a later commit, after publication. The archive of the basal-ganglia record was built in that record's own repository, from its commit `30fca3c`.
