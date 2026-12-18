# Left and right copies of nerve-ring connections in normally developing *C. elegans* carry more similar synapse numbers than binomial chance

**Richard Jeevash**  
Independent researcher  
jeevash@richardjeevash.com

## Abstract

Most connections in a bilateral nervous system are built twice, once on each side. We asked whether the left and right copies of a connection carry synapse numbers more alike than a binomial split at a shared rate. In eight hand-scored *Caenorhabditis elegans* nerve rings, connections present in a newborn animal were more alike than chance at every later age, and connections absent from it were looser, a difference not separated from their smaller synapse numbers (exploratory). Under a protocol frozen before the test, the newborn's connections were again more alike than chance in two animals scored by hand by another team, with a dispersion of 0.63 (95% interval 0.51 to 0.78), where 1 is chance. They were at chance in two adults of the nematode *Pristionchus pacificus* (0.94) and in a *C. elegans* dauer, an arrested larval stage (0.99). A synapse detector that never sees cell names or sides read at chance, in one animal and then in four more, and the frozen rule read both as pointing to hand scoring. A post hoc check found that it had cut single synapses into pieces. With a joining rule designed after that failure, four other animals of the discovery series gave 0.66 (0.58 to 0.75), read by the frozen rule as not depending on hand scoring. This lies below the range expected from the detector's errors, and an unknown part of it may come from merging of neighbouring synapses. In a further frozen test, the left-right imbalance in synapse number followed the imbalance in measured membrane contact, at about 0.41 of proportional following, and the predicted following by less than half narrowly missed. A hand-traced annelid larva was less regular than chance, in tables too uneven to decide the question. The regularity is shown only in *C. elegans*, and its cause is unknown.

## 1. Introduction

A bilateral nervous system builds most of its connections twice. In the nerve ring of *C. elegans* nearly every neuron has a left and a right partner of the same identity, so a connection from one cell to another has a mirror copy between their partners. How alike the two copies are measures how precisely development builds a circuit. Since the first reconstruction of the worm's nervous system (White et al. 1986), the answer has been given in words, as raw differences, or as a test of shared partners against chance. Durbin (1987) studied the L4 and adult series of that reconstruction, known as JSH and N2U. He found that the two sides of one animal agree more often than the two animals do, that disagreements sit mostly in weak connections, and that the variation between the sides looks "mostly due to random fluctuation". Witvliet et al. (2021) reconstructed eight nerve rings from birth to adulthood and reported that raw left-right asymmetry in synapse number falls with age, and Gerhard et al. (2017) reported the same for one circuit across two larval stages of the fly. Brittin et al. (2021) described a precisely wired core within a background of variable connectivity, judged by whether a connection is present. In the same two animals, JSH and N2U, Brittin et al. (2018) found that left and right homologous neurons share more synaptic partners among their common neighbours than if each cell chose the same number of partners at random from those neighbours.

None of these asks how large the difference between two copies should be if synapses were laid down independently. If each synapse lands on the left or right copy with the same probability, the split is binomial. A dispersion below 1 then means the copies are more alike than independent placement allows. This is a different question from presence or absence and from raw asymmetry. The closest published analysis is that of Cook et al. (2019), who smoothed the squared left-right difference against the mean weight of connections between homologous cells of N2U to estimate a variance function. Their weights were numbers of sections, and they made no comparison with a chance model. In the fly visual system, Takemura et al. (2015) compared synapse counts across repeated medulla columns with Poisson and binomial models and found more variation than chance.

Here we test whether the two copies of a worm connection are more alike than chance. The question came from an exploratory look at the animals of Witvliet et al. (2021). We then froze a protocol and tested it in animals scored by three other teams. Because a pass in hand-scored animals could reflect how people score synapses, we scored animals of the discovery series again with a synapse detector that never sees cell names or sides. Finally we asked whether membrane contact accounts for the match, and whether the regularity appears in a second kind of animal.

## 2. Results

### 2.1 The measure

A couple is the two copies of one connection, from cell *i* to cell *j* and from the partner of *i* to the partner of *j*. The dispersion *D* is the observed variance of the split over the binomial variance at a shared rate (Methods). *D* = 1 is chance and lower values mean the copies are more alike. A verdict of "more regular than chance" needs a 95% interval below 1 and a binomial chance test at or below 0.025. Synapses missed or added independently move *D* towards 1. Two kinds of error can move it below 1. One is scoring neighbouring synapses as one, and the other is letting one copy or a known wiring diagram guide the scoring of the other.

### 2.2 Where the pattern was found (exploratory)

"Connections present at birth" are those with a synapse on either copy in the newborn animal of Witvliet et al. (2021), Dataset 1. In the seven later animals these connections were more regular than chance at every age, and the connections absent from the newborn were looser (Table 1). Pooled, the two adults gave 0.64 (0.54 to 0.77) for the newborn's connections and 1.00 (0.81 to 1.24) for the others. When the other connections were weighted to the totals of the newborn's, the gap in the adults shrank to 0.12 (−0.15 to 0.45). So being present at birth is not separated from being strong. These animals produced the hypotheses and cannot test them.

**Table 1. Dispersion of the left-right split in the discovery animals (exploratory).** The newborn's connections are defined from the animal imaged at birth. 1 is chance and lower is more regular.

| Animal (age in hours) | 2 (5) | 3 (8) | 4 (16) | 5 (23) | 6 (27) | 7 (adult) | 8 (adult) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Present in the newborn | 0.39 | 0.45 | 0.51 | 0.49 | 0.43 | 0.72 | 0.58 |
| Absent from the newborn | 0.48 | 0.66 | 0.69 | 0.92 | 0.77 | 1.08 | 0.93 |

