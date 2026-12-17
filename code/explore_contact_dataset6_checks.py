"""Exploratory checks, Dataset 6 only, of the lead from code/explore_contact_dataset6.py.

The lead. In the newborn's connections the count imbalance follows the contact imbalance weakly (slope
0.31). In the other connections it follows it more closely (0.66). Before this is read as two ways of
making synapses, two dull explanations are checked. They are fixed here before the script is run.

K1. Strength. The newborn's connections are stronger. Is the slope low for any strong connection?
    Slopes inside bands of the couple's total (2 to 4, 5 to 8, 9 or more), for both groups.
K2. Size of contact. A synapse adds membrane contact of its own. In a small contact that makes count and
    contact move together whatever the rule. Slopes inside thirds of the couple's contact area (thirds
    of all couples together), for both groups.
K3. Both at once. Each couple of the other connections is paired with the newborn couple nearest in log
    total and log contact area (without reuse). Slopes of the two matched sets and their difference.

  python -I code/explore_contact_dataset6_checks.py
"""
import json
import pathlib
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5 import datasets as D  # noqa: E402
from c5 import worm as W  # noqa: E402
import explore_contact_dataset6 as E  # noqa: E402

ROOT = E.ROOT


def s(t, rng):
    if len(t) < 20:
        return {"n_couples": int(len(t))}
    return {"n_couples": int(len(t)), "slope_b": E.slope(t), "interval": E.boot(E.slope, t, rng, 1000),
            "dispersion_equal_split": E.d_equal(t), "mean_total": float((t["x"] + t["y"]).mean()),
            "median_contact": float((t["a1"] + t["a2"]).median())}


def main():
    dest = ROOT / "results/exploratory/contact_dataset6_checks.json"
    if dest.exists():
        sys.exit(f"{dest} exists")
    rng = np.random.default_rng([2026, 11, 29, 7])
    core = D.newborn_core(1)
    edges = D.edges_witvliet(6)
    t = D.left_right_table(dict(edges), core)
    info = D._info({c for k in edges for c in k})
    C = pd.read_csv(E.CONTACT, index_col=0)
    C.index = C.index.astype(str)
    C.columns = [str(c) for c in C.columns]
    t["a1"] = [float(C.loc[p, q]) if p in C.index and q in C.columns else np.nan for p, q in zip(t["pre"], t["post"])]
    t["a2"] = [float(C.loc[W.mirror(p, info), W.mirror(q, info)]) if W.mirror(p, info) in C.index and W.mirror(q, info) in C.columns else np.nan
               for p, q in zip(t["pre"], t["post"])]
    t = t[~t["shared_cell"] & ((t["x"] + t["y"]) >= 2) & (t["a1"] > 0) & (t["a2"] > 0)].copy()
    t["c"] = t["a1"] / (t["a1"] + t["a2"])
    t["n"] = t["x"] + t["y"]
    t["area"] = t["a1"] + t["a2"]
    band = np.where(t["n"] <= 4, "2 to 4", np.where(t["n"] <= 8, "5 to 8", "9 or more"))
    third = np.minimum((3 * np.argsort(np.argsort(t["area"].values)) / len(t)).astype(int), 2)
    out = {"label": "Exploratory checks. Dataset 6 only. Is the low slope of the newborn's connections strength or size of contact?",
           "K1_by_total": {b: {"newborn": s(t[(band == b) & t["core"]], rng), "other": s(t[(band == b) & ~t["core"]], rng)} for b in ("2 to 4", "5 to 8", "9 or more")},
           "K2_by_third_of_contact_area_small_to_large": [{"newborn": s(t[(third == k) & t["core"]], rng), "other": s(t[(third == k) & ~t["core"]], rng)} for k in range(3)]}
    a, b = t[t["core"]].reset_index(drop=True), t[~t["core"]].reset_index(drop=True)
    za = np.c_[np.log(a["n"]), np.log(a["area"])]
    zb = np.c_[np.log(b["n"]), np.log(b["area"])]
    sd = np.r_[za, zb].std(axis=0)
    free, pairs = np.ones(len(a), bool), []
    for j in rng.permutation(len(b)):
        dist = (((za - zb[j]) / sd) ** 2).sum(axis=1)
        dist[~free] = np.inf
        i = int(np.argmin(dist))
        if np.isfinite(dist[i]) and dist[i] <= 0.25:
            free[i] = False
            pairs.append((i, j))
    ma, mb = a.iloc[[i for i, _ in pairs]], b.iloc[[j for _, j in pairs]]
    diffs = []
    idx = np.arange(len(pairs))
    for _ in range(2000):
        k = rng.choice(idx, len(idx))
        diffs.append(E.slope(mb.iloc[k]) - E.slope(ma.iloc[k]))
    out["K3_matched_on_total_and_contact_area"] = {"pairs": len(pairs), "newborn": s(ma, rng), "other": s(mb, rng),
                                                  "difference_other_minus_newborn": {"value": E.slope(mb) - E.slope(ma) if len(pairs) >= 20 else None,
                                                                                     "interval": [float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))]}}
    out["run_at"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    dest.write_text(json.dumps(out, indent=1))

    def f(r):
        return f"b {r['slope_b']:+.2f} ({r['interval'][0]:+.2f} to {r['interval'][1]:+.2f}) D {r['dispersion_equal_split']:.2f} n {r['n_couples']} tot {r['mean_total']:.1f}" if "slope_b" in r else f"n {r['n_couples']} too few"
    for k, v in out["K1_by_total"].items():
        print("K1 total", k, "| newborn", f(v["newborn"]), "| other", f(v["other"]))
    for k, v in enumerate(out["K2_by_third_of_contact_area_small_to_large"]):
        print("K2 area third", k + 1, "| newborn", f(v["newborn"]), "| other", f(v["other"]))
    m = out["K3_matched_on_total_and_contact_area"]
    print("K3 matched pairs", m["pairs"], "| newborn", f(m["newborn"]), "| other", f(m["other"]), "| difference", m["difference_other_minus_newborn"])


if __name__ == "__main__":
    main()
