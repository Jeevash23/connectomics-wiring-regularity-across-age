# C5. Is the wiring a worm is born with more regular than chance? Protocol

Written on 29 November 2026 by the hub, at the owner's word to start this study. A first draft was reviewed by a separate reader, who found it not ready (`REVIEW-before-freeze.md`). This is the second draft, written after that review. A second pass by the same reader found one more fault in it and asked for some rewording, and both are done in this text. `REVIEW-answers.md` says what was changed for each finding. The freeze record is `FROZEN.md`. Later changes are dated entries in `AMENDMENTS.md`.

## 1. Background

**The measure.** Take the left and right copies of one connection in one animal. If every synapse of the pair landed on one copy or the other by chance at a shared rate, the split would be binomial. The dispersion D is the observed variance of the split over the binomial variance. D = 1 is chance. Below 1 the copies are more alike than chance.

**The discovery animals.** The eight worm nerve rings of Witvliet et al. 2021, from birth to adult. They produced every hypothesis here, so they cannot test any of them. All numbers in this section are exploratory (`results/discovery_core.json`).

**The first reading, and why it was dropped.** A first look found D near 0.4 in the youngest animals and near 1 in the adults for connections with few synapses, and read this as regularity that fades with age. The reviewer showed that a fixed regular core, diluted with age by weak connections that sit on one side, gives the same numbers. The window of totals from 2 to 16 used in that look also left out the most regular adult connections. That window is dropped.

**The second reading.** Connections were split by whether they exist in another, newborn animal. A connection is "in the newborn" if it has a synapse on either copy in the animal imaged at birth.

| Animal (age in hours) | 2 (5) | 3 (8) | 4 (16) | 5 (23) | 6 (27) | 7 (adult) | 8 (adult) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| In the newborn | 0.39 | 0.45 | 0.51 | 0.49 | 0.43 | 0.72 | 0.58 |
| Not in the newborn | 0.48 | 0.66 | 0.69 | 0.92 | 0.77 | 1.08 | 0.93 |

- Connections that exist in the newborn stay more regular than chance in all seven later animals. The two adults give 0.72 (interval 0.58 to 0.89) and 0.58 (0.44 to 0.72).
- Connections absent from the newborn are looser. In the two adults they are not told apart from chance.
- The gap is 0.36 (0.10 to 0.67) and 0.35 (0.13 to 0.60) in the adults. When the two groups are matched on their totals, the gap in the adults is 0.04 (-0.30 to 0.48) and 0.18 (-0.15 to 0.56). So in adults the gap cannot be told apart from a plain effect of size. Stronger connections are more regular, and the newborn's connections are the strong ones.
- With two animals as the two copies, the newborn's connections give 0.45 (0.38 to 0.52) for animals 2 and 3, 0.67 (0.54 to 0.80) for animals 6 and 8, and 0.88 (0.64 to 1.16) for the two adults.
- Pooled as the test pools the animals of one team, the two adults give 0.64 (0.54 to 0.77) for the newborn's connections and 1.00 (0.81 to 1.24) for the others. The gap is 0.35 (0.15 to 0.58), and 0.12 (-0.15 to 0.45) with matched totals.
- Synapse sizes give no clear sign that several synapses were scored as one in the young animals, though sizes are not comparable across imaging methods. Leaving out the one-section synapses changes D by no more than random thinning would (`results/explore_core.json`).

**Prior work** (`NOVELTY.md`, ten papers read in full and one in part). Takemura et al. 2015 compared counts across repeated columns of one adult fly with Poisson and binomial models and found more variation than chance. Durbin 1987 judged the variation between the sides of two worms to be mostly random, without a count model. Witvliet et al. 2021 and Gerhard et al. 2017 report that a raw coefficient of variation between left and right falls with age. Richter and Schneidman 2025 model whether a connection is present. No paper read reports synapse counts that are more regular than chance, and none tests counts against chance in a worm.

