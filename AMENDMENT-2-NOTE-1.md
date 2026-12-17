# C5. Amendment 2. Note 1. The first run stopped with an error (29 November 2026, 21:20)

A dated note to `AMENDMENT-2.md`. Nothing in the amendment, the protocol or any earlier result is altered. One lookup in one code file is corrected, and the test is run again from the start.

## What happened

The amendment was frozen at 19:31:35 and the test was started in the same second (`frozen_amendment2_run1.json`, which is the first freeze record under a new name, with its bytes unchanged). The test worked through the five animals and stopped at 20:49 with a programming error, 77 minutes in, at its last stage.

**Nothing was seen.** No result file was written. The log holds five lines of timing and the error message (`logs/x_test_run1_stopped.log`). No value of a left and right comparison of any new animal was written, printed or seen. The values that the run had computed by then existed only in the memory of the stopped program.

## The fault

`code/c5x/found.py` builds the reference of a blind detector for the test F2. For two of its four models it needs the cell class of every hand mark's presynaptic cell. It read the classes from the list of cells that are in at least one connection of the control counts. In Dataset 3 the cell ALA has hand marks above the size floor, and none of them is given a partner by the partner rule. ALA is therefore in no connection, and the lookup failed.

**Why the checks before the freeze missed it.** The scrambled dry run skips the blind-detector reference, because that reference needs the real flags of which marks the detector found. The reference had run on Dataset 6 for the post hoc analysis, and in Dataset 6 every cell with a mark is in a connection. It had not been run on the real marks of the new animals. That was a gap in the checks.

## The correction

One lookup. The class of each mark's cell is now read from the same neuron table for the cells of the marks themselves. The list of cells used to pair left with right is left exactly as it was. A cell's class does not depend on which other cells are looked up, so the corrected code gives the same values wherever the old code ran.

**What it touches.** Only the two models of a blind detector that use the cell class, "by region" and "by region and size". Both are descriptive. The reading of F2 uses the uniform model, which does not use the class. The tests M2 and U2 and the dispersion of the found marks do not pass through this code. No hypothesis, measure, gate, list of animals, setting, benchmark or reading rule is changed.

## Checked before the second run

`code/tools/check_note1_correction.py`, with its output in `logs/check_note1_correction.log`.

- **Dataset 6.** The corrected code gives exactly the saved post hoc output (`results/posthoc/found_marks_dataset6.json`), value for value.
- **Datasets 2, 3, 4 and 5.** The corrected code ran to the end on the real marks of the four animals, with the flags that say which marks were found shuffled among the marks first. No dispersion was printed or saved. ALA in Dataset 3 is the only cell with marks and no partner in the four animals.

## The second run

- The test is run again from the start by the same `code/x_test.py`, with the same seed and the same frozen inputs. The stopped run gave nothing that the second run could use or be tuned to.
- `code/x_test.py` reads the freeze record by the name `frozen_amendment2.json` and is not changed. The first record is kept as `frozen_amendment2_run1.json`. A second record is made under the old name. It differs from the first in the digest of `code/c5x/found.py`, and it adds this note, the first record, the log of the stopped run and the check above.
- The second run is the only run that produces a result. If it stops with an error as well, that will be recorded in the same way.
