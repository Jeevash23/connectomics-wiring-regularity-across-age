# C5. Amendment 3. Does a connection's synapse number follow the amount of contact? (29 November 2026, draft, withdrawn)

> **Withdrawn on 29 November 2026 after its review. Never frozen. Never run.** The review (`REVIEW-amendment-3.md`) failed the plan as drafted, and the author agrees with it. No statistic relating counts to contact has been computed for Datasets 2, 3, 4, 5 or 8. The text below is the draft as it was reviewed and is kept for the record. The reasons are in `DECISIONS.md` items 82 to 84.

A dated addition to `PROTOCOL.md`. Nothing in the protocol, in Amendments 1 and 2 or in any result is altered. This amendment uses no image volume and no money.

## Why

The study has found that the connections a worm is born with carry nearly the same number of synapses on the left and on the right, closer than chance allows, and that a program which never sees a side finds this too. It has not found why. The author decided on 29 November that there is no hurry for a paper and that the work should carry on.

Two simple pictures of how a connection gets its number can be told apart with data already on disk.

- **By contact.** Synapses form where two cells touch, at some rate for each unit of contact. The side with more contact then has more synapses.
- **By a set number.** A connection carries a number of its own. The side with more contact has no more synapses.

Durbin's thesis of 1987 said in words that the number of synapses between a pair of cells does not depend on their amount of contact, for the two animals of White et al. Witvliet et al. 2021 report that new connections form more often where contact is larger. Neither splits the question by whether a connection exists at birth, and neither uses a chance model.

## The look that led here (exploratory, Dataset 6 only)

Four scripts were run on Dataset 6, each with its questions written in its header first (`code/explore_contact_dataset6*.py`, outputs in `results/exploratory/`). Dataset 6 was already the development animal of the machine experiment.

- **A first guess failed.** The author guessed that the regularity is packing, so that fuller contacts would be tighter and emptier ones at chance. The newborn's connections are tight in every third of fullness (0.51, 0.45 and 0.37).
- **The lead.** In the newborn's connections the count imbalance follows the contact imbalance with a slope of 0.31 (0.11 to 0.50). In the other connections the slope is 0.66 (0.46 to 0.84). A slope of 1 means the count follows contact. A slope of 0 means it ignores it.
- **Three dull explanations checked.** The difference stays when couples are matched on total, on contact area and on how unequal the two contacts are (0.31 against 0.65).
- **Through the test code of this amendment** the same animal gives 0.31 (0.11 to 0.52) for the newborn's connections and a matched difference of 0.32 (−0.01 to 0.73). By the rule below, Dataset 6 alone would read "the lead is not supported". The test can fail.

## What is tested

### Animals

Witvliet Datasets 2, 3, 4, 5 and 8, with the authors' own contact tables (`data/raw/witvliet2021-contact/`, copied unchanged from the files fetched for C4). Dataset 1 defines the newborn's connections, as in the protocol. Dataset 6 was the look and is left out. Dataset 7 has no contact table.

**Status of these animals.** They are discovery animals for the regularity itself. For this question they are unused, with the exceptions listed under "What has been seen". The test is prospective for the relation between count and contact. It adds no animal from another laboratory.

### Couples

The couples of the protocol. A couple is a connection and its mirror image. It is used if it shares no cell, holds two or more synapses in all, and has a recorded contact above zero on both sides. Couples with a synapse and no recorded contact on a side are counted and left out.

### Quantities

For a couple with counts x and y (n = x + y) and contact areas A1 and A2.

- **c** is the first copy's share of contact, A1 / (A1 + A2).
- **b, the slope.** The count imbalance is x / n minus the animal's own share. The contact imbalance is c minus one half. b is the slope of the first on the second through the origin, weighted by n, pooled over the animals. b = 1 if counts follow contact. b = 0 if they ignore it.
- **Intervals** are the middle 95% of 2,000 resamples of presynaptic cell classes, as in the protocol. A class is resampled with all its couples in every animal.

### The control that must pass

**The contact tables must show following of contact somewhere.** The other connections, unmatched and pooled, must have a slope whose interval lies above 0. If not, the tables carry no usable signal and the test is **uninformative** whatever else it shows.

