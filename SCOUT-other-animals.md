# C5. Which other animals could give a fair test? Scout note

Written on 29 November 2026 by a scout working alone for the hub. Nothing in this note compares the two copies of any connection in any animal. The only numbers computed on new animals are structural ones. They are counts of cells, of bilateral pairs and of couples whose two copies hold two or more synapses in total. No existing file of the study was changed.

Downloads are in `data/raw/_scout-2026-11-30/` (about 45 MB, one sub-folder per source, each file logged with its sha256 in `MANIFEST.tsv`). The folder `brittin2021-zenodo-db/databases/` was unpacked from the logged archive beside it. Scripts are in the session scratchpad, not in the study.

"Full text" below means the whole paper was read as text from Europe PMC or NCBI. "Abstract only" means only that.

## 1. Ranking

| Rank | Animal and stage | Source | Who or what counted the synapses | How copies are paired, and whether wiring was used | Rough size | What a fair test needs | Main risk | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | *Platynereis dumerilii*, 3-day larva, whole body (one animal) | Verasztó et al. 2025, eLife, doi 10.7554/eLife.97964 (full text). GitHub `JekelyLab/Platynereis_3D_connectome_2024`. Public CATMAID `catmaid.jekelylab.ex.ac.uk`, project 11 | By hand in CATMAID. Monoadic synapses, one pre and one post cell each | Left and right come from soma-position annotations (`left_side`, `right_side`, `segment_N`). The cell type is set by five criteria, and one of them is synaptic connectivity. So wiring entered typing, not the side label | 137 clean pairs present in the graph (one left and one right cell of a type in one segment). 311 couples with n of 2 or more, 113 with n of 5 or more | A frozen pair rule, a check that typing did not lean on the tested connections, a hypothesis that does not need the C. elegans newborn | Typing used connectivity for some types. 14% of presynaptic sites sit on unattached fragments, which pushes towards chance | **Fair, if the plan handles the typing risk** |
| 2 | *C. elegans* dauer, re-counted by the study's own joined machine count | Yim et al. 2024, Nat Commun, doi 10.1038/s41467-024-45943-3 (full text). BossDB `yim_choe_bae2023` | Authors' counts came from a trained network plus human proofreading. A re-count would use the study's own detector and joining rule | Names with a final L or R, set by anatomy and lineage. Not by wiring | Stage A had 251 and 441 couples. The public table has 2,813 active zones and 6,371 partner rows | A dated amendment, framed as a scoring test on an animal already used in stage A. Pixel size must be settled first | Not a new species. Same animal as stage A, so it tests the count, not the biology | **Fair as a scoring test. Adds no independent animal** |
| 3 | *C. elegans* N2U (adult) and JSH (L4), scored a second time by hand | Cook et al. 2019, Nature, doi 10.1038/s41586-019-1352-7 (full text, author manuscript). Per-synapse tables in Brittin et al. 2021, Zenodo 4383277 | By hand, by a second team, on the same micrographs White et al. scored | By name | Nerve ring chemical synapses in the dump, 4,096 (N2U) and 2,838 (JSH). Couples likely near stage A's 490 and 437 | A plan that treats it as a repeat of the scorer on spent animals | The same animals as stage A. Cook's weights in the published matrices are section sums, so counts must come from the per-synapse table | **Fair as a scorer test, not as new animals** |
| 4 | *C. elegans* adult male head, series N930 | Cook et al. 2019 (full text) | By hand | By name | Not counted. Per-synapse data not reached | Per-synapse counts. The published matrix (SI 5) gives section sums and is a composite of several series | "Synapses are missing" in N930 by the authors' own account. Data access | **Unclear** |
| 5 | *Platynereis*, two 3-day larvae, visual circuit only | Randel et al. 2015, eLife, doi 10.7554/eLife.08069 (full text). Zenodo 4994646 holds the first larva's data | By hand | Same cell names in both animals. Photoreceptors come several per side, so only one-per-side types pair cleanly | About 71 neurons per animal. Not counted | Two animals as the two copies, for unique types only | Very small. First larva partly traced | **Unclear, small** |
| 6 | *C. elegans* hermaphrodite tail, JSE | White et al. 1986, as held by NemaNode (`white_1986_jse.json`) | By hand | By name | 34 cells, 20 of them paired, **19 couples** with n of 2 or more | Nothing more. It is simply too small | Size | **Fair in kind, too small** |
| 7 | *Ciona intestinalis* larva | Ryan et al. 2016, eLife, doi 10.7554/eLife.16962 (full text) | By hand. Figures weight edges by "cumulative synaptic depth" in sections | Brain vesicle is left-right asymmetric by design. The motor ganglion has five motor neuron pairs and a few interneuron pairs | Tens of pairs at most | A count unit that is synapses, not depth | Real asymmetry and tiny size | **Unfair or too small** |
| 8 | Fly larva, nociceptive circuit, first and third instar | Gerhard et al. 2017, eLife (full text, study copy) | By hand in CATMAID | Interneurons "identified based on cell body location, neuropil entry point of the primary neurite and characteristic branching structures". The review procedure follows Schneider-Mizell et al. 2016, which uses network context | One segment, about a dozen interneuron types. Counts of tens to hundreds | Totals from 2 to 16 only | Proofreading may have used the other side. Strong connections swamp chance | **Unclear** |
| 9 | Fly, adult male right optic lobe, repeated columns | Nern et al. 2025, Nature, doi 10.1038/s41586-025-08746-0 (full text). Public bucket `gs://flyem-optic-lobe/v1.1/` | A trained detector with proofreading. Precision and recall are given only as a plot (Extended Data Fig. 1a, not read) | **Columns were assigned using the connections themselves** (see quote below). T4 cells were assigned to columns through Mi1 | 892 medulla columns, 15 column-assigned types. Flat connectome 153 MB, column table on GitHub | Connections that played no part in assigning columns, and totals from 2 to 16 | Circular for most columnar connections. Detector errors push to chance | **Unfair for the defining connections, unclear for the rest** |
| 10 | Fly, adult brain, left against right (FlyWire) | Dorkenwald et al. 2024 and Schlegel et al. 2024, Nature (full text, study copies) | A trained detector. Only 44.7% of postsynapses attached to proofread neurons | Typing co-clustered "both morphology and connectivity measures". Proofreading sometimes found missing branches "through left–right matching" | Very large | Pairs typed by morphology or lineage alone, and proofreading not guided by the other side | Circular pairing and side-guided proofreading. Missing synapses | **Unfair** |
| 11 | Fly, male CNS | Berg et al. 2025 preprint, doi 10.1101/2025.10.09.680999 | A trained detector | Not verified. Full text could not be fetched | Very large | As for FlyWire | Probably the same as FlyWire, not verified | **Unclear, not verified** |
| 12 | Fly larva, whole brain | Winding et al. 2023 | By hand | Pairs found by graph matching of the wiring | | | Circular (protocol section 7) | **Unfair** |
| 13 | Leech, one midbody ganglion | Pipkin et al. 2018, Front Neuroanat (full text). Ashaber et al. 2021, eLife (full text) | By hand on SBEM | Identified neurons by soma map and arbour shape | Partial. "Six pairs of dorsal motor neurons", and inputs onto one motor neuron (DE-3R) | A whole reconstructed ganglion | Far too partial. No public count table found | **Unclear, too partial** |
| 14 | *C. elegans* L1 and L2 motor circuit, five animals | Mulcahy et al. 2022, Curr Biol (abstract only, not open access). Images on BossDB `mulcahy2022/` | By hand (not verified) | Ventral cord motor neurons are mostly unpaired | Not counted | Synapse tables, which were not located | Few bilateral couples. May share animals with the discovery set | **Unclear** |