### 2.3 A frozen test in animals scored by other teams (prospective)

H1 says that the newborn's connections are more regular than chance in other animals, judged team by team. H2 says that the connections absent from the newborn are looser. The test animals were the adult N2U and the fourth-stage larva JSH scored by hand by White et al. (1986), two adult *P. pacificus* heads scored by hand by Cook et al. (2025), and the *C. elegans* dauer of Yim et al. (2024), whose synapses were found by a trained network and proofread by people. Before the freeze only file layouts and structural counts of these animals were seen.

H1 held for one team of three (Table 2). The two White animals gave 0.63 (0.51 to 0.78) over 488 couples, with a chance test of 0.0005, the smallest value 2,000 draws allow, and each animal alone was more regular than chance. The *Pristionchus* adults gave 0.94 (0.76 to 1.16) and the dauer gave 0.99 (0.76 to 1.22), both at chance. In simulations made before the freeze, with 296 couples on average, a true dispersion of 0.6 was called more regular than chance in 98% of sets and one of 0.75 in 64%, somewhat less in the real clustered designs. So an effect of the White size would very likely have been seen in those animals, and a weaker one might not. By the frozen rules H1 and H2 are each partly supported. H2 held for the White team, with a gap of 0.24 (0.01 to 0.49), and for the *Pristionchus* team only because its other connections were less regular than chance, at 1.31 (1.06 to 1.63). That points to uneven completeness of the two sides or to real asymmetry, either of which would also hide regularity.

**Table 2. The first-stage test (prospective).** Dispersion with its 95% interval, number of couples and verdict by the pre-set rule. 1 is chance.

| Team and animals | Scoring | Newborn's connections | Couples | Verdict | Other connections |
| --- | --- | --- | --- | --- | --- |
| White et al. 1986, N2U and JSH | By hand | 0.63 (0.51 to 0.78) | 488 | more regular than chance | 0.87 (0.67 to 1.11) |
| N2U alone, adult | By hand | 0.61 (0.50 to 0.75) | 240 | more regular than chance | 0.82 (0.64 to 1.04) |
| JSH alone, fourth larval stage | By hand | 0.64 (0.41 to 0.88) | 248 | more regular than chance | 0.92 (0.63 to 1.28) |
| Cook et al. 2025, two *P. pacificus* adults | By hand | 0.94 (0.76 to 1.16) | 301 | not told apart from chance | 1.31 (1.06 to 1.63) |
| Yim et al. 2024, *C. elegans* dauer | Network, proofread | 0.99 (0.76 to 1.22) | 251 | not told apart from chance | 1.12 (0.98 to 1.28) |

Four descriptive analyses bear on the White result. Among couples with a synapse on both copies, against chance splits that also leave both occupied, the newborn's connections were more even than chance (0.60 in each animal, chance test 0.0005). Adding a synapse to an empty copy cannot produce that, though searching an empty copy until it roughly matched the other could in part. The other connections were also more even than chance by this measure (0.55 in N2U and 0.67 in JSH), which weakens the contrast between the two groups. With the two White animals as the two copies, the newborn's connections gave 0.73 (0.59 to 0.87), so two animals of that team are also more alike than chance. Between teams, the same comparison was at chance or looser. N2U against the two discovery adults gave 1.15 (0.96 to 1.36) and 1.53 (1.04 to 2.16), JSH against discovery animal 6 gave 0.85 (0.61 to 1.13), and the dauer against animal 6 gave 1.18 (0.97 to 1.47). Teams differ in what they count as a synapse, and comparisons across teams cannot separate that from real difference between animals. Finally, with matched totals the gap of H2 was 0.12 (−0.17 to 0.56) for the White team and was not told apart from zero in any team.

### 2.4 A detector that never sees sides (prospective)

A pass in hand-scored animals alone could not be told apart from an effect of how people score worm synapses. We therefore scored six animals of the discovery series again with Cnapse, the published detector used for the dauer (Yim et al. 2024), with its published weights. The detector sees images only. It knows no cell names, no wiring diagram and nothing of the other side. Cell names came from the hand marks inside each segment of the public segmentation, settings were chosen by agreement with the hand marks on the first half of each animal's sections, and no step before a test compared left with right. All six are discovery animals for the hand counts, so this experiment tests the scorer and adds no new animal or team.

**The first animal.** On Dataset 6, a third-stage larva, the control passed. Hand marks put through the machine's naming and partner steps gave 0.46 (0.39 to 0.54). The machine count gave 0.93 (0.66 to 1.16) over 190 couples, at chance and just above the range expected for a real regularity seen through the detector's measured errors (0.60 to 0.92). By the frozen rule the reading was "the result points to hand scoring".

**Why it failed (post hoc).** The hand marks that the detector found were still regular, at 0.52, where a detector that picked marks blindly at one rate would give 0.54 to 0.89. The loss came when machine objects were counted in place of hand marks. The program had cut a synapse that runs through several sections into pieces and counted each piece, so that a found hand mark was touched by 1.43 machine objects on average. Cutting one synapse into a random number of pieces adds independent noise to each copy and pushes any count towards chance. We then wrote a joining rule before any joined count was compared between sides. Pieces in one cell are joined when they lie in the same or neighbouring squares of a set size, in sections at most a set number apart, with settings chosen by how nearly one machine object matches one hand mark. On Dataset 6 the joined count gave 0.67 (0.51 to 0.83), with 1.08 objects for each found hand mark. This value is post hoc.

