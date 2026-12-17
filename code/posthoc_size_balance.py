"""POST HOC. Written on 29 November 2026 at about 13:35, after the test of stage A had been read.
It cannot change any verdict. The question and its reading were written here before the first run.

Why. In the test the newborn's connections were more regular than chance in the two animals scored
by hand by White et al., and at chance in the dauer, whose synapses were found by a trained network
and cut into units by a program. A network that cuts one synapse into several pieces, or people who
score several neighbouring synapses as one, would change the COUNT of a connection without changing
how much synaptic material it holds. So the count-based result may reflect how synapses are cut
into units and not the animals.

What. A measure that does not depend on how the material is cut: the summed synapse size of each
copy of a connection. The dauer workbook of Yim et al. holds the dauer and the eight discovery
animals in one layout, with a size for every row. For each animal, over the newborn's connections
with a synapse on both copies and no shared cell:
    imbalance = ((size on copy 1 - size on copy 2) / (size on copy 1 + size on copy 2))^2
averaged within thirds of the couple's total size (thirds taken inside each animal, so units cancel).
The same is done with counts in place of sizes, for comparison.
There is no chance model for sizes. Only animals are compared with each other.

Reading, fixed in advance. If the dauer's size imbalance lies inside the range of discovery animals
5, 6 and 8 (the late larvae and the adult that has sizes) in every third, the dauer's connections
are as even as theirs, and its chance-level counts come from the cutting into units. If it lies
above that range in every third, the dauer really is less even. Anything else is unclear.

  python -I code/posthoc_size_balance.py

Writes results/posthoc/size_balance.json.
"""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5 import datasets as D  # noqa: E402
from c5 import worm as W  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
BOOK = ROOT / "data/raw/dauer-yim2024/total_synapses_expanded_new.xlsx"


def sheet(name):
    names = D._yim_names()
    t = pd.read_excel(BOOK, sheet_name=name, usecols=["pre", "post", "size"]).dropna()
    t["a"], t["b"] = t["pre"].astype(int).map(names), t["post"].astype(int).map(names)
    t = t.dropna(subset=["a", "b"])
    t = t[(t["a"] != t["b"]) & (t["size"] > 0)]
    g = t.groupby(["a", "b"])["size"].agg(["sum", "size"])
    return {k: float(v) for k, v in g["sum"].items()}, {k: int(v) for k, v in g["size"].items()}, int(len(t))


def main():
    rng = np.random.default_rng(20261129135)
    core = D.newborn_core(1)
    out = {"label": "POST HOC, after the test had been read. Animals compared with each other on summed synapse size. No chance model", "animals": {}}
    for name in ["dataset%d" % k for k in range(2, 9)] + ["dauer_221021"]:
        size, count, rows = sheet(name)
        if rows < 100:
            out["animals"][name] = {"rows_with_a_size": rows, "note": "no sizes in this sheet"}
            continue
        info = D._info({c for k in count for c in k})
        t = W.left_right_couples(count, info)
        t = t[~t["shared_cell"]]
        key = list(zip(t["pre"], t["post"]))
        t = t[[k in core["any_side"] for k in key]].copy()
        t = t[(t["x"] >= 1) & (t["y"] >= 1)]
        m = {c: W.mirror(c, info) for c in info}
        sx = np.array([size.get((a, b), 0.0) for a, b in zip(t["pre"], t["post"])])
        sy = np.array([size.get((m[a], m[b]), 0.0) for a, b in zip(t["pre"], t["post"])])
        x, y = t["x"].values.astype(float), t["y"].values.astype(float)
        ok = (sx > 0) & (sy > 0)
        sx, sy, x, y, cl = sx[ok], sy[ok], x[ok], y[ok], t["cluster"].values[ok]
        imb_s, imb_c = ((sx - sy) / (sx + sy)) ** 2, ((x - y) / (x + y)) ** 2
        rank = pd.Series(sx + sy).rank(method="first").values
        third = np.minimum((3 * (rank - 1) / len(rank)).astype(int), 2)
        res = {"rows_with_a_size": rows, "couples": int(len(sx)), "mean_pieces_per_copy": float((x + y).mean() / 2), "thirds": {}}
        ids, inv = np.unique(cl, return_inverse=True)
        for k, lab in enumerate(("weakest third", "middle third", "strongest third")):
            s = third == k
            boots = []
            for _ in range(1000):
                pick = np.isin(inv, rng.integers(0, len(ids), len(ids))) & s   # resample classes (approximate, with replacement of presence)
                if pick.sum() > 3:
                    boots.append(imb_s[pick].mean())
            res["thirds"][lab] = {"n": int(s.sum()), "size_imbalance": float(imb_s[s].mean()), "count_imbalance": float(imb_c[s].mean()),
                                  "size_imbalance_spread": [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))],
                                  "mean_pieces_per_copy": float((x[s] + y[s]).mean() / 2)}
        res["all"] = {"size_imbalance": float(imb_s.mean()), "count_imbalance": float(imb_c.mean())}
        out["animals"][name] = res
    (ROOT / "results/posthoc/size_balance.json").write_text(json.dumps(out, indent=1))
    print("animal                couples pieces/copy | size imbalance by third (weak, middle, strong) | count imbalance by third")
    for name, r in out["animals"].items():
        if "thirds" not in r:
            print(f" {name:14s} {r['note']}")
            continue
        th = r["thirds"]
        print(f" {name:14s} {r['couples']:5d}  {r['mean_pieces_per_copy']:5.1f}      | " + "  ".join(f"{v['size_imbalance']:.3f}" for v in th.values())
              + "   | " + "  ".join(f"{v['count_imbalance']:.3f}" for v in th.values()) + "   | pieces " + " ".join(f"{v['mean_pieces_per_copy']:.1f}" for v in th.values()))


if __name__ == "__main__":
    main()
