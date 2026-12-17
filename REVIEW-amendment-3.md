# C5. Review of Amendment 3 before the freeze (29 November 2026)

Independent review of `AMENDMENT-3.md` and `code/k_test.py`, with the exploratory scripts, their outputs and the three scrambled runs. Written to find faults before the one-shot test runs.

## Verdict

**FAIL as drafted.** The design cannot tell "a set number" from "the same rule seen through noisy contact areas", and its strongest reading ("two ways of making synapses") is produced 88% of the time by a world in which both groups follow contact fully (slope 1) and the contact tables carry the same error for both. Nothing on disk bounds that error tightly enough to rule this out. The control does not test what it claims, and K2 partly measures whether a connection forms on a side rather than how many synapses it carries.

The amendment can be rescued as a narrower, descriptive test of the recorded contact. Faults 1 to 4 are blocking for the plan as worded. If the hypotheses and readings are rewritten as in the fixes below, and faults 5 to 8 are fixed in the code, a second review could pass it with fixes.

## Faults

### 1. Equal error in contact with a narrower true imbalance in the newborn's connections reproduces the whole lead. Blocking.

**Evidence.** Simulation A (`sim_k2.py A_diff_atten_b1 200`) uses the real couple structure of the five test animals (totals, summed areas, newborn flag, classes) with synthetic shares and counts. Both groups follow contact fully (true slope 1). The true contact imbalance has a standard deviation of 0.05 in the newborn's connections and 0.13 in the others. The recorded share carries the same error (sd 0.085) in both. That gives recorded spreads of about 0.10 and 0.15, close to those of the real data (0.107 and 0.155 in the dry runs). Through the frozen functions of `k_test.py`, the mean slopes are 0.25 and 0.70 and the matched difference is 0.45 (0.17 to 0.73). The control passes in 100% of sets, K1 in 99.5% and K2 in 88%. The reading is "two ways of making synapses are supported" in 175 of 200 sets.

Matching on the larger side's share u does not help. It matches the recorded spread (the dry runs show matched sd of share 0.103 and 0.103), but under classical error the expected count imbalance at a given recorded share is the reliability of the group times that share, whatever the selection on the recorded share. The reliability stays different after matching.

On Dataset 6 the error needed to make the two groups' corrected slopes equal is easy to compute. With group spreads 0.094 and 0.153 and slopes 0.31 and 0.66, an equal error sd of 0.076 in the share makes both corrected slopes 0.88. That is about 21% relative error in each contact area. The data on disk cannot exclude it. Summed contact area is reproducible across animals (r 0.83 to 0.92 for the newborn's couples of Dataset 6 against Datasets 1 to 5 and 8, `contact_reproducibility.json`). With an sd of log summed area of 0.83, that allows error of up to about 45% per side, before any of the disagreement is put down to biology.

A cross-animal instrument would have been the natural guard. It is not available. The left-right contact imbalance of a couple is not reproducible from animal to animal at all (correlation of the log ratio between Dataset 6 and each other contact table between −0.16 and +0.14 in both groups). Whatever the contact imbalance is, error or individual variation, no stable part exists to instrument with. The IV slope on Dataset 6 with Dataset 1 contact as instrument has an interval of −12 to +11 (`ds6_diagnostics.json`).

**Fix.** Before the freeze.
- State K1 and K2 about the recorded contact only, and say in the hypothesis text that error in the tables can produce either.
- Add a pre-specified sensitivity statistic as part of the primary output. It is the equal error sd σ* in the share (and its relative-area equivalent σ*/0.354) at which the error-corrected slopes of the matched groups become equal, with its class-resampled interval. Report it next to the bound the reproducibility of summed area allows.
- Forbid any mechanistic reading ("set number", "two ways") unless σ* exceeds that bound. On present evidence it will not, so expect to report the result as a property of the recorded contacts.

### 2. K2 mixes "which side forms" with "how many synapses". Blocking.

