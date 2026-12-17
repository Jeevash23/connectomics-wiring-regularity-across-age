# C5. Amendment 2. The machine scoring repeated on five more hand-scored worms (29 November 2026)

A dated addition to `PROTOCOL.md` and to Amendment 1 (`AMENDMENTS.md`). Nothing in the protocol, in Amendment 1 or in any result is altered. This amendment is kept in its own file so that `AMENDMENTS.md` stays byte for byte as it was frozen.

**Why.** Amendment 1 scores one hand-scored worm again by machine. It says before its test that one animal gives roughly even odds of a verdict even if the regularity is real, because the detector finds about half the synapses. Five more of the eight discovery animals have public images, a public cell segmentation and a public volume of hand marks. Pooling them should cut the spread under chance to less than half.

**When this was written.** The design below, the code and the gates were written on 29 November between 15:40 and 16:00, while the test of Amendment 1 was still running and before its result existed. The digest of this file at that point is in `DECISIONS.md`. Whatever Amendment 1 shows, this repeat is the next step. If it reaches a verdict, the repeat checks it on other animals. If it is undecided, the repeat supplies the missing power.

**Status of the animals.** All five are discovery animals for the hand counts, like Dataset 6. Their machine counts have never been made. This is a prospective test of one question, whether the regularity survives a change of scorer. It adds no new independent animal and no new team.

## What is done

1. **Animals.** Witvliet Datasets 2, 3, 4, 5 and 8 (ages 5, 8, 16, 23 and 50 hours). Their hand counts give 0.39, 0.45, 0.51, 0.49 and 0.58 for the newborn's connections (`results/discovery_core.json`). Dataset 1 is left out because it defines the newborn's connections, so its own couples are chosen for having a synapse. Dataset 7 has no public volume of hand marks. Dataset 6 is Amendment 1.
2. **Block.** For each animal, the smallest set of whole storage chunks that holds every hand-marked synapse (`code/c5x/animals.py`). The places of the marks were read from the coarsest copy of the hand-mark volume. No count of any connection was made for this.
3. **Detector.** The same network and weights as Amendment 1, with no retraining (`code/x_detect_modal.py`). Images stored at 2 nm are used as they are. Images of Dataset 2, stored at 1.28 nm, are resampled to 2 nm. The script differs from the frozen `code/modal_detect.py` only in allowing a rectangular block and in skipping the resampling at 2 nm.
4. **Steps 4 to 8 of Amendment 1, unchanged in kind** (`code/x_calibrate.py`, `code/c5x/vol.py`). Sizes and distances are fixed in physical units and converted to each animal's grid. The minimum sizes are those of 15, 40 and 80 voxels on the grid of Dataset 6. The distances are those of 6, 10 and 16 voxels on that grid. Each animal's threshold, minimum size and partner rule are chosen by agreement with its own hand marks on the first half of its sections, by the rule of Amendment 1.
5. **The code was checked against Amendment 1 before any new animal was touched.** `code/x_calibrate.py` reproduces every value of `results/machine/calibration.json` for Dataset 6. `code/x_test.py` with scrambled splits reproduces every count of the frozen code's dry run (connections, synapses and couples in all five kinds of counts).
6. **Nothing in steps 2 to 5 looks at left against right.** The calibration makes no couples and computes no dispersion.

## Gates for each animal, fixed before any calibration of a new animal

An animal is used only if all four hold. The values come from the second half of its sections, which play no part in choosing its settings, and from its cell names.

| Gate | At least | Dataset 6 had |
| --- | --- | --- |
| Mean purity of a cell name | 0.95 | 1.00 |
| Share of hand-marked synapses found | 0.30 | 0.55 |
| Share of machine synapses in named cells that touch a hand mark | 0.50 | 0.77 |
| Share of machine partners that are in the authors' table | 0.80 | 0.93 |

An animal that fails a gate is left out and named in the report. A failed gate is the expected sign of volumes that do not line up or of images the detector cannot read. The test needs at least two animals.

## The control that must pass

**The pipeline must not destroy what it is asked to detect.** In every usable animal the hand-marked synapses are put through the naming and partner steps in place of the machine synapses. If D for the newborn's connections from these counts, pooled over the usable animals, is not "more regular than chance", or is above 0.70, the test is declared **uninformative** whatever it shows. This is the rule of Amendment 1, applied to the pool.

## The hypothesis and its reading

