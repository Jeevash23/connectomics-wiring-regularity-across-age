"""How tightly is a connection's synapse number held? The table behind the gene question.

One row per couple and animal, for the eight Witvliet worms. A couple is a connection and its mirror
image (the couples of the protocol: no shared cell, two or more synapses in all). Each cell is mapped to
its neuron type by the rule of study C4, and the couple is filed under its pair of types.

  w = n p (1 - p)        what chance would give for the squared difference
  q = (x - n p)^2        what is seen
  tightness of a set of rows = sum of q over sum of w   (the dispersion of the protocol; 1 is chance)

The neuron types carry the development and test split of C4, which was made from names and cell classes
only. Rows with a test type are sealed. `rows("dev")` never returns them. `rows("test")` returns every
row and refuses to run unless the freeze record of the amendment exists.
"""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve()
ROOT = HERE.parents[2]
C4 = ROOT.parent / "C4-worm-genes-stable-wiring"
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(C4 / "code"))
from c5 import datasets as D  # noqa: E402
from c4 import data as G  # noqa: E402

FREEZE = ROOT / "frozen_amendment4.json"
ANIMALS = list(range(1, 9))


def types():
    t = pd.read_csv(C4 / "data/derived/types.tsv", sep="\t")
    return t


def rows(stage, synthetic=None):
    """Couple-by-animal rows. stage is "dev" (both types are development types), "test" (all rows, after the freeze)
    or "synthetic" (all rows, with every real split replaced inside this function by the draw of `synthetic`,
    a function of the table that returns new x; used for checks of code before a freeze)."""
    if stage not in ("dev", "test", "synthetic"):
        raise ValueError(stage)
    if stage == "synthetic" and synthetic is None:
        raise ValueError("synthetic rows need a draw")
    if stage == "test" and not FREEZE.exists():
        sys.exit("the test rows are sealed until frozen_amendment4.json exists")
    T = types()
    universe = set(T["type"])
    split = dict(zip(T["type"], T["split"]))
    group = dict(zip(T["type"], T["group"]))
    core = D.newborn_core(1)
    out, sealed, outside = [], 0, 0
    for k in ANIMALS:
        t = D.left_right_table(dict(D.edges_witvliet(k)), core)
        t = t[~t["shared_cell"] & ((t["x"] + t["y"]) >= 2)]
        a = np.array([G.cell_to_type(c, universe) for c in t["pre"]], object)
        b = np.array([G.cell_to_type(c, universe) for c in t["post"]], object)
        ok = np.array([u is not None and v is not None for u, v in zip(a, b)])
        outside += int((~ok).sum())
        t, a, b = t[ok].copy(), a[ok], b[ok]
        t["pre_type"], t["post_type"] = a, b
        n = (t["x"] + t["y"]).astype(float)
        if stage == "synthetic":
            t["x"] = synthetic(t.assign(n=n, pre_type=a, post_type=b))
            t["y"] = n - t["x"]
        p = float(t["x"].sum() / n.sum())          # the animal's share, over every couple in the type universe
        t["animal"], t["n"], t["p"] = k, n, p
        t["w"] = n * p * (1 - p)
        t["q"] = (t["x"] - n * p) ** 2
        dev = np.array([split[u] == "dev" and split[v] == "dev" for u, v in zip(a, b)])
        if stage == "dev":
            sealed += int((~dev).sum())
            t = t[dev]
        t["both_dev"] = dev[dev] if stage == "dev" else dev
        out.append(t)
    r = pd.concat(out, ignore_index=True)
    r["pre_group"] = [group[u] for u in r["pre_type"]]
    r["post_group"] = [group[u] for u in r["post_type"]]
    r["pair"] = r["pre_type"] + ">" + r["post_type"]
    return r, {"rows": int(len(r)), "rows_sealed": sealed, "rows_outside_the_type_universe": outside}


def by_pair(r, animals=None):
    """One row per pair of types: summed q and w, tightness, number of rows, mean total, share of rows in the newborn's connections."""
    s = r if animals is None else r[r["animal"].isin(animals)]
    g = s.groupby("pair", sort=True)
    out = pd.DataFrame({"Q": g["q"].sum(), "W": g["w"].sum(), "m": g.size(), "mean_n": g["n"].mean(), "core_share": g["core"].mean(),
                        "pre_type": g["pre_type"].first(), "post_type": g["post_type"].first(),
                        "pre_group": g["pre_group"].first(), "post_group": g["post_group"].first()})
    out["T"] = out["Q"] / out["W"]
    return out


def tightness(r):
    return float(r["q"].sum() / r["w"].sum()) if len(r) and r["w"].sum() > 0 else float("nan")
