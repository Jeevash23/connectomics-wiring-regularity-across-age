# C5. Our own contact measure on Dataset 6 (29 November 2026, exploratory)

**Label.** Everything in this note is exploratory. It uses Witvliet Dataset 6 only, the development animal. No volume, count or contact table of Datasets 2, 3, 4, 5 or 8 was opened. Dataset 1 enters only through the newborn's connections, as everywhere in the study. Every number below comes from the four JSON files under `results/exploratory/contact_measure/`.

## In short

- **The plan is possible.** The segmentation is dense where it matters. Cells are traced inside their membranes, and every neighbour is separated from its neighbour by a thin band of label 0. With names taken from the hand marks, our measure covers 96% of the newborn's couples and 88% of the others (the authors' table covers 100% and 96%).
- **The error of our measure from section to section is small.** Odd and even sections give a split-half reliability of 0.98 in both groups. The implied error sd of c is 0.014 for the newborn's connections and 0.022 for the others. That is 18% and 28% of the 0.076 the review said would explain the lead. This is a lower bound.
- **The best upper bound on disk is 0.030 and 0.044.** That is what the agreement of our c with the authors' c allows if the two methods' errors are independent. The authors' table and our measure agree on c with a correlation of 0.96 and 0.97. Both are well below 0.076. What no data on disk can bound is error in the tracing itself that both methods share.
- **The split by blocks of 8 sections is not an error estimate.** Its agreement falls steadily as the blocks grow and turns negative for blocks of 16 and 32. This is the shape of real structure along the sections (a contact occupies about 20 to 30 sections, and the left and right copies sit at different depths), not of error.
- **The exploratory re-run.** On couples with a synapse on both copies, our measure gives slopes of 0.22 (0.06 to 0.40) for the newborn's connections and 0.34 (0.20 to 0.48) for the others. Correction for attenuation changes them by less than 0.01. The difference between the groups is 0.12 (−0.12 to 0.34). Against the across-couple exponent, the newborn's slope lies below it (0.22 against 0.40) and the others' lies above it (0.34 against 0.17).
- **Recommendation.** A fair frozen test of "does the count follow contact" can be built on this measure. Measurement error is not what limits it. The measurement takes about 2 to 20 minutes of laptop time per animal.

## 1. What was built

### The segmentation

The first look at one section showed what label 0 is (`code/contact_measure_dataset6.py`, header). Every cell is traced inside its membrane. Between two neighbouring traces there is a band of label 0, usually 3 to 10 voxels wide (about 20 to 60 nm). Outside the nerve ring the block is label 0 as well. Direct contact between two labels almost never happens. Over all 320 sections, 0.08% of the label-0 runs between two different labels are 0 voxels wide, 0.3% are at most 1 voxel wide and 1.3% at most 2. The median run is 8 voxels. Sections 84 and 308 to 319 are empty (13 sections).

So the plan's first idea, 4-neighbour adjacency allowing a gap of only 0, 1 or 2 voxels, does not work. Growing each trace by 0, 1 or 2 voxels (gaps of up to 0, 2 or 4 voxels bridged) finds 0.07%, 1.3% and 18% of the border found at a reach of 23 voxels. It would measure only where the tracer happened to draw two traces almost touching.

### The measure

Each trace is grown into label 0, in the plane of its own section, by at most r voxels. A voxel of label 0 within r of a trace takes the label of the nearest trace (Euclidean distance). Two cells touch where their grown traces meet, which happens across gaps of up to about 2r voxels. This is the authors' method (Witvliet et al. 2021, Methods, two-dimensional dilation of every traced segment across extracellular space, with a reach of 70 pixels, 140 to 280 nm) with the reach as a parameter. In every section and for every pair of labels, the border length is the number of 4-neighbour voxel adjacencies between the two grown labels. Area is length × 6.144 nm × 50 nm. A 4-neighbour count overstates a slanted border, by about 40% at 45 degrees and about a quarter on average. That largely cancels in c, which is a ratio.

Reaches of 0, 1, 2, 3, 4, 5, 6, 8, 12 and 23 voxels were measured in one pass. The total border length grows quickly up to about 5 voxels and slowly after (72% of the total at 23 voxels is reached at 5, and 87% at 8).

