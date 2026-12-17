# C5. What is already known. Reads of 29 November 2026

Ten papers were read in full by separate readers, and an eleventh by the hub into a fixed template (`sources/papers/<name>/EXTRACT.md`). Every quote in the extracts was checked against the saved text by script (93 of 93 found). The hub then opened the passages the verdict hinges on. One more is known by abstract only and is listed at the end.

## The idea being checked

1. **Regular counts.** The number of synapses in a connection varies less between its copies than chance at a shared rate would give.
2. **Age.** Measured against chance, this regularity is strongest at birth and fades towards the chance level by adulthood.

## What each paper shows

| Paper | Animals | What it shows that bears on the idea | What it does not do |
| --- | --- | --- | --- |
| Durbin 1987, thesis chapter 7 | One L4 and one adult worm, both sides | Weak connections are the unreliable ones. Two sides of one animal agree more often than two animals (87% against 75% of connections). Calls the variation "mostly due to random fluctuation" | No chance model for counts. One animal per age. Its tables are missing from the public file |
| Witvliet et al. 2021 | Eight worms, birth to adult | Raw left-right asymmetry (coefficient of variation of synapse number) falls with age. About 43% of adult connections are variable and they are weak | No chance model. Says that animal-to-animal variability at each age was not assessed |
| Brittin et al. 2021 | The same L4 and adult as Durbin, four sides | A "core and variable" mixture model for whether a contact or synapse is present on 0 to 4 sides | The model is about presence, not counts. The two ages are pooled |
| Gerhard et al. 2017 | One first-instar and one third-instar fly larva, one circuit | Raw left-right asymmetry of normalised input is lower at the third instar. Read as a target value "achieved more precisely" with age | No chance model. About five times more synapses at the later stage, so a raw coefficient of variation would fall under chance alone |
| Winding et al. 2023 | One first-instar larva, whole brain | Weak connections are mostly one-sided, strong ones mostly two-sided | Judges presence, not counts. Left-right partners were used to target proofreading, so the sides are not independent. 75% of synaptic sites are attached to a neuron |
| Pedigo et al. 2023 | The same larva | Tests of left against right as networks | States that no test uses the synapse counts |
| Schlegel et al. 2024 | Two adult flies, three hemispheres | Chance that a connection is found again as a function of its strength. A simulated model of technical noise. Variability exceeds that noise overall | Adults only. No count model against chance. Proofreading sometimes used left-right matching |
| Tobin et al. 2017 | One adult fly, one glomerulus on both sides | "Connection noise" between sister neurons, coefficient of variation 0.31 | No chance model |
| Takemura et al. 2015 | One adult fly, seven repeated columns of the medulla | **Compares synapse counts across the columns with Poisson and binomial models.** The counts vary more than chance, and the excess is put down to several contacts opposite one presynaptic site. Counts of presynaptic sites match Poisson. Contact area predicts synapse number poorly | Repeated columns in one adult, so no left against right, no second animal and no age. Nothing more regular than chance is reported |
| Richter and Schneidman 2025, PNAS (doi via PMC12664000) | Ten worm connectomes | Stochastic generative models of whether each connection is present, from cell type, distance and birth time. Says more connectomes are needed to estimate natural variability | Models presence, not counts. No Poisson or binomial model of counts and no left against right. Read by the hub by term search and at the passages on variability, not by a separate reader |
| Cook et al. 2025 | Two adult Pristionchus heads and ten C. elegans samples | Classes connections as shared, species-specific or variable by presence. The largest connections are the shared ones | No chance model for counts. No comparison of the two animals' or the two sides' counts |

## Verdict

**Partly known in words, not done as a test.**

- **Known.** Weak connections are unreliable. Two sides of an animal agree better than two animals. Raw asymmetry falls with age in the worm and in the fly larva.
- **Done for the adult fly.** Takemura et al. 2015 tested counts across repeated columns against Poisson and binomial models and found more variation than chance. That agrees with what this study expects of adults. It was read on 29 November after the owner supplied the file, and it corrects the first draft of this note, which said no paper had used a chance model.
- **Not found.** Any such comparison in the worm, in the fly larva or in any young animal. Any report that counts are more regular than chance. Any comparison of ages against chance. Any claim that regularity against chance is highest at birth.
- **A point of tension that makes the question worth asking.** Two papers read the fall of raw asymmetry with age as wiring becoming more precise. A raw coefficient of variation falls when counts grow even if nothing else changes. The exploratory look at the eight worms (in `../C4-worm-genes-stable-wiring/`) points the other way once chance is taken out. This study must cite both papers and show both measures side by side.
- **A correction to the first scout.** The scout suggested the fly larva and the adult fly as clean second animals. They are not clean. In the larval brain the two sides were proofread against each other, and in both fly datasets a share of synapses is missing or false, which pushes any count measure towards chance.

## What the reads change in the design

- Report the raw coefficient of variation next to the measure against chance, so the two can be compared with the published figures.
- Comparisons between two animals do not depend on what an annotator saw inside one image stack. They are the cleaner leg wherever two animals of similar age exist.
- Strong connections in the fly have tens to hundreds of synapses. There a small real difference between the sides swamps chance, so the measure is read only for totals from 2 to 16, and by size class otherwise.
- The contact law of the worm look (synapse number rising with contact area) may not hold in the fly, where Takemura et al. 2015 and Scheffer 2021 find contact area a poor predictor. It stays a secondary matter here.
- Imaging differs between the eight worm datasets (three by transmission and five by scanning electron microscopy, mixed across ages), so the age trend there is not a trend in the microscope.

## Known by abstract only

- Scheffer 2021, bioRxiv 10.1101/2021.05.15.444029. Synapse number against contact area in the adult fly.

## Added after the pre-freeze review, 29 November 2026

The review showed that the first reading of the discovery animals, regularity that fades with age, is matched by a regular core diluted by weak connections added with age. That second picture is close to the published split into stable and variable connections (Witvliet et al. 2021) and to the "core and variable" model of Brittin et al. 2021. What is not in those papers is the test against chance. They class a connection by whether it is present. This study asks whether the counts of the two copies are more alike than chance, for connections defined by an independent newborn animal.
