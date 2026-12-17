"""Amendment 6. The three-day Platynereis larva: cells, left-right partners and couples.

Everything is keyed by skeleton number. No name is joined by position.

Files (digests checked against the manifests at every load):
  graph   data/raw/_scout-2026-11-30/platynereis-annotations/full_connectome_graph.gexf
  annot   data/raw/_scout-2026-11-30/platynereis-annotations/with_soma_all_annot.txt
  types   data/raw/_scout-2026-11-30/platynereis-annotations/neuronal_celltypes_table.csv
  sf1     data/raw/platynereis-veraszto2024/Supplementary_File1.csv

Rules, as AMENDMENT-6.md states them, with the points the plan left open fixed here.

  Cell type. The skeleton lists of neuronal_celltypes_table.csv. That file wraps long skeleton lists
    onto continuation lines that hold only digits and spaces. They are joined back to the row above.
    A skeleton listed under two types is left out. Types are keyed by their CATMAID annotation
    (celltypeN or celltype_non_neuronalN), because 27 names differ between this table and
    Supplementary File 1 while the annotations agree.
  Side. Exactly one of the annotations left_side and right_side. A cell with neither is a midline cell.
  Body segment. Exactly one of episphere, segment_0 to segment_3, pygidium.
  Partners. Per cell type and body segment, a group is used only if it holds exactly one left and one
    right cell. Groups are formed BEFORE any cell is dropped as immature or absent from the graph,
    so that dropping a cell can never turn a group of two on one side into a "pair". A pair is then
    left out if either cell is marked "immature neuron" or is not a node of the graph. A type that
    has a sided cell without a single segment annotation contributes no pair at all, because that
    cell could belong to any group.
  Left out by type. SN-YF5cil and pygPBunp (the plan writes SN_YF5cil; Supplementary File 1 spells it
    SN-YF5cil).
  Couples. The connection from cell i to cell j and the connection from i's partner to j's partner,
    both cells paired. The first copy is the one whose sending cell is the left member. The cluster
    is the sending cell's type. Because only paired cells enter, no couple has a cell in both copies
    (shared_cell is always False). Couples between the two cells of one pair (i to i' with i' to i)
    are kept, as stage A kept them, and flagged within_pair. Self-connections (i to i) are flagged
    autapse and left out of every analysis.
  G1. A type "carries an earlier reference" if its reference field in Supplementary File 1 is not
    empty and is not "this study". A couple is in G1 if its sending and receiving types both do.
  G2. A couple's connection "is listed among the main partners" if the Supplementary File 1 name of
    the receiving type is a token of the sending type's postsynaptic-partner field, or the name of
    the sending type is a token of the receiving type's presynaptic-partner field. Fields are split
    on white space. G2 keeps the couples NOT listed.
  Region. From the body segment of the first copy's two cells (partners share the segment by
    construction). Both in the episphere: "episphere". Both outside it (segment_0 to segment_3 or
    pygidium): "trunk". Otherwise "between".

structure() returns counts only. couples() returns the counts of the two copies and is used by the
test alone. A synthetic split function, if given, replaces every couple's split inside couples()
before the table is returned, so no caller ever sees a real split in synthetic mode.
"""
import collections
import csv
import functools
import hashlib
import pathlib
import re

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[2]
SCOUT = "data/raw/_scout-2026-11-30"
FILES = {
    "graph": f"{SCOUT}/platynereis-annotations/full_connectome_graph.gexf",
    "annot": f"{SCOUT}/platynereis-annotations/with_soma_all_annot.txt",
    "types": f"{SCOUT}/platynereis-annotations/neuronal_celltypes_table.csv",
    "sf1": "data/raw/platynereis-veraszto2024/Supplementary_File1.csv",
}
MANIFESTS = [f"{SCOUT}/MANIFEST.tsv", "data/raw/MANIFEST.tsv"]
EXCLUDED_TYPES = ("SN-YF5cil", "pygPBunp")
SEGMENTS = ("episphere", "segment_0", "segment_1", "segment_2", "segment_3", "pygidium")
TYPE_RE = re.compile(r"celltype(_non_neuronal)?\d+")
COLUMNS = ["pre", "post", "x", "y", "cluster", "cluster_name", "shared_cell", "within_pair", "autapse",
           "same_type", "g1", "g2_listed", "region"]


