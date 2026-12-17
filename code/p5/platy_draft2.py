"""Amendment 6, draft 2. The three-day Platynereis larva: cells, left-right partners and couples.

Draft 1 of this file is kept as platy_draft1.py. Draft 2 follows REVIEW-amendment-6.md.

Everything is keyed by skeleton number. No name is joined by position.

Files (digests checked against the manifests at every load):
  graph    data/raw/_scout-2026-11-30/platynereis-annotations/full_connectome_graph.gexf
  annot    data/raw/_scout-2026-11-30/platynereis-annotations/with_soma_all_annot.txt
  types    data/raw/_scout-2026-11-30/platynereis-annotations/neuronal_celltypes_table.csv
  sf1      data/raw/platynereis-veraszto2024/Supplementary_File1.csv
  records  data/raw/_scout-2026-11-30/platynereis-catmaid-connectors/skeleton_<n>.json, one per paired
           cell, the per-synapse records of the authors' public CATMAID (project 11), each checked
           against MANIFEST-catmaid.tsv in that folder. The loader never goes to the network.

Rules.

  Cell type. The skeleton lists of neuronal_celltypes_table.csv. That file wraps long skeleton lists
    onto continuation lines that hold only digits and spaces. They are joined back to the row above.
    Types are keyed by their CATMAID annotation, because 27 names differ between this table and
    Supplementary File 1 while the annotations agree.
  Removed before grouping. A skeleton listed under two types (two cells, neither in a type and
    segment that forms a pair). The types SN-YF5cil and pygPBunp. Midline cells (no side), which are
    not candidates for a left or right counterpart. So a type with one left, one right and one midline
    cell in a segment gives a pair.
  Side. Exactly one of left_side and right_side. Body segment. Exactly one of episphere, segment_0 to
    segment_3, pygidium.
  Partners. Per cell type and body segment, a group is used only if it holds exactly one left and one
    right cell. Groups are formed before any cell is dropped as immature, so dropping an immature cell
    cannot turn a group of two on one side into a pair. A pair is left out if either cell is marked
    "immature neuron". A type that has a sided cell without a single segment annotation gives no pair.
  Non-neuronal pairs. Muscles, glands and glia that pair by the same rule are kept. They only receive.
  Pairs with a cell absent from the published graph (review, fault 3). Kept. The graph left out cells
    with fewer than three synapses and cells outside its largest connected part, which selects pairs
    whose two cells are alike. For every couple that involves such a pair, both copies are counted
    from the per-synapse records of the four cells involved. If a record is missing for one of them,
    the couple falls back to zero-fill (a cell absent from the graph counts as zero, the others as in
    the graph), which errs against regularity. Two sets result. The main set holds couples whose two
    pairs are both wholly in the graph, counted from the graph. The full set adds every couple that
    involves a pair with a cell absent from the graph. How many of these pairs have one cell absent
    and how many have both is a comparison of the two sides, so absent_breakdown() is called only by
    the real test.
  Couples. The connection from cell i to cell j and the connection from i's partner to j's partner,
    both cells paired. The first copy is the one whose sending cell is the left member. The cluster is
    the sending cell's type. The receiving cell's type is kept for the second interval. No couple has a
    cell in both copies. Couples between the two cells of one pair are kept and flagged within_pair.
    Self-connections are flagged autapse and left out of every analysis. "Same side" couples connect
    cells on one side (left to left against right to right). "Cross" couples connect the two sides.
  published_earlier (was G1). Both types carry a Supplementary File 1 reference that is not empty and
    is not "this study". Every such reference is from the same laboratory and the same reconstruction.
  g2_listed. The receiving type's Supplementary File 1 name is a token of the sending type's
    postsynaptic-partner field, or the sending type's name is a token of the receiving type's
    presynaptic-partner field. These fields hold the type-level partners of about ten synapses or
    more in the final connectome.
  named_left_out. Either type is in NAMED_LEFT_OUT, the list fixed under fault 1 of the review.
  Region. Both cells of the first copy in the episphere, "episphere". Both outside it, "trunk".
    Otherwise "between".

A synthetic function, if given, replaces the counts of every couple inside couples() before the table
is returned. It is called as synthetic(n, rng, ctx), where n holds the couple totals and ctx the cells
of every couple, and returns x (then y = n - x) or the pair (x, y).
"""
import collections
import csv
import functools
import hashlib
import json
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
RECORDS = f"{SCOUT}/platynereis-catmaid-connectors"
EXCLUDED_TYPES = ("SN-YF5cil", "pygPBunp")
SEGMENTS = ("episphere", "segment_0", "segment_1", "segment_2", "segment_3", "pygidium")
TYPE_RE = re.compile(r"celltype(_non_neuronal)?\d+")

