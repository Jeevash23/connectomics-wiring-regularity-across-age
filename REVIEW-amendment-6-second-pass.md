# C5. Second review of Amendment 6 before the freeze (30 November 2026)

Review of `AMENDMENT-6-draft2.md`, the rebuilt `code/p5/platy.py`, `code/p_gates.py` and `code/p_test.py`, and the outputs in `results/platynereis/v2/`, against the eleven faults of `REVIEW-amendment-6.md`. Same reviewer, same hard rule.

## Verdict

**PASS WITH FIXES.** Every fault of the first review is fixed in text and code. The design can now answer a narrower question honestly. The fixes below are wording, plus one item for the freeze record. None needs a new rehearsal or a new review. The exact replacement sentences are given, so the coordinator can apply them directly. Where a sentence is also a string in `code/p_test.py`, the string must be changed to match. The rehearsal files keep the old labels, which is fine, because they record draft 2 as rehearsed.

The one real finding is that the second bar is weaker against strong typing than the draft says. With a stronger typing step, pure chance meets the bar in 11% to 26% of draws (new fault 1). This calls for honest wording of the strong reading, not for a new design.

## The eleven faults of the first review

| Fault | State | Evidence |
| --- | --- | --- |
| 1. Typing can make chance look regular | Fixed, wording to tighten (new fault 1) | Second bar in both sets (`p_test.py` `bar_met`, `reading`). The named list of 31 types is in `platy.py` `NAMED_LEFT_OUT` and in the text, as a list. The chance-level statement is in the text. Bar power is reported (59.5% at a planted 0.6). Putting all five SN-DLSO types on the list is the more cautious choice and I accept it. |
| 2. G1 and G2 are not guards | Fixed | G1 is renamed and descriptive (`published_earlier`). G2 is read as `contrast(unlisted, listed, match_totals=True)` with "b tighter than a", which means listed tighter, the right direction. G3's automatic addition is replaced by a note tied to that contrast. |
| 3. Selection by graph membership | Fixed, better than asked | All 346 paired cells have project-11 records (346 files, 346 manifest lines, no duplicates). Every couple touching a pair with a cell absent from the graph is counted from records, both copies from the same source (`_rows`, `count_source`). No zero-fill was needed. The full set must also pass. The breakdown is called only in `real_test`. |
| 4. Fail uninformative, "cleaner" claim | Fixed, numbers to update (new fault 3) | "Not detected" with a power sentence, its own "less regular" reading, a diagnostic computed after the test, and the "cleaner" paragraph replaced by "Neither outcome is clean". |
| 5. Headline overclaims | Fixed, wording to tighten (new faults 1 and 2) | Readings narrowed. The Limits sentence is conditioned on the bar. |
| 6. One share for both orientations | Fixed | `share_by_orientation` through `strata`, as a secondary. |
| 7. Receiver dependence | Fixed | Receiver-type interval in both sets, with a note in reading 3. |
| 8. Annotator review | Fixed | `G3_ANNOT` goes with readings 3 and 4. |
| 9. Count-unit gate description | Fixed | Share at one or two sections (13.2%) and the smallest total (5) are reported. z spacing checked in the first pass. |
| 10. Within-pair secondary | Fixed | `without_couples_between_the_two_cells_of_one_pair`. |
| 11. Small mismatches | Fixed | Wording on removal before grouping, non-neuronal pairs (47, 11 in the main set), midline cells, "young animal" removed, partner columns explained, share flag tied to reading 5. |

Also checked and correct. The pairing order (removal before grouping, then immature after grouping). The main set reproduces draft 1's 317 couples in 78 clusters. The records are counted by connector, as the graph is ("each single synapse ... weight of one"), and agree with it on 99.8% of 884 main-set edges. Readings 1 to 5 are exhaustive and in a sensible order. A main set that is "not told apart" goes to reading 5 whatever the full set says, and a main set that is regular with a full set that is "less regular" goes to reading 4. Both are right. The stage-A defaults of `group_stats` are kept.

## New faults

### New fault 1. The second bar does not hold against the stronger typing steps, and the strong reading says it does. Should fix (wording).

