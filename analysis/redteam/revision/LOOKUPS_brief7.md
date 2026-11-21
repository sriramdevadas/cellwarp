# LOOKUPS_brief7.md: L5(a) to L5(f)

Lookups, not analyses. Only L5(a) has a reading rule (in `PLAN.md`, the block "Brief 7", committed as `06585c4`
before any script here existed). Every figure comes from a command in `COMMANDS_brief7.log` or from a file named
beside it. Nothing here is manuscript text.

Network use: Census 2025-11-08 `datasets` and obs tables (L5(a), L5(b)), and 17 CELLxGENE Discover collection
records (L5(a), L5(e)). No expression value was downloaded or read for any lookup.

## What is flagged

1. **L5(a): the pooled set is restricted to normal tissue and shares no collection and no donor with the primary
   atlases, but it is not restricted to adult tissue.** By the stage label, 27.5% of the human and 19.6% of the
   mouse cells used are prenatal. No rule reads this.
2. **L5(b): the two pooled human sets overlap.** All three datasets of the `scripts/09` set are among the 203
   datasets of the `scripts/13` set, and every hepatocyte of the `scripts/09` set is also in the `scripts/13` set.
   Both draw hepatocytes from the Andrews collection.
3. **L5(c): the tabulated loading-length value is not the quantity the projection sets to zero.** On the deposit's
   matrix the loadings had a signed component along the length direction and the value fell when it was removed;
   on the recovered counts they have none, and it does not fall.
4. **L5(e): "four" in the Methods does not match the record.** Of the six resources that sentence names, the
   repository records no release for three (DoRothEA, ChEMBL, DrugBank); the fourth resource without a recorded
   release, the UCSC refGene tables, is not among the six. With the ChEMBL and DrugBank test set aside the count
   is two by the repository's own statements, or three if MSigDB is counted.

## L5(a): do the fifteen pan-Census datasets share anything with the two primary atlases?

Script `l5a_pan_census_datasets.py`; outputs `l5a_pan_census_datasets.csv` (the table; one row per dataset, 30
columns), `l5a_pan_census_donors.csv` (one row per dataset, donor and disease value: 334 rows) and
`l5a_pan_census_datasets.json` (the checks).

### Rule (quoted from PLAN.md)

> For each of the fifteen files of data/replication/pan_census_manifest.csv: dataset title and id;
> collection name, id and DOI; species; cells in the file; cells used in the corrected RV10 run;
> the donor identifiers and the disease values of the used cells; and the filters the deposited
> script applies when it chooses cells.
> Reading rule (fixed). "Share neither original atlas" stays if none of the fifteen datasets
> belongs to the Tabula Sapiens or Tabula Muris Senis collection and no donor identifier of the
> used cells occurs among the donors of the primary cells. Otherwise the text names the overlap.
> If the used cells include a disease value other than normal, the text says that the pooled set
> is not restricted to normal tissue and gives the share of such cells per species.

### How it was done

- **The used cells** are the rows RV10 selected with the deposited selection (its mirror of
  `02_run_replication.py` lines 72 to 156), less the 2,071 cells of pancreatic acinar cell, the type the script
  drops. Their obs rows were read from the 15 files on disk. The counts equal RV10's file by file and in total:
  41,857 human and 41,226 mouse cells, 22 types.
- **Collections.** The Census `datasets` table at 2025-11-08 and the Discover collection records of today for the
  15 collections of the manifest and for the two Tabula collections.
- **Donors of the primary cells:** the 24 Tabula Sapiens and 43 Tabula Muris Senis donor identifiers of the
  62,708 and 59,745 primary cells (`l3a_primary_cells_by_type_donor.csv`, brief 3; the same sets as the obs tables
  of the Gate 1 rebuild). As a wider check, every donor identifier of every cell of the two Tabula collections in
  the Census (35 datasets, 3,408,625 obs rows, 24 identifiers; 42 datasets, 1,068,639 rows, 44 identifiers).
- **The filters the deposited script applies** (`02_run_replication.py` lines 88 to 92, 126 to 145, 271 to 275):
  the cell type is one of its 23 target types; `is_primary_data` is true; `disease` is "normal"; then at most
  2,000 cells per type and species, taken file by file in the script's order (a random draw, seed 42, when a file
  offers more than is still needed); a type with fewer than 200 cells in either species is dropped. It has no
  filter on development stage, tissue, tissue type, assay or sex.

### The table (shortened; the CSV has every column)

