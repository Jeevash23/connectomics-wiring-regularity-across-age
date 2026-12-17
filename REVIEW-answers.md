# C5. Answers to the review before the freeze

Written by the hub on 29 November 2026. The review is `REVIEW-before-freeze.md`. Its verdict was "not ready to freeze". Every finding is answered here. Work done to answer it used the discovery animals and synthetic counts only.

| No. | Finding | What was done |
| --- | --- | --- |
| 1 | The fly larva's left-right partners were chosen by matching the wiring | **Accepted.** The fly larva is removed from the protocol. Section 7 says why. The loader for it is deleted from `code/c5/datasets.py` |
| 2 | Proofreading aimed at disagreements can make counts more regular than the truth | **Accepted.** The false sentence is gone. With the fly larva removed, the hypothesis it belonged to is gone too |
| 3 | Weak one-sided connections added with age reproduce the age trend | **Accepted, and it changed the study.** The identity-matched analysis was run on the discovery animals (`code/explore_core.py`, then `code/discovery_core.py`). Connections that exist in a newborn stay regular in every later animal, and the others are looser. The age hypotheses are dropped. The new hypotheses H1 and H2 test this split in the five test animals. The one-sided share against chance is reported for every group |
| 4 | The window of totals 2 to 16 is not neutral between ages | **Accepted.** The window is dropped. All totals of 2 or more are used. Section 7 records that the window was chosen with the discovery values in view |
| 5 | H2 was nearly certain to pass | **Accepted.** That hypothesis is dropped. Incompleteness is now handled by pooling animals within a team, a flag for uneven sides, and each animal reported alone |
| 6 | The runner did not apply the frozen grades | **Accepted.** The runner was rewritten with the protocol. Its verdict code is `h1`, `h2` and `overall` in `code/run_stage.py` |
| 7 | The cluster bootstrap is too narrow | **Accepted in part.** A verdict now needs both the interval and the binomial chance test. On chance splits at the real totals and clusters of three discovery animals the false rate of "more regular" is 2.5% to 3.5% (`results/discovery_core.json`). The two-way resampling was not added. The false alarm rates are stated in section 4 |
| 8 | "Independent errors move D towards 1" needs limits | **Accepted.** The statement is reworded in section 4 and in `measure.py`. Merged synapses and a copy filled from the other are simulated as limits (S8, S9) and listed as threats. Synapse sizes were checked on the discovery animals and are not larger in the young (`results/explore_core.json`). Pristionchus weighted by sections is a named secondary |
| 9 | H3 was confounded by recall, and the White data's provenance is unknown | **Accepted.** The adult against the L4 is now a secondary with the recall caveat. Section 7 says the White team's result is the weakest and that its scoring is not documented here. The provenance was not traced further |
| 10 | The share p came from all totals | **Accepted.** p is taken inside each analysed group |
| 11 | The dauer's premise clashed with its synapse count | **Accepted.** The dauer is reported like any other animal |
| 12 | A relevant paper was unread | **Done.** Richter and Schneidman was found in its published form (PNAS 2025) and its text was searched and read at the passages on variability. It models whether a connection is present. Takemura et al. 2015 was read in full after the owner supplied it, and it corrected the novelty note |
| 13 | Missing secondaries | **Accepted.** Embryonic neurons only and without couples between the two cells of one pair are named secondaries. The fly secondary lapses |
| 14 | Freeze mechanics | **Accepted.** The discovery tables used by the test are copied into `data/raw/witvliet2021/` and are in the digests with the protocol, the code and every raw file |
| 15 | Numbers that did not match | **Accepted.** The protocol was rewritten and its numbers were taken again from the saved outputs. The dead code in `gates.py` is removed |
| 16 | Smaller points | The raw coefficient of variation is dropped, because it was not checked against the published figure. The chance test and the interval now both govern the wording |

## Second pass

The reviewer read the rewrite and found one more fault that had to be fixed, and five things that should be.

| No. | Finding | What was done |
| --- | --- | --- |
| 1 | The pooled team interval counted one class in two animals as two clusters | **Fixed.** One presynaptic class is one cluster across the animals of a team, in the pooled analysis and in every contrast (`code/run_stage.py`, `code/c5/measure.py`). A rule check on two animals pooled as a team was added to `code/discovery_core.py`. Its false rates on chance splits are 2.0% and 2.5%, quoted in section 4 with the reviewer's coverage figure |
| 2 | H2 is close to a test of "strong connections are regular" | **Option (a) taken.** H2 is renamed, section 2 says plainly what it mostly tests, and the "special to the newborn's" reading is deleted from section 8. The matched comparison stays a secondary, with its width stated |
| 3 | The chance tests held p fixed | **Fixed.** The share is estimated again inside every simulated draw, in both tests |
| 4 | One share across the two animals of a team | **Fixed.** Every animal keeps its own share in the pooled analysis and in the contrasts |
| 5 | Two claims went beyond their evidence | **Reworded** as the reviewer proposed, in sections 1, 5 and 6 |
| 6 | Smaller points | The power figures carry a sentence on the real designs. "Ten in full and one in part." "As far as the sources say." The dauer was checked in its paper. Its synapses were found by a trained network and proofread by people, which is now in sections 3 and 7 |
