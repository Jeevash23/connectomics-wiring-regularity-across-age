"""Amendment 6, draft 2. The gates before any left and right comparison in the Platynereis larva.

Draft 1 is kept as p_gates_draft1.py, and its output as results/platynereis/gates.json.

  python -I code/p_gates.py        writes results/platynereis/v2/gates.json (refuses to overwrite)

Step 0. Records. The per-synapse records of every paired cell are read from the authors' public
CATMAID (project 11, anonymous GET only, at most two requests a second, a generic client name) into
data/raw/_scout-2026-11-30/platynereis-catmaid-connectors/, one file per cell with a manifest line.
Files already there are not fetched again. A cell the site does not know (HTTP 404) is logged and left
without a record, so its couples fall back to zero-fill. Any other refusal stops the fetching at once.
The loader uses these records for every couple that involves a pair with a cell absent from the
published graph (review, fault 3).

(a) Structure. At least 100 pairs wholly in the graph and at least 200 couples of two or more synapses
in the main set. The full set is counted beside it.

(b) The unit of the count, unchanged from draft 1. The 100 main-set couples with the largest totals
(both copies counted, ties broken by the skeleton numbers of the first copy) give 200 edges. A marker is
one connector whose presynaptic skeleton is the edge's sending cell and whose postsynaptic skeleton is
its receiving cell. Sections are z / 40 nm. "Nearly the same place" is within 500 nm in the plane. The
statistic is the share of markers that have another marker of the same edge one section away within
that radius, pooled over all markers. The gate fails if it is above one quarter. All edges are pooled
and nothing compares the two copies of a couple. Added in draft 2 as description only (review, fault
9). The same share at one or two sections. The smallest couple total among the 200 edges.

(c) Description only. How often the records give the same count as the graph, over every main-set edge
whose two cells both have a record, pooled. This supports reading the records for the full set.
"""
import hashlib
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from p5 import platy as P  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "results/platynereis/v2/gates.json"
CACHE = ROOT / "data/raw/_scout-2026-11-30/platynereis-catmaid-connectors"
BASE = "https://catmaid.jekelylab.ex.ac.uk/11/skeletons/{}/compact-detail?with_connectors=true"
AGENT = "generic-research-client"
SECTION_NM, RADIUS_NM, THRESHOLD = 40.0, 500.0, 0.25
N_COUPLES = 100
PAUSE = 0.6                                 # seconds between requests, under two a second


class Refused(Exception):
    pass


class Unknown(Exception):
    pass


def fetch(skid, log):
    f = CACHE / f"skeleton_{skid}.json"
    if f.exists():
        return json.loads(f.read_text())
    url = BASE.format(skid)
    req = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            body = r.read()
            status = r.status
    except urllib.error.HTTPError as e:
        time.sleep(PAUSE)
        if e.code == 404:
            raise Unknown(f"HTTP 404 for skeleton {skid}")
        raise Refused(f"HTTP {e.code} for skeleton {skid}")
    except urllib.error.URLError as e:
        raise Refused(f"no connection: {e.reason}")
    try:
        d = json.loads(body)
    except ValueError:
        raise Refused(f"skeleton {skid}: the answer was not JSON (status {status})")
    if not isinstance(d, list) or len(d) < 2 or not isinstance(d[1], list):
        raise Refused(f"skeleton {skid}: unexpected answer {str(d)[:120]}")
    f.write_bytes(body)
    log.write(f"{time.strftime('%Y-%m-%d')}\t{f.relative_to(ROOT)}\t{len(body)}\t{hashlib.sha256(body).hexdigest()}\t{url}\n")
    log.flush()
    time.sleep(PAUSE)
    return d


def fetch_all():
    mate = P.partners()[0]
    cells = sorted(mate, key=int)
    CACHE.mkdir(parents=True, exist_ok=True)
    before = sum(1 for c in cells if (CACHE / f"skeleton_{c}.json").exists())
    unknown, t0, stop = [], time.time(), None
    with open(CACHE / "MANIFEST-catmaid.tsv", "a") as log:
        for c in cells:
            try:
                fetch(c, log)
            except Unknown:
                unknown.append(c)
            except Refused as e:
                stop = str(e)
                break
    after = sum(1 for c in cells if (CACHE / f"skeleton_{c}.json").exists())
    return {"paired_cells": len(cells), "records_before": before, "records_after": after,
            "unknown_to_the_site": len(unknown), "stopped": stop, "seconds": round(time.time() - t0, 1)}


def share_with_neighbour(m, radius, gaps):
    hit = 0
    for k in range(len(m)):
        ds = np.abs(m[:, 0] - m[k, 0])
        dxy = np.hypot(m[:, 1] - m[k, 1], m[:, 2] - m[k, 2])
        if np.any(np.isin(ds, gaps) & (dxy <= radius)):
            hit += 1
    return hit


