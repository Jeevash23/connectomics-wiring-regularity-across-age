"""Loaders of C5. Each returns synapse counts per ordered cell pair, or a table of couples.

Nematodes. Cells are the neurons whose names map to a neuron class of the C. elegans nerve ring table
of Witvliet et al. 2021 (`_neurons.csv`). Chemical synapses only. Left-right partners by name.

The newborn core. A connection is "in the newborn" if it has at least one synapse on either copy in
Witvliet Dataset 1 (birth), matched by cell names. It is "on both sides in the newborn" if both
copies have a synapse there. The newborn animal is never a test animal.
"""
import pathlib

import pandas as pd

from . import worm as W

ROOT = pathlib.Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw"
NEURON_TABLE = RAW / "witvliet2021/_neurons.csv"
SOURCES = {"White et al. 1986": ["n2u_adult", "jsh_L4"], "Cook et al. 2025": ["pristionchus_s14_adult", "pristionchus_s15_adult"],
           "Yim et al. 2024": ["dauer"]}


def _info(names):
    return W.neuron_info(NEURON_TABLE, names)


def edges_witvliet(k):
    return W.edges_from_synapse_list(RAW / "witvliet2021/synapse_list.csv", f"Dataset{k}")


def edges_white(which):
    """which: 'n2u' (adult) or 'jsh' (L4). White et al. 1986 scoring as held by NemaNode."""
    return W.edges_from_nemanode(RAW / f"nemanode/white_1986_{which}.json")


def edges_pristionchus(series, column="count"):
    """series: 's14' or 's15'. Chemical synapses inside the authors' nerve ring region of interest.

    The authors name the part of a cell inside the region of interest NAME_roi. Only rows with both
    names of that form are used, which is the region the authors analyse and that both series cover.
    column 'count' is the number of synapses. 'sum' is their summed weight in sections.
    """
    t = pd.read_csv(RAW / f"pristionchus-cook2025/{series}_syn_edges_05_24_24.csv")
    t = t[t["Synapse_Type"].isin(["c", "C"])]
    t = t[t["Source"].str.endswith("_roi") & t["Target"].str.endswith("_roi")]
    out = {}
    for a, b, k in zip(t["Source"].str[:-4], t["Target"].str[:-4], t[column]):
        if a != b:
            out[(a, b)] = out.get((a, b), 0) + int(round(k))
    return out


def _yim_names():
    t = pd.read_csv(RAW / "dauer-yim2024/230724_neurontype_revised.csv")
    return dict(zip(t["Common_id"].astype(int), t["Neuron"].astype(str)))


def edges_yim_sheet(sheet):
    """One sheet of the dauer paper's synapse list. One row is one synapse site and one partner."""
    names = _yim_names()
    t = pd.read_excel(RAW / "dauer-yim2024/total_synapses_expanded_new.xlsx", sheet_name=sheet, usecols=["pre", "post"])
    t = t.dropna()
    t["a"] = t["pre"].astype(int).map(names)
    t["b"] = t["post"].astype(int).map(names)
    t = t.dropna(subset=["a", "b"])
    t = t[t["a"] != t["b"]]
    return {k: int(v) for k, v in t.groupby(["a", "b"]).size().items()}


def edges_dauer():
    return edges_yim_sheet("dauer_221021")


TEST_ANIMALS = {"n2u_adult": lambda: edges_white("n2u"), "jsh_L4": lambda: edges_white("jsh"),
                "pristionchus_s14_adult": lambda: edges_pristionchus("s14"), "pristionchus_s15_adult": lambda: edges_pristionchus("s15"),
                "dauer": edges_dauer}


def newborn_core(reference=1):
    """Couple keys and ordered pairs that exist in the reference newborn animal (Witvliet Dataset 1 unless stated)."""
    e = edges_witvliet(reference)
    info = _info({c for k in e for c in k})
    t = W.left_right_couples(e, info)
    any_side = set(zip(t["pre"], t["post"]))
    both = set(zip(t.loc[(t["x"] >= 1) & (t["y"] >= 1), "pre"], t.loc[(t["x"] >= 1) & (t["y"] >= 1), "post"]))
    ordered = {k for k in e if k[0] in info and k[1] in info}
    return {"any_side": any_side, "both_sides": both, "ordered_pairs": ordered}


def left_right_table(edges, core):
    """Couples of one animal with the flags the analyses use."""
    info = _info({c for k in edges for c in k})
    t = W.left_right_couples(edges, info)
    key = list(zip(t["pre"], t["post"]))
    t["core"] = [k in core["any_side"] for k in key]
    t["core_both"] = [k in core["both_sides"] for k in key]
    return t


def between_table(edges_a, edges_b, core):
    """Two animals as the two copies, over the neurons present in both."""
    info = _info({c for k in list(edges_a) + list(edges_b) for c in k})
    in_a = {c for k in edges_a for c in k if c in info}
    in_b = {c for k in edges_b for c in k if c in info}
    t = W.between_couples(edges_a, edges_b, info, sorted(in_a & in_b))
    t["core"] = [k in core["ordered_pairs"] for k in zip(t["pre"], t["post"])]
    return t
