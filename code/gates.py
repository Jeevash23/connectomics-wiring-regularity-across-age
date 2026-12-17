"""Pipeline gates of C5, on data that are already open (the eight worms of Witvliet et al. 2021).

G1. The measure reproduces the exploratory look of C4 on each animal (left against right, all
    couples with a total of at least 2, including those that share a cell, the look's own share p), to 1e-9.
G2. Counts read from the NemaNode files equal counts read from the authors' synapse list, for every
    animal. This validates the reader that will be used on other NemaNode files.
G3. On chance counts simulated at the real totals the measure gives 1. (Planted regularity is
    checked in code/simulate_controls.py.)

  python -I code/gates.py

Writes results/gates.json. Exits with an error if a gate fails.
"""
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5 import measure as M  # noqa: E402
from c5 import worm as W  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
C4 = ROOT.parent / "C4-worm-genes-stable-wiring"
WIT = ROOT / "data/raw/witvliet2021"
DATASETS = ["Dataset%d" % i for i in range(1, 9)]


def main():
    rng = np.random.default_rng(5)
    look = json.loads((C4 / "results/posthoc/laws_first_look.json").read_text())
    import pandas as pd
    syn = pd.read_csv(WIT / "synapse_list.csv", usecols=["pre", "post"])
    names = set(syn["pre"]) | set(syn["post"])
    info = W.neuron_info(WIT / "_neurons.csv", names)
    out = {"G1": {}, "G2": {}, "G3": {}}
    ok = True
    for k, d in enumerate(DATASETS, 1):
        e_list = W.edges_from_synapse_list(WIT / "synapse_list.csv", d)
        e_json = W.edges_from_nemanode(WIT / f"nemanode/witvliet_2020_{k}.json")
        a = {key: v for key, v in e_list.items() if key[0] in info and key[1] in info}
        b = {key: v for key, v in e_json.items() if key[0] in info and key[1] in info}
        same = a == b
        out["G2"][d] = {"pairs_list": len(a), "pairs_json": len(b), "synapses_list": int(sum(a.values())),
                        "synapses_json": int(sum(b.values())), "identical": same}
        ok &= same
        t = W.left_right_couples(e_list, info)
        x, y = t["x"].values.astype(float), t["y"].values.astype(float)
        n = x + y
        want = look["E2_left_right"][d]["equal_share"]
        p = look["E2_left_right"][d]["left_share"]
        sel = n >= 2
        got = M.dispersion(x[sel], n[sel], p)
        good = abs(got - want["dispersion"]) < 1e-9 and int(sel.sum()) == want["n_couples"]
        out["G1"][d] = {"dispersion": got, "look": want["dispersion"], "n_couples": int(sel.sum()), "look_n": want["n_couples"], "pass": bool(good)}
        ok &= good
        ni = n[sel].astype(int)
        sims = [M.dispersion(rng.binomial(ni, p).astype(float), n[sel], p) for _ in range(300)]
        out["G3"][d] = {"chance_mean": float(np.mean(sims)), "chance_pass": bool(abs(np.mean(sims) - 1) < 0.03)}
        ok &= out["G3"][d]["chance_pass"]
    (ROOT / "results/gates.json").write_text(json.dumps(out, indent=1))
    for g in ("G1", "G2", "G3"):
        print(g, json.dumps(out[g])[:700])
    print("ALL GATES PASS" if ok else "A GATE FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