**Evidence.** I ran `pass2/sim_bar.py` with 80 sets per row, the main set, and the frozen rule with 2,000 resamples. The bar is the verdict plus an interval upper end below 0.80.

| Typing step on pure chance | Dispersion | Verdict "more regular" | Second bar met |
| --- | --- | --- | --- |
| Matching by counts, families of two | 0.81 | 81% | 2.5% (builder 2%) |
| Matching by counts, families of three | 0.77 | 87.5% | 11% |
| Drop the 10% least alike pairs | 0.82 | 37.5% | 2.5% |
| Drop the 20% least alike pairs | 0.71 | 75% | 26% |

The bar protects well against a moderate step. It does not protect against the strongest steps of the review's own models. The draft's sentence "rarely reaches that on average" is true of the averages, but it hides these rates. The strong reading's phrase "by more than pairing through wiring-based types produced in our models" is then not true of all the models.

**Fix, exact text.**
- `AMENDMENT-6-draft2.md`, "The second bar, fixed now". Replace the sentence "In the review's models, pairing through wiring-based types rarely reaches that on average, except by dropping a fifth of all pairs outright." with: "In the review's models, pure chance with a typing step meets it in 2% to 3% of draws when look-alike pairs are matched two at a time by their synapse counts, in 11% when they are matched three at a time, and in 26% when the fifth of pairs whose two cells look least alike is dropped outright (`REVIEW-amendment-6-second-pass.md`). So the bar protects against a moderate typing step, not against the strongest ones."
- Reading 3, first bullet, and `R_STRONG` in `p_test.py`. Use: "In the Platynereis larva, the left and right copies of connections between cells that the authors identified as counterparts are more alike than binomial chance, by more than a moderate typing step produced from pure chance in our models. A stronger typing step, or hand tracing reviewed type by type, could still produce this."
- Limits, first bullet. Use: "A pass with the second bar met would show that copies of connections between counterpart cells are more alike than chance in an annelid larva too, by more than a moderate typing step explains. It would not show that the regularity is general, nor that it is the same thing as in C. elegans."
- `SHORT[R_STRONG]` in `p_test.py`, and the table column "Second bar" may stay as it is. If the label is changed, use "more regular, beyond a moderate typing step".

### New fault 2. The reading for "verdict without the bar" opens with a positive sentence. Should fix (wording).

`R_WEAK` begins "In the Platynereis larva, copies ... are more alike than binomial chance." Quoted alone, that reads as a positive result. Under the typing-by-counts null it is the reading in 66% of draws (`rehearsal_typing_counts.json`), so it must carry its verdict at the front.

**Fix, exact text.** Reading 3, second bullet, and `R_WEAK` in `p_test.py`. Use: "Not established beyond the typing risk. In the Platynereis larva, copies of connections between cells paired through the authors' cell types are more alike than binomial chance, but by no more than pairing through wiring-based types produced from pure chance in our models. This is not evidence that the regularity seen in C. elegans is present in an annelid." Set `SHORT[R_WEAK]` to "more regular than chance, not beyond the typing risk".

### New fault 3. The power sentence quotes an old figure and a dispersion the rehearsal no longer shows. Minor (wording).

There are now three runs at the planted 0.75 (43%, 53.5% and 56%), and draft 2's own rehearsal measures it at 0.80, not 0.78. **Fix, exact text.** Reading 5 and `POWER` in `p_test.py`. Use: "The test had about even odds (43% to 56% in three sets of 200 simulations) at a dispersion near 0.8 with even tracing, and uneven tracing of single cells, which loose fragments make likely here, lowers that further (34% at a planted 0.62 in the rehearsal). So this does not show that the regularity is absent."

### New fault 4. The freeze must pin the record manifest. Should fix (freeze record, no code change).

The loader checks every record against `platynereis-catmaid-connectors/MANIFEST-catmaid.tsv`, but that manifest is not itself listed in either data manifest (`grep` finds no line). If the freeze leaves it out, records and manifest could change together unnoticed. `AMENDMENT-6.md` (draft 1) also still sits beside draft 2. **Fix, exact text.** Freeze section. Use: "This amendment (`AMENDMENT-6-draft2.md`, the plan in force, with draft 1 in `AMENDMENT-6.md` superseded), both reviews and the answers to them, the loader, the gate and test code, `code/c5/measure.py`, the manifests `data/raw/_scout-2026-11-30/MANIFEST.tsv`, `data/raw/MANIFEST.tsv` and `data/raw/_scout-2026-11-30/platynereis-catmaid-connectors/MANIFEST-catmaid.tsv`, and the gate and rehearsal outputs in `results/platynereis/v2/` are recorded with digests in `frozen_amendment6.json` and `FROZEN.md` before the test runs. The test refuses to run without that record and refuses to overwrite its result." Then list those files in `frozen_amendment6.json`.

