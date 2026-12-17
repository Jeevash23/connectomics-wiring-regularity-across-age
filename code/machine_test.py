"""Machine scoring of a hand-scored worm, part 3: the test of Amendment 1.

Runs once, after the amendment and the calibration output are recorded in frozen_amendment1.json.

  python -I code/machine_test.py            the test
  python -I code/machine_test.py --dry      the same code with every machine and control split replaced
                                            by a coin flip, to check that it runs. Writes dry_run.json

Writes results/machine/test.json. Refuses to overwrite it.
"""
import hashlib
import json
import pathlib
import sys
import time
from collections import Counter

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5 import datasets as D  # noqa: E402
from c5 import machine as MC  # noqa: E402
from c5 import measure as M  # noqa: E402

ROOT = MC.ROOT
DRY = "--dry" in sys.argv


def check_freeze():
    f = ROOT / "frozen_amendment1.json"
    if not f.exists():
        sys.exit("Amendment 1 is not frozen: frozen_amendment1.json is missing")
    want = json.loads(f.read_text())["files"]
    bad = [p for p, d in want.items() if not (ROOT / p).exists() or hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != d]
    if bad:
        sys.exit("frozen files have changed: " + ", ".join(bad))


def grp(t):
    return {"x": t["x"].values, "y": t["y"].values, "cluster": t["cluster"].values}


def report(edges, core, rng, real_hand=False):
    t = D.left_right_table(dict(edges), core)
    if DRY and not real_hand:
        n = (t["x"] + t["y"]).astype(int).values
        t["x"] = rng.binomial(n, 0.5)
        t["y"] = n - t["x"]
    u = t[~t["shared_cell"]]
    c, w = u[u["core"]], u[~u["core"]]
    out = {"connections": len(edges), "synapses": int(sum(edges.values())),
           "core": M.group_stats(c["x"], c["y"], c["cluster"], rng), "new": M.group_stats(w["x"], w["y"], w["cluster"], rng),
           "all": M.group_stats(u["x"], u["y"], u["cluster"], rng, classes=False),
           "core_two_sided_evenness": M.two_sided_evenness(c["x"], c["y"], c["cluster"], rng),
           "new_two_sided_evenness": M.two_sided_evenness(w["x"], w["y"], w["cluster"], rng)}
    if out["core"]["n_couples"] >= 20 and out["new"]["n_couples"] >= 20:
        out["new_minus_core"] = M.contrast(grp(c), grp(w), rng)
        out["new_minus_core_matched_totals"] = M.contrast(grp(c), grp(w), rng, match_totals=True)
    return out, u