**Four other animals of the series (prospective).** Datasets 2, 3, 4, 5 and 8 had never been machine scored. Their gates and the readings of three tests were frozen before any of their splits existed (Table 3). Dataset 4 missed the gate on the share of machine partners in the authors' table for joined objects (0.798 where 0.80 was needed), and Dataset 8 missed the gate on the share of hand marks found for the count as first cut (0.252 where 0.30 was needed). The test of the question, U2, used joined objects in Datasets 2, 3, 5 and 8. It gave 0.66 (0.58 to 0.75) over 638 couples, more regular than chance with a chance test of 0.0005, and the control passed at 0.54 (0.43 to 0.67). The frozen reading for U2 is "the regularity does not depend on hand scoring". The count as first cut (M2) gave 1.02 (0.86 to 1.17), at chance, which the frozen rule reads as "the result points to hand scoring". The amendment had expected this before the test and named U2 as the test of the question. A machine count therefore depends on how pieces are joined into synapses, and this claim rests on a joining rule designed after a failed first result. The hand marks the detector found (F2) gave 0.56 (0.48 to 0.64), below a blind pick of marks at one rate (0.60 to 0.77), and the frozen reading is "the marks the detector confirms are regular". All five animals pooled whatever the gates gave 0.66 (0.59 to 0.75) with joined objects.

**Table 3. Machine counts (Amendments 1 and 2).** The newborn's connections. U2 is the prospective test of the question. 1 is chance.

| Counts | Animals | Newborn's connections | Couples | Verdict |
| --- | --- | --- | --- | --- |
| Machine objects as first cut (prospective) | Dataset 6 | 0.93 (0.66 to 1.16) | 190 | not told apart from chance |
| Joined machine objects (post hoc) | Dataset 6 | 0.67 (0.51 to 0.83) | 178 | more regular than chance |
| Hand counts of the same animals (discovery data) | Datasets 2, 3, 5, 8 | 0.51 (0.42 to 0.61) | 1030 | more regular than chance |
| Control, hand marks with machine naming and partners | Datasets 2, 3, 5, 8 | 0.54 (0.43 to 0.67) | 818 | more regular than chance |
| U2, joined machine objects (prospective) | Datasets 2, 3, 5, 8 | 0.66 (0.58 to 0.75) | 638 | more regular than chance |
| Joined objects on a hand mark | Datasets 2, 3, 5, 8 | 0.60 (0.51 to 0.71) | 543 | more regular than chance |
| Named secondary, joined objects on no hand mark | Datasets 2, 3, 5, 8 | 0.97 (0.79 to 1.16) | 154 | not told apart from chance |
| M2, machine objects as first cut (prospective) | Datasets 2, 3, 4, 5 | 1.02 (0.86 to 1.17) | 751 | not told apart from chance |
| F2, hand marks the detector finds (prospective) | Datasets 2, 3, 4, 5 | 0.56 (0.48 to 0.64) | 627 | more regular than chance |

Three observations limit the reading of U2. First, the joined objects are close to the hand marks in grain. On balance they are as fine as the hand marks, with 1.03 to 1.14 joined objects for each found hand mark, but 5% to 15% of joined objects on a mark span two or more marks. In the dauer, whose published synapses are whole, joining that cut the number of synapses by 10% and 18% moved a count at 0.99 to 0.85 and 0.77. So part of the regularity of the joined machine count may come from merging, and the experiment cannot say how large a part. The joining settings were chosen to match the hand marks one for one, and in every animal the largest square and the largest section gap on offer were chosen. The experiment does not test whether the hand marks themselves merge neighbouring synapses. Second, the named secondary was at chance. Real synapses left unmarked on the fuller side would pile up on one side and read as looser than chance. Third, U2 lay below the range expected for a real regularity seen through the detector (0.73 to 0.93). A post hoc explanation is that the detector finds larger marks more often. In the F2 animals a blind pick of marks weighted by size gives 0.53 to 0.69, where a pick at one rate gives 0.60 to 0.77. Merging is another explanation. The verdict rule does not use the range when the verdict is "more regular than chance". Alone, three of the four U2 animals were more regular than chance, and Dataset 5 gave 0.79 (0.60 to 1.07). Two lay below their own expected ranges, Dataset 3 at 0.46 against 0.65 to 0.99 and Dataset 8 at 0.67 against 0.74 to 1.13. Dataset 3's joined value is as low as its hand value (0.45), although the detector finds only 47% of its marks.

### 2.5 Synapse number and membrane contact (prospective)

If synapses formed at a fixed rate per unit of membrane contact, the two copies would match only as closely as their contacts. Li et al. (2026) measured synapses per unit of contact between classes of cells, which they call synapse drive, and found that it separates dauer from non-dauer nerve rings better than contact does. We measured contact from the public segmentation, once on odd and once on even sections so that its error is known. The test used Datasets 2, 3, 4, 5 and 8, which are discovery animals for the regularity, with their hand counts. In these animals the reliability of the contact share was 0.92 to 0.99, and 0.92 to 0.98 of the newborn's couples could be measured. The test used connections with a synapse on both copies. The slope *b* says how far the count imbalance of a couple follows its contact imbalance. Counts drawn in proportion to the measured contact give a benchmark slope of 0.82, below 1 because couples with an empty copy are left out. C1 predicted *b* below half of this benchmark, and C2 predicted *b* above 0.

Over 1,120 couples of the newborn's connections the slope was 0.33 (0.23 to 0.42), or 0.41 (0.28 to 0.51) of the benchmark. C2 holds. C1 does not. Its bar was 0.409 and the upper end of the interval was 0.420, so the pre-set prediction narrowly missed. The frozen reading is "Among the newborn's connections present on both sides, the count follows the measured contact. That it follows by less than half of what counts drawn in proportion to it give is not shown." Tracing error shared by every section-based measure is not bounded by this study.