**M2. With machine-found synapses, the newborn's connections of the usable animals, pooled, are more regular than chance.** The measure, the newborn's connections and the verdict rule are those of the protocol. Animals are pooled as the protocol pools the animals of one team. One cell class is one cluster across animals, every animal keeps its own share, and the chance test estimates every animal's share again in each draw.

Two benchmarks, as in Amendment 1.
- **Chance** is 1.
- **Real regularity seen through the detector.** Each animal's hand counts are degraded by that animal's measured errors, and D is computed for the pool. The middle 95% of 2,000 such degradations is the range to expect if the hand-scored regularity is real.

The reading, fixed in advance and the same as in Amendment 1.
- **The regularity does not depend on hand scoring** if the pooled machine verdict is "more regular than chance".
- **The result points to hand scoring** if the pooled machine value is not told apart from chance and also lies above the degraded range.
- **Undecided** otherwise.

## A named secondary with its own prediction

**Machine synapses that touch no hand mark.** Machine synapses on a hand mark are a blind thinning of the hand marks. They would inherit the hand counts' regularity whether or not it is real. The machine synapses on no hand mark carry the independent evidence. Two cases can be told apart.
- If annotators left real synapses unmarked on the fuller side, those synapses pile up on one side. D for the machine synapses on no hand mark would then lie clearly above 1 for the newborn's connections.
- If the extra objects are false alarms or synapses missed without regard to side, D would lie near 1.

The pooled value is reported with its verdict. "Less regular than chance" is read as support for the first case. Anything else is read as no sign of it. This secondary cannot rescue a failed M2 and cannot overturn a passed one. It says how much weight a pass can bear.

## Other secondaries, descriptive

- Each animal alone, with its own control, benchmark and reading.
- All six animals pooled, with Dataset 6 added from the files of Amendment 1.
- The other connections and the gap, as in stage A.
- The summed size of machine synapses in place of their number.

## Cost and stopping

- The owner's limit is 14 dollars for the whole machine experiment. Amendment 1 used 0.67 dollars.
- The animals are run in the order 2, 3, 4, 5, 8, smallest first. The estimate for all five is about 6 dollars, most of it for the adult.
- Modal's billing report is read after each animal. If the next animal would take the total above 12 dollars by estimate, it is not run, and the test runs on the animals that exist.
- The test runs once. It is not repeated with other settings.

## Limits stated now

- Six animals from one laboratory, all scored by the same team with the same method. A pass shows that their regularity is not made by the annotators' choices. It says nothing about White's animals, the dauer or the second species.
- The detector was trained on another team's marks. It carries their idea of what a synapse looks like, and no knowledge of which cell is which or of the other side.
- Names and the choice of settings use the hand marks. Neither uses left against right.
- A synapse that neither the annotators nor the detector can see is outside this test.
- Datasets 2 and 6 are stored with 50 nm sections and the others with 30 nm sections, so the images of the new animals may not look like those of the first. The gates decide whether the detector copes.

## Additions made after the result of Amendment 1 (29 November, 16:45 to 17:15)

Everything above this heading is as it stood before the result of Amendment 1 existed (digest in `DECISIONS.md`, item 34). Everything under it was written after that result and after three post hoc analyses of Dataset 6, and before any left and right split of any of the five new animals was computed for any kind of count.

### What Amendment 1 showed and what was learnt after it

- **The result.** The control passed (0.46). The machine counts of Dataset 6 gave 0.93 (0.66 to 1.16), not told apart from chance and just above the range expected for a real regularity (0.60 to 0.92). By the frozen rule the reading is "the result points to hand scoring".
- **Post hoc, question and reading written first** (`results/posthoc/found_marks_dataset6.json`). The hand marks that the detector finds are still regular (0.52). A detector that picked marks blindly at one rate would give 0.54 to 0.89.
- **Post hoc trace** (`results/posthoc/dev_units_dataset6.json`). The regularity is lost in the machine's units and not in its partner calls. A found hand mark is touched by 1.43 machine synapses on average. The program cuts a synapse that runs through several sections into pieces and counts each piece. The benchmark of Amendment 1 assumed one machine synapse for each synapse found.
- **Consequence for the named secondary above.** Its premise, that machine synapses on a hand mark inherit the hand counts' regularity, is false for the units of Amendment 1. They gave 0.91 in Dataset 6.
- **Consequence for M2.** M2 stays as written and is reported whatever it shows. The hub expects it to read as chance, for a reason that has nothing to do with the question, and says so here before the test.

### F2. The hand marks the detector finds are regular

