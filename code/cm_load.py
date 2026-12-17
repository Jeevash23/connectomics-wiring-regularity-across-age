"""Amendment 5. Shared loading for the gates and the test: names, contact totals and the couple table.

Names. The calibration's names (presynaptic cells of hand marks), plus the rule of
NOTE-own-contact-measure.md, Appendix A, for cells without such a name (code/cm_names.py, the rule with
ties resolved deterministically). The rule reads the measuring output (the cells around every hand mark) and the authors' records
of the hand marks (presynaptic and postsynaptic names of each mark). It counts no synapse per pair.

Contact. For every reach and every unordered pair of named cells, three totals in nm^2: all sections,
odd sections and even sections (section numbers as in the animal's volume).

Couples. The couples of the protocol (no shared cell, two or more synapses in all) of one animal, with the
contact of both copies at every reach and from the authors' table. With drop_split=True the two copies'
counts x and y are removed as soon as the table is built, and only the total n is kept. The synthetic modes
of the test use that, so that no real split of a test animal is ever held next to its contact.
"""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5 import datasets as D  # noqa: E402
from c5 import worm as W  # noqa: E402
from c5x import animals as AN  # noqa: E402
import cm_names as CMN  # noqa: E402  (the rule of the note, made deterministic)

ROOT = pathlib.Path(__file__).resolve().parents[1]
C2 = ROOT / "results/contact2"
TEST = ["dataset2", "dataset3", "dataset4", "dataset5", "dataset8"]
DEV = "dataset6"


def calibration_file(animal):
    return ROOT / ("results/machine/calibration.json" if animal == DEV else f"results/machine2/calibration_{animal}.json")


def measure(animal):
    meta = json.loads((C2 / f"measure_{animal}.json").read_text())
    pairs = np.load(C2 / f"measure_{animal}.npz")
    return meta, pairs


def names_of(animal, meta):
    a = AN.ANIMALS[animal]
    records = json.loads(AN.records_file(ROOT, a).read_text())
    cal = json.loads(calibration_file(animal).read_text())
    names0 = {int(s): n for s, n in cal["names"].items()}
    info_all = D._info(set(names0.values()) | {r["pre"] for r in records} | {p for r in records for p in r["post"]})
    added, ninfo = CMN.name_cells(meta, records, names0, info_all)
    names = {**names0, **added}
    return names, {"from_calibration": len(names0), "added_by_the_rule": len(added), **ninfo}


class Contact:
    """Totals per unordered pair of named cells, at one reach: all, odd and even sections, in nm^2."""

    def __init__(self, pairs, r, names, vox_nm, sec_nm):
        z = pairs[f"r{r}_z"].astype(np.int64)
        a, b = pairs[f"r{r}_a"].astype(np.int64), pairs[f"r{r}_b"].astype(np.int64)
        ln = pairs[f"r{r}_len"].astype(float) * vox_nm * sec_nm
        uniq = sorted(set(names.values()))
        idx = {n: i for i, n in enumerate(uniq)}
        top = int(max(a.max() if len(a) else 0, b.max() if len(b) else 0, max(names))) + 1
        lut = np.full(top, -1, np.int64)
        for s, n in names.items():
            lut[s] = idx[n]
        ia, ib = lut[a], lut[b]
        m = (ia >= 0) & (ib >= 0) & (ia != ib)
        df = pd.DataFrame({"lo": np.minimum(ia[m], ib[m]), "hi": np.maximum(ia[m], ib[m]), "odd": (z[m] % 2 == 1), "area": ln[m]})
        g = df.groupby(["lo", "hi", "odd"])["area"].sum().unstack(fill_value=0.0)
        for col in (False, True):
            if col not in g.columns:
                g[col] = 0.0
        self.tot = {(uniq[lo], uniq[hi]): (float(e + o), float(o), float(e)) for (lo, hi), o, e in zip(g.index, g[True].values, g[False].values)}

    def get(self, i, j):
        return self.tot.get((i, j) if i < j else (j, i), (0.0, 0.0, 0.0))


def authors_table(animal):
    k = AN.ANIMALS[animal]["k"]
    C = pd.read_csv(ROOT / f"data/raw/witvliet2021-contact/Dataset{k}_adjacency.csv", index_col=0)
    C.index = C.index.astype(str)
    C.columns = [str(c) for c in C.columns]
    return C


def couples(animal, core, drop_split):
    """The couple table of one animal with contact at every reach. Counts come from the authors' synapse list."""
    a = AN.ANIMALS[animal]
    meta, pairs = measure(animal)
    names, ninfo = names_of(animal, meta)
    edges = D.edges_witvliet(a["k"])
    t = D.left_right_table(dict(edges), core)
    t["n"] = t["x"] + t["y"]
    if drop_split:
        t = t.drop(columns=["x", "y"])
    info = D._info({c for e in edges for c in e})
    t["m_pre"] = [W.mirror(p, info) for p in t["pre"]]
    t["m_post"] = [W.mirror(q, info) for q in t["post"]]
    t = t[~t["shared_cell"] & (t["n"] >= 2)].copy()
    t["same_pair"] = [(min(p, q), max(p, q)) == (min(r, s), max(r, s)) for p, q, r, s in zip(t["pre"], t["post"], t["m_pre"], t["m_post"])]
    named = set(names.values())
    t["all_named"] = [all(c in named for c in row) for row in zip(t["pre"], t["post"], t["m_pre"], t["m_post"])]
    cal = {n for n in json.loads(calibration_file(animal).read_text())["names"].values()}
    t["all_named_by_calibration"] = [all(c in cal for c in row) for row in zip(t["pre"], t["post"], t["m_pre"], t["m_post"])]
    reaches = [int(r) for r in pairs["R"]]
    for r in reaches:
        cc = Contact(pairs, r, names, meta["voxel_nm"], meta["section_nm"])
        s1 = np.array([cc.get(p, q) for p, q in zip(t["pre"], t["post"])]).reshape(-1, 3)
        s2 = np.array([cc.get(p, q) for p, q in zip(t["m_pre"], t["m_post"])]).reshape(-1, 3)
        for j, part in enumerate(("all", "odd", "even")):
            t[f"a1_r{r}_{part}"], t[f"a2_r{r}_{part}"] = s1[:, j], s2[:, j]
    C = authors_table(animal)

    def area(i, j):
        return float(C.loc[i, j]) if i in C.index and j in C.columns else float("nan")

    t["a1_auth"] = [area(p, q) for p, q in zip(t["pre"], t["post"])]
    t["a2_auth"] = [area(p, q) for p, q in zip(t["m_pre"], t["m_post"])]
    t["animal"] = animal
    t["core"] = t["core"].astype(bool)
    return t.reset_index(drop=True), {"names": ninfo, "reach_voxels": reaches, "reach_nm": [float(v) for v in pairs["reach_nm"]],
                                       "primary_reach_voxels": reaches[0], "voxel_nm": meta["voxel_nm"], "section_nm": meta["section_nm"]}
