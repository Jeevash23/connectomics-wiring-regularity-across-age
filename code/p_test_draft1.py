"""Amendment 6. The test in the three-day Platynereis larva. The plan is AMENDMENT-6.md.

  python -I code/p_test.py
        The test. Runs once. Needs frozen_amendment6.json with unchanged digests and
        results/platynereis/gates.json. Writes results/platynereis/test.json and refuses to overwrite it.
  python -I code/p_test.py --synthetic coin|d06|d075 --seeds 200 [--workers 4]
        Rehearsal. The real couples and totals, with every split replaced INSIDE the loader by a draw:
          coin  binomial with p = 1/2;
          d06   rounded normal around n/2 with variance 0.6 n / 4, clipped to 0..n;
          d075  the same with variance 0.75 n / 4.
        Every stage runs. Seed 0 is written in full in the format of the real output
        (results/platynereis/rehearsal_<mode>_full_output_seed0.json); the summary over seeds goes to
        results/platynereis/rehearsal_<mode>.json.

Measure, interval, chance test and verdict are those of code/c5/measure.py, unchanged, with the
defaults stage A used (2,000 resamples of clusters and 2,000 chance draws). The cluster is the
sending cell's type. Couples that share a cell or connect a cell to itself are left out (none share
a cell here, by construction).
"""
import hashlib
import json
import multiprocessing as mp
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5 import measure as M  # noqa: E402
from p5 import platy as P  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES = ROOT / "results/platynereis"
MODES = {"coin": (0, None), "d06": (1, 0.6), "d075": (2, 0.75)}
G3_SENTENCE = ("Cells were paired through cell types that the authors defined partly by wiring, "
               "which can make the two sides look alike.")
G3_EXTRA = "The result may rest on the grouping into types."


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def check_freeze():
    f = ROOT / "frozen_amendment6.json"
    if not f.exists():
        sys.exit("Amendment 6 is not frozen: frozen_amendment6.json is missing")
    want = json.loads(f.read_text())["files"]
    bad = [p for p, d in want.items() if not (ROOT / p).exists() or hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != d]
    if bad:
        sys.exit("frozen files have changed: " + ", ".join(bad))


def splitter(mode):
    _, d = MODES[mode]
    if d is None:
        return lambda n, rng: rng.binomial(n, 0.5)

    def f(n, rng):
        v = rng.normal(n / 2.0, np.sqrt(d * n / 4.0))
        return np.clip(np.rint(v), 0, n).astype(int)
    return f


def gs(u, rng, lo=2, hi=10 ** 9, classes=False):
    return M.group_stats(u["x"].values, u["y"].values, u["cluster"].values, rng, lo=lo, hi=hi, classes=classes)


def reading(main, g1, g2, gates):
    st = gates.get("structure", {}).get("result")
    cu = gates.get("count_unit", {}).get("result", "not run")
    notes = []
    if st != "passes" or (cu or "").startswith("fails"):
        return {"reading": "uninformative", "why": f"structure gate {st}, count-unit gate {cu}", "notes": notes}
    if cu == "not run":
        notes.append("The count-unit gate was not run: the authors' database could not be reached.")
    v = main["verdict"]
    if v != "more regular than chance":
        return {"reading": "The regularity is not seen in this animal", "notes": notes}
    # G3 belongs to the reading "also seen": the sentence always, the addition when G1 or G2 is not
    # told apart from chance with a value above the main interval
    r = "The regularity is also seen in a second kind of animal, traced by hand in another laboratory"
    notes.append(G3_SENTENCE)
    hi = main["interval"][1]
    for name, g in (("G1", g1), ("G2", g2)):
        if g.get("verdict") == "not told apart from chance" and g.get("dispersion", -1) > hi:
            notes.append(f"{name}: {G3_EXTRA}")
    return {"reading": r, "notes": notes}


def analyse(t, rng, gates):
    u = t[~t["shared_cell"] & ~t["autapse"]]
    out = {"P1_all_couples": gs(u, rng, classes=True)}
    out["G1_types_known_before"] = gs(u[u["g1"]], rng)
    out["G2_without_connections_that_describe_a_type"] = gs(u[~u["g2_listed"]], rng)
    out["secondary"] = {
        "total_2_to_4": gs(u, rng, lo=2, hi=4),
        "total_5_up": gs(u, rng, lo=5),
        "episphere": gs(u[u["region"] == "episphere"], rng),
        "trunk": gs(u[u["region"] == "trunk"], rng),
        "between_episphere_and_trunk": gs(u[u["region"] == "between"], rng),
        "two_sided_evenness": M.two_sided_evenness(u["x"].values, u["y"].values, u["cluster"].values, rng),
    }
    x, n = u["x"].values.astype(float), (u["x"] + u["y"]).values.astype(float)
    p_all = M.share(x[n >= 1], n[n >= 1])
    out["secondary"]["share_of_first_copy_all_couples"] = p_all
    out["secondary"]["sides_evenly_complete"] = bool(0.40 <= p_all <= 0.60)
    out["P1_verdict"] = out["P1_all_couples"]["verdict"]
    out["reading"] = reading(out["P1_all_couples"], out["G1_types_known_before"],
                             out["G2_without_connections_that_describe_a_type"], gates)
    return out


def load_gates():
    f = RES / "gates.json"
    if not f.exists():
        return None
    return json.loads(f.read_text())


