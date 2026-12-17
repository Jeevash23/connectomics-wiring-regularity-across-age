# C5. Amendment 5. Among connections present on both sides, does the synapse number follow the amount of contact? (30 November 2026, the plan in force)

> **This is the plan in force.** Draft 2 (`AMENDMENT-5-draft2.md`) passed its review with fixes on 30 November 2026 (`REVIEW-amendment-5.md`). Every fix of that review is applied here. C1, C2, the couples, the contact measure and the gate thresholds are those of draft 2. The readings now use the reviewer's sentences, S1 is read on scaled values, and a breakpoint for shared error (σ_C1) is added to the primary output. The hub copies this text to `AMENDMENT-5.md` before the freeze, and the freeze tool refuses to run unless the two files are identical.

A dated addition to `PROTOCOL.md`. Nothing in the protocol, in the earlier amendments or in any result is altered. This amendment uses the public cell segmentation already on disk, the laptop only, and no money. There is no Amendment 4. A draft test under that name was not taken forward (`DECISIONS.md` item 93).

## Why

The study found that the connections a worm is born with carry nearly the same number of synapses on the left and on the right. It has not found why. One plain candidate is contact. If synapses formed at some rate for each unit of membrane where two cells touch, the side with more contact would have more synapses. Durbin's thesis of 1987 said in words that the number does not depend on the amount of contact. No one has measured how far it does, with a contact measure whose error is known.

Amendment 3 tried this with the authors' contact tables and was withdrawn after its review, never frozen and never run (`REVIEW-amendment-3.md`). The review's main fault was that error in those tables could produce any weak slope. Three things have changed since.

- **A contact measure of our own, with a known precision** (`NOTE-own-contact-measure.md`). Contact is measured from the public segmentation, once on odd sections and once on even sections. In the five test animals and Dataset 6 the two agree with a reliability of 0.922 to 0.993, and the error of the contact share from that agreement is 0.010 to 0.026. On Dataset 6 the agreement with the authors' table bounds the error that the two methods do not share at 0.030 and 0.044. Error that both methods share, from the tracing itself, is not bounded. So the test states in advance how large a shared error would have to be to overturn its main claim (σ_C1, below), and puts that number into the reading.
- **The question is narrowed** to connections with a synapse on both sides. Whether a connection forms at all on the side with more contact is a separate, known matter (Witvliet et al. 2021) and is left out of the primary test.
- **The claim is narrowed.** The test is about how far the count follows the measured contact. No reading names a mechanism.

**What Dataset 6 showed (exploratory).** Among the newborn's connections present on both sides the slope is 0.22 (0.06 to 0.40), where 0 means the count ignores the measured contact. Among the other connections it is 0.34 (0.20 to 0.48). Counts drawn in proportion to the measured contact give about 0.82 under the same rules. The two groups do not differ on raw slopes (0.12, interval −0.12 to 0.35). Correcting for the measured odd against even error changes each slope by less than 0.01.

## What is tested

### Animals

Witvliet Datasets 2, 3, 4, 5 and 8. Dataset 1 defines the newborn's connections, as in the protocol. Dataset 6 is the development animal and is left out of the test.

**Status of these animals.** They are discovery animals for the regularity. No relation between the left-right imbalance of a count and the left-right imbalance of contact has been computed for them with any contact measure. Relations of count to contact across cell pairs have been computed (see "What has been seen").

### The contact measure, fixed before any measuring

