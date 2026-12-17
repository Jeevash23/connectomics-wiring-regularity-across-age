# C5. Amendment 6. A second kind of animal. The three-day larva of Platynereis (29 November 2026, draft for review)

A dated addition to `PROTOCOL.md`. Nothing in the protocol, in the earlier amendments or in any result is altered. This amendment uses public tables, the laptop only, and no money.

## Why

Everything this study has found sits in one species. The regularity holds in C. elegans, by hand and by machine. It did not show in Pristionchus or in the dauer. A scout of other animals (`SCOUT-other-animals.md`) found one that can test it fairly, with one named risk. It is the three-day larva of the marine worm Platynereis dumerilii, an annelid, traced by hand in another laboratory (Verasztó et al. 2025, eLife, doi 10.7554/eLife.97964). Its synapses have one sending and one receiving cell each, so no rule is needed to assign partners.

**Status of the animal.** New. The scout opened its files to learn their format and to count cells, pairs and couples. No count of one side has been compared with a count of the other side.

## Material, fixed before any analysis

- **Files**, pinned by the digests in `data/raw/_scout-2026-11-30/MANIFEST.tsv`.
  - `platynereis-annotations/full_connectome_graph.gexf`. The authors' directed graph, keyed by skeleton number, with the number of synapses on each edge.
  - `platynereis-annotations/with_soma_all_annot.txt`. One row for each skeleton and annotation. It gives the side (`left_side`, `right_side`), the body segment and the cell type.
  - `platynereis-annotations/neuronal_celltypes_table.csv`. The skeletons of each cell type.
- **Everything is keyed by skeleton number.** The name list on disk does not follow the node order of the graph, so no name is joined by position.
- **Left and right partners.** For each cell type, its skeletons are grouped by body segment. A group is used only if it holds exactly one cell marked left and one marked right. Those two cells are partners. Groups with several cells on a side are left out, because pairing them would need matching.
- **Left out.** Cells marked `immature neuron`. The types the paper names as unpaired or asymmetric (SN_YF5cil and pygPBunp). Cells that are not in the graph.
- **Couples.** As in the protocol. A couple is the connection from cell i to cell j and the connection from i's partner to j's partner. It is used if it shares no cell and holds two or more synapses in all. The cluster of a couple is the cell type of its sending cell.

## Two gates before any left and right comparison

- **Structure.** The loader must find at least 100 pairs of cells and at least 200 couples of two or more synapses. The scout counted 137 and 311.
- **The unit of the count.** One edge weight must stand for a number of synapses and not for a number of sections. This is checked on the per-synapse records of the authors' public database for the 200 strongest edges among the couples, pooled over both sides and with no comparison between sides. If more than a quarter of the synapse markers of one cell pair sit in directly neighbouring sections at nearly the same place, the count is taken to be by section and the test is declared **uninformative** as it stands. If the database cannot be reached, the gate is recorded as not run, and the report says so next to the result.

## The hypothesis and its reading

The newborn's connections are a C. elegans idea and have no counterpart here. The prediction is therefore about all couples.

**P1. In the Platynereis larva, the couples of two or more synapses are more regular than chance.** The measure and the verdict rule are those of the protocol, unchanged (`code/c5/measure.py`). The verdict "more regular than chance" needs the interval from resampled cell types to lie below 1 and the chance test to be at most 0.025.

**For reference, known before.** All couples of two or more synapses give about 0.5 in young hand-scored C. elegans, 0.68 in the hand-scored adults and about 1.0 in the Pristionchus adults. The larva is a young animal.

The reading, fixed in advance.
- **"The regularity is also seen in a second kind of animal, traced by hand in another laboratory"** if the verdict is "more regular than chance".
- **"The regularity is not seen in this animal"** if the verdict is "not told apart from chance" or "less regular than chance".
- **"Uninformative"** if a gate fails.

## The named risk, and what guards against it

**The authors grouped cells into types by five criteria, and one of them was wiring.** Two cells that were put into one type partly because they connect alike may have alike counts for that reason alone. The side of a cell does not come from wiring, but the type does. This cannot be removed. Three things are fixed now so that its weight can be judged.

- **G1. Types known before this connectome.** The test is repeated on couples whose sending and receiving types both carry an earlier reference in the paper's Supplementary File 1. These types were described before the whole-body wiring was traced. Earlier papers of the same laboratory used the same image volume, so this guard is partial.
- **G2. Connections that describe a type.** The test is repeated without couples whose connection is listed among the main partners of the sending or the receiving type in Supplementary File 1, if that file lists partners in a form a rule can read. If it does not, G2 is recorded as not possible.
- **G3. The reading carries the risk.** A reading of "also seen" is reported with this sentence. "Cells were paired through cell types that the authors defined partly by wiring, which can make the two sides look alike." If G1 or G2 gives "not told apart from chance" with a value above the interval of the main test, the report adds that the result may rest on the grouping into types.

The second risk is the one this study knows from the worm. The tracing was by hand, and the authors reviewed each type as a whole. An annotator who used one side as a guide for the other would make the sides alike. The machine experiment answered that for C. elegans and says nothing here.

