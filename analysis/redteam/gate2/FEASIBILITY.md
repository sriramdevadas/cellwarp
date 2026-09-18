# Gate 2, Step 0: feasibility

**Status.** No test (G1–G5) has run. No expression matrix has been downloaded. This file and
`PLAN.md` form the pre-registration commit, and Step 0 stops here.

`PLAN.md` is the adviser's prompt, byte-identical (sha256 `89605a9e…47cb`). Its G1–G5 are the
pre-registered tests.

**Branch.** `redteam-gate2`, cut from `redteam-gate1` at `b3f67d9`.

**Environment.** Unchanged from Gate 1: `pip freeze` equals `../gate1/env.txt` line for line. R 4.5.3
(Homebrew) was used only to read the NeMO metadata `.RDS` tables.

**pytest.** Before starting, `195 passed in 1.73s`. After, `195 passed in 1.83s`.

**Gate 1 cells, re-gated before reuse** (`prep0_regate_cells.py` → `prep0_regate_cells.json`). The
cells in `data/redteam_gate1/` were reused, not refetched. The 35 centroids recomputed from each file
match the deposited `centroids_{human,mouse}_35.csv`, against a tolerance of 1e-5:

- human (62,708 cells, 24 donors): max |Δ| = 2.384e-7;
- mouse (59,745 cells, 43 donors): max |Δ| = 2.374e-7.

Both equal the values Gate 1 recorded. The JSON also holds each file's SHA-256, so later tests can
assert they read the same bytes.

**Step 0 downloads: about 1.3 GB, all metadata.**

- About 1.18 GB was HTTP range reads of the obs group of the three CELLxGENE MTG `.h5ad` files, at
  0.42 GB a pass. There were three passes: one to read, then two to meter the first (the first
  metering hook counted nothing).
- The rest was about 0.14 GB:
  - the feasibility script's remote header reads, 20 MB a run over four runs;
  - the BioMart returns, fetched twice;
  - the NeMO metadata tables (9 MB), fetched twice;
  - small records from CELLxGENE, TimeTree, Zenodo and the Allen Brain Cell Atlas.

**Scripts.** Every number below comes from one of these; each JSON sits next to its script:

- `prep0_feasibility.py` → `prep0_feasibility.json`, for sections A, B and E;
- `prep0_orthologs.py` → `prep0_orthologs.json` and `orthologs/`, for C;
- `prep0_divergence_times.py` → `prep0_divergence_times.json` and `.csv`, for D.

No per-type divergence or ranking was computed on primate data.

## What decides whether Gate 2 can run as written

1. **HMBA is on this machine and verified.** The HMBA arms of G1, G2, G4 and G5 need no download.
2. **Two of Jorstad's five species are not on CELLxGENE.** The collection holds human, macaque and
   marmoset. Chimpanzee and gorilla exist only in the authors' NeMO release, which holds all five
   species' matrices: **7.69 GB, over the 2 GB cap.** The Jorstad arms of G1, G2 and G4 cannot run
   without approval of that download (decision 1).
3. **The Jorstad consensus level has 57 types, at the low end of the plan's ≈ 50–100, and cell and
   donor counts cut it further.**
   - Macaque and marmoset MTG have 3 donors each, and gorilla has 4. A "donor half" there is one donor
     against two.
   - 39 of the 57 types have ≥ 100 10x nuclei in every species.
   - A G4 type set that can be floored by donor halves in all five species has 18–31 types,
     depending on the cells-per-half minimum (25 at ≥ 50).
4. **G1's 20 distinct donor partitions do not exist as specified.**
   - **Jorstad human** has 5 donors with 10x data, so 10 partitions exist (2 vs 3). Of these, 8
     give all 39 types ≥ 100 nuclei per half.
   - **HMBA human** has 10 donors, so 126 partitions exist. None gives all 55 matched types
     ≥ 100 per half, and 4 of the types never reach it.
   - Dropping those 4 and SN SOX6 Dopa leaves 50 types, with 25 valid partitions.
