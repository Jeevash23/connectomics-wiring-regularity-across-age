"""Amendment 6. The two gates before any left and right comparison in the Platynereis larva.

  python -I code/p_gates.py        writes results/platynereis/gates.json (refuses to overwrite)

(a) Structure. At least 100 pairs of cells and at least 200 couples of two or more synapses.

(b) The unit of the count. The 100 couples with the largest totals (both copies counted, ties broken
by the skeleton numbers of the first copy) give 200 edges. For every cell that sends or receives one of
these edges, the per-synapse records are read from the authors' public CATMAID (project 11, anonymous
GET only, at most two requests a second, a generic client name). A marker is one connector whose
presynaptic skeleton is the edge's sending cell and whose postsynaptic skeleton is its receiving cell.

Fixed before any record was read:
  - a section is z / 40 nm, rounded (the stack's resolution is 5.7 x 5.7 x 40 nm);
  - "nearly the same place" is within 500 nm in the plane. A presynaptic vesicle cloud in this larva is
    a few hundred nanometres across, so one synapse marked again on the next section would sit well
    inside 500 nm. The radius is generous on purpose: it makes the gate more likely to fail, not less;
  - the statistic: for each edge, the share of its markers that have another marker of the same edge in
    a directly neighbouring section (one section apart) within that radius. The gate reads the share
    over all markers pooled. It fails (count is by section, test uninformative) if the pooled share is
    above one quarter. The share of edges whose own share is above one quarter is reported beside it.
  - all edges are pooled. Nothing compares the two copies of a couple.
Also reported: how often the number of markers of an edge equals the graph's edge weight, and the
same statistic at 250 nm and 1,000 nm as a description only.

If the site refuses automated access, the script stops at once and records the gate as not run.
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
OUT = ROOT / "results/platynereis/gates.json"
CACHE = ROOT / "data/raw/_scout-2026-11-30/platynereis-catmaid-connectors"
BASE = "https://catmaid.jekelylab.ex.ac.uk/11/skeletons/{}/compact-detail?with_connectors=true"
AGENT = "generic-research-client"
SECTION_NM, RADIUS_NM, THRESHOLD = 40.0, 500.0, 0.25
N_COUPLES = 100
PAUSE = 0.6                                 # seconds between requests, under two a second


class Refused(Exception):
    pass


def fetch(skid, log):
    f = CACHE / f"skeleton_{skid}.json"
    if f.exists():
        return json.loads(f.read_text())
    url = BASE.format(skid)
    req = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            body = r.read()
            status = r.status
    except urllib.error.HTTPError as e:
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


def share_with_neighbour(markers, radius):
    """markers: array of (section, x, y). Share with another marker one section away within radius."""
    if len(markers) == 0:
        return 0, 0
    m = np.asarray(markers, float)
    hit = 0
    for k in range(len(m)):
        ds = np.abs(m[:, 0] - m[k, 0])
        dxy = np.hypot(m[:, 1] - m[k, 1], m[:, 2] - m[k, 2])
        if np.any((ds == 1) & (dxy <= radius)):
            hit += 1
    return hit, len(m)


def count_unit_gate():
    ce = P.couple_edges(min_total=2)
    ce.sort(key=lambda r: (-r[2], int(r[0][0]), int(r[0][1])))
    top = ce[:N_COUPLES]
    edges = [e for a, b, n, _ in top for e in (a, b)]
    weights = top[0][3] if top else {}
    skids = sorted({c for e in edges for c in e}, key=int)
    CACHE.mkdir(parents=True, exist_ok=True)
    out = {"couples_used": len(top), "edges": len(edges), "cells_read": len(skids), "project": 11,
           "section_nm": SECTION_NM, "radius_nm": RADIUS_NM, "threshold": THRESHOLD,
           "smallest_couple_total_used": int(top[-1][2]) if top else None}
    pre, post, pos = {}, {}, {}
    t0 = time.time()
    with open(CACHE / "MANIFEST-catmaid.tsv", "a") as log:
        try:
            for s in skids:
                d = fetch(s, log)
                for c in d[1]:
                    tid, cid, rel, x, y, z = c[:6]
                    if rel == 0:
                        pre.setdefault(cid, set()).add(s)
                    elif rel == 1:
                        post.setdefault(cid, set()).add(s)
                    else:
                        continue
                    pos[cid] = (round(z / SECTION_NM), x, y)
        except Refused as e:
            out.update({"result": "not run", "reason": str(e), "seconds_fetching": round(time.time() - t0, 1)})
            return out
    out["seconds_fetching"] = round(time.time() - t0, 1)
    per_edge, eq, more, less, tot_m, tot_w, with_markers = [], 0, 0, 0, 0, 0, 0
    pooled = {r: [0, 0] for r in (250.0, RADIUS_NM, 1000.0)}
    dz_hist = {"0": 0, "1": 0, "2": 0, "3_or_more": 0}
    for (a, b) in edges:
        cids = [c for c in pre if a in pre[c] and b in post.get(c, ())]
        m = [pos[c] for c in cids]
        w = int(weights.get((a, b), 0))
        tot_m += len(m)
        tot_w += w
        if w > 0 or m:
            eq += int(len(m) == w)
            more += int(len(m) > w)
            less += int(len(m) < w)
        if not m:
            continue
        with_markers += 1
        for r in pooled:
            h, k = share_with_neighbour(m, r)
            pooled[r][0] += h
            pooled[r][1] += k
            if r == RADIUS_NM:
                per_edge.append(h / k)
        arr = np.asarray(m, float)
        for i in range(len(arr)):
            for j in range(i + 1, len(arr)):
                if np.hypot(arr[i, 1] - arr[j, 1], arr[i, 2] - arr[j, 2]) <= RADIUS_NM:
                    dzs = int(abs(arr[i, 0] - arr[j, 0]))
                    dz_hist[str(dzs) if dzs < 3 else "3_or_more"] += 1
    share = pooled[RADIUS_NM][0] / pooled[RADIUS_NM][1] if pooled[RADIUS_NM][1] else None
    out.update({
        "edges_with_markers": with_markers, "markers": tot_m, "graph_weight_of_these_edges": int(tot_w),
        "edges_with_synapses_in_graph_or_markers": eq + more + less,
        "share_of_those_edges_where_markers_equal_graph_weight": eq / (eq + more + less) if (eq + more + less) else None,
        "edges_with_more_markers_than_weight": more, "edges_with_fewer_markers_than_weight": less,
        "pooled_share_with_neighbour_in_next_section": share,
        "median_share_per_edge": float(np.median(per_edge)) if per_edge else None,
        "share_of_edges_above_threshold": float(np.mean(np.asarray(per_edge) > THRESHOLD)) if per_edge else None,
        "description_only": {f"pooled_share_within_{int(r)}_nm": (v[0] / v[1] if v[1] else None) for r, v in pooled.items()},
        "description_only_marker_pairs_within_radius_by_section_gap": dz_hist,
    })
    out["result"] = "fails: count is by section, test uninformative" if share is not None and share > THRESHOLD else "passes"
    return out


def main():
    if OUT.exists():
        sys.exit(f"{OUT} exists. The gates have run. They are not run again")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    s = P.structure()
    g = {"structure": {k: v for k, v in s.items() if k != "meta"}, "inputs": s["meta"]}
    g["structure"]["result"] = "passes" if s["pairs"] >= 100 and s["couples_n_ge_2"] >= 200 else "fails"
    g["count_unit"] = count_unit_gate()
    g["seconds"] = round(time.time() - t0, 1)
    g["run_at"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    OUT.write_text(json.dumps(g, indent=1))
    print("structure:", g["structure"]["result"], "| count unit:", g["count_unit"]["result"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
