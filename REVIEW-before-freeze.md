# C5. Review before the freeze

Written on 29 November 2026 by an independent reviewer. No statistic of a real split was computed for any test animal. I read the protocol, the novelty note, the loaders, the measure, the runner, the simulated controls, the gates, the structure gate, the dry run, the discovery reference and the C4 exploratory outputs. I opened file layouts and structural fields of the test tables only (column names, name formats, pair tables, whether weights are integers). I ran small simulations on synthetic splits, some placed on the totals and cluster labels of the open discovery animals. The scripts are listed at the end.

## Overall judgement

The measure is sound as a test against its own chance model. The loaders are careful and I found no bug that would bias a result. The protocol is not ready to freeze, for four reasons. First, the fly larva's left-right partners were found by graph matching on the very connectivity being tested, and that alone gives values well below 1 from pure chance. Together with proofreading aimed at left-right disagreements, it means H1 can be contradicted but cannot be supported in any useful sense. Second, the age trend in the discovery animals is reproduced almost exactly by a fixed regular core diluted with weak one-sided connections that are added with age. That is a published finding (Witvliet et al. 2021, Brittin et al. 2021), not a loss of regularity, and H2 and H3 cannot tell the two apart. Third, the window of totals 2 to 16 is not neutral between ages. Its stated reason is contradicted by the discovery data, and it was chosen with the adults' values in view. Fourth, H2 is close to certain to pass and close to impossible to fail, so passing it shows little. Each of these can be fixed before the freeze with work on open data only.

## Findings, most severe first

### 1. The fly larva's partners were chosen by matching connectivity. Must fix before freeze.

**What is wrong.** Winding et al. 2023 found left-right partners "using automated graph matching" that "minimizes the norm of their difference" between the left and right ipsilateral adjacency matrices, seeded with 406 earlier pairs and then reviewed by hand (`sources/papers/winding2023/paper.txt`, lines 62, 64 and 252 to 253). The partner of a neuron was therefore picked, in part, because its counts agree with the neuron's counts. D then measures that agreement.

**Why it matters.** This is circular for H1. Where a neuron has two to four look-alike candidates on the other side, matching alone pushes D far below 1 when the truth is pure chance.

**Evidence.** A simulation (`sim_match.py`) gave each cell type m members per side with identical chance counts onto T target pairs. With random partners D was 0.99 to 1.02. With partners chosen to minimise the squared difference of count vectors, D was 0.80 (m = 2, T = 10), 0.88 (m = 2, T = 30), 0.68 (m = 3, T = 10), 0.79 (m = 3, T = 30), 0.59 (m = 4, T = 10) and 0.76 (m = 4, T = 30). The structural check shows `predicted_pair` equals `pair` for 2,806 of 3,278 paired neurons, so most pairs are the matcher's.

**Fix.** Make the primary set of H1 the couples whose partners were not chosen by this matching. Two options, best first. (a) Restrict to the 406 seed pairs from earlier publications (refs 13, 21 and 33 of Winding et al.), if the list can be recovered. (b) Make the contralateral couples primary. The matching used only the ipsilateral subgraphs, so contralateral counts were not in its objective, though some bias carries over through each neuron's overall output. State the residual bias in words. In either case add finding 2's change.

### 2. Proofreading aimed at disagreements can make counts more regular than the truth. Must fix before freeze.

**What is wrong.** Section 7 says "Correcting real errors cannot make counts more regular than the truth, but uneven effort could." The first half is false. When correction is triggered by an uneven split, errors that happen to even out a couple survive and errors that widen it are removed. The result is more even than the truth even if every correction is right.

**Why it matters.** Winding et al. targeted proofreading at left-right disagreements and report that full proofreading of ten random interneurons changed 26% of edges, mostly by adding synapses. The "strongly supported" grade at 0.80 is reachable from a chance truth.

**Evidence.** Simulation (`sim_art.py`, part 4). Truth is pure chance (D = 1), recall 0.75 per synapse, which leaves D at 1.00. If couples whose split is more than 1 standard deviation from even (32% of couples) get the weaker copy completed, D falls to 0.69. At 1.5 standard deviations (12% of couples) it is 0.82, and at 2 (2%) it is 0.94. Completing both copies of a flagged couple, which is a fully correct repair, still gives 0.94, 0.95 and 0.98, because the flagged couples regress to the mean. Removing false synapses only from uneven couples gives 0.855 from a chance truth with false synapses at 30%.