5. **G4's time axis has four values.** TimeTree puts the 10 Jorstad pairs at 6.4 Ma (1 pair), 8.6
   (2), 28.8 (3) and 42.9 (4).
   - With those ties, a statistic with no ties of its own can reach at most Spearman ρ = 0.953.
   - The rule's 0.8 is reachable. In effect the test asks whether the statistic orders four depth
     classes.
6. **G4's human–mouse and human–mouse-lemur additions look irreconcilable.**
   - The deposited 12-type run is the human–mouse control on the macaque-matched types
     (`output/macaque_pipeline/human_mouse_12type_control.json`). The 15-type run is
     human–mouse-lemur.
   - Both hold peripheral types: immune, stromal and epithelial cells, plus hepatocyte and
     urothelial or acinar cells.
   - The MTG set is cortical neurons and glia. The only overlap is endothelial cells (`Endo_1`) and,
     loosely, macrophages (`Micro-PVM_1`, microglia together with perivascular macrophages).
   - The rule then says to omit them and say so. That is recorded here, before G4 runs, so the
     omission is not a post-hoc choice.
7. **G3's same-species half needs two arms rebuilt from downloads.**
   - Sun2023: 1.6 GB of Cell Ranger matrices, re-annotated by the repo's marker pipeline.
   - CellHint: a Census pull.
   - G3's cross-species half is local.
8. **G1 may not calibrate on the new datasets.**
   - The HMBA human–macaque obs/null deposited with the basal-ganglia record is 0.360 (55 types,
     log2 space).
   - If a dataset's human donor-half obs/null is already at that target, V4's `calibrate` returns
     s = 0 and flags the replicate. Its recovery is then the no-plant control.
   - For comparison, TS's target was 0.52 over a 0.39 donor-half floor.

## A. HMBA basal ganglia

**Repository: present.** It is at `~/cellwarp_plans/cellwarp-basal-ganglia`: a git clone at HEAD
`bf562d2`, with no remote. It is the Zenodo record 10.5281/zenodo.22073208, "CellWarp:
basal-ganglia primate replication of the two-layer decomposition", version `bf562d2`, published
2026-08-24. The record's one file, `cellwarp-basal-ganglia-bf562d2.zip`, has md5 `ab2f678d…`, the
same as the local copy in `~/cellwarp_plans/cellwarp_zenodo/`.

**Expression: local, verified.** The file is `analysis/hmba_data/aligned_log2_20250630.h5ad`. It
comes from the Allen Brain Cell Atlas: component `HMBA-10xMultiome-BG-Aligned`, release 20250630,
taxonomy `CCN20250428`.

- **Identity.** 15,810,211,358 bytes, md5 `f59d4120ddd157ba0ca002c553e28d36`: the md5 the deposit
  records.
- **Layout.**
  - 1,896,133 nuclei × 16,630 genes, stored as CSR float32 with 6.66 × 10⁹ non-zeros. There are no
    layers and no `.raw`.
  - The genes are the consortium's cross-species aligned set, keyed by NCBI Gene ID and human symbol.
- **Values.** `X` is log2(CPM + 1), with CPM taken over the 16,630 aligned genes. On 10 rows,
  Σ(2^x − 1) = 10⁶ to within 0.3.
- **Counts.** The values are not multiples of integer counts: on the same rows, (2^x − 1)/min
  deviates from an integer by up to 0.50. So raw counts are not in this file.
  - None is needed for the primary's normalization. CP10K over the analysis genes, then log1p, is
    ln(1 + (2^x − 1)/100), exact value by value.
  - If raw counts are wanted, the same release has `HMBA-10xMultiome-BG-Aligned-raw.h5ad`, 17.16 GB,
    in the public bucket `s3://allen-brain-cell-atlas`. It was not downloaded.