| Read order | Dataset title (id) | Collection (DOI) | Cells in the file | Pass the script's filters | Used in the corrected run | Types used | Donor ids among the used cells | Disease values of the used cells | Disease values in the whole file |
|---|---|---|---:|---:|---:|---:|---:|---|---|
| mouse 1 | Mouse -- all cells (`7b6bab5a`) | Single cell transcriptomic analyses of the dynamic local a… (10.1038/s42003-024-07315-x) | 194,315 | 72,000 | 17,297 | 11 | 11 | normal (17,297) | myocardial infarction (98,446); normal (95,869) |
| mouse 2 | A scRNA-seq atlas of immune cells at the CNS borders (`58b01044`) | Humoral immunity at the brain borders in homeostasis (10.1016/j.coi.2022.102188) | 130,908 | 122,618 | 9,500 | 6 | 47 | normal (9,500) | normal (130,908) |
| mouse 3 | mouse_limb_scRNAseq (`4c4cfb38`) | A human embryonic limb cell atlas resolved in space and time (10.1038/s41586-023-06806-x) | 215,067 | 22,744 | 4,360 | 3 | 31 | normal (4,360) | normal (215,067) |
| mouse 4 | A Single-Cell Atlas of Mouse White Adipose Tissue (`a2da8d7b`) | A single-cell atlas of human and mouse white adipose tissue (10.1038/s41586-022-04518-2) | 197,721 | 78,370 | 1,546 | 3 | 14 | normal (1,546) | normal (197,721) |
| mouse 5 | Mouse perinatal heart maturation scRNA-seq (`731e0ae7`) | Mouse perinatal heart maturation scRNA-seq (10.1101/2024.03.05.583423; today 10.1242/bio.062493) | 49,769 | 16,463 | 2,000 | 1 | 36 | normal (2,000) | normal (49,769) |
| mouse 6 | Developmental single-cell atlas of the murine lung (`047d57f2`) | LungMAP — The genomic, epigenomic and biophysical cues con… (10.1126/science.abc3172) | 67,794 | 16,928 | 2,000 | 1 | 1 | normal (2,000) | normal (67,794) |
| mouse 7 | Time-resolved single-cell analysis of Brca1 associated mam… (`6c6b4c47`) | Time-resolved single-cell analysis of Brca1 associated mam… (10.1038/s41467-021-21783-3) | 197,896 | 26,880 | 1,711 | 2 | 27 | normal (1,711) | normal (191,157); neoplasm (6,739) |
| mouse 8 | Mouse pancreatic islet scRNA-seq atlas across sexes, ages,… (`49e4ffcc`) | Mouse pancreatic islet scRNA-seq atlas across sexes, ages,… (10.1038/s42255-023-00876-x) | 301,796 | 6,471 | 2,000 | 1 | 23 | normal (2,000) | normal (134,590); type 2 diabetes mellitus (99,747); type 1 diabetes mellitus (39,932); endocrine pancreas disorder (27,527) |
| mouse 9 | Multi-omic and spatial analysis of mouse kidneys highlight… (`25818bf7`) | Multi-omic and spatial analysis of mouse kidneys highlight… (10.1038/s41588-025-02161-x) | 203,139 | 61,028 | 812 | 1 | 29 | normal (812) | normal (203,139) |
| human 1 | Construction of a human cell landscape at single-cell level (`2adb1f8a`) | Construction of a human cell landscape at single-cell level (10.1038/s41586-020-2157-4) | 599,926 | 392,786 | 26,000 | 13 | 57 | normal (26,000) | normal (599,926) |
| human 2 | A Unique Cellular Organization of Human Distal Airways and… (`b61a921b`) | A Unique Cellular Organization of Human Distal Airways and… (10.1164/rccm.202207-1384OC) | 115,788 | 38,060 | 8,000 | 4 | 12 | normal (8,000) | normal (96,743); chronic obstructive pulmonary disease (19,045) |
| human 3 | Full dataset of single-cell RNA-seq profiles from 9 develo… (`fd072bc3`) | Mapping the developing human immune system across organs (10.1126/science.abo0510) | 908,046 | 346,732 | 3,635 | 2 | 19 | normal (3,635) | normal (908,046) |
| human 4 | Multiomics single-cell analysis of human pancreatic islets… (`37b21763`) | Multiomics single-cell analysis of human pancreatic islets… (10.1038/s42255-022-00531-x) | 69,645 | 21,073 | 2,000 | 1 | 19 | normal (2,000) | normal (47,245); type 1 diabetes mellitus (22,400) |
| human 5 | Adult duodenum (`ee195b7d`) | Charting human development using a multi-endodermal organ … (10.1016/j.cell.2021.04.028) | 5,200 | 1,595 | 222 | 1 | 2 | normal (222) | normal (5,200) |
| human 6 | DCM/ACM heart cell atlas: All cells (`65badd7a`) | Pathogenic variants damage cell composition and single cel… (10.1126/science.abo1984) | 881,081 | 18,929 | 2,000 | 1 | 6 | normal (2,000) | dilated cardiomyopathy (482,581); normal (282,372); arrhythmogenic right ventricular cardiomyopathy (104,496); non-compaction cardiomyopathy (11,632) |
| **mouse, 9 files** | | | 1,558,405 | 423,502 | **41,226** | | 219 | normal (41,226) | |
| **human, 6 files** | | | 2,579,686 | 819,175 | **41,857** | | 115 | normal (41,857) | |