**Fix.** Delete the false sentence. Drop the "strongly" and "weakly" grades of H1. Recast H1 so that only one outcome is clean. "D at or above 1 contradicts the generality of the pattern despite two biases towards regularity. D below 1 is reported as consistent with it and not evidence for it." Section 8's first bullet ("The pattern is emerging in a second phylum") should be reworded to match.

### 3. Adding weak one-sided connections with age reproduces the whole age trend. Must fix before freeze.

**What is wrong.** Section 1 reads the discovery set as "evenness fades with age". A duller reading fits the same numbers. Existing connections stay as regular as at birth, and adults gain many weak connections that sit on one side only. Witvliet et al. report that about 43% of adult connections are variable and weak (6.6 against 1.4 synapses per connection, `witvliet2021/paper.txt` line 58). Those connections fall inside the 2 to 16 window and are one-sided by nature. Mixing them into a regular core moves D towards and above 1.

**Why it matters.** H2, H3 and the dauer reading all compare D across ages in a window whose content changes with age. A pass would then restate a known result in new units. That would not be the new claim the study wants to make.

**Evidence.**
- In the discovery animals the share of couples with one copy empty is half the chance value at birth (0.12 observed against 0.25 expected in Dataset 1, 0.08 against 0.22 in Dataset 2). In both adults it equals chance (0.25 against 0.23 and 0.23 against 0.23) (`results/discovery_reference.json`).
- In both adults D falls steeply with the total. Dataset 7 gives 1.08, 1.07, 1.12, 0.93 and 0.60 for totals 2, 3 to 4, 5 to 8, 9 to 16 and 17 to 64. Dataset 8 gives 1.02, 0.91, 0.91, 0.76 and 0.52. Strong adult connections are as regular as young ones.
- Simulation (`sim_art.py`, part 3). A core with D = 0.45 gives 0.44 in the window. Adding one-sided weak connections as 20% of all connections gives 0.81, with bins 0.99, 1.18, 0.83, 0.47 and 0.41. That is the adult pattern. At 40% it gives 1.26.

**Fix.** Add an identity-matched analysis and make it co-primary for H2 and H3, and the main reading of the dauer. Keep only connections that are present in an independent animal at birth, for example in Witvliet Dataset 1, matched by homologue name. Selection by another animal does not condition on the focal animal's split, so the chance model stays valid. Run it now on discovery animals 2 to 8, using Dataset 1 to define the set, and record whether the age trend survives. If it does not survive, the study's claim must change before the freeze. Also add the one-sided share against its expectation as a named secondary for each animal.

### 4. The window of totals 2 to 16 is not neutral between ages, and its stated reason is contradicted. Must fix before freeze.

**What is wrong.** Section 4 justifies the upper limit by simulation S5. Under S5 a small true difference between copies swamps chance at large totals. In the discovery data the opposite holds. Totals 17 to 64 are the most regular bin in every animal that has them (0.29 to 0.60). Newborn animals have no couples above 16, while adults have 82 to 97. The window therefore drops the most regular adult couples and drops nothing at birth. DECISIONS.md item 9 shows the window was fixed with its effect on the adults in view ("With it the two discovery adults are not told apart from chance (1.02 and 0.85)").

**Why it matters.** The window adds about 0.16 to the adults and nothing to the newborns. With all totals from 2, Dataset 8 gives 0.69 [0.56, 0.84], which is more regular than chance by the frozen rule, and Dataset 7 gives 0.85 [0.71, 1.02]. Background claim 2 and NOVELTY idea 2 ("fades towards the chance level by adulthood") hold only inside this window. The window also makes H2 easier to pass.

**Evidence.** `results/discovery_reference.json`, fields `primary`, `all_from_2` and `ranges`. Section 4's "Nearly all worm couples lie in 2 to 16" is also not true of adults, where 12% to 14% of couples with a total of at least 2 lie above 16, and they carry a much larger share of the synapses.

**Fix.** State in the protocol that the window was chosen after seeing the discovery values, and quote both readings. Make "all totals from 2" co-primary for H2 and H3, or replace the fixed window with one scaled to each animal's synapses per copy (1.31 at birth, 2.57 and 2.85 in the adults). Keep S5 as the reason for the fly only, where it may apply, and say that the worm data contradict it.

