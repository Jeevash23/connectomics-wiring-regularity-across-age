# C5. Amendment 6, draft 2. A second kind of animal. The three-day larva of Platynereis (30 November 2026, for a second review)

A dated addition to `PROTOCOL.md`. Nothing in the protocol, in the earlier amendments or in any result is altered. This amendment uses public tables, the laptop only, and no money.

**Draft 1 and its review.** Draft 1 (`AMENDMENT-6.md`) failed its review on 30 November (`REVIEW-amendment-6.md`). The code matched the text. The faults were in what a result could mean. Draft 2 makes every fix the review asked for.
- **Fault 1.** A second bar is fixed for the stronger reading, and a named set without the doubtful types is written out as a list.
- **Fault 2.** G1 is renamed and made descriptive. G2's reading is replaced by a contrast of listed against unlisted couples at matched totals.
- **Fault 3.** Pairs with a cell absent from the published graph are brought back, counted from the authors' per-synapse records, as a second set that a pass must also clear.
- **Fault 4.** "Not seen" becomes "Not detected in this animal" with a fixed sentence on power. "Less regular than chance" has its own reading. A diagnostic of cell totals is added after the test. The claim that a failure is cleaner than a pass is deleted.
- **Fault 5.** The readings are narrowed to what a pass would bear.
- **Fault 6.** A share kept apart for same-side and cross couples is added as a secondary.
- **Fault 7.** An interval from resampling receiving types is reported beside the main one and enters the reading.
- **Fault 8.** The tracing team's review of each type as a unit is carried into the reading.
- **Fault 9.** The count-unit gate reports the share at one or two sections and the smallest total it saw.
- **Fault 10.** A secondary without couples between the two cells of one pair is added.
- **Fault 11.** The wording is corrected, the non-neuronal pairs are stated, and the share flag is tied to a reading.

## Why

Everything this study has found sits in one species. The regularity holds in C. elegans, by hand and by machine. It did not show in Pristionchus or in the dauer. A scout of other animals (`SCOUT-other-animals.md`) found one that can be tested, with one named risk. It is the three-day larva of the marine worm Platynereis dumerilii, an annelid, traced by hand in another laboratory (Verasztó et al. 2025, eLife, doi 10.7554/eLife.97964). Its synapses have one sending and one receiving cell each, so no rule is needed to assign partners.

**Status of the animal.** New. The scout, the hub, the builder and the reviewer opened its files to learn their format and to count cells, pairs, couples and totals. No count of one side has been compared with a count of the other side.

## Material, fixed before any analysis

- **Files**, pinned by the digests in `data/raw/_scout-2026-11-30/MANIFEST.tsv` and `data/raw/MANIFEST.tsv`.
  - `platynereis-annotations/full_connectome_graph.gexf`. The authors' directed graph, keyed by skeleton number, with the number of synapses on each edge.
  - `platynereis-annotations/with_soma_all_annot.txt`. One row for each skeleton and annotation. It gives the side, the body segment and other marks.
  - `platynereis-annotations/neuronal_celltypes_table.csv`. The skeletons of each cell type.
  - `platynereis-veraszto2024/Supplementary_File1.csv`. References and listed partners of each type.
  - `platynereis-catmaid-connectors/skeleton_<n>.json`. The per-synapse records of all 346 paired cells from the authors' public database (project 11), each pinned by its line in `MANIFEST-catmaid.tsv` in that folder.