# Fault 1 of the review. Types left out of the named sensitivity set, by CATMAID annotation, with the
# name of the type table. A fixed list, written before any split is seen.
NAMED_LEFT_OUT = {
    # named after an input partner
    "celltype149": "INsplitBronto", "celltype74": "INsplitCRATO", "celltype79": "INsplitPB",
    "celltype78": "INsplitPBant", "celltype77": "INsplitPB-RF/Ya", "celltype160": "INlasso-postSN",
    "celltype4": "INpreSer", "celltype154": "INpreLadder", "celltype192": "INUturnMB",
    "celltype194": "INMBdesc3", "celltype185": "INMBdescFMRF", "celltype150": "INleucoPU",
    "celltype70": "INchaeMech", "celltype177": "INcommdescFVa",
    # families of look-alike types
    "celltype157": "INsplitVent",
    "celltype85": "MN1", "celltype86": "MN2", "celltype84": "MN3",
    "celltype103": "SN-DLSO1.0", "celltype172": "SN-DLSO1.1NP", "celltype28": "SN-DLSO1.2",
    "celltype30": "SN-DLSO1.2-1", "celltype40": "SN-DLSO3-PDF",
    "celltype76": "INbiax", "celltype109": "INbiaxH", "celltype180": "INbiaxHmid",
    "celltype144": "INUturn",
    "celltype62": "MNspider-post", "celltype61": "MNspiderATO-ant",
    "celltype156": "MNacic", "celltype69": "MNacicX",
}
COLUMNS = ["pre", "post", "x", "y", "cluster", "cluster_name", "post_type", "orientation", "in_main",
           "count_source", "shared_cell", "within_pair", "autapse", "same_type", "published_earlier",
           "g2_listed", "named_left_out", "region"]


def _manifest(paths):
    want = {}
    for m in paths:
        f = ROOT / m
        if not f.exists():
            continue
        with open(f) as fh:
            for row in csv.reader(fh, delimiter="\t"):
                if len(row) >= 4 and row[1].startswith("data/"):
                    want[row[1]] = row[3]
    return want


def verify_digests():
    want = _manifest(MANIFESTS)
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
    found = re.findall(r'<edge id="\d+" source="(\d+)" target="(\d+)" weight="([\d.]+)"', s)
    if s.count("<edge ") != len(found):
        raise RuntimeError("some graph edges could not be read")
    for a, b, w in found:
        wf = float(w)
        if wf != int(wf):
            raise RuntimeError("a graph weight is not a whole number")
        if (a, b) in edges:
            dup += 1
        edges[(a, b)] = edges.get((a, b), 0) + int(wf)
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
    return pd.read_csv(ROOT / FILES["sf1"]).set_index("CATMAID annotation")