Some were not checked in depth. They are the *Pristionchus* pharynx (Bumbarger et al. 2013), larval zebrafish circuits, tardigrades and later annelid stages. None turned up with a public, hand-scored count table and bilateral identified neurons.

### The sentences the verdicts hinge on

- **Platynereis, typing.** "For classifying neurons into cell types, we used a combination of five morphological and connectivity criteria: (i) position of cell somata, (ii) the morphology of neurite projections ..., (iii) the ultrastructure of sensory specialisations ..., (iv) neuropeptide content ..., and (v) synaptic connectivity." Verasztó et al. 2025, doi 10.7554/eLife.97964, full text.
- **Platynereis, sides.** "Cells were also annotated according to the location of their soma in a certain body region ..., body side ('left_side', 'right_side'), segment ('segment_0' etc.)". Same source, read in the authors' manuscript file in the repository.
- **Platynereis, synapses.** "Synapses are monoadic, connecting one presynaptic neuron to one postsynaptic cell." And "The systematic review of all neurons belonging to a cell type was done by one or multiple reviewers until close to 100% was reached for every cell. ... Synapses were reviewed multiple times, from both the pre- and postsynaptic arbour." Same source.
- **Platynereis, completeness.** "Overall, 15.8% of all nodes, 14.4% of presynaptic, and 19.3% of postsynaptic sites are on fragments and not assigned to a cell with a soma." Same source.
- **Fly optic lobe, columns.** "First, we manually assigned medulla coordinates to individual cells of 11 types using presynapses and postsynapses of the following connections: L1–Mi1, L2–Tm1, L3–Mi9, L4–Tm2, L5–Mi4 and L3–Tm20." And "Lobula-plate columns were built by assigning sets of T4 neurons to each Mi1 neuron." Nern et al. 2025, full text.
- **FlyWire, typing.** "This combined both morphology and connectivity measures, was carried out separately for each hemilineage". Schlegel et al. 2024, full text.
- **FlyWire, proofreading.** "In some but not all cases, we were able to bridge those gaps and find the missing branch through left–right matching." Schlegel et al. 2024, full text.
- **Cook 2019, weights.** "We obtained weights by adding together the sizes of the often multiple-synaptic connections. ... by counting the number of sections traversed by the synaptic structure." Cook et al. 2019, full text.
- **Cook 2019, composite animals.** "As none of the EM series cover an entire single animal, to generate whole-animal connectomes, data from different reconstruction series were combined and the remaining gaps were filled by extrapolating known connectivity across repetitive regions". Same source.
- **Cook 2019, the male head.** "This is probably due to the less complete nature of the N930 reconstruction—synapses are missing". Same source.
- **Dauer, data.** "The EM image data, volumetric cell segmentation of dauer have been deposited in BossDB and can be downloaded and viewed at https://bossdb.org/project/yim_choe_bae2023 (10.60533/BOSS-2023-RTPH)." Yim et al. 2024, full text.
- **Dauer, scoring.** "To ensure high accuracy, the detected synapses were proofread by human experts". And "we applied connected components with connectivity of 26. The errors in resulting reconstructions were corrected manually." Same source.