def connector_maps(skids):
    pre, post, pos, missing = {}, {}, {}, []
    for s in skids:
        f = CACHE / f"skeleton_{s}.json"
        if not f.exists():
            missing.append(s)
            continue
        for c in json.loads(f.read_text())[1]:
            tid, cid, rel, x, y, z = c[:6]
            if rel == 0:
                pre.setdefault(cid, set()).add(s)
            elif rel == 1:
                post.setdefault(cid, set()).add(s)
            else:
                continue
            pos[cid] = (round(z / SECTION_NM), x, y)
    return pre, post, pos, missing


def count_unit_gate():
    ce = P.couple_edges(min_total=2)
    ce.sort(key=lambda r: (-r[2], int(r[0][0]), int(r[0][1])))
    top = ce[:N_COUPLES]
    edges = [e for a, b, n, _ in top for e in (a, b)]
    weights = top[0][3] if top else {}
    skids = sorted({c for e in edges for c in e}, key=int)
    pre, post, pos, missing = connector_maps(skids)
    out = {"couples_used": len(top), "edges": len(edges), "cells_read": len(skids), "project": 11,
           "section_nm": SECTION_NM, "radius_nm": RADIUS_NM, "threshold": THRESHOLD,
           "smallest_couple_total_used": int(top[-1][2]) if top else None}
    if missing:
        out.update({"result": "not run", "reason": f"{len(missing)} cells without a record"})
        return out
    eq = more = less = tot_m = tot_w = with_m = 0
    hits = {"1": 0, "1_or_2": 0}
    per_edge, n_markers = [], 0
    for (a, b) in edges:
        m = [pos[c] for c in pre if a in pre[c] and b in post.get(c, ())]
        w = int(weights.get((a, b), 0))
        tot_m += len(m)
        tot_w += w
        if w > 0 or m:
            eq += int(len(m) == w)
            more += int(len(m) > w)
            less += int(len(m) < w)
        if not m:
            continue
        with_m += 1
        arr = np.asarray(m, float)
        h1 = share_with_neighbour(arr, RADIUS_NM, [1])
        hits["1"] += h1
        hits["1_or_2"] += share_with_neighbour(arr, RADIUS_NM, [1, 2])
        n_markers += len(arr)
        per_edge.append(h1 / len(arr))
    share = hits["1"] / n_markers if n_markers else None
    out.update({"edges_with_markers": with_m, "markers": tot_m, "graph_weight_of_these_edges": tot_w,
                "share_of_edges_where_markers_equal_graph_weight": eq / (eq + more + less) if (eq + more + less) else None,
                "edges_with_more_markers_than_weight": more, "edges_with_fewer_markers_than_weight": less,
                "pooled_share_with_neighbour_in_next_section": share,
                "description_only_pooled_share_with_neighbour_one_or_two_sections_away": hits["1_or_2"] / n_markers if n_markers else None,
                "median_share_per_edge": float(np.median(per_edge)) if per_edge else None,
                "share_of_edges_above_threshold": float(np.mean(np.asarray(per_edge) > THRESHOLD)) if per_edge else None})
    out["result"] = "fails: count is by section, test uninformative" if share is not None and share > THRESHOLD else "passes"
    out["note"] = (f"The gate saw only couples with totals of {out['smallest_couple_total_used']} or more.")
    return out


def records_against_graph():
    """Pooled over every main-set edge whose two cells have a record. No comparison of copies."""
    redges, have = P.record_edges()
    rows = [r for r in P._rows() if r["in_main"] and not r["autapse"]]
    graph = P.partners()[4]
    eq = n = 0
    for r in rows:
        for e in ((r["pre"], r["post"]), (r["pre2"], r["post2"])):
            if e[0] in have and e[1] in have and (graph.get(e, 0) or redges.get(e, 0)):
                n += 1
                eq += int(graph.get(e, 0) == redges.get(e, 0))
    return {"edges_compared": n, "share_equal": eq / n if n else None}


def main():
    if OUT.exists():
        sys.exit(f"{OUT} exists. The gates have run. They are not run again")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    g = {"records": fetch_all()}
    s = P.structure()                         # after the fetch, so the loader reads the full cache
    g["structure"] = {k: v for k, v in s.items() if k != "meta"}
    g["inputs"] = s["meta"]
    g["structure"]["result"] = "passes" if s["pairs_wholly_in_graph"] >= 100 and s["sets"]["main"]["couples_n_ge_2"] >= 200 else "fails"
    g["count_unit"] = count_unit_gate()
    g["records_against_graph"] = records_against_graph()
    g["seconds"] = round(time.time() - t0, 1)
    g["run_at"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    OUT.write_text(json.dumps(g, indent=1))
    print("structure:", g["structure"]["result"], "| count unit:", g["count_unit"]["result"], "| records:", g["records"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