def _type_flags(types, sf1):
    earlier, name, post_p, pre_p, cls = {}, {}, {}, {}, {}
    for ann in types:
        if ann in sf1.index:
            row = sf1.loc[ann]
            ref = "" if pd.isna(row["reference"]) else str(row["reference"]).strip()
            earlier[ann] = bool(ref) and ref != "this study"
            name[ann] = row["name of cell type"]
            pp, qq = row["postsynaptic partners (<10 synapses)"], row["presynaptic partners (<10 synapses)"]
            post_p[ann] = set(str(pp).split()) if not pd.isna(pp) else set()
            pre_p[ann] = set(str(qq).split()) if not pd.isna(qq) else set()
            c = row["Sensory/inter/motor neuron"]
            cls[ann] = "other" if pd.isna(c) else str(c)
        else:
            earlier[ann], name[ann], post_p[ann], pre_p[ann], cls[ann] = False, None, set(), set(), "other"
    return earlier, name, post_p, pre_p, cls


@functools.lru_cache(maxsize=1)
def partners():
    """Clean left-right partners, all kept whether or not both cells are in the graph.

    Read once per process. Callers must not change what it returns."""
    digests = verify_digests()
    nodes, edges, dup = read_graph()
    ann = read_annotations()
    types = read_types()
    sf1 = read_sf1()
    missing = [a for a in NAMED_LEFT_OUT if a not in types]
    if missing:
        raise RuntimeError(f"named types not in the type table: {missing}")
    left_out = collections.Counter()
    excluded_ann = {a for a in types if a in sf1.index and sf1.loc[a, "name of cell type"] in EXCLUDED_TYPES}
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

    mate, info, absent_pairs = {}, {}, set()
    for (a, sg), g in sorted(groups.items()):
        n_cells = len(g["L"]) + len(g["R"])
        if a in bad_types:
            left_out["type with a cell of unclear side or segment"] += n_cells
            continue
        if len(g["L"]) != 1 or len(g["R"]) != 1:
            left_out["group without exactly one cell on each side"] += n_cells
            continue
        l, r = g["L"][0], g["R"][0]
        if any("immature neuron" in ann.get(c, ()) for c in (l, r)):
            left_out["pair with an immature neuron"] += 2
            continue
        mate[l], mate[r] = r, l
        for c, sd in ((l, "L"), (r, "R")):
            info[c] = {"type": a, "type_name": types[a][0], "side": sd, "segment": sg}
        if l not in nodes or r not in nodes:
            absent_pairs.add(l)
    meta = {"digests": digests, "graph_nodes": len(nodes), "graph_edges": len(edges), "graph_duplicate_edges": dup,
            "graph_synapses": int(sum(edges.values())), "typed_cells": len(member), "types": len(types)}
    return mate, info, dict(left_out), meta, edges, types, sf1, frozenset(absent_pairs), frozenset(nodes)


def pair_of(c, mate, info):
    return c if info[c]["side"] == "L" else mate[c]


@functools.lru_cache(maxsize=1)
def read_records():
    """Per-synapse records of the paired cells. Returns (pre, post, have), where pre[connector] and
    post[connector] are sets of skeletons and `have` the skeletons with a record checked against its
    manifest line. Missing files are simply not in `have`."""
    mate = partners()[0]
    want = _manifest([f"{RECORDS}/MANIFEST-catmaid.tsv"])
    pre, post, have, bad = collections.defaultdict(set), collections.defaultdict(set), set(), []
    for s in sorted(mate, key=int):
        p = f"{RECORDS}/skeleton_{s}.json"
        f = ROOT / p
        if not f.exists():
            continue
        body = f.read_bytes()
        if p not in want or hashlib.sha256(body).hexdigest() != want[p]:
            bad.append(s)
            continue
        d = json.loads(body)
        for c in d[1]:
            cid, rel = c[1], c[2]
            if rel == 0:
                pre[cid].add(s)
            elif rel == 1:
                post[cid].add(s)
        have.add(s)
    if bad:
        raise RuntimeError(f"records that do not match their manifest: {bad[:5]}")
    return dict(pre), dict(post), frozenset(have)


@functools.lru_cache(maxsize=1)
def record_edges():
    pre, post, have = read_records()
    e = collections.Counter()
    for cid, ps in pre.items():
        for a in ps:
            for b in post.get(cid, ()):
                e[(a, b)] += 1
    return dict(e), have


