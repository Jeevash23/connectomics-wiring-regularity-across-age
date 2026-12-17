# C5. Amendment 5. Among connections present on both sides, does the synapse number follow the amount of contact? (30 November 2026, draft for review)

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
- **The benchmark for full following, B1.** Counts are drawn again in proportion to the measured contact (binomial, with the couple's real total and p = c), the same rules 1 to 4 are applied, and b is computed. B1 is the mean of b over 200 such draws for the newborn's connections. It is below 1, because leaving out couples with an empty copy trims the largest imbalances. B1 is computed before the freeze and written here. Real counts are tighter than binomial ones, so they lose fewer couples to rule 1, and B1 is if anything too low. That makes the test below harder to pass, which is the safe side.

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
- **S2.** b, γ and b minus γ for the other connections, and the contrast of b minus γ, other minus newborn, which Dataset 6 put above 0 (0.36, a post hoc lead).
- **S3.** The difference in b, other minus newborn. Dataset 6 showed none.
- **S4.** The dispersion of the newborn's connections with an equal split and with a split in proportion to contact. The second minus the first is above 0.
- **S5.** Robustness. Each animal alone. The other three reaches. The authors' table in place of our measure on the same couples. All couples including those with an empty copy. The primary test without couples whose smaller contact is below the 5th percentile of contacts in that animal.
- **S6.** b divided by the reliability, under the lower bound of the error (odd against even sections) and under the upper bound (agreement with the authors' table, if the two methods err independently).

## Rehearsal before the freeze

The author decided on 29 November that no run should fail as the first run of Amendment 2 did. So the rehearsal skips nothing. The synthetic modes replace the real counts when a table is loaded and then run every stage of the test code, down to the written output.

- **Counts drawn with an equal split.** The rule should return "not shown to follow".
- **Counts drawn in proportion to contact.** The rule should return "weak following is not confirmed". This run also gives B1.
- **Counts drawn with a planted slope of one quarter of full following.** The rule should mostly return the first reading.
- **Dataset 6 through the same code** should give the exploratory numbers of the note.

Each synthetic mode is run over 200 draws, and the share of draws giving each reading is recorded. The results are added to this file under "Checked before the freeze".

## What has been seen of the test animals

- The C4 look of 29 November fitted synapse number against the authors' contact area across pairs of cells in every animal, and computed dispersions by thirds of density and of area.
- The scrambled runs of the withdrawn Amendment 3 printed numbers of couples and dispersions of hand counts within bands of the authors' contact area.
- The reviewer of Amendment 3 compared contact ratios between animals, without counts.
- For this amendment, contact is measured in the five animals before the freeze, and the three gates are computed. None of that uses a count beyond deciding which couples exist.
- No slope, correlation or dispersion that relates a real count imbalance to a real contact imbalance has been computed for Datasets 2, 3, 4, 5 or 8, with the authors' tables or with our measure.

## Limits stated now

- **One laboratory and hand counts.** The counts are the authors'. The machine experiment speaks to the regularity and not to this slope.
- **Shared tracing error is not bounded.** Our measure and the authors' use the same tracing. Odd against even sections and the agreement of the two methods bound the other kinds of error.
- **Present on both sides only.** The primary test says nothing about which side a connection forms on.
- **Total contact may not be the contact that matters.** Synapses may be able to form on part of a contact only. A weak slope on total contact does not rule out a strong slope on that part.
- **A synapse adds contact of its own**, which pushes slopes up. A weak slope is therefore weak in spite of it.
- **The newborn's connections are defined by one animal**, as everywhere in this study.
- **The idea came from Dataset 6** after a withdrawn plan and one exploratory note. The test animals played no part in it.

## Freeze

This amendment, its review and the answers to it, the measuring code and its outputs for the five animals, the test code, the rehearsal outputs and the note are recorded with digests in `frozen_amendment5.json` and `FROZEN.md` before the test runs. The test refuses to run without that record and refuses to overwrite its result.