- **Counts.** The control's hand marks that a machine synapse touches, counted as hand marks, with the machine's naming and partner steps. The machine synapses are those of each animal's first calibration.
- **Hypothesis.** For the newborn's connections of the usable animals, pooled, these counts are more regular than chance.
- **Reference.** A detector that finds every mark of an animal with the same chance, simulated 2,000 times (`code/c5x/found.py`). Three further models (by region, by size and by both) are reported beside it.
- **Reading.** "The marks the detector confirms are regular" if the verdict is "more regular than chance" and the value is at or below the top of the uniform range. "The marks the detector confirms have lost the regularity" if the value is above the top of the uniform range. "Undecided" otherwise.
- **What it can show.** Regularity made by annotators adding doubtful marks on the emptier side would fade among the marks a detector confirms, because the detector knows nothing of sides. F2 cannot speak about synapses the annotators left unmarked.

### U2. Machine synapses with joined pieces are regular

- **The joining rule.** Two pieces in the same cell are joined when they have voxels in the same or neighbouring squares of side d voxels, in sections at most g apart. d is none or one of the three distances of Amendment 1, and g is 1 or 2 (`code/c5x/units.py`).
- **Settings.** For each animal the threshold, d, g and the minimum size of a joined synapse are chosen on the first half of its sections by one number that knows nothing of left and right. It is the harmonic mean of the share of hand marks touched by exactly one machine synapse and the share of machine synapses in named cells that touch exactly one hand mark (`code/x_calibrate_units.py`). The partner rule is chosen again as in Amendment 1. The four gates above apply to the joined synapses on the second half.
- **Hypothesis.** With joined machine synapses, the newborn's connections of the usable animals, pooled, are more regular than chance.
- **Control, benchmarks and reading.** Those of M2, with the joined synapses' own measured errors in the benchmark.
- **Where the rule came from.** It was fixed in `DECISIONS.md` (item 49) before any joined count was compared between left and right. Dataset 6 was its development animal. There the chosen settings bring a found hand mark from 1.43 machine synapses to 1.08, and the joined counts give 0.67 (0.51 to 0.83), "more regular than chance" (`results/posthoc/joined_units_dataset6.json`). That value is post hoc.

### How the three are read together, fixed now

- **U2 is the fair machine test of the question.** Its reading is the reading of the machine experiment.
- **M2 is reported as written.** If M2 reads as chance while U2 passes, the report says that a machine count depends on how pieces are joined into synapses, and that the claim rests on a joining rule designed after a failed first result.
- **F2 stands beside them.** It speaks to one mechanism only.
- **The named secondary is reported for both kinds of machine synapses.** With joined pieces, synapses on no hand mark that read "less regular than chance" would be the sign of real synapses left unmarked on the fuller side.

### Limits added now

- The decision to join pieces was prompted by the result on Dataset 6. The settings are chosen without left and right, yet the idea is post hoc. The five untouched animals are what give U2 its weight.
- In Dataset 6 the chosen distance and section gap are the largest offered. A wider grid might join more.
- F2, U2 and M2 share the detector, the cell names and the control.

### Cost as it went

Modal's report for 29 November shows 5.98 dollars for every detector run of both amendments, pilots included. No further paid run is planned.

## The gates as they came out (29 November, 18:20)

Written after every calibration had finished and before any left and right split of a new animal was computed for any kind of count. The values are from `results/machine2/calibration_<animal>.json` and `results/machine2/units_<animal>.json`, second half of the sections. The mean purity of a cell name is 1.00 in every animal.

| Animal | Kind of machine synapse | Hand marks found (needs 0.30) | Machine synapses on a mark (needs 0.50) | Partners in the authors' table (needs 0.80) | Passes |
| --- | --- | --- | --- | --- | --- |
| 2 | First cut | 0.655 | 0.696 | 0.936 | yes |
| 2 | Joined | 0.660 | 0.678 | 0.932 | yes |
| 3 | First cut | 0.421 | 0.711 | 0.918 | yes |
| 3 | Joined | 0.473 | 0.681 | 0.843 | yes |
| 4 | First cut | 0.664 | 0.667 | 0.900 | yes |
| 4 | Joined | 0.605 | 0.852 | 0.798 | **no** |
| 5 | First cut | 0.613 | 0.554 | 0.954 | yes |
| 5 | Joined | 0.473 | 0.851 | 0.897 | yes |
| 8 | First cut | 0.252 | 0.696 | 0.976 | **no** |
| 8 | Joined | 0.321 | 0.598 | 0.930 | yes |