- **Release.** Newer releases exist: the aligned matrices at 20260331 and the metadata at 20260415.
  The manuscript used 20250630, and Gate 2 stays on it.

**Donors and consensus labels: local.**

- Every nucleus carries `obs.donor_label`.
- The deposit's `analysis/hmba_meta/cell_labels.parquet` holds the consensus labels: 1,896,133 rows,
  in the h5ad's row order, with `group` = taxonomy level 3 (61 groups). The upstream
  `cell_to_cluster_membership.csv` and taxonomy tables are local too.

| species | donors | nuclei | groups |
|---|---|---|---|
| human | 10 | 1,034,819 | 60 |
| macaque | 8: 6 *M. mulatta* + 2 *M. nemestrina* (the genus-level pool, as in the manuscript) | 548,281 | 58 |
| marmoset | 4 | 313,033 | 56 |

Matched types (≥ 100 nuclei in both species, the deposit's rule; the manuscript's 52–55):

- human–macaque: 55;
- human–marmoset: 52;
- macaque–marmoset: 52;
- shared by all three pairs: 50.

**Public sources.** The Allen Brain Cell Atlas bucket is public and needs no credentials. HMBA-BG is
not on CELLxGENE Discover, and so not in Census either: none of Discover's 391 collections is this
atlas (searched 2026-09-18). NeMO holds raw reads only, which Gate 2 does not need. **Download needed: none.**

**Composition, which bears on the floors.**

- The ABC library table gives each library's dissected region and FANS enrichment.
- Human donors sample different subsets of 17 regions, and macaque donors of 16. Marmoset carries a
  single region label.
- One human donor, H19.30.004, contributes 7,559 nuclei, all from the subthalamic nucleus.
- So HMBA donor halves differ in regional composition, as TS donor halves differed in tissue (V6).

**Donor halves on the 55 human–macaque types.** Every distinct floor(n/2) : ceil(n/2) partition was
enumerated. A type passes a partition if both halves hold at least the stated number of nuclei.

| species | partitions | types passing every partition (≥ 50 / ≥ 100 per half) | types passing some partition (≥ 50 / ≥ 100) | partitions passing all 55 |
|---|---|---|---|---|
| human | 126 | 45 / 42 | 55 / 51 | 0 |
| macaque | 35 | 50 / 41 | 54 / 51 | 0 |
| marmoset | 3 | 29 / 25 | 49 / 45 | 0 |

The deposit's own split-half check (`gate1_layer1.py`, T2) used 5/5 and 4/4 donor splits and ≥ 50
nuclei per type per half. It kept a median of 51 types.

## B. Jorstad et al. 2023 MTG

**CELLxGENE Discover.** The collection is `4dca242c-d302-4dba-a68f-4c61e7bad553`:

- title "Comparative transcriptomics reveals human-specific cortical features";
- doi 10.1126/science.ade9516;
- revised 2026-06-11, schema 7.1.0.

It holds **three datasets, not five**:

| species | dataset ID (version) | cells | donors | assays | h5ad | counts in |
|---|---|---|---|---|---|---|
| human | `2bdd3a2c-2ff4-4314-adf3-8a06b797a33a` (`224db6b4…`) | 156,285 | 7 | 10x 3′ v3, Smart-seq v4 | 3.91 GB | `raw.X` |
| rhesus macaque | `e374c7eb-d99f-4196-adb3-726eb89a37d1` (`261dd26f…`) | 89,136 | 3 | 10x 3′ v3 | 0.81 GB | `X` |
| marmoset | `b7a0cd4e-77c2-4ae6-9eb7-8945e27e93b8` (`c556b8e8…`) | 75,861 | 3 | 10x 3′ v3 | 0.49 GB | `X` |
| chimpanzee | not in the collection | | | | | |
| gorilla | not in the collection | | | | | |

**Label columns (CELLxGENE).** In all three datasets the cross-species consensus types are:

- `Subclass`, 24 levels;
- `CrossSpeciesCluster`, 57 levels.

