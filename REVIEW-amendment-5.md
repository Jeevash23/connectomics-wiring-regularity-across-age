# C5. Review of Amendment 5, draft 2, before the freeze (30 November 2026)

Independent review of `AMENDMENT-5-draft2.md`, `code/cm_measure.py`, `code/cm_names.py`, `code/cm_load.py`, `code/c_gates.py`, `code/c_test.py` (and its diff against `code/c_test_draft1.py`), `results/contact2/gates.json` and the rehearsals in `results/contact2/` and `results/contact2/v2/`.

## Verdict

**PASS WITH FIXES.** The design can answer the narrowed question about the measured contact. The code does what the text says, with the small exceptions listed below. Real splits are dropped at load in every synthetic path. The real-mode branch runs end to end on Dataset 6 and its gate check reproduces `gates.json` exactly. The faults of the Amendment 3 review are fixed or mostly fixed.

One fault comes close to blocking (fault 1). The words "less than half as much as full following would give" are fragile against shared tracing error. With real-like underdispersed counts, a world where counts follow true contact by exactly half reads "follows weakly" in 41% of draws if shared error has an sd of about 0.04 to 0.05 in c, and in 92% if it is about 0.05 to 0.06. That is only 1.5 to 2 times the best bound on disk for independent error (0.030 on Dataset 6). It is fixed by stating a breakpoint before the freeze and putting it into the reading. Faults 2 to 5 are wording or secondary fixes that can be made without seeing any result.

## The thirteen faults of the Amendment 3 review

| # | Fault | Status | Evidence |
| --- | --- | --- | --- |
| 1 | Attenuation can make any weak slope | Partly | Independent error is now bounded. Odd against even gives 0.010 to 0.026 (`gates.json`), and the agreement with the authors' table gives 0.030 and 0.044 on Dataset 6. The reading is limited to the measured contact and the limit is stated. But no breakpoint is set in advance, and the "less than half" claim tolerates only about 0.04 to 0.06 of shared error (fault 1 below). |
| 2 | Formation mixed with number | Fixed | Rule 1 makes two-sided couples primary. All couples are kept in S5. B1 absorbs the trimming. |
| 3 | The control used counts | Fixed | The gates use contact only, and counts only to decide which couples exist. A world that ignores contact reads "not shown to follow", not "uninformative". |
| 4 | Slope 1 is the wrong benchmark | Partly | The benchmark is now B1, γ is a secondary and no reading says "set number". But S1 compares raw b with γ, which builds in a bias in the stated direction (fault 2). |
| 5 | Interval not joint | Fixed | One `Boot` object, classes drawn over all animals and both groups, used for every statistic (`c_test.py` lines 233 to 300). |
| 6 | Matching hung on one order | Fixed | There is no matching. |
| 7 | Centring | Fixed | c is centred at its n-weighted mean and the count share at the first-copy share, in each animal and group (`b_stat`). The algebra is right. The lean is reported (`lean_of_c`). |
| 8 | Same-pair couples | Fixed | Rule 2. |
| 9 | Leverage | Partly | The S5 line at the 5th percentile exists. Leverage is still concentrated. The top 5% of couples carry 31% to 39% of the slope's denominator in each test animal (`contact_desc.json`). |
| 10 | Text against code | Mostly fixed | The new small mismatches are in fault 6. |
| 11 | What was seen | Partly | The list is fuller and true. Line 25 contradicts it (fault 4). |
| 12 | Forking paths | Partly | "Half" comes over from Amendment 3, where 0.5 was set after the Dataset 6 look. Dataset 6's upper limit (0.396) again sits just under its half of B1 (0.413). That is not written down (fault 6). |
| 13 | Readings name mechanisms or drop findings | Partly | No mechanism is named. The rule still drops a positive C2 when C1 fails, and it has no sentence for an interval below 0 (fault 3). |

## Faults

