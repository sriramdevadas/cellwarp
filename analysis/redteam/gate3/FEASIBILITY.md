# Gate 3, Step 0: feasibility

**Status.** No test (R1–R5) has run, and no expression matrix has been downloaded. This file, `PLAN.md`,
the R5b class mapping and the R5c transcription-factor list form the pre-registration commit. Step 0
stops here.

**`PLAN.md`** is the adviser's prompt, byte-identical (sha256 `5433e4bd…bbde4`).

**Branch.** `redteam-gate3`, cut from `redteam-gate2` at `b8a3ccb`.

**Environment.** Unchanged from Gate 1: `pip freeze` equals `../gate1/env.txt` except the editable
install's commit pin.

**pytest.** Before: `195 passed in 2.64s`. After: `195 passed in 2.51s`.

**Scripts.** Every number below comes from one of these. Each JSON sits next to its script.

| script | output | covers |
|---|---|---|
| `prep0_regates.py` | `prep0_regates.json` | the re-run gates on the local data (section F) |
| `prep0_series_feasibility.py` | `prep0_series_feasibility.json` | the candidate series (sections A–C) |
| `prep0_orthologs.py` | `prep0_orthologs.json` | Ensembl 115 one-to-one orthologs |
| `prep0_divergence_times.py` | `prep0_divergence_times.json`, `.csv` | TimeTree times |
| `prep0_class_map.py` | `r5b_class_map.csv`, `r5b_class_map.json` | the R5b class mapping (section D) |
| `prep0_tf_list.py` | `r5c_tf_list_lambert2018.csv`, `r5c_tf_genes_by_dataset.json` | the R5c TF list (section E) |

**Step 0 downloads: about 0.25 GB, all metadata.** It is cached under `data/redteam_gate3/step0/`
(gitignored):

- **SCP3480 per-cell annotations:** 64 MB, from the portal's public plotting API.
- **Hahn et al.'s supplementary files and Source Data:** 20 MB, from Europe PMC.
- **GEO series and sample records**, plus the four Buyukkahraman per-cell metadata files (18 MB).
- **UCSC Cell Browser per-field arrays:** 1.6 MB.
- **The Ensembl 115 BioMart returns:** 43 MB compressed.
- **The Lambert TF database:** 2 MB.
- **HTTP range reads** of the obs groups of the ten Bakken `.h5ad` files on CELLxGENE.

**Reads from count-matrix files: first lines only.**
- To test whether GEO cells can be joined to the public labels, the first line (column names) of each
  of Hahn's 15 GEO count matrices was streamed up to the first newline. That was 5.2 MB in total.
- During exploration, a 0.4 MB byte range of one Krienen DGE was read for its header.
- No matrix body was read.

## What decides whether R1 can run

1. **No candidate series passes Step 0's rule.** The rule needs ≥ 4 distinct divergence times and
   ≥ 20 shared types, a type counting as shared if it has ≥ 100 cells per half in every retained
   mammal.

   | series | species retained | distinct times | shared types at ≥ 100 per half | passes |
   |---|---|---|---|---|
   | Hahn 2023 retina | 13 mammals | 12 | **0** | no |
   | Bakken 2021 M1 | human, marmoset, mouse (+ rhesus, neurons) | **≤ 3** | 14 subclasses (human and marmoset have 2 donors each) | no |
   | Krienen 2020 striatal interneurons | human, marmoset, ferret, mouse | **3** | no public per-cell labels | no |
   | Buyukkahraman 2026 striatum (found; not named in the prompt) | 7 species | 6 | **9** | no |
   | Corrigan 2025 (found; not named) | developing tissue | — | — | not applicable |

2. **Hahn's labels are public only for a downsample.**
   - The paper's cross-species labels were assigned to the integration sets: each species' clusters
     were downsampled to ≤ 200 cells before orthotypes were called (Methods).
   - Those cells are public with donor and library IDs, in Broad Single Cell Portal SCP3480 and in
     the Source Data. The full annotated atlas (1.10 M cells over the 17 species) has no public
     per-cell labels.
   - So the labelled cells per orthotype are capped near 200 per species cluster. Primates pass
     mostly bipolar orthotypes and rodents mostly RGC orthotypes. Cow has no labelled RGCs, and sheep
     and cow pass only 3 types each.
   - No orthotype reaches 100 per half in all 13 mammals; bipolar RBC reaches it in 12 of 13.