### 5. H2 is nearly certain to pass and nearly impossible to fail. Must fix before freeze.

**What is wrong.** H2 is supported if an adult's lower end is above 0.49 and contradicted only if its upper end is below 0.49. The discovery adults' lower ends were 0.67 and 0.85. Three further forces push the new adults up regardless of biology. These are the window (finding 4), N2U's low recall (finding 9) and series 15's incompleteness (series 15 holds 1,408 synapses against 4,697 in series 14, `results/structure_gate.json`). Patchy, side-uneven incompleteness raises D. Series 15 still counts in the H2 verdict, although section 7 calls comparisons involving it descriptive. An adult with a true D of 0.60, which would be more regular than chance and well short of "fades to chance", passes H2. The reference 0.49 is also treated as exact. Its own interval is 0.38 to 0.61.

**Why it matters.** A pass shows only that the adults are not as tight as newborns. It does not test the stated idea that regularity fades towards chance.

**Fix.** Match H2 to the claim. One option is "supported if the lower end is above 0.65 (the top of the L2 to L3 band), contradicted if the upper end is below 0.65". Another is "supported if the interval contains 1 or lies above it". Carry the reference's uncertainty by bootstrapping the young discovery animals together with the test animal, or say plainly why a point is used. Add a completeness rule fixed now. For example, an animal whose first-copy share p lies outside 0.40 to 0.60 is marked "not interpretable" for H2. Otherwise remove series 15 from the H2 verdict.

### 6. The runner does not apply H1's frozen grades. Must fix before freeze.

**What is wrong.** `code/run_stage.py` lines 212 to 213 map H1 to "supported", "contradicted" or "not established" only. The 0.80 line in section 2 is not applied anywhere.

**Why it matters.** The frozen code must produce the frozen verdict. If finding 2 removes the grades, change the protocol and the code together.

**Fix.** Make the code and the rule agree before computing digests.

### 7. The cluster bootstrap is too narrow on the side that matters. Should fix.

**What is wrong.** The percentile interval of a ratio of sums, over 48 to 60 presynaptic classes, does not reach its stated 95% coverage. The 3.5% false "more regular" rate in section 6 comes from S1, which used 1,000 clusters of four couples. The real worm tables have about 50 to 60 unequal clusters. Clusters by presynaptic class also ignore dependence through postsynaptic cells, which crosses clusters.

**Evidence.** Simulation (`sim_cov.py`), with chance splits placed on the real totals and clusters of discovery animals and 400 sets each. Dataset 1 (218 couples, 48 clusters) gave 91.5% coverage, with the interval wholly below the truth, a false "more regular", in 5.3% of sets. Dataset 6 (414 couples, 57 clusters) gave 94.3% and 3.8%. Dataset 8 (583 couples, 60 clusters) gave 91.8% and 6.0%. The nominal value is 2.5%, and the Monte Carlo error is about 0.8 points. The difference test with equal truths said "supported" in 3.8% (both chance) and 4.5% (both D near 0.6, varying by cluster) of sets. Adding left-right effects on postsynaptic pairs (`sim_pow.py`, standard deviation 0.5 on the log scale) raised the false "supported" rate of the difference test to 9%.

**Fix.** Use a bias-corrected (BCa) or studentised cluster bootstrap. Or require both the interval and the binomial chance test to agree before saying "more regular than chance". Add a two-way resampling of presynaptic and postsynaptic classes as a sensitivity check. Note also that the chance test and the interval already disagree on a discovery adult. Dataset 8 has p = 0.013 for "more regular" while its interval contains 1. Say which one governs the wording.

### 8. "Independent errors can only move D towards 1" needs limits, and a counting artefact is missing. Should fix.