### 1. "Less than half" survives only a small shared error. Should fix before the freeze, close to blocking.

**Evidence.** Simulation `errh{λ}_w0.4`. True shares are drawn from the real measured c under classical Gaussian error with reliability λ, within each animal and group. Counts follow the true share by half (p = 1/2 + (c_t − 1/2)/2) and are underdispersed (about 0.45 of binomial variance, near the real 0.40 of Dataset 6). The analysis then uses the real measured c through the frozen `analyse` and `reading`. 100 draws each.

| λ | Shared error sd of c (test animals) | Per side, about | Mean b | Mean upper limit | "Follows weakly" |
| --- | --- | --- | --- | --- | --- |
| 1.0 | 0 | 0 | 0.432 | 0.494 | 1% |
| 0.9 | 0.027 to 0.035 | 8 to 11% | 0.393 | 0.456 | 9% |
| 0.8 | 0.038 to 0.050 | 11 to 15% | 0.354 | 0.417 | 41% |
| 0.7 | 0.046 to 0.061 | 14 to 18% | 0.292 | 0.356 | 92% |
| 0.6 | 0.053 to 0.070 | 16 to 21% | 0.257 | 0.321 | 100% |

The sd range uses the n-weighted sd of c in each test animal (0.084 to 0.111, newborn couples passing rules 2 to 4, contact and totals only). The per-side figure is that sd divided by √2 × mean c(1 − c).

The coordinator's question about a true slope equal to B1 brought down to the Dataset 6 value (0.22) needs λ = 0.27. That is a shared error sd of 0.072 to 0.095 in c, or 21% to 29% of each contact. For C1 to pass at all under true full following, about 0.066 to 0.088 is needed. Neither size is excluded by data, because nothing on disk bounds shared tracing error. But the binding case is not full following. It is half following, and that needs only about 0.045.

Underdispersion also narrows the interval (sd of b 0.031 against 0.048 for binomial counts). So the real test will probably be sharper than the rehearsal shows, and this makes the sensitivity to error matter more, not less.