3. **What happens under the fixed rules if no series is approved.** This is set out for the adviser,
   and nothing has been decided.
   - R1 does not run.
   - R4 reads "indeterminate" ("no second dataset").
   - R5a's "reproducible" branch needs the R1 dataset, so it cannot be reached.
   - The paper decision therefore falls to "the material stays as the reproducibility record". It
     would do so because a dataset is unavailable, not because of anything the data show.
   - R2, R3 and the Jorstad and HMBA parts of R4 and R5 can run as written.
4. **The class mapping and the TF list are committed with this file.**
   - Both are built from names, identifiers and each atlas's hierarchy only.
   - No per-type divergence value from Gate 2 (G2, C3, G6) was read in building either.
   - One disclosure: while the A4 re-run was being set up, `gate2/prep1_hmba.json` was printed. That
     file includes the deposit's per-type Procrustes residuals. The mapping assigns HMBA groups by the
     atlas's own Neighborhood, Class and Subclass, so no value could enter it.

## A. Hahn et al. 2023 retina (17 vertebrates; 13 mammals)

**Where the data are.**
- **Counts: GEO GSE237215.** The superseries has 118 samples. The subseries GSE237202–GSE237214 each
  hold one species' combined count matrix as CSV: 1.83 GB for the 11 newly profiled mammals.
  - Mouse and cynomolgus macaque are previously published data.
  - One of the paper's "previously published" accessions, GSE15910, is an unrelated Bradyrhizobium
    series, probably a truncated accession.
  - GEO holds no per-cell labels, and its sample records carry library names but no animal IDs.
- **Labels: SCP3480, "Retinal orthotypes (BC, AC, RGC)".** It holds 163,991 cells:
  - the paper's bipolar (14) and RGC (21) orthotypes;
  - Tommasini et al. 2026's amacrine orthotypes (42);
  - per cell: `donor_id`, `biosample_id` and species.
- **SCP3480 against the paper's Source Data.**
  - It equals the Source Data exactly on the 38,366 bipolar cells.
  - It has 60,940 of the 61,161 RGCs; the 221 missing are macaque-periphery cells.
  - The labels agree on 100% of shared cells.
- **What SCP3480 does not hold.** The photoreceptor and horizontal-cell orthotypes (13,605 and 5,405
  cells) have no public per-cell labels. Neither have Müller glia, or any cell outside the six
  classes, which the paper did not analyse.
- **SCP3480 downloads.** Its count matrix (`matrix.mtx.gz`, 1.22 GB, 17,113 genes, with genes lacking
  an ortholog imputed as zero) needs a portal login: HTTP 401 without one.
- **Joining GEO counts to the labels.** Joined by cell name, 37–84% of each new species' labelled
  cells appear in its GEO matrix: cow 37%, sheep 46%, opossum 54%, ferret 84%. The rest are in
  libraries GEO does not hold.

**Species** (labelled cells in SCP3480; full annotated counts from Supplementary Table 1):

| species | donors | libraries | ≥ 3 donors or samples | labelled BC / RGC / AC | full annotated | reference used (Supp. Table 5) | in Ensembl 115 |
|---|---|---|---|---|---|---|---|
| human | 17 | 23 | yes | 4,422 / 4,073 / 3,201 | 174,563 | GRCh38.p13 | yes |
| cynomolgus macaque | 5 | 35 | yes | 4,507 / 3,913 / 4,794 | 146,054 | Macaca_fascicularis_5.0 | yes (6.0 assembly) |
| marmoset | 2 | 8 | yes (samples) | 4,492 / 4,076 / 2,838 | 52,559 | Callithrix jacchus-3.2 | yes (mCalJac1 assembly) |
| tree shrew | 3 | 8 | yes | 2,606 / 6,637 / 5,636 | 71,571 | TS_3.0 (not Ensembl) | tupBel1 only (2× assembly) |
| mouse | 11 | 30 | yes | 2,596 / 8,363 / 4,676 | 51,162 | GRCm38 | yes |
| deer mouse | 3 | 8 | yes | 2,164 / 6,537 / 3,854 | 44,223 | HU_Pman_2.1 | yes |
| *Rhabdomys* | 2 | 7 | yes (samples) | 3,180 / 6,453 / 2,752 | 65,338 | custom pre-mRNA | **no** |
| 13-lined squirrel | 3 | 4 | yes | 2,427 / 4,997 / 4,024 | 22,821 | SpeTri2.0 | yes |
| ferret | 2 | 8 | yes (samples) | 1,277 / 4,869 / 1,161 | 49,972 | MusPutFur1.0 | yes |
| pig | 4 | 11 | yes | 2,993 / 6,458 / 2,134 | 49,955 | Sscrofa11.1 | yes |
| sheep | 8 | 10 | yes | 2,632 / 1,163 / 4,445 | 65,490 | Oar_rambouillet_v1.0 | yes (ARS-UI_Ramb_v3.0 assembly) |
| cow | 6 | 10 | yes | 2,607 / **0** / 4,349 | 75,794 | ARS-UCD1.2 | yes (ARS-UCD2.0 assembly) |
| opossum | 5 | 11 | yes | 2,463 / 3,401 / 5,036 | 76,763 | ASM229v1 | yes |

