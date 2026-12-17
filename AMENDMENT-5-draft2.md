# C5. Amendment 5, draft 2. Among connections present on both sides, does the synapse number follow the amount of contact? (30 November 2026, for a fresh review)

> **Draft 2.** This is `AMENDMENT-5.md` with the code built and rehearsed. The hypotheses, C1, C2 and the reading rule are unchanged. What changed is S2 and S3, which are now read on values scaled by each group's own benchmark, and three new or updated parts. They are "As built, and checked before the freeze", "What has been seen of the test animals" and one new limit. `AMENDMENT-5.md` is kept as it was.

A dated addition to `PROTOCOL.md`. Nothing in the protocol, in the earlier amendments or in any result is altered. This amendment uses the public cell segmentation already on disk, the laptop only, and no money. There is no Amendment 4. A draft test under that name was not taken forward (`DECISIONS.md` item 93).

## Why

The study found that the connections a worm is born with carry nearly the same number of synapses on the left and on the right. It has not found why. One plain candidate is contact. If synapses formed at some rate for each unit of membrane where two cells touch, the side with more contact would have more synapses. Durbin's thesis of 1987 said in words that the number does not depend on the amount of contact. No one has measured how far it does, with a contact measure whose error is known.

Amendment 3 tried this with the authors' contact tables and was withdrawn after its review, never frozen and never run (`REVIEW-amendment-3.md`). The review's main fault was that error in those tables could produce any weak slope. Three things have changed since.

- **A contact measure of our own, with a known precision** (`NOTE-own-contact-measure.md`, exploratory, Dataset 6 only). Contact is measured from the public segmentation, once on odd sections and once on even sections. The two agree with a reliability of 0.98. The error of the contact share is 0.014 to about 0.04, where the review found that 0.076 would be needed.
- **The question is narrowed** to connections with a synapse on both sides. Whether a connection forms at all on the side with more contact is a separate, known matter (Witvliet et al. 2021) and is left out of the primary test.
- **The claim is narrowed.** The test is about how far the count follows the measured contact. No reading names a mechanism.

**What Dataset 6 showed (exploratory).** Among the newborn's connections present on both sides the slope is 0.22 (0.06 to 0.40), where 1 means the count follows contact fully and 0 means it ignores it. Among the other connections it is 0.34 (0.20 to 0.48). The two groups do not differ (0.12, interval −0.12 to 0.35). Correcting for the measured error changes each slope by less than 0.01.

## What is tested

### Animals

Witvliet Datasets 2, 3, 4, 5 and 8. Dataset 1 defines the newborn's connections, as in the protocol. Dataset 6 is the development animal and is left out of the test.

**Status of these animals.** They are discovery animals for the regularity. For the relation between count and contact they are unused. Nothing relating a count to a contact has been computed for them with any contact measure (see "What has been seen").

### The contact measure, fixed before any measuring

- **Method.** In the public segmentation every cell is traced inside its membrane, and neighbours are separated by a band of unlabelled voxels. In each section every trace is grown into that band by at most a reach r, each unlabelled voxel taking the nearest trace. Two cells touch where their grown traces meet. The contact area of a pair is the length of their shared border, summed over sections, times the voxel size and the section thickness. This is the authors' own method with a shorter reach.
- **Reach.** 31 nm, converted to each animal's grid and rounded to whole voxels. That is 6 voxels for Dataset 2 (5.12 nm), 8 voxels for Datasets 3, 4 and 5 (4 nm) and 4 voxels for Dataset 8 (8 nm). Reaches of 18, 49 and 141 nm are measured for sensitivity only.
- **Names.** A cell number takes the name given by the calibration of Amendment 2, which uses the presynaptic cells of hand marks. Cells without such a name are named from the partners of the hand marks around them, by the rule of the note. The rule is checked in each animal on the cells already named, with their names hidden.
- **Three totals for every pair.** All sections, odd sections and even sections.
- **No count is used in measuring.** The measuring code reads the segmentation and the hand-mark volume and nothing else.

### Couples

The couples of the protocol, which share no cell and hold two or more synapses in all. A couple enters the primary test if

1. both copies hold at least one synapse,
2. the two copies are not the same pair of cells (such a couple has equal contact by construction),
3. all four cells are named, and
4. the measured contact is above zero on both sides.