**What is wrong.** The statement is true for misses that strike each synapse independently and for false synapses added independently. It is not true for errors that depend on neighbouring synapses or on the other copy.
- **Merging.** Two close active zones scored as one is not an independent error. If every pair of true synapses is merged, a chance truth reads as D = 0.456 (`sim_art.py`, part 1). That is the newborn range. If each extra synapse merges with the one before at probability 0.3, D is 0.85. Merging is plausibly commoner in thin young neurites and at lower resolution.
- **A shared template.** Every worm team knows the canonical wiring. If ambiguous synapses are more often accepted when they fit it, the errors are correlated with the other copy and D falls. The effect would be strongest where synapses are small and ambiguous, which is in young animals. Comparing two animals does not escape it, because the template is the same for both.
- **Consensus.** Witvliet's two-of-three rule (`witvliet2021/paper.txt` line 120) acts on each synapse separately, so it behaves like thinning and is safe. It would not be safe if disagreements were settled by looking at both copies, and nothing in the text says either way.
- **Partner matching and targeted correction** (findings 1 and 2).
- Duplicating a synapse at random pushes D above 1, so it does not threaten the claim.

**Fix.** Reword section 4's "Reading" so it names these limits. Add merging and the shared template to section 7, for the worm as well as the fly. Before the freeze, check on the discovery animals whether D differs between single-section and multi-section synapses, using the synapse sizes in Witvliet's Supplementary Table 3. Pre-register for Pristionchus a secondary D on the `sum` column (synapse weight in sections).

### 9. H3 is confounded by recall, and the White data's provenance is not stated. Should fix.

**What is wrong.** N2U and JSH hold almost the same number of ring-neuron synapses (3,740 and 3,702, `results/structure_gate.json`), although N2U is the older animal. In Witvliet's series the adult holds about 1.7 times the L3 count (6,575 against 3,893 in `results/gates.json`, G2). N2U's recall against truth is therefore likely lower than JSH's. Brittin et al. 2021 report that N2U was imaged only on every other section from section 183 (`brittin2021/EXTRACT.md` line 9). Single-section synapses there would be missed. By the protocol's own rule, lower recall moves D(N2U) towards 1 more than D(JSH). For example, true D of 0.6 in both, with recall 0.8 in JSH and 0.6 in N2U, gives 0.68 and 0.76. That is a gap of 0.08 from recall alone.

The NemaNode White files also differ from the Witvliet files that gate G2 checked. Of 1,629 chemical rows in N2U, 1,424 have no synapse ids (all neuron-to-neuron rows). The rows with ids are the Zhen-lab muscle additions. Witvliet et al. say the N2U data "was taken from wormatlas.org" (`witvliet2021/paper.txt` line 171). G2 validates the reader's arithmetic, not what one White entry means. It is not documented whether White's original scoring ever filled one side from the other.

**Fix.** Add the recall threat to section 7 with these numbers, and say that "matched totals" does not address it. Before the freeze, write down what is known about how the wormatlas N2U and JSH tables were scored. In particular, record whether every bilateral neuron was scored on both sides. If that cannot be found, say so in the protocol and treat N2U and JSH as weaker evidence than Pristionchus.

### 10. The share p is taken from all totals but used in the window. Should fix.

**What is wrong.** `measure.summarise` sets p from every couple with at least one synapse, which is dominated by large couples. For left against right, p is near one half and this does not matter. For the between-animal legs p is far from one half (0.15 to 0.48 in the discovery pairs, and about 0.23 for series 14 against 15). There a gap between the small couples' share and the global share can move D either way, including below 1.

**Evidence.** Exact calculation for a binomial truth on a mix of totals 2 to 10 (`sim_art.py`, part 5). A small-couple share of 0.80 with a global share of 0.75 gives D = 0.933. A share of 0.20 with 0.25 gives 0.933. A share of 0.32 with 0.25 gives 1.32.

**Fix.** Estimate p inside the analysed range (or inside each bin) for all legs. Report the global value beside it.

### 11. The dauer's two bands rest on a premise the structure gate contradicts. Should fix.

**What is wrong.** Section 5.1 calls the dauer "an animal arrested before most of that growth". The dauer table holds 5,707 ring-neuron synapses and 642 couples in the window. The L3 discovery animal holds 3,893 synapses and 414 couples, and the adults 6,575 to 7,099 synapses and 583 to 594 couples. Counts from different teams are not strictly comparable, but nothing here shows an animal short of growth. The "L2 and L3" band is also misquoted, see finding 15.

**Fix.** Compare the dauer on synapses per copy, measured the same way for every animal, and state that value before the run. If the dauer is not low on that measure, drop the growth-against-time reading and keep the dauer as a plain descriptive value.

