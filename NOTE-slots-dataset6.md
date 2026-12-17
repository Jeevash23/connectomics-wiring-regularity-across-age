# C5. Do left and right synapses sit at fixed places? A look at Dataset 6 (30 November 2026, exploratory)

**Label.** Everything here is exploratory. It uses Witvliet Dataset 6 only, the study's development animal. No file, volume, count or synapse position of Datasets 2, 3, 4, 5 or 8 was opened. Dataset 1 enters only through the newborn's connections, as everywhere in the study. Every number below comes from the JSON files under `results/exploratory/slots/` and was read off them with `code/slot_numbers.py`.

## In short

- **The idea.** A connection has a fixed set of places along the sending cell, the same on both sides, each filled at random with chance q. Then D = 1 − q at every strength, and after mirroring, the left and right synapses of one connection should sit at the same places, in a share near q.
- **The mirror map is too loose for single places.** The best map, fitted to cell shapes and never to synapses, puts a held-out cell's process onto its partner's process to within about 120 nm across the process. Along the process its error on held-out landmarks is 700 nm at the median and 1,550 nm at the 75th percentile. The sites of one connection sit about 520 nm apart (median nearest neighbour). So the tolerance fixed in advance, 1,600 nm, is three times the spacing of the places it should tell apart.
- **Left and right sites sit in the same region, far beyond chance.** At that tolerance 0.78 of the newborn's sites are matched. Sites drawn from the rest of the right cell match 0.32, and left sites moved along their cell by 3 to 6 µm match 0.18.
- **They also sit closer than random places in their own region, by a modest margin.** Random points on the right cell, inside the region of the connection's own right sites, match 0.57. The excess is 0.20 (0.14 to 0.28). At half the tolerance it is 0.24 (0.18 to 0.30). In the weakest connections that are not in the newborn it is near zero, 0.05 (0.02 to 0.09).
- **The formula cannot be checked.** Most couples are fully matched at the fixed tolerance (74% of the newborn's), so the matched share there mostly restates how even the counts are. The estimate of q moves from 0.42 to 0.76 with defensible choices of tolerance and of the failure rate, where 1 − D gives 0.57.
- **D is not flat in this animal.** For the newborn's connections it falls from 0.60 at totals of 2 to 4 to 0.40 at 9 and more. The slope of log D on log total is −0.30 (−0.50 to −0.10). Slots predict 0, a set number plus or minus one predicts −1.
- **Verdict.** The registration is too loose to tell. What can be seen fits places that line up within a region of about a micrometre. It does not separate fixed places from synapses that simply sit where the two cells touch.

## 1. What the idea predicts

Take a couple, a connection (left sending cell to its partner) and its mirror image. Suppose the connection has N places along the sending cell, the same places on both sides, and each is filled on each side at random with chance q. The count on a side is then binomial over N places. The left-right dispersion of the study (1 is chance) is 1 − q, whatever the strength. With D near 0.45 to 0.6, q would be about 0.4 to 0.55.

Given the counts x and y, the number of places filled on both sides is on average x·y/N, or 2q·x·y/(x + y) when N is replaced by its expected value. So among the sites of one side, a share near q should have a partner at the mirror place on the other side. The test is whether left and right sites sit at matching places more often than chance, and whether that share is near 1 − D.

## 2. The mirror map and its error

**Landmarks.** The map uses the cell segmentation only, never a synapse. The 154 cells named by the machine calibration give 71 left-right pairs. Each cell's centroid in each slab of 8 sections (400 nm) is one landmark where both cells have at least 500 voxels there, which gives 1,347 landmark pairs. Each cell is also stored as a point cloud of 98 × 98 nm × 100 nm bins.

**Maps.** A0 is an affine map fitted by least squares on the slab centroids. A1 refines A0 by trimmed ICP, which moves the mirrored left point cloud onto the right cloud of the same pair. B adds a smooth correction to A1 (Gaussian kernel regression of the ICP residuals of the other pairs, bandwidth 1, 2 or 4 µm).

**Error on held-out pairs.** Each pair was left out in turn and the maps refitted without it.

| Map | Slab centroid error, median (nm) | 75th percentile | 90th percentile | Across-process error, median over pairs (nm) |
| --- | --- | --- | --- | --- |
| No map | 3,888 | | | |
| A0 | 925 | 1,630 | 2,986 | 500 |
| A1 | 718 | 1,560 | 3,405 | 153 |
| B, 1 µm | 698 | 1,552 | 3,405 | 121 |
| B, 2 µm | 709 | 1,549 | 3,409 | 133 |
| B, 4 µm | 719 | 1,555 | 3,407 | 143 |

- **The map chosen by the rule fixed before matching.** B with 1 µm, which has the lowest median slab error. The tolerance was its 75th percentile rounded up to 50 nm, so 1,600 nm, with 800 and 3,200 nm as sensitivity. The share of held-out landmark errors above these was 0.45, 0.24 and 0.11. This is the failure rate f used later.
- **A0 is a poor reflection.** Its determinant is −0.67 and its smallest stretch 0.70. A1 is close to a rigid mirror (determinant −0.97, stretches 0.93 to 1.06), and it finds a tilt, with the mirrored section depth depending on the left-right coordinate (0.14 per unit).
- **Where the error sits.** Almost all of the slab error is within the section plane (root mean square 1,533 nm and 1,161 nm on the two in-plane axes, 355 nm in depth for B). Pairing slabs at equal depth is itself a little wrong under the tilt, and part of the in-plane error is real asymmetry in how far each cell runs inside a slab. The data cannot separate those from map error. Across the process the map is good (about 120 nm). Along the process the only bound is the slab error, and it is large.
- **Is the animal too asymmetric?** For whole connections, no. The centroid of a connection's mirrored left sites lies a median 829 nm from the centroid of its right sites (newborn's connections), against 3.9 µm with no map. For single places, the map is too loose, as section 5 shows.