def _rows(all_couples=False):
    """Couple keys, totals and flags. Never a split.

    With all_couples, every ordered couple among paired cells is listed, with a total of zero where
    neither copy has a synapse. The analyses use totals of two or more, so this changes nothing in
    them. It is used only by the rehearsal modes that move synapses onto couples that have none."""
    mate, info, _, _, edges, types, sf1, absent, nodes = partners()
    earlier, name, post_p, pre_p, _ = _type_flags(types, sf1)
    redges, have = record_edges()
    affected = lambda c: pair_of(c, mate, info) in absent  # noqa: E731
    keys = {k for k in edges if k[0] in mate and k[1] in mate}
    keys |= {k for k in redges if k[0] in mate and k[1] in mate and (affected(k[0]) or affected(k[1]))}
    if all_couples:
        keys = {(i, j) for i in mate for j in mate}
    rows, seen = [], set()
    for (i, j) in sorted(keys):
        a, b = (i, j), (mate[i], mate[j])
        if info[a[0]]["side"] != "L":
            a, b = b, a
        if a in seen:
            continue
        seen.add(a)
        main = not (affected(a[0]) or affected(a[1]))
        cells = {a[0], a[1], b[0], b[1]}
        if main:
            src, ca, cb = "graph", edges.get(a, 0), edges.get(b, 0)
        elif cells <= have:
            src, ca, cb = "records", redges.get(a, 0), redges.get(b, 0)
        else:
            src = "zero-fill"
            ca = edges.get(a, 0) if a[0] in nodes and a[1] in nodes else 0
            cb = edges.get(b, 0) if b[0] in nodes and b[1] in nodes else 0
        ti, tj = info[a[0]]["type"], info[a[1]]["type"]
        si, sj = info[a[0]]["segment"], info[a[1]]["segment"]
        region = "episphere" if si == sj == "episphere" else "trunk" if "episphere" not in (si, sj) else "between"
        listed = (name[tj] is not None and name[tj] in post_p[ti]) or (name[ti] is not None and name[ti] in pre_p[tj])
        rows.append({"pre": a[0], "post": a[1], "pre2": b[0], "post2": b[1], "n": ca + cb, "_x": ca, "_y": cb,
                     "cluster": ti, "cluster_name": info[a[0]]["type_name"], "post_type": tj,
                     "orientation": "same side" if info[a[1]]["side"] == "L" else "cross",
                     "in_main": main, "count_source": src, "shared_cell": False,
                     "within_pair": a[1] == mate[a[0]], "autapse": a[0] == a[1], "same_type": ti == tj,
                     "published_earlier": earlier[ti] and earlier[tj], "g2_listed": bool(listed),
                     "named_left_out": ti in NAMED_LEFT_OUT or tj in NAMED_LEFT_OUT, "region": region})
    return rows


def _context(rows):
    mate, info, _, _, _, types, sf1, absent, _ = partners()
    cls = _type_flags(types, sf1)[4]
    lefts = sorted([c for c in mate if info[c]["side"] == "L"], key=int)
    return {"pre": np.array([r["pre"] for r in rows]), "post": np.array([r["post"] for r in rows]),
            "pre2": np.array([r["pre2"] for r in rows]), "post2": np.array([r["post2"] for r in rows]),
            "orientation": np.array([r["orientation"] for r in rows]),
            "lefts": lefts, "mate": dict(mate),
            "pair_class": {c: cls[info[c]["type"]] for c in lefts},
            "pair_segment": {c: info[c]["segment"] for c in lefts}}