def verify_digests():
    want = {}
    for m in MANIFESTS:
        with open(ROOT / m) as f:
            for row in csv.reader(f, delimiter="\t"):
                if len(row) >= 4 and row[1].startswith("data/"):
                    want[row[1]] = row[3]
    out = {}
    for k, p in FILES.items():
        if p not in want:
            raise RuntimeError(f"{p} is not in a manifest")
        d = hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
        if d != want[p]:
            raise RuntimeError(f"digest of {p} does not match its manifest")
        out[p] = d
    return out


def read_graph():
    s = (ROOT / FILES["graph"]).read_text()
    nodes = set(re.findall(r'<node id="(\d+)"', s))
    edges, dup = {}, 0
    for a, b, w in re.findall(r'<edge id="\d+" source="(\d+)" target="(\d+)" weight="([\d.]+)"', s):
        wf = float(w)
        if wf != int(wf):
            raise RuntimeError("a graph weight is not a whole number")
        if (a, b) in edges:
            dup += 1
        edges[(a, b)] = edges.get((a, b), 0) + int(wf)
    if s.count("<edge ") != len(re.findall(r'<edge id="\d+" source="\d+" target="\d+" weight="[\d.]+"', s)):
        raise RuntimeError("some graph edges could not be read")
    return nodes, edges, dup


def read_annotations():
    a = collections.defaultdict(set)
    with open(ROOT / FILES["annot"]) as f:
        r = csv.reader(f, delimiter="\t")
        next(r)
        for row in r:
            if len(row) >= 3:
                a[row[1]].add(row[2])
    return a


def read_types():
    """Type annotation -> (name, listed number of cells, skeletons). Joins wrapped skeleton lists."""
    lines, header = [], None
    with open(ROOT / FILES["types"]) as f:
        for line in f:
            line = line.rstrip("\n")
            if header is None:
                header = line
                continue
            if re.fullmatch(r"[\d ]+", line) and lines:
                lines[-1] = lines[-1].rstrip(" ") + " " + line.strip()
            elif line:
                lines.append(line)
    out = {}
    for r in csv.reader(lines):
        if len(r) != 11:
            raise RuntimeError("a row of the type table has the wrong number of fields")
        sk = r[10].split()
        if int(r[1]) != len(sk):
            raise RuntimeError(f"type {r[2]} lists {len(sk)} skeletons for {r[1]} cells")
        out[r[2]] = (r[0], int(r[1]), sk)
    return out


def read_sf1():
    t = pd.read_csv(ROOT / FILES["sf1"])
    t = t.set_index("CATMAID annotation")
    return t


def _type_flags(types, sf1):
    earlier, name = {}, {}
    post_p, pre_p = {}, {}
    for ann in types:
        if ann in sf1.index:
            row = sf1.loc[ann]
            ref = "" if pd.isna(row["reference"]) else str(row["reference"]).strip()
            earlier[ann] = bool(ref) and ref != "this study"
            name[ann] = row["name of cell type"]
            post_p[ann] = set(str(row["postsynaptic partners (<10 synapses)"]).split()) if not pd.isna(row["postsynaptic partners (<10 synapses)"]) else set()
            pre_p[ann] = set(str(row["presynaptic partners (<10 synapses)"]).split()) if not pd.isna(row["presynaptic partners (<10 synapses)"]) else set()
        else:
            earlier[ann], name[ann], post_p[ann], pre_p[ann] = False, None, set(), set()
    return earlier, name, post_p, pre_p