## 3. Do left and right sites sit at corresponding places?

**Sites.** Each hand mark of the public hand-mark volume was joined by its id to the authors' record, so partners are the authors' lists (distinct names). Site counts reproduce the study's D for Dataset 6 (0.43 for the newborn's connections, 0.77 for the others, the same as with the study's counts).

**Matching.** For the 392 couples with at least one site on each side (246 newborn's, 146 other), the left sites were mirrored with a map refitted without the couple's four cells (286 refits). Then mirrored left sites and right sites were paired one to one, as many pairs as possible within the tolerance. The matched share is the number of pairs over the mean of the two counts.

**Nulls.** Each with 200 draws per couple.
- **(i) Other sites of the cell.** The right sites are replaced by the same number of other synapses of the same right sending cell. 205 of the 246 newborn's couples had enough of them.
- **(ii) Shifted.** All left sites are moved together along their sending cell by 2 to 4 tolerances, then mirrored.
- **(iii) Own region.** Added here, beyond the brief. The right sites are replaced by random points of the right sending cell inside the region of the real right sites (their largest distance from their centroid plus one tolerance). This keeps where the connection lives and removes the exact places. It is the strictest of the three.

**Newborn's connections, primary map, all totals.**

| Tolerance | Matched share (interval) | Couples fully matched | Null (i) | Null (ii) | Null (iii) | Excess over (iii) |
| --- | --- | --- | --- | --- | --- | --- |
| 800 nm | 0.63 (0.58 to 0.67) | 0.35 | 0.16 | 0.20 | 0.39 | 0.24 (0.18 to 0.30) |
| 1,600 nm | 0.78 (0.73 to 0.81) | 0.74 | 0.32 | 0.18 | 0.57 | 0.20 (0.14 to 0.28) |
| 3,200 nm | 0.81 | 0.85 | 0.52 | 0.19 | 0.69 | 0.12 (0.06 to 0.18) |

At 1,600 nm the matched share is 0.91 over the smaller count and 0.67 over the larger. The excess over null (i) is 0.43 (0.36 to 0.49) and over null (ii) 0.60 (0.54 to 0.65).

**Other connections, primary map, all totals.** At 1,600 nm the matched share is 0.65, with 77% of couples fully matched. The nulls give 0.23, 0.11 and 0.54, so the excess over null (iii) is 0.11 (0.08 to 0.14).

**By strength, excess over null (iii) at 1,600 nm (and at 800 nm).**

| Total | Newborn's | Others |
| --- | --- | --- |
| 2 to 4 | 0.12 (0.07 to 0.18), at 800 nm 0.10 (0.02 to 0.17) | 0.05 (0.02 to 0.09), at 800 nm 0.07 (0.02 to 0.12) |
| 5 to 8 | 0.13 (0.09 to 0.18), at 800 nm 0.16 (0.11 to 0.21) | 0.12 (0.08 to 0.16), at 800 nm 0.14 (0.08 to 0.20) |
| 9 and up | 0.23 (0.14 to 0.33), at 800 nm 0.28 (0.20 to 0.35) | 0.20 (0.13 to 0.27), at 800 nm 0.19 (0.12 to 0.29), 14 couples |

Snapping the mirrored sites onto the right sending cell changes none of these by more than a few hundredths. All intervals come from 2,000 resamples of presynaptic cell classes.

**Reading.** Left and right synapses of a connection sit in mirror regions, which nulls (i) and (ii) show by a wide margin. But that much follows from a connection living where its two cells meet, which the study already knew. Null (iii) asks the narrower question, and the answer is a modest yes, strongest in the strongest connections. It does not show fixed places. A random point inside the region can sit where the partner cell is not even near, while real synapses must sit on the patch where the two cells touch. If that patch is mirror symmetric, real sites beat null (iii) without any fixed places. The partner cells are often unnamed in the segmentation, so a null drawn from the touching patch was not built here.

## 4. The formula

With places filled at chance q, a failure rate f of finding a true pair and chance matches C (the null's matched pairs), q is estimated by (K − C) / ((1 − f)(Scond − C)). Here K is the number of matched pairs and Scond the sum of 2xy/(x + y). The strictest null, (iii), is used as the chance term, as fixed in the script.

**Newborn's connections.** Against 1 − D = 0.57 (D = 0.43, 0.36 to 0.51).

| Tolerance | f | q with f | q with f = 0 (interval) |
| --- | --- | --- | --- |
| 800 nm | 0.45 | 0.76 | 0.42 (0.32 to 0.50) |
| 1,600 nm | 0.24 | 0.69 | 0.52 (0.40 to 0.63) |
| 3,200 nm | 0.11 | 0.49 | 0.43 (0.27 to 0.56) |

**By strength, at 1,600 nm.** The slots model predicts q = 1 − D in each band.

| Total | D (all couples) | 1 − D | q with f | q with f = 0 |
| --- | --- | --- | --- | --- |
| Newborn's, 2 to 4 | 0.60 | 0.40 | 0.42 | 0.32 |
| Newborn's, 5 to 8 | 0.44 | 0.56 | 0.49 | 0.37 |
| Newborn's, 9 and up | 0.40 | 0.60 | 0.78 | 0.59 |
| Others, all | 0.76 | 0.24 | 0.40 | 0.30 |
| Others, 2 to 4 | 0.89 | 0.11 | 0.19 | 0.14 |
| Others, 5 to 8 | 0.67 | 0.33 | 0.46 | 0.35 |

**Reading.** The numbers are of the right size and move the right way between groups and across strength. That is not support. Three things stop a real comparison.
- The estimate depends on f. The landmark f is for centroids of slabs, not for synapses, and with f = 0 or with f from landmarks q differs by up to 0.34.
- At the fixed tolerance 74% of the newborn's couples are fully matched. When every site of the smaller side finds a partner, the matched share is the smaller count over the mean count, which is set by how even the counts are. So part of any agreement between q and 1 − D is built in.
- The chance term from null (iii) is itself large (0.57) and would be smaller with a null drawn from the touching patch, which would raise q. Its direction is known and its size is not.

## 5. Two side checks that need no map

**(a) Is D flat across strength?** Study counts, couples that share no cell, total at least 2.

| Group | Total | Couples | D (interval) | Slots | Set number fitted | Set number ±1 | Fixed percentage |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Newborn's | 2 to 4 | 77 | 0.60 (0.44 to 0.76) | 0.43 | 1.31 | 0.45 | 0.09 |
| Newborn's | 5 to 8 | 81 | 0.44 (0.33 to 0.57) | 0.43 | 0.62 | 0.21 | 0.19 |
| Newborn's | 9 and up | 103 | 0.40 (0.32 to 0.51) | 0.43 | 0.24 | 0.08 | 0.55 |
| Others | 2 to 4 | 135 | 0.90 (0.71 to 1.09) | 0.77 | 1.15 | 0.51 | 0.40 |
| Others | 5 to 8 | 40 | 0.68 (0.41 to 0.94) | 0.77 | 0.50 | 0.22 | 0.87 |
| Others | 9 and up | 14 | 0.62 (0.28 to 1.08) | 0.77 | 0.29 | 0.13 | 1.50 |

- **Not flat in the newborn's connections.** The slope of log D on log mean total is −0.30 (−0.50 to −0.10). Slots give 0, a set number of synapses plus or minus a fixed amount gives −1, a fixed percentage gives +1. None fits alone. In the others the slope is −0.23 (−0.55 to 0.07), so flat is not ruled out there.
- **A set number plus or minus one** (each side a set number plus −1, 0 or +1 with equal chance) fits the weakest band of the newborn's connections (0.45 against 0.60 observed, within the interval) and is far too tight above it. A fixed percentage is wrong in both directions.
- **A two-part spread** (added after seeing the above, `slot_sidechecks2.py`), a fixed part plus a slots-like part, gives a = 0.31 (0 to 0.53) and b = 0.29 (0.20 to 0.48) for the newborn's connections. It predicts 0.71, 0.49 and 0.37 for the three bands against 0.60, 0.44 and 0.40. It fits the two stronger bands and overshoots the weakest. In this one animal, therefore, the data do not ask for flat D. The pooled values of the brief (five animals) fall more gently, and one animal has wide intervals.

**(b) Spacing.** For each connection side with at least two sites, the distance from each site to its nearest neighbour of the same side, against the same number of sites drawn from the whole sending cell.
- **Newborn's connections.** 438 sides. Mean nearest-neighbour distance is 0.61 (0.52 to 0.70) of the null. The median is 518 nm against 921 nm, and 48% of sites have a neighbour within 500 nm against 26%.
- **Others.** 201 sides. 0.41 (0.35 to 0.48) of the null, median 622 nm against 1,830 nm.
- **Reading.** The sites of one connection are bunched along the sending cell, not spread over it. This is what a connection confined to the patch where two cells touch would show. It does not rule out separate places inside that patch, but it sets their spacing at about half a micrometre. A test of single places needs a map good to well under that.

## 6. What was run

All scripts were run with `.venv/bin/python -I` inside a memory cage or a labelled user unit. Each script states its questions and planned statistics in its header, written before it was run. None overwrites an output. Nothing is left running.

| Script | What it does | Output |
| --- | --- | --- |
| `code/slot_extract.py` | Hand-mark centroids joined to the authors' records, and per-cell slab sums and point clouds from the segmentation | `results/exploratory/slots/extract/` |
| `code/slot_common.py` | Shared loading, affine fit, ICP and correction field | none |
| `code/slot_register.py` | Maps, held-out landmark error, the rule that fixed the map and the tolerance | `register/registration.json` |
| `code/slot_sidechecks.py` | Flatness of D and spacing | `sidechecks/sidechecks.json` |
| `code/slot_match.py` | Matching with leave-out maps, three nulls, the q estimate and D | `match/match.json` |
| `code/slot_sidechecks2.py` | The two-part spread, written after seeing the flatness check | `sidechecks2/sidechecks2.json` |
| `code/slot_numbers.py` | Prints the numbers quoted here from the JSON files | none |

**Order.** Extraction, then registration (map and tolerance fixed by its stated rule before any match was computed), then the flatness and spacing checks, then matching. The first attempt at registration stopped on an import error before computing anything (`register_failed_import.txt`, renamed from `.log` for the release). Null (iii) and the snapped variant were added in the matching script before it was run. The two-part spread model was chosen after the flatness check had been seen.

## 7. Verdict

**The registration is too loose to tell.** Left and right synapses of a connection sit in mirror regions far beyond chance. They also sit somewhat closer than random places inside those regions, by 0.20 of the mean count at the fixed tolerance. That is what fixed places would give. It is also what synapses confined to a mirror-symmetric touching patch would give, and this look cannot separate the two. The share-equals-q formula cannot be judged. Its estimate swings with the failure rate and is partly fixed by count balance when most couples match fully. D is not flat across strength in this animal either.

**What it would take.** A map whose error along the process is well below the 500 nm spacing of a connection's sites, and a null that draws places from the patch where the two cells touch.

## 8. What a frozen test on the other five animals would need

1. **A finer map, fixed and checked on Dataset 6 first.** Landmarks at the scale of single synapses that are not the tested couple, for example the points where processes branch or leave the block, or a coordinate along each sending cell built from the segmentation. Its error along the process, measured on held-out landmarks of that kind, should be under about 250 nm. The other animals have 30 nm sections in four of five (Datasets 3, 4, 5 and 8), which helps.
2. **A touching-patch null.** Right sites redrawn on the part of the right sending cell that lies within reach of the partner cell. That needs the partner cells named in the segmentation, with the naming rule of Appendix A of `NOTE-own-contact-measure.md`, and the contact measure of that note.
3. **A statistic that cannot saturate.** For example, the distance from each mirrored left site to the nearest right site of the same connection, compared with the same distance under the touching-patch null, at scales below the site spacing. The matched share at a tolerance larger than the spacing measures count balance as much as places.
4. **The failure rate from the same kind of landmark as the synapses**, so that q has a usable correction. Or a prediction stated without q, such as "the excess over the touching-patch null is above zero in the newborn's connections".
5. **Everything fixed in physical units before any position of those animals is read.** Tolerance, map, null and the reading rule, on each animal's own voxel grid, with intervals from resampling presynaptic classes pooled over animals as in the study.
6. **A plain bar for the formula.** For example, 1 − q within 0.15 of D in each of the three strength bands, and a separate prediction for the slope of D on strength, since Dataset 6 already shows a fall that slots alone do not give.

Without the first two, a test on the other animals would most likely repeat what is seen here, regions that line up and places that cannot be told apart.