Secondary analyses do not change that reading. The other connections were not told apart from the newborn's, at 0.42 (0.25 to 0.60) of their own benchmark, a difference of 0.01 (−0.19 to 0.24). A prediction that the scaled slope lies below the power with which totals grow with contact across couples was not confirmed, at 0.04 (−0.11 to 0.19), and that power had been seen before the freeze, so this comparison is not prospective for it. An equal split fitted the newborn's connections better than a split by contact, with a dispersion of 0.46 (0.37 to 0.52) against an equal split and 0.62 (0.54 to 0.70) against a split by contact, a difference of 0.17 (0.10 to 0.26). This comparison is a secondary analysis, and error in the measured contact pushes it in the same direction. With the authors' contact table on the same couples the slope was 0.38 (0.26 to 0.49). With reaches of 49 and 141 nm it was 0.37 and 0.38, with 18 nm it was 0.15, and without the 5% of couples with most leverage it was 0.29 (0.18 to 0.38). Corrected by the upper bound of the error that the two contact measures do not share, the slope was 0.38 (0.27 to 0.47).

### 2.6 Packing and stability of tightness (exploratory)

If counts that match came from contacts filled to capacity, only the densest couples would match. In Dataset 6, using the authors' contact table and splitting the newborn's couples into thirds by synapses per unit of contact, they gave 0.51, 0.45 and 0.37, regular in every third. In an exploratory split of the series into odd- and even-numbered animals, on half of the neuron types, pairs of types that were tight in one half were tighter in the other, with a gap of 0.19 (0.06 to 0.34). Part of this comes from strength and presence at birth. After shuffling within those, the gap lay at the top 2% of shuffles. No test was frozen for either look.

### 2.7 Where the regularity was not seen

**The second nematode.** The *P. pacificus* adults were at chance for the newborn's connections and looser than chance for the others (Table 2). The two animals compared with each other gave 1.42, also looser than chance, and the second series holds 1,408 synapses against 4,697 in the first. The core was carried over from the *C. elegans* newborn through homologous names and may not be the core of *Pristionchus*. The regularity was not detected in these data, which does not show that it is absent from the species.

**The dauer.** Its synapses were found by the same detector, so we checked whether it had suffered the cutting problem (post hoc). It had not. The authors' public table of active zones repeats the dispersion of 0.99 (0.76 to 1.22), and each active zone is one three-dimensional object. Only 1.6% of active zones had another of the same sending cell with a shared partner within 2 sections and 50 voxels, and 5.4% within 100 voxels. Joining neighbours within 2 sections and 100 voxels left the reading at chance (0.95). Wider joining, within 2 sections and 200 voxels and within 4 sections and 200 voxels, moved it to 0.85 and 0.77 (0.64 to 0.93), the kind of merging that can make any count look regular. The in-plane voxel size of the public dauer volume, 1 or 2 nm, is not settled. A post hoc analysis of summed synapse size, with its reading fixed in advance, found the dauer less even than the three discovery animals it named (Datasets 5, 6 and 8) in every third of size. The dauer's size imbalance was 0.347, 0.157 and 0.078 from the weakest to the strongest third, though in the strongest third it did not exceed Dataset 3 (0.085). The dauer is an arrested and rewired stage, and its partners were assigned by a different rule from ours. Its result stays unexplained. New dauers reconstructed by the laboratory that produced the discovery series (Li et al. 2026) could test it, but their public synapse tables pool left and right cells into classes.

**An annelid larva (prospective).** The three-day larva of *Platynereis dumerilii* was traced by hand in another laboratory (Verasztó et al. 2025). Cells were paired as the single left and right cell of one type in one body segment, which gave 173 pairs. The main set keeps the couples whose four cells are all in the published graph. Over 317 couples the dispersion was 2.85 (1.76 to 4.05), less regular than chance, and the full set of 333 couples, which adds the pairs the published graph left out, gave 2.85 (1.83 to 3.93). One copy was empty in 0.44 of couples where chance expects 0.24. By the reading fixed in advance, "The two sides differ more than chance, as uneven tracing or real differences between the sides would make them." Neither side was traced more fully as a whole, since the first copies held 0.49 of the synapses. Single cells differ strongly between the sides, with a dispersion of 3.95 for the totals of a cell against its partner, from the same couples as the test. A post hoc chance model that gives each cell its own completeness still left the couples looser than chance (4.31, against 1.73 to 3.53 when the model holds). But that model reads near 2.5 even when it is true, and a regular truth at 0.6 gives 1.52 to 2.91, so it could not have revealed a hidden regularity. The regularity is not seen in this animal, and these tables cannot decide whether it exists in annelids.

### 2.8 A descriptive lead on strength and age (exploratory)

In every group the newborn's connections are more alike when they are stronger, and a floor plus a fixed extra over the count, *D*(*n*) = *a* + *b*/*n*, describes this (Appendix B, Table B1). The fitted floor goes from 0.32 in the first three animals to 0.52 in the adults. It is lower in the three youngest animals than in the adults, with intervals that meet at their edges. No difference between them was tested, the floor is an extrapolation of the fit, and differences in recall and imaging across the series could move it. Animals 2 and 3 compared with each other gave 0.45 (0.38 to 0.52), close to the two sides of each (0.39 and 0.45), while the two adults compared with each other gave 0.88 (0.64 to 1.16). In the White team the adult minus the larva gave −0.03 (−0.30 to 0.25) for the newborn's connections. This describes animals already used, from one laboratory with two adults, and it was not tested.