The CSV also lists, per dataset, the donor identifiers themselves, the types with their cell counts, and the
development stage, tissue, tissue type, assay and sex of the used cells.

### The rule's two conditions, and the disease clause

- **No dataset belongs to either Tabula collection.** In the Census `datasets` table every one of the 15 dataset
  ids carries the collection id, name and DOI the manifest gives; none of the 15 collection ids is the Tabula
  Sapiens or the Tabula Muris Senis collection, and none of the 15 dataset ids is among the 35 and 42 datasets of
  those collections. The Discover records of today say the same: each of the 15 datasets is listed in its own
  collection and none in a Tabula collection. No other collection in the table has "Tabula" in its name.
- **No donor identifier of the used cells occurs among the donors of the primary cells.** The used cells carry 115
  donor identifiers in human and 219 in mouse. None equals any of the 24 and 43 identifiers of the primary cells,
  in the same species or across species, and none equals any identifier of any cell of the two Tabula collections.
  The primary identifiers have the forms TSP1 to TSP30 and, for mouse, forms such as 18-F-50 and 3_10_M; the
  pan-Census identifiers are of other forms (Donor1, HPAP019, F19; HeartMat_E14.5_r1, dura_old_1, and so on).
- **Disease.** All 41,857 human and all 41,226 mouse used cells have `disease` = normal: the share of other values
  is 0 in both species. Six of the 15 files also hold cells with a disease label (myocardial infarction, neoplasm,
  diabetes, chronic obstructive pulmonary disease, cardiomyopathies); the script's filter leaves them out.

### Facts for the adviser (no rule reads them)

1. **Development stage.** The script does not filter on it. By the stage label, 11,493 of the 41,857 human used
   cells (27.5%) are prenatal (Carnegie stages, weeks 9 to 26 post-fertilization, "embryonic stage") and 8,091 of
   the 41,226 mouse used cells (19.6%) are embryonic (Theiler stages 16 to 27). Among the rest, human cells run
   from newborn to 83 years and mouse cells from 4 days to 21 months. The JSON lists every label on each side.
2. **Donor identifiers are labels chosen by each dataset,** not individuals checked against each other. Several are
   pools or samples: "pooled" (all 2,000 cells of the murine lung atlas), "mm_donors_A.B" and ten like it (the
   cardiac injury atlas), sample names such as "Meninges, old, CD13+". The count of identifiers is therefore not a
   count of animals.
3. **One human used cell is labelled "primary cell culture"** by its tissue type (donor "HESC_1", human cell
   landscape); the other 83,082 used cells are labelled "tissue".
4. **Assays.** Human: microwell-seq 26,000 (all from the human cell landscape), 10x 3' v3 10,998, 10x 3' v2 2,679,
   10x 5' v1 2,180. Mouse: 10x 3' v3 22,963, 10x 3' v2 10,995, 10x 5' v1 4,456, Drop-seq 2,000, 10x multiome 812.
5. **One DOI has changed since the manifest.** "Mouse perinatal heart maturation scRNA-seq" carried the preprint
   DOI 10.1101/2024.03.05.583423 in the manifest and in the Census table; its Discover record now gives
   10.1242/bio.062493. The other 14 DOIs are unchanged. The human cell landscape file holds 599,926 cells against
   598,266 in the manifest (RV10 noted it).
6. **Not primary data.** 297,654 cells of the developing immune system file and 215,126 of the heart atlas file
   are not primary data; the filter leaves them out.

### Verdict

**L5(a): none of the fifteen datasets belongs to the Tabula Sapiens or the Tabula Muris Senis collection, and no donor identifier of the used cells occurs among the donors of the primary cells (nor among any donor of either Tabula collection). Branch: "Share neither original atlas" stays. The used cells include no disease value other than normal (share 0 in human and in mouse), so the clause on tissue that is not normal does not apply.**