Mouse lemur and rat enter SCP3480 through the amacrine orthotypes only. They are not Hahn species.

**Types at ≥ 100 cells per half.**
- **Halves.** A2's stratified cell-level split, with strata of donor × library. The guaranteed smaller
  half is Σ floor(n_s/2).
- **The 13 retained mammals:**
  - **0** types at ≥ 100 per half, whether on the paper's 35 bipolar and RGC orthotypes or with the 42
    amacrine orthotypes added;
  - 1 type (RBC) at ≥ 50;
  - the same with *Rhabdomys* removed (12 Ensembl species).
- **Per species, the 35 orthotypes passing at ≥ 100** (at ≥ 50 in brackets):
  - human 20 (24), macaque 18 (22), marmoset 21 (26), tree shrew 21 (31), mouse 24 (33);
  - deer mouse 19 (32), *Rhabdomys* 20 (33), squirrel 18 (28), ferret 9 (23), pig 18 (31);
  - sheep 3 (14), cow 3 (13), opossum 9 (26).
- **Mammals passing, per orthotype, at ≥ 100:** RBC 12 of 13, RGC 3 11, RGC 14 10, BC1A 9, RGC 12 9,
  RGC 16 9.
- **Subsets, reported as information** (no subset is proposed). Over every subset of the retained
  mammals with ≥ 4 distinct times, 7,099 in all:
  - at ≥ 100 per half, the most shared types is **7**, on five species;
  - at ≥ 50 per half it is 23, on five species that include *Rhabdomys*;
  - restricted to Ensembl species at ≥ 50 per half, it is exactly **20**: tree shrew, mouse, deer
    mouse, squirrel and pig. That subset has 4 distinct times and no primate.

**Divergence times** (TimeTree median, Ma; 12 distinct values over the 13 mammals):

| | Mfa | Mar | TSh | Mus | Per | Rha | Sqr | Fer | Pig | Shp | Cow | Opo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Hum | 28.82 | 42.9 | 84.73 | 87.2 | 87.2 | 87.2 | 87.2 | 94 | 94 | 94 | 94 | 160 |
| Mfa | | 42.9 | 84.73 | 87.2 | 87.2 | 87.2 | 87.2 | 94 | 94 | 94 | 94 | 160 |
| Mar | | | 84.73 | 87.2 | 87.2 | 87.2 | 87.2 | 94 | 94 | 94 | 94 | 160 |
| TSh | | | | 87.2 | 87.2 | 87.2 | 87.2 | 94 | 94 | 94 | 94 | 160 |
| Mus | | | | | 26.89 | 10.95 | 68.77 | 94 | 94 | 94 | 94 | 160 |
| Per | | | | | | 26.89 | 68.77 | 94 | 94 | 94 | 94 | 160 |
| Rha | | | | | | | 68.77 | 94 | 94 | 94 | 94 | 160 |
| Sqr | | | | | | | | 94 | 94 | 94 | 94 | 160 |
| Fer | | | | | | | | | 76 | 76 | 76 | 160 |
| Pig | | | | | | | | | | 61.84 | 61.84 | 160 |
| Shp | | | | | | | | | | | 24.6 | 160 |
| Cow | | | | | | | | | | | | 160 |

**One-to-one orthologs, Ensembl 115**:

| | Mfa | Mar | TSh | Mus | Per | Sqr | Fer | Pig | Shp | Cow | Opo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Hum | 19,123 | 18,623 | 12,909 | 17,187 | 16,534 | 16,386 | 16,298 | 16,983 | 16,834 | 16,832 | 14,214 |
| Mfa | | 17,923 | 11,904 | 15,310 | 14,870 | 14,783 | 14,839 | 15,427 | 15,196 | 15,242 | 12,876 |
| Mar | | | 12,029 | 15,764 | 15,347 | 15,186 | 15,197 | 15,785 | 15,674 | 15,688 | 13,196 |
| TSh | | | | 12,549 | 12,195 | 12,119 | 12,177 | 12,539 | 12,388 | 12,425 | 10,886 |
| Mus | | | | | 18,117 | 16,297 | 15,945 | 16,547 | 16,374 | 16,421 | 14,111 |
| Per | | | | | | 16,002 | 15,486 | 16,049 | 15,862 | 15,922 | 13,621 |
| Sqr | | | | | | | 15,351 | 15,868 | 15,705 | 15,737 | 13,505 |
| Fer | | | | | | | | 16,006 | 15,799 | 15,820 | 13,403 |
| Pig | | | | | | | | | 16,842 | 16,924 | 13,983 |
| Shp | | | | | | | | | | 18,649 | 13,799 |
| Cow | | | | | | | | | | | 13,836 |

- *Rhabdomys* is not in Ensembl 115.
- **The 12-species intersection** (human genes with a one-to-one partner in all 11 others) is 7,554.
  It is 7,219 when every non-human pair must also agree. The paper reports 6,693 across all 13
  mammals, from its own orthology.
- **Gene identifiers.** Several species were aligned to assemblies Ensembl 115 has since replaced
  (macaque, marmoset, sheep, cow), or to non-Ensembl references (tree shrew, *Rhabdomys*). The GEO
  matrices' first rows show gene symbols (`WASH7P`, `MAGED2`) and, for some species, Ensembl IDs
  (`ENSSTOG…`, `ENSBTAG…`). So a one-to-one gene space would need an ID bridge for those species.

**Download sizes, if the series were approved.**
- GEO counts: 1.83 GB for the 11 new mammals, plus mouse and macaque from their original series.
- SCP3480's labelled-cell matrix: 1.22 GB, which needs a login.

**Verdict under the rule: not worth running** (0 shared types at ≥ 100 per half; 12 distinct
times).

## B. Fallbacks

### Bakken et al. 2021 M1 (human, marmoset, mouse)

- **Public counts with labels.** CELLxGENE collection `367d95c0…` holds 10 datasets, split into
  inhibitory neurons, excitatory neurons and non-neurons per species. Each carries per-cell counts,
  `donor_id`, `BICCN_cluster_label` (species-specific) and `BICCN_subclass_label`.
  - The named cross-species consensus clusters are not in the obs. The subclass is the
    cross-species level available.
  - The cells are again an integration downsample, about 200–900 per species cluster.
  - The full data are at NeMO (`dat-ek5dbmu`). They were not assessed, because the time criterion
    fails first.
- **Donors.**
  - Human: 2 (H18.30.001, H18.30.002).
  - Marmoset: 2 (bi005, bi006).
  - Mouse: 12.
  - Rhesus: 3, excitatory neurons only (4,837 cells).
  - No library ID is deposited, so human and marmoset have < 3 donors or samples.
- **Types.** 14 subclasses reach ≥ 100 per half (strata = donor) in human, marmoset and mouse, and 16
  reach ≥ 50.
- **Times.** Human–marmoset 42.9; human–mouse and marmoset–mouse 87.2. Rhesus adds 28.82: at most
  **3** distinct times, whatever the types.
- **One-to-one orthologs.** Human–marmoset 18,623, human–mouse 17,187, marmoset–mouse 15,764. With
  rhesus: human–rhesus 19,919, rhesus–marmoset 18,639, rhesus–mouse 16,069. The human-anchored
  intersection is 14,440.
- **Verdict: fails** (≤ 3 distinct times).

### Krienen et al. 2020 striatal interneurons

- **Species.** The paper's striatal data are human, marmoset, ferret and mouse. Two of the prompt's
  species do not fit:
  - its **macaque** data are cortex only (PFC, V1);
  - **pig** is not in the paper. Pig striatum appears only in Corrigan et al. 2025, which is
    developing tissue (section C).