def one_seed(job):
    mode, seed, gates = job
    k = MODES[mode][0]
    split_rng = np.random.default_rng([2026, 11, 30, 6, k, seed, 0])
    rng = np.random.default_rng([2026, 11, 30, 6, k, seed, 1])
    t, meta = P.couples(synthetic=splitter(mode), rng=split_rng)
    u = t[~t["shared_cell"] & ~t["autapse"]]
    xx, nn = u["x"].values.astype(float), (u["x"] + u["y"]).values.astype(float)
    s = nn >= 2
    planted = float(((xx[s] - nn[s] / 2) ** 2).sum() / (nn[s] / 4).sum())     # synthetic splits only
    t0 = time.time()
    out = analyse(t, rng, gates)
    out["seconds"] = round(time.time() - t0, 2)
    out["synthetic"] = {"mode": mode, "seed": seed, "dispersion_against_one_half": planted}
    out["structure"] = {"pairs": meta["pairs"], "cells_left_out": meta["cells_left_out"]}
    return out


def rehearse(mode, seeds, workers):
    RES.mkdir(parents=True, exist_ok=True)
    full = RES / f"rehearsal_{mode}_full_output_seed0.json"
    summ = RES / f"rehearsal_{mode}.json"
    for f in (full, summ):
        if f.exists():
            sys.exit(f"{f} exists. Delete it to rehearse again")
    gates = load_gates()
    if gates is None:
        sys.exit("results/platynereis/gates.json is missing. Run code/p_gates.py first")
    t0 = time.time()
    jobs = [(mode, s, gates) for s in range(seeds)]
    if workers > 1:
        with mp.get_context("fork").Pool(workers) as pool:
            res = pool.map(one_seed, jobs, chunksize=1)
    else:
        res = [one_seed(j) for j in jobs]
    r0 = dict(res[0])
    r0["rehearsal"] = True
    r0["run_at"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    full.write_text(json.dumps(r0, indent=1))

    def shares(key_fn):
        vals = [key_fn(r) for r in res]
        return {v: vals.count(v) / len(vals) for v in sorted(set(vals))}
    groups = {"P1_all_couples": lambda r: r["P1_all_couples"],
              "G1_types_known_before": lambda r: r["G1_types_known_before"],
              "G2_without_connections_that_describe_a_type": lambda r: r["G2_without_connections_that_describe_a_type"],
              "total_2_to_4": lambda r: r["secondary"]["total_2_to_4"], "total_5_up": lambda r: r["secondary"]["total_5_up"],
              "episphere": lambda r: r["secondary"]["episphere"], "trunk": lambda r: r["secondary"]["trunk"]}
    summary = {"mode": mode, "seeds": seeds, "workers": workers, "seconds_wall": round(time.time() - t0, 1),
               "seconds_per_seed_mean": float(np.mean([r["seconds"] for r in res])),
               "dispersion_against_one_half_mean": float(np.mean([r["synthetic"]["dispersion_against_one_half"] for r in res])),
               "readings": shares(lambda r: r["reading"]["reading"]),
               "reading_notes": shares(lambda r: " | ".join(r["reading"]["notes"])),
               "gates_used": {"structure": gates["structure"]["result"], "count_unit": gates["count_unit"]["result"]}}
    for name, get in groups.items():
        g = [get(r) for r in res]
        summary[name] = {"verdicts": shares(lambda r, get=get: get(r)["verdict"]),
                         "dispersion_mean": float(np.mean([x["dispersion"] for x in g if "dispersion" in x])),
                         "dispersion_sd": float(np.std([x["dispersion"] for x in g if "dispersion" in x])),
                         "interval_upper_mean": float(np.mean([x["interval"][1] for x in g if "interval" in x])),
                         "n_couples": int(g[0]["n_couples"])}
    ev = [r["secondary"]["two_sided_evenness"] for r in res]
    summary["two_sided_evenness"] = {"ratio_mean": float(np.mean([e["ratio_to_chance"] for e in ev if "ratio_to_chance" in e])),
                                     "share_p_le_0.025": float(np.mean([e.get("p_more_even_than_chance", 1) <= 0.025 for e in ev]))}
    summary["share_of_first_copy_mean"] = float(np.mean([r["secondary"]["share_of_first_copy_all_couples"] for r in res]))
    summ.write_text(json.dumps(summary, indent=1))
    print(json.dumps({k: summary[k] for k in ("mode", "seconds_wall", "dispersion_against_one_half_mean", "readings")}, indent=1))
    print("P1 verdicts", summary["P1_all_couples"]["verdicts"])
    print("wrote", summ, "and", full)


def real_test():
    check_freeze()
    gates = load_gates()
    if gates is None:
        sys.exit("results/platynereis/gates.json is missing. The gates run first")
    dest = RES / "test.json"
    if dest.exists():
        sys.exit(f"{dest} exists. The test has run. It is not run again")
    t0 = time.time()
    rng = np.random.default_rng([2026, 11, 29, 6])
    t, meta = P.couples()
    out = analyse(t, rng, gates)
    out["structure"] = {"pairs": meta["pairs"], "cells_left_out": meta["cells_left_out"], "inputs": meta["meta"]}
    out["gates"] = {"structure": gates["structure"]["result"], "count_unit": gates["count_unit"]["result"]}
    out["seconds"] = round(time.time() - t0, 1)
    out["run_at"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    dest.write_text(json.dumps(out, indent=1))
    print("wrote", dest)


def main():
    mode = arg("--synthetic")
    if mode is None:
        if len(sys.argv) > 1:
            sys.exit("usage: p_test.py  |  p_test.py --synthetic coin|d06|d075 --seeds N [--workers K]")
        real_test()
        return
    if mode not in MODES:
        sys.exit("synthetic mode must be coin, d06 or d075")
    rehearse(mode, int(arg("--seeds", "200")), int(arg("--workers", "4")))


if __name__ == "__main__":
    main()