## L5(b): the two pooled human sets

Script `l5b_pooled_human_sets.py`; outputs `l5b_pooled_human_sets.json` and `l5b_pooled_human_sets.csv`. Census
2025-11-08, obs queries only.

**Selection rules, one sentence each.**

- **`scripts/09` (the second human arm of the S4 Fig control, 11,640 cells):** non-Tabula-Sapiens Census cells
  that are primary data, of disease "normal" and whose development-stage label contains "adult"; a greedy set cover
  picks the fewest datasets that give each of the six types at least 50 such cells, and from those datasets at
  most 2,000 cells per type are drawn at random (seed 42).
- **`scripts/13` (the pooled human arm, as RV9 rebuilt it; 114,260 cells in 23 types):** for each type,
  non-Tabula-Sapiens Census cells that are primary data, of disease "normal" and adult (an age of 18 years or
  more, or a label containing "adult", and no fetal, embryonic, newborn, infant, neonatal, child or Carnegie
  label); 5,000 are drawn at random per type (seed 42), and every hepatocyte is kept.

**How each set was obtained.** The `scripts/13` set is on disk (the obs table of RV9's rebuilt arm). The
`scripts/09` set is not on this machine, so its selection was replayed: the deposited set-cover function was
called unchanged and returns the three datasets, type coverage and cell counts of the deposited
`source_datasets.json`, and the cell availability of `cell_availability.json`, exactly; the draw was then mirrored
on the obs table and gives 11,640 cells (2,000 per type; 1,640 macrophages, all there are). The replay of the
random draw assumes the cells came back in the order the obs query returns them (ascending `soma_joinid`). The
last column of the table does not depend on that: it counts against every cell that was eligible for the draw.

| Type | `scripts/09` set: cells | datasets | donors | `scripts/13` set: cells | datasets | donors | Datasets in both | Cells in both (`soma_joinid`) | `scripts/13` cells among all cells eligible for the `scripts/09` draw |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B cell | 2,000 | 1 | 11 | 5,000 | 81 | 635 | 1 | 34 | 154 |
| CD4-positive, alpha-beta T cell | 2,000 | 1 | 11 | 5,000 | 36 | 611 | 1 | 26 | 267 |
| CD8-positive, alpha-beta T cell | 2,000 | 1 | 11 | 5,000 | 16 | 677 | 1 | 36 | 423 |
| endothelial cell | 2,000 | 1 | 16 | 5,000 | 124 | 684 | 1 | 47 | 120 |
| hepatocyte | 2,000 | 1 | 23 | 15,358 | 5 | 61 | 1 | 2,000 | 2,220 |
| macrophage | 1,640 | 1 | 16 | 5,000 | 57 | 565 | 1 | 19 | 19 |
| **All six types** | **11,640** | 3 | 50 | **40,358** | 203 | 2,186 | 3 | **2,162** | 3,203 |

"Donors" counts dataset-donor pairs. Distinct identifier values in the `scripts/13` set are 593, 592, 677, 598,
39 and 477 for the six types, the counts RV9 recorded.

**Overlap in datasets: complete on one side.** The `scripts/09` set has three datasets, and all three are among
the 203 datasets of the `scripts/13` set:

| Dataset of the `scripts/09` set (id) | Collection | Types it supplies | `scripts/09` cells | `scripts/13` cells from it |
|---|---|---|---:|---:|
| Type I interferon autoantibodies are associated with systemic immune alterations in patients with COVID-19 (`01ad3cd7`) | Type I interferon autoantibodies are associated with systemic immune alterations in patients with COVID-19 | B cell, CD4-positive, alpha-beta T cell, CD8-positive, alpha-beta T cell | 6,000 | 844 |
| snRNA-seq analyses of breast tissues of healthy women of diverse genetic ancestry (`61af564d`) | Single-nucleus chromatin accessibility and transcriptomic map of breast tissues of women of diverse genetic ancestry | endothelial cell, macrophage | 3,640 | 139 |
| Hepatocyte-2 cells from human healthy donor liver samples (`76af615b`) | Single-cell and spatial transcriptomics characterisation of the immunological landscape in the healthy and PSC human liver | hepatocyte | 2,000 | 2,220 |

**Overlap in cells.** 2,162 of the 11,640 cells of the `scripts/09` set are also in the `scripts/13` set (18.6%;
5.4% of the 40,358). Hepatocyte accounts for 2,000 of them: `scripts/13` keeps every eligible hepatocyte, so all
2,220 hepatocytes from which `scripts/09` drew its 2,000 are in the `scripts/13` set, whichever 2,000 were drawn.
For the other five types the two random draws share 19 to 47 cells per type.

**Facts for the adviser (no rule reads them).**

1. **Each type of the `scripts/09` set comes from one dataset:** B cell and the two T-cell types from a blood
   dataset of a COVID-19 study (normal donors), endothelial cell and macrophage from a breast single-nucleus
   dataset, hepatocyte from one dataset of the Andrews liver collection. Its assays are 10x 5' transcription
   profiling (6,000 cells), 10x multiome (3,640), 10x 3' v2 (1,037) and 10x 5' v1 (963).
2. **The Andrews collection is in both sets.** The 2,000 hepatocytes of the `scripts/09` set are from it, and so
   are 2,846 cells of the `scripts/13` set in the six types (2,709 hepatocytes, 73 CD8 T, 34 CD4 T, 21
   macrophages, 9 B cells). RV8's corrected Andrews arm reads the same collection.
3. **The `scripts/13` set also draws on four of the six human pan-Census datasets:** 7,934 of its 114,260 cells
   (5,992 from the human cell landscape), 1,296 of them in the six shared types. The `scripts/09` set draws on
   none of them.
4. The `scripts/09` filter keeps only stage labels that contain the word "adult" (adult stage 9,640 cells, prime
   adult 1,122, young adult 618, late adult 260); labels of the form "45-year-old stage" do not qualify. The
   `scripts/13` filter keeps both kinds.

## L5(c): the loading-length correlation

Files read: `analysis/bg/results/L2_LENGTH_RESIDUALIZATION.md` and `l2resid_marker_rho.csv` of the basal-ganglia
repository, and their producers `l2resid_analyze.py` (which RV6 reran on the recovered counts) and
`l2resid_assemble.py`. Script `l5c_loading_length_definition.py`, output `l5c_loading_length_definition.json`,
recomputes the four columns through the producer's own functions for the deposit and for RV6's mirror; all 60
recomputed values (30 in each tree) equal the two tables to three decimals.

**How the four columns are computed.**

- **The loading.** For each matched type the two species' within-type covariances in the joint PCA space are
  pooled, weighted by cell number; the leading eigenvector of the pooled matrix (CPC1) is carried to gene space
  through the fixed joint-PCA basis: loading = CPC1 · W2, one value per gene (`l2resid_analyze.py` lines 108 to
  111).
- **The correlation** (`pooled_rho`, lines 67 to 72): **Spearman**, between the **absolute value** of the loading
  and gene length, **pooled over all types and genes** (one point per type and gene; the length vector is repeated
  for every type), over the genes that have a length (canonical transcript length, or genomic span). It is a rank
  correlation, so it is the same for raw and for log length. There is no per-type value in these columns.
- **`baseline_rho_cpc1_transcript`, `baseline_rho_cpc1_span`:** that correlation for the loading of the
  un-residualized covariances, against transcript length and against span. They are the same in every row of a
  pair.
- **`resid_rho_transcript`, `resid_rho_span`:** the same correlation after two changes. The eigenvector is
  recomputed from the length-residualized covariances; and the gene-space loading is itself projected off the
  removed direction, (I − P)(CPC1 · W2), where P projects onto the unit vector of centred log10 length (or of raw
  length in the "raw" rows). Only the removed metric is filled: transcript in the transcript rows, span in the span
  rows, both in the joint rows (hence four values per pair and parameterization, twelve over the three primate
  pairs).

**Why this value need not fall.** The projection guarantees one thing about the loading: after it, the signed
loading has no component along the length direction, that is, zero inner product with the vector of centred log
length. The table reports something else, a rank correlation between the size of the loading, sign discarded, and
length. A vector can be exactly orthogonal to the length direction and still have its large entries, of either
sign, on the long genes; taking absolute values discards the signs that make the inner product vanish. So the
tabulated value falls only so far as the association between |loading| and length was carried by a signed trend
along that direction. Where the loading had almost no such component to begin with, the projection changes each
entry very little, the ranks of |loading| hardly move, and the value stays where it was or moves either way by
noise. The size of the loading per gene comes through the fixed basis W2, which is not recomputed and which, as
the deposit's own note says, "carries length structure inherited from the centroids". A fall is therefore
evidence that a signed component was there and was removed; no fall is not evidence that the projection failed.
The quantity that does check the projection is the signed one, and it is zero by construction.

**The numbers behind that paragraph** (primary parameterization, centred log10):

| Tree | Pair | Baseline: transcript, span | After projection: transcript, span | Eigenvector recomputed, loading not projected: transcript, span | Share of the loading's squared norm along the direction: transcript, span | Signed correlation of the loading with the transcript direction: before, after |
|---|---|---|---|---|---|---|
| deposit, as distributed | Human-Macaque | 0.243, 0.302 | 0.062, 0.107 | 0.220, 0.255 | 1.7%, 2.4% | +0.169, -6e-16 |
| deposit, as distributed | Human-Marmoset | 0.237, 0.288 | 0.062, 0.108 | 0.213, 0.244 | 1.4%, 1.8% | +0.187, -8e-16 |
| deposit, as distributed | Macaque-Marmoset | 0.261, 0.334 | 0.051, 0.080 | 0.233, 0.281 | 1.9%, 3.0% | +0.151, -6e-16 |
| recovered counts (RV6) | Human-Macaque | 0.189, 0.255 | 0.166, 0.225 | 0.195, 0.267 | 0.3%, 0.7% | −0.001, 3e-17 |
| recovered counts (RV6) | Human-Marmoset | 0.164, 0.225 | 0.173, 0.236 | 0.178, 0.247 | 0.7%, 1.2% | −0.029, -2e-16 |
| recovered counts (RV6) | Macaque-Marmoset | 0.153, 0.228 | 0.152, 0.210 | 0.163, 0.243 | 0.4%, 0.6% | −0.010, -7e-17 |

- In the deposit as distributed the loadings had a signed correlation of +0.15 to +0.19 with the transcript
  direction and 1.4% to 3.0% of their squared norm along the removed direction; removing it took the tabulated
  value from 0.24 to 0.33 down to 0.05 to 0.11.
- On the recovered counts the signed correlation is already −0.03 to 0.00 and the share 0.3% to 1.2%; there is
  next to nothing to remove, and the tabulated value stays at 0.15 to 0.24.
- In both, the signed correlation after the projection is zero to rounding (1e-16).
- The middle column separates the two changes: with the eigenvector recomputed but the loading not projected, the
  deposit's value stays at 0.21 to 0.28. The deposit's fall came from projecting the loading vector, not from a
  change in the covariance.

The human-mouse row of the deposit's table (0.064 and 0.135 falling to 0.008 and 0.044) is the primary pair as
distributed; it was not rerun here.

## L5(d): matched-n baselines with the corrected values

Script `l5d_matched_baselines.py`; outputs `l5d_matched_baselines.csv` and `l5d_matched_baselines.json`. The
deposited `block2_matched_n.py` runs at import and writes beside itself, so its loading of the primary centroids
and its `run()` were mirrored (lines 72 to 78 and 82 to 92).

| Replication | Matched types | Same type set as the deposited script used | Primary baseline obs/null (S1 Text value) | Replication obs/null: deposited | reported now | Difference: deposited | now | Source of the value reported now |
|---|---:|---|---:|---:|---:|---:|---:|---|
| Sun2023 | 15 | yes | 0.436 (0.436) | 0.554 | 0.554 | +0.118 | +0.118 | as deposited (sun2023_expanded.json); not recomputed in the revision |
| PanSci | 16 | yes | 0.445 (0.445) | 0.552 | 0.552 | +0.107 | +0.107 | as deposited (pansci_replication.json); RV12: the values stand |
| CellHint | 15 | yes | 0.430 (0.430) | 0.448 | 0.448 | +0.017 | +0.017 | as deposited (cellhint_replication.json); not recomputed in the revision |
| pan-Census | 22 | yes | 0.429 (0.429) | 0.811 | **0.812** | +0.382 | **+0.383** | corrected (RV10) |
| Andrews | 6 | yes | 0.323 (0.323) | 0.797 | **0.656** | +0.474 | **+0.332** | corrected (RV8); exact p 16/720 = 0.0222 (RV19) |
| MCA x HCA | 17 | yes | 0.543 (0.543) | 1.003 | **0.733** | +0.461 | **+0.190** | corrected (RV9) |

- **Each replication's matched type set is the one the deposited script used** (six of six), including the three
  whose values were corrected: the corrected runs of RV8, RV9 and RV10 have the same types as the deposited ones.
- **The six baselines are reproduced exactly** (largest difference from the stored values 0) and round to the six
  values of the submitted S1 Text: 0.436, 0.445, 0.430, 0.429, 0.323, 0.543. The baselines do not change: they are
  computed from the primary centroids alone.
- **Differences now.** The three single-source replications are unchanged, +0.017 to +0.118. The other three now
  sit +0.190 (MCA × HCA), +0.332 (Andrews) and +0.383 (pan-Census) above their baselines; the deposited values were
  +0.461, +0.474 and +0.382.
- The Andrews baseline is itself a six-landmark computation; its 10,000-draw p is 0.0035, the same count as test
  (c) of RV19 with the identity draws counted.

Matched types:

| Replication | Matched types |
|---|---|
| Sun2023 (15) | B cell; CD4-positive, alpha-beta T cell; CD8-positive, alpha-beta T cell; T cell; endothelial cell; epithelial cell; fibroblast; granulocyte; hepatocyte; macrophage; monocyte; myeloid dendritic cell; natural killer cell; plasma cell; smooth muscle cell |
| PanSci (16) | B cell; CD4-positive, alpha-beta T cell; CD8-positive, alpha-beta T cell; T cell; endothelial cell; epithelial cell; fibroblast; granulocyte; hepatocyte; large intestine goblet cell; macrophage; monocyte; myeloid dendritic cell; myeloid leukocyte; plasma cell; smooth muscle cell |
| CellHint (15) | B cell; CD4-positive, alpha-beta T cell; CD8-positive, alpha-beta T cell; T cell; endothelial cell; epithelial cell; fibroblast; hepatocyte; macrophage; monocyte; myeloid dendritic cell; natural killer cell; neutrophil; plasma cell; smooth muscle cell |
| pan-Census (22) | B cell; CD4-positive, alpha-beta T cell; CD8-positive, alpha-beta T cell; T cell; basal cell; endothelial cell; epithelial cell; fibroblast; fibroblast of cardiac tissue; granulocyte; hepatocyte; macrophage; mature NK T cell; mesenchymal stem cell; monocyte; myeloid leukocyte; natural killer cell; neutrophil; pancreatic ductal cell; plasma cell; smooth muscle cell; stromal cell |
| Andrews (6) | B cell; CD4-positive, alpha-beta T cell; CD8-positive, alpha-beta T cell; endothelial cell; hepatocyte; macrophage |
| MCA x HCA (17) | B cell; CD8-positive, alpha-beta T cell; endothelial cell; enterocyte of epithelium of large intestine; epithelial cell; hematopoietic precursor cell; luminal epithelial cell of mammary gland; macrophage; mesenchymal stem cell; monocyte; myeloid dendritic cell; natural killer cell; neutrophil; pancreatic acinar cell; pancreatic ductal cell; smooth muscle cell; stromal cell |

## L5(e): three facts

**1. Bootstrap resamples behind the type-bootstrap intervals.** Test 1b: 2,000 resamples of the types, generator
`numpy.random.default_rng(42)` created anew for each interval (`gate1_genespace_concordance.py`, `rho_ci`, line 71:
`n_boot=2000`; called at line 127 with the default); a resample with fewer than four distinct types is skipped.
RV10: the same function with the same default, so 2,000 (`rv10_pan_census_rebuild.py` line 572). For comparison,
RV13 and RV16 used 10,000 (the `boot_interval` of the RV3 script).

**2. Resources of the mechanistic tests with no recorded release.** The submitted Methods sentence names six
resources (DoRothEA, MSigDB, STRING v12, the UCSC phastCons 20-way alignment, ChEMBL, DrugBank) and says the
release was not recorded "for four of them". What the repository records (`DATA_SOURCES.md`,
`docs/declarations.txt`, the scripts):

| Resource (mechanistic test) | Release recorded? | Where |
|---|---|---|
| DoRothEA regulon (test 2) | **no** | queried at run time through OmniPath by decoupler 2.1.4; the query takes no release or date; only the resulting counts are stored |
| UCSC refGene tables, hg38 and mm10 (test 9, transcription start sites) | **no** | a rolling UCSC path, not date-stamped or checksummed |
| MSigDB (tests 1 and 3) | **not as an MSigDB release** | test 1: the housekeeping set is written into `scripts/12_housekeeping_ratio.py` (1,129 symbols), with no release named. Test 3: sets are fetched at run time from Enrichr libraries through gseapy, by library name: "MSigDB_Hallmark_2020" and "Reactome_Pathways_2024" |
| STRING (test 7) | yes | v12.0, in the download URLs and file names |
| UCSC phastCons 20-way and 100-way (test 8) | yes, by file | URL, download date 2026-03-15 and md5 in `output/validation/t3e_chromatin/download_log.txt` |
| ENCODE H3K27ac and the mouse bigWig files (test 9) | yes, by accession | six ENCODE experiment accessions; GEO samples GSM1441277 to GSM1441283 |
| ChEMBL, DrugBank (test 10) | no | set aside by the brief |

- **With the ChEMBL and DrugBank test set aside, the resources with no recorded release are two by the
  repository's own statements: the DoRothEA regulon and the UCSC refGene tables.** These are the two the Data
  availability paragraph of the submitted text already names.
- **MSigDB would be a third** if a release number is what counts: the MSigDB release is recorded only for the
  phase 3 catalogs (msigdbr 26.1.0, release 2026.1.Hs), which no mechanistic test reads.
- **"Four of them" does not hold as worded.** Of the six resources the sentence names, three have no recorded
  release (DoRothEA, ChEMBL, DrugBank), or four with MSigDB. The refGene tables are not among the six.
- Seen in passing: four of the six "niche-adaptation gene sets (MSigDB)" of test 3 are Reactome pathways taken
  from the Enrichr library "Reactome_Pathways_2024"; two are MSigDB hallmark sets.

**3. The citation that "Tabula Sapiens - All Cells" and its collection ask for.**

- Census 2025-11-08, dataset `53d208b0-2cfd-4366-9866-c3c6114081bc`, title "Tabula Sapiens - All Cells",
  1,136,218 cells. Its `citation` field: "Publication: https://doi.org/10.1126/science.abl4896 Dataset Version:
  https://datasets.cellxgene.cziscience.com/5a495302-b7cd-4bf9-853e-95627b00bb03.h5ad curated and distributed by
  CZ CELLxGENE Discover in Collection:
  https://cellxgene.cziscience.com/collections/e5f58829-1a66-40b5-a624-9046778e74f5".
- Collection "Tabula Sapiens", id `e5f58829-1a66-40b5-a624-9046778e74f5`: collection DOI
  **10.1126/science.abl4896**, label "The Tabula Sapiens Consortium* et al. (2022) Science". All 35 datasets of the
  collection carry that DOI in their citation field.
- The Discover record of today gives the same DOI. It also lists, as a data source link, "The Tabula Sapiens
  Consortium et al. (2024) bioRxiv", https://doi.org/10.1101/2024.12.03.626516, and describes the collection as
  "over 1.1M cells from 28 organs of 24 normal human subjects". The dataset's version id there is now
  `1c88f927-bcbb-4bb1-9881-281842945a2d`.
- So the record asks for the 2022 Science paper, which is reference 17 of the submitted text. The submitted
  Methods describe the data as "v1.0; 483,152 cells, 24 donors"; the dataset read holds 1,136,218 cells.

## L5(f): the two donor-split values

From `scripts/42_donor_split_shared_pca.py` (the 0.375 of S1 Text section 9, `analysis/donor_split/
donor_split_shared_pca_results.json`) and from `analysis/redteam/gate1/test1d_plant_recover.py` with
`followup/v6_within_atlas_floor.py` (the 0.391 of V6). Both use the 62,708 primary Tabula Sapiens cells, 1,000
permutations and a 100-cell threshold; they differ in three ways:

1. **Types kept.** S1 Text: three types are removed beforehand and, in each split, any type with fewer than 100
   cells in either half is dropped: 27 to 32 types, median 31. V6: a partition is redrawn until all 35 types have
   at least 100 cells in each half (508 draws for 20 partitions): always 35 types.
2. **The split, and the cap.** S1 Text: 100 partitions, donors shuffled and dealt to the half with fewer cells so
   far; the halves hold 5 to 19 donors (medians 11 and 13). V6: 20 partitions of exactly 12 and 12 donors, drawn
   uniformly. Neither caps the cells of a half; both inherit the primary's cap of 2,000 cells per type.
3. **PCA components.** S1 Text: one PCA on three centroid sets stacked (both human halves and the mouse arm), 28 to
   34 components, median 32. V6: a PCA on the two human halves only, 26 or 27 components.

## Files

Tracked, in this folder: `l5a_pan_census_datasets.py`, `.csv`, `.json` and `l5a_pan_census_donors.csv`;
`l5b_pooled_human_sets.py`, `.json`, `.csv`; `l5c_loading_length_definition.py`, `.json`;
`l5d_matched_baselines.py`, `.csv`, `.json`. Raw responses and working files are under `data/revision/l5/` (the
17 Discover records, the Census `datasets` table, the replayed `soma_joinid` lists, the run logs).