- **Method.** In the public segmentation every cell is traced inside its membrane, and neighbours are separated by a band of unlabelled voxels. In each section every trace is grown into that band by at most a reach r, each unlabelled voxel taking the nearest trace. Two cells touch where their grown traces meet. The contact area of a pair is the length of their shared border, summed over sections, times the voxel size and the section thickness. This is the authors' own method with a shorter reach.
- **Reach.** 31 nm, converted to each animal's grid and rounded to whole voxels. That is 6 voxels for Dataset 2 (5.12 nm), 8 voxels for Datasets 3, 4 and 5 (4 nm) and 4 voxels for Dataset 8 (8 nm). Reaches of 18, 49 and 141 nm are measured for sensitivity only.
- **Names.** A cell number takes the name given by the calibration of Amendment 2, which uses the presynaptic cells of hand marks. Cells without such a name are named from the partners of the hand marks around them, by the rule in Appendix A of the note. The rule is checked in each animal on the cells already named, with their names hidden.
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
- **Names.** The hidden-name check is right for at least 85% of the cells checked. The cells checked are those that the rule would name, as Appendix A of the note defines (see "Rulings of the review").

An animal that fails a gate is reported alone and left out of the pool. If fewer than three animals pass, the test is declared **uninformative**.

### Quantities

For a couple with counts x and y (n = x + y) and contact areas A1 and A2.

