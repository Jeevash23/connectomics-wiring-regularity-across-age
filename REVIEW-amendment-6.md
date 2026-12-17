# C5. Review of Amendment 6 before the freeze (30 November 2026)

Independent review of `AMENDMENT-6.md` (draft of 29 November with its section "As built, and checked before the freeze"), `code/p5/platy.py`, `code/p_gates.py`, `code/p_test.py`, `results/platynereis/gates.json` and the six rehearsal files. The paper was read in full from Europe PMC (PMC12387772). Written to find faults before the one-shot test runs on a new animal.

## Verdict

**FAIL as drafted. It can be rescued as PASS WITH FIXES if fixes 1 to 4 are made, followed by a short second review.**

The code does what the text says, with small exceptions (fault 11). The faults are in what the result could mean. Neither outcome would answer the question as posed ("is the regularity there in a different phylum?").

- **A pass is not protected.** The pairing runs through cell types that the authors built partly from wiring. The paper gives no rule for how wiring was used. Several paired types are named after their input partner, several sit in families of look-alike types, and the authors' own annotations show that some left-right identities were uncertain or revised. On the real couple totals, pure chance plus a typing-like step gives the verdict "more regular than chance" in 12% to 85% of sets, depending on how strong the step is (fault 1). G1 and G2 do not guard against this (fault 2). On top of that, the rule that both cells must be in the published graph removes pairs that are lopsided by construction (fault 3).
- **A fail is not informative.** Tracing completeness that differs from cell to cell, which the paper's 14% to 19% of sites on loose fragments makes likely, cuts the power to see a regularity as strong as in adult C. elegans from 88% to 31% (fault 4). The draft says a failure is "cleaner than a pass". It is not.

All the fixes below can be made without seeing a split.

## Faults

### 1. Pairing through types built partly from wiring can make chance look regular, and the plan has no bar that separates the two. Blocking.

**Evidence from the paper** (Verasztó et al. 2025, full text, section "Cell-type classification and neuronal diversity"). "For classifying neurons into cell types, we used a combination of five morphological and connectivity criteria ... and (v) synaptic connectivity." No procedure, threshold or order of the criteria is given anywhere in the text. So it cannot be ruled out that "same type" meant similar synapse numbers and not just similar partners. "Most neuronal cell types are represented by only two cells in the entire body." For such a type the typing step is the left-right pairing itself.

**Evidence from the files** (`types_meta.out`, `pair_annots.out`).
- Paired types named after an input partner, which means connectivity defined them. INsplitBronto, INsplitCRATO, INsplitPB, INsplitPBant, INsplitPB-RF/Ya, INlasso-postSN, INpreSer, INpreLadder, INUturnMB, INMBdesc3, INMBdescFMRF, INleucoPU, INchaeMech, INcommdescFVa.
- Families of look-alike paired types, where a choice between candidate counterparts may have been made by wiring. These include six INsplit types, MN1/MN2/MN3, four SN-DLSO types, INbiax/INbiaxH/INbiaxHmid, INUturn/INUturnMB, MNspider-post/MNspiderATO-ant and MNacic/MNacicX.
- The authors' own annotations show revised or uncertain identities. The right MN3 cell (skeleton 1732111) carries "pair of MNl1" and "MNr3 79891[pairMNl1]", and the right MN1 cell (140828) also carries "pair of MNl1". This suggests that one left cell has had two right counterparts at different times. Both INUturn cells and the right INUturnMB cell carry "pair?2".

**Evidence from simulation** (`sim_typing.py`, 100 sets per row, verdict share from the first 40 to 60 sets with 1,000 resamples). Every edge is Poisson with a mean set by the real couple totals, so the true pairing gives a dispersion of 1. The verdict rule is the frozen one.

