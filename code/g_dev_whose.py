"""Development look 4 for the gene question. Development neuron types only. Exploratory.

Looks 1 to 3 showed that a pair's tightness is a stable property and that neither a fitted gene model nor
the saved gene scores of C4 go with it. Before more is asked of genes, a plainer question. Whose property
is tightness? Fixed before the script is run:

P1. The sending type. For every pair, the tightness of the OTHER pairs that share its sending type. Pairs
    are split into halves by that number (by weight). The gap is the tightness of the half whose sending
    type is looser elsewhere minus that of the half whose sending type is tighter elsewhere.
P2. The receiving type, the same way.
P3. Is it more than cell class? The pairs' own tightness (their q and w) is shuffled among pairs whose
    sending and receiving types have the same cell classes (sensory, inter, motor, modulatory), 2,000
    times, and P1 and P2 are computed again.
    (Version 2. The first version shuffled type names, which leaves every group as it was, so its
    shuffles all equalled the seen value. Its output is kept as dev_whose_v1_shuffle_was_empty.json.
    The seen gaps are the same in both versions.)
P4. For description, the tightness by cell class of the sending type and of the receiving type.

  python -I code/g_dev_whose.py
"""
import json
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from g5 import model as M  # noqa: E402
from g5 import tight as T  # noqa: E402


def others(key, q, w):
    """For each pair, sum of q over sum of w of the other pairs with the same key. NaN if there are none."""
    names, inv = np.unique(key, return_inverse=True)
    sq, sw = np.bincount(inv, q), np.bincount(inv, w)
    oq, ow = sq[inv] - q, sw[inv] - w
    return np.where(ow > 0, oq / np.where(ow > 0, ow, 1), np.nan)


def main():
    dest = T.ROOT / "results/genes/dev_whose.json"
    if dest.exists():
        sys.exit(f"{dest} exists")
    t0 = time.time()
    rng = np.random.default_rng([2026, 11, 29, 13])
    r, counts = T.rows("dev")
    p = T.by_pair(r).reset_index()
    types = T.types().set_index("type")
    q, w = p["Q"].values, p["W"].values
    pre, post = p["pre_type"].values, p["post_type"].values
    seen = {"sending": M.gap(others(pre, q, w), q, w), "receiving": M.gap(others(post, q, w), q, w)}
    tnames = sorted(set(pre) | set(post))
    cls = np.array([types.loc[t, "cell_class"] for t in tnames])
    null = {"sending": [], "receiving": []}
    cmap = dict(zip(tnames, cls))
    strata = np.array([cmap[a] + "|" + cmap[b] for a, b in zip(pre, post)])
    for _ in range(2000):
        perm = np.arange(len(q))
        for c in np.unique(strata):
            m = np.nonzero(strata == c)[0]
            perm[m] = rng.permutation(m)
        q2, w2 = q[perm], w[perm]
        null["sending"].append(M.gap(others(pre, q2, w2), q2, w2))
        null["receiving"].append(M.gap(others(post, q2, w2), q2, w2))

    def summ(k):
        v = np.array(null[k]); v = v[np.isfinite(v)]
        return {"gap": seen[k], "shuffled_inside_cell_class": {"middle": float(np.median(v)), "range": [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))],
                                                              "share_of_shuffles_at_or_above_seen": float((1 + (v >= seen[k]).sum()) / (len(v) + 1))}}
    r["pre_class"] = [types.loc[t, "cell_class"] for t in r["pre_type"]]
    r["post_class"] = [types.loc[t, "cell_class"] for t in r["post_type"]]
    out = {"label": "Development look 4. Whose property is tightness? Development neuron types only. Exploratory.",
           "rows": counts, "pairs": int(len(p)), "sending_types": int(len(set(pre))), "receiving_types": int(len(set(post))),
           "pairs_per_sending_type_median": float(np.median(np.unique(pre, return_counts=True)[1])),
           "P1_sending_type": summ("sending"), "P2_receiving_type": summ("receiving"),
           "P4_by_cell_class_of_the_sending_type": {c: {"rows": int((r["pre_class"] == c).sum()), "tightness": T.tightness(r[r["pre_class"] == c])} for c in sorted(set(r["pre_class"]))},
           "P4_by_cell_class_of_the_receiving_type": {c: {"rows": int((r["post_class"] == c).sum()), "tightness": T.tightness(r[r["post_class"] == c])} for c in sorted(set(r["post_class"]))},
           "seconds": round(time.time() - t0, 1), "run_at": time.strftime("%Y-%m-%d %H:%M:%S %z")}
    dest.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
