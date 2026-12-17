"""Machine scoring repeated on further hand-scored worms, part 3: the test of Amendment 2.

Runs once, after the amendment, the detector's outputs and every calibration output are recorded in
frozen_amendment2.json.

  python -I code/x_test.py                 the test. Writes results/machine2/test.json and refuses to overwrite it
  python -I code/x_test.py --dry           the same code with every machine and control split replaced by a coin
                                           flip, to check that it runs. Writes results/machine2/dry_run.json
  python -I code/x_test.py --dry --animals dataset2,dataset3
                                           a dry run on some of the animals
  python -I code/x_test.py --only dataset6 --out FILE [--dry]
                                           one animal, for checking this code against Amendment 1's output and
                                           for the development animal of the joined count

Which animals enter which test (Amendment 2, "The gates as they came out"):
  M2 and F2    the animals whose first-cut machine synapses pass the four gates
  U2           the animals whose joined machine synapses pass the four gates
Every animal is counted in every kind, and one descriptive pool takes all of them whatever the gates.

Kinds of counts, per animal and pooled:
  hand                     the authors' table
  control                  hand marks with the machine's naming and partner steps
  hand_marks_found         the control's hand marks that a machine synapse touches (F2)
  machine, machine_on_a_mark, machine_off_any_mark        machine synapses as Amendment 1 cuts them (M2)
  joined, joined_on_a_mark, joined_off_any_mark           machine synapses with joined pieces (U2)
"""
import hashlib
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
from c5 import worm as W  # noqa: E402
from c5x import animals as AN  # noqa: E402
from c5x import found as F  # noqa: E402
from c5x import units as U  # noqa: E402
from c5x import vol as V  # noqa: E402

ROOT = V.ROOT
DRY = "--dry" in sys.argv
ONLY = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None
SOME = sys.argv[sys.argv.index("--animals") + 1].split(",") if "--animals" in sys.argv else None      # with --dry only
BASE = ("hand", "control", "hand_marks_found", "machine", "machine_on_a_mark", "machine_off_any_mark")
JOINED = ("joined", "joined_on_a_mark", "joined_off_any_mark")
KINDS = BASE + JOINED
FIRST_POOL = BASE                                   # kinds pooled over the animals that pass the gates with first-cut synapses
JOINED_POOL = ("hand", "control") + JOINED          # kinds pooled over the animals that pass the gates with joined synapses


def gates_ok(c):
    """Dataset 6's first calibration is Amendment 1's and carries no gates. It counts as passing."""
    return c is not None and bool(c.get("usable", True))


def check_freeze():
    f = ROOT / "frozen_amendment2.json"
    if not f.exists():
        sys.exit("Amendment 2 is not frozen: frozen_amendment2.json is missing")
    want = json.loads(f.read_text())["files"]
    bad = [p for p, d in want.items() if not (ROOT / p).exists() or hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != d]
    if bad:
        sys.exit("frozen files have changed: " + ", ".join(bad))


def calibration(name):
    f = ROOT / ("results/machine/calibration.json" if name == "dataset6" else f"results/machine2/calibration_{name}.json")
    return json.loads(f.read_text())


def units_calibration(name):
    f = ROOT / f"results/machine2/units_{name}.json"
    return json.loads(f.read_text()) if f.exists() else None


def count_units(an, p, us, names, neurons, k, f, look):
    """Counts per connection from a list of machine synapses (each a set of voxels). No couples are made here."""
    edges, on, off, sizes = Counter(), Counter(), Counter(), Counter()
    n_named = n_on = 0
    for sel in us:
        pre = V.mode_nonzero(p["seg"][sel])
        if pre not in names or names[pre] not in neurons:
            continue
        n_named += 1
        hit = bool(look.touched(p["x"][sel], p["y"][sel], p["z"][sel]))
        n_on += hit
        sh = an.shell_shares(p["x"][sel], p["y"][sel], p["z"][sel], pre, k)
        posts = {names[s] for s, v in sh.items() if v >= f and s in names and names[s] in neurons}
        posts.discard(names[pre])
        for post in posts:
            key = (names[pre], post)
            edges[key] += 1
            sizes[key] += len(sel)
            (on if hit else off)[key] += 1
    counts = {"groups": len(us), "in_a_named_neuron": n_named, "touching_a_hand_mark": n_on,
              "partners_per_synapse": (sum(edges.values()) / n_named) if n_named else None}
    return edges, on, off, sizes, counts