| Typing-like step applied to pure chance | Dispersion | "More regular than chance" |
| --- | --- | --- |
| None | 0.99 | 3% |
| Filter. Drop the 5% of pairs whose two cells look least alike | 0.90 | 12% |
| Filter. Drop the least alike 10% | 0.83 | 27% |
| Filter. Drop the least alike 20% | 0.69 | 85% |
| Soft filter. Drop chance weighted by unlikeness, 10% or 20% dropped | 0.95 or 0.88 | 7% |
| Matching by partner presence, 40% of pairs in look-alike families of two | 0.97 | 12.5% |
| Matching by partner presence, all pairs in families of two or three | 0.93 or 0.89 | 15% or 22.5% |
| Matching by synapse counts, 40% of pairs in families of two | 0.90 | 17.5% |
| Matching by synapse counts, all pairs in families of two or three | 0.83 or 0.78 | 78% or 85% |

"Matching" means that within a family of look-alike pairs (same class and segment, equal expected wiring) the right cells are assigned to the left cells by most similar wiring. This is what splitting a look-alike group into types by connectivity would do. A mild, presence-based step already gives four to five times the nominal false alarm rate. A strong, count-based step gives a dispersion of 0.78 to 0.83 from chance. That is within one or two standard errors of the value the draft quotes for all couples in the hand-scored C. elegans adults (0.68).

**What would and would not be evidence.** A dispersion near 0.85 to 0.95 with the verdict "more regular" is within reach of typing alone and is not evidence for the C. elegans regularity. A dispersion whose interval lies wholly below about 0.8, which no typing model here reaches on average except dropping a fifth of pairs outright, would be hard to produce from typing. It would still be open to the annotator threat (fault 8).

**Fix.**
1. Narrow the readings (fault 5 gives wording).
2. Add a second bar, fixed now. "Beyond what pairing by wiring explains in the review's models" needs the verdict "more regular than chance" and the upper end of the interval below 0.80. Report the power for this bar from the existing rehearsal machinery before the freeze. The rehearsal's mean upper end at a planted 0.6 is 0.79, so the power will be about one half.
3. Add a descriptive set, fixed by name now, without the look-alike families and the partner-named types listed above, and without pairs whose annotations say "pair?" or name a different counterpart (MN1, MN3, INUturn, INUturnMB). Write the list into the amendment, not a rule to be applied later.
4. State in the text that the chance level of the verdict (2% in the coin rehearsal) does not hold if typing used wiring, and quote the range above.

### 2. G1 and G2 are not guards against the typing risk as described. Blocking.

**G1.** Every earlier reference in Supplementary File 1 is from the same laboratory (Randel 2015, Shahidi 2015, Williams 2017, Verasztó 2017 and 2018, Bezares-Calderón 2018, Jasek 2022). The annotations show they came from the same reconstruction. 56 of the 254 paired cells carry `Bezares-Calderon_et_al_2018` and 231 carry `connectome_1042_cells_Jasek_et_al` (`loader_checks.out`). The draft says "these types were described before the whole-body wiring was traced". They were described from partial wiring of the same animal, and possibly by wiring. G1 therefore separates only the types first named in 2025. It has 128 couples and 33.5% power at 0.78 (rehearsal), so it will often read "not told apart" for reasons of size alone.

**G2.** The Supplementary File 1 partner columns are headed "(<10 synapses)". Against the graph pooled over both sides (no left-right comparison), every listed partner is a type-level connection with a median of 22 synapses (minimum 5). No unlisted partner has more than 10, and only 14 of 2,078 unlisted ones reach 10 (`g2_lists.py`). So the lists are the strong partners of the final connectome, cut at about 10 synapses. They are a description of the wiring after the fact and say nothing about what was used to type. G2 thus mostly removes the strongest couples. In C. elegans the strong couples are the tighter ones, so G2 is expected to read looser than the main test whether or not typing matters. In the matching simulation, a G2-like removal of each type's two strongest partners moves the dispersion only from 0.83 to 0.88 (families of two) or from 0.78 to 0.81 (families of three). Matching acts on all the connections of a matched cell, not only on the ones named in its description.

**G3's addition** triggers when G1 or G2 is "not told apart" and above the main interval. This happens for reasons of power (G1) and size (G2), and it triggered in only 5% to 6.5% of the planted-0.75 rehearsal sets. It is decoration.

