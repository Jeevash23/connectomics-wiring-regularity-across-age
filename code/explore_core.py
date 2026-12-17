"""EXPLORATORY, discovery animals only (the eight worms of Witvliet et al. 2021). Written on
29 November 2026 at about 13:30, after the pre-freeze review (REVIEW-before-freeze.md, findings 3, 4,
8 and 10). No test animal is read. The questions and readings were written here before the first run.

Q1. Does the regularity of the SAME connections fade with age, or do adults only gain weak, loose
    connections on top of a core that stays regular? For each animal, couples are split by whether
    the connection exists in another, newborn animal (Dataset 1, or Dataset 2 when the animal is
    Dataset 1). "Exists" has two forms: at least one synapse on either copy ("in the newborn"), and
    at least one synapse on both copies ("on both sides in the newborn"). Selection by another animal
    does not condition on this animal's split. Reported for each group: dispersion over all totals
    from 2 with the share p taken inside the group, the size classes, and how often one copy is empty.
    Reading. If the core's dispersion stays near its young value in the adults, the age trend of the
    first look was a change of mix. If it rises, regularity itself fades.

Q2. The same split for two adults as the two copies (Datasets 7 and 8).

Q3. Is the count unit the same at every age? Mean and median synapse size, sections per synapse and
    the share of one-section synapses, per animal. Then the dispersion of counts made from
    one-section synapses only and from larger synapses only, each beside the value that random
    thinning of all synapses to that share would give, 1 - r (1 - D).
    Reading. If young animals had their synapses merged into fewer, larger ones, their synapses
    would be larger and the larger class would carry the regularity.

  python -I code/explore_core.py

Writes results/explore_core.json.
"""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5 import measure as M  # noqa: E402
from c5 import worm as W  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
WIT = ROOT / "data/raw/witvliet2021"
DATASETS = ["Dataset%d" % i for i in range(1, 9)]
BINS = [(2, 2), (3, 4), (5, 8), (9, 16), (17, 64)]


def stats(t, rng, n_boot=2000):
    x, y = t["x"].values.astype(float), t["y"].values.astype(float)
    n = x + y
    s = n >= 2
    if s.sum() < 15:
        return {"n_couples": int(s.sum())}
    x, n, c = x[s], n[s], t["cluster"].values[s]
    p = M.share(x, n)
    ids, inv = np.unique(c, return_inverse=True)
    num, den = np.bincount(inv, (x - n * p) ** 2), np.bincount(inv, n * p * (1 - p))
    pick = rng.integers(0, len(ids), size=(n_boot, len(ids)))
    b = num[pick].sum(axis=1) / den[pick].sum(axis=1)
    out = {"n_couples": int(s.sum()), "share": p, "dispersion": M.dispersion(x, n, p),
           "interval": [float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))], "mean_total": float(n.mean()),
           "one_copy_empty_observed": float(((x == 0) | (x == n)).mean()), "one_copy_empty_expected": float((p ** n + (1 - p) ** n).mean()),
           "by_total": {}}
    for lo, hi in BINS:
        k = (n >= lo) & (n <= hi)
        if k.sum() >= 15:
            out["by_total"][f"{lo}-{hi}"] = {"n_couples": int(k.sum()), "dispersion": M.dispersion(x[k], n[k], p)}
    return out


