# Left and right copies of nerve-ring connections in normally developing *C. elegans* carry more similar synapse numbers than binomial chance

Code, frozen protocols, freeze records and results for the paper of the same title by Richard Jeevash (independent researcher, jeevash@richardjeevash.com). The paper is in `paper/` and at https://richardjeevash.com/research-left-right-copies.html. Release v1.1, with its attachments, is archived at Zenodo as doi:10.5281/zenodo.25538087. It carries version 9 of the paper. Code, frozen records and results are those of release v1.0 (doi:10.5281/zenodo.25366083).

The study takes the left and right copies of the same connection in one animal and asks whether their synapse numbers are more alike than chance at a shared rate would make them. The measure is a dispersion that reads 1 at chance and lower when the two sides are more alike.

## What the study found

1. **Where the question came from (exploratory).** In eight C. elegans nerve rings from birth to adult (Witvliet et al. 2021), the connections present at birth looked more regular than chance and the later ones looser. These animals produced the hypotheses and test nothing.
2. **Stage A (prospective).** Partly supported. The newborn's connections are more regular than chance in the two animals scored by hand by White et al. 1986, at 0.63 (0.51 to 0.78). They are at chance in two Pristionchus pacificus adults (0.94) and in the dauer (0.99).
3. **Amendment 1 (prospective).** One animal scored again by a published synapse detector that never sees cell names or sides gave 0.93 (0.66 to 1.16), not told apart from chance.
4. **Why it failed (post hoc).** The detector's count cut each synapse that runs through several sections into pieces. With the pieces joined the same animal gives 0.67 (0.51 to 0.83).
5. **Amendment 2 (prospective).** Joined machine synapses in four further animals give 0.66 (0.58 to 0.75), more regular than chance. The count as first cut gives 1.02 (0.86 to 1.17), as the amendment expected before the test. The hand marks that the detector confirms give 0.56 (0.48 to 0.64).
6. **Amendment 5 (prospective).** Among the newborn's connections present on both sides, the count follows the study's own measure of contact in part, with a slope of 0.33 (0.23 to 0.42). The prediction that it follows by less than half was not shown, because the upper end of 0.420 lies just above the bar of 0.409. An equal split fits better than a split by contact, so contact does not explain why the two sides match.
7. **Amendment 6 (prospective).** In the three-day larva of the marine worm Platynereis the two sides differ more than chance, at 2.85 (1.76 to 4.05). Single cells differ a great deal between the sides in those tables, which uneven tracing would give, so this does not show that the regularity is absent there.
8. **The dauer (post hoc).** Its published synapses are whole, so the cutting problem of Amendment 1 does not explain its chance-level reading. It stays unexplained.
9. **Further looks (exploratory and post hoc).** Contact and synapse positions in one animal, gene scores against tightness on half of the neuron types, and a floor of tightness against strength. None of these was taken to a test.
10. **Where it stands.** One fact in one species, checked by hand in two teams and by machine. It has not carried over to a second nematode or to an annelid, and why it happens is still open.

`REPORT.md` gives every number with its label, and `HISTORY.md` gives the dated sequence of freezes, tests and reviews.

## Layout