def edges_of(name, cal, ucal):
    """Every kind of count for one animal, and its hand marks. No couples are made here."""
    an = V.Animal(name)
    a = an.a
    names = {int(s): n for s, n in cal["names"].items()}
    neurons = set(D._info(set(names.values())).keys())
    marks = F.marks_of(an, cal)
    out = {"hand": D.edges_witvliet(a["k"]),
           "control": Counter((m["pre"], q) for m in marks for q in m["posts"]),
           "hand_marks_found": Counter((m["pre"], q) for m in marks if m["found"] for q in m["posts"])}
    hx, hy, hz, hv, _ = an.sparse_voxels("lab", lambda q: q > 0)
    look = V.HandLookup(hx, hy, hz, hv, a["bin"])
    del hx, hy, hz, hv
    thr, size = cal["detector_settings_chosen"]["threshold"], cal["detector_settings_chosen"]["minimum_size"]
    p = U.pieces(an, thr)
    e, on, off, sizes, counts = count_units(an, p, U.units(p, p["comp"], size), names, neurons,
                                            cal["partner_rule_chosen"]["k"], cal["partner_rule_chosen"]["f"], look)
    out.update({"machine": e, "machine_on_a_mark": on, "machine_off_any_mark": off})
    info = {"machine_synapses": counts, "hand_marks_in_the_control": len(marks), "hand_marks_found": int(sum(m["found"] for m in marks))}
    if ucal is not None:
        ch = ucal["settings_chosen"]
        if ch["threshold"] != thr:
            p = U.pieces(an, ch["threshold"])
        us = U.units(p, U.join(an, p, ch["d"], ch["g"]), ch["minimum_size"])
        e, on, off, _, counts = count_units(an, p, us, names, neurons, ucal["partner_rule_chosen"]["k"], ucal["partner_rule_chosen"]["f"], look)
        out.update({"joined": e, "joined_on_a_mark": on, "joined_off_any_mark": off})
        info["joined_synapses"] = counts
    return out, sizes, info, marks


def table(edges, core, rng, real):
    t = D.left_right_table(dict(edges), core)
    if DRY and not real:
        n = (t["x"] + t["y"]).astype(int).values
        t["x"] = rng.binomial(n, 0.5)
        t["y"] = n - t["x"]
    return t[~t["shared_cell"]]


def grp(t):
    return {"x": t["x"].values, "y": t["y"].values, "cluster": t["cluster"].values}


def report(u, rng, strata=False):
    c, w = u[u["core"]], u[~u["core"]]
    st = (lambda q: q["animal"].values) if strata else (lambda q: None)
    out = {"core": M.group_stats(c["x"], c["y"], c["cluster"], rng, strata=st(c)),
           "new": M.group_stats(w["x"], w["y"], w["cluster"], rng, strata=st(w))}
    if not strata:
        out["all"] = M.group_stats(u["x"], u["y"], u["cluster"], rng, classes=False)
        out["core_two_sided_evenness"] = M.two_sided_evenness(c["x"], c["y"], c["cluster"], rng)
        if out["core"]["n_couples"] >= 20 and out["new"]["n_couples"] >= 20:
            out["new_minus_core"] = M.contrast(grp(c), grp(w), rng)
            out["new_minus_core_matched_totals"] = M.contrast(grp(c), grp(w), rng, match_totals=True)
    return out


def benchmark(tabs, errs, rng, n_sim=2000):
    """The hand counts of the newborn's connections degraded by each animal's measured detector errors, pooled as the test pools."""
    parts = []
    for name, u in tabs.items():
        c = u[u["core"]]
        r, phi = errs[name]["share_found"], errs[name]["false_per_true_found"]
        hx_, hy_ = c["x"].values.astype(int), c["y"].values.astype(int)
        parts.append((hx_, hy_, r, phi * r * (hx_ + hy_) / 2.0))
    sims = []
    for _ in range(n_sim):
        num = den = 0.0
        for hx_, hy_, r, lam in parts:
            x2 = (rng.binomial(hx_, r) + rng.poisson(lam)).astype(float)
            y2 = (rng.binomial(hy_, r) + rng.poisson(lam)).astype(float)
            n2 = x2 + y2
            s = n2 >= 2
            p = M.share(x2[s], n2[s])
            num += ((x2[s] - n2[s] * p) ** 2).sum()
            den += (n2[s] * p * (1 - p)).sum()
        sims.append(num / den)
    lo, mid, hi = (float(np.percentile(sims, q)) for q in (2.5, 50, 97.5))
    return {"middle": mid, "range": [lo, hi]}