def main():
    if not DRY:
        check_freeze()
    dest = ROOT / ("results/machine/dry_run.json" if DRY else "results/machine/test.json")
    if dest.exists() and not DRY:
        sys.exit(f"{dest} exists. The test has run. It is not run again")
    t0 = time.time()
    rng = np.random.default_rng([2026, 11, 29, 3])
    cal = json.loads((ROOT / "results/machine/calibration.json").read_text())
    thr, size = cal["detector_settings_chosen"]["threshold"], cal["detector_settings_chosen"]["minimum_size"]
    k, f = cal["partner_rule_chosen"]["k"], cal["partner_rule_chosen"]["f"]
    names = {int(s): n for s, n in cal["names"].items()}
    neurons = set(D._info(set(names.values())).keys())
    vol = MC.Volumes()
    core = D.newborn_core(1)

    hx, hy, hz, hv = MC.sparse_voxels("lab", lambda a: a > 0)
    look = MC.HandLookup(hx, hy, hz, hv)
    hseg = MC.seg_at(vol, hx, hy, hz)

    def partners(xs, ys, zs, pre):
        sh = MC.shell_shares(vol, xs, ys, zs, pre, k)
        got = {names[s] for s, v in sh.items() if v >= f and s in names and names[s] in neurons}
        got.discard(names.get(pre))
        return got

    # machine synapses
    px, py, pz, pv = MC.sparse_voxels("prob", lambda a: a >= int(round(thr * 255)))
    pseg = MC.seg_at(vol, px, py, pz)
    comp = MC.components(px, py, pz)
    order, ids, starts, ends = MC.group_table(px, py, pz, comp)
    edges, edges_on, edges_off, sizes = Counter(), Counter(), Counter(), Counter()
    n_syn = n_named = n_on = 0
    for a, b in zip(starts, ends):
        sel = order[a:b]
        if len(sel) < size:
            continue
        n_syn += 1
        pre = MC.mode_nonzero(pseg[sel])
        if pre not in names or names[pre] not in neurons:
            continue
        n_named += 1
        on = bool(look.touched(px[sel], py[sel], pz[sel]))
        n_on += on
        for post in partners(px[sel], py[sel], pz[sel], pre):
            key = (names[pre], post)
            edges[key] += 1
            sizes[key] += len(sel)
            (edges_on if on else edges_off)[key] += 1

    # control: the hand-marked synapses through the same naming and partner rule
    control = Counter()
    for vid in np.unique(hv):
        m = np.nonzero(hv == vid)[0]
        if len(m) < 15:
            continue
        pre = MC.mode_nonzero(hseg[m])
        if pre not in names or names[pre] not in neurons:
            continue
        for post in partners(hx[m], hy[m], hz[m], pre):
            control[(names[pre], post)] += 1

    hand = D.edges_witvliet(6)
    out = {"label": "Amendment 1. A hand-scored worm (Witvliet Dataset 6) scored again by machine",
           "settings": {"threshold": thr, "minimum_size": size, "k": k, "f": f},
           "machine_synapses": {"groups": n_syn, "in_a_named_neuron": n_named, "touching_a_hand_mark": n_on,
                                "partners_per_synapse": (sum(edges.values()) / n_named) if n_named else None}}
    out["hand_counts"], hand_u = report(hand, core, rng, real_hand=True)      # the hand counts are already known
    out["control_hand_synapses_machine_naming_and_partners"], _ = report(control, core, rng)
    out["machine"], mach_u = report(edges, core, rng)
    out["machine_touching_a_hand_mark"], _ = report(edges_on, core, rng)
    out["machine_not_touching_a_hand_mark"], _ = report(edges_off, core, rng)

    # the control that must pass
    cc = out["control_hand_synapses_machine_naming_and_partners"]["core"]
    control_ok = cc.get("verdict") == "more regular than chance" and cc.get("dispersion", 9) <= 0.70
    out["control_passes"] = bool(control_ok)

    # benchmark: the hand counts degraded by the detector's measured errors
    r = cal["detector_errors_for_the_benchmark"]["share_found"]
    phi = cal["detector_errors_for_the_benchmark"]["false_per_true_found"]
    hx_, hy_ = hand_u["x"].values.astype(int), hand_u["y"].values.astype(int)
    is_core, cl = hand_u["core"].values, hand_u["cluster"].values
    lam_false = phi * r * (hx_ + hy_) / 2.0
    sims = []
    for _ in range(2000):
        x2 = rng.binomial(hx_, r) + rng.poisson(lam_false)
        y2 = rng.binomial(hy_, r) + rng.poisson(lam_false)
        x2, y2 = x2[is_core].astype(float), y2[is_core].astype(float)
        n2 = x2 + y2
        s = n2 >= 2
        p = M.share(x2[s], n2[s])
        sims.append(M.dispersion(x2[s], n2[s], p))
    lo, mid, hi = (float(np.percentile(sims, q)) for q in (2.5, 50, 97.5))
    out["benchmark_real_regularity_seen_through_the_detector"] = {"share_found": r, "false_per_true_found": phi, "middle": mid, "range": [lo, hi]}

    mc = out["machine"]["core"]
    if not control_ok:
        reading = "uninformative: the control did not pass"
    elif mc.get("verdict") == "more regular than chance":
        reading = "the regularity does not depend on hand scoring"
    elif mc.get("verdict") == "not told apart from chance" and mc.get("dispersion", 0) > hi:
        reading = "the result points to hand scoring"
    else:
        reading = "undecided"
    out["M1"] = {"machine_dispersion": mc.get("dispersion"), "machine_interval": mc.get("interval"), "machine_verdict": mc.get("verdict"), "reading": reading}

    # secondary: summed size of machine synapses in place of their number, thirds of total size
    t = D.left_right_table(dict(edges), core)
    if DRY:
        t = t.iloc[:0]
    t = t[~t["shared_cell"] & t["core"] & (t["x"] >= 1) & (t["y"] >= 1)]
    info = D._info({c for kk in edges for c in kk})
    from c5 import worm as W
    sx = np.array([sizes.get((a, b), 0) for a, b in zip(t["pre"], t["post"])], float)
    sy = np.array([sizes.get((W.mirror(a, info), W.mirror(b, info)), 0) for a, b in zip(t["pre"], t["post"])], float)
    ok = (sx > 0) & (sy > 0)
    imb = ((sx[ok] - sy[ok]) / (sx[ok] + sy[ok])) ** 2
    rank = np.argsort(np.argsort(sx[ok] + sy[ok]))
    third = np.minimum((3 * rank / max(len(rank), 1)).astype(int), 2)
    out["machine_size_imbalance_by_third"] = {lab: (float(imb[third == i].mean()) if (third == i).any() else None) for i, lab in enumerate(("weakest", "middle", "strongest"))}
    out["dry_run_with_scrambled_splits"] = bool(DRY)

    out["seconds"] = round(time.time() - t0, 1)
    out["run_at"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    dest.write_text(json.dumps(out, indent=1))
    print("wrote", dest)


if __name__ == "__main__":
    main()