@functools.lru_cache(maxsize=1)
def partners():
    """Clean left-right partners. Returns (mate, info, counts of cells left out by each rule, ...).

    Read once per process (digests checked on that read). Callers must not change what it returns."""
    digests = verify_digests()
    nodes, edges, dup = read_graph()
    ann = read_annotations()
    types = read_types()
    sf1 = read_sf1()
    left_out = collections.Counter()

    excluded_ann = {a for a, (nm, _, _) in types.items() if a in sf1.index and sf1.loc[a, "name of cell type"] in EXCLUDED_TYPES}
    found_excluded = sorted(sf1.loc[list(excluded_ann), "name of cell type"]) if excluded_ann else []
    member = collections.defaultdict(list)
    for a, (_, _, sk) in types.items():
        for s in sk:
            member[s].append(a)
    cell_type = {}
    for s, a in member.items():
        if len(a) > 1:
            left_out["listed under two types"] += 1
        elif a[0] in excluded_ann:
            left_out["type SN-YF5cil or pygPBunp"] += 1
        else:
            cell_type[s] = a[0]
    disagree = sum(1 for s, a in cell_type.items() if any(TYPE_RE.fullmatch(x) for x in ann.get(s, ())) and a not in ann.get(s, ()))

    def side(s):
        a = ann.get(s, set())
        l, r = "left_side" in a, "right_side" in a
        return "L" if l and not r else "R" if r and not l else ("both" if l and r else None)

    def segment(s):
        g = [x for x in ann.get(s, ()) if x in SEGMENTS]
        return g[0] if len(g) == 1 else None

    groups = collections.defaultdict(lambda: {"L": [], "R": []})
    bad_types = set()
    for s, a in cell_type.items():
        sd, sg = side(s), segment(s)
        if sd is None:
            left_out["midline (no side)"] += 1
            continue
        if sd == "both":
            left_out["marked both sides"] += 1
            bad_types.add(a)
            continue
        if sg is None:
            left_out["sided but no single segment"] += 1
            bad_types.add(a)
            continue
        groups[(a, sg)][sd].append(s)

    mate, info = {}, {}
    for (a, sg), g in sorted(groups.items()):
        n_cells = len(g["L"]) + len(g["R"])
        if a in bad_types:
            left_out["type with a cell of unclear side or segment"] += n_cells
            continue
        if len(g["L"]) != 1 or len(g["R"]) != 1:
            left_out["group without exactly one cell on each side"] += n_cells
            continue
        l, r = g["L"][0], g["R"][0]
        imm = [c for c in (l, r) if "immature neuron" in ann.get(c, ())]
        out = [c for c in (l, r) if c not in nodes]
        if imm:
            left_out["pair with an immature neuron"] += 2
            continue
        if out:
            left_out["pair with a cell not in the graph"] += 2
            continue
        mate[l], mate[r] = r, l
        for c, sd in ((l, "L"), (r, "R")):
            info[c] = {"type": a, "type_name": types[a][0], "side": sd, "segment": sg}
    meta = {"digests": digests, "graph_nodes": len(nodes), "graph_edges": len(edges), "graph_duplicate_edges": dup,
            "graph_synapses": int(sum(edges.values())), "typed_cells": len(member), "types": len(types),
            "excluded_types_found": found_excluded,
            "typed_cells_whose_table_type_differs_from_their_annotation": int(disagree)}
    return mate, info, dict(left_out), meta, edges, types, sf1


def _couple_rows(mate, info, edges, types, sf1):
    """Couple keys and totals, never the split. Returns rows and the two edge keys of each couple."""
    earlier, name, post_p, pre_p = _type_flags(types, sf1)
    rows, seen = [], set()
    for (i, j) in sorted(edges):
        if i not in mate or j not in mate:
            continue
        a, b = (i, j), (mate[i], mate[j])
        if info[a[0]]["side"] != "L":
            a, b = b, a
        if a in seen:
            continue
        seen.add(a)
        ti, tj = info[a[0]]["type"], info[a[1]]["type"]
        si, sj = info[a[0]]["segment"], info[a[1]]["segment"]
        region = "episphere" if si == sj == "episphere" else "trunk" if "episphere" not in (si, sj) else "between"
        listed = (name[tj] is not None and name[tj] in post_p[ti]) or (name[ti] is not None and name[ti] in pre_p[tj])
        rows.append({"pre": a[0], "post": a[1], "n": edges.get(a, 0) + edges.get(b, 0), "cluster": ti,
                     "cluster_name": info[a[0]]["type_name"], "shared_cell": False,
                     "within_pair": a[1] == mate[a[0]], "autapse": a[0] == a[1], "same_type": ti == tj,
                     "g1": earlier[ti] and earlier[tj], "g2_listed": bool(listed), "region": region,
                     "_a": a, "_b": b})
    return rows


