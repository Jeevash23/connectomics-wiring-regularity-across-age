"""Worm loaders for C5: cells, left-right partners, counts per cell pair, and couples.

Names follow the usual worm convention. A cell's left-right partner is the cell whose name differs
only in a final L or R and that belongs to the same class. A cell without such a partner is its own
partner (a midline cell).
"""
import json
import pathlib

import numpy as np
import pandas as pd

NEURON_KINDS = {"sensory", "inter", "motor", "modulatory"}
SUFFIXES = {"", "L", "R", "D", "V", "DL", "DR", "VL", "VR"}


def cell_class(cell, classes):
    best = None
    for c in classes:
        if cell.startswith(c) and cell[len(c):] in SUFFIXES and (best is None or len(c) > len(best)):
            best = c
    return best


def neuron_info(neurons_csv, names):
    """Class and origin of every name that is a neuron of the nerve ring list."""
    neurons = pd.read_csv(neurons_csv).set_index("class")
    info = {}
    for cell in sorted(set(names)):
        c = cell_class(cell, neurons.index)
        if c is not None and neurons.loc[c, "type"] in NEURON_KINDS:
            info[cell] = {"class": c, "embryonic": bool(neurons.loc[c, "integration"] == "embryonic")}
    return info


def mirror(cell, info):
    for a, b in (("L", "R"), ("R", "L")):
        if cell.endswith(a):
            other = cell[:-1] + b
            if other in info and info[other]["class"] == info[cell]["class"]:
                return other
    return cell


def edges_from_nemanode(path):
    """Chemical synapse counts per ordered cell pair from one NemaNode file. One entry of `ids` is one synapse."""
    rows = json.loads(pathlib.Path(path).read_text())
    out = {}
    for r in rows:
        if r.get("typ") != 0 or r["pre"] == r["post"]:
            continue
        k = (r["pre"], r["post"])
        out[k] = out.get(k, 0) + len(r["syn"])
    return out


def edges_from_synapse_list(path, dataset):
    syn = pd.read_csv(path, usecols=["dataset", "pre", "post"])
    syn = syn[(syn["dataset"] == dataset) & (syn["pre"] != syn["post"])]
    return {k: int(v) for k, v in syn.groupby(["pre", "post"]).size().items()}


def left_right_couples(edges, info, cells=None):
    """One row per couple of mirrored connections with at least one synapse.

    The first copy is the one whose presynaptic cell is the left member of its pair. If the
    presynaptic cell is a midline cell, it is the one whose postsynaptic cell is the left member.
    """
    edges = {k: v for k, v in edges.items() if k[0] in info and k[1] in info}
    if cells is None:
        cells = sorted({c for k in edges for c in k})
    cset = set(cells)
    rows, seen = [], set()
    for (i, j) in sorted(edges):
        if i not in cset or j not in cset:
            continue
        mi, mj = mirror(i, info), mirror(j, info)
        if (mi, mj) == (i, j) or mi == mj or mi not in info or mj not in info:
            continue
        a, b = (i, j), (mi, mj)
        first_is_a = (mi != i and i.endswith("L")) or (mi == i and j.endswith("L"))
        if not first_is_a:
            a, b = b, a
        if a in seen:
            continue
        seen.add(a)
        rows.append({"pre": a[0], "post": a[1], "x": edges.get(a, 0), "y": edges.get(b, 0),
                     "cluster": info[a[0]]["class"], "shared_pre": mi == i, "shared_post": mj == j,
                     "homologue_couple": info[a[0]]["class"] == info[a[1]]["class"],
                     "embryonic": info[a[0]]["embryonic"] and info[a[1]]["embryonic"]})
    t = pd.DataFrame(rows, columns=["pre", "post", "x", "y", "cluster", "shared_pre", "shared_post", "homologue_couple", "embryonic"])
    t["shared_cell"] = t["shared_pre"].astype(bool) | t["shared_post"].astype(bool)
    return t


def between_couples(edges_a, edges_b, info, cells):
    """One row per ordered cell pair among `cells` with a synapse in either animal."""
    cset = set(cells)
    keys = sorted({k for k in list(edges_a) + list(edges_b) if k[0] in cset and k[1] in cset})
    return pd.DataFrame([{"pre": i, "post": j, "x": edges_a.get((i, j), 0), "y": edges_b.get((i, j), 0),
                          "cluster": info[i]["class"]} for i, j in keys])


def raw_cv(t):
    """Mean coefficient of variation of synapse number between the two copies (the published raw measure)."""
    x, y = t["x"].values.astype(float), t["y"].values.astype(float)
    m = (x + y) / 2
    sd = np.abs(x - y) / np.sqrt(2)          # sample standard deviation of two values
    return float(np.mean(sd[m > 0] / m[m > 0]))