**Joining chosen for each animal** (threshold, side of the square in voxels, sections, minimum size in voxels). Dataset 2 has 0.5, 19, 2 and 115. Dataset 3 has 0.7, 25, 2 and 315. Dataset 4 has 0.5, 25, 2 and 315. Dataset 5 has 0.5, 25, 2 and 315. Dataset 8 has 0.5, 12, 2 and 79. Joining brings the machine synapses for each found hand mark from 1.26, 1.18, 1.42, 1.59 and 1.26 to 1.05, 1.03, 1.05, 1.14 and 1.11.

### Which animals enter which test, fixed now

The gates are applied as written. Each test uses the animals that pass the gates with that test's own machine synapses.

- **M2 and F2 use Datasets 2, 3, 4 and 5.** Dataset 8 is left out. Its first-cut machine synapses find 25% of the hand marks and the gate needs 30%.
- **U2 uses Datasets 2, 3, 5 and 8.** Dataset 4 is left out. Of the partners its joined synapses give, 79.8% are in the authors' table and the gate needs 80%. The miss is small. The gate was fixed before the calibration and is kept.
- **The control of each test is pooled over that test's own animals.** The control counts are the same hand marks in both tests, with the naming and the partner rule of the first calibration, as the text above says for U2.
- **The benchmark of each test uses its own animals and its own measured errors.**

### Descriptive additions, fixed now

- **Every animal whatever the gates.** Every kind of count is also pooled over all five animals. This shows whether leaving an animal out changes the picture. It decides nothing.
- **With Dataset 6.** The six-animal secondary named above is made test by test. The first-cut kinds pool the M2 animals with Dataset 6. The joined kinds pool the U2 animals with Dataset 6.

### One correction to the code, made now

`code/x_test.py` as first written left an animal out of every test when its first calibration failed a gate. That would have dropped Dataset 8 from U2, against the rule that the gates apply to the joined synapses for U2. The script now pools each test over its own animals. The change was made before any dry run of a new animal and before any split existed.

## Checked before the freeze (29 November, 19:30)

- **A dry run of the test code on all five animals** (`python -I code/x_test.py --dry`, output `results/machine2/dry_run.json`, 67 minutes). Every left and right split of every machine count and of every control count was replaced by a coin flip before any statistic was computed. No statistic of a real split of a new animal exists before the freeze. The hand counts in that file are real. They are discovery data.
- **The scrambled values.** For the M2 animals the scrambled machine counts gave 1.10 (0.97 to 1.23) and the scrambled found marks 1.08 (0.96 to 1.25). For the U2 animals the scrambled joined counts gave 1.03 (0.89 to 1.16) and the scrambled control 1.00 (0.87 to 1.12). One scrambled count, the control of the M2 animals, gave 0.86 (0.78 to 0.94) and read as "more regular than chance". One scrambled count in forty should do so.
- **The pooled verdict is level** (`code/x_level_check.py`, `results/machine2/level_check.json`). With 300 coin-flip scrambles of the hand totals of each pool, the verdict rule called 2.7% (U2 animals) and 1.0% (M2 animals) of them "more regular than chance". The spread of D under chance is 0.06 and 0.05 for the hand totals. The scrambled joined counts suggest about 0.07 for the machine counts, which hold fewer synapses.
- **What to expect.** The dry run also gives the degraded-hand benchmarks, since they use only the hand counts and the measured errors. For U2 the middle 95% is 0.74 to 0.93, with 0.82 in the middle. For M2 it is 0.70 to 0.89, with 0.79 in the middle. A real regularity is therefore expected to read near 0.82 with joined synapses, between two and three chance spreads below 1. A verdict is likely if the regularity is real and is not certain. "Undecided" stays a possible outcome and would be reported as such.
- **The joined synapses are still not one for one.** A found hand mark is touched by 1.03 to 1.14 joined synapses in these animals. That pushes a real regularity towards 1 by more than the benchmark allows for. It works against a pass, not for one.
- **The reading "less regular than chance"** for a machine count falls under "undecided" by the rule above, as in Amendment 1.

## Freeze

This file, the scripts named above, `code/c5x/`, the detector's outputs for every animal, every calibration output of both kinds, the scrambled dry run and the level check are recorded with digests in `frozen_amendment2.json` and in `FROZEN.md` before `code/x_test.py` is run without `--dry`. The test refuses to run without that record and refuses to overwrite its result.