### 12. The novelty claim is stated before a directly relevant paper is read. Should fix.

**What is wrong.** Section 1 says "None compares synapse counts with a chance model in the worm or the fly larva." Richter and Schneidman 2024 fit stochastic generative models to the developing worm connectome and are known by abstract only. NOVELTY.md says it "must be read before any paper is written". It bears on the novelty claim, so it should be read before the claim is frozen. Takemura 2015 (variance near the mean in the adult fly) is also unread.

**Fix.** Read Richter and Schneidman 2024 before freezing. Until then, scope the sentence to "none of the eight papers read".

### 13. Missing secondaries for cells and couples that change with age. Should fix.

**What is wrong.** Post-embryonic neurons join the ring after birth. Their connections are younger and may be less settled, and they are absent at birth by definition. `worm.neuron_info` already records `embryonic`, but the left-right analyses do not use it. Couples between homologues (AL onto AR against AR onto AL) are kept. One ambiguous site scored in both directions would even them out. The effect is small (5% such couples gave 0.974 from chance, `sim_art.py`, part 6) but cheap to remove. The fly primary set keeps about 80 neurons flagged as incomplete, with a developmental defect or with a missing axon or dendrite. These push D up.

**Fix.** Pre-register three secondaries. These are embryonic neurons only, without homologue-to-homologue couples, and the fly without flagged neurons.

### 14. Freeze mechanics. Should fix.

`check_freeze` verifies only the files listed in `frozen_digests.json`, which does not exist yet. Include `PROTOCOL.md`, `code/run_stage.py`, every file in `code/c5/`, every raw data file in `data/raw/` and the C4 Witvliet synapse list that stage A reads.

### 15. Numbers that do not match the saved outputs. Note.

- Section 5.1 gives the L2 and L3 band as 0.58 to 0.65. Witvliet Dataset 4 (0.575) is an L1 at 16 h (`witvliet2021/EXTRACT.md` line 9). The L2 and L3 animals give 0.645 and 0.596, so the band is 0.60 to 0.65. Either relabel it "late L1 to L3" or change the numbers.
- Section 2 (H3) bases its power on S7 "with 400 couples per animal". In S7, 400 is all couples, and the comment in `simulate_controls.py` line 81 says about a quarter fall in the window. Under that script's own rate model 69% of couples do (76% of couples with a synapse), so 400 there means about 275 in the window. S7 also used 100 independent clusters of four. My rerun on real designs (Datasets 6 and 8, 414 and 583 couples) gave power 0.49 for 0.7 against 0.9. The stated "about half" is right, but for the wrong reason. Cite the rerun instead.
- Section 6 says every loader reads "at least 170 neurons with at least 150 of them paired". That is true of the outputs (minimum 170 and 152), but the gate itself tests 100 and 80.
- `gates.py` says G3 also checks a planted regularity of one half. The code computes it and throws it away, and the construction (`rng.binomial(m - xs, 0.0)`) does nothing.
- Section 2 calls the three youngest animals "newborn worms". Dataset 3 is 8 h old.
- The 0.80 arithmetic treats "75% of synaptic sites attached" as per-synapse recall. If both the presynaptic and the postsynaptic site must be attached, recall is nearer 0.56, and a newborn value reads as 0.66 to 0.71.
- Section 1 says imaging "does not explain the trend". With eight animals and two methods that is too strong. Within the adults, the TEM animal with weak contrast (7) is looser than the SEM animal (8), which is what lower recall predicts. Say "does not by itself explain".

### 16. Smaller points. Note.

- `raw_cv` includes couples with a total of 1, where the value is always 1.41. It has not been checked against Witvliet's Extended Data Fig. 1d. Add a gate that reproduces the published values on the discovery animals, or say the two are defined differently.
- The binomial chance test ignores clusters. That is exact under the strict chance model and fine "beside" the interval, but it explains why the two can disagree (finding 7).
- The bootstrap keeps p fixed across resamples. This is negligible for left against right but slightly narrow for the between-animal legs.
- H1 does not touch age. A pass or a fail says nothing about whether regularity fades. Say so in section 8.

## Checked and found sound