**What this protocol tests.** Whether the second reading holds in five animals that the discovery set does not contain, scored by three other teams, one of them in another species.

## 2. Hypotheses

**H1. The newborn's connections are more regular than chance in other animals.** For each team, D over the couples that exist in the discovery newborn, with the team's animals pooled, is below 1.
- For one team, **supported** if the verdict of section 4 is "more regular than chance", **contradicted** if it is "less regular than chance", and **not established** otherwise.

**H2. Connections absent from the newborn, which are mostly weak, are looser than the newborn's.** For each team, D of the other couples minus D of the newborn's couples is above 0.
- For one team, **supported** if the 95% interval of the difference is above 0, **contradicted** if it is below 0, and **not established** otherwise.

**Overall, for each hypothesis.** **Supported** if it is supported for all three teams. **Partly supported** if it is supported for one or two and contradicted for none. **Mixed** if at least one team supports and at least one contradicts. **Contradicted** if none supports and at least one contradicts. **Not established** otherwise.

**What a pass would and would not show.**
- H1 supported would show that left and right copies of these connections are more alike than chance in late-stage nematodes scored by other teams. It would not show how. Section 7 lists two ways an annotator could produce it.
- H2 supported would show that the connections absent from the newborn are looser. Those connections are mostly weak, and D falls with the total in every discovery animal. So H2 is in large part a test of whether weak connections are looser than strong ones. The matched comparison of section 5 asks whether being in the newborn matters beyond size. Its intervals in the discovery adults are about 0.75 wide, so it will probably not settle that.
- Neither hypothesis is about age. Whether regularity changes with age is not tested here.

**Power, stated now** (`results/simulated_controls.json`). With about 290 couples a true D of 0.6 is called more regular than chance in 98% of simulated sets, 0.75 in 64% and 0.9 in 13%. With about 125 couples the figures are 84%, 38% and 8%. For H2, a core at 0.6 against additions at 1.0 is found in 67% to 92% of sets depending on size, and a core at 0.75 in 31% to 58%. These figures come from simulated designs with many small clusters of equal size. The real designs have about 50 unequal clusters, so the true power is somewhat lower.

## 3. Animals

| Team | Animal | Stage | Counted as | Couples in the newborn, and not (totals of 2 or more) |
| --- | --- | --- | --- | --- |
| White et al. 1986, as held by NemaNode | N2U | Adult, 53.5 h | Chemical synapses between neurons | 240, 250 |
| White et al. 1986, as held by NemaNode | JSH | L4, 40 h | The same | 248, 189 |
| Cook et al. 2025 | Pristionchus pacificus series 14 | Adult | Chemical synapses with both ends inside the authors' nerve ring region | 197, 398 |
| Cook et al. 2025 | Pristionchus pacificus series 15 | Adult | The same | 104, 118 |
| Yim et al. 2024 | C. elegans dauer | Dauer | Rows of the authors' synapse list | 251, 441 |

- **Cells.** A cell is kept if its name maps to a neuron class of the C. elegans nerve ring table of Witvliet et al. 2021. This drops muscles, glia and cells without a C. elegans counterpart. A cell's left-right partner is the cell of the same class whose name differs only in a final L or R. Partners are set by name and lineage. As far as the sources say, they are not chosen by how alike their wiring is.
- **How synapses were found.** By hand in the White and Cook animals. In the dauer by a trained network, with partners assigned by a rule and the result proofread by people (Yim et al. 2024). The dauer workbook also carries the eight discovery animals for comparison, but nothing in the paper says the dauer was scored by the discovery team's annotators.
- **The newborn's connections** are defined once, from Witvliet Dataset 1, and matched to the test animals by cell names. For Pristionchus this uses the homologous names given by Cook et al.
- **What was seen of the test animals before the freeze.** File layouts, cell names and structural counts (`results/structure_gate.json`). The whole test was run once with every split replaced by a coin flip (`results/dry_run.json`). No statistic of a real split was computed for any test animal, by the hub or by the reviewer.