**Evidence.** On Dataset 6, 19% of the other couples have an empty copy against 6% of the newborn's. Restricted to couples with a synapse on both copies, the slope of the other connections falls from 0.66 to 0.38 (0.20 to 0.56) and the newborn's from 0.31 to 0.27 (0.10 to 0.47). Most of the lead's difference goes. Witvliet et al. report that new connections form where contact is larger. That alone gives a positive slope in the later connections through the empty copies. Simulation E puts a set number in both groups (true slope 0) and lets a quarter of the other couples exist on one side only, the side chosen in proportion to true contact. The control passes in 77% of sets, K2 holds in 23% and "two ways" is read in 21%.

**Fix.** Split the question in two before the freeze. (a) Formation. Among couples with an empty copy, is the occupied copy the one with more contact? (b) Number. The slope among couples with both copies occupied. Make (b) the primary K1 and K2. Note that restricting to two-sided couples biases slopes towards 0, more so for small totals (simulation C under equal truth gives 0.70 for the newborn's and 0.54 for the others). A positive K2 on two-sided couples is therefore conservative, and a negative one is not evidence. Say so in the text.

### 3. The control is not a control. Blocking.

**Evidence.** The control asks the outcome (counts following contact in the other connections) to vouch for the instrument (the contact tables). Two consequences. First, in Durbin's world, where counts ignore contact everywhere, the control fails and the rule reads "uninformative". The `equal` dry run shows this exactly, and the amendment calls it correct. But that world is one of the two pictures the amendment sets out to tell apart, and the rule cannot report it. Second, the control passes for reasons unrelated to the quality of the tables, through formation (fault 2, 77% in simulation E) and through synapses adding contact of their own (the amendment's own limit).

**Fix.** Drop the word "uninformative" for this branch. Replace it with a reading such as "neither group's count follows the recorded contact (both slope intervals include 0)". If a validity check of the tables is wanted, it must not use counts. No such check is available on disk (fault 1), so say that instead.

### 4. Slope 1 is the wrong benchmark for "by contact", so K1 below 0.5 does not mean "a set number". Blocking for the wording, should fix for the design.

**Evidence.** If synapse number grows as contact to a power γ, the slope of share on share near one half is γ, not 1. Across the couples of Dataset 6, log total on log summed area has a slope of 0.45 in the newborn's connections and 0.18 in the others (`ds6_gamma.txt`, descriptive, confounded by identity). Dataset 6's exploratory "power of contact with the lowest dispersion" was 0.25 and 0.45. A newborn slope of 0.31 is therefore close to what sublinear following of contact predicts, even before attenuation. Also, K1 passes for any interval below 0.5, for example 0.35 to 0.48, which no one would call a set number. The C4 look already fitted count against contact area across cell pairs in these animals, so a γ for them exists and has been seen.

**Fix.** Rename K1 as "the count follows the recorded contact imbalance less than half as much as proportional following would". Add as a pre-specified secondary the across-couple exponent γ in the same animals and groups, and report b − γ. Do not read K1 as a set number unless b's interval includes 0.

### 5. The K2 interval departs from the protocol and is somewhat anticonservative. Should fix.

**Evidence.** `PROTOCOL.md` section 4 says a difference between groups resamples classes jointly, so that a class keeps its couples in both groups. `contrast()` (lines 161 to 171) resamples only the classes of the other couples. The newborn couple of each pair travels with the other couple's class, so the newborn's class structure is ignored, and matching is not redone inside the resample. Under equal truth, K2 held in 5.0% of 200 sets in simulation C and 3.0% in simulation B, against a one-sided nominal 2.5%. The protocol reviewer already found the class interval too narrow (91% coverage). Twenty-three contact pairs on Dataset 6 are used by two couples (i to j and j to i) in different presynaptic classes, which adds dependence between clusters.

**Fix.** Resample presynaptic classes jointly across both groups and redo the matching inside each resample (it takes seconds). Use that as the K2 interval. Keep the present interval as a secondary.

### 6. The primary matched difference hangs on one random order. Should fix.

**Evidence.** Greedy matching in a random order (`match()`, line 145). On Dataset 6 the difference over 200 other orders ranges from 0.25 to 0.45 around a primary value of 0.32. In the dry runs the range is about ±0.07. With an expected effect near 0.3 and an interval half-width near 0.27, the order can decide the verdict. The order is not stated in the text.

