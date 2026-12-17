"""Reference values on the discovery animals with the exact statistics that C5 freezes. EXPLORATORY.

The eight worms of Witvliet et al. 2021 produced the hypotheses, so they cannot test them. This
script says what sizes to expect, and it checks the frozen decision rules on chance splits placed
on the real totals and clusters of three discovery animals.

  python -I code/discovery_core.py

Writes results/discovery_core.json.
"""
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5 import datasets as D  # noqa: E402
from c5 import measure as M  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
AGE_H = [0, 5, 8, 16, 23, 27, 50, 50]


def grp(t):
    return {"x": t["x"].values, "y": t["y"].values, "cluster": t["cluster"].values}


def animal(t, rng, light=False):
    u = t[~t["shared_cell"]]
    nb, ns = (500, 300) if light else (2000, 2000)
    core, new = u[u["core"]], u[~u["core"]]
    out = {"all": M.group_stats(u["x"], u["y"], u["cluster"], rng, nb, ns),
           "core": M.group_stats(core["x"], core["y"], core["cluster"], rng, nb, ns),
           "new": M.group_stats(new["x"], new["y"], new["cluster"], rng, nb, ns)}
    if out["core"]["n_couples"] >= 20 and out["new"]["n_couples"] >= 20:
        out["new_minus_core"] = M.contrast(grp(core), grp(new), rng, nb)
        out["new_minus_core_matched_totals"] = M.contrast(grp(core), grp(new), rng, nb, match_totals=True)
    if not light:
        out["core_two_sided_evenness"] = M.two_sided_evenness(core["x"], core["y"], core["cluster"], rng)
        out["new_two_sided_evenness"] = M.two_sided_evenness(new["x"], new["y"], new["cluster"], rng)
        strict = u[u["core_both"]]
        out["core_on_both_sides"] = M.group_stats(strict["x"], strict["y"], strict["cluster"], rng, nb, ns, classes=False)
        e = u[u["embryonic"]]
        out["embryonic_only"] = {"core": M.group_stats(e[e["core"]]["x"], e[e["core"]]["y"], e[e["core"]]["cluster"], rng, nb, ns, classes=False),
                                 "new": M.group_stats(e[~e["core"]]["x"], e[~e["core"]]["y"], e[~e["core"]]["cluster"], rng, nb, ns, classes=False)}
        h = u[~u["homologue_couple"]]
        out["without_homologue_couples"] = {"core": M.group_stats(h[h["core"]]["x"], h[h["core"]]["y"], h[h["core"]]["cluster"], rng, nb, ns, classes=False)}
    return out


