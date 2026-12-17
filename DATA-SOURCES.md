# C5. Where the data are

From a search on 29 November 2026 (one search pass, listings only, nothing analysed). "Seen" means the listing or file header was opened. Sizes are as listed that day.

## Nematodes (hand-annotated electron microscopy, small counts)

| Data | Where | Files | Notes |
| --- | --- | --- | --- |
| C. elegans adult (N2U) and L4 (JSH), White et al. 1986 scoring | GitHub `zhenlab-ltri/NemaNode`, folder `src/server/populate-db/raw-data/connections/` | `white_1986_n2u.json` (285 kB), `white_1986_jsh.json` (272 kB), also `neurons.json`, `datasets.json` | Seen. GPL-3.0. Same layout as the Witvliet files. Ages 53.5 h and 40 h |
| C. elegans, eight animals of Witvliet et al. 2021 | Already on disk in C4 (`data/raw/witvliet-nature2021/`) | synapse list, NemaNode files, contact areas | The discovery animals. Exploratory only |
| Pristionchus pacificus, two adult heads (series 14 and 15), Cook et al. 2025 | GitHub `stevenjcook/cook_et_al_2025_pristionchus`, folder `input/data_extraction/synapse/` | `s14_syn_edges_05_24_24.csv` (59 kB), `s15_syn_edges_05_24_24.csv` (31 kB), per-synapse lists beside them | Seen. MIT. A second species with two animals of one age |
| C. elegans dauer, Yim et al. 2024 | GitHub `jabae/Yim-Choe-Bae-et_al-2024`, `General/source_files/` | `total_synapses_expanded_new.xlsx` (1.06 MB, one row per synapse), `network/LRDV_info.csv` | Seen. GPL-3.0. The ready connection matrix in the repository is an empty placeholder, so counts must be built from the synapse list |
| C. elegans adult hermaphrodite and male, Cook et al. 2019 | `www.wormwiring.org/si/` | `SI 5 Connectome adjacency matrices, corrected July 2020.xlsx` (4.2 MB) | Seen. Licence not stated |
| Brittin et al. 2021 contact areas for N2U and JSH | Zenodo 4383277 | `adjacency.tar.bz2` (0.9 MB), MySQL dumps (18 MB) | Seen. CC-BY-4.0. Needed only for the contact law |

## Fly larva (hand-traced)

| Data | Where | Files | Notes |
| --- | --- | --- | --- |
| First-instar whole brain, Winding et al. 2023 | GitHub `neurodata/bilateral-connectome`, `data/elife/` | `G_edgelist.txt` (2.5 MB: pre, post, weight), `meta_data.csv` (2.8 MB, with `pair`, `pair_id`, `hemisphere`) | Seen. Left-right partners were used to target proofreading. 75% of synaptic sites are attached |
| First and third instar nociceptive circuit, Gerhard et al. 2017 | GitHub `ceesem/Larva_development_structure_2017`, `Morphology_Data_Files/` | One JSON per neuron with synapse sites | Seen. MIT. Counts per pair must be assembled from connector IDs. Tens to hundreds of synapses per connection |

## Adult fly (automatic synapse detection)

| Data | Where | Files | Notes |
| --- | --- | --- | --- |
| FlyWire v783 | Zenodo 10676866 | `proofread_connections_783.feather` (852 MB) | Seen. CC-BY-4.0 |
| FlyWire cell types and sides | GitHub `flyconnectome/flywire_annotations` | `supplemental_files/Supplemental_file1_neuron_annotations.tsv` (32 MB) | Seen |
| Hemibrain v1.2.1 | `storage.googleapis.com/hemibrain/v1.2/exported-traced-adjacencies-v1.2.tar.gz` (46 MB) | | Seen (headers) |
| Male CNS v1.0 | Public bucket `flyem-male-cns`, `v1.0/connectome-data/flat-connectome/` | traced-only weights (508 MB), body annotations (14 MB) | Seen |

## Other animals

| Data | Where | Files | Notes |
| --- | --- | --- | --- |
| Platynereis three-day larva, Verasztó et al. | GitHub `JekelyLab/Platynereis_3D_connectome_2024`, `data/` | `full_connectome_adjacency_matrix.csv` (6 MB) | Seen. GPL-3.0. Sides are in the cell names |
| Ciona larva, Ryan et al. 2016 | Same repository, `source_data/Ryan_et_al_Ciona_matrix.txt` (58 kB) | | Seen. An animal known for left-right asymmetry |

## Not found or not reachable by a program

Supplementary files on nature.com and eLife pages (the dauer connection matrix, Winding's Data S1 and S2). Larval zebrafish, worm pharynx replicates and the male tail were not located.