- **Worm partner rule.** Partners by a final L or R within one class. Names such as AVL, AQR and RIR, which end in L or R but are unpaired, fall back to themselves. The longest-class match handles SMDD against SMD and IL1D against IL1.
- **Worm couples.** Each couple is counted once through the `seen` set with a left-first key. Self-pairs are dropped. Couples with a midline cell, or with a partner absent from the animal, are flagged as sharing a cell and leave the primary set. Contralateral and homologue couples are built correctly. D does not depend on which copy is first, because swapping x and y with p and 1 − p leaves every term unchanged.
- **Fly pairs.** All 3,278 paired neurons have symmetric partners on opposite hemispheres, with no self-pairs and no partner on the same side. Edge weights are all integers. Self edges (577) are dropped. Both members must pass the `paper_clustered_neurons` filter (2,772 neurons, 1,386 pairs). The filter is a true boolean.
- **Pristionchus.** `count` is synapses and `sum` is the section weight. The `_roi` handling is applied to both ends. Rows typed `e` and `connector` are excluded. Uncertain names ("FLPR?", "VA3_2") drop out.
- **Dauer.** The cell index reproduces all eight Witvliet animals in the same workbook exactly.
- **NemaNode reader.** For chemical rows `len(syn)` is the synapse count. The three entries of weight 2 are on muscle rows, which are dropped.
- **Statistics.** Conditioning on n is valid under the binomial chance model. Selecting couples by their total does not bias D under that model. Over-dispersed independent copies give D above 1 at every total (beta-binomial), so selection cannot create D below 1 from them. Only a mis-set p can (finding 10). D is unbiased at 1 under chance (S1, G3).
- **Recall rule.** The thinning rule 1 − r(1 − D) and the section 2 arithmetic for 75% and 50% recall are right for a constant D.
- **Runner.** The H2 and H3 verdict code matches the protocol text. Stage B's same-side and other-side split is correct.
- **No leak.** The dry run scrambles every test split before computing anything. No real split statistic appears in any saved output.

## Simulations run by the reviewer

All are on synthetic splits. Where real structure was used, it came from the open discovery animals (totals and presynaptic classes of Witvliet Datasets 1, 6 and 8). Each ran in under a minute inside the memory cage. The scripts are in the reviewer's scratchpad, `<scratch>/`. That folder may be cleared, so the designs are given here.

- `sim_cov.py`. Coverage of the frozen interval and false rates of the difference test. 400 sets, 1,000 resamples each. Splits were either binomial or "as even as possible" at a rate set per cluster.
- `sim_art.py`. The share of couples in the window under S6's model. Merging. Size read in units. Core plus one-sided connections. Proofreading triggered by uneven splits. p set from all totals. Two-way scoring of homologue sites.
- `sim_pow.py`. H3 power on real designs. False rates of the difference test with left-right effects on postsynaptic pairs.
- `sim_match.py`. Partners chosen by matching count vectors, against random partners.

## Second pass, after the rewrite

Written on 29 November 2026 by the same reviewer, under the same rules. No statistic of a real split was computed for any test animal. I read the new protocol, `REVIEW-answers.md`, every changed script and every new output. I ran small simulations on synthetic splits placed on the totals and clusters of discovery animals 7 and 8. The scripts are listed at the end.

### Overall judgement

The rewrite is a real improvement. The fly larva, the window and the age hypotheses are gone. The identity-matched split is defined from a discovery animal and is free of any conditioning on the test splits. Every number in the protocol matches the saved outputs. I found no bug and no leak in the runner or the loaders, and the dry run is clean (every verdict "not established", every D near 1). One thing stops the freeze. The pooled analysis by team treats the same cell class in two animals as two independent clusters. When class effects are shared, that makes the primary interval too narrow, and the chance test does not catch it. The fix is a one-line change of cluster label plus a rerun of the rule check. After that, and with the wording fixes below, the protocol is fit to freeze.

### Status of the first review's must-fix findings

| No. | Finding | Status | Why |
| --- | --- | --- | --- |
| 1 | Fly partners chosen by matching the wiring | Resolved | The fly is removed, and section 7 says why |
| 2 | Proofreading aimed at disagreements | Resolved | The false sentence and the hypothesis it served are gone |
| 3 | One-sided additions reproduce the age trend | Resolved for H1, in part for H2 | The newborn's connections are now the primary set, and the age claim is dropped. But the newborn's connections are also the strong ones, so H2 still mixes "absent from the newborn" with "weak" (finding 2 below) |
| 4 | The 2 to 16 window | Resolved | All totals of 2 or more. The history is in section 7 |
| 5 | Old H2 nearly certain to pass | Resolved in part | The old H2 is gone. The new H2 has a milder form of the same weakness (finding 2) |
| 6 | Runner and rule disagreed | Resolved | `h1`, `h2` and `overall` in `run_stage.py` match sections 2 and 4 word for word |

