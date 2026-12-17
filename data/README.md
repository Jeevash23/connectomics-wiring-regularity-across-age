# Data

This folder holds the lists of the study's inputs, not the inputs themselves.

## Third-party data

The study read public data from seven sources. None of it is redistributed here, because some of it carries no licence and the rest is better taken from its authors. `MANIFEST-sources.tsv` lists every file with its path in this repository, its size, its SHA-256, its source, the pinned version and the licence the source states. `../code/fetch_data.py` downloads them and checks every digest.

```bash
python code/fetch_data.py            # about 113 MB, 400 files
python code/fetch_data.py --check    # what is present and correct, without downloading
```

| Source | What | Files | Version | Licence stated by the source |
| --- | --- | --- | --- | --- |
| Witvliet et al. 2021, GitHub `dwitvliet/nature2021` | Synapse lists, NemaNode tables and contact tables of eight C. elegans nerve rings | 23 | commit `0646af9` | none stated |
| White et al. 1986 via NemaNode, GitHub `zhenlab-ltri/NemaNode` | N2U and JSH connection tables, cell list | 6 | commit `6b7ca03` | GPL-3.0 |
| Cook et al. 2025, GitHub `stevenjcook/cook_et_al_2025_pristionchus` | Two Pristionchus pacificus heads | 5 | commit `379361a` | MIT |
| Yim et al. 2024, GitHub `jabae/Yim-Choe-Bae-et_al-2024` | The C. elegans dauer's synapse list and cell tables | 3 | commit `059206c` | GPL-3.0 |
| Yim et al. 2024, BossDB open-data bucket `yim_choe_bae2023` | The dauer's table of active zones and segmentation key | 3 | not versioned | not stated with the objects |
| Verasztó et al. 2025, GitHub `JekelyLab/Platynereis_3D_connectome_2024` | Platynereis connectome, cell names and annotations | 9 | commit `ab75029` | GPL-3.0 |
| Verasztó et al. 2025, the authors' CATMAID server | Per-synapse records of 346 Platynereis neurons | 346 | live database, not versioned | not stated |
| Winding et al. 2023, GitHub `neurodata/bilateral-connectome` | First-instar fly larva (fetched, never analysed) | 2 | commit `0ff9bbe` | not recognised by GitHub |
| Brittin et al. 2021, Zenodo record 4383277 | Contact databases (fetched, not used in a reported number) | 2 | doi:10.5281/zenodo.4383277 | CC-BY-4.0 |
| Bae 2022, Cnapse, GitHub `jabae/Cnapse` | Weights of the synapse detector | 1 | commit `ddccfea` | MIT |

Each GitHub commit is the head of its repository on 30 November 2026, and each predates the fetches of 29 and 30 November 2026. One file was fetched again at its pinned commit on 30 November 2026 and matched its digest.

**Unversioned sources.** The CATMAID server and the BossDB bucket have no version to pin. If a record there has changed since 30 November 2026, its digest will not match, and `fetch_data.py` will not keep it. The Amendment 6 test reads the CATMAID records, so it can be checked only while they stay as they were.

**The original fetch lists.** `raw/MANIFEST.tsv`, `raw/_scout-2026-11-30/MANIFEST.tsv` and `raw/_scout-2026-11-30/platynereis-catmaid-connectors/MANIFEST-catmaid.tsv` are the study's own fetch logs, kept because the loaders check files against them. Their addresses point at each repository's head. `MANIFEST-sources.tsv` gives the same files at pinned commits.

## Image volumes

The detector and the study's contact measure read the electron-microscopy images and segmentations of the Witvliet animals from the public BossDB bucket `witvliet2020` at run time (`code/c5x/animals.py`). They are not listed file by file. Re-running the detector needs a GPU and fetches several gigabytes of images.

## Data made by the study

The detector outputs and the measured contact are listed in `DERIVED.md`.