### A prior-work point the novelty note missed

Cook et al. 2019 already modelled left-right differences against connection strength in N2U. "We compared the connectivity of left-right homologues onto cell classes that themselves consist of left-right homologues and derived a function for variance as a function of expectation. ... we apply the LOESS procedure ... to smooth the values (X — Y)2 against 0.5(X + Y)." (full text, Methods and Extended Data Fig. 11). Their weights are section sums and they make no comparison with binomial or Poisson chance. It is still the closest published analysis to the measure of this study, and `NOVELTY.md` does not list it. It should be read and cited before any claim of novelty.

Two other recent papers were checked by abstract and found not to test counts against chance. They are Kim et al. 2026, Eur J Neurosci, doi 10.1111/ejn.70629 (bilateral pairs and network roles, presence-based), and Wernet and Silies 2026, BioEssays, doi 10.1002/bies.70122 (a review of variable wiring across fly columns). Searches of Zenodo and GitHub found no deposit that tests counts against chance.

## 2. The top two in detail

### 2.1 Platynereis larva

**Files.**
- `data/raw/_scout-2026-11-30/platynereis-annotations/full_connectome_graph.gexf`. A skeleton-ID-keyed directed graph with integer weights, 2,675 nodes, 14,066 edges and 26,881 synapses. It is the graph the authors built in `code/connectome_from_CATMAID.R` (nodes with strength above 3, largest component).
- `.../with_soma_all_annot.txt`. One row per skeleton and annotation. It holds `left_side` or `right_side`, `segment_0` to `segment_3`, `episphere`, `pygidium`, `celltypeN`, `immature neuron` and more, for 9,162 skeletons.
- `.../neuronal_celltypes_table.csv`. Cell type name, CATMAID annotation and the list of skeleton IDs per type (318 rows, neuronal and non-neuronal).
- Already on disk: `data/raw/platynereis-veraszto2024/full_connectome_adjacency_matrix.csv` (1,720 names, 19,991 synapses), `Supplementary_File1.csv` and `neuron_names.txt`.
- For per-synapse detail, the public CATMAID answers anonymous GET requests. `/{pid}/skeletons/{skid}/compact-detail?with_connectors=true&with_annotations=true` returned connectors and annotations for project 11 ("version 2022 for publication"). Project 30 ("April 2024") returned nodes but no connectors. Calls that need POST were refused without a session.

**How a loader maps cells to left and right.** Key everything by skeleton ID, not by name. For each cell type, group its skeletons by segment annotation. Keep a group only if it holds exactly one `left_side` cell and one `right_side` cell. That gives 178 clean pairs in the annotation table and 137 with both cells in the graph. Groups with several cells per side (145 type-segment groups) cannot be paired without matching, so they are dropped. A couple is the edge from left cell i to left or right cell j and the edge from i's partner to j's partner, with no shared cell, as in protocol section 4. Cluster by presynaptic cell type.