- **Public data.**
  - GEO GSE151761: MatrixMarket DGEs of barcodes × genes, with no cluster labels.
  - Striatal files: human 10x 12 MB and Drop-seq 11 MB; marmoset 10x 37 MB and Drop-seq 18 MB;
    ferret 6 MB; mouse P60 striatum 283 MB (Saunders et al. 2018, all cells).
  - The lab's interneuron browser did not respond. These striatal cells reappear, re-annotated, in
    the Buyukkahraman series.
- **Samples.** Human caudate: 7 libraries from about 5 donors. Marmoset: 19 libraries from 4 animals.
  Ferret: 2 libraries from 1 animal. Mouse: 8 libraries from 3 replicates.
- **Times.** Human–marmoset 42.9; human–mouse and marmoset–mouse 87.2; every ferret pair 94: **3**
  distinct times.
- **One-to-one orthologs.** Human–ferret 16,298, marmoset–ferret 15,197, ferret–mouse 15,945, plus the
  pairs above. The intersection is 13,899.
- **Types.** Striatal interneurons are about a dozen types (section C). Fewer than 20 exist, before
  any cell threshold.
- **Verdict: fails** (3 distinct times; no public per-cell labels; < 20 types).

## C. Found while searching (not named in the prompt)

### Buyukkahraman et al. 2026, striatum (Nat Commun, doi 10.1038/s41467-026-73305-8)

- **Species and data.**
  - Human, chimpanzee, rhesus and bat caudate and putamen were newly profiled (GEO GSE293075).
  - Marmoset, ferret and mouse are Krienen's and other public striatal data, re-annotated.
  - All cell types are included. The per-cell labels are public in the UCSC Cell Browser
    (`mammal-striatum-evo`): 22 types, being 5 SPN classes, 12 interneuron types (2 bat-only) and 5
    glial types. No vascular class is annotated.
  - GEO's own metadata carries only 6–7 coarse classes.
- **Samples.** Human 25, chimp 19, rhesus 29, marmoset 22, mouse 16, bat 16, ferret 4.
- **Types.**
  - **9** types at ≥ 100 per half in all 7 species, and in the 6 without bat: 4 glial types and 5 SPN
    classes. 10 types at ≥ 50.
  - The best subset with ≥ 4 distinct times reaches 12 (human, chimp, rhesus, marmoset, bat).
- **Times.** 6.4, 28.82, 42.9, 81.03 (ferret–bat), 87.2 and 94: **6** distinct.
- **Orthologs.** Bat is not in Ensembl 115. The six Ensembl species intersect at 12,488 human genes.
- **Downloads, if wanted.** 3.7 GB of GEO matrices for the four new species, plus the reused
  Krienen and other series.
- **Verdict: fails** (9 shared types at ≥ 100 per half; it would need the ≥ 20 bar lowered).

### Corrigan / DeBerardine et al. 2025 (Nature, doi 10.1038/s41586-025-09592-w)

- GEO GSE269902 holds developing ferret, pig, rat, rabbit, mouse, opossum and sugar-glider brain.
- The adult arms are borrowed: marmoset from HMBA, human and mouse from the ABC atlas.
- It is not an adult design, so it is not applicable to R1.

## D. R5b class mapping (`r5b_class_map.csv`)

**Seven classes.**
- Non-neuronal: astrocyte, oligodendrocyte, OPC, microglia, vascular.
- Neuronal: excitatory neuron, inhibitory neuron.

These are the prompt's five non-neuronal classes plus the broadest neuronal split that MTG and basal
ganglia share. The pre-specified contrast is non-neuronal vs neuronal. The rules are in
`prep0_class_map.py`'s docstring, and every type falls under exactly one of them.

**MTG (Jorstad, 57 types).** By the subclass in each cluster label:
- astrocyte 1, oligodendrocyte 1, OPC 2, microglia (Micro-PVM) 1, vascular (Endo, VLMC) 2;
- excitatory 19, inhibitory 31.

**Basal ganglia (HMBA, 61 groups).** By the atlas's own Neighborhood, Class and Subclass (CCN20250428):