- **Everything is keyed by skeleton number.** The name list on disk does not follow the node order of the graph, so no name is joined by position. Types are matched between files by their CATMAID annotation, because 27 type names are spelt differently in the type table and in Supplementary File 1.
- **The type table.** It wraps long lists of skeletons onto extra lines. The loader joins them back to the row above.
- **Removed before grouping.** Two cells listed under two types. Neither sits in a type and segment that forms a pair. The types SN-YF5cil and pygPBunp, which the paper names as unpaired or asymmetric. Midline cells, which have no side and are not candidates for a left or right counterpart. So a type with one left, one right and one midline cell in a segment gives a pair.
- **Left and right partners.** For each cell type, its sided skeletons are grouped by body segment. A group is used only if it holds exactly one cell marked left and one marked right. Those two cells are partners. Groups with several cells on a side are left out, because pairing them would need matching. A type that has a sided cell without a single body segment gives no pair, because that cell could belong to any group.
- **Left out after grouping.** A pair is dropped if either cell is marked `immature neuron`. Groups are formed before this step, so dropping an immature cell cannot turn a group of two on one side into a pair.
- **Non-neuronal pairs are in.** Muscles, glands, glia and pigment cells that pair by the same rule are kept. They only receive. There are 47 such pairs of 173, eleven of them in the main set.
- **Two sets of couples.** The published graph left out cells with fewer than three synapses and cells outside its largest connected part. A pair with one such cell is a pair whose two cells differ, so leaving it out would favour regularity.
  - **The main set.** Couples whose two pairs both have both cells in the graph. Counts come from the graph.
  - **The full set.** The main set and every couple that involves a pair with a cell absent from the graph. For those couples both copies are counted from the per-synapse records of the four cells involved. If a record were missing the couple would fall back to zero-fill, which errs against regularity. No record is missing.
  - How many of these pairs have one cell absent and how many have both is a comparison of the two sides. It is counted only in the output of the test.
- **Couples.** As in the protocol. A couple is the connection from cell i to cell j and the connection from i's partner to j's partner. The first copy is the one whose sending cell is on the left. A couple is used if it holds two or more synapses in all. No couple has a cell in both copies. Self-connections are left out. Couples between the two cells of one pair are kept, as stage A kept them. The cluster of a couple is the cell type of its sending cell.

## Two gates before any left and right comparison

- **Structure.** The loader must find at least 100 pairs wholly in the graph and at least 200 couples of two or more synapses in the main set.
- **The unit of the count.** One edge weight must stand for a number of synapses and not for a number of sections. This is checked on the per-synapse records for the 200 edges of the 100 main-set couples with the largest totals, pooled over both sides and with no comparison between sides. A section is 40 nm. If more than a quarter of the synapse markers sit in the directly neighbouring section of the same cell pair within 500 nm in the plane, the count is taken to be by section and the test is declared **uninformative**. The share at one or two sections and the smallest couple total seen are reported as description. If the database cannot be reached, the gate is recorded as not run, and the report says so next to the result.

## The hypothesis and its reading

The newborn's connections are a C. elegans idea and have no counterpart here. The prediction is therefore about all couples.

**P1. In the Platynereis larva, the couples of two or more synapses are more regular than chance.** The measure and the verdict rule are those of the protocol, unchanged (`code/c5/measure.py`). The verdict "more regular than chance" needs the interval from resampled sending types to lie below 1 and the chance test to be at most 0.025. The verdict is computed in the main set and in the full set.

**The second bar, fixed now.** It is met in a set when the verdict there is "more regular than chance" and the upper end of the interval is below 0.80. In the review's models, pairing through wiring-based types rarely reaches that on average, except by dropping a fifth of all pairs outright.

**For reference, known before.** All couples of two or more synapses give about 0.5 in young hand-scored C. elegans, 0.68 in the hand-scored adults and about 1.0 in the Pristionchus adults.

**The chance level does not hold if typing used wiring.** The rehearsal's coin flips give the verdict "more regular" in about 2% of draws. If the authors' types were built partly from synapse numbers, pure chance gives that verdict in 12% to 85% of draws in the review's models, depending on how strong the typing step is.

**The readings, fixed in advance, in this order.**
1. **Uninformative** if a gate fails.
2. **"The two sides differ more than chance, as uneven tracing would make them"** if the main set is "less regular than chance".
3. If the main set and the full set are both "more regular than chance".
   - **With the second bar met in both sets.** "In the Platynereis larva, the left and right copies of connections between cells that the authors identified as counterparts are more alike than binomial chance, by more than pairing through wiring-based types produced in our models. Hand tracing reviewed type by type could still produce this."
   - **Otherwise.** "In the Platynereis larva, copies of connections between cells paired through the authors' cell types are more alike than binomial chance. Because the types were defined partly by wiring, this is not evidence that the regularity seen in C. elegans is present in an annelid."