def structure():
    """Counts only. Never returns a count of one copy."""
    mate, info, left_out, meta, _, types, sf1, absent, _ = partners()
    _, have = record_edges()
    t = pd.DataFrame(_rows())
    t = t[~t["autapse"]]
    out = {"pairs": len(mate) // 2, "pairs_wholly_in_graph": len(mate) // 2 - len(absent),
           "pairs_with_a_cell_absent_from_graph": len(absent),
           "paired_cells_with_records": len(have & set(mate)), "paired_cells": len(mate),
           "non_neuronal_pairs": int(sum(1 for c in mate if info[c]["side"] == "L" and info[c]["type"].startswith("celltype_non_neuronal"))),
           "cells_left_out": left_out, "meta": meta, "sets": {}}
    for nm, u in (("main", t[t["in_main"]]), ("full", t)):
        n2 = u[u["n"] >= 2]
        out["sets"][nm] = {
            "couples_n_ge_1": int((u["n"] >= 1).sum()), "couples_n_ge_2": int(len(n2)), "couples_n_ge_5": int((u["n"] >= 5).sum()),
            "synapses_in_couples_n_ge_2": int(n2["n"].sum()), "sender_clusters_n_ge_2": int(n2["cluster"].nunique()),
            "receiver_clusters_n_ge_2": int(n2["post_type"].nunique()),
            "within_pair_n_ge_2": int(n2["within_pair"].sum()), "same_side_n_ge_2": int((n2["orientation"] == "same side").sum()),
            "cross_n_ge_2": int((n2["orientation"] == "cross").sum()),
            "published_earlier_n_ge_2": int(n2["published_earlier"].sum()), "g2_listed_n_ge_2": int(n2["g2_listed"].sum()),
            "named_set_n_ge_2": int((~n2["named_left_out"]).sum()),
            "by_region_n_ge_2": {k: int(v) for k, v in n2["region"].value_counts().items()},
            "total_2_to_4": int((n2["n"] <= 4).sum()), "total_5_up": int((n2["n"] >= 5).sum()),
            "count_source": {k: int(v) for k, v in u["count_source"].value_counts().items()}}
    return out


def absent_breakdown():
    """For the real test only. How many pairs with a cell absent from the graph have one cell absent,
    and how many have both. This compares the two sides, so it is never called before the test."""
    mate, info, _, _, _, _, _, absent, nodes = partners()
    one = sum(1 for l in absent if (l in nodes) != (mate[l] in nodes))
    return {"pairs_with_a_cell_absent_from_graph": len(absent), "one_cell_absent": one, "both_cells_absent": len(absent) - one}


def couple_edges(min_total=2):
    """Edge keys of the main-set couples, with the couple total. For the count-unit gate. No split."""
    rows = [r for r in _rows() if r["in_main"] and not r["autapse"] and r["n"] >= min_total]
    edges = partners()[4]
    return [((r["pre"], r["post"]), (r["pre2"], r["post2"]), r["n"], edges) for r in rows]


def couples(synthetic=None, rng=None, all_couples=False):
    """The couple table with x and y (both sets, flag in_main). With `synthetic`, every couple's counts
    are replaced inside this function before the table is returned."""
    mate, info, left_out, meta, *_ = partners()
    if all_couples and synthetic is None:
        raise RuntimeError("all_couples is for the rehearsal only")
    rows = _rows(all_couples)
    x = np.array([r["_x"] for r in rows], dtype=int)
    y = np.array([r["_y"] for r in rows], dtype=int)
    n = x + y
    if synthetic is not None:
        out = synthetic(n, rng, _context(rows))
        if isinstance(out, tuple):
            x, y = (np.asarray(v, dtype=int) for v in out)
        else:
            x = np.asarray(out, dtype=int)
            if np.any(x < 0) or np.any(x > n):
                raise RuntimeError("a synthetic split falls outside 0 to n")
            y = n - x
        if np.any(x < 0) or np.any(y < 0):
            raise RuntimeError("a synthetic count is negative")
    t = pd.DataFrame([{k: v for k, v in r.items() if not k.startswith("_") and k not in ("n", "pre2", "post2")} for r in rows])
    t["x"], t["y"] = x, y
    t = t[COLUMNS]
    return t, {"cells_left_out": left_out, "meta": meta, "pairs": len(mate) // 2}