**Fix.** Take the median over orders as the point value, with the bootstrap of fault 5 redoing the matching (which then carries the order variation), or use optimal matching. State the order rule in the text.

### 7. Shares are centred at the animal's share, contact at one half. Minor, with one consequence for K2.

**Evidence.** `parts()` centres the count share at the group's share in each animal and the contact share at 0.5. If the recorded contact leans to one side, the denominator gains the square of that lean and the slope shrinks. In these animals the effect is small. Over 50 seeds of the planted mode the newborn slope is 0.985 (sd 0.055) as coded and 0.995 centred (`planted_seeds.json`). The 0.92 of `dry_run_planted.json` is a single draw 1.2 sd low, not a bias. Simulation D shows what happens if the lean differs by group. A lean of 0.04 in the newborn's connections alone gives a newborn slope of 0.86 against 0.99 and K2 in 26% of sets with equal rules.

**Fix.** Centre c at the n-weighted mean of its animal and group (equivalently, an intercept per animal). Report the lean per animal and group as a descriptive line. Also, a scrambled check from one draw is weak. Repeat each dry mode over at least 50 seeds and state what counts as a pass.

### 8. Couples whose share is fixed at one half by construction. Minor.

**Evidence.** The contact table is symmetric (largest asymmetry 0.0). A couple such as AVAL to AVAR with AVAR to AVAL uses one cell pair for both copies, so c is exactly 0.5. On Dataset 6 that is 4 of the newborn's couples and 5 of the others. They add nothing to the slope but they enter matching with u = 0.5 and they enter the contact-split dispersion as if measured.

**Fix.** Leave out couples whose two copies touch the same unordered cell pair, and count them.

### 9. High-leverage couples with tiny contact on one side. Should fix.

**Evidence.** The slope weights each couple by n (c − 1/2) squared. Extreme c comes from a small contact on one side, which is where relative error and the contact a synapse adds are both largest. Only zero contact is excluded.

**Fix.** Pre-specify a robustness line. Drop couples whose smaller contact is below the 5th percentile of contacts in that animal, and report the slopes and K2 again.

### 10. Mismatches between text and code. Minor unless noted.