**Two traps found while scouting.**
- `neuron_names.txt` does not follow the node order of the graph file. Four skeletons from the type table mapped to wrong names in a spot check. Do not join names to the graph by position.
- In the name-based matrix, many names carry a number on each side (`SNaant_1l` and `SNaant_1r`). Nothing says the numbers were chosen to correspond across sides. A name-based loader found 221 "pairs", about 80 more than the annotation rule, mostly from such numbered names.

**What must be fixed in a plan before the data are analysed.**
1. **The hypothesis.** The newborn's connections are a C. elegans idea and have no counterpart here. The natural test is "all couples with n of 2 or more are more regular than chance", with the prediction stated beforehand. For reference only, the hand-scored C. elegans adults gave 0.68 for all couples and the Pristionchus adults about 1.0. Size classes, fixed in advance, would stand in for the strong-against-weak contrast.
2. **The typing risk.** Decide beforehand how to protect against cell types that were defined partly by connectivity. Two options are cheap. One is a sensitivity analysis restricted to types first published in earlier papers (the `reference` column of Supplementary File 1 marks 105 types as new in this study). The other is to drop couples whose connection is named as a main partner of the type in Supplementary File 1. Both rules must be fixed before any split is seen.
3. **The data snapshot.** Choose between the graph file, the adjacency matrix and a fresh pull from CATMAID project 11, and pin it by sha256. The three differ in which cells they include.
4. **Exclusions.** Cells annotated `immature neuron`. Midline or asymmetric types (the paper names SN_YF5cil and pygPBunp). Couples that share a cell.
5. **The count unit.** Check, before any split, that one connector stands for one synapse and not one per section. A pooled look at the spacing of same-pair connectors along z settles it without comparing sides.
6. **Completeness.** Report the first-copy share flag of protocol secondary 9. State that unattached fragments carry 14% of presynaptic sites and push the measure towards 1.
7. **Power.** Rerun the protocol's simulations on the real totals and clusters (about 311 couples). Stage A's figure for about 290 couples was 98% at a true 0.6 and 64% at 0.75.
8. **Threat wording.** The authors reviewed each cell type as a whole and reported left-right correlations (r = 0.76 for the mushroom body). The annotator-guide threat of protocol section 7 applies here as it does to hand-scored worms. The evenness secondary carries over unchanged.

**Work.** About one to two hours of our work for the loader, the structural gate, the coin-flip dry run and the amendment text, then a fresh review. Computation takes seconds. A per-synapse pull from CATMAID would add roughly 1,700 small requests, which at a polite rate is under an hour of waiting.

### 2.2 The dauer, re-counted from the public volumes

**Files.** All on the public bucket `https://bossdb-open-data.s3.amazonaws.com/yim_choe_bae2023/` (the same content also sits under `yim_choe_bae2024/`). Neuroglancer precomputed format.
- `dauer1_364/em/em/` is the image, uint8, mips from `1_1_50` to `32_32_50`, 9800 × 9792 × 364 voxels at mip 0.
- `dauer1_364/seg_oct22/` is the neuron segmentation, uint16, same grid.
- `dauer1_364/syn_seg_v8/` is the authors' proofread active-zone segmentation, uint16, from mip `2_2_50`.
- `dauerconnectome_segmentation_key.xlsx` maps 240 neuron names to segment IDs (downloaded).
- `dauerconnectome_synapse_info.csv` holds one row per partner with `syn_id`, `pre_neuron`, `post_neuron`, segment IDs, x, y, z and size. It has 6,371 rows and 2,813 active zones (downloaded). Each active zone is a 3D object, so this list is already "joined", unlike the detector output that failed in Amendment 1.

**Loader.** Names have a final L or R, as in stage A. The same name-to-class table applies. Partners for a machine count should come from the authors' neuron segmentation, using the same assignment rule as Amendment 2, not from the authors' diffusion simulation.

**What must be fixed first.**
1. **Pixel size.** The precomputed `info` labels mip 0 as 1 × 1 × 50 nm. The paper says the network took input "in 2 ×2 nm2 resolution". Settle which is true before choosing the mip that matches the detector's scale. The study's Witvliet runs worked at about 1.5 to 2 nm.
2. **Status of the animal.** It was used in stage A with the authors' counts. A re-count is a test of the scoring, like Amendment 2's U2, and needs its own dated amendment and prediction.
3. **Detector transfer.** The dauer is TEM with 50 nm sections. Pilot recall and precision of the detector against the authors' `syn_seg_v8` on a held-out block before the full run.
4. **A useful by-product.** Compare row counts and couple totals of the BossDB table with the GitHub workbook that stage A used, without splitting by side.