def main():
    rng = np.random.default_rng(2026112913)
    syn = pd.read_csv(WIT / "synapse_list.csv")
    syn = syn[syn["pre"] != syn["post"]]
    info = W.neuron_info(WIT / "_neurons.csv", set(syn["pre"]) | set(syn["post"]))
    syn = syn[syn["pre"].isin(info) & syn["post"].isin(info)]
    edges = {d: {k: int(v) for k, v in syn[syn["dataset"] == d].groupby(["pre", "post"]).size().items()} for d in DATASETS}
    tabs = {}
    for d in DATASETS:
        t = W.left_right_couples(edges[d], info)
        tabs[d] = t[~t["shared_cell"]].copy()
        tabs[d]["key"] = list(zip(tabs[d]["pre"], tabs[d]["post"]))
    out = {"label": "EXPLORATORY, discovery animals only. Written after the pre-freeze review. Not a test", "Q1": {}, "Q2": {}, "Q3": {}}

    for d in DATASETS:
        ref = tabs["Dataset2" if d == "Dataset1" else "Dataset1"]
        any_side = set(ref["key"])
        both = set(ref.loc[(ref["x"] >= 1) & (ref["y"] >= 1), "key"])
        t = tabs[d]
        out["Q1"][d] = {"reference": "Dataset2" if d == "Dataset1" else "Dataset1",
                        "all": stats(t, rng),
                        "in_the_newborn": stats(t[t["key"].isin(any_side)], rng),
                        "on_both_sides_in_the_newborn": stats(t[t["key"].isin(both)], rng),
                        "not_in_the_newborn": stats(t[~t["key"].isin(any_side)], rng)}

    cells = sorted({c for e in (edges["Dataset7"], edges["Dataset8"]) for k in e for c in k} & {c for k in edges["Dataset1"] for c in k})
    bt = W.between_couples(edges["Dataset7"], edges["Dataset8"], info, cells)
    newborn = {k for k in edges["Dataset1"]}
    inn = np.array([(a, b) in newborn for a, b in zip(bt["pre"], bt["post"])])
    out["Q2"] = {"all": stats(bt, rng), "in_the_newborn": stats(bt[inn], rng), "not_in_the_newborn": stats(bt[~inn], rng)}

    one = syn.drop_duplicates(["dataset", "syn_id"])
    for d in DATASETS:
        s = one[one["dataset"] == d]
        q = {"synapse_sites": int(len(s)), "mean_size": float(s["size"].mean()), "median_size": float(s["size"].median()),
             "mean_sections": float(s["sections"].mean()), "share_one_section": float((s["sections"] <= 1).mean())}
        rows = syn[syn["dataset"] == d]
        base = stats(tabs[d], rng, 500)
        for name, sel in (("one_section_only", rows["sections"] <= 1), ("larger_only", rows["sections"] > 1)):
            e = {k: int(v) for k, v in rows[sel].groupby(["pre", "post"]).size().items()}
            t = W.left_right_couples(e, info)
            st = stats(t[~t["shared_cell"]], rng, 500)
            r = float(sel.mean())
            q[name] = {"share_of_rows": r, "n_couples": st.get("n_couples"), "dispersion": st.get("dispersion"),
                       "interval": st.get("interval"), "expected_from_random_thinning": 1 - r * (1 - base["dispersion"])}
        out["Q3"][d] = q
    (ROOT / "results/explore_core.json").write_text(json.dumps(out, indent=1))

    def f(s):
        return "   n/a   " if "dispersion" not in s else f"{s['dispersion']:.2f} [{s['interval'][0]:.2f},{s['interval'][1]:.2f}] n={s['n_couples']:<4d} empty {s['one_copy_empty_observed']:.2f}/{s['one_copy_empty_expected']:.2f}"
    print("Q1 left against right, all totals from 2")
    for d in DATASETS:
        q = out["Q1"][d]
        print(f" {d}: all {f(q['all'])} | in newborn {f(q['in_the_newborn'])} | both sides in newborn {f(q['on_both_sides_in_the_newborn'])} | not in newborn {f(q['not_in_the_newborn'])}")
    print("Q1 by total, in the newborn / not in the newborn")
    for d in DATASETS:
        q = out["Q1"][d]
        a = " ".join(f"{k}:{v['dispersion']:.2f}" for k, v in q["in_the_newborn"].get("by_total", {}).items())
        b = " ".join(f"{k}:{v['dispersion']:.2f}" for k, v in q["not_in_the_newborn"].get("by_total", {}).items())
        print(f" {d}: core [{a}] | new [{b}]")
    print("Q2 adults 7 against 8:", " | ".join(f"{k} {f(v)}" for k, v in out["Q2"].items()))
    print("Q3 synapse size and classes")
    for d in DATASETS:
        q = out["Q3"][d]
        print(f" {d}: sites {q['synapse_sites']} mean size {q['mean_size']:.0f} median {q['median_size']:.0f} sections {q['mean_sections']:.2f} one-section share {q['share_one_section']:.2f} | "
              + " | ".join(f"{k}: {q[k]['dispersion'] if q[k]['dispersion'] is None else round(q[k]['dispersion'], 2)} (thinning predicts {q[k]['expected_from_random_thinning']:.2f}, share {q[k]['share_of_rows']:.2f})" for k in ("one_section_only", "larger_only")))


if __name__ == "__main__":
    main()