| class | groups |
|---|---|
| astrocyte | Astrocyte, ImAstro |
| oligodendrocyte | COP, ImOligo, Oligo OPALIN, Oligo PLEKHG1 |
| OPC | OPC |
| microglia | Microglia, BAM (MTG's Micro-PVM pools microglia with perivascular macrophages) |
| vascular | Endo, Pericyte, SMC, VLMC |
| excitatory | 3 F M Glut groups |
| inhibitory | 37 Subpallium GABA groups |
| **excluded (8)** | Ependymal; B cells, T cells, Monocyte; the 3 midbrain dopaminergic groups; GPi Shell (the atlas's mixed GABA-Glut neighbourhood) |

**Candidate R1 tissues**, fixed now so that no mapping follows a rate:
- **Retina:**
  - bipolar and RGC orthotypes → excitatory; amacrine orthotypes → inhibitory;
  - excluded: oAC2 [VG3] and the two nGnG orthotypes;
  - no glia or vascular cells are labelled.
- **Striatum:**
  - MOL and COP → oligodendrocyte; astrocyte, microglia and OPC to their classes;
  - all SPN and interneuron types → inhibitory;
  - no vascular class, and no excitatory neurons.
- **M1:** Bakken's 23 subclasses under the MTG rules; all 7 classes present.

The candidate tissues span different classes: M1 has all 7, the striatum 5 and the retina 2. A retina
R1 could not carry R5b's non-neuronal vs neuronal contrast.

## E. R5c transcription-factor list (`r5c_tf_list_lambert2018.csv`)

- **Source.** Lambert et al. 2018 (Cell 172:650), Human TFs database v1.01: the 1,639 entries with
  "Is TF?" = Yes. They equal `TF_names_v_1.01.txt`, once one trailing space is stripped. The source
  files' sha256 values are in the JSON.
- **Ensembl 115.** 1,636 of the Ensembl IDs are in it. DUX1 and DUX3 have no Ensembl ID in the
  source, and HOMEZ's ID (`ENSG00000215271`) is not in release 115. All three keep Lambert's symbol.
- **Rule.** Identifiers first, then symbols only where an identifier is missing:
  - for symbol-keyed spaces, the Ensembl ID is resolved to its Ensembl 115 name;
  - for HMBA, by EntrezGene ID.
- **TFs per gene space:**
  - Jorstad: **972** of 11,292 genes (the symbol-only check also gives 972).
  - HMBA: **1,395** of 16,630 genes. The symbol-only check gives 1,408. The 13 extra genes share a
    symbol with a Lambert TF but not its EntrezGene ID.
  - R1: by human Ensembl ID, once a series is approved.

## F. The local data, re-gated before reuse (`prep0_regates.json`)

| gate | result | expected |
|---|---|---|
| Gate 1 centroids, human (TS, 35 types) | max \|Δ\| **2.3837e-7**; file sha256 identical to Gate 2's | ≈ 2.4e-7 |
| Gate 1 centroids, mouse (TMS, 35 types) | max \|Δ\| **2.3743e-7**; sha256 identical | ≈ 2.4e-7 |
| A4, HMBA native human–macaque obs/null (fresh 720 s pass over the h5ad) | **0.3598284650818974**: \|Δ\| 0 vs Gate 2's value, 7.7e-11 vs the deposit; k 37; types and counts identical to the vendored JSON | 0.35982847 within 1e-9 |
| A4 (i), native sums vs the deposit's float32 sums | counts identical; max relative \|Δ\| 6.0e-8 | as Gate 2 |
| A4 (iii), converted space | 0.23233881669946865 | Gate 2's 0.232 |
| The cached `pseudobulk_gate2.npz` vs the fresh pass | max \|Δ\| **0** in both spaces; counts and labels identical | — |
| Jorstad (added check): G4's human–rhesus obs/null, 39 types, log1p CP10K | 0.1564497099758519, \|Δ\| **0** vs G4; k 38 | — |

The SHA-256 of every cached file Gate 3 reads (both HMBA npz files and the five Jorstad h5ads) is
recorded, so later scripts can assert the same bytes. The CellHint and Sun2023 arms are not used by
R1–R5, so they were not re-gated.

## Decisions needed before any test runs

None has been applied. Each has a proposed default.

1. **R1's dataset.** No series passes Step 0.
   - **(a) Proposed: none.**
     - R1 is recorded as "not run: no qualifying series". The third claim is then written as a
       single-dataset observation, the rule's own consequence for "not replicated".
     - R4 reads "indeterminate" by its rule.
     - R5 runs on Jorstad and HMBA. R5a's "reproducible" branch is then unreachable, and the paper
       decision reads "not written".
   - **(b)** Ask Hahn and Shekhar for the full per-cell annotations: species-level type labels for the
     ~1.10 M cells, with Supplementary Table 3's type-to-orthotype key. Step 0 would then be
     re-counted on them. This is the only route to the paper's own labels at full depth.
   - **(c)** Lower the Step 0 bar.
     - Hahn at ≥ 50 per half reaches 20 types only on a five-species subset chosen from counts, with
       no primate.
     - The 2026 striatum reaches 9 types at ≥ 100 per half.
     - Both would be amendments to a fixed rule.
   - **(d)** Transfer labels to all of Hahn's GEO cells with a classifier trained on SCP3480. These
     would be our labels, not the paper's, and would need their own validation rule.
2. **R4 on Jorstad** (proposed):
   - **Types and centroids.** The 39-type G4 set for every pair, so each pair's span has rank 38 (C2's
     reason). All 10x nuclei, log1p CP10K, 11,292 genes. The reference is the species earlier in
     (human, chimp, gorilla, rhesus, marmoset).
   - **Clock A.** The median over types of 1b's `spearman_dist`, with `pearson_dist` and `euclidean`
     alongside.
   - **Clock B.** G4's stored primary floored excess.
   - **Component clocks.** G6's `decompose` on each pair: the median over types of ‖a_i + b_i‖² (in
     span) and of ‖c_i‖² (out of span). The in/out ratio is the ratio of the two medians.
   - **Statistics.** Spearman ρ across the 10 pairs, against TimeTree time with ties kept (ceiling
     0.953).
   - **"Replicated in direction"** means the triggering statistic has the same sign in the R1 dataset.