def reading(control_core, machine_core, hi):
    ok = control_core.get("verdict") == "more regular than chance" and control_core.get("dispersion", 9) <= 0.70
    if not ok:
        return False, "uninformative: the control did not pass"
    if machine_core.get("verdict") == "more regular than chance":
        return True, "the regularity does not depend on hand scoring"
    if machine_core.get("verdict") == "not told apart from chance" and machine_core.get("dispersion", 0) > hi:
        return True, "the result points to hand scoring"
    return True, "undecided"


def size_thirds(edges, sizes, core):
    t = D.left_right_table(dict(edges), core)
    t = t[~t["shared_cell"] & t["core"] & (t["x"] >= 1) & (t["y"] >= 1)]
    info = D._info({c for kk in edges for c in kk})
    sx = np.array([sizes.get((p, q), 0) for p, q in zip(t["pre"], t["post"])], float)
    sy = np.array([sizes.get((W.mirror(p, info), W.mirror(q, info)), 0) for p, q in zip(t["pre"], t["post"])], float)
    ok = (sx > 0) & (sy > 0)
    imb = ((sx[ok] - sy[ok]) / (sx[ok] + sy[ok])) ** 2
    rank = np.argsort(np.argsort(sx[ok] + sy[ok]))
    third = np.minimum((3 * rank / max(len(rank), 1)).astype(int), 2)
    return {lab: (float(imb[third == i].mean()) if (third == i).any() else None) for i, lab in enumerate(("weakest", "middle", "strongest"))}


def one_animal(name, core, rng):
    cal, ucal = calibration(name), units_calibration(name)
    edges, sizes, info, marks = edges_of(name, cal, ucal)
    res = {"settings": {"threshold": cal["detector_settings_chosen"]["threshold"], "minimum_size": cal["detector_settings_chosen"]["minimum_size"],
                        "k": cal["partner_rule_chosen"]["k"], "f": cal["partner_rule_chosen"]["f"]},
           "detector_errors": cal["detector_errors_for_the_benchmark"],
           "passes_the_gates": {"first_cut": gates_ok(cal), "joined": gates_ok(ucal)}, **info}
    tabs = {}
    for q in KINDS:
        if q not in edges:
            continue
        u = table(edges[q], core, rng, real=(q == "hand"))
        tabs[q] = u.assign(animal=name)
        res[q] = {"connections": len(edges[q]), "synapses": int(sum(edges[q].values())), **report(u, rng)}
    hand1 = {name: tabs["hand"]}
    bm = benchmark(hand1, {name: cal["detector_errors_for_the_benchmark"]}, rng)
    ok, read = reading(res["control"]["core"], res["machine"]["core"], bm["range"][1])
    res["benchmark_real_regularity_seen_through_the_detector"] = bm
    res["control_passes"], res["reading_for_this_animal_alone"] = bool(ok), read
    if "joined" in res:
        res["joined_settings"] = {**{q: ucal["settings_chosen"][q] for q in ("threshold", "d", "g", "minimum_size")},
                                  "k": ucal["partner_rule_chosen"]["k"], "f": ucal["partner_rule_chosen"]["f"]}
        res["joined_detector_errors"] = ucal["detector_errors_for_the_benchmark"]
        bj = benchmark(hand1, {name: ucal["detector_errors_for_the_benchmark"]}, rng)
        res["joined_benchmark_real_regularity_seen_through_the_detector"] = bj
        res["joined_reading_for_this_animal_alone"] = reading(res["control"]["core"], res["joined"]["core"], bj["range"][1])[1]
    if not DRY:
        res["machine_size_imbalance_by_third"] = size_thirds(edges["machine"], sizes, core)
    return res, tabs, marks, cal, ucal


def pool(tabs_by_animal, kinds, rng):
    out = {}
    for q in kinds:
        parts = [t[q] for t in tabs_by_animal.values() if q in t]
        if parts:
            out[q] = report(pd.concat(parts, ignore_index=True), rng, strata=True)
    return out