4. **"Not established in this animal. The main set of couples is more regular than chance, but the full set, which adds the pairs that the published graph left out, is not."** If only the main set is "more regular than chance".
5. **"Not detected in this animal."** Otherwise. This reading always carries the sentence "The test had at best even odds (43% to 56% in two sets of 200 simulations) at a dispersion of 0.78 with even tracing, and uneven tracing of single cells, which loose fragments make likely here, lowers that further. So this does not show that the regularity is absent." If the first copies hold a share of the synapses outside 0.40 to 0.60, it also says that this points to one side traced more fully.

**Sentences that go with readings 3 and 4.**
- "Cells were paired through cell types that the authors defined partly by wiring, which can make the two sides look alike."
- "Each cell type, both sides together, was reviewed as a unit by the tracing team, which could make the sides alike."
- **With reading 3 only.** If the interval from resampling receiving types reaches 1 in the main set, the report says "The interval from resampling receiving types reaches 1, so the result may rest on a few receiving cells." If listed couples are tighter than unlisted ones at matched totals (G2 below), the report says "Couples whose connection is named among the main partners of a type are tighter than the others at matched totals, which points to the grouping into types."

## The named risk, and what bears on it

**The authors grouped cells into types by five criteria, and one of them was wiring.** The paper gives no rule for how wiring was used. Several paired types are named after their input partner. Several sit in families of look-alike types. The authors' own annotations show that some left-right identities were uncertain or revised. Two cells that were put into one type partly because they connect alike may have alike counts for that reason alone. This cannot be removed. The second bar above is the only pre-set protection. What follows is descriptive.

**The named set.** P1 is repeated without any couple whose sending or receiving type is in this list. The list is fixed now and is not a rule to be applied later. It holds 31 types, by the names of the type table.
- **Named after an input partner.** INsplitBronto, INsplitCRATO, INsplitPB, INsplitPBant, INsplitPB-RF/Ya, INlasso-postSN, INpreSer, INpreLadder, INUturnMB, INMBdesc3, INMBdescFMRF, INleucoPU, INchaeMech, INcommdescFVa.
- **Families of look-alike types.** The six INsplit types (the five above and INsplitVent). MN1, MN2 and MN3. The SN-DLSO types SN-DLSO1.0, SN-DLSO1.1NP, SN-DLSO1.2, SN-DLSO1.2-1 and SN-DLSO3-PDF. INbiax, INbiaxH and INbiaxHmid. INUturn and INUturnMB. MNspider-post and MNspiderATO-ant. MNacic and MNacicX.
- **Pairs whose annotations say "pair?" or name a different counterpart.** MN1, MN3, INUturn and INUturnMB, all already above. The two other cells whose annotations name a counterpart (in SN-DLSO1.2 and MNspiderATO-ant) are in families already listed.
- The review counted four SN-DLSO types. All five paired SN-DLSO types are left out, which is the more cautious choice. None of the pairs with a cell absent from the graph carries a "pair?" mark or belongs to these families.

**G1. Types published earlier from the same reconstruction.** P1 is repeated on couples whose sending and receiving types both carry a reference in Supplementary File 1 that is not empty and is not "this study". Every such reference is from the same laboratory and the same image volume, and some of those types may have been described by wiring too. G1 cannot clear the risk. It is reported as description.

**G2. Connections that describe a type.** The partner columns of Supplementary File 1 are headed "(<10 synapses)". They hold the type-level partners of about ten synapses or more in the final connectome. A couple is "listed" if the receiving type is named in the sending type's postsynaptic partners or the sending type is named in the receiving type's presynaptic partners. G2 is read as the contrast of listed against unlisted couples with matched totals (`measure.contrast` with `match_totals=True`, unlisted as the reference). Listed couples tighter than unlisted ones beyond size points to typing. P1 without the listed couples is reported beside it.

**The second risk is the one this study knows from the worm.** The tracing was by hand, and the authors reviewed each type, both sides together, as one unit. An annotator who used one side as a guide for the other would make the sides alike. The machine experiment answered that for C. elegans and says nothing here.