**Table 4. Every prospective test and its frozen reading.**

| Test | Animals | Result | Frozen reading |
| --- | --- | --- | --- |
| H1, newborn's connections more regular than chance | White et al. 1986 | 0.63 (0.51 to 0.78) | supported |
| H1 | Cook et al. 2025 | 0.94 (0.76 to 1.16) | not established |
| H1 | Yim et al. 2024 | 0.99 (0.76 to 1.22) | not established |
| H2, other connections looser than the newborn's | White et al. 1986 | gap 0.24 (0.01 to 0.49) | supported |
| H2 | Cook et al. 2025 | gap 0.37 (0.01 to 0.74) | supported |
| H2 | Yim et al. 2024 | gap 0.14 (−0.13 to 0.38) | not established |
| M1, machine count as first cut | Dataset 6 | 0.93 (0.66 to 1.16) | the result points to hand scoring |
| M2, machine count as first cut | Datasets 2, 3, 4, 5 | 1.02 (0.86 to 1.17) | the result points to hand scoring |
| F2, hand marks the detector finds | Datasets 2, 3, 4, 5 | 0.56 (0.48 to 0.64) | the marks the detector confirms are regular |
| U2, joined machine count | Datasets 2, 3, 5, 8 | 0.66 (0.58 to 0.75) | the regularity does not depend on hand scoring |
| C1 and C2, count imbalance on contact imbalance | Datasets 2, 3, 4, 5, 8 | slope 0.33 (0.23 to 0.42), bar 0.409 | C2 holds and C1 does not. The count follows the measured contact, and following by less than half is not shown |
| P1, couples more regular than chance | *Platynereis* larva | 2.85 (1.76 to 4.05) | the two sides differ more than chance, as uneven tracing or real differences between the sides would make them |

H1 and H2 are each partly supported overall. H2 is supported for Cook et al. 2025 only because its other connections were less regular than chance. U2 is read beside the merging caveat of section 2.4.

## 3. Discussion

The left and right copies of connections present in a newborn animal carry synapse numbers that are more alike than independent placement at a shared rate allows, in the series where this was found, in two animals scored decades earlier by another team, and in a joined machine count by a detector that never sees sides. Durbin (1987) judged the variation between the sides of the same two White animals to be mostly random, without a count model, and in them we find it below binomial chance. Durbin also tested 391 homologous pairs and found their synapse numbers consistent with independence of contact. With a contact measure of known precision for the errors it can check, in other animals, we find instead that the count imbalance follows the measured contact imbalance. Whether it follows by less than half, as predicted, was not shown. In a secondary analysis an equal split fitted the counts better than a split by contact. Cook et al. (2019) estimated how the variance between homologous connections grows with weight in N2U, the closest prior analysis to ours, but their weights were section counts and they used no chance model. Witvliet et al. (2021) and Brittin et al. (2021) describe a stable or core set of connections by presence. Our result adds that within that set the counts themselves are more alike than chance. In the adult fly, Takemura et al. (2015) found counts across repeated columns more variable than Poisson, in repeated units rather than mirror copies and with several contacts per presynaptic site adding variance.

The pattern of results needs to be stated plainly. Every positive result is *C. elegans* scored by hand, or re-scored by a machine whose names and settings come from hand marks. Every check that was independent of that tradition failed or could not decide. The second nematode, the dauer, whose synapses are whole and which the protocol named as the animal weighing most against the scoring threat, and the annelid larva did not show the regularity, and comparisons between animals of different teams were at chance or looser. The machine experiment concerns the animals of the discovery series. It says nothing about the White animals, whose scoring is not documented. It answers one doubt, because an annotator who made the two sides alike could not have steered a program that never sees a side, and the hand marks the detector confirms remain more regular than chance. It does not answer the doubt about the unit of counting, since the joined objects are calibrated to the hand marks and merge some of them.

The experiment also carries a methods lesson. A machine count that cut synapses into pieces looked like chance, and a count of joined objects did not. Anyone reading dispersions from machine counts should first check how many machine objects make one synapse.

If the counts are not shaped by scoring, counts more alike than chance mean that something constrains how synapses are shared between the two copies. A set target number for each connection, or spacing between neighbouring synapses along a contact, would do it. Measured total contact does not account for it in our data, and an exploratory look in one animal found no sign of a ceiling on packing. The exploratory description of section 2.8 is compatible with a constraint that is strongest at birth. It was not tested, and it needs a second developmental series.

### Limits

- **One species.** The regularity is shown only in normally developing *C. elegans*. It was at chance in *P. pacificus* and in the dauer, and the *Platynereis* larva was less regular than chance, in tables that cannot decide the question.
- **One laboratory for the machine check and for age.** All six machine-scored animals come from one laboratory and are discovery animals for the hand counts. The machine experiment tests the scorer and adds no independent animal. The age description rests on the same series.
- **The joining rule came after a failure.** It knows nothing of sides and was fixed before the new animals were compared, but the idea was prompted by the failed first count.
- **Merging is not ruled out.** Scoring neighbouring synapses as one makes any count look regular. In simulations made before the freeze, merging turned a chance truth into 0.90 or 0.73. The joined machine objects span two or more hand marks in 5% to 15% of cases. Merging of a similar order moved the dauer's chance count to about 0.8, and the joined objects are calibrated to the hand marks' unit. Part of the U2 regularity may come from merging, by an amount the experiment cannot measure.
- **Hand marks still enter the machine count.** Cell names and the choice of settings come from the hand marks, though neither uses the other side.
- **Present at birth and strong go together.** With matched totals the gap between the two groups of connections was not told apart from zero in any team.
- **Contact.** The test concerns measured total contact on connections present on both sides. Shared tracing error is not bounded, a synapse adds contact of its own, which pushes slopes up, and the contact that matters may be only part of the total.
- **Intervals.** In simulations made before the freeze, the cluster interval was somewhat too narrow when a cell class behaves alike in two pooled animals. The upper ends of the White and U2 intervals (0.78 and 0.75) lie far enough below 1 that a modest under-coverage does not change their verdicts. Verdicts near the line, such as Dataset 5 alone, should be read with care.
- **No mechanism.** The study shows that the counts are more alike than chance, not how.