- "The animal's own share" is in fact the share of each animal within each group, and it is recomputed inside the matched subsets (`parts()` on `ma` and `mb`). Say so.
- The matching order (random, from the run's seed) is not stated (fault 6).
- The K2 interval does not follow the protocol's joint resampling (fault 5).
- Everything else checked matches. Couples, filters (no shared cell, n ≥ 2, contact > 0 on both sides), the weighted through-origin slope, pooling with each animal's share, the class resampling of K1 and the control, standardisation by that animal's couples, caliper 0.375 on the squared distance, no reuse, the direction of the difference, the thresholds and the order of conditions in `reading()`.
- Selection on n ≥ 2 does not bias the slope (it is symmetric in the two copies) and x/n being discrete adds no bias (the noise is in the response). The planted runs over 50 seeds confirm both.

### 11. What was seen of the test animals is under-stated. Minor.

**Evidence.** In the `shuffle` dry run the counts are real and only c is shuffled. Its output therefore contains, for the five test animals with this study's couples, real-count dispersions within thirds of real contact area, within thirds of real synapse density, within bands of real totals, and in sets matched on real totals and real area (for example, matched newborn 0.66 and other 0.82). None of these relates a count imbalance to a contact imbalance, so the hypotheses are not compromised. But the amendment says only that the scrambled runs printed "the dispersions of the hand counts, which were known".

**Fix.** List these outputs in "What has been seen".

### 12. Forking paths. Minor.

The threshold 0.5 sits on Dataset 6's upper bound (0.50 in the look, 0.52 through the test code). It is a natural midpoint, but write down that it was set after the look. The caliper (0.25 for two variables, raised to 0.375 for three) and the bands appear not to have been tuned on the outcome. The look itself was disciplined (questions written first, one animal). I found no path in the exploratory scripts or the dry modes that computes a real count imbalance against a real contact imbalance for Datasets 2, 3, 4, 5 or 8.

### 13. The readings are stronger than the evidence. Blocking for the wording.

"Two ways of making synapses" and "a set number" name mechanisms. Faults 1, 2 and 4 each give a dull route to either reading. The rule is also not exhaustive in a useful way. K1 failing with K2 holding is read "the lead is not supported", which drops a positive K2, and the Durbin world is read "uninformative" (fault 3).

**Suggested readings.**
- Control (or both-groups) branch. "Neither group's count follows the recorded contact" when both slope intervals include 0.
- K1 and K2. "At matched strength, contact and recorded imbalance, the later connections' counts follow recorded contact more than the newborn's. Equal error in the contact tables of σ* or more would also produce this."
- K1 alone. "The newborn's counts follow recorded contact less than half as much as proportional following, with no shown difference from the later connections."
- K2 alone. "The later connections follow recorded contact more than the newborn's. The newborn's slope is not shown to be below one half."
- Neither. "The lead is not supported."
- Every reading carries the formation and number split of fault 2.

## What I ran

All from the study folder inside the memory cage `systemd-run --user --scope -q -p MemoryMax=3G -p MemorySwapMax=1G -p TasksMax=256 -- …`, with `.venv/bin/python -I -B` (no bytecode written into `code/`). Scripts and outputs are in `<scratch>/review3/`.

- `ds6_diagnostics.py` (writes `ds6_diagnostics.json`). Dataset 6 only, plus Dataset 1 contact. Mean and spread of c, homologue couples with c exactly one half, share of one-sided couples, slope as coded, centred, two-sided only, without homologue couples, correlation of c with Dataset 1, IV slope.
- `contact_reproducibility.py` (writes `contact_reproducibility.json`). For Dataset 6's couples only, correlation of the log contact ratio and of log summed area with the contact tables of Datasets 1, 2, 3, 4, 5 and 8. Contact only, no counts of any animal except Dataset 6 (used to pick its couples).
- An inline command for the across-couple exponent γ on Dataset 6 (output `ds6_gamma.txt`) and for the spread of log area and log ratio on Dataset 6.
- `sim_k2.py SCENARIO 200` for scenarios A to E (writes `sim_<scenario>.json`). Imports the functions of `code/k_test.py` unchanged, with `N_BOOT` set to 1000. The test animals supply only totals, summed areas, newborn flags, classes and animal labels. `load()` is called in `equal` mode and x and c are then replaced by synthetic values.

| Scenario | Truth | Slope newborn | Slope other | Matched difference | Control | K1 | K2 | "Two ways" |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | b = 1 both, equal error 0.085, true sd 0.05 against 0.13 | 0.25 | 0.70 | 0.45 | 100% | 99.5% | 88% | 88% |
| B | b = 0.5 both, no error, true sd 0.08 against 0.15 | 0.49 | 0.50 | −0.01 | 100% | 5.5% | 3.0% | 1.5% |
| C | b = 1 both, equal reliability | 0.79 | 0.80 | 0.01 | 100% | 0% | 5.0% | 0% |
| D | b = 1 both, no error, newborn lean 0.04 | 0.86 | 0.99 | 0.15 | 100% | 0% | 26% | 0% |
| E | b = 0 both, one-sided formation by contact in a quarter of others | 0.00 | 0.25 | 0.26 | 77% | 100% | 23% | 21% |

- `planted_seeds.py` (writes `planted_seeds.json`). The author's `planted` mode over 50 seeds, slope as coded and centred. The newborn's 0.985 and 0.995, the others' 0.991 and 0.997 (sd about 0.05).
- I did not rerun `k_test.py` in any mode and wrote nothing under `results/`.

## Statement on the test animals

I computed no statistic relating real synapse counts to real contact areas for Datasets 2, 3, 4, 5 or 8. From those animals I used their couple totals, summed contact areas, newborn flags and classes as the dry runs do, synthetic or planted counts in place of real splits, and (for Dataset 6's couples only) the left-right contact ratios and summed areas in their contact tables, which involve no counts of those animals.
