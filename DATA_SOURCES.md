# Large Data Sources — Not in Git
These directories are excluded from git due to size. Some are downloaded
programmatically by the scripts that use them; others must be fetched by hand
from the sources below. Inputs obtained through CZ CELLxGENE Census are not
listed here; the Census release they are pinned to is recorded in
docs/declarations.txt and in README.md.

## data/replication/sun2023/ (1.6GB)
Source: OMIX002605 (CNCB; https://ngdc.cncb.ac.cn/omix/release/OMIX002605)
GSA mirror: CRA007207
Format: .tar.gz Cell Ranger filtered matrices
Protocol: 10x Chromium 3' v3, 8 young (YC) tissues
Required path: data/replication/sun2023/<tissue>/filtered_feature_bc_matrix/
Used by: scripts/16_sun2023_replication.py

## data/replication/pansci/ (13GB)
Source: GEO GSE247719 (https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE247719)
Format: h5ad
Required path: data/replication/pansci/pansci.h5ad
Used by: scripts/pansci_replication.py

## data/mouse_lemur/

Source: Tabula Microcebus consortium (Ezran et al., 2025; Nature 644, 173-184)
DOI: 10.1038/s41586-025-09113-9
Access: CZ CELLxGENE Discover
  collection a137437b-d284-4a27-b1e9-36958a8f92c1
  dataset a392ab34-9016-4f48-b45d-5b3a9cfa39fe
Download date: 2026-04-05 (CELLxGENE Discover does not version-pin)
Assay filter: 10x 3' v2 only (95% of atlas). The filter itself is stated in the
  manuscript's Methods, under "Data and cell-type matching"; the 95% share is not a
  manuscript number and comes from analysis/mouse_lemur/feasibility_check.md. The
  tracked metadata anchor records the filter in its analysis_assay_filter column.
Required path: data/mouse_lemur/tabula_microcebus_LCA_complete.h5ad (244,081 cells; gitignored, downloaded at first run)
Tracked metadata anchor: data/replication/tabula_microcebus_metadata.csv
Cross-consistency test: tests/test_tabula_microcebus_metadata.py (8 assertions linking CSV ↔ manuscript ↔ feasibility doc)
Used by: analysis/mouse_lemur/ pipeline

## data/replication/raw_downloads/ (2.9GB)
Contents: Raw Cell Ranger outputs from replication runs
Reproducible from accession numbers above

## data/ucsc/ (12GB)
Source: UCSC Genome Browser hg38 phastCons tracks
Required files (place at data/ucsc/<filename>):
  - phastCons_placental.bw — placental-mammal 20way (PRIMARY t3e track):
    https://hgdownload.soe.ucsc.edu/goldenPath/hg38/phastCons20way/hg38.phastCons20way.bw
    (rename to phastCons_placental.bw on disk)
  - phastCons100way.bw — 100-way vertebrate (sensitivity track):
    https://hgdownload.soe.ucsc.edu/goldenPath/hg38/phastCons100way/hg38.phastCons100way.bw
Sentinel: scripts/t3e_step2_compute.py reads BASE/data/ucsc/{filename}

## data/macaque/ (13GB)
Source: Qu et al. 2022 (Macaca fascicularis), single-source: GEO GSE196792
  https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE196792
The published human-macaque comparison (S1 Text section 7; 12 cell types matched to Tabula Sapiens)
uses Qu et al. as the sole macaque source; macaque cells are processed from raw 10x UMI
counts, and cell-type assignments come from the author-provided finalcluster metadata in
Qu's Zenodo deposition (10.5281/zenodo.5881495).
Deprecated: an earlier design combined Qu et al. with the Rhesus Immune-Cell Reference
Atlas (RIRA, Macaca mulatta immune subset). That combination used asymmetric cross-atlas
preprocessing (RIRA in deposition-form SCTransform-corrected counts; Qu reprocessed from
raw counts) and was deprecated in favor of the single-source Qu design with symmetric
raw-count preprocessing; the RIRA code and intermediates remain in the repository for
provenance but are not the published result.
Required paths:
  data/macaque/qu_2022/extracted/<GSM>_<tissue>_{barcodes,features,matrix}.{tsv.gz,mtx.gz}  (published source; from the GSE196792 tar)
  data/macaque/biomart_macaque_human_orthologs.csv  (produced by scripts/fetch_macaque_orthologs.py)
  data/macaque/rira/converted/{barcodes,genes,matrix}.{tsv.gz,mtx.gz}  (deprecated combined analysis only)
  data/macaque/rira/rira_metadata.csv  (produced by analysis/macaque/extract_rira_metadata.R; deprecated combined analysis only)
Used by: analysis/macaque/reconstruct_macaque_pipeline.py (canonical loader; single-source Qu is the published path)

## Ortholog tables (BioMart-derived)

Three BioMart-derived ortholog tables underpin the cross-species analyses; all three are archived in the repository so reproduction does not depend on live BioMart queries (Ensembl BioMart returns can shift across releases).

**Human-mouse 1:1 orthologs**: `data/phase1/orthologs_human_mouse.csv`
- Source: Ensembl BioMart release 115, accessed 2026-03-12
- Query: `hsapiens_gene_ensembl` dataset, `mmusculus_homolog_*` cross-reference attributes
- Filter: `orthology_type == "ortholog_one2one"` applied at query time
- 17,187 rows (the post-1:1-filter table). This is the CSV's own row count; the current
  manuscript does not print it. CROSSWALK.md carries it as "total 1:1 orthologs"
- Downstream atlas-intersection filtering yields the 16,959-gene working space

**Human-macaque orthologs**: `data/macaque/biomart_macaque_human_orthologs.csv`
- Source: Ensembl BioMart release 115, accessed 2026-03-15
- Query: `mfascicularis_gene_ensembl` dataset, `hsapiens_homolog_*` cross-reference attributes (primary key is M. fascicularis Ensembl gene ID)
- 40,305 rows (raw BioMart return, unfiltered)
- Producer script: `scripts/fetch_macaque_orthologs.py` (reproduces the query against current BioMart; archived CSV is canonical)
- Downstream 1:1 filtering and human-name mapping by `scripts/nhp_ortholog_assessment.py` yields the 13,927-gene operating space reported in S1 Text section 7 (macaque extension)

**Human-mouse lemur 1:1 orthologs**: `analysis/mouse_lemur/biomart_mouse_lemur_human_orthologs.csv`
- Source: Ensembl BioMart, live `pybiomart` query against ensembl.org; release NOT pinned in code or commit; queried on or about commit date 2026-04-05 (Ensembl 116 was expected April 2026, so the served release - 115 or early 116 - is not determinable from records)
- Query: `hsapiens_gene_ensembl` dataset, `mmurinus_homolog_*` cross-reference attributes (primary key is human Ensembl gene ID; mouse lemur = Microcebus murinus, BioMart code `mmurinus`)
- Filter: 1:1 selection via `mmurinus_homolog_orthology_type` at query time, deduplicated by human Ensembl ID
- 16,655 rows (1:1 orthologs; cached columns: human_ensembl_id, human_gene_name, lemur_ensembl_id - schema differs from the other two tables)
- Producer script: `analysis/mouse_lemur/00_feasibility_check.py` (`check_orthologs()`, live BioMart query with CSV cache); consumed by `analysis/mouse_lemur/01_run_pipeline.py`. Archived CSV is canonical.

Of the two access dates, only the human-mouse one is printed in the paper: 2026-03-12,
in the Methods under "Data and cell-type matching". The human-macaque date, 2026-03-15,
appears in neither the manuscript nor S1 Text; it is recorded here and in the
scripts/fetch_macaque_orthologs.py docstring. The human-mouse lemur table records no
access date at all (commit-dated 2026-04-05). Re-querying BioMart at a different release may return materially different ortholog assignments; archived CSVs are the canonical source for reproduction.

## data/h3k27ac/ (601MB)
Source: H3K27ac ChIP-seq for 6 immune cell types (T3-E null #9 sensitivity test).
Human (ENCODE narrowPeak, GRCh38): downloaded programmatically by
scripts/t3e_step3b_enhancer.py via the ENCODE REST API for experiments
ENCSR835OJV (CD8+ T), ENCSR391EQV (NK), ENCSR000ASJ (Monocyte),
ENCSR000AUP (B cell), ENCSR120WKZ (CD4+ T), ENCSR267YXV (Neutrophil).
Mouse (Lara-Astiaso 2014 bigWig, mm9): downloaded programmatically from
GEO supplementary files for samples GSM1441277–GSM1441283.
Required path: data/h3k27ac/{human,mouse}/<celltype>_*.{bed.gz,bigWig}
Fetch by running scripts/t3e_step3b_enhancer.py directly. Note that
reproduce/run_all.sh gates that step on a sentinel file
(data/h3k27ac/SENTINEL_FETCHED) that no script in this repository writes, so
the step always skips under run_all.sh; running the script directly is
unaffected.

## data/annotations/ (UCSC refGene)
Source: UCSC Genome Browser refGene tables, used for transcription-start-site
coordinates in the T3-E enhancer analysis (S1 Text mechanistic null 9).
Downloaded programmatically by scripts/t3e_step3b_enhancer.py from
https://hgdownload.soe.ucsc.edu/goldenPath/{hg38,mm10}/database/refGene.txt.gz
Required path: data/annotations/{hg38,mm10}_refGene.txt.gz
Release note: that URL is a rolling UCSC path serving the current table, and
the download is not md5-verified or date-stamped, so no refGene release is
recorded. The reported statistic is re-derivable in kind but not
byte-reproducibly; a re-run may pick up newer TSS coordinates. By contrast the
phastCons download under data/ucsc/ is logged with date and verified md5 in
output/validation/t3e_chromatin/download_log.txt.

## data/string/ (STRING v12.0)
Source: STRING v12.0 human protein-protein interaction network (taxon 9606),
used for the PPI network-centrality analysis (S1 Text mechanistic null 7).
Downloaded programmatically by scripts/19_ppi_centrality.py, which skips the
download if the files are already present:
  https://stringdb-downloads.org/download/protein.links.v12.0/9606.protein.links.v12.0.txt.gz
  https://stringdb-downloads.org/download/protein.info.v12.0/9606.protein.info.v12.0.txt.gz
Required path: data/string/9606.protein.{links,info}.v12.0.txt.gz
The v12.0 release is pinned in the download URLs and in the on-disk filenames.

## data/dilirank/ (9.9GB)
Required files (place at data/dilirank/<filename>):
  - dilirank_v2.xlsx — DILIrank v2, FDA NCTR (request via
    https://www.fda.gov/science-research/liver-toxicity-knowledge-base-ltkb/dilirank-dataset)
  - lincs_l2_epsilon.gctx — LINCS L1000 Phase I Level 2 GEX, epsilon plate
  - lincs_l2_delta.gctx   — LINCS L1000 Phase I Level 2 GEX, delta plate
    Both .gctx from GEO GSE92742 (https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE92742),
    978-landmark-gene Level 2 files.
Used by: scripts/24_dilirank_analysis.py. This test is preregistered but not reported in
the paper: S1 Text section 8 states that it is catalogued in SCOPE.md rather than reported,
and SCOPE.md carries it as executed and null under its own gate.
Note: This dataset is not exercised by reproduce/run_all.sh; analysis is
optional and the pipeline skips gracefully if files are absent.

## CellMarker (retained derived subset: data/validation/cellmarker/cellmarker_human_filtered.csv)
The repository retains only a small derived subset, cellmarker_human_filtered.csv. It has five columns, as the header of the file has them: cell_type, gene_symbol, cell_category, tissue, marker_source. It is a subset of the first release of CellMarker (Zhang et al., 2019): the human entries whose marker source is experimental and which name a gene (2,218 entries). The paper names CellMarker: in Materials and methods, where the criteria are, in the data availability statement, and in S1 Text. The consumer is analysis/conserved_contribution/gate_lib.py (CELLMARKER_H).

This subset is an input to the conserved-contribution gate reported in Results section 5 (Fig 5), where it supplies the marker reference set for the enrichment test. It is additionally read by retained validation tooling for analyses the current paper does not report; SCOPE.md records that boundary.

The raw CellMarker database is not redistributed here; obtain the first release of CellMarker (http://xteam.xbio.top/CellMarker/, file Human_cell_markers.txt, downloaded 2026-03-16) and apply the same criteria to regenerate. Reference: Zhang et al., CellMarker: a manually curated resource of cell markers in human and mouse, Nucleic Acids Research, 2019.

## ChEMBL / DrugBank drug-target annotations (not retained, not reconstructible)
The test that this input served is no longer reported in the paper: the revised S1 Text has nine mechanistic nulls, and S13 Table keeps the two drug-target rows (T51, T52) as performed and not reported. The rest of this entry is history and describes the paper as submitted in August 2026. Mechanistic null 10 in S1 Text — drug-target conservation against per-type divergence, reported as an exploratory and non-significant test — used drug-target and mechanism tables derived from ChEMBL and DrugBank. Those derived tables were removed from the tree and are not redistributed, and no database release, version, accession or download date was recorded anywhere in the repository, so this input cannot be reconstructed from the deposit. The reported statistic is available as output/t3g/primary_correlation_results.json, which retains the derived counts (446 drug-target genes, 420 of them inside the 16,959-gene ortholog set); those counts are not sufficient to identify a release. Re-running the test requires a fresh derivation against a newly recorded ChEMBL and DrugBank release. Literature references: Mendez et al., ChEMBL, Nucleic Acids Research, 2019; Wishart et al., DrugBank 5.0, Nucleic Acids Research, 2018 — these are the database papers, not the releases used.

The DILI analysis under data/dilirank/ separately uses DrugBank-sourced CYP450 substrate annotations obtained from a curated Figshare dataset; that is a different input, it is recorded in the analysis output, and it is unaffected by the gap above.

## DoRothEA transcription-factor regulon (queried at run time; no local copy)
Source: DoRothEA, accessed through the OmniPath web service. scripts/13_tf_complexity.py:226 calls decoupler's accessor as dc.op.dorothea(organism="human", levels=["A","B","C"]), which issues an HTTP request to https://omnipathdb.org/interactions/ and parses the response in memory. Nothing is written to disk, so there is no required path and no archived copy travels with the deposit.

Release note: the decoupler client is pinned to v2.1.4 in environment.yml, requirements.txt and the [lock] extra of pyproject.toml (the [reproduce] extra gives a >=2.1 floor). The client pin does not pin the data: decoupler 2.1.4's accessor accepts organism, levels, dict_weights, license and verbose, and exposes no release, version or date parameter, so a re-run returns whatever OmniPath serves at that time. The call also leaves the accessor's license parameter at its default of academic, which is itself a query parameter affecting the returned set. The deposited output/phase2/mechanistic/tf_complexity/tf_complexity_results.json records the query levels (A, B, C) and the resulting counts (32,286 TF-target pairs across 429 TFs; 30,635 pairs across 419 TFs after restriction to the ortholog space); those are a fingerprint of the run, not a release identifier. Mechanistic null 2 (S1 Text) is therefore reproducible in kind but not byte-for-byte.

## Mouse Cell Atlas (MCA): expression data and cell assignments
Source: Mouse Cell Atlas (Han et al., 2018): GEO GSE108097; the cell assignments come from figshare 5435866
(MCA_CellAssignments.csv). Reconstitute by running scripts/12_t1a_mca_download.py, which downloads the
batch-removed matrix of the GEO series (GSE108097_MCA_Figure2_BatchRemoved_dge.txt.tar.gz) and joins it with the
cell assignments, under data/replication/.
Used by the T1a Mouse-Cell-Atlas feasibility check (scripts/t1a_mca_feasibility.py), which is not a manuscript
figure, and by the replication of the paper that pairs the Mouse Cell Atlas with the pooled human comparison set
(S13 Table, T24), which analysis/redteam/revision/rv9_hca_mca_rebuild.py rebuilt with that script as written.

## MSigDB gene-set catalogs (data/phase3/catalogs/*.gmt)
Source: MSigDB via the R package msigdbr 26.1.0 (MSigDB release 2026.1.Hs). The .gmt catalogs (c2_reactome, c5_gobp, hallmark) are not redistributed here; regenerate them by running phase3_extract_catalogs.R with msigdbr 26.1.0 installed, which produces deterministic output for that pinned version. The fgsea step these catalogs were written for is not implemented in this repository and no GSEA result is deposited; the figure build in reproduce/run_all.sh reads the deposited phase3 outputs and requires no .gmt.

## Macaque atlas QC tables (NHPCA; feasibility scouting; not redistributed)
During early non-human-primate feasibility scouting, sample- and cluster-level QC
summary tables from the Non-Human Primate Cell Atlas (NHPCA) - the adult Macaca
fascicularis whole-body atlas of Han et al. (2022), "Cell transcriptomic atlas of the
non-human primate Macaca fascicularis," Nature 604, 723-731
(doi:10.1038/s41586-022-04587-3) - were examined. The atlas spans ~1.14 million cells
across 45 tissues; raw data are deposited at the CNGB Nucleotide Sequence Archive under
accession CNP0001469 (portal: https://db.cngb.org/nhpca/). These supplementary QC
tables are third-party material and are not redistributed here; obtain them from that
record. They are not used by any analysis in this repository; the macaque comparison
uses single-source Qu et al. 2022 (GEO GSE196792) expression data and the BioMart
macaque-human orthologs under data/macaque/ (the RIRA combination was deprecated).

## Basal-ganglia atlas (Human and Mammalian Brain Atlas consortium; not redistributed)
Source: Primate basal ganglia (human, macaque, marmoset; Human and Mammalian Brain Atlas consortium): Allen Brain
Cell Atlas, https://brain-map.org/consortia/hmba; the log2 matrix of dataset HMBA-10xMultiome-BG-Aligned, version
20250630 (from version 20261031 the dataset is named HMBA-10xMultiome-BG-Cross-Species).
The record of what follows is analysis/redteam/revision/rv26_bg_raw_counts_check.json.
- The dataset and the version analysed: HMBA-10xMultiome-BG-Aligned, version 20250630. Its log2 file
  (15,810,211,358 bytes; md5 `f59d4120ddd157ba0ca002c553e28d36`) is the matrix analysed. It holds log2(1 + v), v being
  ln(1 + counts per million) rescaled to sum to one million in each nucleus.
- The file labelled raw in that version (17,163,888,519 bytes; md5 `ec00a93eaf5154de3a3517c074a2080d`) holds
  ln(1 + counts per million) and not counts.
- The source has listed the dataset since its file list 20261031 under the name HMBA-10xMultiome-BG-Cross-Species,
  version 20261031, whose two files have the bytes and checksums of version 20260331.
- The raw file of that version (15,393,010,459 bytes; md5 `35dbaad0d1e30b096e8f96dcd87e719c`) holds integer counts for
  the same 1,896,133 nuclei and 16,630 genes, and the counts recovered from the analysed matrix equal them in every
  one of its 6,659,444,242 stored values.
- The log2 file of the later version was not read.

## Primate cortex series (Jorstad et al., 2023; not redistributed)
Source: Primate cortex series (middle temporal gyrus; human, chimpanzee, gorilla, rhesus macaque and marmoset;
Jorstad et al., 2023): the authors' release at the Neuroscience Multi-omic Archive,
https://data.nemoarchive.org/publication_release/Great_Ape_MTG_Analysis/ (raw reads: NeMO dat-net1412). The
checksums of the files read are recorded with the code.

## Human transcription-factor census (Human TFs v1.01; not redistributed)
Source: Human TFs v1.01 (Lambert et al., 2018; http://humantfs.ccbr.utoronto.ca/download/v_1.01/, file
DatabaseExtract_v_1.01.csv). The code deposit records its checksum. It supplies the census of the comparison in
Results section 5.

## Gene-set libraries (Enrichr; the housekeeping set of MSigDB)
The niche-adaptation gene sets and their control sets were taken from two Enrichr libraries, MSigDB_Hallmark_2020
and Reactome_Pathways_2024 (https://maayanlab.cloud/Enrichr/), fetched by name with gseapy; no release date of
either library was recorded. The housekeeping gene set is HOUNKPE_HOUSEKEEPING_GENES of MSigDB (collection C2:CGP;
https://www.gsea-msigdb.org/gsea/msigdb/); it is written into the analysis code as a list of gene symbols, and no
MSigDB release was recorded.

## Single Cell Portal study SCP3480 (cell labels: analysis/redteam/gate3/r1t_scp3480_labels.csv.gz)
The file holds the labels of 163,991 retinal cells of Broad Single Cell Portal study SCP3480, "Retinal orthotypes
(BC, AC, RGC)" (Hahn et al. 2023; Tommasini et al. 2026): for each cell its class, orthotype, donor, biosample and
species. The labels were read on 2026-09-18 from the portal's public plotting endpoint, with no login and no
account (analysis/redteam/gate3/RESULTS_gate3.md, line 37; analysis/redteam/gate3/IMPLEMENTATION_NOTES.md gives the
address of the endpoint), and analysis/redteam/gate3/r1t_labels.py rebuilt the file from the saved answers. It is
the input of a test that was not run: the retina test of that gate ended "not run: no subset reaches ≥ 4 distinct
times and ≥ 20 shared types" (RESULTS_gate3.md, "Verdicts"). The paper does not use it.

## Terms of the sources

| Source | Terms as its page states them | Page |
| --- | --- | --- |
| Basal-ganglia atlas (HMBA) | CC BY-NC 4.0 | `https://alleninstitute.github.io/abc_atlas_access/descriptions/HMBA-10XMultiome-BG-Aligned.html`; `https://alleninstitute.org/terms-of-use/` |
| Primate cortex series | The archive's page of the collection lists no licence; the network's terms release data generally under CC BY 4.0 | `https://assets.nemoarchive.org/dat-d72459a`; `https://biccn.org/terms-of-use` |
| Human TFs v1.01 | No licence stated | `https://humantfs.ccbr.utoronto.ca/download.php` |
| CellMarker, first release | No licence stated for the database; its article is under CC BY-NC | `https://academic.oup.com/nar/article/47/D1/D721/5115823` |
| Single Cell Portal | Public studies are open to redistribution and reuse, for research | `https://singlecell.broadinstitute.org/single_cell/terms_of_service` |
| Ensembl | No restriction on the use of its data | `https://mart.ensembl.org/info/about/legal/disclaimer.html` |
| CZ CELLxGENE Census | CC BY 4.0 | `https://registry.opendata.aws/biohub-cellxgene-census/` |

Read on the sources' own pages on 8 December 2026. `LICENSE-DATA.md` says how material derived from them is offered here.
