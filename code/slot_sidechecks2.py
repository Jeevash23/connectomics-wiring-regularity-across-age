"""Slots look, step 3b. A two-part model of the left-right spread (EXPLORATORY, Dataset 6 only).

Label. Exploratory, 30 November 2026. Written after slot_sidechecks.py showed that D falls with the
total in the newborn's connections of Dataset 6 (slope of log D on log total -0.30), so neither the
flat slots model nor a set number plus or minus one fits alone. Written before it was run.

Question. Does a spread made of a fixed part plus a part proportional to the binomial one,
  E (x - n p)^2 = a + b n p (1 - p),
describe the bands? a is a set number of synapses of difference that does not grow with strength,
b is a slots-like part (b = 1 - q for slots with an extra fixed jitter a).
Fit. Least squares of (x - n p)^2 on [1, n p (1 - p)] over couples of the group (study's counts,
couples that share no cell, total at least 2), a and b each kept at zero or above. Predicted D per band
= (a N_band + b sum n p (1 - p)) / sum n p (1 - p). Intervals for a and b from 2,000 resamples of
presynaptic classes.

Output: results/exploratory/slots/sidechecks2/sidechecks2.json (refuses to overwrite).
"""
import json
import pathlib
import sys

import numpy as np
from scipy.optimize import nnls

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import slot_common as S  # noqa: E402
from c5 import datasets as D  # noqa: E402
from c5 import measure as M  # noqa: E402

BANDS = [(2, 4), (5, 8), (9, 10 ** 9)]


def main():
    out = S.out_dir("sidechecks2")
    rng = np.random.default_rng(20261130)
    core = D.newborn_core(1)
    t = D.left_right_table(dict(D.edges_witvliet(6)), core)
    t = t[~t["shared_cell"]]
    t = t[(t["x"] + t["y"]) >= 2]
    res = {"label": "EXPLORATORY. Dataset 6 only. Model chosen after seeing slot_sidechecks.json."}
    for gname, g in (("newborn", True), ("other", False)):
        u = t[t["core"] == g]
        x, n = u["x"].values.astype(float), (u["x"] + u["y"]).values.astype(float)
        cls = u["cluster"].values
        p = M.share(x, n)
        r2, v = (x - n * p) ** 2, n * p * (1 - p)

        def fit(idx):
            coef, _ = nnls(np.c_[np.ones(len(idx)), v[idx]], r2[idx])
            return coef

        a, b = fit(np.arange(len(x)))
        ids, inv = np.unique(cls, return_inverse=True)
        members = [np.nonzero(inv == i)[0] for i in range(len(ids))]
        bs = np.array([fit(np.concatenate([members[i] for i in rng.integers(0, len(ids), len(ids))])) for _ in range(2000)])
        o = {"a": float(a), "b": float(b), "a_interval": [float(np.percentile(bs[:, 0], 2.5)), float(np.percentile(bs[:, 0], 97.5))],
             "b_interval": [float(np.percentile(bs[:, 1], 2.5)), float(np.percentile(bs[:, 1], 97.5))], "bands": {}}
        for lo, hi in BANDS:
            s = (n >= lo) & (n <= hi)
            nm = f"{lo}-{hi}" if hi < 10 ** 9 else f"{lo}-up"
            o["bands"][nm] = {"observed_D": float(r2[s].sum() / v[s].sum()), "predicted_D": float((a * s.sum() + b * v[s].sum()) / v[s].sum())}
        res[gname] = o
    (out / "sidechecks2.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
