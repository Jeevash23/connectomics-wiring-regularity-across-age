"""Post hoc. The dauer of stage A. Are its published synapses whole, and does joining near neighbours change its reading?

Written on 29 November 2026 after a survey of public data found the authors' table of active zones with positions
(BossDB, `dauerconnectome_synapse_info.csv`, one row per active zone and partner). The dauer is a spent
test animal, so everything here is post hoc. The questions are fixed here before the script is run.

Stage A gave the dauer 0.99 for the newborn's connections, which is chance. The machine experiment showed
that a count can hide a regularity when one synapse is cut into several units. The report therefore asked
whether the dauer's result was the cutting.

U1. Is the public table the list that stage A used? Counts per connection from the two, compared.
U2. The dispersion of the newborn's connections and of the others, from the public table, with the
    protocol's measure. This should repeat stage A.
U3. Do active zones of one sending cell sit next to each other? For every active zone, the nearest other
    active zone of the same sending cell that shares at least one partner. Share of active zones with such
    a neighbour within 2 sections and within 50, 100 or 200 voxels in the plane.
U4. If such neighbours are joined into one unit (same sending cell, a shared partner, at most G sections
    and R voxels apart, for G of 2 and 4 and R of 50, 100 and 200), what dispersion follows? A joined
    unit counts once for every partner any of its members has.

Positions are centres of three-dimensional objects, in voxels of the public volume. Whether a voxel is
1 nm or 2 nm is not settled, so distances are given in voxels.

  python -I code/posthoc_dauer_units.py
"""
import json
import pathlib
import sys
import time
from collections import Counter

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5 import datasets as D  # noqa: E402
from c5 import measure as M  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
TABLE = ROOT / "data/raw/_scout-2026-11-30/dauer-bossdb-meta/dauerconnectome_synapse_info.csv"


def report(edges, core, rng):
    t = D.left_right_table(dict(edges), core)
    t = t[~t["shared_cell"]]
    out = {}
    for name, s in (("newborn_connections", t[t["core"]]), ("other_connections", t[~t["core"]])):
        r = M.group_stats(s["x"].values, s["y"].values, s["cluster"].values, rng)
        r["verdict"] = M.verdict(r)
        out[name] = {k: r[k] for k in ("n_couples", "dispersion", "interval", "p_more_regular_than_chance", "verdict") if k in r}
    return out


def joined_edges(z, G, R):
    """Union of active zones of one sending cell that share a partner and lie within G sections and R voxels in x and in y."""
    edges = Counter()
    n_units = 0
    for pre, s in z.groupby("pre"):
        ids = s["syn_id"].values
        x, y, zz = s["x"].values, s["y"].values, s["z"].values
        parts = s["posts"].values
        parent = list(range(len(s)))

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a
        for i in range(len(s)):
            near = np.nonzero((np.abs(zz - zz[i]) <= G) & (np.abs(x - x[i]) <= R) & (np.abs(y - y[i]) <= R))[0]
            for j in near:
                if j > i and parts[i] & parts[j]:
                    parent[find(i)] = find(j)
        groups = {}
        for i in range(len(s)):
            groups.setdefault(find(i), set()).update(parts[i])
        n_units += len(groups)
        for posts in groups.values():
            for q in posts:
                if q != pre:
                    edges[(pre, q)] += 1
    return edges, n_units


def main():
    dest = ROOT / "results/posthoc/dauer_units.json"
    if dest.exists():
        sys.exit(f"{dest} exists")
    t0 = time.time()
    rng = np.random.default_rng([2026, 11, 29, 15])
    core = D.newborn_core(1)
    raw = pd.read_csv(TABLE)
    raw = raw[raw["pre_neuron"] != raw["post_neuron"]]
    pub = Counter(zip(raw["pre_neuron"], raw["post_neuron"]))
    old = D.edges_dauer()
    keys = sorted(set(pub) | set(old))
    a, b = np.array([pub.get(k, 0) for k in keys]), np.array([old.get(k, 0) for k in keys])
    z = raw.groupby("syn_id").agg(pre=("pre_neuron", "first"), x=("x_pos", "first"), y=("y_pos", "first"), z=("z_slice", "first"),
                                  size=("size", "sum"), posts=("post_neuron", lambda v: frozenset(v)), n_pre=("pre_neuron", "nunique")).reset_index()
    near = {}
    for R in (50, 100, 200):
        hit = 0
        for pre, s in z.groupby("pre"):
            x, y, zz, parts = s["x"].values, s["y"].values, s["z"].values, s["posts"].values
            for i in range(len(s)):
                m = (np.abs(zz - zz[i]) <= 2) & (np.abs(x - x[i]) <= R) & (np.abs(y - y[i]) <= R)
                m[i] = False
                if any(parts[i] & parts[j] for j in np.nonzero(m)[0]):
                    hit += 1
        near[str(R)] = hit / len(z)
    out = {"label": "Post hoc. The dauer of stage A. Are its published synapses whole, and does joining near neighbours change its reading?",
           "public_table": {"rows": int(len(raw)), "active_zones": int(len(z)), "active_zones_with_more_than_one_sending_cell": int((z["n_pre"] > 1).sum()),
                            "partners_per_active_zone_mean": float(len(raw) / len(z)), "z_slices": [int(z["z"].min()), int(z["z"].max())],
                            "x_range": [int(z["x"].min()), int(z["x"].max())], "y_range": [int(z["y"].min()), int(z["y"].max())]},
           "U1_public_table_against_the_workbook_of_stage_A": {"connections_in_either": len(keys), "synapses_public": int(a.sum()), "synapses_workbook": int(b.sum()),
                                                              "connections_with_the_same_count": int((a == b).sum()), "correlation_of_counts": float(np.corrcoef(a, b)[0, 1])},
           "U2_dispersion_from_the_public_table": report(pub, core, rng),
           "U2_dispersion_from_the_workbook_as_in_stage_A": report(old, core, rng),
           "U3_share_of_active_zones_with_a_neighbour_within_2_sections_same_sending_cell_and_a_shared_partner": near, "U4_joined": {}}
    for G in (2, 4):
        for R in (50, 100, 200):
            e, n_units = joined_edges(z, G, R)
            out["U4_joined"][f"sections_{G}_voxels_{R}"] = {"units": int(n_units), "units_per_active_zone": float(n_units / len(z)), "synapses": int(sum(e.values())), **report(e, core, rng)}
    out["seconds"] = round(time.time() - t0, 1)
    out["run_at"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    dest.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