### New fault 5. Small wording points. Minor, optional.

- Reading 2, and `R_LESS`. "as uneven tracing would make them" names one cause. Use: "The two sides differ more than chance, as uneven tracing or real differences between the sides would make them."
- G2 bullet in the rehearsal section. Add after "as the review expected": "So the absence of this note is not evidence against typing."
- The diagnostic bullet. Add: "It is built from the same couples as the test, so it is not an independent check, and couples between the two cells of one pair count on both sides."
- "The extra interval" bullet. Add: "Under a coin the receiving-type interval lies below 1 in 8% of draws against a nominal 2.5%, so it runs narrow and the note it triggers is a mild check."
- Optional, code. Reading 3 could also carry a note when the named set is not "more regular than chance". If added, use: "Without the 31 named types the couples are not told apart from chance, so the result may rest on types whose pairing could have used wiring." The named set kept "more regular" in 43% of typing-by-counts draws and 77% at a planted 0.6, so the note is informative but not decisive. That is why I leave it optional.

### Points checked that are not faults

- **Mixed sources in the full set.** Each couple is counted from one source for both copies, graph or records, never one of each (`_rows`). Mixing across couples only changes which release a couple comes from, and the two agree on 99.8% of edges. This is not a route to either reading.
- **Strata, receiving-type interval, matched contrast.** Correctly wired. The contrast's direction and reference group are right. The receiving-type interval runs narrow (fault 5), which only weakens a cautionary note.
- **Typing and uneven tracing rehearsal modes.** These faithfully reproduce the review's models (`_typing` matches `sim_typing.py`, `_lopsided` matches `sim_lopsided.py`). Listing every ordered couple in the typing modes is the right way to do it.
- **Dull routes to a reading.** Typing, guided review, double marking, merged synapses, completeness and graph selection are each now either guarded, named in the reading or shown by the rehearsal. One route remains. A weak true regularity amplified by typing could meet the bar. A regularity would then exist, but less of it than the wording implies. The new strong wording ("a stronger typing step ... could still produce this") covers it.

## "What has been seen of this animal"

It is still true, as far as the outputs show. `results/platynereis/v2/gates.json` holds counts, pooled marker statistics and pooled record-graph agreement. Nothing in it lines up a left count against a right count, and `absent_breakdown` is called only by the real test. For completeness, add to the sentence what the first review saw: "type-level totals pooled over both sides, the authors' pairing annotations, and the paper". Suggested full sentence: "Numbers of cells, pairs and couples, totals of couples, type-level totals pooled over both sides, the flags of the named set, G1 and G2, the authors' pairing annotations, positions of synapse markers pooled over both sides, agreement of the records with the graph pooled over edges, and synthetic counts."

## What I ran

Scripts are in `<scratch>/review6/pass2/`. They were run from the study folder with `.venv/bin/python -I -B` inside `systemd-run --user --scope -q -p MemoryMax=3G -p MemorySwapMax=1G -p TasksMax=256`.
- I read all three code files, draft 2, `v2/gates.json` and the seven rehearsal summaries, and tabulated the summaries with a one-off Python print.
- `sim_bar.py STUDY OUT 80` ran the first review's typing models on the main set of the draft-2 loader, recording the verdict and the second bar (`sim_bar.json`). It reads couple totals only. The loader's per-copy fields are dropped on load, unused.
- Shell checks covered the record cache (346 files, 346 manifest lines, no duplicate paths) and whether `MANIFEST-catmaid.tsv` is pinned in a data manifest (it is not).

No existing file was changed, and nothing was left running.

**I compared no real left count with a real right count.** `p_test.py` was not run in real mode, and `frozen_amendment6.json` was not created.