**Primary reach r = 5 voxels (31 nm).** It bridges gaps of up to about 10 voxels (61 nm), which holds the bulk of the membrane-to-membrane band. It was fixed from the gap widths and the border totals of one 16-section chunk, before anything was computed with counts. Reaches 3, 8 and 23 are reported as sensitivity. 23 voxels (141 nm) is the low end of the authors' reach.

Each total is kept per section, so any split can be formed later. The totals over all sections, odd sections, even sections, and sections in alternating blocks of 8 are built from that.

### Names

The calibration of the machine experiment named 154 segmentation labels from the presynaptic hand marks they hold. Cells that are mostly postsynaptic in the block had no name. The missing ones that matter are AVA, AVB, AVD, AVE, RIP, SIA and SIB. These are named here from the postsynaptic names of the hand marks they surround. For an unnamed label, every hand mark whose 16-voxel shell gives the label at least 10% of its voxels votes with its postsynaptic names, leaving out names already given. A name is given if it gets at least 5 votes and the label sits beside at least half of all marks that list that name. Checked on the 56 already named cells whose top vote reaches half of the marks listing them, with their names hidden, it returns the right name for 94.6%. It adds 11 cells (AVAL, AVAR, AVBL, AVBR, AVDL, AVEL, AVER, RIPL, RIPR, SIAVL, SIBDR), each with a purity of 0.86 to 1.0. AVDR, SIAD, SIAVR, SIBDL and SIBV stay unnamed.

### Couples

These are the couples of the protocol, with counts from the authors' hand annotation of Dataset 6. A couple is used if it shares no cell, holds two or more synapses and has our contact above zero on both copies. Couples whose two copies touch the same unordered cell pair are left out, as the review asked (fault 8). That removes 3 newborn and 5 other couples.

## 2. How precise it is

### Split-half precision (lower bound)

c is computed from the odd sections and from the even sections of the primary measure. The reliability of the full measure is the Spearman-Brown step of their correlation, 2r / (1 + r). The error sd of c is the sd of c times the square root of one minus that reliability. The sd of the half differences divided by two gives the same value to the third decimal in every row.

| Couples | Group | Couples used | sd of c | Odd/even correlation | Reliability | Error sd of c | Share of 0.076 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| All measurable | newborn | 248 | 0.107 | 0.968 | 0.984 | 0.014 | 0.18 |
| All measurable | other | 159 | 0.171 | 0.966 | 0.983 | 0.022 | 0.28 |
| Synapse on both copies | newborn | 234 | 0.099 | 0.962 | 0.981 | 0.014 | 0.18 |
| Synapse on both copies | other | 132 | 0.156 | 0.960 | 0.979 | 0.022 | 0.28 |

The two groups have the same reliability. The others have a larger error in absolute terms and a larger spread, in about the same proportion.

**Does the method see error when there is some?** Independent log-normal noise was put on every section's border length and the estimate compared with the true added error (`extra.json`, 20 repeats each). With noise sd 0.3, 0.6 and 1.0 the added error sd of c was 0.023, 0.049 and 0.087. The split-half estimates were 0.028, 0.050 and 0.085, which include the measure's own base of about 0.014 to 0.022. So the estimate finds error that varies from section to section.

**Why it is only a lower bound.** Odd and even sections share the tracing, the tracer's habits and the cells' shapes. Neighbouring sections are 50 nm apart, so a tracing error that runs over several sections, a merged or missing branch, or a habit of drawing a boundary in a certain way falls into both halves alike. The odd/even split sees only error that is independent from section to section.

### Upper-bound evidence

**Agreement with the authors' table.** This is a different method (a reach of 70 pixels, whole nerve ring, their own handling of cell bodies and artefacts) on the same tracing.

| Group | Couples | Correlation of c | sd of c, ours | sd of c, authors | sd of difference | Bound on our error if independent | Each error if equal and independent | Correlation of log summed area |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| newborn | 248 | 0.959 | 0.107 | 0.093 | 0.032 | 0.030 | 0.022 | 0.973 |
| other | 162 | 0.967 | 0.171 | 0.150 | 0.047 | 0.044 | 0.033 | 0.984 |