def main():
    single = ONLY is not None
    if not DRY and not single:
        check_freeze()
    dest = pathlib.Path(OUT) if OUT else ROOT / ("results/machine2/dry_run.json" if DRY else "results/machine2/test.json")
    if dest.exists() and not DRY:
        sys.exit(f"{dest} exists. It is not written again")
    if single and not OUT:
        sys.exit("--only needs --out")
    t0 = time.time()
    rng = np.random.default_rng([2026, 11, 29, 4])
    core = D.newborn_core(1)
    if SOME and not DRY:
        sys.exit("--animals is for --dry only")
    todo = [ONLY] if single else (SOME or AN.NEW)
    out = {"label": "Amendment 2. Machine scoring repeated on further hand-scored worms" if not single else f"One animal: {ONLY}",
           "dry_run_with_scrambled_splits": bool(DRY), "animals": {}}
    tabs, marks, cals, ucals = {}, {}, {}, {}
    for name in todo:
        out["animals"][name], tabs[name], marks[name], cals[name], ucals[name] = one_animal(name, core, rng)
        print(name, "done", round(time.time() - t0), "s", flush=True)

    if single and not DRY:
        out["found_marks_against_a_blind_detector"] = F.analyse(marks, core, rng)["each"][ONLY]
    if not single:
        first = [q for q in tabs if gates_ok(cals[q])]
        joined = [q for q in tabs if gates_ok(ucals[q])]
        out["left_out"] = {"first_cut": {q: cals[q]["gates"] for q in tabs if q not in first},
                           "joined": {q: (ucals[q] or {}).get("gates") for q in tabs if q not in joined}}
        hands = {q: t["hand"] for q, t in tabs.items()}
        out["pooled"] = {}
        # M2 and F2: the animals whose first-cut machine synapses pass the gates
        out["M2"], out["F2"] = {"animals": first}, {"animals": first}
        if len(first) >= 2:
            pf = pool({q: tabs[q] for q in first}, FIRST_POOL, rng)
            out["pooled"]["first_cut"] = pf
            bm = benchmark({q: hands[q] for q in first}, {q: cals[q]["detector_errors_for_the_benchmark"] for q in first}, rng)
            ok, read = reading(pf["control"]["core"], pf["machine"]["core"], bm["range"][1])
            mc = pf["machine"]["core"]
            out["M2"].update({"control_passes": bool(ok), "benchmark": bm, "machine_dispersion": mc.get("dispersion"),
                              "machine_interval": mc.get("interval"), "machine_verdict": mc.get("verdict"), "reading": read})
            fc = pf["hand_marks_found"]["core"]
            out["F2"].update({"found_dispersion": fc.get("dispersion"), "found_interval": fc.get("interval"), "found_verdict": fc.get("verdict")})
            if not DRY:
                blind = F.analyse({q: marks[q] for q in first}, core, rng)
                out["found_marks_against_a_blind_detector"] = blind
                top = blind["pooled"]["blind_detector"]["uniform"]["range"][1]
                out["F2"]["top_of_the_uniform_blind_range"] = top
                if fc.get("verdict") == "more regular than chance" and fc.get("dispersion", 9) <= top:
                    out["F2"]["reading"] = "the marks the detector confirms are regular"
                elif fc.get("dispersion", 0) > top:
                    out["F2"]["reading"] = "the marks the detector confirms have lost the regularity"
                else:
                    out["F2"]["reading"] = "undecided"
        # U2: the animals whose joined machine synapses pass the gates
        out["U2"] = {"animals": joined}
        if len(joined) >= 2:
            pj = pool({q: tabs[q] for q in joined}, JOINED_POOL, rng)
            out["pooled"]["joined"] = pj
            bj = benchmark({q: hands[q] for q in joined}, {q: ucals[q]["detector_errors_for_the_benchmark"] for q in joined}, rng)
            okj, readj = reading(pj["control"]["core"], pj["joined"]["core"], bj["range"][1])
            jc = pj["joined"]["core"]
            out["U2"].update({"control_passes": bool(okj), "benchmark": bj, "joined_dispersion": jc.get("dispersion"), "joined_interval": jc.get("interval"),
                              "joined_verdict": jc.get("verdict"), "reading": readj})
        # descriptive: every animal whatever the gates
        if len(tabs) >= 2:
            out["pooled"]["every_animal_whatever_the_gates"] = pool(tabs, KINDS, rng)
        # descriptive: Dataset 6 added from the files of Amendment 1
        res6, tabs6, _, _, _ = one_animal("dataset6", core, rng)
        out["dataset6_for_the_secondary"] = {q: res6[q]["core"] for q in KINDS if q in res6}
        out["secondary_pooled_with_dataset6"] = {
            "first_cut": pool({**{q: tabs[q] for q in first}, "dataset6": tabs6}, FIRST_POOL, rng),
            "joined": pool({**{q: tabs[q] for q in joined}, "dataset6": tabs6}, JOINED_POOL, rng)}
        print("pooled with dataset6", round(time.time() - t0), "s", flush=True)
    out["seconds"] = round(time.time() - t0, 1)
    out["run_at"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(out, indent=1))
    print("wrote", dest)


if __name__ == "__main__":
    main()