A failure is cleaner than a pass in this animal. Typing by wiring and a guided annotator both push towards regularity. Loose fragments push the other way. The paper reports that about 14% of presynaptic sites sit on fragments that are not attached to a cell.

## Secondary, descriptive

- Couples of two to four synapses and of five or more, apart. In C. elegans the stronger couples are the tighter ones.
- The share of first copies, as a check that neither side was traced more fully.
- The evenness among two-sided couples, as in stage A.
- Couples inside the head (episphere) and in the trunk, apart.

## Rehearsal and power before the freeze

The rehearsal skips nothing. Synthetic modes replace the real split of every couple when the table is loaded, and every stage then runs down to the written output.

- **Coin flips.** Every couple's total is split by a fair coin. The verdict should be "more regular" in about 2.5% of 200 draws or fewer.
- **Planted regularity.** Splits are drawn with a dispersion of 0.6 and of 0.75. The share of 200 draws with the verdict "more regular than chance" is the power.
- The results are added to this file under "Checked before the freeze".

## As built, and checked before the freeze (30 November, 00:20)

The loader, the gates and the test code were built by a helper that was not allowed to compare a real left count with a real right count (`code/p5/platy.py`, `code/p_gates.py`, `code/p_test.py`, outputs in `results/platynereis/`). Where the build had to settle a detail the text above left open, the detail is fixed here.

**Details fixed by the build.**
- **The type table.** `neuronal_celltypes_table.csv` wraps long lists onto extra lines. The loader joins them back. Types are matched between files by their CATMAID annotation, because 27 type names are spelt differently in the table and in Supplementary File 1. The paper's SN_YF5cil is written SN-YF5cil there.
- **Order of pairing.** Groups of one left and one right cell are formed first. A pair is then dropped if either cell is immature or missing from the graph. So dropping a cell can never create a pair.
- **Types with an unplaced cell.** A type that has a sided cell without a single body segment gives no pairs.
- **G1, exactly.** A couple is kept if both its types have a reference in Supplementary File 1 that is not empty and is not "this study". 128 couples.
- **G2, exactly.** A couple is dropped if the receiving type is named in the sending type's list of postsynaptic partners, or the sending type is named in the receiving type's list of presynaptic partners, in Supplementary File 1. 75 couples are dropped and 242 kept.
- **Regions.** A couple is "episphere" if both its pairs are in the episphere, "trunk" if neither is, and "between" otherwise. The three are reported apart.
- **The addition of G3** is made only when the reading is "also seen".
- **Couples between the two cells of one pair** (9 of them) are kept, as stage A kept them.

**The gates as they came out (`results/platynereis/gates.json`).**
- **Structure. Passes.** 127 pairs of cells and 317 couples of two or more synapses, 115 of them with five or more, in 78 clusters. The scout had counted 137 and 311 before the wrapped lines of the type table were mended.
- **The unit of the count. Passes.** Per-synapse markers were read from the authors' public database (project 11, the version of 2022, since the newer project gives no markers to anonymous readers) for the 100 strongest couples. The number of markers equals the graph's weight on 98.9% of the edges that carry any. 3.9% of markers have another marker of the same cell pair in the next section within 500 nm, where the gate allows 25%. One oddity is recorded. Marker pairs within 500 nm are commoner two sections apart (68) than one apart (26). Some synapses may be marked twice. That is about a tenth of the markers at most and does not move the gate.

**Rehearsal on synthetic splits, 200 draws each, every stage run (`results/platynereis/rehearsal_*.json`).**

| Splits drawn with | Dispersion reached | "More regular than chance" | In the G1 set | In the G2 set |
| --- | --- | --- | --- | --- |
| A fair coin | 0.99 | 2.0% | 2.5% | 4.0% |
| A planted 0.6 | 0.65 | 95% | 78% | 99% |
| A planted 0.75 | 0.78 | 56% | 33.5% | 61% |

- **The test is level.** A fair coin gives the verdict "more regular" in 2.0% of draws.
- **Power.** The test finds a regularity as strong as that of the hand-scored C. elegans adults (0.68) in most draws. It has about even odds at 0.78. A weaker regularity than that will mostly read as "not seen", and the report must say so if that is the outcome.
- The path of the real test was run once in a scratch folder with coin-flip splits forced in the loader and the freeze check stubbed. It wrote its output without error.

**What has been seen of this animal.** Numbers of cells, pairs and couples, totals of couples, the flags of G1 and G2, positions of synapse markers pooled over both sides, and synthetic splits. No real count of one side has been compared with the other.

## Limits stated now

- **One animal of one species at one age.** A pass would show that the regularity is not confined to nematodes. It would not show that it is general.
- **Typing by wiring and tracing by hand**, as set out above.
- **Only cells with exactly one partner on each side are used.** Types with several cells on a side are left out, and they may differ.
- **The graph holds cells with more than three synapses in all, in the largest connected part.** Weakly connected cells are missing.

## Freeze

This amendment, its review and the answers to it, the loader, the test code, the gate outputs and the rehearsal outputs are recorded with digests in `frozen_amendment6.json` and `FROZEN.md` before the test runs. The test refuses to run without that record and refuses to overwrite its result.
