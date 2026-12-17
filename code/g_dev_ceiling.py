"""Development look 1 for the gene question. Development neuron types only. Exploratory.

Before any gene is used: is there anything stable to predict? A pair of neuron types has a tightness
(the dispersion of its couples over the animals). If that is a property of the pair, it should show
again in animals that were not used to measure it. Fixed before the script is run:

L1. Reproducibility. Animals are split into two sets, {1, 3, 5, 7} and {2, 4, 6, 8}. Pairs are split
    into a tight and a loose half by their tightness in one set (at the median weighted by their weight
    in the other set). The gap is the tightness of the loose half minus that of the tight half, measured
    in the other set. The two directions are averaged. No stable property gives a gap near 0.
L2. Is it more than strength and being in the newborn? The same gap after the pair labels of the first
    set are shuffled inside strata of (newborn or not) by (third of mean total). The seen gap is compared
    with 2,000 such shuffles.
L3. What do the dull predictors give? The same kind of gap when pairs are split by mean total, and by
    newborn or not, measured in the other set.

  python -I code/g_dev_ceiling.py
"""
import json
import pathlib
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from g5 import tight as T  # noqa: E402

ROOT = T.ROOT
A, B = [1, 3, 5, 7], [2, 4, 6, 8]


def gap(score, pa, pb):
    """Split pairs by `score` (higher = looser) at the median weighted by W in the measuring set; return loose minus tight there."""
    common = pa.index.intersection(pb.index)
    s, w, q = score.loc[common].values, pb.loc[common, "W"].values, pb.loc[common, "Q"].values
    order = np.argsort(s, kind="stable")
    cw = np.cumsum(w[order]) / w.sum()
    tight = np.zeros(len(s), bool)
    tight[order[cw <= 0.5]] = True
    if tight.sum() < 5 or (~tight).sum() < 5:
        return float("nan"), 0
    return float(q[~tight].sum() / w[~tight].sum() - q[tight].sum() / w[tight].sum()), int(len(common))


def cross(score_a, score_b, pa, pb):
    g1, n1 = gap(score_a, pa, pb)
    g2, n2 = gap(score_b, pb, pa)
    return 0.5 * (g1 + g2), n1


def main():
    dest = ROOT / "results/genes/dev_ceiling.json"
    if dest.exists():
        sys.exit(f"{dest} exists")
    t0 = time.time()
    rng = np.random.default_rng([2026, 11, 29, 10])
    r, counts = T.rows("dev")
    pa, pb = T.by_pair(r, A), T.by_pair(r, B)
    common = pa.index.intersection(pb.index)
    pa, pb = pa.loc[common], pb.loc[common]
    seen, n_pairs = cross(pa["T"], pb["T"], pa, pb)
    # L2: shuffle inside strata
    core = ((pa["core_share"] + pb["core_share"]) / 2 >= 0.5).values
    mn = ((pa["mean_n"] + pb["mean_n"]) / 2).values
    third = np.zeros(len(mn), int)
    for c in (True, False):
        m = core == c
        if m.sum():
            third[m] = np.minimum((3 * np.argsort(np.argsort(mn[m])) / m.sum()).astype(int), 2)
    strata = core.astype(int) * 3 + third
    null = []
    for _ in range(2000):
        perm = np.arange(len(pa))
        for s in np.unique(strata):
            idx = np.nonzero(strata == s)[0]
            perm[idx] = rng.permutation(idx)
        ta = pd.Series(pa["T"].values[perm], index=pa.index)
        tb = pd.Series(pb["T"].values[perm], index=pb.index)
        null.append(cross(ta, tb, pa, pb)[0])
    null = np.array(null)
    # bootstrap of the seen gap over presynaptic type groups
    groups = pa["pre_group"].values
    names = np.unique(groups)
    idx_of = {g: np.nonzero(groups == g)[0] for g in names}
    boots = []
    for _ in range(2000):
        idx = np.concatenate([idx_of[g] for g in rng.choice(names, len(names))])
        a2, b2 = pa.iloc[idx].reset_index(drop=True), pb.iloc[idx].reset_index(drop=True)
        boots.append(cross(a2["T"], b2["T"], a2, b2)[0])
    boots = np.array(boots)
    boots = boots[np.isfinite(boots)]
    out = {"label": "Development look 1. Is a pair's tightness a stable property? Development neuron types only. Exploratory.",
           "rows": counts, "pairs_in_both_sets": int(n_pairs),
           "rows_per_pair_in_a_set": {"median": float(np.median(pa["m"])), "quartiles": [float(np.percentile(pa["m"], 25)), float(np.percentile(pa["m"], 75))]},
           "tightness_of_all_rows": {"set_A": T.tightness(r[r["animal"].isin(A)]), "set_B": T.tightness(r[r["animal"].isin(B)]),
                                     "newborn": T.tightness(r[r["core"]]), "other": T.tightness(r[~r["core"]])},
           "L1_gap_loose_minus_tight_in_the_other_set": {"value": seen, "interval": [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))]},
           "L2_shuffled_inside_strata_of_newborn_and_strength": {"middle": float(np.median(null)), "range": [float(np.percentile(null, 2.5)), float(np.percentile(null, 97.5))],
                                                                 "share_of_shuffles_at_or_above_seen": float((1 + (null >= seen).sum()) / (len(null) + 1))},
           "L3_gap_by_mean_total_weak_minus_strong": cross(-pa["mean_n"], -pb["mean_n"], pa, pb)[0],
           "L3_gap_by_newborn_other_minus_newborn": cross(-pa["core_share"], -pb["core_share"], pa, pb)[0],
           "seconds": round(time.time() - t0, 1), "run_at": time.strftime("%Y-%m-%d %H:%M:%S %z")}
    dest.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