Couples left out by each rule are counted.

### Gates for each animal, on contact alone

An animal enters the pooled test only if all three hold. The gate statistics use no count, except that counts decide which couples exist.

- **Coverage.** At least 80% of the newborn's couples that pass rules 1 and 2 also pass rules 3 and 4.
- **Precision.** The contact share from odd sections and from even sections agree with a reliability of at least 0.90 (after the Spearman-Brown step) in the newborn's couples of the primary test.
- **Names.** The hidden-name check is right for at least 85% of the cells checked.

An animal that fails a gate is reported alone and left out of the pool. If fewer than three animals pass, the test is declared **uninformative**.

### Quantities

For a couple with counts x and y (n = x + y) and contact areas A1 and A2.

- **c** is the first copy's share of contact, A1 / (A1 + A2). It is centred at its mean, weighted by n, inside each animal and group.
- **b, the slope.** The count imbalance is x / n minus the share of first copies in that animal and group. b is the slope of the count imbalance on the centred c, through the origin, weighted by n, pooled over the animals.
- **γ, the power across couples.** The slope of log n on log (A1 + A2), with an intercept for each animal. It says how the total grows with contact from one connection to another.
- **Intervals** are the middle 95% of 2,000 resamples of presynaptic cell classes. A class is drawn with all its couples in every animal and in both groups, so that differences between groups are resampled jointly, as the protocol requires.
- **The benchmark for full following, B1.** Counts are drawn again in proportion to the measured contact (binomial, with the couple's real total and p = c), the same rules 1 to 4 are applied, and b is computed. B1 is the mean of b over 200 such draws for the newborn's connections. It is below 1, because leaving out couples with an empty copy trims the largest imbalances. B1 is computed before the freeze and written here. It is 0.818 (see "As built, and checked before the freeze"). Real counts are tighter than binomial ones, so they lose fewer couples to rule 1, and B1 is if anything too low. That makes the test below harder to pass, which is the safe side.

### Hypotheses, on the newborn's connections

- **C1. Weak following.** The interval of b lies entirely below one half of B1.
- **C2. Some following.** The interval of b lies entirely above 0.

### The reading, fixed in advance

- **"Among the newborn's connections present on both sides, the count follows the measured contact, and less than half as much as full following would give"** if C1 and C2 hold.
- **"Among the newborn's connections present on both sides, the count is not shown to follow the measured contact"** if C1 holds and C2 does not.
- **"Weak following is not confirmed"** if C1 does not hold.
- **"Uninformative"** if fewer than three animals pass the gates.

Every reading is about the measured contact. Error of tracing that all section-based measures share is not bounded by this study, and the report says so next to the reading.

### Secondary, each with its direction stated now

None of these changes the reading.

- **S1.** b minus γ in the newborn's connections is below 0. Within one connection the fuller side gains less than the trend across connections would give.
- **Each group's own benchmark.** The other connections get a benchmark for full following made in the same way as B1. It is the mean b of the other connections over the same 200 draws in proportion to contact, and it is 0.624. S2 and S3 divide each group's b by its own benchmark. The reason is that rule 1 trims the two groups differently. The other connections have smaller totals and lose more couples to an empty copy. So under full following in both groups the proportional rehearsal gives b of 0.818 in the newborn's connections and 0.624 in the others. On raw values S3 would then sit near −0.19 with no difference in following, and its interval left out 0 in 59% of the draws. On scaled values it sits at 0.00 and leaves out 0 in 5.5%. The raw values stay in the output as description.
- **S2.** For the other connections, b over its benchmark, γ, and the first minus the second. Also the contrast of (b over its benchmark minus γ), other minus newborn. Dataset 6 put this contrast above 0 (0.54 on scaled values and 0.36 on raw values, a post hoc lead). **A caution found in the rehearsal.** The contrast is about 0.17 whether the counts ignore contact or follow it fully (0.170 under an equal split, 0.171 under full following, 0.145 under the planted slope). That value is the difference in γ between the groups. It comes from the real totals and is already known (see "What has been seen"). The contrast therefore says little about following within a couple, and it is reported as description only. The reviewer is asked to rule on this.
- **S3.** The difference of b over its group's benchmark, other minus newborn, with the joint class-resampled interval. No direction is stated. Dataset 6 showed none on raw values (0.12) and gives 0.31 (−0.03 to 0.63) on scaled values.
- **S4.** The dispersion of the newborn's connections with an equal split and with a split in proportion to contact. The second minus the first is above 0.
- **S5.** Robustness. Each animal alone. The other three reaches. The authors' table in place of our measure on the same couples. All couples including those with an empty copy. The primary test without couples whose smaller contact is below the 5th percentile of contacts in that animal.
- **S6.** b divided by the reliability, under the lower bound of the error (odd against even sections) and under the upper bound (agreement with the authors' table, if the two methods err independently).

## Rehearsal before the freeze

The owner asked on 29 November that no run should fail as the first run of Amendment 2 did. So the rehearsal skips nothing. The synthetic modes replace the real counts when a table is loaded and then run every stage of the test code, down to the written output.

- **Counts drawn with an equal split.** The rule should return "not shown to follow".
- **Counts drawn in proportion to contact.** The rule should return "weak following is not confirmed". This run also gives B1.
- **Counts drawn with a planted slope of one quarter of full following.** The rule should mostly return the first reading.
- **Dataset 6 through the same code** should give the exploratory numbers of the note.

Each synthetic mode is run over 200 draws, and the share of draws giving each reading is recorded. The results are in "As built, and checked before the freeze" below.

## As built, and checked before the freeze

Everything in this section comes from files under `results/contact2/` and `logs/`. No count of Datasets 2, 3, 4, 5 or 8 was held next to their contact, except the totals and the presence of a synapse on each copy, which decide which couples exist.

### The code

- `code/cm_measure.py <animal>` measures contact. It reads the segmentation and the hand-mark volume and nothing else. Output `results/contact2/measure_<animal>.npz` and `.json`. It keeps one row per section and label pair at every reach, from which the totals over all, odd and even sections are formed.
- `code/cm_names.py` and `code/cm_load.py` give names, contact totals and the couple table.
- `code/c_gates.py` computes the three gates. Output `results/contact2/gates.json`.
- `code/c_test.py` is the test, version 2. Version 1 is kept as `code/c_test_draft1.py`. The real mode needs `frozen_amendment5.json` and reads both benchmarks from `results/contact2/v2/rehearsal_proportional.json`.
- `code/c_check_freeze_logic.py` checks the freeze check on scratch files and checks that the real mode stops at once while the plan is not frozen (`logs/c_check_freeze_logic_v2.log`).

### Measuring

| Animal | Pixel (nm) | Section (nm) | Reach 31 / 18 / 49 / 141 nm in voxels | Empty sections | Median gap (nm) | Gaps bridged at 31 nm | Time (s) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Dataset 2 | 5.12 | 50 | 6 / 4 / 10 / 28 | 11 | 35.8 | 77% | 98 |
| Dataset 3 | 4 | 30 | 8 / 5 / 12 / 35 | 0 | 44.0 | 65% | 300 |
| Dataset 4 | 4 | 30 | 8 / 5 / 12 / 35 | 5 | 40.0 | 69% | 555 |
| Dataset 5 | 4 | 30 | 8 / 5 / 12 / 35 | 19 | 52.0 | 61% | 1,192 |
| Dataset 8 | 8 | 30 | 4 / 2 / 6 / 18 | 0 | 72.0 | 49% | 1,120 |
| Dataset 6 | 6.144 | 50 | 5 / 3 / 8 / 23 | 13 | 49.2 | 61% | 220 |

"Gaps bridged" is the share of unlabelled runs between two different cells that are at most twice the reach wide. Dataset 6 measured again with this code gives exactly the output of the note, row for row.

### Names, and a fault found and fixed

The naming rule is stated in full in Appendix A of `NOTE-own-contact-measure.md`. The first version of the code did not say what happens on a tie, and it broke ties by the order in which Python goes through a set of names. That order changes from one run to the next. On Dataset 6 the same inputs gave 11 added names in one run and 12 (with RID) in another. The first `gates.json` was made with that version. It was set aside, unread by any later step, and the gates were computed again. In the rule now used (`code/cm_names.py`) a tie gives no name. Its output is the same under three different hash seeds.

**Ties in the hidden-name check.** A cell whose vote is tied gets no name, so it cannot put a wrong contact into the test. It only lowers coverage, which has its own gate. The names gate is therefore read on the cells that receive a name, and tied cells are left out of the check. This reading was settled after the gate values had been seen. Counting ties as wrong would give 0.80 to 0.93 and four of the six animals would fall below 0.85. Both sets of numbers are in the table below. The reviewer is asked to rule on it.

### The gates

| Animal | Newborn couples, rules 1 and 2 | Pass rules 3 and 4 | Coverage | Reliability | Error sd of c | Names checked | Right, ties left out | Tied | Right, ties counted wrong | All gates |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Dataset 2 | 226 | 218 | 0.965 | 0.958 | 0.021 | 48 | 0.979 | 11 | 0.797 | pass |
| Dataset 3 | 206 | 202 | 0.981 | 0.922 | 0.026 | 46 | 1.000 | 11 | 0.807 | pass |
| Dataset 4 | 232 | 222 | 0.957 | 0.968 | 0.022 | 58 | 0.983 | 10 | 0.838 | pass |
| Dataset 5 | 247 | 232 | 0.939 | 0.989 | 0.012 | 50 | 0.980 | 3 | 0.925 | pass |
| Dataset 8 | 266 | 246 | 0.925 | 0.993 | 0.010 | 41 | 0.976 | 5 | 0.870 | pass |
| Dataset 6 (development) | 243 | 234 | 0.963 | 0.981 | 0.014 | 53 | 0.943 | 7 | 0.833 | pass |

All five test animals pass. The error sd of c is the spread of c times the square root of one minus the reliability.

### Interpretations of the plan made in the code

- **Rounding.** Reaches are rounded to the nearest whole voxel, with halves rounded up. That matters for 18 nm on the 4 nm grid (4.5 becomes 5).
- **The precision gate** uses the plain (unweighted) Pearson correlation of c from odd and from even sections, over the newborn's primary couples with contact on both sides in both halves.
- **S4.** The "equal split" uses a binomial chance with p equal to the share of first copies in that animal and group, as in the earlier test code, not p = 1/2.
- **The 5th percentile of S5** is taken in each animal over both contacts of every primary couple, both groups together.
- **The other reaches of S5** apply rule 4 again at each reach, with the same names. The couple sets can differ by a few couples.
- **The upper bound of S6** is a reliability of r squared, where r is the correlation of our c with the authors' c, weighted by n and centred in each animal, over couples with the authors' contact on both sides. That is the bound of the note written as a reliability.
- **Synthetic draws** use p = 1/2 for couples whose c is not defined. Rules 3 and 4 remove those couples in any case.
- **The pool** is read from `gates.json`. In the real mode the gates are computed again from the real counts, and the test stops if any differs from `gates.json`.
- **Each animal alone** resamples the classes of that animal.

### Benchmarks

From 200 draws in proportion to contact over the five animals, B1 is 0.818 for the newborn's connections and the benchmark for the others is 0.624 (`results/contact2/v2/rehearsal_proportional.json`). Version 2 of the code gives the same B1 as version 1 to every digit.

### Rehearsal

Every stage ran for every draw, down to a full output file for the first draw. All three modes pooled the five animals.

| Counts drawn | Mean b, newborn (sd) | Mean b, other | Follows weakly | Not shown | Not confirmed | S3 scaled, mean (interval leaves out 0) | S2 contrast scaled, mean |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Equal split | 0.001 (0.048) | −0.001 | 3% | 97% | 0% | −0.003 (6.5%) | 0.170 |
| In proportion to contact | 0.818 (0.052) | 0.624 | 0% | 0% | 100% | 0.000 (5.5%) | 0.171 |
| Planted, a quarter of full following | 0.202 (0.048) | 0.136 | 97.5% | 1% | 1.5% | −0.028 (6%) | 0.145 |

Each mode returned the reading the plan expects. The interval of b in the newborn's connections is about 0.19 to 0.20 wide.

### Dataset 6 through the test code

Real counts, development animal (`results/contact2/v2/dataset6_through_c_test.json`). There are 234 newborn and 134 other primary couples. b is 0.220 (0.060 to 0.396) and 0.344 (0.209 to 0.482). γ is 0.404 (0.294 to 0.523) and 0.170 (0.076 to 0.265). S1 is −0.184 (−0.356 to 0.008). Divided by Dataset 6's own benchmarks (0.825 and 0.602), b is 0.267 and 0.571, and S3 is 0.305 (−0.030 to 0.627). S4 (contact minus equal) is 0.191 (0.083 to 0.324). S6 gives 0.225 and 0.247 for the newborn's connections and 0.351 and 0.370 for the others. These match the note. With one animal the rule reads "uninformative". Without the three-animal rule C1 and C2 would both hold.

### Wall-clock times

Measuring took 220, 98, 300, 555, 1,192 and 1,120 seconds for Datasets 6, 2, 3, 4, 5 and 8, about 58 minutes in all, one animal at a time. The gates took 2 seconds. The rehearsals took 99, 44 and 32 seconds with version 1 and 36, 35 and 33 seconds with version 2. Dataset 6 through the test code took 13 and 12 seconds.

## What has been seen of the test animals

- The C4 look of 29 November fitted synapse number against the authors' contact area across pairs of cells in every animal, and computed dispersions by thirds of density and of area.
- The scrambled runs of the withdrawn Amendment 3 printed numbers of couples and dispersions of hand counts within bands of the authors' contact area.
- The reviewer of Amendment 3 compared contact ratios between animals, without counts.
- For this amendment, contact was measured with our method in the five animals, and their contact tables exist on disk. The three gates were computed and are given above. They use counts only to decide which couples exist. That includes how many of the newborn's couples have a synapse on both copies in each animal (226, 206, 232, 247 and 266).
- **γ from the real totals.** The rehearsals use the real totals with synthetic splits, so γ, which needs no split, comes from the real totals and our contact. Over all couples of the five animals that pass rules 2 to 4, γ is 0.367 (0.27 to 0.47) in the newborn's connections and 0.149 (0.098 to 0.209) in the others. On the primary couples, whose selection by rule 1 changes with each synthetic draw, its mean over the draws is 0.348 to 0.354 and 0.177 to 0.181. These were printed and saved. The value of γ for each animal alone is saved in the first-draw output files of the rehearsals and was not printed. S1, S2 and the γ parts of S5 are therefore not prospective for γ.
- The synthetic rehearsals of this amendment, with their benchmarks (0.818 and 0.624), all come from real totals, real contact and drawn splits.
- No slope, correlation or dispersion that relates a real count imbalance to a real contact imbalance has been computed for Datasets 2, 3, 4, 5 or 8, with the authors' tables or with our measure.

## Limits stated now

- **One laboratory and hand counts.** The counts are the authors'. The machine experiment speaks to the regularity and not to this slope.
- **Shared tracing error is not bounded.** Our measure and the authors' use the same tracing. Odd against even sections and the agreement of the two methods bound the other kinds of error.
- **Present on both sides only.** The primary test says nothing about which side a connection forms on.
- **Total contact may not be the contact that matters.** Synapses may be able to form on part of a contact only. A weak slope on total contact does not rule out a strong slope on that part.
- **A synapse adds contact of its own**, which pushes slopes up. A weak slope is therefore weak in spite of it.
- **The newborn's connections are defined by one animal**, as everywhere in this study.
- **Dataset 3 is the closest to the precision gate.** Its odd against even reliability is 0.922, against a gate of 0.90.
- **Dataset 8 has the coarsest grid.** At 8 nm the 31 nm reach is 4 voxels and bridges 49% of the gaps between cells, the fewest of the six animals. Its reliability is still 0.993.
- **The idea came from Dataset 6** after a withdrawn plan and one exploratory note. The test animals played no part in it.

## Freeze

This amendment, its review and the answers to it, the measuring code and its outputs for the five animals, `gates.json`, the test code (both versions), the rehearsal outputs (both versions, with the benchmarks in `results/contact2/v2/rehearsal_proportional.json`) and the note are recorded with digests in `frozen_amendment5.json` and `FROZEN.md` before the test runs. The test refuses to run without that record and refuses to overwrite its result.
