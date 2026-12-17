"""The test of C5, stage A. Runs only after the freeze, and only if the frozen digests still match.

  python -I code/run_stage.py A

Five nematode animals from three teams. Writes results/stage_A.json. Refuses to overwrite a result.
"""
import hashlib
import json
import pathlib
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5 import datasets as D  # noqa: E402
from c5 import measure as M  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]


def check_freeze():
    f = ROOT / "frozen_digests.json"
    if not f.exists():
        sys.exit("not frozen: frozen_digests.json is missing")
    want = json.loads(f.read_text())["files"]
    bad = [p for p, d in want.items() if not (ROOT / p).exists() or hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != d]
    if bad:
        sys.exit("frozen files have changed: " + ", ".join(bad))


def grp(t):
    g = {"x": t["x"].values, "y": t["y"].values, "cluster": t["cluster"].values}
    if "animal" in t:
        g["strata"] = t["animal"].values
    return g


def gs(t, rng, classes=False):
    return M.group_stats(t["x"], t["y"], t["cluster"], rng, classes=classes, strata=t["animal"].values if "animal" in t else None)


def scramble(t, rng):
    """Dry runs only: replace every split by a coin-flip split of the couple's total."""
    t = t.copy()
    n = (t["x"] + t["y"]).astype(int).values
    t["x"] = rng.binomial(n, 0.5)
    t["y"] = n - t["x"]
    return t


def core_and_new(u, rng):
    core, new = u[u["core"]], u[~u["core"]]
    out = {"core": gs(core, rng, True), "new": gs(new, rng, True)}
    if out["core"]["n_couples"] >= 20 and out["new"]["n_couples"] >= 20:
        out["new_minus_core"] = M.contrast(grp(core), grp(new), rng)
        out["new_minus_core_matched_totals"] = M.contrast(grp(core), grp(new), rng, match_totals=True)
    return out


def animal_report(t, rng):
    u = t[~t["shared_cell"]]
    out = core_and_new(u, rng)
    out["all"] = gs(u, rng, True)
    x, n = u["x"].values.astype(float), (u["x"] + u["y"]).values.astype(float)
    p_all = M.share(x[n >= 1], n[n >= 1])
    out["share_of_first_copy_all_couples"] = p_all
    out["sides_evenly_complete"] = bool(0.40 <= p_all <= 0.60)
    out["core_two_sided_evenness"] = M.two_sided_evenness(u[u["core"]]["x"], u[u["core"]]["y"], u[u["core"]]["cluster"], rng)
    out["new_two_sided_evenness"] = M.two_sided_evenness(u[~u["core"]]["x"], u[~u["core"]]["y"], u[~u["core"]]["cluster"], rng)
    out["core_on_both_sides_in_newborn"] = gs(u[u["core_both"]], rng)
    out["embryonic_neurons_only"] = core_and_new(u[u["embryonic"]], rng)
    out["without_homologue_couples"] = core_and_new(u[~u["homologue_couple"]], rng)
    out["with_couples_sharing_a_cell"] = core_and_new(t, rng)
    return out


def h1(r):
    return {"more regular than chance": "supported", "less regular than chance": "contradicted"}.get(r["verdict"], "not established")


def h2(c):
    return {"b looser than a": "supported", "b tighter than a": "contradicted"}.get(c.get("verdict"), "not established")


def overall(by_source):
    v = list(by_source.values())
    s, c = v.count("supported"), v.count("contradicted")
    if s == len(v):
        return "supported"
    if s and c:
        return "mixed"
    if s:
        return "partly supported"
    return "contradicted" if c else "not established"


def stage_a(dry=False):
    rng = np.random.default_rng([2026, 11, 29, 1])
    core = D.newborn_core(1)
    edges = {name: load() for name, load in D.TEST_ANIMALS.items()}
    tabs = {name: D.left_right_table(e, core) for name, e in edges.items()}
    if dry:
        tabs = {k: scramble(t, rng) for k, t in tabs.items()}
    out = {"stage": "A", "dry_run_with_scrambled_splits": bool(dry), "animals": {}, "sources": {}, "between_animals": {}}
    for name, t in tabs.items():
        out["animals"][name] = animal_report(t, rng)

    # primary: by team, animals pooled. One presynaptic class is one cluster across the team's animals,
    # and every animal keeps its own share
    for source, names in D.SOURCES.items():
        parts = []
        for nm in names:
            u = tabs[nm][~tabs[nm]["shared_cell"]].copy()
            u["animal"] = nm
            parts.append(u)
        u = pd.concat(parts)
        r = core_and_new(u, rng)
        r["H1"] = h1(r["core"])
        r["H2"] = h2(r.get("new_minus_core", {}))
        out["sources"][source] = r
    out["H1"] = {"by_source": {s: r["H1"] for s, r in out["sources"].items()}}
    out["H1"]["overall"] = overall(out["H1"]["by_source"])
    out["H2"] = {"by_source": {s: r["H2"] for s, r in out["sources"].items()}}
    out["H2"]["overall"] = overall(out["H2"]["by_source"])

    # secondary: the adult against the L4 of the same team, core only
    a, b = tabs["jsh_L4"], tabs["n2u_adult"]
    a, b = a[~a["shared_cell"] & a["core"]], b[~b["shared_cell"] & b["core"]]
    out["adult_minus_L4_core"] = M.contrast(grp(a), grp(b), rng)       # one class is one cluster in both animals

    # secondary: two animals as the two copies
    wit = {k: D.edges_witvliet(k) for k in (6, 7, 8)}
    legs = {"pristionchus_s14_vs_s15": (edges["pristionchus_s14_adult"], edges["pristionchus_s15_adult"]),
            "jsh_L4_vs_n2u_adult": (edges["jsh_L4"], edges["n2u_adult"]),
            "n2u_adult_vs_witvliet_7": (edges["n2u_adult"], wit[7]), "n2u_adult_vs_witvliet_8": (edges["n2u_adult"], wit[8]),
            "jsh_L4_vs_witvliet_6_L3": (edges["jsh_L4"], wit[6]), "dauer_vs_witvliet_6_L3": (edges["dauer"], wit[6])}
    for name, (ea, eb) in legs.items():
        t = D.between_table(ea, eb, core)
        if dry:
            t = scramble(t, rng)
        out["between_animals"][name] = {"core": gs(t[t["core"]], rng), "new": gs(t[~t["core"]], rng)}

    # secondary: Pristionchus with synapses weighted by the number of sections (not calibrated to 1)
    out["pristionchus_weighted_by_sections"] = {}
    for s in ("s14", "s15"):
        t = D.left_right_table(D.edges_pristionchus(s, "sum"), core)
        if dry:
            t = scramble(t, rng)
        out["pristionchus_weighted_by_sections"][s] = core_and_new(t[~t["shared_cell"]], rng)
    return out


def main():
    if sys.argv[1:] != ["A"]:
        sys.exit("usage: python -I code/run_stage.py A")
    check_freeze()
    dest = ROOT / "results/stage_A.json"
    if dest.exists():
        sys.exit(f"{dest} exists. The test has run. It is not run again")
    t0 = time.time()
    out = stage_a()
    out["seconds"] = round(time.time() - t0, 1)
    out["run_at"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    dest.write_text(json.dumps(out, indent=1))
    print("wrote", dest)


if __name__ == "__main__":
    main()