## 4. Methods

### 4.1 Data

The discovery animals are the eight nerve rings of Witvliet et al. (2021). The first-stage test animals were N2U and JSH as scored by White et al. (1986), taken from the files of NemaNode (nemanode.org, Witvliet et al. 2021), two adult *P. pacificus* series from Cook et al. (2025) with both ends of each synapse in the authors' nerve-ring region, and the dauer of Yim et al. (2024). A cell was kept if its name maps to a neuron class of the *C. elegans* nerve-ring table, and its partner is the cell of that class whose name differs only in a final L or R, so partners are set by name and lineage, not by wiring. For *Pristionchus* the homologous names of Cook et al. (2025) were used. The *Platynereis* test used the authors' graph, annotations, cell-type table and per-synapse records (Verasztó et al. 2025).

### 4.2 The measure and verdict rule

The first copy of a couple is the one whose presynaptic cell is on the left. Couples with fewer than two synapses were left out, and so were couples that share a cell, such as a midline cell onto a left and a right partner. Couples between the two cells of one pair were kept. With *p* the first copies' share of synapses in the group, *D* = Σ(*x* − *np*)² / Σ *np*(1 − *p*), and pooled animals each kept their own share. Intervals are the 2.5 and 97.5 percentiles of 2,000 resamples of presynaptic classes, each class kept whole across pooled animals. The chance test draws 2,000 binomial splits at the observed totals, re-estimates the share in each draw and reports the share of draws at least as regular as the data, counting the data as one draw, so its smallest value is 1/2001. "More regular than chance" needs the interval below 1 and a test at or below 0.025, "less regular than chance" needs the reverse, and otherwise the verdict is "not told apart from chance". Differences between groups resample classes jointly. Matched totals weight the other couples to the size classes of the newborn's (2, 3 to 4, 5 to 8, 9 to 16, 17 to 64, 65 and more). The evenness of two-sided couples compares the observed variance among couples with a synapse on both copies with that of binomial splits conditioned on both copies being occupied.

### 4.3 The frozen tests

The first-stage protocol fixed H1, H2, the animals, the measure, the verdict rule, the secondary analyses and the reading of each outcome. It and each later amendment were frozen with file digests before their test ran. Amendment 1 scored Dataset 6 by machine. Amendment 2 scored Datasets 2, 3, 4, 5 and 8 under three tests, M2 for the count as first cut, F2 for the hand marks the detector finds and U2 for joined objects, with F2 and U2 added after the result of Amendment 1 and before any split of a new animal existed. Amendment 5 tested contact and Amendment 6 the *Platynereis* larva. Each test code was first run with coin-flip or synthetic splits (Appendix A).

### 4.4 The machine count

The detector ran on the public image stacks at 2 nm in the plane. A machine object was a connected group of voxels at or above a threshold and of a minimum size, on a grid coarser than the images by a whole factor. In Amendment 1 the grid searched was a threshold of 0.5 or 0.7, a minimum size of 15, 40 or 80 voxels on the 6.144 nm grid, and a partner rule with *k* of 6, 10 or 16 voxels and *f* of 0.1, 0.2 or 0.3. Amendment 2 kept the same sizes and distances in physical units on each animal's grid. A segment of the public segmentation took the name that most hand marks inside it carry as their presynaptic cell. No segment held marks of two names in any animal (mean name purity 1.0), so no tie arose. An object's presynaptic cell was the named cell holding most of its voxels, and its partners were the named neurons holding at least a share *f* of the cell voxels within *k* voxels in its own sections and one section either side. Settings were chosen on the first half of each animal's sections by agreement with the hand marks, and the chosen values are in Appendix B. On the second half of Dataset 6 the detector found 55% of 485 hand-marked synapses, and 77% of its objects in named cells touched a hand mark. Gates on each animal's second half required a mean name purity of at least 0.95, at least 0.30 of hand marks found, at least 0.50 of objects on a mark and at least 0.80 of machine partners in the authors' table. The control had to read more regular than chance and at or below 0.70, or the test was uninformative. The joining rule merged pieces in one cell that share or neighbour a square of side *d* voxels in sections at most *g* apart. The values offered for *d* were none and the physical equivalents of 6, 10 and 16 voxels on the Dataset 6 grid, and *g* was 1 or 2. In the U2 animals the chosen squares were 96 to 100 nm. Joining settings maximised the harmonic mean of the share of hand marks touched by exactly one object and the share of objects touching exactly one hand mark. The expected range for a real regularity degraded the hand counts 2,000 times. Each hand synapse was kept with the measured share found, and false synapses were added to each copy at the measured rate, in proportion to the couple's mean hand count.

### 4.5 The contact measure