The bound is the sd of our c times the square root of one minus the squared correlation. It is an upper bound on the error that the two methods do not share. It is also, read the other way, a bound on the error of the authors' table relative to ours. That answers part of the review's fault 1. Whatever separates the authors' table from a careful second measure on the same tracing is at most about 0.03 to 0.05 in c, not 0.076.

**Sensitivity to the reach.** Against the primary reach of 5 voxels, c at reach 3, 8 and 23 has correlations of 0.964, 0.988 and 0.971 in the newborn's connections and 0.974, 0.987 and 0.961 in the others. The sd of the difference is 0.036, 0.018 and 0.027 (newborn) and 0.050, 0.031 and 0.050 (other). This is uncertainty in what "contact" means more than error. A reach of 31 nm counts close membrane apposition. A reach of 141 nm counts neighbours across wider spaces. The spread of c shrinks as the reach grows (newborn 0.121, 0.107, 0.097 and 0.095 at reach 3, 5, 8 and 23). Even counted as error, it is below 0.076.

**The split by alternating blocks of 8 sections.** It gives a half correlation of 0.10 (newborn) and 0.31 (other), which would mean an error sd of 0.09 and 0.11. That is not an error. The agreement falls steadily with block size.

| Block size (sections) | 1 | 2 | 4 | 8 | 16 | 32 |
| --- | --- | --- | --- | --- | --- | --- |
| Half correlation, newborn | 0.968 | 0.893 | 0.584 | 0.095 | −0.335 | −0.421 |
| Half correlation, other | 0.966 | 0.937 | 0.723 | 0.306 | −0.188 | −0.278 |

Error that is independent between sections would give the same agreement for every block size. A contact here occupies a median of 43 sections in the newborn's connections (effective number 28) and 28 in the others (effective 19). A block of 8 sections takes a few slabs of each contact. The negative values at 16 and 32 show that the left and right copies of a couple sit at different depths in the block (the sections cut the ring at a slant). A large block then gives one half more of the left copy and the other half more of the right copy. The alternating-blocks split thus compares different parts of the contact, and its disagreement is real structure. It cannot be read as error of the total, and a correction for attenuation from it is meaningless (it gives slopes with intervals from about −14 to +14).

**What stays unbounded.** Error in the tracing that runs over many sections and that both methods share. Examples are a branch given to the wrong cell or a boundary drawn consistently too far one way. Nothing on disk measures it. An independent segmentation of the same images would, and none is on disk.

## 3. Agreement with the authors' table

Over all pairs of the 166 named neurons that are in both tables, 3,659 pairs touch in both, 11 touch in ours only and 784 in the authors' only. For pairs touching in both, the correlation of log area is 0.942. Our areas are a median 0.62 of theirs, with an sd of the log ratio of 0.58. At reach 23 the correlation is 0.960, 4,299 pairs touch in both and ours are 0.90 of theirs. The pairs only they see are expected from their larger reach, from sections outside our block (our block holds sections 0 to 319, where every hand mark lies) and from their treatment of cell bodies.

For the study's couples, c correlates 0.959 and 0.967 between the two measures, and log summed area 0.973 and 0.984 (table above). We can measure both sides for 248 of 258 newborn couples (96%) and 162 of 184 others (88%). The authors' table gives 258 (100%) and 176 (96%). Of the couples we miss, 9 newborn and 12 others have an unnamed cell, and 1 and 10 have no contact on one side in our block.

## 4. Contact near the synapses (feasibility)

For each copy of a couple with a synapse on both copies (368 couples), contact was summed over the sections within k of that copy's hand marks. A copy with no synapse has no window, so this works only for two-sided couples.

| Window | Measurable on both copies | Median share of total contact in the window | Correlation of log near with log total | Correlation of c near with c total | sd of c near |
| --- | --- | --- | --- | --- | --- |
| k = 2 | 366 (99.5%) | 0.58 | 0.77 | 0.61 | 0.172 |
| k = 2, synapse sections left out | 344 (93%) | 0.18 | 0.69 | 0.50 | 0.192 |
| k = 5 | 366 (99.5%) | 0.77 | 0.84 | 0.70 | 0.158 |
| k = 5, synapse sections left out | 351 (95%) | 0.31 | 0.72 | 0.55 | 0.189 |