### Hypotheses

- **K1. A set number.** In the newborn's connections the count follows contact less than half way. The interval of the pooled slope lies entirely below 0.5.
- **K2. Two ways.** At equal strength, equal contact and equally unequal contacts, the other connections follow contact more than the newborn's. Inside each animal every couple of the other connections is paired with the nearest free newborn couple in log total, log contact area and the larger side's share of contact, each in standard deviations of that animal's couples. Pairs further apart than a squared distance of 0.375 are dropped. The slope of the matched other couples minus the slope of the matched newborn couples has an interval above 0. That interval resamples the presynaptic classes of the other couples, and each pair travels with its other couple.

### The reading, fixed in advance

- **"Two ways of making synapses are supported in these animals"** if the control passes and K1 and K2 both hold.
- **"A set number for the newborn's connections, with no shown difference from the others"** if the control passes, K1 holds and K2 does not.
- **"The lead is not supported"** if the control passes and K1 does not hold.
- **"Uninformative"** if the control does not pass.

### Secondary, descriptive

- Each animal alone.
- The dispersion of the newborn's connections with an equal split and with a split in proportion to contact, and their difference.
- Slopes inside bands of total, thirds of contact area, bands of contact imbalance and thirds of synapse density.
- The matched difference over 200 other random orders of pairing, to show that it does not hang on one order.
- The interval of K2 from resampling pairs.

## Checks of the code before the freeze

`code/k_test.py` was run in three scrambled modes on the five animals. None computes a real relation between count and contact.

- **Contact shares shuffled** among the couples of each animal and group. Slopes 0.01 and 0.03, matched difference 0.04 (−0.25 to 0.29). The rule returns "uninformative", as it should.
- **Counts drawn in proportion to contact.** Slopes 0.92 and 1.00, matched difference 0.02. The rule returns "the lead is not supported", as it should.
- **Counts drawn with an equal split.** Slopes 0.05 and −0.11. The rule returns "uninformative", as it should.

**What to expect.** The five animals hold 1,279 newborn couples and 718 others with contact on both sides, about five times Dataset 6. The scrambled runs put the interval of the newborn slope at about ±0.08 and that of the matched difference at about ±0.27. If the true values are those of Dataset 6 (0.31 and about 0.3), K1 should hold and K2 is somewhat better than even. A reading of "a set number, with no shown difference" is a likely outcome and is reported as such.

## What has been seen of these animals' contact tables

- The C4 look of 29 November fitted synapse number against contact area across pairs of cells in every animal, and computed the dispersion by thirds of synapse density and of contact area. It compared no count imbalance with a contact imbalance.
- The scrambled runs above printed the numbers of couples and the dispersions of the hand counts, which were known.
- No slope of a real count imbalance on a real contact imbalance, and no dispersion with a real split in proportion to contact, has been computed for Datasets 2, 3, 4, 5 or 8.

## Limits stated now

- **One laboratory, hand counts.** The counts are the authors' hand counts and the contacts come from the authors' tracing. The machine experiment speaks to the regularity and not to this slope.
- **Error in the contact areas** pulls every slope towards 0. K1 alone could therefore be made by noisy contact tables. The control and K2 guard against that only in part. The control shows that the tables carry signal, and K2 compares groups matched on how unequal their contacts are. If error differs between the groups in a way the matching does not catch, K2 is affected.
- **A synapse adds contact of its own.** That pushes slopes up, most where contacts are small. K2 matches on total and contact area for that reason.
- **Being in the newborn is not separated from every other property.** Matching covers strength, contact and contact imbalance. Cell type is not matched.
- **The idea came from one animal after four scripts.** The test animals played no part in it.
- **The newborn's connections are defined by one animal**, as everywhere in this study.

## Freeze

This amendment, `code/k_test.py`, the contact tables, the exploratory scripts and their outputs, and the three scrambled runs are recorded with digests in `frozen_amendment3.json` and `FROZEN.md` before the test runs. The test refuses to run without that record and refuses to overwrite its result.