## 4. The measure

A couple is the two copies of one connection. The copies are the connection from cell i to cell j and the connection from i's partner to j's partner. The first copy is the one whose presynaptic cell is on the left. The copies hold x and y synapses and n = x + y.

- **Couples used.** All couples with n of at least 2. Couples that share a cell are left out (a midline cell onto a left and a right partner), because one synapse site with two partners could count for both copies.
- **Share.** p is the first copies' share of the synapses, taken inside the group of couples being analysed. When the animals of a team are pooled, every animal keeps its own share.
- **Dispersion.** D = sum of (x - n p)^2 over sum of n p (1 - p).
- **Interval.** 2,000 resamples of whole clusters, percentiles 2.5 and 97.5. A cluster is all couples with the same presynaptic class. When the animals of a team are pooled, one class is one cluster across those animals, because a class may be regular or loose in both.
- **Chance test.** 2,000 draws of binomial splits at the observed totals, with the share estimated again in every draw.
- **Verdict.** "More regular than chance" needs the interval below 1 and a chance test at or under 0.025. "Less regular than chance" needs the interval above 1 and the opposite test at or under 0.025. Otherwise "not told apart from chance".
- **Difference between two groups.** Clusters are resampled jointly, so a presynaptic class keeps its couples in both groups.
- **What errors do.** Synapses missed or added independently of each other and of the other copy move D towards 1. Two kinds of error can move it below 1. One is scoring two neighbouring synapses as one. The other is letting one copy, or a known wiring diagram, guide the scoring of the other copy. Both are shown in the simulated controls (S8 and S9).

The code is `code/c5/measure.py`. Seeds are fixed in `code/run_stage.py`.

**On chance splits placed on the real totals and clusters of three discovery animals**, the rule called the newborn's connections "more regular" in 2.3% to 3.0% of sets, and called the other connections "looser" in 3.0% to 4.5%. With the two adults pooled as a team the figures were 2.0% and 2.5%. In the smallest simulated design the second figure reached 8%. These are the false alarm rates to hold against the verdicts. The reviewer's simulation with class effects shared by the two animals of a team found the interval somewhat too narrow even with one cluster per class (91% coverage where 95% is claimed), so a verdict close to the line is to be read with care.

## 5. Secondary analyses, all descriptive

1. **Matched totals.** The gap of H2 with the other couples weighted to the size classes of the newborn's couples. Its intervals are wide.
2. **Evenness among two-sided couples.** Only couples with a synapse on both copies, against chance splits that also leave both copies occupied. This sets aside whether a copy is present and asks how even the counts are. An annotator who added one synapse to an empty copy cannot produce it. One who searched the empty copy until it roughly matched the other could, in part. So it removes most of that threat and not all of it.
3. **Two animals as the two copies**, for the newborn's connections and the others. Pristionchus 14 against 15. JSH against N2U. N2U against each discovery adult, scored by another team decades later. JSH and the dauer against the third-stage discovery animal. These do not depend on what an annotator saw inside one image stack.
4. **A stricter core.** Connections with a synapse on both sides in the newborn.
5. **Embryonic neurons only**, **without couples between the two cells of one pair**, and **with couples that share a cell**.
6. **By size class** (2, 3 to 4, 5 to 8, 9 to 16, 17 to 64, 65 and more), and how often one copy is empty against chance.
7. **The adult against the L4 of the same team**, newborn's connections only. N2U was imaged on every other section in part and holds no more synapses than the younger JSH, so its recall is likely lower. A looser N2U would therefore not show an effect of age.
8. **Pristionchus with each synapse weighted by its number of sections.** Not calibrated to 1. Only the comparison of the two groups is read.
9. **Each animal by itself**, and a flag when its two sides are unevenly complete (first-copy share outside 0.40 to 0.60).
10. **The dauer** is reported like any other animal. The first draft's reading of it as an animal short of growth is dropped, because it holds 5,707 synapses.