**Fix.** Rename G1 "types published earlier from the same reconstruction" and say it cannot clear the risk. Replace the G2 reading by a contrast of listed against unlisted couples with matched totals (`measure.contrast(..., match_totals=True)`), read in the direction "listed couples tighter beyond size points to typing". Drop G3's automatic addition, or tie it to that contrast. Say in the text that G1 and G2 are descriptive and that fault 1's bar is the only pre-set protection.

### 3. Requiring both cells to be in the published graph selects pairs that are not lopsided. Blocking.

**Evidence.** Methods, "connectome_from_CATMAID.R". "We then removed all vertices from the graph with <3 synapses. We checked for connected components and selected the largest subgraph." The loader then drops any pair with a cell missing from the graph (`platy.py` lines 230 to 236). That removed 92 cells, so 46 pairs, against 127 kept (`gates.json`, "pair with a cell not in the graph"). A pair with exactly one cell under 3 synapses is by construction a pair whose two cells differ a lot. Its couples would mostly have a copy at 0 to 2 against a copy of 2 or more. A rough count gives a size for the bias. If 20 such couples each added about 3 to the numerator against an expected 1, then over 317 couples the dispersion would rise by about 0.13. The real number of such pairs is unknown and should not be looked at before the test, because it is a left-against-right comparison of cell totals.

**Fix.** Keep the pairs with one cell absent. Take both cells' synapses from the project-11 per-synapse records, which the count-unit gate already reads (it matched the graph on 98.9% of edges). Failing that, count the absent cell's edges as zero, which is wrong by at most two synapses per cell and errs against regularity. Make "also seen" require the verdict in the main set and in this set. Report the number of such pairs only in the post-test output. The same applies to cells cut by the largest-component rule.

### 4. A fail is not informative as worded, and "a failure is cleaner than a pass" is wrong. Blocking.

**Evidence.** Paper, results. "15.8% of all nodes, 14.4% of presynaptic, and 19.3% of postsynaptic sites are on fragments ... Most of the fragments represent short skeletons of twigs (median length 1.04 µm)." Losses come in branches, so they cluster by cell and by edge. That is lopsidedness, not independent thinning. Simulation (`sim_lopsided.py`, real totals and clusters, 150 sets each, frozen rule).

| Truth | Loss model (mean retention 0.83) | Dispersion | "More regular" |
| --- | --- | --- | --- |
| Chance | None | 0.99 | 2.0% |
| Chance | Per-cell retention, sd 0.10 | 1.14 | 0.7% |
| Chance | Per-cell retention, sd 0.20 | 1.51 | 0% (67% "less regular") |
| Chance | Per-edge retention, sd 0.15 | 1.18 | 0% |
| Planted 0.62 (measures 0.68) | None | 0.68 | 88% |
| Planted 0.62 | Uniform | 0.72 | 79% |
| Planted 0.62 | Per-cell retention, sd 0.10 | 0.85 | 31% |
| Planted 0.62 | Per-cell retention, sd 0.20 | 1.26 | 3% |
| Planted 0.62 | Per-edge retention, sd 0.15 | 0.88 | 25% |

So the test level is safe under uneven tracing. But a regularity as strong as in adult C. elegans is found in only a quarter to a third of sets once tracing completeness varies moderately from cell to cell. The draft's paragraph says typing and a guided annotator push towards regularity, while fragments push the other way, and calls a failure "cleaner". With forces in both directions, neither outcome is clean.

**Fix.** Replace "The regularity is not seen in this animal" by "Not detected in this animal". Add this sentence to that reading, fixed now. "The test had at best even odds (43% to 56% in two sets of 200 simulations) at a dispersion of 0.78 with even tracing, and uneven tracing of single cells, which loose fragments make likely here, lowers that further. So this does not show that the regularity is absent." Give "less regular than chance" its own reading ("the two sides differ more than chance, as uneven tracing would make them"). Add a descriptive diagnostic computed only after the test, such as the overdispersion of mate-against-mate cell totals, to read a "not detected" in context. Delete "A failure is cleaner than a pass".