The datasets also carry `Cluster` (species-specific: 151, 119 and 103 levels), `Neighborhood` (5)
and the standard `cell_type` (18 CL terms).

**NeMO.** The authors' publication release is at
`data.nemoarchive.org/publication_release/Great_Ape_MTG_Analysis/`. The collection and
github.com/AllenInstitute/Great_Ape_MTG both link to it; the raw reads are NeMO `dat-net1412`. The
release holds all five species as R objects:

- `<species>_mat.RDS`: the expression matrix;
- `<species>_meta.RDS`: the cell metadata;
- `orthologous_genes.RDS`: the authors' five-species symbol table.

Its label columns are `subclass` (24), `cross_species_cluster` (57) and `cluster`. For human, rhesus
and marmoset, its cell and donor counts equal CELLxGENE's. The matrices are expected to hold counts,
and an integer check would run before use.

| species | cells | donors | 10x cells (donors) | Smart-seq v4 cells | `_mat.RDS` bytes |
|---|---|---|---|---|---|
| human | 156,285 | 7 | 141,782 (5) | 14,503 | 2,644,941,171 |
| chimpanzee | 112,929 | 7 | 109,096 (7) | 3,833 | 1,444,800,580 |
| gorilla | 139,945 | 4 | 135,568 (4) | 4,377 | 1,894,359,159 |
| rhesus macaque | 89,136 | 3 | 89,136 (3) | 0 | 1,007,220,216 |
| marmoset | 75,861 | 3 | 75,861 (3) | 0 | 695,825,824 |
| all five | | | | | **7,687,146,950** |

**Mouse.** The collection has no mouse dataset, with or without the consensus labels, so Gate 2 uses
the five primates only.

**Human MTG is not one design.** Its 10x nuclei come from three sub-datasets (NeMO's `dataset`
column):

- `AIBS_L5`, a layer-5-enriched dissection: H18.30.001, H18.30.002, H200.1023;
- `AIBS_nonL5`, in 10x v3 and NextGEM chemistry: H19.30.001;
- `Sten`, from the Linnarsson lab: H18.30.002, H19.30.001, H19.30.002.

So human donor halves also split by lab, dissection and chemistry. The other four species are
single-lab 10x v3. Median UMIs per 10x nucleus: human 18,495, chimpanzee 16,869, gorilla 17,064,
rhesus 12,602, marmoset 10,032.

**Type counts.** These use 10x nuclei only. All 57 `cross_species_cluster` types occur in all five
species. The number of types with at least 50 / 100 / 250 / 500 nuclei in every species is
49 / 39 / 29 / 18.

Donor halves on the 57 types:

| species | donors | partitions | types passing every partition (≥ 50 / ≥ 100 per half) | types passing some partition (≥ 50 / ≥ 100) |
|---|---|---|---|---|
| human (10x) | 5 | 10 | 34 / 30 | 54 / 49 |
| chimpanzee | 7 | 35 | 41 / 35 | 48 / 42 |
| gorilla | 4 | 3 | 48 / 43 | 53 / 45 |
| rhesus | 3 | 3 | 40 / 33 | 46 / 40 |
| marmoset | 3 | 3 | 35 / 25 | 44 / 39 |

What that leaves for each test:

- **G1** (human; the 39 types with ≥ 100 nuclei in all five): 10 partitions. Of these, 8 pass all 39
  types at ≥ 100 per half, and 9 at ≥ 50.
- **G2** (types with ≥ 100 nuclei in both species):
  - human–rhesus 46, chimp–rhesus 42, gorilla–rhesus 47;
  - human–marmoset 47, chimp–marmoset 44, gorilla–marmoset 46;
  - rhesus–marmoset 41.
  - The three pairs sharing the rhesus arm have 42 types in common; the three sharing the marmoset
    arm have 43.
- **G4** (from the 39): types passing every partition in all five species number 18 at ≥ 100 per
  half, 25 at ≥ 50 and 31 at ≥ 25. If a type need only pass one partition per species, the counts
  are 31, 38 and 39.