### Findings

#### 1. The pooled team interval counts one class in two animals as two independent clusters. Must fix before freeze.

**What is wrong.** `run_stage.stage_a` (lines 109 to 113) labels clusters `animal:class`. In the White team, N2U:AVA and JSH:AVA are then resampled as if they were unrelated. If a class tends to be regular or loose in both animals, through biology or through the team's way of scoring it, the two clusters are correlated. The bootstrap then sees about twice as many independent units as there are. The chance test cannot catch this, because binomial noise is smaller than class-to-class variation.

**Evidence.** `sim_pool.py` used the 578 couples of the newborn's connections in discovery animals 7 and 8 as a two-animal team (52 classes, 104 animal:class clusters). Half the classes, shared by both animals, split evenly more often than chance and half were beta-binomial. For a true D of 0.94, `animal:class` labels gave 84% coverage. In 12.7% of sets the interval lay wholly below the truth, and the chance test agreed every time, so the frozen rule would have said "more regular than chance" from a near-chance truth. Labelling by class across both animals gave 91% coverage and 7.0%. For a true D of 0.80 the figures were 85% and 10.7% against 93% and 5.0%. The rule check in `results/discovery_core.json` used single animals and a plain binomial null, so it could not show this.

**Fix.** In the pooled analysis, label clusters by class alone, so that one class in both animals is resampled together. Do the same in `measure.contrast`, which already resamples a label jointly across the two groups. Add a rule check on a two-animal pooled design to `discovery_core.py` and quote its false rates in section 4. Single-animal reports can keep `animal:class`.

#### 2. H2 is close to a test of "strong connections are regular". Should fix.

**What is wrong.** The newborn's connections are the strong ones. In discovery animal 8 their mean total is 13.8 against 5.0 for the others (`results/explore_core.json`, Q2). D falls with the total in every animal. So the plain contrast of H2 will probably pass for that reason alone, and section 1 says so honestly. Two things still claim more than this. First, section 8's third bullet reads "H2 not supported" as "not special to the newborn's". By symmetry a reader will take "H2 supported" as "special", which the plain contrast cannot show. Second, the power of the matched contrast is overstated. In S7 both groups are drawn from the same distribution of totals, so matching changes nothing there. In the real data a few weak couples carry large weights, and the matched intervals in the discovery adults are about 0.75 wide.

**Fix.** Pick one of two options. (a) Keep H2 as it is, rename it "connections absent from the newborn, mostly weak, are looser", and delete the "special to the newborn's" reading from section 8. (b) Make the size-matched contrast the primary H2. Weight both groups to their pooled distribution of size classes, keep only classes with at least 10 couples in each group, and redo S7 with the real imbalance of totals so that its power is stated honestly. Option (a) is the quicker, honest choice.

#### 3. The chance tests hold p fixed although it was estimated from the same data. Should fix.

**What is wrong.** `chance_p` and `two_sided_evenness` simulate at the estimated p without estimating it again in each draw. The observed D is biased slightly low (0.992 on the newborn design of animal 8, against the exact value 0.9936). The simulated draws carry no such bias.

**Evidence.** `sim_twosided.py`. Under chance on that design, the two-sided test said "more even" at 0.025 in 4.0% of 300 sets and at 0.05 in 6.7%. Simulated controls S1 show the main D at 0.98 to 0.99 under chance for the same reason.

**Fix.** Estimate p again inside each simulated draw, in both functions. This is a two-line change.

#### 4. One share p is used across the two animals of a team. Should fix.

**What is wrong.** `group_stats` estimates one p over the pooled couples. If the two animals' sides differ in completeness (for example series 15 against series 14), the gap adds a term that grows with each couple's total. That raises D, more for the strong core than for the rest. It is conservative for H1 and H2, but it costs power for a reason that has nothing to do with the hypotheses. The per-animal flag `sides_evenly_complete` is computed but not used.