### 5. The headline reading claims more than a pass would bear. Should fix.

"The regularity is also seen in a second kind of animal, traced by hand in another laboratory" asserts the same phenomenon. Given faults 1 and 8, suggested wording, fixed now.
- Verdict "more regular" and fault 1's bar met. "In the Platynereis larva, the left and right copies of connections between cells that the authors identified as counterparts are more alike than binomial chance, by more than pairing through wiring-based types produced in our models. Hand tracing reviewed type by type could still produce this."
- Verdict "more regular" and bar not met. "In the Platynereis larva, copies of connections between cells paired through the authors' cell types are more alike than binomial chance. Because the types were defined partly by wiring, this is not evidence that the regularity seen in C. elegans is present in an annelid."
- The "Limits" sentence "A pass would show that the regularity is not confined to nematodes" should go, or be conditioned on the bar.

### 6. One share for same-side and cross-side couples. Should fix.

If one side was traced more fully, the two copies of a same-side couple (L to L against R to R) differ in expected share, but those of a cross-side couple (L to R against R to L) do not. A single share then inflates the dispersion. This is conservative, but it costs power and muddies a "not detected". With a side completeness ratio of 0.9 the shift in share is about 0.05, which adds about 0.06 to the dispersion at the mean total of 5.9. `group_stats` already supports this through `strata`. In `sim_clusters.py` (200 sets, even tracing) the stratified share keeps the level (3.0% against 3.0%) and gains a little power (98% against 96.5% at a planted 0.6, 46.5% against 43% at 0.75). Add the orientation-stratified share as a fixed secondary, or as primary with a line of justification.

### 7. The cluster unit ignores dependence through receiving cells. Should fix.

Clusters are the 78 sending types. 21 of them hold a single couple, and the largest holds 21. The same receiving pair appears in up to 16 couples across many sending clusters (81 receiving types). Under every chance null tried, including per-cell lopsidedness, the level holds (0.7% and 0% false alarms, fault 4), so this does not threaten a false pass under chance. But if a real or artefactual regularity sits at a few receiving cells (for example, a few reviewed cells), resampling senders spreads it and can make the interval too narrow. **Fix.** Report the interval from resampling receiving types beside the main one, fixed now. If the main verdict is "more regular" and the receiver-type interval reaches 1, say so in the reading. It costs almost nothing. In `sim_clusters.py` (200 sets) requiring both intervals below 1 gives 3.0% under a coin, 96.5% at a planted 0.6 and 42.5% at 0.75, against 3.0%, 96.5% and 43% with senders alone.

### 8. The annotator threat is named but not carried into the reading. Should fix.

Paper, methods. "The systematic review of all neurons belonging to a cell type was done by one or multiple reviewers until close to 100% was reached for every cell ... Synapses were reviewed multiple times, from both the pre- and postsynaptic arbours." The left and right members of a type were reviewed together, as one unit. The authors also report left-right correlations of the type matrices (0.91 overall, 0.76 for the mushroom body), so symmetry was something they looked at. The G3 sentence names typing only. **Fix.** Add to G3. "Each cell type, both sides together, was reviewed as a unit by the tracing team, which could make the sides alike."

### 9. The count-unit gate is adequate. Minor.

Markers equal the graph weight on 98.9% of edges, and only 3.9% have a neighbour one section away within 500 nm, far below 25%. The 25% threshold is arbitrary, but the result is far from it. I checked that the z coordinates of the cached markers are all multiples of 40 nm (3,017 of 3,366 gaps between distinct z values are exactly 40 nm, the rest are multiples), so "one section" is right. The excess of near pairs two sections apart (68) over one apart (26) suggests some synapses were marked twice, which fits "reviewed ... from both the pre- and postsynaptic arbours". Random double marking adds variance and pushes the dispersion up. It would only make copies alike if marking followed the other side. **Fix.** Report the share at one or two sections as a description. Note that the gate saw only couples with totals of 5 or more.

### 10. Couples between the two cells of one pair. Minor.

