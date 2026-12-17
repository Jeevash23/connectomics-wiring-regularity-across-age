"""Exploratory look, Dataset 6 only. Does a connection's synapse number follow the amount of contact?

Written on 29 November 2026 after the machine experiment, when the author decided to carry on. Everything
here is exploratory. Dataset 6 was the development animal of the machine experiment. No other animal is
read. The questions and their readings are fixed here before the script is run.

The two copies of a connection touch over areas A1 and A2 (the authors' contact table). Their synapse
numbers are x and y, n = x + y.

Q1. Does the fuller side also have the larger contact?
    b is the slope of the count imbalance (x / n minus the animal's share) on the contact imbalance
    (A1 / (A1 + A2) minus one half), weighted by n. b near 1 means the count follows the contact.
    b near 0 means the count is set without regard to the contact, as Durbin (1987) reported for the
    two White animals.
Q2. Which chance model fits better?
    Dispersion with an equal split (the study's measure) against dispersion with a split in proportion
    to contact, p = A1 / (A1 + A2). If counts followed contact, the second would be the lower.
Q3. Can the question be answered at all?
    The spread of the contact imbalance. If the two sides always touch over nearly the same area, Q1
    and Q2 cannot tell the two pictures apart.
Q4. Is the regularity tied to how full a contact is?
    Dispersion by thirds of synapse density (n over A1 + A2). The look in C4 found young animals tight
    in every third. This repeats it on the couples of this study, for this animal.

  python -I code/explore_contact_dataset6.py
"""
import json
import pathlib
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5 import datasets as D  # noqa: E402
from c5 import measure as M  # noqa: E402
from c5 import worm as W  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
CONTACT = ROOT.parent / "C4-worm-genes-stable-wiring/data/raw/witvliet-nature2021/data/physical_contact/Dataset6_adjacency.csv"


def boot(fn, t, rng, k=2000):
    cl = t["cluster"].values
    names = np.unique(cl)
    rows = {c: np.nonzero(cl == c)[0] for c in names}
    out = []
    for _ in range(k):
        idx = np.concatenate([rows[c] for c in rng.choice(names, len(names))])
        out.append(fn(t.iloc[idx]))
    out = np.array(out, float)
    out = out[np.isfinite(out)]
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]


def slope(t):
    n = (t["x"] + t["y"]).values.astype(float)
    f = t["x"].values / n - t["x"].sum() / n.sum()
    c = t["c"].values - 0.5
    return float((n * c * f).sum() / (n * c * c).sum())


def d_equal(t):
    n = (t["x"] + t["y"]).values.astype(float)
    return M.dispersion(t["x"].values.astype(float), n, np.full(len(n), t["x"].sum() / n.sum()))


def d_contact(t, b=1.0):
    n = (t["x"] + t["y"]).values.astype(float)
    a1, a2 = t["a1"].values ** b, t["a2"].values ** b
    return M.dispersion(t["x"].values.astype(float), n, a1 / (a1 + a2))


def block(t, rng):
    if len(t) < 20:
        return {"n_couples": int(len(t))}
    n = (t["x"] + t["y"]).values
    lr = np.abs(np.log2(t["a1"].values / t["a2"].values))
    grid = np.round(np.arange(-0.5, 1.51, 0.05), 2)
    dg = [d_contact(t, b) for b in grid]
    out = {"n_couples": int(len(t)), "synapses": int(n.sum()), "mean_total": float(n.mean()),
           "Q1_slope_of_count_imbalance_on_contact_imbalance": {"b": slope(t), "interval": boot(slope, t, rng)},
           "Q2_dispersion_equal_split": {"value": d_equal(t), "interval": boot(d_equal, t, rng)},
           "Q2_dispersion_split_in_proportion_to_contact": {"value": d_contact(t), "interval": boot(d_contact, t, rng)},
           "Q2_difference_contact_minus_equal": {"value": d_contact(t) - d_equal(t), "interval": boot(lambda s: d_contact(s) - d_equal(s), t, rng)},
           "Q2_power_of_contact_with_the_lowest_dispersion": {"power": float(grid[int(np.argmin(dg))]), "dispersion": float(min(dg))},
           "Q3_contact_imbalance": {"sd_of_share": float(np.std(t["c"].values)),
                                    "fold_difference_quartiles": [float(2 ** np.percentile(lr, q)) for q in (25, 50, 75, 90)]},
           "Q3_count_imbalance_sd_of_share": float(np.std(t["x"].values / n)),
           "correlation_of_the_two_imbalances": float(np.corrcoef(t["x"].values / n, t["c"].values)[0, 1])}
    dens = n / (t["a1"].values + t["a2"].values)
    third = np.minimum((3 * np.argsort(np.argsort(dens)) / len(dens)).astype(int), 2)
    out["Q4_by_third_of_synapse_density_low_to_high"] = [
        {"n_couples": int((third == k).sum()), "mean_total": float(n[third == k].mean()), "dispersion_equal_split": d_equal(t[third == k]),
         "interval": boot(d_equal, t[third == k], rng), "slope_b": slope(t[third == k])} for k in range(3)]
    return out


def main():
    dest = ROOT / "results/exploratory/contact_dataset6.json"
    if dest.exists():
        sys.exit(f"{dest} exists")
    t0 = time.time()
    rng = np.random.default_rng([2026, 11, 29, 6])
    core = D.newborn_core(1)
    edges = D.edges_witvliet(6)
    t = D.left_right_table(dict(edges), core)
    info = D._info({c for k in edges for c in k})
    C = pd.read_csv(CONTACT, index_col=0)
    C.index = C.index.astype(str)
    C.columns = [str(c) for c in C.columns]

    def area(i, j):
        if i in C.index and j in C.columns:
            return float(C.loc[i, j])
        return float("nan")

    t["a1"] = [area(p, q) for p, q in zip(t["pre"], t["post"])]
    t["a2"] = [area(W.mirror(p, info), W.mirror(q, info)) for p, q in zip(t["pre"], t["post"])]
    sym = float(np.nanmax(np.abs(C.values - C.values.T))) if C.shape[0] == C.shape[1] and list(C.index) == list(C.columns) else None
    all_ = t[~t["shared_cell"] & ((t["x"] + t["y"]) >= 2)]
    ok = all_[(all_["a1"] > 0) & (all_["a2"] > 0)].copy()
    ok["c"] = ok["a1"] / (ok["a1"] + ok["a2"])
    out = {"label": "Exploratory. Dataset 6 only. Does a connection's synapse number follow the amount of contact?",
           "contact_table": {"cells": int(C.shape[0]), "largest_asymmetry_of_the_table": sym},
           "couples": {"with_two_or_more_synapses_and_no_shared_cell": int(len(all_)), "with_contact_on_both_sides": int(len(ok)),
                       "with_a_synapse_and_no_recorded_contact_on_some_side": int(((all_["a1"] == 0) | (all_["a2"] == 0)).sum()),
                       "with_a_cell_missing_from_the_contact_table": int((all_["a1"].isna() | all_["a2"].isna()).sum())},
           "newborn_connections": block(ok[ok["core"]], rng), "other_connections": block(ok[~ok["core"]], rng),
           "seconds": round(time.time() - t0, 1), "run_at": time.strftime("%Y-%m-%d %H:%M:%S %z")}
    dest.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