**Forces in both directions.** Typing by wiring and a guided annotator push towards regularity. Loose fragments push the other way. The paper reports that 14.4% of presynaptic and 19.3% of postsynaptic sites sit on fragments that are not attached to a cell. Losses come in branches, so they cluster by cell and by edge. Neither outcome is clean.

## Secondary, descriptive

- Couples of two to four synapses and of five or more, apart.
- The share of first copies, as a check that neither side was traced more fully. It enters reading 5.
- The share kept apart for same-side couples (left to left against right to right) and cross couples (left to right against right to left), through the `strata` argument of the measure. If one side was traced more fully, the two copies of a same-side couple differ in expected share and those of a cross couple do not.
- The interval from resampling receiving types, beside the main one, in both sets.
- The evenness among two-sided couples, as in stage A.
- Couples inside the head (episphere), in the trunk, and between the two, apart. "Trunk" is every segment outside the episphere.
- P1 without couples between the two cells of one pair, as stage A's secondary 5.
- **A diagnostic computed only after the test.** For each pair, the synapses of its left cell and of its right cell over the couples of the main set, and the dispersion of that split against binomial chance. It helps to read a "not detected", because uneven tracing of whole cells shows up there first.

## Rehearsal and power before the freeze

The rehearsal skips nothing. Synthetic modes replace the counts of every couple when the table is loaded, and every stage then runs down to the written output. Each mode has 200 draws.

- **Coin flips.** Every couple's total is split by a fair coin. The share of draws with each reading is the level.
- **Planted regularity.** Splits are drawn with a dispersion of 0.6 and of 0.75 around one half (a rounded normal draw, clipped). The share of draws with each reading is the power.
- **Typing under chance.** The review's matching model. Every edge is Poisson with half the couple total as mean. Pairs fall into look-alike families of two within one class and segment, and inside each family right cells are given to left cells by the most similar wiring. One mode matches by presence of partners and one by synapse counts.
- **Uneven tracing.** Each cell keeps its synapses with a retention drawn per cell and role (mean 0.83, sd 0.10), after a coin split and after a split planted at 0.62.

## As built, and checked before the freeze

The loader, the gates and the test code were rebuilt on 30 November by a helper that was not allowed to compare a real left count with a real right count. The files are `code/p5/platy.py`, `code/p_gates.py` and `code/p_test.py`. Draft 1's code is kept as `platy_draft1.py`, `p_gates_draft1.py` and `p_test_draft1.py`, and its outputs stay in `results/platynereis/` as the record of draft 1. Draft 2's outputs are in `results/platynereis/v2/`. The test itself will write `results/platynereis/test.json`.

**Details fixed by the build.**
- **Records.** The per-synapse records of all 346 paired cells were read from the authors' public database on 30 November, anonymously, at under two requests a second. None was refused and none was unknown to the site. Over 884 main-set edges whose two cells have a record, the records give the same count as the published graph on 99.8% of them. So the full set uses records for every couple that touches a pair with a cell absent from the graph, and no couple needed zero-fill.
- **Typing modes of the rehearsal.** The review's model puts synapses on couples that have none in the data. In those two modes the table lists every ordered couple among the paired cells, as the review's model does. In every other mode, and in the test, the table holds the couples with at least one synapse. Couples with a total under two never enter the measure, so this changes nothing in the test.
- **The rehearsal's planted splits** reach a dispersion of 0.66 and 0.80 against one half, not 0.6 and 0.75, because rounding small totals adds spread.

**The gates as they came out (`results/platynereis/v2/gates.json`).**
- **Structure. Passes.** 173 pairs of cells, 127 of them wholly in the graph and 46 with a cell absent from it. The main set holds 317 couples of two or more synapses in 78 sending and 81 receiving clusters, 115 of them with five or more. The full set holds 333 couples of two or more synapses in 85 sending and 89 receiving clusters. In the main set 179 couples are same-side and 138 cross, 9 are between the two cells of one pair, 161 are in the named set, 128 are in G1 and 75 are listed for G2.
- **The unit of the count. Passes, as in draft 1.** The number of markers equals the graph's weight on 98.9% of the 188 edges that carry any. 3.9% of markers have another marker of the same cell pair in the next section within 500 nm, where the gate allows 25%. At one or two sections the share is 13.2%, which is description only. The gate saw only couples with totals of 5 or more.

