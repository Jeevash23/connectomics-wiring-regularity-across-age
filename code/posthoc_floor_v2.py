"""Post hoc and exploratory. How does the tightness of the newborn's connections change with their strength? Version 2.

Version 2 (30 November 2026) corrects two things in version 1 (code/posthoc_floor.py, results/posthoc/floor.json,
both kept). The label of the first group gave wrong ages. And Dataset 1 was given its own connections as "the
newborn's", where the study defines them for Dataset 1 from Dataset 2 so that an animal never defines its own set.
Nothing else is changed. The seed is the same.

Written on 30 November 2026 after a look at synapse positions in Dataset 6 could not decide the "fixed
places" idea. All animals here have already been tested for regularity, so this is a new description of
spent data and nothing more. The question and the reading are fixed here before the script is run.

Three simple pictures predict three shapes for the dispersion D against a couple's total n.
  fixed places, each filled by chance      D is the same at every n
  a set number, wrong by about a synapse   D falls as 1 / n
  a mix of the two                         D = a + b / n, with a floor a for strong connections and a
                                           fixed extra b that matters only for weak ones

F1. For each source of animals, fit D(n) = a + b / n to the newborn's couples (weighted least squares on
    the squared standardised difference of each couple, weight n p (1 - p)), with intervals from
    resampled presynaptic classes. Also the slope of log D on log n over bands of total.
F2. Is the floor a alike across the sources where the regularity holds?
Reading. A floor well above 0 with b near 0 favours fixed places. A floor near 0 favours a set number.
A floor well above 0 and a clear b is the mix.

  python -I code/posthoc_floor_v2.py
"""
import json
import pathlib
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5 import datasets as D  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
GROUPS = {"Witvliet 1 to 3 (the three youngest)": [("w", 1), ("w", 2), ("w", 3)],
          "Witvliet 4 to 6 (older larvae)": [("w", 4), ("w", 5), ("w", 6)],
          "Witvliet 7 and 8 (adults)": [("w", 7), ("w", 8)],
          "White, JSH and N2U": [("t", "jsh_L4"), ("t", "n2u_adult")],
          "Pristionchus adults": [("t", "pristionchus_s14_adult"), ("t", "pristionchus_s15_adult")],
          "Dauer": [("t", "dauer")]}
BANDS = [(2, 2), (3, 4), (5, 8), (9, 16), (17, 10 ** 6)]


def rows(members, core):
    out = []
    for kind, k in members:
        e = D.edges_witvliet(k) if kind == "w" else D.TEST_ANIMALS[k]()
        t = D.left_right_table(dict(e), D.newborn_core(2) if (kind, k) == ("w", 1) else core)
        t = t[~t["shared_cell"] & t["core"] & ((t["x"] + t["y"]) >= 2)].copy()
        n = (t["x"] + t["y"]).astype(float)
        p = float(t["x"].sum() / n.sum())
        t["n"], t["w"] = n, n * p * (1 - p)
        t["z2"] = (t["x"] - n * p) ** 2 / t["w"]
        out.append(t[["n", "w", "z2", "cluster"]])
    return pd.concat(out, ignore_index=True)


def fit(t, mult=None):
    w = t["w"].values * (1.0 if mult is None else mult)
    X = np.c_[np.ones(len(t)), 1.0 / t["n"].values]
    A = X.T @ (X * w[:, None])
    return np.linalg.solve(A, X.T @ (w * t["z2"].values))


def band_slope(t, mult=None):
    w = t["w"].values * (1.0 if mult is None else mult)
    xs, ys, d = [], [], []
    for lo, hi in BANDS:
        m = (t["n"].values >= lo) & (t["n"].values <= hi) & (w > 0)
        if m.sum() < 15:
            d.append(None); continue
        dv = float((w[m] * t["z2"].values[m]).sum() / w[m].sum())
        d.append(dv)
        if dv > 0:
            xs.append(np.log(np.average(t["n"].values[m], weights=w[m]))); ys.append(np.log(dv))
    return (float(np.polyfit(xs, ys, 1)[0]) if len(xs) >= 3 else float("nan")), d


def main():
    dest = ROOT / "results/posthoc/floor_v2.json"
    if dest.exists():
        sys.exit(f"{dest} exists")
    rng = np.random.default_rng([2026, 11, 30, 3])
    core = D.newborn_core(1)
    out = {"label": "Post hoc and exploratory. Dispersion of the newborn's connections against their strength, D(n) = a + b / n.", "sources": {}}
    for name, members in GROUPS.items():
        t = rows(members, core)
        names, inv = np.unique(t["cluster"].values, return_inverse=True)
        a, b = fit(t)
        sl, bands = band_slope(t)
        ba, bb, bs = [], [], []
        for _ in range(2000):
            cnt = np.bincount(rng.integers(0, len(names), len(names)), minlength=len(names)).astype(float)[inv]
            try:
                fa, fb = fit(t, cnt)
            except np.linalg.LinAlgError:
                continue
            ba.append(fa); bb.append(fb); bs.append(band_slope(t, cnt)[0])
        iv = lambda v: [float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5))]      # noqa: E731
        out["sources"][name] = {"couples": int(len(t)), "dispersion_overall": float((t["w"] * t["z2"]).sum() / t["w"].sum()),
                                "floor_a": {"value": float(a), "interval": iv(ba)}, "fixed_extra_b": {"value": float(b), "interval": iv(bb)},
                                "slope_of_log_D_on_log_n_over_bands": {"value": sl, "interval": iv(bs)},
                                "dispersion_by_band_2_3to4_5to8_9to16_17up": bands}
    out["run_at"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    dest.write_text(json.dumps(out, indent=1))
    for k, v in out["sources"].items():
        f = lambda r: f"{r['value']:+.2f} ({r['interval'][0]:+.2f} to {r['interval'][1]:+.2f})"      # noqa: E731
        print(f"{k:36s} n {v['couples']:4d} D {v['dispersion_overall']:.2f} | floor a {f(v['floor_a'])} | b {f(v['fixed_extra_b'])} | slope {f(v['slope_of_log_D_on_log_n_over_bands'])} | bands", [None if x is None else round(x, 2) for x in v["dispersion_by_band_2_3to4_5to8_9to16_17up"]])


if __name__ == "__main__":
    main()