**Download needed.** The five `_mat.RDS` files: 7.69 GB from NeMO, no credentials, not downloaded.
The alternative is CELLxGENE for human, macaque and marmoset (5.20 GB) plus NeMO for chimpanzee and
gorilla (3.34 GB). That totals 8.54 GB and mixes two sources.

## C. Orthologs

Produced by `prep0_orthologs.py` → `prep0_orthologs.json`, with the tables in `orthologs/`.

- **Release.** Ensembl 115, served by the archive host `sep2025.archive.ensembl.org`; the live site
  now serves 116. 115 is the release of the repo's human–mouse and human–macaque tables.
- **Accessed.** 2026-09-18.
- **Filtering.** Each table keeps `ortholog_one2one` and is de-duplicated on both species' IDs, as
  `filter_to_shared_orthologs` does.

| pair | one-to-one orthologs | of which high-confidence |
|---|---|---|
| human–chimpanzee | 21,717 | 20,520 |
| human–gorilla | 21,970 | 20,304 |
| human–macaque (*M. mulatta*) | 19,919 | 19,346 |
| human–marmoset | 18,623 | 17,589 |
| macaque–marmoset | 18,639 | 13,270 |
| human–mouse (primary) | 17,187 | 16,168 |

- **The release pin checks out.** The human–mouse table equals the repo's
  `data/phase1/orthologs_human_mouse.csv` pair for pair: 17,187 pairs, and the script asserts it.
  All of the primary's 16,959 genes fall inside it.
- **Five-primate intersection: 15,401.** That is the number of human genes with a one-to-one partner
  in all four other primates.
  - 15,308 of them also have macaque and marmoset partners that are one-to-one with each other.
  - Adding mouse leaves 13,217.