def main():
    rng = np.random.default_rng(2026112914)
    cores = {1: D.newborn_core(2)}
    cores.update({k: D.newborn_core(1) for k in range(2, 9)})
    tabs = {k: D.left_right_table(D.edges_witvliet(k), cores[k]) for k in range(1, 9)}
    out = {"label": "EXPLORATORY reference values on the discovery animals. Not a test. The core of animal 1 is defined by animal 2, of all others by animal 1",
           "left_right": {}, "between": {}, "rule_check_on_chance_splits": {}}
    for k in range(1, 9):
        out["left_right"][f"Dataset{k}"] = {"age_hours": AGE_H[k - 1], **animal(tabs[k], rng)}
    for a, b in ((7, 8), (6, 8), (2, 3)):
        t = D.between_table(D.edges_witvliet(a), D.edges_witvliet(b), cores[8])
        out["between"][f"{a}-{b}"] = {"core": M.group_stats(t[t["core"]]["x"], t[t["core"]]["y"], t[t["core"]]["cluster"], rng),
                                      "new": M.group_stats(t[~t["core"]]["x"], t[~t["core"]]["y"], t[~t["core"]]["cluster"], rng)}
    # the frozen rules on chance splits at the real totals and clusters
    for k in (6, 7, 8):
        t = tabs[k].copy()
        n = (t["x"] + t["y"]).astype(int).values
        hits = {"core_more_regular": 0, "core_less_regular": 0, "new_looser_than_core": 0, "new_tighter_than_core": 0, "matched_new_looser": 0}
        reps = 400
        for _ in range(reps):
            t["x"] = rng.binomial(n, 0.5)
            t["y"] = n - t["x"]
            r = animal(t, rng, light=True)
            hits["core_more_regular"] += r["core"]["verdict"] == "more regular than chance"
            hits["core_less_regular"] += r["core"]["verdict"] == "less regular than chance"
            hits["new_looser_than_core"] += r["new_minus_core"]["verdict"] == "b looser than a"
            hits["new_tighter_than_core"] += r["new_minus_core"]["verdict"] == "b tighter than a"
            hits["matched_new_looser"] += r["new_minus_core_matched_totals"]["verdict"] == "b looser than a"
        out["rule_check_on_chance_splits"][f"Dataset{k}"] = {kk: v / reps for kk, v in hits.items()} | {"sets": reps}
    # the same rules for two animals pooled as one team (animals 7 and 8), as the test pools them
    import pandas as pd
    pool = []
    for k in (7, 8):
        t = tabs[k][~tabs[k]["shared_cell"]].copy()
        t["animal"] = f"Dataset{k}"
        pool.append(t)
    pool = pd.concat(pool)
    n = (pool["x"] + pool["y"]).astype(int).values
    hits = {"core_more_regular": 0, "core_less_regular": 0, "new_looser_than_core": 0, "new_tighter_than_core": 0}
    reps = 400
    for _ in range(reps):
        pool["x"] = rng.binomial(n, 0.5)
        pool["y"] = n - pool["x"]
        c, w = pool[pool["core"]], pool[~pool["core"]]
        g = M.group_stats(c["x"], c["y"], c["cluster"], rng, 500, 300, classes=False, strata=c["animal"].values)
        ct = M.contrast({**grp(c), "strata": c["animal"].values}, {**grp(w), "strata": w["animal"].values}, rng, 500)
        hits["core_more_regular"] += g["verdict"] == "more regular than chance"
        hits["core_less_regular"] += g["verdict"] == "less regular than chance"
        hits["new_looser_than_core"] += ct["verdict"] == "b looser than a"
        hits["new_tighter_than_core"] += ct["verdict"] == "b tighter than a"
    out["rule_check_on_chance_splits"]["Datasets7and8_pooled_as_a_team"] = {kk: v / reps for kk, v in hits.items()} | {"sets": reps}
    c, w = None, None
    real = []
    for k in (7, 8):
        t = tabs[k][~tabs[k]["shared_cell"]].copy()
        t["animal"] = f"Dataset{k}"
        real.append(t)
    real = pd.concat(real)
    c, w = real[real["core"]], real[~real["core"]]
    out["pooled_discovery_adults"] = {"core": M.group_stats(c["x"], c["y"], c["cluster"], rng, classes=False, strata=c["animal"].values),
                                      "new": M.group_stats(w["x"], w["y"], w["cluster"], rng, classes=False, strata=w["animal"].values),
                                      "new_minus_core": M.contrast({**grp(c), "strata": c["animal"].values}, {**grp(w), "strata": w["animal"].values}, rng),
                                      "new_minus_core_matched_totals": M.contrast({**grp(c), "strata": c["animal"].values}, {**grp(w), "strata": w["animal"].values}, rng, match_totals=True)}
    (ROOT / "results/discovery_core.json").write_text(json.dumps(out, indent=1))

    def f(s):
        return "    n/a" if "dispersion" not in s else f"{s['dispersion']:.2f} [{s['interval'][0]:.2f},{s['interval'][1]:.2f}] n={s['n_couples']}"
    print("left against right, all totals from 2: core | new | new minus core | matched totals | two-sided evenness core, new | strict core")
    for k, r in out["left_right"].items():
        d = r.get("new_minus_core", {})
        m = r.get("new_minus_core_matched_totals", {})
        print(f" {k}: {f(r['core'])} {r['core']['verdict'][:12]:12s} | {f(r['new'])} | "
              + (f"{d['difference']:+.2f} [{d['interval'][0]:+.2f},{d['interval'][1]:+.2f}] | {m['difference']:+.2f} [{m['interval'][0]:+.2f},{m['interval'][1]:+.2f}]" if d else "n/a | n/a")
              + f" | {r['core_two_sided_evenness'].get('ratio_to_chance', float('nan')):.2f}, {r['new_two_sided_evenness'].get('ratio_to_chance', float('nan')):.2f} | {f(r['core_on_both_sides'])}")
    for k, r in out["left_right"].items():
        print(f" {k} embryonic only core {f(r['embryonic_only']['core'])} new {f(r['embryonic_only']['new'])} | without homologue couples core {f(r['without_homologue_couples']['core'])}")
    print("between animals:", {k: (round(v["core"]["dispersion"], 2), [round(x, 2) for x in v["core"]["interval"]], round(v["new"].get("dispersion", float("nan")), 2)) for k, v in out["between"].items()})
    print("rule check on chance splits:", json.dumps(out["rule_check_on_chance_splits"]))
    pa = out["pooled_discovery_adults"]
    print("pooled discovery adults: core", f(pa["core"]), pa["core"]["verdict"], "| new", f(pa["new"]), "| gap", round(pa["new_minus_core"]["difference"], 2), [round(v, 2) for v in pa["new_minus_core"]["interval"]], "| matched", round(pa["new_minus_core_matched_totals"]["difference"], 2), [round(v, 2) for v in pa["new_minus_core_matched_totals"]["interval"]])


if __name__ == "__main__":
    main()