Each traced cell was grown into the unlabelled band between cells by at most 31 nm, and two cells touch where the grown traces meet. Contact area is the shared border summed over sections, times voxel size and section thickness, measured on all, odd and even sections. Segments without a name from the hand marks were named by a vote. Each hand mark that a segment surrounds gives a vote to each of the mark's postsynaptic names, and the leading name is given only if it is unique, has at least 5 votes and reaches at least half of the marks that list it. A tie gives no name. The hidden-name check applied the same vote to named segments, with the same 5-vote condition. Segments whose top vote was tied were not checked, since a tie gives no name. A couple entered the test if both copies held a synapse, the copies were not the same pair of cells, all four cells were named and contact was above zero on both sides. The count imbalance is *x*/*n* minus the first copies' share in that animal and group. The contact share *c* = *A*1/(*A*1 + *A*2) was centred within each animal and group, and *b* is the slope of the count imbalance on centred *c* through the origin, weighted by *n* and pooled over animals. The benchmark is the mean *b* over 200 draws of binomial counts with *p* = *c* under the same rules. Gates required coverage of at least 0.80, an odd-against-even reliability of at least 0.90 and correct hidden names for at least 0.85 of cells checked. Dataset 6, on which the measure was built, was left out.

### 4.6 The *Platynereis* test

For each cell type, sided cells were grouped by body segment, and a group was used only if it held exactly one left and one right cell. Midline cells, two types the authors name as unpaired, cells under two types and immature neurons were removed. The main set used couples whose four cells are in the published graph, and the full set added pairs with a missing cell, counted from per-synapse records. A gate checked that an edge weight counts synapses and not sections. If more than a quarter of the synapse markers of the 100 largest couples sat in the directly neighbouring section of the same cell pair within 500 nm, the test would have been uninformative, and the gate passed. Because the authors defined cell types partly by wiring, a pass needed "more regular than chance" in both sets, and the stronger reading also needed the interval's upper end below 0.80.

### 4.7 Exploratory analyses

These were made on animals already used. The packing look split the newborn's couples of Dataset 6 into thirds by synapses per unit of the authors' contact area. The stability look split the eight animals into odd- and even-numbered halves on the development half of the neuron types from an earlier split by a hash of names, and left the other half unopened. The floor fit regressed the squared standardised difference of each couple on 1/*n* by weighted least squares, with weight *np*(1 − *p*), each animal keeping its own share and intervals from resampled presynaptic classes. Its question was written before it ran.

## Data and code availability

All input data are public, from the sources cited in Methods. The analysis code, the frozen protocols with their file digests and the saved outputs of every test are public at https://github.com/Jeevash23/connectomics-wiring-regularity-across-age, release v1.0, archived at Zenodo as https://doi.org/10.5281/zenodo.25366083.

## Use of language-model assistants

Language-model assistants helped with the code and the writing of this work, under the author's direction. Every reported result comes from the saved study outputs. The author takes full responsibility for the work.

## References

Brittin, C. A., Cook, S. J., Hall, D. H., Emmons, S. W. and Cohen, N. (2018). Volumetric reconstruction of main *Caenorhabditis elegans* neuropil at two different time points. *bioRxiv* preprint. doi:10.1101/485771

Brittin, C. A., Cook, S. J., Hall, D. H., Emmons, S. W. and Cohen, N. (2021). A multi-scale brain map derived from whole-brain volumetric reconstructions. *Nature* 591, 105–110. doi:10.1038/s41586-021-03284-x

Cnapse (Bae, J. A., 2024). Cnapse: automated synapse detection in *C. elegans* EM images, version 1.0.0. Software. https://github.com/jabae/Cnapse. doi:10.5281/zenodo.10516075

Cook, S. J., Jarrell, T. A., Brittin, C. A., Wang, Y., Bloniarz, A. E., Yakovlev, M. A., Nguyen, K. C. Q., Tang, L. T.-H., Bayer, E. A., Duerr, J. S., Bülow, H. E., Hobert, O., Hall, D. H. and Emmons, S. W. (2019). Whole-animal connectomes of both *Caenorhabditis elegans* sexes. *Nature* 571, 63–71. doi:10.1038/s41586-019-1352-7

Cook, S. J., Kalinski, C. A., Loer, C. M., Memar, N., Majeed, M., Stephen, S. R., Bumbarger, D. J., Riebesell, M., Conradt, B., Schnabel, R., Sommer, R. J. and Hobert, O. (2025). Comparative connectomics of two distantly related nematode species reveals patterns of nervous system evolution. *Science* 389, eadx2143. doi:10.1126/science.adx2143

Durbin, R. M. (1987). *Studies on the development and organisation of the nervous system of* Caenorhabditis elegans. PhD thesis, University of Cambridge. Chapter 7, Synaptic distributions and reproducibility.

Gerhard, S., Andrade, I., Fetter, R. D., Cardona, A. and Schneider-Mizell, C. M. (2017). Conserved neural circuit structure across *Drosophila* larval development revealed by comparative connectomics. *eLife* 6, e29089. doi:10.7554/eLife.29089

Li, W., Wang, M. D., Meirovitch, Y., Berger, D., Chang, C., Zhang, H., Witvliet, D., Ahamed, T., Singh Chandok, I., Britz, S., Markert, S. M., Steyer, A. M., Schwab, Y., Stigloher, C., Preibisch, S., Lichtman, J. W., Si, G., Mulcahy, B. and Zhen, M. (2026). One genome, two connectomes: genetic encoding of synapse drive to specify environment-appropriate wiring. *bioRxiv* preprint. doi:10.64898/2026.11.26.769565

NemaNode. Interactive map of *C. elegans* connectomes. http://nemanode.org/ (described in Witvliet et al. 2021).

Takemura, S., Xu, C. S., Lu, Z., Rivlin, P. K., Parag, T., Olbris, D. J., Plaza, S., Zhao, T., Katz, W. T., Umayam, L., et al. (2015). Synaptic circuits and their variations within different columns in the visual system of *Drosophila*. *Proceedings of the National Academy of Sciences USA* 112, 13711–13716. doi:10.1073/pnas.1509820112

Verasztó, C., Jasek, S., Gühmann, M., Bezares-Calderón, L. A., Williams, E. A., Shahidi, R. and Jékely, G. (2025). Whole-body connectome of a segmented annelid larva. *eLife* 13. doi:10.7554/eLife.97964

White, J. G., Southgate, E., Thomson, J. N. and Brenner, S. (1986). The structure of the nervous system of the nematode *Caenorhabditis elegans*. *Philosophical Transactions of the Royal Society of London B* 314, 1–340. doi:10.1098/rstb.1986.0056

Witvliet, D., Mulcahy, B., Mitchell, J. K., Meirovitch, Y., Berger, D. R., Wu, Y., Liu, Y., Koh, W. X., Parvathala, R., Holmyard, D., Schalek, R. L., Shavit, N., Chisholm, A. D., Lichtman, J. W., Samuel, A. D. T. and Zhen, M. (2021). Connectomes across development reveal principles of brain maturation. *Nature* 596, 257–261. doi:10.1038/s41586-021-03778-8

Yim, H., Choe, D. T., Bae, J. A., Choi, M., Kang, H.-M., Nguyen, K. C. Q., Ahn, S., Bahn, S., Yang, H., Hall, D. H., Kim, J. S. and Lee, J. (2024). Comparative connectomics of dauer reveals developmental plasticity. *Nature Communications* 15, 1546. doi:10.1038/s41467-024-45943-3

## Appendix A. Protocol record

All times are local, in the order the tests ran.

| Step | Frozen | Result written |
| --- | --- | --- |
| First-stage protocol, H1 and H2 | 2026-11-29 13:25:17 | 2026-11-29 13:25:37 |
| Amendment 1, machine count of Dataset 6 | 2026-11-29 15:33:55 | 2026-11-29 16:41:05 |
| Amendment 2, machine counts of five other animals | 2026-11-29 19:31:35, again 21:15:59 | 2026-11-29 22:36:33 |
| Amendment 6, *Platynereis* larva | 2026-11-30 01:19:27 | 2026-11-30 01:19:31 |
| Amendment 5, contact | 2026-11-30 01:33:42 | 2026-11-30 01:33:43 |

An age hypothesis and a window of totals from 2 to 16 were in a first draft of the protocol and were dropped before the freeze, because a fixed regular core diluted by weak connections added with age gives the same numbers. The first run of Amendment 2 stopped at its last stage before any value was written. One descriptive step was corrected under a dated note, the files were frozen again, and the test was run from the start with the same seed. An earlier plan for the contact question (Amendment 3), which used the authors' contact tables, was withdrawn before it was frozen and was never run. There is no Amendment 4, because a draft test under that name was not taken forward.

## Appendix B. Strength description and machine settings

**Table B1. Floor and extra of the dispersion against total synapses (exploratory and post hoc).** Fit of *D*(*n*) = *a* + *b*/*n* to the newborn's connections. The floor *a* is the dispersion approached by strong connections. For animal 1 the newborn's connections are those present in animal 2.