**Rehearsal, 200 draws per mode, every stage run (`results/platynereis/v2/rehearsal_*.json`).** "Both sets" means the verdict "more regular than chance" in the main set and in the full set, which readings 3 need. "Second bar" means that and an upper end below 0.80 in both sets, which the stronger wording needs.

| Counts drawn with | Dispersion in the main set | "More regular" in the main set | Both sets | Second bar | "Less regular" | Reading "not detected" |
| --- | --- | --- | --- | --- | --- | --- |
| A fair coin | 0.99 | 3.5% | 3.5% | 0% | 2.0% | 94.5% |
| A planted 0.6 | 0.65 | 94.5% | 94% | 59.5% | 0% | 5.5% |
| A planted 0.75 | 0.80 | 53.5% | 52.5% | 4.5% | 0% | 46.5% |
| Typing under chance, by presence of partners | 0.94 | 12.5% | 10% | 0% | 0% | 87.5% |
| Typing under chance, by synapse counts | 0.83 | 71% | 68% | 2% | 0% | 29% |
| Uneven tracing under chance (cell sd 0.10) | 1.12 | 0% | 0% | 0% | 7.5% | 92.5% |
| Uneven tracing after a planted 0.62 (cell sd 0.10) | 0.84 | 34% | 32% | 4% | 0% | 66% |

- **The level.** A fair coin gives the verdict "more regular" in 3.5% of draws, against 2.0% in draft 1's rehearsal with other seeds. Both are within the noise of 200 draws around the nominal 2.5%. It never meets the second bar.
- **Typing.** A typing step that matches look-alike cells by their synapse counts gives the verdict "more regular" from pure chance in 71% of draws, close to the review's 78%. It meets the second bar in 2%. Matching by presence of partners gives 12.5% and never meets the bar. This is what the second bar is for.
- **Power.** A regularity like that of the hand-scored C. elegans adults is found in both sets in 94% of draws and meets the second bar in 59.5%. At 0.80 the odds are about even (52.5%), and the second bar is almost never met (4.5%). Uneven tracing of single cells cuts the power at a planted 0.62 to 32%.
- **The extra interval.** At a planted 0.6, the interval from resampling receiving types lies below 1 in 96% of draws. Under a coin it does so in 8%.
- **G2's contrast** reads "listed tighter" in 4.5% of coin draws, 8.5% at a planted 0.6 and 4.5% under typing by counts. It is not sensitive to the review's typing model, as the review expected.
- **Times.** The gates took 490 s, almost all of it reading the records. Each rehearsal mode took 61 s to 118 s on four processes.
- The path of the real test was run once in a scratch folder with coin-flip counts forced in the loader, the freeze check stubbed and the count of absent cells stubbed. It wrote its output without error.

**What has been seen of this animal.** Numbers of cells, pairs and couples, totals of couples, the flags of the named set, G1 and G2, positions of synapse markers pooled over both sides, agreement of the records with the graph pooled over edges, and synthetic counts. No real count of one side has been compared with the other. How many pairs have one cell absent from the graph has not been counted.

## Limits stated now

- **One animal of one species at one age.** A pass with the second bar met would show that copies of connections between counterpart cells are more alike than chance in an annelid larva too. It would not show that the regularity is general, nor that it is the same thing as in C. elegans.
- **Typing by wiring and tracing by hand**, as set out above.
- **Only cells with exactly one partner on each side are used.** Types with several cells on a side are left out, and they may differ.
- **The per-synapse records come from the authors' version of 2022.** They agree with the published graph on nearly every edge, but they are not the same release.

## Freeze

This amendment, both reviews and the answers to them, the loader, the test code, the gate outputs and the rehearsal outputs are recorded with digests in `frozen_amendment6.json` and `FROZEN.md` before the test runs. The test refuses to run without that record and refuses to overwrite its result.