def structure():
    """Counts only. Never returns a count of one copy."""
    mate, info, left_out, meta, edges, types, sf1 = partners()
    rows = _couple_rows(mate, info, edges, types, sf1)
    t = pd.DataFrame(rows)
    main = t[~t["shared_cell"] & ~t["autapse"]]
    n2 = main[main["n"] >= 2]
    return {"pairs": len(mate) // 2, "cells_in_pairs": len(mate),
            "pairs_by_region": dict(collections.Counter(info[c]["segment"] for c in mate if info[c]["side"] == "L")),
            "couples_n_ge_1": int((main["n"] >= 1).sum()), "couples_n_ge_2": int(len(n2)),
            "couples_n_ge_5": int((main["n"] >= 5).sum()), "synapses_in_couples_n_ge_2": int(n2["n"].sum()),
            "clusters_n_ge_2": int(n2["cluster"].nunique()),
            "couples_n_ge_2_within_pair": int(n2["within_pair"].sum()),
            "autapse_couples_n_ge_2_left_out": int(((t["autapse"]) & (t["n"] >= 2)).sum()),
            "couples_n_ge_2_g1": int(n2["g1"].sum()), "couples_n_ge_2_not_g2_listed": int((~n2["g2_listed"]).sum()),
            "couples_n_ge_2_g2_listed": int(n2["g2_listed"].sum()),
            "couples_n_ge_2_by_region": {k: int(v) for k, v in n2["region"].value_counts().items()},
            "couples_n_ge_2_total_2_to_4": int((n2["n"] <= 4).sum()), "couples_n_ge_2_total_5_up": int((n2["n"] >= 5).sum()),
            "types_with_a_pair": int(len({info[c]["type"] for c in mate})),
            "types_with_a_pair_carrying_earlier_reference": int(len({info[c]["type"] for c in mate if _type_flags(types, sf1)[0][info[c]["type"]]})),
            "cells_left_out": left_out, "meta": meta}


def couple_edges(min_total=2):
    """Edge keys of the couples, with the couple total. For the count-unit gate. No split."""
    mate, info, _, _, edges, types, sf1 = partners()
    rows = _couple_rows(mate, info, edges, types, sf1)
    return [(r["_a"], r["_b"], r["n"], edges) for r in rows if not r["autapse"] and r["n"] >= min_total]


def couples(synthetic=None, rng=None):
    """The couple table with x and y. With `synthetic`, a function (n, rng) -> x, every split is
    replaced inside this function before the table is returned."""
    mate, info, left_out, meta, edges, types, sf1 = partners()
    rows = _couple_rows(mate, info, edges, types, sf1)
    x = np.array([edges.get(r["_a"], 0) for r in rows], dtype=int)
    y = np.array([edges.get(r["_b"], 0) for r in rows], dtype=int)
    n = x + y
    if synthetic is not None:
        x = np.asarray(synthetic(n, rng), dtype=int)
        if np.any(x < 0) or np.any(x > n):
            raise RuntimeError("a synthetic split falls outside 0 to n")
        y = n - x
    t = pd.DataFrame([{k: v for k, v in r.items() if not k.startswith("_") and k != "n"} for r in rows])
    t["x"], t["y"] = x, y
    t = t[COLUMNS]
    return t, {"cells_left_out": left_out, "meta": meta, "pairs": len(mate) // 2}