- **c** is the first copy's share of contact, A1 / (A1 + A2). It is centred at its mean, weighted by n, inside each animal and group.
- **b, the slope.** The count imbalance is x / n minus the share of first copies in that animal and group. b is the slope of the count imbalance on the centred c, through the origin, weighted by n, pooled over the animals.
- **γ, the power across couples.** The slope of log n on log (A1 + A2), with an intercept for each animal. It says how the total grows with contact from one connection to another. It is computed on the couples chosen by rule 1. Over the rehearsal draws that moves it from 0.367 on all couples to about 0.35 in the newborn's connections, and from 0.149 to about 0.18 in the others.
- **Intervals** are the middle 95% of 2,000 resamples of presynaptic cell classes. A class is drawn with all its couples in every animal and in both groups, so that differences between groups are resampled jointly, as the protocol requires.
- **The benchmark of proportional draws, B1.** Counts are drawn again in proportion to the measured contact (binomial, with the couple's real total and p = c), the same rules 1 to 4 are applied, and b is computed. B1 is the mean of b over 200 such draws for the newborn's connections. It is below 1, because leaving out couples with an empty copy trims the largest imbalances. B1 was computed before the freeze and is 0.818. Real counts are tighter than binomial ones, so they lose fewer couples to rule 1, and B1 is if anything too low. That makes C1 harder to pass, which is the safe side. B1 is the following of the measured contact, not of true contact.
- **One half of B1.** The bar of C1 is one half of B1. The value one half was carried over from Amendment 3, where 0.5 was set after the Dataset 6 look. On Dataset 6 the upper limit of b (0.396) lies just under its own half of B1 (0.413).
- **σ_C1, the breakpoint for shared error.** σ_C1 = s_c × √(1 − 2U/B1). U is the upper limit of b. s_c is the n-weighted sd of the centred c over the newborn's primary couples, pooled. σ_C1 is the sd of a shared error in c at which the claim "less than half" would just fail. If 2U/B1 is 1 or more, there is no such error. Its per-side equivalent is σ_C1 / (√2 × mean c(1 − c)), with the mean weighted by n over the same couples. Both are given with an interval that resamples s_c with U held fixed, next to each animal's error bounds from odd against even sections and from the authors' table.

### Hypotheses, on the newborn's connections

- **C1. Weak following.** The interval of b lies entirely below one half of B1.
- **C2. Some following.** The interval of b lies entirely above 0.

### The reading, fixed in advance

- **If C1 and C2 hold.** "Among the newborn's connections present on both sides, the count follows the measured contact. It follows by less than half of what counts drawn in proportion to the measured contact give. A shared error of tracing with an sd of σ_C1 or more in the contact share (about P% of each contact) would also produce this." σ_C1 and P are filled in from the output.
- **If C1 holds and the interval contains 0.** "Among the newborn's connections present on both sides, the count is not shown to follow the measured contact. Following by half or more of what counts drawn in proportion to the measured contact give is excluded."
- **If C1 holds and the interval lies entirely below 0.** "Among the newborn's connections present on both sides, the side with more measured contact holds fewer synapses."
- **If C2 holds and C1 does not.** "Among the newborn's connections present on both sides, the count follows the measured contact. That it follows by less than half of what counts drawn in proportion to it give is not shown."
- **If neither holds.** "Among the newborn's connections present on both sides, the test cannot tell weak from strong following of the measured contact."
- **If fewer than three animals pass the gates.** "Uninformative."

Every reading is about the measured contact. Error of tracing that all section-based measures share is not bounded by this study, and the report says so next to the reading.

### Secondary, each with its direction stated now

None of these changes the reading.

- **Each group's own benchmark.** The other connections get a benchmark made in the same way as B1. It is the mean b of the other connections over the same 200 draws in proportion to contact, and it is 0.624. S1, S2 and S3 divide each group's b by its own benchmark. The reason is that rule 1 trims the two groups differently. The other connections have smaller totals and lose more couples to an empty copy. So when counts in both groups are drawn in proportion to the measured contact, b is 0.818 in the newborn's connections and 0.624 in the others. On raw values S3 would then sit near −0.19 with no difference in following, and its interval left out 0 in 59% of the draws. On scaled values it sits at 0.00 and leaves out 0 in 5.5%. The raw values stay in the output as description.
- **S1.** b over B1, minus γ, in the newborn's connections is below 0. Raw b minus γ is kept as description, because leaving out couples with an empty copy lowers b and not γ.
- **S2.** For the other connections, b over its benchmark, γ, and the first minus the second, as description. Also the contrast of (b over its benchmark minus γ), other minus newborn, as description only. The rehearsal shows that the contrast is about 0.17 whether the counts ignore the measured contact or follow it in proportion (0.170 and 0.171), and 0.145 under the planted slope. That value is the difference in γ between the groups. It comes from the real totals and is already known (see "What has been seen"). The contrast therefore carries no information beyond S3. Dataset 6 gave 0.54 on scaled values.
- **S3.** The difference of b over its group's benchmark, other minus newborn, with the joint class-resampled interval. No direction is stated. The scaling is not linear in the slope for the other connections. When both groups follow by a quarter of the proportional draws, their scaled values differ and scaled S3 sits near −0.03 (rehearsal −0.028). About 52% of the other connections' couples that pass rules 1 and 2 come from Dataset 8 (271 of 524), the animal with the coarsest grid, so S3 partly compares animals. Each animal's S3 is also given in S5, scaled by that animal's own benchmarks. Dataset 6 gave 0.31 (−0.03 to 0.63) on scaled values.
- **S4.** The dispersion of the newborn's connections with an equal split and with a split in proportion to contact. The second minus the first is above 0.
- **S5.** Robustness. Each animal alone, with its S1 and S3 scaled by its own benchmarks. The other three reaches. The authors' table in place of our measure on the same couples. All couples including those with an empty copy. The primary test without couples whose smaller contact is below the 5th percentile of contacts in that animal. The primary test without the 5% of couples with the largest n (c − c̄)² in each animal, where c̄ is the n-weighted mean of c in that animal and group. The primary test on couples whose four cells all have calibration names.
- **S6.** b divided by the reliability, under the lower bound of the error (odd against even sections) and under the upper bound (agreement with the authors' table, if the two methods err independently).

## Rulings of the review

- **Naming ties.** The reading of the names gate on the cells that receive a name is accepted. A tied vote gives no name, so it cannot put a wrong contact into the test. The cells it loses are counted by the coverage gate. This reading was settled after the gate values were seen. It uses no relation between count and contact, so it cannot steer b, C1 or C2, and disclosure is enough. Calibration names alone are not made the primary set, because that would drop AVA, AVB, AVD and AVE, which carry many couples. The calibration-only line is added to S5 instead.
- **The S2 contrast.** Demoting it to description is right. γ needs no split and comes from the real totals, so the contrast is scaled S3 minus a known gap in γ.

## Rehearsal before the freeze

The owner asked on 29 November that no run should fail as the first run of Amendment 2 did. So the rehearsal skips nothing. The synthetic modes replace the real counts when a table is loaded and then run every stage of the test code, down to the written output.

- **Counts drawn with an equal split.** The rule should mostly return "not shown to follow, following by half or more excluded".
- **Counts drawn in proportion to contact.** The rule should return "follows, less than half not shown". This run also gives the two benchmarks.
- **Counts drawn with a planted slope of one quarter of the proportional draws.** The rule should mostly return the first reading.
- **Dataset 6 through the same code** should give the exploratory numbers of the note.

Each synthetic mode is run over 200 draws, and the share of draws giving each reading is recorded. The results are below.

## As built, and checked before the freeze

Everything in this section comes from files under `results/contact2/` and `logs/`. No count of Datasets 2, 3, 4, 5 or 8 was held next to their contact, except the totals and the presence of a synapse on each copy, which decide which couples exist.

### The code

- `code/cm_measure.py <animal>` measures contact. It reads the segmentation and the hand-mark volume and nothing else. Output `results/contact2/measure_<animal>.npz` and `.json`, one row per section and label pair at every reach.
- `code/cm_names.py` names cells by the rule of Appendix A of the note. `code/cm_load.py` forms the totals over all, odd and even sections and builds the couple table. With synthetic counts it drops the real split as soon as the table is built.
- `code/c_gates.py` computes the three gates. Output `results/contact2/v3/gates.json`.
- `code/c_test.py` is the test, version 3. Versions 1 and 2 are kept as `code/c_test_draft1.py` and `code/c_test_draft2.py`. Draft 2 of the naming, loading and gate code is kept as `code/cm_names_draft2.py`, `code/cm_load_draft2.py` and `code/c_gates_draft2.py`. The real mode needs `frozen_amendment5.json`, reads the gates from `results/contact2/v3/gates.json` and the benchmarks from `results/contact2/v3/rehearsal_proportional.json`, and writes `results/contact2/test.json` once.
- `code/c_check_freeze_logic.py` checks the freeze check on scratch files and checks that the real mode stops at once while the plan is not frozen (`logs/c_check_freeze_logic_v3.log`).
- `code/tools/freeze_amendment5.py` writes the freeze record (see "Freeze").

### What changed after the review

- **Fault 1.** σ_C1 and its per-side equivalent are in the primary output (`sigma_C1`), with each animal's error bounds beside them, and σ_C1 fills the first reading.
- **Fault 2.** S1 is read on b over B1 minus γ. Raw b minus γ is description.
- **Fault 3.** The readings are the reviewer's sentences. C1 and C2 are unchanged.
- **Fault 4.** The false sentence under "Status of these animals" is replaced.
- **Fault 5.** The hidden-name check now asks for the 5 votes that the naming rule needs. The gate figures are corrected below. The calibration-only line is in S5.
- **Fault 6.** S6 also gives, as description, the plain Pearson reliability that the gate uses. The leverage line is in S5. Each animal's S3 and S1 are scaled by that animal's benchmarks. The origin of "one half" and the Dataset 6 margin are written down. The 0.076 yardstick is replaced by σ_C1. A limit on 30 nm sections is added.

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

The naming rule is stated in full in Appendix A of `NOTE-own-contact-measure.md`. The first version of the code did not say what happens on a tie, and it broke ties by the order in which Python goes through a set of names. That order changes from one run to the next. On Dataset 6 the same inputs gave 11 added names in one run and 12 (with RID) in another. The first `results/contact2/gates.json` was made with that version. It was set aside and the gates were computed again (`results/contact2/gates.json` as it stands is the second computation). In the rule now used a tie gives no name, and the output is the same under three different hash seeds. After the review the hidden-name check also asks for at least 5 votes, as the giving rule does. That changes which cells are checked and no name that is given. The gates were computed a third time into `results/contact2/v3/gates.json`. Coverage and reliability are the same to every digit, and every animal passes as before.

### The gates

From `results/contact2/v3/gates.json`, with the hidden-name check of version 3.

| Animal | Newborn couples, rules 1 and 2 | Pass rules 3 and 4 | Coverage | Reliability | Error sd of c | Names checked | Right, ties left out | Tied | Right, ties counted wrong | All gates |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Dataset 2 | 226 | 218 | 0.965 | 0.958 | 0.021 | 43 | 1.000 | 3 | 0.935 | pass |
| Dataset 3 | 206 | 202 | 0.981 | 0.922 | 0.026 | 43 | 1.000 | 6 | 0.878 | pass |
| Dataset 4 | 232 | 222 | 0.957 | 0.968 | 0.022 | 56 | 0.982 | 6 | 0.887 | pass |
| Dataset 5 | 247 | 232 | 0.939 | 0.989 | 0.012 | 48 | 0.979 | 2 | 0.940 | pass |
| Dataset 8 | 266 | 246 | 0.925 | 0.993 | 0.010 | 41 | 0.976 | 5 | 0.870 | pass |
| Dataset 6 (development) | 243 | 234 | 0.963 | 0.981 | 0.014 | 52 | 0.942 | 6 | 0.845 | pass |

**Ties in the hidden-name check, both versions.** In draft 2 the check did not ask for 5 votes (`results/contact2/gates.json`). There, with ties left out, the share right was 0.979, 1.000, 0.983, 0.980 and 0.976 in Datasets 2, 3, 4, 5 and 8, and 0.943 in Dataset 6. With ties counted as wrong it was 0.80 to 0.92 (0.797, 0.807, 0.838, 0.925 and 0.870, and 0.833 in Dataset 6). Datasets 2, 3 and 4 would then have failed the names gate, and Dataset 6 too. In version 3, with the 5-vote condition, ties counted as wrong give 0.870 to 0.940 in the test animals and none would fail. Dataset 6 would fail at 0.845. The gate is read with ties left out, as the review ruled.

### Interpretations of the plan made in the code

- **Rounding.** Reaches are rounded to the nearest whole voxel, with halves rounded up. That matters for 18 nm on the 4 nm grid (4.5 becomes 5).
- **The precision gate** uses the plain (unweighted) Pearson correlation of c from odd and from even sections, over the newborn's primary couples with contact on both sides in both halves.
- **S6** uses a reliability weighted by n and centred in each animal, because b is weighted and centred that way. The plain Pearson reliability of the gate is given beside it as description.
- **S4.** The "equal split" uses a binomial chance with p equal to the share of first copies in that animal and group, as in the earlier test code, not p = 1/2.
- **The 5th percentile of S5** is taken in each animal over both contacts of every primary couple, both groups together.
- **The other reaches of S5** apply rule 4 again at each reach, with the same names. The couple sets can differ by a few couples.
- **The upper bound of S6** is a reliability of r squared, where r is the correlation of our c with the authors' c, weighted by n and centred in each animal, over couples with the authors' contact on both sides.
- **σ_C1.** The mean of c(1 − c) in its per-side form is weighted by n. Its interval resamples s_c and holds U fixed.
- **Synthetic draws** use p = 1/2 for couples whose c is not defined. Rules 3 and 4 remove those couples in any case.
- **The pool** is read from `results/contact2/v3/gates.json`. In the real mode the gates are computed again from the real counts, and the test stops if coverage or reliability differs from that file.
- **Each animal alone** resamples the classes of that animal.

### Benchmarks

From 200 draws in proportion to contact over the five animals (`results/contact2/v3/rehearsal_proportional.json`), B1 is 0.818 for the newborn's connections and the benchmark for the others is 0.624. Versions 1, 2 and 3 of the code give the same B1 to every digit. The benchmarks of each animal alone, newborn and other, are 0.639 and 0.241 (Dataset 2), 0.655 and 0.343 (Dataset 3), 0.766 and 0.507 (Dataset 4), 0.811 and 0.521 (Dataset 5), and 0.923 and 0.689 (Dataset 8).

### Rehearsal, version 3

Every stage ran for every draw, down to a full output file for the first draw. All three modes pooled the five animals. The mean b of each group is the same as in versions 1 and 2 to every digit.

| Counts drawn | Mean b, newborn (sd) | Mean b, other | Follows, less than half | Not shown, half excluded | More contact, fewer synapses | Follows, less than half not shown | Cannot tell |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Equal split | 0.001 (0.048) | −0.001 | 3% | 94% | 3% | 0% | 0% |
| In proportion to contact | 0.818 (0.052) | 0.624 | 0% | 0% | 0% | 100% | 0% |
| Planted, a quarter of the proportional draws | 0.202 (0.048) | 0.136 | 97.5% | 1% | 0% | 1.5% | 0% |

The shares match those of version 2 once the readings are mapped onto the old ones. The old "not shown" (97% under an equal split) is now split into its two new sentences (94% and 3%). The old "not confirmed" is now "follows, less than half not shown".

| Counts drawn | S1 scaled, mean (raw) | S3 scaled, mean (interval leaves out 0) | S2 contrast scaled, mean | σ_C1, mean when defined (share of draws where defined) |
| --- | --- | --- | --- | --- |
| Equal split | −0.353 (−0.353) | −0.003 (6.5%) | 0.170 | 0.083 (100%) |
| In proportion to contact | 0.652 (0.470) | 0.000 (5.5%) | 0.171 | none (0%) |
| Planted | −0.107 (−0.151) | −0.028 (6%) | 0.145 | 0.049 (98.5%) |

Under the planted slope the scaled S1 (−0.107) is close to its true value (0.25 − 0.353 = −0.10), where the raw S1 (−0.151) is not, as the review found.

### Dataset 6 through the test code

Real counts, development animal (`results/contact2/v3/dataset6_through_c_test.json`). There are 234 newborn and 134 other primary couples.
- **Slopes.** b is 0.220 (0.060 to 0.396) and 0.344 (0.209 to 0.482). These match the note.
- **Breakpoint.** Dataset 6's own B1 is 0.825, so its half is 0.413. σ_C1 is 0.016 (0.014 to 0.019), about 5% of each contact. Dataset 6's own error bounds are 0.012 from odd against even sections and 0.027 from the authors' table. The claim "less than half" on Dataset 6 alone would not survive a shared error as large as the bound from the authors' table.
- **Secondaries.** S1 scaled is −0.137 (−0.337 to 0.080), against −0.184 raw. S3 scaled is 0.305 (−0.030 to 0.627). On calibration names only (192 and 117 couples) b is 0.208 and 0.303. Without the top 5% by leverage (225 and 124 couples) b is 0.194 (−0.003 to 0.387) and 0.399.
- **Reading.** With one animal the rule reads "Uninformative." Without the three-animal rule C1 and C2 would both hold.

### The real-mode path

The real branch of `code/c_test.py` was run end to end once in a scratch folder on Dataset 6, with its real counts, the freeze check replaced by a stub, the pool forced to Dataset 6 and every output sent to the scratch folder. It wrote its output without error. Its gate check against the gates file gave no difference, and b was 0.2201, as in the saved file. No test animal's counts were loaded.

### Wall-clock times and memory

Measuring took 220, 98, 300, 555, 1,192 and 1,120 seconds for Datasets 6, 2, 3, 4, 5 and 8, about 58 minutes in all, one animal at a time. The gates took 1 to 2 seconds. The version 3 rehearsals took 40 seconds each, and Dataset 6 through the code 15 seconds. A full pass of the test code over the five animals used 0.18 GB of memory at its peak.

## What has been seen of the test animals

- The C4 look of 29 November fitted synapse number against the authors' contact area across pairs of cells in every animal, and computed dispersions by thirds of density and of area.
- The scrambled runs of the withdrawn Amendment 3 printed numbers of couples and dispersions of hand counts within bands of the authors' contact area.
- The reviewer of Amendment 3 compared contact ratios between animals, without counts.
- For this amendment, contact was measured with our method in the five animals, and their contact tables exist on disk. The three gates were computed and are given above. They use counts only to decide which couples exist. That includes how many of the newborn's couples have a synapse on both copies in each animal (226, 206, 232, 247 and 266), and how many of the other connections' couples do (31, 40, 73, 109 and 271).
- **γ from the real totals.** The rehearsals use the real totals with synthetic splits, so γ, which needs no split, comes from the real totals and our contact. Over all couples of the five animals that pass rules 2 to 4, γ is 0.367 (0.27 to 0.47) in the newborn's connections and 0.149 (0.098 to 0.209) in the others. On the primary couples, whose selection by rule 1 changes with each synthetic draw, its mean over the draws is 0.348 to 0.354 and 0.177 to 0.181. These were printed and saved. The values of each animal alone are saved in the first-draw output files of the rehearsals. One of them was printed while checking the code, for Dataset 8 in the first planted draw (0.49 in the newborn's connections and 0.19 in the others). S1, S2 and the γ parts of S5 are therefore not prospective for γ.
- The synthetic rehearsals, with their benchmarks (0.818 and 0.624, and those of each animal alone), all come from real totals, real contact and drawn splits. So does σ_C1 in the rehearsals.
- No slope, correlation or dispersion that relates a real count imbalance to a real contact imbalance has been computed for Datasets 2, 3, 4, 5 or 8, with the authors' tables or with our measure.

## Limits stated now

- **One laboratory and hand counts.** The counts are the authors'. The machine experiment speaks to the regularity and not to this slope.
- **Shared tracing error is not bounded.** Our measure and the authors' use the same tracing. Odd against even sections and the agreement of the two methods bound the other kinds of error. σ_C1 says how much shared error the main claim can bear.
- **Present on both sides only.** The primary test says nothing about which side a connection forms on.
- **Total contact may not be the contact that matters.** Synapses may be able to form on part of a contact only. A weak slope on total contact does not rule out a strong slope on that part.
- **A synapse adds contact of its own**, which pushes slopes up. A weak slope is therefore weak in spite of it.
- **The newborn's connections are defined by one animal**, as everywhere in this study.
- **Dataset 3 is the closest to the precision gate.** Its odd against even reliability is 0.922, against a gate of 0.90.
- **Dataset 8 has the coarsest grid.** At 8 nm the 31 nm reach is 4 voxels and bridges 49% of the gaps between cells, the fewest of the six animals. Its reliability is still 0.993.
- **Odd against even is a weaker check on thin sections.** Datasets 3, 4, 5 and 8 have 30 nm sections, against 50 nm in Datasets 2 and 6. Neighbouring halves share more there, so their odd against even reliability says less about error.
- **The bar of one half and the leverage.** One half of B1 comes from a value set after the Dataset 6 look. The review found that the top 5% of couples carry 31% to 39% of the slope's denominator in each test animal, from contact and totals only. S5 shows the test without them.
- **The idea came from Dataset 6** after a withdrawn plan and one exploratory note. The test animals played no part in it.

## Freeze

The freeze is recorded by `code/tools/freeze_amendment5.py`, run once by the hub, into `frozen_amendment5.json`. `FROZEN.md` gets a line for it. The tool refuses to run if the record or `results/contact2/test.json` exists, or if `AMENDMENT-5.md` is not byte-identical to this file. It pins this plan under both names, draft 2, both reviews, the note, the protocol and `requirements.txt`. It pins all measuring, naming, loading, gate and test code with every kept draft, `code/c5/` and `code/c5x/`, the freeze check rehearsal and the tool itself. It also pins the note's exploratory scripts and outputs, the measured contact of the five animals and Dataset 6, every gates file, every rehearsal output (versions 1, 2 and 3), the outputs of Dataset 6 through the code, the logs of those runs, and every raw file the test reads. Those raw files are the authors' synapse list and hand-mark records, the neuron list, their contact tables and the calibration files that give the names. A dry check found every file that a full pass of the test code opens inside the record, and the test's own freeze check passed on that record. The test refuses to run without that record and refuses to overwrite its result.