3. **The R5 rate** (proposed):
   - **Type sets.** Jorstad's 39 types over all 10 pairs; HMBA's 50 over its 3 pairs.
   - **Per pair.** The metric is residualised by C3's `rank_resid`: the specificity norm of both
     species plus the minimum nucleus count, on that type set. It is then turned into a percentile
     rank (rank/n). The rate is the mean over the dataset's pairs.
   - **Fast and slow** are the top and bottom thirds, in both metrics.
   - **No-shared-arm concordance (R5a).** The median Spearman ρ, over every pair-of-pairs sharing no
     species, of the two residual vectors. Jorstad has 15 such pairings, generalising C3's single
     check. HMBA has none; its shared-arm concordances are reported without the rule.
4. **R5b** (proposed):
   - **Class rate.** The mean type rate within each mapped class; excluded types are dropped.
   - **Tissue-pair ρ.** Taken over the classes present in both tissues.
   - **Contrast.** The mean type rate of non-neuronal minus neuronal types. It is tested by permuting
     class labels across types: 10,000 permutations, seed 42, two-sided.
   - "Same direction" means the same sign in every tissue. With no R1 dataset there is one tissue pair.
5. **R5c** (proposed):
   - **Specificity norm.** V3's `specnorm` of the human centroids over the dataset's type set.
   - **Breadth.** Genes whose linear-space human centroid (mean CP10K) is ≥ 1.
   - **Abundance.** The type's share of all human nuclei in the dataset: 10x only for Jorstad.
   - **TF conservation.** Per pair, the Pearson correlation of the two species' specificity vectors
     (per-gene z across types) over the TF genes, averaged over pairs. The outcome rate is recomputed
     on non-TF genes only.
   - **Regression.** OLS of rank(rate) on the ranks of (ii)–(v), with class as 0/1.
   - **"Survives class".** The coefficient keeps the sign of its marginal ρ, with two-sided p < 0.05,
     in every dataset.
6. **R2** (proposed):
   - **Detection rate.** The median, over nuclei, of genes detected (> 0) per (species, type), from
     one streaming pass.
   - **Displacements.** Reported both raw and centred on each species' grand centroid (G6's
     convention). The raw version carries any uniform offset.
   - **Floors and obs/null.** Read from `g4_phylogenetic_validity.json` in both transforms.
7. **R3.** Every basal-ganglia number quoted in `manuscript_combined.txt` and `S1_Text.txt` is listed in
   `IMPLEMENTATION_NOTES.md` before any is recomputed.
8. **Times.** TimeTree now returns an adjusted age for some pairs. Examples:
   - mouse–deer mouse: 26.17 adjusted against 26.89 median;
   - sheep–cow: 21.63 against 24.6;
   - tree shrew pairs: equal to the median.

   Proposed: the median (`precomputed_age`), as in Gate 2. No Jorstad or HMBA pair is affected.