| Path | Contents |
| --- | --- |
| `PROTOCOL.md`, `AMENDMENTS.md` (Amendment 1), `AMENDMENT-*.md` | The frozen plans. `AMENDMENT-3.md` was withdrawn after its review and never frozen or run. For Amendments 5 and 6 the plan in force is `AMENDMENT-5.md` and `AMENDMENT-6.md`, and the drafts are kept |
| `REVIEW-*.md`, `reviews/` | The reviews of each plan and the scripts and outputs the reviewers ran |
| `frozen_*.json`, `FROZEN.md` | The freeze records. Each lists the SHA-256 of every file frozen before a test. `FROZEN.md` also gives the digests of the test outputs as they came back |
| `REPORT.md` | The study's report, written by `code/make_report.py` from the saved outputs |
| `NOVELTY.md`, `NOVELTY-additions.md`, `DATA-SOURCES.md`, `NOTE-*.md`, `SCOUT-other-animals.md` | Prior work as frozen and as added later, where the data are, and notes on the exploratory looks |
| `code/` | The measure and loaders (`c5/`, `c5x/`, `p5/`, `g5/`), the test, gate, calibration and analysis scripts, `make_report.py`, `fetch_data.py` and `tools/` |
| `results/` | Every saved output the report reads |
| `data/` | Lists of the third-party inputs and of the study's own derived data, not the data |
| `paper/` | The paper (`manuscript.md`, `manuscript.pdf`), its number check (`check_numbers.py`, `NUMBERS-CHECK.txt`) and its PDF build |
| `REDACTIONS.md` | Every file that differs from the study's own copy, and why |
| `requirements.txt`, `requirements-lock.txt` | The packages pinned at the first freeze, and the full environment of the runs |

**Results by folder.**

| Folder | Label | Made by |
| --- | --- | --- |
| `results/*.json` | Controls before the freeze, and the stage A test | `simulate_controls.py`, `gates.py`, `structure_gate.py`, `dry_run.py`, `discovery_core.py`, `explore_core.py`, `run_stage.py` |
| `results/machine/` | Amendment 1, prospective | `machine_calibrate.py`, `machine_test.py` |
| `results/machine2/` | Amendment 2, prospective | `x_calibrate.py`, `x_calibrate_units.py`, `x_level_check.py`, `x_test.py` |
| `results/posthoc/` | Post hoc | `posthoc_*.py`, `dev_units_dataset6.py`, `pilot_detector.py` |
| `results/contact/` | Dry runs of the withdrawn Amendment 3 | `k_test.py` |
| `results/contact2/` | Amendment 5, prospective, with its gates and rehearsals | `cm_measure.py`, `c_gates.py`, `c_test.py` |
| `results/platynereis/` | Amendment 6, prospective, with its gates, rehearsals and one post hoc check | `p_gates.py`, `p_test.py`, `posthoc_platy_cell_completeness.py` |
| `results/genes/` | Exploratory | `g_dev_*.py` |
| `results/exploratory/` | Exploratory | `explore_contact_dataset6*.py`, `contact_measure_*.py`, `slot_*.py` |

Files named `*_draft1.py` and `*_draft2.py`, and the folders `v2/` and `v3/`, are earlier versions kept because the freeze records list them. Each script states its label, question and output in its header.

## Requirements

- Python 3.11 with the packages in `requirements-lock.txt`.
- About 113 MB of third-party downloads for the tests that run on a laptop, and the 0.5 GB attachment of detector outputs for the machine-count tests.
- A few GB of memory. The stage A, Amendment 5 and Amendment 6 tests take seconds to minutes. The machine-count tests of Amendments 1 and 2 took about one hour each on a laptop.

## Reproducing

**Set up.**

```bash
python3.11 -m venv .venv && . .venv/bin/activate
pip install -r requirements-lock.txt
```

**Check the repository against the freeze records.** Every pinned file is reported as matching, as a listed redaction, or as data still to fetch or unpack.

```bash
python code/tools/verify_release.py
```

**Write the report again from the saved outputs.** The script overwrites `REPORT.md`, which should then be unchanged.

```bash
python code/make_report.py && git diff --exit-code REPORT.md
```

**Fetch the third-party inputs** and check their digests.

```bash
python code/fetch_data.py
```

**Run a prospective test again.** Each test script refuses to run unless every file in its freeze record has its frozen digest. A few records list files that are redacted here or not released (`REDACTIONS.md`). So `replay_test.py` runs the unchanged test code in a copy of the repository, with the script's own check replaced by `verify_release.py`, and compares the new output with the published one.