| Group | Couples | Floor *a* | Extra *b* |
| --- | --- | --- | --- |
| Witvliet animals 1 to 3 (birth to 8 h) | 681 | 0.32 (0.22 to 0.40) | 0.47 |
| Witvliet animals 4 to 6 (16 to 27 h) | 782 | 0.37 (0.29 to 0.46) | 0.85 |
| Witvliet animals 7 and 8 (adults) | 578 | 0.52 (0.39 to 0.65) | 1.62 |
| White et al., JSH and N2U | 488 | 0.57 (0.41 to 0.75) | 0.51 |
| *P. pacificus* adults | 301 | 0.90 (0.59 to 1.31) | 0.33 |
| *C. elegans* dauer | 251 | 0.93 (0.54 to 1.25) | 0.57 |

**Table B2. Machine settings chosen for each animal.** First cut gives the threshold, the minimum size in voxels and the partner rule (*k* in voxels, *f*). Joined gives the threshold, the square side *d* in voxels, the section gap *g*, the minimum size and the partner rule. Grids differ between animals, so voxel counts are not comparable across rows.

| Animal | First cut | Joined |
| --- | --- | --- |
| Dataset 6 | 0.5, 80, *k* 16, *f* 0.1 | 0.7, *d* 16, *g* 2, 80, *k* 16, *f* 0.1 |
| Dataset 2 | 0.5, 115, *k* 19, *f* 0.1 | 0.5, *d* 19, *g* 2, 115, *k* 12, *f* 0.1 |
| Dataset 3 | 0.5, 315, *k* 15, *f* 0.1 | 0.7, *d* 25, *g* 2, 315, *k* 15, *f* 0.1 |
| Dataset 4 | 0.7, 157, *k* 25, *f* 0.1 | 0.5, *d* 25, *g* 2, 315, *k* 15, *f* 0.1 |
| Dataset 5 | 0.7, 157, *k* 25, *f* 0.1 | 0.5, *d* 25, *g* 2, 315, *k* 25, *f* 0.1 |
| Dataset 8 | 0.5, 79, *k* 12, *f* 0.1 | 0.5, *d* 12, *g* 2, 79, *k* 12, *f* 0.1 |
