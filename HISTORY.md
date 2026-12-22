# History of the study

A short dated record of the freezes, tests and reviews, written from `FROZEN.md` for this release. Times are given as they stand in the freeze records. The full working log of the study is not part of the release. Where a released file points to it (`DECISIONS.md`), this page and `FROZEN.md` give the sequence.

## 29 November 2026

- **Exploratory look.** Eight worm nerve rings from birth to adult (Witvliet et al. 2021) were compared with chance. These animals produced the hypotheses and are not used to test them.
- **Protocol, first draft.** Failed an independent review (`REVIEW-before-freeze.md`, first pass). The faults were answered in `REVIEW-answers.md`.
- **Protocol, second draft.** Passed the second pass of the review. Frozen at 13:25:17 with 50 files (`frozen_digests.json`).
- **Stage A test (prospective).** Ran once at 13:25:37 (`results/stage_A.json`).
- **Post hoc size balance.** Question written before it ran (`code/posthoc_size_balance.py`).
- **Amendment 1 (prospective for the machine counts).** One hand-scored animal scored again by a published synapse detector. Frozen at 15:33:55 with 39 files (`frozen_amendment1.json`). The test ran once and wrote its output at 16:41:05 (`results/machine/test.json`).
- **Post hoc on that animal.** Why the machine count failed, and a count with joined pieces (`results/posthoc/`).
- **Amendment 2 (prospective for the machine counts).** Five further animals scored by the detector. Frozen at 19:31:35 with 197 files (`frozen_amendment2_run1.json`).
- **First run of Amendment 2 stopped.** It stopped with a programming error at its last stage. No result was written, printed or seen.
- **Amendment 2, second freeze.** One lookup corrected under `AMENDMENT-2-NOTE-1.md`, checked by `code/tools/check_note1_correction.py`. Frozen again at 21:15:59 with 202 files (`frozen_amendment2.json`). The second run wrote its output at 22:36 (`results/machine2/test.json`). It is the only run that gives a result.
- **Amendment 3.** A plan to relate counts to contact with the authors' contact tables. Its review failed it (`REVIEW-amendment-3.md`). Withdrawn, never frozen and never run. Kept for the record (`AMENDMENT-3.md`).
- **Exploratory and post hoc looks of the evening.** The study's own contact measure on Dataset 6 (`NOTE-own-contact-measure.md`), a survey of other animals (`SCOUT-other-animals.md`), the dauer's published synapses (`results/posthoc/dauer_units.json`) and genes against tightness on the development half of the neuron types (`results/genes/`).

## 30 November 2026

- **Amendment 6 (prospective).** A second kind of animal, the three-day larva of Platynereis. Draft 1 failed its review (`REVIEW-amendment-6.md`). Draft 2 passed a second review with fixes (`REVIEW-amendment-6-second-pass.md`). Frozen at 01:19:27 with 433 files (`frozen_amendment6.json`). The test ran once straight after (`results/platynereis/test.json`).
- **Amendment 5 (prospective).** Count against the study's own measure of contact in five animals. Draft 2 passed its review with fixes (`REVIEW-amendment-5.md`). Frozen at 01:33:42 with 120 files (`frozen_amendment5.json`). The test ran once straight after (`results/contact2/test.json`).
- **Post hoc and exploratory looks of the morning.** Cell completeness in Platynereis (`results/platynereis/posthoc/`), synapse positions in Dataset 6 (`NOTE-slots-dataset6.md`) and a floor of tightness against strength (`results/posthoc/floor.json`, corrected in `floor_v2.json`).

## The two declared departures from a plan

- **The re-run of Amendment 2.** The first run stopped with an error before any value existed. The correction is one lookup in `code/c5x/found.py`, recorded in `AMENDMENT-2-NOTE-1.md`. Both freeze records are kept (`frozen_amendment2_run1.json` and `frozen_amendment2.json`), and they differ in that one file and five added records.
- **Two tests added to Amendment 2.** The plan for the five further animals was written while the test of Amendment 1 was running. F2 and U2 were added after that result and before any left and right split of a new animal was computed. `AMENDMENT-2.md` marks them as added.

## 22 December 2026

- **Paper version 9, release v1.1.** Corrections of wording and missing method details after a fresh reading of version 7 and version 8. No result, test or verdict changed. The main ones follow.
  - The paper had said that cutting synapses into pieces pushes any count towards chance. It raises the dispersion.
  - What counts as a synapse is now defined, and the image and grid sizes of each animal are given.
  - The abstract and section 2.5 say more plainly what weakens the machine count and how near the contact prediction came.
  - Tables 1 and B1 have intervals.

## Found while preparing this release

- **`NOVELTY.md`.** An addition made after its freeze (Cook et al. 2019 as the closest earlier analysis) was moved to its own file, `NOVELTY-additions.md`, on 30 November 2026. `NOVELTY.md` is again byte-identical to its frozen version.
- **`code/make_report.py`.** It has a digest in `FROZEN.md` from its first version. It was extended as later results came in. `REDACTIONS.md` lists it, and `code/tools/verify_release.py` reports it.