- **The gene spaces the data themselves carry:**
  - **HMBA** uses the consortium's 16,630 aligned genes. Of these, 15,343 have a human symbol in the
    Ensembl 115 human–macaque table, and 15,033 in the human–marmoset table.
  - **Jorstad (authors' table)** has 14,260 rows; 14,174 have one symbol across all five species.
    11,292 of its human symbols are in the Ensembl 115 five-primate set.
  - Which space G1–G5 use is decision 3.

## D. Divergence times

Produced by `prep0_divergence_times.py` → `prep0_divergence_times.json` and `.csv`.

- **Source.** TimeTree's pairwise API, accessed 2026-09-18.
- **Symmetry.** Each pair was queried in both orders, and the two returns were identical.
- **Values.** Each entry is TimeTree's median time in Ma. The API returned no adjusted time
  (`adjusted_age` = 0) for any pair.
- **Taxa.**
  - Gorilla is *Gorilla gorilla* (Jorstad's western gorilla).
  - Macaque is *M. mulatta*. HMBA's macaque arm also pools *M. nemestrina*, which split from
    *M. mulatta* 4.50 Ma ago (CI [3.93, 5.54]; recorded as a context pair). That split lies inside
    the macaque branch, so every HMBA pair keeps its *Macaca* node's time: 28.82 or 42.90 Ma.

|  | chimpanzee | gorilla | macaque | marmoset | mouse lemur | mouse |
|---|---|---|---|---|---|---|
| human | 6.40 | 8.60 | 28.82 | 42.90 | 73.75 | 87.20 |
| chimpanzee | | 8.60 | 28.82 | 42.90 | 73.75 | 87.20 |
| gorilla | | | 28.82 | 42.90 | 73.75 | 87.20 |
| macaque | | | | 42.90 | 73.75 | 87.20 |
| marmoset | | | | | 73.75 | 87.20 |
| mouse lemur | | | | | | 87.20 |

The pairs fall on six nodes. For each node: the time, TimeTree's CI, and the number of studies:

- 6.40 [6.0, 6.5], 95;
- 8.60 [8.25, 9.3], 70;
- 28.82 [26.8, 30.6], 83;
- 42.90 [40.0, 44.2], 68;
- 73.75 [71.4, 77.5], 50;
- 87.20 [81.34, 91.0], 75.

Consequences for G4, recorded before it runs:

- The Jorstad series of 10 pairs has four distinct times: 6.40 (1 pair), 8.60 (2), 28.82 (3) and
  42.90 (4). The largest Spearman ρ any untied statistic can reach against them is 0.953.
- The HMBA series has two: 28.82 (human–macaque) and 42.90 (human–marmoset, macaque–marmoset).

## E. Compute

**The 1d reference.** 1d took 124.4 s for 20 replicates × 5 levels × 2 plant models, on 35 types and
62,708 in-memory cells. It made 889 pipeline calls:

- 589 calibration steps;
- 200 evaluations;
- 100 unplanted obs/null.

That is 0.14 s a call, each with 1,000 permutations. V4 added the direction-change model and the
no-plant control, and took 144.7 s.

**Measured today.** On this machine (Apple M5, 10 cores, 24 GB RAM), one call is a joint PCA,
Procrustes, the permutation null, and the five alignment-free metrics:

| types | genes | PCA k | 1,000 permutations | 10,000 permutations |
|---|---|---|---|---|
| 35 (TS–TMS) | 16,959 | 33 | 0.22 s | 1.19 s |
| 39 (MTG-sized) | 16,630 | 31 | 0.21 s | 1.06 s |
| 51 (HMBA) | 16,630 | 35 | 0.29 s | 1.49 s |
| 55 (HMBA) | 16,630 | 37 | 0.32 s | 1.71 s |

**G1 on the largest dataset (HMBA human, ≈ 50 types, 1.03 M nuclei): about 10–15 minutes.**

- **Pipeline calls.** V4's structure at G1's three cell levels takes about 55–60 calls a replicate:
  - three calibrations of ~15 bisection steps each;
  - two models × three levels, plus direction change and the no-plant control;
  - three unplanted runs.

  Over 20 replicates that is about 1,180 calls.
- **Call time.** Scaling 1d's per-call cost by the measured 51/35-type ratio gives 0.19 s a call,
  about 4 minutes in total. At the measured 0.29 s it is about 6 minutes.
- **Data pass.** The human nuclei do not fit in 24 GB: they hold ~3.6 × 10⁹ non-zeros, ≈ 29 GB as
  CSR. So centroids come from one streaming pass over the h5ad, accumulating:
  - per-(donor, type) sums for the all-cells level;
  - per-(replicate, level, half, type) sums for the 100- and 250-cell subsamples.

  That takes about 1 GB of accumulators. The deposit's plain pass took 164 s; with the per-value log
  transform, allow 5–10 minutes.
- **Calibration target.** Human–macaque at 10,000 permutations: about 2 s.

**The other G1 dataset.** Jorstad human (39 types, 141,782 nuclei, held in memory) takes about 4
minutes, after a one-off RDS-to-sparse conversion in R.

**The rest of Gate 2, for planning.**

- **G2, G3's cross-species half, and G4** take minutes each. G4's floors are about 220 donor-half
  runs.
- **G5 dominates.** It has 401 subsets, each with an obs/null at 10,000 permutations plus human and
  macaque floors.
  - Floors over a fixed 20 human and 18 macaque partitions at 1,000 permutations: about 1.3 hours.
  - Floors over all 82 valid partitions at 10,000 permutations: about 12 hours.

## Other facts that bear on the plan

1. **G3's data.**
   - **Cross-species half (TS vs TMS): local.**
     - The primary TS cells carry 30 `tissue_general` levels, and the TMS cells 17.
     - 15 labels match exactly: adipose tissue, bone marrow, endocrine gland, exocrine gland, heart,
       kidney, large intestine, liver, lung, musculature, pancreas, respiratory system, skin of
       body, spleen, vasculature.
     - Bladder is labelled "bladder organ" in TS and "urinary bladder" in TMS, so an exact match
       leaves it out (decision 8).
   - **Same-species half: needs both replacement arms at cell level, with tissue labels.**
     - **CellHint** must be re-pulled from Census using the selection in
       `scripts/33_cellhint_replication.py`: 9 TS-independent tissue datasets, ≤ 5,000 cells per type
       per tissue. That script's full run peaks at 41 GiB, so the pull would be per type, as in 1d.
       Its size has not been estimated.
     - **Sun2023** must be downloaded from OMIX002605 (1.6 GB of Cell Ranger matrices) and
       re-annotated by the marker pipeline in `scripts/16_sun2023_replication.py`.
     - Each rebuilt arm would be gated against its deposited centroids before use, as in Gate 1.
2. **The TS reference profile needs no rerun.** V4's JSON keeps, for every replicate:
   - each type's planted norm ‖δ_i‖ for all three plant models;
   - every metric's per-type values.

   So TS's recovery against ‖δ_i‖, which G1 adds, can be computed from it. For direction change it is
   already stored as `recovery_vs_planted_norm`.
3. **G2's metric count.** G2 names "six alignment-free metrics plus the Procrustes residual". The
   1b/V4 module defines five alignment-free metrics: `pearson_dist`, `spearman_dist`, `euclidean`,
   `pearson_dist_genestd` and `pearson_dist_specificity`. With Procrustes these are V4's six, the six
   G1 names. They are read as those six, and no metric is added (decision 9).
4. **"Matched depth" in G2 means phylogenetic depth,** following the plan's parenthetical. Human,
   chimpanzee and gorilla are each 28.82 Ma from macaque and 42.90 Ma from marmoset. It is not read as
   sequencing depth, and nothing is downsampled.
5. **Macaque in HMBA** is the genus-level pool, as in the manuscript and the deposit. Jorstad's
   macaque is *M. mulatta* alone.

## Decisions needed before any test runs

Each decision has a proposed default. None has been applied to data. The pre-registration commit
fixes the plan text. Once the adviser answers, the chosen settings go into
`IMPLEMENTATION_NOTES.md`, before any test runs. The defaults can be approved together.

1. **Download the Jorstad matrices: 7.69 GB, from NeMO.** Proposed: yes, all five species from NeMO.
   - It is a single source, keyed by the same symbols as the authors' ortholog table.
   - For the three species CELLxGENE also holds, its cell sets equal CELLxGENE's.
   - Without it, the Jorstad arms of G1, G2 and G4 cannot run. G2's great-ape trio and G4's 10-pair
     series would have no data.
2. **Download G3's same-species arms: Sun2023 (1.6 GB) and the CellHint Census pull.** Proposed:
   yes, after the Jorstad data, with each arm gated against its deposited centroids.
3. **Gene space.**
   - **HMBA:** proposed, the consortium's 16,630 aligned genes, the space the manuscript's BG
     analysis used.
   - **Jorstad:** proposed, the Ensembl 115 five-primate set intersected with the authors' table by
     human symbol: 11,292 genes. Both sources then agree each gene is one-to-one, and one space
     serves all 10 pairs, which G4 needs.
   - **Alternatives:** the authors' table alone (14,260 genes), or per-pair Ensembl sets for G2
     (larger, but not comparable across pairs).
4. **Normalization.** Proposed: the primary's everywhere, CP10K over the analysis genes, then log1p.
   - For HMBA this is computed exactly from the log2 file, as ln(1 + (2^x − 1)/100): CP10K over the
     16,630 aligned genes.
   - For Jorstad it is computed from counts, over the chosen gene space.
   - Alternative for HMBA: keep the deposit's log2(CPM + 1).
5. **Assays.** Proposed: 10x only for Jorstad. That drops the Smart-seq v4 nuclei:
   - 14,503 human, including the two donors with Smart-seq data only;
   - 3,833 chimpanzee;
   - 4,377 gorilla.
6. **Type sets and donor halves.** Proposed: V4's minimum of 100 nuclei per type per half for G1;
   50 per half for the floors in G4 and G5, the deposit's own split-half rule; and the greedy
   drop rule in `prep0_feasibility.py`, fixed now:
   - **G1, HMBA.** 50 of the 55 human–macaque types, leaving 25 valid 5/5 partitions. The five
     dropped are AMY-SLEA-BNST D1 GABA, SN-VTR CALB1 Dopa, SN-VTR GAD2 Dopa, STR Cholinergic GABA
     and SN SOX6 Dopa. Twenty partitions are drawn from the 25 by 1d's `draw_splits` sampler.
     (At ≥ 50 per half it would be 54 types and 34 partitions.)
   - **G1, Jorstad.** The 39 types with ≥ 100 10x nuclei in all five species.
     - Only 10 human partitions exist, and 8 are valid.
     - Proposed: 20 replicates cycling the 8 valid partitions in draw order. Each replicate has its
       own plant draw and subsample order, and its partition is recorded.
     - Alternatives: 8 replicates; or all 7 human donors including Smart-seq v4, giving 35
       partitions with assay-mixed halves.
   - **G2.** Per pair, the types with ≥ 100 nuclei in both species. Concordance is computed on the
     types shared by the pairs compared. HMBA uses the deposited matched sets: 55, 52 and 52, with
     50 shared.
   - **G4.** The types that pass every donor partition of every species at ≥ 50 per half.
     - Jorstad: 25 types. The floors are then medians over human 10, chimpanzee 35, gorilla 3,
       rhesus 3 and marmoset 3 partitions.
     - HMBA: 29 of the 50 shared types. Floors are medians over human 126, macaque 35 and marmoset
       3 partitions.
     - At ≥ 100 per half the sets would be 18 and 24.
   - **G5.** A fixed HMBA human–macaque set that leaves ≥ 20 valid human and ≥ 10 valid macaque
     partitions: 52 types at ≥ 50 per half (SN-VTR CALB1 Dopa, SMC and SN-VTR GAD2 Dopa dropped).
     - That makes "all" 52, above the 45 level.
     - Every subset's floors use the same partitions: the first 20 valid human partitions in draw
       order, and the 18 valid macaque partitions.
     - At ≥ 100 per half the set would be 47 types.
7. **Permutations.** Proposed:
   - 10,000, the standard null, for every cross-species obs/null: G1's calibration targets, G3, G4's
     pairs and G5's subsets;
   - 1,000, as in 1d and V6, for G1's calibration and evaluation calls and for every donor-half floor.
8. **G3's tissues.** Proposed:
   - an exact `tissue_general` label match: 15 tissues, with bladder not merged;
   - per type, only the tissues holding cells of that type in both species, with the common target
     mixture taken over those;
   - types left with no shared tissue drop out, and n is reported.

   Alternative: merge "bladder organ" and "urinary bladder", which are UBERON parent and child.
9. **G2's metrics.** Proposed: V4's six, the five alignment-free metrics plus Procrustes.
10. **G1's no-plant null band.** Proposed: report two bands; neither enters the rule.
    - The primary band comes from the 20 no-plant replicates, which is V4's control.
    - Twenty values give only a coarse 2.5–97.5% band. So a second band comes from 1,000 fresh draws
      of m, scored against each replicate's unplanted divergences.
11. **G1's calibration fallback.** Proposed: V4's own handling. The replicate is flagged and run at
    s = 0, and no substitute target is used.
    - Alternative, if a substitute is wanted: calibrate to the dataset's own donor floor plus TS's
      floored excess, i.e. floor + 0.212 × (1 − floor).
12. **HMBA's macaque arm.** Proposed: the genus-level pool (6 *M. mulatta* + 2 *M. nemestrina*),
    as in the manuscript and the deposit.