It can be measured for nearly every two-sided couple. Most of a contact lies near its synapses.

**Circularity.** There are two kinds. First, a synapse adds contact of its own. That effect is small here. In sections holding a mark of the pair, contact per section is a median 1.05 times that of neighbouring sections without one (quartiles 0.91 and 1.36, 2,772 sections). Second, and larger, the window is chosen by where the synapses are. A copy with more synapses, or more spread-out synapses, gets a wider window and so more contact. That alone gives a positive slope of count on near contact. Leaving out the synapse's own sections removes the first kind but not the second. A fairer form would use a window of fixed width on each copy, centred on the middle of that copy's marks, so that the window does not grow with the count. That was not computed here. No slope on near contact was computed.

## 5. Exploratory re-run of the lead on Dataset 6

Couples with a synapse on both copies (review fault 2), primary measure. b is the slope of `k_test.py` `parts()` and `stats()`, with c centred at its n-weighted mean in each group (fault 7). The correction divides b by the n-weighted odd/even reliability of the group. γ is the slope of log total synapses on log summed contact across couples (fault 4). Intervals come from 2,000 resamples of presynaptic cell classes, with everything recomputed inside each resample. The difference between groups resamples the classes jointly over both groups (fault 5).

| | Newborn's connections | Other connections | Other minus newborn |
| --- | --- | --- | --- |
| Couples (classes, synapses) | 234 (51, 2,238) | 134 (51, 585) | |
| b as measured | 0.220 (0.061 to 0.397) | 0.344 (0.198 to 0.481) | 0.124 (−0.117 to 0.338) |
| Reliability used | 0.979 | 0.979 | |
| b corrected (odd/even) | 0.225 (0.062 to 0.406) | 0.351 (0.202 to 0.491) | 0.126 (−0.119 to 0.348) |
| b corrected (bound from the authors' table) | 0.254 (0.065 to 0.478) | 0.377 (0.225 to 0.534) | 0.123 (−0.159 to 0.376) |
| γ, across couples | 0.404 (0.298 to 0.524) | 0.170 (0.077 to 0.258) | −0.233 (−0.395 to −0.077) |
| b − γ | −0.184 (−0.364 to 0.011) | 0.174 (0.020 to 0.335) | 0.357 (0.107 to 0.581) |

Other readings from the same files.
- **The authors' table on the same couples** gives b of 0.262 (0.080 to 0.467) and 0.383 (0.204 to 0.545), and γ of 0.456 and 0.198. This matches the hub's check of item 83 (0.27 and 0.38).
- **Other reaches.** b is 0.171, 0.236 and 0.230 (newborn) and 0.284, 0.383 and 0.360 (other) at reach 3, 8 and 23. The smallest reach gives the lowest slopes in both groups, as a noisier or narrower contact would.
- **All couples, empty copies included.** b is 0.247 (0.063 to 0.444) and 0.565 (0.380 to 0.732). The gap between the groups there is mostly formation, as the review found.
- **The review's σ\* for our measure.** The equal error sd of c at which the corrected two-sided slopes of the two groups become equal is 0.055 (interval 0 to 0.084, with no positive solution in 16% of resamples because the difference itself is not established). Our bounds of 0.014 and 0.030 for the newborn's connections lie below it.
- **Why 0.076 does not apply to our measure.** The n-weighted sd of our c among two-sided newborn couples is 0.082. An error of 0.076 would leave a true spread of about 0.03, and the correction would blow up (b corrected 1.49, interval 0.22 to 20.9). The odd/even and cross-method evidence say the error is far smaller than that.

**What this says, exploratory and on one animal.** Random measurement error cannot explain the slopes. With our measure the error from section to section is tiny, and the correction is negligible. On two-sided couples the newborn's and the other connections' slopes are not shown to differ. Both are well below 1 and above 0. Against the exponent γ, the newborn's slope lies below it and the others' above it, and that contrast has an interval above zero. γ is an across-couple quantity confounded by cell identity, as the review noted. This contrast was not planned before the look and is a lead only.

## 6. What was run

All from the study folder, with `.venv/bin/python -I -B` (no bytecode written).

1. One chunk (sections 160 to 175) was looked at in the memory cage (`MemoryMax=6G`) to see what label 0 is, with pictures and gap widths written to the session's scratch folder only.
2. `code/contact_measure_dataset6.py --test <scratch folder>` on one chunk (22 s), then the full pass as the unit `c5-contact-measure` (`MemoryMax=6G`, `MemorySwapMax=2G`, `TasksMax=256`, log `logs/contact_measure.log`). 251 s, with memory at about 1.1 GB when checked during the run. It wrote `results/exploratory/contact_measure/pass1_pairs.npz` (border length per section, pair and reach) and `pass1_sections_and_marks.json` (gap widths, the cells under and around every hand mark). The unit has ended. Nothing was left running.
3. `code/contact_measure_analysis.py` (cage, 1.4 s). Names, couples, precision, agreement, near-synapse contact, the re-run. Wrote `analysis.json` and `couples_dataset6.csv` (one row per couple, with both measures and every split).
4. `code/contact_measure_extra.py` (cage, under 1 s). Written after the first read of `analysis.json`, to interpret the blocks split. Agreement by block size, sections per contact, the injected-noise check and the joint-resampled difference between groups. Wrote `extra.json`.
5. `code/contact_measure_bounds.py` (cage, under 1 s). σ\* and the slopes corrected under each error bound. Wrote `bounds.json`.

Each script refuses to overwrite its outputs. No existing file was changed. The choices fixed before the first run of `contact_measure_analysis.py` are listed in its header. The reach, the couple filters, the centring and the correction were not changed after any result was seen. Steps 4 and 5 add checks and change no earlier number.

## 7. Recommendation

**Can a fair, frozen test be built on this measure for the other animals?** Yes. On Dataset 6 the measure covers nearly all the study's couples. Its section-to-section error is under a third of what the review's error explanation needs, and the method-specific error is at most about 0.03 to 0.04. Measurement error is no longer the reason the question cannot be answered. Two smaller findings matter for the design. First, the authors' tables agree with ours to within that bound, so their error is not the unknown the review feared, at least on Dataset 6. Second, the lead on two-sided couples is small. A test should be powered for a difference of about 0.1 to 0.15 in b, or for the b − γ contrast.

**What it would need, all fixed before any count of a test animal meets its contact.**
- The measure fixed in physical units. Reach 31 nm as primary, with 18, 49 and 141 nm as sensitivity, converted to each animal's grid (4, 5.12 or 8 nm pixels, 30 or 50 nm sections). The gap widths of each animal should be checked against that reach as a gate, without counts.
- The naming rule as here, with its hidden-name check reported per animal and a floor on coverage (for example 85% of couples measurable).
- Precision per animal as a reported gate. That means the odd/even error sd of c, the agreement with that animal's authors' table, and σ\* against those bounds. A fixed rule says what happens if an animal's error is large.
- The design fixes of the review. Two-sided couples as primary (fault 2), centring per animal and group (fault 7), same-pair couples out (fault 8), γ as the benchmark with b − γ reported (fault 4), joint class resampling of the difference (fault 5), and no matching that hangs on one order (fault 6). A robustness line drops couples with tiny contact on one side (fault 9).
- If near-synapse contact is used at all, windows of fixed width on each copy, with the synapse's own sections left out.
- A plain statement that error in the tracing shared by all section-based measures remains unbounded.
- A fresh review before the freeze, as with every plan here.

**How long it would take.** Pass 1 took 251 s for Dataset 6's block of 2.1 billion voxels. Time scales with block size. From the block sizes in `code/c5x/animals.py`, that is about 2 minutes for Dataset 2 (1.1 billion voxels), 3 to 4 for Dataset 3 (1.8 billion), 6 for Dataset 4 (3.0 billion), and about 18 to 20 each for Datasets 5 and 8 (9.4 and 9.1 billion). The total is under an hour of laptop time if each animal's segmentation chunks are on disk in the same form, which was not checked here because those folders were not to be opened. Memory stays within the 6 GB cage (the largest chunk pair is about 2 GB). The analysis takes seconds. Our own work would be about one to two hours to generalise the scripts to the other grids, write the plan and run the scrambled checks. After that come the fresh review and the owner's decision, which are the real waits.

## Appendix A. The naming rule, stated exactly (added 30 November 2026 for Amendment 5)

This section was added after the note above was accepted. It states the rule of section 1 ("Names") in full so that the plan can cite it. Nothing above was changed.

**A fault found while writing this.** The first version of the rule (`name_cells` in `code/contact_measure_analysis.py`, kept unchanged) did not say what happens on a tie, and its code broke ties by the order in which Python goes through a set of names. That order changes from one run to the next. On Dataset 6 the same inputs gave 11 added names in one run and 12 (with RID) in another. The numbers of sections 1 to 5 come from one run with 11 added names. The rule below resolves every tie by a stated rule. It is `code/cm_names.py`, used by `code/cm_load.py` for every animal, and it gives the same output under any hash seed (checked with three seeds).

**Inputs.** The calibration's names (a segmentation label takes the presynaptic name of the hand marks it holds). The measuring output for every hand mark. The authors' records of the hand marks, which give each mark's presynaptic name and its postsynaptic names.

**The shell of a mark.** In every section that holds the mark, the voxels within k voxels in the plane of the mark's own voxels, not counting the mark's voxels and label 0. k is the largest distance of the machine experiment's partner rule on that animal's grid. That is 16 voxels on Dataset 6 (98 nm), 19 on Dataset 2, 25 on Datasets 3, 4 and 5, and 12 on Dataset 8. The shell voxels of all the mark's sections are added up per label.

**Which marks a label surrounds.** A label surrounds a mark if it holds at least 10% of that mark's shell voxels.

**The vote.** For a label without a calibration name, every mark it surrounds gives one vote to each distinct postsynaptic name of that mark. Names already given by the calibration and the mark's own presynaptic name do not take votes. The name with most votes is the candidate. If two or more names share the most votes, there is no candidate and the label stays unnamed.

**When the name is given.** All three must hold.
- The candidate has at least 5 votes.
- The votes are at least half of all hand marks in the animal that list that name as postsynaptic (recall at least 0.5).
- The name is a neuron of the nerve ring list (`_neurons.csv`).
If two labels win the same name, the one with more votes takes it. If their votes are equal, neither takes it.

**The hidden-name check.** Every label with a calibration name votes in the same way, with no names left out. A label is checked if its calibration name is listed as postsynaptic by at least 5 hand marks, its most-voted name is unique, and that name reaches a recall of at least 0.5. The check reports the share of checked labels whose most-voted name is their calibration name. A label whose top vote is tied is not checked, because under the rule a tie gives no name and so cannot give a wrong one. The number of such labels, and the share right if they were counted wrong, are reported beside the check. This choice was made on 30 November after seeing both versions in the six animals. Counted as wrong, ties give 0.80 to 0.93. Left out, they give 0.94 to 1.0 (`results/contact2/gates.json`). The choice is reported to the hub as an interpretation of the plan, and the hub accepted it with full disclosure.

On Dataset 6 the deterministic rule adds the same 11 cells as section 1 (AVAL, AVAR, AVBL, AVBR, AVDL, AVEL, AVER, RIPL, RIPR, SIAVL, SIBDR). Its check covers 53 labels, 94.3% right, with 7 tied labels not checked.

**Change after the review of Amendment 5, draft 2 (30 November 2026).** The review (fault 5) noted that the hidden-name check did not ask for the 5 votes that the giving rule needs. It now does. A calibration-named label is checked only if its most-voted name is unique, has at least 5 votes and reaches a recall of at least 0.5. A tied label is counted beside the check only if its tied votes meet the same two conditions. This changes which labels are checked and no name that is given. On Dataset 6 the check now covers 52 labels, 94.2% right, with 6 tied labels not checked (`results/contact2/v3/gates.json`). The draft 2 version of the code is kept as `code/cm_names_draft2.py`.