**Fix.** In the pooled analysis, use each animal's own p for its couples, in the deviation and in the binomial variance.

#### 5. Two claims in sections 1 and 7 go beyond their evidence. Should fix.

- **"Synapses are not larger in the young animals."** Measured in sections, the young are smaller (3.2 to 3.8 against 5.0 in animal 8). Measured in volume, animal 2 is larger than animal 8 (mean 272,733 against 218,519). Volumes are in voxels, and sections differ in thickness between TEM and SEM animals, so neither measure compares cleanly across animals. Write "synapse sizes give no clear sign of merging in the young, though sizes are not comparable across imaging methods". The test that drops single-section synapses is the better evidence, and it can be cited instead. With them dropped, D stays at or below what random thinning predicts in every animal with sizes (0.36 to 0.43 against 0.44 to 0.50 in animals 1 to 3, and within 0.02 of it in animals 4 to 8).
- **Secondary 2, "an annotator who filled in a missing copy cannot produce it".** That holds for S9's model, which adds one synapse to an empty copy. It fails in part for an annotator who searches the empty copy until it roughly matches the other copy. In `sim_fill.py` (chance truth, recall 0.7) that moved the two-sided ratio from 1.07 to 1.05 and 1.03, for fill rates of 0.3 and 0.6, while D overall fell to 0.98 and 0.91. Write "removes most of the part". In section 6, say that S9 is the mildest form of filling.

#### 6. Smaller points. Note.

- **Power.** The power figures in section 2 come from S6, which uses independent clusters of five couples. Real team designs have 50 to 104 unequal clusters, so the true power is somewhat lower. Say so in one sentence.
- **Papers read.** NOVELTY.md says Richter and Schneidman was read by term search, not in full. "Eleven papers read" in section 1 should say ten in full and one in part.
- **Partners.** Section 3 says partners "are not chosen by how alike their wiring is". That is stated by Cook et al. for Pristionchus but not documented for the White or Yim data. Add "as far as the sources say".
- **Same team as Witvliet?** The dauer workbook holds the eight Witvliet animals with the same cell index. Check whether Yim et al. reused Witvliet's annotation rules. If they did, the dauer is less independent of the discovery set than "another team" suggests.

### Checked in this pass and found sound

- **No conditioning on the test splits.** The newborn set comes from Witvliet Dataset 1 alone. Membership of a test couple depends only on its name and on n ≥ 2, the same filter for both groups. Pristionchus is matched by Cook's homologous names, which Cook et al. say were not assigned from connectivity.
- **Orientation of couple keys.** The only Dataset 1 names that end in L or R without a partner are PVR and RIR, which are unpaired classes. So newborn and test keys line up.
- **`contrast`.** The joint resampling is correct. One label draws its couples in both groups, and a label present in one group adds nothing to the other.
- **`two_sided_evenness`.** The rejection sampler gives the right conditional distribution given p. Its only problem is finding 3.
- **The verdict rule.** Needing both the interval and the chance test is sound and more conservative. Its single-animal false rates (2.5% to 3.5%, `results/discovery_core.json`) are quoted correctly.
- **Runner and loaders.** The H1, H2 and overall code matches the text. Couples sharing a cell are dropped before every primary analysis. The between-animal legs use the newborn's ordered pairs. The dry run scrambles every split, including the between-animal and section-weighted tables, before any statistic is computed, and nothing in any output is a statistic of a real test split. `check_freeze` now also fails if a frozen file is missing. The test reads its Witvliet tables from inside the study folder.
- **Numbers.** Every number in sections 1 to 6 matches the saved outputs. This covers the table of seven animals, the adult intervals and gaps (the matched −0.30 is −0.305 rounded from −0.3047), the between-animal values, the couple counts in section 3, the power figures, the false rates and the simulated limits.

### Simulations run in this pass

These are in the same scratchpad folder as before.
- `sim_pool.py`. Pooled two-animal design from discovery animals 7 and 8, with class effects shared by both. Coverage under `animal:class` against class-only labels. 300 sets each.
- `sim_twosided.py`. Calibration of the two-sided test, and the bias of D under chance, on the newborn design of animal 8.
- `sim_fill.py`. A copy filled by matching the other copy, and a check for partnerless L or R names in Dataset 1.
