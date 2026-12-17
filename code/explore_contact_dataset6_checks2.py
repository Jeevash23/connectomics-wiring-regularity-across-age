"""Exploratory check 2, Dataset 6 only. Is the low slope of the newborn's connections a matter of how unequal the contacts are?

If the two sides of a newborn connection touch over nearly the same area, what is left of the contact
imbalance may be mostly error of measurement, and error pulls a slope towards 0. The other connections
have more unequal contacts. Fixed before the script is run:

K4. Slopes inside bands of the absolute contact imbalance (the larger side's share below 0.55, 0.55 to
    0.65, above 0.65), for both groups.
K5. Matching as in K3 with the absolute contact imbalance added as a third variable.

  python -I code/explore_contact_dataset6_checks2.py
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
from explore_contact_dataset6_checks import s  # noqa: E402

ROOT = E.ROOT


def main():
    dest = ROOT / "results/exploratory/contact_dataset6_checks2.json"
    if dest.exists():
        sys.exit(f"{dest} exists")
    rng = np.random.default_rng([2026, 11, 29, 8])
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
    t["u"] = np.abs(t["c"] - 0.5) + 0.5
    band = np.where(t["u"] < 0.55, "below 0.55", np.where(t["u"] <= 0.65, "0.55 to 0.65", "above 0.65"))
    out = {"label": "Exploratory check 2. Dataset 6 only. Slopes by how unequal the contacts are.",
           "K4_by_larger_side_share_of_contact": {b: {"newborn": s(t[(band == b) & t["core"]], rng), "other": s(t[(band == b) & ~t["core"]], rng)}
                                                  for b in ("below 0.55", "0.55 to 0.65", "above 0.65")}}
    a, b = t[t["core"]].reset_index(drop=True), t[~t["core"]].reset_index(drop=True)
    za = np.c_[np.log(a["n"]), np.log(a["area"]), a["u"]]
    zb = np.c_[np.log(b["n"]), np.log(b["area"]), b["u"]]
    sd = np.r_[za, zb].std(axis=0)
    free, pairs = np.ones(len(a), bool), []
    for j in rng.permutation(len(b)):
        dist = (((za - zb[j]) / sd) ** 2).sum(axis=1)
        dist[~free] = np.inf
        i = int(np.argmin(dist))
        if np.isfinite(dist[i]) and dist[i] <= 0.375:
            free[i] = False
            pairs.append((i, j))
    ma, mb = a.iloc[[i for i, _ in pairs]], b.iloc[[j for _, j in pairs]]
    diffs, idx = [], np.arange(len(pairs))
    for _ in range(2000):
        k = rng.choice(idx, len(idx))
        diffs.append(E.slope(mb.iloc[k]) - E.slope(ma.iloc[k]))
    out["K5_matched_on_total_contact_area_and_contact_imbalance"] = {
        "pairs": len(pairs), "newborn": s(ma, rng), "other": s(mb, rng),
        "sd_of_contact_share": {"newborn": float(ma["c"].std()), "other": float(mb["c"].std())},
        "difference_other_minus_newborn": {"value": E.slope(mb) - E.slope(ma), "interval": [float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))]}}
    out["run_at"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    dest.write_text(json.dumps(out, indent=1))

    def f(r):
        return f"b {r['slope_b']:+.2f} ({r['interval'][0]:+.2f} to {r['interval'][1]:+.2f}) D {r['dispersion_equal_split']:.2f} n {r['n_couples']} tot {r['mean_total']:.1f}" if "slope_b" in r else f"n {r['n_couples']} too few"
    for k, v in out["K4_by_larger_side_share_of_contact"].items():
        print("K4 larger side's share", k, "| newborn", f(v["newborn"]), "| other", f(v["other"]))
    m = out["K5_matched_on_total_contact_area_and_contact_imbalance"]
    print("K5 matched pairs", m["pairs"], "| newborn", f(m["newborn"]), "| other", f(m["other"]), "| sd of contact share", m["sd_of_contact_share"], "| difference", m["difference_other_minus_newborn"])


if __name__ == "__main__":
    main()