## 6. Controls and gates, all done before the freeze

- **Simulated controls** (`results/simulated_controls.json`). Chance gives 0.98 to 0.99, and the rule calls it "more regular" in 1.5% to 2.0% of sets. Regular counts are recovered. Missed and false synapses move D towards 1 as predicted. Unequal true rates of the two copies raise D. A regular core mixed with chance additions reads 0.73 overall, 0.49 for the core and 0.98 for the additions, and the contrast is found in 99% of sets. **Two limits are shown on purpose.** Neighbouring synapses scored as one give 0.90 or 0.73 from a chance truth. A missing copy filled in from the other gives 0.97 or 0.93, and that is the mildest form of filling.
- **Gates on open data** (`results/gates.json`). The measure reproduces the first look on all eight discovery animals. Counts read from NemaNode files equal counts from the authors' synapse list for all eight. Chance splits at the real totals give 1.
- **Structure gate** (`results/structure_gate.json`). Every loader reads at least 170 neurons, at least 152 of them with their partner present. The dauer workbook's cell index reproduces all eight discovery animals in the same workbook.
- **Dry run** (`results/dry_run.json`). The whole test on coin-flip scrambles. No hypothesis came out supported.

## 7. Threats, and how results will be worded

- **A guide for the annotator.** If an annotator used one side as a guide for the other, or accepted doubtful synapses more readily where the known wiring diagram expects them, the newborn's connections would look regular and the others would not. That is the pattern of H1 and H2. This test cannot exclude it. Secondary 2 removes the part that works through filling in a missing copy. Secondary 3 removes the part that works inside one image stack, but not a diagram shared by every team. The dauer is the animal least open to this threat, because a trained network found its synapses. A pass in the dauer therefore weighs more against it than a pass in the other two teams.
- **Merged synapses.** Dense connections may have neighbouring synapses scored as one, which makes strong connections look regular. Synapse sizes in the discovery animals show no sign of it in the young. For the test animals only secondary 8 bears on it.
- **How the White data were scored is not documented here.** The N2U and JSH tables come from NemaNode, which took them from the legacy tables. Whether one side was ever filled in from the other is not known. The White team's result is the weakest of the three.
- **Recall differs between animals.** Lower recall moves D towards 1. This works against H1.
- **Series 15 is incomplete.** It holds about a third of the synapses of series 14. It is pooled with series 14, and it is also reported alone.
- **The core is defined in C. elegans.** For Pristionchus it is the homologous connection. A Pristionchus connection that is old in that species but absent from the C. elegans newborn counts as "not in the newborn".
- **History of the measure.** A window of totals from 2 to 16 and an age hypothesis were written into the first draft with the discovery values in view. Both were dropped after review. The present measure uses all totals of 2 or more.
- **The fly larva is not tested.** Its left-right partners were found by matching the wiring itself, and proofreading was aimed at left-right disagreements. Either would make chance look regular.
- **Wording.** "More regular than chance" means D below 1 by the rule of section 4. It is not a claim about mechanism, and a pass is reported together with the first threat in this list.

## 8. What happens next, by outcome

- **H1 and H2 supported, fully or partly.** The pattern holds outside the discovery animals. The next step is to attack the annotator threat directly, which needs either the published images or a dataset scored blind, and to look for an animal whose left-right partners were not chosen by wiring. Each new animal gets a dated amendment that fixes its loader and its prediction before its data are opened.
- **H1 not established or contradicted.** The regular core is reported as a feature of the eight discovery animals, with the scoring of those animals as a possible cause.
- **H1 supported and H2 not.** The two groups of connections are then not told apart in these animals.
- Results are reported whichever way they go.

## 9. Compute

Seconds on the laptop inside the memory cage. No GPU. Data fetched total about 13 MB.

## 10. Stopping rule

The test runs once. `code/run_stage.py` refuses to run if a frozen file has changed and refuses to overwrite a result.