**Work.** About two to three hours of our work, reusing the Modal pipeline, plus the download and run. Mip 1 of the image is about 8.7 GB uncompressed and mip 0 about 35 GB. A sampled image chunk compressed only from 262 kB to 230 kB, so expect close to those sizes. The Modal cost would be small next to the 5.98 dollars of the six earlier animals, but it is money, so it needs the owner's word.

### Third, cheaper still: the second hand-scoring of N2U and JSH

The Cook et al. 2019 re-scoring is now on disk as MySQL dumps (`brittin2021-zenodo-db/databases/`). Table `synapsecombined` has one row per synapse with `pre`, the list of `post` cells, the number of `sections` and a region code (`NR` for nerve ring). Table `synrecord` carries a certain or uncertain flag per mark (204 uncertain of 21,199 in N2U). NemaNode's N2U and JSH are White's original scoring, as Witvliet et al. 2021 state ("The original adult hermaphrodite brain connectome annotated by White et al. was taken from wormatlas.org (dataset N2U)", study copy, full text). So the same two animals have been scored twice by hand by two teams. This would measure how much of a count belongs to the scorer. It adds no new animal. The N2U images and a segmentation are also public (BossDB `white1986/n2u/`, and Zenodo 4383277 as TrakEM2 projects of about 9.7 GB for N2U and 7.2 GB for JSH), so a machine count of a White animal is possible in principle.

## 3. The dauer answer

**Yes.** The images, the neuron segmentation and the authors' active-zone segmentation are all public without sign-in.

- Project page https://bossdb.org/project/yim_choe_bae2023, DOI 10.60533/BOSS-2023-RTPH.
- Bucket path `s3://bossdb-open-data/yim_choe_bae2023/dauer1_364/` with layers `em/em`, `seg_oct22` and `syn_seg_v8`. HTTP access works at `https://bossdb-open-data.s3.amazonaws.com/yim_choe_bae2023/...`.
- Grid 9800 × 9792 × 364 at mip 0. 364 sections of 50 nm. In-plane size is labelled 1 nm in the `info` file and given as 2 nm in the paper, to be settled.
- Sizes, uncompressed equivalents. Image about 35 GB at mip 0, 8.7 GB at mip 1, 2.2 GB at mip 2. Neuron segmentation (uint16) about twice that per mip. The on-bucket size of the segmentation was not measured.
- A mitochondria segmentation is also public at `bae2024/dauer1/`.
- Code. https://github.com/jabae/Yim-Choe-Bae-et_al-2024 (Zenodo 10.5281/zenodo.10516067) and the detector https://github.com/jabae/Cnapse (Zenodo 10.5281/zenodo.10516075), the same detector the study already used.

## 4. What could not be checked, and why

- **Cook et al. 2019 supplementary files and the male per-synapse data.** `www.wormwiring.org/si/` returned 403 to an automated request today, and the home page is built by script. Not worked round. The male (N930, N2Y) per-synapse databases are not in the Zenodo deposit, which covers N2U and JSH only. Needs the owner's browser or a request to the authors.
- **Male CNS typing and pairing.** Europe PMC returned no file for the preprint. Not verified.
- **Detector precision and recall** for the optic lobe (Extended Data Fig. 1a) and the dauer (Supplementary Fig. 1). Both are given only in figures, which were not read.
- **Units of the Ciona matrix** in the Jékely repository (`source_data/Ryan_et_al_Ciona_matrix.txt`). The paper's figures use cumulative synaptic depth. Not opened.
- **Mulcahy et al. 2022.** Not open access, so only the abstract. Whether its synapse tables are public, and whether its animals overlap the discovery set, is unknown.
- **The Platynereis count unit** (one connector per synapse). Stated as CATMAID practice and implied by "Each single synapse was assigned a weight of one", but not checked on connector positions.
- **Which CATMAID project matches the published graph.** Project 11 serves connectors anonymously. Whether its state equals the graph file in the repository was not tested.
- **The dauer pixel size**, as above.
- Searches of Zenodo, GitHub, Europe PMC and the BossDB bucket list were done. Larval zebrafish, tardigrades and the Pristionchus pharynx were not searched in depth.