```bash
python code/tools/replay_test.py stageA        # stage A, seconds
python code/tools/replay_test.py amendment5    # contact, seconds after loading
python code/tools/replay_test.py amendment6    # Platynereis, seconds after loading
```

For Amendments 1 and 2, first unpack the attachment `detector-outputs.tar.zst` at the top of the repository (see below), then run `replay_test.py amendment1` or `amendment2`. Each takes about an hour.

**Check the paper's numbers.** `paper/check_numbers.py` traces every number in the manuscript to a saved output, and `paper/NUMBERS-CHECK.txt` is the record of its last run. One entry reads the study's reading note on Durbin's thesis, which is not released, and the script marks that entry when the note is absent.

```bash
python paper/check_numbers.py
```

**Post hoc and exploratory scripts** run directly, for example `python code/posthoc_floor_v2.py`. Some refuse to overwrite an existing output, so run them in a copy of the repository.

## What cannot be run from this repository alone

- **The synapse detector.** `code/x_detect_modal.py` and `code/modal_detect.py` ran the published detector Cnapse (Bae 2022) on rented cloud GPUs, reading image volumes from the public BossDB bucket. Re-running it needs a GPU account, the detector's code at commit `ddccfea` of `github.com/jabae/Cnapse` with its `detectEM` submodule at commit `6dad145`, and several GB of images. Its outputs are deposited instead (`data/DERIVED.md`).
- **The contact measure.** `code/cm_measure.py` reads the segmentation volumes from the same bucket. Its outputs (`results/contact2/measure_*.npz`) are in this repository.
- **Two analyses that read an earlier study.** `code/gates.py` and the gene looks (`code/g5/`, `code/g_dev_*.py`, `code/w_test.py`) read files of the earlier study C4 from a folder beside this one. They cannot run here, and their outputs are given as saved.

## Release files and the data deposit

The GitHub release v1.1 has these attachments, the same files as in release v1.0. The release and these attachments are also archived at Zenodo (doi:10.5281/zenodo.25538087).

| File | Contents |
| --- | --- |
| `detector-outputs.tar.zst` | The detector's output for six animals, 147 files listed in `frozen_amendment2.json`. Unpacks into `data/machine/` and `data/machine2/` |
| `frozen-records.tar.zst` | The protocol, the amendments, the reviews and the freeze records, as in this repository, with a short README |
| `SHA256SUMS` | Checksums of the archives |

```bash
sha256sum -c SHA256SUMS                    # in the folder with the downloaded attachments
tar --zstd -xf detector-outputs.tar.zst    # at the top of the repository
python code/tools/verify_release.py --data # every pinned file, data included
```

## Verifying digests

- `sha256sum -c SHA256SUMS` at the top of the repository checks every file here.
- `python code/tools/verify_release.py` checks every file against the freeze records and lists what it cannot see yet.
- `python code/fetch_data.py --check` checks the third-party inputs against `data/MANIFEST-sources.tsv`.

## Data and licences

- **Code.** MIT licence (`LICENSE`).
- **The study's own documents and outputs** (protocols, reviews, notes, results and the deposited detector outputs). CC BY 4.0.
- **Third-party data** are not redistributed here. They keep their own terms, listed per source in `data/README.md`. The Witvliet et al. repository states no licence. Please cite the data papers when you use them.

## Use of language-model assistants

Language-model assistants were used in writing the code and documents of this study, and the reviews of each plan were written by separate assistant sessions under the rules stated in them. The author is responsible for the content.

**Words used in the frozen documents.** The plans, reviews and notes are released as they were frozen, so they keep their working vocabulary. "The hub" is the coordinating assistant session. "A helper", "the builder" and "a reviewer" are separate assistant sessions. "The owner" is the author.

## Citation

Please cite the paper (https://richardjeevash.com/research-left-right-copies.html) and, for the code, this repository or its Zenodo archive (doi:10.5281/zenodo.25538087). `CITATION.cff` has the details.