**Fix.** Before the freeze, add to the primary output, with its class-resampled interval, and write into the plan:
- σ_C1 = s_c × √(1 − 2U/B1), where U is the upper limit of b and s_c is the n-weighted sd of the centred c over the newborn primary couples, pooled. It is the sd of shared error in c at which the claim "less than half" would just fail. If 2U/B1 ≥ 1, there is no such error.
- σ_C1 / (√2 × mean c(1 − c)) as the matching per-side error.
- Both next to the per-animal error bounds that S6 computes (odd against even, and the authors' table).

Then use the reading sentence of fault 3, which quotes σ_C1.

### 2. S1 on raw b builds in about −0.065 in its stated direction. Should fix.

**Evidence.** Rule 1 trims b by the factor B1 (0.818) but leaves γ alone. If the count followed contact within a couple at exactly the across-couple power γ (about 0.35), raw b − γ would be 0.818γ − γ ≈ −0.065, and S1 says "below 0". In `bin_s0.25` raw S1 averages −0.152 and scaled S1 −0.108 (the true value is 0.25 − 0.353 = −0.10). The code already computes the scaled value (`S1_scaled_newborn_b_over_benchmark_minus_gamma`). On Dataset 6 it is −0.135 (−0.337 to 0.085), against −0.184 raw.

**Fix.** Replace the S1 sentence with: "**S1.** b over B1, minus γ, in the newborn's connections is below 0. Raw b minus γ is kept as description, because leaving out couples with an empty copy lowers b and not γ." Also add one sentence saying that γ is computed on couples chosen by rule 1. Over the rehearsal draws that moves γ from 0.367 to about 0.35 (newborn) and from 0.149 to about 0.18 (other).

### 3. The reading rule drops findings and has no sentence for a negative interval. Should fix (wording and keys only).

Replace the readings with these. C1 and C2 stay exactly as they are.
- C1 and C2. "Among the newborn's connections present on both sides, the count follows the measured contact. It follows by less than half of what counts drawn in proportion to the measured contact give. A shared error of tracing with an sd of σ_C1 or more in the contact share (about P% of each contact) would also produce this."
- C1, interval containing 0. "Among the newborn's connections present on both sides, the count is not shown to follow the measured contact. Following by half or more of what counts drawn in proportion to the measured contact give is excluded."
- C1, interval entirely below 0. "Among the newborn's connections present on both sides, the side with more measured contact holds fewer synapses."
- C2 without C1. "Among the newborn's connections present on both sides, the count follows the measured contact. That it follows by less than half of what counts drawn in proportion to it give is not shown."
- Neither. "Among the newborn's connections present on both sides, the test cannot tell weak from strong following of the measured contact."
- Fewer than three animals. "Uninformative."

"Full following" should go from the readings. In a reader's mind it means following of true contact, which B1 is not.

### 4. Line 25 says nothing relating a count to a contact has been computed. That is false. Should fix.

The C4 look fitted synapse number against the authors' contact area across cell pairs in every test animal (line 185). Replace the sentence with: "No relation between the left-right imbalance of a count and the left-right imbalance of contact has been computed for them with any contact measure. Relations of count to contact across cell pairs have been computed (see "What has been seen")."

### 5. Naming: figures misstated and no robustness line. Should fix.

- The draft says that ties counted as wrong give "0.80 to 0.93" and that "four of the six animals" fail. From `gates.json` the range is 0.797 to 0.925, which is 0.80 to 0.92. Three of the five test animals fail (Datasets 2, 3 and 4), plus Dataset 6. `DECISIONS.md` item 108 says "four animals". Correct both (in a new dated item, not by editing item 108).
- The hidden-name check asks for a unique top name with recall of at least 0.5, but not for the 5 votes that the giving rule needs (`cm_names.py` line 67). Either add it or say so.
- Add an S5 line: the primary test on couples whose four cells all have calibration names. Cells named by the vote touch 12% to 18% of the newborn couples and 13% to 16% of their synapses in the test animals. A hub cell such as AVA or AVB that is named wrongly would spoil all its couples at once, and the per-cell check does not weigh that.

### 6. Smaller mismatches and omissions. Minor.

- S6's lower bound uses an n-weighted correlation centred within each animal (`wcorr_stat`). The precision gate uses a plain Pearson correlation. State this under "Interpretations".
- The benchmark scaling is not linear in the slope for the other connections. At a quarter of full following their b is 0.136 to 0.145, that is 0.54 to 0.58 of the slope, against the 0.624 benchmark. So scaled S3 sits near −0.03 when both groups follow equally (rehearsal −0.028). Say so beside S3.
- About 52% of the other connections' two-sided couples come from Dataset 8 (271 of 524 under rules 1 and 2), against an even spread for the newborn's. S3 therefore partly compares animals, Dataset 8 among them with the coarsest grid and 49% of gaps bridged. The per-animal S3 in S5 is on raw b. Scale it by per-animal benchmarks or label it raw.
- Leverage (table, fault 9). Add an S5 line without the 5% of couples with the largest n(c − c̄)² in each animal.
- Write down that "one half" of B1 was carried over from Amendment 3, where 0.5 was set after the Dataset 6 look, and that Dataset 6's upper limit (0.396) is just under its own half of B1 (0.413).
- In "Why", the comparison with the 0.076 of the earlier review is the wrong yardstick. Replace it with σ_C1 (fault 1).
- The odd against even split is a weaker check on 30 nm sections (Datasets 3, 4, 5 and 8) than on 50 nm sections, because neighbouring halves share more. Add this to the limits.

## Rulings

**(a) Naming ties. The reading on named cells is accepted, with fault 5 fixed.** The gate exists to stop wrong contact from entering the test. That is a matter of precision. A tied vote gives no name, so it cannot put in a wrong contact. The cells it loses are counted by the coverage gate (0.92 to 0.98). Counting ties as wrong would measure the rule's recall on calibration cells, which this gate is not there to guard. The choice was made after the values were seen, and it decides whether the test is informative (otherwise two test animals pass). But it uses no relation between count and contact, so it cannot steer b or C1 and C2, and disclosure is enough. Do not make calibration names alone the primary set. That would drop AVA, AVB, AVD and AVE, which carry many couples. Do not keep the literal gate either. Its wording never said which cells are "checked", and Appendix A now defines that. Add the calibration-only robustness line, which gives the reader the check that matters.

**(b) The S2 contrast. Demoting it to description is right.** γ needs no split and comes from the real totals, so it is fixed across draws. The contrast is therefore scaled S3 minus the known γ gap (about 0.17 to 0.19). Even on the rehearsal draws its interval leaves out 0 in 15% to 25% of draws with no difference in following. It carries no information beyond S3. S1 is mis-stated (fault 2). S2's parts are already on scaled b. Their direction-free description is fine, but add that γ is chosen by rule 1.

## Checks that came out clean

- **Leaks.** `cm_load.couples(drop_split=True)` drops x and y right after n is formed (line 98). `draw` adds synthetic x before `rules`. My simulations assert that no x is present at load. The gates use real rule 1 only, and that is disclosed. γ from real totals does not touch the primary test. I found no path that computes a real count imbalance against contact for Datasets 2, 3, 4, 5 or 8.
- **Real mode.** `realpath_d6.py` mirrors the real branch of `main()` with Dataset 6 as the pool and the freeze skipped. The gate differences are 0.0 and 0.0. b is 0.220 (0.060 to 0.396), the same as the saved file. The freeze check itself is tested by `c_check_freeze_logic.py`.
- **B1 and underdispersion.** With underdispersed counts (dispersion 0.38 to 0.47) half following gives b = 0.432 to 0.437 against B1/2 = 0.409. So the true benchmark is higher and the bar is conservative, as the plan says. C1 then passes at true half following in 0% to 1% of draws (1.5% for binomial counts).
- **Level of C2.** With no following, "follows weakly" came out in 4.5% of 200 binomial draws and 2.0% of 200 underdispersed draws. With the author's 3%, the binomial rate is 3.75% over 400 draws, slightly above the one-sided 2.5%. The underdispersed case, which is closer to the real data, is at the nominal level. A null run with class-shared leans was started but stopped unfinished when this review was handed in.
- **Measure.** The reach rounding, the area units, the odd and even totals and the rule order all match the text. Dataset 3 (reliability 0.922) is in. The gate is a fixed function of contact and rule 1, and it is recomputed and compared in real mode.

## What I ran

Scripts and outputs are in `<scratch>/review5/`. Everything ran from the study folder with `.venv/bin/python -I -B`, inside `systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=1G -p TasksMax=256` or as the capped units `review5-sims` and `review5-sims-h`.
- `contact_desc.py` gives `contact_desc.json`. It uses contact, names and totals only, with no rule 1. It gives the spread of c, leverage, the share of couples with vote-named cells and the error breakpoints.
- `realpath_d6.py` gives `realpath_d6.json`. It is the real-mode branch on Dataset 6.
- `sim5.py SCENARIO SEEDS out` gives `out/*.json`. It imports the functions of `code/c_test.py` unchanged, with 2,000 resamples, and uses synthetic counts on the real totals and real measured contact. The scenarios are `bin_s{0,0.25,0.5,1}`, `und0.4_s{0,0.5}`, `errh{1,0.9,0.8,0.7,0.6}_w0.4`, and others not finished.
- No study file was edited and nothing was written under `results/`. `c_test.py` was not run.

I computed no statistic relating real synapse counts, per side or as an imbalance, to contact in Datasets 2, 3, 4, 5 or 8.