The 9 couples (i to i' against i' to i) are fair couples under chance, and stage A kept them. Stage A also reported "without couples between the two cells of one pair" as secondary 5. **Fix.** Add the same secondary here for symmetry with stage A.

### 11. Small mismatches between text and code. Minor.

1. "So dropping a cell can never create a pair" is not true in principle. Cells listed under two types and the two excluded types are removed before grouping (`platy.py` lines 183 to 190). I checked that neither double-listed cell (1349065, 1837925) sits in a type and segment that became a pair, so nothing changes. Reword the sentence.
2. The type table includes non-neuronal types. Twenty-two paired cells (eleven pairs) are muscles, glands or glia (MUSax, MUSobP-noty, MUSchae-Are, MUSac-neuDy, spinGland, InterparaGland, flat-glia). They only receive, in 10 couples. The plan should say they are in.
3. Midline cells are dropped before grouping, so a type with one left, one right and one midline cell in a segment gives a pair. This is reasonable but should be stated.
4. "The larva is a young animal" beside the C. elegans values invites the age reading that the protocol dropped. Delete it, or state a prediction.
5. Say that the "(<10 synapses)" columns hold partners of more than about 10 synapses (fault 2).
6. The share-of-first-copies flag (0.40 to 0.60) has no consequence. Tie it to the "not detected" reading.

Checked and found as the text says. The pairing rule (type by segment, exactly one left and one right, groups formed before the immature and graph exclusions), whole-type exclusion when a sided cell lacks one segment, first copy with the left sender, no shared cells by construction, autapses out, n of 2 or more, cluster as sending type, G1 and G2 flags, regions, G3 added only on "also seen", and the reading's gate handling. The measure is called with the stage-A defaults (`run_stage.py` calls `group_stats` with 2,000 resamples and 2,000 chance draws, lo 2, no strata within one animal). The real-test seed is fixed and the test refuses to run without the freeze record or to overwrite.

## What I ran

All scripts are in `<scratch>/review6/`. They were run from the study folder with `.venv/bin/python -I -B` inside `systemd-run --user --scope -q -p MemoryMax=3G -p MemorySwapMax=1G -p TasksMax=256` (short ones) or as `systemd-run --user` units with the same limits (`review6-simtyping`, `review6-simlopsided`, `review6-simclusters`). None is still running. No existing file was changed.

- `types_meta.py` lists the paired types with class and reference, couples by class, and couples per sending and receiving type. Totals only.
- `loader_checks.py` checks double-listed cells, annotation and table type agreement, unknown G2 tokens (none), non-neuronal pairs and tracing-status annotations.
- `pair_annots.py` lists the authors' pair annotations on paired cells.
- `g2_lists.py` compares the partner lists with type-level totals pooled over both sides.
- `marker_subset.py` counts couples whose two ends are sensory, non-neuronal or carry a marker phenotype (81 couples with both ends, not used as a fix because the sample is small and sensory pairing may also use wiring).
- `sim_typing.py STUDY OUT 100` runs fault 1 (`sim_typing.json`).
- `sim_lopsided.py STUDY OUT 150` runs fault 4 (`sim_lopsided.json`). Seeds there come from Python's string hash, so a rerun gives slightly different numbers.
- `sim_clusters.py STUDY OUT 200` gives power and level with receiver-type clusters and an orientation-stratified share (`sim_clusters.json`). Its sender-only power at a planted 0.75 came out at 43%, against 56% in the author's rehearsal with other seeds. "About even odds" at 0.78 is therefore the most that can be said, and the amendment should quote both figures.
- The paper was fetched once from Europe PMC (`paper/veraszto.xml`, 334 kB) with a generic client name.
- A one-off shell check of the z spacing of the cached connector files.

The simulations of faults 1 and 4 use the real couple totals, cells and clusters with synthetic splits only. The typing model is a simplification. It averages expected wiring inside families, which gives about 450 couples of two or more synapses against 317 in the data, and its strength is a free choice. Its numbers show what is possible, not what happened.

**I compared no real left count with a real right count.** No dispersion, difference, correlation or table of x against y was computed on the real Platynereis splits, and `p_test.py` was not run.
