# C5. Amendments

Dated changes and additions to `PROTOCOL.md`. Nothing in the protocol or in the result of stage A is altered.

## Amendment 1. A hand-scored worm scored again by machine (29 November 2026)

**Why.** Stage A found the regular core in C. elegans animals scored by hand and not in the dauer, whose synapses were found by a trained network, nor in the second species. Section 8 of the protocol names the next step. Attack the annotator threat directly. This amendment does that. A worm whose hand counts show the regular core is scored again by a program that cannot see cell names, the wiring diagram or the other side. The owner agreed to the experiment on 29 November and set a spending limit of 14 dollars. The detector is run on rented GPUs (Modal, the owner's <profile> profile), because the images download to the laptop too slowly. The first 16 sections were also run on the laptop, and the two outputs agree (99.9% of the voxels at or above 0.5 are shared, and no voxel differs by more than 3 on the scale of 0 to 255). Everything after the detector runs on the laptop.

**Status of the animal.** Witvliet Dataset 6 is a discovery animal for the hand counts. The machine counts of it have never been made, so a prediction about them can still fail. This is a prospective test of one question, whether the regularity survives a change of scorer. It is not a new independent animal.

### What is done

1. **Animal.** Witvliet Dataset 6, third larval stage, transmission electron microscopy, 50 nm sections. Its hand counts give 0.43 (0.37 to 0.51) for the newborn's connections (`results/discovery_core.json`). It was chosen before any machine count existed, because its imaging is the closest to the images the detector was trained on.
2. **Detector.** Cnapse (Bae and colleagues, used for the dauer of Yim et al. 2024), with its published weights and no retraining. Images are resampled from 1.536 nm to 2 nm in the plane. A feasibility pilot on four cut-outs found 72% of hand-marked synapses and about half of the detector's objects on a hand mark (`results/posthoc/pilot_detector.json`). The pilot computed no count of any connection.
3. **Region.** The block of the image stack that holds every hand-marked synapse, sections 0 to 319 (`code/modal_detect.py`, and `code/machine_detect.py` for the laptop version).
4. **Machine synapses.** Connected groups of voxels whose detector output is at or above a threshold, of at least a minimum size, on the 6.144 nm grid. The threshold (0.5 or 0.7) and the minimum size (15, 40 or 80 voxels) are chosen as the pair with the best agreement with the hand marks on the first half of the sections. Agreement is the harmonic mean of two shares. One is the share of hand-marked synapses that touch a machine synapse. The other is the share of machine synapses lying in a named neuron that touch a hand mark.
5. **Names.** The public segmentation gives every cell a number and no name. A number is given the name that most hand-marked synapses lying in that cell carry as their presynaptic cell in the authors' table. This uses the hand marks for identity only.
6. **Presynaptic cell.** The named cell that holds most voxels of the machine synapse.
7. **Partners.** The named neurons, other than the presynaptic cell, that hold at least a share f of the cell voxels within k voxels of the machine synapse in its own sections and one section either side. k is 6, 10 or 16 and f is 0.1, 0.2 or 0.3. The pair is chosen as the one that best recovers the partner lists of the authors' table, on machine synapses that touch exactly one hand mark in the first half of the sections.
8. **Counts.** A connection's machine count is the number of machine synapses with that presynaptic cell and that partner.
9. **Nothing in steps 4 to 7 looks at left against right.** `code/machine_calibrate.py` makes no couples and computes no dispersion. Its output is saved and its digest recorded before the test runs.

### The control that must pass

**The pipeline must not destroy what it is asked to detect.** The hand-marked synapses are put through steps 5 to 8 in place of the machine synapses. This gives "hand synapses with machine naming and machine partners". If D for the newborn's connections from these counts is not "more regular than chance", or is above 0.70, the naming and partner steps are too noisy and the machine test is declared **uninformative** whatever it shows. Hand marks of fewer than 15 voxels on this grid are left out, as they are in the calibration.

### The hypothesis and its reading

**M1. With machine-found synapses, the newborn's connections of this animal are more regular than chance.** The measure, the newborn's connections and the verdict rule are those of the protocol, unchanged (`code/c5/measure.py`, section 4).

Two benchmarks are fixed in advance.
- **Chance** is 1.
- **Real regularity seen through the detector.** The hand counts are degraded by the detector's measured errors. Each hand synapse is kept with the measured share found, and false synapses are added to each copy at the measured rate, as chance events in proportion to the couple's mean hand count. D is computed for 2,000 such degradations. Their middle 95% is the range to expect if the hand-scored regularity is real.

The reading, fixed in advance.
- **The regularity does not depend on hand scoring** if the machine verdict is "more regular than chance".
- **The result points to hand scoring** if the machine value is not told apart from chance and also lies above the degraded range.
- **Undecided** otherwise.

A pass is clean, because the detector cannot know which synapses would make left and right alike. A failure is less clean. The detector's extra objects may be real synapses that people did not mark, and they may also be false. The report will say so.

### Secondary, descriptive

- Machine synapses that touch a hand mark, and those that do not, counted apart.
- The other connections, the gap, the matched gap and the evenness among two-sided couples, as in stage A.
- The detector's agreement with the hand marks on the second half of the sections, which played no part in choosing its settings.
- The summed size of machine synapses in place of their number, compared between copies as in the post hoc analysis of the dauer.

### Limits stated now

- One animal. A pass shows that this worm's regularity is not made by its annotators. It does not show the same for the White animals.
- The detector was trained on marks made by the dauer team. It carries their idea of what a synapse looks like, but no knowledge of which cell is which.
- Names and the choice of settings use the hand marks. Neither uses left against right.
- The dauer was scored by this detector with a different partner rule (simulated diffusion). The partner rule here is simpler.

### Checked before the freeze

- **Settings, from `results/machine/calibration.json`.** Threshold 0.5 and a minimum size of 80 voxels. Partner rule k = 16 and f = 0.1. On the second half of the sections, which played no part in the choice, the detector finds 55% of hand-marked synapses and 77% of its synapses in a named neuron touch a hand mark.
- **A dry run of the test code** (`python -I code/machine_test.py --dry`, output `results/machine/dry_run.json`). Every left and right split of the machine counts and of the control counts was replaced by a coin flip before any statistic was computed. No statistic of a real machine split or of a real control split exists before the freeze. The scrambled values were 1.03 for the machine counts and 0.82 for the control, and neither was told apart from chance.
- **The chance test is level.** With 600 coin-flip scrambles of this animal's hand totals, the test called 2.5% and 1.5% of them "more regular" at the 0.025 threshold. The spread of D under chance is about 0.11 for a group of this size.
- **What to expect.** The dry run also gives the degraded-hand benchmark, since that uses only the hand counts. Its middle 95% is about 0.60 to 0.92. A real regularity is therefore expected to read near 0.75 through this detector, about two chance spreads below 1. The test has roughly even odds of reaching a verdict even if the regularity is real. "Undecided" is a likely outcome and is reported as such.
- **The reading "less regular than chance"** for the machine counts falls under "undecided" by the rule above.

### Freeze

This amendment, the detector scripts, the detector's output, `code/c5/machine.py`, `code/machine_calibrate.py`, its output and `code/machine_test.py` are recorded with digests in `frozen_amendment1.json` and `FROZEN.md` before `code/machine_test.py` is run. The test refuses to run without that record and refuses to overwrite its result.
